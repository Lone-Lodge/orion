// node page.js folder name: opens name.html in Chromium, moves the mouse and writes in it,
// and prints what the program says. tools/screen_test.sh runs it.
const fs = require('fs'), http = require('http'), path = require('path');
const { chromium } = require('playwright');
const [, , folder, name] = process.argv;
const KINDS = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
const server = http.createServer((ask, answer) => {
  const file = path.join(folder, path.basename(ask.url));
  if (!KINDS[path.extname(file)] || !fs.existsSync(file)) return answer.writeHead(404).end();
  answer.writeHead(200, { 'content-type': KINDS[path.extname(file)] }).end(fs.readFileSync(file));
});
server.listen(0, '127.0.0.1', async () => {
  // A card made of software, so that it is the same everywhere.
  const browser = await chromium.launch({
    channel: 'chromium',
    args: ['--no-sandbox', '--enable-unsafe-webgpu', '--use-webgpu-adapter=swiftshader', '--use-angle=vulkan', '--enable-features=Vulkan,DefaultANGLEVulkan,VulkanFromANGLE'],
  });
  const page = await browser.newPage({ viewport: { width: 320, height: 200 } });
  page.on('pageerror', (e) => console.log(`FAIL ${e.message}`));
  await page.goto(`http://127.0.0.1:${server.address().port}/${name}.html`);
  const said = () => page.evaluate(() => document.getElementById('said').textContent);
  const until = Date.now() + 170000;
  while (Date.now() < until && !(await said())) await page.waitForTimeout(50);
  await page.mouse.move(100, 50);
  await page.mouse.down();
  await page.waitForTimeout(100);
  await page.mouse.up();
  await page.keyboard.press('a');
  await page.mouse.wheel(0, -100);
  while (Date.now() < until && !/seen:|can grow|render: drawn|vfx: flown|cloth: hung|water: drawn|SKIP/.test(await said())) await page.waitForTimeout(50);
  console.log(await said());
  await browser.close();
  server.close();
});
