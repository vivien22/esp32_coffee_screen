# Bare board test plan: carrier and interconnect boards

To do when the boards arrive, **before the components and before any soldering**: a fault found now costs one board out of five, not the parts soldered on it. It replaces stage 1 of the [populated board test plan](test_plan.md), which takes over once the components are there (stage B8 says where). Nothing here has been tried on the real boards yet.

**Read from:** `kicad/carrier/carrier.kicad_pcb` and `kicad/interconnect/interconnect.kicad_pcb`, unchanged since the tag `ordered-2026-12`. In the ordered copper Gerbers, the net and the position of every pad are the same as in KiCad (compared on 2026-12-24). All the tables of nets, pads and holes, and the pictures, are written by `tools/bare_board_tables.py`: do not edit them by hand.

**What the boards are**
- Two layers of copper, 1.6 mm thick. No inner layer, so nothing is hidden from the eye except what is under the solder mask.
- **No mains voltage and no 12 or 24 V on either board.** The highest voltage is +5V. The 230 V stays on the SSRs, the dimmer and the supply, which are off the boards.
- **Electrical test made at the factory by PCBWay** ("Panel test" of 2026-12-19 in the order tracking). Steps B3 to B6 are therefore ticked in advance: taken as passed, **not measured with the multimeter**. Untick a step if you do it again.

<!-- BEGIN coverage -->

| Board | Copper layers | Nets with two pads or more | Nets tested end to end | Pads touched | Pads alone on their net |
|---|---|---|---|---|---|
| carrier | 2 | 39 | 39 | 127 / 129 | J2.3, J2.8 |
| interconnect | 2 | 59 | 59 | 264 / 266 | U4.6, U5.6 |

<!-- END coverage -->

**Notation**
- `J4.17` = pin 17 of J4. Pin 1 is the square pad. The names are the ones printed on the board, except U1, J1 to J15, TB1 to TB10: their name is printed next to them with their function.
- `(x, y)` = position in mm. Carrier: from the back-left corner of the main body (the tabs are outside), y towards the front. Interconnect: from the top-left corner, y down. Hold the boards as on the pictures.
- **OL** = open circuit. **Ω** and **BEEP** = the modes of the multimeter.
- In the pictures, a line joins two pads to probe. It is not the path of the track. The dot marks the pad to hold.

**If you are short of time**, the most useful part is: stage B1, stage B3, the power tables of B4 and B5, and the GND lines B6.1 and B6.19. The rest makes sure that no signal is cut.

---

## Stage B0: equipment and method

- [ ] **B0.1** Multimeter with BEEP and Ω. Probes together = ______ Ω: subtract it from every reading below.
- [ ] **B0.2** Two fine probes. For the pads of U1 (0.8 mm wide), a sewing needle held in each crocodile clip does the job. Do not scratch: the needle goes on the pad, not on the green mask.
- [ ] **B0.3** Caliper, ruler, magnifier or phone camera with zoom, a strong lamp to light the board from the side.
- [ ] **B0.4** Clean hands, boards held by their edges, on a dry, non-conducting table. Touch only the probes by their plastic: your fingers across two pads read as a few hundred kΩ to a few MΩ (*estimate*).

**What a bare board reads.** There is only copper, so there are only two correct answers:
- **Joined:** under 1 Ω once the leads are subtracted. The longest thin tracks (0.25 mm wide, about 10 cm) are worth about 0.2 Ω (*calculated for 35 µm of copper*). Between 1 and 5 Ω: clean the pads and measure again; if it stays, treat it as a fault.
- **Not joined: OL** on the highest range. The display may move for an instant while the copper planes charge. A steady value, even 10 MΩ, is not normal: clean with isopropyl alcohol, dry, measure again.

---

## Stage B1: reception

- [ ] **B1.1** Count: carriers ______ / 5, interconnects ______ / 5. Write a number on each board with a marker, in a corner without copper pads.
- [x] **B1.2** Electrical test at the factory: made, step "Panel test" of the PCBWay tracking, 2026-12-19 15:47 (GMT+8). Stages B3 to B6 are therefore only an optional confirmation.
- [ ] **B1.3** Both boards say **Rev 1.0**. Green mask, white printing on the front only (none was ordered on the back), pads silver-coloured (lead-free tin), no bare copper colour.
- [ ] **B1.4** Both faces, lit from the side: no scratch through the mask, no copper or tin bridge between close pads. Look closely at the two rows of U1, J4 / J5, the rows of U4 and U5, and JP1. The vias are covered with mask: this is wanted.
- [ ] **B1.5** The printing is readable, mostly the + of C1, C6, C7, C13 and C17, the bands of D1, D2 and D3, and the letters C, B, E of Q1 to Q5. A faint thin outline is only cosmetic.
- [ ] **B1.6** Hold each board up to the light: every hole is open. The mounting holes H1 to H4 have **no metal** on their wall; all the others do.

<!-- BEGIN drills -->

| Board | Drill | Holes | Used by |
|---|---|---|---|
| carrier | 0.3 mm | 152 | vias (covered with solder mask) |
| carrier | 0.8 mm | 58 | C1, C2, C3, C4, C5, C6, C7, C8, R1, R2, R3, R4, R5, R6, R7, R8, R9, R10, R11, R12, R13, R14, R15, R16, R17, R18, R19, R20, R21 |
| carrier | 1 mm | 43 | J1, J2, J3, J4, TP1, TP2, TP3 |
| carrier | 1.1 mm | 2 | D1 |
| carrier | 1.2 mm | 3 | U3 |
| interconnect | 0.3 mm | 160 | vias (covered with solder mask) |
| interconnect | 0.8 mm | 131 | C9, C10, C11, C12, C13, C14, C15, C16, C17, C18, D2, D3, Q1, Q2, Q3, Q4, Q5, R22, R23, R24, R25, R26, R27, R28, R29, R30, R31, R32, R33, R34, R35, R36, R37, R38, R39, R40, R41, R42, R43, R44, R45, R46, R47, R48, R49, R50, R51, R52, R53, R54, R55, R56, R57, R58, R59, R60, R61, R62, R63, R64, R65, R66, R67 |
| interconnect | 0.95 mm | 18 | J6, J7, J8, J13, J14, J15 |
| interconnect | 1 mm | 106 | J5, J9, J12, TB1, TB2, TB3, TB4, TB5, TB6, TB7, TB8, TB9, TB10, U4, U5 |
| interconnect | 1.1 mm | 8 | J10, J11 |

<!-- END drills -->

- [ ] **B1.7** Carrier outline. *Expected within 0.3 mm (limit chosen here):* total length with the tabs **82.0** = ______; body length **68.0** = ______; body width **58.0** = ______; tab width **42.0** = ______ mm.
- [ ] **B1.8** Interconnect outline: **100.0** x **70.0** = ______ x ______ mm.
- [ ] **B1.9** Thickness at three places, mask included: ______ / ______ / ______ mm. *Expected 1.6 mm, within 10 % (usual tolerance, estimate).* It counts for the length of the screws.
- [ ] **B1.10** Flat: laid on a sheet of glass, the board does not rock and no corner lifts by more than about 0.7 mm (*usual limit, estimate*).
- [ ] **B1.11** Lay each board on its 1:1 template (`images/carrier_1to1.pdf`, `images/interconnect_1to1.pdf`, printed at 100 %; check the scale of the print with the ruler first): outline, holes and pads fall on the drawing.

