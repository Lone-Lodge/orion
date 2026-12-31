// The game's name and what one can choose are there at once and move while its world is made. Who chooses too early sees the loading
// screen for what is left, and nothing has happened in the game by then.
//   node front.js folder        (a folder that `orbit web` has filled, with index.html in it that keeps the program as `game`)
// With FINGERS there is no mouse, and its foot names no keys before the first finger either.
// With CANNOT_WAIT the program cannot be left while it works, so the menu comes when the world is made.
const { says, inPage } = require('./in_page.js');
const cannotWait = !!process.env.CANNOT_WAIT, fingers = !!process.env.FINGERS;

inPage(process.argv[2], { width: 480, height: 300 }, async (page) => {
  // What is in the window now: how much of it is words to the left, and how light the sky is to the right.
  const now = async () => {
    // A browser without a card shows no picture of its window, but the canvas can be asked.
    return page.evaluate(async () => {
      await new Promise(requestAnimationFrame);
      const it = document.querySelector('canvas').toDataURL('image/png');
      const image = new Image(), small = document.createElement('canvas').getContext('2d');
      image.src = it;
      await image.decode();
      const { width: w, height: h } = Object.assign(small.canvas, { width: image.width, height: image.height });
      small.drawImage(image, 0, 0);
      const { data } = small.getImageData(0, 0, w, h), blue = (x, y) => data[(y * w + x) * 4 + 2];
      let words = 0, foot = 0;
      for (let y = Math.floor(h * 0.85); y < h; y++) for (let x = 0; x < w * 0.5; x++) if (blue(x, y) > 110) foot++;
      for (let y = 0; y < h; y++) for (let x = 0; x < w * 0.4; x++) if (blue(x, y) > 150) words++;
      // The program is not at hand before it has been through its beginning.
      return { shown: it, foot, words, light: blue(w - 5, h >> 2), isBlack: !data.some((it, i) => i % 4 < 3 && it > 8), isMade: !!globalThis.game && !!Number(game.has_world()), steps: globalThis.game ? Number(game.steps_now()) : 0 };
    });
  };
  const seen = [];
  const comes = async (test, wait = 60000) => {
    for (const until = Date.now() + wait; Date.now() < until;) {
      seen.push(await now());
      if (test(seen.at(-1))) return true;
    }
    return false;
  };
  const isMenu = (it) => it.words > 300 && it.light < 60;
  says('the menu comes', await comes(isMenu), `${seen.at(-1).words} words, ${seen.at(-1).light} light`);
  // It has not come with the first picture.
  await comes((it) => it.foot > 20, 3000);
  says(fingers ? 'it names no keys to who has fingers' : 'it names its keys', (seen.at(-1).foot > 20) !== fingers, `${seen.at(-1).foot} of them light`);
  if (fingers) return;
  if (!cannotWait) {
    says('before the world is made', !seen.at(-1).isMade);
    const meanwhile = () => new Set(seen.filter((it) => isMenu(it) && !it.isMade).map((it) => it.shown)).size;
    says('it moves while the world is made', await comes((it) => it.isMade || meanwhile() > 3) && meanwhile() > 3, `${meanwhile()} pictures`);
  }
  // By hand in one browser, and in the other with the one key that is enough, for Play is chosen from the start.
  if (cannotWait) {
    await page.mouse.move(480 * 0.27, 300 * 0.5);
    await page.waitForTimeout(200);
    await page.mouse.down();
    await page.waitForTimeout(120);
    await page.mouse.up();
  } else {
    await page.focus('canvas');
    await page.keyboard.press('Enter', { delay: 120 });
  }
  says('one can choose to play', await comes((it) => it.words < 100), `${seen.at(-1).words} words`);
  if (!cannotWait) says('and waits under the loading screen', seen.at(-1).light < 60 && !seen.at(-1).isMade);
  says('nothing has happened in the game by then', seen.every((it) => it.steps < 12), `${seen.at(-1).steps} steps`);
  says('the game comes into sight', await comes((it) => it.words > 300 && it.light > 100), `${seen.at(-1).light} light`);
  const from = seen.findIndex((it) => !it.isBlack);
  says('it is never black on the way', !seen.slice(from).some((it) => it.isBlack), `${seen.slice(from).filter((it) => it.isBlack).length} of ${seen.length - from} pictures`);
  says('and goes on', await comes((it) => it.steps > 30), `${seen.at(-1).steps} steps`);
}).catch((e) => says('it goes on to the end', false, e.message));
