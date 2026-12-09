import os
# -*- coding: utf-8 -*-
"""Top view, to scale, of the carrier board in the box: placement of the parts (not a routed layout)."""
from PIL import Image, ImageDraw, ImageFont

SS = 2
W, H = 1760, 1340
K = 12.5                      # px per mm
base = Image.new('RGBA', (W * SS, H * SS), (244, 244, 240, 255))
ov = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
d = ImageDraw.Draw(base)
o = ImageDraw.Draw(ov)

def F(sz, b=False):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('arialbd' if b else 'arial'), int(sz * SS))
def px(x): return x * SS

# the PCB origin on the page and the conversion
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

text(d, W / 2, 36, "Carrier board in the enclosure: to-scale placement (top view)", 30, INK, True)
text(d, W / 2, 74, "Proposed component placement: track routing is done afterwards in a CAD tool. Enclosure base, lid removed.", 18, GRY)

# ---------------------------------------------------------------- the box (interior 60 x 85, posts 8 x 8 in the corners)
INT_W, INT_L = 60.0, 85.0
bx0, by0 = X(-1), Y(-8.5)
bx1, by1 = bx0 + INT_W * K, by0 + INT_L * K
rrect(d, bx0 - 3 * K, by0 - 3 * K, bx1 + 3 * K, by1 + 3 * K, 14, fill=(52, 52, 58, 255), outline=(30, 30, 34, 255), width=4)
rect(d, bx0, by0, bx1, by1, fill=(74, 74, 82, 255))
# the opening for the USB-C cable in the LEFT wall (the ESP32 is rotated 90 degrees, USB-C towards the left)
rect(d, bx0 - 3 * K, Y(9.0), bx0, Y(19.0), fill=(20, 20, 24, 255), outline=(230, 230, 235, 255), width=2)
text(d, bx0 - 1.5 * K, Y(14.0), "USB", 9, (230, 230, 235), True)
# the four big posts (lid screws): round, 8 mm diameter (8 x 8 mm footprint) in the corners of the interior. They leave a plus-shaped usable area:
# 60 wide over 69 long, and 44 wide over the full 85 length.
for (xa, xb, ya, yb) in [(-1, 7, -8.5, -0.5), (51, 59, -8.5, -0.5), (-1, 7, 68.5, 76.5), (51, 59, 68.5, 76.5)]:
    circ(d, (X(xa) + X(xb)) / 2, (Y(ya) + Y(yb)) / 2, 4.0 * K, fill=(30, 30, 34, 255), outline=(120, 120, 128, 255), width=3)
    circ(d, (X(xa) + X(xb)) / 2, (Y(ya) + Y(yb)) / 2, 1.6 * K, fill=(70, 70, 78, 255))
cross = [(-1, -0.5), (7, -0.5), (7, -8.5), (51, -8.5), (51, -0.5), (59, -0.5), (59, 68.5), (51, 68.5), (51, 76.5), (7, 76.5), (7, 68.5), (-1, 68.5)]
line(d, [(X(a), Y(b)) for a, b in cross + [cross[0]]], (150, 200, 150), 2)

# ---------------------------------------------------------------- the board 58 x 68
PW, PL = 58.0, 68.0
rrect(d, X(0) + 6, Y(0) + 8, X(PW) + 6, Y(PL) + 8, 12, fill=(0, 0, 0, 90))          # shadow
rrect(d, X(0), Y(0), X(PW), Y(PL), 2.5 * K / 2.5, fill=MASK + (255,), outline=(8, 60, 36, 255), width=3)
rect(d, X(0.8), Y(0.8), X(PW - 0.8), Y(PL - 0.8), outline=MASK2 + (255,), width=1)
# front tab of the board (42 x 7) on the cable side, in the central extension
rect(d, X(8) + 6, Y(PL) + 4, X(50) + 6, Y(75) + 8, fill=(0, 0, 0, 90))
rect(d, X(8), Y(PL) - 5, X(50), Y(75), fill=MASK + (255,))
line(d, [(X(8), Y(PL)), (X(8), Y(75)), (X(50), Y(75)), (X(50), Y(PL))], (8, 60, 36, 255), 3)
# back tab of the board (42 x 7) behind the ESP32: C1 and C2
rect(d, X(50), Y(-7) + 6, X(50) + 6, Y(0), fill=(0, 0, 0, 90))                      # shadow on the right side only
rect(d, X(8), Y(-7), X(50), Y(1.0), fill=MASK + (255,))                                # overlaps the board edge: no seam
line(d, [(X(8), Y(1.0)), (X(8), Y(-7)), (X(50), Y(-7)), (X(50), Y(1.0))], (8, 60, 36, 255), 3)

