// node tools/learn_make.mjs <orb>... - lays the tab "Learn" in dist/learn/site: its own files from
// docs/learn, what tools/learn.or said of the orbs, the compiler and the runtime for the page, and
// every program in orbs/*/examples made beforehand, so that it is there at once.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { hasPicture, newOrion, packed } from '../docs/learn/run.js';
import { orbSource } from './orb_source.mjs';
import { tunable, wrongPoints } from '../docs/learn/numbers.js';

const ROOT = path.resolve(import.meta.dirname, '..'), OUT = path.join(ROOT, 'dist/learn'), SITE = path.join(OUT, 'site');
const { orionHost, OrionExit } = createRequire(import.meta.url)('../runtime/orion_host.js');
const read = (file) => fs.readFileSync(path.join(ROOT, file), 'utf8');
const plain = (file) => read(file).replace(/^import .*$/gm, '').replace(/^export /gm, '');

fs.rmSync(SITE, { recursive: true, force: true });
fs.mkdirSync(path.join(SITE, 'made'), { recursive: true });
for (const name of ['index.html', 'learn.js', 'learn.css', 'run.js', 'll_to_wasm.js', 'numbers.js', 'parts.js', 'signs.js', 'inter.woff2', 'mono.woff2', 'fonts.txt']) fs.copyFileSync(path.join(ROOT, 'docs/learn', name), path.join(SITE, name));
// Some places a page is laid take no `.wasm`.
for (const name of ['base', 'compiler']) fs.copyFileSync(path.join(OUT, `${name}.wasm`), path.join(SITE, `${name}.bin`));
fs.writeFileSync(path.join(SITE, 'engine.js'), `${read('runtime/orion_host.js')}\n${read('runtime/orion_screen.js')}\nexport { orionHost, OrionExit, screenProgram };\n`);
fs.writeFileSync(path.join(SITE, 'worker.json'), JSON.stringify([read('runtime/orion_host.js'), plain('docs/learn/ll_to_wasm.js'), plain('docs/learn/run.js'), read('docs/learn/worker.js')].join('\n')));

