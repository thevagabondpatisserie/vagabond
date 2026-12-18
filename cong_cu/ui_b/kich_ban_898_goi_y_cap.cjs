'use strict';
/* v898: máy gợi ý cấp cho thành phần phiếu đề xuất công thức (anh Việt 18/12/2026).
 * Chụp bằng ĐÚNG app_bep.js, giao diện mới, máy chủ giả. Mã, tên, số là dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_898_goi_y_cap.cjs --che-do bat --khung 390x844 --ra /tmp/anh898
 */
function dong(id, ma, ten, dich, may, xem, g16) {
  var x = { id: id, ma: ma, ten: ten, dvt: 'Gram', dich: dich, gram: { '16': g16 } };
  if (may) x.dich_may = may;
  if (xem) x.xem_cap = 1;
  if (!ma) x.con = { me: 500, dong: [{ ma: 'NVLT90002', ten: 'Đường cát trắng', sl: 200, dvt: 'Gram' }] };
  return x;
}
function duLieu(daChon) {
  return { sizes: ['16'], dong: [
    dong('a', 'BTPB90001', 'Cốt bông lan vani Mẫu', 'cap1', { dich: 'cap1', chac: 1, ly_do: 'Mã này nằm ở ruột bánh trong 6/6 công thức đang dùng.' }, false, 120),
    dong('b', '', 'Xuân đào confit Mẫu', 'cap1', { dich: 'cap1', chac: 0, ly_do: 'Mã tên gần giống thường nằm ở ruột bánh (3/4 công thức).' }, !daChon, 80),
    dong('c', '', 'Mousse đào Mẫu', 'cap2', { dich: 'cap2', chac: 0, ly_do: 'Đoán theo tên, chưa có công thức cũ để so.' }, !daChon, 260),
    dong('d', 'BTPB90002', 'Glaze gương hồng Mẫu', 'thanh_pham', { dich: 'thanh_pham', chac: 1, ly_do: 'Mã này nằm ở thành phẩm trong 9/10 công thức đang dùng.' }, false, 45),
    dong('e', 'NVLT90007', 'Lá vàng ăn được Mẫu', daChon ? 'thanh_pham' : '', { dich: '', chac: 0, ly_do: 'Máy chưa đoán được, chọn tay.' }, !daChon, 1)] };
}
function phieu(dl) {
  return { message: { name: 'DXCT-26-12-0098', loai: 'Mới', ten_banh: 'Bánh Đào Mẫu', trang_thai: 'Chờ Kế toán', bom_goc: '', ly_do: '',
    ghi_chu_khai: '', nguoi_de_xuat: 'bep@mau.thu', ten_nguoi_de_xuat: 'Bếp Mẫu', ket_qua: {}, thieu_gia: [],
    gia: { '16': { von: 0, ban: 0, ty_le: null, ma_tp: '', ten_tp: '' } },
    quyen: { sua: 1, duyet: 1 }, du_lieu: dl, anh_so: [], ai_trang_thai: '', ai_loi: '' } };
}
var DS = { message: { ds: [
  { name: 'DXCT-26-12-0098', ten_banh: 'Bánh Đào Mẫu', loai: 'Mới', ten_nguoi_de_xuat: 'Bếp Mẫu', modified: '2026-12-18 08:10', trang_thai: 'Chờ Kế toán' }],
  dem: { tat_ca: 1, 'Chờ Kế toán': 1 }, con_nua: 0 } };
function du(ct) { return { 'vagabond.de_xuat_cong_thuc.danh_sach': DS, 'vagabond.de_xuat_cong_thuc.chi_tiet': ct }; }
async function moPhieu(t) {
  await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="DXCT"]'); await t.click('[data-go="DXCT"]');
  await t.waitForSelector('[data-dxmo]'); await t.waitForTimeout(400); await t.click('[data-dxmo]'); await t.waitForTimeout(900);
}
async function cuon(t, sel, i) { await t.evaluate(function (a) { var e = document.querySelectorAll(a[0])[a[1] || 0]; if (e) e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -80); }, [sel, i]); await t.waitForTimeout(300); }
function m(ten, d, fn) { return { ten: ten, cho: '.gwrap', du_lieu: d, mo: async function (t) { await t.waitForTimeout(600); await fn(t); await t.waitForTimeout(400); } }; }
module.exports = [
  m('898-1-tom-tat', du(phieu(duLieu(false))), async function (t) { await moPhieu(t); await t.evaluate(function () { var e = [].slice.call(document.querySelectorAll('.sec')).filter(function (x) { return x.textContent === 'Thành phần'; })[0]; if (e) e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -70); }); await t.waitForTimeout(300); }),
  m('898-2-dong-vang', du(phieu(duLieu(false))), async function (t) { await moPhieu(t); await cuon(t, '[data-dxxemcap]'); }),
  m('898-3-bam-chip', du(phieu(duLieu(false))), async function (t) { await moPhieu(t); await cuon(t, '[data-dxxemcap]'); await t.click('[data-dxxemcap] [data-dxdich$="|cap1"]'); await t.waitForTimeout(400); await cuon(t, '[data-dxdich$="|cap1"]', 3); }),
  m('898-4-tao-bi-chan', du(phieu(duLieu(false))), async function (t) { await moPhieu(t); await t.evaluate(function () { var b = document.getElementById('dxTao'); if (b) b.click(); }); await t.waitForTimeout(500); }),
];
