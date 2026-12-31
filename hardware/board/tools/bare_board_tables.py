# -*- coding: utf-8 -*-
"""Writes the tables and the pictures of the bare board test plan from the two .kicad_pcb files (nothing is typed by hand).

    "C:/Program Files/KiCad/10.0/bin/python.exe" bare_board_tables.py          rewrites the tables and the pictures
    "C:/Program Files/KiCad/10.0/bin/python.exe" bare_board_tables.py --check  changes nothing, exit code 1 if a table is out of date

It fills the blocks <!-- BEGIN name --> ... <!-- END name --> of docs/bare_board_test_plan.md and .fr.md, and writes
images/bare_board/*.png on top of kicad/*/pcb_bare.png. Then run render_test_plan.py (HTML pages). The boards are only read.
Step numbers are the storage keys of the HTML pages: they follow the order of GROUPS below, so add a net at the end of its stage.
"""
import math
import pathlib
import re
import sys
from collections import defaultdict

import pcbnew
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMAGES = ROOT / "images" / "bare_board"
DOCS = {"en": ROOT / "docs" / "bare_board_test_plan.md", "fr": ROOT / "docs" / "bare_board_test_plan.fr.md"}
MM = pcbnew.ToMM

# origin of the board coordinates in the KiCad files (carrier: back-left corner of the main body; interconnect: top-left corner)
ORIGIN = {"carrier": (50.0, 60.0), "interconnect": (50.0, 50.0)}
BOARD = {"carrier": {"en": "carrier", "fr": "porteuse"}, "interconnect": {"en": "interconnect", "fr": "interconnexion"}}

# Rails, with the pad to hold for each
RAILS = {
    "carrier": [("GND", "TP3.1"), ("+5V", "TP1.1"), ("3V3P", "TP2.1"), ("3V3", "U1.12"), ("5V_XIAO", "U1.14")],
    "interconnect": [("GND", "TB1.2"), ("+5V", "TB1.1"), ("3V3P", "J9.1"), ("LVL_VCC", "J11.1")],
}

# Continuity: stage, board, [(name of the block and picture, nets in the order of the steps)]. "/main" = connectors, modules,
# transistors, test points; "/parts" = resistors, capacitors, diodes (big nets only).
GROUPS = [
    ("B4", "carrier", [
        ("carrier_power", ["+5V/main", "+5V/parts", "3V3P/main", "3V3P/parts", "GND/main", "GND/parts", "5V_XIAO", "3V3"]),
        ("carrier_ssr", ["PUMP", "PUMP_IO", "BOIL", "BOIL_IO", "VALV", "VALV_IO"]),
        ("carrier_i2c", ["SDA", "SDA_IO", "SCL", "SCL_IO", "INT"]),
        ("carrier_flow_level", ["FIN", "FIN_IO", "FOUT", "FOUT_IO", "TRIG", "TRIG_IO", "ECHO", "ECHO_IO"]),
        ("carrier_display", ["BLK", "LCD_CS", "DC", "RES", "RES_IO", "MOSI_LCD", "SCK_LCD"]),
        ("carrier_spi_encoder", ["MOSI", "SCK", "MISO", "MAX_CS", "GA", "GA_IO", "GB", "GB_IO"]),
    ]),
    ("B5", "interconnect", [
        ("interconnect_power", ["+5V/main", "+5V/parts", "3V3P/main", "3V3P/parts", "GND/main", "GND/parts"]),
        ("interconnect_ssr", ["PUMP", "BOIL", "VALV", "PUMP_SSR", "BOIL_SSR", "VALV_SSR"]),
        ("interconnect_i2c_level", ["SDA", "SCL", "INT", "TRIG", "ECHO", "ECHO_S", "LVL_VCC"]),
        ("interconnect_sensors", ["PRESS", "A0", "A1", "A2_IN", "A2", "A3_IN", "A3", "FIN", "FOUT"]),
        ("interconnect_controls", ["TB6_SIG", "P0_0", "TB7_SIG", "P0_1", "TB8_SIG", "P0_2", "TB5_SIG", "P0_3"]),
        ("interconnect_spare_in", ["J13_SIG", "P0_4", "J14_SIG", "P0_5", "J15_SIG", "P0_6"]),
        ("interconnect_spare_out", ["P1_1", "TB9_B", "TB9_OUT", "P1_2", "TB10_B", "TB10_OUT"]),
        ("interconnect_j12_a", ["J12_P0_7", "P0_7", "J12_P1_0", "P1_0", "J12_P1_3", "P1_3", "J12_P1_4", "P1_4"]),
        ("interconnect_j12_b", ["J12_P1_5", "P1_5", "J12_P1_6", "P1_6", "J12_P1_7", "P1_7"]),
    ]),
]
NEAR = 0.5            # mm: two nets closer than this (copper to copper, same face) are neighbours
LONG = 5.0            # mm: neighbours side by side over at least this length get their own step

