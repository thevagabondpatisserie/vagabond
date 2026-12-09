/* v761 Form đặt bánh gửi khách: chip Gửi form trên khung soạn, sheet xác nhận và mục Form đặt bánh
 * gửi khách trong Cài đặt trợ lý. Chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_761_form_khach.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh761
 */
'use strict';
var K757 = require('./kich_ban_757_tin_tu_dong.cjs');
var TD = K757.filter(function (m) { return m.ten === 'tin-tu-dong'; })[0];
var OS = K757.filter(function (m) { return m.ten === 'o-soan'; })[0];
function sao(x) { return JSON.parse(JSON.stringify(x)); }
var DU = sao(TD.du_lieu);
DU['vagabond.hop_thu_khach.cai_dat'].message.form_khach = {
  tieu_de: 'Đặt bánh cùng The Vagabond',
  loi_dan: 'Quý khách kiểm lại bánh, chọn địa chỉ và giờ nhận rồi bấm Gửi đơn. Đơn đến chúng tôi ngay, trang sau có mã thanh toán.',
  han_gio: 24, o: { nguoi_nhan: 'hien', hoa_don: 'an', ghi_chu: 'hien' },
  han_ds: [{ gio: 12, ten: '12 giờ' }, { gio: 24, ten: '24 giờ' }, { gio: 72, ten: '3 ngày' }],
  o_ds: [{ ma: 'nguoi_nhan', ten: 'Người nhận khác người đặt', giai_thich: 'Khách tặng bánh thì điền tên, số người nhận.' },
    { ma: 'hoa_don', ten: 'Hoá đơn công ty', giai_thich: 'Khách cần hoá đơn đỏ thì điền mã số thuế.' },
    { ma: 'ghi_chu', ten: 'Ghi chú cho tiệm', giai_thich: 'Khách dặn thêm về giao, nến, hộp.' }]
};
var DS = sao(OS.du_lieu);

module.exports = [
  { ten: 'o-soan-gui-form', cho: '.gwrap', du_lieu: DS, mo: async function (t) {
    await OS.mo(t); await t.waitForSelector('[data-v="form"]'); await t.waitForTimeout(300);
  } },
  { ten: 'xac-nhan-gui-form', cho: '.gwrap', du_lieu: DS, mo: async function (t) {
    await OS.mo(t); await t.click('[data-v="form"]'); await t.waitForSelector('.sh [data-y]'); await t.waitForTimeout(500);
  } },
  { ten: 'cai-dat-form', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await TD.mo(t); await t.waitForSelector('[data-fkhan]');
    await t.evaluate(function () { var w = document.querySelector('[data-fk="tieu_de"]'); w.scrollIntoView({ block: 'start' }); window.scrollBy(0, -160); });
    await t.waitForTimeout(400);
  } },
  { ten: 'cai-dat-form-duoi', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await TD.mo(t); await t.waitForSelector('[data-fko]');
    await t.evaluate(function () { var w = document.querySelector('[data-fko="ghi_chu"]'); w.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } }
];
