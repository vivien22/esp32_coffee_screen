# Multimeter test plan: carrier and interconnect boards

Bench procedure, from the bare boards to the first start in the machine. Do the steps in order, tick the box, write the value on the line. **Every stage ends with a gate: do not go on until it passes.** Nothing here has been tried on the real boards yet.

**Boards here before the components?** Start with the [bare board test plan](bare_board_test_plan.md): it tests every net with pictures of the pads, and replaces stage 1 below (except 1.3 for the modules you did not have, and 1.21). Then come back to stage 0.

**Sources** (short names used below): *spec* = `carrier_spec.md`; *dec* = `decisions.md`; *net* = the net tables of `kicad/carrier/build_carrier.py` and `kicad/interconnect/build_interconnect.py`, read again pad by pad in the two `.kicad_pcb` files; *LD* = `datasheets/power/LD1117-DocID2572-Rev31.pdf`; *AW* = AW9523B data sheet; *IRM* = IRM-30 data sheet; *Ada* = Adafruit MAX31865 guide; *calc* = computed here from the resistor values; *estimate* = usual behaviour of such a part, no source in the repository.

**Notation**
- `J4.17` = pin 17 of J4. Pin 1 is the square pad.
- `(x, y)` = position in mm on the board. Carrier: from the back-left corner of the main body, y towards the front, as on `images/board_placement.png`. Interconnect: from the top-left corner, y down, as on `images/interconnect_placement.png`.
- **VR** = the +5 V rail you really measure (TB1.1 to TB1.2). Voltages below are for VR = 5.00 V; the factor is given where it matters.
- OL = open circuit. "0 Ω" = under 1 Ω after subtracting the resistance of the leads (touch the probes together first).
- Modes: **Ω**, **BEEP** (continuity), **DIODE**, **V DC**, **mA DC**.
- Default tolerance: ±3 % on a resistance or a divider voltage (1 % resistors plus the meter).

## Discrepancies found

| # | Where | Disagreement | Used in this plan |
|---|---|---|---|
| D1 | R9 | *Net*, bill of materials in KiCad and order list: 4.7 kΩ. *Spec* and *dec* (2026-12-21): **1 kΩ** | 1 kΩ. Steps 2.2, 3.12, 4.5 |
| D2 | PN2222A pin order | The CDIL sheet says 1 C, 2 B, 3 E in its list and E B C on its drawing (*dec*, order list). Pads are 1 C, 2 B, 3 E | **E-B-C, measured on 2026-12-31** (M0.7 of the assembly plan): turn the part by 180° |
| D3 | AW9523 inputs | Adafruit's schematic: "IO: 5V Safe". *AW*, absolute maximum: −0.3 V to VCC, so **3.3 V here** | The data sheet. Never 5 V on a U4 pin |
| D4 | MAX31865 pin order | Text of the Adafruit guide: Vin, 3Vo, GND. Its photo, the *net* and the *spec*: **VIN, GND, 3V3** | The photo. Checked on the module in 2.8 |
| D5 | MAX31865 reference resistor | *Ada*: 430 Ω. Test program (`test/src/board_config.h`) and `coffee_screen`: 428 Ω | Both expected temperatures are given in 5.15 |
| D6 | LD1117 data sheet | The *spec* quotes Rev 38, the file in the repository is Rev 31. Pin order, tab, 10 µF minimum and dropout at 100 mA agree | Rev 31 |
| D7 | State line at the top of the *spec* | It says the interconnect board and `pcbway/` are still the version of 2026-12-15. *Dec*, `CLAUDE.md` and `commande.md` say rebuilt on 2026-12-17 | 2026-12-17 (names and nets match the KiCad files) |
| D8 | J13 / J14 before the inputs are configured | *Spec*: "at most 0.33 mA" into a U4 output at 0. A 5 V push-pull sensor gives 5 V / 10 kΩ = 0.5 mA (*calc*) | Harmless either way |

The pin numbers of the *net* tables, the KiCad boards and the *spec* agree everywhere they were compared (ribbon, U1, U3, U4, U5, J1 to J15, TB1 to TB10, JP1, transistors, polarised parts).

---

## Stage 0: rules and equipment

**Mains**
- Stages 1 to 5 are done on a table, boards **out of the machine**, with **no 230 V anywhere**: no SSR output, no dimmer terminal and no IRM-30 connected.
- Stage 6 is the only one near the mains. Before touching anything there: **pull the machine's plug out of the wall**. The ON/OFF switch is not enough, the electronics stay powered (*spec*).
- Never put a probe on the 230 V side while the machine is plugged in. If you are not at ease with mains work, have stage 6 done or checked by a qualified person.

**Two supplies: the exact rule** (*spec*, "Circuits", D1, and XIAO schematic)
- The XIAO 5V pin **is** the USB VBUS, with nothing in between. D1 (1N5819) lets current go from the +5 V rail to the XIAO, not back.
- **USB plugged with the 5 V supply on:** allowed once D1 is fitted and tested (3.10, 4.8).
- **USB alone:** only the XIAO runs; the rail, 3V3P and all modules must stay off.
- **Never connect 5 V to U1 pad 14 or to D1.1 yourself.** Before D1 is tested, never use both supplies.

**Bench habits**
- Power off, and TP1 under 0.5 V, before you solder, plug or unplug anything (C1 + C17 = 440 µF).
- One hand for the probe. Clip the black probe to GND with a crocodile clip and move only the red one.
- **The most dangerous probe slip is +5 V onto 3V3P**: it can destroy the display (3.6 V maximum), the XIAO inputs and U4's inputs at once. The two touch at U3.2 / U3.3, J12.28 / J12.29, J12.1 / J12.4 and JP1. Measure the rails at **TP1, TP2, TP3**, not there.
- Never leave the red lead in the mA / 10 A socket: in that socket the meter is a short circuit.
- Touch earthed metal before handling the XIAO and the modules; hold boards by their edges.

**Equipment**
- [ ] **0.1** Multimeter with Ω, BEEP, DIODE, V DC, mA DC; fine probes; crocodile clips; a few female jumper wires. Battery and leads checked: probes together = ______ Ω.
- [ ] **0.2** 5 V bench source: a USB charger or power bank with a cut USB cable, ending in a **JST XH 2-pin plug for TB1**. Find + and − with the meter, not by wire colour. Open voltage = ______ V. *Expected 4.75 to 5.25 V.* Outside: do not use it. (Many power banks switch off at a low current: use a charger if that happens.)
- [ ] **0.3** **Current limiter:** two spare 33 Ω resistors in series (66 Ω) in the + wire. A dead short then draws 5 / 66 = 76 mA, 0.19 W in each 0.6 W resistor. Measured = ______ Ω. *Expected 66 Ω.*
- [ ] **0.4** For the runs without the 66 Ω: a 500 mA fuse in the + wire if you have one (1 A once the XIAO uses Wi-Fi: the *spec* counts 0.4 to 0.6 A at most).
- [ ] **0.5** Test parts, all from the order's spares: 470 Ω (dummy load), 10 kΩ, two 1 kΩ, 100 Ω, 33 Ω. One 1.5 V cell.

