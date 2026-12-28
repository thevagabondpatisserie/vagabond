/* v1149 Huỷ đơn từ Chat tư vấn khách: nút trên dòng đơn, bảng Huỷ đơn, đơn trùng, đơn khoá, đơn huỷ chờ hoàn, form hoàn điền sẵn.
 * Dữ liệu bịa.  node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1149_huy_don.cjs --che-do bat --khung 390x844 --ra /tmp/anh1148 */
'use strict';
var K757 = require('./kich_ban_757_xem_don.cjs'), K729 = require('./kich_ban_729_hop_thu.cjs');
var GOC_TD = K729.filter(function (m) { return m.ten === 'tao-don'; })[0], GOC = K757.filter(function (m) { return m.ten === 'tao-don-da-tra'; })[0];
var SUA = require('./kich_ban_780_sua_don.cjs')[0].du_lieu;
function sao(x) { return JSON.parse(JSON.stringify(x)); }
var LD = [['Khach doi y', 'Khách đổi ý'], ['Khach dat nham ngay', 'Khách đặt nhầm ngày'], ['Bep khong kip lam', 'Bếp không kịp làm'], ['Het nguyen lieu', 'Hết nguyên liệu'],
  ['Trung don', 'Trùng đơn'], ['Khong lien he duoc', 'Không liên hệ được khách'], ['Khac', 'Khác']].map(function (x) { return { k: x[0], ten: x[1] }; });
var ANH = 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="148" height="148"><rect width="148" height="148" fill="#fff"/><rect x="10" y="14" width="90" height="30" rx="8" fill="#eef2f2"/><rect x="38" y="54" width="100" height="44" rx="8" fill="#dcefed"/><rect x="10" y="108" width="80" height="26" rx="8" fill="#eef2f2"/></svg>');
var MA = 'VGB2612D0123';
var X = { ma: MA, ten: 'Chị Khách Thử', khoa: '', ly_do_ds: LD, ly_do: 'Khach dat nham ngay', can_cu: 'Shop ơi huỷ đơn giúp mình, mình đặt nhầm ngày rồi', trung: [],
  viec: ['Khoá link thanh toán và mã QR để khách không trả nhầm.', 'Trả bánh của đơn về Kiểm bánh để bán cho khách khác.', 'Huỷ vận đơn, gỡ khỏi chuyến giao.', 'Báo Bếp trên Zalo: đơn đã vào yêu cầu sản xuất nay huỷ.'],
  da_nhan: 1589000, khac: '', tong_tra: 1589000, tin: { chan: '', chu: 'The Vagabond xin thông báo đơn hàng ' + MA + ' của Chị đã được huỷ.\nThe Vagabond đã nhận 1.589.000 đ cho đơn hàng này. Để làm thủ tục hoàn tiền, vui lòng cung cấp tên ngân hàng, số tài khoản và tên chủ tài khoản.\nTrân trọng cảm ơn Chị.' } };
var HOAN = { duoc: 1, ma_don: MA, ma_hien_thi: MA, ten_khach: 'Chị Khách Thử', sdt: '0900000123', tong_don: 1589000, da_nhan: 1589000, muc_hoan: 1589000, trang_thai: 'Cho hoan', noi_dung_ck: 'HOAN ' + MA, ly_do_chon: LD,
  goi_y_bang_chung: 'Chụp hình khung chat với khách, khung chat bếp không làm kịp,...', dien: { ly_do: 'Khach dat nham ngay', so_tk: '0123456789012', ngan_hang: 'VCB - Ngân hàng Ngoại thương', ten_tk: 'KHACH THU', luc: '2026-12-28 14:32', co_chat: 1 } };
