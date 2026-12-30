/* v1240: Bình luận Facebook, Instagram, Threads trong Madeleine (danh sách, Tự trả lời, một bình luận). Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1240_binh_luan.cjs --che-do bat --vai sales --khung 390x844 --ra /tmp/anh1240
 */
'use strict';
var P = 'vagabond.binh_luan.';
/* Giờ máy trong ảnh đứng ở 09:30 20/11/2026 (chup.cjs). */
function luc(gio) { var d = new Date(Date.UTC(2026, 10, 20, 9, 30) - gio * 3600000), z = function (n) { return ('0' + n).slice(-2); }; return d.getUTCFullYear() + '-' + z(d.getUTCMonth() + 1) + '-' + z(d.getUTCDate()) + ' ' + z(d.getUTCHours()) + ':' + z(d.getUTCMinutes()) + ':00'; }
function d(so, kenh, loai, ten, chu, them) {
  return Object.assign({ name: 'BL-00000' + so, trang_thai: 'Chưa trả lời', mau: 'r', loai: loai, kenh: kenh, chu_bai: 'Hộp Tết Eau de Mùi, chín vị bánh cho năm mới', ten: ten, noi_dung: chu, luc: luc(so), link: 'https://vi-du.test/1', link_bai: '',
    nhap: '', nhap_boi: '', giu_vi: '', tra_loi: '', tra_loi_luc: '', nguoi_gui: '', loi: '', sdt: 0, may_gui: 0 }, them || {});
}
var DS = [
  d(1, 'fb', 'Hỏi', 'Khách Mẫu A', 'Hộp này bao nhiêu tiền và gồm những bánh gì vậy tiệm?', { nhap: 'Hộp Tết Mẫu có giá 820.000 đ và gồm 9 bánh. Kính mời Quý khách đặt tại https://thevagabondpatisserie.com/in-season/hop-mau.', nhap_boi: 'Máy soạn' }),
  d(2, 'ig', 'Chê, khiếu nại', 'khach.mau.b', 'Đợi mãi không ai trả lời', { nhap: 'The Vagabond thành thật xin lỗi Quý khách vì đã để Quý khách phải chờ. Kính mời Quý khách nhắn tin riêng cho trang để được hỗ trợ.', nhap_boi: 'Máy soạn, cần người đọc', giu_vi: 'Khách nói chuyện chưa hài lòng' }),
  d(3, 'th', 'Việc riêng của khách', 'khachmauc', 'Gọi mình số 0900 000 000 nhé', { sdt: 1 }),
  d(4, 'fb', 'Khen', 'Khách Mẫu D', 'Đẹp quá', { trang_thai: 'Đã trả lời', mau: 'g', tra_loi: 'The Vagabond trân trọng cảm ơn Quý khách.', tra_loi_luc: luc(3.8), may_gui: 1 }),
  d(5, 'ig', 'Hỏi', 'khach.mau.e', 'Nhận đặt tới ngày nào', { trang_thai: 'Đang gửi', mau: 'y', tra_loi: 'The Vagabond nhận đặt tới 01/02.' })];
/* Đúng bộ lọc mặc định: chỉ dòng chưa trả lời. */
var CHO = DS.slice(0, 3).concat([d(5, 'fb', 'Hỏi', 'Khách Mẫu G', 'Tiệm có giao Bình Dương không ạ', { nhap: 'Câu mẫu', nhap_boi: 'Máy soạn' }), d(7, 'ig', 'Khen', 'khach.mau.h', 'Hộp xinh quá trời', { nhap: 'Câu mẫu', nhap_boi: 'Máy soạn' })]);
function so(ds) { return ds.map(function (x) { return { t: x[0], ten: x[2], so: x[1] }; }); }
function kq(them) {
  return { message: Object.assign({ dong: CHO, tong: 41, con_nua: 36, luc: luc(0.1), loi: [], doi_muc: 1,
    dem_tt: so([['Chưa trả lời', 12], ['Đang gửi', 1], ['Đã trả lời', 26], ['Không cần trả lời', 2], ['Đã gỡ', 0]]), dem_kenh: so([['fb', 20, 'Facebook'], ['ig', 15, 'Instagram'], ['th', 6, 'Threads']]),
    dem_loai: so([['Hỏi', 20], ['Chê, khiếu nại', 1], ['Việc riêng của khách', 4], ['Khen', 14], ['Khác', 2]]),
    muc: [{ k: 'fb', ten: 'Facebook', muc: 'gui', boi: 'Giám Đốc Mẫu', luc: luc(2) }, { k: 'ig', ten: 'Instagram', muc: 'soan', boi: '', luc: '' }, { k: 'th', ten: 'Threads', muc: 'tat', boi: '', luc: '' }] }, them || {}) };
}
function sach(k, x) { var r = {}; r[P + 'danh_sach'] = k || kq(); r[P + 'dem'] = { message: { so: 12 } }; r[P + 'xem'] = { message: x || DS[0] }; return r; }
function toi(cho, cao) { return async function (t) { if (cao) await t.setViewportSize({ width: t.viewportSize().width, height: cao }); await t.goto('http://vgb.thu/chat-tu-van-khach?mo=binh-luan'); await t.waitForSelector(cho); await t.evaluate(function () { return document.fonts.ready; }); await t.waitForTimeout(1500); }; }
function bam(sel, cho, cao) { return async function (t) { await toi('[data-blmo]', cao)(t); await t.click(sel); await t.waitForSelector(cho); await t.waitForTimeout(600); }; }
var CHAT = require('./kich_ban_729_hop_thu.cjs').filter(function (x) { return x.ten === 'gop-ds'; })[0];
var ANH = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 80"><rect width="80" height="80" fill="#f3e3cf"/><circle cx="40" cy="42" r="22" fill="#b97a4a"/></svg>');
/* Tuần này nên đăng, ở Kế hoạch marketing, Ý tưởng. */
var YT = Object.assign({}, require('./kich_ban_954_ke_hoach.cjs').filter(function (x) { return x.ten === 'v954-9a-y-tuong'; })[0]), YTT = 'vagabond.y_tuong_marketing.danh_sach';
YT.du_lieu = Object.assign({}, YT.du_lieu); YT.du_lieu[YTT] = { message: Object.assign({}, YT.du_lieu[YTT].message, { tuan: { ket_luan: 'Bốn tuần qua, bài có giá và cách đặt ra nhiều đơn nhất.', y: [
  { k: 't1', anh: ANH, ten: 'Hộp Tết Mẫu', mo: 'Còn 120 hộp, 9 ngày chưa có bài.', hen: '2026-12-31 19:30', kenh: ['fb', 'ig', 'th'], viet: '' },
  { k: 't2', anh: ANH, ten: 'Bánh Mùa Đông Mẫu', mo: 'Còn 18 phần, bán tới 05/01, chưa có bài nào.', hen: '2027-01-02 11:30', kenh: ['fb', 'ig'], viet: '' },
  { k: 't3', anh: ANH, ten: 'Tart Mẫu', mo: 'Còn 24 phần, 12 ngày chưa có bài.', hen: '', kenh: ['ig'], viet: 'BD-GIA-1' }] } }) };
