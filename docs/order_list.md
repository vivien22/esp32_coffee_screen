# What to order (2026-12-16): everything from Reichelt

Rule (Vivien, 2026-12-16): order everything from Reichelt, Funduino only for what Reichelt does not have. Funduino: only the water level sensor HC-SR04P, its two mounts and the crimp terminal set (not checked again on 2026-12-16: the Funduino pages answered 429 earlier). The Reichelt HC-SR04 is dropped (Vivien, 2026-12-16).

**Check of 2026-12-16 (order task, step 1).** Article numbers, prices and availability were read on the French shop of reichelt.com (page text, prices incl. 20 % VAT, shipping extra). Datasheets were read only where stated. Status: **OK** = in stock, matches the spec as far as read; **ALT** = a replacement is proposed, not yet chosen; **BLOCKED** = not orderable now. Dates on Reichelt are US-style (12/19/2026 = 19 December 2026). Nothing is in the cart: no order placed, no payment.

| Reichelt article | Checked data | Qty | Unit price | Status and note |
|---|---|---|---|---|
| PN 2222A CD (CDIL, TO-92) | Product page: TO-92, 40 V, 0.6 A. Datasheet title says "CBE", pin list 1 Collector, 2 Base, 3 Emitter, but its package drawing labels read E B C | 6 | 0.07 | OK (decided 2026-12-16): keep it, the schematic pinout changes to C-B-E (step 2). The datasheet contradicts itself: measure one part before soldering (the two orders differ by a half turn of the part) |
| 1N 4148 (DO-35, FREI) | Datasheet (Olitech): DO-35, body about 4.5 x 2.0 mm, lead 0.5 mm | 2 | 0.02 | OK |
| 1N 5819 (DO-41, LUNSURE) | Datasheet (LSCE): 40 V, 1 A Schottky; drawing body 5.2 x 2.7 mm, lead 0.5 to 0.75 mm | 1 | 0.05 | OK. Footprint: DO-41, pitch 7.62 mm |
| METALL 33,0 (MF0207FTE52-33R) | 0207, 1 %, 0.6 W | 5 | 0.07 | OK: 2 + 3 spares |
| METALL 100 (MF0207FTE52-100R) | 0207, 1 %, 0.6 W, in stock 1 to 2 days | 5 | 0.09 | OK: 2 + 3 spares |
| METALL 470 (YAGEO MF0207FTE52-470R) | Checked 2026-12-17 on reichelt.de (the search of the French shop found nothing): "Widerstand, Metallschicht, 470 Ohm, 0207, 0,6 W, 1%", 0207, 1 %, 0.6 W, taped, in stock (1 to 2 working days). 0.07 EUR on the German shop (19 % VAT); French price not read | 5 | 0.07 | OK: R45, R47 (470 Ω instead of 1 kΩ, Vivien 2026-12-17) + 3 spares. Search "METALL 470" in the cart of the French shop |
| METALL 1,00K (MF0207FTE52-1K) | 0207, 1 %, 0.6 W | 24 | 0.08 | OK (21 on the boards + 3 spares; R45 / R47 became 470 Ω on 2026-12-17) |
| METALL 4,70K (MF0207FTE52-4K7) | 0207, 1 %, 0.6 W | 9 | 0.10 | OK (6 + 3 spares) |
| METALL 10,0K (MF0207FTE52-10K) | 0207, 1 %, 0.6 W | 29 | 0.07 | OK (26 + 3 spares) |
| METALL 12,0K (MF0207FTE52-12K) | 0207, 1 %, 0.6 W | 6 | 0.07 | OK (3 + 3 spares) |
| METALL 18,0K (MF0207FTE52-18K) | 0207, 1 %, 0.6 W | 7 | 0.10 | OK (R8, R11, R39, R42 + 3 spares, one of which is R64 for a later 5 V level sensor) |
| Z5U-2,5 100N (article 22977, KERKO) | 100 nF, 50 to 100 V, pitch 2.5 mm (text also says 2.54) | 11 | 0.05 | OK (C2, C8, C9 to C12, C14 to C16, C18; C18 added 2026-12-16, 5 V input filter; + 1 spare, 2026-12-17) |
| KERKO 1,0N (article 9257) | 1 nF, pitch 2.5 mm, voltage 50 V in the specs, 63 V in the text | 2 | 0.06 | OK (both voltages suit). Datasheet not read |
| TANTAL 10/16 (FREI, drip) | 10 µF, 16 V, pitch 2.5 mm. Diameter, height and polarity not stated on the page | 4 | 0.23 | OK for the pitch (C6, C7, C13 + 1 spare, 2026-12-17). **Polarity and body size unverified**: check on arrival, + on the supply side |
| Z5U-5 1,0µ (article 22985) | 1 µF, 50 V, pitch 5 mm | 1 | 0.25 | OK. C5 gets a 5.08 mm footprint (Vivien, 2026-12-17): legs straight. The Reichelt name is "Z5U-5 1,0µ", not "22985" |
| RAD FC 220/10 (Panasonic FC, ID 84634) | 220 µF, 10 V, 105 °C, pitch 2.5 mm, diameter 6.0 mm, height 11.0 mm | 2 | 0.30 | OK: **C1** (chosen by Vivien on 2026-12-17 instead of the FR-A 220U 10) and **C17** (5 V input filter of the interconnect board, 2026-12-16). Diameter 6.0 mm on the 6.3 mm footprint, verified on the page |
| LD1117V33 (ST, TO-220) | 3.3 V, 800 mA; pin order GND, VOUT, VIN, tab = VOUT (ST datasheet read) | 1 | 0.34 | OK, in stock. Replaces the MCP1702-3302 (sold out; decided 2026-12-16) |
| WSL 20G (ID 22825) | 2 x 10 box header, straight, pitch 2.54, 33.02 x 8.85 x 8.83 mm. Datasheet BH1S-XX-L read | 2 | 0.17 | OK |
| PFL 20 (ID 14574) | 2 x 10 IDC socket, 1.27 mm ribbon, 29.96 x 7.00 x 15.5 mm, strain relief | 5 | 0.18 | OK |
| BKL 10120183 (ID 235641) | 1 x 40 straight male header, 2.54, square pin 0.64, mating 5.8 / plastic 2.5 / solder 2.5 mm, 10.8 mm in all, gold (BKL datasheet read), board hole 1.02 | 2 | 0.85 | OK in stock. Replaces SL 1X40G (restock 2 August 2027) and ECON SL40G1E (13.8 mm, pin lengths not stated); decided 2026-12-16 |
| MPE 094-2-008 (Garry 094, ID 119928) | Female 2 x 4, 2.54, height 8.50 mm, 0.64 mm square mating pin. Datasheet read | 1 | 0.34 | OK |
| FIS BL1 20 Z (ID 283794) | Female 1 x 20, separable, for 0.635 mm square pins, height 11.3 mm on the page (datasheet drawing shows an 8 mm body, read roughly). Quantity limited | 3 | 1.56 | OK. Check the total height of the MAX31865 stack |
| JST XH2P ST (B2B-XH-A, ID 185073) | 2-pin straight header, pitch 2.5, body 7.4 x 7.0 x 5.75 mm | 7 | 0.17 | OK |
| JST XH2P ST90 (S2B-XH-A, ID 185079) | 2-pin right angle, body 7.4 x 6.1 x 7.0 mm | 10 | 0.23 | OK (6 + 4 spares) |
| JST XH2P BU (XHP-2, ID 185085) | 2-pin crimp housing | 17 | 0.05 | OK: 12 + 5 spares |
| JST XH3P ST (B3B-XH-A, ID 185074) | 3-pin straight header, body 9.9 x 7.0 x 5.75 mm | 6 | 0.21 | OK |
| JST XH3P BU (XHP-3, ID 185086) | 3-pin crimp housing | 8 | 0.09 | OK: J13 to J15 + 5 spares. The pressure sensor and the Digmesa: Vivien has pre-crimped JST XH 3-pin leads, male and female (2026-12-17) |
| PSS 254/4W (right angle) | J3, J9 | 2 | 0.20 | OK in stock (decided 2026-12-16, replaces JST XH4P ST90) |
| PSS 254/4G (straight) | J10, J11 | 2 | 0.15 | OK in stock |
| PSK-KONTAKTE (crimp contacts, 20 pcs) | AWG30 to AWG22 on the page, AWG30 to AWG24 on the drawing: **use 0.25 mm² (AWG24) wire** | 2 | 0.35 | 2 packs = 40 contacts (30 wanted, 16 needed). OK in stock |
| PSK 254/4W (4-pin crimp housing) | plugs of J3, J9, J10, J11 + 1 spare (2026-12-17) | 10 | 0.03 | plugs of J3, J9, J10, J11 + 6 spares. OK in stock (price very low: check in the cart) |
| JST XH1 CKS (SXH-001T-P0.6, ID 405981) | Crimp contact, female, tin, 0.08 to 0.34 mm² (28 to 22 AWG) | 50 | 0.04 | OK (33 needed: 2- and 3-pin XH plugs; the 4-pin links are PSS 254) |
| AHS 4,8 (FREI, ID 53729) | Self-adhesive spacer, height 4.8 mm, base Ø 7.1 mm, hole Ø 4.0 mm | 4 | 0.35 | OK |
| RPI ADC (Joy-it COM-KY053ADC, EAN 4250236815985, ID 226847) | 18 x 28 mm, 2.0 to 5.5 V, I2C, 16 bit, 4 inputs, pin header; pin order VDD, GND, SCL, SDA, ADDR, ALRT, A0 to A3 (as in the script) | 1 | 9.07 (incl. 0.10 WEEE) | OK. The drawing gives 26.2 x 13.5 mm and hole positions were not read: measure the module |
| Fixation de câble autoadhésive réglable, Ø 12,6 - 15 (article 114109, [link](https://www.reichelt.com/de/fr/shop/produit/fixation_de_cable_autoadhesive_reglable_diametre_de_12_6_-_15-114109)) | Added 2026-12-17 from the link only: product page not read | 2 | not read | To check: price, stock and use (cable clip). Not in the total below |
| Fixation de câble autoadhésive réglable, Ø 16,5 - 20 (article 114110, [link](https://www.reichelt.com/de/fr/shop/produit/fixation_de_cable_autoadhesive_reglable_diametre_de_16_5_-_20-114110)) | Added 2026-12-17 from the link only: product page not read | 1 | not read | To check: price, stock and use (cable clip). Not in the total below |
| Toron de cuivre isolé, 10 m, 1 x 0,14 mm, noir (article 10298, [link](https://www.reichelt.com/de/fr/shop/produit/toron_en_cuivre_isole_10_m_1_x_0_14_mm_noir-10298)) | Added 2026-12-17 from the link only: product page not read | 1 | not read | Quantity 1 reel assumed (not given). To check: price, stock. Not in the total below. Note: 0,14 mm is thinner than the AWG 22 chosen for the SSR and switch wiring; check it suits the XH contacts. The 10 m wire was dropped on 2026-12-16 as too expensive: confirm it is wanted |
| Toron de cuivre isolé, 10 m, 1 x 0,14 mm, rouge (article 10297, [link](https://www.reichelt.com/de/fr/shop/produit/toron_en_cuivre_isole_10_m_1_x_0_14_mm_rouge-10297)) | Added 2026-12-17 from the link only: product page not read | 1 | not read | Quantity 1 reel assumed (not given). To check: price, stock. Not in the total below. Same remark as the black one |
| Prise de graisse à souder, 50 g (article 335219, [link](https://www.reichelt.com/de/fr/shop/produit/prise_de_graisse_a_souder_50_g-335219)) | Added 2026-12-17 from the link only: product page not read | 1 | not read | Quantity 1 pot assumed (not given). To check: price, stock. Not in the total below |

**Total, Reichelt, at the unit prices above (no bulk tier), before delivery: about 38.86 EUR** (with C17 / C18 and the spares of 2026-12-17, the last ones adding 3.35 EUR: resistors 3 spares per value, XH 2- and 3-pin housings 5 spares, 10 PSK 4-pin housings, 10 XH 2-pin right angle headers, 2 packs of PSK contacts; the 470 Ω price is the German shop's) (the ADS1115 module and the FIS sockets make most of it; the 10 m wire for the 5 V, SSR and switch wiring was dropped on 2026-12-16, too expensive), plus 7.90 EUR delivery. The earlier "about 30 EUR" estimate was too low. Funduino, not checked again: about 12.60 EUR plus 7.90 delivery.

**Funduino** (not checked again on 2026-12-16)

| Item | Ref. | Qty | Use |
|---|---|---|---|
| HC-SR04P ultrasonic sensor, 3.3 to 5 V (RCWL-9610A) | F25111295 | 1 | water level, on 3.3 V: JP1 pads 2-3, R63 10 kΩ fitted, R64 left out. Trig / Echo on GPIO 1 / 2 |
| Mount for HC-SR04, plastic, swivel | | 1 | level sensor holder |
| Mount for HC-SR04, plastic, swivel (other model) | | 1 | level sensor holder |
| [Crimp terminal set 2.8 / 4.8 / 6.3 mm, 180 pieces](https://funduino.com/fr/products/jeu-de-cosses-de-cables-a-sertir-fiche-prise-manchon-2-8-4-8-6-3-mm-180-pieces) | | 1 | 6.35 mm terminals (chosen by Vivien, 2026-12-16, instead of the Reichelt ones). 4.54 EUR (given by Vivien). Contents and wire range **not read** (the page answered 429) |

**Hardware store (not found at Reichelt nor Funduino):** self-tapping M2.5 screws 16 / 18 mm and 6 to 8 mm, plain M2.5 spacer 10 / 11 mm, one M2.5 hex spacer for the ADS1115, 10 mm (socket 8 + plastic of the module's male header 2.5, less the 0.5 washer: check on the assembled stack) with 2 screws and 2 M2.5 washers of 6 mm (the board hole is 5.2 mm), M2.5 nylon standoff of about 11 mm with 2 screws (MAX31865, measure on the assembled stack).

---

# Older lists (HISTORY: do not order from these; the list in force is the one at the top)



---

# HISTORY - Branch xiao: what to order (2026-12-10, updated 2026-12-16), superseded by the list at the top

**Update of 2026-12-16:** quantities checked against the two KiCad schematics, plus the decisions of that day (dimmer on a JST XH 4-pin, two generic I2C ports, J13 3 x 8). **Estimate, prices not verified in a cart:** Reichelt about 20 EUR + 7.90 delivery, Funduino about 4 EUR + 7.90 delivery, **about 40 EUR for both**. Not included: screws and spacer (hardware store, about 3 to 5 EUR), XIAO + AW9523 (about 16 EUR before delivery), bare boards at PCBWay (about 15 to 30 EUR; do not order them yet, see `decisions.md`), the I2C water level sensor (not chosen).

Same split as below (Reichelt + Funduino), redone for the XIAO board, and for the **interconnect board** (option B, 2026-12-10: box headers, IDC sockets, JST XH 2-pin and 4-pin; the 3 x 40 angled header is no longer needed). **Bought elsewhere by you, not in these carts:** XIAO ESP32-S3 Plus and Adafruit AW9523. **Owned:** MAX31865 module, FPC adapter, sensor cables with their JST XH plugs, Dupont housings and contacts. Article names and prices are those of the `main` list where the part is the same; the new parts are **not checked on the sites yet**: search them at order time.

**Reichelt**
| Article | Qty | Use |
|---|---|---|
| PN 2222A CD | **6** | Q1 to Q3, Q6 / Q7 (spare outputs, interconnect board), 1 spare (Q4 is not on the board) |
| **1N 4148** | **2** | D3, D4, across the spare outputs (interconnect board) |
| **1N 5819** (Schottky, DO-41) | 1 | D2, +5 V rail to the XIAO 5V pin (new) |
| METALL 33,0 / **100** / 1,00K / 4,70K / 10,0K / 12,0K / 18,0K | 2 / **2** / **14** / **6** / **18** / 2 / **4** | all resistors (R1 to R50 without R29 / R30; the boards take 13 x 1 kΩ and 17 x 10 kΩ, one of each is spare since R4 / R8 are not fitted). Against `main`: + 2 x 100 Ω (R34, R35), + 3 x 1 kΩ (R36 to R38), − 1 x 4.7 kΩ (R29 gone), + R39 to R50 (spare inputs and outputs: 3 x 1 kΩ, 2 x 4.7 kΩ, 5 x 10 kΩ, 2 x 18 kΩ) |
| Z5U-2,5 100N (2.5 mm pitch) | **6** | C2, C5, C6, C9, C11, C12 (C11, C12 new; C9 and C12 on the interconnect board) |
| ceramic **10 µF**, 10 V or more, 2.54 mm pitch | **3** | C8, C10, C13 (C10, C13 new; C13 on the interconnect board) |
| ceramic 1 µF, 2.54 mm pitch | 1 | C7 |
| MCP1700-3302E/TO (TO-92) | 1 | U3 |
| FIS BL1 20 Z (1 x 20 female, 2.54 mm) | 2 | **AW9523 sockets: cut two 1 x 11**, now on the interconnect board (any height) |
| **2 x 10 box header, straight, 2.54 mm** (Wannenstecker 20-pol gerade, e.g. "WSL 20G": name to check) | **2** | J12 (carrier) and J20 (interconnect board), interconnect board of 2026-12-10 |
| **IDC socket 2 x 10 for 1.27 mm ribbon** (Pfostenbuchse 20-pol, e.g. "PFL 20": name to check) | **5** | the two ends of your 20-wire ribbon, and 3 spares (a first crimp may fail) |
| **JST XH 2-pin header, straight, to solder** (B2B-XH-A) | **12** | TB1 to TB10 of the interconnect board (2 spares); replaces the screw terminals (2026-12-14) |
| **JST XH 2-pin housing** (XHP-2) + crimp contacts (SXH-001T-P0.6, AWG 22 to 28) | **12 + 30** | wire side of TB1 to TB10 (contacts: 20 needed, 10 spares) |
| **wire, red and black**, AWG 22 (0.34 mm², the largest the XH contacts take) | 5 m each (length to check) | 5 V, SSRs, controls |
| **6.35 mm female spade crimp terminals**, red and black (blue if black is not in stock) | 10 + 10 | switches and buttons (2 each). Check the wire range: red is usually 0.5 to 1.5 mm² and blue 1.5 to 2.5 mm², too large for AWG 22 unless the stripped end is folded back; prefer a size that takes 0.34 mm² |
| **self-adhesive spacer AHS 4,8** (about 0.29 €) | **4** | mounting of the interconnect board (4.0 mm holes) |

**Not needed any more on this branch:** the BC 327-25 (Q5), the JST SM 2-pin pair (the supply now goes to TB1 of the interconnect board).

**Funduino**
| Item | Qty | Use |
|---|---|---|
| JST-XH 3-pin PCB header, straight (F23108046) | **6** | J9 (carrier); J3, J4 (flows) and J14 to J16 (spare inputs) on the interconnect board: the board headers (you have the sensor cables, not these) |
| JST-XH 3-pin housing + crimps (to find) | **3** | plugs for the spare inputs J14 to J16 |
| **JST-XH 4-pin PCB header, straight**, with a 4-pin housing and crimps (to find) | **2** | J11 (encoder, carrier); pump dimmer (interconnect board, 2026-12-16) |
| Male header 40 pins, breakable (F23106712) | **2** | FPC adapter 2 x 4; J8 and J10 (I2C 1 / I2C 2, 1 x 4 each, all pins kept), J13 (3 x 8 = 24 pins, three rows side by side) on the interconnect board: 40 pins in all, plus the AW9523 headers if they are not supplied |
| 2 x 5 female header (11 mm pins) | 1 | J5, cut to 2 x 4 |
| Ceramic capacitor 1 nF (F23106557) | 2 | C3, C4 |
| 220 µF 10 V radial (F23106917) | 1 | C1 (see the note on C1 below) |

**FPC adapter header and fastening (2026-12-15, after the caliper measurements and the post measurements):**
| Item | Qty | Use |
|---|---|---|
| 2 x 4 **male** header, straight (cut from the 40-pin strip, F23106712), **to solder** on the FPC adapter | 1 | the adapter has none; it plugs into J5. **Pin 1 on the right** seen on `board_placement.png` (connector towards the front): solder it so that its pin 1 is on the side of the adapter's own pin 1 mark |
| 2 x 4 **female** socket (cut from the 2 x 5 female header, 11 mm pins, F-series of Funduino) | 1 | J5 on the carrier (pin 1 square pad, front right) |
| **plain nylon spacer for M2.5**, outside diameter 6 mm at most, **10 mm and 11 mm** (and one 12 mm if the stack turns out taller) | 2 to 3 | between the carrier and the FPC adapter at the post (6.5, 59); the length equals the real height from the carrier top to the underside of the adapter: **measure on the assembled header stack, then keep the right one** |
| **self-tapping M2.5 screws, 16 mm and 18 mm** (plastic screws, pan head), 2 of each | 4 | into the plastic post (hole just under 2 mm, 3 to 3.5 mm deep, no thread): length = 1.5 + spacer + 1.6 + 2.5 to 3 mm; with an 11 mm spacer, 17 mm would be ideal, 16 mm enters only 1.9 mm and 18 mm 3.9 mm (would bottom out), so the choice depends on the measured spacer |
| M2.5 nylon standoff 3 mm + 2 screws | 1 | MAX31865, front-left hole |
| M2.5 self-tapping screws, 6 to 8 mm | 3 | carrier on the posts (6.5, 9), (51.5, 59); length: carrier 1.6 + 2.5 to 3 mm of hole; the one at (51.5, 59) goes **before** the MAX31865, head under 3 mm |

Reichelt / Funduino references for the spacers and screws are **not checked** (names to look up: "Abstandshülse M2,5", plastic screws M2.5 self-tapping).

**Found on 2026-12-15 (Reichelt web search, prices and stock not verified, to check in the cart):**
| Item | Candidate | Note |
|---|---|---|
| 1 x 8 female socket for the MAX31865 (square 0.64 mm pins) | **FIS BL1 08 Z** (Fischer, separable, 0.635 mm pin receptacle; the family of the BL1 20 Z already ordered for the AW9523) | listed as available only from 2027-01-09. Alternative: BKL 10120949 (stamped female header 1 x 8, about 0.85 EUR); FIS MK 01 8G (1.50 EUR, gold, for round 0.5 mm wires: **not** for square pins). **The spec wants a LOW socket (3 mm): the height of these sockets is not confirmed, check the data sheet; a taller one changes the module height and the standoff** |
| plain spacer for M2.5, 10 / 11 / 12 mm | **not found as such.** Reichelt has "Distanzhülsen" (category 8644: https://www.reichelt.de/Distanzhuelsen/2/index.html?ACTION=2&GROUPID=8644 ), AH 11,1 and AH2 11,1 (polyamide, 11.1 mm, 7.1 / 4.6 mm diameter, probably clip-in board spacers: bore to check), the FREI Raspberry Pi M2.5 plastic spacer kits (threaded, 6 / 8 / 10 / 12 / 15 mm) | a threaded female-female standoff of 10 or 12 mm also works as a plain spacer (the screw passes through it); 11 mm can be made with 10 mm + a 1 mm plastic washer |
| self-tapping M2.5 screws, 16 / 18 mm | **not found on Reichelt** (only M2.5 DIN 84 steel screws, e.g. SZK M2,5X20-200, pack of 200, and M3 plastic ones) | ask at a hardware store: M2.5 x 16 / 18 mm cylinder-head or pan-head screws; a standard M2.5 machine screw also cuts its own thread in a 2 mm plastic hole (a few insertions only) |

**Still to find:** the confirmed height of the MAX31865 socket (3 mm wanted).

---

# HISTORY - Cheapest option found (2026-11-28): Reichelt + Funduino, about 26 EUR delivered

Farnell (11.99 EUR excl. VAT delivery below 50 EUR) and Mouser (25 EUR delivery below 75 EUR) were compared: both lose, because delivery dominates a 15 EUR parts list. Reichelt (reichelt.com/fr, delivery 7.90 EUR by DPD, 9.95 DHL) and Funduino (7.90 EUR) are the cheapest pair. Prices include VAT.

**Added on 2026-12-01 (dimmer power switch, Q5, R29, R30):** one BC327-25, one 4.7 kΩ and one 10 kΩ, about 0.20 EUR in all. They are included in the cart below (6.08 EUR before). **If the order has already been placed, only these three parts are missing** (a 10 kΩ is spare if the optional Q4 stage is not fitted).

**Changed on 2026-12-08 (select button and water level sensor on the former spare I/O):** the transistor and the three resistors of the spare output stage are removed, R17 becomes 10 kΩ and R18 1 kΩ, and the resistors after the gap are renumbered (the former R22 to R33 are now R19 to R30). The dimmer power switch, formerly Q6, is now Q5. The cart below is updated: one PN2222A, two 4.7 kΩ and one 10 kΩ fewer (about 0.15 EUR less). **If the order has already been placed, nothing is missing** (the extra parts are spares).

**Reichelt cart: about 6.2 EUR + 7.90 EUR delivery**
| Article | Qty | Use |
|---|---|---|
| PN 2222A CD | 4 | Q1 to Q4 (Q4 optional) |
| **BC 327-25 DIO** (Diotec, 0.04 EUR; or BC 327-25, CDIL, 0.06 EUR) | 1 | Q5, PNP. **Pin order C-B-E**, unlike the PN2222A (E-B-C): check it on the part. Take the -25, not the -40. Diotec gives a gain of 160 to 400 (data sheet); the Reichelt page of the CDIL version shows 250 to 600, the range of a -40, so prefer the Diotec one (pages read on 2026-12-01) |
| METALL 33,0 / 1,00K / 4,70K / 10,0K / 12,0K / 18,0K | 2 / 8 / 5 / 13 / 2 / 2 | all resistors (R1 to R32) |
| Z5U-2,5 100N (2.5 mm pitch) | 4 | C2, C5, C6, C9 |
| FIS BL1 20 Z (1 x 20 female, 2.54 mm, tinned) | 2 | ESP32 sockets: check the height against the ESP32 board |

**Funduino cart: 3.90 EUR + 7.90 EUR delivery**: JST-XH 3-pin header x3, 40-pin male header x1, 3 x 40 angled header x1, 1 nF ceramic x2, 2 x 5 female header (11 mm pins) x1, **220 uF 10 V radial capacitor x1 (F23106917, 0.30 EUR) for C1**.

**Note on C1 (the spec and the schematic still say 330 to 470 uF, deliberately not changed):** the 330 uF 6.3 mm part was not available cheaply (Reichelt only has 8 x 11.5 mm; TME sells the Panasonic by 200 or the Rubycon by 958). The Funduino 220 uF 10 V is a stop-gap: 6.5 mm diameter, 8 mm tall, 10 V (2 x margin on the 5.0 V rail); pitch (probably 2.5 mm) and temperature rating (85 or 105 C?) are not given, so check both on arrival. C1 only smooths the 5 V rail, so a third less capacitance is acceptable; if the enclosure runs hot, prefer the Panasonic ECA1AHG331 (105 C, Farnell 1907187).

**Still missing**: low 1 x 8 socket for the MAX31865; M2.5 nylon screw (antenna hole) and 2 M2.5 nylon standoffs with 4 screws (one for the FPC adapter, about 11 mm, one for the MAX31865, about 3 to 6 mm; lengths measured on the assembled header stacks).

The Farnell section below is kept as the fallback (it is the only source checked for C1, ECA1AHG331).

# HISTORY - Ordering the carrier board parts (Farnell France)

Prepared on 2026-11-28 from `docs/carrier_spec.md` (bill of materials). Order codes were checked on fr.farnell.com that day, except where noted. Prices and stock change: the cart shows the real total.

Already owned, not in this list: ESP32-S3 N16R8 board, MAX31865 module, FPC adapter board, JST XH cable plugs of the sensors, JST SM 2-pin pair (5 V supply), Dupont housings and contacts.

## Quick paste (Farnell order code, quantity)
Paste into the cart's quick-paste box ("Saisie rapide" / "Quick Paste"):

```
1593469, 2
1593490, 1
1700711, 5
9801219, 1
1345960, 1
1907187, 1
1457657, 10
9341773, 10
9341102, 10
9341951, 10
9341110, 20
9341234, 10
9341544, 10
```

| Farnell code | Part | Board use | Notes |
|---|---|---|---|
| 1593469 | Multicomp 2212S-20SG-85, female header 1 x 20, 2.54 mm, 8.5 mm | ESP32 sockets (x2) | |
| 1593490 | Multicomp 2214S-10SG-85, female header 2 x 5, 8.5 mm | J5 (FPC adapter socket) | no 2 x 4 found: cut it down to 2 x 4 |
| 1700711 | onsemi PN2222ATA, NPN, TO-92 | Q1 to Q4 (Q4 optional) | minimum order 5; pinout E-B-C: match the footprint at routing |
| 1907187 | Panasonic ECA1AHG331, 330 µF 10 V, 6.3 x 11.2 mm, 2.5 mm pitch, 105 °C | C1 | fits the 6.3 mm footprint; a 470 µF 10 V is usually 8 mm wide |
| 1457657 | KEMET C315C104M5U5TA, 100 nF 50 V, 2.54 mm pitch | C2, C5, C6, C9 | minimum order 10 |
| 9341773 | Multicomp MF25 33R, 1 %, 0.25 W | R25, R26 (x2) | resistors sold by 10 |
| 9341102 | Multicomp MF25 1K | R1 to R4, R9, R10, R18, R32 (x8) | R18: series resistor of the water level sensor; R32: ON/OFF contact (2026-12-09) |
| 9341951 | Multicomp MF25 4K7 | x5: flow pull-ups (x2), R21, R22, R29 | flow pull-ups, I2C pull-ups, base of Q5 |
| 9341110 | Multicomp MF25 10K | x13: R5 to R8, R17, R19, R23, R27, R28, R30, R31, flow series (x2) | R17: pull-up of the select button; R31: ON/OFF contact (2026-12-09) |
| 9341234 | Multicomp MF25 12K | R20, R24 (x2) | pressure and rail dividers |
| (to look up) | Multicomp MF25 18K | flow dividers (x2) | 22 kΩ until 2026-12-09 (code 9341544): the 18K order code is not checked yet |

Added on 2026-12-09 (order codes not looked up yet): **MCP1700-3302E/TO** (Microchip, 3.3 V, 250 mA, TO-92) for U3, and **1 µF** (C7) + **10 µF** (C8) ceramic capacitors, 2.54 mm pitch, 10 V or more.

Resistor count by value (R1 to R32): 33 Ω x2, 1 kΩ x8, 4.7 kΩ x5, 10 kΩ x13, 12 kΩ x2, 18 kΩ x2. Added on 2026-12-09 for the machine ON/OFF contact: R31 10 kΩ, R32 1 kΩ, C9 100 nF (all within the quantities already ordered: resistors by 10, capacitors by 10).

## Split with Funduino (cheapest total, 2026-11-28)
Farnell charges **11.99 EUR excl. VAT delivery below 50 EUR excl. VAT**, and sells some parts by large minimum quantities (JST B3B-XH-A by 100 = 9.27 EUR, Samtec TSW-104-07-F-D by 10 = 4.07 EUR). Those two lines were moved to Funduino (funduino.com/fr), together with the parts Farnell does not list. Farnell cart afterwards: 13 lines, **11.69 EUR excl. VAT, 28.41 EUR incl. VAT and delivery**.

Funduino cart (3.63 EUR incl. VAT, delivery calculated at checkout):
| Funduino item | Qty | Price | Board use |
|---|---|---|---|
| JST-XH 3-pin PCB header, straight (F23108046) | 3 | 0.30 | J3, J4, J9 |
| Male header 40 pins, breakable (F23106712) | 1 | 0.49 | FPC adapter 2 x 4: cut two 1 x 4 strips |
| Header 3 x 40, angled ("courbe", F23109236) | 1 | 1.64 | J2 + J8 and J7 (3 x 4 each, cut from the strip) |
| Ceramic capacitor 1 nF 50 V (F23106557) | 2 | 0.30 | C3, C4 |

Funduino does not sell single resistors (kits only).

## Not found at Farnell (buy elsewhere)
- **3-row right-angle male header, 2 x (3 x 4)** for J2 + J8 and J7: Farnell only lists the Samtec 3 x 2 (TSW-102-25-G-T-RA, 3669979; two side by side make a 3 x 4, so 4 would be needed). The Funduino "courbé" 3 x 40 strip planned in the bill of materials is cheaper.
- **Low 1 x 8 female socket for the MAX31865**: it must take **square 0.64 mm pins**. Turned-pin SIL sockets (Harwin D01 series, 177845) only take round 0.41 to 0.51 mm leads: not suitable.
- **1 nF ceramic capacitors with 2.54 mm pitch** (C3, C4): none in 50 V at Farnell; take them from an assortment (legs can be bent).
- **M2.5 nylon screw** (mounting hole under the antenna): hardware shop.
- **BC327-25 (Q5):** Farnell code not checked (fr.farnell.com did not answer on 2026-12-01), so it is not in the quick paste above. Search for "BC327-25" in TO-92; pin order C-B-E.

## Before ordering
- A Farnell product page states that, from 1 July 2026, EU orders need a valid intra-EU VAT number: check that Farnell accepts an order from a private person.
- Two orders means two delivery charges: Farnell 11.99 EUR excl. VAT (free from 50 EUR), Funduino to be read at checkout.
