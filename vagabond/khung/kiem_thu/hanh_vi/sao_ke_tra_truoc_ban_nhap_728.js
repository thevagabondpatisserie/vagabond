/* v728 Codex #670: màn Tiền khách trả trước (Sao kê chưa có chứng từ) có bản nháp tự lưu.
   Chạy THẬT khung app (01), màn kế toán (21) và phần tự lưu (48, nạp sau cùng như bản ghép).
   "Máy sập nguồn" = dựng một app mới tinh trên cùng kho localStorage. Chốt:
     1. chọn phiếu thanh toán hợp đồng (kèm khách) rồi rời máy: mở lại cùng dòng sao kê còn nguyên khách, phiếu;
     2. ảnh chuyển khoản chưa gửi không nằm trong bản nháp;
     3. ghi sổ thành công thì xoá bản nháp.
   Dữ liệu trong ca là dữ liệu giả. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = n => fs.readFileSync(path.join(BEP, n), 'utf8');
const KHUNG = doc('01-khung-app.js'), KT = doc('21-ke-toan-khac.js'), SOAN_DO = doc('48-ban-soan-do.js');

function khoMay() {
  const m = new Map();
  return { _m: m, get length() { return m.size; }, key: i => Array.from(m.keys())[i] || null,
    getItem: k => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: k => m.delete(k) };
}
async function nghi() { for (let i = 0; i < 12; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
const DONG = { name: 'BT-GIA-0728', chieu: 'vao', tien: 25000000, ngay: '2026-12-06', mo_ta: 'CONG TY MAU CHUYEN TIEN COC HD-MAU-01', nhom: 'khac' };
const GY = { con: 25000000, rows: [{ name: 'THD-MAU-0001', so_hop_dong: 'HD-MAU-01', khach: 'KH-MAU-1', ten_khach: 'Công ty Mẫu Một', con: 25000000, co_ma: 1, dung_tien: 1 }] };

function appMoi(kho) {
  const tl = dom.taiLieuGia(), nghe = {};
  tl.addEventListener = (l, f) => (nghe[l] = nghe[l] || []).push(f);
  tl.createEvent = () => ({ initEvent(t) { this.type = t; } });
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  let hen = [], soHen = 0, bayGio = 1790000000000;
  const goi = [];
  const g = { console, JSON, Math, Number, String, Object, Array, Promise, Error, RegExp, parseFloat, parseInt, isNaN,
    Date: (function () { function D(x) { return x === undefined ? new Date(bayGio) : new Date(x); } D.now = () => bayGio; return D; })(),
    document: tl, frappe: { session: { user: 'ketoan@vagabond.vn' } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace() {} },
    history: { pushState() {}, replaceState() {}, back() {} }, requestAnimationFrame: f => f(),
    setTimeout: (f, ms) => { soHen++; hen.push({ id: soHen, f, luc: bayGio + (ms || 0) }); return soHen; },
    clearTimeout: id => { hen = hen.filter(x => x.id !== id); } };
  g.window = g; g.localStorage = kho; g.addEventListener = (l, f) => (nghe['w:' + l] = nghe['w:' + l] || []).push(f);
  vm.createContext(g);
  g.__api = async (m, a) => {
    goi.push({ m, a });
    if (m.endsWith('goi_y_tra_truoc')) return JSON.parse(JSON.stringify(GY));
    if (m.endsWith('ghi_tra_truoc')) return { ok: 1, ma: 'ACC-PAY-GIA-1', loi_nhan: 'Đã ghi sổ phiếu nạp.' };
    return {};
  };
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'var __tin = []; function toast(s) { __tin.push(String(s)); } function busy() {} function baoTin(s) { __tin.push("baoTin:" + s); return Promise.resolve(); }',
    'function dSkin() {} function vgbCss() {} function money(x) { return String(x); } function ngayNgan(x) { return String(x); }',
    'function hsNgayVn(x) { return String(x); } function errMsg(e) { return String((e && e.message) || e); }',
    'function confirmSheet() { return Promise.resolve(true); } function hoiCo() { return Promise.resolve(true); }',
    'function hoiChon(t, m, ds) { return Promise.resolve("tiep"); }',
    'function sheetTimKhach() {}',
    'function api(m, a) { return __api(m, a); }',
    'function vgbGomNhom() {} function kmHangChip(s) { return "<div>" + s + "</div>"; } function posChipNut(a, n) { return "<button " + a + ">" + n + "</button>"; }',
    'function hqLaHop() { return false; }',
    'async function scrHome() { frame(APPNAME, "<div class=\\"emp\\">...</div>"); }',
  ].join('\n'), g);
  vm.runInContext(KHUNG, g);
  vm.runInContext('S.user = "ketoan@vagabond.vn"; S.roles = ["Accounts Manager"];', g);
  vm.runInContext(KT, g);
  const boc = SOAN_DO.match(/^(\w+) = sdBoc(?:Hop)?\(/gm).map(x => x.split(' ')[0]);
  boc.forEach(t => { if (typeof g[t] !== 'function') vm.runInContext('function ' + t + '() {}', g); });
  ['bgMoRong', 'bgTay', 'tvTay', 'XK', 'rnd', 'dsTay', 'hdTay', 'hdSua', 'hdGsDong', 'hdGsKieu', 'vdTay', 'cpTay', 'kgForm', 'nccF',
    'dncForm', 'nqSuaMa', 'ctE', 'tcX', 'tq', 'tqd', 'XKT', 'XPV', 'rcvD', 'nhpD', 'mfgD', 'htF', 'htFHop', 'dhF', 'dhOv', 'kmSua']
    .forEach(t => { if (!(t in g)) g[t] = null; });
  vm.runInContext(SOAN_DO, g);
  return {
    g, tl, goi,
    async tua(ms) { bayGio += ms; for (let v = 0; v < 20; v++) { const toi = hen.filter(x => x.luc <= bayGio); if (!toi.length) break; hen = hen.filter(x => x.luc > bayGio); toi.forEach(x => x.f()); await nghi(); } },
    async bam(el) { const ev = dom.suKien('click', {}, el); (nghe.click || []).forEach(f => f(ev)); el.dispatchEvent(ev); await nghi(); },
    /* Đúng như nút Ghi là tiền khách trả trước: dựng trạng thái mới rồi mở màn. */
    async moMan() {
      await g.reset(g.scrHome); await nghi();
      vm.runInContext('skcTt = { r: ' + JSON.stringify(DONG) + ', khach: null, anh: [], phieu: "" }; go(scrSaoKeChoTraTruoc);', g);
      await nghi(); await nghi();
    },
  };
}
const banNhap = kho => Array.from(kho._m.keys()).filter(k => k.indexOf('vgbSoanDo:') === 0);

