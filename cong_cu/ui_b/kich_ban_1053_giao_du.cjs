/* v1053: giao dư, đọc phiếu giao, Thu mua duyệt phần dư, máy ghép phiếu nhập cho hoá đơn. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1053_giao_du.cjs */
'use strict';
var NCC = 'Công ty Bao bì Mẫu';
var PR = { doctype: 'Purchase Receipt', name: 'PNK-MAU-0010', docstatus: 0, supplier: 'N1', supplier_name: NCC, posting_date: '2026-11-20', modified: '2026-11-20 08:00:00',
  items: [['HOP1', 'Hộp bánh 20 cm', 'Cái', 200], ['DE1', 'Đế giấy lớn', 'Cái', 100], ['TUI1', 'Túi giấy có quai', 'Cái', 50]].map(function (d, i) {
    return { name: 'R' + i, item_code: d[0], item_name: d[1], uom: d[2], qty: d[3], rate: 1000, warehouse: 'Kho tổng 307 - TV', purchase_order: 'DMH-MAU-0007', purchase_order_item: 'POI' + i }; }) };
var NHAP = {
  'vagabond.nhan_hang.danh_sach': { message: { don: [] } },
  'vagabond.doc_phieu_giao.doc': { message: { dong: { R0: { sl: 260, dvt: 'Cái', dien: 1 }, R1: { sl: 100, dvt: 'Cái', dien: 1 }, R2: { sl: 2, dvt: 'thùng', dien: 0 } }, la: [{ ten: 'Ruy băng đỏ', sl: 3, dvt: 'cuộn' }] } },
  'upload_file': { message: { file_url: '/files/phieu-giao-mau.jpg', name: 'F1' } },
  'frappe.client.get': function (t) { return { message: t.doctype === 'Purchase Receipt' ? PR : {} }; },
  'vagabond.nhan_hang.ghi_phieu_nhap': { message: { phieu: PR.name, canh_bao_han: [], thieu_gia: [], don_du: ['DMH-MAU-0008'], mon_du: [{ ten: 'Hộp bánh 20 cm', sl: 60, dvt: 'Cái' }] } },
  'frappe.client.get_list': function (t) {
    var f = typeof t.filters === 'string' ? JSON.parse(t.filters) : (t.filters || {});
    if (t.doctype === 'Purchase Receipt') return { message: f.docstatus !== 0 ? [] : [{ name: PR.name, supplier: 'N1', supplier_name: NCC, posting_date: PR.posting_date, set_warehouse: 'Kho tổng 307 - TV' }] };
    if (t.doctype === 'Purchase Receipt Item') return { message: PR.items.map(function (x) { return { parent: PR.name, qty: x.qty, warehouse: x.warehouse }; }) };
    if (t.doctype === 'Purchase Order Item') return { message: PR.items.map(function (x, i) { return { name: 'POI' + i, qty: x.qty, received_qty: 0 }; }) };
    return { message: [] };
  }
};
async function moPhieu(t) {
  await t.click('.gt[data-nhom="NK"]'); await t.waitForSelector('[data-go="RCV"]'); await t.click('[data-go="RCV"]');
  await t.waitForSelector('[data-g]', { timeout: 10000 }); await t.click('[data-g]');
  await t.waitForSelector('#rcvA3', { timeout: 10000 }); await t.waitForTimeout(400);
}
async function chup(t) {
  await t.setInputFiles('#rcvA3', { name: 'phieu-giao.jpg', mimeType: 'image/jpeg', buffer: Buffer.from('/9j/4AAQSkZJRgABAQEAYABgAAD/2Q==', 'base64') });
  await t.waitForSelector('text=Máy đã điền sẵn', { timeout: 10000 }); await t.waitForTimeout(500);
}
function DON(cho) {
  return { name: 'DMH-MAU-0008', docstatus: cho ? 0 : 1, ncc: NCC, supplier_name: NCC, ngay: '2026-11-20', hen: '2026-11-20', hen_hieu_luc: '2026-11-20', tre_ngay: 0, nhom: cho ? 'nhap' : 'da_nhan_du', da_nhan: 0, da_hoa_don: 0, tong: 60000, tien_hang: 60000,
    mon: [{ ma: 'HOP1', ten: 'Hộp bánh 20 cm', sl: 60, dvt: 'Cái', gia: 1000, tien: 60000, con_lai: 60, da_nhan: 0 }], phieu_nhap: [], hoa_don: [], lich_su_nhan: [], con_nhan: 60, so_mon_con: 1, ghi_chu: '', gui_thu: {},
    giao_du: { tu_don: 'DMH-MAU-0007', tu_phieu: PR.name, ngay: '2026-11-20', duyet_duoc: 1, cho: cho, tra: 0, anh: [], anh_mon: {} } };
}
var MUA = { 'vagabond.mua_hang.xem_po': { message: DON(1) },
  'vagabond.mua_hang.ds_po': { message: { rows: [], don: [], ds: [{ name: 'DMH-MAU-0008', supplier_name: NCC, ngay: '2026-11-20', hen: '2026-11-20', grand_total: 60000, nhom: 'nhap', docstatus: 0, per_received: 0, giao_du: 1, tre_ngay: 0 }], dem: { nhap: 1 }, nhom: [] } } };
