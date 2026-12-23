import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';

const stage = document.querySelector('main');
const status = document.querySelector('#status');
const slider = (id) => document.querySelector(`#${id}`);
const $$ = (s) => [...document.querySelectorAll(s)];

const INK = 0x22303a;

// Shows one room. `room` is what rooms/NAME/viewer.js passes in; the README says what goes in it.
// The page's controls are found by name: sliders by id, checkboxes by data-group, and
// the option by radio buttons called "option".
export function showRoom(room) { return start(room).catch((err) => {
  console.error(err);
  status.hidden = false;
  status.innerHTML = `<p>The 3D view could not load. Try reloading the page. Here is a still picture.</p><img src="${PREVIEW_URL}" alt="Model of the room">`;
}); }

async function start(config) {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.shadowMap.enabled = true;
  stage.prepend(renderer.domElement);
  const labels = new CSS2DRenderer({ element: document.querySelector('#labels') });

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xe6eaea);
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.55;
  const sun = new THREE.DirectionalLight(0xfff6ea, 2.1);
  sun.position.set(1.6, 4.6, 4.2);
  sun.target.position.set(0, 1, 0);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.normalBias = 0.01;
  Object.assign(sun.shadow.camera, { left: -2.5, right: 2.5, top: 2.5, bottom: -2.5, near: 0.5, far: 12 });
  scene.add(sun, sun.target);

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShadowMaterial({ opacity: 0.16 }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.002;
  floor.receiveShadow = true;
  scene.add(floor);

  const gltf = await new GLTFLoader().loadAsync(MODEL_URL);
  scene.add(gltf.scene);
  const model = gltf.scene.getObjectByName('room'); // mm, Z up, front facing -Y
  const parts = Object.fromEntries(model.children.map((n) => [n.name, n]));
  const GROUPS = config.groups(parts), MOVES = config.moves(parts);
  for (const name of [...Object.values(GROUPS), ...Object.values(MOVES)].flat()) if (!parts[name]) throw new Error(`Model has no ${name}`);
  for (const box of $$('[data-group]')) if (box.dataset.group !== 'dims' && !GROUPS[box.dataset.group]) throw new Error(`No group ${box.dataset.group}`);
  const joints = Object.fromEntries(Object.values(parts).filter((p) => p.userData.joint).map((p) => [p.userData.joint.name, p]));

  const size = {};
  for (const [name, mesh] of Object.entries(parts)) {
    mesh.geometry.computeBoundingBox();
    size[name] = mesh.geometry.boundingBox.clone();
  }
  const room = innerRoom(parts.walls.geometry, size.walls);
  for (const [name, mesh] of Object.entries(parts)) finish(name, mesh, config);
  const big = Math.max(1, ...room.getSize(new THREE.Vector3()).toArray().map((v) => v / 2500));
  sun.position.multiplyScalar(big);
  for (const side of ['left', 'right', 'top', 'bottom', 'far']) sun.shadow.camera[side] *= big;
  // Shadows only fall inside the room and in front of it, not through the walls.
  const reach = 2000;
  floor.scale.set((room.max.x - room.min.x) / 1000, (room.max.y - room.min.y + reach) / 1000, 1);
  floor.position.z = -(room.max.y + room.min.y - reach) / 2000;

  const dims = new THREE.Group();
  model.add(dims);
  const { spans, tags, tools } = labeller(dims);
  const updateSizes = config.sizes({ ...tools, room, size });

  const groups = Object.fromEntries(Object.entries(GROUPS).map(([k, names]) => [k, names.map((n) => parts[n])]));
  groups.dims = [dims];

  const camera = new THREE.PerspectiveCamera(24, 1, 0.1, 60);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.maxPolarAngle = Math.PI / 2;
  controls.minDistance = 1;
  controls.maxDistance = 25 * big;

  let queued = false;
  const draw = () => {
    queued = false;
    const look = camera.getWorldDirection(new THREE.Vector3());
    // A size seen end-on has no visible length, so its label only gets in the way.
    for (const s of spans) s.label.visible = Math.abs(look.dot(s.along)) < 0.93;
    // Name tags show only from the side they sit on, and only with their part.
    for (const t of tags) t.label.visible = (t.onTop ? -look.y > 0.3 : -look.z > 0.45) && parts[t.part].visible && groups.dims[0].visible;
    renderer.render(scene, camera);
    labels.render(scene, camera);
  };
  const redraw = () => { if (!queued) { queued = true; requestAnimationFrame(draw); } };
  controls.addEventListener('change', redraw);

  const VIEWS = { angle: config.angle ?? [0.5, 0.34, 1], front: [0, 0, 1], side: [1, 0, 0], top: [0, 1, 0.0001] };
  let view = 'angle';
  const frame = () => {
    // The box holds the room and the size lines around it.
    const m = (v) => v / 1000, side = config.margin ?? 0.28;
    const box = new THREE.Box3(
      new THREE.Vector3(m(room.min.x) - side, -0.04, -m(room.max.y) - 0.02),
      new THREE.Vector3(m(room.max.x) + side, m(room.max.z) + 0.06, -m(room.min.y) + 0.6));
    const dir = new THREE.Vector3(...VIEWS[view]).normalize();
    const target = box.getCenter(new THREE.Vector3());
    camera.position.copy(target).add(dir);
    camera.lookAt(target);
    camera.updateMatrixWorld();
    const tanV = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)), tanH = tanV * camera.aspect;
    const toView = camera.matrixWorld.clone().setPosition(target).invert();
    let away = 0;
    for (let i = 0; i < 8; i++) {
      const c = new THREE.Vector3(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z).applyMatrix4(toView);
      away = Math.max(away, Math.abs(c.x) / tanH + c.z, Math.abs(c.y) / tanV + c.z);
    }
    controls.target.copy(target);
    camera.position.copy(target).addScaledVector(dir, away * 1.06);
    controls.update();
    redraw();
  };

  let touched = false;
  controls.addEventListener('start', () => { touched = true; });
  new ResizeObserver(() => {
    const { clientWidth: w, clientHeight: h } = stage;
    if (!w || !h) return;
    renderer.setSize(w, h);
    labels.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    if (touched) redraw(); else frame();
  }).observe(stage);

  for (const button of $$('[data-view]')) {
    button.addEventListener('click', () => {
      view = button.dataset.view;
      touched = false;
      $$('[data-view]').forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
      frame();
    });
  }

  const update = (event) => {
    const option = document.querySelector('[name=option]:checked')?.value;
    config.controls?.({ option, slider, changed: event?.target });
    for (const [id, names] of Object.entries(MOVES)) {
      const share = slider(id).value / 100;
      for (const name of names) {
        parts[name].matrixAutoUpdate = false;
        parts[name].matrix.copy(moved(parts[name].userData.joint, share, joints));
      }
    }
    updateSizes?.({ option, parts });
    for (const box of $$('[data-group]')) {
      for (const o of groups[box.dataset.group]) {
        o.visible = box.checked && (!o.userData.options || o.userData.options.includes(option));
      }
    }
    redraw();
  };
  $$('aside input').forEach((i) => i.addEventListener('input', update));
  update();
  status.hidden = true;
}

