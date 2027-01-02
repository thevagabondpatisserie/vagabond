/* v1252: dòng số tiếng còn phải làm trong tháng trên màn Chấm công. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1252_gio_thang.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var cu = require('./kich_ban_1022_cham_hoi.cjs');
var GOC = cu.filter(function (m) { return m.ten === '1-dang-lam-them'; })[0], CUA_TOI = 'vagabond.cham_cong.cua_toi';
function d(them) {
  var x = JSON.parse(JSON.stringify(GOC.du_lieu));
  Object.assign(x[CUA_TOI].message, { hoi: null, bay_gio: '2027-01-23 08:35' }, them);
  return x;
}
var PS = { thang: '2027-01', gio: 149.25, can: 208, thieu: 58.75, gio_thang: 208 };
var thang = require('./kich_ban_856_ps_thang.cjs').filter(function (m) { return m.ten === 'ps-thang'; })[0];
var BC = JSON.parse(JSON.stringify(thang.du_lieu));
var kq = BC['vagabond.cham_cong.bang_cong'].message;
kq.thang = '2027-01'; kq.hom_nay = '2027-01-16';
Object.assign(kq.nguoi[0], { nghi: { so: 1, khai: 0, tu: '2027-01', goi_y: 2, can: { 1: 208, 2: 168 } },
  dong: ['Thứ Sáu 15/01', 'Thứ Năm 14/01', 'Thứ Tư 13/01'].map(function (n, i) { return { ma: 'P' + i, ten_ngay: n, ten_ca: 'Ca phát sinh', chu: 'Ca phát sinh', vao: '08:30', ra: '17:05', phat_sinh: 1, gio_cong: 8.58, cong: 1.07 }; }) });
async function moNguoi(t) { await thang.mo(t); await t.click('[data-bcnguoi="E1"]'); await t.waitForTimeout(400); }
module.exports = [
  { ten: '3-nghi-moi-tuan', cho: '.gwrap', du_lieu: BC, mo: moNguoi },
  { ten: '4-chon-ngay-nghi', cho: '.gwrap', du_lieu: BC, mo: async function (t) { await moNguoi(t); await t.click('.shi'); await t.waitForTimeout(400); } },
  { ten: '1-truoc-khi-vao', cho: '.gwrap', mo: GOC.mo, du_lieu: d({ ca: null, nut: { viec: 'vao', chu: 'Vào ca' },
    ps_thang: Object.assign({ cau: 'Tháng 1: đã làm 149,25/208 tiếng, còn phải làm 58,75 tiếng trong 8 ngày nữa.' }, PS) }) },
  { ten: '2-dang-lam', cho: '.gwrap', mo: GOC.mo, du_lieu: d({ bay_gio: '2027-01-23 16:47', nut: { viec: 'ra', chu: 'Ra ca' },
    ca: { ma: 'L-01', ten_ca: 'Ca phát sinh', gio: '08:39 - 23:59', ten_ngay: 'Hôm nay 23/01', vao: '08:39', diem: 'Điểm Một', phat_sinh: 1 },
    ps_thang: Object.assign({ cau: 'Tháng 1: đã làm 149,25/208 tiếng, còn phải làm 58,75 tiếng trong 8 ngày nữa. Chưa tính ca đang làm.' }, PS) }) }
];
