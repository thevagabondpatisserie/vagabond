'use strict';
/* v927: Một mẻ ra được bắt buộc trên phiếu Đề xuất công thức (anh Việt 21/12/2026).
 * Chụp bằng ĐÚNG app_bep.js, giao diện mới, máy chủ giả. Mã, tên, số là dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_927_me_ra.cjs --che-do bat --khung 390x844 --ra /tmp/anh927
 */
function nl(ma, ten, sl) { return { ma: ma, ten: ten, viet: ten, sl: sl, dvt: 'Gram' }; }
function duLieu(me) {
  return { sizes: [], dong: [
    { id: 's0', ten: 'Cốt bánh vani', viet: 'Cốt bánh vani', dvt: 'Gram', dich: '', gram: {}, con: { me: me, dong: [
      nl('NVLT90001', 'Bột mì số 8 Mẫu', 400), nl('NVLT90002', 'Đường cát trắng', 300), nl('NVLT90007', 'Trứng gà tách vỏ Mẫu', 300)] } }] };
}
function phieu(dl) {
  return { message: { name: 'DXCT-26-12-0091', loai: 'Mới', ten_banh: 'Bánh Vani Mẫu', trang_thai: 'Nháp', bom_goc: '', ly_do: '',
    ghi_chu_khai: '', nguoi_de_xuat: 'bep@mau.thu', ten_nguoi_de_xuat: 'Bếp Mẫu', ket_qua: {}, thieu_gia: [], gia: {},
    quyen: { sua: 1, duyet: 0 }, du_lieu: dl, anh_so: [], ai_trang_thai: '', ai_loi: '' } };
}
function dieuChinh() {
  return { message: { name: 'DXCT-26-12-0092', loai: 'Điều chỉnh', ten_banh: 'Cốt bánh vani', trang_thai: 'Nháp', bom_goc: 'BOM-BTPB90001-001',
    ly_do: 'Trước đây chưa trừ rìa cắt bỏ', ghi_chu_khai: '', nguoi_de_xuat: 'bep@mau.thu', ten_nguoi_de_xuat: 'Bếp Mẫu', ket_qua: {}, thieu_gia: [], gia: {},
    quyen: { sua: 1, duyet: 0 }, anh_so: [], ai_trang_thai: '', ai_loi: '',
    du_lieu: { sizes: [], me: 780, dong: [
      { id: 'd1', ma: 'NVLT90001', ten: 'Bột mì số 8 Mẫu', dvt: 'Gram', gram: { '': 400 } },
      { id: 'd2', ma: 'NVLT90002', ten: 'Đường cát trắng', dvt: 'Gram', gram: { '': 300 } },
      { id: 'd3', ma: 'NVLT90007', ten: 'Trứng gà tách vỏ Mẫu', dvt: 'Gram', gram: { '': 300 } }] },
    doi_chieu: { bang: [{ ma: 'NVLT90001', ten: 'Bột mì số 8 Mẫu', cu: 400, moi: 400, kieu: 'giu' }, { ma: 'NVLT90002', ten: 'Đường cát trắng', cu: 300, moi: 300, kieu: 'giu' },
      { ma: 'NVLT90007', ten: 'Trứng gà tách vỏ Mẫu', cu: 300, moi: 300, kieu: 'giu' }], von_cu: 52000, von_moi: 52000, thieu: [],
      me: 1000, me_moi: 780, dvt: 'Gram', ma: 'BTPB90001', ten: 'Cốt bánh vani', gia_ban: 0 } } };
}
var DS = { message: { ds: [
  { name: 'DXCT-26-12-0091', ten_banh: 'Bánh Vani Mẫu', loai: 'Mới', ten_nguoi_de_xuat: 'Bếp Mẫu', modified: '2026-12-21 10:40', trang_thai: 'Nháp' }],
  dem: { tat_ca: 1, 'Nháp': 1 }, con_nua: 0 } };
function du(ct) { return { 'vagabond.de_xuat_cong_thuc.danh_sach': DS, 'vagabond.de_xuat_cong_thuc.chi_tiet': ct }; }
async function moPhieu(t) {
  await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="DXCT"]'); await t.click('[data-go="DXCT"]');
  await t.waitForSelector('#dxChup'); await t.waitForTimeout(400); await t.click('[data-dxmo]'); await t.waitForTimeout(900);
}
async function cuon(t, sel) { await t.evaluate(function (s) { var e = document.querySelector(s); if (e) e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -160); }, sel); await t.waitForTimeout(300); }
function m(ten, d, fn) { return { ten: ten, cho: '.gwrap', du_lieu: d, mo: async function (t) { await t.waitForTimeout(600); await fn(t); await t.waitForTimeout(400); } }; }
module.exports = [
  m('927-1-me-trong', du(phieu(duLieu(0))), async function (t) { await moPhieu(t); await cuon(t, '[data-dxme]'); }),
  m('927-2-me-bang-tong', du(phieu(duLieu(1000))), async function (t) { await moPhieu(t); await cuon(t, '[data-dxme]'); }),
  m('927-3-me-da-can', du(phieu(duLieu(780))), async function (t) { await moPhieu(t); await cuon(t, '[data-dxme]'); }),
  m('927-4-dieu-chinh', du(dieuChinh()), async function (t) { await moPhieu(t); await cuon(t, '.gwrap'); }),
  m('927-5-dieu-chinh-bang', du(dieuChinh()), async function (t) { await moPhieu(t); await t.evaluate(function () { var e = Array.prototype.filter.call(document.querySelectorAll('div'), function (d) { return /^Một mẻ ra được: /.test(d.textContent); })[0]; if (e) e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }),
];
