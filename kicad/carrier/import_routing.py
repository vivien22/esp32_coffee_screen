# -*- coding: utf-8 -*-
"""Imports a Freerouting session (.ses) into carrier.kicad_pcb with its own small parser (pcbnew's ImportSpecctraSES and the MCP
import_ses both returned False on 2026-12-15), adds the GND pours (B.Cu, and F.Cu with the XIAO keep-out) and refreshes the PNG renders (render_carrier.py).

Steps (KiCad's Python, Java 21, Freerouting 2.1.0 in ~/.kicad-mcp/freerouting.jar):
  1. place_carrier.py                       (placement, outline, legends, keep-out)
  2. pcbnew.ExportSpecctraDSN(board, "in.dsn"), then edit the DSN by hand: default class track 0.3 / clearance 0.25, and two more
     classes  (class Power /+5V ... (width 600))  and  (class Power33 /3V3P ... (width 400))
  3. java -jar freerouting.jar -de in.dsn -do out.ses -mp 40
  4. "C:/Program Files/KiCad/10.0/bin/python.exe" import_routing.py out.ses       (without argument: only pours and pcb.png)
"""
import os, re, subprocess, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "carrier.kicad_pcb")
OX, OY = 50.0, 60.0
mm = pcbnew.FromMM
board = pcbnew.LoadBoard(PCB)

def parse(text):
    toks = re.findall(r'\(|\)|"[^"]*"|[^\s()]+', text)
    pos = 0
    def node():
        nonlocal pos
        out = []
        while pos < len(toks):
            t = toks[pos]; pos += 1
            if t == "(":
                out.append(node())
            elif t == ")":
                return out
            else:
                out.append(t.strip('"'))
        return out
    return node()

if len(sys.argv) > 1:
    tree = parse(open(sys.argv[1], encoding="utf-8").read())
    ses = tree[0]
    routes = [n for n in ses if isinstance(n, list) and n and n[0] == "routes"][0]
    res = [n for n in routes if isinstance(n, list) and n[0] == "resolution"][0]
    unit = {"um": 1e-3, "mm": 1.0}[res[1]] / float(res[2])            # mm per session unit
    for t in list(board.GetTracks()):
        board.RemoveNative(t)
    LAYERS = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    ntr = nvia = 0
    vias = {}
    for n in routes:
        if isinstance(n, list) and n[0] == "network_out":
            for net in n[1:]:
                if net[0] != "net": continue
                name = net[1]
                ni = board.FindNet(name) or board.FindNet("/" + name.lstrip("/"))
                for item in net[2:]:
                    if item[0] == "wire":
                        path = item[1]
                        layer, width = LAYERS[path[1]], float(path[2]) * unit
                        pts = [(float(path[i]) * unit, -float(path[i + 1]) * unit) for i in range(3, len(path) - 1, 2)]
                        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
                            tr = pcbnew.PCB_TRACK(board)
                            tr.SetLayer(layer); tr.SetWidth(mm(width)); tr.SetNet(ni)
                            tr.SetStart(pcbnew.VECTOR2I(mm(x0), mm(y0))); tr.SetEnd(pcbnew.VECTOR2I(mm(x1), mm(y1)))
                            board.Add(tr); ntr += 1
                    elif item[0] == "via":
                        m = re.search(r"_(\d+):(\d+)_um", item[1])
                        dia, drill = float(m.group(1)) / 1000, float(m.group(2)) / 1000
                        v = pcbnew.PCB_VIA(board)
                        v.SetViaType(pcbnew.VIATYPE_THROUGH)
                        v.SetPosition(pcbnew.VECTOR2I(mm(float(item[2]) * unit), mm(-float(item[3]) * unit)))
                        v.SetWidth(mm(dia)); v.SetDrill(mm(drill)); v.SetNet(ni)
                        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                        board.Add(v); nvia += 1
    print("tracks", ntr, "vias", nvia)

    # Freerouting leaves duplicate segments and short dead-end stubs: remove the duplicates, then the tracks that have one free end
    seen = set()
    for t in list(board.GetTracks()):
        if t.GetClass() != "PCB_TRACK": continue
        s, e = t.GetStart(), t.GetEnd()
        key = (t.GetLayer(), t.GetNetCode()) + tuple(sorted([(s.x, s.y), (e.x, e.y)]))
        if key in seen:
            board.RemoveNative(t)
        else:
            seen.add(key)
    removed = 1
    while removed:
        removed = 0
        trs = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
        vias_ = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
        ends = {}
        for t in trs:
            for p in (t.GetStart(), t.GetEnd()):
                ends.setdefault((t.GetLayer(), p.x, p.y), []).append(t)
        def touched(t, p):
            if len(ends[(t.GetLayer(), p.x, p.y)]) > 1: return True
            for v in vias_:
                if v.GetPosition() == p: return True
            for f in board.GetFootprints():
                for pad in f.Pads():
                    if pad.IsOnLayer(t.GetLayer()) and pad.HitTest(p): return True
            return False
        for t in trs:
            if t.GetNetCode() == board.FindNet("/GND").GetNetCode(): continue          # GND tracks may end in the pours
            if not (touched(t, t.GetStart()) and touched(t, t.GetEnd())):
                board.RemoveNative(t); removed += 1
    print("tracks left", len([t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]))

    # Post-fix (2026-12-15): Freerouting 2.1 passes the diagonal of net GB 0.007 mm from the corner of the rectangular pad 1 of J11
    # (DRC error). Move it up: pad 2 -> up 0.7 mm -> 45 degrees to the vertical run at x 23.84, y 65.69. Guarded by exact coordinates.
    def at(p, x, y): return abs(pcbnew.ToMM(p.x) - OX - x) < 0.02 and abs(pcbnew.ToMM(p.y) - OY - y) < 0.02
    gb = board.FindNet("/GB")
    gbt = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetCode() == gb.GetNetCode() and t.GetLayer() == pcbnew.F_Cu]
    diag = [t for t in gbt if (at(t.GetStart(), 28.25, 71.4) and at(t.GetEnd(), 23.84, 66.99)) or (at(t.GetEnd(), 28.25, 71.4) and at(t.GetStart(), 23.84, 66.99))]
    vert = [t for t in gbt if (at(t.GetStart(), 23.84, 66.99) and at(t.GetEnd(), 23.84, 52.85)) or (at(t.GetEnd(), 23.84, 66.99) and at(t.GetStart(), 23.84, 52.85))]
    if len(diag) == 1 and len(vert) == 1:
        for t in diag + vert: board.RemoveNative(t)
        for (a, b) in [((28.25, 71.4), (28.55, 71.1)), ((28.55, 71.1), (28.55, 70.4)), ((28.55, 70.4), (23.84, 65.69)), ((23.84, 65.69), (23.84, 52.85))]:
            tr = pcbnew.PCB_TRACK(board); tr.SetLayer(pcbnew.F_Cu); tr.SetWidth(mm(0.3)); tr.SetNet(gb)
            tr.SetStart(pcbnew.VECTOR2I(mm(OX + a[0]), mm(OY + a[1]))); tr.SetEnd(pcbnew.VECTOR2I(mm(OX + b[0]), mm(OY + b[1])))
            board.Add(tr)
        print("J11 / GB post-fix applied")

