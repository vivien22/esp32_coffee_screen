# Enclosure measurements (2026-12-16)

Enclosure: black two-part plastic box (bottom shell with four corner posts, upper cover with four studs). Source: Vivien's
measurements and photo of the bottom shell seen from above. Values marked **measured** were taken by Vivien; values marked
**estimate** come from the drawing script or from a photo (about 1 mm).

## Dimensions

| Item | Value | Status |
|---|---|---|
| Total height, cover closed | 28 mm | measured (Vivien) |
| Corner posts (floor to top) | 4 mm | measured (Vivien) |
| Usable height above the posts | 24 mm (28 − 4) | derived from the two measures above |
| Interior, width x length | 60 x 85 mm | estimate (value used in `tools/board_placement.py`, not caliper-checked) |
| Corner posts | 4 posts, one per corner, about 8 x 8 mm footprint | estimate (drawing) |

## Upper cover studs

- Four studs, 3 mm long, hanging from the upper cover, placed in the middle of each side (not in the corners).
- Vivien confirmed (2026-12-16) that they are on the **upper cover**, not on the floor.
- Tip height above the floor: 28 − 3 = **25 mm** (derived).

Approximate positions, in the carrier board coordinates used by `tools/board_placement.py` (origin at the back-left corner of
the carrier, x to the right, y to the front, mm):

| Stud | x | y | Status |
|---|---|---|---|
| back centre | 29 | 4.5 | estimate (photo, ±1 mm) |
| front centre | 29.7 | 64.5 | estimate (photo, ±1 mm) |
| left middle | 10 | 34 | estimate (photo, ±1 mm) |
| right middle | 48.4 | 34 | estimate (photo, ±1 mm) |

Checked against the tallest parts (estimates): nothing under the studs reaches 25 mm. The highest part is the right-angle PT100
plug of the MAX31865 at about 24.3 mm, more than 13 mm away from the front centre stud.

## Still to measure

- Stud diameter and exact positions (caliper, from the back-left corner of the inside wall).
- Interior width and length (caliper, inside the walls, at the floor).
- Corner post diameter and hole diameter.
- Height of the inside ledge where the cover meets the bottom shell, if the cover sits on a ledge.
