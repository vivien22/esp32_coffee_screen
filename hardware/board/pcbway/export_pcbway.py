# -*- coding: utf-8 -*-
"""Exports the PCBWay files of both boards and writes commande.md with values read from the KiCad files (nothing typed by hand).

    "C:/Program Files/KiCad/10.0/bin/python.exe" export_pcbway.py

For each board (kicad/<board>/<board>.kicad_pcb):
  - <board>/ : Gerbers (kicad-cli, Protel extensions, zones checked and refilled) + Excellon drills (PTH and NPTH apart, mm), job file
  - <board>.zip : the same files, for the upload
  - values for commande.md: outline size, thickness, copper layers, track widths, vias, holes counted in the drill files, inner
    cutouts on Edge.Cuts, silkscreen text sizes, and the smallest copper-to-copper spacing (DRC re-run on a copy with a rising
    minimum clearance, 0.01 mm steps, until a clearance violation appears).
The order choices that are not in the KiCad files (finish, colours, quantity...) are fixed text below, from docs/decisions.md.
"""
import collections, glob, json, os, re, shutil, subprocess, sys, tempfile, zipfile
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
KICAD = os.path.normpath(os.path.join(HERE, "..", "kicad"))
CLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")
LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"
BOARDS = ["carrier", "interconnect"]
mm = pcbnew.ToMM

def run(args):
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode not in (0, 5):                     # 5 = DRC found violations (expected during the clearance sweep)
        sys.exit("failed: %s\n%s%s" % (" ".join(args), r.stdout, r.stderr))
    return r

def f2(v):
    return ("%.2f" % v).rstrip("0").rstrip(".") if v != int(v) else "%d" % v

def drill_hits(path):
    """{diameter mm: hits} from an Excellon file written by kicad-cli (decimal mm)."""
    tools, hits, cur = {}, collections.Counter(), None
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        m = re.match(r"T(\d+)C([\d.]+)", line)
        if m: tools[m.group(1)] = float(m.group(2)); continue
        m = re.match(r"T(\d+)$", line)
        if m: cur = m.group(1); continue
        if cur and cur in tools and line.startswith("X"): hits[tools[cur]] += 1
    return hits

def min_spacing(pcb, pro):
    """Largest minimum clearance (0.01 mm steps from 0.15) at which the DRC reports no copper clearance violation."""
    tmp = tempfile.mkdtemp()
    name = os.path.splitext(os.path.basename(pcb))[0]
    shutil.copy(pcb, os.path.join(tmp, name + ".kicad_pcb"))
    for ext in (".kicad_sch", ".kicad_sym", "fp-lib-table", "sym-lib-table"):
        src = os.path.join(os.path.dirname(pcb), ext if ext.endswith("table") else name + ext)
        if os.path.exists(src): shutil.copy(src, tmp)
    base = json.load(open(pro, encoding="utf-8"))
    best, c = None, 0.15
    while c < 0.5:
        base["board"]["design_settings"]["rules"]["min_clearance"] = round(c, 3)
        json.dump(base, open(os.path.join(tmp, name + ".kicad_pro"), "w", encoding="utf-8"), indent=2)
        rep = os.path.join(tmp, "drc.json")
        run([CLI, "pcb", "drc", "--format", "json", "--severity-error", "-o", rep, os.path.join(tmp, name + ".kicad_pcb")])
        v = [x for x in json.load(open(rep, encoding="utf-8"))["violations"] if x["type"] == "clearance"]
        if v: break
        best, c = round(c, 2), c + 0.01
    shutil.rmtree(tmp, ignore_errors=True)
    return best, (round(c, 2), len(v))

