# -*- coding: utf-8 -*-
"""Top view, to scale, of the carrier board in the box: placement of the parts (not a routed layout).

Branch xiao, third placement (2026-12-14, after a sketch by Vivien and the notes X17 to X21 of the spec): J4 lies along the back,
its ribbon leaves through the BACK wall; the FPC adapter and the MAX31865 stand side by side, both connectors towards the FRONT
wall, with J3; J6 leaves through the RIGHT wall, the USB-C through the LEFT one. The FPC adapter's screw goes through the carrier
into the enclosure post at (6.5, 59).
Changes of 2026-12-16 (docs/decisions.md), drawn here only: J6, R33, R34, R35, R36, C9, C10 moved to the interconnect board (ADS1115),
so the right wall opening is gone; GPIO 1 / 2 take the water level sensor (HC-SR04P Trig / Echo, R13 / R14 1 kOhm right of R11, J4 15 / 16); J1 0.5 mm to the right; J3 right angle (S4B-XH-A) under the display
ribbon, partly under the FPC adapter (wanted); MAX31865 on a standard-height socket with a right-angle JST XH 2-pin instead of its
terminal blocks; display RES on GPIO 43 through R12, flow Out on GPIO 39; optional backlight stage (former R4 / R8 / Q4) left out (2026-12-15). Renumbered without gaps
(2026-12-16): carrier first, then the interconnect board.
Run with --check to test every clearance (pads, bodies, screw heads, board edges); exit code 1 if one is under its minimum.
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
BODIES = []        # (x0, y0, x1, y1, name): part bodies and raised modules, board mm
HEADS = []         # (cx, cy, r, name): screw heads and standoffs
def body(x0, y0, x1, y1, name): BODIES.append((x0, y0, x1, y1, name))
def reg_c(cx, cy, r, name): PADS.append(('c', cx, cy, r, name))
def reg_r(x0, y0, x1, y1, name): PADS.append(('r', min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), name))

text(d, W / 2, 36, "Carrier board in the enclosure: to-scale placement (top view), branch xiao", 30, INK, True)
text(d, W / 2, 74, "XIAO ESP32-S3 Plus; AW9523 and SSR stages on the interconnect board (ribbon on J4). Proposed placement: routing comes later in a CAD tool.", 18, GRY)

# ---------------------------------------------------------------- the box (interior 60 x 85, posts 8 x 8 in the corners)
INT_W, INT_L = 60.0, 85.0
bx0, by0 = X(-1), Y(-8.5)
bx1, by1 = bx0 + INT_W * K, by0 + INT_L * K
rrect(d, bx0 - 3 * K, by0 - 3 * K, bx1 + 3 * K, by1 + 3 * K, 14, fill=(52, 52, 58, 255), outline=(30, 30, 34, 255), width=4)
rect(d, bx0, by0, bx1, by1, fill=(74, 74, 82, 255))
SLOT = (20, 20, 24, 255); SLOT_O = (230, 230, 235, 255)
# USB-C opening in the LEFT wall, in front of the XIAO's USB-C
rect(d, bx0 - 3 * K, Y(19.9), bx0, Y(29.9), fill=SLOT, outline=SLOT_O, width=2)
text(d, bx0 - 1.5 * K, Y(24.9), "USB", 9, (230, 230, 235), True)
# BACK wall: the 20-wire ribbon (J4). FRONT wall: display ribbon, encoder (J3), PT100 (no J6 opening any more: J6 is on the
# interconnect board)
rect(d, X(15.15), by0 - 3 * K, X(42.85), by0, fill=SLOT, outline=SLOT_O, width=2)
rect(d, X(8.3), by1, X(47.0), by1 + 3 * K, fill=SLOT, outline=SLOT_O, width=2)
text(d, X(27.65), by1 + 1.5 * K, "CABLES:  display  ·  J3 encoder  ·  PT100", 9, (230, 230, 235), True)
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

# mounting holes on the enclosure's small posts (45 x 50, centred). Three only (X19): the one at (51.5, 9) is dropped. The one at
# (6.5, 59) is shared: the FPC adapter's screw goes through a plain spacer and the carrier into the post.
HEAD = 4.5                                             # M2.5 screw head
POSTS = [(51.5, 9.0, 2.5, 'post (51.5, 9)')]           # no screw, but the post is under the board: radius to measure
MH = [(6.5, 9.0, 4.5), (6.5, 59.0, 6.0), (51.5, 59.0, 4.5)]
for (cx, cy, hd) in MH:
    hole(cx, cy, 2.7, 5.0 if hd < 5 else 5.6, 'MH')
    circ(d, X(cx), Y(cy), hd * K / 2 + 2, outline=SILK + (255,), width=2)
    HEADS.append((cx, cy, hd / 2, 'screw (%g, %g)' % (cx, cy)))

# ---------------------------------------------------------------- generic footprints
def axial(cx, cy, pitch=10.16, label=None, lab_dx=None, name='R'):
    x0, x1 = cx - pitch / 2, cx + pitch / 2
    body(cx - 3.15, cy - 1.2, cx + 3.15, cy + 1.2, name)
    line(d, [(X(x0), Y(cy)), (X(x1), Y(cy))], (190, 190, 196, 255), 2)
    rrect(d, X(cx) - 3.15 * K, Y(cy) - 1.2 * K, X(cx) + 3.15 * K, Y(cy) + 1.2 * K, 6, fill=(214, 190, 140, 255), outline=(120, 90, 40, 255), width=1)
    for xx in (x0, x1):
        tpad(xx, cy, ring=1.8, drill=0.8, name=name)
    if label:
        text(d, X(cx), Y(cy), label, 7, INK, True)

def axial_v(cx, cy, pitch=7.62, label=None, name='R', hw=1.2, ring=1.8):
    y0, y1 = cy - pitch / 2, cy + pitch / 2
    body(cx - hw, cy - 3.15, cx + hw, cy + 3.15, name)
    line(d, [(X(cx), Y(y0)), (X(cx), Y(y1))], (190, 190, 196, 255), 2)
    rrect(d, X(cx) - hw * K, Y(cy) - 3.15 * K, X(cx) + hw * K, Y(cy) + 3.15 * K, 6, fill=(214, 190, 140, 255), outline=(120, 90, 40, 255), width=1)
    for yy in (y0, y1):
        tpad(cx, yy, ring=ring, drill=0.8 if ring == 1.8 else 1.1, name=name)
    if label:
        d.text((px(X(cx)), px(Y(cy))), label, font=F(6.5, True), fill=INK, anchor='mm')

def to92(cx, cy, label, name='Q'):
    """Triangular TO-92 footprint, flat face towards +y: outer legs 2.54 mm apart, middle leg bent 1.27 mm back (KiCad TO-92)."""
    body(cx - 2.4, cy - 1.5, cx + 2.4, cy + 0.9, name)
    for (dx, dy) in ((-1.27, 0.0), (0.0, -1.27), (1.27, 0.0)):
        tpad(cx + dx, cy + dy, ring=1.3, drill=0.75, name=name)
    line(d, [(X(cx - 2.4), Y(cy + 0.9)), (X(cx + 2.4), Y(cy + 0.9))], SILK + (255,), 2)
    ang = [(cx + 2.4 * math.cos(math.radians(t)), cy + 0.9 - 2.4 * math.sin(math.radians(t))) for t in range(0, 181, 15)]
    line(d, [(X(a_), Y(b_)) for a_, b_ in ang], SILK + (255,), 2)
    if label:
        text(d, X(cx), Y(cy + 2.1), label, 9, SILK, True)

def to220(cx, cy, name='U'):
    """Standing TO-220, pins in line along y at 2.54 mm (pin 1 = square pad, towards the back), tab towards +x.
    The body is not centred on the pins: 1.25 mm on the plastic side, 3.15 mm on the tab side (KiCad TO-220-3_Vertical)."""
    x0, x1, y0, y1 = cx - 1.25, cx + 3.15, cy - 5.2, cy + 5.2
    body(x0, y0, x1, y1, name)
    rect(d, X(x0), Y(y0), X(x1), Y(y1), outline=SILK + (255,), width=2)
    line(d, [(X(x1 - 1.3), Y(y0)), (X(x1 - 1.3), Y(y1))], SILK + (255,), 2)
    for i in (-1, 0, 1):
        tpad(cx, cy + i * 2.54, square=(i == -1), ring=1.8, drill=1.1, name=name)

def cap(x0, y0, x1, y1, label, lx, ly, a='mm', name='C', plus=None):
    """Capacitor: body about 5.0 x 2.5 mm, centred between its pads. plus = (x, y) of the "+" mark for a polarised one
    (tantalum): the first pad (x0, y0) is then the square + pad."""
    hx, hy = (2.5, 1.25) if y0 == y1 else (1.25, 2.5)
    mx_, my_ = (x0 + x1) / 2, (y0 + y1) / 2
    body(mx_ - hx, my_ - hy, mx_ + hx, my_ + hy, name)
    rrect(d, X(mx_ - hx), Y(my_ - hy), X(mx_ + hx), Y(my_ + hy), 8, fill=(196, 128, 60, 255), outline=(110, 66, 24, 255), width=1)
    tpad(x0, y0, square=plus is not None, ring=1.6, drill=0.8, name=name); tpad(x1, y1, ring=1.6, drill=0.8, name=name)
    text(d, X(lx), Y(ly), label, 7, SILK, True, a)
    if plus:
        silk(plus[0], plus[1], "+", 11)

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
    body(cx - 2.9, cy - 4.95, cx + 2.9, cy + 4.95, name)
    d.text((px(X(cx)), px(Y(cy + 6.0))), label, font=F(8, True), fill=SILK, anchor='mm')

def xh4_ra(cx, py, name):
    """JST XH 4-pin right angle (S4B-XH-A), pins along x (pin 1 on the left), pitch 2.5 mm, mating face towards the front (+y):
    body 12.4 (x) x 11.5 (y), the pins 2.3 mm from its back."""
    for i in range(4):
        tpad(cx + (i - 1.5) * 2.5, py, square=(i == 0), ring=1.8, drill=1.0, name=name)
    body(cx - 6.2, py - 2.3, cx + 6.2, py + 9.2, name)
    rect(d, X(cx) - 6.2 * K, Y(py - 2.3), X(cx) + 6.2 * K, Y(py + 9.2), outline=SILK + (255,), width=2)
    line(d, [(X(cx - 6.2), Y(py + 9.2)), (X(cx + 6.2), Y(py + 9.2))], (250, 200, 60, 255), 4)     # mating face

def pss4_ra(cx, py, name):
    """PSS 254/4W (KK 254 type, right angle), pins along x (pin 1 on the left), pitch 2.54 mm, mating face towards +y. From the
    solder row: moulded body 3.05 to 11.25 mm, pin tips 12.65 mm, 10.16 wide, 6.5 above the board (drawing of the equivalent
    XKB X9254WR-04)."""
    for i in range(4):
        tpad(cx + (i - 1.5) * 2.54, py, square=(i == 0), ring=1.8, drill=1.0, name=name)
    body(cx - 5.08, py - 0.9, cx + 5.08, py + 12.65, name)
    rect(d, X(cx - 5.08), Y(py + 3.05), X(cx + 5.08), Y(py + 11.25), outline=SILK + (255,), width=2)
    line(d, [(X(cx - 5.08), Y(py + 6.25)), (X(cx + 5.08), Y(py + 6.25))], (250, 200, 60, 255), 4)     # mating face

# ================================================================= XIAO ESP32-S3 Plus, soldered flat, USB-C to the left wall
XX0, XX1, XY0, XY1 = 1.2, 22.34, 16.05, 33.83        # module outline 21.14 x 17.78 (Seeed KiCad files of the Plus)
body(XX0, XY0, XX1, XY1, 'U1')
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
silk(14.6, 23.4, "U1  XIAO ESP32-S3 Plus", 10)
silk(14.6, 25.5, "soldered flat, half-holes", 8)
silk(14.6, 27.6, "U.FL: external antenna", 8)

# D1 1N5819 (rail -> XIAO 5V pin) along the left edge, cathode next to the 5V castellation (4.24, 17.75)
# KiCad D_DO-41_SOD81_P7.62mm_Horizontal: pads 2.2 mm, body 2.7 mm across
axial_v(2.1, 9.6, pitch=7.62, label="D1", name='D1', hw=1.35, ring=2.2)
line(d, [(X(0.75), Y(12.2)), (X(3.45), Y(12.2))], (235, 235, 235, 255), 3)          # cathode band towards the XIAO
# C7 10 uF + C8 100 nF: decoupling of the XIAO 3V3 (castellation at x 9.32 on the top edge)
# C6 (at U3) and C7 are tantalums (order_list.md): square pad = +, on the supply side (C7: the XIAO's 3V3; C6: U3's output).
# The exact side is to be confirmed at routing.
cap(10.6, 12.5, 13.14, 12.5, "C7", 11.87, 12.5, name='C7', plus=(10.6, 14.5))
cap(16.2, 12.5, 18.74, 12.5, "C8", 17.47, 12.5, name='C8')
# between the XIAO and the FPC adapter: R4 / R5 (encoder series, GPIO 4 / 5)
axial(15.6, 37.3, pitch=7.62, label="R4", name='R4')
axial(15.6, 40.3, pitch=7.62, label="R5", name='R5')

# ================================================================= J4: straight 2 x 10 box header (keyed shroud) along the back.
# Pin 1 at the front left (odd row towards the XIAO, key notch too); the ribbon leaves the plug flat towards the back wall (no fold).
J12X, J12Y = 29.0, 5.5                                 # centred on the board (2026-12-16, was 26.85); pins 2.54 apart
J12_SIG = ["+5V", "+5V", "+5V", "GND", "GND", "PUMP", "BOIL", "VALV", "GND", "SDA",
           "GND", "SCL", "GND", "INT", "TRIG", "ECHO", "3V3P", "FIN", "GND", "FOUT"]
SH = (J12X - 16.5, J12Y - 4.45, J12X + 16.5, J12Y + 4.45)            # shroud 33.0 x 8.9
body(*SH, 'J4')
def vtext(x, y, s, sz):                                # text turned 90 degrees, read from the right
    f = F(sz, True); bb = f.getbbox(s); im = Image.new('RGBA', (bb[2] + 4, bb[3] + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2, 2), s, font=f, fill=SILK + (255,))
    im = im.rotate(90, expand=True)
    base.alpha_composite(im, (int(px(X(x)) - im.width / 2), int(px(Y(y)) - im.height / 2)))
for k in range(10):
    xx = J12X - 11.43 + k * 2.54
    tpad(xx, J12Y + 1.27, square=(k == 0), ring=1.7, drill=1.0, name='J4')
    tpad(xx, J12Y - 1.27, ring=1.7, drill=1.0, name='J4')
    vtext(xx, J12Y + 3.2, "%d %s" % (2 * k + 1, J12_SIG[2 * k]), 5.5)
    vtext(xx, J12Y - 3.2, "%s %d" % (J12_SIG[2 * k + 1], 2 * k + 2), 5.5)
rect(d, X(SH[0]), Y(SH[1]), X(SH[2]), Y(SH[3]), outline=SILK + (255,), width=2)
line(d, [(X(J12X - 2.25), Y(SH[3])), (X(J12X + 2.25), Y(SH[3]))], (250, 200, 60, 255), 5)          # key notch (towards the XIAO)
silk(J12X + 8.5, SH[3] + 1.0, "J4  ribbon (yellow: key notch)", 8)
# the ribbon (translucent), from the plug to the back wall, about 11.6 mm over the board
rect(o, px(X(J12X - 12.7)) / SS, px(Y(-11.5)) / SS, px(X(J12X + 12.7)) / SS, px(Y(SH[1] - 0.3)) / SS, fill=(170, 170, 178, 130), outline=(220, 220, 228, 220), width=2)
for k in range(1, 20):
    xx = J12X - 12.7 + k * 1.27
    o.line([(px(X(xx)), px(Y(-11.5))), (px(X(xx)), px(Y(SH[1] - 0.3)))], fill=(120, 120, 128, 140), width=SS)
o.line([(px(X(J12X - 12.7 + 0.635)), px(Y(-11.5))), (px(X(J12X - 12.7 + 0.635)), px(Y(SH[1] - 0.3)))], fill=(200, 40, 40, 220), width=2 * SS)   # red wire = pin 1
text(o, X(J12X), Y(-5.0), "20-wire ribbon", 9, (20, 20, 24), True)

# C1 220 uF (6.3 mm, 11 mm tall) right of J4 (2026-12-16, was on the back tab); C2 100 nF left of J4, near its +5 V pins, moved
# away from the screw at (6.5, 9) into the room freed by centring J4; D1 at x 2.1 for the same screw: pads 1.0 mm from the edge,
# body 0.75 mm from it and 0.8 mm from the screw head
C1X, C1Y = 49.3, 5.5
circ(d, X(C1X), Y(C1Y), 3.15 * K, fill=(40, 52, 104, 255), outline=SILK + (255,), width=2)
body(C1X - 3.15, C1Y - 3.15, C1X + 3.15, C1Y + 3.15, 'C1')
tpad(C1X - 1.25, C1Y, square=True, ring=1.8, drill=0.8, name='C1'); tpad(C1X + 1.25, C1Y, ring=1.8, drill=0.8, name='C1')
silk(C1X, C1Y + 4.2, "C1", 8)
silk(C1X - 1.25, C1Y - 3.9, "+", 11)
cap(10.4, 2.2, 10.4, 4.74, "C2", 10.4, 3.47, name='C2')

# ================================================================= right of the XIAO: two rows of resistors, 3.0 mm apart
for i, name in enumerate(["R17", "R18", "R1", "R2", "R3", "R20", "R21"]):
    axial_v(25.8 + i * 3.0, 18.8, pitch=7.62, label=name, name=name)
# C3 / C4 (1 nF) on the GPIO 44 / 43 side, then the flow input conditioning R6 to R11
cap(25.8, 25.8, 25.8, 28.34, "C3", 25.8, 27.07, name='C3')
cap(25.8, 31.4, 25.8, 33.94, "C4", 25.8, 32.67, name='C4')
# R13 / R14 right of R11 (2026-12-16): 1 kOhm in series with the level sensor's Trig (GPIO 1, D0) and Echo (GPIO 2, D1), near
# J4 15 / 16 (the cable end)
for i, name in enumerate(["R6", "R7", "R8", "R9", "R10", "R11", "R13", "R14"]):
    axial_v(28.9 + i * 3.0, 30.0, pitch=7.62, label=name, name=name)
# U3 LD1117V33 (3V3P, TO-220 standing) with C5 / C6
cap(47.2, 17.6, 47.2, 20.14, "C5", 47.2, 18.87, name='C5')
to220(50.8, 19.6, name='U3')
silk(51.5, 13.4, "U3 3V3P", 7)
cap(55.8, 20.14, 55.8, 17.6, "C6", 55.8, 18.87, name='C6', plus=(55.8, 22.2))
# test points on the right edge
for i, (ty, lab) in enumerate([(50.0, "5V"), (54.0, "3V3P"), (58.0, "GND")]):
    tpad(25.0, ty, ring=1.6, drill=1.0, name='TP%d' % (i + 1))
    text(d, X(26.7), Y(ty), "TP%d %s" % (i + 1, lab), 6, SILK, True, 'lm')

# ================================================================= J3 (encoder), right angle, mating face towards the front wall,
# under the display ribbon and partly under the FPC adapter (adapter at 8.5 mm, connector 6.5 mm tall: overlap wanted)
pss4_ra(15.4, 59.5, 'J3')
for i, lab in enumerate(["GA", "GB", "3V3P", "GND"]):
    text(d, X(15.4 + (i - 1.5) * 2.54), Y(57.3), lab, 5.5, SILK, True)
silk(15.4, 55.9, "J3 encoder", 7)

# ================================================================= FPC adapter (19.5 x 26.5, caliper 2026-12-15) on its 2 x 4 socket J1, 8.5 mm,
# header at the back, connector towards the front wall. Its left hole (3.0 / 17.0 mm from the left / header edges) falls on the
# enclosure post at (6.5, 59): this fixes the place of the board.
FX0, FY0 = 6.5 - 3.0, 59.0 - 17.0                      # 3.5, 42.0
FX1, FY1 = FX0 + 19.5, FY0 + 26.5
# J1 sits 0.5 mm right of the adapter's centre (its header is off centre: printed template, 2026-12-16)
J5X = FX1 - 9.75 + 0.5
for c_, dy in enumerate((3.5, 6.0)):
    for r_ in range(4):
        tpad(J5X - (r_ - 1.5) * 2.54, FY0 + dy, square=(c_ == 1 and r_ == 0), ring=1.7, drill=1.0, name='J1')
rect(d, X(J5X - 5.3), Y(FY0 + 1.8), X(J5X + 5.3), Y(FY0 + 7.3), outline=SILK + (255,), width=2)
body(J5X - 5.3, FY0 + 1.8, J5X + 5.3, FY0 + 7.3, 'J1')
silk(FX1 - 1.4, FY0 + 4.5, "J1", 9)

# ================================================================= MAX31865 (25.4 x 27.94) on a standard-height 1 x 8 socket (offcut of
# a FIS BL1 20 Z, module about 11 mm over the carrier): header at the back (pin 1 on the right). Its PT100 terminal blocks are removed:
# one right-angle JST XH 2-pin (S2B-XH-A) in the two middle holes (RTD+ / RTD-), opening towards the front wall. Positions from
# Adafruit's Eagle board: header 2.67 mm from the back edge, two 2.5 mm holes 2.54 mm from the front and side edges (the left one
# is used), block leads at 24.26 mm.
MX0, MY0 = 30.0, 39.3
MX1, MY1 = MX0 + 25.4, MY0 + 27.94
for i in range(8):
    tpad(MX1 - 3.81 - i * 2.54, MY0 + 2.67, square=(i == 0), ring=1.7, drill=1.0, name='J2')
rect(d, X(MX0 + 3.81 - 1.3), Y(MY0 + 1.37), X(MX1 - 3.81 + 1.3), Y(MY0 + 3.97), outline=SILK + (255,), width=2)
body(MX0 + 2.51, MY0 + 1.37, MX1 - 2.51, MY0 + 3.97, 'J2')
silk(MX0 + 1.3, MY0 + 2.67, "J2", 8)
MSX, MSY = MX0 + 2.54, MY0 + 25.4                      # its nylon standoff (about 11 mm)
hole(MSX, MSY, 2.7, 2.7, 'MAX_standoff')
circ(d, X(MSX), Y(MSY), 2.75 * K, outline=SILK + (255,), width=2)
HEADS.append((MSX, MSY, 2.75, 'MAX standoff'))
# flat resistors under the module, clear of the header and of the JST XH leads (y 62.9)
for i, name in enumerate(["R19", "R15", "R16", "R12"]):
    axial(MX0 + 12.7, 47.2 + i * 3.0, pitch=10.16, label=name, name=name)

# ================================================================= the raised boards, translucent
def board(x0, y0, x1, y1, fill, outl):
    rrect(o, px(X(x0)) / SS, px(Y(y0)) / SS, px(X(x1)) / SS, px(Y(y1)) / SS, 6, fill=fill, outline=outl, width=3)
def orect(x0, y0, x1, y1, **k): rect(o, X(x0), Y(y0), X(x1), Y(y1), **k)
board(FX0, FY0, FX1, FY1, (22, 150, 80, 110), (150, 240, 190, 255))
text(o, X(13.25), Y(43.6), "FPC board 19.5 x 26.5 (at 8.5 mm)", 7, (230, 255, 240), True)
orect(FX1 - 14.25, FY0 + 19.5, FX1 - 5.25, FY0 + 26.5, fill=(236, 236, 228, 220), outline=(120, 120, 110, 255), width=2)
orect(FX1 - 12.25, FY0 + 26.5, FX1 - 7.25, 79.5, fill=(232, 160, 48, 160), outline=(232, 160, 48, 255), width=2)
text(o, X(13.25), Y(71.5), "display", 8, (70, 38, 6), True); text(o, X(13.25), Y(72.9), "ribbon", 8, (70, 38, 6), True)
board(MX0, MY0, MX1, MY1, (20, 80, 170, 130), (150, 190, 250, 255))
text(o, X(MX0 + 12.7), Y(44.4), "MAX31865 25.4 x 27.9 (at about 11 mm)", 9, (235, 240, 255), True)
PTX, PTY = MX1 - 12.715, MY0 + 23.6                     # JST XH 2-pin right angle in the two middle holes (legs spread to 3.5 mm)
orect(PTX - 3.7, PTY - 2.3, PTX + 3.7, PTY + 9.2, fill=(236, 236, 228, 225), outline=(120, 120, 110, 255), width=2)
o.line([(px(X(PTX - 3.7)), px(Y(PTY + 9.2))), (px(X(PTX + 3.7)), px(Y(PTY + 9.2)))], fill=(250, 200, 60, 255), width=4 * SS)
for ex in (10.97, 14.46):
    circ(o, X(MX1 - ex), Y(PTY), 0.9 * K, fill=(170, 174, 180, 255), outline=(60, 60, 66, 255), width=1)
text(o, X(PTX), Y(PTY + 4.4), "PT100", 7, (60, 60, 66), True)
text(o, X(PTX), Y(PTY + 5.8), "XH 2 RA", 7, (60, 60, 66), True)
# the two screws that hold the modules (red circles of Vivien's sketch)
for (cx, cy) in ((6.5, 59.0), (MSX, MSY)):
    circ(o, X(cx), Y(cy), 2.4 * K, outline=(255, 70, 70, 255), width=5)
    circ(o, X(cx), Y(cy), 1.35 * K, fill=HOLE + (255,))
body(FX0, FY0, FX1, FY1, 'FPC board'); body(MX0, MY0, MX1, MY1, 'MAX31865')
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
dim_h(0, 58, 83.4, "58 mm (tabs 42 x 7 at the front and back)")
dim_v(-7.2, 0, 68, "68 mm")

# ---------------------------------------------------------------- legend
lx = 1010
text(d, lx, 140, "Legend", 22, INK, True, 'lm')
leg = [
    ((205, 205, 210), "through-hole pad"),
    ((222, 196, 120), "SMD pad (XIAO half-holes, from Seeed's footprint)"),
    ((240, 240, 232), "silkscreen"),
    ((20, 80, 170), "MAX31865 module, raised about 11 mm"),
    ((22, 150, 80), "FPC board, raised 8.5 mm"),
    ((170, 170, 178), "20-wire ribbon (red wire = pin 1)"),
    ((255, 70, 70), "red circles: screws holding the FPC board and the MAX31865"),
    ((250, 200, 60), "yellow edge: mating face of a right-angle JST XH"),
]
for i, (c, t) in enumerate(leg):
    yy = 180 + i * 32
    rect(d, lx, yy - 10, lx + 26, yy + 10, fill=c, outline=(40, 40, 44), width=1)
    text(d, lx + 40, yy, t, 16, INK, False, 'lm')

text(d, lx, 462, "Components", 22, INK, True, 'lm')
comp = [
    "U1  XIAO ESP32-S3 Plus, soldered flat; D1 1N5819: +5 V rail to its 5V pin",
    "U2  MAX31865 on a standard 1 x 8 socket (J2)  ·  J1  2 x 4 socket: FPC adapter board",
    "J4  2 x 10 box header (keyed): ribbon to the interconnect board (J5), +5 V in",
    "J3  PSS 254 4-pin right angle: encoder, under the display ribbon",
    "R1 to R3: 1 kΩ to the SSR commands  ·  R4, R5: encoder series",
    "R6 to R11, C3, C4: flow In / Out (J4 18 / 20, GPIO 44 / 39)  ·  R12: display RES (GPIO 43)",
    "R13, R14: level sensor Trig / Echo, 1 kΩ (GPIO 1 / 2, J4 15 / 16)",
    "R15, R16: I2C pull-ups  ·  R20, R21: 100 Ω to J4  ·  R19: INT  ·  R17, R18: display SPI 33 Ω",
    "U3 LD1117V33 (3V3P), C5, C6  ·  C1, C2: +5 V rail  ·  C7, C8: XIAO 3V3  ·  TP1 to TP3",
]
for i, t in enumerate(comp):
    text(d, lx, 492 + i * 24, t, 15, INK, False, 'lm')

text(d, lx, 770, "Heights (enclosure floor = 0)", 22, INK, True, 'lm')
hs = [
    "posts 4 + board 1.6 = 5.6 mm",
    "XIAO flat: about 8 mm at the USB-C; U3 standing: about 25 mm",
    "FPC board on 8.5 mm sockets: about 18 to 20.5 mm",
    "MAX31865 on a standard socket: PT100 plug top about 24.3 mm (estimate)",
    "J4 shroud 9 mm, IDC plug top and ribbon about 17.6 to 19 mm",
    "JST XH plugs 16.4 mm, cables up to about 20 mm",
    "usable height: to measure (28 mm overall, see enclosure_measurements.md)",
]
for i, t in enumerate(hs):
    text(d, lx, 806 + i * 27, t, 15, INK, False, 'lm')

text(d, lx, 1006, "Points to check:", 18, (190, 40, 40), True, 'lm')
chk = [
    "FPC screw: adapter + plain spacer + carrier + post at (6.5, 59), hole 3 to 3.5 mm deep:",
    "      length = 3.1 + spacer + 2.5 to 3 mm, measure first;",
    "FPC board 0.3 mm from the front-left corner post (its place is fixed by the post at (6.5, 59));",
    "measure the hole of your FPC adapter: 3.0 / 17.0 mm from its left / header edges (caliper);",
    "openings: USB-C left (y 19.9 to 29.9), ribbon back (x 15.15 to 42.85, J4 centred),",
    "      front (x 8.3 to 47): J3 starts at x 10.3, the PT100 plug ends at x 46.4; the mated",
    "      plugs may need to enter the front opening (measure);",
    "J3 under the display ribbon: room between the mated plug, the ribbon and the front wall;",
    "J4: real heights of the box header and the IDC plug (shroud 9 mm assumed);",
    "check the JST XH wire order of every cable (point X10).",
]
for i, t in enumerate(chk):
    text(d, lx, 1038 + i * 26, t, 15, INK, False, 'lm')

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
fail = False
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
    # minimum distances (X17). Exceptions: the XIAO pads keep Seeed's 1.27 mm pitch; parts may stand under a raised module.
    M_PAD, M_BODY, M_HEAD, M_EDGE_PAD, M_EDGE_BODY, M_MODULE = 0.55, 0.5, 0.75, 1.0, 0.6, 0.6
    MODULES = ('FPC board', 'MAX31865')
    bad = ['pads %s' % (w,) for w in worst if not (w[1] == 'XIAO' and w[3] == 'XIAO') and not (w[1] == w[3] and w[1][0] in 'QU' and w[1] != 'XIAO' and w[0] >= 0.45) and w[0] < M_PAD]
    def edge(x0, y0, x1, y1):                          # distance to the outline (body 58 x 68 + tabs x 8 to 50)
        if y0 < 0 or y1 > PL:
            e = min(x0 - 8, 50 - x1, y0 + 7, 75 - y1)
        else:
            e = min(x0, PW - x1)
            if x0 < 8 or x1 > 50:
                e = min(e, y0, PL - y1)
        return e
    def rgap(a, b):
        return gap(('r',) + tuple(a[:4]), ('r',) + tuple(b[:4]))
    info = []
    for p in PADS:
        box = (p[1] - p[3], p[2] - p[3], p[1] + p[3], p[2] + p[3]) if p[0] == 'c' else p[1:5]
        e = edge(*box); info.append((round(e, 2), 'pad-edge', p[-1]))
        if e < M_EDGE_PAD: bad.append('pad-edge %.2f %s' % (e, p[-1]))
        for (hx, hy, hr, hn) in HEADS:
            g = gap(('c', hx, hy, hr, ''), p)
            if p[-1] not in ('MH', 'MAX_standoff') and g < M_HEAD: bad.append('pad-screw %.2f %s %s' % (g, p[-1], hn))
        # posts without a screw: only the solder joints under the board matter; a small gap is reported, a contact fails
        for (hx, hy, hr, hn) in POSTS:
            g = round(gap(('c', hx, hy, hr, ''), p), 2)
            if g < M_HEAD: info.append((g, 'pad-post', p[-1] + ' / ' + hn + ' (radius to measure)'))
            if g <= 0: bad.append('pad-post %.2f %s %s' % (g, p[-1], hn))
    for i, a in enumerate(BODIES):
        if a[4] not in MODULES + ('U1',):
            e = edge(*a[:4]); info.append((round(e, 2), 'body-edge', a[4]))
            if round(e, 2) < M_EDGE_BODY: bad.append('body-edge %.2f %s' % (e, a[4]))
        for (hx, hy, hr, hn) in HEADS:
            g = gap(('c', hx, hy, hr, ''), ('r',) + tuple(a[:4]))
            if a[4] in MODULES:                        # a module over its own screw, or the edge of the MAX31865 above a screw head
                info.append((round(g, 2), 'module-screw', a[4] + ' / ' + hn)); continue
            info.append((round(g, 2), 'body-screw', a[4] + ' / ' + hn))
            if g < M_HEAD: bad.append('body-screw %.2f %s %s' % (g, a[4], hn))
        for b in BODIES[i + 1:]:
            g = rgap(a, b); m = (a[4] in MODULES) + (b[4] in MODULES)
            if m == 1 and not {a[4], b[4]} & {'U1', 'J4', 'J3', 'C1'}:
                continue                               # low parts may stand under a raised module
            if {a[4], b[4]} == {'J3', 'FPC board'}:
                info.append((round(rgap(a, b), 2), 'module', 'J3 / FPC board (overlap wanted)')); continue
            info.append((round(g, 2), 'module' if m else 'body-body', a[4] + ' / ' + b[4]))
            if round(g, 2) < (M_MODULE if m else M_BODY): bad.append('body-body %.2f %s %s' % (g, a[4], b[4]))
    for kind in ('pad-edge', 'pad-post', 'body-edge', 'body-screw', 'module-screw', 'body-body', 'module'):
        print(kind, sorted(x for x in info if x[1] == kind)[:5])
    print('CLEARANCES:', 'OK' if not bad else 'FAILED')
    for b in bad: print('  ', b)
    fail = bool(bad)

out = base.resize((W, H), Image.LANCZOS).convert('RGB')
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'board_placement.png'))
print('ok')
sys.exit(1 if fail else 0)
