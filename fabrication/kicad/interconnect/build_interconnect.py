# -*- coding: utf-8 -*-
"""Builds the interconnect board from one table (2026-12-17, KiCad step 2): interconnect.kicad_sch (schematic), then
interconnect.kicad_pcb (footprints, nets, placement, outline, holes, silkscreen, net classes). Routing comes after:
route_interconnect.py.

Sources: nets from docs/carrier_spec.md ("Interconnect board and ribbon", "J12", "J10 and J11", "ADS1115 (U5)", "Pins", "Circuits"),
positions from tools/interconnect_placement.py (they prevail); pin orders checked at their primary source on 2026-12-17
(Adafruit_AW9523.brd, Joy-it COM-KY053ADC manual 2024-04-09, SEN-US01 manual, DimmerLink README). Run with KiCad's own Python:
    "C:/Program Files/KiCad/10.0/bin/python.exe" build_interconnect.py
This replaces place_interconnect.py (placement of 2026-12-15, old names). Running it again rebuilds the board WITHOUT tracks.

Board coordinates: origin at the top-left corner, x to the right, y down; the board sits at (OX, OY) on the KiCad page.
"""
import os, sys, re, json, datetime
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import kigen

SCH = os.path.join(HERE, "interconnect.kicad_sch")
PCB = os.path.join(HERE, "interconnect.kicad_pcb")
PRO = os.path.join(HERE, "interconnect.kicad_pro")
SYM = os.path.join(HERE, "interconnect.kicad_sym")
OX, OY = 50.0, 50.0
BW, BH = 100.0, 70.0
REV = "1.0"
SYM_LOCAL = {"interconnect": SYM}
FP_LOCAL = {"coffee": os.path.join(HERE, "..", "lib", "coffee.pretty")}

R_FP = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
C_FP = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm"
TANT = "coffee:CP_Tantal_W5.0mm_T2.5mm_P2.50mm"
XH2 = "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical"
XH2RA = "Connector_JST:JST_XH_S2B-XH-A_1x02_P2.50mm_Horizontal"
XH3 = "Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical"
TO92 = "Package_TO_SOT_THT:TO-92_Inline_Wide"
DO35 = "Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal"

# ================================================================= local symbols: the two modules and the PN2222A (1 C, 2 B, 3 E)
AW_PINS = ["VIN", "GND", "SCL", "SDA", "INT", "RST", "P1_0", "P1_1", "P1_2", "P1_3", "P0_0",      # JP1 1..11 (Adafruit .brd)
           "P0_1", "P0_2", "P0_3", "P0_4", "P0_5", "P0_6", "P0_7", "P1_4", "P1_5", "P1_6", "P1_7"]   # JP7 1..11
ADS_PINS = ["VDD", "GND", "SCL", "SDA", "ADDR", "ALRT", "A0", "A1", "A2", "A3"]               # Joy-it manual, page 2

def box_symbol(name, names, ref, value, fp, descr):
    n = len(names); left = (n + 1) // 2; h = max(left, n - left) * 2.54 / 2 + 2.54
    s = ['\t(symbol "%s" (exclude_from_sim no) (in_bom yes) (on_board yes)\n' % name,
         '\t\t(property "Reference" "%s" (at 0 %s 0) (effects (font (size 1.27 1.27))))\n' % (ref, kigen.f(h + 1.27)),
         '\t\t(property "Value" "%s" (at 0 %s 0) (effects (font (size 1.27 1.27))))\n' % (value, kigen.f(-h - 1.27)),
         '\t\t(property "Footprint" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n' % fp,
         '\t\t(property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n',
         '\t\t(property "Description" "%s" (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))\n' % descr,
         '\t\t(symbol "%s_0_1"\n\t\t\t(rectangle (start -10.16 %s) (end 10.16 %s) (stroke (width 0.254) (type default)) (fill (type background)))\n\t\t)\n'
         % (name, kigen.f(h), kigen.f(-h)),
         '\t\t(symbol "%s_1_1"\n' % name]
    for i, nm in enumerate(names):
        if i < left: x, y, a = -12.7, h - 2.54 - i * 2.54, 0
        else: x, y, a = 12.7, h - 2.54 - (i - left) * 2.54, 180
        s.append('\t\t\t(pin passive line (at %s %s %d) (length 2.54)\n\t\t\t\t(name "%s" (effects (font (size 1.27 1.27))))\n'
                 '\t\t\t\t(number "%d" (effects (font (size 1.27 1.27))))\n\t\t\t)\n' % (kigen.f(x), kigen.f(y), a, nm, i + 1))
    s.append('\t\t)\n\t)\n')
    return "".join(s)

raw_q, _ = kigen.lib_symbol("Device:Q_NPN", {})
q = raw_q.replace('(symbol "Device:Q_NPN"', '(symbol "PN2222A_CBE"').replace('"Q_NPN_', '"PN2222A_CBE_')
for old, new in (('(number "C"', '(number "1"'), ('(number "B"', '(number "2"'), ('(number "E"', '(number "3"')):
    assert old in q; q = q.replace(old, new)
q = re.sub(r'\(property "Footprint" "[^"]*"', '(property "Footprint" "%s"' % TO92, q)
open(SYM, "w", encoding="utf-8", newline="\n").write(
    "(kicad_symbol_lib\n\t(version 20251024)\n\t(generator \"build_interconnect\")\n\t(generator_version \"10.0\")\n"
    + box_symbol("Adafruit_AW9523", AW_PINS, "U", "AW9523", "coffee:Adafruit_AW9523_Sockets_2x1x11_P2.54mm",
                 "Adafruit AW9523 breakout on two 1 x 11 sockets (pins 1-11 = JP1, 12-22 = JP7)")
    + box_symbol("JoyIt_ADS1115", ADS_PINS, "U", "ADS1115", "coffee:JoyIt_ADS1115_Socket_1x10_P2.54mm",
                 "Joy-it COM-KY053ADC on a 1 x 10 socket")
    + "\t" + q + "\n)\n")

