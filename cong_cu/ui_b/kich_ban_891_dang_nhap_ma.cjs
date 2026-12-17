'use strict';
var G = { 'frappe.auth.get_logged_user': { message: 'Guest' } };
module.exports = [
  { ten: 'dn-mat-khau', cho: '#vgb .lgw', du_lieu: G },
  { ten: 'dn-ma-so', cho: '#vgb .lgw', du_lieu: G, mo: async function (t) { await t.click('#lgMa'); await t.waitForSelector('#lgSdt'); await t.fill('#lgSdt', '0900 000 412'); } },
  { ten: 'dn-ma-nhap', cho: '#vgb .lgw', du_lieu: Object.assign({ 'vagabond.dang_nhap_nv.gui_ma': { message: { ok: 1, kenh: 'zalo', song_giay: 300 } } }, G),
    mo: async function (t) { await t.click('#lgMa'); await t.fill('#lgSdt', '0900 000 412'); await t.click('#lgMaGui'); await t.waitForSelector('#lgMaO'); } },
  { ten: 'dn-ma-loi', cho: '#vgb .lgw', du_lieu: Object.assign({ 'vagabond.dang_nhap_nv.gui_ma': { message: { ok: 0, ly_do: 'khong_gui_duoc', kenh: 'zalo', cau: 'Chưa gửi được mã. Thử gửi qua kênh còn lại.' } } }, G),
    mo: async function (t) { await t.click('#lgMa'); await t.fill('#lgSdt', '0900 000 412'); await t.click('#lgMaGui'); await t.waitForSelector('#lgMaWa:not([style*="none"])'); } }
];
