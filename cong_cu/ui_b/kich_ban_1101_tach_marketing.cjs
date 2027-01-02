/* v1101: máy chụp trang chủ và hai phân hệ Khách hàng, Marketing bằng vai gói Sales và gói Marketing.
 *
 *   chạy hai lượt, mỗi lượt một vai (chup.cjs nhận vai cho cả lượt):
 *   node cong_cu/ui_b/chup.cjs --vai sales --ra /tmp/anh --che-do bat --khung 390x844 --kich-ban <tệp chỉ giữ cảnh vai sales>
 */
'use strict';
async function cao(t) {
  var h = await t.evaluate(function () { var v = document.getElementById('vgbBody'); return v ? v.scrollHeight - v.clientHeight : 0; }), s = t.viewportSize();
  if (h > 0) { await t.setViewportSize({ width: s.width, height: Math.min(s.height + h + 8, 3600) }); await t.waitForTimeout(300); }
}
async function hub(t, k) { await t.click('.gt[data-nhom="' + k + '"]'); await t.waitForSelector('#vgbBack'); await t.waitForTimeout(300); await cao(t); }
module.exports = [
  { ten: 'v1101-sales-trang-chu', cho: '.gwrap', vai: 'sales', mo: async function (t) { await cao(t); } },
  { ten: 'v1101-sales-khach-hang', cho: '.gwrap', vai: 'sales', mo: async function (t) { await hub(t, 'KHG'); } },
  { ten: 'v1101-marketing-trang-chu', cho: '.gwrap', vai: 'marketing', mo: async function (t) { await cao(t); } },
  { ten: 'v1101-marketing-phan-he', cho: '.gwrap', vai: 'marketing', mo: async function (t) { await hub(t, 'MKT'); } }
];
