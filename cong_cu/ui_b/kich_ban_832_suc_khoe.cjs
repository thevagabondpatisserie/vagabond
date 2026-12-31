/* #793 v832 Sức khoẻ hệ thống trên Hôm nay của giám đốc. Dữ liệu bịa, không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_832_suc_khoe.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh832
 */
'use strict';
var GOC = require('./kich_ban_822_hom_nay_gd.cjs');
var CHUA = [{ ma: 'phuc_hoi_thu', ten: 'Phục hồi thử bản sao lưu', chu_tt: 'Chưa kiểm được' },
  { ma: 'email_doi_soat', ten: 'Email đối soát đủ theo kỳ, theo cửa hàng', chu_tt: 'Chưa nối nguồn' },
  { ma: 'gia_von_grab', ten: 'Độ phủ giá vốn GrabFood', chu_tt: 'Chưa nối nguồn' },
  { ma: 'dong_bo_ton_don', ten: 'Đồng bộ tồn và đơn (ngoài tác vụ nền)', chu_tt: 'Chưa nối nguồn' }];
var ON = { tong: 'x', chip: 'Chưa kiểm đủ', may_kiem: 'on', lan_quet: '07:37 16/12', quet_cach: '5 phút', su_co: [], chua_kiem: CHUA, da_dong_24h: 2, so_moi: 0 };
var LOI = { tong: 'r', chip: 'Sự cố nặng', may_kiem: 'on', lan_quet: '07:37 16/12', quet_cach: '5 phút', chua_kiem: CHUA, da_dong_24h: 0, so_moi: 1, su_co: [
  { khoa: 'a', ten: 'Lỗi lặp lại trên máy chủ', pham_vi: 'kenh_zalo', tt: 'loi', chu_tt: 'Đang lỗi', muc: 3, chu_muc: 'Ảnh hưởng bán hàng, tiền', bo_phan: 'Hệ thống', so: 214,
    anh_huong: 'Một lỗi lặp 214 lần trong 24 giờ.', hanh_dong: 'Báo kỹ thuật đọc Error Log theo mã bên dưới; không xoá log.', mo: '', thanh_cong: '', ton: '3 giờ', tai_phat: 0, moi: 1 },
  { khoa: 'b', ten: 'Tác vụ nền theo lịch', pham_vi: 'doi_soat_vendor.quet_moi_gio', tt: 'cu', chu_tt: 'Số liệu cũ', muc: 2, chu_muc: 'Ảnh hưởng bộ phận', bo_phan: 'Hệ thống', so: 1,
    anh_huong: 'Một việc tự động không chạy đúng lịch.', hanh_dong: 'Báo kỹ thuật xem lần chạy cuối của việc này trên Desk (Scheduled Job Log).', mo: '', thanh_cong: '04:00 16/12', ton: '2 giờ', tai_phat: 1, moi: 0 },
  { khoa: 'c', ten: 'Dịch vụ AI và trần chi', pham_vi: '', tt: 'loi', chu_tt: 'Đang lỗi', muc: 2, chu_muc: 'Ảnh hưởng bộ phận', bo_phan: 'Giám đốc', so: 1,
    anh_huong: 'Đã chạm trần chi AI hôm nay: trợ lý, soạn chữ, gợi ý tạm dừng.', hanh_dong: 'Nâng trần ở mục Chi phí AI nếu cần chạy tiếp.', mo: 'HNGD', thanh_cong: '', ton: '40 phút', tai_phat: 0, moi: 0 }] };
var NGUNG = { tong: 'r', chip: 'Sự cố nặng', may_kiem: 'cu', lan_quet: '05:52 16/12', quet_cach: '1 giờ', su_co: [], chua_kiem: CHUA, da_dong_24h: 0, so_moi: 0 };
/* v1229: việc của kỹ thuật và lỗi bản cũ gom vào dòng thu gọn. */
var KT = [Object.assign({}, LOI.su_co[1], { ten: 'Lỗi lặp lại trên máy chủ', pham_vi: 'mo_dun_mau', tt: 'ky_thuat', chu_tt: 'Kỹ thuật xử lý', tai_phat: 0, so: 6, anh_huong: 'Lặp 6 lần trong 24 giờ.', hanh_dong: 'Kỹ thuật đọc nhật ký lỗi và sửa.' }),
  Object.assign({}, LOI.su_co[1], { khoa: 'd', ten: 'Lỗi lặp lại trên máy chủ', pham_vi: 'thong_bao', tt: 'theo_doi', chu_tt: 'Chưa lặp lại', tai_phat: 0, so: 53, anh_huong: 'Lặp 53 lần trong 24 giờ, đều trước lần cập nhật app lúc 22:58 01/03.', hanh_dong: 'Không ai phải làm gì trên app.' })];
var GON = Object.assign({}, ON, { ky_thuat: KT }), CA_HAI = Object.assign({}, LOI, { ky_thuat: KT });
async function moKyThuat(t) {
  await MO(t);
  await t.evaluate(function () { [].forEach.call(document.querySelectorAll('.hngd details'), function (d) { if (d.textContent.indexOf('lỗi kỹ thuật') >= 0) { d.open = true; d.scrollIntoView({ block: 'center' }); } }); });
  await t.waitForTimeout(400);
}
function kq(sk) { var m = GOC[1].du_lieu['vagabond.hom_nay_gd.tong_hop']; var c = JSON.parse(JSON.stringify(m)); c.message.suc_khoe = sk; return c; }
function moRong(rong, cao) {
  return async function (t) {
    await t.setViewportSize({ width: rong, height: cao });
    await t.goto('http://vgb.thu/hom-nay-giam-doc');
    await t.waitForSelector('.hngd');
    await t.evaluate(function () { return document.fonts && document.fonts.ready; });
    await t.waitForTimeout(1000);
  };
}
var MO = GOC[1].mo;
module.exports = [
  { ten: 'v832-suc-khoe-on', cho: '.gwrap', mo: MO, du_lieu: { 'vagabond.hom_nay_gd.tong_hop': kq(ON) } },
  { ten: 'v832-suc-khoe-loi', cho: '.gwrap', mo: MO, du_lieu: { 'vagabond.hom_nay_gd.tong_hop': kq(LOI) } },
  { ten: 'v832-may-kiem-ngung', cho: '.gwrap', mo: MO, du_lieu: { 'vagabond.hom_nay_gd.tong_hop': kq(NGUNG) } },
  { ten: 'v832-suc-khoe-loi-may-tinh', cho: '.gwrap', mo: moRong(1366, 2400), du_lieu: { 'vagabond.hom_nay_gd.tong_hop': kq(LOI) } },
  { ten: 'v832-chua-doc-duoc', cho: '.gwrap', mo: MO, du_lieu: { 'vagabond.hom_nay_gd.tong_hop': kq(null) } },
  { ten: 'v1229-chi-con-ky-thuat', cho: '.gwrap', mo: MO, du_lieu: { 'vagabond.hom_nay_gd.tong_hop': kq(GON) } },
  { ten: 'v1229-mo-dong-ky-thuat', cho: '.gwrap', mo: moKyThuat, du_lieu: { 'vagabond.hom_nay_gd.tong_hop': kq(CA_HAI) } }
];
