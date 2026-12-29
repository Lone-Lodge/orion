// The mouse is locked when the program asks for it and somebody presses, let go for a tool and taken back without a
// press, and escape, which the browser keeps for itself, is told as a key.
//   node mouse.js folder        (a folder that `orbit web` has filled, with index.html in it)
const { says, inPage } = require('./in_page.js');

inPage(process.argv[2], { width: 320, height: 200 }, async (page) => {
  let seen = 0;
  // What has been written since the last time, once `last` is there.
  const told = async (last) => {
    const lines = () => page.evaluate(() => document.getElementById('said').textContent.trim().split('\n'));
    for (let i = 0; i < 60 && !(await lines()).slice(seen).includes(last); i++) await page.waitForTimeout(50);
    const all = await lines(), fresh = all.slice(seen);
    seen = all.length;
    return fresh;
  };
  const locked = () => page.evaluate(() => !!document.pointerLockElement);
  await told('free');
  await page.mouse.move(100, 100);
  await page.keyboard.press('l', { delay: 100 });
  await page.mouse.down();
  await page.mouse.up();
  await told('mouse_down mouse_left 100 100');
  await page.waitForTimeout(300);
  await told('locked');
  says('it is locked at a press', await locked());
  await page.mouse.move(130, 90);
  const moved = await told('look  30 -10');
  says('it tells how far it is moved', moved.includes('look  30 -10') && !moved.some((it) => it.startsWith('mouse_move')), moved);
  await page.keyboard.press('t', { delay: 100 });
  says('a tool has it free', (await told('free')).includes('free') && !(await locked()));
  await page.keyboard.press('t', { delay: 100 });
  says('and gives it back with no press', (await told('locked')).includes('locked') && await locked());
  // As when somebody presses escape: the page is told no key. The lock can be gone a picture before the page hears of it.
  await page.evaluate(() => document.exitPointerLock());
  const left = await told('key_up escape 0 0');
  says('escape is told when the browser lets it go', left.filter((it) => it.startsWith('key_down escape')).length === 1 && left.filter((it) => it.startsWith('key_up escape')).length === 1, left);
  await page.mouse.down();
  await page.mouse.up();
  await told('locked');
  await page.keyboard.press('f', { delay: 100 });
  const free = await told('free');
  says('no escape when the program lets it go', free.includes('free') && !free.some((it) => it.includes('escape')) && !(await locked()), free);
}).catch((e) => says('it goes on to the end', false, e.message));
