// The orb `profiling` over tests/screen/devtools.or, which knows nothing of it: opened with F12, a part of the program pointed at
// and tried otherwise, a value of the program's own changed, and shut again.
//   node devtools.js folder [picture.png]
const { says, inPage } = require('./in_page.js');

inPage(process.argv[2], { width: 900, height: 640 }, async (page) => {
  const told = [];
  page.on('console', (m) => { const at = /has (\d+) x (\d+), button (\d+) (\d+), pressed (\d+)/.exec(m.text()); if (at) told.push(at.slice(1).map(Number)); });
  const until = async (test) => { for (let i = 0; i < 200 && !(told.length && test(told.at(-1))); i++) await page.waitForTimeout(100); return told.at(-1) ?? []; };
  const press = async (x, y) => { await page.mouse.move(x, y); await page.waitForTimeout(150); await page.mouse.down(); await page.waitForTimeout(80); await page.mouse.up(); await page.waitForTimeout(150); };
  const whole = await until((t) => t[2] > 0);
  says('the program has the whole window', whole[0] === 900 && whole[1] === 640, `${whole}`);
  await page.keyboard.press('F12');
  const less = await until((t) => t[1] === 340);
  says('with the tools open it has what is left', less[0] === 900 && less[1] === 340, `${less}`);
  const [, , x, y] = less;
  await press(x, y);
  says('it hears what is pressed in it', (await until((t) => t[4] === 1))[4] === 1, `${told.at(-1)}`);
  // What is worst, as whoever works on the page is told it: a measure of the program, and the line it stands on.
  const worst = await page.evaluate(() => orionMeter.blame());
  says('what is worst is told, with where it is written', /program \| lay the menu.* \| .*devtools\.or:\d+/.test(worst), worst);
  // The arrow, and then the button: the program hears nothing of that.
  await press(18, 359);
  await press(x, y);
  if (process.argv[3]) await page.screenshot({ path: process.argv[3] });
  // The slider of its letters.
  await press(840, 505);
  const tried = await until((t) => t[2] > x);
  says('a part is chosen and tried larger', tried[2] > x && tried[4] === 1, `${tried}`);
  // State, the line `pressed`, and another number written there: the program goes on from that.
  await press(146, 359);
  await press(90, 443);
  await press(700, 449);
  await page.keyboard.press('End');
  await page.keyboard.press('Backspace');
  await page.keyboard.type('7');
  await page.keyboard.press('Enter');
  const changed = await until((t) => t[4] === 7);
  says('what the program keeps is changed', changed[4] === 7, `${changed}`);
  await page.keyboard.press('F12');
  const after = await until((t) => t[1] === 640);
  says('shut, all is as it was', after.join() === [...whole.slice(0, 4), 7].join(), `${after}`);
}).catch((e) => says('it goes on to the end', false, e.message));
