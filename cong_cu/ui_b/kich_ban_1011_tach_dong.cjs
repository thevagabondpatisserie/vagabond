/* v1011: màn Đối chiếu mua, nút tách một dòng hoá đơn gộp nhiều mã. Dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_1011_tach_dong.cjs
 */
'use strict';
var PN = { name: 'PNK-MAU-0001', ngay: '2027-01-04', tien: 868400, tong: 868400, da_hoa_don: 0, so_mon: 3, so_mon_trung: 1, dong: [] };
var XEM = { hd: { name: 'HDM-MAU-0001', supplier: 'N1', supplier_name: 'Công ty Bao bì Mẫu', posting_date: '2027-01-05', grand_total: 933455, docstatus: 0, update_stock: 0, bill_no: '00000123' },
  hddt: null, dong: [], da_noi: 0, phieu_da_noi: [], nhom: 'cho_doi_chieu', noi_cu: 0, goi_y: [PN], lam_duoc: 1, ghi_so_duoc: 1, nguong_lech: 1000 };
function mon(i, sl) { return { pr: 'R' + i, item_code: 'NEN' + i, item_name: 'Nến sinh nhật số ' + i, sl: sl, dvt: 'Hộp' }; }
var SS = { dong: [{ idx: 1, item_code: 'NEN1', item_name: 'Nến sinh nhật số 1', sl_hd: 200, gia_hd: 4321.55, tien_hd: 864310, sl_pnk: 100, sl_pnk_nhan: 100, da_dung_hd: [], noi_cu: 0,
    gia_pnk: 4321, dvt_hd: 'Hộp', dvt_pnk: 'Hộp', dvt_kho: 'Hộp', dvt_ncc: 'Cái', ton_hd: 200, ton_pnk: 100, gia_kho_hd: 4321.55, gia_kho_pnk: 4321, lech_dvt: 0, khac_ten_dvt: 0, co_phieu: 1,
    hs_pnk: 1, lech_sl: 100, lech_gia: 0.55, da_noi: '', goi_y_tach: [mon(1, 100), mon(0, 50), mon(2, 50)] }],
  thua: [], tien_hd: 864310, tien_hd_sau: 864310, tien_pnk: 878150, tien_pnk_goc: 878150, lech_tien: -13840, khop: 0, so_lech_dvt: 0, so_noi_cu: 0, hd_da_dung: [], vuot_lech_gia_duoc: 1, nguong_lech: 1000 };
var DS = { rows: [], dong: [], dem: {}, tong: {} };
var DU = { 'vagabond.doi_chieu_mua.xem': { message: XEM }, 'vagabond.doi_chieu_mua.so_sanh': { message: SS }, 'vagabond.doi_chieu_mua.danh_sach': { message: DS } };
DU['vagabond.doi_chieu_mua.danh_sach'].message = { hd: [{ name: XEM.hd.name, supplier_name: XEM.hd.supplier_name, posting_date: '2027-01-05', bill_no: '00000123', grand_total: 933455, nhom: 'lech', lech: 13840, so_phieu_goi_y: 1 }], nhom: [], dem: {}, tu: '2026-11-06', den: '2027-01-05' };
async function vao(t) {
  await t.click('.gt[data-nhom="KT"]').catch(function () {});
  await t.waitForSelector('[data-go="DCM"]', { timeout: 10000 });
  await t.click('[data-go="DCM"]');
  await t.waitForSelector('[data-dcm]', { timeout: 10000 });
  await t.click('[data-dcm]');
  await t.waitForSelector('[data-dcmtach]', { timeout: 10000 });
  await t.evaluate(function () { document.querySelector('[data-dcmtach]').scrollIntoView({ block: 'center' }); });
  await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'tach-dong', cho: '.gwrap', du_lieu: DU, mo: vao },
  { ten: 'tach-hoi', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await vao(t); await t.click('[data-dcmtach]'); await t.waitForSelector('.shb'); await t.waitForTimeout(400); } }
];