*With a current-limited bench supply* (none is mentioned in the documents): set 5.00 V and 100 mA instead of the 66 Ω, then 300 mA with modules, 800 mA with the XIAO. You gain a current reading and a rail that stays at 5.00 V. It replaces 0.2 to 0.4.

**GATE 0:** the source is between 4.75 and 5.25 V, its polarity is known and marked, the 66 Ω is in place.

---

## Stage 1: bare boards, before soldering

Five of each were ordered. Choose one of each, number it.

Steps 1.4 to 1.20 are ticked in advance: covered by PCBWay's electrical test ("Panel test", 2026-12-19), not measured with the multimeter.

- [ ] **1.1** Look at both faces: no scratch, no copper bridge between close pads (J4 / J5, U1 half-holes, U4 / U5 rows), outline and holes right. Interconnect: the 5.2 x 5.2 mm cutout near (43.8, 25.5) exists.
- [ ] **1.2** Lay the XIAO on its pads: the 23 half-holes fall on them, USB-C towards the left edge. (It is a print check too: *dec*, "XIAO checked".)
- [ ] **1.3** Lay the AW9523 and the ADS1115 on the interconnect board, the MAX31865 and the FPC adapter on the carrier: the **pin names on the module match the names printed on the board**, pin for pin.

**Shorts between rails.** Mode Ω, highest range. *Expected: OL for every pair* (a bare board has no component). Any reading, even 1 MΩ: clean, measure again, otherwise take another board.

| ☐ | Step | Board | Probes | Pair | Value |
|---|---|---|---|---|---|
| [x] | 1.4 | carrier | TP1 – TP3 | +5V / GND | |
| [x] | 1.5 | carrier | TP2 – TP3 | 3V3P / GND | |
| [x] | 1.6 | carrier | TP1 – TP2 | +5V / 3V3P | |
| [x] | 1.7 | carrier | U1.12 (9.3, 16.0) – TP3, then – TP1, – TP2, – U1.14 | XIAO 3V3 / all | |
| [x] | 1.8 | carrier | U1.14 (4.2, 16.0) – TP3, then – TP1, – TP2 | XIAO 5V / all | |
| [x] | 1.9 | interconnect | TB1.1 – TB1.2 | +5V / GND | |
| [x] | 1.10 | interconnect | J9.1 – TB1.2 | 3V3P / GND | |
| [x] | 1.11 | interconnect | TB1.1 – J9.1 | +5V / 3V3P | |

**Continuity of the nets that matter most.** Mode BEEP. *Expected: 0 Ω inside each row* (*net*).

| ☐ | Step | Board | These points are all joined |
|---|---|---|---|
| [x] | 1.12 | carrier | **+5V:** TP1, J4.1, J4.2, J4.3, **U3.3** (47.2, 22.1), C1.1, C2.1, C5.2, D1.2 (2.1, 5.8), R6.1, R9.1 |
| [x] | 1.13 | carrier | **3V3P:** TP2, J4.17, **U3.2** (47.2, 19.6), C6.1, J1.7, J2.1, J3.3, R15.1, R16.1, R19.1 |
| [x] | 1.14 | carrier | **GND:** TP3, J4.4, .5, .9, .11, .13, .19, **U3.1** (47.2, 17.1), C1.2, C6.2, J1.8, **J2.2**, J3.4, U1.13 |
| [x] | 1.15 | carrier | **XIAO supply:** D1.1 (2.1, 13.4) – U1.14. And C7.1, C8.1 – U1.12 |
| [x] | 1.16 | interconnect | **+5V:** TB1.1, J5.1, .2, .3, C17.1, J6.1, J7.1, J8.1, J13.1, J14.1, TB2.1, TB3.1, TB4.1, TB9.1, TB10.1, J12.1, J12.29, JP1.1 |
| [x] | 1.17 | interconnect | **3V3P:** J9.1, J5.17, J10.1, C13.1, U4.1, U5.1, J15.1, J12.4, J12.7, J12.28, JP1.3 |
| [x] | 1.18 | interconnect | **GND:** TB1.2, J5.4, .5, .9, .11, .13, .19, U4.2, U5.2, U5.5, J9.2, J10.4, J11.4, Q1.3 to Q5.3 |
| [x] | 1.19 | interconnect | **Transistors:** C pads (square): Q1.1 – TB2.2, Q2.1 – TB3.2, Q3.1 – TB4.2, Q4.1 – TB9.2, Q5.1 – TB10.2. B pads (middle): Q1.2 – J5.6, Q2.2 – J5.7, Q3.2 – J5.8 |
| [x] | 1.20 | interconnect | **JP1:** JP1.2 – J11.1. And **OL** between JP1.1, .2 and .3 (nothing bridged yet) |

- [ ] **1.21** Ribbon orientation. Carrier J4: pin 1 (square) at (17.6, 6.8), front row, on the XIAO side; the odd row and the key notch are towards the front. Interconnect J5: pin 1 at (11.7, 8.2), top left; odd row and key notch on the left. Hold each box header on its pads: its notch and its triangle must match before you solder it.

**GATE 1:** no reading between any two rails, every row continuous.

---

## Stage 2: loose parts, before soldering

- [ ] **2.1 Divider resistors for the ADC.** Read R33, R34, R35, R36 with the same meter, same 20 k range, same session, without touching both leads (*dec*). Label each one. Read R66 / R67 too.

| Part | Nominal | Expected (1 %) | Measured |
|---|---|---|---|
| R33 | 10 kΩ | 9.90 to 10.10 | 9.98 kΩ (2026-12-31) |
| R34 | 12 kΩ | 11.88 to 12.12 | 12.00 kΩ (2026-12-31) |
| R35 | 10 kΩ | 9.90 to 10.10 | 9.97 kΩ (2026-12-31) |
| R36 | 12 kΩ | 11.88 to 12.12 | 12.00 kΩ (2026-12-31) |
| R66 / R67 | 10 / 12 kΩ | as above | / |

  Enter R33 to R36 in `test/src/board_config.h` before you build the program.
