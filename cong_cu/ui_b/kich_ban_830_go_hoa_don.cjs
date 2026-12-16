/* v830: màn Duyệt phiếu chi có khối "Hoá đơn đã nối" và nút Gỡ hoá đơn đã nối, chụp bằng
 * ĐÚNG app_bep.js với giao diện mới và máy chủ giả. Phiếu giả nối 3 hoặc 60 hoá đơn.
 * Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_830_go_hoa_don.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh830
 */
'use strict';
function phieu(n) {
  var refs = [];
  for (var i = 1; i <= n; i++) refs.push({ reference_doctype: 'Purchase Invoice', reference_name: 'HDM-26-11-' + String(i).padStart(4, '0'), allocated_amount: n > 3 ? 90000 : [1200000, 1650000, 800000][i - 1] });
  return { name: 'APP-261105-000999', doctype: 'Payment Entry', docstatus: 1, payment_type: 'Pay', party_type: 'Supplier', party: 'NCC-MAU',
    party_name: 'Hộ kinh doanh Mẫu', paid_amount: refs.reduce(function (t, r) { return t + r.allocated_amount; }, 0), posting_date: '2026-11-05',
    workflow_state: 'Đã duyệt - Đã ghi sổ', mode_of_payment: 'Chuyển khoản', paid_from: '1121 - Ngân hàng mẫu', owner: 'ketoan@vagabond.thu',
    custom_loai_chi: 'Thanh toán công nợ NCC', vgb_lan_can_coc: '{"CC-mau":{}}', references: refs };
}
function duLieu(n) {
  var pe = phieu(n);
  return {
    'frappe.client.get_list': function (t) {
      if (t && t.doctype === 'Payment Entry') return { message: [{ name: pe.name, party: pe.party, party_name: pe.party_name, party_type: 'Supplier', payment_type: 'Pay',
        paid_amount: pe.paid_amount, posting_date: pe.posting_date, workflow_state: pe.workflow_state, custom_loai_chi: pe.custom_loai_chi }] };
      return { message: [] };
    },
    'frappe.client.get': function (t) { return t && t.doctype === 'Payment Entry' ? { message: pe } : { message: {} }; },
    'vagabond.coc_app.go_duoc': { message: { rows: pe.references.map(function (r) { return { hoa_don: r.reference_name, tien: r.allocated_amount }; }) } }
  };
}
async function moPhieu(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="PAY"]');
  await t.click('[data-go="PAY"]');
  await t.waitForSelector('[data-s="Đã xử lý"]', { timeout: 10000 });
  await t.click('[data-s="Đã xử lý"]');
  await t.waitForSelector('[data-n="APP-261105-000999"]', { timeout: 10000 });
  await t.click('[data-n="APP-261105-000999"]');
  await t.waitForSelector('#pvGoHd', { timeout: 10000 });
  await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'v830-phieu-3-to', cho: '.gwrap', du_lieu: duLieu(3), mo: moPhieu },
  { ten: 'v830-phieu-60-to', cho: '.gwrap', du_lieu: duLieu(60), mo: moPhieu },
  { ten: 'v830-hop-chon-to', cho: '.gwrap', du_lieu: duLieu(3), mo: async function (t) { await moPhieu(t); await t.click('#pvGoHd'); await t.waitForSelector('[data-hc]'); await t.waitForTimeout(300); } }
];