def hole(cx, cy, dia, ring):
    circ(d, X(cx), Y(cy), ring / 2 * K, fill=PAD + (255,), outline=(120, 120, 126, 255), width=1)
    circ(d, X(cx), Y(cy), dia / 2 * K, fill=HOLE + (255,))

def tpad(cx, cy, square=False, ring=1.8, drill=1.0):
    if square:
        rect(d, X(cx) - ring / 2 * K, Y(cy) - ring / 2 * K, X(cx) + ring / 2 * K, Y(cy) + ring / 2 * K, fill=PAD + (255,), outline=(120, 120, 126, 255), width=1)
    else:
        circ(d, X(cx), Y(cy), ring / 2 * K, fill=PAD + (255,), outline=(120, 120, 126, 255), width=1)
    circ(d, X(cx), Y(cy), drill / 2 * K, fill=HOLE + (255,))

def silk(x, y, s, sz=12, a='mm'):
    text(d, X(x), Y(y), s, sz, SILK, True, a)

# mounting holes on the four small standoffs: 45 x 50, centered
# copper ring: 5.6 mm at the front; 4.6 mm at (6.5, 9), whose 5.6 mm ring came within 0.26 mm of a pad of the back socket row;
# none at (51.5, 9), a non-plated hole under the antenna (nylon screw)
MH = [(6.5, 9.0, 4.6), (51.5, 9.0, 2.7), (6.5, 59.0, 5.6), (51.5, 59.0, 5.6)]
for (cx, cy, rg) in MH:
    hole(cx, cy, 2.7, rg)
    circ(d, X(cx), Y(cy), 4.4 * K / 2 + 3, outline=SILK + (255,), width=2)

# ---------------------------------------------------------------- U1: ESP32-S3 sockets (2 x 1x20, pitch 2.54, rows 17.78 apart), board rotated 90 degrees, USB-C to the left
ROW_T, ROW_B = 5.11, 22.89
X0 = 4.37
for ry in (ROW_T, ROW_B):
    rect(d, X(X0) - 1.27 * K, Y(ry) - 1.27 * K, X(X0 + 19 * 2.54) + 1.27 * K, Y(ry) + 1.27 * K, fill=(28, 28, 32, 255), outline=(10, 10, 12, 255), width=1)
    for i in range(20):
        tpad(X0 + i * 2.54, ry, square=(i == 0 and ry == ROW_T), ring=1.7, drill=1.0)
silk(30.0, 1.2, "U1  ESP32-S3 (2 x 1x20), rotated 90 degrees", 11)
# ---------------------------------------------------------------- under the ESP32 (clearance 8.5 mm): transistors and resistors
def axial(cx, cy, pitch=10.16, label=None):
    x0, x1 = cx - pitch / 2, cx + pitch / 2
    line(d, [(X(x0), Y(cy)), (X(x1), Y(cy))], (190, 190, 196, 255), 2)
    rrect(d, X(cx) - 3.2 / 2 * K * 1.0 * 1.0 - 0.9 * K, Y(cy) - 1.2 * K, X(cx) + 3.2 / 2 * K + 0.9 * K, Y(cy) + 1.2 * K, 6, fill=(214, 190, 140, 255), outline=(120, 90, 40, 255), width=1)
    for xx in (x0, x1):
        tpad(xx, cy, ring=1.8, drill=0.8)
    if label:
        text(d, X(cx), Y(cy) - 2.1 * K * 0.9, label, 9, SILK, True)

def axial_v(cx, cy, pitch=10.16, label=None):
    y0, y1 = cy - pitch / 2, cy + pitch / 2
    line(d, [(X(cx), Y(y0)), (X(cx), Y(y1))], (190, 190, 196, 255), 2)
    rrect(d, X(cx) - 1.2 * K, Y(cy) - 1.6 * K - 0.9 * K, X(cx) + 1.2 * K, Y(cy) + 1.6 * K + 0.9 * K, 6, fill=(214, 190, 140, 255), outline=(120, 90, 40, 255), width=1)
    for yy in (y0, y1):
        tpad(cx, yy, ring=1.8, drill=0.8)
    if label:
        text(d, X(cx), Y(cy), label, 7, INK, True)

