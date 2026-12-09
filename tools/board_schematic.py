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
MAG = (196, 40, 130)                # VDIM, the 3.3 V of the dimmer, switched by Q5

T(W / 2, 36, "ESP32-S3 carrier board: connection schematic (all through-hole, no SMD soldering)", F(30, True))
T(W / 2, 74, "Concept schematic: validate before manufacturing (display ribbon and dimmer details to confirm).", F(19), GRY)

# ================================================================ 1. connectors
def pin(x, y, label, fill, size=15, w=84, h=44, txt=(255, 255, 255)):
    RR(x, y, x + w, y + h, 6, fill=fill, outline=(20, 20, 24), width=2)
    T(x + w / 2, y + h / 2, label, F(size, True), txt)

DK = (60, 60, 66); LG = (150, 150, 156)
def head(x, y, title, sub=None):
    T(x, y, title, F(22, True), INK, 'lm')
    if sub:
        T(x, y + 28, sub, F(15), GRY, 'lm')

# ---- J2 + J8 : 3 x 4 right-angle header (3 stacked rows), J7 : 3 x 4
head(60, 118, "J2 + J8: right-angle 3 x 4 male header", "rows A and B: J2 (one 2 x 4 housing); row C: J8")
rowA = [("ON/OFF", (90, 90, 96)), ("GND", DK), ("pump +", BRN), ("pump −", BRN)]
rowB = [("boiler +", ORG), ("boiler −", ORG), ("valve +", YEL), ("valve −", YEL)]
rowC = [("VCC", MAG), ("GND", DK), ("SDA", VIO), ("SCL", VIO)]
x0, yA, yB, yC = 60, 186, 232, 278
for i, (lab, col) in enumerate(rowA):
    pin(x0 + i * 88, yA, lab, col, 14)
for i, (lab, col) in enumerate(rowB):
    pin(x0 + i * 88, yB, lab, col, 14)
for i, (lab, col) in enumerate(rowC):
    pin(x0 + i * 88, yC, lab, col, 14)
T(x0 + 370, 196, "row A: machine ON/OFF contact + pump SSR (ribbon 1)", F(14, True), BRN, 'lm')
T(x0 + 370, 242, "row B: boiler SSR + valve SSR (ribbon 2)", F(14, True), ORG, 'lm')
T(x0 + 370, 288, "row C: J8 pump dimmer (I2C); VCC = VDIM, 3.3 V cut by Q5", F(14, True), VIO, 'lm')
T(x0 + 370, 312, "5 V supply: 2 wires soldered on the PWR pads (JST SM 2-pin)", F(13, True), RED, 'lm')
T(x0 + 370, 330, "mark the 2 x 4 housing (paint dot on A1): never one row too low", F(13), GRY, 'lm')

head(60, 366, "J7: right-angle 3 x 4 male header")
j7a = [("start", (90, 90, 96)), ("select", (90, 90, 96)), ("steam", (90, 90, 96)), ("GND", DK)]
j7b = [("GA", GRN), ("GB", GRN), ("3V3P", RED), ("GND", DK)]
j7c = [("3V3P", RED), ("level", VIO), ("key", LG), ("GND", DK)]
for i, (lab, col) in enumerate(j7a):
    pin(60 + i * 88, 396, lab, col, 14)
for i, (lab, col) in enumerate(j7b):
    pin(60 + i * 88, 442, lab, col, 14)
for i, (lab, col) in enumerate(j7c):
    pin(60 + i * 88, 488, lab, col, 14)
T(440, 408, "row A: start, select (flush), steam switch;", F(14), GRY, 'lm')
T(440, 426, "common GND, 10 k pull-ups on the board", F(14), GRY, 'lm')
T(440, 464, "row B: encoder (module order)", F(14), GRY, 'lm')
T(440, 500, "row C: water level, HC-SR04P one wire,", F(14), GRY, 'lm')
T(440, 518, "at 3.3 V; pin 3 pulled out (key)", F(14), GRY, 'lm')

# ---- J3 / J4
head(60, 628, "J3, J4: JST XH 3-pin, flow sensors In and Out", "sensor wire order: often red / yellow / black: check your cable")
for k, (name, x) in enumerate([("J3  flow In", 60), ("J4  flow Out", 480)]):
    T(x, 690, name, F(15, True), INK, 'lm')
    for i, (lab, col) in enumerate([("+5 V", RED), ("signal", BLU), ("GND", DK)]):
        pin(x + i * 88, 710, lab, col, 14)
