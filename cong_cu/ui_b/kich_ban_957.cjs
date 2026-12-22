/* v957: kịch bản máy chụp Tăng ca. Dữ liệu bịa cho việc chụp.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --che-do bat --khung 390x844,1366x860 --kich-ban cong_cu/ui_b/kich_ban_957.cjs
 */
'use strict';

var ns = require('./kich_ban_nhan_su.cjs');
function goc(ten) { return ns.filter(function (m) { return m.ten === ten; })[0]; }
function voi(ten, cua, sua) { var d = JSON.parse(JSON.stringify(goc(ten).du_lieu)); sua(d[cua].message); return d; }

var CA = [{ ma: 'T1', ten_ngay: 'Hôm nay', ten_ca: 'Full Tối', vao: '13:55', ra: '23:47', chu: 'Đúng giờ', mau: 'g' }, { ma: 'T2', ten_ngay: 'Thứ Hai 14/12', ten_ca: 'Full Tối', vao: '13:58', ra: '23:05', chu: 'Đúng giờ', mau: 'g' },
  { ma: 'T3', ten_ngay: 'Chủ Nhật 13/12', ten_ca: 'Full Tối', vao: '13:52', ra: '22:50', chu: 'Đúng giờ', mau: 'g' }];
var cc = voi('cham-cong', 'vagabond.cham_cong.cua_toi', function (x) {
  Object.assign(x, { ca: null, nut: { viec: 'vao', chu: 'Vào ca' }, viec: null, chan: '', gan_day: CA, tang_ca: { gui: { T2: 'Tăng ca 1 giờ: đã duyệt' }, ds: [
    { ma: 'T3', ten_ngay: 'Chủ Nhật 13/12', ten_ca: 'Full Tối', het: '22:00', ra: '22:50', phut: 45, con: 1200, khong: 1 },
    { ma: 'T1', ten_ngay: 'Hôm nay', ten_ca: 'Full Tối', het: '22:00', ra: '23:47', phut: 105, con: 1200, khong: 0 }] } });
});
var dy = voi('duyet-ns', 'vagabond.yeu_cau_ns.ds_duyet', function (x) {
  function y(ma, ten, phu, canh) { return { ma: ma, loai: 'tang_ca', nhom: 'cham_cong', ten_loai: 'Tăng ca', ten_ngay: 'Thứ Ba 01/12', ngay: '2026-12-01', ho_ten: ten, bo_phan: 'Phục vụ', diem: 'Điểm Mẫu', tt: 'Chờ duyệt', mau: 'y',
    tom_tat: 'Làm thêm 1 giờ 45 phút, hệ số 1,5, chấm ra 23:47', phu: phu, ly_do: 'Khách đông', duyet: 1, canh_bao: canh }; }
  x.dong = [y('Y7', 'Trần Mẫu Ngọc', 'tháng này đã duyệt 6 giờ', ''), y('Y8', 'Lê Mẫu Nam', 'tháng này đã duyệt 19 giờ', 'Duyệt thêm là quá 20 giờ trong tháng, cần Kế toán duyệt.')];
});
var cd = voi('v706-bo-phan', 'vagabond.cham_cong.cai_dat_xem', function (x) { Object.assign(x.cd, { tang_ca: 1, ngay_le: ['2027-02-05', '2027-02-06', '2027-02-07', '2027-02-08', '2027-02-09'], dang_ky_ca: 1, dang_ky_truoc_ngay: 1 }); });

cd['vagabond.bao_cao_ns.cai_dat_tong_quan'] = goc('v712-cai-dat-gom').du_lieu['vagabond.bao_cao_ns.cai_dat_tong_quan'];

module.exports = [
  { ten: 'ot-cham-cong', cho: '.gwrap', du_lieu: cc, mo: goc('cham-cong').mo },
  { ten: 'ot-gan-day', cho: '.gwrap', du_lieu: cc, mo: async function (t) { await goc('cham-cong').mo(t); await t.evaluate(function () { document.querySelector('[data-tcgui="T3"]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); } },
  { ten: 'ot-gui', cho: '.gwrap', du_lieu: cc, mo: async function (t) { await goc('cham-cong').mo(t); await t.click('[data-tcthe] [data-tcgui]'); await t.waitForTimeout(300); await t.click('[data-tcld="Khách đông"]'); await t.waitForTimeout(200); } },
  { ten: 'ot-duyet', cho: '.gwrap', du_lieu: dy, mo: goc('duyet-ns').mo },
  { ten: 'ot-cai-dat', cho: '.gwrap', du_lieu: cd, mo: async function (t) { await goc('v712-cai-dat-gom').mo(t); await t.waitForSelector('[data-nsgmo]'); await t.getByText('Yêu cầu và duyệt').first().click(); await t.waitForSelector('[data-cdclethem]'); await t.waitForTimeout(400); await t.evaluate(function () { document.querySelector('[data-cdclethem]').scrollIntoView({ block: 'end' }); }); await t.waitForTimeout(300); } }
];
