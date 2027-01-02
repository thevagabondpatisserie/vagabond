/* Mỗi lượt chụp một gói, cùng vai với lời gọi API của chup.cjs.
 * --kich-ban cong_cu/ui_b/kich_ban_1113_phan_quyen.cjs --khung 390x844
 * Chạy lần lượt --vai sales, quay-goi, giao-hang, marketing, bep-goi.
 * Không dùng quay/bep cũ vì hai bí danh đó giữ bộ vai lịch sử của máy chụp.
 */
'use strict';
const i = process.argv.indexOf('--vai');
const vai = i >= 0 ? process.argv[i + 1] : '';
const ds = ['sales', 'quay-goi', 'giao-hang', 'marketing', 'bep-goi'];
const boPhan = {sales:'Sales', 'quay-goi':'Quầy', 'giao-hang':'Giao hàng', marketing:'Marketing', 'bep-goi':'Bếp'};
if (!ds.includes(vai)) throw new Error('Chọn --vai ' + ds.join(' hoặc ') + ' để chụp v1113.');
module.exports = ds.filter(v => v === vai).map(v => ({
  ten: 'v1113-' + v + '-trang-chu', vai: v, cho: '.gwrap',
  // Người soạn/lập chưa được giao việc; Sales không vì cờ 1 mà thấy Marketing.
  du_lieu: {'vagabond.nhan_su.khoi_dong': {message: {
    toi: {full_name:'Nhân viên thử', bo_phan:boPhan[v]},
    brief: ['sales', 'marketing'].includes(v) ? 1 : 0,
    ke_hoach_mkt: ['sales', 'marketing'].includes(v) ? 1 : 0,
    tim_si: ['sales', 'marketing'].includes(v) ? 1 : 0
  }}},
  mo: async function (t) {
    await t.waitForFunction(() => !document.getElementById('tcThuQuyen') &&
      !document.body.textContent.includes('Đang tải quyền vào các ô.'));
    const h = await t.evaluate(() => {
      const b = document.getElementById('vgbBody');
      return b ? b.scrollHeight - b.clientHeight : 0;
    });
    const s = t.viewportSize();
    if (h > 0) {
      await t.setViewportSize({width: s.width, height: Math.min(s.height + h + 8, 3600)});
      await t.waitForTimeout(300);
    }
  }
}));
