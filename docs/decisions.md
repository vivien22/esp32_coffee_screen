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
- **J8 on a JST XH 4-pin of its own (2026-12-10, Vivien):** reopened for the reason above. Keyed, same family as J3 / J4 / J9, straight cable in the module's order; J2 keeps rows A and B only, so no housing can reach the dimmer supply. Rejected: a J8 pin order that cannot power an SSR input (it needs a crossed dimmer cable and only moves the problem).
- **Backlight dimmed by PWM (2026-12-10, Vivien wants to vary the brightness):** the AW9523 has no PWM output (its LED mode is a current sink for LEDs, not a logic signal for the module's BLK input). First drawn with BLK on GPIO 3 and the expander polled every 10 ms; Vivien wants to keep the AW9523 interrupt, and the XIAO Plus schematic (read 2026-12-10) shows that GPIO 10, named ADC_BAT, carries no divider and no capacitor: **BLK PWM on GPIO 10, INT on GPIO 3**. Rejected: the MAX31865 chip select on the expander (the AW9523 starts with its outputs at 0, so that CS would be active during a boot and the display traffic would reach the MAX31865); the display CS on the expander (far too slow for each SPI transfer).
