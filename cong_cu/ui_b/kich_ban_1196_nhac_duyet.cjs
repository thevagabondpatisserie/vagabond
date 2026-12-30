/* Nhắc duyệt đơn nhân sự trong 24 giờ: hộp nhắc khi vào app, màn duyệt có hạn, tiêu đề ở Việc cần làm. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1196_nhac_duyet.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var ns = require('./kich_ban_nhan_su.cjs');
var DY = ns.filter(function (m) { return m.ten === 'duyet-ns'; })[0];
function don(ma, loai, nhom, ten, ngay, ho, bp, han, them) {
  return Object.assign({ ma: ma, loai: loai, nhom: nhom, ten_loai: ten, ten_ngay: ngay[1], ngay: ngay[0], ho_ten: ho, bo_phan: bp, tt: 'Chờ duyệt', mau: 'y', duyet: 1, phan_minh: 1, han: han }, them);
}
var TRE = function (g) { return { tre: 1, chu: 'Quá hạn ' + g + ' giờ', mau: 'r' }; }, CON = function (g) { return { tre: 0, chu: 'Còn ' + g + ' giờ', mau: 'y' }; };
var DS = [
  don('Y1', 'bo_sung', 'cham_cong', 'Bổ sung công', ['2026-12-27', 'Chủ Nhật 27/12'], 'Lê Mẫu Nam', 'Bếp Pastry', TRE(9), { tom_tat: 'Đề nghị giờ ra 21:00', ly_do: 'Điện thoại hết pin' }),
  don('Y2', 'thiet_bi', 'thiet_bi', 'Thiết bị mới', ['2026-12-29', 'Thứ Ba 29/12'], 'Trần Mẫu Ngọc', 'Bếp Pastry', CON(6), { phu: 'iPhone, mở từ app ghim ở màn hình chính', canh_bao: 'Cùng loại với máy đã đăng ký: có thể vẫn là điện thoại cũ, vừa ghim app hoặc đổi trình duyệt. Hỏi nhân viên rồi hãy duyệt.' }),
  don('Y3', 'nghi', 'nghi', 'Xin nghỉ', ['2027-01-03', 'Chủ Nhật 03/01'], 'Phạm Mẫu Hà', 'Bếp Pastry', CON(21), { tom_tat: 'Phép năm', phu: 'đang có 4 ngày phép', ly_do: 'Về quê' })];
var VCL = { ds: [
  { loai: 'yeu_cau_ns', ma: 'bo_sung', nhom: 'Đơn nhân sự chờ duyệt', tieu_de: 'Bổ sung công', phu: '5 đơn, 2 đơn quá 24 giờ', ngay: '2026-12-26', tt: 'qua_han', nhan_tt: 'Quá hạn', mau: '#b3261e' },
  { loai: 'yeu_cau_ns', ma: 'xac_nhan', nhom: 'Đơn nhân sự chờ duyệt', tieu_de: 'Xác nhận lượt chấm', phu: '3 đơn', ngay: '2026-12-29', tt: 'cho_lam', nhan_tt: 'Chờ làm', mau: '#b45309' },
  { loai: 'yeu_cau_ns', ma: 'nghi', nhom: 'Đơn nhân sự chờ duyệt', tieu_de: 'Xin nghỉ', phu: '2 đơn', ngay: '2027-01-03', tt: 'cho_lam', nhan_tt: 'Chờ làm', mau: '#b45309' }],
  tong: 3, dem_loai: { yeu_cau_ns: 3 }, dem_trang_thai: { qua_han: 1, cho_lam: 2 }, loai: '', trang_thai: '',
  chip_loai: [{ k: 'yeu_cau_ns', ten: 'Yêu cầu nhân sự', ic: '🗓️' }], chip_trang_thai: [{ k: 'qua_han', ten: 'Quá hạn' }, { k: 'cho_lam', ten: 'Chờ làm' }], vai_chinh: 'Quản lý', so_dich_danh: 0 };
var DL = Object.assign({}, DY.du_lieu, {
  'vagabond.yeu_cau_ns.ds_duyet': { message: { hom_nay: '2026-12-29', dong: DS } },
  'vagabond.nhac_duyet_ns.cua_toi': { message: { nhan: 1, dong: DS } },
  'vagabond.thong_bao.tinh_hinh': { message: { may_cua_toi: 1, hoi_vi_tri: 0, dong_y_tat: [] } },
  'vagabond.viec_can_lam.danh_sach': { message: VCL } });
/* Kế toán: hai đơn phần mình, một đơn Bếp do bếp trưởng duyệt. */
var KT = Object.assign({}, DL, { 'vagabond.yeu_cau_ns.ds_duyet': { message: { hom_nay: '2026-12-29', dong: DS.map(function (x, i) { return Object.assign({}, x, i ? { bo_phan: 'Kho' } : { phan_minh: 0 }); }) } } });
var KT0 = Object.assign({}, DL, { 'vagabond.yeu_cau_ns.ds_duyet': { message: { hom_nay: '2026-12-29', dong: DS.map(function (x) { return Object.assign({}, x, { phan_minh: 0 }); }) } } });
async function pv(t) { await DY.mo(t); await t.click('[data-lcgn="1"]'); await t.waitForTimeout(400); }
async function hop(t) { await t.goto('http://vgb.thu/bep'); await t.waitForSelector('[data-dysau]', { timeout: 15000 }); await t.waitForTimeout(500); }
async function vcl(t) { await t.goto('http://vgb.thu/viec-can-lam'); await t.waitForSelector('[data-v]', { timeout: 15000 }); await t.waitForTimeout(400); }
module.exports = [
  { ten: '1-hop-nhac', cho: '.gwrap', mo: hop, du_lieu: DL },
  { ten: '2-man-duyet', cho: '.gwrap', mo: DY.mo, du_lieu: DL },
  { ten: '3-viec-can-lam', cho: '.gwrap', mo: vcl, du_lieu: DL },
  { ten: '4-pham-vi', cho: '.gwrap', mo: pv, du_lieu: KT },
  { ten: '5-khong-co-phan-minh', cho: '.gwrap', mo: DY.mo, du_lieu: KT0 }
];
