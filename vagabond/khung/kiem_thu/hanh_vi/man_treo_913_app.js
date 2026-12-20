/* v913 (Codex #883): ca hồi quy chạy NGUYÊN app_bep.js như trang /bep (cách bao_tri_838.js), đi đúng đường
 * người dùng: bấm ô Phiếu yêu cầu sản xuất ở trang chủ (vgbGo('Manufacture') -> hàm bọc go(...) ->
 * render() -> scrMRList). Máy chủ giả ở tầng fetch: lời gọi frappe.client.get_list trả 403 PermissionError
 * như Frappe trả cho tài khoản Website User chưa có vai; frappe.auth.get_logged_user trả người đang đăng
 * nhập (phiên còn), nên lỗi đi qua rawCall, srvErr, api thật. Bấm Thử lại khi máy chủ đã cho quyền thì
 * màn vẽ danh sách. Dữ liệu giả.
 *
 *   node man_treo_913_app.js                         in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...            chạy trên app ghép bản khác để thấy đỏ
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

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

const PHIEU = [{ name: 'YCSX-GIA-0001', transaction_date: '2026-12-20', schedule_date: '2026-12-21', status: 'Pending', docstatus: 1,
  set_warehouse: 'Kho Giả - TV', set_from_warehouse: null, owner: 'gia@vagabond.invalid', title: 'YCSX-GIA-0001', custom_bep_nhan: 'Bếp Pastry', trang_thai_bep: '' }];

function traLoi(status, obj) {
  const t = JSON.stringify(obj);
  return Promise.resolve({ ok: status >= 200 && status < 300, status: status, text: () => Promise.resolve(t), json: () => Promise.resolve(obj) });
}

function appMoi() {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [];
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'bep@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder, AbortController
  };
  g.window = g; g.self = g;
  g.__coQuyen = false;
  g.fetch = function (url, o) {
    const m = String(url).replace(/^.*\/api\/method\//, '');
    let a = {};
    try { a = JSON.parse((o && o.body) || '{}'); } catch (e) { }
    goi.push(m + (a.doctype ? ':' + a.doctype : ''));
    if (m === 'frappe.auth.get_logged_user') return traLoi(200, { message: 'bep@vagabond.invalid' });
    if (m === 'frappe.client.get_list' && a.doctype === 'Material Request') {
      if (!g.__coQuyen) {
        return traLoi(403, { exc_type: 'PermissionError', _server_messages: JSON.stringify([JSON.stringify({ message: 'Không đủ quyền truy cập Material Request' })]) });
      }
      return traLoi(200, { message: PHIEU });
    }
    if (m === 'frappe.client.get_list') return traLoi(200, { message: [] });
    return traLoi(200, { message: {} });
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'toast = function () {}; busy = function () {};',
    'S.user = "bep@vagabond.invalid"; S.wh = ["Kho Giả - TV"]; S.roles = [];'
  ].join('\n'));
  return { g, goi, chay, tl };
}

process.on('unhandledRejection', function () { });
(async function () {
  const kq = {};
  const a = appMoi();
  a.chay('reset(function () { frame("Trang chủ giả", "<div>trang chủ</div>"); })'); await nghi();
  /* Đúng đường trang chủ: bấm ô Phiếu yêu cầu sản xuất. */
  a.chay('vgbGo')('Manufacture'); await nghi(); await nghi(); await nghi();
  const than = () => { const b = a.tl.getElementById('vgbBody'); return b ? b.innerHTML : ''; };
  const b1 = than();
  kq.thieu_quyen = {
    da_hoi_may_chu: a.goi.indexOf('frappe.client.get_list:Material Request') >= 0 ? 1 : 0,
    con_dong_ho: b1.indexOf('⏳') >= 0 ? 1 : 0,
    co_the_loi: b1.indexOf('data-vgbmanhong') >= 0 ? 1 : 0,
    noi_quyen: b1.indexOf('chưa có quyền xem mục này') >= 0 ? 1 : 0,
    cau_may_chu: b1.indexOf('Không đủ quyền truy cập Material Request') >= 0 ? 1 : 0
  };
  /* Quản lý vừa cấp quyền: bấm Thử lại, màn vẽ danh sách thật. */
  a.g.__coQuyen = true;
  const nut = a.tl.querySelector('[data-vgbthulai]');
  kq.co_nut_thu_lai = nut ? 1 : 0;
  if (nut && nut.onclick) nut.onclick();
  await nghi(); await nghi(); await nghi();
  const b2 = than();
  kq.thu_lai = { het_the_loi: b2.indexOf('data-vgbmanhong') < 0 ? 1 : 0, co_phieu: b2.indexOf('YCSX-GIA-0001') >= 0 ? 1 : 0 };
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); });