// Where a joint puts its part. A joint that follows another rides on that one's part.
function moved(joint, share, joints) {
  const lead = joint.follows && joints[joint.follows].userData.joint;
  const [a, b] = (lead ?? joint).limit;
  const travel = (Math.abs(a) > Math.abs(b) ? a : b) * share * (lead ? joint.ratio : 1);
  const axis = new THREE.Vector3(...joint.axis), at = new THREE.Vector3(...joint.origin);
  const own = new THREE.Matrix4();
  if (joint.type === 'prismatic') own.setPosition(axis.multiplyScalar(travel));
  else own.makeTranslation(at).multiply(new THREE.Matrix4().makeRotationAxis(axis, THREE.MathUtils.degToRad(travel))).multiply(new THREE.Matrix4().makeTranslation(at.negate()));
  return joint.rides ? moved(lead, share, joints).multiply(own) : own;
}

// The walls are a U-shaped slab, so the room is what lies inside its thickness.
function innerRoom(geometry, box) {
  const p = geometry.attributes.position;
  const levels = (axis) => [...new Set(Array.from({ length: p.count }, (_, i) => Math.round(p.getComponent(i, axis) * 100) / 100))].sort((a, b) => a - b);
  const x = levels(0), y = levels(1);
  return new THREE.Box3(new THREE.Vector3(x[1], y[0], box.min.z), new THREE.Vector3(x.at(-2), y.at(-2), box.max.z));
}

function finish(name, mesh, { looks = [], wood, seeThrough }) {
  if (name === 'walls') mesh.geometry = withoutOutside(mesh.geometry);
  const edges = new THREE.LineSegments(
    new THREE.EdgesGeometry(mesh.geometry, 30),
    new THREE.LineBasicMaterial({ color: INK, transparent: true, opacity: name === 'walls' ? 0.35 : 0.5 }),
  );
  edges.raycast = () => {};
  mesh.geometry = toCreasedNormals(mesh.geometry, 0.5);
  mesh.receiveShadow = true;
  mesh.castShadow = name !== 'walls';
  const m = mesh.material = mesh.material.clone();
  m.side = THREE.FrontSide;
  m.polygonOffset = true;
  m.polygonOffsetFactor = m.polygonOffsetUnits = 1;
  for (const [names, look] of looks) if (names.test(name)) Object.assign(m, look);
  if (wood?.test(name)) {
    woodUVs(mesh.geometry);
    m.map = butcherBlock();
    m.color.set(0xffffff);
    m.roughness = 0.55;
  }
  if (seeThrough?.test(name)) {
    Object.assign(m, { transparent: true, opacity: 0.12, depthWrite: false });
    mesh.castShadow = mesh.receiveShadow = false;
  }
  mesh.add(edges);
}

