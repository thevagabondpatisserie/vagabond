/* v1220 Nhắc sinh nhật: thẻ kịch bản ở màn Tin Zalo tự động. ĐÚNG app_bep.js, máy chủ giả, số bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1220_sinh_nhat.cjs --che-do bat --khung 390x844 --ra /tmp/anh1220
 */
'use strict';
function the(sn, them) {
  return Object.assign({ ma: 'nhac_sinh_nhat', ten: 'Nhắc sinh nhật sắp tới', km: 0, bat: 0, san_sang: 1, ly_do: '', ma_mau: '900001', mau_trang_thai: 'Đã duyệt', mau_duyet: 1, mau_gia: '', mau_ly_do: '', so_ngay: 14,
    giai_thich: 'Nhắc khách trước sinh nhật và đúng ngày, kèm tên bánh còn nhận đặt. Khách đã đặt bánh thì tự dừng.', tham_so: ['ten_khach', 'ngay_sinh_nhat', 'so_ngay_con', 'goi_y_banh'], kieu: '', nhan_ngay: '', nhan_nhac: '',
    do_hieu_qua: 1, doi_chung: 10, tran_ngay: 300, gio_tu: 8, gio_den: 20, ket_qua_luot: '', dem: {}, can_ctkm: 0, ctkm: '', cau_bat: '', sinh_nhat: sn }, them);
}
function P(k) { return { 'vagabond.zalo_kich_ban.ds_kich_ban': { message: { ok: 1, kich_ban: [k], ds: [k], sua: 1, quyen_sua: 1, han_muc: {} } } }; }
async function mo(t) {
  await t.fill('.vgbtim', 'zalo tự động'); await t.waitForSelector('#vgbKQ .hub'); await t.click('#vgbKQ .hub >> text=/Zalo tự động/'); await t.waitForSelector('[data-crmzlsn]'); await t.waitForTimeout(400);
  await t.$eval('[data-crmzlsn]', function (o) { o.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(200);
}
function kiem(t) {
  return t.evaluate(function () {
    var loi = []; if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
    document.querySelectorAll('[data-crmzlmp],#crmZlMoc').forEach(function (o) { var r = o.getBoundingClientRect(); if (r.height < 43.5) loi.push((o.id || o.textContent) + ' cao ' + r.height); });
    return loi;
  });
}
var MP = the({ nac: 'mo_phong', moc: '14, 7, 3, 0', mp_nhac: 46, mp_bo: 18, n_nhan: 0, n_dc: 0 });
var CHAY = the({ nac: 'chay', moc: '14, 7, 3, 0', mp_nhac: 46, mp_bo: 18, n_nhan: 240, n_dc: 36, tl_nhan: 21.5, tl_dc: 13.9, du: 1, lai_them: 3150000 }, { bat: 1 });
module.exports = [
  { ten: '1220-1-mo-phong', cho: '.gwrap', du_lieu: P(MP), mo: mo, kiem: kiem },
  { ten: '1220-2-tu-chay', cho: '.gwrap', du_lieu: P(CHAY), mo: mo, kiem: kiem },
  { ten: '1220-3-cai-dat', cho: '.gwrap', du_lieu: P(MP), mo: async function (t) { await mo(t); await t.click('[data-crmzlcd]'); await t.waitForSelector('#crmZlMoc'); await t.waitForTimeout(400); await t.$eval('#crmZlMoc', function (o) { o.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(200); }, kiem: kiem }
];
