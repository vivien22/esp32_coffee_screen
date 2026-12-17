# Enclosure measurements (2026-12-16)

Enclosure: black two-part plastic box (bottom shell with four corner posts, upper cover with four studs). Source: Vivien's
measurements and photo of the bottom shell seen from above. Values marked **measured** were taken by Vivien; values marked
**estimate** come from the drawing script or from a photo (about 1 mm).

## Dimensions

| Item | Value | Status |
|---|---|---|
| Total height, cover closed | 28 mm | measured (Vivien) |
| Corner posts (floor to top) | 4 mm | measured (Vivien) |
| Inside height, floor to cover | to measure: 28 mm minus the bottom and the cover, about 24 mm if each is about 2 mm | the former "24 mm above the posts (28 − 4)" took the outside height for the inside one (review 2026-12-16) |
| Interior, width x length | 60 x 85 mm | estimate (value used in `tools/board_placement.py`, not caliper-checked) |
| Corner posts | 4 posts, one per corner, about 8 x 8 mm footprint | estimate (drawing) |

## Upper cover studs

- Four studs, 3 mm long, hanging from the upper cover, placed in the middle of each side (not in the corners).
- Vivien confirmed (2026-12-16) that they are on the **upper cover**, not on the floor.
- **They can be removed if one is in the way** (Vivien, 2026-12-16): no part has to be moved for a stud.
- Tip height above the floor: inside height − 3 mm. **Not 25 mm** ("28 − 3" forgot the bottom and the cover): about **21 mm** if each is about 2 mm (not measured).

Approximate positions, in the carrier board coordinates used by `tools/board_placement.py` (origin at the back-left corner of
the carrier, x to the right, y to the front, mm):

| Stud | x | y | Status |
|---|---|---|---|
| back centre | 29 | 4.5 | estimate (photo, ±1 mm) |
| front centre | 29.7 | 64.5 | estimate (photo, ±1 mm) |
| left middle | 10 | 34 | estimate (photo, ±1 mm) |
| right middle | 48.4 | 34 | estimate (photo, ±1 mm) |

Against the tallest parts (estimates, review of 2026-12-16): with tips at about 21 mm, the back stud (29, 4.5) is about 2 mm above
the J4 plug and ribbon (17.6 to 19 mm; the IDC plug height is to measure), the front stud (29.7, 64.5) about 1 mm above the head of
the MAX31865 standoff screw (about 19.8 mm, at (32.54, 64.7)) and over the left edge of the module. U3 (about 25 mm) and the PT100
plug (about 24.3 mm) are under no stud but above an inside height of about 24 mm: measure the inside height first.

## Still to measure

- **Inside height, floor to cover** (and so the thickness of the bottom and of the cover): decides whether U3 can stand.
- Interior width and length (caliper, inside the walls, at the floor).
- Corner post diameter and hole diameter.
- Height of the inside ledge where the cover meets the bottom shell, if the cover sits on a ledge.
