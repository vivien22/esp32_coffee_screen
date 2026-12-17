# -*- coding: utf-8 -*-
"""Writes the footprints of coffee.pretty, shared by the carrier and the interconnect boards (2026-12-17, KiCad step 2).

Run with any Python 3:  python make_footprints.py
Dimensions come from tools/board_placement.py and tools/interconnect_placement.py (they prevail) and docs/decisions.md:
  PSS254_4W_1x04_P2.54mm_Horizontal  J3, J9: PSS 254/4W right angle. Pads 1.8 mm, drill 1.0 mm; from the pin row: body 3.05 to
                                     11.25 mm, pin tips 12.65 mm, 10.16 mm wide (drawing of the equivalent XKB X9254WR-04,
                                     NOT checked on the part).
  PSS254_4G_1x04_P2.54mm_Vertical    J10, J11: PSS 254/4G straight. Drill 1.1 mm, outline 10.2 x 6.0 mm (decisions.md, 2026-12-17;
                                     the KiCad Molex_KK-254_AE-6410-04A has drill 1.19 and a 10.16 x 5.8 outline). Friction ramp
                                     side not known: the outline is centred on the row (not checked on the part).
  TO-220-3_Vertical_Drill1.2         U3 LD1117V33: KiCad TO-220-3_Vertical with drill 1.2 mm (legs up to 0.88 x 0.70, ST DocID2572).
  C_Disc_D5.0mm_W2.5mm_P5.08mm       C5 (1 uF, 5 mm leads kept straight): 5.08 mm pitch, pads 1.6 / 0.8.
  CP_Tantal_W5.0mm_T2.5mm_P2.50mm    C6, C7, C13: dipped tantalum, body 5.0 x 2.5 mm as in the scripts (size NOT checked), pad 1 = +
                                     (square, "+" on the silkscreen).
  TestPoint_THTPad_D1.6mm_Drill1.0mm TP1 to TP3: ring 1.6, drill 1.0 (board_placement.py).
"""
import os, re, uuid

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "coffee.pretty")
os.makedirs(OUT, exist_ok=True)

def u(): return '(uuid "%s")' % uuid.uuid4()
def f(v): return ("%.4f" % v).rstrip("0").rstrip(".")

def line(x0, y0, x1, y1, layer, w):
    return '\t(fp_line (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (layer "%s") %s)\n' % (f(x0), f(y0), f(x1), f(y1), f(w), layer, u())

def rect(x0, y0, x1, y1, layer, w):
    return '\t(fp_rect (start %s %s) (end %s %s) (stroke (width %s) (type solid)) (fill no) (layer "%s") %s)\n' % (f(x0), f(y0), f(x1), f(y1), f(w), layer, u())

def text(kind, s, x, y, layer, size=1.0, hide=False):
    return ('\t(property "%s" "%s" (at %s %s 0) (layer "%s")%s %s (effects (font (size %s %s) (thickness %s))))\n'
            % (kind, s, f(x), f(y), layer, " (hide yes)" if hide else "", u(), f(size), f(size), f(size * 0.15)))

def pad(num, x, y, shape, sx, sy, drill):
    return ('\t(pad "%s" thru_hole %s (at %s %s) (size %s %s) (drill %s) (layers "*.Cu" "*.Mask") (remove_unused_layers no) %s)\n'
            % (num, shape, f(x), f(y), f(sx), f(sy), f(drill), u()))

def plus(cx, cy, s=0.8, layer="F.SilkS"):
    return line(cx - s / 2, cy, cx + s / 2, cy, layer, 0.15) + line(cx, cy - s / 2, cx, cy + s / 2, layer, 0.15)

def write(name, descr, body, ref_xy, val_xy, model=None):
    s = '(footprint "%s"\n\t(version 20260206)\n\t(generator "coffee_make_footprints")\n\t(layer "F.Cu")\n\t(descr "%s")\n' % (name, descr)
    s += text("Reference", "REF**", ref_xy[0], ref_xy[1], "F.SilkS")
    s += text("Value", name, val_xy[0], val_xy[1], "F.Fab")
    s += '\t(attr through_hole)\n' + body
    if model:
        s += '\t(model "%s" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))\n' % model
    s += ")\n"
    path = os.path.join(OUT, name + ".kicad_mod")
    strip = lambda t: re.sub(r'\(uuid "[^"]*"\)', "", t)
    if os.path.exists(path) and strip(open(path, encoding="utf-8").read()) == strip(s):
        print("unchanged", name)                  # only the uuids would differ: keep the file as it is
        return
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    print("written", name)

M3D = "${KICAD10_3DMODEL_DIR}/"

