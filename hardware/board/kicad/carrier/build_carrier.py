# -*- coding: utf-8 -*-
"""Builds the carrier board from one table (2026-12-17, KiCad step 2): carrier.kicad_sch (schematic), then carrier.kicad_pcb
(footprints, nets, placement, outline, holes, silkscreen, XIAO keep-out, net classes). Routing comes after: route_carrier.py.

Sources: nets from docs/carrier_spec.md (names renumbered on 2026-12-16, wiring of 2026-12-16 / 17), positions from
tools/board_placement.py (they prevail). Run with KiCad's own Python:
    "C:/Program Files/KiCad/10.0/bin/python.exe" build_carrier.py
It places the parts itself: running it again rebuilds the board WITHOUT tracks.

Board coordinates: origin at the back-left corner of the main body, x to the right, y towards the front (down on screen);
the board sits at (OX, OY) on the KiCad page.
"""
import os, sys, datetime
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import kigen

SCH = os.path.join(HERE, "carrier.kicad_sch")
PCB = os.path.join(HERE, "carrier.kicad_pcb")
PRO = os.path.join(HERE, "carrier.kicad_pro")
OX, OY = 50.0, 60.0
BW, BH = 58.0, 68.0
REV = "1.0"
SYM_LOCAL = {"carrier": os.path.join(HERE, "carrier.kicad_sym")}
FP_LOCAL = {"carrier": os.path.join(HERE, "carrier.pretty"), "coffee": os.path.join(HERE, "..", "lib", "coffee.pretty")}

R_FP = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
R_FP10 = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
C_FP = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm"
TANT = "coffee:CP_Tantal_W5.0mm_T2.5mm_P2.50mm"

parts = []
def part(ref, value, lib_id, fp, nets, descr=""):
    parts.append(dict(ref=ref, value=value, lib_id=lib_id, footprint=fp, nets=nets, descr=descr))
def R(ref, value, a, b, fp=R_FP, descr=""): part(ref, value, "Device:R", fp, {"1": a, "2": b}, descr)
def C(ref, value, a, b, fp=C_FP, descr=""): part(ref, value, "Device:C", fp, {"1": a, "2": b}, descr)
def CP(ref, value, plus, minus, fp=TANT, descr=""): part(ref, value, "Device:C_Polarized", fp, {"1": plus, "2": minus}, descr)

# ================================================================= the table (spec "Pins", "Circuits", "Interconnect board and ribbon")
XIAO = {"1": "TRIG_IO", "2": "ECHO_IO", "3": "INT", "4": "GA_IO", "5": "GB_IO", "6": "PUMP_IO", "7": "RES_IO", "8": "FIN_IO",
        "9": "BOIL_IO", "10": "VALV_IO", "11": "DC", "12": "3V3", "13": "GND", "14": "5V_XIAO", "15": "MAX_CS", "16": "FOUT_IO",
        "17": "SDA_IO", "18": "SCL_IO", "19": "LCD_CS", "20": "BLK", "21": "MOSI", "22": "SCK", "23": "MISO"}
part("U1", "XIAO ESP32-S3 Plus", "carrier:XIAO_ESP32S3_Plus", "carrier:XIAO_ESP32S3_Plus_SMD", XIAO, "Seeed XIAO ESP32-S3 Plus, soldered flat")
RIBBON = ["+5V", "+5V", "+5V", "GND", "GND", "PUMP", "BOIL", "VALV", "GND", "SDA",
          "GND", "SCL", "GND", "INT", "TRIG", "ECHO", "3V3P", "FIN", "GND", "FOUT"]
part("J4", "Ribbon 2x10", "Connector_Generic:Conn_02x10_Odd_Even", "Connector_IDC:IDC-Header_2x10_P2.54mm_Vertical",
     {str(i + 1): n for i, n in enumerate(RIBBON)}, "2 x 10 box header, keyed (WSL 20G), ribbon to the interconnect board J5")
