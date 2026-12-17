# -*- coding: utf-8 -*-
"""Shared helpers for build_carrier.py and build_interconnect.py (KiCad step 2, 2026-12-17).

One table per board gives every part (reference, value, symbol, footprint, pin -> net). From it:
  write_schematic()  writes the .kicad_sch: each symbol on a grid, a short wire and a net label on every connected pin, a no-connect
                     flag on the others, PWR_FLAG where a supply has no driver. The schematic and the board come from the same
                     table, so they agree by construction; kicad-cli ERC and the DRC schematic-parity test check it again.
  Board helpers      new footprints from the libraries, nets, placement by two pads (the rotation is found, not assumed).
Run the build scripts with KiCad's own Python ("C:/Program Files/KiCad/10.0/bin/python.exe").
"""
import os, re, uuid, json

KICAD = "C:/Program Files/KiCad/10.0"
SYMDIR = KICAD + "/share/kicad/symbols"
FPDIR = KICAD + "/share/kicad/footprints"
HERE = os.path.dirname(os.path.abspath(__file__))

def uid(): return str(uuid.uuid4())
def f(v): return ("%.4f" % v).rstrip("0").rstrip(".") if abs(v) > 1e-9 else "0"

# ---------------------------------------------------------------- s-expressions
def tokens(text):
    return re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', text)

def parse(text):
    toks = tokens(text); pos = 0
    def node():
        nonlocal pos
        out = []
        while pos < len(toks):
            t = toks[pos]; pos += 1
            if t == "(": out.append(node())
            elif t == ")": return out
            else: out.append(t[1:-1] if t.startswith('"') else t)
        return out
    return node()

def block(text, start):
    """Text of the balanced (...) starting at index start."""
    depth = 0; i = start; instr = False
    while i < len(text):
        c = text[i]
        if instr:
            if c == "\\": i += 1
            elif c == '"': instr = False
        elif c == '"': instr = True
        elif c == "(": depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0: return text[start:i + 1]
        i += 1
    raise ValueError("unbalanced")

_libcache = {}
def lib_symbol(lib_id, local_libs):
    """(raw text renamed to lib_id, parsed tree) of one library symbol."""
    lib, name = lib_id.split(":")
    path = local_libs.get(lib, SYMDIR + "/" + lib + ".kicad_sym")
    if path not in _libcache:
        _libcache[path] = open(path, encoding="utf-8").read()
    s = _libcache[path]
    m = re.search(r'\n\s*\(symbol "%s"' % re.escape(name), s)
    raw = block(s, s.index("(", m.start()))
    assert "(extends" not in raw, lib_id + " extends another symbol: not handled"
    raw = raw.replace('(symbol "%s"' % name, '(symbol "%s"' % lib_id, 1)
    return raw, parse(raw)[0]

def sym_pins(tree):
    """pin number -> (x, y, angle, type, name), units 0 / 1 and body style 0 / 1 only."""
    pins = {}
    name = tree[1].split(":")[-1]
    for sub in tree:
        if isinstance(sub, list) and sub and sub[0] == "symbol":
            m = re.match(re.escape(name) + r"_(\d+)_(\d+)$", sub[1])
            if not m or int(m.group(1)) > 1 or int(m.group(2)) > 1: continue
            for p in sub:
                if isinstance(p, list) and p and p[0] == "pin":
                    at = [q for q in p if isinstance(q, list) and q[0] == "at"][0]
                    nm = [q for q in p if isinstance(q, list) and q[0] == "name"][0][1]
                    num = [q for q in p if isinstance(q, list) and q[0] == "number"][0][1]
                    pins[num] = (float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0, p[1], nm)
    return pins

def sym_props(tree):
    out = {}
    for p in tree:
        if isinstance(p, list) and p and p[0] == "property":
            at = [q for q in p if isinstance(q, list) and q[0] == "at"][0]
            eff = [q for q in p if isinstance(q, list) and q[0] == "effects"]
            hide = any(isinstance(q, list) and q[0] == "hide" and q[1] == "yes" for q in p) or \
                   bool(eff and any(isinstance(q, list) and q[0] == "hide" for q in eff[0])) or (eff and "hide" in eff[0])
            out[p[1]] = (float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0, hide, p[2])
    return out

