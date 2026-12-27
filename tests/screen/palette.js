// The palette over tests/screen/palette.or: opened with a key, searched in, turned, remembered, and asked
// from outside through the page's database.
//   node palette.js folder [picture.jpg]
const { says, inPage } = require('./in_page.js');

inPage(process.argv[2], { width: 900, height: 640 }, async (page, find) => {
  await find('numbers/', 'rows');
  let seq = 0;
  const ask = async (...list) => {
    seq++;
    await page.evaluate((what) => write('asks/now', what), { seq, list });
    return JSON.parse((await find(`answers/${seq}-`, 'done')).text);
  };
  const [{ dials }] = await ask({ what: 'dials' });
  says('what can be turned is told', dials.map((d) => `${d.layer} ${d.name} ${d.kind}`).join() === 'palette light number,palette sky choice,palette play once press,palette button switch', JSON.stringify(dials));
  const [turned, none] = await ask({ what: 'dial', name: 'light', to: 0.9 }, { what: 'dial', name: 'moon', to: 1, wait: 1 });
  says('one is turned from outside', turned.turned && turned.dials[0].now === 0.9 && !none.turned, JSON.stringify([turned, none]));
  const [, late] = await Promise.all([ask({ what: 'dial', name: 'moon', to: 1, wait: 3 }), page.waitForTimeout(500).then(() => ask({ what: 'dials' }))]);
  says('what is asked while it answers is heard after', late[0].dials.length === 4, JSON.stringify(late));
  await page.keyboard.press('F2');
  await page.waitForTimeout(500);
  await page.keyboard.type('butt');
  await page.waitForTimeout(500);
  const [{ picture }] = await ask({ what: 'picture', wide: 900 });
  if (process.argv[3]) require('fs').writeFileSync(process.argv[3], Buffer.from((await page.evaluate((at) => held[at].picture, picture)).split(',')[1], 'base64'));
  await page.keyboard.press('Escape');
  await page.waitForTimeout(300);
  const [{ text }] = await ask({ what: 'compare', name: 'sky' });
  says('its values are compared in turns', /^sky, ms for each picture, 4 turns each\nday: picture [\d.]+ .*\nevening: picture /.test(text), text);
  says('and what came of it is sent', JSON.parse((await find('own/compared sky-')).text) === text);
}).catch((e) => says('it goes on to the end', false, e.message));
