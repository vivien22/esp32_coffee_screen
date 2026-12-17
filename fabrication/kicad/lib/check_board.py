# -*- coding: utf-8 -*-
"""Measures a built board against the minimum distances of docs/carrier_spec.md (2026-12-17, KiCad step 2) and lists the drills.

    "C:/Program Files/KiCad/10.0/bin/python.exe" check_board.py <board.kicad_pcb> <OX> <OY> [x,y,r ...]
The optional x,y,r are screw heads / spacer bases (board mm). Measured on the pad copper of the KiCad footprints:
  pad to pad 0.55 mm (0.47 between neighbouring XIAO half-holes, Seeed's pitch; not inside a solder jumper, bridged on purpose), pad to board edge 1.0 mm, pad to screw head 0.75 mm
  (spec: part to screw head). Bodies and modules are checked by the placement scripts (--check), whose positions the board uses.
Exit code 1 if a pad distance fails.
"""
import sys, math
import pcbnew

path, OX, OY = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
heads = [tuple(float(v) for v in a.split(",")) for a in sys.argv[4:]]
b = pcbnew.LoadBoard(path)
TOMM = pcbnew.ToMM

def poly(pad):
    sp = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(sp, pcbnew.F_Cu, 0, pcbnew.FromMM(0.002), pcbnew.ERROR_INSIDE)
    ch = sp.COutline(0)
    return [(TOMM(ch.CPoint(i).x) - OX, TOMM(ch.CPoint(i).y) - OY) for i in range(ch.PointCount())]

def seg_d(p, a, c):
    vx, vy = c[0] - a[0], c[1] - a[1]
    L = vx * vx + vy * vy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L))
    return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)

def chain_d(p, pts):
    return min(seg_d(p, pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts)))

pads = []
for fp in b.GetFootprints():
    for pd in fp.Pads():
        if pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: continue
        pts = poly(pd)
        c = pd.GetPosition()
        pads.append((fp.GetReference(), pd.GetNumber(), pts, pts, (TOMM(c.x) - OX, TOMM(c.y) - OY), pd))

def gap(a, b_):
    return min(min(chain_d(p, a[2]) for p in b_[3]), min(chain_d(p, b_[2]) for p in a[3]))

res, bad = [], []
for i in range(len(pads)):
    for j in range(i + 1, len(pads)):
        a, c = pads[i], pads[j]
        if math.dist(a[4], c[4]) > 6: continue
        if a[0] == c[0] and "SolderJumper" in a[5].GetParentFootprint().GetFPIDAsString(): continue   # gaps meant to be bridged
        g = gap(a, c)
        lim = 0.47 if a[0] == c[0] == "U1" else 0.55
        res.append((g, "%s.%s / %s.%s" % (a[0], a[1], c[0], c[1]), lim))
        if g < lim - 1e-3: bad.append(res[-1])
res.sort()
print("pad to pad, smallest:")
for g, n, lim in [r for r in res if r[2] < 0.5][:2] + [r for r in res if r[2] >= 0.5][:5]:
    print("  %.2f mm  %s  (min %.2f)" % (g, n, lim))

outl = pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(outl, False)
ech = outl.COutline(0)
edge = [(TOMM(ech.CPoint(i).x) - OX, TOMM(ech.CPoint(i).y) - OY) for i in range(ech.PointCount())]
eds = sorted((min(chain_d(p, edge) for p in a[3]), "%s.%s" % (a[0], a[1])) for a in pads)
print("pad to board edge, smallest:", ", ".join("%.2f %s" % e for e in eds[:4]), "(min 1.0)")
for e in eds:
    if e[0] < 1.0 - 1e-3: bad.append((e[0], e[1] + " to edge", 1.0))
if heads:
    hd = []
    for (x, y, r) in heads:
        for a in pads:
            if math.dist(a[4], (x, y)) > r + 5: continue
            d = min(math.dist(p, (x, y)) for p in a[3]) - r
            hd.append((d, "%s.%s / head (%g, %g)" % (a[0], a[1], x, y)))
    hd.sort()
    print("pad to screw head, smallest:", ", ".join("%.2f %s" % h for h in hd[:3]), "(min 0.75)")
    for h in hd:
        if h[0] < 0.75 - 1e-3: bad.append((h[0], h[1], 0.75))

drills = {}
for fp in b.GetFootprints():
    for pd in fp.Pads():
        if pd.GetDrillSize().x == 0: continue
        k = (fp.GetReference(), "NPTH" if pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else "PTH")
        ds = pd.GetDrillSize()
        drills.setdefault(k, set()).add("%.2f" % TOMM(ds.x) if ds.x == ds.y else "%.2fx%.2f" % (TOMM(ds.x), TOMM(ds.y)))
by = {}
for (ref, kind), ds in drills.items():
    by.setdefault((kind, ",".join(sorted(ds))), []).append(ref)
print("drills:")
for (kind, ds), refs in sorted(by.items()):
    print("  %s %s mm: %s" % (kind, ds, " ".join(sorted(refs, key=lambda r: (r.rstrip("0123456789"), int("0" + r.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")))))))
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
print("vias: %d (%s)" % (len(vias), ", ".join(sorted({"%.2f/%.2f" % (TOMM(v.GetWidth(pcbnew.F_Cu)), TOMM(v.GetDrillValue())) for v in vias}))))
print("PAD CLEARANCES:", "OK" if not bad else "FAIL %s" % bad)
sys.exit(1 if bad else 0)
