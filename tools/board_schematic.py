import os
# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
S = 2
W, H = 1800, 1740
im = Image.new('RGB', (W * S, H * S), (248, 248, 244))
d = ImageDraw.Draw(im)

def F(sz, b=False):
    return ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % ('arialbd' if b else 'arial'), sz * S)
def R(x0, y0, x1, y1, **k): d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], **k)
def RR(x0, y0, x1, y1, r, **k): d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, **k)
def E(x0, y0, x1, y1, **k): d.ellipse([x0 * S, y0 * S, x1 * S, y1 * S], **k)
def L(pts, c, w=3): d.line([(x * S, y * S) for x, y in pts], fill=c, width=int(w * S), joint='curve')
def T(x, y, s, f, c=(30, 30, 36), a='mm'): d.text((x * S, y * S), s, font=f, fill=c, anchor=a)

INK = (30, 30, 36); GRY = (110, 110, 116); RED = (200, 40, 40); BLU = (30, 90, 170); GRN = (20, 120, 60)
ORG = (214, 110, 20); BRN = (140, 90, 40); YEL = (200, 160, 0); VIO = (110, 70, 170)
MAG = (196, 40, 130)                # AW9523 expander lines

T(W / 2, 36, "Carrier board, branch xiao: connection schematic (XIAO ESP32-S3 Plus + AW9523)", F(30, True))
T(W / 2, 74, "Concept schematic, draft: validate before manufacturing. Through-hole parts, except the XIAO soldered flat.", F(19), GRY)

# ================================================================ 1. connectors
def pin(x, y, label, fill, size=15, w=84, h=44, txt=(255, 255, 255)):
    RR(x, y, x + w, y + h, 6, fill=fill, outline=(20, 20, 24), width=2)
    T(x + w / 2, y + h / 2, label, F(size, True), txt)

DK = (60, 60, 66); LG = (150, 150, 156)
def head(x, y, title, sub=None):
    T(x, y, title, F(22, True), INK, 'lm')
    if sub:
        T(x, y + 28, sub, F(15), GRY, 'lm')

# ---- right edge: Dupont right-angle strips (cables to the right wall)
head(60, 118, "J2: right-angle 2 x 4 male header", "one 2 x 4 housing; J8 is a separate strip (no housing can reach it)")
rowA = [("ON/OFF", (90, 90, 96)), ("GND", DK), ("pump +", BRN), ("pump −", BRN)]
rowB = [("boiler +", ORG), ("boiler −", ORG), ("valve +", YEL), ("valve −", YEL)]
x0, yA, yB = 60, 186, 232
for i, (lab, col) in enumerate(rowA):
    pin(x0 + i * 88, yA, lab, col, 14)
for i, (lab, col) in enumerate(rowB):
    pin(x0 + i * 88, yB, lab, col, 14)
T(x0 + 370, 196, "row A (upper): ON/OFF contact (AW9523 P0_3) + pump SSR", F(14, True), BRN, 'lm')
T(x0 + 370, 242, "row B (lower): boiler SSR + valve SSR", F(14, True), ORG, 'lm')

head(60, 296, "J8 dimmer (1 x 5, pin 5 out) and J10 water level (upper row, pin 3 out)")
j8 = [("VCC 3V3P", VIO), ("GND", DK), ("SDA", VIO), ("SCL", VIO), ("key", LG)]
j10 = [("3V3P", RED), ("level", BLU), ("key", LG), ("GND", DK)]
for i, (lab, col) in enumerate(j10):
    pin(60 + i * 88, 326, lab, col, 13)
for i, (lab, col) in enumerate(j8):
    pin(60 + i * 88, 372, lab, col, 12 if i == 0 else 14)
T(500, 338, "J10: HC-SR04P one wire, 3.3 V", F(14), GRY, 'lm')
T(500, 384, "J8: dimmer, I2C 40 / 41 via 100 Ω (R34, R35)", F(14), GRY, 'lm')
T(500, 404, "keys: hole 5 (J8) / 3 (J10) blocked", F(13), GRY, 'lm')

