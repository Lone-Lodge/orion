// The page's side of runtime/orion_wasm.c. `orionHost(write)` gives the
// imports a compiled program needs; `write(text, isError)` gets what it
// prints. `host.start(instance)` answers what the program exports; call it
// through that. A program that ends itself throws an OrionExit with its code.
// `carrier` is for a page that carries letters for orbs/wire itself: `send(place, letter)`
// is called with what goes out, and `came` is a list to put `{ place, letter }` in.
class OrionExit extends Error {
  constructor(code) {
    super(`exit ${code}`);
    this.code = code;
  }
}

// C's `%.*g`: `precision` significant digits, ties to even, no trailing zeros.
function realText(v, precision) {
  if (Number.isNaN(v)) return 'nan';
  if (!Number.isFinite(v)) return v < 0 ? '-inf' : 'inf';
  const sign = v < 0 || Object.is(v, -0) ? '-' : '';
  if (v === 0) return sign + '0';
  const size = Math.abs(v), count = Math.max(precision, 1);
  let [digits, power] = size.toExponential(count - 1).split('e');
  const exact = size.toExponential(100).split('e')[0].replace('.', '');
  if (/^50*$/.test(exact.slice(count)) && '02468'.includes(exact[count - 1])) {
    digits = exact.slice(0, count);
    power = size.toExponential(100).split('e')[1];
  }
  digits = digits.replace('.', '').replace(/0+$/, '');
  power = Number(power);
  const pointed = (whole, rest) => (rest ? `${whole}.${rest}` : whole);
  if (power < -4 || power >= count) {
    const e = String(Math.abs(power)).padStart(2, '0');
    return `${sign}${pointed(digits[0], digits.slice(1))}e${power < 0 ? '-' : '+'}${e}`;
  }
  if (power < 0) return `${sign}0.${'0'.repeat(-power - 1)}${digits}`;
  return sign + pointed(digits.slice(0, power + 1).padEnd(power + 1, '0'), digits.slice(power + 1));
}

function textReal(text) {
  const word = /^\s*([+-]?)(inf|nan)/i.exec(text);
  if (word) return (word[1] === '-' ? -1 : 1) * (word[2].toLowerCase() === 'inf' ? Infinity : NaN);
  return parseFloat(text) || (/^\s*-/.test(text) ? -0 : 0);
}

// The function that repeats at the top of a stack that ran out, as the program
// names it: the compiler leaves a table of those that can call themselves.
function deepest(stack, exports) {
  const { memory, orion_recursive: table, __indirect_function_table: functions } = exports;
  if (!table || !functions) return '';   // built by an older orbit
  const times = {};
  for (const [, index] of String(stack).matchAll(/wasm-function\[(\d+)\]/g)) times[index] = (times[index] || 0) + 1;
  const words = new Uint32Array(memory.buffer), bytes = new Uint8Array(memory.buffer);
  let best = '', most = 1;
  for (let at = table.value / 4; words[at + 1]; at += 2) {
    const count = times[functions.get(words[at]).name] || 0;
    if (count <= most) continue;
    most = count;
    best = new TextDecoder().decode(bytes.subarray(words[at + 1], bytes.indexOf(0, words[at + 1])));
  }
  return best && ` in ${best}`;
}