# ---------------------------------------------------------------- PSS 254/4W, right angle: pins along +x, mating face towards +y
b = ""
for i in range(4):
    b += pad(str(i + 1), i * 2.54, 0, "rect" if i == 0 else "circle", 1.8, 1.8, 1.0)
x0, x1 = 3.81 - 5.08, 3.81 + 5.08
b += rect(x0, 3.05, x1, 11.25, "F.Fab", 0.1)                       # moulded body
for i in range(4):
    b += line(i * 2.54, 11.25, i * 2.54, 12.65, "F.Fab", 0.1)       # pin tips
b += line(x0, 0.0, x0, 3.05, "F.Fab", 0.1) + line(x1, 0.0, x1, 3.05, "F.Fab", 0.1)
b += rect(x0 - 0.12, 3.05, x1 + 0.12, 11.25, "F.SilkS", 0.12)      # body outline (the pads stay clear of it)
b += line(x0 - 0.12, 6.25, x1 + 0.12, 6.25, "F.SilkS", 0.12)       # mating face mark, as in the placement scripts
b += line(-1.25, -1.3, 1.25, -1.3, "F.SilkS", 0.12)                 # pin 1 mark behind pad 1
b += rect(x0 - 0.25, -1.15, x1 + 0.25, 12.9, "F.CrtYd", 0.05)
write("PSS254_4W_1x04_P2.54mm_Horizontal",
      "PSS 254/4W (Reichelt), KK 254 type right angle, 4 pins, pitch 2.54 mm, drill 1.0 mm. Body 3.05 to 11.25 mm in front of the pin row, "
      "pin tips 12.65 mm, 10.16 mm wide, from the drawing of the equivalent XKB X9254WR-04: NOT checked on the part",
      b, (3.81, -2.4), (3.81, 14.0))

# ---------------------------------------------------------------- PSS 254/4G, straight
b = ""
for i in range(4):
    b += pad(str(i + 1), i * 2.54, 0, "rect" if i == 0 else "oval", 1.8, 2.2, 1.1)
x0, x1, y0, y1 = 3.81 - 5.1, 3.81 + 5.1, -3.0, 3.0
b += rect(x0, y0, x1, y1, "F.Fab", 0.1)
b += rect(x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, "F.SilkS", 0.12)
b += line(-1.3, y1 + 0.5, 1.3, y1 + 0.5, "F.SilkS", 0.12)          # pin 1 mark
b += rect(x0 - 0.25, y0 - 0.25, x1 + 0.25, y1 + 0.75, "F.CrtYd", 0.05)
write("PSS254_4G_1x04_P2.54mm_Vertical",
      "PSS 254/4G (Reichelt), KK 254 type straight, 4 pins, pitch 2.54 mm, drill 1.1 mm, outline 10.2 x 6.0 mm centred on the row "
      "(decisions.md 2026-12-17): NOT checked on the part", b, (3.81, -4.0), (3.81, 4.8),
      M3D + "Connector_Molex.3dshapes/Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical.step")

# ---------------------------------------------------------------- TO-220 standing, drill 1.2 (KiCad TO-220-3_Vertical otherwise)
b = ""
for i in range(3):
    b += pad(str(i + 1), i * 2.54, 0, "rect" if i == 0 else "oval", 1.905, 2.2, 1.2)
b += rect(-2.46, -3.15, 7.54, 1.25, "F.Fab", 0.1) + line(-2.46, -1.88, 7.54, -1.88, "F.Fab", 0.1)
b += rect(-2.58, -3.27, 7.66, 1.37, "F.SilkS", 0.12) + line(-2.58, -1.88, 7.66, -1.88, "F.SilkS", 0.12)   # the tab side (-y)
b += rect(-2.71, -3.4, 7.79, 1.5, "F.CrtYd", 0.05)
write("TO-220-3_Vertical_Drill1.2",
      "TO-220-3 standing (KiCad TO-220-3_Vertical) with 1.2 mm holes for the LD1117V33 legs (up to 0.88 x 0.70 mm, ST DocID2572); "
      "tab on the -y side", b, (2.54, -4.3), (2.54, 2.5), M3D + "Package_TO_SOT_THT.3dshapes/TO-220-3_Vertical.step")

# ---------------------------------------------------------------- ceramic disc at 5.08 mm
b = pad("1", 0, 0, "circle", 1.6, 1.6, 0.8) + pad("2", 5.08, 0, "circle", 1.6, 1.6, 0.8)
b += rect(0.04, -1.25, 5.04, 1.25, "F.Fab", 0.1)
b += line(0.94, -1.37, 4.14, -1.37, "F.SilkS", 0.12) + line(0.94, 1.37, 4.14, 1.37, "F.SilkS", 0.12)
b += rect(-0.85, -1.5, 5.93, 1.5, "F.CrtYd", 0.05)
write("C_Disc_D5.0mm_W2.5mm_P5.08mm", "Ceramic disc 5.0 x 2.5 mm, pitch 5.08 mm (C5, 5 mm leads kept straight); disc size not checked",
      b, (2.54, -2.3), (2.54, 2.3), M3D + "Capacitor_THT.3dshapes/C_Disc_D5.0mm_W2.5mm_P5.00mm.step")