function pn(ten, ngay, tien) { return { name: ten, ngay: ngay, tien: tien, tong: tien, da_hoa_don: 0, so_mon: 1, so_mon_trung: 1, dong: [] }; }
var XEM = { hd: { name: 'HDM-MAU-0003', supplier: 'N1', supplier_name: NCC, posting_date: '2026-11-19', grand_total: 540000, total: 500000, docstatus: 0, update_stock: 0, bill_no: '00000123' }, hddt: null, dong: [], da_noi: 0, phieu_da_noi: [],
  nhom: 'cho_doi_chieu', noi_cu: 0, goi_y: [pn('PNK-MAU-0002', '2026-09-08', 300000), pn('PNK-MAU-0004', '2026-09-17', 200000), pn('PNK-MAU-0010', '2026-11-20', 200000)],
  may_chon: ['PNK-MAU-0002', 'PNK-MAU-0004'], may_chon_kieu: 'khop', may_noi: 0, lam_duoc: 1, ghi_so_duoc: 1, nguong_lech: 1000, giao_du_cho: [{ name: 'DMH-MAU-0008', transaction_date: '2026-11-20' }] };
var SS = { dong: [{ idx: 1, item_code: 'HOP1', item_name: 'Hộp bánh 20 cm', sl_hd: 500, gia_hd: 1000, tien_hd: 500000, sl_pnk: 500, sl_pnk_nhan: 500, sl_giao: 500, da_dung_hd: [], noi_cu: 0, gia_pnk: 1000, dvt_hd: 'Cái', dvt_pnk: 'Cái', dvt_kho: 'Cái', dvt_ncc: 'Cái',
  ton_hd: 500, ton_pnk: 500, gia_kho_hd: 1000, gia_kho_pnk: 1000, lech_dvt: 0, khac_ten_dvt: 0, co_phieu: 1, hs_pnk: 1, lech_sl: 0, lech_gia: 0, da_noi: '' }], thua: [], tien_hd: 500000, tien_hd_sau: 500000, tien_pnk: 500000, tien_pnk_goc: 500000,
  lech_tien: 0, khop: 1, so_lech_dvt: 0, so_noi_cu: 0, hd_da_dung: [], vuot_lech_gia_duoc: 1, nguong_lech: 1000 };
var XEM_THIEU = Object.assign({}, XEM, { goi_y: [XEM.goi_y[2]], may_chon: ['PNK-MAU-0010'], may_chon_kieu: 'thieu' });
var SS_THIEU = Object.assign({}, SS, { khop: 0, tien_pnk: 200000, tien_pnk_goc: 200000, lech_tien: 300000, dong: [Object.assign({}, SS.dong[0], { sl_pnk: 200, sl_pnk_nhan: 200, ton_pnk: 200, lech_sl: 300 })] });
var DCM = { 'vagabond.doi_chieu_mua.xem': { message: XEM }, 'vagabond.doi_chieu_mua.so_sanh': { message: SS } };
/* Mở thẳng bằng địa chỉ như bấm từ tin Zalo. */
async function moLink(t, duong, cho) { await t.goto(new URL(t.url()).origin + duong); await t.waitForSelector(cho, { timeout: 15000 }); await t.waitForTimeout(600); }
module.exports = [
  { ten: 'nk-trong', cho: '.gwrap', du_lieu: NHAP, mo: moPhieu },
  { ten: 'nk-doc-phieu', cho: '.gwrap', du_lieu: NHAP, mo: async function (t) { await moPhieu(t); await chup(t); } },
  { ten: 'nk-du', cho: '.gwrap', du_lieu: NHAP, mo: async function (t) { await moPhieu(t); await chup(t);
      await t.evaluate(function () { document.querySelector('[data-rdu="0"]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); } },
  { ten: 'nk-bao-du', cho: '.gwrap', du_lieu: NHAP, mo: async function (t) { await moPhieu(t); await chup(t);
      await t.click('#rcvSub'); await t.waitForSelector('.shb'); await t.waitForTimeout(400); } },
  { ten: 'dmh-du', cho: '.gwrap', du_lieu: MUA, mo: function (t) { return moLink(t, '/don-mua-hang?mo=DMH-MAU-0008', '[data-gduok]'); } },
  { ten: 'dmh-tra', cho: '.gwrap', du_lieu: MUA, mo: async function (t) { await moLink(t, '/don-mua-hang?mo=DMH-MAU-0008', '[data-gdutra]'); await t.click('[data-gdutra]'); await t.waitForSelector('[data-ly]'); await t.waitForTimeout(400); } },
  { ten: 'dcm-ghep', cho: '.gwrap', du_lieu: DCM, mo: function (t) { return moLink(t, '/doi-chieu-mua?mo=HDM-MAU-0003', '[data-dcmp]'); } },
  { ten: 'dcm-thieu', cho: '.gwrap', du_lieu: Object.assign({}, DCM, { 'vagabond.doi_chieu_mua.xem': { message: XEM_THIEU }, 'vagabond.doi_chieu_mua.so_sanh': { message: SS_THIEU } }), mo: function (t) { return moLink(t, '/doi-chieu-mua?mo=HDM-MAU-0003', '[data-dcmp]'); } }
];
