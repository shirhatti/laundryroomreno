"""Laundry closet drawings. Units: inches. Values marked VERIFY are guesses.
Run: pip install ezdxf matplotlib && python laundry.py

Width and depth are from 2015 plans. Every other room size and fixture position is judged
by eye from photos. VERIFY all of them.
This is the option without a mini rack.

Four views on one sheet: machine plan, counter plan, section from the side, back wall.
"""
import ezdxf
from ezdxf.addons.drawing import matplotlib
from ezdxf.enums import TextEntityAlignment as Align

# Room, all VERIFY
ROOM_W = 72          # inside width, from 2015 plans
ROOM_D = 64          # back wall to the closet side of the front wall, from 2015 plans
ROOM_H = 96
FRONT_T = 4          # front wall thickness
OPEN_W = 60          # door opening, by eye: the plans label it 54 but draw it 66
OPEN_H = 80
LEAF = 14.75         # one bifold leaf
DRYER_LEFT = 5       # left wall to dryer
WASHER_RIGHT = 7     # right wall to washer
BOX_W = 6            # valve and drain boxes
BOX_H = 5.5
VALVE_X = 45         # left wall to center
DRAIN_X = 63.75
BOX_LOW = 39.5       # floor to bottom of both boxes
OUTLET_X = 43        # left wall to center
OUTLET_H = 51.75     # floor to center
WIRING_BACK = 19     # back wall to wiring cabinet
WIRING_W = 14.5
WIRING_TOP = 69.25   # stays where it is now
WIRING_H = 23.5        # shorter replacement
WALL_BOX_BACK = 18.25
WALL_BOX_W = 11.25
WALL_BOX_D = 3.5
WALL_BOX_LOW = 70.75
WALL_BOX_H = 14.5
SWITCH_FRONT = 4     # front wall to switch and timer, on the left wall

# Machines
REAR_GAP = 4         # hoses / vent
APPL_W = 27
WASHER_D = 30.25     # LG WM4000HWA
DRYER_D = 30.125     # VERIFY: dryer model unknown
DOOR_OPEN_D = 55     # washer depth, door open
MACHINE_H = 39

# Counter and shelving: design sizes based on the guessed closet, all VERIFY
PANEL_W = ROOM_W - 0.125
PANEL_D = 28
PANEL_T = 2
PANEL_BACK = 6       # panel's back edge to the back wall
STRIP_W = ROOM_W - 0.5
STRIP_D = 5.75
STRIP_BACK = 0.125   # strip to back wall
CUT_D = 3            # cutouts, from the strip's back edge
VALVE_CUT = 9.5
DRAIN_CUT = 7
COUNTER_H = 43.5     # top of counter
ANGLE = 1.5          # 1-1/2 x 1-1/2 x 1/4 steel angle ledgers and arms
LEDGER_L = 33
ARM_L = 14
ARM_BACK = 0.5       # arm to back wall
ARMS = [ROOM_W/2 - 0.31*ROOM_W, ROOM_W/2 - 0.135*ROOM_W, VALVE_X - 6.5, VALVE_X + 6.5, DRAIN_X - 4.75]
CAB_W = 15
CAB_D = 12.875       # including the door
CAB_H = 30
CAB_BOTTOM = 61
CAB_LEFT = 1         # left cabinet to side wall
CAB_RIGHT = 3        # right cabinet to side wall, so its door clears the wall box
ROD_H = 80
ROD_BACK = 9         # rod center to back wall

doc = ezdxf.new(setup=True)
msp = doc.modelspace()
doc.layers.add("DASHED", linetype="DASHED")
dashed = {"layer": "DASHED", "ltscale": 8}

def text(s, x, y, h=2.2):
    msp.add_text(s, height=h).set_placement((x, y), align=Align.MIDDLE_CENTER)

def dim(p1, p2, base, angle=0, label="<>\""):
    msp.add_linear_dim(
        base=base, p1=p1, p2=p2, angle=angle, dimstyle="EZDXF", text=label,
        override={"dimtxt": 2.2, "dimasz": 1.5, "dimexe": 1, "dimexo": 1,
                  "dimlfac": 1, "dimdec": 0},
    ).render()

def inches(v):
    eighths = round(v * 8)
    whole, part = divmod(eighths, 8)
    frac = {0: "", 1: "1/8", 2: "1/4", 3: "3/8", 4: "1/2", 5: "5/8", 6: "3/4", 7: "7/8"}[part]
    return "-".join(p for p in (str(whole) if whole or not frac else "", frac) if p) + '"'

