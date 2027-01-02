/* v1357: dòng đỏ khi đơn và phân công khác nơi lấy, câu hỏi khi chọn khác nơi khách hẹn, lịch sử thanh toán. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1347_diem_lay.cjs --che-do bat --khung 390x844 --ra /tmp/anh1347 */
'use strict';
var goc = require('./kich_ban_745_so_don.cjs'), xem = require('./kich_ban_965_don_erp.cjs').filter(function (x) { return x.ten === 'xem-don'; })[0];
var dl = JSON.parse(JSON.stringify(goc.filter(function (x) { return x.ten === 'so-don'; })[0].du_lieu)), ds = dl['vagabond.so_don.danh_sach'].message;
var mo = goc.filter(function (x) { return x.ten === 'so-don-the'; })[0].mo;
var DIEM = [{ ma: 'SALES', ten: 'Sales Online' }, { ma: 'TCV', ten: 'District 1' }];
var L = Object.assign({}, ds.rows[2], { khoa: 'web:VGB2611E0201', ma: 'VGB2611E0201', don_erp: 'VGB2611E0201', pancake_id: 'VGB2611E0201', khach: 'Khách Mẫu', dia_chi: '', tu_lay: 1, diem: 'SALES', nhom: 'lay', thu: 0, tien: null, loi_chuc: '',
  vdo: { name: 'VD-2026-00201', trang_thai: 'Chờ khách lấy', kenh: 'Khách tự lấy', cach_nhan: 'Tự lấy', diem_pickup: 'TCV', lech_diem: { ma: 'SALES', don: 'Sales Online', gan: 'District 1' } } });
var CHUA = Object.assign({}, L, { khoa: 'web:VGB2611E0202', ma: 'VGB2611E0202', don_erp: 'VGB2611E0202', pancake_id: 'VGB2611E0202', nhom: 'gan', vdo: { name: 'VD-2026-00202', trang_thai: 'Chờ giao', kenh: 'Khách tự lấy', cach_nhan: 'Tự lấy' } });
ds.rows = [L, CHUA]; ds.cac_diem = DIEM;
dl['vagabond.van_don.ds_diem_pickup'] = { message: [{ ma: 'SALES', ngan: 'Sales Online', nhan: 'Pickup tại Sales Online', dia_chi: '1 Đường Mẫu' }, { ma: 'TCV', ngan: 'District 1', nhan: 'Pickup tại District 1', dia_chi: '9 Đường Mẫu' }] };
var dlX = JSON.parse(JSON.stringify(xem.du_lieu)), d = dlX['vagabond.don_erp.mo'].message.don;
d.noi = [{ gd: 'GD-1', tien: 300000, luc: '14:40 02/01' }];
d.lan_tra = [{ cach: 'Chuyển khoản', tien: 300000, luc: '2027-01-02 14:40', gd: 'GD-1' }, { cach: 'Chuyển khoản', tien: 120000, luc: '2027-01-02 09:31', gd: 'GD-2' }, { cach: 'Tiền mặt', tien: 50000, luc: '2027-01-02 18:05', tay: 1 }, { cach: 'Khoản khác', tien: 30000, luc: '' }];
d.lan_gan = [{ luc: '2027-01-02 08:00', cau: 'Lập vận đơn, khách hẹn tự lấy', ai: '' }, { luc: '2027-01-02 09:34', cau: 'Khách lấy tại District 1', ai: 'Nhân viên Thử' }, { luc: '2027-01-02 09:41', cau: 'Khách lấy tại Sales Online', ai: 'Nhân viên Mẫu' }];
async function moGan(t, mo) { await xem.mo(t); if (mo) await t.click('[data-vdlangan] summary'); await t.evaluate(function () { document.querySelector('[data-vdlangan]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }
module.exports = [
  { ten: 'phan-cong-gon', cho: '.gwrap', du_lieu: dlX, mo: function (t) { return moGan(t, 0); } },
  { ten: 'phan-cong-mo', cho: '.gwrap', du_lieu: dlX, mo: function (t) { return moGan(t, 1); } },
  { ten: 'the-don', cho: '.gwrap', du_lieu: dl, mo: mo },
  { ten: 'hoi-lai', cho: '.gwrap', du_lieu: dl, mo: async function (t) {
    await mo(t); await t.click('[data-sddthe$="VGB2611E0202"] [data-sddviec]'); await t.waitForSelector('.shi'); await t.waitForTimeout(300);
    await t.evaluate(function () { [].slice.call(document.querySelectorAll('.shi')).filter(function (x) { return /District 1/.test(x.textContent); })[0].click(); });
    await t.waitForSelector('text=Khách đổi sang District 1'); await t.waitForTimeout(400); } },
  { ten: 'lich-su-gon', cho: '.gwrap', du_lieu: dlX, mo: async function (t) { await xem.mo(t); await t.evaluate(function () { document.querySelector('[data-dde-lan]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); } },
  { ten: 'lich-su', cho: '.gwrap', du_lieu: dlX, mo: async function (t) { await xem.mo(t); await t.click('[data-dde-lan] summary'); await t.evaluate(function () { document.querySelector('[data-dde-lan]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300);
    var o = await t.evaluate(function () { return [document.scrollingElement.scrollWidth - innerWidth, Math.min.apply(null, [].slice.call(document.querySelectorAll('[data-dde-lan] *')).map(function (x) { return parseFloat(getComputedStyle(x).fontSize); }))]; });
    if (o[0] > 0 || o[1] < 13) throw new Error('tràn hoặc chữ nhỏ: ' + o.join(' ')); } }
];
