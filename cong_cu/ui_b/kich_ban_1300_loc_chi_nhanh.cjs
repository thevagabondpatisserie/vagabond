/* v1300: Bảng chấm công lọc theo chi nhánh. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1300_loc_chi_nhanh.cjs --che-do bat --khung 390x844,1366x860 --ra <thư mục> */
'use strict';
var cu = require('./kich_ban_856_ps_thang.cjs'), CUA = 'vagabond.cham_cong.bang_cong';
var DS = [{ ma: 'd1', ten: 'D1' }, { ma: 'nvh', ten: 'Kiosk Nhà Văn Hóa Thanh Niên' }, { ma: 'bep', ten: 'Bếp Tổng' }];
function du(ten, diem, mot) {
  var x = JSON.parse(JSON.stringify(cu.filter(function (m) { return m.ten === ten; })[0].du_lieu)), k = x[CUA].message;
  Object.assign(k, { ds_diem: DS, diem: diem, ten_diem: (DS.filter(function (d) { return d.ma === diem; })[0] || {}).ten || '' });
  if (mot) { k.nguoi[1].mot_phan = 1; }
  return x;
}
var HN = cu.filter(function (m) { return m.ten === 'ps-hom-nay'; })[0].mo, TH = cu.filter(function (m) { return m.ten === 'ps-thang'; })[0].mo;
async function moLoc(t) {
  await t.evaluate(function () { Array.prototype.filter.call(document.querySelectorAll('.lcg-c .lcg-n'), function (n) { return n.getAttribute('title') === 'Chi nhánh'; })[0].click(); });
  await t.waitForTimeout(300);
}
module.exports = [
  { ten: '1-mo-loc', cho: '.gwrap', du_lieu: du('ps-hom-nay', ''), mo: async function (t) { await HN(t); await moLoc(t); } },
  { ten: '2-dang-loc', cho: '.gwrap', du_lieu: du('ps-hom-nay', 'nvh'), mo: HN },
  { ten: '3-thang', cho: '.gwrap', du_lieu: du('ps-thang', 'd1', 1), mo: TH }
];
