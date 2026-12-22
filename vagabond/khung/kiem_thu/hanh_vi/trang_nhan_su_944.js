/* v944: chạy THẬT mã của trang nhân sự (templates/doi_tac_ns.html) với trình duyệt giả tối thiểu, và các
   hàm thuần của app. Dữ liệu giả. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const GOC = path.join(__dirname, '..', '..', '..');
const doc = (p) => fs.readFileSync(path.join(GOC, p), 'utf8');

function lay(src, ten) {
  const i = src.indexOf('function ' + ten + '(');
  assert(i >= 0, 'thiếu hàm ' + ten);
  let j = src.indexOf('{', i), n = 0;
  for (; j < src.length; j++) { if (src[j] === '{') n++; else if (src[j] === '}' && !--n) break; }
  return src.slice(i, j + 1);
}
const h = (x) => String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');

function trang(traLoi) {
  const js = doc('templates/doi_tac_ns.html').match(/<script>([\s\S]*)<\/script>/)[1];
  const o = {}, nghe = {}, goi = [];
  const the = (k) => o[k] || (o[k] = { innerHTML: '', className: '', focus() {}, setAttribute(a, v) { this[a] = v; }, querySelector: () => the('trong') });
  const goc = { set innerHTML(v) { o.khung = v; Object.keys(o).forEach((k) => { if (k[0] === '[') delete o[k]; }); }, get innerHTML() { return o.khung; },
    addEventListener(t, f) { nghe[t] = f; }, querySelector: (s) => { const m = s.match(/^\[(data-[a-z]+)\]$/); return m ? (o.khung.includes(m[1]) ? the(s) : null) : the(s); } };
  const hop = { document: { getElementById: () => goc, addEventListener() {}, hidden: false }, sessionStorage: { getItem: () => 'phien', setItem() {}, removeItem() { hop.xoa = 1; } },
    fetch: async (u, x) => { goi.push([u, x]); return { ok: true, status: 200, json: async () => ({ message: traLoi(u) }) }; },
    setInterval() {}, setTimeout() {}, addEventListener() {}, history: { pushState() {} }, scrollTo() {}, console };
  hop.window = hop;
  vm.runInNewContext(js, hop);
  const bam = (a, v) => nghe.click({ target: { closest: (s) => s === '[' + a + ']' ? { getAttribute: () => v } : null } });
  return { o, goi, hop, bam };
}
const cho = () => new Promise((r) => setImmediate(() => setImmediate(() => setImmediate(r))));
const N = { nhan_vien: 'NV1', ma: 'VG1', ho_ten: '<img src=x onerror=1>', email: 'a@example.com', bo_phan: 'Kho', nhom: 'Còn thiếu', chu: 'Thiếu lương', mau: 'r', du_muc: 4, tong_muc: 5 };
const KQ = { ok: 1, moc: 'm', luc: '2026-12-22 09:14', email: 'x@example.com', thang: '2026-12', cac_thang: ['2026-12', '2026-11'], ky: { khoa: 0 }, ky_thang: [], ngay_khoa: 2,
  so: { dang_lam: 1, moi: 0, nghi: 0, thieu: 1 }, nguoi: [N, Object.assign({}, N, { nhan_vien: 'NV2', ho_ten: 'Lê Thử', bo_phan: 'Sales', nhom: 'Đủ thông tin' })], thay_doi: [] };

(async () => {
  let t = trang(() => KQ);
  await cho();
  assert(!t.o['[data-ds]'].innerHTML.includes('<img'), 'tên người phải thoát ký tự');
  assert(t.o['[data-ds]'].innerHTML.includes('&lt;img'), 'có dòng người');
  assert(t.goi.every((g) => g[1].method === 'POST' && g[1].credentials === 'omit' && !g[0].includes('phien')), 'mã phiên không nằm trên đường link, không gửi cookie');
  assert(!t.o['[data-bang]'].innerHTML.includes('chip'), 'chip lọc phải nằm sau nút Lọc');
  t.bam('data-loc');
  assert(t.o['[data-bang]'].innerHTML.includes('Mọi bộ phận') && t.o['[data-bang]'].innerHTML.includes('Tháng 11/2026'), 'bấm Lọc mới sổ chip');
  t.bam('data-bp', 'Sales');
  assert(t.o['[data-ds]'].innerHTML.includes('Lê Thử') && !t.o['[data-ds]'].innerHTML.includes('NV1'), 'lọc bộ phận');
  t = trang(() => ({ ok: 0, ly_do: 'chua_dang_nhap' }));
  await cho();
  assert(t.hop.xoa && t.o.khung.includes('Phiên đã hết hạn'), 'phiên hết hạn về cửa đăng nhập');

  const a = doc('public/js/app_bep.js');
  const ngu = vm.createContext({ h, ccChip: (c) => '[' + c + ']', hsChip: (c) => '[' + c + ']' });
  ['hsTuSuaHtml', 'tnsMuc', 'tnsHangNguoi', 'pdiThangTruoc', 'pdiThangChu'].forEach((f) => vm.runInContext(lay(a, f), ngu));
  assert.strictEqual(ngu.hsTuSuaHtml({ tu_sua: 0 }), '');
  assert(ngu.hsTuSuaHtml({ tu_sua: 1, email: 'a@example.com', tk_cho: { tt: 'Chờ Kế toán', moi: '<b>', mau: 'y' } }).includes('[Chờ xác nhận]'));
  assert(!ngu.hsTuSuaHtml({ tu_sua: 1, tk_cho: { tt: 'Không xác nhận', moi: '<b>', ly_do: '<i>' } }).match(/<b>|<i>/));
  assert.deepStrictEqual([ngu.tnsMuc({}, ''), ngu.tnsMuc({ thieu: [1] }, ''), ngu.tnsMuc({ thieu: [1], cho: [1] }, ''), ngu.tnsMuc({ cho: [1] }, 'nguoi')], ['nguoi', 'thieu', 'cho', 'nguoi']);
  assert.deepStrictEqual([ngu.pdiThangTruoc('2026-12', 1), ngu.pdiThangTruoc('2027-01', 1), ngu.pdiThangTruoc('2027-02', 3), ngu.pdiThangTruoc('', 1)], ['2026-11', '2026-12', '2026-11', '']);
  const AI = [{ ma: 'H1', ho_ten: '<b>Đặng Thử', bo_phan: 'Kho', hien: 1 }, { ma: 'H2', ho_ten: 'Lê Mẫu', bo_phan: 'Giám đốc', hien: 0 }];
  assert(ngu.tnsHangNguoi(AI, 'dang').includes('data-tnshien="H1" data-bat="0"') && !ngu.tnsHangNguoi(AI, 'dang').match(/H2|<b>/), 'tìm không dấu, thoát ký tự');
  assert(ngu.tnsHangNguoi(AI, '').includes('data-tnshien="H2" data-bat="1"') && ngu.tnsHangNguoi(AI, 'zz').includes('Không có ai'));
  console.log('đạt');
})().catch((e) => { console.error(e.message); process.exit(1); });