COLOURS = [(255, 70, 70), (70, 170, 255), (90, 230, 90), (255, 190, 0), (255, 110, 255), (0, 235, 220), (255, 140, 60),
           (190, 160, 255), (240, 240, 120)]

TEXT = {
    "en": {"step": "Step", "net": "Net", "hold": "Hold one probe on", "then": "Touch with the other one (farthest first)",
           "ohm": "Ω", "board": "Board", "pair": "Rails", "probes": "Probes", "value": "Value", "side": "Side by side over",
           "gap": "Gap", "keep": "Keep one probe on", "sweep": "Pass the other one over",
           "pin": "Pin", "name": "Net on both boards", "ncar": "Next point on the carrier", "nint": "Next point on the interconnect",
           "holes": "Between", "in": "Jaws inside (nearest edges)", "out": "Jaws outside (farthest edges)",
           "centre": "Centre to centre", "hole": "Hole", "pos": "Position", "dia": "Diameter", "role": "Use",
           "drill": "Drill", "count": "Holes", "used": "Used by", "vias": "vias (covered with solder mask)", "nets": "nets",
           "row": "Pads", "neigh": "One probe on each of two neighbours", "edges": ("U1, back edge, from the left", "U1, front edge, from the left")},
    "fr": {"step": "Étape", "net": "Net", "hold": "Gardez une pointe sur", "then": "Touchez avec l'autre (la plus loin d'abord)",
           "ohm": "Ω", "board": "Carte", "pair": "Rails", "probes": "Pointes", "value": "Valeur", "side": "Côte à côte sur",
           "gap": "Écart", "keep": "Gardez une pointe sur", "sweep": "Promenez l'autre sur",
           "pin": "Broche", "name": "Net sur les deux cartes", "ncar": "Point suivant, porteuse", "nint": "Point suivant, interconnexion",
           "holes": "Entre", "in": "Becs intérieurs (bords les plus proches)", "out": "Becs extérieurs (bords les plus éloignés)",
           "centre": "Entraxe", "hole": "Trou", "pos": "Position", "dia": "Diamètre", "role": "Usage",
           "drill": "Perçage", "count": "Trous", "used": "Utilisé par", "vias": "vias (recouverts de vernis)", "nets": "nets",
           "row": "Pastilles", "neigh": "Une pointe sur chacune de deux voisines", "edges": ("U1, bord arrière, depuis la gauche", "U1, bord avant, depuis la gauche")},
}
HOLE_USE = {
    "carrier": {"H1": ("screw into the enclosure post", "vis dans le plot du boîtier"),
                "H2": ("long screw: FPC adapter, spacer, carrier, post", "vis longue : adaptateur FPC, entretoise, carte, plot"),
                "H3": ("screw into the enclosure post, under the MAX31865", "vis dans le plot du boîtier, sous le MAX31865"),
                "H4": ("nylon standoff of the MAX31865", "entretoise nylon du MAX31865")},
    "interconnect": {h: ("self-adhesive spacer AHS 4,8", "entretoise adhésive AHS 4,8") for h in ("H1", "H2", "H3", "H4")},
}
HOLE_PAIRS = {"carrier": ["H1 H2", "H2 H3", "H2 H4", "H3 H4"], "interconnect": ["H1 H2", "H3 H4", "H1 H3", "H2 H4"]}
SUMMARY = {
    "en": ["Board", "Copper layers", "Nets with two pads or more", "Nets tested end to end", "Pads touched", "Pads alone on their net"],
    "fr": ["Carte", "Couches de cuivre", "Nets de deux pastilles ou plus", "Nets testés de bout en bout", "Pastilles touchées",
           "Pastilles seules sur leur net"],
}