part("J1", "FPC adapter", "Connector_Generic:Conn_02x04_Odd_Even", "carrier:PinSocket_2x04_P2.54mm_J5",
     {"1": "BLK", "2": "LCD_CS", "3": "DC", "4": "RES", "5": "MOSI_LCD", "6": "SCK_LCD", "7": "3V3P", "8": "GND"},
     "2 x 4 female socket 8.5 mm for the FPC adapter (display GC9A01)")
part("J2", "MAX31865", "Connector_Generic:Conn_01x08", "Connector_PinSocket_2.54mm:PinSocket_1x08_P2.54mm_Vertical",
     {"1": "3V3P", "2": "GND", "3": None, "4": "SCK", "5": "MISO", "6": "MOSI", "7": "MAX_CS", "8": None},
     "1 x 8 female socket (FIS BL1 20 Z offcut) for the Adafruit MAX31865: VIN GND 3Vo CLK SDO SDI CS RDY")
part("J3", "Encoder", "Connector_Generic:Conn_01x04", "coffee:PSS254_4W_1x04_P2.54mm_Horizontal",
     {"1": "GA", "2": "GB", "3": "3V3P", "4": "GND"}, "PSS 254/4W right angle, encoder CJMCU-111: GA GB VCC GND")
part("U3", "LD1117V33", "carrier:LD1117V33_TO220", "coffee:TO-220-3_Vertical_Drill1.2", {"1": "GND", "2": "3V3P", "3": "+5V"},
     "ST LD1117V33, TO-220 standing: 1 GND, 2 VOUT (tab), 3 VIN")
part("D1", "1N5819", "Device:D_Schottky", "Diode_THT:D_DO-41_SOD81_P7.62mm_Horizontal", {"1": "5V_XIAO", "2": "+5V"},
     "rail to the XIAO 5V pin (Seeed wiki asks for a diode)")
CP("C1", "220u 10V", "+5V", "GND", "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", "Panasonic FC, RAD FC 220/10")
C("C2", "100n", "+5V", "GND")
C("C3", "1n", "FIN_IO", "GND")
C("C4", "1n", "FOUT_IO", "GND")
C("C5", "1u", "GND", "+5V", "coffee:C_Disc_D5.0mm_W2.5mm_P5.08mm", "U3 input, 5 mm leads on a 5.08 mm footprint")
CP("C6", "10u 16V tantalum", "3V3P", "GND", descr="U3 output (10 uF minimum, ST)")
CP("C7", "10u 16V tantalum", "3V3", "GND", descr="XIAO 3V3")
C("C8", "100n", "3V3", "GND")
for ref, a, b in (("R1", "PUMP", "PUMP_IO"), ("R2", "BOIL", "BOIL_IO"), ("R3", "VALV", "VALV_IO")):
    R(ref, "1k", a, b, descr="SSR base resistor (Q1 to Q3 on the interconnect board)")
R("R4", "1k", "GA_IO", "GA", descr="encoder series"); R("R5", "1k", "GB_IO", "GB", descr="encoder series")
R("R6", "4.7k", "+5V", "FIN"); R("R7", "10k", "FIN", "FIN_IO"); R("R8", "18k", "FIN_IO", "GND")
# R9: SOLDER 1 kOhm, not 4.7 kOhm (docs/decisions.md, "R9 = 1 kOhm instead of 4.7 kOhm"); the ordered board says 4.7k
R("R9", "4.7k", "+5V", "FOUT"); R("R10", "10k", "FOUT", "FOUT_IO"); R("R11", "18k", "FOUT_IO", "GND")
R("R12", "1k", "RES_IO", "RES", R_FP10, "display RES (GPIO 43)")
R("R13", "1k", "TRIG", "TRIG_IO", descr="level sensor Trig (GPIO 1)"); R("R14", "1k", "ECHO", "ECHO_IO", descr="level sensor Echo (GPIO 2)")
R("R15", "4.7k", "3V3P", "SDA_IO", R_FP10, "I2C pull-up"); R("R16", "4.7k", "3V3P", "SCL_IO", R_FP10, "I2C pull-up")
R("R17", "33", "SCK_LCD", "SCK", descr="display SCK series"); R("R18", "33", "MOSI_LCD", "MOSI", descr="display MOSI series")
R("R19", "10k", "3V3P", "INT", R_FP10, "AW9523 INT pull-up")
R("R20", "100", "SDA", "SDA_IO", descr="I2C series"); R("R21", "100", "SCL", "SCL_IO", descr="I2C series")
for i, n in enumerate(("+5V", "3V3P", "GND")):
    part("TP%d" % (i + 1), n, "Connector:TestPoint", "coffee:TestPoint_THTPad_D1.6mm_Drill1.0mm", {"1": n}, "bare test pad")

