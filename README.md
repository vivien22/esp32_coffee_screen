# esp32_coffee_screen: electronics design

Electronics that move the espresso machine (firmware: [coffee_screen](https://github.com/vivien22/coffee_screen)) from an Arduino
to a **Seeed XIAO ESP32-S3 Plus**. Two boards joined by a keyed 20-wire ribbon:
- the **carrier board** (58 x 68 mm plus two 42 x 7 mm tabs), in the existing plastic enclosure: the XIAO soldered flat, the
  MAX31865 (PT100) and the remote display's FPC adapter on sockets, the LD1117V33 3V3P regulator, the encoder plug;
- the **interconnect board** (100 x 70 mm), in the machine next to the SSRs, the switches, the dimmer and the 5 V supply: the
  AW9523 I2C expander, the ADS1115 ADC (pressure and 5 V rail), the SSR transistor stages, the button and ON/OFF parts, the
  JST XH connectors of the machine wiring, the dimmer, I2C and water level ports, spare inputs and outputs.

**Open the plans in the browser** (also from the GitHub app, which does not display HTML files):
- [**Plan de montage** (assembly plan, in French)](https://vivien22.github.io/esp32_coffee_screen/hardware/board/docs/plan_montage.fr.html)
- Test plan: [English](https://vivien22.github.io/esp32_coffee_screen/hardware/board/docs/test_plan.html), [French](https://vivien22.github.io/esp32_coffee_screen/hardware/board/docs/test_plan.fr.html)
- Bare board test plan: [English](https://vivien22.github.io/esp32_coffee_screen/hardware/board/docs/bare_board_test_plan.html), [French](https://vivien22.github.io/esp32_coffee_screen/hardware/board/docs/bare_board_test_plan.fr.html)

Status (2026-12-23): **both boards (PCBWay) and all the components are ordered (stated by Vivien on 2026-12-23), not received yet.** The two placements below are to scale and checked by
script; both boards were rebuilt in KiCad on 2026-12-17 (ERC 0, DRC 0, nets checked pad by pad) and their Gerbers are in
`hardware/board/pcbway/` with the order sheet `commande.md`. To check when the boards and parts arrive: the
list "To measure / check on the parts" in `docs/decisions.md`.

## Overview

### Carrier board in the enclosure (to scale, top view)
![Carrier board placement](hardware/board/images/board_placement.png)

### 3D view of the enclosure with the board and its cables
![Enclosure 3D view](hardware/board/images/enclosure_overview.png)

### Connection schematic
![Connection schematic](hardware/board/images/board_schematic.png)

### Interconnect board (to scale, top view)
![Interconnect board placement](hardware/board/images/interconnect_placement.png)

### KiCad boards (both 2026-12-17)
Renders of the KiCad boards (`hardware/board/kicad/carrier/`, `hardware/board/kicad/interconnect/`): schematic and board built by script
from one table each, placement from the two placement scripts, routing by Freerouting, two layers, GND pours. 1:1 paper templates:
`hardware/board/images/carrier_1to1.pdf`, `hardware/board/images/interconnect_1to1.pdf` (print at 100 %).

![Carrier board, top, with parts](hardware/board/kicad/carrier/pcb.png)
![Interconnect board, top](hardware/board/kicad/interconnect/pcb.png)

## Contents
Everything about the boards is in `hardware/board/`; paths inside its documents and scripts are relative to it.
The root folders `app/`, `machine/`, `tools/` and `web/` are for the ESP32 firmware: empty until the port of `coffee_screen` (the ESP32 becomes both the bridge and the machine controller).

| Folder | What is in it |
|---|---|
| `hardware/board/docs/` | `carrier_spec.md`: full specification of both boards (dimensions, connectors, pin assignment, circuits, bill of materials, points to confirm). `decisions.md`: why each design choice was made, what was rejected, and the current "To do in KiCad" and "To measure" lists. `test_plan.md`: multimeter test plan, from the bare boards to the first start in the machine (the reference; `test_plan.fr.md` is its French translation; `test_plan.html` / `test_plan.fr.html`, with checkboxes and fields, are written by `tools/render_test_plan.py`, to re-run after any edit of a `.md`). `bare_board_test_plan.md` (same four files): the test of the bare boards, to do first, before any component is soldered; its tables and pictures are written by `tools/bare_board_tables.py`. `order_list.md`: parts to order (Reichelt, Funduino for a few parts); older lists below it are history. `liste_quincaillerie.fr.md`: what to buy at a hardware store (screws, spacers, wire, consumables), in French only. `enclosure_measurements.md`: the enclosure. |
| `hardware/board/docs/reviews/` | Reviews of the KiCad boards (2026-12-15) and of the order list against the two boards (2026-12-16), with the status of each finding. |
| `hardware/board/datasheets/` | Data sheets by subject: `xiao/` (schematic and KiCad files), `aw9523/` (with the Adafruit Eagle files, CC BY-SA 3.0, see `SOURCE.md`), `display_gc9a01/`, `sensors/` (level sensor, PT100 converter, flow Out), `power/` (IRM-30 supply, LD1117 regulator), `modules/` (DimmerLink, ADS1115), `pump/`. `SOURCES.md`: where those added on 2026-12-29 come from. |
| `hardware/board/kicad/` | The KiCad 10 projects `carrier/` and `interconnect/` with their scripts, and the shared `lib/`. |
| `hardware/board/pcbway/` | Gerbers, drill files and the order sheet `commande.md` of both boards, all written by `export_pcbway.py` (boards ordered, not received yet); it also writes the two zips for the upload, which are not tracked. |
| `hardware/board/tools/` | Python + Pillow (+ numpy) scripts that draw the images: `board_placement.py`, `interconnect_placement.py` (both with `--check` for the clearances), `enclosure_overview.py`, `board_schematic.py`; `fpc_adapter_diagram.py` for the FPC adapter drawing; `bare_board_tables.py` (KiCad Python) and `render_test_plan.py` for the test plans. |
| `hardware/board/images/` | The drawings made by these scripts and the 1:1 paper templates. |
| `hardware/display_mount/` | Two 3D-printed parts that hold the round GC9A01 screen in the hole of the front panel, with the script that generates them and the print plate (`.3mf`). |
| `hardware/board/test/` | Board test program for the XIAO (PlatformIO): one web page to test the inputs, the outputs, the ADC and every module, with armed and timed outputs. Builds; not tried on a board yet. |
| `hardware/board/test_expander/` | Small optional program (PlatformIO) to test the AW9523 module alone on a breadboard, over the serial monitor. Builds; not tried on hardware yet. |

`CLAUDE.md`: working notes for Claude Code sessions on this repository.

## Principles
- Through-hole parts only, except the XIAO soldered flat by its castellations.
- The 5 V supply (Mean Well IRM-30-5ST) arrives on the interconnect board and reaches the carrier through the ribbon; 3V3P (U3)
  feeds the display, the MAX31865, the modules and the pull-ups.
- SSRs kept, driven by PN2222A stages on the interconnect board; pressure and 5 V rail read by the ADS1115 (the ESP32 ADC is
  disturbed by the radio).

## To check when the boards arrive
See `hardware/board/docs/decisions.md` ("To measure / check on the parts") and the end of `hardware/board/docs/carrier_spec.md`.