# ================================================================= the table
parts = []
def part(ref, value, lib_id, fp, nets, descr="", dnp=False):
    parts.append(dict(ref=ref, value=value, lib_id=lib_id, footprint=fp, nets=nets, descr=descr, dnp=dnp))
def R(ref, value, a, b, descr="", dnp=False): part(ref, value, "Device:R", R_FP, {"1": a, "2": b}, descr, dnp)
def C(ref, value, a, b, fp=C_FP, descr=""): part(ref, value, "Device:C", fp, {"1": a, "2": b}, descr)
def CP(ref, value, plus, minus, fp=TANT, descr=""): part(ref, value, "Device:C_Polarized", fp, {"1": plus, "2": minus}, descr)
def NPN(ref, c, b, e, descr=""): part(ref, "PN2222A", "interconnect:PN2222A_CBE", TO92, {"1": c, "2": b, "3": e}, descr)
def CONN(ref, value, n, fp, nets, descr=""):
    part(ref, value, "Connector_Generic:Conn_01x%02d" % n, fp, {str(i + 1): v for i, v in enumerate(nets)}, descr)

RIBBON = ["+5V", "+5V", "+5V", "GND", "GND", "PUMP", "BOIL", "VALV", "GND", "SDA",
          "GND", "SCL", "GND", "INT", "TRIG", "ECHO", "3V3P", "FIN", "GND", "FOUT"]      # same numbering as J4 of the carrier
part("J5", "Ribbon 2x10", "Connector_Generic:Conn_02x10_Odd_Even", "Connector_IDC:IDC-Header_2x10_P2.54mm_Vertical",
     {str(i + 1): n for i, n in enumerate(RIBBON)}, "2 x 10 box header, keyed (WSL 20G), ribbon to the carrier J4")
CONN("TB1", "5V IN", 2, XH2RA, ["+5V", "GND"], "JST XH S2B-XH-A: 5 V in from the IRM-30-5ST")
CP("C17", "220u 10V", "+5V", "GND", "Capacitor_THT:CP_Radial_D6.3mm_P2.50mm", "Panasonic FC, RAD FC 220/10: 5 V input reservoir")
C("C18", "100n", "+5V", "GND")
CONN("J9", "DIMMER", 4, "coffee:PSS254_4W_1x04_P2.54mm_Horizontal", ["3V3P", "GND", "SDA", "SCL"],
     "PSS 254/4W right angle, DimmerLink: VCC GND SDA SCL (README photo)")
C("C12", "100n", "3V3P", "GND", descr="next to the dimmer plug")
U4 = {"VIN": "3V3P", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "INT": "INT", "RST": None,
      "P1_0": "P1_0", "P1_1": "P1_1", "P1_2": "P1_2", "P1_3": "P1_3", "P0_0": "P0_0", "P0_1": "P0_1", "P0_2": "P0_2", "P0_3": "P0_3",
      "P0_4": "P0_4", "P0_5": "P0_5", "P0_6": "P0_6", "P0_7": "P0_7", "P1_4": "P1_4", "P1_5": "P1_5", "P1_6": "P1_6", "P1_7": "P1_7"}
part("U4", "AW9523 0x58", "interconnect:Adafruit_AW9523", "coffee:Adafruit_AW9523_Sockets_2x1x11_P2.54mm",
     {str(i + 1): U4[n] for i, n in enumerate(AW_PINS)}, "Adafruit AW9523 breakout (4886), address 0x58, VIN on 3V3P; RST not wired")
U5 = {"VDD": "3V3P", "GND": "GND", "SCL": "SCL", "SDA": "SDA", "ADDR": "GND", "ALRT": None, "A0": "A0", "A1": "A1", "A2": "A2", "A3": "A3"}
part("U5", "ADS1115 0x48", "interconnect:JoyIt_ADS1115", "coffee:JoyIt_ADS1115_Socket_1x10_P2.54mm",
     {str(i + 1): U5[n] for i, n in enumerate(ADS_PINS)}, "Joy-it COM-KY053ADC, address 0x48 (ADDR to GND)")
R("R33", "10k", "PRESS", "A0", "pressure divider (measure before soldering)"); R("R34", "12k", "A0", "GND", "pressure divider")
C("C9", "100n", "A0", "GND")
R("R35", "10k", "+5V", "A1", "5 V rail divider"); R("R36", "12k", "A1", "GND", "5 V rail divider"); C("C10", "100n", "A1", "GND")
R("R65", "1k", "A2_IN", "A2", "J12 A2 (3.3 V sensor)"); C("C15", "100n", "A2", "GND")
R("R66", "10k", "A3_IN", "A3", "J12 A3 (5 V sensor) divider"); R("R67", "12k", "A3", "GND", "J12 A3 divider"); C("C16", "100n", "A3", "GND")
CONN("J6", "PRESSURE", 3, XH3, ["+5V", "PRESS", "GND"], "JST XH 3-pin: pressure sensor 0.5-4.5 V")
CONN("J7", "FLOW IN", 3, XH3, ["+5V", "FIN", "GND"], "JST XH 3-pin: USN-HS06PD")
CONN("J8", "FLOW OUT", 3, XH3, ["+5V", "FOUT", "GND"], "JST XH 3-pin: Digmesa Nano")
for k, (tb, cmd, rb) in enumerate((("TB2", "PUMP", "R22"), ("TB3", "BOIL", "R23"), ("TB4", "VALV", "R24"))):
    CONN(tb, cmd + " SSR", 2, XH2, ["+5V", cmd + "_SSR"], "JST XH B2B-XH-A: SSR input + / -")
    NPN("Q%d" % (k + 1), cmd + "_SSR", cmd, "GND", "SSR stage; base resistor on the carrier (R%d)" % (k + 1))
    R(rb, "10k", cmd, "GND", "base to GND: SSR off with the ribbon unplugged")
