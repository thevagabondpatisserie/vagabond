/* v1213 khối Thư của giám đốc trên màn Hôm nay. Dữ liệu bịa, không lấy từ hộp thư hay site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1213_thu_gd.cjs --che-do bat --khung 390x844 --ra /tmp/anh1213 */
'use strict';
var nen = require('./kich_ban_822_hom_nay_gd.cjs').filter(function (k) { return k.ten === 'v822-hom-nay-gd'; })[0].du_lieu;
function t(i, ten, td, muc, tom, them) { return Object.assign({ tm: 'INBOX', uid: i, ten: ten, tieu_de: td, luc: '2026-12-29 0' + (9 - i) + ':12', spam: 0, muc: muc, tom_tat: tom }, them || {}); }
var DS = [
  t(1, 'Nền tảng Mẫu', 'Third-Party Due Diligence Questionnaire', 'xu_ly', 'Gửi bảng câu hỏi bảo mật cho ứng dụng của tiệm, cần điền trước ngày 05/01', { spam: 1 }),
  t(2, 'Ngân hàng Mẫu', 'Xác nhận hồ sơ hạn mức', 'xu_ly', 'Chờ giám đốc ký xác nhận hồ sơ hạn mức năm 2027'),
  t(3, 'Nhà cung cấp Mẫu A', 'Bảng giá bơ từ tháng 01', 'chua_ro', ''),
  t(4, 'Khách sạn Mẫu B', 'Re: Báo giá tiệc trà', 'nen_doc', 'Đồng ý báo giá, sẽ gửi số khách sau'),
  t(5, 'Đối tác Mẫu C', 'Lịch nghỉ cuối năm', 'nen_doc', 'Báo lịch nghỉ từ 31/12')];
function man(ds, them) { return { message: Object.assign({ bat: 1, dia_chi: 'giamdoc@vi-du.test', luc: '2026-12-29 09:05', tu: '2026-12-28 07:05', loi: '', ds: ds, de_biet: 14, bo: 0 }, them || {}) }; }
var TIM = { message: { q: 'Questionnaire', tong: 1, het: 1, ds: [{ tm: 'INBOX.Spam', uid: 1, ten: 'Nền tảng Mẫu', tieu_de: 'Third-Party Due Diligence Questionnaire', luc: '2026-12-29 08:12', muc_thu: 'Spam', spam: 1 }] } };
var XEM = { message: { ten: 'Nền tảng Mẫu', dia_chi: 'khong-tra-loi-tu-dong-cua-he-thong@nen-tang-mau.test', tieu_de: 'Third-Party Due Diligence Questionnaire', luc: '2026-12-29 08:12', muc_thu: 'Spam', spam: 1, tep: ['bang-cau-hoi.xlsx'],
  chu: 'Kính gửi Quý đối tác,\n\nỨng dụng của Quý đối tác cần hoàn tất bảng câu hỏi bảo mật trước ngày 05/01/2027.\n\nMở biểu mẫu: https://nen-tang-mau.test/bieu-mau/rat-dai/0123456789012345678901234567890123456789\n\nTrân trọng.' } };
function mo(bam, tim) {
  return async function (p) {
    await p.goto('http://vgb.thu/hom-nay-giam-doc');
    await p.waitForSelector('#hngdThu .card');
    await p.$eval('#hngdThu', function (e) { e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -90); });
    if (tim) await p.fill('#hthQ', 'Questionnaire');
    if (bam) { await p.click(bam); await p.waitForSelector('.shb'); }
    await p.waitForTimeout(900);
  };
}
function k(ten, m, bam, tim) { return { ten: ten, cho: '.gwrap', mo: mo(bam, tim), du_lieu: Object.assign({}, nen, { 'vagabond.thu_gd.cho_man': m, 'vagabond.thu_gd.tim': TIM, 'vagabond.thu_gd.xem': XEM }) }; }
module.exports = [k('v1213-1-khoi', man(DS)), k('v1213-2-doc-thu', man(DS), '[data-hthmo="0"]'), k('v1213-3-tim', man(DS), '[data-hthtim]', 1), k('v1213-4-noi', { message: { khai: 1 } }, '[data-hthcai]'),
  k('v1213-5-chua-noi', { message: { khai: 1 } }), k('v1213-6-cai-dat', man(DS), '[data-hthcai]'), k('v1213-7-lan-dau', man([], { luc: '', tu: '', de_biet: 0 })), k('v1213-8-loi', man(DS.slice(0, 1), { loi: 'Chưa đăng nhập được: sai mật khẩu hoặc tên đăng nhập hộp thư.' }))];
