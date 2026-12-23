# Downstairs room

The room and its closet as they are drawn on 2015 plans. It will be a gym, guest room and office. The 3D model shows it as it is set up now with a queen bed added, and layouts 1 to 9 below. What differs is in `model/`: `two_desks_side/` (1), `two_desks_end/` (2), `regular_bed/` (3), `wall_bed/` (4), `flipped_bed/` (5), `tv_moved/` (6), `costco/` (7), `garage_bed/` (8) and `garage_fold/` (9). `drawings/downstairs.pdf` shows it empty.

**[Open the 3D viewer](https://shirhatti.github.io/laundryroomreno/downstairs/)** · [Drawings (PDF)](drawings/downstairs.pdf) · [Drawings (DXF)](drawings/downstairs.dxf)

[![3D model of the downstairs room](../../docs/downstairs/preview.png)](https://shirhatti.github.io/laundryroomreno/downstairs/)

> **Do not build from this.** Every size comes from 2015 plans. Nobody has measured the room, and the house may not match them: VERIFY.

## What the plans show

| | |
|---|---|
| Room | 18'-0" to the closet's front wall, by 10'-4" |
| Ceiling | 9'-0", worked out from 10'-0" floor to floor and a 1'-0" thick floor above |
| Closet | 3'-0" deep, counting its 4" front wall, so about 2'-8" clear |
| Closet doors | Two bifold sets, each 4'-0" x 6'-8". The number of leaves and the side they fold to are guesses. |
| Windows | Three side by side, 2'-8", 3'-0" and 2'-8" wide, with 3" posts between them. All are 4'-0" high, with sills 3'-0" off the floor. The outer two open. The left one, seen from inside, is the emergency exit window, so it has to stay clear. |
| Door | 2'-6" x 6'-8", opening into the room |

## Sectors

Letters A to M name parts of the room, as shown in [`drawings/sectors.pdf`](drawings/sectors.pdf). A to D run along the windows starting at the door end, E to H across the middle, and I to L along the garage wall. The door opens into I, and M is the closet.

## Current setup

Drawn in [`drawings/current.pdf`](drawings/current.pdf) from the owner's description by sector. Nothing is measured: VERIFY.

- **Desk:** against the garage wall in K and L.
- **TV:** on a swivel mount on the garage wall in J. Its size is a guess.
- **Bike:** in C and a little of G, facing the TV.
- **Queen bed, added:** a regular bed, headboard against the window wall in A and B, foot in E and F. It is drawn just clear of the exit window, by 1", so it cannot move further toward it.

`drawings/current.py` and the frames in `model/main.asm.txt` hold the same places. Change them together.

## Walls

What each type is made of is in [`shared/house.md`](../../shared/house.md).

- Window wall, and the end wall behind the closet: concrete with a stud wall inside, 14" thick as drawn.
- Wall opposite the windows: shared with the garage and fire-rated.
- Door wall, and the closet's front wall: ordinary interior walls.

## Options and open questions

The room needs a queen bed, a 63" x 31-1/2" desk (a second is not confirmed), a Schwinn IC4 bike, 54.6" x 30.7", dumbbells, and open floor for yoga and stretching. None of these layouts is picked.

In [`drawings/open_floor.pdf`](drawings/open_floor.pdf), with the desk and TV where they are now:

- **Layout 3, regular bed pushed over:** the bed goes against the door wall and the bike moves toward the closet. Leaves about 5'-5" x 8'-10" open.
- **Layout 4, side-fold wall bed on the door wall:** leaves about 9'-1" x 7'-6" open with the bed up. It stays off the fire-rated garage wall, but has only 7" to spare between the door's opening and the window wall.
- Both keep a 36" x 18" space on the garage wall, between the TV and the desk, for dumbbells.

In [`drawings/tv_moved.pdf`](drawings/tv_moved.pdf):

- **Layout 5, regular bed with its head on the door wall:** reaches 10" across the exit window, 30" back from it, and leaves about 3'-6" x 8'-10" open. No floor space for dumbbells.
- **Layout 6, layout 4 with the TV on the window wall (recommended if the desk stays):** the bike runs along the windows, so there is about 54" behind the desk, not 30". The TV must sit within 6-1/2" of the wall while the bed folds, and the bed is 1" from the door's opening.

In [`drawings/layouts.pdf`](drawings/layouts.pdf), drawn earlier with two desks on the window wall:

- **Layout 1, side-fold wall bed:** leaves 28-1/2" between the open bed and the desks.
- **Layout 2, end-fold wall bed:** leaves only 3-3/8" between the open bed and one desk, and the open bed cuts off the closet.
- A regular queen bed, 60" x 80", would leave 32-1/2" between bed and desks all the time.
- In layouts 1 and 2 the wall bed fixes to the garage wall, which is fire-rated. Check how with the contractor.

In [`drawings/costco.pdf`](drawings/costco.pdf):

- **Layout 7, Costco wall bed with its own desk (recommended if that desk is big enough):** the built-in desk replaces the one there now, and the bike moves to the garage wall in K and L. Leaves about 12'-11" x 6'-7" open, less the desk chair. The built-in desk's depth is not listed.

In [`drawings/garage_wall_bed.pdf`](drawings/garage_wall_bed.pdf), with the head of the bed on the garage wall in K and L, the desk in C and D, and the bike by the door wall:

- **Layout 8, regular bed:** 9-1/2" between the bed and the desk, so a chair fits only at the desk's left end, where 22" is clear of the bed. Leaves about 4'-1" x 7'-4" open.
- **Layout 9, wall bed that folds down from its head:** about 6'-3" behind the desk with the bed up, 3-3/8" with it down. Leaves about 5'-7" x 7'-4" open, up or down.

Side-folding queen beds on sale, checked December 2026. Sizes are the sellers':

| | Wide | High | Deep, closed | Deep, open |
|---|---|---|---|---|
| Drawn in layouts 4 and 6 (Rockler kit) | 84" | 68-5/16" | 15-7/8" | 64" |
| [Adelaide with desk, landscape](https://www.costco.com/p/-/adelaide-queen-murphy-bed-with-desk/4201021085), Costco | 84.8" | 64.37" | 34.8" with its desk | 68.11" |
| [Claremont 85W horizontal](https://www.bestar.com/products/s-cla-mb-h), Bestar | 84.41" | 64.23" | 19.53" | 69.43" |

Both fit the 91" between the door's opening and the window wall, and stop short of the exit window, which starts 73" from the door wall. VERIFY.

## Sizes

The same sizes are in `drawings/downstairs.py`, in inches, and the `param` lines of `model/main.asm.txt`, in mm. Change them together.
