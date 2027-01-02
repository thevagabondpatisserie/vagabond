/* Màn In cờ bánh (v1198): mở từ màn Đơn hàng, bằng ĐÚNG app_bep.js với máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1198_in_co.cjs --che-do bat --khung 390x844,1247x821 --ra /tmp/anh1198
 * VGB_CO_IN=<tệp .html>: ghi lại trang in A4 để dựng PDF. VGB_ANH_MON như kịch bản 745.
 */
'use strict';
var CANH_745 = require('./kich_ban_745_so_don.cjs');
function lay745(ten) { return CANH_745.filter(function (c) { return c.ten === ten; })[0]; }
var goc = lay745('so-don');
var ANH = process.env.VGB_ANH_MON ? JSON.parse(require('fs').readFileSync(process.env.VGB_ANH_MON, 'utf8')) : [];
var MAU = [['do', 'Đỏ', '#e60046', '#ffffff'], ['vang', 'Vàng', '#f8c600', '#1c1a17'], ['cam', 'Cam đất', '#c45d34', '#ffffff'], ['xanh_la', 'Xanh lá', '#6f8f00', '#ffffff'],
  ['xanh_duong', 'Xanh dương', '#211fcf', '#ffffff'], ['hong', 'Hồng', '#f054a4', '#ffffff'], ['tim', 'Tím', '#7d1db5', '#ffffff']].map(function (m) { return { k: m[0], ten: m[1], nen: m[2], chu: m[3] }; });
function co(ten, cm, chu, mau, tu, so) { return { ten: ten, co: cm, khoa: ten.toLowerCase(), anh: ANH.length ? ANH[ten.length % ANH.length] : '', chu: chu, so: chu ? so || 1 : 0, mau: mau, tu: tu || 'quy_luat', mau_banh: '' }; }
var DON = [
  { vd: 'VD-2026-00042', ma: 'VGB-1042', khach: 'Ngọc Lan', ngay: '2026-11-20', gio: '9h - 11h', ghi: '1. Very Cherry 2.0 Ø16cm | lời chúc: Happy Birthday Mẹ yêu ❤️\n2. Epi Ø12cm | lời chúc: Chúc mừng sinh nhật bé Bắp 5 tuổi',
    co: [co('Very Cherry 2.0', '16cm', 'Happy Birthday Mẹ yêu ❤️', 'do'), co('Epi', '12cm', 'Chúc mừng sinh nhật bé Bắp 5 tuổi', 'vang')] },
  { vd: 'VD-2026-00047', ma: 'VGB-1047', khach: 'Thu Hà', ngay: '2026-11-20', gio: '11h - 13h', ghi: 'Merry Christmas nhà mình', co: [co('Roman De La Rose', '18cm', 'Merry Christmas nhà mình!', 'do'), co('Candle', '12cm', '', 'xanh_duong')] },
  { vd: 'VD-2026-00118', ma: '102418', khach: 'Quốc Bảo', ngay: '2026-11-20', gio: '13h - 15h', ghi: 'Happy Birthday', co: [co('Matcha', '16cm', 'Happy Birthday', 'xanh_la', 'nho', 2), co('Tira-Missing-U 3.0', '16cm', 'Happy Birthday my sweetheart 🤍', 'cam')] },
  { vd: 'VD-2026-00051', ma: 'VGB-1051', khach: 'Emily Carter', ngay: '2026-11-20', gio: '13h - 15h', ghi: 'chúc mừng kỷ niệm 10 năm ngày cưới bố mẹ, cả nhà yêu bố mẹ rất nhiều 19.12', co: [co('Obon', '18cm', 'chúc mừng kỷ niệm 10 năm ngày cưới bố mẹ, cả nhà yêu bố mẹ rất nhiều 19.12', 'do', 'chua'), co('Candle', '16cm', '24 Dec - Enjoy the magic all hours 🎄🎁', 'xanh_duong', 'banh')] }
];
var DU_LIEU = Object.assign({}, goc.du_lieu, { 'vagabond.co_banh.lay': { message: { don: DON, mau: MAU } }, 'vagabond.co_banh.nho_mau': { message: { khoa: 'obon', mau: 'tim' } } });
/* Bộ đơn của kịch bản 745 chỉ một đơn có lời chúc; cho thêm để nút ghi đúng số đơn. */
var ds = JSON.parse(JSON.stringify(goc.du_lieu['vagabond.so_don.danh_sach']));
ds.message.rows.forEach(function (r) { if (/1042|1051|102418/.test(r.ma)) r.loi_chuc = 'Happy Birthday'; if (/1042|1047|1051|102418/.test(r.ma)) r.vdo = r.vdo || { name: 'VD-2026-0' + r.ma.slice(-4), trang_thai: 'Chờ giao' }; });
/* v1214: dấu đã in cờ. */
var CO_IN = { 1042: 'chua', 1051: 'doi', 102418: 'roi', 1047: 'chua' };
ds.message.rows.forEach(function (r) { var k = CO_IN[String(r.ma).split('-').pop()]; if (k) { r.co_in = k; r.co_dau = 'x'; if (k !== 'chua') { r.co_in_luc = '2026-11-20 08:05'; r.co_in_ten = 'Người Bán Mẫu'; } } });
DU_LIEU['vagabond.so_don.danh_sach'] = ds;
/* Thêm năm đơn chưa vào danh sách giao hàng để xem dòng báo thu gọn. */
var THIEU = JSON.parse(JSON.stringify(DU_LIEU)), mau = ds.message.rows.filter(function (r) { return /1042/.test(r.ma); })[0];
for (var i = 1; i < 6; i++) THIEU['vagabond.so_don.danh_sach'].message.rows.push(Object.assign({}, JSON.parse(JSON.stringify(mau)), { khoa: 'vgb:t' + i, ma: 'VGB-200' + i, vdo: null, name: 'T' + i }));
DU_LIEU['vagabond.co_banh.chon_banh'] = { message: { mau: MAU, banh: [['Very Cherry', 'do'], ['Epi', 'vang'], ['Candle', 'xanh_duong'], ['Tira-Missing-U 3.0', 'cam'], ['Roman De La Rose', 'do'], ['Matcha', 'xanh_la'], ['Obon', 'cam'], ['Monsoon', 'vang']].map(function (x) {
  return { ten: x[0], khoa: x[0].toLowerCase(), anh: ANH.length ? ANH[x[0].length % ANH.length] : '', mau: x[1], tu: 'quy_luat' }; }) } };
