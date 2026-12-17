const { chromium } = require('playwright');
const path = require('node:path');
const fs = require('node:fs/promises');
const { pathToFileURL } = require('node:url');
(async () => {
  if (!process.env.PU_CHROMIUM) throw new Error('Cần đặt PU_CHROMIUM là đường dẫn Chromium.');
  const out = path.resolve(__dirname, '../ra');
  await fs.mkdir(out, { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.PU_CHROMIUM, headless: true });
  const errors = [];
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    page.on('pageerror', error => errors.push(error.message));
    page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
    await page.route(/^https?:/, route => { errors.push(`Yêu cầu mạng: ${route.request().url()}`); return route.abort(); });
    for (let n = 1; n <= 5; n++) {
      await page.goto(`${pathToFileURL(path.join(__dirname, 'index.html')).href}#man-${n}`);
      await page.evaluate(() => document.fonts.ready);
      await page.locator(`[data-screen="${n}"]`).waitFor();
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
      if (overflow) errors.push(`Màn ${n}: tràn ngang`);
      const fonts = await page.evaluate(() => document.fonts.check('48px Vagabond') && document.fonts.check('15px Qualy'));
      if (!fonts) errors.push(`Màn ${n}: thiếu phông`);
      await page.screenshot({ path: path.join(out, `pu-${n}.png`) });
    }
    // Exercise the complete flow, including drag targets and visible vocabulary.
    await page.goto(`${pathToFileURL(path.join(__dirname, 'index.html')).href}#man-1`);
    await page.getByRole('button', { name: 'Chơi lượt hôm nay · 3 câu' }).click();
    await page.locator('[data-screen="2"]').waitFor();
    await page.mouse.move(100, 420); await page.mouse.down();
    await page.mouse.move(65, 620, { steps: 12 }); await page.mouse.up();
    await page.locator('[data-screen="3"]').waitFor();
    await page.getByRole('button', { name: 'Câu tiếp theo' }).click();
    for (const meaning of await page.locator('.word .meaning').all()) {
      if (!await meaning.isVisible()) errors.push('Nghĩa tiếng Việt bị ẩn');
    }
    await page.locator('[data-term="almond"]').click();
    if (await page.locator('[data-term="almond"]').getAttribute('aria-pressed') !== 'true') errors.push('Không lật được từ');
    await page.getByRole('button', { name: 'Xong lượt' }).click();
    await page.locator('[data-screen="5"]').waitFor();
    if (await page.locator('[data-croissant]').count() !== 13) errors.push('Sai số croissant');
    if (await page.locator('[data-macaron]').count() !== 20) errors.push('Sai số macaron');
    await page.getByRole('button', { name: 'Vào ca thôi' }).click();
    await page.locator('[data-screen="1"]').waitFor();
    if (errors.length) throw new Error(errors.join('\n'));
    console.log('PASS: 5 ảnh 780×1688, phông, không tràn ngang, không lỗi JS, kéo bánh, lật từ, chuyển màn.');
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