def to92(cx, cy, label):
    # triangular TO-92 footprint, flat face down: outer legs 2.54 mm apart, middle leg bent 2.54 mm back into the dome
    # (three round pads in line at 1.27 mm would overlap and short the legs)
    for (dx, dy) in ((-1.27, 0.0), (0.0, -2.54), (1.27, 0.0)):
        tpad(cx + dx, cy + dy, ring=1.6, drill=0.8)
    # silkscreen D shape
    line(d, [(X(cx - 2.4), Y(cy - 0.9)), (X(cx + 2.4), Y(cy - 0.9))], SILK + (255,), 2)
    ang = [(cx + 2.4 * __import__('math').cos(__import__('math').radians(t)), cy - 0.9 - 2.4 * __import__('math').sin(__import__('math').radians(t))) for t in range(0, 181, 15)]
    line(d, [(X(a_), Y(b_)) for a_, b_ in ang], SILK + (255,), 2)
    text(d, X(cx), Y(cy + 2.4), label, 10, SILK, True)

# (The spare output stage left of the resistors was removed on 2026-12-08: GPIO 39 reads the water level sensor)
# R1..R10 (vertical, between the two socket rows) then Q1..Q4 (SSR drivers, backlight)
for i, name in enumerate(["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10"]):
    axial_v(10.6 + i * 2.4, 14.0, label=name)
# Q1..Q4: TO-92 bodies are 4.8 mm wide, so two rows of two (pitch 5.4 mm), clear of R10 and of the antenna zone
for name, (qx, qy) in zip(["Q1", "Q2", "Q3", "Q4"], [(36.0, 10.0), (41.4, 10.0), (36.0, 17.5), (41.4, 17.5)]):
    to92(qx, qy, name)
# C5 / C6 100 nF (filters of the ADC inputs GPIO 1 / GPIO 2), standing right of Q2 / Q4, next to the GPIO 1 / 2 pins, just outside the antenna keep-out
for yc in (9.85, 18.15):
    tpad(46.4, yc - 1.25, ring=1.6, drill=0.8); tpad(46.4, yc + 1.25, ring=1.6, drill=0.8)
text(d, X(46.4), Y(7.0), "C5", 7, SILK, True); text(d, X(46.4), Y(21.0), "C6", 7, SILK, True)
# C9 100 nF (filter of the machine ON/OFF contact, GPIO 3), lying between C5 and C6, close to the GPIO 3 pin
tpad(45.15, 14.0, ring=1.6, drill=0.8); tpad(47.65, 14.0, ring=1.6, drill=0.8)
text(d, X(46.4), Y(12.4), "C9", 7, SILK, True)
# flat resistors under the MAX31865 (3 mm clearance): R17 10 k, pull-up to 3V3 of the select button (GPIO 38), and R18 1 k, series
# resistor of the water level sensor (GPIO 39). The places of the former spare output stage stay empty.
for i, name in enumerate(["R17", "R18"]):
    axial(43.7, 34.2 + i * 2.7, pitch=10.16, label=None)
    text(d, X(49.6), Y(34.2 + i * 2.7), name, 8, SILK, True, 'lm')

# machine ON/OFF contact (J2 A1 -> GPIO 3): R31 10 k pull-up to the ESP32 3V3 and R32 1 k series, in the places of the former spare stage
for i, name in enumerate(["R31", "R32"]):
    axial(43.7, 39.6 + i * 2.7, pitch=10.16, label=None)
    text(d, X(49.6), Y(39.6 + i * 2.7), name, 8, SILK, True, 'lm')

# pressure divider (J9 -> GPIO 1): R19 10 k (series) and R20 12 k (to GND) flat under the MAX31865, below R17 / R18
for i, name in enumerate(["R19", "R20"]):
    axial(43.7, 47.6 + i * 2.7, pitch=10.16, label=None)
    text(d, X(49.6), Y(47.6 + i * 2.7), name, 8, SILK, True, 'lm')

# 5 V rail measure (GPIO 2), same 10 k / 12 k ratio as the pressure divider: R23 (series) and R24 (to GND), below R20
for i, name in enumerate(["R23", "R24"]):
    axial(43.7, 53.0 + i * 2.7, pitch=10.16, label=None)
    text(d, X(49.6), Y(53.0 + i * 2.7), name, 8, SILK, True, 'lm')

