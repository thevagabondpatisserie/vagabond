/* v801 #749 phần 2: kịch bản máy chụp cho màn duyệt theo lượt, giờ ca lệch tên, hộp chọn người phụ trách.
 * Chạy đúng app_bep.js với máy chủ giả, dữ liệu bịa (không lấy từ site thật).
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_749.cjs --ra /tmp/anh749 --khung 390x844
 */
'use strict';

var NS = require('./kich_ban_nhan_su.cjs');
function lay(ten) { return NS.filter(function (x) { return x.ten === ten; })[0]; }
var KD = lay('cham-cong').du_lieu['vagabond.nhan_su.khoi_dong'];
var CD6 = JSON.parse(JSON.stringify(lay('v706-bo-phan').du_lieu['vagabond.cham_cong.cai_dat_xem']));
var BP6 = lay('v706-bo-phan').du_lieu['vagabond.bo_phan_ns.ds'];
var NGUOI6 = { message: [{ ma: 'ql@example.com', ten: 'Quản Lý Mẫu' }, { ma: 'a@example.com', ten: 'Trần Thử An' }, { ma: 'b@example.com', ten: 'Lê Mẫu Bình' }] };

/* Cài đặt chấm công không còn ô riêng ở trang chủ: đi qua Cài đặt nhân sự như người dùng (#749 cách bàn giao). */
function moCdc(muc) {
  return async function (t) {
    await moNhanSu('NSCD')(t);
    await t.waitForSelector('[data-nsgmo="' + muc + '"]');
    await t.click('[data-nsgmo="' + muc + '"]');
    await t.waitForTimeout(500);
  };
}
function moNhanSu(go) {
  return async function (t) {
    await t.click('.gt[data-nhom="NS"]');
    await t.waitForSelector('[data-go="' + go + '"]');
    await t.click('[data-go="' + go + '"]');
    await t.waitForTimeout(400);
  };
}

var HN = '2026-12-01';
function luot(ma, so, vao, ra, them) {
  return Object.assign({ ma: ma, loai: 'phat_sinh', nhom: 'cham_cong', ten_loai: 'Ca phát sinh', ten_ngay: 'Hôm nay 01/12', ngay: HN, ho_ten: 'Nhân Viên Mẫu',
    bo_phan: 'MKT - TV', diem: 'btong', noi: 'Marketing · Bếp Tổng', tt: 'Chờ duyệt', mau: 'y', ly_do: 'Chấm công khi chưa có lịch', duyet: 1, ban_luu: 0,
    ban_lich: 1, khoa_ngay: 'E1|' + HN, luot_so: so, luot_tong: 2, gio_vao: vao, gio_ra: ra, tt_luot: 'Đã ra', tong_ngay: '8 giờ 15 phút', dau_hieu: [] }, them || {});
}
var DY = { message: { hom_nay: HN, tu: '2026-09-30', den: '2027-02-01', dong: [
  luot('YC-1', 2, '13:00', '17:15', { giay_luot: 15300, chu_cong: 'Duyệt lượt này: dự kiến 0,531 công', sua: 'ra 17:20 sửa thành 17:15', vao_cham: '13:00', ra_cham: '17:20' }),
  luot('YC-2', 1, '08:00', '12:00', { giay_luot: 14400, chu_cong: 'Duyệt lượt này: dự kiến 0,5 công' }),
  luot('YC-3', 1, '09:00', '', { ho_ten: 'Người Mẫu Khác', noi: 'Thu ngân · D1', khoa_ngay: 'E2|' + HN, luot_tong: 1, tt_luot: 'Thiếu giờ ra', giay_luot: 0,
    tong_ngay: '0 phút', dau_hieu: ['Thiếu giờ ra'], ly_do_chua_tinh: 'Chưa tính được công: thiếu giờ ra.' }),
  { ma: 'YC-4', loai: 'nghi', nhom: 'nghi', ten_loai: 'Xin nghỉ', ten_ngay: 'Thứ Năm 03/12', ngay: '2026-12-03', ho_ten: 'Người Mẫu Ba', noi: 'Phục vụ · D1',
    tt: 'Chờ duyệt', mau: 'y', tom_tat: 'Phép năm', phu: 'còn 8 ngày trong năm', ly_do: 'Việc gia đình', duyet: 1, ban_luu: 0 }] } };

