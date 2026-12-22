// Instantiate one .wasm and run main(); print JSON {actual} or {trap}. Run as
// a child process with a timeout so a wasm that infinite-loops is caught as a
// HANG instead of freezing the whole conformance sweep.
const fs = require('fs');
const wf = process.argv[2];
function readText(mem, ptr) {
  const u = new Uint8Array(mem.buffer);
  const l = u[ptr] | (u[ptr+1]<<8) | (u[ptr+2]<<16) | (u[ptr+3]<<24);
  return Buffer.from(u.subarray(ptr+4, ptr+4+l)).toString();
}
function allocText(mem, s) {
  const b = Buffer.from(s), dv = new DataView(mem.buffer), u8 = new Uint8Array(mem.buffer);
  const p = dv.getUint32(0, true); dv.setUint32(p, b.length, true); u8.set(b, p+4);
  dv.setUint32(0, p+4+b.length, true); return p;
}
(async () => {
  let M;
  const files = {}; // in-memory sandbox, matching the playground
  const slots = {};
  // The argument is the key's hash; the key's own address is left at 8.
  const slotKey = () => readText(M, new DataView(M.buffer).getUint32(8, true));
  const put = (kind, value) => { slots[slotKey()] = { kind, value }; return 0; };
  const read = (kinds) => {
    const held = slots[slotKey()];
    if (held && !kinds.includes(held.kind)) throw new Error(`slot holds ${held.kind}`);
    return held?.value;
  };
  const env = {
    __print: () => {}, host_sin: Math.sin, host_cos: Math.cos, host_sqrt: Math.sqrt, host_tan: Math.tan, host_exp: Math.exp, host_log: Math.log, host_pow: Math.pow, host_atan2: Math.atan2,
    __argc: () => 1, __argv: (i) => allocText(M, i === 0 ? 'prog' : ''),
    __file_write: (p, c) => { files[readText(M, p)] = readText(M, c); return 1; },
    __file_read: (p) => allocText(M, files[readText(M, p)] || ''),
    __slot_set: (k, v) => put('whole', v),
    __slot_set_text: (k, v) => put('text', v),
    __slot_set_real: (k, v) => put('real', v),
    __slot_get: () => read(['text']) ?? allocText(M, ''),
    __slot_get_int: () => read(['whole']) ?? 0,
    __slot_get_real: () => read(['whole', 'real']) ?? 0,
    __slot_has: () => (slotKey() in slots ? 1 : 0),
    __now: () => Date.now() | 0,
  };
  try {
    const inst = await WebAssembly.instantiate(fs.readFileSync(wf), { env });
    M = inst.instance.exports.memory;
    const actual = inst.instance.exports.main();
    process.stdout.write(JSON.stringify({ actual }));
  } catch (e) {
    process.stdout.write(JSON.stringify({ trap: String(e.message).slice(0, 80) }));
  }
})();