CONN("J10", "I2C", 4, "coffee:PSS254_4G_1x04_P2.54mm_Vertical", ["3V3P", "SCL", "SDA", "GND"], "PSS 254/4G: spare I2C port")
CONN("J11", "LEVEL", 4, "coffee:PSS254_4G_1x04_P2.54mm_Vertical", ["LVL_VCC", "TRIG", "ECHO_S", "GND"],
     "PSS 254/4G: HC-SR04P VCC Trig Echo GND (SEN-US01 manual photo)")
part("JP1", "LEVEL VCC", "Jumper:SolderJumper_3_Open", "Jumper:SolderJumper-3_P1.3mm_Open_Pad1.0x1.5mm",
     {"1": "+5V", "2": "LVL_VCC", "3": "3V3P"}, "1-2: +5V (HC-SR04, with R64); 2-3: 3V3P (HC-SR04P, no R64, chosen)")
C("C14", "100n", "LVL_VCC", "GND")
R("R63", "10k", "ECHO_S", "ECHO", "always fitted: in series with Echo")
R("R64", "18k", "ECHO", "GND", "only for a 5 V sensor (JP1 1-2): NOT fitted with the HC-SR04P", dnp=True)
CP("C13", "10u 16V tantalum", "3V3P", "GND", descr="3V3P reservoir")
# J12: rows A3, A2, P0_7, P1_0, P1_3 .. P1_7, PWR; columns supply / SIG / GND (pin = 3 x row + column + 1)
J12_ROWS = [("+5V", "A3_IN"), ("3V3P", "A2_IN")] + [("3V3P", "J12_" + p) for p in ("P0_7", "P1_0", "P1_3", "P1_4", "P1_5", "P1_6", "P1_7")] + [("3V3P", "+5V")]
J12N = []
for sup, sig in J12_ROWS: J12N += [sup, sig, "GND"]
part("J12", "free pins + ADC", "Connector_Generic:Conn_01x30", "coffee:PinHeader_3x10_P2.54mm_Vertical",
     {str(i + 1): n for i, n in enumerate(J12N)}, "3 x 10 male header: A3 (5 V), A2 (3.3 V), 7 expander pins, supply row")
for i, p in enumerate(("P0_7", "P1_0", "P1_3", "P1_4", "P1_5", "P1_6", "P1_7")):
    R("R%d" % (49 + 2 * i), "1k", "J12_" + p, p, "J12 series"); R("R%d" % (50 + 2 * i), "10k", p, "3V3P", "J12 pull-up")
for tb, name, rs, rp, p in (("TB5", "ON/OFF", "R25", "R26", "P0_3"), ("TB6", "START", "R27", "R28", "P0_0"),
                            ("TB7", "SELECT", "R29", "R30", "P0_1"), ("TB8", "STEAM", "R31", "R32", "P0_2")):
    CONN(tb, name, 2, XH2RA, [tb + "_SIG", "GND"], "JST XH S2B-XH-A: dry contact SIG / GND")
    R(rs, "1k", tb + "_SIG", p, "series"); R(rp, "10k", p, "3V3P", "pull-up")
C("C11", "100n", "P0_3", "GND", descr="ON/OFF line")
for j, p, r in (("J13", "P0_4", (37, 38, 39)), ("J14", "P0_5", (40, 41, 42))):
    CONN(j, "IN 5V " + p, 3, XH3, ["+5V", j + "_SIG", "GND"], "spare input, 5 V sensor")
    R("R%d" % r[0], "4.7k", "+5V", j + "_SIG", "pull-up to +5V"); R("R%d" % r[1], "10k", j + "_SIG", p, "series")
    R("R%d" % r[2], "18k", p, "GND", "divider")
CONN("J15", "IN 3V3 P0_6", 3, XH3, ["3V3P", "J15_SIG", "GND"], "spare input, 3.3 V sensor")
R("R43", "1k", "J15_SIG", "P0_6", "series"); R("R44", "10k", "P0_6", "3V3P", "pull-up")
for tb, q_, p, rb, rd, dd in (("TB9", "Q4", "P1_1", "R45", "R46", "D2"), ("TB10", "Q5", "P1_2", "R47", "R48", "D3")):
    o = tb + "_OUT"
    CONN(tb, "OUT " + p, 2, XH2, ["+5V", o], "spare 5 V output, + / -")
    NPN(q_, o, tb + "_B", "GND", "spare output stage")
    R(rb, "470", p, tb + "_B", "base series (470 since 2026-12-17)"); R(rd, "10k", tb + "_B", "GND", "base to GND")
    part(dd, "1N4148", "Device:D", DO35, {"1": "+5V", "2": o}, "flyback: cathode on +5V")

