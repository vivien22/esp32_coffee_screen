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
- **J7 is a 3 x 4 right-angle header**: row A start button + **steam** button (GPIO 41), row B encoder, row C spare I/O (+5 V, level-adapted IN 38 / OUT 39, GND).
- **J9** (pressure sensor, JST XH 3-pin) on the tab under J3, same pinout as J3 / J4: plugging a sensor into the wrong one of the three is harmless.
- **J8** (pump dimmer) stays the lowest row of the J2 strip. Moving it to its own keyed connector, or reordering its pins so that a misplugged J2 housing cannot switch an SSR on, was proposed and **declined**; the risk (J2 housing pushed one row too low) is handled by marking the housing.
- **Supply**: no longer on J2. Two wires soldered to the **PWR pads** (left end of the tab), ending in a **JST SM 2-pin** latching, polarised plug. J2 A1 / A2 are not connected.

## Power
- Supply 5.1 V, 2 A (measured). PWR → 1.1 A resettable fuse → +5 V rail (about 5.0 V).
- **D1 (reverse-protection 1N5819) removed**: the JST SM plug cannot be reversed, and the diode would bring the rail down to about 4.6 V, below the 5 V minimum of the USN-HS06PD flow sensor. Check the polarity of the plug once with a multimeter when crimping it.
- **D2 (1N5819) replaces the JP1 jumper** between the board rail and the ESP32 5V pin: the USB cable can be plugged with the machine on (no back-feed); with USB alone, the 5 V side (SSRs, sensors) stays off.
- 3.3 V from the ESP32 board regulator (SOT-23-5, not an AMS1117, about 500 mA): it feeds the display, MAX31865, dimmer logic, encoder and pull-ups. Its temperature in the hot machine is to be checked.
- SSRs usually fail closed: the machine's safety thermostat / thermal fuse stays in series with the boiler.

## Interfaces moved to 3.3 V (fewer level shifters)
- **Dimmer (RobotDyn DimmerLink, I2C) at 3.3 V**: no 2N7000 level shifter; 4.7 kΩ pull-ups (to VDIM since 2026-12-01, see "Dimmer power switch"). Ships in UART mode, to be switched to I2C once.
- **SCL on GPIO 42, not 48**: on this ESP32 board GPIO 48 drives the LED marked G48 (180 Ω), which would hold SCL low. SDA on GPIO 47 (VDD_SPI domain, 3.3 V on the N16R8).
- **Encoder (CJMCU-111) at 3.3 V**: its GA / GB pull-ups measured at 6.6 kΩ (two 3.3 kΩ); at 5 V with the former 4.7 k / 10 k divider the GPIO would only see about 2.3 V. GA / GB through 1 kΩ series only. The **0 Ω hack** (push resistor bridged) is done and required. No RC filter: the encoder library's interrupt routine wants every edge, bounces included.
- **MAX31865 at 3.3 V**: SDO is then 3.3 V, nothing to measure.
- Buttons: dry contacts, 10 kΩ pull-ups to 3.3 V on the board (the internal 45 kΩ is too weak near the pump wiring), debounced in firmware. Series resistors on the buttons and on I2C were judged not useful.

