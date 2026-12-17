# -*- coding: utf-8 -*-
"""Renders interconnect.kicad_pcb to PNG with kicad-cli, with and without the components (as render_carrier.py):
   pcb.png / pcb_bottom.png            top and bottom views with the 3D models of the parts
   pcb_bare.png / pcb_bare_bottom.png  the same views with the 3D models removed (copper, pads, silkscreen, holes only: the names of the
                                       resistors and capacitors, which sit under the parts, can be read)
Run with KiCad's own Python:  "C:/Program Files/KiCad/10.0/bin/python.exe" render_interconnect.py
(import_routing.py calls it at its end.)
"""
import os, shutil, subprocess, sys, tempfile
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "interconnect.kicad_pcb")
KCLI = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")

def render(board_path, side, out, width=2000, height=1450):
    subprocess.run([KCLI, "pcb", "render", "--side", side, "--width", str(width), "--height", str(height), "-o", out, board_path],
                   check=True, stdout=subprocess.DEVNULL)

only_bare = "--bare" in sys.argv
if not only_bare:
    for side, name in (("top", "pcb.png"), ("bottom", "pcb_bottom.png")):
        render(PCB, side, os.path.join(HERE, name))

tmp = tempfile.mkdtemp()
bare = os.path.join(tmp, "interconnect_bare.kicad_pcb")
shutil.copy(PCB, bare)
b = pcbnew.LoadBoard(bare)
for f in b.GetFootprints():
    f.Models().clear()
pcbnew.SaveBoard(bare, b)
for side, name in (("top", "pcb_bare.png"), ("bottom", "pcb_bare_bottom.png")):
    if only_bare and side == "bottom": continue
    render(bare, side, os.path.join(HERE, name))
shutil.rmtree(tmp, ignore_errors=True)
print("png updated")
