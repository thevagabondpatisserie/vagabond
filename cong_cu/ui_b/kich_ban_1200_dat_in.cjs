/* v1200: khối Đặt in trên màn Brief thiết kế, chụp bằng ĐÚNG app_bep.js với máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1200_dat_in.cjs --che-do bat --khung 390x844 --ra /tmp/anh1200
 */
'use strict';
function ngay(cong) { var d = new Date(); d.setDate(d.getDate() + cong); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
var A = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="760"><rect width="1080" height="760" fill="#e8efe9"/><rect x="240" y="150" width="600" height="440" rx="18" fill="#2f5d50"/><text x="540" y="390" font-size="64" text-anchor="middle" fill="#fff" font-family="sans-serif">Hộp mẫu</text></svg>');
var Q0 = { them_gia: false, duyet_gia: false, doi_gia: false, da_dat: false, don_mua: false, khong_in: false, in_lai: false, sua_mau: false };
var XEM = { xem: true, sua: false, nhan: false, nop: false, danh_dau: false, duyet: false, huy: false, tao_bai: false };
var LT = { nha_in: 'Nhà in Mẫu A', so_luong: 1000, tong: 5180000, don_gia: 5180, ngay: ngay(-120) };
function gia(ma, nha, tong, lech, them) { return Object.assign({ ma: ma, nha_in: nha, co_ma: 1, so_luong: 1000, tong: tong, don_gia: tong / 1000, lech: lech, ngay_giao: ngay(9), ghi_chu: '', url: '/private/files/x.pdf', ten_tep: 'bao-gia-tui-2-banh.pdf', tt: 'Chờ duyệt', ly_do: '', nguoi: 'Designer Mẫu', luc: ngay(0) + ' 10:00:00', bo: 0 }, them || {}); }
function brief(tt, giu, q, ds, x, them) {
  return Object.assign({ name: 'BTK-GIA-1', ten: 'Túi giấy 2 bánh', loai: 'Bao bì', trang_thai: 'Đã duyệt', vong: 2, ban_luu: 7, nguoi_lam: 'ds@mau.invalid', nguoi_giao: 'mkt@mau.invalid', ten_lam: 'Designer Mẫu', ten_giao: 'Marketing Mẫu', han: ngay(12), duyet_luc: ngay(-1) + ' 10:00:00',
    kho_chu: 'Hộp 24 x 12 x 28 cm', giu: '', qua_han: 0, can_gd: 1, chuyen_gd: 0, chu_bat_buoc: 'The Vagabond', muc_dich: '', luu_y: '', chat_lieu: 'giấy kraft 250, 1.000 túi', nha_in: '', dung_cho: 'Tiệm dùng', don_khach: '', gop_y: [],
    tep: [{ ma: 'T2', vong: 2, ten: 'tui-2-banh.png', url: A, anh: true }], nhat_ky: [{ luc: ngay(0) + ' 10:20:00', nguoi: 'Designer Mẫu', chu: 'Báo giá in' }], quyen: XEM,
    dat_in: Object.assign({ tt: tt, giu: giu, quyen: Object.assign({}, Q0, q), bao_gia: ds, lan_truoc: LT, ly_do: '', ngay_giao: '', nguoi_duyet: '', duyet_luc: '', don_mua: '', don_tt: '', don_tong: 0, hoa_don: [], xem_mua: 1, doc_duoc: 1, ma_hang: '', in_lai_tu: '' }, x || {}) }, them || {});
}
var CAI = { soan: 1, thu_mua: 0, loai_tao: ['Mạng xã hội', 'Bao bì', 'Video', 'In ấn'], nguoi: [{ user: 'ds@mau.invalid', ten: 'Designer Mẫu', chuc_danh: 'Designer', bo_phan: 'Marketing' }], nguoi_gan: '', nha_in: [{ name: 'NCC-MAU', ten: 'Nhà in Mẫu A', nhom: 'In ấn' }], kho: [] };
var DS = [['Túi giấy 2 bánh', 'Bao bì', 'Chờ duyệt giá', 'Thu mua', A], ['Thiệp cảm ơn đơn event', 'In ấn', 'Chờ báo giá', 'Designer', ''], ['Tem hộp bánh Tết', 'Bao bì', 'Đã duyệt giá', 'Designer', ''], ['Menu A5 mùa xuân', 'In ấn', '', 'Marketing', '']].map(function (x, i) {
  return { name: 'BTK-GIA-' + (i + 1), ten: x[0], loai: x[1], trang_thai: x[2] ? 'Đã duyệt' : 'Chờ duyệt', in_tt: x[2], giu: x[3], han: ngay(5), vong: 1, ten_lam: 'Designer Mẫu', qua_han: 0, anh: x[4] }; });
var KD = require('./du_lieu_thu.cjs').tra('/api/method/vagabond.nhan_su.khoi_dong', {}, 'quan-tri');
KD.message.brief = 1;
function sach(b, cai) {
  return { 'vagabond.nhan_su.khoi_dong': KD, 'vagabond.brief_thiet_ke.cai_dat': { message: Object.assign({}, CAI, cai || {}) }, 'vagabond.brief_thiet_ke.chi_tiet': { message: b || {} },
    'vagabond.brief_thiet_ke.danh_sach': { message: { ds: DS, dem_tt: { tat_ca: 9, mo: 4, 'Chờ duyệt': 1, 'Chờ báo giá': 1, 'Chờ duyệt giá': 1, 'Đã duyệt giá': 1, 'Đã đặt in': 5, 'Đã duyệt': 8 }, dem_loai: { tat_ca: 4, 'Bao bì': 2, 'In ấn': 2 }, trang: 1, con_nua: 0, soan: 1 } } };
}
async function ds(t) { await t.click('.gt[data-nhom="MKT"]'); await t.waitForSelector('[data-go="BRIEF"]'); await t.click('[data-go="BRIEF"]'); await t.waitForSelector('[data-brf]'); await t.waitForTimeout(400); }
async function xem(t) { await ds(t); await t.click('[data-brf="BTK-GIA-1"]'); await t.waitForSelector('[data-brfxem]'); await t.waitForTimeout(500); }
var DUYET = brief('Chờ duyệt giá', 'Thu mua', { duyet_gia: true, them_gia: true, khong_in: true, sua_mau: true }, [gia('G1', 'Nhà in Mẫu A', 6960000, 34.4), gia('G2', 'Nhà in Mẫu B', 5000000, -3.5, { url: '', ten_tep: '' })]);
var LINK = { link: { url: 'https://supplier.mau.invalid/bao-gia-in/k7m2xq9pabcd', het: ngay(30) + ' 10:00:00' }, link_loi: '' };
var SOAT = { gia: { G1: { dau: [{ muc: 'r', ngan: 'Cao hơn lần trước 34,4%', chu: 'Đơn giá cao hơn lần trước 34,4% dù lần này không in ít hơn. Lần trước 5.180 đ một cái (Nhà in Mẫu A, 02/09/2026, in 1.000 cái).' }, { muc: 'w', ngan: 'Giá chưa gồm đủ phí', chu: 'Nhà in ghi chú giá chưa gồm đủ. Hỏi tổng trọn gói rồi mới duyệt.' }], muc_tieu: { don_gia: 5180, tong: 5180000, bot: 1780000, vi: 'lan_truoc' } } }, so_lan: 2, gan_giong: [],
  lich_su: [LT, { nha_in: 'Nhà in Mẫu B', so_luong: 2000, don_gia: 4900, ngay: ngay(-300) }] };
var GAN = { gia: { G1: { dau: [{ muc: 'w', ngan: 'Chưa có giá để so', chu: 'Mẫu này chưa có giá cũ và mới một nhà in báo. Nên hỏi thêm một nhà in để có giá so.' }], muc_tieu: null } }, so_lan: 0, lich_su: [],
  gan_giong: [{ ten: 'Túi giấy kraft trắng 2 bánh 280x230x125 mm', nha_in: 'Nhà in Mẫu A', so_luong: 5000, don_gia: 5594, ngay: ngay(-60), ma: 'BP-MAU', cung_co: 1 }, { ten: 'Túi 4 bánh 250x220x220 mm, Ivory 180gsm', nha_in: 'Nhà in Mẫu B', so_luong: 620, don_gia: 19872, ngay: ngay(-90), ma: 'BP-MAU-2', cung_co: 0 }] };
var CAN_SUA = brief('', '', {}, [], {}, { trang_thai: 'Cần sửa', giu: 'Designer', dat_in: null, sua_in: 1, ly_do_tra: 'Kích thước 20 x 12 x 28 cm', quyen: Object.assign({}, XEM, { sua: true, nop: true, huy: true }) });
async function chiaSe(t) { await t.evaluate(function () { navigator.share = navigator.share || function () { return Promise.resolve(); }; }); }
var OK_TM = brief('Đã duyệt giá', 'Designer', { da_dat: true, don_mua: true, doi_gia: true, khong_in: true, sua_mau: true }, [gia('G2', 'Nhà in Mẫu B', 5000000, -3.5, { tt: 'Đã duyệt' })], { nguoi_duyet: 'Thu mua Mẫu', duyet_luc: ngay(0) + ' 11:00:00', mo_don: 1 });
function DON(co) {
  var thue = { chon: '8%', nhan: '8%', tien: 370370, phi: 0, thieu: 0, gom: 1 };
  return { 'vagabond.dat_in.soan_don': { message: { ten: 'Túi giấy 2 bánh', doc_duoc: 1, tao_ma: 1, tang: 'IN-TANG', nhom: 'Bao bì', kho: 'Hộp 24 x 12 x 28 cm', tep: [{ url: '/x.pdf', ten: 'bao-gia-tui-2-banh.pdf' }],
    d: { ncc: 'NCC-MAU', ten_ncc: 'Nhà in Mẫu B', ncc_viet: 'Nhà in Mẫu B', mst_viet: '', ncc_chon: [], so: '', ngay_can: ngay(9), thue: '8%', gom: 1, thue_ly_do: 'Theo đơn gần nhất với nhà này, ngày 02/09/2026. Báo giá lần này khác thì đổi.', thue_chac: 0, tong_doc: 5000000, khac: [], qua_nhieu: 0,
      mon: [Object.assign({ viet: 'Túi giấy 2 bánh', dvt_viet: 'cái', sl: 1000, gia: 5000, thue: '', nhac: [], nhac_dvt: '' }, co ? { ma: 'BP-MAU', ten: 'Túi giấy kraft 2 bánh', dvt: 'Cái', dvts: ['Cái'], chon: [] } : { ma: '', ten: '', dvt: '', dvts: [], chon: [{ ma: 'BP-A', ten: 'Túi giấy kraft trắng 2 bánh' }, { ma: 'BP-B', ten: 'Túi 4 bánh Ivory' }] })] } } },
    'vagabond.bao_gia_mua.xem_thu': { message: co ? { tien_hang: 4629630, thue: thue, tong: 5000000, ngay_can: ngay(9), doi_10: 0, so: { khop: 1, lech: 0 } } : { loi: 'Túi giấy 2 bánh: chưa chọn mã hàng.' } },
    'vagabond.bao_gia_mua.luu': { message: { don: 'DMH-MAU-020' } }, 'vagabond.nen_dat.xem': { message: { vuot: [] } }, 'vagabond.bao_gia_mua.xac_nhan': { message: { don: 'DMH-MAU-020', docstatus: 1 } },
    'vagabond.mua_hang.xem_po': { message: { name: 'DMH-MAU-020', ncc: 'NCC-MAU', ten_ncc: 'Nhà in Mẫu B', ngay: ngay(0), hen: ngay(9), da_nhan: 0, da_hoa_don: 0, con_nhan: 1000, so_mon_con: 1, docstatus: 1, nhom: 'cho_nhan', tre_ngay: 0, mon: [{ dong: 'd0', ma: 'BP-MAU', ten: 'Túi giấy kraft 2 bánh', sl: 1000, dvt: 'Cái', gia: 5000, tien: 5000000, da_nhan: 0, con_lai: 1000, thue: '' }],
      tong_hang: 4629630, thue: 370370, tong: 5000000, thue_dong: thue, ho_so: [], lich_su_nhan: [], phieu_nhap: [], hoa_don: [], gui_thu: {}, viec_in: [{ ma: 'BTK-GIA-1', ten: 'Túi giấy 2 bánh', cho: 'In cho đơn khách', don_khach: 'EV-MAU-01', muc_dich: 'Đựng bánh tặng khách bàn tiệc' }] } } };
}
function TANG() {
  var x = DON(1), s = x['vagabond.dat_in.soan_don'].message, p = x['vagabond.mua_hang.xem_po'].message, ten = 'Thiệp chúc Tết tặng khách';
  s.ten = s.d.mon[0].viet = ten; s.tang = s.d.mon[0].ma = 'IN-TANG'; s.d.mon[0].ten = 'In ấn để tặng';
  Object.assign(p, { khong_kho: 1, con_nhan: 0, so_mon_con: 0, da_nhan: 100, nhom: 'cho_hoa_don', viec_in: [{ ma: 'BTK-GIA-1', ten: ten, cho: 'In để tặng', don_khach: '', muc_dich: 'Kèm hộp quà Tết' }] });
  Object.assign(p.mon[0], { ma: 'IN-TANG', ten: 'In ấn để tặng', hang: ten, da_nhan: 1000, con_lai: 0 });
  return x;
}
async function soanDon(t) { await xem(t); await t.click('#dinDon'); await t.waitForSelector('#bgmXong'); await t.waitForTimeout(500); }
module.exports = [
  { ten: 'v1200-1-danh-sach', cho: '.gwrap', du_lieu: sach(), mo: ds },
  { ten: 'v1200-2-cho-bao-gia', cho: '.gwrap', du_lieu: sach(brief('Chờ báo giá', 'Designer', { them_gia: true }, [gia('G0', 'Nhà in Mẫu C', 8200000, 58.3, { tt: 'Chưa đồng ý', ly_do: 'Cao quá, hỏi thêm nhà khác' })], { ly_do: 'Cao quá, hỏi thêm nhà khác' })), mo: xem },
  { ten: 'v1200-3-ghi-bao-gia', cho: '.gwrap', du_lieu: sach(brief('Chờ báo giá', 'Designer', { them_gia: true }, [])), mo: async function (t) {
    await xem(t); await t.click('#dinThem1'); await t.waitForSelector('#dinTong'); await t.fill('#dinTong', '6960000'); await t.fill('#dinSl', '1000'); await t.waitForTimeout(400); } },
  { ten: 'v1200-9-gui-nha-in', cho: '.gwrap', du_lieu: sach(brief('Chờ báo giá', 'Designer', { them_gia: true, khong_in: true }, [], { link: null, link_loi: '' }, { luu_y: 'In một mặt, cán mờ, ép kim logo' })), mo: async function (t) {
    await xem(t); await t.click('#dinGui1'); await t.waitForSelector('#dinCl'); await t.waitForTimeout(400); } },
  { ten: 'v1200-10-co-link', cho: '.gwrap', du_lieu: sach(brief('Chờ duyệt giá', 'Thu mua', { them_gia: true, khong_in: true }, [gia('G3', 'Nhà in Mẫu D', 5400000, 4.2, { tu_link: 1, bo: 1 })], { link: { url: 'https://supplier.mau.invalid/bao-gia-in/k7m2xq9pabcd', het: ngay(30) + ' 10:00:00' }, link_loi: '' })), mo: xem },
  { ten: 'v1200-4-duyet-gia', cho: '.gwrap', du_lieu: sach(DUYET, { thu_mua: 1 }), mo: xem },
  { ten: 'v1200-5-duyet-gia-duoi', cho: '.gwrap', du_lieu: sach(DUYET, { thu_mua: 1 }), mo: async function (t) { await xem(t); await t.evaluate(function () { document.getElementById('dinG_G2').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); } },
  { ten: 'v1200-6-soan-don', cho: '.gwrap', du_lieu: sach(brief('Đã duyệt giá', 'Designer', { da_dat: true, don_mua: true, doi_gia: true, khong_in: true }, [gia('G2', 'Nhà in Mẫu B', 5000000, -3.5, { tt: 'Đã duyệt' })], { nguoi_duyet: 'Thu mua Mẫu', duyet_luc: ngay(0) + ' 11:00:00' }), { thu_mua: 1 }), mo: xem },
  { ten: 'v1200-7-da-dat', cho: '.gwrap', du_lieu: sach(brief('Đã đặt in', '', { in_lai: true }, [gia('G2', 'Nhà in Mẫu B', 5000000, -3.5, { tt: 'Đã duyệt' })], { nguoi_duyet: 'Thu mua Mẫu', duyet_luc: ngay(-3) + ' 11:00:00', ngay_giao: ngay(6), don_mua: 'PO-GIA-0001', don_tt: 'Đã xác nhận', don_tong: 5000000,
    hoa_don: [{ ma: 'HD-GIA', ngay: ngay(0), tong: 5400000, tt: 'Chờ ghi sổ' }] }, { dung_cho: 'In cho đơn khách', don_khach: 'EV-GIA-01' })), mo: xem },
  { ten: 'v1304-1-soat-gia', cho: '.gwrap', du_lieu: sach(brief('Chờ duyệt giá', 'Thu mua', { duyet_gia: true, them_gia: true, khong_in: true, sua_mau: true }, [gia('G1', 'Nhà in Mẫu A', 6960000, 34.4, { ghi_chu: 'Chưa gồm phí giao' })], { soat: SOAT }), { thu_mua: 1 }), mo: async function (t) { await xem(t); await t.evaluate(function () { document.getElementById('dinLs').open = true; }); await t.waitForTimeout(200); } },
  { ten: 'v1304-2-gan-giong', cho: '.gwrap', du_lieu: sach(brief('Chờ duyệt giá', 'Thu mua', { duyet_gia: true, them_gia: true, khong_in: true, sua_mau: true }, [gia('G1', 'Nhà in Mẫu A', 6960000, null)], { lan_truoc: null, soat: GAN }), { thu_mua: 1 }), mo: async function (t) { await xem(t); await t.evaluate(function () { document.getElementById('dinGg').open = true; }); await t.waitForTimeout(200); } },
  { ten: 'v1304-3-chia-se', cho: '.gwrap', du_lieu: sach(brief('Chờ báo giá', 'Designer', { them_gia: true, khong_in: true, sua_mau: true }, [], LINK)), mo: async function (t) { await chiaSe(t); await xem(t); } },
  { ten: 'v1304-4-can-sua', cho: '.gwrap', du_lieu: sach(CAN_SUA), mo: xem },
  { ten: 'v1304-5-don-soan-san', cho: '.gwrap', du_lieu: Object.assign(sach(OK_TM, { thu_mua: 1 }), DON(1)), mo: soanDon },
  { ten: 'v1304-6-don-chua-ma', cho: '.gwrap', du_lieu: Object.assign(sach(OK_TM, { thu_mua: 1 }), DON(0)), mo: soanDon },
  { ten: 'v1304-7-sau-duyet', cho: '.gwrap', du_lieu: sach(OK_TM, { thu_mua: 1 }), mo: xem },
  { ten: 'v1304-8-don-mua', cho: '.gwrap', du_lieu: Object.assign(sach(OK_TM, { thu_mua: 1 }), DON(1)), mo: async function (t) { await soanDon(t); await t.click('#bgmXong'); await t.waitForSelector('[data-bgmthem]'); await t.waitForTimeout(500); } },
  { ten: 'v1304-9-don-de-tang', cho: '.gwrap', du_lieu: Object.assign(sach(OK_TM, { thu_mua: 1 }), TANG()), mo: soanDon },
  { ten: 'v1304-10-don-tang-xong', cho: '.gwrap', du_lieu: Object.assign(sach(OK_TM, { thu_mua: 1 }), TANG()), mo: async function (t) { await soanDon(t); await t.click('#bgmXong'); await t.waitForSelector('[data-bgmthem]'); await t.waitForTimeout(500); } },
  { ten: 'v1304-11-form-de-tang', cho: '.gwrap', du_lieu: sach(null, { soan: 0, thu_mua: 1, loai_tao: ['Bao bì', 'In ấn'] }), mo: async function (t) {
    await ds(t); await t.click('#brfMoi'); await t.waitForSelector('#brfTen'); await t.click('[data-brfloai="In ấn"]'); await t.click('[data-brfcho="In để tặng"]'); await t.waitForTimeout(200);
    await t.evaluate(function () { document.getElementById('brfCokhac').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); } },
  { ten: 'v1200-8-form', cho: '.gwrap', du_lieu: sach(null, { soan: 0, thu_mua: 1, loai_tao: ['Bao bì', 'In ấn'] }), mo: async function (t) {
    await ds(t); await t.click('#brfMoi'); await t.waitForSelector('#brfTen'); await t.click('[data-brfloai="In ấn"]'); await t.click('[data-brfcho="In cho đơn khách"]'); await t.click('[data-brfcofile="1"]'); await t.waitForTimeout(200);
    await t.evaluate(function () { document.getElementById('brfCokhac').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); } }
];
