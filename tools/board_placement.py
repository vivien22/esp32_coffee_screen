# -*- coding: utf-8 -*-
"""Top view, to scale, of the carrier board in the box: placement of the parts (not a routed layout).

Branch xiao (2026-12-10): Seeed XIAO ESP32-S3 Plus soldered flat (USB-C to the left wall), Adafruit AW9523 breakout on
8.5 mm sockets at the back, all the cables leave through the RIGHT long wall (Dupont right-angle strips along the right edge,
JST XH vertical headers next to them). Run with --check to print the smallest gap between two copper pads.
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

SS = 2
W, H = 1760, 1400
K = 12.5                      # px per mm
base = Image.new('RGBA', (W * SS, H * SS), (244, 244, 240, 255))
ov = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
d = ImageDraw.Draw(base)
o = ImageDraw.Draw(ov)

def F(sz, b=False):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('arialbd' if b else 'arial'), int(sz * SS))
def px(v): return v * SS

OX, OY = 150, 262
def X(mm): return OX + mm * K
def Y(mm): return OY + mm * K

def rect(dr, x0, y0, x1, y1, **k): dr.rectangle([px(x0), px(y0), px(x1), px(y1)], **k)
def rrect(dr, x0, y0, x1, y1, r, **k): dr.rounded_rectangle([px(x0), px(y0), px(x1), px(y1)], px(r), **k)
def circ(dr, cx, cy, r, **k): dr.ellipse([px(cx - r), px(cy - r), px(cx + r), px(cy + r)], **k)
def line(dr, pts, c, w=2): dr.line([(px(x), px(y)) for x, y in pts], fill=c, width=int(w * SS), joint='curve')
def text(dr, x, y, s, sz=14, c=(30, 30, 36), b=False, a='mm'): dr.text((px(x), px(y)), s, font=F(sz, b), fill=c, anchor=a)

INK = (30, 30, 36); GRY = (110, 110, 116)
MASK = (20, 100, 62); MASK2 = (26, 116, 72)
SILK = (240, 240, 232); PAD = (205, 205, 210); HOLE = (36, 36, 40)

# ---------------------------------------------------------------- copper registry for the pad-clearance check
PADS = []          # ('c', cx, cy, r, name) or ('r', x0, y0, x1, y1, name), board mm
def reg_c(cx, cy, r, name): PADS.append(('c', cx, cy, r, name))
def reg_r(x0, y0, x1, y1, name): PADS.append(('r', min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), name))

text(d, W / 2, 36, "Carrier board in the enclosure: to-scale placement (top view), branch xiao", 30, INK, True)
text(d, W / 2, 74, "XIAO ESP32-S3 Plus + AW9523. Proposed placement: track routing is done afterwards in a CAD tool. Enclosure base, lid removed.", 18, GRY)

# ---------------------------------------------------------------- the box (interior 60 x 85, posts 8 x 8 in the corners)
INT_W, INT_L = 60.0, 85.0
bx0, by0 = X(-1), Y(-8.5)
bx1, by1 = bx0 + INT_W * K, by0 + INT_L * K
rrect(d, bx0 - 3 * K, by0 - 3 * K, bx1 + 3 * K, by1 + 3 * K, 14, fill=(52, 52, 58, 255), outline=(30, 30, 34, 255), width=4)
rect(d, bx0, by0, bx1, by1, fill=(74, 74, 82, 255))
# USB-C opening in the LEFT wall, in front of the XIAO's USB-C (y 17 to 27)
rect(d, bx0 - 3 * K, Y(17.0), bx0, Y(27.0), fill=(20, 20, 24, 255), outline=(230, 230, 235, 255), width=2)
text(d, bx0 - 1.5 * K, Y(22.0), "USB", 9, (230, 230, 235), True)
# cable slot in the RIGHT wall (y 11 to 70): Dupont housings, JST XH cables, display ribbon, PT100 wires
rect(d, bx1, Y(11.0), bx1 + 3 * K, Y(70.0), fill=(20, 20, 24, 255), outline=(230, 230, 235, 255), width=2)
for i, ch in enumerate("CABLES"):
    text(d, bx1 + 1.5 * K, Y(33.0 + i * 3.0), ch, 10, (230, 230, 235), True)
for (xa, xb, ya, yb) in [(-1, 7, -8.5, -0.5), (51, 59, -8.5, -0.5), (-1, 7, 68.5, 76.5), (51, 59, 68.5, 76.5)]:
    circ(d, (X(xa) + X(xb)) / 2, (Y(ya) + Y(yb)) / 2, 4.0 * K, fill=(30, 30, 34, 255), outline=(120, 120, 128, 255), width=3)
    circ(d, (X(xa) + X(xb)) / 2, (Y(ya) + Y(yb)) / 2, 1.6 * K, fill=(70, 70, 78, 255))
cross = [(-1, -0.5), (7, -0.5), (7, -8.5), (51, -8.5), (51, -0.5), (59, -0.5), (59, 68.5), (51, 68.5), (51, 76.5), (7, 76.5), (7, 68.5), (-1, 68.5)]
line(d, [(X(a), Y(b)) for a, b in cross + [cross[0]]], (150, 200, 150), 2)

# ---------------------------------------------------------------- the board 58 x 68 + two 42 x 7 tabs (unchanged outline)
PW, PL = 58.0, 68.0
rrect(d, X(0) + 6, Y(0) + 8, X(PW) + 6, Y(PL) + 8, 12, fill=(0, 0, 0, 90))
rrect(d, X(0), Y(0), X(PW), Y(PL), 2.5, fill=MASK + (255,), outline=(8, 60, 36, 255), width=3)
rect(d, X(8) + 6, Y(PL) + 4, X(50) + 6, Y(75) + 8, fill=(0, 0, 0, 90))
rect(d, X(8), Y(PL) - 5, X(50), Y(75), fill=MASK + (255,))
line(d, [(X(8), Y(PL)), (X(8), Y(75)), (X(50), Y(75)), (X(50), Y(PL))], (8, 60, 36, 255), 3)
rect(d, X(50), Y(-7) + 6, X(50) + 6, Y(0), fill=(0, 0, 0, 90))
rect(d, X(8), Y(-7), X(50), Y(1.0), fill=MASK + (255,))
line(d, [(X(8), Y(1.0)), (X(8), Y(-7)), (X(50), Y(-7)), (X(50), Y(1.0))], (8, 60, 36, 255), 3)

def hole(cx, cy, dia, ring, name='hole'):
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

def smd(x0, y0, x1, y1, name):
    rect(d, X(x0), Y(y0), X(x1), Y(y1), fill=(222, 196, 120, 255), outline=(140, 110, 40, 255), width=1)
    reg_r(x0, y0, x1, y1, name)

def silk(x, y, s, sz=12, a='mm'):
    text(d, X(x), Y(y), s, sz, SILK, True, a)

# mounting holes on the four small standoffs (45 x 50, centred). (6.5, 9): ring 4.6 mm (as on main); the three others 5.6 mm
# (no PCB antenna any more: the hole at (51.5, 9) is an ordinary plated hole). The screw heads (M2.5, 4.5 mm) must clear the
# Dupont housings of the right edge: first housing from y 11.5, last one up to y 56.4.
MH = [(6.5, 9.0, 4.6), (51.5, 9.0, 5.6), (6.5, 59.0, 5.6), (51.5, 59.0, 5.6)]
for (cx, cy, rg) in MH:
    hole(cx, cy, 2.7, rg, 'MH')
    circ(d, X(cx), Y(cy), 4.5 * K / 2 + 2, outline=SILK + (255,), width=2)

# ---------------------------------------------------------------- generic footprints
def axial(cx, cy, pitch=10.16, label=None, lab_dx=None, name='R'):
    x0, x1 = cx - pitch / 2, cx + pitch / 2
    line(d, [(X(x0), Y(cy)), (X(x1), Y(cy))], (190, 190, 196, 255), 2)
    rrect(d, X(cx) - 2.5 * K, Y(cy) - 1.2 * K, X(cx) + 2.5 * K, Y(cy) + 1.2 * K, 6, fill=(214, 190, 140, 255), outline=(120, 90, 40, 255), width=1)
    for xx in (x0, x1):
        tpad(xx, cy, ring=1.8, drill=0.8, name=name)
    if label:
        text(d, X(cx), Y(cy), label, 7, INK, True)

def axial_v(cx, cy, pitch=7.62, label=None, name='R'):
    y0, y1 = cy - pitch / 2, cy + pitch / 2
    line(d, [(X(cx), Y(y0)), (X(cx), Y(y1))], (190, 190, 196, 255), 2)
    rrect(d, X(cx) - 1.2 * K, Y(cy) - 2.3 * K, X(cx) + 1.2 * K, Y(cy) + 2.3 * K, 6, fill=(214, 190, 140, 255), outline=(120, 90, 40, 255), width=1)
    for yy in (y0, y1):
        tpad(cx, yy, ring=1.8, drill=0.8, name=name)
    if label:
        d.text((px(X(cx)), px(Y(cy))), label, font=F(6.5, True), fill=INK, anchor='mm')

def to92(cx, cy, label, name='Q'):
    """Triangular TO-92 footprint, flat face towards +y: outer legs 2.54 mm apart, middle leg bent 2.54 mm back."""
    for (dx, dy) in ((-1.27, 0.0), (0.0, -2.54), (1.27, 0.0)):
        tpad(cx + dx, cy + dy, ring=1.6, drill=0.8, name=name)
    line(d, [(X(cx - 2.4), Y(cy + 0.9)), (X(cx + 2.4), Y(cy + 0.9))], SILK + (255,), 2)
    ang = [(cx + 2.4 * math.cos(math.radians(t)), cy + 0.9 - 2.4 * math.sin(math.radians(t))) for t in range(0, 181, 15)]
    line(d, [(X(a_), Y(b_)) for a_, b_ in ang], SILK + (255,), 2)
    if label:
        text(d, X(cx), Y(cy + 2.1), label, 9, SILK, True)

def cap(x0, y0, x1, y1, label, lx, ly, a='mm', name='C'):
    tpad(x0, y0, ring=1.6, drill=0.8, name=name); tpad(x1, y1, ring=1.6, drill=0.8, name=name)
    text(d, X(lx), Y(ly), label, 7, SILK, True, a)

def xh3(cx, cy, label, ly, name):
    """JST XH 3-pin vertical (B3B-XH-A), pins along x, real pitch 2.5 mm, footprint 9.9 (x) x 5.8 (y); pin 1 on the left."""
    for i in range(3):
        tpad(cx + (i - 1) * 2.5, cy, square=(i == 0), ring=1.8, drill=1.0, name=name)
    rect(d, X(cx) - 4.95 * K, Y(cy) - 2.9 * K, X(cx) + 4.95 * K, Y(cy) + 2.9 * K, outline=SILK + (255,), width=2)
    text(d, X(cx), Y(ly), label, 7, SILK, True)

# ================================================================= XIAO ESP32-S3 Plus, soldered flat, USB-C to the left wall
XX0, XX1, XY0, XY1 = 1.2, 22.34, 13.0, 30.78         # module outline 21.14 x 17.78 (Seeed KiCad files of the Plus)
rrect(d, X(XX0), Y(XY0), X(XX1), Y(XY1), 4, outline=SILK + (255,), width=2)
# Castellations from Seeed's footprint MOUDLE23P-XIAO-HALF-HOLE (docs/XIAO_ESP32S3_Plus_kicad): half-holes on the two LONG edges
# only, 1.27 mm apart: the 14 standard pins (2.54 mm) with the 9 extra pins of the Plus in between. Pin centre 0.09 mm off the
# outline centre, away from the USB-C. Carrier pads assumed 0.8 x 2.0 mm centred on the edge (0.47 mm gaps).
PCX, PCY = XX0 + 10.57 + 0.09, (XY0 + XY1) / 2
def cast(lx, top, lab):
    xc = PCX - lx                                        # the module is turned so that its USB-C end (local +x) faces the left wall
    ye = XY0 if top else XY1
    smd(xc - 0.4, ye - 1.0, xc + 0.4, ye + 1.0, 'XIAO')
    d.text((px(X(xc)), px(Y(ye + (1.9 if top else -1.9)))), lab, font=F(5, True), fill=SILK, anchor='mm')
for i, lab in enumerate(["D0", "D1", "D2", "D3", "D4", "D5", "D6"]):          # bottom edge (front), from the USB end
    cast(7.62 - i * 2.54, False, lab)
for i, lab in enumerate(["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]):       # top edge (back), from the USB end
    cast(7.62 - i * 2.54, True, lab)
for lx, lab in [(6.35, "38"), (3.81, "39"), (1.27, "40"), (-1.27, "41"), (-3.81, "42"), (-6.35, "10")]:
    cast(lx, False, lab)                                 # D11 to D16 between D0 ... D6 (GPIO numbers)
for lx, lab in [(-6.35, "11"), (-3.81, "12"), (-1.27, "13")]:
    cast(lx, True, lab)                                  # D19, D18, D17 between D7 ... D10
YC = PCY
# USB-C receptacle (overhangs about 1.4 mm towards the wall)
rect(o, px(X(XX0 - 1.4)) / SS, px(Y(YC - 4.5)) / SS, px(X(XX0 + 5.9)) / SS, px(Y(YC + 4.5)) / SS, fill=(190, 194, 200, 220), outline=(120, 124, 130, 255), width=2)
silk(12.0, 20.4, "U1  XIAO ESP32-S3 Plus", 10)
silk(12.0, 22.5, "soldered flat (half-holes, 1.27 mm)", 8)
silk(12.0, 24.5, "U.FL: external antenna", 8)

# D2 1N5819 (rail -> XIAO 5V pin), standing along the left edge behind the XIAO 5V castellation, clear of the hole at (6.5, 9)
axial_v(1.8, 5.3, pitch=7.62, label="D2", name='D2')
line(d, [(X(0.7), Y(8.2)), (X(2.9), Y(8.2))], SILK + (255,), 2)          # cathode band towards the XIAO

# C10 10 uF + C11 100 nF: decoupling of the XIAO 3V3 (castellation at x 9.3 on the top edge), under the AW9523 edge
cap(9.6, 10.6, 12.14, 10.6, "C10", 10.9, 9.3, name='C10')
cap(16.2, 10.6, 18.74, 10.6, "C11", 17.5, 9.3, name='C11')
# C5 / C6 100 nF: filters of GPIO 1 / GPIO 2 (D0 / D1, bottom edge, next to the USB end)
cap(4.24, 33.6, 4.24, 36.14, "C5", 4.24, 37.6, name='C5')
cap(6.78, 33.6, 6.78, 36.14, "C6", 6.78, 37.6, name='C6')
# pressure divider R19 / R20 and rail divider R23 / R24 (flat, pitch 10.16) in the free left area, below C5 / C6
for i, name in enumerate(["R19", "R20", "R23", "R24"]):
    axial(6.1, 39.0 + i * 2.7, pitch=10.16, label=name, name=name)
# C1 470 uF (6.3 mm, about 11 mm tall: nothing above it) and C2 100 nF, near the left edge
circ(d, X(6.0), Y(52.0), 3.15 * K, fill=None, outline=SILK + (255,), width=2)
tpad(4.75, 52.0, ring=1.8, drill=0.8, name='C1'); tpad(7.25, 52.0, ring=1.8, drill=0.8, name='C1')
text(d, X(9.6), Y(52.0), "C1", 7, SILK, True, 'lm')
cap(1.5, 55.2, 1.5, 57.74, "C2", 3.0, 56.5, a='lm', name='C2')
# test points: TP1 +5 V, TP2 3V3P, TP3 GND
for i, (tx, ty, lab) in enumerate([(1.6, 62.6, "5V"), (1.6, 65.4, "3V3P"), (4.4, 65.4, "GND")]):
    tpad(tx, ty, ring=1.6, drill=1.0, name='TP%d' % (i + 1))
    text(d, X(tx + 1.2), Y(ty - 1.3), lab, 6, SILK, True, 'lm')
# U3 MCP1700 (3V3P) with C7 / C8, on the front tab at the left, out from under the MAX31865 (TO-92 is 5 mm tall)
to92(12.3, 73.0, "", name='U3')
text(d, X(12.3), Y(68.9), "U3 3V3P", 7, SILK, True)
cap(9.2, 69.4, 9.2, 71.94, "C7", 9.2, 73.6, name='C7')
cap(15.6, 69.4, 15.6, 71.94, "C8", 15.6, 73.6, name='C8')

# ================================================================= AW9523 breakout (Adafruit 38.1 x 17.78) on two 1 x 11 sockets, 8.5 mm
AX0, AY0 = 8.6, -6.6                                   # back-left corner of the breakout on the carrier
def aw(ex, ey): return (AX0 + ex, AY0 + 17.78 - ey)    # Eagle (top view, y up) -> carrier
# JP1 (front row): 1 VIN, 2 GND, 3 SCL, 4 SDA, 5 INT, 6 RST, 7 P1_0, 8 P1_1, 9 P1_2, 10 P1_3, 11 P0_0
JP1 = ["VIN", "GND", "SCL", "SDA", "INT", "RST", "P1_0", "P1_1", "P1_2", "P1_3", "P0_0"]
# JP7 (back row, rotated 180 degrees): 1 P0_1 at the right ... 11 P1_7 at the left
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

# under the AW9523 (8.5 mm clearance, between its socket rows, y -2.8 to 7.4): R1..R8 standing in line, Q4 and Q1..Q3
for i, name in enumerate(["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"]):
    axial_v(11.4 + i * 2.4, 2.3, pitch=7.62, label=name, name=name)
for name, qx in zip(["Q4", "Q1", "Q2", "Q3"], [31.2, 36.2, 41.2, 46.2]):
    to92(qx, 3.6, name, name=name)

# ================================================================= right edge: the cables leave through the right wall
# Right-angle Dupont strips: lower row pads at x 49.0, upper row at x 46.46 (pins bent towards the edge, housings end at the
# board edge, about 1 mm from the wall). Three 2-row groups (13 positions) between the two right screws, 2.5 mm apart
# (J7 and J11 stacked since 2026-12-10, to leave room around the screw heads).
XL, XU = 49.0, 46.46
GAP = 2.5
y = 13.0
groups = []
def strip(n, rows, title, labels_lo, labels_up=None, key_up=None, ytitle_dx=0.0):
    global y
    ys = [y + i * 2.54 for i in range(n)]
    for r_ in rows:
        xr = XL if r_ == 'lo' else XU
        nn = n if r_ == 'lo' or labels_up is None else len(labels_up)
        for i in range(nn):
            sq = (i == 0)
            tpad(xr, ys[i], square=sq, ring=1.7, drill=1.0, name=title)
        if r_ == 'up' and key_up is not None:
            circ(d, X(XU), Y(ys[key_up]), 1.15 * K, fill=None, outline=(250, 200, 60, 255), width=2)
    x0_ = (XU if 'up' in rows else XL) - 1.4
    rect(d, X(x0_), Y(ys[0] - 1.4), X(XL + 1.4), Y(ys[-1] + 1.4), outline=SILK + (255,), width=2)
    for i, lab in enumerate(labels_lo):
        if labels_up and i < len(labels_up):
            lab = labels_up[i] + " | " + lab
        d.text((px(X(XL + 1.9)), px(Y(ys[i]))), lab, font=F(6, True), fill=SILK, anchor='lm')
    groups.append((title, ys[0], ys[-1]))
    # the housing (plugged) on the edge side, translucent
    rect(o, px(X(XL + 1.0)) / SS, px(Y(ys[0] - 1.27)) / SS, px(X(58.0)) / SS, px(Y(ys[-1] + 1.27)) / SS, fill=(30, 30, 34, 120), outline=(200, 200, 210, 200), width=1)
    y = ys[-1] + 2.54 + GAP
    return ys

ys_j2 = strip(4, ['up', 'lo'], "J2", ["B+", "B−", "V+", "V−"], ["ON", "GND", "P+", "P−"])
ys_j8 = strip(5, ['up', 'lo'], "J8", ["VCC", "GND", "SDA", "SCL", "key"], ["3V3", "LVL", "key", "GND"], key_up=2)
# J8: header pin 5 pulled out (key, hole 5 of the housing blocked); J10 level: pin 3 pulled out (hole 3 blocked)
circ(d, X(XL), Y(ys_j8[4]), 1.15 * K, fill=None, outline=(250, 200, 60, 255), width=2)
ys_j7 = strip(4, ['up', 'lo'], "J7", ["GA", "GB", "3V3", "GND"], ["GND", "STA", "SEL", "STM"])
for (title, y0_, y1_) in groups:
    t_ = {"J8": "J10 | J8", "J2": "A | B", "J7": "J7 | J11"}.get(title, "")
    d.text((px(X(56.6)), px(Y((y0_ + y1_) / 2))), title if title != "J8" else "J8", font=F(9, True), fill=SILK, anchor='mm')
    if t_:
        d.text((px(X(56.6)), px(Y((y0_ + y1_) / 2 + 2.2))), t_, font=F(6, True), fill=SILK, anchor='mm')

# JST XH vertical headers, two columns x 29.4 / 40.0, between the AW9523 and the corridor (plugs go up, cables to the right wall)
xh3(29.45, 14.9, "PWR 5V (1 +5V, 2 GND, 3 empty)", 16.75, 'PWR')
xh3(39.95, 14.9, "J9 pressure", 16.75, 'J9')
xh3(29.45, 21.2, "J3 flow In", 23.05, 'J3')
xh3(39.95, 21.2, "J4 flow Out", 23.05, 'J4')

# corridor right of the XIAO (y 25 to 31.5): R25 / R26 33 ohm (display SPI, next to the D17 to D19 castellations), C9, R9 / R10
for i, name in enumerate(["R25", "R26"]):
    axial(28.5, 27.6 + i * 2.7, pitch=7.62, label=name, name=name)
cap(34.5, 27.4, 34.5, 29.94, "C9", 34.5, 31.4, name='C9')
for i, name in enumerate(["R9", "R10"]):
    axial(40.5, 27.6 + i * 2.7, pitch=7.62, label=name, name=name)

# ================================================================= FPC adapter (18.5 x 25.5, measured) on its 2 x 4 socket J5, 8.5 mm,
# connector towards the right wall: the ribbon runs straight to the right, about 15.5 mm high, over the Dupont housings
FX0, FY0 = 12.0, 32.0                                  # rear (header) edge at x 12, the board spans y 32 to 50.5
for c_, dx in enumerate((3.3, 5.8)):
    for r_ in range(4):
        yy = FY0 + 9.25 + (r_ - 1.5) * 2.54
        tpad(FX0 + dx, yy, square=(c_ == 1 and r_ == 0), ring=1.7, drill=1.0, name='J5')
rect(d, X(FX0 + 3.3 - 1.5), Y(FY0 + 9.25 - 5.3), X(FX0 + 5.8 + 1.5), Y(FY0 + 9.25 + 5.3), outline=SILK + (255,), width=2)
text(d, X(FX0 + 4.55), Y(FY0 + 3.0), "J5", 9, SILK, True)
hole(FX0 + 16.3, FY0 + 18.5 - 2.7, 2.7, 2.7, 'J5_standoff')       # one nylon standoff (adapter hole 16.3 mm from its header edge)
circ(d, X(FX0 + 16.3), Y(FY0 + 15.8), 3.0 * K, outline=SILK + (255,), width=2)
# flow input conditioning under the adapter: R11..R16 (pitch 7.62) and C3, C4
for i, name in enumerate(["R11", "R12", "R13", "R14", "R15", "R16"]):
    cx_ = 23.9 if i < 3 else 33.9
    axial(cx_, 34.6 + (i % 3) * 2.7, pitch=7.62, label=name, name=name)
for i, name in enumerate(["R34", "R35"]):          # 100 ohm in series on SDA / SCL towards J8 (dimmer cable along the 230 V)
    axial(36.0, 46.8 + i * 2.7, pitch=7.62, label=name, name=name)
cap(21.0, 43.6, 23.54, 43.6, "C3", 22.3, 45.2, name='C3')
cap(26.0, 43.6, 28.54, 43.6, "C4", 27.3, 45.2, name='C4')

# ================================================================= MAX31865 (25.4 x 27.9) on its low 1 x 8 socket (3 mm), header on the
# left, PT100 terminal block on the right (wires to the right wall)
MX0, MX1, MY0, MY1 = 17.1, 45.0, 50.6, 76.0
for i in range(8):
    tpad(MX0 + 2.8, (MY0 + MY1) / 2 - 8.89 + i * 2.54, square=(i == 0), ring=1.7, drill=1.0, name='J6')
rect(d, X(MX0 + 2.8 - 1.3), Y((MY0 + MY1) / 2 - 8.89 - 1.3), X(MX0 + 2.8 + 1.3), Y((MY0 + MY1) / 2 + 8.89 + 1.3), outline=SILK + (255,), width=2)
text(d, X(MX0 + 2.8), Y(MY1 - 2.0), "J6", 9, SILK, True)
hole(MX1 - 2.54, (MY0 + MY1) / 2 - 11.43, 2.7, 2.7, 'J6_standoff')
circ(d, X(MX1 - 2.54), Y((MY0 + MY1) / 2 - 11.43), 3.0 * K, outline=SILK + (255,), width=2)
# flat resistors under the module (3 mm clearance): pull-ups to 3V3P of the four AW9523 inputs, ON/OFF series, INT and I2C
# pull-ups, level series. Keep them clear of the PT100 terminal-block leads (right end of the module).
under = [("R27", 28.6, 54.4), ("R17", 28.6, 57.1), ("R28", 28.6, 59.8), ("R31", 28.6, 62.5), ("R32", 28.6, 65.2),
         ("R33", 28.6, 67.9), ("R21", 28.6, 70.6), ("R22", 28.6, 73.3), ("R18", 41.0, 57.6), ("R36", 41.0, 60.3), ("R37", 41.0, 63.0), ("R38", 41.0, 65.7)]
for name, cx_, cy_ in under:
    axial(cx_, cy_, pitch=10.16, label=name, name=name)

# ================================================================= the raised boards, translucent
def board(x0, y0, x1, y1, fill, outl, lab, lx, ly, col):
    rrect(o, px(X(x0)) / SS, px(Y(y0)) / SS, px(X(x1)) / SS, px(Y(y1)) / SS, 6, fill=fill, outline=outl, width=3)
    text(o, X(lx), Y(ly), lab, 10, col, True)
board(AX0, AY0, AX0 + 38.1, AY0 + 17.78, (240, 240, 248, 110), (240, 240, 248, 255), "U4  AW9523 breakout 38.1 x 17.8, 0x58 (at 8.5 mm)", 29.0, -7.6, (235, 235, 240))
board(FX0, FY0, FX0 + 25.5, FY0 + 18.5, (22, 150, 80, 120), (150, 240, 190, 255), "FPC board 25.5 x 18.5 (at 8.5 mm)", 24.8, 47.6, (230, 255, 240))
rect(o, px(X(FX0 + 20.0)) / SS, px(Y(FY0 + 3.75)) / SS, px(X(FX0 + 25.0)) / SS, px(Y(FY0 + 14.75)) / SS, fill=(236, 236, 228, 210), outline=(120, 120, 110, 255), width=2)
# ribbon straight to the right wall
rect(o, px(X(FX0 + 25.0)) / SS, px(Y(FY0 + 6.75)) / SS, px(X(59.0)) / SS, px(Y(FY0 + 11.75)) / SS, fill=(232, 160, 48, 150), outline=(232, 160, 48, 255), width=2)
text(o, X(53.0), Y(FY0 + 9.25), "ribbon", 8, (90, 50, 10), True)
board(MX0, MY0, MX1, MY1, (20, 80, 170, 140), (150, 190, 250, 255), "MAX31865 27.9 x 25.4 (at 3 mm)", 31.0, 52.3 - 0.3, (235, 240, 255))
rect(o, px(X(MX1 - 7.0)) / SS, px(Y(MY0 + 4.0)) / SS, px(X(MX1 - 0.4)) / SS, px(Y(MY1 - 4.0)) / SS, fill=(46, 104, 180, 210), outline=(180, 210, 250, 255), width=2)
d2 = ImageDraw.Draw(ov)
for i, ch in enumerate("PT100"):
    d2.text((px(X(MX1 - 3.7)), px(Y(MY0 + 8.0 + i * 2.2))), ch, font=F(8, True), fill=(235, 240, 255), anchor='mm')
base = Image.alpha_composite(base, ov)
d = ImageDraw.Draw(base)

# ---------------------------------------------------------------- dimensions
def dim_h(x0, x1, yy, label):
    line(d, [(X(x0), Y(yy)), (X(x1), Y(yy))], (60, 60, 66), 2)
    for xx in (x0, x1):
        line(d, [(X(xx), Y(yy) - 8), (X(xx), Y(yy) + 8)], (60, 60, 66), 2)
    text(d, X((x0 + x1) / 2), Y(yy) - 12, label, 13, (50, 50, 56), True)
def dim_v(xx, y0, y1, label):
    line(d, [(X(xx), Y(y0)), (X(xx), Y(y1))], (60, 60, 66), 2)
    for yy in (y0, y1):
        line(d, [(X(xx) - 8, Y(yy)), (X(xx) + 8, Y(yy))], (60, 60, 66), 2)
    d.text((px(X(xx) - 14), px(Y((y0 + y1) / 2))), label, font=F(13, True), fill=(50, 50, 56), anchor='rm')
dim_h(0, 58, 82.6, "58 mm (tabs 42 x 7 at the front and back)")
dim_v(-7.2, 0, 68, "68 mm")

# ---------------------------------------------------------------- legend
lx = 1010
text(d, lx, 140, "Legend", 22, INK, True, 'lm')
leg = [
    ((205, 205, 210), "through-hole pad"),
    ((222, 196, 120), "SMD pad (XIAO half-holes, from Seeed's footprint)"),
    ((240, 240, 232), "silkscreen"),
    ((240, 240, 248), "AW9523 breakout, raised 8.5 mm"),
    ((20, 80, 170), "MAX31865 module, raised 3 mm"),
    ((22, 150, 80), "FPC board, raised 8.5 mm"),
    ((250, 200, 60), "header pin pulled out (key)"),
]
for i, (c, t) in enumerate(leg):
    yy = 180 + i * 32
    rect(d, lx, yy - 10, lx + 26, yy + 10, fill=c, outline=(40, 40, 44), width=1)
    text(d, lx + 40, yy, t, 16, INK, False, 'lm')

text(d, lx, 430, "Components", 22, INK, True, 'lm')
comp = [
    "U1  XIAO ESP32-S3 Plus, soldered flat; D2 1N5819: +5 V rail to its 5V pin",
    "U4  AW9523 breakout on 2 x 1x11 sockets (8.5 mm); Q1 to Q4 and R1 to R8 under it",
    "U2  MAX31865 on a low 1 x 8 socket (J6)  ·  J5  2 x 4 socket: FPC adapter board",
    "J2  2 x 4 right-angle: A ON/OFF contact, GND, pump  ·  B boiler, valve",
    "J8  1 x 5 right-angle, pin 5 out: dimmer (VCC, GND, SDA, SCL)",
    "J10  upper row over J8, pin 3 out: water level (3V3, LVL, —, GND)",
    "J7 (upper)  start, select, steam, GND  ·  J11 (lower)  encoder GA, GB, 3V3, GND",
    "PWR, J3, J4, J9  JST XH 3-pin: 5 V supply (pin 3 empty), flows, pressure",
    "R11 to R16, C3, C4: flow inputs  ·  R19, R20, R23, R24, C5, C6: ADC dividers",
    "R17, R27, R28, R31: input pull-ups  ·  R36 to R38, R32: 1 kΩ series  ·  C9  ·  R33: INT",
    "R21, R22: I2C pull-ups  ·  R34, R35: 100 Ω to J8  ·  R18: level  ·  R9, R10: encoder",
    "R25, R26: display SPI 33 Ω  ·  U3 MCP1700 (3V3P), C7, C8  ·  C1, C2  ·  C10, C11: XIAO 3V3",
]
for i, t in enumerate(comp):
    text(d, lx, 460 + i * 24, t, 15, INK, False, 'lm')

text(d, lx, 770, "Heights (enclosure floor = 0)", 22, INK, True, 'lm')
hs = [
    "posts 3 + board 1.6 = 4.6 mm",
    "XIAO soldered flat: about 8 mm at the USB-C",
    "AW9523 and FPC board on 8.5 mm sockets: about 16 to 18 mm",
    "MAX31865 on 3 mm sockets: 22.6 mm",
    "Dupont housings about 7 mm (2 rows) at the right edge",
    "usable depth: 25 mm",
]
for i, t in enumerate(hs):
    text(d, lx, 806 + i * 27, t, 15, INK, False, 'lm')

text(d, lx, 990, "Points to check:", 18, (190, 40, 40), True, 'lm')
chk = [
    "XIAO Plus: positions from Seeed's KiCad files; carrier pad size assumed;",
    "openings: USB-C in the left wall (y 17 to 27), cable slot in the right wall (y 11 to 70);",
    "screw heads at (51.5, 9) and (51.5, 59): about 0.5 mm from the first housing;",
    "J7 / J11 stacked: J7 GND on pin 1, so a swapped housing shorts nothing;",
    "keys: J8 pin 5 out (housing hole 5 blocked), J10 pin 3 out (hole 3 blocked);",
    "PWR plug: pin 3 empty, its cavity blocked (it then fits no sensor header);",
    "mark every housing and the header (paint dot on pin 1, the back end);",
    "check the JST XH wire order of every cable (point X10);",
    "PT100 terminal-block leads over R18, R36 to R38: trim flush or Kapton tape.",
]
for i, t in enumerate(chk):
    text(d, lx, 1022 + i * 26, t, 15, INK, False, 'lm')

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
            if g < 0.5:
                worst.append((round(g, 2), PADS[i][-1], PADS[i][1:3], PADS[j][-1], PADS[j][1:3]))
    worst.sort()
    for w in worst[:40]:
        print(w)
    print('pads:', len(PADS), 'pairs under 0.5 mm:', len(worst))
    print('groups:', [(t, round(a, 2), round(b, 2)) for t, a, b in groups])

out = base.resize((W, H), Image.LANCZOS).convert('RGB')
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'board_placement.png'))
print('ok')
