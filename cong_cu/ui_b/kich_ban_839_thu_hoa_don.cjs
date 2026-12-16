/* v839 (Thu mua báo 16/12/2026): Việc cần làm của Thu mua, thẻ thư hoá đơn ghi tên nhà cung cấp và số
 * hoá đơn, màn Thư hoá đơn có nút đóng; thẻ Hồ sơ của bạn còn thiếu. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_839_thu_hoa_don.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh839
 */
'use strict';
var VAI = ['Purchase Manager', 'AP Officer', 'Employee'];
var KD = { message: { kho: [], nhom: [], vai: VAI, toi: { full_name: 'Thu Mua Mẫu', bo_phan: 'Thu mua' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var NHOM = 'Thư chỉ có đường dẫn: tải hoá đơn về đính tay';
function thu(ma, ncc, so, ngay) {
  return { loai: 'hoa_don_thu', ma: ma, tieu: ncc + ' · HĐ ' + so, nhom: NHOM, phu: 'Chạm để mở đường dẫn, tải hoá đơn về', ngay: ngay,
    tt: 'cho_lam', nhan_tt: 'chờ làm', mau: '#7c3aed', cua_toi: 0 };
}
var DS = { message: { tong: 5, so_dich_danh: 0, vai_chinh: 'Thu mua', loai: '', trang_thai: '',
  ds: [
    thu('a1mau0001', 'CÔNG TY TNHH MẪU AN', '00001234', '2026-12-15'),
    thu('a1mau0002', 'CÔNG TY TNHH MẪU BÌNH', '555001', '2026-12-14'),
    thu('a1mau0003', 'CỬA HÀNG MẪU CHÂU', '77', '2026-12-10'),
    { loai: 'ho_so_nv', ma: 'HSNS-26-12-0999', nhom: 'Hồ sơ của bạn còn thiếu', phu: 'Còn thiếu: Tài khoản nhận lương; Học vấn và giấy tờ (trình độ và bằng tốt nghiệp thpt)',
      ngay: '2026-12-13', tt: 'cho_lam', nhan_tt: 'chờ làm', mau: '#7c3aed', cua_toi: 0 },
    { loai: 'nhap_kho', ma: 'MAT-PRE-2026-09999', nhom: 'Phiếu nhập kho chờ đếm hàng', phu: 'Nhà cung cấp Mẫu', ngay: '2026-12-16', tt: 'cho_lam', nhan_tt: 'chờ làm', mau: '#7c3aed', cua_toi: 0 }
  ],
  dem_loai: { hoa_don_thu: 3, ho_so_nv: 1, nhap_kho: 1 }, dem_trang_thai: { cho_lam: 5 },
  chip_loai: [{ k: 'nhap_kho', ten: 'Nhập kho', ic: '📥' }, { k: 'hoa_don_thu', ten: 'Hoá đơn nhà cung cấp trong hộp thư', ic: '📧' }, { k: 'ho_so_nv', ten: 'Hồ sơ nhân sự', ic: '🪪' }],
  chip_trang_thai: [{ k: 'cho_lam', ten: 'chờ làm' }] } };
var XEM = { message: { ma: 'a1mau0001', tieu: 'CÔNG TY TNHH MẪU AN · HĐ 00001234',
  tieu_de: 'CÔNG TY TNHH MẪU AN GỬI HÓA ĐƠN ĐIỆN TỬ SỐ 00001234 CHO CÔNG TY NGƯỜI MUA MẪU', nguoi_gui: 'hoadon@mau-an.example.com',
  gui_luc: '2026-12-15 09:12', trang_thai: 'Chỉ có đường dẫn', ghi_chu: '', duong_dan: ['https://tracuu.example.com/hd?ma=MAU00001234'],
  tep: [], hoa_don_mua: '', dong_duoc: 1 } };
async function moDs(t) {
  await t.goto('http://vgb.thu/viec-can-lam');
  await t.waitForSelector('[data-v]');
  await t.evaluate(function () { return document.fonts && document.fonts.ready; });
  await t.waitForTimeout(1200);
}
async function moThu(t) {
  await moDs(t);
  await t.click('[data-v="0"]');
  await t.waitForSelector('#hdtXong');
  await t.waitForTimeout(1000);
}
var DL = { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.viec_can_lam.danh_sach': DS, 'vagabond.hoa_don_thu.xem': XEM };
module.exports = [
  { ten: 'v839-viec-can-lam-thu-mua', cho: '.gwrap', mo: moDs, du_lieu: DL },
  { ten: 'v839-man-thu-hoa-don', cho: '.gwrap', mo: moThu, du_lieu: DL }
];
