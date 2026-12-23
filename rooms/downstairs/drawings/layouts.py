"""Downstairs room: layouts to choose from for a gym, guest room and office. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/layouts.py

Two layouts, each with the wall bed up and down. The script stops if anything overlaps.
"""
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3] / "shared"))
from drawing import dashed, dim, feet, inches, left, msp, notes, save, text

# The room, from 2015 plans, all VERIFY. Keep the same as downstairs.py.
ROOM_L, CLOSET_D, ROOM_D, INNER = 216, 36, 124, 4
WINDOWS = ((73, 105), (108, 144), (147, 179))
DOOR_FROM_GARAGE, DOOR_W = 3, 30
CLOSET_OPENINGS = ((8, 56), (68, 116))  # from the garage wall
LEAF = 24  # how far an open bifold leaf reaches into the room, a guess

DESK = (63, 31.5)       # given by the owner
BIKE = (54.6, 30.7)     # Schwinn IC4, maker's listed size
# Example wall beds, both Rockler queen kits. VERIFY against the bed that is bought.
SIDE_BED = dict(w=84, up=15.875, down=64, h="5'-8 5/16\"", name="side-fold queen wall bed")
END_BED = dict(w=64.75, up=17, down=89.125, h="7'-1 5/8\"", name="end-fold queen wall bed")

DESK_1 = (5, ROOM_D - DESK[1], 5 + DESK[0], ROOM_D)
DESK_2 = (108, ROOM_D - DESK[1], 108 + DESK[0], ROOM_D)
KEEP_CLEAR = {
    "room door": (0, DOOR_FROM_GARAGE, DOOR_W, DOOR_FROM_GARAGE + DOOR_W),
    "exit window": (WINDOWS[0][0], ROOM_D - 36, WINDOWS[0][1], ROOM_D),
    **{f"closet doors {i}": (ROOM_L - LEAF, a, ROOM_L, b) for i, (a, b) in enumerate(CLOSET_OPENINGS)},
}

def overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

