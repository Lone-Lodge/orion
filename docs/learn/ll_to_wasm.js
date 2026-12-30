// The last step of the compiler, for a page: the LLVM text that orion_emit_llvm writes
// becomes a WebAssembly module, without clang. Only what Orion writes is understood, and
// anything else is refused by name. `tools/learn_test.sh` runs the language's own tests
// through here.
//
// The program is put beside a runtime that is there already (page_base.c): it takes the
// runtime's memory, table and functions, so it holds nothing but its own code.

const WORD = { i1: 'i', i8: 'i', i16: 'i', i32: 'i', ptr: 'i', i64: 'l', float: 'f', double: 'd' };
const CODE = { i: 0x7f, l: 0x7e, f: 0x7d, d: 0x7c };
const SIZE = { i1: 1, i8: 1, i16: 2, i32: 4, ptr: 4, i64: 8, float: 4, double: 8 };
const SAID = new Set(['noundef', 'nsw', 'nuw', 'exact', 'inbounds', 'nounwind', 'tail', 'notail', 'volatile', 'atomic', 'acquire', 'release', 'monotonic', 'seq_cst', 'signext', 'zeroext', 'nonnull', 'readonly', 'nocapture', 'internal', 'private', 'unnamed_addr', 'constant', 'global', 'fastcc', 'ccc', 'fast', 'noalias', 'local_unnamed_addr', 'disjoint', 'contract', 'nnan', 'ninf', 'nsz', 'reassoc', 'arcp', 'afn']);

const TOKEN = /\s*(?:([%@](?:"[^"]*"|[-\w.$]+))|(c"[^"]*")|(-?\d[\w.+-]*)|(\.\.\.|[A-Za-z_][\w.]*|[()[\]{}<>,=*]))/y;

class Reader {
  constructor(line) { this.line = line; this.at = 0; this.next(); }
  next() {
    const was = this.word;
    TOKEN.lastIndex = this.at;
    const m = TOKEN.exec(this.line);
    if (m) { this.word = m[1] || m[2] || m[3] || m[4]; this.at = TOKEN.lastIndex; } else this.word = '';
    return was;
  }
  is(word) { if (this.word !== word) return false; this.next(); return true; }
  need(word) { if (!this.is(word)) throw new Error(`expected ${word} in: ${this.line.trim()}`); }
  skip() { while (SAID.has(this.word)) this.next(); }
  type() {
    this.skip();
    if (this.is('{')) {
      const parts = [];
      while (!this.is('}')) { parts.push(this.type()); this.is(','); }
      return { parts };
    }
    if (this.word === '[' || this.word === '<') {
      const end = this.next() === '[' ? ']' : '>';
      const count = Number(this.next());
      this.need('x');
      const of = this.type();
      this.need(end);
      return { parts: null, count, of, vector: end === '>' };
    }
    const name = this.next();
    if (name !== 'void' && !WORD[name]) throw new Error(`a page does not know the type ${name}`);
    return name;
  }
}

const flat = (type) => typeof type === 'string' ? (type === 'void' ? [] : [type])
  : type.parts ? type.parts.flatMap(flat) : Array.from({ length: type.count }, () => flat(type.of)).flat();
const alignOf = (type) => typeof type === 'string' ? SIZE[type] : type.parts ? Math.max(1, ...type.parts.map(alignOf)) : alignOf(type.of);
const up = (n, to) => Math.ceil(n / to) * to;
function sizeOf(type) {
  if (typeof type === 'string') return SIZE[type];
  if (!type.parts) return type.count * sizeOf(type.of);
  let at = 0;
  for (const part of type.parts) at = up(at, alignOf(part)) + sizeOf(part);
  return up(at, alignOf(type));
}
// Where each plain value of a type lies in memory.
function places(type, from = 0) {
  if (typeof type === 'string') return [[type, from]];
  if (!type.parts) return Array.from({ length: type.count }, (_, i) => places(type.of, from + i * sizeOf(type.of))).flat();
  let at = from;
  return type.parts.flatMap((part) => { at = up(at, alignOf(part)); const own = places(part, at); at += sizeOf(part); return own; });
}

const bits = new DataView(new ArrayBuffer(8));
// `0x3FE0000000000000` is a double by its bits, also for a float.
function real(word) {
  if (!/^-?0x/.test(word)) return Number(word);
  bits.setBigUint64(0, BigInt(word));
  return bits.getFloat64(0);
}

class Bytes {
  constructor(room = 256) { this.it = new Uint8Array(room); this.n = 0; }
  room(n) {
    if (this.n + n <= this.it.length) return;
    const more = new Uint8Array(Math.max(this.it.length * 2, this.n + n));
    more.set(this.it.subarray(0, this.n));
    this.it = more;
  }
  byte(...all) { this.room(all.length); for (const b of all) this.it[this.n++] = b; return this; }
  whole(v) { do { const b = v & 127; v >>>= 7; this.byte(v ? b | 128 : b); } while (v); return this; }
  signed(v) {
    v = BigInt(v);
    for (;;) {
      const b = Number(v & 127n);
      v >>= 7n;
      if ((v === 0n && !(b & 64)) || (v === -1n && b & 64)) return this.byte(b);
      this.byte(b | 128);
    }
  }
  all(other) { const from = other.it.subarray(0, other.n); this.room(from.length); this.it.set(from, this.n); this.n += from.length; return this; }
  name(text) { const own = new TextEncoder().encode(text); this.whole(own.length); this.room(own.length); this.it.set(own, this.n); this.n += own.length; return this; }
  done() { return this.it.slice(0, this.n); }
}

const INT = { add: 0, sub: 1, mul: 2, sdiv: 3, udiv: 4, srem: 5, urem: 6, and: 7, or: 8, xor: 9, shl: 10, ashr: 11, lshr: 12 };
const REAL = { fadd: 0, fsub: 1, fmul: 2, fdiv: 3 };
const COMPARE = { eq: 0, ne: 1, slt: 2, ult: 3, sgt: 4, ugt: 5, sle: 6, ule: 7, sge: 8, uge: 9 };
const REAL_COMPARE = { oeq: 0, une: 1, olt: 2, ogt: 3, ole: 4, oge: 5 };
const OPPOSITE = { ueq: 'one', ult: 'oge', ugt: 'ole', ule: 'ogt', uge: 'olt' };
const LOAD = { i1: [0x2d, 0], i8: [0x2d, 0], i16: [0x2f, 1], i32: [0x28, 2], ptr: [0x28, 2], i64: [0x29, 3], float: [0x2a, 2], double: [0x2b, 3] };
const STORE = { i1: [0x3a, 0], i8: [0x3a, 0], i16: [0x3b, 1], i32: [0x36, 2], ptr: [0x36, 2], i64: [0x37, 3], float: [0x38, 2], double: [0x39, 3] };
const MASK = { i1: 1, i8: 255, i16: 65535 };

const SHARED = new Set(['orion_slots', 'orion_shape_rows']);

const QUOTED = /\bc"[^"]*"/g;

