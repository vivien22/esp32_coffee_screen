# -*- coding: utf-8 -*-
"""Pictures of docs/plan_montage.fr.md: which part to solder in which block, and the resistors by value.

    "C:/Program Files/KiCad/10.0/bin/python.exe" assembly_pictures.py

Writes images/assembly/*.png on top of kicad/*/pcb_bare.png. The boards are only read. Exit code 1 if a part of a board is in no
block, in two, or has another value in KiCad (R9 excepted). Then run render_test_plan.py (HTML page).
"""
import re
import sys

import pcbnew
from PIL import Image, ImageDraw, ImageFont

from bare_board_tables import MM, ROOT, Board

OUT = ROOT / "images" / "assembly"
RED, BLUE, GREEN, AMBER, PINK, CYAN = (255, 70, 70), (70, 170, 255), (90, 230, 90), (255, 190, 0), (255, 110, 255), (0, 235, 220)


def refs(text):
    """"R1-R3 C5" -> R1, R2, R3, C5"""
    out = []
    for word in text.split():
        m = re.fullmatch(r"([A-Z]+)(\d+)-[A-Z]+(\d+)", word)
        out += ["%s%d" % (m[1], n) for n in range(int(m[2]), int(m[3]) + 1)] if m else [word]
    return out


BLOCKS = {
    "interconnect": [("I1", RED, "JP1"), ("I2", BLUE, "R22-R36 R63"), ("I3", GREEN, "C9-C14 C18 Q1-Q3"),
                     ("I4", AMBER, "TB1-TB8 J6-J11"), ("I5", PINK, "U4 U5"), ("I6", CYAN, "J5 C17")],
    "carrier": [("P1", BLUE, "R1-R21 TP1-TP3"), ("P2", GREEN, "D1 C2-C6"), ("P3", AMBER, "J1-J3"),
                ("P4", CYAN, "J4 C1 U3"), ("P5", RED, "U1"), ("P6", PINK, "C7 C8")],
}
NOT_FITTED = {"interconnect": "R37-R62 R64-R67 C15 C16 Q4 Q5 D2 D3 TB9 TB10 J12-J15", "carrier": ""}
VALUES = {
    "interconnect": [("1 k", RED, "R25 R27 R29 R31"), ("10 k", BLUE, "R22-R24 R26 R28 R30 R32 R33 R35 R63"), ("12 k", GREEN, "R34 R36")],
    "carrier": [("1 k", RED, "R1-R5 R9 R12-R14"), ("4.7 k", AMBER, "R6 R15 R16"), ("10 k", BLUE, "R7 R10 R19"),
                ("18 k", GREEN, "R8 R11"), ("33", PINK, "R17 R18"), ("100", CYAN, "R20 R21")],
}


def picture(board, groups, crossed, path):
    im = Image.open(ROOT / "kicad" / board.name / "pcb_bare.png").convert("RGBA")
    box = im.getchannel("A").getbbox()
    im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("RGB").crop(box)
    im = Image.blend(im.convert("L").convert("RGB"), Image.new("RGB", im.size), 0.25)
    x0, y0, w, _ = board.box
    k = im.width / w
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 19)
    d = ImageDraw.Draw(im, "RGBA")
    parts = {f.GetReference(): f for f in board.pcb.GetFootprints()}

    def frame(ref):
        f = parts[ref]
        b = f.GetCourtyard(pcbnew.F_CrtYd).BBox()
        if not b.GetWidth():
            b = f.GetBoundingBox(False)
        (xa, ya), (xb, yb) = board.at(b.GetOrigin()), board.at(b.GetEnd())
        return [max(1, (xa - x0) * k + 3), max(1, (ya - y0) * k + 3), min(im.width - 2, (xb - x0) * k - 3), min(im.height - 2, (yb - y0) * k - 3)]

    for ref in crossed:
        r = frame(ref)
        d.rectangle(r, fill=(0, 0, 0, 130))
        d.line((r[0], r[1], r[2], r[3]), fill=(190, 190, 190), width=2)
        d.line((r[0], r[3], r[2], r[1]), fill=(190, 190, 190), width=2)
    for text, colour, names in groups:
        for ref in refs(names):
            r = frame(ref)
            d.rectangle(r, fill=(*colour, 60), outline=colour, width=4)
            tw = d.textlength(text, font=font) + 6
            cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
            if ref[0] == "R":                                     # on the body end, so that the reference stays readable
                cx, cy = (r[0] + r[2]) / 2 if r[3] - r[1] > r[2] - r[0] else r[2] - tw / 2, r[3] - 11 if r[3] - r[1] > r[2] - r[0] else cy
            else:
                cx, cy = r[0] + tw / 2, r[1] + 11
            d.rectangle((cx - tw / 2, cy - 11, cx + tw / 2, cy + 11), fill=colour)
            d.text((cx - tw / 2 + 3, cy - 11), text, fill=(0, 0, 0), font=font)
    im.quantize(96, dither=Image.Dither.NONE).save(path, optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    bad = False
    for name in BLOCKS:
        board = Board(name)
        used = [r for _, _, t in BLOCKS[name] for r in refs(t)] + refs(NOT_FITTED[name])
        real = {f.GetReference() for f in board.pcb.GetFootprints() if any(p.GetNetname() for p in f.Pads())}
        wrong = sorted((real ^ set(used)) | {r for r in used if used.count(r) > 1})
        fitted = {r for _, _, t in BLOCKS[name] for r in refs(t) if r[0] == "R"}
        wrong += sorted(fitted ^ {r for _, _, t in VALUES[name] for r in refs(t)})
        for text, _, names in VALUES[name]:
            for f in board.pcb.GetFootprints():
                if f.GetReference() in refs(names) and f.GetReference() != "R9" and f.GetValue() != text.replace(" ", ""):
                    wrong.append("%s is %s in KiCad" % (f.GetReference(), f.GetValue()))       # R9: 1 k on purpose, 4.7 k in KiCad
        if wrong:
            print("in no block, in two, or with another value:", name, wrong)
            bad = True
            continue
        picture(board, BLOCKS[name], refs(NOT_FITTED[name]), OUT / (name + "_blocks.png"))
        picture(board, VALUES[name], refs(NOT_FITTED[name]), OUT / (name + "_resistors.png"))
    sys.exit(bad)


if __name__ == "__main__":
    main()
