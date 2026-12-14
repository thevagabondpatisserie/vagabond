/* v806 (#763) xem lại việc Đã hoàn thành: lối từ Chấm công, danh sách Đã hoàn thành, chi tiết ba người.
 * Dữ liệu bịa, không lấy từ site thật. Vai: tài khoản cửa hàng (phụ trách quầy, có hồ sơ) và nhân viên.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_806_viec_da_xong.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh806
 */
'use strict';
function kd(ql) {
  return { message: { kho: [], nhom: [], vai: ['Employee'], toi: { full_name: 'Quầy Mẫu A', bo_phan: 'Quầy' }, quyen_nen: null, ho_so_nv: null,
    cham_cong: { nv: 1, ql: ql, duyet: 0, xep: 0, bang: 0 } } };
}
var CC = { message: { co_ho_so: 1, ho_ten: 'Quầy Mẫu A', bay_gio: '2026-12-14 10:00', nut: { viec: 'vao', chu: 'Vào ca' }, ca: null, dk: [], chan: '', cho_duyet: 0,
  dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1, phien_ban: 1 }, phien_ban_dong_y: 1, chup_anh: 0, anh_dang_ky: 'Đã duyệt', tb_tt: 'dung', kiem: 'wifi', viec: null,
  gan_day: [{ ten_ngay: 'Hôm qua', ten_ca: 'Full Tối', vao: '13:58', ra: '02:05', chu: 'Đủ công', mau: 'g' }] } };
function d(ma, ten, nguoi, luc, them) {
  return Object.assign({ ma: ma, ten: ten, ai: 'Full Tối · 3 người', han: '21:45 - 02:00', ngay: '2026-12-13', diem: 'd1', ten_diem: 'Điểm Mẫu A', ten_ca: 'Full Tối',
    k: 'xong', chu: 'Xong ' + luc.slice(0, 5), mau: 'g', diem_so: 10, nguoi_xong: nguoi, loai_tep: '', cham_lai: 0,
    xong: { nguoi: nguoi, luc: luc, thieu: 0, qua_dem: /sau/.test(luc) ? 1 : 0 } }, them || {});
}
var NHOM = [{ k: '', t: 'Tất cả' }, { k: 'da_xong', t: 'Đã hoàn thành' }, { k: 'chua', t: 'Chưa làm' }, { k: 'xong_muon', t: 'Xong muộn' }, { k: 'khong', t: 'Không làm được' }, { k: 'qua_han', t: 'Quá hạn' }];
function ds(ql) {
  return { message: { tu: '2026-12-08', den: '2026-12-14', hom_nay: '2026-12-14', ql: ql, sua_cau_hinh: 0, trang: 0, con: ql ? 14 : 0, tong: ql ? 18 : 3,
    diem: [{ ma: 'd1', ten: 'Điểm Mẫu A' }], nhom: NHOM, dem: { '': 26, chua: 2, da_xong: ql ? 18 : 3, xong_muon: 3, khong: 1, qua_han: 0 },
    dong: [d('v1', 'Đóng lò nướng', 'Người Mẫu C', '02:20 ngày 14/12 (sau nửa đêm)', { giao: 'Người Mẫu A', k: 'xong_muon', chu: 'Xong muộn 02:20', mau: 'y', diem_so: 5 }),
      d('v2', 'Tắt đèn bảng hiệu', 'Người Mẫu B', '01:30 ngày 14/12 (sau nửa đêm)', { diem_so: 8, cham_lai: 1, loai_tep: 'anh' }),
      d('v3', 'Lau tủ bánh', 'Người Mẫu A', '21:50 ngày 13/12'),
      d('v4', 'Kiểm két tiền', 'chưa có thông tin', 'chưa có thông tin', { chu: 'Xong', xong: { nguoi: 'chưa có thông tin', luc: 'chưa có thông tin', thieu: 1 } })] } };
}
var CT = { message: { ma: 'v2', ten: 'Tắt đèn bảng hiệu', k: 'xong', chu: 'Xong 01:30', mau: 'g', ngay: '2026-12-13', ten_ca: 'Full Tối', diem: 'Điểm Mẫu A', han: '21:45 - 02:00',
  cau_hinh: 'Đóng cửa ca tối', giao: 'Cả ca Full Tối', xong: { nguoi: 'Người Mẫu B', luc: '01:30 ngày 14/12 (sau nửa đêm)', thieu: 0 },
  cham: { nguoi: 'Quản Lý Mẫu', luc: '08:15 ngày 14/12 (sau nửa đêm)', diem: 8, xet: '' }, thanh_vien: ['Người Mẫu A', 'Người Mẫu B', 'Người Mẫu C'],
  tep: 1, loai_tep: 'anh', cham_duoc: 1, xet_duoc: 0, ql: 1, diem_chon: [{ d: 10, t: 'Tốt' }, { d: 8, t: 'Khá' }, { d: 5, t: 'Tạm' }, { d: 0, t: 'Chưa đạt' }],
  diem_tu: 10, diem_qly: 8, nhan_xet: 'Còn đèn kho', vi_pham: 0, tien: 0 } };
function moChamCong(bam) {
  return async function (t) {
    await t.goto('http://vgb.thu/cham-cong');
    await t.waitForSelector('[data-ccvdx]');
    if (bam) { await t.click('[data-ccvdx]'); await t.waitForSelector('[data-cvct], .emp .e2'); }
    else await t.$eval('[data-ccvdx]', function (e) { e.scrollIntoView({ block: 'center' }); });
    await t.evaluate(function () { return document.fonts && document.fonts.ready; });
    await t.waitForTimeout(1200);
  };
}
async function moChiTiet(t) {
  await moChamCong(true)(t);
  await t.click('[data-cvct="v2"]');
  await t.waitForSelector('[data-cvxemtep], [data-cvluu]');
  await t.waitForTimeout(1000);
}
var CHUNG = { 'vagabond.cham_cong.cua_toi': CC, 'vagabond.cong_viec.chi_tiet': CT };
module.exports = [
  { ten: 'v806-cham-cong-loi-vao', cho: '.gwrap', mo: moChamCong(false), du_lieu: Object.assign({ 'vagabond.nhan_su.khoi_dong': kd(1), 'vagabond.cong_viec.danh_sach': ds(1) }, CHUNG) },
  { ten: 'v806-da-hoan-thanh-cua-hang', cho: '.gwrap', mo: moChamCong(true), du_lieu: Object.assign({ 'vagabond.nhan_su.khoi_dong': kd(1), 'vagabond.cong_viec.danh_sach': ds(1) }, CHUNG) },
  { ten: 'v806-da-hoan-thanh-nhan-vien', cho: '.gwrap', mo: moChamCong(true), du_lieu: Object.assign({ 'vagabond.nhan_su.khoi_dong': kd(0), 'vagabond.cong_viec.danh_sach': ds(0) }, CHUNG) },
  { ten: 'v806-chi-tiet-ba-nguoi', cho: '.gwrap', mo: moChiTiet, du_lieu: Object.assign({ 'vagabond.nhan_su.khoi_dong': kd(1), 'vagabond.cong_viec.danh_sach': ds(1) }, CHUNG) }
];
