// node page.js folder: opens held.html with a pad that is made up here, first as a browser
// tells it by itself and then as one that was picked in the browser's own box (WebHID).
const fs = require('fs'), http = require('http'), path = require('path');
const { chromium } = require('playwright');
const folder = process.argv[2], KINDS = { '.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm' };
const server = http.createServer((ask, answer) => {
  const file = path.join(folder, path.basename(ask.url));
  if (!KINDS[path.extname(file)] || !fs.existsSync(file)) return answer.writeHead(404).end();
  answer.writeHead(200, { 'content-type': KINDS[path.extname(file)] }).end(fs.readFileSync(file));
});
let wrong = 0;
const is = (what, got, wanted) => {
  if (JSON.stringify(got) === JSON.stringify(wanted)) return console.log(`ok   ${what}`);
  console.log(`FAIL ${what}: ${JSON.stringify(got)} and not ${JSON.stringify(wanted)}`);
  wrong = 1;
};
server.listen(0, '127.0.0.1', async () => {
  const browser = await chromium.launch({ channel: 'chromium', args: ['--no-sandbox'] });
  const page = await (await browser.newContext({ viewport: { width: 320, height: 200 }, hasTouch: true })).newPage();
  page.on('pageerror', (e) => { console.log(`FAIL ${e.message}`); wrong = 1; });
  await page.addInitScript(() => {
    const motors = { effects: ['dual-rumble', 'trigger-rumble'], playEffect: async (kind, how) => { it.felt.push([kind, how.strongMagnitude, how.weakMagnitude, how.leftTrigger, how.rightTrigger]); }, reset: async () => { it.felt.push('still'); } };
    const pad = { id: 'DualSense Wireless Controller (STANDARD GAMEPAD Vendor: 054c Product: 0ce6)', index: 0, mapping: 'standard', axes: [0, 0, 0, 0], vibrationActuator: motors, buttons: Array.from({ length: 18 }, () => ({ pressed: false, value: 0 })) };
    const device = Object.assign(new EventTarget(), { vendorId: 0x054c, productId: 0x0ce6, opened: false, open: async () => { device.opened = true; }, sendReport: async (id, bytes) => { it.told.push([id, ...bytes]); } });
    const hid = Object.assign(new EventTarget(), { getDevices: async () => [], requestDevice: async () => { it.asked = true; return [device]; } });
    const it = globalThis.it = { pad, device, felt: [], told: [], phone: [], asked: false };
    it.press = (i, on) => { pad.buttons[i] = { pressed: on, value: +on }; };
    it.says = (bytes) => { const e = new Event('inputreport'); Object.assign(e, { reportId: 1, data: new DataView(new Uint8Array(bytes).buffer) }); device.dispatchEvent(e); };
    Object.defineProperty(navigator, 'getGamepads', { value: () => [pad, null] });
    Object.defineProperty(navigator, 'hid', { value: hid });
    Object.defineProperty(navigator, 'vibrate', { value: (how) => { it.phone.push(how); return true; } });
  });
  await page.goto(`http://127.0.0.1:${server.address().port}/held.html`);
  const wait = (ms = 80) => page.waitForTimeout(ms);
  const tap = async (i) => { await page.evaluate((n) => it.press(n, true), i); await wait(); await page.evaluate((n) => it.press(n, false), i); await wait(); };
  await page.waitForFunction(() => document.querySelector('canvas') && document.activeElement === document.querySelector('canvas'));
  await wait(200);
  await page.evaluate(() => { it.press(7, true); });
  await tap(0);
  const near = (list) => list.map((f) => (Array.isArray(f) ? f.map((v) => (typeof v === 'number' ? Math.round(v * 100) / 100 : v)) : f));
  is('it shakes, also in the trigger', near(await page.evaluate(() => it.felt))[0], ['trigger-rumble', 0.5, 0.25, 0, 1]);
  await wait(200);
  is('and is still again', (await page.evaluate(() => it.felt)).at(-1), 'still');
  await page.touchscreen.tap(50, 50);
  await wait();
  is('a finger: the telephone shakes', await page.evaluate(() => it.phone.flat().filter((n) => n > 0)[0]), 100);
  await tap(1);
  await page.mouse.click(10, 10);   // the browser's box needs a press
  await tap(10);
  is('the box was asked for', await page.evaluate(() => it.asked), true);
  // A finger on the touch pad, battery 7, and turned to the right and up.
  await page.evaluate(async () => {
    const r = new Array(63).fill(0);
    r[0] = r[1] = r[2] = r[3] = 128; r[5] = 255; r[7] = 0x48; r[8] = 8;
    r[32] = 3; r[33] = 100; r[36] = 0x80; r[52] = 7;
    r[15] = 0xE8; r[16] = 3; r[17] = 0x30; r[18] = 0xF8;   // 1000 and -2000
    for (let i = 0; i < 6; i++) { it.says(r); await new Promise((done) => setTimeout(done, 15)); }
  });
  await tap(1);
  await page.evaluate(() => { it.told.length = 0; });
  await tap(0);
  const told = await page.evaluate(() => it.told[0]);
  is('the light and the trigger are told', told && [told[0], ...told.slice(45, 48), ...told.slice(11, 15)], [2, 255, 127, 0, 0x25, 8 | 32, 0, 7]);
  await tap(17);
  await tap(9);
  const said = await page.evaluate(() => document.getElementById('said').textContent);
  console.log(said);
  is('by itself', /dualsense can shake shake_triggers, down east r2, r2 10, fingers 0, battery none/.test(said), true);
  is('when it was picked', /dualsense can shake shake_triggers glow lamps push_back touch turn, down east r2, r2 10, fingers 1, battery some\(0\.75/.test(said), true);
  is('turned', /turned right up/.test(said), true);
  is('its touch pad', /touch pad/.test(said), true);
  is('ended', /held: done/.test(said), true);
  await browser.close();
  server.close();
  if (!wrong) console.log('pads, page: ok');
  process.exitCode = wrong;
});
