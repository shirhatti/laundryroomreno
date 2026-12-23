"""Downstairs room: how it is set up now, with a regular queen bed added. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/current.py

Places come from the owner's description by sector, not from measuring: VERIFY.
Keep them the same as the frames in model/main.asm.txt. The script stops if anything overlaps.
"""
from itertools import combinations
from math import hypot

from room import (CLOSET_OPENINGS, DOOR_FROM_GARAGE, DOOR_W, LEAF, ROOM_D, ROOM_L, W, WINDOWS,
                  closet_doors, outline, rect, sectors, shape)
from drawing import dim, inches, msp, notes, save, text

BED_X, BED_W, BED_L = 12, 60, 83        # queen mattress, 60 x 80, and a 3" headboard (a guess)
DESK_X, DESK = 127, (63, 31.5)
BIKE_AT, BIKE = (135, 92), (54.6, 30.7)  # its middle, and the maker's listed size
TV_X, TV_W = 81, 38                      # a 43" TV, a guess
TV = (TV_X - TV_W/2, 5, TV_X + TV_W/2, 8)

# The bike points at the TV.
dx, dy = TV_X - BIKE_AT[0], 3 - BIKE_AT[1]
ux, uy = dx / hypot(dx, dy), dy / hypot(dx, dy)
def on_bike(along, across):
    return (BIKE_AT[0] + along*ux - across*uy, BIKE_AT[1] + along*uy + across*ux)

bed = rect(BED_X, ROOM_D - BED_L, BED_X + BED_W, ROOM_D)
desk = rect(DESK_X, 0, DESK_X + DESK[0], DESK[1])
l, w = BIKE[0]/2, BIKE[1]/2
bike = [on_bike(*p) for p in ((-l, -w), (l, -w), (l, w), (-l, w))]
exit_window = rect(WINDOWS[0][0], ROOM_D - 36, WINDOWS[0][1], ROOM_D)
door = rect(0, DOOR_FROM_GARAGE, DOOR_W, DOOR_FROM_GARAGE + DOOR_W)
closets = [rect(ROOM_L - LEAF, a, ROOM_L, b) for a, b in CLOSET_OPENINGS]

def distance(a, b):
    """Between two convex shapes; 0 or less if they overlap."""
    def edges(p):
        return list(zip(p, p[1:] + p[:1]))
    best = -1e9
    for (x0, y0), (x1, y1) in edges(a) + edges(b):  # separating axes
        n = hypot(x1-x0, y1-y0)
        nx, ny = (y1-y0)/n, -(x1-x0)/n
        pa, pb = [x*nx+y*ny for x, y in a], [x*nx+y*ny for x, y in b]
        best = max(best, min(pb)-max(pa), min(pa)-max(pb))
    if best <= 0:
        return best
    def to_edge(p, e):
        (x0, y0), (x1, y1) = e
        t = max(0, min(1, ((p[0]-x0)*(x1-x0) + (p[1]-y0)*(y1-y0)) / ((x1-x0)**2 + (y1-y0)**2)))
        return hypot(p[0]-x0-t*(x1-x0), p[1]-y0-t*(y1-y0))
    return min([to_edge(p, e) for p in a for e in edges(b)] + [to_edge(p, e) for p in b for e in edges(a)])

things = {"bed": bed, "desk": desk, "bike": bike, "tv": rect(*TV)}
clear = {"exit window": exit_window, "room door": door, "closet door 1": closets[0], "closet door 2": closets[1]}
for name, p in things.items():
    assert all(0 <= x <= ROOM_L and 0 <= y <= ROOM_D for x, y in p), f"{name} is outside"
for (a, p), (b, q) in combinations({**things, **clear}.items(), 2):
    if not (a in clear and b in clear):
        assert distance(p, q) > 0, f"{a} hits {b}"
for a, b in (("bed", "bike"), ("bike", "desk"), ("bed", "tv"), ("bed", "room door"), ("bike", "exit window"), ("bed", "exit window"), ("desk", "closet door 1")):
    print(f"{a} to {b}: {distance(things[a], {**things, **clear}[b]):.1f}")

text("DOWNSTAIRS ROOM NOW, WITH A QUEEN BED ADDED", W/2, ROOM_D+34, 5)
outline()
closet_doors()
sectors(h=5, spots={"A": (5, 119), "B": (99, 90), "C": (158, 118), "D": (189, 103), "E": (5, 62), "F": (89, 62),
                    "G": (113, 47), "H": (180, 62), "I": (48, 22), "J": (60, 30), "K": (113, 20), "L": (204, 4)})
text("M", ROOM_L+20, ROOM_D/2-7, 5)
for (a, b), name in zip(WINDOWS, ("EXIT WINDOW", "WINDOW", "WINDOW")):
    text(name, (a+b)/2, ROOM_D+19, 3)
text("DOOR", -13, DOOR_FROM_GARAGE + DOOR_W/2, 3.5)
text("GARAGE WALL", ROOM_L/2, -12, 3.5)
text("CLOSET", ROOM_L+20, ROOM_D/2+2, 3.5)
shape(bed, color=5, lineweight=50)
msp.add_line((BED_X, ROOM_D-3), (BED_X+BED_W, ROOM_D-3), dxfattribs={"color": 5})
text("QUEEN BED", BED_X+BED_W/2, 92, 3.5)
text('60" x 80" + HEADBOARD', BED_X+BED_W/2, 75, 2.6)
shape(desk, color=3, lineweight=50)
text("DESK", DESK_X+DESK[0]/2, 19, 3.5)
text('63" x 31-1/2"', DESK_X+DESK[0]/2, 13, 2.6)
shape(bike, color=1, lineweight=50)
text("BIKE", BIKE_AT[0], BIKE_AT[1]+2, 3.5)
text('54.6" x 30.7"', BIKE_AT[0], BIKE_AT[1]-3, 2.2)
nose = on_bike(l, 0)
tip = on_bike(l+14, 0)
msp.add_line(nose, tip, dxfattribs={"color": 1})
for side in (-2.5, 2.5):
    msp.add_line(tip, on_bike(l+9, side), dxfattribs={"color": 1})
shape(rect(*TV), color=6, lineweight=50)
msp.add_line((TV_X, 0), (TV_X, TV[1]), dxfattribs={"color": 6})
text("TV", TV_X, 12, 3.5)
def gap(p, q, base, angle):
    d = abs(q[0]-p[0]) if angle == 0 else abs(q[1]-p[1])
    dim(p, q, base, angle, inches(d) + " VERIFY")
gap((BED_X+20, 0), (BED_X+20, ROOM_D-BED_L), (BED_X+24, 0), 90)
low = min(bike, key=lambda p: p[1])
gap((low[0], DESK[1]), low, (148, 0), 90)
notes(0, -24, [
    "Not for construction. Places are from a description by sector, not measured: VERIFY all of them.",
    "Room sizes are from 2015 plans: VERIFY. The TV's size and height and the headboard's thickness are guesses.",
    "Dashed boxes at the closet show the space its doors need, which is a guess.",
])
save(__file__)
