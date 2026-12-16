import os
# -*- coding: utf-8 -*-
# Connection schematic of the carrier board and its interconnect board. References renumbered without gaps on 2026-12-16
# (docs/decisions.md): carrier first, then the interconnect board. KiCad still uses the former names.
from PIL import Image, ImageDraw, ImageFont
S = 2
W, H = 1800, 1740
im = Image.new('RGB', (W * S, H * S), (248, 248, 244))
d = ImageDraw.Draw(im)

def F(sz, b=False):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('arialbd' if b else 'arial'), int(sz * S))
def R(x0, y0, x1, y1, **k): d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], **k)
def RR(x0, y0, x1, y1, r, **k): d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, **k)
def E(x0, y0, x1, y1, **k): d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], **k)
def L(pts, c, w=3): d.line([(x * S, y * S) for x, y in pts], fill=c, width=int(w * S), joint='curve')
def T(x, y, s, f, c=(30, 30, 36), a='mm'): d.text((x * S, y * S), s, font=f, fill=c, anchor=a)

INK = (30, 30, 36); GRY = (110, 110, 116); RED = (200, 40, 40); BLU = (30, 90, 170); GRN = (20, 120, 60)
ORG = (214, 110, 20); BRN = (140, 90, 40); YEL = (200, 160, 0); VIO = (110, 70, 170)
MAG = (196, 40, 130)                # AW9523 expander lines
TEAL = (20, 130, 140)               # ADS1115 (analog)

T(W / 2, 36, "Carrier board: connection schematic (XIAO ESP32-S3 Plus; interconnect board with the AW9523 and the ADS1115)", F(29, True))
T(W / 2, 74, "Concept schematic, references of 2026-12-16 (KiCad still has the former names). Through-hole parts, except the XIAO soldered flat.", F(19), GRY)

# ================================================================ 1. connectors
def pin(x, y, label, fill, size=15, w=84, h=44, txt=(255, 255, 255)):
    RR(x, y, x + w, y + h, 6, fill=fill, outline=(20, 20, 24), width=2)
    T(x + w / 2, y + h / 2, label, F(size, True), txt)

DK = (60, 60, 66); LG = (150, 150, 156)
def head(x, y, title, sub=None):
    T(x, y, title, F(22, True), INK, 'lm')
    if sub:
        T(x, y + 28, sub, F(15), GRY, 'lm')

# ---- J4: keyed 2 x 10 box header, the 20-wire ribbon to the interconnect board (J5 there)
head(60, 118, "J4: keyed 2 x 10 box header, 20-wire ribbon to the interconnect board (J5)")
odd = [("1 +5V", RED), ("3 +5V", RED), ("5 GND", DK), ("7 BOIL", ORG), ("9 GND", DK), ("11 GND", DK), ("13 GND", DK), ("15 TRIG", BLU), ("17 3V3P", RED), ("19 GND", DK)]
even = [("2 +5V", RED), ("4 GND", DK), ("6 PUMP", BRN), ("8 VALV", YEL), ("10 SDA", VIO), ("12 SCL", VIO), ("14 INT", MAG), ("16 ECHO", BLU), ("18 F.IN", BLU), ("20 F.OUT", BLU)]
for i, (lab, col) in enumerate(odd):
    pin(60 + i * 76, 150, lab, col, 11, 72, 36)
for i, (lab, col) in enumerate(even):
    pin(60 + i * 76, 190, lab, col, 11, 72, 36)
T(60, 246, "IDC plugs, red wire on pin 1; wire n = pin n; same numbering on J5 of the interconnect board. Supply: 3 x +5 V, 6 x GND.", F(14), GRY, 'lm')
T(60, 268, "Carrier: R1-R3 1 k (SSR), R20 / R21 100 Ω (I2C), R19 INT, R13 / R14 1 k (TRIG / ECHO), R6-R11, C3, C4 (flows 18 / 20).", F(14), BLU, 'lm')

