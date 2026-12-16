/* Chạy khi môi trường đã có Playwright và Chromium. Không cài hoặc tải gói. */
const { chromium } = require('playwright');
const { pathToFileURL } = require('node:url');
const path = require('node:path');
(async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, reducedMotion: 'reduce', isMobile: true, hasTouch: true });
    const url = pathToFileURL(path.join(__dirname, 'bang-xem.html')).href;
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    async function ready() {
      await page.waitForFunction(() => document.documentElement.dataset.sanSang === '1', null, { timeout: 25000 });
      if (await page.locator('#notice').isVisible()) throw new Error(await page.locator('#notice').innerText());
      if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)) throw new Error('Trang bị tràn ngang');
    }
    await page.goto(url);
    await ready();
    // Đi qua từng thẻ để renderer chung chép đủ hình trước ảnh toàn trang.
    for (const card of await page.locator('.card').all()) {
      await card.scrollIntoViewIfNeeded();
      await page.waitForFunction(id => document.getElementById(id).querySelector('canvas').dataset.goc !== undefined, await card.getAttribute('id'));
    }
    await page.evaluate(() => scrollTo(0, 0));
    await page.screenshot({ path: path.join(__dirname, 'anh-xem-390.png'), fullPage: true });
    for (const angle of [0, 90, 180, 270]) {
      // Điều hướng mới để script đọc lại hash và khóa đúng góc.
      await page.goto('about:blank');
      await page.goto(url + '#nv=meo-muop&dang=chao&cap=3&goc=' + angle);
      await ready();
      const card = page.locator('#meo-muop');
      const actual = Number(await card.locator('canvas').getAttribute('data-goc'));
      if (Math.abs(actual - angle) > .001) throw new Error('Góc chụp không đúng: ' + actual);
      await card.screenshot({ path: path.join(__dirname, 'meo-muop-goc-' + angle + '.png') });
    }
    if (errors.length) throw new Error(errors.join('\n'));
    console.log('Đã chụp trang 390 px và bốn góc mèo mướp.');
  } finally { await browser.close(); }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
