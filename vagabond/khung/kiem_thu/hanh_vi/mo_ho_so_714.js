/* v714 (Codex #650 P1): bấm một dòng trên màn Việc cần làm phải mở đúng màn, kể cả mã mới
 * APP-yymmdd-nnnnnn dùng chung dãy với phiếu chi (màn đứng ở đồng hồ cát 04/12/2026).
 *
 * Nạp NGUYÊN app_bep.js như trang /bep (cách man_cu_ve_muon_ui16.js), chỉ thay cửa ra mạng rawCall
 * bằng máy chủ giả trả lời theo tên hàm: Payment Entry chỉ có các mã phiếu chi khai trong ca, hồ sơ
 * chỉ có các mã hồ sơ khai trong ca, mã khác trả "không tìm thấy" như máy chủ thật. Chuỗi thao tác:
 * mở màn Việc cần làm, máy chủ trả danh sách, bấm đúng dòng, đọc màn được vẽ và hàm máy chủ được gọi.
 *
 *   node mo_ho_so_714.js                    in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...   chạy trên app ghép của bản cũ để thấy đỏ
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

/* Máy chủ giả: dữ liệu giả cùng dạng. */
const PHIEU_CHI = { 'APP-261203-000070': { name: 'APP-261203-000070', payment_type: 'Pay', workflow_state: 'Chờ giám đốc', paid_amount: 500000, references: [] },
  'APP-26-08-534': { name: 'APP-26-08-534', payment_type: 'Pay', workflow_state: 'Chờ giám đốc', paid_amount: 900000, references: [] } };
const HO_SO = { 'APP-261203-000062': 1, 'APP.26.11.125': 1 };
function khongCo(ten) { const e = new Error('Không tìm thấy ' + ten); e.exc_type = 'DoesNotExistError'; e.status = 404; return e; }

function appMoi(dsViec, quyenLoi) {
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
    a = a || {};
    goi.push(m + (a.name ? ':' + a.name : ''));
    if (m === 'vagabond.viec_can_lam.danh_sach') return Promise.resolve({ ds: dsViec, dem_loai: {}, dem_trang_thai: {} });
    if (m === 'frappe.client.get' && a.doctype === 'Payment Entry') {
      /* Lỗi khác "không tìm thấy" (máy chủ lỗi 500). Không dùng lỗi quyền 403 ở đây: api() thật hỏi lại
         phiên đăng nhập qua fetch, bản giả để fetch treo nên ca sẽ thấy treo do bản giả chứ không do màn. */
      if (quyenLoi) { const e = new Error('Máy chủ đang bận, thử lại sau ít phút'); e.exc_type = 'Exception'; e.status = 500; return Promise.reject(e); }
      return PHIEU_CHI[a.name] ? Promise.resolve(PHIEU_CHI[a.name]) : Promise.reject(khongCo('Phiếu thu/chi ' + a.name));
    }
    if (m === 'vagabond.ho_so_tt.chi_tiet') return HO_SO[a.name] ? Promise.resolve({ ho_so: { name: a.name, ma: a.name, trang_thai: 'Cho giam doc', loai: 'NCC' }, dong: [], quyen: {} })
      : Promise.reject(khongCo('Vagabond Ho So TT ' + a.name));
    if (m === 'frappe.client.get_list') return Promise.resolve([]);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push({ t: String(t), cho: String(html || "").indexOf("⏳") >= 0, loi: String(html || "").indexOf("⚠️") >= 0 }); return f(t, html, opt); }; })(frame);',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["System Manager", "AP Giám đốc"];'
  ].join('\n'));
  return { g, goi, chay, tl };
}

/* Mở màn Việc cần làm, bấm dòng thứ i, trả màn cuối cùng được vẽ và các hàm máy chủ đã gọi. */
async function bam(dsViec, i, quyenLoi) {
  const a = appMoi(dsViec, quyenLoi);
  const no = [];
  try {
    a.chay('go')(a.chay('scrVclList'));
    await nghi();
    const dong = a.tl.querySelectorAll('[data-v]').filter(n => +n.dataset.v === i)[0];
    if (!dong) return { loi: 'không thấy dòng ' + i + ' trên màn Việc cần làm' };
    a.goi.length = 0;
    try { dong.click(); } catch (e) { no.push(String(e.message)); }
    await nghi();
  } catch (e) { no.push(String(e.message)); }
  const ve = a.chay('window.VE');
  const cuoi = ve[ve.length - 1] || {};
  return { no_nen: NO_NEN.splice(0), man: cuoi.t, cho: cuoi.cho, loi_man: cuoi.loi, goi: a.goi.filter(x => /frappe\.client\.get:|ho_so_tt\.chi_tiet/.test(x)), no };
}

function viec(ma, them) { return Object.assign({ loai: 'ho_so_tt', ma: ma, nhom: 'Chờ giám đốc', phu: 'Nhà cung cấp mẫu', tien: 100000, ngay: '', buoc: 'cho_duyet', tt: 'cho_duyet', mau: '#999', nhan_tt: 'Chờ duyệt' }, them || {}); }

process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
const NO_NEN = [];
(async function () {
  const ds = [
    viec('APP-261203-000062', { phieu_chi: 0 }),   /* hồ sơ mã mới, máy chủ nói rõ */
    viec('APP-261203-000070', { phieu_chi: 1 }),   /* phiếu trả trước mã mới */
    viec('APP-261203-000062'),                     /* hồ sơ mã mới, thiếu ô (máy chủ cũ) */
    viec('APP-26-08-534'),                         /* phiếu chi mã cũ, thiếu ô */
    viec('APP.26.11.125'),                         /* hồ sơ mã cũ, thiếu ô */
    viec('APP-261203-000062', { phieu_chi: 1 })    /* ô nói sai: phiếu chi không có, màn tự lùi sang hồ sơ */
  ];
  const kq = {};
  const ten = ['ho_so_moi', 'phieu_chi_moi', 'ho_so_moi_thieu_o', 'phieu_chi_cu', 'ho_so_cu', 'o_sai'];
  for (let i = 0; i < ds.length; i++) kq[ten[i]] = await bam(ds, i);
  kq.loi_khac = await bam(ds, 1, true);
  process.on('unhandledRejection', function () {});
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