# ---------------------------------------------------------------- schematic
def write_schematic(path, project, parts, title, rev, date, local_libs, power_flags=(), comments=()):
    """parts: list of dicts ref, value, lib_id, footprint, nets {pin: net or None}, uuid (filled here), descr (optional)."""
    root = uid()
    syms, raws = {}, {}
    for p in parts:
        if p["lib_id"] not in raws:
            raw, tree = lib_symbol(p["lib_id"], local_libs)
            raws[p["lib_id"]] = raw; syms[p["lib_id"]] = tree
    # power flags as parts
    allp = list(parts)
    for i, net in enumerate(power_flags):
        if "power:PWR_FLAG" not in raws:
            raw, tree = lib_symbol("power:PWR_FLAG", local_libs); raws["power:PWR_FLAG"] = raw; syms["power:PWR_FLAG"] = tree
        allp.append(dict(ref="#FLG%02d" % (i + 1), value="PWR_FLAG", lib_id="power:PWR_FLAG", footprint="", nets={"1": net}, flag=True))
    # grid layout (shelf packing), 2.54 mm grid
    G = 2.54
    def snap(v): return round(v / G) * G
    x, y, rowh, W = 25.4, 30.48, 0.0, 380.0
    items = []
    for p in allp:
        pins = sym_pins(syms[p["lib_id"]])
        for k in p["nets"]:
            assert k in pins, "%s: no pin %s in %s" % (p["ref"], k, p["lib_id"])
        for k in pins:
            assert k in p["nets"], "%s: pin %s (%s) not in the table (use None for no connection)" % (p["ref"], k, pins[k][4])
        L = max([len(n or "") for n in p["nets"].values()] + [1]) * 1.0 + 2 * G
        xs = [q[0] for q in pins.values()] + [-2.54, 2.54]; ys = [-q[1] for q in pins.values()] + [-2.54, 2.54]
        x0, x1, y0, y1 = min(xs) - L, max(xs) + L, min(ys) - L - 2.5, max(ys) + L + 2.5
        w, h = x1 - x0, y1 - y0
        if x + w > W:
            x, y, rowh = 25.4, y + rowh, 0.0
        sx, sy = snap(x - x0), snap(y - y0)
        items.append((p, pins, sx, sy))
        x += w + 5; rowh = max(rowh, h + 5)
    height = y + rowh
    paper = "A3" if height < 280 else "A2" if height < 400 else "A1"
    out = ['(kicad_sch\n\t(version 20260101)\n\t(generator "eeschema")\n\t(generator_version "10.0")\n\t(uuid "%s")\n\t(paper "%s")\n' % (root, paper)]
    out.append('\t(title_block\n\t\t(title "%s")\n\t\t(date "%s")\n\t\t(rev "%s")\n' % (title, date, rev))
    for i, c in enumerate(comments[:9]):
        out.append('\t\t(comment %d "%s")\n' % (i + 1, c))
    out.append('\t)\n\t(lib_symbols\n')
    for lid in sorted(raws):
        out.append("\t\t" + raws[lid] + "\n")
    out.append("\t)\n")
    nets_seen = {}
    for (p, pins, sx, sy) in items:
        p["uuid"] = uid()
        p["pinnames"] = {k: v[4] for k, v in pins.items()}
        props = sym_props(syms[p["lib_id"]])
        p["fields"] = {}
        s = ['\t(symbol\n\t\t(lib_id "%s")\n\t\t(at %s %s 0)\n\t\t(unit 1)\n\t\t(body_style 1)\n\t\t(exclude_from_sim no)\n'
             '\t\t(in_bom %s)\n\t\t(on_board %s)\n\t\t(in_pos_files yes)\n\t\t(dnp %s)\n\t\t(uuid "%s")\n'
             % (p["lib_id"], f(sx), f(sy), "no" if p.get("flag") else "yes", "no" if p.get("flag") else "yes",
                "yes" if p.get("dnp") else "no", p["uuid"])]
        vals = {"Reference": p["ref"], "Value": p["value"], "Footprint": p.get("footprint", ""),
                "Datasheet": p.get("datasheet", props.get("Datasheet", (0, 0, 0, True, ""))[4]),
                "Description": p.get("descr", props.get("Description", (0, 0, 0, True, ""))[4])}
        p["fields"] = {"Datasheet": vals["Datasheet"], "Description": vals["Description"]}
        for k in ("Reference", "Value", "Footprint", "Datasheet", "Description"):
            px_, py_, pa, hide, _ = props.get(k, (0, 0, 0, True, ""))
            if k == "Reference" and p.get("flag"): hide = True
            s.append('\t\t(property "%s" "%s"\n\t\t\t(at %s %s %s)\n%s\t\t\t(effects (font (size 1.27 1.27)))\n\t\t)\n'
                     % (k, vals[k].replace('"', "'"), f(sx + px_), f(sy - py_), f(pa), "\t\t\t(hide yes)\n" if hide else ""))
        for k in sorted(pins):
            s.append('\t\t(pin "%s" (uuid "%s"))\n' % (k, uid()))
        s.append('\t\t(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))\n\t)\n' % (project, root, p["ref"]))
        out.append("".join(s))
        for k, (px_, py_, pa, ptype, pname) in pins.items():
            ex, ey = sx + px_, sy - py_
            net = p["nets"][k]
            if net is None:
                out.append('\t(no_connect (at %s %s) (uuid "%s"))\n' % (f(ex), f(ey), uid()))
                continue
            nets_seen.setdefault(net, []).append(p["ref"] + "." + k)
            d = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[int(round(pa)) % 360]
            lx, ly = ex + d[0] * G, ey + d[1] * G
            out.append('\t(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))\n' % (f(ex), f(ey), f(lx), f(ly), uid()))
            ang, just = {(-1, 0): (180, "right bottom"), (1, 0): (0, "left bottom"), (0, -1): (90, "left bottom"), (0, 1): (270, "right bottom")}[d]
            out.append('\t(label "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s"))\n' % (net, f(lx), f(ly), ang, just, uid()))
    out.append('\t(sheet_instances (path "/" (page "1")))\n\t(embedded_fonts no)\n)\n')
    open(path, "w", encoding="utf-8", newline="\n").write("".join(out))
    single = {n: v for n, v in nets_seen.items() if len(v) < 2}
    assert not single, "nets with one pin only: %s" % single
    return nets_seen

