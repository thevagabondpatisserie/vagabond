/* v1288: brief quay video (form, từng cảnh, phiếu của người quay), chụp bằng ĐÚNG app_bep.js với máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1288_quay_video.cjs --che-do bat --khung 390x844 --ra /tmp/anh1288
 */
'use strict';
function ngay(cong) { var d = new Date(); d.setDate(d.getDate() + cong); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
var KHONG = { xem: true, sua: false, nhan: false, nop: false, danh_dau: false, duyet: false, huy: false, tao_bai: false, quay: false };
var CANH = [
  { id: 'a1', hinh: 'Sô cô la chảy thành dải xuống mặt đá, tay chưa vào khung', goc: 'Cận cảnh, máy sát mặt đá', loi: '', chu: '', giay: 3 },
  { id: 'a2', hinh: 'Cây trét miết sô cô la ra rồi gom lại, lặp ba lần', goc: 'Từ trên xuống, máy đứng yên', loi: 'Sô cô la không nghe lời người vội.', chu: '', giay: 8 },
  { id: 'a3', hinh: 'Chấm một chút lên môi để thử nhiệt', goc: 'Ngang vai, nghiêng nhẹ', loi: 'Tôi chờ tới khi nó nguội vừa đủ.', chu: '', giay: 6 },
  { id: 'a4', hinh: 'Bẻ đôi thanh sô cô la, nghe tiếng giòn', goc: 'Cận hai tay, thu tiếng thật', loi: '', chu: 'Vừa đủ', giay: 5 }];
function kb(them) {
  return Object.assign({ tham_khao: [{ link: 'https://www.instagram.com/reel/GIA-MAU-01', hoc: ['Nhạc', 'Góc quay'], ghi: 'Đoạn 0:05 máy lướt sát mặt bàn' }],
    nhac: { bai: '', doan: '0:15 tới 0:45', cach: 'Nền nhỏ dưới giọng đọc' }, giong: 'Thu giọng riêng', quay: { noi: 'Bếp bánh, cạnh bàn đá', ngay: 'Sáng thứ Năm', nguoi: 'Bếp trưởng, chỉ quay tay', mon: '2 kg sô cô la, cây trét, mặt đá sạch' },
    canh: CANH.map(function (x) { return Object.assign({ xong: 0, y_quay: '' }, x); }), canh_them: [] }, them || {});
}
var KBQ = kb({ canh_them: [{ id: 'c1', hinh: 'Hơi thở nhìn qua lớp kính mờ', xong: 0 }] });
KBQ.canh[0].xong = 1; KBQ.canh[1].y_quay = 'Thêm một góc thấp ngang mặt đá, thấy ánh đèn trên sô cô la';
function brief(them, q) {
  return Object.assign({ name: 'BTK-GIA-3', ten: 'Tạo nhiệt sô cô la', loai: 'Video', kenh: 'Pastry Monk Ted', trang_thai: 'Đang làm', vong: 0, ban_luu: 7, nguoi_lam: 'thu.nghiem@vagabond.thu', nguoi_giao: 'mkt@mau.invalid',
    ten_lam: 'Người Quay Mẫu', ten_giao: 'Marketing Mẫu', han: ngay(3), kho_chu: 'Video dọc 9:16 1080 x 1920 px, dài 30 giây', co: 'v916', thoi_luong: 30, dang_o: 'Video dọc 9:16: Reels, TikTok, Story', giu: 'Người quay', qua_han: 0, can_gd: 1, chuyen_gd: 0,
    chu_bat_buoc: '', muc_dich: 'Người xem thấy sự kiên nhẫn của nghề bánh', luu_y: 'Ánh sáng ban ngày, không nền đen', ly_do_tra: '', tep: [], gop_y: [], kich_ban: KBQ, nhac_quay: [],
    nhat_ky: [{ luc: ngay(0) + ' 10:20:00', nguoi: 'Người Quay Mẫu', chu: 'Nhận việc' }], quyen: Object.assign({}, KHONG, q || {}) }, them || {});
}
var CAI = { soan: 1, nguoi: [{ user: 'quay@mau.invalid', ten: 'Người Quay Mẫu', chuc_danh: 'Quay dựng video', bo_phan: 'Marketing' }], nguoi_gan: '', nguoi_gan_video: 'quay@mau.invalid', nha_in: [],
  kho: [{ k: 'v916', loai: 'Video', ten: 'Video dọc 9:16', co: '1080 x 1920 px', dang: 'Reels, TikTok, Story' }, { k: 'v45', loai: 'Video', ten: 'Video 4:5', co: '1080 x 1350 px', dang: 'Bảng tin' }, { k: 'v169', loai: 'Video', ten: 'Video ngang 16:9', co: '1920 x 1080 px', dang: 'YouTube' }],
  video: { kenh: ['The Vagabond', 'Pastry Monk Ted'], hoc: ['Nhạc', 'Góc quay', 'Cách dựng', 'Ý tưởng', 'Chữ trên hình'], cach_nhac: ['Cắt hình theo nhịp', 'Nền nhỏ dưới giọng đọc', 'Chỉ lấy không khí'],
    giong: ['Người trong hình tự đọc', 'Thu giọng riêng', 'Không có giọng đọc'], tran_tham_khao: 5, tran_canh: 12, tieng_giay: 3 } };
var KD = require('./du_lieu_thu.cjs').tra('/api/method/vagabond.nhan_su.khoi_dong', {}, 'quan-tri');
KD.message.brief = 1;
var DS = [{ name: 'BTK-GIA-3', ten: 'Tạo nhiệt sô cô la', loai: 'Video', kenh: 'Pastry Monk Ted', trang_thai: 'Đang làm', han: ngay(3), vong: 0, ten_lam: 'Người Quay Mẫu', giu: 'Người quay', qua_han: 0, anh: '' },
  { name: 'BTK-GIA-1', ten: 'Bài Facebook bánh khúc cây mẫu', loai: 'Mạng xã hội', kenh: '', trang_thai: 'Chờ duyệt', han: ngay(1), vong: 2, ten_lam: 'Designer Mẫu', giu: 'Marketing', qua_han: 0, anh: '' }];
function sach(b) {
  return { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.brief_thiet_ke.cai_dat': { message: CAI }, 'vagabond.brief_thiet_ke.chi_tiet': { message: b },
    'vagabond.kich_ban_video.goi_y': { message: { canh: CANH, hoi: ['Ai đọc lời, bếp trưởng hay thu giọng riêng?'] } },
    'vagabond.brief_thiet_ke.danh_sach': { message: { ds: DS, dem_tt: { tat_ca: 2, mo: 2, 'Đang làm': 1, 'Chờ duyệt': 1 }, dem_loai: { tat_ca: 2, 'Mạng xã hội': 1, 'Video': 1 }, trang: 1, con_nua: 0, soan: 1, soan_video: 1 } } };
}
async function ds(t) { await t.click('.gt[data-nhom="MKT"]'); await t.waitForSelector('[data-go="BRIEF"]'); await t.waitForTimeout(300); await t.click('[data-go="BRIEF"]'); await t.waitForSelector('[data-brf]'); await t.waitForTimeout(400); }
async function link(t) { await t.click('#kbvThemLink'); await t.waitForSelector('#hqIn'); await t.fill('#hqIn', 'https://www.instagram.com/reel/GIA-MAU-01'); await t.click('[data-hqok]'); await t.waitForSelector('[data-kbvhoc]'); }
async function form(t) {
  await ds(t); await t.click('#brfMoiVideo'); await t.waitForSelector('#kbvThemLink'); await t.click('[data-kbvkenh="Pastry Monk Ted"]');
  await t.fill('#brfTen', 'Tạo nhiệt sô cô la'); await t.fill('#brfMucdich', 'Người xem thấy sự kiên nhẫn của nghề bánh'); await link(t);
  await t.click('[data-kbvhoc="0|Nhạc"]'); await t.click('[data-kbvhoc="0|Góc quay"]'); await t.fill('#kbv_nhac_doan', '0:15 tới 0:45'); await t.click('[data-kbvcach="Nền nhỏ dưới giọng đọc"]'); await t.click('[data-kbvgiong="Thu giọng riêng"]'); await t.waitForTimeout(300);
}
function cuon(t, q) { return t.evaluate(function (x) { var o = document.querySelector(x); if (o) o.scrollIntoView({ block: 'start' }); window.scrollBy(0, -70); }, q); }
async function xem(t) { await ds(t); await t.click('[data-brf="BTK-GIA-3"]'); await t.waitForSelector('[data-brfxem]'); await t.waitForTimeout(400); }
var QUAY = brief({}, { nop: true, quay: true });
/* Video mẫu đặt ở biến VIDEO_MAU (tệp mp4 bất kỳ); không có thì khung phát hiện câu máy không phát được. */
var MAU = process.env.VIDEO_MAU ? require('fs').readFileSync(process.env.VIDEO_MAU) : null;
function vd(ma, vong, them) { return Object.assign({ ma: ma, loai: 'Bản nộp', vong: vong, ten: 'video-brief-btk-gia-3_ban-' + vong + '_a1b2c3d4.mp4', url: '/private/files/' + ma + '.mp4', link: '', anh: false, video: 1, da_xoa: 0 }, them || {}); }
var GY = [{ ma: 'g1', vong: 1, so: 1, tep: 'v1', x: 0, y: 0, chu: '0:03 cắt nhanh hơn, vào cảnh chậm quá', nguoi: 'Marketing Mẫu', sua_vong: 2, xoa: 0 }, { ma: 'g2', vong: 2, so: 2, tep: 'v2', x: 0, y: 0, chu: '0:12 nhạc to hơn lời đọc', nguoi: 'Giám đốc Mẫu', sua_vong: 0, xoa: 1 }];
var DUYET = brief({ trang_thai: 'Chờ giám đốc', giu: 'Giám đốc', vong: 2, tep: [vd('v1', 1), vd('v2', 2)], gop_y: GY }, { duyet: true });
async function xemVideo(t) {
  if (MAU) await t.route('**/private/files/*.mp4', function (r) {
    var m = /bytes=(\d+)-(\d*)/.exec(r.request().headers().range || ''), a = m ? +m[1] : 0, b = m && m[2] ? Math.min(+m[2], MAU.length - 1) : MAU.length - 1;
    return r.fulfill({ status: m ? 206 : 200, contentType: 'video/mp4', headers: Object.assign({ 'accept-ranges': 'bytes' }, m ? { 'content-range': 'bytes ' + a + '-' + b + '/' + MAU.length } : {}), body: MAU.subarray(a, b + 1) });
  });
  await xem(t); await t.waitForTimeout(1500);
}
module.exports = [
  { ten: 'v1288-1-danh-sach', cho: '.gwrap', du_lieu: sach(QUAY), mo: ds },
  { ten: 'v1288-2-form', cho: '.gwrap', du_lieu: sach(QUAY), mo: form },
  { ten: 'v1288-3-form-canh', cho: '.gwrap', du_lieu: sach(QUAY), mo: async function (t) { await form(t); await t.click('#kbvAi'); await t.waitForSelector('[data-kbvmo]'); await cuon(t, '#kbv_quay_mon'); await t.waitForTimeout(400); } },
  { ten: 'v1288-4-sua-canh', cho: '.gwrap', du_lieu: sach(QUAY), mo: async function (t) { await form(t); await t.click('#kbvAi'); await t.waitForSelector('[data-kbvmo]'); await t.click('[data-kbvmo]'); await t.waitForSelector('#kbv_canh_0_hinh'); await cuon(t, 'label[for="kbv_canh_0_hinh"]'); await t.waitForTimeout(400); } },
  { ten: 'v1288-5-phieu-quay', cho: '.gwrap', du_lieu: sach(QUAY), mo: xem },
  { ten: 'v1288-6-phieu-canh', cho: '.gwrap', du_lieu: sach(QUAY), mo: async function (t) { await xem(t); await cuon(t, '[data-kbvgoc]'); await t.waitForTimeout(300); } },
  { ten: 'v1288-7-nguoi-giao', cho: '.gwrap', du_lieu: sach(brief({ nhac_quay: ['Chưa ghi nơi quay'] }, { sua: true, huy: true })), mo: xem },
  { ten: 'v1288-8-nop-video', cho: '.gwrap', du_lieu: Object.assign(sach(QUAY), { 'vagabond.brief_thiet_ke.tai_video': { message: { nhan: 9 * 1048576 } } }), mo: async function (t) {
    await xem(t);
    var cho = t.waitForEvent('filechooser'); await t.click('#brfNTep'); var o = await cho;
    /* Máy chủ giả luôn đáp đã nhận 9 MB nên thanh tiến độ đứng yên để chụp. */
    await o.setFiles({ name: 'reel.mp4', mimeType: 'video/mp4', buffer: Buffer.alloc(20 * 1048576) });
    await t.waitForSelector('#brfVdTai'); await t.waitForFunction(function () { return /45%/.test(document.getElementById('brfVdTai').textContent); });
    await t.evaluate(function () { document.getElementById('brfNTep').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300);
  } },
  { ten: 'v1288-9-duyet-video', cho: '.gwrap', du_lieu: sach(DUYET), mo: xemVideo },
  { ten: 'v1288-10-gop-y-giay', cho: '.gwrap', du_lieu: sach(DUYET), mo: async function (t) {
    await xemVideo(t); await t.click('[data-brfden="g2"]'); await t.waitForTimeout(900); await t.click('[data-brfgiay="v2"]'); await t.waitForSelector('#hqIn'); await t.waitForTimeout(200); await t.keyboard.type('thêm tên bánh ở đây'); await t.waitForTimeout(300);
  } },
  { ten: 'v1288-11-gop-y', cho: '.gwrap', du_lieu: sach(DUYET), mo: async function (t) { await xemVideo(t); await cuon(t, '[data-brfgiay]'); await t.waitForTimeout(400); } },
  { ten: 'v1288-12-da-xoa', cho: '.gwrap', du_lieu: sach(brief({ trang_thai: 'Đã duyệt', giu: '', vong: 2, duyet_luc: ngay(-9) + ' 10:00:00', tep: [vd('v1', 1, { da_xoa: 1, url: '' }), vd('v2', 2, { da_xoa: 1, url: '' })], gop_y: GY })), mo: xem }
];
