// What `orbit run --page` puts in a page while it is worked on, and in no page that is
// handed over. The page's program gets the files of the computer, new versions of its own
// code, and the questions of `orbit ask`; what it writes and answers goes back.
// `orion_host.js` and `orion_screen.js` ask `orionLive` when it is there.
const orionLive = (() => {
  const page = Math.random().toString(36).slice(2), files = new Map(), questions = [], decoder = new TextDecoder();
  const url = (what, words = {}) => `/orion/${what}?${new URLSearchParams({ page, ...words })}`;
  const send = (what, words, body) => fetch(url(what, words), { method: 'POST', headers: { 'X-Orion': '1' }, body }).catch(() => null);
  let stamps = 0, version = 1, running = null, said = null, printed = '';

  // The program cannot wait, so what it has not seen before is fetched while it stands still.
  // It is only from this computer, and only the first time.
  const now = (what, words) => {
    const ask = new XMLHttpRequest();
    ask.open('GET', url(what, words), false);
    ask.overrideMimeType('text/plain; charset=x-user-defined');
    ask.setRequestHeader('X-Orion', '1');
    try { ask.send(); } catch { return null; }
    return ask.status === 200 ? Uint8Array.from(ask.responseText, (c) => c.charCodeAt(0)) : null;
  };
  // What lies in `live/` is between two versions of the program, and stays in the page.
  const isOwn = (name) => name.startsWith('live/');
  const put = (name, bytes) => files.set(name, { stamp: ++stamps, bytes });
  const fileOf = (name) => {
    if (!files.has(name) && !isOwn(name)) files.set(name, { stamp: now('there', { path: name }) ? ++stamps : 0, bytes: null });
    return files.get(name) || { stamp: 0 };
  };

  // A line over the page for what is wrong with the code, as the editor's own panels look. The game goes on under it.
  const tell = (text) => {
    if (!said) {
      said = document.createElement('pre');
      said.style.cssText = 'position:fixed;left:0;right:0;top:0;box-sizing:border-box;margin:0;padding:10px 16px;max-height:40vh;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;font:12px/1.6 "JetBrains Mono",ui-monospace,Consolas,monospace;color:#d2d2d2;background:#191919;border:0;border-bottom:1px solid #303030;box-shadow:inset 2px 0 #ff7a70;z-index:2147483647';
    }
    said.textContent = text;
    if (text) document.body.append(said); else said.remove();
  };

  const want = (number) => put('live/want', new TextEncoder().encode(String(number)));
  const tidy = () => { for (const name of [...files.keys()]) if (isOwn(name) && name !== 'live/wrong') files.delete(name); };
  // The last picture, over the canvas until the new version has its first.
  const coverOf = (canvas) => {
    const cover = document.createElement('canvas');
    cover.width = canvas.width;
    cover.height = canvas.height;
    cover.style.cssText = `position:absolute;pointer-events:none;left:${canvas.offsetLeft}px;top:${canvas.offsetTop}px;width:${canvas.offsetWidth}px;height:${canvas.offsetHeight}px`;
    cover.getContext('2d').drawImage(canvas, 0, 0);
    canvas.after(cover);
    return cover;
  };

  // `old` leaves its state in `live/`, and `made` finds it there. If the new version stops
  // before it has drawn a few pictures, the old one goes on.
  const over = (old, made, number) => new Promise((done) => {
    const was_going = old.is_going();
    let cover = null, turns = 0;
    const back = (why) => {
      made.drop();
      tidy();
      if (cover) cover.remove();
      running = old;
      old.turned = old.ended = null;
      if (was_going) old.go_on();
      tell(`The new version stopped before it had begun, so the one before it goes on: ${why}`);
      done();
    };
    const begin = () => {
      old.turned = old.ended = null;
      made.held = old.keys();
      old.stop();
      turns = 0;
      made.ended = (e) => back(e.message);
      made.turned = () => {
        if (++turns === 1 && cover) cover.remove();
        if (turns < 5 || (made.host.has_bridge && !files.has(`live/took.${number}`))) return;
        made.turned = made.ended = null;
        version = number;
        old.drop();
        tidy();
        done();
      };
      made.start().catch((e) => back(e.message));
    };
    // One that has stopped at a fault has nothing whole to leave, so the new one begins anew.
    if (!was_going) return begin();
    old.ended = begin;
    old.turned = () => {
      if (++turns === 1) { cover = coverOf(old.canvas); want(number); }
      // One that has no bridge does not know that it is to leave, and one that has may be
      // between two steps.
      else if (files.has(`live/state.${number}`) || turns >= (old.host.has_bridge ? 300 : 3)) begin();
    };
  });

  let work = Promise.resolve(), newest = 1;
  const take = (number) => {
    newest = number;
    work = work.then(async () => {
      if (number !== newest) return;
      const wasm = await (await fetch(url('code', { version: number }), { headers: { 'X-Orion': '1' } })).arrayBuffer();
      if (!running) return location.reload();   // a page with a script of its own
      await over(running, await running.again(wasm, number), number);
    });
    return work = work.catch((e) => { send('said', {}, `the new version did not start: ${e.message}\n`); });
  };

  const news = {
    code: (number) => { tell(''); take(Number(number)); },
    wrong: (_, body) => {
      if (body) put('live/wrong', new TextEncoder().encode(body)); else files.delete('live/wrong');
      tell(body);
    },
    file: (_, name) => { if (files.has(name)) files.set(name, { stamp: ++stamps, bytes: null }); },
    gone: (_, name) => { files.set(name, { stamp: 0, bytes: null }); },
    ask: (who, text) => { questions.push({ who: Number(who), text }); },
    again: () => location.reload(),
  };
  // Each piece of news is `word number bytes\n` and that many bytes, after a line that says
  // how much has been told.
  const listen = async () => {
    let seen = START, is_first = 1;
    for (;;) {
      try {
        const answer = await fetch(url('news', { seen, is_first }), { headers: { 'X-Orion': '1' } });
        if (answer.status === 410) return tell('This page is open in another tab, and that one is followed. Load this one again to go on here.');
        if (answer.status !== 200) throw new Error();
        is_first = 0;
        const bytes = new Uint8Array(await answer.arrayBuffer());
        let at = 0;
        const line = () => { const end = bytes.indexOf(10, at), text = decoder.decode(bytes.subarray(at, end)); at = end + 1; return text; };
        seen = line();
        while (at < bytes.length) {
          const [word, arg, size] = line().split(' ');
          const body = decoder.decode(bytes.subarray(at, at += Number(size)));
          news[word](arg, body);
        }
      } catch {
        await new Promise((then) => setTimeout(then, 1000));   // orbit has ended, or is starting again
      }
    }
  };
  addEventListener('load', listen);
  addEventListener('error', (e) => send('said', {}, `${e.message}\n`));

  return {
    // The functions of runtime/live.c.
    env: (host) => {
      const bytes = (at, n) => new Uint8Array(host.memory.buffer, at >>> 0, n);
      const text = (at, n) => decoder.decode(bytes(at, n));
      const hand = (room, from) => {
        const at = host.functions.get(room)(from.length);
        bytes(at, from.length).set(from);
      };
      return {
        host_live_version: () => { host.has_bridge = true; return host.version || version; },
        host_live_stamp: (at, n) => fileOf(text(at, n)).stamp,
        host_live_read: (at, n, room) => {
          const name = text(at, n), file = fileOf(name);
          if (!file.stamp) return;
          file.bytes ||= now('file', { path: name });
          if (file.bytes) hand(room, file.bytes);
        },
        host_live_wrote: (at, n, from, size) => {
          const name = text(at, n), whole = bytes(from, size).slice();
          put(name, whole);
          if (!isOwn(name)) send('wrote', { path: name }, whole);
        },
        host_live_open: (port) => { send('door', { port }); return 0; },
        host_live_next: () => (questions.length ? questions[0].who : -1),
        host_live_question: (who, room) => {
          const at = questions.findIndex((q) => q.who === who);
          hand(room, new TextEncoder().encode(at < 0 ? '' : questions.splice(at, 1)[0].text));
        },
        host_live_answer: (who, at, n) => { send('answer', { who }, bytes(at, n).slice()); },
      };
    },
    // To the terminal too, in the order it was printed and not a line at a time.
    said: (text) => {
      if (!printed) setTimeout(() => { send('said', {}, printed); printed = ''; }, 50);
      printed += text;
    },
    begun: (program) => { running = program; },
    // A page in a tab behind others gets no pictures to draw, and is to answer all the same.
    soon: (then) => {
      let is_done = false;
      const once = () => { if (!is_done) { is_done = true; then(); } };
      requestAnimationFrame(once);
      setTimeout(once, 200);
    },
  };
})();
