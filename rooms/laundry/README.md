# Laundry closet

A butcher block counter above the washer and dryer, with a cabinet on each side and a hanging rod between them. The main panel stays put on steel ledgers. A loose strip at the back lifts out to reach the shutoff valves.

**[Open the 3D viewer](https://shirhatti.github.io/laundryroomreno/laundry/)** · [Drawings (PDF)](drawings/laundry.pdf) · [Drawings (DXF)](drawings/laundry.dxf)

[![3D model of the laundry closet](../../docs/laundry/preview.png)](https://shirhatti.github.io/laundryroomreno/laundry/)

> **Concept only. Do not build from this.** The closet has not been measured. Its width and depth (72" × 64") come from 2015 plans, and the house may not match them. The height (96"), the door opening, the dryer, and the place of every box, outlet and switch are judged by eye from photos. Anything marked VERIFY is unconfirmed, and nobody has checked the screws or studs that hold the counter.

This is the first of two planned options. It has no mini rack, and assumes a shorter wiring cabinet on the right wall with its top where it is now. The back strip has cutouts because the counter crosses the valve and drain boxes, and it rests on steel arms under the main panel, so nothing in the counter is fixed to the back wall.

## Options and open questions

- **What goes behind the main counter?** The recommendation, and what is drawn, is a notched strip that lifts out. The other choice is an open gap of about 6" with a small lip along the counter's back edge. The main counter is the same either way. If the measured boxes need cutouts that take up most of the strip, the gap is better.
- **One main panel or two?** One is drawn. In a computer check at these guessed sizes it comes out, but with only about 0.1" between the side walls at the first tilt. The recommendation is two halves that meet on a floor-standing upright between the machines, and slide 8" forward without lifting. The viewer shows both. The drawings show only the one-piece panel.
- **With or without a mini rack?** Only the version without one is drawn so far.

## Walls

From the 2015 plans, VERIFY: the left wall and about 40" of the back wall from the left are exterior walls. The rest are interior. [`shared/house.md`](../../shared/house.md) has what each type is made of.

## Sizes

The same sizes are written in three places, so change them together:

- `drawings/laundry.py`: the constants at the top, in inches.
- `model/main.asm.txt`: the `param` lines at the top, in mm. `model/two_halves/` has its own copy.
- `fit_check.cpp`: checks whether the counter can be carried out. The room is written into it by hand, in inches.

`model/` is a copy of the 3D Builds project, so a change made there has to be copied here, and the reverse. The two-half counter is only here.
