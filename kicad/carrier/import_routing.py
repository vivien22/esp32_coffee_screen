# -*- coding: utf-8 -*-
"""Imports a Freerouting session (.ses) into carrier.kicad_pcb with its own small parser (pcbnew's ImportSpecctraSES and the MCP
import_ses both returned False on 2026-12-15), adds the GND pours (B.Cu, and F.Cu with the XIAO keep-out) and refreshes pcb.png.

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
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(PCB, board)
print("saved")

KCLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")
subprocess.run([KCLI, "pcb", "render", "--side", "top", "--width", "1600", "--height", "1500", "-o", os.path.join(HERE, "pcb.png"), PCB], check=True)
print("pcb.png updated")
