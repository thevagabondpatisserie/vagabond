/* v1346 Tiến độ cân 3 lần: chạy thật phần In giấy cho bếp trong DOM giả. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = n => fs.readFileSync(path.join(BEP, n), 'utf8');
const KHUNG = doc('01-khung-app.js'), SX = doc('05-san-xuat.js');
const PHAN = SX.slice(SX.indexOf('var IG = '));
assert(PHAN.indexOf('function scrInGiay') > 0, 'thấy màn In giấy cho bếp trong 05');

/* Codex #921 vòng 3: dựng dòng ô chọn bằng hàm sheet() THẬT của 00-nen.js (bản trong appMoi chỉ là giả). */
const NEN = doc('00-nen.js');
const SHEET_THAT = (function () {
  const i = NEN.indexOf('function sheet(');
  assert(i > 0, 'thấy hàm sheet trong 00-nen');
  let sau = 0, j = NEN.indexOf('{', i);
  for (; j < NEN.length; j++) { if (NEN[j] === '{') sau++; else if (NEN[j] === '}' && --sau === 0) break; }
  return NEN.slice(i, j + 1);
})();
function dongSheetThat(ds) {
  const tl = dom.taiLieuGia();
  const g = { console, String, Array, Object, document: tl, scanBarcode: async () => null, anhNho: (u) => u, anhNhoThe: (u) => "<img src=\"" + u + "\">" };
  vm.createContext(g);
  vm.runInContext('function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }' +
    'function vgbKhop() { return true; }\n' + SHEET_THAT, g);
  g.sheet('Thử', ds, null, () => {}, 'tim');
  const l = tl.querySelector('.shl');
  assert(l, 'sheet thật dựng danh sách');
  return l.innerHTML;
}

async function nghi() { for (let i = 0; i < 12; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
const sao = x => JSON.parse(JSON.stringify(x));

function appMoi(may, moDuoc) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {};
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [], cuaSo = [], kho = {};
  const g = { console, JSON, Math, Number, String, Object, Array, Promise, Error, RegExp, parseFloat, parseInt, isNaN, isFinite, Date,
    document: tl, frappe: { session: { user: 'bep@x' } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace() {} },
    history: { pushState() {}, replaceState() {}, back() {} }, requestAnimationFrame: f => f(),
    setTimeout: () => 0, clearTimeout() {}, addEventListener() {} };
  g.window = g;
  g.localStorage = { getItem: k => (k in kho ? kho[k] : null), setItem: (k, v) => { kho[k] = String(v); }, removeItem() {}, key: () => null, length: 0 };
  g.open = () => {
    if (!moDuoc()) return null;
    const w = { viet: [], dong: false, document: { write(s) { w.viet.push(s); }, open() { w.viet = []; }, close() {} }, close() { w.dong = true; } };
    cuaSo.push(w); return w;
  };
  vm.createContext(g);
  g.__api = async (m, a) => { goi.push({ m, a: sao(a || {}) }); const f = may[m.split('.').pop()]; if (!f) return {}; return sao(await f(a)); };
  g.__chon = [];
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'var __tin = []; function toast(s) { __tin.push(String(s)); } function busy() {}',
    'function dSkin() {} function errMsg(e) { return String((e && e.message) || e); }',
    'var __sheet = []; function sheet(t, ds, c, f, tim) { __sheet.push({ t: t, ds: ds, tim: tim }); var m = __chon.shift(); var it = ds.filter(function (x) { return x.value === m; })[0]; if (it) f(it); }',
    'function api(m, a) { return __api(m, a); }',
    'async function scrHome() { frame(APPNAME, "<div></div>"); }',
    'function today() { return "2026-12-21"; }',
    'function anhMon(url) { return url ? \'<img class="imm" src="\' + h(url) + \'" loading="lazy" alt="">\' : \'<div class="imm immp">🍰</div>\'; }',
    'function num(n) { var v = Math.round((n || 0) * 1000) / 1000; return v.toLocaleString("vi-VN"); }',
    'function dmy(iso) { var p = String(iso).slice(0, 10).split("-"); return p[2] + "/" + p[1] + "/" + p[0]; }',
    'function ngayCong(iso, b) { var d = new Date(String(iso) + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + b); return d.toISOString().slice(0, 10); }',
    'var __ngayHoi = []; function hoiNgay(m, t) { __ngayHoi.push([m, t]); return Promise.resolve(__ngayTra); } var __ngayTra = null;',
  ].join('\n'), g);
  vm.runInContext(KHUNG, g);
  vm.runInContext(PHAN, g);
  const than = () => tl.getElementById('vgbBody');
  return {
    g, tl, goi, cuaSo,
    html() { return than().innerHTML; },
    async bam(sel) { const el = tl.querySelector(sel); assert(el, 'thiếu chỗ bấm ' + sel); await than().onclick({ target: el }); await nghi(); await nghi(); },
    async bamDay(sel) { const el = tl.querySelector(sel); assert(el, 'thiếu nút đáy ' + sel); assert(!than().contains || !than().contains(el), sel + ' nằm ở thanh đáy'); await el.onclick(); await nghi(); await nghi(); },
    day() { const v = tl.querySelector('.vf'); return v ? v.innerHTML : ''; },
    async mo() { await g.reset(g.scrHome); await nghi(); g.go(g.scrInGiay); await nghi(); },
  };
}

