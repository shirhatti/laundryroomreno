# Laundry closet renovation

A butcher block counter above the washer and dryer, with a cabinet on each side and a hanging rod between them. The main panel stays put on steel ledgers. A loose strip at the back lifts out to reach the shutoff valves.

**[Open the 3D viewer](https://shirhatti.github.io/laundryroomreno/)**

[![3D model of the laundry closet](docs/preview.png)](https://shirhatti.github.io/laundryroomreno/)

> **Concept only. Do not build from this.** The closet has not been measured: 58" × 36" × 96" is a guess, and so is the dryer model. Anything marked VERIFY is unconfirmed, and nobody has checked the screws or studs that hold the ledgers. The bifold doors are not in the 3D model yet.
>
> **Not settled:** photos show that the closet is probably larger than drawn, that equipment on the right wall looks to block the right-hand cabinet and rod, and that the water, drain and power connections on the back wall look close to the counter height. The counter height, back strip and right-hand cabinet will change once the closet is measured.

## What is here

| Folder | Contents |
|---|---|
| `drawings/` | 2D plans and side section: `laundry.py` (ezdxf) and the PDF and DXF it writes |
| `model/` | 3D model source in Partdown, the language used by Claude's 3D Builds. Sizes are in mm. |
| `tools/` | Turns `model/` into `docs/model.glb` |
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

Edit the files in `model/`, then rebuild and look at the result on http://localhost:8123:

```bash
npm install
npm run build
npm run serve
```

Commit `docs/` along with the source, since GitHub Pages serves it as is. The size labels in the viewer are read from the model.

`tools/partdown.mjs` reads only the parts of Partdown that this design uses, and stops with an error on anything else. The files in `model/` are a copy of the 3D Builds project, so a change made there has to be copied here, and the reverse.
