/* v890: thẻ Trừ thẻ và hồ sơ trừ tiền Meta, chạy THẬT (khuôn mau_dnc_871.js).
 *
 * Nạp NGUYÊN app_bep.js, mở màn bằng qmtScr và qmtHoSo thật, bấm đúng nút của
 * Marketing và kế toán. Máy chủ giả ghi lại từng lời gọi để chốt dữ liệu THỰC SỰ
 * gửi đi. Dữ liệu giả. In JSON; ca Python thu_meta_tru_the_890.py chốt.
 *
 *   node meta_tru_the_890.js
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
    URL, URLSearchParams, Blob, Intl, TextEncoder, TextDecoder, atob: x => Buffer.from(String(x), 'base64').toString('binary')
  };
  g.window = g; g.self = g;
  g.__bao = []; g.__dapChon = []; g.__dapChu = []; g.__dapCo = []; g.__hoi = [];
  g.__api = (fn, a) => may.goiHam(fn, a);
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "mkt@vagabond.invalid"; S.roles = ["Employee"];' +
    'toast = function (c) { window.__bao.push(String(c)); }; baoTin = function (c) { window.__bao.push(String(c)); };' +
    'hoiChon = function (t, m, ds) { window.__hoi.push({ t: t, ds: (ds || []).map(function (x) { return x.k; }) }); return Promise.resolve(window.__dapChon.shift() || null); };' +
    'xacNhan = function (t) { window.__hoi.push({ t: t }); return Promise.resolve(window.__dapCo.length ? window.__dapCo.shift() : true); };' +
    'hoiChu = function (t) { window.__hoi.push({ t: t }); return Promise.resolve(window.__dapChu.shift() || null); };');
  const tim = q => tl.body.querySelector(q);
  return {
    g, tl, chay, tim,
    bam: async q => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.click(); await nghi(); await nghi(); },
    go: async (q, v) => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.value = v; el.dispatchEvent(dom.suKien('input', {}, el)); await nghi(); },
    mo: async c => { chay(c); await nghi(); await nghi(); }
  };
}


function r(n, tt, bl) { return { name: 'HS-META-GIA-' + n, ma_gd: '9' + n, luc_tru: '2026-12-1' + n + ' 10:00:00', so_tien: 1000000 * n, tien_te: 'VND', the: '...0000',
  trang_thai: tt, co_bien_lai: bl, the_khop: 'Chưa thấy trên sao kê thẻ', khoa_the: '', canh_bao: '' }; }
const DS = { tu: '2026-12-01', den: '2026-12-17', tong: 6000000, duoc_lap: 1, duoc_duyet: 0, doc_luc: 1,
  dem: { '': 3, 'Chưa lập': 2, 'Chờ duyệt': 1 }, rows: [r(1, 'Chưa lập', 1), r(2, 'Chưa lập', 0), r(3, 'Chờ duyệt', 1)] };
function hs(tt, lap, duyet, bl) { return { name: 'HS-META-GIA-1', ma_gd: '91', luc_tru: '2026-12-11 10:00:00', so_tien: 1000000, tien_te: 'VND', the: '...0000', tham_chieu: '',
  trang_thai: tt, co_bien_lai: bl ? 1 : 0, bien_lai: bl ? '/private/files/gia.html' : '', the_khop: 'Chưa thấy trên sao kê thẻ', tien_the: 0, khoa_the: '', canh_bao: '',
  ghi_chu: '', ly_do_tra: '', nguon: 'Thư biên lai', tai_khoan_qc: '', nguoi_lap: '', luc_lap: '', nguoi_duyet: '', luc_duyet: '',
  link_meta: 'https://business.facebook.com/billing_hub/payment_activity', duoc_lap: lap, duoc_duyet: duyet }; }
function mayChu(xem) {
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m: m, a: JSON.parse(JSON.stringify(a || {})) });
    if (m === 'vagabond.meta_tru_the.danh_sach') return Promise.resolve(DS);
    if (m === 'vagabond.meta_tru_the.xem') return Promise.resolve(xem);
    if (m === 'vagabond.meta_tru_the.lap_ca_loat') return Promise.resolve({ so: 2, bo: 0 });
    return Promise.resolve({ trang_thai: 'x' });
  };
  s.lan = m => s.goi.filter(x => x.m === m);
  return s;
}
async function caCaLoat() {
  const s = mayChu(hs('Chưa lập', 1, 0, true)), a = appMoi(s);
  await a.mo('QCM.tab = "the"; scrQcMeta()');
  const coNut = !!a.tim('#qmtCa');
  const chu = String(a.tim('#qmtCa') && a.tim('#qmtCa').innerHTML);
  await a.bam('#qmtCa');
  const l = s.lan('vagabond.meta_tru_the.lap_ca_loat');
  return { co_nut: coNut, chu: chu, so_lan: l.length, ten: l[0] ? JSON.parse(l[0].a.ten_ds) : null, hoi: (a.g.__hoi[0] || {}).t || '',
    tai_lai: s.lan('vagabond.meta_tru_the.danh_sach').length };
}
async function caHuyCaLoat() {
  const s = mayChu(hs('Chưa lập', 1, 0, true)), a = appMoi(s);
  await a.mo('QCM.tab = "the"; scrQcMeta()');
  a.g.__dapCo.push(false);
  await a.bam('#qmtCa');
  return { so_lan: s.lan('vagabond.meta_tru_the.lap_ca_loat').length };
}
async function caGui() {
  const s = mayChu(hs('Chưa lập', 1, 0, true)), a = appMoi(s);
  await a.mo('qmtHoSo("HS-META-GIA-1")');
  const el = a.tim('#qmtGc'); el.value = 'Chiến dịch giả';
  await a.bam('#qmtGui');
  const l = s.lan('vagabond.meta_tru_the.lap_ho_so');
  return { so_lan: l.length, tham_so: l[0] ? l[0].a : null, khong_nut_duyet: !a.tim('#qmtDuyet') };
}
async function caKeToan() {
  const s = mayChu(hs('Chờ duyệt', 0, 1, false)), a = appMoi(s);
  await a.mo('qmtHoSo("HS-META-GIA-1")');
  const khongGui = !a.tim('#qmtGui');
  a.g.__dapCo.push(false);
  await a.bam('#qmtDuyet');
  const huy = s.lan('vagabond.meta_tru_the.duyet').length;
  a.g.__dapCo.push(true);
  await a.bam('#qmtDuyet');
  const duyet = s.lan('vagabond.meta_tru_the.duyet');
  a.g.__dapChu.push('   ');
  await a.bam('#qmtTra');
  const traRong = s.lan('vagabond.meta_tru_the.tra_lai').length;
  a.g.__dapChu.push('Thiếu PDF');
  await a.bam('#qmtTra');
  const tra = s.lan('vagabond.meta_tru_the.tra_lai');
  return { khong_gui: khongGui, chua_bl_huy_thi_khong_duyet: huy, so_duyet: duyet.length, duyet_ten: duyet[0] && duyet[0].a.ten,
    tra_rong: traRong, tra: tra.map(x => x.a) };
}
/* Codex #903: tài khoản có cả hai vai (duoc_lap và duoc_duyet cùng bật) thấy Duyệt, Trả lại, không thấy Gửi duyệt. */
async function caHaiVai() {
  const ra = {};
  for (const tt of ['Chưa lập', 'Chờ duyệt']) {
    const s = mayChu(hs(tt, 1, 1, true)), a = appMoi(s);
    await a.mo('qmtHoSo("HS-META-GIA-1")');
    a.g.__dapCo.push(true);
    await a.bam('#qmtDuyet');
    ra[tt] = { co_duyet: !!a.tim('#qmtTra'), khong_gui: !a.tim('#qmtGui'), so_duyet: s.lan('vagabond.meta_tru_the.duyet').length };
  }
  return ra;
}
/* Codex #850: Marketing gõ ghi chú rồi Đính biên lai: màn vẽ lại vẫn giữ chữ đang gõ. */
async function caGiuGhiChu() {
  const s = mayChu(hs('Chưa lập', 1, 0, false)), a = appMoi(s);
  a.chay('qmtUpTep = function () { return Promise.resolve("FILE-GIA-1"); };');
  await a.mo('qmtHoSo("HS-META-GIA-1")');
  a.tim('#qmtGc').value = 'Chiến dịch giả';
  await a.bam('#qmtTep');
  const cac = a.tl.body.querySelectorAll('input');
  let inp = null;
  for (let i = 0; i < cac.length; i++) if (String(cac[i].type) === 'file') inp = cac[i];
  if (!inp) throw new Error('không thấy ô chọn tệp');
  inp.files = [{ name: 'bien-lai-gia.pdf' }];
  await inp.onchange(); await nghi(); await nghi();
  const gan = s.lan('vagabond.meta_tru_the.gan_bien_lai');
  return { gan: gan.map(x => x.a), ghi_chu: a.tim('#qmtGc') ? a.tim('#qmtGc').value : null, xem: s.lan('vagabond.meta_tru_the.xem').length };
}
/* Codex #850: rời màn rồi mở lại hồ sơ: máy hỏi mở tiếp và điền lại ghi chú; gửi duyệt xong thì xoá nháp. */
async function caNhap() {
  const s = mayChu(hs('Chưa lập', 1, 0, true)), a = appMoi(s);
  await a.mo('go(function () { return qmtHoSo("HS-META-GIA-1"); })');
  a.tim('#qmtGc').value = 'Nháp chưa gửi';
  a.chay('sdLuuNgay();');
  await a.mo('QCM.tab = "the"; go(scrQcMeta)');
  const khoa = 'vgbSoanDo:mkt@vagabond.invalid:meta_tru_the:HS-META-GIA-1';
  const luu = a.g.localStorage.getItem(khoa);
  a.g.__dapChon.push('tiep');
  await a.mo('go(function () { return qmtHoSo("HS-META-GIA-1"); })');
  const hoi = a.g.__hoi.map(x => x.t);
  const mo_lai = a.tim('#qmtGc') ? a.tim('#qmtGc').value : null;
  await a.bam('#qmtGui');
  return { co_luu: !!(luu && luu.indexOf('Nháp chưa gửi') >= 0), hoi: hoi, mo_lai: mo_lai,
    gui: s.lan('vagabond.meta_tru_the.lap_ho_so').map(x => x.a.ghi_chu), con_nhap: a.g.localStorage.getItem(khoa) };
}
/* Codex #850: Trừ thẻ còn đang tải mà bấm thẻ Ngày: trả lời cũ về muộn không vẽ đè thẻ Ngày. */
async function caDoiThe() {
  let nha = null;
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m: m });
    if (m === 'vagabond.meta_tru_the.danh_sach') return new Promise(r => { nha = () => r(DS); });
    return new Promise(() => {});
  };
  const a = appMoi(s);
  await a.mo('QCM.tab = "the"; scrQcMeta()');
  await a.bam('[data-qcmtab="ngay"]');
  const tab = a.chay('QCM.tab');
  if (!nha) throw new Error('chưa gọi danh_sach');
  nha(); await nghi(); await nghi();
  return { tab: tab, de_the: !!a.tim('#qmtDoc') };
}
/* Codex #850 vòng 3: bấm Đọc lại từ Meta, Lập hồ sơ cho cả N lần, Gửi duyệt rồi rời thẻ/màn trước khi
   máy chủ trả lời: trả lời về muộn không vẽ lại màn cũ đè lên màn đang đứng. */