function dl(x, sua) {
  var d = Object.assign(sao(GOC.du_lieu), sao(SUA));
  var ds = d['vagabond.hop_thu_don.mo_tao_don'].message.da_len;
  ds.forEach(function (y) { y.xem.huy_duoc = 1; y.xem.sua_duoc = 1; });
  d['vagabond.sua_don.mo_sua_don'].message.sua.trong_erp = 1;
  if (sua) sua(ds.filter(function (y) { return y.ma_don === MA; })[0].xem);
  d['vagabond.huy_don.xem'] = { message: Object.assign({}, X, x || {}) };
  d['vagabond.don_huy.xem_hoan'] = { message: HOAN };
  d['vagabond.huy_don.bang_chung_chat'] = { message: { ma: 'F1', ten: 'khung-chat-' + MA + '.png', url: ANH } };
  return d;
}
function HUY(x) { x.huy_duoc = 0; x.sua_duoc = 0; x.cho_hoan = 1; x.tien = { ma: 'da_huy', chu: 'Đã huỷ', mau: 'xa' }; }
async function dong(t) { await GOC_TD.mo(t); await t.waitForSelector('[data-xemdon]'); await t.click('[data-xemdon]'); await t.waitForTimeout(300); }
async function bang(t) { await dong(t); await t.waitForSelector('[data-huydon]'); await t.click('[data-huydon]'); await t.waitForSelector('[data-hdthan] [data-hd]'); await t.waitForTimeout(400); }
function giua(t, sel) { return t.evaluate(function (s) { var b = document.querySelector(s); if (b) b.scrollIntoView({ block: 'center' }); }, sel).then(function () { return t.waitForTimeout(300); }); }
module.exports = [
  { ten: 'nut-huy-don', cho: '.gwrap', du_lieu: dl(), mo: async function (t) { await dong(t); await giua(t, '[data-huydon]'); } },
  { ten: 'bang-huy-tren', cho: '.gwrap', du_lieu: dl(), mo: bang },
  { ten: 'bang-huy-duoi', cho: '.gwrap', du_lieu: dl(), mo: async function (t) { await bang(t); await giua(t, '[data-hd="ok"]'); } },
  { ten: 'bang-huy-trung', cho: '.gwrap', du_lieu: dl({ da_nhan: 0, tong_tra: 0, ly_do: 'Trung don', can_cu: '', trung: ['VGB2612D0124'], viec: X.viec.slice(0, 2) }), mo: bang },
  { ten: 'bang-huy-khoa', cho: '.gwrap', du_lieu: dl({ khoa: 'Bánh đang trên đường giao. Gọi nhân viên giao hàng hoặc tài xế quay về, ghi Không giao được ở Vận đơn, rồi huỷ đơn.' }), mo: bang },
  { ten: 'don-cho-hoan', cho: '.gwrap', du_lieu: dl({}, HUY), mo: async function (t) {
    await GOC_TD.mo(t); await t.waitForSelector('[data-xemdon]'); await giua(t, '[data-xemdon]'); } },
  { ten: 'form-hoan-dien-san', cho: '.gwrap', du_lieu: dl({}, HUY), mo: async function (t) {
    await GOC_TD.mo(t); await t.waitForSelector('[data-xemdon]'); await t.click('[data-hoandon]'); await t.waitForSelector('[data-dhok]'); await giua(t, '#dhSTK'); } },
  { ten: 'form-hoan-hai-cach', cho: '.gwrap', du_lieu: Object.assign(dl({}, HUY), { 'vagabond.don_huy.xem_hoan': { message: Object.assign({}, HOAN, { da_nhan: 1489000, muc_hoan: 1489000, tra_khac: 100000, khac_con: 100000, tra_khac_chu: 'Tiền mặt 100.000 đ' }) } }), mo: async function (t) {
    await GOC_TD.mo(t); await t.waitForSelector('[data-xemdon]'); await t.click('[data-hoandon]'); await t.waitForSelector('[data-dhkx]'); await t.waitForTimeout(300); } },
  { ten: 'the-sua-nut-huy', cho: '.gwrap', du_lieu: dl(), mo: async function (t) { await dong(t); await t.click('[data-suadon]'); await t.waitForSelector('.hk-suaw'); await t.waitForTimeout(500); } }
];