def board_values(name):
    d = os.path.join(KICAD, name)
    pcb, pro = os.path.join(d, name + ".kicad_pcb"), os.path.join(d, name + ".kicad_pro")
    b = pcbnew.LoadBoard(pcb)
    ds = b.GetDesignSettings()
    v = {"name": name, "pcb": pcb}
    bb = b.GetBoardEdgesBoundingBox()               # includes the Edge.Cuts line width: remove it
    ew = max(mm(g.GetWidth()) for g in b.GetDrawings() if g.GetLayer() == pcbnew.Edge_Cuts)
    v["size"] = (mm(bb.GetWidth()) - ew, mm(bb.GetHeight()) - ew)
    X0, Y0 = mm(bb.GetX()) + ew / 2, mm(bb.GetY()) + ew / 2
    v["thickness"] = mm(ds.GetBoardThickness())
    v["copper_layers"] = b.GetCopperLayerCount()
    tracks = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
    vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
    v["widths"] = sorted(collections.Counter(round(mm(t.GetWidth()), 3) for t in tracks).items())
    v["vias"] = sorted(collections.Counter((round(mm(x.GetWidth(pcbnew.F_Cu)), 3), round(mm(x.GetDrill()), 3)) for x in vias).items())
    v["nvias"] = len(vias)
    npth = []
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and p.GetDrillSize().x > 0:
                q = p.GetPosition()
                npth.append((f.GetReference(), mm(p.GetDrillSize().x), mm(q.x) - X0, mm(q.y) - Y0))
    v["npth_pads"] = sorted(npth)
    cut = []                                          # Edge.Cuts drawn inside footprints = inner routed cutouts
    for f in b.GetFootprints():
        e = [g for g in f.GraphicalItems() if g.GetLayer() == pcbnew.Edge_Cuts]
        if e:
            r = e[0].GetBoundingBox()
            for g in e[1:]: r.Merge(g.GetBoundingBox())
            w = max(mm(g.GetWidth()) for g in e)
            cut.append((f.GetReference(), mm(r.GetWidth()) - w, mm(r.GetHeight()) - w))
    v["cutouts"] = cut
    sil = [t for t in list(b.GetDrawings()) + [x for f in b.GetFootprints() for x in list(f.GraphicalItems()) + [f.Reference(), f.Value()]]
           if t.GetClass() in ("PCB_TEXT", "PCB_FIELD") and t.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and t.IsVisible()
           and t.GetText().strip()]
    v["silk"] = sorted(collections.Counter((round(mm(t.GetTextHeight()), 2), round(mm(t.GetTextThickness()), 2)) for t in sil).items())
    v["silk_back"] = sum(1 for t in sil if t.GetLayer() == pcbnew.B_SilkS)
    v["spacing"], v["spacing_fail"] = min_spacing(pcb, pro)
    return v