async function caRoiSauBam() {
  const kq = {};
  for (const [nut, ham] of [['#qmtDoc', 'doc_lai'], ['#qmtCa', 'lap_ca_loat']]) {
    let nha = null;
    const s = { goi: [] };
    s.goiHam = function (m, a) {
      s.goi.push({ m: m });
      if (m === 'vagabond.meta_tru_the.danh_sach') return Promise.resolve(DS);
      if (m === 'vagabond.meta_tru_the.' + ham) return new Promise(r => { nha = () => r({ loi_nhan: 'xong', so: 2 }); });
      return new Promise(() => {});
    };
    const a = appMoi(s);
    await a.mo('QCM.tab = "the"; scrQcMeta()');
    await a.bam(nut);
    await a.bam('[data-qcmtab="ngay"]');
    if (!nha) throw new Error('chưa gọi ' + ham);
    const ds = s.goi.filter(x => x.m === 'vagabond.meta_tru_the.danh_sach').length;
    nha(); await nghi(); await nghi();
    kq[ham] = { tab: a.chay('QCM.tab'), ve_lai: s.goi.filter(x => x.m === 'vagabond.meta_tru_the.danh_sach').length - ds,
      chu_the: /Đang đọc các lần Meta trừ tiền/.test(a.tl.body.innerHTML) };
  }
  {
    let nha = null;
    const s = { goi: [] };
    s.goiHam = function (m, a) {
      s.goi.push({ m: m });
      if (m === 'vagabond.meta_tru_the.xem') return Promise.resolve(hs('Chưa lập', 1, 0, true));
      if (m === 'vagabond.meta_tru_the.lap_ho_so') return new Promise(r => { nha = () => r({ trang_thai: 'Chờ duyệt' }); });
      return new Promise(() => {});
    };
    const a = appMoi(s);
    await a.mo('go(function () { return qmtHoSo("HS-META-GIA-1"); })');
    await a.bam('#qmtGui');
    await a.mo('QCM.tab = "ngay"; go(scrQcMeta)');
    const xem = s.goi.filter(x => x.m === 'vagabond.meta_tru_the.xem').length;
    nha(); await nghi(); await nghi();
    kq.lap_ho_so = { ve_lai: s.goi.filter(x => x.m === 'vagabond.meta_tru_the.xem').length - xem, con_ho_so: !!a.tim('#qmtGc') };
  }
  return kq;
}
/* Codex #850 vòng 4: đính biên lai hồ sơ A còn chờ, sang hồ sơ B gõ ghi chú; trả lời của A về muộn
   không lấy ghi chú của B làm ghi chú của A. */
