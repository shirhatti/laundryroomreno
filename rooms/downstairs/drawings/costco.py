"""Downstairs room: a layout around Costco's Adelaide wall bed, whose built-in desk replaces the desk there now. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/costco.py
"""
from panels import panel
from room import ROOM_D, rect
from drawing import notes, save

# Adelaide Queen Murphy Bed with Desk, landscape, Costco item 2062366. Costco's sizes.
WIDE, UP, DOWN = 84.8, 34.8, 68.11
Y = 34
AT = (160, 23)  # the bike, by the garage wall and facing the TV
panel(0, 0, "LAYOUT 7. COSTCO WALL BED UP, WITH ITS DESK", rect(0, Y, UP, Y+WIDE), ("BED UP", "AND DESK"), AT,
      floor=(35, 45, 190, ROOM_D), mats=(74, 112), bed_open=rect(0, Y, DOWN, Y+WIDE), desk=None)
panel(310, 0, "LAYOUT 7. COSTCO WALL BED DOWN: GUESTS", rect(0, Y, DOWN, Y+WIDE), ("BED DOWN", "84.8\" x 68.1\""), AT, desk=None)
notes(0, -22, [
    "Layout to choose from. Not for construction. Room sizes are from 2015 plans: VERIFY all of them.",
    "The bed is the Adelaide Queen Murphy Bed with Desk, landscape, Costco item 2062366. VERIFY its sizes before buying.",
    "Its desk replaces the one there now. A chair behind it takes some of the open floor.",
    "The TV stays on the garage wall, and has to swivel to face the bike. The TV's size and the dumbbell space are guesses.",
])
save(__file__)