**Mounting holes.** With the caliper, the distance between two edges is easier than between two centres. *Expected within 0.2 mm (limit chosen here).*

- [ ] **B1.12** Carrier: H1 is near D1, H2 near J3, H3 at the front right, H4 at the front near the cup logo. A M2.5 screw goes through each one freely.

![Carrier, mounting holes](../images/bare_board/carrier_mechanical.png)

<!-- BEGIN carrier_holes -->

| Hole | Position | Diameter | Use |
|---|---|---|---|
| H1 | (6.5, 9) | 2.7 mm | screw into the enclosure post |
| H2 | (6.5, 59) | 2.7 mm | long screw: FPC adapter, spacer, carrier, post |
| H3 | (51.5, 59) | 2.7 mm | screw into the enclosure post, under the MAX31865 |
| H4 | (32.54, 64.7) | 2.7 mm | nylon standoff of the MAX31865 |

| Between | Centre to centre | Jaws inside (nearest edges) | Jaws outside (farthest edges) | Value (mm) |
|---|---|---|---|---|
| H1 – H2 | 50.00 | 47.30 | 52.70 | ____ |
| H2 – H3 | 45.00 | 42.30 | 47.70 | ____ |
| H2 – H4 | 26.66 | 23.96 | 29.36 | ____ |
| H3 – H4 | 19.80 | 17.10 | 22.50 | ____ |

<!-- END carrier_holes -->

- [ ] **B1.13** Interconnect: the four corners, H1 at the top left, H2 top right, H3 bottom left, H4 bottom right.

![Interconnect, mounting holes](../images/bare_board/interconnect_mechanical.png)

<!-- BEGIN interconnect_holes -->

| Hole | Position | Diameter | Use |
|---|---|---|---|
| H1 | (4, 4) | 4.0 mm | self-adhesive spacer AHS 4,8 |
| H2 | (96, 4) | 4.0 mm | self-adhesive spacer AHS 4,8 |
| H3 | (4, 66) | 4.0 mm | self-adhesive spacer AHS 4,8 |
| H4 | (96, 66) | 4.0 mm | self-adhesive spacer AHS 4,8 |

| Between | Centre to centre | Jaws inside (nearest edges) | Jaws outside (farthest edges) | Value (mm) |
|---|---|---|---|---|
| H1 – H2 | 92.00 | 88.00 | 96.00 | ____ |
| H3 – H4 | 92.00 | 88.00 | 96.00 | ____ |
| H1 – H3 | 62.00 | 58.00 | 66.00 | ____ |
| H2 – H4 | 62.00 | 58.00 | 66.00 | ____ |

<!-- END interconnect_holes -->

- [ ] **B1.14** Interconnect, the cutout at (43.8, 25.5), for the spacer of the ADS1115: 5.2 x 5.2 mm = ______ x ______ mm, cut right through, clean edges. A washer of 6 mm must not fall through it.

**GATE B1:** the outline, the holes and the cutout are right on at least two boards of each type.

---

## Stage B2: fit checks with the parts you already have

Nothing is soldered here. Skip the lines whose part you do not have: test_plan.md takes them again (steps 1.2 and 1.3).

- [ ] **B2.1 XIAO on U1.** USB-C towards the left edge, on the printed outline. The 23 half-holes fall on the 23 pads, and each pad shows about 1 mm outside the module, enough for the iron. The names printed on the carrier face the same names on the module. **Do not solder pin headers on the XIAO: it is soldered flat on the carrier.**
- [ ] **B2.2 GPIO expander on U4.** The design uses the **Adafruit AW9523 breakout (product 4886)**, 38.1 x 17.8 mm. It will stand on two 1 x 11 female sockets, so it can be unplugged. Lay it on U4: its two **outer** rows of 11 holes fall on the two rows of the board, 12.7 mm apart. Look through the holes.
- [ ] **B2.3** Compare the 22 names one by one, module and board. Lower row, from the left: VIN, GND, SCL, SDA, INT, RST, P1_0, P1_1, P1_2, P1_3, P0_0. Upper row, from the left: P1_7, P1_6, P1_5, P1_4, P0_7, P0_6, P0_5, P0_4, P0_3, P0_2, P0_1. One name that differs: stop, this is a design error. The module has another row of holes just inside the upper one: it is all VCC. No header there.
- [ ] **B2.4** Fitted without solder, the expander only allows this check of position. Pins resting in 1.0 mm holes touch by chance, and the resistors around U4 are missing. For an electrical test now, see the appendix.
- [ ] **B2.5 Carrier in its enclosure.** The holes H1, H2 and H3 fall on three small posts, and the board goes down flat without forcing against the corner posts. Post hole depth ______ mm (*3 to 3.5*), post hole diameter ______ mm (*just under 2*). These two values choose the screws of the shopping list (`liste_quincaillerie.fr.md`): board 1.6 + hole 3.5 = 5.1 mm, so a screw of **5 mm** (4 mm if the hole is only 3 mm deep): a longer one would touch the bottom before holding the board.
- [ ] **B2.6** The fourth post, at (51.5, 9), has no screw but is under C1: diameter ______ mm. *Expected 5 mm or less; the pad of C1 is 0.6 mm away from a post of 5 mm.*
- [ ] **B2.7** Inside of the enclosure, at the floor: width ______ mm (*60*), length ______ mm (*85*). These two values were never measured with a caliper.
- [ ] **B2.8 FPC adapter** (point X23 of the spec): connector towards the front. When its left hole is over H2, its 8 header holes are over the 8 pads of J1. Test it with two or three cut resistor legs or needles through both boards. Thickness of the adapter ______ mm, diameter of its hole ______ mm. With 1.5 mm and the 11 mm spacer, the long screw is **18 mm with a 0.5 mm washer** (3.4 mm in the post); 16 mm would hold by 1.9 mm only.
- [ ] **B2.9 MAX31865:** its 8 holes over J2, VIN to the right, its names the same as those printed (VIN, GND, 3Vo, CLK, SDO, SDI, CS, RDY). Its front-left hole falls on H4. Diameter of this hole: ______ mm. *Read as 2.5 mm in Adafruit's file: a M2.5 screw may be tight. Try one before buying a set.*
- [ ] **B2.10 Openings of the enclosure** (point X24): with the bare carrier in place, mark with a pencil, in carrier coordinates: left wall y 19.9 to 29.9 (USB-C), back wall x 15.2 to 42.9 (ribbon), front wall x 8.3 to 47 (encoder, display, PT100). **Do not cut yet:** the plugs must be there to confirm.
- [ ] **B2.11 Place of the interconnect board** (point X12). **Machine unplugged from the wall.** Present the bare board: 100 x 70 mm, plus the room for the plugs on the left and right edges. Away from the boiler and the 230 V wires, on a flat, clean surface for four bases of 7.1 mm. Length of ribbon needed from J5 to J4: ______ cm (*30 assumed*). Length of the 5 V wires to TB1: ______ cm. Buy no mains wire yet: its size is written nowhere in the repository.

**GATE B2:** the XIAO and the expander fit, and their names match. If not, solder nothing on any board.

---

## Stage B3: shorts between supply rails

