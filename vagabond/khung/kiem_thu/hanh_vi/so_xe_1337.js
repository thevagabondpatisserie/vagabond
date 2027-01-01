/* v1337: sổ xe giao hàng trên app, màn khai chi phí và khối xe. Khung chép từ tai_san_889.js. Dữ liệu giả. */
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
    if (g.__tra && g.__tra[m]) return Promise.resolve(typeof g.__tra[m] === 'function' ? g.__tra[m](a) : g.__tra[m]);
    if (m === 'frappe.client.get_list' || m === 'vagabond.ghim.lay' || m === 'vagabond.khung.ds.danh_ba') return Promise.resolve([]);
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "") + "|" + String((opt && opt.footer) || "")); return f(t, html, opt); }; })(frame);',
    'toast = function (t) { window.TOAST = t; }; busy = function () {};',
    'window.SH = []; sheet = function (t, items, cur, onPick) { window.SH.push({ t: t, items: items, cur: cur, onPick: onPick }); };',
    'tbiChupAnh = async function () { return "/files/tem-gia.jpg"; };',
    'rawCall = function (m, a) { return window.__api(m, a); };',
    'S.user = "thu@vagabond.invalid"; S.wh = ["Kho"]; S.roles = ["Stock User"];'
  ].join('\n'));
  return { g, goi, chay };
}
function cuoi(a) { const ve = a.chay('window.VE'); return ve[ve.length - 1] || ''; }
function sh(a) { const s = a.chay('window.SH'); return s[s.length - 1] || null; }
const NO_NEN = [];
process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
(async function () {
  const kq = {}, a = appMoi(khoMoi(), true), G = [];
  const XE = [{ ma: 'TB-GIA-1', ten: 'Xe giả 1', cua_toi: 1, giu: 'A', muc: [{ k: 'nhot', tt: 'qua', cau: 'Thay nhớt trễ khoảng 300 km' }], km: 12000, loai: 'Xe tay ga' }, { ma: 'TB-GIA-2', ten: 'Xe giả 2', cua_toi: 0, giu: 'B', muc: [] }];
  a.g.__tra = {
    'vagabond.van_don.chi_phi_danh_sach': { rows: [{ name: 'CP-1', shipper: 'a@x', ten_nguoi: 'Nhân viên Giả', loai: 'Đổ xăng', so_tien: 100000, ngay: '2026-12-01', trang_thai: 'Chờ duyệt', canh_bao: ['Đổ 8,0 lít, bình xe chỉ 5,2 lít.'] }],
      xe: XE, hang_muc: ['Thay nhớt', 'Phanh'], loai_sua: ['Bảo trì xe'], loai_co: ['Đổ xăng', 'Bảo trì xe'], trang_thai_co: ['Chờ duyệt'] },
    'vagabond.so_xe.doc_anh': function (x) { return x.kieu === 'dong_ho' ? { so_km: 12500 } : { so_tien: 88200, so_lit: 4.2, nha_cung_cap: 'Cây xăng giả' }; },
    'vagabond.van_don.tao_chi_phi': function (x) { G.push(x); return 'CP-2'; }
  };
  a.chay('vdChupAnh = function (cb) { cb("blob"); }; var SO_ANH = 0; vdTaiAnh = async function () { return "/private/files/gia-" + (++SO_ANH) + ".jpg"; }; S.roles = ["Shipper"];');
  a.chay('go(scrVdChiPhi)'); await nghi(); await nghi();
  let v = cuoi(a);
  kq.man = { han: v.indexOf('Thay nhớt trễ khoảng 300 km') > 0, canh_bao: v.indexOf('bình xe chỉ 5,2 lít') > 0, form_truoc_loc: v.indexOf('id="cptAnh"') > 0 && v.indexOf('id="cptAnh"') < v.indexOf('TỔNG THEO BỘ LỌC'),
    xe_san: a.chay('cpTay.xe'), khong_shipper: !/shipper/.test(v) };
  const so = a.goi.filter(x => /chi_phi_danh_sach/.test(x)).length;
  /* Chụp hoá đơn: điền ô trống, không đè số người đã gõ. */
  const f = { tien: '90000', lit: '', shd: '', noi: '', km: '', ngay: '', hm: [], loai: 'Đổ xăng' };
  a.g.__f = f;
  kq.dien = { o: a.chay('cpDien(window.__f, { so_tien: 88200, so_lit: 4.2, nha_cung_cap: "Cây xăng giả" })').slice(), tien: f.tien, lit: f.lit };
  a.g.__f2 = { tien: '', hm: [], loai: 'Đổ xăng' };
  a.chay('cpDien(window.__f2, { so_tien: 120000, hang_muc: ["Thay nhớt"] })');
  kq.hoa_don_nhot = { loai: a.g.__f2.loai, hm: a.g.__f2.hm.slice() };
  /* Chưa có ảnh: nút mở máy ảnh, không gửi. Có ảnh rồi mới gửi, kèm xe và số km. */
  a.chay('document.getElementById("cptLuu").onclick()'); await nghi(); await nghi();
  kq.chua_gui = G.length; kq.sau_chup = { anh: a.chay('cpTay.anh'), tien: a.chay('cpTay.tien'), ve_lai_khong_doc_lai: a.goi.filter(x => /chi_phi_danh_sach/.test(x)).length === so };
  a.chay('document.getElementById("cptKm").value = "12500"; document.getElementById("cptLuu").onclick()'); await nghi(); await nghi();
  const x = G[0] || {};
  kq.gui = { lan: G.length, xe: x.xe, km: x.so_km, lit: x.so_lit, anh: x.file_url, tien: x.so_tien, xong_xoa_form: a.chay('!cpTay || !cpTay.anh') };
  /* Khối xe ở chi tiết máy; cà vẹt mở qua cửa kiểm quyền. */
  a.g.__x = { muc: [{ k: 'nhot', tt: 'dung', cau: 'Thay nhớt còn khoảng 900 km, chừng 30 ngày' }], km: 12500, km_cuoi: 12500, km_ngay: '2026-12-01', bien_so: '59X1 000.00' };
  v = a.chay('tbiKhoiXe(window.__x, "TB-GIA-1")');
  kq.an = v.indexOf('Giấy tờ xe') < 0 && v.indexOf('Xăng và chi phí') < 0;
  a.g.__x.giay = { anh_ca_vet: '/private/files/cv.jpg', chu_xe: 'Chủ Giả', noi_giu_ca_vet: 'Tủ giả' };
  v = a.chay('tbiKhoiXe(window.__x, "TB-GIA-1")');
  kq.giay = { noi: v.indexOf('Tủ giả') > 0, qua_cua: v.indexOf('vagabond.so_xe.xem_anh?xe=TB-GIA-1&amp;truong=anh_ca_vet') > 0, khong_lo_duong: v.indexOf('/private/files') < 0 };
  /* Codex PR 1413: mở Sửa thông tin xe rồi lưu không được làm mất mốc 0 km; bình xăng, chu kỳ 0 vẫn là để trống. */
  const oCua = (km) => { const m = /id="tbiKmDau"[^>]* value="([^"]*)"/.exec(a.chay('tbiOXe({ km_dau: ' + JSON.stringify(km) + ', km_nhot: "0", dung_tich_binh: "0.0" })')); return m && m[1]; };
  kq.km_form = [oCua('0'), oCua(''), oCua('12500')];
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack)); process.exit(1); });
