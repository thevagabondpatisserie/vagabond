/* v958: màn Giảm giá Food App (đề xuất, lập đợt, giám đốc duyệt, chờ cài, kết quả, danh sách đợt), chụp bằng ĐÚNG
 * app_bep.js với máy chủ giả. Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_958_giam_gia.cjs --che-do bat --khung 390x844 --ra /tmp/anh958
 */
'use strict';
function ngay(cong) { var d = new Date(); d.setDate(d.getDate() + cong); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
var P = 'vagabond.giam_gia_app.';
function muc(m, gia, lai, them, tuan) { return { muc: m, gia: gia, lai: lai, them: them, tuan: tuan }; }
var BANG = [muc(5, 95000, 36500, 10, 8), muc(10, 90000, 33000, 22, 9), muc(15, 85000, 29500, 36, 10), muc(20, 80000, 26000, 54, 11)];
function mon(ma, ten, nhom, m, ly, them) { return Object.assign({ item: ma, ten: ten, anh: '', ban: 28, ban_du: 28, ton: 12, co_kho: 1, so_ngay: 27, du: 1, nhom: nhom, muc: m, ly_do: ly, bang: BANG, gia: 100000, tra: 100000, lai_nay: 40000, dang_giam: 0, tuan: 7 }, them || {}); }
var MON = [mon('GIA-1', 'Bánh kem Mẫu Một', 'giam', 10, 'Bán chậm, thuộc nhóm thấp nhất của cửa hàng.'), mon('GIA-2', 'Hộp bánh Mẫu Hai có tên khá dài để thử xuống dòng', 'giam', 15, 'Tồn đủ bán khoảng 6 ngày, nhiều hơn mức 3 ngày.', { dot: { ma: 'GGA-GIA-1', tt: 'Chờ giám đốc duyệt', muc: 15 } }),
  mon('GIA-3', 'Croissant Mẫu Ba', 'combo', 0, 'Bán được nhưng lãi mỏng. Ghép với món lãi cao.', { bang: [] }), mon('GIA-4', 'Trà Mẫu Bốn', 'giu', 0, 'Bán đều. Giảm lúc này chỉ mất lãi.', { co_kho: 0, ton: null }), mon('GIA-5', 'Mứt Mẫu Năm', 'chua', 0, 'Chưa đủ giá vốn thật để tính lãi.', { du: 0, bang: [], gia: undefined })];
function dot(tt, them, q) {
  return Object.assign({ name: 'GGA-GIA-1', kenh: 'GrabFood', merchant: '5-GIA', ten_cua_hang: 'Cửa hàng Mẫu', item: 'GIA-1', ten_mon: 'Bánh kem Mẫu Một', anh: '', ghi_chu: 'Đặt kèm đơn từ 150.000 đ', ly_do_tra: '', ly_do_huy: '', muc: 10, tu_ngay: ngay(1), den_ngay: ngay(5), so_ngay: 5, trang_thai: tt,
    so: Object.assign({ gia_nay: 100000, lai_nay: 40000, ban: 28, so_ngay_doc: 27, ban_ngay: 1.04 }, BANG[1]), ban_luu: 2, ten_lap: 'Marketing Mẫu', ten_duyet: '', quyen: Object.assign({ duyet: 0, tra: 0, sua: 0, cai: 0, huy: 0, dung: 0 }, q), ket_qua: null, nay: MON[0],
    nhat_ky: [{ luc: ngay(0) + ' 09:10:00', nguoi: 'Marketing Mẫu', chu: 'Gửi giám đốc duyệt giảm 10%' }] }, them || {});
}
var KD = require('./du_lieu_thu.cjs').tra('/api/method/vagabond.nhan_su.khoi_dong', {}, 'quan-tri');
KD.message.brief = 1; KD.message.ke_hoach_mkt = 1; KD.message.tim_si = 1;
function sach(d) {
  var r = { 'vagabond.nhan_su.khoi_dong': KD };
  r[P + 'de_xuat'] = { message: { merchant: '5-GIA', kenh: 'GrabFood', kenh_ds: ['GrabFood', 'ShopeeFood'], lap: 1, gd: 1, cua_hang: [{ ma: '5-GIA', ten: 'Cửa hàng Mẫu' }, { ma: '5-GIB', ten: 'Bếp giao hàng Mẫu' }], so_ngay: 27, so_don: 1240, so_don_du: 1102, den: ngay(-1), tran: 20, san: 20, cho_duyet: 1, cho_cai: 1, mon: MON } };
  r[P + 'danh_sach'] = { message: { ds: [['GGA-GIA-1', 'Bánh kem Mẫu Một', 'Chờ giám đốc duyệt', 10, 1, 5], ['GGA-GIA-2', 'Hộp bánh Mẫu Hai', 'Chờ cài trên sàn', 15, 0, 2], ['GGA-GIA-3', 'Croissant Mẫu Ba', 'Đã cài', 5, -2, 2], ['GGA-GIA-4', 'Trà Mẫu Bốn', 'Đã kết thúc', 10, -12, -6]].map(function (x) {
    return { name: x[0], kenh: 'GrabFood', ten_cua_hang: 'Cửa hàng Mẫu', ten_mon: x[1], anh: '', muc: x[3], tu_ngay: ngay(x[4]), den_ngay: ngay(x[5]), trang_thai: x[2], lai: 33000, them: 22, ten_lap: 'Marketing Mẫu' }; }),
    dem_tt: { tat_ca: 4, 'Chờ giám đốc duyệt': 1, 'Chờ cài trên sàn': 1, 'Đã cài': 1, 'Đã kết thúc': 1 }, dem_kenh: { tat_ca: 4, GrabFood: 4 }, trang: 1, con_nua: 0 } };
  r[P + 'chi_tiet'] = { message: d || dot('Chờ giám đốc duyệt', {}, { duyet: 1, tra: 1, sua: 1, huy: 1 }) };
  return r;
}
async function dx(t) { await t.click('.gt[data-nhom="KHG"]'); await t.waitForSelector('[data-go="GIAMGIA"]'); await t.click('[data-go="GIAMGIA"]'); await t.waitForSelector('[data-ggalap]'); await t.waitForTimeout(400); }
async function cac(t) { await dx(t); await t.click('[data-ggatab="dot"]'); await t.waitForSelector('.brf-d[data-ggaxem]'); await t.waitForTimeout(400); }
async function xem(t) { await cac(t); await t.click('[data-ggaxem="GGA-GIA-1"]'); await t.waitForSelector('.kmk-2, .brf-r'); await t.waitForTimeout(400); }
module.exports = [
  { ten: 'v958-0-de-xuat', cho: '.gwrap', du_lieu: sach(), mo: dx },
  { ten: 'v958-1-lap', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await dx(t); await t.click('[data-ggalap="GIA-1"]'); await t.waitForSelector('#ggaGui'); await t.waitForTimeout(400); } },
  { ten: 'v958-2-duyet', cho: '.gwrap', du_lieu: sach(), mo: xem },
  { ten: 'v958-3-cai', cho: '.gwrap', du_lieu: sach(dot('Chờ cài trên sàn', { ten_duyet: 'Giám đốc Mẫu' }, { cai: 1, huy: 1 })), mo: xem },
  { ten: 'v958-4-ket-qua', cho: '.gwrap', du_lieu: sach(dot('Đã cài', { ten_duyet: 'Giám đốc Mẫu', tu_ngay: ngay(-3), den_ngay: ngay(1), ket_qua: { ban: 9, thuong: 3.1, lai: 297000, lai_thuong: 124000, hon: 173000, so_ngay: 3, tong_ngay: 5 } }, { dung: 1 })), mo: xem },
  { ten: 'v958-5-cac-dot', cho: '.gwrap', du_lieu: sach(), mo: cac }
];