# ---------------------------------------------------------------- dipped tantalum, 5.0 x 2.5 mm body, + on pad 1
b = pad("1", 0, 0, "rect", 1.5, 1.5, 0.8) + pad("2", 2.5, 0, "circle", 1.5, 1.5, 0.8)      # 1.5: the 0.8 mm name fits between
b += rect(-1.25, -1.25, 3.75, 1.25, "F.Fab", 0.1) + plus(-0.6, -0.75, 0.5, "F.Fab")
b += rect(-1.37, -1.37, 3.87, 1.37, "F.SilkS", 0.12)
b += plus(-2.15, 0, 0.7)                                             # "+" beyond pad 1, on the axis
b += rect(-2.65, -1.5, 4.0, 1.5, "F.CrtYd", 0.05)
write("CP_Tantal_W5.0mm_T2.5mm_P2.50mm", "Dipped tantalum 10 uF 16 V, body 5.0 x 2.5 mm as drawn in the placement scripts (NOT checked), "
      "pitch 2.5 mm, pad 1 = + (square pad, + on the silkscreen)", b, (1.25, -3.3), (1.25, 2.3),
      M3D + "Capacitor_THT.3dshapes/CP_Radial_Tantal_D4.5mm_P2.50mm.step")

# ---------------------------------------------------------------- test point
b = pad("1", 0, 0, "circle", 1.6, 1.6, 1.0)
b += rect(-1.05, -1.05, 1.05, 1.05, "F.CrtYd", 0.05)
write("TestPoint_THTPad_D1.6mm_Drill1.0mm", "Bare through-hole test pad, ring 1.6 mm, drill 1.0 mm", b, (0, -1.8), (0, 1.8))

# ================================================================= interconnect board (2026-12-17)
def arc(sx, sy, mx, my, ex, ey, layer, w):
    return ('\t(fp_arc (start %s %s) (mid %s %s) (end %s %s) (stroke (width %s) (type solid)) (layer "%s") %s)\n'
            % (f(sx), f(sy), f(mx), f(my), f(ex), f(ey), f(w), layer, u()))

def rrect_path(cx, cy, hw, hh, r, layer, w):
    """Rounded rectangle centred on (cx, cy), half sizes hw / hh, corner radius r, as 4 lines and 4 arcs."""
    k = r * (1 - 0.5 ** 0.5)
    x0, x1, y0, y1 = cx - hw, cx + hw, cy - hh, cy + hh
    s = line(x0 + r, y0, x1 - r, y0, layer, w) + line(x1, y0 + r, x1, y1 - r, layer, w)
    s += line(x1 - r, y1, x0 + r, y1, layer, w) + line(x0, y1 - r, x0, y0 + r, layer, w)
    s += arc(x1 - r, y0, x1 - k, y0 + k, x1, y0 + r, layer, w) + arc(x1, y1 - r, x1 - k, y1 - k, x1 - r, y1, layer, w)
    s += arc(x0 + r, y1, x0 + k, y1 - k, x0, y1 - r, layer, w) + arc(x0, y0 + r, x0 + k, y0 + k, x0 + r, y0, layer, w)
    return s

# ---------------------------------------------------------------- U4: Adafruit AW9523 breakout on two 1 x 11 sockets
# Adafruit_AW9523.brd (datasheets/aw9523/Adafruit_AW9523_PCB/), top view: JP1 at Eagle y 2.54, pads 1 to 11 from x 6.35 (VIN GND SCL SDA INT RST
# P1_0 P1_1 P1_2 P1_3 P0_0); JP7 at y 15.24, turned 180 degrees, pads 1 to 11 from x 31.75 down to 6.35 (P0_1 to P0_7, P1_4 to P1_7).
# Footprint pads 1 to 11 = JP1 1 to 11, pads 12 to 22 = JP7 1 to 11; origin on JP1 pad 1; board 38.1 x 17.78 on F.Fab.
b = ""
for i in range(11):
    b += pad(str(i + 1), i * 2.54, 0, "rect" if i == 0 else "circle", 1.7, 1.7, 1.0)
    b += pad(str(12 + i), 25.4 - i * 2.54, -12.7, "circle", 1.7, 1.7, 1.0)
