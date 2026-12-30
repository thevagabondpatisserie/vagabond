/* Chạy từ gốc repo với Playwright: node docs/ve-qua/chup.cjs */
const fs = require('node:fs');
const assert = require('node:assert/strict');
const { chromium } = require('playwright');
const web = 'vagabond/public/web_order/';
const js = fs.readFileSync(web + 'thanh-vien.js', 'utf8');
const tao = js.match(/function tao\([^\n]+/)[0];
const vi = js.slice(js.indexOf('  const NHAN_VC'), js.indexOf('  /* ---------- The Vagabond Club'));
const mon = [{ ten: 'Croissant bơ Échiré nhân hạnh nhân rang', sl: 1, anh: '/assets/vagabond/web_order/og-banh.jpg' }];
const ds = [
  { ma: 'QF28AL', ten: 'Le Petit Cadeau', trang_thai: 'dung_duoc', mon, han: '31/01/2027' },
  { ma: 'QP36MC', ten: 'Le Passeport Vagabond', trang_thai: 'dung_duoc', mon, chon: 1, han: '14/02/2027' },
  { ma: 'QN42BT', ten: 'Birthday Concierge', trang_thai: 'da_dung', ngay_dung: '24/12/2026', uu_dai: '15%' },
  { ma: 'QS97TG', ten: 'Quà sinh nhật', trang_thai: 'het_han', han: '20/12/2026', uu_dai: '10%' }
];

(async () => {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.route('**/*', route => {
      const url = new URL(route.request().url());
      const path = url.pathname.replace(/^\/assets\/vagabond\//, 'vagabond/public/');
      if (url.origin !== 'https://mau.invalid') return route.abort();
      if (path === '/') return route.fulfill({ path: __dirname + '/mau.html' });
      if (/^vagabond\/public\/(web_order|mau_in)\/[\w.-]+$/.test(path)) return route.fulfill({ path });
      return route.abort();
    });
    await page.goto('https://mau.invalid/');
    await page.addScriptTag({ content: `
      const tim = id => document.getElementById(id), so = String;
      const C = (key, text, vars) => text.replace(/{(\\w+)}/g, (_, k) => vars[k]);
      ${tao}
      ${vi}
      veVi({ vi: ${JSON.stringify(ds)} });
    ` });
    for (const width of [360, 390, 1440]) {
      await page.setViewportSize({ width, height: 850 });
      await page.evaluate(async () => {
        await Promise.all(Array.from(document.images, img => img.decode()));
        await document.fonts.ready;
      });
      assert.equal(await page.locator('.ve').count(), 4);
      for (const v of ds.slice(0, 3)) assert.equal(await page.getByRole('img', { name: v.ten, exact: true }).count(), 2);
      const errors = await page.evaluate(() => Array.from(document.querySelectorAll('main,main *'))
        .filter(e => e.clientWidth && (e.scrollWidth > e.clientWidth + 2 ||
          e.matches('.nut-vien') && e.offsetHeight < 44 ||
          e.childElementCount === 0 && parseFloat(getComputedStyle(e).fontSize) < 13))
        .map(e => e.className));
      await page.screenshot({ path: __dirname + '/man-' + width + '.png', fullPage: true });
      assert.deepEqual(errors, [], String(width) + ': ' + errors.join(', '));
    }
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
