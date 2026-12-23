"""The downstairs room for the scripts that draw things in it: its sizes, and its outline from above. Units: inches.

X runs from the door wall to the closet, and Y from the garage wall to the windows.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "shared"))
from drawing import dashed, msp, text

# From 2015 plans, all VERIFY. Keep the same as downstairs.py.
ROOM_L, CLOSET_D, ROOM_D, INNER = 216, 36, 124, 4
W = ROOM_L + CLOSET_D
WINDOWS = ((73, 105), (108, 144), (147, 179))  # the first is the exit window
DOOR_FROM_GARAGE, DOOR_W = 3, 30
CLOSET_OPENINGS = ((8, 56), (68, 116))
LEAF = 24  # how far an open bifold leaf reaches into the room, a guess
COLS, ROWS = 4, 3  # sectors
COL, ROW = ROOM_L / COLS, ROOM_D / ROWS

def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

def shape(points, ox=0, oy=0, **k):
    msp.add_lwpolyline([(ox+x, oy+y) for x, y in points], close=True, dxfattribs=k)

def outline(ox=0, oy=0):
    """Walls, windows and the room door's swing. The closet openings are left open."""
    d0, d1 = DOOR_FROM_GARAGE, DOOR_FROM_GARAGE + DOOR_W
    walls = [(-INNER, 0, 0, d0), (-INNER, d1, 0, ROOM_D), (-INNER, -6, W, 0), (W, -6, W+14, ROOM_D+14),
             (-INNER, ROOM_D, WINDOWS[0][0], ROOM_D+14), (WINDOWS[-1][1], ROOM_D, W, ROOM_D+14)]
    for a, b in WINDOWS:
        walls += [(a, ROOM_D, b, ROOM_D+14), (a, ROOM_D+7, b, ROOM_D+10)]
    for a, b in ((0, 8), (56, 68), (116, ROOM_D)):
        walls.append((ROOM_L, a, ROOM_L+INNER, b))
    for w in walls:
        shape(rect(*w), ox, oy)
    msp.add_line((ox, oy+d0), (ox+DOOR_W, oy+d0))
    msp.add_arc((ox, oy+d0), DOOR_W, 0, 90, dxfattribs=dashed)

def closet_doors(ox=0, oy=0):
    """The space the closet doors need to open."""
    for a, b in CLOSET_OPENINGS:
        shape(rect(ROOM_L-LEAF, a, ROOM_L, b), ox, oy, **dashed)

def sectors(ox=0, oy=0, h=14, spots={}):
    """The lettered grid. `spots` moves a letter off the middle of its sector: {"I": (x, y)}."""
    for i in range(1, COLS):
        msp.add_line((ox+i*COL, oy), (ox+i*COL, oy+ROOM_D), dxfattribs={"color": 5, **dashed})
    for i in range(1, ROWS):
        msp.add_line((ox, oy+i*ROW), (ox+ROOM_L, oy+i*ROW), dxfattribs={"color": 5, **dashed})
    for i, letter in enumerate("ABCDEFGHIJKL"):
        row, col = divmod(i, COLS)
        x, y = spots.get(letter, ((col+0.5)*COL, ROOM_D-(row+0.5)*ROW))
        text(letter, ox+x, oy+y, h)