# ================================================================= schematic
today = datetime.date.today().isoformat()
kigen.write_schematic(SCH, "carrier", parts, "Coffee machine: carrier board (XIAO ESP32-S3 Plus)", REV, today, SYM_LOCAL,
                      power_flags=("+5V", "GND"),
                      comments=("Nets: docs/carrier_spec.md; positions: tools/board_placement.py",
                                "Generated by build_carrier.py: edit the table there, not this sheet"))
print("schematic written")

# ================================================================= board: empty the old one, keep its settings
board = pcbnew.LoadBoard(PCB)
for fp in list(board.GetFootprints()): board.RemoveNative(fp)
for t in list(board.GetTracks()): board.RemoveNative(t)
for z in list(board.Zones()): board.RemoveNative(z)
for dr in list(board.GetDrawings()): board.RemoveNative(dr)
kigen.add_footprints(pcbnew, board, parts, FP_LOCAL)
def pl(ref, pa, a, pb=None, b=None, tol=0.06): return kigen.place2(pcbnew, board, OX, OY, ref, pa, a, pb, b, tol)

# positions: tools/board_placement.py (comments give its lines)
pl("U1", "14", (4.24, 16.05), "7", (19.48, 33.83))                     # XIAO, USB-C to the left wall
pl("J4", "1", (17.57, 6.77), "3", (20.11, 6.77))                       # J4X 29.0, J4Y 5.5: odd row y 6.77 (front), even 4.23
pl("J1", "1", (17.56, 48.0), "3", (15.02, 48.0))                       # J1X 13.75 + 3.81, odd row y 48.0 (front)
pl("J2", "1", (51.59, 41.97), "8", (51.59 - 7 * 2.54, 41.97))          # MX1 - 3.81, MY0 + 2.67, pin 1 on the right
pl("J3", "1", (15.4 - 3.81, 59.5), "4", (15.4 + 3.81, 59.5))           # pss4_ra(15.4, 59.5)
pl("U3", "1", (47.2, 17.06), "3", (47.2, 22.14))                       # to220(47.2, 19.6), pin 1 at the back
pl("C5", "1", (52.6, 17.06), "2", (52.6, 22.14))                       # GND facing U3 pin 1, +5V facing pin 3
pl("C6", "1", (56.1, 20.14), "2", (56.1, 17.6))                        # + (pad 1) on VOUT's side
pl("C7", "1", (10.6, 12.5), "2", (13.14, 12.5))                        # + on the 3V3 side
pl("C8", "1", (16.6, 12.5), "2", (19.14, 12.5))
pl("C1", "1", (49.8 - 1.25, 5.0), "2", (49.8 + 1.25, 5.0))          # C1X, C1Y = 49.8, 5.0
pl("C2", "1", (10.4, 2.2), "2", (10.4, 4.74))
pl("C3", "1", (25.8, 25.8), "2", (25.8, 28.34))
pl("C4", "1", (25.8, 31.9), "2", (25.8, 34.44))
pl("D1", "1", (2.1, 9.6 + 3.81), "2", (2.1, 9.6 - 3.81))               # cathode at the front end (XIAO 5V castellation)
pl("R4", "1", (15.6 - 3.81, 37.0), "2", (15.6 + 3.81, 37.0))
pl("R5", "1", (15.6 - 3.81, 40.6), "2", (15.6 + 3.81, 40.6))
for i, ref in enumerate(["R17", "R18", "R1", "R2", "R3", "R20", "R21"]):          # upper row, pad 1 at the back (J4 side)
    x = 25.4 + i * 3.1; pl(ref, "1", (x, 18.8 - 3.81), "2", (x, 18.8 + 3.81))
