// The meter's numbers reach a page's database by themselves, and what is asked there is answered.
//   node sends.js folder        (a folder that `orbit web` has filled, with index.html in it)
const { chromium } = require('playwright');
const { createServer } = require('http');
const { readFileSync, existsSync } = require('fs');
const { join } = require('path');
const folder = process.argv[2], says = (what, good, more = '') => { console.log(`${good ? 'ok' : 'FAIL'} ${what}${good ? '' : ` ${more}`}`); if (!good) process.exitCode = 1; };

(async () => {
  const server = createServer((ask, give) => {
    const file = join(folder, ask.url === '/' ? 'index.html' : ask.url.split('?')[0]);
    if (!existsSync(file)) { give.writeHead(404); return give.end(); }
    give.writeHead(200, { 'content-type': file.endsWith('.wasm') ? 'application/wasm' : file.endsWith('.js') ? 'text/javascript' : 'text/html' });
    give.end(readFileSync(file));
  });
  await new Promise((done) => { server.listen(0, done); });
  const browser = await chromium.launch({ channel: 'chromium', args: ['--no-sandbox', '--enable-unsafe-webgpu', '--use-webgpu-adapter=swiftshader', '--use-angle=vulkan', '--enable-features=Vulkan,DefaultANGLEVulkan,VulkanFromANGLE'] });
  try {
    const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
    page.on('pageerror', (e) => says('nothing goes wrong', false, e.message));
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
    const told = await find('numbers/', 'rows');
    const [row] = told.rows;
    says('numbers come by themselves', row?.pictures > 0 && row.program > 0 && row.drawn[0] > 0 && told.card && told.browser, JSON.stringify(told).slice(0, 400));
    const spread = await page.evaluate(() => {
      const clock = passClock({ features: new Set() });
      for (const ms of [9, 2, 3, 2, 50]) clock.add([{ name: 'paint', where: ' 64x64', all: new Set(['paint']) }], [0n, BigInt(ms * 1e6)]);
      return clock.spread();
    });
    says('another program on the card does not hide what a pass takes', JSON.stringify(spread['paint 64x64']) === '[2,3,5]', JSON.stringify(spread));
    await page.evaluate(() => orionMeter.send('mark', { times: [1, 2] }));
    says('a page can add what it found', JSON.parse((await find('own/mark-')).text).times[1] === 2);
    await page.evaluate(() => write('asks/now', { seq: 7, list: [{ what: 'watch', seconds: 2 }, { what: 'picture', wide: 160 }, { what: 'dance' }, { what: 'record', seconds: 4 }] }));
    const answer = await find('answers/7-', 'done'), [watched, seen, odd, recorded] = JSON.parse(answer.text);
    says('an ask is answered', watched.rows.length === 1 && watched.rows[0].pictures > 0, answer.text.slice(0, 300));
    const lit = await page.evaluate(async (from) => {
      const image = new Image();
      image.src = from;
      await image.decode();
      const to = document.createElement('canvas').getContext('2d');
      to.drawImage(image, 0, 0);
      return { wide: image.width, kinds: new Set(new Uint32Array(to.getImageData(0, 0, image.width, image.height).data.buffer)).size };
    }, seen.picture);
    says('a picture of the canvas comes with something on it', lit.wide === 160 && lit.kinds > 20, JSON.stringify(lit));
    says('an ask nobody knows is said to be so', /dance/.test(odd.fault), JSON.stringify(odd));
    says('what the program measures can be asked for', / seconds, \d+ pictures/.test(recorded.text), JSON.stringify(recorded));
    if (process.env.KEEP) require('fs').writeFileSync(process.env.KEEP, JSON.stringify({ told, answer }));
  } finally {
    await browser.close();
    server.close();
  }
})().catch((e) => says('it goes on to the end', false, e.message));
