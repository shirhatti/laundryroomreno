"""Downstairs room: two layouts with the head of the bed on the garage wall in K and L, and the desk under the windows in C and D. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/garage_wall_bed.py
"""
from panels import panel
from room import ROOM_D, rect
from drawing import notes, save

AT = (29, 92)  # the bike, in A and E and facing the TV
RACK = rect(63, 0, 99, 18)  # dumbbells, under the TV
REST = dict(at=AT, rack=RACK)

# The desk is as far left as C goes, to leave its left end clear of the bed.
panel(0, 0, "LAYOUT 8. REGULAR BED, HEAD ON THE GARAGE WALL", rect(130, 0, 190, 83), ("BED", "60\" x 83\""), **REST,
      floor=(58, 36, 107, ROOM_D), mats=(70.5,), desk=rect(108, ROOM_D-31.5, 171, ROOM_D))

# Rockler I-Semble end-fold queen as an example: 64.75 wide, 17 deep up, 89.125 out from the wall down.
LEFT, RIGHT = 125.25, 190
DESK = rect(127, ROOM_D-31.5, 190, ROOM_D)
FLOOR = dict(floor=(58, 36, 125, ROOM_D), mats=(64, 94))
panel(310, 0, "LAYOUT 9. FOLD-DOWN BED, UP: DESK IN USE", rect(LEFT, 0, RIGHT, 17), ("BED UP",), **REST, **FLOOR,
      bed_open=rect(LEFT, 0, RIGHT, 89.125), desk=DESK)
panel(620, 0, "LAYOUT 9. FOLD-DOWN BED, DOWN: GUESTS", rect(LEFT, 0, RIGHT, 89.125), ("BED DOWN", "64.75\" x 89.1\""), **REST, **FLOOR, desk=DESK)
notes(0, -22, [
    "Layouts to choose from. Not for construction. Room sizes are from 2015 plans: VERIFY all of them.",
    "8: 9-1/2\" is left between the bed and the desk. Only the desk's left 22\" is clear of the bed for a chair.",
    "9: about 6'-3\" is left behind the desk with the bed up, and 3-3/8\" with it down, so the desk cannot be used while guests stay.",
    "9: the bed is an example, a Rockler I-Semble end-fold queen. VERIFY against the bed you buy. The garage wall is fire-rated: check how to fix a bed to it.",
    "The TV stays where it is. The TV's size, the dumbbell space and the regular bed's 3\" headboard are guesses.",
])
save(__file__)
