/* v1348: màn Việc cần làm của Kế toán có các bước chờ ghi sổ. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1348_viec_ke_toan.cjs */
'use strict';
var SK = 'Sao kê chưa có chứng từ', HD = 'Hoá đơn mua vào', TT = { tre_hen: ['trễ hẹn', '#c0392b'], cho_duyet: ['chờ duyệt', '#c77700'], cho_lam: ['chờ làm', '#7a4bbf'] };
function v(loai, nhom, tieu, phu, tien, ngay, tt) { return { loai: loai, ma: tieu, nhom: nhom, tieu: tieu, phu: phu, tien: tien, ngay: ngay, tt: tt, nhan_tt: TT[tt][0], mau: TT[tt][1] }; }
var DS = [
  v('kt_hoa_don', HD, '5 hoá đơn mua lệch tiền với phiếu nhập', 'Xem chỗ lệch rồi khớp và ghi sổ', 12450000, '2026-12-22', 'tre_hen'),
  v('kt_hoa_don', HD, '4 hoá đơn mua chờ ghi sổ', 'Đã nối đủ phiếu nhập, kiểm rồi ghi sổ', 8600000, '2026-12-26', 'tre_hen'),
  v('kt_but_toan', 'Chi phí trả trước 242', '6 khoản chờ khai số tháng', 'Khai số tháng phân bổ cho từng khoản', 18200000, '2026-12-20', 'tre_hen'),
  v('kt_sao_ke', SK, '7 khoản máy soạn sẵn, chờ Duyệt', 'Kiểm từng khoản rồi bấm Duyệt', 3480000, '2026-12-30', 'cho_duyet'),
  v('kt_sao_ke', SK, '2 khoản tiền vào: Đơn Pancake', 'Gắn vào đơn hoặc lập hoá đơn cho đơn đó', 1310000, '2026-12-31', 'cho_lam'),
  v('kt_don_treo', 'Hoá đơn bán ra', '3 đơn đủ điều kiện, chờ ghi sổ', 'Mở từng đơn kiểm ngày lập rồi ghi sổ', 2150000, '2026-12-31', 'cho_lam'),
  v('kt_but_toan', 'Chi phí Meta', 'Bút toán Meta tháng 12/2026 chờ ghi sổ', 'Kiểm bản nháp rồi bấm Ghi sổ', 0, '2026-12-31', 'cho_duyet')
];
module.exports = [{ ten: 'viec-ke-toan', cho: '.gwrap',
  du_lieu: { 'vagabond.viec_can_lam.danh_sach': { message: { ds: DS, tong: DS.length, vai_chinh: 'Kế toán', so_dich_danh: 0,
    chip_loai: [{ k: 'kt_sao_ke', ten: SK, ic: '🏧' }, { k: 'kt_hoa_don', ten: 'Hoá đơn mua chờ ghi sổ', ic: '🔗' }], chip_trang_thai: [{ k: 'tre_hen', ten: 'trễ hẹn' }, { k: 'cho_duyet', ten: 'chờ duyệt' }],
    dem_loai: { kt_sao_ke: 2, kt_hoa_don: 2 }, dem_trang_thai: { tre_hen: 3, cho_duyet: 2 } } } },
  mo: async function (t) { await t.goto(new URL(t.url()).origin + '/viec-can-lam'); await t.waitForSelector('[data-v]', { timeout: 15000 }); await t.waitForTimeout(500); } }];
