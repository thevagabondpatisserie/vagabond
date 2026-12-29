/* v1168: bộ lọc kiểu Pancake thử bằng thao tác thật trên app_bep.js với máy chủ giả (dữ liệu bịa của kịch bản 745, 729).
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1168_loc_nhieu.cjs --che-do bat --khung 390x844,1247x821 --ra /tmp/anh1168
 */
'use strict';
var don = require('./kich_ban_745_so_don.cjs')[0], chat = require('./kich_ban_729_hop_thu.cjs')[0];
function bo(name, ten, loc, chung) { return { name: name, ten: ten, loc: loc, chung: chung, mo_ta: Object.keys(loc).join(', '), sua: 1 }; }
var LUU_DON = { message: { duoc_chung: 1, ds: [
  bo('a1', 'District 1 giao chiều', { 'Điểm': ['dscc=diem|TCV'], 'Khung giờ': ['dscc=gio|buoi:chieu'], 'Cách nhận': ['dscc=nhan|giao'] }, 1),
  bo('a2', 'NVHTN giao sáng', { 'Điểm': ['dscc=diem|NVHTN'], 'Khung giờ': ['dscc=gio|buoi:sang'], 'Cách nhận': ['dscc=nhan|giao'] }, 1),
  bo('a3', 'Trừ đơn đã xong, đã huỷ', { 'Trạng thái': ['dscc=tt|!huy|xong'] }, 0)] } };
var LUU_CHAT = { message: { duoc_chung: 0, ds: [bo('b1', 'Đợi lâu, chưa có số', { 'Thứ tự': ['dscc=xep|doi'], 'Số điện thoại': ['dscc=sdt|khong'] }, 0)] } };
var goc = chat.du_lieu['vagabond.hop_thu_khach.danh_sach'].message;
var DU_DON = Object.assign({}, don.du_lieu, { 'vagabond.bo_loc_luu.ds': LUU_DON, 'vagabond.bo_loc_luu.luu': { message: { name: 'x' } } });
/* Hai đơn có đủ nhân viên, khách, ngày lên để các chip mới hiện. */
var dsDon = JSON.parse(JSON.stringify(don.du_lieu['vagabond.so_don.danh_sach']));
dsDon.message.rows.forEach(function (r, i) { if (r.nguon === 'chat') Object.assign(r, { sales: i % 2 ? 'Nhân viên Thử' : 'Nhân viên Mẫu', khach_cu: i % 2, tao: '2026-11-' + (i % 2 ? '20' : '18') + ' 09:00' }); });
DU_DON['vagabond.so_don.danh_sach'] = dsDon;
var DU_CHAT = Object.assign({}, chat.du_lieu, { 'vagabond.bo_loc_luu.ds': LUU_CHAT, 'vagabond.hop_thu_khach.danh_sach': { message: Object.assign({}, goc, {
  dem_sdt: { '': 12, co: 7, khong: 5 }, dem_sales: { '': 12, 'a@vi-du.test': 6, _chua_co: 6 }, sales_ds: [{ k: 'a@vi-du.test', ten: 'Nhân viên Thử' }, { k: '_chua_co', ten: 'Chưa có người' }] }) } });
