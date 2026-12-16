/* v848: lệnh Bị chặn vì tài khoản chưa khai có nút "+ Khai tài khoản này"; lệnh có ngân
 * hàng kèm chi nhánh chỉ còn lưu ý. Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_lo_chi_848.cjs --che-do bat --khung 390x844 --ra /tmp/anh848
 */
'use strict';
var goc = require('./kich_ban_lo_chi_780.cjs');
var nen = goc[0].du_lieu;
var LO = JSON.parse(JSON.stringify(goc.filter(function (k) { return k.ten === 'v780-lo-chi-dong'; })[0].du_lieu['vagabond.lo_chi.chi_tiet'].message));
var d1 = LO.dong[0];
d1.ngan_hang = 'VCB - Ngân hàng TMCP Ngoại thương Việt Nam';
d1.ly_do = [{ muc: 'Bi chan', nhan: 'Bị chặn', cau: 'Số tài khoản trên hồ sơ không có trong danh sách tài khoản của nhà cung cấp. Bấm "+ Khai tài khoản này" ngay dưới, hoặc sửa tài khoản trên hồ sơ.' }];
d1.nhac = ['Hồ sơ ghi ngân hàng "VCB TAN BINH-PGD MAU". Tệp MB ghi đúng tên danh mục "VCB - Ngân hàng TMCP Ngoại thương Việt Nam"; chuyển nhanh theo số tài khoản nên không cần chi nhánh.'];
d1.khai_tk = true;
function dl() { var x = Object.assign({}, nen); x['vagabond.lo_chi.chi_tiet'] = { message: LO }; return x; }
async function moDs(t) {
  await t.click('.gt[data-nhom="KT"]');
  await t.waitForSelector('[data-go="APPTT"]');
  await t.click('[data-go="APPTT"]');
  await t.waitForSelector('#hsLoChi');
  await t.click('#hsLoChi');
  await t.waitForTimeout(500);
}
async function moDong(t) { await moDs(t); await t.click('[data-lc="LC-261210-002"]'); await t.waitForTimeout(600); await t.click('[data-lcd="' + d1.ho_so + '"]'); await t.waitForTimeout(400); }
module.exports = [
  { ten: 'v848-lenh-khai-tk', cho: '.gwrap', mo: moDong, du_lieu: dl() },
  { ten: 'v848-hoi-khai-tk', cho: '.gwrap', mo: async function (t) { await moDong(t); await t.click('[data-lckt]'); await t.waitForTimeout(400); }, du_lieu: dl() }
];