Mode **Ω, highest range**. *Expected: **OL** on every line.* These are all the rails of the two boards; 3V3 and 5V_XIAO are the XIAO's own supplies, LVL_VCC is the supply of the level sensor, joined to nothing until JP1 is bridged.

<!-- BEGIN rails -->

| ☐ | Step | Board | Probes | Rails | Value |
|---|---|---|---|---|---|
| [x] | B3.1 | carrier | TP1 (25.0, 50.0) – TP3 (25.0, 58.0) | +5V / GND |  |
| [x] | B3.2 | carrier | TP2 (25.0, 54.0) – TP3 (25.0, 58.0) | 3V3P / GND |  |
| [x] | B3.3 | carrier | U1.12 (9.3, 16.0) – TP3 (25.0, 58.0) | 3V3 / GND |  |
| [x] | B3.4 | carrier | U1.14 (4.2, 16.0) – TP3 (25.0, 58.0) | 5V_XIAO / GND |  |
| [x] | B3.5 | carrier | TP2 (25.0, 54.0) – TP1 (25.0, 50.0) | 3V3P / +5V |  |
| [x] | B3.6 | carrier | U1.12 (9.3, 16.0) – TP1 (25.0, 50.0) | 3V3 / +5V |  |
| [x] | B3.7 | carrier | U1.14 (4.2, 16.0) – TP1 (25.0, 50.0) | 5V_XIAO / +5V |  |
| [x] | B3.8 | carrier | U1.12 (9.3, 16.0) – TP2 (25.0, 54.0) | 3V3 / 3V3P |  |
| [x] | B3.9 | carrier | U1.14 (4.2, 16.0) – TP2 (25.0, 54.0) | 5V_XIAO / 3V3P |  |
| [x] | B3.10 | carrier | U1.14 (4.2, 16.0) – U1.12 (9.3, 16.0) | 5V_XIAO / 3V3 |  |
| [x] | B3.11 | interconnect | TB1.1 (9.8, 52.2) – TB1.2 (9.8, 54.8) | +5V / GND |  |
| [x] | B3.12 | interconnect | J9.1 (11.9, 39.1) – TB1.2 (9.8, 54.8) | 3V3P / GND |  |
| [x] | B3.13 | interconnect | J11.1 (61.5, 25.0) – TB1.2 (9.8, 54.8) | LVL_VCC / GND |  |
| [x] | B3.14 | interconnect | J9.1 (11.9, 39.1) – TB1.1 (9.8, 52.2) | 3V3P / +5V |  |
| [x] | B3.15 | interconnect | J11.1 (61.5, 25.0) – TB1.1 (9.8, 52.2) | LVL_VCC / +5V |  |
| [x] | B3.16 | interconnect | J11.1 (61.5, 25.0) – J9.1 (11.9, 39.1) | LVL_VCC / 3V3P |  |

<!-- END rails -->

**GATE B3:** sixteen times OL. A board that fails here is put aside: do not try to burn the short away.

---

## Stage B4: continuity of the carrier

Mode **BEEP**, then read the Ω if the meter shows them. *Expected: under 1 Ω on every pad of the line.* Keep the first probe still and touch the others: the first one is the far end of the net, the next ones check its branches. Write the highest value.

### Supplies and GND
![Carrier, supplies and GND](../images/bare_board/carrier_power.png)

<!-- BEGIN carrier_power -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B4.1 | +5V | TP1 (25.0, 50.0) | J4.2 (17.6, 4.2), J4.1 (17.6, 6.8), J4.3 (20.1, 6.8), U3.3 (47.2, 22.1) |  |
| [x] | B4.2 | +5V | TP1 (25.0, 50.0) | C1.1 (48.5, 5.0), C2.1, D1.2, C5.2, R9.1, R6.1 |  |
| [x] | B4.3 | 3V3P | TP2 (25.0, 54.0) | J4.17 (37.9, 6.8), U3.2 (47.2, 19.6), J2.1 (51.6, 42.0), J1.7 (9.9, 48.0), J3.3 (16.7, 59.5) |  |
| [x] | B4.4 | 3V3P | TP2 (25.0, 54.0) | C6.1 (56.1, 20.1), R19.1 (37.6, 47.0), R15.1 (37.6, 50.3), R16.1 (37.6, 53.6) |  |
| [x] | B4.5 | GND | TP3 (25.0, 58.0) | J4.4 (20.1, 4.2), J4.19, J4.13, J4.11, J4.9, J4.5, U3.1, U1.13, J2.2, J1.8, J3.4 |  |
| [x] | B4.6 | GND | TP3 (25.0, 58.0) | C1.2 (51.0, 5.0), C2.2, C6.2, C5.1, C7.2, C8.2, R11.2, C3.2, R8.2, C4.2 |  |
| [x] | B4.7 | 5V_XIAO | U1.14 (4.2, 16.0) | D1.1 (2.1, 13.4) |  |
| [x] | B4.8 | 3V3 | U1.12 (9.3, 16.0) | C8.1 (16.6, 12.5), C7.1 (10.6, 12.5) |  |

<!-- END carrier_power -->

### Commands of the three SSRs
The net changes its name at the resistor: PUMP on the ribbon side, PUMP_IO on the XIAO side. The two are **not** joined on a bare board.

![Carrier, SSR commands](../images/bare_board/carrier_ssr.png)

<!-- BEGIN carrier_ssr -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B4.9 | PUMP | J4.6 (22.7, 4.2) | R1.1 (31.6, 15.0) |  |
| [x] | B4.10 | PUMP_IO | U1.6 (16.9, 33.8) | R1.2 (31.6, 22.6) |  |
| [x] | B4.11 | BOIL | J4.7 (25.2, 6.8) | R2.1 (34.7, 15.0) |  |
| [x] | B4.12 | BOIL_IO | U1.9 (16.9, 16.0) | R2.2 (34.7, 22.6) |  |
| [x] | B4.13 | VALV | J4.8 (25.2, 4.2) | R3.1 (37.8, 15.0) |  |
| [x] | B4.14 | VALV_IO | U1.10 (14.4, 16.0) | R3.2 (37.8, 22.6) |  |

<!-- END carrier_ssr -->

### I2C bus and interrupt
![Carrier, I2C](../images/bare_board/carrier_i2c.png)

<!-- BEGIN carrier_i2c -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B4.15 | SDA | J4.10 (27.7, 4.2) | R20.1 (40.9, 15.0) |  |
| [x] | B4.16 | SDA_IO | U1.17 (10.6, 33.8) | R15.2 (47.8, 50.3), R20.2 (40.9, 22.6) |  |
| [x] | B4.17 | SCL | J4.12 (30.3, 4.2) | R21.1 (44.0, 15.0) |  |
| [x] | B4.18 | SCL_IO | U1.18 (13.1, 33.8) | R16.2 (47.8, 53.6), R21.2 (44.0, 22.6) |  |
| [x] | B4.19 | INT | J4.14 (32.8, 4.2) | R19.2 (47.8, 47.0), U1.3 (9.3, 33.8) |  |

<!-- END carrier_i2c -->

### Flow sensors and water level
![Carrier, flow and level](../images/bare_board/carrier_flow_level.png)