# dimmer power switch, in the open strip between the ESP32 and the FPC adapter board (y 24.5 to 29.8): Q5, a PNP (BC327-25), cuts VDIM,
# the 3.3 V of J8 and of its pull-ups R21 / R22. R29 4.7 k: GPIO 40 (right pad) to the base (left pad); R30 10 k: 3V3 (left pad, next to
# the emitter) to the base (right pad): off when GPIO 40 is high or floating.
# Same footprint as Q1 to Q4, but the pin order of a BC327 is C-B-E (the PN2222A is E-B-C): collector on the left, emitter on the right
to92(13.2, 28.7, "")
text(d, X(10.3), Y(26.2), "Q5", 10, SILK, True, 'rm'); text(d, X(10.3), Y(27.3), "PNP", 7, SILK, True, 'rm')
text(d, X(10.75), Y(28.75), "C", 7, SILK, True, 'rm'); text(d, X(15.65), Y(28.75), "E", 7, SILK, True, 'lm')
for name, yc in (("R29", 26.0), ("R30", 28.7)):
    axial(21.5, yc, pitch=7.62, label=None)
    text(d, X(21.5), Y(yc), name, 7, INK, True)

# keep-out under the antenna (right end of the ESP32 board)
for k in range(0, 9):
    line(d, [(X(48.5 + k), Y(3.0)), (X(48.5 + k), Y(25.0))], (170, 30, 30, 160), 1)
rect(d, X(48.5), Y(3.0), X(56.5), Y(25.0), outline=(210, 50, 50, 255), width=2)

# ---------------------------------------------------------------- U2: MAX31865 module socket (1x8), module at the right, rotated 180 degrees:
# header on the rear edge of the module (pin 1 VIN on the right), PT100 terminal block facing the front
for i in range(8):
    tpad(34.8 + i * 2.54, 30.3, square=(i == 7), ring=1.7, drill=1.0)
rect(d, X(34.8) - 1.27 * K, Y(30.3) - 1.27 * K, X(34.8 + 7 * 2.54) + 1.27 * K, Y(30.3) + 1.27 * K, outline=(20, 20, 24, 255), width=2)
silk(43.7, 28.5, "U2  MAX31865 (1x8, pin 1 VIN on the right)", 10)
# one M2.5 nylon standoff under the module's front-right hole (Adafruit: holes 0.9" apart, 0.1" from the terminal-block edge):
# non-plated hole, no part within 3 mm (the front-left hole would come within 3 mm of TP3, so it stays unused)
hole(55.13, 52.86, 2.7, 2.7)
circ(d, X(55.13), Y(52.86), 3.0 * K, outline=SILK + (255,), width=2)
silk(55.13, 57.2, "M2.5", 8)

# ---------------------------------------------------------------- J5: socket 2 x 4 for the FPC adapter (board at the left, connector towards the front)
# measured adapter (photos with a ruler, +/- 0.5 mm): 18.5 x 25.5; seen from above with its connector towards the front,
# pin 1 is at the front right: front row 7 5 3 1 (left to right), rear row 8 6 4 2
for r_ in range(2):
    for c_ in range(4):
        tpad(8.0 + c_ * 2.54, 33.1 + r_ * 2.54, square=(r_ == 1 and c_ == 3), ring=1.7, drill=1.0)
rect(d, X(8.0) - 1.5 * K, Y(33.1) - 1.5 * K, X(8.0 + 3 * 2.54) + 1.5 * K, Y(35.64) + 1.5 * K, outline=SILK + (255,), width=2)
text(d, X(17.4), Y(35.64), "1", 9, SILK, True)
# one of the adapter's two 3 mm holes (measured, the left one): non-plated hole for one M2.5 nylon standoff, no part within 3 mm of it;
# with the 2 x 4 header at the back, one standoff at the front is enough to stop the board tipping (the right hole stays unused)
for (cx, cy) in [(5.26, 46.1)]:
    hole(cx, cy, 2.7, 2.7)
    circ(d, X(cx), Y(cy), 3.0 * K, outline=SILK + (255,), width=2)
silk(4.4, 50.0, "M2.5", 8)

# flow input conditioning under the adapter: R11..R16 (two columns, pitch 7.62) + C3, C4 right of the standoff
for i, name in enumerate(["R11", "R12", "R13", "R14", "R15", "R16"]):
    cx_ = 6.8 if i < 3 else 17.4
    cy_ = [39.0, 41.6, 52.4][i % 3]
    axial(cx_, cy_, pitch=7.62, label=None)
    text(d, X(cx_), Y(cy_) - 1.6 * K, name, 8, SILK, True)
for i, (name, ya) in enumerate([("C3", 44.9), ("C4", 47.3)]):
    tpad(10.8, ya, ring=1.6, drill=0.8); tpad(12.8, ya, ring=1.6, drill=0.8)
    text(d, X(14.4), Y(ya), name, 8, SILK, True)

