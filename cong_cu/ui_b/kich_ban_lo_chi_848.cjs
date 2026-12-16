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
/* Dòng tiền ra gộp cả lô (anh Việt 16/12/2026): MB trừ một dòng mang mã lô. */
var LO2 = JSON.parse(JSON.stringify(goc.filter(function (k) { return k.ten === 'v780-lo-chi-dong'; })[0].du_lieu['vagabond.lo_chi.chi_tiet'].message));
LO2.dong.forEach(function (d) { d.sau_chi = 'khop'; d.nhan_sau_chi = 'Đã khớp sao kê'; d.cau_sau_chi = 'Đã thấy tiền ra đúng số, chờ kế toán ghi nhận'; d.tt_hs = 'Da duyet'; });
LO2.gop = { ket_qua: 'khop', cau: 'Sao kê có một dòng tiền ra gộp cả lô ' + LO2.tong.toLocaleString('vi-VN') + ' đ, đúng tổng lô. Bấm Ghi nhận các dòng đã khớp để máy tách đúng số từng hồ sơ.' };
var LO3 = JSON.parse(JSON.stringify(LO2));
LO3.gop = { ket_qua: 'lech', cau: 'Dòng tiền ra gộp của lô 76.767.712 đ khác tổng lô 76.756.712 đ. Máy không tự tách, kế toán đối chiếu tay từng hồ sơ.' };
LO3.dong.forEach(function (d) { d.sau_chi = 'lech'; d.nhan_sau_chi = 'Cần đối chiếu'; });
var LO4 = JSON.parse(JSON.stringify(LO2));
LO4.trang_thai = 'Da xuat'; LO4.xuat_ban = LO4.ban; LO4.ke_toan_ban = LO4.ban; LO4.xuat_luc = '2026-12-16 13:50:00';
LO4.mb = { ref4: '0001', thanh_cong: LO4.dong.length - 1, so_dong: LO4.dong.length, luc: '2026-12-16 14:17:00',
  loi: [LO4.dong[0].ho_so + ': MB báo lệnh không thành công, chưa trừ tiền.'] };
var LO5 = JSON.parse(JSON.stringify(LO4)); LO5.mb = null;
function dlLo(lo) { var x = Object.assign({}, nen); x['vagabond.lo_chi.chi_tiet'] = { message: lo }; return x; }
async function moGop(t) { await moDs(t); await t.click('[data-lc="LC-261210-002"]'); await t.waitForSelector('[data-lcgop]'); await t.evaluate(function () { var e = document.querySelector('[data-lcgop]'); if (e) e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }
async function moMb(t) { await moDs(t); await t.click('[data-lc="LC-261210-002"]'); await t.waitForSelector('[data-lcmb]'); await t.evaluate(function () { var e = document.querySelector('[data-lcmb]'); if (e) e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }
module.exports = [
  { ten: 'v848-ket-qua-mb', cho: '.gwrap', mo: moMb, du_lieu: dlLo(LO4) },
  { ten: 'v848-ket-qua-mb-chua', cho: '.gwrap', mo: moMb, du_lieu: dlLo(LO5) },
  { ten: 'v848-gop-khop', cho: '.gwrap', mo: moGop, du_lieu: dlLo(LO2) },
  { ten: 'v848-gop-lech', cho: '.gwrap', mo: moGop, du_lieu: dlLo(LO3) },
  { ten: 'v848-lenh-khai-tk', cho: '.gwrap', mo: moDong, du_lieu: dl() },
  { ten: 'v848-hoi-khai-tk', cho: '.gwrap', mo: async function (t) { await moDong(t); await t.click('[data-lckt]'); await t.waitForTimeout(400); }, du_lieu: dl() }
];