function chuanCham(a, chon, ten) {
  const nho = (a.html().match(/font-size:\s*(\d+(?:\.\d+)?)px/g) || []).map(x => parseFloat(x.replace(/[^\d.]/g, ''))).filter(x => x < 13);
  assert.deepEqual(nho, [], ten + ': không có chữ nhỏ hơn 13 điểm');
  chon.forEach(sel => {
    const ds = a.tl.querySelectorAll(sel);
    assert(ds.length, ten + ': có ' + sel);
    ds.forEach(el => {
      const m = (el.getAttribute('style') || '').match(/(?:^|;|\s)(?:min-)?height:\s*(\d+)px/);
      assert(m && +m[1] >= 44, ten + ': ' + sel + ' cao ít nhất 44 điểm');
    });
  });
}

const MON = (so, them) => Object.assign({ ma: 'BTPB9000' + so, ten: 'Món ' + so, anh: '', me: 1000, so: so, du: so >= 3 ? 1 : 0, tb: 990,
  lan: ['2027-01-04', '2027-01-06', '2027-01-09'].slice(0, so).map(n => ({ ngay: n, mot_me: 990 })), chua: [] }, them);
(async () => {
  let sua = 1;
  const kq = () => ({ ds: [MON(1, { chua: [{ ngay: '2027-01-05', vi: 'chưa có số ô ★' }] }), MON(3), MON(0)], du: 1, dang: 1, can: 3, sua });
  const a = appMoi({ tien_do: kq, ghi_tay: kq, can_lai: kq,
    danh_sach_btp: () => ({ ds: [{ ma: 'BTPB90001', ten: 'Món 1', lan: 2 }, { ma: 'BTPB90002', ten: 'Món 2', lan: 0 }, { ma: 'BTPB90005', ten: 'Mousse', lan: 3, so_cai: 1 }], du: 1 }) }, () => true);
  a.g.__hoi = []; a.g.__traHoi = null; a.g.__traSo = 0; a.g.__dongY = false;
  vm.runInContext('function hoiChon(t, m, ds) { __hoi.push(ds.map(function (x) { return x.k; })); return Promise.resolve(__traHoi); } function hoiSo() { return Promise.resolve(__traSo); } function xacNhan() { return Promise.resolve(__dongY); }', a.g);
  const gui = () => a.goi.filter(x => /ghi_tay|can_lai/.test(x.m)).map(x => [x.m.split('.').pop(), x.a]);
  await a.mo();
  chuanCham(a, ['#igTienDo', '[data-igto]'], 'nút tiến độ');
  assert.equal(a.tl.querySelectorAll('[data-igto]').length, 2, 'chỉ còn 1 tờ và 3 tờ');
  await a.bam('#igTienDo');
  const s = a.g.__sheet[0];
  assert.equal(s.t, 'Cân 3 lần: 1 món đã đủ, 1 món đang cân'); assert.equal(s.tim, 'tim');
  assert(s.ds[0].phu.indexOf('Đã cân 1/3 · một mẻ ra 990 g (04/01)') === 0 && s.ds[0].phu.indexOf('Giấy 05/01 chưa tính: chưa có số ô ★') > 0, s.ds[0].phu);
  assert(s.ds[1].phu.indexOf('Đủ 3 lần, đã thôi in') === 0 && s.ds[1].phu.indexOf('trung bình 990 g, công thức 1.000 g') > 0, s.ds[1].phu);
  assert.equal(s.ds[2].phu, 'Chưa cân lần nào');
  /* Ghi tay. */
  a.g.__chon.push('BTPB90001'); a.g.__traHoi = 'ghi'; a.g.__ngayTra = '2027-01-07'; a.g.__traSo = 980;
  await a.bam('#igTienDo'); await nghi(); await nghi();
  assert.deepEqual(gui(), [['ghi_tay', { ma: 'BTPB90001', ngay: '2027-01-07', mot_me: 980 }]]);
  /* Cân lại: không đồng ý thì không gửi. */
  a.g.__chon.push('BTPB90003'); a.g.__traHoi = 'lai'; await a.bam('#igTienDo'); await nghi();
  assert.equal(gui().length, 1, 'chưa đồng ý thì không bỏ số');
  a.g.__dongY = true; a.g.__chon.push('BTPB90003'); await a.bam('#igTienDo'); await nghi(); await nghi();
  assert.deepEqual(gui()[1], ['can_lai', { ma: 'BTPB90003' }]);
  /* Món chưa cân thì không có mục Cân lại. */
  a.g.__traHoi = null; a.g.__chon.push('BTPB90000'); await a.bam('#igTienDo'); await nghi();
  assert.deepEqual(a.g.__hoi[a.g.__hoi.length - 1], ['ghi']);
  /* Người chỉ xem. */
  sua = 0; const n = a.g.__hoi.length; a.g.__chon.push('BTPB90001'); await a.bam('#igTienDo'); await nghi();
  assert.equal(a.g.__hoi.length, n, 'không có quyền sửa thì chạm không mở gì');
  /* Số tờ: đã cân 2 lần chỉ còn 1 tờ. */
  a.g.__chon.push('BTPB90001'); await a.bam('#igChon'); a.g.__chon.push('BTPB90002'); await a.bam('#igChon');
  await a.bam('[data-igto="3"]');
  assert(a.html().indexOf('In 4 tờ') >= 0, 'một tờ lần 3 cộng ba tờ món mới');
  assert(a.html().indexOf('BTPB90001 · Đã cân 2/3') >= 0);
  /* Mousse đủ rồi vẫn chọn được, thêm đúng một tờ chỉ ghi số cái. */
  a.g.__chon.push('BTPB90005'); await a.bam('#igChon');
  assert(a.html().indexOf('In 5 tờ') >= 0 && a.html().indexOf('BTPB90005 · Đủ 3 lần, chỉ ghi số cái') >= 0, 'tờ số cái');
  console.log('OK');
})().catch(e => { console.error(e); process.exit(1); });
