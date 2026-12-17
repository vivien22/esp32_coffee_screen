# -*- coding: utf-8 -*-
"""Renders carrier.kicad_pcb to PNG with kicad-cli, with and without the components:
   pcb.png / pcb_bottom.png            top and bottom views with the 3D models of the parts
   pcb_bare.png / pcb_bare_bottom.png  the same views with the 3D models removed (copper, pads, silkscreen, holes only: the names of the
                                       resistors and capacitors, which sit under the parts, can be read)
Run with KiCad's own Python:  "C:/Program Files/KiCad/10.0/bin/python.exe" render_carrier.py
(import_routing.py calls it at its end.)
"""
import os, shutil, subprocess, sys, tempfile
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "carrier.kicad_pcb")
KCLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")

def render(board_path, side, out, width=1600, height=1500):
    subprocess.run([KCLI, "pcb", "render", "--side", side, "--width", str(width), "--height", str(height), "-o", out, board_path],
                   check=True, stdout=subprocess.DEVNULL)

for side, name in (("top", "pcb.png"), ("bottom", "pcb_bottom.png")):
    render(PCB, side, os.path.join(HERE, name))

# bare board: a temporary copy without the 3D models (the board file itself is not touched)
tmp = tempfile.mkdtemp()
bare = os.path.join(tmp, "carrier_bare.kicad_pcb")
shutil.copy(PCB, bare)
b = pcbnew.LoadBoard(bare)
for f in b.GetFootprints():
    f.Models().clear()
pcbnew.SaveBoard(bare, b)
for side, name in (("top", "pcb_bare.png"), ("bottom", "pcb_bare_bottom.png")):
    render(bare, side, os.path.join(HERE, name))
shutil.rmtree(tmp, ignore_errors=True)
print("png updated: pcb.png, pcb_bottom.png, pcb_bare.png, pcb_bare_bottom.png")
