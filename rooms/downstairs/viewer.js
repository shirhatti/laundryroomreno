import { showRoom, feet, VERIFY } from '../../shared/viewer/viewer.js';

const LEAVES = ['leaf_a', 'leaf_a2', 'leaf_b', 'leaf_b2'];
const PLANS = ` from 2015 plans,${VERIFY}`;

showRoom({
  groups: () => ({
    walls: ['walls', 'room_door'],
    garage: ['garage_wall'],
    windows: ['window_frames', 'window_glass'],
    closet: ['closet_wall', ...LEAVES],
    bed: ['bed'],
    desk: ['desk'],
    tv: ['tv'],
    bike: ['bike'],
  }),
  moves: () => ({ door: ['room_door'], closet: LEAVES }),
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
    tag('bed', `Queen bed<br>place${VERIFY}`, 330);
    tag('desk', `Desk 63″ × 31-1/2″<br>place${VERIFY}`, 330);
    tag('tv', `TV<br>size${VERIFY}`, size.tv.min.z - 150);
    tag('bike', `Schwinn IC4<br>place${VERIFY}`, size.bike.max.z + 120);
  },
});
