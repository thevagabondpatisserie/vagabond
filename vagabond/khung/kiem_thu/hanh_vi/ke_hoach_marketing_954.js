/* v954: màn Kế hoạch marketing chạy THẬT trên nguyên app_bep.js, máy chủ giả ghi lại lời gọi.
 * Dữ liệu giả. In JSON; ca Python thu_ke_hoach_marketing_954.py chốt.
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



const P = 'vagabond.ke_hoach_marketing.', MA = 'KHM-26-12-0001', TOI = 'mkt@vagabond.invalid';
const Q0 = { xem: true, sua: false, viec: false, chi: false, duyet: false, huy: false }, LAP = { sua: true, viec: true, chi: true, huy: true };
function viec(ma, loai, them) { return Object.assign({ ma: ma, ten: 'Việc ' + ma, loai: loai || '', han: '2026-12-23', nguoi: TOI, ten_nguoi: 'Mẫu', xong: 0, xong_luc: '', tre: 0, brief: '', tt_brief: '', bai_dang: '', danh_dau: 1 }, them || {}); }
function kh(them, q) {
  return Object.assign({ name: MA, ten: 'Kế hoạch mẫu', mau: 'tet', ten_mau: 'Tết', ngay: '2027-02-06', trang_thai: 'Đang chạy', ngan_sach: 5000000, da_chi: 0, ly_do_tra: '', ly_do_huy: '', ban_luu: 7, ten_lap: 'Mẫu',
    con_ngay: 46, viec: [viec('V1'), viec('V2', 'brief'), viec('V3', 'bai')], chi: [], nhat_ky: [], quyen: Object.assign({}, Q0, q || LAP) }, them || {});
}
const CAI = { soan: 1, gd: 0, nguoi: [{ user: TOI, ten: 'Marketing Mẫu', chuc_danh: '', bo_phan: 'Marketing' }],
  mau: [{ k: 'letang', ten: 'Dịp tặng quà', mo: 'Mẫu.', viec: [] }, { k: 'tet', ten: 'Tết', mo: 'Mẫu.', viec: [{ lech: 60, ten: 'A' }, { lech: 30, ten: 'B' }] }] };
const DIP = [{ ten: 'Giáng sinh', loai: 'Tặng quà', ngay: '2026-12-24', mau: 'letang', bat_dau: '2026-11-26', con: 2, ke_hoach: [] },
  { ten: 'Tết Nguyên đán', loai: 'Âm lịch', ngay: '2027-02-06', mau: 'tet', bat_dau: '2026-12-23', con: 46, ke_hoach: [{ name: MA, ten: 'Kế hoạch mẫu' }] },
  { ten: 'Ngày đôi 3.3', loai: 'Ngày đôi', ngay: '2027-03-03', mau: 'ngaydoi', bat_dau: '2027-02-21', con: 71, ke_hoach: [] }];
function may(d, soan) {
  const s = { goi: [], tra: {} };
  s.goiHam = function (m, a) {
    const v = m.replace(P, ''); s.goi.push({ v: v, a: JSON.parse(JSON.stringify(a || {})) });
    if (s.tra[v]) return s.tra[v]();
    if (v === 'cai_dat') return Promise.resolve(CAI);
    if (v === 'lich') return Promise.resolve({ ds: DIP });
    if (v === 'vagabond.brief_thiet_ke.cai_dat') return Promise.resolve({ soan: 1, nguoi: [{ user: TOI, ten: 'Mẫu' }], kho: [], nha_in: [], nguoi_gan: TOI });
    if (v === 'danh_sach') return Promise.resolve({ ds: [{ name: MA, ten: 'Kế hoạch mẫu', ten_mau: 'Tết', trang_thai: 'Đang chạy', ngay: '2027-02-06', con_ngay: 46, ngan_sach: 0, so_viec: 10, so_xong: 3, so_tre: 2, tiep: { ten: 'Chụp ảnh', han: '2026-12-23' } }],
      dem_tt: { tat_ca: 1, mo: 1, tre: 1, 'Đang chạy': 1 }, dem_mau: { tat_ca: 1, tet: 1 }, trang: 1, con_nua: 0, soan: soan });
    return Promise.resolve(d);
  };
  s.lan = v => s.goi.filter(x => x.v === v);
  return s;
}
(async function () {
  const ra = {};
  let s = may(kh(), 1), a = appMoi(s);
  ra.dia_chi = ['?mo=' + MA + '|/ke-hoach-marketing/', '?mo=' + MA + '|/brief-thiet-ke', '?mo=<x>|/ke-hoach-marketing'].map(x => a.chay('kmkMoTuDiaChi(' + JSON.stringify(x.split('|')[0]) + ',' + JSON.stringify(x.split('|')[1]) + ')'));
  await a.mo('scrKmk()'); ra.ds_html = String(a.tl.body.innerHTML);
  let s2 = may(kh(), 0), a2 = appMoi(s2, 'lam@vagabond.invalid');
  await a2.mo('scrKmk()'); ra.ds_lam = [!!a2.tim('#kmkMoi'), !!a2.tim('[data-kmkmuc="lich"]')];
  a.chay('KMK.lx = "dip"'); await a.bam('[data-kmkmuc="lich"]');
  ra.lich = ['chinh', 'Ngày đôi', 'tat'].map(x => a.chay('kmkLocDip(KMK.lich, "' + x + '").length'));
  await a.bam('[data-kmkdip="1"]'); await nghi();
  ra.dip = JSON.parse(a.chay('JSON.stringify([KMK.f.mau, KMK.f.ten, KMK.f.ngay, KMK.f.nguoi])'));
  ra.xem_truoc = JSON.parse(a.chay('JSON.stringify(kmkXemTruoc(KMK.cai.mau[1], "2027-02-06", "2026-12-22").map(function (x) { return [x.han, x.don]; }))'));
  await a.go('#kmkNs', '5.000.000');
  a.chay('kmkGui(); kmkGui()'); await nghi(); await nghi();
  const t = s.lan('tao'), dl = JSON.parse(t[0].a.du_lieu);
  ra.gui = [t.length, dl.mau, dl.ngan_sach, t[0].a.nguoi, String(t[0].a.khoa_tao).length >= 8];

  s = may(kh(), 1); a = appMoi(s);
  await a.mo('kmkMoi()'); await nghi(); await a.mo('kmkGui()'); ra.thieu = [s.lan('tao').length, a.g.__bao[a.g.__bao.length - 1]];
  a.chay('Object.assign(KMK.f, { ten: "Mẫu", ngay: "2027-02-06" }); scrKmkSoan("")');
  s.tra.tao = () => new Promise(() => {}); a.chay('kmkGui()'); await nghi();
  const nhap = a.chay('JSON.stringify(SD_MAN.ke_hoach_mkt.lay())');
  s = may(kh(), 1); a = appMoi(s);
  a.g.__n = JSON.parse(nhap); a.chay('SD_MAN.ke_hoach_mkt.dat(window.__n)');
  await a.mo('go(function () { return scrKmkSoan(""); })'); await a.mo('kmkGui()');
  ra.nhap = [s.lan('tao').length, JSON.parse(nhap).khoa === (s.lan('tao')[0] || { a: {} }).a.khoa_tao];

  s = may(kh(), 1); a = appMoi(s); a.g.__d = kh();
  await a.mo('kmkSua(window.__d)'); await nghi(); await a.go('#kmkTen', 'Tên tôi sửa');
  s.tra.sua = () => Promise.resolve(kh({ xung_dot: 1, ban_luu: 9, ngay: '2027-03-01' }));
  a.chay('window.__xoa = 0; var xoa0 = sdDaLuu; sdDaLuu = function (x) { window.__xoa++; return xoa0(x); }; SD.dk = SD.dk || "ke_hoach_mkt|x"');
  await a.mo('kmkGui()'); ra.xung_dot = [a.chay('KMK.f.ten'), a.chay('KMK.f.ngay'), a.g.__xoa];

  s = may(kh(), 1); a = appMoi(s); await a.mo('scrKmkXem("' + MA + '")');
  await a.bam('[data-kmksua="V3"]'); await a.go('#kmkVTen', 'Đang gõ dở');
  await a.bam('[data-kmkx="V1"]'); const dd = s.lan('danh_dau')[0].a; ra.danh_dau = [dd.dong, dd.xong];
  ra.sua_viec = a.tim('#kmkVTen') && a.chay('KMK.sv.ten'); await a.bam('#kmkVThoi');
  await a.bam('#kmkCThem'); await a.go('#kmkCNd', 'thuê chụp'); await a.go('#kmkCTien', '1.500.000');
  s.tra.ghi_chi = () => Promise.reject(new Error('mất mạng')); await a.bam('#kmkCLuu');
  const con = a.chay('KMK.sc && KMK.sc.noi_dung'); s.tra.ghi_chi = null; await a.bam('#kmkCLuu');
  const c = s.lan('ghi_chi'); ra.chi = [con, !!c[0].a.khoa && c[0].a.khoa === c[1].a.khoa, c[1].a.so_tien, a.chay('KMK.sc')];

  s = may(kh({ trang_thai: 'Chờ giám đốc' }, { duyet: true }), 1); a = appMoi(s); await a.mo('scrKmkXem("' + MA + '")');
  await a.bam('#kmkDuyet'); ra.duyet = [a.g.__hoi[0].t, s.lan('duyet')[0].a.ban_luu];

  s = may(kh(), 1); a = appMoi(s); await a.mo('scrKmkXem("' + MA + '")'); await a.bam('[data-kmkvb="V2"]'); await nghi();
  ra.brief = [a.chay('BRF.f.ten'), a.chay('BRF.f.tu_viec')];

  s = may(kh(), 1); a = appMoi(s); await a.mo('go(function () { return scrKmkXem("' + MA + '"); })');
  let tha; s.tra.danh_dau = () => new Promise(r => { tha = r; });
  await a.bam('[data-kmkx="V1"]'); await a.mo('go(function () { return scrKmk(); })');
  tha(kh({ ten: 'TRẢ LỜI MUỘN' })); await nghi(); await nghi();
  ra.muon = String(a.tl.body.innerHTML).indexOf('TRẢ LỜI MUỘN') < 0;

  const G = 'vagabond.chu_len_hinh.goi_y';
  s = may(kh(), 1); a = appMoi(s); await a.mo('go(function () { return scrBrfSoan(""); })'); await nghi();
  await a.bam('#brfGoiY'); const g0 = s.lan(G).length;
  await a.go('#brfTen', 'Bài khúc cây');
  s.tra[G] = () => Promise.resolve({ bo: [{ chinh: 'Dòng to', phu: 'Dòng nhỏ', keu_goi: 'Đặt ngay' }], hoi: ['Hạn đặt là ngày nào?'] });
  a.chay('brfGoiY(""); brfGoiY("")'); await nghi(); await nghi();
  const g1 = s.lan(G).length; await a.bam('[data-brfgy="0"]');
  ra.gy = [g0, g1, a.chay('BRF.f.chu_bat_buoc'), a.g.__hoi.length > 0];
  await a.bam('#brfGoiY'); const gl = s.lan(G)[1].a;
  await a.go('#brfChubatbuoc', 'Chữ tôi ghi'); a.g.__dapCo.push(false); await a.bam('[data-brfgy="0"]');
  ra.gy_thay = [a.chay('BRF.f.chu_bat_buoc'), a.g.__hoi.length, JSON.parse(gl.da_co), JSON.parse(gl.du_lieu).chu_bat_buoc];
  const gn = JSON.stringify(JSON.parse(a.chay('JSON.stringify(BRF.f)'))).indexOf('Dòng nhỏ') >= 0;
  await a.mo('brfMoi()'); await nghi(); ra.gy_nhap = [gn, !!a.tim('[data-brfgy]')];

  const Y = 'vagabond.y_tuong_marketing.', y = (k, them) => Object.assign({ k: k, ten: 'Ý ' + k, mo: 'Mẫu', viet: '' }, them || {});
  const DY = { dip: [{ ten: 'Giáng sinh', ngay: '2026-12-24', con: 2, y: [y('k1', { viet: '2026-12-20' })] }], luu: [y('YTM-1', { bo: 1 })],
    nam: [{ k: 'bep', ten: 'Bếp', y: [y('k2')] }, { k: 'nl', ten: 'Nguyên liệu', y: [y('k3')] }] };
  s = may(kh(), 1); a = appMoi(s); s.tra[Y + 'danh_sach'] = s.tra[Y + 'bo'] = () => Promise.resolve(DY);
  await a.mo('go(function () { return scrKmkY(); })');
  await a.bam('#kmkYMoi'); await a.go('#kmkYTen', 'Ý mới');
  s.tra[Y + 'luu'] = () => Promise.reject(new Error('mất mạng')); await a.bam('#kmkYLuu');
  const yc = a.chay('KMKY.f && KMKY.f.ten'); s.tra[Y + 'luu'] = () => Promise.resolve(DY); await a.bam('#kmkYLuu');
  const yl = s.lan(Y + 'luu'); ra.y_luu = [yc, !!yl[0].a.khoa_tao && yl[0].a.khoa_tao === yl[1].a.khoa_tao, a.chay('KMKY.f')];
  await a.bam('[data-kmkyn="nl"]'); const yh = String(a.tl.body.innerHTML);
  await a.bam('[data-kmkyb="YTM-1"]');
  ra.y_nhom = [!!a.tim('[data-kmkyv="k3"]'), !a.tim('[data-kmkyv="k2"]'), yh.indexOf('Có bài 20/12/2026') > 0, a.g.__hoi.length, (s.lan(Y + 'bo')[0] || { a: {} }).a.ma];
  s.tra[Y + 'viet_bai'] = () => Promise.resolve({ bai: 'BD-GIA', da_co: 0 });
  a.chay('window.__mo = null; scrBaiDangSoan = function (m) { window.__mo = m; return Promise.resolve(); }; kmkYLam("viet_bai", { k: "k1" }); kmkYLam("viet_bai", { k: "k1" })'); await nghi(); await nghi();
  ra.y_viet = [s.lan(Y + 'viet_bai').length, s.lan(Y + 'viet_bai')[0].a.k, ['vagabond.bai_dang', a.g.__mo]];
  /* Codex #940: rời form trong lúc chờ thì lời đáp không dựng, không lùi màn đang xem. */
  ra.roi = [];
  for (const kieu of ['tao', 'sua', 'xung_dot']) {
    s = may(kh(), 1); a = appMoi(s); a.g.__d = kh(); let tra;
    await a.mo('go(function () { return scrKmk(); })');
    await a.mo(kieu === 'tao' ? 'kmkMoi()' : 'kmkSua(window.__d)'); await nghi();
    if (kieu === 'tao') a.chay('Object.assign(KMK.f, { ten: "Mẫu", ngay: "2027-02-06" }); scrKmkSoan("")');
    s.tra[kieu === 'tao' ? 'tao' : 'sua'] = () => new Promise(r => { tra = r; });
    a.chay('kmkGui()'); await nghi();
    a.chay('KMK.lx = "dip"'); await a.mo('go(function () { return scrKmkLich(); })');
    const truoc = a.chay('S.stack.length'), man = String(a.tl.body.innerHTML);
    tra(kh(kieu === 'xung_dot' ? { xung_dot: 1, ban_luu: 9 } : {})); await nghi(); await nghi();
    ra.roi.push([a.chay('S.stack.length') === truoc, String(a.tl.body.innerHTML) === man, a.chay('!!KMK.f') === (kieu === 'xung_dot')]);
  }
  ra.gon = [a.chay('kmkGon(["a", "b", "c", "d", "e"], "x")'), a.chay('(kmkGon(["a", "b", "c", "d", "e", "f", "g"], "khoản chi").match(/Xem 2 khoản chi nữa/) || []).length')];
  console.log(JSON.stringify(ra));
})().catch(e => { console.error(e && e.stack); process.exit(1); });
