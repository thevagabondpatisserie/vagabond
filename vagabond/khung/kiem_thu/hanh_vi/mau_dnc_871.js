/* v871 (Codex #824): nút Lưu làm mẫu / Lấy từ mẫu của màn Đề nghị chi, chạy THẬT.
 *
 * Nạp NGUYÊN app_bep.js như trang /bep (khuôn thu_no_quay_806.js), mở màn bằng
 * scrDeNghiChi thật, bấm đúng nút của người lập. Máy chủ giả ghi lại từng lời
 * gọi để chốt dữ liệu THỰC SỰ gửi đi. Hộp chọn và hộp gõ chữ trả lời theo hàng
 * đợi của ca. Dữ liệu giả. In JSON; ca Python thu_duyet_chi_truoc_871.py chốt.
 *
 *   node mau_dnc_871.js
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
async function nghi() { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });

const DCT = 'Duyệt chi trước', NCC = 'NCC-GIA-ZALO';
const MAU = { ma: 'MAU-GIA-1', ten_mau: 'Nạp ZBS hàng tháng', ten_ncc: 'Công ty Giả Định', loai_nghiep_vu: DCT, so_khoan: 1, tong_tien: 2000000,
  du_lieu: { loai_nghiep_vu: DCT, hinh_thuc: 'Thanh toán cho nhà cung cấp', nha_cung_cap: NCC, phuong_thuc: 'Chuyển khoản', dien_giai: 'Nạp tháng',
    cac_khoan: [{ noi_dung: 'Nạp Zalo ZBS', so_tien: 2000000, phan_loai: 'Quảng cáo-marketing', loai_chung_tu: 'Hoá đơn VAT' }] } };

function mayChu() {
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m: m, a: JSON.parse(JSON.stringify(a || {})) });
    if (m === 'vagabond.de_nghi_chi.danh_muc') return Promise.resolve({
      loai_nghiep_vu: ['Chi phí', 'Tạm ứng', 'Hoàn ứng', DCT], phan_loai: ['Quảng cáo-marketing', 'Phí in ấn'], phan_loai_tam_ung: [],
      hinh_thuc: ['Thanh toán cho nhân viên', 'Thanh toán cho nhà cung cấp'], chung_tu_thue: [], phuong_thuc: ['Tiền mặt', 'Chuyển khoản'],
      loai_chung_tu: [], nguong_giam_doc: 2000000, nhac_ncc: '', duyet_truoc: DCT });
    if (m === 'vagabond.de_nghi_chi.danh_sach') return Promise.resolve({ ds: [] });
    if (m === 'vagabond.de_nghi_chi.ds_ncc') return Promise.resolve({ ncc: [{ ma: NCC, ten: 'Công ty Giả Định', nhom: 'Dịch vụ' }] });
    if (m === 'vagabond.de_nghi_chi.goi_y_tai_khoan') return Promise.resolve({ ten_tk: 'CONG TY GIA DINH', so_tk: '0000111122', ngan_hang: 'Ngân hàng Giả' });
    if (m === 'vagabond.de_nghi_chi.ds_mau') return Promise.resolve({ mau: [MAU] });
    if (m === 'vagabond.de_nghi_chi.tao') return Promise.resolve({ ok: 1, ma: 'TTNB-GIA-0001', nhan_trang_thai: 'Chờ kế toán' });
    if (m === 'vagabond.de_nghi_chi.luu_mau') return Promise.resolve({ ok: 1, ma: 'MAU-GIA-2' });
    return Promise.resolve({});
  };
  s.lan = m => s.goi.filter(x => x.m === m);
  return s;
}

function appMoi(may) {
  const tl = dom.taiLieuGia();
  tl.addEventListener = () => {}; tl.readyState = 'loading';
  if (!tl.head) tl.head = tl.createElement('head');
  if (!tl.documentElement) tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const kho = () => { const x = {}; return { getItem: k => (k in x ? x[k] : null), setItem: (k, v) => { x[k] = String(v); }, removeItem: k => { delete x[k]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl,
    navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null },
    frappe: { session: { user: 'mkt@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__bao = []; g.__dapChon = []; g.__dapChu = []; g.__hoi = [];
  g.__api = (fn, a) => may.goiHam(fn, a);
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "mkt@vagabond.invalid"; S.roles = ["Employee"];' +
    'toast = function (c) { window.__bao.push(String(c)); }; baoTin = function (c) { window.__bao.push(String(c)); };' +
    'hoiChon = function (t, m, ds) { window.__hoi.push({ t: t, ds: (ds || []).map(function (x) { return x.k; }) }); return Promise.resolve(window.__dapChon.shift() || null); };' +
    'hoiChu = function (t) { window.__hoi.push({ t: t }); return Promise.resolve(window.__dapChu.shift() || null); };');
  const tim = q => tl.body.querySelector(q);
  return {
    g, tl, chay, tim,
    bam: async q => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.click(); await nghi(); await nghi(); },
    go: async (q, v) => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.value = v; el.dispatchEvent(dom.suKien('input', {}, el)); await nghi(); },
    moMan: async () => { chay('dncDm = null; dncForm = null; scrDeNghiChi()'); await nghi(); await nghi(); },
    form: () => JSON.parse(chay('JSON.stringify(dncForm)'))
  };
}

async function caLuuMau() {
  const s = mayChu(), a = appMoi(s);
  await a.moMan();
  a.chay('dncForm.loai_nghiep_vu = "' + DCT + '"; dncForm.hinh_thuc = "Thanh toán cho nhà cung cấp"; dncForm.phuong_thuc = "Chuyển khoản";' +
    'dncForm.cac_khoan[0].phan_loai = "Quảng cáo-marketing"; dncVe([])');
  await nghi();
  a.g.__dapChon.push(NCC);
  await a.bam('#dncNcc');
  const id = a.form().cac_khoan[0].id;
  await a.go('#dnk_noi_dung_' + id, 'Nạp Zalo ZBS tháng 12');
  await a.go('#dnk_so_tien_' + id, '2.000.000');
  a.g.__dapChu.push('Nạp ZBS hàng tháng');
  await a.bam('#dncLuuMau');
  const nutDoi = /Sẽ lưu làm mẫu/.test(String(a.tim('#dncLuuMau') && a.tim('#dncLuuMau').innerHTML));
  await a.bam('#dncGui');
  const tao = s.lan('vagabond.de_nghi_chi.tao'), luu = s.lan('vagabond.de_nghi_chi.luu_mau');
  const goi = tao[0] ? JSON.parse(tao[0].a.du_lieu) : {};
  const iTao = s.goi.findIndex(x => x.m === 'vagabond.de_nghi_chi.tao'), iLuu = s.goi.findIndex(x => x.m === 'vagabond.de_nghi_chi.luu_mau');
  return {
    nut_doi_chu: nutDoi, so_lan_tao: tao.length, gui_luon: tao[0] && tao[0].a.gui_luon,
    loai: goi.loai_nghiep_vu, ncc: goi.nha_cung_cap, so_tien: goi.cac_khoan && goi.cac_khoan[0].so_tien,
    noi_dung: goi.cac_khoan && goi.cac_khoan[0].noi_dung,
    so_lan_luu: luu.length, luu_tham_so: luu[0] ? luu[0].a : null, luu_sau_tao: iLuu > iTao && iTao >= 0,
    form_moi_sach: !a.form().luu_mau
  };
}

async function caLayMau() {
  const s = mayChu(), a = appMoi(s);
  await a.moMan();
  a.g.__dapChon.push(MAU.ma);
  await a.bam('#dncLayMau');
  const f = a.form();
  const id = f.cac_khoan[0].id;
  const kq = {
    hoi_mau: (a.g.__hoi[0] || {}).t, loai: f.loai_nghiep_vu, ncc: f.nha_cung_cap, tu_mau: f.tu_mau,
    tien_dien: f.cac_khoan[0].so_tien, phan_loai: f.cac_khoan[0].phan_loai, bo_loai_ct: f.cac_khoan[0].loai_chung_tu === '',
    so_tk: f.so_tk, goi_y_tk: s.lan('vagabond.de_nghi_chi.goi_y_tai_khoan').length,
    nhac_dung_mau: /Đang dùng mẫu/.test(String(a.tl.body.innerHTML))
  };
  await a.go('#dnk_so_tien_' + id, '2.500.000');
  await a.bam('#dncGui');
  const tao = s.lan('vagabond.de_nghi_chi.tao');
  const goi = tao[0] ? JSON.parse(tao[0].a.du_lieu) : {};
  kq.so_lan_tao = tao.length;
  kq.gui_loai = goi.loai_nghiep_vu; kq.gui_ncc = goi.nha_cung_cap; kq.gui_tien = goi.cac_khoan && goi.cac_khoan[0].so_tien;
  kq.gui_noi_dung = goi.cac_khoan && goi.cac_khoan[0].noi_dung;
  kq.khong_luu_mau = s.lan('vagabond.de_nghi_chi.luu_mau').length === 0;
  return kq;
}

async function caChuaCoMau() {
  const s = mayChu(), a = appMoi(s);
  s.goiHam = (function (cu) { return function (m, x) { if (m === 'vagabond.de_nghi_chi.ds_mau') { s.goi.push({ m: m }); return Promise.resolve({ mau: [] }); } return cu(m, x); }; })(s.goiHam);
  await a.moMan();
  await a.bam('#dncLayMau');
  return { bao: a.g.__bao.some(x => /chưa lưu mẫu nào/.test(x)), khong_hoi_chon: a.g.__hoi.length === 0 };
}

(async () => {
  const kq = {};
  for (const [ten, f] of [['luu_mau', caLuuMau], ['lay_mau', caLayMau], ['chua_co_mau', caChuaCoMau]]) {
    try { kq[ten] = await f(); } catch (e) { kq[ten] = { loi: String(e && e.stack || e) }; }
  }
  process.stdout.write(JSON.stringify(kq));
})();