# ---------------------------------------------------------------- board
def fp_path(fpid, local):
    lib, name = fpid.split(":")
    return local.get(lib, FPDIR + "/" + lib + ".pretty"), name

def add_footprints(pcbnew, board, parts, local_fp, netprefix="/"):
    nets = {}
    def net(n):
        if n not in nets:
            ni = pcbnew.NETINFO_ITEM(board, netprefix + n); board.Add(ni); nets[n] = ni
        return nets[n]
    for p in parts:
        if not p.get("footprint"): continue
        libpath, name = fp_path(p["footprint"], local_fp)
        fp = pcbnew.FootprintLoad(libpath, name)
        assert fp is not None, p["footprint"]
        lib = p["footprint"].split(":")[0]
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(p["ref"]); fp.SetValue(p["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + p["uuid"]))
        for k, v in p.get("fields", {}).items():
            fp.SetField(k, v.replace('"', "'"))
        board.Add(fp)
        pads = {pd.GetNumber() for pd in fp.Pads()}
        for pd in fp.Pads():
            num = pd.GetNumber()
            if num not in p["nets"]: continue
            n = p["nets"][num]
            if n is not None:
                pd.SetNet(net(n))
            else:                                   # the name eeschema gives to a pin with a no-connect flag
                nm = p["pinnames"][num]
                ni = pcbnew.NETINFO_ITEM(board, "unconnected-(%s-%s-Pad%s)" % (p["ref"], nm if nm and nm != "~" else "", num))
                board.Add(ni); pd.SetNet(ni)
        missing = set(k for k, v in p["nets"].items() if v is not None) - pads
        assert not missing, "%s: pins %s have no pad in %s" % (p["ref"], missing, p["footprint"])
    return nets

def place2(pcbnew, board, OX, OY, ref, pa, a, pb=None, b=None, tol=0.06, rot=None):
    """Puts footprint ref so that pad pa lands on a = (x, y) (board mm) and, if given, pad pb on b. Tries the four rotations."""
    fp = board.FindFootprintByReference(ref)
    best = None
    for r in ([rot] if rot is not None else (0, 90, 180, 270)):
        fp.SetOrientationDegrees(r); fp.SetPosition(pcbnew.VECTOR2I(0, 0))
        p0 = fp.FindPadByNumber(pa).GetPosition()
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(OX + a[0]) - p0.x, pcbnew.FromMM(OY + a[1]) - p0.y))
        if pb is None:
            return 0.0
        q = fp.FindPadByNumber(pb).GetPosition()
        err = ((pcbnew.ToMM(q.x) - OX - b[0]) ** 2 + (pcbnew.ToMM(q.y) - OY - b[1]) ** 2) ** 0.5
        if best is None or err < best[0]: best = (err, r)
    fp.SetOrientationDegrees(best[1]); fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    p0 = fp.FindPadByNumber(pa).GetPosition()
    fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(OX + a[0]) - p0.x, pcbnew.FromMM(OY + a[1]) - p0.y))
    assert best[0] < tol, "%s: pad %s misses its place by %.3f mm" % (ref, pb, best[0])
    return best[0]

