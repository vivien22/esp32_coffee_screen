# -*- coding: utf-8 -*-
"""1:1 paper template of a board (pads, silkscreen, outline, holes; no tracks, no pours) with a 50 mm ruler to check the print scale.
    "C:/Program Files/KiCad/10.0/bin/python.exe" template_pdf.py <board.kicad_pcb> <out.pdf>      (print at 100 %, not "fit to page")
"""
import os, shutil, subprocess, sys, tempfile
import pcbnew

src, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
tmp = tempfile.mkdtemp(); copy = os.path.join(tmp, "template.kicad_pcb")
shutil.copy(src, copy)
b = pcbnew.LoadBoard(copy)
for t in list(b.GetTracks()): b.RemoveNative(t)
for z in list(b.Zones()): b.RemoveNative(z)
bb = b.GetBoardEdgesBoundingBox()
x0, y0 = bb.GetX(), bb.GetBottom() + pcbnew.FromMM(8)
def line(ax, ay, bx, by):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Dwgs_User)
    s.SetStart(pcbnew.VECTOR2I(ax, ay)); s.SetEnd(pcbnew.VECTOR2I(bx, by)); s.SetWidth(pcbnew.FromMM(0.15)); b.Add(s)
line(x0, y0, x0 + pcbnew.FromMM(50), y0)
for i in range(6):
    x = x0 + pcbnew.FromMM(10 * i); line(x, y0 - pcbnew.FromMM(1.5), x, y0 + pcbnew.FromMM(1.5))
t = pcbnew.PCB_TEXT(b); t.SetText("50 mm: check with a ruler"); t.SetLayer(pcbnew.Dwgs_User)
t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(2), pcbnew.FromMM(2))); t.SetTextThickness(pcbnew.FromMM(0.25))
t.SetPosition(pcbnew.VECTOR2I(x0 + pcbnew.FromMM(25), y0 + pcbnew.FromMM(5))); b.Add(t)
pcbnew.SaveBoard(copy, b)
cli = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe")
subprocess.run([cli, "pcb", "export", "pdf", "--mode-single", "--black-and-white", "--scale", "1", "--drill-shape-opt", "2",
                "--sketch-pads-on-fab-layers", "-l", "F.Mask,F.Silkscreen,Edge.Cuts,User.Drawings", "-o", out, copy], check=True)
shutil.rmtree(tmp, ignore_errors=True)
