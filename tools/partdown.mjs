// Reads the small subset of Partdown that this design uses. Anything outside
// that subset throws, so the viewer can never quietly show a wrong shape.
// Units are mm, Z up, front of the closet facing -Y.

const TOKEN = /\s*(?:(\/\/[^\n]*)|("(?:[^"\\]|\\.)*")|(\d+(?:\.(?!\.)\d+)?)|(\.\.|[A-Za-z_]\w*|[-+*/(){}\[\],.:=]))/y;

function tokenize(line) {
  const out = [];
  TOKEN.lastIndex = 0;
  while (TOKEN.lastIndex < line.trimEnd().length) {
    const m = TOKEN.exec(line);
    if (!m) throw new Error(`Cannot read: ${line.trim()}`);
    if (m[1]) break;
    if (m[2]) out.push({ str: JSON.parse(m[2]) });
    else if (m[3]) out.push({ num: Number(m[3]) });
    else out.push({ sym: m[4] });
  }
  return out;
}

// Expressions become numbers, strings, arrays, {ref}, or {call, args, opts}.
class Reader {
  constructor(line, params = {}) {
    this.line = line.trim();
    this.t = tokenize(line);
    this.i = 0;
    this.params = params;
  }
  peek(sym) { return this.t[this.i]?.sym === sym; }
  take(sym) { if (this.peek(sym)) { this.i++; return true; } return false; }
  need(sym) { if (!this.take(sym)) this.fail(`expected "${sym}"`); }
  name() {
    const s = this.t[this.i++]?.sym;
    if (!s || !/^[A-Za-z_]/.test(s)) this.fail('expected a name');
    return s;
  }
  fail(why) { throw new Error(`Unsupported Partdown (${why}): ${this.line}`); }
  end() { if (this.i < this.t.length) this.fail('unexpected text'); }

  expr() {
    let a = this.term();
    while (this.peek('+') || this.peek('-')) {
      const op = this.t[this.i++].sym;
      const b = this.term();
      if (typeof a === 'number' && typeof b === 'number') a = op === '+' ? a + b : a - b;
      else a = { op, a, b };
    }
    return a;
  }
  term() {
    let a = this.unary();
    while (this.peek('*') || this.peek('/')) {
      const op = this.t[this.i++].sym;
      const b = this.unary();
      if (typeof a !== 'number' || typeof b !== 'number') this.fail('arithmetic on a non-number');
      a = op === '*' ? a * b : a / b;
    }
    return a;
  }
  unary() {
    if (this.take('-')) {
      const v = this.unary();
      if (typeof v !== 'number') this.fail('minus on a non-number');
      return -v;
    }
    return this.atom();
  }
  atom() {
    const tok = this.t[this.i];
    if (!tok) this.fail('ended early');
    if (tok.num !== undefined) {
      this.i++;
      if (this.take('mm') || this.take('deg')) return tok.num;
      return tok.num;
    }
    if (tok.str !== undefined) { this.i++; return tok.str; }
    if (this.take('(')) { const v = this.expr(); this.need(')'); return v; }
    if (this.take('[')) {
      const items = [];
      while (!this.take(']')) { items.push(this.expr()); if (!this.peek(']')) this.need(','); }
      return items;
    }
    const n = this.name();
    if (this.peek('(')) return this.call(n);
    if (this.take('.')) return { ref: n, member: this.name() };
    if (n === 'true') return true;
    if (n === 'false') return false;
    return n in this.params ? this.params[n] : { ref: n };
  }
  call(name) {
    const args = [], opts = {};
    this.need('(');
    while (!this.take(')')) {
      if (this.t[this.i + 1]?.sym === ':') {
        const key = this.name();
        this.need(':');
        opts[key] = this.rangeOrExpr();
      } else args.push(this.expr());
      if (!this.peek(')')) this.need(',');
    }
    return { call: name, args, opts };
  }
  rangeOrExpr() {
    const a = this.expr();
    if (this.take('..')) {
      return { range: [a, this.expr()] };
    }
    return a;
  }
}

function lines(text) {
  return text.split('\n').map((l) => l.trim()).filter((l) => l && !l.startsWith('//'));
}

function allow(call, line, names) {
  for (const k of Object.keys(call.opts)) {
    if (!names.includes(k)) throw new Error(`Unsupported option "${k}": ${line}`);
  }
}

// Each plane or face is a frame: columns u, v, n and an origin along n.
const AXES = {
  xy: { u: [1, 0, 0], v: [0, 1, 0], n: [0, 0, 1] },
  xz: { u: [1, 0, 0], v: [0, 0, 1], n: [0, -1, 0] },
  yz: { u: [0, 1, 0], v: [0, 0, 1], n: [1, 0, 0] },
  front: { u: [1, 0, 0], v: [0, 0, 1], n: [0, -1, 0] },
  back: { u: [-1, 0, 0], v: [0, 0, 1], n: [0, 1, 0] },
  right: { u: [0, 1, 0], v: [0, 0, 1], n: [1, 0, 0] },
  left: { u: [0, -1, 0], v: [0, 0, 1], n: [-1, 0, 0] },
  top: { u: [1, 0, 0], v: [0, 1, 0], n: [0, 0, 1] },
};
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

