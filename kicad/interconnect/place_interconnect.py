# -*- coding: utf-8 -*-
"""Places the footprints of interconnect.kicad_pcb as in tools/interconnect_placement.py (86 x 78 mm board, origin at its top-left
corner, x to the right, y down) and draws the outline and the four 4.0 mm holes.

Run with KiCad's own Python:  "C:/Program Files/KiCad/10.0/bin/python.exe" place_interconnect.py
Each entry gives the board position of one PAD of the footprint (pin number) and the footprint rotation (KiCad: counter-clockwise on
screen; a vertical 1 x n footprint has its pins going down at 0, right at 90, left at 270 / -90; JST XH pins go right at 0, down at 270).
OFFSET moves the whole board on the KiCad page.
"""
import os
import sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "interconnect.kicad_pcb")
OX, OY = 50.0, 50.0                 # board corner on the KiCad page (mm)
BW, BH = 86.0, 78.0

def mm(v): return pcbnew.FromMM(v)
def pt(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))

P = {}   # ref -> (pin, x, y, rotation)
def put(ref, pin, x, y, rot): P[ref] = (pin, x, y, rot)

put("J20", "1", 5.73, 14.17, 0)
put("TB1", "1", 5.4, 49.15, 270)
put("C13", "1", 20.4, 16.5, 270)
put("C12", "1", 24.4, 37.6, 270)
put("C9", "1", 65.0, 24.4, 270)
# SSR stages: columns at x 17, 31, 45
for k, (tb, q, r) in enumerate([("TB2", "Q1", "R5"), ("TB3", "Q2", "R6"), ("TB4", "Q3", "R7")]):
    cx = [17.0, 31.0, 45.0][k]
    put(q, "1", cx - 2.77, 41.0, 0)
    put(r, "1", cx + 2.9, 36.59, 270)
    put(tb, "1", cx - 1.25, 50.4, 0)
# buttons on the right edge
for k, (tb, rs, rp) in enumerate([("TB6", "R36", "R27"), ("TB5", "R32", "R31"), ("TB8", "R38", "R28"), ("TB7", "R37", "R17")]):
    yy = 13.0 + k * 9.6
    put(tb, "1", 82.0, yy - 1.25, 270)
    put(rs, "1", 72.0 - 3.81, yy - 1.0, 0)
    put(rp, "1", 72.0 - 3.81, yy + 2.0, 0)
# AW9523 sockets (Adafruit breakout 38.1 x 17.78 at (24, 5))
put("U4A", "1", 30.35, 20.24, 90)
put("U4B", "1", 55.75, 7.54, 270)
put("J8", "1", 20.0, 25.0, 0)
put("J10", "1", 33.0, 25.0, 0)
for i, ref in enumerate("ABCDEFG"):
    put("J13" + ref, "1", 46.0 + i * 2.54, 28.4, 0)
put("J3", "1", 55.9, 49.4, 0)
put("J4", "1", 68.1, 49.4, 0)
# spare inputs, bottom edge
for ref, cx, rr in [("J14", 17.0, ("R39", "R40", "R41")), ("J15", 31.0, ("R42", "R43", "R44"))]:
    put(ref, "1", cx - 2.5, 73.4, 0)
    for k, rn in enumerate(rr):
        put(rn, "1", cx - 3.0 + k * 3.0, 57.49, 270)
put("J16", "1", 42.5, 73.4, 0)
put("R45", "1", 43.5, 57.49, 270)
put("R46", "1", 46.5, 57.49, 270)
# spare outputs
for tb, x0, q, rb, rd, dd in [("TB9", 53.3, "Q6", "R47", "R48", "D3"), ("TB10", 68.0, "Q7", "R49", "R50", "D4")]:
    put(tb, "1", x0 + 6.0 - 1.25, 73.4, 0)
    put(q, "1", x0 + (-0.77 if q == "Q6" else 0.03), 62.0, 0)
    put(rb, "1", x0 + 5.9, 57.49, 270)
    put(rd, "1", x0 + 8.9, 57.49, 270)
    put(dd, "1", x0 + 11.9, 57.49, 270)

