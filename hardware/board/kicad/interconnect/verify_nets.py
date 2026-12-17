# -*- coding: utf-8 -*-
"""Checks, pad by pad, the nets of the interconnect parts whose pin order matters, against the sources written out again here
(independently of the table in build_interconnect.py). Each expectation names the pads that must share the net, so a swapped pin
or a wrong resistor side shows up. The copper itself is checked by the DRC (0 unconnected, schematic parity 0).
    "C:/Program Files/KiCad/10.0/bin/python.exe" verify_nets.py
Sources: AW9523 = Adafruit Eagle board datasheets/aw9523/Adafruit_AW9523_PCB/Adafruit_AW9523.brd (JP1 1..11, JP7 1..11); ADS1115 = Joy-it
COM-KY053ADC manual 2024-04-09 page 2 (pin row VDD GND SCL SDA ADDR ALRT A0..A3); J11 = SEN-US01 silkscreen (VCC Trig Echo Gnd);
J9 = DimmerLink README photo (VCC GND SDA SCL, controller only); ribbon J5 = carrier J4 pin for pin; Q1..Q5 pads 1/2/3 = C/B/E
(docs/decisions.md); 1N4148 pad 1 = cathode, polarised capacitors pad 1 = +.
"""
import os, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(HERE, "interconnect.kicad_pcb"))
def net(ref, pad): return b.FindFootprintByReference(ref).FindPadByNumber(pad).GetNetname().lstrip("/")

