/* v1192, v1310 dòng Zalo của giám đốc cuối màn Hôm nay của giám đốc. Dữ liệu bịa, không lấy từ Zalo hay site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1192_zalo_gd.cjs --che-do bat --khung 390x844 --ra /tmp/anh1191 */
'use strict';
var nen = require('./kich_ban_822_hom_nay_gd.cjs').filter(function (k) { return k.ten === 'v822-hom-nay-gd'; })[0].du_lieu;
function c(i, ten, muc, tom, soan, tin, them) { return Object.assign({ ma: 'M' + i, dau: 'd' + i, ten: ten, nhom: 0, muc: muc, tt: 'Chờ duyệt', luc: '2026-12-29 14:5' + i, tom_tat: tom, soan: soan, loi: '', tin: tin }, them || {}); }
var DS = [
  c(1, 'Nhóm Mẫu Kho và Mua hàng', 'quyet', 'Xin duyệt mua thêm một tủ mát cho quầy, giá 18 triệu', 'Anh xem báo giá rồi trả lời em trong hôm nay nhé. Em gửi anh thêm kích thước tủ.',
    [{ ra: 0, ai: 'Nhân viên Mẫu A', chu: 'Dạ tủ mát ở quầy yếu rồi ạ' }, { ra: 1, ai: '', chu: 'Còn bảo hành không em' }, { ra: 0, ai: 'Nhân viên Mẫu A', chu: 'Dạ hết rồi. Bên bán báo 18 triệu một tủ mới, anh duyệt giúp em để kịp cuối tuần ạ' }], { nhom: 1 }),
  c(2, 'Nhân viên Mẫu B', 'tra_loi', 'Hỏi màn nào xem phiếu xuất huỷ hôm qua', 'Em cho anh hỏi em cần xem phiếu của kho nào để anh chỉ đúng màn nhé.', [{ ra: 0, ai: 'Nhân viên Mẫu B', chu: 'Anh ơi phiếu xuất huỷ hôm qua em xem ở đâu ạ' }]),
  c(3, 'Đối tác Mẫu C', 'tra_loi', 'Hẹn gặp chiều thứ Sáu', '', [{ ra: 0, ai: 'Đối tác Mẫu C', chu: 'Chiều thứ Sáu mình gặp được không anh' }], { tt: 'Chưa rõ' }),
  c(4, 'Nhân viên Mẫu D', 'tra_loi', 'Hỏi lịch nghỉ Tết', 'Anh xem lịch rồi báo em sau nhé.', [{ ra: 0, ai: 'D', chu: 'Tết mình nghỉ mấy ngày anh' }])];
function man(ds, them) { return { message: Object.assign({ bat: 1, trang: 'pzl_800000000000000009', co_ma: 1, tt: { luc: '2026-12-29 15:01', ok: 1, chu: '' }, ds: ds, bo: [{ ma: 'X1', ten: 'Người nhà Mẫu' }] }, them || {}) }; }
function mo(bam) {
  return async function (t) {
    await t.goto('http://vgb.thu/hom-nay-giam-doc');
    await t.waitForSelector('#hngdZalo .card');
    await t.$eval('#hngdZalo', function (e) { e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -90); });
    if (bam) { await t.click(bam); await t.waitForSelector('.shb'); }
    await t.waitForTimeout(900);
  };
}
function k(ten, m, bam) { return { ten: ten, cho: '.gwrap', mo: mo(bam), du_lieu: Object.assign({}, nen, { 'vagabond.zalo_gd.cho_man': m }) }; }
var GOI = 'https://api.anthropic.com/v1/claude_code/routines/trig_MauGia123/fire';
function cuon(ten, goi) {
  var x = k(ten, man(DS, { nv: 9, goi: goi }), '[data-hzlcai]'), truoc = x.mo;
  x.mo = async function (t) { await truoc(t); await t.$eval('#hzlGoiDc', function (e) { e.parentNode.scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); };
  return x;
}
module.exports = [k('v1192-1-khoi', man(DS)), k('v1192-3-cai-dat', man(DS), '[data-hzlcai]'),
  cuon('v1405-1-chua-khai', { co: 0, dia_chi: '', luc: '', loi: '' }), cuon('v1405-2-dang-goi', { co: 1, dia_chi: GOI, luc: '2026-12-29 14:55', loi: '' }),
  cuon('v1405-3-ma-hong', { co: 1, dia_chi: GOI, luc: '2026-12-29 14:55', loi: 'Claude không nhận mã kết nối. Tạo mã mới trên claude.ai rồi dán lại ở đây.' }),
  k('v1192-4-khong-co-tin', man([])), k('v1192-5-chua-noi', { message: { khai: 1 } }), k('v1192-6-loi-pancake', man([], { tt: { luc: '2026-12-29 15:01', ok: 0, chu: 'Pancake không nhận Mã truy cập trang. Lấy lại mã ở Pancake, Cài đặt trang, Công cụ, ô Public API access token rồi dán vào Cài đặt.' } }))];