head(60, 446, "J7 buttons (upper row) over J11 encoder (lower row): one 2 x 4 strip")
j7a = [("GND", DK), ("start", MAG), ("select", MAG), ("steam", MAG)]
j7b = [("GA", GRN), ("GB", GRN), ("3V3P", RED), ("GND", DK)]
for i, (lab, col) in enumerate(j7a):
    pin(60 + i * 88, 476, lab, col, 14)
for i, (lab, col) in enumerate(j7b):
    pin(60 + i * 88, 522, lab, col, 14)
T(440, 488, "J7: GND first; 1 k series (R36-R38) to P0_0-P0_2", F(14), GRY, 'lm')
T(440, 534, "J11: encoder (module order); J7 on J11 shorts nothing", F(14), GRY, 'lm')

# ---- JST XH 3-pin (vertical, plugs up)
head(60, 586, "JST XH 3-pin: PWR, J3, J4, J9 (same order: 1 = +5 V on the left)")
for k, (name, x, yy) in enumerate([("PWR  5 V supply", 60, 616), ("J3  flow In", 470, 616), ("J4  flow Out", 60, 680), ("J9  pressure", 470, 680)]):
    T(x + 252, yy + 20, name, F(15, True), INK, 'lm')
    labs = [("+5 V", RED), ("GND", DK), ("empty", LG)] if k == 0 else [("+5 V", RED), ("signal", BLU), ("GND", DK)]
    for i, (lab, col) in enumerate(labs):
        pin(x + i * 82, yy, lab, col, 13, 78, 40)
T(60, 738, "PWR: pin 3 empty, its plug cavity blocked, so it fits none of J3, J4, J9. Check every wire order (X10).", F(14), RED, 'lm')

# ---- J5
head(60, 790, "J5: 2 x 4 socket for your FPC adapter board (8 pins)", "odd row 1, 3, 5, 7 on the FPC connector side, even row 2, 4, 6, 8 behind; connector towards the right wall")
fpc_top = [("1", "BLK"), ("3", "DC"), ("5", "SDA"), ("7", "VCC")]
fpc_bot = [("2", "CS"), ("4", "RES"), ("6", "SCL"), ("8", "GND")]
for i, (n, sg) in enumerate(fpc_top):
    pin(60 + i * 96, 850, "%s  %s" % (n, sg), (60, 110, 170), 14, 90)
for i, (n, sg) in enumerate(fpc_bot):
    pin(60 + i * 96, 900, "%s  %s" % (n, sg), (60, 110, 170), 14, 90)
T(60, 950, "Display module order BLK, CS, DC, RES, SDA, SCL, VCC, GND (photo); straight ribbon assumed.", F(14), RED, 'lm')
T(60, 972, "SDA (GPIO 11), SCL (GPIO 12) via 33 Ω (R25, R26). CS GPIO 42, DC GPIO 9, RES AW9523 P1_0, BLK GPIO 10 (PWM).", F(14), BLU, 'lm')

# ---- J6
head(60, 1000, "J6: 1 x 8 socket for the MAX31865 module", "Adafruit order; VIN = 3V3P (U3); CS on GPIO 38; 3Vo, RDY unused")
mx = [("VIN", RED), ("3Vo", LG), ("GND", DK), ("CLK", VIO), ("SDO", VIO), ("SDI", VIO), ("CS", VIO), ("RDY", LG)]
for i, (lab, col) in enumerate(mx):
    pin(60 + i * 88, 1060, lab, col, 14)

# ================================================================ 2. GPIO table
gx = 860
T(gx, 118, "XIAO ESP32-S3 Plus: pins (20 of 20 used)", F(22, True), INK, 'lm')
rows = [("5V", "+5 V rail through D2 (1N5819)", RED),
        ("D0 GPIO 1", "pressure sensor (ADC1)", BLU), ("D1 GPIO 2", "5 V rail measure (ADC1)", RED),
        ("D2 GPIO 3", "AW9523 INT (R33 pull-up)", MAG), ("D3 / D4  4 / 5", "encoder A / B", GRN),
        ("D5 GPIO 6", "pump SSR drive", BRN), ("D8 GPIO 7", "boiler SSR drive", ORG), ("D9 GPIO 8", "valve SSR drive", YEL),
        ("D7 GPIO 44", "flow In", BLU), ("D6 GPIO 43", "flow Out (boot log pin: 10 k series)", BLU),
        ("D10 GPIO 9", "display DC", VIO), ("D15 GPIO 42", "display CS", VIO), ("D16 GPIO 10", "display BLK, PWM", VIO),
        ("D19/D18/D17", "SPI MOSI 11 / SCK 12 / MISO 13", VIO), ("D11 GPIO 38", "MAX31865 CS", VIO),
        ("D12 GPIO 39", "water level, one wire (R18 1 k)", BLU), ("D13 / D14", "I2C SDA 40 / SCL 41", VIO)]
