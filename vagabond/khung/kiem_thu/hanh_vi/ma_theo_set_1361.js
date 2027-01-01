/* v1362: không mở mã theo set. Chạy NGUYÊN app_bep.js, chỉ thay máy chủ. Dữ liệu giả.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/ma_theo_set_1361.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const dom = require('./dom_gia.js');
const APP = process.env.NGUON_APP || path.resolve(__dirname, '../../../public/js/app_bep.js');
{
  const qsa = dom.ElementGia.prototype.querySelectorAll;
  dom.ElementGia.prototype.querySelectorAll = function (q) {
    try { return qsa.call(this, q); } catch (e) { if (/khong hieu/.test(e.message)) return []; throw e; }
  };
  dom.ElementGia.prototype.scrollIntoView = function () {};
}
async function nghi() { for (let i = 0; i < 80; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }
let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });
const KHUON = { loai: [{ k: 'cm', ten: 'Đường kính', dv: 'cm', ngan: '%d cm', tu: 4, den: 60 }, { k: 'cai', ten: 'Hộp nhiều cái', dv: 'cái', ngan: 'Hộp %d cái', tu: 2, den: 100 }], chu: [{ k: 'chu:lon', ngan: 'Size lớn' }], toi_da: 12 };
const GY = { mon: [{ ten: 'Bánh Ổ Mẫu', anh: '', giong: 1, sizes: [{ k: 'cm:12', ngan: '12 cm', gia: 400000 }, { k: 'cm:16', ngan: '16 cm', gia: 600000 }] }], so_mon: 1,
  size: [{ k: 'cm:12' }, { k: 'cm:14' }, { k: 'cm:16' }], gia_size: { 'cm:12': { gia: 400000, mon: [] }, 'cm:16': { gia: 600000, mon: [] } }, da_co: {}, nhom_goi_y: [], trung: [], thanh_phan: ['kem tươi'], nhac: [] };

function appMoi(tra) {
  const tl = dom.taiLieuGia();
  tl.readyState = 'loading'; tl.head = tl.createElement('head'); tl.documentElement = tl.createElement('html');
  const vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  const kho = () => { const x = {}; return { getItem: a => (a in x ? x[a] : null), setItem: (a, v) => { x[a] = String(v); }, removeItem: a => { delete x[a]; }, key: i => Object.keys(x)[i] || null, get length() { return Object.keys(x).length; } }; };
  const hen = new Map(); let so = 0;
  const g = {
    console: { log() {}, warn() {}, error() {}, info() {} }, document: tl, navigator: { userAgent: 'node', onLine: true },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', origin: 'https://app.x', replace() {}, reload() {} },
    history: { pushState() {}, replaceState() {}, back() {}, state: null }, frappe: { session: { user: 'thu@vagabond.invalid' }, csrf_token: 'x' },
    localStorage: kho(), sessionStorage: kho(), fetch: () => new Promise(() => {}),
    setTimeout: (f, ms) => { hen.set(++so, { f, ms }); return so; }, clearTimeout: i => { hen.delete(i); },
    setInterval: () => 0, clearInterval() {}, requestAnimationFrame: f => f(),
    matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }), addEventListener() {}, removeEventListener() {},
    getComputedStyle: () => ({}), URL, URLSearchParams, Blob, Intl, TextEncoder, TextDecoder
  };
  g.window = g; g.self = g; g.__bao = []; g.__dongY = true; const goi = [];
  g.__api = (m, a) => {
    const v = m.replace('vagabond.', ''); goi.push({ v, a: JSON.parse(JSON.stringify(a || {})) });
    return v in tra ? Promise.resolve().then(() => tra[v](a)) : Promise.resolve({});
  };
  vm.createContext(g); KICH.runInContext(g);
  g.__k.chay('rawCall = function (m, a) { return window.__api(m, a); }; S.user = "thu@vagabond.invalid"; S.roles = [];' +
    'toast = function (c) { window.__bao.push(String(c)); }; baoTin = function (c) { window.__bao.push("HỘP " + c); }; busy = function () {};' +
    'confirmSheet = function (t, m) { window.__bao.push("HỎI " + t + "|" + m); return Promise.resolve(window.__dongY); };');
  const tim = q => { const el = tl.body.querySelector(q); assert(el, 'không thấy ' + q); return el; };
  return {
    g, goi, bao: g.__bao, tim, co: q => !!tl.body.querySelector(q), chay: c => g.__k.chay(c), lan: v => goi.filter(x => x.v === v).map(x => x.a),
    bam: async q => { const el = tim(q); let n = el; while (n && !n.onclick) n = n.parentNode; assert(n, 'không ai nghe ' + q); await n.onclick.call(n, dom.suKien('click', {}, el)); await nghi(); },
    go: async (q, v) => { const el = tim(q); el.value = v; let n = el; while (n && !n.oninput) n = n.parentNode; assert(n, 'không ai nghe ' + q); n.oninput(dom.suKien('input', {}, el)); await nghi(); },
    cho: async () => { for (const [i, x] of [...hen]) if (x.ms === 350) { hen.delete(i); x.f(); } await nghi(); }
  };
}
const size = m => JSON.parse(JSON.stringify(m.chay('DXM.f.cac_size'))).map(x => [x.k, x.gia_ban]);
const CAI = () => ({ nhom: ['Bánh Ổ'], la_duyet: 1, size: KHUON, nhom_hop: 'Hộp bánh theo mùa' });

async function moi(gy) {
  const m = appMoi({ 'de_xuat_mon.cai_dat': CAI, 'de_xuat_mon.goi_y': gy || (() => GY), 'de_xuat_mon.gui': () => ({ name: 'DXM-1', cac_size: [], quyen: {} }), 'de_xuat_mon.danh_sach': () => ({ ds: [], dem_tt: {}, dem_nhom: {} }) });
  m.chay('dxmMoi()'); await nghi();
  await m.go('#dxmTen', 'Bánh Ổ Dâu');
  m.chay('DXM.f.nhom = "Bánh Ổ"; scrDxmPhieu("")'); await m.cho();
  return m;
}

(async function () {
  const SET = le => ({ chu: 'set 10 cái', so: 10, ten_le: 'Bánh mì Mẫu', le, o_ten: 1, cau: 'Mã hàng chỉ mở cho một cái. <b>' });
  /* 1. Tên ghi set: báo ngay lúc gõ, không gửi được, một chạm đổi về tên một cái rồi gửi được. */
  let m = await moi(a => Object.assign({}, GY, { theo_set: /set 10/.test(a.ten) ? SET([]) : null }));
  assert(!m.co('[data-dxmle]'), 'tên một cái thì không báo');
  await m.go('#dxmTen', 'Bánh mì Mẫu, set 10 cái'); await m.cho();
  const nhac = m.tim('#dxmTenNhac').innerHTML;
  assert(/chỉ mở cho một cái/.test(nhac) && /&lt;b&gt;/.test(nhac), 'câu báo hiện và được thoát chữ');
  await m.bam('[data-dxmsize=""]'); await m.go('[data-dxmgia=""]', '5000');
  await m.bam('#dxmGui');
  assert.strictEqual(m.lan('de_xuat_mon.gui').length, 0, 'tên theo set không gửi');
  assert(m.bao.some(x => /^HỘP .*chỉ mở cho một cái/.test(x)), 'nói vì sao chưa gửi');
  await m.bam('[data-dxmle]'); await m.cho();
  assert.strictEqual(m.tim('#dxmTen').value, 'Bánh mì Mẫu');
  assert(!m.co('[data-dxmle]'));
  await m.bam('#dxmGui');
  assert.strictEqual(JSON.parse(m.lan('de_xuat_mon.gui')[0].du_lieu).ten_mon, 'Bánh mì Mẫu');
  /* 2. Đã có mã một cái thì không mời đổi tên: không cần đề xuất nữa. */
  m = await moi(() => Object.assign({}, GY, { theo_set: SET([{ ma: 'BANU90001', ten: 'Bánh mì Mẫu' }]) }));
  assert(!m.co('[data-dxmle]') && /chỉ mở cho một cái/.test(m.tim('#dxmTenNhac').innerHTML));
  /* 3. Size Hộp nhiều cái chỉ có ở nhóm Hộp bánh theo mùa. */
  const muc = async nhom => { m = await moi(); m.chay('window.__muc = null; sheet = function (t, ds) { window.__muc = ds.map(function (x) { return x.value; }); }; DXM.f.nhom = ' + JSON.stringify(nhom) + '; dxmSizeKhac()'); return Array.from(m.g.__muc); };
  assert.deepStrictEqual(await muc('Bánh khô'), ['cm', 'chu:lon']);
  assert.deepStrictEqual(await muc('Hộp bánh theo mùa'), ['cm', 'cai', 'chu:lon']);

  /* 4. Combo: chọn mã có sẵn lưu đúng MÃ; chọn Cấp mã mới thì gửi cờ cap_ma, không gửi mã. */
  const combo = async (chon, nhom) => {
    const a = appMoi({ 'khuyen_mai.luu_combo': () => ({ ma: 'CB1' }) });
    a.chay('getList = function () { return Promise.resolve([{ name: "KMCB90001", item_name: "Combo Mẫu" }]); }; go = function () {};' +
      'sheet = function (t, ds, c, f) { window.__ds = ds; window.__f = f; };' +
      'kmData = { cb: [{ name: "CB1", ma_combo: "CB1", ten: "Combo 6 bánh Mẫu", bat: 1, kieu: "Gia tron goi", gia_combo: 90000, nhom: ' + JSON.stringify(nhom || []) + ', dong: [{ item_code: "A", ten_mon: "Bánh Mẫu", so_luong: 6, gia_goc: 20000, nhom: "" }] }] };');
    await a.chay('kmSheetCombo("CB1")'); await nghi();
    await a.bam('#cbMaHang');
    const ds = a.g.__ds, x = ds.filter(d => d.value === chon)[0];
    if (!x) return ds.map(d => d.value);
    a.g.__f(x); await a.bam('#cbLuu');
    assert.strictEqual(a.lan('khuyen_mai.luu_combo').length, 1, 'có lưu: ' + a.bao.join('; '));
    return JSON.parse(a.lan('khuyen_mai.luu_combo')[0].du_lieu);
  };
  let d = await combo('KMCB90001');
  assert.deepStrictEqual([d.ma_hang, d.cap_ma], ['KMCB90001', 0]);
  d = await combo('CAP_MOI');
  assert.deepStrictEqual([d.ma_hang, d.cap_ma], ['', 1]);
  assert.deepStrictEqual(Array.from(await combo('CAP_MOI', [{ ten: 'Bánh', chon_toi_thieu: 1, chon_toi_da: 1 }])), ['', 'KMCB90001'], 'combo cho khách chọn không cấp mã');
  console.log('OK');
})().catch(e => { console.error(e); process.exit(1); });
