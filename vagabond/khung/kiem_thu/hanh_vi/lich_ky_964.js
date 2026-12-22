/* v964: lịch tháng, quý của Kế hoạch marketing chạy THẬT trên nguyên app_bep.js, máy chủ giả ghi lại lời gọi.
 * Dữ liệu giả. In JSON; ca Python thu_lich_ky_964.py chốt.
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



const P = 'vagabond.ke_hoach_marketing.', HN = '2026-12-22';
function ky(xem, moc, them) {
  const quy = xem === 'quy', tu = quy ? '2026-10-01' : '2026-12-01', ds = [];
  for (let d = new Date(tu + 'T00:00:00Z'); d < new Date('2027-01-01T00:00:00Z'); d.setUTCDate(d.getUTCDate() + 1)) {
    const n = d.toISOString().slice(0, 10);
    ds.push({ ngay: n, muc: n < HN ? 'qua' : 'trong', bai: [], viec: [], dip: [], ke_hoach: [], gio: n < HN ? undefined : '11:30' });
  }
  const o = n => ds.filter(x => x.ngay === n)[0], bai = i => ({ name: 'BD-' + i, tieu_de: 'Bài mẫu ' + i, gio: '07:30', trang_thai: 'Đã hẹn giờ', kieu: 'Bài đăng', hieu: 'vagabond' });
  Object.assign(o('2026-12-24'), { muc: 'chac', bai: [1, 2, 3, 4, 5, 6, 7].map(bai), dip: [{ ten: 'Giáng sinh', mau: 'letang' }] });
  Object.assign(o('2026-12-26'), { viec: [{ ma: 'KHM-1', ke_hoach: 'Kế hoạch mẫu', ten: 'Chụp ảnh', xong: 0 }] });
  return Object.assign({ xem: xem, moc: tu, ten: quy ? 'Quý 4/2026' : 'Tháng 12/2026', truoc: quy ? '2026-07-01' : '2026-11-01', sau: '2027-01-01', hom_nay: HN, hieu: '', ngay: ds, so_trong: 9,
    ke_hoach_mo: [{ name: 'KHM-1', ten: 'Kế hoạch mẫu', ngay: '2027-02-06' }, { name: 'KHM-2', ten: 'Kế hoạch hai', ngay: '2027-02-14' }] }, them || {});
}
function may(them) {
  const s = { goi: [], tra: {} };
  s.goiHam = function (m, a) {
    const v = m.replace(P, ''); s.goi.push({ v: v, a: JSON.parse(JSON.stringify(a || {})) });
    if (s.tra[v]) return s.tra[v](a);
    if (v === 'lich_ky') return Promise.resolve(ky(a.xem, a.moc, Object.assign({ hieu: a.hieu }, them)));
    if (v === 'cai_dat') return Promise.resolve({ soan: 1, gd: 0, nguoi: [], mau: [{ k: 'letang', ten: 'Dịp', mo: '', viec: [] }] });
    if (v === 'vagabond.bai_dang.tao') return Promise.resolve({ bai: { name: 'BD-MOI' } });
    if (v === 'chi_tiet') return Promise.resolve({ name: a.ma, ten: 'Kế hoạch hai', mau: 'letang', ten_mau: 'Dịp', ngay: '2027-02-14', trang_thai: 'Đang chạy', ngan_sach: 0, da_chi: 0, ban_luu: 1, ten_lap: 'Mẫu', con_ngay: 54, viec: [], chi: [], nhat_ky: [],
      quyen: { xem: true, sua: true, viec: true, chi: false, duyet: false, huy: true } });
    return Promise.resolve({ ds: [], dem_tt: {}, dem_mau: {}, trang: 1, con_nua: 0, soan: 1 });
  };
  s.lan = v => s.goi.filter(x => x.v === v);
  return s;
}
async function moLich(them) {
  const s = may(them), a = appMoi(s);
  a.chay('window.__soan = []; scrBaiDangSoan = function (ma) { window.__soan.push(ma); }; crmMoSheet = (function (cu) { return function (x) { var o = cu(x); window.__ov = o; return o; }; })(crmMoSheet);');
  await a.mo('go(function () { return scrKmkLich(); })');
  return { s, a };
}
(async function () {
  const ra = {};
  let { s, a } = await moLich();
  const l = s.lan('lich_ky')[0].a, o = Array.from(a.tl.body.querySelectorAll('[data-kmkng]'));
  /* 01/12/2026 là Thứ Ba: một ô đệm trước ngày 1. */
  const luoi = a.chay('kmkLuoi([{ ngay: "2026-12-01" }], function () { return "X"; })');
  ra.thang = [l.xem, l.moc, o.length, (luoi.match(/<div><\/div>/g) || []).length];
  ra.trong = [String(a.tl.body.innerHTML).indexOf('Còn 9 ngày trống từ hôm nay') >= 0, a.chay('(function () { var k = ' + JSON.stringify(ky('thang')) + '; return kmkONgay(k)(k.ngay[22]).indexOf("dashed") > 0; })()')];
  await a.bam('[data-kmklx="quy"]'); await a.bam('#kmkKyTruoc'); await a.bam('#kmkKySau'); await a.bam('[data-kmklh="sonneto"]');
  ra.goi = s.lan('lich_ky').slice(1).map(x => [x.a.xem, x.a.moc, x.a.hieu]);
  ra.o_quy = a.chay('(function () { var k = ' + JSON.stringify(ky('quy')) + '; return kmkONgay(k)(k.ngay[0]).indexOf("min-height:44px") > 0; })()');

  ({ s, a } = await moLich());
  await a.bam('[data-kmkng="2026-12-05"]');
  ra.qua = [!!a.tim('[data-kmknsoan]'), !!a.tim('[data-kmknviec]')];
  a.chay('__ov.remove()');
  await a.bam('[data-kmkng="2026-12-23"]');
  s.tra['vagabond.bai_dang.tao'] = () => Promise.reject(new Error('mất mạng'));
  await a.bam('[data-kmknsoan]'); ra.soan_loi = [!!a.tim('[data-kmknsoan]'), a.g.__soan.length === 0];
  delete s.tra['vagabond.bai_dang.tao']; s.goi.length = 0;
  const nut = a.tim('[data-kmknsoan]'); nut.click(); nut.click(); await nghi(); await nghi();
  ra.soan = [s.lan('vagabond.bai_dang.tao').length, s.lan('vagabond.bai_dang.tao')[0].a.hen_luc, a.g.__soan[0]];

  ({ s, a } = await moLich());
  await a.bam('[data-kmkng="2026-12-23"]');
  let xong; s.tra['vagabond.bai_dang.tao'] = () => new Promise(r => { xong = r; });
  await a.bam('[data-kmknsoan]'); await a.mo('go(function () { return scrKmk(); })');
  xong({ bai: { name: 'BD-MUON' } }); await nghi(); await nghi();
  ra.soan_roi = a.g.__soan.length === 0;

  ({ s, a } = await moLich());
  await a.bam('[data-kmkng="2026-12-23"]'); await a.bam('[data-kmknviec]');
  a.chay('document.body.querySelectorAll(".shi")[1].click()'); await nghi(); await nghi();
  ra.viec = [a.chay('KMK.sv && KMK.sv.kh'), a.chay('KMK.sv && KMK.sv.han'), (s.lan('chi_tiet')[0] || { a: {} }).a.ma, !!a.tim('#kmkVTen')];

  ({ s, a } = await moLich({ ke_hoach_mo: [] }));
  await a.bam('[data-kmkng="2026-12-23"]'); await a.bam('[data-kmknviec]'); ra.viec_trong = !!a.tim('#kmkTen');

  ({ s, a } = await moLich());
  await a.bam('[data-kmkng="2026-12-24"]');
  ra.gap = /data-kmkgon="7".*Xem 2 bài nữa/.test(a.chay('String(__ov.innerHTML)'));
  await a.bam('[data-kmkndip="0"]'); await nghi();
  ra.dip = JSON.parse(a.chay('JSON.stringify([KMK.f.mau, KMK.f.ten, KMK.f.ngay])'));
  ({ s, a } = await moLich());
  await a.bam('[data-kmkng="2026-12-24"]'); await a.bam('[data-kmknb="BD-1"]'); const b1 = a.g.__soan[0];
  ({ s, a } = await moLich());
  await a.bam('[data-kmkng="2026-12-26"]'); await a.bam('[data-kmknk="KHM-1"]');
  ra.mo = [b1, (s.lan('chi_tiet')[0] || { a: {} }).a.ma];

  ({ s, a } = await moLich());
  const cho = []; s.tra.lich_ky = x => new Promise(r => cho.push([r, x]));
  a.chay('KMK.lx = "quy"; scrKmkLich(); KMK.lx = "thang"; scrKmkLich()'); await nghi();
  cho[1][0](ky('thang')); await nghi(); cho[0][0](ky('quy')); await nghi(); await nghi();
  ra.muon = String(a.tl.body.innerHTML).indexOf('Tháng 12/2026') >= 0;
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { console.error(e.stack || e); process.exit(1); });
