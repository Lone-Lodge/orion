// Field Guide playground server. Serves docs/ and compiles Orion snippets to
// wasm on demand (POST /api/run) by running `orbit web`. Run from anywhere:
//   node tools/playground.js   ->   http://localhost:8100/playground.html
const http = require('http');
const fs = require('fs');
const path = require('path');
const os = require('os');
const { execFile, execFileSync } = require('child_process');

const ROOT = path.join(__dirname, '..');
const DOCS = path.join(ROOT, 'docs');
const ORBIT = path.join(ROOT, 'dist', 'orbit.exe');
const PORT = 8100;
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.wasm': 'application/wasm' };

function compile(source, done) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'orionpg-'));
  const src = path.join(dir, 'prog.or');
  const wasm = path.join(dir, 'prog.wasm');
  fs.writeFileSync(src, source);
  // orbit runs the compiler as a process of its own, so a stop has to reach both.
  const windows = process.platform === 'win32';
  const stop = setTimeout(() => {
    try {
      if (windows) execFileSync('taskkill', ['/pid', String(child.pid), '/t', '/f']);
      else process.kill(-child.pid, 'SIGKILL');
    } catch {} // it ended on its own just now
  }, 15000);
  const child = execFile(ORBIT, ['web', src], { detached: !windows }, (err, stdout, stderr) => {
    clearTimeout(stop);
    let result;
    const log = (stdout || '') + (stderr || '');
    if (fs.existsSync(wasm)) {
      result = { ok: true, wasm: fs.readFileSync(wasm).toString('base64') };
    } else {
      result = { ok: false, error: log.trim() || String(err) };
    }
    fs.rmSync(dir, { recursive: true, force: true });
    done(result);
  });
}

http.createServer((req, res) => {
  if (req.method === 'POST' && req.url === '/api/run') {
    let body = '';
    req.on('data', c => { body += c; if (body.length > 200000) req.destroy(); });
    req.on('end', () => {
      let source = '';
      try { source = JSON.parse(body).source || ''; } catch {}
      compile(source, result => {
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify(result));
      });
    });
    return;
  }
  let rel = decodeURIComponent((req.url || '/').split('?')[0]);
  if (rel === '/') rel = '/index.html';
  const file = path.join(DOCS, rel);
  if (!file.startsWith(DOCS)) { res.writeHead(403); res.end(); return; }
  fs.readFile(file, (err, data) => {
    if (err) { res.writeHead(404); res.end('not found'); return; }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream' });
    res.end(data);
  });
}).listen(PORT, () => console.log('playground on http://localhost:' + PORT + '/playground.html'));