(async () => {
  const kho = khoMay();
  const a = appMoi(kho);
  await a.moMan();
  const p0 = a.tl.querySelector('[data-skctp="0"]');
  assert(p0, 'màn bày phiếu gợi ý');
  await a.bam(p0);
  vm.runInContext('skcTt.anh = [{ ten: "unc.png", noi_dung: "data:image/png;base64," + new Array(800).join("A") }];', a.g);
  await a.tua(1000);
  const khoa = banNhap(kho);
  assert.equal(khoa.length, 1, 'có đúng một bản nháp: ' + JSON.stringify(khoa));
  assert(/sao_ke_tra_truoc:BT-GIA-0728$/.test(khoa[0]), 'bản nháp theo dòng sao kê: ' + khoa[0]);
  assert(kho.getItem(khoa[0]).indexOf('base64') < 0, 'ảnh chưa gửi không nằm trong bản nháp');

  // App mới tinh, cùng máy: bấm lại nút trên cùng dòng, chọn Mở tiếp.
  const b = appMoi(kho);
  await b.moMan();
  const t = vm.runInContext('skcTt', b.g);
  assert.equal(t.phieu, 'THD-MAU-0001', 'phiếu hợp đồng đã chọn còn');
  assert.deepEqual(t.khach, { ma: 'KH-MAU-1', ten: 'Công ty Mẫu Một' }, 'khách đã chọn còn');
  assert.equal(t.anh.length, 0, 'ảnh phải đính lại');
  vm.runInContext('skcTt.anh = [{ ten: "unc.png", noi_dung: "data:image/png;base64,AAAA" }];', b.g);
  await b.bam(b.tl.getElementById('skcTtOk'));
  await nghi();
  const gui = b.goi.filter(x => x.m.endsWith('ghi_tra_truoc'));
  assert.equal(gui.length, 1, 'đã gửi ghi sổ');
  assert.deepEqual([gui[0].a.giao_dich, gui[0].a.khach, gui[0].a.phieu_hd], ['BT-GIA-0728', 'KH-MAU-1', 'THD-MAU-0001'], 'gửi đúng dòng, khách, phiếu');
  await b.tua(1000);
  assert.equal(banNhap(kho).length, 0, 'ghi sổ thành công thì xoá bản nháp');
  console.log('PASS 728 bản nháp Tiền khách trả trước: mở lại còn khách, phiếu hợp đồng; ảnh không lưu; ghi sổ xong xoá nháp');
})().catch(e => { console.error(e); process.exit(1); });
