/* v1252: dòng số tiếng còn phải làm trong tháng trên màn Chấm công. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1252_gio_thang.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var cu = require('./kich_ban_1022_cham_hoi.cjs');
var GOC = cu.filter(function (m) { return m.ten === '1-dang-lam-them'; })[0], CUA_TOI = 'vagabond.cham_cong.cua_toi';
function d(them) {
  var x = JSON.parse(JSON.stringify(GOC.du_lieu));
  Object.assign(x[CUA_TOI].message, { hoi: null, bay_gio: '2026-12-23 08:35' }, them);
  return x;
}
var PS = { thang: '2026-12', gio: 149.25, can: 216, thieu: 66.75, gio_thang: 216 };
module.exports = [
  { ten: '1-truoc-khi-vao', cho: '.gwrap', mo: GOC.mo, du_lieu: d({ ca: null, nut: { viec: 'vao', chu: 'Vào ca' },
    ps_thang: Object.assign({ cau: 'Tháng 12: đã làm 149,25/216 tiếng, còn phải làm 66,75 tiếng trong 8 ngày nữa.' }, PS) }) },
  { ten: '2-dang-lam', cho: '.gwrap', mo: GOC.mo, du_lieu: d({ bay_gio: '2026-12-23 16:47', nut: { viec: 'ra', chu: 'Ra ca' },
    ca: { ma: 'L-01', ten_ca: 'Ca phát sinh', gio: '08:39 - 23:59', ten_ngay: 'Hôm nay 23/12', vao: '08:39', diem: 'Điểm Một', phat_sinh: 1 },
    ps_thang: Object.assign({ cau: 'Tháng 12: đã làm 149,25/216 tiếng, còn phải làm 66,75 tiếng trong 8 ngày nữa. Chưa tính ca đang làm.' }, PS) }) }
];
