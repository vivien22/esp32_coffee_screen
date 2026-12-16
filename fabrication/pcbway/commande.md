# PCBWay order sheet (2026-12-15)

Two boards, **5 of each**, standard lead time, ordered separately (a second design in the same order costs about 5 $ more, see `docs/carrier_spec.md`). Values were read from the KiCad files (`fabrication/kicad/carrier/`, `fabrication/kicad/interconnect/`): drill files exported with `kicad-cli pcb export drill`, widths and sizes read with pcbnew, minimum clearance found by running the DRC at rising limits. Gerbers are not part of this sheet.

## Common to both boards
| PCBWay field | Value |
|---|---|
| Board type | Single pieces |
| Layers | 2 |
| Material | FR-4 |
| Thickness | 1.6 mm |
| Copper weight | 1 oz (outer layers) |
| Surface finish | HASL, **lead-free** (chosen 2026-12-15, `docs/decisions.md`) |
| Solder mask | Green |
| Silkscreen | White (texts 0.8 mm high / 0.15 mm stroke) |
| Via process | Tenting: vias **covered with solder mask** (vias are 0.6 / 0.3 mm) |
| Outline | One single piece, closed contour on Edge.Cuts, no V-cut, no panel |
| Quantity | 5 |
| Lead time | Standard |

## Board 1: carrier (`fabrication/kicad/carrier/carrier.kicad_pcb`)
| Field | Value |
|---|---|
| Size (bounding rectangle) | **58 x 82 mm** (outline with the back tab and the slot, so the real area is smaller) |
| Minimum hole size | **0.3 mm** (vias) |
| Minimum track width | **0.3 mm** (0.3 / 0.4 / 0.6 mm used; the project rule is 0.2 mm) |
| Minimum spacing (copper to copper) | **0.24 mm** (DRC clean at 0.24, one violation at 0.245) |
| Holes | **293**: 289 plated + 4 non-plated |
| Plated holes by size | 0.30 mm x 172 (vias), 0.70 x 3, 0.75 x 3, 0.80 x 66, 0.95 x 7, 1.00 x 36, 1.10 x 2 |
| Non-plated holes | 2.70 mm x 4 (MH1 to MH4) |
| Vias | 172, pad 0.6 mm / drill 0.3 mm (annular ring 0.15 mm), covered |
| Copper | GND pours on both faces |

## Board 2: interconnect (`fabrication/kicad/interconnect/interconnect.kicad_pcb`)
| Field | Value |
|---|---|
| Size (bounding rectangle) | **86 x 78 mm** (under 100 x 100 mm) |
| Minimum hole size | **0.3 mm** (vias) |
| Minimum track width | **0.3 mm** (0.3 / 0.6 mm used; the project rule is 0.2 mm) |
| Minimum spacing (copper to copper) | **0.20 mm** (DRC clean at 0.20, 57 violations at 0.21) |
| Holes | **185**: 181 plated + 4 non-plated |
| Plated holes by size | 0.30 mm x 5 (vias), 0.75 x 15, 0.80 x 56, 0.95 x 15, 1.00 x 90 |
| Non-plated holes | 4.00 mm x 4 (MH1 to MH4, in the corners) |
| Vias | 5, pad 0.6 mm / drill 0.3 mm (annular ring 0.15 mm), covered |
| Copper | GND pours on both faces |

## Points to confirm before ordering
1. **Mounting holes, non-plated.** Carrier: four 2.7 mm holes: MH1 (6.5, 9), MH2 (6.5, 59), MH3 (51.5, 59) are the three screws of the spec, MH4 (32.54, 64.7) is the MAX31865 standoff. Say in the remarks that they stay non-plated. The interconnect holes are 4.0 mm, not 2.7 mm. Coordinates in the spec frame (origin at the back-left corner of the main body).
2. **JST XH drills at 0.95 mm** (7 on the carrier, 15 on the interconnect): the value recommended by JST and used by KiCad's standard footprint (pads 1.7 x 1.95 or 1.8 x 1.8 mm), kept. The XH posts are 0.64 mm square, so the fit is snug by design; say so if PCBWay asks.
3. **Vias 0.6 / 0.3 mm** (annular ring 0.15 mm): the limit of PCBWay's standard process. Kept; if the quote or the engineering check complains, 0.7 / 0.35 mm is the fallback (it needs a re-route check on the carrier, where the spacing is already 0.24 mm).

Settled on 2026-12-15: silkscreen strokes raised to **0.15 mm** on both boards (48 and 65 texts, DRC unchanged), backlight stage R4 / R8 / Q4 left out (BLK is driven directly by GPIO 10, the display module has its own transistor), net classes in `.kicad_pro` not added (the drawn widths above are what counts).

Gerbers exported on 2026-12-15 (kicad-cli, Protel extensions, zones refilled): `carrier/` and `interconnect/` (9 layers: copper, mask, paste, silkscreen, Edge.Cuts, plus the PTH and NPTH drill files), zipped as `carrier.zip` and `interconnect.zip` for the upload. Still to do: check them in PCBWay's viewer. Re-export after any change to a board.