def natural(ref):
    m = re.match(r"([A-Z]+)(\d*)\.?(\d*)", ref)
    return (m[1], int(m[2] or 0), int(m[3] or 0))


def short(pad):
    return pad[:-2] if pad.startswith("TP") else pad


def rank(pad):
    ref = pad.split(".")[0]
    return 0 if ref[0] == "J" or ref[:2] in ("TB", "TP") else 1 if ref[0] == "U" else 2 if ref[0] == "Q" else 3


def is_part(pad):
    return pad[0] in "RCD"


def to_segment(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    n = vx * vx + vy * vy
    t = max(0, min(1, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / n)) if n else 0
    return math.hypot(p[0] - a[0] - t * vx, p[1] - a[1] - t * vy)


class Board:
    def __init__(self, name):
        self.name = name
        self.pcb = pcbnew.LoadBoard(str(ROOT / "kicad" / name / (name + ".kicad_pcb")))
        ox, oy = ORIGIN[name]
        self.at = lambda p: (MM(p.x) - ox, MM(p.y) - oy)
        self.pads, self.nets, self.items, self.holes = {}, defaultdict(list), [], {}
        self.drills = defaultdict(lambda: [0, set()])
        for f in self.pcb.GetFootprints():
            for d in f.Pads():
                drill = round(MM(d.GetDrillSize().x), 2)
                x, y = self.at(d.GetPosition())
                if drill and d.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                    self.holes[f.GetReference()] = (x, y, drill)
                if not d.GetNetname():
                    continue
                pad, net = "%s.%s" % (f.GetReference(), d.GetNumber()), d.GetNetname().lstrip("/")
                self.pads[pad] = (x, y, net)
                self.nets[net].append(pad)
                if drill:
                    self.drills[drill][0] += 1
                    self.drills[drill][1].add(f.GetReference())
                sx, sy = MM(d.GetSize().x), MM(d.GetSize().y)
                if d.GetOrientationDegrees() % 180:
                    sx, sy = sy, sx
                r = min(sx, sy) / 2
                e = max(sx, sy) / 2 - r
                a, b = ((x - e, y), (x + e, y)) if sx > sy else ((x, y - e), (x, y + e))
                for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                    if d.IsOnLayer(layer):
                        self.items.append((layer, net, a, b, r))
        self.vias = 0
        for t in self.pcb.GetTracks():
            a, b, net = self.at(t.GetStart()), self.at(t.GetEnd()), t.GetNetname().lstrip("/")
            if t.GetClass() == "PCB_VIA":
                self.vias += 1
                self.items += [(layer, net, a, a, MM(t.GetWidth(layer)) / 2) for layer in (pcbnew.F_Cu, pcbnew.B_Cu)]
            else:
                self.items.append((t.GetLayer(), net, a, b, MM(t.GetWidth()) / 2))
        self.joined = [n for n in self.nets if len(self.nets[n]) > 1]          # nets with something to test end to end
        box, w = self.pcb.GetBoardEdgesBoundingBox(), 0.1                      # KiCad counts the width of the outline
        self.box = (MM(box.GetX()) - ox + w / 2, MM(box.GetY()) - oy + w / 2, MM(box.GetWidth()) - w, MM(box.GetHeight()) - w)
        self.close = self.neighbours()

    def dist(self, a, b):
        return math.dist(self.pads[a][:2], self.pads[b][:2])

    def pos(self, pad):
        return "%s (%.1f, %.1f)" % (short(pad), *self.pads[pad][:2])

    def neighbours(self):
        """{(net, net): [smallest gap, length side by side under NEAR]}, tracks and pads of one face. The GND pours are not in it."""
        cell, grid = 2.0, defaultdict(list)
        for i, (layer, _, a, b, r) in enumerate(self.items):
            m = r + NEAR + 1.0
            for gx in range(int((min(a[0], b[0]) - m) // cell), int((max(a[0], b[0]) + m) // cell) + 1):
                for gy in range(int((min(a[1], b[1]) - m) // cell), int((max(a[1], b[1]) + m) // cell) + 1):
                    grid[layer, gx, gy].append(i)
        found = defaultdict(lambda: [9.0, 0.0])
        for layer, net, a, b, r in self.items:
            length = math.dist(a, b)
            n = max(1, int(length / 0.1))
            for s in range(n):
                p = [a[k] + (b[k] - a[k]) * (s + 0.5) / n for k in (0, 1)]
                best = {}
                for j in grid[layer, int(p[0] // cell), int(p[1] // cell)]:
                    _, other, c, d, r2 = self.items[j]
                    if other != net:
                        best[other] = min(best.get(other, 9), to_segment(p, c, d) - r - r2)
                for other, g in best.items():
                    if g < NEAR:
                        e = found[tuple(sorted((net, other)))]
                        e[0] = min(e[0], g)
                        e[1] += length / n / 2                                # each side walks along the other: half each
        return found


def entry(board, name):
    """The pad to hold and the others, farthest first."""
    net, _, half = name.partition("/")
    pads = board.nets[net]
    hold = dict(RAILS[board.name]).get(net)
    if not hold:
        a, b = max(((p, q) for p in pads for q in pads if p < q), key=lambda pq: board.dist(*pq))
        hold = min((a, b), key=lambda p: (rank(p), natural(p)))
    rest = [p for p in pads if p != hold]
    if half:
        rest = [p for p in rest if is_part(p) == (half == "parts")]
    return net, hold, sorted(rest, key=lambda p: -board.dist(hold, p))


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows])


def compact(pads):
    """U1.1, U1.2, U1.3, J4.6 -> **U1:** 1–3; J4.6"""
    by = defaultdict(list)
    for p in pads:
        ref, n = p.split(".")
        by[ref].append(int(n))
    single, out = [], []
    for ref, nums in by.items():
        nums.sort()
        if len(nums) == 1:
            single.append(short("%s.%d" % (ref, nums[0])))
            continue
        runs = []
        for n in nums:
            if runs and n == runs[-1][1] + 1:
                runs[-1][1] = n
            else:
                runs.append([n, n])
        texts = ["%d" % a if a == b else "%d, %d" % (a, b) if b == a + 1 else "%d–%d" % (a, b) for a, b in runs]
        out.append("**%s:** %s" % (ref, ", ".join(texts)))
    return "; ".join(out + ([", ".join(single)] if single else []))


def sweep(board, nets):
    """One pad per net, on as few parts as possible."""
    left, out = set(nets), []
    while left:
        by = defaultdict(dict)
        for net in sorted(left):
            for p in board.nets[net]:
                by[p.split(".")[0]].setdefault(net, p)
        ref = max(by, key=lambda r: (len(by[r]), -rank(r + ".1"), r))
        out += by[ref].values()
        left -= set(by[ref])
    return out


def build(boards):
    """{block name: {language: markdown}}, the pictures to draw, and the number of touches per stage."""
    out, pictures, touches = defaultdict(dict), [], None
    box = "[ ]"
    for lang, t in TEXT.items():
        k, touches = 0 if lang == "en" else 1, defaultdict(int)
        # ---- rails
        rows, n = [], 0
        for name, b in boards.items():
            rails = RAILS[name]
            for i, (net_a, a) in enumerate(rails):
                for net_b, p in rails[i + 1:]:
                    n += 1
                    rows.append([box, "B3.%d" % n, BOARD[name][lang], "%s – %s" % (b.pos(p), b.pos(a)), "%s / %s" % (net_b, net_a), ""])
        touches["B3"] = n
        out["rails"][lang] = table(["☐", t["step"], t["board"], t["probes"], t["pair"], t["value"]], rows)
        # ---- continuity
        for stage, name, groups in GROUPS:
            b, n, seen = boards[name], 0, set()
            for block, nets in groups:
                rows, drawn = [], []
                for item in nets:
                    n += 1
                    net, hold, rest = entry(b, item)
                    seen.update([hold] + rest)
                    listed = ", ".join(b.pos(p) for p in rest) if len(rest) <= 5 else \
                        b.pos(rest[0]) + ", " + ", ".join(short(p) for p in rest[1:])
                    rows.append([box, "%s.%d" % (stage, n), net, b.pos(hold), listed, ""])
                    drawn.append(("%s.%d" % (stage, n), hold, rest))
                    touches[stage] += len(rest)
                out[block][lang] = table(["☐", t["step"], t["net"], t["hold"], t["then"], t["ohm"]], rows)
                if lang == "en":
                    pictures.append((block, name, drawn))
            missing = {p for m in b.joined for p in b.nets[m]} ^ seen
            assert not missing, (name, missing)
        # ---- isolation
        n = 0
        for name, b in boards.items():
            rails, rows = dict(RAILS[name]), []
            for net in ("GND", "+5V", "3V3P"):
                others = [o for o in b.nets if o not in rails]
                if net != "GND":
                    others = [o for o in others if b.close.get(tuple(sorted((net, o))), [9])[0] < NEAR]
                n += 1
                s = sweep(b, others)
                touches["B6"] += len(s)
                rows.append([box, "B6.%d" % n, "%s = %s" % (b.pos(rails[net]), net), "%s (%d %s)" % (compact(s), len(s), t["nets"]), ""])
            out[name + "_sweep"][lang] = table(["☐", t["step"], t["keep"], t["sweep"], t["value"]], rows)
            close = sorted(((key, v) for key, v in b.close.items() if v[1] >= LONG and not set(key) & set(rails)), key=lambda e: -e[1][1])
            rows = []
            for (x, y), (gap, length) in close:
                n += 1
                p, q = min(((p, q) for p in b.nets[x] for q in b.nets[y]), key=lambda pq: (sum(map(rank, pq)) > 3, b.dist(*pq)))
                touches["B6"] += 1
                rows.append([box, "B6.%d" % n, "%s / %s" % (x, y), "%s – %s" % (b.pos(p), b.pos(q)), "%.2f mm" % gap, "%.0f mm" % length, ""])
            out[name + "_close"][lang] = table(["☐", t["step"], "Nets", t["probes"], t["gap"], t["side"], t["value"]], rows)
        # ---- pads side by side in one row (pairs with a rail are in B3 and in the sweeps above)
        rows = []
        xiao = sorted((p for p in boards["carrier"].pads if p.startswith("U1.")), key=lambda p: boards["carrier"].pads[p])
        for k_, back in ((0, True), (1, False)):
            chain = [p.split(".")[1] for p in xiao if (boards["carrier"].pads[p][1] < 25) == back]
            n += 1
            touches["B6"] += len(chain) - 1
            rows.append([box, "B6.%d" % n, BOARD["carrier"][lang], t["edges"][k_], " – ".join(chain), "0.47 mm", ""])
        for name, ref in (("carrier", "J4"), ("interconnect", "J5"), ("interconnect", "U4"), ("interconnect", "U5")):
            b = boards[name]
            mine = sorted((p for p in b.pads if p.startswith(ref + ".") and b.pads[p][2] not in ("GND", "+5V", "3V3P")), key=natural)
            pairs = ["%s–%s" % (p.split(".")[1], q.split(".")[1]) for i, p in enumerate(mine) for q in mine[i + 1:] if b.dist(p, q) < 2.6]
            n += 1
            touches["B6"] += len(pairs)
            rows.append([box, "B6.%d" % n, BOARD[name][lang], ref, ", ".join(pairs), "0.84 mm", ""])
        out["fine_pitch"][lang] = table(["☐", t["step"], t["board"], t["row"], t["neigh"], t["gap"], t["value"]], rows)
        # ---- ribbon
        rows = []
        for pin in range(1, 21):
            net, near = boards["carrier"].pads["J4.%d" % pin][2], []
            for name, ref in (("carrier", "J4"), ("interconnect", "J5")):
                b, pad = boards[name], "%s.%d" % (ref, pin)
                assert b.pads[pad][2] == net, (pad, net)
                others = [p for p in b.nets[net] if not p.startswith(ref + ".")]
                near.append(b.pos(dict(RAILS[name]).get(net) or min(others, key=lambda p: (rank(p), b.dist(pad, p)))))
            rows.append([str(pin), net] + near)
        out["ribbon"][lang] = table([t["pin"], t["name"], t["ncar"], t["nint"]], rows)
        # ---- mechanics
        for name, b in boards.items():
            cut = table([t["hole"], t["pos"], t["dia"], t["role"]],
                        [[h, "(%g, %g)" % (round(x, 2), round(y, 2)), "%.1f mm" % d, HOLE_USE[name][h][k]]
                         for h, (x, y, d) in sorted(b.holes.items())])
            rows = []
            for pair in HOLE_PAIRS[name]:
                (xa, ya, da), (xb, yb, db) = (b.holes[h] for h in pair.split())
                d = math.hypot(xa - xb, ya - yb)
                rows.append([pair.replace(" ", " – "), "%.2f" % d, "%.2f" % (d - (da + db) / 2), "%.2f" % (d + (da + db) / 2), "____"])
            out[name + "_holes"][lang] = cut + "\n\n" + table([t["holes"], t["centre"], t["in"], t["out"], t["value"] + " (mm)"], rows)
            if lang == "en":
                pictures.append((name + "_mechanical", name, None))
        rows = []
        for name, b in boards.items():
            rows.append([BOARD[name][lang], "0.3 mm", str(b.vias), t["vias"]])
            for d, (count, refs) in sorted(b.drills.items()):
                kinds = defaultdict(list)
                for r in sorted(refs, key=natural):
                    kinds[natural(r)[0]].append(r)
                rows.append([BOARD[name][lang], "%g mm" % d, str(count), ", ".join(", ".join(v) for v in kinds.values())])
        out["drills"][lang] = table([t["board"], t["drill"], t["count"], t["used"]], rows)
        # ---- summary
        rows = []
        for name, b in boards.items():
            alone = sorted((short(p[0]) for p in b.nets.values() if len(p) == 1), key=natural)
            rows.append([BOARD[name][lang], str(b.pcb.GetCopperLayerCount()), str(len(b.joined)), str(len(b.joined)),
                         "%d / %d" % (sum(len(b.nets[m]) for m in b.joined), len(b.pads)), ", ".join(alone)])
        out["coverage"][lang] = table(SUMMARY[lang], rows)
    return out, pictures, dict(touches)


def draw(boards, pictures):
    IMAGES.mkdir(parents=True, exist_ok=True)
    font, base = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 19), {}
    for name, b in boards.items():
        im = Image.open(ROOT / "kicad" / name / "pcb_bare.png").convert("RGBA")
        box = im.getchannel("A").getbbox()                                            # the board on its transparent background
        im = Image.alpha_composite(Image.new("RGBA", im.size, "white"), im).convert("RGB")
        x0, y0, w, h = b.box
        k = (box[2] - box[0]) / w
        assert abs((box[3] - box[1]) / h - k) < 0.05, "render and outline disagree"
        base[name] = (im.crop(box), k, x0, y0)
    for block, name, rows in pictures:
        im, k, x0, y0 = base[name]
        b, labels = boards[name], []
        im = Image.blend(im.convert("L").convert("RGB"), Image.new("RGB", im.size, (0, 0, 0)), 0.25 if rows else 0.0)
        d = ImageDraw.Draw(im)

        def spot(pad):
            return (b.pads[pad][0] - x0) * k, (b.pads[pad][1] - y0) * k

        def ring(c, r, colour):
            d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=colour, width=5)
        if rows is None:
            for h, (x, y, dia) in b.holes.items():
                c, r = ((x - x0) * k, (y - y0) * k), dia / 2 * k + 6
                ring(c, r, COLOURS[0])
                labels.append((*c, "%s  %.1f mm" % (h, dia), COLOURS[0], r))
        else:
            for n, (_, hold, rest) in enumerate(rows):
                if len(rest) <= 5:
                    for p in rest:
                        d.line((*spot(hold), *spot(p)), fill=(0, 0, 0), width=6)
                        d.line((*spot(hold), *spot(p)), fill=COLOURS[n % len(COLOURS)], width=3)
            r = 1.05 * k
            for n, (step, hold, rest) in enumerate(rows):
                colour = COLOURS[n % len(COLOURS)]
                for p in rest:
                    ring(spot(p), r, colour)
                again = n and rows[n - 1][1] == hold                               # second half of a big net
                if not again:
                    c = spot(hold)
                    ring(c, r, colour)
                    d.ellipse((c[0] - r / 3, c[1] - r / 3, c[0] + r / 3, c[1] + r / 3), fill=colour)
                labels += [(*spot(p), step, colour, r) for p in ([] if again else [hold]) + rest[:1]]
        placed = []
        for cx, cy, text, colour, r in labels:
            w = d.textlength(text, font=font) + 8
            for dx, dy in ((r + 2, -r - 20), (-r - w - 2, -r - 20), (r + 2, r - 2), (-r - w - 2, r - 2), (-w / 2, -r - 46),
                           (-w / 2, r + 24), (r + 30, -12), (-r - w - 30, -12), (-w / 2, -r - 70), (-w / 2, r + 48)):
                q = (max(0, min(im.width - w, cx + dx)), max(0, min(im.height - 24, cy + dy)))
                if all(q[0] > o[0] + o[2] or q[0] + w < o[0] or abs(q[1] - o[1]) > 23 for o in placed):
                    break
            placed.append((*q, w))
            d.rectangle((q[0], q[1], q[0] + w, q[1] + 22), fill=colour)
            d.text((q[0] + 4, q[1]), text, fill=(0, 0, 0), font=font)
        im.quantize(96, dither=Image.Dither.NONE).save(IMAGES / (block + ".png"), optimize=True)


def main():
    check = "--check" in sys.argv
    boards = {name: Board(name) for name in ORIGIN}
    blocks, pictures, touches = build(boards)
    stale = []
    for lang, path in DOCS.items():
        text = old = path.read_text(encoding="utf-8")
        for name, by in blocks.items():
            mark = re.compile(r"(<!-- BEGIN %s -->\n).*?(<!-- END %s -->)" % (name, name), re.S)
            if len(mark.findall(text)) != 1:
                sys.exit("%s: block %s must be there once" % (path.name, name))
            text = mark.sub(lambda m: m[1] + "\n" + by[lang] + "\n\n" + m[2], text)
        for step in re.findall(r"^\| \[x\] \| (B\d+\.\d+) \|", old, re.M):              # keep the steps already ticked
            text = text.replace("| [ ] | %s |" % step, "| [x] | %s |" % step)
        if text != old:
            stale.append(path.name)
            if not check:
                path.write_text(text, encoding="utf-8", newline="\n")
    if not check:
        draw(boards, pictures)
    for name, b in boards.items():
        print("%s: %d nets with two pads or more, all tested; %d pads; outline %s" %
              (name, len(b.joined), len(b.pads), [round(v, 2) for v in b.box]))
    print("touches per stage:", touches)
    print("out of date:" if check else "rewritten:", ", ".join(stale) or "nothing")
    sys.exit(1 if check and stale else 0)


if __name__ == "__main__":
    main()