function place(solid, axes, offset) {
  const { u, v, n } = axes;
  return solid.transform([...u, 0, ...v, 0, ...n, 0, n[0] * offset, n[1] * offset, n[2] * offset, 1]);
}

const SEGMENTS = 64;

function shape2d(e, wasm, line) {
  const { CrossSection } = wasm;
  if (e.op === '-') return shape2d(e.a, wasm, line).subtract(shape2d(e.b, wasm, line));
  const c = e.opts?.center ?? [0, 0];
  switch (e.call) {
    case 'rect':
      allow(e, line, ['center', 'corner']);
      if (e.opts.corner) {
        const [w, h] = e.args, r = e.opts.corner;
        const dots = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) =>
          CrossSection.circle(r, SEGMENTS).translate([x * (w / 2 - r), y * (h / 2 - r)]));
        return CrossSection.hull(dots).translate(c);
      }
      return CrossSection.square(e.args, true).translate(c);
    case 'circle':
      allow(e, line, ['center', 'd']);
      return CrossSection.circle(e.opts.d / 2, SEGMENTS).translate(c);
    case 'polygon':
      allow(e, line, []);
      {
        const pts = e.args[0]; // either winding is fine in Partdown; the mesher wants anticlockwise
        const area = pts.reduce((sum, [x, y], i) => { const [p, q] = pts[(i + 1) % pts.length]; return sum + x * q - p * y; }, 0);
        return new CrossSection([area < 0 ? [...pts].reverse() : pts]);
      }
    case 'slot': {
      allow(e, line, ['from', 'to', 'width']);
      const end = (p) => CrossSection.circle(e.opts.width / 2, SEGMENTS).translate(p);
      return CrossSection.hull([end(e.opts.from), end(e.opts.to)]);
    }
  }
  throw new Error(`Unsupported shape: ${line}`);
}

// `sizes` are the values the assembly passes in, in place of the part's defaults.
export function readPart(text, wasm, sizes = {}) {
  const unused = new Set(Object.keys(sizes));
  const { Manifold } = wasm;
  const part = { name: '', material: '', color: '#cccccc', made: '', frames: {}, params: {} };
  const sketches = {}, features = {};
  let solid = null, sketch = null;

  const REACH = 1e4; // longer than anything in the closet
  const face = (ref, line) => {
    const axes = AXES[ref.member];
    const body = features[ref.ref];
    if (!axes || !body) throw new Error(`Unsupported face: ${line}`);
    const box = body.boundingBox();
    return { axes, offset: Math.max(dot(axes.n, box.min), dot(axes.n, box.max)) };
  };
  // Material between `from` and `to`, both measured along the plane's normal.
  const prism = (cs, axes, from, to) => place(cs.extrude(to - from).translate([0, 0, from]), axes, 0);

  const addShape = (r, line) => {
    const name = r.name();
    r.need('=');
    sketch.shapes[name] = shape2d(r.expr(), wasm, line);
  };

  for (const line of lines(text)) {
    const r = new Reader(line, part.params);
    if (sketch) {
      if (line === '}') { sketch = null; continue; }
      addShape(r, line);
      r.end();
      continue;
    }
    if (line === '}') continue;
    const word = r.name();
    if (word === 'partdown') continue;
    if (word === 'part') { part.name = r.expr(); continue; }
    if (word === 'material') { part.material = r.t[r.i].str; continue; }
    if (word === 'color') { part.color = r.expr(); continue; }
    if (word === 'made' || word === 'bought') { part.made = line; continue; }
    if (['or', 'designation', 'mass'].includes(word)) continue;
    if (word === 'param') {
      const name = r.name();
      r.need(':'); r.name(); r.need('=');
      part.params[name] = r.expr();
      if (typeof part.params[name] !== 'number') r.fail('param default');
      if (name in sizes) part.params[name] = sizes[name];
      unused.delete(name);
      continue;
    }
    if (word === 'sketch') {
      const name = r.name();
      if (r.name() !== 'on') r.fail('sketch');
      const on = r.atom();
      const plane = on.call ?? on.ref;
      if (!['xy', 'xz', 'yz'].includes(plane)) r.fail('sketch plane');
      sketch = sketches[name] = { axes: AXES[plane], offset: on.args?.[0] ?? 0, shapes: {} };
      r.need('{');
      if (r.i < r.t.length) { addShape(r, line); r.need('}'); r.end(); sketch = null; }
      continue;
    }
    if (word === 'frame') {
      const name = r.name();
      r.need('=');
      part.frames[name] = readFrame(r.expr(), line);
      continue;
    }

    // NAME = feature(...)
    r.need('=');
    const f = r.expr();
    r.end();
    const area = (s) => Object.values(s.shapes).reduce((a, b) => a.add(b));
    if (f.call === 'extrude') {
      allow(f, line, ['down']);
      const s = sketches[f.args[0].ref], h = f.args[1];
      const [a, b] = f.opts.down ? [s.offset - h, s.offset] : [s.offset, s.offset + h];
      features[word] = prism(area(s), s.axes, a, b);
      solid = solid ? solid.add(features[word]) : features[word];
    } else if (f.call === 'cut') {
      allow(f, line, ['depth']);
      const s = sketches[f.args[0].ref], d = f.opts.depth;
      // Without a depth, a cut from a plane goes through on both sides of it.
      const [a, b] = d === undefined ? [-REACH, REACH] : [s.offset - d, s.offset];
      solid = solid.subtract(prism(area(s), s.axes, a, b));
    } else if (f.call === 'hole') {
      allow(f, line, ['at', 'd', 'depth', 'counterbore_d', 'counterbore_depth']);
      const { axes, offset } = face(f.args[0], line);
      const { d, depth, counterbore_d: cd, counterbore_depth: cdepth } = f.opts;
      for (const p of f.opts.at) {
        const at = p.length === 3 ? [dot(axes.u, p), dot(axes.v, p)] : p;
        const drill = (dia, deep) =>
          prism(wasm.CrossSection.circle(dia / 2, SEGMENTS).translate(at), axes, offset - deep, offset + 1);
        const before = solid.volume();
        solid = solid.subtract(drill(d, depth ?? REACH));
        if (cd) solid = solid.subtract(drill(cd, cdepth));
        if (solid.volume() >= before) throw new Error(`Hole misses the part: ${line}`);
      }
    } else throw new Error(`Unsupported feature: ${line}`);
  }
  if (unused.size) throw new Error(`${part.name} has no size named ${[...unused]}`);
  if (!(solid instanceof Manifold) || solid.isEmpty()) throw new Error(`${part.name}: empty solid`);
  part.solid = solid;
  return part;
}

