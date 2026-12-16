# -*- coding: utf-8 -*-
"""Places the footprints of carrier.kicad_pcb as in tools/board_placement.py (placement of 2026-12-14 / 15) and draws the outline
(58 x 68 mm body + two 42 x 7 mm tabs), the three mounting holes and the legends.

Board coordinates: origin at the back-left corner of the main body, x to the right, y towards the front (down on screen).
Run with KiCad's own Python:  "C:/Program Files/KiCad/10.0/bin/python.exe" place_carrier.py
Each entry gives the board position of ONE PAD of the footprint (pin number) and the footprint rotation (KiCad: counter-clockwise on
screen). Footprints used: axial resistors have pin 1 at the origin and pin 2 at +x (vertical at 270: pin 2 towards the front);
JST XH pins go right at 0, down at 270; PinSocket / IDC 1 x n pins go down at 0, right at 90 (CCW), left at 270.
"""
import os
import sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "carrier.kicad_pcb")
OX, OY = 50.0, 60.0                 # board corner on the KiCad page (mm)
BW, BH = 58.0, 68.0

def mm(v): return pcbnew.FromMM(v)
def pt(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))

P = {}   # ref -> (pin, x, y, rotation)
def put(ref, pin, x, y, rot): P[ref] = (pin, x, y, rot)

# XIAO: footprint centre (11.86, 24.94), turned 180 degrees (USB-C to the left wall); pin 1 (D0) lands at (4.24, 33.83)
put("U1", "1", 4.24, 33.83, 180)
put("J12", "1", 15.42, 6.77, 90)            # 2 x 10 box header along the back, pin 1 front left, odd row at the front
put("J9", "1", 48.1, 4.76, 270)             # pins along y, pin 1 at the back
put("J11", "1", 26.05, 71.1, 0)             # JST XH 4-pin at the front edge, pin 1 left
put("J5", "1", 17.06, 48.0, 0)              # 2 x 4 socket (custom numbering: pin 1 front right, odd row in front)
put("J6", "1", 51.59, 41.97, 270)           # 1 x 8 socket, pin 1 (VIN) on the right, pins towards -x
put("D2", "1", 2.2, 13.4, 90)               # cathode (pin 1) at the front end, next to the XIAO 5V castellation
put("C1", "1", 43.95, -2.6, 0)              # 470 uF radial, + on pin 1
put("C2", "1", 8.2, 2.2, 270)
put("C10", "1", 10.6, 12.5, 0); put("C11", "1", 16.2, 12.5, 0)
put("C5", "1", 4.24, 37.5, 270); put("C6", "1", 7.3, 37.5, 270)
put("R9", "1", 15.6 - 3.81, 37.3, 0); put("R10", "1", 15.6 - 3.81, 40.3, 0)
for i, ref in enumerate(["R25", "R26", "R1", "R2", "R3", "R34", "R35"]):
    put(ref, "1", 25.8 + 3.0 * i, 18.8 - 3.81, 270)
put("C3", "1", 25.8, 25.8, 270); put("C4", "1", 25.8, 31.4, 270)
for i, ref in enumerate(["R11", "R12", "R13", "R14", "R15", "R16"]):
    put(ref, "1", 28.9 + 3.0 * i, 30.0 - 3.81, 270)
put("C7", "1", 47.2, 17.6, 270)
put("U3", "1", 51.5 - 1.27, 19.6, 0)       # TO-92 (staggered): pin 1 left, pin 2 middle (towards the back), pin 3 right
put("C8", "1", 55.8, 17.6, 270)
for i, ref in enumerate(["TP1", "TP2", "TP3"]):
    put(ref, "1", 25.0, 50.0 + 4.0 * i, 0)
for i, ref in enumerate(["R19", "R20", "R23", "R24"]):
    put(ref, "1", 15.6 - 3.81, 52.2 + 3.0 * i, 0)
for i, ref in enumerate(["R33", "R21", "R22", "R18"]):
    put(ref, "1", 42.7 - 5.08, 47.2 + 3.0 * i, 0)