def left(s, x, y, h=2.0):
    msp.add_text(s, height=h).set_placement((x, y), align=Align.MIDDLE_LEFT)

def box(x0, y0, x1, y1, **attribs):
    msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs=attribs)

def note(s, at, to, h=2.0):
    """Text at `to`, with a line to the point `at`."""
    msp.add_line(at, (to[0] - 1, to[1]))
    left(s, *to, h)

def size(p1, p2, base, angle=0):
    d = abs(p2[0] - p1[0]) if angle == 0 else abs(p2[1] - p1[1])
    dim(p1, p2, base, angle, inches(d) + " VERIFY")


def room(y):
    """Closet walls in plan, open at the front between the jambs."""
    jamb = (ROOM_W - OPEN_W) / 2
    msp.add_lwpolyline([(jamb, y), (0, y), (0, y+ROOM_D), (ROOM_W, y+ROOM_D), (ROOM_W, y), (ROOM_W-jamb, y)])
    for x0, x1 in ((0, jamb), (ROOM_W-jamb, ROOM_W)):
        box(x0, y-FRONT_T, x1, y)
    return jamb

def right_wall(y, **attribs):
    back = y + ROOM_D
    box(ROOM_W-0.75, back-WIRING_BACK-WIRING_W, ROOM_W, back-WIRING_BACK, **attribs)

# 1. machines in plan
jamb = room(0)
text("1. MACHINES, FROM ABOVE", ROOM_W/2, ROOM_D + 15, 2.8)
for x, d, label in ((DRYER_LEFT, DRYER_D, "DRYER"), (ROOM_W-WASHER_RIGHT-APPL_W, WASHER_D, "WASHER")):
    y = ROOM_D - REAR_GAP - d
    box(x, y, x+APPL_W, y+d)
    text(label, x+APPL_W/2, y+d/2)
reach = ROOM_D - REAR_GAP - DOOR_OPEN_D
x = ROOM_W - WASHER_RIGHT - APPL_W
msp.add_line((x, reach), (x+APPL_W, reach), dxfattribs=dashed)
text("washer door open", x+APPL_W/2, reach-2.5, 1.8)
for side in (0, 1):  # folded bifold pairs, standing out in the hall
    for x0 in (0.5, 2):
        a, b = jamb+x0, jamb+x0+1.375
        if side: a, b = ROOM_W-b, ROOM_W-a
        box(a, -16, b, -16+LEAF)
text("2 bifold pairs, folded open into the hall", ROOM_W/2, -19, 2)
right_wall(0)
box(0, SWITCH_FRONT-1.4, 0.5, SWITCH_FRONT+1.4)
left("switch, timer", 1.5, SWITCH_FRONT, 1.6)
PLANS = ' FROM 2015 PLANS, VERIFY'
dim((0, ROOM_D), (ROOM_W, ROOM_D), (0, ROOM_D+7), 0, inches(ROOM_W) + PLANS)
dim((0, 0), (0, ROOM_D), (-7, 0), 90, inches(ROOM_D) + PLANS)
size((ROOM_W, ROOM_D), (ROOM_W, ROOM_D-REAR_GAP), (ROOM_W+7, 0), 90)
size((jamb, -FRONT_T), (ROOM_W-jamb, -FRONT_T), (0, -24))

# 2. counter plan, below the machine plan
Y = -124
back = Y + ROOM_D
text("2. COUNTER, FROM ABOVE", ROOM_W/2, back+15, 2.8)
room(Y)
panel_x, strip_x = (ROOM_W-PANEL_W)/2, (ROOM_W-STRIP_W)/2
panel_front = back - PANEL_BACK - PANEL_D
box(panel_x, panel_front, panel_x+PANEL_W, back-PANEL_BACK)
s_back, s_front = back-STRIP_BACK, back-STRIP_BACK-STRIP_D
v0, v1 = VALVE_X-VALVE_CUT/2, VALVE_X+VALVE_CUT/2
d0, d1 = DRAIN_X-DRAIN_CUT/2, DRAIN_X+DRAIN_CUT/2
cut = s_back - CUT_D
msp.add_lwpolyline([(strip_x, s_front), (strip_x+STRIP_W, s_front), (strip_x+STRIP_W, s_back), (d1, s_back), (d1, cut), (d0, cut),
                    (d0, s_back), (v1, s_back), (v1, cut), (v0, cut), (v0, s_back), (strip_x, s_back)], close=True)
