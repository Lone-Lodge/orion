// The page's side of runtime/screen_web.c: the window is a canvas and the graphics card
// is WebGPU. `orionScreen(canvas, wasm, write)` runs a compiled program in the canvas:
// `wasm` is its bytes, `write(text, isError, goesOn, isLog)` gets what it prints; `goesOn` is true for an
// error that the program goes on after. It needs orion_host.js, which says what `carrier` is, for
// one that needs it. The answer can be waited for: it is there when the program has ended `main`,
// or when one with a window has made its first picture and goes on. Only then may the page call
// into the program, but for what is to be so already in the first picture: `first(exports)` is
// called right before it. A browser may take the graphics card away, most often from a telephone
// that was put down. Then the program begins anew: `first` is called again, and the exports that
// the page has go to the new one.

// The numbers of runtime/screen.h.
const EVENT = { keyDown: 1, keyUp: 2, move: 3, down: 4, up: 5, wheel: 6, text: 7, resize: 8, focus: 10, blur: 11, command: 12, paste: 13, fingerDown: 14, fingerMove: 15, fingerUp: 16, stick: 17, look: 18, turn: 19 };
const COMMANDS = { a: 1, c: 2, x: 3 };
const KEYS = [null,
  ...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('').map((c) => `Key${c}`),
  ...'0123456789'.split('').map((c) => `Digit${c}`),
  ...Array.from({ length: 12 }, (_, i) => `F${i + 1}`),
  'Space', 'Enter', 'Escape', 'Tab', 'Backspace', 'Delete', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown',
  'ShiftLeft', 'ControlLeft', 'AltLeft', 'MetaLeft', 'Home', 'End', 'PageUp', 'PageDown', 'Insert', 'Minus', 'Equal',
  'BracketLeft', 'BracketRight', 'Backslash', 'Semicolon', 'Quote', 'Backquote', 'Comma', 'Period', 'Slash',
  'ShiftRight', 'ControlRight', 'AltRight', 'CapsLock',
  ...'0123456789'.split('').map((c) => `Numpad${c}`),
  'NumpadAdd', 'NumpadSubtract', 'NumpadMultiply', 'NumpadDivide', 'NumpadEnter', 'NumpadDecimal', 'IntlBackslash'];
// After the keys come the sixteen buttons of a pad, in the order the browser has them, the left
// stick up, down, left and right, and the touch pad of one that has it.
const PAD = KEYS.length;

