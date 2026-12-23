import { showRoom, inches, VERIFY } from '../../shared/viewer/viewer.js';

showRoom({
  // What each "Show" checkbox covers: { NAME: [parts] }
  groups: () => ({ walls: ['walls'] }),
  // What each slider moves: { ID: [parts with a joint] }
  moves: () => ({}),
  sizes({ room: { min, max }, span }) {
    span(`Width ${inches(max.x - min.x)}${VERIFY}`, [min.x, min.y - 540, 0], [max.x, min.y - 540, 0], [0, 1, 0]);
    span(`Depth ${inches(max.y - min.y)}${VERIFY}`, [max.x + 200, min.y, 0], [max.x + 200, max.y, 0], [1, 0, 0]);
    span(`Height ${inches(max.z)}${VERIFY}`, [min.x - 150, min.y, 0], [min.x - 150, min.y, max.z], [1, 0, 0]);
  },
});