const pages = JSON.parse(fs.readFileSync(path.join(OUT, 'learn.json'), 'utf8'));
// The guide to a first game is a page as well, with its pictures.
const first = read('docs/FIRST_GAME.sv.md');
for (const [, from] of first.matchAll(/^!\[[^\]]*\]\(([^)]+)\)/gm)) fs.cpSync(path.join(ROOT, 'docs', from), path.join(SITE, from));
pages.unshift({ orb: 'first-game', title: /^# (.+)/.exec(first)[1], guide: first, examples: [], facts: [] });

// What the compiler is given in the page: every orb a program may use, and the small files they embed.
// Large pictures only of those that an example uses.
const orbs = {}, beside = {}, used = new Set(pages.flatMap((page) => page.examples.flatMap((it) => [...it.source.matchAll(/^use (\w+)/gm)].map(([, name]) => name))));
for (const orb of fs.readdirSync(path.join(ROOT, 'orbs')).sort()) {
  if (orb.startsWith('orion_')) continue;
  const whole = orbSource(path.join(ROOT, 'orbs', orb));
  if (!whole) continue;
  orbs[orb] = whole;
  for (const [, name] of orbs[orb].matchAll(/\bembed (?:beside )?"([^"]+)"/g)) {
    const file = `orbs/${orb}/${name}`;
    if (fs.existsSync(path.join(ROOT, file)) && fs.statSync(path.join(ROOT, file)).size < (used.has(orb) ? 4000000 : 200000)) beside[file] = fs.readFileSync(path.join(ROOT, file)).toString('base64');
  }
}
fs.writeFileSync(path.join(SITE, 'orbs.json'), JSON.stringify({ orbs, beside }));

const orion = newOrion({ base: new WebAssembly.Module(fs.readFileSync(path.join(OUT, 'base.wasm'))), orbs: {}, orionHost, OrionExit });
// LLVM's text of a program and what lies beside it, or an error with what the compiler said.
function compiled(it, source, beside) {
  const work = path.join(OUT, 'work'), ll = path.join(work, 'page.ll');
  fs.rmSync(work, { recursive: true, force: true });
  fs.mkdirSync(work);
  fs.mkdirSync(path.join(work, 'ui'), { recursive: true });
  // Only a program in a project has files of its own beside it.
  for (const [name, text] of Object.entries({ 'Orbit.toml': '[package]\nname = "page"\n', 'page.or': source, ...beside })) fs.writeFileSync(path.join(work, name), text);
  try {
    execFileSync(path.join(ROOT, 'dist/orion.exe'), ['dist/learn/work/page.or', ll, '--web', '--quiet', '--lib=orbs', 'orbs'], { cwd: ROOT, encoding: 'utf8', stdio: 'pipe' });
    return fs.readFileSync(ll, 'utf8');
  } catch (why) { throw new Error(`${it.path}: ${why.stdout || ''}${why.stderr || why.message}`); }
}
// The program with its numbers as dials, and room after each text it embeds, so that both can be
// changed in what is already made. A line that the compiler will not have so keeps its numbers.
function turned(it) {
  const beside = Object.fromEntries(Object.entries(it.beside).map(([name, text]) => [name, text.trimEnd() + '\n'.repeat(ROOM)])), not = [];
  let noWhole = false;
  for (;;) {
    const { source, live } = tunable(it.source, not, noWhole);
    try {
      const made = orion.make(compiled(it, source, beside));
      it.live = live;
      it.room = Object.fromEntries(Object.entries(beside).filter(([name]) => !isShown(name)).map(([name, text]) => [name, text.length]));
      return made;
    } catch (why) {
      const rows = [...why.message.matchAll(/page\.or:(\d+)/g)].map(([, row]) => Number(row)).filter((row) => !not.includes(row));
      if (!rows.length && !noWhole) { noWhole = true; continue; }
      if (!rows.length || !live.length) { console.log(`  ${it.path}  its numbers cannot be turned: ${why.message.slice(0, 300)}`); return null; }
      not.push(...rows);
    }
  }
}
const ROOM = 1000;
const laidOut = (it) => Number(fs.existsSync(path.join(ROOT, it.path.replace(/\.or$/, '.json'))));
// `ui/shop.ui` is code, and what is on the screen in `shop.or`.
const isShown = (name) => name.startsWith('ui/');
for (const page of pages) {
  // The one that is laid out for the page is seen first.
  page.examples.sort((a, b) => laidOut(b) - laidOut(a));
  for (const it of page.examples) {
    it.id = `${page.orb}-${path.basename(it.path, '.or')}`;
    // What it embeds lies beside it, and is there to be changed too.
    it.beside = Object.fromEntries([...read(it.path).matchAll(/\bembed "([^"]+)"/g)].map(([, name]) => [name, read(path.join(path.dirname(it.path), name))]));
    const stem = it.path.replace(/\.or$/, '');
    const shown = `ui/${path.basename(stem)}.ui`;
    if (fs.existsSync(path.join(ROOT, path.dirname(it.path), shown))) it.beside[shown] = read(path.join(path.dirname(it.path), shown));
    if (fs.existsSync(path.join(ROOT, `${stem}.json`))) {
      it.shows = JSON.parse(read(`${stem}.json`));
      const wrong = wrongPoints(it.source, it.shows, it.beside);
      if (wrong.length) throw new Error(`${stem}.json: ${wrong.join('; ')}`);
    }
    // What is there before the first picture is drawn, and where none can be.
    if (fs.existsSync(path.join(ROOT, `${stem}.jpg`))) { it.still = `made/${it.id}.jpg`; fs.copyFileSync(path.join(ROOT, `${stem}.jpg`), path.join(SITE, it.still)); }
    let made = orion.make(compiled(it, it.source, it.beside));
    if (hasPicture(made)) made = turned(it) || made;
    const file = packed(made);
    fs.writeFileSync(path.join(SITE, 'made', `${it.id}.bin`), file);
    console.log(`  ${it.path}  ${Math.round(file.length / 1024)} kB${it.live ? `, ${it.live.length} numbers to turn` : ''}`);
  }
}
// Who uses what is three times as much as all the rest, and only asked for with a function opened.
fs.writeFileSync(path.join(SITE, 'uses.json'), JSON.stringify(Object.fromEntries(pages.flatMap((page) => page.facts.map((fact) => [`${page.orb}.${fact.name}`, [fact.uses, fact.used_by]])))));
fs.writeFileSync(path.join(SITE, 'learn.json'), JSON.stringify(pages.map((page) => ({ ...page, facts: page.facts.map(({ uses, used_by, ...fact }) => fact) }))));
fs.rmSync(path.join(OUT, 'work'), { recursive: true, force: true });

// The same for who reads text: a file for each orb, and one that tells of them all.
const told = (note) => note.split(/^no example:/m)[0].trim();
const asMarkdown = (page) => [page.guide.trim(), ...page.examples.map((it) => `## Example: ${it.title}\n\n${it.about}\n\n${Object.entries({ [path.basename(it.path)]: it.source, ...it.beside }).map(([name, text]) => `\`${name}\`\n\n\`\`\`${name.endsWith('.or') ? 'orion' : ''}\n${text.trimEnd()}\n\`\`\``).join('\n\n')}`),
  ...(page.facts.length ? ['## Reference'] : []), ...page.facts.map((fact) => [`### ${fact.name}`, `\`\`\`orion\n${[fact.head, ...fact.examples.map((one) => `    example ${one}`)].join('\n')}\n\`\`\``, told(fact.note)].filter(Boolean).join('\n\n'))].join('\n\n') + '\n';
for (const page of pages) fs.writeFileSync(path.join(SITE, `${page.orb}.md`), asMarkdown(page));
const lead = (page) => page.guide.replace(/^# .*\n+/, '').split(/\n\s*\n/)[0].replaceAll('\n', ' ').replace(/\[([^\]]*)\]\([^)]*\)/g, '$1');
fs.writeFileSync(path.join(SITE, 'llms.txt'), `# Orion\n\n> A language that looks like Python and is not, and an engine written in it. One file for each library, made from its code.\n\n${pages.map((page) => `- [${page.title || page.orb}](${page.orb}.md): ${lead(page)}`).join('\n')}\n`);