board = pcbnew.LoadBoard(PCB)
missing = []
for ref, (pin, x, y, rot) in P.items():
    fp = board.FindFootprintByReference(ref)
    if fp is None:
        missing.append(ref); continue
    fp.SetOrientationDegrees(rot)
    fp.SetPosition(pcbnew.VECTOR2I(0, 0))
    p0 = fp.FindPadByNumber(pin).GetPosition()
    fp.SetPosition(pcbnew.VECTOR2I(mm(OX + x) - p0.x, mm(OY + y) - p0.y))
left = [f.GetReference() for f in board.GetFootprints() if f.GetReference() not in P and not f.GetReference().startswith(("MH", "LOGO"))]
print("missing from the board:", missing)
print("on the board but not placed:", left)

def where(ref, pin):
    p = board.FindFootprintByReference(ref).FindPadByNumber(pin).GetPosition()
    return (round(pcbnew.ToMM(p.x) - OX, 2), round(pcbnew.ToMM(p.y) - OY, 2))
print("checks: J12/2", where("J12", "2"), "(15.42, 4.23); J12/3", where("J12", "3"), "(17.96, 6.77); J6/2", where("J6", "2"),
      "(49.05, 41.97); J9/3", where("J9", "3"), "(48.1, 9.76); U1/14", where("U1", "14"), "(4.24, 16.05); U1/7", where("U1", "7"),
      "(19.48, 33.83); U1/20", where("U1", "20"), "(18.21, 33.83); J5/2", where("J5", "2"), "(17.06, 45.46); U3/3", where("U3", "3"), "(52.77, 19.6)")

# ---------------------------------------------------------------- outline, holes: remove what a previous run drew
for ref in [f.GetReference() for f in board.GetFootprints()]:
    if ref.startswith(("MH", "LOGO")):
        board.RemoveNative(board.FindFootprintByReference(ref))
for dr in list(board.GetDrawings()):
    if dr.GetLayer() == pcbnew.Edge_Cuts:
        board.RemoveNative(dr)

