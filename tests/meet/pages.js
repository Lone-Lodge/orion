// Two web pages meet with a code and play in one world, each a page of its own in a real
// browser. `node pages.js <folder> <help>`; tools/meet_test.sh runs it where there is Playwright.
const fs = require('fs'), http = require('http'), path = require('path');
const { chromium } = require('playwright');
const [, , folder, help] = process.argv;
const inPage = async () => {
  const host = orionHost((text) => console.log(text));
  const { instance } = await WebAssembly.instantiateStreaming(fetch('play.wasm'), { env: host.env });
  const program = host.start(instance);
  const type = (text) => { for (const byte of new TextEncoder().encode(text)) program.type_in(BigInt(byte)); };
  const ask = (what) => { const at = Number(program.ask(BigInt(what))), all = new Uint8Array(instance.exports.memory.buffer); return new TextDecoder().decode(all.subarray(at, all.indexOf(0, at))); };
  globalThis.play = {
    begin(help, code) {
      type(`${help}\n${code}`);
      program.begin();
      let last = performance.now();
      this.turns = setInterval(() => { const ms = Math.floor(performance.now() - last); last += ms; program.turn(BigInt(ms)); }, 8);
    },
    reply(text) { type(text); program.reply(); }, ask,
  };
};
const waited = async (page, what) => {
  for (let i = 0; i < 100; i++) { const said = await page.evaluate((n) => play.ask(n), what); if (said) return said; await page.waitForTimeout(100); }
  throw new Error(`nothing came: ${await page.evaluate(() => play.ask(2))}`);
};
const kinds = { '.js': 'text/javascript', '.wasm': 'application/wasm' };
const server = http.createServer((ask, answer) => {
  const name = path.basename(ask.url);
  if (!kinds[path.extname(name)]) return answer.writeHead(200, { 'content-type': 'text/html' }).end('<!doctype html><script src="orion_host.js"></script>');
  answer.writeHead(200, { 'content-type': kinds[path.extname(name)] }).end(fs.readFileSync(path.join(folder, name)));
}).listen(0, '127.0.0.1', async () => {
  const browser = await chromium.launch();
  let wrong = 0;
  try {
    const [a, b] = await Promise.all([0, 1].map(async () => {
      const page = await (await browser.newContext()).newPage();
      page.on('console', (it) => console.log(`  page: ${it.text()}`)).on('pageerror', (e) => { console.log(`  page: ${e}`); wrong = 1; });
      await page.goto(`http://127.0.0.1:${server.address().port}/`);
      await page.evaluate(inPage);
      return page;
    }));
    await a.evaluate((help) => play.begin(help, ''), help);
    const code = await waited(a, 0);
    await b.evaluate(([help, code]) => play.begin(help, code), [help, code]);
    if (code.length > 20) await a.evaluate((reply) => play.reply(reply), await waited(b, 1));
    await b.waitForTimeout(6000);
    const [x, y] = await Promise.all([a, b].map((page) => page.evaluate(() => play.ask(2))));
    const marks = (said) => new Map(said.match(/\d+:\d+/g)?.map((one) => one.split(':')));
    const both = [...marks(x)].filter(([step]) => marks(y).has(step));
    if (!both.length || both.some(([step, mark]) => marks(y).get(step) !== mark) || !/strayed 0, linked/.test(y)) wrong = 1;
    console.log(`${wrong ? 'FAIL' : 'ok'}  code of ${code.length} letters\n  ${x}\n  ${y}`);
  } catch (e) { console.log(`FAIL  ${e.message}`); wrong = 1; }
  await browser.close();
  server.close();
  process.exit(wrong);
});
