/* v732 Codex #672 P1: tải lại app rồi mở đề xuất món mới từ Phiếu đang soạn dở.
 * Nạp NGUYÊN app_bep.js như trang /bep (cách tang_qua_714.js), máy chủ giả trả lời
 * theo tên hàm, hai lần nạp app dùng chung một localStorage. Dữ liệu giả.
 *
 *   node de_xuat_mon_ban_nhap_732.js                    in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...               chạy trên app ghép bản cũ để thấy đỏ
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

/* Trạng thái phiếu trên máy chủ giả, đổi được giữa hai lần nạp app. */
const MAY_CHU = { tt: 'Trả lại' };
function phieu() {
  const sua = MAY_CHU.tt === 'Trả lại';
  return { name: 'DXM-GIA-0001', ten_mon: 'Bánh Giả Trên Máy Chủ', nhom: 'Nhóm Giả', quy_cach: '', gia_ban: 90000, gia_goi_y: 0,
    anh: '', thanh_phan: 'Bột giả', mo_ta: '', trang_thai: MAY_CHU.tt, mau: sua ? 'do' : 'vang', ly_do_tra: sua ? 'Xem lại giá' : '',
    ma_mon: '', nguoi_de_xuat: 'Người Giả', nguoi_duyet: '', ngay_gui: '2026-12-07 10:00', ngay_duyet: '',
    quyen: { sua: sua, gui: sua, huy: true, duyet: false, tra: false } };
}

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

function appMoi(khoChung) {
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
    if (m === 'vagabond.de_xuat_mon.cai_dat') return Promise.resolve({ nhom: ['Nhóm Giả', 'Nhóm Giả Hai'], la_duyet: 0 });
    if (m === 'vagabond.de_xuat_mon.chi_tiet') {
      /* Máy chủ chậm: giữ trả lời tới khi ca gọi g.__nha(). */
      if (g.__cham) return new Promise(function (ok) { g.__nha = function () { ok(phieu()); }; });
      return Promise.resolve(phieu());
    }
    if (m === 'vagabond.de_xuat_mon.danh_sach') return Promise.resolve({ ds: [], con_nua: 0, dem_tt: {}, dem_nhom: {}, la_duyet: 0 });
    /* Trang chủ đọc vài danh sách: trả mảng rỗng cho các hàm đọc danh sách. */
    if (m === 'frappe.client.get_list' || m === 'vagabond.ghim.lay' || m === 'vagabond.khung.ds.danh_ba') return Promise.resolve([]);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "").slice(0, 4000)); return f(t, html, opt); }; })(frame);',
    'toast = function () {}; busy = function () {};',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["Sales User"];'
  ].join('\n'));
  return { g, goi, chay };
}

function doc(a) {
  const f = a.chay('DXM.f') || {};
  const ve = a.chay('window.VE');
  return { co_phieu: !!a.chay('DXM.f'), name: f.name || '', ten: f.ten_mon || '', gia: String(((f.cac_size || [])[0] || {}).gia_ban || ''), tt: f.trang_thai || null,
    sua: !!(f.quyen && f.quyen.sua), man: (ve[ve.length - 1] || '').split('|')[0], ve_ten: (ve[ve.length - 1] || '').indexOf(f.ten_mon || '@@') > 0 };
}

async function moLai(kho) {
  const b = appMoi(kho);
  const ds = b.chay('sdDs()');
  if (ds.length) { b.chay('sdMoLai')(ds[0].khoa); await nghi(); await nghi(); }
  return Object.assign({ so_nhap: ds.length, loai: (ds[0] || {}).loai || '', goi: b.goi.slice() }, doc(b));
}

process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
const NO_NEN = [];
(async function () {
  const kq = {};
  /* 1. Phiếu mới gõ dở, tải lại app, mở từ Phiếu đang soạn dở. */
  {
    const kho = khoMoi();
    const a = appMoi(kho);
    a.chay('dxmMoi()'); await nghi();
    a.chay('DXM.f.ten_mon = "Bánh Giả Nháp Mới"; DXM.f.nhom = "Nhóm Giả"; DXM.f.cac_size = [{ k: "", gia_ban: "85.000" }]; sdLuuNgay();');
    kq.moi = await moLai(kho);
  }
  /* 2. Phiếu bị Trả lại, sửa dở, tải lại: đọc lại máy chủ, còn sửa được thì ghép nháp. */
  {
    MAY_CHU.tt = 'Trả lại';
    const kho = khoMoi();
    const a = appMoi(kho);
    a.chay('dxmMo')('DXM-GIA-0001'); await nghi();
    a.chay('DXM.f.ten_mon = "Bánh Giả Đã Sửa"; DXM.f.cac_size = [{ k: "", gia_ban: "95.000" }]; DXM.f.trang_thai = "Đã tạo mã"; DXM.f.name = "DXM-GIA-KHAC"; sdLuuNgay();');
    kq.tra_lai = await moLai(kho);
    /* 3. Cùng bản nháp, nhưng phiếu đã được gửi lại ở máy khác (Chờ Kế toán): không ghép nháp. */
    MAY_CHU.tt = 'Chờ Kế toán';
    kq.da_gui = await moLai(kho);
  }
  /* 4. Codex #672 vòng 2: mở nháp phiếu Trả lại trên mạng chậm, chưa trả lời đã
     quay lại lập đề xuất mới và gõ; trả lời cũ về sau không được đè phiếu mới. */
  {
    MAY_CHU.tt = 'Trả lại';
    const kho = khoMoi();
    const a = appMoi(kho);
    a.chay('dxmMo')('DXM-GIA-0001'); await nghi();
    a.chay('DXM.f.ten_mon = "Bánh Giả Nháp Cũ"; sdLuuNgay();');
    const b = appMoi(kho);
    const ds = b.chay('sdDs()');
    b.g.__cham = true;
    b.chay('sdMoLai')(ds[0].khoa); await nghi();
    b.chay('back')(); await nghi();
    b.chay('dxmMoi()'); await nghi();
    b.chay('DXM.f.ten_mon = "Bánh Giả Mới Đang Gõ";');
    const ve = b.chay('window.VE.length');
    b.g.__nha(); await nghi(); await nghi();
    kq.cham_moi = Object.assign({ ve_them: b.chay('window.VE.length') - ve }, doc(b));
    /* 5. Mở phiếu từ danh sách trên mạng chậm rồi về trang chủ: không vẽ phiếu lên trang chủ. */
    const c = appMoi(khoMoi());
    c.g.__cham = true;
    c.chay('go')(c.chay('scrHome')); await nghi();
    c.chay('go')(c.chay('scrDxMon')); await nghi();
    c.chay('dxmMo')('DXM-GIA-0001'); await nghi();
    c.chay('back')(); await nghi();
    const ve2 = c.chay('window.VE.length');
    c.g.__nha(); await nghi(); await nghi();
    kq.cham_roi = { ve_them: c.chay('window.VE.length') - ve2, co_phieu: !!c.chay('DXM.f'),
      man: (c.chay('window.VE').slice(-1)[0] || '').split('|')[0], dinh_la_trang_chu: c.chay('S.stack[S.stack.length - 1] === scrHome') };
  }
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); process.exit(1); });
