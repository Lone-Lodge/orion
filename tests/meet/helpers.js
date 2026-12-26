// Stands in for everybody outside: a finder (STUN) and a notice board (MQTT, by TCP and by
// WebSocket). Says which ports it took, and at its end what the board got to see.
// `node helpers.js <address>`
const net = require('net'), dgram = require('dgram'), http = require('http'), crypto = require('crypto');
const at = process.argv[2] || '127.0.0.1', listeners = new Set(), seen = [];

const packet = (kind, body) => Buffer.concat([Buffer.from(body.length < 128 ? [kind, body.length] : [kind, body.length % 128 + 128, body.length >> 7]), body]);
function guest(send, end) {
  let came = Buffer.alloc(0);
  const it = { topic: null, send };
  listeners.add(it);
  return {
    gone: () => listeners.delete(it),
    hear(more) {
      came = Buffer.concat([came, more]);
      for (;;) {
        let size = 0, i = 1;
        for (; ; i++) {
          if (i >= came.length) return;
          size += (came[i] & 127) << (7 * (i - 1));
          if (came[i] < 128) break;
        }
        if (came.length < ++i + size) return;
        const kind = came[0], body = came.subarray(i, i + size);
        came = came.subarray(i + size);
        if (kind === 0x10) {
          if (body.subarray(0, 8).toString('latin1') !== '\0\x04MQTT\x04\x02') return end();
          send(packet(0x20, Buffer.from([0, 0])));
        } else if (kind === 0x82) {
          const n = body.readUInt16BE(2);
          if (body.length !== 5 + n) return end();
          it.topic = body.subarray(4, 4 + n).toString();
          send(packet(0x90, Buffer.from([body[0], body[1], 0])));
        } else if (kind === 0x30) {
          const topic = body.subarray(2, 2 + body.readUInt16BE(0)).toString();
          seen.push(body.toString('latin1'));
          for (const other of listeners) if (other.topic === topic) other.send(packet(0x30, body));
        } else if (kind === 0xc0) send(packet(0xd0, Buffer.alloc(0)));
        else return end();
      }
    },
  };
}
const tcp = net.createServer((socket) => {
  const it = guest((bytes) => socket.write(bytes), () => socket.destroy());
  socket.on('data', it.hear).on('close', it.gone).on('error', it.gone);
});
const web = http.createServer();
web.on('upgrade', (ask, socket) => {
  const key = crypto.createHash('sha1').update(`${ask.headers['sec-websocket-key']}258EAFA5-E914-47DA-95CA-C5AB0DC85B11`).digest('base64');
  if (ask.headers['sec-websocket-protocol'] !== 'mqtt') return socket.destroy();
  socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Protocol: mqtt\r\nSec-WebSocket-Accept: ${key}\r\n\r\n`);
  const it = guest((bytes) => {
    const n = bytes.length;
    socket.write(Buffer.concat([Buffer.from(n < 126 ? [130, n] : [130, 126, n >> 8, n & 255]), bytes]));
  }, () => socket.destroy());
  let came = Buffer.alloc(0);
  socket.on('data', (more) => {
    came = Buffer.concat([came, more]);
    for (;;) {
      if (came.length < 2) return;
      let n = came[1] & 127, head = 2;
      if (n === 126) { if (came.length < 4) return; n = came.readUInt16BE(2); head = 4; }
      if (came.length < head + 4 + n) return;
      const mask = came.subarray(head, head + 4), body = Buffer.from(came.subarray(head + 4, head + 4 + n)).map((b, i) => b ^ mask[i % 4]);
      const kind = came[0] & 15;
      came = came.subarray(head + 4 + n);
      if (kind === 8) return socket.destroy();
      if (kind === 2) it.hear(body);
    }
  }).on('close', it.gone).on('error', it.gone);
});
const finder = dgram.createSocket('udp4');
finder.on('message', (ask, from) => {
  if (ask.length < 20 || ask.readUInt32BE(4) !== 0x2112a442) return;
  const ip = from.address.split('.').map(Number), out = Buffer.alloc(32);
  ask.copy(out, 0, 0, 20);
  out.writeUInt16BE(0x0101, 0);
  out.writeUInt16BE(12, 2);
  out.writeUInt32BE(0x00200008, 20);
  out.writeUInt16BE(1, 24);
  out.writeUInt16BE(from.port ^ 0x2112, 26);
  [0x21, 0x12, 0xa4, 0x42].forEach((x, i) => { out[28 + i] = ip[i] ^ x; });
  finder.send(out, from.port, from.address);
});
finder.bind(0, at, () => tcp.listen(0, at, () => web.listen(0, at, () => console.log(`${at}:${finder.address().port}:${tcp.address().port}:${web.address().port}`))));
process.on('SIGTERM', () => {
  // Nobody's address is to be read there, only a locked note.
  const open = seen.filter((one) => /\d+\.\d+\.\d+\.\d+|come|here|candidate/.test(one)).length;
  console.log(`${seen.length} notes, ${open} that can be read`);
  process.exit(0);
});
