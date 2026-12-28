// Opens pages in Safari on a Mac and on an iPad that Xcode pretends to be, and prints what they say.
//   node see.js mac|<id of the iPad> seconds name=folder...
const { createServer } = require('http');
const { readFileSync, existsSync, writeFileSync } = require('fs');
const { execFileSync } = require('child_process');
const { join } = require('path');

const [, , where, seconds, ...pages] = process.argv;
// Goes first in the page: tells what the browser has, and all that goes wrong.
const listens = () => {
  const from = performance.now(), told = [], count = { sync: 0, async: 0, syncMs: 0, sent: 0, pictures: 0, modules: 0 };
  let changed = true;
  const say = (...what) => { changed = true; told.push(`${((performance.now() - from) / 1000).toFixed(1)} ${what.join(' ')}`); };
  const short = (e) => String(e?.message || e).slice(0, 600);
  setInterval(() => { if (!changed && !document.hidden) say('counts', JSON.stringify(count), document.getElementById('said')?.textContent.slice(0, 600) || ''); fetch('/told', { method: 'POST', body: told.splice(0).join('\n') }).catch(() => {}); changed = false; }, 2500);
  addEventListener('error', (e) => say('ERROR', short(e.error || e.message)));
  addEventListener('unhandledrejection', (e) => say('REJECTED', short(e.reason)));
  for (const kind of ['warn', 'error', 'log']) { const was = console[kind]; console[kind] = (...what) => { say(kind, what.map(short).join(' ')); was.apply(console, what); }; }
  say(navigator.userAgent);
  say('waits', 'Suspending' in WebAssembly, 'pictures', typeof ImageDecoder, 'webgpu', !!navigator.gpu, 'secure', isSecureContext, 'touch', navigator.maxTouchPoints);
  if (!navigator.gpu) return;
  const ask = GPU.prototype.requestAdapter;
  GPU.prototype.requestAdapter = async function (...given) {
    const it = await ask.apply(this, given).catch((e) => { say('ADAPTER', short(e)); throw e; });
    if (!it) { say('no adapter'); return it; }
    const limits = {};
    for (const name in it.limits) limits[name] = it.limits[name];
    say('card', it.info?.vendor, it.info?.architecture, 'features', [...it.features].join(' '), JSON.stringify(limits));
    return it;
  };
  const device = GPUAdapter.prototype.requestDevice;
  GPUAdapter.prototype.requestDevice = async function (...given) {
    const it = await device.apply(this, given).catch((e) => { say('DEVICE', short(e)); throw e; });
    it.addEventListener('uncapturederror', (e) => say('CARD', short(e.error)));
    it.lost.then((e) => say('LOST', e.reason, e.message));
    return it;
  };
  const card = GPUDevice.prototype, shader = card.createShaderModule;
  card.createShaderModule = function (plan) {
    count.modules++;
    const it = shader.call(this, plan);
    it.getCompilationInfo().then(({ messages }) => { for (const m of messages) if (m.type === 'error') say('SHADER', plan.code.split('\n')[0], m.lineNum, m.message.slice(0, 300), '|', plan.code.split('\n')[m.lineNum - 1]?.slice(0, 200)); }, (e) => say('info', short(e)));
    return it;
  };
  for (const name of ['createRenderPipeline', 'createComputePipeline']) {
    const now = card[name], later = card[`${name}Async`];
    card[name] = function (plan) { count.sync++; const since = performance.now(), it = now.call(this, plan); count.syncMs += Math.round(performance.now() - since); return it; };
    card[`${name}Async`] = function (plan) { count.async++; const it = later.call(this, plan); it.catch((e) => say('PIPELINE', plan.label, short(e))); return it; };
  }
  const submit = GPUQueue.prototype.submit;
  GPUQueue.prototype.submit = function (...given) { count.sent++; return submit.apply(this, given); };
  const shown = GPUCanvasContext.prototype.getCurrentTexture;
  GPUCanvasContext.prototype.getCurrentTexture = function () { count.pictures++; return shown.call(this); };
};

(async () => {
  let folder = '';
  const server = createServer((ask, give) => {
    if (ask.method === 'POST') {
      let text = '';
      ask.on('data', (part) => { text += part; }).on('end', () => { if (text) console.log(text); give.end(); });
      return;
    }
    const name = ask.url.split('?')[0], file = join(folder, name === '/' ? 'index.html' : name);
    if (!existsSync(file)) { give.writeHead(404); return give.end(); }
    let body = readFileSync(file);
    if (name === '/') body = body.toString().replace(/<head>/, `<head><script>(${listens})()</script>`);
    give.writeHead(200, { 'content-type': file.endsWith('.wasm') ? 'application/wasm' : file.endsWith('.js') ? 'text/javascript' : 'text/html', 'cache-control': 'no-store' });
    give.end(body);
  });
  await new Promise((done) => { server.listen(8123, done); });
  for (const page of pages) {
    const [name, at] = page.split('=');
    folder = at;
    console.log(`==== ${name} on ${where}`);
    const url = `http://localhost:8123/?${name}`;
    if (where === 'mac') execFileSync('open', ['-a', 'Safari', url]);
    else execFileSync('xcrun', ['simctl', 'openurl', where, url]);
    await new Promise((done) => { setTimeout(done, seconds * 1000); });
    try {
      if (where === 'mac') execFileSync('screencapture', ['-x', `${name}-mac.png`]);
      else execFileSync('xcrun', ['simctl', 'io', where, 'screenshot', `${name}-ipad.png`]);
    } catch (e) { console.log(`no picture: ${e.message}`); }
  }
  server.close();
  process.exit(0);
})();