board = pcbnew.LoadBoard(PCB)
missing = []
for ref, (pin, x, y, rot) in P.items():
    fp = board.FindFootprintByReference(ref)
    if fp is None:
        missing.append(ref); continue
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    pad = fp.FindPadByNumber(pin)
    p0 = pad.GetPosition()
    fp.SetPosition(pcbnew.VECTOR2I(mm(OX + x) - p0.x, mm(OY + y) - p0.y))
left = [f.GetReference() for f in board.GetFootprints() if f.GetReference() not in P and not f.GetReference().startswith("MH")]
print("missing from the board:", missing)
print("on the board but not placed:", left)

# 2N2222A: staggered TO-92 (middle pad 1.27 mm back, round 1.3 mm pads) so that the pads stay 0.5 mm apart (inline 1.27 mm pitch: 0.22 mm)
for q in ("Q1", "Q2", "Q3", "Q6", "Q7"):
    f_ = board.FindFootprintByReference(q)
    if f_ is None: continue
    p1, p2 = f_.FindPadByNumber("1"), f_.FindPadByNumber("2")
    p2.SetPosition(pcbnew.VECTOR2I(p2.GetPosition().x, p1.GetPosition().y - mm(1.27)))
    for pd in f_.Pads():
        pd.SetShape(pcbnew.PAD_SHAPE_CIRCLE); pd.SetSize(pcbnew.VECTOR2I(mm(1.3), mm(1.3)))

# J10 pin 3 is pulled out (key)
j10 = board.FindFootprintByReference("J10")
if j10 is not None:
    pad3 = j10.FindPadByNumber("3")
    if pad3 is not None:
        j10.Remove(pad3)

# outline, rounded corners 2.5 mm, and holes: remove what a previous run drew
for ref in [f.GetReference() for f in board.GetFootprints()]:
    if ref.startswith(("MH", "LOGO")):
        board.RemoveNative(board.FindFootprintByReference(ref))
for dr in list(board.GetDrawings()):
    if dr.GetLayer() == pcbnew.Edge_Cuts:
        board.RemoveNative(dr)

