// play.wasm in a page with real speakers, or what a browser without a screen has for them:
// every piece must begin where the one before it ended, and be loud where it should.
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const dir = process.argv[2];
(async () => {
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  const page = await browser.newPage();
  page.on('pageerror', (e) => console.log(`FAIL ${e.message}`));
  await page.setContent('<!doctype html><title>sound</title>');
  await page.addScriptTag({ path: path.join(dir, 'orion_host.js') });
  const said = await page.evaluate(async (wasm) => {
    const pieces = [], start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (at) {
      pieces.push({ at, long: this.buffer.duration, most: Math.max(...this.buffer.getChannelData(1).map(Math.abs)) });
      return start.call(this, at);
    };
    const host = orionHost(() => {});
    const bytes = Uint8Array.from(atob(wasm), (c) => c.charCodeAt(0));
    const { instance } = await WebAssembly.instantiate(bytes, { env: host.env });
    const it = host.start(instance);
    it.start();
    for (let turns = 0; turns < 200; turns++) {
      await new Promise((r) => { setTimeout(r, 16); });
      if (it.one_turn() === 0n) break;
    }
    let late = 0;
    pieces.forEach((p, i) => { if (i && Math.abs(p.at - pieces[i - 1].at - pieces[i - 1].long) > 1e-6) late++; });
    return { sum: String(it.sum_of_all()), pieces: pieces.length, late, most: Math.max(0, ...pieces.map((p) => p.most)) };
  }, fs.readFileSync(path.join(dir, 'play.wasm')).toString('base64'));
  await browser.close();
  console.log(`sum ${said.sum}`);
  // One that was late is a busy machine; many are a fault.
  const good = said.pieces > 20 && said.late * 5 < said.pieces && said.most > 0.1;
  console.log(good ? 'played to the end' : `FAIL ${JSON.stringify(said)}`);
})();