// The canvas: how large it is, and what is done in it.
function screenWindow(canvas) {
  const events = [], held = new Set(), BY = { pad: 0, finger: 1, keys: 2 };   // as in runtime/screen_events.h
  let usedBy = BY.pad;
  let now = {}, stops = null;
  // No card has to have pictures that are larger than this.
  const scale = () => Math.min(devicePixelRatio || 1, 8192 / Math.max(canvas.clientWidth, canvas.clientHeight, 1));
  const add = (kind, key = 0, x = 0, y = 0, text = '') => {
    const last = events[events.length - 1];
    if (last && last.kind === kind && last.key === key) {
      // Many small moves are one move.
      if (kind === EVENT.move || kind === EVENT.fingerMove) events.pop();
      if (kind === EVENT.look || kind === EVENT.turn) { events.pop(); x += last.x; y += last.y; }
    }
    if (kind === EVENT.fingerDown) usedBy = BY.finger;
    if (kind === EVENT.keyDown) { held.add(key); usedBy = key < PAD ? BY.keys : BY.pad; }
    if (kind === EVENT.keyUp) held.delete(key);
    if (kind === EVENT.blur) held.clear();
    if (events.length >= 512) events.shift();
    events.push({ kind, key, x: Math.round(x), y: Math.round(y), text });
  };
  const on = (what, name, then) => what.addEventListener(name, then, { signal: stops.signal, passive: false });
  // The canvas has as many pixels as it covers of the screen.
  const fit = () => {
    const width = Math.max(1, Math.round(canvas.clientWidth * scale())), height = Math.max(1, Math.round(canvas.clientHeight * scale()));
    if (canvas.width === width && canvas.height === height) return;
    canvas.width = width;
    canvas.height = height;
    add(EVENT.resize, 0, width, height);
  };
  // A telephone only brings up its keyboard for a field of the page, and only while a finger
  // comes down. So there is one that is not seen, which takes what is written. It always
  // holds some spaces, for a keyboard says nothing when there is nothing to take away.
  const SPACES = ' '.repeat(16);
  let fields = [], shown = [], paper = null, written = SPACES, copied = null, asked = 0;
  const refill = () => { paper.value = written = SPACES; paper.setSelectionRange(SPACES.length, SPACES.length); };
  const tap = (key) => { add(EVENT.keyDown, KEYS.indexOf(key)); add(EVENT.keyUp, KEYS.indexOf(key)); };
  const paperOf = () => {
    if (paper) return paper;
    paper = document.createElement('input');
    Object.assign(paper, { type: 'text', autocomplete: 'off', autocapitalize: 'off', spellcheck: false, enterKeyHint: 'done' });
    paper.setAttribute('autocorrect', 'off');
    paper.setAttribute('aria-hidden', 'true');
    // Smaller letters than 16 make an iPhone zoom in.
    paper.style.cssText = 'position:fixed;opacity:0;border:0;padding:0;font-size:16px;pointer-events:none;caret-color:transparent';
    document.body.append(paper);
    // What the keyboard changed: a word can be put in place of what was written of it.
    on(paper, 'input', (e) => {
      const before = [...written], now = [...paper.value];
      let same = 0;
      while (same < before.length && before[same] === now[same]) same++;
      for (let i = same; i < before.length; i++) tap('Backspace');
      for (const c of now.slice(same)) add(EVENT.text, 0, 0, 0, c);
      written = paper.value;
      if (!e.isComposing && (now.length < 8 || now.length > 200)) refill();
    });
    on(paper, 'compositionend', () => { if ([...written].length < 8) refill(); });
    on(paper, 'keydown', (e) => {
      if (['Enter', 'Escape', 'Tab', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', 'End'].includes(e.code || e.key)) {
        tap(e.code || e.key);
        e.preventDefault();
      }
      command(e);
    });
    on(paper, 'blur', () => { if (document.activeElement !== canvas) add(EVENT.blur); });
    return paper;
  };
  const command = (e) => {
    if (!e.ctrlKey && !e.metaKey || e.altKey) return false;
    const what = COMMANDS[e.key.toLowerCase()];
    if (what) add(EVENT.command, what);
    if (what) e.preventDefault();
    return !!what;
  };
  const copy = (text) => {
    copied = null;
    const byHand = () => {
      const from = document.activeElement, sheet = document.createElement('textarea');
      sheet.value = text;
      sheet.style.cssText = 'position:fixed;opacity:0';
      document.body.append(sheet);
      sheet.select();
      // Where nothing is allowed it is still there for this program.
      if (!document.execCommand('copy')) copied = text;
      sheet.remove();
      from?.focus();
    };
    if (navigator.clipboard) navigator.clipboard.writeText(text).catch(byHand);
    else byHand();
  };
  // Keys that were pressed together with cmd and may never be said to be let go.
  const unsaid = new Set();
  let padsBefore = 0;
  const sticksBefore = [0, 0, 0, 0];
  const pads = () => {
    let down = 0;
    const sticks = [0, 0, 0, 0];
    const all = document.hasFocus() && navigator.getGamepads ? navigator.getGamepads() : [];
    for (const pad of all) {
      if (!pad || pad.mapping !== 'standard') continue;
      for (let i = 0; i < 16; i++) if (pad.buttons[i]?.pressed) down |= 1 << i;
      if (pad.buttons[17]?.pressed) down |= 1 << 20;
      const [x, y] = pad.axes;
      down |= (y < -0.5) << 16 | (y > 0.5) << 17 | (x < -0.5) << 18 | (x > 0.5) << 19;
      // Of several pads, the one that is pushed the most, and up is more.
      for (const i of [0, 2]) {
        const across = pad.axes[i] || 0, up = -pad.axes[i + 1] || 0;
        if (Math.hypot(across, up) > Math.hypot(sticks[i], sticks[i + 1])) [sticks[i], sticks[i + 1]] = [across, up];
      }
    }
    for (const i of [0, 2]) {
      // In the middle they are never quite still, so the first part of the way is nothing.
      const far = Math.hypot(sticks[i], sticks[i + 1]), by = far > 0.15 ? Math.min(1, (far - 0.15) / 0.85) / far * 1000 : 0;
      const x = Math.trunc(sticks[i] * by), y = Math.trunc(sticks[i + 1] * by);
      if (x !== sticksBefore[i] || y !== sticksBefore[i + 1]) add(EVENT.stick, 1 + i / 2, x, y);
      [sticksBefore[i], sticksBefore[i + 1]] = [x, y];
    }
    for (let i = 0; i < 21; i++) if ((down ^ padsBefore) >> i & 1) add(down >> i & 1 ? EVENT.keyDown : EVENT.keyUp, PAD + i);
    padsBefore = down;
    told.fresh = true;
  };

  // What one pad says and is to do, for runtime/pads.h. By itself a browser only lets a pad shake.
  // One from Sony that somebody has picked in the browser's own box (WebHID) also gives its touch
  // pad and how it is turned, and takes light and stiff triggers.
  const SONY = 0x054c, told = { fresh: false, raw: [], looked: false, turns: false };
  const kindOf = (id) => (/054c/i.test(id) ? (/0ce6|0df2/i.test(id) ? 2 : 3) : /057e/i.test(id) ? 4 : /045e|xbox|xinput/i.test(id) ? 1 : 5);
  const here = () => [...navigator.getGamepads?.() ?? []].filter((pad) => pad && pad.mapping === 'standard' && pad.index < 8);
  const rawOf = (pad) => (/054c/i.test(pad.id) ? told.raw[here().filter((other) => /054c/i.test(other.id)).indexOf(pad)] : undefined);
  const turned = (yaw, pitch, ms) => {
    if (told.turns && document.hasFocus() && Math.hypot(yaw, pitch) > 0.01) add(EVENT.turn, 0, -yaw * ms * 10, pitch * ms * 10);
  };
  const listen = async (device) => {
    if (told.raw.some((r) => r.device === device)) return;
    if (!device.opened) await device.open();
    const raw = { device, report: null, last: null, loose: null, at: 0 };
    told.raw.push(raw);
    device.addEventListener('inputreport', ({ reportId, data }) => {
      const now = performance.now(), far = { 0x31: 1, 0x11: 2 }[reportId], sense = [0x0ce6, 0x0df2].includes(device.productId);
      raw.far = far !== undefined || data.byteLength < 48;
      raw.report = new Uint8Array(data.byteLength + 1);
      raw.report[0] = reportId;
      raw.report.set(new Uint8Array(data.buffer, data.byteOffset, data.byteLength), 1);
      const at = (far || 0) + (sense ? 15 : 12), radians = 2000 / 32768 * Math.PI / 180;
      if (data.byteLength >= 48 && now - raw.at < 100) turned(data.getInt16(at + 2, true) * radians, data.getInt16(at, true) * radians, now - raw.at);
      raw.at = now;
    });
  };
  const send = (raw, report) => { if (raw.device.opened) raw.device.sendReport(report[0], report.subarray(1)).catch(() => {}); };
  const look = () => {
    if (told.looked || !navigator.hid) return;
    told.looked = true;
    navigator.hid.getDevices().then((all) => all.filter((d) => d.vendorId === SONY).forEach((d) => listen(d).catch(() => {}))).catch(() => {});
    navigator.hid.addEventListener('disconnect', ({ device }) => { told.raw = told.raw.filter((r) => r.device !== device); });
  };
  // Nothing shakes or pushes back behind another window.
  const rest = () => {
    for (const pad of here()) pad.vibrationActuator?.reset?.()?.catch?.(() => {});
    for (const raw of told.raw) if (raw.loose) send(raw, raw.loose);
    try { navigator.vibrate?.(0); } catch { /* not allowed here */ }
  };
  const padTalk = {
    // Ten numbers for each: place, kind, what shakes, buttons, sticks, triggers.
    read: (into) => {
      look();
      told.fresh = false;
      const all = here(), front = document.hasFocus();
      all.forEach((pad, n) => {
        let down = 0;
        for (let i = 0; i < 16; i++) if (pad.buttons[i]?.pressed) down |= 1 << i;
        if (pad.buttons[17]?.pressed) down |= 1 << 20;
        const motors = pad.vibrationActuator, shakes = !motors ? 0 : motors.effects?.includes('trigger-rumble') ? 3 : 1;
        const says = [down, pad.axes[0], -pad.axes[1], pad.axes[2], -pad.axes[3], pad.buttons[6]?.value ?? 0, pad.buttons[7]?.value ?? 0];
        into.set([pad.index, kindOf(pad.id), shakes, ...says.map((v) => (front ? v : 0))], n * 10);
      });
      return all.length;
    },
    fresh: () => told.fresh,
    by: () => usedBy,
    report: (index) => { const pad = here().find((p) => p.index === index), raw = pad && rawOf(pad); return raw?.report ? raw : null; },
    write: (index, report, loose) => { const raw = padTalk.report(index); if (raw) { raw.last = report; raw.loose = loose; if (document.hasFocus()) send(raw, report); } },
    shake: (index, deep, fine, left, right) => {
      const motors = here().find((p) => p.index === index)?.vibrationActuator;
      if (!motors?.playEffect || !document.hasFocus()) return;
      const how = { duration: 5000, strongMagnitude: deep, weakMagnitude: fine, leftTrigger: left, rightTrigger: right };
      const done = deep || fine || left || right ? motors.playEffect(motors.effects?.includes('trigger-rumble') ? 'trigger-rumble' : 'dual-rumble', how) : motors.reset();
      done?.catch?.(() => {});
    },
    // A telephone's shaker is on or off, so a weak shake is many short ones.
    phone: (strength, ms) => {
      const on = Math.max(6, Math.round(24 * strength)), short = [];
      for (let t = 0; t < ms && short.length < 200; t += 24) short.push(Math.min(on, ms - t), 24 - on);
      try { navigator.vibrate?.(strength > 0.7 || ms < 24 ? ms : short); } catch { /* not allowed here */ }
    },
    // The browser's box comes only when somebody has just pressed something.
    ask: () => {
      const may = navigator.hid && (document.permissionsPolicy ?? document.featurePolicy)?.allowsFeature('hid') !== false;
      if (!may || !navigator.userActivation?.isActive) return may ? 1 : 0;
      navigator.hid.requestDevice({ filters: [{ vendorId: SONY }] }).then((all) => Promise.all(all.map(listen))).catch(() => {});
      return 1;
    },
    turns: (on) => {
      told.turns = on;
      look();
      if (!on || told.moves) return;
      told.moves = (e) => {
        const r = e.rotationRate, a = (screen.orientation?.angle ?? 0) * Math.PI / 180;
        if (r?.beta == null) return;
        const x = r.beta * Math.PI / 180, y = r.gamma * Math.PI / 180;
        turned(Math.sin(a) * x + Math.cos(a) * y, Math.cos(a) * x - Math.sin(a) * y, e.interval || 16);
      };
      addEventListener('devicemotion', told.moves);
    },
  };
  const at = (e) => [e.offsetX * scale(), e.offsetY * scale()];
  const button = (e) => [1, 3, 2, 4, 5][e.button] || 1;
  // The first finger is the mouse too, and every finger has a number from 1 while it is down.
  const fingers = [], first = (e) => e.pointerType !== 'touch' || e.isPrimary;
  const finger = (e) => {
    if (!fingers.includes(e.pointerId)) fingers[fingers.includes(null) ? fingers.indexOf(null) : fingers.length] = e.pointerId;
    return fingers.indexOf(e.pointerId) + 1;
  };
  // `ours` is whether the mouse was let go by the program: then the browser gives it back without a press.
  let keeps = false, ours = false, byMouse = false, lastAt = [0, 0], escaped = 0;
  const locked = () => document.pointerLockElement === canvas;
  // A browser gives the mouse away only when somebody presses, and may say no. Asked for as its own counts, before
  // the system makes them quicker or slower, which not all of them have.
  const lock = () => {
    const ask = async (how) => canvas.requestPointerLock?.(how);
    ask({ unadjustedMovement: true }).catch((e) => (e?.name === 'NotSupportedError' ? ask() : null)).catch(() => {});
  };
  const keep = (on) => {
    if (on === keeps) return;
    keeps = on;
    if (!on && locked()) {
      ours = true;
      document.exitPointerLock();
    } else if (on && !locked() && byMouse && (ours || navigator.userActivation?.isActive)) lock();
  };
  // All of the page fills the screen, for what a telephone writes in stands beside the canvas,
  // and the canvas fills the page. A browser allows it only shortly after somebody has pressed.
  let wantsAll = false, styleBefore = null;
  const fillNow = () => {
    if (!wantsAll || document.fullscreenElement) return;
    wantsAll = false;
    Promise.resolve(document.documentElement.requestFullscreen?.()).catch(() => {});
  };
  const fill = (on) => {
    wantsAll = on;
    if (!on && document.fullscreenElement) document.exitFullscreen().catch(() => {});
    if (on && navigator.userActivation?.isActive) fillNow();
  };
  const filled = () => {
    if (document.fullscreenElement && styleBefore === null) {
      styleBefore = canvas.style.cssText;
      canvas.style.cssText += ';position:fixed;inset:0;width:100%;height:100%;max-width:none;max-height:none;margin:0;z-index:2147483647';
    } else if (!document.fullscreenElement && styleBefore !== null) {
      canvas.style.cssText = styleBefore;
      styleBefore = null;
    }
    fit();
  };
  const open = (keys = []) => {
    if (stops) stops.abort();
    stops = new AbortController();
    fit();
    events.length = 0;
    for (const key of keys) add(EVENT.keyDown, key);
    // Where fingers are all there is, that is known before the first of them comes, and no key is spoken of.
    if (globalThis.matchMedia?.('(pointer: coarse)').matches && !matchMedia('(any-pointer: fine)').matches) add(EVENT.fingerUp, 1);
    on(globalThis, 'blur', rest);
    on(globalThis, 'pagehide', rest);
    on(globalThis, 'focus', () => { for (const raw of told.raw) if (raw.last) send(raw, raw.last); });
    padsBefore = keys.reduce((all, key) => key >= PAD ? all | 1 << key - PAD : all, 0);
    paper?.remove();   // it listened for the one before
    paper = null;
    canvas.style.touchAction = 'none';
    if (canvas.tabIndex < 0) canvas.tabIndex = 0;
    canvas.style.outline = 'none';
    canvas.focus();
    on(document, 'pointerlockchange', () => {
      if (locked()) {
        ours = false;
        return;
      }
      // The browser takes escape for itself when it lets the mouse go, and the program is to hear of it all the same.
      if (!ours && keeps && document.hasFocus() && performance.now() - escaped > 300) {
        escaped = performance.now();
        add(EVENT.keyDown, KEYS.indexOf('Escape'));
        add(EVENT.keyUp, KEYS.indexOf('Escape'));
      }
      add(EVENT.move, 0, ...lastAt);
    });
    on(canvas, 'pointermove', (e) => {
      byMouse = e.pointerType === 'mouse';
      if (locked()) return add(EVENT.look, 0, e.movementX * scale(), e.movementY * scale());
      if (e.pointerType === 'touch') add(EVENT.fingerMove, finger(e), ...at(e));
      if (first(e)) add(EVENT.move, 0, ...(lastAt = at(e)));
    });
    on(canvas, 'pointerdown', (e) => {
      // An iPhone tells how it is turned only when it is asked in a press.
      if (told.turns) globalThis.DeviceMotionEvent?.requestPermission?.().catch(() => {});
      const [x, y] = at(e), write = e.pointerType !== 'mouse' && shown.some((f) => x >= f[0] && y >= f[1] && x < f[0] + f[2] && y < f[1] + f[3]);
      if (write) {
        paperOf().style.left = `${e.clientX}px`;
        paper.style.top = `${e.clientY}px`;
        paper.focus({ preventScroll: true });
        refill();
        asked = 2;
      } else canvas.focus();
      try { canvas.setPointerCapture(e.pointerId); } catch { /* one that a test made */ }
      byMouse = e.pointerType === 'mouse';
      if (keeps && byMouse && !locked()) lock();
      if (e.pointerType === 'touch') add(EVENT.fingerDown, finger(e), ...at(e));
      if (!first(e)) return e.preventDefault();
      add(EVENT.move, 0, ...at(e));
      add(EVENT.down, button(e), ...at(e));
      e.preventDefault();
    });
    const lifted = (e) => {
      if (e.pointerType === 'touch') {
        add(EVENT.fingerUp, finger(e), ...at(e));
        fingers[fingers.indexOf(e.pointerId)] = null;
      }
      if (first(e)) add(EVENT.up, button(e), ...at(e));
      fillNow();
    };
    on(document, 'fullscreenchange', filled);
    on(canvas, 'pointerup', lifted);
    on(canvas, 'pointercancel', lifted);
    on(canvas, 'contextmenu', (e) => e.preventDefault());
    on(canvas, 'wheel', (e) => {
      const notch = e.deltaMode ? 3 : 100;
      add(EVENT.wheel, 0, e.deltaX / notch * 120, -e.deltaY / notch * 120);
      e.preventDefault();
    });
    on(canvas, 'keydown', (e) => {
      const key = KEYS.indexOf(e.code), ours = !e.ctrlKey && !e.metaKey;
      if (e.code === 'Escape') {
        if (performance.now() - escaped < 300) return;
        escaped = performance.now();
      }
      if (key > 0 && !e.repeat) add(EVENT.keyDown, key);
      if (e.key.length <= 2 && [...e.key].length === 1 && ours) add(EVENT.text, 0, 0, 0, e.key);
      command(e);
      // A Mac says nothing of a key that is let go while cmd is held.
      if (key > 0 && e.metaKey && !e.key.startsWith('Meta')) unsaid.add(key);
      // What the page would do with it: scroll, move on, and with ctrl make a bookmark, search or save.
      if (ours || !e.altKey && 'dfgsyz'.includes(e.key.toLowerCase())) e.preventDefault();
    });
    on(canvas, 'keyup', (e) => {
      const key = KEYS.indexOf(e.code);
      if (key > 0) add(EVENT.keyUp, key);
      unsaid.delete(key);
      // Alone it would open the menu of the browser.
      if (e.key === 'Alt') e.preventDefault();
      if (e.key !== 'Meta') return;
      for (const other of unsaid) add(EVENT.keyUp, other);
      unsaid.clear();
    });
    on(canvas, 'focus', () => add(EVENT.focus));
    on(canvas, 'blur', (e) => { if (!paper || e.relatedTarget !== paper) add(EVENT.blur); });
    on(document, 'paste', (e) => {
      if (document.activeElement !== canvas && document.activeElement !== paper) return;
      const text = e.clipboardData?.getData('text/plain') || copied;
      if (text) add(EVENT.paste, 0, 0, 0, copied ?? text);
      e.preventDefault();
    });
  };
  return {
    open, fit, keep, locked, fill, pads, padTalk, scale, held, copy,
    close: () => { keep(false); rest(); if (told.moves) removeEventListener('devicemotion', told.moves); if (stops) stops.abort(); paper?.remove(); },
    begin: () => { shown = fields; fields = []; asked--; },
    field: (...box) => { fields.push(box); },
    // The program may not have seen yet that the field was touched.
    writes: (yes) => { if (!yes && paper && document.activeElement === paper && asked < 0) canvas.focus(); },
    next: () => { now = events.shift() || { kind: 0 }; return now.kind; },
    get now() { return now; },
  };
}

// The pixels of `layers` by the numbers of PIXELS_... in runtime/screen.h, and what a card has to have for them.
const LAYERS = [['rgba8unorm-srgb'], ['rgba8unorm'], ['bc7-rgba-unorm-srgb', 'texture-compression-bc'], ['bc5-rg-unorm', 'texture-compression-bc'],
  ['astc-4x4-unorm-srgb', 'texture-compression-astc'], ['eac-rg11unorm', 'texture-compression-etc2'],
  ['bc7-rgba-unorm', 'texture-compression-bc'], ['astc-4x4-unorm', 'texture-compression-astc']];

// The card. Everything is written down in the order it is asked for, and sent when the
// picture is shown or something has to be there at once.
function screenCard(device, adapter, canvas, canWait, write) {
  const things = [null], FORMAT = 'rgba8unorm', LIGHT = 'rgba16float', DEPTH = 'depth32float';
  const all = GPUTextureUsage.COPY_SRC | GPUTextureUsage.COPY_DST | GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.RENDER_ATTACHMENT;
  const smooth = device.createSampler({ magFilter: 'linear', minFilter: 'linear' });
  // How much of the four around a place is no nearer than what is asked about.
  const past = device.createSampler({ magFilter: 'linear', minFilter: 'linear', compare: 'less-equal' });
  // For `layers`: it goes on for ever, between the smaller versions, and sees well at a slant.
  const goesRound = (most) => device.createSampler({ magFilter: 'linear', minFilter: 'linear', mipmapFilter: 'linear', addressModeU: 'repeat', addressModeV: 'repeat', maxAnisotropy: most });
  const rounds = { 8: goesRound(8) };
  let round = rounds[8];
  const gifts = [];
  let context = null, encoder = null, pass = null, counting = null, passTarget = 0, target = 0, clear = null, fresh = false, once = false, passFlat = false, screen = null, part = null;
  // `shadow` is what the card is to have in `ring`, and all before `sent` is there already.
  let lent = [], ring = null, shadow = null, used = 0, sent = 0, outgrown = [], done = [], behind = 0, waits = null, turning = false;
  // What `orionMeter` leaves out to see what it costs: a look by its name, or a function of the shaders.
  const left = { look: '', cut: '' };
  // Lists that were given back during this picture. What is made in many steps would otherwise take
  // the room of all of them at once, for none is free until the card is done.
  let rested = [];
  // Every buffer and picture has a number of its own, for the groups that are kept.
  let numbers = 0, sends = 0, shown = 0;
  const groups = new Map();
  const tally = pictureTally();
  const clock = passClock(device), places = new Map();   // where the shaders are written, by name
  // Many looks share a step of the corners, and the browser reads through each one that it is given.
  const steps = new Map(), stepOf = (code) => { if (!steps.has(code)) steps.set(code, device.createShaderModule({ code })); return steps.get(code); };

  // A new shader takes the browser up to a second to make ready, and made at once it holds up
  // all of the browser meanwhile. Those begun here are made side by side, and `shadersReady` waits,
  // but not for a look that the program asks for with `made`: it draws without it until it is there.
  // A game that goes on makes what is new ahead or asks for it, so from the 30th picture nothing is waited for.
  // `goesOn` is when something else is shown meanwhile, so that nobody has to.
  let making = [], goesOn = false, shownAt = 0, asideFrom = null, isSeen = false;
  const smoothOn = new Set(), samePixels = new Map();
  // The browser makes as many at a time as the machine has cores, and in the order they came. So no more than that are handed to it, and what
  // somebody waits for goes before the rest, the largest first, for the last of those is what all is held up by. Once a game is in sight the rest is made a little at a time.
  const queue = [], cores = Math.max(2, (navigator.hardwareConcurrency || 4) - 1);
  let atWork = 0;
  const handOut = () => {
    while (queue.length && atWork < (isSeen ? 2 : cores)) {
      let first = 0;
      queue.forEach(({ it }, i) => { if (it.isWanted && (!queue[first].it.isWanted || it.size > queue[first].it.size)) first = i; });
      atWork++;
      queue.splice(first, 1)[0].go();
    }
  };
  const inTurn = (it, make) => new Promise((go) => { queue.push({ it, go }); handOut(); }).then(make).finally(() => { atWork--; handOut(); });
  const wanted = (it) => {
    if (it.isWanted) return;
    it.isWanted = true;
    if (it.behind) wanted(it.behind);
    handOut();
  };
  const begin = (it, kind, make) => {
    if (!canWait && !turning) { (it.putOff ||= []).push([kind, make]); return; }   // drawn with at once, long before it would be there
    const made = async () => { it.made[kind] = await inTurn(it, make); };
    // The same pixels are asked for by many looks, and the browser remembers what it has made, but not what it is making.
    const before = it.pixels && samePixels.get(it.pixels);
    if (before) it.behind = before.it;
    const done = (before ? before.done.then(made) : made()).catch((e) => (e.reason === 'internal' ? { it, kind, made } : null));
    if (it.pixels && !before) samePixels.set(it.pixels, { it, done });
    making.push({ it, done });
    it.coming = (it.coming || 0) + 1;
    // Also when it is refused, or what it belongs to would never be drawn. What gets one more try is still coming.
    done.then((refused) => { if (!refused) it.coming--; });
  };
  // What was put off and has not been drawn with since is made while the game goes on, before it comes into sight.
  const makeTheRest = () => {
    for (const it of things) for (const [kind, make] of it?.putOff?.splice(0) || []) if (!Object.keys(it.made).length) begin(it, kind, make);
  };
  // A driver can refuse a shader that is right, above all on a telephone. It gets one more try
  // when nothing else is being made, and then the program goes on without what the shader does.
  const tryAgain = async ({ it, kind, made }) => {
    try {
      await made();
    } catch (e) {
      const told = Object.keys(it.refused).length > 0;
      it.refused[kind] = true;
      if (!told) write(`orion: this graphics card's driver refuses the shader \`${it.name}\`, so what it does is left out: ${e.message.split('\n')[0]}\n`, true, true);
    }
    it.coming--;
  };

  // An Adreno 7xx stands still in some work of four million turns, and after two seconds the card
  // is lost. A sixteenth of it takes 7 ms. So work is cut in slices that are sent one by one, also
  // in the middle of a picture, and a start waits for every eighth. Small work is sent together
  // until it is `HEAVY`.
  const SLICE = 1 << 18, SLICES = 2048, HEAVY = 1 << 22;
  let heavy = 0, cutting = null, slowest = 0;
  const firsts = device.createBuffer({ size: SLICES * 256, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
  device.queue.writeBuffer(firsts, 0, Uint32Array.from({ length: SLICES * 64 }, (_, i) => (i % 64 ? 0 : i / 64 * SLICE)));
  const firstLayout = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.COMPUTE, buffer: { type: 'uniform', hasDynamicOffset: true } }] });
  const firstSet = device.createBindGroup({ layout: firstLayout, entries: [{ binding: 0, resource: { buffer: firsts, size: 16 } }] });
  // What was sent last and how much memory is taken, to tell when the card is lost.
  const began = performance.now(), weights = new WeakMap();
  let holds = 0, most = 0, last = [], order = { turns: 0, draws: 0, by: '', of: 0 };
  const weighed = (it, bytes) => {
    weights.set(it, bytes);
    holds += bytes;
    most = Math.max(most, holds);
    return it;
  };
  const gone = (it) => {
    holds -= weights.get(it) || 0;
    weights.delete(it);
    it.destroy();
  };
  const texture = (plan) => {
    const [width, height, layers = 1] = plan.size, each = { rgba16float: 8, rgba8unorm: 4, 'rgba8unorm-srgb': 4, depth32float: 4 }[plan.format] || 1;
    return weighed(device.createTexture(plan), width * height * layers * each * (plan.mipLevelCount > 1 ? 4 / 3 : 1));
  };

  const thing = (id) => (id ? things[id] : screen);
  // A row that was given back is used again.
  const rows = [];
  const keep = (it) => {
    const row = rows.length ? rows.pop() : things.length;
    things[row] = it;
    return row;
  };
  const commands = () => (encoder ||= device.createCommandEncoder());
  const passEnd = () => {
    if (pass) pass.end();
    if (counting) counting.end();
    pass = counting = null;
  };
  // What is lent is written all at once, for each time costs as much as a large one.
  const lentSend = () => {
    if (used > sent) {
      device.queue.writeBuffer(ring.buffer, sent, shadow, sent, used - sent);
      tally.now.bytes += used - sent;
    }
    sent = used;
  };
  const send = () => {
    passEnd();
    lentSend();
    sends++;
    if (encoder) {
      device.queue.submit([encoder.finish()]);
      last = [...last.slice(-2), { ...order, picture: shown }];
    }
    encoder = null;
    heavy = 0;
    order = { turns: 0, draws: 0, by: '', of: 0 };
    for (const it of done) gone(it);
    done = [];
  };

  // An empty list still has to be something: 256 bytes of nothing.
  const put = (buffer, from, items) => {
    if (!items.length) return;
    device.queue.writeBuffer(buffer, from, items);
    tally.now.bytes += items.length;
  };
  // One thing is read four numbers at a time, also at its end.
  const to16 = (bytes) => Math.ceil(bytes / 16) * 16;
  const bufferOf = (bytes) => weighed(device.createBuffer({ size: to16(bytes || 256), usage: GPUBufferUsage.STORAGE | GPUBufferUsage.UNIFORM | GPUBufferUsage.INDIRECT | GPUBufferUsage.COPY_DST | GPUBufferUsage.COPY_SRC }), to16(bytes || 256));
  const lend = (items) => {
    const bytes = items.length || 256, room = Math.ceil(bytes / 256) * 256;
    // A buffer for all that is lent for one picture; the next picture writes it anew.
    if (!ring || used + room > shadow.length) {
      const size = Math.max(1 << 20, Math.ceil(bytes * 2 / 256) * 256, ring ? shadow.length * 2 : 0);
      // What was lent from it is read until the picture is shown, also after a `send` before that.
      if (ring) {
        lentSend();
        outgrown.push(ring.buffer);
      }
      ring = { number: ++numbers, buffer: weighed(device.createBuffer({ size, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST }), size) };
      shadow = new Uint8Array(size);
      used = sent = 0;
    }
    if (items.length) shadow.set(items, used);
    else shadow.fill(0, used, used + 256);
    lent.push({ number: ring.number, buffer: ring.buffer, offset: used });
    used += room;
    return -lent.length;
  };

  const pictureOf = (width, height, format = FORMAT) => {
    const made = texture({ size: [width, height], format, usage: all });
    return { kind: 2, number: ++numbers, format, width, height, texture: made, view: made.createView() };
  };
  const pictureEnd = (it) => { done.push(it.texture); if (it.depth) done.push(it.depth); if (it.many) done.push(it.many); };
  // A page may only copy the whole of a picture of how deep something is, so a part of one is drawn on the other. The number of
  // the first item says how far apart the two parts lie.
  let deepCopy = null;
  const copyDeepReady = () => {
    if (deepCopy) return;
    const module = device.createShaderModule({ code: `@group(0) @binding(0) var other: texture_depth_2d;
struct Spot { @builtin(position) at: vec4f, @location(0) @interpolate(flat) apart: u32 }
@vertex fn corner(@builtin(vertex_index) i: u32, @builtin(instance_index) apart: u32) -> Spot { return Spot(vec4f(f32(i & 1u) * 4.0 - 1.0, f32(i >> 1u) * 4.0 - 1.0, 0.0, 1.0), apart); }
@fragment fn put(s: Spot) -> @builtin(frag_depth) f32 { return textureLoad(other, vec2i(s.at.xy) + vec2i(i32(s.apart & 65535u) - 32768, i32(s.apart >> 16u) - 32768), 0); }` });
    const group = device.createBindGroupLayout({ entries: [{ binding: 0, visibility: GPUShaderStage.FRAGMENT, texture: { sampleType: 'depth' } }] });
    const plan = { layout: device.createPipelineLayout({ bindGroupLayouts: [group] }), vertex: { module }, fragment: { module, targets: [] }, depthStencil: { format: DEPTH, depthWriteEnabled: true, depthCompare: 'always' } };
    deepCopy = { name: 'copy', group, plan, made: {}, refused: {} };
    begin(deepCopy, 'copy', () => device.createRenderPipelineAsync(plan));
  };
  // What is made ready before something is used. How deep something is, is copied by a look of the page's own.
  const shaderOf = (id) => (things[id].format === DEPTH ? deepCopy : things[id]);
  const copyDeep = (to, x, y, from, fromX, fromY, width, height) => {
    copyDeepReady();
    const whole = !x && !y && width === to.width && height === to.height;
    const on = commands().beginRenderPass({ colorAttachments: [], depthStencilAttachment: { view: to.view, depthLoadOp: whole ? 'clear' : 'load', depthClearValue: 1, depthStoreOp: 'store' }, timestampWrites: clock.pass(' copy') });
    on.setPipeline(deepCopy.made.copy ||= device.createRenderPipeline(deepCopy.plan));
    on.setBindGroup(0, device.createBindGroup({ layout: deepCopy.group, entries: [{ binding: 0, resource: from.view }] }));
    on.setViewport(x, y, width, height, 0, 1);
    on.setScissorRect(x, y, width, height);
    on.draw(3, 1, 0, ((fromX - x + 32768) | ((fromY - y + 32768) << 16)) >>> 0);
    on.end();
  };
  const partSet = () => {
    const it = thing(target), [x, y, w, h] = part || [0, 0, it.width, it.height];
    pass.setViewport(x, y, w, h, 0, 1);
    pass.setScissorRect(x, y, w, h);
  };
  // `name` is the look that is drawn: while it is asked what each takes, it gets a pass of its own.
  const passBegin = (flat = false, name = '') => {
    if (thing(target)?.smooth) flat = false;
    if (pass && passTarget === target && !clear && !fresh && (flat || !passFlat)) {
      if (!name || !clock.parted(name)) return;
      flat = passFlat;
    }
    passEnd();
    if (clock.partsLooks()) once = false;   // what the next pass goes on with is not let go of
    const it = thing(target), first = !it.depth, alone = it.format === DEPTH;
    if (alone) {
      pass = commands().beginRenderPass({
        colorAttachments: [],
        depthStencilAttachment: { view: it.view, depthLoadOp: clear || fresh ? 'clear' : 'load', depthClearValue: 1, depthStoreOp: 'store' },
        timestampWrites: clock.pass(` ${it.width}×${it.height}`),
      });
      tally.now.passes++;
      passTarget = target;
      passFlat = false;
      clear = null;
      fresh = once = false;
      partSet();
      return;
    }
    // A card in a telephone takes what a pass draws on in from the memory and out again, so a pass that
    // does not ask how deep it is there has only the colours, and what is drawn over is not taken in.
    if (!flat && !clear && it.deepGone === 2) throw new Error('more is drawn on a picture that was to be drawn on once');
    if (flat) {
      if (clear) it.deepGone = 1;
    } else if (first) {
      const like = { size: [it.width, it.height], usage: GPUTextureUsage.RENDER_ATTACHMENT, sampleCount: it.smooth ? 4 : 1 };
      it.depth = texture({ ...like, format: DEPTH });
      if (it.smooth) {
        it.many = texture({ ...like, format: it.format });
        it.manyView = it.many.createView();
      }
      it.depthView = it.depth.createView();
    }
    pass = commands().beginRenderPass({
      colorAttachments: [{ view: it.manyView || it.view, resolveTarget: it.manyView && it.view, loadOp: clear || fresh ? 'clear' : 'load', clearValue: clear || undefined, storeOp: it.smooth && clear && once ? 'discard' : 'store' }],
      depthStencilAttachment: flat ? undefined : { view: it.depthView, depthLoadOp: clear || first || it.deepGone ? 'clear' : 'load', depthClearValue: 1, depthStoreOp: clear && once ? 'discard' : 'store' },
      timestampWrites: clock.pass(` ${it.width}×${it.height}`),
    });
    tally.now.passes++;
    passTarget = target;
    passFlat = flat;
    if (!flat) it.deepGone = clear && once ? 2 : 0;
    clear = null;
    fresh = once = false;
    partSet();
  };

  // The shaders say themselves which slots they read, and which they write. Each stage is counted
  // by itself: a card may have room for no more than eight lists in one.
  const layoutOf = (stages) => {
    const entries = {};
    for (const [text, visibility] of stages) {
      for (const [, slot, what] of text.matchAll(/@binding\((\d+)\) var(<storage, read(?:_write)?>|<uniform>)? /g)) {
        const binding = Number(slot), sampler = text.match(new RegExp(`@binding\\(${slot}\\) var (smooth_|round_|past_)`))?.[1];
        entries[binding] = { binding, visibility: visibility | (entries[binding]?.visibility || 0) };
        if (what) entries[binding].buffer = { type: what === '<uniform>' ? 'uniform' : what.includes('write') ? 'storage' : 'read-only-storage' };
        else if (sampler) Object.assign(entries[binding], { sampler: sampler === 'past_' ? { type: 'comparison' } : {}, which: { past_: past }[sampler] || smooth, round: sampler === 'round_' });
        else if (text.includes(`@binding(${slot}) var b${slot}: texture_depth_2d`)) entries[binding].texture = { sampleType: 'depth' };
        // One that is only read pixel by pixel may be a picture of how deep something is.
        else if (stages.every(([it]) => !it.includes(`textureSampleLevel(b${slot},`)) && !text.includes(`@binding(${slot}) var b${slot}: texture_2d_array`)) entries[binding].texture = { sampleType: 'unfilterable-float' };
        else entries[binding].texture = { viewDimension: text.includes(`@binding(${slot}) var b${slot}: texture_2d_array`) ? '2d-array' : '2d' };
      }
    }
    const list = Object.values(entries), group = device.createBindGroupLayout({ entries: list });
    return { entries: list, group, layout: device.createPipelineLayout({ bindGroupLayouts: [group] }) };
  };
  // Of a list given as one thing only the first is read, and there is not room for more than so much of it.
  const oneOf = (it) => ({ ...it, size: Math.min(to16(it.size), 16384) });
  // The same things are given picture after picture, so the groups of them are kept for a while.
  const giftsSet = (it) => {
    let name = `${it.number}`;
    for (const e of it.entries) if (!e.sampler) name += gifts[e.binding].name;
    let group = groups.get(name);
    if (!group) {
      const entries = it.entries.map((e) => ({ binding: e.binding, resource: e.round ? round : e.sampler ? e.which : e.buffer?.type === 'uniform' ? oneOf(gifts[e.binding].resource) : gifts[e.binding].resource }));
      group = { made: device.createBindGroup({ layout: it.group, entries }), shown };
      groups.set(name, group);
    }
    group.shown = shown;
    return group.made;
  };

  // The groups that are kept hold the one that was chosen before.
  const filtering = (most) => {
    const at = [16, 8, 4, 2].find((n) => most >= n) || 1, before = round;
    round = rounds[at] ||= goesRound(at);
    if (round !== before) groups.clear();
  };

  // One after the other, each sees what those before it wrote, so they can share a pass.
  const countWith = (it, given, first) => {
    if (!counting || clock.splits(it.name)) {
      passEnd();
      counting = commands().beginComputePass({ timestampWrites: clock.pass('') });
      clock.splits(it.name);
    }
    clock.counts();
    counting.setPipeline(it.pipeline());
    counting.setBindGroup(0, given);
    counting.setBindGroup(1, firstSet, [first]);
  };
  // The next slice of the work that is being cut.
  const slice = () => {
    const { it, given, groups } = cutting, some = Math.min(groups - cutting.from, SLICE / 64);
    countWith(it, given, cutting.from / (SLICE / 64) * 256);
    counting.dispatchWorkgroups(some);
    ordered(it.name, some * 64);
    heavy += some * 64;
    cutting.from += some;
    if (cutting.from >= groups) cutting = null;
    if (groups > SLICE / 64 || heavy >= HEAVY) send();
  };
  const ordered = (name, turns) => {
    order.turns += turns;
    if (turns > order.of) Object.assign(order, { by: name, of: turns });
  };

  // A screen that can shows light stronger than white, as many times as PEAK, when a picture has asked for it.
  const PEAK = 3, dazzles = globalThis.matchMedia?.('(dynamic-range: high)') ?? { matches: false };
  let asked = false, bright = false;
  const shows = () => context.configure({ device, format: bright ? LIGHT : FORMAT, usage: GPUTextureUsage.RENDER_ATTACHMENT | GPUTextureUsage.COPY_DST, alphaMode: 'opaque', toneMapping: { mode: bright ? 'extended' : 'standard' } });
  // The picture before asked, so that all of this one is drawn on the same sort of screen.
  const brighten = () => {
    if ((asked && dazzles.matches) !== bright) {
      bright = !bright;
      if (context) shows();
      if (bright && context && context.getConfiguration?.().toneMapping?.mode !== 'extended') {
        bright = false;
        shows();
      }
      pictureEnd(screen);
      screen = pictureOf(screen.width, screen.height, bright ? LIGHT : FORMAT);
    }
    asked = false;
  };
  // How bright a pixel of light is as a byte: 16 bits with an exponent in five of them.
  const byteOf = (half) => {
    const over = half >> 10 & 31, value = over ? 2 ** (over - 25) * (1024 + (half & 1023)) : 0;
    return half & 32768 ? 0 : Math.min(Math.round(value * 255), 255);
  };

  // What is on the card, in a buffer that can be read, and how its bytes are told to the program.
  const copied = (id, bytes, usage = GPUBufferUsage.MAP_READ) => {
    const it = thing(id), light = it.format === LIGHT, row = Math.ceil(it.width * (light ? 8 : 4) / 256) * 256;
    if (clear && it === thing(target)) passBegin();
    passEnd();
    const picture = it.kind === 2, size = picture ? row * it.height : Math.min(bytes, it.bytes);
    const copy = device.createBuffer({ size, usage: usage | GPUBufferUsage.COPY_DST });
    if (picture) commands().copyTextureToBuffer({ texture: it.texture }, { buffer: copy, bytesPerRow: row }, [it.width, it.height]);
    else commands().copyBufferToBuffer(it.buffer, it.offset || 0, copy, 0, size);
    send();
    const done = (from) => {
      const out = picture ? new Uint8Array(bytes) : from.slice();
      if (light) for (let y = 0; y < it.height; y++) out.set(new Uint16Array(from.buffer, from.byteOffset + y * row, it.width * 4).map(byteOf), y * it.width * 4);
      else if (picture) for (let y = 0; y < it.height; y++) out.set(from.subarray(y * row, y * row + it.width * 4), y * it.width * 4);
      if (!id && !context) brighten();   // without a window this is where a picture ends
      return out;
    };
    return { copy, size, done };
  };

  // Only a canvas gives back at once what the card made, so the bytes are painted on one: three of each four as
  // red, green and blue, and then the fourth, for one that lets something through does not give back what it got.
  const WIDE = 1024;
  let paints = null;
  // `way` 1 hands the picture over, and 0 looks at the canvas: which of them gives anything is up to the browser.
  const paint = (buffer, first, words, way) => {
    if (!paints) {
      const flat = document.createElement('canvas');
      const module = device.createShaderModule({ code: `
@group(0) @binding(0) var<storage, read> words: array<u32>;
@group(0) @binding(1) var<storage, read> from_word: array<u32>;
@vertex fn corner(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f { return vec4f(f32(i & 1u) * 4.0 - 1.0, f32(i >> 1u) * 4.0 - 1.0, 0.0, 1.0); }
fn word(p: vec4f) -> vec4f { return unpack4x8unorm(words[min(from_word[0] + u32(p.y) * ${WIDE}u + u32(p.x), arrayLength(&words) - 1u)]); }
@fragment fn three(@builtin(position) p: vec4f) -> @location(0) vec4f { return vec4f(word(p).rgb, 1.0); }
@fragment fn fourth(@builtin(position) p: vec4f) -> @location(0) vec4f { return vec4f(word(p).aaa, 1.0); }` });
      const group = device.createBindGroupLayout({ entries: [0, 1].map((binding) => ({ binding, visibility: GPUShaderStage.FRAGMENT, buffer: { type: 'read-only-storage' } })) }), layout = device.createPipelineLayout({ bindGroupLayouts: [group] });
      const made = ['three', 'fourth'].map((entryPoint) => device.createRenderPipeline({ layout, vertex: { module }, fragment: { module, entryPoint, targets: [{ format: FORMAT }] } }));
      paints = { on: [], flat, to: flat.getContext('2d', { willReadFrequently: true }), group, made };
    }
    const { flat, to, group, made } = paints, high = Math.ceil(words / WIDE), out = new Uint8Array(high * WIDE * 4);
    const on = paints.on[way] ||= (way ? new OffscreenCanvas(1, 1) : document.createElement('canvas')).getContext('webgpu'), { canvas } = on;
    canvas.width = flat.width = WIDE;
    canvas.height = flat.height = high;
    on.configure({ device, format: FORMAT, alphaMode: 'opaque' });
    const at = device.createBuffer({ size: 16, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST });
    device.queue.writeBuffer(at, 0, Uint32Array.of(first));
    const set = device.createBindGroup({ layout: group, entries: [buffer, at].map((it, binding) => ({ binding, resource: { buffer: it } })) });
    made.forEach((pipeline, fourth) => {
      const lines = device.createCommandEncoder(), one = lines.beginRenderPass({ colorAttachments: [{ view: on.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'store' }] });
      one.setPipeline(pipeline);
      one.setBindGroup(0, set);
      one.draw(3);
      one.end();
      device.queue.submit([lines.finish()]);
      const seen = way ? canvas.transferToImageBitmap() : canvas;
      to.drawImage(seen, 0, 0);
      seen.close?.();
      const { data } = to.getImageData(0, 0, WIDE, high);
      if (fourth) for (let i = 0; i < data.length; i += 4) out[i + 3] = data[i];
      else out.set(data);
    });
    at.destroy();
    return out;
  };
  // Tried once on bytes that are known. A browser that hides who it is may change a little of what a canvas gives
  // back: a picture bears that, numbers do not. How far off the worst byte is, and by which way.
  let best = null;
  const painted = (buffer, size, isPicture) => {
    if (!best) {
      const known = Uint32Array.from({ length: WIDE * 4 }, (_, i) => Math.imul(i + 1, 2654435761)), test = device.createBuffer({ size: known.byteLength, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST });
      device.queue.writeBuffer(test, 0, known);
      const bytes = new Uint8Array(known.buffer);
      best = [1, 0].map((way) => {
        try {
          return { way, off: paint(test, 0, known.length, way).reduce((most, it, i) => Math.max(most, Math.abs(it - bytes[i])), 0) };
        } catch {
          return { way, off: 255 };
        }
      }).sort((a, b) => a.off - b.off)[0];
      test.destroy();
    }
    if (best.off > (isPicture ? 8 : 0)) return null;
    const out = new Uint8Array(size), most = WIDE * 2048;
    for (let first = 0; first * 4 < size; first += most) out.set(paint(buffer, first, Math.min(most, Math.ceil(size / 4) - first), best.way).subarray(0, size - first * 4), first * 4);
    return out;
  };

  screen = pictureOf(1, 1);
  return {
    open(withWindow, width, height) {
      screen = pictureOf(width, height);
      clear = [0, 0, 0, 1];
      if (withWindow) context = canvas.getContext('webgpu');
      if (withWindow) shows();
    },
    // The canvas is this one's again, and what was not sent is forgotten.
    again() {
      encoder = pass = counting = null;
      if (context) shows();
    },
    begin(width, height) {
      if (screen.width !== width || screen.height !== height) {
        pictureEnd(screen);
        screen = pictureOf(width, height, bright ? LIGHT : FORMAT);
      }
      brighten();
      target = 0;
      part = null;
      clear = [0, 0, 0, 1];
    },
    show() {
      target = 0;
      part = null;
      if (clear) passBegin();
      passEnd();
      const told = clock.end(encoder);
      if (context) {
        const to = context.getCurrentTexture();
        const size = [Math.min(to.width, screen.width), Math.min(to.height, screen.height)];
        commands().copyTextureToTexture({ texture: screen.texture }, { texture: to }, size);
      }
      if (!asideFrom) {
        done.push(...outgrown, ...rested.map((it) => it.buffer));
        outgrown = [];
        rested = [];
      }
      send();
      told();
      if (!asideFrom) {
        lent = [];
        used = sent = 0;
      }
      if (shown === 30) makeTheRest();
      if (++shown % 32 === 0) for (const [name, group] of groups) if (group.shown < shown - 32) groups.delete(name);
      behind++;
      tally.shown();
      const since = performance.now();
      device.queue.onSubmittedWorkDone().then(() => {
        behind--;
        tally.took = performance.now() - since;
        const next = waits;
        waits = null;
        if (next) next();
      }, () => {});   // the card was lost
    },
    // The browser takes picture after picture whether or not the card keeps up. A new one
    // waits until at most one is left, so that the time between them is what they take. It is begun
    // at once then: at the screen's next turn the card would have run out of things to do.
    late: () => behind > 1,
    // The page shows one picture after the other from here on.
    turns() { turning = true; },
    goesOn() { goesOn = true; },
    seen() {
      isSeen = true;
      return 1;
    },
    rested() { shownAt = performance.now(); },
    // Whether it is time for a picture of something else: 1, or 2 when the card has enough to do and the browser is only to be let in.
    mayRest: () => (pass && thing(passTarget).deepGone === 2 || performance.now() - shownAt < 20 ? 0 : behind < 2 ? 1 : 2),
    // In the middle of a picture another is drawn and shown, and the first goes on where it was. What it has lent stays.
    stepAside() {
      passEnd();
      asideFrom = { target, part, clear, fresh, once, gifts: gifts.slice() };
    },
    stepBack() {
      ({ target, part, clear, fresh, once } = asideFrom);
      gifts.splice(0, gifts.length, ...asideFrom.gifts);
      asideFrom = null;
    },
    whenDone: (then) => { waits = then; },
    tally,
    clock,
    places,
    canvas,
    // The looks that were drawn lately, and a picture without one of them or without a function.
    drawnLooks: () => things.filter((it) => it?.kind === 3 && it.used > shown - 60),
    prepareCut: async (cut) => { for (const it of things) if (it?.kind === 3 && it.used > shown - 60) await it.cut(cut); },
    leave(look, cut) {
      left.look = look;
      left.cut = cut;
    },
    // The picture things are drawn in, which is smaller for a card that is late: of those with
    // light in them and shaped as the screen, the one that is drawn on the most. What is gathered
    // over many pictures is as large as the screen, and drawn on once in each.
    // What a tool shows a thing in is shaped so too, and is less than a sixth as wide.
    drawn: () => things.reduce((most, it) => {
      const alike = it?.format === LIGHT && Math.abs(it.width * canvas.height - it.height * canvas.width) < Math.max(canvas.width, canvas.height) * 2 && it.width * 6 >= canvas.width;
      return alike && it.asked > most.asked ? it : most;
    }, { width: 0, height: 0, asked: 0 }),
    lend,
    buffer(items) {
      const it = { kind: 1, number: ++numbers, buffer: bufferOf(items.length), bytes: items.length || 256 };
      put(it.buffer, 0, items);
      return keep(it);
    },
    room(size) {
      const bytes = Math.max(size, 256), at = rested.findIndex((it) => it.buffer.size === to16(bytes));
      return keep(at < 0 ? { kind: 1, number: ++numbers, buffer: bufferOf(bytes), bytes } : { ...rested.splice(at, 1)[0], bytes });
    },
    // A list that lies in a part of another, for the card to write and read.
    share: (whole, offset, bytes) => keep({ kind: 1, number: things[whole].number, buffer: things[whole].buffer, offset, bytes, borrowed: true }),
    bufferSet(id, items) {
      const it = things[id], bytes = items.length || 256;
      if (it.given === sends) send();   // what is written down already reads the old ones
      if (bytes > it.buffer.size) {
        gone(it.buffer);
        it.number = ++numbers;
        it.buffer = bufferOf(Math.ceil(bytes * 1.5 / 4) * 4);
      }
      put(it.buffer, 0, items.length ? items : new Uint8Array(256));
      it.bytes = bytes;
    },
    bufferPart(id, at, items) {
      if (things[id].given === sends) send();
      put(things[id].buffer, (things[id].offset || 0) + at, items);
    },
    picture(width, height, pixels, format = FORMAT) {
      const most = device.limits.maxTextureDimension2D;
      if (width > most || height > most) return `this card takes pictures up to ${most} pixels wide and high`;
      const it = pictureOf(width, height, format);
      if (pixels) device.queue.writeTexture({ texture: it.texture }, pixels, { bytesPerRow: width * 4 }, [width, height]);
      return keep(it);
    },
    peak() {
      asked = true;
      return bright ? PEAK : 1;
    },
    depthPicture(width, height) {
      const id = this.picture(width, height, null, DEPTH);
      // Nothing is near yet, also before it is drawn on.
      if (typeof id === 'string') return id;
      copyDeepReady();
      passEnd();
      commands().beginRenderPass({ colorAttachments: [], depthStencilAttachment: { view: thing(id).view, depthLoadOp: 'clear', depthClearValue: 1, depthStoreOp: 'store' } }).end();
      return id;
    },
    lightPicture(width, height) { return this.picture(width, height, null, LIGHT); },
    // What is drawn on it from here on has several samples for each pixel, which each pass settles.
    smooth(id) { things[id].smooth = true; },
    takes: (format) => (!LAYERS[format][1] || device.features.has(LAYERS[format][1]) ? 1 : 0),
    layers(format, width, height, layers, levels) {
      const { maxTextureDimension2D: most, maxTextureArrayLayers: deep } = device.limits;
      if (width > most || height > most || layers > deep) return `this card takes up to ${deep} layers of pictures, up to ${most} pixels wide and high`;
      const [name] = LAYERS[format];
      const made = texture({ size: [width, height, layers], mipLevelCount: levels, format: name, usage: GPUTextureUsage.COPY_DST | GPUTextureUsage.TEXTURE_BINDING });
      return keep({ kind: 2, number: ++numbers, format: name, side: format < 2 ? 1 : 4, width, height, texture: made, view: made.createView({ dimension: '2d-array' }) });
    },
    filtering,
    layersFill(id, layer, mipLevel, from, offset, bytesPerRow, top, high) {
      const it = things[id], whole = (side) => Math.ceil(side / it.side) * it.side;
      passEnd();
      things[from].given = sends;
      commands().copyBufferToTexture({ buffer: things[from].buffer, offset, bytesPerRow }, { texture: it.texture, mipLevel, origin: [0, top, layer] }, [whole(Math.max(it.width >> mipLevel, 1)), whole(high)]);
    },
    picturePart(to, x, y, from, fromX, fromY, width, height) {
      if (clear) passBegin();
      passEnd();
      if (thing(from).format === DEPTH) copyDeep(thing(to), x, y, thing(from), fromX, fromY, width, height);
      else commands().copyTextureToTexture({ texture: thing(from).texture, origin: [fromX, fromY] }, { texture: thing(to).texture, origin: [x, y] }, [width, height]);
    },
    pictureSize(id) { const it = thing(id); return it.width * it.height; },
    async read(id, bytes) {
      const { copy, done } = copied(id, bytes);
      await copy.mapAsync(GPUMapMode.READ);
      const out = done(new Uint8Array(copy.getMappedRange()));
      copy.destroy();
      return out;
    },
    // The same where the program cannot stand and wait. null where the browser does not give back what was painted.
    readNow(id, bytes) {
      const { copy, size, done } = copied(id, bytes, GPUBufferUsage.STORAGE);
      const from = painted(copy, size, thing(id).kind === 2), out = from && done(from);
      copy.destroy();
      return out;
    },
    isPicture: (id) => thing(id).kind === 2,
    // `how` is LOOK_DEEP and the others of runtime/screen.h.
    look(corners, pixels, how) {
      const deep = how & 1, behind = how & 2 ? 'one' : 'one-minus-src-alpha';
      const it = { kind: 3, number: ++numbers, name: shaderName(pixels), pixels, size: pixels.length, ...layoutOf([[corners, GPUShaderStage.VERTEX], [pixels, GPUShaderStage.FRAGMENT]]), made: {}, refused: {} };
      places.set(it.name, shaderPlace(pixels));
      const over = { srcFactor: 'one', dstFactor: 'one-minus-src-alpha', operation: 'add' };
      const blend = how & 4 ? undefined : { color: { ...over, srcFactor: 'src-alpha', dstFactor: behind }, alpha: over };
      const vertex = { module: stepOf(corners) }, module = device.createShaderModule({ code: pixels });
      // A pipeline is for one kind of picture. Those it is said to be for are made beforehand, the other one when it is needed.
      const plan = (format, flat, painted = module, smooth = false) => ({
        label: it.name,
        layout: it.layout,
        vertex,
        // Where nothing is coloured the pixels are asked only when some of them are not there.
        fragment: format !== DEPTH ? { module: painted, targets: [{ format, blend }] } : how & 32 ? { module: painted, targets: [] } : undefined,
        primitive: { topology: 'triangle-list' },
        multisample: { count: smooth ? 4 : 1 },
        depthStencil: flat ? undefined : { format: DEPTH, depthWriteEnabled: deep === 1, depthCompare: deep ? 'less-equal' : 'always' },
      });
      // One that went wrong is made once more when it is used, and then the page says why.
      it.deep = deep;
      it.pipeline = (format, flat) => (left.cut && it.made[`${format} ${flat} ${left.cut}`]) || (it.refused[`${format} ${flat}`] || (it.isAsked && it.coming && !it.made[`${format} ${flat}`]) ? null : it.made[`${format} ${flat}`] ||= device.createRenderPipeline(plan(format, flat)));
      // Few looks are drawn with smooth edges, so those are made when they are asked for. While the page shows pictures
      // it goes on without the look, and the next picture waits for it.
      it.smooth = (format) => {
        const kind = `${format} smooth`, how = plan(format, false, module, true);
        smoothOn.add(format);
        if (it.made[kind] || it.refused[kind]) return it.made[kind];
        if (!turning) return it.made[kind] = device.createRenderPipeline(how);
        if (!it.asked?.has(kind)) begin(it, kind, () => device.createRenderPipelineAsync(how));
        (it.asked ||= new Set()).add(kind);
        return null;
      };
      it.left = 0;
      it.stands = (how & 64) > 0;
      it.usual = (how & 16) > 0;
      // The same look for the kinds it is drawn on, without what the function `name` does.
      it.cut = async (name) => {
        const less = shaderWithout(pixels, name), kinds = Object.keys(it.made).filter((kind) => /^\S+ (true|false)$/.test(kind));
        if (!less) return;
        const painted = device.createShaderModule({ code: less });
        for (const kind of kinds) it.made[`${kind} ${name}`] ||= await device.createRenderPipelineAsync(plan(kind.split(' ')[0], kind.endsWith('true'), painted));
      };
      // What is deep is never drawn flat, and what covers all it is drawn on mostly comes first there.
      const sorts = deep ? [false] : how & 4 && how & 24 ? [true] : [false, true];
      for (const format of how & 8 ? [LIGHT] : how & 16 && !dazzles.matches ? [FORMAT] : deep && how & 4 && !(how & 16) ? [FORMAT, LIGHT, DEPTH] : [FORMAT, LIGHT])
        for (const flat of sorts) {
          const make = async () => { const one = await device.createRenderPipelineAsync(plan(format, flat)); it.left--; return one; };
          it.left++;
          // Nobody waits for a look that has another in its place.
          if (how & 128 && canWait) (it.held ||= []).push([`${format} ${flat}`, make]);
          else if (how & 64) inTurn(it, make).then((one) => { it.made[`${format} ${flat}`] = one; }, () => {});
          else begin(it, `${format} ${flat}`, make);
        }
      return keep(it);
    },
    work(turns) {
      const it = { kind: 4, number: ++numbers, name: shaderName(turns), size: turns.length, ...layoutOf([[turns, GPUShaderStage.COMPUTE]]), made: {}, refused: {} };
      places.set(it.name, shaderPlace(turns));
      // `i` is counted from the first turn of the slice.
      const code = `${turns.replace(/let i = i32\(([^;]*)\);/, 'let i = i32($1 + first_turn);')}\n@group(1) @binding(0) var<uniform> first_turn: u32;\n`;
      const plan = { label: it.name, layout: device.createPipelineLayout({ bindGroupLayouts: [it.group, firstLayout] }), compute: { module: device.createShaderModule({ code }) } };
      it.pipeline = () => (it.refused.work ? null : it.made.work ||= device.createComputePipeline(plan));
      begin(it, 'work', () => device.createComputePipelineAsync(plan));
      return keep(it);
    },
    // Whether it is still being made ready. What went wrong gets its one more try now, for somebody waits.
    coming(id) {
      const it = shaderOf(id);
      wanted(it);
      this.unheld(it);
      if (it.coming > 0 && !it.isWaited) {
        it.isWaited = true;
        this.readyFor(id, it);
      }
      return it.coming > 0 ? 1 : 0;
    },
    // Begins what a look held back until somebody asks for it.
    unheld(it) { for (const [kind, make] of it.held?.splice(0) || []) begin(it, kind, make); },
    // Whether one thing is made ready, or else when it is. What is not used yet goes on being made beside it.
    readyFor(id, it = shaderOf(id)) {
      wanted(it);
      this.unheld(it);
      const mine = making.filter((one) => one.it === it);
      if (!mine.length) return null;
      making = making.filter((one) => one.it !== it);
      return Promise.all(mine.map(({ done }) => done)).then(async (all) => { for (const refused of all) if (refused) await tryAgain(refused); });
    },
    async shadersReady() {
      const all = making;
      making = [];
      const ahead = ({ it }) => it.isAsked || goesOn || shown >= 30, waited = all.filter((one) => !ahead(one)), rest = all.filter(ahead);
      for (const { done } of rest) done.then((refused) => refused && tryAgain(refused));
      for (const refused of await Promise.all(waited.map(({ done }) => done))) if (refused) await tryAgain(refused);
    },
    // Does what `run` left, and waits for each part of it.
    resting: () => cutting,
    async rest() {
      while (cutting) {
        for (let i = 0; i < 8 && cutting; i++) slice();
        const since = performance.now();
        await device.queue.onSubmittedWorkDone();
        slowest = Math.max(slowest, performance.now() - since);
      }
    },
    memory: () => ({ holds, most, rows: things.length }),
    // Where it was, for whoever sees the card go.
    story() {
      const million = (n) => `${(n / 1e6).toFixed(1)} million`, mb = (n) => `${Math.round(n / 1e6)} MB`;
      const sent = last.map((it) => `picture ${it.picture + 1}: ${million(it.turns)} turns${it.by ? ` (${it.by})` : ''}, ${it.draws} draws`);
      return `picture ${shown + 1}, ${((performance.now() - began) / 1000).toFixed(1)} s from the start, ${mb(holds)} on the card, at most ${mb(most)}, the slowest eight parts ${Math.round(slowest)} ms. Sent last: ${sent.join('; ') || 'nothing'}`;
    },
    give(slot, id, bytes) {
      const it = id < 0 ? lent[-id - 1] : things[id];
      it.given = sends;
      gifts[slot] = it.kind === 2 ? { name: `,${it.number}`, resource: it.view }
        : { name: `,${it.number}:${it.offset || 0}:${bytes}`, resource: { buffer: it.buffer, offset: it.offset || 0, size: bytes } };
    },
    clear(r, g, b, a, all) {
      clear = [r, g, b, a];
      once = all !== 0;
      passEnd();   // the first that is drawn says whether it takes a depth
    },
    target(id) {
      if (clear) passBegin();   // the background that was asked for is for the one before
      fresh = false;
      target = id;
      this.part(0, 0, 0, 0);
    },
    // Whether nothing of a look is still being made. One that stands in for another is never made when the driver
    // refuses it, so the other goes on being drawn. Once pictures are shown nobody waits for a look that is asked for here.
    made(id) {
      const it = things[id];
      if (it.stands) return it.left === 0 ? 1 : 0;
      wanted(it);
      this.unheld(it);
      it.isAsked = turning;
      if (it.isAsked && !it.coming && it.deep && !it.usual) for (const format of smoothOn) it.smooth(format);
      return it.isAsked && it.coming ? 0 : 1;
    },
    // What is drawn next covers all of the target, so what was there is not taken in.
    fresh() { fresh = true; },
    // What is drawn from here on, until the next target, goes on this part of it.
    part(x, y, width, height) {
      if (clear) passBegin();
      if (!width && !part) return;
      part = width ? [x, y, width, height] : null;
      if (pass && passTarget === target) partSet();
    },
    ready(look) {
      const it = things[look];
      passBegin(!it.deep, it.name);
      const on = thing(target), pipeline = on.smooth ? it.smooth(on.format) : it.pipeline(on.format, passFlat);
      if (!pipeline) return false;
      pass.setPipeline(pipeline);
      pass.setBindGroup(0, giftsSet(it));
      return true;
    },
    draw(look, corners, items) {
      if (!this.ready(look)) return;
      order.draws++;
      tally.drawn(things[look].name, thing(target), corners / 3 * items);
      clock.draws(things[look].name, corners / 3 * items);
      things[look].used = shown;
      if (left.look !== things[look].name) pass.draw(corners, items);
    },
    drawCounted(look, counted) {
      if (!this.ready(look)) return;
      order.draws++;
      tally.drawn(things[look].name, thing(target), 0);
      clock.draws(things[look].name, 0);
      things[counted].given = sends;
      things[look].used = shown;
      if (left.look !== things[look].name) pass.drawIndirect(things[counted].buffer, things[counted].offset || 0);
    },
    // A start may wait for the card: then what is heavy is left to `rest`, and the answer is 1.
    run(work, turns, mayWait) {
      const it = things[work];
      if (!it.pipeline()) return 0;
      if (clear) passBegin();
      tally.run(it.name, turns);
      cutting = { it, given: giftsSet(it), groups: Math.ceil(turns / 64), from: 0 };
      if (mayWait && turns > SLICE) return 1;
      while (cutting) slice();
      return 0;
    },
    runCounted(work, counted) {
      const it = things[work];
      if (!it.pipeline()) return;
      if (clear) passBegin();
      tally.run(it.name, 0);
      countWith(it, giftsSet(it), 0);
      things[counted].given = sends;
      counting.dispatchWorkgroupsIndirect(things[counted].buffer, things[counted].offset || 0);
    },
    forget(id, again) {
      const it = things[id];
      if (!it) return;
      if (passTarget === id) passEnd();
      if (it.kind === 1 && !it.borrowed) rested.push(it);
      if (it.kind === 2) pictureEnd(it);
      things[id] = null;
      if (again) rows.push(id);
    },
    there: (id) => (things[id] ? things[id].kind : 0),
    name: () => [adapter.info?.vendor, adapter.info?.architecture, adapter.info?.description].filter(Boolean).join(' ') || 'WebGPU',
    close: () => device.destroy(),
  };
}

