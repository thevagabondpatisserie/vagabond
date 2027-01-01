/* v913 (Codex #883 vòng 2): ca hồi quy từ NÚT Vào ca, chạy NGUYÊN app_bep.js như trang /bep.
 * Điện thoại mới (chưa có trong danh sách thiết bị): màn Chấm công mở bằng câu trả lời cua_toi do
 * Python dựng từ phép thuần thật (kiem_dieu_kien, dk_luc_mo_man, chan_luc_mo_man), truyền qua biến
 * môi trường KQ_CUA_TOI. Bấm nút chấm công (ccBam thật) thì app PHẢI gọi vagabond.cham_cong.cham để máy
 * chủ ghi thiết bị chờ duyệt và gửi yêu cầu cho quản lý, rồi hiện giờ đã ghi và chờ duyệt điện thoại (v1337).
 * Trước v913 app thấy "chan" là hiện toast rồi thôi: số lời gọi cham bằng 0. Dữ liệu giả.
 *
 *   KQ_CUA_TOI='{...}' node cham_tb_moi_913_app.js     in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js ...                    chạy trên app ghép bản khác
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const dom = require('./dom_gia.js');
const APP = process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js');
const KQ = JSON.parse(process.env.KQ_CUA_TOI || '{}');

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
function traLoi(status, obj) {
  const t = JSON.stringify(obj);
  return Promise.resolve({ ok: status >= 200 && status < 300, status: status, text: () => Promise.resolve(t), json: () => Promise.resolve(obj) });
}

process.on('unhandledRejection', function () { });
(async function () {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const goi = [], toastDs = [];
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'nv@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoMoi(), sessionStorage: khoMoi(),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder, AbortController
  };
  g.window = g; g.self = g;
  g.fetch = function (url, o) {
    const m = String(url).replace(/^.*\/api\/method\//, '');
    let a = {};
    try { a = JSON.parse((o && o.body) || '{}'); } catch (e) { }
    goi.push({ m: m, a: a });
    if (m === 'frappe.auth.get_logged_user') return traLoi(200, { message: 'nv@vagabond.invalid' });
    if (m === 'vagabond.cham_cong.cua_toi') return traLoi(200, { message: JSON.parse(JSON.stringify(KQ)) });
    if (m === 'vagabond.cham_cong.cham') return traLoi(200, { message: { ok: 1, loai: 'Vào ca', luc: '05:36', cho_xac_nhan: 1, ly_do: 'điện thoại mới chờ duyệt' } });
    if (m === 'frappe.client.get_list') return traLoi(200, { message: [] });
    return traLoi(200, { message: {} });
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  g.__toast = toastDs;
  chay('toast = function (m) { window.__toast.push(String(m)); }; busy = function () {}; S.user = "nv@vagabond.invalid"; S.roles = [];');
  chay('reset(scrCc)'); await nghi(); await nghi();
  const nut = tl.querySelector('[data-cccham]');
  const kq = { co_nut: nut ? 1 : 0 };
  const b0 = (tl.getElementById('vgbBody') || {}).innerHTML || '';
  kq.man_noi_bam_de_gui = b0.indexOf('Bấm chấm công để gửi quản lý duyệt') >= 0 ? 1 : 0;
  if (nut) { chay('ccBam')({ target: nut }).catch(function () { }); }
  await nghi(); await nghi();
  const cham = goi.filter(x => x.m === 'vagabond.cham_cong.cham');
  kq.so_lan_goi_cham = cham.length;
  kq.gui_ma_may = cham.length && /^[A-Za-z0-9_-]{16,80}$/.test(cham[0].a.tb || '') ? 1 : 0;
  kq.toast_da_ghi = toastDs.some(t => t.indexOf('Vào ca lúc 05:36.') === 0 && t.indexOf('điện thoại mới chờ duyệt') > 0) ? 1 : 0;
  kq.toast = toastDs;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); });