# ================================================================= schematic
today = datetime.date.today().isoformat()
kigen.write_schematic(SCH, "interconnect", parts, "Coffee machine: interconnect board", REV, today, SYM_LOCAL,
                      power_flags=("+5V", "GND", "3V3P"),
                      comments=("Nets: docs/carrier_spec.md; positions: tools/interconnect_placement.py",
                                "Generated by build_interconnect.py: edit the table there, not this sheet"))
print("schematic written")

# ================================================================= project settings (as the carrier's) and library tables
pro = json.load(open(PRO, encoding="utf-8"))
pro["board"]["design_settings"]["rule_severities"]["lib_footprint_mismatch"] = "ignore"
pro["board"]["design_settings"]["rules"]["min_text_height"] = 0.8
json.dump(pro, open(PRO, "w", encoding="utf-8", newline="\n"), indent=2)
open(os.path.join(HERE, "fp-lib-table"), "w", encoding="utf-8", newline="\n").write(
    '(fp_lib_table\n\t(version 7)\n\t(lib (name "coffee")(type "KiCad")(uri "${KIPRJMOD}/../lib/coffee.pretty")(options "")'
    '(descr "footprints shared by the two boards (lib/make_footprints.py)"))\n)\n')
open(os.path.join(HERE, "sym-lib-table"), "w", encoding="utf-8", newline="\n").write(
    '(sym_lib_table\n\t(version 7)\n\t(lib (name "interconnect")(type "KiCad")(uri "${KIPRJMOD}/interconnect.kicad_sym")(options "")'
    '(descr "interconnect board parts (written by build_interconnect.py)"))\n)\n')

# ================================================================= board: empty the old one, keep its settings
board = pcbnew.LoadBoard(PCB)
for fp in list(board.GetFootprints()): board.RemoveNative(fp)
for t in list(board.GetTracks()): board.RemoveNative(t)
for z in list(board.Zones()): board.RemoveNative(z)
for dr in list(board.GetDrawings()): board.RemoveNative(dr)
kigen.add_footprints(pcbnew, board, parts, FP_LOCAL)
def pl(ref, pa, a, pb=None, b=None, tol=0.06): return kigen.place2(pcbnew, board, OX, OY, ref, pa, a, pb, b, tol)
def padxy(ref, n):
    p = board.FindFootprintByReference(ref).FindPadByNumber(n).GetPosition()
    return (round(pcbnew.ToMM(p.x) - OX, 2), round(pcbnew.ToMM(p.y) - OY, 2))
def fbox(ref):
    bb = board.FindFootprintByReference(ref).GetCourtyard(pcbnew.F_CrtYd).BBox()
    return tuple(round(v, 2) for v in (pcbnew.ToMM(bb.GetX()) - OX, pcbnew.ToMM(bb.GetY()) - OY, pcbnew.ToMM(bb.GetRight()) - OX, pcbnew.ToMM(bb.GetBottom()) - OY))

# ---------------------------------------------------------------- positions: tools/interconnect_placement.py (its names in comments)
pl("J5", "1", (11.73, 8.17), "2", (14.27, 8.17))                       # J20X 13.0, J20Y 19.6: odd row x 11.73, pin 1 at the top
pl("J9", "1", (11.86, 39.09), "4", (11.86, 39.09 + 3 * 2.54))          # pss4_ra_left: face towards the left edge
pl("TB1", "1", (9.8, 52.25), "2", (9.8, 54.75))                        # xh_ra(9.8, 52.25, side -1)
pl("C12", "1", (15.0, 38.0), "2", (15.0, 40.54))
pl("C17", "1", (15.75 - 1.25, 54.0), "2", (15.75 + 1.25, 54.0))        # square pad = + on the left
pl("C18", "1", (13.9, 59.6), "2", (16.44, 59.6))
pl("U4", "1", (26.35, 16.44), "11", (51.75, 16.44))                   # AX0 20, AY0 1.2: JP1 at Eagle y 2.54, JP7 at 15.24
for i in range(14):                                                    # under U4, pad 1 at the top
    x = 39.05 + (i - 6.5) * 2.9; pl("R%d" % (49 + i), "1", (x, 10.09 - 3.81), "2", (x, 10.09 + 3.81))
pl("U5", "1", (32.4 - 4.5 * 2.54, 36.0), "10", (32.4 + 4.5 * 2.54, 36.0))  # UPY 36.0, row centred on x 32.4, VDD on the left
for i, ref in enumerate(["R33", "R34", "R35", "R36"]):
    x = 25.9 + i * 3.0; pl(ref, "1", (x, 25.8 - 3.81), "2", (x, 25.8 + 3.81))
for ref, x in (("R66", 19.9), ("R67", 22.9), ("R65", 37.8)):
    pl(ref, "1", (x, 25.8 - 3.81), "2", (x, 25.8 + 3.81))
for ref, x in (("C16", 19.3), ("C9", 25.65), ("C10", 32.05), ("C15", 38.4)):
    pl(ref, "1", (x, 32.4), "2", (x + 2.54, 32.4))
for ref, x in (("J6", 18.3), ("J7", 29.0), ("J8", 40.3)):              # field row y 46, pin 1 on the left
    pl(ref, "1", (x - 2.5, 46.0), "3", (x + 2.5, 46.0))
for k in range(3):
    cx = 50.5 + k * 9.0
    pl("TB%d" % (k + 2), "1", (cx - 1.25, 46.0), "2", (cx + 1.25, 46.0))
    pl("Q%d" % (k + 1), "1", (cx - 1.5, 36.0 - 2.54), "3", (cx - 1.5, 36.0 + 2.54))      # C at the back
    pl("R%d" % (22 + k), "1", (cx + 2.9, 36.0 - 3.81), "2", (cx + 2.9, 36.0 + 3.81))
