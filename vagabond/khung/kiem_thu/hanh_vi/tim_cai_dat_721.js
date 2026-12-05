/* v721 (anh Việt 05/12/2026): "Mục cài đặt thì không có ô search, em làm ô search cho màn cài đặt nhé."
 * Nạp NGUYÊN app_bep.js như trang /bep, dựng các ô Cài đặt bằng chính vgbODong, mở màn phân hệ Cài đặt
 * bằng scrNhom rồi gõ vào ô tìm như người dùng. Dữ liệu giả.
 *
 *   node tim_cai_dat_721.js                    in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...      chạy trên app ghép của bản cũ để thấy đỏ
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const dom = require('./dom_gia.js');
const APP = process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js');

{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) {
    try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
  };
}
async function nghi() { for (let i = 0; i < 60; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });


function appMoi(khoChung) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [];
  const kho = () => { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoChung || kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) { goi.push({ m: m }); return Promise.resolve({}); };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push({ t: String(t), html: String(html || "") + String((opt || {}).footer || "") }); return f(t, html, opt); }; })(frame);',
    'window.TOAST = []; toast = function (m) { window.TOAST.push(String(m)); };',
    'window.HOI = []; hoiCo = function (t) { window.HOI.push(String(t)); return Promise.resolve(true); };',
    'window.TRA_LOI = "Khách đi nước ngoài"; hoiChu = function (t) { window.HOI.push(String(t)); return Promise.resolve(window.TRA_LOI); };',
    'busy = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["System Manager", "AP Giám đốc"];'
  ].join('\n'));
  return { g, goi, chay, tl };
}



const O = [
  ['CDLOI', 'Cài đặt lõi và API', 'Khoá kết nối, hoá đơn điện tử, ngân hàng, giao hàng, Zalo: điền ngay trên app'],
  ['CDDB', 'Điểm bán', 'Chi nhánh, mã quầy, nguồn đơn'],
  ['CDPT', 'Phương thức thanh toán', 'Máy cà thẻ, ví, công nợ và mã gửi cơ quan thuế'],
  ['CDTK', 'Tài khoản nhận tiền', 'Số tài khoản sinh mã QR, khai riêng được cho từng nguồn đơn'],
  ['CDMI', 'Máy in', 'Sổ máy in từng điểm bán và khổ giấy cho mỗi loại phiếu'],
  ['CDMU', 'Mẫu in ấn', 'Trên tờ hoá đơn và tem in những gì']
];
function dung(a) {
  a.chay('VGB_HUB = {};');
  for (const o of O) a.chay('VGB_HUB[' + JSON.stringify(o[0]) + '] = { cnt: 0, html: vgbODong(' + O.indexOf(o) + ' >= 0 ? ' + JSON.stringify(o[0]) + ' : "", "⚙", ' + JSON.stringify(o[1]) + ', ' + JSON.stringify(o[2]) + ') };');
}
function nhom(a, k) { return a.chay('VGB_NHOM.filter(function (x) { return x.k === ' + JSON.stringify(k) + '; })[0]'); }
function go(a, tu) {
  const o = a.tl.querySelectorAll('#vgbTimNhom')[0];
  o.value = tu; o.oninput();
  const kq = a.tl.querySelectorAll('#vgbNhomKQ')[0], ds = a.tl.querySelectorAll('#vgbNhomDs')[0];
  return { kq_hien: kq.style.display !== 'none', ds_hien: ds.style.display !== 'none',
    dong: kq.querySelectorAll('[data-go]').map(x => x.getAttribute('data-go')), chu: kq.textContent };
}
(async function () {
  const a = appMoi(); dung(a);
  a.chay('scrNhom')(nhom(a, 'KHAC'));
  const o = a.tl.querySelectorAll('#vgbTimNhom')[0];
  const kq = {
    co_o: !!o, goi_y: o ? o.getAttribute('placeholder') : '',
    luc_dau: { kq_hien: a.tl.querySelectorAll('#vgbNhomKQ')[0].style.display !== 'none', ds_dong: a.tl.querySelectorAll('#vgbNhomDs')[0].querySelectorAll('[data-go]').length }
  };
  kq.may_in = go(a, 'may in');
  kq.khong_dau_zalo = go(a, 'zalo');
  kq.mo_ta = go(a, 'ma qr');
  kq.hai_tu = go(a, 'ngan hang tai khoan');
  kq.khong_co = go(a, 'xyz khong co');
  kq.mot_chu = go(a, 'm');
  const o2 = a.tl.querySelectorAll('#vgbTimNhom')[0]; o2.value = 'may in'; o2.oninput(); o2.value = ''; o2.onsearch();
  kq.bam_x = { kq_hien: a.tl.querySelectorAll('#vgbNhomKQ')[0].style.display !== 'none', ds_hien: a.tl.querySelectorAll('#vgbNhomDs')[0].style.display !== 'none' };
  /* Bấm dòng kết quả mở đúng màn. */
  a.chay('window.MO = []; vgbGo = function (k) { window.MO.push(k); };');
  go(a, 'may in');
  a.tl.querySelectorAll('#vgbNhomKQ')[0].querySelectorAll('[data-go]')[0].click();
  kq.bam_dong = a.chay('window.MO');
  /* Ô không có quyền (không có trong VGB_HUB) không lọt vào kết quả. */
  a.chay('delete VGB_HUB.CDMI;');
  a.chay('scrNhom')(nhom(a, 'KHAC'));
  kq.khong_quyen = go(a, 'may in');
  /* Phân hệ khác (Danh mục) không có ô tìm riêng. */
  a.chay('scrNhom')(nhom(a, 'DM'));
  kq.dm_co_o = a.tl.querySelectorAll('#vgbTimNhom').length;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
