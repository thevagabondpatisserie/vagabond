/* v930 Chi tiết vận đơn: nút "Đã lấy bánh, bắt đầu giao" (chưa rời tiệm) và dòng "Rời tiệm lúc"
 * + nút "Chép link theo dõi gửi khách" (đã rời tiệm). Dữ liệu bịa, máy chủ giả.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_930_theo_doi_giao.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh930
 */
'use strict';
function vd(them) {
  var d = { name: 'VD-THU-1', ma_don: 'VGB2612D0042', khach: 'Khách Thử', kenh: 'Shipper nội bộ', trang_thai: 'Đang giao',
    shipper: 'thu.nghiem@vagabond.thu', dia_chi: '12 Đường Mẫu, Phường Thử', tag_gio: '14h - 16h', ngay_giao: '2026-12-22',
    mon: [{ ma_hang: 'CRO-THU', ten: 'Bánh Thử', so_luong: 4, gia: 0 }], tien_thu_ho: 0, roi_bep_luc: null };
  for (var k in them) d[k] = them[k];
  return d;
}
function man(ten, d) {
  return { ten: ten, cho: '.gwrap',
    du_lieu: { 'vagabond.van_don.danh_sach': { message: [d] }, 'vagabond.van_don.bo_loc': { message: {} },
      'vagabond.van_don.ds_shipper': { message: [] }, 'vagabond.van_don.ds_diem_pickup': { message: [] },
      'frappe.client.get': { message: d } },
    mo: async function (t) {
      await t.fill('.vgbtim', 'vận đơn');
      await t.waitForSelector('#vgbKQ .hub');
      await t.evaluate(function () {
        var h = Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf('Vận đơn') >= 0; })[0];
        h.click();
      });
      await t.waitForSelector('.vdhub');
      await t.click('.vdhub');
      await t.waitForSelector('[data-vdbuoc]');
      await t.waitForTimeout(500);
      await t.evaluate(function () { var b = document.querySelector('[data-va="batdau"],[data-va="linktd"]'); if (b) b.scrollIntoView({ block: 'center' }); });
      await t.waitForTimeout(300);
    },
    kiem: async function (t) {
      return t.evaluate(function () {
        var loi = [];
        ['batdau', 'linktd'].forEach(function (k) {
          var b = document.querySelector('[data-va="' + k + '"]');
          if (b && b.getBoundingClientRect().height < 44) loi.push(k + ' thấp ' + Math.round(b.getBoundingClientRect().height));
        });
        return loi;
      });
    } };
}
module.exports = [man('chua-roi-tiem', vd({})), man('da-roi-tiem', vd({ roi_bep_luc: '2026-12-22 13:55:00' }))];