# ---------------------------------------------------------------- front strip: J2 (2x4), J7 (1x6), electrolytic, XH x2
# Front edge: every right-angle header has its Dupont housings plugged in towards the front (about 9 mm of keep-out in front of the pads).
# J2 + J8: 3 x 4 right-angle header (three stacked rows of Dupont housings, "courbe" 3 x 40 strip cut to length). From the back of the
# board: row A (A1 machine ON/OFF contact to GPIO 3, A2 GND; A3, A4 pump; the 5 V supply comes on the PWR pads) and row B (boiler, valve) are J2; row C, the lowest one, is J8 (pump dimmer, I2C), bare for now.
ROWS = [58.5, 61.04, 63.58]
for r_ in range(3):
    for c_ in range(4):
        tpad(12.2 + c_ * 2.54, ROWS[r_], square=(r_ == 0 and c_ == 0), ring=1.7, drill=1.0)
rect(d, X(12.2) - 1.4 * K, Y(ROWS[0]) - 1.4 * K, X(12.2 + 3 * 2.54) + 1.4 * K, Y(ROWS[2]) + 1.4 * K, outline=SILK + (255,), width=2)
silk(17.3, 55.3, "J2 (A, B) + J8 (C)", 9)
for c_, lab in enumerate(["ON", "GND", "P+", "P−"]):
    text(d, X(12.2 + c_ * 2.54), Y(ROWS[0]) - 1.9 * K, lab, 7, SILK, True)
for c_, lab in enumerate(["VCC", "GND", "SDA", "SCL"]):   # VCC = VDIM, the 3.3 V switched by Q5
    text(d, X(12.2 + c_ * 2.54), Y(ROWS[2]) + 1.9 * K, lab, 7, SILK, True)
# J7: 3 x 4 right-angle header. Row A: start button, select button, steam switch, common GND (one 4-pin housing); row B: encoder
# (GA, GB, VCC, GND); row C: water level sensor HC-SR04P, one wire (+3.3 V, I/O, not connected, GND). Pin C3 is pulled out to key the
# row C housing (its hole 3 is blocked). (The pressure sensor is J9, a JST XH under J3.)
for r_ in range(3):
    for c_ in range(4):
        tpad(22.4 + c_ * 2.54, ROWS[r_], square=(r_ == 0 and c_ == 0), ring=1.7, drill=1.0)
circ(d, X(22.4 + 2 * 2.54), Y(ROWS[2]), 1.15 * K, fill=None, outline=SILK + (255,), width=2)   # C3: pad kept, header pin pulled out (key)
rect(d, X(22.4) - 1.4 * K, Y(ROWS[0]) - 1.4 * K, X(22.4 + 3 * 2.54) + 1.4 * K, Y(ROWS[2]) + 1.4 * K, outline=SILK + (255,), width=2)
silk(26.2, 55.3, "J7 (A, B, C)", 9)
for c_, lab in enumerate(["STA", "SEL", "STM", "GND"]):
    text(d, X(22.4 + c_ * 2.54), Y(ROWS[0]) - 1.9 * K, lab, 7, SILK, True)
for c_, lab in enumerate(["3V3", "LVL", "key", "GND"]):
    text(d, X(22.4 + c_ * 2.54), Y(ROWS[2]) + 1.9 * K, lab, 7, SILK, True)
# PWR: the 5 V supply wires are soldered here, at the left end of the tab (+ square), towards a JST SM 2-pin plug; left of the J2 housings
tpad(9.4, 70.6, square=True, ring=1.8, drill=1.0); tpad(9.4, 73.14, ring=1.8, drill=1.0)
text(d, X(9.4), Y(69.25), "PWR", 6, SILK, True)
text(d, X(10.5), Y(70.6), "+", 8, SILK, True, 'lm'); text(d, X(10.5), Y(73.14), "−", 8, SILK, True, 'lm')
# C1 470 uF (radial 6.3 mm) and C2 100 nF, on the back tab (y -7 to 0), behind the ESP32
circ(d, X(22.0), Y(-3.5), 3.15 * K, fill=None, outline=SILK + (255,), width=2)
tpad(20.75, -3.5, ring=1.8, drill=0.8); tpad(23.25, -3.5, ring=1.8, drill=0.8); text(d, X(25.4), Y(-3.5), "C1", 9, SILK, True, 'lm')
tpad(30.0, -3.5, ring=1.6, drill=0.8); tpad(32.5, -3.5, ring=1.6, drill=0.8); text(d, X(33.8), Y(-3.5), "C2", 8, SILK, True, 'lm')
# corridor: R25 / R26, 33 ohm series on the display SCK / MOSI (J5 branch only, 20 cm ribbon), vertical
for i, name in enumerate(["R25", "R26"]):
    axial_v(25.8 + i * 2.4, 44.1, label=name)
