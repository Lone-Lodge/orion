// Stands in for Twitch, TikFinity, Discord and a maker's own address, so that nothing in
// tools/outside_test.sh leaves this computer. It says what was asked of it, a row each, and
// `ports a b c` first: chat over TCP, everything over WebSocket, and HTTP.
const net = require('net'), http = require('http'), crypto = require('crypto'), fs = require('fs'), path = require('path');
const say = (...words) => fs.writeSync(1, `${words.join(' ')}\n`);

// The rows are those of dev.twitch.tv/docs/irc/tags.
const chat = [
  '@badges=broadcaster/1;color=#0D4200;display-name=Ronni;mod=0 :ronni!ronni@ronni.tmi.twitch.tv PRIVMSG #lodge :!storm now',
  '@badges=bits/1000;bits=100;display-name=ronni;mod=0 :ronni!ronni@ronni.tmi.twitch.tv PRIVMSG #lodge :cheer100',
  '@badges=;display-name=TestChannel;msg-id=raid;msg-param-viewerCount=15 :tmi.twitch.tv USERNOTICE #lodge',
];
let visits = 0;
const twitch = (send, end, mark) => {
  const visit = ++visits;
  let rest = '';
  return (text) => {
    const rows = (rest + text).split('\r\n');
    rest = rows.pop();
    for (const row of rows) {
      say('twitch', row.replace(/justinfan\d+/, 'justinfan'));
      if (!row.startsWith('JOIN')) continue;
      send('@emote-only=0;room-id=1 :tmi.twitch.tv ROOMSTATE #lodge\r\nPING :tmi.twitch.tv\r\n');
      if (visit === 1) { setTimeout(end, 100); continue; }   // the first time the line is lost
      // A row can come in two halves, and over TCP in the middle of a letter.
      const all = Buffer.from(`${chat.join('\r\n')}\r\n@display-name=Åsa :asa!a@a PRIVMSG #lodge :räksmörgås\r\n`);
      const cut = all.indexOf(Buffer.from(mark)) + 1;
      send(all.subarray(0, cut));
      setTimeout(() => send(all.subarray(cut)), 50);
    }
  };
};
const tcp = net.createServer((line) => {
  line.on('error', () => {});
  line.on('data', twitch((words) => line.write(words), () => line.destroy(), 'ö'));
});

