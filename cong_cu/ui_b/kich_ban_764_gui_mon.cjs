/* v764 Gửi món dạng thẻ có ảnh của Chat tư vấn khách: chụp bằng ĐÚNG app_bep.js với máy chủ giả.
 * Dùng lại dữ liệu bịa của kich_ban_729_hop_thu.cjs, thêm lời trả mon_de_gui và một tin Thẻ món đã gửi.
 * Ảnh món là ảnh trong repo (web_order), không lấy dữ liệu từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_764_gui_mon.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh764
 */
'use strict';
var fs = require('fs');
var path = require('path');
var K729 = require('./kich_ban_729_hop_thu.cjs');

function sao(x) { return JSON.parse(JSON.stringify(x)); }
var DU = sao(K729[0].du_lieu);
var ANH = path.resolve(__dirname, '..', '..', 'vagabond', 'public', 'web_order', 'og-banh.jpg');
var MON = [
  { ma: 'M5', ten: 'Bánh Mì Sữa Thử', gia: 30000, anh: '/files/thu-mon-1.jpg', nhom: 'Bánh mì', mo_ta: 'Bánh mì sữa kiểu Nhật, ruột mềm xé từng thớ, nướng mỗi sáng.', link: 'https://vd.thu/mon/M5' },
  { ma: 'M8', ten: 'Croissant Thử', gia: 55000, anh: '/files/thu-mon-1.jpg', nhom: 'Viennoiserie', mo_ta: 'Vỏ giòn nhiều lớp, ruột tổ ong thơm bơ.', link: 'https://vd.thu/mon/M8' },
  { ma: 'M6', ten: 'Bánh Mặn Thử Có Tên Dài Hai Dòng', gia: 65000, anh: '', nhom: 'Viennoiserie', mo_ta: 'Vỏ ngàn lớp, xúc xích tươi, phô mai nướng.', link: 'https://vd.thu/banh' },
  { ma: 'M1', ten: 'Classic Panettone 680gr', gia: 780000, anh: '', nhom: 'Bánh Noel', mo_ta: '', link: 'https://vd.thu/banh' }];
DU['vagabond.hop_thu_don.mon_de_gui'] = { message: { ds: MON, tong: 24, tran: 10,
  nhom: [{ ma: 'Bánh mì', ten: 'Bánh mì', so: 8 }, { ma: 'Viennoiserie', ten: 'Viennoiserie', so: 6 }, { ma: 'Bánh Noel', ten: 'Bánh Noel', so: 5 }] } };
DU['vagabond.hop_thu_khach.mo'].message.xung = 'chị';
var DA_GUI = sao(DU);
var mo = DA_GUI['vagabond.hop_thu_khach.mo'].message;
mo.du_thao = [];
mo.tin = mo.tin.concat([
  { name: 'T-CK', chieu: 'Ra', loai: 'Chữ', noi_dung: 'Dạ tiệm gửi chị 2 món ạ. Chị bấm "Xem và đặt trên web" để đặt online, hoặc "Đặt qua tin nhắn" để tiệm lên đơn giúp chị nha.',
    luc: '2026-11-20 09:31:00', nguon: 'Sales', ten_nguoi: 'Sales ca sáng', trang_thai: 'Đã gửi', the_mon: [] },
  { name: 'T-THE', chieu: 'Ra', loai: 'Thẻ món', noi_dung: '[Thẻ món] Bánh Mì Sữa Thử · 30.000 đ; Croissant Thử · 55.000 đ', luc: '2026-11-20 09:31:00',
    nguon: 'Sales', ten_nguoi: 'Sales ca sáng', trang_thai: 'Đã gửi', the_mon: MON.slice(0, 2) },
  { name: 'T-DAT', chieu: 'Vào', loai: 'Chữ', noi_dung: 'Đặt qua tin nhắn: Bánh Mì Sữa Thử', luc: '2026-11-20 09:33:00', nguon: 'Khách', trang_thai: 'Đã nhận', the_mon: [] }]);

async function anhGia(t) {
  await t.route(/\/files\/thu-mon-/, function (r) { r.fulfill({ status: 200, contentType: 'image/jpeg', body: fs.readFileSync(ANH) }); });
}
async function moHoiThoai(t) {
  await anhGia(t);
  await t.fill('.vgbtim', 'chat tư vấn');
  await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function () {
    Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf('Chat tư vấn khách') >= 0; })[0].click();
  });
  await t.waitForSelector('.hk-d', { timeout: 10000 });
  await t.click('.hk-d'); await t.waitForSelector('.hk-soan [data-v="mon"]'); await t.waitForTimeout(400);
}
async function chon(t) {
  await moHoiThoai(t);
  await t.click('[data-v="mon"]'); await t.waitForSelector('.hk-gm .shi');
  await t.click('.hk-gm .shi[data-i="0"]'); await t.click('.hk-gm .shi[data-i="1"]');
  await t.waitForTimeout(500);
}

module.exports = [
  { ten: 'gui-mon-chon', cho: '.gwrap', du_lieu: DU, mo: chon },
  { ten: 'gui-mon-xem-truoc', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await chon(t); await t.click('[data-xem]'); await t.waitForSelector('.hk-bc .hk-the img'); await t.waitForTimeout(600);
  } },
  { ten: 'gui-mon-da-gui', cho: '.gwrap', du_lieu: DA_GUI, mo: async function (t) {
    await moHoiThoai(t);
    await t.evaluate(function () { var b = document.querySelector('.hk-bbt'); if (b) b.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(600);
  } }
];
