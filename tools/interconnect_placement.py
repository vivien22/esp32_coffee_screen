# -*- coding: utf-8 -*-
"""Top view, to scale, of the interconnect board (branch xiao, option B, 2026-12-10): placement of the parts, not a routed layout.

It sits in the machine next to the SSRs, the front panel switches, the dimmer and the 5 V supply, and is joined to the carrier
board by a 20-wire ribbon (28 AWG, 1.27 mm) on two keyed 2 x 10 box headers (J20 here, J12 on the carrier). It carries the
AW9523 expander, the three SSR transistor stages, the button pull-ups and series resistors, the screw terminals of the machine
wiring, the dimmer and water level headers, the two flow sensors (J3, J4: pulses through the ribbon to the XIAO), three spare
inputs on JST XH (two for 5 V sensors, one for 3.3 V), two spare 5 V outputs on screw terminals, and a header with the 6 expander
pins left. No mains voltage on this board.
Board origin at the top-left corner, x to the right, y down (mm). Run with --check to print the smallest gap between two pads.
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

SS = 2
W, H = 1500, 1900
K = 13.0                      # px per mm
base = Image.new('RGBA', (W * SS, H * SS), (244, 244, 240, 255))
ov = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
d = ImageDraw.Draw(base)
o = ImageDraw.Draw(ov)

def F(sz, b=False):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('arialbd' if b else 'arial'), int(sz * SS))
def px(v): return v * SS

OX, OY = 250, 180
def X(mm): return OX + mm * K
def Y(mm): return OY + mm * K

def rect(dr, x0, y0, x1, y1, **k): dr.rectangle([px(x0), px(y0), px(x1), px(y1)], **k)
def rrect(dr, x0, y0, x1, y1, r, **k): dr.rounded_rectangle([px(x0), px(y0), px(x1), px(y1)], px(r), **k)
def circ(dr, cx, cy, r, **k): dr.ellipse([px(cx - r), px(cy - r), px(cx + r), px(cy + r)], **k)
def line(dr, pts, c, w=2): dr.line([(px(x), px(y)) for x, y in pts], fill=c, width=int(w * SS), joint='curve')
def text(dr, x, y, s, sz=14, c=(30, 30, 36), b=False, a='mm'): dr.text((px(x), px(y)), s, font=F(sz, b), fill=c, anchor=a)

INK = (30, 30, 36); GRY = (110, 110, 116)
MASK = (20, 100, 62)
SILK = (240, 240, 232); PAD = (205, 205, 210); HOLE = (36, 36, 40)

PADS = []
def reg_c(cx, cy, r, name): PADS.append(('c', cx, cy, r, name))
def reg_r(x0, y0, x1, y1, name): PADS.append(('r', min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), name))

text(d, W / 2, 36, "Interconnect board (branch xiao): to-scale placement (top view)", 30, INK, True)
text(d, W / 2, 74, "Placed in the machine next to the SSRs, the switches, the dimmer and the 5 V supply. Ribbon (20 wires) to J12 of the carrier board.", 18, GRY)
text(d, W / 2, 100, "No mains voltage on this board. Proposed placement: routing comes later in a CAD tool.", 18, GRY)

# ---------------------------------------------------------------- board 86 x 78
BW, BH = 86.0, 78.0
rrect(d, X(0) + 6, Y(0) + 8, X(BW) + 6, Y(BH) + 8, 12, fill=(0, 0, 0, 90))
rrect(d, X(0), Y(0), X(BW), Y(BH), 2.5, fill=MASK + (255,), outline=(8, 60, 36, 255), width=3)

def hole(cx, cy, dia, ring, name='MH'):
    circ(d, X(cx), Y(cy), ring / 2 * K, fill=PAD + (255,), outline=(120, 120, 126, 255), width=1)
    circ(d, X(cx), Y(cy), dia / 2 * K, fill=HOLE + (255,))
    reg_c(cx, cy, ring / 2, name)

def tpad(cx, cy, square=False, ring=1.8, drill=1.0, name='pad'):
    if square:
        rect(d, X(cx) - ring / 2 * K, Y(cy) - ring / 2 * K, X(cx) + ring / 2 * K, Y(cy) + ring / 2 * K, fill=PAD + (255,), outline=(120, 120, 126, 255), width=1)
        reg_r(cx - ring / 2, cy - ring / 2, cx + ring / 2, cy + ring / 2, name)
    else:
        circ(d, X(cx), Y(cy), ring / 2 * K, fill=PAD + (255,), outline=(120, 120, 126, 255), width=1)
        reg_c(cx, cy, ring / 2, name)
    circ(d, X(cx), Y(cy), drill / 2 * K, fill=HOLE + (255,))

def silk(x, y, s, sz=12, a='mm'):
    text(d, X(x), Y(y), s, sz, SILK, True, a)

def axial_v(cx, cy, pitch=7.62, label=None, name='R'):
    y0, y1 = cy - pitch / 2, cy + pitch / 2
    line(d, [(X(cx), Y(y0)), (X(cx), Y(y1))], (190, 190, 196, 255), 2)
    rrect(d, X(cx) - 1.2 * K, Y(cy) - 2.3 * K, X(cx) + 1.2 * K, Y(cy) + 2.3 * K, 6, fill=(214, 190, 140, 255), outline=(120, 90, 40, 255), width=1)
    for yy in (y0, y1):
        tpad(cx, yy, ring=1.8, drill=0.8, name=name)
    if label:
        d.text((px(X(cx)), px(Y(cy))), label, font=F(6.5, True), fill=INK, anchor='mm')

def to92(cx, cy, label, name='Q'):
    """Triangular TO-92 footprint, flat face towards +y (2N2222A: E, B, C from the left seen from the flat face)."""
    for (dx, dy) in ((-1.27, 0.0), (0.0, -2.54), (1.27, 0.0)):
        tpad(cx + dx, cy + dy, ring=1.6, drill=0.8, name=name)
    line(d, [(X(cx - 2.4), Y(cy + 0.9)), (X(cx + 2.4), Y(cy + 0.9))], SILK + (255,), 2)
    ang = [(cx + 2.4 * math.cos(math.radians(t)), cy + 0.9 - 2.4 * math.sin(math.radians(t))) for t in range(0, 181, 15)]
    line(d, [(X(a_), Y(b_)) for a_, b_ in ang], SILK + (255,), 2)
    text(d, X(cx), Y(cy + 2.2), label, 9, SILK, True)

def cap_v(cx, y0, label, name):
    tpad(cx, y0, ring=1.6, drill=0.8, name=name); tpad(cx, y0 + 2.54, ring=1.6, drill=0.8, name=name)
    text(d, X(cx), Y(y0 + 4.0), label, 7, SILK, True)

def cap_h(x0, cy, label, name):
    tpad(x0, cy, ring=1.6, drill=0.8, name=name); tpad(x0 + 2.54, cy, ring=1.6, drill=0.8, name=name)
    text(d, X(x0 + 1.27), Y(cy - 1.6), label, 7, SILK, True)

# mounting holes, M3 (3.2 mm, ring 6 mm), clear of the terminals and of J20
for (cx, cy) in [(3.5, 13.5), (82.5, 13.5), (3.5, 74.5), (82.5, 74.5)]:
    hole(cx, cy, 3.2, 6.0)
    circ(d, X(cx), Y(cy), 5.5 * K / 2 + 2, outline=SILK + (255,), width=2)

# ================================================================= screw terminals, 5.08 mm, 2 poles each, wire entry at the top edge
TB = [("TB1", "5 V IN", "+5V", "GND"), ("TB2", "PUMP", "+", "−"), ("TB3", "BOILER", "+", "−"), ("TB4", "VALVE", "+", "−"),
      ("TB5", "ON/OFF", "SIG", "GND"), ("TB6", "START", "SIG", "GND"), ("TB7", "SELECT", "SIG", "GND"), ("TB8", "STEAM", "SIG", "GND")]
TBX = []
for i, (ref, name, a, b) in enumerate(TB):
    x0 = 2.0 + i * 10.16
    TBX.append(x0)
    rect(d, X(x0 + 0.1), Y(0.6), X(x0 + 10.06), Y(8.2), fill=(46, 150, 90, 255), outline=SILK + (255,), width=2)
    for j, lab in enumerate((a, b)):
        xx = x0 + 2.54 + j * 5.08
        circ(d, X(xx), Y(2.0), 1.4 * K, fill=(150, 154, 160, 255), outline=(70, 70, 76, 255), width=1)   # screw head
        line(d, [(X(xx - 1.0), Y(2.0)), (X(xx + 1.0), Y(2.0))], (60, 60, 66, 255), 2)
        tpad(xx, 5.4, square=(j == 0), ring=2.4, drill=1.3, name=ref)
        d.text((px(X(xx)), px(Y(7.3))), lab, font=F(6.5, True), fill=SILK, anchor='mm')
    text(d, X(x0 + 5.08), Y(9.4), ref + " " + name, 7.5, SILK, True)

# ================================================================= SSR stages under TB2 to TB4: SSR "+" on +5 V, "−" on the collector
for k in range(3):
    cx = TBX[1 + k] + 3.34
    to92(cx, 16.0, "Q%d" % (k + 1), name="Q%d" % (k + 1))
    axial_v(cx + 4.2, 17.0, label="R%d" % (5 + k), name="R%d" % (5 + k))
text(d, X(26.0), Y(22.6), "base 10 kΩ to GND: SSRs off without the ribbon", 6.5, SILK, True)

# ================================================================= button inputs under TB5 to TB8: 1 kΩ series + 10 kΩ pull-up to 3V3P
BTN = [("R32", "R31"), ("R36", "R27"), ("R37", "R17"), ("R38", "R28")]
for k, (rs, rp) in enumerate(BTN):
    x0 = TBX[4 + k]
    axial_v(x0 + 2.56, 17.0, label=rs, name=rs)
    axial_v(x0 + 4.96, 17.0, label=rp, name=rp)
cap_v(TBX[4] + 7.66, 14.5, "C9", 'C9')
text(d, X(64.0), Y(22.6), "1 kΩ series (left) · 10 kΩ pull-up to 3V3P (right)", 6.5, SILK, True)

# ================================================================= AW9523 breakout (Adafruit 38.1 x 17.78) on two 1 x 11 sockets
AX0, AY0 = 44.0, 24.0
def aw(ex, ey): return (AX0 + ex, AY0 + 17.78 - ey)    # Eagle (top view, y up) -> board
JP1 = ["VIN", "GND", "SCL", "SDA", "INT", "RST", "P1_0", "P1_1", "P1_2", "P1_3", "P0_0"]
JP7 = ["P0_1", "P0_2", "P0_3", "P0_4", "P0_5", "P0_6", "P0_7", "P1_4", "P1_5", "P1_6", "P1_7"]
for i in range(11):
    x_, y_ = aw(6.35 + i * 2.54, 2.54)
    tpad(x_, y_, square=(i == 0), ring=1.7, drill=1.0, name='AW_JP1')
    d.text((px(X(x_)), px(Y(y_ + 1.75))), JP1[i], font=F(5.5, True), fill=SILK, anchor='mm')
    x_, y_ = aw(31.75 - i * 2.54, 15.24)
    tpad(x_, y_, ring=1.7, drill=1.0, name='AW_JP7')
    d.text((px(X(x_)), px(Y(y_ - 1.75))), JP7[i], font=F(5.5, True), fill=SILK, anchor='mm')
for ey in (2.54, 15.24):
    xa, ya = aw(6.35, ey); xb, yb = aw(31.75, ey)
    rect(d, X(xa) - 1.3 * K, Y(ya) - 1.3 * K, X(xb) + 1.3 * K, Y(yb) + 1.3 * K, outline=SILK + (255,), width=2)

# ================================================================= J20: straight 2 x 10 box header, ribbon leaving to the left edge
J20X, J20Y = 7.0, 35.5
J20_SIG = ["+5V", "+5V", "+5V", "GND", "GND", "PUMP", "BOIL", "VALV", "GND", "SDA",
           "GND", "SCL", "GND", "INT", "RES", "LVL", "3V3P", "FIN", "GND", "FOUT"]
for k in range(10):
    yy = J20Y - 11.43 + k * 2.54
    tpad(J20X - 1.27, yy, square=(k == 0), ring=1.7, drill=1.0, name='J20')
    tpad(J20X + 1.27, yy, ring=1.7, drill=1.0, name='J20')
    d.text((px(X(J20X + 5.6)), px(Y(yy))), "%d %s | %d %s" % (2 * k + 1, J20_SIG[2 * k], 2 * k + 2, J20_SIG[2 * k + 1]), font=F(5.5, True), fill=SILK, anchor='lm')
SH = (J20X - 4.45, J20Y - 16.5, J20X + 4.45, J20Y + 16.5)
rect(d, X(SH[0]), Y(SH[1]), X(SH[2]), Y(SH[3]), outline=SILK + (255,), width=2)
rect(d, X(SH[2]) - 0.6 * K, Y(J20Y - 2.25), X(SH[2]) + 0.6 * K, Y(J20Y + 2.25), fill=MASK + (255,), outline=SILK + (255,), width=2)   # key notch
text(d, X(J20X), Y(SH[1] - 0.9), "J20  ribbon", 8, SILK, True)
# the ribbon arriving from the left (translucent), red wire = pin 1
rect(o, px(X(-12.0)) / SS, px(Y(J20Y - 12.7)) / SS, px(X(SH[0] + 0.8)) / SS, px(Y(J20Y + 12.7)) / SS, fill=(170, 170, 178, 150), outline=(120, 120, 128, 220), width=2)
for k in range(1, 20):
    yy = J20Y - 12.7 + k * 1.27
    o.line([(px(X(-12.0)), px(Y(yy))), (px(X(SH[0] + 0.8)), px(Y(yy)))], fill=(120, 120, 128, 160), width=SS)
o.line([(px(X(-12.0)), px(Y(J20Y - 12.7 + 0.635))), (px(X(SH[0] + 0.8)), px(Y(J20Y - 12.7 + 0.635)))], fill=(200, 40, 40, 230), width=2 * SS)
text(o, X(-7.0), Y(J20Y + 15.0), "to J12", 9, INK, True)

# 3V3P decoupling next to J20, and the dimmer's 100 nF next to J8
cap_v(23.0, 27.0, "C13 10µ", 'C13')
cap_v(14.0, 49.0, "C12", 'C12')

# ================================================================= J8 dimmer (1 x 5, pin 5 out) and J10 water level (1 x 4, pin 3 out)
def strip(x0, yy, labels, key, title):
    n = len(labels)
    for i in range(n):
        if i == key:
            circ(d, X(x0 + i * 2.54), Y(yy), 1.15 * K, fill=None, outline=(250, 200, 60, 255), width=2)
        else:
            tpad(x0 + i * 2.54, yy, square=(i == 0), ring=1.7, drill=1.0, name=title)
        d.text((px(X(x0 + i * 2.54)), px(Y(yy - 2.0))), labels[i], font=F(5.5, True), fill=SILK, anchor='mm')
    rect(d, X(x0 - 1.4), Y(yy - 1.4), X(x0 + (n - 1) * 2.54 + 1.4), Y(yy + 1.4), outline=SILK + (255,), width=2)
    text(d, X(x0 + (n - 1) * 1.27), Y(yy + 2.6), title, 7.5, SILK, True)
strip(17.0, 50.0, ["VCC", "GND", "SDA", "SCL", "key"], 4, "J8 dimmer")
strip(32.0, 50.0, ["3V3", "LVL", "key", "GND"], 2, "J10 level")

# ================================================================= J13: 2 x 5 male header, the 6 expander pins left + supplies
J13 = [["P0_7", "P1_3", "P1_4", "P1_5", "P1_6"],
       ["P1_7", "3V3P", "+5V", "GND", "GND"]]
for r_ in range(2):
    for i in range(5):
        x_, y_ = 48.0 + i * 2.54, 47.0 + r_ * 2.54
        tpad(x_, y_, square=(r_ == 0 and i == 0), ring=1.7, drill=1.0, name='J13')
        d.text((px(X(x_)), px(Y(y_ + (-1.85 if r_ == 0 else 1.85)))), J13[r_][i], font=F(5, True), fill=SILK, anchor='mm')
rect(d, X(46.6), Y(45.6), X(48.0 + 4 * 2.54 + 1.4), Y(49.54 + 1.4), outline=SILK + (255,), width=2)
text(d, X(53.1), Y(53.4), "J13  free expander pins (3.3 V, slow)", 7, SILK, True)

# ================================================================= JST XH 3-pin vertical (B3B-XH-A), pins along x, real pitch 2.5 mm, 9.9 x 5.8
def xh3(cx, cy, title, labs, name, ty):
    for i in range(3):
        tpad(cx + (i - 1) * 2.5, cy, square=(i == 0), ring=1.8, drill=1.0, name=name)
        d.text((px(X(cx + (i - 1) * 2.5)), px(Y(cy - 3.75))), labs[i], font=F(5.5, True), fill=SILK, anchor='mm')
    rect(d, X(cx - 4.95), Y(cy - 2.9), X(cx + 4.95), Y(cy + 2.9), outline=SILK + (255,), width=2)
    text(d, X(cx), Y(ty), title, 7.5, SILK, True)

# J3 / J4: the two flow sensors (both near the pump), +5 V straight from TB1; the signal goes to ribbon wire 18 (In) / 20 (Out),
# conditioned on the carrier (R11 to R16, C3, C4, next to the GPIOs)
xh3(66.0, 48.5, "J3 flow In (J20 18)", ["+5V", "SIG", "GND"], 'J3', 52.6)
xh3(77.5, 48.5, "J4 flow Out (J20 20)", ["+5V", "SIG", "GND"], 'J4', 52.6)

# ================================================================= spare inputs (JST XH, bottom edge) and outputs (screw terminals)
# J14 / J15, 5 V sensors: +5V / SIG / GND; SIG with 4.7 kOhm to +5 V, then 10 kOhm in series and 18 kOhm to GND (about 3.2 V from a
# 5 V output, 2.76 V with the pull-up only), to P0_4 / P0_5. J16, a 3.3 V sensor: 3V3P / SIG / GND; SIG through 1 kOhm to P0_6, 10 kOhm
# pull-up to 3V3P. A dry contact goes on SIG and GND on any of them.
# TB9 / TB10: +5 V and '-' (the collector of a 2N2222A driven by P1_1 / P1_2 through 1 kOhm, 10 kOhm base to GND, 1N4148 across the
# load for a small relay coil). Terminals, wire entry at the bottom edge.
def tb_bottom(x0, ref, name, labs):
    n = len(labs)
    rect(d, X(x0 + 0.1), Y(BH - 7.6), X(x0 + n * 5.08 - 0.1), Y(BH - 0.6), fill=(46, 150, 90, 255), outline=SILK + (255,), width=2)
    for j, lab in enumerate(labs):
        xx = x0 + 2.54 + j * 5.08
        circ(d, X(xx), Y(BH - 2.4), 1.4 * K, fill=(150, 154, 160, 255), outline=(70, 70, 76, 255), width=1)
        line(d, [(X(xx - 1.0), Y(BH - 2.4)), (X(xx + 1.0), Y(BH - 2.4))], (60, 60, 66, 255), 2)
        tpad(xx, BH - 5.4, square=(j == 0), ring=2.4, drill=1.3, name=ref)
        d.text((px(X(xx)), px(Y(BH - 7.15))), lab, font=F(6, True), fill=SILK, anchor='mm')
    text(d, X(x0 + n * 2.54), Y(BH - 9.0), ref + " " + name, 7.5, SILK, True)
SP5 = [("J14", "IN1 5 V, P0_4", 14.0, ("R39", "R40", "R41")), ("J15", "IN2 5 V, P0_5", 28.0, ("R42", "R43", "R44"))]
for ref, name, cx, rr in SP5:
    xh3(cx, BH - 4.6, ref + " " + name, ["+5V", "SIG", "GND"], ref, BH - 10.6)
    for k, rn in enumerate(rr):
        axial_v(cx - 2.4 + k * 2.4, 60.5, label=rn, name=rn)
xh3(42.0, BH - 4.6, "J16 IN3 3V3, P0_6", ["3V3", "SIG", "GND"], 'J16', BH - 10.6)
axial_v(40.8, 60.5, label="R45", name="R45")
axial_v(43.2, 60.5, label="R46", name="R46")
SP_OUT = [("TB9", "OUT1 P1_1", 52.0, "Q6", "R47", "R48", "D3"), ("TB10", "OUT2 P1_2", 66.5, "Q7", "R49", "R50", "D4")]
for ref, name, x0, q, rb, rd, dd in SP_OUT:
    tb_bottom(x0, ref, name, ["+5V", "−"])
    to92(x0 + 2.0, 62.5, q, name=q)
    axial_v(x0 + 5.6, 61.0, label=rb, name=rb)
    axial_v(x0 + 8.0, 61.0, label=rd, name=rd)
    axial_v(x0 + 10.4, 61.0, label=dd, name=dd)
    line(d, [(X(x0 + 9.3), Y(58.9)), (X(x0 + 11.5), Y(58.9))], SILK + (255,), 2)      # cathode band towards +5 V
text(d, X(21.0), Y(55.6), "4.7 k to +5 V · 10 k series · 18 k to GND", 6.5, SILK, True)
text(d, X(42.0), Y(55.6), "1 k · 10 k to 3V3P", 6.5, SILK, True)
text(d, X(64.0), Y(55.6), "2N2222A · 1 kΩ base · 10 kΩ to GND · 1N4148", 6.5, SILK, True)

# ================================================================= raised board, translucent
rrect(o, px(X(AX0)) / SS, px(Y(AY0)) / SS, px(X(AX0 + 38.1)) / SS, px(Y(AY0 + 17.78)) / SS, 6, fill=(240, 240, 248, 110), outline=(240, 240, 248, 255), width=3)
text(o, X(AX0 + 19.0), Y(AY0 + 8.9), "U4  AW9523 breakout 38.1 x 17.8, 0x58 (on sockets)", 9, (235, 235, 240), True)
base = Image.alpha_composite(base, ov)
d = ImageDraw.Draw(base)

# ---------------------------------------------------------------- dimensions
def dim_h(x0, x1, yy, label):
    line(d, [(X(x0), Y(yy)), (X(x1), Y(yy))], (60, 60, 66), 2)
    for xx in (x0, x1):
        line(d, [(X(xx), Y(yy) - 8), (X(xx), Y(yy) + 8)], (60, 60, 66), 2)
    text(d, X((x0 + x1) / 2), Y(yy) + 16, label, 13, (50, 50, 56), True)
def dim_v(xx, y0, y1, label):
    line(d, [(X(xx), Y(y0)), (X(xx), Y(y1))], (60, 60, 66), 2)
    for yy in (y0, y1):
        line(d, [(X(xx) - 8, Y(yy)), (X(xx) + 8, Y(yy))], (60, 60, 66), 2)
    d.text((px(X(xx) + 14), px(Y((y0 + y1) / 2))), label, font=F(13, True), fill=(50, 50, 56), anchor='lm')
dim_h(0, BW, BH + 2.5, "86 mm")
dim_v(BW + 2.5, 0, BH, "78 mm")

# ---------------------------------------------------------------- notes below the board
ty = Y(BH) + 70
text(d, 80, ty, "Ribbon (J20 here = J12 on the carrier, same numbering; IDC plugs keyed, red wire on pin 1)", 20, INK, True, 'lm')
rib = ["1-3  +5 V (the supply, from TB1, to the carrier)", "4, 5, 9, 11, 13  GND", "6, 7, 8  SSR commands pump, boiler, valve (GPIO 6 / 7 / 8, 1 kΩ on the carrier)",
       "10, 12  SDA, SCL (GPIO 40 / 41, 100 Ω on the carrier)", "14  AW9523 INT (GPIO 3, 10 kΩ pull-up on the carrier)", "15  display RES (AW9523 P1_0, back to J5)",
       "16  water level (GPIO 39 through R18 on the carrier)", "17  3V3P (from U3 on the carrier: AW9523, pull-ups, dimmer, level sensor, J16)",
       "18, 20  flow In / flow Out pulses (J3 / J4 here; R11 to R16, C3, C4 on the carrier, GPIO 44 / 43); 19  GND between them"]
for i, t in enumerate(rib):
    text(d, 100, ty + 34 + i * 24, t, 15, INK, False, 'lm')
ty2 = ty + 34 + len(rib) * 24 + 26
text(d, 80, ty2, "On this board", 20, INK, True, 'lm')
onb = ["TB1  supply in: +5 V and GND of the IRM-30-5ST (screw terminals 5.08 mm, 2 poles each, wire entry at the top edge)",
       "TB2 to TB4  SSR inputs: '+' on +5 V, '−' on the collector of Q1 / Q2 / Q3 (2N2222A); R5 to R7, 10 kΩ base to GND",
       "TB5 to TB8  dry contacts (ON/OFF, start, select, steam): SIG through 1 kΩ (R32, R36 to R38) to P0_3, P0_0, P0_1, P0_2;",
       "      10 kΩ pull-ups to 3V3P (R31, R27, R17, R28); C9 100 nF on the ON/OFF line",
       "U4  Adafruit AW9523 on two 1 x 11 sockets; J8 dimmer (pin 5 out, keyed) with C12 100 nF; J10 water level (pin 3 out, keyed)",
       "J3, J4  flow sensors In / Out (JST XH 3-pin, +5 V / SIG / GND), +5 V from TB1, signals to ribbon wires 18 / 20",
       "J14, J15  spare inputs for 5 V sensors (JST XH, +5 V / SIG / GND): 4.7 kΩ to +5 V (R39, R42), 10 kΩ series (R40, R43), 18 kΩ",
       "      to GND (R41, R44), to P0_4 / P0_5;  J16  spare input for a 3.3 V sensor (3V3P / SIG / GND): 1 kΩ (R45) to P0_6, 10 kΩ (R46)",
       "TB9, TB10  spare outputs: +5 V and '−' (collector of Q6 / Q7, 2N2222A, from P1_1 / P1_2 through R47 / R49 1 kΩ, R48 / R50",
       "      10 kΩ base to GND); D3 / D4 1N4148 across the load (small relay coil, buzzer, LED with its resistor; 100 mA max)",
       "J13  2 x 5 header: P0_7, P1_3 to P1_7, 3V3P, +5 V, GND; C13 10 µF on 3V3P at J20; 4 M3 holes"]
for i, t in enumerate(onb):
    text(d, 100, ty2 + 34 + i * 24, t, 15, INK, False, 'lm')

# ---------------------------------------------------------------- pad clearance check
def gap(a, b):
    if a[0] == 'c' and b[0] == 'c':
        return math.hypot(a[1] - b[1], a[2] - b[2]) - a[3] - b[3]
    if a[0] == 'r' and b[0] == 'r':
        dx = max(a[1] - b[3], b[1] - a[3], 0.0); dy = max(a[2] - b[4], b[2] - a[4], 0.0)
        return math.hypot(dx, dy) if (dx or dy) else -1.0
    c, r = (a, b) if a[0] == 'c' else (b, a)
    dx = max(r[1] - c[1], 0.0, c[1] - r[3]); dy = max(r[2] - c[2], 0.0, c[2] - r[4])
    return math.hypot(dx, dy) - c[3]
if '--check' in sys.argv:
    worst = []
    for i in range(len(PADS)):
        for j in range(i + 1, len(PADS)):
            g = gap(PADS[i], PADS[j])
            if g < 0.8:
                worst.append((round(g, 2), PADS[i][-1], PADS[i][1:3], PADS[j][-1], PADS[j][1:3]))
    worst.sort()
    for w in worst[:30]:
        print(w)
    print('pads:', len(PADS), 'pairs under 0.8 mm:', len(worst))

out = base.resize((W, H), Image.LANCZOS).convert('RGB')
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'interconnect_placement.png'))
print('ok')
