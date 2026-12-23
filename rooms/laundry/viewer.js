import { showRoom, inches, VERIFY } from '../../shared/viewer/viewer.js';

// Parts of the two-half counter that belong with the back strip.
const WITH_STRIP = /^two_halves_(strip|arm_)/;
const halves = (parts, test) => Object.keys(parts).filter((name) => name.startsWith('two_halves_') && test(name));

showRoom({
  // What each "Show" checkbox covers.
  groups: (parts) => ({
    walls: ['walls'],
    front: ['front_wall', 'leaf_l', 'leaf_l2', 'leaf_r', 'leaf_r2'],
    fixtures: ['valve_box', 'drain_box', 'outlet', 'switch', 'timer', 'wall_box', 'wiring', 'wiring_lid'],
    machines: ['washer', 'dryer'],
    counter: ['ledger_r', 'ledger_l', 'panel', ...halves(parts, (n) => !WITH_STRIP.test(n))],
    strip: ['strip', 'arm_a', 'arm_b', 'arm_c', 'arm_d', 'arm_e', ...halves(parts, (n) => WITH_STRIP.test(n))],
    cabinets: ['cab_r', 'cab_l', 'door_r', 'door_l', 'rod', 'flange_l', 'flange_r', 'filler_r', 'filler_l'],
  }),
  // Each slider moves these from where the model rests to the far end of their joints.
  moves: (parts) => ({
    bifolds: ['leaf_l', 'leaf_l2', 'leaf_r', 'leaf_r2'],
    doors: ['door_l', 'door_r'],
    wiring: ['wiring_lid'],
    strip: ['strip', 'two_halves_strip'],
    slide: halves(parts, (n) => {
      const { joint } = parts[n].userData;
      return /^slide_/.test(joint?.follows ?? joint?.name);
    }),
  }),
  looks: [
    [/^(rod|flange)/, { metalness: 0.9, roughness: 0.3 }],
    [/^(two_halves_)?(ledger|arm|hook|seam|floor_ch|wall_ch)/, { metalness: 0.6, roughness: 0.5 }],
    [/^(washer|dryer)$/, { roughness: 0.4 }],
  ],
  wood: /^(two_halves_)?(panel|strip|half_.)$/,
  seeThrough: /^front_wall$/, // or it would hide the closet
  controls({ option, slider, changed }) {
    // The strip has to be out before the halves can slide.
    if (changed === slider('slide') && Number(slider('slide').value)) slider('strip').value = 100;
    if (option === 'one' || Number(slider('strip').value) < 100) slider('slide').value = 0;
    slider('slide').disabled = option === 'one';
  },
  sizes,
});

function sizes({ room, size, span, name, onTop }) {
  const { min, max } = room;
  const counterTop = size.panel.max.z, cabW = size.cab_l.max.x - size.cab_l.min.x, cabH = size.cab_l.max.z - size.cab_l.min.z;
  const rodZ = (size.rod.min.z + size.rod.max.z) / 2;
  span(`Width ${inches(max.x - min.x)} from 2015 plans,${VERIFY}`, [min.x, min.y - 540, 0], [max.x, min.y - 540, 0], [0, 1, 0]);
  span(`Depth ${inches(max.y - min.y)} from<br>2015 plans,${VERIFY}`, [max.x + 200, min.y, 0], [max.x + 200, max.y, 0], [1, 0, 0]);
  span(`Height ${inches(max.z)}${VERIFY}`, [min.x - 150, min.y, 0], [min.x - 150, min.y, max.z], [1, 0, 0]);
  const top = (z) => `Counter top ${inches(z)}${VERIFY}`;
  const counter = span(top(counterTop), [max.x + 110, min.y, 0], [max.x + 110, min.y, counterTop], [1, 0, 0]);

  const front = (b, z) => [(b.min.x + b.max.x) / 2, b.min.y, z];
  name('dryer', 'Dryer<br>model <b>VERIFY</b>', ...front(size.dryer, 800));
  name('washer', 'Washer<br>LG WM4000HWA', ...front(size.washer, 800));
  name('cab_l', `Left cabinet<br>${inches(cabW)} W × ${inches(cabH)} H${VERIFY}`, ...front(size.door_l, 2060));
  name('cab_r', `Right cabinet<br>${VERIFY}`, ...front(size.door_r, 2150));
  name('wiring', `Shorter wiring<br>cabinet${VERIFY}`, size.wiring.min.x, size.wiring.min.y, 1740);
  name('valve_box', `Valves, drain${VERIFY}`, (size.valve_box.min.x + size.drain_box.max.x) / 2, size.valve_box.min.y, size.valve_box.max.z + 50);
  name('rod', `Rod${VERIFY}`, 60, size.rod.min.y, rodZ - 110);
  const depth = (b) => inches(b.max.y - b.min.y);
  const across = (part, html, x) => {
    const b = size[part];
    return onTop(part, html, x, (b.min.y + b.max.y) / 2, b.max.z);
  };
  across('panel', `Main panel, ${depth(size.panel)} deep${VERIFY}`, 0);
  for (const [part, side] of [['two_halves_half_l', 'Left'], ['two_halves_half_r', 'Right']]) {
    const { min: a, max: b } = size[part];
    across(part, `${side} half, ${inches(b.x - a.x)} long${VERIFY}`, (a.x + b.x) / 2);
  }
  const strip = across('strip', `Lift-out strip, ${depth(size.strip)} deep${VERIFY}`, -350);
  const stripZ = strip.label.position.z;
  return ({ option, parts }) => {
    counter.label.element.innerHTML = top(size[option === 'one' ? 'panel' : 'two_halves_half_r'].max.z);
    strip.part = option === 'one' ? 'strip' : 'two_halves_strip';
    strip.label.position.z = stripZ + parts[strip.part].matrix.elements[14];
  };
}
