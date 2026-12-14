/* v811: màn Lập lô chi có chip lọc loại (Nhà cung cấp, TK công ty, Hoàn ứng) và chip loại trên dòng.
 * Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_lo_chi_811.cjs --che-do bat --khung 390x844 --ra /tmp/anh811
 */
'use strict';
var goc = require('./kich_ban_lo_chi_780.cjs');
var nen = goc[0].du_lieu;
var UV = { message: { rows: [
  { ho_so: 'APP-261214-000901', ten_ncc: 'Công ty Bơ Sữa Mẫu', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt', so_tien: 12614400, co_tk: true, loai: 'NCC', nhom: 'ncc', loai_nhan: 'Công nợ nhà cung cấp', tk_chi: '' },
  { ho_so: 'APP-261214-000902', ten_ncc: 'Công ty Thương Mại Mẫu', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt', so_tien: 8450000, co_tk: true, loai: 'TK cong ty', nhom: 'tkct', loai_nhan: 'Chi từ TK công ty', tk_chi: 'MB-CTY-MAU0001 - MB Bank' },
  { ho_so: 'APP-261214-000903', ten_ncc: 'Nguyễn Thử Nghiệm - Hoàn ứng', trang_thai: 'Da duyet', nhan: 'Đã duyệt', so_tien: 11968640, co_tk: true, loai: 'Hoan ung HD', nhom: 'hu', loai_nhan: 'Hoàn ứng có HĐ', tk_chi: 'MB-CTY-MAU0001 - MB Bank' },
  { ho_so: 'APP-261214-000904', ten_ncc: 'Trần Mẫu - Hoàn ứng', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt', so_tien: 640000, co_tk: false, loai: 'Hoan ung', nhom: 'hu', loai_nhan: 'Hoàn ứng không HĐ', tk_chi: '' }] } };
function dl() { var x = Object.assign({}, nen); x['vagabond.lo_chi.ung_vien'] = UV; return x; }
async function moDs(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="APPTT"]');
  await t.click('[data-go="APPTT"]');
  await t.waitForSelector('#hsLoChi');
  await t.click('#hsLoChi');
  await t.waitForTimeout(500);
}
module.exports = [
  { ten: 'v811-lap-lo-moi-loai', cho: '.gwrap', mo: async function (t) { await moDs(t); await t.click('#lcMoi'); await t.waitForTimeout(500); await t.click('[data-uv="APP-261214-000902"]'); await t.waitForTimeout(200); await t.click('[data-uv="APP-261214-000903"]'); await t.waitForTimeout(300); }, du_lieu: dl() },
  { ten: 'v811-lap-lo-hoan-ung', cho: '.gwrap', mo: async function (t) { await moDs(t); await t.click('#lcMoi'); await t.waitForTimeout(500); await t.click('[data-uvloai="lo_hu"]'); await t.waitForTimeout(300); }, du_lieu: dl() }
];
