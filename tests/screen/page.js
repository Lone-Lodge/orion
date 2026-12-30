// node page.js folder name last: opens name.html in Chromium, moves the mouse and writes in it,
// and prints what the program says, up to its `last` words. tools/screen_test.sh runs it.
const fs = require('fs'), http = require('http'), path = require('path');
const { chromium } = require('playwright');
const [, , folder, name, last] = process.argv;
const KINDS = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.jpg': 'image/jpeg', '.list': 'application/octet-stream' };
const server = http.createServer((ask, answer) => {
  // What `embed beside` names lies in a folder of its own.
  const file = path.join(folder, ask.url.startsWith('/beside/') ? 'beside' : '', path.basename(ask.url));
  if (!KINDS[path.extname(file)] || !fs.existsSync(file)) return answer.writeHead(404).end();
  let what = fs.readFileSync(file);
  // The page may call into the program as soon as it has its answer.
  if (path.extname(file) === '.html') what = String(what).replace('.catch(', '.then(() => { globalThis.answered = true; globalThis.halfWay += globalThis.inPicture; }).catch(');
  answer.writeHead(200, { 'content-type': KINDS[path.extname(file)] }).end(what);
});
server.listen(0, '127.0.0.1', async () => {
  // A card made of software, so that it is the same everywhere.
  const browser = await chromium.launch({
    channel: 'chromium',
    args: ['--no-sandbox', '--enable-unsafe-webgpu', '--use-webgpu-adapter=swiftshader', '--use-angle=vulkan', '--enable-features=Vulkan,DefaultANGLEVulkan,VulkanFromANGLE'],
  });
  const context = await browser.newContext({ viewport: { width: 320, height: 200 }, hasTouch: true, permissions: ['clipboard-read', 'clipboard-write'] });
  const page = await context.newPage();
  page.on('pageerror', (e) => console.log(`FAIL ${e.message}`));
  // What a worker does not manage the program does itself, which only looks slow.
  page.on('console', (said) => { if (said.text().startsWith('orion: a worker gave up')) console.log(`FAIL ${said.text()}`); });
  // A shader made at once holds up all of the browser; those made side by side do not.
  // A program that shows no window has nothing to draw meanwhile, so its looks for smooth edges may be.
  await page.addInitScript(() => {
    globalThis.visits = [];
    globalThis.open = (address, _to, how) => { globalThis.visits.push(`${address} ${how}`); return null; };
    globalThis.madeAtOnce = 0;
    let turns = false;
    const soon = globalThis.requestAnimationFrame;
    globalThis.requestAnimationFrame = function (then) { turns = true; return soon.call(this, then); };
    for (const how of ['createRenderPipeline', 'createComputePipeline']) {
      const make = GPUDevice.prototype[how];
      GPUDevice.prototype[how] = function (plan) { if (turns || !(plan.multisample?.count > 1)) globalThis.madeAtOnce++; return make.call(this, plan); };
    }
    // One made for both sorts of pictures costs twice, and is seldom used on both.
    const beforehand = GPUDevice.prototype.createRenderPipelineAsync, once = new Map();
    Object.assign(globalThis, { madeTwice: 0, looks: once });
    GPUDevice.prototype.createRenderPipelineAsync = function (plan) {
      // One that only tells how deep it is colours nothing.
      if (!plan.fragment?.targets.length) return beforehand.call(this, plan);
      const { module, targets: [{ format }] } = plan.fragment;
      if (once.has(module) && once.get(module) !== format) globalThis.madeTwice++;
      once.set(module, format);
      return beforehand.call(this, plan);
    };
  });
  await page.addInitScript(() => {
    globalThis.shaders = [];
    const make = GPUDevice.prototype.createShaderModule;
    GPUDevice.prototype.createShaderModule = function (plan) { globalThis.shaders.push(plan.code); return make.call(this, plan); };
  });
  // A driver that takes no shader called `never ...`, as a telephone's may.
  if (name === 'refused') await page.addInitScript(() => {
    for (const how of ['createRenderPipelineAsync', 'createComputePipelineAsync']) {
      const make = GPUDevice.prototype[how];
      GPUDevice.prototype[how] = function (plan) {
        return plan.label.startsWith('never') ? Promise.reject(new GPUPipelineError('VK_ERROR_UNKNOWN', { reason: 'internal' })) : make.call(this, plan);
      };
    }
  });
  // Nor may the program stop half way through a picture once the page can call into it.
  await page.addInitScript(() => {
    Object.assign(globalThis, { inPicture: 0, halfWay: 0, answered: false });
    if (!('Suspending' in WebAssembly)) return;
    const { promising, Suspending } = WebAssembly;
    WebAssembly.promising = (what) => {
      const run = promising(what);
      return async () => {
        globalThis.inPicture = 1;
        try { return await run(); } finally { globalThis.inPicture = 0; }
      };
    };
    WebAssembly.Suspending = function (what) {
      return new Suspending((...given) => {
        const answer = what(...given);
        // What the program reads back from the card it has to wait for, and says so itself.
        if (answer instanceof Promise && globalThis.answered && what.name !== 'read') globalThis.halfWay++;
        return answer;
      });
    };
  });
  // A screen that shows light stronger than white.
  if (name === 'dazzle') await page.addInitScript(() => {
    const ask = globalThis.matchMedia.bind(globalThis);
    globalThis.matchMedia = (what) => (what.includes('dynamic-range') ? { matches: true } : ask(what));
  });
  await page.goto(`http://127.0.0.1:${server.address().port}/${name}.html`);
  const said = () => page.evaluate(() => document.getElementById('said').textContent);
  const until = Date.now() + 560000, isOver = (words) => words.includes(last) || /SKIP|^orion: /m.test(words);
  while (Date.now() < until && !(await said())) await page.waitForTimeout(50);
  if (name === 'window') {
    // All of the screen, and back.
    const fills = () => page.evaluate(() => !!document.fullscreenElement && document.querySelector('canvas').style.position === 'fixed');
    for (const wanted of [true, false]) {
      await page.keyboard.press('f');
      await page.waitForTimeout(400);
      if (await fills() !== wanted) console.log(`FAIL the page ${wanted ? 'does not fill' : 'still fills'} the screen`);
    }
    // The browser takes the card away, as from a telephone: the program begins anew.
    await page.waitForFunction(() => globalThis.answered);
    await page.evaluate(() => { globalThis.answered = false; });
    await (await browser.newBrowserCDPSession()).send('Browser.crashGpuProcess');
    while (Date.now() < until && (await said()).split('has a size').length < 3 && !/seen:/.test(await said())) await page.waitForTimeout(20);
    if ((await said()).split('has a size').length !== 3) console.log('FAIL the program did not begin anew when the card was lost');
    // A folder that is dropped comes with all it holds.
    const dropped = fs.mkdtempSync(path.join(require('os').tmpdir(), 'orion-')), hand = await context.newCDPSession(page);
    fs.mkdirSync(path.join(dropped, 'snow/in'), { recursive: true });
    fs.writeFileSync(path.join(dropped, 'snow/mod.config'), '');
    fs.writeFileSync(path.join(dropped, 'snow/in/a.txt'), 'a\nö');
    for (const type of ['dragEnter', 'dragOver', 'drop']) await hand.send('Input.dispatchDragEvent', { type, x: 100, y: 50, data: { items: [], files: [path.join(dropped, 'snow')], dragOperationsMask: 1 } });
    await page.waitForTimeout(600);
    if (!(await said()).includes('given: snow/in/a.txt 4, snow/mod.config 0')) console.log('FAIL a folder that is dropped does not come whole');
    fs.rmSync(dropped, { recursive: true });
    // Two fingers at once, of which the first is the mouse too, and a stick that is half pushed.
    await page.evaluate(() => {
      const canvas = document.querySelector('canvas');
      const touch = (what, pointerId, x) => canvas.dispatchEvent(new PointerEvent(what, { pointerId, pointerType: 'touch', isPrimary: pointerId === 7, clientX: x, clientY: 20, bubbles: true }));
      touch('pointerdown', 7, 20);
      touch('pointerdown', 9, 200);
      touch('pointermove', 9, 210);
      touch('pointerup', 7, 20);
      touch('pointerup', 9, 210);
      navigator.getGamepads = () => [{ mapping: 'standard', buttons: [], axes: [0.575, 0, 0, -1] }];
    });
    await page.waitForTimeout(100);
    await page.evaluate(() => { navigator.getGamepads = () => []; });
    await page.waitForTimeout(100);
  }
  await page.mouse.move(100, 50);
  await page.mouse.down();
  await page.waitForTimeout(100);
  await page.mouse.up();
  await page.keyboard.press('a');
  await page.mouse.wheel(0, -100);
  // The clipboard, and a field that is touched as on a telephone: its keyboard says no
  // keys, only what stands in the field.
  await page.keyboard.press('Control+v');
  await page.touchscreen.tap(20, 20);
  if (name === 'window') {
    await page.waitForTimeout(100);
    const kind = await page.evaluate(() => document.activeElement.tagName);
    if (kind !== 'INPUT') console.log(`FAIL a touched field brings up no keyboard (${kind})`);
    await page.keyboard.insertText('å');
    await page.evaluate(() => { const it = document.activeElement; it.value = it.value.slice(0, -1); it.dispatchEvent(new InputEvent('input')); });
    await page.touchscreen.tap(300, 180);
    await page.keyboard.press('z');
  }
  while (Date.now() < until && !isOver(await said())) await page.waitForTimeout(50);
  console.log(await said());
  const held = await page.evaluate(() => 'Suspending' in WebAssembly ? globalThis.madeAtOnce : 0);
  if (held) console.log(`FAIL ${held} shaders were made at once, and the browser stood still meanwhile`);
  const [twice, looks] = await page.evaluate(() => [globalThis.madeTwice, globalThis.looks.size]);
  if (name === 'render' && twice * 5 > looks) console.log(`FAIL ${twice} of ${looks} looks were made for both sorts of pictures: say \`onto\` where they are made`);
  if (await page.evaluate(() => globalThis.halfWay)) console.log('FAIL the page may call into the program while it stands half way through a picture');
  // The meter leaves out one function of a shader at a time, and what is left is to be a whole shader.
  if (name === 'render') {
    const broken = await page.evaluate(() => {
      const all = [...new Set(globalThis.shaders)].filter((text) => /^fn o\d/m.test(text)), calls = (text) => [...text.matchAll(/\b(o\d+)\(/g)].map((m) => m[1]);
      if (!all.length) return ['no shader'];
      return all.flatMap((text) => shaderHeavy(text, 99).filter((cut) => {
        const less = shaderWithout(text, cut);
        return !less || calls(less).some((own) => !less.includes(`fn ${own}(`));
      }).map((cut) => `${shaderName(text)} without ${cut}`));
    });
    if (broken.length) console.log(`FAIL ${broken.length} shaders break when a part is left out: ${broken.slice(0, 3).join(', ')}`);
  }
  if (name === 'window') {
    const visits = await page.evaluate(() => globalThis.visits);
    if (!visits.length || visits.some((it) => it !== 'https://a.test/mods?id=7 noopener,noreferrer')) console.log(`FAIL other pages opened: ${visits}`);
  }
  await browser.close();
  server.close();
});
