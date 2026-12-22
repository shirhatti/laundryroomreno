"""Laundry closet drawings. Units: inches. Values marked VERIFY are guesses.
Run: pip install ezdxf matplotlib && python laundry.py

The counter height, back strip and right-hand cabinet are NOT SETTLED: photos of the
closet show fixtures where they are drawn, and the closet looks larger than this.

Three views on one sheet: machine plan, counter plan, and a section from the side.
"""
import ezdxf
from ezdxf.addons.drawing import matplotlib
from ezdxf.enums import TextEntityAlignment as Align

ROOM_W = 58          # VERIFY: inside width
ROOM_D = 36          # VERIFY: back wall to front opening
REAR_GAP = 4         # hoses / vent
SIDE_GAP = 1
APPL_W = 27
WASHER_D = 30.25     # LG WM4000HWA
DRYER_D = 30.125     # VERIFY: placeholder, dryer model unknown
DOOR_OPEN_D = 55     # washer depth, door open
MACHINE_H = 39

# Counter and shelving: design sizes based on the guessed closet, all VERIFY
ROOM_H = 96
PANEL_W = 57.875
PANEL_D = 28
PANEL_FRONT = 2      # panel's front edge, back from the opening
PANEL_T = 1.5
PANEL_GAP = 0.125    # main panel to strip
STRIP_W = 57.5
STRIP_D = 5.75       # set this once the shutoff valves are located
COUNTER_H = 43       # top of counter
ANGLE = 1.5          # 1-1/2 x 1-1/2 x 1/4 steel angle ledgers
ANGLE_T = 0.25
LEDGER_FRONT = 3     # front end of the side ledgers
CLEAT_T = 0.75
CLEAT_D = 2          # sticks out 1/2 under the strip
CLEAT_LAP = 0.5
CAB_W = 15
CAB_D = 12           # including the door
CAB_H = 30
CAB_BOTTOM = 61
CAB_SIDE = 1         # cabinet to side wall
ROD_H = 80
ROD_BACK = 9         # rod center to back wall

doc = ezdxf.new(setup=True)
msp = doc.modelspace()
doc.layers.add("DASHED", linetype="DASHED")
dashed = {"layer": "DASHED", "ltscale": 8}

def text(s, x, y, h=2.2):
    msp.add_text(s, height=h).set_placement((x, y), align=Align.MIDDLE_CENTER)

def appliance(x, d, label):
    y = ROOM_D - REAR_GAP - d
    msp.add_lwpolyline([(x, y), (x+APPL_W, y), (x+APPL_W, y+d), (x, y+d)], close=True)
    text(label, x + APPL_W/2, y + d/2)

def dim(p1, p2, base, angle=0, label="<>\""):
    msp.add_linear_dim(
        base=base, p1=p1, p2=p2, angle=angle, dimstyle="EZDXF", text=label,
        override={"dimtxt": 2.2, "dimasz": 1.5, "dimexe": 1, "dimexo": 1,
                  "dimlfac": 1, "dimdec": 0},
    ).render()

# side and back walls
msp.add_lwpolyline([(0, 0), (0, ROOM_D), (ROOM_W, ROOM_D), (ROOM_W, 0)])

# front opening
msp.add_line((0, 0), (ROOM_W, 0), dxfattribs=dashed)
text("2 pairs of bifold doors, folding out", ROOM_W/2, -3)

appliance(SIDE_GAP, DRYER_D, "DRYER")
appliance(ROOM_W - SIDE_GAP - APPL_W, WASHER_D, "WASHER")

# washer door reach
x = ROOM_W - SIDE_GAP - APPL_W
reach = ROOM_D - REAR_GAP - DOOR_OPEN_D
msp.add_line((x, reach), (x + APPL_W, reach), dxfattribs=dashed)
text("washer door open", x + APPL_W/2, reach - 3)