pl("J10", "1", (49.9, 25.0), "4", (49.9 + 3 * 2.54, 25.0))
pl("J11", "1", (61.5, 25.0), "4", (61.5 + 3 * 2.54, 25.0))
pl("JP1", "1", (60.3, 15.2), "3", (62.9, 15.2))                          # moved 2026-12-17 (KiCad): under the logo, room for J10 / J11 names
pl("C14", "1", (66.4, 29.8), "2", (68.94, 29.8))
pl("R63", "1", (56.2 - 3.81, 20.25), "2", (56.2 + 3.81, 20.25))
pl("R64", "1", (66.8 - 3.81, 20.25), "2", (66.8 + 3.81, 20.25))
pl("C13", "1", (49.3, 29.8), "2", (49.3 + 2.5, 29.8))                  # + on the left (3V3P)
pl("J12", "1", (75.6, 23.6 - 2 * 2.54), "3", (75.6 + 5.08, 23.6 - 2 * 2.54))   # J13X 75.6, A3 row at the top
# right-hand column (right-angle XH, face towards the right edge): with the face at +x, pin 1 of an S2B is the LOWER one
CY = {"TB6": 12.25, "TB5": 27.4, "TB8": 42.6, "TB7": 57.75}
for tb, cy in CY.items():
    pl(tb, "1", (90.2, cy + 1.25), "2", (90.2, cy - 1.25))
pl("R27", "1", (80.5 - 3.81, 4.0), "2", (80.5 + 3.81, 4.0)); pl("R28", "1", (80.5 - 3.81, 7.4), "2", (80.5 + 3.81, 7.4))
for tb_above, rs, rp in (("TB6", "R25", "R26"), ("TB5", "R31", "R32"), ("TB8", "R29", "R30")):
    y = CY[tb_above]
    pl(rs, "1", (93.0 - 3.81, y + 5.9), "2", (93.0 + 3.81, y + 5.9)); pl(rp, "1", (93.0 - 3.81, y + 9.3), "2", (93.0 + 3.81, y + 9.3))
pl("C11", "1", (85.4, 10.0), "2", (85.4, 12.54))
# bottom row of spares
for j, cx, rr in (("J13", 23.8, ("R37", "R38", "R39")), ("J14", 37.0, ("R40", "R41", "R42"))):
    pl(j, "1", (cx - 2.5, 66.0), "3", (cx + 2.5, 66.0))
    for k, rn in enumerate(rr):
        x = cx - 3.0 + k * 3.0; pl(rn, "1", (x, 55.6 - 3.81), "2", (x, 55.6 + 3.81))
pl("J15", "1", (46.5, 66.0), "3", (51.5, 66.0))
pl("R43", "1", (47.5, 55.6 - 3.81), "2", (47.5, 55.6 + 3.81)); pl("R44", "1", (50.5, 55.6 - 3.81), "2", (50.5, 55.6 + 3.81))
for tb, x0, q_, rb, rd, dd in (("TB9", 57.0, "Q4", "R45", "R46", "D2"), ("TB10", 74.0, "Q5", "R47", "R48", "D3")):
    pl(tb, "1", (x0 + 6.0 - 1.25, 66.0), "2", (x0 + 6.0 + 1.25, 66.0))
    pl(q_, "1", (x0 + 0.5, 56.3 - 2.54), "3", (x0 + 0.5, 56.3 + 2.54))
    pl(rb, "1", (x0 + 5.9, 55.6 - 3.81), "2", (x0 + 5.9, 55.6 + 3.81))
    pl(rd, "1", (x0 + 8.9, 55.6 - 3.81), "2", (x0 + 8.9, 55.6 + 3.81))
    pl(dd, "1", (x0 + 11.9, 55.6 - 3.81), "2", (x0 + 11.9, 55.6 + 3.81))           # cathode (pad 1) at the top, towards +5V

