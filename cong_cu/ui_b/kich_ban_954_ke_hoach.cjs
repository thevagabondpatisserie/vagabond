/* v954: màn Kế hoạch marketing (danh sách, lịch dịp, form, một kế hoạch), chụp bằng ĐÚNG app_bep.js với
 * máy chủ giả. Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_954_ke_hoach.cjs --che-do bat --khung 390x844 --ra /tmp/anh954
 */
'use strict';
function ngay(cong) { var d = new Date(); d.setDate(d.getDate() + cong); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
var TOI = 'thu.nghiem@vagabond.thu';
var DS = [
  { name: 'KHM-GIA-1', ten: 'Quà Tết Nguyên đán', ten_mau: 'Tết Nguyên đán', trang_thai: 'Đang chạy', ngay: ngay(46), con_ngay: 46, ngan_sach: 8000000, so_viec: 11, so_xong: 3, so_tre: 1, tiep: { ten: 'Chụp ảnh hộp quà, phong bì', han: ngay(-1) } },
  { name: 'KHM-GIA-2', ten: 'Valentine mẫu', ten_mau: 'Dịp tặng quà', trang_thai: 'Chờ giám đốc', ngay: ngay(54), con_ngay: 54, ngan_sach: 5000000, so_viec: 10, so_xong: 0, so_tre: 0, tiep: { ten: 'Chốt món chủ lực, hộp quà và ưu đãi', han: ngay(26) } },
  { name: 'KHM-GIA-3', ten: 'Ra mắt bánh mẫu', ten_mau: 'Ra mắt bánh mới', trang_thai: 'Trả lại', ngay: ngay(20), con_ngay: 20, ngan_sach: 12000000, so_viec: 10, so_xong: 1, so_tre: 0, tiep: { ten: 'Viết brief poster và ảnh web', han: ngay(3) } }];
function v(ma, ten, han, them) { return Object.assign({ ma: ma, ten: ten, loai: '', han: ngay(han), nguoi: TOI, ten_nguoi: 'Marketing Mẫu', xong: 0, xong_luc: '', tre: Math.max(0, -han), brief: '', tt_brief: '', bai_dang: '', danh_dau: 1 }, them || {}); }
function kh(them, q) {
  return Object.assign({ name: 'KHM-GIA-1', ten: 'Quà Tết Nguyên đán', mau: 'tet', ten_mau: 'Tết Nguyên đán', ngay: ngay(46), trang_thai: 'Đang chạy', ngan_sach: 8000000, da_chi: 2500000, ly_do_tra: '', ly_do_huy: '', ban_luu: 7, ten_lap: 'Marketing Mẫu', con_ngay: 46,
    viec: [v('V1', 'Chốt hộp quà Tết và bảng giá doanh nghiệp', -3, { xong: 1, tre: 0, xong_luc: ngay(-4) }), v('V2', 'Viết brief hộp quà, thiệp, phong bì', -2, { loai: 'brief', xong: 1, tre: 0, xong_luc: ngay(-2), brief: 'BTK-GIA', tt_brief: 'Đang làm' }),
      v('V3', 'Chụp ảnh hộp quà, phong bì', -1, { nguoi: 'x@mau.invalid', ten_nguoi: 'Designer Mẫu' }), v('V4', 'Viết loạt bài mở bán', 5, { loai: 'bai' }), v('V5', 'Viết brief thiệp chúc Tết', 7, { loai: 'brief' })],
    chi: [{ ma: 'C1', ngay: ngay(-1), noi_dung: 'Thuê chụp ảnh', so_tien: 2500000, nguoi: 'Marketing Mẫu', xoa: 1 }], nhat_ky: [{ luc: ngay(-1) + ' 10:20:00', nguoi: 'Marketing Mẫu', chu: 'Ghi khoản chi: Thuê chụp ảnh, 2.500.000 đ' }],
    quyen: Object.assign({ xem: true, sua: false, viec: false, chi: false, duyet: false, huy: false }, q || { sua: true, viec: true, chi: true, huy: true }) }, them || {});
}
var MAU = [['letang', 'Dịp tặng quà', 'Valentine, 8/3, 20/10, 20/11, Giáng sinh.'], ['tet', 'Tết Nguyên đán', 'Quà Tết, quà doanh nghiệp và lịch nghỉ.'], ['ramat', 'Ra mắt bánh mới', 'Từ lúc chốt tên bánh tới tuần đầu lên kệ.'], ['ngaydoi', 'Ngày đôi, ưu đãi ngắn', 'Từ 3.3 tới 12.12.'], ['sukien', 'Sự kiện tại tiệm', 'Lớp làm bánh, tiệc.'], ['trong', 'Tự ghi việc', 'Bắt đầu trống.']]
  .map(function (x) { return { k: x[0], ten: x[1], mo: x[2], viec: x[0] === 'trong' ? [] : [[45, 'Chốt hộp quà Tết và bảng giá doanh nghiệp'], [40, 'Gửi thư chào quà Tết cho khách công ty'], [30, 'Chụp ảnh hộp quà, phong bì'], [25, 'Viết loạt bài mở bán'], [0, 'Đăng lời chúc năm mới']].map(function (y) { return { lech: y[0], ten: y[1] }; }) }; });
var DIP = [['Giáng sinh', 'Tặng quà', 2, 'letang', -26], ['Tết Dương lịch', 'Nghỉ lễ', 10, 'letang', -18], ['Ông Công Ông Táo', 'Âm lịch', 39, 'letang', 11], ['Tết Nguyên đán', 'Âm lịch', 46, 'tet', 1], ['Valentine', 'Tặng quà', 54, 'letang', 26], ['Ngày đôi 3.3', 'Ngày đôi', 71, 'ngaydoi', 61]]
  .map(function (x) { return { ten: x[0], loai: x[1], ngay: ngay(x[2]), mau: x[3], bat_dau: ngay(x[4]), con: x[2], ke_hoach: x[3] === 'tet' ? [{ name: 'KHM-GIA-1', ten: 'Quà Tết Nguyên đán' }] : [] }; });
var KD = require('./du_lieu_thu.cjs').tra('/api/method/vagabond.nhan_su.khoi_dong', {}, 'quan-tri');
KD.message.brief = 1; KD.message.ke_hoach_mkt = 1;
var P = 'vagabond.ke_hoach_marketing.';
function sach(k) {
  var r = { 'vagabond.nhan_su.khoi_dong': KD };
  r[P + 'cai_dat'] = { message: { soan: 1, gd: 0, mau: MAU, nguoi: [{ user: TOI, ten: 'Marketing Mẫu', chuc_danh: '', bo_phan: 'Marketing' }] } };
  r[P + 'danh_sach'] = { message: { ds: DS, dem_tt: { tat_ca: 7, mo: 3, tre: 1, 'Chờ giám đốc': 1, 'Trả lại': 1, 'Đang chạy': 1, 'Đã xong': 4 }, dem_mau: { tat_ca: 3, tet: 1, letang: 1, ramat: 1 }, trang: 1, con_nua: 0, soan: 1 } };
  r[Y] = { message: DY };
  r['vagabond.brief_thiet_ke.cai_dat'] = { message: { soan: 1, nguoi: [{ user: TOI, ten: 'Designer Mẫu', chuc_danh: 'Designer', bo_phan: 'Marketing' }], nha_in: [], nguoi_gan: TOI,
    kho: [{ k: 'post', loai: 'Mạng xã hội', ten: 'Bài đăng dọc', co: '1080 x 1350 px', dang: 'Facebook, Instagram, Threads' }, { k: 'story', loai: 'Mạng xã hội', ten: 'Story', co: '1080 x 1920 px', dang: 'Facebook, Instagram' }] } };
  r['vagabond.brief_thiet_ke.danh_sach'] = { message: { ds: [], dem_tt: {}, dem_loai: {}, trang: 1, con_nua: 0, soan: 1 } };
  r['vagabond.chu_len_hinh.goi_y'] = { message: { bo: [{ chinh: 'Khúc cây Giáng sinh', phu: 'Nhận đặt tới hết 23/12', keu_goi: 'Đặt trước trên web' }, { chinh: 'Đêm Noel, cắt lát đầu tiên', phu: 'Khúc cây cho bàn tiệc cả nhà', keu_goi: 'Chọn cỡ bánh của bạn' }, { chinh: 'Còn khúc cây cho 24/12', phu: '', keu_goi: 'Đặt trước 23/12' }], hoi: ['Giá từ bao nhiêu?'] } };
  r[P + 'lich_ky'] = { message: { xem: 'thang', moc: ngay(0), ten: 'Tháng mẫu', truoc: ngay(-30), sau: ngay(30), hom_nay: ngay(0), hieu: '', ngay: [{ ngay: ngay(0), muc: 'trong', bai: [], viec: [], dip: [], ke_hoach: [], gio: '19:30' }], so_trong: 1, ke_hoach_mo: [] } };
  r[P + 'lich'] = { message: { ds: DIP } };
  r[P + 'chi_tiet'] = { message: k || kh() };
  return r;
}
var Y = 'vagabond.y_tuong_marketing.danh_sach';
var DY = { luu: [{ k: 'YTM-GIA', ten: 'Quay cảnh khách mở hộp quà', mo: 'Reels, xin phép khách trước.', viet: '', bo: 1 }],
  dip: [{ ten: 'Giáng sinh', ngay: ngay(2), con: 2, y: [{ k: 'a', ten: 'Đếm ngược tới Giáng sinh, mỗi ngày giới thiệu một chiếc bánh', mo: '', viet: ngay(-3) }, { k: 'b', ten: 'Nhắc hạn đặt bánh cuối cùng trước 24/12', mo: '', viet: '' }] }],
  nam: [['bep', 'Hậu trường bếp'], ['nl', 'Nguyên liệu'], ['banh', 'Câu chuyện bánh'], ['khach', 'Khách hàng'], ['phap', 'Bánh Pháp'], ['tiem', 'Tiệm, con người']].map(function (x) { return { k: x[0], ten: x[1], y: [{ k: x[0] + '1', ten: 'Một ngày của chiếc bánh', mo: 'Reels 30 giây. Quay từ lúc cân bột buổi sáng tới lúc bánh lên kệ.', viet: '' }] }; }) };
async function yt(t) { await ds(t); await t.click('[data-kmkmuc="y"]'); await t.waitForSelector('[data-kmkyv]'); await t.waitForTimeout(400); }
async function hub(t) { await t.click('.gt[data-nhom="KHG"]'); await t.waitForSelector('[data-go="KHMKT"]'); await t.waitForTimeout(300); }
async function ds(t) { await hub(t); await t.click('[data-go="KHMKT"]'); await t.waitForSelector('[data-kmk]'); await t.waitForTimeout(400); }
async function lich(t) { await ds(t); await t.click('[data-kmkmuc="lich"]'); await t.waitForSelector('[data-kmklx="dip"]'); await t.click('[data-kmklx="dip"]'); await t.waitForSelector('[data-kmkdip]'); await t.waitForTimeout(400); }
async function xem(t) { await ds(t); await t.click('[data-kmk="KHM-GIA-1"]'); await t.waitForSelector('[data-kmkx]'); await t.waitForTimeout(400); }
module.exports = [
  { ten: 'v954-0-hub', cho: '.gwrap', du_lieu: sach(), mo: hub },
  { ten: 'v954-1-danh-sach', cho: '.gwrap', du_lieu: sach(), mo: ds },
  { ten: 'v954-2-lich-dip', cho: '.gwrap', du_lieu: sach(), mo: lich },
  { ten: 'v954-3-form', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await lich(t); await t.click('[data-kmkdip="3"]'); await t.waitForSelector('#kmkTen'); await t.fill('#kmkNs', '8000000'); await t.waitForTimeout(300); } },
  { ten: 'v954-4-form-cuoi', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await lich(t); await t.click('[data-kmkdip="3"]'); await t.waitForSelector('#kmkNguoi'); await t.evaluate(function () { document.getElementById('kmkNguoi').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); } },
  { ten: 'v954-5-ke-hoach', cho: '.gwrap', du_lieu: sach(), mo: xem },
  { ten: 'v954-6-viec', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await xem(t); await t.evaluate(function () { document.querySelector('.kmk-w').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); } },
  { ten: 'v954-7-sua-viec', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await xem(t); await t.click('[data-kmksua="V3"]'); await t.waitForSelector('#kmkFv'); await t.evaluate(function () { document.getElementById('kmkFv').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); } },
  { ten: 'v954-8-giam-doc', cho: '.gwrap', du_lieu: sach(kh({ trang_thai: 'Chờ giám đốc', da_chi: 0, chi: [] }, { duyet: true })), mo: xem },
  { ten: 'v954-9a-y-tuong', cho: '.gwrap', du_lieu: sach(), mo: yt },
  { ten: 'v954-9b-y-cuoi', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await yt(t); await t.evaluate(function () { document.querySelector('[data-kmkyn]').scrollIntoView({ block: 'start' }); window.scrollBy(0, -120); }); await t.waitForTimeout(300); } },
  { ten: 'v954-9c-y-moi', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await yt(t); await t.click('#kmkYMoi'); await t.waitForSelector('#kmkYTen'); await t.waitForTimeout(300); } },
  { ten: 'v954-9d-chu', cho: '.gwrap', du_lieu: sach(), mo: async function (t) { await t.click('.gt[data-nhom="KHG"]'); await t.waitForSelector('[data-go="BRIEF"]'); await t.click('[data-go="BRIEF"]'); await t.waitForSelector('#brfMoi'); await t.click('#brfMoi'); await t.waitForSelector('#brfTen');
    await t.fill('#brfTen', 'Bài Facebook khúc cây Giáng sinh'); await t.fill('#brfMucdich', 'Nhắc khách đặt trước 23/12'); await t.click('#brfGoiY'); await t.waitForSelector('[data-brfgy="0"]'); await t.click('[data-brfgy="0"]'); await t.waitForTimeout(300);
    await t.evaluate(function () { document.querySelector('#brfChubatbuoc').scrollIntoView({ block: 'start' }); window.scrollBy(0, -130); }); await t.waitForTimeout(300); } }
];