for yy in (0.0, -12.7):
    b += rect(-1.3, yy - 1.3, 25.4 + 1.3, yy + 1.3, "F.SilkS", 0.12)               # the two sockets
    b += rect(-1.52, yy - 1.52, 25.4 + 1.52, yy + 1.52, "F.CrtYd", 0.05)
b += rect(-6.35, -15.24, 31.75, 2.54, "F.Fab", 0.1)                                 # the breakout, raised (low parts may stand under it)
write("Adafruit_AW9523_Sockets_2x1x11_P2.54mm",
      "Adafruit AW9523 breakout (product 4886, 38.1 x 17.78 mm) on two 1 x 11 female sockets, pad positions from Adafruit_AW9523.brd; "
      "pads 1-11 = JP1 (VIN GND SCL SDA INT RST P1_0 P1_1 P1_2 P1_3 P0_0), 12-22 = JP7 (P0_1..P0_7 P1_4..P1_7)",
      b, (-3.5, 0), (12.7, -6.35))

# ---------------------------------------------------------------- U5: Joy-it COM-KY053ADC (ADS1115) on a 1 x 10 socket
# Joy-it manual COM-KY053ADC 2024-04-09, page 2: VDD GND SCL SDA ADDR ALRT A0 A1 A2 A3; the module's two holes are in line with pins 1
# and 10, 10.42 mm behind the row (drawing scaled by the pitch, not dimensioned). Envelope 28 x 18 mm kept (interconnect_placement.py:
# row 2.0 mm from the front edge). The spacer hole is a separate footprint (below).
b = ""
for i in range(10):
    b += pad(str(i + 1), i * 2.54, 0, "rect" if i == 0 else "circle", 1.7, 1.7, 1.0)
b += rect(-1.3, -1.3, 22.86 + 1.3, 1.3, "F.SilkS", 0.12)
b += rect(-1.52, -1.52, 22.86 + 1.52, 1.52, "F.CrtYd", 0.05)
b += rect(11.43 - 14.0, -16.0, 11.43 + 14.0, 2.0, "F.Fab", 0.1)                    # 28 x 18 envelope, raised
write("JoyIt_ADS1115_Socket_1x10_P2.54mm",
      "Joy-it COM-KY053ADC (ADS1115) on a 1 x 10 female socket: VDD GND SCL SDA ADDR ALRT A0 A1 A2 A3 (Joy-it manual 2024-04-09); "
      "28 x 18 mm envelope on F.Fab (Joy-it's drawing gives 26.2 x 13.5: measure)", b, (-3.0, 0), (11.43, -8.0))

# ---------------------------------------------------------------- U5 spacer hole: 5.2 x 5.2 mm rounded square (r 1.6), Edge.Cuts cutout
b = rrect_path(0, 0, 2.6, 2.6, 1.6, "Edge.Cuts", 0.1)
b += rrect_path(0, 0, 4.0, 4.0, 3.0, "F.SilkS", 0.15)                                 # the 6 mm washer at the ends of the +/- 1 mm play
b += rrect_path(0, 0, 4.1, 4.1, 3.1, "F.CrtYd", 0.05)                                 # the washer envelope, rounded
write("ADS1115_SpacerHole_5.2x5.2mm_R1.6",
      "M2.5 spacer hole under the ADS1115 right hole: 5.2 x 5.2 mm rounded square, corner radius 1.6, not plated (Edge.Cuts cutout): "
      "+/- 1 mm of play both ways; 6 mm washer on each side (decisions.md 2026-12-17)", b, (0, -5.0), (0, 5.0))

# ---------------------------------------------------------------- J12: 3 x 10 male header (no KiCad footprint has 3 rows)
# pin = 3 * row + column + 1, rows along +y (10), columns along +x (3); pad 1 square, top left
b = ""
for r in range(10):
    for c in range(3):
        n = 3 * r + c + 1
        b += pad(str(n), c * 2.54, r * 2.54, "rect" if n == 1 else "circle", 1.7, 1.7, 1.0)
b += rect(-1.4, -1.4, 5.08 + 1.4, 22.86 + 1.4, "F.SilkS", 0.12)
b += rect(-1.52, -1.52, 5.08 + 1.52, 22.86 + 1.52, "F.CrtYd", 0.05)
b += rect(-1.27, -1.27, 5.08 + 1.27, 22.86 + 1.27, "F.Fab", 0.1)
write("PinHeader_3x10_P2.54mm_Vertical", "3 x 10 male header, pitch 2.54 mm, drill 1.0 mm; pin = 3 x row + column + 1",
      b, (2.54, -2.6), (2.54, 25.5), M3D + "Connector_PinHeader_2.54mm.3dshapes/PinHeader_2x10_P2.54mm_Vertical.step")