def set_netclasses(pro_path, classes, default_width=0.3, default_clear=0.2):
    """classes: list of (name, width, clearance, [net names]). Writes them into the .kicad_pro (KiCad 10 format)."""
    p = json.load(open(pro_path, encoding="utf-8"))
    ns = p["net_settings"]
    base = [c for c in ns["classes"] if c["name"] == "Default"][0]
    base["track_width"] = default_width; base["clearance"] = default_clear
    out = [base]
    for i, (name, w, cl, nets) in enumerate(classes):
        c = dict(base); c["name"] = name; c["track_width"] = w; c["clearance"] = cl; c["priority"] = i
        out.append(c)
    ns["classes"] = out
    ns["netclass_assignments"] = {n: [name] for (name, w, cl, nets) in classes for n in nets}
    ns["netclass_patterns"] = [{"netclass": name, "pattern": n} for (name, w, cl, nets) in classes for n in nets]
    json.dump(p, open(pro_path, "w", encoding="utf-8", newline="\n"), indent=2)

def add_logo(pcbnew, board, OX, OY, png, x, y, w, ref="LOGO1", pxmm=0.15):
    """Coffee cup logo on F.SilkS (from interconnect/place_interconnect.py, 2026-12-15): bright pixels solid, medium ones in stripes.
    (x, y) = top-left corner on the board (mm), w = width (mm). Returns the height."""
    from PIL import Image
    img = Image.open(png).convert("L")
    nx = int(round(w / pxmm)); ny = int(round(w * img.size[1] / img.size[0] / pxmm))
    img = img.resize((nx, ny), Image.LANCZOS)
    def P(a, b): return pcbnew.VECTOR2I(pcbnew.FromMM(OX + a), pcbnew.FromMM(OY + b))
    lg = pcbnew.FOOTPRINT(board)
    lg.SetReference(ref); lg.SetValue("coffee cup (silkscreen)")
    lg.Reference().SetVisible(False); lg.Value().SetVisible(False)
    lg.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY)
    lg.SetPosition(P(x, y)); board.Add(lg)
    for j in range(ny):
        on = [(v > 150) or (110 < v <= 150 and j % 4 < 2) for v in (img.getpixel((i, j)) for i in range(nx))]
        i = 0
        while i < nx:
            if on[i]:
                k = i
                while k < nx and on[k]: k += 1
                sh = pcbnew.PCB_SHAPE(lg); sh.SetShape(pcbnew.SHAPE_T_RECT); sh.SetLayer(pcbnew.F_SilkS)
                sh.SetFilled(True); sh.SetWidth(0)
                sh.SetStart(P(x + i * pxmm, y + j * pxmm)); sh.SetEnd(P(x + k * pxmm, y + (j + 1) * pxmm)); lg.Add(sh)
                i = k
            else:
                i += 1
    return ny * pxmm
