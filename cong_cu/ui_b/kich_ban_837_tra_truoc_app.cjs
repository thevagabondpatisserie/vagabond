/* v837: phiếu chi TRẢ TRƯỚC vẽ theo khuôn hồ sơ APP (chị Dung 16/12: màn dài lê thê).
 * Chụp bằng ĐÚNG app_bep.js, giao diện mới, máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_837_tra_truoc_app.cjs --che-do bat --khung 390x844 --ra /tmp/anh837
 */
'use strict';
var DG = 'Trả trước 5.508.000 đ cho đơn mua DMH-2026-00999 (CÔNG TY TNHH MẪU), tổng giá trị đơn 11.016.000 đ. Khoản này KHÔNG phải chi phí: nó là tiền trả trước cho người bán, nằm bên Nợ 331 cho tới khi hoá đơn về thì cấn trừ. Chứng từ kèm theo: Bảng báo giá. Nguồn tiền: Ngân hàng mẫu.';
function phieu(buoc) {
  var xong = buoc === 'Đã duyệt - Đã ghi sổ';
  return { name: 'APP-261210-000999', doctype: 'Payment Entry', docstatus: xong ? 1 : 0, payment_type: 'Pay', party_type: 'Supplier',
    party: 'NCC-MAU', party_name: 'CÔNG TY TNHH SẢN XUẤT THƯƠNG MẠI MẪU', paid_amount: 5508000, posting_date: '2026-12-10',
    workflow_state: buoc, mode_of_payment: 'Chuyển khoản', paid_from: '11211 - Ngân hàng mẫu', owner: 'lap@vagabond.thu',
    nguoi_lap_ten: 'Nhân viên Thu mua', custom_loai_chi: 'Thanh toán công nợ NCC', remarks: DG,
    vgb_chi_boi: xong ? 'Kế toán Mẫu' : '', modified: '2026-12-11 09:30:00', vgb_lan_can_coc: xong ? '{"CC-mau":{}}' : '',
    references: xong
      ? [{ reference_doctype: 'Purchase Invoice', reference_name: 'HDM-261213-000999', allocated_amount: 5508000, advance_voucher_type: 'Purchase Order', advance_voucher_no: 'DMH-2026-00999' }]
      : [{ reference_doctype: 'Purchase Order', reference_name: 'DMH-2026-00999', allocated_amount: 5508000 }] };
}
var VET = [
  { content: 'Chờ FIN kiểm tra', owner: 'Nhân viên Thu mua', creation: '2026-12-10 10:00:00' },
  { content: 'Chờ giám đốc duyệt', owner: 'Kế toán Mẫu', creation: '2026-12-10 11:00:00' },
  { content: 'Đã duyệt chi - chờ chuyển tiền', owner: 'Giám đốc Mẫu', creation: '2026-12-10 15:00:00' }
];
function duLieu(buoc, chu) {
  var pe = phieu(buoc);
  if (chu) pe.owner = chu;
  var vet = buoc === 'Chờ giám đốc duyệt' ? VET.slice(0, 2) : VET;
  return {
    'frappe.client.get_list': function (t) {
      if (t && t.doctype === 'Payment Entry') return { message: [{ name: pe.name, party: pe.party, party_name: pe.party_name, party_type: 'Supplier', payment_type: 'Pay',
        paid_amount: pe.paid_amount, posting_date: pe.posting_date, workflow_state: pe.workflow_state, custom_loai_chi: pe.custom_loai_chi }] };
      if (t && t.doctype === 'File') return { message: [
        { file_url: '/files/bao-gia-mau.pdf', file_name: 'Bao-gia-don-mua-mau.pdf' },
        { file_url: '/files/unc-mau.pdf', file_name: 'UNC-5-508-000-mau.pdf' },
        { file_url: '/files/de-nghi-mau.pdf', file_name: 'De-nghi-thanh-toan-mau.pdf' }] };
      return { message: [] };
    },
    'vagabond.duyet_chi.chuoi_duyet': { message: { buoc: [
      { ma: 'lap', nhan: 'Lập phiếu', xong: 1, ai: 'Nhân viên Thu mua', luc: '2026-12-10' },
      { ma: 'fin', nhan: 'Kế toán kiểm tra', xong: vet.length >= 2 ? 1 : 0, ai: 'Kế toán Mẫu', luc: '2026-12-10' },
      { ma: 'gd', nhan: 'Giám đốc duyệt chi', xong: vet.length >= 3 ? 1 : 0, ai: 'Giám đốc Mẫu', luc: '2026-12-10' },
      { ma: 'chi', nhan: 'Chuyển tiền, ghi sổ', xong: pe.docstatus === 1 ? 1 : 0, ai: 'Kế toán Mẫu', luc: '2026-12-11' }] } },
    'frappe.client.get': function (t) { return t && t.doctype === 'Payment Entry' ? { message: pe } : { message: {} }; },
    'vagabond.coc_app.tra_truoc_xem': { message: { la_tra_truoc: 1, payment_entry: pe.name, ncc: pe.party, ten_ncc: pe.party_name, tien: 5508000,
      con_coc: 0, don_mua: ['DMH-2026-00999'], sao_ke: ['ACC-BTN-2026-0999'], can_noi_sao_ke: 0, so_unc: 1,
      da_can: [{ hoa_don: 'HDM-261213-000999', tien: 5508000 }], hoa_don: [], nhap: [] } },
    'vagabond.coc_app.go_duoc': { message: { rows: [{ hoa_don: 'HDM-261213-000999', tien: 5508000 }] } }
  };
}
function moPhieu(loc) {
  return async function (t) {
    await t.click('.gt[data-nhom="KT"]');
    await t.waitForSelector('[data-go="PAY"]');
    await t.click('[data-go="PAY"]');
    await t.waitForSelector('[data-s="' + loc + '"]', { timeout: 10000 });
    await t.click('[data-s="' + loc + '"]');
    await t.waitForSelector('[data-n="APP-261210-000999"]', { timeout: 10000 });
    await t.click('[data-n="APP-261210-000999"]');
    await t.waitForSelector('#pvPrint', { timeout: 10000 });
    await t.waitForTimeout(500);
  };
}
module.exports = [
  { ten: 'v837-tra-truoc-da-ghi-so', cho: '.gwrap', du_lieu: duLieu('Đã duyệt - Đã ghi sổ'), mo: moPhieu('Đã xử lý') },
  { ten: 'v837-tra-truoc-mo-them-unc', cho: '.gwrap', du_lieu: duLieu('Đã duyệt - Đã ghi sổ'),
    mo: async function (t) { await moPhieu('Đã xử lý')(t); await t.click('#pvThemUnc summary'); await t.waitForTimeout(300); } },
  /* Thu mua Uyên 16/12: người lập phiếu (vai AP Officer, Purchase User, không vai kế toán) thấy khối
     Việc của bạn. Chủ phiếu là người đang đăng nhập của máy giả. */
  { ten: 'v837-nguoi-lap-them-chung-tu', cho: '.gwrap', du_lieu: Object.assign(duLieu('Đã duyệt - Đã ghi sổ', 'thu.nghiem@vagabond.thu'), {
      'vagabond.nhan_su.khoi_dong': { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: ['AP Officer', 'Purchase User', 'Stock User'],
        toi: { full_name: 'Nhân viên Thu mua', bo_phan: 'Thu mua' }, quyen_nen: null } } }),
    mo: async function (t) {
      await t.click('.gt[data-nhom="KT"]').catch(function () {});
      await t.waitForSelector('[data-go="PAY"]', { timeout: 10000 });
      await t.click('[data-go="PAY"]');
      await t.waitForSelector('[data-s="Đã xử lý"]', { timeout: 10000 });
      await t.click('[data-s="Đã xử lý"]');
      await t.waitForSelector('[data-n="APP-261210-000999"]', { timeout: 10000 });
      await t.click('[data-n="APP-261210-000999"]');
      await t.waitForSelector('#pvLuuCT', { timeout: 10000 }); await t.waitForTimeout(400);
    } },
  { ten: 'v837-tra-truoc-cho-gd-duyet', cho: '.gwrap', du_lieu: duLieu('Chờ giám đốc duyệt'), mo: moPhieu('Chờ giám đốc duyệt') }
];