# J9: same JST XH order, pressure sensor (on the tab under J3), drawn under J7 where there is room
T(60, 546, "J9  pressure sensor (JST XH 3-pin, same order as J3 / J4)", F(15, True), INK, 'lm')
for i, (lab, col) in enumerate([("+5 V", RED), ("signal", BLU), ("GND", DK)]):
    pin(60 + i * 88, 562, lab, col, 14)

# ---- J5
head(60, 790, "J5: 2 x 4 socket for your FPC adapter board (8 pins)", "odd row 1, 3, 5, 7 on the FPC connector side (pin 1 front right), even row 2, 4, 6, 8 behind")
fpc_top = [("1", "BLK"), ("3", "DC"), ("5", "SDA"), ("7", "VCC")]
fpc_bot = [("2", "CS"), ("4", "RES"), ("6", "SCL"), ("8", "GND")]
for i, (n, sg) in enumerate(fpc_top):
    pin(60 + i * 96, 850, "%s  %s" % (n, sg), (60, 110, 170), 14, 90)
for i, (n, sg) in enumerate(fpc_bot):
    pin(60 + i * 96, 900, "%s  %s" % (n, sg), (60, 110, 170), 14, 90)
T(60, 950, "Display module order BLK, CS, DC, RES, SDA, SCL, VCC, GND (photo); straight ribbon assumed.", F(14), RED, 'lm')
T(60, 972, "SDA (GPIO 11) and SCL (GPIO 12) through 33 Ω (R25, R26) on the J5 branch only: 20 cm ribbon.", F(14), BLU, 'lm')

# ---- J6
head(60, 1000, "J6: 1 x 8 socket for the MAX31865 module", "Adafruit order; VIN = 3V3P (U3; accepts 3 to 5 V): all levels 3.3 V; 3Vo, RDY unused")
mx = [("VIN", RED), ("3Vo", LG), ("GND", DK), ("CLK", VIO), ("SDO", VIO), ("SDI", VIO), ("CS", VIO), ("RDY", LG)]
for i, (lab, col) in enumerate(mx):
    pin(60 + i * 88, 1060, lab, col, 14)

# ================================================================ 2. GPIO table
gx = 860
T(gx, 118, "ESP32-S3: pins used", F(22, True), INK, 'lm')
rows = [("5V", "+5 V (tied to the rail, no diode)", RED), ("3V3", "ESP32 only, + pull-ups R17, R27, R28", RED),
        ("GPIO 17", "pump SSR drive", BRN), ("GPIO 18", "boiler SSR drive", ORG), ("GPIO 21", "valve SSR drive", YEL),
        ("GPIO 15", "flow In", BLU), ("GPIO 16", "flow Out", BLU), ("GPIO 1", "pressure sensor (ADC)", BLU), ("GPIO 2", "5 V rail measure (ADC)", RED),
        ("GPIO 4 / 5", "encoder A / B", GRN), ("GPIO 6 / 38 / 41", "start / select / steam (10 k pull-ups)", (90, 90, 96)),
        ("GPIO 47 / 42", "dimmer I2C: SDA / SCL", VIO), ("GPIO 40", "dimmer power switch (low = on)", MAG),
        ("GPIO 11 / 12 / 13", "SPI: MOSI / SCK / MISO", VIO), ("GPIO 10", "display CS", VIO), ("GPIO 9 / 8", "display DC / RST", VIO),
        ("GPIO 14", "display BLK (direct, Q4 optional)", VIO), ("GPIO 7", "MAX31865 CS", VIO), ("GPIO 39", "water level, one wire (1 k series)", BLU),
        ("GPIO 3", "machine ON/OFF contact (low = on)", (90, 90, 96))]
for i, (a, b, col) in enumerate(rows):
    y = 150 + i * 30
    RR(gx, y, gx + 180, y + 26, 5, fill=col, outline=(20, 20, 24), width=1)
    T(gx + 90, y + 13, a, F(14, True), (255, 255, 255))
    T(gx + 192, y + 13, b, F(15), INK, 'lm')
