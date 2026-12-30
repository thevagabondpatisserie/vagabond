/* v1265: kịch bản quay trong brief Video chạy THẬT trên nguyên app_bep.js, máy chủ giả ghi lại lời gọi.
 * Dữ liệu giả. In JSON; ca Python thu_kich_ban_video_1265.py chốt.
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



const P = 'vagabond.brief_thiet_ke.', K = 'vagabond.kich_ban_video.', MA = 'BTK-26-12-0001';
const q0 = { xem: true, sua: false, nhan: false, nop: false, danh_dau: false, duyet: false, huy: false, tao_bai: false, quay: false };
function kb(them) {
  return Object.assign({ tham_khao: [{ link: 'https://www.instagram.com/reel/GIA', hoc: ['Nhạc'], ghi: '<img src=x onerror=1>' }], nhac: { bai: '', doan: '0:15', cach: '' }, giong: 'Thu giọng riêng',
    quay: { noi: 'Bếp', ngay: '', nguoi: '', mon: '' }, canh: [{ id: 'a1', hinh: 'Cảnh một', goc: '', loi: 'Đọc câu một', chu: '', giay: 4, xong: 1, y_quay: 'sát mặt bánh' }, { id: 'a2', hinh: 'Cảnh hai', goc: '', loi: '', chu: '', giay: 0, xong: 0, y_quay: '' }], canh_them: [] }, them || {});
}
function brief(them, q) {
  return Object.assign({ name: MA, ten: 'Reel mẫu', loai: 'Video', kenh: 'The Vagabond', trang_thai: 'Đang làm', vong: 0, ban_luu: 5, nguoi_lam: 'quay@vagabond.invalid', nguoi_giao: 'mkt@vagabond.invalid', co: 'v916', thoi_luong: 30,
    ten_lam: 'Người Quay Mẫu', ten_giao: 'Marketing Mẫu', han: '2026-12-24', kho_chu: 'Video dọc', giu: 'Người quay', qua_han: 0, can_gd: 1, chuyen_gd: 0, nhat_ky: [], gop_y: [], tep: [], kich_ban: kb(), nhac_quay: [],
    quyen: Object.assign({}, q0, q || {}) }, them || {});
}
const CAI = { soan: 1, nguoi: [{ user: 'a@vagabond.invalid', ten: 'A Mẫu', chuc_danh: '', bo_phan: '' }, { user: 'ds@vagabond.invalid', ten: 'Designer Mẫu', chuc_danh: 'Designer', bo_phan: 'Marketing' }, { user: 'quay@vagabond.invalid', ten: 'Quay Mẫu', chuc_danh: 'Videographer', bo_phan: 'Marketing' }],
  nguoi_gan: '', nguoi_gan_video: '', nha_in: [], kho: [{ k: 'v916', loai: 'Video', ten: 'Video dọc', co: '1080 x 1920 px', dang: 'Reels' }],
  video: { kenh: ['The Vagabond', 'Pastry Monk Ted'], hoc: ['Nhạc', 'Góc quay', 'Cách dựng', 'Ý tưởng', 'Chữ trên hình'], cach_nhac: ['Cắt hình theo nhịp'], giong: ['Người trong hình tự đọc', 'Thu giọng riêng', 'Không có giọng đọc'], tran_tham_khao: 5, tran_canh: 12, tieng_giay: 3 } };
function may(d, sv, soan) {
  const s = { goi: [], tra: {} };
  s.goiHam = function (m, a) {
    const v = m.replace(P, '').replace(K, ''); s.goi.push({ v: v, a: JSON.parse(JSON.stringify(a || {})) });
    if (s.tra[v]) return s.tra[v]();
    if (v === 'cai_dat') return Promise.resolve(JSON.parse(JSON.stringify(CAI)));
    if (v === 'danh_sach') return Promise.resolve({ ds: [], dem_tt: {}, dem_loai: {}, trang: 1, con_nua: 0, soan: soan == null ? sv : soan, soan_video: sv });
    if (v === 'goi_y') return Promise.resolve({ canh: [{ id: 'c1', hinh: 'Tay miết sô cô la', goc: 'Cận', loi: 'Chậm lại', chu: '', giay: 3 }], hoi: [] });
    return Promise.resolve(d);
  };
  s.lan = v => s.goi.filter(x => x.v === v);
  return s;
}
(async function () {
  const ra = {}; let s, a;
  const nut = async (sv, soan) => { const x = appMoi(may(brief(), sv, soan)); await x.mo('scrBrief()'); return !!x.tim('#brfMoiVideo'); };
  ra.nut = [await nut(1), await nut(0, 1), await nut(0, 0)];

  s = may(brief(), 1); a = appMoi(s);
  await a.mo('scrBrief()'); await a.bam('#brfMoiVideo');
  ra.mac_dinh = JSON.parse(a.chay('JSON.stringify([BRF.f.loai, BRF.f.kenh, BRF.f.co, BRF.f.thoi_luong, BRF.f.nguoi_lam])'));
  await a.bam('[data-brfloai="Mạng xã hội"]'); const n1 = a.chay('BRF.f.nguoi_lam');
  await a.bam('[data-brfloai="Video"]'); ra.doi_loai = [n1, a.chay('BRF.f.nguoi_lam')];
  a.chay('BRF.f.nguoi_lam = "a@vagabond.invalid"; BRF.f.nguoi_chon = 1');
  await a.bam('[data-brfloai="Mạng xã hội"]'); ra.giu_nguoi = a.chay('BRF.f.nguoi_lam'); await a.bam('[data-brfloai="Video"]');

  await a.go('#brfTen', 'Reel mẫu'); await a.bam('[data-kbvkenh="Pastry Monk Ted"]');
  a.g.__dapChu.push('https://www.instagram.com/reel/GIA'); await a.bam('#kbvThemLink');
  a.g.__dapChu.push('https://www.instagram.com/reel/GIA'); await a.bam('#kbvThemLink');
  ra.link_trung = a.chay('BRF.f.kich_ban.tham_khao.length');
  await a.bam('[data-kbvhoc="0|Ý tưởng"]'); await a.bam('[data-kbvhoc="0|Nhạc"]');
  await a.go('#kbv_nhac_doan', '0:15');
  await a.bam('#kbvThemCanh'); await a.go('#kbv_canh_0_hinh', 'Cảnh một');
  await a.bam('#kbvThemCanh'); await a.go('#kbv_canh_1_hinh', 'Cảnh hai đang gõ');
  a.chay('KBV.mo = BRF.f.kich_ban.canh[0].id; brfDoc(); scrBrfSoan("")'); await nghi();
  await a.bam('[data-kbvbocanh="0"]');
  ra.bo_canh = JSON.parse(a.chay('JSON.stringify(BRF.f.kich_ban.canh.map(function (x) { return x.hinh; }))'));

  a.g.__dapCo.push(false); await a.bam('#kbvAi'); ra.ai_thoi = [s.lan('goi_y').length, a.chay('BRF.f.kich_ban.canh.length')];
  let tha; s.tra.goi_y = () => new Promise(r => { tha = r; });
  await a.bam('#kbvAi'); await a.go('#kbv_quay_noi', 'Bếp vừa gõ');
  tha({ canh: [{ id: 'a1', hinh: 'Tay miết sô cô la', goc: '', loi: '', chu: '', giay: 3 }], hoi: ['Ai đọc?'] }); await nghi(); await nghi();
  ra.ai = [a.chay('BRF.f.kich_ban.canh[0].id') !== 'a1', a.chay('BRF.f.kich_ban.quay.noi')];
  a.chay('BRF.f.han = "2026-12-24"'); await a.mo('brfGui()');
  const g = JSON.parse(s.lan('tao')[0].a.du_lieu);
  ra.gui = [s.lan('tao').length, g.kenh, g.kich_ban.tham_khao[0].hoc, g.kich_ban.nhac.doan, g.kich_ban.canh[0].hinh];

  /* Người khác vừa đổi brief trong lúc mình sửa. */
  const ghep = (cuaToi) => { a.g.__d = brief(); a.g.__m = brief({ ban_luu: 9, kich_ban: kb({ canh: [{ id: 'a1', hinh: 'Hình mới', giay: 4 }] }) });
    return JSON.parse(a.chay('(function () { var f = Object.assign(brfTrang(), brfTu(window.__d), { goc: brfTu(window.__d) });' + (cuaToi ? 'f.kich_ban.canh[0].hinh = "Hình của tôi";' : '') + 'var c = brfGhep(f, window.__m); return JSON.stringify([f.kich_ban.canh[0].hinh, c]); })()')); };
  ra.ghep_moi = ghep(0); ra.ghep_chung = ghep(1);

  s = may(brief({}, { nop: true, quay: true }), 0); a = appMoi(s, 'quay@vagabond.invalid');
  await a.mo('scrBrfXem("' + MA + '")'); ra.phieu = String(a.tl.body.innerHTML);
  ra.thoat = ra.phieu.indexOf('<img src=x') < 0 && ra.phieu.indexOf('&lt;img src=x') > 0;
  await a.bam('[data-kbvxong="xong|a2|1"]'); ra.tich = s.lan('ghi_quay')[0].a;
  a.g.__dapChu.push('quay từ trên'); s.tra.ghi_quay = () => Promise.reject(new Error('mất mạng'));
  await a.bam('[data-kbvgoc="a2"]'); const con = a.chay('brfNho("kbv_goc_a2", BRF.d)');
  s.tra.ghi_quay = null; a.g.__dapChu.push('quay từ trên'); await a.bam('[data-kbvgoc="a2"]'); ra.goc = [con, a.chay('brfNho("kbv_goc_a2", BRF.d)')];
  await a.bam('[data-kbvgui]'); ra.gui_goc = s.lan('gui_goc').length;

  s = may(brief({}, { sua: true }), 1); a = appMoi(s);
  await a.mo('scrBrfXem("' + MA + '")'); ra.phieu_giao = String(a.tl.body.innerHTML);

  s = may(brief(), 1); a = appMoi(s);
  a.chay('SD_MAN.brief.dat({ name: "", loai: "Video", ten: "Nháp cũ", co: ["v916"], tep: [], khoa: "khoa-gia-cu" })');
  await a.mo('go(function () { return scrBrfSoan(""); })'); ra.nhap_cu = !!a.tim('#kbvAi');
  ra.do_dai = JSON.parse(a.chay('JSON.stringify([[{canh:[{giay:"4",loi:"một hai ba"},{giay:"6",loi:"bốn năm sáu"}],giong:""},30],[{canh:[{giay:"40",loi:"' + 'một hai ba '.repeat(40) + '"}],giong:""},30],[{canh:[{giay:"40",loi:"một"}],giong:"Không có giọng đọc"},30]].map(function (x) { var d = kbvDoDai(x[0], x[1], 3); return [d.tong, d.doc, d.qua]; }))'));
  console.log(JSON.stringify(ra));
})().catch(e => { console.error(e && e.stack); process.exit(1); });
