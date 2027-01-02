/* v743 (anh Việt 08/12/2026): màn Trợ lý trả lời khách, mục Kết nối kênh. Chạy THẬT
 * htkVeCaiDat của 97-hop-thu.js trên DOM giả (dom_gia.js), API giả, không mạng.
 *
 *   node hop_thu_ket_noi_743.js [đường 97-hop-thu.js]     in JSON kết quả
 */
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
    /* v1394: mục Cách nói với khách tự nạp khi màn vẽ; không thuộc mục Kết nối kênh. */
    if (m === 'vagabond.cach_noi.xem') return Promise.resolve({});
    goiApi.push([m, a]);
    if (hoan) return new Promise(function (ok) { hoan.ok = ok; });
    var tra = typeof traApi === 'function' ? traApi(m, a) : traApi;
    return tra instanceof Error ? Promise.reject(tra) : Promise.resolve(tra);
  }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(src, ctx);

function kn(sua) {
  return { sua: sua, bat: 1, don_ve_erp: 0, len_don_erp: 0,
    pancake: [['facebook', 'Facebook', 'fb'], ['instagram', 'Instagram', 'ig']].map(function (x) {
      return { kenh: x[0], ten: x[1], o_nguon: x[2] + '_nguon', o_trang: 'pc_' + x[2] + '_trang', o_ma: 'pc_' + x[2] + '_ma', nguon: 'Meta', trang: '', co_ma: 0, tt: {} };
    }), khoa: { meta_verify_token: 0, meta_app_secret: 0, wa_app_secret: 1, zalo_oa_khoa_webhook: 0 },
    kenh: [['facebook', 'Facebook', 'fb', 1, 1], ['instagram', 'Instagram', 'ig', 0, 0], ['zalo', 'Zalo', 'zl', 0, 0], ['whatsapp', 'WhatsApp', 'wa', 0, 0]].map(function (x) {
      return { ma: x[0], ten: x[1], o_nhan: x[2] + '_nhan', o_gui: x[2] + '_gui', nhan: x[3], gui: x[4] };
    }) };
}
function cd(sua) {
  return { duoc_sua: 1, bat: 1, tro_ly_bat: 0, che_do: 'a', che_do_ds: [{ ma: 'a', ten: 'Chế độ A', giai_thich: 'Giả' }, { ma: 'b', ten: 'Chế độ B', giai_thich: 'Giả' }],
    quan_trong: [], quan_trong_ds: [{ ma: 'gia', ten: 'Hỏi giá', giai_thich: 'Giả' }],
    kenh: [{ ma: 'facebook', ten: 'Facebook', nhan: 1, gui: 1 }, { ma: 'instagram', ten: 'Instagram', nhan: 0, gui: 0 }],
    tu_dong_kenh: [], gio_tu: '08:00', gio_den: '21:00', cau_hen: '', so_tay: '', co_khoa_meta: 0,
    cua_nhan_meta: '/api/method/x', ket_noi: kn(sua) };
}
function moi() {
  doc.body.children.length = 0;
  var v = doc.createElement('div');
  v.setAttribute('id', 'vgb');
  doc.body.appendChild(v);
  var el = doc.createElement('div');
  doc.body.appendChild(el);
  return el;
}
function soMo(el) { return el.querySelectorAll('[data-kn]').filter(function (b) { return b.getAttribute('disabled') === null; }).length; }
function nhanh() { return new Promise(function (ok) { setImmediate(ok); }); }