# GND pours: one per copper layer (idempotent); the XIAO rule area keeps F.Cu clear under the module
for z in list(board.Zones()):
    if not z.GetIsRuleArea():
        board.RemoveNative(z)
gnd = board.FindNet("/GND")
for layer in (pcbnew.B_Cu, pcbnew.F_Cu):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer); z.SetNet(gnd)
    z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(mm(0.3)); z.SetThermalReliefSpokeWidth(mm(0.4))
    ol = z.Outline(); ol.NewOutline()
    for (x, y) in [(8.3, -6.7), (49.7, -6.7), (49.7, -0.3), (57.7, -0.3), (57.7, 68.3), (49.7, 68.3), (49.7, 74.7), (8.3, 74.7), (8.3, 68.3), (0.3, 68.3), (0.3, -0.3), (8.3, -0.3)]:
        ol.Append(mm(OX + x), mm(OY + y))
    board.Add(z)

# GND stitching vias (0.6 / 0.3) on a 3.81 mm grid wherever they clear every other object by 0.5 mm (and the board edge by 1 mm):
# they tie the two pours together and join the islands of each pour
def edge_dist(x, y):
    if y < 0 or y > 68:
        return min(x - 8, 50 - x, y + 7, 75 - y)
    e = min(x, 58 - x)
    if x < 8 or x > 50: e = min(e, y, 68 - y)
    return e
