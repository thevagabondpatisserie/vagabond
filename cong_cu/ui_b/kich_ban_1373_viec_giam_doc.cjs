/* v1373: Việc cần làm lọc Hồ sơ thanh toán trên điện thoại: dấu X của chip hiện đủ, không nút nào che. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1373_viec_giam_doc.cjs */
'use strict';
var N = 'Chờ giám đốc';
function v(ma, phu, tien) { return { loai: 'ho_so_tt', phieu_chi: 0, ma: ma, nhom: N, phu: phu, tien: tien, ngay: '2026-12-31', tt: 'cho_duyet', nhan_tt: 'chờ duyệt', mau: '#c77700' }; }
var DS = [v('APP-270101-000901', 'Nhà cung cấp thử A', 1250000), v('APP-270101-000902', 'Nhà cung cấp thử B', 860000)];
module.exports = [{ ten: 'viec-giam-doc', cho: '.gwrap',
  du_lieu: { 'vagabond.viec_can_lam.danh_sach': { message: { ds: DS, tong: 2, vai_chinh: 'Giám đốc', so_dich_danh: 0,
    chip_loai: [{ k: 'ho_so_tt', ten: 'Hồ sơ thanh toán', ic: '🏦' }], chip_trang_thai: [{ k: 'cho_duyet', ten: 'chờ duyệt' }],
    dem_loai: { ho_so_tt: 2 }, dem_trang_thai: { cho_duyet: 2 } } } },
  mo: async function (t) {
    await t.goto(new URL(t.url()).origin + '/viec-can-lam'); await t.waitForSelector('[data-v]', { timeout: 15000 });
    await t.evaluate(function () { document.querySelector('[data-l="ho_so_tt"]').click(); }); await t.waitForSelector('.lcg-dx'); await t.waitForTimeout(600);
  },
  kiem: async function (t) {
    return t.evaluate(function () {
      var loi = [], x = document.querySelector('.lcg-dx'), h = x.closest('.cuon-ngang').getBoundingClientRect(), q = x.getBoundingClientRect();
      var tren = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2);
      if (q.right > h.right + 0.5) loi.push('dấu X lọt ra ngoài hàng ' + Math.round(q.right - h.right) + ' điểm');
      if (!tren || !x.contains(tren)) loi.push('dấu X bị che');
      if (q.width < 44 || q.height < 44) loi.push('dấu X nhỏ hơn 44 điểm');
      return loi;
    });
  } }];