msp.add_circle((ROOM_W/2, s_front+2.375), 0.625)
for x in (0, ROOM_W-ANGLE):
    box(x, back-LEDGER_L, x+ANGLE, back, **dashed)
for c in ARMS:
    box(c-ANGLE/2, back-ARM_BACK-ARM_L, c+ANGLE/2, back-ARM_BACK, **dashed)
for x in (CAB_LEFT, ROOM_W-CAB_RIGHT-CAB_W):
    box(x, back-CAB_D, x+CAB_W, back, **dashed)
right_wall(Y, **dashed)
text("MAIN PANEL (stays put)", ROOM_W/2, panel_front+8)
text("STRIP", 18.8, s_front+STRIP_D/2, 1.6)
note("cutouts", (VALVE_X, s_back-1), (VALVE_X+6, back+3.5), 1.6)
msp.add_line((DRAIN_X, s_back-1), (VALVE_X+14, back+3.5))
size((panel_x, panel_front), (panel_x+PANEL_W, panel_front), (0, Y-FRONT_T-5))
size((strip_x, s_back), (strip_x+STRIP_W, s_back), (0, back+7.5))
size((panel_x, panel_front), (panel_x, back-PANEL_BACK), (-7, 0), 90)
size((ROOM_W, s_front), (ROOM_W, s_back), (ROOM_W+7, 0), 90)

# 3. section seen from the side: front of the closet on the left, back wall on the right
X, F = 126, -52
B = X + ROOM_D       # back wall
under = F + COUNTER_H - PANEL_T
def sec(from_back, z0, depth, h, **attribs):
    """A box `from_back` off the back wall and `depth` deep, z0 above the floor."""
    box(B-from_back-depth, F+z0, B-from_back, F+z0+h, **attribs)
text("3. SECTION, FROM THE SIDE", X+ROOM_D/2, F+ROOM_H+13, 2.8)
msp.add_line((X-FRONT_T-6, F), (B, F))
msp.add_line((B, F), (B, F+ROOM_H))
box(X-FRONT_T, F+OPEN_H, X, F+ROOM_H)
sec(REAR_GAP, 0, WASHER_D, MACHINE_H)
text("WASHER / DRYER", B-REAR_GAP-WASHER_D/2, F+MACHINE_H/2)
sec(PANEL_BACK, COUNTER_H-PANEL_T, PANEL_D, PANEL_T)
sec(STRIP_BACK, COUNTER_H-PANEL_T, STRIP_D, PANEL_T)
sec(ARM_BACK, COUNTER_H-PANEL_T-ANGLE, ARM_L, ANGLE)
sec(0, COUNTER_H-PANEL_T-ANGLE, LEDGER_L, ANGLE, **dashed)
sec(0, BOX_LOW, 1, BOX_H)
sec(0, CAB_BOTTOM, CAB_D, CAB_H)
text("CABINET", B-CAB_D/2, F+CAB_BOTTOM+CAB_H-5, 1.8)
msp.add_circle((B-ROD_BACK, F+ROD_H), 0.5)
sec(WIRING_BACK, WIRING_TOP-WIRING_H, WIRING_W, WIRING_H, **dashed)
sec(WALL_BOX_BACK, WALL_BOX_LOW, WALL_BOX_W, WALL_BOX_H, **dashed)
text("WIRING", B-WIRING_BACK-WIRING_W/2, F+WIRING_TOP-10, 1.6)
text("CABINET", B-WIRING_BACK-WIRING_W/2, F+WIRING_TOP-13, 1.6)
text("WALL BOX", B-WALL_BOX_BACK-WALL_BOX_W/2, F+WALL_BOX_LOW+7, 1.4)
N = B + 5
note("rod, center " + inches(ROD_H) + " up VERIFY", (B-ROD_BACK+0.5, F+ROD_H), (N, F+ROD_H))
note("lift-out strip, " + inches(PANEL_T) + " butcher block", (B-2, F+COUNTER_H), (N, F+COUNTER_H+8))
note("valve and drain boxes, in the back wall", (B-0.5, F+BOX_LOW+0.5), (N, F+COUNTER_H-5))
note("steel arm, screwed under the panel", (B-3, under-1.2), (N, F+COUNTER_H-10))
note("side ledger (dashed), steel angle", (B-20, under-1.2), (N, F+COUNTER_H-15))
size((X, F), (X, F+ROOM_H), (X-24, 0), 90)
size((X, F), (X, F+OPEN_H), (X-16, 0), 90)
size((B-PANEL_BACK-PANEL_D, F), (B-PANEL_BACK-PANEL_D, F+COUNTER_H), (X+6, 0), 90)
size((B-CAB_D, F+COUNTER_H), (B-CAB_D, F+CAB_BOTTOM), (B-CAB_D+6, 0), 90)
size((B-CAB_D, F+CAB_BOTTOM+CAB_H), (B, F+CAB_BOTTOM+CAB_H), (0, F+ROOM_H+4))