for i, ref in enumerate(["R6", "R7", "R8", "R9", "R10", "R11", "R13", "R14"]):    # lower row
    x = 29.1 + i * 3.3; pl(ref, "1", (x, 30.0 - 3.81), "2", (x, 30.0 + 3.81))
for i, ref in enumerate(["R19", "R15", "R16", "R12"]):                            # under the MAX31865, flat
    y = 47.0 + i * 3.3; pl(ref, "1", (42.7 - 5.08, y), "2", (42.7 + 5.08, y))
for i in range(3):
    pl("TP%d" % (i + 1), "1", (25.0, 50.0 + 4.0 * i))

def padxy(ref, n):
    p = board.FindFootprintByReference(ref).FindPadByNumber(n).GetPosition()
    return (round(pcbnew.ToMM(p.x) - OX, 2), round(pcbnew.ToMM(p.y) - OY, 2))
CHECK = [("J4", "2", (17.57, 4.23)), ("J4", "20", (40.43, 4.23)), ("J1", "2", (17.56, 45.46)), ("U1", "1", (4.24, 33.83)),
         ("U1", "15", (5.51, 33.83)), ("U1", "20", (18.21, 33.83)), ("U1", "12", (9.32, 16.05)), ("U1", "21", (18.21, 16.05)),
         ("U1", "22", (15.67, 16.05)), ("U1", "23", (13.13, 16.05)), ("U3", "2", (47.2, 19.6))]
for ref, n, (x, y) in CHECK:
    px_, py_ = padxy(ref, n)
    assert abs(px_ - x) < 0.03 and abs(py_ - y) < 0.03, "%s pad %s at %s, expected %s" % (ref, n, (px_, py_), (x, y))
def fbox(ref):
    bb = board.FindFootprintByReference(ref).GetCourtyard(pcbnew.F_CrtYd).BBox()
    return tuple(round(v, 2) for v in (pcbnew.ToMM(bb.GetX()) - OX, pcbnew.ToMM(bb.GetY()) - OY, pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY))
u3 = fbox("U3"); assert u3[2] - 47.2 > 3.0 and 47.2 - u3[0] < 1.6, "U3 tab must face +x: %s" % (u3,)
j3 = fbox("J3"); assert j3[3] > 72.0 and j3[1] > 58.0, "J3 must open towards the front: %s" % (j3,)
j4 = fbox("J4"); print("courtyards: U3", u3, "J3", j3, "J4", j4)

# ---------------------------------------------------------------- outline (58 x 68 + two 42 x 7 tabs), rounded corners 2.5
def P(x, y): return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))
def mm(v): return pcbnew.FromMM(v)
def seg(x0, y0, x1, y1, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer)
    s.SetStart(P(x0, y0)); s.SetEnd(P(x1, y1)); s.SetWidth(mm(w)); board.Add(s)
def arc(cx, cy, sx, sy, ex, ey):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetCenter(P(cx, cy)); s.SetStart(P(sx, sy)); s.SetEnd(P(ex, ey)); s.SetWidth(mm(0.1)); board.Add(s)
def circle(cx, cy, r, layer=pcbnew.F_SilkS, w=0.15):
    c = pcbnew.PCB_SHAPE(board); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetLayer(layer)
    c.SetCenter(P(cx, cy)); c.SetEnd(P(cx + r, cy)); c.SetWidth(mm(w)); board.Add(c)
