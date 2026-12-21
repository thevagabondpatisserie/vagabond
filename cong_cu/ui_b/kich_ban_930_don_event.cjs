/* v930: màn Đơn event (Bán hàng), form lên đơn, chi tiết có lịch sử đổi và Event sắp tới (Sản xuất),
 * chụp bằng ĐÚNG app_bep.js với giao diện mới và máy chủ giả. Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_930_don_event.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh930
 */
'use strict';
var TT = [{ k: 'xin_doi', ten: 'Khách xin đổi', mau: 'do' }, { k: 'bep_chua_xem', ten: 'Bếp chưa xem', mau: 'vang' },
  { k: 'sap_toi', ten: 'Sắp tới', mau: 'xanh' }, { k: 'da_qua', ten: 'Đã qua', mau: 'xam' }, { k: 'huy', ten: 'Đã huỷ', mau: 'xam' }];
var LOAI = [{ k: 'Teabreak', ten: 'Tea break' }, { k: 'Event - Catering', ten: 'Event' }, { k: 'Bánh thiết kế', ten: 'Bánh thiết kế riêng' }, { k: 'Khác', ten: 'Khác' }];
function ngay(cong) { var d = new Date(); d.setDate(d.getDate() + cong); return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
function mon(ma, ten, sl, dvt, rieng, gc) { return { ma: rieng ? '' : ma, ten: ten, sl: sl, dvt: dvt, ghi_chu: gc || '', lam_rieng: rieng ? 1 : 0, anh: '' }; }
function don(so, cong, gio, loai, ten, tt, ban, xem, ds, doi) {
  return { name: 'HDBH-2026-0' + so, ma: 'EV2612-0' + so, ten: ten, loai: loai, ngay: ngay(cong), gio: gio, tt: tt,
    trang_thai: tt === 'huy' ? 'Huỷ' : 'Đang thực hiện', so_khach: 80, gia_tri: 18500000, ten_khach: 'Công ty Mẫu A', sdt_khach: '0900 000 000',
    dia_diem: 'Khách sạn Mẫu, Q.1', ban_so: ban, bep_xem_ban: xem, cho_bep: tt === 'xin_doi' ? 1 : 0, anh: '', mon: ds,
    mon_tom_tat: ds.slice(0, 3).map(function (m) { return m.ten + ' ' + m.sl; }).join(', ') + (ds.length > 3 ? ' và ' + (ds.length - 3) + ' món nữa' : ''),
    doi_chua_xem: doi || [], ten_loai: (LOAI.filter(function (x) { return x.k === loai; })[0] || {}).ten, sales: 'Sales Mẫu', ghi_chu_bep: '' };
}
var GOI = [mon('BANH-MAU-1', 'Croissant bơ mini', 160, 'Cái'), mon('BANH-MAU-2', 'Su kem vani', 100, 'Cái'), mon('BANH-MAU-3', 'Tart chanh mini', 80, 'Cái'),
  mon('', 'Bánh mặn phô mai cuộn', 80, 'phần', 1, 'ít cay, cắt 4 cm'), mon('', 'Trà đào bình 5 lít', 4, 'bình', 1)];
var DS = [
  don('15', 2, '08:00', 'Teabreak', 'Tea break hội thảo 80 khách', 'bep_chua_xem', 3, 2, GOI, [{ ban: 3, thay_doi: ['+20 Su kem vani (80 → 100)', 'Giờ giao 08:30 → 08:00'] }]),
  don('18', 5, '17:00', 'Event - Catering', 'Tiệc tất niên 120 khách', 'sap_toi', 2, 2, [mon('BANH-MAU-4', 'Canapé cá hồi', 240, 'Cái'), mon('BANH-MAU-5', 'Mini burger', 120, 'Cái'), mon('', 'Bánh kem tầng 30 cm', 1, 'cái', 1), mon('BANH-MAU-6', 'Macaron', 120, 'Cái')]),
  don('19', 1, '', 'Teabreak', 'Tea break ra mắt sản phẩm', 'xin_doi', 1, 1, GOI.slice(0, 3)),
  don('20', 7, '15:00', 'Bánh thiết kế', 'Bánh thiết kế 3 tầng', 'sap_toi', 1, 1, [mon('', 'Bánh 3 tầng hoa hồng', 1, 'cái', 1)]),
  don('12', -3, '09:00', 'Event - Catering', 'Tiệc khai trương', 'da_qua', 2, 2, GOI.slice(0, 2))
];
function chiTiet(t) {
  var r = DS.filter(function (x) { return x.name === (t && t.ten); })[0] || DS[0];
  var d = JSON.parse(JSON.stringify(r));
  d.tt_ds = TT; d.sua = 1; d.bep = 1; d.bep_truong = 1; d.khoa_sua = r.tt === 'xin_doi' ? 1 : 0;
  d.cho = r.tt === 'xin_doi' ? { thay_doi: ['+10 Su kem vani (60 → 70)', 'Giờ giao (trống) → 08:00'], luc: ngay(0) + ' 10:05', ten_nguoi: 'Sales Mẫu' } : null;
  d.lich_su = [
    { ban: 3, viec: 'Lưu bản 3', luc: ngay(0) + ' 15:10', ten_nguoi: 'Sales Mẫu', thay_doi: ['+20 Su kem vani (80 → 100)', 'Giờ giao 08:30 → 08:00'] },
    { ban: 2, viec: 'Lưu bản 2', luc: ngay(-1) + ' 10:02', ten_nguoi: 'Sales Mẫu', thay_doi: ['Thêm Tart chanh mini: 80', 'Bỏ Bánh su socola (80)', 'Số khách 70 → 80'] },
    { ban: 1, viec: 'Lên đơn', luc: ngay(-3) + ' 16:40', ten_nguoi: 'Sales Mẫu', thay_doi: [] }
  ].filter(function (x) { return x.ban <= r.ban_so; });
  return { message: d };
}
var DU_LIEU = {
  'vagabond.don_event.danh_sach': { message: { rows: DS, dem: {}, hom_nay: ngay(0), tu: ngay(-60), loai: LOAI, tt: TT, sua: 1, bep_truong: 1 } },
  'vagabond.don_event.chi_tiet': chiTiet,
  'vagabond.don_event.tim_mon': { message: [
    { ma: 'BANH-MAU-1', ten: 'Croissant bơ mini', gia: 25000, anh: '', nhom: 'Bánh mì' },
    { ma: 'BANH-MAU-2', ten: 'Su kem vani', gia: 30000, anh: '', nhom: 'Pastry' },
    { ma: 'BANH-MAU-3', ten: 'Tart chanh mini', gia: 35000, anh: '', nhom: 'Pastry' }] },
  'vagabond.api.tra_mst': { message: { ok: 1, ten: 'CÔNG TY TNHH MẪU GIẢ 931', dia_chi: 'Q.1, TP.HCM' } },
  'vagabond.don_event.tim_khach': { message: [{ name: 'KH-MAU-01', customer_name: 'Công ty Mẫu A', mobile_no: '0900 000 000' }] }
};
async function moO(t, nhom, khoa, cho) {
  await t.click('.gt[data-nhom="' + nhom + '"]');
  await t.waitForSelector('[data-go="' + khoa + '"]');
  await t.click('[data-go="' + khoa + '"]');
  await t.waitForSelector(cho, { timeout: 10000 });
  await t.waitForTimeout(400);
}
module.exports = [
  { ten: 'v930-1-ds-don-event', cho: '.gwrap', du_lieu: DU_LIEU, mo: function (t) { return moO(t, 'BH', 'EVT', '.ev-dong'); } },
  { ten: 'v930-2-form-len-don', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moO(t, 'BH', 'EVT', '.ev-dong');
    await t.click('.fab'); await t.waitForSelector('#evTen');
    await t.fill('#evTen', 'Tea break hội thảo 80 khách');
    await t.fill('#evNgay', ngay(2)); await t.fill('#evGio', '08:00'); await t.fill('#evSoKhach', '80'); await t.fill('#evGia', '18500000');
    await t.fill('#evDiaDiem', 'Khách sạn Mẫu, Q.1');
    await t.click('#evThemMa'); await t.waitForSelector('[data-evmon]');
    await t.click('[data-evmon="BANH-MAU-1"]'); await t.click('[data-evmon="BANH-MAU-2"]');
    await t.click('[data-evmonx]'); await t.waitForTimeout(200);
    await t.click('#evThemRieng'); await t.waitForTimeout(200);
    var o = await t.$$('.ev-ten'); await o[o.length - 1].fill('Bánh mặn phô mai cuộn');
    await t.evaluate(function () { var x = document.getElementById('evThemMa'); if (x) x.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(300);
  } },
  { ten: 'v931-form-mst', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moO(t, 'BH', 'EVT', '.ev-dong'); await t.click('.fab'); await t.waitForSelector('#evTen');
    await t.fill('#evTen', 'Tea break hội thảo 80 khách'); await t.fill('#evNgay', ngay(2)); await t.fill('#evGio', '08:00');
    await t.fill('#evMst', '0000000931'); await t.click('#evTenKh'); await t.waitForTimeout(500);
    await t.evaluate(function () { var x = document.getElementById('evMst'); if (x) x.scrollIntoView({ block: 'start' }); });
    await t.waitForTimeout(300);
  } },
  { ten: 'v931-ycsx', cho: '.gwrap', du_lieu: DU_LIEU, mo: function (t) { return moO(t, 'SX', 'Manufacture', '[data-evxem]'); } },
  { ten: 'v930-2b-form-dau', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moO(t, 'BH', 'EVT', '.ev-dong'); await t.click('.fab'); await t.waitForSelector('#evTen');
    await t.fill('#evTen', 'Tea break hội thảo 80 khách'); await t.fill('#evNgay', ngay(2)); await t.fill('#evGio', '08:00');
    await t.waitForTimeout(300);
  } },
  { ten: 'v930-3b-lich-su', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moO(t, 'BH', 'EVT', '.ev-dong'); await t.click('[data-ev="HDBH-2026-015"]'); await t.waitForSelector('#evSua');
    await t.evaluate(function () { var x = document.getElementById('evHuy'); if (x) x.scrollIntoView({ block: 'end' }); });
    await t.waitForTimeout(300);
  } },
  { ten: 'v930-3-chi-tiet-lich-su', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moO(t, 'BH', 'EVT', '.ev-dong'); await t.click('[data-ev="HDBH-2026-015"]'); await t.waitForSelector('#evSua'); await t.waitForTimeout(300);
  } },
  { ten: 'v930-4-event-sap-toi-bep', cho: '.gwrap', du_lieu: DU_LIEU, mo: function (t) { return moO(t, 'SX', 'EVSAP', '[data-evxem]'); } },
  { ten: 'v930-5-xin-doi-sat-gio', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) {
    await moO(t, 'SX', 'EVSAP', '[data-evxem]'); await t.click('[data-evxem="HDBH-2026-019"]'); await t.waitForSelector('#evDongY'); await t.waitForTimeout(300);
  } }
];
