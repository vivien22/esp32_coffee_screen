# Enclosure measurements (2026-12-16)

Enclosure: black two-part plastic box (bottom shell with four corner posts, upper cover with four studs). Source: Vivien's
measurements and photo of the bottom shell seen from above. Values marked **measured** were taken by Vivien; values marked
**estimate** come from the drawing script or from a photo (about 1 mm).

## Dimensions

| Item | Value | Status |
|---|---|---|
| Inside height, floor to cover | 28 mm | measured (Vivien; confirmed on 2026-12-17: the 28 mm are inside, not overall) |
| Interior, width x length | 60 x 85 mm | estimate (value used in `tools/board_placement.py`, not caliper-checked) |
| Corner posts | 4 posts, one per corner, about 8 x 8 mm footprint | estimate (drawing) |

## Upper cover studs

- Four studs, 3 mm long, hanging from the upper cover, placed in the middle of each side (not in the corners).
- Vivien confirmed (2026-12-16) that they are on the **upper cover**, not on the floor.
- **They can be removed if one is in the way** (Vivien, 2026-12-16): no part has to be moved for a stud.
- Tip height above the floor: 28 − 3 = **25 mm**.

Approximate positions, in the carrier board coordinates used by `tools/board_placement.py` (origin at the back-left corner of
the carrier, x to the right, y to the front, mm):

| Stud | x | y | Status |
|---|---|---|---|
| back centre | 29 | 4.5 | estimate (photo, ±1 mm) |
| front centre | 29.7 | 64.5 | estimate (photo, ±1 mm) |
| left middle | 10 | 34 | estimate (photo, ±1 mm) |
| right middle | 48.4 | 34 | estimate (photo, ±1 mm) |

Against the tallest parts (estimates): with tips at 25 mm, the back stud (29, 4.5) is about 6 mm above the J4 plug and ribbon
(17.6 to 19 mm; the IDC plug height is to measure) and the front stud (29.7, 64.5) about 5 mm above the head of the MAX31865
standoff screw (about 19.8 mm, at (32.54, 64.7)). U3 (about 25 mm) and the PT100 plug (about 24.3 mm) are under no stud and keep
about 3 mm under the cover.

## Still to measure

- Interior width and length (caliper, inside the walls, at the floor).
- Corner post diameter and hole diameter.
- Height of the inside ledge where the cover meets the bottom shell, if the cover sits on a ledge.
