# -*- coding: utf-8 -*-
"""Exports carrier.kicad_pcb to a Specctra DSN, sets the net classes (+5V 0.6 mm, 3V3P 0.4 mm, the others 0.3 mm, clearance 0.35 mm in Freerouting (pcbnew rule 0.2 mm; Freerouting 2.1 cuts rectangular pads short)),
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

board = pcbnew.LoadBoard(PCB)
assert pcbnew.ExportSpecctraDSN(board, dsn)
s = open(dsn, encoding="utf-8").read()
i = s.index("    (class kicad_default /+5V /3V3P ")
s = s[:i] + s[i:].replace("(class kicad_default /+5V /3V3P ", "(class kicad_default ", 1)
rule_old = "      (rule\n        (width 200)\n        (clearance 200)\n      )\n    )\n  )\n  (wiring"
assert rule_old in s
def cls(name, net, width):
    return ("    (class %s %s\n      (circuit\n        (use_via \"Via[0-1]_600:300_um\")\n      )\n      (rule\n        (width %d)\n        (clearance 350)\n      )\n    )\n"
            % (name, net, width))
s = s.replace(rule_old, "      (rule\n        (width 300)\n        (clearance 350)\n      )\n    )\n" + cls("Power", "/+5V", 600) + cls("Power33", "/3V3P", 400) + "  )\n  (wiring", 1)
open(dsn, "w", encoding="utf-8").write(s)

subprocess.run([JAVA, "-jar", JAR, "-de", dsn, "-do", ses, "-mp", "40"], check=True)
subprocess.run([sys.executable, os.path.join(HERE, "import_routing.py"), ses], check=True)
