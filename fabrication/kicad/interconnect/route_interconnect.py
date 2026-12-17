# -*- coding: utf-8 -*-
"""Exports interconnect.kicad_pcb to a Specctra DSN, runs Freerouting 2.1.0 (Java 21) and imports the session with import_routing.py
(as route_carrier.py).

Run with KiCad's own Python:  "C:/Program Files/KiCad/10.0/bin/python.exe" route_interconnect.py
(Build first: build_interconnect.py.) The net classes (+5V 0.6 mm, 3V3P 0.4 mm; the others 0.25 mm, set here) are in interconnect.kicad_pro,
so pcbnew writes them into the DSN itself. Clearance 0.25 mm in Freerouting (pcbnew rule 0.2 mm). Freerouting does not give the
same result every run: re-run until the DRC is clean.

usage: route_interconnect.py [--passes N]           route everything from scratch (N autorouter passes, default 30)
       route_interconnect.py --reroute NET,NET,...  keep the routing of all other nets, re-route these nets only
"""
import glob, os, re, subprocess, sys, tempfile
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "interconnect.kicad_pcb")
JAR = os.path.expanduser("~/.kicad-mcp/freerouting.jar")
JAVA = (glob.glob("C:/Program Files/Eclipse Adoptium/*/bin/java.exe") or ["java"])[0]
OX, OY, BW, BH = 50.0, 50.0, 100.0, 70.0
tmp = tempfile.mkdtemp()
dsn, ses = os.path.join(tmp, "in.dsn"), os.path.join(tmp, "out.ses")

KEEP = "--reroute" in sys.argv
REROUTE = set(sys.argv[sys.argv.index("--reroute") + 1].split(",")) if KEEP else set()
board = pcbnew.LoadBoard(PCB)
for t in list(board.GetTracks()):
    if not KEEP or t.GetNetname() in REROUTE or t.GetNetname().lstrip("/") in REROUTE:
        board.RemoveNative(t)
for z in list(board.Zones()):                    # GND pours are made after routing (import_routing.py)
    if not z.GetIsRuleArea():
        board.RemoveNative(z)
assert pcbnew.ExportSpecctraDSN(board, dsn)
s = open(dsn, encoding="utf-8").read()
assert "(class Power5V /+5V" in s and "(class Power3V3 /3V3P" in s, "net classes missing from the DSN"
# signals 0.25 mm with 0.25 mm clearance: one track then passes between two 2.54 mm pitch pins (1.7 mm pads, 0.84 mm gap);
# 0.3 / 0.3 left 24 connections unrouted on this board (2026-12-17)
s = s.replace("(clearance 200)", "(clearance 250)")
assert s.count("(width 300)") >= 1
s = s.replace("(width 300)", "(width 250)")
s = re.sub(r"    \(plane /GND \(polygon [^)]*\)\)\n", "", s)
def poly_text(layer, pts):
    return '    (keepout "" (polygon %s 0 %s))\n' % (layer, "  ".join("%d %d" % (round((OX + x) * 1000), round(-(OY + y) * 1000)) for x, y in pts))
# keep tracks 0.55 mm from the board edge (Freerouting keeps only its clearance; KiCad wants 0.5 mm)
E = 0.55
strips = [(0, 0, E, BH), (BW - E, 0, BW, BH), (0, 0, BW, E), (0, BH - E, BW, BH)]
ko = "".join(poly_text(l, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]) for (x0, y0, x1, y1) in strips for l in ("F.Cu", "B.Cu"))
# the U5 spacer cutout (an Edge.Cuts outline inside the footprint H5) with the same margin: a square of 5.2 + 2 x 0.55
hx, hy = 32.4 + 4.5 * 2.54, 36.0 - 10.46
a = 2.6 + E
ko += "".join(poly_text(l, [(hx - a, hy - a), (hx + a, hy - a), (hx + a, hy + a), (hx - a, hy + a)]) for l in ("F.Cu", "B.Cu"))
# no via under the JP1 legends ("JP1", "5V", "3V3" and the two rule lines, build_interconnect.py): a via there cut the silkscreen
# (LVL_VCC and P1_1, 2026-12-17). Tracks may still pass under the text (tented).
VK = [(54.6, 14.4), (67.7, 14.4), (67.7, 19.1), (54.6, 19.1)]
ko += "".join(poly_text(l, VK).replace("(keepout", "(via_keepout", 1) for l in ("F.Cu", "B.Cu"))
j = s.index("    (rule\n      (width 250)")
s = s[:j] + ko + s[j:]
open(dsn, "w", encoding="utf-8").write(s)

MP = sys.argv[sys.argv.index("--passes") + 1] if "--passes" in sys.argv else "30"     # 100 ran for over 10 min (2026-12-17)
print("DSN", dsn, "passes", MP, flush=True)
# -mt 1: Freerouting warns that its multi-threaded optimisation is known to leave clearance violations (2026-12-17)
subprocess.run([JAVA, "-jar", JAR, "-de", dsn, "-do", ses, "-mp", MP, "-mt", "1"], check=True)
subprocess.run([sys.executable, os.path.join(HERE, "import_routing.py"), ses], check=True)