R = 2.5
def seg(x0, y0, x1, y1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(pt(x0, y0)); s.SetEnd(pt(x1, y1)); s.SetWidth(mm(0.1)); board.Add(s)
def arc(cx, cy, sx, sy, ex, ey):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetCenter(pt(cx, cy)); s.SetStart(pt(sx, sy)); s.SetEnd(pt(ex, ey)); s.SetWidth(mm(0.1)); board.Add(s)
TX0, TX1, TB, TF = 8.0, 50.0, -7.0, 75.0          # tabs: x 8 to 50, back to y -7, front to y 75
seg(R, 0, TX0, 0); seg(TX0, 0, TX0, TB); seg(TX0, TB, TX1, TB); seg(TX1, TB, TX1, 0); seg(TX1, 0, BW - R, 0)
seg(BW, R, BW, BH - R)
seg(BW - R, BH, TX1, BH); seg(TX1, BH, TX1, TF); seg(TX1, TF, TX0, TF); seg(TX0, TF, TX0, BH); seg(TX0, BH, R, BH)
seg(0, BH - R, 0, R)
arc(R, R, 0, R, R, 0); arc(BW - R, R, BW - R, 0, BW, R)
arc(BW - R, BH - R, BW, BH - R, BW - R, BH); arc(R, BH - R, R, BH, 0, BH - R)

def hole(n, x, y, d, label):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference("MH%d" % n); fp.SetValue(label)
    pad = pcbnew.PAD(fp)
    pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pad.SetSize(pcbnew.VECTOR2I(mm(d), mm(d))); pad.SetDrillSize(pcbnew.VECTOR2I(mm(d), mm(d)))
    pad.SetPosition(pcbnew.VECTOR2I(0, 0)); pad.SetNumber("")
    pad.SetLayerSet(pad.UnplatedHoleMask())
    fp.Add(pad)
    fp.SetPosition(pt(x, y))
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    board.Add(fp)
    c = pcbnew.PCB_SHAPE(board); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetLayer(pcbnew.F_SilkS)
    c.SetCenter(pt(x, y)); c.SetEnd(pt(x + (4.5 / 2 if n < 4 else 2.75), y)); c.SetWidth(mm(0.15)); board.Add(c)   # screw head / standoff
hole(1, 6.5, 9.0, 2.7, "M2.5 screw on the post (6.5, 9)")
hole(2, 6.5, 59.0, 2.7, "M2.5 screw on the post (6.5, 59), also holds the FPC adapter")
hole(3, 51.5, 59.0, 2.7, "M2.5 screw on the post (51.5, 59)")
hole(4, 32.54, 64.7, 2.7, "MAX31865 nylon standoff (3 mm)")

# ---------------------------------------------------------------- silkscreen legends
for dr in list(board.GetDrawings()):
    if dr.GetClass() in ("PCB_TEXT",) and dr.GetLayer() == pcbnew.F_SilkS:
        board.RemoveNative(dr)

def legend(x, y, txt, size=0.8, align="c", rot=0, bold=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(0.15 if not bold else 0.2))
    t.SetHorizJustify({"c": pcbnew.GR_TEXT_H_ALIGN_CENTER, "l": pcbnew.GR_TEXT_H_ALIGN_LEFT, "r": pcbnew.GR_TEXT_H_ALIGN_RIGHT}[align])
    t.SetPosition(pt(x, y)); t.SetTextAngleDegrees(rot)
    board.Add(t)


# connector names, pin 1 marks and what is soldered where (English, like the docs)
legend(11.8, 26.4, "XIAO ESP32-S3 Plus", 0.8, "c", 0, True)
legend(11.8, 27.7, "USB-C: left wall", 0.8, "c", 0, True)
legend(26.85, -2.1, "J12 RIBBON: 20 wires", 0.8, "c", 0, True)
legend(26.85, -0.7, "red wire = pin 1 (front left)", 0.8, "c", 0, True)
legend(53.6, 8.5, "J9 PRESS +5V SIG GND", 0.8, "c", 90, True)
legend(12.3, 42.6, "J5 FPC ADAPTER", 0.8, "c", 0, True)
legend(41.0, 44.5, "J6 MAX31865 (VIN right)", 0.8, "c", 0, True)
legend(37.4, 69.5, "J11 ENCODER", 0.8, "l", 0, True)
legend(37.4, 70.8, "GA GB 3V3P GND", 0.8, "l", 0, True)
legend(51.5, 22.4, "U3 3V3P", 0.8, "c", 0, True)
for i, (ty, lab) in enumerate([(50.0, "+5V"), (54.0, "3V3P"), (58.0, "GND")]):
    legend(26.7, ty, "TP%d %s" % (i + 1, lab), 0.8, "l", 0, True)

# reference fields: 0.8 mm, in the middle of the part
for f_ in board.GetFootprints():
    r_ = f_.Reference()
    r_.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); r_.SetTextThickness(mm(0.12))
    r_.SetLayer(pcbnew.F_SilkS); r_.SetMirrored(False)
    f_.Value().SetVisible(False)
for ref in ["MH1", "MH2", "MH3", "MH4", "J12", "J9", "J6", "J5", "J11", "TP1", "TP2", "TP3", "U1"]:
    f_ = board.FindFootprintByReference(ref)
    if f_ is not None: f_.Reference().SetVisible(False)
def ref_at(ref, x, y, ang=0):
    f_ = board.FindFootprintByReference(ref)
    r_ = f_.Reference()
    r_.SetVisible(True); r_.SetPosition(pt(x, y)); r_.SetTextAngleDegrees(ang)
    r_.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
for ref in ["R25", "R26", "R1", "R2", "R3", "R34", "R35"]:
    ref_at(ref, P[ref][1], 18.8, 90)
for ref in ["R11", "R12", "R13", "R14", "R15", "R16"]:
    ref_at(ref, P[ref][1], 30.0, 90)
for ref in ["R9", "R10", "R19", "R20", "R23", "R24"]:
    ref_at(ref, P[ref][1] + 3.81, P[ref][2], 0)
for ref in ["R33", "R21", "R22", "R18"]:
    ref_at(ref, P[ref][1] + 5.08, P[ref][2], 0)
