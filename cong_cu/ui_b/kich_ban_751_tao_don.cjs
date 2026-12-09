/* v751 thẻ Tạo đơn của Chat tư vấn khách: chụp bằng ĐÚNG app_bep.js với máy chủ giả.
 * Dùng lại dữ liệu bịa của kich_ban_729_hop_thu.cjs, thêm: nháp đơn còn thiếu ô, gợi ý Goong,
 * mục Sổ địa chỉ khách ở Cài đặt. Không lấy dữ liệu từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_751_tao_don.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh751
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_751_tao_don.cjs --che-do bat \
 *     --khung 1366x768 --man may-ba-cot-thieu --ra /tmp/anh751
 */
'use strict';
var K729 = require('./kich_ban_729_hop_thu.cjs');
var GOC = K729[0].du_lieu;

function sao(x) { return JSON.parse(JSON.stringify(x)); }
var DU = sao(GOC);
/* Nháp còn thiếu: chưa tên, chưa cửa hàng, chưa địa chỉ, chưa khung giờ. */
var p = DU['vagabond.hop_thu_don.mo_tao_don'].message.p;
p.ten = ''; p.cua_hang = ''; p.dia_chi = ''; p.ma_dia_chi = ''; p.ten_dc = ''; p.khung_gio = ''; p.phi_giao = 0; p.phi_nguon = '';
p.nguoi_nhan_la_nguoi_dat = 1;
DU['vagabond.hop_thu_don.mo_tao_don'].message.cua_hang = [
  { ma: 'D1', nhan: 'Pickup tại 9TCV', ngan: '9TCV', dia_chi: '9 Đường Mẫu, Quận 1' },
  { ma: 'NVHTN', nhan: 'Pickup tại NVHTN', ngan: 'NVHTN', dia_chi: '21 Đường Mẫu, Quận 3' }];
DU['vagabond.hop_thu_don.xem_tong'] = { message: { tong: DU['vagabond.hop_thu_don.mo_tao_don'].message.tong, mon: [], loi: [],
  thieu: ['Chưa có tên người đặt.', 'Chưa chọn cửa hàng làm và giao bánh.', 'Chưa có địa chỉ giao.', 'Chưa chọn khung giờ nhận.'],
  o_thieu: ['ten', 'cua_hang', 'dia_chi', 'khung_gio'] } };
DU['vagabond.hop_thu_don.so_dia_chi'] = { message: [
  { name: 'DC1', ten_goi: 'Địa chỉ giao', dia_chi: '5 Hẻm Minh Hoạ, Phường Giả Định, Thành phố Hồ Chí Minh', phuong: 'Phường Giả Định', tinh: 'Thành phố Hồ Chí Minh',
    nguoi_nhan: 'Cô Lan', sdt_nhan: '0900000789', mac_dinh: 1, so_lan: 3, nguon: 'Vận đơn' },
  { name: 'DC2', ten_goi: 'Công ty', dia_chi: '9 Đường Thử, Phường Mẫu, Thành phố Hồ Chí Minh', phuong: 'Phường Mẫu', nguoi_nhan: '', sdt_nhan: '', mac_dinh: 0, so_lan: 0, nguon: 'Pancake' }] };
DU['vagabond.dia_chi.goi_y_dia_chi'] = { message: { suggestions: [
  { mo_ta: '12 Đường Minh Hoạ, Phường Giả Định, Thành phố Hồ Chí Minh', place_id: 'P1' },
  { mo_ta: '12 Đường Minh Hoạ, Phường Bến Mẫu, Thành phố Hồ Chí Minh', place_id: 'P2' },
  { mo_ta: '12A Đường Minh Hoạ, Xã Thử, Thành phố Hồ Chí Minh', place_id: 'P3' }] } };
DU['vagabond.dia_chi.chi_tiet_dia_chi'] = { message: { dia_chi: '12 Đường Minh Hoạ, Phường Giả Định, Thành phố Hồ Chí Minh', lat: 10.77, lng: 106.69,
  phuong: 'Phường Giả Định', tinh: 'Thành phố Hồ Chí Minh' } };
