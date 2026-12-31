// A page's program that counts what it does: the same program, with a number `orion_work` beside its other exports that
// grows by one for each instruction it carries out. A clock tells something else each time, and on each computer; this does
// not, so a program that has begun to do more can be told from a computer that is busy. tools/speed.js holds it to that.
//
//   const { countWork } = require('./wasm_work.js');
//   countWork(bytes) -> bytes
//   countWork(bytes, { copies: true })     each 16 bytes that are copied or filled at once count as an instruction too
//
// The count is added where the way through a function may part: once for all that is done up to the next such place.

const COUNTER = 'orion_work';

function countWork(bytes, { copies = false } = {}) {
  let at = 8;
  const whole = () => { let out = 0, by = 1; for (;;) { const b = bytes[at++]; out += (b & 127) * by; if (b < 128) return out; by *= 128; } };
  const skip = () => { while (bytes[at++] > 127); };
  const leb = (n) => { const out = []; do { const more = n > 127; out.push(n % 128 + (more ? 128 : 0)); n = Math.floor(n / 128); } while (n); return out; };
  const signed = (n) => { const out = []; for (;;) { const b = n & 127; n >>= 7; if (n === 0 && b < 64) { out.push(b); return out; } out.push(b | 128); } };

  const sections = [];
  while (at < bytes.length) { const id = bytes[at++], size = whole(); sections.push({ id, from: at, to: at + size }); at += size; }
  const find = (id) => sections.find((it) => it.id === id);

  let globals = 0;
  const imports = find(2);
  if (imports) {
    at = imports.from;
    for (let n = whole(); n > 0; n--) {
      for (let k = 0; k < 2; k++) { const long = whole(); at += long; }
      const kind = bytes[at++];
      if (kind === 0) skip();
      else if (kind === 3) { at += 2; globals++; } else {
        if (kind === 1) at++;
        const has = bytes[at++];
        skip();
        if (has & 1) skip();
      }
    }
  }
  at = find(6).from;
  const own = whole(), globalsFrom = at, counter = leb(globals + own), long = leb(globals + own + 1);

  // Past what stands after an instruction.
  const place = () => { const align = whole(); if (align & 64) skip(); skip(); };
  const past = (op) => {
    if (op >= 0x28 && op <= 0x3e) return place();
    switch (op) {
      case 0x02: case 0x03: case 0x04: case 0x0c: case 0x0d: case 0x10: case 0x12: case 0x20: case 0x21: case 0x22: case 0x23: case 0x24:
      case 0x25: case 0x26: case 0x3f: case 0x40: case 0x41: case 0x42: case 0xd0: case 0xd2: return skip();
      case 0x11: case 0x13: skip(); return skip();
      case 0x0e: for (let n = whole() + 1; n > 0; n--) skip(); return undefined;
      case 0x1c: for (let n = whole(); n > 0; n--) skip(); return undefined;
      case 0x43: at += 4; return undefined;
      case 0x44: at += 8; return undefined;
      case 0xfc: {
        const more = whole();
        if (more === 8 || more === 10 || more === 12 || more === 14) skip();
        if (more >= 8) skip();
        return undefined;
      }
      case 0xfd: {
        const more = whole();
        if (more <= 11 || more === 92 || more === 93) place();
        else if (more === 12 || more === 13) at += 16;
        else if (more >= 21 && more <= 34) at++;
        else if (more >= 84 && more <= 91) { place(); at++; }
        return undefined;
      }
      default:
        if (op <= 0x01 || op === 0x05 || op === 0x0b || op === 0x0f || op === 0x1a || op === 0x1b || op >= 0x45 && op <= 0xc4 || op === 0xd1) return undefined;
        throw new Error(`wasm_work.js does not know the instruction 0x${op.toString(16)}`);
    }
  };
  // loop, if, else, end, br, br_if, br_table, return: what comes after may be done another number of times.
  const PARTS = new Set([0x03, 0x04, 0x05, 0x0b, 0x0c, 0x0d, 0x0e, 0x0f]);

  const code = find(10), out = Buffer.alloc((code.to - code.from) * 4 + 1024);
  let end = 0;
  const put = (all) => { for (const b of all) out[end++] = b; };
  at = code.from;
  const many = whole();
  put(leb(many));
  for (let f = 0; f < many; f++) {
    const size = whole(), stop = at + size, sizeAt = end;
    end += 5;
    const localsFrom = at;
    for (let n = whole(); n > 0; n--) { skip(); at++; }
    end += bytes.copy(out, end, localsFrom, at);
    let from = at, n = 0;
    while (at < stop) {
      const here = at, op = bytes[at++];
      past(op);
      n++;
      // How much stands last before it: that is kept, added, and laid back.
      if (copies && op === 0xfc && (bytes[here + 1] === 10 || bytes[here + 1] === 11)) {
        end += bytes.copy(out, end, from, here);
        put([0x24, ...long, 0x23, ...counter, 0x23, ...long, 0xad, 0x42, 4, 0x88, 0x7c, 0x24, ...counter, 0x23, ...long]);
        from = here;
      }
      if (!PARTS.has(op)) continue;
      // The `end` of a block alone is nothing to do.
      if (at - from > 1 || op !== 0x0b) { put([0x23, ...counter, 0x42, ...signed(n), 0x7c, 0x24, ...counter]); }
      end += bytes.copy(out, end, from, at);
      from = at;
      n = 0;
    }
    if (at !== stop) throw new Error('wasm_work.js lost its way in a function');
    // Its size, in five bytes always.
    let left = end - sizeAt - 5;
    for (let k = 0; k < 5; k++) { out[sizeAt + k] = left & 127 | (k < 4 ? 128 : 0); left = Math.floor(left / 128); }
  }

  const exported = find(7);
  at = exported.from;
  const names = whole(), namesFrom = at;
  const parts = [bytes.subarray(0, 8)];
  for (const { id, from, to } of sections) {
    let body = [bytes.subarray(from, to)];
    if (id === 6) body = [Buffer.from(leb(own + 2)), bytes.subarray(globalsFrom, to), Buffer.from([0x7e, 1, 0x42, 0, 0x0b, 0x7f, 1, 0x41, 0, 0x0b])];
    if (id === 7) body = [Buffer.from(leb(names + 1)), bytes.subarray(namesFrom, to), Buffer.from([COUNTER.length, ...Buffer.from(COUNTER), 3, ...counter])];
    if (id === 10) body = [out.subarray(0, end)];
    parts.push(Buffer.from([id, ...leb(body.reduce((sum, it) => sum + it.length, 0))]), ...body);
  }
  return Buffer.concat(parts);
}

module.exports = { countWork };
