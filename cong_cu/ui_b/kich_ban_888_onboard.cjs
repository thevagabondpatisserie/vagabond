/* v888 (#793 Onboard): phiếu onboard có Chức danh, thẻ Giờ làm và bảo hiểm (giờ chuẩn theo bộ
 * phận, chip ngày nghỉ, dòng bảo hiểm xã hội); phiếu thực tập ghi Thời hạn thực tập. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_888_onboard.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh888
 */
'use strict';
var PHIEU = { ho_ten: 'Người Mẫu Mới', sdt: '0900000888', email: 'nguoimau@example.com', bo_phan: 'Văn phòng - VGB', ten_bo_phan: 'Văn phòng',
  chuc_danh: 'Nhân viên kế toán', truong_bo_phan: 'Người phụ trách Văn phòng', noi_lam: 'Xưởng Mẫu', hinh_thuc: 'Toàn thời gian', phan_loai: 'Chính thức',
  ngay_bat_dau: '2026-12-16', cach_tinh_luong: 'Theo tháng', luong_chinh_thuc: 9000000, luong_gio: null, ten_phu_cap: '', phu_cap: null,
  ty_le_thu_viec: 85, thang_thu_viec: 2, het_thu_viec: '2027-02-15', thoi_han_hd: '12 tháng', gio_chuan_tuan: 44, ngay_nghi: 'Nghỉ thứ 7 và CN' };
function kq(ph) {
  return { message: { ma: '', ung_vien: 'UV-26-12-0001', trang_thai: '', ban_luu: 0, phieu: ph,
    quyen: { luu: 1, de_xuat: 1, duyet: 0, tra_lai: 0, gui: 0, pns_duyet: 0, pns_tra_lai: 0 },
    ghi_nhan_thay: 1, co_email_pns: 1, email_pns: ['nhansu@example.com'], email_tt: '', gui_lan: 0, ly_do_tra_lai: '', tra_lai_boi: '',
    xem_truoc: { tieu_de: '', than: '' }, nhat_ky: [], ho_so: null, gui_lai_moi: 0,
    lua_chon: { cach_tinh_luong: ['Theo tháng', 'Theo giờ'], hinh_thuc: ['Toàn thời gian', 'Bán thời gian', 'Thời vụ'], phan_loai: ['Chính thức', 'Thực tập'],
      noi_lam: ['Điểm bán Mẫu', 'Xưởng Mẫu'], thoi_han_hd: ['1 tháng', '3 tháng', '6 tháng', '12 tháng', '24 tháng', '36 tháng', 'Không xác định thời hạn'],
      ngay_nghi: ['Nghỉ thứ 7 và CN', 'Nghỉ chủ nhật', 'Nghỉ xoay ca'] },
    lich_bo_phan: { 'Văn phòng - VGB': { gio_chuan_tuan: 44, ngay_nghi: 'Nghỉ thứ 7 và CN' } } } };
}
var DS = { message: { tong: 1, so_dich_danh: 0, vai_chinh: 'Tuyển dụng', loai: '', trang_thai: '',
  ds: [{ loai: 'onboard', ma: '', ung_vien: 'UV-26-12-0001', tieu: 'Người Mẫu Mới', nhom: 'Onboard chưa đề xuất', phu: 'Văn phòng', ngay: '2026-12-16',
    tt: 'cho_lam', nhan_tt: 'chờ làm', mau: '#7c3aed', cua_toi: 0 }],
  dem_loai: { onboard: 1 }, dem_trang_thai: { cho_lam: 1 }, chip_loai: [{ k: 'onboard', ten: 'Onboard', ic: '🧾' }], chip_trang_thai: [{ k: 'cho_lam', ten: 'chờ làm' }] } };
function mo(cho) {
  return async function (t) {
    await t.setViewportSize({ width: 390, height: 3200 });
    await t.goto('http://vgb.thu/viec-can-lam');
    await t.waitForSelector('[data-v]');
    await t.click('[data-v="0"]');
    await t.waitForSelector(cho);
    await t.evaluate(function () {
      var dam = {};
      document.querySelectorAll('body *').forEach(function (e) { dam[getComputedStyle(e).fontWeight] = 1; });
      return Promise.all(Object.keys(dam).map(function (w) { return document.fonts.load(w + ' 16px "Be Vietnam Pro"', 'Tiếng Việt'); }));
    });
    await t.waitForTimeout(800);
  };
}
var TT = Object.assign({}, PHIEU, { phan_loai: 'Thực tập', chuc_danh: 'Thực tập sinh bếp', thang_thu_viec: 0, het_thu_viec: null, thoi_han_hd: '3 tháng',
  cach_tinh_luong: 'Theo giờ', luong_gio: 25000, luong_chinh_thuc: null, gio_chuan_tuan: 40, ngay_nghi: 'Nghỉ xoay ca' });
module.exports = [
  { ten: 'v888-onboard-chinh-thuc', mo: mo('[data-obbhxh]'), du_lieu: { 'vagabond.viec_can_lam.danh_sach': DS, 'vagabond.onboard.xem': kq(PHIEU) } },
  { ten: 'v888-onboard-thuc-tap', mo: mo('[data-obbhxh]'), du_lieu: { 'vagabond.viec_can_lam.danh_sach': DS, 'vagabond.onboard.xem': kq(TT) } }
];
