// node page.js sums.wasm orion_host.js early|late: runs the program with its large file beside it, that the
// page has fetched before it is used, or not. tools/project_test.sh runs it.
const fs = require('fs'), path = require('path'), { pathToFileURL, fileURLToPath } = require('url');
const [, , wasm, hostFile, when] = process.argv;
const { orionHost } = require(path.resolve(hostFile));
let fetches = 0, stops = 0;
globalThis.fetch = async (url) => { fetches++; const file = fs.readFileSync(fileURLToPath(url)); return { ok: true, arrayBuffer: async () => new Uint8Array(file).buffer }; };
globalThis.XMLHttpRequest = class {
  open(_how, url) { this.url = url; }
  overrideMimeType() {}
  send() { stops++; this.status = 200; this.responseText = fs.readFileSync(fileURLToPath(this.url), 'latin1'); }
};
(async () => {
  const host = orionHost((text) => process.stdout.write(text), undefined, 0, pathToFileURL(path.resolve(wasm)).href);
  const { instance } = await WebAssembly.instantiate(fs.readFileSync(wasm), { env: host.env });
  const page = host.start(instance), all = new Uint8Array(instance.exports.memory.buffer), from = page.orion_beside_paths();
  const paths = new TextDecoder().decode(all.subarray(from, all.indexOf(0, from))).split('\n');
  if (when === 'early') await host.beside.all(paths);
  page.main();
  // One that the program has is not fetched again.
  await host.beside.all(paths);
  console.log(`${paths.length} file, ${fetches} fetched, ${stops} waited for`);
})();
