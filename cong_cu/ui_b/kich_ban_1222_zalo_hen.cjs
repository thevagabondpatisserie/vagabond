/* v1222 Tin hẹn gửi trên màn Hôm nay của giám đốc. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1222_zalo_hen.cjs --che-do bat --khung 390x844 --ra /tmp/anh1222 */
'use strict';
var nen = require('./kich_ban_822_hom_nay_gd.cjs').filter(function (k) { return k.ten === 'v822-hom-nay-gd'; })[0].du_lieu;
function x(i, ten, chu, them) { return Object.assign({ ma: 'H' + i, tt: 'Chờ duyệt', hen: '2026-12-30 08:00', nguoi: ten, k: 'k' + i, ten: ten, chu: chu, loi: '' }, them || {}); }
var DS = [x(1, 'Nhân viên Mẫu A', 'Đơn mẫu mới về 600 túi, họ còn phải giao 400 túi nữa\n\nEm hối họ giao nốt đi'), x(2, 'Nhóm Mẫu Bán hàng và Chăm sóc khách', 'App mới cập nhật, các em tải lại app rồi làm theo mấy cái này'),
  x(3, 'Kế toán Mẫu', 'Chị coi giúp em khoản này là tiền gì', { k: '', ten: '' }), x(4, 'Nhân viên Mẫu B', 'Em sửa lời chào giúp anh', { tt: 'Đã duyệt' }),
  x(5, 'Nhân viên Mẫu C', 'Đoạn còn lại', { tt: 'Chưa rõ', loi: 'Đã gửi 1 trên 2 đoạn. Mất phản hồi từ Pancake nên chưa rõ đoạn đầu dưới đây đã tới chưa. Mở Zalo kiểm lại, còn thiếu thì gửi trên Zalo.' })];
var MAN = { message: { bat: 1, trang: 'pzl_800000000000000009', co_ma: 1, tt: { luc: '2026-12-30 07:01', ok: 1, chu: '' }, ds: [], bo: [], hen: DS } };
function mo(bam) {
  return async function (t) {
    await t.goto('http://vgb.thu/hom-nay-giam-doc');
    await t.waitForSelector('[data-hzhmo]');
    await t.$eval('[data-hzhmo]', function (e) { e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -170); });
    if (bam) { await t.click(bam); await t.waitForSelector('.sh'); }
    await t.waitForTimeout(900);
  };
}
function k(ten, bam) { return { ten: ten, cho: '.gwrap', mo: mo(bam), du_lieu: Object.assign({}, nen, { 'vagabond.zalo_gd.cho_man': MAN, 'vagabond.zalo_gd_hen.khung': { message: { du: 1, ds: [] } } }) }; }
module.exports = [k('v1222-1-khoi'), k('v1222-2-tin', '[data-hzhmo="H1"]'), k('v1222-3-duyet-ca', '[data-hzhca]'), k('v1222-4-chua-ro', '[data-hzhmo="H5"]')];
