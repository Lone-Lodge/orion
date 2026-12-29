// Orion in a page, from its text to what it prints: the compiler itself is here
// (compiler.wasm), and so is the runtime (base.wasm). `orionHost` is the one of
// runtime/orion_host.js, with its OrionExit.
import { llToWasm } from './ll_to_wasm.js';

const utf8 = new TextEncoder();

export function newOrion({ compiler, base, orbs, orionHost, OrionExit }) {
  const names = Object.keys(orbs), files = names.map((name) => utf8.encode(orbs[name]));

  // What only a page with a picture has is not there: a program that calls it is told so.
  const imports = (module, host) => {
    const all = {};
    for (const { module: from, name } of WebAssembly.Module.imports(module)) {
      (all[from] ||= {})[name] = (from === 'env' && host.env[name]) || (() => { throw new Error(`this page has no \`${name}\``); });
    }
    return all;
  };
  const ended = (work) => {
    try { return Number(work()); } catch (why) { if (why instanceof OrionExit) return why.code; throw why; }
  };

  // `{ ll }`, or what is wrong: `{ said }`. `beside` is what the program and its orbs embed:
  // bytes by their paths.
  function compile(source, beside = {}) {
    let said = '';
    const host = orionHost((text) => { said += text; });
    const raw = new WebAssembly.Instance(compiler, imports(compiler, host)).exports;
    const it = host.start({ exports: raw });
    const name = (text) => {
      const own = utf8.encode(`${text}\0`);
      if (own.length > it.names_room()) throw new Error('too many names');
      new Uint8Array(raw.memory.buffer).set(own, it.names());
    };
    const put = (path, bytes) => { name(path); const at = it.room(bytes.length); new Uint8Array(raw.memory.buffer).set(bytes, at); };
    names.forEach((orb, i) => put(`orbs/${orb}/lib.or`, files[i]));
    for (const [path, bytes] of Object.entries(beside)) put(path, bytes);
    // Only a program in a project has files of its own beside it.
    put('./Orbit.toml', utf8.encode('[package]\nname = "page"\n'));
    put('page.or', utf8.encode(source));
    name(names.join('\n'));
    if (ended(() => it.compile()) !== 0) return { said: said.trim() };
    name('page.ll');
    const at = it.room_of(), long = it.room_size();
    return { ll: new TextDecoder().decode(new Uint8Array(raw.memory.buffer, at, long)), said };
  }

  const begun = (write) => {
    const host = orionHost(write), raw = new WebAssembly.Instance(base, imports(base, host)).exports;
    return { it: host.start({ exports: raw }), raw };
  };
  // The runtime lies in the same places every time, so what is made for one fits the next.
  let place = null;
  function make(ll) {
    place ||= begun(() => {}).raw;
    return llToWasm(ll, {
      has: (name) => typeof place[name] === 'function',
      address: (name) => { if (!place[name]) throw new Error(`a page has no \`${name}\``); return place[name].value; },
      room: (n) => { const at = place.page_room(n); if (!at) throw new Error('this program holds more than a page has room for'); return at; },
      table: place.__indirect_function_table.length,
    });
  }

  // Runs what `make` made. `write(text, isError)` gets what it prints. Answers the exit code.
  function run(made, write) {
    const { it, raw } = begun(write);
    join(raw, made);
    return ended(() => it.main());
  }

  return { compile, make, run };
}

// Puts a program beside a runtime that has not begun: `raw` is what base.wasm exports.
export function join(raw, made) {
  const table = raw.__indirect_function_table, memory = new Uint8Array(raw.memory.buffer), words = new DataView(raw.memory.buffer);
  for (const [at, bytes] of made.put) memory.set(bytes, at);
  const first = table.grow(made.table + 3) + made.table;
  const program = new WebAssembly.Instance(new WebAssembly.Module(made.bytes), { r: raw }).exports;
  [['page_map_get', 'orion_map_get'], ['page_map_has', 'orion_map_has'], ['page_main', 'main']].forEach(([to, name], i) => {
    table.set(first + i, program[name]);
    words.setUint32(raw[to].value, first + i, true);
  });
}

// Whether what was made shows a window, and so needs a canvas: as `has_web_screen` in tools/orbit.or.
export const hasPicture = (made) => made.takes.some((name) => /^(wnd|gpu)_/.test(name));

// What was made as one file and back: how long its head is, the head as JSON, then all bytes.
export function packed(made) {
  const parts = [made.bytes, ...made.put.map(([, bytes]) => bytes)];
  const head = utf8.encode(JSON.stringify({ table: made.table, takes: made.takes, at: made.put.map(([at]) => at), long: parts.map((it) => it.length) }));
  const out = new Uint8Array(4 + head.length + parts.reduce((n, it) => n + it.length, 0));
  new DataView(out.buffer).setUint32(0, head.length, true);
  out.set(head, 4);
  let to = 4 + head.length;
  for (const it of parts) { out.set(it, to); to += it.length; }
  return out;
}
export function unpacked(file) {
  const long = new DataView(file.buffer, file.byteOffset).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(file.subarray(4, 4 + long)));
  let from = 4 + long;
  const [bytes, ...rest] = head.long.map((n) => file.subarray(from, from += n));
  return { bytes, table: head.table, takes: head.takes, put: rest.map((it, i) => [head.at[i], it]) };
}
