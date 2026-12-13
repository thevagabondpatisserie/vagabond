/* v800 (Codex #750 P1): vai riêng VGB - Cài đặt nhân sự mở ô Cài đặt nhân sự trên app.
 *
 * Nạp NGUYÊN app_bep.js như trang /bep (cách mo_ho_so_714.js), chỉ thay cửa ra mạng rawCall bằng máy chủ
 * giả. Chuỗi thao tác cho từng vai: mở trang chủ, tìm ô Cài đặt nhân sự, bấm ô đó, máy chủ trả tình trạng
 * nhóm, đọc các nhóm được vẽ, rồi bấm dòng "Email Phòng Nhân sự" và đọc hàm máy chủ được gọi.
 *
 *   node cai_dat_ns_800.js                    in JSON kết quả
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
async function nghi() { for (let i = 0; i < 60; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });

function appMoi(vai) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [];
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
  g.__api = function (m, a) {
    goi.push(m);
    if (m === 'vagabond.bao_cao_ns.cai_dat_tong_quan') return Promise.resolve({ tinh: { chung: ['Đã khai', 'g'], hh: ['Chưa khai', 'x'] } });
    if (m === 'vagabond.onboard.cai_dat_xem') return Promise.resolve({ tho: {}, dung: {}, mac_dinh: {}, email_phong_nhan_su: [], tai_khoan_chon: [], ho_so: { muc: [] }, thu_viec: {} });
    if (m === 'frappe.client.get_list' || m === 'frappe.client.get_count') return Promise.resolve(m === 'frappe.client.get_count' ? 0 : []);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push({ t: String(t), html: String(html || "") }); return f(t, html, opt); }; })(frame);',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ' + JSON.stringify(vai) + ';'
  ].join('\n'));
  return { g, goi, chay, tl };
}

async function thu(vai) {
  const a = appMoi(vai);
  const ra = { o_trang_chu: false, nhom: [], goi: [], khoa: false, mo_email: [] };
  const html = await a.chay('tcDungHtml')({});
  ra.o_trang_chu = html.indexOf('data-go="NSCD"') >= 0;
  /* Bấm ô (người không có ô thì mở thẳng đường dẫn /cai-dat-nhan-su như gõ địa chỉ). */
  a.goi.length = 0;
  a.chay('go')(a.chay('scrNsCdGom'));
  await nghi();
  const ve = a.chay('window.VE');
  const cuoi = ve[ve.length - 1] || {};
  ra.khoa = cuoi.html.indexOf('🔒') >= 0;
  ra.goi = a.goi.slice();
  ra.nhom = a.tl.querySelectorAll('[data-nsgtoi]').map(n => n.getAttribute('data-nsgtoi'));
  const dong = a.tl.querySelectorAll('[data-nsgmo]').filter(n => n.getAttribute('data-nsgmo') === 'chung:0')[0];
  if (dong) {
    a.goi.length = 0;
    dong.click();
    await nghi();
    ra.mo_email = a.goi.slice();
  }
  return ra;
}

(async function () {
  const kq = {
    vai_rieng: await thu(['VGB - Quản lý cửa hàng', 'Sales User', 'VGB - Cài đặt nhân sự']),
    quan_ly: await thu(['VGB - Quản lý cửa hàng', 'Sales User']),
    ke_toan: await thu(['Accounts Manager'])
  };
  process.stdout.write(JSON.stringify(kq));
})().catch(e => { process.stdout.write(JSON.stringify({ loi: String(e && e.stack) })); });