var CA = [{ ma: 'tr', ten: 'Full 12:00 - 20:30', vao: '00:00', ra: '20:30', nghi_giua: 30, cho_muon: 0, cho_som: 0, can_ra: 1, so_nguoi: 2, he_so: 1, hoat_dong: 1, diem: [], bo_phan: ['PV - TV'] },
  { ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', nghi_giua: 30, cho_muon: 0, cho_som: 0, can_ra: 1, so_nguoi: 2, he_so: 1, hoat_dong: 1, diem: [], bo_phan: [] },
  { ma: 'dm', ten: 'Ca đêm 22:00 - 06:00', vao: '22:00', ra: '06:00', nghi_giua: 30, cho_muon: 0, cho_som: 0, can_ra: 1, so_nguoi: 1, he_so: 1, hoat_dong: 1, diem: [], bo_phan: [] }];
var CDCA = JSON.parse(JSON.stringify(CD6.message || CD6));
CDCA.cd.ca = CA;
var XL = { message: { tuan: '2026-11-30', diem: 'd1', bo_phan: 'PV - TV', hom_nay: HN, ds_diem: [{ ma: 'd1', ten: 'D1' }], ds_bo_phan: [{ ma: 'PV - TV', ten: 'Phục vụ' }],
  ca: CA, nhan_vien: [{ nhan_vien: 'E1', ho_ten: 'Bảo Ngọc' }], nghi: {}, dong: [
    { ma: 'L1', ngay: HN, ca: 'tr', nhan_vien: 'E1', ho_ten: 'Bảo Ngọc', trang_thai: 'Đã gửi', gio_vao: '00:00', gio_ra: '20:30', da_cham: 0 }] } };

module.exports = [
  { ten: 'duyet-theo-luot', cho: '.gwrap', mo: async function (t) { await moNhanSu('NSDY')(t); await t.click('[data-dykh=""]'); await t.waitForTimeout(300); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.yeu_cau_ns.ds_duyet': DY } },
  { ten: 'duyet-luot-chieu', cho: '.gwrap', mo: async function (t) {
    await moNhanSu('NSDY')(t); await t.click('[data-dykh=""]'); await t.waitForTimeout(300);
    await t.evaluate(function () { var x = document.querySelector('[data-dyluot="YC-1"]'); if (x) x.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(200); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.yeu_cau_ns.ds_duyet': DY } },
  { ten: 'ca-lam-viec-lech', cho: '.gwrap', mo: async function (t) { await moCdc('ca:0')(t); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.cham_cong.cai_dat_xem': { message: CDCA }, 'vagabond.bao_cao_ns.cai_dat_tong_quan': { message: {} } } },
  { ten: 'ca-sua-lech', cho: '.gwrap', mo: async function (t) { await moCdc('ca:0')(t); await t.click('[data-cdcmot="0"]'); await t.waitForTimeout(400); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.cham_cong.cai_dat_xem': { message: CDCA }, 'vagabond.bao_cao_ns.cai_dat_tong_quan': { message: {} } } },
  { ten: 'xep-lich-lech', cho: '.gwrap', mo: moNhanSu('NSXL'), du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.cham_cong.xep_lich_xem': XL } },
  { ten: 'hop-phu-trach-da-chon', cho: '.gwrap', mo: async function (t) {
    await moCdc('bp:0')(t); await t.click('[data-cdcbp="PV - TV"]'); await t.waitForTimeout(400);
    await t.click('[data-cdcbppt]'); await t.waitForTimeout(400); await t.click('[data-hcn="a@example.com"]'); await t.waitForTimeout(200); },
    du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.cham_cong.cai_dat_xem': CD6, 'vagabond.bo_phan_ns.ds': BP6, 'vagabond.cham_cong.ds_nguoi': NGUOI6, 'vagabond.bao_cao_ns.cai_dat_tong_quan': { message: {} } } }
];
