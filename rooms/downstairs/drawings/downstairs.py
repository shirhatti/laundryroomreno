"""Downstairs room drawings: the existing room, empty. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/downstairs.py

Every size is from 2015 plans, and the house may not match them. VERIFY all of them.

Three views on one sheet: plan, window wall, closet wall.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3] / "shared"))
from drawing import PLANS, box, dashed, dim, feet, left, msp, notes, save, text

# From 2015 plans, all VERIFY. Keep the same as model/main.asm.txt, which is in mm.
ROOM_L = 216         # door wall to closet front wall
CLOSET_D = 36        # closet front wall's room side to the end wall
ROOM_D = 124         # window wall to garage wall
ROOM_H = 108         # 10'-0" floor to floor, less a 1'-0" floor
INNER = 4            # door wall and closet front wall
CONCRETE = 8
STUDS = 6            # stud wall inside the concrete, and the garage wall
WINDOWS = (32, 36, 32)
POST = 3             # between windows
WINDOW_X = 73        # door wall to the first window
SILL = 36
WINDOW_H = 48
DOOR_W = 30
DOOR_FROM_GARAGE = 3
DOOR_H = 80
BIFOLD_W = 48
BIFOLDS = (8, 68)    # window wall to the start of each opening
W = ROOM_L + CLOSET_D

def span(p1, p2, base, angle=0, label=" VERIFY"):
    dim(p1, p2, base, angle, feet(abs(p2[0]-p1[0]) if angle == 0 else abs(p2[1]-p1[1])) + label)

def window_edges():
    x = WINDOW_X
    for w in WINDOWS:
        yield x, x + w
        x += w + POST

# 1. plan, windows at the top and the garage at the bottom
text("1. PLAN, FROM ABOVE", W/2, ROOM_D + 58, 2.8)
back = ROOM_D + STUDS + CONCRETE
# garage wall
box(-INNER, -STUDS, W, 0)
# door wall
d0, d1 = DOOR_FROM_GARAGE, DOOR_FROM_GARAGE + DOOR_W
box(-INNER, 0, 0, d0)
box(-INNER, d1, 0, ROOM_D)
# stud wall inside the concrete, along the windows
edges = list(window_edges())
box(-INNER, ROOM_D, edges[0][0], ROOM_D+STUDS)
box(edges[-1][1], ROOM_D, W+STUDS, ROOM_D+STUDS)
box(W, -STUDS, W+STUDS, ROOM_D)
# concrete
box(-INNER, ROOM_D+STUDS, edges[0][0], back)
box(edges[-1][1], ROOM_D+STUDS, W+STUDS+CONCRETE, back)
box(W+STUDS, -STUDS, W+STUDS+CONCRETE, ROOM_D+STUDS)
for (a, b), (c, _) in zip(edges, edges[1:]):
    box(b, ROOM_D, c, back)
for a, b in edges:
    for y in (ROOM_D, back):
        msp.add_line((a, y), (b, y))
    box(a, ROOM_D+7, b, ROOM_D+10)
# closet front wall and its openings
starts = [0, *(s + BIFOLD_W for s in BIFOLDS)]
ends = [*BIFOLDS, ROOM_D]
for a, b in zip(starts, ends):
    box(ROOM_L, ROOM_D-b, ROOM_L+INNER, ROOM_D-a)
for s in BIFOLDS:
    top, mid, low = ROOM_D-s, ROOM_D-s-BIFOLD_W/2, ROOM_D-s-BIFOLD_W
    for a, b in ((mid+0.1, top-0.25), (low+0.25, mid-0.1)):
        box(ROOM_L+0.5, a, ROOM_L+1.875, b)
    text("bifold", ROOM_L-8, mid, 1.8)
# room door, open
box(0, d0, DOOR_W, d0+1.375)
msp.add_arc((0, d0), DOOR_W, 0, 90, dxfattribs=dashed)
left("door", DOOR_W/2-2, d0+5, 1.8)
text("ROOM", ROOM_L/2, ROOM_D/2+4, 3)
text("(empty)", ROOM_L/2, ROOM_D/2-2, 2)
msp.add_text("CLOSET", height=2.2, rotation=90).set_placement((ROOM_L+22, ROOM_D/2-6))
text("GARAGE (not drawn)", W/2, -12, 2)
text("emergency exit window, keep clear", edges[0][0]+10, ROOM_D-16, 2)
msp.add_line((edges[0][0]+16, ROOM_D+3), (edges[0][0]+16, ROOM_D-13))
span((0, 0), (ROOM_L, 0), (0, -22), 0, PLANS)
span((ROOM_L, 0), (W, 0), (0, -22), 0)
span((0, 0), (0, ROOM_D), (-20, 0), 90, PLANS)
span((0, 0), (0, d0), (-14, 0), 90, "")
span((0, d0), (0, d1), (-11, 0), 90, "")
span((ROOM_L+INNER, ROOM_D-20), (W, ROOM_D-20), (0, ROOM_D-20), 0, "")
marks = [0, *(x for e in edges for x in e), W]
for i, (a, b) in enumerate(zip(marks, marks[1:])):
    if b - a > POST:
        span((a, back), (b, back), (0, back+9), 0, "")
span((edges[0][0], back), (edges[-1][1], back), (0, back+18), 0, PLANS)
x = W + STUDS + CONCRETE
for a, b in zip([0, 8, 56, 68, 116], [8, 56, 68, 116, 124]):
    span((x, ROOM_D-b), (x, ROOM_D-a), (x+9, 0), 90, "")

# 2. window wall, seen from inside
F = -190
text("2. WINDOW WALL, FROM INSIDE", W/2, F+ROOM_H+13, 2.8)
box(0, F, W, F+ROOM_H)
for i, (a, b) in enumerate(edges):
    box(a, F+SILL, b, F+SILL+WINDOW_H)
    box(a+2, F+SILL+2, b-2, F+SILL+WINDOW_H-2)
    text("FIXED" if i == 1 else "OPENS", (a+b)/2, F+SILL+WINDOW_H/2, 1.8)
text("EXIT WINDOW", (edges[0][0]+edges[0][1])/2, F+SILL+WINDOW_H/2-6, 1.8)
box(ROOM_L, F, ROOM_L+INNER, F+ROOM_H)
text("closet", (ROOM_L+INNER+W)/2, F+ROOM_H/2, 1.8)
span((0, F), (0, F+ROOM_H), (-9, 0), 90, PLANS)
span((edges[0][0], F), (edges[0][0], F+SILL), (edges[0][0]-9, 0), 90)
span((edges[0][0], F+SILL), (edges[0][0], F+SILL+WINDOW_H), (edges[0][0]-9, 0), 90)

# 3. closet wall, seen from the room: windows on the left, garage on the right
X = 320
text("3. CLOSET WALL, FROM THE ROOM", X+ROOM_D/2, F+ROOM_H+13, 2.8)
box(X, F, X+ROOM_D, F+ROOM_H)
for s in BIFOLDS:
    box(X+s, F, X+s+BIFOLD_W, F+DOOR_H)
    msp.add_line((X+s+BIFOLD_W/2, F), (X+s+BIFOLD_W/2, F+DOOR_H))
    text("BIFOLD", X+s+BIFOLD_W/2, F+DOOR_H+4, 1.8)
    span((X+s, F), (X+s+BIFOLD_W, F), (0, F-8))
span((X+ROOM_D, F), (X+ROOM_D, F+DOOR_H), (X+ROOM_D+9, 0), 90)

notes(X, ROOM_D+30, [
    "The existing room, empty. Not for construction.",
    "Every size is from 2015 plans, and the house may not match them.",
    "Measure everything before using it.",
    "The plans do not say if sizes are to the studs or the drywall.",
    "The ceiling height is worked out from 10'-0\" floor to floor,",
    "less a 1'-0\" thick floor above.",
    "The closet is 3'-0\" deep counting its front wall, 2'-8\" clear.",
    "How the closet doors divide and fold is a guess.",
    "The room door is 6'-8\" high.",
    "The garage wall is fire-rated: any change in it needs extra care.",
    "The window wall and closet end wall are 8\" concrete",
    "with a 6\" stud wall inside.",
])
save(HERE)