<!-- BEGIN carrier_flow_level -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B4.20 | FIN | J4.18 (37.9, 4.2) | R6.2 (29.1, 33.8), R7.1 (32.4, 26.2) |  |
| [x] | B4.21 | FIN_IO | U1.8 (19.5, 16.0) | R7.2 (32.4, 33.8), R8.1 (35.7, 26.2), C3.1 (25.8, 25.8) |  |
| [x] | B4.22 | FOUT | J4.20 (40.4, 4.2) | R9.2 (39.0, 33.8), R10.1 (42.3, 26.2) |  |
| [x] | B4.23 | FOUT_IO | U1.16 (8.1, 33.8) | R11.1 (45.6, 26.2), R10.2 (42.3, 33.8), C4.1 (25.8, 31.9) |  |
| [x] | B4.24 | TRIG | J4.15 (35.3, 6.8) | R13.1 (48.9, 26.2) |  |
| [x] | B4.25 | TRIG_IO | U1.1 (4.2, 33.8) | R13.2 (48.9, 33.8) |  |
| [x] | B4.26 | ECHO | J4.16 (35.3, 4.2) | R14.1 (52.2, 26.2) |  |
| [x] | B4.27 | ECHO_IO | U1.2 (6.8, 33.8) | R14.2 (52.2, 33.8) |  |

<!-- END carrier_flow_level -->

### Display
![Carrier, display](../images/bare_board/carrier_display.png)

<!-- BEGIN carrier_display -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B4.28 | BLK | J1.1 (17.6, 48.0) | U1.20 (18.2, 33.8) |  |
| [x] | B4.29 | LCD_CS | J1.2 (17.6, 45.5) | U1.19 (15.7, 33.8) |  |
| [x] | B4.30 | DC | J1.3 (15.0, 48.0) | U1.11 (11.9, 16.0) |  |
| [x] | B4.31 | RES | J1.4 (15.0, 45.5) | R12.2 (47.8, 56.9) |  |
| [x] | B4.32 | RES_IO | U1.7 (19.5, 33.8) | R12.1 (37.6, 56.9) |  |
| [x] | B4.33 | MOSI_LCD | J1.5 (12.5, 48.0) | R18.1 (28.5, 15.0) |  |
| [x] | B4.34 | SCK_LCD | J1.6 (12.5, 45.5) | R17.1 (25.4, 15.0) |  |

<!-- END carrier_display -->

### Temperature module and encoder
![Carrier, SPI and encoder](../images/bare_board/carrier_spi_encoder.png)

<!-- BEGIN carrier_spi_encoder -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B4.35 | MOSI | J2.6 (38.9, 42.0) | U1.21 (18.2, 16.0), R18.2 (28.5, 22.6) |  |
| [x] | B4.36 | SCK | J2.4 (44.0, 42.0) | U1.22 (15.7, 16.0), R17.2 (25.4, 22.6) |  |
| [x] | B4.37 | MISO | J2.5 (41.4, 42.0) | U1.23 (13.1, 16.0) |  |
| [x] | B4.38 | MAX_CS | J2.7 (36.3, 42.0) | U1.15 (5.5, 33.8) |  |
| [x] | B4.39 | GA | J3.1 (11.6, 59.5) | R4.2 (19.4, 37.0) |  |
| [x] | B4.40 | GA_IO | U1.4 (11.9, 33.8) | R4.1 (11.8, 37.0) |  |
| [x] | B4.41 | GB | J3.2 (14.1, 59.5) | R5.2 (19.4, 40.6) |  |
| [x] | B4.42 | GB_IO | U1.5 (14.4, 33.8) | R5.1 (11.8, 40.6) |  |

<!-- END carrier_spi_encoder -->

---

## Stage B5: continuity of the interconnect board

Same method, same expected value.

### Supplies and GND
![Interconnect, supplies and GND](../images/bare_board/interconnect_power.png)

<!-- BEGIN interconnect_power -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B5.1 | +5V | TB1.1 (9.8, 52.2) | J12.1 (75.6, 18.5), TB10.1, J12.29, JP1.1, TB4.1, TB9.1, TB3.1, J5.2, J5.1, J5.3, TB2.1, J8.1, J14.1, J13.1, J7.1, J6.1 |  |
| [x] | B5.2 | +5V | TB1.1 (9.8, 52.2) | D3.1 (85.9, 51.8), D2.1, R35.1, R40.1, R37.1, C18.1, C17.1 |  |
| [x] | B5.3 | 3V3P | J9.1 (11.9, 39.1) | J12.4 (75.6, 21.1), J12.7, J12.10, J12.13, J12.16, J12.19, J12.22, J12.28, J12.25, JP1.3, J15.1, J10.1, U4.1, J5.17, U5.1 |  |
| [x] | B5.4 | 3V3P | J9.1 (11.9, 39.1) | R26.2 (96.8, 21.5), R30.2, R32.2, R28.2, R62.2, R60.2, R44.2, R58.2, C13.1, R56.2, R54.2, R52.2, R50.2, C12.1 |  |
| [x] | B5.5 | GND | TB1.2 (9.8, 54.8) | TB6.2 (90.2, 11.0), TB5.2, TB8.2, TB7.2, J12.3, J12.6, J12.9, J12.12, J12.15, J12.18, J12.21, J12.24, J12.27, J12.30, J11.4, Q5.3, Q3.3, J10.4, Q2.3, Q4.3, J5.4, J15.3, U4.2, Q1.3, J5.5, J5.9, J8.3, J5.11, J14.3, J5.13, U5.5, J5.19, J7.3, U5.2, J13.3, J6.3, J9.2 |  |
| [x] | B5.6 | GND | TB1.2 (9.8, 54.8) | C11.2 (85.4, 12.5), R48.2, R64.2, C14.2, R24.2, R46.2, R23.2, C13.2, R22.2, C15.2, R36.2, C10.2, R34.2, R42.2, C9.2, R67.2, C16.2, R39.2, C12.2, C18.2, C17.2 |  |

<!-- END interconnect_power -->

### Outputs to the SSRs (pump, boiler, valve)
![Interconnect, SSR](../images/bare_board/interconnect_ssr.png)

<!-- BEGIN interconnect_ssr -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B5.7 | PUMP | J5.6 (14.3, 13.2) | R22.1 (53.4, 32.2), Q1.2 (49.0, 36.0) |  |
| [x] | B5.8 | BOIL | J5.7 (11.7, 15.8) | R23.1 (62.4, 32.2), Q2.2 (58.0, 36.0) |  |
| [x] | B5.9 | VALV | J5.8 (14.3, 15.8) | R24.1 (71.4, 32.2), Q3.2 (67.0, 36.0) |  |
| [x] | B5.10 | PUMP_SSR | TB2.2 (51.8, 46.0) | Q1.1 (49.0, 33.5) |  |
| [x] | B5.11 | BOIL_SSR | TB3.2 (60.8, 46.0) | Q2.1 (58.0, 33.5) |  |
| [x] | B5.12 | VALV_SSR | TB4.2 (69.8, 46.0) | Q3.1 (67.0, 33.5) |  |

<!-- END interconnect_ssr -->

### I2C bus, interrupt, water level
![Interconnect, I2C and level](../images/bare_board/interconnect_i2c_level.png)

