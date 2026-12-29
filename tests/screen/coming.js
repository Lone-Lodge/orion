// What is new in a game that goes on does not hold up its pictures: it is drawn from when the card has made what it needs.
//   node coming.js folder        (a folder that `orbit web` has filled, with index.html in it)
const { says, inPage } = require('./in_page.js');

inPage(process.argv[2], { width: 320, height: 200 }, async (page) => {
  const shown = (many) => page.waitForFunction((n) => pictures >= n, many, { timeout: 60000 }).then(() => true, () => false);
  await page.waitForFunction(() => typeof orionMeter !== 'undefined' && orionMeter.card, null, { timeout: 60000 });
  await page.evaluate(() => {
    globalThis.pictures = 0;
    const turn = orionMeter.turn, { createRenderPipelineAsync: slow, createRenderPipeline: atOnce } = GPUDevice.prototype;
    // The sun's shadows are not drawn anew in every picture, so the least of ten is what the scene has in it.
    globalThis.drawn = [];
    orionMeter.turn = function (...given) { pictures++; drawn = [...drawn.slice(-9), orionMeter.card.tally.last.triangles]; return turn.apply(this, given); };
    globalThis.asked = 0;
    globalThis.stood = 0;
    globalThis.held = new Promise((go) => { globalThis.letGo = go; });
    // As on a card that takes long.
    GPUDevice.prototype.createRenderPipelineAsync = async function (plan) { asked++; if (globalThis.holds) await held; return slow.call(this, plan); };
    GPUDevice.prototype.createRenderPipeline = function (plan) { if (globalThis.holds) stood++; return atOnce.call(this, plan); };
  });
  // Until then the game begins, and that waits for all of it.
  says('the game goes on', await shown(45));
  const state = () => page.evaluate(() => ({ pictures, asked, stood, triangles: Math.min(...drawn) }));
  // `key` brings something new, and the card is let go of only when the pictures have gone on without it.
  const comes = async (key, what, isDrawn, isNew = true) => {
    const before = await state();
    await page.evaluate(() => { globalThis.held = new Promise((go) => { globalThis.letGo = go; }); globalThis.holds = true; globalThis.stood = 0; document.querySelector('canvas').focus(); });
    await page.keyboard.press(key);
    if (isNew) await page.waitForFunction((n) => asked > n, before.asked, { timeout: 60000 }).catch(() => {});
    const from = await state();
    if (isNew) says(`${what} is made`, from.asked > before.asked);
    says(`pictures go on while ${what} is made`, await shown(from.pictures + 11), `${(await state()).pictures - from.pictures} of 11`);
    const meanwhile = await state();
    says(`nothing is made while all wait for ${what}`, meanwhile.stood === 0, `${meanwhile.stood} looks`);
    if (isDrawn && isNew) says(`${what} is not seen before it is ready`, meanwhile.triangles === before.triangles, `${before.triangles} and ${meanwhile.triangles} triangles`);
    await page.evaluate(() => { globalThis.holds = false; letGo(); });
    if (isDrawn) says(`${what} is seen when it is ready`, await page.waitForFunction((n) => Math.min(...drawn) > n, before.triangles, { timeout: 60000 }).then(() => true, () => false));
  };
  await comes('b', 'what a look was made for from the first', true, false);
  await comes('a', 'something new', true);
  await comes('c', 'what nothing is drawn with yet', false);
}).catch((e) => says('it goes on to the end', false, e.message));
