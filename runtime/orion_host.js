// The page's side of runtime/orion_wasm.c. `orionHost(write)` gives the
// imports a compiled program needs; `write(text, isError)` gets what it
// prints. `host.start(instance)` answers what the program exports; call it
// through that. A program that ends itself throws an OrionExit with its code.
// `carrier` is for a page that carries letters for orbs/net itself: `send(place, letter)`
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
  let audio = null, also = null, end = 0, lead = 0.05, least = 1, since = 0, last = performance.now(), begun = false;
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
      const now = audio.currentTime;
      if (end && end < now) lead = Math.min(lead + 0.01, 0.2);
      // And nearer again when ten seconds have shown that it was more than was needed.
      if (end) least = Math.min(least, Math.max(end - now, 0));
      if (now - since > 10) {
        if (least < 1 && least > 0.021) lead = Math.max(0.05, lead - (least - 0.021) / 2);
        since = now;
        least = 1;
      }
      return Math.round((audio.currentTime + lead - Math.max(end, audio.currentTime)) * RATE);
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
  let base = null, is_read = null;
  const ready = new Promise((done) => { is_read = done; setTimeout(done, 1000); });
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
        if (!target.result) return is_read();
        if (!shelf.has(target.result.key)) shelf.set(target.result.key, target.result.value);
        target.result.continue();
      };
    };
    asked.onerror = is_read;
  } catch { is_read(); /* A page without one keeps what there is room for. */ }
  const forget = (name) => { if (shelf.delete(name)) later((saves) => saves.delete(name)); };
  const guarded = (what, other) => (...given) => { try { return what(kept(), ...given); } catch { return other; } };
  return {
    ready,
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

// The lines of orbs/multiplayer, straight from page to page, with nobody between them. The program
// says at place -1 what is to be done and is told there what came of it: `invite 3 <finders>`
// and `join 3 <finders> <their ways>` are answered with `ways 3 <ours>`, `take 3 <their ways>`
// opens the line that was invited to, and then comes `open 3`. At its end comes `gone 3`.
function orionMeeting() {
  const came = [], peers = new Map(), told = (text) => came.push({ place: -1, letter: new TextEncoder().encode(text) });
  // Of all that a browser says of itself only this is needed, and it can be sent by hand:
  // a name, a password, the hash of its key, and where it may be reached.
  const waysOf = (sdp) => {
    const one = (name) => new RegExp(`^a=${name}:(.*)$`, 'm').exec(sdp)[1].trim();
    const hash = one('fingerprint').split(' ')[1].split(':').map((hex) => String.fromCharCode(parseInt(hex, 16))).join('');
    const at = [...sdp.matchAll(/^a=candidate:\S+ 1 udp \d+ (\S+) (\d+) typ (\w+)/gim)].map(([, ip, port, how]) => `${how},${ip},${port}`);
    return [one('ice-ufrag'), one('ice-pwd'), btoa(hash), ...new Set(at)].slice(0, 12).join(' ');
  };
  const sdpOf = (ways, answers) => {
    const [name, password, hash, ...at] = ways;
    if (!/^[\w+/=-]{4,}$/.test(name) || !/^[\w+/=-]{22,}$/.test(password)) throw new Error('no way');
    const lines = ['v=0', 'o=- 1 1 IN IP4 127.0.0.1', 's=-', 't=0 0', 'a=group:BUNDLE 0', 'm=application 9 UDP/DTLS/SCTP webrtc-datachannel', 'c=IN IP4 0.0.0.0',
      `a=ice-ufrag:${name}`, `a=ice-pwd:${password}`, `a=fingerprint:sha-256 ${[...atob(hash)].map((c) => c.charCodeAt(0).toString(16).padStart(2, '0')).join(':').toUpperCase()}`,
      `a=setup:${answers ? 'active' : 'actpass'}`, 'a=mid:0', 'a=sctp-port:5000', 'a=max-message-size:262144'];
    at.slice(0, 9).forEach((one, i) => {
      const [, how, ip, port] = /^(host|srflx|prflx),([\w.:-]+),(\d+)$/.exec(one) || [];
      if (how) lines.push(`a=candidate:${i + 1} 1 udp ${(how === 'host' ? 2113937151 : 1677729535) - i * 256} ${ip} ${port} typ ${how}${how === 'host' ? '' : ' raddr 0.0.0.0 rport 0'}`);
    });
    return { type: answers ? 'answer' : 'offer', sdp: lines.map((line) => `${line}\r\n`).join('') };
  };
  const drop = (id, tells) => {
    const it = peers.get(id);
    if (!it) return;
    peers.delete(id);
    it.pc.close();
    if (tells) told(`gone ${id}`);
  };
  const begin = async (id, finders, ways) => {
    drop(id);
    const pc = new RTCPeerConnection({ iceServers: finders === '-' ? [] : finders.split(',').map((at) => ({ urls: `stun:${at}` })) });
    // As over UDP: a letter that was lost is not sent again, and holds nobody up.
    const line = pc.createDataChannel('orion', { negotiated: true, id: 0, ordered: false, maxRetransmits: 0 }), it = { pc, line };
    peers.set(id, it);
    const ends = () => { if (peers.get(id) === it) drop(id, true); };
    line.binaryType = 'arraybuffer';
    line.onopen = () => { if (peers.get(id) === it) told(`open ${id}`); };
    line.onclose = ends;
    line.onmessage = ({ data }) => { if (typeof data !== 'string' && came.length < 4096) came.push({ place: Number(id), letter: new Uint8Array(data) }); };
    pc.onconnectionstatechange = () => { if (pc.connectionState === 'failed') ends(); };
    try {
      // Who says nowhere that it can be reached is never given up by the browser, and would keep a place.
      if (ways) setTimeout(() => { if (line.readyState !== 'open') ends(); }, 30000);
      if (ways) await pc.setRemoteDescription(sdpOf(ways, false));
      await pc.setLocalDescription();
      // A finder that does not answer is not waited for long.
      if (pc.iceGatheringState !== 'complete') await new Promise((done) => { pc.addEventListener('icegatheringstatechange', () => { if (pc.iceGatheringState === 'complete') done(); }); setTimeout(done, 2500); });
      if (peers.get(id) === it) told(`ways ${id} ${waysOf(pc.localDescription.sdp)}`);
    } catch { ends(); }
  };
  const asked = (text) => {
    const [what, id, ...rest] = text.split(' ');
    if (what === 'invite') begin(id, rest[0]);
    if (what === 'join') begin(id, rest[0], rest.slice(1));
    if (what === 'take') { try { peers.get(id)?.pc.setRemoteDescription(sdpOf(rest, true)).catch(() => drop(id, true)); } catch { drop(id, true); } }
    if (what === 'drop') drop(id);
    if (what === 'close') for (const one of [...peers.keys()]) drop(one);
  };
  return {
    came, state: () => 1,
    send: (place, letter) => {
      if (place < 0) return asked(new TextDecoder().decode(letter));
      const line = peers.get(String(place))?.line;
      if (line?.readyState === 'open' && line.bufferedAmount < 65536) line.send(letter);
    },
  };
}

// What the reader of the page drops on it or chooses there, for `given_files` in orbs/assets.
// `give` takes files and folders from a drop, or a list of files, and puts them in when all are read.
function orionGiven() {
  const came = [], large = 256 << 20;
  const read = async (path, file) => {
    if (file.size > large) return null;
    const name = new TextEncoder().encode(`${path.replaceAll('\n', ' ')}\n`), out = new Uint8Array(name.length + file.size);
    out.set(name);
    out.set(new Uint8Array(await file.arrayBuffer()), name.length);
    return out;
  };
  const inside = async (entry, at) => {
    if (entry.isFile) return [await read(at + entry.name, await new Promise((done, no) => entry.file(done, no)))];
    const reader = entry.createReader(), all = [];
    for (;;) {
      const some = await new Promise((done, no) => reader.readEntries(done, no));
      if (!some.length) break;
      for (const one of some) if (!one.name.startsWith('.')) all.push(...await inside(one, `${at}${entry.name}/`));
      if (all.length > 4096) break;
    }
    return all;
  };
  return {
    next: () => came.shift() || null,
    give: async (dropped) => {
      // The entries are only there until the first wait.
      const entries = [...dropped.items || []].map((one) => one.webkitGetAsEntry && one.webkitGetAsEntry()).filter(Boolean);
      const files = [...dropped.files || dropped];
      const all = entries.length
        ? await Promise.all(entries.map((entry) => inside(entry, '')))
        : await Promise.all(files.map(async (file) => [await read(file.webkitRelativePath || file.name, file)]));
      came.push(...all.flat().filter(Boolean));
    },
  };
}

// Work aside (orbs/tasks): a worker runs the same program with a memory of its own, and what
// it is asked and answers are letters (runtime/orion_aside.c). `host.module` is the program,
// compiled; without it, or where there are no workers, the program does the work itself.
function orionAside(host) {
  const helpers = [];
  // Those that remember, by their number: 1 is for `aside_in_order` and the others are workers. Each does all that is asked of it, and
  // is only sent away when the program lets go of it.
  const owns = new Map();
  let source = null, most = Math.min(Math.max((globalThis.navigator?.hardwareConcurrency || 2) - 1, 1), 3);
  // The program does what a helper did not manage, and says what is wrong if it is the work.
  const lose = (helper) => {
    most = 0;
    clearTimeout(helper.rests);
    helper.worker.terminate();
    for (const [at, turn] of helper.jobs.splice(0)) host.exports.aside_lost(at, turn);
  };
  const numbers = (at, n) => Array.from(new BigInt64Array(host.memory.buffer, at >>> 0, n), Number);
  // What a helper has been given before is not sent again, and what lies in a sheet goes first.
  const give = (helper, all) => {
    for (const number of all) {
      if (helper.sheets.has(number)) continue;
      helper.sheets.add(number);
      const [length, shape, long, place, count, kids] = numbers(host.exports.aside_sheet(number), 6);
      give(helper, numbers(kids, count));
      const words = host.memory.buffer.slice(place >>> 0, (place >>> 0) + long * 8);
      helper.worker.postMessage({ sheet: number, words, length, shape }, [words]);
    }
  };
  const open = (stays) => {
    source ??= URL.createObjectURL(new Blob([
      [OrionExit, realText, textReal, deepest, orionSpeakers, orionOutside, orionSaves, orionGiven, orionAside, orionBeside, orionHost, orionHelper].map(String).join('\n'), '\norionHelper();',
    ], { type: 'text/javascript' }));
    const helper = { worker: new Worker(source), jobs: [], sheets: new Set() };
    helper.worker.onerror = (e) => { e.preventDefault(); lose(helper); };
    helper.worker.onmessage = ({ data: { at, turn, words, said, crates, why } }) => {
      const mine = helper.jobs.findIndex((job) => job[0] === at && job[1] === turn);
      if (mine < 0) return;
      helper.jobs.splice(mine, 1);
      // The program does it then, and the picture stands still meanwhile: so it is not to pass unseen.
      if (!words) { console.warn(`orion: a worker gave up what it was to do aside: ${why}`); host.exports.aside_lost(at, turn); return; }
      for (const [text, isError] of said) host.write(text, isError);
      const place = host.exports.aside_room(words.byteLength / 8);
      new Uint8Array(host.memory.buffer, place >>> 0, words.byteLength).set(new Uint8Array(words));
      if (host.exports.aside_came(at, turn, place, words.byteLength / 8)) for (const [number, crate] of crates) host.crates.set(number, new Uint8Array(crate));
      // Its memory never becomes smaller, so one that has had nothing to do for a while makes room for another.
      if (stays) return;
      clearTimeout(helper.rests);
      helper.rests = setTimeout(() => {
        if (helper.jobs.length) return;
        helpers.splice(helpers.indexOf(helper), 1);
        helper.worker.terminate();
      }, 20000);
    };
    helper.worker.postMessage({ module: host.module, home: host.beside.home });
    if (!stays) helpers.push(helper);
    return helper;
  };
  return {
    begin: (at, turn, own, from, count, sheets, sheetCount) => {
      if (!host.module || typeof Worker === 'undefined') return 0;
      if (at < 0 || !most) return most;
      try {
        if (own && !owns.has(own)) owns.set(own, open(true));
        let helper = own ? owns.get(own) : helpers.reduce((least, one) => (least && least.jobs.length <= one.jobs.length ? least : one), null);
        if (!own && (!helper || (helper.jobs.length && helpers.length < most))) helper = open();
        give(helper, numbers(sheets, sheetCount));
        const words = host.memory.buffer.slice(from >>> 0, (from >>> 0) + count * 8);
        helper.worker.postMessage({ at, turn, words }, [words]);
        helper.jobs.push([at, turn]);
        return 1;
      } catch { most = 0; return 0; }
    },
    // A sheet that nobody uses, or below 0 a worker that is not wanted any more. That one lets go of all it has by ending, after what it is asked already.
    forget: (number) => {
      if (number < 0) {
        const gone = owns.get(-number);
        owns.delete(-number);
        gone?.worker.postMessage({ ends: true });
        return;
      }
      for (const helper of [...helpers, ...owns.values()]) if (helper.sheets.delete(number)) helper.worker.postMessage({ forget: number });
    },
    close: () => helpers.splice(0).concat(...owns.values()).forEach((helper) => { clearTimeout(helper.rests); helper.worker.terminate(); }),
  };
}

// What such a worker runs.
function orionHelper() {
  let said = [], ready = null, host = null;
  const laid = (words) => {
    const place = host.exports.aside_room(words.byteLength / 8);
    new Uint8Array(host.memory.buffer, place >>> 0, words.byteLength).set(new Uint8Array(words));
    return place;
  };
  const work = async ({ at, turn, words, sheet, length, shape, forget, ends }) => {
    const exports = await ready;
    if (ends) { close(); return; }
    if (forget) { exports.aside_forget(forget); return; }
    if (sheet) { exports.aside_sheet_came(sheet, laid(words), length, shape); return; }
    said = [];
    try {
      const place = laid(words);
      const answer = exports.aside_work(place) >>> 0, count = Number(new BigInt64Array(host.memory.buffer, answer, 1)[0]);
      const back = host.memory.buffer.slice(answer + 8, answer + 8 + count * 8);
      exports.aside_free(answer);
      // What is for the card goes beside the letter, and never through the program's memory.
      const crates = [];
      for (let next; (next = exports.aside_crate_next());) {
        const [number, n, from] = Array.from(new BigInt64Array(host.memory.buffer, next >>> 0, 3), Number);
        crates.push([number, host.memory.buffer.slice(from >>> 0, (from >>> 0) + n)]);
      }
      postMessage({ at, turn, words: back, said, crates }, [back, ...crates.map(([, crate]) => crate)]);
    } catch (e) {
      // Crates of what was never finished are not to go with the next answer.
      while (exports.aside_crate_next());
      postMessage({ at, turn, why: String(e?.message || e) });
    }
  };
  onmessage = ({ data }) => {
    if (!data.module) { work(data); return; }
    host = orionHost((text, isError) => said.push([text, isError]), undefined, 0, data.home);
    // The work has no screen to draw on, and says so by stopping.
    const imports = { env: host.env };
    for (const { module, name } of WebAssembly.Module.imports(data.module)) {
      imports[module] ??= {};
      imports[module][name] ??= () => { throw new Error(`${name} aside`); };
    }
    ready = WebAssembly.instantiate(data.module, imports).then((instance) => host.start(instance));
  };
}

// Lines and requests to other services, for orbs/net. A line is a WebSocket, and what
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
  // Claude, for a page that is shown inside it, as if it was a line. The program says `wish <all that Claude is to know>`, and hears
  // `run <n> <command>` for each thing Claude wants done, to be answered with `did <n> <words>`, then `said <all so far>` as it
  // answers, and at last `end <all>` or `wrong <why>`. `stop` breaks it off. What it costs is the viewer's, who is asked first.
  const claudeLine = () => {
    const line = { readyState: 0, onmessage: null }, waits = new Map();
    let sample = null, stop = null, count = 0;
    const tell = (words) => line.onmessage?.({ data: words });
    const wish = async (words) => {
      const mine = stop = new AbortController();
      const run = {
        name: 'run',
        description: 'Runs one command in the game and gives what it answers.',
        inputSchema: { type: 'object', properties: { command: { type: 'string' } }, required: ['command'] },
        execute: ({ command }) => new Promise((done) => { waits.set(String(count += 1), done); tell(`run ${count} ${command}`); }),
      };
      try {
        // Claude sees what the one who wishes sees, where the page may send pictures.
        const sees = await Promise.resolve(sample.limits?.()).then((it) => it?.images, () => false);
        const still = sees ? await globalThis.orionStill?.(960) : null;
        if (stop !== mine) return;
        const answer = await sample([{ role: 'user', content: still ? `${words}\n\nThe picture is what the game shows now.` : words }], { signal: mine.signal, tools: [run], ...(still && { images: [still] }), onText: ({ text }) => { if (stop === mine) tell(`said ${text}`); } });
        if (stop === mine) tell(`end ${answer.text}`);
      } catch (why) {
        if (stop === mine) tell(`wrong ${why?.code || why?.message || why}`);
      }
    };
    line.send = (words) => {
      const [, word, rest] = /^(\S+) ?([^]*)$/.exec(words) || [];
      if (word === 'wish') wish(rest);
      if (word === 'did') { const n = rest.split(' ', 1)[0]; waits.get(n)?.(rest.slice(n.length + 1)); waits.delete(n); }
      if (word === 'stop') { const was = stop; stop = null; was?.abort(); waits.forEach((done) => done('stopped')); waits.clear(); }
    };
    line.close = () => { line.send('stop'); line.readyState = 3; };
    const claude = globalThis.claude;
    Promise.resolve(claude?.use?.('sample')).catch(() => null).then((it) => { sample = it; if (line.readyState === 0) line.readyState = it ? 1 : 3; });
    return line;
  };
  const at = (all, it) => { const free = all.indexOf(null); if (free < 0) return all.push(it) - 1; all[free] = it; return free; };
  return {
    open: (address) => {
      let socket;
      try { socket = address === 'claude:' ? claudeLine() : new WebSocket(address); } catch { return -1; }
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
    ask: (method, url, heads, body, longest) => {
      const job = { status: -1, answer: new Uint8Array(0) };
      const headers = heads.split('\n').filter(Boolean).map((head) => [head.slice(0, head.indexOf(':')), head.slice(head.indexOf(':') + 1).trim()]);
      const done = (status, answer) => { job.status = status; job.answer = answer; };
      (async () => {
        const answer = await fetch(url, method === 'GET' ? { headers } : { method, headers, body, keepalive: body.length < 60000 });
        if (Number(answer.headers.get('content-length')) > longest) throw new Error('the answer is too large');
        const came = new Uint8Array(await answer.arrayBuffer());
        if (came.length > longest) throw new Error('the answer is too large');
        done(answer.status, came);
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

// The large texts of a program that lie in files beside the page (runtime/orion_beside.c).
function orionBeside(home, write) {
  const here = new Map(), coming = new Map();
  // Before what is in it each file has this (tools/orbit.or), so that nobody takes it for a picture.
  const BEGINS = 'orion beside\n'.length;
  const other = (path, is, was) => new Error(`${path} is another file than the page was built with: ${is - BEGINS} bytes, and it was ${was}`);
  const missing = (path) => {
    write(`orion: ${path} is not beside the page\n`, true);
    return new Error(`${path} is not beside the page`);
  };
  // A phone loses its line now and then, so it is asked for a few times more.
  const asked = async (path) => {
    for (const rest of [500, 2000, 5000, 0]) {
      const answer = await fetch(new URL(path, home)).catch(() => null);
      if (answer?.ok) {
        const file = await answer.arrayBuffer().catch(() => null);
        if (file) return new Uint8Array(file);
      }
      if (answer?.status === 404) break;
      if (rest) await new Promise((done) => { setTimeout(done, rest); });
    }
    throw missing(path);
  };
  const fetched = (path) => {
    if (!coming.has(path)) {
      coming.set(path, asked(path).then((file) => { here.set(path, file); }, (why) => { coming.delete(path); throw why; }));
    }
    return coming.get(path);
  };
  // Hands it over if it is here. The program has it from then on, so it is not kept.
  const now = (path, room) => {
    const file = here.get(path);
    if (!file) return 0;
    if (file.length !== room.length + BEGINS) throw other(path, file.length, room.length);
    room.set(file.subarray(BEGINS));
    here.delete(path);
    return 1;
  };
  return {
    home,
    fetched,
    now,
    // One at a time, so that they do not hold up what the program itself asks for.
    all: async (paths) => { for (const path of paths) if (!here.has(path)) await fetched(path).catch(() => {}); },
    // Where a program cannot be made to wait the whole page does.
    still: (path, room) => {
      const ask = new XMLHttpRequest();
      ask.open('GET', new URL(path, home), false);
      ask.overrideMimeType('text/plain; charset=x-user-defined');
      ask.send();
      const file = ask.responseText;
      if (ask.status !== 200) throw missing(path);
      if (file.length !== room.length + BEGINS) throw other(path, file.length, room.length);
      for (let i = 0; i < room.length; i++) room[i] = file.charCodeAt(i + BEGINS);
      coming.set(path, Promise.resolve());
    },
  };
}

function orionHost(write, carrier, version = 0, home = globalThis.document?.baseURI) {
  const host = { memory: null, module: null, crates: new Map(), version, write: (...said) => write(...said) };
  const speakers = orionSpeakers(), outside = orionOutside(speakers), saves = orionSaves(), aside = orionAside(host), given = orionGiven(), lines = [];
  let fetched = null, whyFault = '';
  // Bytes, not text: a character can be split between two writes.
  const decoders = [new TextDecoder(), new TextDecoder(), new TextDecoder()], beside = host.beside = orionBeside(home, write);
  // A place past 2 GB comes from the program as a number below 0.
  const bytes = (at, n) => new Uint8Array(host.memory.buffer, at >>> 0, n);
  const word = (at, n) => new TextDecoder().decode(bytes(at, n));
  host.env = {
    // 0 is what is printed, 1 what went wrong, 2 the log.
    host_write: (which, at, n) => write(decoders[which].decode(bytes(at, n), { stream: true }), which === 1, false, which === 2),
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
    host_beside_now: (at, n, to, size) => beside.now(word(at, n), bytes(to, size)),
    host_beside: (at, n, to, size) => beside.still(word(at, n), bytes(to, size)),
    // Letters for orbs/net: over a WebSocket, to where the page came from if there is no
    // address, or by `carrier` if the address is `page:`. What goes to place -1 is said to the
    // line itself. After a space comes the language it is to speak.
    host_wire_open: (at, n) => {
      const address = new TextDecoder().decode(bytes(at, n)), safe = globalThis.location?.protocol === 'https:';
      let line = carrier && { came: carrier.came, state: () => 1, send: (place, letter) => { if (place >= 0) carrier.send(place, letter); } };
      if (address === 'meet:') line = globalThis.RTCPeerConnection && orionMeeting();
      else if (address !== 'page:') {
        let socket;
        try {
          const [to, speaks] = address.split(' ');
          socket = new WebSocket(to.includes('://') ? to : `${safe ? 'wss' : 'ws'}://${to || location.host}`, speaks ? [speaks] : []);
        } catch { return -1; }
        const came = [];
        socket.binaryType = 'arraybuffer';
        socket.onmessage = (e) => { if (typeof e.data !== 'string' && came.length < 4096) came.push({ place: 0, letter: new Uint8Array(e.data) }); };
        // What would only wait behind the rest is dropped: a newer one is soon on its way.
        line = { came, state: () => Math.min(socket.readyState, 2), send: (place, letter) => { if (place < 0) socket.close(); else if (socket.readyState === 1 && socket.bufferedAmount < 65536) socket.send(letter); } };
      }
      return line ? lines.push(line) - 1 : -1;
    },
    // 0 is on its way, 1 is open, 2 is closed.
    host_wire_state: (i) => lines[i].state(),
    host_wire_send: (i, place, at, n) => lines[i].send(place, bytes(at, n).slice()),
    host_wire_from: (i) => lines[i].came[0]?.place || 0,
    host_wire_size: (i) => lines[i].came[0]?.letter.length || 0,
    host_wire_take: (i, at) => { const { letter } = lines[i].came.shift(); bytes(at, letter.length).set(letter); },
    host_aside_begin: aside.begin,
    host_aside_forget: aside.forget,
    host_crate_gone: (number) => { host.crates.delete(number); },
    host_fault_why: (at, room) => { const why = new TextEncoder().encode(whyFault).subarray(0, room); bytes(at, why.length).set(why); return why.length; },
    host_out_open: (at, n) => outside.open(word(at, n)),
    host_out_state: outside.state,
    host_out_size: outside.size,
    host_out_take: (i, to) => { const came = outside.take(i); bytes(to, came.length).set(came); },
    host_out_say: (i, at, n) => outside.say(i, bytes(at, n)),
    host_out_shut: outside.shut,
    host_out_ask: (way, wn, url, un, heads, hn, body, bn, most) => outside.ask(word(way, wn), word(url, un), word(heads, hn), bytes(body, bn).slice(), most),
    host_out_share: (name, nn, kind, kn, words, wn, at, n) => outside.share(word(name, nn), word(kind, kn), word(words, wn), bytes(at, n).slice()),
    host_out_shared: outside.shared,
    host_out_clip: outside.clip,
    host_out_clip_end: (name, nn, words, wn) => outside.clipEnd(word(name, nn), word(words, wn)),
    host_out_status: outside.status,
    host_out_answer_size: outside.answerSize,
    host_out_answer: (i, to) => { const answer = outside.answer(i); if (answer) bytes(to, answer.length).set(answer); },
    host_entropy: (at, n) => { crypto.getRandomValues(bytes(at, n)); },
    // What the reader has set the browser to, for orbs/language. Never more than fits.
    host_language: (at, room) => new TextEncoder().encodeInto(globalThis.navigator?.language || '', bytes(at, room)).written,
    host_save_put: (at, n, from, size) => saves.put(word(at, n), bytes(from, size)),
    host_save_size: (at, n) => { fetched = saves.get(word(at, n)); return fetched ? fetched.length : -1; },
    host_save_names: (at, n) => { fetched = new TextEncoder().encode(saves.names(word(at, n)).join('\n')); return fetched.length; },
    host_save_get: (to) => { bytes(to, fetched.length).set(fetched); fetched = null; },
    host_save_drop: (at, n) => saves.drop(word(at, n)),
    // Only a page that can wait has it: orion_screen.js.
    host_jpg: () => 0,
    host_given_size: () => { fetched = given.next(); return fetched ? fetched.length : -1; },
    host_speakers_want: () => speakers.want(),
    host_speakers_play: (at, frames) => speakers.play(new Float32Array(host.memory.buffer, at >>> 0, frames * 2)),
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
    host_live_open: () => 0, host_live_next: () => -1, host_live_question: () => {}, host_live_answer: () => {},
  };
  if (typeof orionLive !== 'undefined') {
    Object.assign(host.env, orionLive.env(host));
    const here = write;
    write = (text, isError) => { here(text, isError); orionLive.said(text); };
  }
  host.close = () => { speakers.close(); aside.close(); };
  host.give = given.give;
  host.ready = saves.ready;
  // For orbs/profiling, when it is the browser or the graphics card that stops the program.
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
    host.memory = exports.memory;
    host.exports = exports;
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

if (typeof module !== 'undefined') module.exports = { orionHost, orionOutside, OrionExit, realText };
