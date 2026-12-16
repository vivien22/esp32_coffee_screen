# -*- coding: utf-8 -*-
"""3D view of the carrier board in the enclosure.

Placement of 2026-12-16 (tools/board_placement.py), names after the renumbering of that day; the cover studs and the
inside height are estimates (docs/enclosure_measurements.md).
Software renderer with a per-pixel depth buffer (numpy + Pillow): no painter's-algorithm artefacts.
Axes (mm): x to the right-down, y to the left-down (towards the front), z up. The camera looks along (-1, -1, -1),
so the depth of a point is x + y + z (larger = closer to the camera).
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SS = 2
W, H = 2000, 1250
WS, HS = W * SS, H * SS
s = 7.6                       # px per mm
OX, OY = 1000, 250            # screen position of the origin (back corner of the tray at floor level)
C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))
BG = (244, 244, 240)

COL = np.empty((HS, WS, 3), np.uint8)
COL[:] = BG
DEPTH = np.full((HS, WS), -1e9, np.float32)
FID = np.zeros((HS, WS), np.int32)
_fid = [0]


def proj(x, y, z):
    """-> (u, v, depth) in supersampled pixels."""
    return ((OX + (x - y) * C30 * s) * SS, (OY + (x + y) * S30 * s - z * s) * SS, x + y + z)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def tri(a, b, c, col, fid):
    umin = int(max(0, math.floor(min(a[0], b[0], c[0]))))
    umax = int(min(WS - 1, math.ceil(max(a[0], b[0], c[0]))))
    vmin = int(max(0, math.floor(min(a[1], b[1], c[1]))))
    vmax = int(min(HS - 1, math.ceil(max(a[1], b[1], c[1]))))
    if umax < umin or vmax < vmin:
        return
    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(den) < 1e-9:
        return
    ys, xs = np.mgrid[vmin:vmax + 1, umin:umax + 1]
    xs = xs.astype(np.float32) + 0.5
    ys = ys.astype(np.float32) + 0.5
    w0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / den
    w1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / den
    w2 = 1.0 - w0 - w1
    inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
    depth = (w0 * a[2] + w1 * b[2] + w2 * c[2]).astype(np.float32)
    sub = DEPTH[vmin:vmax + 1, umin:umax + 1]
    m = inside & (depth > sub)
    sub[m] = depth[m]
    COL[vmin:vmax + 1, umin:umax + 1][m] = col
    FID[vmin:vmax + 1, umin:umax + 1][m] = fid


def quad(p0, p1, p2, p3, col, bias=0.0):
    _fid[0] += 1
    f = _fid[0]
    q = [proj(*p) for p in (p0, p1, p2, p3)]
    q = [(u, v, d + bias) for (u, v, d) in q]
    tri(q[0], q[1], q[2], col, f)
    tri(q[0], q[2], q[3], col, f)


def cuboid(x, y, z, w, dp, h, color):
    """The three faces turned towards the camera: top, +x, +y."""
    quad((x, y, z + h), (x + w, y, z + h), (x + w, y + dp, z + h), (x, y + dp, z + h), shade(color, 1.12))
    quad((x + w, y, z), (x + w, y + dp, z), (x + w, y + dp, z + h), (x + w, y, z + h), shade(color, 0.85))
    quad((x, y + dp, z), (x + w, y + dp, z), (x + w, y + dp, z + h), (x, y + dp, z + h), shade(color, 0.68))


def cyl(cx, cy, r, z, h, color, n=32):
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        mid = (a0 + a1) / 2
        f = 0.55 + 0.5 * max(0.0, math.cos(mid) * 0.55 + math.sin(mid) * 0.83)
        quad((cx + r * math.cos(a0), cy + r * math.sin(a0), z), (cx + r * math.cos(a1), cy + r * math.sin(a1), z),
             (cx + r * math.cos(a1), cy + r * math.sin(a1), z + h), (cx + r * math.cos(a0), cy + r * math.sin(a0), z + h), shade(color, f))
    _fid[0] += 1
    f = _fid[0]
    c0 = proj(cx, cy, z + h)
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        tri(c0, proj(cx + r * math.cos(a0), cy + r * math.sin(a0), z + h), proj(cx + r * math.cos(a1), cy + r * math.sin(a1), z + h), shade(color, 1.25), f)


# ---------------------------------------------------------------- dimensions (mm)
WALL = 3.0
INT_X, INT_Y = 60.0, 85.0           # interior: x across, y along (the long side)
BX, BY = INT_X + 2 * WALL, INT_Y + 2 * WALL
BASE_H = 16.0                        # height of the base half (the walls)
FLOOR = 2.0
FW = 5.0                             # the front and right walls are cut low, to see inside
PLASTIC = (58, 58, 66)

# ---------------------------------------------------------------- the base (open tray)
cuboid(WALL, WALL, 0, BX - 2 * WALL, BY - 2 * WALL, FLOOR, shade(PLASTIC, 0.95))   # floor (inside the walls: no coplanar faces)
cuboid(0, 0, 0, WALL, BY, BASE_H, PLASTIC)                              # left wall (USB-C side)
cuboid(WALL, 0, 0, BX - WALL, WALL, BASE_H, PLASTIC)                    # back wall
cuboid(WALL, BY - WALL, 0, BX - WALL, WALL, FW, PLASTIC)                 # front wall (cut low)
cuboid(BX - WALL, 0, 0, WALL, BY - WALL, FW, PLASTIC)                    # right wall (cut low)
uy0 = WALL + 8.5 + 19.9
USB_OPENING = [(WALL, uy0, 6.8), (WALL, uy0 + 10, 6.8), (WALL, uy0 + 10, 12.0), (WALL, uy0, 12.0)]   # hole in front of the XIAO USB-C
quad(*USB_OPENING, (14, 14, 18), bias=0.05)                              # opening for the USB-C cable in the left wall
for (px, py) in [(WALL, WALL), (BX - WALL - 8, WALL), (WALL, BY - WALL - 8), (BX - WALL - 8, BY - WALL - 8)]:
    cyl(px + 4, py + 4, 4, FLOOR, BASE_H - FLOOR, (46, 46, 54))          # the four big posts, 8 mm round

# ---------------------------------------------------------------- the carrier and what it holds
CX0, CY0 = WALL + 1.0, WALL + 8.5     # origin of the carrier (58 x 68)
PCB_Z = FLOOR + 4.0                   # on the small posts of 4 mm (measured 2026-12-15)
PCBT = 1.6
top = PCB_Z + PCBT
GOLD = (214, 178, 70)
BLACK = (24, 24, 28)
WHITE = (238, 236, 226)
CREAM = (225, 215, 190)

sx0 = CX0 + (58 - 45) / 2
sy0 = CY0 + (68 - 50) / 2
for (ax, ay) in [(sx0, sy0), (sx0 + 45, sy0), (sx0, sy0 + 50), (sx0 + 45, sy0 + 50)]:   # the carrier uses three (not the back right)
    cuboid(ax - 2.4, ay - 2.4, FLOOR, 4.8, 4.8, 3.0, (36, 36, 42))
cuboid(CX0, CY0, PCB_Z, 58, 68, PCBT, (22, 110, 66))
cuboid(CX0 + 8, CY0 + 68, PCB_Z, 42, 7, PCBT, (22, 110, 66))          # front tab (cable side)
cuboid(CX0 + 8, CY0 - 7, PCB_Z, 42, 7, PCBT, (22, 110, 66))           # back tab (C1, C2)

# Fourth placement (2026-12-16, tools/board_placement.py): J4 centred along the back (its ribbon leaves through the back wall), C1 right
# of it; the FPC adapter (on J1) and the MAX31865 (on J2, standard socket) side by side, the display ribbon, J3 (right angle, under the
# display ribbon) and the PT100 plug towards the front wall; the USB-C to the left wall. No right wall opening any more (the pressure
# sensor and its dividers are on the interconnect board). Names after the renumbering of 2026-12-16.
def C(x, y): return CX0 + x, CY0 + y
Y_END = CY0 + 88.0                   # end of the cables of the front wall
Y_BACK = CY0 - 22.0                  # end of the ribbon behind the back wall
TAN = (214, 190, 140)
CAPC = (200, 120, 40)
TANT = (196, 150, 40)
def res_v(x, y): cuboid(*C(x - 1.2, y - 3.15), top, 2.4, 6.3, 2.4, TAN)
def res_h(x, y, z=None): cuboid(*C(x - 3.15, y - 1.2), top if z is None else z, 6.3, 2.4, 2.4, TAN)
def cap_(x, y, w, dp, col=CAPC): cuboid(*C(x - w / 2, y - dp / 2), top, w, dp, 4.5, col)

# front opening (x 8.3 to 47): the front wall is drawn cut low, so only its place is marked, on top of the wall
FRONT_OPENING = [(CX0 + 8.3, BY - WALL, FW), (CX0 + 47.0, BY - WALL, FW), (CX0 + 47.0, BY, FW), (CX0 + 8.3, BY, FW)]
quad(*FRONT_OPENING, (14, 14, 18), bias=0.05)

# U1 XIAO ESP32-S3 Plus (21 x 17.8), soldered flat by its castellations
xx, xy = C(1.2, 16.05)
cuboid(xx, xy, top, 21.0, 17.8, 1.0, (30, 30, 40))
cuboid(xx + 7.5, xy + 2.4, top + 1.0, 12.0, 13.0, 2.2, (200, 200, 208))                 # shield
cuboid(xx - 1.4, xy + 8.9 - 4.47, top + 1.0, 7.35, 8.94, 3.2, (190, 194, 200))          # USB-C, overhangs 1.4 mm
cuboid(xx + 19.0, xy + 1.2, top + 1.0, 1.6, 1.6, 1.2, (214, 178, 70))                   # U.FL
cuboid(*C(2.1 - 1.35, 9.6 - 2.6), top, 2.7, 5.2, 2.7, (40, 40, 46))                      # D1 (1N5819, DO-41)
cap_(11.87, 12.5, 5.0, 2.5, TANT)                                                       # C7 (tantalum, XIAO 3V3)
cap_(17.47, 12.5, 5.0, 2.5)                                                             # C8
for (a, b) in ((25.8, 27.07), (25.8, 32.67), (47.2, 18.87), (10.4, 3.47)):              # C3, C4, C5, C2
    cap_(a, b, 2.5, 5.0)
cap_(55.8, 18.87, 2.5, 5.0, TANT)                                                       # C6 (tantalum, 3V3P)
for k in range(2):
    res_h(15.6, 37.3 + k * 3.0)                                                         # R4, R5 (encoder)
for k in range(7):
    res_v(25.8 + k * 3.0, 18.8)                                                         # R17, R18, R1 to R3, R20, R21
for k in range(8):
    res_v(28.9 + k * 3.0, 30.0)                                                         # R6 to R11, then R13 / R14 (level sensor)
cuboid(*C(50.8 - 1.25, 19.6 - 5.2), top, 4.4, 10.4, 19.4, (30, 30, 34))                  # U3 LD1117V33, TO-220 standing
C1X, C1Y = 49.3, 5.5
cyl(CX0 + C1X, CY0 + C1Y, 3.15, top, 11.0, (30, 40, 90))                                 # C1 220 uF, right of J4
for (tx_, ty_) in ((25.0, 50.0), (25.0, 54.0), (25.0, 58.0)):                           # TP1 to TP3
    cyl(CX0 + tx_, CY0 + ty_, 0.8, top, 1.5, (200, 200, 206), n=12)

# J4: straight 2 x 10 box header (shroud 33.0 x 8.9, 9 mm tall), centred, with its IDC plug; the ribbon goes to the back wall
J4X, J4Y = 29.0, 5.5
cuboid(*C(J4X - 16.5, J4Y - 4.45), top, 33.0, 8.9, 9.0, BLACK)
cuboid(*C(J4X - 15.2, J4Y - 3.6), top + 9.0, 30.4, 7.2, 2.6, (120, 120, 128))           # IDC plug
RIB_Z = top + 11.6
cuboid(CX0 + J4X - 12.7, Y_BACK, RIB_Z, 25.4, CY0 + J4Y + 3.6 - Y_BACK, 0.9, (176, 176, 184))
cuboid(CX0 + J4X - 12.7, Y_BACK, RIB_Z + 0.02, 1.27, CY0 + J4Y + 3.6 - Y_BACK, 0.9, (200, 40, 40))     # red wire = pin 1

# J3 (encoder): PSS 254/4W right angle, body 10.16 x 8.2 x 6.5 from 3.05 mm in front of the pins (y 59.5), mating face towards the front wall,
# under the display ribbon and partly under the FPC adapter; its plug goes in from the front
J3X, J3Y = 15.4, 59.5
cuboid(*C(J3X - 5.08, J3Y + 3.05), top, 10.16, 8.2, 6.5, WHITE)
cuboid(*C(J3X - 5.38, J3Y + 11.25), top + 0.2, 10.76, 7.85, 6.15, CREAM)                   # its plug

# FPC adapter board (19.5 x 26.5, caliper 2026-12-15) on its 2 x 4 socket J1 (8.5 mm, 0.5 mm right of the adapter's centre),
# connector towards the front wall; its screw goes through a spacer and the carrier into the enclosure post at (6.5, 59)
HDR = 8.5
PIN_PL = 2.5                         # plastic of the male header soldered under the adapter
FPC_Z = HDR + PIN_PL                 # underside of the adapter over the carrier (plain spacer 10 / 11 mm, spec)
ax0, ay0 = C(3.5, 42.0)
J1X, J1Y = 13.75, 46.75
cuboid(*C(J1X - 5.3, J1Y - 2.75), top, 10.6, 5.5, HDR, BLACK)
cuboid(*C(J1X - 5.08, J1Y - 2.54), top + HDR, 10.16, 5.08, PIN_PL, (60, 60, 66))         # plastic of the male header
cyl(CX0 + 6.5, CY0 + 59.0, 2.5, top, FPC_Z, (110, 110, 118))                             # the spacer
cuboid(ax0, ay0, top + FPC_Z, 19.5, 26.5, 1.5, (22, 130, 70))
cuboid(ax0 + 5.25, ay0 + 19.5, top + FPC_Z + 1.5, 9.0, 7.0, 2.5, WHITE)                # its FPC connector
cyl(CX0 + 6.5, CY0 + 59.0, 2.25, top + FPC_Z + 1.5, 1.6, (214, 60, 50))                  # its screw (drawn red)

# U2 MAX31865 (25.4 x 27.9) on a standard-height 1 x 8 socket J2 (8.5 mm + 2.5 mm of the module's male header: about 11 mm), header
# at the back; its terminal blocks are replaced by a right-angle JST XH 2-pin (S2B-XH-A) for the PT100, opening towards the front
MAXZ = 11.0
mx, my = C(30.0, 39.3)
cuboid(mx + 2.51, my + 1.37, top, 20.38, 2.6, 8.5, BLACK)                                 # J2 socket
cuboid(mx + 2.51, my + 1.37, top + 8.5, 20.38, 2.6, MAXZ - 8.5, (60, 60, 66))            # plastic of the male header
for k in range(4):
    res_h(42.7, 47.2 + k * 3.0)                                                         # R19, R15, R16, R12 (flat, under the module)
cyl(mx + 2.54, my + 25.4, 2.5, top, MAXZ, (226, 226, 216))                               # nylon standoff (about 11 mm)
mz = top + MAXZ
cuboid(mx, my, mz, 25.4, 27.94, 1.6, (130, 30, 40))
cuboid(mx + 9.5, my + 9.0, mz + 1.6, 6, 6, 1.2, BLACK)                                   # the chip
cyl(mx + 2.54, my + 25.4, 2.25, mz + 1.6, 1.6, (214, 60, 50))                            # its screw (drawn red)
PTX, PTY = 25.4 - 12.715, 23.6                                                          # on the module (module coordinates)
cuboid(mx + PTX - 3.7, my + PTY - 2.3, mz + 1.6, 7.4, 11.5, 6.1, WHITE)                  # JST XH 2-pin right angle
cuboid(mx + PTX - 3.1, my + PTY + 9.2, mz + 2.2, 6.2, 6.0, 4.9, CREAM)                   # its plug

# FPC ribbon: leaves the connector towards the front and runs straight out
RZ0 = top + FPC_Z + 1.5 + 1.2
cuboid(ax0 + 7.25, ay0 + 26.5, RZ0, 5.0, Y_END - (ay0 + 26.5), 0.4, (232, 160, 48))

# cover studs (on the cover, removed here): drawn as outlines further down, at their estimated places (enclosure_measurements.md)
STUDS = [(29.0, 4.5), (29.7, 64.5), (10.0, 34.0), (48.4, 34.0)]
# tip = inside height - 3 mm. 28 mm overall minus the bottom (FLOOR, 2 mm assumed) and the cover (2 mm assumed): about 24 mm inside,
# tips about 21 mm above the floor (2026-12-16 review: "28 - 3 = 25" forgot both thicknesses). Not measured.
COVER = 2.0
STUD_R, STUD_TIP, STUD_LEN = 2.0, FLOOR + (28.0 - FLOOR - COVER) - 3.0, 3.0              # diameter to measure

# ---------------------------------------------------------------- cables: small flat ribbons, 1.5 mm per wire, 1.3 mm thick
WIRE = 1.5
TH = 1.3
CABLES = []     # (number, label, connector, wires, color, end point)


def cable(label, conn, wires, color, end):
    CABLES.append((len(CABLES) + 1, label, conn, wires, color, end))


# J4: the 20-wire ribbon to the interconnect board (SSRs, buttons, ON/OFF contact, dimmer, level sensor, flows, 5 V supply), back wall
cable("ribbon to the interconnect board, back wall", "J4", 20, (176, 176, 184), (CX0 + J4X, Y_BACK, RIB_Z + 0.45))
SIZE_LABEL_RIB = len(CABLES)
# J3 (encoder): straight out of the plug to the front wall, under the display ribbon
zz, w = top + 3.0 - TH / 2, 4 * WIRE
cuboid(CX0 + J3X - w / 2, CY0 + J3Y + 19.1, zz, w, Y_END - (CY0 + J3Y + 19.1), TH, (40, 150, 70))
cable("encoder, front wall", "J3", 4, (40, 150, 70), (CX0 + J3X, Y_END, zz))
# PT100 probe: two thin wires out of the plug, straight to the front wall
DW = 0.8
zA = mz + 4.2
for (dx, colw) in ((-1.25, (205, 35, 35)), (1.25, (235, 235, 235))):
    cuboid(mx + PTX + dx - DW / 2, my + PTY + 15.2, zA, DW, Y_END - (my + PTY + 15.2), DW, colw)
cable("PT100 probe, front wall", "MAX31865", 2, (235, 235, 235), (mx + PTX, Y_END, zA))
SIZE_LABEL = {len(CABLES): "2 very thin wires, 0.8 mm", SIZE_LABEL_RIB: "20 wires 28 AWG, 25.4 mm, keyed IDC plug"}
RIBBON_NUMBER = len(CABLES) + 1

# ---------------------------------------------------------------- outlines (edges between different faces)
edge = np.zeros((HS, WS), bool)
edge[:, 1:] |= FID[:, 1:] != FID[:, :-1]
edge[1:, :] |= FID[1:, :] != FID[:-1, :]
e2 = edge.copy()
e2[:, :-1] |= edge[:, 1:]
e2[:-1, :] |= edge[1:, :]
COL[e2] = (22, 22, 26)

# ---------------------------------------------------------------- compose: image, overlays
im = Image.fromarray(COL)
d = ImageDraw.Draw(im)


def F(sz, b=False):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('arialbd' if b else 'arial'), int(sz * SS))


def P2(x, y, z):
    u, v, _ = proj(x, y, z)
    return u, v


def text(x, y, t, size=18, color=(30, 30, 36), bold=False, anchor='lm'):
    d.text((x * SS, y * SS), t, font=F(size, bold), fill=color, anchor=anchor)


d.line([P2(*p) for p in USB_OPENING] + [P2(*USB_OPENING[0])], fill=(230, 230, 235), width=2 * SS)
d.line([P2(*p) for p in FRONT_OPENING] + [P2(*FRONT_OPENING[0])], fill=(230, 230, 235), width=2 * SS)

# cover studs: outlines only (the cover is removed), dashed red
def stud_outline(cx, cy):
    for z in (STUD_TIP, STUD_TIP + STUD_LEN):
        pts = [P2(CX0 + cx + STUD_R * math.cos(2 * math.pi * k / 40), CY0 + cy + STUD_R * math.sin(2 * math.pi * k / 40), z) for k in range(41)]
        for k in range(0, 40, 2):
            d.line([pts[k], pts[k + 1]], fill=(200, 40, 40), width=2 * SS)
    for a in (math.radians(135), math.radians(-45)):                     # the two silhouette lines of the cylinder
        p0 = P2(CX0 + cx + STUD_R * math.cos(a), CY0 + cy + STUD_R * math.sin(a), STUD_TIP)
        p1 = P2(CX0 + cx + STUD_R * math.cos(a), CY0 + cy + STUD_R * math.sin(a), STUD_TIP + STUD_LEN)
        d.line([p0, p1], fill=(200, 40, 40), width=2 * SS)
    # dashed drop line from the tip down to the board, and a cross where it falls: shows the place under the stud
    t0, t1 = P2(CX0 + cx, CY0 + cy, STUD_TIP), P2(CX0 + cx, CY0 + cy, top)
    for k in range(0, 24, 2):
        d.line([(t0[0] + (t1[0] - t0[0]) * k / 24, t0[1] + (t1[1] - t0[1]) * k / 24),
                (t0[0] + (t1[0] - t0[0]) * (k + 1) / 24, t0[1] + (t1[1] - t0[1]) * (k + 1) / 24)], fill=(200, 40, 40), width=SS)
    for (dx, dy) in ((1.5, 0), (0, 1.5)):
        d.line([P2(CX0 + cx - dx, CY0 + cy - dy, top), P2(CX0 + cx + dx, CY0 + cy + dy, top)], fill=(200, 40, 40), width=2 * SS)
for (cx, cy) in STUDS:
    stud_outline(cx, cy)

text(W / 2, 40, "Enclosure view, branch xiao: the carrier board with its connectors (the display is remote)", 30, bold=True, anchor='mm')
text(W / 2, 80, "Enclosure base, cover removed. Scaled concept drawing following the placement of 2026-12-16 (tools/board_placement.py): not a board layout.", 20, (110, 110, 116), anchor='mm')


def pl(x, y, z, tx, ty, t, color=(20, 20, 26)):
    px, py = P2(x, y, z)
    d.line([(px, py), (tx * SS, ty * SS)], fill=color, width=2 * SS)
    d.ellipse([px - 4 * SS, py - 4 * SS, px + 4 * SS, py + 4 * SS], fill=color)
    text(tx + (10 if tx >= px / SS else -10), ty, t, 17, color, True, 'lm' if tx >= px / SS else 'rm')


pl(xx - 1.0, xy + 8.9, top + 2.6, 330, 230, "USB-C: hole in the left wall")
pl(xx + 12, xy + 9, top + 3.2, 330, 300, "U1 XIAO ESP32-S3 Plus, soldered flat")
pl(ax0 + 5, ay0 + 8, top + FPC_Z + 1.6, 330, 400, "FPC adapter on J1 (8.5 + 2.5 mm)")
pl(CX0 + 6.5, CY0 + 59.0, top + FPC_Z + 3.2, 330, 470, "its screw, into the post")
pl(CX0 + J3X - 4, CY0 + J3Y + 7, top + 6.5, 330, 570, "J3 encoder, right angle")
pl(*FRONT_OPENING[0][:2], FW, 330, 660, "front opening x 8.3 to 47")
pl(CX0 + J4X + 14, CY0 + J4Y, top + 11.6, 1560, 190, "J4: 2 x 10 ribbon header, centred")
pl(CX0 + C1X, CY0 + C1Y, top + 11.0, 1560, 250, "C1 220 µF, right of J4")
pl(CX0 + 48.4, CY0 + 34.0 + STUD_R, STUD_TIP, 1560, 330, "cover studs (outline, estimated places)", (200, 40, 40))
pl(mx + 21, my + 14, mz + 1.6, 1560, 440, "U2 MAX31865 on J2 (about 11 mm)")
pl(mx + PTX + 3.7, my + PTY + 4, mz + 7.7, 1560, 510, "PT100: JST XH right angle")
pl(BX - WALL - 4, BY - WALL - 4, BASE_H, 1560, 640, "8 mm round corner posts")

# numbered tags at the cable ends
ends = [(n, end, col) for (n, lab, conn, wires, col, end) in CABLES]
ends.append((RIBBON_NUMBER, (ax0 + 9.25, Y_END, RZ0), (232, 160, 48)))
for (n, p, col) in ends:
    u, v = P2(*p)
    if p[1] == Y_END: ux, uy = -C30, S30               # towards the front
    else: ux, uy = C30, -S30                           # towards the back
    cx, cy = u + ux * 40 * SS, v + uy * 40 * SS
    d.line([(u, v), (cx, cy)], fill=(40, 40, 46), width=2 * SS)
    d.ellipse([cx - 11 * SS, cy - 11 * SS, cx + 11 * SS, cy + 11 * SS], fill=col, outline=(30, 30, 34), width=2 * SS)
    d.text((cx, cy), str(n), font=F(15, True), fill=(20, 20, 24) if sum(col) > 400 else (255, 255, 255), anchor='mm')

# cable legend
text(560, 955, "Cables: the 20-wire ribbon (J4) and small flat ribbons, 1.5 mm per wire", 20, (30, 30, 36), True)
entries = [(n, "%s  %s  (%s)" % (conn, lab, SIZE_LABEL.get(n, "%d wires, %.1f mm" % (wires, wires * WIRE))), col) for (n, lab, conn, wires, col, end) in CABLES] + [(RIBBON_NUMBER, "J1 / FPC adapter  display FPC ribbon, front wall (5 mm)", (232, 160, 48))]
per_col = 7
for i, (n, lab, col) in enumerate(entries):
    cx = 580 + (i // per_col) * 560
    cy = 995 + (i % per_col) * 31
    d.ellipse([(cx - 11) * SS, (cy - 11) * SS, (cx + 11) * SS, (cy + 11) * SS], fill=col, outline=(30, 30, 34), width=2 * SS)
    d.text((cx * SS, cy * SS), str(n), font=F(14, True), fill=(20, 20, 24) if sum(col) > 400 else (255, 255, 255), anchor='mm')
    text(cx + 22, cy, lab, 18, (30, 30, 36))

# the stack of heights (above the enclosure floor; estimates, see enclosure_measurements.md)
text(1560, 730, "Heights above the floor (estimates)", 22, (30, 30, 36), True)
hs = [
    ("posts 4 + board 1.6 = 5.6 mm", (60, 60, 66), False),
    ("XIAO flat: about 8 mm at the USB-C", (60, 60, 66), False),
    ("C1: about 16.6 mm", (60, 60, 66), False),
    ("J4 plug and ribbon: about 17.6 to 19 mm", (60, 60, 66), False),
    ("FPC board on J1: about 18 to 20.5 mm", (60, 60, 66), False),
    ("PT100 plug on the MAX31865: about 24.3 mm", (60, 60, 66), False),
    ("U3 (TO-220 standing): about 25 mm", (60, 60, 66), False),
    ("cover stud tips: inside height - 3, about 21 mm", (200, 40, 40), False),
    ("Inside height: TO MEASURE", (200, 40, 40), True),
    ("(about 24 mm if bottom and cover are", (200, 40, 40), False),
    ("2 mm each: U3 and PT100 plug above it)", (200, 40, 40), False),
]
for i, (t, c, b) in enumerate(hs):
    text(1560, 766 + i * 26, t, 18, c, b)

im = im.resize((W, H), Image.LANCZOS)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'enclosure_overview.png'))
print('ok')
