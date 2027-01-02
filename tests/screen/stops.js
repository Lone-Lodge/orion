// A game that stops by a mistake says so in words, tells whoever makes it what was done, and begins again when it is asked to.
//   node stops.js folder        (a folder that `orbit web` has filled, with index.html in it)
const { says, inPage } = require('./in_page.js');

inPage(process.argv[2], { width: 390, height: 640 }, async (page, find) => {
  const goesOn = () => page.waitForFunction(() => document.getElementById('said').textContent.includes('stops: goes on'), null, { timeout: 60000 }).then(() => true, () => false);
  says('the game goes on', await goesOn());
  await page.keyboard.press('z');
  await page.mouse.click(195, 160);
  const first = await page.waitForSelector('#orion_stopped', { timeout: 60000 }).then((it) => it.innerText(), () => 'nothing');
  says('it says in plain words what happened, and the rest is folded', /Something went wrong in the game/.test(first) && !/list index/.test(first), first);
  await page.getByText('Technical details').click();
  const seen = await page.innerText('#orion_stopped');
  says('it says that it stopped, and where', /The game stopped/.test(seen) && /list index 7 out of range/.test(seen) && /stops\.or:\d+/.test(seen) && /The door/.test(seen), seen);
  says('the raw words do not lie over it', await page.evaluate(() => getComputedStyle(document.getElementById('said')).display) === 'none');
  const { why, where, pressed, did, at_card } = await find('faults/', 'pressed');
  says('whoever makes it hears what was done', /list index 7/.test(why) && /stops\.or:\d+$/.test(where) && pressed.at(-1) === 'pressed The door' && did.some((it) => /mouse down at 50 % across, 25 % down/.test(it)) && /picture \d/.test(at_card), JSON.stringify({ why, where, pressed, did, at_card }));
  says('what is written is not told', did.some((it) => /another key/.test(it)) && !JSON.stringify(did).includes('KeyZ'), JSON.stringify(did));
  await page.waitForFunction(() => /saved/.test(document.getElementById('orion_stopped').innerText), null, { timeout: 5000 }).then(() => says('it says that it is told', true), () => says('it says that it is told', false));
  if (process.env.SHOW) await page.screenshot({ path: process.env.SHOW });
  await page.getByText('Begin again').click();
  says('it begins again', await goesOn() && !await page.$('#orion_stopped'));
  await page.route('**/*.wasm', (it) => it.fulfill({ status: 404 }));
  await page.reload();
  const never = await page.waitForSelector('#orion_stopped', { timeout: 20000 }).then((it) => it.innerText(), () => 'nothing');
  says('a page that is not all there says so the same way', /The game cannot start/.test(never) && /404/.test(never), never);
}).catch((e) => says('it goes on to the end', false, e.message));
