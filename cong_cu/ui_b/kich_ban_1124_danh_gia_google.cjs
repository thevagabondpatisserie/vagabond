/* v1127: màn Đánh giá Google (danh sách, trả lời, chưa nối, hết việc), ô trong phân hệ Khách hàng. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1124_danh_gia_google.cjs --che-do bat --vai sales --khung 390x844 --ra /tmp/anh1124
 */
'use strict';
var P = 'vagabond.danh_gia_google.';
function luc(gioTruoc) { var d = new Date(Date.now() - gioTruoc * 3600000), z = function (n) { return ('0' + n).slice(-2); }; return d.getFullYear() + '-' + z(d.getMonth() + 1) + '-' + z(d.getDate()) + ' ' + z(d.getHours()) + ':' + z(d.getMinutes()) + ':00'; }
function d(ma, sao, ten, chu, them) {
  return Object.assign({ name: ma, trang_thai: 'Chưa trả lời', mau: 'r', sao: sao, ten_khach: ten, ten_dia_diem: '9 Phố Mẫu', noi_dung: chu, ban_dich: '', anh: [], tao_luc: luc(3), sua_luc: luc(3), tra_loi: '', tra_loi_luc: '', ly_do_tu_choi: '',
    nhap: 'Kính chào Quý khách, The Vagabond xin lỗi vì Quý khách đã phải chờ lâu trong lần ghé vừa qua. Chúng tôi trân trọng góp ý này và sẽ xem lại cách phục vụ vào giờ đông khách. Rất mong được đón tiếp Quý khách trong lần tới. Trân trọng.', nhap_boi: 'AI', nguoi_gui: '', khach_sua: 0, link: 'https://vi-du.invalid/danh-gia' }, them || {});
}
var ANH = ['#e8c39e', '#9db98f', '#c98f8f', '#8fa9c9', '#b9a3d0', '#d9c26b'].map(function (m) { return 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="90" height="120"><rect width="90" height="120" fill="' + m + '"/><circle cx="45" cy="60" r="26" fill="#fff"/></svg>'); });
var DS = [d('DGG-1', 2, 'Khách Mẫu A', 'Bánh ngon nhưng mình đợi gần ba mươi phút mới có nước. Nhân viên dễ thương, quán đẹp.'),
  d('DGG-2', 5, 'Khách Mẫu B có tên khá dài để thử', '', { nhap_boi: 'Câu mẫu', sua_luc: luc(20), anh: ANH }),
  d('DGG-3', 4, 'Khách Mẫu C', 'Lovely croissant and calm space.', { ten_dia_diem: '12 Đường Thử', nhap: 'Dear guest, thank you.', nhap_boi: 'Quầy Mẫu', sua_luc: luc(50) }),
  d('DGG-4', 1, '', 'Gọi giao bánh mà trễ một tiếng.', { nhap: '', nhap_boi: '', sua_luc: '2025-11-02 18:20:00' })];
function kq(them) {
  return { message: Object.assign({ dong: DS, tong: 34, con_nua: 30, noi: 1, da_doc: 1, quan_tri: 0, loi: '', luc: luc(0.1),
    ho_so: [{ ten: '9 Phố Mẫu', tb: 4.6, tong: 1234 }, { ten: '12 Đường Thử', tb: 4.8, tong: 86 }],
    dem_tt: [{ t: 'Chưa trả lời', so: 34 }, { t: 'Chờ Google duyệt', so: 1 }, { t: 'Đã trả lời', so: 210 }, { t: 'Google từ chối', so: 1 }, { t: 'Đã gỡ trên Google', so: 0 }],
    dem_sao: [[5, 20], [4, 8], [3, 3], [2, 2], [1, 1]].map(function (x) { return { t: x[0], so: x[1] }; }), dem_cua_hang: [{ t: '9 Phố Mẫu', so: 30 }, { t: '12 Đường Thử', so: 4 }] }, them || {}) };
}
function sach(k, x) { var r = {}; r[P + 'danh_sach'] = k || kq(); r[P + 'dem'] = { message: { so: 34 } }; r[P + 'xem'] = { message: Object.assign({ bao: '' }, x || DS[0]) }; return r; }
function toi(cho, cao) { return async function (t) { if (cao) await t.setViewportSize({ width: 390, height: cao }); await t.goto('http://vgb.thu/danh-gia-google'); await t.waitForSelector(cho); await t.evaluate(function () { return document.fonts.ready; }); await t.waitForTimeout(1500); }; }
async function mo(t) { await toi('[data-dggmo]', 1150)(t); await t.click('[data-dggmo]'); await t.waitForSelector('#dggChu'); await t.waitForTimeout(500); }
var CHAT = require('./kich_ban_729_hop_thu.cjs').filter(function (x) { return x.ten === 'gop-ds'; })[0];
module.exports = [
  { ten: 'v1127-6-chat', cho: '.gwrap', du_lieu: Object.assign({}, CHAT.du_lieu, sach()), mo: CHAT.mo },
  { ten: 'v1127-0-phan-he', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await t.click('.gt[data-nhom="KHG"]'); await t.waitForSelector('[data-go="DGGOOG"]'); await t.waitForTimeout(500); } },
  { ten: 'v1127-1-danh-sach', cho: '.gwrap', du_lieu: sach(), mo: toi('[data-dggmo]', 1150) },
  { ten: 'v1171-tu-tra-loi', cho: '.gwrap', du_lieu: sach(kq({ tu_gui: { muc: 'khen', boi: 'Giám Đốc Mẫu', luc: luc(2), doi: 1 } })), mo: toi('[data-dggmo]', 1150) },
  { ten: 'v1127-2-tra-loi', cho: '.gwrap', du_lieu: sach(), mo: mo },
  { ten: 'v1127-3-da-tra-loi', cho: '.gwrap', du_lieu: sach(null, d('DGG-1', 2, 'Khách Mẫu A', 'Bánh ngon nhưng chờ lâu.', { trang_thai: 'Google từ chối', tra_loi: 'Quý khách vui lòng gọi số của cửa hàng.', tra_loi_luc: luc(1), ly_do_tu_choi: 'Câu có số điện thoại.', nguoi_gui: 'Sales Mẫu', khach_sua: 1, nhap: '' })), mo: mo },
  { ten: 'v1127-4-chua-noi', cho: '.gwrap', du_lieu: sach(kq({ noi: 0, da_doc: 0, quan_tri: 1, dong: [], con_nua: 0, ho_so: [], dem_tt: [], dem_sao: [], dem_cua_hang: [] })), mo: toi('[data-dggnoi]') },
  { ten: 'v1127-5-het-viec', cho: '.gwrap', du_lieu: sach(kq({ dong: [], con_nua: 0 })), mo: toi('.emp') }
];
