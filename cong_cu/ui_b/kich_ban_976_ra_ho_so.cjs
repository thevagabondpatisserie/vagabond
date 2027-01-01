/* v976: thẻ "Hệ thống đã rà" trên Việc cần làm và màn Rà hồ sơ chờ duyệt, chụp bằng ĐÚNG
 * app_bep.js với giao diện mới và máy chủ giả. Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_976_ra_ho_so.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh976
 */
'use strict';
function hs(so, ten, tien, muc, them) {
  return Object.assign({ ma: 'APP-261221-000' + so, ten: ten, loai: 'NCC', loai_nhan: 'Công nợ nhà cung cấp', tien: tien, so_khoan: 2, ngay: '2026-12-21',
    muc: muc, nhan: { 'Dat': 'Nên duyệt', 'Can xem': 'Cần xem', 'Bi chan': 'Chưa nên duyệt' }[muc], ly: [], nhac: [], tien_ra: 'roi', ky_duoc: 1, sinh_hd: 0, dau: 'x' }, them || {});
}
var ROWS = [
  hs(901, 'CÔNG TY BỘT MÌ MẪU', 3590000, 'Bi chan', { tien_ra: 'chua', ly: [{ muc: 'Bi chan', cau: 'Số tài khoản nhận chưa khai cho nhà cung cấp này.' }] }),
  hs(902, 'CÔNG TY TNHH THƯƠNG MẠI RAU QUẢ VÀ THỰC PHẨM MẪU', 7000000, 'Can xem', { ly: [{ muc: 'Can xem', cau: 'Thu mua đã duyệt lệch giá ngày 31/12/2026. Cao hơn phiếu nhập 200.000 đ: Bơ mẫu 180.000 đ, Kem mẫu 20.000 đ. Hoá đơn HDM-26-12-0999: 7.000.000 đ, phiếu nhập 6.800.000 đ (chưa tính 1 món phiếu nhập chưa ghi giá).' }, { muc: 'Can xem', cau: 'Bơ mẫu tăng giá 14% so lần mua 01/12/2026, dòng này chênh 250.000 đ.' }], nhac: ['Nấm mẫu: phiếu nhập chưa ghi giá (0 đ), hoá đơn 210.000 đ, bằng giá lần mua 20/11/2026.', 'Người lập và người ký cấp kế toán là một người.'] }),
  hs(903, 'CÔNG TY SỮA MẪU', 12480000, 'Dat', {}),
  hs(904, 'Nhân viên Mẫu', 1650000, 'Dat', { loai: 'Hoan ung', loai_nhan: 'Hoàn ứng không hoá đơn', sinh_hd: 1, tien_ra: 'chua', nhac: ['Khoản này không có hoá đơn, chỉ có ảnh chuyển khoản.'] }),
  hs(905, 'CÔNG TY NƯỚC MẪU', 820000, 'Dat', { so_khoan: 1 }),
  hs(906, 'CÔNG TY TRỨNG MẪU', 2150000, 'Dat', {}),
  hs(907, 'CÔNG TY BAO BÌ MẪU', 4300000, 'Dat', { tien_ra: 'chua' })
];
function duLieu(rows) {
  var ds = rows.map(function (r) {
    return { loai: 'ho_so_tt', ma: r.ma, nhom: 'Chờ giám đốc duyệt', phu: r.ten, tien: r.tien, ngay: r.ngay, tt: 'tre_hen', nhan_tt: 'trễ hẹn', mau: '#c0392b' };
  });
  return {
    'vagabond.viec_can_lam.danh_sach': { message: { ds: ds, tong: ds.length, vai_chinh: 'Giám đốc', chip_loai: [], chip_trang_thai: [], dem_loai: {}, dem_trang_thai: {} } },
    'vagabond.ra_app.ds': { message: { rows: rows, tong: 0, moi_luot: 5 } }
  };
}
async function viec(t) {
  await t.goto('http://vgb.thu/viec-can-lam');
  await t.waitForSelector('#raMo .btn', { timeout: 10000 });
  await t.waitForTimeout(500);
}
async function ra(t) { await viec(t); await t.click('#raMo .btn'); await t.waitForSelector('[data-ramuc], .emp', { timeout: 10000 }); await t.waitForTimeout(500); }
async function mo(t) { await ra(t); await t.evaluate(function () { Array.prototype.forEach.call(document.querySelectorAll('[data-ra="mo"]'), function (e) { e.click(); }); document.querySelector('[data-rathe$="902"]').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); }
module.exports = [
  { ten: 'v976-mo-ly-do', cho: '.gwrap', du_lieu: duLieu(ROWS), mo: mo },
  { ten: 'v976-tim', cho: '.gwrap', du_lieu: duLieu(ROWS), mo: async function (t) { await ra(t); await t.fill('#raTim', 'rau qua'); await t.waitForTimeout(300); } },
  { ten: 'v976-viec-can-lam', cho: '.gwrap', du_lieu: duLieu(ROWS), mo: viec },
  { ten: 'v976-ra-ho-so', cho: '.gwrap', du_lieu: duLieu(ROWS), mo: ra },
  { ten: 'v976-ra-cuoi', cho: '.gwrap', du_lieu: duLieu(ROWS), mo: async function (t) { await ra(t); await t.evaluate(function () { var e = document.querySelectorAll('.hub[data-ra]'); e[e.length - 1].scrollIntoView({ block: 'end' }); }); await t.waitForTimeout(300); } },
  { ten: 'v976-hoi-lai', cho: '.gwrap', du_lieu: duLieu(ROWS), mo: async function (t) { await ra(t); await t.click('#raCaNhom'); await t.waitForTimeout(500); } }
];
