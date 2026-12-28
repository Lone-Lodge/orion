// node tools/learn_make.mjs <orb>... - lays the tab "Learn" in dist/learn/site: its own files from
// docs/learn, what tools/learn.or said of the orbs, the compiler and the runtime for the page, and
// every program in orbs/*/examples made beforehand, so that it is there at once.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { newOrion, packed } from '../docs/learn/run.js';

const ROOT = path.resolve(import.meta.dirname, '..'), OUT = path.join(ROOT, 'dist/learn'), SITE = path.join(OUT, 'site');
const { orionHost, OrionExit } = createRequire(import.meta.url)('../runtime/orion_host.js');
const read = (file) => fs.readFileSync(path.join(ROOT, file), 'utf8');
const plain = (file) => read(file).replace(/^import .*$/gm, '').replace(/^export /gm, '');

fs.rmSync(SITE, { recursive: true, force: true });
fs.mkdirSync(path.join(SITE, 'made'), { recursive: true });
for (const name of ['index.html', 'learn.js', 'learn.css', 'run.js', 'll_to_wasm.js']) fs.copyFileSync(path.join(ROOT, 'docs/learn', name), path.join(SITE, name));
// Some places a page is laid take no `.wasm`.
for (const name of ['base', 'compiler']) fs.copyFileSync(path.join(OUT, `${name}.wasm`), path.join(SITE, `${name}.bin`));
fs.writeFileSync(path.join(SITE, 'engine.js'), `${read('runtime/orion_host.js')}\n${read('runtime/orion_screen.js')}\nexport { orionHost, OrionExit, screenProgram };\n`);
fs.writeFileSync(path.join(SITE, 'worker.json'), JSON.stringify([read('runtime/orion_host.js'), plain('docs/learn/ll_to_wasm.js'), plain('docs/learn/run.js'), read('docs/learn/worker.js')].join('\n')));

// What the compiler is given in the page: every orb a program may use, and the small files they embed.
const orbs = {}, beside = {};
for (const orb of fs.readdirSync(path.join(ROOT, 'orbs')).sort()) {
  if (orb.startsWith('orion_') || !fs.existsSync(path.join(ROOT, 'orbs', orb, 'lib.or'))) continue;
  orbs[orb] = read(`orbs/${orb}/lib.or`);
  for (const [, name] of orbs[orb].matchAll(/\bembed (?:beside )?"([^"]+)"/g)) {
    const file = `orbs/${orb}/${name}`;
    if (fs.existsSync(path.join(ROOT, file)) && fs.statSync(path.join(ROOT, file)).size < 200000) beside[file] = fs.readFileSync(path.join(ROOT, file)).toString('base64');
  }
}
fs.writeFileSync(path.join(SITE, 'orbs.json'), JSON.stringify({ orbs, beside }));

const orion = newOrion({ base: new WebAssembly.Module(fs.readFileSync(path.join(OUT, 'base.wasm'))), orbs: {}, orionHost, OrionExit });
const pages = JSON.parse(fs.readFileSync(path.join(OUT, 'learn.json'), 'utf8'));
for (const page of pages) {
  for (const it of page.examples) {
    it.id = `${page.orb}-${path.basename(it.path, '.or')}`;
    // What it embeds lies beside it, and is there to be changed too.
    it.beside = Object.fromEntries([...read(it.path).matchAll(/\bembed "([^"]+)"/g)].map(([, name]) => [name, read(path.join(path.dirname(it.path), name))]));
    const ll = path.join(OUT, `${it.id}.ll`);
    execFileSync(path.join(ROOT, 'dist/orion.exe'), [it.path, ll, '--web', '--quiet', '--lib=orbs', 'orbs'], { cwd: ROOT, stdio: 'inherit' });
    const file = packed(orion.make(fs.readFileSync(ll, 'utf8')));
    fs.rmSync(ll);
    fs.writeFileSync(path.join(SITE, 'made', `${it.id}.bin`), file);
    console.log(`  ${it.path}  ${Math.round(file.length / 1024)} kB`);
  }
}
fs.writeFileSync(path.join(SITE, 'learn.json'), JSON.stringify(pages));