for i, (a, b, col) in enumerate(rows):
    y = 150 + i * 28
    RR(gx, y, gx + 180, y + 24, 5, fill=col, outline=(20, 20, 24), width=1)
    T(gx + 90, y + 12, a, F(13, True), (255, 255, 255))
    T(gx + 192, y + 12, b, F(14), INK, 'lm')
T(gx, 650, "AW9523 (0x58): P0_0 start, P0_1 select, P0_2 steam, P0_3 ON/OFF", F(14, True), MAG, 'lm')
T(gx, 670, "(inputs, 10 k to 3V3P); P1_0 display RES (output); 11 pins free.", F(14), MAG, 'lm')
T(gx, 692, "All ports start as outputs at 0 at address 0x58 (data sheet, table 1).", F(13), GRY, 'lm')

# ================================================================ 2b. input circuits (chains)
def box(x, y, w, h, label, fill=(250, 250, 240), col=INK, size=12):
    RR(x, y, x + w, y + h, 4, fill=fill, outline=col, width=2)
    T(x + w / 2, y + h / 2, label, F(size, True), col)
def shunt(x, y, label):
    L([(x, y), (x, y + 22)], INK, 2)
    box(x - 24, y + 22, 48, 22, label)
    L([(x, y + 44), (x, y + 58)], INK, 2); T(x, y + 70, "GND", F(11, True))
def chain(x, y, title, src, res, end, shunts, col):
    T(x, y - 26, title, F(16, True), col, 'lm')
    box(x, y - 16, 92, 32, src, (232, 240, 252), BLU, 12)
    L([(x + 92, y), (x + 150, y)], col, 3)
    box(x + 150, y - 12, 56, 24, res)
    L([(x + 206, y), (x + 340, y)], col, 3)
    T(x + 352, y, end, F(13, True), col, 'lm')
    for sx, lab in shunts:
        L([(x + sx, y), (x + sx, y)], col, 2)
        shunt(x + sx, y, lab)
cy = 866
chain(gx, cy, "Select button (AW9523 P0_1): 10 k pull-up (R17)", "3V3P", "10 k", "P0_1", [(270, "push")], MAG)
chain(gx, cy + 120, "Pressure input: 4.5 V to 2.45 V", "sensor", "10 k", "GPIO 1", [(250, "12 k"), (320, "100 nF")], BLU)
chain(gx, cy + 240, "5 V rail measure (same ratio: pressure = signal / rail)", "+5 V rail", "10 k", "GPIO 2", [(250, "12 k"), (320, "100 nF")], RED)


# ================================================================ 3. circuits
cx0 = 1370
T(cx0, 118, "Circuits on the board", F(22, True), INK, 'lm')

# power
T(cx0, 160, "Power", F(17, True), RED, 'lm')
L([(cx0, 200), (cx0 + 180, 200)], RED, 3); T(cx0 - 6, 200, "PWR 1", F(13, True), RED, 'rm')
L([(cx0 + 180, 200), (cx0 + 270, 200)], RED, 3)
T(cx0 + 300, 200, "+5 V board", F(14, True), RED, 'lm')
L([(cx0 + 215, 200), (cx0 + 215, 232)], RED, 2)
L([(cx0 + 205, 232), (cx0 + 225, 232)], INK, 3); L([(cx0 + 205, 240), (cx0 + 225, 240)], INK, 3)
L([(cx0 + 215, 240), (cx0 + 215, 262)], INK, 2); T(cx0 + 215, 276, "470 µF + 100 nF", F(11, True))
# U3: MCP1700, 3V3P for the modules (the ESP32 keeps its own 3V3)
L([(cx0 + 70, 200), (cx0 + 70, 232)], RED, 2)
RR(cx0 + 20, 232, cx0 + 120, 266, 4, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 70, 243, "U3 MCP1700", F(11, True)); T(cx0 + 70, 257, "C7 1 µF, C8 10 µF", F(10), GRY)
L([(cx0 + 120, 249), (cx0 + 150, 249)], RED, 3); T(cx0 + 154, 249, "3V3P", F(12, True), RED, 'lm'); T(cx0 + 20, 280, "3V3P: modules, AW9523", F(10), GRY, 'lm')