const frame = (kind, bytes, last = true) => {
  const head = bytes.length < 126 ? [bytes.length] : [126, bytes.length >> 8, bytes.length & 255];
  return Buffer.concat([Buffer.from([(last ? 128 : 0) + kind, ...head]), bytes]);
};
const event = (name, data) => Buffer.from(JSON.stringify({ event: name, data }));
const web = net.createServer((line) => {
  let came = Buffer.alloc(0), said = null, open = false;
  line.on('error', () => {});
  line.on('data', (more) => {
    came = Buffer.concat([came, more]);
    if (!open) {
      const end = came.indexOf('\r\n\r\n');
      if (end < 0) return;
      const asked = came.subarray(0, end).toString(), key = /sec-websocket-key: (.*)/i.exec(asked)[1].trim();
      came = came.subarray(end + 4);
      open = true;
      line.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${crypto.createHash('sha1').update(`${key}258EAFA5-E914-47DA-95CA-C5AB0DC85B11`).digest('base64')}\r\n\r\n`);
      if (asked.startsWith('GET /chat')) said = twitch((words) => line.write(frame(1, Buffer.from(words))), () => line.destroy(), 'm');
      else {
        const long = event('chat', { comment: 'rain', nickname: 'Bo', uniqueId: 'bo1', more: 'x'.repeat(500) });
        line.write(Buffer.concat([frame(9, Buffer.from('there?')), frame(1, long.subarray(0, 200), false), frame(0, long.subarray(200))]));
        const gift = { uniqueId: 'cilla', giftName: 'Rose', giftType: 1, diamondCount: 1 };
        line.write(Buffer.concat([frame(1, event('gift', { ...gift, repeatCount: 2, repeatEnd: false })), frame(1, event('gift', { ...gift, repeatCount: 3, repeatEnd: true })), frame(1, event('roomUser', { viewerCount: 9 }))]));
        said = (words) => say('tiktok', words);
      }
    }
    while (came.length >= 6) {
      const small = came[1] & 127, head = small === 126 ? 4 : 2, size = small === 126 ? came.readUInt16BE(2) : small;
      if (!(came[1] & 128)) { say('a frame was not masked'); return line.destroy(); }
      if (came.length < head + 4 + size) break;
      const mask = came.subarray(head, head + 4), bytes = Buffer.from(came.subarray(head + 4, head + 4 + size).map((b, i) => b ^ mask[i % 4]));
      if ((came[0] & 15) === 8) return line.end();
      said(((came[0] & 15) === 10 ? 'pong ' : '') + bytes);
      came = came.subarray(head + 4 + size);
    }
  });
});

const site = http.createServer((asked, answer) => {
  const parts = [];
  asked.on('data', (more) => parts.push(more));
  asked.on('end', () => {
    const body = Buffer.concat(parts), headers = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*' };
    if (asked.method === 'OPTIONS') { answer.writeHead(204, headers); return answer.end(); }
    const type = (asked.headers['content-type'] || 'none').split(';')[0];
    if (type === 'multipart/form-data') {
      const edge = asked.headers['content-type'].split('boundary=')[1], text = body.toString('latin1'), pieces = text.split(`--${edge}`);
      say('http', asked.method, asked.url, type, pieces.length, pieces[1].split('\r\n\r\n')[1].trim(), crypto.createHash('md5').update(Buffer.from(pieces[2].split('\r\n\r\n').slice(1).join('\r\n\r\n').slice(0, -2), 'latin1')).digest('hex'));
    } else say('http', asked.method, asked.url, type, asked.headers['x-own'] || '-', body.length > 300 ? `${body.length} bytes` : body);
    // Slow, so that a game that waits for it stands still for longer than a busy machine makes it.
    setTimeout(() => {
      answer.writeHead(asked.url === '/no' ? 404 : 200, headers);
      answer.end(asked.url === '/no' ? 'not here' : 'taken\nin');
    }, 1500);
  });
});

// The Discord on this computer: a pipe on Windows, a socket in a folder elsewhere.
const discord = net.createServer((line) => {
  const send = (kind, it) => { const text = Buffer.from(JSON.stringify(it)), head = Buffer.alloc(8); head.writeUInt32LE(kind); head.writeUInt32LE(text.length, 4); line.write(Buffer.concat([head, text])); };
  let came = Buffer.alloc(0);
  line.on('error', () => {});
  line.on('data', (more) => {
    came = Buffer.concat([came, more]);
    while (came.length >= 8 && came.length >= 8 + came.readUInt32LE(4)) {
      const size = came.readUInt32LE(4), it = JSON.parse(came.subarray(8, 8 + size));
      if (it.args) it.args.pid = it.args.pid > 0 ? 'pid' : 'no pid';
      if (it.args?.activity.party) it.args.activity.party.id = 'party';
      delete it.nonce;
      say('discord', came.readUInt32LE(0), JSON.stringify(it));
      if (came.readUInt32LE(0) === 0) send(1, { cmd: 'DISPATCH', evt: 'READY', data: { v: 1 } });
      came = came.subarray(8 + size);
    }
  });
});
const [, , pipes] = process.argv, name = `a-discord-${process.pid}`;
discord.listen(process.platform === 'win32' ? `\\\\.\\pipe\\${name}-0` : path.join(pipes, `${name}-0`), () =>
  tcp.listen(0, '127.0.0.1', () => web.listen(0, '127.0.0.1', () => site.listen(0, '127.0.0.1', () =>
    say('ports', tcp.address().port, web.address().port, site.address().port, name)))));
setTimeout(() => process.exit(0), 60000);