T(gx, 770, "Avoided: 0, 45, 46 (strapping), 19, 20 (USB), 35-37 (PSRAM), 48 (LED).", F(14), GRY, 'lm')
T(gx, 790, "GPIO 3 is a strapping pin, ignored at reset with the default eFuses.", F(14), GRY, 'lm')
T(gx, 810, "No GPIO left: 48 only as an output (its LED lights with it).", F(14), GRY, 'lm')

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
chain(gx, cy, "Select button (GPIO 38): 10 k pull-up (R17)", "+3.3 V", "10 k", "GPIO 38", [(270, "push")], (90, 90, 96))
chain(gx, cy + 120, "Pressure input: 4.5 V to 2.45 V", "sensor", "10 k", "GPIO 1", [(250, "12 k"), (320, "100 nF")], BLU)
chain(gx, cy + 240, "5 V rail measure (same ratio: pressure = signal / rail)", "+5 V rail", "10 k", "GPIO 2", [(250, "12 k"), (320, "100 nF")], RED)
T(gx, cy + 362, "Dimmer I2C: module powered from VDIM (3.3 V), no level shifter", F(14, True), VIO, 'lm')
T(gx, cy + 384, "4.7 k pull-ups to VDIM (R21, R22); SDA 47, SCL 42, 100 kHz", F(13), GRY, 'lm')
T(gx, cy + 404, "ships in UART mode: switch it to I2C once", F(13), GRY, 'lm')

# ================================================================ 3. circuits
cx0 = 1370
T(cx0, 118, "Circuits on the board", F(22, True), INK, 'lm')

# power
T(cx0, 160, "Power", F(17, True), RED, 'lm')
L([(cx0, 200), (cx0 + 180, 200)], RED, 3); T(cx0 - 6, 200, "PWR +", F(13, True), RED, 'rm')
L([(cx0 + 180, 200), (cx0 + 270, 200)], RED, 3)
T(cx0 + 300, 200, "+5 V board", F(14, True), RED, 'lm')
L([(cx0 + 215, 200), (cx0 + 215, 232)], RED, 2)
L([(cx0 + 205, 232), (cx0 + 225, 232)], INK, 3); L([(cx0 + 205, 240), (cx0 + 225, 240)], INK, 3)
L([(cx0 + 215, 240), (cx0 + 215, 262)], INK, 2); T(cx0 + 215, 276, "470 µF + 100 nF", F(11, True))
# U3: MCP1700, 3V3P for the modules (the ESP32 keeps its own 3V3)
L([(cx0 + 70, 200), (cx0 + 70, 232)], RED, 2)
RR(cx0 + 20, 232, cx0 + 120, 266, 4, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 70, 243, "U3 MCP1700", F(11, True)); T(cx0 + 70, 257, "C7 1 µF, C8 10 µF", F(10), GRY)
L([(cx0 + 120, 249), (cx0 + 150, 249)], RED, 3); T(cx0 + 154, 249, "3V3P", F(12, True), RED, 'lm')

T(cx0, 292, "No diode: ESP32 5V pin tied to the +5 V board", F(12, True), RED, 'lm')
T(cx0, 306, "Do not plug the USB while the machine supply is on", F(12), GRY, 'lm')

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
L([(cx0 + 70, 1085), (cx0 + 70, 1120)], RED, 3); T(cx0 + 78, 1103, "J7 C1", F(11), GRY, 'lm')
L([(cx0 + 70, 1190), (cx0 + 70, 1215)], INK, 3); T(cx0 + 70, 1228, "GND", F(12, True)); T(cx0 + 78, 1203, "J7 C4", F(11), GRY, 'lm')
L([(cx0 + 120, 1155), (cx0 + 160, 1155)], BLU, 3); T(cx0 + 140, 1142, "J7 C2", F(11), GRY)
RR(cx0 + 160, 1143, cx0 + 205, 1167, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 182, 1155, "1 k", F(12, True)); T(cx0 + 182, 1180, "R18", F(11), GRY)
L([(cx0 + 205, 1155), (cx0 + 240, 1155)], BLU, 3); T(cx0 + 248, 1155, "GPIO 39", F(13, True), BLU, 'lm')
T(cx0 + 20, 1262, "3.3 V levels: no level shifter. Trig and Echo on one line:", F(13), GRY, 'lm')
T(cx0 + 20, 1282, "10 µs high, then input, time the echo (interrupt / RMT).", F(13), GRY, 'lm')
T(cx0 + 20, 1302, "1 k: limits the current while the pin turns to input.", F(13), GRY, 'lm')

