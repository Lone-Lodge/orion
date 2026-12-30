// A mod.io of its own on this computer, for tools/modio_test.sh. It writes what it is asked, and forgets all when it stops.
//   node stand_in.js          first line: "port <n>"
const http = require('http'), zip = require('../packs/zip.js');
const say = (...words) => console.log(...words);
const key = 'the-key', token = 'a.token';
const mods = new Map(), subscribed = new Set(), files = new Map();
let next = 100, codes = 0, lists = 0;

function put(id, name, bytes, virus = [1, 0]) {
  const file = ++next; files.set(file, bytes);
  mods.set(id, { id, status: 1, name, profile_url: `https://mod.io/g/glade/m/${id}`, file, virus, size: bytes.length });
}
put(1, 'Snow', zip({ 'Snow-main/mod.config': 'title = "Snow"', 'Snow-main/castles/Snow.castle': 'white' }));
put(2, 'Harm', zip({ 'mod.config': '', 'castles/harm': 'x' }), [1, 1]);
put(3, 'New', zip({ 'mod.config': '', 'castles/new': 'x' }), [0, 0]);
put(4, 'Out', zip({ 'mod.config': '', '../out.txt': 'x' }));
put(5, 'A & B', zip({ 'mod.config': '', 'castles/both': 'b' }));
for (const id of [1, 2, 3, 4]) subscribed.add(id);

// Fields of a form, by name; those with a file are { file, bytes }.
function fieldsOf(asked, body) {
  const type = asked.headers['content-type'] || '';
  if (type === 'application/x-www-form-urlencoded') return Object.fromEntries(new URLSearchParams(body.toString()));
  if (!type.startsWith('multipart/form-data')) return {};
  const out = {}, text = body.toString('latin1');
  for (const piece of text.split(`--${type.split('boundary=')[1]}`).slice(1, -1)) {
    const cut = piece.indexOf('\r\n\r\n'), head = piece.slice(0, cut), bytes = Buffer.from(piece.slice(cut + 4, -2), 'latin1');
    const name = /name="([^"]*)"/.exec(head)[1], file = /filename="([^"]*)"/.exec(head);
    if (file) out[name] = { file: file[1], bytes }; else out[name] = name in out ? `${out[name]}+${bytes}` : bytes.toString();
  }
  return out;
}
const server = http.createServer((asked, answer) => {
  const parts = [];
  asked.on('data', (more) => parts.push(more));
  asked.on('end', () => {
    const url = new URL(asked.url, 'http://x'), f = fieldsOf(asked, Buffer.concat(parts)), at = `${asked.method} ${url.pathname}`;
    const give = (status, it) => { answer.writeHead(status, { 'Content-Type': 'application/json' }); answer.end(it === undefined ? '' : JSON.stringify(it)); };
    const refuse = (status, message, errors) => give(status, { error: { code: status, error_ref: 1, message, errors } });
    const signed = asked.headers.authorization === `Bearer ${token}`;
    say(at, signed ? 'signed' : '-', JSON.stringify(f, (k, v) => (v && v.file ? `${v.file} ${v.bytes.length > 0}` : v)));
    if (url.pathname.startsWith('/file/')) {
      const bytes = files.get(+url.pathname.slice(6));
      // From another address, as the real one does.
      if (!url.searchParams.has('here')) { answer.writeHead(302, { Location: `${url.pathname}?here` }); return answer.end(); }
      answer.writeHead(200); return answer.end(bytes);
    }
    if (at === 'GET /v1/authenticate/terms') {
      if (url.searchParams.get('api_key') !== key) return refuse(401, 'No such key.');
      return give(200, { plaintext: 'You agree to the terms.', html: '', buttons: { agree: { text: 'I Agree' }, disagree: { text: 'No, Thanks' } }, links: { terms: { text: 'Terms of Use', url: 'https://mod.io/terms', required: true }, privacy: { text: 'Privacy Policy', url: 'https://mod.io/privacy', required: true } } });
    }
    if (at === 'POST /v1/oauth/emailrequest') return f.api_key === key && f.email === 'a+b@x.se' ? give(200, { code: 200, message: 'Sent.' }) : refuse(422, 'Validation Failed.', { email: 'It is no address.' });
    if (at === 'POST /v1/oauth/emailexchange') return f.security_code === 'AB12C' && ++codes ? give(200, { code: 200, access_token: token, date_expires: 2000000000 }) : refuse(401, 'The code is wrong.');
    if (at === 'GET /v1/games/7/mods') {
      const words = url.searchParams.get('_q') || '', data = [...mods.values()].filter((m) => m.name.includes(words));
      return give(200, { data: data.map((m) => ({ id: m.id, name: m.name, summary: `All of ${m.name}`, submitted_by: { username: 'Bo' } })) });
    }
    if (!signed) return refuse(401, 'Sign in.');
    if (at === 'POST /v1/oauth/logout') return give(200, { code: 200 });
    if (at === 'GET /v1/me/subscribed') {
      // One at a time, so that more than one page is asked for.
      const all = [...subscribed].map((id) => mods.get(id)), from = +url.searchParams.get('_offset');
      const data = all.slice(from, from + 1).map((m) => ({ id: m.id, status: m.status, name: m.name, profile_url: m.profile_url, modfile: { id: m.file, filesize: m.size, virus_status: m.virus[0], virus_positive: m.virus[1], download: { binary_url: `http://127.0.0.1:${server.address().port}/file/${m.file}`, date_expires: 1 } } }));
      give(200, { data, result_count: data.length, result_offset: from, result_limit: 1, result_total: all.length });
      if (from + 1 >= all.length && ++lists === 1) {
        put(1, 'Snow', zip({ 'mod.config': 'title = "Snow"', 'castles/Snow.castle': 'whiter' }));
        subscribed.delete(4);
      }
      return undefined;
    }
    if (at === 'POST /v1/games/7/mods') {
      if (!f.logo) return refuse(422, 'Validation Failed.', { logo: 'It is missing.' });
      const id = ++next; mods.set(id, { id, name: f.name, status: 0, profile_url: `https://mod.io/g/glade/m/${id}`, virus: [1, 0], size: 0 });
      return give(201, mods.get(id));
    }
    const wish = /^\/v1\/games\/7\/mods\/(\d+)\/subscribe$/.exec(url.pathname);
    if (wish) {
      if (asked.method === 'POST') subscribed.add(+wish[1]); else subscribed.delete(+wish[1]);
      return asked.method === 'POST' ? give(201, mods.get(+wish[1])) : give(204);
    }
    const [, id, what] = /^\/v1\/games\/7\/mods\/(\d+)(\/files)?$/.exec(url.pathname) || [];
    const mod = mods.get(+id);
    if (!mod) return refuse(404, 'There is no such mod.');
    if (asked.method === 'PUT' && !what) { mod.status = 1; return give(200, mod); }
    if (asked.method === 'POST' && what) {
      put(mod.id, mod.name, f.filedata.bytes); subscribed.add(mod.id);
      return give(201, { id: next });
    }
    return refuse(405, 'Not so.');
  });
});
server.listen(0, '127.0.0.1', () => say('port', server.address().port));
setTimeout(() => process.exit(0), 120000);