- [ ] **2.2** Sort all resistors by measuring them, not by their bands: 33, 100, 470 Ω, 1, 4.7, 10, 12, 18 kΩ, each within 1 % (plus the meter). Put a **1 kΩ** in the bag marked **R9**, and set **R64 aside: it is not fitted**.
- [ ] **2.3 Diodes.** DIODE, red on the end without band, black on the band. 1N5819: ______ V, *estimate 0.15 to 0.35*. 1N4148: ______ V, *estimate 0.5 to 0.7*. Reversed: OL for both.
- [ ] **2.4 PN2222A pin order**, one part, then check that all have the same marking and shape. Flat side towards you, legs down: legs a (left), b (middle), c (right).
  1. DIODE, red on b, black on a, then on c: *both 0.55 to 0.75 V (estimate)*: b is the base, NPN. Otherwise stop: not the expected part.
  2. Which one is the collector? 5 V source with its 66 Ω. **470 Ω** from + to leg a, leg c to −, **10 kΩ** from + to b. Read V DC across the 470 Ω: ______ V. Swap a and c: ______ V.
  3. The connection with the **higher** voltage (*estimate over 4 V*, against under 3 V the other way) has the collector on the 470 Ω. If the two values are close, repeat with another part; do not guess.
  4. Write it down: a = ____, b = B, c = ____. On the board, C goes in the **square** pad, at the back / top (letters C, B, E are printed). An E-B-C part is only turned by 180° (*dec*). **Result of 2026-12-31 (M0.7 of the assembly plan): a = E, b = B, c = C, so turn it: flat side to the right, opposite to the printed outline.**
