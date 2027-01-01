/* Chụp màn hình phụ quay ra khách (/man-hinh-khach) bằng ĐÚNG trang và đúng giao thức BroadcastChannel, không chạm site.
   node cong_cu/chup_man_khach.cjs --ra /tmp/mk [--khung 1366x768]
   VGB_QC_THU=<tệp json danh sách quảng cáo> và VGB_ANH_THU=<thư mục ảnh> để xem với ảnh thật để ngoài repo.
   In ra lỗi bố cục: tràn màn, chữ nhỏ, mã QR bé, trang gọi mạng. */
'use strict';
const { chromium } = require('playwright'), fs = require('node:fs'), path = require('node:path');
const goc = path.resolve(__dirname, '..');
const doi = (k, m) => { const i = process.argv.indexOf('--' + k); return i < 0 ? m : process.argv[i + 1]; };
const RA = doi('ra', '/tmp/mk'), [W, H] = doi('khung', '1366x768').split('x').map(Number), GOC = 'http://may-thu.test';
const QC = process.env.VGB_QC_THU ? JSON.parse(fs.readFileSync(process.env.VGB_QC_THU, 'utf8')) : [
  { loai: 'mua', nhan: 'Mùa mẫu', ten: 'Hộp bánh mẫu "Tên Dài Để Thử Xuống Dòng"', mo_ta: 'Nhận bánh đến hết ngày 01/02/2099', anh: '/files/a.svg', gia: 820000, den: '2099-02-01' },
  { loai: 'vi', nhan: 'Mùa mẫu', ten: 'Hộp bánh mẫu', anh: '/files/b.svg', gia: 820000, vi: [1, 2, 3, 4, 5, 6].map(i => ({ ten: 'Bánh Vị Mẫu Số ' + i, anh: '/files/v' + i + '.svg' })) },
  { loai: 'hinh', ten: 'Hình Marketing', anh: '/files/c.svg' }];
