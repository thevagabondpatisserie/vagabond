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
/* Chị Dung 16/12: phiếu trả trước bị gỡ hết hoá đơn trên Desk, không còn dòng tham
 * chiếu nào, chỉ còn câu diễn giải của màn Trả trước NCC. */
function phieuMatNeo() {
  var pe = phieu(0);
  pe.paid_amount = 3650000;
  pe.vgb_lan_can_coc = '';
  pe.remarks = 'Trả trước 3.650.000 đ cho đơn mua DMH-26-12-0999 (Hộ kinh doanh Mẫu), tổng giá trị đơn 7.300.000 đ.';
  return pe;
}
var XEM = { la_tra_truoc: 1, payment_entry: 'APP-261105-000999', ncc: 'NCC-MAU', ten_ncc: 'Hộ kinh doanh Mẫu', tien: 3650000,
  con_coc: 3650000, don_mua: ['DMH-26-12-0999'], sao_ke: ['ACC-BTN-2026-0999'], can_noi_sao_ke: 0, so_unc: 1, da_can: [],
  hoa_don: [{ name: 'HDM-26-12-0999', bill_no: '0000999', ngay: '2026-12-12', tong: 3650000, con_no: 3650000, cung_don: 1 }], nhap: [] };
function duLieu(n, pe) {
  pe = pe || phieu(n);
  return {
    'frappe.client.get_list': function (t) {
      if (t && t.doctype === 'Payment Entry') return { message: [{ name: pe.name, party: pe.party, party_name: pe.party_name, party_type: 'Supplier', payment_type: 'Pay',
        paid_amount: pe.paid_amount, posting_date: pe.posting_date, workflow_state: pe.workflow_state, custom_loai_chi: pe.custom_loai_chi }] };
      return { message: [] };
    },
    'frappe.client.get': function (t) { return t && t.doctype === 'Payment Entry' ? { message: pe } : { message: {} }; },
    'vagabond.coc_app.tra_truoc_xem': { message: pe.remarks ? XEM : { la_tra_truoc: 0 } },
    'vagabond.coc_app.go_duoc': { message: { rows: pe.references.map(function (r) { return { hoa_don: r.reference_name, tien: r.allocated_amount }; }) } }
  };
}
async function moPhieu(t, cho) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="PAY"]');
  await t.click('[data-go="PAY"]');
  await t.waitForSelector('[data-s="Đã xử lý"]', { timeout: 10000 });
  await t.click('[data-s="Đã xử lý"]');
  await t.waitForSelector('[data-n="APP-261105-000999"]', { timeout: 10000 });
  await t.click('[data-n="APP-261105-000999"]');
  await t.waitForSelector(cho || '#pvGoHd', { timeout: 10000 });
  await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'v830-phieu-3-to', cho: '.gwrap', du_lieu: duLieu(3), mo: moPhieu },
  { ten: 'v830-phieu-60-to', cho: '.gwrap', du_lieu: duLieu(60), mo: moPhieu },
  { ten: 'v830-tra-truoc-go-het', cho: '.gwrap', du_lieu: duLieu(0, phieuMatNeo()), mo: function (t) { return moPhieu(t, '#pvNoiHd'); } },
  { ten: 'v830-hop-chon-to', cho: '.gwrap', du_lieu: duLieu(3), mo: async function (t) { await moPhieu(t); await t.click('#pvGoHd'); await t.waitForSelector('[data-hc]'); await t.waitForTimeout(300); } }
];