(async function () {
  var kq = {};
  var el = moi(), c = cd(1);
  ctx.htkVeCaiDat(el, c);
  kq.quan_tri = { cong_tac_mo: soMo(el), o_khoa: el.querySelectorAll('[data-knkhoa]').length, nut_luu: !!el.querySelector('[data-luukn]') };

  var el2 = moi();
  ctx.htkVeCaiDat(el2, cd(0));
  kq.chi_xem = { cong_tac_mo: soMo(el2), o_khoa: el2.querySelectorAll('[data-knkhoa]').length, nut_luu: !!el2.querySelector('[data-luukn]'),
    bao: el2.innerHTML.indexOf('Chỉ quản trị hệ thống bật kênh và khai khoá.') >= 0 };

  el = moi(); c = cd(1);
  ctx.htkVeCaiDat(el, c);
  el.querySelector('[data-knkhoa="meta_verify_token"]').value = 'khoa-dang-go';
  el.querySelector('[data-kn="ig_nhan"]').onclick();
  var ig = c.ket_noi.kenh[1];
  kq.bam_ig = { ig_nhan: ig.nhan, ig_gui: ig.gui, go_con: el.querySelector('[data-knkhoa="meta_verify_token"]').value };

  el.querySelector('[data-o="so_tay"]').value = 'Câu hẹn đang gõ';
  var r = kn(1); r.kenh[1].nhan = 1; r.khoa.meta_verify_token = 1;
  traApi = r;
  await el.querySelector('[data-luukn]').onclick();
  var a = goiApi[goiApi.length - 1];
  kq.goi = a[0] === 'vagabond.hop_thu_khach.luu_ket_noi' ? JSON.parse(a[1].du_lieu) : a;
  var nhan = el.querySelector('[data-knkhoa="meta_verify_token"]').parentNode.querySelector('label').innerHTML;
  kq.sau_luu = { chip: /Đã khai/.test(nhan) ? 'Đã khai' : 'khác', o_trong: el.querySelector('[data-knkhoa="meta_verify_token"]').value === '', toast: toasts[toasts.length - 1],
    so_tay: el.querySelector('[data-o="so_tay"]').value };

  /* Bấm lưu rồi rời màn trước khi máy chủ trả lời. */
  toasts = [];
  el = moi(); c = cd(1);
  ctx.htkVeCaiDat(el, c);
  hoan = {};
  var p = el.querySelector('[data-luukn]').onclick();
  var truoc = el.innerHTML;
  doc.body.children.length = 0; el.parentNode = null;
  /* Codex #680 vòng 3: mở lại màn trước khi lời trả về, màn mới không bị khoá. */
  var elMoi = moi();
  ctx.htkVeCaiDat(elMoi, cd(1));
  var moTruoc = soMo(elMoi);
  hoan.ok(kn(1)); await p; await nhanh();
  kq.tra_muon = { ve: el.innerHTML !== truoc, toast: toasts.length };
  kq.mo_lai_khi_dang_luu = { mo_truoc: moTruoc, mo_sau: soMo(elMoi), nut: elMoi.querySelector('[data-luukn]').textContent };
  hoan = null;

  toasts = [];
  el = moi(); c = cd(1);
  ctx.htkVeCaiDat(el, c);
  traApi = new Error('Chỉ quản trị hệ thống bật kênh và khai khoá được.');
  await el.querySelector('[data-luukn]').onclick();
  var nut = el.querySelector('[data-luukn]');
  kq.luu_loi = { toast: toasts[0], nut: [!!nut.disabled, nut.textContent], cong_tac_mo: soMo(el) };

  /* Codex #680 vòng 2: bấm Lưu kết nối, mạng chậm. Trong lúc chờ: công tắc, ô khoá, nút lưu
     khoá lại, kể cả khi màn vẽ lại vì nút khác (Bật trợ lý). Bấm công tắc không đổi gì.
     Lời trả về vẽ đúng trạng thái máy chủ, mở lại công tắc. */
  toasts = []; goiApi = [];
  el = moi(); c = cd(1);
  ctx.htkVeCaiDat(el, c);
  hoan = {};
  p = el.querySelector('[data-luukn]').onclick();
  var dang = { cong_tac_mo: soMo(el), o_khoa_khoa: el.querySelector('[data-knkhoa="meta_app_secret"]').getAttribute('disabled') !== null,
    nut: [el.querySelector('[data-luukn]').getAttribute('disabled') !== null, el.querySelector('[data-luukn]').textContent] };
  el.querySelector('[data-trolybat]').onclick();
  dang.sau_ve_lai_mo = soMo(el);
  el.querySelector('[data-kn="ig_nhan"]').onclick();
  dang.ig_sau_bam = c.ket_noi.kenh[1].nhan;
  await el.querySelector('[data-luukn]').onclick();
  el.querySelector('[data-o="so_tay"]').value = 'Gõ trong lúc chờ';
  dang.goi_luu = goiApi.filter(function (x) { return x[0] === 'vagabond.hop_thu_khach.luu_ket_noi'; }).length;
  var rr = kn(1); rr.kenh[1].nhan = 1;
  hoan.ok(rr); await p; await nhanh();
  hoan = null;
  dang.sau = { cong_tac_mo: soMo(el), ig_nhan: el.querySelector('[data-kn="ig_nhan"]').getAttribute('aria-checked'),
    tro_ly_bat: el.querySelector('[data-trolybat]').getAttribute('aria-checked'),
    so_tay: el.querySelector('[data-o="so_tay"]').value, toast: toasts[toasts.length - 1] };
  kq.dang_luu = dang;

  /* Bấm công tắc, gõ khoá rồi bấm Lưu cài đặt (nút dưới đáy): máy chủ trả trạng thái cũ
     của mục Kết nối kênh, màn phải giữ thay đổi chưa lưu và nhắc bấm Lưu kết nối. */
  function bamLuuCd(el) { return doc.getElementById('vgb').querySelector('[data-luucd]').onclick.call({}); }
  toasts = [];
  el = moi(); c = cd(1);
  ctx.htkVeCaiDat(el, c);
  el.querySelector('[data-kn="ig_gui"]').onclick();
  /* v1025 (anh Việt 24/12): Lưu cài đặt lưu luôn mục Kết nối kênh đang đổi. Máy chủ trả ig_gui đã bật. */
  function traHai(m) { if (/luu_ket_noi$/.test(m)) { var r = kn(1); r.kenh[1].gui = 1; return r; } return cd(1); }
  goiApi = [];
  traApi = traHai;
  await bamLuuCd(el);
  var gkn = goiApi.filter(function (x) { return /luu_ket_noi$/.test(x[0]); });
  kq.luu_cd_con_doi = { ig_gui: el.querySelector('[data-kn="ig_gui"]').getAttribute('aria-checked'), toast: toasts[toasts.length - 1],
    goi_kn: gkn.length, ig_gui_goi: gkn.length ? JSON.parse(gkn[0][1].du_lieu).ig_gui : null, thu_tu: goiApi.map(function (x) { return x[0].split('.').pop(); }) };

  toasts = [];
  el = moi(); c = cd(1);
  ctx.htkVeCaiDat(el, c);
  el.querySelector('[data-knkhoa="meta_app_secret"]').value = 'bi-mat-dang-go';
  goiApi = [];
  traApi = traHai;
  await bamLuuCd(el);
  gkn = goiApi.filter(function (x) { return /luu_ket_noi$/.test(x[0]); });
  kq.luu_cd_dang_go = { o_trong: el.querySelector('[data-knkhoa="meta_app_secret"]').value, toast: toasts[toasts.length - 1],
    khoa_goi: gkn.length ? JSON.parse(gkn[0][1].du_lieu).meta_app_secret : null };

  /* Lưu kết nối lỗi sau khi Lưu cài đặt đạt: báo lỗi, công tắc giữ trên màn để bấm lại. */
  toasts = [];
  el = moi(); c = cd(1);
  ctx.htkVeCaiDat(el, c);
  el.querySelector('[data-kn="ig_gui"]').onclick();
  traApi = function (m) { return /luu_ket_noi$/.test(m) ? new Error('Chỉ quản trị hệ thống bật kênh và khai khoá được.') : cd(1); };
  await bamLuuCd(el);
  kq.luu_cd_kn_loi = { ig_gui: el.querySelector('[data-kn="ig_gui"]').getAttribute('aria-checked'), toast: toasts[toasts.length - 1] };

  toasts = [];
  el = moi(); c = cd(1);
  ctx.htkVeCaiDat(el, c);
  traApi = cd(1);
  await bamLuuCd(el);
  kq.luu_cd_khong_doi = { toast: toasts[toasts.length - 1] };

  /* Codex #680 vòng 1: gõ khoá rồi bấm nút khác của màn (Bật trợ lý, chế độ, nhóm tin, tự gửi)
     thì màn vẽ lại; chữ khoá đang gõ phải còn. */
  var giu = {};
  [['trolybat', '[data-trolybat]'], ['chedo', '[data-chedo]'], ['quan_trong', '[data-qt]'], ['tu_dong', '[data-tudong]']].forEach(function (x) {
    el = moi(); c = cd(1);
    ctx.htkVeCaiDat(el, c);
    el.querySelector('[data-knkhoa="meta_app_secret"]').value = 'bi-mat-' + x[0];
    var n = el.querySelector(x[1]);
    if (!n) { giu[x[0]] = 'không có nút'; return; }
    n.onclick();
    giu[x[0]] = el.querySelector('[data-knkhoa="meta_app_secret"]').value;
  });
  kq.giu_khi_ve_lai = giu;

  /* v979: TikTok chỉ có đường Pancake, ô nguồn trống. */
  el = moi(); c = cd(1);
  c.ket_noi.pancake.push({ kenh: 'tiktok', ten: 'TikTok', o_nguon: '', o_trang: 'pc_tt_trang', o_ma: 'pc_tt_ma', nguon: 'Pancake', trang: '', co_ma: 0, tt: {} });
  c.ket_noi.kenh.splice(2, 0, { ma: 'tiktok', ten: 'TikTok', o_nhan: 'tt_nhan', o_gui: 'tt_gui', nhan: 0, gui: 0 });
  ctx.htkVeCaiDat(el, c);
  var ng = {};
  el.querySelectorAll('[data-knnguon]').forEach(function (b) { ng[b.dataset.knnguon] = 1; });
  el.querySelector('[data-kntrang="pc_tt_trang"]').value = 'ttm_giaGIA01';
  el.querySelector('[data-knkhoa="pc_tt_ma"]').value = 'ma-gia';
  el.querySelector('[data-kn="tt_nhan"]').onclick();
  traApi = kn(1);
  await el.querySelector('[data-luukn]').onclick();
  var g = JSON.parse(goiApi[goiApi.length - 1][1].du_lieu);
  kq.tiktok = { nguon: Object.keys(ng).sort(), nguon_goi: Object.keys(g).filter(function (k) { return /tt_nguon/.test(k); }), trang: g.pc_tt_trang, ma: g.pc_tt_ma, nhan: g.tt_nhan, la: '' in g };
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
