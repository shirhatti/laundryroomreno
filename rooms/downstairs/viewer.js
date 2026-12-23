import { showRoom, feet, VERIFY } from '../../shared/viewer/viewer.js';

const LEAVES = ['leaf_a', 'leaf_a2', 'leaf_b', 'leaf_b2'];
const PLANS = ` from 2015 plans,${VERIFY}`;

// Every option's version of a part.
const each = (parts, ...ids) => Object.keys(parts).filter((name) => ids.includes(name.replace(/^(regular_bed|wall_bed|flipped_bed|tv_moved)_/, '')));
const BED = ['bed', 'cabinet', 'fold', 'legs'];

// Links such as downstairs/#wall_bed open that option.
const asked = [...document.querySelectorAll('[name=option]')].find((o) => o.value === location.hash.slice(1));
if (asked) asked.checked = true;

showRoom({
  groups: (parts) => ({
    walls: ['walls', 'room_door'],
    garage: ['garage_wall'],
    windows: ['window_frames', 'window_glass'],
    closet: ['closet_wall', ...LEAVES],
    bed: each(parts, ...BED),
    desk: ['desk'],
    tv: each(parts, 'tv'),
    bike: each(parts, 'bike'),
    dumbbells: each(parts, 'dumbbells'),
    floor: each(parts, 'open_floor', 'mats'),
  }),
  moves: (parts) => ({ door: ['room_door'], closet: LEAVES, fold: each(parts, 'fold', 'legs') }),
  controls({ option, slider, changed }) {
    const fold = slider('fold'), foldable = ['wall_bed', 'tv_moved'].includes(option), floor = document.querySelector('[data-group=floor]');
    if (!foldable) fold.value = 0;
    fold.disabled = !foldable;
    // The bed comes down where the mats go.
    if (changed === fold || changed?.name === 'option') floor.checked = Number(fold.value) === 0;
  },
  looks: [[/^window_glass$/, { transparent: true, opacity: 0.35, roughness: 0.1 }]],
  seeThrough: /^garage_wall$/, // or it would hide the room
  angle: [-0.5, 0.34, 1], // from the door side, so the closet does not hide the windows
  margin: 0.8, // metres kept free at each side for the size labels
  sizes({ room: { min, max }, size, span, name }) {
    const closet = size.closet_wall.min.x, front = min.y - 540;
    span(`Room ${feet(closet - min.x)}${PLANS}`, [min.x, front, 0], [closet, front, 0], [0, 1, 0]);
    span(`Closet ${feet(max.x - closet)}<br>with its wall,${VERIFY}`, [closet, front, 0], [max.x, front, 0], [0, 1, 0]);
    span(`${feet(max.y - min.y)} from<br>2015 plans,${VERIFY}`, [min.x - 230, min.y, 0], [min.x - 230, max.y, 0], [1, 0, 0]);
    span(`Ceiling ${feet(max.z)} from<br>2015 plans,${VERIFY}`, [max.x + 230, min.y, 0], [max.x + 230, min.y, max.z], [1, 0, 0]);
    const w = size.window_frames;
    name('window_frames', `Windows ${feet(w.max.z - w.min.z)} high, sills ${feet(w.min.z)} up${VERIFY}`, 0, max.y, w.max.z + 170);
    name('window_frames', `Emergency<br>exit window${VERIFY}`, w.min.x + 406, max.y, w.min.z + 700);
    const tag = (part, html, z) => name(part, html, (size[part].min.x + size[part].max.x) / 2, size[part].min.y, z);
    for (const bed of ['bed', 'regular_bed_bed', 'flipped_bed_bed']) {
      const b = size[bed]; // above the headboard
      name(bed, `Queen bed<br>place${VERIFY}`, (b.min.x + b.max.x) / 2, b.max.y, b.max.z + 150);
    }
    tag('wall_bed_cabinet', `Queen wall bed<br>size${VERIFY}`, 1850);
    tag('tv_moved_cabinet', `Queen wall bed<br>size${VERIFY}`, 1130); // below the TV
    tag('desk', `Desk 63″ × 31-1/2″<br>place${VERIFY}`, 330);
    tag('tv', `TV size${VERIFY}`, size.tv.max.z + 40);
    tag('tv_moved_tv', `TV size${VERIFY}`, size.tv_moved_tv.max.z + 420); // clear of the exit window's label
    for (const o of ['', 'regular_bed_', 'wall_bed_', 'flipped_bed_', 'tv_moved_']) tag(`${o}bike`, `Schwinn IC4<br>place${VERIFY}`, size.bike.max.z + 230);
    for (const o of ['regular_bed_', 'wall_bed_', 'flipped_bed_', 'tv_moved_']) {
      if (size[`${o}dumbbells`]) tag(`${o}dumbbells`, `Dumbbells size${VERIFY}`, 260);
      const f = size[`${o}open_floor`];
      name(`${o}open_floor`, `Open floor ${feet(f.max.x - f.min.x)} × ${feet(f.max.y - f.min.y)}${VERIFY}`, (f.min.x + f.max.x) / 2, (f.min.y + f.max.y) / 2, 20);
    }
  },
});
