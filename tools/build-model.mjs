// Builds docs/NAME/model.glb for each room from the Partdown files in rooms/NAME/model/.
// npm run build:model -- NAME builds one room.
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import Module from 'manifold-3d';
import { Document, NodeIO } from '@gltf-transform/core';
import { readAssembly, readPart, shiftFor } from './partdown.mjs';
import { root, rooms } from './rooms.mjs';

const wasm = await Module();
wasm.setup();

const linear = (hex) => [1, 3, 5].map((i) => {
  const c = parseInt(hex.slice(i, i + 2), 16) / 255;
  return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
});

for (const room of await rooms(process.argv[2])) await buildRoom(room);

async function buildRoom(room) {
  console.log(`${room.title}:`);
  const file = (path) => readFile(new URL(`rooms/${room.name}/model/${path}.txt`, root), 'utf8');
  // An option's folder holds only the files that differ from the main design.
  const source = (name, option) => (option
    ? file(`${option}/${name}`).catch((err) => {
      if (err.code !== 'ENOENT') throw err;
      return file(name);
    })
    : file(name));

  const doc = new Document();
  const buffer = doc.createBuffer();
  // glTF is in metres with Y up; the parts stay in mm with Z up below this node.
  const top = doc.createNode('room')
    .setRotation([-Math.SQRT1_2, 0, 0, Math.SQRT1_2])
    .setScale([0.001, 0.001, 0.001]);
  doc.createScene(room.title).addChild(top);

  // The first option is the main design. Each other one adds the parts it changes, named
  // OPTION_PART. A part that is not in every option lists its options, so the viewer can swap them.
  const main = {};
  for (const option of room.options) {
    const isMain = option === room.options[0];
    const asm = readAssembly(await source('main.asm', isMain ? undefined : option));
    const placed = {}; // where each part's frames end up
    for (const [id, use] of Object.entries(asm.uses)) {
      const joints = asm.joints.filter((j) => j.use === id);
      if (joints.length !== 1) throw new Error(`${id} needs exactly one joint`);
      const [joint] = joints;
      const part = readPart(await source(use.file, isMain ? undefined : option), wasm, use.sizes);
      if (joint.onPart) joint.frame = placed[joint.onPart.use][joint.onPart.frame];
      const shift = shiftFor(joint, part.frames[joint.on], use.mirror);
      placed[id] = Object.fromEntries(Object.entries(part.frames).map(([k, f]) => {
        const flip = ([x, y, z]) => [use.mirror ? -x : x, y, z];
        return [k, { origin: flip(f.origin).map((v, i) => v + shift[i]), z: flip(f.z), x: flip(f.x) }];
      }));
      const solid = (use.mirror ? part.solid.mirror([1, 0, 0]) : part.solid).translate(shift);
      if (solid.status() !== 'NoError') throw new Error(`${id}: ${solid.status()}`);

      const mesh = solid.getMesh();
      const positions = new Float32Array(mesh.vertProperties.length / mesh.numProp * 3);
      for (let i = 0; i < positions.length / 3; i++) {
        for (let k = 0; k < 3; k++) positions[i * 3 + k] = mesh.vertProperties[i * mesh.numProp + k];
      }
      const twin = !isMain && main[id]?.type === joint.type && main[id].positions;
      if (twin && twin.length === positions.length && twin.every((v, i) => Math.abs(v - positions[i]) < 1e-3)) {
        main[id].options.push(option);
        continue;
      }
      const name = isMain ? id : `${option}_${id}`;
      const material = doc.createMaterial(part.material)
        .setBaseColorFactor([...linear(part.color), 1]).setMetallicFactor(0).setRoughnessFactor(0.7);
      const prim = doc.createPrimitive()
        .setAttribute('POSITION', doc.createAccessor().setType('VEC3').setArray(positions).setBuffer(buffer))
        .setIndices(doc.createAccessor().setType('SCALAR').setArray(new Uint32Array(mesh.triVerts)).setBuffer(buffer))
        .setMaterial(material);
      const extras = { label: part.name, material: part.material };
      if (joint.type !== 'fixed') {
        extras.joint = { name: joint.name, type: joint.type, origin: joint.frame.origin, axis: joint.frame.z, limit: joint.limit };
        if (joint.follows) Object.assign(extras.joint, { follows: joint.follows, ratio: joint.ratio });
      }
      if (joint.onPart) extras.joint.rides = true; // it moves with the part it is joined to
      const node = doc.createNode(name).setMesh(doc.createMesh(name).addPrimitive(prim)).setExtras(extras);
      top.addChild(node);
      if (isMain) main[id] = { positions, node, type: joint.type, options: [option] };
      else node.setExtras({ ...extras, options: [option] });

      const b = solid.boundingBox();
      const inches = b.max.map((v, i) => ((v - b.min[i]) / 25.4).toFixed(2));
      console.log(name.padEnd(24), inches.join(' x ').padEnd(24), 'in, from', b.min.map((v) => v.toFixed(1)).join(', '),
        `| ${(solid.volume() / 1e6).toFixed(2)} L`);
    }
  }
  for (const { node, options } of Object.values(main)) {
    if (options.length < room.options.length) node.setExtras({ ...node.getExtras(), options });
  }


  const out = new URL(`docs/${room.name}/`, root);
  await mkdir(out, { recursive: true });
  await writeFile(new URL('model.glb', out), await new NodeIO().writeBinary(doc));
}