<!-- BEGIN interconnect_i2c_level -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B5.13 | SDA | J9.3 (11.9, 44.2) | J10.3 (55.0, 25.0), U4.4 (34.0, 16.4), J5.10 (14.3, 18.3), U5.4 (28.6, 36.0) |  |
| [x] | B5.14 | SCL | J9.4 (11.9, 46.7) | J10.2 (52.4, 25.0), U4.3 (31.4, 16.4), J5.12 (14.3, 20.9), U5.3 (26.0, 36.0) |  |
| [x] | B5.15 | INT | J5.14 (14.3, 23.4) | U4.5 (36.5, 16.4) |  |
| [x] | B5.16 | TRIG | J5.15 (11.7, 26.0) | J11.2 (64.0, 25.0) |  |
| [x] | B5.17 | ECHO | J5.16 (14.3, 26.0) | R64.1 (63.0, 20.2), R63.2 (60.0, 20.2) |  |
| [x] | B5.18 | ECHO_S | J11.3 (66.6, 25.0) | R63.1 (52.4, 20.2) |  |
| [x] | B5.19 | LVL_VCC | J11.1 (61.5, 25.0) | JP1.2 (61.6, 15.2), C14.1 (66.4, 29.8) |  |

<!-- END interconnect_i2c_level -->

### Pressure, analog inputs, flow sensors
![Interconnect, sensors](../images/bare_board/interconnect_sensors.png)

<!-- BEGIN interconnect_sensors -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B5.20 | PRESS | J6.2 (18.3, 46.0) | R33.1 (25.9, 22.0) |  |
| [x] | B5.21 | A0 | U5.7 (36.2, 36.0) | R34.1 (28.9, 22.0), R33.2 (25.9, 29.6), C9.1 (25.7, 32.4) |  |
| [x] | B5.22 | A1 | U5.8 (38.8, 36.0) | R36.1 (34.9, 22.0), R35.2 (31.9, 29.6), C10.1 (32.0, 32.4) |  |
| [x] | B5.23 | A2_IN | J12.5 (78.1, 21.1) | R65.1 (37.8, 22.0) |  |
| [x] | B5.24 | A2 | U5.9 (41.3, 36.0) | R65.2 (37.8, 29.6), C15.1 (38.4, 32.4) |  |
| [x] | B5.25 | A3_IN | J12.2 (78.1, 18.5) | R66.1 (19.9, 22.0) |  |
| [x] | B5.26 | A3 | U5.10 (43.8, 36.0) | R67.1 (22.9, 22.0), C16.1 (19.3, 32.4), R66.2 (19.9, 29.6) |  |
| [x] | B5.27 | FIN | J5.18 (14.3, 28.5) | J7.2 (29.0, 46.0) |  |
| [x] | B5.28 | FOUT | J5.20 (14.3, 31.0) | J8.2 (40.3, 46.0) |  |

<!-- END interconnect_sensors -->

### Start, select, steam and ON/OFF
![Interconnect, controls](../images/bare_board/interconnect_controls.png)

<!-- BEGIN interconnect_controls -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B5.29 | TB6_SIG | TB6.1 (90.2, 13.5) | R27.1 (76.7, 4.0) |  |
| [x] | B5.30 | P0_0 | U4.11 (51.8, 16.4) | R27.2 (84.3, 4.0), R28.1 (76.7, 7.4) |  |
| [x] | B5.31 | TB7_SIG | TB7.1 (90.2, 59.0) | R29.1 (89.2, 48.5) |  |
| [x] | B5.32 | P0_1 | U4.12 (51.8, 3.7) | R29.2 (96.8, 48.5), R30.1 (89.2, 51.9) |  |
| [x] | B5.33 | TB8_SIG | TB8.1 (90.2, 43.8) | R31.1 (89.2, 33.3) |  |
| [x] | B5.34 | P0_2 | U4.13 (49.2, 3.7) | R31.2 (96.8, 33.3), R32.1 (89.2, 36.7) |  |
| [x] | B5.35 | TB5_SIG | TB5.1 (90.2, 28.7) | R25.1 (89.2, 18.2) |  |
| [x] | B5.36 | P0_3 | U4.14 (46.7, 3.7) | R25.2 (96.8, 18.2), R26.1 (89.2, 21.5), C11.1 (85.4, 10.0) |  |

<!-- END interconnect_controls -->

### Spare inputs J13 to J15
![Interconnect, spare inputs](../images/bare_board/interconnect_spare_in.png)

<!-- BEGIN interconnect_spare_in -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B5.37 | J13_SIG | J13.2 (23.8, 66.0) | R38.1 (23.8, 51.8), R37.2 (20.8, 59.4) |  |
| [x] | B5.38 | P0_4 | U4.15 (44.1, 3.7) | R38.2 (23.8, 59.4), R39.1 (26.8, 51.8) |  |
| [x] | B5.39 | J14_SIG | J14.2 (37.0, 66.0) | R41.1 (37.0, 51.8), R40.2 (34.0, 59.4) |  |
| [x] | B5.40 | P0_5 | U4.16 (41.6, 3.7) | R41.2 (37.0, 59.4), R42.1 (40.0, 51.8) |  |
| [x] | B5.41 | J15_SIG | J15.2 (49.0, 66.0) | R43.1 (47.5, 51.8) |  |
| [x] | B5.42 | P0_6 | U4.17 (39.0, 3.7) | R43.2 (47.5, 59.4), R44.1 (50.5, 51.8) |  |

<!-- END interconnect_spare_in -->

### Spare outputs TB9 and TB10
![Interconnect, spare outputs](../images/bare_board/interconnect_spare_out.png)

<!-- BEGIN interconnect_spare_out -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B5.43 | P1_1 | U4.8 (44.1, 16.4) | R45.1 (62.9, 51.8) |  |
| [x] | B5.44 | TB9_B | Q4.2 (57.5, 56.3) | R46.1 (65.9, 51.8), R45.2 (62.9, 59.4) |  |
| [x] | B5.45 | TB9_OUT | TB9.2 (64.2, 66.0) | Q4.1 (57.5, 53.8), D2.2 (68.9, 59.4) |  |
| [x] | B5.46 | P1_2 | U4.9 (46.7, 16.4) | R47.1 (79.9, 51.8) |  |
| [x] | B5.47 | TB10_B | Q5.2 (74.5, 56.3) | R48.1 (82.9, 51.8), R47.2 (79.9, 59.4) |  |
| [x] | B5.48 | TB10_OUT | TB10.2 (81.2, 66.0) | Q5.1 (74.5, 53.8), D3.2 (85.9, 59.4) |  |

<!-- END interconnect_spare_out -->

### Free pins on J12
![Interconnect, J12, first half](../images/bare_board/interconnect_j12_a.png)