def panel(ox, oy, title, bed, bed_x, bike_x, down):
    def box(r, **k):
        msp.add_lwpolyline([(ox+r[0], oy+r[1]), (ox+r[2], oy+r[1]), (ox+r[2], oy+r[3]), (ox+r[0], oy+r[3])],
                           close=True, dxfattribs=k)
    def label(r, *lines):
        for i, s in enumerate(lines):
            text(s, ox+(r[0]+r[2])/2, oy+(r[1]+r[3])/2 + 2*(len(lines)-1) - 4*i, 2.6)
    def gap(p, q, base, angle, s):
        dim((ox+p[0], oy+p[1]), (ox+q[0], oy+q[1]), (ox+base[0], oy+base[1]), angle, s)

    reach = bed["down"] if down else bed["up"]
    bed_r = (bed_x, 0, bed_x + bed["w"], reach)
    bike = (bike_x, 4, bike_x + BIKE[0], 4 + BIKE[1])
    things = {"bed": bed_r, "bike": bike, "desk 1": DESK_1, "desk 2": DESK_2}
    for (n, a), (m, b) in combinations(things.items(), 2):
        assert not overlap(a, b), f"{title}: {n} hits {m}"
    for n, a in things.items():
        assert a[0] >= 0 and a[1] >= 0 and a[2] <= ROOM_L and a[3] <= ROOM_D, f"{title}: {n} is outside"
        for m, b in KEEP_CLEAR.items():
            assert not overlap(a, b), f"{title}: {n} blocks {m}"

    text(title, ox+ROOM_L/2, oy+ROOM_D+24, 4)
    W = ROOM_L + CLOSET_D
    # room outline, with the door and closet openings left open
    d0, d1 = DOOR_FROM_GARAGE, DOOR_FROM_GARAGE + DOOR_W
    for a, b in ((0, d0), (d1, ROOM_D)):
        box((-INNER, a, 0, b))
    box((-INNER, -6, W, 0))
    for a, b in ((-INNER, WINDOWS[0][0]), (WINDOWS[-1][1], W)):
        box((a, ROOM_D, b, ROOM_D+14))
    for a, b in WINDOWS:
        box((a, ROOM_D, b, ROOM_D+14))
        box((a, ROOM_D+7, b, ROOM_D+10))
    box((W, -6, W+14, ROOM_D+14))
    for a, b in ((0, 8), (56, 68), (116, ROOM_D)):
        box((ROOM_L, a, ROOM_L+INNER, b))
    text("CLOSET", ox+ROOM_L+20, oy+ROOM_D/2, 2.6)
    text("GARAGE", ox+W/2, oy-11, 2.6)
    msp.add_arc((ox, oy+d0), DOOR_W, 0, 90, dxfattribs=dashed)
    msp.add_line((ox, oy+d0), (ox+DOOR_W, oy+d0))
    for a, b in CLOSET_OPENINGS:
        box((ROOM_L-LEAF, a, ROOM_L, b), **dashed)
    text("EXIT", ox+89, oy+ROOM_D-8, 2.6)
    text("WINDOW", ox+89, oy+ROOM_D-12, 2.6)
    text("CLEAR", ox+89, oy+ROOM_D-16, 2.6)
    # furniture
    box(bed_r, color=5, lineweight=50)
    if down:
        label(bed_r, "BED DOWN", f"{feet(bed['w'])} x {feet(bed['down'])}")
    else:
        label(bed_r, "BED UP", f"{inches(bed['up'])} deep")
        box((bed_x, 0, bed_x+bed["w"], bed["down"]), color=5, **dashed)
    for r, n in ((DESK_1, "DESK 1"), (DESK_2, "DESK 2")):
        box(r, color=3, lineweight=50)
        label(r, n, '63" x 31-1/2"')
    box(bike, color=1, lineweight=50)
    label(bike, "BIKE", '54.6" x 30.7"')
    # clear floor
    front = ROOM_D - DESK[1]
    x = DESK_2[0] + 6 if bed is SIDE_BED else 160
    if front - reach > 12:
        gap((x, reach), (x, front), (x, 0), 90, inches(front - reach) + " VERIFY")
    else:  # too tight for a dimension
        text(f"{inches(front - reach)} to desk, VERIFY", ox+(bed_r[0]+bed_r[2])/2, oy+reach-5)
    gap((DESK_1[2], front), (DESK_2[0], front), (0, front-5), 0, inches(DESK_2[0] - DESK_1[2]) + " VERIFY")
    print(f"{title}: bed to desks {front - reach:.2f}, bike to closet {ROOM_L - bike[2]:.1f}")

ONE = dict(bed=SIDE_BED, bed_x=34, bike_x=122)
TWO = dict(bed=END_BED, bed_x=118, bike_x=36)
panel(0, 200, "LAYOUT 1. SIDE-FOLD BED, UP: DESKS AND BIKE IN USE", down=False, **ONE)
panel(310, 200, "LAYOUT 1. SIDE-FOLD BED, DOWN: GUESTS", down=True, **ONE)
panel(0, 0, "LAYOUT 2. END-FOLD BED, UP: DESKS AND BIKE IN USE", down=False, **TWO)
panel(310, 0, "LAYOUT 2. END-FOLD BED, DOWN: GUESTS", down=True, **TWO)
notes(0, -30, [
    "Layouts to choose from. Not for construction. Room sizes are from 2015 plans: VERIFY all of them.",
    f"Beds are examples: 1 is {feet(SIDE_BED['w'])} wide and {SIDE_BED['h']} high, 2 is {feet(END_BED['w'])} wide and {END_BED['h']} high. VERIFY against the bed you buy.",
    "The bed fixes to the garage wall, which is fire-rated: fix it from the room side only, and check the method with the contractor.",
    "Dashed boxes at the closet show the space its doors need, which is a guess. The dashed arc is the room door.",
])
save(HERE)