const nameOf = (word) => word[1] === '"' ? word.slice(2, -1) : word.slice(1);

// `runtime` has what the program lands beside: `has(name)` for its functions, `address(name)`
// for its data, `room(n)` for memory of the program's own, and `table`, the first free place in
// the table. Answers the module's bytes, what to put in memory, and how much table it needs.
export function llToWasm(text, runtime, roots = ['main', 'orion_map_get', 'orion_map_has']) {
  const lines = text.split('\n');
  const globals = new Map(), defined = new Map(), declared = new Map();

  // What there is, before any of it is read.
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    if (line[0] === '@') {
      const r = new Reader(line), name = nameOf(r.next());
      r.need('=');
      const outside = r.is('external');
      const type = r.type();
      globals.set(name, { type, outside, r, line: i });
    } else if (line.startsWith('define ') || line.startsWith('declare ')) {
      const isOurs = line.startsWith('define '), r = new Reader(line);
      r.next();
      const back = r.type(), name = nameOf(r.next()), takes = [], names = [];
      let varies = false;
      r.need('(');
      while (!r.is(')')) {
        if (r.is('...')) varies = true;
        else { takes.push(r.type()); r.skip(); if (r.word[0] === '%') names.push(r.next()); }
        r.is(',');
      }
      const it = { name, back, takes, names, varies, from: i + 1 };
      if (!isOurs) { declared.set(name, it); continue; }
      while (lines[++i] !== '}');
      it.to = i;
      defined.set(name, it);
    }
  }

  // Only what the page can come to is made: every program carries the whole of its helpers.
  const reached = new Set(), ask = roots.filter((name) => defined.has(name));
  while (ask.length) {
    const name = ask.pop();
    if (reached.has(name)) continue;
    reached.add(name);
    const it = defined.get(name) || globals.get(name);
    if (!it) continue;
    for (let i = it.line ?? it.from; i <= (it.line ?? it.to); i++) {
      for (const m of lines[i].replace(QUOTED, '').matchAll(/@("[^"]*"|[-\w.$]+)/g)) ask.push(nameOf(m[0]));
    }
  }
  for (const all of [defined, globals]) for (const name of [...all.keys()]) if (!reached.has(name)) all.delete(name);

  let size = 0;
  for (const [name, it] of globals) {
    if (it.outside) { it.address = runtime.address(name); continue; }
    // Tables that the runtime has by name lie where it has them.
    if (SHARED.has(name)) it.address = runtime.address(name);
    size = up(size, 16);
    it.at = size;
    size += sizeOf(it.type);
  }
  const base = runtime.room(size + 16), data = new Uint8Array(size), view = new DataView(data.buffer);
  for (const it of globals.values()) it.address ??= base + it.at;

  const types = new Map(), typeList = [], imports = new Map(), tabled = new Map();
  const typeIndex = (takes, back) => {
    const key = `${takes.map((t) => WORD[t]).join('')}:${back.map((t) => WORD[t]).join('')}`;
    if (!types.has(key)) { types.set(key, typeList.length); typeList.push(key); }
    return types.get(key);
  };
  const signature = (it) => typeIndex([...it.takes.flatMap(flat), ...(it.varies ? ['ptr'] : [])], flat(it.back));
  const pointerTo = (name) => {
    if (globals.has(name)) return globals.get(name).address;
    if (!tabled.has(name)) tabled.set(name, tabled.size);
    return runtime.table + tabled.get(name);
  };

  // A value that is known when the program is written, as a number, or a BigInt for an i64.
  function constant(r, type) {
    if (r.is('getelementptr')) {
      r.skip();
      r.need('(');
      const of = r.type();
      r.need(','); r.need('ptr');
      let at = constant(r, 'ptr');
      while (r.is(',')) { const by = r.type(); at += Number(constant(r, by)) * sizeOf(of); }
      r.need(')');
      return at;
    }
    if (r.is('ptrtoint') || r.is('inttoptr')) {
      r.need('(');
      const from = r.type(), v = constant(r, from);
      r.need('to'); r.type(); r.need(')');
      return type === 'i64' ? BigInt(v) : Number(v);
    }
    const word = r.next();
    if (word[0] === '@') return pointerTo(nameOf(word));
    if (word === 'null' || word === 'undef' || word === 'poison' || word === 'zeroinitializer') return type === 'i64' ? 0n : 0;
    if (word === 'true') return 1;
    if (word === 'false') return 0;
    if (type === 'float' || type === 'double') return real(word);
    if (type === 'i64') return BigInt.asIntN(64, BigInt(word));
    return MASK[type] ? Number(word) & MASK[type] : Number(word);
  }

  function fill(r, type, at) {
    if (r.is('zeroinitializer') || r.is('undef')) return;
    if (typeof type === 'string') {
      const v = constant(r, type);
      if (type === 'i64') view.setBigInt64(at, v, true);
      else if (type === 'double') view.setFloat64(at, v, true);
      else if (type === 'float') view.setFloat32(at, v, true);
      else if (SIZE[type] === 4) view.setInt32(at, v, true);
      else if (type === 'i16') view.setInt16(at, v, true);
      else data[at] = v;
      return;
    }
    if (r.word.startsWith('c"')) {
      const own = r.next();
      for (let i = 2; i < own.length - 1; at++) {
        if (own[i] === '\\') { data[at] = parseInt(own.slice(i + 1, i + 3), 16); i += 3; } else {
          const code = own.codePointAt(i);
          if (code < 128) { data[at] = code; i++; } else { const more = new TextEncoder().encode(String.fromCodePoint(code)); data.set(more, at); at += more.length - 1; i += code > 0xffff ? 2 : 1; }
        }
      }
      return;
    }
    r.next();
    const parts = type.parts || Array.from({ length: type.count }, () => type.of);
    let to = at;
    for (const part of parts) { to = up(to, alignOf(part)); r.type(); fill(r, part, to); to += sizeOf(part); r.is(','); }
    r.next();
  }

  // Calls are written by number, and what is taken in is counted first.
  function note(name) {
    if (defined.has(name) || imports.has(name) || name.startsWith('llvm.')) return;
    const it = declared.get(name);
    imports.set(name, { ...it, index: imports.size });
  }
  for (const [name, it] of globals) if (!it.outside) fill(it.r, it.type, it.at);
  const helpers = [['page_mul_over', ['i64', 'i64'], 'i32'], ['fmod', ['double', 'double'], 'double']];
  for (const [name, takes, back] of helpers) if (!imports.has(name)) imports.set(name, { name, takes, back, index: imports.size });
  for (const name of reached) if (!globals.has(name) && !defined.has(name) && declared.has(name)) note(name);
  const missing = [...imports.keys()].filter((name) => !runtime.has(name));
  if (missing.length) throw Object.assign(new Error(`a page has no ${missing.map((name) => `\`${name}\``).join(', ')}`), { missing });
  let next = imports.size;
  for (const it of defined.values()) it.index = next++;

  const bodies = [];
  for (const it of defined.values()) bodies.push(body(it));

  function body(fn) {
    const code = new Bytes(1024), locals = [], held = new Map();
    let count = 0, tookStack = -1;
    const param = (type) => { for (const _ of flat(type)) count++; };
    fn.takes.forEach((type, i) => { held.set(fn.names[i], { type, at: count }); param(type); });
    const local = (kind) => { locals.push(kind); return count++; };
    const room = (type) => { const at = count; for (const t of flat(type)) local(WORD[t]); return at; };

    // The blocks, each with its phis, its lines and where it goes.
    const blocks = [];
    let block = null;
    for (let i = fn.from; i < fn.to; i++) {
      let line = lines[i];
      const label = /^("[^"]*"|[-\w.$]+):/.exec(line);
      if (label) { block = { name: label[1].replace(/"/g, ''), phis: [], rows: [], goes: [] }; blocks.push(block); continue; }
      if (!/\S/.test(line) || /^\s*;/.test(line)) continue;
      if (!block) { block = { name: '', phis: [], rows: [], goes: [] }; blocks.push(block); }
      const r = new Reader(line);
      let into = null;
      if (r.word[0] === '%') { into = r.next(); r.need('='); }
      r.skip();
      const what = r.next();
      if (what === 'phi') {
        const type = r.type(), from = new Map();
        while (r.is('[')) {
          // Read later, when the names have places.
          const at = r.at, word = r.word;
          let depth = 0;
          while (depth || r.word !== ',') { if (r.word === '(' || r.word === '{' || r.word === '<') depth++; if (r.word === ')' || r.word === '}' || r.word === '>') depth--; r.next(); }
          r.next();
          from.set(nameOf(r.next()), { at, word, line });
          r.need(']'); r.is(',');
        }
        const it = { type, from, at: room(type) };
        held.set(into, it);
        block.phis.push(it);
        continue;
      }
      if (what === 'br') {
        if (r.is('label')) block.end = { to: nameOf(r.next()) };
        else { r.need('i1'); const at = { at: r.at, word: r.word, line }; r.next(); r.need(','); r.need('label'); const yes = nameOf(r.next()); r.need(','); r.need('label'); block.end = { if: at, yes, no: nameOf(r.next()) }; }
      } else if (what === 'ret' || what === 'unreachable') block.end = { what, r };
      else if (what === 'switch') throw new Error('a page does not know switch');
      else block.rows.push({ into, what, r, line });
      // What follows without a label is a block that nobody goes to.
      if (block.end) block = null;
    }

    const byName = new Map(blocks.map((b) => [b.name, b]));
    // The first block may have no label; LLVM then counts it as one more number, which nobody goes to.
    const start = blocks[0];
    const goesTo = (b) => !b.end ? [] : b.end.to !== undefined ? [byName.get(b.end.to)] : b.end.if ? [byName.get(b.end.yes), byName.get(b.end.no)] : [];
    const order = [], seen = new Set([start]);
    const walk = [[start, 0]];
    while (walk.length) {
      const top = walk[walk.length - 1], goes = goesTo(top[0]);
      if (top[1] < goes.length) { const to = goes[top[1]++]; if (!seen.has(to)) { seen.add(to); walk.push([to, 0]); } } else { order.push(top[0]); walk.pop(); }
    }
    order.reverse();
    order.forEach((b, i) => { b.nr = i; b.from = []; b.kids = []; });
    for (const b of order) for (const to of goesTo(b)) to.from.push(b);
    // Who one must have passed to come to a block (Cooper, Harvey and Kennedy).
    start.over = start;
    for (let again = true; again;) {
      again = false;
      for (const b of order) {
        if (b === start) continue;
        let over = null;
        for (const p of b.from) {
          if (!p.over) continue;
          if (!over) { over = p; continue; }
          let x = p, y = over;
          while (x !== y) { while (x.nr > y.nr) x = x.over; while (y.nr > x.nr) y = y.over; }
          over = x;
        }
        if (b.over !== over) { b.over = over; again = true; }
      }
    }
    for (const b of order) {
      if (b !== start) b.over.kids.push(b);
      b.meets = new Set(b.from.filter((p) => p.nr < b.nr)).size > 1 || b.from.filter((p) => p.nr < b.nr).length > 1;
      b.turns = b.from.some((p) => p.nr >= b.nr);
    }

    const push = (type, v) => {
      const kind = WORD[type];
      if (kind === 'i') code.byte(0x41).signed(v | 0);
      else if (kind === 'l') code.byte(0x42).signed(v);
      else if (kind === 'd') { bits.setFloat64(0, v, true); code.byte(0x44, ...new Uint8Array(bits.buffer)); } else { bits.setFloat32(0, v, true); code.byte(0x43, ...new Uint8Array(bits.buffer, 0, 4)); }
    };
    const get = (at) => code.byte(0x20).whole(at);
    const set = (at) => code.byte(0x21).whole(at);
    // An operand as something to push whole, or one plain value of.
    const operand = (r, type) => {
      r.skip();
      if (r.word[0] === '%') {
        const name = r.next(), it = held.get(name);
        if (!it) throw new Error(`${name} has no place in ${fn.name}`);
        return { one: (i) => get(it.at + i) };
      }
      if (typeof type !== 'string') {
        const parts = flat(type);
        if (r.word === '{' || r.word === '<' || r.word === '[') {
          r.next();
          const vs = [];
          while (!/^[}\]>]$/.test(r.word)) { const t = r.type(); if (typeof t !== 'string') throw new Error('a page does not know such a constant'); vs.push(constant(r, t)); r.is(','); }
          r.next();
          return { one: (i) => push(parts[i], vs[i]) };
        }
        r.next();
        return { one: (i) => push(parts[i], WORD[parts[i]] === 'l' ? 0n : 0) };
      }
      const v = constant(r, type);
      return { v, one: () => push(type, v) };
    };
    const every = (type, x) => flat(type).forEach((_, i) => x.one(i));
    const keep = (name, type) => { const at = room(type); held.set(name, { type, at }); return at; };
    // Places first: a phi may ask for what is worked out further down.
    for (const b of order) for (const row of b.rows) if (row.into) row.at = keep(row.into, resultOf(row));

    function resultOf({ what, line }) {
      const r = new Reader(line);
      r.next(); r.need('='); r.skip(); r.next();
      if (what === 'alloca' || what === 'getelementptr') return 'ptr';
      if (what === 'icmp' || what === 'fcmp') { r.next(); r.skip(); while (r.word in COMPARE || r.word in REAL_COMPARE) r.next(); const t = r.type(); return typeof t === 'string' ? 'i1' : { count: t.count, of: 'i1', parts: null, vector: true }; }
      if (/^(trunc|zext|sext|fpext|fptrunc|ptrtoint|inttoptr|bitcast|sitofp|uitofp|fptosi|fptoui)$/.test(what)) return new Reader(line.slice(line.lastIndexOf(' to ') + 4)).type();
      if (what === 'select') { r.type(); operandSkip(r); r.need(','); return r.type(); }
      if (what === 'extractvalue') { let t = r.type(); operandSkip(r); while (r.is(',')) { const n = Number(r.next()); t = t.parts ? t.parts[n] : t.of; } return t; }
      if (what === 'extractelement') return r.type().of;
      if (what === 'shufflevector') { const t = r.type(), n = Number(/<(\d+) x i32>/.exec(line)[1]); return { count: n, of: t.of, parts: null, vector: true }; }
      return r.type();
    }
    function operandSkip(r) {
      let depth = 0;
      while (r.word && (depth || r.word !== ',')) { if (/^[({<[]$/.test(r.word)) depth++; if (/^[)}>\]]$/.test(r.word)) depth--; r.next(); }
    }

    const mask = (type) => { if (MASK[type]) code.byte(0x41).signed(MASK[type]).byte(0x71); };
    const asSigned = (type) => { if (type === 'i8') code.byte(0xc0); else if (type === 'i16') code.byte(0xc1); else if (type === 'i1') code.byte(0x41, 0x1f, 0x74, 0x41, 0x1f, 0x75); };
    const memory = ([op, align], offset) => code.byte(op, 0).whole(offset);   // alignment is only a hint
    const call = (name) => code.byte(0x10).whole((defined.get(name) || imports.get(name)).index);
    const stackTo = () => { if (tookStack >= 0) { get(tookStack); code.byte(0x24, 0); } };

    function two(what, type, x, y, at) {
      flat(type).forEach((t, i) => {
        const kind = WORD[t], signed = what === 'sdiv' || what === 'srem' || what === 'ashr';
        x.one(i); if (signed && kind === 'i') asSigned(t);
        y.one(i); if (signed && kind === 'i' && what !== 'ashr') asSigned(t);
        if (what in INT) { code.byte((kind === 'l' ? 0x7c : 0x6a) + INT[what]); mask(t); } else if (what in REAL) code.byte((kind === 'd' ? 0xa0 : 0x92) + REAL[what]);
        else if (what === 'frem') {
          if (kind === 'f') throw new Error('a page does not know frem float');
          call('fmod');
        }
        set(at + i);
      });
    }
    function compare(how, type, x, y, at) {
      flat(type).forEach((t, i) => {
        const kind = WORD[t];
        const signed = how[0] === 's' && kind === 'i' && MASK[t];
        x.one(i); if (signed) asSigned(t);
        y.one(i); if (signed) asSigned(t);
        code.byte((kind === 'l' ? 0x51 : 0x46) + COMPARE[how]);
        set(at + i);
      });
    }
    function compareReal(how, type, x, y, at) {
      flat(type).forEach((t, i) => {
        const from = WORD[t] === 'd' ? 0x61 : 0x5b;
        const ask = (one) => {
          if (one === 'one') { ask('olt'); ask('ogt'); code.byte(0x72); } else if (one === 'ord') { x.one(i); x.one(i); code.byte(from); y.one(i); y.one(i); code.byte(from, 0x71); } else { x.one(i); y.one(i); code.byte(from + REAL_COMPARE[one]); }
        };
        if (how === 'uno') { ask('ord'); code.byte(0x45); } else if (how in OPPOSITE) { ask(OPPOSITE[how]); code.byte(0x45); } else ask(how);
        set(at + i);
      });
    }
    function turn(what, from, to, x, at) {
      const a = flat(from), b = flat(to);
      if (a.length !== b.length) throw new Error('a page does not know such a bitcast');
      a.forEach((s, i) => {
        const t = b[i], k = WORD[s] + WORD[t];
        x.one(i);
        if (what === 'trunc') { if (k === 'li') code.byte(0xa7); mask(t); } else if (what === 'zext') { if (k === 'il') code.byte(0xad); } else if (what === 'sext') { asSigned(s); if (k === 'il') code.byte(0xac); mask(t); } else if (what === 'ptrtoint') { if (k === 'il') code.byte(0xad); } else if (what === 'inttoptr') { if (k === 'li') code.byte(0xa7); } else if (what === 'fpext') code.byte(0xbb);
        else if (what === 'fptrunc') code.byte(0xb6);
        else if (what === 'sitofp' || what === 'uitofp') { const u = what === 'uitofp' ? 1 : 0; if (!u) asSigned(s); code.byte({ id: 0xb7, ld: 0xb9, if: 0xb2, lf: 0xb4 }[k] + u); } else if (what === 'fptosi' || what === 'fptoui') { code.byte(0xfc, { fi: 0, di: 2, fl: 4, dl: 6 }[k] + (what === 'fptoui' ? 1 : 0)); mask(t); } else if (what === 'bitcast') { const op = { fi: 0xbc, dl: 0xbd, if: 0xbe, ld: 0xbf }[k]; if (op) code.byte(op); else if (k[0] !== k[1]) throw new Error('a page does not know such a bitcast'); }
        set(at + i);
      });
    }

    function instruction({ into, what, r, line, at }) {
      if (what in INT || what in REAL || what === 'frem') {
        const type = r.type(), x = operand(r, type);
        r.need(',');
        return two(what, type, x, operand(r, type), at);
      }
      switch (what) {
        case 'icmp': case 'fcmp': {
          r.skip();
          const how = r.next(), type = r.type(), x = operand(r, type);
          r.need(',');
          return (what === 'icmp' ? compare : compareReal)(how, type, x, operand(r, type), at);
        }
        case 'fneg': { const type = r.type(), x = operand(r, type); flat(type).forEach((t, i) => { x.one(i); code.byte(WORD[t] === 'd' ? 0x9a : 0x8c); set(at + i); }); return; }
        case 'trunc': case 'zext': case 'sext': case 'fpext': case 'fptrunc': case 'ptrtoint': case 'inttoptr': case 'bitcast': case 'sitofp': case 'uitofp': case 'fptosi': case 'fptoui': {
          const from = r.type(), x = operand(r, from);
          r.need('to');
          return turn(what, from, r.type(), x, at);
        }
        case 'load': {
          const type = r.type();
          r.need(','); r.need('ptr');
          const p = operand(r, 'ptr');
          places(type).forEach(([t, off], i) => { p.one(0); memory(LOAD[t], off); set(at + i); });
          return;
        }
        case 'store': {
          const type = r.type(), x = operand(r, type);
          r.need(','); r.need('ptr');
          const p = operand(r, 'ptr');
          places(type).forEach(([t, off], i) => { p.one(0); x.one(i); memory(STORE[t], off); });
          return;
        }
        case 'getelementptr': {
          r.skip();
          let of = r.type();
          r.need(','); r.need('ptr');
          operand(r, 'ptr').one(0);
          let first = true, fixed = 0;
          while (r.is(',')) {
            const by = r.type(), x = operand(r, by);
            if (!first && of.parts) { const n = Number(x.v); let off = 0; of.parts.forEach((part, i) => { off = up(off, alignOf(part)); if (i < n) off += sizeOf(part); }); fixed += off; of = of.parts[n]; continue; }
            if (!first) of = of.of;
            first = false;
            if (x.v !== undefined) { fixed += Number(x.v) * sizeOf(of); continue; }
            x.one(0);
            if (by === 'i64') code.byte(0xa7);
            if (sizeOf(of) !== 1) { push('i32', sizeOf(of)); code.byte(0x6c); }
            code.byte(0x6a);
          }
          if (fixed) { push('i32', fixed); code.byte(0x6a); }
          return set(at);
        }
        case 'alloca': {
          const type = r.type();
          let many = null;
          if (r.is(',') && r.word !== 'align') { const by = r.type(); many = operand(r, by); if (by === 'i64' && many.v === undefined) throw new Error('a page does not know such an alloca'); }
          code.byte(0x23, 0);
          push('i32', up(sizeOf(type), 16));
          if (many) { many.v !== undefined ? push('i32', Number(many.v)) : many.one(0); code.byte(0x6c); }
          code.byte(0x6b);
          set(at); get(at); code.byte(0x24, 0);
          return;
        }
        case 'select': {
          r.type();
          const c = operand(r, 'i1');
          r.need(',');
          const type = r.type(), x = operand(r, type);
          r.need(','); r.type();
          const y = operand(r, type);
          flat(type).forEach((_, i) => { x.one(i); y.one(i); c.one(0); code.byte(0x1b); set(at + i); });
          return;
        }
        case 'extractvalue': {
          let type = r.type(), from = 0;
          const x = operand(r, type);
          while (r.is(',')) { const n = Number(r.next()); for (let i = 0; i < n; i++) from += flat(type.parts ? type.parts[i] : type.of).length; type = type.parts ? type.parts[n] : type.of; }
          flat(type).forEach((_, i) => { x.one(from + i); set(at + i); });
          return;
        }
        case 'insertvalue': {
          const type = r.type(), x = operand(r, type);
          r.need(',');
          const part = r.type(), v = operand(r, part);
          let of = type, from = 0;
          while (r.is(',')) { const n = Number(r.next()); for (let i = 0; i < n; i++) from += flat(of.parts ? of.parts[i] : of.of).length; of = of.parts ? of.parts[n] : of.of; }
          const long = flat(part).length;
          flat(type).forEach((_, i) => { if (i >= from && i < from + long) v.one(i - from); else x.one(i); set(at + i); });
          return;
        }
        case 'insertelement': case 'extractelement': {
          const type = r.type(), x = operand(r, type);
          r.need(',');
          if (what === 'extractelement') { const by = r.type(), n = operand(r, by).v; if (n === undefined) throw new Error('a page does not know such an extractelement'); x.one(Number(n)); return set(at); }
          const v = operand(r, r.type());
          r.need(',');
          const by = r.type(), n = operand(r, by).v;
          if (n === undefined) throw new Error('a page does not know such an insertelement');
          flat(type).forEach((_, i) => { if (i === Number(n)) v.one(0); else x.one(i); set(at + i); });
          return;
        }
        case 'shufflevector': {
          const type = r.type(), x = operand(r, type);
          r.need(','); r.type();
          const y = operand(r, type);
          r.need(',');
          const by = r.type(), from = [];
          if (r.word === '<') { r.next(); while (!r.is('>')) { r.type(); const word = r.next(); from.push(/^\d/.test(word) ? Number(word) : 0); r.is(','); } } else while (from.length < by.count) from.push(0);
          from.forEach((n, i) => { if (n < type.count) x.one(n); else y.one(n - type.count); set(at + i); });
          return;
        }
        case 'call': return calls(into, r, line, at);
        case 'fence': return;
        default: throw new Error(`a page does not know \`${what}\``);
      }
    }

    function calls(into, r, line, at) {
      let back = r.type(), sig = null;
      if (r.is('(')) { while (!r.is(')')) r.next(); sig = true; }
      const who = r.next(), args = [];
      r.need('(');
      while (!r.is(')')) { const type = r.type(); args.push([type, operand(r, type)]); r.is(','); }
      const settle = () => { const n = flat(back).length; for (let i = n - 1; i >= 0; i--) if (into) set(at + i); else code.byte(0x1a); };
      if (who[0] === '%') {
        for (const [type, x] of args) every(type, x);
        get(held.get(who).at);
        code.byte(0x11).whole(typeIndex(args.flatMap(([type]) => flat(type)), flat(back))).byte(0);
        return settle();
      }
      const name = nameOf(who);
      if (name.startsWith('llvm.')) return intrinsic(name, args, at);
      const it = defined.get(name) || imports.get(name);
      if (!it.varies) {
        // Such a call stands only where the program never comes; clang makes a stop of it too.
        const kinds = (all) => all.flatMap(flat).map((t) => WORD[t]).join('');
        if (kinds(args.map(([type]) => type)) !== kinds(it.takes)) { code.byte(0x00); return undefined; }
        for (const [type, x] of args) every(type, x);
        call(name);
        return settle();
      }
      // What varies lies on the stack, one after another.
      const own = args.slice(0, it.takes.length), rest = args.slice(it.takes.length);
      let long = 0;
      const lies = rest.map(([type]) => { long = up(long, SIZE[type]); const here = long; long += SIZE[type]; return here; });
      const spare = local('i');
      code.byte(0x23, 0); push('i32', up(long, 16) || 16); code.byte(0x6b); set(spare);
      rest.forEach(([type, x], i) => { get(spare); x.one(0); memory(STORE[type], lies[i]); });
      for (const [type, x] of own) every(type, x);
      get(spare); get(spare); code.byte(0x24, 0);
      call(name);
      settle();
      get(spare); push('i32', up(long, 16) || 16); code.byte(0x6a, 0x24, 0);
      return undefined;
    }

    function intrinsic(name, args, at) {
      const [, type] = args.length ? [0, args[0][0]] : [], x = args[0]?.[1], y = args[1]?.[1];
      const over = /^llvm\.s(add|sub|mul)\.with\.overflow\.i64$/.exec(name);
      if (over) {
        x.one(0); y.one(0); code.byte({ add: 0x7c, sub: 0x7d, mul: 0x7e }[over[1]]); set(at);
        if (over[1] === 'mul') { x.one(0); y.one(0); call('page_mul_over'); return set(at + 1); }
        // add: the sum's sign is neither's. sub: the first two differ, and the sum differs from the first.
        x.one(0); (over[1] === 'add' ? get(at) : y.one(0)); code.byte(0x85);
        (over[1] === 'add' ? y.one(0) : x.one(0)); get(at); code.byte(0x85, 0x83);
        push('i64', 0n); code.byte(0x53);
        return set(at + 1);
      }
      const plain = { fabs: 0, ceil: 2, floor: 3, trunc: 4, rint: 5, nearbyint: 5, roundeven: 5, sqrt: 6 }[name.split('.')[1]];
      if (plain !== undefined) { flat(type).forEach((t, i) => { x.one(i); code.byte((WORD[t] === 'd' ? 0x99 : 0x8b) + plain); set(at + i); }); return; }
      if (/^llvm\.(memcpy|memmove|memset)\./.test(name)) {
        x.one(0); y.one(0); args[2][1].one(0); if (args[2][0] === 'i64') code.byte(0xa7);
        if (name.startsWith('llvm.memset')) code.byte(0xfc, 11, 0); else code.byte(0xfc, 10, 0, 0);
        return;
      }
      if (/^llvm\.(ctpop|ctlz|cttz)\.i(32|64)$/.test(name)) { x.one(0); code.byte((type === 'i64' ? 0x79 : 0x67) + { ctlz: 0, cttz: 1, ctpop: 2 }[name.split('.')[1]]); return set(at); }
      if (/^llvm\.(assume|lifetime|prefetch|dbg)/.test(name)) return;
      if (name === 'llvm.trap') { code.byte(0x00); return; }
      throw new Error(`a page does not know ${name}`);
    }

    // Loops and blocks out of who passes whom (Ramsey, "Beyond Relooper").
    const around = [];
    const later = ({ at, word, line }, type) => { const r = new Reader(line); r.at = at; r.word = word; return operand(r, type); };
    function go(from, to) {
      const sets = [];
      for (const phi of to.phis) {
        const given = phi.from.get(from.name) ?? phi.from.get(String(fn.names.length));
        if (!given) throw new Error(`a way into ${to.name} without a value`);
        every(phi.type, later(given, phi.type));
        flat(phi.type).forEach((_, i) => sets.push(phi.at + i));
      }
      while (sets.length) set(sets.pop());
      if (to.nr <= from.nr || to.meets) {
        const by = around.lastIndexOf(to);
        if (by < 0) throw new Error(`no way from ${from.name} to ${to.name}`);
        code.byte(0x0c).whole(around.length - 1 - by);
      } else tree(to);
    }
    function tree(b) {
      const meets = b.kids.filter((kid) => kid.meets).sort((x, y) => y.nr - x.nr);
      if (b.turns) { code.byte(0x03, 0x40); around.push(b); within(b, meets, 0); around.pop(); code.byte(0x0b); } else within(b, meets, 0);
    }
    function within(b, meets, i) {
      if (i < meets.length) {
        code.byte(0x02, 0x40);
        around.push(meets[i]);
        within(b, meets, i + 1);
        around.pop();
        code.byte(0x0b);
        return tree(meets[i]);
      }
      for (const row of b.rows) {
        try { instruction(row); } catch (why) { why.line ||= row.line.trim(); throw why; }
      }
      const end = b.end;
      if (!end || end.what === 'unreachable') return code.byte(0x00);
      if (end.what === 'ret') {
        const type = end.r.type();
        if (type !== 'void') every(type, operand(end.r, type));
        stackTo();
        return code.byte(0x0f);
      }
      if (end.to !== undefined) return go(b, byName.get(end.to));
      later(end.if, 'i1').one(0);
      code.byte(0x04, 0x40);
      around.push(null);
      go(b, byName.get(end.yes));
      code.byte(0x05);
      go(b, byName.get(end.no));
      around.pop();
      return code.byte(0x0b);
    }
    if (order.some((b) => b.rows.some((row) => row.what === 'alloca'))) { tookStack = local('i'); code.byte(0x23, 0); set(tookStack); }
    tree(start);
    code.byte(0x00, 0x0b);

    const whole = new Bytes(code.n + 64), runs = [];
    for (const kind of locals) { if (runs.length && runs[runs.length - 1][1] === kind) runs[runs.length - 1][0]++; else runs.push([1, kind]); }
    whole.whole(runs.length);
    for (const [n, kind] of runs) whole.whole(n).byte(CODE[kind]);
    return whole.all(code);
  }

  const out = new Bytes(1 << 16);
  out.byte(0, 0x61, 0x73, 0x6d, 1, 0, 0, 0);
  const section = (id, fillIt) => { const own = new Bytes(1024); fillIt(own); out.byte(id).whole(own.n).all(own); };
  const signatures = [...imports.values(), ...defined.values()].map(signature);
  section(1, (s) => {
    s.whole(typeList.length);
    for (const key of typeList) { const [takes, back] = key.split(':'); s.byte(0x60).whole(takes.length).byte(...[...takes].map((k) => CODE[k])).whole(back.length).byte(...[...back].map((k) => CODE[k])); }
  });
  section(2, (s) => {
    s.whole(imports.size + 3);
    for (const [name, it] of imports) s.name('r').name(name).byte(0).whole(signatures[it.index]);
    s.name('r').name('memory').byte(2, 0, 0);
    s.name('r').name('__indirect_function_table').byte(1, 0x70, 0, 0);
    s.name('r').name('__stack_pointer').byte(3, 0x7f, 1);
  });
  section(3, (s) => { s.whole(defined.size); for (const it of defined.values()) s.whole(signatures[it.index]); });
  const shown = [...defined.values()].filter((it) => !lines[it.from - 1].startsWith('define internal'));
  section(7, (s) => { s.whole(shown.length); for (const it of shown) s.name(it.name).byte(0).whole(it.index); });
  if (tabled.size) {
    section(9, (s) => {
      s.whole(1).byte(0, 0x41).signed(runtime.table).byte(0x0b).whole(tabled.size);
      for (const name of tabled.keys()) s.whole((defined.get(name) || imports.get(name)).index);
    });
  }
  section(10, (s) => { s.whole(bodies.length); for (const b of bodies) s.whole(b.n).all(b); });
  // Names, so that a fault says where it was.
  section(0, (s) => {
    s.name('name');
    const names = new Bytes(4096);
    names.whole(imports.size + defined.size);
    for (const it of [...imports.values(), ...defined.values()]) names.whole(it.index).name(it.name);
    s.byte(1).whole(names.n).all(names);
  });
  const put = [[base, data]];
  for (const name of SHARED) { const it = globals.get(name); if (it && !it.outside) put.push([it.address, data.subarray(it.at, it.at + sizeOf(it.type))]); }
  return { bytes: out.done(), put, table: tabled.size, takes: [...imports.keys()] };
}
