/* v876: kịch bản máy chụp thẻ MÁY THẤY CẦN SỬA (Cài đặt chấm công, Điểm làm), chip Wifi xám trên
 * Chấm công khi mạng lệch, câu "Yêu cầu của chính bạn" trên Cấp quản lý duyệt đơn. Dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh876 --che-do bat --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_876_mang_doi.cjs
 */
'use strict';

var ns = require('./kich_ban_nhan_su.cjs');
function lay(ten) { return ns.filter(function (m) { return m.ten === ten; })[0]; }
function sao(x) { return JSON.parse(JSON.stringify(x)); }

var dl = lay('v706-diem-lam'), cc = lay('cham-cong'), dy = lay('duyet-ns');
var CDC = sao(dl.du_lieu['vagabond.cham_cong.cai_dat_xem'].message);
CDC.tinh_trang = Object.assign({}, CDC.tinh_trang, { diem: ['Cần xem 2 gợi ý', 'y'] });
CDC.goi_y_diem = [{ ma: 'd1', ten: 'D1', loai: 'mang_moi', ip: '192.0.2.44', so_luot: 14, so_nguoi: 9 },
  { ma: 'd1', ten: 'D1', loai: 'ghim_lech', vi_do: 10.7801, kinh_do: 106.7012, cach_m: 1200, so_luot: 25, so_nguoi: 6 }];
var DLCDC = Object.assign({}, dl.du_lieu, { 'vagabond.cham_cong.cai_dat_xem': { message: CDC } });

var CCT = sao(cc.du_lieu['vagabond.cham_cong.cua_toi'].message);
CCT.dk = [{ k: 'wifi', ok: null, chu: 'Wifi công ty', cach: 'Mạng đang dùng chưa có trong danh sách Wifi của điểm làm. Máy xét định vị khi bấm.' },
  { k: 'vi_tri', ok: null, chu: 'Đúng vị trí', cach: '' }, { k: 'thiet_bi', ok: 1, chu: 'Thiết bị đúng', cach: '' }];
var DLCC = Object.assign({}, cc.du_lieu, { 'vagabond.cham_cong.cua_toi': { message: CCT } });

var DY = sao(dy.du_lieu['vagabond.yeu_cau_ns.ds_duyet'].message);
DY.dong.unshift({ ma: 'Y0', loai: 'xac_nhan', nhom: 'cham_cong', ten_loai: 'Xác nhận lượt chấm', ten_ngay: 'Thứ Ba 01/12', ngay: '2026-12-01',
  ho_ten: 'Nguyễn Thử Nghiệm', bo_phan: 'Sales', diem: 'Bếp Mẫu', tt: 'Chờ duyệt', mau: 'y', ly_do: 'Ra ca lúc 16:46: chấm ngoài vị trí',
  duyet: 0, cua_minh: 1, co_anh: 1, luot_cham: 'LC-0' });
var DLDY = Object.assign({}, dy.du_lieu, { 'vagabond.yeu_cau_ns.ds_duyet': { message: DY } });

function choPhong(mo) {
  return async function (t) { await mo(t); await t.evaluate(function () { return document.fonts && document.fonts.ready; }); await t.waitForTimeout(1000); };
}
module.exports = [
  { ten: 'v876-diem-lam-goi-y', cho: '.gwrap', du_lieu: DLCDC, mo: async function (t) {
    /* Ô Cài đặt chấm công nay nằm trong Cài đặt nhân sự (một ô), không còn trên lưới Nhân sự: mở thẳng màn. */
    await t.goto('http://vgb.thu/cai-dat-cham-cong'); await t.waitForSelector('[data-cdcnhom="diem"]');
    await t.click('[data-cdcnhom="diem"]'); await t.waitForTimeout(400);
  } },
  { ten: 'v876-cham-cong-wifi-xam', cho: '.gwrap', du_lieu: DLCC, mo: choPhong(cc.mo) },
  { ten: 'v876-duyet-cua-minh', cho: '.gwrap', du_lieu: DLDY, mo: choPhong(dy.mo) }
];
