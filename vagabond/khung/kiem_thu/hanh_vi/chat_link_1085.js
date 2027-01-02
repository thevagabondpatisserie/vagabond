'use strict';
/* v1085 (anh Việt 27/12/2026: link trong chat không bấm được; tin đã gửi mà màn chat không hiện). Chạy THẬT htkVeDaiTin,
   htkGuiQr, htkGuiXacNhan, htkChotDon của 97-hop-thu.js trên DOM giả, API giả. */
const fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
const TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
const doc = dg.taiLieuGia(); let goi = [], hong = false, mo = 0;
const tin = [{name: 'a', hoi_thoai: 'HT1', chieu: 'Ra', loai: 'Chữ', luc: '2026-12-26 10:00:00', nguon: 'Sales', trang_thai: 'Đã gửi',
  noi_dung: 'Xem <b>đơn</b>:\nhttps://x.vi-du.test/don-hang/1-ab?a=1&b=2. Cảm ơn'}, {name: 'b', hoi_thoai: 'HT1', chieu: 'Vào', loai: 'Chữ', luc: '2026-12-26 10:01:00', nguon: 'Khách',
  trang_thai: 'Đã nhận', noi_dung: 'https://x.vi-du.test/"onclick="alert(1) javascript:alert(2)'}];
const m = () => ({ht: {name: 'HT1', kenh: 'zalo', ten_hien: 'Khách Thử'}, giai_doan: [], cua_so: {mo: 1, chu: 'Còn 3 ngày'}, du_thao: [], tin: tin.slice()});
const ctx = {console, setTimeout: f => { f(); return 0; }, clearTimeout() {}, location: {origin: 'https://app.vi-du.test'}, window: {innerWidth: 390, addEventListener() {}}, document: doc,
  h: s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'), money: n => String(n), busy() {}, toast() {}, vgbGo() {}, back() {}, sheet() {},
  confirmSheet: async () => true, vgbODangGo: () => null, vgbVeGiuO: (g, html) => { g.innerHTML = html; return false; },
  api: async (u) => { goi.push(u.split('.').pop()); if (hong && /gui_qr/.test(u)) throw Error('hong'); return /\.mo$/.test(u) ? m() : {ok: 1, loi_nhan: 'xong'}; }};
vm.createContext(ctx); vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);
const nghi = async () => { for (let i = 0; i < 8; i++) await new Promise(r => setImmediate(r)); };
(async () => {
  const ra = {}, el = doc.createElement('div'); doc.body.appendChild(el);
  el.innerHTML = '<div class="hk-dai"></div><div class="hk-gopw"></div><div class="hk-tinw"></div><div class="hk-soan"></div>';
  el.hkM = m(); el.hkHt = 'HT1';
  const cuon = {scrollHeight: 5000, clientHeight: 500, scrollTop: 100}, o = {cuon};
  ctx.htkVeDaiTin(el, 'HT1', o);
  const w = el.querySelector('.hk-tinw').innerHTML, a = el.querySelector('.hk-tinw').querySelectorAll('a').map(x => String(x.getAttribute('href')).replace(/&amp;/g, '&'));
  ra.link = a.length === 2 && w.includes('target="_blank" rel="noopener noreferrer"');
  ra.an_toan = !/<b>/.test(w) && !/<[^>]*\son\w+=/i.test(w.replace(/&quot;/g, '')) && !/href="javascript/.test(w) && a[1] === 'https://x.vi-du.test/';
  ra.dau_cau = a[0] === 'https://x.vi-du.test/don-hang/1-ab?a=1&b=2';
  ctx.htkTinRa = () => { mo++; };
  const bb = el.querySelector('[data-tinra]');
  bb.onclick({target: {closest: s => s.split(',').indexOf('a') >= 0 ? {} : null}}); ra.bam_link = mo === 0;
  bb.onclick({target: {closest: () => null}}); ra.bam_tin = mo === 1;
  ctx.HTK_MO = {el, ht: 'HT1', o};
  const thu = async f => { goi = []; cuon.scrollTop = 100; await f(); await nghi(); return goi.includes('mo') && cuon.scrollTop === 5000; };
  const don = {name: 'D1', ma_don: '1', tong: 1000};
  ra.qr = await thu(() => ctx.htkGuiQr(don));
  ra.xac_nhan = await thu(() => ctx.htkGuiXacNhan(Object.assign({}, don)));
  ra.chot = await thu(() => ctx.htkChotDon(don));
  /* Sales đã sang khách khác trong lúc chờ: không vẽ đè, không cuộn màn khách mới. */
  ra.hoi_thoai_khac = !(await thu(async () => { const g = ctx.api; ctx.api = async (u, b) => { if (/gui_qr/.test(u)) { el.hkHt = 'HT2'; ctx.HTK_MO = {el, ht: 'HT2', o}; } return g(u, b); }; await ctx.htkGuiQr(don); ctx.api = g; }));
  el.hkHt = 'HT1'; ctx.HTK_MO = {el, ht: 'HT1', o}; hong = true;
  ra.loi_khong_tai = !(await thu(() => ctx.htkGuiQr(don)));
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { console.error(e); process.exit(1); });
