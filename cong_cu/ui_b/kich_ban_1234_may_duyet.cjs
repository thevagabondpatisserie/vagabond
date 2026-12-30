/* v1234: quên Ra ca hỏi trừ phép hay không lương, đổi điện thoại bằng máy cũ, đơn hệ thống tự duyệt, mức tự duyệt. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1234_may_duyet.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var ns = require('./kich_ban_nhan_su.cjs');
function mau(ten) { return ns.filter(function (m) { return m.ten === ten; })[0]; }
var CC = mau('cham-cong'), BP = mau('v706-bo-phan'), DY = mau('duyet-ns');
function d(sua) {
  var x = JSON.parse(JSON.stringify(CC.du_lieu));
  Object.assign(x['vagabond.cham_cong.cua_toi'].message, { ho_ten: 'Trần Mẫu An', bay_gio: '2027-01-05 07:50', hoi: null, nut: { viec: 'vao', chu: 'Vào ca' },
    ca: { ma: 'L1', ten_ngay: 'Hôm nay', diem: 'Điểm Mẫu', ten_ca: 'Ca Sáng', gio: '08:00 - 17:00', vao: '' } }, sua);
  return x;
}
function quen(chon) { return { thieu: { ma: 'L0', dau: 'ra', ten_ngay: 'Hôm qua', ten_ca: 'Ca Sáng', co: '08:01', chon: chon } }; }
var DU = { phep: 1, khong_luong: 1, chu_phep: 'Bạn đang có 4 ngày phép.' };
function m(ten, mo, sua) { return { ten: ten, cho: '.gwrap', mo: mo, du_lieu: d(sua) }; }
var DON = [{ ma: 'T1', loai: 'tang_ca', nhom: 'cham_cong', ten_loai: 'Tăng ca', ten_ngay: 'Thứ Hai 04/01', ngay: '2027-01-04', ho_ten: 'Lê Mẫu Nam', bo_phan: 'Bếp Mẫu', tt: 'Đã duyệt', mau: 'g', phan_minh: 1, bo_duyet: 1,
  tom_tat: 'Làm thêm 1 giờ, hệ số 1,5, chấm ra 15:30', ly_do: 'Khách đông', tu_duyet: 'Hệ thống tự duyệt: cả ngày làm thật 9 giờ, tăng ca 1 giờ.' }];
module.exports = [
  m('1-quen-ra', CC.mo, quen(DU)),
  m('2-hoi-lai', async function (t) { await CC.mo(t); await t.click('[data-ccqr="phep"]'); await t.waitForTimeout(500); }, quen(DU)),
  m('3-het-phep', CC.mo, quen({ phep: 0, khong_luong: 1, chu_phep: 'Tháng này không còn ngày phép để trừ.' })),
  m('4-doi-may', CC.mo, { doi_may: { ma: 'D1', luc: '07:42' } }),
  { ten: '5-don-tu-duyet', cho: '.gwrap', du_lieu: Object.assign({}, DY.du_lieu, { 'vagabond.yeu_cau_ns.ds_duyet': { message: { hom_nay: '2027-01-05', dong: DON } } }),
    mo: async function (t) { await t.goto('http://vgb.thu/duyet-nhan-su?tt=da_duyet'); await t.waitForSelector('[data-dytc]', { timeout: 15000 }); await t.waitForTimeout(400); } },
  { ten: '6-cai-dat', cho: '.gwrap', du_lieu: BP.du_lieu, mo: async function (t) {
    await t.goto('http://vgb.thu/cai-dat-cham-cong'); await t.waitForSelector('[data-cdcnhom="cham"]'); await t.click('[data-cdcnhom="cham"]'); await t.waitForSelector('[data-cdcb="may_duyet_don"]');
    await t.evaluate('document.querySelector(\'[data-cdcb="hoi_quen_ra"]\').scrollIntoView({ block: "start" }); 0'); await t.waitForTimeout(400);
  } }
];