R = 2.5
def seg(x0, y0, x1, y1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(pt(x0, y0)); s.SetEnd(pt(x1, y1)); s.SetWidth(mm(0.1)); board.Add(s)
def arc(cx, cy, sx, sy, ex, ey):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetCenter(pt(cx, cy)); s.SetStart(pt(sx, sy)); s.SetEnd(pt(ex, ey)); s.SetWidth(mm(0.1)); board.Add(s)
seg(R, 0, BW - R, 0); seg(BW, R, BW, BH - R); seg(BW - R, BH, R, BH); seg(0, BH - R, 0, R)
arc(R, R, 0, R, R, 0)                 # top-left, clockwise on screen
arc(BW - R, R, BW - R, 0, BW, R)
arc(BW - R, BH - R, BW, BH - R, BW - R, BH)
arc(R, BH - R, R, BH, 0, BH - R)

for n, (hx, hy) in enumerate([(4.0, 4.0), (82.0, 4.0), (4.0, 74.0), (82.0, 74.0)], 1):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("MH%d" % n); fp.SetValue("4.0 mm hole (AHS 4,8 spacer)")
    pad = pcbnew.PAD(fp)
    pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(pcbnew.VECTOR2I(mm(4.0), mm(4.0))); pad.SetDrillSize(pcbnew.VECTOR2I(mm(4.0), mm(4.0)))
    pad.SetPosition(pcbnew.VECTOR2I(0, 0)); pad.SetNumber("")
    pad.SetLayerSet(pad.UnplatedHoleMask())
    fp.Add(pad)
    fp.SetPosition(pt(hx, hy))
    board.Add(fp)

# ---------------------------------------------------------------- silkscreen legends: what every connector is (English, like the docs)
for dr in list(board.GetDrawings()):
    if dr.GetClass() in ("PCB_TEXT", "PCB_SHAPE") and dr.GetLayer() == pcbnew.F_SilkS:
        board.RemoveNative(dr)

def legend(x, y, txt, size=0.8, align="c", rot=0, bold=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(0.15 if not bold else 0.2))
    t.SetHorizJustify({"c": pcbnew.GR_TEXT_H_ALIGN_CENTER, "l": pcbnew.GR_TEXT_H_ALIGN_LEFT, "r": pcbnew.GR_TEXT_H_ALIGN_RIGHT}[align])
    t.SetPosition(pt(x, y)); t.SetTextAngleDegrees(rot)
    board.Add(t)

legend(2.0, 44.2, "J20 TO CARRIER", 0.7, "l", 0, True)
legend(5.4, 55.2, "5V IN", 0.8, "c", 0, True)
legend(9.6, 49.15, "+5V", 0.6, "l"); legend(9.6, 51.65, "GND", 0.6, "l")
for tb, cx, name in [("TB2", 17.0, "SSR PUMP"), ("TB3", 31.0, "SSR BOILER"), ("TB4", 45.0, "SSR VALVE")]:
    legend(cx - 1.25, 54.5, "+5V", 0.6); legend(cx + 1.25, 54.5, "-", 0.6)
    legend(cx, 55.9, name, 0.8, "c", 0, True)
for k, name in enumerate(["START", "ON/OFF", "STEAM", "SELECT"]):
    yy = 13.0 + k * 9.6
    legend(85.3, yy - 5.2, ["TB6", "TB5", "TB8", "TB7"][k] + " " + name + " SIG/GND", 0.7, "r", 0, True)
for x, name in [(58.4, "J3 FLOW IN"), (70.6, "J4 FLOW OUT")]:
    for dx, pn in [(-2.5, "+5V"), (0.0, "SIG"), (2.5, "GND")]:
        legend(x + dx, 53.5, pn, 0.6)
    legend(x, 54.7, name, 0.8, "c", 0, True)
for ref, cx, name, pins in [("J14", 17.0, "J14 IN1 5V (P0_4)", ("+5V", "SIG", "GND")), ("J15", 31.0, "J15 IN2 5V (P0_5)", ("+5V", "SIG", "GND")),
                            ("J16", 45.0, "J16 IN3 3V3 (P0_6)", ("3V3", "SIG", "GND"))]:
    for dx, pn in zip((-2.5, 0.0, 2.5), pins):
        legend(cx + dx, 69.8, pn, 0.6)
    legend(cx, 68.2, name, 0.8, "c", 0, True)
for tb, x0, name in [("TB9", 53.3, "TB9 OUT1 5V (P1_1)"), ("TB10", 68.0, "TB10 OUT2 5V (P1_2)")]:
    cx = x0 + 6.0
    legend(cx - 1.25, 69.8, "+5V", 0.6); legend(cx + 1.25, 69.8, "-", 0.6)
    legend(cx, 68.2, name, 0.8, "c", 0, True)
for x, name, pins in [(20.0, "J8 DIMMER", ("VCC", "GND", "SDA", "SCL")), (33.0, "J10 WATER LEVEL", ("3V3", "LVL", "key", "GND"))]:
    for i, pn in enumerate(pins):
        legend(x + 2.2, 25.0 + i * 2.54, pn, 0.6, "l")
    legend(x - 1.0, 22.4, name, 0.7, "l", 0, True)
for i, pn in enumerate(["P0_7", "P1_3", "P1_4", "P1_5", "P1_6", "P1_7", "+5V"]):
    legend(46.0 + i * 2.54, 25.8, pn, 0.55, "c", 0, i == 6)
legend(50.5, 36.4, "J13 FREE PINS", 0.8, "l", 0, True)
legend(50.5, 37.8, "(3V3P / SIG / GND)", 0.8, "l", 0, True)
legend(43.0, 14.0, "AW9523 MODULE (on sockets U4A / U4B)", 0.8, "c", 0, True)

# ---------------------------------------------------------------- legibility: reference fields (0.8 mm), where they do not collide
for f_ in board.GetFootprints():
    r_ = f_.Reference()
    r_.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); r_.SetTextThickness(mm(0.12))
