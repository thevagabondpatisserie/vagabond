'use strict';
/* v929: màn In giấy cho bếp (anh Việt 21/12/2026). Chụp bằng ĐÚNG app_bep.js, máy chủ giả, mã và tên bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_929_in_giay.cjs --che-do bat --khung 390x844 --ra /tmp/anh929
 */
var DS = { message: { ds: [
  { ma: 'BTPB90001', ten: 'Cốt bánh vani Mẫu', nhom: 'C' },
  { ma: 'BTPB90002', ten: 'Kem phô mai Mẫu', nhom: 'K' },
  { ma: 'BTPB90003', ten: 'Mứt dứa Mẫu', nhom: 'M' },
  { ma: 'BTPB90004', ten: 'Dough croissant Mẫu', nhom: 'D' }] } };
var DU = { 'vagabond.giay_bep.danh_sach_btp': DS,
  'vagabond.giay_bep.danh_sach_thanh_pham': { message: { ds: [{ ma: 'BAWC90001', ten: 'Bánh kem dâu Mẫu size 16', anh: '' }, { ma: 'BANU90002', ten: 'Tart chanh Mẫu', anh: '' }] } },
  'vagabond.giay_bep.tom_tat_ycsx': { message: { so_phieu: 7, so_mon: 42, chac: 2, nho: 2, khong: 2, trong: 2, khong_mon: [{ ten: 'Bánh mùa mới Mẫu', anh: '' }, { ten: 'Hộp quà Mẫu', anh: '' }], lenh: 18, lenh_to: 3, bo: [
    { ma: 'BAWC90012', cac_ma: ['BAWC90012', 'BAWC90001'], ten: 'Bánh kem dâu Mẫu', anh: '', size: 'Size 12: 4 cái, Size 16: 8 cái', bep: ['Bếp Pastry'] },
    { ma: 'BAEN90003', cac_ma: ['BAEN90003'], ten: 'Bánh phô mai Mẫu', anh: '', size: '12 cái', bep: ['Bếp Pastry', 'Bếp Baker'] },
    { ma: 'BANU90002', cac_ma: ['BANU90002'], ten: 'Tart chanh Mẫu', anh: '', size: '24 cái', bep: ['Bếp Baker'] }], tp: [
    { ma: 'BAWC90001', ten: 'Bánh kem dâu Mẫu size 16', can: 8, dvt: 'cái' }, { ma: 'BANU90002', ten: 'Tart chanh Mẫu', can: 24, dvt: 'cái' },
    { ma: 'BAEN90003', ten: 'Bánh phô mai Mẫu', can: 12, dvt: 'cái' }], ds: [
    { ma: 'BTPB90001', ten: 'Cốt bánh vani Mẫu', can: 1250, me: 2000, chac: 1 },
    { ma: 'BTPB90002', ten: 'Kem phô mai Mẫu', can: 900, me: 1500, chac: 1 },
    { ma: 'BTPB90003', ten: 'Mứt dứa Mẫu', can: 60, me: 800, chac: 0 },
    { ma: 'BTPB90004', ten: 'Dough croissant Mẫu', can: 120, me: 3000, chac: 0 }] } } };
async function moMan(t) {
  await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="INGIAY"]'); await t.click('[data-go="INGIAY"]');
  await t.waitForSelector('#igChon'); await t.waitForTimeout(300);
}
async function chon(t, ma, nut) {
  await t.click(nut || '#igChon'); await t.waitForSelector('.shi'); await t.waitForTimeout(200);
  await t.evaluate(function (m) { var r = Array.prototype.filter.call(document.querySelectorAll('.shi'), function (x) { return x.textContent.indexOf(m) >= 0; })[0]; r.click(); }, ma);
  await t.waitForTimeout(300);
}
function m(ten, fn) { return { ten: ten, cho: '.gwrap', du_lieu: DU, mo: async function (t) { await t.waitForTimeout(600); await fn(t); await t.waitForTimeout(400); } }; }
module.exports = [
  m('929-1-phan-he', async function (t) { await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="INGIAY"]'); }),
  m('929-2-man-trong', async function (t) { await moMan(t); }),
  m('929-3-chon', async function (t) { await moMan(t); await t.click('#igChon'); await t.waitForSelector('.shi'); }),
  m('929-4-da-chon', async function (t) { await moMan(t); await chon(t, 'BTPB90001'); await chon(t, 'BTPB90003');
    await t.evaluate(function () { var e = document.getElementById('igInSan'); if (e) e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }),
  m('1036-1-chon-thanh-pham', async function (t) { await moMan(t); await t.click('#igChonTp'); await t.waitForSelector('.shi'); }),
  m('1036-2-da-chon', async function (t) { await moMan(t); await chon(t, 'BTPB90001'); await chon(t, 'BAWC90001', '#igChonTp');
    await t.evaluate(function () { var e = document.getElementById('igInSan'); if (e) e.scrollIntoView({ block: 'end' }); }); await t.waitForTimeout(300); }),
  m('1036-3-may-soan-tp', async function (t) { await moMan(t); await t.click('#igYcSoan'); await t.waitForSelector('[data-igycxem]');
    await t.click('[data-igycxem="btp"]'); await t.click('[data-igycmon="BTPB90001"]'); await t.click('[data-igycxem="tp"]'); await t.click('[data-igycmon="BAWC90001"]');
    await t.evaluate(function () { document.querySelector('[data-igycxem]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }),
  m('1095-theo-banh', async function (t) { await moMan(t); await t.click('#igYcSoan'); await t.waitForSelector('[data-igbobep]');
    await t.click('[data-igbobep="Bếp Pastry"]'); await t.click('#igYcHet');
    await t.evaluate(function () { document.querySelector('[data-igbobep]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }),
  m('1092-khong-to-trong', async function (t) { await moMan(t); await t.click('#igYcSoan'); await t.waitForSelector('[data-igycxem]');
    await t.click('[data-igycxem="tp"]'); await t.click('[data-igycmon="BAWC90001"]');
    await t.evaluate(function () { document.querySelector('[data-igyctrong]').scrollIntoView({ block: 'end' }); window.scrollBy(0, 200); }); await t.waitForTimeout(300); }),
  m('1092-chon-tat-ca', async function (t) { await moMan(t); await t.click('#igYcSoan'); await t.waitForSelector('[data-igycxem]');
    await t.click('[data-igycxem="tp"]'); await t.click('#igYcHet');
    await t.evaluate(function () { document.querySelector('#igYcHet').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }),
  m('1036-4-so-lenh', async function (t) { await moMan(t); await t.click('#igYcSoan'); await t.waitForSelector('[data-igyc="so_lenh"]');
    await t.evaluate(function () { document.querySelector('[data-igyc="so_lenh"]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }),
  m('1036-5-danh-muc', async function (t) { await moMan(t);
    await t.evaluate(function () { document.querySelector('[data-ig="danh_muc_tp"]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }),
  m('929-5-may-soan', async function (t) { await moMan(t); await t.click('#igYcSoan'); await t.waitForSelector('[data-igyc]'); }),
  m('942-1-chon-mon', async function (t) { await moMan(t); await t.click('#igYcSoan'); await t.waitForSelector('[data-igycmon]');
    await t.click('[data-igycxem="btp"]'); await t.click('[data-igycmon="BTPB90001"]'); await t.click('[data-igycmon="BTPB90003"]'); await t.click('[data-igyctrong="10"]');
    await t.evaluate(function () { document.querySelector('[data-igycmon]').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); })
];
