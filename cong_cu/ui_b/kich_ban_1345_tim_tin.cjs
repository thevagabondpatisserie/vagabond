/* v1359 Madeleine: tìm chữ trong một cuộc chat, tìm cuộc chat theo mã đơn. Máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1345_tim_tin.cjs --che-do bat --khung 390x844 --ra /tmp/anh
 * Kịch bản tự bấm thật: gõ, mở kết quả ở tin cũ chưa tải, và kiểm tin đó hiện giữa khung chat. */
'use strict';
var G = require('./kich_ban_729_hop_thu.cjs').filter(function (x) { return x.ten === 'hoi-thoai'; })[0];
/* Mở danh sách hội thoại qua ô tìm trang chủ, như G.mo nhưng chưa chọn khách. */
G.moDs = async function (t) {
  await t.fill('.vgbtim', 'chat tư vấn'); await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function () { Array.prototype.filter.call(document.querySelectorAll('#vgbKQ .hub'), function (x) { return (x.innerText || '').indexOf('Chat tư vấn khách') >= 0; })[0].click(); });
  await t.waitForSelector('.hk-tim input');
};
var M = 'vagabond.hop_thu_khach.mo', DS = 'vagabond.hop_thu_khach.danh_sach', T = 'vagabond.tim_tin.trong_chat';
function sao(x) { return JSON.parse(JSON.stringify(x)); }
function tin(i, chu) {
  return { name: 'T' + i, chieu: i % 2 ? 'Vào' : 'Ra', loai: 'Chữ', noi_dung: chu || 'Tin số ' + i, nguon: 'Sales', ten_nguoi: 'Sales Thử', trang_thai: 'Đã gửi',
    luc: '2026-11-1' + (i < 60 ? 8 : 9) + ' ' + String(8 + Math.floor((i % 60) / 6)).padStart(2, '0') + ':' + String((i % 6) * 10).padStart(2, '0') + ':00' };
}
var TIN = []; for (var i = 0; i < 90; i++) TIN.push(tin(i, i === 7 ? 'Bánh kem dâu 16cm viết chữ Mừng thọ bà, giao trước 10 giờ sáng giúp em' : ''));
var DL = sao(G.du_lieu);
var KQ = [
  { name: 'T7', chieu: 'Vào', ten: 'Khách Thử', luc: TIN[7].luc, khuc: [['Bánh ', 0], ['kem', 1], [' dâu 16cm viết chữ Mừng thọ bà, giao trước 10 giờ sáng giúp em', 0]] },
  { name: 'T4', chieu: 'Ra', ten: 'Sales Thử', luc: TIN[4].luc, khuc: [['...bên The Vagabond có bánh ', 0], ['kem', 1], [' dâu và ', 0], ['kem', 1], [' phô mai, Quý khách xem giúp...', 0]] }];
async function gia(t) {
  await t.route('**/api/method/' + M + '*', function (r) {
    var q = r.request().postData() || r.request().url(), m = sao(DL[M]), cu = /truoc/.test(q);
    m.message.tin = cu ? TIN.slice(0, 30) : TIN.slice(30); m.message.con_cu = cu ? 0 : 1;
    return r.fulfill({ contentType: 'application/json', body: JSON.stringify(m) });
  });
  await t.route('**/api/method/' + T + '*', function (r) { return r.fulfill({ contentType: 'application/json', body: JSON.stringify({ message: { ds: KQ, con_nua: 0 } }) }); });
}
async function moTim(t) {
  await gia(t); await G.mo(t);
  if (await t.isVisible('[data-timtin]')) await t.click('[data-timtin]');
  else { await t.click('.hk-dai [data-them]'); await t.click('text=Tìm trong cuộc chat'); }
  await t.waitForSelector('.sh .hk-shb input');
  if (!(await t.evaluate(function () { return document.activeElement === document.querySelector('.sh .hk-shb input'); }))) throw new Error('ô tìm chưa nhận con trỏ');
}
module.exports = [
  { ten: 'dau-chat', cho: '.gwrap', du_lieu: DL, mo: async function (t) { await gia(t); await G.mo(t); } },
  { ten: 'tim-trong-chat', cho: '.gwrap', du_lieu: DL, mo: async function (t) {
    await moTim(t); await t.fill('.sh .hk-shb input', 'kem'); await t.waitForSelector('.hk-kqt mark');
  } },
  { ten: 'toi-tin-cu', cho: '.gwrap', du_lieu: DL, mo: async function (t) {
    await moTim(t); await t.fill('.sh .hk-shb input', 'kem'); await t.waitForSelector('.hk-kqt mark'); await t.click('.sh .shi');
    await t.waitForSelector('[data-tin="T7"].hk-sang'); await t.waitForTimeout(900);
    var y = await t.evaluate(function () { var r = document.querySelector('[data-tin="T7"]').getBoundingClientRect(); return [r.top, r.bottom, innerHeight]; });
    if (y[0] < 60 || y[1] > y[2] - 60) throw new Error('tin tìm thấy không nằm trong khung nhìn: ' + y);
  } },
  { ten: 'tim-ma-don', cho: '.gwrap', du_lieu: DL, mo: async function (t) {
    var goi = [];
    await t.route('**/api/method/' + DS + '*', function (r) { goi.push(r.request().postData() || r.request().url()); return r.fallback(); });
    await G.moDs(t);
    await t.fill('.hk-tim input', 'VGB2611E0139'); await t.waitForTimeout(900);
    if (!/so_ngay=0|"so_ngay":\s*"?0/.test(goi[goi.length - 1])) throw new Error('đang tìm mà còn lọc ngày: ' + goi[goi.length - 1]);
  } }
];
