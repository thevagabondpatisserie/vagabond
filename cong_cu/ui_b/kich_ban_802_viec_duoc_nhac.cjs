/* v802 màn Việc được nhắc: mở từ link tin VIỆC CẦN LÀM trên Zalo. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_802_viec_duoc_nhac.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh802
 */
'use strict';
var VAI = ['Stock User', 'Employee'];
var KD = { message: { kho: ['Kho Mẫu A - TV'], nhom: [], vai: VAI, toi: { full_name: 'Người Mẫu A', bo_phan: 'Kho' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var DC = { message: { loai: 'dc', ten: 'Hàng chuyển tới chưa xác nhận', tong: 4, an: 1, chua_khai_kho: 0, mo_rong: { khoa: 'NHANDC', chu: 'Hàng chuyển về kho tôi' },
  dong: [
    { ma: 'PDC-2026-00901', ten: 'Kho Tổng sang Kho Mẫu A', phu: 'PDC-2026-00901 · ghi sổ 08:01 13/12 · 6 món', nhom: 'Kho Mẫu A', k: 'cho', chu: 'Chờ xác nhận', mau: 'y', mo: 'dc_xn' },
    { ma: 'PDC-2026-00902', ten: 'Kho Tổng sang Kho Mẫu A', phu: 'PDC-2026-00902 · ghi sổ 08:02 13/12 · 3 món', nhom: 'Kho Mẫu A', k: 'xong', chu: 'Đã nhận đủ', mau: 'g', mo: 'dc_xem' },
    { ma: 'PDC-2026-00903', ten: 'Kho Bếp sang Kho Mẫu A', phu: 'PDC-2026-00903 · ghi sổ 08:03 13/12 · 2 món', nhom: 'Kho Mẫu A', k: 'thieu', chu: 'Nhận thiếu', mau: 'r', mo: 'dc_xem' }
  ] } };
var CV = { message: { loai: 'cv', ten: 'Việc của ca', tong: 3, an: 0, mo_rong: { khoa: 'NSCV', chu: 'Mọi việc hôm nay' },
  dong: [
    { ma: 'VC-26-12-00011', ten: 'Lau tủ bánh', phu: 'Người Mẫu B · Ca tối · Hạn 21:00 - 21:45', nhom: 'Điểm Mẫu A', k: 'chua', chu: 'Chưa làm', mau: 'y', mo: 'cv_ct' },
    { ma: 'VC-26-12-00012', ten: 'Đổ rác', phu: 'Người Mẫu C · Ca tối · Hạn 21:00 - 21:45', nhom: 'Điểm Mẫu A', k: 'xong', chu: 'Xong 21:12', mau: 'g', mo: 'cv_ct', nguoi_xong: 'Người Mẫu C' },
    { ma: 'VC-26-12-00013', ten: 'Tắt đèn bảng hiệu', phu: 'Ca tối · 3 người · Hạn 21:00 - 21:45', nhom: 'Điểm Mẫu A', k: 'khong', chu: 'Không làm được', mau: 'r', mo: 'cv_ct', ly_do: 'Công tắc hỏng, đã báo quản lý' }
  ] } };
var RONG = { message: { loai: 'cv', ten: 'Việc của ca', tong: 2, an: 2, mo_rong: { khoa: 'NSCC', chu: 'Chấm công của tôi' }, dong: [] } };
function mo(loai, ds) {
  return async function (t) {
    /* đúng đường người bấm link trong tin Zalo: trang tự mở màn theo địa chỉ */
    await t.goto('http://vgb.thu/viec-duoc-nhac?loai=' + loai + '&ds=' + ds);
    await t.waitForSelector('[data-vdntt], .emp .e2');
    await t.evaluate(function () { return document.fonts && document.fonts.ready; });
    await t.waitForTimeout(1500);
  };
}
module.exports = [
  { ten: 'v802-dc-nhieu-phieu', cho: '.gwrap', mo: mo('dc', 'PDC-2026-00901,PDC-2026-00902,PDC-2026-00903,PDC-2026-00904'),
    du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.nhac_viec.tap': DC } },
  { ten: 'v802-cv-quan-ly', cho: '.gwrap', mo: mo('cv', 'VC-26-12-00011,VC-26-12-00012,VC-26-12-00013'),
    du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.nhac_viec.tap': CV } },
  { ten: 'v802-link-chuyen-tiep', cho: '.gwrap', mo: mo('cv', 'VC-26-12-00011,VC-26-12-00012'),
    du_lieu: { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.nhac_viec.tap': RONG } }
];
