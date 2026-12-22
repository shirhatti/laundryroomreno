# Laundry closet renovation

A butcher block counter above the washer and dryer, with a cabinet on each side and a hanging rod between them. The main panel stays put on steel ledgers. A loose strip at the back lifts out to reach the shutoff valves.

**[Open the 3D viewer](https://shirhatti.github.io/laundryroomreno/)**

[![3D model of the laundry closet](docs/preview.png)](https://shirhatti.github.io/laundryroomreno/)

> **Concept only. Do not build from this.** The closet has not been measured. Its width and depth (72" × 64") come from 2015 plans, and the house may not match them. The height (96"), the door opening, the dryer, and the place of every box, outlet and switch are judged by eye from photos. Anything marked VERIFY is unconfirmed, and nobody has checked the screws or studs that hold the counter.

This is the first of two planned options. It has no mini rack, and assumes a shorter wiring cabinet on the right wall with its top where it is now. The back strip has cutouts because the counter crosses the valve and drain boxes, and it rests on steel arms under the main panel, so nothing in the counter is fixed to the back wall.

## Options and open questions

- **What goes behind the main counter?** The recommendation, and what is drawn, is a notched strip that lifts out. The other choice is an open gap of about 6" with a small lip along the counter's back edge. The main counter is the same either way. If the measured boxes need cutouts that take up most of the strip, the gap is better.
- **One main panel or two?** One is drawn. In a computer check at these guessed sizes it comes out, but with only about 0.1" between the side walls at the first tilt. The recommendation is two halves that meet on a floor-standing upright between the machines, and slide 8" forward without lifting. The viewer shows both. The drawings show only the one-piece panel.
- **With or without a mini rack?** Only the version without one is drawn so far.

## What is here

| Folder | Contents |
|---|---|
| `drawings/` | 2D plans and side section: `laundry.py` (ezdxf) and the PDF and DXF it writes |
| `model/` | 3D model source in Partdown, the language used by Claude's 3D Builds. Sizes are in mm. `two_halves/` holds the files that differ for the two-half counter, including its own `main.asm.txt`. |
| `tools/` | Turns `model/` into `docs/model.glb`; `fit_check.cpp` checks whether the counter can be carried out |
| `viewer/` | Source of the three.js viewer |
| `docs/` | The built site, served by GitHub Pages |

## Change the drawings

Edit the sizes at the top of `drawings/laundry.py`, then:

```bash
cd drawings
pip install ezdxf matplotlib
python laundry.py
```

## Change the 3D model

The room sizes and fixture positions are the `param` lines at the top of `model/main.asm.txt`, in mm. Edit the files in `model/`, then rebuild and look at the result on http://localhost:8123:

```bash
npm install
npm run build
npm run serve
```

Commit `docs/` along with the source, since GitHub Pages serves it as is. The size labels in the viewer are read from the model.

`tools/partdown.mjs` reads only the parts of Partdown that this design uses, and stops with an error on anything else. The files in `model/` are a copy of the 3D Builds project, so a change made there has to be copied here, and the reverse.