## Dimmer power switch (2026-12-01)
- **Asked by Vivien** ("coupe 5 V") after the DimmerLink hung several times on the Nano R4: it restarted only with its supply cut **and** its data wires unplugged. The firmware must be able to do the same without anybody touching the machine.
- **It cuts 3.3 V, not 5 V:** the dimmer stays at 3.3 V on this board (no level shifter); that decision is not reopened.
- **High side, one PNP (Q6) driven straight from GPIO 40**, low = on. The emitter is at 3.3 V like the GPIO, so no second transistor is needed. Off when the pin floats (R33) and also when the boot ROM drives GPIO 40 high (Espressif hardware design guidelines, read on 2026-12-01): an active-high switch could have switched the dimmer on at every boot. **GPIO 40 was the last free ordinary GPIO.**
- **The I2C pull-ups R24 / R25 moved from 3.3 V to VDIM** (same place on the board): otherwise they would keep feeding a module that is cut. During the cut the firmware also holds SDA and SCL at 0, which discharges VDIM.
- **R32 = 4.7 kΩ, not 1 kΩ** (the value of the SSR stages): in a simulation, 1 kΩ lets up to 0.66 A through at switch-on and the 3.3 V of the ESP32 can fall to about 2 V; with 4.7 kΩ it stays above 3.2 V (radio off). The rail of the ESP32 board and the module capacitors were assumed: check on the first board.
- **BC327-25, not BC327-40:** a higher gain limits the inrush and a short circuit less. **Not the PN2907A**, the PNP counterpart of the PN2222A with the same E-B-C pin order: Reichelt has no TO-92 version (2N2907A in a TO-18 metal can or in SMD only). Price to pay: the BC327 is C-B-E, hence the marks on the silkscreen.
- **Placed in the open strip between the ESP32 and the FPC adapter board**: no existing part moved; the pad-clearance check still gives 0.40 mm as the smallest gap, as before.
- **Rejected:** cutting the ground (low side: the data lines would still feed the module); a P-channel MOSFET (no common TO-92 type fully on at 3.3 V, and an abrupt switch-on, so more inrush); feeding the module straight from a GPIO (its current is not published); a relay (no room); the spare output OUT / GPIO 39 (a 5 V output, kept free); GPIO 48 (its LED would pull the base low during the boot: dimmer on by default).
- **Not added:** a large capacitor on VDIM (more inrush, slower discharge); series resistors on SDA / SCL (still declined, see above).

## Sensors
- **Pressure** (0.5 to 4.5 V, ratiometric, 0 to 12 bar): divider 10 k / 12 k to GPIO 1; the **5 V rail is measured on GPIO 2 with the same divider** and the firmware uses the ratio (pressure = (ratio − 0.1) / 0.8 x 12). C5 / C6 (100 nF) right next to GPIO 1 / 2. Pressure regulation below the OPV threshold is planned.
- **Flow In**: USN-HS06PD (12,000 pulses / l, 5 to 24 V, 8 bar max: low-pressure side only, between tank and pump).
- **Flow Out**: Digmesa Nano brass 1.2 mm (31,100 pulses / l, 100 °C, 20 bar), on the boiler side; its turbine counts both directions, so the firmware ignores its pulses while the pump is stopped.
- Flow input circuit: 4.7 kΩ pull-up to 5 V, 10 kΩ series, 22 kΩ to GND, 1 nF (works with push-pull, open-collector and internal pull-up outputs; the former 10 k / 4.7 k / 10 k values gave only 2.0 V with an open collector).
- Flow sensors counted by the ESP32-S3 **PCNT** hardware counter; the encoder stays on its interrupt library (its push shares the GA line).

## Display
- GC9A01 round display on a **20 cm** ribbon: 33 Ω series resistors on SCK / MOSI (R28, R29, display branch only), SPI clock started at 20 to 27 MHz. Display info read on a photo of the module (no data sheet).

## Wireless
- The scale (Timemore Dot, BLE) must be received through the steel body: test the RSSI with the board in place first. The ESP32 board has a **U.FL connector**: an external antenna (U.FL to SMA pigtail, 2.4 GHz antenna, 6.5 mm hole in the enclosure) can be added later without changing the carrier.

## Mechanics
- The MAX31865 keeps its PT100 screw terminal (removing it would have freed about 5 mm of height; declined). The resistors under the module must clear the terminal-block leads (trim them or use Kapton).

## Workflow
- Commits are made locally; **push only when Vivien writes "pousse"** (the stop-hook message about unpushed commits is not an approval).
- After any change: keep `docs/carrier_spec.md`, the three scripts in `tools/` and the images in `images/` consistent, and regenerate the images.