# back tab: R21 / R22, 4.7 k I2C pull-ups to VDIM (the dimmer's own switched 3.3 V, never the permanent 3V3; no level shifter), left of C1
for i, name in enumerate(["R21", "R22"]):
    axial(13.0, -5.4 + i * 3.8, pitch=7.62, label=None)
    text(d, X(13.0), Y(-5.4 + i * 3.8), name, 7, INK, True)
# U3: MCP1700-3302E (TO-92, 250 mA) in the corridor, where D2 was: 3V3P for the display, MAX31865, J7 and VDIM (the ESP32 keeps its own 3V3).
# TO-92 pins, flat face towards the front: 1 GND (left), 2 VIN (middle, bent back), 3 VOUT (right). C7 1 uF VIN-GND above it, C8 10 uF VOUT-GND on its left.
to92(27.2, 36.0, "")
text(d, X(27.2), Y(37.75), "U3 3V3P", 7, SILK, True)
text(d, X(24.75), Y(36.0), "G", 6, SILK, True, 'rm'); text(d, X(29.65), Y(36.0), "O", 6, SILK, True, 'lm')
tpad(26.0, 31.0, ring=1.6, drill=0.8); tpad(28.54, 31.0, ring=1.6, drill=0.8)
rrect(d, X(25.2), Y(30.3), X(29.34), Y(31.7), 4, outline=SILK + (255,), width=2); text(d, X(29.9), Y(31.0), "C7", 7, SILK, True, 'lm')
tpad(23.3, 33.0, ring=1.6, drill=0.8); tpad(23.3, 35.54, ring=1.6, drill=0.8)
rrect(d, X(22.6), Y(32.2), X(24.0), Y(36.34), 4, outline=SILK + (255,), width=2); text(d, X(23.3), Y(37.2), "C8", 7, SILK, True)
# test points in the corridor, below R25 / R26: TP1 +5 V, TP2 3V3P (output of U3), TP3 GND (bare pads, 1 mm holes)
for i, lab in enumerate(["5V", "3V3P", "GND"]):
    tpad(24.6 + i * 2.4, 52.3, ring=1.6, drill=1.0)
    text(d, X(24.6 + i * 2.4), Y(54.0), lab, 6, SILK, True)
# back tab: R27 / R28, 10 k pull-ups to 3V3 for the start button and the steam switch (GPIO 6 / 41), right of C2
for i, name in enumerate(["R27", "R28"]):
    axial(41.6, -5.4 + i * 3.8, pitch=7.62, label=None)
    text(d, X(41.6), Y(-5.4 + i * 3.8), name, 7, INK, True)
# JST XH x2: vertical headers, pins along x, the plugs come out upwards: no keep-out towards the front, away from the ribbon path (x 7 to 18)
for k, (x0, name) in enumerate([(38.5, "J3 flow In"), (49.0, "J4 flow Out")]):
    for i in range(3):
        tpad(x0 + (i - 1) * 2.5, 64.5, square=(i == 0), ring=1.8, drill=1.0)
    rect(d, X(x0) - 4.95 * K, Y(64.5) - 2.9 * K, X(x0) + 4.95 * K, Y(64.5) + 2.9 * K, outline=SILK + (255,), width=2)
    text(d, X(x0), Y(62.4), name, 8, SILK, True)

# J9: JST XH 3-pin (pressure sensor), vertical, on the tab right under J3 (same x, y 71.5): footprint 9.9 x 5.8, margins 1.2 mm to J3 and 0.6 mm to the tab edge
for i in range(3):
    tpad(38.5 + (i - 1) * 2.5, 71.5, square=(i == 0), ring=1.8, drill=1.0)
rect(d, X(38.5) - 4.95 * K, Y(71.5) - 2.9 * K, X(38.5) + 4.95 * K, Y(71.5) + 2.9 * K, outline=SILK + (255,), width=2)
text(d, X(38.5), Y(69.55), "J9 pressure", 8, SILK, True)

