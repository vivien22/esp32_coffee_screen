# -*- coding: utf-8 -*-
"""Top view, to scale, of the carrier board in the box: placement of the parts (not a routed layout).

Branch xiao (2026-12-10): Seeed XIAO ESP32-S3 Plus soldered flat (USB-C to the left wall); all the cables leave through the
RIGHT long wall. Since the interconnect board (2026-12-10, option B): the AW9523, the SSR transistors and the button parts sit on
the interconnect board, reached by a 20-wire ribbon on J12 (straight 2 x 10 box header); the 5 V supply comes through it too.
Run with --check to print the smallest gap between two copper pads.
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
text(d, W / 2, 74, "XIAO ESP32-S3 Plus; AW9523 and SSR stages on the interconnect board (ribbon on J12). Proposed placement: routing comes later in a CAD tool.", 18, GRY)

# ---------------------------------------------------------------- the box (interior 60 x 85, posts 8 x 8 in the corners)
INT_W, INT_L = 60.0, 85.0
bx0, by0 = X(-1), Y(-8.5)
bx1, by1 = bx0 + INT_W * K, by0 + INT_L * K
rrect(d, bx0 - 3 * K, by0 - 3 * K, bx1 + 3 * K, by1 + 3 * K, 14, fill=(52, 52, 58, 255), outline=(30, 30, 34, 255), width=4)
rect(d, bx0, by0, bx1, by1, fill=(74, 74, 82, 255))
# USB-C opening in the LEFT wall, in front of the XIAO's USB-C (y 17 to 27)
rect(d, bx0 - 3 * K, Y(17.0), bx0, Y(27.0), fill=(20, 20, 24, 255), outline=(230, 230, 235, 255), width=2)
text(d, bx0 - 1.5 * K, Y(22.0), "USB", 9, (230, 230, 235), True)
# cable slot in the RIGHT wall (y 0 to 70): JST XH cables of J3 / J11 at the back, 20-wire ribbon (J12), display ribbon, J4 / J9, PT100
rect(d, bx1, Y(0.0), bx1 + 3 * K, Y(70.0), fill=(20, 20, 24, 255), outline=(230, 230, 235, 255), width=2)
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
# J12 shroud (x 39.55 to 48.45) and the J4 / J9 headers (y up to 54.9).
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

def xh3_v(cx, cy, label, name):
    """JST XH 3-pin vertical turned 90 degrees: pins along y (pin 1 at the back, smallest y), footprint 5.8 (x) x 9.9 (y)."""
    for i in range(3):
        tpad(cx, cy + (i - 1) * 2.5, square=(i == 0), ring=1.8, drill=1.0, name=name)
    rect(d, X(cx) - 2.9 * K, Y(cy) - 4.95 * K, X(cx) + 2.9 * K, Y(cy) + 4.95 * K, outline=SILK + (255,), width=2)
    d.text((px(X(cx)), px(Y(cy + 6.0))), label, font=F(6, True), fill=SILK, anchor='mm')

def xh4(cx, cy, label, ly, name):
    """JST XH 4-pin vertical (B4B-XH-A), pins along x, real pitch 2.5 mm, footprint 12.4 (x) x 5.8 (y); pin 1 on the left."""
    for i in range(4):
        tpad(cx + (i - 1.5) * 2.5, cy, square=(i == 0), ring=1.8, drill=1.0, name=name)
    rect(d, X(cx) - 6.2 * K, Y(cy) - 2.9 * K, X(cx) + 6.2 * K, Y(cy) + 2.9 * K, outline=SILK + (255,), width=2)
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

# ================================================================= back area (the AW9523 breakout left for the interconnect board)
# Back tab: J11 (JST XH, plug up; its cable runs along the back to the right wall, over the screw at (51.5, 9), and leaves through
# the slot from y 0), then R4, R8 and Q4, the optional backlight stage (not fitted by default). The flow sensors J3 / J4 moved to the
# interconnect board (2026-12-10): their pulses arrive on J12 pins 18 / 20.
xh4(27.5, -3.5, "J11 encoder (GA, GB, 3V3P, GND)", 0.9, 'J11')
for i, name in enumerate(["R4", "R8"]):
    axial_v(37.0 + i * 2.4, -2.5, pitch=7.62, label=name, name=name)
to92(44.5, -1.5, "Q4", name='Q4')
text(d, X(44.5), Y(-6.4), "Q4 optional", 7, SILK, True)
# Between the tab and the XIAO: R1 to R3, 1 kOhm in series on the SSR commands (GPIO 6 / 7 / 8, to J12; the transistors and their
# base pull-downs R5 to R7 are on the interconnect board), then R9 / R10, the encoder series resistors, right under J11.
for i, name in enumerate(["R1", "R2", "R3"]):
    axial_v(22.0 + i * 2.4, 6.5, pitch=7.62, label=name, name=name)
for i, name in enumerate(["R9", "R10"]):
    axial_v(30.2 + i * 2.4, 6.5, pitch=7.62, label=name, name=name)

# ================================================================= J12: straight 2 x 10 box header (keyed shroud), 20-wire ribbon to the
# interconnect board. Long axis along y, so the ribbon leaves the IDC plug flat towards the right wall (no fold). Pin 1 at the back.
J12X, J12Y = 44.0, 21.1                                # centre; pins 2.54 apart, rows at x 42.73 (odd pins) and 45.27 (even)
J12_SIG = ["+5V", "+5V", "+5V", "GND", "GND", "PUMP", "BOIL", "VALV", "GND", "SDA",
           "GND", "SCL", "GND", "INT", "RES", "LVL", "3V3P", "FIN", "GND", "FOUT"]
SH = (J12X - 4.45, J12Y - 16.5, J12X + 4.45, J12Y + 16.5)            # shroud 8.9 x 33.0
rect(d, X(SH[0]) - 0.6 * K, Y(J12Y - 2.25), X(SH[0]) + 0.6 * K, Y(J12Y + 2.25), fill=MASK + (255,), outline=SILK + (255,), width=2)   # key notch
for k in range(10):
    yy = J12Y - 11.43 + k * 2.54
    tpad(J12X - 1.27, yy, square=(k == 0), ring=1.7, drill=1.0, name='J12')
    tpad(J12X + 1.27, yy, ring=1.7, drill=1.0, name='J12')
    d.text((px(X(J12X - 3.0)), px(Y(yy))), "%d %s" % (2 * k + 1, J12_SIG[2 * k]), font=F(5.5, True), fill=SILK, anchor='rm')
    d.text((px(X(J12X + 3.0)), px(Y(yy))), "%s %d" % (J12_SIG[2 * k + 1], 2 * k + 2), font=F(5.5, True), fill=SILK, anchor='lm')
rect(d, X(SH[0]), Y(SH[1]), X(SH[2]), Y(SH[3]), outline=SILK + (255,), width=2)
text(d, X(J12X), Y(SH[1] - 0.9), "J12  ribbon", 8, SILK, True)
# the IDC plug (outline) and the ribbon, translucent (plug top about 12 mm over the board, ribbon flat to the right wall; drawn
# from x 51.2 only, so that the pin labels stay readable)
rect(o, px(X(SH[0] + 0.8)) / SS, px(Y(SH[1] + 1.3)) / SS, px(X(SH[2] - 0.8)) / SS, px(Y(SH[3] - 1.3)) / SS, outline=(170, 170, 178, 230), width=2)
rect(o, px(X(51.2)) / SS, px(Y(J12Y - 12.7)) / SS, px(X(59.0)) / SS, px(Y(J12Y + 12.7)) / SS, fill=(170, 170, 178, 130), outline=(220, 220, 228, 220), width=2)
for k in range(1, 20):
    yy = J12Y - 12.7 + k * 1.27
    o.line([(px(X(51.2)), px(Y(yy))), (px(X(59.0)), px(Y(yy)))], fill=(120, 120, 128, 140), width=SS)
o.line([(px(X(51.2)), px(Y(J12Y - 12.7 + 0.635))), (px(X(59.0)), px(Y(J12Y - 12.7 + 0.635)))], fill=(200, 40, 40, 220), width=2 * SS)   # red wire = pin 1
text(o, X(53.8), Y(J12Y + 14.0), "20-wire ribbon", 8, (230, 230, 235), True)

# ================================================================= JST XH vertical headers (plugs go up, cables to the right wall)
# J9 turned 90 degrees at the right edge, between the display ribbon (y 43.75) and the screw at (51.5, 59)
xh3_v(54.9, 49.95, "J9 bar", 'J9')

# right of the XIAO: R25 / R26 33 ohm (display SPI), flat; below them the flow input conditioning R11 to R16 (standing) with C3 / C4,
# between J12 (pulses on pins 18 / 20) and the D6 / D7 castellations (GPIO 43 / 44), out from under the FPC board
for i, name in enumerate(["R25", "R26"]):
    axial(30.0, 15.6 + i * 3.0, pitch=7.62, label=name, name=name)
for i, name in enumerate(["R11", "R12", "R13", "R14", "R15", "R16"]):
    axial_v(23.6 + i * 2.4, 26.0, pitch=7.62, label=name, name=name)
cap(37.8, 21.4, 37.8, 23.94, "C3", 37.8, 20.0, name='C3')
cap(37.8, 28.0, 37.8, 30.54, "C4", 37.8, 32.0, name='C4')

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
for i, name in enumerate(["R34", "R35"]):          # 100 ohm in series on SDA / SCL between the XIAO and J12 (the bus goes out on the ribbon)
    axial(36.0, 46.8 + i * 2.7, pitch=7.62, label=name, name=name)

# ================================================================= MAX31865 (25.4 x 27.9) on its low 1 x 8 socket (3 mm), header on the
# left, PT100 terminal block on the right (wires to the right wall)
MX0, MX1, MY0, MY1 = 17.1, 45.0, 50.6, 76.0
for i in range(8):
    tpad(MX0 + 2.8, (MY0 + MY1) / 2 - 8.89 + i * 2.54, square=(i == 0), ring=1.7, drill=1.0, name='J6')
rect(d, X(MX0 + 2.8 - 1.3), Y((MY0 + MY1) / 2 - 8.89 - 1.3), X(MX0 + 2.8 + 1.3), Y((MY0 + MY1) / 2 + 8.89 + 1.3), outline=SILK + (255,), width=2)
text(d, X(MX0 + 2.8), Y(MY1 - 2.0), "J6", 9, SILK, True)
hole(MX1 - 2.54, (MY0 + MY1) / 2 - 11.43, 2.7, 2.7, 'J6_standoff')
circ(d, X(MX1 - 2.54), Y((MY0 + MY1) / 2 - 11.43), 3.0 * K, outline=SILK + (255,), width=2)
# flat resistors under the module (3 mm clearance): INT pull-up, I2C pull-ups, level series (the input pull-ups and series
# resistors of the buttons moved to the interconnect board with the AW9523). Keep them clear of the PT100 terminal-block leads.
under = [("R33", 28.6, 59.8), ("R21", 28.6, 62.5), ("R22", 28.6, 65.2), ("R18", 41.0, 57.6)]
for name, cx_, cy_ in under:
    axial(cx_, cy_, pitch=10.16, label=name, name=name)

# ================================================================= the raised boards, translucent
def board(x0, y0, x1, y1, fill, outl, lab, lx, ly, col):
    rrect(o, px(X(x0)) / SS, px(Y(y0)) / SS, px(X(x1)) / SS, px(Y(y1)) / SS, 6, fill=fill, outline=outl, width=3)
    text(o, X(lx), Y(ly), lab, 10, col, True)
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
    ((20, 80, 170), "MAX31865 module, raised 3 mm"),
    ((22, 150, 80), "FPC board, raised 8.5 mm"),
    ((170, 170, 178), "IDC plug and 20-wire ribbon (red wire = pin 1)"),
]
for i, (c, t) in enumerate(leg):
    yy = 180 + i * 32
    rect(d, lx, yy - 10, lx + 26, yy + 10, fill=c, outline=(40, 40, 44), width=1)
    text(d, lx + 40, yy, t, 16, INK, False, 'lm')

text(d, lx, 430, "Components", 22, INK, True, 'lm')
comp = [
    "U1  XIAO ESP32-S3 Plus, soldered flat; D2 1N5819: +5 V rail to its 5V pin",
    "U2  MAX31865 on a low 1 x 8 socket (J6)  ·  J5  2 x 4 socket: FPC adapter board",
    "J12  2 x 10 box header (keyed): ribbon to the interconnect board, +5 V in",
    "      (AW9523, Q1 to Q3, R5 to R7, buttons, dimmer, level: on that board)",
    "J11  JST XH 4-pin: encoder (back tab)  ·  J9  JST XH 3-pin: pressure  ·  flows J3 / J4: interconnect board",
    "R1 to R3: 1 kΩ to the SSR commands  ·  R4, R8, Q4: backlight stage (optional)",
    "R11 to R16, C3, C4: flow inputs (J12 18 / 20)  ·  R19, R20, R23, R24, C5, C6: ADC dividers",
    "R21, R22: I2C pull-ups  ·  R34, R35: 100 Ω to J12  ·  R33: INT  ·  R18: level",
    "R9, R10: encoder series (under J11)",
    "R25, R26: display SPI 33 Ω  ·  U3 MCP1700 (3V3P), C7, C8  ·  C1, C2  ·  C10, C11: XIAO 3V3",
]
for i, t in enumerate(comp):
    text(d, lx, 460 + i * 24, t, 15, INK, False, 'lm')

text(d, lx, 770, "Heights (enclosure floor = 0)", 22, INK, True, 'lm')
hs = [
    "posts 3 + board 1.6 = 4.6 mm",
    "XIAO soldered flat: about 8 mm at the USB-C",
    "FPC board on 8.5 mm sockets: about 16 to 18 mm",
    "MAX31865 on 3 mm sockets: 22.6 mm",
    "J12 shroud 9 mm, IDC plug top and ribbon about 16.6 to 18 mm",
    "JST XH cables run over the ribbon at about 19.6 to 21.6 mm; usable depth 25 mm",
]
for i, t in enumerate(hs):
    text(d, lx, 806 + i * 27, t, 15, INK, False, 'lm')

text(d, lx, 990, "Points to check:", 18, (190, 40, 40), True, 'lm')
chk = [
    "XIAO Plus: positions from Seeed's KiCad files; carrier pad size assumed;",
    "openings: USB-C in the left wall (y 17 to 27), cable slot in the right wall (y 0 to 70);",
    "J12: real heights of the box header and the IDC plug (shroud 9 mm assumed);",
    "J12 shroud 0.8 mm from the screw head at (51.5, 9): check with the real part;",
    "J12 key notch towards the XIAO; red wire of the ribbon on pin 1 (back end);",
    "J9 turned 90 degrees: plug between the display ribbon and the screw (51.5, 59);",
    "check the JST XH wire order of every cable (point X10); the J11 cable passes over the screw (51.5, 9);",
    "PT100 terminal-block leads over R18: trim flush or Kapton tape.",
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
    print('J12 shroud:', SH)

out = base.resize((W, H), Image.LANCZOS).convert('RGB')
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'board_placement.png'))
print('ok')