// The page's speakers, for orbs/sound: each piece of sound begins where the one before it
// ends. A browser keeps them silent until somebody has touched the page; until then, and
// where there are none, the clock takes the samples.
function orionSpeakers() {
  const RATE = 48000, touches = ['pointerup', 'touchend', 'keydown'];
  let audio = null, also = null, end = 0, lead = 0.05, last = performance.now(), begun = false;
  const wake = () => {
    if (audio.state === 'running') touches.forEach((name) => removeEventListener(name, wake, true));
    else audio.resume().catch(() => {});
  };
  return {
    want: () => {
      if (!begun) {
        begun = true;
        if (typeof AudioContext !== 'undefined') {
          audio = new AudioContext({ sampleRate: RATE, latencyHint: 'interactive' });
          touches.forEach((name) => addEventListener(name, wake, true));
        }
      }
      const gone = performance.now() - last;
      last += gone;
      if (!audio || audio.state !== 'running') return Math.round(Math.min(gone, 100) * RATE / 1000);
      // A page with uneven turns is kept farther ahead, so that it need not crackle.
      if (end && end < audio.currentTime) lead = Math.min(lead + 0.01, 0.2);
      return Math.max(0, Math.round((audio.currentTime + lead - Math.max(end, audio.currentTime)) * RATE));
    },
    play: (samples) => {
      if (!audio || audio.state !== 'running') return;
      const frames = samples.length / 2, piece = audio.createBuffer(2, frames, RATE), source = audio.createBufferSource();
      for (let ear = 0; ear < 2; ear++) {
        const own = piece.getChannelData(ear);
        for (let i = 0; i < frames; i++) own[i] = samples[i * 2 + ear];
      }
      source.buffer = piece;
      source.connect(audio.destination);
      if (also) source.connect(also);
      end = Math.max(end, audio.currentTime + 0.005);
      source.start(end);
      end += frames / RATE;
    },
    // What is heard, for a film of the page.
    heard: () => { if (audio && !also) also = audio.createMediaStreamDestination(); return also ? also.stream.getAudioTracks() : []; },
    close: () => { if (audio) audio.close().catch(() => {}); audio = null; },
  };
}

// What the browser keeps for the page, for orbs/save. It keeps text, so fifteen bits go
// in a letter, all of them letters that are whole on their own. A page that may not keep
// anything, or has no room left, is told so when it saves.
// There is room for some megabytes there. A large game goes in the browser's database, which
// answers later than a program can wait: what is in it is read when the page starts.
function orionSaves() {
  const kept = () => { try { return globalThis.localStorage || null; } catch { return null; } };
  const letters = (bytes) => {
    const out = [`${bytes.length}:`], some = [];
    let held = 0, bits = 0;
    const add = (v) => { if (some.push(v + 256) === 8192) out.push(String.fromCharCode(...some.splice(0))); };
    for (const byte of bytes) {
      held = held << 8 | byte;
      bits += 8;
      if (bits >= 15) { bits -= 15; add(held >> bits); held &= (1 << bits) - 1; }
    }
    if (bits) add(held << (15 - bits));
    return out.join('') + String.fromCharCode(...some);
  };
  const read = (text) => {
    const from = text.indexOf(':') + 1, out = new Uint8Array(parseInt(text, 10) || 0);
    let held = 0, bits = 0, at = 0;
    for (let i = from; i < text.length; i++) {
      held = held << 15 | (text.charCodeAt(i) - 256);
      bits += 15;
      while (bits >= 8) { bits -= 8; out[at++] = held >> bits; held &= (1 << bits) - 1; }
    }
    return out;
  };
  const large = 1 << 20, shelf = new Map();
  let base = null;
  const later = (what) => {
    if (!base) return;
    try {
      const deal = base.transaction('saves', 'readwrite');
      deal.onabort = () => console.warn(`orion: a saved game was not kept: ${deal.error}`);
      what(deal.objectStore('saves'));
    } catch (why) { console.warn(`orion: a saved game was not kept: ${why}`); }
  };
  try {
    const asked = globalThis.indexedDB.open('orion', 1);
    asked.onupgradeneeded = () => asked.result.createObjectStore('saves');
    asked.onsuccess = () => {
      base = asked.result;
      base.transaction('saves').objectStore('saves').openCursor().onsuccess = ({ target }) => {
        if (!target.result) return;
        if (!shelf.has(target.result.key)) shelf.set(target.result.key, target.result.value);
        target.result.continue();
      };
    };
    asked.onerror = () => {};
  } catch { /* A page without one keeps what there is room for. */ }
  const forget = (name) => { if (shelf.delete(name)) later((saves) => saves.delete(name)); };
  const guarded = (what, other) => (...given) => { try { return what(kept(), ...given); } catch { return other; } };
  return {
    put: guarded((store, name, bytes) => {
      if (base && bytes.length > large) {
        // Its own copy: these bytes are the program's memory, and it goes on using that.
        const own = bytes.slice();
        shelf.set(name, own);
        later((saves) => saves.put(own, name));
        if (store) store.removeItem(`orion:${name}`);
        return 1;
      }
      store.setItem(`orion:${name}`, letters(bytes));
      forget(name);
      return 1;
    }, 0),
    get: guarded((store, name) => { if (shelf.has(name)) return shelf.get(name); const text = store.getItem(`orion:${name}`); return text === null ? null : read(text); }, null),
    drop: guarded((store, name) => { forget(name); store.removeItem(`orion:${name}`); }),
    names: guarded((store, game) => [...Object.keys(store || {}), ...[...shelf.keys()].map((name) => `orion:${name}`)]
      .filter((key) => key.startsWith(`orion:${game}/`)).map((key) => `${key.slice(game.length + 7)}.save`), []),
  };
}

