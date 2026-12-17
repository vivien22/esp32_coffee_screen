# -*- coding: utf-8 -*-
"""Exports carrier.kicad_pcb to a Specctra DSN, runs Freerouting 2.1.0 (Java 21) and imports the session with import_routing.py.

Run with KiCad's own Python:  "C:/Program Files/KiCad/10.0/bin/python.exe" route_carrier.py
(Build first: build_carrier.py.) The net classes (+5V and 5V_XIAO 0.6 mm, 3V3P and 3V3 0.4 mm, the others 0.3 mm) are in
carrier.kicad_pro since 2026-12-17, so pcbnew writes them into the DSN itself. Clearance 0.3 mm in Freerouting (pcbnew rule
0.2 mm; Freerouting 2.1 cuts rectangular pads short). The XIAO rule area (no copper on F.Cu under the module) is exported as a
keep-out.

usage: route_carrier.py                        route everything from scratch (GND routed as a normal net, edge keep-out)
       route_carrier.py --reroute NET,NET,...  keep the routing of all other nets, re-route these nets only
"""
import glob, os, re, subprocess, sys, tempfile
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "carrier.kicad_pcb")
JAR = os.path.expanduser("~/.kicad-mcp/freerouting.jar")
JAVA = (glob.glob("C:/Program Files/Eclipse Adoptium/*/bin/java.exe") or ["java"])[0]
OX, OY = 50.0, 60.0
tmp = tempfile.mkdtemp()
dsn, ses = os.path.join(tmp, "in.dsn"), os.path.join(tmp, "out.ses")

KEEP = "--reroute" in sys.argv
REROUTE = set(sys.argv[sys.argv.index("--reroute") + 1].split(",")) if KEEP else set()
board = pcbnew.LoadBoard(PCB)
# tracks already on the board would be written as protected wires: export a copy without them (the file is not touched)
for t in list(board.GetTracks()):
    if not KEEP or t.GetNetname() in REROUTE or t.GetNetname().lstrip("/") in REROUTE:
        board.RemoveNative(t)
for z in list(board.Zones()):                    # GND pours are made after routing (import_routing.py)
    if not z.GetIsRuleArea():
        board.RemoveNative(z)
assert pcbnew.ExportSpecctraDSN(board, dsn)
s = open(dsn, encoding="utf-8").read()
assert "(class Power5V /+5V /5V_XIAO" in s and "(class Power3V3 /3V3 /3V3P" in s, "net classes missing from the DSN"
s = s.replace("(clearance 200)", "(clearance 300)")
s = re.sub(r"    \(plane /GND \(polygon [^)]*\)\)\n", "", s)
# keep tracks 0.55 mm away from the board edge (Freerouting 2.1 only keeps its normal clearance there; KiCad wants 0.5 mm)
E = 0.55
strips = [(0, 0, E, 68), (58 - E, 0, 58, 68), (0, 0, 8, E), (50, 0, 58, E), (8, -7, 8 + E, 0), (50 - E, -7, 50, 0), (8, -7, 50, -7 + E),
          (0, 68 - E, 8, 68), (50, 68 - E, 58, 68), (8, 68, 8 + E, 75), (50 - E, 68, 50, 75), (8, 75 - E, 50, 75)]
def strip_text(layer, x0, y0, x1, y1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return '    (keepout "" (polygon %s 0 %s))\n' % (layer, "  ".join("%d %d" % (round((OX + x) * 1000), round(-(OY + y) * 1000)) for x, y in pts))
ko = "".join(strip_text(l, *r) for r in strips for l in ("F.Cu", "B.Cu"))
j = s.index("    (rule\n      (width 300)")
s = s[:j] + ko + s[j:]
open(dsn, "w", encoding="utf-8").write(s)

subprocess.run([JAVA, "-jar", JAR, "-de", dsn, "-do", ses, "-mp", "100"], check=True)
subprocess.run([sys.executable, os.path.join(HERE, "import_routing.py"), ses], check=True)
