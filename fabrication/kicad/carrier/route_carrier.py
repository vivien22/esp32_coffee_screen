# -*- coding: utf-8 -*-
"""Exports carrier.kicad_pcb to a Specctra DSN, sets the net classes (+5V 0.6 mm, 3V3P 0.4 mm, the others 0.3 mm, clearance 0.3 mm in Freerouting (pcbnew rule 0.2 mm; Freerouting 2.1 cuts rectangular pads short)),
runs Freerouting 2.1.0 (Java 21) and imports the session with import_routing.py.

Run with KiCad's own Python:  "C:/Program Files/KiCad/10.0/bin/python.exe" route_carrier.py
(Place first: place_carrier.py. The XIAO rule area (no copper on F.Cu under the module) is exported as a keep-out.)
"""
import glob, os, subprocess, sys, tempfile
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "carrier.kicad_pcb")
JAR = os.path.expanduser("~/.kicad-mcp/freerouting.jar")
JAVA = (glob.glob("C:/Program Files/Eclipse Adoptium/*/bin/java.exe") or ["java"])[0]
tmp = tempfile.mkdtemp()
dsn, ses = os.path.join(tmp, "in.dsn"), os.path.join(tmp, "out.ses")

# usage: route_carrier.py                      route everything from scratch (GND routed as a normal net, edge keep-out)
#        route_carrier.py --reroute NET,NET,...  keep the routing of all other nets (protected wires), re-route these nets only,
#                                                GND as a plane (the pours are exported as planes), no edge keep-out
KEEP = "--reroute" in sys.argv
REROUTE = set(sys.argv[sys.argv.index("--reroute") + 1].split(",")) if KEEP else set()
board = pcbnew.LoadBoard(PCB)
# pcbnew writes the tracks already on the board into the DSN as protected wires: Freerouting would keep them (stale routes of an
# earlier placement). Export a copy without any track or via (the file on disk is not touched).
for t in list(board.GetTracks()):
    if not KEEP or t.GetNetname() in REROUTE or t.GetNetname().lstrip("/") in REROUTE:
        board.RemoveNative(t)
assert pcbnew.ExportSpecctraDSN(board, dsn)
s = open(dsn, encoding="utf-8").read()
i = s.index("    (class kicad_default /+5V /3V3P ")
s = s[:i] + s[i:].replace("(class kicad_default /+5V /3V3P ", "(class kicad_default ", 1)
rule_old = "      (rule\n        (width 200)\n        (clearance 200)\n      )\n    )\n  )\n  (wiring"
assert rule_old in s
def cls(name, net, width):
    return ("    (class %s %s\n      (circuit\n        (use_via \"Via[0-1]_600:300_um\")\n      )\n      (rule\n        (width %d)\n        (clearance 300)\n      )\n    )\n"
            % (name, net, width))
s = s.replace(rule_old, "      (rule\n        (width 300)\n        (clearance 300)\n      )\n    )\n" + cls("Power", "/+5V", 600) + cls("Power33", "/3V3P", 400) + "  )\n  (wiring", 1)
# no (plane /GND ...): with the pours exported as planes Freerouting assumes every GND pad is joined by them, and leaves pockets of the
# pours cut off by tracks (pads with no GND track at all). Route GND as a normal net; the pours are added afterwards.
import re
if not KEEP:
    s = re.sub(r"    \(plane /GND \(polygon [^)]*\)\)\n", "", s)
    assert "(plane /GND" not in s
# keep tracks 0.55 mm away from the board edge (Freerouting 2.1 only keeps its normal clearance there; KiCad wants 0.5 mm to the copper edge)
E = 0.55
strips = [(0, 0, E, 68), (58 - E, 0, 58, 68), (0, 0, 8, E), (50, 0, 58, E), (8, -7, 8 + E, 0), (50 - E, -7, 50, 0), (8, -7, 50, -7 + E),
          (0, 68 - E, 8, 68), (50, 68 - E, 58, 68), (8, 68, 8 + E, 75), (50 - E, 68, 50, 75), (8, 75 - E, 50, 75)]
def strip_text(layer, x0, y0, x1, y1):
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return '    (keepout "" (polygon %s 0 %s))\n' % (layer, "  ".join("%d %d" % (round((50 + x) * 1000), round(-(60 + y) * 1000)) for x, y in pts))
ko = "".join(strip_text(l, *r) for r in strips for l in ("F.Cu", "B.Cu"))
j = s.index("    (rule\n      (width 200)")
s = s[:j] + ko + s[j:]
open(dsn, "w", encoding="utf-8").write(s)

subprocess.run([JAVA, "-jar", JAR, "-de", dsn, "-do", ses, "-mp", "100"], check=True)
subprocess.run([sys.executable, os.path.join(HERE, "import_routing.py"), ses], check=True)
