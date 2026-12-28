// A game is not in sight before all that its first picture asked for is there, and nothing has happened in it by then.
//   node waits.js folder        (a folder that `orbit web` has filled, with index.html in it that keeps the program as `game`)
const { says, inPage } = require('./in_page.js');

inPage(process.argv[2], { width: 480, height: 300 }, async (page) => {
  says('there is something to see before the program', await page.evaluate(() => !!document.querySelector('.orion_loading .orion_star') || !!globalThis.game));
  const seen = await page.evaluate(() => new Promise((done) => {
    const canvas = document.querySelector('canvas'), all = [], from = performance.now();
    // Until well after the game is in sight, or for a minute.
    const look = () => {
      if (globalThis.game) all.push({ shown: canvas.toDataURL('image/png'), steps: Number(game.steps_now()), tower: Number(game.has_tower()) });
      if ((all.at(-1)?.steps || 0) > 60 || performance.now() - from > 60000) return done(all);
      setTimeout(() => requestAnimationFrame(look), 60);
    };
    look();
  }));
  // A corner has the colour of the loading screen, or the sky.
  for (const it of seen) it.light = await page.evaluate(async (url) => {
    const image = new Image(), small = document.createElement('canvas').getContext('2d');
    image.src = url;
    await image.decode();
    small.drawImage(image, 0, 0);
    return small.getImageData(4, 4, 1, 1).data[2];
  }, it.shown);
  const covered = seen.filter((it) => it.light > 10 && it.light < 40), first = seen.find((it) => it.light > 60);
  says('the loading screen goes on in the program', covered.length > 3, `${covered.length} pictures`);
  says('the tower was waited for', covered.some((it) => !it.tower));
  says('the game comes into sight', !!first);
  says('with all of it there', !!first?.tower);
  says('and nothing has happened in it', covered.every((it) => it.steps < 12), `${covered.at(-1)?.steps} steps`);
  says('the page has taken away its own', await page.waitForFunction(() => !document.querySelector('.orion_loading'), null, { timeout: 5000 }).then(() => true, () => false));
}).catch((e) => says('it goes on to the end', false, e.message));
