/* v930: chặn đặt trùng khi nhà cung cấp chưa giao. Nạp NGUYÊN app_bep.js như trang /bep
 * (cách bao_tri_838.js), máy chủ giả trả lời theo tên hàm. Dữ liệu giả.
 *
 *   node dat_trung_930.js                       in JSON kết quả
 *   NGUON_APP=/tmp/app_bep_cu.js node ...       chạy trên app ghép bản khác để thấy đỏ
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
async function nghi() { for (let i = 0; i < 60; i++) await Promise.resolve(); await new Promise(r => setImmediate(r)); }

let src = fs.readFileSync(APP, 'utf8');
const k = src.lastIndexOf('\n})();');
src = src.slice(0, k) + '\nwindow.__k = { chay: function (c) { return eval(c); } };' + src.slice(k);
const KICH = new vm.Script(src, { filename: 'app_bep.js' });

function khoMoi() { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = String(v); }, removeItem: k => { delete m[k]; }, key: i => Object.keys(m)[i] || null, get length() { return Object.keys(m).length; } }; }

const DON = (don, qua, tre) => ({ don: don, ten_ncc: 'NCC giả', hen: '2026-12-10', con_lai: 5, dvt: 'Kg', qua_hen: qua ? 1 : 0, tre_ngay: tre || 0,
  cau: 'Đã đặt NCC giả, hẹn 10/12' + (qua ? ', trễ ' + tre + ' ngày' : '') + ', còn chờ 5 Kg' });

function appMoi() {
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
    localStorage: khoMoi(), sessionStorage: khoMoi(), fetch: () => new Promise(() => {}),
    setTimeout: () => 0, clearTimeout() {}, setInterval: () => 0, clearInterval() {},
    requestAnimationFrame: f => f(), matchMedia: () => ({ matches: false, addEventListener() {}, addListener() {} }),
    addEventListener() {}, removeEventListener() {}, getComputedStyle: () => ({}),
    URL, URLSearchParams, Blob, Intl, TextEncoder
  };
  g.window = g; g.self = g;
  g.__api = function (m, a) {
    goi.push({ m: m.replace('vagabond.', ''), a: a });
    if (m === 'vagabond.don_mua_cho.mon_da_dat') {
      const ma = JSON.parse(a.ma_hang), mon = {};
      if (ma.indexOf('NL-1') >= 0 && !g.__nl1Xong) mon['NL-1'] = [DON('PO-1', true, 4)];
      if (ma.indexOf('NL-2') >= 0) mon['NL-2'] = [DON('PO-2', false)];
      return Promise.resolve({ mon: mon });
    }
    if (m === 'vagabond.don_mua_cho.hen_lai') return Promise.resolve({ ok: 1, hen_lai: a.ngay });
    if (m === 'vagabond.don_mua_cho.nhac_thu_mua') return Promise.resolve({ ok: 1, cau: 'Đã nhắc Thu mua qua Zalo.' });
    if (m === 'vagabond.don_mua_cho.huy_phan_chua_giao') return Promise.resolve(a.mua_lai ? { ok: 1, phieu: 'YCMH-9' } : { ok: 1 });
    return Promise.resolve({});
  };
  vm.createContext(g);
  KICH.runInContext(g);
  const chay = c => g.__k.chay(c);
  chay([
    'window.TOAST = []; window.VE = [];',
    'frame = (function (f) { return function (t, html, opt) { window.VE.push(String(t) + "|" + String(html || "")); return (window.BX = f(t, html, opt)); }; })(frame);',
    'toast = function (s) { window.TOAST.push(String(s)); }; busy = function () {};',
    'api = function (m, a) { return window.__api(m, a); }; rawCall = api;',
    'window.__tl = null; promptSheet = function () { return Promise.resolve(window.__tl); };',
    'window.__xn = true; window.XN = []; confirmSheet = function (t, m) { window.XN.push(String(m || "")); return Promise.resolve(window.__xn); };',
    'window.__ngay = "2026-12-24"; hoiNgay = function () { return Promise.resolve(window.__ngay); };',
    'S.user = "thu@vagabond.invalid"; S.roles = ["Purchase User"];'
  ].join('\n'));
  return { g, goi, chay };
}
/* Sự kiện bấm giả vào nút có thuộc tính data-<ten>="<gt>". */
function bam(ten, gt) {
  const nut = { getAttribute: t => (t === 'data-' + ten ? gt : null), hasAttribute: t => t === 'data-' + ten };
  return { target: { closest: () => nut }, stopPropagation() {} };
}