// Lines and requests to other services, for orbs/outside. A line is a WebSocket, and what
// comes on it is kept until the program asks.
function orionOutside(speakers) {
  const lines = [], jobs = [], most = 4096;
  let film = null;
  // What the phone or the browser has for sharing, and where there is none the file is saved.
  // 1 is shared, 2 saved, 3 neither, and 0 not known yet.
  const share = async (file, words) => {
    if (navigator.canShare?.({ files: [file] })) {
      try { await navigator.share({ files: [file], text: words }); return 1; } catch (why) { if (why.name === 'AbortError') return 3; }
    }
    const link = document.createElement('a');
    link.href = URL.createObjectURL(file);
    link.download = file.name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 60000);
    return 2;
  };
  const shares = [], shareLater = (file, words) => {
    const id = shares.push(0) - 1;
    Promise.resolve(file).then((it) => share(it, words)).catch(() => 3).then((how) => { shares[id] = how; });
    return id;
  };
  const at = (all, it) => { const free = all.indexOf(null); if (free < 0) return all.push(it) - 1; all[free] = it; return free; };
  return {
    open: (address) => {
      let socket;
      try { socket = new WebSocket(address); } catch { return -1; }
      const line = { socket, came: [] };
      socket.binaryType = 'arraybuffer';
      socket.onmessage = ({ data }) => { if (line.came.length < most) line.came.push(typeof data === 'string' ? new TextEncoder().encode(data) : new Uint8Array(data)); };
      return at(lines, line);
    },
    // What had come before it closed is heard first.
    state: (i) => { const line = lines[i]; return !line ? 2 : line.came.length ? 1 : Math.min(line.socket.readyState, 2); },
    size: (i) => (lines[i]?.came.length ? lines[i].came[0].length : -1),
    take: (i) => lines[i].came.shift(),
    say: (i, bytes) => { const socket = lines[i]?.socket; if (socket?.readyState === 1) socket.send(new TextDecoder().decode(bytes)); },
    shut: (i) => { if (lines[i]) { lines[i].socket.onmessage = null; lines[i].socket.close(); lines[i] = null; } },
    // `keepalive` lets a small one arrive although the page is closed.
    post: (url, heads, body) => {
      const job = { status: -1, answer: new Uint8Array(0) };
      const headers = heads.split('\n').filter(Boolean).map((head) => [head.slice(0, head.indexOf(':')), head.slice(head.indexOf(':') + 1).trim()]);
      const done = (status, answer) => { job.status = status; job.answer = answer; };
      (async () => {
        const answer = await fetch(url, body.length ? { method: 'POST', headers, body, keepalive: body.length < 60000 } : { headers });
        done(answer.status, new Uint8Array(await answer.arrayBuffer()));
      })().catch((why) => done(0, new TextEncoder().encode(String(why.message || why))));
      return at(jobs, job);
    },
    share: (name, type, words, bytes) => shareLater(new File([bytes], name, { type }), words),
    shared: (i) => shares[i] ?? 3,
    clip: (seconds) => {
      const canvas = document.querySelector('canvas');
      if (film || !canvas?.captureStream || typeof MediaRecorder === 'undefined') return 0;
      const type = ['video/mp4;codecs=avc1.42E01E,mp4a.40.2', 'video/mp4', 'video/webm'].find((it) => MediaRecorder.isTypeSupported(it));
      const stream = canvas.captureStream(30), pieces = [];
      speakers.heard().forEach((track) => stream.addTrack(track));
      let recorder;
      try { recorder = new MediaRecorder(stream, { mimeType: type, videoBitsPerSecond: 8e6 }); recorder.start(1000); } catch { return 0; }
      recorder.ondataavailable = ({ data }) => pieces.push(data);
      const done = new Promise((then) => { recorder.onstop = then; });
      const stop = () => { if (recorder.state !== 'inactive') recorder.stop(); };
      film = { pieces, done, stop, type: type.split(';')[0], last: setTimeout(stop, seconds * 1000) };
      return 1;
    },
    clipEnd: (name, words) => {
      if (!film) return -1;
      const { pieces, done, stop, type, last } = film;
      film = null;
      clearTimeout(last);
      stop();
      return shareLater(done.then(() => new File(pieces, `${name}.${type.slice(6)}`, { type })), words);
    },
    status: (i) => (jobs[i] ? jobs[i].status : 0),
    answerSize: (i) => (jobs[i] ? jobs[i].answer.length : 0),
    answer: (i) => { const { answer } = jobs[i]; jobs[i] = null; return answer; },
  };
}