<!-- BEGIN interconnect_j12_a -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B5.49 | J12_P0_7 | J12.8 (78.1, 23.6) | R49.1 (20.2, 6.3) |  |
| [x] | B5.50 | P0_7 | U4.18 (36.5, 3.7) | R49.2 (20.2, 13.9), R50.1 (23.1, 6.3) |  |
| [x] | B5.51 | J12_P1_0 | J12.11 (78.1, 26.1) | R51.1 (26.0, 6.3) |  |
| [x] | B5.52 | P1_0 | U4.7 (41.6, 16.4) | R52.1 (28.9, 6.3), R51.2 (26.0, 13.9) |  |
| [x] | B5.53 | J12_P1_3 | J12.14 (78.1, 28.7) | R53.1 (31.8, 6.3) |  |
| [x] | B5.54 | P1_3 | U4.10 (49.2, 16.4) | R54.1 (34.7, 6.3), R53.2 (31.8, 13.9) |  |
| [x] | B5.55 | J12_P1_4 | J12.17 (78.1, 31.2) | R55.1 (37.6, 6.3) |  |
| [x] | B5.56 | P1_4 | U4.19 (34.0, 3.7) | R55.2 (37.6, 13.9), R56.1 (40.5, 6.3) |  |

<!-- END interconnect_j12_a -->

![Interconnect, J12, second half](../images/bare_board/interconnect_j12_b.png)

<!-- BEGIN interconnect_j12_b -->

| ☐ | Step | Net | Hold one probe on | Touch with the other one (farthest first) | Ω |
|---|---|---|---|---|---|
| [x] | B5.57 | J12_P1_5 | J12.20 (78.1, 33.8) | R57.1 (43.4, 6.3) |  |
| [x] | B5.58 | P1_5 | U4.20 (31.4, 3.7) | R57.2 (43.4, 13.9), R58.1 (46.3, 6.3) |  |
| [x] | B5.59 | J12_P1_6 | J12.23 (78.1, 36.3) | R59.1 (49.2, 6.3) |  |
| [x] | B5.60 | P1_6 | U4.21 (28.9, 3.7) | R60.1 (52.1, 6.3), R59.2 (49.2, 13.9) |  |
| [x] | B5.61 | J12_P1_7 | J12.26 (78.1, 38.8) | R61.1 (55.0, 6.3) |  |
| [x] | B5.62 | P1_7 | U4.22 (26.3, 3.7) | R62.1 (57.9, 6.3), R61.2 (55.0, 13.9) |  |

<!-- END interconnect_j12_b -->

**GATE B4 / B5:** every line beeps. One dead line on a net you will use: take another board.

---

## Stage B6: isolation

Mode **Ω, highest range**. *Expected: **OL** everywhere.* You can use BEEP to go faster on the long lists: it finds a real bridge, but not a leak of a few kΩ.

### Each net against the supplies
The GND copper surrounds every pad and every track on both faces: a short to GND is the most likely fault. Keep one probe on the rail, and pass the other one over the pads listed, one per net. For +5V and 3V3P, only the nets that pass within 0.5 mm of the rail are listed.

**Carrier**

<!-- BEGIN carrier_sweep -->

| ☐ | Step | Keep one probe on | Pass the other one over | Value |
|---|---|---|---|---|
| [x] | B6.1 | TP3 (25.0, 58.0) = GND | **U1:** 1–11, 15–23; **J4:** 6–8, 10, 12, 15, 16, 18, 20; **J1:** 4–6; **J3:** 1, 2; **J2:** 3, 8 (36 nets) |  |
| [x] | B6.2 | TP1 (25.0, 50.0) = +5V | **J4:** 6, 10, 14, 18, 20; **U1:** 6, 8, 9, 16; **J1:** 5, 6 (11 nets) |  |
| [x] | B6.3 | TP2 (25.0, 54.0) = 3V3P | **U1:** 3, 11, 17, 18; **J4:** 10, 20; J3.1, J1.4 (8 nets) |  |

<!-- END carrier_sweep -->

**Interconnect**

<!-- BEGIN interconnect_sweep -->

| ☐ | Step | Keep one probe on | Pass the other one over | Value |
|---|---|---|---|---|
| [x] | B6.19 | TB1.2 (9.8, 54.8) = GND | **U4:** 3–22; **J12:** 2, 5, 8, 11, 14, 17, 20, 23, 26; **J5:** 6–8, 15, 16, 18, 20; **U5:** 6–10; **Q5:** 1, 2; **Q4:** 1, 2; TB8.1, TB7.1, TB6.1, TB5.1, TB4.2, TB3.2, TB2.2, J6.2, J15.2, J14.2, J13.2, J11.3 (57 nets) |  |
| [x] | B6.20 | TB1.1 (9.8, 52.2) = +5V | **U4:** 4–11, 15, 16; **J5:** 16, 20; TB9.2, TB4.2, TB3.2, TB2.2, J14.2, J13.2, J12.5 (19 nets) |  |
| [x] | B6.21 | J9.1 (11.9, 39.1) = 3V3P | **U4:** 3, 4, 7, 10, 12, 13, 15–17, 19–22; **J12:** 5, 8, 11, 14, 23, 26; **J5:** 6, 8, 16, 20; TB6.1, TB2.2, J15.2, J11.3 (27 nets) |  |

<!-- END interconnect_sweep -->

### Nets side by side over a long way
Tracks less than 0.5 mm apart over at least 5 mm. The smallest gap ordered is 0.30 mm on the carrier, 0.25 mm on the interconnect.

**Carrier**

<!-- BEGIN carrier_close -->

| ☐ | Step | Nets | Probes | Gap | Side by side over | Value |
|---|---|---|---|---|---|---|
| [x] | B6.4 | ECHO_IO / SCL_IO | U1.2 (6.8, 33.8) – U1.18 (13.1, 33.8) | 0.30 mm | 25 mm |  |
| [x] | B6.5 | MAX_CS / SDA_IO | U1.15 (5.5, 33.8) – U1.17 (10.6, 33.8) | 0.30 mm | 20 mm |  |
| [x] | B6.6 | SCK / SDA_IO | J2.4 (44.0, 42.0) – R15.2 (47.8, 50.3) | 0.30 mm | 17 mm |  |
| [x] | B6.7 | ECHO_IO / FOUT_IO | U1.2 (6.8, 33.8) – U1.16 (8.1, 33.8) | 0.30 mm | 16 mm |  |
| [x] | B6.8 | MISO / SCK | J2.5 (41.4, 42.0) – J2.4 (44.0, 42.0) | 0.30 mm | 13 mm |  |
| [x] | B6.9 | INT / RES | U1.3 (9.3, 33.8) – J1.4 (15.0, 45.5) | 0.35 mm | 12 mm |  |
| [x] | B6.10 | MAX_CS / RES_IO | U1.15 (5.5, 33.8) – U1.7 (19.5, 33.8) | 0.30 mm | 11 mm |  |
| [x] | B6.11 | SCK / SCK_LCD | R17.2 (25.4, 22.6) – J1.6 (12.5, 45.5) | 0.35 mm | 9 mm |  |
| [x] | B6.12 | BOIL_IO / MOSI | U1.9 (16.9, 16.0) – U1.21 (18.2, 16.0) | 0.30 mm | 8 mm |  |
| [x] | B6.13 | ECHO / VALV | J4.16 (35.3, 4.2) – J4.8 (25.2, 4.2) | 0.30 mm | 7 mm |  |
| [x] | B6.14 | INT / PUMP | J4.14 (32.8, 4.2) – J4.6 (22.7, 4.2) | 0.31 mm | 6 mm |  |
| [x] | B6.15 | MAX_CS / TRIG_IO | U1.15 (5.5, 33.8) – U1.1 (4.2, 33.8) | 0.34 mm | 6 mm |  |
| [x] | B6.16 | RES / SCK_LCD | J1.4 (15.0, 45.5) – J1.6 (12.5, 45.5) | 0.31 mm | 6 mm |  |
| [x] | B6.17 | INT / SCL_IO | U1.3 (9.3, 33.8) – U1.18 (13.1, 33.8) | 0.31 mm | 5 mm |  |
| [x] | B6.18 | ECHO / TRIG | J4.16 (35.3, 4.2) – J4.15 (35.3, 6.8) | 0.30 mm | 5 mm |  |

