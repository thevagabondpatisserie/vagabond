/* v729 Codex #671: chạy THẬT các hàm của 97-hop-thu.js trong node (không DOM thật, không mạng).
 *   1. Màn máy tính dùng lại một khung cho nhiều hội thoại: bộ hẹn 15 giây và lời trả muộn của
 *      hội thoại cũ không được vẽ đè hội thoại đang mở (htkHen, htkNapHt, htkNapLai).
 *   2. Nháp thẻ Tạo đơn: rời thẻ (đổi thẻ, đổi hội thoại) thì lưu ngay trước khi nạp lại, kể cả khi
 *      khung đã rời trang; hai lần lưu chồng nhau thì lần sau dùng mã nháp của lần trước.
 *   3. (vòng 3) Đang chờ lưu nháp của A mà Sales chọn B hoặc bấm thẻ khác: lượt cũ không vẽ đè cột khách.
 *   4. (vòng 4) Mở lại thẻ Tạo đơn khi lượt lưu còn chạy thì chờ lưu xong mới đọc nháp; xem tin cũ hơn
 *      không bị bỏ khi bộ hẹn vừa thay dữ liệu, và bộ hẹn không làm mất tin cũ đã tải.
 *
 *   node hop_thu_luot_729.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

function cat(ten) {
  var m = new RegExp('\\n(async )?function ' + ten + '\\(').exec(src);
  /* Mã cũ chưa có hàm: hàm rỗng để ca đỏ ở phép so, không ném lỗi. */
  if (!m) return 'function ' + ten + '() { return Promise.resolve(null); }\n';
  return src.slice(m.index + 1, src.indexOf('\n}\n', m.index) + 3);
}
function khoiNhap() {
  var i = src.indexOf('\nvar HTK_NHAP');
  if (i < 0) return 'var HTK_NHAP = null;\n';
  return src.slice(i + 1, src.indexOf('\n}\n', i) + 3);
}

var hen = [];
var goi = [];
var traLoi = {};      /* ht -> dữ liệu mo */
var cho = [];         /* lời gọi api đang treo (để trả muộn) */
var treo = false;
var ghiXong = false;   /* ghi cả lúc lời gọi treo được trả (để so thứ tự) */

