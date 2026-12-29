/* v1101 (anh Việt 27/12/2026: "Màn hình của nhân viên sales sao lại hiển thị phân hệ marketing"):
 * mở trang chủ thật bằng vai của từng bộ, in các ô của phân hệ Khách hàng và Marketing mà người đó thấy.
 *
 * Nạp NGUYÊN app_bep.js như trang /bep (cách trang_chu_dem_1053.js), máy chủ giả trả vai theo đối số.
 *   node tach_marketing_1101.js '{"sales":["Sales User","Sales Manager"]}'
 *   NGUON_APP=/tmp/app_bep_cu.js node ...     chạy trên app ghép của bản cũ để thấy đỏ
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
async function nghi() { for (let v = 0; v < 4; v++) { for (let i = 0; i < 60; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); } }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });

async function thay(bo) {
  /* bo là mảng vai, hoặc { vai, kd } với kd là các cờ máy chủ thật trả trong khoi_dong (brief, ke_hoach_mkt, tim_si). */
  const vai = Array.isArray(bo) ? bo : bo.vai, kd = Array.isArray(bo) ? {} : (bo.kd || {});
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const kho = () => { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } }; };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  const quyen = require('./du_lieu_o_1113.cjs').tinh(vai, Object.assign({quyen_nen:null},kd));
  g.__api = m => {
    if (m === 'vagabond.nhan_su.khoi_dong') return Promise.resolve(Object.assign({ kho: ['Kho A'], nhom: [], vai: vai, quyen_nen: null, o_trang_chu:{user:'thu@vagabond.invalid',ma:quyen.ma,danh_muc:{}} }, kd));
    if (m === 'vagabond.khung.ds.danh_ba' || m === 'frappe.client.get_list') return Promise.resolve([]);
    if (m === 'frappe.client.get_count') return Promise.resolve(0);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "thu@vagabond.invalid";');
  chay('reset')(chay('scrHome')); await nghi();
  const hub = chay('VGB_HUB'), nhom = chay('VGB_NHOM');
  const ra = {};
  nhom.forEach(function (n) {
    if (n.k !== 'KHG' && n.k !== 'MKT') return;
    ra[n.k] = n.keys.filter(function (x) { return hub[x]; });
  });
  /* v1217: hai phân hệ tách từ Bán hàng. luoi là các ô lớn thật đang vẽ trên trang chủ, dem là số huy hiệu. */
  const o = tl.getElementById('vgbDuoi').innerHTML;
  ra.luoi = Array.from(o.matchAll(/data-nhom="(\w+)"/g), m => m[1]);
  ['BH', 'TN'].forEach(function (x) { const n = nhom.find(y => y.k === x); ra[x] = n ? n.keys.filter(y => hub[y]) : null; });
  ra.timLap = chay('vgbDanhBaNghiepVu()').map(x => x.k).filter((x, i, a) => a.indexOf(x) !== i);
  if (bo.mo) { ra.mo = {}; for (const d of bo.mo) { chay('vgbGo')(chay('VGB_DUONG')[d]); await nghi(); const v = tl.getElementById('vgb').innerHTML; ra.mo[d] = Array.from(v.matchAll(/data-go="(\w+)"/g), m => m[1]); } }
  ra.ten = nhom.filter(n => n.k === 'KHG' || n.k === 'MKT').map(n => n.ten);
  return ra;
}

(async function () {
  const bo = JSON.parse(process.argv[2]);
  const r = {};
  for (const ten of Object.keys(bo)) r[ten] = await thay(bo[ten]);
  process.stdout.write(JSON.stringify(r));
})().catch(e => { console.error(e.stack); process.exit(1); });
