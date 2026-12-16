/* v851: Hoàn cọc khách đã chuyển vào TK cá nhân Giám đốc (anh Việt duyệt ảnh 16/12/2026).
 * Chụp bằng ĐÚNG app_bep.js, giao diện mới, máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_851_hoan_coc.cjs --che-do bat --khung 390x844 --ra /tmp/anh851
 */
'use strict';
var KD = { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: ['System Manager', 'Sales User'], toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Bán hàng' }, quyen_nen: null, ho_so_nv: null, cham_cong: {} } };
var LY = [
  { ma: 'tra_du', nhan: 'Đã trả đủ bằng đường khác', giai_thich: 'Khách hoặc công ty khách đã trả đủ đơn, hợp đồng vào tài khoản công ty, cọc thành tiền dư.' },
  { ma: 'khach_huy', nhan: 'Khách huỷ', giai_thich: 'Khách huỷ đặt, tiệm trả lại cọc.' },
  { ma: 'khac', nhan: 'Khác', giai_thich: 'Ghi rõ vì sao hoàn ở ô Diễn giải.' }];
function phieu(tt) {
  return { name: 'HC-2026-00042', khach: 'KH-MAU', ten_khach: 'Công ty TNHH Mẫu', so_tien: 17760000, ly_do: 'tra_du',
    nhan_ly_do: 'Đã trả đủ bằng đường khác', dien_giai: '', trang_thai: tt,
    nhan_tt: { 'Cho chuyen': 'Chờ chuyển', 'Da ghi so': 'Đã ghi sổ' }[tt], ngan_hang: 'Ngân hàng Mẫu', so_tk: '0123456789',
    ten_tk: 'NGUYEN VAN MAU', noi_dung_ck: 'THE VAGABOND HOAN COC HC202600042', can_cu: 'Hợp đồng HĐ-2612-0014 đã thu đủ 30.551.000 đ',
    canh_bao: '', phieu_ghi_so: tt === 'Da ghi so' ? 'ACC-JV-2026-00999' : '', gd_ra: tt === 'Da ghi so' ? 'ACC-BTN-2026-00999' : '',
    ngay: '2026-12-16', ngay_ghi_so: tt === 'Da ghi so' ? '2026-12-16 15:47' : '', nguoi_gui: 'sales@mau.thu', ly_do_huy: '',
    so_anh: 0, la_ke_toan: 1 };
}
function so(cho) {
  return { message: { khach: 'KH-MAU', ten: 'Công ty TNHH Mẫu', da_nap: 17760000, da_tru: 0, da_hoan: 0, con_chua_can: 17760000,
    cho_ghi_so: 0, giu_cho: 0, hoan_cho: cho ? 17760000 : 0, kha_dung: cho ? 0 : 17760000, kha_dung_tam: cho ? 0 : 17760000,
    la_ke_toan: 1, hoan_duoc: cho ? 0 : 17760000,
    coc_du: cho ? null : { name: 'HD1', ten: 'HĐ-2612-0014', gia_tri: 30551000, da_thu: 30551000 },
    hoan: cho ? [phieu('Cho chuyen')] : [],
    dong: (cho ? [{ loai: 'hoan', ngay: '2026-12-16', chung_tu: 'HC-2026-00042', doctype: 'Vagabond Hoan Coc', so: 17760000,
      ghi_chu: 'Hoàn cọc, chuyển trả từ TK cá nhân Giám đốc', trang_thai: 'Chờ chuyển', cho: 1 }] : []).concat([
      { loai: 'nap', ngay: '2026-12-07', chung_tu: 'ACC-JV-2026-00031', doctype: 'Journal Entry', so: 17760000,
        ghi_chu: 'Tài khoản cá nhân Giám đốc', trang_thai: 'Đã ghi sổ', cho: 0 }]) } };
}
function du(cho, tt) {
  return {
    'vagabond.nhan_su.khoi_dong': KD,
    'vagabond.tra_truoc_khach.so_khach': so(cho),
    'vagabond.hoan_coc.mo_form': { message: { khach: 'KH-MAU', ten: 'Công ty TNHH Mẫu', toi_da: 17760000, con_coc: 17760000,
      kha_dung: 17760000, giu_cho: 0, hoan_cho: 0, hop_dong_du: { name: 'HD1', ten: 'HĐ-2612-0014', gia_tri: 30551000, da_thu: 30551000 },
      tk_cu: null, ly_do: LY } },
    'vagabond.hoan_coc.chi_tiet': { message: phieu(tt || 'Cho chuyen') },
    'vagabond.hoan_coc.cac_ngan_hang': { message: ['Ngân hàng Mẫu', 'Ngân hàng Thử'] },
  };
}
function m(ten, d, chay) {
  return { ten: ten, du_lieu: d, mo: async function (t) { await t.waitForTimeout(800); await t.evaluate(chay); await t.waitForTimeout(900); } };
}
/* Hàm của app nằm trong vỏ hàm: chạy với --app là bản app_bep.js có thêm window.__hc chèn trước dòng đóng vỏ. */
module.exports = [
  m('hc-so', du(false), function () { window.__hc('so', 'KH-MAU'); }),
  m('hc-form', du(false), function () { window.__hc('form', 'KH-MAU'); }),
  m('hc-phieu', du(true), function () { window.__hc('phieu', 'HC-2026-00042'); }),
  m('hc-so-cho', du(true), function () { window.__hc('so', 'KH-MAU'); }),
  m('hc-phieu-xong', du(true, 'Da ghi so'), function () { window.__hc('phieu', 'HC-2026-00042'); }),
];