# machine ON/OFF contact (GPIO 3), under the water level circuit
yo = 1395
T(cx0, 1328, "Machine ON/OFF (GPIO 3): closed = on", F(16, True), (90, 90, 96), 'lm')
RR(cx0, yo - 13, cx0 + 64, yo + 13, 4, fill=(232, 240, 252), outline=BLU, width=2); T(cx0 + 32, yo, "J2 A1", F(12, True), BLU)
L([(cx0 + 64, yo), (cx0 + 90, yo)], INK, 3)
RR(cx0 + 90, yo - 12, cx0 + 135, yo + 12, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 112, yo, "1 k", F(12, True)); T(cx0 + 112, yo + 24, "R32", F(11), GRY)
L([(cx0 + 135, yo), (cx0 + 290, yo)], INK, 3); T(cx0 + 298, yo, "GPIO 3", F(13, True), INK, 'lm')
L([(cx0 + 190, yo), (cx0 + 190, 1388)], INK, 2)
RR(cx0 + 178, 1362, cx0 + 202, 1388, 3, fill=(250, 250, 240), outline=INK, width=2); T(cx0 + 190, 1375, "10k", F(10, True)); T(cx0 + 208, 1377, "R31", F(11), GRY, 'lm')
L([(cx0 + 170, 1356), (cx0 + 210, 1356)], RED, 3); L([(cx0 + 190, 1362), (cx0 + 190, 1356)], INK, 2); T(cx0 + 216, 1356, "3V3 (ESP32)", F(11, True), RED, 'lm')
L([(cx0 + 255, yo), (cx0 + 255, 1412)], INK, 2); L([(cx0 + 245, 1412), (cx0 + 265, 1412)], INK, 3); L([(cx0 + 245, 1419), (cx0 + 265, 1419)], INK, 3)
L([(cx0 + 255, 1419), (cx0 + 255, 1430)], INK, 2); T(cx0 + 255, 1440, "GND", F(10, True)); T(cx0 + 270, 1424, "100 nF C9", F(11), GRY, 'lm')
T(cx0 + 32, 1424, "A2 = GND, dry contact", F(11), GRY)

# ================================================================ 4. notes
T(60, 1140, "Design notes", F(22, True), INK, 'lm')
notes = [
    "No D2: the ESP32 5V pin is tied to the +5 V rail; USB and board supply are tied together, unplug the USB when the machine is on.",
    "Voltage levels: +5 V board (the supply, 5 V, no fuse); 3V3 of the ESP32 board (ESP32 only); 3V3P from U3; common GND.",
    "The display module has its own backlight transistor: BLK is driven directly by GPIO 14 (stage Q4 optional).",
    "U3 (MCP1700, 250 mA): 3V3P for display, MAX31865, J7, VDIM; ESP32 regulator: ESP32 only.",
    "The pump dimmer stays off the board on the mains side: only its 4-wire I2C cable comes to J8.",
    "All parts are through-hole (TO-92, axial resistors, radial capacitors, DO-41): ordinary soldering iron.",
    "On the board: a ground plane, no copper under the ESP32 antenna, 4 mounting holes (45 x 50 mm).",
    "Silkscreen: name of each connector, pin 1 mark, and the signal of each pin (+5 V, GND, SSR +, SSR −, signal...).",
    "Test points TP1 +5 V, TP2 3V3P, TP3 GND in the corridor; buttons: 10 k pull-ups to the ESP32 3V3 (R27, R17, R28).",
]
for i, t in enumerate(notes):
    T(60, 1176 + i * 30, "• " + t, F(16), INK, 'lm')

# ================================================================ 5. dimmer power switch (full width, at the bottom)
L([(60, 1450), (1740, 1450)], (205, 205, 200), 2)
head(60, 1482, "Dimmer power switch (Q5, GPIO 40): cuts VDIM, the 3.3 V of J8 and of its pull-ups")
yr = 1556                       # the 3.3 V rail, then VDIM
yb, ys, yc = yr + 84, yr + 92, yr + 138       # the base of Q5, SDA, SCL
def dot(x, y): E(x - 5, y - 5, x + 5, y + 5, fill=INK)
def vres(x, y, label, name):    # a vertical resistor, 35 px long
    RR(x - 13, y, x + 13, y + 35, 3, fill=(250, 250, 240), outline=INK, width=2); T(x, y + 17, label, F(11, True))
    T(x + 20, y + 17, name, F(12), GRY, 'lm')
