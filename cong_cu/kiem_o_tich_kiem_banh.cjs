/* v1128 (PR 1101): đo ô tích của màn duyệt menu đặt trước trên Chromium thật.
   Trang Kiểm bánh chạy trong khung website của Frappe. Khung đặt cho mọi ô tích
   appearance none, width var(--checkbox-size) !important và nền --primary, nên
   ô tích trên site từng còn 14x22, nền đen, trong khi ảnh chụp ở máy vẫn đẹp.
   Ca này nạp cả trang thật (html + js), đặt CSS ô tích của Frappe đứng trước,
   mở màn bằng đúng các nút người dùng bấm rồi đo.
   KHUNG chép từ frappe version-16: public/scss/element/checkbox.scss và
   common/css_variables.scss. Nâng Frappe thì đối chiếu lại.
   NODE_PATH trỏ tới Playwright đã cài. Dữ liệu giả, chặn mọi mạng ngoài.
   VGB_TRANG=<tệp html> để chạy trên bản trang khác (dùng khi thử mã cũ). */
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(process.env.VGB_TRANG || path.join(root, 'vagabond/trang/kiem-banh.html'), 'utf8');
const js = fs.readFileSync(path.join(root, 'vagabond/trang/kiem-banh.js'), 'utf8');

const KHUNG = `
:root{--checkbox-size:14px;--checkbox-right-margin:8px;--gray-500:#999;--gray-300:#e2e2e2;--primary:#171717;
--checkbox-focus-shadow:0 0 0 2px var(--gray-300);
--checkbox-gradient:linear-gradient(180deg,var(--primary) -124.51%,var(--primary) 100%)}
@media (max-width:767.98px){:root{--checkbox-size:18px}}
input[type="checkbox"]{position:relative;width:var(--checkbox-size) !important;height:var(--checkbox-size);
margin-right:var(--checkbox-right-margin) !important;background-repeat:no-repeat;background-position:center;
border:1px solid var(--gray-500);box-sizing:border-box;border-radius:4px;-webkit-appearance:none;appearance:none}
input[type="checkbox"]:checked{background-color:var(--primary);background-image:var(--checkbox-gradient);
background-size:100%;box-shadow:none;border:none}
input[type="checkbox"]:focus{outline:none;box-shadow:var(--checkbox-focus-shadow)}`;

const vn = i => new Date(Date.now() + 7 * 3600e3 + i * 864e5).toISOString().slice(0, 10);
const co = (ma, cm, so) => ({ma, cm, ban: 20, goi_y: so, so});
const MENU = {thang: '2027-01', ten: 'tháng 1/2027', duyet: 0, nguoi: '', luc: '', so_co: 0, den: '2027-01-31', dong: 0,
  banh: Array.from({length: 12}, (_, i) => ({ten: 'Bánh Thử ' + (i + 1), anh: '', deu: i < 8 ? 1 : 0, ban: 40,
    chon: i < 8 ? 1 : 0, sizes: [co('T' + i + 'A', 12, 3), co('T' + i + 'B', 16, 2)]}))};
const DONG = {ma_hang: 'THU00001', ten_banh: 'Bánh Thử, size 12cm', hinh: '', ton_cu: 0, nsx_cu: '', ton_d2: 0, nsx_d2: '',
  ton_d1: 3, nsx_d1: '', sx: 2, huy: 0, da_dat: 1, phat_sinh: 0, ten_khach_ps: '', cho_chot: 0, ten_khach_cho: '',
  don_khac: 0, ten_khach_khac: '', co_the_ban: 4, tat_web: 0, tat_web_den: ''};
const XA = {den: '2027-01-31', tran: 5, nguoi: 'Người Thử', luc: vn(0) + ' 11:30', mo: 1, cuoi: '2027-01-31',
  ma: ['THU00001'], xa_nhat: vn(61), thang: {}, menu: [{thang: '2027-01', ten: 'tháng 1/2027', duyet: 0, nguoi: '', luc: '', so_co: 0}]};
function api(u) {
  if (u.includes('menu_dat_truoc.xem')) return MENU;
  if (u.includes('quyen_btp')) return {sua: 1, sua_web_xa: 1};
  if (u.includes('bang_btp')) return {cap_nhat_luc: '', web_xa: XA, dong: [{ma_hang: 'THU00001', ten_banh: 'Bánh Thử',
    hinh: '', so_btp: 6, so_decor: 2, ghi_chu: '', doi: {}, web: []}]};
  if (u.includes('kiem_banh.')) return {ngay: vn(0), co_so: 1, tinh_trang: 'Dang ban', dong_bo_luc: '', chot_luc: '', dong: [DONG]};
  return {};
}
const do_o = l => l.evaluate(e => {
  const k = getComputedStyle(e), o = e.getBoundingClientRect();
  return {rong: o.width, cao: o.height, nen: k.backgroundColor, dau: k.backgroundImage.startsWith('url('), chon: e.checked};
});
(async () => {
  const trinh = await chromium.launch({headless: true, ...(process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH
    ? {executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH} : {})});
  try {
    for (const rong of [390, 1280]) {
      const p = await trinh.newPage({viewport: {width: rong, height: 844}, timezoneId: 'Asia/Ho_Chi_Minh'});
      const loi = [];
      p.on('pageerror', e => loi.push(String(e)));
      await p.route('**/*', r => {
        const u = r.request().url();
        if (u.includes('/api/')) return r.fulfill({json: {message: api(u)}});
        if (u.endsWith('/kiem-banh')) return r.fulfill({contentType: 'text/html', body:
          '<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><style>' + KHUNG
          + '</style><body style="margin:0">' + html + '<script>' + js + '</script>'});
        return r.abort();
      });
      await p.goto('http://kb.test/kiem-banh');
      /* v1419: dòng này nằm trong khung Việc khác đang gập; menu chờ duyệt phải thấy ngay trên dòng gập. */
      await p.waitForFunction(() => document.querySelector('#kb-khac-so').textContent === 'Menu chờ duyệt');
      await p.locator('.kb-khac > summary').click();
      await p.locator('#kb-wx-sua').click();
      await p.locator('[data-menu]').click();
      const o = p.locator('#kb-mn-t0');
      await o.waitFor();
      const co_chon = {rong: 22, cao: 22, nen: 'rgb(18, 22, 25)', dau: true, chon: true};
      const bo_chon = {rong: 22, cao: 22, nen: 'rgb(255, 255, 255)', dau: false, chon: false};
      assert.deepEqual(await do_o(o), co_chon, rong + ' px: ô đang chọn');
      await o.click();
      assert.deepEqual(await do_o(o), bo_chon, rong + ' px: bấm bỏ chọn');
      await o.click();
      assert.deepEqual(await do_o(o), co_chon, rong + ' px: bấm chọn lại');
      assert.deepEqual(loi, [], 'trang không báo lỗi');
      await p.close();
      console.log('PASS ô tích màn duyệt menu ở ' + rong + ' px');
    }
  } finally { await trinh.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
