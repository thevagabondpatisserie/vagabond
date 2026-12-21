/* v929 (Codex #909): lối vào In giấy cho bếp cho MỌI vai xem được công thức, không chỉ bếp.
   Chạy THẬT khung app (01) và trang chủ (02) trong node. Chốt:
     1. Người bếp (isBep): Trang chủ gom được ô INGIAY.
     2. Vai chỉ xem công thức (Quầy Bar, Quản lý công thức: ctXemDuoc mà không isBep): vẫn có ô INGIAY.
     3. Không xem được công thức: không có ô INGIAY.
   Chạy trên bản cũ để thấy ca đỏ: TRANG_CHU_NGUON=/tmp/02.js node ... */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const doc = n => fs.readFileSync(path.join(BEP, n), 'utf8');
const KHUNG = doc('01-khung-app.js');
const TRANG = process.env.TRANG_CHU_NGUON ? fs.readFileSync(process.env.TRANG_CHU_NGUON, 'utf8') : doc('02-trang-chu.js');

async function nghi() { for (let i = 0; i < 30; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

async function oTrangChu(bep, xemCt) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {};
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  if (!tl.head) tl.head = tl.createElement('head');
  const g = { console, JSON, Math, Number, String, Object, Array, Promise, Error, RegExp, parseFloat, parseInt, isNaN, Date,
    document: tl, frappe: { session: { user: 'nv@x' } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace() {} },
    history: { pushState() {}, replaceState() {}, back() {} }, requestAnimationFrame: f => f(),
    setTimeout: () => 0, clearTimeout: () => {}, setInterval: () => 0 };
  g.window = g; g.localStorage = { getItem: () => null, setItem() {}, removeItem() {} }; g.addEventListener = () => {};
  vm.createContext(g);
  g.__goi = async (loai, ten) => {
    if (loai === 'ds') return [];
    if (ten === 'vagabond.ghim.lay') return { ghim: [], toi_da: 5 };
    if (ten === 'vagabond.khung.ds.danh_ba') return [];
    return { so: 0 };
  };
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast() {} function busy() {} function dSkin() {} function money(x) { return String(x); }',
    'function today() { return "2026-12-21"; } function errMsg(e) { return String((e && e.message) || e); }',
    'function confirmSheet() { return Promise.resolve(true); }',
    'function api(m, a) { return __goi("api", m, a); }',
    'function bsSoTrangChu() {} function vgbVeGhim() {} function shortWh(x) { return String(x || ""); }',
  ].join('\n'), g);
  vm.runInContext(KHUNG, g);
  vm.runInContext(TRANG, g);
  vm.runInContext([
    'getList = function (dt, a) { return __goi("ds", dt, a); };',
    'S.user = "nv@x"; S.wh = ["Kho"]; S.roles = ["Quầy Bar"];',
    'S.quyenNen = { bao_cao: false, bang_sang: false };',
    'isBep = function () { return ' + bep + '; }; isKho = function () { return false; }; isRnd = function () { return false; }; isSales = function () { return false; };',
    'ctXemDuoc = function () { return ' + xemCt + '; }; myPayStates = function () { return []; }; myPayRoleLabel = function () { return ""; };',
    'WODONE = ["Completed"]; nenCoQuyen = function () { return false; };',
  ].join('\n'), g);
  (TRANG.match(/coQuyen\w+|coMoCaiDatNs/g) || []).forEach(t => { if (typeof g[t] !== 'function') vm.runInContext(t + ' = function () { return false; };', g); });
  g.reset(g.scrHome); await nghi(); await nghi();
  return Object.keys(g.VGB_HUB || {});
}

(async function () {
  let hong = 0;
  const ca = async (ten, f) => { try { await f(); console.log('  ĐẠT   ' + ten); } catch (e) { hong++; console.log('  HỎNG  ' + ten + '\n        ' + e.message); } };
  await ca('người bếp có ô In giấy cho bếp', async () => assert((await oTrangChu(true, true)).includes('INGIAY'), 'thiếu INGIAY'));
  await ca('vai chỉ xem công thức (Quầy Bar) vẫn có ô In giấy cho bếp', async () => {
    const k = await oTrangChu(false, true);
    assert(k.includes('CTBOM'), 'không gom được ô nào của vai xem công thức: ' + k.join(','));
    assert(k.includes('INGIAY'), 'vai xem công thức thiếu ô INGIAY');
  });
  await ca('không xem được công thức thì không có ô In giấy cho bếp', async () => assert(!(await oTrangChu(false, false)).includes('INGIAY'), 'thừa INGIAY'));
  if (hong) { console.log('in_giay_929_trang_chu: ' + hong + ' ca hỏng'); process.exit(1); }
  console.log('in_giay_929_trang_chu: 3 ca đạt');
})();
