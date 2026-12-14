# esp32_coffee_screen: electronics design

Carrier board that moves the espresso machine (firmware: [coffee_screen](https://github.com/vivien22/coffee_screen)) from an Arduino Nano to an **ESP32-S3 Nano (N16R8)**, inside the existing plastic enclosure.

> **Branch `xiao`:** first draft with a Seeed XIAO ESP32-S3 Plus and an Adafruit AW9523 expander, without the dimmer power switch, J8 on a Dupont strip of its own and the backlight dimmed by PWM on GPIO 10. Placement redone (2026-12-14): **ribbon through the back wall, display, encoder and PT100 through the front one, pressure cable through the right one**, USB-C through the left one; three screws, one of them shared with the FPC adapter; the images below show the branch. **Interconnect board (2026-12-10):** the AW9523, the SSR stages, the buttons, the dimmer and water level headers and the machine wiring (JST XH 2-pin connectors) move to a second board in the machine, joined to the carrier by a keyed 20-wire ribbon (J12); the 5 V supply comes through it, and so do the pulses of the two flow sensors (J3 / J4 on that board). Order list for the branch: top of `docs/order_farnell.md`.

Status: **working design, nothing has been manufactured.** Placement is to scale, but track routing still has to be done in a CAD tool.

## Overview

### Placement inside the enclosure (to scale, top view)
![Carrier board placement](images/board_placement.png)

### 3D view of the enclosure with the board and its cables
![Enclosure 3D view](images/enclosure_overview.png)

### Connection schematic
![Connection schematic](images/board_schematic.png)

### Interconnect board (branch xiao, to scale)
![Interconnect board placement](images/interconnect_placement.png)

## Contents
- `docs/carrier_spec.md`: full specification (dimensions, connectors, pin assignment, circuits, bill of materials, open points).
- `docs/decisions.md`: why each design choice was made, and what was considered and rejected.
- `docs/order_farnell.md`: parts list with Farnell order codes (quick-paste ready).
- `docs/AW9523B_datasheet_Awinic_V1.1.1.pdf` and `docs/Adafruit_AW9523_PCB/` (Eagle files, CC BY-SA 3.0, see `SOURCE.md`): the expander chip and its Adafruit breakout (branch xiao).
- `CLAUDE.md`: working notes for Claude Code sessions on this repository.
- `images/`: the three pictures above, all generated from the scripts in `tools/` (Python + Pillow + numpy; measurements are at the top of each file): `board_placement.py`, `enclosure_overview.py`, `board_schematic.py`, and on branch xiao `interconnect_placement.py`.

## Principles
- 58 x 68 mm board with two 42 x 7 mm tabs (cable side at the front, C1 / C2 / I2C pull-ups at the back), 82 mm long in all, in the plus-shaped free area of the 60 x 85 mm enclosure (8 x 8 mm corner posts), on four 3 mm standoffs (45 x 50 mm spacing), 25 mm usable depth.
- Through-hole parts only (no SMD soldering).
- ESP32-S3 (rotated 90 degrees, USB-C to the left) and MAX31865 module on sockets; FPC adapter board (remote display) on a 2 x 4 socket, its ribbon going straight to the front.
- SSRs are kept, driven by 2N2222A transistors from the external 5 V supply.
- Power: 5 V supply on two wires soldered to the PWR pads (JST SM 2-pin plug); no diode on the ESP32 5V pin: do not plug the USB while this supply is on. Connectors: J2 2 x 4 (3 SSRs), J7 3 x 4 right-angle (start, select and steam controls, encoder, HC-SR04P water level sensor), J8 1 x 4 (pump dimmer, I2C, 3.3 V that the ESP32 can cut to restart it), 3 x JST XH 3-pin (J3, J4 flow sensors In and Out; J9 pressure sensor, on the tab under J3).

## To confirm before manufacturing
See the end of `docs/carrier_spec.md`.