function orionHost(write, carrier, version = 0) {
  const host = { memory: null, version }, speakers = orionSpeakers(), outside = orionOutside(speakers), saves = orionSaves(), lines = [];
  let fetched = null, whyFault = '';
  // Bytes, not text: a character can be split between two writes.
  const decoders = [new TextDecoder(), new TextDecoder()];
  const bytes = (at, n) => new Uint8Array(host.memory.buffer, at, n);
  const word = (at, n) => new TextDecoder().decode(bytes(at, n));
  host.env = {
    host_write: (isError, at, n) => write(decoders[isError].decode(bytes(at, n), { stream: true }), !!isError),
    host_exit: (code) => { throw new OrionExit(code); },
    host_now_ms: () => Date.now(),
    host_monotonic_ms: () => performance.now(),
    host_exact_ms: () => performance.now(),   // for runtime/times.c; speed.js has another clock for it
    // A file for orbs/assets; it is there on a later frame, or never.
    host_fetch: (slot, at, n, room) => {
      const path = new TextDecoder().decode(bytes(at, n));
      fetch(path).then((answer) => (answer.ok ? answer.arrayBuffer() : null)).catch(() => null).then((file) => {
        const place = host.functions.get(room)(slot, file ? file.byteLength : -1);
        if (file && place) bytes(place, file.byteLength).set(new Uint8Array(file));
      });
    },
    // Letters for orbs/wire: over a WebSocket, to where the page came from if there is no
    // address, or by `carrier` if the address is `page:`.
    host_wire_open: (at, n) => {
      const address = new TextDecoder().decode(bytes(at, n)), safe = globalThis.location?.protocol === 'https:';
      let line = carrier && { came: carrier.came, state: () => 1, send: (place, letter) => carrier.send(place, letter) };
      if (address !== 'page:') {
        let socket;
        try {
          socket = new WebSocket(address.includes('://') ? address : `${safe ? 'wss' : 'ws'}://${address || location.host}`);
        } catch { return -1; }
        const came = [];
        socket.binaryType = 'arraybuffer';
        socket.onmessage = (e) => { if (typeof e.data !== 'string' && came.length < 4096) came.push({ place: 0, letter: new Uint8Array(e.data) }); };
        // What would only wait behind the rest is dropped: a newer one is soon on its way.
        line = { came, state: () => Math.min(socket.readyState, 2), send: (_, letter) => { if (socket.readyState === 1 && socket.bufferedAmount < 65536) socket.send(letter); } };
      }
      return line ? lines.push(line) - 1 : -1;
    },
    // 0 is on its way, 1 is open, 2 is closed.
    host_wire_state: (i) => lines[i].state(),
    host_wire_send: (i, place, at, n) => lines[i].send(place, bytes(at, n).slice()),
    host_wire_from: (i) => lines[i].came[0]?.place || 0,
    host_wire_size: (i) => lines[i].came[0]?.letter.length || 0,
    host_wire_take: (i, at) => { const { letter } = lines[i].came.shift(); bytes(at, letter.length).set(letter); },
    host_fault_why: (at, room) => { const why = new TextEncoder().encode(whyFault).subarray(0, room); bytes(at, why.length).set(why); return why.length; },
    host_out_open: (at, n) => outside.open(word(at, n)),
    host_out_state: outside.state,
    host_out_size: outside.size,
    host_out_take: (i, to) => { const came = outside.take(i); bytes(to, came.length).set(came); },
    host_out_say: (i, at, n) => outside.say(i, bytes(at, n)),
    host_out_shut: outside.shut,
    host_out_post: (url, un, heads, hn, body, bn) => outside.post(word(url, un), word(heads, hn), bytes(body, bn).slice()),
    host_out_share: (name, nn, kind, kn, words, wn, at, n) => outside.share(word(name, nn), word(kind, kn), word(words, wn), bytes(at, n).slice()),
    host_out_shared: outside.shared,
    host_out_clip: outside.clip,
    host_out_clip_end: (name, nn, words, wn) => outside.clipEnd(word(name, nn), word(words, wn)),
    host_out_status: outside.status,
    host_out_answer_size: outside.answerSize,
    host_out_answer: (i, to) => { const answer = outside.answer(i); if (answer) bytes(to, answer.length).set(answer); },
    host_entropy: (at, n) => { crypto.getRandomValues(bytes(at, n)); },
    host_save_put: (at, n, from, size) => saves.put(word(at, n), bytes(from, size)),
    host_save_size: (at, n) => { fetched = saves.get(word(at, n)); return fetched ? fetched.length : -1; },
    host_save_names: (at, n) => { fetched = new TextEncoder().encode(saves.names(word(at, n)).join('\n')); return fetched.length; },
    host_save_get: (to) => { bytes(to, fetched.length).set(fetched); fetched = null; },
    host_save_drop: (at, n) => saves.drop(word(at, n)),
    host_speakers_want: () => speakers.want(),
    host_speakers_play: (at, frames) => speakers.play(new Float32Array(host.memory.buffer, at, frames * 2)),
    host_real_text: (at, precision, v) => {
      const text = realText(v, precision);
      for (let i = 0; i < text.length; i++) bytes(at, text.length)[i] = text.charCodeAt(i);
      return text.length;
    },
    host_text_real: (at, n) => textReal(new TextDecoder().decode(bytes(at, n))),
    sin: Math.sin, cos: Math.cos, tan: Math.tan, asin: Math.asin, acos: Math.acos, atan: Math.atan,
    atan2: Math.atan2, exp: Math.exp, log: Math.log, log2: Math.log2, log10: Math.log10, pow: Math.pow,
    fmod: (a, b) => a % b, exp2: (x) => 2 ** x, exp10: (x) => 10 ** x,
    // For a page that is worked on: orion_live.js has them, and without it nobody asks.
    host_live_version: () => 0, host_live_stamp: () => -1, host_live_read: () => {}, host_live_wrote: () => {},
    host_live_open: () => -1, host_live_next: () => -1, host_live_question: () => {}, host_live_answer: () => {},
  };
  if (typeof orionLive !== 'undefined') {
    Object.assign(host.env, orionLive.env(host));
    const here = write;
    write = (text, isError) => { here(text, isError); orionLive.said(text); };
  }
  host.close = () => speakers.close();
  // For orbs/fault, when it is the browser or the graphics card that stops the program.
  host.fault = (why) => { whyFault = why; try { host.exports?.flt_page_fault?.(); } catch { /* it is past telling */ } };
  // Too deep recursion ends a page's program as it ends a native one. The
  // browser's stack runs out, or the one in memory, which then lies below 0.
  // Answers what to throw.
  host.ended = (e, exports, before) => {
    const place = exports.__stack_pointer || { value: 0 };
    const ranOut = e instanceof RangeError || e.name === 'InternalError' || (e instanceof WebAssembly.RuntimeError && place.value < 0);
    place.value = before;
    if (!ranOut) {
      if (e instanceof WebAssembly.RuntimeError) host.fault(e.message);
      return e;
    }
    const why = `orion: too deep recursion${deepest(e.stack, exports)} - it never ends, or needs a loop instead`;
    write(`${why}\n`, false);
    host.fault(why);
    return new OrionExit(70);
  };
  host.start = ({ exports }) => {
    host.exports = exports;
    host.memory = exports.memory;
    host.functions = exports.__indirect_function_table;
    const place = exports.__stack_pointer || { value: 0 }, guarded = {};
    for (const [name, it] of Object.entries(exports)) {
      guarded[name] = typeof it !== 'function' ? it : (...args) => {
        const before = place.value;
        try {
          return it(...args);
        } catch (e) {
          throw host.ended(e, exports, before);
        }
      };
    }
    return guarded;
  };
  return host;
}

if (typeof module !== 'undefined') module.exports = { orionHost, OrionExit, realText };
