/* v1181: hộp Ghi nhận nêu tài khoản tiền đã đi; lập lô bị tách theo tài khoản. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_lo_chi_1181.cjs --che-do bat --khung 390x844 --ra /tmp/anh1181
 */
'use strict';
var mb = require('./kich_ban_lo_chi_848.cjs').filter(function (k) { return k.ten === 'v848-ket-qua-mb'; })[0];
var KHOA = 'vagabond.lo_chi.chi_tiet', LO = JSON.parse(JSON.stringify(mb.du_lieu[KHOA].message));
LO.dong.slice(0, 2).forEach(function (d) { d.sau_chi = 'khop'; d.tk_doi = { sang: 'TC', tu_nhan: 'MB ···0101', sang_nhan: 'MB ···0202' }; });
var DS = Object.assign({}, mb.du_lieu), L = Object.assign({}, mb.du_lieu);
L[KHOA] = { message: LO };
DS['vagabond.lo_chi.ung_vien'] = { message: { rows: LO.dong.slice(0, 3).map(function (d) { return { ho_so: d.ho_so, ten_ncc: d.ten_ncc, so_tien: d.so_tien, trang_thai: 'Da duyet', nhan: 'Đã duyệt', nhom: 'ncc', co_tk: 1 }; }) } };
DS['vagabond.lo_chi.tao'] = { message: Object.assign({}, LO, { tach: [{ ma: 'LC-261229-001', so_dong: 18, tong: 118500000, tk: 'MB ···0101' }, { ma: 'LC-261229-002', so_dong: 2, tong: 427000000, tk: 'MB ···0202' }] }) };
[DS, L].forEach(function (x) { x['vagabond.ho_so_tt.danh_sach_apptt'] = x['vagabond.ho_so_tt.danh_sach'] || { message: { rows: [], nhan: {}, quyen: { fin: 1 } } }; });
async function tach(t) {
  await t.click('.gt[data-nhom="KT"]'); await t.waitForSelector('[data-go="APPTT"]'); await t.click('[data-go="APPTT"]');
  await t.waitForSelector('#hsLoChi'); await t.click('#hsLoChi'); await t.waitForSelector('#lcMoi'); await t.click('#lcMoi');
  await t.waitForSelector('[data-uvall]'); await t.click('[data-uvall]'); await t.waitForTimeout(200); await t.click('#lcLap'); await t.waitForTimeout(900);
}
/* v1244: hồ sơ đầu ghi xong, lượt hai treo (màn tiến độ) hoặc đứt mạng (hộp Dừng giữa chừng). */
function ghi(dut) {
  return async function (t) {
    var n = 0;
    await mb.mo(t);
    await t.route('**/api/method/vagabond.lo_chi.ghi_nhan_khop', function (r) {
      if (++n === 1) return r.fulfill({ json: { message: { ket_qua: [{ ho_so: LO.dong[0].ho_so, ok: 1, cau: 'Đã ghi nhận, bút toán PE-GIA-0001.' }] } } });
      return dut ? r.abort() : new Promise(function () {});
    });
    await t.click('#lcGhi'); await t.waitForTimeout(300); await t.click('.sh .btn:has-text("Ghi nhận")'); await t.waitForTimeout(900);
  };
}
module.exports = [
  { ten: 'v1244-tien-do', cho: '.gwrap', mo: ghi(0), du_lieu: L },
  { ten: 'v1244-dut-mang', cho: '.gwrap', mo: ghi(1), du_lieu: L },
  { ten: 'v1181-ghi-nhan', cho: '.gwrap', mo: async function (t) { await mb.mo(t); await t.click('#lcGhi'); await t.waitForTimeout(600); }, du_lieu: L },
  { ten: 'v1181-tach-lo', cho: '.gwrap', mo: tach, du_lieu: DS }
];
