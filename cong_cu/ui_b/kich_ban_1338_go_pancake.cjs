/* v1347: các màn đã bỏ phần Pancake: Kết nối kênh, Đề xuất món đã có mã, Danh mục sản phẩm. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1338_go_pancake.cjs --che-do bat --khung 390x844 --ra /tmp/anh1338
 */
'use strict';
function lay(tep, ten) { return require(tep).filter(function (m) { return m.ten === ten; })[0]; }
var KN = lay('./kich_ban_964_pancake.cjs', 'ket-noi-tren'), DXM = lay('./kich_ban_1293_mon_nhieu_size.cjs', 'v1293-9-da-co-ma');
async function moMan(t, tu, ma) {
  await t.fill('.vgbtim', tu); await t.waitForSelector('#vgbKQ [data-go="' + ma + '"]'); await t.click('#vgbKQ [data-go="' + ma + '"]');
  await t.waitForSelector('#vgbBack'); await t.waitForTimeout(700);
}
async function toi(t, q) { await t.evaluate(function (s) { var e = document.querySelector(s); if (e) { e.scrollIntoView({ block: 'center' }); } }, q); await t.waitForTimeout(400); }
/* Chữ Pancake chỉ còn ở phần nguồn tin của Kết nối kênh. */
async function khongPancake(t) { return (await t.evaluate(function () { return document.querySelector('#vgb').innerText; })).indexOf('Pancake') >= 0 ? ['còn chữ Pancake trên màn'] : []; }
var DM = { 'vagabond.danh_muc.cai_dat': { message: { nhom: ['Bánh Ổ', 'Bánh lạnh'], loai: [{ k: 'thanh_pham', ten: 'Thành phẩm', mua: 0, ban: 1, ton: 1 }], bep: [], dvt: ['Cái'], tao_duoc: 1, ly_do: [] } },
  'vagabond.danh_muc.gan_day': { message: { con_nua: 1, mon: [
    { name: 'BAWC99901', item_name: 'Bánh Ổ Dâu Mẫu size 16cm', item_group: 'Bánh Ổ', standard_rate: 620000, ban_duoc: 1, web: 'Đang hiện', image: '' },
    { name: 'BAWC99902', item_name: 'Bánh Ổ Xoài Mẫu size 18cm', item_group: 'Bánh Ổ', standard_rate: 750000, ban_duoc: 1, web: '', image: '' },
    { name: 'BAWC99903', item_name: 'Bánh Ổ Chờ Giá', item_group: 'Bánh Ổ', standard_rate: 0, ban_duoc: 1, web: '', image: '' }] } } };
/* Ô và màn Đơn hàng Madeleine: tên dài hơn tên cũ nên đo chữ có bị cắt không. */
var DH = require('./kich_ban_1142_xac_nhan_giao.cjs')[0];
async function tenDu(t) {
  return t.evaluate(function () {
    var ra = [], co = 0;
    document.querySelectorAll('#vgb *').forEach(function (e) {
      if (e.children.length || e.textContent.trim() !== 'Đơn hàng Madeleine' || !e.getClientRects().length) return;
      co++; if (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') ra.push('tên bị cắt ở ' + e.className);
    });
    if (!co) ra.push('không thấy tên Đơn hàng Madeleine');
    if (document.documentElement.scrollWidth > innerWidth) ra.push('tràn ngang');
    return ra;
  });
}
module.exports = [
  { ten: 'dh-phan-he', cho: '.gwrap', du_lieu: DH.du_lieu, mo: async function (t) { await t.click('text=Đơn hàng và Sales'); await t.waitForSelector('[data-go="QLDT"]'); await toi(t, '[data-go="QLDT"]'); }, kiem: tenDu },
  { ten: 'dh-tim', cho: '.gwrap', du_lieu: DH.du_lieu, mo: async function (t) { await t.fill('.vgbtim', 'madeleine'); await t.waitForSelector('#vgbKQ [data-go="QLDT"]'); await t.waitForTimeout(400); }, kiem: tenDu },
  { ten: 'dh-man', cho: '.gwrap', du_lieu: DH.du_lieu, mo: DH.mo, kiem: tenDu },
  { ten: 'ket-noi-tren', cho: KN.cho, du_lieu: KN.du_lieu, mo: KN.mo },
  { ten: 'ket-noi-cuoi', cho: KN.cho, du_lieu: KN.du_lieu, mo: async function (t) { await KN.mo(t); await toi(t, '[data-luukn]'); } },
  { ten: 'de-xuat-mon', cho: DXM.cho, du_lieu: DXM.du_lieu, mo: async function (t) { await DXM.mo(t); await toi(t, '#dxmWebHet'); }, kiem: khongPancake },
  { ten: 'danh-muc', cho: '.gwrap', du_lieu: DM, mo: async function (t) { await moMan(t, 'mở mã hàng mới', 'CDSP'); await toi(t, '#dmTimMa'); await t.evaluate(function () { document.querySelector('#dmTimMa').scrollIntoView(); }); await t.waitForTimeout(300); }, kiem: khongPancake }
];