DU['vagabond.so_dia_chi.tien_do'] = { message: { dang_chay: 1, trang: 182, tong_trang: 453, khach: 1240, them: 1985 } };
var cd = DU['vagabond.hop_thu_khach.cai_dat'].message;
cd.ket_noi = { sua: 1, bat: 1, len_don_erp: 0, khoa: {}, nhap: {},
  kenh: [{ ma: 'facebook', ten: 'Facebook', nhan: 1, gui: 1, o_nhan: 'fb_nhan', o_gui: 'fb_gui' }] };
/* Danh sách: chip Của tôi đứng thứ hai như máy chủ mới trả. */
var ds = DU['vagabond.hop_thu_khach.danh_sach'].message;
ds.loc_tt = [['', 'Tất cả'], ['cua_toi', 'Của tôi'], ['chua_tra_loi', 'Chưa trả lời'], ['cho_thanh_toan', 'Chờ thanh toán'], ['hua_nhan_lai', 'Hứa nhắn lại'], ['het_gio', 'Hết giờ nhắn']]
  .map(function (x) { return { ma: x[0], ten: x[1] }; });

var moKhach = K729.filter(function (m) { return m.ten === 'tao-don'; })[0].mo;
var moHopThu = K729.filter(function (m) { return m.ten === 'hop-thu'; })[0].mo;
async function moTaoDon(t) { await moKhach(t); await t.waitForSelector('.hk-oth'); await t.waitForTimeout(400); }

module.exports = [
  { ten: 'hop-thu-loc', cho: '.gwrap', du_lieu: DU, mo: moHopThu },
  { ten: 'tao-don-thieu', cho: '.gwrap', du_lieu: DU, mo: moTaoDon },
  { ten: 'tao-don-thieu-cuoi', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moTaoDon(t);
    await t.evaluate(function () { var w = document.querySelector('.hk-thieu'); if (w) w.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(300);
  } },
  { ten: 'cua-hang', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await moTaoDon(t); await t.click('[data-cuahang]'); await t.waitForTimeout(500); } },
  { ten: 'so-dia-chi', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await moTaoDon(t); await t.click('[data-sodc]'); await t.waitForSelector('.sh .hk-g'); await t.waitForTimeout(300); } },
  { ten: 'dia-chi-goi-y', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moTaoDon(t); await t.click('[data-sodc]'); await t.waitForSelector('[data-moi]'); await t.click('[data-moi]');
    await t.waitForSelector('[data-f="dia_chi"]');
    await t.fill('[data-f="dia_chi"]', '12 Đường Minh');
    await t.waitForSelector('[data-gy] button'); await t.waitForTimeout(300);
  } },
  { ten: 'dia-chi-da-chon', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moTaoDon(t); await t.click('[data-sodc]'); await t.waitForSelector('[data-moi]'); await t.click('[data-moi]');
    await t.waitForSelector('[data-f="dia_chi"]');
    await t.fill('[data-f="dia_chi"]', '12 Đường Minh');
    await t.waitForSelector('[data-gy] button'); await t.click('[data-gy] button');
    await t.waitForTimeout(600);
  } },
  { ten: 'cai-dat-nhap', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moHopThu(t); await t.click('#vgbAct'); await t.waitForSelector('[data-nhapdc]');
    await t.evaluate(function () { document.querySelector('[data-nhapdc]').scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(600);
  } },
  { ten: 'may-ba-cot-thieu', cho: '.gwrap', du_lieu: DU, chi: ['1366x768', '1440x900'], mo: async function (t) {
    await moHopThu(t); await t.waitForSelector('#hkC3 .hk-o3'); await t.click('#hkC3 .hk-tab [data-tab="1"]');
    await t.waitForSelector('#hkC3 .hk-oth'); await t.waitForTimeout(500);
  } }
];