/* Số của bài đã đăng, ở Bài đăng. */
var SO = Object.assign({}, require('./kich_ban_957_goi_y_bai.cjs').filter(function (x) { return x.ten === '957-6-da-dang'; })[0]), BX = 'vagabond.bai_dang.xem';
SO.du_lieu = Object.assign({}, SO.du_lieu); SO.du_lieu[BX] = { message: Object.assign({}, SO.du_lieu[BX].message, { bai: Object.assign({}, SO.du_lieu[BX].message.bai, { kenh: [
  { k: 'fb', tt: 'Đã đăng', luc: '19:30 28/12', tu: 1, link: 'https://vi-du.test/1', so: '12.400 lượt xem · 318 tương tác · 4 đơn web, 3.280.000 đ', do_loi: '', loi: '' },
  { k: 'ig', tt: 'Đã đăng', luc: '19:31 28/12', tu: 1, link: 'https://vi-du.test/2', so: '8.900 lượt xem · 540 tương tác', do_loi: '', loi: '' },
  { k: 'th', tt: 'Đã đăng', luc: '19:32 28/12', tu: 1, link: 'https://vi-du.test/3', so: '', do_loi: 'Threads chưa cấp quyền đọc số của bài. Quản trị hệ thống cấp thêm ở Cài đặt lõi và API, mục Đăng bài mạng xã hội.', loi: '' }] }) }) };
module.exports = [
  { ten: 'v1240-0-chat', cho: '.gwrap', du_lieu: Object.assign({}, CHAT.du_lieu, sach()), mo: CHAT.mo },
  { ten: 'v1240-1-danh-sach', cho: '.gwrap', du_lieu: sach(), mo: toi('[data-blmo]') },
  { ten: 'v1240-2-chua-doc-duoc', cho: '.gwrap', du_lieu: sach(kq({ loi: LOI() })), mo: toi('[data-blmo]') },
  { ten: 'v1240-3-tu-tra-loi', cho: '.gwrap', du_lieu: sach(), mo: bam('[data-blmucmo]', '[data-blmuc]') },
  { ten: 'v1240-4-tra-loi', cho: '.gwrap', du_lieu: sach(), mo: bam('[data-blmo]', '#blChu') },
  { ten: 'v1240-4b-khach-che', cho: '.gwrap', du_lieu: sach(null, DS[1]), mo: bam('[data-blmo="BL-000002"]', '#blChu') },
  { ten: 'v1240-4c-da-tra-loi', cho: '.gwrap', du_lieu: sach(kq({ dong: DS }), DS[3]), mo: bam('[data-blmo="BL-000004"]', '#blThan') },
  { ten: 'v1240-5-het-viec', cho: '.gwrap', du_lieu: sach(kq({ dong: [], con_nua: 0 })), mo: toi('.emp') },
  { ten: 'v1240-6-tuan-nay', cho: '.gwrap', du_lieu: YT.du_lieu, mo: YT.mo },
  { ten: 'v1240-7-so-cua-bai', cho: '.gwrap', du_lieu: SO.du_lieu, mo: async function (t) { await SO.mo(t); await t.evaluate(function () { document.querySelector('#vgbBody a[target="_blank"]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400); } }
];
function LOI() { return ['Threads chưa cấp quyền đọc bình luận. Quản trị hệ thống cấp thêm ở Cài đặt lõi và API, mục Đăng bài mạng xã hội.']; }