RR = 2.5
TX0, TX1, TB, TF = 8.0, 50.0, -7.0, 75.0
seg(RR, 0, TX0, 0); seg(TX0, 0, TX0, TB); seg(TX0, TB, TX1, TB); seg(TX1, TB, TX1, 0); seg(TX1, 0, BW - RR, 0)
seg(BW, RR, BW, BH - RR)
seg(BW - RR, BH, TX1, BH); seg(TX1, BH, TX1, TF); seg(TX1, TF, TX0, TF); seg(TX0, TF, TX0, BH); seg(TX0, BH, RR, BH)
seg(0, BH - RR, 0, RR)
arc(RR, RR, 0, RR, RR, 0); arc(BW - RR, RR, BW - RR, 0, BW, RR)
arc(BW - RR, BH - RR, BW, BH - RR, BW - RR, BH); arc(RR, BH - RR, RR, BH, 0, BH - RR)

# ---------------------------------------------------------------- holes (not plated): three screws, MAX31865 standoff
def hole(n, x, y, d, label, head_r):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("H%d" % n); fp.SetValue(label)
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY)
    pd = pcbnew.PAD(fp)
    pd.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); pd.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pd.SetSize(pcbnew.VECTOR2I(mm(d), mm(d))); pd.SetDrillSize(pcbnew.VECTOR2I(mm(d), mm(d)))
    pd.SetPosition(pcbnew.VECTOR2I(0, 0)); pd.SetNumber(""); pd.SetLayerSet(pd.UnplatedHoleMask())
    fp.Add(pd); fp.SetPosition(P(x, y))
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    board.Add(fp)
    circle(x, y, head_r)                                            # screw head / standoff on the silkscreen
hole(1, 6.5, 9.0, 2.7, "M2.5 screw, post (6.5, 9)", 2.25)
hole(2, 6.5, 59.0, 2.7, "M2.5 screw, post (6.5, 59), also holds the FPC adapter", 3.0)
hole(3, 51.5, 59.0, 2.7, "M2.5 screw, post (51.5, 59)", 2.25)
hole(4, 32.54, 64.7, 2.7, "MAX31865 nylon standoff", 2.75)

# ---------------------------------------------------------------- silkscreen: 0.8 mm text, 0.15 mm stroke, top face
TS, TW = 0.8, 0.15
def legend(x, y, txt, align="c", rot=0, size=TS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(TW))
    t.SetHorizJustify({"c": pcbnew.GR_TEXT_H_ALIGN_CENTER, "l": pcbnew.GR_TEXT_H_ALIGN_LEFT, "r": pcbnew.GR_TEXT_H_ALIGN_RIGHT}[align])
    t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetPosition(P(x, y)); t.SetTextAngleDegrees(rot)
    board.Add(t)

for fp in board.GetFootprints():
    r_ = fp.Reference()
    r_.SetTextSize(pcbnew.VECTOR2I(mm(TS), mm(TS))); r_.SetTextThickness(mm(TW)); r_.SetLayer(pcbnew.F_SilkS)
    r_.SetKeepUpright(False)
    fp.Value().SetVisible(False)
def ref_at(ref, x, y, ang=0):
    r_ = board.FindFootprintByReference(ref).Reference()
    r_.SetVisible(True); r_.SetPosition(P(x, y)); r_.SetTextAngleDegrees(ang)
    r_.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER); r_.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
def body_centre(ref):
    pads = [p.GetPosition() for p in board.FindFootprintByReference(ref).Pads()]
    return (sum(pcbnew.ToMM(p.x) for p in pads) / len(pads) - OX, sum(pcbnew.ToMM(p.y) for p in pads) / len(pads) - OY)