async function moNhanh(t) { await goc.mo(t); await t.click('[data-conhanh]'); await t.waitForSelector('[data-cn="hinh"]', { timeout: 8000 }); }
async function mo(t) { await goc.mo(t); await t.click('[data-sddinco]'); await t.waitForSelector('[data-cothe]', { timeout: 10000 }); await t.waitForTimeout(400); }
var THE_GON = JSON.parse(JSON.stringify(lay745('so-don-the').du_lieu));
THE_GON['vagabond.so_don.danh_sach'].message.rows.forEach(function (r, i) { r.co_in = ['chua', 'roi', 'doi'][i]; r.co_dau = 'x'; });
function canh(ten, lam) { return { ten: ten, cho: '.gwrap', du_lieu: DU_LIEU, mo: lam }; }
module.exports = [
  canh('co-nut', async function (t) { await goc.mo(t); }),
  /* v1220: nhãn cờ đứng ngay dưới khối bánh và lời chúc của thẻ đơn gọn (v1216). */
  Object.assign({}, lay745('so-don-the'), { ten: 'co-the-gon', du_lieu: THE_GON }),
  canh('co-loc-chua', async function (t) { await goc.mo(t); await t.click('[data-sddco="chua"]'); await t.waitForTimeout(300); }),
  canh('co-loc-roi', async function (t) { await goc.mo(t); await t.click('[data-sddco="roi"]'); await t.waitForTimeout(300); }),
  canh('co-trong-don', async function (t) { await goc.mo(t); await t.click('[data-sddthe*="102418"]'); await t.waitForSelector('[data-sddcodau]', { timeout: 8000 }); await t.waitForTimeout(400); await t.evaluate(function () { var o = document.querySelectorAll('[data-sddcodau]'); o[o.length - 1].scrollIntoView({ block: 'end' }); }); }),
  Object.assign(canh('co-xem-thieu', async function (t) { await mo(t); }), { du_lieu: THIEU }),
  canh('co-xem', async function (t) {
    await mo(t);
    if (process.env.VGB_CO_IN) {
      await t.evaluate(function () { window.open = function () { return { document: { open: function () { }, close: function () { }, write: function (x) { window.__in = x; } } }; }; });
      await t.click('#coIn'); require('fs').writeFileSync(process.env.VGB_CO_IN, await t.evaluate(function () { return window.__in || ''; }));
    }
  }),
  canh('co-sua', async function (t) { await mo(t); await t.click('[data-como="3_0"]'); await t.click('[data-comau="3_0"][data-k="tim"]'); await t.click('[data-cocola="3_0"][data-k="200"]'); await t.evaluate(function () { document.querySelector('[data-cothe="3_0"]').scrollIntoView(); }); }),
  canh('co-them', async function (t) { await mo(t); await t.click('[data-como="1_1"]'); await t.type('[data-cochu="1_1"]', 'Mừng thọ bà ngoại'); await t.waitForTimeout(200);
    var o = await t.evaluate(function () { return [document.activeElement.getAttribute('data-cochu'), document.getElementById('coIn').textContent]; });
    if (o[0] !== '1_1' || !/In 9 cờ/.test(o[1])) throw new Error('gõ chữ mất ô hoặc đếm sai: ' + o.join(' ')); }),
  canh('co-nhanh', async function (t) { await moNhanh(t); await t.type('#cnChu', 'Anna'); await t.click('[data-cncau="0"]'); await t.click('[data-cnbanh="very cherry"]'); await t.evaluate(function () { document.activeElement.blur(); document.querySelector('[data-cnthan]').parentNode.scrollTop = 0; }); await t.waitForTimeout(300); }),
  canh('co-nhanh-cuoi', async function (t) { await moNhanh(t); await t.type('#cnChu', 'Chúc mừng sinh nhật bé Bắp'); await t.click('[data-cnbanh="epi"]'); await t.click('[data-cnthem]'); await t.type('#cnChu', 'Mừng thọ bà'); await t.click('[data-cnbanh="candle"]'); await t.click('[data-cnmau][data-k="hong"]'); await t.click('[data-cnso="1"]');
    await t.evaluate(function () { document.activeElement.blur(); var o = document.querySelector('[data-cnthan]').parentNode; o.scrollTop = o.scrollHeight; }); await t.waitForTimeout(300); }),
  canh('co-nhanh-dan', async function (t) { await moNhanh(t); await t.click('[data-cntab="dan"]'); await t.type('#coNhanhChu', 'Very Cherry: Happy Birthday Anna'); await t.waitForTimeout(200); })
];
