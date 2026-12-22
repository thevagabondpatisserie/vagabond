/* v956: màn Tìm khách sỉ chạy THẬT trên nguyên app_bep.js, máy chủ giả ghi lại lời gọi.
 * Dữ liệu giả. In JSON; ca Python thu_tim_khach_si_956.py chốt.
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



const P = 'vagabond.tim_khach_si.', MA = 'TKS-26-0001', TOI = 'mkt@vagabond.invalid';
function quan(them) {
  return Object.assign({ name: MA, ten: 'Quán mẫu', khu_vuc: 'Khu A', kieu: 'Brunch', sdt: '0900000001', nguoi_lien_he: '', ban_do: '', trang_thai: 'Đã liên hệ', phu_trach: TOI, ten_phu_trach: 'Mẫu',
    uoc_mua: 0, ngay_hen: '2026-12-22', ban_luu: 3, si: {}, nhat_ky: [{ luc: '2026-12-20 09:00:00', nguoi: 'Mẫu', chu: 'Thêm quán', kq: '', hen: '' }] }, them || {});
}
function may(d) {
  const s = { goi: [], tra: {} };
  s.goiHam = function (m, a) {
    const v = m.replace(P, ''); s.goi.push({ v: v, a: JSON.parse(JSON.stringify(a || {})) });
    if (s.tra[v]) return s.tra[v]();
    if (v === 'cai_dat') return Promise.resolve({ kieu: ['Brunch', 'Khác'], nguoi: [{ user: TOI, ten: 'Mẫu', chuc_danh: '', bo_phan: 'Marketing' }] });
    if (v === 'danh_sach') return Promise.resolve({ ds: [{ name: MA, ten: 'Quán mẫu', khu_vuc: '', kieu: 'Brunch', trang_thai: 'Dùng thử', ngay_hen: '2026-12-20', con_ngay: -2, ten_phu_trach: 'Mẫu', uoc_mua: 6000000, lien_he_cuoi: '' }],
      dem_tt: { tat_ca: 1, mo: 1 }, dem_hen: { tat_ca: 1, toi_hen: 1 }, dem_ai: { tat_ca: 1, toi: 1 }, uoc: 6000000, trang: 1, con_nua: 0 });
    return Promise.resolve(d);
  };
  s.lan = v => s.goi.filter(x => x.v === v);
  return s;
}
(async function () {
  const ra = {};
  let s = may(quan()), a = appMoi(s);
  ra.dia_chi = ['?mo=' + MA + '|/tim-khach-si/', '?mo=' + MA + '|/brief-thiet-ke', '?mo=<x>|/tim-khach-si'].map(x => a.chay('tksMoTuDiaChi(' + JSON.stringify(x.split('|')[0]) + ',' + JSON.stringify(x.split('|')[1]) + ')'));
  await a.mo('scrTks()'); ra.ds = String(a.tl.body.innerHTML);
  await a.mo('TKS.hen = "toi_hen"; TKS.ai = "toi"; scrTks()');
  const l = s.lan('danh_sach').pop().a; ra.loc = [l.trang_thai, l.hen, l.ai, l.trang];

  await a.bam('#tksMoi'); await nghi(); await a.bam('#tksLuu'); ra.thieu = [s.lan('tao').length, a.g.__bao[a.g.__bao.length - 1]];
  await a.go('#tksTen', 'Quán mới'); await a.bam('[data-tksk="Brunch"]');
  s.tra.tao = () => new Promise(() => {});
  a.chay('tksLuu(); tksLuu()'); await nghi();
  const t = s.lan('tao'), o = JSON.parse(t[0].a.du_lieu);
  ra.gui = [t.length, o.ten, o.kieu, o.ngay_hen, o.phu_trach, String(t[0].a.khoa_tao).length >= 8];
  const nhap = a.chay('JSON.stringify(SD_MAN.tim_khach_si.lay())');
  s = may(quan()); a = appMoi(s); a.g.__n = JSON.parse(nhap); a.chay('SD_MAN.tim_khach_si.dat(window.__n)');
  await a.mo('go(function () { return scrTksSoan(""); })'); await a.mo('tksLuu()');
  ra.nhap = s.lan('tao').length === 1 && s.lan('tao')[0].a.khoa_tao === t[0].a.khoa_tao;

  s = may(quan()); a = appMoi(s); a.g.__d = quan();
  await a.mo('tksSua(window.__d)'); await nghi(); await a.go('#tksTen', 'Tên tôi sửa');
  s.tra.sua = () => Promise.resolve(quan({ xung_dot: 1, ban_luu: 9, khu_vuc: 'Khu mới' }));
  await a.mo('tksLuu()');
  ra.xung_dot = JSON.parse(a.chay('JSON.stringify([TKS.f.ten, TKS.f.khu_vuc, TKS.f.ban_luu, SD_MAN.tim_khach_si.chuaLuu({ xung_dot: 1 }) ? 0 : 1])'));

  s = may(quan()); a = appMoi(s); await a.mo('go(function () { return scrTksXem("' + MA + '"); })');
  await a.bam('#tksGhi'); ra.ghi_thieu = [];
  await a.bam('#tksGl'); ra.ghi_thieu.push(s.lan('lien_he').length);
  await a.bam('[data-tkskq="Dùng thử"]'); await a.bam('#tksGl'); ra.ghi_thieu.push(s.lan('lien_he').length);
  await a.go('#tksGc', 'quán thích vị bơ'); await a.bam('#tksGl'); ra.ghi_thieu.push(s.lan('lien_he').length);
  await a.bam('[data-tksn="2026-12-25"]');
  s.tra.lien_he = () => Promise.reject(new Error('mất mạng'));
  await a.bam('#tksGl'); const con = a.chay('TKS.g && TKS.g.chu');
  s.tra.lien_he = null; await a.bam('#tksGl');
  const g = s.lan('lien_he'); ra.ghi = [con, g.length === 2 && g[0].a.khoa === g[1].a.khoa, g[1].a.ngay_hen, a.chay('TKS.g')];
  await a.bam('#tksGhi'); await a.bam('[data-tkskq="Dùng thử"]'); await a.bam('[data-tksn="2026-12-25"]'); await a.bam('[data-tkskq="Đã đặt"]'); await a.go('#tksGc', 'chốt 20 cái'); await a.bam('#tksGl');
  const dt = s.lan('lien_he').pop().a; ra.dat = [dt.ket_qua, dt.ngay_hen];
  s = may(quan({ ban_do: 'javascript:alert(1)' })); a = appMoi(s); await a.mo('go(function () { return scrTksXem("' + MA + '"); })');
  ra.nut = [String(a.tl.body.innerHTML).indexOf('javascript:') >= 0, String(a.tl.body.innerHTML).indexOf('tel:0900000001') >= 0];

  s = may(quan()); a = appMoi(s); let xong; s.tra.chi_tiet = () => new Promise(r => { xong = r; });
  await a.mo('go(function () { return scrTksXem("' + MA + '"); })'); await a.mo('go(function () { return scrTks(); })'); xong(quan({ ten: 'Trả lời muộn' })); await nghi(); await nghi();
  ra.muon = String(a.tl.body.innerHTML).indexOf('Trả lời muộn') < 0;
  ra.si = [a.chay('tksChuSi({ khach: "Mẫu" })').indexOf('đã là khách sỉ') > 0, a.chay('tksChuSi({ dang_ky: "Chờ duyệt" })').indexOf('chờ Sales duyệt') > 0, a.chay('tksChuSi({ dang_ky: "Từ chối" })').indexOf('từ chối') > 0, a.chay('tksChuSi({})')];
  /* Codex #942: 60 lần liên hệ chỉ bày ba lần, phần sau gập và đếm số. */
  s = may(quan({ nhat_ky: Array.from({ length: 60 }, (_, i) => ({ luc: '2026-12-20 09:00:00', nguoi: 'Mẫu', chu: 'Lần ' + i, kq: 'Đã liên hệ', hen: '' })) })); a = appMoi(s);
  await a.mo('go(function () { return scrTksXem("' + MA + '"); })');
  const nk = String(a.tl.body.innerHTML), cat = nk.indexOf('<details id="tksNk"');
  ra.nk = [cat > 0 ? (nk.slice(0, cat).match(/Lần \d+/g) || []).length : -1, nk.indexOf('Nhật ký (60)') > 0, nk.indexOf('Xem 57 lần trước') > 0];
  ra.roi = [];
  for (const kieu of ['tao', 'sua', 'xung_dot']) {
    s = may(quan()); a = appMoi(s); a.g.__d = quan(); let tra = null;
    await a.mo('go(function () { return scrTks(); })'); await a.mo(kieu === 'tao' ? 'tksMoi()' : 'tksSua(window.__d)'); await nghi();
    if (kieu === 'tao') { await a.go('#tksTen', 'Quán mới'); await a.bam('[data-tksk="Brunch"]'); } else await a.go('#tksTen', 'Tên tôi sửa');
    s.tra[kieu === 'tao' ? 'tao' : 'sua'] = () => new Promise(r => { tra = r; });
    a.chay('tksLuu()'); await nghi(); await a.mo('go(function () { return scrTks(); })');
    const truoc = a.chay('S.stack.length'), man = String(a.tl.body.innerHTML);
    if (tra) tra(quan(kieu === 'xung_dot' ? { xung_dot: 1, ban_luu: 9 } : {})); await nghi(); await nghi();
    ra.roi.push([!!tra, a.chay('S.stack.length') === truoc, String(a.tl.body.innerHTML) === man, a.chay('!!TKS.f') === (kieu === 'xung_dot')]);
  }
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { console.error(e.stack || e); process.exit(1); });
