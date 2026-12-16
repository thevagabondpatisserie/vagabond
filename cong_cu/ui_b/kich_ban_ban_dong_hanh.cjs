/* Bản dựng thử PR 808 (anh Việt 16/12/2026): Bạn đồng hành trên Chấm công và Đậu tích phước.
 * Dữ liệu bịa cho việc chụp, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_ban_dong_hanh.cjs --che-do bat --khung 390x844
 */
'use strict';
var VAI = ['System Manager', 'Giám đốc', 'Quản lý cửa hàng', 'Sales User'];
function khoiDong() {
  return { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Phục vụ' },
    quyen_nen: null, ho_so_nv: null, cham_cong: { nv: 1, ql: 0, cho_duyet: 0 } } };
}
var CUNG_CA = [{ ma: 'E1', ten: 'Bảo Ngọc', mau: '#f7d6df' }, { ma: 'E2', ten: 'Thu Hà', mau: '#d6eef7' }, { ma: 'E3', ten: 'Mỹ Tiên', mau: '#e6f2d6' }, { ma: 'E4', ten: 'Quốc Huy', mau: '#f2e3cf' }];
var TAT_CA = CUNG_CA.concat([{ ma: 'E5', ten: 'Minh Khang', bo_phan: 'Bếp Pastry' }, { ma: 'E6', ten: 'Lan Chi', bo_phan: 'Pha chế' }]);
function ccToi(them) {
  return Object.assign({ co_ho_so: 1, ho_ten: 'Nguyễn Thử Nghiệm', bay_gio: '2026-12-01 05:52', nut: { viec: 'vao', chu: 'Vào ca' }, phien_ban_dong_y: 'CC-1',
    ca: { ma: 'L1', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', ten_ngay: 'Hôm nay 01/12', diem: 'Điểm Mẫu' }, chup_anh: 1, kiem: 'wifi_dinh_vi',
    dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, anh_dang_ky: 'Đã duyệt',
    dk: [{ k: 'wifi', ok: 1, chu: 'Wifi công ty' }, { k: 'vi_tri', ok: 1, chu: 'Đúng vị trí' }],
    gan_day: [{ ma: 'L0', ten_ngay: 'Thứ Hai 30/11', ten_ca: 'Full Sáng', vao: '05:54', ra: '14:30', chu: 'Đúng giờ', mau: 'g' }],
    ban_dong_hanh: { ma: 'gau-truc', so_ca: 42 }, dau: { moi: 2, cung_ca: CUNG_CA, tat_ca: TAT_CA } }, them || {});
}
var RA = { nut: { viec: 'ra', chu: 'Ra ca' }, bay_gio: '2026-12-01 14:31', ca: { ma: 'L1', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', ten_ngay: 'Hôm nay 01/12', diem: 'Điểm Mẫu', vao: '05:52' } };
var HU = { dem: { nhan: 5, gui: 3, cho_moi: 2, da_moi: 1 }, dong: [
  { ma: 'DTP-1', ten: 'Bảo Ngọc', cau: 'Cảm ơn bạn đã đỡ quầy lúc đông.', kem: 'tra_sua', da_moi: 0, luc: 'Hôm nay 14:32' },
  { ma: 'DTP-2', ten: 'Minh Khang', cau: 'Cảm ơn đã dọn bếp giúp mình tối qua.', kem: 'bua_trua', da_moi: 0, luc: 'Hôm qua 21:05' },
  { ma: 'DTP-3', ten: 'Thu Hà', cau: 'Hôm nay làm cùng vui lắm.', kem: 'mon_khac', mon: 'Một ly nước mía', da_moi: 0, luc: 'Thứ Bảy 28/11' }, { ma: 'DTP-4', ten: 'Quốc Huy', cau: 'Cảm ơn anh đã đứng quầy thay em.', kem: '', luc: 'Thứ Sáu 27/11' },
  { ma: 'DTP-5', ten: 'Lan Chi', cau: 'Cảm ơn chị đã chỉ em pha lại ly matcha.', kem: 'ca_phe', da_moi: 1, luc: 'Thứ Năm 26/11' }] };
function moCC(t) { return t.click('.gt[data-nhom="NS"]').then(function () { return t.waitForSelector('[data-go="NSCC"]'); }).then(function () { return t.click('[data-go="NSCC"]'); }).then(function () { return t.waitForTimeout(700); }); }
function dl(cc) { return { 'vagabond.nhan_su.khoi_dong': khoiDong(), 'vagabond.cham_cong.cua_toi': { message: cc }, 'vagabond.dau_tich_phuoc.hu_dau': { message: HU }, 'vagabond.ban_dong_hanh.chon': { message: { ok: 1 } } }; }
module.exports = [
  { ten: 'bdh-vao-ca', cho: '.gwrap', mo: moCC, du_lieu: dl(ccToi()) },
  { ten: 'bdh-vao-ca-moi-gap', cho: '.gwrap', mo: moCC, du_lieu: dl(ccToi({ ban_dong_hanh: { ma: 'canh-cut-dau-bep', so_ca: 6 } })) },
  { ten: 'bdh-chua-chon', cho: '.gwrap', mo: moCC, du_lieu: dl(ccToi({ ban_dong_hanh: { ma: '' } })) },
  { ten: 'bdh-chon', cho: '.gwrap', mo: async function (t) { await moCC(t); await t.click('button[data-bdhchon]'); await t.waitForTimeout(500); }, du_lieu: dl(ccToi()) },
  { ten: 'bdh-ra-ca', cho: '.gwrap', mo: async function (t) { await moCC(t); await t.evaluate(function () { var x = document.querySelector('[data-bdhgui]'); if (x) x.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }, du_lieu: dl(ccToi(Object.assign({ ban_dong_hanh: { ma: 'than-den', so_ca: 71 } }, RA))) },
  { ten: 'bdh-ra-ca-dau', cho: '.gwrap', mo: moCC, du_lieu: dl(ccToi(Object.assign({ ban_dong_hanh: { ma: 'than-den', so_ca: 71 } }, RA))) },
  { ten: 'dau-gui', cho: '.gwrap', mo: async function (t) { await moCC(t); await t.click('[data-bdhgui]'); await t.waitForTimeout(300); await t.click('[data-bdhng="E1"]'); await t.waitForTimeout(150); await t.click('[data-bdhgy="0"]'); await t.waitForTimeout(150); await t.click('[data-bdhkem="tra_sua"]'); await t.waitForTimeout(400); }, du_lieu: dl(ccToi(RA)) },
  { ten: 'dau-gui-mon-khac', cho: '.gwrap', mo: async function (t) { await moCC(t); await t.click('[data-bdhgui]'); await t.waitForTimeout(300); await t.click('[data-bdhng="E1"]'); await t.waitForTimeout(150); await t.click('[data-bdhgy="0"]'); await t.waitForTimeout(150); await t.click('[data-bdhkem="mon_khac"]'); await t.waitForTimeout(200); await t.fill('[data-bdhmon]', 'Một ly nước mía'); await t.evaluate(function () { var x = document.querySelector('[data-bdhmon]'); if (x) x.scrollIntoView({ block: 'end' }); }); await t.waitForTimeout(400); }, du_lieu: dl(ccToi(RA)) },
  { ten: 'goc-tinh', cho: '.gwrap', mo: async function (t) { await moCC(t); await t.evaluate(function () { var x = document.querySelector('[data-bdhtinh]'); if (x) x.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }, du_lieu: dl(ccToi()) },
  { ten: 'tinh-chuoi', cho: '.gwrap', mo: async function (t) { await moCC(t); await t.click('[data-bdhtinh="chuoi"]'); await t.waitForTimeout(300); for (var i = 0; i < 3; i++) { await t.click('[data-bdhtinhbam]'); } await t.waitForTimeout(2000); }, du_lieu: dl(ccToi()) },
  { ten: 'tinh-mo', cho: '.gwrap', mo: async function (t) { await moCC(t); await t.click('[data-bdhtinh="mo"]'); await t.waitForTimeout(300); for (var i = 0; i < 7; i++) { await t.click('[data-bdhtinhbam]'); } await t.waitForTimeout(150); }, du_lieu: dl(ccToi()) },
  { ten: 'hu-dau', cho: '.gwrap', mo: async function (t) { await moCC(t); await t.click('[data-bdhhu]'); await t.waitForTimeout(800); }, du_lieu: dl(ccToi()) }
];
