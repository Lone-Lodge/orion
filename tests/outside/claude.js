// node claude.js orion_host.js: the line `claude:` that a page has to Claude, with a stand-in for what Claude's pages give.
const path = require('path'), assert = require('assert');
const { orionOutside } = require(path.resolve(process.argv[2]));
const later = (ms) => new Promise((done) => setTimeout(done, ms));
const out = orionOutside({ heard: () => [] });
const say = (line, words) => out.say(line, new TextEncoder().encode(words));
const hear = async (line) => { for (let i = 0; i < 200 && out.size(line) < 0; i++) await later(5); return new TextDecoder().decode(out.take(line)); };

(async () => {
  // Nobody there: it is over at once, and is not asked again.
  const alone = out.open('claude:');
  await later(5);
  assert.equal(out.state(alone), 2);

  let asked = null, broken = false;
  globalThis.claude = { use: async (what) => (what === 'sample' ? async (input, { tools, onText, signal }) => {
    asked = input;
    signal.addEventListener('abort', () => { broken = true; });
    const first = await tools[0].execute({ command: 'add . thing barn:\n    at = 4' });
    onText({ text: `heard ${first}` });
    if (input[0].content.includes('refuse')) throw Object.assign(new Error('no'), { code: 'rate_limited' });
    return { text: 'There is a barn.' };
  } : null) };
  const line = out.open('claude:');
  await later(5);
  assert.equal(out.state(line), 1);
  say(line, 'wish a yard\nTHE WISH\na barn');
  assert.equal(await hear(line), 'run 1 add . thing barn:\n    at = 4');
  assert.equal(asked[0].content, 'a yard\nTHE WISH\na barn');
  say(line, 'did 1 it is in the file');
  assert.equal(await hear(line), 'said heard it is in the file');
  assert.equal(await hear(line), 'end There is a barn.');
  // With leave to send pictures it sees the game.
  let seen = null;
  globalThis.orionStill = async (wide) => `a picture ${wide} wide`;
  globalThis.claude.use = async () => Object.assign(async (input, { images }) => { seen = { images, words: input[0].content }; return { text: 'A yard.' }; }, { limits: async () => ({ images: true }) });
  const sees = out.open('claude:');
  await later(5);
  say(sees, 'wish what is this');
  assert.equal(await hear(sees), 'end A yard.');
  assert.deepEqual(seen.images, ['a picture 960 wide']);
  assert.ok(seen.words.startsWith('what is this') && seen.words.includes('The picture'));
  // Why it did not work is told.
  say(line, 'wish refuse');
  assert.equal(await hear(line), 'run 2 add . thing barn:\n    at = 4');
  say(line, 'did 2 ok');
  await hear(line);
  assert.equal(await hear(line), 'wrong rate_limited');
  // After `stop` nothing more comes, and nobody waits for an answer.
  say(line, 'wish a barn');
  await hear(line);
  say(line, 'stop');
  await later(20);
  assert.ok(broken && out.size(line) < 0);
  console.log('claude ok');
})().catch((why) => { console.log(why); process.exit(1); });