function el(ten) {
  return { ten: ten, isConnected: true, innerHTML: '', hkM: null, addEventListener: function () {},
    querySelector: function () { return { onclick: null, isConnected: true }; }, querySelectorAll: function () { return []; } };
}
var ctx = {
  console: console, Promise: Promise, JSON: JSON,
  setTimeout: function (f, ms) { hen.push({ f: f, ms: ms }); return hen.length; },
  clearTimeout: function (i) { if (hen[i - 1]) hen[i - 1].f = null; },
  document: { hidden: false, querySelector: function () { return null; }, addEventListener: function () {} },
  window: { addEventListener: function () {} },
  HTK_M: 'm.', HTK_D: 'd.', HTK_XONG: {}, HTK_TAY: null, HTK_NHIP: { ds: [] }, htkNhipChay: function () {}, /* nhịp 3 giây có ca riêng ở thu_toc_do_chat_1082 */
  api: function (ten, a) {
    goi.push([ten, JSON.parse(JSON.stringify(a || {}))]);
    var kq = ten === 'm.mo' ? traLoi[a.ht] : ten === 'd.luu_nhap' ? { ma: a.ma || 'DHT-1', thieu: [] } : {};
    if (treo) return new Promise(function (ok) { cho.push(function () { if (ghiXong) goi.push(['xong:' + ten]); ok(kq); }); });
    return Promise.resolve(kq);
  },
  toast: function () {}, h: function (x) { return String(x); }, htkLoi: function (e) { return String(e); },
  htkRong: function () { return true; }, htkVeDaiTin: function (e) { (e.ve = e.ve || []).push(e.hkM.ht.name); },
  htkVeSoan: function () {}, htkXuongDay: function () {}, htkODay: function () { return true; }, htkIc: function () { return ''; },
  htkThongTin: function (kb, ht) { goi.push(['thong_tin', ht]); return Promise.resolve(); },
  htkTaoDon: function (kb, ht) { goi.push(['tao_don', ht]); return Promise.resolve(); }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(khoiNhap() + ['htkHen', 'htkNhom', 'htkNhomKhoa', 'htkXong', 'htkMocKhach', 'htkTheoKhach', 'htkMoc', 'htkMocCu', 'htkVeCho', 'htkGoiFormDau', 'htkGoiFormMoi', 'htkNgheDoc', 'htkDocNgay', 'htkNapHt', 'htkNapLai', 'htkLuuNhap', 'htkVeKhach', 'htkTaiCu', 'htkGiuCu', 'htkOThieu'].map(cat).join('\n') +
  '\nthis.htkHen = htkHen; this.htkNapHt = htkNapHt; this.htkNapLai = htkNapLai; this.htkLuuNhap = htkLuuNhap; this.htkVeKhach = htkVeKhach; this.htkTaiCu = htkTaiCu;' +
  '\nthis.datNhap = function (x) { HTK_NHAP = x; }; this.docNhap = function () { return HTK_NHAP; };', ctx);

function mo(ten) { return { ht: { name: ten, ten_hien: ten }, tin: [{ name: ten + '-t1', trang_thai: 'Đã nhận' }], du_thao: [], cua_so: { mo: 1 }, gui_bat: 1 }; }
traLoi.A = mo('A'); traLoi.B = mo('B');
async function xa() { for (var i = 0; i < 5; i++) await new Promise(function (r) { setImmediate(r); }); }
async function chayHen() {
  var ds = hen.splice(0);
  for (var i = 0; i < ds.length; i++) if (ds[i].f) { ds[i].f(); await xa(); }
}

(async function () {
  var kq = {};
  /* 1a. Mở A rồi chuyển sang B trên cùng khung: chạy bộ hẹn, khung phải giữ B. */
  var c2 = el('c2'), chon = 'A';
  var oA = { con: function () { return chon === 'A'; } };
  await ctx.htkNapHt(c2, 'A', oA); await xa();
  chon = 'B';
  var oB = { con: function () { return chon === 'B'; } };
  await ctx.htkNapHt(c2, 'B', oB); await xa();
  traLoi.A = mo('A'); traLoi.A.tin.push({ name: 'A-t2', trang_thai: 'Đã nhận' });
  traLoi.B = mo('B'); traLoi.B.tin.push({ name: 'B-t2', trang_thai: 'Đã nhận' });
  c2.ve = [];
  await chayHen(); await chayHen();
  kq.ve_sau_khi_chuyen = c2.ve.slice();
  kq.khung_giu_hoi_thoai_moi = c2.hkM.ht.name;
  /* 1b. A -> B -> A: chỉ còn MỘT vòng hỏi lại cho mỗi nhịp. */
  chon = 'A'; await ctx.htkNapHt(c2, 'A', oA); await xa();
  goi = [];
  await chayHen();
  kq.so_lan_hoi_mot_nhip = goi.filter(function (g) { return g[0] === 'm.mo'; }).length;
  /* 1b2. Đang hỏi lại A thì chuyển sang B: lời trả của lượt hỏi A tới sau không vẽ. */
  chon = 'A'; await ctx.htkNapHt(c2, 'A', oA); await xa();
  hen.splice(0, hen.length - 1);
  treo = true;
  var nhip = hen.splice(0)[0]; nhip.f(); await xa();
  chon = 'B'; treo = false;
  await ctx.htkNapHt(c2, 'B', oB); await xa();
  c2.ve = [];
  cho.splice(0).forEach(function (f) { f(); }); await xa();
  kq.ve_khi_dang_hoi = c2.ve.slice();
  /* 1c. Lời trả muộn của htkNapLai(A) tới khi khung đã sang B: không ghi đè. */
  treo = true;
  var p = ctx.htkNapLai(c2, 'A', oA);
  chon = 'B'; treo = false;
  await ctx.htkNapHt(c2, 'B', oB); await xa();
  cho.splice(0).forEach(function (f) { f(); });
  await p; await xa();
  kq.tra_muon_khong_de = c2.hkM.ht.name;

  /* 2a. Rời thẻ Tạo đơn khi khung đã rời trang: vẽ thẻ mới thì nháp đang chờ được lưu TRƯỚC. */
  goi = [];
  var S2 = { p: { ten: 'Chị Thử' }, ma: '' };
  ctx.datNhap({ ht: 'A', S2: S2 });
  await ctx.htkVeKhach(el('c3'), 'A', 0, {}); await xa();
  kq.thu_tu_khi_roi_the = goi.map(function (g) { return g[0]; });
  kq.con_nhap_cho = ctx.docNhap() ? 1 : 0;
  /* 2b. Hai lần lưu chồng nhau: lần sau chờ lần trước, dùng mã nháp vừa có. */
  goi = []; treo = true;
  var S3 = { p: { ten: 'Anh Thử' }, ma: '' };
  var l1 = ctx.htkLuuNhap('B', S3, 1), l2 = ctx.htkLuuNhap('B', S3, 1);
  await xa(); treo = false;
  cho.splice(0).forEach(function (f) { f(); });
  var k1 = await l1; await xa();
  cho.splice(0).forEach(function (f) { f(); });
  var k2 = await l2;
  kq.luu_noi_tiep_tam = { ket_qua: [k1, k2], ma_gui: goi.filter(function (g) { return g[0] === 'd.luu_nhap'; }).map(function (g) { return g[1].ma; }) };
  kq.luu_noi_tiep = kq.luu_noi_tiep_tam; delete kq.luu_noi_tiep_tam;

  /* 3a. Màn máy tính, cột khách dùng chung: rời thẻ Tạo đơn của A (nháp đang lưu, máy chủ trả
     chậm) rồi chọn B. Lưu của A xong sau khi B đã vẽ: cột khách vẫn là B. */
  var c3 = el('c3'), chonC = 'A';
  var conA = function () { return chonC === 'A'; }, conB = function () { return chonC === 'B'; };
  goi = []; treo = true;
  ctx.datNhap({ ht: 'A', S2: { p: { ten: 'Chị Thử' }, ma: '' } });
  var pA = ctx.htkVeKhach(c3, 'A', 0, { con: conA }); await xa();
  chonC = 'B'; treo = false;
  await ctx.htkVeKhach(c3, 'B', 0, { con: conB }); await xa();
  cho.splice(0).forEach(function (f) { f(); });
  await pA; await xa();
  kq.cot_khach_khi_doi_ht = goi.filter(function (g) { return g[0] !== 'd.luu_nhap'; });
  /* 3b. Cùng hội thoại A: bấm thẻ Tạo đơn (nháp đang lưu chậm) rồi bấm ngay thẻ Thông tin. */
  chonC = 'A'; goi = []; treo = true;
  ctx.datNhap({ ht: 'A', S2: { p: { ten: 'Chị Thử' }, ma: '' } });
  var p1 = ctx.htkVeKhach(c3, 'A', 1, { con: conA }); await xa();
  treo = false;
  /* Cùng hội thoại: lượt sau chờ lượt lưu đang chạy (vòng 4), nên trả lời lưu rồi mới chờ cả hai. */
  var p2 = ctx.htkVeKhach(c3, 'A', 0, { con: conA }); await xa();
  cho.splice(0).forEach(function (f) { f(); });
  await p1; await p2; await xa();
  kq.cot_khach_khi_doi_the = goi.filter(function (g) { return g[0] !== 'd.luu_nhap'; });
  /* 3c. Điện thoại: mỗi màn Khách một khung riêng. Chờ lưu nháp thì Sales bấm lùi (màn không còn
     hiệu lực): khung cũ không vẽ, không gọi tải thông tin. */
  var manCon = true; goi = []; treo = true;
  ctx.datNhap({ ht: 'A', S2: { p: { ten: 'Chị Thử' }, ma: '' } });
  var p3 = ctx.htkVeKhach(el('kh'), 'A', 0, { con: function () { return manCon; }, chan: 1 }); await xa();
  manCon = false; treo = false;
  cho.splice(0).forEach(function (f) { f(); });
  await p3; await xa();
  kq.man_da_roi = goi.filter(function (g) { return g[0] !== 'd.luu_nhap'; });

  /* 4a. Rời thẻ Tạo đơn (lượt lưu đang chạy, máy chủ trả chậm) rồi mở lại Tạo đơn ngay. */
  chonC = 'A'; goi = []; treo = true; ghiXong = true;
  ctx.datNhap({ ht: 'A', S2: { p: { ten: 'Chị Thử', ghi_chu: 'mới' }, ma: 'DHT-1' } });
  var q1 = ctx.htkVeKhach(c3, 'A', 0, { con: conA }); await xa();
  treo = false;
  var q2 = ctx.htkVeKhach(c3, 'A', 1, { con: conA }); await xa();
  cho.splice(0).forEach(function (f) { f(); });
  await q1; await q2; await xa(); ghiXong = false;
  kq.mo_lai_sau_luu = goi.map(function (g) { return g[0]; });

  /* 4b. Bấm xem tin cũ hơn; trong lúc chờ, bộ hẹn 15 giây thay dữ liệu (không có tin mới). */
  var c4 = el('c4'); traLoi.C = mo('C');
  await ctx.htkNapHt(c4, 'C', {}); await xa();
  /* Trang tin cũ trả trùng một tin đang có (cùng mốc giờ): không được hiện hai lần. */
  traLoi.C = { tin: [{ name: 'C-t0', trang_thai: 'Đã nhận' }, { name: 'C-t1', trang_thai: 'Đã nhận' }], con_cu: 0 };
  treo = true;
  var nut = { disabled: false };
  var pc = ctx.htkTaiCu(c4, 'C', {}, nut); await xa();
  c4.hkM = mo('C');
  treo = false;
  cho.splice(0).forEach(function (f) { f(); });
  await pc; await xa();
  kq.tai_cu = { tin: c4.hkM ? c4.hkM.tin.map(function (x) { return x.name; }) : [], nut_khoa: nut.disabled };
  /* 4c. Bộ hẹn sau đó trả 50 tin mới nhất (không có tin cũ): tin cũ đã tải vẫn còn, không vẽ lại. */
  traLoi.C = mo('C'); c4.ve = [];
  await chayHen();
  kq.hen_giu_cu = { tin: c4.hkM.tin.map(function (x) { return x.name; }), ve: c4.ve.length };
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