// Dropping the outer faces lets you see into the room from any side.
function withoutOutside(geometry) {
  const g = geometry.toNonIndexed(), p = g.attributes.position;
  const box = new THREE.Box3().setFromBufferAttribute(p);
  const keep = [];
  for (let i = 0; i < p.count; i += 3) {
    const all = (axis, at) => [0, 1, 2].every((k) => Math.abs(p.getComponent(i + k, axis) - at) < 0.01);
    if (all(0, box.min.x) || all(0, box.max.x) || all(1, box.max.y)) continue;
    for (let k = 0; k < 9; k++) keep.push(p.array[i * 3 + k]);
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.Float32BufferAttribute(keep, 3));
  return out;
}

function woodUVs(g) {
  const p = g.attributes.position, n = g.attributes.normal, uv = [];
  for (let i = 0; i < p.count; i++) {
    const [x, y, z] = [p.getX(i), p.getY(i), p.getZ(i)];
    if (Math.abs(n.getX(i)) > 0.7) uv.push(y / 1200, z / 460);
    else if (Math.abs(n.getY(i)) > 0.7) uv.push(x / 1200, z / 460);
    else uv.push(x / 1200, y / 460);
  }
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
}

let wood;
function butcherBlock() {
  if (wood) return wood;
  let seed = 7;
  const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const canvas = document.createElement('canvas');
  canvas.width = 2048; canvas.height = 768;
  const c = canvas.getContext('2d'), rows = 12, h = canvas.height / rows;
  for (let r = 0; r < rows; r++) {
    for (let x = -rand() * 600; x < canvas.width;) {
      const w = 500 + rand() * 700;
      c.fillStyle = `hsl(${31 + rand() * 5} ${50 + rand() * 10}% ${62 + rand() * 10}%)`;
      c.fillRect(x, r * h, w, h);
      for (let k = 0; k < 9; k++) {
        c.fillStyle = `rgba(120, 72, 28, ${0.04 + rand() * 0.07})`;
        c.fillRect(x, r * h + rand() * h, w, 1 + rand() * 2);
      }
      c.fillStyle = 'rgba(90, 52, 20, .35)';
      c.fillRect(x, r * h, 1.5, h);
      x += w;
    }
    c.fillStyle = 'rgba(90, 52, 20, .3)';
    c.fillRect(0, r * h, canvas.width, 1.5);
  }
  wood = new THREE.CanvasTexture(canvas);
  wood.wrapS = wood.wrapT = THREE.RepeatWrapping;
  wood.colorSpace = THREE.SRGBColorSpace;
  wood.anisotropy = 8;
  return wood;
}

// Sizes are read from the model, so they always match what is drawn.
export function inches(mm) {
  const eighths = Math.round(mm / 25.4 * 8), whole = Math.floor(eighths / 8);
  const part = ['', '⅛', '¼', '⅜', '½', '⅝', '¾', '⅞'][eighths % 8];
  return `${whole}${part}″`;
}

// Feet and inches, for rooms rather than cabinets.
export function feet(mm) {
  const whole = Math.floor(Math.round(mm / 25.4 * 8) / 96);
  return `${whole}′-${inches(mm - whole * 304.8)}`;
}

export const VERIFY = ' <b>VERIFY</b>';

// What a room's sizes() uses to add size lines and name tags. Positions are the model's, in mm.
function labeller(group) {
  const ink = new THREE.LineBasicMaterial({ color: 0x24566b });
  const label = (html, x, y, z) => {
    const el = document.createElement('div');
    el.className = 'dim';
    el.innerHTML = html;
    const l = new CSS2DObject(el);
    l.position.set(x, y, z);
    group.add(l);
    return l;
  };
  const spans = [], tags = [];
  const add = (t) => { tags.push(t); return t; };
  const tools = {
    // A line from a to b with a tick at each end, `tick` being the tick's direction.
    span(html, a, b, tick) {
      const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), t = new THREE.Vector3(...tick).multiplyScalar(35);
      const pts = [A, B, A.clone().sub(t), A.clone().add(t), B.clone().sub(t), B.clone().add(t)];
      group.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), ink));
      const mid = A.clone().add(B).multiplyScalar(0.5);
      const d = B.clone().sub(A).normalize();
      const span = { label: label(html, ...mid), along: new THREE.Vector3(d.x, d.z, -d.y) };
      spans.push(span);
      return span;
    },
    // A name on a part, seen from the front, or with onTop from above.
    name: (part, html, ...at) => add({ part, label: label(html, ...at) }),
    onTop: (part, html, ...at) => add({ part, onTop: true, label: label(html, ...at) }),
  };
  return { spans, tags, tools };
}
