'use strict';
/* v1055: báo giá có Ngày giao bánh, máy tự tính thuế; hộp Tạo hợp đồng nói mức thuế và giá trị. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1055_thue_bao_gia.cjs --che-do bat --khung 390x844 --ra /tmp/anh1055
 */
function dong(ten, gia, thue) { return { loai: 'Món', ten_mon: ten, dvt: 'hộp', so_luong: 50, don_gia: gia, chiet_khau: 0, thue_pt: thue, thue_goc: 0, thanh_tien: 50 * gia }; }
var TO = { name: 'VGB-PQ-261225-000999', trang_thai: 'Nháp', ten: 'Báo giá tiệc đầu năm', ten_khach: 'CÔNG TY MẪU', khach_hang: 'KH-MAU',
  ngay_bao_gia: '2026-12-25', ngay_giao: '', hieu_luc_ngay: 30, hieu_luc_den: '2027-01-24', gia_da_gom_vat: 0, song_ngu: 0, kieu_thue: 'Theo từng dòng',
  thue_pt: 8, thue_goc: 0, thue_phi_giao_pt: 0, thue_phi_goc: 0, phi_giao: 0, chiet_khau_pt: 0, kieu_ck: '', dat_coc_pt: 50, phien_ban: 1,
  tam_tinh: 12500000, thue_tien: 1000000, tong_cong: 13500000, dat_coc_tien: 6750000, dong: [dong('Hộp bánh mẫu', 250000, 8)], dich_vu: [], moc: [] };
var DUYET = Object.assign({}, TO, { trang_thai: 'Khách duyệt', khoa: 1, ly_do_khoa: 'Khách đã cầm bản này.', ngay_giao: '2027-01-05',
  tom_tat_thue: { theo_muc: [{ thue_pt: 8, tien_hang: 12500000, tien_thue: 1000000 }], tien_hang: 12500000, tien_thue: 1000000, tong_cong: 13500000 } });
function du(to) {
  return { 'vagabond.bao_gia.cai_dat': { message: { trang_thai: ['Nháp', 'Đã gửi khách', 'Khách duyệt'], chip_hieu_luc: [7, 15, 30], chip_vat: [0, 8, 10], thue_8_den: '2026-12-31', duoc_sua: true, mau_in: [], phan_loai: [], mac_dinh: {} } },
    'vagabond.bao_gia.danh_sach': { message: { dem: { tat_ca: 1, nhap: 1 }, ds: [Object.assign({ con_ngay: 30 }, to)] } },
    'vagabond.bao_gia.chi_tiet': { message: to }, 'vagabond.bao_gia.lich_su': { message: { goc: to.name, so_vong: 1, ds: [] } },
    'vagabond.bao_gia.goi_y_hop_dong': { message: { ngay: '2026-12-28', viet_tat: 'MAU', loai: 'HDMB', nguoi_ky_a: 'Người Ký Mẫu', chuc_vu_ky_a: 'Giám đốc', chuc_vu_ky_b: 'Giám đốc',
      ngay_giao: '2027-01-05', tu_10: '2027-01-01', tong_bao_gia: 13500000, tong_truoc: 13500000, tong_sau: 13750000 } } };
}
async function moTo(t, to) {
  t.setDefaultTimeout(8000);
  await t.click('.gt[data-nhom="BH"]');
  await t.waitForSelector('[data-go="HDG"]', { timeout: 8000 });
  await t.click('[data-go="HDG"]');
  await t.click('[data-k="BG"]');
  await t.click('text=' + to.ten);
  await t.waitForTimeout(600);
}
async function sua(t, ngay) {
  await moTo(t, TO);
  await t.click('#bgSua');
  await t.waitForSelector('#bgf_ngay_giao');
  if (ngay) { await t.fill('#bgf_ngay_giao', ngay); await t.dispatchEvent('#bgf_ngay_giao', 'change'); }
  await t.evaluate(function () { document.getElementById('bgf_ngay_giao').scrollIntoView({ block: 'start' }); window.scrollBy(0, -120); });
  await t.waitForTimeout(500);
}
/* Khối dòng món: chiết khấu tiền, dòng phí, tờ song ngữ. */
var NHIEU = Object.assign({}, TO, { song_ngu: 1, dong: [
  Object.assign(dong('Hộp bánh mẫu có cái tên khá dài', 1250000, 8), { kieu_ck: 'So tien', chiet_khau: 1500000, ck_tien_dong: 1500000, thanh_tien: 61000000 }),
  Object.assign(dong('Phí dựng quầy', 500000, 10), { loai: 'Phí', dvt: 'lần', so_luong: 1, thanh_tien: 500000 })] });
async function xemDong(t, to) {
  await moTo(t, to);
  await t.click('#bgSua');
  await t.waitForSelector('#dg_0_ten_mon');
  await t.evaluate(function () { document.getElementById('dg_0_ten_mon').scrollIntoView({ block: 'start' }); window.scrollBy(0, -130); });
  await t.waitForTimeout(500);
}
module.exports = [
  { ten: '1055-4-dong-mon', cho: '.gwrap', du_lieu: du(TO), mo: async function (t) { await xemDong(t, TO); } },
  { ten: '1055-5-nhieu-dong', cho: '.gwrap', du_lieu: du(NHIEU), mo: async function (t) { await xemDong(t, NHIEU); } },
  { ten: '1055-1-chua-ngay', cho: '.gwrap', du_lieu: du(TO), mo: async function (t) { await sua(t, ''); } },
  { ten: '1055-2-giao-2027', cho: '.gwrap', du_lieu: du(TO), mo: async function (t) { await sua(t, '2027-01-05'); } },
  { ten: '1055-3-hop-dong', cho: '.gwrap', du_lieu: du(DUYET), mo: async function (t) {
    await moTo(t, DUYET);
    await t.click('#bgMenu');
    await t.click('text=Chốt thành hợp đồng');
    await t.waitForSelector('#hdThue');
    await t.evaluate(function () { document.getElementById('hdThue').scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } }
];
