// node page.js meet.wasm orion_host.js ws://127.0.0.1:4200 5: plays as a web page does for
// so many seconds, and then on until there is a step to lay beside the host's, and prints
// what it came to. tools/wire_test.sh runs it.
const fs = require('fs'), path = require('path');
const [, , wasm, hostFile, address, seconds] = process.argv;
const { orionHost } = require(path.resolve(hostFile));
globalThis.location = { protocol: 'http:', host: address.replace('ws://', '') };
const host = orionHost((text) => process.stdout.write(text));
WebAssembly.instantiate(fs.readFileSync(wasm), { env: host.env }).then(({ instance }) => {
  const page = host.start(instance);
  page.main();
  page.join_page();
  const begun = performance.now();
  let last = begun;
  const said = () => {
    const at = Number(page.said()), bytes = new Uint8Array(instance.exports.memory.buffer);
    return new TextDecoder().decode(bytes.subarray(at, bytes.indexOf(0, at)));
  };
  setInterval(() => {
    const now = performance.now();
    if (now - begun > 40000 || (now - begun > seconds * 1000 && /\d+:\d+/.test(said()))) {
      console.log(said());
      process.exit(0);
    }
    const ms = Math.floor(now - last);
    last += ms;
    page.turn(BigInt(ms));
  }, 8);
});