# 3.3 V, the emitter of Q5, and R30 from the rail to the base
T(114, yr, "3V3P", F(14, True), RED, 'rm')
L([(122, yr), (376, yr)], RED, 3)
L([(250, yr), (250, yr + 18)], INK, 2); vres(250, yr + 18, "10k", "R30"); L([(250, yr + 53), (250, yb)], INK, 2)
dot(250, yr); dot(250, yb)
# GPIO 40 -> R29 -> the base
T(114, yb, "GPIO 40", F(13, True), MAG, 'rm')
L([(122, yb), (160, yb)], MAG, 3)
RR(160, yb - 12, 210, yb + 12, 3, fill=(250, 250, 240), outline=INK, width=2); T(185, yb, "4.7 k", F(12, True)); T(185, yb + 24, "R29", F(12), GRY)
L([(210, yb), (400, yb), (400, yr + 20)], INK, 3)
# Q5, PNP: emitter on the left (arrow towards the base), collector on the right
E(366, yr - 24, 434, yr + 44, outline=INK, width=3)
L([(380, yr + 20), (420, yr + 20)], INK, 5)
L([(376, yr), (390, yr + 19)], INK, 3); L([(410, yr + 19), (424, yr)], INK, 3)
d.polygon([(x * S, y * S) for x, y in ((390, yr + 19), (388, yr + 6), (379, yr + 13))], fill=INK)
T(400, yr - 40, "Q5  BC327-25 (PNP)", F(14, True))
T(360, yr - 12, "E", F(12, True), GRY); T(440, yr - 12, "C", F(12, True), GRY); T(411, yr + 54, "B", F(12, True), GRY)
# VDIM: J8 VCC and the two pull-ups
L([(424, yr), (790, yr)], MAG, 4)
T(525, yr - 14, "VDIM", F(15, True), MAG)
for x_, y_, name in ((590, ys, "R21"), (670, yc, "R22")):
    L([(x_, yr), (x_, yr + 18)], INK, 2); vres(x_, yr + 18, "4.7k", name); L([(x_, yr + 53), (x_, y_)], INK, 2)
    dot(x_, yr); dot(x_, y_)
for y_, name in ((ys, "GPIO 47"), (yc, "GPIO 42")):
    T(540, y_, name, F(13, True), VIO, 'rm'); L([(548, y_), (790, y_)], VIO, 3)
dot(590, ys); dot(670, yc)
T(744, yr + 46, "GND", F(12, True), INK, 'rm'); L([(750, yr + 46), (790, yr + 46)], INK, 3)
T(830, yr - 32, "J8", F(16, True))
for y_, lab, col in ((yr, "VCC", MAG), (yr + 46, "GND", DK), (ys, "SDA", VIO), (yc, "SCL", VIO)):
    pin(790, y_ - 15, lab, col, 13, 80, 30)
T(882, yr + 60, "to the", F(13), GRY, 'lm'); T(882, yr + 78, "dimmer", F(13), GRY, 'lm')
sw = [
    ("GPIO 40 low: dimmer on. GPIO 40 high or floating: dimmer off (R30).", True),
    ("Off at power-up, in reset and while flashing (the ESP32 boot ROM can drive GPIO 40 high).", False),
    ("R21 / R22 are on VDIM, never on 3V3P: they would keep feeding a module that is cut.", True),
    ("To restart a hung dimmer (pump SSR off): Wire.end(), SDA and SCL as outputs at 0,", False),
    ("GPIO 40 high for 2 s, then SDA and SCL as inputs, GPIO 40 low, wait 1 s, Wire.begin().", False),
    ("R29 is 4.7 k on purpose: with 1 k the inrush could reset the ESP32.", False),
    ("Q5: pin order C-B-E (Q1 to Q4: E-B-C). BC327-25, not -40 (gain too high).", False),
]
for i, (t, b) in enumerate(sw):
    T(990, 1524 + i * 28, "• " + t, F(16, b), INK, 'lm')

im = im.resize((W, H), Image.LANCZOS)
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'board_schematic.png'))
print('ok')