process.on('unhandledRejection', function (e) { NO_NEN.push(String(e && e.message)); });
const NO_NEN = [];
(async function () {
  const kq = {};
  const a = appMoi();
  const khoi0 = a.chay('ddKhoi'), nho = a.chay('ddNho');
  /* Phiếu giả có sẵn món đã đặt trong bộ nhớ riêng (không nằm trên phiếu). */
  const khoi = function (d, it) { const x = nho(d); Object.assign(x.dat, d.daDat || {}); delete d.daDat; return khoi0(d, it); };
  /* B: khối trên thẻ món của phiếu xin mua. */
  kq.dd = {
    khong_mua: khoi({ type: 'Material Transfer', daDat: { 'NL-1': [DON('PO-1', true, 4)] } }, { item_code: 'NL-1' }),
    khong_co: khoi({ type: 'Purchase', daDat: {} }, { item_code: 'NL-9' }),
    tre: (s => ({ nhac: s.indexOf('data-ddnhac="NL-1"') >= 0, tre: s.indexOf('Trễ hẹn rồi') >= 0, cau: s.indexOf('trễ 4 ngày') >= 0 }))(
      khoi({ type: 'Purchase', daDat: { 'NL-1': [DON('PO-1', true, 4)] } }, { item_code: 'NL-1' })),
    dung_hen: (s => ({ tre: s.indexOf('Trễ hẹn rồi') >= 0, them: s.indexOf('Chỉ xin thêm nếu') >= 0 }))(
      khoi({ type: 'Purchase', daDat: { 'NL-2': [DON('PO-2', false)] } }, { item_code: 'NL-2' })),
    bon_don: (s => (s.match(/Đã đặt NCC giả/g) || []).length + '|' + (s.indexOf('và 1 đơn nữa') >= 0))(
      khoi({ type: 'Purchase', daDat: { 'NL-3': [1, 2, 3, 4].map(i => DON('PO-' + i, false)) } }, { item_code: 'NL-3' })),
    chen_ma: khoi({ type: 'Purchase', daDat: { 'NL-1': [Object.assign(DON('PO-1', true, 4), { cau: '<b>x</b>' })] } }, { item_code: 'NL-1' }).indexOf('<b>x</b>') >= 0
  };
  /* ddTai: đọc một lần mỗi món, không đọc lại món đã đọc; phiếu chuyển kho không đọc. */
  const d = { type: 'Purchase', items: [{ item_code: 'NL-1' }, { item_code: 'NL-2' }, { item_code: 'NL-5' }] };
  await a.chay('ddTai')(d); await nghi();
  await a.chay('ddTai')(d); await nghi();
  d.items.push({ item_code: 'NL-6' });
  await a.chay('ddTai')(d); await nghi();
  await a.chay('ddTai')({ type: 'Material Transfer', items: [{ item_code: 'NL-1' }] }); await nghi();
  kq.tai = { goi: a.goi.filter(x => x.m === 'don_mua_cho.mon_da_dat').map(x => JSON.parse(x.a.ma_hang)), co: Object.keys(nho(d).dat).sort(),
    tren_phieu: Object.keys(d).filter(k => /^(daDat|daDoc|__dd)$/.test(k)) };
  /* Codex #912: lưu nháp rồi mở lại (phiếu là đối tượng mới từ bản lưu) thì đọc lại máy chủ;
     Thu mua đã xử lý đơn NL-1 thì cảnh báo cũ không còn. */
  a.g.__nl1Xong = true;
  const moLai = JSON.parse(JSON.stringify(d));
  const truocMo = a.goi.filter(x => x.m === 'don_mua_cho.mon_da_dat').length;
  await a.chay('ddTai')(moLai); await nghi();
  kq.mo_lai = { goi_them: a.goi.filter(x => x.m === 'don_mua_cho.mon_da_dat').length - truocMo, co: Object.keys(nho(moLai).dat).sort(),
    khoi_nl1: khoi0(moLai, { item_code: 'NL-1' }) };
  a.g.__nl1Xong = false;
  /* Nút Nhắc Thu mua. */
  const nutNhac = { getAttribute: () => 'NL-1', disabled: false, textContent: '' };
  await a.chay('ddNhac')(nutNhac); await nghi();
  kq.nhac = { goi: a.goi.filter(x => x.m === 'don_mua_cho.nhac_thu_mua').map(x => x.a.ma_hang), tat: nutNhac.disabled, toast: a.chay('window.TOAST.slice(-1)[0]') };

  /* A: Gom mua. */
  const mon = { ma: 'NL-1', ten: 'Bột giả', dvt: 'Kg', xin: 5, mua: 5, ton: 0, cho_ve: 5, thue: 8, phieu: [], don_qua_hen: [DON('PO-1', true, 4)] };
  const sach = Object.assign({}, mon, { ma: 'NL-2', ten: 'Đường giả', don_qua_hen: [] });
  kq.chip = a.chay('gmChipMon')(mon, '2026-12-21', false).map(x => x.t + '/' + x.c).filter(x => /quá hẹn/.test(x));
  kq.loc = [a.chay('gmHopLoc')(mon, {}, 'cu', '2026-12-21'), a.chay('gmHopLoc')(sach, {}, 'cu', '2026-12-21')];
  a.chay('GM.sua = {};');
  const truoc = a.goi.length;
  await a.chay('gmChot')({ ncc: 'NCC-1', ten_ncc: 'NCC giả', so_phieu: 1, mon: [mon, sach] }); await nghi();
  kq.chot = { nhac: a.chay('window.XN.slice(-1)[0]').indexOf('Lưu ý: Bột giả còn đơn cũ quá hẹn chưa giao') >= 0,
    chot: a.goi.slice(truoc).map(x => x.m).indexOf('gom_mua.chot') >= 0 };
  /* Gõ 0 cho món có đơn cũ thì không nhắc trong hộp xác nhận. */
  a.chay('GM.sua = {"NL-1": 0}; window.__xn = false;');
  const t2 = a.chay('window.TOAST.length');
  await a.chay('gmChot')({ ncc: 'NCC-1', ten_ncc: 'NCC giả', so_phieu: 1, mon: [mon, sach] }); await nghi();
  kq.chot_0 = { toast: a.chay('window.TOAST.slice(' + t2 + ')'), nhac: a.chay('window.XN.slice(-1)[0]').indexOf('Lưu ý') >= 0 };
  a.chay('window.__xn = true;');
  /* Codex #912: nhiều đơn cũ thì hiện 2 đơn đầu, số đếm và nút Xem thêm; bấm thì bung đủ. */
  const bon = [1, 2, 3, 4].map(i => DON('PO-' + i, true, i));
  const dk = a.chay('dcKhoi');
  const gon = dk(bon, false, 'NL-1'), het = dk(bon, true, 'NL-1');
  kq.gon = { dau: /4 đơn cũ quá hẹn/.test(gon), nut: (gon.match(/data-dchuy=/g) || []).length, them: gon.indexOf('data-dcthem="NL-1"') >= 0 && /Xem thêm 2 đơn cũ/.test(gon),
    het: (het.match(/data-dchuy=/g) || []).length, het_them: het.indexOf('data-dcthem') >= 0, mot: dk([bon[0]], false, 'x').indexOf('data-dcthem') >= 0 };
  const khoiGm = a.chay('gmMon')(mon, 0);
  kq.gm_mon = { huy: khoiGm.indexOf('data-dchuy="PO-1"') >= 0, hen: khoiGm.indexOf('data-dchen="PO-1"') >= 0 };

  /* A: chi tiết đơn mua. */
  const dn = a.chay('dcDonNay');
  kq.don = {
    tre: (s => ({ cau: s.indexOf('Trễ hẹn 3 ngày') >= 0, huy: s.indexOf('data-dchuy="PO-7"') >= 0, hen: s.indexOf('data-dchen="PO-7"') >= 0 }))(
      dn({ name: 'PO-7', con_nhan: 2, docstatus: 1, nhom: 'tre_hen', tre_ngay: 3 })),
    dung_hen: dn({ name: 'PO-8', con_nhan: 2, docstatus: 1, nhom: 'cho_giao', tre_ngay: 0 }).indexOf('data-dchen="PO-8"') >= 0,
    dong: dn({ name: 'PO-9', con_nhan: 2, docstatus: 1, nhom: 'dong', tre_ngay: 5 }),
    nhap: dn({ name: 'PO-9', con_nhan: 2, docstatus: 0, nhom: 'nhap', tre_ngay: 5 }),
    du: dn({ name: 'PO-9', con_nhan: 0, docstatus: 1, nhom: 'da_nhan', tre_ngay: 5 }),
    dang_nhan: (s => ({ kho: s.indexOf('Kho đang nhận hàng') >= 0, tre: s.indexOf('Trễ hẹn') >= 0, do: s.indexOf('#fff1f0') >= 0 }))(
      dn({ name: 'PO-6', con_nhan: 2, docstatus: 1, nhom: 'tre_hen', tre_ngay: 4, dang_nhan: 1 }))
  };
  /* Bấm hai nút. */
  const bamNut = a.chay('dcBam');
  kq.bam_khac = await bamNut({ target: { closest: () => null }, stopPropagation() {} });
  const t3 = a.goi.length;
  kq.hen = await bamNut(bam('dchen', 'PO-7'));
  a.chay('window.__ngay = null;');
  kq.hen_bo = await bamNut(bam('dchen', 'PO-7'));
  a.chay('window.__tl = "   ";');
  kq.huy_trong = await bamNut(bam('dchuy', 'PO-7'));
  const hoiThat = a.chay('dcHoiMuaLai');
  a.chay('window.__lai = null; dcHoiMuaLai = function () { return Promise.resolve(window.__lai); }; window.__tl = "NCC báo hết hàng";');
  kq.huy_khong_xn = await bamNut(bam('dchuy', 'PO-7'));
  a.chay('window.__lai = 0;');
  kq.huy = await bamNut(bam('dchuy', 'PO-7'));
  a.chay('window.__lai = 1;');
  await bamNut(bam('dchuy', 'PO-7'));
  kq.toast_lai = a.chay('window.TOAST.slice(-1)[0]');
  kq.hoi_lai = [];
  for (const t of ['data-dckhong', 'data-dcmua', 'data-n', null]) {
    let ov = null; const than = a.g.document.body, goc = than.appendChild;
    than.appendChild = x => { ov = x; return goc.call(than, x); };
    const cho = hoiThat('PO-7'); than.appendChild = goc;
    ov.onclick({ target: { hasAttribute: () => false } });
    ov.onclick({ target: t ? { hasAttribute: x => x === t } : ov });
    kq.hoi_lai.push(await cho);
  }
  kq.goi_nut = a.goi.slice(t3).map(x => x.m + ':' + (x.a.don || '') + ':' + (x.a.ngay || x.a.ly_do || '') + ('mua_lai' in x.a ? ':' + x.a.mua_lai : ''));
  /* Gom mua: bấm Xem thêm đơn cũ thì nhớ món đã mở và vẽ lại thẻ bung đủ. */
  a.chay('GM.d = { so_phieu: 1, nhom: [{ ncc: "NCC-1", ten_ncc: "NCC giả", so_mon: 1, so_phieu: 1, mon: [] }] }; GM.sua = {}; coQuyenMua = function () { return true; };');
  a.chay('GM.d.nhom[0].mon.push(' + JSON.stringify(Object.assign({}, mon, { don_qua_hen: bon })) + ');');
  await a.chay('scrGomMua')(1); await nghi();
  const cuoiVe = () => a.chay('window.VE[window.VE.length - 1]') || '';
  const truocBam = (cuoiVe().match(/data-dchuy=/g) || []).length;
  const nutThem = { getAttribute: t => (t === 'data-dcthem' ? 'NL-1' : null), hasAttribute: t => t === 'data-dcthem' };
  await a.chay('window.BX').onclick({ target: { closest: q => (/dcthem/.test(q) ? nutThem : null) }, stopPropagation() {} }); await nghi();
  kq.gm_them = { truoc: truocBam, sau: (cuoiVe().match(/data-dchuy=/g) || []).length, nho: a.chay('GM.dcMo') };
  kq.no_nen = NO_NEN;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); process.exit(1); });
