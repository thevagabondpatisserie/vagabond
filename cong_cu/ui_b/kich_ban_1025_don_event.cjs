/* v1025: đơn event đợt 2 (bánh công ty làm từ món có sẵn, việc các bộ phận, tiền mọi cách trả),
 * chụp bằng ĐÚNG app_bep.js với giao diện mới và máy chủ giả. Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1025_don_event.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh1025
 */
'use strict';
var TT = [{ k: 'xin_doi', ten: 'Khách xin đổi', mau: 'do' }, { k: 'bep_chua_xem', ten: 'Bếp chưa xem', mau: 'vang' },
  { k: 'sap_toi', ten: 'Sắp tới', mau: 'xanh' }, { k: 'da_qua', ten: 'Đã qua', mau: 'xam' }, { k: 'huy', ten: 'Đã huỷ', mau: 'xam' }];
var LOAI = [{ k: 'Teabreak', ten: 'Tea break' }, { k: 'Event - Catering', ten: 'Event' }, { k: 'Bánh thiết kế', ten: 'Bánh thiết kế riêng' }, { k: 'Khác', ten: 'Khác' }];
function ngay(cong) { var d = new Date(); d.setDate(d.getDate() + cong); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
var MON = [{ ma: '', ten: 'Bûche Noël mẫu cỡ 1/3', sl: 300, dvt: 'cái', ghi_chu: '', lam_rieng: 1, anh: '', mon_goc: 'BANH-MAU-G', ten_goc: 'Bûche Noël mẫu',
  ty_le: 0.3333, hop: 'HOP-MAU', ten_hop: 'Hộp giấy kraft 12 cm', co: '1/3' }];
var DON = { name: 'HDBH-2026-031', ma: 'EV2612-031', ten: 'Quà Noël công ty mẫu', loai: 'Khác', ten_loai: 'Khác', ngay: ngay(6), gio: '09:00', tt: 'sap_toi',
  trang_thai: 'Đang thực hiện', so_khach: 0, gia_tri: 45000000, khach_hang: 'KH-MAU-01', ten_khach: 'Công ty Mẫu A', sdt_khach: '0900 000 000',
  dia_diem: 'Văn phòng mẫu, Q.3', ban_so: 2, bep_xem_ban: 2, cho_bep: 0, anh: '', mon: MON, mon_tom_tat: 'Bûche Noël mẫu cỡ 1/3 300',
  doi_chua_xem: [], sales: 'Sales Mẫu', ghi_chu_bep: '', co_in: 1, noi_dung_in: 'Thiệp in logo Công ty Mẫu A, lời chúc Giáng sinh', brief_in: 'BRF-MAU-1',
  hd_ten: 'CÔNG TY TNHH MẪU A', hd_mst: '0000000000', tt_ds: TT, sua: 1, bep: 0, bep_truong: 0, khoa_sua: 0, cho: null, ke_toan: 1,
  bo_phan: ['thu_mua', 'ke_toan', 'mkt'],
  lich_su: [{ ban: 2, viec: 'Lưu bản 2', luc: ngay(0) + ' 15:10', ten_nguoi: 'Sales Mẫu', thay_doi: ['Cỡ Bûche Noël mẫu cỡ 1/3: 1/2 → 1/3'] },
    { ban: 1, viec: 'Lên đơn', luc: ngay(-1) + ' 10:00', ten_nguoi: 'Sales Mẫu', thay_doi: [] }],
  viec: [{ bp: 'bep', ten: 'Bếp', xong: 1, tt: 'Đã xem bản 2', nut: [], nguoi: 'Bếp trưởng Mẫu', luc: ngay(0) + ' 16:00' },
    { bp: 'thu_mua', ten: 'Thu mua', xong: 0, mo_lai: 1, tt: 'Khách đổi cỡ, xem lại hộp, nguyên liệu', nut: ['du_hang', 'da_dat'] },
    { bp: 'mkt', ten: 'Marketing', xong: 0, dang: 1, tt: 'Brief đang làm', nut: ['mo_brief'] },
    { bp: 'ke_toan', ten: 'Kế toán', xong: 0, tt: '1 phiếu thu chờ ghi sổ', nut: ['da_kiem'] }],
  nhu_cau: [{ ma: 'HOP-MAU', ten: 'Hộp giấy kraft 12 cm', can: 300, ton: 120, dvt: 'cái', thieu: 1, loai: 'hop', anh: '' },
    { ma: 'NVL-1', ten: 'Bơ lạt mẫu', can: 18000, ton: 25000, dvt: 'g', thieu: 0, loai: 'nvl', anh: '' },
    { ma: 'NVL-2', ten: 'Chocolate đen mẫu', can: 22500, ton: 9000, dvt: 'g', thieu: 1, loai: 'nvl', anh: '' }],
  tien: { gia_tri: 45000000, da_ghi_so: 22500000, cho_ghi_so: 5000000, con: 17500000, tra_sau: 0,
    phieu: [{ ma: 'PTHD-MAU-01', so_tien: 22500000, da_thu: 22500000, tt: 'Đã thu', xong: 1, ngay: ngay(-1) },
      { ma: 'PTHD-MAU-02', so_tien: 5000000, da_thu: 0, tt: 'Chờ thu', ngay: ngay(0) }],
    nap: [{ ma: 'ACC-PAY-MAU-1', so_tien: 22500000, da_ghi: 1, cach: 'Chuyển khoản', ngay: ngay(-1) },
      { ma: 'ACC-PAY-MAU-2', so_tien: 5000000, da_ghi: 0, cach: 'Tiền mặt', ngay: ngay(0) }] } };
var DU_LIEU = {
  'vagabond.don_event.danh_sach': { message: { rows: [DON], dem: {}, hom_nay: ngay(0), tu: ngay(-60), loai: LOAI, tt: TT, sua: 1, bep_truong: 0 } },
  'vagabond.don_event.chi_tiet': { message: DON },
  'vagabond.don_event.tim_mon': { message: [{ ma: 'BANH-MAU-G', ten: 'Bûche Noël mẫu', gia: 650000, anh: '', nhom: 'Bánh Noël' },
    { ma: 'BANH-MAU-2', ten: 'Su kem vani', gia: 30000, anh: '', nhom: 'Pastry' }] },
  'vagabond.don_event.tinh_mon': { message: { co: '1/3', so_nvl: 9, von_cai: 61000, von_hop: 6000, goi_y_cai: 217000 } },
  'vagabond.don_event.tim_hop': { message: [{ ma: 'HOP-MAU', ten: 'Hộp giấy kraft 12 cm', anh: '', dvt: 'cái', ton: 120 },
    { ma: 'HOP-MAU-2', ten: 'Hộp nhựa trong 10 cm', anh: '', dvt: 'cái', ton: 800 }] },
  'vagabond.don_event.tim_khach': { message: [{ name: 'KH-MAU-01', customer_name: 'Công ty Mẫu A', mobile_no: '0900 000 000' }] },
  'vagabond.tra_truoc_khach.cai_dat': { message: { pt: 'Số dư trả trước', quay: [{ ma: 'TCV', ten: 'Quầy mẫu' }], la_ke_toan: 0, thieu_tk_gd: 0, sua_tk_gd: 0,
    nguon: [{ ma: 'ck_cty', nhan: 'Chuyển khoản vào tài khoản công ty', giai_thich: 'Khách chuyển vào tài khoản của tiệm. Đính ảnh chuyển khoản.', can_anh: 1 },
      { ma: 'tien_mat', nhan: 'Tiền mặt tại quầy', giai_thich: 'Thu ngân nhận tiền mặt, tiền nằm trong két của quầy.', can_quay: 1 },
      { ma: 'the_payoo', nhan: 'Quẹt thẻ Payoo', giai_thich: 'Quẹt thẻ trên máy Payoo của quầy. Chụp bill cà thẻ.', can_anh: 1, can_quay: 1 },
      { ma: 'the_shinhan', nhan: 'Quẹt thẻ ShinhanBank', giai_thich: 'Quẹt thẻ trên máy ShinhanBank của quầy. Chụp bill cà thẻ.', can_anh: 1, can_quay: 1 },
      { ma: 'gd_thu_ho', nhan: 'Tài khoản cá nhân Giám đốc', giai_thich: 'Giám đốc thu hộ.', can_anh: 1 }] } }
};
async function moO(t, nhom, khoa, cho) {
  await t.click('.gt[data-nhom="' + nhom + '"]');
  await t.waitForSelector('[data-go="' + khoa + '"]');
  await t.click('[data-go="' + khoa + '"]');
  await t.waitForSelector(cho, { timeout: 10000 });
  await t.waitForTimeout(400);
}
async function moDon(t) { await moO(t, 'BH', 'EVT', '.ev-dong'); await t.click('[data-ev="HDBH-2026-031"]'); await t.waitForSelector('#evSua'); await t.waitForTimeout(300); }
async function cuon(t, chu) {
  await t.evaluate(function (c) { var x = [].slice.call(document.querySelectorAll('.sec')).filter(function (e) { return e.textContent.indexOf(c) === 0; })[0]; if (x) x.scrollIntoView({ block: 'start' }); }, chu);
  await t.waitForTimeout(300);
}
async function moForm(t) {
  await moO(t, 'BH', 'EVT', '.ev-dong'); await t.click('.fab'); await t.waitForSelector('#evTen');
  await t.fill('#evTen', 'Quà Noël công ty mẫu'); await t.fill('#evNgay', ngay(6)); await t.fill('#evGio', '09:00');
  await t.click('#evThemRieng'); await t.waitForTimeout(200);
  await t.click('[data-evlamtu="0"]'); await t.waitForSelector('[data-evmon="BANH-MAU-G"]');
  await t.click('[data-evmon="BANH-MAU-G"]'); await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'v1025-0-o-ban-hang', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await t.click('.gt[data-nhom="BH"]'); await t.waitForSelector('[data-go="EVT"]');
    await t.evaluate(function () { var x = document.querySelector('[data-go="EVT"]'); if (x) x.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300);
  } },
  { ten: 'v1025-1-form-lam-tu', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moForm(t);
    await t.evaluate(function () { var x = document.querySelector('[data-evlamtu="0"]'); if (x) x.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300);
  } },
  { ten: 'v1025-2-chon-hop', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moForm(t); await t.click('[data-evhop="0"]'); await t.waitForSelector('[data-evhopma]'); await t.waitForTimeout(300);
  } },
  { ten: 'v1025-3-form-in-logo', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moForm(t); await t.click('[data-evin="1"]'); await t.waitForSelector('#evNdIn');
    await t.fill('#evNdIn', 'Thiệp in logo Công ty Mẫu A, lời chúc Giáng sinh');
    await t.evaluate(function () { var x = document.getElementById('evNdIn'); if (x) x.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300);
  } },
  { ten: 'v1025-4-viec-bo-phan', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moDon(t); await cuon(t, 'Việc các bộ phận'); } },
  { ten: 'v1025-5-nhu-cau', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moDon(t); await cuon(t, 'Hộp và nguyên liệu'); } },
  { ten: 'v1025-6-thanh-toan', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moDon(t); await cuon(t, 'Thanh toán'); } },
  { ten: 'v1025-7-ghi-khach-tra', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moDon(t); await t.click('[data-evbp="ghi_tra"]'); await t.waitForSelector('#sdtLuuNap'); await t.click('[data-sdtng="tien_mat"]'); await t.waitForTimeout(400);
  } }
];
