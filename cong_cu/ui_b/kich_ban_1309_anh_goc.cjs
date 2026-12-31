/* v1309: brief đã duyệt nộp thêm ảnh gốc để đăng, chụp bằng ĐÚNG app_bep.js với máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1309_anh_goc.cjs --che-do bat --khung 390x844 --ra /tmp/anh1309
 */
'use strict';
var KHONG = { xem: true, sua: false, nhan: false, nop: false, nop_goc: false, danh_dau: false, duyet: false, huy: false, tao_bai: false, quay: false };
var KD = require('./du_lieu_thu.cjs').tra('/api/method/vagabond.nhan_su.khoi_dong', {}, 'quan-tri');
KD.message.brief = 1;
function hinh(mau, chu) { return 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1350"><rect width="1080" height="1350" fill="' + mau + '"/><text x="540" y="700" font-size="90" text-anchor="middle" fill="#fff" font-family="sans-serif">' + chu + '</text></svg>'); }
function t(ma, loai, ten, mau) { return { ma: ma, loai: loai, vong: 1, ten: ten, url: hinh(mau, loai), link: '', anh: true, video: 0, da_xoa: 0 }; }
function brief(them, q) {
  return Object.assign({ name: 'BTK-GIA-1', ten: 'Bài Facebook bánh khúc cây mẫu', loai: 'Mạng xã hội', kenh: '', trang_thai: 'Đã duyệt', vong: 1, ban_luu: 7, nguoi_lam: 'thu.nghiem@vagabond.thu', nguoi_giao: 'mkt@mau.invalid',
    ten_lam: 'Designer Mẫu', ten_giao: 'Marketing Mẫu', han: '2026-12-31', duyet_luc: '2026-12-31 10:00:00', kho_chu: 'Bài đăng dọc 1080 x 1350 px', giu: '', qua_han: 0, can_gd: 0, chuyen_gd: 0, chu_bat_buoc: 'Chữ mẫu', muc_dich: '', luu_y: '',
    ly_do_tra: '', gop_y: [], tep: [t('d1', 'Bản nộp', 'ban-ghep-xem-truoc.jpg', '#0f766e')], nhat_ky: [{ luc: '2026-12-31 10:00:00', nguoi: 'Marketing Mẫu', chu: 'Duyệt bản 1' }], quyen: Object.assign({}, KHONG, q || {}) }, them || {});
}
function sach(b) {
  return { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.brief_thiet_ke.cai_dat': { message: { soan: 1, nguoi: [], kho: [], nha_in: [] } }, 'vagabond.brief_thiet_ke.chi_tiet': { message: b },
    'vagabond.brief_thiet_ke.danh_sach': { message: { ds: [{ name: b.name, ten: b.ten, loai: b.loai, kenh: '', trang_thai: b.trang_thai, han: b.han, vong: 1, ten_lam: b.ten_lam, giu: '', qua_han: 0, anh: '' }], dem_tt: { tat_ca: 1, mo: 0, 'Đã duyệt': 1 }, dem_loai: { tat_ca: 1, 'Mạng xã hội': 1 }, trang: 1, con_nua: 0, soan: 1, soan_video: 1 } } };
}
async function mo(p) { await p.click('.gt[data-nhom="MKT"]'); await p.waitForSelector('[data-go="BRIEF"]'); await p.waitForTimeout(300); await p.click('[data-go="BRIEF"]'); await p.waitForSelector('[data-brf]'); await p.click('[data-brf]'); await p.waitForSelector('[data-brfxem]'); await p.waitForTimeout(500); }
var GOC = [t('g1', 'Bản gốc', 'banh-khuc-cay-1080x1350-anh-1.jpg', '#b45309'), t('g2', 'Bản gốc', 'banh-khuc-cay-1080x1350-anh-2.jpg', '#7c3aed')];
module.exports = [
  { ten: 'v1309-1-designer', cho: '.gwrap', du_lieu: sach(brief({}, { nop_goc: true })), mo: mo },
  { ten: 'v1309-2-da-chon', cho: '.gwrap', du_lieu: Object.assign(sach(brief({}, { nop_goc: true })), { upload_file: { message: { name: 'F1', file_name: 'anh-goc.png', file_url: hinh('#b45309', 'Ảnh gốc') } } }), mo: async function (p) {
    await mo(p); var cho = p.waitForEvent('filechooser'); await p.click('#brfNTep'); await (await cho).setFiles({ name: 'anh-goc.png', mimeType: 'image/png', buffer: Buffer.from('gia') }); await p.waitForSelector('#brfNopGoc'); await p.waitForTimeout(400); } },
  { ten: 'v1309-3-da-nop', cho: '.gwrap', du_lieu: sach(brief({ tep: [t('d1', 'Bản nộp', 'ban-ghep-xem-truoc.jpg', '#0f766e')].concat(GOC) }, { nop_goc: true, tao_bai: true })), mo: mo },
  { ten: 'v1309-4-nhieu-tep', cho: '.gwrap', du_lieu: sach(brief({ tep: [t('d1', 'Bản nộp', 'ban-ghep-xem-truoc.jpg', '#0f766e')].concat(Array.from({ length: 30 }, function (_x, i) { return t('g' + i, 'Bản gốc', 'anh-goc-' + (i + 1) + '.jpg', '#b45309'); })) }, { nop_goc: true })), mo: mo }
];