T(cx0, 292, "D2 1N5819: +5 V board to the XIAO 5V pin", F(12, True), RED, 'lm')
T(cx0, 306, "USB with the machine on: harmless. USB alone: XIAO only", F(12), GRY, 'lm')

# SSR driver
T(cx0, 330, "SSR drive (x3)", F(17, True), BRN, 'lm')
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
T(cx0 + 20, 640, "2N2222A (TO-92): the SSR input receives about 4.8 V", F(13), GRY, 'lm')

# flow input
T(cx0, 700, "Flow sensor input (x2)", F(17, True), BLU, 'lm')
L([(cx0 + 20, 735), (cx0 + 250, 735)], RED, 3); T(cx0 + 262, 735, "+5 V", F(13, True), RED, 'lm')
L([(cx0 + 60, 735), (cx0 + 60, 765)], RED, 2)
RR(cx0 + 48, 765, cx0 + 72, 800, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 60, 782, "4.7k", F(10, True))
L([(cx0 + 60, 800), (cx0 + 60, 830)], BLU, 2)
L([(cx0 - 20, 830), (cx0 + 60, 830), (cx0 + 100, 830)], BLU, 3); T(cx0 - 28, 830, "signal J3", F(12, True), BLU, 'rm')
RR(cx0 + 100, 818, cx0 + 150, 842, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 125, 830, "10k", F(11, True))
L([(cx0 + 150, 830), (cx0 + 230, 830)], BLU, 3); T(cx0 + 242, 830, "GPIO", F(13, True), BLU, 'lm')
L([(cx0 + 190, 830), (cx0 + 190, 860)], BLU, 2)
RR(cx0 + 178, 860, cx0 + 202, 895, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 190, 877, "18k", F(11, True))
L([(cx0 + 190, 895), (cx0 + 190, 915)], INK, 2); T(cx0 + 190, 928, "GND", F(12, True))
L([(cx0 + 225, 830), (cx0 + 225, 860)], BLU, 2); L([(cx0 + 215, 860), (cx0 + 235, 860)], INK, 3); L([(cx0 + 215, 868), (cx0 + 235, 868)], INK, 3)
L([(cx0 + 225, 868), (cx0 + 225, 890)], INK, 2); T(cx0 + 225, 904, "1 nF", F(11, True))
T(cx0 + 20, 960, "5 V output sensor: 3.2 V at the GPIO", F(13), GRY, 'lm')
T(cx0 + 20, 982, "open collector (4.7 k pull-up loaded by the divider): 2.76 V", F(13), GRY, 'lm')

# water level sensor (GPIO 39, HC-SR04P in one wire mode, powered from 3.3 V), under the flow circuit
T(cx0, 1040, "Water level (GPIO 39): HC-SR04P, one wire", F(16, True), BLU, 'lm')
L([(cx0 + 20, 1085), (cx0 + 250, 1085)], RED, 3); T(cx0 + 262, 1085, "3V3P", F(13, True), RED, 'lm')
RR(cx0 + 20, 1120, cx0 + 120, 1190, 8, fill=(232, 240, 252), outline=BLU, width=3)
T(cx0 + 70, 1143, "HC-SR04P", F(13, True), BLU); T(cx0 + 70, 1166, "one wire", F(12), BLU)
L([(cx0 + 70, 1085), (cx0 + 70, 1120)], RED, 3); T(cx0 + 78, 1103, "J10 1", F(11), GRY, 'lm')
L([(cx0 + 70, 1190), (cx0 + 70, 1215)], INK, 3); T(cx0 + 70, 1228, "GND", F(12, True)); T(cx0 + 78, 1203, "J10 4", F(11), GRY, 'lm')
L([(cx0 + 120, 1155), (cx0 + 160, 1155)], BLU, 3); T(cx0 + 140, 1142, "J10 2", F(11), GRY)
RR(cx0 + 160, 1143, cx0 + 205, 1167, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 182, 1155, "1 k", F(12, True)); T(cx0 + 182, 1180, "R18", F(11), GRY)
L([(cx0 + 205, 1155), (cx0 + 240, 1155)], BLU, 3); T(cx0 + 248, 1155, "GPIO 39", F(13, True), BLU, 'lm')
T(cx0 + 20, 1262, "3.3 V levels: no level shifter. Trig and Echo on one line:", F(13), GRY, 'lm')
T(cx0 + 20, 1282, "10 µs high, then input, time the echo (interrupt / RMT).", F(13), GRY, 'lm')
T(cx0 + 20, 1302, "1 k: limits the current while the pin turns to input.", F(13), GRY, 'lm')

