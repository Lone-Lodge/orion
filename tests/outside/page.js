// node page.js reach.wasm orion_host.js <chat> <web> <site>: plays reach.or as a web page does.
const fs = require('fs'), path = require('path');
const [, , wasm, hostFile, ...ports] = process.argv;
const { orionHost } = require(path.resolve(hostFile));
// A phone that shares, as far as the program can see.
Object.defineProperty(globalThis, 'navigator', { configurable: true, value: { canShare: () => true, share: async ({ files, text }) => console.log(`the phone got ${files[0].name} ${files[0].size} ${text}`) } });
const host = orionHost((text) => process.stdout.write(text));
WebAssembly.instantiate(fs.readFileSync(wasm), { env: host.env }).then(({ instance }) => {
  const page = host.start(instance);
  page.main();
  page.begin(...ports.map(BigInt));
  const begun = Date.now();
  setInterval(() => {
    page.turn();
    if (!page.played_enough(BigInt(Date.now() - begun))) return;
    page.finish();
    process.exit(0);
  }, 5);
});
