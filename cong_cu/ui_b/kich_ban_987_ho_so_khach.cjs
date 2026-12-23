/* v987: màn Tính tiền báo rõ số khách mới, số trùng, và nút chuyển số gõ nhầm ô tên.
 * Đúng app_bep.js, máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_987_ho_so_khach.cjs --che-do bat --khung 390x844 --ra /tmp/anh987
 */
'use strict';
var CFG = { message: { quay: [{ ma: 'TCV', ten: 'Trần Cao Vân', ten_ngan: 'TCV', tai_cho: 'Tại chỗ', mang_ve: 'Mang về' }],
  nguon: [{ v: 'Tại chỗ', pt: ['Tiền mặt'] }, { v: 'Mang về', pt: ['Tiền mặt'] }], pt: [{ v: 'Tiền mặt', ten: 'Tiền mặt' }], tien_to: { TCV: 'TCV' } } };
function dl(khach) {
  return { 'vagabond.ca_quay.tinh_trang': { message: { dang_mo: null } }, 'vagabond.ban_hang.cau_hinh_ban_hang': CFG, 'vagabond.cong_no.tim_khach': { message: { khach: khach } } };
}
function k(ma, ten) { return { name: ma, customer_name: ten, mobile_no: '0901234567', customer_group: 'Khách lẻ' }; }
async function mo(t) {
  await t.click('.gt[data-nhom="BH"]');
  await t.waitForSelector('[data-go="POS"]');
  await t.click('[data-go="POS"]');
  await t.waitForTimeout(500);
  if (!(await t.$('#posSdt'))) { await t.click('text=Trần Cao Vân'); }
  await t.waitForSelector('#posSdt', { timeout: 8000 });
  await t.$eval('#posSdt', function (o) { o.scrollIntoView({ block: 'center' }); });
}
async function goSo(t) {
  await mo(t);
  await t.fill('#posSdt', '0901 234 567');
  await t.$eval('#posSdt', function (o) { o.blur(); });
  await t.waitForSelector('#posSdtBao div');
}
module.exports = [
  { ten: 'v987-so-moi', cho: '.gwrap', du_lieu: dl([]), mo: goSo },
  { ten: 'v987-trung-so', cho: '.gwrap', du_lieu: dl([k('KL900001', 'Khách Mẫu A'), k('KL900002', 'Khách Mẫu B')]), mo: goSo },
  { ten: 'v987-nham-o', cho: '.gwrap', du_lieu: dl([]), mo: async function (t) {
    await mo(t);
    await t.fill('#posTen', '0901234567');
    await t.waitForSelector('#posDungSo');
    await t.waitForTimeout(300);
  }, kiem: async function (t) {
    /* Bấm bằng chuột thật: ô tìm mất focus trước rồi mới tới click, hộp chưa được đóng sớm. */
    var cao = await t.$eval('#posDungSo', function (b) { return b.getBoundingClientRect().height; });
    var loi = cao >= 44 ? [] : ['nút cao ' + cao];
    await t.click('#posDungSo');
    await t.waitForTimeout(300);
    if ((await t.inputValue('#posSdt')) !== '0901234567' || (await t.inputValue('#posTen')) !== '') loi.push('số chưa sang đúng ô');
    await t.fill('#posTen', '0901234567');
    await t.waitForSelector('#posDungSo');
    return loi;
  } }
];
