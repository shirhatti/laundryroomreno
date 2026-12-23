"""Downstairs room: two layouts that open up floor for yoga and dumbbells. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/open_floor.py

The desk and TV stay where they are now.
"""
from panels import panel, wall_bed
from room import ROOM_D, rect
from drawing import inches, notes, save

UP, DOWN = wall_bed(37)
AT = (155, 92)
panel(0, 200, "NOW, WITH A QUEEN BED", rect(12, 41, 72, ROOM_D), ("QUEEN BED",), (135, 92), rack=None)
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