# ---- the interconnect board (in the machine, next to the SSRs, the switches, the dimmer and the supply)
head(60, 306, "Interconnect board (100 x 70 mm): TB1-TB10, J5-J15, U4, U5",
     "Q1-Q3 (R22-R24), controls R25-R32; TB = JST XH 2-pin (TB1, TB5-TB8 right angle)")
tbs = [("TB1 +5V | GND", RED), ("TB2 pump + | −", BRN), ("TB3 boiler + | −", ORG), ("TB4 valve + | −", YEL),
       ("TB5 ON/OFF | GND", MAG), ("TB6 start | GND", MAG), ("TB7 select | GND", MAG), ("TB8 steam | GND", MAG)]
for i, (lab, col) in enumerate(tbs):
    pin(60 + (i % 4) * 186, 360 + (i // 4) * 44, lab, col, 12, 180, 38)
groups = [("J9 dimmer (PSS 254 RA)", 60, [("3V3P", RED), ("GND", DK), ("SDA", VIO), ("SCL", VIO)]),
          ("J10 I2C (PSS 254)", 322, [("3V3P", RED), ("SCL", VIO), ("SDA", VIO), ("GND", DK)]),
          ("J11 LEVEL (PSS 254)", 584, [("VCC", RED), ("TRIG", BLU), ("ECHO", BLU), ("GND", DK)])]
for name, x, labs in groups:
    for i, (lab, col) in enumerate(labs):
        pin(x + i * 62, 466, lab, col, 11, 58, 30)
    T(x, 454, name, F(12, True), INK, 'lm')
T(60, 516, "J11 VCC by JP1: 2-3 = 3V3P (HC-SR04P, chosen: R63 fitted, R64 out); 1-2 = +5 V (HC-SR04: + R64 18 k). C14 100 nF.", F(14), GRY, 'lm')
T(60, 538, "Spares: J13 / J14 +5V | SIG | GND (R37-R42: 4.7 k to +5 V, 10 k + 18 k, P0_4 / P0_5); J15 3V3P | SIG | GND (R43 1 k,", F(14), GRY, 'lm')
T(60, 560, "R44 10 k, P0_6); TB9 / TB10 +5V | − (Q4 / Q5 on P1_1 / P1_2, D2 / D3 1N4148); J12 3 x 10 (R49-R62; ADC rows R65-R67).", F(14), GRY, 'lm')

# ---- JST XH: J3 on the carrier, J6 to J8 on the interconnect board
head(60, 594, "J3 encoder (PSS 254, carrier); JST XH: J6, J7 / J8")
for k, (name, x, yy) in enumerate([("J3  encoder", 60, 622), ("J7  flow In (J4 18)", 470, 622), ("J8  flow Out (J4 20)", 60, 680), ("J6  pressure (U5 A0)", 470, 680)]):
    labs = [("GA", GRN), ("GB", GRN), ("3V3P", RED), ("GND", DK)] if k == 0 else [("+5 V", RED), ("signal", BLU), ("GND", DK)]
    for i, (lab, col) in enumerate(labs):
        pin(x + i * 72, yy, lab, col, 13, 68, 40)
    T(x + len(labs) * 72 + 8, yy + 20, name, F(15, True), INK, 'lm')
T(60, 738, "J3 in the module's order (GA, GB, VCC, GND). Check the wire order of every XH and PSS cable (X10).", F(14), RED, 'lm')

# ---- J1
head(60, 790, "J1: 2 x 4 socket for your FPC adapter board (8 pins)", "odd row 1, 3, 5, 7 on the FPC connector side, even row 2, 4, 6, 8 behind; connector towards the front wall")
fpc_top = [("1", "BLK"), ("3", "DC"), ("5", "SDA"), ("7", "VCC")]
fpc_bot = [("2", "CS"), ("4", "RES"), ("6", "SCL"), ("8", "GND")]
for i, (n, sg) in enumerate(fpc_top):
    pin(60 + i * 96, 850, "%s  %s" % (n, sg), (60, 110, 170), 14, 90)
for i, (n, sg) in enumerate(fpc_bot):
    pin(60 + i * 96, 900, "%s  %s" % (n, sg), (60, 110, 170), 14, 90)
T(60, 950, "Display module order BLK, CS, DC, RES, SDA, SCL, VCC, GND (photo); straight ribbon assumed.", F(14), RED, 'lm')
T(60, 972, "SDA (GPIO 11), SCL (GPIO 12) via 33 Ω (R18, R17). CS 42, DC 9, RES GPIO 43 (R12 1 k), BLK GPIO 10 (PWM).", F(14), BLU, 'lm')

# ---- J2
head(60, 1000, "J2: 1 x 8 socket (standard height) for the MAX31865 module (U2)", "Adafruit order; VIN = 3V3P (U3); CS on GPIO 38; 3Vo, RDY unused; PT100 on a JST XH 2-pin right angle")
mx = [("VIN", RED), ("3Vo", LG), ("GND", DK), ("CLK", VIO), ("SDO", VIO), ("SDI", VIO), ("CS", VIO), ("RDY", LG)]
for i, (lab, col) in enumerate(mx):
    pin(60 + i * 88, 1060, lab, col, 14)

# ================================================================ 2. GPIO table
gx = 860
T(gx, 118, "XIAO ESP32-S3 Plus: pins (20 of 20 used)", F(22, True), INK, 'lm')
rows = [("5V", "+5 V rail through D1 (1N5819)", RED),
        ("D0 GPIO 1", "level sensor TRIG (R13, J4 15)", BLU), ("D1 GPIO 2", "level sensor ECHO (R14, J4 16)", BLU),
        ("D2 GPIO 3", "AW9523 INT (J4 14, R19 pull-up)", MAG), ("D3 / D4  4 / 5", "encoder A / B (R4, R5, J3)", GRN),
        ("D5 GPIO 6", "pump SSR command (R1, J4 6)", BRN), ("D8 GPIO 7", "boiler SSR command (R2, J4 7)", ORG), ("D9 GPIO 8", "valve SSR command (R3, J4 8)", YEL),
        ("D7 GPIO 44", "flow In (R6-R8, C3, J4 18)", BLU), ("D12 GPIO 39", "flow Out (R9-R11, C4, J4 20)", BLU),
        ("D10 GPIO 9", "display DC", VIO), ("D15 GPIO 42", "display CS", VIO), ("D16 GPIO 10", "display BLK, PWM", VIO),
        ("D6 GPIO 43", "display RES (R12; boot log pin)", VIO),
        ("D19/D18/D17", "SPI MOSI 11 / SCK 12 / MISO 13", VIO), ("D11 GPIO 38", "MAX31865 CS", VIO),
        ("D13 / D14", "I2C SDA 40 / SCL 41 (R20, R21, J4)", VIO)]
for i, (a, b, col) in enumerate(rows):
    y = 150 + i * 28
    RR(gx, y, gx + 180, y + 24, 5, fill=col, outline=(20, 20, 24), width=1)
    T(gx + 90, y + 12, a, F(13, True), (255, 255, 255))
    T(gx + 192, y + 12, b, F(14), INK, 'lm')
T(gx, 646, "AW9523 U4 (0x58), interconnect board: P0_0 start, P0_1 select,", F(14, True), MAG, 'lm')
T(gx, 666, "P0_2 steam, P0_3 ON/OFF (inputs, 10 k to 3V3P); spares J13-J15,", F(14), MAG, 'lm')
T(gx, 686, "TB9, TB10; J12: P0_7, P1_0, P1_3-P1_7. ADS1115 U5 (0x48): A0, A1; A2 3V3, A3 5V on J12.", F(14), MAG, 'lm')
T(gx, 706, "All AW9523 ports start as outputs at 0 at 0x58 (data sheet, table 1).", F(13), GRY, 'lm')

# ================================================================ 2b. input circuits (chains)
def box(x, y, w, h, label, fill=(250, 250, 240), col=INK, size=12):
    RR(x, y, x + w, y + h, 4, fill=fill, outline=col, width=2)
    T(x + w / 2, y + h / 2, label, F(size, True), col)
def shunt(x, y, label, dashed=False):
    L([(x, y), (x, y + 22)], INK, 2)
    box(x - 24, y + 22, 48, 22, label, col=GRY if dashed else INK)
    L([(x, y + 44), (x, y + 58)], INK, 2); T(x, y + 70, "GND", F(11, True))
def chain(x, y, title, src, res, end, shunts, col):
    T(x, y - 26, title, F(16, True), col, 'lm')
    box(x, y - 16, 92, 32, src, (232, 240, 252), BLU, 12)
    L([(x + 92, y), (x + 150, y)], col, 3)
    box(x + 150, y - 12, 56, 24, res)
    L([(x + 206, y), (x + 340, y)], col, 3)
    T(x + 352, y, end, F(13, True), col, 'lm')
    for sx, lab in shunts:
        shunt(x + sx, y, lab)
cy = 866
chain(gx, cy, "Select button (AW9523 P0_1): 10 k pull-up R30", "3V3P", "10 k", "P0_1", [(270, "push")], MAG)
chain(gx, cy + 120, "Pressure (interconnect): 4.5 V to 2.45 V, R33 / R34, C9", "J6 sensor", "10 k", "U5 A0", [(250, "12 k"), (320, "100 nF")], TEAL)
chain(gx, cy + 240, "5 V rail (same ratio: pressure = A0 / A1), R35 / R36, C10", "+5 V rail", "10 k", "U5 A1", [(250, "12 k"), (320, "100 nF")], RED)


# ================================================================ 3. circuits
cx0 = 1370
T(cx0, 118, "Circuits on the board", F(22, True), INK, 'lm')

# power
T(cx0, 160, "Power", F(17, True), RED, 'lm')
L([(cx0, 200), (cx0 + 180, 200)], RED, 3); T(cx0 - 6, 200, "J4 1-3", F(13, True), RED, 'rm')
L([(cx0 + 180, 200), (cx0 + 270, 200)], RED, 3)
T(cx0 + 300, 200, "+5 V board", F(14, True), RED, 'lm')
L([(cx0 + 215, 200), (cx0 + 215, 232)], RED, 2)
L([(cx0 + 205, 232), (cx0 + 225, 232)], INK, 3); L([(cx0 + 205, 240), (cx0 + 225, 240)], INK, 3)
L([(cx0 + 215, 240), (cx0 + 215, 262)], INK, 2); T(cx0 + 215, 276, "C1 220 µF + C2 100 nF", F(11, True))
# U3: LD1117V33, 3V3P for the modules (the XIAO keeps its own 3V3)
L([(cx0 + 70, 200), (cx0 + 70, 232)], RED, 2)
RR(cx0 + 20, 232, cx0 + 120, 266, 4, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 70, 243, "U3 LD1117V33", F(11, True)); T(cx0 + 70, 257, "C5 1 µF, C6 10 µF", F(10), GRY)
L([(cx0 + 120, 249), (cx0 + 150, 249)], RED, 3); T(cx0 + 154, 249, "3V3P", F(12, True), RED, 'lm'); T(cx0 + 20, 280, "3V3P: modules, U4, U5", F(10), GRY, 'lm')

T(cx0, 292, "D1 1N5819: +5 V board to the XIAO 5V pin", F(12, True), RED, 'lm')
T(cx0, 306, "USB with the machine on: harmless. USB alone: XIAO only", F(12), GRY, 'lm')

# SSR driver
T(cx0, 330, "SSR drive (x3): split by the ribbon", F(17, True), BRN, 'lm')
L([(cx0 + 78, 470), (cx0 + 78, 530)], GRY, 2); T(cx0 + 78, 462, "J4", F(11, True), GRY)
L([(cx0 + 20, 365), (cx0 + 250, 365)], RED, 3); T(cx0 + 262, 365, "+5 V", F(13, True), RED, 'lm')
RR(cx0 + 110, 385, cx0 + 200, 430, 6, fill=(232, 240, 252), outline=BLU, width=3); T(cx0 + 155, 400, "SSR", F(12, True), BLU); T(cx0 + 155, 417, "input + −", F(12, True), BLU)
L([(cx0 + 155, 365), (cx0 + 155, 385)], RED, 3)
L([(cx0 + 155, 430), (cx0 + 155, 470)], INK, 3)
E(cx0 + 125, 470, cx0 + 185, 530, outline=INK, width=3)
L([(cx0 + 140, 485), (cx0 + 140, 515)], INK, 4)
L([(cx0 + 140, 495), (cx0 + 165, 478), (cx0 + 165, 470), (cx0 + 155, 470)], INK, 3)
L([(cx0 + 140, 505), (cx0 + 165, 522), (cx0 + 165, 560)], INK, 3)
L([(cx0 + 165, 560), (cx0 + 165, 590)], INK, 3); T(cx0 + 165, 604, "GND", F(12, True))
L([(cx0 + 60, 500), (cx0 + 140, 500)], INK, 3)
RR(cx0 + 20, 488, cx0 + 60, 512, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 40, 500, "1 k", F(12, True))
L([(cx0 - 20, 500), (cx0 + 20, 500)], BRN, 3); T(cx0 - 28, 500, "GPIO", F(12, True), BRN, 'rm')
L([(cx0 + 100, 500), (cx0 + 100, 540)], INK, 2)
RR(cx0 + 88, 540, cx0 + 112, 575, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 100, 557, "10k", F(11, True))
L([(cx0 + 100, 575), (cx0 + 100, 590)], INK, 2); T(cx0 + 100, 604, "GND", F(12, True))
T(cx0 + 20, 628, "1 k (R1-R3) on the carrier; 10 k (R22-R24), PN2222A", F(13), GRY, 'lm')
T(cx0 + 20, 648, "(Q1-Q3) and SSR on the interconnect board (about 4.8 V)", F(13), GRY, 'lm')

# flow input
T(cx0, 700, "Flow sensor input (x2)", F(17, True), BLU, 'lm')
L([(cx0 + 20, 735), (cx0 + 250, 735)], RED, 3); T(cx0 + 262, 735, "+5 V", F(13, True), RED, 'lm')
L([(cx0 + 60, 735), (cx0 + 60, 765)], RED, 2)
RR(cx0 + 48, 765, cx0 + 72, 800, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 60, 782, "4.7k", F(10, True))
L([(cx0 + 60, 800), (cx0 + 60, 830)], BLU, 2)
L([(cx0 - 20, 830), (cx0 + 60, 830), (cx0 + 100, 830)], BLU, 3); T(cx0 - 28, 830, "J4 18", F(12, True), BLU, 'rm')
RR(cx0 + 100, 818, cx0 + 150, 842, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 125, 830, "10k", F(11, True))
L([(cx0 + 150, 830), (cx0 + 230, 830)], BLU, 3); T(cx0 + 242, 830, "GPIO", F(13, True), BLU, 'lm')
L([(cx0 + 190, 830), (cx0 + 190, 860)], BLU, 2)
RR(cx0 + 178, 860, cx0 + 202, 895, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 190, 877, "18k", F(11, True))
L([(cx0 + 190, 895), (cx0 + 190, 915)], INK, 2); T(cx0 + 190, 928, "GND", F(12, True))
L([(cx0 + 225, 830), (cx0 + 225, 860)], BLU, 2); L([(cx0 + 215, 860), (cx0 + 235, 860)], INK, 3); L([(cx0 + 215, 868), (cx0 + 235, 868)], INK, 3)
L([(cx0 + 225, 868), (cx0 + 225, 890)], INK, 2); T(cx0 + 225, 904, "1 nF", F(11, True))
T(cx0 + 20, 950, "In: R6-R8, C3, GPIO 44 · Out: R9-R11, C4, GPIO 39", F(13), BLU, 'lm')
T(cx0 + 20, 970, "5 V output sensor: 3.2 V at the GPIO; open collector: 2.76 V", F(13), GRY, 'lm')

# water level sensor: HC-SR04P on J11 (interconnect board), Trig / Echo on GPIO 1 / 2 through the ribbon (15 / 16)
T(cx0, 1010, "Water level: HC-SR04P on J11, Trig / Echo (J4 15 / 16)", F(16, True), BLU, 'lm')
L([(cx0 + 20, 1045), (cx0 + 120, 1045)], RED, 3); T(cx0 + 128, 1045, "3V3P (JP1 2-3)", F(12, True), RED, 'lm')
L([(cx0 + 55, 1045), (cx0 + 55, 1080)], RED, 3)
RR(cx0 + 10, 1080, cx0 + 100, 1180, 8, fill=(232, 240, 252), outline=BLU, width=3)
T(cx0 + 55, 1112, "HC-SR04P", F(12, True), BLU); T(cx0 + 55, 1132, "J11", F(12), BLU)
T(cx0 + 92, 1100, "TRIG", F(10, True), BLU, 'rm'); T(cx0 + 92, 1160, "ECHO", F(10, True), BLU, 'rm')
L([(cx0 + 55, 1180), (cx0 + 55, 1200)], INK, 3); T(cx0 + 55, 1212, "GND", F(11, True))
for yy in range(1060, 1222, 12):                   # the ribbon: interconnect board on the left, carrier on the right
    L([(cx0 + 225, yy), (cx0 + 225, yy + 6)], GRY, 2)
T(cx0 + 225, 1232, "J4 15 / 16", F(11, True), GRY)
# Trig: GPIO 1 -> R13 -> ribbon 15 -> J11 TRIG
L([(cx0 + 100, 1100), (cx0 + 300, 1100)], BLU, 3)
RR(cx0 + 250, 1088, cx0 + 295, 1112, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 272, 1100, "1 k", F(12, True)); T(cx0 + 272, 1124, "R13", F(11), GRY)
L([(cx0 + 295, 1100), (cx0 + 330, 1100)], BLU, 3); T(cx0 + 336, 1100, "GPIO 1", F(13, True), BLU, 'lm')
# Echo: J11 ECHO -> R63 10 k -> (R64 18 k to GND, 5 V only) -> ribbon 16 -> R14 -> GPIO 2
L([(cx0 + 100, 1160), (cx0 + 330, 1160)], BLU, 3)
RR(cx0 + 118, 1148, cx0 + 163, 1172, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 140, 1160, "10 k", F(12, True)); T(cx0 + 140, 1140, "R63", F(11), GRY)
L([(cx0 + 190, 1160), (cx0 + 190, 1176)], INK, 2)
RR(cx0 + 172, 1176, cx0 + 208, 1196, 3, fill=(250, 250, 240), outline=GRY, width=2); T(cx0 + 190, 1186, "18 k", F(10, True), GRY)
L([(cx0 + 190, 1196), (cx0 + 190, 1204)], INK, 2); T(cx0 + 190, 1214, "GND", F(10, True))
T(cx0 + 150, 1236, "R64: 5 V sensor only", F(10), GRY)
RR(cx0 + 250, 1148, cx0 + 295, 1172, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 272, 1160, "1 k", F(12, True)); T(cx0 + 272, 1184, "R14", F(11), GRY)
T(cx0 + 336, 1160, "GPIO 2", F(13, True), BLU, 'lm')
T(cx0 + 20, 1262, "Chosen: HC-SR04P on 3V3P (JP1 2-3), R63 fitted, R64 out.", F(13), GRY, 'lm')
T(cx0 + 20, 1282, "5 V HC-SR04: JP1 1-2 + R64, Echo about 3.2 V. C14 100 nF.", F(13), GRY, 'lm')
T(cx0 + 20, 1302, "Trig 10 µs; Echo timed on GPIO 2 (interrupt / RMT).", F(13), GRY, 'lm')

# machine ON/OFF contact (P0_3), under the water level circuit
yo = 1395
T(cx0, 1328, "Machine ON/OFF (P0_3, interconnect): closed = on", F(16, True), MAG, 'lm')
RR(cx0, yo - 13, cx0 + 64, yo + 13, 4, fill=(232, 240, 252), outline=BLU, width=2); T(cx0 + 32, yo, "TB5 SIG", F(12, True), BLU)
L([(cx0 + 64, yo), (cx0 + 90, yo)], INK, 3)
RR(cx0 + 90, yo - 12, cx0 + 135, yo + 12, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 112, yo, "1 k", F(12, True)); T(cx0 + 112, yo + 24, "R25", F(11), GRY)
L([(cx0 + 135, yo), (cx0 + 290, yo)], INK, 3); T(cx0 + 298, yo, "P0_3", F(13, True), MAG, 'lm')
L([(cx0 + 190, yo), (cx0 + 190, 1388)], INK, 2)
RR(cx0 + 178, 1362, cx0 + 202, 1388, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 190, 1375, "10k", F(10, True)); T(cx0 + 208, 1377, "R26", F(11), GRY, 'lm')
L([(cx0 + 170, 1356), (cx0 + 210, 1356)], RED, 3); L([(cx0 + 190, 1362), (cx0 + 190, 1356)], INK, 2); T(cx0 + 216, 1356, "3V3P", F(11, True), RED, 'lm')
L([(cx0 + 255, yo), (cx0 + 255, 1412)], INK, 2); L([(cx0 + 245, 1412), (cx0 + 265, 1412)], INK, 3); L([(cx0 + 245, 1419), (cx0 + 265, 1419)], INK, 3)
L([(cx0 + 255, 1419), (cx0 + 255, 1430)], INK, 2); T(cx0 + 255, 1440, "GND", F(10, True)); T(cx0 + 270, 1424, "100 nF C11", F(11), GRY, 'lm')
T(cx0 + 32, 1424, "TB5 GND, dry contact", F(11), GRY)

# ================================================================ 4. notes
T(60, 1140, "Design notes", F(22, True), INK, 'lm')
notes = [
    "D1 (1N5819) between the +5 V rail and the XIAO 5V pin: the USB can be plugged with the machine on; on USB alone only the XIAO runs.",
    "Voltage levels: +5 V board (the supply, no fuse); 3V3 of the XIAO (ESP32 only); 3V3P from U3 (modules, U4, U5, pull-ups); common GND.",
    "Display backlight: BLK driven by PWM on GPIO 10 (the module has its own transistor). Display RES on GPIO 43 through R12.",
    "The three SSRs stay on direct GPIOs: a reset of the ESP32 floats them and the base pull-downs switch them off.",
    "Pressure and 5 V rail on the ADS1115 (U5, 0x48) of the interconnect board: the ESP32 ADC is disturbed by the radio.",
    "Interconnect board: U4, U5, SSR stages, controls, TB1-TB10, J6-J8, J9 dimmer, J10 I2C, J11 level, J12, spares; 5 V in on TB1 (C17 220 µF, C18).",
    "Carrier: a ground plane, 3 screws, the one at (6.5, 59) also holds the FPC adapter. Ribbon: back wall; display, J3, PT100: front; USB-C: left.",
    "Silkscreen: name of each connector, pin 1 mark, signal of each pin; keys: J4 / J5 shrouds; label the identical JST XH plugs.",
    "Test points TP1 +5 V, TP2 3V3P, TP3 GND between the FPC adapter and the MAX31865. C7 10 µF + C8 100 nF at the XIAO 3V3 castellation.",
]
for i, t in enumerate(notes):
    T(60, 1176 + i * 30, "• " + t, F(16), INK, 'lm')

# ================================================================ 5. I2C bus (full width, at the bottom)
L([(60, 1450), (1740, 1450)], (205, 205, 200), 2)
head(60, 1482, "I2C bus: carrier side, then J4 and the interconnect board (AW9523, ADS1115, J9, J10)")
def dot(x, y): E(x - 5, y - 5, x + 5, y + 5, fill=INK)
def vres(x, y, label, name):    # a vertical resistor, 35 px long
    RR(x - 13, y, x + 13, y + 35, 3, fill=(250, 250, 240), outline=INK, width=2); T(x, y + 17, label, F(11, True))
    T(x + 20, y + 17, name, F(12), GRY, 'lm')
yr = 1540
ysd, ysc, yint = yr + 70, yr + 110, yr + 150
T(114, yr, "3V3P", F(14, True), RED, 'rm'); L([(122, yr), (900, yr)], RED, 3)
for x_, y_, lab, name in ((250, ysd, "4.7k", "R15"), (330, ysc, "4.7k", "R16"), (410, yint, "10k", "R19")):
    L([(x_, yr), (x_, yr + 14)], INK, 2); vres(x_, yr + 14, lab, name); L([(x_, yr + 49), (x_, y_)], INK, 2)
    dot(x_, yr); dot(x_, y_)
for y_, name, col in ((ysd, "GPIO 40 SDA", VIO), (ysc, "GPIO 41 SCL", VIO), (yint, "GPIO 3 INT", MAG)):
    T(114, y_, name, F(13, True), col, 'rm'); L([(122, y_), (560 if col == MAG else 780, y_)], col, 3)
for y_ in (ysd, ysc):
    dot(540, y_); L([(540, y_), (560, y_)], VIO, 3)
    RR(448, y_ - 10, 492, y_ + 10, 3, fill=(250, 250, 240), outline=INK, width=2); T(470, y_, "100", F(11, True))
T(470, ysc + 22, "R20 / R21", F(11), GRY)
for yy_ in range(yr + 34, yr + 190, 12):
    L([(512, yy_), (512, yy_ + 6)], GRY, 2)
T(512, yr + 22, "J4", F(12, True), GRY)
T(180, yr + 30, "carrier", F(12, True), GRY); T(640, yr + 30, "interconnect board", F(12, True), GRY)
RR(560, yr + 52, 662, yr + 176, 8, fill=(250, 236, 246), outline=MAG, width=3)
T(611, yr + 74, "U4 AW9523", F(13, True), MAG); T(611, yr + 94, "0x58", F(11), GRY)
T(611, yr + 116, "P0_0..P0_3 in", F(11, True), MAG); T(611, yr + 136, "5 spares", F(11), GRY); T(611, yr + 154, "7 pins on J12", F(11), GRY)
RR(670, yr + 52, 770, yr + 176, 8, fill=(230, 246, 246), outline=TEAL, width=3)
T(720, yr + 74, "U5 ADS1115", F(13, True), TEAL); T(720, yr + 94, "0x48", F(11), GRY)
T(720, yr + 116, "A0 pressure", F(11, True), TEAL); T(720, yr + 136, "A1 +5 V rail", F(11, True), TEAL)
T(820, yr + 30, "J9, J10", F(16, True))
for y_, lab, col in ((ysd, "SDA", VIO), (ysc, "SCL", VIO)):
    pin(780, y_ - 15, lab, col, 13, 80, 30)
L([(900, yr), (900, yr + 140)], RED, 3); pin(860, yr + 140, "3V3P", RED, 13, 80, 30)
T(720, yr + 188, "+ GND: to the dimmer (J9) and the I2C port (J10)", F(13), GRY, 'lm')
sw = [
    ("Dimmer (0x50), AW9523 (0x58) and ADS1115 (0x48) share the bus, all on 3V3P.", True),
    ("The AW9523 board has its own 10 k pull-ups (with R15 / R16: about 3.2 k); check the ADS1115 module.", False),
    ("INT: the ISR only wakes a task, which reads the input register (this clears INT) and debounces.", False),
    ("Dimmer hung: RESET command (register 0x01 = 1); bus stuck: 9 clocks on SCL, then STOP.", False),
    ("Bus lost: pump and boiler SSRs off (direct GPIOs), pressure invalid, error shown.", True),
    ("Pull-ups of the AW9523 inputs (R26, R28, R30, R32) and INT (R19) go to 3V3P, the rail of the chip.", False),
    ("R20 / R21 (100 Ω) between the XIAO and J4: they protect its pins (ribbon, dimmer cable).", False),
]
for i, (t, b) in enumerate(sw):
    T(1000, 1524 + i * 30, "• " + t, F(16, b), INK, 'lm')

im = im.resize((W, H), Image.LANCZOS)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'board_schematic.png'))
print('ok')