# machine ON/OFF contact (GPIO 3), under the water level circuit
yo = 1395
T(cx0, 1328, "Machine ON/OFF (AW9523 P0_3): closed = on", F(16, True), MAG, 'lm')
RR(cx0, yo - 13, cx0 + 64, yo + 13, 4, fill=(232, 240, 252), outline=BLU, width=2); T(cx0 + 32, yo, "J2 A1", F(12, True), BLU)
L([(cx0 + 64, yo), (cx0 + 90, yo)], INK, 3)
RR(cx0 + 90, yo - 12, cx0 + 135, yo + 12, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 112, yo, "1 k", F(12, True)); T(cx0 + 112, yo + 24, "R32", F(11), GRY)
L([(cx0 + 135, yo), (cx0 + 290, yo)], INK, 3); T(cx0 + 298, yo, "P0_3", F(13, True), MAG, 'lm')
L([(cx0 + 190, yo), (cx0 + 190, 1388)], INK, 2)
RR(cx0 + 178, 1362, cx0 + 202, 1388, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 190, 1375, "10k", F(10, True)); T(cx0 + 208, 1377, "R31", F(11), GRY, 'lm')
L([(cx0 + 170, 1356), (cx0 + 210, 1356)], RED, 3); L([(cx0 + 190, 1362), (cx0 + 190, 1356)], INK, 2); T(cx0 + 216, 1356, "3V3P", F(11, True), RED, 'lm')
L([(cx0 + 255, yo), (cx0 + 255, 1412)], INK, 2); L([(cx0 + 245, 1412), (cx0 + 265, 1412)], INK, 3); L([(cx0 + 245, 1419), (cx0 + 265, 1419)], INK, 3)
L([(cx0 + 255, 1419), (cx0 + 255, 1430)], INK, 2); T(cx0 + 255, 1440, "GND", F(10, True)); T(cx0 + 270, 1424, "100 nF C9", F(11), GRY, 'lm')
T(cx0 + 32, 1424, "A2 = GND, dry contact", F(11), GRY)

# ================================================================ 4. notes
T(60, 1140, "Design notes", F(22, True), INK, 'lm')
notes = [
    "D2 (1N5819) between the +5 V rail and the XIAO 5V pin: the USB can be plugged with the machine on; on USB alone only the XIAO runs.",
    "Voltage levels: +5 V board (the supply, no fuse); 3V3 of the XIAO (ESP32 only); 3V3P from U3 (modules, AW9523, pull-ups); common GND.",
    "Display backlight: BLK driven by PWM on GPIO 10 (Seeed's ADC_BAT: no divider on the Plus schematic). Stage Q4 optional.",
    "The three SSRs stay on direct GPIOs: a reset of the ESP32 floats them and the base pull-downs switch them off.",
    "The pump dimmer stays off the board on the mains side: only its 4-wire I2C cable comes to J8. No power switch (Q5 removed).",
    "Through-hole parts, except the XIAO soldered flat by its castellations (Seeed KiCad footprint).",
    "On the board: a ground plane, 4 mounting holes (45 x 50 mm); cables leave through the right wall, the USB-C through the left one.",
    "Silkscreen: name of each connector, pin 1 mark, signal of each pin; keys: J8 pin 5, J10 pin 3, PWR pin 3 (cavity blocked).",
    "Test points TP1 +5 V, TP2 3V3P, TP3 GND near the left edge. C10 10 µF + C11 100 nF at the XIAO 3V3 castellation.",
]
for i, t in enumerate(notes):
    T(60, 1176 + i * 30, "• " + t, F(16), INK, 'lm')

