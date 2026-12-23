/* v942: màn Chấm công khi hồ sơ nhân sự chưa xong. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_942_cham_cong_ho_so.cjs --che-do bat --khung 390x844 --ra /tmp/anh942
 */
'use strict';
function mo(t) { return t.click('.gt[data-nhom="NS"]').then(function () { return t.waitForSelector('[data-go="NSCC"]'); }).then(function () { return t.click('[data-go="NSCC"]'); }).then(function () { return t.waitForTimeout(700); }); }
function man(ten, tt) {
  return { ten: ten, cho: '.gwrap', mo: mo, du_lieu: {
    'vagabond.nhan_su.khoi_dong': { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: ['Sales User'], toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Sales' }, quyen_nen: null, ho_so_nv: null, cham_cong: { nv: 0, ql: 0, cho_duyet: 0 } } },
    'vagabond.cham_cong.cua_toi': { message: { co_ho_so: 0, bay_gio: '2026-12-22 08:10', ten_tk: 'Nguyễn Thử Nghiệm', tk: 'nguyen.thu.nghiem@example.com', hs_tt: tt } } } };
}
module.exports = [man('cc-chua-gui', 'Chưa gửi'), man('cc-cho-duyet', 'Chờ duyệt'), man('cc-khong-ho-so', '')];