# ---------------------------------------------------------------- the raised boards, translucent (they hide nothing)
# ESP32-S3 board 21 x ~54 (width and row spacing measured) at x 2.5..56.5, y 3.5..24.5 (rotated 90 degrees, USB-C to the left)
rrect(o, px(X(2.5)) / SS, px(Y(3.5)) / SS, px(X(56.5)) / SS, px(Y(24.5)) / SS, 6, fill=(240, 240, 248, 120), outline=(240, 240, 248, 255), width=3)
rect(o, px(X(1.0)) / SS, px(Y(9.9)) / SS, px(X(8.5)) / SS, px(Y(18.1)) / SS, fill=(190, 194, 200, 200), outline=(120, 124, 130, 255), width=2)
text(o, X(30.0), Y(7.8), "ESP32-S3   21 x ~54  (at 8.5 mm)", 11, (60, 60, 70), True)
text(o, X(52.5), Y(13.0), "antenna zone:", 10, (150, 30, 30), True)
text(o, X(52.5), Y(15.0), "nothing below", 10, (150, 30, 30), True)
text(o, X(4.8), Y(14.0), "USB-C", 9, (60, 60, 70), True)
# MAX31865 module 25.4 x 27.9 at x 31..56.4, y 27.5..55.4, rotated 180 degrees (terminal block at the front)
rrect(o, px(X(31.0)) / SS, px(Y(27.5)) / SS, px(X(56.4)) / SS, px(Y(55.4)) / SS, 6, fill=(20, 80, 170, 150), outline=(150, 190, 250, 255), width=3)
rect(o, px(X(35.3)) / SS, px(Y(47.9)) / SS, px(X(52.5)) / SS, px(Y(55.0)) / SS, fill=(46, 104, 180, 220), outline=(180, 210, 250, 255), width=2)
text(o, X(43.7), Y(32.9), "MAX31865   25.4 x 27.9, height 15", 11, (235, 240, 255), True)
text(o, X(43.9), Y(51.5), "PT100 terminal (wires exit to the front)", 10, (235, 240, 255), True)
# FPC adapter board 18.5 x 25.5 (measured) at x 2.56..21.06, y 29.8..55.3 (connector towards the front: the ribbon goes straight to the front)
rrect(o, px(X(2.56)) / SS, px(Y(29.8)) / SS, px(X(21.06)) / SS, px(Y(55.3)) / SS, 6, fill=(22, 150, 80, 130), outline=(150, 240, 190, 255), width=3)
rect(o, px(X(6.3)) / SS, px(Y(48.8)) / SS, px(X(17.3)) / SS, px(Y(54.3)) / SS, fill=(236, 236, 228, 230), outline=(120, 120, 110, 255), width=2)
text(o, X(11.8), Y(51.6), "FPC connector", 10, (50, 50, 44), True)
text(o, X(11.8), Y(30.9), "J5: FPC board 18.5 x 25.5 (at 8.5 mm)", 10, (230, 255, 240), True)
# the ribbon, straight to the front (about 5 mm wide)
rect(o, px(X(9.3)) / SS, px(Y(54.3)) / SS, px(X(14.3)) / SS, px(Y(75.0)) / SS, fill=(232, 160, 48, 150), outline=(232, 160, 48, 255), width=2)
text(o, X(11.8), Y(60.0), "ribbon", 9, (120, 70, 10), True)
base = Image.alpha_composite(base, ov)
d = ImageDraw.Draw(base)

# ---------------------------------------------------------------- dimensions
def dim_h(x0, x1, y, label):
    line(d, [(X(x0), Y(y)), (X(x1), Y(y))], (60, 60, 66), 2)
    for xx in (x0, x1):
        line(d, [(X(xx), Y(y) - 8), (X(xx), Y(y) + 8)], (60, 60, 66), 2)
    text(d, X((x0 + x1) / 2), Y(y) - 12, label, 13, (50, 50, 56), True)
def dim_v(x, y0, y1, label):
    line(d, [(X(x), Y(y0)), (X(x), Y(y1))], (60, 60, 66), 2)
    for yy in (y0, y1):
        line(d, [(X(x) - 8, Y(yy)), (X(x) + 8, Y(yy))], (60, 60, 66), 2)
    d.text((px(X(x) - 14), px(Y((y0 + y1) / 2))), label, font=F(13, True), fill=(50, 50, 56), anchor='rm')
dim_h(0, 58, 82.6, "58 mm (tabs 42 x 7 at the front and back)")
dim_v(-7.2, 0, 68, "68 mm")

# ---------------------------------------------------------------- legend, to the right
lx = 1010
text(d, lx, 140, "Legend", 22, INK, True, 'lm')
leg = [
    ((205, 205, 210), "through-hole pad (1 mm hole)"),
    ((240, 240, 232), "silkscreen: connector marks and orientation"),
    ((240, 240, 248), "ESP32-S3 board, raised 8.5 mm"),
    ((20, 80, 170), "MAX31865 module, raised 3 mm"),
    ((22, 150, 80), "FPC board, raised 8.5 mm"),
    ((210, 50, 50), "keep-out under the antenna"),
]
for i, (c, t) in enumerate(leg):
    y = 180 + i * 34
    rect(d, lx, y - 10, lx + 26, y + 10, fill=c, outline=(40, 40, 44), width=1)
    text(d, lx + 40, y, t, 16, INK, False, 'lm')

