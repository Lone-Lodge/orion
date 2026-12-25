// What `orbit package` puts first in a page that has its files inside it: `fetch` finds them
// there, and the rest where it always did. KEPT is their names and what is in them.
{
  const kept = KEPT;
  const outside = self.fetch.bind(self), here = new URL('.', location.href).href;
  self.fetch = async (what, how) => {
    const asked = new URL(what.url ?? what, location.href).href, name = decodeURI(asked.slice(here.length));
    if (!asked.startsWith(here) || !Object.hasOwn(kept, name)) return outside(what, how);
    const packed = Uint8Array.from(atob(kept[name]), (c) => c.charCodeAt(0));
    const plain = new Blob([packed]).stream().pipeThrough(new DecompressionStream('deflate'));
    return new Response(plain, { headers: name.endsWith('.wasm') ? { 'content-type': 'application/wasm' } : {} });
  };
  // Opened as a file it has nobody to keep it, and needs nobody.
  if (location.protocol.startsWith('http')) navigator.serviceWorker?.register('keeper.js').catch(() => {});
}
