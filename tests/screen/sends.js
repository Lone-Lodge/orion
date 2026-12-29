// The meter's numbers reach a page's database by themselves, and what is asked there is answered.
//   node sends.js folder        (a folder that `orbit web` has filled, with index.html in it)
const { says, inPage } = require('./in_page.js');

inPage(process.argv[2], { width: 320, height: 200 }, async (page, find) => {
  const told = await find('numbers/', 'rows');
  const [row] = told.rows;
  says('numbers come by themselves', row?.pictures > 0 && row.program > 0 && row.drawn[0] > 0 && told.card && told.browser, JSON.stringify(told).slice(0, 400));
  const spread = await page.evaluate(() => {
    const clock = passClock({ features: new Set() });
    for (const ms of [9, 2, 3, 2, 50]) clock.add([{ name: 'paint', where: ' 64x64', all: new Set(['paint']) }], [0n, BigInt(ms * 1e6)]);
    return clock.spread();
  });
  says('another program on the card does not hide what a pass takes', JSON.stringify(spread['paint 64x64']) === '[2,3,5,13.2]', JSON.stringify(spread));
  await page.evaluate(() => orionMeter.send('mark', { times: [1, 2] }));
  says('a page can add what it found', JSON.parse((await find('own/mark-')).text).times[1] === 2);
  const seen_as = () => page.evaluate(() => {
    const { box } = orionMeter, look = getComputedStyle(box);
    return { shown: look.display !== 'none', says: box.innerText.trim(), ground: look.backgroundColor, edge: look.borderTopWidth, right: innerWidth - box.getBoundingClientRect().right };
  });
  const plain = await seen_as();
  says('the meter is a few letters to the right and no box', plain.shown && /^\d+ fps$/.test(plain.says) && plain.ground === 'rgba(0, 0, 0, 0)' && plain.edge === '0px' && plain.right < 10, JSON.stringify(plain));
  // Hidden from here on: what is asked below is answered all the same.
  await page.evaluate(() => orionMeter.see(false));
  says('it can be hidden', !(await seen_as()).shown);
  await page.evaluate(() => write('asks/now', { seq: 7, list: [{ what: 'watch', seconds: 2 }, { what: 'picture', wide: 160 }, { what: 'dance' }, { what: 'record', seconds: 4 }, { what: 'worst' }] }));
  const answer = await find('answers/7-', 'done'), [watched, seen, odd, recorded, worst] = JSON.parse(answer.text);
  says('it stays hidden', !(await seen_as()).shown);
  says('an ask is answered', watched.rows.length === 1 && watched.rows[0].pictures > 0, answer.text.slice(0, 300));
  const lit = await page.evaluate(async (from) => {
    const image = new Image();
    image.src = held[from].picture;
    await image.decode();
    const to = document.createElement('canvas').getContext('2d');
    to.drawImage(image, 0, 0);
    return { wide: image.width, kinds: new Set(new Uint32Array(to.getImageData(0, 0, image.width, image.height).data.buffer)).size };
  }, seen.picture);
  says('and is kept beside the answer', seen.picture.startsWith('pictures/7-'), seen.picture.slice(0, 40));
  says('a picture of the canvas comes with something on it', lit.wide === 160 && lit.kinds > 20, JSON.stringify(lit));
  says('an ask nobody knows is said to be so', /dance/.test(odd.fault), JSON.stringify(odd));
  says('what the program measures can be asked for', / seconds, \d+ pictures/.test(recorded.text), JSON.stringify(recorded));
  // This one is not built to be worked on, so the page itself tells what each look takes on the card.
  says('what is worst is told, with where it is written', /\n1\. [\d.]+ ms \| card \| .* \| orbs\/\w+\/lib\.or:\d+/.test(worst.text), JSON.stringify(worst));
  if (process.env.KEEP) require('fs').writeFileSync(process.env.KEEP, JSON.stringify({ told, answer }));
}).catch((e) => says('it goes on to the end', false, e.message));