text(d, lx, 410, "Components", 22, INK, True, 'lm')
comp = [
    "U1  2 female 1 x 20 sockets (ESP32-S3 board)",
    "U2  low 1 x 8 socket (MAX31865 module)",
    "J2  right-angle 3 x 4 header, rows A, B: SSRs + ON/OFF contact (A1, A2)  ·  row C: J8, dimmer (I2C)",
    "J3, J4  JST XH 3-pin: flow sensors In and Out  ·  J9  JST XH 3-pin: pressure sensor (on the tab, under J3)",
    "J5  2 x 4 socket: FPC adapter board",
    "J7  right-angle 3 x 4 header: A start, select, steam (common GND), B encoder, C water level (C3 key)",
    "PWR  2 pads: 5 V supply wires (JST SM 2-pin)",
    "Q1 to Q3  SSR drive ; Q4  backlight (optional)",
    "R1 to R4  1 kΩ  ·  R5 to R8  10 kΩ  ·  R9, R10 1 kΩ: GA, GB series (encoder at 3.3 V)",
    "R17 10 kΩ: select pull-up  ·  R18 1 kΩ: level sensor series  ·  Q5 (PNP), R29, R30  dimmer power switch",
    "R21, R22  4.7 kΩ I2C pull-ups (to VDIM)  ·  R27, R28  10 kΩ start / steam pull-ups (to 3V3): back tab",
    "R11 to R16  flow inputs (4.7 k pull-up, 10 k / 18 k divider)  ·  C3, C4  1 nF",
    "No fuse, no diode on the 5 V rail  ·  R25, R26  33 Ω: display SPI series (20 cm ribbon)",
    "C1  470 µF, C2  100 nF: back tab  ·  C5, C6  100 nF: ADC filters  ·  R19 10 kΩ, R20 12 kΩ: pressure",
    "R23 10 kΩ, R24 12 kΩ: 5 V rail measure on GPIO 2 (pressure sensor is ratiometric)",
    "R31 10 kΩ, R32 1 kΩ, C9 100 nF: machine ON/OFF contact on GPIO 3 (J2 A1)",
    "TP1, TP2, TP3  test points +5 V, 3V3P, GND  ·  U3  MCP1700 3.3 V (3V3P), C7 1 µF, C8 10 µF (corridor)",
]
for i, t in enumerate(comp):
    text(d, lx, 438 + i * 23, t, 15, INK, False, 'lm')

text(d, lx, 834, "Heights (enclosure floor = 0)", 22, INK, True, 'lm')
hs = [
    "posts 3 + board 1.6 = 4.6 mm",
    "ESP32 on 8.5 mm sockets: USB-C at 17.9 mm",
    "FPC board on 8.5 mm sockets: 17.7 mm",
    "MAX31865 on 3 mm sockets: 22.6 mm",
    "usable depth: 25 mm: margin 2.4 mm",
    "electrolytic C1: about 15.6 mm",
]
for i, t in enumerate(hs):
    text(d, lx, 870 + i * 28, t, 15, INK if i != 4 else (20, 110, 60), i == 4, 'lm')

text(d, lx, 1060, "Points to check on your board:", 18, (190, 40, 40), True, 'lm')
chk = [
    "the FPC ribbon runs straight to the front (about 15.5 mm), over J2; keep tall parts out of x 7 to 18;",
    "USB-C opening in the left wall (y 9 to 19 mm); mounting holes under the antenna: no copper ring;",
    "PT100 wires leave at the front above J7 / J3 / J4, at about 14 mm;",
    "Dupont housings end at the front wall (the board has a 42 x 7 tab there); cable slot in the wall;",
    "FPC board measured on photos (18.5 x 25.5, 3 mm holes): confirm with a caliper; pin order of J6, J7;",
    "J7: mark the three housings; pull out pin C3 and block hole 3 of the row C housing (key);",
    "J9 (JST XH under J3): 1.2 mm to J3, 0.6 mm to the tab edge;",
    "check its plug height against the cable of J3 (about 12 mm);",
    "Q5 is a BC327 (PNP), pin order C-B-E: not the E-B-C order of Q1 to Q4.",
]
for i, t in enumerate(chk):
    text(d, lx, 1092 + i * 26, t, 15, INK, False, 'lm')

out = base.resize((W, H), Image.LANCZOS).convert('RGB')
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'board_placement.png'))
print('ok')
