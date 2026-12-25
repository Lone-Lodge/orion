// node live.js address file: opens the address in Chromium and holds the right arrow key
// until the file is there. Says what goes wrong in the page. tools/page_live_test.sh runs it.
const fs = require('fs');
const { chromium } = require('playwright');
const [, , address, done] = process.argv;
(async () => {
  const browser = await chromium.launch({
    channel: 'chromium',
    args: ['--no-sandbox', '--enable-unsafe-webgpu', '--use-webgpu-adapter=swiftshader', '--use-angle=vulkan', '--enable-features=Vulkan,DefaultANGLEVulkan,VulkanFromANGLE'],
  });
  const page = await browser.newPage({ viewport: { width: 160, height: 100 } });
  page.on('pageerror', (e) => console.log(`FAIL ${e.message}`));
  await page.goto(address);
  await page.waitForTimeout(300);
  await page.keyboard.down('ArrowRight');
  const until = Date.now() + 60000;
  while (Date.now() < until && !fs.existsSync(done)) await page.waitForTimeout(100);
  console.log(await page.evaluate(() => document.body.innerText));
  await browser.close();
})();