# 4. back wall seen from the front, without the machines
W = 276
text("4. BACK WALL, FROM THE FRONT", W+ROOM_W/2, F+ROOM_H+13, 2.8)
def wall(x, z, w, h, **attribs):
    box(W+x, F+z, W+x+w, F+z+h, **attribs)
wall(0, 0, ROOM_W, ROOM_H)
wall(0, COUNTER_H-PANEL_T, ROOM_W, PANEL_T, **dashed)
for x in (CAB_LEFT, ROOM_W-CAB_RIGHT-CAB_W):
    wall(x, CAB_BOTTOM, CAB_W, CAB_H)
    text("CABINET", W+x+CAB_W/2, F+CAB_BOTTOM+CAB_H/2, 1.8)
msp.add_line((W+CAB_LEFT+CAB_W, F+ROD_H), (W+ROOM_W-CAB_RIGHT-CAB_W, F+ROD_H))
text("rod", W+ROOM_W/2, F+ROD_H+2, 1.8)
for c, label in ((VALVE_X, "VALVES"), (DRAIN_X, "DRAIN")):
    wall(c-BOX_W/2, BOX_LOW, BOX_W, BOX_H)
    text(label, W+c, F+BOX_LOW+BOX_H+1.6, 1.4)
wall(OUTLET_X-1.4, OUTLET_H-2.25, 2.8, 4.5)
left("outlet", W+OUTLET_X+2.5, F+OUTLET_H, 1.6)
text("counter (dashed)", W+16, F+COUNTER_H+2, 1.6)
size((W, F+BOX_LOW), (W+VALVE_X, F+BOX_LOW), (0, F+29))
size((W, F+BOX_LOW), (W+DRAIN_X, F+BOX_LOW), (0, F+22))
size((W+ROOM_W, F), (W+ROOM_W, F+BOX_LOW), (W+ROOM_W+7, 0), 90)
size((W+ROOM_W, F+CAB_BOTTOM), (W+ROOM_W, F+CAB_BOTTOM+CAB_H), (W+ROOM_W+7, 0), 90)

for i, line in enumerate([
    "NOTES",
    "Concept, not for construction. Width and depth are from 2015 plans, and the house may not match them.",
    "Everything else in the room is judged by eye from photos. Measure it all first.",
    "The plans label the door opening 54\" but draw it 66\". It is drawn here at 60\", from photos.",
    "Option without a mini rack. The wiring cabinet is a shorter replacement, with its top where it is now.",
    "Dashed lines are hidden, above or below the counter, or on a side wall.",
    'Side ledgers and arms: 1-1/2" x 1-1/2" x 1/4" steel angle. Ledgers screw into studs on the side walls.',
    "Five arms screw up into the main panel and carry the strip. No counter part is fixed to the back wall.",
    "A qualified person must check the studs, screws, ledgers and arms.",
    "Main panel: screwed up from below through the side ledgers. Rear holes are slots.",
    "Strip: loose, with a finger hole and cutouts for the valves and drain. Do not fasten.",
    "OPEN QUESTION: instead of the strip and arms, leave the gap open, with a small lip on the panel's back edge.",
    f"The {inches(PANEL_W)} panel, about 102 lb, comes out only by raising one end, with about 0.1\" to spare between the walls.",
    "OPEN QUESTION: split it into two sliding halves on a support between the machines (see the 3D viewer).",
    "A closet wider than drawn needs the counter's thickness and support checked again.",
]):
    left(line, X-22, F-12-3.8*i, 2.0)

doc.saveas("laundry.dxf")
matplotlib.qsave(msp, "laundry.pdf", bg="#FFFFFF")
matplotlib.qsave(msp, "laundry.png", bg="#FFFFFF", dpi=220)
