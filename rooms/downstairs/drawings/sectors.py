"""Downstairs room: a lettered grid for saying where things are. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/sectors.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3] / "shared"))
from drawing import box, dashed, left, msp, save, text

# The room, from 2015 plans, all VERIFY. Keep the same as downstairs.py.
ROOM_L, CLOSET_D, ROOM_D, INNER = 216, 36, 124, 4
WINDOWS = ((73, 105, "EXIT WINDOW"), (108, 144, "WINDOW"), (147, 179, "WINDOW"))
DOOR_FROM_GARAGE, DOOR_W = 3, 30
CLOSET_OPENINGS = ((8, 56), (68, 116))  # from the garage wall
W = ROOM_L + CLOSET_D
COLS, ROWS = 4, 3
CW, RH = ROOM_L / COLS, ROOM_D / ROWS

text("DOWNSTAIRS ROOM SECTORS, FROM ABOVE", W/2, ROOM_D+34, 5)
# walls
d0, d1 = DOOR_FROM_GARAGE, DOOR_FROM_GARAGE + DOOR_W
box(-INNER, 0, 0, d0)
box(-INNER, d1, 0, ROOM_D)
box(-INNER, -6, W, 0)
box(W, -6, W+14, ROOM_D+14)
box(-INNER, ROOM_D, WINDOWS[0][0], ROOM_D+14)
box(WINDOWS[-1][1], ROOM_D, W, ROOM_D+14)
for a, b, name in WINDOWS:
    box(a, ROOM_D, b, ROOM_D+14)
    box(a, ROOM_D+7, b, ROOM_D+10)
    text(name, (a+b)/2, ROOM_D+19, 3)
for a, b in ((0, 8), (56, 68), (116, ROOM_D)):
    box(ROOM_L, a, ROOM_L+INNER, b)
msp.add_line((0, d0), (DOOR_W, d0))
msp.add_arc((0, d0), DOOR_W, 0, 90, dxfattribs=dashed)
text("DOOR", -13, (d0+d1)/2, 3.5)
text("GARAGE WALL", ROOM_L/2, -12, 3.5)
text("CLOSET", ROOM_L+20, ROOM_D/2+4, 3.5)
# grid
for i in range(1, COLS):
    msp.add_line((i*CW, 0), (i*CW, ROOM_D), dxfattribs={"color": 5, **dashed})
for i in range(1, ROWS):
    msp.add_line((0, i*RH), (ROOM_L, i*RH), dxfattribs={"color": 5, **dashed})
letters = iter("ABCDEFGHIJKL")
for row in range(ROWS):
    for col in range(COLS):
        nudge = 14 if (row, col) == (2, 0) else 0  # clear of the door's swing
        text(next(letters), (col+0.5)*CW + nudge, ROOM_D-(row+0.5)*RH, 14)
text("M", ROOM_L+20, ROOM_D/2-10, 14)
left("Each sector is about 4'-6\" x 3'-5\", VERIFY. The bike takes up about one, a desk a little more than one.", 0, -24, 3)
left("From the doorway, the windows are on your left, the garage wall on your right and the closet straight ahead.", 0, -30, 3)
save(HERE)