dim((0, ROOM_D), (ROOM_W, ROOM_D), base=(0, ROOM_D+7), label='<>" VERIFY')
dim((0, 0), (0, ROOM_D), base=(-7, 0), angle=90, label='<>" VERIFY')
dim((ROOM_W, ROOM_D), (ROOM_W, ROOM_D-REAR_GAP), base=(ROOM_W+7, 0), angle=90, label='<>" VERIFY')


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

text("1. MACHINES, FROM ABOVE", ROOM_W/2, ROOM_D + 15, 2.8)

# 2. counter plan, below the machine plan
Y = -92
wall_x = ROOM_W
panel_x = (ROOM_W - PANEL_W) / 2
strip_x = (ROOM_W - STRIP_W) / 2
panel_back = PANEL_FRONT + PANEL_D
strip_front = panel_back + PANEL_GAP
strip_back = strip_front + STRIP_D
cleat_back = panel_back + CLEAT_LAP
text("2. COUNTER, FROM ABOVE", ROOM_W/2, Y + ROOM_D + 15, 2.8)
msp.add_lwpolyline([(0, Y), (0, Y+ROOM_D), (ROOM_W, Y+ROOM_D), (ROOM_W, Y)])
box(panel_x, Y+PANEL_FRONT, panel_x+PANEL_W, Y+panel_back)
box(strip_x, Y+strip_front, strip_x+STRIP_W, Y+strip_back)
msp.add_circle((ROOM_W/2, Y+strip_front+2.375), 0.625)
box(0, Y+LEDGER_FRONT, ANGLE, Y+ROOM_D, **dashed)
box(ROOM_W-ANGLE, Y+LEDGER_FRONT, ROOM_W, Y+ROOM_D, **dashed)
box(ANGLE, Y+ROOM_D-ANGLE, ROOM_W-ANGLE, Y+ROOM_D, **dashed)
box(ANGLE+0.125, Y+cleat_back-CLEAT_D, ROOM_W-ANGLE-0.125, Y+cleat_back, **dashed)
for x in (CAB_SIDE, ROOM_W-CAB_SIDE-CAB_W):
    box(x, Y+ROOM_D-CAB_D, x+CAB_W, Y+ROOM_D, **dashed)
    settled = x < ROOM_W / 2
    text("cabinet above" if settled else "NOT SETTLED", x+CAB_W/2, Y+ROOM_D-CAB_D+1.8, 1.5)
text("MAIN PANEL (stays put)", ROOM_W/2, Y+PANEL_FRONT+10)
text("STRIP, NOT SETTLED", ROOM_W/2 + 12, Y+strip_front+STRIP_D/2-0.4, 1.6)
size((panel_x, Y+PANEL_FRONT), (panel_x+PANEL_W, Y+PANEL_FRONT), (0, Y-5))
size((strip_x, Y+strip_back), (strip_x+STRIP_W, Y+strip_back), (0, Y+ROOM_D+7))
size((panel_x, Y+PANEL_FRONT), (panel_x, Y+panel_back), (-7, 0), 90)
size((strip_x+STRIP_W, Y+strip_front), (strip_x+STRIP_W, Y+strip_back), (ROOM_W+7, 0), 90)

# 3. section seen from the side: front of the closet on the left, back wall on the right
X, F = 100, -88
def sec(x0, z0, x1, z1, **attribs):
    box(X+x0, F+z0, X+x1, F+z1, **attribs)
under = COUNTER_H - PANEL_T
text("3. SECTION, FROM THE SIDE", X+ROOM_D/2, F+ROOM_H+8, 2.8)
msp.add_line((X-4, F), (X+ROOM_D, F))
msp.add_line((X+ROOM_D, F), (X+ROOM_D, F+ROOM_H))
sec(ROOM_D-REAR_GAP-WASHER_D, 0, ROOM_D-REAR_GAP, MACHINE_H)
text("WASHER / DRYER", X+ROOM_D-REAR_GAP-WASHER_D/2, F+MACHINE_H/2)
sec(PANEL_FRONT, under, panel_back, COUNTER_H)
sec(strip_front, under, strip_back, COUNTER_H)
sec(cleat_back-CLEAT_D, under-CLEAT_T, cleat_back, under)
msp.add_lwpolyline([(X+ROOM_D-dx, F+under-dz) for dx, dz in (
    (0, 0), (ANGLE, 0), (ANGLE, ANGLE_T), (ANGLE_T, ANGLE_T), (ANGLE_T, ANGLE), (0, ANGLE))], close=True)
