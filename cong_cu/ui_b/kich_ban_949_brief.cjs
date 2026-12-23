/* v949: màn Brief thiết kế (danh sách, form, theo dõi, nộp bản), chụp bằng ĐÚNG app_bep.js với
 * máy chủ giả. Dữ liệu bịa, ảnh vẽ bằng SVG, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_949_brief.cjs --che-do bat --khung 390x844 --ra /tmp/anh949
 */
'use strict';
function ngay(cong) { var d = new Date(); d.setDate(d.getDate() + cong); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
function anh(nen, chu) { return 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350"><rect width="1080" height="1350" fill="' + nen + '"/><circle cx="540" cy="620" r="300" fill="#fff" opacity=".85"/><text x="540" y="1150" font-size="80" text-anchor="middle" fill="#fff" font-family="sans-serif">' + chu + '</text></svg>'); }
var A1 = anh('#7a4b32', 'Bản mẫu 1'), A2 = anh('#2f5d50', 'Bản mẫu 2');
var KHONG = { xem: true, sua: false, nhan: false, nop: false, danh_dau: false, duyet: false, huy: false, tao_bai: false };
var DS = [
  { name: 'BTK-GIA-1', ten: 'Bài Facebook bánh khúc cây mẫu', loai: 'Mạng xã hội', trang_thai: 'Chờ duyệt', han: ngay(1), vong: 2, ten_lam: 'Designer Mẫu', giu: 'Marketing', qua_han: 0, anh: A2 },
  { name: 'BTK-GIA-2', ten: 'Hộp bánh Tết 6 món', loai: 'Bao bì', trang_thai: 'Cần sửa', han: ngay(-2), vong: 1, ten_lam: 'Designer Mẫu', giu: 'Designer', qua_han: 2, anh: A1 },
  { name: 'BTK-GIA-3', ten: 'Video 30 giây giới thiệu bánh mới', loai: 'Video', trang_thai: 'Chờ nhận', han: ngay(4), vong: 0, ten_lam: 'Designer Mẫu', giu: 'Designer', qua_han: 0, anh: '' },
  { name: 'BTK-GIA-4', ten: 'Menu A5 mùa xuân', loai: 'In ấn', trang_thai: 'Chờ giám đốc', han: ngay(6), vong: 1, ten_lam: 'Designer Mẫu', giu: 'Giám đốc', qua_han: 0, anh: '' }];
function brief(them, q) {
  return Object.assign({ name: 'BTK-GIA-1', ten: 'Bài Facebook bánh khúc cây mẫu', loai: 'Mạng xã hội', trang_thai: 'Chờ duyệt', vong: 2, ban_luu: 7, nguoi_lam: 'ds@mau.invalid', nguoi_giao: 'mkt@mau.invalid',
    ten_lam: 'Designer Mẫu', ten_giao: 'Marketing Mẫu', han: ngay(1), kho_chu: 'Bài đăng dọc 1080 x 1350 px, Story 1080 x 1920 px', co: 'post,story', dang_o: 'Bài đăng dọc: Facebook, Instagram, Threads', giu: 'Marketing', qua_han: 0, can_gd: 0, chuyen_gd: 0,
    chu_bat_buoc: 'Nhận đặt tới hết 23/12', muc_dich: 'Nhắc khách đặt bánh trước Giáng sinh', luu_y: '', ly_do_tra: '',
    tep: [{ ma: 'T1', vong: 1, ten: 'khuc-cay-ban-1.jpg', url: A1, anh: true }, { ma: 'T2', vong: 2, ten: 'khuc-cay-ban-2.jpg', url: A2, anh: true }],
    gop_y: [{ ma: 'G1', so: 1, vong: 1, tep: 'T1', x: 30, y: 30, chu: 'Cho bánh sáng hơn một chút', sua_vong: 2, xoa: 0 }, { ma: 'G2', so: 2, vong: 1, tep: 'T1', x: 60, y: 84, chu: 'Chữ ngày đặt to hơn', sua_vong: 0, xoa: 0 }],
    nhat_ky: [{ luc: ngay(0) + ' 10:20:00', nguoi: 'Designer Mẫu', chu: 'Nộp bản 2' }, { luc: ngay(-1) + ' 16:05:00', nguoi: 'Marketing Mẫu', chu: 'Trả lại bản 1, 2 góp ý' }],
    quyen: Object.assign({}, KHONG, q || {}) }, them || {});
}
var CAI = { soan: 1, nguoi: [{ user: 'ds@mau.invalid', ten: 'Designer Mẫu', chuc_danh: 'Designer', bo_phan: 'Marketing' }], nguoi_gan: '', nha_in: [{ name: 'NCC-MAU', ten: 'Nhà in Mẫu', nhom: 'In ấn' }],
  kho: [{ k: 'post', loai: 'Mạng xã hội', ten: 'Bài đăng dọc', co: '1080 x 1350 px', dang: 'Facebook, Instagram, Threads' }, { k: 'story', loai: 'Mạng xã hội', ten: 'Story', co: '1080 x 1920 px', dang: 'Facebook, Instagram' },
    { k: 'vuong', loai: 'Mạng xã hội', ten: 'Bài vuông', co: '1080 x 1080 px', dang: 'Facebook, Zalo OA' }, { k: 'banner', loai: 'Mạng xã hội', ten: 'Banner web', co: '1920 x 800 px', dang: 'Trang web đặt bánh' }] };
var KD = require('./du_lieu_thu.cjs').tra('/api/method/vagabond.nhan_su.khoi_dong', {}, 'quan-tri');
KD.message.brief = 1;
function sach(b) {
  return { 'vagabond.nhan_su.khoi_dong': KD,
    'vagabond.brief_thiet_ke.cai_dat': { message: CAI }, 'vagabond.brief_thiet_ke.chi_tiet': { message: b || brief({}, { duyet: true, huy: true }) },
    'vagabond.brief_thiet_ke.danh_sach': { message: { ds: DS, dem_tt: { tat_ca: 9, mo: 4, qua_han: 1, 'Chờ nhận': 1, 'Chờ duyệt': 1, 'Cần sửa': 1, 'Chờ giám đốc': 1, 'Đã duyệt': 5 }, dem_loai: { tat_ca: 4, 'Mạng xã hội': 1, 'Bao bì': 1, 'Video': 1, 'In ấn': 1 }, trang: 1, con_nua: 0, soan: 1 } } };
}
async function hub(t) { await t.click('.gt[data-nhom="KHG"]'); await t.waitForSelector('[data-go="BRIEF"]'); await t.waitForTimeout(300); }
async function ds(t) { await hub(t); await t.click('[data-go="BRIEF"]'); await t.waitForSelector('[data-brf]'); await t.waitForTimeout(400); }
async function xem(t) { await ds(t); await t.click('[data-brf="BTK-GIA-1"]'); await t.waitForSelector('[data-brfxem]'); await t.waitForTimeout(400); }
function cuon(t, id) { return t.evaluate(function (i) { var x = document.getElementById(i); if (x) x.scrollIntoView({ block: 'start' }); }, id); }
var LAM = brief({ trang_thai: 'Cần sửa', vong: 1, giu: 'Designer', ly_do_tra: 'Sửa giúp trong chiều nay', nguoi_lam: 'thu.nghiem@vagabond.thu' }, { nop: true, danh_dau: true });
LAM.gop_y.forEach(function (g) { g.sua_vong = g.so === 1 ? 2 : 0; });
module.exports = [
  { ten: 'v949-0-hub', cho: '.gwrap', du_lieu: sach(), mo: hub },
  { ten: 'v949-1-danh-sach', cho: '.gwrap', du_lieu: sach(), mo: ds },
  { ten: 'v949-2-form', cho: '.gwrap', du_lieu: sach(), mo: async function (t) {
    await ds(t); await t.click('#brfMoi'); await t.waitForSelector('#brfTen'); await t.fill('#brfTen', 'Bài Facebook bánh khúc cây mẫu'); await t.click('[data-brfco="post"]'); await t.click('[data-brfco="story"]'); await t.waitForTimeout(300); } },
  { ten: 'v949-3-form-cuoi', cho: '.gwrap', du_lieu: sach(), mo: async function (t) {
    await ds(t); await t.click('#brfMoi'); await t.waitForSelector('#brfTen'); await t.click('[data-brfloai="Bao bì"]'); await t.waitForTimeout(200); await cuon(t, 'brfDai'); await t.waitForTimeout(300); } },
  { ten: 'v949-4-duyet', cho: '.gwrap', du_lieu: sach(), mo: xem },
  { ten: 'v949-5-gop-y', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await xem(t); await t.evaluate(function () { document.querySelector('.brf-r').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); } },
  { ten: 'v949-6-designer-nop', cho: '.gwrap', du_lieu: sach(LAM), mo: async function (t) { await xem(t); } },
  { ten: 'v949-7-xem-brief', cho: '.gwrap', du_lieu: sach(brief({ trang_thai: 'Chờ nhận', vong: 0, tep: [], gop_y: [], giu: 'Designer' }, { nhan: true })), mo: xem }
];
