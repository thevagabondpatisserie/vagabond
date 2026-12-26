/* v757 (anh Việt 09/12/2026): mục Tin tự động gửi khách trên màn Trợ lý trả lời khách, sheet Sửa chữ,
 * hai chip mới ở ô soạn của hội thoại (Mời đánh giá Google, Gọi khách anh/chị). Chạy THẬT
 * htkVeCaiDat và htkVeSoan của 97-hop-thu.js trên DOM giả (dom_gia.js), API giả, không mạng.
 *
 *   node tin_tu_dong_757.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

var doc = dg.taiLieuGia();
var goiApi = [], toasts = [], sheets = [], hoanXem = [];
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} },
  document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function (m) { toasts.push(m); },
  vgbGo: function () {},
  sheet: function (tieuDe, ds, cur, chon) { sheets.push({ tieu_de: tieuDe, ds: ds, cur: cur, chon: chon }); },
  api: function (m, a) {
    if (m === 'vagabond.so_dia_chi.tien_do') return Promise.resolve({});
    goiApi.push([m, a]);
    if (m === 'vagabond.tin_tu_dong.xem_thu') {
      return new Promise(function (ok) { hoanXem.push({ ok: ok, a: a }); });
    }
    if (m === 'vagabond.tin_tu_dong.luu_xung_ho') return Promise.resolve({ xung_chon: a.xung, xung: a.xung ? a.xung.toLowerCase() : 'anh/chị' });
    if (m === 'vagabond.hop_thu_khach.mo') return Promise.resolve(ctx.__mo);
    return Promise.resolve({});
  }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(src, ctx);

function tin(ma, ten, kieu, bat, chu, o) {
  return { ma: ma, ten: ten, khi_nao: 'Khi ' + ten, kieu: kieu, bat: bat, chu: chu, chu_mac_dinh: chu, da_sua: 0, o: o, bat_buoc: [] };
}
function cd() {
  return { duoc_sua: 1, bat: 1, tro_ly_bat: 0, che_do: 'a', che_do_ds: [{ ma: 'a', ten: 'Chế độ A', giai_thich: 'Giả' }],
    quan_trong: [], quan_trong_ds: [], kenh: [{ ma: 'facebook', ten: 'Facebook', nhan: 1, gui: 1 }],
    tu_dong_kenh: [], gio_tu: '08:00', gio_den: '21:00', so_tay: '', co_khoa_meta: 0, cua_nhan_meta: '/api/method/x',
    tin_tu_dong: [
      tin('hen', 'Câu hẹn ngoài giờ', 'tu_dong', 1, 'Dạ tiệm đã nhận tin của [anh/chị].', ['[anh/chị]']),
      tin('qr', 'Gửi mã QR chuyển khoản', 'sales', null, 'Dạ tiệm gửi [anh/chị] mã QR: [Link QR]', ['[anh/chị]', '[Mã đơn]', '[Số tiền]', '[Link QR]']),
      tin('xac_nhan', 'Xác nhận đơn', 'tu_dong', 0, 'Dạ tiệm xác nhận đơn [Mã đơn].', ['[anh/chị]', '[Mã đơn]']),
      tin('danh_gia', 'Mời đánh giá Google', 'sales', null, 'Mời [anh/chị] đánh giá: [Link đánh giá]', ['[anh/chị]', '[Link đánh giá]'])
    ],
    link_danh_gia: [{ ma: 'Q1', ten: 'Cửa hàng Một', url: '' }, { ma: 'Q3', ten: 'Cửa hàng Ba', url: 'https://g.page/r/cu/review' }] };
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
function nhanh() { return new Promise(function (ok) { setImmediate(ok); }); }
function sheetMo() { var s = doc.body.querySelectorAll('.sh'); return s.length ? s[s.length - 1] : null; }

(async function () {
  var kq = {};
  /* 1. Vẽ mục: bốn tin, công tắc cho tin máy tự gửi, "Sales bấm" cho tin Sales gửi, không còn ô Câu hẹn riêng. */
  var el = moi(), c = cd();
  ctx.htkVeCaiDat(el, c);
  kq.ve = { so_tin: el.querySelectorAll('.hk-td').length, cong_tac: el.querySelectorAll('[data-tdbat]').map(function (b) { return b.dataset.tdbat; }),
    sales_bam: (el.innerHTML.match(/Sales bấm/g) || []).length, nut_sua: el.querySelectorAll('[data-tdsua]').length,
    o_hen_cu: !!el.querySelector('[data-o="cau_hen"]') };

  /* 2. Bấm công tắc Xác nhận đơn: đổi đúng tin, chữ Sổ tay đang gõ không mất khi vẽ lại. */
  el.querySelector('[data-o="so_tay"]').value = 'Sổ tay đang gõ';
  el.querySelector('[data-tdbat="xac_nhan"]').onclick();
  kq.bam_cong_tac = { xac_nhan: c.tin_tu_dong[2].bat, hen: c.tin_tu_dong[0].bat, so_tay: el.querySelector('[data-o="so_tay"]').value,
    aria: el.querySelector('[data-tdbat="xac_nhan"]').getAttribute('aria-checked') };

  /* 3. Sửa chữ tin QR: điền thử gọi máy chủ; gõ hai lần, lời trả của lần trước tới SAU không đè lần sau;
     bấm chip chèn ô; Xong thì chữ mới vào cài đặt, có chip Đã sửa, nhắc bấm Lưu cài đặt. */
  goiApi = []; toasts = []; hoanXem = [];
  el.querySelector('[data-tdsua="qr"]').onclick();
  var s = sheetMo();
  var ta = s.querySelector('[data-tdchu]');
  ta.value = 'Lần một [Link QR]'; ta.oninput();
  var x1 = hoanXem.length;
  ta.value = 'Lần hai [Link QR]';
  s.querySelectorAll('[data-tdo]').filter(function (b) { return b.dataset.tdo === '[Mã đơn]'; })[0].onclick();
  var x2 = hoanXem[hoanXem.length - 1];
  x2.ok({ chu: 'Điền thử lần hai', loi: [] }); await nhanh();
  hoanXem[0].ok({ chu: 'Điền thử MỞ SHEET', loi: [] }); await nhanh();
  kq.sua_chu = { goi_ma: goiApi.filter(function (g) { return g[0] === 'vagabond.tin_tu_dong.xem_thu'; }).map(function (g) { return g[1].ma; })[0],
    chen: ta.value, xem: s.querySelector('[data-tdxem]').textContent, lan_xem: x1 };
  s.querySelector('[data-tdxong]').onclick();
  kq.sau_xong = { chu: c.tin_tu_dong[1].chu, da_sua: c.tin_tu_dong[1].da_sua, con_sheet: !!sheetMo(), toast: toasts[toasts.length - 1],
    chip: el.innerHTML.indexOf('Đã sửa') >= 0 };

  /* 4. Mời đánh giá: sửa link cửa hàng trong sheet; Lưu cài đặt gửi tin (tin Sales không có bat) và link. */
  el.querySelector('[data-tdsua="danh_gia"]').onclick();
  s = sheetMo();
  var lk = s.querySelectorAll('[data-tdlk]');
  lk[0].value = 'https://g.page/r/mot/review';
  s.querySelector('[data-tdxong]').onclick();
  goiApi = [];
  await doc.getElementById('vgb').querySelector('[data-luucd]').onclick.call({});
  var g = goiApi.filter(function (x) { return x[0] === 'vagabond.hop_thu_khach.luu_cai_dat'; })[0];
  var goi = g ? JSON.parse(g[1].du_lieu) : {};
  kq.luu = { tin: goi.tin_tu_dong, link: goi.link_danh_gia, co_cau_hen: 'cau_hen' in goi, so_tay: goi.so_tay };

  /* 5. Ô soạn (v1060, máy cầm tay): năm nút một hàng; Mời đánh giá, Gọi khách nằm ở Việc khác, bị khoá thì báo lý do, không gọi máy
     chủ; khách vừa khen thì nút mời tự hiện, chọn cửa hàng rồi gửi với khoá gửi; đổi cách gọi thấy ngay ở Việc khác. */
  var m = { ht: { name: 'HT-1', kenh: 'facebook', sdt: '' }, cua_so: { mo: 1, mien_phi: 1 }, gui_bat: 1, cau_mau: [],
    tin: [], du_thao: [], giai_doan: [], xung: 'chị', xung_chon: '', danh_gia: { duoc: 0, ly_do: 'Khách có tin khiếu nại.', goi_y: 0, cua_hang: [], mac_dinh: '' } };
  var e2 = moi();
  ['hk-dai', 'hk-tinw'].forEach(function (l) { var d = doc.createElement('div'); d.className = l; e2.appendChild(d); });
  var so = doc.createElement('div'); so.className = 'hk-soan'; e2.appendChild(so);
  e2.hkM = m; e2.hkHt = 'HT-1';
  var o = { con: function () { return true; }, khach: function () {} };
  ctx.htkVeSoan(e2, 'HT-1', o);
  var chip = so.querySelectorAll('[data-v]');
  goiApi = []; toasts = []; sheets = [];
  function viecKhac() { ctx.htkViecKhac(e2, 'HT-1', o); return sheets.pop(); }
  function viec(s, ma) { return s.ds.filter(function (x) { return x.value === ma; })[0]; }
  var vk = viecKhac();
  await vk.chon(viec(vk, 'dg'));
  kq.soan = { so_chip: chip.length, goi: viec(vk, 'xung').label, phu: viec(vk, 'dg').phu, khoa_bao: toasts[0], goi_api: goiApi.length, sheet: sheets.length };
  m.danh_gia = { duoc: 1, ly_do: '', goi_y: 1, cua_hang: [{ ma: 'Q3', ten: 'Cửa hàng Ba' }], mac_dinh: 'Q3' };
  ctx.__mo = m;
  ctx.htkVeSoan(e2, 'HT-1', o);
  var nutDg = so.querySelector('[data-v="dg"]');
  kq.goi_y = { lop: nutDg.className, chu: nutDg.textContent };
  nutDg.onclick();
  var sh = sheets[sheets.length - 1];
  await sh.chon(sh.ds[0]); await nhanh();
  var gm = goiApi.filter(function (x) { return x[0] === 'vagabond.tin_tu_dong.moi_danh_gia'; })[0];
  kq.moi = { cua_hang: gm && gm[1].cua_hang, co_khoa: !!(gm && gm[1].khoa_gui), mac_dinh: sh.cur, toast: toasts[toasts.length - 1] };
  vk = viecKhac(); await vk.chon(viec(vk, 'xung'));
  sh = sheets[sheets.length - 1];
  await sh.chon(sh.ds[0]); await nhanh();
  kq.xung = { ds: sh.ds.map(function (x) { return x.label; }), chip: viec(viecKhac(), 'xung').label, toast: toasts[toasts.length - 1] };
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