<!-- END carrier_close -->

**Interconnect**

<!-- BEGIN interconnect_close -->

| ☐ | Step | Nets | Probes | Gap | Side by side over | Value |
|---|---|---|---|---|---|---|
| [x] | B6.22 | J12_P0_7 / J12_P1_0 | J12.8 (78.1, 23.6) – J12.11 (78.1, 26.1) | 0.25 mm | 41 mm |  |
| [x] | B6.23 | J12_P1_5 / P0_3 | J12.20 (78.1, 33.8) – R26.1 (89.2, 21.5) | 0.25 mm | 30 mm |  |
| [x] | B6.24 | J12_P1_4 / J12_P1_5 | J12.17 (78.1, 31.2) – J12.20 (78.1, 33.8) | 0.25 mm | 28 mm |  |
| [x] | B6.25 | SDA / VALV | J5.10 (14.3, 18.3) – J5.8 (14.3, 15.8) | 0.25 mm | 28 mm |  |
| [x] | B6.26 | SCL / SDA | U4.3 (31.4, 16.4) – U4.4 (34.0, 16.4) | 0.25 mm | 27 mm |  |
| [x] | B6.27 | PUMP / SCL | R22.1 (53.4, 32.2) – J10.2 (52.4, 25.0) | 0.25 mm | 22 mm |  |
| [x] | B6.28 | J12_P1_0 / P1_6 | J12.11 (78.1, 26.1) – R59.2 (49.2, 13.9) | 0.28 mm | 20 mm |  |
| [x] | B6.29 | BOIL / VALV | J5.7 (11.7, 15.8) – J5.8 (14.3, 15.8) | 0.25 mm | 18 mm |  |
| [x] | B6.30 | ECHO / TRIG | J5.16 (14.3, 26.0) – J5.15 (11.7, 26.0) | 0.25 mm | 16 mm |  |
| [x] | B6.31 | J12_P1_6 / J12_P1_7 | J12.23 (78.1, 36.3) – J12.26 (78.1, 38.8) | 0.25 mm | 14 mm |  |
| [x] | B6.32 | P0_5 / P1_0 | U4.16 (41.6, 3.7) – U4.7 (41.6, 16.4) | 0.25 mm | 13 mm |  |
| [x] | B6.33 | J12_P1_6 / P0_3 | J12.23 (78.1, 36.3) – R26.1 (89.2, 21.5) | 0.25 mm | 12 mm |  |
| [x] | B6.34 | P0_4 / P1_0 | U4.15 (44.1, 3.7) – U4.7 (41.6, 16.4) | 0.28 mm | 12 mm |  |
| [x] | B6.35 | P0_2 / P0_6 | U4.13 (49.2, 3.7) – U4.17 (39.0, 3.7) | 0.29 mm | 11 mm |  |
| [x] | B6.36 | PUMP / VALV | J5.6 (14.3, 13.2) – J5.8 (14.3, 15.8) | 0.25 mm | 11 mm |  |
| [x] | B6.37 | A3_IN / P0_4 | J12.2 (78.1, 18.5) – U4.15 (44.1, 3.7) | 0.25 mm | 9 mm |  |
| [x] | B6.38 | J12_P1_3 / P0_5 | J12.14 (78.1, 28.7) – U4.16 (41.6, 3.7) | 0.44 mm | 8 mm |  |
| [x] | B6.39 | ECHO_S / TRIG | J11.3 (66.6, 25.0) – J11.2 (64.0, 25.0) | 0.25 mm | 8 mm |  |
| [x] | B6.40 | J12_P1_0 / J12_P1_7 | J12.11 (78.1, 26.1) – J12.26 (78.1, 38.8) | 0.25 mm | 8 mm |  |
| [x] | B6.41 | A2_IN / P1_2 | J12.5 (78.1, 21.1) – R47.1 (79.9, 51.8) | 0.25 mm | 8 mm |  |
| [x] | B6.42 | P0_6 / P1_2 | U4.17 (39.0, 3.7) – U4.9 (46.7, 16.4) | 0.25 mm | 8 mm |  |
| [x] | B6.43 | J12_P1_3 / P1_2 | J12.14 (78.1, 28.7) – R47.1 (79.9, 51.8) | 0.28 mm | 7 mm |  |
| [x] | B6.44 | P1_2 / SCL | U4.9 (46.7, 16.4) – J10.2 (52.4, 25.0) | 0.25 mm | 7 mm |  |
| [x] | B6.45 | A2_IN / ECHO_S | J12.5 (78.1, 21.1) – J11.3 (66.6, 25.0) | 0.25 mm | 6 mm |  |
| [x] | B6.46 | FOUT / SCL | J5.20 (14.3, 31.0) – J5.12 (14.3, 20.9) | 0.27 mm | 6 mm |  |
| [x] | B6.47 | BOIL_SSR / P1_1 | TB3.2 (60.8, 46.0) – R45.1 (62.9, 51.8) | 0.46 mm | 6 mm |  |
| [x] | B6.48 | A0 / A3 | U5.7 (36.2, 36.0) – U5.10 (43.8, 36.0) | 0.27 mm | 6 mm |  |
| [x] | B6.49 | A3 / SCL | R67.1 (22.9, 22.0) – J5.12 (14.3, 20.9) | 0.26 mm | 6 mm |  |
| [x] | B6.50 | P1_5 / P1_6 | U4.20 (31.4, 3.7) – U4.21 (28.9, 3.7) | 0.26 mm | 5 mm |  |

<!-- END interconnect_close -->

### Neighbouring pads
The pads of U1 are the tightest of the two boards. Pairs already tested against a supply are left out.

<!-- BEGIN fine_pitch -->

| ☐ | Step | Board | Pads | One probe on each of two neighbours | Gap | Value |
|---|---|---|---|---|---|---|
| [x] | B6.51 | carrier | U1, back edge, from the left | 14 – 13 – 12 – 11 – 23 – 10 – 22 – 9 – 21 – 8 | 0.47 mm |  |
| [x] | B6.52 | carrier | U1, front edge, from the left | 1 – 15 – 2 – 16 – 3 – 17 – 4 – 18 – 5 – 19 – 6 – 20 – 7 | 0.47 mm |  |
| [x] | B6.53 | carrier | J4 | 6–8, 7–8, 8–10, 10–12, 12–14, 14–16, 15–16, 16–18, 18–20 | 0.84 mm |  |
| [x] | B6.54 | interconnect | J5 | 6–8, 7–8, 8–10, 10–12, 12–14, 14–16, 15–16, 16–18, 18–20 | 0.84 mm |  |
| [x] | B6.55 | interconnect | U4 | 3–4, 4–5, 5–6, 6–7, 7–8, 8–9, 9–10, 10–11, 12–13, 13–14, 14–15, 15–16, 16–17, 17–18, 18–19, 19–20, 20–21, 21–22 | 0.84 mm |  |
| [x] | B6.56 | interconnect | U5 | 3–4, 6–7, 7–8, 8–9, 9–10 | 0.84 mm |  |