# ---------------------------------------------------------------- courtyards: body and pads + 0.25 mm
# The library courtyards keep 0.5 mm round the connectors; the spec asks for 0.5 mm between two bodies (interconnect_placement.py
# --check). Every library part gets a courtyard = outline of its F.Fab body and its pads + a margin (below). The two
# raised modules keep the courtyard of their sockets (low parts stand under them), J12 and H5 keep theirs (coffee.pretty).
KEEP_CRTYD = ("U4", "U5", "J12")
for fp in board.GetFootprints():
    if fp.GetReference() in KEEP_CRTYD: continue
    # small passives (R, C, D): 0.15 mm (KiCad's DIN0207 body is 2.5 mm across, the maximum; the rows under U4 / U5 are at a
    # 2.9 / 3.0 mm pitch by decision, bodies 0.4 / 0.5 mm apart at that size; the tantalum corner of C13 is 0.39 mm from a pad of
    # R22); connectors and transistors 0.25 mm. Measured from the middle of the F.Fab lines (their 0.1 mm stroke is not body).
    m_ = pcbnew.FromMM(0.15 if fp.GetReference()[0] in "RCD" else 0.25)
    sp = pcbnew.SHAPE_POLY_SET()                      # the true outline (round bodies stay round), not a bounding box
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_Fab and g.GetClass() == "PCB_SHAPE":
            g.TransformShapeToPolygon(sp, pcbnew.F_Fab, m_ - g.GetWidth() // 2, pcbnew.FromMM(0.005), pcbnew.ERROR_OUTSIDE)
    for pd in fp.Pads():
        pd.TransformShapeToPolygon(sp, pcbnew.F_Cu, m_, pcbnew.FromMM(0.005), pcbnew.ERROR_OUTSIDE)
    sp.Simplify()
    for g in list(fp.GraphicalItems()):
        if g.GetLayer() == pcbnew.F_CrtYd: fp.RemoveNative(g)
    for k in range(sp.OutlineCount()):              # outer outlines only: the inside of a body outline is part of the body
        one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(sp.Outline(k))
        r = pcbnew.PCB_SHAPE(fp); r.SetShape(pcbnew.SHAPE_T_POLY); r.SetLayer(pcbnew.F_CrtYd); r.SetWidth(pcbnew.FromMM(0.05))
        r.SetFilled(False); r.SetPolyShape(one); fp.Add(r)
board.BuildConnectivity()
board.FindFootprintByReference("JP1").SetAttributes(board.FindFootprintByReference("JP1").GetAttributes() & ~pcbnew.FP_EXCLUDE_FROM_BOM)
board.FindFootprintByReference("R64").SetDNP(True)

# ---------------------------------------------------------------- checks of the placement
CHECK = [("U4", "12", (51.75, 3.74)), ("U4", "22", (26.35, 3.74)), ("J5", "20", (14.27, 31.03)), ("J12", "30", (80.68, 41.38)),
         ("U5", "10", (43.83, 36.0))]
for ref, n, (x, y) in CHECK:
    px_, py_ = padxy(ref, n)
    assert abs(px_ - x) < 0.03 and abs(py_ - y) < 0.03, "%s pad %s at %s, expected %s" % (ref, n, (px_, py_), (x, y))
for ref in ("J9", "TB1"):                                            # bodies towards the left edge
    bx = fbox(ref); assert bx[0] < 1.0 and bx[2] < padxy(ref, "1")[0] + 3.5, "%s must open to the left: %s" % (ref, bx)
for ref in CY:                                                      # bodies towards the right edge
    bx = fbox(ref); assert bx[2] > 99.0 and bx[0] > 87.0, "%s must open to the right: %s" % (ref, bx)
print("courtyards: J9", fbox("J9"), "TB1", fbox("TB1"), "TB6", fbox("TB6"), "J6", fbox("J6"), "Q1", fbox("Q1"))

# ---------------------------------------------------------------- outline 100 x 70, rounded corners 2.5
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
seg(RR, 0, BW - RR, 0); seg(BW, RR, BW, BH - RR); seg(BW - RR, BH, RR, BH); seg(0, BH - RR, 0, RR)
arc(RR, RR, 0, RR, RR, 0); arc(BW - RR, RR, BW - RR, 0, BW, RR)
arc(BW - RR, BH - RR, BW, BH - RR, BW - RR, BH); arc(RR, BH - RR, RR, BH, 0, BH - RR)

# ---------------------------------------------------------------- holes: four 4.0 mm for the AHS 4,8 spacers (base 7.1 mm), U5 spacer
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
    circle(x, y, head_r)
for i, (x, y) in enumerate([(4.0, 4.0), (96.0, 4.0), (4.0, 66.0), (96.0, 66.0)]):
    hole(i + 1, x, y, 4.0, "4.0 mm hole, adhesive spacer AHS 4,8 (base 7.1 mm)", 3.55)
h5 = pcbnew.FootprintLoad(FP_LOCAL["coffee"], "ADS1115_SpacerHole_5.2x5.2mm_R1.6")
h5.SetFPID(pcbnew.LIB_ID("coffee", "ADS1115_SpacerHole_5.2x5.2mm_R1.6")); h5.SetReference("H5"); h5.SetValue("U5 spacer hole")
h5.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY)
U5HX, U5HY = 32.4 + 4.5 * 2.54, 36.0 - 10.46                           # under the module's right hole (pin 10 side)
h5.SetPosition(P(U5HX, U5HY)); h5.Reference().SetVisible(False); board.Add(h5)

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
for fp in board.GetFootprints():                                      # ceramic discs: pads 1.5 mm so that the 0.8 mm name fits
    if str(fp.GetFPID().GetLibItemName()).startswith("C_Disc_D5.0mm_W2.5mm_P2.50mm"):
        for pd in fp.Pads(): pd.SetSize(pcbnew.VECTOR2I(mm(1.5), mm(1.5)))
# names of the resistors, capacitors and diodes: under the part, along it (as on the carrier)
for fp in board.GetFootprints():
    ref = fp.GetReference()
    if ref[0] in "RCD" and ref[1:].isdigit() and ref != "C17":
        x, y = body_centre(ref)
        pads = [p.GetPosition() for p in fp.Pads()]
        vertical = abs(pads[0].x - pads[1].x) < abs(pads[0].y - pads[1].y)
        if ref[0] in "RD":
            ref_at(ref, x, y, 90 if vertical else 0)
        else:
            ref_at(ref, x, y, 0 if vertical else 90)
            r_ = fp.Reference(); bb = r_.GetEffectiveTextShape().BBox()
            cx_, cy_ = pcbnew.ToMM(bb.Centre().x) - OX, pcbnew.ToMM(bb.Centre().y) - OY
            r_.SetPosition(P(2 * x - cx_, 2 * y - cy_))
for d in ("D2", "D3"):                                               # no "K" text (the band marks the cathode)
    fp = board.FindFootprintByReference(d)
    for it in list(fp.GraphicalItems()):
        if it.GetClass() == "PCB_TEXT" and it.GetText() == "K": fp.RemoveNative(it)