- [ ] **2.5 LD1117V33.** Printed side towards you, legs down: 1 GND, 2 VOUT, 3 VIN from left to right; tab = VOUT (*LD*, figure 2). BEEP tab – middle leg = 0 Ω. The tab is a **live 3.3 V** surface.
- [ ] **2.6 Capacitors.** Electrolytics C1, C17: stripe = −, long leg = +. Tantalums C6, C7, C13: find the **+** mark on the body (polarity not given by the shop: not checked). No + mark visible: do not fit it. Mode Ω on each: rises towards OL, never stays near 0.
- [ ] **2.7 Joy-it ADS1115.** Printed order VDD, GND, SCL, SDA, ADDR, ALRT, A0 to A3 (manual). Ω: VDD – GND = ______ (*not a short; value not checked*). **ADDR – VDD must not be 0 Ω**: the board ties ADDR to GND, so a link there would short 3V3P. SDA – VDD = ______, SCL – VDD = ______ (*10 kΩ assumed in dec, not checked*; needed in 4.17).
- [ ] **2.8 MAX31865.** Printed order VIN, GND, 3V3, CLK, SDO, SDI, CS, RDY. If pins 2 and 3 are the other way round, stop: do not plug it. VIN – GND not a short. The two "2 Wire" jumpers are closed: F+ – RTD+ = 0 Ω and F− – RTD− = 0 Ω. Check this **before** removing the terminal blocks (*spec*). Rref marking 4300 (= 430 Ω).
- [ ] **2.9 Adafruit AW9523.** VIN – GND not a short. SCL – VIN, SDA – VIN and RST – VIN = 10 kΩ each; INT – VIN not 10 kΩ (no pull-up); A0 and A1 jumpers open (address 0x58). **Solder the pins in the outer row P0_1 ... P1_7 and in the row VIN ... P0_0.** The row just inside P0_1 ... P1_7 is all VCC (JP2 on Adafruit's board): pins there do not fit the sockets and would join VCC to everything. Check: P0_1 – VIN is not 0 Ω.
- [ ] **2.10 Display chain**, adapter + ribbon + display, plugged into nothing. The mapping FPC pin n = header pin n is an **assumption** of the *spec*. BEEP from each header pin of the adapter to the named contact of the display's FPC connector: 1 BLK, 2 CS, 3 DC, 4 RES, 5 SDA, 6 SCL, **7 VCC, 8 GND**. *Expected 0 Ω each.* If the order is reversed (1 on GND), **do not plug it into J1**. Header pin 7 – pin 8 is not a short.
- [ ] **2.11 Encoder.** GA – VCC = ______, GB – VCC = ______, *6.6 kΩ with the contacts open* (*spec*, measured). Turn slowly if a contact is closed. Order GA, GB, VCC, GND. Knob pushed: GA – GND = ______ (*not checked*; record).
- [ ] **2.12 HC-SR04P.** "HC-SR04P" printed on it, no mode resistor fitted, order VCC, Trig, Echo, GND. If it says HC-SR04 only, stop: it needs 5 V, JP1 1-2 and R64.
- [ ] **2.13 Ribbon**, both plugs crimped. BEEP pin n – pin n for the 20 wires. Then OL between each pair of neighbours at one end, and in particular **3 – 4** and **17 – 18, 17 – 19**. A plug crimped the wrong way round joins +5 V to GND.
- [ ] **2.14 XIAO alone, on USB**, with nothing soldered to it, antenna plugged in. Flash the test program (`test/README.md`). V DC, black on the metal shell of the USB-C:
  - 5V half-hole: ______ V, *4.75 to 5.25 V*.
  - 3V3 half-hole: ______ V, *3.2 to 3.4 V (estimate; the converter's sheet is not in the repository)*.
  - D5, D8, D9 (GPIO 6, 7, 8, the SSR commands): ______ V, *under 0.1 V*.

  5V, GND and 3V3 are neighbours: use a fine probe. The page opens; "Rails & ADC" shows 3V3P absent, "I2C scan" finds nothing, outputs are refused.

**GATE 2:** resistors noted, transistor order known, U3 identified, ribbon perfect, XIAO flashed and its page seen. **The XIAO cannot be unplugged once soldered: do not solder a XIAO that failed 2.14.**

---

## Stage 3: assembly, with tests in between

Solder in the order given. After each block: look at the joints with a lens, brush off the residue, measure with the **power off** unless V DC is written.

### 3A. Interconnect board

- [ ] **3.1 Power entry:** TB1, C17 (+ at the left, square pad), C18, J5. Ω, red on TB1.1, black on TB1.2: the value climbs to OL (C17 charging). *Stays under 1 kΩ: short, stop.*
- [ ] **3.2** 5 V through the 66 Ω on TB1. V DC, TB1.1 – TB1.2: ______ V, *within 0.05 V of the source*. J5.1, .2, .3 – J5.4: the same. J9.1 – TB1.2: *0 V*. Power off.
- [ ] **3.3 Resistors** R22 to R63 and R65 to R67, **not R64**; capacitors C9 to C16 (C13: + at the left, square pad); JP1: **bridge pads 2-3 only** (middle and right, "3V3").
- [ ] **3.4 JP1.** BEEP: J11.1 – J9.1 = 0 Ω. J11.1 – TB1.1 = **not 0**. J9.1 – TB1.1 = **not 0** (all three pads bridged would put 5 V on 3V3P). R64 empty.
- [ ] **3.5** Ω, no transistor, no module, ribbon unplugged:

| ☐ | Probes | Expected | From | Value |
|---|---|---|---|---|
| [ ] | TB1.1 – TB1.2 | **9.4 kΩ** (wait for C17) | 22 k // 32.7 k // 32.7 k | |
| [ ] | J9.1 – TB1.2 (3V3P – GND) | climbs to OL | only capacitors | |
| [ ] | J5.6, J5.7, J5.8 – GND | 10 kΩ each | R22, R23, R24 | / / |
| [ ] | J6.2 – GND | 22.0 kΩ | R33 + R34 | |
| [ ] | J12.2 – GND | 22.0 kΩ | R66 + R67 | |
| [ ] | TB6.1, TB7.1, TB8.1, TB5.1 – J9.1 | 11.0 kΩ each | 1 k + 10 k | / / / |
| [ ] | J15.2 – J9.1 | 11.0 kΩ | R43 + R44 | |
| [ ] | J12.8, .11, .14, .17, .20, .23, .26 – J9.1 | 11.0 kΩ each | R49 to R62 | |
| [ ] | J12.5 – U5.9 | 1.0 kΩ | R65 | |
| [ ] | J11.3 – J5.16 | 10 kΩ | R63 | |
| [ ] | J5.16 – GND | OL | R64 not fitted | |
| [ ] | U4.8 – Q4.2, U4.9 – Q5.2 | 470 Ω | R45, R47 | / |

- [ ] **3.6 Transistors and diodes:** Q1 to Q5 with C in the square pad (2.4); D2, D3 with the **band at the top** (pad 1, +5V). Then the connectors, sockets (use the module as a jig) and J12. Do not plug any module.
- [ ] **3.7** DIODE, black on GND: red on J5.6, J5.7, J5.8: *0.55 to 0.75 V (estimate)* ______ / ______ / ______. Red on TB9.2, black on TB9.1: *0.5 to 0.7 V (estimate)* (D2) ______; the same on TB10 (D3) ______; about 0.0 = diode shorted; no reading below 1 V = diode reversed or open. Repeat the first two lines of 3.5.
- [ ] **3.8 Each transistor stage, powered.** 5 V through the 66 Ω on TB1. Dummy load **470 Ω** across the output connector (5 / 470 = 10.6 mA, like an SSR input: 10 to 15 mA in the *spec*). Drive: touch the free end of a **10 kΩ** joined to TB1.1 on the point given. V DC **across the 470 Ω**.

| ☐ | Output (load) | Touch | Not touched: 0 V | Touched: over 3.8 V |
|---|---|---|---|---|
| [ ] | TB2 pump | J5.6 | | |
| [ ] | TB3 boiler | J5.7 | | |
| [ ] | TB4 valve | J5.8 | | |
| [ ] | TB9 | Q4.2 (57.5, 56.3) | | |
| [ ] | TB10 | Q5.2 (74.5, 56.3) | | |

  (The 66 Ω takes about 0.7 V: a correct stage gives about 4.2 V.) Voltage without the touch: shorted or wrong part. Touched but clearly lower: transistor turned the wrong way. **Never touch J5.6 to .8 with a bare +5 V wire: it burns the base.**
- [ ] **3.9** 5 V without the 66 Ω (fuse if you have one), no load. VR = ______ V. V DC, black on TB1.2:

| ☐ | Point | Expected | Value |
|---|---|---|---|
| [ ] | J9.1, J5.17 (3V3P) | under 0.1 V: it comes from the carrier | |
| [ ] | U5.8 (38.8, 36.0) | 2.73 V = VR x 12 / 22 | |
| [ ] | U5.7, U5.10 (A0, A3) | 0 V | / |
| [ ] | J13.2, J14.2 | 4.28 V = VR x 28 / 32.7 | / |
| [ ] | U4.15, U4.16 (P0_4, P0_5) | **2.75 V** = VR x 18 / 32.7. Over 3.3 V: stop, R39 / R42 | / |

### 3B. Carrier board, without the XIAO

- [ ] **3.10 Power path:** J4, C1 (+ at the left, square pad), C2, **U3** (tab towards the right edge), C5, C6 (+ = square pad, towards the **front**), D1 (**band towards the front**, next to the XIAO). Then:
  - Ω TP1 – TP3 and TP2 – TP3, red on TP1 / TP2: *no short; the value through U3 is not checked* ______ / ______. TP1 – TP2 not 0 Ω: ______.
  - DIODE red TP1, black U1.14: *0.15 to 0.35 V (estimate)* ______. Reversed: must not conduct.
  - C6.1 – TP2 = 0 Ω and C6.2 – TP3 = 0 Ω, the + mark of the part on C6.1.
- [ ] **3.11** 5 V through the 66 Ω: + on **TP1**, − on **TP3** (wire loops). V DC, black on TP3:

| ☐ | Point | Expected | Value |
|---|---|---|---|
| [ ] | TP1 | the source less 0.3 to 0.7 V (U3 takes 5 to 10 mA, *LD* table 7) | |
| [ ] | TP2 | 3.1 to 3.37 V (its input is under the 4.75 V of the data sheet here) | |

  TP1 more than 1 V under the source, TP2 over 3.4 V or U3 warm: power off at once. Swapped legs or C6 reversed.
  Then without the 66 Ω: TP1 = ______ V; TP2 = ______ V, ***3.235 to 3.365 V*** (*LD* table 7). U1.14 = ______ V, *a little under TP1 (no load; 4.6 to 4.7 V once the XIAO draws, spec)*. U1.12 = 0 V.
- [ ] **3.12 The rest except the XIAO:** resistors R1 to R21 (**R9 = 1 kΩ**), C3, C4, C7 (+ at the left, square pad), C8, sockets J1, J2, connector J3. Offer the XIAO first: if C7 / C8 stop the iron from reaching its back row, fit them after it. Ω, power off, ribbon unplugged:

| ☐ | Probes | Expected | From | Value |
|---|---|---|---|---|
| [ ] | TP1 – J4.20 | **1.0 kΩ** (4.0 to 4.7 kΩ = R9 is a 4.7 k: replace it) | R9 // the rest | |
| [ ] | TP1 – J4.18 | 4.0 to 4.7 kΩ | R6 // the rest | |
| [ ] | J4.18 – U1.8, J4.20 – U1.16 | 6.5 to 8.5 kΩ | R7, R10 // the rest | / |
| [ ] | J4.6 – U1.6, J4.7 – U1.9, J4.8 – U1.10 | 1.0 kΩ | R1, R2, R3 | / / |
| [ ] | J4.15 – U1.1, J4.16 – U1.2 | 1.0 kΩ | R13, R14 | / |
| [ ] | J4.10 – U1.17, J4.12 – U1.18 | 100 Ω | R20, R21 | / |
| [ ] | TP2 – U1.17, TP2 – U1.18 | 4.7 kΩ | R15, R16 | / |
| [ ] | TP2 – U1.3 | 10 kΩ | R19 | |
| [ ] | J3.1 – U1.4, J3.2 – U1.5 | 1.0 kΩ | R4, R5 | / |
| [ ] | J1.4 – U1.7 | 1.0 kΩ | R12 | |
| [ ] | J1.5 – U1.21, J1.6 – U1.22 | 33 Ω | R18, R17 | / |
| [ ] | J1.1 – U1.20, J1.2 – U1.19, J1.3 – U1.11 | 0 Ω | direct | |
| [ ] | J2.4 – U1.22, J2.5 – U1.23, J2.6 – U1.21, J2.7 – U1.15 | 0 Ω | direct | |

**GATE 3:** the five stages switch, no voltage over 3.3 V on U4.15 / U4.16, TP2 between 3.235 and 3.365 V, R9 = 1 kΩ. The XIAO and the modules are still in their bags.

---

## Stage 4: power-up, alone then joined

### 4A. The two boards joined, no XIAO, no module

- [ ] **4.1** Ribbon plugged, power off. Ω TB1.1 – TB1.2: ______ *(not a short; U3 is in parallel with 5.8 kΩ of resistors)*. BEEP TB1.1 – TP1, TB1.2 – TP3, J9.1 – TP2 = 0 Ω. TB1.1 – J9.1 not 0 Ω.
- [ ] **4.2** 5 V through the 66 Ω on **TB1** (never on TP1 any more). TP1: ______ V, *the source less 0.3 to 0.8 V*. TP2: ______ V, *3.1 to 3.37 V*. Lower: power off, unplug the ribbon, go back to 3.9 / 3.11.
- [ ] **4.3** Without the 66 Ω. VR at TB1 = ______ V; TP1 = ______ V, *within 0.02 V of VR*; TP2 = ______ V, *3.235 to 3.365*; J9.1 = ______ V, *within 0.01 V of TP2*.
- [ ] **4.4** Total current, mA DC in series in the + wire: ______ mA. *Expected 6 to 11 mA* (U3 5 to 10, pull-ups 0.9). Over 30 mA: stop. Put the lead back in the V socket.
- [ ] **4.5 The 23 pads of the XIAO: the most important table of this plan.** V DC, black on TP3. **No pad except 14 may be over 3.4 V** (a GPIO stands 3.6 V at most, *spec*). "Float" = nothing drives it: a few hundred mV or less, drifting.

| ☐ | Pads | Expected | Value |
|---|---|---|---|
| [ ] | 14 (5V) | a little under TP1 | |
| [ ] | 12 (3V3) | 0 V | |
| [ ] | 13 (GND) | 0 V | |
| [ ] | 17, 18 (SDA, SCL) | 3.3 V | / |
| [ ] | 3 (INT) | 3.3 V | |
| [ ] | 8 (flow In, GPIO 44) | 2.75 V = VR x 18 / 32.7 | |
| [ ] | 16 (flow Out, GPIO 39) | **3.10 V** = VR x 18 / 29 (2.75 V = R9 is a 4.7 k) | |
| [ ] | 6, 9, 10 (pump, boiler, valve) | 0 V | / / |
| [ ] | 1, 2, 4, 5, 7, 11, 15, 19, 20, 21, 22, 23 | float | |

- [ ] **4.6 SSR commands through R1 to R3 and the ribbon.** 470 Ω across the output. Touch the pad with a wire from **TP2 (3V3P, not TP1)**. V DC across the 470 Ω: *0 V, then over VR − 0.3 V*. Pad 6 → TB2: ______. Pad 9 → TB3: ______. Pad 10 → TB4: ______. Only that output may move.
- [ ] **4.7 Every connector.** Power on, no XIAO, no module. V DC, black on TB1.2. Resistances are for power off, ribbon plugged, to GND.

| ☐ | Connector | Pin: net, volts | Power off, to GND |
|---|---|---|---|
| [ ] | TB1 | 1: +5V **VR**; 2: GND 0 | – |
| [ ] | TB2, TB3, TB4 | 1: +5V **VR**; 2: collector, floats | – |
| [ ] | TB9, TB10 | 1: +5V **VR**; 2: collector, floats | – |
| [ ] | TB5 to TB8 | 1 (lower pad): SIG **3.3**; 2: GND 0 | – |
| [ ] | J6 pressure | 1: +5V **VR**; 2: **0**; 3: GND 0 | pin 2: 22 kΩ |
| [ ] | J7 flow In | 1: +5V **VR**; 2: **4.28**; 3: GND 0 | – |
| [ ] | J8 flow Out | 1: +5V **VR**; 2: **4.83**; 3: GND 0 | – |
| [ ] | J9 dimmer | 1: **3.3**; 2: GND 0; 3 SDA, 4 SCL: **3.3** | – |
| [ ] | J10 I2C | 1: **3.3**; 2 SCL, 3 SDA: **3.3**; 4: GND 0 | – |
| [ ] | J11 level | 1: **3.3** (**VR here = JP1 wrong, stop**); 2, 3: float; 4: GND 0 | – |
| [ ] | J12 row A3 | 1: **+5V VR**; 2: 0; 3: GND | pin 2: 22 kΩ |
| [ ] | J12 row A2 | 4: **3.3**; 5: float; 6: GND | pin 5: OL |
| [ ] | J12 rows P0_7 to P1_7 | 7, 10, 13, 16, 19, 22, 25: **3.3**; the next pin: 3.3; the third: GND | – |
| [ ] | J12 row PWR | 28: **3.3**; 29: **+5V VR**; 30: GND. Neighbours: one probe only, no slip | – |
| [ ] | J13, J14 | 1: +5V **VR**; 2: **4.28**; 3: GND 0 | – |
| [ ] | J15 | 1: **3.3**; 2: **3.3**; 3: GND 0 | – |
| [ ] | J3 encoder | 1, 2: float; 3: **3.3**; 4: GND 0 | – |
| [ ] | J1 display | 7: **3.3**; 8: GND 0; 1 to 6: float | – |
| [ ] | J2 MAX31865 | 1: **3.3**; 2: GND 0; 3 to 8: float | – |

**GATE 4A:** 4.5 passes without exception. Otherwise the XIAO is not soldered.

### 4B. The XIAO

- [ ] **4.8** Ribbon unplugged, power off, no USB. Solder one corner pad, align, then the others. Then BEEP from the **half-hole on the module** to its test point, *0 Ω*:

| Pad → point | Pad → point | Pad → point | Pad → point |
|---|---|---|---|
| 14 → D1.1 | 23 → J2.5 | 1 → R13.2 | 17 → R20.2 |
| 13 → TP3 | 10 → R3.2 | 15 → J2.7 | 4 → R4.1 |
| 12 → C8.1 | 22 → J2.4 | 2 → R14.2 | 18 → R21.2 |
| 11 → J1.3 | 9 → R2.2 | 16 → R11.1 | 5 → R5.1 |
| | 21 → J2.6 | 3 → R19.2 | 19 → J1.2 |
| | 8 → R8.1 | 6 → R1.2 | 20 → J1.1, 7 → R12.1 |

  - [ ] Neighbours **not** joined (no beep). Back edge, in this order: 14, 13, 12, 11, 23, 10, 22, 9, 21, 8. Front edge: 1, 15, 2, 16, 3, 17, 4, 18, 5, 19, 6, 20, 7.
- [ ] **4.9 USB alone**, ribbon still unplugged. D1.1: ______ V, *4.75 to 5.25*. C8.1: ______ V, *3.2 to 3.4*. **TP1: ______ V and TP2: ______ V, under 0.5 V** (*estimate: D1 only leaks*). TP1 above 1 V: unplug, D1 is reversed, shorted or bridged. The page still opens.
- [ ] **4.10 External 5 V alone:** USB out, ribbon in, 5 V on TB1 (1 A source, no 66 Ω: the Wi-Fi peaks need it). TP1 = ______, *VR less about 0.02 V*. TP2 = ______, *3.235 to 3.365*. D1.1 = ______, *4.6 to 4.7 V (spec)*. C8.1 = ______, *3.2 to 3.4*. TB2.2, TB3.2, TB4.2 with the 470 Ω across: *0 V across the load* ______ / ______ / ______.
- [ ] **4.11 Both supplies**, only if 4.9 and 4.10 passed: plug the USB in while the 5 V is on. TP1 and TP2 do not move: ______ / ______.

### 4C. The modules, one at a time

For each: **power off, TP1 under 0.5 V**, plug the module with its pin 1 on the square pad, power on, read TP2, touch the module and U3.

| ☐ | Step | Module | Check before power | TP2 (3.235 to 3.365 V) |
|---|---|---|---|---|
| [ ] | 4.12 | U5 ADS1115 | VDD at the left (21.0, 36.0) | |
| [ ] | 4.13 | U4 AW9523 | VIN at the lower left (26.4, 16.4) | |
| [ ] | 4.14 | U2 MAX31865 | VIN at the right (51.6, 42.0) | |
| [ ] | 4.15 | J3 encoder | GA at the left | |
| [ ] | 4.16 | J1 display | pin 1 at the front right; 2.10 passed | |

- [ ] **4.17** I2C pull-ups with U4 and U5 plugged, **power off**, Ω J10.3 – J10.1 and J10.2 – J10.1: ______ / ______. *About 3.2 kΩ if the ADS1115 module has no pull-up, about 2.45 kΩ if it has 10 kΩ (calc). Under 1.5 kΩ: look for the cause.*
- [ ] **4.18** After 10 minutes with everything on: U3 *barely warm* (at 100 mA: 1.7 V x 0.1 A x 50 °C/W = 9 °C above the air). **Too hot to keep a finger on: power off**, something overloads 3V3P. (The tab is 3.3 V, safe to touch, not to short.)
- [ ] **4.19** Total current with the page open: ______ mA. *Under 600 mA (spec).*

**GATE 4:** TP2 in range with every module, U3 barely warm, no output on.

---

## Stage 5: the test page (`test/`), checked with the multimeter

**Before opening the page:** gate 4 passed; no SSR, dimmer or sensor of the machine connected; 5 V on TB1; measured R33 to R36 in the program. At the start all outputs are off. They need the arm switch, and they go off by themselves when the page stops talking.

### I2C scan
- [ ] **5.1** Found: **0x48** (ADS1115) and **0x58** (AW9523). 0x49: ADDR is on VDD. 0x59 to 0x5B: an address jumper of the AW9523 is closed; **stop**, some outputs would start high. (0x50 appears only with the dimmer.)

### Rails & ADC
"V at pin" is the voltage on the ADS1115, "V before divider" the one on the connector. *Expected: page and multimeter within 1.5 %.* **Never more than 3.3 V on an ADS1115 pin** (manual), so never more than 3.3 V on J12.5.

| ☐ | Step | Do | Multimeter | Page should show |
|---|---|---|---|---|
| [ ] | 5.2 | nothing | TB1.1 – TB1.2 = | A1: the same VR (2.73 V at the pin) |
| [ ] | 5.3 | J6 empty | J6.2 = 0 V | A0 0 V; **pressure = fault**, no value in bar |
| [ ] | 5.4 | 1.5 V cell: + on J6.2, − on J6.3 | J6.2 – J6.3 = | A0 the same. Pressure = (V / VR − 0.1) / 0.8 x 12: **3.0 bar** for 1.50 V and 5.00 V |
| [ ] | 5.5 | two 1 kΩ in series from J6.1 to J6.3, middle on J6.2 | J6.2 – J6.3 = (2.44 V) | A0 the same; **5.8 bar** |
| [ ] | 5.6 | wire J6.1 – J6.2 | VR | A0 = VR (2.73 V at the pin); pressure = fault (ratio 1.0) |
| [ ] | 5.7 | 1.5 V cell: + on J12.5, − on J12.6 | = | A2 the same |
| [ ] | 5.8 | same cell: + on J12.2, − on J12.3 | = | A3 the same |

The pressure sensor itself gives 0.5 V (0 bar) to 4.5 V (12 bar), i.e. 0.27 to 2.45 V at the pin. At rest, plugged on J6 (red +, yellow signal, black −; check the crimping first): J6.2 = 10 % of VR, 0.50 V: ______.

### Inputs
Short SIG to GND with a wire and watch the page; release. V DC on the SIG pin.

| ☐ | Step | Short | Input | Open | Closed |
|---|---|---|---|---|---|
| [ ] | 5.9 | TB6.1 – .2, TB7.1 – .2, TB8.1 – .2, TB5.1 – .2 | start, select, steam, ON/OFF | 3.3 V | 0 V (0.30 V at the U4 pin; it needs under 0.4 V, *AW*) |
| [ ] | 5.10 | J13.2 – .3, J14.2 – .3 | spare 5 V, P0_4 and P0_5 | 4.28 V | 0 V |
| [ ] | 5.11 | J15.2 – .3 | spare 3.3 V, P0_6 | 3.3 V | 0 V |
| [ ] | 5.12 | J12 pins 8–9, 11–12, 14–15, 17–18, 20–21, 23–24, 26–27 | P0_7, P1_0, P1_3 to P1_7 | 3.3 V | 0 V |

Each contact moves only its own line. An open input reading 0 V: U4 is not configured (its pins start as outputs at 0).

### Outputs
- [ ] **5.13** 470 Ω across the output under test, V DC across it. Not armed: a command does nothing. Then arm, one pulse at a time (up to 3 s for the boiler, 5 s for pump and valve, 10 s for TB9 / TB10; for the boiler tick "No PT100 on the bench"). *Expected: 0 V, then over VR − 0.3 V, then 0 V.*

| ☐ | Output | Off | On | Other outputs stay at 0 V |
|---|---|---|---|---|
| [ ] | TB2 pump | | | |
| [ ] | TB3 boiler | | | |
| [ ] | TB4 valve | | | |
| [ ] | TB9 (P1_1) | | | |
| [ ] | TB10 (P1_2) | | | |

- [ ] **5.14 Safety, with the 470 Ω on TB2.** During a long pulse: (a) close the browser tab: 0 V within about 1 s; (b) again, press RESET on the XIAO: 0 V at once; (c) again, "ALL OFF": 0 V at once. **Any failure: no mains test.**

### Temperature
Use a resistor in place of the PT100, on the PT100 plug of U2. Measure it first: 0.4 Ω of error is 1 °C.

- [ ] **5.15**

| ☐ | Resistor | PT100 law (Rref 430) | Program as delivered (Rref 428) | Page |
|---|---|---|---|---|
| [ ] | nothing | fault | fault | |
| [ ] | wire (short) | fault | fault | |
| [ ] | 100.0 Ω | 0.0 °C | −1.2 °C | |
| [ ] | 120.0 Ω | 51.6 °C | 50.1 °C | |
| [ ] | 133 Ω (100 + 33, spares) | 85.5 °C | 83.9 °C | |
| [ ] | 138.5 Ω | 100.0 °C | 98.3 °C | |

R = 100 x (1 + 3.9083e-3 T − 5.775e-7 T²). A 1 % resistor of 100 Ω is worth ±2.6 °C: use its measured value (at 0 °C, 0.39 Ω per °C). The second column assumes that the module's resistor is exactly 430 Ω; 428 is the value your present firmware uses with this module.

### Flow
- [ ] **5.16** J7 and J8 empty: J7.2 = ______, *4.28 V*; J8.2 = ______, *4.83 V*; both levels high on the page.
- [ ] **5.17** Tap a wire J7.2 – J7.3: "flow In" counts, "flow Out" does not. The same on J8.2 – J8.3 for "flow Out". One tap gives several counts (the wire bounces): normal. The wire carries 1 mA (J7) or 5 mA (J8).
- [ ] **5.18** Wire J7.2 – J7.1, then J8.2 – J8.1 (a 5 V push-pull sensor): level high, and V DC on R8.1 / R11.1 of the carrier = ______ / ______, ***3.21 V** = VR x 18 / 28*. Over 3.5 V: stop.
- [ ] **5.19** Real sensors, wire order checked first (**a wrong order destroys the Digmesa**, its data sheet; the USN-HS06PD order varies by batch). J8, turbine still: GPIO side (R11.1) about 3.1 V or under 0.5 V, depending on its position. Do not blow compressed air into the Digmesa (data sheet).

### Encoder
- [ ] **5.20** J3.1 and J3.2, contacts open: *3.3 V*. Turn right, then left: the count goes up, then down. Push: the push is seen and J3.1 = ______ V, ***under 0.8 V*** (about 1.6 V: the 0 Ω modification is missing, *spec* J3).

### Level
- [ ] **5.21** J11.1 = ______ V, *3.3 V (JP1 2-3)*. Sensor not plugged: "no echo". Power off, plug the HC-SR04P, power on. A flat board at 20 cm, then 50 cm: ______ / ______ mm, *within 1 cm (estimate)*. Echo is a short pulse: the multimeter only shows a low average.
- [ ] **5.22** With the ribbon at its final length: 5 minutes of readings with no false input change (wires INT, TRIG and ECHO are side by side).

### Display
- [ ] **5.23** Each pattern: right colours, no line, no flicker. Backlight 0, 50, 100 %: J1.1 = ______ / ______ / ______ V, *0 / about 1.65 / 3.3 V (average of the PWM)*. TP2 stays in range at 100 %.

### Dimmer
- [ ] **5.24** J9 empty: pin 1 = 3.3 V, pins 3 and 4 = 3.3 V, pin 2 = GND. (Done in 4.7; repeat if the I2C bus was touched.)
- [ ] **5.25** Only if the dimmer is **out of the machine, with nothing on its AC terminals**: Ω between each of the 4 low-voltage pins and each AC terminal = **OL**. Then plug it on J9 (power off first): 0x50 answers, 0 Hz. Absent: it is probably still in UART mode (*spec*, J9). Its supply current is not documented; TP2 must stay in range: ______.

**GATE 5:** every line above passes, and 5.14 passes three times in a row.

---

## Stage 6: in the machine

**230 V can kill. For each step marked UNPLUGGED, the machine's plug is out of the wall and in your sight.** Then wait 5 minutes and check V DC under 0.5 V between TB1.1 and TB1.2. If you have a doubt about a mains wire, stop and ask a qualified person.

**Never measure live:** SSR output terminals, dimmer AC terminals, pump, boiler, valve, ON/OFF switch, IRM-30 input. An SSR that is "off" still lets 230 V through on its output (measured, *dec*).

### 6A. UNPLUGGED: insulation and wiring
A multimeter only finds gross faults. It is not a 500 V insulation test.

- [ ] **6.1** Earth pin of the plug – metal body: ______ Ω, *under 1 Ω*. Then, with the 5 V wires in place, – board GND (TB1.2 wire): *under 1 Ω*, the GND is tied to earth on purpose (*spec*, Ground).
- [ ] **6.2** Ω, 20 M range, ON/OFF switch in both positions. L pin, then N pin of the plug, to each of: earth, +5 V wire, GND wire. *OL, or a value that climbs to several MΩ (estimate).* A steady value under 1 MΩ: stop.
- [ ] **6.3** Low-voltage side of each SSR (both input wires, unplugged from the board) to each of its output terminals: *OL*. The same for the dimmer's 4 pins to its AC terminals: *OL* (measured OL on 2026-12-09, *spec*).
- [ ] **6.4 Contacts for TB5 to TB8**, wires unplugged from the board: each wire to L and to N, switch in both positions: *OL*. The steam switch was a 230 V switch: **none of its former mains wires may remain** (*spec*). Closed contact: *under 10 Ω*.
- [ ] **6.5** The original safety thermostat / thermal fuse is still in series with the boiler element: follow the wire. An SSR usually fails closed; nothing on these boards replaces it.
- [ ] **6.6** SSR input polarity: the wire of TBx.1 goes to **+**, TBx.2 to **−**. The pump uses the **DC-DC** SSR (an AC SSR does not work on it, *dec*). U3's tab, the boards and the spacers touch no metal.
- [ ] **6.7** Label every JST XH plug: all ten 2-pin plugs are identical.

### 6B. The 5 V supply alone
- [ ] **6.8** UNPLUGGED: clip the meter (V DC) on the free 5 V plug, insulate it, leave it off the board, close the machine. Plug in: ______ V, *4.875 to 5.125 V (IRM); 5.01 V measured on 2026-12-09*. Check the sign: + on pin 1. Unplug, wait.

### 6C. First start, no load can run
- [ ] **6.9** UNPLUGGED. Connect in this order: 5 V (TB1), ribbon, contacts (TB5 to TB8), sensors (J6, J7, J8), encoder, display, PT100, level sensor. **Leave unplugged: TB2, TB3, TB4 and J9.** Close the machine so that no 230 V part can be touched. Use a socket behind a 30 mA differential breaker.
- [ ] **6.10** Plug in. Use the page over Wi-Fi, not a USB cable. Read on the page: rail ______ V (*4.875 to 5.125*), temperature near the room's, pressure near 0 bar, ON/OFF, steam and buttons follow the hand. Nothing hums, nothing heats. Unplug.

### 6D. Loads, one at a time
Between two loads: UNPLUG, wait, connect the next one, close. **One hand near the wall plug during each test.** If anything stays on after the pulse: pull the plug.

- [ ] **6.11 Valve** (TB4 only): pulse 0.5 s: one click on, one off.
- [ ] **6.12 Pump** (TB2 and the dimmer on J9; they are in series). **Water in the tank, portafilter off.** First the dimmer: 0x50 answers, 50 Hz shown (0 Hz: the module started before the mains; unplug, switch the machine ON, plug in again). Then dimmer + pump, 1 s, then 3 s, with the dimmer **level at 100 %** (the page proposes 20 %; the pump gives no water up to 40 %) and the same hold on both, dimmer first: it pumps, "flow In" counts, silence afterwards. Repeat until water comes out of the group: the boiler is then full. Check the dimmer's and the pump's temperature by hand **after unplugging** (vibration pumps are not covered by the dimmer's documentation).
- [ ] **6.13** Unplugged, look for water near the boards; dry before going on.
- [ ] **6.14 Boiler, last** (TB3), only if 6.12 filled it, the page shows a plausible temperature and "No PT100 on the bench" is **not** ticked. One pulse of 0.5 s, then wait 1 minute. Then one of 3 s. Temperature before ______, after 1 minute ______. *It rises a little, then stops.* Rising for more than a minute after the pulse: treat the SSR as stuck closed: **pull the plug**. No long heating with the test page.
- [ ] **6.15** SSR input voltage, optional, only if TB2 to TB4 can be reached with **no 230 V part within reach**; otherwise skip it. V DC TBx.1 – TBx.2 during a pulse: *about 4.8 V (spec)*.
- [ ] **6.16** Pump running, 5 minutes of short pulses: no I2C error in the log, no false flow pulse with the pump off, the rail stays over 4.875 V.

**GATE 6:** every load goes off by itself, no I2C error, no leak. Only then install the real firmware.

---

## Appendix: known traps of these boards

| Trap | What it does | Tested at |
|---|---|---|
| **R9 = 1 kΩ**, not the 4.7 kΩ of KiCad and the order list | flow Out only 0.28 V above the threshold | 2.2, 3.12, 4.5 |
| **R64 not fitted, JP1 2-3** with the HC-SR04P. JP1 1-2 and R64 go together | JP1 1-2 without R64: 5 V towards GPIO 2. R64 with 2-3: 2.12 V, no reading | 3.3, 3.4, 4.7 |
| JP1: solder over all three pads | +5 V on 3V3P: display, XIAO and U4 inputs at risk | 3.4, 3.9 |
| **J12: row A3 has +5 V** on its V+ pin, all others 3V3P; row PWR has +5 V in the middle | a 3.3 V sensor in the wrong row; a probe slip | 4.7 |
| J12.5 (A2) has no divider | over 3.3 V there damages the ADS1115 | 5.7 |
| PN2222A order C-B-E or E-B-C | weak or no switching | 2.4, 3.8 |
| **U3 tab = VOUT**, live 3.3 V | any metal contact shorts 3V3P | 2.5, 6.6 |
| U3.2 / U3.3 side by side | a probe slip puts 5 V on 3V3P: use TP1 to TP3 | stage 0 |
| Tantalums C6, C7, C13 reversed | they can burn. + side: C6 front, C7 left, C13 left | 2.6, 3.3, 3.10 |
| AW9523 "5V Safe" on Adafruit's drawing | wrong here: 3.3 V maximum | 3.9 |
| AW9523 board: inner row all VCC | header in the wrong row shorts everything | 2.9 |
| AW9523 pins start as **outputs at 0** | inputs read 0 V until configured; TB9 / TB10 off | 5.9 to 5.12 |
| AW9523 reset is not wired | TB9 / TB10 keep their state while the XIAO resets | leave no load there |
| MAX31865: GND is pin 2, 3V3 pin 3 | swapped in the *spec* until 2026-12-17 | 2.8 |
| MAX31865 jumpers for 2 wires | fault or false temperature | 2.8, 5.15 |
| Ribbon plug crimped the wrong way round | +5 V to GND (wires 3 / 4) | 2.13 |
| All ten XH 2-pin plugs are identical | 5 V into a control input, or a short through a contact | 6.7 |
| **J15 is on 3.3 V**, J6, J7, J8, J13, J14 on 5 V | a 5 V output on J15 exceeds U4's limit through only 1 kΩ | 4.7 |
| J3, J9, J10, J11 take the same plug | harmless according to the *spec*, but the bus stops | mark the plugs |
| No fuse on the 5 V side; the IRM-30 gives 6 A | a short heats tracks and wires (it protects itself at 105 to 160 % only) | stages 3 and 4 before 6 |
| D1 reversed or shorted | the USB would feed the whole rail | 3.10, 4.9 |
| USB alone with a program that drives its pins high | feeds the unpowered modules through their inputs. The test program releases them; another sketch may not | 4.9 |
| GPIO 6, 7, 8 at power-up | expected low only (X5 of the *spec*; the test program's README confirms it from the ESP32-S3 data sheet, which is not in the repository) | watch the 470 Ω in 4.10 |
| Dimmer ships in UART mode; it keeps its level through a reset | absent at 0x50; the pump SSR stays the real cut-off | 5.25, 6.12 |

**Not checked (no source found):** polarity marks and size of the tantalums; CDIL transistor order; pull-ups of the ADS1115 module; FPC adapter pin mapping and ribbon type; resistance of U3 when unpowered; tolerance of the XIAO's 3.3 V; leakage of D1; GA to GND resistance with the knob pushed; input current and minimum voltage of your three SSRs; supply current of the DimmerLink; insulation values of the machine; time for the mains side to discharge after unplugging (5 minutes is a precaution, not a data sheet value).
