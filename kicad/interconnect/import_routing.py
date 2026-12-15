# -*- coding: utf-8 -*-
"""Imports a Freerouting session (.ses) into interconnect.kicad_pcb and adds a GND copper pour on B.Cu (and F.Cu), then fills the zones.

Steps used on 2026-12-15 (KiCad's Python, Java 21, Freerouting 2.1.0 in ~/.kicad-mcp/freerouting.jar):
  1. export the DSN:  pcbnew.ExportSpecctraDSN(board, "in.dsn")   (default net class: track 0.3 mm, clearance 0.25 mm, via 1.0 / 0.5)
  2. java -jar freerouting.jar -de in.dsn -do out.ses -mp 40
  3. "C:/Program Files/KiCad/10.0/bin/python.exe" import_routing.py out.ses   (also refreshes pcb.png at the end)
"""
import os, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "interconnect.kicad_pcb")
OX, OY, BW, BH = 50.0, 50.0, 86.0, 78.0
mm = pcbnew.FromMM

board = pcbnew.LoadBoard(PCB)
if len(sys.argv) > 1:
    print("import ses:", pcbnew.ImportSpecctraSES(board, sys.argv[1]))   # (pcbnew returned False here: use the server tool import_ses, then re-run place_interconnect.py and this script without argument)

# remove old zones (idempotent), then one GND pour per copper layer
for z in list(board.Zones()):
    board.RemoveNative(z)
gnd = board.FindNet("/GND")
for layer in (pcbnew.B_Cu, pcbnew.F_Cu):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer); z.SetNet(gnd)
    z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(mm(0.3)); z.SetThermalReliefSpokeWidth(mm(0.4))
    ol = z.Outline(); ol.NewOutline()
    for (x, y) in [(0.3, 0.3), (BW - 0.3, 0.3), (BW - 0.3, BH - 0.3), (0.3, BH - 0.3)]:
        ol.Append(mm(OX + x), mm(OY + y))
    board.Add(z)
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(PCB, board)
print("saved")

# last step: refresh pcb.png (3D render, top view) with kicad-cli, next to the board
import subprocess
KCLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")
subprocess.run([KCLI, "pcb", "render", "--side", "top", "--width", "2000", "--height", "1700", "-o", os.path.join(HERE, "pcb.png"), PCB], check=True)
print("pcb.png updated")