for ref in ("Q1", "Q2", "Q3", "Q4", "Q5"):                            # transistor names under the part
    x, y = padxy(ref, "2"); ref_at(ref, x + 1.9, y, 90)
HIDE = ["U4", "U5", "J5", "J6", "J7", "J8", "J9", "J10", "J11", "J12", "J13", "J14", "J15", "JP1", "H1", "H2", "H3", "H4", "H5"]
HIDE += ["TB%d" % i for i in range(1, 11)]
for ref in HIDE:
    board.FindFootprintByReference(ref).Reference().SetVisible(False)

# J5 pin names: they do not fit round the shroud (12 mm against 8.5 mm to the edge): left of the shroud, one line per pin pair,
# the odd pin (left row) on the left, the even pin (right row) on the right, under the ribbon (read it with the ribbon unplugged)
for k in range(10):
    y = 8.17 + k * 2.54
    legend(4.35, y, RIBBON[2 * k], "r"); legend(4.85, y, RIBBON[2 * k + 1], "l")
legend(4.6, 33.0, "19  20"); legend(13.3, 1.0, "J5 RIBBON"); legend(13.3, 2.05, "red wire = pin 1")
# J9 / TB1 (open to the left edge): pin names on the body, title along the edge
for i, nm in enumerate(["3V3P", "GND", "SDA", "SCL"]):
    legend(5.3, 39.09 + i * 2.54, nm, "r")                             # left of the mating face line
legend(1.6, 42.9, "J9 DIMMER", "c", 90)
for i, nm in enumerate(["+5V", "GND"]):
    legend(8.1, 52.25 + i * 2.5, nm, "r")
legend(1.6, 53.5, "TB1 5V IN", "c", 90)
# right-hand column (open to the right edge): pin names on the body (pin 1 = SIG is the lower pad), title in two lines
for tb, cy in CY.items():
    legend(91.6, cy + 1.25, "SIG", "l"); legend(91.6, cy - 1.25, "GND", "l")
    nm = {"TB6": "START", "TB5": "ON/OFF", "TB8": "STEAM", "TB7": "SELECT"}[tb]
    legend(96.8, cy - 0.6, tb); legend(96.8, cy + 0.6, nm)
# field row: pin names above, title below
for ref, x, title in (("J6", 18.3, "J6 PRESSURE"), ("J7", 29.0, "J7 FLOW IN"), ("J8", 40.3, "J8 FLOW OUT")):
    for i, nm in enumerate(["+5V", "SIG", "GND"]):
        legend(x + (i - 1) * 2.5, 42.6, nm)
    legend(x, 50.25, title)
for k, (tb, title) in enumerate((("TB2", "TB2 PUMP"), ("TB3", "TB3 BOILER"), ("TB4", "TB4 VALVE"))):
    cx = 50.5 + k * 9.0
    legend(cx - 1.25, 42.6, "+5V"); legend(cx + 1.25, 42.6, "-")
    legend(cx, 50.25, title)
for k in range(5):                                                   # C / B / E next to each transistor
    ref = "Q%d" % (k + 1); x, y = padxy(ref, "1")
    for j, nm in enumerate("CBE"):
        legend(x - 2.2, y + j * 2.54, nm, "r")
# J10 / J11: pin names inside the body (odd pins above the row, even pins below: TRIG D0 / ECHO D1 are wider than the pitch), titles
# under the bodies (between C13 and C14)
for ref, x0, names in (("J10", 49.9, ["3V3P", "SCL", "SDA", "GND"]), ("J11", 61.5, ["VCC", "TRIG D0", "ECHO D1", "GND"])):
    for i, nm in enumerate(names):
        if nm == "3V3P": legend(x0 - 1.0, 25.0 - 1.85, nm, "l")                # wider: clear of the left side of the body
        else: legend(x0 + i * 2.54, 25.0 - 1.85 if i % 2 == 0 else 25.0 + 2.05, nm)
legend(56.0, 29.0, "J10"); legend(56.0, 30.2, "I2C")
legend(62.3, 29.0, "J11"); legend(62.3, 30.2, "LEVEL")
# JP1 under the logo (pad 1 = +5V on the left, pad 3 = 3V3P on the right), its rule under it
legend(59.5, 15.2, "5V", "r"); legend(63.7, 15.2, "3V3", "l")
legend(61.6, 17.15, "5V: 1-2 + R64"); legend(61.6, 18.15, "3V3: 2-3, no R64")   # 2026-12-17: 0.3 mm lower, clear of the JP1 arrow
legend(57.4, 15.2, "JP1", "r")
# J12: column heads, row names on the right, supplies of the ADC rows on the left (A3 = +5 V, set apart by a line)
JX, JY = 75.6, 18.52
for c_, lab in enumerate(("V+", "SIG", "GND")):
    legend(JX + c_ * 2.54, JY - 1.9, lab)
legend(JX + 2.54, JY - 3.3, "J12 free pins + ADC")
for r_, nm in enumerate(["A3 5V", "A2 3V3", "P0_7", "P1_0", "P1_3", "P1_4", "P1_5", "P1_6", "P1_7", "PWR"]):
    legend(JX + 6.6, JY + r_ * 2.54, nm, "l")