sec(LEDGER_FRONT, under-ANGLE, ROOM_D, under, **dashed)
sec(ROOM_D-CAB_D, CAB_BOTTOM, ROOM_D, CAB_BOTTOM+CAB_H)
text("CABINET", X+ROOM_D-CAB_D/2, F+CAB_BOTTOM+CAB_H-5, 1.8)
msp.add_circle((X+ROOM_D-ROD_BACK, F+ROD_H), 0.5)
N = X + ROOM_D + 5
note("rod, center " + inches(ROD_H) + " up VERIFY", (X+ROOM_D-ROD_BACK+0.5, F+ROD_H), (N, F+ROD_H))
note("lift-out strip, " + inches(PANEL_T) + " butcher block", (X+strip_back-1, F+COUNTER_H), (N, F+COUNTER_H+9))
note("back ledger, steel angle", (X+ROOM_D-0.2, F+under-0.8), (N, F+COUNTER_H+4))
note("side ledger behind (dashed), steel angle", (X+panel_back-6, F+under-1.2), (N, F+COUNTER_H-7))
note("maple cleat, glued and screwed to main panel", (X+cleat_back-0.5, F+under-0.5), (N, F+COUNTER_H-12))
size((X, F), (X, F+ROOM_H), (X-20, 0), 90)
dim((X+PANEL_FRONT, F), (X+PANEL_FRONT, F+COUNTER_H), (X-8, 0), 90, inches(COUNTER_H) + " NOT SETTLED")
size((X+ROOM_D-CAB_D, F+COUNTER_H), (X+ROOM_D-CAB_D, F+CAB_BOTTOM), (X+14, 0), 90)
size((X+ROOM_D-CAB_D, F+CAB_BOTTOM+CAB_H), (X+ROOM_D, F+CAB_BOTTOM+CAB_H), (0, F+ROOM_H-1))

access = ROOM_D - ANGLE - cleat_back
for i, line in enumerate([
    "NOTES",
    "Dashed lines are below or above the counter, or behind the section.",
    "Concept, not for construction. The closet looks larger than drawn: measure it first.",
    "NOT SETTLED: counter height, back ledger and strip. The valve box, drain box and",
    "outlet on the back wall look close to counter height.",
    "NOT SETTLED: right-hand cabinet, rod and right ledger. Equipment already on the",
    "right wall looks to be in the way, and its door must still open.",
    "A wider counter bends more, so recheck its thickness and support once measured.",
    'Ledgers: 1-1/2" x 1-1/2" x 1/4" steel angle, screwed into studs on both sides',
    "and the back. Nothing stands on the floor. A qualified person must check the",
    "studs, screws and ledgers.",
    "Main panel: screwed up from below through the side ledgers. Rear holes are slots.",
    "Strip: loose, with a finger hole. Do not fasten.",
    f"With the strip out, the clear gap to the valves is about {inches(access)} front to back (VERIFY).",
    "Set the strip depth once the shutoff valves are located.",
    f"The strip is {inches(STRIP_W)} long. Check that it can pass the open bifold doors.",
]):
    left(line, X - 22, F - 12 - 3.6*i, 2.0)

doc.saveas("laundry.dxf")
matplotlib.qsave(msp, "laundry.pdf", bg="#FFFFFF")
matplotlib.qsave(msp, "laundry.png", bg="#FFFFFF", dpi=150)