P5, G, P3 = "J5.1", "J5.4", "J5.17"          # +5V, GND, 3V3P references (ribbon pins 1, 4, 17)
EXP = [
    # ribbon J5, same pin numbers as the carrier J4
    ("J5.2", "ribbon 2: +5V", [P5]), ("J5.3", "ribbon 3: +5V", [P5, "TB1.1"]),
    ("J5.5", "ribbon 5: GND", [G]), ("J5.9", "ribbon 9: GND", [G]), ("J5.11", "ribbon 11: GND", [G]),
    ("J5.13", "ribbon 13: GND", [G]), ("J5.19", "ribbon 19: GND", [G, "TB1.2"]),
    ("J5.6", "ribbon 6 pump -> Q1 base", ["Q1.2", "R22.1"]), ("J5.7", "ribbon 7 boiler -> Q2 base", ["Q2.2", "R23.1"]),
    ("J5.8", "ribbon 8 valve -> Q3 base", ["Q3.2", "R24.1"]),
    ("J5.10", "ribbon 10 SDA: U4 SDA (JP1 4), U5 SDA (4), J9 3, J10 3", ["U4.4", "U5.4", "J9.3", "J10.3"]),
    ("J5.12", "ribbon 12 SCL: U4 SCL (JP1 3), U5 SCL (3), J9 4, J10 2", ["U4.3", "U5.3", "J9.4", "J10.2"]),
    ("J5.14", "ribbon 14 INT: U4 INT (JP1 5)", ["U4.5"]),
    ("J5.15", "ribbon 15 TRIG: J11 2 (SEN-US01 Trig)", ["J11.2"]),
    ("J5.16", "ribbon 16 ECHO: R63 ESP side, R64 (not fitted)", ["R63.2", "R64.1"]),
    ("J5.17", "ribbon 17 3V3P: U4 VIN (JP1 1), U5 VDD (1), J9 1, J10 1, JP1 3", ["U4.1", "U5.1", "J9.1", "J10.1", "JP1.3"]),
    ("J5.18", "ribbon 18 flow In: J7 2", ["J7.2"]), ("J5.20", "ribbon 20 flow Out: J8 2", ["J8.2"]),
    # power entry
    ("TB1.1", "TB1 1: +5V in", [P5, "C17.1", "C18.1"]), ("TB1.2", "TB1 2: GND", [G, "C17.2", "C18.2"]),
    ("C17.1", "C17 + (220 uF) on +5V", [P5]), ("C13.1", "C13 + (tantalum) on 3V3P", [P3]), ("C13.2", "C13 - on GND", [G]),
    ("C12.1", "C12 on 3V3P", [P3]), ("C12.2", "C12 on GND", [G]),
    # AW9523: power and the pins used
    ("U4.2", "AW9523 GND (JP1 2)", [G]),
    ("U4.11", "P0_0 START: R27 1k -> TB6 SIG, R28 10k to 3V3P", ["R27.2", "R28.1"]), ("TB6.1", "TB6 1 SIG", ["R27.1"]), ("TB6.2", "TB6 2 GND", [G]),
    ("U4.12", "P0_1 SELECT: R29 -> TB7 SIG, R30", ["R29.2", "R30.1"]), ("TB7.1", "TB7 1 SIG", ["R29.1"]), ("TB7.2", "TB7 2 GND", [G]),
    ("U4.13", "P0_2 STEAM: R31 -> TB8 SIG, R32", ["R31.2", "R32.1"]), ("TB8.1", "TB8 1 SIG", ["R31.1"]), ("TB8.2", "TB8 2 GND", [G]),
    ("U4.14", "P0_3 ON/OFF: R25 -> TB5 SIG, R26, C11", ["R25.2", "R26.1", "C11.1"]), ("TB5.1", "TB5 1 SIG", ["R25.1"]), ("TB5.2", "TB5 2 GND", [G]),
    ("R26.2", "R26 pull-up to 3V3P", [P3]), ("R28.2", "R28 pull-up", [P3]), ("R30.2", "R30 pull-up", [P3]), ("R32.2", "R32 pull-up", [P3]),
    ("U4.15", "P0_4: R38 10k from J13 SIG", ["R38.2"]), ("J13.2", "J13 SIG: R37 4.7k to +5V, R38, R39 18k", ["R37.2", "R38.1"]),
    ("R39.1", "R39 on the P0_4 side", ["U4.15"]), ("R39.2", "R39 to GND", [G]), ("J13.1", "J13 1 +5V", [P5]), ("J13.3", "J13 3 GND", [G]),
    ("U4.16", "P0_5: R41 10k from J14 SIG", ["R41.2"]), ("J14.2", "J14 SIG: R40 4.7k to +5V, R41, R42 18k", ["R40.2", "R41.1"]),
    ("R42.1", "R42 on the P0_5 side", ["U4.16"]), ("R42.2", "R42 to GND", [G]), ("J14.1", "J14 1 +5V", [P5]), ("J14.3", "J14 3 GND", [G]),
    ("U4.17", "P0_6: R43 1k from J15 SIG, R44 10k to 3V3P", ["R43.2", "R44.1"]), ("J15.2", "J15 SIG", ["R43.1"]),
    ("J15.1", "J15 1 3V3P", [P3]), ("R44.2", "R44 to 3V3P", [P3]),
    ("U4.8", "P1_1 -> R45 470 -> Q4 base", ["R45.1"]), ("R45.2", "Q4 base, R46 10k to GND", ["Q4.2", "R46.1"]),
    ("U4.9", "P1_2 -> R47 470 -> Q5 base", ["R47.1"]), ("R47.2", "Q5 base, R48 10k to GND", ["Q5.2", "R48.1"]),
    ("TB9.1", "TB9 1 +5V, D2 cathode", [P5, "D2.1"]), ("TB9.2", "TB9 2 Q4 collector, D2 anode", ["Q4.1", "D2.2"]),
    ("TB10.1", "TB10 1 +5V, D3 cathode", [P5, "D3.1"]), ("TB10.2", "TB10 2 Q5 collector, D3 anode", ["Q5.1", "D3.2"]),
    # SSR outputs
    ("Q1.1", "Q1 C -> TB2 2", ["TB2.2"]), ("Q2.1", "Q2 C -> TB3 2", ["TB3.2"]), ("Q3.1", "Q3 C -> TB4 2", ["TB4.2"]),
    ("TB2.1", "TB2 1 +5V", [P5, "TB3.1", "TB4.1"]),
    ("Q1.3", "Q1..Q5 E on GND", [G, "Q2.3", "Q3.3", "Q4.3", "Q5.3", "R22.2", "R23.2", "R24.2", "R46.2", "R48.2"]),
    # ADS1115
    ("U5.2", "ADS1115 GND", [G]), ("U5.5", "ADDR on GND (address 0x48)", [G]),
    ("U5.7", "A0: R33 from J6 PRESS, R34 to GND, C9", ["R33.2", "R34.1", "C9.1"]), ("J6.2", "J6 2 pressure signal", ["R33.1"]),
    ("J6.1", "J6 1 +5V", [P5]), ("J6.3", "J6 3 GND", [G, "R34.2", "C9.2"]),
    ("U5.8", "A1: R35 from +5V, R36 to GND, C10 (supply monitor)", ["R35.2", "R36.1", "C10.1"]), ("R35.1", "R35 on +5V", [P5]),
    ("U5.9", "A2: R65 from J12 A2 row, C15", ["R65.2", "C15.1"]), ("J12.5", "J12 A2 row SIG", ["R65.1"]),
    ("U5.10", "A3: R66 from J12 A3 row, R67, C16", ["R66.2", "R67.1", "C16.1"]), ("J12.2", "J12 A3 row SIG", ["R66.1"]),
    ("J12.1", "J12 A3 row V+ = +5V", [P5]), ("J12.4", "J12 A2 row V+ = 3V3P", [P3]),
    ("J12.28", "J12 power row 1 3V3P", [P3]), ("J12.29", "J12 power row 2 +5V", [P5]), ("J12.30", "J12 power row 3 GND", [G]),
    # level shift / ultrasonic sensor
    ("JP1.1", "JP1 1 = +5V", [P5]), ("JP1.2", "JP1 2 = J11 VCC, C14", ["J11.1", "C14.1"]),
    ("J11.3", "J11 3 Echo -> R63 sensor side", ["R63.1"]), ("J11.4", "J11 4 GND", [G]),
    ("J10.4", "J10 4 GND", [G]), ("J9.2", "J9 2 GND", [G]),
    ("J7.1", "J7 1 +5V", [P5]), ("J7.3", "J7 3 GND", [G]), ("J8.1", "J8 1 +5V", [P5]), ("J8.3", "J8 3 GND", [G]),
]
J12 = [("P0_7", 7), ("P1_0", 10), ("P1_3", 13), ("P1_4", 16), ("P1_5", 19), ("P1_6", 22), ("P1_7", 25)]
AW = {"P0_7": 18, "P1_0": 7, "P1_3": 10, "P1_4": 19, "P1_5": 20, "P1_6": 21, "P1_7": 22}
for i, (p, first) in enumerate(J12):
    ra, rb = 49 + 2 * i, 50 + 2 * i
    EXP += [("J12.%d" % first, "J12 %s row V+ = 3V3P" % p, [P3]), ("J12.%d" % (first + 2), "J12 %s row GND" % p, [G]),
            ("J12.%d" % (first + 1), "J12 %s row SIG -> R%d 1k" % (p, ra), ["R%d.1" % ra]),
            ("U4.%d" % AW[p], "AW9523 %s: R%d, R%d 10k" % (p, ra, rb), ["R%d.2" % ra, "R%d.1" % rb]),
            ("R%d.2" % rb, "R%d pull-up to 3V3P" % rb, [P3])]
bad = 0
rows = []
for a, what, same in EXP:
    r, p = a.split(".")
    n = net(r, p)
    others = [s for s in same if net(*s.split(".")) != n]
    ok = not others and n != "" and not n.startswith("unconnected")
    rows.append((a, n, what, "OK" if ok else "FAIL " + ",".join(others)))
    bad += not ok
for nc, what in (("U4.6", "AW9523 RST: not connected (pull-up on the module)"), ("U5.6", "ADS1115 ALRT unused")):
    n = net(*nc.split("."))
    ok = n == "" or n.startswith("unconnected")
    rows.append((nc, n, what, "OK" if ok else "FAIL")); bad += not ok
w = max(len(r[1]) for r in rows)
for r in rows:
    print("%-6s %-*s %-4s %s" % (r[0], w, r[1], r[3][:4], r[2]) if r[3] == "OK" else "%-6s %-*s %s  %s" % (r[0], w, r[1], r[3], r[2]))
print("%d pads checked, %d failed" % (len(rows), bad))
sys.exit(1 if bad else 0)
