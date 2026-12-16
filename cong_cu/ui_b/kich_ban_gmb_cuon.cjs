/* Bảng Gọi món tại bàn có đơn dài (13 món): danh sách phải cuộn được và nút
 * "Nhận đơn và in phiếu pha chế" phải bấm được. Dữ liệu giả, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_gmb_cuon.cjs --che-do bat \
 *     --khung 390x844,1366x768 --ra /tmp/gmb --app <bản app_bep.js có window.__gmbThu>
 *
 * gmbMoDs nằm trong closure của app_bep.js: cần bản ghép có thêm một dòng
 *   window.__gmbThu = function (ds) { GMB_DIEM = 'TCV'; GMB_DS = ds; ...; gmbMoDs(); };
 * ngay trước "function gmbMoDs() {" (chỉ dùng để chụp, không đưa lên site).
 */
'use strict';
function don(ma, ban, n) {
  var mon = [];
  for (var i = 0; i < n; i++) {
    mon.push({ ma: 'MON-GIA-' + i, ten: 'Món giả số ' + (i + 1) + (i % 3 === 0 ? ', Đá/Iced cỡ lớn có tên dài' : ''), sl: 1 + (i % 2),
      nhom: 'Bánh', anh: '', tc: i % 4 === 1 ? ['50% đường', 'Thêm sữa'] : [] });
  }
  return { ma: ma, ban: ban, phut: 5, so_mon: n, tam_tinh: 1220000, mon: mon, ghi_chu: 'Ghi chú giả của khách', ten_goi: '' };
}
async function moBang(t, ds) {
  await t.evaluate(function (ds) {
    window.__gmbThu(ds);
  }, ds);
  await t.waitForSelector('#gmbSheet [data-gmbnhan]');
  await t.waitForTimeout(300);
}
module.exports = [
  { ten: 'gmb-mot-don-dai', mo: function (t) { return moBang(t, [don('GMB-GIA-1', 'SFL1', 13)]); } },
  { ten: 'gmb-hai-don', mo: function (t) { return moBang(t, [don('GMB-GIA-1', 'SFL1', 13), don('GMB-GIA-2', 'T2', 3)]); } },
  { ten: 'gmb-cuon-cuoi', mo: async function (t) {
    await moBang(t, [don('GMB-GIA-1', 'SFL1', 13)]);
    await t.evaluate(function () { var s = document.querySelector('#gmbSheet .shl') || document.querySelector('#gmbSheet .shb'); s.scrollTop = 99999; });
    await t.waitForTimeout(300);
  } }
];
