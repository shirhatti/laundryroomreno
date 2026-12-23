"""Downstairs room: a lettered grid for saying where things are. Units: inches.
Run: pip install ezdxf matplotlib && python rooms/downstairs/drawings/sectors.py
"""
from room import DOOR_FROM_GARAGE, DOOR_W, ROOM_D, ROOM_L, W, WINDOWS, outline, sectors
from drawing import left, save, text

text("DOWNSTAIRS ROOM SECTORS, FROM ABOVE", W/2, ROOM_D+34, 5)
outline()
for (a, b), name in zip(WINDOWS, ("EXIT WINDOW", "WINDOW", "WINDOW")):
    text(name, (a+b)/2, ROOM_D+19, 3)
text("DOOR", -13, DOOR_FROM_GARAGE + DOOR_W/2, 3.5)
text("GARAGE WALL", ROOM_L/2, -12, 3.5)
text("CLOSET", ROOM_L+20, ROOM_D/2+4, 3.5)
sectors(spots={"I": (41, 20.7)})  # clear of the door's swing
text("M", ROOM_L+20, ROOM_D/2-10, 14)
left("Each sector is about 4'-6\" x 3'-5\", VERIFY. The bike takes up about one, a desk a little more than one.", 0, -24, 3)
left("From the doorway, the windows are on your left, the garage wall on your right and the closet straight ahead.", 0, -30, 3)
save(__file__)
