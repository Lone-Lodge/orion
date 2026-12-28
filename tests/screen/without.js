// A page on a machine that has no graphics card for it says why in words for who sits there, and tells whoever works on it.
//   node without.js folder        (a folder that `orbit web` has filled, with index.html in it)
const { says, inPage } = require('./in_page.js');

inPage(process.argv[2], { width: 320, height: 200 }, async (page, find) => {
  await page.addInitScript(() => {
    const is = (name, value) => Object.defineProperty(Navigator.prototype, name, { value });
    is('gpu', undefined);
    is('userAgent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Safari/605.1.15');
    is('maxTouchPoints', 5);
  });
  await page.reload();
  const { faults, webgpu, fingers } = await find('faults/');
  says('an iPad hears which iPadOS it takes', /This iPad.*iPadOS 26/.test(faults[0]), JSON.stringify(faults));
  says('it is told once, with what the machine is', faults.length === 1 && webgpu === false && fingers === 5, JSON.stringify(faults));
  says('the page shows it', (await page.evaluate(() => document.body.innerText)).includes('iPadOS 26'));
  const others = await page.evaluate(() => [cardMissing({ userAgent: 'iPhone', language: 'sv' }, true), cardMissing({ userAgent: 'Windows' }, true), cardMissing({ userAgent: 'iPad' }, false)]);
  says('others hear theirs', /telefonen.*iOS 26/.test(others[0]) && /Chrome/.test(others[1]) && /https/.test(others[2]), JSON.stringify(others));
}).catch((e) => says('it goes on to the end', false, e.message));
