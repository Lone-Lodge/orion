// A CurseForge of its own on this computer, for tools/curseforge_test.sh. It writes what it is asked.
//   node stand_in.js          first line: "port <n>"
const http = require('http'), zip = require('../packs/zip.js');
const say = (...words) => console.log(...words);
const packed = {
  11: zip({ 'mod.config': '', 'castles/snow': 'white' }),
  12: zip({ 'mod.config': '', 'castles/snow': 'whiter' }),
};
let asks = 0;
const server = http.createServer((asked, answer) => {
  const parts = [];
  asked.on('data', (more) => parts.push(more));
  asked.on('end', () => {
    const url = new URL(asked.url, 'http://x'), at = `${asked.method} ${url.pathname}`, body = Buffer.concat(parts).toString();
    const give = (status, it) => { answer.writeHead(status, { 'Content-Type': 'application/json' }); answer.end(JSON.stringify(it)); };
    say(at, url.search, asked.headers['x-api-key'] || '-', body);
    if (asked.headers['x-api-key'] !== 'the-key') return give(403, {});
    if (url.pathname.startsWith('/file/')) { answer.writeHead(200); return answer.end(packed[url.pathname.slice(6)]); }
    const file = (id, fileStatus = 4) => ({ id, fileStatus, downloadUrl: `http://127.0.0.1:${server.address().port}/file/${id}` });
    const mod = (id, name, main, files) => ({ id, name, summary: `All of ${name}`, authors: [{ id: 1, name: 'Bo' }], links: { websiteUrl: `https://www.curseforge.com/glade/${id}` }, mainFileId: main, latestFiles: files });
    // Snow has a new file the second time it is asked for. Shy may be fetched by nobody, and Raw is not looked through.
    const all = [mod(1, 'Snow', asks > 0 ? 12 : 11, [file(12), file(11)]), mod(2, 'Shy', 21, [{ ...file(21), downloadUrl: null }]), mod(3, 'Raw', 31, [file(31, 1)])];
    if (at === 'GET /v1/mods/search') return give(200, { data: all.filter((m) => m.name.includes(url.searchParams.get('searchFilter') || '')) });
    if (at === 'POST /v1/mods') { asks++; const { modIds } = JSON.parse(body); return give(200, { data: all.filter((m) => modIds.includes(m.id)) }); }
    return give(404, {});
  });
});
server.listen(0, '127.0.0.1', () => say('port', server.address().port));
setTimeout(() => process.exit(0), 120000);
