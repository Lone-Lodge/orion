// Opens pages in Playwright's WebKit on a Mac, which is Safari's own and draws with Metal, and prints what they say.
// Real Safari finds no graphics card on GitHub's Macs. The page gets runtime/*.js as they are now.
//   node see.js seconds name=folder...
const { createServer } = require('http');
const { readFileSync, existsSync } = require('fs');
const { webkit } = require('playwright');
const { execFileSync } = require('child_process');
const { join } = require('path');

const [, , seconds, ...pages] = process.argv;
// Goes first in the page: tells what the browser has, and all that goes wrong.
const listens = () => {
  const from = performance.now(), told = [], count = { sync: 0, async: 0, syncMs: 0, sent: 0, pictures: 0, modules: 0 };
  let changed = true;
  const say = (...what) => { changed = true; told.push(`${((performance.now() - from) / 1000).toFixed(1)} ${what.join(' ')}`); };
  const was = { log: console.log };
  const short = (e) => String(e?.message || e).slice(0, 600);
  setInterval(() => { if (!changed && !document.hidden) say('counts', JSON.stringify(count), document.getElementById('said')?.textContent.slice(0, 600) || ''); for (const one of told.splice(0)) was.log.call(console, `TOLD ${one}`); changed = false; }, 2500);
  addEventListener('error', (e) => say('ERROR', short(e.error || e.message)));
  addEventListener('unhandledrejection', (e) => say('REJECTED', short(e.reason)));
  for (const kind of ['warn', 'error', 'log']) { console[kind] = (...what) => say(kind, what.map(short).join(' ')); }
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
    const name = ask.url.split('?')[0], file = join(folder, name === '/' ? 'index.html' : name);
    if (!existsSync(file)) { give.writeHead(404); return give.end(); }
    let body = readFileSync(file);
    if (name === '/') {
      body = body.toString().replace(/<script data-from="(orion_\w+\.js)">[^]*?<\/script>/g, (all, from) => `<script>${readFileSync(join(__dirname, '../../runtime', from))}</script>`);
      body = body.replace('<head>', () => `<head><script>(${listens})()</script>`);
    }
    give.writeHead(200, { 'content-type': file.endsWith('.wasm') ? 'application/wasm' : file.endsWith('.js') ? 'text/javascript' : 'text/html', 'cache-control': 'no-store' });
    give.end(body);
  });
  await new Promise((done) => { server.listen(8123, done); });
  for (const page of pages) {
    const [name, at] = page.split('=');
    folder = at;
    console.log(`==== ${name}`);
    const browser = await webkit.launch({ headless: process.env.SHOWN !== '1' });
    const seen = await browser.newPage({ viewport: { width: 820, height: 1180 }, deviceScaleFactor: 2, hasTouch: true });
    // As on iPadOS 26, which cannot stand and wait for the card.
    if (process.env.CANNOT_WAIT) await seen.addInitScript(() => { delete WebAssembly.Suspending; delete WebAssembly.promising; });
    let shown = 0, wrong = 0;
    const hear = (text) => {
      console.log(text);
      shown = Number(text.match(/ counts .*"pictures":(\d+)/)?.[1] ?? shown);
      if (/^([\d.]+ )?(ERROR|REJECTED|ADAPTER|DEVICE|CARD|LOST|SHADER|PIPELINE|PAGE|CRASH) /.test(text)) wrong++;
    };
    seen.on('console', (one) => hear(one.text().replace('TOLD ', '')));
    seen.on('pageerror', (e) => hear(`PAGE ${e.message}`));
    seen.on('crash', () => hear('CRASH of the page'));
    await seen.goto(`http://localhost:8123/?${name}`).catch((e) => console.log(e.message));
    await new Promise((done) => { setTimeout(done, seconds * 1000); });
    await seen.screenshot({ path: `${name}.png`, timeout: 20000 }).catch((e) => console.log(`no picture: ${e.message}`));
    if (existsSync(`${name}.png`)) {
      execFileSync('sips', ['-Z', '520', '-s', 'format', 'jpeg', '-s', 'formatOptions', '55', `${name}.png`, '--out', `${name}.jpg`]);
      for (const part of readFileSync(`${name}.jpg`).toString('base64').match(/.{1,8000}/g)) console.log(`PICTURE ${name} ${part}`);
    }
    const said = await seen.evaluate(() => document.getElementById('said')?.textContent || '').catch(() => '');
    if (said) console.log(said);
    const good = shown > 100 && !wrong && !/FAIL|orion: /.test(said);
    console.log(`${good ? 'ok' : 'FAIL'} ${name} shows pictures (${shown}) and nothing goes wrong (${wrong})`);
    if (!good) process.exitCode = 1;
    await browser.close();
  }
  server.close();
  process.exit();
})();
