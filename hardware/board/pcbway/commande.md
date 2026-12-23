# PCBWay order sheet (2026-12-17)

Written by `export_pcbway.py` (2026-12-17): every value of the board tables is read from the KiCad files
(`kicad/carrier/`, `kicad/interconnect/`) or counted in the drill files exported here. Do not edit the
tables by hand: re-run the script after any change to a board. **Both boards are ordered (stated by Vivien on 2026-12-23), not received yet.**

Two boards, **5 of each**, standard lead time, ordered separately (a second design in the same order costs about 5 $ more, see
`docs/carrier_spec.md`).

## Order choices (not in the KiCad files; `docs/decisions.md`)
| PCBWay field | Value |
|---|---|
| Board type | Single pieces |
| Material | FR-4 |
| Copper weight | 1 oz (outer layers) |
| Surface finish | HASL, **lead-free** (chosen 2026-12-15) |
| Solder mask | Green |
| Silkscreen | White |
| Via process | Tenting: vias **covered with solder mask** |
| Outline | One single piece, closed contour on Edge.Cuts, no V-cut, no panel |
| Quantity | 5 |
| Lead time | Standard |

## Board 1: carrier (`kicad/carrier/carrier.kicad_pcb`)
| Field | Value |
|---|---|
| Size (bounding rectangle of Edge.Cuts) | **58 x 82 mm** |
| Thickness (board setup) | 1.6 mm |
| Copper layers | 2 |
| Minimum hole size | **0.3 mm** |
| Minimum track width | **0.3 mm** (widths used: 0.3 mm x 398, 0.4 mm x 35, 0.6 mm x 33) |
| Minimum spacing (copper to copper) | **0.3 mm** (DRC clean at 0.3, 499 clearance violation(s) at 0.31) |
| Holes (drill files) | **262**: 258 plated + 4 non-plated |
| Plated holes by size | 0.3 mm x 152, 0.8 mm x 58, 1 mm x 43, 1.1 mm x 2, 1.2 mm x 3 |
| Non-plated holes | 2.7 mm x 4 |
| Vias | 152: 0.6 mm pad / 0.3 mm drill x 152 (annular ring 0.15 mm) |
| Inner cutouts (Edge.Cuts, routed, not plated) | none |
| Silkscreen texts (height / stroke) | 0.8 / 0.15 mm x 109; none on the back |
| Files | `carrier/` (carrier-B_Cu.gbl, carrier-B_Mask.gbs, carrier-B_Paste.gbp, carrier-B_Silkscreen.gbo, carrier-Edge_Cuts.gm1, carrier-F_Cu.gtl, carrier-F_Mask.gts, carrier-F_Paste.gtp, carrier-F_Silkscreen.gto, carrier-NPTH.drl, carrier-PTH.drl, carrier-job.gbrjob), `carrier.zip` |

Non-plated holes:
  - H1: 2.7 mm at (6.5, 16) (from the top-left corner of the outline)
  - H2: 2.7 mm at (6.5, 66) (from the top-left corner of the outline)
  - H3: 2.7 mm at (51.5, 66) (from the top-left corner of the outline)
  - H4: 2.7 mm at (32.54, 71.7) (from the top-left corner of the outline)

## Board 2: interconnect (`kicad/interconnect/interconnect.kicad_pcb`)
| Field | Value |
|---|---|
| Size (bounding rectangle of Edge.Cuts) | **100 x 70 mm** |
| Thickness (board setup) | 1.6 mm |
| Copper layers | 2 |
| Minimum hole size | **0.3 mm** |
| Minimum track width | **0.25 mm** (widths used: 0.25 mm x 725, 0.4 mm x 85, 0.6 mm x 67) |
| Minimum spacing (copper to copper) | **0.25 mm** (DRC clean at 0.25, 150 clearance violation(s) at 0.26) |
| Holes (drill files) | **427**: 423 plated + 4 non-plated |
| Plated holes by size | 0.3 mm x 160, 0.8 mm x 131, 0.95 mm x 18, 1 mm x 106, 1.1 mm x 8 |
| Non-plated holes | 4 mm x 4 |
| Vias | 160: 0.6 mm pad / 0.3 mm drill x 160 (annular ring 0.15 mm) |
| Inner cutouts (Edge.Cuts, routed, not plated) | H5 5.2 x 5.2 mm |
| Silkscreen texts (height / stroke) | 0.8 / 0.15 mm x 233, 1 / 0.15 mm x 1; none on the back |
| Files | `interconnect/` (interconnect-B_Cu.gbl, interconnect-B_Mask.gbs, interconnect-B_Paste.gbp, interconnect-B_Silkscreen.gbo, interconnect-Edge_Cuts.gm1, interconnect-F_Cu.gtl, interconnect-F_Mask.gts, interconnect-F_Paste.gtp, interconnect-F_Silkscreen.gto, interconnect-NPTH.drl, interconnect-PTH.drl, interconnect-job.gbrjob), `interconnect.zip` |

Non-plated holes:
  - H1: 4 mm at (4, 4) (from the top-left corner of the outline)
  - H2: 4 mm at (96, 4) (from the top-left corner of the outline)
  - H3: 4 mm at (4, 66) (from the top-left corner of the outline)
  - H4: 4 mm at (96, 66) (from the top-left corner of the outline)

## Remarks to paste in the order form
Carrier:

> The 4 mounting holes (2.7 mm) are non-plated: please keep them non-plated.

Interconnect:

> The 4 mounting holes (4 mm) are non-plated: please keep them non-plated. Besides the outer contour, Edge.Cuts holds one
> inner cutout, a 5.2 x 5.2 mm rounded square: please route it out (not plated).

## Checked against PCBWay's rules (2026-12-17)
Read on https://www.pcbway.com/capabilities.html (2-layer FR-4, 1 oz); read it again if the order comes much later.

| Item | Ours | PCBWay |
|---|---|---|
| Track / spacing | 0.25 / 0.25 mm (carrier 0.3 / 0.3) | standard 0.1 / 0.1 mm; advanced, normal process: 5 / 6 mil (0.13 / 0.15 mm) |
| Via drill | 0.3 mm | 0.15 mm (standard), 0.2 mm (advanced, normal) |
| Via annular ring | 0.15 mm | 0.15 mm (standard table), 5 mil = 0.13 mm (advanced, normal) |
| Silkscreen height / stroke | 0.8 / 0.15 mm | 0.8 / 0.15 mm (at the minimum) |
| Copper to board edge | at least 0.5 mm (DRC rule) | 0.25 mm (advanced, normal, CNC routed) |
| Inner cutout | 5.2 x 5.2 mm, corner radius 1.6 mm | non-plated slot at least 0.8 mm wide |

No fallback to 0.7 / 0.35 mm vias is needed. Some footprint outlines on the silkscreen are drawn 0.12 mm wide: the page gives
no minimum for lines, they may print faintly (cosmetic).

## Before ordering
1. Look at both zips in PCBWay's Gerber viewer (outline closed, cutout present, silkscreen readable). A local check of the
   zips on 2026-12-17 found closed outlines, the cutout present and a readable silkscreen.
2. **JST XH drills 0.95 mm** (posts 0.64 mm square): JST's recommended value, snug by design; say so if PCBWay asks.
