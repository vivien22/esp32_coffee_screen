# Design decisions and their reasons

A record of the choices made while designing the carrier board (conversation with Claude, November 2026), so that they do not have to be rediscovered. The specification (`docs/carrier_spec.md`) says *what* the board is; this file says *why*, and what was considered and rejected. Newest topics are not necessarily last: the file is grouped by subject.

## The machine (facts measured or read)
- Ascaso Steel Uno Pro, steel body. Firmware: [coffee_screen](https://github.com/vivien22/coffee_screen) (Arduino Nano, moving to this ESP32-S3 board).
- Pump: Olab Silent Green vibration pump (230 V AC coil with a series diode, so it is fed half-wave). A **DC-DC SSR works** on it, an **AC SSR does not**; 230 V AC measured across the open SSR.
- Hydraulics: tank → flow In sensor → pump → T on the boiler (one side the OPV, the other the boiler inlet). During a 35 s extraction: about 150 ml in, 60 ml in the cup, 40 to 60 ml returned by the OPV.
- The former Out flow sensor (plastic) melted near the boiler.

## Board outline and placement
- 58 x 68 mm board on the four 3 mm posts (45 x 50 mm), plus a 42 x 7 mm **front tab** (Dupont housings and JST XH plugs up to the front wall) and a 42 x 7 mm **back tab** (C1, C2, I2C and button pull-ups), 82 mm long in all; checked to fit the 85 mm enclosure.
- ESP32-S3 N16R8 board measured: 21 mm wide, 2 x 20 pins, rows 17.78 mm apart. Rotated 90°, USB-C to the left wall, antenna end on the right with a copper keep-out.
- J3, J4, J9 moved 3.5 mm left (and J3 / J4 back 0.5 mm) to get margin from the board edge and between J3 and J9.
- Q1 to Q4: two rows of two (in-line they overlapped R10 and each other). All TO-92 use a **triangular footprint** (outer legs 2.54 mm apart, middle leg bent 2.54 mm back): three round pads in line at 1.27 mm overlap and would short the legs (found by an automatic pad-clearance check).
- FPC adapter measured on photos (18.5 x 25.5 mm, two 3 mm holes near its connector end): it now sits at x 2.6 to 21.1, y 29.8 to 55.3, J5 unchanged (pin 1 at the front right). R13 / R16 moved to y 52.4 and C3 / C4 at x 10.8 to 12.8 to keep 3 mm around its holes.
- **One screw per module** (2026-11-28): one M2.5 nylon standoff under the FPC adapter's left hole (5.26, 46.1) and one under the MAX31865's front-right hole (55.13, 52.86). The header at the back plus one standoff at the front stops each board tipping under vibration or a pull on the ribbon / PT100 wires; a second standoff per board was dropped to save room (the MAX31865's front-left hole would have crowded TP3 and the corridor). Vivien does not plan to screw the terminal block or unplug the ribbon with the boards in place.
- Mounting hole at (6.5, 9): copper ring reduced to 4.6 mm (a 5.6 mm ring came within 0.26 mm of a socket pad). Hole under the antenna: non-plated, **nylon screw**.

## Connectors
- **J7 is a 3 x 4 right-angle header**: row A start button + **steam** button (GPIO 41), row B encoder, row C spare I/O (+5 V, level-adapted IN 38 / OUT 39, GND). **Changed on 2026-12-08**, see "Select button and water level sensor".
- **J9** (pressure sensor, JST XH 3-pin) on the tab under J3, same pinout as J3 / J4: plugging a sensor into the wrong one of the three is harmless.
- **J8** (pump dimmer) stays the lowest row of the J2 strip. Moving it to its own keyed connector, or reordering its pins so that a misplugged J2 housing cannot switch an SSR on, was proposed and **declined**; the risk (J2 housing pushed one row too low) is handled by marking the housing.
- **Supply**: no longer on J2. Two wires soldered to the **PWR pads** (left end of the tab), ending in a **JST SM 2-pin** latching, polarised plug. J2 A1 / A2 are not connected.

## Power
- Supply 5.1 V, 2 A (measured). PWR → +5 V rail. **2026-12-08:** the machine now has a Mean Well IRM-30-5ST (5 V, 6 A). **2026-12-09, asked by the user: the 1.1 A resettable fuse F1 is removed.** Its drop (about 0.1 V and growing with the current) kept the rail under the 5 V minimum of the USN-HS06PD, and with a 6 A supply it would trip well above what the wiring should carry anyway. The rail is now the supply voltage (5 V); the protection against a short circuit is the supply's own and the width of the tracks (spec, "Points to confirm", 13).
- **D1 (reverse-protection 1N5819) removed**: the JST SM plug cannot be reversed, and the diode would bring the rail down to about 4.6 V, below the 5 V minimum of the USN-HS06PD flow sensor. Check the polarity of the plug once with a multimeter when crimping it.
- **D2 (1N5819) replaced the JP1 jumper** between the board rail and the ESP32 5V pin, so that the USB cable could stay plugged with the machine on. **2026-12-09, asked by the user: D2 is removed**, the 5V pin is tied to the rail by a track. The USB port and the board supply are then tied together: unplug the USB while the machine's supply is on, flash with the supply off or by OTA. The ESP32 gets the full 5 V instead of about 4.6 V.
- 3.3 V: until 2026-12-09 everything came from the ESP32 board regulator (SOT-23-5, marking "2431" not identified; the vendor sheet found later the same day gives an 800 mA LDO, which does not change the U3 decision: U3 keeps the heat and the dimmer switch-on dip off the ESP32's own 3.3 V). **2026-12-09, asked by Vivien after the review: U3, an MCP1700-3302E (TO-92, 250 mA), makes 3V3P** for the display, MAX31865, J7 (encoder, level sensor) and VDIM; the ESP32 regulator keeps the ESP32 and the button pull-ups. Reasons: heat (about 0.34 W in a SOT-23-5 at 200 to 250 °C/W, in a hot machine), no margin in the peaks (Wi-Fi bursts plus the dimmer switch-on, up to about 0.65 A), and a short on J7 or J8 no longer resets the ESP32. 3V3P needs about 100 mA at worst. Placed in the corridor, where D2 was. Considered: LD1117V33 (TO-220, 800 mA): larger, needs 10 µF, not needed for 100 mA.
- SSRs usually fail closed: the machine's safety thermostat / thermal fuse stays in series with the boiler.

- **No polyfuse (2026-12-09)** on the external 5 V branch (J2, J3, J4, J9): the IRM-30-5ST protects itself (hiccup) on a short; a polyfuse would drop voltage on a rail already at the pressure sensor's 5 V minimum, and its trip point drifts with the heat.

## Interfaces moved to 3.3 V (fewer level shifters)
- **Dimmer (RobotDyn DimmerLink, I2C) at 3.3 V**: no 2N7000 level shifter; 4.7 kΩ pull-ups (to VDIM since 2026-12-01, see "Dimmer power switch"). Ships in UART mode, to be switched to I2C once.
- **SCL on GPIO 42, not 48**: on this ESP32 board GPIO 48 drives the LED marked G48 (180 Ω), which would hold SCL low. SDA on GPIO 47 (VDD_SPI domain, 3.3 V on the N16R8).
- **Encoder (CJMCU-111) at 3.3 V**: its GA / GB pull-ups measured at 6.6 kΩ (two 3.3 kΩ); at 5 V with the former 4.7 k / 10 k divider the GPIO would only see about 2.3 V. GA / GB through 1 kΩ series only. The **0 Ω hack** (push resistor bridged) is done and required. No RC filter: the encoder library's interrupt routine wants every edge, bounces included.
- **MAX31865 at 3.3 V**: SDO is then 3.3 V, nothing to measure.
- Buttons: dry contacts, 10 kΩ pull-ups to 3.3 V on the board (the internal 45 kΩ is too weak near the pump wiring), debounced in firmware. Series resistors on the buttons and on I2C were judged not useful.

## Dimmer power switch (2026-12-01)
- **Asked by Vivien** ("coupe 5 V") after the DimmerLink hung several times on the Nano R4: it restarted only with its supply cut **and** its data wires unplugged. The firmware must be able to do the same without anybody touching the machine.
- **It cuts 3.3 V, not 5 V:** the dimmer stays at 3.3 V on this board (no level shifter); that decision is not reopened.
- **High side, one PNP (Q5) driven straight from GPIO 40**, low = on. The emitter is at 3.3 V like the GPIO, so no second transistor is needed. Off when the pin floats (R30) and also when the boot ROM drives GPIO 40 high (Espressif hardware design guidelines, read on 2026-12-01): an active-high switch could have switched the dimmer on at every boot. **GPIO 40 was the last free ordinary GPIO.**
- **The I2C pull-ups R21 / R22 moved from 3.3 V to VDIM** (same place on the board): otherwise they would keep feeding a module that is cut. During the cut the firmware also holds SDA and SCL at 0, which discharges VDIM.
- **R29 = 4.7 kΩ, not 1 kΩ** (the value of the SSR stages): in a simulation, 1 kΩ lets up to 0.66 A through at switch-on and the 3.3 V of the ESP32 can fall to about 2 V; with 4.7 kΩ it stays above 3.2 V (radio off). The rail of the ESP32 board and the module capacitors were assumed: check on the first board.
- **BC327-25, not BC327-40:** a higher gain limits the inrush and a short circuit less. **Not the PN2907A**, the PNP counterpart of the PN2222A with the same E-B-C pin order: Reichelt has no TO-92 version (2N2907A in a TO-18 metal can or in SMD only). Price to pay: the BC327 is C-B-E, hence the marks on the silkscreen.
- **Placed in the open strip between the ESP32 and the FPC adapter board**: no existing part moved; the pad-clearance check still gives 0.40 mm as the smallest gap, as before.
- **Rejected:** cutting the ground (low side: the data lines would still feed the module); a P-channel MOSFET (no common TO-92 type fully on at 3.3 V, and an abrupt switch-on, so more inrush); feeding the module straight from a GPIO (its current is not published); a relay (no room); the spare output OUT / GPIO 39 (a 5 V output, kept free); GPIO 48 (its LED would pull the base low during the boot: dimmer on by default).
- **Not added:** a large capacitor on VDIM (more inrush, slower discharge); series resistors on SDA / SCL (still declined, see above).

## Select button and water level sensor (2026-12-08)
- **Why:** the Nano R4 firmware got a **select button** on the front panel (A5, 2026-12-04: flush, cup warming, edit in the settings mode) and reserves A4 for a **water level sensor**, an HC-SR04P ultrasonic module in **one wire** mode (Trig and Echo on one line), chosen by Vivien over its I2C mode. The steaming mode button became a **two-position switch** (same circuit). Vivien asked to carry these over to the board.
- **They take the two spare I/O of J7**, the only GPIO left: GPIO 38 = select button, with a 10 kΩ pull-up to 3.3 V (R17), like the other buttons (the 5 V divider R17 / R18 of the spare input could not read a contact to GND); GPIO 39 = level sensor, through 1 kΩ in series (R18). The spare output stage (one transistor and three resistors) is removed; the resistors after it were renumbered the same day (asked by Vivien) so that R1 to R30 have no gap: the former R22 to R33 are now R19 to R30. The dimmer power switch, formerly Q6, was renamed Q5 the same day. **No GPIO is left**; last resort: GPIO 48 as an output (its LED lights with it).
- **The level sensor is powered from 3.3 V** (the HC-SR04P accepts 3 to 5.5 V): its one wire line is then at 3.3 V, straight to the ESP32. At 5 V the line, driven in turn by the ESP32 and by the module, would need a bidirectional level shifter. Not tested at 3.3 V in one wire mode: Vivien will test it or accepts the risk (a 2 € module).
- **Its I2C mode was not kept:** the only I2C bus of the board is the dimmer's, on VDIM that Q5 cuts to restart the dimmer; and Vivien chose one wire on the R4.
- **J7 needed 13 contacts for 12** (start 2, steam 2, select 2, encoder 4, level sensor 3). Row A became one 4-pin housing with a **common GND** (start, select, steam, GND: the three controls are on the front panel, one 4-wire ribbon); row C = level sensor in the module's order (+3.3 V, I/O, not connected, GND). **No +5 V on J7 any more:** next to a 3.3 V signal, a 5 V pin could kill GPIO 39 in a mis-plug.
- **Mis-plugging:** with three 4-pin housings, the row A housing one row too low shorts the 3.3 V when a control closes, and the row C housing the wrong way round feeds the sensor in reverse. Row C is keyed (pin C3, not connected, pulled out; hole 3 of its housing blocked) and every housing is marked. Considered and not done: a series resistor in the 3.3 V of rows B and C (it would starve the sensor, 3.0 V minimum).
- **Rejected:** a JST XH for the sensor (no room left on the front tab, which is at most 44 mm wide between the end posts); a 3 x 5 J7 (a fifth column would reach x 33.8, over J9, which starts at x 33.55); sharing an ADC pin between buttons with a resistor ladder (the steam switch is held closed, and the wires run near the 230 V).

## Machine ON/OFF contact (2026-12-09)
- **Why:** a free contact of the machine's ON/OFF switch (closed = on) lets the firmware put the board in standby (display off, SSRs off) while the ESP32 stays powered. Cutting the 5 V and 3V3P rails from a GPIO was considered and not kept: the ESP32 5V pin is on the rail, so the rail would have to be split, and a high-side switch on 5 V needs two transistors; standby in software is enough.
- **GPIO 3**, the only usable pin left: a strapping pin, but its level at reset is ignored with the default eFuses (JTAG over USB), and a low level never selects the download mode (unlike GPIO 0). RTC pin, so it can wake the ESP32 from deep sleep.
- **On J2 A1 / A2**, the two empty pins of row A (no new connector): 1 kΩ series (R32), 10 kΩ pull-up to the ESP32's own 3V3 (R31), 100 nF (C9) for a 20 cm wire in a machine with SSRs.
- **Rejected:** a separate 2-pin connector (no room on the front tab); the internal pull-up only (about 45 kΩ, weak for a 20 cm wire).

## Sensors
- **Pressure** (0.5 to 4.5 V, ratiometric, 0 to 12 bar): divider 10 k / 12 k to GPIO 1; the **5 V rail is measured on GPIO 2 with the same divider** and the firmware uses the ratio (pressure = (ratio − 0.1) / 0.8 x 12). C5 / C6 (100 nF) right next to GPIO 1 / 2. Pressure regulation below the OPV threshold is planned.
- **Flow In**: USN-HS06PD (12,000 pulses / l, 5 to 24 V, 8 bar max: low-pressure side only, between tank and pump).
- **Flow Out**: Digmesa Nano brass 1.2 mm (31,100 pulses / l, 100 °C, 20 bar), on the OPV return just before the valve (2026-12-02). The earlier note "its turbine counts both directions, so the firmware ignores its pulses while the pump is stopped" was **wrong**: tested on the Nano R4 on 2026-12-02, it gives no pulse at all on a reverse flow. Weighed: 30.68 pulses / ml (Digmesa), 11.81 (USN-HS06PD).
- Flow input circuit: 4.7 kΩ pull-up to 5 V, 10 kΩ series, 1 nF, and **18 kΩ to GND** (22 kΩ until 2026-12-09: a 5 V push-pull output then gave up to 3.61 V at the GPIO with the USB alone at 5.25 V, at its absolute maximum; 18 kΩ gives 3.2 to 3.4 V, and 2.76 V with an open collector) (works with push-pull, open-collector and internal pull-up outputs; the former 10 k / 4.7 k / 10 k values gave only 2.0 V with an open collector).
- Flow sensors counted by the ESP32-S3 **PCNT** hardware counter; the encoder stays on its interrupt library (its push shares the GA line).

## Display
- GC9A01 round display on a **20 cm** ribbon: 33 Ω series resistors on SCK / MOSI (R25, R26, display branch only), SPI clock started at 20 to 27 MHz. Display info read on a photo of the module (no data sheet).

## Wireless
- The scale (Timemore Dot, BLE) must be received through the steel body: test the RSSI with the board in place first. The ESP32 board has a **U.FL connector**: an external antenna (U.FL to SMA pigtail, 2.4 GHz antenna, 6.5 mm hole in the enclosure) can be added later without changing the carrier. **2026-12-09:** on this clone the ceramic antenna and the U.FL were in parallel and the U.FL shell was not grounded; the ceramic antenna was removed and the shell strapped to ground: the external antenna gains about 14 dB (−55 against −69 dBm), Wi-Fi and BLE checked (spec, ESP32-S3 board).

## Mechanics
- The MAX31865 keeps its PT100 screw terminal (removing it would have freed about 5 mm of height; declined). The resistors under the module must clear the terminal-block leads (trim them or use Kapton).

## Workflow
- Commits are made locally; **push only when Vivien writes "pousse"** (the stop-hook message about unpushed commits is not an approval).
- After any change: keep `docs/carrier_spec.md`, the three scripts in `tools/` and the images in `images/` consistent, and regenerate the images.

## Branch xiao: XIAO ESP32-S3 Plus + AW9523 (2026-12-10, draft)
- **Asked by Vivien:** the Seeed XIAO ESP32-S3 Plus is the ESP32 board with an antenna connector that he can get easily in France at a fair price, and its size (21 x 17.8 mm) should keep the existing enclosure.
- **Why the Plus and not the plain XIAO ESP32-S3:** the board needs 24 signals; the plain XIAO has 11 GPIOs (plus 2 pads), too few even with an expander. The Plus has 20 (19 usable: GPIO 10 reads the battery).
- **Why an expander:** `main` has no GPIO left. With the XIAO Plus, 19 direct pins plus the AW9523 leave 10 expander pins free. What needs speed, an ADC, a counter or the buses stays direct, and **the three SSRs stay direct** (an expander keeps its outputs through an ESP32 reset; the base pull-downs only work on floating GPIOs).
- **AW9523 (Adafruit) rather than an MCP23017 module:** chosen by Vivien. Address 0x58 so that every port starts at 0; inputs on P0, outputs on P1. Neither module spares the 10 kΩ pull-ups: the AW9523 has none, and the MCP23017's (about 100 kΩ) are weaker than the ESP32's, already judged too weak near the pump wiring.
- **Dimmer power switch removed (Q5, R29, R30):** Vivien has not seen the dimmer hang since its first days (2026-12-10), and the XIAO has no pin to spare. Replaced by the RESET command and an I2C bus recovery; last resort: unplug the machine. A global 5 V cut driven by the ESP32 was discussed and not kept (the ESP32 would cut itself; cutting only the modules needs a direct pin and all their lines held low).
- **Consequence to settle:** without VDIM, a J2 housing one row too low powers the boiler SSR from J8 permanently (X1 in the spec). The earlier refusal to move J8 relied on Q5; it can be reopened for that reason.
- **Kept from `main`:** U3 / 3V3P for the modules (the AW9523 joins it), the 3.3 V dimmer without level shifter, the SPI pins 11 / 12 / 13, the ADC pins 1 / 2, the encoder on 4 / 5 and the water level on 39.
- **J8 on a Dupont strip of its own (2026-12-10, Vivien):** reopened for the reason above. A 1 x 5 right-angle header with pin 5 pulled out and hole 5 of the housing blocked, so it cannot go on the wrong way round; straight cable in the module's order; J2 keeps rows A and B only, so no J2 housing can reach the dimmer supply. A JST XH 4-pin was first proposed; Vivien prefers to keep Dupont. Rejected: a J8 pin order that cannot power an SSR input (it needs a crossed dimmer cable and only moves the problem).
- **Backlight dimmed by PWM (2026-12-10, Vivien wants to vary the brightness):** the AW9523 has no PWM output (its LED mode is a current sink for LEDs, not a logic signal for the module's BLK input). First drawn with BLK on GPIO 3 and the expander polled every 10 ms; Vivien wants to keep the AW9523 interrupt, and the XIAO Plus schematic (read 2026-12-10) shows that GPIO 10, named ADC_BAT, carries no divider and no capacitor: **BLK PWM on GPIO 10, INT on GPIO 3**. Rejected: the MAX31865 chip select on the expander (the AW9523 starts with its outputs at 0, so that CS would be active during a boot and the display traffic would reach the MAX31865); the display CS on the expander (far too slow for each SPI transfer).
- **D2 (1N5819) back on the XIAO 5V pin (2026-12-10, Vivien):** the Seeed wiki asks for a diode between an external 5 V source and the 5V pin, which is the USB VBUS on the XIAO Plus schematic. Gained: the USB can be plugged with the machine on. Given up: with the USB alone, only the XIAO runs (no display, sensors or dimmer on the bench); the firmware keeps its module pins as inputs while the rail reads under 4.5 V on GPIO 2. The rest of the board stays on the 5.0 V rail.
- **Placement of branch xiao (2026-12-10):** Vivien allowed the cables to leave through a long side. Right wall chosen: 17 Dupont positions between the two right screws against 16 on the 42 mm front tab, and the FPC ribbon and the PT100 wires go straight to it. The XIAO sits at the left (USB-C to the left wall, below the hole at (6.5, 9)); the AW9523 breakout on 8.5 mm sockets at the back takes the place of the ESP32-S3 Nano, with the SSR transistors and R1 to R8 under it; the FPC adapter and the MAX31865 are turned towards the right wall. J7 is split into J7 (buttons) and J11 (encoder), as Vivien asked; only J10 (water level) stays stacked, over J8, because both are keyed. The 5 V supply comes on a JST XH 3-pin (Vivien's choice; pin 3 empty and its plug cavity blocked). Checked with the script: smallest pad gap 0.50 mm; the first and last Dupont housings come within 0.2 to 0.3 mm of the right screw heads.
- **Dimmer power switch through the AW9523 (P1_4, address 0x5A): proposed and declined (2026-12-10, Vivien).** If the dimmer holds the I2C bus, the ESP32 can no longer reach the expander to cut it, so the switch would fail exactly when it is needed; and the shared bus pull-ups would keep feeding a cut dimmer. Kept: bus recovery (9 clocks on SCL), the RESET command, and the pump SSR as the cut-off.
- **Global cut of the 5 V rail (timed MOSFET switch triggered by the ESP32): discussed and not kept (2026-12-10, Vivien).** It would need a direct XIAO pin (none free without giving up the AW9523 INT or the backlight PWM); powering the supply from the switched side of the machine switch would lose the standby. Last resort stays: unplug the machine.
- **J7 and J11 stacked on one 2 x 4 strip (2026-12-10, Vivien):** the enclosure stays as it is for now; stacking frees room on the right edge, so the three groups are now 2.5 mm apart and away from the screw heads. Price: the J7 housing plugged on J11 shorts 3V3P when the steam switch is closed (marks on both housings).
- **Interconnect board, option B (2026-12-10, Vivien):** the SSRs, the front panel switches, the ON/OFF switch, the dimmer and the 5 V supply sit in the same zone of the machine (the encoder is elsewhere). A second board there takes the machine wiring on screw terminals (TB1 to TB8, 5.08 mm, rather than Dupont: they hold better against the pump vibrations) and joins the carrier through one 20-wire ribbon (owned, 28 AWG) on keyed 2 x 10 box headers (J12 / J20): the shrouds end the Dupont mis-plugging cases of J2, J7 and J10. **Option B** (the AW9523 on the interconnect board, its 11 free pins on J13) **was chosen over option A** (AW9523 kept on the carrier, 3 of its pins through the ribbon, only 2 x +5 V and 4 x GND left, nothing spare): B gives 11 free pins instead of 3, keeps 3 spare wires and more supply wires (3 x +5 V, 5 x GND, about 17 mV at 0.5 A over 30 cm), and frees the back of the carrier. Its only cost is the display RES going to the expander and back through the ribbon (a slow line). "Ribbon unplugged" is not a difference between A and B: the 5 V of the carrier comes through the ribbon in both. **SSR stages split:** the 1 kΩ base resistors stay next to the GPIOs (protection of the pins), the 10 kΩ pull-downs, the transistors and the SSR terminals go to the interconnect board (the pull-down at the transistor keeps the SSRs off with a cut ribbon, and the SSR current stays local). **Button parts:** the pull-ups and series resistors go to the interconnect board with the AW9523 they feed (a pull-up must sit on the side of the pin it holds). **Kept on the carrier, at the XIAO pins:** R21 / R22 (I2C pull-ups), R33 (INT), R34 / R35, R18. **J11 (encoder) becomes a JST XH 4-pin on the carrier** (Vivien: not through the ribbon). On the carrier, J12 lies along y at x 44 (the ribbon leaves its plug flat towards the right wall, no fold), between the screw at (51.5, 9) and the display ribbon; J4 / J9 move to the right edge, turned 90 degrees; J11 takes the place of PWR. Cost: a second design in the same PCBWay order, about 5 $ for 5 boards, plus about 3 € of parts.
- **Equipped spares on the interconnect board, and the carrier layout redone (2026-12-10, Vivien; the spare inputs and the place of J3 were changed the same day, next bullet):** 5 of the 11 free expander pins get a stage and a screw terminal, the two most likely uses: **3 inputs** (TB9 to TB11, **3V3P / SIG / GND**, so that a small powered sensor fits as well as a dry contact; Vivien asked for the 3V3) and **2 transistor outputs** (TB12 / TB13, +5 V / −, a 1N4148 for a relay coil); the 6 others stay bare on J13. The board grows from 86 x 60 to 86 x 78 mm, still under 100 x 100 (the cheapest PCBWay size), about 1.5 € of parts. **Carrier:** after the AW9523 left, the back stayed almost empty while the parts sat packed in the middle (not deliberate); **J3 and J11 move to the back tab** (their cables go along the back to the right wall, the slot now starts at y 0), R1 to R3 and R9 / R10 stand between the tab and the XIAO, R25 / R26 get room right of the XIAO. The back tab is kept, it now holds J11, R4, R8 and Q4.
- **Flow sensors on the interconnect board, spare inputs on JST XH (2026-12-10, Vivien):** both flow sensors sit near the pump, so J3 / J4 move to the interconnect board and their raw pulses take the 3 spare wires (18 In, 19 GND between, 20 Out); the conditioning R11 to R16, C3, C4 stays on the carrier, at the GPIOs (the 1 nF filters what the ribbon picks up, the 10 kΩ protect the pins, the 18 kΩ hold the inputs low with the ribbon unplugged). The expander cannot count pulses, so the ribbon was the only way. Cost: the ribbon is full; the pressure sensor J9 stays on the carrier. **Spare inputs:** two for 5 V sensors (J14 / J15, the flow-input divider, because the AW9523 data sheet limits its pins to VCC, whatever Adafruit's "5V Safe" note says) and one for 3.3 V (J16), on **JST XH 3-pin like the carrier** instead of screw terminals (Vivien); the two outputs stay on screw terminals (TB9 / TB10). On the carrier, the free room right of the XIAO takes R11 to R16, C3, C4 out from under the FPC adapter, between J12 and the GPIO 43 / 44 castellations.
- **Improvements of 2026-12-10 (Vivien):** J7 rewired GND first (GND, start, select, steam) so that a J7 housing on J11 shorts nothing; C10 10 µF + C11 100 nF at the XIAO 3V3; R34 / R35 100 Ω on SDA / SCL towards J8 and R36 to R38 1 kΩ in series on the buttons (long cables along the 230 V). Test points for SDA / SCL / INT: declined (no logic analyser). The display ribbon length is fine (Vivien). Order list: Reichelt + Funduino (not Farnell); the XIAO and the AW9523 are bought elsewhere; the JST XH board headers (x4) are to buy, the cables are owned.
- **Third carrier placement (2026-12-14, sketch by Vivien):** J12 along the back with its ribbon through the back wall, XIAO at the left, FPC adapter and MAX31865 side by side with their connectors towards the front, J11 on the front tab, J9 at the back right. **The FPC adapter is screwed into the enclosure post at (6.5, 59)** through the carrier: one screw holds both, and the carrier keeps three screws (the hole at (51.5, 9) is dropped, which frees the back right). Two departures from the sketch: **J11 about 6.5 mm further left** (it hid two of the four PT100 wire entries) and C1 beside the ribbon (too tall to go under it). The MAX31865 holes were drawn 1.27 mm from the side edge; Adafruit's Eagle file gives 2.54 mm, as on the sketch.
- **Room around the XIAO (2026-12-14, Vivien):** J12 moved 1.8 mm back (it now stops at C1), C2 upright to its left (clear of the ribbon), the XIAO 1.7 mm back: the XIAO to FPC adapter gap goes from 7.2 to 8.9 mm, and the free space is shared about equally between J12, C10 / C11, the XIAO, C5 / C6 / R9 / R10 and the adapter (about 1.2 to 1.3 mm each). The USB-C opening moves with the XIAO.
- **J8 without a key, J13 as a 3 x 7 header (2026-12-14, Vivien):** plain 1 x 4 for the dimmer (price: it can be plugged the wrong way round, so mark pin 1); one ready 3-pin plug per free expander pin.

## Notes of 2026-12-10 for the drawing iteration of 2026-12-14, branch xiao (confirmed by Vivien and drawn on 2026-12-14)
All ten connectors TB1 to TB10 change, the spare outputs included; they keep their names. Price: ten identical plugs, to label (see the spec, "Interconnect board and ribbon").
- **Extension board (interconnect board): replace its screw terminal blocks with JST XH 2-pin connectors.** This reopens the screw terminals chosen above (they hold better against pump vibrations); confirmed on 2026-12-14.
- **JST XH 2-pin solder on the right side of the board** for: start button, ON/OFF, steam, select/flush.
- **The 3 JST of the SSRs** go above the spare JST (J14 to J16).
- **The 5 V JST** goes under the 20-wire ribbon.
- **Order list:** JST XH 2-pin female to solder on the board; JST XH male to crimp on the wire side; red and black wire; 6.35 mm female spade crimp terminals, red and black (blue if black is not in stock at Reichelt).
- **Spare connectors for the 20-wire ribbon:** buy several, because a first crimp may fail (Vivien's worry about crimping on the first try).

## Mounting of the interconnect board (2026-12-10, Vivien's choice)
- **Four self-adhesive spacers, Reichelt AHS 4,8** (4.8 mm high, 7.1 mm adhesive base, for a 4.0 mm board hole, 1.6 mm board). Vivien can then mount the board without screws. Order 4 spacers (4 x 0.29 € as seen on Reichelt; check the price and the hole spec on the product page before ordering).
- **Board holes change from M3 to 4.0 mm** on the interconnect board (`tools/interconnect_placement.py`, `images/interconnect_placement.png`, and the spec: done on 2026-12-14, holes 4 mm from the edges).
- **To check at drawing time:** the adhesive base is small (7.1 mm), so the board may need a second fixing point or double-sided foam on its back; the surface where the spacers go must be clean and grease-free.
- **Top mounting holes of the interconnect board moved outwards when the screw terminals go (2026-12-10, Vivien):** the two top holes sit further out, like the bottom ones, once the terminal blocks are replaced by JST XH. Done on 2026-12-14: both at y 4, in the corners.

## To analyse later: water level sensor in I2C mode (2026-12-11, Vivien, not decided)
- **Step 1:** Vivien buys the level sensor (HC-SR04P, one-wire mode on GPIO 39 for now) and tests it.
- **Step 2:** if it works in I2C mode, use I2C, which frees GPIO 39 for another use.
- **To check at analysis time:** the earlier refusal of the I2C mode (no free I2C bus on VDIM, see the section "Select button and water level sensor") no longer holds on branch xiao, where the dimmer, the AW9523 and the level sensor could share the bus on GPIO 40 / 41; the sensor's address and the bus load must be checked first.

## KiCad project of the interconnect board (2026-12-15, Vivien)
- `kicad/interconnect/`: schematic (net labels, ERC 0), PCB 86 x 78 mm placed as in `tools/interconnect_placement.py` (`place_interconnect.py`, KiCad Python), routed with Freerouting 2.1.0 (Java 21) in two layers, +5V tracks 0.6 mm (Power class), others 0.3 mm, GND pours on both faces (`import_routing.py`). DRC: no unconnected item, no clearance error; left: silkscreen and courtyard warnings (J13 is 7 adjacent 1 x 3 headers, KiCad has no 3 x 7 footprint). Function legends on the silkscreen next to every connector. Not checked yet against the minimum distances of the spec, not sent to manufacture. Done with the KiCad MCP server (mixelpixx/KiCAD-MCP-Server) and the files in `kicad/`; the main board is not started.

## KiCad project of the carrier board (2026-12-15, Vivien)
- `kicad/carrier/`: schematic by net labels (ERC 0; nets and values from the spec and `tools/board_schematic.py`), PCB 58 x 68 mm + two 42 x 7 mm tabs placed from `tools/board_placement.py` (`place_carrier.py`), routed with Freerouting 2.1.0 (`route_carrier.py`: DSN with the net classes +5V 0.6 mm / 3V3P 0.4 mm / others 0.3 mm, clearance 0.35 mm in Freerouting, then `import_routing.py`, which has its own SES reader because pcbnew and the MCP `import_ses` both return False; it also removes duplicate segments and dead-end stubs, adds the GND pours and calls `render_carrier.py`, which writes `pcb.png` / `pcb_bottom.png` (with the 3D models of the parts) and `pcb_bare.png` / `pcb_bare_bottom.png` (without them: the names under the parts can be read)). DRC: no unconnected item, no clearance error, no silkscreen warning (texts 0.8 mm, XIAO outline inside its pads, ceramic capacitor pads 1.5 mm so the name fits between them); left: one courtyard overlap J12 / J9 (J9 kept at the spec position).
- **Own library** `carrier.kicad_sym` / `carrier.pretty`: XIAO ESP32-S3 Plus (23 SMD pads 0.8 x 2.0 on the long edges, numbering of Seeed's footprint, placed turned 180 degrees so the USB-C faces the left wall), MCP1700 symbol (1 GND, 2 VIN, 3 VOUT), J5 2 x 4 socket numbered as in the spec (pin 1 front right, odd row in front). U3 uses KiCad's staggered TO-92 (middle pin 1.27 mm back, the drawing had 2.54).
- **Rule area** under the XIAO: no track, via or pour on F.Cu (battery / debug pads on the module's back); the B.Cu GND pour runs under it.
- **Checked against the spec's minimum distances** (script on the real pads): no pad closer than 0.55 mm to another part, none closer than 1.0 mm to the edge. Courtyards of the 3 mm pitch resistor rows overlap (bodies 0.5 mm apart, as in the spec). **J11 moved 0.6 mm back (y 71.1 instead of 71.7)**: the real JST XH body went 0.1 mm beyond the front tab.
- **Not in the KiCad board:** R4, R8, Q4 (optional backlight stage: with it BLK is driven by the collector, so GPIO 10 must be cut from BLK: needs a jumper decision) and the U.FL antenna note. Mounting holes are 2.7 mm NPTH (6.5, 9), (6.5, 59), (51.5, 59), plus the MAX31865 standoff hole (32.54, 64.7).
- **Silkscreen:** names of the connectors and of U1 / U3 on top; the names of the resistors and capacitors are on the top silkscreen **under the part** (centred on its body, hidden by it once soldered, readable on the bare board; the 3D render `pcb.png` hides them behind the part models; smaller 0.6 mm text for the capacitors). J12 legend above the header. X23 / X24 stay open.
- One post-fix in `import_routing.py` (J11 / GB): Freerouting 2.1 passed 0.007 mm from the corner of a rectangular pad; guarded by exact coordinates, so a new routing may need another fix.

- **J9 moved 0.5 mm to the right (2026-12-15, Vivien): (47.6, 7.26) -> (48.1, 7.26).** Spec, `tools/board_placement.py`, `tools/enclosure_overview.py`, the two images and `place_carrier.py` follow. The J9 solder joints are now only about 0.1 mm from the post at (51.5, 9), trimmed flush. The board was re-routed: DRC 0 error, 0 unconnected.
- **Re-routing method learned (carrier):** pcbnew exports the tracks already on the board to Freerouting as protected wires, so `route_carrier.py` strips them first; `--reroute NET,NET` strips only those nets and keeps the others protected. Results are not deterministic: several tries, keep the best DRC score. LVL (J12 pin 16) is walled in by VALV (F.Cu, y 2.97) and INT (B.Cu, y 2.32); it only routed when VALV, INT and +5V were re-routed with it. JST pads are 1.8 mm, ceramic capacitor pads 1.5 mm. GND stitching and island-joining vias are added by `import_routing.py`.
- **J11 at y 71.1** in the board, the spec and `tools/*.py` (the XH body overflowed the tab at 71.7).

- **Review fixes (2026-12-15):** **U3** (carrier): pad 1 reduced to 1.15 mm, so pads 1 / 2 are 0.33 mm apart (were 0.23). **Q1 to Q3, Q6, Q7** (interconnect): staggered TO-92 (middle pad 1.27 mm back) with round 1.3 mm pads, 0.5 mm between pads (inline 1.27 mm pitch gave 0.22 mm); `tools/*.py` draw the same and `--check` accepts 0.45 mm between the legs of one TO-92; tracks of FIN and P0_6 near Q3 re-drawn by hand. **D2** back at x 2.2 as in the spec (the board had 2.6: body 0.25 mm from the screw head at (6.5, 9), now about 0.65 mm). DRC 0 error, 0 unconnected on both boards; no pad-to-pad gap under 0.3 mm. Not re-routed with Freerouting: tracks were edited in place. The "J12 / J9 courtyard" remark above is out of date: the DRC no longer reports it.
- **Interconnect silkscreen enlarged (2026-12-15, Vivien):** all texts are now 0.8 mm high, 0.15 mm stroke (PCBWay advises at least 0.8 / 0.15; they were 0.55 to 0.7). The J13 column names (P0_7 ... +5V) are turned 90 degrees, and the TB5 to TB8 legends lose "SIG/GND" (the pin order stays in the spec). These last two changes were made on the board file only, not in `place_interconnect.py`: **re-running that script loses them.** Finish chosen for PCBWay: lead-free HASL. DRC: 0 error, 0 silkscreen warning.
- **Fixes before the PCBWay order (2026-12-15, Vivien):** silkscreen strokes of both boards raised to 0.15 mm (carrier references were 0.12 mm); the JST XH drill stays 0.95 mm (JST's recommended value, not too tight); BLK stays driven directly by GPIO 10, so R4 / R8 / Q4 stay out and no solder jumper is added. Order sheet: `pcbway/commande.md`.

## Display RES on the XIAO, water level on I2C (2026-12-16, Vivien) - RES and flow Out applied in KiCad (checked 2026-12-17), water level on I2C superseded

*Applied in the spec (2026-12-16, phase 3) for the display RES (GPIO 43, now through R12) and the flow Out (GPIO 39); the water level on I2C and the GND on wires 15 / 16 were superseded by "Water level back to Trig / Echo" below.*

Nothing is regenerated for now: spec tables, placement and schematic images, scripts, KiCad boards, Gerbers and order files still show the former wiring.

- **Display RES** goes from GPIO 43 (D6) to J5 pin 4, on the carrier, **through R18 (1 kΩ in series, kept)**. AW9523 P1_0 becomes free.
- **Flow Out** moves from GPIO 43 to **GPIO 39 (D12)** (same R14 to R16 and C4, same ribbon wire 20): GPIO 43 is U0TXD, driven by the boot ROM log, which does not matter for RES (the firmware resets the display afterwards) and no longer opposes the sensor. Check the routing of the two tracks.
- **Water level** moves to the I2C bus, on the interconnect board (J10: 3V3P, GND, SDA, SCL to be laid out). The sensor module is still to choose and check.
- **Ribbon:** wires 15 (display RES) and 16 (water level) are freed and **tied to GND on both boards** (J12 and J20): GND is then pins 4, 5, 9, 11, 13, 15, 16, 19.
- **J13:** P1_0 joins the free pins: the header goes from 3 x 7 to 3 x 8 (3V3P / SIG / GND), the supply column staying last. To fit, start it one column (2.54 mm) further left, C9 being close on the right: to check with --check and on the KiCad board.

## Interconnect: dimmer on a JST XH 4-pin, two generic I2C ports (2026-12-16, Vivien) - applied in KiCad (checked 2026-12-17)

*Applied in the spec (2026-12-16, phase 3), in KiCad since step 2 with J9 as a PSS 254/4W right angle (not an XH 4-pin): dimmer J9 above TB1, J10 "I2C"; the second I2C port became J11 "LEVEL" (Trig / Echo).*

The rest of the placement should hardly change. Applies once the water level is on I2C (section above).

- **5 V input (TB1)** moves down.
- **Pump dimmer:** its own **JST XH 4-pin** just above TB1 (same pinout as J8: 3V3P, GND, SDA, SCL).
- **Two I2C ports**, straight 1 x 4 headers (**3V3P, SCL, SDA, GND**, see below): one at the present place of the dimmer strip (J8, left), the other at J10 (right). The silkscreen names them **I2C LVL** (J10, level sensor) and **I2C** (J8), no longer "dimmer" and "water level", nor I2C 1 / I2C 2. J10 loses its pulled-out pin (all 4 pins used).
- To check when placing: room between J20 and the lower left mounting hole (the XH 4-pin body is 12.4 x 5.75 mm, probably upright like TB1, since TB2 is close on the right); where C12 (100 nF, now next to J8) goes; label the dimmer plug, J11 (encoder, on the carrier) being the same XH 4-pin.

## I2C port pinout and names (2026-12-16, Vivien) - applied in KiCad (checked 2026-12-17)

*Applied in the spec (2026-12-16, phase 3) for J10 "I2C" (3V3P, SCL, SDA, GND); the "I2C LVL" port became J11 "LEVEL".*

- **J10 and J8: 3V3P, SCL, SDA, GND**, both the same. It is the order of the HC-SR04P pins (VCC, Trig, Echo, GND), so a straight cable fits. Confirmed by Vivien (2026-12-16): in I2C mode, Trig = SCL and Echo = SDA.
- **Silkscreen:** J10 = **I2C LVL**, J8 = **I2C**. Write the pin names next to both.
- **Dimmer JST XH 4-pin:** unchanged (3V3P, GND, SDA, SCL, the order of the dimmer module).

## TODO before soldering: measure the pressure divider resistors (2026-12-16, Vivien)

No 0.1 % resistors: keep the ordinary ones, **read R33, R34, R35 and R36 (R19, R20, R23, R24 before the renumbering) with the multimeter before soldering them** and enter the four values in the firmware.

- Same meter, same 20 k range, same session (only the ratios matter); do not touch both leads with the fingers. Keep track of which resistor goes where.
- Firmware: kS = R34 / (R33 + R34), kR = R36 / (R35 + R36), ratio = (ADS1115 A0 / kS) / (ADS1115 A1 / kR) (GPIO 1 / 2 before the ADS1115), pressure in bar = (ratio - 0.1) / 0.8 x 12.

## Remarks on the two boards before ordering (2026-12-16)

DRC and ERC passed at the review of 2026-12-15 (`reviews/review_kicad_2026-12-15.md`), but **do not order yet**.

- **Redo for the changes of 2026-12-16:** carrier: display RES on GPIO 43 through R18, flow Out on GPIO 39, J12 15 / 16 to GND. Interconnect: J20 15 / 16 to GND, J13 3 x 8 with P1_0, J10.
- **J10:** keep it as a spare I2C connector (3V3P, GND, SDA, SCL), used by an I2C level sensor or left free. The level sensor is not chosen. See also "dimmer on a JST XH 4-pin, two generic I2C ports" above (TB1, J8, J10).
- **J5 against the FPC adapter (X23):** the riskiest point, one screw goes through adapter and carrier, so J5 must fall exactly.
- **Print both boards at scale 1** and lay them out with the modules and the enclosure: the 3D fit and the keying of the ribbon are not checked.
- **Small defects of the review:** D1 (D2 before the renumbering) 0.65 mm from the screw head (0.75 wanted; 0.8 in the placement since 2026-12-16), J3 (J11 before) 0.35 mm from the edge (0.4 wanted), net classes missing from the KiCad projects.
- **Labels:** the ten JST XH 2-pin plugs are identical; label each plug and header (a mistake can short the 5 V).
- **Backlight:** Q4 stays out (decision of 2026-12-15, BLK on GPIO 10 directly). No schematic of the module found online (2026-12-16): before ordering, measure the current into BLK (multimeter in series between 3.3 V and BLK, module powered); a few mA at most confirms the on-board transistor.
- **Display data sheet** (`ER-TFTM1.28-1_Datasheet.pdf`, EastRising, same pin order and 32.4 mm active area as the module; added 2026-12-16): BLK is a control input (high = backlight on) and the back drawing shows a transistor beside it, so BLK direct on GPIO 10 is confirmed; the measure above is only a confirmation. Also: VCC 3.0 to 3.3 V (3.6 V max), 50 mA max, -20 to +70 °C, no fixed image for more than 2 hours.
- **DONE (2026-12-17, J5 is now J1, pin 1 at x 17.56 in `build_carrier.py`): J5 0.5 mm to the right (2026-12-16, Vivien: agreed, note only for now):** the printed template of the FPC adapter fits once its 2 x 4 header is 0.5 mm right of centre (top view, header at the back). J5 on the carrier still assumes a centred header: move it x 17.06 -> 17.56 (`kicad/carrier/place_carrier.py`, `tools/board_placement.py`), re-route, DRC, then redo `images/carrier_1to1.pdf` and `pcbway/`. (Asked before ordering the carrier.)

## DONE (2026-12-17): capacitor polarity on the silkscreen (2026-12-16, Vivien)

Mark + and - on the silkscreen of the capacitors, both boards: C1 (electrolytic), C6, C7, C13 (tantalum in `order_list.md`), and C5 (ceramic today, a tantalum would also fit). Names after the renumbering (before: C8, C10, C13 and C7). + towards the supply, - towards GND. Applied in the KiCad step 2: "+" on C1, C6, C7 (carrier), C13 and C17 (interconnect); C5 stays a ceramic, no mark.

## MAX31865 terminal blocks and right-angle JST XH (2026-12-16, Vivien) - applied in KiCad (checked 2026-12-17)

*Applied in the spec (2026-12-16, phase 3).*

- **MAX31865 module:** desolder its PT100 terminal blocks and fit one JST XH 2-pin right angle (S2B-XH-A) in the two middle holes (RTD+ / RTD-; legs spread 0.5 mm each, 2.5 against 3.5 mm pitch). 2-wire mode: before removing the blocks, check that the two solder jumpers join F+ to RTD+ and RTD- to F-.
- **Socket J6:** standard height (offcut of a FIS BL1 20 Z) instead of the low 3 mm one. Estimated top of the plug: 8.5 + 2.5 + 1.6 + 6.1 = 18.7 mm above the carrier for 19.4 available (estimates, measure). The standoff becomes about 11 mm instead of 3 mm. Check the room towards the front wall for the right-angle plug.
- **Interconnect board:** TB1 (5 V), TB5 to TB8 (ON/OFF, start, select, steam) and the dimmer JST XH 4-pin become **right angle** (S2B-XH-A / S4B-XH-A), opening towards the board edge. Change the footprints and check the room (the dimmer is the tightest, next to a mounting hole). TB2 to TB4, TB9, TB10 and J11 stay straight.

## J11 (encoder) right angle, under the display ribbon (2026-12-16, Vivien) - applied in KiCad (checked 2026-12-17)

*Applied in the spec (2026-12-16, phase 3), as J3 (new name). In KiCad since step 2: PSS 254/4W right angle, opening to the front (checked 2026-12-17).*

- **J11** becomes a **right-angle JST XH 4-pin (S4B-XH-A)**, mating face towards the front wall, moved left under the display ribbon and partly under the FPC adapter: centre x 15.0 (was 29.8), pins y 65.2 (was 71.1), so pin 1 at x 11.25 in `kicad/carrier/place_carrier.py` (was 26.05). Body about 12.4 x 11.5 x 6.1 mm, x 8.8 to 21.2, y 62.9 to 74.4.
- This replaces "J11 stays straight" in the section above. The MAX31865 does not move.
- Checked on a temporary copy of `tools/board_placement.py`: the only clearance flag is the overlap with the FPC adapter, wanted (adapter at 8.5 mm, connector 6.1 mm). The KiCad board has not been checked.
- **To do when applied:** footprint and position (`place_carrier.py`, `board_placement.py`, the "J11 ENCODER" legend), spec, images, re-route and DRC, `images/carrier_1to1.pdf`, `pcbway/`. Measure the room between the mated plug, the display ribbon and the front wall (the plug may have to reach into the front opening), and check the wire order (X10).

## ADS1115 on the interconnect board, board 100 x 70 mm (2026-12-16, Vivien) - applied in KiCad (checked 2026-12-17)

*Applied in the spec (2026-12-16, phase 3): U5, J6, R33 to R36, C9 / C10. In KiCad since step 2 (checked 2026-12-17).*

- **ADS1115 module** (Joy-it COM-KY053ADC, Reichelt, 18 x 28 mm) on the **interconnect board**, address 0x48 (ADDR to GND; no clash with AW9523 0x58 or dimmer 0x50), on the I2C already in the ribbon. Why: the ESP32 ADC is disturbed by the radio; no free 18 x 28 mm area on the carrier.
- **J9 (pressure sensor) moves to the interconnect board** with it. Power the ADS from **3V3P** (SDA / SCL are 3.3 V), so the **10 k / 12 k dividers stay** (inputs max VDD + 0.3 V), for the sensor and for the 5 V rail (two channels, ratio as today). R19, R20, R23, R24, C5, C6 leave the carrier with J9; GPIO 1 / 2 become free. Measure the four resistors before soldering (TODO above, now for the ADS inputs).
- **Board size: 100 x 70 mm** (was 86 x 78). Still within PCBWay's 100 x 100 mm first price (check the quote).
- **To do when applied:** `tools/interconnect_placement.py` and `place_interconnect.py` (8 mm less height: the rows must be rearranged; corner holes move), schematics of both boards, carrier placement (J9 and dividers removed, right wall opening for J9 no longer needed), re-route, DRC, images, spec, order list, `pcbway/`. Check that 100 x 70 fits in the machine (X12).

## Interconnect board layout, 100 x 70 mm (2026-12-16, Vivien) - applied in KiCad (checked 2026-12-17)

*Applied in the spec (2026-12-16, phase 3), as drawn in `tools/interconnect_placement.py`.*

- **J13 resistors:** on all its signal pins (proposed: 10 kΩ pull-up to 3V3P and 1 kΩ series, as on TB5 to TB8, so that each pin takes a dry contact).
- **TB2, TB3, TB4** (SSRs) shift to the right; **J3 and J4** (flows) go to their left; **J9** (pressure) goes left of J3.
- **J13** moves between R7 and R37 (Vivien). It keeps its three rows 3V3P / SIG / GND (2026-12-16); dry contact or powered sensor is chosen later, pin by pin (leave a pull-up unfitted if a pin does not want it).
- **J8** (dimmer) and **J10** (level, I2C) may be turned 90 degrees if it helps.
- References may be renumbered freely so that the numbering stays consistent.

## Water level back to Trig / Echo on GPIO 1 / 2, references without gaps (2026-12-16, Vivien) - drawn in the two placement images only

*Applied in the spec and the schematic image (2026-12-16, phase 3); KiCad keeps the old names.*

- **Water level:** HC-SR04P in normal mode, **Trig on GPIO 1 (D0), Echo on GPIO 2 (D1)**, freed by the ADS1115. Replaces "water level on the I2C bus" above. Echo must stay on a direct GPIO (pulse 150 µs to 25 ms timed to the µs; the AW9523 over I2C cannot time it); Trig could go on the expander but GPIO 1 / 2 are free anyway.
- **Ribbon wires 15 / 16 = TRIG / ECHO** (no longer GND); 1 kΩ in series on the carrier for each (new R13 / R14, next to D0 / D1). GND stays on 4, 5, 9, 11, 13, 19.
- **Interconnect ports:** "J10 I2C" (3V3P, SCL, SDA, GND) and "J11 LEVEL" (3V3P, TRIG, ECHO, GND: the sensor's own pin order), new names below.
- **References renumbered without gaps**, carrier first, then the interconnect board (C, D, J, Q, R; TB, U and TP unchanged). Spec, schematic image, enclosure view, KiCad and order list still use the old names:
  - Carrier: R9 > R4, R10 > R5, R11..R16 > R6..R11, R18 > R12, (new) R13 Trig, R14 Echo, R21 > R15, R22 > R16, R25 > R17, R26 > R18, R33 > R19, R34 > R20, R35 > R21; C7 > C5, C8 > C6, C10 > C7, C11 > C8; D2 > D1; J5 > J1, J6 > J2, J11 > J3, J12 > J4. R1 to R3, C1 to C4, U1 to U3 unchanged.
  - Interconnect: R5..R7 > R22..R24; controls (series, pull-up): ON/OFF R32, R31 > R25, R26; START R36, R27 > R27, R28; SELECT R37, R17 > R29, R30; STEAM R38, R28 > R31, R32; ADS dividers R19, R20, R23, R24 > R33..R36; spares R39..R50 > R37..R48; J13 resistors R51..R64 > R49..R62; C5 > C9, C6 > C10, C9 > C11 (C12, C13 unchanged); Q6 > Q4, Q7 > Q5; D3 > D2, D4 > D3; J20 > J5, J9 > J6, J3 > J7, J4 > J8, J21 (dimmer) > J9, J8 > J10, J10 > J11, J13 > J12, J14 > J13, J15 > J14, J16 > J15.
- **Level sensor from Reichelt (Vivien, 2026-12-16, drawn):** DEBO SEN ULTRA = Joy-it SEN-US01, a classic HC-SR04, **5 V only** (its data sheet), not the 3.3 V HC-SR04P. J11 "LEVEL" = **+5V**, TRIG, ECHO, GND; Echo (5 V) through **R63 10 kΩ in series and R64 18 kΩ to GND** (about 3.2 V) on the interconnect board, then ribbon wire 16, R14 and GPIO 2; Trig stays 3.3 V (enough for the HC-SR04). On the carrier, R13 / R14 moved right of R11, near J4 15 / 16.

## Level sensor Echo divider and Trig level, checked (2026-12-16)

- **Echo (R63 10 kΩ in series, R64 18 kΩ to GND):** 5 V x 18 / 28 = **3.21 V** at GPIO 2; with a 5 V rail at ±5 % and 1 % resistors, 3.03 to 3.40 V. ESP32-S3 at VDD 3.3 V (Espressif data sheet, DC characteristics): VIH min 0.75 x VDD = 2.48 V, VIL max 0.25 x VDD = 0.83 V, input max VDD + 0.3 = 3.6 V: **0.55 V of margin above VIH at the lowest, 0.2 V below the maximum at the highest**. Low level: 0 V through the divider. Current in R63 with Echo high: 5 / 28 k = **0.18 mA**. Source seen by the pin: 10 k // 18 k = 6.4 kΩ, plus R14 1 kΩ; with about 50 pF of ribbon and pin, time constant about 0.4 µs, small against the 1 µs timing wanted. Unplugged sensor: R64 holds GPIO 2 low (no floating input). GPIO 2 wrongly driven low: 3.2 V / 7.4 kΩ = 0.43 mA, harmless. **No figure changes.**
- **Trig at 3.3 V (GPIO 1 through R13 1 kΩ), after the Joy-it manual of 2024-04-15 (`datasheets/sensors/SEN-US01_Manual_2024-04-15.pdf`, given by Vivien):** the SEN-US01 sold now is an **HC-SR04P** (silkscreen "HC-SR04P", boards dated 2020 and 2021, RCWL-920x chip + LM324), with GPIO / UART / I2C / 1-Wire modes chosen by 10 kΩ resistors (2020: R4 / R5; 2021: R2 = M1, R3 = M2; none fitted = GPIO, the mode wanted). The manual wires it to a Raspberry Pi with **VCC on 3.3 V and Trig / Echo straight to the GPIOs**, no divider. At 5 V (micro:bit, Pico) it puts a **level translator (KY-051) on both Trig and Echo**, so Trig at 3.3 V with the module on 5 V is not shown to work. The 2017 data sheet (5 V only) is an older classic HC-SR04 version. No VIH figure in the manual.
- **Consequence, open (Vivien to decide):** J11 on +5 V with R63 / R64 still works for Echo (both versions), but Trig at 3.3 V on a 5 V module is unproven. With J11 on 3V3P instead (the manual's own wiring, HC-SR04P version only), Echo is 3.3 V and the divider must go (3.3 x 18 / 28 = 2.12 V, under VIH 2.48 V): R63 replaced by a wire link, R64 not fitted. Check the silkscreen of the module received (HC-SR04P or HC-SR04) and test it on the bench before soldering.
- **Placement:** R63 / R64 fit (`interconnect_placement.py --check`: CLEARANCES OK, nearest pads R63 / R64 0.58 mm).
- **Order list:** the resistor line was older than the J12 resistors, R13 / R14 and R63 / R64. Recounted on R1 to R64, the boards take 2 / 2 / 22 / 6 / 25 / 2 / 5 (33 Ω / 100 Ω / 1 k / 4.7 k / 10 k / 12 k / 18 k); ordered 2 / 2 / 23 / 6 / 26 / 2 / 5 (one spare 1 k and 10 k).

## Level sensor supply: both options on the board, JP1 (2026-12-16, Vivien)

The Joy-it manual of 2024 shows an HC-SR04P on 3.3 V, but Reichelt may still ship the older 5 V only HC-SR04: Vivien prefers to keep both options rather than bet on the version.
- **JP1**, 3-pad solder jumper (SolderJumper_3_Open, pads 1.0 x 1.5 mm, pitch 1.3 mm), below J11: pad 1 = +5V, pad 2 = J11 pin 1 (now named **VCC**), pad 3 = 3V3P.
- **Classic HC-SR04 (5 V):** bridge pads 1-2; fit R63 10 kΩ and R64 18 kΩ (Echo about 3.2 V).
- *(Superseded: see "Level sensor resistors" below.)* **HC-SR04P (3.3 V):** bridge pads 2-3; replace R63 by a wire link and leave R64 out (with R64 fitted, Echo would be 3.3 x 18 / 28 = 2.12 V, under VIH 2.48 V: no reading, no damage). The other wrong combination, 5 V with the link and no R64, sends 5 V to GPIO 2 through R14 1 kΩ (about 1.4 mA into the clamp diode): avoid it, check JP1 against R63 / R64 before powering.
- **C14, 100 nF** on J11 VCC to GND, right of JP1 (the burst of the sensor; 3V3P also feeds the AW9523, the ADS1115 and the dimmer).
- Trig stays 3.3 V from GPIO 1 in both cases (native at 3.3 V; at 5 V, test it on the bench, see the section above).
- Applied in `tools/interconnect_placement.py` (`--check`: CLEARANCES OK; the 0.3 mm gaps inside JP1 are exempted, they are meant to be bridged) and `docs/order_list.md` (Z5U 100N 6 > 7). Applied in the spec and the schematic image on 2026-12-16 (phase 3); not yet in KiCad.

## Level sensor resistors: the possible fittings (2026-12-16, Vivien)

**Retained: R63 (10 kΩ) is fitted in both cases, only R64 (18 kΩ) changes, no wire link.** This replaces the "R63 wire link"
of the section above. R63 is in series between J11 ECHO and ribbon wire 16, R64 goes from that node to GND; R14 (1 kΩ, on the
carrier) is in series before GPIO 2. ESP32-S3 input: VIH 2.48 V minimum, 3.6 V maximum.

| Module and JP1 | R63 | R64 | At GPIO 2 with Echo high | Verdict |
|---|---|---|---|---|
| HC-SR04 (5 V), pads 1-2 | 10 kΩ | 18 kΩ | about 3.2 V (3.03 to 3.40 V), source 6.4 kΩ + 1 kΩ, about 0.4 µs | **retained, 5 V** |
| HC-SR04P (3.3 V), pads 2-3 | 10 kΩ | not fitted | about 3.3 V through 11 kΩ, about 0.55 µs with 50 pF | **retained, 3.3 V** |
| HC-SR04P (3.3 V), pads 2-3 | wire link | not fitted | 3.3 V through 1 kΩ | works, dropped: a link to remember |
| HC-SR04P (3.3 V), pads 2-3 | 10 kΩ | 18 kΩ | 2.12 V, under VIH | no reading, no damage |
| HC-SR04 (5 V), pads 1-2 | 10 kΩ | not fitted | 5 V through 11 kΩ: about 0.13 mA into the clamp diode | wrong: the worst case left |
| HC-SR04 (5 V), pads 1-2 | wire link | not fitted or 18 kΩ | 5 V through 1 kΩ: about 1.4 mA into the clamp diode | wrong: cannot happen without a link |

- R63 not fitted and no link: ECHO is open, no reading (R64, if fitted, holds GPIO 2 low).
- Why one value for both: at 3.3 V the 10 kΩ drives a high impedance input, 0.55 µs does not disturb the measurement.
- Trig is 3.3 V from GPIO 1 through R13 in every case (no resistor to change); at 5 V, test it on the bench.
- Check JP1 against R64 before powering: pads 1-2 and R64 go together.

## Level sensor chosen: HC-SR04P from Funduino, 3.3 V (2026-12-16, Vivien)

- **HC-SR04P (RCWL-9610A), Funduino F25111295**, with the two Funduino mounts: sure to work on 3.3 V. The Reichelt HC-SR04
  (DEBO SEN ULTRA) is **not ordered**. This replaces the Reichelt choice of the sections above.
- Fitting: **JP1 pads 2-3 (3V3P), R63 10 kΩ, R64 left out**.
- The boards do not change: JP1 and the R64 footprint stay, so a 5 V sensor remains possible.

## Review of the two placements (2026-12-16): fixes applied

Review of `tools/board_placement.py` and `tools/interconnect_placement.py` (Vivien: fix everything). Applied in the two placement
scripts and images (e9e0a4a), then in `order_list.md` and `tools/enclosure_overview.py`. KiCad is not changed (list below).

- **XIAO pads:** the labels of the front castellations read D0, D1, D1, D2...: now D0 to D6 from the USB end.
- **D1 (1N5819) at its real size:** KiCad D_DO-41_SOD81_P7.62mm_Horizontal, pads 2.2 mm, body 2.7 mm across, centre x 2.1: pads
  1.0 mm from the edge, body 0.75 mm from it and 0.8 mm from the screw head at (6.5, 9).
- **J5 key notch** (ribbon header, interconnect board): drawn on the pin 1 side of the shroud (it was on the other side).
- **Polarised capacitors:** C6, C7 (carrier) and C13 (interconnect) drawn as tantalums, square pad = +, on the supply side (exact
  side to be confirmed at routing); "+" next to C1.
- **R63 always fitted** (10 kΩ in series with Echo), only R64 changes with JP1 (see "Level sensor resistors" above); silkscreen
  "5V: 1-2 + R64 / 3V3: 2-3, no R64" below JP1.
- **Front opening x 8.3 to 47** (was 9.5 to 43.5): J3 starts at x 8.8, the PT100 plug ends at x 46.4.
- **Post (51.5, 9)** (no screw, still under the board) in `--check`: C1 pad 0.23 mm from it with a post radius of 2.5 mm assumed.
  Reported, not failed: measure the post diameter (list below).
- `order_list.md`: new names; J3 right angle, so the encoder header is an XH4P ST90 (2 with J9) and the straight XH4P is gone;
  FIS BL1 20 Z 3 instead of 2 (the ADS1115 socket 1 x 10 was missing); ADS1115 spacer about 11 mm.
- `tools/enclosure_overview.py`: redrawn after the present placement (J4 centred, C1 right of J4, J3 right angle, MAX31865 on a
  standard socket, no right opening, new names, cover studs).

## To do in KiCad (2026-12-16, review; complete list on 2026-12-17) - DONE on 2026-12-17

**State (2026-12-17):** everything to do before KiCad is done and pushed (margins and spacing 6c7e0e4, J11 silkscreen a82d78e);
the list below is the whole of the KiCad step. **Every item is done (2026-12-17):** carrier and interconnect boards rebuilt,
`pcbway/` exported again for both boards (sections "KiCad step 2: carrier board" and "KiCad step 2: interconnect
board" below).

**Carrier: DONE on 2026-12-17** (section "KiCad step 2: carrier board" below): every carrier item of this list (renumbering and
wiring, U3, C5 / C6 / C1, J1 x 17.56, D1 x 2.1 in DO-41, J3 PSS 254/4W, net classes, polarised footprints, 0.8 mm silkscreen,
re-route, ERC, DRC, nets checked pad by pad, `images/carrier_1to1.pdf`).

**Interconnect and `pcbway/`: DONE on 2026-12-17** (section "KiCad step 2: interconnect board" below): every
interconnect item of this list, `images/interconnect_1to1.pdf`, Gerbers and order sheet of both boards.

KiCad still uses the names before the renumbering (J1 = J5 there, D1 = D2, J3 = J11, J4 = J12, C6 = C8, C7 = C10) and the wiring
before 2026-12-16. Positions are taken from `tools/board_placement.py` and `tools/interconnect_placement.py`.
- **Renumbering** (table in "Water level back to Trig / Echo") and every decision of 2026-12-16 / 17: display RES on GPIO 43
  through R12, flow Out on GPIO 39, Trig / Echo on GPIO 1 / 2 (R13 / R14, ribbon 15 / 16); interconnect 100 x 70 mm with U5
  (ADS1115) and its dividers, J6 to J8, J9 dimmer, J10 / J11, JP1, R63 / R64, C14, J12 3 x 10 with R49 to R62, R65 to R67,
  C15 / C16, C17 / C18, TB1 / TB5 to TB8 right angle.
- **U3 = LD1117V33**, TO-220 standing (TO-220-3_Vertical), **1 GND, 2 VOUT (3V3P), 3 VIN (+5V)**, drill 1.2 mm, at (47.2, 19.6),
  pin 1 towards the back, tab towards the right edge. The library symbol is the MCP1700's (1 GND, 2 VIN, 3 VOUT): replace it.
- **C5** 5.08 mm footprint at x 52.6, pads at y 17.06 and 22.14 (facing U3 pins 1 and 3); **C6** at x 56.1; **C1** (RAD FC 220/10)
  at (49.3, 4.5), then (49.8, 5.0) in KiCad (Vivien, 2026-12-17: clear of the J4 courtyard).
- **J1 x 17.06 -> 17.56** (`place_carrier.py`, `put("J5", ...)`), see "J5 0.5 mm to the right" above.
- **D1 x 2.1** (`place_carrier.py`, `put("D2", ...)`, today 2.2) with the real DO-41 footprint (pads 2.2 mm).
- **J3 and J9: PSS 254/4W right angle**: no KiCad footprint fits (no KK 254 right angle in the library, `PinHeader_1x04_Horizontal`
  has the wrong outline): own footprint, pads 1.8 mm, drill 1.0 mm, outline as in the scripts (body 3.05 to 11.25 mm in front of
  the pin row, pin tips 12.65 mm, 10.16 mm wide). **J10 / J11: PSS 254/4G** straight
  (`Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical`, drill 1.1 mm, outline 10.2 x 6.0 mm: check them).
- **Q1 to Q5: TO-92_Inline_Wide**, C B E from the back (symmetrical outline: an E-B-C part is soldered turned by 180 degrees).
- **U5 spacer hole: 5.2 x 5.2 mm rounded square**, corner radius 1.6 (Edge.Cuts cutout, not plated): +/- 1 mm in both directions
  (2026-12-17); 6 mm washer on each side. J10 at x 49.9, C13 at x 49.3, R65 at x 37.8.
- **R45 / R47:** value 470 Ω instead of 1 kΩ (footprint unchanged).
- **Margins and spacing of 2026-12-17** (section "More margin and an even spacing" below): new positions in both scripts.
- **Net classes:** +5V 0.6 mm and 3V3P 0.4 mm tracks (in the DSN too); `netclass_assignments` is empty in both `.kicad_pro`.
- **Polarised footprints** for C1, C6, C7 (carrier), C13, C17 (interconnect), + towards the supply, marked on the silkscreen.
- **Silkscreen at 0.8 mm, on the top face, under the parts:** the pin names of J5 (about 12 mm long) do not fit between the board
  edge and the shroud (8.5 mm); those of J4 would be hidden under the shroud; those of the XIAO (1.27 mm pitch) do not fit.
  Decide where to put them, for example in a table next to the connector.
- **J11 silkscreen** (2026-12-17, Vivien): pin names **VCC, TRIG D0, ECHO D1, GND**, D0 / D1 being the XIAO pin names of
  GPIO 1 / GPIO 2 (as in `tools/interconnect_placement.py`).
- **J12 A3 row:** its supply pin is +5 V, the others 3V3P (review point 26): make it stand out on the silkscreen (for example
  "+5V" next to the row and a line between the A3 and A2 rows, as drawn in orange in the script).
- Then re-route, ERC, DRC, check net by net the parts whose pin order matters (U3, Q1 to Q5, J3, J4 / J5, J9 to J12, diodes,
  tantalums, C1, C17), `images/carrier_1to1.pdf` (and the interconnect equivalent), `pcbway/`.

## To measure / check on the parts (2026-12-16, review; updated 2026-12-17)

None of these blocks the board order: the footprints keep margins for the parts not yet received (2026-12-17).
- **On arrival:** mated heights of the FIS BL1 20 Z socket (8 mm body on Fischer's drawing) and of the PFL 20 plug; ADS1115 size, pin row and holes (26.2 x 13.5 mm
  on Joy-it's drawing against the 28 x 18 reserved; row assumed 2.0 mm from the edge; module hole 2.7 mm against the 5.2 x 5.2 mm
  board hole), its own I2C pull-ups; PSS 254 /4W and /4G geometry; PN2222A pin order (diode mode); tantalum polarity and size; C5 disc
  size; C9 / C10 / C15 / C16 discs under U5 (lay them flat if needed).
- **ADS1115 I2C pull-ups (2026-12-17): not checked.** The photo of the Joy-it COM-KY053ADC shows 4 SMD resistors; their values
  and whether two of them pull SDA / SCL up are not given in the manual (`datasheets/modules/Joy-it_COM-KY053ADC_manual_2024-04-09.pdf`).
  Read the 4 resistors of the received module and measure SDA / SCL to 3V3P with the ribbon plugged (the carrier pull-ups in
  parallel: about 2.4 kOhm in total if the module has 10 kOhm, assumption).
- **Enclosure:** inside height 28 mm (confirmed 2026-12-17); diameter of the post at (51.5, 9) (C1's pad is 0.63 mm from it with 5 mm
  assumed, C1 at (49.8, 5.0)); diameter and position of the cover studs (they can be removed); height of the base / cover joint (wall openings).
- **Front opening** with the mated plugs (J3, PT100) and the display ribbon.
- **U4 / U5:** 1.0 mm apart in plan view (2026-12-17); the hex spacer is 5.8 mm across the corners, so J10 is about 1.0 mm from it.
- **Wire and terminals:** 0.25 mm² (AWG24) wire on hand; wire range of the Funduino terminals; wire size of the machine's switches.
- **Level sensor on arrival:** silkscreen HC-SR04P, GPIO mode (Trig / Echo, no mode resistor), bench test on 3.3 V.
- **Ribbon:** continuity pin 1 to pin 1, and no short between 3 and 4 from end to end (a plug crimped the wrong way round would join
  +5V to GND).
- **Crosstalk INT / TRIG / ECHO** (wires 14, 15, 16 side by side, no GND between them) with the ribbon at its final length.
  Firmware: ignore Echo during Trig; a spurious INT is harmless (the AW9523 is just read again).
- **Mark the identical JST plugs:** the ten XH 2-pin; J15 on 3.3 V against J6 to J8, J13 and J14 on 5 V; an encoder plug on J9
  puts SCL to GND.
- **LD1117V33:** tab (= 3V3P) clear of anything metallic; height of the standing part under the closed cover.

## Two ADC inputs on J12 (2026-12-16, Vivien)

- J12 becomes 3 x 10: at the top A3 (+5V / SIG / GND, divider R66 10 k / R67 12 k + C16 100 nF, 5 V -> 2.73 V), then A2
  (3V3P / SIG / GND, R65 1 k + C15 100 nF). ADS1115 A2 / A3 were free. The parts lie under the ADS1115 module.
- A 5 V sensor on the A2 row would damage the ADS1115: check the silkscreen ("A2 3V3") before plugging.
- **Done in KiCad (step 2, 2026-12-17).**

## J3, J9, J10 = PSS 254 (2026-12-16, Vivien)

- Later the same day: **J11 too** (PSS 254/4G). The HC-SR04P end of its cable needs a Dupont female plug (male pins on the sensor).
- PSS 254/4W (right angle) for J3 and J9, PSS 254/4G (straight) for J10, instead of JST XH 4-pin and the bare 1 x 4 strip:
  cheaper (about 1 EUR for the three links), keyed, friction lock, crimped with Vivien's pliers (from AWG24). Pin orders
  unchanged. Grove was priced too (about 3.40 EUR), kept in mind.
- Geometry from the drawing of the equivalent XKB X9254WR-04 (no PSS 254 drawing was readable): **measure the parts before
  ordering the boards**. J3 moved back to pin row y 59.5 (the header is longer than the XH one).
- **Done in KiCad (step 2, 2026-12-17):** KK 254 footprints (2.54 mm) for J3, J9, J10.

## U3 = LD1117V33 in TO-220, PN2222A = CDIL (2026-12-16, Vivien)

- **U3:** LD1117V33 (ST, TO-220, Reichelt 0.34 EUR, in stock) instead of the MCP1702-3302 (sold out, no usable TO-92 found).
  Same pin order 1 GND, 2 VOUT, 3 VIN, so the nets of the spec do not change. The tab is VOUT. Placement: (50.8, 19.6), pins in
  line along y, pin 1 towards the back, tab towards the right edge; clearances pass. Top about 25 mm above the floor (estimate):
  the legs can be bent to lean it towards -x.
- **Q1 to Q5:** CDIL PN 2222A CD kept; the schematic pinout changes to **C-B-E**. Its datasheet contradicts itself: measure one
  part before soldering.
- **Done in KiCad (step 2, 2026-12-17):** TO-220 vertical footprint and symbol with 1 GND, 2 VOUT, 3 VIN for U3; C-B-E for Q1 to Q5. The
  "MCP1702 pin order" section below is history for U3.

## MCP1702 pin order (2026-12-16): NOT the MCP1700's

- Microchip DS22008D (`datasheets/power/MCP1702-DS22008D.pdf`, given by Vivien), table 3-1, TO-92: **1 GND, 2 VOUT, 3 VIN**. The MCP1700 is
  1 GND, 2 VIN, 3 VOUT. "Same pin order", written when the MCP1702 replaced the MCP1700, was not checked and was wrong.
- Corrected in the spec and `order_list.md`: U3 pin 2 = 3V3P, pin 3 = +5 V. C5 stays the input capacitor, C6 the output one.
- **To do in KiCad, before any order:** the carrier library has the MCP1700 symbol (1 GND, 2 VIN, 3 VOUT): swap the nets of
  pads 2 and 3 of U3 and re-route. The boards and Gerbers made so far are wrong on this point, and so is the pinout line of
  `reviews/review_kicad_2026-12-15.md` (it was checked against the spec).
- To look at with the re-routing: C6 (output) now sits next to the VIN pad and C5 (input) on the far side of U3; swapping their
  places would put the input capacitor about 3 mm from VIN. Not changed in the placement. *2026-12-17:* C5 now sits on a
  5.08 mm footprint facing pins 1 (GND) and 3 (VIN), about 3.6 mm from them.

## 5 V input filter on the interconnect board (2026-12-16, Vivien)

- **Why:** the 5 V wires from the IRM-30-5ST to TB1 pass a few cm from the dimmer (triac phase cut on the inductive pump, fast
  edges every half period), and the interconnect board had no capacitor on its +5 V: C1 / C2 are on the carrier, 30 cm of ribbon
  away. The +5 V of this board feeds the SSR inputs, the sensors and the A1 reading of the rail (the pressure ratio).
- **C17 220 µF 10 V** (Reichelt RAD FC 220/10, 6.3 mm footprint) and **C18 100 nF** right of TB1. The bottom row of spares
  (J13 to J15, TB9, TB10 and their parts) moved 7 mm to the right to make room (Vivien allowed it). `--check`: CLEARANCES OK.
- **Wiring** (spec, Circuits): +5 V / GND pair twisted, kept away from the 230 V wires, crossing them at right angles, sleeved near
  the dimmer's terminals; the ribbon kept away from the dimmer too. Firmware: average the A0 / A1 readings.
- **Done in KiCad (step 2, 2026-12-17):** C17 / C18 and the moved row.

## Review of the order list and the two boards (2026-12-16)

Full table and status: `docs/reviews/review_2026-12-16.md`. The fixes that needed no choice were applied (spec, order list, scripts,
images); the measurements and the choices are listed there.

## Choices on the review of 2026-12-16 (2026-12-17, Vivien)

Points of `docs/reviews/review_2026-12-16.md`:
- **9, C1:** Panasonic FC (Reichelt RAD FC 220/10, 6.0 mm on the 6.3 mm footprint), the same part as C17; the FR-A is dropped.
- **17, XHP-3 housings:** Vivien has pre-crimped JST XH 3-pin leads, male and female: the order stays at 3 housings.
- **20, C5:** 5.08 mm footprint at x 47.2, pads facing U3 pin 1 (GND) and pin 3 (VIN); the legs are no longer bent. `--check`
  passes. The size of the disc is not checked.
- **27, TB9 / TB10:** R45 / R47 at 470 Ω (about 5.1 mA of base current, forced gain about 20 at 100 mA). AW9523B data sheet
  V1.1.1 read: P1 ports push-pull, typically 250 mV below VCC at 20 mA (3.6 V); 5 mA is a quarter of that test current. No
  maximum source current is given.
- **28, spares:** one more 100 nF, 4.7 kΩ, 12 kΩ, 18 kΩ (also R64 for a later 5 V level sensor), tantalum, S2B-XH-A and PSK
  housing, and 470 Ω x3 (2 + 1); 1 kΩ down to 22. About 0.90 EUR.
- **29, LD1117:** ST data sheet DocID2572 Rev 38 read (given by Vivien): pin order and tab confirmed, C_IN 100 nF and C_OUT
  10 µF minimum, no ESR range given: C6 stays a tantalum.

## C5 / U3 swapped, and margins for parts not yet received (2026-12-17, Vivien)

The boards are to be ordered before the components arrive. Applied in the two placement scripts (both `--check` pass):
- **U3 / C5 swapped, "to be sure"** (the 28 mm inside height leaves about 3 mm over a standing U3): U3 at x 47.2, not turned,
  C5 at x 52.6 (C6 at 56.1: 0.3 mm to the right for more room around the C5 disc). If U3 ever has to lie down, bend it towards the left over R17 to R21 (insulate with Kapton; the tab is 3V3P).
- **U3 drill 1.2 mm** (legs up to 0.88 x 0.70 mm, ST data sheet).
- **Q1 to Q5: in-line TO-92**, 2.54 mm pitch, C B E from the back, outline symmetrical: an E-B-C part is soldered turned by
  180 degrees. Q1 to Q3 now at y 36.0.
- **ADS1115 spacer: slot** 3.2 x 5.2 mm (+/- 1 mm front to back) instead of a round hole.
- **PSS 254/4G (J10, J11):** drill 1.1 mm, outline 10.2 x 6.0 mm; R63 / R64, JP1 and C14 moved by 0.1 to 0.15 mm.
- **PSS 254/4W (J3, J9):** pads and outline unchanged (the outline already reaches 12.65 mm); it may be 8.5 mm tall instead of
  6.5 mm, still under the FPC adapter (about 11 mm).
- **C1** 1 mm towards the back (y 4.5): 1.2 mm from the post (51.5, 9) assumed 5 mm across.
- Tantalums and C5: footprints unchanged.
- **KiCad (step 2):** use these footprints (TO-92_Inline_Wide, TO-220 with 1.2 mm drill, slot for the ADS spacer).

## More margin and an even spacing (noted 2026-12-17, Vivien; applied the same day)

- Before KiCad, give a little more room wherever it can be done without reorganising the boards.
- Example: on the interconnect board, spread the connectors and resistors evenly over the right-hand part (TB5 to TB8 and
  their resistor pairs, J12, C11).

**Applied** in the two placement scripts (both `--check` pass), the enclosure view and the spec. No part changes side or
neighbours, no name changes.
- **Interconnect, right-hand column:** TB6, TB5, TB8, TB7 at y 12.25, 27.4, 42.6, 57.75 (was 12.0, 25.8, 39.6, 53.4), each pair
  5.9 and 9.3 mm below the plug above it: the column fills the room between the two right spacer bases with the same gap,
  about 1.0 mm, between every two bodies and at both ends (was 0.5 to 0.75 mm, and 5.35 mm under TB7). R27 / R28 (start) at
  y 4.0 / 7.4 (was 4.6 / 7.6).
- **C11** (100 nF on P0_3, after R25: it can sit anywhere along that track) moved from the right of J12 to the left of TB6, at
  x 85.4, y 10.0 to 12.54; the room right of J12 is left to its row names (0.8 mm text in KiCad).
- **J12** 0.6 mm to the right (x 75.6 to 80.68): 1.6 mm from R24 instead of 1.0.
- **Under U5:** R66, R67, R33 to R36, R65 at a 3.0 mm pitch from x 19.9 (was 2.9 to 3.0); C16, C9, C10, C15 evenly spread
  (x 19.3, 25.65, 32.05, 38.4) and 0.4 mm lower (y 32.4). **U5 0.4 mm lower** (y 20.0 to 38.0): 1.0 mm from U4 instead of 0.62.
- **R63 / R64** at x 56.2 / 66.8 (was 56.5 / 66.5): pads 1.18 mm apart instead of 0.58.
- **Carrier:** C8 0.4 mm to the right (x 16.6 / 19.14: 1.0 mm from C7); R4 / R5 at y 37.0 / 40.6 (bodies 1.2 mm apart, was 0.6);
  upper resistor row at a 3.1 mm pitch from x 25.4 (bodies 0.7 mm apart, 0.75 mm from U3, 1.9 mm from the XIAO); C4 0.5 mm
  lower (y 31.9 to 34.44); lower row R6 to R14 at a 3.3 mm pitch from x 29.1 (bodies 0.9 mm apart, ends 4.6 mm from the edge);
  R19, R15, R16, R12 under the MAX31865 at a 3.3 mm pitch from y 47.0.
- **Left as they were:** the 14 resistors of J12 under U4 (2.9 mm pitch, bound by the module's width), the bottom spare row
  (bound by C17 and TB7), C1 (moving it towards J4 would bring it closer to the post at (51.5, 9)), D1 and J3 (screw heads).

## ADS1115 hole: play in both directions (2026-12-17, Vivien)

- The spacer hole was a slot (+/- 1 mm front to back only). It is now a **5.2 x 5.2 mm rounded square** (corner radius 1.6):
  the M2.5 screw can sit +/- 1 mm off front to back and left to right.
- It needs a **6 mm M2.5 washer on each side** (under the screw head and under the spacer): the head and the hex spacer
  (5 mm across flats) would otherwise go into the hole. At the very end of the play the washer bears on three sides only.
- Room made around it: J10 0.9 mm to the right (x 49.9), C13 0.3 mm (x 49.3), R65 0.1 mm (x 37.8). `--check` passes.
- **Socket height:** Fischer's drawing of the BL 120 G (sent by Vivien) gives a body of **8 mm** and pins of 3.3 mm (the
  11.3 mm of the Reichelt page includes the pins); the FIS BL1 20 Z is assumed to have the same body. Spacer under U5: 10 mm
  plus the 0.5 mm washer. MAX31865 about 10.5 mm over the carrier rather than 11.

## MAX31865 header: pins 2 and 3 were swapped (2026-12-17, found by Vivien)

- The spec (since 2026-11-22), the schematic image and KiCad had J2 = VIN, 3Vo, GND. Adafruit's board file (silkscreen texts) gives **VIN, GND, 3V3**, CLK, SDO, SDI, CS, RDY. As drawn, the module's 3.3 V output was on GND and the module had no ground.
- Fixed: J2 pin 2 = GND, pin 3 not connected. Never ordered. The owned module's silkscreen is still to be checked.

## KiCad step 2: carrier board (2026-12-17)

- **Built from one table:** `kicad/carrier/build_carrier.py` writes the schematic and the board (footprints, nets,
  placement from `tools/board_placement.py`, outline, holes, silkscreen, XIAO keep-out, net classes) from the nets of the spec;
  `place_carrier.py` (placement of 2026-12-15) is removed. Shared code and footprints in `kicad/lib/`: `kigen.py`,
  `coffee.pretty` (written by `make_footprints.py`: PSS 254/4W and /4G, TO-220 drill 1.2, C5 at 5.08 mm, tantalum 5.0 x 2.5 with
  "+", test pad), `check_board.py` (pad distances of the spec, drills), `template_pdf.py` (1:1 PDF with a 50 mm ruler).
- **Routing:** `route_carrier.py` (Freerouting 2.1.0; the net classes now come from the `.kicad_pro` into the DSN by themselves)
  then `import_routing.py` (own SES reader, GND pours, stitching vias; the fixed-coordinate J11 / GB fix is gone, isolated
  stitching vias are removed). Freerouting does not give the same result every run: re-run until the DRC is clean.
- **Results:** ERC 0, DRC 0 (schematic parity 0), `verify_nets.py` 72 pads OK (written from the spec independently of the build
  table), pads at least 0.63 mm apart (XIAO 0.47), 1.00 mm from the edge (D1), 1.21 mm from a screw head.
- **Choices (Vivien):** 8 mm from the corner post = to the walls (nothing moved); C1 moved to (49.8, 5.0) (clear of J4's
  courtyard; pad 0.63 mm from the post (51.5, 9) assumed 5 mm across); no board name, the coffee logo (14 mm) with "Rev 1.0" under
  it on the front tab (the same on the interconnect board); no "(module above)".
- **Silkscreen proposals applied:** J4 pin names on the back tab (one column per pin pair, odd row nearer the board); XIAO pin names
  written under the module across each half-hole; J1 / J2 / J3 names next to their pins. Ceramic and tantalum pads 1.5 mm (drill
  0.8) so that the 0.8 mm names fit between the pads.
- **XIAO checked** against Seeed's board file (`datasheets/xiao/XIAO_ESP32S3_Plus_kicad/`): 23 half-holes, position and signal. Seeed's SMD
  land pattern (OPL_Kicad_Library, `XIAO-ESP32-S3-Plus-SMD`) has 0.95 mm wide pads, 2.03 mm long (1.23 for the 9 Plus pins), 0.38 mm
  outside the module; ours are 0.8 x 2.0, 1.0 mm outside (room for the iron): kept, to check with the module on the 1:1 print.

## KiCad step 2: interconnect board (2026-12-17)

- **Built from one table, as the carrier:** `kicad/interconnect/build_interconnect.py` writes the schematic and the
  board (placement from `tools/interconnect_placement.py`, outline, holes H1 to H4 4.0 mm NPTH, U5 spacer cutout H5, silkscreen,
  logo, net classes); `place_interconnect.py` is gone. New footprints in `kicad/lib/coffee.pretty` (by `make_footprints.py`): AW9523
  sockets 2 x 1 x 11, ADS1115 socket 1 x 10, ADS1115 spacer hole (5.2 x 5.2 mm rounded square, R 1.6, Edge.Cuts), pin header 3 x 10.
- **Pin orders read at the source before building:** AW9523 from Adafruit's Eagle board file (`datasheets/aw9523/Adafruit_AW9523_PCB/`),
  **ADS1115 from the Joy-it manual** (`datasheets/modules/Joy-it_COM-KY053ADC_manual_2024-04-09.pdf`: VDD, GND, SCL, SDA, ADDR,
  ALRT, A0 to A3), level sensor from the SEN-US01 manual, dimmer from the DimmerLink README. `verify_nets.py` describes the source
  function of each pin and checks **135 pads** one by one.
- **Routing:** `route_interconnect.py` (Freerouting 2.1.0, `-mp 30`, single-threaded `-mt 1`; `-mp 100` ran for over 10 min)
  then `import_routing.py`. **Signal tracks 0.25 mm with 0.25 mm spacing** (0.3 / 0.3 left 24 connections unrouted): one track
  between two 2.54 mm pitch pins. +5V 0.6 mm, 3V3P 0.4 mm. Freerouting does not give the same result every run: it was re-run until
  the DRC was clean (several runs ended with 1 to 9 unrouted connections). A via keep-out under the JP1 legends stops vias from
  cutting the silkscreen.
- **Results:** ERC 0, DRC 0 (0 unconnected, schematic parity 0), `verify_nets.py` 135 pads OK, `kicad/lib/check_board.py` PAD
  CLEARANCES OK (the gaps inside JP1 are exempted: bridged on purpose).
- **Placement changes in KiCad (reported in the placement script, the spec and the image):** JP1 under the logo (60.3, 15.2), its
  rule on two lines under it ("5V: 1-2 + R64" / "3V3: 2-3, no R64", lowered by 0.3 mm to clear the footprint's arrow); logo
  14 mm at (58.6, 1.2) with "Rev 1.0" under it; TB5 to TB8 pin 1 (SIG) = bottom pad; J5 pin names in two columns left of the
  connector, one line per pin pair, "red wire = pin 1" above; J12 A3 row marked "+5V" / "A3 5V" with a line between A3 and A2.
- **Outputs:** `images/interconnect_1to1.pdf` (`kicad/lib/template_pdf.py`, print at 100 %); `pcbway/` for both boards
  (Gerbers, drills, zips) and `commande.md`, all written by `pcbway/export_pcbway.py`, which reads every value of the
  sheet in the KiCad files and the drill files (the smallest spacing by re-running the DRC with a rising minimum clearance). The
  0.25 mm tracks and spacing and the 0.6 / 0.3 mm vias are within PCBWay's rules (capability page read 2026-12-17, table in
  `commande.md`, which also holds the remarks to paste in the order form). Nothing ordered.

## R9 = 1 kΩ instead of 4.7 kΩ, flow Out pull-up (2026-12-21, Vivien) - to apply when soldering

- **Fit 1 kΩ at R9** (a spare; everything was already ordered). KiCad, the Gerbers and the order list keep 4.7 kΩ: value only, same footprint.
- **Why:** open collector output of the Digmesa: 3.11 V at GPIO 39 instead of 2.76 V, for a threshold of 2.48 V.
- **Rejected:** R10 = 4.7 kΩ (about 4 V at the GPIO with a push-pull sensor); 22 kΩ / 39 kΩ divider (parts not ordered). R6 stays
  4.7 kΩ. Details: `carrier_spec.md`, Circuits, flow sensors.
