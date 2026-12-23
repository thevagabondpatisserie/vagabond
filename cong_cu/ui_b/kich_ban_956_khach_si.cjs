/* v956: màn Tìm khách sỉ (danh sách, thêm quán, một quán, ghi lần liên hệ), chụp bằng ĐÚNG app_bep.js với
 * máy chủ giả. Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_956_khach_si.cjs --che-do bat --khung 390x844 --ra /tmp/anh956
 */
'use strict';
function ngay(cong) { var d = new Date(); d.setDate(d.getDate() + cong); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
var TOI = 'thu.nghiem@vagabond.thu', P = 'vagabond.tim_khach_si.';
function q(ma, ten, kv, kieu, tt, hen, uoc, cuoi) { return { name: ma, ten: ten, khu_vuc: kv, kieu: kieu, trang_thai: tt, ngay_hen: hen === null ? '' : ngay(hen), con_ngay: hen, ten_phu_trach: 'Marketing Mẫu', uoc_mua: uoc, lien_he_cuoi: cuoi === null ? '' : ngay(cuoi) }; }
var DS = [q('TKS-GIA-1', 'Cà phê Mẫu Một', 'Thảo Điền', 'Specialty coffee', 'Dùng thử', -2, 6000000, -6), q('TKS-GIA-2', 'Tiệm trà Mẫu Hai', 'Quận 3', 'Tiệm trà', 'Đã liên hệ', 0, 0, -3),
  q('TKS-GIA-3', 'Khách sạn Mẫu Ba có tên khá dài để thử xuống dòng', 'Bến Nghé', 'Nhà hàng, khách sạn', 'Chưa gọi', 1, 20000000, null), q('TKS-GIA-4', 'Brunch Mẫu Bốn', 'Phú Nhuận', 'Brunch', 'Chưa gọi', 5, 0, null)];
function quan(them) {
  return Object.assign({ name: 'TKS-GIA-1', ten: 'Cà phê Mẫu Một', khu_vuc: 'Thảo Điền', kieu: 'Specialty coffee', sdt: '0900000001', nguoi_lien_he: 'Quản lý ca sáng', ban_do: 'https://maps.example.invalid/x', trang_thai: 'Dùng thử', phu_trach: TOI,
    ten_phu_trach: 'Marketing Mẫu', uoc_mua: 6000000, ngay_hen: ngay(-2), ban_luu: 3, tre: 2, si: {}, nhat_ky: [{ luc: ngay(-6) + ' 10:20:00', nguoi: 'Marketing Mẫu', kq: 'Dùng thử', chu: 'Gửi 6 croissant thử. Quán hỏi giao trước 7 giờ sáng được không.', hen: ngay(-2) },
      { luc: ngay(-9) + ' 15:05:00', nguoi: 'Marketing Mẫu', kq: 'Đã liên hệ', chu: 'Gặp quản lý ca sáng, đang dùng bánh đông lạnh.', hen: ngay(-6) }, { luc: ngay(-10) + ' 09:00:00', nguoi: 'Marketing Mẫu', kq: '', chu: 'Thêm quán vào danh sách', hen: '' }] }, them || {});
}
var KD = require('./du_lieu_thu.cjs').tra('/api/method/vagabond.nhan_su.khoi_dong', {}, 'quan-tri');
KD.message.brief = 1; KD.message.ke_hoach_mkt = 1; KD.message.tim_si = 1;
function sach(d) {
  var r = { 'vagabond.nhan_su.khoi_dong': KD };
  r[P + 'cai_dat'] = { message: { kieu: ['Quán cà phê', 'Specialty coffee', 'Sân vườn', 'Brunch', 'Tiệm trà', 'Nhà hàng, khách sạn', 'Khác'], nguoi: [{ user: TOI, ten: 'Marketing Mẫu', chuc_danh: '', bo_phan: 'Marketing' }] } };
  r[P + 'danh_sach'] = { message: { ds: DS, dem_tt: { tat_ca: 9, mo: 4, 'Chưa gọi': 2, 'Đã liên hệ': 1, 'Dùng thử': 1, 'Đã đặt': 3, 'Không hợp': 2 }, dem_hen: { tat_ca: 4, toi_hen: 2, '7_ngay': 2 }, dem_ai: { tat_ca: 4, toi: 3 }, uoc: 26000000, trang: 1, con_nua: 0 } };
  r[P + 'chi_tiet'] = { message: d || quan() };
  return r;
}
async function ds(t) { await t.click('.gt[data-nhom="KHG"]'); await t.waitForSelector('[data-go="TIMSI"]'); await t.click('[data-go="TIMSI"]'); await t.waitForSelector('[data-tks]'); await t.waitForTimeout(400); }
async function xem(t) { await ds(t); await t.click('[data-tks="TKS-GIA-1"]'); await t.waitForSelector('#tksGhi'); await t.waitForTimeout(400); }
module.exports = [
  { ten: 'v956-0-danh-sach', cho: '.gwrap', du_lieu: sach(), mo: ds },
  { ten: 'v956-1-them', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await ds(t); await t.click('#tksMoi'); await t.waitForSelector('#tksTen'); await t.fill('#tksTen', 'Cà phê Mẫu Năm'); await t.click('[data-tksk="Sân vườn"]'); await t.waitForTimeout(400); } },
  { ten: 'v956-2-them-cuoi', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await ds(t); await t.click('#tksMoi'); await t.waitForSelector('#tksPt'); await t.evaluate(function () { document.getElementById('tksPt').scrollIntoView({ block: 'end' }); window.scrollBy(0, 140); }); await t.waitForTimeout(400); } },
  { ten: 'v956-3-quan', cho: '.gwrap', du_lieu: sach(), mo: xem },
  { ten: 'v956-4-ghi', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await xem(t); await t.click('#tksGhi'); await t.waitForSelector('#tksGc'); await t.click('[data-tkskq="Đã liên hệ"]'); await t.fill('#tksGc', 'Quán thích vị bơ, xin bảng giá'); await t.click('[data-tksn]'); await t.evaluate(function () { document.getElementById('tksFg').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400); } },
  { ten: 'v956-5-da-dat', cho: '.gwrap', du_lieu: sach(quan({ trang_thai: 'Đã đặt', ngay_hen: '', si: { dang_ky: 'Chờ duyệt' } })), mo: xem }
];