# ================================================================ 5. I2C bus and AW9523 (full width, at the bottom)
L([(60, 1450), (1740, 1450)], (205, 205, 200), 2)
head(60, 1482, "I2C bus and AW9523 expander (no dimmer power switch on this branch)")
def dot(x, y): E(x - 5, y - 5, x + 5, y + 5, fill=INK)
def vres(x, y, label, name):    # a vertical resistor, 35 px long
    RR(x - 13, y, x + 13, y + 35, 3, fill=(250, 250, 240), outline=INK, width=2); T(x, y + 17, label, F(11, True))
    T(x + 20, y + 17, name, F(12), GRY, 'lm')
yr = 1540
ysd, ysc, yint = yr + 70, yr + 110, yr + 150
T(114, yr, "3V3P", F(14, True), RED, 'rm'); L([(122, yr), (900, yr)], RED, 3)
for x_, y_, lab, name in ((250, ysd, "4.7k", "R21"), (330, ysc, "4.7k", "R22"), (410, yint, "10k", "R33")):
    L([(x_, yr), (x_, yr + 14)], INK, 2); vres(x_, yr + 14, lab, name); L([(x_, yr + 49), (x_, y_)], INK, 2)
    dot(x_, yr); dot(x_, y_)
for y_, name, col in ((ysd, "GPIO 40 SDA", VIO), (ysc, "GPIO 41 SCL", VIO), (yint, "GPIO 3 INT", MAG)):
    T(114, y_, name, F(13, True), col, 'rm'); L([(122, y_), (560 if col == MAG else 780, y_)], col, 3)
for y_ in (ysd, ysc):
    dot(540, y_); L([(540, y_), (560, y_)], VIO, 3)
RR(560, yr + 52, 700, yr + 176, 8, fill=(250, 236, 246), outline=MAG, width=3)
T(630, yr + 76, "AW9523", F(15, True), MAG); T(630, yr + 98, "0x58, VIN 3V3P", F(11), GRY)
T(630, yr + 120, "P0_0..P0_3 in", F(11, True), MAG); T(630, yr + 140, "P1_0 → RES", F(11, True), MAG); T(630, yr + 160, "11 pins free", F(11), GRY)
T(820, yr + 30, "J8", F(16, True))
for y_, lab, col in ((ysd, "SDA", VIO), (ysc, "SCL", VIO)):
    pin(780, y_ - 15, lab, col, 13, 80, 30)
L([(900, yr), (900, yr + 140)], RED, 3); pin(860, yr + 140, "VCC", RED, 13, 80, 30)
T(720, yr + 188, "+ GND: to the dimmer", F(13), GRY, 'lm')
sw = [
    ("Dimmer (0x50) and AW9523 (0x58) share the bus; both on 3V3P, so nothing feeds a cut module.", True),
    ("The AW9523 board has its own 10 k pull-ups on SDA / SCL (with R21 / R22: about 3.2 k).", False),
    ("INT: the ISR only wakes a task, which reads the input register (this clears INT) and debounces.", False),
    ("Dimmer hung: RESET command (register 0x01 = 1); bus stuck: 9 clocks on SCL, then STOP.", False),
    ("Bus lost: pump and boiler SSRs off (direct GPIOs), error shown. Last resort: unplug the machine.", True),
    ("Pull-ups of the AW9523 inputs (R17, R27, R28, R31) and INT (R33) go to 3V3P, the rail of the chip.", False),
    ("R34 / R35 (100 Ω) between the bus and J8: they protect the pins from what the dimmer cable picks up.", False),
]
for i, (t, b) in enumerate(sw):
    T(1000, 1524 + i * 30, "• " + t, F(16, b), INK, 'lm')

im = im.resize((W, H), Image.LANCZOS)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'board_schematic.png'))
print('ok')
