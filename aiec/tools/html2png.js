// Render a local HTML page to PNG with headless Chromium (Playwright).
//   node aiec/tools/html2png.js page.html out.png 1920 1080
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [html, out, w = '1920', h = '1080'] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(html));
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: out, fullPage: true });
  await browser.close();
})();
