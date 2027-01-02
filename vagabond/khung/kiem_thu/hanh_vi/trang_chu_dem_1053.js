/* v1053 (Codex #1025): một lần mở trang chủ chỉ đếm việc MỘT lượt, cho cả số chuông và ô Việc cần làm.
 *
 * Nạp NGUYÊN app_bep.js như trang /bep (cách cai_dat_ns_800.js), chỉ thay cửa ra mạng rawCall và đồng hồ.
 * Mở bằng reset(scrHome) như nút Trang chủ, nên đi qua đủ loadMasters, tcDungHtml, scrHomeVe, vgbGomNhom,
 * vgbNapKhungCo và lượt đếm nền thật. Máy chủ giả giữ lại lời đáp nào ca kiểm muốn giữ.
 *
 *   node trang_chu_dem_1053.js                in JSON kết quả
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
const DEM = /^vagabond\.(chuong|viec_can_lam)\.dem$/;
const quyen1113 = require('./du_lieu_o_1113.cjs').tinh(['System Manager']);
const KHOI_DONG = 'vagabond.nhan_su.khoi_dong', DANH_BA = 'vagabond.khung.ds.danh_ba', CHUONG = 'vagabond.chuong.dem';

function appMoi() {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  let gio = 1790000000000;
  const may = { goi: [], giu: {}, cho: {}, viec: 3, hong: false };
  const kho = () => { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; } }; };
  class DongHo extends Date { constructor(...a) { if (a.length) super(...a); else super(gio); } static now() { return gio; } }
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, Date: DongHo,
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
  const dap = m => {
    if (DEM.test(m) && may.hong) throw new Error('may chu hong');
    if (m === CHUONG) return { viec: may.viec, tin: 2, tong: may.viec + 2 };
    if (m === 'vagabond.viec_can_lam.dem') return { tong: may.viec };
    if (m === KHOI_DONG) return { kho: ['Kho A'], nhom: [], vai: ['System Manager'], quyen_nen: null, o_trang_chu:{user:'thu@vagabond.invalid',ma:quyen1113.ma,danh_muc:{}} };
    if (m === 'vagabond.nhan_su.o_duoc_vao') return {user:'thu@vagabond.invalid',ma:quyen1113.ma,danh_muc:{}};
    if (m === DANH_BA || m === 'frappe.client.get_list') return [];
    if (m === 'frappe.client.get_count') return 0;
    return {};
  };
  g.__api = m => {
    may.goi.push(m);
    let r; try { const x = dap(m); r = () => Promise.resolve(x); } catch (e) { r = () => Promise.reject(e); }
    return may.giu[m] ? new Promise(x => (may.cho[m] = may.cho[m] || []).push(x)).then(r) : r();
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "thu@vagabond.invalid";');
  const doc = id => { const o = tl.getElementById(id); return !o ? 'khong co o' : o.style.display === 'none' ? '' : o.textContent; };
  return {
    may, tua(ms) { gio += ms; },
    async bam() { chay('reset')(chay('scrHome')); await nghi(); },
    async tha(m) { may.giu[m] = false; (may.cho[m] || []).splice(0).forEach(f => f()); await nghi(); },
    ra(tu) { return { dem: may.goi.slice(tu || 0).filter(m => DEM.test(m)), chuong: doc('vgbChuongSo'), viec: doc('vgbSoVCL') }; },
    daGoi(m) { return may.goi.filter(x => x === m).length; }
  };
}

(async function () {
  const r = {};
  let a = appMoi();
  await a.bam(); r.thuong = a.ra(); r.co_ve_lai = a.daGoi(DANH_BA);

  /* Đếm trả lời trước, nạp danh mục về sau, danh bạ màn về cuối cùng (vẽ lại các ô). */
  a = appMoi(); a.may.giu[KHOI_DONG] = a.may.giu[DANH_BA] = true;
  await a.bam(); r.cham_truoc = a.ra().dem.length;
  await a.tha(KHOI_DONG); r.cham_ve_dau = a.ra();
  await a.tha(DANH_BA); r.cham = a.ra();

  /* Ngược lại: đếm trả lời sau cùng, khi trang đã vẽ hai lần. */
  a = appMoi(); a.may.giu[CHUONG] = a.may.giu[DANH_BA] = true;
  await a.bam(); await a.tha(DANH_BA); r.dem_cham_cho = a.ra();
  await a.tha(CHUONG); r.dem_cham = a.ra();

  /* Cùng một phiên: mở lại sau 5 giây lấy số mới, hết việc thì ẩn, hỏng thì im, lần sau hỏi lại. */
  a = appMoi(); await a.bam();
  for (const [ten, viec, hong] of [['lai', 1, false], ['het', 0, false], ['hong', 4, true], ['sau', 4, false]]) {
    a.tua(5000); a.may.viec = viec; a.may.hong = hong;
    const n = a.may.goi.length; await a.bam(); r[ten] = a.ra(n);
  }
  process.stdout.write(JSON.stringify(r));
})().catch(e => { console.error(e.stack); process.exit(1); });