function readFrame(e, line) {
  if (e.call !== 'place') throw new Error(`Unsupported frame: ${line}`);
  allow(e, line, ['origin', 'z', 'x']);
  return { origin: e.opts.origin, z: e.opts.z, x: e.opts.x };
}

export function readAssembly(text) {
  const asm = { name: '', uses: {}, joints: [] };
  const frames = {}, params = {};
  for (const line of lines(text)) {
    if (line === '}') continue;
    const r = new Reader(line, params);
    const word = r.name();
    if (word === 'partdown') continue;
    if (word === 'assembly') { asm.name = r.expr(); continue; }
    const name = r.name();
    if (word === 'param') {
      r.need(':'); r.name(); r.need('=');
      params[name] = r.expr();
      if (typeof params[name] !== 'number') r.fail('param value');
      continue;
    }
    r.need('=');
    const e = r.expr();
    r.end();
    if (word === 'use') {
      const { mirror, ...sizes } = e.opts;
      if (Object.values(sizes).some((v) => typeof v !== 'number')) r.fail('part size');
      if (mirror && mirror.ref !== 'yz') r.fail('mirror plane');
      asm.uses[name] = { file: e.args[0], mirror: !!mirror, sizes };
    } else if (word === 'frame') frames[name] = readFrame(e, line);
    else if (word === 'joint') {
      if (!['fixed', 'prismatic', 'revolute'].includes(e.call)) r.fail('joint type');
      allow(e, line, ['same_way', 'limit', 'at', 'follows', 'ratio']);
      if (e.opts.at) r.fail('joint that does not start at 0');
      // The first frame is the assembly's own, or one on a part already placed.
      const [first] = e.args, onPart = first.member && { use: first.ref, frame: first.member };
      if (!onPart && !frames[first.ref]) r.fail('unknown frame');
      if (!!onPart !== !!e.opts.follows) r.fail('joint on a part that follows nothing');
      asm.joints.push({
        name, type: e.call, frame: frames[first.ref], onPart, follows: e.opts.follows?.ref, ratio: e.opts.ratio,
        use: e.args[1].ref, on: e.args[1].member, limit: e.opts.limit?.range,
      });
    } else r.fail('statement');
  }
  return asm;
}

// Every joint in this design lines its two frames up, so a part only shifts.
export function shiftFor(joint, partFrame, mirrored) {
  const flip = ([x, y, z]) => (mirrored ? [-x, y, z] : [x, y, z]);
  const f = { origin: flip(partFrame.origin), z: flip(partFrame.z), x: flip(partFrame.x) };
  if (Math.abs(dot(f.z, joint.frame.z) - 1) > 1e-9 || Math.abs(dot(f.x, joint.frame.x) - 1) > 1e-9) {
    throw new Error(`Joint ${joint.name} turns its part, which this reader does not support`);
  }
  return joint.frame.origin.map((v, i) => v - f.origin[i]);
}
