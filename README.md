# esp32_coffee_screen: electronics design

Electronics that move the espresso machine (firmware: [coffee_screen](https://github.com/vivien22/coffee_screen)) from an Arduino
to a **Seeed XIAO ESP32-S3 Plus**. Two boards joined by a keyed 20-wire ribbon:
- the **carrier board** (58 x 68 mm plus two 42 x 7 mm tabs), in the existing plastic enclosure: the XIAO soldered flat, the
  MAX31865 (PT100) and the remote display's FPC adapter on sockets, the LD1117V33 3V3P regulator, the encoder plug;
- the **interconnect board** (100 x 70 mm), in the machine next to the SSRs, the switches, the dimmer and the 5 V supply: the
  AW9523 I2C expander, the ADS1115 ADC (pressure and 5 V rail), the SSR transistor stages, the button and ON/OFF parts, the
  JST XH connectors of the machine wiring, the dimmer, I2C and water level ports, spare inputs and outputs.

Status (2026-12-17): **working design, nothing has been manufactured.** The two placements below are to scale and checked by
script; both boards were rebuilt in KiCad on 2026-12-17 (ERC 0, DRC 0, nets checked pad by pad) and their Gerbers are in
`fabrication/pcbway/` with the order sheet `commande.md`. **Not ordered yet:** see the points to confirm in `commande.md` and the
list "To measure / check on the parts" in `docs/decisions.md`.

## Overview

### Carrier board in the enclosure (to scale, top view)
![Carrier board placement](images/board_placement.png)

### 3D view of the enclosure with the board and its cables
![Enclosure 3D view](images/enclosure_overview.png)

### Connection schematic
![Connection schematic](images/board_schematic.png)

### Interconnect board (to scale, top view)
![Interconnect board placement](images/interconnect_placement.png)

### KiCad boards (both 2026-12-17)
Renders of the KiCad boards (`fabrication/kicad/carrier/`, `fabrication/kicad/interconnect/`): schematic and board built by script
from one table each, placement from the two placement scripts, routing by Freerouting, two layers, GND pours. 1:1 paper templates:
`images/carrier_1to1.pdf`, `images/interconnect_1to1.pdf` (print at 100 %).

![Carrier board, top, with parts](fabrication/kicad/carrier/pcb.png)
![Interconnect board, top](fabrication/kicad/interconnect/pcb.png)

## Contents
- `docs/carrier_spec.md`: full specification of both boards (dimensions, connectors, pin assignment, circuits, bill of
  materials, points to confirm).
- `docs/decisions.md`: why each design choice was made, what was rejected, and the current "To do in KiCad" and "To measure"
  lists.
- `docs/order_list.md`: parts to order (Reichelt, Funduino for a few parts); older lists below it are history.
- `docs/review_2026-12-16.md`: review of the order list against the two boards, with the status of each finding.
- `docs/enclosure_measurements.md`: the enclosure.
- `docs/`: data sheets (AW9523B, MCP1700 / MCP1702 as history, display, IRM-30, Digmesa,
  HC-SR04P manual, XIAO schematic and KiCad files) and the Adafruit AW9523 Eagle files (CC BY-SA 3.0, see `SOURCE.md`).
- `tools/`: Python + Pillow (+ numpy) scripts that draw the four images in `images/`: `board_placement.py`,
  `interconnect_placement.py` (both with `--check` for the clearances), `enclosure_overview.py`, `board_schematic.py`;
  `fpc_adapter_diagram.py` for the FPC adapter drawing.
- `fabrication/kicad/`: the KiCad 10 projects and their scripts (both boards up to date); `fabrication/pcbway/`: Gerbers, drill
  files, zips and the order sheet `commande.md` of both boards, all written by `export_pcbway.py` (nothing ordered).
- `CLAUDE.md`: working notes for Claude Code sessions on this repository.

## Principles
- Through-hole parts only, except the XIAO soldered flat by its castellations.
- The 5 V supply (Mean Well IRM-30-5ST) arrives on the interconnect board and reaches the carrier through the ribbon; 3V3P (U3)
  feeds the display, the MAX31865, the modules and the pull-ups.
- SSRs kept, driven by PN2222A stages on the interconnect board; pressure and 5 V rail read by the ADS1115 (the ESP32 ADC is
  disturbed by the radio).

## To confirm before manufacturing
See `docs/decisions.md` ("To do in KiCad", "To measure / check on the parts") and the end of `docs/carrier_spec.md`.
