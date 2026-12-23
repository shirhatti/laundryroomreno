"""Downstairs room: two layouts that open up floor for yoga and dumbbells. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/open_floor.py

The desk and TV stay where they are now. The script stops if anything overlaps.
"""
from itertools import combinations

from room import (CLOSET_OPENINGS, DOOR_FROM_GARAGE, DOOR_W, LEAF, ROOM_D, ROOM_L, WINDOWS,
                  closet_doors, distance, facing, outline, rect, shape)
from drawing import dashed, dim, feet, inches, notes, save, text

DESK = rect(127, 0, 190, 31.5)
TV_X = 81
TV = rect(TV_X-19, 5, TV_X+19, 8)       # 43" TV, a guess
RACK = rect(TV_X-18, 0, TV_X+18, 18)    # space kept under the TV for dumbbells, a guess
MAT = (24, 68)
CLEAR = {
    "exit window": rect(WINDOWS[0][0], ROOM_D-36, WINDOWS[0][1], ROOM_D),
    "room door": rect(0, DOOR_FROM_GARAGE, DOOR_W, DOOR_FROM_GARAGE+DOOR_W),
    **{f"closet {i}": rect(ROOM_L-LEAF, a, ROOM_L, b) for i, (a, b) in enumerate(CLOSET_OPENINGS)},
}

def bike(at):
    p = facing(at, (TV_X, 3))
    return [p(*q) for q in rect(-27.3, -15.35, 27.3, 15.35)]  # Schwinn IC4, maker's listed size

def middle(p):
    return sum(x for x, _ in p)/4, sum(y for _, y in p)/4

def panel(ox, oy, title, bed, bed_name, at, floor=None, mats=(), rack=True, bed_open=None):
    things = {"bed": bed, "desk": DESK, "bike": bike(at)}
    if rack:
        things["dumbbells"] = RACK
    for n, p in things.items():
        assert all(-0.01 <= x <= ROOM_L and -0.01 <= y <= ROOM_D for x, y in p), f"{title}: {n} is outside"
    for (a, p), (b, q) in combinations({**things, **CLEAR}.items(), 2):
        assert (a in CLEAR and b in CLEAR) or distance(p, q) > 0, f"{title}: {a} hits {b}"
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
    shape(TV, ox, oy, color=6, lineweight=50)
    for n, p, c in (("BED", bed, 5), ("DESK", DESK, 3), ("BIKE", things["bike"], 1)):
        shape(p, ox, oy, color=c, lineweight=50)
        x, y = middle(p)
        for i, line in enumerate(bed_name if n == "BED" else (n,)):
            text(line, ox+x, oy+y-4*i, 2.6)
    if rack:
        shape(RACK, ox, oy, color=32, lineweight=50)
        text("DUMBBELLS", ox+TV_X, oy+14, 2.4)
        text("(TV ABOVE)", ox+TV_X, oy+2.5, 2)
    else:
        text("TV", ox+TV_X, oy+13, 2.6)
    print(title, {f"{a}-{b}": round(distance(things[a], {**things, **CLEAR}[b]), 1) for a, b in
          (("bike", "desk"), ("bed", "bike"), ("bed", "room door"), ("bed", "exit window"), ("bike", "closet 1"))})

# Rockler side-mount queen wall bed as an example: 84 wide, 15.875 deep up, 64 out from the wall down.
Y0 = 37
UP, DOWN = rect(0, Y0, 15.875, Y0+84), rect(0, Y0, 64, Y0+84)
AT = (155, 92)
panel(0, 200, "NOW, WITH A QUEEN BED", rect(12, 41, 72, ROOM_D), ("QUEEN BED",), (135, 92), rack=False)
panel(310, 200, "LAYOUT 3. REGULAR BED, PUSHED OVER", rect(0, 41, 60, ROOM_D), ("QUEEN BED",), AT,
      floor=(60, 18, 125, ROOM_D), mats=(72,))
panel(0, 0, "LAYOUT 4. WALL BED ON THE DOOR WALL, UP", UP, ("BED", "UP"), AT,
      floor=(16, 34, 125, ROOM_D), mats=(26, 70), bed_open=DOWN)
panel(310, 0, "LAYOUT 4. WALL BED, DOWN: GUESTS", DOWN, ("BED DOWN", "7'-0\" x 5'-4\""), AT)
notes(0, -22, [
    "Layouts to choose from. Not for construction. Room sizes are from 2015 plans: VERIFY all of them.",
    f"The wall bed is an example, Rockler's side-fold queen: 7'-0\" wide, 5'-8 5/16\" high, 15-7/8\" deep when up. VERIFY against the bed you buy.",
    f"It has {inches(ROOM_D-33-84)} to spare between the room door's opening and the window wall. VERIFY before buying.",
    "The dumbbell space is 36\" x 18\", and the TV is 43\". Both are guesses.",
])
save(__file__)