async function caDinhRoiMan() {
  let nha = null;
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m: m, a: JSON.parse(JSON.stringify(a || {})) });
    if (m === 'vagabond.meta_tru_the.xem') { const x = hs('Chưa lập', 1, 0, false); x.name = a.ten; return Promise.resolve(x); }
    if (m === 'vagabond.meta_tru_the.gan_bien_lai') return new Promise(r => { nha = () => r({ ok: 1 }); });
    return new Promise(() => {});
  };
  const a = appMoi(s);
  a.chay('qmtUpTep = function () { return Promise.resolve("FILE-GIA-A"); };');
  await a.mo('go(function () { return qmtHoSo("HS-META-GIA-A"); })');
  await a.bam('#qmtTep');
  const cac = a.tl.body.querySelectorAll('input');
  let inp = null;
  for (let i = 0; i < cac.length; i++) if (String(cac[i].type) === 'file') inp = cac[i];
  inp.files = [{ name: 'a.pdf' }];
  const cho = inp.onchange(); await nghi();
  await a.mo('go(function () { return qmtHoSo("HS-META-GIA-B"); })');
  a.tim('#qmtGc').value = 'Ghi chú của B';
  nha(); await cho; await nghi(); await nghi();
  const giu = a.chay('QMT_GC_GIU');
  return { giu: giu, man_b: a.tim('#qmtGc') ? a.tim('#qmtGc').value : null };
}
/* v925: Xem biên lai không còn là link thẳng /private/files (iPhone ra trang Forbidden):
   bấm thì hỏi máy chủ tai_bien_lai đúng hồ sơ, thư HTML hiện trong khung sandbox. */
