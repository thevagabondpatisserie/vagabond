/* v1227 Bánh có sẵn từ Kiểm bánh trong màn Đơn hàng và Madeleine: chụp bằng ĐÚNG app_bep.js, dữ liệu bịa.
 *   VGB_ANH_MON=<tệp JSON mảng data URI> node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1227_tra_banh.cjs --che-do bat --khung 390x844,1366x768 --ra /tmp/anh1227
 */
'use strict';
function sao(x) { return JSON.parse(JSON.stringify(x)); }
var ANH = process.env.VGB_ANH_MON ? JSON.parse(require('fs').readFileSync(process.env.VGB_ANH_MON, 'utf8')) : [];
var goc = require('./kich_ban_745_so_don.cjs').filter(function (x) { return x.ten === 'so-don'; })[0], DON = sao(goc.du_lieu), CHAT = sao(require('./kich_ban_729_hop_thu.cjs')[0].du_lieu);
DON['vagabond.so_don.danh_sach'].message.len_don = 1;
var BANH = [['Kankin Mẫu', 'co', [[12, 600000, 2, 1, 4], [16, 890000, 1, 0, 3]]], ['Đào Hồng Trà Mẫu', 'co', [[16, 850000, 3, 0, 2]]], ['Khúc Cây Hạt Dẻ Mẫu', 'co', [[18, 780000, 2, 0, 0]]],
  ['Matcha Dâu Mẫu', 'co', [[12, 590000, 1, 0, 0]]], ['Socola Cam Mẫu', 'mai', [[12, 620000, 0, 1, 5], [16, 900000, 0, 0, 2]]], ['Tiramisu Mẫu', 'het', [[16, 820000, 0, 0, 0]]]];
var DS = BANH.map(function (b, i) { return { ten: b[0], loai: b[1], anh: ANH[i] || '', con: b[2].reduce(function (t, c) { return t + c[2]; }, 0), mai: 1,
  co: b[2].map(function (c) { return { ma: 'B' + i + c[0], cm: c[0], gia: c[1], con: c[2], giu: c[3], mai: c[4] }; }) }; });
DON['vagabond.tra_banh.bang_tra'] = { message: { co_so: 1, luc: '09:20', ds: DS, chu: 'Dạ hôm nay tiệm đang có sẵn: ...' } };
var MON = [];
DS.forEach(function (g) { g.co.forEach(function (c) { if (c.con > 0) MON.push({ ma: c.ma, ten: 'Bánh Ổ ' + g.ten + ', size ' + c.cm + 'cm', gia: c.gia, anh: g.anh, con: c.con, mo_ta: 'Cốt bánh mềm, kem tươi nhẹ, trái cây theo mùa.', link: 'https://vd.thu/banh' }); }); });
var mo = CHAT['vagabond.hop_thu_khach.mo'].message;
mo.goi_y = { bat: 1, tu_dien: 1, loai: 'Hỏi mua', tay: 0, loai_ai: 'Hỏi mua', mau: 'va', loai_ds: [], tom_tat: '', luc: '', dang_doc: 1,
  viec: [{ ma: 'co_san', may: 1, chu: 'Gửi 5 bánh có sẵn', mon: MON.map(function (m) { return m.ma; }), phu: 'Khách hỏi bánh có sẵn: máy chọn sẵn theo Kiểm bánh hôm nay, xem lại rồi gửi.' }] };
mo.du_thao = [];
mo.tin = [{ name: 'T-HOI', chieu: 'Vào', loai: 'Chữ', noi_dung: 'Em ơi hôm nay bánh nào có sẵn?', luc: '2026-11-20 09:29:00', nguon: 'Khách', trang_thai: 'Đã nhận', the_mon: [] }];
CHAT['vagabond.hop_thu_don.mon_de_gui'] = { message: { ds: MON, tong: 24, tran: 10, co_san: MON.length, nhom: [{ ma: 'Bánh ổ', ten: 'Bánh ổ', so: 18 }, { ma: 'Bánh mì', ten: 'Bánh mì', so: 6 }] } };
async function chat(t) {
  await t.fill('.vgbtim', 'chat tư vấn'); await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function () { [].slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf('Chat tư vấn khách') >= 0; })[0].click(); });
  await t.waitForSelector('.hk-d', { timeout: 10000 }); await t.click('.hk-d'); await t.waitForSelector('[data-gyv]'); await t.waitForTimeout(500);
}
async function kiem(t) {
  return t.evaluate(function () {
    var ra = [];
    if (document.documentElement.scrollWidth > innerWidth) ra.push('tràn ngang');
    document.querySelectorAll('#sddNhieu,[data-sddbanh],#sddLenDon,.shb button').forEach(function (b) {
      var r = b.getBoundingClientRect(); if (!r.width) return;
      if (r.height < 44) ra.push('nút thấp: ' + b.textContent); if (b.scrollWidth > b.clientWidth + 1) ra.push('chữ tràn: ' + b.textContent); });
    document.querySelectorAll('.hk-bcs .c span,.hk-bcs .c b').forEach(function (x) { if (parseFloat(getComputedStyle(x).fontSize) < 13) ra.push('chữ nhỏ'); });
    return ra;
  });
}
function don(ten, lam) { return Object.assign({}, goc, { ten: ten, du_lieu: DON, kiem: kiem, mo: async function (t) { await goc.mo(t); if (lam) await lam(t); await t.waitForTimeout(600); } }); }
async function bang(t) { await t.click('[data-sddbanh]'); await t.waitForSelector('.hk-bcs .shi'); }
module.exports = [
  don('1227-don-hang'), don('1227-banh-co-san', bang),
  don('1227-banh-tim', async function (t) { await bang(t); await t.fill('.sh input', 'tiramisu'); }),
  { ten: '1227-goi-y', cho: '.gwrap', du_lieu: CHAT, kiem: kiem, mo: chat },
  { ten: '1227-gui-mon', cho: '.gwrap', du_lieu: CHAT, kiem: kiem, mo: async function (t) { await chat(t); await t.click('[data-gyv="0"]'); await t.waitForSelector('.hk-gm .shi.on'); await t.waitForTimeout(500); } }
];