async function moDon(t) {
  await t.fill('.vgbtim', 'đơn hàng'); await t.waitForSelector('#vgbKQ [data-go="QLDT"]'); await t.click('#vgbKQ [data-go="QLDT"]');
  await t.waitForSelector('[data-sddso]', { timeout: 10000 }); await t.waitForTimeout(400);
}
function doc(t) {
  return t.evaluate(function () {
    return { gon: Array.prototype.map.call(document.querySelectorAll('.lcg-n.posc-on'), function (n) { return n.textContent.replace(/\s+/g, ' ').trim(); }),
      luu: document.querySelector('.lcg-l').textContent.trim(), don: Array.prototype.map.call(document.querySelectorAll('[data-sddthe]'), function (x) { return x.getAttribute('data-sddthe'); }), tran: document.documentElement.scrollWidth - innerWidth };
  });
}
function chac(dung, chu, k) { if (!dung) throw new Error(chu + ' ' + JSON.stringify(k)); }
async function mo1(t, ten) { await t.click('.lcg-n[title="' + ten + '"]'); await t.waitForTimeout(200); }
async function apDung(t, so) { await t.click('[data-lcgluu]'); await t.waitForSelector('.sh [data-lla]'); await t.click('.sh [data-lla="' + so + '"]'); await t.waitForTimeout(700); }
function canh(ten, du, lam) { return { ten: ten, cho: '.gwrap', du_lieu: du, mo: lam }; }
module.exports = [
  canh('luu-danh-sach', DU_DON, async function (t) { await moDon(t); await t.click('[data-lcgluu]'); await t.waitForSelector('.sh [data-lla]'); await t.waitForTimeout(300); }),
  canh('luu-ap', DU_DON, async function (t) {
    await moDon(t); await apDung(t, 'a1');
    var k = await doc(t); chac(k.luu === 'District 1 giao chiều' && k.gon.length === 4 && k.don.length && k.tran <= 0, 'áp bộ lọc đã lưu', k);
  }),
  canh('luu-ap-khong-co-don', DU_DON, async function (t) {
    /* Điểm và buổi không có đơn nào nên chip ẩn: vẫn phải áp đủ, ra danh sách rỗng, không âm thầm bỏ điều kiện. */
    await moDon(t); await apDung(t, 'a2');
    var k = await doc(t); chac(k.gon.length === 4 && !k.don.some(function (x) { return x.indexOf('quay') < 0; }), 'áp bộ lọc không có đơn', k);
  }),
  canh('luu-x-mot-chip', DU_DON, async function (t) {
    await moDon(t); await apDung(t, 'a1'); await t.click('[data-lcgdx="Khung giờ"]'); await t.waitForTimeout(400);
    var k = await doc(t); chac(k.luu === 'Đã lưu' && k.gon.length === 3 && !k.gon.some(function (x) { return /Buổi/.test(x); }), 'X một chip', k);
  }),
  canh('luu-moi', DU_DON, async function (t) {
    await moDon(t); await mo1(t, 'Điểm'); await t.click('[data-dscc="diem|TCV"]'); await t.waitForTimeout(300);
    await t.click('[data-lcgluu]'); await t.waitForSelector('[data-llm]'); await t.click('[data-llm]'); await t.waitForSelector('[data-lsten]');
    await t.fill('[data-lsten]', 'Đơn District 1'); await t.waitForTimeout(300);
  }),
  canh('nhieu-bang', DU_DON, async function (t) {
    await moDon(t); await mo1(t, 'Trạng thái'); await t.click('[data-locnhieu^="tt|"]'); await t.waitForSelector('.loc-n');
    await t.click('[data-ln="huy"]'); await t.click('[data-ln="xong"]'); await t.click('[data-lnk="1"]'); await t.waitForTimeout(300);
  }),
  canh('nhieu-loai-tru', DU_DON, async function (t) {
    await moDon(t); await t.click('[data-lcgdx="Ngày tới"]').catch(function () { return t.click('.lcg-dx'); }); await t.waitForTimeout(300);
    var truoc = await doc(t); await apDung(t, 'a3');
    var k = await doc(t); chac(k.gon.some(function (x) { return x.indexOf('Trừ ') === 0; }) && k.don.length === truoc.don.length - 2, 'loại trừ Đã huỷ', [truoc, k]);
  }),
  canh('ngay-len', DU_DON, async function (t) {
    await moDon(t); await mo1(t, 'Ngày lên đơn'); await t.click('[data-dscc="len|hom_nay"]'); await t.waitForTimeout(400);
    var k = await doc(t); chac(k.don.length && k.don.every(function (x) { return x.indexOf('chat:') === 0; }), 'ngày lên đơn', k);
    await mo1(t, 'Ngày lên đơn'); await t.click('[data-sddkhoang="len"]'); await t.waitForSelector('[data-skt]'); await t.waitForTimeout(300);
  }),
  canh('chat-loc', DU_CHAT, async function (t) {
    await chat.mo(t); await t.click('[data-lcgluu]'); await t.waitForSelector('.sh [data-lla]'); await t.click('.sh [data-lla="b1"]'); await t.waitForTimeout(900);
    var k = await doc(t); chac(k.luu === 'Đợi lâu, chưa có số' && k.gon.length === 2 && k.tran <= 0, 'áp ở Chat', k);
  }),
  canh('chat-giu-bo-loc-dang-mo', DU_CHAT, async function (t) {
    /* Danh sách tự tải lại trong lúc đang đọc các lựa chọn: ô lựa chọn phải còn mở. */
    await chat.mo(t); await mo1(t, 'Trạng thái');
    await t.evaluate(function () { document.querySelector('.hk-tim').setAttribute('data-cu', '1'); });
    await t.waitForFunction(function () { var o = document.querySelector('.hk-tim'); return o && !o.hasAttribute('data-cu'); }, null, { timeout: 25000 });
    await t.waitForTimeout(200);
    var con = await t.evaluate(function () { return Array.prototype.filter.call(document.querySelectorAll('[data-locnhieu]'), function (x) { return x.offsetParent; }).length; });
    chac(con === 1, 'tự tải lại làm đóng bộ lọc đang mở', con);
  }),
  canh('chat-trang-thai-nhieu', DU_CHAT, async function (t) {
    await chat.mo(t); await mo1(t, 'Trạng thái'); await t.click('[data-locnhieu^="@tt|"]'); await t.waitForSelector('.loc-n');
    chac(await t.evaluate(function () { return document.querySelectorAll('.loc-n').length; }) === 1, 'mở hai bảng chọn chồng nhau', 0);
    await t.click('[data-ln="chua_tra_loi"]'); await t.click('[data-ln="hua_nhan_lai"]'); await t.waitForTimeout(200);
  }),
  canh('chat-kenh-tru', DU_CHAT, async function (t) {
    await chat.mo(t); await mo1(t, 'Kênh'); await t.click('[data-locnhieu^="kenh|"]'); await t.waitForSelector('.loc-n');
    await t.click('[data-ln="zalo"]'); await t.click('[data-lnk="1"]'); await t.click('[data-lnok]'); await t.waitForTimeout(600);
    var k = await doc(t); chac(k.gon.length === 1 && k.gon[0].indexOf('Trừ Zalo') === 0, 'chat loại trừ', k);
  })
];
