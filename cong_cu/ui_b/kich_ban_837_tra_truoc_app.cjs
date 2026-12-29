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
/* v1187: bản đọc của vagabond.phieu_tra_truoc_app.doc_chi_tiet (một màn với hồ sơ thanh toán). */
function chiTiet(pe, buoc, vet, them) {
  var xong = pe.docstatus === 1, k = { po: [], pnk: [], scan: [], hddt: [], hoa_don: '', so_hd_ncc: '', ngay_hd: '' };
  var bg = { file: 'F1', ten: 'Bao-gia-don-mua-mau.pdf', url: '/files/bao-gia-mau.pdf' };
  return Object.assign({ ho_so: { la_phieu_chi: 1, ma: pe.name, loai: 'Tra truoc', ngay: pe.posting_date, ncc: pe.party, ten_ncc: pe.party_name, so_ncc: 1,
    trang_thai: xong ? 'Da thanh toan' : (vet.length > 2 ? 'Da duyet' : 'Cho giam doc'), nhan: xong ? 'Đã chuyển tiền, đã ghi sổ' : (vet.length > 2 ? 'Đã duyệt chi, chờ chuyển tiền' : 'Chờ giám đốc duyệt chi'),
    buoc: buoc, da_ghi_so: xong ? 1 : 0, tong_tien: pe.paid_amount, con_lai: pe.paid_amount, da_tam_ung: 0, ten_nhan: 'CONG TY TNHH MAU', stk_nhan: '0000111122', ngan_hang_nhan: 'Ngân hàng Mẫu', tk_nhan: 'BA-1',
    noi_dung_ck: 'VAGABOND APP 261210 000999 TRA TRUOC', ma_giao_dich: xong ? 'FT-MAU-0999' : '', tep_dinh_kem: [],
    nguon_chi: { ma: 'A', ten: 'Tiền gửi chính', ngan_hang: 'MB Bank', so_tk: '0000001111', mac_dinh: 0, doi_duoc: xong ? 0 : 1 },
    don_mua: ['DMH-2026-00999'], tong_don: 11016000, da_can: xong ? 5508000 : 0, lo: '', co_lan_can: xong ? 1 : 0, dien_giai: pe.remarks, dau: 'mau',
    chuoi: [
      { ma: 'lap', nhan: 'Lập phiếu', xong: 1, ai: 'Nhân viên Thu mua', luc: '2026-12-10' },
      { ma: 'fin', nhan: 'Kế toán kiểm tra', xong: vet.length >= 2 ? 1 : 0, ai: 'Kế toán Mẫu', luc: '2026-12-10' },
      { ma: 'gd', nhan: 'Giám đốc duyệt chi', xong: vet.length >= 3 ? 1 : 0, ai: vet.length >= 3 ? 'Giám đốc Mẫu' : '', luc: vet.length >= 3 ? '2026-12-10' : '' },
      { ma: 'chi', nhan: 'Chuyển tiền, ghi sổ', xong: xong ? 1 : 0, ai: xong ? 'Kế toán Mẫu' : '', luc: xong ? '2026-12-11' : '' }] },
    dong: [Object.assign({}, k, { don_mua: 'DMH-2026-00999', noi_dung: 'Đơn mua DMH-2026-00999', tong_don: 11016000, ngay_don: '2026-12-09', so_tien: xong ? 0 : 5508000, scan: [bg] })]
      .concat(xong ? [Object.assign({}, k, { hoa_don: 'HDM-261213-000999', so_hd_ncc: '0000999', ngay_hd: '2026-12-13', con_no_hien_tai: 0, so_tien: 5508000 })] : []),
    hd_sau: [], phu_hd_sau: { can: 0, da_noi: 0, du: true }, ho_so_dinh_kem: [{ file: 'F3', ten: 'De-nghi-thanh-toan-mau.pdf', url: '/files/de-nghi-mau.pdf' }],
    unc: [{ file: 'F2', ten: 'UNC-5-508-000-mau.pdf', url: '/files/unc-mau.pdf', co: 1000 }], unc_go_duoc: xong ? 0 : 1, quyen: { lap: 1, fin: 1, gd: 0 } }, them || {});
}
function duLieu(buoc, chu, them) {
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
    'vagabond.ho_so_tt.chi_tiet': { message: chiTiet(pe, buoc, vet, them) },
    'vagabond.duyet_chi.tinh_hinh': { message: { so_unc: 1, du_tien: 1, da_chi: 5508000, tong_tien: 5508000, ma_gd: 'FT-MAU-0999' } },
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
  { ten: 'v1187-chon-tk-nhan', cho: '.gwrap', du_lieu: Object.assign(duLieu('Chờ giám đốc duyệt'), { 'vagabond.phieu_tra_truoc_app.ds_tk_nhan': { message: { tk: [
      { ma: 'BA-1', ten: 'CONG TY TNHH MAU', ngan_hang: 'Ngân hàng Mẫu', so_tk: '0000111122', mac_dinh: 1 },
      { ma: 'BA-2', ten: 'CONG TY TNHH MAU', ngan_hang: 'Ngân hàng Thử', so_tk: '0000333344', mac_dinh: 0 }] } } }),
    mo: async function (t) { await moPhieu('Chờ giám đốc duyệt')(t); await t.click('[data-hsv="chontk"]'); await t.waitForTimeout(600); } },
  /* Thu mua Uyên 16/12: người lập phiếu (vai AP Officer, Purchase User, không vai kế toán) thấy khối
     Việc của bạn. Chủ phiếu là người đang đăng nhập của máy giả. */
  { ten: 'v837-nguoi-lap-them-chung-tu', cho: '.gwrap', du_lieu: Object.assign(duLieu('Đã duyệt - Đã ghi sổ', 'thu.nghiem@vagabond.thu', { quyen: { lap: 1, fin: 0, gd: 0 } }), {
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
  { ten: 'v837-tra-truoc-cho-gd-duyet', cho: '.gwrap', du_lieu: duLieu('Chờ giám đốc duyệt'), mo: moPhieu('Chờ giám đốc duyệt') },
  /* v1195: giám đốc duyệt, máy ghi sổ luôn; khối thư báo nhà cung cấp trên phiếu đã trả. */
  { ten: 'v1195-may-ghi-so', cho: '.gwrap', du_lieu: Object.assign(duLieu('Chờ giám đốc duyệt', '', { quyen: { lap: 0, fin: 0, gd: 1 } }), {
      'vagabond.nhan_su.khoi_dong': { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: ['AP Giám đốc', 'System Manager'], toi: { full_name: 'Giám đốc Mẫu', bo_phan: 'Ban giám đốc' }, quyen_nen: null } },
      'vagabond.phieu_tra_truoc_app.duyet': { message: { ok: 1, buoc: 'Đã duyệt - Đã ghi sổ', tu_ghi_nhan: { ok: 1, but_toan: 'APP-261210-000999', thu: { gui: 1 } } } } }),
    mo: async function (t) {
      await moPhieu('Chờ giám đốc duyệt')(t);
      await t.click('[data-hsv="pv|Duyệt chi"]'); await t.waitForTimeout(600);
      await t.evaluate(function () { var b = Array.from(document.querySelectorAll('button')).filter(function (x) { return x.textContent.trim() === 'Duyệt chi' && x.offsetParent; }); b[b.length - 1].click(); });
      await t.waitForTimeout(900);
    } },
  { ten: 'v1195-thu-bao', cho: '.gwrap', du_lieu: (function () {
      var d = duLieu('Đã duyệt - Đã ghi sổ'), hs = d['vagabond.ho_so_tt.chi_tiet'].message.ho_so;
      Object.assign(hs, { email_ncc: 'ke-toan@ncc.example.com', email_da_gui: 1, email_gui_luc: '2026-12-11 09:31', email_gui_toi: 'ke-toan@ncc.example.com',
        thu_bang_chung: [{ loai: 'ncc', ma: 'q1', trang_thai: 'Sent', nguoi_nhan: [{ recipient: 'ke-toan@ncc.example.com', status: 'Sent' }], cc: '', tep: ['UNC-APP-261210-000999-1.pdf'] },
          { loai: 'ke-toan', ma: 'q2', trang_thai: 'Sent', nguoi_nhan: [{ recipient: 'ban-sao@example.com', status: 'Sent' }], cc: '', tep: ['UNC-APP-261210-000999-1.pdf'] }] });
      return d; })(),
    mo: async function (t) { await moPhieu('Đã xử lý')(t); await t.evaluate(function () { document.querySelector('[data-hsv="guithu"]').scrollIntoView({ block: 'end' }); }); await t.waitForTimeout(500); } },
  { ten: 'v1187-da-duyet-chi', cho: '.gwrap', du_lieu: duLieu('Đã duyệt chi - chờ chuyển tiền'), mo: moPhieu('📄 Tôi lập') }
];
