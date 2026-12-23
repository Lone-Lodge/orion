// Run one .wasm built by `orbit web` and print JSON: {actual} is what main
// answered or the code it exited with, {trap} why it stopped. A process of its
// own, so a program that never ends can be stopped from outside.
const fs = require('fs');
const { orionHost, OrionExit } = require('../runtime/orion_host.js');
const host = orionHost(() => {});
let said;
try {
  const { exports } = new WebAssembly.Instance(new WebAssembly.Module(fs.readFileSync(process.argv[2])), { env: host.env });
  host.memory = exports.memory;
  said = { actual: exports.main() };
} catch (e) {
  said = e instanceof OrionExit ? { actual: e.code } : { trap: String(e.message).slice(0, 80) };
}
process.stdout.write(JSON.stringify(said));
