/* v721: màn Cài đặt có ô tìm (anh Việt 05/12/2026). Chạy: node cong_cu/ui_b/chup.cjs --ra /tmp/anh721 --kich-ban cong_cu/ui_b/kich_ban_cai_dat_721.cjs */
'use strict';
module.exports = [
  { ten: 'cai-dat', cho: '.gwrap', mo: async function (t) { await t.click('.gt[data-nhom="KHAC"]'); await t.waitForSelector('#vgbTimNhom'); } },
  { ten: 'cai-dat-tim', cho: '.gwrap', mo: async function (t) {
    await t.click('.gt[data-nhom="KHAC"]'); await t.waitForSelector('#vgbTimNhom'); await t.fill('#vgbTimNhom', 'may in'); await t.waitForSelector('#vgbNhomKQ .hub'); } },
  { ten: 'cai-dat-khong-co', cho: '.gwrap', mo: async function (t) {
    await t.click('.gt[data-nhom="KHAC"]'); await t.waitForSelector('#vgbTimNhom'); await t.fill('#vgbTimNhom', 'xyz khong co'); await t.waitForSelector('#vgbNhomKQ .vgbtrong'); } }
];
