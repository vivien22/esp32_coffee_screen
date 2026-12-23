# CLAUDE.md

Electronics for an espresso machine (Ascaso Steel Uno Pro; firmware in the separate repository `vivien22/coffee_screen`): a
**carrier board** with a Seeed **XIAO ESP32-S3 Plus**, in the machine's enclosure, and an **interconnect board** (100 x 70 mm,
AW9523 + ADS1115) in the machine, joined by a keyed 20-wire ribbon. Both boards and all the components are ordered
(stated by Vivien on 2026-12-23), not received yet. This repository holds the design documents. Branch `main` (the older ESP32-S3 Nano design ends at commit 6b4c49f in this history; its branch `old` was deleted on 2026-12-23).

## Layout
Everything about the boards is in `hardware/board/`. **The paths below, and those inside `hardware/board/`, are relative to `hardware/board/`.**

The root folders `app/`, `machine/`, `tools/` and `web/` are for the ESP32 firmware: `tools/board_test/` is a board test program served as a web page, the others are empty until the port of `coffee_screen` (the ESP32 becomes both the bridge and the machine controller).

## Read first
- `docs/decisions.md`: why each choice was made, and what was rejected. Do not reopen a declined option without a new reason.
  Its section "To measure / check on the parts" is the current list.
- `docs/carrier_spec.md`: the specification of both boards.
- `docs/test_plan.md`: multimeter test plan of the two boards (reception, assembly, first power-up, test page, machine).
  The English file is the reference; `docs/test_plan.fr.md` is its French version. `tools/render_test_plan.py` writes both `.html` pages: re-run it after any edit of a `.md`.
- `docs/order_list.md`: parts list (Reichelt, Funduino for a few parts); the lists under "Older lists" are history.
- Prevailing, in this order: `docs/decisions.md`, `tools/board_placement.py`, `tools/interconnect_placement.py`, then the spec,
  `docs/order_list.md`, `docs/enclosure_measurements.md`, `tools/board_schematic.py`, `tools/enclosure_overview.py`.

## Files
- `tools/board_placement.py`, `tools/interconnect_placement.py`, `tools/board_schematic.py`, `tools/enclosure_overview.py`:
  Python + Pillow (+ numpy) scripts that draw `images/board_placement.png`, `images/interconnect_placement.png`,
  `images/board_schematic.png` and `images/enclosure_overview.png`. Carrier coordinates in mm, origin at the back-left corner
  of the main body, y towards the front; interconnect origin at its top-left corner, y down. `--check` on the two placement
  scripts tests pads, bodies, screw heads / spacers and board edges (exit code 1 on a failure).
- `kicad/`: the KiCad 10 projects (both boards up to date) and their scripts; `pcbway/`: Gerbers and order sheet, written by
  `pcbway/export_pcbway.py`.
- `tools/fpc_adapter_diagram.py`: writes `images/fpc_adapter_dimensions.svg` (FPC adapter measurements).
- `hardware/display_mount/` (from the repository root): 3D-printed mount of the round screen; see its `README.md`.
- `tools/board_test/` (from the repository root): board test firmware (PlatformIO, web page); safety rules and times in its `README.md`.
- Python dependencies: Pillow and numpy for the drawing scripts; numpy and scikit-image for `display_mount.py`.
- `datasheets/`: data sheets by subject; `docs/reviews/`: past reviews.
- The scripts load `C:/Windows/Fonts/arial.ttf` / `arialbd.ttf`. On Linux, run a copy with the font path replaced (for example
  `/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf` / `-Bold.ttf`) and copy the PNG back to `images/`.

## Rules
- The user (Vivien) writes in French; the documents and scripts are in English.
- Start with `git fetch` and compare with `origin/main`: notes are sometimes added from cloud sessions.
- Any change must stay consistent across the spec, the scripts and the images: run both `--check`, regenerate the images and
  look at them before committing.
- After moving pads, check pad clearances (a gap under about 0.3 mm between two pads is a defect).
- Keep the line endings of each file (`git ls-files --eol`; some files are CRLF in the working copy, others LF).
- Do not invent a dimension or a pinout: mark as "not checked" what was not read in a data sheet (data sheets are in `hardware/board/datasheets/`).
- The boards were ordered from the files at git tag `ordered-2026-12`: do not run `build_*.py`, `route_*.py` (Freerouting never
  gives the same routing twice) or `pcbway/export_pcbway.py` (it rewrites the Gerbers and re-dates `commande.md`) unless
  Vivien asks for a board revision.
- Commit locally. **Push only when Vivien writes "pousse"**; an automatic message about unpushed commits is not an approval.