async function caXemBl() {
  const BL = '<p>Biên lai giả 16.500.000 ₫</p><script>window.__chay = 1</script>';
  const s = mayChu(hs('Chưa lập', 1, 0, true)), g0 = s.goiHam;
  s.goiHam = function (m, a) {
    if (m === 'vagabond.meta_tru_the.tai_bien_lai') { s.goi.push({ m: m, a: a }); return Promise.resolve({ ok: 1, ten: 'bl.html', mime: 'text/html', b64: Buffer.from(BL, 'utf8').toString('base64') }); }
    return g0(m, a);
  };
  const a = appMoi(s);
  await a.mo('go(function () { return qmtHoSo("HS-META-GIA-1"); })');
  const htmlMan = a.tim('#vgb') ? a.tim('#vgb').innerHTML : a.tl.body.innerHTML;
  const conLinkTho = /href="\/private\/files/.test(a.tl.body.innerHTML);
  await a.bam('#qmtXemBl');
  const l = s.lan('vagabond.meta_tru_the.tai_bien_lai');
  const kh = a.tl.body.querySelector('iframe');
  return { co_nut: htmlMan.indexOf('qmtXemBl') >= 0, link_tho: conLinkTho, goi: l.map(x => x.a.ten),
    co_khung: !!kh, sandbox: kh ? kh.getAttribute('sandbox') : null, srcdoc: kh ? String(kh.srcdoc || '') : '', script_chay: a.g.__chay || 0 };
}
/* v925: kế toán duyệt một lần các hồ sơ máy soát đủ; hồ sơ thiếu thì không gửi. */
async function caDuyetCa() {
  const rows = [Object.assign(r(1, 'Chưa lập', 1), { soat: [] }), Object.assign(r(2, 'Chưa lập', 0), { soat: ['Chưa có biên lai'] }),
    Object.assign(r(3, 'Đã duyệt', 1), { soat: [] })];
  const ds = Object.assign({}, DS, { duoc_lap: 0, duoc_duyet: 1, rows: rows });
  const s = { goi: [] };
  s.goiHam = function (m, a) {
    s.goi.push({ m: m, a: JSON.parse(JSON.stringify(a || {})) });
    if (m === 'vagabond.meta_tru_the.danh_sach') return Promise.resolve(ds);
    if (m === 'vagabond.meta_tru_the.duyet_may_soat_du') return Promise.resolve({ so: 1, bo: 0 });
    return Promise.resolve({});
  };
  s.lan = m => s.goi.filter(x => x.m === m);
  const a = appMoi(s);
  await a.mo('QCM.tab = "the"; scrQcMeta()');
  const nut = a.tim('#qmtDuyetCa');
  const chu = nut ? String(nut.innerHTML) : '';
  const chuMan = a.tl.body.innerHTML;
  await a.bam('#qmtDuyetCa');
  const s2 = mayChu(hs('Chưa lập', 1, 0, true)), a2 = appMoi(s2);
  await a2.mo('QCM.tab = "the"; scrQcMeta()');
  return { chu: chu, chu_man: chuMan, gui: s.lan('vagabond.meta_tru_the.duyet_may_soat_du').map(x => JSON.parse(x.a.ten_ds)),
    hoi: (a.g.__hoi[0] || {}).t || '', mkt_co_nut: !!a2.tim('#qmtDuyetCa') };
}
/* Codex #888: biên lai PDF phải giữ cửa sổ NGAY lúc bấm (trước khi máy chủ trả), tải xong
   mới gán địa chỉ; trình duyệt chặn cửa sổ thì hiện nút Mở PDF. */
