# -*- coding: utf-8 -*-
"""Checks, pad by pad, the nets of the carrier parts whose pin order matters, against docs/carrier_spec.md written out again here
(independently of the table in build_carrier.py). Each expectation names the pads that must share the net, so a swapped pin or a
wrong resistor side shows up. The copper itself is checked by the DRC (0 unconnected, schematic parity 0).
    "C:/Program Files/KiCad/10.0/bin/python.exe" verify_nets.py
"""
import os, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
b = pcbnew.LoadBoard(os.path.join(HERE, "carrier.kicad_pcb"))
def net(ref, pad): return b.FindFootprintByReference(ref).FindPadByNumber(pad).GetNetname().lstrip("/")

# (ref.pad, function from the data sheet / spec, pads that must be on the same net)
EXP = [
    ("U3.1", "LD1117V33 GND (ST DocID2572 fig. 2)", ["J4.4", "C5.1"]),
    ("U3.2", "LD1117V33 VOUT = 3V3P (tab)", ["J4.17", "C6.1", "J1.7", "J2.1", "J3.3", "TP2.1"]),
    ("U3.3", "LD1117V33 VIN = +5V", ["J4.1", "J4.2", "J4.3", "C5.2", "C1.1", "D1.2", "TP1.1"]),
    ("D1.2", "1N5819 anode: +5V rail", ["J4.1"]),
    ("D1.1", "1N5819 cathode: XIAO 5V (castellation 14)", ["U1.14"]),
    ("C1.1", "C1 + (220 uF) on +5V", ["J4.1"]), ("C1.2", "C1 - on GND", ["J4.4"]),
    ("C6.1", "C6 + (tantalum) on 3V3P", ["U3.2"]), ("C6.2", "C6 - on GND", ["J4.4"]),
    ("C7.1", "C7 + (tantalum) on XIAO 3V3 (castellation 12)", ["U1.12", "C8.1"]), ("C7.2", "C7 - on GND", ["U1.13"]),
    ("J3.1", "J3 GA: R4 -> GPIO 4 (D3)", ["R4.2"]), ("J3.2", "J3 GB: R5 -> GPIO 5 (D4)", ["R5.2"]),
    ("J3.3", "J3 VCC: 3V3P", ["U3.2"]), ("J3.4", "J3 GND", ["J4.4"]),
    ("R4.1", "R4 other side: GPIO 4 = U1 pad 4", ["U1.4"]), ("R5.1", "R5 other side: GPIO 5 = U1 pad 5", ["U1.5"]),
]
RIB = {1: "+5V", 2: "+5V", 3: "+5V", 4: "GND", 5: "GND", 9: "GND", 11: "GND", 13: "GND", 19: "GND"}
for k in RIB: EXP.append(("J4.%d" % k, "ribbon %d: %s" % (k, RIB[k]), ["U3.3" if RIB[k] == "+5V" else "U3.1"]))
EXP += [
    ("J4.6", "ribbon 6 pump: R1 -> GPIO 6 (D5, pad 6)", ["R1.1"]), ("R1.2", "R1 GPIO side", ["U1.6"]),
    ("J4.7", "ribbon 7 boiler: R2 -> GPIO 7 (D8, pad 9)", ["R2.1"]), ("R2.2", "R2 GPIO side", ["U1.9"]),
    ("J4.8", "ribbon 8 valve: R3 -> GPIO 8 (D9, pad 10)", ["R3.1"]), ("R3.2", "R3 GPIO side", ["U1.10"]),
    ("J4.10", "ribbon 10 SDA: R20 -> GPIO 40 (pad 17), R15 to 3V3P", ["R20.1"]), ("R20.2", "R20 GPIO side", ["U1.17", "R15.2"]),
    ("J4.12", "ribbon 12 SCL: R21 -> GPIO 41 (pad 18), R16 to 3V3P", ["R21.1"]), ("R21.2", "R21 GPIO side", ["U1.18", "R16.2"]),
    ("R15.1", "R15 pull-up to 3V3P", ["U3.2"]), ("R16.1", "R16 pull-up to 3V3P", ["U3.2"]),
    ("J4.14", "ribbon 14 INT: GPIO 3 (D2, pad 3), R19 to 3V3P", ["U1.3", "R19.2"]), ("R19.1", "R19 to 3V3P", ["U3.2"]),
    ("J4.15", "ribbon 15 TRIG: R13 -> GPIO 1 (D0, pad 1)", ["R13.1"]), ("R13.2", "R13 GPIO side", ["U1.1"]),
    ("J4.16", "ribbon 16 ECHO: R14 -> GPIO 2 (D1, pad 2)", ["R14.1"]), ("R14.2", "R14 GPIO side", ["U1.2"]),
    ("J4.17", "ribbon 17: 3V3P", ["U3.2"]),
    ("J4.18", "ribbon 18 flow In: R6 to +5V, R7 10k", ["R6.2", "R7.1"]), ("R7.2", "-> GPIO 44 (D7, pad 8), R8 18k, C3", ["U1.8", "R8.1", "C3.1"]),
    ("J4.20", "ribbon 20 flow Out: R9 to +5V, R10 10k", ["R9.2", "R10.1"]), ("R10.2", "-> GPIO 39 (pad 16), R11 18k, C4", ["U1.16", "R11.1", "C4.1"]),
    ("R6.1", "R6 4.7k to +5V", ["U3.3"]), ("R9.1", "R9 4.7k to +5V", ["U3.3"]), ("R8.2", "R8 to GND", ["U3.1"]), ("R11.2", "R11 to GND", ["U3.1"]),
    ("J1.1", "J1 1 BLK: GPIO 10 (pad 20)", ["U1.20"]), ("J1.2", "J1 2 CS: GPIO 42 (pad 19)", ["U1.19"]),
    ("J1.3", "J1 3 DC: GPIO 9 (D10, pad 11)", ["U1.11"]), ("J1.4", "J1 4 RES: R12 -> GPIO 43 (D6, pad 7)", ["R12.2"]),
    ("R12.1", "R12 GPIO side", ["U1.7"]), ("J1.5", "J1 5 SDA=MOSI: R18 -> GPIO 11 (pad 21)", ["R18.1"]), ("R18.2", "R18 GPIO side", ["U1.21", "J2.6"]),
    ("J1.6", "J1 6 SCL=SCK: R17 -> GPIO 12 (pad 22)", ["R17.1"]), ("R17.2", "R17 GPIO side", ["U1.22", "J2.4"]),
    ("J1.7", "J1 7 VCC: 3V3P", ["U3.2"]), ("J1.8", "J1 8 GND", ["U3.1"]),
    ("J2.1", "J2 VIN: 3V3P", ["U3.2"]), ("J2.2", "J2 GND (Adafruit silkscreen: VIN GND 3V3)", ["U3.1"]), ("J2.4", "J2 CLK: GPIO 12", ["U1.22"]),
    ("J2.5", "J2 SDO: GPIO 13 (pad 23)", ["U1.23"]), ("J2.6", "J2 SDI: GPIO 11", ["U1.21"]), ("J2.7", "J2 CS: GPIO 38 (pad 15)", ["U1.15"]),
]
bad = 0
rows = []
for a, what, same in EXP:
    r, p = a.split(".")
    n = net(r, p)
    ok = all(net(*s.split(".")) == n for s in same) and n != ""
    others = [s for s in same if net(*s.split(".")) != n]
    rows.append((a, n, what, "OK" if ok else "FAIL " + ",".join(others)))
    bad += not ok
for nc in ("J2.3", "J2.8"):                                  # 3Vo and RDY: not connected
    n = net(*nc.split("."))
    ok = n.startswith("unconnected")
    rows.append((nc, n, "3Vo / RDY unused", "OK" if ok else "FAIL")); bad += not ok
w = max(len(r[1]) for r in rows)
for r in rows:
    print("%-6s %-*s %-4s %s" % (r[0], w, r[1], r[3][:4], r[2]) if r[3] == "OK" else "%-6s %-*s %s  %s" % (r[0], w, r[1], r[3], r[2]))
print("%d pads checked, %d failed" % (len(rows), bad))
sys.exit(1 if bad else 0)