// The function that a shader was made of is told in its first line.
// The functions of a shader: name, answer, and where the body is. orbs/gpu writes the name after each.
const shaderParts = (text) => [...text.matchAll(/^fn (o\d+)\([^\n]*?(?: -> (\w+))? \{\n([^]*?)^\} \/\/ (\S+)$/gm)].map((m) => ({ own: m[1], answer: m[2], same: m[0].startsWith(`fn ${m[1]}(g0: ${m[2]}`) && /^T/.test(m[2]), body: m[3], name: m[4], at: m.index, end: m.index + m[0].length }));
// With one function that answers at once, with what it was given first where that is of the same kind and with
// nothing where not. '' where there is none by that name.
const shaderWithout = (text, name) => {
  const them = shaderParts(text).filter((it) => it.name === name && it.answer);
  for (const it of them.reverse()) {
    const head = text.slice(it.at, text.indexOf('{\n', it.at) + 2);
    text = `${text.slice(0, it.at)}${head}return ${it.same ? 'g0' : `${it.answer}()`};\n}${text.slice(it.end)}`;
  }
  return them.length ? text : '';
};
// Those that answer something and do the most in a shader, counted in lines with all they call in turn. The first is all of it.
const shaderHeavy = (text, many) => {
  const parts = shaderParts(text), sums = {}, by = {};
  for (const it of parts) {
    sums[it.own] = it.body.split('\n').length + [...it.body.matchAll(/\b(o\d+)\(/g)].reduce((sum, m) => sum + (sums[m[1]] || 0), 0);
    if (it.answer) by[it.name] = Math.max(by[it.name] || 0, sums[it.own]);
  }
  return Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, many).map(([name]) => name);
};
const shaderName = (text) => (text.match(/^\/\/ (\w+)/)?.[1] || '?').replaceAll('_', ' ');
// Where it is written, as `orbs/render/render.or:12`.
const shaderPlace = (text) => text.match(/^\/\/ \w+ (\S.*)/)?.[1] || '';

// What is asked of the card for a picture. `now` is the picture that is made, `last` the one
// before it. `triangles` and `turns` are those the program asks for itself: how many there are
// where the card has counted them, nobody here is told. With `whole` it also keeps, for as long
// as it is set, what was asked by each shader (`parts`) and on pictures of each size (`sizes`).
function pictureTally() {
  const none = () => ({ draws: 0, triangles: 0, runs: 0, turns: 0, passes: 0, bytes: 0 });
  const add = (to, name, what) => {
    const it = to.get(name) || to.set(name, { draws: 0, triangles: 0, runs: 0, turns: 0 }).get(name);
    for (const key in what) it[key] += what[key];
  };
  const tally = {
    now: none(), last: none(), took: 0, whole: false, parts: new Map(), sizes: new Map(),
    drawn(name, on, triangles) {
      tally.now.draws++;
      on.asked = (on.asked || 0) + 1;
      tally.now.triangles += triangles;
      if (!tally.whole) return;
      add(tally.parts, name, { draws: 1, triangles });
      add(tally.sizes, `${on.width}x${on.height}`, { draws: 1, triangles });
    },
    run(name, turns) {
      tally.now.runs++;
      tally.now.turns += turns;
      if (tally.whole) add(tally.parts, name, { runs: 1, turns });
    },
    shown() { tally.last = tally.now; tally.now = none(); },
  };
  return tally;
}

// What each kind of pass takes on the card, for `orionMeter` while it is open. One picture in
// eight is measured. What is counted has a pass for each kind then, which costs next to nothing;
// what is drawn has not, for a pass that is told by the card how much to draw costs a lot. While somebody asks
// what each look takes (`splitting`), every second picture that is measured is drawn with a pass for each look. What
// came of those is in `looks`, and `parts` and `whole` are of the others, as the picture is drawn when nobody asks.
function passClock(device) {
  const most = 1024, able = device.features.has('timestamp-query');
  let set = null, sums = null, names = null, shown = 0, busy = false;
  const clock = {
    able, on: false, parts: new Map(), whole: 0, last: 0, every: 8, told: null, shared: new Set(), samples: new Map(), recent: [],
    splitting: false, looks: new Map(), turn: 0,
    // The times of a pass that begins now, or nothing. It gets its name from the first that is
    // drawn in it, and `where` is what comes after that.
    pass(where) {
      if (!names || names.length === most) return undefined;
      names.push({ name: null, where, all: new Set(), times: 0, triangles: 0 });
      return { querySet: set, beginningOfPassWriteIndex: names.length * 2 - 2, endOfPassWriteIndex: names.length * 2 - 1 };
    },
    // Whether something else is drawn in this pass already.
    splits(name) {
      const now = names?.at(-1);
      if (!now) return false;
      now.name ??= name;
      return now.name !== name && names.length < most;
    },
    // Whether each look has a pass of its own in this picture, and whether another is drawn in the one that is open.
    partsLooks: () => !!names?.looks,
    parted: (name) => !!names?.looks && names.length < most && names.length > 0 && names.at(-1).all.size > 0 && !names.at(-1).all.has(name),
    draws(name, triangles) {
      const now = names?.at(-1);
      if (!now) return;
      now.all.add(name);
      now.times++;
      now.triangles += triangles;
    },
    counts() { if (names?.length) names.at(-1).times++; },
    // The picture is written down. The answer is to be called when it is sent.
    end(encoder) {
      const mine = names;
      const wanted = able && clock.on && !busy && ++shown % clock.every === 0;
      if (wanted) set ||= device.createQuerySet({ type: 'timestamp', count: most * 2 });
      names = wanted ? [] : null;
      if (names) names.looks = clock.splitting && !clock.told && ++clock.turn % 2 === 0;
      if (!mine?.length || !encoder) return () => {};
      const size = mine.length * 16;
      sums ||= device.createBuffer({ size: most * 16, usage: GPUBufferUsage.QUERY_RESOLVE | GPUBufferUsage.COPY_SRC });
      const copy = device.createBuffer({ size, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
      encoder.resolveQuerySet(set, 0, mine.length * 2, sums, 0);
      encoder.copyBufferToBuffer(sums, 0, copy, 0, size);
      busy = true;
      return () => copy.mapAsync(GPUMapMode.READ).then(() => {
        clock.add(mine, new BigUint64Array(copy.getMappedRange()));
        copy.destroy();
        busy = false;
      }, () => {});
    },
    add(passes, times) {
      const now = new Map(), done = new Map();
      let sum = 0, mixed = 0;
      for (const it of passes) if (it.all.size > 1) for (const name of it.all) clock.shared.add(name);
      // A card may say that a pass has begun while it still waits for the one before. That time is
      // of the one before, and is not to be counted twice.
      let first = times[0], last = times[0];
      passes.forEach((it, i) => {
        const from = times[i * 2], to = times[i * 2 + 1];
        if (to < from) return;   // a card may begin to count anew
        if (from < first) first = from;
        const since = from > last ? from : last;
        const all = [...it.all], name = (it.name || (all.length > 3 ? `${all.slice(0, 2).join(', ')} +${all.length - 2}` : all.join(', ')) || 'clear') + it.where;
        const took = to > since ? Number(to - since) / 1e6 : 0;
        sum += took;
        if (it.all.size > 1) mixed += took;
        now.set(name, (now.get(name) || 0) + took);
        const one = done.get(name) || { took: 0, times: 0, triangles: 0 };
        done.set(name, { took: one.took + took, times: one.times + it.times, triangles: one.triangles + it.triangles });
        if (to > last) last = to;
      });
      if (passes.looks) {
        const share = clock.looks.size ? 0.2 : 1, none = { took: 0, times: 0, triangles: 0 };
        for (const name of new Set([...clock.looks.keys(), ...done.keys()])) {
          const was = clock.looks.get(name) || none, is = done.get(name) || none;
          clock.looks.set(name, Object.fromEntries(Object.keys(none).map((key) => [key, was[key] * (1 - share) + is[key] * share])));
        }
        return;
      }
      clock.told?.(sum, mixed);
      clock.last = sum;
      // Shadows are not drawn for every picture, so what is shown is evened out over some.
      for (const [name, took] of [...now, ['', Number(last - first) / 1e6]]) clock.samples.set(name, [...(clock.samples.get(name) || []).slice(-59), took]);
      clock.recent = [...clock.recent.slice(-59), new Map(now).set('', Number(last - first) / 1e6)];
      const part = clock.parts.size ? 0.2 : 1;
      for (const name of new Set([...clock.parts.keys(), ...now.keys()])) {
        clock.parts.set(name, (clock.parts.get(name) || 0) * (1 - part) + (now.get(name) || 0) * part);
      }
      clock.whole = clock.whole * (1 - part) + Number(last - first) / 1e6 * part;
    },
    // The last times of each pass and, under '', of the whole picture: the lower fourth, the middle,
    // how many, and what it takes of a picture on average. Another program on the same card only makes times longer, so
    // the lower ones are to be trusted. But a browser tells time in steps, and a pass shorter than a step is 0 in most
    // pictures: only the average says what many small ones take. What is not drawn any longer is left out.
    spread() {
      const each = (name) => Math.round(clock.recent.reduce((sum, it) => sum + (it.get(name) || 0), 0) / clock.recent.length * 1000) / 1000;
      return Object.fromEntries([...clock.samples].filter(([name]) => clock.recent.some((it) => it.has(name))).map(([name, all]) => {
        const sorted = [...all].sort((a, b) => a - b), at = (share) => Math.round(sorted[Math.floor((sorted.length - 1) * share)] * 1000) / 1000;
        return [name, [at(0.25), at(0.5), all.length, each(name)]];
      }));
    },
    // Those that take the most, and all the others as one number.
    top(many) {
      const all = [...clock.parts].sort((a, b) => b[1] - a[1]);
      return { most: all.slice(0, many), rest: all.slice(many).reduce((sum, it) => sum + it[1], 0) };
    },
  };
  return clock;
}

// How fast a page goes, in a corner of it, so that whoever sees it lag can say what it is.
// A press on it shows the card, what the program and the card take for each picture, and which
// parts of the picture the card works the longest with. Over that is a strip of the last pictures:
// how long each took to come, and in colour what the program worked of it, a colour for each orb
// where the page is built with `orbit web --times`. A press on a picture there tells of that one.
// `orionMeter.text()` is all of it as text, also by function.
// The number in `data-meter` is how far down it is, below what the page itself has at the top. With `data-meter="hidden"` it is not
// seen, and `orionMeter.see(true)` brings it. What it knows is sent all the same.
const orionMeter = {
  // `lost` is where it was when the card was lost, if it was.
  card: null, box: null, open: false, seen: true, covered: 0, start: null, lost: '', since: 0, turns: 0, own: 0, worst: 0,
  // The last pictures: how long since the one before, and what the program worked, in ms.
  past: [], ended: 0, ask: null, held: null, picked: -1, trial: null,
  // `ask` answers with a text of runtime/times.c, or nothing where that is not built in.
  show(card, top, ask) {
    this.card = card;
    this.ask = ask;
    if (this.box) return;
    this.box = document.createElement('button');
    this.box.id = 'orion_meter';
    // The look of the engine's own tools: greys, thin lines, and as low as the editor's buttons where no finger is to hit it.
    const low = globalThis.matchMedia?.('(pointer: fine)').matches;
    this.box.style.cssText = `position:fixed;right:4px;z-index:9;min-height:${low ? 24 : 44}px;width:auto;margin:0;padding:4px 6px;border:0;background:none;color:#f7f7f7;font:500 ${low ? 12 : 13}px/1.5 Inter,system-ui,sans-serif;font-variant-numeric:tabular-nums;text-shadow:0 0 2px #000,0 0 3px #000c,0 1px 2px #000c;text-align:left;white-space:pre-wrap;max-width:calc(100vw - 8px);touch-action:manipulation`;
    this.box.style.top = `${top}px`;
    this.box.style.maxHeight = `calc(100dvh - ${top + 10}px)`;
    this.box.style.overflowY = 'auto';
    this.words = document.createElement('span');
    this.words.textContent = '–';
    this.strip = document.createElement('canvas');
    this.strip.style.cssText = 'display:none;position:static;inset:auto;background:none;width:240px;height:72px;margin:4px 0 8px;cursor:crosshair;touch-action:manipulation';
    this.strip.width = 480;
    this.strip.height = 144;
    this.strip.addEventListener('click', (e) => {
      e.stopPropagation();
      // The one that is pressed stands still until the strip is pressed again.
      this.held = this.held ? null : this.recent();
      this.picked = Math.floor(e.offsetX / this.strip.clientWidth * 120) - (120 - (this.held?.between.length || 0));
      if (this.picked < 0) this.held = null;
      this.tell();
    });
    this.all = document.createElement('span');
    this.all.style.cssText = `display:none;margin:8px 0 4px;padding:${low ? 4 : 10}px 12px;border-radius:4px;background:#f7f7f7;color:#191919;text-shadow:none;text-align:center;cursor:pointer`;
    this.all.addEventListener('click', (e) => {
      e.stopPropagation();
      if (!this.trial) this.measure();
      else if (this.trial.done) navigator.clipboard?.writeText(this.trial.text).then(() => { this.all.textContent = '✓'; }, () => {});
    });
    this.more = document.createElement('span');
    this.more.style.cssText = `${this.all.style.cssText};background:#303030;color:#f0f0f0`;
    this.more.addEventListener('click', (e) => { e.stopPropagation(); this.measure(true); });
    this.box.append(this.strip, this.words, this.all, this.more);
    this.box.addEventListener('click', () => {
      if (this.trial && !this.trial.done) return;
      this.trial = null;
      this.open = !this.open;
      this.held = null;
      if (this.card) this.card.clock.on = this.open;
      this.tell();
    });
    this.seen = card?.canvas.dataset.meter !== 'hidden';
    this.shade();
    document.body.append(this.box);
  },
  // Whoever plays may choose, in the menu of a game on `engine` or here.
  see(on) {
    this.seen = on;
    if (!on && this.open) {
      this.open = false;
      if (this.card) this.card.clock.on = false;
    }
    this.tell();
    this.shade();
  },
  // Nothing lies over the loading screen, neither the page's own nor the one that a game draws, which says so in each picture.
  shade() {
    if (this.box) this.box.style.display = this.seen && !this.covered && !orionCovers.has(this.card?.canvas) ? '' : 'none';
  },
  // The program has worked for so many milliseconds on a picture.
  turn(took) {
    if (!this.box) return;
    if (this.covered) {
      this.covered--;
      this.shade();
    }
    this.turns++;
    this.own += took;
    this.worst = Math.max(this.worst, took);
    const now = performance.now();
    // All is made ready in the first, which says nothing of those after it.
    if (this.ended) this.past.push([now - this.ended, took]);
    if (this.past.length > 120) this.past.shift();
    this.ended = now;
    if (now - this.since < 1000) return;
    if (this.since) {
      this.pictures = this.turns * 1000 / (now - this.since);
      this.took = this.own / this.turns;
      this.longest = this.worst;
      this.tell();
    }
    this.since = now;
    this.turns = this.own = this.worst = 0;
  },
  // The strip as numbers: `between` for each picture, and for each orb what it worked.
  recent() {
    const said = this.ask?.('orion_times_strip') || '';
    if (!said) return { between: this.past.map(([all]) => all), orbs: [['', this.past.map(([, own]) => own)]] };
    const lines = said.trimEnd().split('\n').map((line) => { const at = line.search(/ \d/); return [line.slice(0, at), line.slice(at + 1).split(' ').map((n) => n / 100)]; });
    const sum = ([, all]) => all.reduce((a, b) => a + b, 0), orbs = lines.slice(1).sort((a, b) => sum(b) - sum(a));
    const rest = orbs.splice(7);
    if (rest.length) orbs.push(['+', rest[0][1].map((_, i) => rest.reduce((all, [, each]) => all + each[i], 0))]);
    return { between: lines[0][1], orbs };
  },
  colours: ['#d2d2d2', '#7fb0ff', '#d8b25a', '#5fd38d', '#ff7a70', '#b39ddb', '#6fc7c2', '#6a6a6a'],
  // A name to the left, its time to the right, and a line below as long as its share of the time there is for sixty a second.
  // One that alone takes a fourth of that is yellow.
  row(took, ...name) {
    const all = document.createElement('span'), said = document.createElement('span'), time = document.createElement('span'), share = Math.min(took / 16.7, 1), tint = share > 0.25 ? '#ffd277' : '#d2d2d2';
    all.style.cssText = `display:inline-flex;justify-content:space-between;width:100%;background:linear-gradient(${tint},${tint}) 0 100%/${share * 100}% 1px no-repeat`;
    said.append(...name, '  ');
    time.textContent = `${took.toFixed(1)} ms`;
    time.style.color = tint;
    all.append(said, time);
    return ['\n', all];
  },
  // The whole height is two pictures of a screen that shows sixty a second, and the line is one.
  paint({ between, orbs }) {
    const { strip } = this, to = strip.getContext('2d'), wide = strip.width / 120, high = strip.height, ms = high / 33.4, from = 120 - between.length;
    to.clearRect(0, 0, strip.width, high);
    between.forEach((all, i) => {
      const x = (from + i) * wide;
      to.fillStyle = this.held && i === this.picked ? '#fff' : '#fff5';
      to.fillRect(x, high - Math.min(all * ms, high), wide - 1, high);
      let top = high;
      orbs.forEach(([, each], k) => {
        to.fillStyle = this.colours[k];
        to.fillRect(x, top - each[i] * ms, wide - 1, each[i] * ms);
        top -= each[i] * ms;
      });
    });
    to.fillStyle = '#fffb';
    to.fillRect(0, high / 2, strip.width, 1);
  },
  // Leaves out one part of the picture at a time, looks and what their shaders do, and says how much
  // less the card worked. Before and after each it measures all of it, for a game goes on meanwhile.
  // The short round takes the dearest only, in about ten seconds; the `whole` one takes a minute.
  async measure(whole = false) {
    const { card } = this, { clock } = card, sv = this.swedish(), trial = { done: false, text: '' };
    this.trial = trial;
    const tell = (text) => { trial.text = text; this.tell(); };
    const ordered = (all) => [...all].sort((a, b) => a - b), middle = (all) => ordered(all)[all.length >> 1];
    // The first ones after a change were sent before it.
    const sample = (many, total = false) => new Promise((done) => {
      let since = performance.now();
      const all = [], end = () => { clearInterval(watch); clock.told = null; done(all.slice(2)); };
      const watch = setInterval(() => {
        // A page that is not seen draws nothing, and goes on when it is.
        if (document.hidden) since = performance.now();
        else if (performance.now() - since > 6000) end();
      }, 500);
      // Shadows are not drawn for every picture, so only the passes that have several looks are compared.
      clock.told = (took, mixed) => { if (!document.hidden && all.push(total ? took : mixed) === many + 2) end(); };
    });
    const costs = [];
    clock.shared.clear();
    clock.every = 1;
    try {
      const works = middle(await sample(whole ? 24 : 12, true)), first = middle(await sample(whole ? 16 : 8));
      if (!works) return tell(sv ? 'Kortet säger inte hur länge det arbetar.' : 'The card does not say how long it works.');
      const waits = 1000 / this.pictures, size = card.drawn();
      // With and without in turns, for a card changes its speed and a game goes on. What counts is how
      // large a part is saved. Where the turns do not agree it says so.
      const without = async (kind, name, look, cut) => {
        const parts = [];
        if (cut) {
          // The first pictures with a new shader wait for the card's own compiler.
          await card.prepareCut(cut);
          card.leave(look, cut);
          await sample(2);
        }
        for (let i = 0; i < (whole ? 4 : 2); i++) {
          card.leave('', '');
          const all = middle(await sample(5));
          card.leave(look, cut);
          parts.push(1 - middle(await sample(5)) / all);
        }
        card.leave('', '');
        // The two in the middle, or both there are.
        const all = ordered(parts), low = all[0], high = all.at(-1), few = all.slice(whole ? 1 : 0, whole ? 3 : 2), part = (few[0] + few[1]) / 2;
        costs.push({ kind, name, took: part * first, off: (high - low) / 2 * first });
      };
      // What has a pass of its own has its time already.
      const begun = performance.now(), many = whole ? 20 : 8;
      const says = (n, all, name) => {
        const left = n ? Math.ceil((performance.now() - begun) / n * (all - n) / 1000) : 0;
        tell(`${sv ? 'Mäter' : 'Measures'} ${n + 1}/${all}: ${name}${left ? `\n${sv ? `${left} s kvar` : `${left} s left`}` : ''}`);
      };
      const looks = card.drawnLooks(), long = (name) => looks.find((it) => it.name === name)?.pixels.length || 0;
      // The longest shaders first: the short round has no time for the small ones.
      const turns = [...clock.shared].sort((a, b) => long(b) - long(a)).slice(0, whole ? 99 : 5).map((name) => ['look', name, name, '']);
      for (let i = 0; i < turns.length; i++) {
        says(i, turns.length + many, turns[i][1]);
        await without(...turns[i]);
      }
      // What the dearest of them spends it on, in all that does the same.
      const dearest = [...costs].sort((a, b) => b.took - a.took)[0]?.name || looks.find((it) => clock.top(1).most[0]?.[0].startsWith(it.name))?.name;
      const inside = looks.find((it) => it.name === dearest);
      const cuts = inside ? shaderHeavy(inside.pixels, many + 1).slice(1) : [];
      for (let i = 0; i < cuts.length; i++) {
        says(turns.length + i, turns.length + cuts.length, cuts[i].replaceAll('_', ' '));
        await without('cut', cuts[i].replaceAll('_', ' '), '', cuts[i]);
      }
      const ms = (x) => `${x.toFixed(1)} ms`, lines = (kind) => costs.filter((it) => it.kind === kind && it.took >= 0.05).sort((a, b) => b.took - a.took).map((it) => `${it.name}  ${ms(it.took)}${it.off > 0.15 && it.off > it.took / 4 ? ` (± ${it.off.toFixed(1)})` : ''}`);
      const idle = waits - Math.max(works, this.took);
      tell([card.name(), `${size.width} × ${size.height}, ${Math.round(this.pictures)} ${sv ? 'bilder/s' : 'pictures/s'}`,
        `${sv ? 'En bild tar' : 'A picture takes'} ${ms(waits)}: ${sv ? 'kortet' : 'card'} ${ms(works)}, ${sv ? 'programmet' : 'program'} ${ms(this.took)}, ${sv ? 'väntan' : 'waiting'} ${ms(Math.max(idle, 0))}`,
        '', sv ? 'Så mycket mindre utan:' : 'So much less without:', ...lines('look'),
        '', sv ? 'Av det, i allt som målas:' : 'Of that, in all that is painted:', ...lines('cut')].join('\n'));
    } catch (e) {
      tell(String(e?.message || e));
    } finally {
      clock.every = 8;
      clock.told = null;
      card.leave('', '');
      trial.done = true;
      this.tell();
    }
  },
  // What is slow or wrong, the worst first, with the file and line, as text. A program that is worked on knows itself (orbs/profiling), after
  // some seconds. Any other tells what each look and each work takes on the card, and where their shaders are written.
  async blame() {
    const wait = (ms) => new Promise((done) => { setTimeout(done, ms); }), { exports } = orionSends, { card } = this, { clock } = card;
    if (exports?.orion_page_worst?.()) {
      for (let i = 0; i < 180; i++) {
        await wait(250);
        const said = orionSends.said('orion_page_worst_told');
        if (said) return said;
      }
      return 'the program did not answer in 45 seconds: a page that is not seen shows no pictures';
    }
    const was = [clock.on, clock.every, clock.splitting];
    [clock.on, clock.every, clock.splitting] = [true, 2, true];
    clock.looks.clear();
    // A slow card, or one that is still made ready, says nothing for a while.
    for (let i = 0; i < 180 && (i < 16 || (clock.able && !clock.looks.size) || this.pictures === undefined); i++) await wait(250);
    [clock.on, clock.every, clock.splitting] = was;
    const size = card.drawn(), ms = (x) => `${Math.round(x * 100) / 100} ms`, all = [...clock.looks].filter((it) => it[1].took >= 0.05).sort((a, b) => b[1].took - a[1].took);
    const place = (name) => card.places.get(name) || card.places.get(name.replace(/ \S+$/, '')) || '';
    return [`${document.title}, ${card.name()}, ${size.width} x ${size.height}`,
      `${Math.round(this.pictures)} pictures a second. Each picture: ${clock.whole ? `the card ${ms(clock.whole)}` : 'the card does not tell'}, the program ${ms(this.took)}. There are 16.67.`,
      ...all.slice(0, 30).map(([name, it], i) => [`${i + 1}. ${ms(it.took)}`, 'card', name + (it.times < 1.5 ? '' : `, ${Math.round(it.times)} times`) + (it.triangles < 1000 ? '' : `, ${Math.round(it.triangles / 1000)} thousand triangles`), place(name)].filter(Boolean).join(' | '))].join('\n');
  },
  send: (name, what) => orionSends.tell(name, what),
  swedish: () => document.documentElement.lang === 'sv' || navigator.language.startsWith('sv'),
  // All that is known, as text. What is measured by function begins anew each time it is asked.
  text() {
    const { most } = this.card ? this.card.clock.top(40) : { most: [] };
    return [this.words?.textContent || '', this.ask?.('orion_times_text') || '', ...most.map(([name, took]) => `${name}  ${took.toFixed(2)} ms`)].join('\n');
  },
  tell() {
    this.shade();
    if (this.pictures === undefined) return;
    this.strip.style.display = this.open ? 'block' : 'none';
    const sv = this.swedish(), n = (x) => Math.round(x), tenths = (x) => x.toFixed(1);
    // Which build it is, in the open one: `data-built` on the canvas.
    const built = this.card?.canvas.dataset.built, rate = `${n(this.pictures)} fps`;
    this.all.style.display = this.open && this.card && (!this.trial || this.trial.done) ? 'block' : 'none';
    this.more.style.display = this.open && this.card && this.trial?.done ? 'block' : 'none';
    this.more.textContent = sv ? 'Mät noggrant, en minut' : 'Measure with care, a minute';
    this.all.textContent = this.trial ? (sv ? 'Kopiera' : 'Copy') : sv ? 'Mät allt' : 'Measure all';
    if (!this.open || !this.card) { this.words.textContent = rate; return; }
    if (this.trial) {
      this.strip.style.display = 'none';
      this.words.textContent = this.trial.text;
      return;
    }
    const { tally } = this.card, size = this.card.drawn(), { canvas } = this.card;
    const { clock } = this.card, { most, rest } = clock.top(12), ms = (x) => `${x.toFixed(1)} ms`;
    const parts = most.length ? [`\n\n${sv ? 'Kortet arbetar' : 'The card works'} ${ms(clock.whole)}`, ...most.flatMap(([name, took]) => this.row(took, name.replaceAll('_', ' '))), ...this.row(rest, sv ? 'resten' : 'the rest')] : [];
    const seen = this.held || this.recent(), one = this.held ? this.picked : -1;
    this.paint(seen);
    const lines = [rate, ...(built ? [built] : []), this.card.name(),
      `${sv ? 'Programmet' : 'Program'} ${this.took.toFixed(1)} ms (${sv ? 'som mest' : 'at most'} ${n(this.longest)})`,
      `${sv ? 'Från skickad till ritad' : 'From sent to drawn'} ${n(tally.took)} ms`,
      `${sv ? 'Skärm' : 'Screen'} ${canvas.width} × ${canvas.height}, ${sv ? 'ritar' : 'draws'} ${size.width} × ${size.height}`,
      `${tally.last.draws} ${sv ? 'ritningar' : 'draws'}, ${tally.last.runs} ${sv ? 'beräkningar' : 'runs'}`,
      `${n(tally.last.triangles / 1000)} ${sv ? 'tusen trianglar utan gallring' : 'thousand triangles not culled'}, ${n(tally.last.bytes / 1000)} kB`,
      `${sv ? 'Minne på kortet' : 'Memory on the card'} ${n(this.card.memory().holds / 1e6)} MB (${sv ? 'som mest' : 'at most'} ${n(this.card.memory().most / 1e6)})`,
      ...(this.lost ? [this.lost] : []),
      ...(orionSends.db ? [sv ? 'Siffrorna skickas till den som arbetar med sidan' : 'The numbers are sent to who works on the page'] : []),
      ...(this.start ? [`Start ${tenths(this.start[0] + this.start[1] + this.start[2])} s: ${sv ? 'hämtning' : 'fetching'} ${tenths(this.start[0])}, ${sv ? 'programmet' : 'program'} ${tenths(this.start[1])}, ${sv ? 'kortet' : 'card'} ${tenths(this.start[2])}`] : []),
      /; wv\)/.test(navigator.userAgent) ? (sv ? 'Inne i en app' : 'Inside an app') : (sv ? 'I webbläsaren' : 'In the browser')];
    const orbs = seen.orbs[0]?.[0] ? seen.orbs.map(([name, each], i) => {
      const square = document.createElement('b'), took = one < 0 ? each.reduce((a, b) => a + b, 0) / each.length : each[one];
      if (took < 0.05) return [];
      square.style.color = this.colours[i];
      square.textContent = '■ ';
      return this.row(took, square, name === '+' ? (sv ? 'resten' : 'the rest') : name === 'the program itself' && sv ? 'programmet självt' : name);
    }) : [];
    const head = one < 0 ? (orbs.length ? (sv ? 'Programmet, per orb' : 'The program, by orb') : '') : `${sv ? 'Den bilden kom efter' : 'That picture came after'} ${ms(seen.between[one])}`;
    if (one >= 0 && !orbs.length) orbs.push([`\n${sv ? 'Programmet' : 'Program'} ${ms(seen.orbs[0][1][one])}`]);
    this.words.replaceChildren(...(head ? [head, ...orbs.flat(), '\n\n'] : []), lines.join('\n'), ...parts);
  },
};

// Why there is no graphics card for a page, in words for who sits at the machine. '' where nothing is known to be in the way.
// An iPad says that it is a Mac, but no Mac is touched. All browsers on an iPhone and an iPad are Safari within.
const cardMissing = ({ userAgent: name = '', maxTouchPoints: fingers = 0, language = 'en' } = navigator, safe = globalThis.isSecureContext) => {
  const sv = globalThis.document?.documentElement.lang === 'sv' || language.startsWith('sv'), pad = /iPad/.test(name) || (/Macintosh/.test(name) && fingers > 1), phone = /iPhone|iPod/.test(name);
  if (safe === false) return sv ? 'Grafikkortet får bara användas av sidor som öppnas med https. Öppna adressen med https i början.' : 'Only pages opened with https may use the graphics card. Open the address with https in front.';
  if (pad || phone) {
    const it = pad ? 'iPad' : 'iPhone', system = pad ? 'iPadOS' : 'iOS';
    return sv ? `Den här ${pad ? 'iPaden' : 'telefonen'} låter inte sidor rita med grafikkortet (WebGPU). Det kräver ${system} 26 eller nyare, både i Safari och i appar. Uppdatera under Inställningar > Allmänt > Programuppdatering. Är den redan uppdaterad kan låst läge vara på, under Inställningar > Integritet och säkerhet.`
      : `This ${it} does not let pages draw with the graphics card (WebGPU). That takes ${system} 26 or later, in Safari and in apps alike. Update in Settings > General > Software Update. If it is up to date, Lockdown Mode may be on, in Settings > Privacy & Security.`;
  }
  return sv ? 'Den här webbläsaren kan inte rita med grafikkortet (WebGPU). En nyare Chrome, Edge, Safari eller Firefox kan det.' : 'This browser cannot draw with the graphics card (WebGPU). A newer Chrome, Edge, Safari or Firefox can.';
};

// Sends what the meter knows to whoever works on the page, so that nobody has to take a picture of
// it. It goes to the page's own database where it has one (`db` of an artifact), which only those
// who may change the page can write to, and nowhere else. The open meter says so.
//   numbers/<visit>   the machine, and a row for each ten seconds; `now` has each pass of the card, and `worst` what is slow or
//                     wrong, the worst first, with file and line: measured once, when half a minute has gone
//   asks/now          { seq, list: [{ what }, ...] }, written by who wants to know more, `seq` a new one each time
//   answers/<seq>-<visit>   what came of it, one for each in the list
//   pictures/<seq>-<visit>-<number>   a picture that was asked for; the answer says which
//   faults/<visit>          why it stopped or never began, also where there is no card to measure
//   own/<name>-<visit>      what the page itself said with `orionMeter.send(name, what)`, and the
//                           table of each comparison made in the program, as `compared <dial>`
// `what` is `record` (what the program measures, counts and says for `seconds`), `watch` (a row for each second, `seconds` long), `measure` (the short round of
// "Measure all"), `whole` (the long one), `worst` (what is slow or wrong now, with file and line), `picture` (what the canvas shows, `wide` pixels),
// `text` (all as text, by function with --times), `dials` (what can be turned in the program), `dial`
// (`layer`, `name`, `to`: turns one), `compare` (`layer`, `name`: measures each value of it in turns,
// where the program has the orb `editor`), or `call` (one of the page's own functions,
// `name` with `given`, so that two ways of drawing can be compared).
const orionSends = {
  db: null, visit: '', worst: '', first: null, rows: [], exports: null, looks: null, shown: 0,
  async begin(meter, exports) {
    this.exports = exports;
    if (this.db || typeof claude === 'undefined' || !claude.use) return;
    try {
      this.db = await claude.use('db');
      if (!this.db) return;
      this.visit ||= `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
      const { canvas } = meter.card;
      this.first = { began: Date.now(), title: document.title, built: canvas.dataset.built || '', card: meter.card.name(), browser: navigator.userAgent, screen: [screen.width, screen.height, devicePixelRatio] };
      for (const [name, what] of Object.entries(this.own)) this.tell(name, what);
      await this.drawn(meter);
      this.db.doc('asks/now').onSnapshot((snap) => { if (snap.exists) this.hear(meter, snap.data()); });
      for (;;) {
        while (this.busy) await this.wait(500);
        await this.row(meter);
        await this.compared();
        if (this.rows.length > 2 && !this.worst && !this.busy) this.worst = await meter.blame();
        await this.db.doc(`numbers/${this.visit}`).set({ ...this.first, at: Date.now(), rows: this.rows, ...(this.worst ? { worst: this.worst } : {}), now: { passes: meter.card.clock.spread(), text: meter.words.textContent } });
        await this.wait(8000);
      }
    } catch (e) {
      this.db = null;
      console.warn(`orion: the numbers of the meter are not sent: ${e.message}`);
    }
  },
  wait: (ms) => new Promise((done) => { setTimeout(done, ms); }),
  // Until something has been drawn in the same size for three seconds: what a page shows while it loads is not
  // what is asked about.
  async drawn(meter) {
    for (let since = 0, was = -1; since < 3000; since += 250) {
      await this.inSight();
      await this.wait(250);
      const { width } = meter.card.drawn();
      if (width !== was || !meter.card.tally.last.draws) since = -250;
      was = width;
    }
  },
  // Until pictures are shown. A page that lies behind another window draws nothing, and is not `hidden` for that.
  inSight: () => new Promise((done) => { requestAnimationFrame(() => requestAnimationFrame(done)); }),
  // How it goes now. The card's own time is measured for two seconds, unless it is already.
  async row(meter, keep = true) {
    while (meter.pictures === undefined || (meter.trial && !meter.trial.done)) await this.wait(500);
    await this.inSight();
    const { card } = meter, size = card.drawn(), before = this.shown;
    card.clock.on = true;
    card.clock.every = 2;
    await this.wait(2000);
    card.clock.every = 8;
    card.clock.on = meter.open;
    // It was covered in the middle: what is known then is of before.
    if (this.shown - before < 2) return this.row(meter, keep);
    const n = (x) => Math.round(x * 100) / 100;
    const row = { at: Date.now(), pictures: n(meter.pictures), program: n(meter.took), worst: n(meter.longest), card: n(card.clock.whole), drawn: [size.width, size.height], draws: card.tally.last.draws, runs: card.tally.last.runs, triangles: card.tally.last.triangles };
    if (keep) this.rows = [...this.rows.slice(-59), row];
    return row;
  },
  // Runs what is asked, once for each visit: an ask stands until another is written, so that one can
  // be left for the next time the page is opened. An empty list asks for nothing.
  async hear(meter, ask) {
    // What is asked while it answers waits: a page may be given an old ask first, out of its browser's own memory.
    this.latest = ask;
    if (this.busy || !ask.list?.length || ask.seq === this.heard) return;
    this.busy = true;
    this.heard = ask.seq;
    const all = [];
    const tell = (done) => this.db.doc(`answers/${ask.seq}-${this.visit}`).set({ visit: this.visit, card: this.first.card, done, text: JSON.stringify(all) });
    try {
      for (const one of ask.list) {
        await this.inSight();
        const came = await this.run(meter, one).catch((e) => ({ fault: String(e?.message || e) }));
        // A picture is large, and who lists the answers does not want it with them.
        if (came.picture) {
          const at = `pictures/${ask.seq}-${this.visit}-${all.length}`;
          await this.db.doc(at).set({ at: Date.now(), picture: came.picture });
          came.picture = at;
        }
        all.push(came);
        await tell(false);
      }
      await tell(true);
    } catch (e) {
      console.warn(`orion: an answer was not sent: ${e.message}`);
    }
    this.busy = false;
    if (this.latest.seq !== ask.seq) await this.hear(meter, this.latest);
  },
  async run(meter, one) {
    if (one.what === 'watch') {
      const rows = [];
      for (let i = 0; i < Math.min(one.seconds || 10, 300); i += 2) rows.push(await this.row(meter, false));
      return { rows, passes: meter.card.clock.spread() };
    }
    if (one.what === 'measure' || one.what === 'whole') {
      const { clock } = meter.card;
      clock.on = true;
      await meter.measure(one.what === 'whole');
      const { text } = meter.trial;
      clock.on = meter.open;
      if (!meter.open) meter.trial = null;
      return { text };
    }
    if (one.what === 'record') {
      this.exports.orion_page_record(1);
      await this.wait(Math.min(one.seconds || 5, 60) * 1000);
      this.exports.orion_page_record(0);
      return { text: this.said('orion_page_recorded') };
    }
    if (one.what === 'picture') return { picture: await new Promise((done, fail) => { this.looks = { wide: one.wide || 960, done, fail }; }) };
    if (one.what === 'worst') return { text: await meter.blame() };
    if (one.what === 'text') return { text: meter.text() };
    if (one.what === 'dials') return { dials: this.dials() };
    if (one.what === 'dial') {
      await this.there(one);
      this.named(one);
      return { turned: this.exports.orion_page_turn(one.to) === 1, dials: this.dials() };
    }
    if (one.what === 'compare') {
      await this.there(one);
      const before = this.said('orion_page_compared');
      this.named(one);
      if (!this.exports.orion_page_compare()) return { fault: `there is no dial ${one.name}` };
      for (let i = 0; i < 600; i++) {
        await this.wait(500);
        const text = this.said('orion_page_compared');
        if (text !== before) return { text };
      }
      return { fault: 'nothing in the program compares: it needs the orb `editor`' };
    }
    if (one.what === 'call') return { gave: String(await this.exports[one.name](...(one.given || []))) };
    return { fault: `nobody knows what ${one.what} is` };
  },
  dials() {
    return this.said('orion_page_dials').split('\n').filter(Boolean).map((line) => {
      const [kind, now, first, least, most, layer, name, choices] = line.split('\t');
      return { kind: ['number', 'switch', 'choice', 'press'][kind], layer, name, now: Number(now), first: Number(first), least: Number(least), most: Number(most), ...(choices ? { choices: choices.split('|') } : {}) };
    });
  },
  // A dial is there when its line has been run, which may be long after the first picture.
  async there({ layer, name, wait = 60 }) {
    const is = (it) => it.name === name && (!layer || it.layer === layer);
    for (let i = 0; i < wait * 2 && !this.dials().some(is); i++) await this.wait(500);
  },
  // Which dial is meant, for the call after it.
  named({ layer = '', name }) {
    const text = new TextEncoder().encode(`${layer}\t${name}`).slice(0, 255), at = this.exports.orion_page_dial();
    new Uint8Array(this.exports.memory.buffer).set([...text, 0], at >>> 0);
  },
  // Somebody has compared something in the program itself.
  async compared() {
    if (!this.exports.orion_page_compared) return;
    const text = this.said('orion_page_compared');
    if (text && text !== this.table) await this.tell(`compared ${text.split(',')[0].replace(/[^\w -]/g, '')}`, text);
    this.table = text;
  },
  // A text that the program's own C gives.
  said(name) {
    const from = this.exports[name]() >>> 0, all = new Uint8Array(this.exports.memory.buffer);
    return new TextDecoder().decode(all.slice(from, all.indexOf(0, from)));
  },
  // A picture is made, and is fetched from the card: the canvas forgets its own at once.
  async pictured(card, canvas) {
    this.shown++;
    if (!this.looks) return;
    const { wide, done, fail } = this.looks;
    this.looks = null;
    try {
      const { width, height } = canvas, seen = document.createElement('canvas'), to = document.createElement('canvas');
      seen.width = width;
      seen.height = height;
      const pixels = new Uint8ClampedArray(await card.read(0, width * height * 4));
      for (let i = 3; i < pixels.length; i += 4) pixels[i] = 255;
      seen.getContext('2d').putImageData(new ImageData(pixels, width, height), 0, 0);
      to.width = Math.min(wide, width);
      to.height = Math.round(height * to.width / width);
      to.getContext('2d').drawImage(seen, 0, 0, to.width, to.height);
      done(to.toDataURL('image/jpeg', 0.8));
    } catch (e) {
      fail(e);
    }
  },
  // What the canvas shows, as a JPEG, or null where nothing is drawn within ten seconds or another is being fetched.
  still(wide) {
    if (this.looks) return null;
    const asked = { wide };
    const url = new Promise((done, fail) => { Object.assign(asked, { done, fail }); });
    this.looks = asked;
    const late = new Promise((done) => setTimeout(() => { if (this.looks === asked) this.looks = null; done(null); }, 10000));
    return Promise.race([url, late]).then((it) => it && new Blob([Uint8Array.from(atob(it.split(',')[1]), (c) => c.charCodeAt(0))], { type: 'image/jpeg' })).catch(() => null);
  },
  // What went wrong, also when nothing was ever drawn: that is when nobody can be asked.
  faults: [],
  async fault(text, anew = false) {
    if (!anew && this.faults.some((it) => text.includes(it) || it.includes(text.trim()))) return;
    if (!this.faults.some((it) => it.includes(text.trim()))) this.faults = [...this.faults.slice(-9), text.trimEnd().slice(0, 2000)];
    if (typeof claude === 'undefined' || !claude.use) return;
    try {
      const db = this.db || await claude.use('db');
      this.visit ||= `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;
      if (db) await db.doc(`faults/${this.visit}`).set({ at: Date.now(), title: document.title, ...(this.last || {}), browser: navigator.userAgent, screen: [screen.width, screen.height, devicePixelRatio], fingers: navigator.maxTouchPoints, webgpu: !!navigator.gpu, waits: 'Suspending' in WebAssembly, card: orionMeter.card?.name() || '', at_card: orionMeter.card?.story() || '', faults: this.faults });
      return !!db;
    } catch (e) {
      console.warn(`orion: what went wrong is not sent: ${e.message}`);
    }
  },
  // What a page has found out by itself: any small object, kept under its name.
  own: {},
  async tell(name, what) {
    this.own[name] = what;
    if (this.db) await this.db.doc(`own/${name}-${this.visit}`).set({ ...this.first, at: Date.now(), name, text: JSON.stringify(what) });
  },
};

// The last presses on the canvas, and when. Of what is written only that something was.
function didOn(canvas) {
  const all = [], from = performance.now(), named = /^(Key[WASDQE]|Arrow.*|Escape|Enter|Space|Tab|Shift.*|Control.*|F\d+)$/;
  const add = (what) => { all.push(`${((performance.now() - from) / 1000).toFixed(1)} s ${what}`); if (all.length > 60) all.splice(0, 30); };
  const at = (e) => `${Math.round(e.offsetX / Math.max(canvas.clientWidth, 1) * 100)} % across, ${Math.round(e.offsetY / Math.max(canvas.clientHeight, 1) * 100)} % down`;
  canvas.addEventListener?.('pointerdown', (e) => add(`${e.pointerType} down at ${at(e)}`), { passive: true });
  canvas.addEventListener?.('pointerup', (e) => add(`${e.pointerType} up at ${at(e)}`), { passive: true });
  canvas.addEventListener?.('keydown', (e) => { if (!e.repeat) add(named.test(e.code) ? e.code : 'another key'); }, { passive: true });
  return all;
}

// Shows that a program has stopped, in words for who plays it: what happened, and what can be done. What is known of it is
// folded below. The colours and sizes are those of `tool_theme` in the orb `ui`, which cannot be asked: its program is gone.
function orionStopped({ report, card = '', at_card = '', sent = Promise.resolve(false), again = () => location.reload() }) {
  const sv = (navigator.language || '').startsWith('sv');
  const says = sv
    ? { head: 'Spelet stannade', never: 'Spelet kan inte starta', after: (s) => `Det hände efter ${s} sekunder. Det är spelets fel, inte ditt.`, wrong: 'Något gick fel i spelet.', lost: 'Spelet tappade kontakten med grafikkortet.', full: 'Minnet tog slut.', sent: 'Rapporten är sparad hos den som gör spelet.', not: 'Kopiera rapporten och skicka den till den som gör spelet.', again: 'Börja om', copy: 'Kopiera rapport', copied: 'Kopierad', more: 'Teknisk information', why: 'Vad', where: 'Var', pressed: 'Senast tryckt', card: 'Grafikkort', built: 'Bygge' }
    : { head: 'The game stopped', never: 'The game cannot start', after: (s) => `It happened after ${s} seconds. It is the game's fault, not yours.`, wrong: 'Something went wrong in the game.', lost: 'The game lost touch with the graphics card.', full: 'The memory ran out.', sent: 'The report is saved for whoever makes the game.', not: 'Copy the report and send it to whoever makes the game.', again: 'Begin again', copy: 'Copy report', copied: 'Copied', more: 'Technical details', why: 'What', where: 'Where', pressed: 'Last pressed', card: 'Graphics card', built: 'Built' };
  const make = (kind, name = '', text = '') => { const it = document.createElement(kind); it.className = name; it.textContent = text; return it; };
  document.getElementById('orion_stopped')?.remove();
  document.documentElement.classList.add('orion_stopped');
  const over = make('div'), look = make('style'), box = make('section'), all = JSON.stringify({ ...report, card, at_card, browser: navigator.userAgent, screen: [screen.width, screen.height, devicePixelRatio] }, null, 2);
  over.id = 'orion_stopped';
  // Everything is named from the id, so that a page's own rules for buttons and headings do not reach in.
  look.textContent = `
    #orion_stopped { position: fixed; inset: 0; z-index: 20; display: flex; padding: 16px; box-sizing: border-box; overflow: auto; background: #0009; color-scheme: dark; }
    #orion_stopped * { box-sizing: border-box; margin: 0; padding: 0; font: 400 13px/1.5 Inter, system-ui, sans-serif; letter-spacing: 0; text-align: left; text-transform: none; }
    #orion_stopped section { width: 100%; max-width: 440px; margin: auto; background: #191919; border: 1px solid #303030; border-radius: 4px; box-shadow: 0 8px 20px #0008; color: #d2d2d2; }
    #orion_stopped .said { padding: 20px; }
    #orion_stopped h2 { display: flex; align-items: center; gap: 10px; margin-bottom: 10px; font-size: 18px; font-weight: 500; color: #f0f0f0; }
    #orion_stopped h2 svg { flex: none; width: 14px; height: 14px; fill: #ff7a70; }
    #orion_stopped .quiet { margin-top: 10px; color: #9c9c9c; }
    #orion_stopped details { border-top: 1px solid #303030; }
    #orion_stopped summary { display: flex; align-items: center; gap: 8px; min-height: 36px; padding: 0 20px; color: #9c9c9c; cursor: pointer; list-style: none; user-select: none; }
    #orion_stopped summary::-webkit-details-marker { display: none; }
    #orion_stopped summary::before { content: ''; width: 5px; height: 5px; border: solid currentColor; border-width: 0 1px 1px 0; transform: rotate(-45deg); }
    #orion_stopped details[open] summary::before { transform: rotate(45deg); }
    #orion_stopped dl { padding: 4px 20px 16px; }
    #orion_stopped dl div { position: relative; display: grid; grid-template-columns: 96px 1fr; gap: 12px; padding: 3px 0 3px 16px; }
    #orion_stopped dl div::before { content: ''; position: absolute; left: 0; top: 10px; width: 5px; height: 5px; border-radius: 50%; background: #9c9c9c; }
    #orion_stopped dl div:first-child::before { background: #ff7a70; }
    #orion_stopped dl div:not(:last-child)::after { content: ''; position: absolute; left: 2px; top: 18px; bottom: -7px; width: 1px; background: #404040; }
    #orion_stopped dt { font-size: 12px; line-height: 20px; color: #9c9c9c; }
    #orion_stopped dd { font: 12px/20px 'JetBrains Mono', ui-monospace, Consolas, monospace; overflow-wrap: anywhere; color: #d2d2d2; user-select: text; }
    #orion_stopped .deeds { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; padding: 12px 20px; border-top: 1px solid #303030; }
    #orion_stopped button { min-height: 28px; padding: 0 12px; border: 0; border-radius: 4px; background: #303030; color: #f0f0f0; font-weight: 500; text-align: center; cursor: pointer; }
    #orion_stopped button:hover { background: #404040; }
    #orion_stopped button.main { background: #f7f7f7; color: #191919; }
    #orion_stopped button.main:hover { background: #fff; }
    #orion_stopped :focus-visible { outline: 1px solid #f7f7f7; outline-offset: 2px; }
    @media (pointer: coarse) {
      #orion_stopped .said *:not(h2), #orion_stopped summary, #orion_stopped button { font-size: 16px; }
      #orion_stopped summary { min-height: 44px; }
      #orion_stopped button { flex: 1; min-height: 44px; }
      #orion_stopped dl div { grid-template-columns: 1fr; gap: 0; }
      #orion_stopped dt, #orion_stopped dd { font-size: 14px; }
    }`;
  box.setAttribute('role', 'alertdialog');
  const said = make('div', 'said'), head = make('h2', '', card ? says.head : says.never), sign = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), star = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  // The star of Orion's mark, in the colour of a fault.
  sign.setAttribute('viewBox', '-5 -5 10 10');
  star.setAttribute('d', 'M0-4.6Q0.94-0.94 4.6 0Q0.94 0.94 0 4.6Q-0.94 0.94-4.6 0Q-0.94-0.94 0-4.6');
  sign.append(star);
  head.prepend(sign);
  const plain = /graphics card/.test(report.why) ? says.lost : /memory/.test(report.why) ? says.full : says.wrong, where = make('p', 'quiet', says.not);
  // Without a card it never began, and what it says is for who sits there.
  said.append(head, ...(card ? [make('p', '', plain), make('p', '', says.after(Math.round(report.seconds))), where] : [make('p', '', report.why)]));
  const deeds = make('div', 'deeds'), copy = make('button', '', says.copy), begin = make('button', 'main', says.again);
  copy.onclick = async () => {
    try { await navigator.clipboard.writeText(all); } catch {
      const sheet = make('textarea');
      sheet.style.cssText = 'position:fixed;opacity:0';
      sheet.value = all;
      box.append(sheet);
      sheet.select();
      document.execCommand('copy');
      sheet.remove();
    }
    copy.textContent = says.copied;
  };
  begin.onclick = () => {
    over.remove();
    document.documentElement.classList.remove('orion_stopped');
    const lines = document.getElementById('said');
    if (lines) lines.textContent = '';
    again();
  };
  deeds.append(copy, begin);
  box.append(said);
  if (card) {
    const more = make('details'), rows = make('dl');
    for (const [name, what] of [[says.why, report.why.split('\n')[0].slice(0, 300)], [says.where, report.where], [says.pressed, (report.pressed || []).slice(-3).map((it) => it.replace(/^pressed /, '').replaceAll('_', ' ')).join(', ')], [says.card, card], [says.built, report.built]]) {
      if (!what) continue;
      const row = make('div');
      row.append(make('dt', '', name), make('dd', '', what));
      rows.append(row);
    }
    more.append(make('summary', '', says.more), rows);
    box.append(more);
  }
  box.append(deeds);
  over.append(look, box);
  document.body.append(over);
  begin.focus({ focusVisible: false });
  sent.then((is) => { if (is) where.textContent = says.sent; });
}

// What lies over the canvas until the program's first picture: Orion's mark, with its star on its way round. The orb `ui` has
// the same one and goes on from there. A page may ask for it before it has the program, and get the program with it:
// `orionLoading(canvas).get('game.wasm')`. `data-loading="none"` on the canvas is without it, and the colours are
// `--orion-ground`, `--orion-ink` and `--orion-accent`.
const orionCovers = new WeakMap();
function orionLoading(canvas) {
  const there = orionCovers.get(canvas);
  if (there) return there;
  const page = canvas.ownerDocument, has = page?.createElementNS && canvas.after && canvas.dataset?.loading !== 'none';
  // The way is an ellipse that leans 35 degrees, and the star goes round it in 3.6 seconds with a tail behind it.
  const on = (part) => {
    const x = 27 * Math.cos(part * 2 * Math.PI), y = 13 * Math.sin(part * 2 * Math.PI);
    return [x * 0.81915 + y * 0.57358, y * 0.81915 - x * 0.57358].map((v) => v.toFixed(2));
  };
  const pieces = 48, steps = [...Array(pieces + 1).keys()];
  let cover = null, sky = null, hair = null, come = null, sees = null, share = 0;
  const lay = () => {
    const wide = canvas.offsetWidth, tall = canvas.offsetHeight, unit = Math.min(4.4, Math.max(1.3, Math.min(wide, tall) * 0.0022));
    cover.style.cssText = `position:absolute;overflow:hidden;pointer-events:none;transition:opacity .4s;left:${canvas.offsetLeft}px;top:${canvas.offsetTop}px;width:${wide}px;height:${tall}px;background:var(--orion-ground,#0a0b0d);color:var(--orion-ink,#eceff4)`;
    sky.setAttribute('transform', `translate(${Math.floor(wide / 2)} ${Math.floor(tall / 2)}) scale(${unit})`);
    hair.style.cssText = `position:absolute;left:${Math.floor(wide / 2) - 30 * unit}px;top:${Math.floor(tall / 2 + 46 * unit)}px;width:${60 * unit}px;height:${Math.max(1, Math.round(unit / 2))}px;background:color-mix(in srgb,currentColor 12%,transparent)`;
  };
  const make = (parent, kind, what) => {
    const it = page.createElementNS('http://www.w3.org/2000/svg', kind);
    for (const [name, value] of Object.entries(what)) it.setAttribute(name, value);
    parent.append(it);
    return it;
  };
  if (has) {
    cover = page.createElement('div');
    cover.className = 'orion_loading';
    cover.setAttribute('role', 'progressbar');
    const svg = make(cover, 'svg', { width: '100%', height: '100%' });
    // Only what the browser can move by itself, for the program holds it up while it is made ready.
    make(svg, 'style', {}).textContent = `@keyframes orion_round{${steps.map((i) => `${(i / pieces * 100).toFixed(2)}%{transform:translate(${on(i / pieces).map((v) => `${v}px`)})}`).join('')}}@keyframes orion_tail{0%{opacity:.8}${[8, 17, 25, 33].map((p) => `${p}%{opacity:${(0.8 * (1 - p / 42) ** 2).toFixed(3)}}`).join('')}42%,100%{opacity:0}}@keyframes orion_comes{from{opacity:0}}.orion_star{animation:orion_round 3.6s linear infinite;transform:translate(${on(0).map((v) => `${v}px`)})}.orion_tail{opacity:0;animation:orion_tail 3.6s linear infinite}.orion_hair{animation:orion_comes 1.5s 5s backwards}@media(prefers-reduced-motion:reduce){.orion_star,.orion_tail{animation:none}}`;
    sky = make(svg, 'g', { fill: 'none', style: 'animation:orion_comes .6s backwards' });
    make(sky, 'path', { d: 'M-16.34 11.53A20 20 0 0 1 10.86-16.79M16.34-11.53A20 20 0 0 1-10.86 16.79', stroke: 'currentColor', 'stroke-width': 8, opacity: 0.66 });
    make(sky, 'ellipse', { rx: 27, ry: 13, transform: 'rotate(-35)', stroke: 'currentColor', 'stroke-width': 0.6, opacity: 0.14 });
    const light = 'var(--orion-accent,#cce2ff)';
    // Each piece of the way is lit as the star goes over it, and then goes out.
    for (const i of steps.slice(0, pieces)) make(sky, 'path', { class: 'orion_tail', d: `M${on(i / pieces)}A27 13 -35 0 1 ${on((i + 1) / pieces)}`, 'stroke-width': 0.6, style: `stroke:${light};animation-delay:${((i + 1) / pieces * 3.6 - 3.6).toFixed(3)}s` });
    make(sky, 'path', { class: 'orion_star', d: 'M0-4.6Q0.94-0.94 4.6 0Q0.94 0.94 0 4.6Q-0.94 0.94-4.6 0Q-0.94-0.94 0-4.6', style: `fill:${light}` });
    // A hair below it, for who has waited long.
    hair = page.createElement('div');
    hair.className = 'orion_hair';
    come = page.createElement('div');
    come.style.cssText = 'width:0;height:100%;background:currentColor;opacity:.62;transition:width .4s';
    hair.append(come);
    cover.append(hair);
    lay();
    canvas.after(cover);
    if (typeof ResizeObserver !== 'undefined') (sees = new ResizeObserver(lay)).observe(canvas);
  }
  const it = {
    // How much of all has come, 0 to 1.
    share: (now) => {
      share = Math.max(share, now);
      if (come) come.style.width = `${share * 100}%`;
    },
    // The program is here and works. The browser goes on by itself with the rest of the way it has.
    works: () => {
      it.share(0.4);
      if (!come) return;
      come.style.transition = 'width 12s cubic-bezier(.2,.6,.3,1)';
      come.style.width = '70%';
    },
    get: async (url) => {
      const file = await fetch(url), size = Number(file.headers.get('content-length')), parts = [];
      if (!file.ok) {
        it.done();
        throw new Error(`${url} is not there (${file.status})`);
      }
      if (!cover || !size || !file.body) return file.arrayBuffer();
      let here = 0;
      for (const reader = file.body.getReader(); ;) {
        const { done, value } = await reader.read();
        if (done) break;
        parts.push(value);
        here += value.length;
        // What is packed on the way is larger than was said.
        it.share(0.4 * Math.min(1, here / size));
      }
      return new Blob(parts).arrayBuffer();
    },
    done: () => {
      const old = cover;
      cover = null;
      orionCovers.delete(canvas);
      if (!old) return;
      sees?.disconnect();
      old.style.opacity = 0;
      setTimeout(() => old.remove(), 450);
    },
  };
  orionCovers.set(canvas, it);
  return it;
}

async function orionScreen(canvas, wasm, tell, carrier, first) {
  const cover = orionLoading(canvas);
  try {
    return await orionStarted(canvas, wasm, tell, carrier, first, cover);
  } finally {
    cover.done();
  }
}

async function orionStarted(canvas, wasm, tell, carrier, first, cover) {
  const fetched = performance.now(), sends = canvas.dataset.meter !== undefined;
  let lately = '', logged = [], program = null, isTold = false;
  const did = didOn(canvas);
  const write = (text, isError, goesOn, isLog) => {
    tell(text, isError, goesOn, isLog);
    if (isLog) logged = [...logged.slice(-39), text.trimEnd().slice(0, 300)];
    if (isLog) return;
    lately = (lately + text).slice(-2000);
    if (sends && isError) orionSends.fault(text);
  };
  // What it said as it stopped goes with it, for a page that shows only what went wrong.
  // Who has the page hears it as an event on the canvas, with all there is to say of it: `orionStopped` shows that.
  const tellAll = (why, stack = '') => {
    if (isTold) return;
    isTold = true;
    const [, says, file, row] = why.match(/^([^]*?) at (\S+?):(\d+)(?::\d+)?\s*$/) || [null, why, '', ''];
    const exports = program?.host.exports, noted = exports?.flt_page_noted ? orionSends.said.call({ exports }, 'flt_page_noted').trim().split('\n').filter(Boolean) : [];
    const where = file && `${file.replace(/^.*\/(?=(orbs|kits|packs)\/)/, '')}:${row}`;
    const report = { game: document.title, why: says.trim(), where, built: canvas.dataset.built || '', seconds: Math.round((performance.now() - fetched) / 100) / 10, pressed: noted.slice(-15), did: did.slice(-25), log: logged, ...(stack ? { stack: stack.slice(0, 2000) } : {}) };
    orionSends.last = report;
    canvas.dispatchEvent(new CustomEvent('orionstopped', { detail: {
      report,
      card: orionMeter.card?.name() || '',
      at_card: orionMeter.card?.story() || '',
      sent: sends ? orionSends.fault(why, true) : Promise.resolve(false),
      again: async () => {
        isTold = false;
        lately = '';
        now = null;
        program?.drop();
        await begin().catch((e) => { stopped(e); });
      },
    } }));
  };
  const stopped = (e) => {
    const at = lately.lastIndexOf('orion: ');
    if (e instanceof OrionExit && !e.code) return e;
    if (e instanceof OrionExit && at >= 0) e.message = lately.slice(at + 7).trim();
    tellAll(e.message, e instanceof OrionExit ? '' : `${e.stack || ''}`);
    return e;
  };
  const code = await WebAssembly.compile(wasm), begun = [];
  // One that only writes has nothing to cover.
  if (WebAssembly.Module.imports(code).some((it) => it.module === 'screen')) cover.works(); else cover.done();
  let now = null, last = null, give = null;
  const begin = async () => {
    const mine = program = await screenProgram(canvas, code, write, carrier);
    mine.stopped = stopped;
    mine.seen = () => {
      cover.done();
      orionMeter.seenAt = performance.now();
    };
    const said = await mine.start(first);
    now = last = said.exports;
    give = said.give;
    mine.lost = () => again(mine);
    return said;
  };
  const again = async (program) => {
    now = null;
    program.drop();
    // A card that is lost time after time is lost by the program.
    if (begun.push(performance.now()) > 3 && begun.at(-1) - begun.at(-4) < 60000) {
      write('orion: the graphics card was lost time after time\n', true);
      return tellAll('the graphics card was lost time after time');
    }
    while (document.hidden) await new Promise((done) => { document.addEventListener('visibilitychange', done, { once: true }); });
    try {
      await begin();
    } catch (e) {
      if (!(e instanceof OrionExit)) write(`orion: it could not begin anew: ${e.message}\n`, true);
    }
  };
  const said = await begin().catch((e) => { throw stopped(e); }), exports = {};
  // Seconds: until the page had the program, the program's own work, and what it waited for the card.
  orionMeter.start = [fetched, performance.now() - fetched - said.waited, said.waited].map((ms) => ms / 1000);
  // Nobody may call into one that has not made its first picture.
  for (const [name, what] of Object.entries(said.exports)) {
    const call = (...given) => (now ? now[name](...given) : 0);
    Object.defineProperty(exports, name, { enumerable: true, get: typeof what === 'function' ? () => call : () => last[name] });
  }
  return { ...said, exports, give: (dropped) => give(dropped) };
}

// A program that is ready to start in the canvas. While a page is worked on, orion_live.js
// makes one for each version of the code, and stops one when the next has begun.
async function screenProgram(canvas, wasm, write, carrier, version = 0) {
  const live = typeof orionLive === 'undefined' ? null : orionLive, soon = live ? live.soon : requestAnimationFrame.bind(globalThis);
  const module = wasm instanceof WebAssembly.Module ? wasm : await WebAssembly.compile(wasm), host = orionHost(write, carrier, version), page = screenWindow(canvas);
  host.module = module;
  const asked = new Set(WebAssembly.Module.imports(module).filter((i) => i.module === 'screen').map((i) => i.name));
  // A page may not stand still, so what waits for the card stops the program and goes on
  // with it later. Not every browser can yet.
  const hasBeside = WebAssembly.Module.imports(module).some((i) => i.name === 'host_beside');
  const waits = asked.has('card_read') || asked.has('card_ready') || hasBeside, canWait = 'Suspending' in WebAssembly;
  let hasPicture = false, pictureCame = false, isShown = false, waited = 0, pictured = null, says = cardMissing(), card = null, exports = null, guarded = null, open = false, left = false, failed = null, meterAsks = null;

  // The card can only be waited for before the program begins.
  if (asked.has('card_open') && navigator.gpu) {
    const adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' });
    if (!adapter) says = 'the browser found no graphics card to use';
    else {
      const { maxBufferSize, maxStorageBufferBindingSize } = adapter.limits;
      const device = await adapter.requestDevice({
        requiredLimits: { maxBufferSize, maxStorageBufferBindingSize },
        requiredFeatures: ['texture-compression-bc', 'texture-compression-astc', 'texture-compression-etc2', ...(canvas.dataset.meter !== undefined || asked.has('card_told') || asked.has('card_took') ? ['timestamp-query'] : [])].filter((it) => adapter.features.has(it)),
      });
      card = screenCard(device, adapter, canvas, canWait, write);
      device.onuncapturederror = (e) => {
        if (!failed) {
          write(`orion: the graphics card said no: ${e.error.message}\n`, true);
          host.fault(`the graphics card said no: ${e.error.message}`);
        }
        failed = new OrionExit(1);
      };
      device.lost.then(({ reason, message }) => {
        if (reason === 'destroyed') return;
        const where = `orion: the graphics card was lost: ${message}\norion: it was at ${card.story()}\n`;
        if (program.lost && !left) {
          console.warn(where);
          orionMeter.lost = where;
          return program.lost();
        }
        write(where, true);
        host.fault(`the graphics card was lost: ${message}`);
        failed = new OrionExit(1);
      });
    }
  }

  const bytes = (at, n) => new Uint8Array(host.memory.buffer, at >>> 0, n);
  const text = (at, n) => new TextDecoder().decode(bytes(at, n));
  const answer = (said, at, room) => {
    const whole = new TextEncoder().encode(said).subarray(0, room);
    bytes(at, whole.length).set(whole);
    return whole.length;
  };
  const read = async (id, at, n) => {
    const items = await card.read(id, n);
    bytes(at, items.length).set(items);
  };

  // The browser reads a picture for the program, which stands still meanwhile. 0 where it cannot.
  const readJpg = async (at, n, to, width, height) => {
    const decoder = new ImageDecoder({ data: bytes(at, n).slice(), type: 'image/jpeg', colorSpaceConversion: 'none' });
    let image = null;
    try {
      ({ image } = await decoder.decode());
      if (image.visibleRect.width !== width || image.visibleRect.height !== height) return 0;
      const pixels = new Uint8Array(width * height * 4);
      await image.copyTo(pixels, { format: 'RGBA', layout: [{ offset: 0, stride: width * 4 }] });
      bytes(to, pixels.length).set(pixels);
      return 1;
    } catch {
      return 0;
    } finally {
      if (image) image.close();
      decoder.close();
    }
  };
  if (waits && canWait && typeof ImageDecoder !== 'undefined') host.env.host_jpg = new WebAssembly.Suspending((...given) => (hasPicture ? 0 : readJpg(...given)));

  if (hasBeside && canWait) {
    host.env.host_beside = new WebAssembly.Suspending(async (at, n, to, size) => {
      const path = text(at, n);
      if (!host.beside.now(path, bytes(to, size))) {
        await host.beside.fetched(path);
        host.beside.now(path, bytes(to, size));
      }
    });
  }

  const screen = {
    window_open: (at, n) => { open = true; document.title = text(at, n); page.open(program.held); return 1; },
    window_keep_mouse: (on) => page.keep(!!on),
    window_mouse_is_kept: () => (page.locked() ? 1 : 0),
    window_fill: (on) => page.fill(!!on),
    window_title: (at, n) => { document.title = text(at, n); },
    window_width: () => canvas.width,
    window_height: () => canvas.height,
    window_scale: page.scale,
    window_most: (a_second) => { most = a_second; },
    window_ease: (a_second) => { eased = a_second; },
    window_rests: () => (eased > 0 && (most <= 0 || eased < most) ? 1 : 0),
    // A picture that is drawn in the middle of long work is seen, and what is done to it heard. A page that is not looked at gets no pictures,
    // and goes on all the same.
    window_rest: canWait ? new WebAssembly.Suspending(async (ms) => {
      if (ms < 0) return card.seen();
      if (ms) return new Promise((done) => { setTimeout(() => done(1), ms); });
      if (!isShown) {
        isShown = true;
        card.goesOn();
        program.seen?.();
      }
      const since = performance.now();
      // Only for as long as the browser has something of its own to do: what it shows it takes when the screen is ready for it.
      await new Promise((done) => {
        const { port1, port2 } = new MessageChannel();
        port1.onmessage = () => { port1.close(); done(); };
        port2.postMessage(0);
      });
      page.pads();
      page.fit();
      page.begin();
      card.rested();
      orionMeter.lent = (orionMeter.lent || 0) + performance.now() - since;
      return 1;
    }) : () => 0,
    window_run: () => { card?.turns(); soon(turn); },
    window_close: () => { open = false; left = true; page.close(); },
    event_next: () => page.next(),
    event_key: () => page.now.key,
    event_x: () => page.now.x,
    event_y: () => page.now.y,
    event_text_bytes: () => new TextEncoder().encode(page.now.text).length,
    window_copy: (at, n) => page.copy(text(at, n)),
    // Only a page on the net, and one that can't reach this one. A press must have come just before, or the browser says no.
    window_visit: (at, n) => {
      const address = text(at, n);
      if (!address.startsWith('https://') || navigator.userActivation?.isActive === false) return 0;
      globalThis.open(address, '_blank', 'noopener,noreferrer');
      return 1;
    },
    window_field: page.field,
    window_writes: (yes) => page.writes(yes),
    pads_fresh: () => (page.padTalk.fresh() ? 1 : 0),
    pads_read: (at) => page.padTalk.read(new Float64Array(host.memory.buffer, at >>> 0, 80)),
    pads_by: () => page.padTalk.by(),
    pads_ask: () => page.padTalk.ask(),
    pads_ms: () => performance.now(),
    pads_turns: (on) => page.padTalk.turns(!!on),
    pad_far: (index) => (page.padTalk.report(index)?.far ? 1 : 0),
    pad_report: (index, at, room) => {
      const said = page.padTalk.report(index)?.report?.subarray(0, room);
      if (said) bytes(at, said.length).set(said);
      return said ? said.length : 0;
    },
    pad_write: (index, at, loose, n) => page.padTalk.write(index, bytes(at, n).slice(), bytes(loose, n).slice()),
    pad_shake: (index, deep, fine, left, right) => page.padTalk.shake(index, deep, fine, left, right),
    phone_shake: (strength, ms) => page.padTalk.phone(strength, ms),
    event_text: (at, room) => answer(page.now.text, at, room),
    card_open: (withWindow, width, height) => { if (card) card.open(withWindow, width, height); return card ? 1 : 0; },
    card_says: (at, room) => answer(says, at, room),
    card_name: (at, room) => answer(card.name(), at, room),
    // As `gpu_told` in gpu_vulkan.c, but only the card's own times are told, and those are 0 where the browser does not
    // say them: the rest is 0, for not known. The clock goes for as long as somebody asks.
    card_told: (at, room) => {
      const { clock } = card, meter = orionMeter;
      clock.on = true;
      if (!meter.open) clock.every = 1;
      clearTimeout(card.asked);
      card.asked = setTimeout(() => { clock.on = meter.open; clock.every = 8; }, 1000);
      const n = (x) => x.toFixed(2);
      return answer([0, 0, 0, 0, 0, 0, 0, clock.whole, 0, 0].map(n).join('\n') + '\n'
        + [...clock.parts].map(([name, took]) => `part ${n(took)} ${name}\n`).join('')
        + (clock.splitting ? [...clock.looks].map(([name, it]) => `look ${n(it.took)} ${n(it.times)} ${Math.round(it.triangles)} 0 0 ${name}\n`).join('') : ''), at, room);
    },
    // How long the card worked on the last picture that was measured, one in eight, in thousandths of a millisecond.
    card_took: () => {
      card.clock.on = true;
      return Math.round(card.clock.last * 1000);
    },
    // Shows the meter (1) or hides it (0), lets a picture be without it (2), and says whether it is seen. A page without one gets it below the button of a menu.
    card_meter: (wanted) => {
      if (wanted === 1 && !orionMeter.box) orionMeter.show(card, 64, meterAsks);
      if (wanted === 2) {
        orionMeter.covered = 2;
        orionMeter.shade();
        return 0;
      }
      if (wanted >= 0 && orionMeter.box) orionMeter.see(wanted > 0);
      return orionMeter.box && orionMeter.seen ? 1 : 0;
    },
    // For as long as somebody asks, what each look takes by itself is measured too.
    card_split: () => {
      card.clock.splitting = true;
      clearTimeout(card.askedLooks);
      card.askedLooks = setTimeout(() => { card.clock.splitting = false; card.clock.looks.clear(); }, 1000);
    },
    card_close: () => card.close(),
    card_begin: (width, height) => card.begin(width, height),
    card_show: () => card.show(),
    card_lend: (at, n) => card.lend(bytes(at, n)),
    card_buffer: (at, n) => card.buffer(bytes(at, n)),
    card_room: (n) => card.room(n),
    card_share: (whole, from, bytes) => card.share(whole, from, bytes),
    card_buffer_set: (id, at, n) => card.bufferSet(id, bytes(at, n)),
    card_buffer_part: (id, from, at, n) => card.bufferPart(id, from, bytes(at, n)),
    card_crate: (id, number, from, n) => card.bufferPart(id, from, host.crates.get(number).subarray(from, from + n)),
    card_read: canWait ? new WebAssembly.Suspending(read) : (id, at, n) => {
      const items = card.readNow(id, n);
      if (items) return bytes(at, items.length).set(items);
      // A photo that comes out empty is no reason to end a game. Numbers that are wrong are.
      if (card.isPicture(id)) {
        if (!card.saidEmpty) write('orion: this browser hides what is painted, so a picture read back here is empty\n', false);
        card.saidEmpty = true;
        return bytes(at, n).fill(0);
      }
      write('orion: this browser cannot wait for the graphics card, so what is on it cannot be read back here\n', true);
      throw new OrionExit(1);
    },
    card_picture: (width, height, at) => {
      const id = card.picture(width, height, at ? bytes(at, width * height * 4) : null);
      if (typeof id !== 'string') return id;
      says = id;
      return 0;
    },
    card_light_picture: (width, height) => {
      const id = card.lightPicture(width, height);
      if (typeof id !== 'string') return id;
      says = id;
      return 0;
    },
    card_depth_picture: (width, height) => {
      const id = card.depthPicture(width, height);
      if (typeof id !== 'string') return id;
      says = id;
      return 0;
    },
    card_smooth: (id) => card.smooth(id),
    card_takes: (format) => card.takes(format),
    card_peak: () => card.peak(),
    card_layers: (format, width, height, layers, levels) => {
      const id = card.layers(format, width, height, layers, levels);
      if (typeof id !== 'string') return id;
      says = id;
      return 0;
    },
    card_layers_fill: (...what) => card.layersFill(...what),
    card_picture_part: (to, x, y, from, fromX, fromY, width, height) => card.picturePart(to, x, y, from, fromX, fromY, width, height),
    // Only the first picture waits half way, and only for what it is about to use. After it the page may call into the program, and what
    // is new is waited for between two pictures. No promise, and the program is not stopped.
    card_ready: canWait ? new WebAssembly.Suspending((id) => {
      if (hasPicture) return undefined;
      const since = performance.now(), one = card.readyFor(id);
      if (!one && !card.resting()) return undefined;
      return Promise.resolve(one).then(card.rest).then(() => { waited += performance.now() - since; });
    }) : () => {},
    card_picture_size: (id) => card.pictureSize(id),
    card_look: (a, n, b, m, how) => card.look(text(a, n), text(b, m), how),
    card_work: (a, n) => card.work(text(a, n)),
    card_give: (slot, id, n) => card.give(slot, id, n),
    card_clear: (r, g, b, a, once) => card.clear(r, g, b, a, once),
    card_target: (id) => card.target(id),
    card_fresh: () => card.fresh(),
    card_made: (id) => card.made(id),
    card_coming: (id) => card.coming(id),
    card_may_rest: () => card.mayRest(),
    card_step_aside: () => card.stepAside(),
    card_step_back: () => card.stepBack(),
    card_part: (x, y, width, height) => card.part(x, y, width, height),
    card_draw: (look, corners, items) => card.draw(look, corners, items),
    card_draw_counted: (look, counted) => card.drawCounted(look, counted),
    card_run: (work, turns) => card.run(work, turns, canWait && !hasPicture),
    card_run_counted: (work, counted) => card.runCounted(work, counted),
    card_forget: (id, again) => card.forget(id, again),
    card_filtering: (most) => card.filtering(most),
    card_there: (id) => card.there(id),
  };

  const call = async (name) => {
    if (!waits || !canWait) return guarded[name]();
    const before = exports.__stack_pointer.value;
    try {
      return await WebAssembly.promising(exports[name])();
    } catch (e) {
      throw host.ended(e, exports, before);
    }
  };
  const firstPicture = new Promise((done) => {
    pictured = () => {
      if (hasBeside && !pictureCame) {
        pictureCame = true;
        const all = new Uint8Array(exports.memory.buffer), from = exports.orion_beside_paths() >>> 0;
        host.beside.all(new TextDecoder().decode(all.subarray(from, all.indexOf(0, from))).split('\n'));
      }
      hasPicture = true;
      done();
    };
  });
  // Turns a second at most, as the player chose and while little happens, or 0, and when the next is due.
  let most = 0, eased = 0, next = 0;
  const turn = async () => {
    if (!open || failed) {
      pictured();
      return page.close();
    }
    // Also when no picture is made this time, so that a short press is not missed.
    page.pads();
    if (card && card.late()) {
      // Whichever comes first: a card that is lost is never done.
      let begun = false;
      const once = () => { if (!begun) { begun = true; turn(); } };
      card.whenDone(once);
      return soon(once);
    }
    const since = performance.now();
    const each = 1000 / Math.min(most || Infinity, eased || Infinity);
    if (each > 0) {
      // A screen's next picture comes at its own time, so one that is all but due is taken.
      if (since < next - 2) return soon(turn);
      next = Math.max(next, since - each) + each;
    }
    page.fit();
    page.begin();
    try {
      await call('orion_screen_turn');
      orionMeter.turn(performance.now() - since);
      orionSends.pictured(card, canvas);
    } catch (e) {
      page.close();
      open = false;
      pictured();
      program.stopped?.(e);
      if (program.ended) return program.ended(e);
      if (!(e instanceof OrionExit)) throw e;
      return;
    }
    pictured();
    if (card) await card.shadersReady();
    if (program.turned) program.turned();
    if (open) soon(turn);
  };

  // Ends what the page hears of files, or one that began anew would get none.
  const hears = new AbortController();
  const program = {
    canvas,
    host,
    held: [],   // the keys that are down already
    lost: null, // what to do when the card is taken away, once the program goes on
    drop: () => {
      open = false;
      hears.abort();
      page.close();
      host.close();
      if (card) card.close();
    },
    start: async (first) => {
      const instance = await WebAssembly.instantiate(module, { env: host.env, screen });
      exports = instance.exports;
      guarded = host.start(instance);
      // For a page where the runtime is there first and the program is put beside it (docs/learn/run.js).
      program.joins?.(exports);
      const wants = (name) => WebAssembly.Module.imports(module).some((i) => i.name === name);
      // A large saved game is there from the first picture.
      if (wants('host_save_size')) await host.ready;
      // A page that never asks for files is let be, and on a canvas that is in no document nothing can be dropped.
      const root = canvas.ownerDocument?.defaultView;
      if (root && wants('host_given_size')) {
        root.addEventListener('dragover', (e) => { if ([...e.dataTransfer.types].includes('Files')) e.preventDefault(); }, { signal: hears.signal });
        root.addEventListener('drop', (e) => {
          if (e.defaultPrevented || !e.dataTransfer.files.length) return;
          e.preventDefault();
          host.give(e.dataTransfer).catch((why) => write(`orion: what was dropped cannot be read: ${why}\n`, false));
        }, { signal: hears.signal });
      }
      if (live) live.begun(program);
      meterAsks = (name) => {
        if (!exports[name]) return '';
        const all = new Uint8Array(exports.memory.buffer), from = exports[name]() >>> 0;
        return new TextDecoder().decode(all.subarray(from, all.indexOf(0, from)));
      };
      if (canvas.dataset.meter !== undefined) orionMeter.show(card, parseFloat(canvas.dataset.meter) || 10, meterAsks);
      const code = await call('main');
      // Something is seen already, so the first picture of the game itself waits for nothing either.
      if (isShown) hasPicture = true;
      if (open && first) first(guarded, host.give);
      if (open) await firstPicture;
      if (card) globalThis.orionStill = (wide) => orionSends.still(wide);
      if (card && canvas.dataset.meter !== undefined) orionSends.begin(orionMeter, guarded);
      return { exports: guarded, code, give: host.give, waited };
    },
  };
  if (live) {
    Object.assign(program, {
      host,
      keys: () => [...page.held],
      turned: null,
      ended: null,
      is_going: () => open && !failed,
      stop: () => { open = false; page.close(); },
      go_on: () => {
        if (card) card.again();
        failed = null;
        open = true;
        page.open(program.keys());
        turn();
      },
      again: (wasm, version) => screenProgram(canvas, wasm, write, carrier, version),
    });
  }
  return program;
}

if (typeof module !== 'undefined') module.exports = { orionScreen, orionLoading, passClock };
