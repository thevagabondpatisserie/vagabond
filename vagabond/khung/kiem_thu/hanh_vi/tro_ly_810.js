/* v810 (#774, anh Việt 14/12/2026): khung chat cho Sales biết trợ lý đang làm gì. Chạy THẬT htkVeDaiTin
 * và htkGoiYHtml của 97-hop-thu.js trên DOM giả (dom_gia.js), API giả, không mạng. Mỗi khoá in true khi đúng.
 *
 *   1. Dòng trạng thái trợ lý (m.tro_ly) hiện dưới tin cuối; không có thì không vẽ.
 *   2. Câu gợi ý ghi "Gửi kèm thẻ món" khi có; lý do chờ duyệt chỉ nằm ở dòng Trợ lý (v1335), điều phải tra nằm ở câu.
 *   3. Gợi ý cho Sales: khách đã nhắn mới (máy chủ không trả tóm tắt cũ) thì bong bóng nói đang đọc hay lý do,
 *      không còn tóm tắt của lượt cũ.
 *
 *   node tro_ly_810.js [đường 97-hop-thu.js]
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');
var doc = dg.taiLieuGia();
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' }, window: { innerWidth: 390, addEventListener: function () {} }, document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  money: function (n) { return String(n); }, anhMon: function () { return ''; }, toast: function () {}, vgbGo: function () {}, sheet: function () {},
  api: function () { return Promise.resolve({}); }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(src, ctx);

function moi() {
  doc.body.children.length = 0;
  var el = doc.createElement('div'); doc.body.appendChild(el);
  ['hk-dai', 'hk-tinw', 'hk-soan'].forEach(function (l) { var d = doc.createElement('div'); d.className = l; el.appendChild(d); });
  return el;
}

var kq = {};
var o = { con: function () { return true; }, khach: function () {} };
var m = { ht: { name: 'HT-1', kenh: 'zalo' }, cua_so: { mo: 1, chu: 'Còn 6 ngày' }, gui_bat: 1, cau_mau: [], giai_doan: [],
  tin: [{ name: 'T1', chieu: 'Vào', loai: 'Chữ', noi_dung: 'Anh muốn đặt bánh', luc: '2026-12-14 13:57:00', trang_thai: 'Đã nhận' }],
  du_thao: [{ name: 'D1', noi_dung: 'Dạ anh muốn nhận ngày nào ạ?', nhom_chu: ['Nhận đơn'], ly_do_cho: 'Khách đã nói món, ngày hoặc chốt đơn',
    mon_kem: ['Panettone Thử'], luc: '2026-12-14 13:58:00' }],
  tro_ly: 'Trợ lý: Chờ Sales duyệt (Khách đã nói món, ngày hoặc chốt đơn).',
  goi_y: { bat: 1, tom_tat: '', viec: [], dang_doc: 1, ly_do: '' } };
var el = moi(); el.hkM = m;
ctx.htkVeDaiTin(el, 'HT-1', o);
var tw = el.querySelector('.hk-tinw');
var tl = tw.querySelector('.hk-tl');
kq.dong_tro_ly = !!tl && tl.textContent.indexOf('Chờ Sales duyệt') >= 0;
kq.dong_tro_ly_truoc_cau_soan = tw.innerHTML.indexOf('hk-tl') < tw.innerHTML.indexOf('hk-goi');
var goi = tw.querySelector('.hk-goi').innerHTML;
kq.cho_duyet_vi = goi.indexOf('Khách đã nói món, ngày hoặc chốt đơn') < 0 && tl.textContent.indexOf('Khách đã nói món, ngày hoặc chốt đơn') >= 0;
kq.khong_dong_thua = !/Dựa trên|Câu này thế nào/.test(goi) && goi.indexOf('Gợi ý trả lời') >= 0;
m.du_thao[0].ly_do_cho = 'Cần tra: bánh Thử ngày 03/01 còn không';
ctx.htkVeDaiTin(el, 'HT-1', o);
kq.can_tra = el.querySelector('.hk-goi').innerHTML.indexOf('Cần tra: bánh Thử ngày 03/01 còn không') >= 0;
m.tin.push({ name: 'R1', chieu: 'Ra', loai: 'Chữ', noi_dung: 'Dạ vâng ạ', luc: '2026-12-14 13:59:00', trang_thai: 'Đã gửi', nguon: 'Trợ lý', ten_nguoi: 'Sales Thử' });
ctx.htkVeDaiTin(el, 'HT-1', o);
kq.ten_nguoi_gui_dung_dau = el.querySelector('.hk-tinw').innerHTML.indexOf('Sales Thử, dùng gợi ý') >= 0;
m.tin.pop();
kq.gui_kem_the = goi.indexOf('Gửi kèm thẻ món: Panettone Thử') >= 0;
kq.goi_y_dang_doc = tw.querySelector('.hk-gys') && tw.querySelector('.hk-gys').innerHTML.indexOf('Trợ lý đang đọc tin mới') >= 0;

m.tro_ly = ''; m.du_thao[0].ly_do_cho = ''; m.du_thao[0].mon_kem = [];
m.goi_y = { bat: 1, tom_tat: '', viec: [], dang_doc: 0, ly_do: 'Trợ lý chưa đọc được tin mới: hết lượt. Sales làm tay.' };
ctx.htkVeDaiTin(el, 'HT-1', o);
tw = el.querySelector('.hk-tinw');
kq.khong_dong_khi_rong = !tw.querySelector('.hk-tl');
goi = tw.querySelector('.hk-goi').innerHTML;
kq.khong_ly_do_khi_rong = goi.indexOf('Chờ duyệt vì') < 0 && goi.indexOf('Gửi kèm thẻ món') < 0;
kq.goi_y_ly_do = tw.querySelector('.hk-gys').innerHTML.indexOf('hết lượt. Sales làm tay.') >= 0;
kq.goi_y_tat = ctx.htkGoiYHtml({ bat: 0, ly_do: 'x', dang_doc: 1 }) === '';
kq.goi_y_co_tom_tat_giu_nut = ctx.htkGoiYHtml({ bat: 1, tom_tat: 'Khách hỏi vị', viec: [{ ma: 'gui_mon', chu: 'Gửi món A' }] }).indexOf('Gửi món A') >= 0;
console.log(JSON.stringify(kq));
