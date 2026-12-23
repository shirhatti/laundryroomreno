# Renovation, room by room

Concept models and drawings for a home renovation. Each room has its own folder, and shares the viewer and drawing tools.

**[Open the site](https://shirhatti.github.io/laundryroomreno/)**

| Room | 3D viewer | Drawings |
|---|---|---|
| [Laundry closet](rooms/laundry/) | [Open](https://shirhatti.github.io/laundryroomreno/laundry/) | [PDF](rooms/laundry/drawings/laundry.pdf), [DXF](rooms/laundry/drawings/laundry.dxf) |
| [Downstairs room](rooms/downstairs/), empty for now | [Open](https://shirhatti.github.io/laundryroomreno/downstairs/) | [PDF](rooms/downstairs/drawings/downstairs.pdf), [DXF](rooms/downstairs/drawings/downstairs.dxf) |

> **Concepts only. Do not build from these.** Anything marked VERIFY is unconfirmed.

## What is here

| Folder | Contents |
|---|---|
| `rooms/NAME/` | One room: its sizes, drawings, 3D model, page text, options and open questions |
| `shared/` | `house.md` (facts about the whole house), `drawing.py` (drawing helpers), `viewer/` (the 3D viewer and page layout), `new-room/` (what a new room starts from) |
| `tools/` | Builds the site from the rooms |
| `docs/` | The built site, served by GitHub Pages. Do not edit it by hand. |

In a room's folder:

| File | Contents |
|---|---|
| `room.json` | Title, one-line summary, and the names of its options. The first option is the main design. |
| `README.md` | The design, its options and open questions, and anything special about its sizes |
| `page.html` | The text and controls beside the 3D view. `{{views}}` becomes the view buttons. |
| `viewer.js` | Which parts each checkbox shows and each slider moves, their look, and the size labels |
| `model/` | 3D model source in Partdown, the language used by Claude's 3D Builds, in mm |
| `drawings/` | The ezdxf script, in inches, and the PDF and DXF it writes |

## Add a room

```bash
npm install
npm run new-room -- kitchen "Kitchen"
```

That makes `rooms/kitchen/` as an empty box with placeholder sizes. Then:

1. Set the room's size in both `model/main.asm.txt` and `drawings/kitchen.py`. Mark every size nobody has measured VERIFY.
2. Add parts to `model/`, and list them in the groups in `viewer.js`. The walls must be a part called `walls`, open at the front.
3. Write the page text in `page.html`, and the options and open questions in `README.md`.
4. Build it, as below, and add the room to the table above.

The site's room list comes from the folders in `rooms/`, so it needs no edit.

To offer a second option, add its name to `options` in `room.json`, and put only the files that differ in `model/OPTION/`. Then add a radio button for each option to `page.html`, with `name="option"` and the option's name as its `value`. The laundry closet is an example.

## Build

```bash
npm run build
npm run preview -- laundry
npm run serve
```

`build` makes every room's 3D model and page. `preview` takes a room's still picture with Chrome. If the room had no picture before, build once more so the room list shows it. `serve` shows the site on http://localhost:8123. Commit `docs/` along with the source, since GitHub Pages serves it as is.

To redraw a room's PDF and DXF:

```bash
pip install ezdxf matplotlib
python rooms/laundry/drawings/laundry.py
```

`tools/partdown.mjs` reads only the parts of Partdown that these rooms use, and stops with an error on anything else.
