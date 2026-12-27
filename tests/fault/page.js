// node page.js fall.wasm orion_host.js <kind>: the game stops in a page, and what is left is
// told by the page that is opened after it.
const fs = require('fs'), path = require('path');
const [, , wasm, hostFile, kind] = process.argv;
const { orionHost } = require(path.resolve(hostFile));
const kept = {};
const store = new Proxy(kept, { get: (all, name) => ({ getItem: (key) => all[key] ?? null, setItem: (key, text) => { all[key] = text; }, removeItem: (key) => { delete all[key]; } })[name] });
Object.defineProperty(globalThis, 'localStorage', { configurable: true, value: store });
// A busy machine is slow to write a whole game down, and does it seldomer then. Here no time goes.
Object.defineProperty(globalThis, 'performance', { configurable: true, value: { now: () => 0 } });
const open = async () => {
  const host = orionHost((text) => process.stdout.write(text));
  const { instance } = await WebAssembly.instantiate(fs.readFileSync(wasm), { env: host.env });
  const page = host.start(instance);
  page.main();
  return page;
};
(async () => {
  try { (await open()).play_fall(BigInt(kind)); } catch (e) { console.log(`ended ${e.code}`); }
  (await open()).tell_left();
})();