<!-- END fine_pitch -->

**GATE B6:** OL everywhere.

---

## Stage B7: the two boards together

The ribbon cannot be joined to bare boards: it needs the box headers J4 and J5. What can be checked now is that both ends agree. The script has compared the 20 nets of J4 and J5 in the design files: they are the same, pin by pin.

- [ ] **B7.1** Carrier J4, printed names: the lower line is the odd pins 1 to 19, the upper line the even pins 2 to 20, from left to right. They match the table.
- [ ] **B7.2** Interconnect J5, printed names: one line per pair, odd pin at the left, even pin at the right, 1 / 2 at the top. They match the table.
- [ ] **B7.3** Pin 1 is the square pad on both boards: J4.1 at (17.6, 6.8), J5.1 at (11.7, 8.2). The printed notch is on the side of the odd row on both: towards the front on J4, towards the left on J5.
- [ ] **B7.4** The ribbon, if you have it: 20 wires, 19 pitches = ______ mm. *Expected 24.1 mm (pitch 1.27).* Do not crimp it yet.

The table is also for later, with the ribbon plugged in: each line then beeps from the carrier point to the interconnect point (test_plan.md, 2.13 and 4.1).

<!-- BEGIN ribbon -->

| Pin | Net on both boards | Next point on the carrier | Next point on the interconnect |
|---|---|---|---|
| 1 | +5V | TP1 (25.0, 50.0) | TB1.1 (9.8, 52.2) |
| 2 | +5V | TP1 (25.0, 50.0) | TB1.1 (9.8, 52.2) |
| 3 | +5V | TP1 (25.0, 50.0) | TB1.1 (9.8, 52.2) |
| 4 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 5 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 6 | PUMP | R1.1 (31.6, 15.0) | Q1.2 (49.0, 36.0) |
| 7 | BOIL | R2.1 (34.7, 15.0) | Q2.2 (58.0, 36.0) |
| 8 | VALV | R3.1 (37.8, 15.0) | Q3.2 (67.0, 36.0) |
| 9 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 10 | SDA | R20.1 (40.9, 15.0) | J9.3 (11.9, 44.2) |
| 11 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 12 | SCL | R21.1 (44.0, 15.0) | J9.4 (11.9, 46.7) |
| 13 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 14 | INT | U1.3 (9.3, 33.8) | U4.5 (36.5, 16.4) |
| 15 | TRIG | R13.1 (48.9, 26.2) | J11.2 (64.0, 25.0) |
| 16 | ECHO | R14.1 (52.2, 26.2) | R63.2 (60.0, 20.2) |
| 17 | 3V3P | TP2 (25.0, 54.0) | J9.1 (11.9, 39.1) |
| 18 | FIN | R7.1 (32.4, 26.2) | J7.2 (29.0, 46.0) |
| 19 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 20 | FOUT | R10.1 (42.3, 26.2) | J8.2 (40.3, 46.0) |

<!-- END ribbon -->

---

## Stage B8: result and what comes next

- [ ] **B8.1** Carrier kept: no. ______. All the gates passed: ______. Spare: no. ______.
- [ ] **B8.2** Interconnect kept: no. ______. All the gates passed: ______. Spare: no. ______.
- [ ] **B8.3** On each spare board, at least B1.4, stage B3 and the GND line of B6 (B6.1 or B6.19). Do it with paper: this page keeps one set of values. "Export results" saves it before "Clear all".
- [ ] **B8.4** Boards back in a closed bag, dry, away from fingers, until the components arrive.

**Before the first soldering:** electronics solder and a non-corrosive flux are in none of the orders. The soldering grease that was ordered is corrosive (H314): never on these boards.

**If a line fails**
1. Clean the two pads with isopropyl alcohol, check the leads, measure again.
2. Test **the same line on a second board**. Fails there too: probably a design or manufacturing file error, it concerns all five boards. **Solder nothing**, note the step and the net. Passes there: a fault of that one board, take another one.
3. Photograph both faces around the pads of the line, and note the step, the net and the value. PCBWay needs this for a complaint, and the board must not have been soldered.

**What a multimeter cannot see:** a track almost cut that still conducts, a gap thinner than ordered that still isolates, a weak hole wall that breaks with the heat of the iron, and a fault that only shows under current. The boards have two layers, so the eye completes the multimeter: look along the track when a value is doubtful.

**What waits for the components**

| Not testable on bare boards | Where |
|---|---|
| Values and direction of the parts, order of the transistor legs, ribbon crimping | [test_plan.md](test_plan.md), stage 2 |
| Dividers, pull-ups, JP1, transistor stages, 3.3 V regulator | stage 3 |
| Supply through the ribbon, the 23 pads of the XIAO, the modules | stage 4 |
| I2C, inputs, outputs, sensors, display | stage 5 |
| Anything with 230 V | stage 6 |

**Resume test_plan.md at its stage 0, then stage 2.** Of its stage 1, only two steps are left: 1.3 for the modules you did not have, and 1.21 with the box headers in hand. R9 is soldered as 1 kΩ and R64 is not fitted: that plan says so at the right moment, and it changes nothing here. R4 and R8 exist on the carrier (encoder and flow In); the optional backlight stage that once had these names is not on the board.

---

## Appendix (optional): the expander alone, on a breadboard

Worth doing now only if you want to know early whether the expander works, for example to return it in time. Otherwise the test page does it at stage 5 of test_plan.md. It needs the XIAO, a USB cable and a breadboard.

The board test program does not suit this: it uses GPIO 40 and 41, which are half-holes that a breadboard cannot take. `test_expander/` is a small separate program that uses D4 (SDA) and D5 (SCL).

- [ ] **B9.1** Expander: solder the two header strips of 11 pins in the two **outer** rows. This is the final soldering, the same as step 2.9 of test_plan.md. Before power: VIN – GND = ______ Ω, *not a short*.
- [ ] **B9.2** XIAO: **no soldered header.** Hook test clips, or rest a header strip in the breadboard at a slight angle in its round holes, for 3V3, GND, D4 and D5 only. The contact is poor: do not move anything during the test.
- [ ] **B9.3** Four wires, USB unplugged: 3V3 – VIN, GND – GND, D4 – SDA, D5 – SCL. **Never the 5V pin.** The pull-ups are on the module.
- [ ] **B9.4** Flash `test_expander/` (`pio run -t upload` from that folder) and open the serial monitor at 115200. It writes the I2C addresses found. *Expected: 0x58, chip ID 0x23.*
- [ ] **B9.5** Outputs: type `o`. Each pin goes high in turn for 2 s, its name is written. V DC between the pin and GND: *about 3.3 V on that pin, 0 V on the others*. Pins that fail: ______.
- [ ] **B9.6** Inputs: type `i`. Nothing is connected to the pins, so they read anything. Join one pin to GND with a wire, then to 3V3: the program writes 0, then 1, for that pin. Do it for the 16 pins. **Remove the wire before typing `o` again:** an output joined to GND is a short circuit. Pins that fail: ______.

This program was compiled, not tried on hardware.