const MON = process.env.VGB_MON_THU ? JSON.parse(fs.readFileSync(process.env.VGB_MON_THU, 'utf8')) : [];
const mon = n => Array.from({ length: n }, (_, i) => Object.assign({ ten: i % 3 === 1 ? 'Món mẫu có tên khá dài để thử xuống hai dòng ' + (i + 1) : 'Món mẫu ' + (i + 1), sl: 1 + i % 2, tien: 85000 * (1 + i % 2), anh: '/files/m' + i + '.svg' }, MON[i]));
const don = (n, them) => { const m = mon(n), tong = m.reduce((t, x) => t + x.tien, 0); return Object.assign({ gt: 1, loai: 'trang_thai', tab: 'T', luc: 1, man: 'don', quay: 'The Vagabond Quận 1', mon: m, tong, giam: 0, giam_vi: '', tra: tong - ((them || {}).giam || 0), pt: 'Tiền mặt', qr: null }, them); };
const qr = (g, them) => Object.assign(g, { pt: 'Chuyển khoản', qr: Object.assign({ url: '', bin: '970422', bank: 'MB', stk: '0000000000', ten: 'TIEM BANH MAU', tien: g.tra, nd: 'TCVMAU01', nhan: 0, du: false }, them) });
(async () => {
  fs.mkdirSync(RA, { recursive: true });
  const br = await chromium.launch(), c = await br.newContext({ viewport: { width: W, height: H } }), la = [], loi = [];
  await c.route('**/*', r => {
    const u = new URL(r.request().url()), t = decodeURIComponent(u.pathname);
    if (u.pathname === '/may-thu-ngan') return r.fulfill({ contentType: 'text/html', body: '<p>quầy</p>' });
    if (u.pathname === '/man-hinh-khach') return r.fulfill({ contentType: 'text/html', body: fs.readFileSync(path.join(goc, 'vagabond/www/man-hinh-khach.html'), 'utf8').replace(/\{\{[\s\S]*?\}\}/g, '') });
    if (t.startsWith('/assets/vagabond/')) return r.fulfill({ path: path.join(goc, 'vagabond/public', t.slice(17)) });
    const f = path.join(process.env.VGB_ANH_THU || '/khong', path.basename(t));
    if (fs.existsSync(f)) return r.fulfill({ path: f });
    if (/hong/.test(t)) return r.fulfill({ status: 404 });
    if (t === '/files/logo.png') return r.fulfill({ path: path.join(goc, 'vagabond/public/web_order/logo-trang.png') });
    if (t.startsWith('/files/')) { const m = [...t].reduce((s, x) => s + x.charCodeAt(0) * 7, 0) % 360; return r.fulfill({ contentType: 'image/svg+xml', body: '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="800"><rect width="800" height="800" fill="hsl(' + m + ',45%,70%)"/><circle cx="400" cy="420" r="220" fill="hsl(' + m + ',50%,45%)"/></svg>' }); }
    la.push(u.href); return r.abort();
  });
  const q = await c.newPage(), p = await c.newPage();
  p.on('pageerror', e => loi.push('lỗi trang: ' + e.message));
  await q.goto(GOC + '/may-thu-ngan'); await q.evaluate(() => { window.k = new BroadcastChannel('vagabond-cfd'); });
  await p.goto(GOC + '/man-hinh-khach');
  const gui = g => q.evaluate(x => { x.luc = Date.now(); k.postMessage(x); }, g);
  const chup = async (ten, dem) => {
    await p.waitForTimeout(dem || 1300); await p.screenshot({ path: path.join(RA, ten + '-' + W + 'x' + H + '.png') });
    (await p.evaluate(() => {
      const ra = [], hien = e => { const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1 && e.checkVisibility(); };
      if (document.documentElement.scrollWidth > innerWidth || document.documentElement.scrollHeight > innerHeight) ra.push('tràn màn');
      document.querySelectorAll('#man *, #qc *').forEach(e => { if (!hien(e)) return; const r = e.getBoundingClientRect();
        if (!e.closest('.qcHinh') && (r.right > innerWidth + 1 || r.bottom > innerHeight + 1)) ra.push('lọt ngoài màn: ' + (e.className || e.tagName));
        if (!e.children.length && e.textContent.trim() && parseFloat(getComputedStyle(e).fontSize) < 12.9) ra.push('chữ nhỏ: ' + e.textContent.slice(0, 30)); });
      const a = document.getElementById('qrAnh'); if (a && a.getBoundingClientRect().width < 220) ra.push('mã QR bé ' + a.getBoundingClientRect().width);
      const d = document.getElementById('dsMon'); if (d && hien(d) && d.scrollHeight > d.clientHeight + 1) ra.push('bill bị cắt');
      return [...new Set(ra)];
    })).forEach(x => loi.push(ten + ': ' + x));
  };
  await chup('1-chua-co-quang-cao', 400);
  await gui(don(3)); await chup('2-bill-chua-co-quang-cao', 400);
  await gui(don(0, { man: 'chao' })); await gui({ gt: 1, loai: 'quang_cao', ds: QC });
  await chup('3-ranh');
  await gui(don(3)); await chup('4-bill');
  await gui(qr(don(4, { giam: 50000, giam_vi: 'thành viên' }))); await chup('5-ma-qr');
  await p.waitForTimeout(7000); await gui(qr(don(12))); await chup('6-ma-qr-nhieu-mon');
  await gui(qr(don(4), { nhan: 510000, du: true })); await chup('7-da-nhan');
  await gui(don(0, { man: 'cam_on', tra: 510000, diem: 51 })); await chup('8-cam-on', 500);
  await p.waitForTimeout(8500); await chup('9-ranh-trang-sau');
  if (la.length) loi.push('trang gọi mạng ngoài: ' + la.join(', '));
  await br.close();
  console.log(loi.length ? loi.join('\n') : 'Không lỗi bố cục ' + W + 'x' + H); process.exit(loi.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
