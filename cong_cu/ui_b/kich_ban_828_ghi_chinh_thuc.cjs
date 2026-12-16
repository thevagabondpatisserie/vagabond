/* v828 Ghi chính thức hàng loạt người thử việc từ iPOS. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_828_ghi_chinh_thuc.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh828
 */
'use strict';
function r(ma, ten, bp, tt, vao, het, ngay, cach, kq, ly) {
  return { ho_so: ma, ho_ten: ten, bo_phan: bp, tv_ipos: tt, vao: vao, het: het, ngay: ngay, cach: cach, kq: kq, ly_do: ly || '' };
}
var KQ = { message: {
  hom_nay: '2026-12-16', so_ngay: 60, dem: { se_ghi: 4, chua_toi: 1, loi: 1 },
  ten_cach: { ipos: 'Theo ngày hết thử việc iPOS', vao_lam: 'Vào làm cộng 60 ngày' },
  dong: [
    r('HS-1', 'Người Mẫu An', 'Sales', 'Đang thử việc', '2026-05-12', '2026-07-11', '2026-07-12', 'ipos', 'se_ghi'),
    r('HS-2', 'Người Mẫu Bình', 'Bếp Pastry', 'Chưa rõ', '2026-06-29', '', '2026-08-28', 'vao_lam', 'se_ghi'),
    r('HS-3', 'Người Mẫu Châu', 'Bếp Baker', 'Chưa rõ', '2026-07-01', '', '2026-08-30', 'vao_lam', 'se_ghi'),
    r('HS-4', 'Người Mẫu Dũng', 'Giao hàng', 'Đang thử việc', '2026-07-20', '', '2026-09-18', 'vao_lam', 'se_ghi'),
    r('HS-5', 'Người Mẫu Em', 'Phục vụ', 'Đang thử việc', '2026-11-20', '', '2027-01-19', 'vao_lam', 'chua_toi', 'Chính thức từ 19/01/2027, sau hôm nay nên chưa ghi.'),
    r('HS-6', 'Người Mẫu Giang', '', 'Chưa rõ', '', '', '', '', 'loi', 'Thiếu ngày vào làm và ngày hết thử việc. Ghi nhận tay ở ô Nhân viên.')
  ] } };
var NV = { message: { dong: [], hom_nay: '2026-12-16', chuyen_ho_so: 1, ghi_nhan_tv: 1 } };
function mo(cao) {
  return async function (t) {
    await t.setViewportSize({ width: 390, height: cao });
    await t.goto('http://vgb.thu/nhan-vien');
    await t.waitForSelector('[data-nvtct]');
    await t.click('[data-nvtct]');
    await t.waitForSelector('[data-tctkq]');
    await t.evaluate(function () {
      var dam = {};
      document.querySelectorAll('body *').forEach(function (e) { dam[getComputedStyle(e).fontWeight] = 1; });
      return Promise.all(Object.keys(dam).map(function (w) { return document.fonts.load(w + ' 16px "Be Vietnam Pro"', 'Tiếng Việt'); }));
    });
    await t.evaluate(function () { return document.fonts && document.fonts.ready; });
    await t.waitForTimeout(1000);
  };
}
module.exports = [
  { ten: 'v828-ghi-chinh-thuc', cho: '.gwrap', mo: mo(2200), du_lieu: { 'vagabond.thu_viec.chay_thu_ct': KQ, 'vagabond.thu_viec.nhan_vien': NV } }
];