def export(name):
    out = os.path.join(HERE, name)
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(out)
    pcb = os.path.join(KICAD, name, name + ".kicad_pcb")
    run([CLI, "pcb", "export", "gerbers", "--check-zones", "-l", LAYERS, "-o", out + os.sep, pcb])
    run([CLI, "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "--excellon-units", "mm",
         "--drill-origin", "absolute", "-o", out + os.sep, pcb])
    files = sorted(os.listdir(out))
    z = os.path.join(HERE, name + ".zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files: zf.write(os.path.join(out, f), f)
    pth = drill_hits(glob.glob(os.path.join(out, "*-PTH.drl"))[0])
    npth = drill_hits(glob.glob(os.path.join(out, "*-NPTH.drl"))[0])
    return files, pth, npth

def table(v, files, pth, npth):
    W, H = v["size"]
    holes = sum(pth.values()) + sum(npth.values())
    minhole = min(list(pth) + list(npth))
    via_txt = ", ".join("%s mm pad / %s mm drill x %d (annular ring %s mm)" % (f2(p), f2(dr), n, f2((p - dr) / 2)) for (p, dr), n in v["vias"])
    L = ["| Field | Value |", "|---|---|",
         "| Size (bounding rectangle of Edge.Cuts) | **%s x %s mm** |" % (f2(round(W, 2)), f2(round(H, 2))),
         "| Thickness (board setup) | %s mm |" % f2(v["thickness"]),
         "| Copper layers | %d |" % v["copper_layers"],
         "| Minimum hole size | **%s mm** |" % f2(minhole),
         "| Minimum track width | **%s mm** (widths used: %s) |" % (f2(v["widths"][0][0]), ", ".join("%s mm x %d" % (f2(w), n) for w, n in v["widths"])),
         "| Minimum spacing (copper to copper) | **%s mm** (DRC clean at %s, %d clearance violation(s) at %s) |"
         % (f2(v["spacing"]), f2(v["spacing"]), v["spacing_fail"][1], f2(v["spacing_fail"][0])),
         "| Holes (drill files) | **%d**: %d plated + %d non-plated |" % (holes, sum(pth.values()), sum(npth.values())),
         "| Plated holes by size | %s |" % ", ".join("%s mm x %d" % (f2(k), pth[k]) for k in sorted(pth)),
         "| Non-plated holes | %s |" % (", ".join("%s mm x %d" % (f2(k), npth[k]) for k in sorted(npth)) or "none"),
         "| Vias | %d: %s |" % (v["nvias"], via_txt or "none"),
         "| Inner cutouts (Edge.Cuts, routed, not plated) | %s |" % (", ".join("%s %s x %s mm" % (r, f2(round(w, 2)), f2(round(h, 2))) for r, w, h in v["cutouts"]) or "none"),
         "| Silkscreen texts (height / stroke) | %s; %s on the back |" % (", ".join("%s / %s mm x %d" % (f2(h), f2(t), n) for (h, t), n in v["silk"]), v["silk_back"] or "none"),
         "| Files | `%s/` (%s), `%s.zip` |" % (v["name"], ", ".join(files), v["name"])]
    nh = ["  - %s: %s mm at (%s, %s) (from the top-left corner of the outline)" % (r, f2(dd), f2(round(x, 2)), f2(round(y, 2))) for r, dd, x, y in v["npth_pads"]]
    return "\n".join(L) + ("\n\nNon-plated holes:\n" + "\n".join(nh) if nh else "")

HEAD = """# PCBWay order sheet ({date})

Written by `export_pcbway.py` ({run}): every value of the board tables is read from the KiCad files
(`kicad/carrier/`, `kicad/interconnect/`) or counted in the drill files exported here. Do not edit the
tables by hand: re-run the script after any change to a board. **Both boards are ordered (stated by Vivien on 2026-12-23), not received yet.**

Two boards, **5 of each**, standard lead time, ordered separately (a second design in the same order costs about 5 $ more, see
`docs/carrier_spec.md`).

## Order choices (not in the KiCad files; `docs/decisions.md`)
| PCBWay field | Value |
|---|---|
| Board type | Single pieces |
| Material | FR-4 |
| Copper weight | 1 oz (outer layers) |
| Surface finish | HASL, **lead-free** (chosen 2026-12-15) |
| Solder mask | Green |
| Silkscreen | White |
| Via process | Tenting: vias **covered with solder mask** |
| Outline | One single piece, closed contour on Edge.Cuts, no V-cut, no panel |
| Quantity | 5 |
| Lead time | Standard |
"""

TAIL = """
## Remarks to paste in the order form
Carrier:

> The 4 mounting holes (2.7 mm) are non-plated: please keep them non-plated.

Interconnect:

> The 4 mounting holes (4 mm) are non-plated: please keep them non-plated. Besides the outer contour, Edge.Cuts holds one
> inner cutout, a 5.2 x 5.2 mm rounded square: please route it out (not plated).

## Checked against PCBWay's rules (2026-12-17)
Read on https://www.pcbway.com/capabilities.html (2-layer FR-4, 1 oz); read it again if the order comes much later.

| Item | Ours | PCBWay |
|---|---|---|
| Track / spacing | 0.25 / 0.25 mm (carrier 0.3 / 0.3) | standard 0.1 / 0.1 mm; advanced, normal process: 5 / 6 mil (0.13 / 0.15 mm) |
| Via drill | 0.3 mm | 0.15 mm (standard), 0.2 mm (advanced, normal) |
| Via annular ring | 0.15 mm | 0.15 mm (standard table), 5 mil = 0.13 mm (advanced, normal) |
| Silkscreen height / stroke | 0.8 / 0.15 mm | 0.8 / 0.15 mm (at the minimum) |
| Copper to board edge | at least 0.5 mm (DRC rule) | 0.25 mm (advanced, normal, CNC routed) |
| Inner cutout | 5.2 x 5.2 mm, corner radius 1.6 mm | non-plated slot at least 0.8 mm wide |

No fallback to 0.7 / 0.35 mm vias is needed. Some footprint outlines on the silkscreen are drawn 0.12 mm wide: the page gives
no minimum for lines, they may print faintly (cosmetic).

## Before ordering
1. Look at both zips in PCBWay's Gerber viewer (outline closed, cutout present, silkscreen readable). A local check of the
   zips on 2026-12-17 found closed outlines, the cutout present and a readable silkscreen.
2. **JST XH drills 0.95 mm** (posts 0.64 mm square): JST's recommended value, snug by design; say so if PCBWay asks.
"""

if __name__ == "__main__":
    import datetime
    parts = []
    for name in BOARDS:
        files, pth, npth = export(name)
        v = board_values(name)
        title = {"carrier": "Board 1: carrier", "interconnect": "Board 2: interconnect"}[name]
        parts.append("\n## %s (`kicad/%s/%s.kicad_pcb`)\n%s\n" % (title, name, name, table(v, files, pth, npth)))
        print(name, "ok:", len(files), "files, spacing", v["spacing"])
    today = datetime.date.today().isoformat()
    txt = HEAD.format(date=today, run=today) + "".join(parts) + TAIL
    with open(os.path.join(HERE, "commande.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print("commande.md written")
