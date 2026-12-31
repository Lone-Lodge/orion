// Opens a folder that `orbit web` has filled, with index.html in it, in a browser with a card made of
// software, and gives the page a database like an artifact's.
const { chromium } = require('playwright');
const { createServer } = require('http');
const { readFileSync, existsSync } = require('fs');
const { join } = require('path');

const says = (what, good, more = '') => { console.log(`${good ? 'ok' : 'FAIL'} ${what}${good ? '' : ` ${more}`}`); if (!good) process.exitCode = 1; };

async function inPage(folder, viewport, tests) {
  const server = createServer((ask, give) => {
    const file = join(folder, ask.url === '/' ? 'index.html' : ask.url.split('?')[0]);
    if (!existsSync(file)) { give.writeHead(404); return give.end(); }
    give.writeHead(200, { 'content-type': file.endsWith('.wasm') ? 'application/wasm' : file.endsWith('.js') ? 'text/javascript' : 'text/html' });
    give.end(readFileSync(file));
  });
  await new Promise((done) => { server.listen(0, done); });
  // Without a window most Chromiums do not give back what the card painted. With IN_WINDOW there is one, and OpenGL lays it there.
  const how = process.env.IN_WINDOW ? ['--use-gl=angle', '--use-angle=gl', '--ignore-gpu-blocklist'] : ['--use-webgpu-adapter=swiftshader', '--use-angle=vulkan', '--enable-features=Vulkan,DefaultANGLEVulkan,VulkanFromANGLE'];
  const browser = await chromium.launch({ channel: 'chromium', headless: !process.env.IN_WINDOW, args: ['--no-sandbox', '--enable-unsafe-webgpu', ...how] });
  try {
    const page = await browser.newPage({ viewport, hasTouch: !!process.env.FINGERS });
    page.on('pageerror', (e) => says('nothing goes wrong', false, e.message));
    // As Safari on an iPad before iPadOS 27, where a program cannot stand and wait for the card.
    if (process.env.CANNOT_WAIT) await page.addInitScript(() => { delete WebAssembly.Suspending; delete WebAssembly.promising; delete globalThis.ImageDecoder; });
    // As the database of an artifact, but in the page.
    await page.addInitScript(() => {
      const held = globalThis.held = {}, hears = {};
      const snap = (path) => ({ exists: path in held, data: () => held[path] });
      const db = { doc: (path) => ({
        set: async (what) => { held[path] = JSON.parse(JSON.stringify(what)); hears[path]?.(snap(path)); },
        onSnapshot: (tell) => { hears[path] = tell; tell(snap(path)); },
      }) };
      globalThis.claude = { use: async (name) => (name === 'db' ? db : null) };
      globalThis.write = (path, what) => db.doc(path).set(what);
    });
    await page.goto(`http://localhost:${server.address().port}/`);
    const find = (start, test) => page.waitForFunction(([from, need]) => Object.entries(held).find(([path, it]) => path.startsWith(from) && (!need || it[need]))?.[1], [start, test], { timeout: 90000 }).then((it) => it.jsonValue());
    await tests(page, find);
  } finally {
    await browser.close();
    server.close();
  }
}

module.exports = { says, inPage };
