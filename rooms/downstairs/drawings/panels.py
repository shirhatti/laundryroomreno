"""Draws one layout of the downstairs room, for the sheets that compare them. Units: inches.

It stops the script if anything overlaps.
"""
from itertools import combinations

from room import (CLOSET_OPENINGS, DOOR_FROM_GARAGE, DOOR_W, LEAF, ROOM_D, ROOM_L, WINDOWS,
                  closet_doors, distance, facing, outline, rect, shape)
from drawing import dashed, dim, feet, text

DESK = rect(127, 0, 190, 31.5)
TV_X = 81
TV = rect(TV_X-19, 5, TV_X+19, 8)       # 43" TV, a guess
RACK = rect(88, 0, 124, 18)             # space for dumbbells, a guess, clear of the way in when a wall bed is down
MAT = (24, 68)
CLEAR = {
    "exit window": rect(WINDOWS[0][0], ROOM_D-36, WINDOWS[0][1], ROOM_D),
    "room door": rect(0, DOOR_FROM_GARAGE, DOOR_W, DOOR_FROM_GARAGE+DOOR_W),
    **{f"closet {i}": rect(ROOM_L-LEAF, a, ROOM_L, b) for i, (a, b) in enumerate(CLOSET_OPENINGS)},
}

def bike(at, target):
    p = facing(at, target)
    return [p(*q) for q in rect(-27.3, -15.35, 27.3, 15.35)]  # Schwinn IC4, maker's listed size

def middle(p):
    return sum(x for x, _ in p)/4, sum(y for _, y in p)/4

def panel(ox, oy, title, bed, bed_name, at, floor=None, mats=(), rack=RACK, bed_open=None, tv=TV, over=(), desk=DESK):
    """`over` names pairs, such as ("bed", "exit window"), that are known to overlap."""
    things = {"bed": bed, "bike": bike(at, middle(tv))}
    if desk:
        things["desk"] = desk
    if rack:
        things["dumbbells"] = rack
    for n, p in things.items():
        assert all(-0.01 <= x <= ROOM_L and -0.01 <= y <= ROOM_D for x, y in p), f"{title}: {n} is outside"
    for (a, p), (b, q) in combinations({**things, **CLEAR}.items(), 2):
        assert (a in CLEAR and b in CLEAR) or (a, b) in over or distance(p, q) > 0, f"{title}: {a} hits {b}"
    if floor:
        for n, p in things.items():
            assert distance(p, rect(*floor)) > -0.01, f"{title}: {n} is on the open floor"
    text(title, ox+ROOM_L/2, oy+ROOM_D+24, 4)
    outline(ox, oy)
    closet_doors(ox, oy)
    text("EXIT WINDOW", ox+89, oy+ROOM_D+18, 2.4)
    text("CLOSET", ox+ROOM_L+20, oy+ROOM_D/2, 2.6)
    if floor:
        shape(rect(*floor), ox, oy, color=30, **dashed)
        x0, y0, x1, y1 = floor
        dim((ox+x0, oy+y0), (ox+x1, oy+y0), (ox, oy+y1-10), 0, feet(x1-x0)+" VERIFY")
        dim((ox+x1, oy+y0), (ox+x1, oy+y1), (ox+x1-5, oy), 90, feet(y1-y0)+" VERIFY")
        for x in mats:
            m = rect(x, 40, x+MAT[0], 40+MAT[1])
            shape(m, ox, oy, color=30)
            text("MAT", ox+x+12, oy+74, 2.6)
    if bed_open:
        shape(bed_open, ox, oy, color=5, **dashed)
    shape(tv, ox, oy, color=6, lineweight=50)
    for n, p, c in (("BED", bed, 5), ("DESK", desk, 3), ("BIKE", things["bike"], 1)):
        if not p:
            continue
        shape(p, ox, oy, color=c, lineweight=50)
        x, y = middle(p)
        for i, line in enumerate(bed_name if n == "BED" else (n,)):
            text(line, ox+x, oy+y-4*i, 2.6)
    if rack:
        shape(rack, ox, oy, color=32, lineweight=50)
        text("DUMBBELLS", ox+middle(rack)[0], oy+14, 2.4)
    x, y = middle(tv)
    if rack and distance(rack, tv) <= 0:
        text("TV", ox+x, oy+(21 if abs(middle(rack)[0]-x) < 12 else 13), 2.6)
    else:
        text("TV", ox+x, oy+(y+6 if y < ROOM_D/2 else y-6), 2.6)
    print(title, {f"{a}-{b}": round(distance(things[a], {**things, **CLEAR}[b]), 1) for a, b in
          (("bike", "desk"), ("bed", "desk"), ("bed", "bike"), ("bed", "room door"), ("bed", "exit window"), ("bike", "closet 0"), ("bike", "closet 1"), ("bike", "dumbbells"), ("bed", "dumbbells")) if a in things and b in {**things, **CLEAR}})

# Rockler side-mount queen wall bed as an example, on the door wall: 84 wide, 15.875 deep up, 64 out from the wall down.
def wall_bed(y0):
    return rect(0, y0, 15.875, y0+84), rect(0, y0, 64, y0+84)
