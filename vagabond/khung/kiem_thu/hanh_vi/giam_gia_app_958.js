/* v958: màn Giảm giá Food App chạy THẬT trên nguyên app_bep.js, máy chủ giả ghi lại lời gọi.
 * Dữ liệu giả. In JSON; ca Python thu_giam_gia_app_958.py chốt.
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



const P = 'vagabond.giam_gia_app.', MA = 'GGA-26-0001', TOI = 'mkt@vagabond.invalid';
const M = (m, gia, l, t, n) => ({ muc: m, gia: gia, lai: l, them: t, tuan: n });
const BANG = () => [M(5, 95000, 36500, 10, 8), M(10, 90000, 33000, 22, 9), M(15, 85000, 29500, 36, 10)];
function mon(them) {
  return Object.assign({ item: 'GIA-A', ten: 'Bánh mẫu', anh: '', ban: 28, ban_du: 28, ton: 12, co_kho: 1, so_ngay: 28, du: 1, nhom: 'giam', muc: 10, ly_do: 'Bán chậm.', bang: BANG(), gia: 100000, tra: 100000, lai_nay: 40000, dang_giam: 0, tuan: 7 }, them || {});
}
function deXuat(them) {
  return Object.assign({ merchant: '5-GIA', kenh: 'GrabFood', kenh_ds: ['GrabFood', 'ShopeeFood'], lap: 1, gd: 0, cua_hang: [{ ma: '5-GIA', ten: 'Cửa hàng mẫu' }], so_ngay: 28, so_don: 100, so_don_du: 90, den: '2026-12-21', tran: 20, san: 20, cho_duyet: 1, cho_cai: 0,
    mon: [mon(), mon({ item: 'GIA-B', ten: 'Trà mẫu', nhom: 'giu', muc: 0 }), mon({ item: 'GIA-C', ten: 'Kem mẫu', dot: { ma: MA, tt: 'Đã cài', muc: 5 } }), mon({ item: 'GIA-D', ten: 'Mứt mẫu', nhom: 'chua', muc: 0, du: 0, bang: [], gia: undefined })] }, them || {});
}
function dot(them, q) {
  return Object.assign({ name: MA, kenh: 'GrabFood', merchant: '5-GIA', ten_cua_hang: 'Cửa hàng mẫu', item: 'GIA-A', ten_mon: 'Bánh mẫu', anh: '', ghi_chu: '', ly_do_tra: '', ly_do_huy: '', muc: 10, tu_ngay: '2026-12-23', den_ngay: '2026-12-27', so_ngay: 5,
    trang_thai: 'Chờ giám đốc duyệt', so: { muc: 10, gia: 90000, lai: 33000, them: 22, tuan: 9, gia_nay: 100000, lai_nay: 40000, ban: 28, so_ngay_doc: 28, ban_ngay: 1 }, ban_luu: 1, ten_lap: 'Mẫu', ten_duyet: '',
    quyen: Object.assign({ duyet: 0, tra: 0, sua: 0, cai: 0, huy: 0, dung: 0 }, q || {}), ket_qua: null, nay: mon(), nhat_ky: [{ luc: '2026-12-22 09:00:00', nguoi: 'Mẫu', chu: 'Gửi giám đốc duyệt' }] }, them || {});
}
function may(d, dx) {
  const s = { goi: [], tra: {} };
  s.goiHam = function (m, a) {
    const v = m.replace(P, ''); s.goi.push({ v: v, a: JSON.parse(JSON.stringify(a || {})) });
    if (s.tra[v]) return s.tra[v]();
    if (v === 'de_xuat') return Promise.resolve(dx || deXuat());
    if (v === 'danh_sach') return Promise.resolve({ ds: [], dem_tt: { tat_ca: 0 }, dem_kenh: { tat_ca: 0 }, trang: 1, con_nua: 0 });
    return Promise.resolve(d);
  };
  s.lan = v => s.goi.filter(x => x.v === v);
  return s;
}
(async function () {
  const ra = {}, html = a => String(a.tl.body.innerHTML);
  let s = may(dot()), a = appMoi(s);
  ra.dia_chi = ['?mo=' + MA + '|/giam-gia-food-app/', '?mo=' + MA + '|/brief-thiet-ke', '?mo=<x>|/giam-gia-food-app'].map(x => a.chay('ggaMoTuDiaChi(' + JSON.stringify(x.split('|')[0]) + ',' + JSON.stringify(x.split('|')[1]) + ')'));
  const vao = 'go(function () { return scrGga(); })';
  await a.mo(vao); ra.ds = html(a);
  ra.loc = ['ggaLocMon(GGA.kq.mon, "giam", "banh MAU")', 'ggaLocMon(GGA.kq.mon, "", "tra")'].map(c => JSON.parse(a.chay('JSON.stringify(' + c + '.map(function (r) { return r.ten; }))')));

  await a.bam('[data-ggalap="GIA-A"]');
  const b1 = html(a).indexOf('33.000 đ') > 0; await a.bam('[data-ggam="15"]');
  ra.bang = [b1, html(a).indexOf('29.500 đ') > 0 && html(a).indexOf('33.000 đ') < 0];
  await a.bam('[data-ggan="7"]');
  s.tra.gui = () => new Promise(() => {}); a.chay('ggaGui(); ggaGui()'); await nghi();
  const g = s.lan('gui'), o = JSON.parse(g[0].a.du_lieu);
  ra.gui = [g.length, o.merchant, o.item, o.muc, o.so_ngay, o.tu_ngay, String(g[0].a.khoa_tao).length >= 8];

  s = may(dot(), deXuat({ lap: 0 })); a = appMoi(s); await a.mo(vao); ra.chi_xem = html(a).split('data-ggalap').length - 1;

  s = may(dot({}, { sua: 1, huy: 1 })); a = appMoi(s); await a.mo('go(function () { return scrGgaXem("' + MA + '"); })'); await a.bam('#ggaSua');
  s.tra.gui = () => Promise.resolve(dot({ xung_dot: 1, ban_luu: 9, muc: 5 }, { sua: 1 })); await a.bam('#ggaGui');
  const f = JSON.parse(a.chay('JSON.stringify(GGA.f)')); await a.bam('#ggaGui');
  ra.xung_dot = [f.muc, f.ban_luu, s.lan('gui').length, +s.lan('gui')[1].a.ban_luu];

  s = may(dot()); a = appMoi(s); let tra = null; await a.mo(vao); await a.bam('[data-ggalap="GIA-A"]');
  s.tra.gui = () => new Promise(r => { tra = r; }); a.chay('ggaGui()'); await nghi(); await a.mo('GGA.tab = "dx"; ' + vao);
  const sau = a.chay('S.stack.length'), man = html(a); if (tra) tra(dot()); await nghi(); await nghi();
  ra.roi = [!!tra, a.chay('S.stack.length') === sau, html(a) === man];

  const mo = async (d, tr) => { s = may(d); Object.assign(s.tra, tr || {}); a = appMoi(s); await a.mo('go(function () { return scrGgaXem("' + MA + '"); })'); };
  await mo(dot({ ban_luu: 3 }, { duyet: 1, tra: 1, sua: 1, huy: 1 }));
  const h1 = html(a); await a.bam('#ggaDuyet');
  ra.gd = [h1.indexOf('Duyệt giảm 10%') > 0, h1.indexOf('ggaTra') > 0, h1.indexOf('ggaCai') > 0, +s.lan('duyet')[0].a.ban_luu];
  await mo(dot({}, { duyet: 1, tra: 1 })); a.g.__dapChu = [' ']; await a.bam('#ggaTra'); const t0 = s.lan('tra_lai').length;
  a.g.__dapChu = ['Giảm ít hơn']; await a.bam('#ggaTra'); ra.tra = [t0, s.lan('tra_lai').length, s.lan('tra_lai')[0].a.ly_do];
  await mo(dot({ trang_thai: 'Chờ cài trên sàn' }, { cai: 1 })); a.g.__dapCo = [false]; await a.bam('#ggaCai'); const c0 = s.lan('da_cai').length;
  a.g.__dapCo = [true]; await a.bam('#ggaCai'); ra.cai = [c0, s.lan('da_cai').length];

  const lech = d => { a.g.__d = d; return a.chay('ggaLech(window.__d)'); };
  ra.lech = [lech(dot()), lech(dot({ nay: null })).indexOf('không đọc lại được') > 0, lech(dot({ nay: mon({ bang: [M(5, 95000, 20000, 1, 1)] }) })).indexOf('không còn giữ đủ') > 0,
    lech(dot({ nay: mon({ bang: [M(10, 90000, 30000, 22, 9)] }) })).indexOf('30.000') > 0, lech(dot({ trang_thai: 'Đã cài', nay: null }))];
  const kq = k => { a.g.__d = dot({ trang_thai: 'Đã cài', ket_qua: k }); return a.chay('ggaKetQua(window.__d)'); };
  const K = { ban: 10, thuong: 5, lai: 330000, lai_thuong: 200000, hon: 130000, so_ngay: 3, tong_ngay: 5 };
  ra.kq = [kq(null).indexOf('Chưa có báo cáo') > 0, kq(K).indexOf('Lãi hơn 130.000 đ') > 0 && kq(K).indexOf('3/5 ngày') > 0, kq(Object.assign({}, K, { hon: -5000 })).indexOf('Lãi kém 5.000 đ') > 0, kq(Object.assign({}, K, { hon: null, ban_du: 5 })).indexOf('đủ giá vốn 5/10 phần') > 0];
  await mo(dot({ nhat_ky: Array.from({ length: 12 }, (_, i) => ({ luc: '2026-12-22 09:00:00', nguoi: 'Mẫu', chu: 'Dòng ' + i })) }));
  const n = html(a), cat = n.indexOf('<details data-kmkgon'); ra.nk = [cat > 0 ? (n.slice(0, cat).match(/Dòng \d+/g) || []).length : -1, n.indexOf('Xem 7 dòng nữa') > 0];

  /* Codex #945: bản nháp tự lưu trên máy, qua đúng đường sdBoc. */
  const F = c => JSON.parse(a.chay('JSON.stringify(' + c + ')')), kho = () => F('sdDs()');
  s = may(dot()); a = appMoi(s); await a.mo(vao); await a.bam('[data-ggalap="GIA-A"]'); await a.bam('[data-ggam="15"]'); await a.bam('[data-ggan="7"]'); await a.go('#ggaGc', 'Ghi chú giả');
  a.chay('sdLuuNgay()');
  const n1 = kho()[0], g1 = JSON.parse(n1.js).s;
  ra.nhap = ['mon' in g1, g1.muc, g1.so_ngay, g1.ghi_chu, n1.tieu_de === 'Bánh mẫu'];
  const khoaN = n1.khoa, luu = Object.assign({}, n1); delete luu.khoa;
  const taiLai = async (dx, sua) => {
    const b = JSON.parse(JSON.stringify(luu)), j = JSON.parse(b.js); Object.assign(j.s, sua || {}); b.js = JSON.stringify(j); b.luc = Date.now();
    s = may(dot(), dx); a = appMoi(s); a.g.localStorage.setItem(khoaN, JSON.stringify(b));
  };
  await taiLai(deXuat({ mon: [mon({ muc: 5, bang: [M(5, 95000, 30000, 1, 8), M(15, 85000, 21000, 90, 14)] })] }));
  a.chay('sdHoi = function () { window.__hoiNhap = 1; return Promise.resolve("tiep"); }');
  await a.mo(vao); await a.bam('[data-ggalap="GIA-A"]'); await nghi();
  let f2 = F('GGA.f'); ra.mo_lai = [a.g.__hoiNhap ? 'tiep' : '', f2.muc, f2.so_ngay, f2.ghi_chu, html(a).indexOf('21.000 đ') > 0, html(a).indexOf('Ghi chú giả') > 0];
  await taiLai(deXuat({ mon: [mon({ bang: [M(5, 95000, 30000, 1, 8)] })] }), { tu_ngay: '2026-12-01' });
  await a.mo('sdMoLai(' + JSON.stringify(khoaN) + ')'); f2 = F('GGA.f'); ra.ha_muc = [f2.muc, f2.tu_ngay, html(a).indexOf('30.000 đ') > 0];
  await taiLai(deXuat({ mon: [mon({ bang: [] })] })); await a.mo('sdMoLai(' + JSON.stringify(khoaN) + ')'); await nghi();
  ra.het_muc = [a.g.__bao.some(x => x.indexOf('không lập tiếp được') > 0), F('GGA.f') === null];
  await taiLai(); await a.mo('sdMoLai(' + JSON.stringify(khoaN) + ')'); await a.bam('#ggaGui');
  ra.xoa_nhap = [kho().length, a.chay('SD_MAN.giam_gia_app.chuaLuu({ xung_dot: 1, quyen: { sua: 1 } })'), a.chay('SD_MAN.giam_gia_app.chuaLuu({ xung_dot: 1, quyen: { sua: 0 } })')];
  ra.thieu_von = [a.chay('ggaDuVon({ ban: 28, ban_du: 20 })'), a.chay('ggaDuVon({ ban: 28, ban_du: 28 })')];
  process.stdout.write(JSON.stringify(ra));
})().catch(e => { console.error(e.stack || e); process.exit(1); });
