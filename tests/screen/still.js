// What is on the card is read back in a page, and the game goes on.
//   node still.js folder        (a folder that `orbit web` has filled, with index.html in it)
const { says, inPage } = require('./in_page.js');

inPage(process.argv[2], { width: 320, height: 200 }, async (page) => {
  const said = () => page.evaluate(() => document.body.innerText);
  await page.waitForFunction(() => /still: read|orion: /.test(document.body.innerText), null, { timeout: 60000 }).catch(() => {});
  const text = await said();
  says('all is read back', (text.match(/^ok /gm) || []).length === 4 && text.includes('still: read'), text);
}).catch((e) => says('it goes on to the end', false, e.message));