for ref in ["MH1", "MH2", "MH3", "MH4", "TB5", "TB6", "TB7", "TB8"]:
    f_ = board.FindFootprintByReference(ref)
    if f_ is not None:
        f_.Reference().SetVisible(False)
def ref_at(ref, x, y, ang=0):
    f_ = board.FindFootprintByReference(ref)
    r_ = f_.Reference()
    r_.SetVisible(True); r_.SetPosition(pt(x, y)); r_.SetTextAngleDegrees(ang)
    r_.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
ref_at("C12", 24.4, 35.3, 0)
ref_at("C9", 63.0, 25.7, 90)
for ref in ["R39", "R40", "R41", "R42", "R43", "R44", "R45", "R46", "R47", "R48", "R49", "R50", "D3", "D4"]:
    pin, x, y, rot = P[ref]
    ref_at(ref, x, 66.5, 0)

# J13: seven adjacent 1 x 3 footprints: no silk / courtyard of their own, one outline for the block
for c in "ABCDEFG":
    f_ = board.FindFootprintByReference("J13" + c)
    for g in list(f_.GraphicalItems()):
        if g.GetLayer() in (pcbnew.F_SilkS, pcbnew.F_CrtYd):
            f_.RemoveNative(g)
rc = pcbnew.PCB_SHAPE(board); rc.SetShape(pcbnew.SHAPE_T_RECT); rc.SetLayer(pcbnew.F_SilkS); rc.SetWidth(mm(0.15))
rc.SetStart(pt(46.0 - 1.4, 28.4 - 1.4)); rc.SetEnd(pt(46.0 + 6 * 2.54 + 1.4, 28.4 + 5.08 + 1.4)); board.Add(rc)

# ---------------------------------------------------------------- coffee cup logo (silkscreen, top left): coffee_logo.png, bright = solid, medium = stripes
from PIL import Image
LX, LY, LW = 12.5, 1.5, 15.5                 # top-left corner and width on the board (mm)
PXMM = 0.15                                  # one logo pixel = 0.15 mm (stripes are 2 pixels = 0.3 mm wide)
img = Image.open(os.path.join(HERE, "coffee_logo.png")).convert("L")
nx = int(round(LW / PXMM)); ny = int(round(LW * img.size[1] / img.size[0] / PXMM))
img = img.resize((nx, ny), Image.LANCZOS)
lg = pcbnew.FOOTPRINT(board)
lg.SetReference("LOGO1"); lg.SetValue("coffee cup (silkscreen)")
lg.Reference().SetVisible(False); lg.Value().SetVisible(False)
lg.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY)
lg.SetPosition(pt(LX, LY))
board.Add(lg)
npoly = 0
for j in range(ny):
    row = [img.getpixel((i, j)) for i in range(nx)]
    on = [(v > 150) or (110 < v <= 150 and j % 4 < 2) for v in row]
    i = 0
    while i < nx:
        if on[i]:
            k = i
            while k < nx and on[k]: k += 1
            x0, x1, y0, y1 = LX + i * PXMM, LX + k * PXMM, LY + j * PXMM, LY + (j + 1) * PXMM
            sh = pcbnew.PCB_SHAPE(lg); sh.SetShape(pcbnew.SHAPE_T_RECT); sh.SetLayer(pcbnew.F_SilkS)
            sh.SetFilled(True); sh.SetWidth(0)
            sh.SetStart(pt(x0, y0)); sh.SetEnd(pt(x1, y1)); lg.Add(sh); npoly += 1
            i = k
        else:
            i += 1
print("logo:", nx, "x", ny, "px,", npoly, "rectangles")

for ref in ["J8", "J10", "J3", "J4", "J14", "J15", "J16", "TB9", "TB10"] + ["J13" + c for c in "ABCDEFG"]:
    f_ = board.FindFootprintByReference(ref)
    if f_ is not None:
        f_.Reference().SetVisible(False)

pcbnew.SaveBoard(PCB, board)
print("saved", PCB)
