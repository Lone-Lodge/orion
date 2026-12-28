// The part of "Learn" that works beside the page, so that the page never stands still: it
// compiles, and runs what has no picture. learn.js makes it of orion_host.js, ll_to_wasm.js,
// run.js and this, in one text, since a page may only start a worker that it has written itself.
/* global newOrion, hasPicture, orionHost, OrionExit */
let given = {}, orion = null;

onmessage = ({ data }) => {
  if (data.give) {
    for (const [name, it] of Object.entries(data.give)) given[name] = it instanceof ArrayBuffer ? new WebAssembly.Module(it) : it;
    orion = newOrion({ ...given, orbs: given.orbs || {}, orionHost, OrionExit });
    return;
  }
  const since = performance.now();
  try {
    let made = data.made;
    if (!made) {
      const { ll, said } = orion.compile(data.source, data.beside);
      if (!ll) return postMessage({ id: data.id, said });
      made = orion.make(ll);
    }
    const ms = performance.now() - since;
    if (hasPicture(made)) return postMessage({ id: data.id, made, ms });
    postMessage({ id: data.id, begun: true, ms });
    let out = '', shown = 0;
    const code = orion.run(made, (text) => {
      if (out.length < 100000) out += text;
      if (performance.now() - shown > 100) { shown = performance.now(); postMessage({ id: data.id, begun: true, out, ms }); }
    });
    postMessage({ id: data.id, out, code, ms });
  } catch (why) {
    postMessage({ id: data.id, said: String(why.message || why) });
  }
};
