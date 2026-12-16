/* v838: màn Thiết bị và bảo trì. Nạp NGUYÊN app_bep.js như trang /bep (cách de_xuat_mon_ban_nhap_732.js),
 * máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node bao_tri_838.js                         in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...       chạy trên app ghép bản khác để thấy đỏ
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

function may(name, diem, tt, con, mau) {
  return { name: name, ten_may: 'Tủ giả ' + name.slice(-1), loai: 'Tủ đông', diem: diem, ten_diem: 'Điểm giả ' + diem, bo_phan_dung: 'Cửa hàng',
    cho_dat: 'Quầy', chu_ky_ngay: 30, anh: '', ngung: tt === 'Ngưng dùng' ? 1 : 0, tt: tt, mau: mau, con_ngay: con,
    han: con == null ? '' : '2026-12-' + String(16 + con).padStart(2, '0'), moc: '2026-11-20', cau_han: 'câu hạn giả',
    hong_luc: tt === 'Đang hỏng' ? '2026-12-15 09:00' : '' };
}
const SO = [may('TB-00001', 'Q1', 'Quá hạn', -3, 'r'), may('TB-00002', 'Q3', 'Sắp tới hạn', 2, 'w'), may('TB-00003', 'Q1', 'Đang hỏng', 9, 'r'),
  may('TB-00004', 'Q1', 'Đúng hạn', 12, 'g'), may('TB-00005', 'Q3', 'Không nhắc lịch', null, 'n')];

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function appMoi(khoChung, sua) {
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
    frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: khoChung, sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) {
    goi.push(m.replace('vagabond.', ''));
    if (m === 'vagabond.bao_tri.cai_dat') return Promise.resolve({ diem: [{ ma: 'Q1', ten: 'Điểm giả Q1' }, { ma: 'Q3', ten: 'Điểm giả Q3' }],
      loai: ['Tủ đông', 'Tủ mát', 'Máy lạnh', 'Dàn nóng', 'Khác'], loi_hong: ['Không lạnh', 'Khác'], bo_phan: ['Cửa hàng', 'Bếp', 'Kho'],
      chu_ky: {}, sua: sua ? 1 : 0, nhac_bat: 1, hom_nay: g.__caiNgay || '2026-12-16' });
    if (m === 'vagabond.bao_tri.danh_sach') return Promise.resolve({ ds: SO, hom_nay: '2026-12-16' });
    if (m === 'vagabond.bao_tri.chi_tiet') {
      const d = Object.assign({}, SO.find(x => x.name === a.name), { ghi: [], chi_phi_nam: 0, lan_sua_nam: 0, nam: 2026, sua: sua ? 1 : 0, tho: '', ten_tho: '' });
      if (g.__cham) return new Promise(function (ok) { g.__nha = function () { ok(d); }; });
      return Promise.resolve(d);
    }
    if (m === 'vagabond.bao_tri.luu_may' || m === 'vagabond.bao_tri.ghi') {
      const goc = SO.find(x => x.name === a.name) || SO[3];
      const r = Object.assign({}, goc, { name: a.name || 'TB-00009', ten_may: 'Đã lưu ' + (a.name || 'mới'), ghi: [], chi_phi_nam: 0, lan_sua_nam: 0, nam: 2026, sua: sua ? 1 : 0, tho: '', ten_tho: '' });
      if (g.__chamLuu) return new Promise(function (ok) { g.__nhaLuu = function () { ok(r); }; });
      return Promise.resolve(r);
    }
    if (m === 'frappe.client.get_list' || m === 'vagabond.ghim.lay' || m === 'vagabond.khung.ds.danh_ba') return Promise.resolve([]);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "") + "|" + String((opt && opt.footer) || "")); return f(t, html, opt); }; })(frame);',
    'toast = function () {}; busy = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["Stock User"];'
  ].join('\n'));
  return { g, goi, chay };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }
function nut(a) { const v = cuoi(a); return { sua: v.indexOf('id="tbiSua"') >= 0, vs: v.indexOf('id="tbiVs"') >= 0, hong: v.indexOf('id="tbiHong"') >= 0 }; }

process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
const NO_NEN = [];
(async function () {
  const kq = {};
  const a = appMoi(khoMoi(), true);
  kq.qr = [['?mo=TB-00001', '/thiet-bi-va-bao-tri'], ['?mo=TB-00001', '/bep'], ['?mo=%3Cscript%3E', '/thiet-bi-va-bao-tri'],
    ['', '/thiet-bi-va-bao-tri'], ['?mo=TB-00002', '/thiet-bi-va-bao-tri/']].map(x => a.chay('tbiMoTuDiaChi')(x[0], x[1]));
  const loc = { tt: '', diem: '', loai: '', han: '', tim: '' };
  const d = a.chay('tbiDem')(SO, loc, '2026-12-16');
  const dq = a.chay('tbiDem')(SO, Object.assign({}, loc, { diem: 'Q1' }), '2026-12-16');
  /* Đang chọn chip Đang hỏng: các chip trạng thái khác vẫn đếm trên cả sổ, không về 0. */
  const dc = a.chay('tbiDem')(SO, Object.assign({}, loc, { tt: 'Đang hỏng' }), '2026-12-16');
  kq.dem = { tat_ca: d.tat_ca, can_lam: d.can_lam, hong: d['Đang hỏng'], qua: d['Quá hạn'], q1_can: dq.can_lam, khi_chon: [dc.tat_ca, dc['Quá hạn']] };
  kq.xep = SO.slice().sort(a.chay('tbiXep')).map(x => x.name);
  a.chay('go')(a.chay('scrTbi')); await nghi(); await nghi();
  kq.hien_can_lam = (cuoi(a).match(/data-tbimo="([^"]+)"/g) || []).map(x => x.slice(12, -1));
  a.chay('tbiMo')('TB-00003'); await nghi(); await nghi();
  kq.nut_hong = nut(a);
  a.chay('back')(); await nghi();
  a.chay('tbiMo')('TB-00004'); await nghi(); await nghi();
  kq.nut_tot = nut(a);
  /* Nhân viên không có vai Kho, quản lý: chỉ Báo hỏng. */
  const n = appMoi(khoMoi(), false);
  n.chay('go')(n.chay('scrTbi')); await nghi(); await nghi();
  n.chay('tbiMo')('TB-00004'); await nghi(); await nghi();
  kq.nut_nv = nut(n);
  /* Mạng chậm: bấm mở máy, chưa trả lời đã bấm chip (vẽ lại danh sách); trả lời cũ không đè. */
  const c = appMoi(khoMoi(), true);
  c.chay('go')(c.chay('scrTbi')); await nghi(); await nghi();
  c.g.__cham = true;
  c.chay('tbiMo')('TB-00001'); await nghi();
  c.chay('TBI.tt = ""; go(scrTbi, true);'); await nghi(); await nghi();
  const ve = c.chay('window.VE.length');
  c.g.__nha(); await nghi(); await nghi();
  kq.cham = { ve_them: c.chay('window.VE.length') - ve, dinh_ds: c.chay('S.stack[S.stack.length - 1] === scrTbi') };
  /* Ghi Vệ sinh dở, tải lại app, mở từ Phiếu đang soạn dở. */
  const kho = khoMoi();
  const e = appMoi(kho, true);
  e.chay('go')(e.chay('scrTbi')); await nghi(); await nghi();
  e.chay('tbiMo')('TB-00001'); await nghi(); await nghi();
  e.chay('tbiMoGhi')('Vệ sinh'); await nghi(); await nghi();
  e.chay('document.getElementById("tbiGGc").value = "Lau dàn giả"; sdLuuNgay();');
  const f = appMoi(kho, true);
  const ds = f.chay('sdDs()');
  if (ds.length) { f.chay('sdMoLai')(ds[0].khoa); await nghi(); await nghi(); await nghi(); }
  const gg = f.chay('TBI.g') || {};
  kq.nhap = { so: ds.length, loai: (ds[0] || {}).loai || '', may: gg.may || '', loai_ghi: gg.loai || '', ghi_chu: gg.ghi_chu || '' };
  /* Codex #804: bấm Lưu máy trên mạng chậm, rời form, mở form máy KHÁC; trả lời cũ về không được vẽ đè
     chi tiết máy cũ lên màn đang đứng, không xoá form mới. */
  function lap(sua) {
    const x = appMoi(khoMoi(), sua);
    x.chay('confirmSheet = function () { return Promise.resolve(true); }; roiPhieuDo = function () { return false; };');
    return x;
  }
  const m = lap(true);
  m.chay('go')(m.chay('scrTbi')); await nghi(); await nghi();
  m.chay('tbiMo')('TB-00004'); await nghi(); await nghi();
  m.chay('tbiMoForm(TBI.d)'); await nghi();
  m.g.__chamLuu = true;
  m.chay('document.getElementById("tbiLuu").onclick()'); await nghi();
  m.chay('back()'); await nghi(); m.chay('back()'); await nghi();
  m.chay('tbiMo')('TB-00001'); await nghi(); await nghi();
  m.chay('tbiMoForm(TBI.d)'); await nghi();
  const vm1 = m.chay('window.VE.length');
  m.g.__nhaLuu(); await nghi(); await nghi();
  kq.roi_may = { f: (m.chay('TBI.f') || {}).name || '', d: m.chay('TBI.d.name'), o_form: m.chay('S.stack[S.stack.length - 1] !== scrTbiCt'),
    ve_them: m.chay('window.VE.length') - vm1 };
  /* Cùng chuyện với nhật ký: lưu Vệ sinh máy 3 chậm, rời về mở Báo hỏng máy 1. */
  const w = lap(true);
  w.chay('go')(w.chay('scrTbi')); await nghi(); await nghi();
  w.chay('tbiMo')('TB-00003'); await nghi(); await nghi();
  w.chay('tbiMoGhi')('Vệ sinh'); await nghi();
  w.g.__chamLuu = true;
  w.chay('document.getElementById("tbiGLuu").onclick()'); await nghi();
  w.chay('back()'); await nghi(); w.chay('back()'); await nghi();
  w.chay('tbiMo')('TB-00001'); await nghi(); await nghi();
  w.chay('tbiMoGhi')('Báo hỏng'); await nghi();
  const dai = w.chay('S.stack.length'), vw = w.chay('window.VE.length');
  w.g.__nhaLuu(); await nghi(); await nghi();
  const gw = w.chay('TBI.g') || {};
  kq.roi_ghi = { g: (gw.loai || '') + '/' + (gw.may || ''), d: w.chay('TBI.d.name'), dai: w.chay('S.stack.length') - dai, ve_them: w.chay('window.VE.length') - vw };
  /* Rời form về đúng chi tiết máy đó: vẽ lại chi tiết với số mới. */
  const t = lap(true);
  t.chay('go')(t.chay('scrTbi')); await nghi(); await nghi();
  t.chay('tbiMo')('TB-00004'); await nghi(); await nghi();
  t.chay('tbiMoGhi')('Vệ sinh'); await nghi();
  t.g.__chamLuu = true;
  t.chay('document.getElementById("tbiGLuu").onclick()'); await nghi();
  t.chay('back()'); await nghi();
  t.g.__nhaLuu(); await nghi(); await nghi();
  kq.roi_ve_ct = { d: t.chay('TBI.d.ten_may'), ct: t.chay('S.stack[S.stack.length - 1] === scrTbiCt'), moi: cuoi(t).indexOf('Đã lưu TB-00004') >= 0 };
  /* Đứng yên chờ: lưu xong vẫn về chi tiết như cũ. */
  const y = lap(true);
  y.chay('go')(y.chay('scrTbi')); await nghi(); await nghi();
  y.chay('tbiMo')('TB-00004'); await nghi(); await nghi();
  y.chay('tbiMoForm(TBI.d)'); await nghi();
  y.chay('document.getElementById("tbiLuu").onclick()'); await nghi(); await nghi();
  kq.dung_yen = { d: y.chay('TBI.d.ten_may'), f: y.chay('TBI.f') === null, ct: y.chay('S.stack[S.stack.length - 1] === scrTbiCt') };
  /* Codex #804: app mở qua đêm. Cài đặt đọc hôm trước (hom_nay cũ) thì lần ghi mới vẫn lấy ngày
     hôm nay của máy, và qua ngày thì đọc lại cài đặt. */
  const q = lap(true);
  q.g.__caiNgay = '2000-01-01';
  q.chay('go')(q.chay('scrTbi')); await nghi(); await nghi();
  q.chay('tbiMo')('TB-00004'); await nghi(); await nghi();
  q.chay('tbiMoGhi')('Vệ sinh'); await nghi();
  const homNay = q.chay('today()');
  const goiCai = () => q.goi.filter(x => x === 'bao_tri.cai_dat').length;
  const truoc = goiCai();
  q.chay('TBI.caiNgay = "2000-01-01";'); await q.chay('tbiCai()');
  kq.qua_dem = { ngay: (q.chay('TBI.g') || {}).ngay === homNay, max: cuoi(q).indexOf('max="' + homNay + '"') >= 0, doc_lai: goiCai() - truoc };
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); process.exit(1); });