async function caXemPdf(choMo) {
  let nha = null;
  const vet = [];
  const s = mayChu(Object.assign(hs('Chưa lập', 1, 0, true), { bien_lai: '/private/files/bl.pdf' })), g0 = s.goiHam;
  s.goiHam = function (m, a) {
    if (m === 'vagabond.meta_tru_the.tai_bien_lai') { vet.push('goi'); return new Promise(r => { nha = () => r({ ok: 1, ten: 'bl.pdf', mime: 'application/pdf', b64: Buffer.from('%PDF-1.4 gia', 'utf8').toString('base64') }); }); }
    return g0(m, a);
  };
  const a = appMoi(s);
  const cua = { closed: false, location: { href: '' }, close() { this.closed = true; } };
  a.g.open = () => { vet.push('mo'); return choMo ? cua : null; };
  a.g.URL = Object.assign(Object.create(URL), { createObjectURL: () => 'blob:gia-1', revokeObjectURL() {} });
  await a.mo('go(function () { return qmtHoSo("HS-META-GIA-1"); })');
  await a.bam('#qmtXemBl');
  const truocKhiTra = vet.slice();
  nha(); await nghi(); await nghi();
  const moPdf = a.tl.body.querySelector('#qmtMoPdf');
  return { truoc: truocKhiTra, gan: cua.location.href, nut_mo: moPdf ? moPdf.getAttribute('href') : null };
}
(async () => {
  const kq = {};
  for (const [ten, f] of [['ca_loat', caCaLoat], ['huy_ca_loat', caHuyCaLoat], ['gui', caGui], ['ke_toan', caKeToan], ['giu_ghi_chu', caGiuGhiChu], ['nhap', caNhap], ['doi_the', caDoiThe], ['roi_sau_bam', caRoiSauBam], ['dinh_roi_man', caDinhRoiMan], ['xem_bl', caXemBl], ['pdf_mo', () => caXemPdf(true)], ['pdf_chan', () => caXemPdf(false)], ['duyet_ca', caDuyetCa], ['hai_vai', caHaiVai]]) {
    try { kq[ten] = await f(); } catch (e) { kq[ten] = { loi: String(e && e.stack || e) }; }
  }
  process.stdout.write(JSON.stringify(kq));
})();
