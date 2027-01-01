/* v1364: màn Điểm bán có số phút chờ trước khi báo nhóm Zalo; dải báo bàn khi vừa tắt chuông. Máy chủ giả, tên bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1364_bao_ban.cjs --che-do bat --khung 390x844 --ra /tmp/anh1364
 */
'use strict';
var DL = { 'vagabond.diem_ban.danh_sach': { message: { sua_duoc: 1, kho_tang: [], nguon_co_san: ['Tại chỗ', 'Mang về'], goi_y: {}, nguoi_dung: [{ user: 'a@vi-du.test', ten: 'Nhân viên Một' }, { user: 'b@vi-du.test', ten: 'Nhân viên Hai' }],
  diem: [{ ma: 'D1', quay: 'D1', co_quay: 1, ten: 'Điểm Mẫu Một', ten_ngan: 'Điểm Mẫu', nguon: ['Tại chỗ', 'Mang về'], bat: 1, nhan_vien: ['a@vi-du.test', 'b@vi-du.test'], bang_gia: '' }] } } };
function man(ten, phut) {
  return { ten: ten, cho: '.gwrap', du_lieu: DL, mo: async function (t) {
    await t.fill('.vgbtim', 'điểm bán'); await t.waitForSelector('#vgbKQ [data-go="CDDB"]'); await t.click('#vgbKQ [data-go="CDDB"]');
    await t.waitForSelector('[data-dbmo="0"]'); await t.click('[data-dbmo="0"]');
    await t.waitForSelector('[data-dbphut]');
    if (phut !== 3) await t.click('[data-dbphut="' + phut + '"]');
    await t.waitForTimeout(300);
    await t.$eval('[data-dbphut]', function (o) { o.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(200);
  }, kiem: async function (t) {
    return t.evaluate(function () {
      var loi = [];
      if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
      document.querySelectorAll('[data-dbphut]').forEach(function (o) { var r = o.getBoundingClientRect(); if (r.height < 43.5) loi.push(o.textContent + ' cao ' + r.height); if (r.right > innerWidth) loi.push(o.textContent + ' ra ngoài màn'); });
      return loi;
    });
  } };
}
module.exports = [man('1364-3-phut', 3), man('1364-bao-ngay', 0),
  { ten: '1364-tat-chuong', cho: '.gwrap', du_lieu: { 'vagabond.ca_quay.tinh_trang': { message: { dang_mo: null } }, 'vagabond.ban_hang.pos_ds_bill': { message: { bill: [], tam_cu: [] } },
    'vagabond.ban_hang.cau_hinh_ban_hang': { message: { quay: [{ ma: 'D1', quay: 'D1', ten: 'Điểm Mẫu Một', ten_ngan: 'Điểm Mẫu', tai_cho: 'Tại chỗ', mang_ve: 'Mang về' }], nguon: [{ v: 'Tại chỗ', pt: ['Tiền mặt'] }], pt: [{ v: 'Tiền mặt', ten: 'Tiền mặt' }], tien_to: { D1: 'D1' } } },
    'vagabond.goi_mon_ban.dem_cho': { message: { so: 0, ds: [], ly_do: [], tro_giup: [{ ma: 'GNV-GIA-1', ban: '5', diem: 'D1', ten_diem: 'Điểm Mẫu', ly_do: 'Xin tính tiền', chi_tiet: '', phut: 1 }] } } },
    mo: async function (t) {
      await t.click('.gt[data-nhom="TN"]'); await t.waitForSelector('[data-go="POS"]'); await t.click('[data-go="POS"]'); await t.waitForTimeout(500);
      if (!(await t.$('#posSdt'))) await t.click('text=Điểm Mẫu Một');
      await t.waitForSelector('[data-gmbchuong]', { timeout: 8000, state: 'attached' }); await t.click('[data-gmbchuong]'); await t.waitForTimeout(500);
    } }];
