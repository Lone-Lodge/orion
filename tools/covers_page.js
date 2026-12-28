// What a page has run, told to ORION_COVERS=<file> as a program does it. tools/covers.sh puts this before
// the gates that play a page in node, and there `orbit web` builds pages that tell (ORION_COVERS_PAGES).
'use strict';
const fs = require('fs');

const told = new Set();
function telling(imports) {
  let memory = null;
  if (!imports || !imports.env || imports.env.host_covers) return () => {};
  imports.env.host_covers = (at) => {
    const bytes = new Uint8Array(memory().buffer);
    let end = at;
    while (bytes[end]) end++;
    const place = Buffer.from(bytes.slice(at, end)).toString();
    if (told.has(place)) return;
    told.add(place);
    fs.appendFileSync(process.env.ORION_COVERS, place + '\n');
  };
  return (instance) => { memory = () => instance.exports.memory || imports.env.memory; };
}

if (process.env.ORION_COVERS) {
  const { Instance, instantiate } = WebAssembly;
  WebAssembly.instantiate = async (given, imports) => {
    const ready = telling(imports);
    const made = await instantiate(given, imports);
    ready(made.instance || made);
    return made;
  };
  WebAssembly.Instance = new Proxy(Instance, {
    construct(kind, [module, imports]) {
      const ready = telling(imports);
      const made = new kind(module, imports);
      ready(made);
      return made;
    },
  });
}
