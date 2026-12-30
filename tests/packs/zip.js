// Packs files as any program may do it, for the stand-ins of places that mods come from: zip({ path: words }).
const zlib = require('zlib');
const table = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n >>> 0; });
const crcOf = (b) => { let c = 0xffffffff; for (const x of b) c = table[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; };
function zip(all) {
  const parts = [], list = []; let at = 0;
  for (const [path, words] of Object.entries(all)) {
    const name = Buffer.from(path), body = Buffer.from(words), packed = zlib.deflateRawSync(body), h = Buffer.alloc(26);
    h.writeUInt16LE(20, 0); h.writeUInt16LE(8, 4); h.writeUInt32LE(crcOf(body), 10); h.writeUInt32LE(packed.length, 14); h.writeUInt32LE(body.length, 18); h.writeUInt16LE(name.length, 22);
    const tail = Buffer.alloc(14); tail.writeUInt32LE(at, 10);
    parts.push(Buffer.from('PK\x03\x04', 'latin1'), h, name, packed);
    list.push(Buffer.from('PK\x01\x02\x14\x00', 'latin1'), h, tail, name);
    at += 30 + name.length + packed.length;
  }
  const l = Buffer.concat(list), end = Buffer.alloc(22);
  end.write('PK\x05\x06', 'latin1'); end.writeUInt16LE(Object.keys(all).length, 8); end.writeUInt16LE(Object.keys(all).length, 10); end.writeUInt32LE(l.length, 12); end.writeUInt32LE(at, 16);
  return Buffer.concat([...parts, l, end]);
}
module.exports = zip;
