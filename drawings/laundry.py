"""Laundry closet plan. Units: inches. Values marked VERIFY are guesses.
Run: pip install ezdxf matplotlib && python laundry.py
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
DRYER_D = 30.125     # assumes LG DLEX4000W
DOOR_OPEN_D = 55     # washer depth, door open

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
text("2 folding pocket doors (verify type)", ROOM_W/2, -3)

appliance(SIDE_GAP, DRYER_D, "DRYER")
appliance(ROOM_W - SIDE_GAP - APPL_W, WASHER_D, "WASHER")

# washer door reach
x = ROOM_W - SIDE_GAP - APPL_W
reach = ROOM_D - REAR_GAP - DOOR_OPEN_D
msp.add_line((x, reach), (x + APPL_W, reach), dxfattribs=dashed)
text("washer door open", x + APPL_W/2, reach - 3)

dim((0, ROOM_D), (ROOM_W, ROOM_D), base=(0, ROOM_D+7), label='<>" VERIFY')
dim((0, 0), (0, ROOM_D), base=(-7, 0), angle=90, label='<>" VERIFY')
dim((ROOM_W, ROOM_D), (ROOM_W, ROOM_D-REAR_GAP), base=(ROOM_W+7, 0), angle=90)

doc.saveas("laundry.dxf")
matplotlib.qsave(msp, "laundry.pdf", bg="#FFFFFF")
matplotlib.qsave(msp, "laundry.png", bg="#FFFFFF", dpi=150)