legend(JX - 1.7, JY, "+5V", "r"); legend(JX - 1.7, JY + 2.54, "3V3", "r")
seg(JX - 1.15, JY + 1.27, JX + 6.23, JY + 1.27, pcbnew.F_SilkS, 0.2)          # A3 (+5 V supply) apart from A2
seg(JX - 1.15, JY + 8.5 * 2.54, JX + 6.23, JY + 8.5 * 2.54, pcbnew.F_SilkS, 0.2)   # supply row apart
legend(JX + 2.54, JY + 9 * 2.54 + 2.2, "3V3P +5V GND")
# spares: pin names above, title under the plug row
for ref, cx, labs, title in (("J13", 23.8, ["+5V", "SIG", "GND"], "J13 IN1 5V P0_4"), ("J14", 37.0, ["+5V", "SIG", "GND"], "J14 IN2 5V P0_5"),
                             ("J15", 49.0, ["3V3P", "SIG", "GND"], "J15 IN3 3V3P P0_6")):
    for i, nm in enumerate(labs):
        if nm == "3V3P": legend(cx - 2.5 + 1.1, 62.4, nm, "r")              # wider: right-aligned on its pad
        else: legend(cx + (i - 1) * 2.5, 62.4, nm)
    legend(cx, 60.9, title)
for ref, cx, title in (("TB9", 63.0, "TB9 OUT1 P1_1"), ("TB10", 80.0, "TB10 OUT2 P1_2")):
    legend(cx - 1.25, 62.4, "+5V"); legend(cx + 1.25, 62.4, "-")
    legend(cx, 60.9, title)
# modules: pin names of the sockets (two staggered lines), name by pin 1
for i in range(11):
    x, y = padxy("U4", str(i + 1))
    if i == 10: legend(x + 0.65, y + 2.1, AW_PINS[i], "r")                # P0_0: clear of R63
    else: legend(x, y + (2.1 if i % 2 == 0 else 3.1), AW_PINS[i])
    x, y = padxy("U4", str(12 + i)); legend(x, y - (1.9 if i % 2 == 0 else 2.85), AW_PINS[11 + i])
legend(24.3, 16.44, "U4", "r")
for i in range(10):
    x, y = padxy("U5", str(i + 1)); legend(x, y + (2.1 if i % 2 == 0 else 3.1), ADS_PINS[i])
legend(19.4, 36.0, "U5", "r")

# ---------------------------------------------------------------- footprint silkscreen made plain where texts sit on the bodies
for fp in board.GetFootprints():
    name = str(fp.GetFPID().GetLibItemName())
    if name.startswith("JST_XH"):                          # JST XH: only the body outline (the library draws the inside details)
        xs, ys = [], []
        for g in list(fp.GraphicalItems()):
            if g.GetLayer() == pcbnew.F_Fab and g.GetClass() == "PCB_SHAPE":
                bb = g.GetBoundingBox(); xs += [bb.GetX(), bb.GetRight()]; ys += [bb.GetY(), bb.GetBottom()]
            if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "PCB_SHAPE": fp.RemoveNative(g)
        r = pcbnew.PCB_SHAPE(fp); r.SetShape(pcbnew.SHAPE_T_RECT); r.SetLayer(pcbnew.F_SilkS); r.SetWidth(mm(0.12))
        r.SetStart(pcbnew.VECTOR2I(min(xs) - mm(0.06), min(ys) - mm(0.06))); r.SetEnd(pcbnew.VECTOR2I(max(xs) + mm(0.06), max(ys) + mm(0.06)))
        fp.Add(r)
c17 = board.FindFootprintByReference("C17"); c = c17.GetPosition()            # C17: circle and "+" only, no hatching
cc = board.FindFootprintByReference("C17").FindPadByNumber("1").GetPosition()
cx_, cy_ = (c17.FindPadByNumber("1").GetPosition().x + c17.FindPadByNumber("2").GetPosition().x) / 2, c17.FindPadByNumber("1").GetPosition().y
for g in list(c17.GraphicalItems()):                      # (the library "+" sat on TB1's outline: drawn again inside the circle)
    if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "PCB_SHAPE" and g.GetShape() == pcbnew.SHAPE_T_SEGMENT:
        c17.RemoveNative(g)
ref_at("C17", 15.75, 56.0)
legend(14.5, 52.0, "+", size=1.0)
j5 = board.FindFootprintByReference("J5")                 # J5: pin 1 triangle left of the shroud would sit on the pin names
for g in list(j5.GraphicalItems()):
    if g.GetLayer() == pcbnew.F_SilkS and g.GetBoundingBox().GetRight() < mm(OX + 8.4): j5.RemoveNative(g)
for ref in ("J10", "J11"):                                 # the pin 1 line under the body: the square pad marks pin 1
    fp = board.FindFootprintByReference(ref); py = fp.FindPadByNumber("1").GetPosition().y
    for g in list(fp.GraphicalItems()):
        if g.GetLayer() == pcbnew.F_SilkS and g.GetShape() == pcbnew.SHAPE_T_SEGMENT and g.GetBoundingBox().GetY() > py + mm(3.2):
            fp.RemoveNative(g)
# logo with "Rev 1.0" under it (no board name, as on the carrier): free area right of U4, left of R27 / R28, above JP1
LOGO_PNG = os.path.join(HERE, "coffee_logo.png")
from PIL import Image
LGX, LGY, LGW = 58.6, 1.2, 14.0
lgh = LGW * Image.open(LOGO_PNG).size[1] / Image.open(LOGO_PNG).size[0]
kigen.add_logo(pcbnew, board, OX, OY, LOGO_PNG, LGX, LGY, LGW)
legend(LGX + LGW / 2, LGY + lgh + 0.85, "Rev %s" % REV)

pcbnew.SaveBoard(PCB, board)
kigen.set_netclasses(PRO, [("Power5V", 0.6, 0.2, ["/+5V"]), ("Power3V3", 0.4, 0.2, ["/3V3P"])])
print("board saved:", len(parts), "parts")
