# -*- coding: utf-8 -*-
"""Top view, to scale, of the interconnect board (option B, 2026-12-10): placement of the parts, not a routed layout.

It sits in the machine next to the SSRs, the front panel switches, the dimmer and the 5 V supply, and is joined to the carrier
board by a 20-wire ribbon (28 AWG, 1.27 mm) on two keyed 2 x 10 box headers (J5 here, J4 on the carrier). It carries the
AW9523 expander, the ADS1115 module (pressure and 5 V rail), the three SSR transistor stages, the button pull-ups and series
resistors, the JST XH connectors of the machine wiring (pressure, flows, SSRs, controls, dimmer, 5 V), an I2C port, the level sensor port, three spare
inputs, two spare 5 V outputs and a header with the 7 expander pins left. No mains voltage on this board.
Board origin at the top-left corner, x to the right, y down (mm). Run with --check to test the clearances.
Fourth placement (2026-12-16, sections of that date in docs/decisions.md): board 100 x 70 mm; field row J6, J7, J8, TB2, TB3,
TB4 from left to right; ADS1115 (U5) on a 1 x 10 socket above J6 / J7 / J8 with its dividers under it; J12 3 x 8 turned 90 degrees
between R24 and R29, its 14 resistors under the AW9523; TB1, TB5 to TB8 and the dimmer plug J9 right angle, opening to the edge;
J10 "I2C" (3V3P, SCL, SDA, GND) and J11 "LEVEL" (VCC, TRIG, ECHO, GND on ribbon wires 15 / 16 to GPIO 1 / 2; VCC +5 V or 3V3P chosen
by the solder jumper JP1; R63 10 k is always fitted, R64 18 k only at 5 V (Echo divider)),
straight 1 x 4. Renumbered without gaps (2026-12-16): carrier first, then this board. More margin and an even spacing on 2026-12-17
(right-hand column, J12, C11, the parts under U5, R63 / R64). 5 V input filter C17 220 uF + C18 100 nF right of
TB1 (2026-12-16, the 5 V wires pass a few cm from the dimmer); the bottom row of spares moved 7 mm to the right to make room. --check tests the distances between pads, bodies, spacer
bases and board edges (exit code 1 if one is under its minimum); low parts may stand under the two raised modules.
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

SS = 2
W, H = 1720, 1880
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
ORNG = (255, 190, 90)

PADS = []
BODIES = []        # (x0, y0, x1, y1, name), board mm
HEADS = []
def body(x0, y0, x1, y1, name): BODIES.append((x0, y0, x1, y1, name))
def reg_c(cx, cy, r, name): PADS.append(('c', cx, cy, r, name))
def reg_r(x0, y0, x1, y1, name): PADS.append(('r', min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), name))

text(d, W / 2, 36, "Interconnect board: to-scale placement (top view), 100 x 70 mm", 30, INK, True)
text(d, W / 2, 74, "Placed in the machine next to the SSRs, the switches, the dimmer and the 5 V supply. Ribbon (20 wires) to J4 of the carrier board.", 18, GRY)
text(d, W / 2, 100, "No mains voltage on this board. Placement of the KiCad board (fabrication/kicad/interconnect, 2026-12-17).", 18, GRY)

# ---------------------------------------------------------------- board 100 x 70
BW, BH = 100.0, 70.0
rrect(d, X(0) + 6, Y(0) + 8, X(BW) + 6, Y(BH) + 8, 12, fill=(0, 0, 0, 90))
rrect(d, X(0), Y(0), X(BW), Y(BH), 2.5, fill=MASK + (255,), outline=(8, 60, 36, 255), width=3)

def tpad(cx, cy, square=False, ring=1.8, drill=1.0, name='pad'):
    if square:
        rect(d, X(cx) - ring / 2 * K, Y(cy) - ring / 2 * K, X(cx) + ring / 2 * K, Y(cy) + ring / 2 * K, fill=PAD + (255,), outline=(120, 120, 126, 255), width=1)
        reg_r(cx - ring / 2, cy - ring / 2, cx + ring / 2, cy + ring / 2, name)
    else:
        circ(d, X(cx), Y(cy), ring / 2 * K, fill=PAD + (255,), outline=(120, 120, 126, 255), width=1)
        reg_c(cx, cy, ring / 2, name)
    circ(d, X(cx), Y(cy), drill / 2 * K, fill=HOLE + (255,))

def silk(x, y, s, sz=7.5, a='mm'):
    text(d, X(x), Y(y), s, sz, SILK, True, a)

def axial_v(cx, cy, pitch=7.62, label=None, name='R'):
    y0, y1 = cy - pitch / 2, cy + pitch / 2
    body(cx - 1.2, cy - 3.15, cx + 1.2, cy + 3.15, name)
    line(d, [(X(cx), Y(y0)), (X(cx), Y(y1))], (190, 190, 196, 255), 2)
    rrect(d, X(cx) - 1.2 * K, Y(cy) - 3.15 * K, X(cx) + 1.2 * K, Y(cy) + 3.15 * K, 6, fill=(214, 190, 140, 255), outline=(120, 90, 40, 255), width=1)
    for yy in (y0, y1):
        tpad(cx, yy, ring=1.8, drill=0.8, name=name)
    if label:
        d.text((px(X(cx)), px(Y(cy))), label, font=F(6.5, True), fill=INK, anchor='mm')

def axial_h(cx, cy, pitch=7.62, label=None, name='R'):
    x0, x1 = cx - pitch / 2, cx + pitch / 2
    body(cx - 3.15, cy - 1.2, cx + 3.15, cy + 1.2, name)
    line(d, [(X(x0), Y(cy)), (X(x1), Y(cy))], (190, 190, 196, 255), 2)
    rrect(d, X(cx) - 3.15 * K, Y(cy) - 1.2 * K, X(cx) + 3.15 * K, Y(cy) + 1.2 * K, 6, fill=(214, 190, 140, 255), outline=(120, 90, 40, 255), width=1)
    for xx in (x0, x1):
        tpad(xx, cy, ring=1.8, drill=0.8, name=name)
    text(d, X(cx), Y(cy), label, 6.5, INK, True)

def to92(cx, cy, label, name='Q'):
    """In-line TO-92 footprint, 2.54 mm pitch, pins along y: C (square, top), B, E (KiCad TO-92_Inline_Wide). The part is a CDIL
    PN2222A, whose data sheet contradicts itself (C-B-E or E-B-C): measure one; if E-B-C, solder it turned by 180 degrees (the base
    stays in the middle). The outline therefore leaves room for the flat on either side."""
    body(cx - 2.3, cy - 3.35, cx + 2.3, cy + 3.35, name)
    rrect(d, X(cx - 2.3), Y(cy - 3.35), X(cx + 2.3), Y(cy + 3.35), 14, outline=SILK + (255,), width=2)
    for k, pin in enumerate(["C", "B", "E"]):
        yy = cy + (k - 1) * 2.54
        tpad(cx, yy, square=(k == 0), ring=1.5, drill=0.8, name=name)
        d.text((px(X(cx - 1.55)), px(Y(yy))), pin, font=F(5.5, True), fill=SILK, anchor='mm')
    text(d, X(cx), Y(cy + 4.3), label, 8, SILK, True)

def cap_v(cx, y0, label, name, la='below'):
    body(cx - 1.25, y0 - 1.23, cx + 1.25, y0 + 3.77, name)
    rrect(d, X(cx - 1.25), Y(y0 - 1.23), X(cx + 1.25), Y(y0 + 3.77), 8, fill=(196, 128, 60, 255), outline=(110, 66, 24, 255), width=1)
    tpad(cx, y0, ring=1.6, drill=0.8, name=name); tpad(cx, y0 + 2.54, ring=1.6, drill=0.8, name=name)
    if la == 'below':
        text(d, X(cx), Y(y0 + 4.5), label, 7, SILK, True)
    else:
        text(d, X(cx + 1.7), Y(y0 + 1.27), label, 7, SILK, True, 'lm')

def cap_h(x0, cy, label, name, plus=False):
    body(x0 - 1.23, cy - 1.25, x0 + 3.77, cy + 1.25, name)
    rrect(d, X(x0 - 1.23), Y(cy - 1.25), X(x0 + 3.77), Y(cy + 1.25), 8, fill=(196, 128, 60, 255), outline=(110, 66, 24, 255), width=1)
    tpad(x0, cy, square=plus, ring=1.6, drill=0.8, name=name); tpad(x0 + 2.54, cy, ring=1.6, drill=0.8, name=name)
    text(d, X(x0 + 4.4), Y(cy), label, 7, SILK, True, 'lm')
    if plus:
        silk(x0 - 2.1, cy, "+", 11)

def xh(cx, cy, labs, name):
    """JST XH vertical (B2B / B3B-XH-A), pins along x (pin 1 on the left), pitch 2.5 mm, body (2.5 (n - 1) + 4.9) x 5.8."""
    n = len(labs); hw = (2.5 * (n - 1) + 4.9) / 2
    for i in range(n):
        xx = cx + (i - (n - 1) / 2) * 2.5
        tpad(xx, cy, square=(i == 0), ring=1.8, drill=1.0, name=name)
        d.text((px(X(xx)), px(Y(cy - 3.6))), labs[i], font=F(5.5, True), fill=SILK, anchor='mm')
    rect(d, X(cx - hw), Y(cy - 2.9), X(cx + hw), Y(cy + 2.9), outline=SILK + (255,), width=2)
    body(cx - hw, cy - 2.9, cx + hw, cy + 2.9, name)

def xh_ra(pxx, py0, labs, name, side, title, pin1_last=False):
    """JST XH right angle (S2B / S4B-XH-A): pins along y from py0 (labs from the top), pitch 2.5 mm; the mating face points to
    -x (side -1) or +x (side +1). Pin 1 (square pad) is the top one, or the bottom one with pin1_last (S2B-XH-A with its face to
    +x: the KiCad footprint turned that way has pin 1 at the bottom, 2026-12-17). Body 11.5 mm deep, the pins 2.3 mm from its back: (2.5 (n - 1) + 4.9) x 11.5."""
    n = len(labs)
    x0, x1 = (pxx - 9.2, pxx + 2.3) if side < 0 else (pxx - 2.3, pxx + 9.2)
    y0, y1 = py0 - 2.45, py0 + (n - 1) * 2.5 + 2.45
    body(x0, y0, x1, y1, name)
    rect(d, X(x0), Y(y0), X(x1), Y(y1), outline=SILK + (255,), width=2)
    fx = x0 if side < 0 else x1                        # mating face, drawn thick
    line(d, [(X(fx), Y(y0)), (X(fx), Y(y1))], (250, 200, 60, 255), 4)
    for i in range(n):
        yy = py0 + i * 2.5
        tpad(pxx, yy, square=(i == (n - 1 if pin1_last else 0)), ring=1.8, drill=1.0, name=name)
        d.text((px(X(pxx - side * 1.6)), px(Y(yy))), labs[i], font=F(5.5, True), fill=SILK, anchor='rm' if side > 0 else 'lm')
    tx = (x0 + pxx - 1.6) / 2 if side < 0 else (pxx + 1.6 + x1) / 2
    for k, t in enumerate(title.split('\n')):
        text(d, X(tx + side * 1.2), Y((y0 + y1) / 2 + (k - (title.count('\n')) / 2) * 1.3), t, 6.5, SILK, True)

def pss4_ra_left(pxx, py0, labs, name, title):
    """PSS 254/4W right angle, pins along y from py0 (pin 1 at the top), pitch 2.54 mm, mating face towards -x. Body 3.05 to
    11.25 mm from the pins, pin tips 12.65 mm, 10.16 wide. At J9 the pin tips overhang the board edge by about 0.8 mm (accepted: the
    plug mates beyond the edge); --check tests the moulded body only."""
    x0, x1 = pxx - 11.25, pxx + 0.9
    y0, y1 = py0 - 1.27, py0 + 3 * 2.54 + 1.27
    body(x0, y0, x1, y1, name)
    rect(d, X(pxx - 11.25), Y(y0), X(pxx - 3.05), Y(y1), outline=SILK + (255,), width=2)
    line(d, [(X(pxx - 6.25), Y(y0)), (X(pxx - 6.25), Y(y1))], (250, 200, 60, 255), 4)     # mating face
    for i in range(4):
        yy = py0 + i * 2.54
        tpad(pxx, yy, square=(i == 0), ring=1.8, drill=1.0, name=name)
        d.text((px(X(pxx - 1.6)), px(Y(yy))), labs[i], font=F(5.5, True), fill=SILK, anchor='rm')
    for k, t in enumerate(title.split('\n')):
        text(d, X(pxx - 8.8), Y((y0 + y1) / 2 + (k - (title.count('\n')) / 2) * 1.3), t, 6.5, SILK, True)

def pss4_v(x0, y0, labels, title):
    """PSS 254/4G straight, along x, pin 1 on the left: body 10.16 x 5.8 (Reichelt), drawn 10.2 x 6.0 and drilled 1.1 mm as a
    margin (no drawing read, part not received)."""
    name = title.split()[0]
    body(x0 - 1.29, y0 - 3.0, x0 + 3 * 2.54 + 1.29, y0 + 3.0, name)
    for i in range(4):
        tpad(x0 + i * 2.54, y0, square=(i == 0), ring=1.7, drill=1.1, name=name)
        d.text((px(X(x0 + i * 2.54)), px(Y(y0 + 2.1))), labels[i], font=F(5.5, True), fill=SILK, anchor='mm')
    rect(d, X(x0 - 1.29), Y(y0 - 3.0), X(x0 + 3 * 2.54 + 1.29), Y(y0 + 3.0), outline=SILK + (255,), width=2)
    text(d, X(x0 + 3 * 1.27), Y(y0 - 1.9), title, 7, SILK, True)

def strip_h(x0, y0, labels, title):
    """Straight 1 x n header turned to lie along x: pin 1 on the left, names under the pins, title above."""
    n = len(labels)
    body(x0 - 1.4, y0 - 1.4, x0 + (n - 1) * 2.54 + 1.4, y0 + 1.4, title.split()[0])
    for i in range(n):
        tpad(x0 + i * 2.54, y0, square=(i == 0), ring=1.7, drill=1.0, name=title.split()[0])
        d.text((px(X(x0 + i * 2.54)), px(Y(y0 + 2.1))), labels[i], font=F(5.5, True), fill=SILK, anchor='mm')
    rect(d, X(x0 - 1.4), Y(y0 - 1.4), X(x0 + (n - 1) * 2.54 + 1.4), Y(y0 + 1.4), outline=SILK + (255,), width=2)
    text(d, X(x0 + (n - 1) * 1.27), Y(y0 - 2.4), title, 7.5, SILK, True)

# mounting holes, 4.0 mm, not plated, in the four corners, for self-adhesive spacers (Reichelt AHS 4,8: base 7.1 mm, drawn as a circle)
for (cx, cy) in [(4.0, 4.0), (96.0, 4.0), (4.0, 66.0), (96.0, 66.0)]:
    circ(d, X(cx), Y(cy), 2.0 * K, fill=HOLE + (255,), outline=(120, 120, 126, 255), width=1)
    reg_c(cx, cy, 2.0, 'MH')
    HEADS.append((cx, cy, 3.55, 'spacer (%g, %g)' % (cx, cy)))
    circ(d, X(cx), Y(cy), 3.55 * K, outline=SILK + (255,), width=2)

# ================================================================= J5: straight 2 x 10 box header, ribbon leaving to the left edge
J20X, J20Y = 13.0, 19.6
J20_SIG = ["+5V", "+5V", "+5V", "GND", "GND", "PUMP", "BOIL", "VALV", "GND", "SDA",
           "GND", "SCL", "GND", "INT", "TRIG", "ECHO", "3V3P", "FIN", "GND", "FOUT"]
for k in range(10):
    yy = J20Y - 11.43 + k * 2.54
    tpad(J20X - 1.27, yy, square=(k == 0), ring=1.7, drill=1.0, name='J5')
    tpad(J20X + 1.27, yy, ring=1.7, drill=1.0, name='J5')
    d.text((px(X(J20X - 5.4)), px(Y(yy))), "%d %s | %d %s" % (2 * k + 1, J20_SIG[2 * k], 2 * k + 2, J20_SIG[2 * k + 1]), font=F(5.5, True),
           fill=ORNG if k == 7 else SILK, anchor='rm')
SH = (J20X - 4.45, J20Y - 16.5, J20X + 4.45, J20Y + 16.5)
body(*SH, 'J5')
rect(d, X(SH[0]), Y(SH[1]), X(SH[2]), Y(SH[3]), outline=SILK + (255,), width=2)
rect(d, X(SH[0]) - 0.6 * K, Y(J20Y - 2.25), X(SH[0]) + 0.6 * K, Y(J20Y + 2.25), fill=MASK + (255,), outline=SILK + (255,), width=2)   # key notch
silk(J20X, SH[1] - 1.1, "J5 ribbon", 7.5)
# the ribbon arriving from the left (translucent over the board, so the pin names stay readable), red wire = pin 1
rect(o, px(X(-12.0)) / SS, px(Y(J20Y - 12.7)) / SS, px(X(0)) / SS, px(Y(J20Y + 12.7)) / SS, fill=(170, 170, 178, 170), outline=(120, 120, 128, 220), width=2)
rect(o, px(X(0)) / SS, px(Y(J20Y - 12.7)) / SS, px(X(SH[0] + 0.8)) / SS, px(Y(J20Y + 12.7)) / SS, fill=(170, 170, 178, 55), outline=(120, 120, 128, 160), width=2)
o.line([(px(X(-12.0)), px(Y(J20Y - 12.7 + 0.635))), (px(X(SH[0] + 0.8)), px(Y(J20Y - 12.7 + 0.635)))], fill=(200, 40, 40, 230), width=2 * SS)
text(o, X(-7.0), Y(J20Y - 14.2), "to J4", 9, INK, True)

# ================================================================= left edge, under the ribbon: dimmer plug J9, then 5 V in TB1
# (J9 PSS 254/4W, TB1 JST XH right angle, both opening to the left edge)
pss4_ra_left(11.86, 39.09, ["3V3P", "GND", "SDA", "SCL"], 'J9', "J9\nDIMMER")
xh_ra(9.8, 52.25, ["+5V", "GND"], 'TB1', -1, "TB1\n5V IN")
cap_v(15.0, 38.0, "C12", 'C12', la='right')             # 100 nF next to the dimmer plug
# 5 V input filter (2026-12-16, Vivien): the 5 V wires pass a few cm from the dimmer, C1 / C2 are 30 cm away on the carrier.
# C17 220 uF 10 V (radial 6.3 mm footprint, 2.5 mm pitch, square pad = +) and C18 100 nF, right of TB1
C17X, C17Y = 15.75, 54.0
circ(d, X(C17X), Y(C17Y), 3.15 * K, fill=(40, 52, 104, 255), outline=SILK + (255,), width=2)
body(C17X - 3.15, C17Y - 3.15, C17X + 3.15, C17Y + 3.15, 'C17')
tpad(C17X - 1.25, C17Y, square=True, ring=1.8, drill=0.8, name='C17'); tpad(C17X + 1.25, C17Y, ring=1.8, drill=0.8, name='C17')
silk(C17X - 1.25, C17Y - 2.0, "+", 9); silk(C17X + 0.6, C17Y + 2.0, "C17", 6)
cap_h(13.9, 59.6, "", 'C18'); silk(15.17, 59.6, "C18", 5)

# ================================================================= AW9523 breakout (Adafruit 38.1 x 17.78) on two 1 x 11 sockets
AX0, AY0 = 20.0, 1.2
AWW, AWH = 38.1, 17.78
def aw(ex, ey): return (AX0 + ex, AY0 + AWH - ey)    # Eagle (top view, y up) -> board
JP1 = ["VIN", "GND", "SCL", "SDA", "INT", "RST", "P1_0", "P1_1", "P1_2", "P1_3", "P0_0"]
JP7 = ["P0_1", "P0_2", "P0_3", "P0_4", "P0_5", "P0_6", "P0_7", "P1_4", "P1_5", "P1_6", "P1_7"]
for i in range(11):
    x_, y_ = aw(6.35 + i * 2.54, 2.54)
    tpad(x_, y_, square=(i == 0), ring=1.7, drill=1.0, name='AW_JP1')
    d.text((px(X(x_)), px(Y(y_ + 1.75))), JP1[i], font=F(5.5, True), fill=ORNG if JP1[i] in ("P1_0", "P1_3") else SILK, anchor='mm')
    x_, y_ = aw(31.75 - i * 2.54, 15.24)
    tpad(x_, y_, ring=1.7, drill=1.0, name='AW_JP7')
    d.text((px(X(x_)), px(Y(y_ - 1.75))), JP7[i], font=F(5.5, True), fill=ORNG if JP7[i] in ("P0_7", "P1_4", "P1_5", "P1_6", "P1_7") else SILK, anchor='mm')
for ey in (2.54, 15.24):
    xa, ya = aw(6.35, ey); xb, yb = aw(31.75, ey)
    rect(d, X(xa) - 1.3 * K, Y(ya) - 1.3 * K, X(xb) + 1.3 * K, Y(yb) + 1.3 * K, outline=SILK + (255,), width=2)
    body(xa - 1.27, ya - 1.27, xb + 1.27, yb + 1.27, 'U4 socket')
# under the AW9523 (flat, 8.5 mm free): the 14 resistors of J12, 1 kOhm in series (R49, R51, ...) and 10 kOhm pull-up to 3V3P
# (R50, R52, ...) for each signal pin, from P0_7 on the left to P1_7 on the right
J13_PINS = ["P0_7", "P1_0", "P1_3", "P1_4", "P1_5", "P1_6", "P1_7"]
for i in range(14):
    axial_v(AX0 + AWW / 2 + (i - 6.5) * 2.9, AY0 + AWH / 2, label="R%d" % (49 + i), name="R%d" % (49 + i))

# coffee cup logo (silkscreen), right of the AW9523, between its sockets and R27 / R28, above R63 / R64: fabrication/kicad/interconnect/
# coffee_logo.png, drawn as in place_interconnect.py (bright = solid, medium = stripes 0.3 mm wide, every 0.6 mm)
LGX, LGY, LGW = 58.6, 1.2, 14.0                       # top-left corner and width of the png (mm), as in the KiCad board (2026-12-17):
                                                      # 14 mm wide, "Rev 1.0" under it, JP1 under that
lg_img = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fabrication', 'kicad', 'interconnect',
                                 'coffee_logo.png')).convert('L')
LGH = LGW * lg_img.size[1] / lg_img.size[0]
lw, lh = int(round(px(LGW * K))), int(round(px(LGH * K)))
lg_img = lg_img.resize((lw, lh), Image.LANCZOS)
stripe = px(0.3 * K)
lg_mask = Image.new('L', (lw, lh), 0)
lg_mask.putdata([255 if (v > 150 or (110 < v <= 150 and int((n // lw) / stripe) % 2 == 0)) else 0
                 for n, v in enumerate(lg_img.tobytes())])
base.paste(Image.new('RGBA', (lw, lh), SILK + (255,)), (int(px(X(LGX))), int(px(Y(LGY)))), lg_mask)
silk(LGX + LGW / 2, 13.3, "Rev 1.0", 5.5)

# ================================================================= ADS1115 module (Joy-it COM-KY053ADC, 28 x 18 x 12 mm) on a 1 x 10 socket
# along its front long edge, held at the back by ONE M2.5 spacer (right hole only, board hole 3.2 mm: one dimension to match, +/- 0.35 mm of play). Joy-it's drawing (sensorkit.joy-it.net, KY-053.svg, scaled by the
# 2.54 mm pitch): pin row centred on the long edge, two 2.7 mm holes in line with pins 1 and 10, 10.46 mm behind the row. The same
# drawing gives a 26.2 x 13.5 mm board, not 28 x 18: the 28 x 18 envelope is kept, the row assumed 2.0 mm from the edge (measure).
UX0, UY0 = 18.4, 20.0                                  # 0.4 mm lower (2026-12-17): 1.0 mm from U4 instead of 0.62
UW, UH = 28.0, 18.0
ADS = ["VDD", "GND", "SCL", "SDA", "ADDR", "ALRT", "A0", "A1", "A2", "A3"]
UPY = UY0 + UH - 2.0
for i in range(10):
    xx = UX0 + UW / 2 + (i - 4.5) * 2.54
    tpad(xx, UPY, square=(i == 0), ring=1.7, drill=1.0, name='U5')
    d.text((px(X(xx)), px(Y(UPY - 1.85))), ADS[i], font=F(5, True), fill=SILK, anchor='mm')
rect(d, X(UX0 + UW / 2 - 12.7), Y(UPY - 1.27), X(UX0 + UW / 2 + 12.7), Y(UPY + 1.27), outline=SILK + (255,), width=2)
body(UX0 + UW / 2 - 12.7, UPY - 1.27, UX0 + UW / 2 + 12.7, UPY + 1.27, 'U5 socket')
# The hole is a 5.2 x 5.2 mm rounded square (corner radius 1.6): the M2.5 screw can sit +/- 1 mm off, front to back AND left to
# right (2026-12-17, Vivien), because the module's size and holes are not measured. One 6 mm washer on each side of the board
# (under the screw head and under the spacer) keeps the screw and the hex spacer from going into the hole.
for k in (9,):                                         # one spacer hole, under the module's right hole (M2.5 hex spacer, 5 mm across flats,
                                                       # 10 mm + 0.5 mm washer: socket 8 + plastic of the male header 2.5); left hole stays free
    hx, hy = UX0 + UW / 2 + (k - 4.5) * 2.54, UPY - 10.46
    rrect(d, X(hx - 2.6), Y(hy - 2.6), X(hx + 2.6), Y(hy + 2.6), 1.6 * K, fill=HOLE + (255,), outline=(120, 120, 126, 255), width=1)
    rrect(d, X(hx - 4.0), Y(hy - 4.0), X(hx + 4.0), Y(hy + 4.0), 3.0 * K, outline=SILK + (255,), width=2)
    reg_r(hx - 2.6, hy - 2.6, hx + 2.6, hy + 2.6, 'U5_hole')
    for dx in (-1.0, 1.0):                             # the washer at the four ends of the play
        for dy in (-1.0, 1.0):
            HEADS.append((hx + dx, hy + dy, 3.0, 'U5 washer (%g, %g)' % (round(hx + dx, 2), round(hy + dy, 2))))
# dividers 10 kOhm / 12 kOhm (R33 / R34: pressure sensor to A0, R35 / R36: +5 V rail to A1) and 100 nF C9 / C10, flat under the
# module, left of its spacer
# (2026-12-17: the seven resistors at a 3.0 mm pitch, the four capacitors evenly spread and 0.4 mm lower, with the module)
for i, name in enumerate(["R33", "R34", "R35", "R36"]):
    axial_v(25.9 + i * 3.0, 25.8, label=name, name=name)
cap_h(25.65, 32.4, "", 'C9'); silk(26.92, 32.4, "C9", 5)
cap_h(32.05, 32.4, "", 'C10'); silk(33.32, 32.4, "C10", 5)
# the two analogue inputs on the top rows of J12: A2 (3.3 V sensor, R65 1 kOhm in series, C15) and A3 (5 V sensor, R66 10 kOhm /
# R67 12 kOhm divider as for the pressure, C16)
for name, xx in (("R66", 19.9), ("R67", 22.9), ("R65", 37.8)):
    axial_v(xx, 25.8, label=name, name=name)
cap_h(19.3, 32.4, "", 'C16'); silk(20.57, 32.4, "C16", 5)
cap_h(38.4, 32.4, "", 'C15'); silk(39.67, 32.4, "C15", 5)

# ================================================================= field row: J6 (pressure), J7 / J8 (flows), TB2 to TB4 (SSRs)
FY = 46.0
xh(18.3, FY, ["+5V", "SIG", "GND"], 'J6');  silk(18.3, FY + 4.0, "J6 PRESSURE")
xh(29.0, FY, ["+5V", "SIG", "GND"], 'J7');   silk(29.0, FY + 4.0, "J7 FLOW IN")
xh(40.3, FY, ["+5V", "SIG", "GND"], 'J8');   silk(40.3, FY + 4.0, "J8 FLOW OUT")
for k, (ref, name) in enumerate([("TB2", "PUMP"), ("TB3", "BOILER"), ("TB4", "VALVE")]):
    cx = 50.5 + k * 9.0
    to92(cx - 1.5, 36.0, "Q%d" % (k + 1), name="Q%d" % (k + 1))
    axial_v(cx + 2.9, 36.0, label="R%d" % (22 + k), name="R%d" % (22 + k))
    xh(cx, FY, ["+5V", "−"], ref)
    silk(cx, FY + 4.0, ref + " " + name)

# ================================================================= J10 "I2C" (3V3P / SCL / SDA / GND) and J11 "LEVEL" (same order as the sensor
# pins VCC / Trig / Echo / GND: a straight cable fits), both PSS 254/4G. Two options (2026-12-16, Vivien), chosen once the module is received:
# R63 10 kOhm (in series with Echo) is fitted in both cases, only R64 18 kOhm (to GND) changes:
# Chosen: HC-SR04P from Funduino, on 3.3 V.
# - HC-SR04 (5 V only): JP1 pads 1-2 bridged (+5V), R64 fitted: Echo 5 V divided to about 3.2 V;
# - HC-SR04P (3 to 5.5 V): JP1 pads 2-3 bridged (3V3P), R64 left out: Echo 3.3 V through R63 + R14 = 11 kOhm into a high
#   impedance input (time constant about 0.55 us for 50 pF).
# Trig is 3.3 V from GPIO 1 in both cases. C14 100 nF on the sensor supply, next to J11.
pss4_v(49.9, 25.0, ["3V3P", "SCL", "SDA", "GND"], "J10 I2C")     # 0.9 mm right (2026-12-17): room for the U5 washer
pss4_v(61.5, 25.0, ["VCC", "TRIG D0", "ECHO D1", "GND"], "J11 LEVEL")   # D0 / D1 = XIAO pin names of GPIO 1 / GPIO 2
# JP1: 3-pad solder jumper (KiCad SolderJumper_3_Open, pads 1.0 x 1.5 mm, pitch 1.3 mm): 1 = +5V, 2 = J11 VCC, 3 = 3V3P
JPX, JPY = 60.3, 15.2                                  # under the logo (2026-12-17, KiCad): was 59.6, 29.5
body(JPX - 0.8, JPY - 1.05, JPX + 3.4, JPY + 1.05, 'JP1')    # its silkscreen outline: flat SMD pads, no height
for k in range(3):
    xx = JPX + k * 1.3
    rect(d, X(xx - 0.5), Y(JPY - 0.75), X(xx + 0.5), Y(JPY + 0.75), fill=PAD + (255,), outline=(120, 120, 126, 255), width=1)
    reg_r(xx - 0.5, JPY - 0.75, xx + 0.5, JPY + 0.75, 'JP1')
rect(d, X(JPX - 0.8), Y(JPY - 1.05), X(JPX + 3.4), Y(JPY + 1.05), outline=SILK + (255,), width=2)
d.text((px(X(JPX - 1.0)), px(Y(JPY))), "JP1  5V", font=F(5.5, True), fill=SILK, anchor='rm')
d.text((px(X(JPX + 3.6)), px(Y(JPY))), "3V3", font=F(5.5, True), fill=SILK, anchor='lm')
silk(JPX + 1.3, JPY + 1.95, "5V: 1-2 + R64", 5.5); silk(JPX + 1.3, JPY + 2.95, "3V3: 2-3, no R64", 5.5)   # as in KiCad (2026-12-17)
cap_h(66.4, 29.8, "C14", 'C14')                         # 100 nF on the J11 supply
axial_h(56.2, 20.25, label="R63", name="R63")         # 0.3 mm apart each (2026-12-17): pads 1.18 mm apart
axial_h(66.8, 20.25, label="R64", name="R64")
# 3V3P reservoir, near the I2C ports and the modules. Tantalum: square pad = + on the 3V3P side (exact side to be confirmed
# at routing)
cap_h(49.3, 29.8, "C13 10µ", 'C13', plus=True)

# ================================================================= J12: 3 x 8 male header turned 90 degrees, between R24 and R29:
# one row per free expander pin (3V3P / SIG / GND from left to right), the supply row last (3V3P / +5 V / GND)
J13X, J13Y = 75.6, 23.6                                # 0.6 mm to the right (2026-12-17): 1.6 mm from R24, room for its row names
J12 = J13_PINS + ["PWR"]
for i in range(8):
    for c_ in range(3):
        tpad(J13X + c_ * 2.54, J13Y + i * 2.54, square=False, ring=1.7, drill=1.0, name='J12')
    d.text((px(X(J13X + 6.6)), px(Y(J13Y + i * 2.54))), J12[i], font=F(5.5, True), fill=ORNG if i == 7 else SILK, anchor='lm')
for c_, lab in enumerate(("V+", "SIG", "GND")):
    d.text((px(X(J13X + c_ * 2.54)), px(Y(J13Y - 2 * 2.54 - 2.0))), lab, font=F(5, True), fill=SILK, anchor='mm')
d.text((px(X(J13X + 2.54)), px(Y(J13Y + 7 * 2.54 + 2.0))), "3V3P  +5V  GND", font=F(5, True), fill=ORNG, anchor='mm')
# the two ADC rows above P0_7 (3 x 10 in all): 5 V input at the top, then 3.3 V; supply / signal / GND like the others
for j, (name, supply) in enumerate((("A3 5V", "+5V"), ("A2 3V3", "3V3P"))):
    yy = J13Y - (2 - j) * 2.54
    for c_ in range(3):
        tpad(J13X + c_ * 2.54, yy, square=(c_ == 0 and j == 0), ring=1.7, drill=1.0, name='J12')
    d.text((px(X(J13X - 1.7)), px(Y(yy))), supply, font=F(5.5, True), fill=ORNG, anchor='rm')
    d.text((px(X(J13X + 6.6)), px(Y(yy))), name, font=F(5.5, True), fill=ORNG, anchor='lm')
line(d, [(X(J13X - 1.4), Y(J13Y - 1.27)), (X(J13X + 6.48), Y(J13Y - 1.27))], ORNG + (255,), 2)
JB = (J13X - 1.4, J13Y - 2 * 2.54 - 1.4, J13X + 5.08 + 1.4, J13Y + 7 * 2.54 + 1.4)
rect(d, X(JB[0]), Y(JB[1]), X(JB[2]), Y(JB[3]), outline=SILK + (255,), width=2)
line(d, [(X(JB[0]), Y(J13Y + 6.5 * 2.54)), (X(JB[2]), Y(J13Y + 6.5 * 2.54))], ORNG + (255,), 2)
body(*JB, 'J12')
silk(J13X + 2.54, J13Y - 2 * 2.54 - 3.4, "J12 free pins + ADC", 7)

# ================================================================= the controls: JST XH right angle on the right edge (dry contacts,
# SIG / GND), opening to the edge. Each has its 1 kOhm series resistor and 10 kOhm pull-up to 3V3P; the pairs of ON/OFF, STEAM and
# SELECT lie in the gaps above their plug, the pair of START above the column (the spacer leaves no room in the corner).
# Spread evenly (2026-12-17, Vivien): the column fills the room between the two right spacer bases (y 7.55 to 62.45) with the
# same gap, about 1.0 mm, between every two bodies and at both ends (was 0.5 to 0.75 mm, and 5.35 mm under TB7); pairs at a
# 3.4 mm pitch. C11 (on P0_3, after R25: anywhere along that track) moved from the right of J12 to the left of TB6, which leaves
# the room right of J12 to its row names.
BTN = [("TB6", "START", "R27", "R28"), ("TB5", "ON/OFF", "R25", "R26"), ("TB8", "STEAM", "R31", "R32"), ("TB7", "SELECT", "R29", "R30")]
CY = [12.25, 27.4, 42.6, 57.75]
for k, (ref, name, rs, rp) in enumerate(BTN):
    xh_ra(90.2, CY[k] - 1.25, ["GND", "SIG"], ref, 1, ref + "\n" + name, pin1_last=True)   # pin 1 SIG at the bottom (KiCad)
    if k == 0:
        axial_h(80.5, 4.0, label=rs, name=rs); axial_h(80.5, 7.4, label=rp, name=rp)
    else:
        axial_h(93.0, CY[k - 1] + 5.9, label=rs, name=rs); axial_h(93.0, CY[k - 1] + 9.3, label=rp, name=rp)
cap_v(85.4, 10.0, "C11", 'C11', la='below')               # 100 nF on the ON/OFF line (P0_3)

# ================================================================= spare inputs (JST XH 3-pin, bottom edge) and outputs (JST XH 2-pin)
# J13 / J14, 5 V sensors: +5V / SIG / GND; SIG with 4.7 kOhm to +5 V, then 10 kOhm in series and 18 kOhm to GND, to P0_4 / P0_5.
# J15, a 3.3 V sensor: 3V3P / SIG / GND; 1 kOhm to P0_6, 10 kOhm pull-up. TB9 / TB10: +5 V and '-' (collector of a PN2222A from
# P1_1 / P1_2 through 1 kOhm, 10 kOhm base to GND, 1N4148 across the load). The whole row moved 7 mm to the right on 2026-12-16
# (room for C17 / C18 next to TB1).
SPY, SRY = 66.0, 55.6
for ref, name, cx, rr in [("J13", "IN1 5V P0_4", 23.8, ("R37", "R38", "R39")), ("J14", "IN2 5V P0_5", 37.0, ("R40", "R41", "R42"))]:
    xh(cx, SPY, ["+5V", "SIG", "GND"], ref)
    silk(cx, 60.9, ref + " " + name, 6.5)
    for k, rn in enumerate(rr):
        axial_v(cx - 3.0 + k * 3.0, SRY, label=rn, name=rn)
xh(49.0, SPY, ["3V3P", "SIG", "GND"], 'J15')
silk(49.0, 60.9, "J15 IN3 3V3P P0_6", 6.5)
axial_v(47.5, SRY, label="R43", name="R43"); axial_v(50.5, SRY, label="R44", name="R44")
for ref, name, x0, q, rb, rd, dd in [("TB9", "OUT1 P1_1", 57.0, "Q4", "R45", "R46", "D2"), ("TB10", "OUT2 P1_2", 74.0, "Q5", "R47", "R48", "D3")]:
    xh(x0 + 6.0, SPY, ["+5V", "−"], ref)
    silk(x0 + 6.0, 60.9, ref + " " + name, 6.5)
    to92(x0 + 0.5, 56.3, q, name=q)
    axial_v(x0 + 5.9, SRY, label=rb, name=rb)
    axial_v(x0 + 8.9, SRY, label=rd, name=rd)
    axial_v(x0 + 11.9, SRY, label=dd, name=dd)
    line(d, [(X(x0 + 10.7), Y(SRY - 2.6)), (X(x0 + 13.1), Y(SRY - 2.6))], SILK + (255,), 2)      # cathode band towards +5 V

# ================================================================= raised modules, translucent
rrect(o, px(X(AX0)) / SS, px(Y(AY0)) / SS, px(X(AX0 + AWW)) / SS, px(Y(AY0 + AWH)) / SS, 6, fill=(240, 240, 248, 95), outline=(240, 240, 248, 255), width=3)
rrect(o, px(X(AX0 + AWW / 2 - 15.5)) / SS, px(Y(AY0 + AWH / 2 - 1.0)) / SS, px(X(AX0 + AWW / 2 + 15.5)) / SS, px(Y(AY0 + AWH / 2 + 1.0)) / SS, 4, fill=(40, 70, 52, 230))
text(o, X(AX0 + AWW / 2), Y(AY0 + AWH / 2), "U4  AW9523 breakout 38.1 x 17.8, 0x58, on sockets (J12 resistors under it)", 8, (235, 235, 240), True)
rrect(o, px(X(UX0)) / SS, px(Y(UY0)) / SS, px(X(UX0 + UW)) / SS, px(Y(UY0 + UH)) / SS, 6, fill=(60, 90, 200, 105), outline=(170, 190, 255, 255), width=3)
text(o, X(UX0 + 23.5), Y(UY0 + 9.75), "U5 ADS1115", 9, (235, 240, 255), True)
text(o, X(UX0 + 23.5), Y(UY0 + 10.95), "0x48", 8, (235, 240, 255), True)
body(AX0, AY0, AX0 + AWW, AY0 + AWH, 'U4'); body(UX0, UY0, UX0 + UW, UY0 + UH, 'U5')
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
dim_h(0, BW, BH + 2.5, "100 mm")
dim_v(BW + 2.5, 0, BH, "70 mm")

# ---------------------------------------------------------------- notes below the board
ty = Y(BH) + 70
text(d, 80, ty, "Ribbon (J5 here = J4 on the carrier, same numbering; IDC plugs keyed, red wire on pin 1)", 20, INK, True, 'lm')
rib = ["1-3  +5 V (the supply, from TB1, to the carrier)", "4, 5, 9, 11, 13, 19  GND",
       "6, 7, 8  SSR commands pump, boiler, valve (GPIO 6 / 7 / 8, 1 kΩ on the carrier)",
       "10, 12  SDA, SCL (GPIO 40 / 41, 100 Ω on the carrier): AW9523 0x58, ADS1115 0x48, dimmer 0x50, J10",
       "14  AW9523 INT (10 kΩ pull-up on the carrier)", "15, 16  level sensor Trig / Echo (J11 here, Echo through R63, divided by R64 at 5 V; R13 / R14 1 kΩ on the carrier, GPIO 1 / 2)",
       "17  3V3P (from U3 on the carrier: AW9523, ADS1115, pull-ups, dimmer, J10, J11 (JP1 2-3), J15, J12)",
       "18, 20  flow In / flow Out pulses (J7 / J8 here; R6 to R11, C3, C4 on the carrier, GPIO 44 / 39)"]
for i, t in enumerate(rib):
    text(d, 100, ty + 34 + i * 24, t, 15, INK, False, 'lm')
ty2 = ty + 34 + len(rib) * 24 + 26
text(d, 80, ty2, "On this board", 20, INK, True, 'lm')
onb = ["TB1  supply in (+5 V, GND of the IRM-30-5ST, JST XH right angle), C17 220 µF + C18 100 nF next to it; J9  pump dimmer (3V3P, GND, SDA, SCL), PSS 254/4W",
       "TB2 to TB4  SSR inputs (JST XH 2-pin): '+' on +5 V, '−' on the collector of Q1 / Q2 / Q3 (PN2222A); R22 to R24, 10 kΩ base to GND",
       "TB5 to TB8  dry contacts ON/OFF, start, select, steam (JST XH right angle to the right edge), to P0_3, P0_0, P0_1, P0_2: 1 kΩ in",
       "      series R25, R27, R29, R31 and 10 kΩ pull-up to 3V3P R26, R28, R30, R32; C11 100 nF on the ON/OFF line",
       "J6  pressure sensor, J7 / J8  flow sensors In / Out (JST XH 3-pin, +5 V / SIG / GND); +5 V from TB1, flows to ribbon wires 18 / 20",
       "U5  ADS1115 (Joy-it COM-KY053ADC, 28 x 18 x 12) on a 1 x 10 socket and one M2.5 spacer (right hole): VDD 3V3P, ADDR GND; A0 = J6 through",
       "      R33 10 kΩ / R34 12 kΩ + C9 100 nF, A1 = +5 V rail through R35 10 kΩ / R36 12 kΩ + C10 100 nF (measure them before soldering)",
       "U4  Adafruit AW9523 on two 1 x 11 sockets;  J10 'I2C' (3V3P / SCL / SDA / GND);  J11 'LEVEL' (VCC / TRIG / ECHO / GND), C14 100 nF;",
       "      R63 10 kΩ always fitted; JP1 sets VCC: HC-SR04 on +5V with R64 18 kΩ (Echo 3.2 V), or HC-SR04P on 3V3P without R64 (chosen)",
       "J12  3 x 10 header, supply / SIG / GND per row: top A3 (5 V sensor, R66 / R67 + C16) and A2 (3.3 V, R65 + C15), then P0_7, P1_0, P1_3 to P1_7, supply row last (3V3P / +5 V / GND); on each SIG",
       "      1 kΩ in series and 10 kΩ pull-up to 3V3P (R49 to R62, under U4; fit them pin by pin); C12 100 nF (dimmer), C13 10 µF (3V3P)",
       "J13, J14  spare inputs for 5 V sensors: 4.7 kΩ to +5 V (R37, R40), 10 kΩ series (R38, R41), 18 kΩ to GND (R39, R42), to P0_4 / P0_5;",
       "      J15  spare input for a 3.3 V sensor: 1 kΩ (R43) to P0_6, 10 kΩ (R44);  TB9, TB10  spare outputs, +5 V and '−' (Q4 / Q5 from",
       "      P1_1 / P1_2 through R45 / R47 470 Ω, R46 / R48 10 kΩ base to GND, D2 / D3 1N4148); 4 holes of 4.0 mm (AHS 4,8 spacers)"]
for i, t in enumerate(onb):
    text(d, 100, ty2 + 34 + i * 24, t, 15, INK, False, 'lm')

# ---------------------------------------------------------------- clearance check
def gap(a, b):
    if a[0] == 'c' and b[0] == 'c':
        return math.hypot(a[1] - b[1], a[2] - b[2]) - a[3] - b[3]
    if a[0] == 'r' and b[0] == 'r':
        dx = max(a[1] - b[3], b[1] - a[3], 0.0); dy = max(a[2] - b[4], b[2] - a[4], 0.0)
        return math.hypot(dx, dy) if (dx or dy) else -1.0
    c, r = (a, b) if a[0] == 'c' else (b, a)
    dx = max(r[1] - c[1], 0.0, c[1] - r[3]); dy = max(r[2] - c[2], 0.0, c[2] - r[4])
    return math.hypot(dx, dy) - c[3]
fail = False
if '--check' in sys.argv:
    worst = []
    for i in range(len(PADS)):
        for j in range(i + 1, len(PADS)):
            g = gap(PADS[i], PADS[j])
            if g < 0.8:
                worst.append((round(g, 2), PADS[i][-1], PADS[i][1:3], PADS[j][-1], PADS[j][1:3]))
    worst.sort()
    for w in worst[:12]:
        print(w)
    print('pads:', len(PADS), 'pairs under 0.8 mm:', len(worst))
    # minimum distances (X17); the circle of each spacer base counts as a screw head. Low parts may stand under the raised
    # modules U4 / U5 (8.5 mm free); connectors (J, TB) keep M_MODULE from them, and the two modules from each other.
    M_PAD, M_BODY, M_HEAD, M_EDGE_PAD, M_EDGE_BODY, M_MODULE = 0.55, 0.5, 0.75, 1.0, 0.6, 0.6
    MODULES = ('U4', 'U5')
    def tall(n): return n.startswith('J') or n.startswith('TB') or n in MODULES
    # exceptions inside one part: TO-92 legs (0.45 mm at least), and the gaps of the solder jumper JP1, meant to be bridged
    bad = ['pads %s' % (w,) for w in worst if w[0] < M_PAD and not (w[1] == w[3] and w[1][0] == 'Q' and w[0] >= 0.45)
           and not (w[1] == w[3] == 'JP1')]
    info = []
    for p in PADS:
        box = (p[1] - p[3], p[2] - p[3], p[1] + p[3], p[2] + p[3]) if p[0] == 'c' else p[1:5]
        e_ = min(box[0], box[1], BW - box[2], BH - box[3])
        if p[-1] != 'MH' and e_ < M_EDGE_PAD: bad.append('pad-edge %.2f %s' % (e_, p[-1]))
        for (hx, hy, hr, hn) in HEADS:
            g = gap(('c', hx, hy, hr, ''), p)
            if p[-1] not in ('MH', 'U5_hole') and g < M_HEAD: bad.append('pad-spacer %.2f %s %s' % (g, p[-1], hn))
    for i, a in enumerate(BODIES):
        e_ = round(min(a[0], a[1], BW - a[2], BH - a[3]), 2); info.append((e_, 'body-edge', a[4]))
        if e_ < M_EDGE_BODY: bad.append('body-edge %.2f %s' % (e_, a[4]))
        for (hx, hy, hr, hn) in HEADS:
            if a[4] in MODULES: continue               # a module above the spacers (its own, or the board's under its edge)
            g = round(gap(('c', hx, hy, hr, ''), ('r',) + a), 2); info.append((g, 'body-spacer', a[4] + ' / ' + hn))
            if g < M_HEAD: bad.append('body-spacer %.2f %s %s' % (g, a[4], hn))
        for b in BODIES[i + 1:]:
            m = (a[4] in MODULES) + (b[4] in MODULES)
            if m == 1 and not (tall(a[4]) and tall(b[4])):
                continue                               # a low part (or a module's own socket) under a raised module
            g = round(gap(('r',) + a, ('r',) + b), 2); info.append((g, 'module' if m else 'body-body', a[4] + ' / ' + b[4]))
            if g < (M_MODULE if m else M_BODY): bad.append('body-body %.2f %s %s' % (g, a[4], b[4]))
    for kind in ('body-edge', 'body-spacer', 'body-body', 'module'):
        print(kind, sorted(x for x in info if x[1] == kind)[:5])
    print('CLEARANCES:', 'OK' if not bad else 'FAILED')
    for b in bad: print('  ', b)
    fail = bool(bad)

out = base.resize((W, H), Image.LANCZOS).convert('RGB')
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'interconnect_placement.png'))
print('ok')
sys.exit(1 if fail else 0)
