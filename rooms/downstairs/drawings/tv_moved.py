"""Downstairs room: the bed turned with its head on the door wall, and the TV moved. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/tv_moved.py
"""
from panels import panel, wall_bed
from room import ROOM_D, rect
from drawing import notes, save

AT = (155, 92)
panel(0, 200, "LAYOUT 5. REGULAR BED, HEAD ON THE DOOR WALL", rect(0, 34, 83, 94), ("QUEEN BED",), AT,
      floor=(83, 18, 125, ROOM_D), mats=(92,), rack=None, over=[("bed", "exit window")])
UP, DOWN = wall_bed(37)
panel(310, 200, "LAYOUT 4, TO COMPARE. TV WHERE IT IS NOW", UP, ("BED", "UP"), AT,
      floor=(16, 34, 125, ROOM_D), mats=(26, 70), bed_open=DOWN)
# The TV goes on the window wall. The bed shifts 3 inches toward the door, to fold down past it.
TV = rect(20, 117.5, 58, 120.5)
UP, DOWN = wall_bed(34)
AT = (158, 104)
panel(0, 0, "LAYOUT 6. WALL BED UP, TV ON THE WINDOW WALL", UP, ("BED", "UP"), AT,
      floor=(16, 34, 128, ROOM_D), mats=(26, 70), bed_open=DOWN, tv=TV)
panel(310, 0, "LAYOUT 6. WALL BED DOWN: GUESTS", DOWN, ("BED DOWN", "7'-0\" x 5'-4\""), AT, tv=TV)
notes(0, -22, [
    "Layouts to choose from. Not for construction. Room sizes are from 2015 plans: VERIFY all of them.",
    "Layout 5: the bed is 30\" off the window wall and reaches 10\" across the exit window. Its dumbbells would go in the closet.",
    "Layout 6: the TV has to sit within 6-1/2\" of the wall while the bed folds. VERIFY with the TV, its mount and the bed you buy.",
    "Layout 6: the wall bed is 1\" from the room door's opening, so door trim could be in its way. VERIFY.",
    "The wall bed is an example, Rockler's side-fold queen. The TV is 43\", and the dumbbell space is 36\" x 18\". Both are guesses.",
])
save(__file__)