# names of the resistors and capacitors: under the part (hidden once soldered, readable on the bare board), along the part
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref[0] in "RC" and ref[1:].isdigit() and ref != "C1":
        x, y = body_centre(ref)
        pads = [p.GetPosition() for p in fp.Pads()]
        vertical = abs(pads[0].x - pads[1].x) < abs(pads[0].y - pads[1].y)
        if ref[0] == "R":
            ref_at(ref, x, y, 90 if vertical else 0)                    # along the body, between pads 7.62 or 10.16 apart
        else:
            ref_at(ref, x, y, 0 if vertical else 90)                    # across the body: fits in the 0.9 mm between the pads
            r_ = fp.Reference(); bb = r_.GetEffectiveTextShape().BBox()  # centre the glyphs themselves (1.0 mm gap, 0.95 mm text)
            cx_, cy_ = pcbnew.ToMM(bb.Centre().x) - OX, pcbnew.ToMM(bb.Centre().y) - OY
            r_.SetPosition(P(2 * x - cx_, 2 * y - cy_))
ref_at("C1", 49.8, 9.1)
ref_at("D1", 2.1, 9.6, 90)
ref_at("U3", 47.9, 13.3)
for fp in board.GetFootprints():                                     # ceramic discs: pads 1.5 mm so that the 0.8 mm name fits between them
    if str(fp.GetFPID().GetLibItemName()).startswith("C_Disc_D5.0mm_W2.5mm_P2.50mm"):
        for pd in fp.Pads(): pd.SetSize(pcbnew.VECTOR2I(mm(1.5), mm(1.5)))
j4 = board.FindFootprintByReference("J4")                              # J4 pin 1 triangle (in front of the shroud) touched C8: the square
for g in list(j4.GraphicalItems()):                                    # pad, the "1" and "red wire = pin 1" mark pin 1
    if g.GetLayer() == pcbnew.F_SilkS and pcbnew.ToMM(g.GetBoundingBox().GetY()) - OY > 10.2:
        j4.RemoveNative(g)
d1 = board.FindFootprintByReference("D1")                              # no "K" text (the band marks the cathode; it sat on the edge)
for it in list(d1.GraphicalItems()):
    if it.GetClass() == "PCB_TEXT" and it.GetText() == "K": d1.RemoveNative(it)
for ref in ("U1", "J1", "J2", "J3", "J4", "TP1", "TP2", "TP3", "H1", "H2", "H3", "H4"):
    board.FindFootprintByReference(ref).Reference().SetVisible(False)

# U1: its own silkscreen crosses the half-hole pads; draw the outline 0.25 mm inside them instead
u1 = board.FindFootprintByReference("U1")
for g in list(u1.GraphicalItems()):
    if g.GetLayer() == pcbnew.F_SilkS: u1.RemoveNative(g)
for (a, b, c_, d_) in [(1.2, 17.3, 22.34, 17.3), (22.34, 17.3, 22.34, 32.6), (22.34, 32.6, 1.2, 32.6), (1.2, 32.6, 1.2, 17.3)]:
    seg(a, b, c_, d_, pcbnew.F_SilkS, 0.15)
seg(0.4, 20.4, 0.4, 29.5, pcbnew.F_SilkS, 0.15)                       # USB-C end mark, outside the outline
legend(11.8, 24.3, "U1 XIAO ESP32-S3 Plus")
legend(11.8, 25.6, "USB-C: left wall")
# XIAO pin names: they do not fit outside the module (1.27 mm pitch, C7 / C8 behind it, R4 in front): written UNDER the module,
# across each half-hole (readable on the bare board, hidden once it is soldered, like the R / C names)
NAMES = {"1": "1 TRIG", "2": "2 ECHO", "3": "3 INT", "4": "4 GA", "5": "5 GB", "6": "6 PUMP", "7": "43 RES", "8": "44 FIN",
         "9": "7 BOIL", "10": "8 VALV", "11": "9 DC", "12": "3V3", "13": "GND", "14": "5V", "15": "38 MAXCS", "16": "39 FOUT",
         "17": "40 SDA", "18": "41 SCL", "19": "42 LCDCS", "20": "10 BLK", "21": "11 MOSI", "22": "12 SCK", "23": "13 MISO"}
for n, name in NAMES.items():
    x, y = padxy("U1", n)
    if y > 25:
        legend(x, 32.2, name, "l", 90)                                  # front edge: text from the pad towards the middle
    else:
        legend(x, 17.7, name, "r", 90)                                  # back edge
