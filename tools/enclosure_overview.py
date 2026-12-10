# -*- coding: utf-8 -*-
"""3D view of the carrier board in the enclosure.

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
uy0 = WALL + 8.5 + 17.0
USB_OPENING = [(WALL, uy0, 6.8), (WALL, uy0 + 10, 6.8), (WALL, uy0 + 10, 12.0), (WALL, uy0, 12.0)]   # hole in front of the XIAO USB-C
quad(*USB_OPENING, (14, 14, 18), bias=0.05)                              # opening for the USB-C cable in the left wall
for (px, py) in [(WALL, WALL), (BX - WALL - 8, WALL), (WALL, BY - WALL - 8), (BX - WALL - 8, BY - WALL - 8)]:
    cyl(px + 4, py + 4, 4, FLOOR, BASE_H - FLOOR, (46, 46, 54))          # the four big posts, 8 mm round

# ---------------------------------------------------------------- the carrier and what it holds
CX0, CY0 = WALL + 1.0, WALL + 8.5     # origin of the carrier (58 x 68)
PCB_Z = FLOOR + 3.0                   # on the four small standoffs of 3 mm
PCBT = 1.6
top = PCB_Z + PCBT
GOLD = (214, 178, 70)
BLACK = (24, 24, 28)
WHITE = (238, 236, 226)
CREAM = (225, 215, 190)

sx0 = CX0 + (58 - 45) / 2
sy0 = CY0 + (68 - 50) / 2
for (ax, ay) in [(sx0, sy0), (sx0 + 45, sy0), (sx0, sy0 + 50), (sx0 + 45, sy0 + 50)]:
    cuboid(ax - 2.4, ay - 2.4, FLOOR, 4.8, 4.8, 3.0, (36, 36, 42))
cuboid(CX0, CY0, PCB_Z, 58, 68, PCBT, (22, 110, 66))
cuboid(CX0 + 8, CY0 + 68, PCB_Z, 42, 7, PCBT, (22, 110, 66))          # front tab (cable side)
cuboid(CX0 + 8, CY0 - 7, PCB_Z, 42, 7, PCBT, (22, 110, 66))           # back tab (C1, C2)

# Branch xiao (2026-12-10): XIAO ESP32-S3 Plus soldered flat (USB-C to the left wall), FPC adapter and MAX31865 turned towards the
# RIGHT wall, all the cables leave through a slot in the right wall. Option B of the interconnect board (2026-12-10): the AW9523,
# the SSR stages, the buttons, the dimmer and the water level sensor are reached through the 20-wire ribbon on J12.
def C(x, y): return CX0 + x, CY0 + y
X_END = CX0 + 70.0                   # the cables leave through the right wall (x 59 on the carrier) and stop here

# XIAO ESP32-S3 Plus (21 x 17.8), soldered flat by its castellations
xx, xy = C(1.2, 13.0)
cuboid(xx, xy, top, 21.0, 17.8, 1.0, (30, 30, 40))
cuboid(xx + 7.5, xy + 2.4, top + 1.0, 12.0, 13.0, 2.2, (200, 200, 208))                 # shield
cuboid(xx - 1.4, xy + 8.9 - 4.47, top + 1.0, 7.35, 8.94, 3.2, (190, 194, 200))          # USB-C, overhangs 1.4 mm
cuboid(xx + 19.0, xy + 1.2, top + 1.0, 1.6, 1.6, 1.2, (214, 178, 70))                   # U.FL
# D2 (1N5819) flat along the left edge, behind the XIAO
cuboid(CX0 + 1.8 - 1.3, CY0 + 2.3, top, 2.6, 6.0, 2.6, (40, 40, 46))
# C5 / C6, R19, R20, R23, R24 (left area), C1 / C2, test points
for xc in (4.08, 6.62):
    cuboid(CX0 + xc - 0.8, CY0 + 34.1, top, 1.6, 1.6, 4.0, (200, 120, 40))
for k in range(4):
    cuboid(CX0 + 6.1 - 2.5, CY0 + 39.0 + k * 2.7 - 1.2, top, 5.0, 2.4, 2.4, (214, 190, 140))
cyl(CX0 + 6.0, CY0 + 52.0, 3.15, top, 11.5, (30, 40, 90))                                  # C1 470 uF
cuboid(CX0 + 0.9, CY0 + 55.6, top, 1.4, 2.0, 4.2, (200, 120, 40))                         # C2
# U3 (MCP1700) with C7 / C8, on the front tab at the left
cyl(CX0 + 12.3, CY0 + 72.0, 2.1, top + 2.6, 4.6, (30, 30, 34))
for xc in (9.2, 15.6):
    cuboid(CX0 + xc - 0.7, CY0 + 69.8, top, 1.4, 1.8, 5.0, (200, 120, 40))

# back tab: R4, R8 standing and Q4 (optional backlight stage); behind the XIAO: R1 to R3 (SSR command series resistors) and R9, R10
# (encoder series). The AW9523 and the SSR transistors are on the interconnect board since 2026-12-10 (option B).
cyl(CX0 + 44.5, CY0 - 2.6, 2.1, top, 5.0, (30, 30, 34))
for rx in (37.0, 39.4):
    cuboid(*C(rx - 1.2, -5.3), top, 2.4, 5.6, 2.4, (214, 190, 140))
for rx in (22.0, 24.4, 26.8, 30.2, 32.6):
    cuboid(*C(rx - 1.2, 3.7), top, 2.4, 5.6, 2.4, (214, 190, 140))

# J12: straight 2 x 10 box header (shroud 8.9 x 33.0, 9 mm tall) with its IDC plug; the ribbon leaves it flat to the right wall
J12X, J12Y = 44.0, 21.1
cuboid(*C(J12X - 4.45, J12Y - 16.5), top, 8.9, 33.0, 9.0, BLACK)
cuboid(*C(J12X - 3.6, J12Y - 15.2), top + 9.0, 7.2, 30.4, 2.6, (120, 120, 128))           # IDC plug (top about 12 mm over the board)
RIB_Z = top + 11.6
cuboid(*C(J12X + 3.6, J12Y - 12.7), RIB_Z, X_END - (CX0 + J12X + 3.6), 25.4, 0.9, (176, 176, 184))
cuboid(*C(J12X + 3.6, J12Y - 12.7), RIB_Z + 0.02, X_END - (CX0 + J12X + 3.6), 1.27, 0.9, (200, 40, 40))   # red wire = pin 1
cuboid(*C(J12X - 3.6, J12Y - 12.7), top + 11.6, 7.2, 25.4, 0.9, (176, 176, 184))         # ribbon over the plug

# JST XH vertical headers with their plugs: J11 (4-pin) and J3 on the back tab, pins along x; J4 and J9 turned 90 degrees
# at the right edge (pins along y), between the display ribbon and the front-right screw
XH = [(27.5, -3.5, 12.4), (14.0, -3.5, 9.9)]
for (hx, hy, hw) in XH:
    cuboid(*C(hx - hw / 2, hy - 2.9), top, hw, 5.8, 5.8, WHITE)
    cuboid(*C(hx - hw / 2 + 0.3, hy - 2.6), top + 5.8, hw - 0.6, 5.2, 6.0, CREAM)
XHV = [(49.1, 49.95), (54.9, 49.95)]
for (hx, hy) in XHV:
    cuboid(*C(hx - 2.9, hy - 4.95), top, 5.8, 9.9, 5.8, WHITE)
    cuboid(*C(hx - 2.6, hy - 4.65), top + 5.8, 5.2, 9.3, 6.0, CREAM)
# right of the XIAO: R25, R26 flat
for (rx, ry) in ((30.0, 18.0), (30.0, 21.5)):
    cuboid(*C(rx - 2.5, ry - 1.2), top, 5.0, 2.4, 2.4, (214, 190, 140))

# FPC adapter board (25.5 x 18.5, measured) on its 2 x 4 socket J5 (8.5 mm), connector towards the right wall
HDR = 8.5
cuboid(*C(15.3 - 1.27, 37.44 - 1.27), top, 5.08, 10.16, HDR, BLACK)
ax0, ay0 = C(12.0, 32.0)
cuboid(ax0, ay0, top + HDR, 25.5, 18.5, 1.6, (22, 130, 70))
cuboid(ax0 + 19.5, ay0 + 3.75, top + HDR + 1.6, 5.5, 11.0, 2.6, WHITE)                  # its FPC connector
cuboid(*C(28.3 - 1.75, 47.8 - 1.75), top, 3.5, 3.5, HDR, (110, 110, 118))               # one M2.5 nylon standoff
for k in range(6):
    cuboid(*C((23.9 if k < 3 else 33.9) - 2.5, 34.6 + (k % 3) * 2.7 - 1.2), top, 5.0, 2.4, 2.4, (214, 190, 140))

# MAX31865 (27.9 x 25.4) on its low 1 x 8 socket (3 mm): header on the left, PT100 terminal block on the right
mx, my = C(17.1, 50.6)
cuboid(*C(19.9 - 1.25, 54.41 - 1.27), top, 2.5, 20.32, 3.0, BLACK)
for k in range(3):
    cuboid(*C(28.6 - 2.5, 59.8 + k * 2.7 - 1.2), top, 5.0, 2.4, 2.4, (214, 190, 140))      # flat resistors under it (R33, R21, R22)
cuboid(mx, my, top + 3.0, 27.9, 25.4, 1.6, (130, 30, 40))
cuboid(mx + 21.0, my + 4.2, top + 3.0 + 1.6, 7.0, 17.0, 10.4, (46, 120, 190))           # PT100 terminal block
cuboid(mx + 10.0, my + 9.4, top + 3.0 + 1.6, 7, 7, 1.6, BLACK)                           # the chip
cuboid(*C(42.46 - 1.75, 51.87 - 1.75), top, 3.5, 3.5, 3.0, (110, 110, 118))             # one M2.5 nylon standoff

# FPC ribbon: leaves the connector towards the right and runs straight out
RZ0 = top + HDR + 1.6 + 1.2
cuboid(ax0 + 25.0, ay0 + 6.75, RZ0, X_END - (ax0 + 25.0), 5.0, 0.4, (232, 160, 48))

# ---------------------------------------------------------------- cables: small flat ribbons, 1.5 mm per wire, 1.3 mm thick
WIRE = 1.5
TH = 1.3
CABLES = []     # (number, label, connector, wires, color, end point)


def cable(label, conn, wires, color, end):
    CABLES.append((len(CABLES) + 1, label, conn, wires, color, end))


def run_xr(yc, x0, zc, wires, color):
    """Ribbon running along +x to the right wall, width along y (horizontal housings)."""
    w = wires * WIRE
    cuboid(x0, yc - w / 2, zc - TH / 2, X_END - x0, w, TH, color)


def riser(xc, yc, z0, z1, wires, color):
    """Vertical piece leaving a JST XH plug (pins along x): width along x."""
    w = wires * WIRE
    cuboid(xc - w / 2, yc - TH / 2, z0, w, TH, z1 - z0, color)


# J12: the 20-wire ribbon to the interconnect board (SSRs, buttons, ON/OFF contact, dimmer, water level, 5 V supply)
cable("ribbon to the interconnect board", "J12", 20, (176, 176, 184), (X_END, CY0 + J12Y, RIB_Z + 0.45))
SIZE_LABEL_RIB = len(CABLES)
# JST XH: up from the plugs on the back tab, forward past the back-right post (it ends at y -0.5), then along the back of the board
# to the right wall (slot from y 0), over the screw at (51.5, 9) and the J12 shroud. J11 at 14.5 mm, J3 at 16.5 mm (it crosses J11).
for (hx, hy, hw), (lab, conn, wires, col), (zz, yw) in zip(XH, [("encoder", "J11", 4, (40, 150, 70)), ("flow sensor In", "J3", 3, (20, 150, 150))],
                                                        [(top + 14.5, 4.0), (top + 16.5, 1.5)]):
    w = wires * WIRE
    riser(CX0 + hx, CY0 + hy, top + 11.8, zz, wires, col)
    cuboid(CX0 + hx - w / 2, CY0 + hy - TH / 2, zz, w, (yw - hy) + w / 2, TH, col)                    # forward, along y
    cuboid(CX0 + hx - w / 2, CY0 + yw - w / 2, zz, X_END - (CX0 + hx - w / 2), w, TH, col)           # to the right wall
    cable(lab, conn, wires, col, (X_END, CY0 + yw, zz))
for (hx, hy), (lab, conn, wires, col) in zip(XHV, [("flow sensor Out", "J4", 3, (90, 80, 190)), ("pressure sensor", "J9", 3, (200, 120, 40))]):
    w = wires * WIRE
    zc = top + (14.5 if conn == "J4" else 12.4)      # J4 runs over the plug of J9
    cuboid(CX0 + hx - TH / 2, CY0 + hy - w / 2, top + 11.8, TH, w, zc - (top + 11.8), col)        # riser, width along y
    cuboid(CX0 + hx - TH / 2, CY0 + hy - w / 2, zc, X_END - (CX0 + hx - TH / 2), w, TH, col)
    cable(lab, conn, wires, col, (X_END, CY0 + hy, zc))
# PT100 probe: two thin wires out of the right face of the terminal block, up, then to the right wall
DW = 0.8
zA, zB = top + 8.8, top + 16.5
xR = CX0 + 50.5
PT_WIRES = [(CY0 + 63.3 - 1.75, (205, 35, 35)), (CY0 + 63.3 + 1.75, (235, 235, 235))]
for (yw, colw) in PT_WIRES:
    cuboid(mx + 27.9, yw - DW / 2, zA - DW / 2, xR - (mx + 27.9), DW, DW, colw)
    cuboid(xR - DW / 2, yw - DW / 2, zA - DW / 2, DW, DW, zB - zA + DW, colw)
    cuboid(xR - DW / 2, yw - DW / 2, zB - DW / 2, X_END - (xR - DW / 2), DW, DW, colw)
cable("PT100 probe", "MAX31865", 2, (235, 235, 235), (X_END, CY0 + 63.3, zB))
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
text(W / 2, 40, "Enclosure view, branch xiao: the carrier board with its connectors (the display is remote)", 30, bold=True, anchor='mm')
text(W / 2, 80, "Enclosure base, lid removed. Scaled concept drawing following the placement plan: not a board layout.", 20, (110, 110, 116), anchor='mm')


def pl(x, y, z, tx, ty, t, color=(20, 20, 26)):
    px, py = P2(x, y, z)
    d.line([(px, py), (tx * SS, ty * SS)], fill=color, width=2 * SS)
    d.ellipse([px - 4 * SS, py - 4 * SS, px + 4 * SS, py + 4 * SS], fill=color)
    text(tx + (10 if tx >= px / SS else -10), ty, t, 17, color, True, 'lm' if tx >= px / SS else 'rm')


pl(xx + 12, xy + 9, top + 3.2, 330, 330, "XIAO ESP32-S3 Plus, soldered flat")
pl(xx - 1.0, xy + 8.9, top + 2.6, 330, 250, "USB-C: hole in the left wall")
pl(CX0 + J12X - 2, CY0 + J12Y - 14, top + 11.6, 330, 170, "J12: 2 x 10 ribbon header")
pl(mx + 12, my + 8, top + 4.6, 330, 640, "MAX31865 (PT100 to the right)")
pl(ax0 + 9.25, ay0 + 10, top + HDR + 1.6, 330, 430, "your FPC adapter board (on sockets)")
pl(ax0 + 22, ay0 + 9, top + HDR + 4.2, 330, 520, "FPC connector, ribbon to the right")
pl(BX - WALL - 4, BY - WALL - 4, BASE_H, 1560, 760 - 240, "8 mm round corner posts")
pl(BX - 1.5, CY0 + 40, FW, 1560, 640 - 240, "slot to cut in the right wall (cables)")

# numbered tags at the cable ends, staggered so that they do not overlap
ends = []
for (n, lab, conn, wires, col, end) in CABLES:
    ends.append((n, end, col))
ends.append((RIBBON_NUMBER, (X_END, ay0 + 9.25, RZ0), (232, 160, 48)))
order = sorted(ends, key=lambda e: e[1][1])
for rank, (n, p, col) in enumerate(order):
    u, v = P2(*p)
    off = (rank % 4) * 30 + (45 if n in SIZE_LABEL else 0)     # the PT100 tag further out: it fell on the tag of J9
    tx, ty = u - 0.866 * off * 0 + (-0.866) * (14 + off) * 1.0 * 0, v
    # direction of the cables on screen (towards +x): (+C30, +S30)
    ux, uy = C30, S30
    cx, cy = u + ux * (30 + off * SS), v + uy * (30 + off * SS)
    d.line([(u, v), (cx, cy)], fill=(40, 40, 46), width=2 * SS)
    d.ellipse([cx - 11 * SS, cy - 11 * SS, cx + 11 * SS, cy + 11 * SS], fill=col, outline=(30, 30, 34), width=2 * SS)
    d.text((cx, cy), str(n), font=F(15, True), fill=(20, 20, 24) if sum(col) > 400 else (255, 255, 255), anchor='mm')

# cable legend
text(560, 955, "Cables: the 20-wire ribbon (J12) and small flat ribbons, 1.5 mm per wire (all leave through the right wall)", 20, (30, 30, 36), True)
entries = [(n, "%s  %s  (%s)" % (conn, lab, SIZE_LABEL.get(n, "%d wires, %.1f mm" % (wires, wires * WIRE))), col) for (n, lab, conn, wires, col, end) in CABLES] + [(RIBBON_NUMBER, "J5  display FPC ribbon (5 mm)", (232, 160, 48))]
per_col = 7
for i, (n, lab, col) in enumerate(entries):
    cx = 580 + (i // per_col) * 560
    cy = 995 + (i % per_col) * 31
    d.ellipse([(cx - 11) * SS, (cy - 11) * SS, (cx + 11) * SS, (cy + 11) * SS], fill=col, outline=(30, 30, 34), width=2 * SS)
    d.text((cx * SS, cy * SS), str(n), font=F(14, True), fill=(20, 20, 24) if sum(col) > 400 else (255, 255, 255), anchor='mm')
    text(cx + 22, cy, lab, 18, (30, 30, 36))

# the stack of heights
text(1560, 760, "Usable height: 25 mm", 22, (30, 30, 36), True)
text(1560, 796, "posts 3 + board 1.6 = 4.6 mm", 18, (60, 60, 66))
text(1560, 822, "XIAO flat: USB-C centre at about 9 mm", 18, (60, 60, 66))
text(1560, 848, "FPC board 17.7 mm, J12 plug about 17 mm", 18, (60, 60, 66))
text(1560, 874, "MAX31865 (3 sockets): 22.6 mm, margin 2.4 mm", 18, (20, 110, 60), True)
text(1560, 910, "Electrolytic C1: about 15 mm", 18, (60, 60, 66))

im = im.resize((W, H), Image.LANCZOS)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'enclosure_overview.png'))
print('ok')
