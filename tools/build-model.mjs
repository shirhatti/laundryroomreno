// Builds docs/model.glb for the web viewer from the Partdown files in model/.
import { readFile, writeFile } from 'node:fs/promises';
import Module from 'manifold-3d';
import { Document, NodeIO } from '@gltf-transform/core';
import { readAssembly, readPart, shiftFor } from './partdown.mjs';

const root = new URL('../', import.meta.url);
const source = (name) => readFile(new URL(`model/${name}.txt`, root), 'utf8');

const wasm = await Module();
wasm.setup();

const asm = readAssembly(await source('main.asm'));
const doc = new Document();
const buffer = doc.createBuffer();
// glTF is in metres with Y up; the parts stay in mm with Z up below this node.
const top = doc.createNode('closet')
  .setRotation([-Math.SQRT1_2, 0, 0, Math.SQRT1_2])
  .setScale([0.001, 0.001, 0.001]);
doc.createScene(asm.name).addChild(top);

const linear = (hex) => [1, 3, 5].map((i) => {
  const c = parseInt(hex.slice(i, i + 2), 16) / 255;
  return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
});

const placed = {}; // where each part's frames end up
for (const [id, use] of Object.entries(asm.uses)) {
  const joints = asm.joints.filter((j) => j.use === id);
  if (joints.length !== 1) throw new Error(`${id} needs exactly one joint`);
  const [joint] = joints;
  const part = readPart(await source(use.file), wasm, use.sizes);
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
  top.addChild(doc.createNode(id).setMesh(doc.createMesh(id).addPrimitive(prim)).setExtras(extras));

  const b = solid.boundingBox();
  const inches = b.max.map((v, i) => ((v - b.min[i]) / 25.4).toFixed(2));
  console.log(id.padEnd(10), inches.join(' x ').padEnd(24), 'in, from', b.min.map((v) => v.toFixed(1)).join(', '),
    `| ${(solid.volume() / 1e6).toFixed(2)} L`);
}

await writeFile(new URL('docs/model.glb', root), await new NodeIO().writeBinary(doc));
