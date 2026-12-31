/* v949: màn Brief thiết kế chạy THẬT trên nguyên app_bep.js, máy chủ giả ghi lại lời gọi.
 * Dữ liệu giả. In JSON; ca Python thu_brief_thiet_ke_949.py chốt.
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

function appMoi(may, user) {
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
    frappe: { session: { user: user || 'mkt@vagabond.invalid' }, csrf_token: 'x' },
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
  chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "' + (user || 'mkt@vagabond.invalid') + '"; S.roles = ["Employee"];' +
    'toast = function (c) { window.__bao.push(String(c)); }; baoTin = function (c) { window.__bao.push(String(c)); };' +
    'hoiChon = function (t, m, ds) { window.__hoi.push({ t: t, ds: (ds || []).map(function (x) { return x.k; }) }); return Promise.resolve(window.__dapChon.shift() || null); };' +
    'xacNhan = function (t) { window.__hoi.push({ t: t }); return Promise.resolve(window.__dapCo.length ? window.__dapCo.shift() : true); };' +
    'hoiChu = function (t) { window.__hoi.push({ t: t }); return Promise.resolve(window.__dapChu.shift() || null); };' +
    'confirmSheet = function (t, m) { window.__hoi.push({ t: t, m: m }); return Promise.resolve(true); }; busy = function () {}; today = function () { return "2026-12-22"; };');
  const tim = q => tl.body.querySelector(q);
  return {
    g, tl, chay, tim,
    bam: async q => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.click(); await nghi(); await nghi(); },
    go: async (q, v) => { const el = tim(q); if (!el) throw new Error('không thấy ' + q); el.value = v; el.dispatchEvent(dom.suKien('input', {}, el)); await nghi(); },
    mo: async c => { chay(c); await nghi(); await nghi(); }
  };
}



const P = 'vagabond.brief_thiet_ke.', MA = 'BTK-26-12-0001';
const q0 = { xem: true, sua: false, nhan: false, nop: false, danh_dau: false, duyet: false, huy: false, tao_bai: false };
function gy(so, vong, tep, sua) { return { ma: 'G' + so, so: so, vong: vong, tep: tep, x: 10, y: 10, chu: 'góp ý ' + so, sua_vong: sua || 0, xoa: 0, nguoi: 'Mẫu' }; }
function brief(them, q) {
  return Object.assign({ name: MA, ten: 'Bài mẫu', loai: 'Mạng xã hội', trang_thai: 'Chờ duyệt', vong: 1, ban_luu: 5, nguoi_lam: 'ds@vagabond.invalid', nguoi_giao: 'mkt@vagabond.invalid',
    ten_lam: 'Designer Mẫu', ten_giao: 'Marketing Mẫu', han: '2026-12-24', kho_chu: 'Bài đăng dọc 1080 x 1350 px', giu: 'Marketing', qua_han: 0, can_gd: 0, chuyen_gd: 0, nhat_ky: [], gop_y: [],
    tep: [{ ma: 'T1', vong: 1, ten: 'a.jpg', url: '/private/files/a.jpg', anh: true }], quyen: Object.assign({}, q0, q || {}) }, them || {});
}
const CAI = { soan: 1, nguoi: [{ user: 'a@vagabond.invalid', ten: 'A Mẫu', chuc_danh: '', bo_phan: '' }, { user: 'ds@vagabond.invalid', ten: 'Designer Mẫu', chuc_danh: 'Designer', bo_phan: 'Marketing' }], nguoi_gan: '', nha_in: [],
  kho: [{ k: 'post', loai: 'Mạng xã hội', ten: 'Bài đăng dọc', co: '1080 x 1350 px', dang: 'Facebook' }] };
function may(d, soan) {
  const s = { goi: [], tra: {} };
  s.goiHam = function (m, a) {
    const v = m.replace(P, ''); s.goi.push({ v: v, a: JSON.parse(JSON.stringify(a || {})) });
    if (s.tra[v]) return s.tra[v]();
    if (v === 'cai_dat') return Promise.resolve(CAI);
    if (v === 'danh_sach') return Promise.resolve({ ds: [{ name: MA, ten: 'Bài mẫu', loai: 'Mạng xã hội', trang_thai: 'Cần sửa', han: '2026-12-20', vong: 1, ten_lam: 'Designer Mẫu', giu: 'Designer', qua_han: 2, anh: '' }],
      dem_tt: { tat_ca: 1, mo: 1, qua_han: 1, 'Cần sửa': 1 }, dem_loai: { tat_ca: 1, 'Mạng xã hội': 1 }, trang: 1, con_nua: 0, soan: soan });
    return Promise.resolve(d);
  };
  s.lan = v => s.goi.filter(x => x.v === v);
  return s;
}
/* Chạm ảnh ở một phần tư ngang, giữa dọc của khung 400 x 200. */
async function cham(a) {
  const o = a.tim('[data-brfanh="T1"]');
  o.getBoundingClientRect = () => ({ left: 0, top: 0, width: 400, height: 200 });
  a.g.__o = o; a.chay('brfBam({ target: window.__o, clientX: 100, clientY: 100 }, BRF.d, 1)'); await nghi(); await nghi();
}
(async function () {
  const ra = {};
  let s = may(brief(), 1), a = appMoi(s);
  ra.dia_chi = ['?mo=' + MA + '|/brief-thiet-ke/', '?mo=' + MA + '|/bep', '?mo=<x>|/brief-thiet-ke', '|/brief-thiet-ke'].map(x => a.chay('brfMoTuDiaChi(' + JSON.stringify(x.split('|')[0]) + ',' + JSON.stringify(x.split('|')[1]) + ')'));
  await a.mo('scrBrief()');
  ra.ds_tham = s.lan('danh_sach')[0].a.trang_thai;
  ra.ds_html = String(a.tl.body.innerHTML);
  const s2 = may(brief(), 0), a2 = appMoi(s2, 'ds@vagabond.invalid');
  await a2.mo('scrBrief()'); ra.ds_nut_ds = !!a2.tim('#brfMoi');

  await a.mo('brfMoi()'); await nghi();
  await a.mo('brfGui()');
  ra.form_thieu = [s.lan('tao').length, a.g.__bao[a.g.__bao.length - 1]];
  ra.nguoi_mac_dinh = a.chay('BRF.f.nguoi_lam');
  await a.go('#brfTen', 'Bài mẫu'); await a.go('#brfChubatbuoc', 'Giữ chữ này');
  a.chay('brfDoc()');
  await a.bam('[data-brfco="post"]'); ra.doi_loai = a.chay('BRF.f.chu_bat_buoc');
  a.chay('BRF.f.han = "2026-12-24"');
  a.chay('brfGui(); brfGui()'); await nghi(); await nghi();
  const t = s.lan('tao'), dl = JSON.parse(t[0].a.du_lieu);
  ra.gui = { so: t.length, ten: dl.ten, co: dl.co, nguoi: t[0].a.nguoi_lam, khoa: String(t[0].a.khoa_tao).length >= 8 };

  /* Codex #932: đóng app lúc đang gửi rồi mở bản nháp vẫn gửi được. */
  s = may(brief(), 1); a = appMoi(s);
  await a.mo('brfMoi()'); await nghi();
  a.chay('Object.assign(BRF.f, { ten: "Bài mẫu", co: ["post"], chu_bat_buoc: "x", han: "2026-12-24" }); scrBrfSoan("")'); await nghi();
  s.tra.tao = () => new Promise(() => {});
  a.chay('brfGui()'); await nghi();
  const nhap = a.chay('JSON.stringify(SD_MAN.brief.lay())');
  s = may(brief(), 1); a = appMoi(s);
  a.g.__nhap = JSON.parse(nhap); a.chay('SD_MAN.brief.dat(window.__nhap)');
  await a.mo('go(function () { return scrBrfSoan(""); })'); await a.mo('brfGui()');
  ra.nhap_gui_lai = [s.lan('tao').length, JSON.parse(nhap).khoa === (s.lan('tao')[0] || { a: {} }).a.khoa_tao];

  /* Codex #932: người khác vừa đổi brief: chữ đang sửa còn nguyên, bản nháp còn, lưu lại được. */
  const goc = brief({ trang_thai: 'Đang làm', co: 'post', chu_bat_buoc: 'Cũ', luu_y: 'Cũ' }, { sua: true });
  s = may(goc, 1); a = appMoi(s);
  a.g.__d = goc; await a.mo('brfSua(window.__d)'); await nghi();
  await a.go('#brfChubatbuoc', 'Tôi đang sửa');
  s.tra.sua = () => Promise.resolve(Object.assign({}, goc, { xung_dot: 1, ban_luu: 9, luu_y: 'Người khác', chu_bat_buoc: 'Người khác' }));
  a.chay('window.__xoa = 0; var xoa0 = sdDaLuu; sdDaLuu = function (x) { window.__xoa++; return xoa0(x); }; SD.dk = SD.dk || "brief|x"');
  await a.mo('brfGui()');
  ra.xung_dot_form = [a.chay('BRF.f.chu_bat_buoc'), a.chay('BRF.f.luu_y'), a.g.__xoa, a.g.__bao[a.g.__bao.length - 1].indexOf('cùng đổi: Chữ bắt buộc có') > 0];
  s.tra.sua = () => Promise.resolve(brief()); await a.mo('brfGui()');
  const l2 = s.lan('sua')[1].a; ra.luu_lai = [l2.ban_luu, JSON.parse(l2.du_lieu).chu_bat_buoc, JSON.parse(l2.du_lieu).luu_y];

  s = may(brief({}, { duyet: true }), 1); a = appMoi(s);
  await a.mo('scrBrfXem("' + MA + '")');
  a.g.__dapChu.push('chữ dài vừa gõ'); s.tra.gop_y = () => Promise.reject(new Error('mất mạng')); await cham(a);
  ra.gop_y_con = a.chay('brfNho("gop_y", BRF.d)');
  s.tra.gop_y = null; a.g.__dapChu.push('chữ dài vừa gõ'); await cham(a); ra.gop_y_xong = a.chay('brfNho("gop_y", BRF.d)');

  s = may(brief({}, { duyet: true }), 1); a = appMoi(s);
  await a.mo('scrBrfXem("' + MA + '")');
  a.g.__dapChu.push('sáng hơn'); await cham(a);
  const g = s.lan('gop_y')[0].a; ra.ghim = { x: g.x, y: g.y, tep: g.tep, vong: g.vong, chu: g.chu };
  a.g.__dapChu.push('sửa giúp'); await a.bam('#brfTra'); ra.tra = s.lan('tra_lai')[0].a.loi_nhan;
  s = may(brief(), 0); a = appMoi(s, 'ds@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")'); a.g.__dapChu.push('x'); await cham(a); ra.ghim_ds = s.lan('gop_y').length;

  a.g.__d = brief({ vong: 3, tep: [{ ma: 'T1', vong: 1, anh: true }, { ma: 'T2', vong: 2, anh: true }, { ma: 'T3', vong: 3, anh: true }], gop_y: [gy(1, 1, 'T1', 2), gy(2, 1, 'T1')] });
  ra.ghim_ke = JSON.parse(a.chay('(function () { var x = brfGhimAnh(window.__d, 2), r = {}; Object.keys(x).forEach(function (k) { r[k] = x[k].map(function (g) { return g.so; }); }); return JSON.stringify(r); })()'));
  ra.ghim_cu = JSON.parse(a.chay('JSON.stringify(brfGopYCua(window.__d, 3).map(function (g) { return g.so; }))'));

  const lam = brief({ trang_thai: 'Đang làm' }, { nop: true });
  s = may(lam, 0); a = appMoi(s, 'ds@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")');
  a.chay('BRF.nop.tep.push({ ma: "F1", ten: "b.png", url: "/private/files/b.png" }); BRF.nop.link = "https://drive.example/a"; brfVe(BRF.d)');
  s.tra.nop = () => Promise.resolve(Object.assign({}, lam, { xung_dot: 1 }));
  await a.bam('#brfNop'); ra.xung_dot_giu = [a.chay('BRF.nop.tep.length'), a.g.__bao[a.g.__bao.length - 1]];
  s.tra.nop = () => Promise.resolve(brief({ vong: 2 }));
  await a.bam('#brfNop');
  const n = s.lan('nop')[1].a; ra.nop = { tep: JSON.parse(n.tep), link: n.link, ban_luu: n.ban_luu };
  ra.nop_sach = [a.chay('BRF.nop.tep.length'), a.chay('BRF.nop.link')];

  s = may(brief({ loai: 'Bao bì', can_gd: 1, chuyen_gd: 1 }, { duyet: true }), 1); a = appMoi(s);
  await a.mo('scrBrfXem("' + MA + '")'); await a.bam('#brfDuyet'); ra.duyet_hoi = a.g.__hoi[0].m;

  /* Sang màn khác khi máy chủ chưa trả lời: câu trả lời muộn không vẽ đè. */
  s = may(brief({ trang_thai: 'Chờ nhận' }, { nhan: true }), 0); a = appMoi(s, 'ds@vagabond.invalid');
  await a.mo('go(function () { return scrBrfXem("' + MA + '"); })');
  let tha; s.tra.nhan = () => new Promise(r => { tha = r; });
  await a.bam('#brfNhan');
  await a.mo('go(function () { return scrBrief(); })');
  tha(brief({ ten: 'TRẢ LỜI MUỘN' })); await nghi(); await nghi();
  ra.muon = String(a.tl.body.innerHTML).indexOf('TRẢ LỜI MUỘN') < 0;
  /* Codex #940: rời form trong lúc chờ thì lời đáp không dựng, không lùi màn đang xem; việc đã có brief thì nói rõ. */
  s = may(brief(), 1); a = appMoi(s); let traLoi;
  await a.mo('go(function () { return scrBrief(); })'); await a.mo('brfMoi()'); await nghi();
  a.chay('Object.assign(BRF.f, { ten: "Bài mẫu", co: ["post"], chu_bat_buoc: "x", han: "2026-12-24" }); scrBrfSoan("")'); await nghi();
  s.tra.tao = () => new Promise(r => { traLoi = r; }); a.chay('brfGui()'); await nghi();
  await a.mo('go(function () { return scrBrief(); })');
  const truocR = a.chay('S.stack.length'), manR = String(a.tl.body.innerHTML);
  traLoi(Object.assign(brief(), { viec_da_co: 1, ten_giao: 'Mẫu' })); await nghi(); await nghi();
  ra.roi = [a.chay('S.stack.length') === truocR, String(a.tl.body.innerHTML) === manR, a.g.__bao[a.g.__bao.length - 1]];
  /* v1314: brief đã duyệt vẫn nộp được ảnh gốc, không ra bản mới. */
  const GOC = { ma: 'G1', vong: 1, loai: 'Bản gốc', ten: 'goc.jpg', url: '/private/files/goc.jpg', anh: true };
  const xong = (them, q) => brief(Object.assign({ trang_thai: 'Đã duyệt', giu: '', duyet_luc: '2026-12-22 10:00:00' }, them || {}), q || { nop_goc: true });
  const co = q => !!a.tim(q);
  s = may(xong(), 0); a = appMoi(s, 'ds@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")');
  ra.goc_trong = [co('#brfNTep'), co('#brfNop'), co('#brfNopGoc'), String(a.tl.body.innerHTML).indexOf('Ảnh gốc để đăng') > 0];
  a.chay('BRF.nop.tep.push({ ma: "F9", ten: "goc.jpg", url: "/private/files/goc.jpg" }); brfVe(BRF.d)');
  s.tra.nop_goc = () => Promise.reject(new Error('mất mạng')); await a.bam('#brfNopGoc');
  ra.goc_hong = [a.chay('BRF.nop.tep.length'), co('#brfNopGoc')];
  s.tra.nop_goc = () => Promise.resolve(xong({ tep: xong().tep.concat([GOC]), ban_luu: 6 })); await a.bam('#brfNopGoc');
  const ng = s.lan('nop_goc')[1].a;
  ra.goc_nop = [JSON.parse(ng.tep), ng.ban_luu, s.lan('nop').length, a.chay('BRF.nop.tep.length'), co('[data-brfgocbo="G1"]'), co('[data-brfanh="T1"]'), co('[data-brfanh="G1"]')];
  await a.bam('[data-brfgocbo="G1"]'); ra.goc_bo = s.lan('bo_goc')[0].a.dong;
  s = may(xong({}, { nop_goc: true, tao_bai: true }), 1); a = appMoi(s);
  await a.mo('scrBrfXem("' + MA + '")'); ra.goc_mkt = [co('#brfNTep'), co('#brfBai')]; await a.bam('#brfNopGiup'); ra.goc_mkt.push(co('#brfNTep'));
  ra.goc_bai_du = [];
  for (const k of [{ anh_goc: 20, du_anh: 10 }, { anh_goc: 20, du_anh: 0 }]) {
    s = may(xong({}, { tao_bai: true }), 1); a = appMoi(s); await a.mo('scrBrfXem("' + MA + '")');
    s.tra.tao_bai = () => Promise.resolve(xong(Object.assign({ bai_dang: 'BD-GIA', bo_anh: 0, khong_anh: 0 }, k)));
    await a.bam('#brfBai'); ra.goc_bai_du.push(String(a.chay('window.__bao.join("|")')));
  }
  s = may(xong({ tep: xong().tep.concat([GOC]) }, {}), 0); a = appMoi(s, 'khac@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")'); ra.goc_xem = [String(a.tl.body.innerHTML).indexOf('goc.jpg') > 0, co('#brfNTep'), co('[data-brfgocbo]')];
  const N30 = []; for (let i = 1; i <= 30; i++) N30.push(Object.assign({}, GOC, { ma: 'G' + i, ten: 'goc-' + i + '.jpg' }));
  const html = () => String(a.tl.body.innerHTML), dem = () => (html().match(/data-brfgocbo=/g) || []).length;
  s = may(xong({ tep: xong().tep.concat(N30) }), 0); a = appMoi(s, 'ds@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")');
  ra.goc_nhieu = [html().indexOf('id="brfNTep"') < html().indexOf('data-brfgocbo'), dem(), a.tim('[data-brfgocbo]').getAttribute('data-brfgocbo')];
  await a.bam('[data-brfgocmo]'); ra.goc_nhieu.push(dem()); await a.bam('[data-brfgocmo]'); ra.goc_nhieu.push(dem());
  s = may(xong({ tep: xong().tep.concat(N30) }, {}), 0); a = appMoi(s, 'khac@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")'); ra.goc_nhieu_xem = [html().indexOf('data-brfanh="T1"') < html().indexOf('goc-30.jpg'), (html().match(/download="goc-/g) || []).length];
  ra.goc_het_han = [];
  for (const q of [{ nop_goc: true }, {}]) {
    s = may(xong({ loai: 'Video', tep: [{ ma: 'V9', vong: 1, loai: 'Bản gốc', ten: 'g.mp4', url: '', video: 1, da_xoa: 1 }] }, q), 0); a = appMoi(s, 'ds@vagabond.invalid');
    await a.mo('scrBrfXem("' + MA + '")'); ra.goc_het_han.push(co('[data-brfgocbo="V9"]'));
  }
  ra.goc_loai = JSON.parse(a.chay('JSON.stringify(["Mạng xã hội", "Video"].map(brfTenGoc))'));
  s = may(xong({ loai: 'Video', tep: [{ ma: 'V9', vong: 1, loai: 'Bản gốc', ten: 'g.mp4', url: '/private/files/g.mp4', video: 1, xoa: '2027-01-07' }] }), 0); a = appMoi(s, 'ds@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")'); ra.goc_video = [co('[data-brfvid="V9"]'), String(a.tl.body.innerHTML).indexOf('App tự xoá video ' + a.chay('brfNgay("2027-01-07")') + '') > 0];
  console.log(JSON.stringify(ra));
})().catch(e => { console.error(e && e.stack); process.exit(1); });