# J4 pin names: they would be under the shroud; on the back tab instead, one column per pin pair, the odd (front) row nearer the
# board, the even (back) row behind it (the tab is under the ribbon: read it with the ribbon unplugged)
for k in range(10):
    x = 17.57 + k * 2.54
    legend(x, 0.4, RIBBON[2 * k], "l", 90)                             # odd pin (front row), text going towards the back
    legend(x, -3.3, RIBBON[2 * k + 1], "l", 90)                         # even pin (back row)
legend(15.9, -1.2, "1"); legend(15.9, -4.9, "2"); legend(42.2, -1.2, "19"); legend(42.2, -4.9, "20")
legend(33.0, 11.3, "J4 RIBBON  red wire = pin 1")
# J1 (FPC adapter): pin names in front of and behind the socket (under the adapter)
J1N = {"1": "BLK", "2": "CS", "3": "DC", "4": "RES", "5": "SDA", "6": "SCL", "7": "VCC", "8": "GND"}
for n, name in J1N.items():
    x, y = padxy("J1", n)
    legend(x, y + 2.25 if y > 46 else y - 2.25, name)
legend(5.4, 45.5, "J1", "c"); legend(5.4, 46.7, "FPC", "c")
# J2 (MAX31865): pin names in front of the socket (under the module)
J2N = ["VIN", "GND", "3Vo", "CLK", "SDO", "SDI", "CS", "RDY"]
for i, name in enumerate(J2N):
    x, y = padxy("J2", str(i + 1))
    legend(x, y + 2.2, name)
legend(42.7, 38.6, "J2 MAX31865")
# J3 (encoder): pin names behind the pins
for i, name in enumerate(["GA", "GB", "3V3P", "GND"]):
    x, y = padxy("J3", str(i + 1))
    legend(x, y - 2.1 - (0.0 if i % 2 == 0 else 1.0), name)
legend(15.4, 55.2, "J3 ENCODER")
for i, lab in enumerate(["+5V", "3V3P", "GND"]):
    legend(26.6, 50.0 + 4.0 * i, "TP%d %s" % (i + 1, lab), "l")
# front tab, right of J3: the logo with "Rev 1.0" under it (Vivien, 2026-12-17: no board name); clear of the MAX31865 (y 67.24)
LGX, LGW = 35.6, 14.0          # about 15 mm (Vivien): its top goes under the MAX31865 edge (y 67.24)
LOGO_PNG = os.path.join(HERE, "..", "interconnect", "coffee_logo.png")
from PIL import Image
lgh = LGW * Image.open(LOGO_PNG).size[1] / Image.open(LOGO_PNG).size[0]
LGY = 74.1 - 0.75 - lgh                   # "Rev 1.0" centred at y 74.1, 0.9 mm from the tab edge
kigen.add_logo(pcbnew, board, OX, OY, LOGO_PNG, LGX, LGY, LGW)
legend(LGX + LGW / 2, LGY + lgh + 0.75, "Rev %s" % REV)

# ---------------------------------------------------------------- keep-out under the XIAO (spec: nothing under the module): F.Cu
z = pcbnew.ZONE(board)
z.SetIsRuleArea(True); ls_ = pcbnew.LSET(); ls_.AddLayer(pcbnew.F_Cu); z.SetLayerSet(ls_)
z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True)
z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
ol = z.Outline(); ol.NewOutline()
for (x, y) in [(1.6, 17.3), (21.9, 17.3), (21.9, 32.6), (1.6, 32.6)]:
    ol.Append(mm(OX + x), mm(OY + y))
z.SetZoneName("XIAO keepout"); board.Add(z)

pcbnew.SaveBoard(PCB, board)
kigen.set_netclasses(PRO, [("Power5V", 0.6, 0.2, ["/+5V", "/5V_XIAO"]), ("Power3V3", 0.4, 0.2, ["/3V3P", "/3V3"])])
print("board saved:", len(parts), "parts")
