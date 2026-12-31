# CLAUDE.md

Electronics for an espresso machine (Ascaso Steel Uno Pro; firmware in the separate repository `vivien22/coffee_screen`): a
**carrier board** with a Seeed **XIAO ESP32-S3 Plus**, in the machine's enclosure, and an **interconnect board** (100 x 70 mm,
AW9523 + ADS1115) in the machine, joined by a keyed 20-wire ribbon. Both boards and all the components are ordered
(stated by Vivien on 2026-12-23), received (bare boards and components, stated by Vivien on 2026-12-31). This repository holds the design documents. Branch `main` (the older ESP32-S3 Nano design ends at commit 6b4c49f in this history; its branch `old` was deleted on 2026-12-23).

## Layout
Everything about the boards is in `hardware/board/`. **The paths below, and those inside `hardware/board/`, are relative to `hardware/board/`.**

The root folders `app/`, `machine/`, `tools/` and `web/` are for the ESP32 firmware: empty until the port of `coffee_screen` (the ESP32 becomes both the bridge and the machine controller).

## Read first
- `docs/decisions.md`: why each choice was made, and what was rejected. Do not reopen a declined option without a new reason.
  Its section "To measure / check on the parts" is the current list.
- `docs/carrier_spec.md`: the specification of both boards.
- `docs/test_plan.md`: multimeter test plan of the two boards (reception, assembly, first power-up, test page, machine).
  The English file is the reference; `docs/test_plan.fr.md` is its French version. `tools/render_test_plan.py` writes both `.html` pages: re-run it after any edit of a `.md`.
- `docs/bare_board_test_plan.md` (and `.fr.md`): test of the bare boards, before any component is soldered; replaces stage 1 of the plan above.
- `docs/plan_montage.fr.md`: assembly plan (soldering order, spare parts left out, J10 and J11 both fitted for the level sensor), in French only.
  Its steps start with an `M`; its pictures are written by `tools/assembly_pictures.py` (Python of KiCad 10), its page by `tools/render_test_plan.py`.
- `docs/order_list.md`: parts list (Reichelt, Funduino for a few parts); the lists under "Older lists" are history.
- `docs/liste_quincaillerie.fr.md`: hardware store list (screws, spacers, wire, consumables). Personal list, in French only on purpose.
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
- `test/`: board test firmware (PlatformIO, web page); safety rules and times in its `README.md`.
- `test_expander/`: small optional program, the AW9523 module alone on a breadboard (appendix of the bare board plan).
- `tools/bare_board_tables.py`: writes the tables between the `BEGIN` / `END` comments of the bare board plan (both languages) and
  `images/bare_board/`, from the `.kicad_pcb` files; `--check` compares only. Run it with the Python of KiCad 10.
- Python dependencies: Pillow and numpy for the drawing scripts; numpy and scikit-image for `display_mount.py`.
- `datasheets/`: data sheets by subject; `docs/reviews/`: past reviews.
- The scripts load `C:/Windows/Fonts/arial.ttf` / `arialbd.ttf`. On Linux, run a copy with the font path replaced (for example
  `/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf` / `-Bold.ttf`) and copy the PNG back to `images/`.

## Editing the test tools (set up on 2026-12-23)
Three pieces that must stay in step: the test firmware, its preview, and the test plan in two languages.
- **Firmware `hardware/board/test/`** (PlatformIO, `seeed_xiao_esp32s3` with 16 MB flash and PSRAM: the platform has no "Plus" board).
  One file per concern in `src/`: `pins.h` (the only pin table, directions fixed), `board_config.h` (divider values R33 to R36,
  PT100 reference, flow constants: enter the measured values here), `safety_core.*` (arming, hold / rest times, one SSR at a
  time: pure logic, no Arduino), `guard.*` and `i2c_task.*` (what switches everything off), one file per peripheral, `web.cpp`
  (routes and the JSON of `/state`), `page.h` (the whole page: HTML + JS, nothing external). `wifi_secrets.h` is local and ignored.
  Build: `%USERPROFILE%\.platformio\penv\Scripts\pio.exe run -d hardware/board/test` (never pipe its output through `head`).
  Host test of the safety logic: `sh hardware/board/test/host/run.sh` (needs a host g++).
- **Preview `hardware/board/test/host/preview.py`** (`--absent` = XIAO alone): serves the real `page.h` with a simulated board on
  http://127.0.0.1:8080/. It reads the page, limits, texts and pins from the sources, but the safety rules are written again in
  Python: **a rule changed in `safety_core.cpp`, or a key changed in the JSON of `web.cpp`, must be changed in `preview.py` too.**
  Look at a page change in the preview before flashing.
- **Test plan**: `hardware/board/docs/test_plan.md` is the reference; `test_plan.fr.md` must keep the same steps, numbers,
  designators, checkboxes and blanks (step numbers are the storage keys of the HTML pages, so renumbering loses saved values).
  After any edit of a `.md`: `python hardware/board/tools/render_test_plan.py` (needs the `markdown` package), and commit the
  two `.html` with it. Stage 5 of the plan uses the section names and labels of `page.h`, and expected values that depend on
  `board_config.h` (for example the PT100 reference in step 5.15): change them together.
- **Bare board plan** (`bare_board_test_plan.md`, `.fr.md`): same rules and same renderer. Its steps start with a `B`, so its saved
  values never meet those of the other plan. Its tables are generated: edit `tools/bare_board_tables.py`, not the tables, then run the renderer.
- Changing a safety time or limit touches four places: `safety_core.*`, `preview.py`, the firmware's `README.md`, and the
  plan (stage 5, both languages). Nothing here has run on hardware yet: see "Not verified" in the firmware's README.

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
