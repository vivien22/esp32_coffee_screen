# Independent review of the two KiCad boards (2026-12-15, commit e71cceb)

> **Superseded on 2026-12-16:** U3 is now an LD1117V33 (TO-220), pins 1 GND, 2 VOUT, 3 VIN (`decisions.md`, "U3 = LD1117V33"). The U3 pinout below (1 GND, 2 VIN, 3 VOUT) was checked against the spec of that day and is wrong for the part ordered. Names below are those before the renumbering of 2026-12-16. Later review: `review_2026-12-16.md`.

Boards: `fabrication/kicad/carrier/` and `fabrication/kicad/interconnect/`. Method: kicad-cli (DRC with `--severity-all --all-track-errors`, ERC), pcbnew scripts on copies, `tools/*.py --check`, renders compared pixel by pixel. "Tool" = checked by a tool, "read" = only read.

## Result at e71cceb
- DRC: carrier 0 violation, interconnect 0 error (8 `lib_footprint_mismatch` on J10 / J13A-G, expected). 0 unconnected on both. ERC 0 on both. Parity warnings: MH1 to MH4 (extra footprints) and J10 pin 3 (key), expected. (tool)
- Pinouts match the spec: J12 = J20 on the 20 wires, J5, J6, J9, J11, U3 (1 GND, 2 VIN, 3 VOUT), D2 (cathode to the XIAO 5V pad), the 23 XIAO pads against Seeed's footprint. (tool)
- Positions of J9 (48.1, 7.26), J11 (29.8, 71.1) and the holes match spec, `tools/` and PCB. Nearest copper to the edge 1.15 mm, pads 1.45 mm. (tool)
- Routing: +5V 0.6 mm, 3V3P 0.4 mm (carrier), GND pours on both faces, 115 stitching vias, no isolated island, nothing on F.Cu under the XIAO. (tool)
- The four carrier PNG and the interconnect `pcb.png` were identical to a fresh render. (tool)
- J9 body and solder joints 0.1 mm from the post at (51.5, 9): acceptable, the post is plastic; trim the legs flush or file the post.

## Found and fixed on 2026-12-15 (commits 83c4341, b3ad343)
| Item | Problem | Fix |
|---|---|---|
| U3 (carrier) | square pad 1 only 0.23 mm from pad 2 (+5V) | pad 1 = 1.15 mm, gap 0.33 mm |
| Q1-Q3, Q6, Q7 (interconnect) | inline TO-92, pads 0.22 mm apart; `tools` drew another footprint | staggered TO-92, round 1.3 mm pads, gap 0.5 mm; FIN and P0_6 tracks near Q3 redrawn by hand |
| D2 (carrier) | PCB at x 2.6, spec at x 2.2; body 0.25 mm from the screw head (6.5, 9) | back at x 2.2 (about 0.65 mm) |
| Interconnect silkscreen | texts 0.55 to 0.7 mm | all 0.8 mm / 0.15 mm stroke |

## Still open
- **Net classes missing from the `.kicad_pro` files:** only "Default" at 0.2 mm. Real minimum clearance 0.227 mm (carrier) and 0.20 mm (interconnect), while `decisions.md` says 0.35 mm. Fabricable, but KiCad does not watch the widths or the wanted clearance. (tool)
- **JST XH model in `tools/`:** drawn symmetric (+-2.9 mm); the real body is offset (-2.4 / +3.55 mm around the pins). J11 is really 0.35 mm from the front tab edge (spec minimum 0.4), `tools` says 1.0 mm. (tool)
- **D2 body to the screw head:** about 0.65 mm, spec minimum 0.75 mm (the real DO-41 body is about 2.7 mm wide). (tool)
- U3 pad 3 / GND track on B.Cu: 0.25 mm, within the 0.2 mm project rule. (tool)
- Via DISP_DC at (10.59, 16.72) sits under the XIAO edge, before the keep-out (y 17.3); covered by mask. (tool)
- Tracks between the two rows of J12 (FIN, SDA, GND) pass about 0.27 mm from pads. (tool)
- Stale notes: the "J12 / J9 courtyard overlap" in `decisions.md` is gone; the first-draft banner and "Placement: not done" in `carrier_spec.md`. (read)
- R4, R8, Q4 still drawn by `tools/board_placement.py`, absent from the PCB (wanted). Decision before ordering: measure the BLK current of the display; if it needs the Q4 stage, add a solder jumper now. (read)
- `place_interconnect.py` does not reproduce the J13 rotated labels and the shortened TB legends (see `decisions.md`).
- Interconnect: no `pcb_bare*.png` / `pcb_bottom.png`; J10's 3D model shows 4 pins (pin 3 removed). Cosmetic.
- X23 not finished: x of the J5 pins against the hole, post diameter and thread depth, spacer and screw lengths. X24: enclosure openings to confirm before cutting. (read)

## Not verified
Real post diameter (4.8 mm taken from `tools/enclosure_overview.py`), real heights of the parts and of the IDC plug, 3D fit in the enclosure, keying of J20 against J12 with the real ribbon, the schematics by eye (nets, ERC and parity only), the interconnect placement part by part (only its `--check`), a fresh Freerouting run, Gerber export.
