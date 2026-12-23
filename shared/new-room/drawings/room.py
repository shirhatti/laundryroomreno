"""ROOM_TITLE drawings. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/ROOM_NAME/drawings/ROOM_NAME.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[3] / "shared"))
from drawing import box, notes, save, size, text

# Room: placeholders, not measurements, all VERIFY. Keep the same as model/main.asm.txt, which is in mm.
ROOM_W = 120
ROOM_D = 120

text("1. ROOM, FROM ABOVE", ROOM_W/2, ROOM_D + 15, 2.8)
box(0, 0, ROOM_W, ROOM_D)
size((0, ROOM_D), (ROOM_W, ROOM_D), (0, ROOM_D+7))
size((0, 0), (0, ROOM_D), (-7, 0), 90)

notes(0, -12, [
    "Concept, not for construction. These sizes are placeholders, not measurements.",
])
save(HERE)