# names of the resistors and capacitors: on the top silkscreen, UNDER the part (centred on its body, hidden by it once soldered, readable
# on the bare board); same 0.8 mm text: it just fits between the two pads (0.9 mm gap)
for ref in ["C3", "C4", "C5", "C6", "C2", "C7", "C8"]:
    ref_at(ref, P[ref][1], P[ref][2] + 1.27, 0)
    f_ = board.FindFootprintByReference(ref); f_.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); f_.Reference().SetTextThickness(mm(0.12))
for ref in ["C10", "C11"]:
    ref_at(ref, P[ref][1] + 1.27, P[ref][2], 90)
    f_ = board.FindFootprintByReference(ref); f_.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); f_.Reference().SetTextThickness(mm(0.12))
ref_at("C1", 39.2, -2.6, 0); ref_at("D2", 2.2, 3.8, 0); ref_at("U3", 51.5, 16.0, 0)



# silkscreen clean-up (DRC): the XIAO outline is drawn 0.25 mm inside the pads instead of through them; no "K" text on D2 (the cathode band
# marks it, and the text sat on the board edge); C11 has no body outline of its own (it touched the J12 shroud outline)
u1 = board.FindFootprintByReference("U1")
for g in list(u1.GraphicalItems()):
    if g.GetLayer() == pcbnew.F_SilkS:
        u1.RemoveNative(g)
def u1_line(x0, y0, x1, y1):
    sh = pcbnew.PCB_SHAPE(u1); sh.SetShape(pcbnew.SHAPE_T_SEGMENT); sh.SetLayer(pcbnew.F_SilkS); sh.SetWidth(mm(0.15))
    sh.SetStart(pt(x0, y0)); sh.SetEnd(pt(x1, y1)); u1.Add(sh)
for (a, b, c, d_) in [(1.2, 17.3, 22.34, 17.3), (22.34, 17.3, 22.34, 32.6), (22.34, 32.6, 1.2, 32.6), (1.2, 32.6, 1.2, 17.3)]:
    u1_line(a, b, c, d_)
u1_line(0.4, 20.4, 0.4, 29.5)                      # USB-C end mark, outside the outline
d2 = board.FindFootprintByReference("D2")
for it in list(d2.GraphicalItems()):
    if it.GetClass() == "PCB_TEXT" and it.GetText() == "K":
        d2.RemoveNative(it)
for ref in ("J9", "J11"):                           # JST XH pads 1.8 x 1.8 (the 1.7 x 1.95 ovals were misread by Freerouting: tracks through the pads)
    for pad in board.FindFootprintByReference(ref).Pads():
        pad.SetSize(pcbnew.VECTOR2I(mm(1.8), mm(1.8)))
# U3 (staggered TO-92): square pad 1 is 1.15 mm so that it stays 0.3 mm from pad 2 (1.3 mm round)
for pad in board.FindFootprintByReference("U3").Pads():
    if pad.GetNumber() == "1":
        pad.SetSize(pcbnew.VECTOR2I(mm(1.15), mm(1.15)))
for f_ in board.GetFootprints():                    # ceramic capacitors: pads 1.5 mm so that the 0.8 mm name fits between the two pads
    if str(f_.GetFPID().GetLibItemName()).startswith("C_Disc"):
        for pad in f_.Pads():
            pad.SetSize(pcbnew.VECTOR2I(mm(1.5), mm(1.5)))
for g in list(board.FindFootprintByReference("C11").GraphicalItems()):
    if g.GetLayer() == pcbnew.F_SilkS:
        board.FindFootprintByReference("C11").RemoveNative(g)

# keep-out under the XIAO (spec: nothing under the module, its back has battery and debug pads): no track, via or copper on F.Cu
for z in list(board.Zones()):
    if z.GetIsRuleArea():
        board.RemoveNative(z)
z = pcbnew.ZONE(board)
z.SetIsRuleArea(True); ls_ = pcbnew.LSET(); ls_.AddLayer(pcbnew.F_Cu); z.SetLayerSet(ls_)
z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
ol = z.Outline(); ol.NewOutline()
for (x, y) in [(1.6, 17.3), (21.9, 17.3), (21.9, 32.6), (1.6, 32.6)]:
    ol.Append(mm(OX + x), mm(OY + y))
z.SetZoneName("XIAO keepout")
board.Add(z)

pcbnew.SaveBoard(PCB, board)
print("saved", PCB)