def free(x, y, m=0.5):
    p = pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))
    if edge_dist(x, y) < 1.2: return False
    if 1.0 < x < 23.0 and 16.0 < y < 34.0: return False                 # XIAO keep-out
    for f in board.GetFootprints():
        for pad in f.Pads():
            if pad.GetNetCode() == gnd.GetNetCode(): continue
            if pad.HitTest(p, mm(0.3 + m)): return False
        for g in f.GraphicalItems():
            if g.GetLayer() == pcbnew.F_SilkS and g.GetBoundingBox().Contains(p): return False
    for t in board.GetTracks():
        if t.GetNetCode() == gnd.GetNetCode(): continue
        if t.HitTest(p, mm(0.3 + m)): return False
    for f in board.GetFootprints():
        for pad in f.Pads():
            if pad.GetNetCode() == gnd.GetNetCode() and pad.HitTest(p, mm(0.3 + 0.25)): return False
    return True
nst = 0
for ix in range(1, 60):
    for iy in range(-1, 21):
        x, y = ix * 3.81 - 1.5, iy * 3.81 + 1.0
        if free(x, y) and not any(t.GetClass() == "PCB_VIA" and abs(pcbnew.ToMM(t.GetPosition().x) - OX - x) < 0.1 and abs(pcbnew.ToMM(t.GetPosition().y) - OY - y) < 0.1 for t in board.GetTracks()):
            v = pcbnew.PCB_VIA(board); v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetPosition(pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))); v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(gnd)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); board.Add(v); nst += 1
print("GND stitching vias", nst)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())

# clusters: pour pieces joined by GND vias / pads. Every cluster other than the one holding the biggest piece gets a via at the first free
# point (0.635 mm grid) lying in one of its pieces and in a piece of the main cluster on the other layer
def clusters():
    pr = {}
    for z in board.Zones():
        if not z.GetIsRuleArea():
            pr[z.GetFirstLayer()] = z.GetFilledPolysList(z.GetFirstLayer())
    par = {}
    def f(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    pts = []
    for t in board.GetTracks():
        if t.GetNetCode() == gnd.GetNetCode() and t.GetClass() == "PCB_VIA":
            pts.append((t.GetPosition(), (pcbnew.F_Cu, pcbnew.B_Cu)))
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetNetCode() == gnd.GetNetCode():
                pts.append((pad.GetPosition(), (pcbnew.F_Cu, pcbnew.B_Cu) if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else (pcbnew.F_Cu,)))
    for k, (pos, lays) in enumerate(pts):
        first = None
        for lay in lays:
            for i in range(pr[lay].OutlineCount()):
                if pr[lay].Contains(pos, i):
                    par.setdefault((lay, i), (lay, i))
                    if first is None: first = (lay, i)
                    else: par[f((lay, i))] = f(first)
    pieces = [(lay, i) for lay in pr for i in range(pr[lay].OutlineCount())]
    for pc in pieces: f(pc)
    area = lambda pc: pr[pc[0]].COutline(pc[1]).BBox().GetWidth() * pr[pc[0]].COutline(pc[1]).BBox().GetHeight()
    main = f(max(pieces, key=area))
    return pr, pieces, f, main
for rnd in range(6):
    pr, pieces, f, main = clusters(); added = 0
    for root in sorted({f(pc) for pc in pieces if f(pc) != main}):
        mine = [pc for pc in pieces if f(pc) == root]
        done = False
        for (lay, i) in mine:
            if done: break
            oth = pcbnew.B_Cu if lay == pcbnew.F_Cu else pcbnew.F_Cu
            mains = [j for (l2, j) in pieces if l2 == oth and f((l2, j)) == main]
            bb = pr[lay].COutline(i).BBox()
            x0, x1 = pcbnew.ToMM(bb.GetX()) - OX, pcbnew.ToMM(bb.GetRight()) - OX
            y0, y1 = pcbnew.ToMM(bb.GetY()) - OY, pcbnew.ToMM(bb.GetBottom()) - OY
            ix = int(x0 / 0.635)
            while not done and ix * 0.635 <= x1:
                iy = int(y0 / 0.635)
                while not done and iy * 0.635 <= y1:
                    x, y = ix * 0.635, iy * 0.635
                    pt_ = pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))
                    if pr[lay].Contains(pt_, i) and any(pr[oth].Contains(pt_, j) for j in mains) and free(x, y, [0.3, 0.22, 0.2, 0.2, 0.2, 0.2][rnd]):
                        v = pcbnew.PCB_VIA(board); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetPosition(pt_)
                        v.SetWidth(mm(0.6)); v.SetDrill(mm(0.3)); v.SetNet(gnd); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                        board.Add(v); added += 1; done = True
                    iy += 1
                ix += 1
    print("cluster vias round", rnd, added, "clusters left", len({f(pc) for pc in pieces}) - 1)
    if not added and rnd >= 3: break
    if added: pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(PCB, board)
print("saved")

subprocess.run([sys.executable, os.path.join(HERE, "render_carrier.py")], check=True)
