/* v1406: khung chat của khách điền form quảng cáo và dòng kênh ở Kết nối kênh. Chạy THẬT 97-hop-thu.js trên DOM giả, API giả, không mạng. */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

var doc = dg.taiLieuGia();
var goiApi = [], toasts = [], traApi = null, hoan = null;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} },
  document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function (m) { toasts.push(m); },
  vgbGo: function () {},
  api: function (m, a) {
    /* v751: mục Sổ địa chỉ khách đọc tiến độ nhập khi màn vẽ; không thuộc mục Kết nối kênh. */
    if (m === 'vagabond.so_dia_chi.tien_do') return Promise.resolve({});
    goiApi.push([m, a]);
    if (hoan) return new Promise(function (ok) { hoan.ok = ok; });
    var tra = typeof traApi === 'function' ? traApi(m, a) : traApi;
    return tra instanceof Error ? Promise.reject(tra) : Promise.resolve(tra);
  }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(src, ctx);


function mo(x) {
  doc.body.children.length = 0;
  var el = doc.createElement('div'), soan = doc.createElement('div');
  soan.setAttribute('class', 'hk-soan'); el.appendChild(soan); doc.body.appendChild(el);
  el.hkM = { ht: Object.assign({ name: 'HT-1', kenh: 'form_qc', sdt: '0900000123', cho_tra_loi: 1, hua_nhan_lai: 0 }, x || {}), kenh_ds: [], cua_so: { mo: 1, mien_phi: 1 }, tin: [] };
  return el;
}
(async function () {
  var kq = {}, dem = { gui: 0, nap: 0, don: 0 }, o = { sauGui: function () { dem.gui++; }, khach: function () { dem.don++; } };
  ctx.htkNapLai = async function () { dem.nap++; };
  ctx.htkChonGioHen = async function () { return '2027-01-03 09:00:00'; };
  function ve(x) { var el = mo(x); ctx.htkVeSoan(el, 'HT-1', o); return el; }
  function co(el, q) { return !!el.querySelector(q); }
  var el = ve();
  kq.cho = { goi: el.querySelector('[data-goi1]').getAttribute('href'), zalo: el.querySelector('[data-nhanzl]').getAttribute('href'), nut: [co(el, '[data-dagoi]'), co(el, '[data-goilai]'), co(el, '[data-ldon]')], o_soan: co(el, 'textarea') };
  el = ve({ cho_tra_loi: 0 });
  kq.da = [co(el, '[data-goi1]'), co(el, '[data-dagoi]'), co(el, '[data-goilai]')];
  el = ve({ sdt: '' });
  kq.khong_so = [co(el, '[data-goi1]'), co(el, '[data-nhanzl]'), co(el, '[data-dagoi]')];
  el = ve(); traApi = { ok: 1 };
  await el.querySelector('[data-dagoi]').onclick();
  kq.da_goi = goiApi[goiApi.length - 1]; kq.sau = [dem.gui, dem.nap];
  el = ve(); traApi = new Error('hỏng');
  await el.querySelector('[data-dagoi]').onclick();
  kq.loi = [!!el.querySelector('[data-dagoi]').disabled, dem.nap];
  traApi = { ok: 1 };
  await el.querySelector('[data-goilai]').onclick();
  kq.lai = goiApi[goiApi.length - 1];
  el.querySelector('[data-ldon]').onclick(); kq.len_don = dem.don;
  /* Codex #1502: khung để mở, khách điền thêm form (tải ngầm) rồi người khác bấm Đã liên hệ (nhịp 15 giây). */
  ctx.htkVeDaiTin = ctx.htkXuongDay = ctx.htkVeCho = ctx.htkNgheDoc = function () {};
  ctx.htkTheoKhach = ctx.htkMocCu = function () { return false; }; ctx.htkODay = function () { return false; };
  var nhip = null; ctx.htkHen = function (e, ms, ham) { nhip = ham; };
  function goi(c, l) { return { ht: { name: 'HT-1', kenh: 'form_qc', sdt: '0900000123', cho_tra_loi: c, hua_nhan_lai: 0 }, kenh_ds: [], cua_so: { mo: 1, mien_phi: 1 }, tin: [], du_thao: [], l: l }; }
  el = mo({ cho_tra_loi: 0 }); traApi = goi(0);
  await ctx.htkNapHt(el, 'HT-1', o);
  var truoc = co(el, '[data-dagoi]');
  traApi = goi(1); await ctx.htkTaiNgam({ el: el, o: o }, 'HT-1', 0, 0);
  var ngam = co(el, '[data-dagoi]');
  traApi = goi(0); await nhip();
  var sau = co(el, '[data-dagoi]');
  traApi = goi(1); await nhip();
  kq.ve_lai = [truoc, ngam, sau, co(el, '[data-dagoi]')];
  var k = { ma: 'form_qc', ten: 'Form quảng cáo', o_nhan: 'fqc_nhan', o_gui: '', nhan: 1, gui: 0 }, kn = { bat: 1, kenh: [k], form_qc: { luc: '2027-01-02 09:00:00', ok: 0, chu: 'Thiếu quyền <b>' } };
  var ve2 = ctx.htkKnKenhHtml([k], kn, '');
  kq.cong_tac = (ve2.match(/data-kn="([^"]*)"/g) || []).map(function (s) { return s.slice(9, -1); });
  kq.goi_luu = ctx.htkKnCongTac(kn);
  kq.tt = [ve2.indexOf('Thiếu quyền &lt;b>') > 0, ve2.indexOf('Bị lỗi') > 0];
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
