/* Tách riêng từng ly cùng món (quầy bar báo 31/12/2026): màn Tính tiền và màn Sửa hoá đơn.
 * ĐÚNG app_bep.js, máy chủ giả, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_tach_ly.cjs --che-do bat --khung 390x844 --ra /tmp/anhtach
 */
'use strict';
var goc = require('./kich_ban_1272_phieu_mon.cjs');
var MON = { message: [{ name: 'NUTR90002', item_name: 'Trà sữa mẫu', image: '', standard_rate: 65000, item_group: 'Trà' }, { name: 'BAWC90001', item_name: 'Bánh mẫu dâu', image: '', standard_rate: 90000, item_group: 'Entremet' }] };
var TC = { message: { tc: [{ nhom: 'Đường', lua_chon: ['100% đường', '70% đường', '50% đường', 'Không đường'], mac_dinh: '100% đường' }, { nhom: 'Đá', lua_chon: ['Đá bình thường', 'Ít đá', 'Không đá'], mac_dinh: 'Đá bình thường' }], mon: {} } };
function man(ten, sau) {
  var m = Object.assign({}, goc[0], { ten: ten });
  m.du_lieu = Object.assign({}, goc[0].du_lieu, { 'frappe.client.get_list': MON, 'vagabond.ban_hang.pos_ds_tuy_chon': TC });
  m.mo = async function (t) {
    await t.click('.gt[data-nhom="TN"]'); await t.waitForSelector('[data-go="POS"]'); await t.click('[data-go="POS"]'); await t.waitForTimeout(500);
    if (!(await t.$('#posSdt'))) await t.click('text=Trần Cao Vân');
    await t.waitForSelector('#posThem', { timeout: 8000 });
    await sau(t); await t.waitForTimeout(500);
  };
  m.kiem = async function (t) {
    return t.evaluate(function () {
      var loi = [];
      if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
      document.querySelectorAll('[data-tach],[data-stc],[data-sgc]').forEach(function (o) { var r = o.getBoundingClientRect(); if (r.height && r.height < 43.5) loi.push(o.textContent + ' cao ' + r.height); });
      return loi;
    });
  };
  return m;
}
async function haiLy(t) {
  await t.click('#posThem'); await t.waitForSelector('.sh .shi');
  await t.click('.sh .shi:has-text("Trà sữa mẫu")'); await t.waitForTimeout(150); await t.click('.sh .shi:has-text("Trà sữa mẫu")'); await t.waitForTimeout(150);
  await t.click('.sh .x'); await t.waitForSelector('[data-tach]');
  await t.$eval('#posThem', function (o) { o.scrollIntoView({ block: 'center' }); });
}
async function chon(t) { await t.waitForSelector('#tcXong'); await t.click('[data-tc="50% đường"]'); }
async function suaBill(t) { await t.click('[data-tam="HD-MAU-1"]'); await t.waitForSelector('#pbSua'); await t.click('#pbSua'); await t.waitForSelector('[data-tach]'); }
module.exports = [
  man('tach-1-hai-ly', haiLy),
  man('tach-2-chon', async function (t) { await haiLy(t); await t.click('[data-tach]'); await chon(t); }),
  man('tach-3-xong', async function (t) { await haiLy(t); await t.click('[data-tach]'); await chon(t); await t.click('#tcXong'); await t.waitForTimeout(300); await t.$eval('#posThem', function (o) { o.scrollIntoView({ block: 'center' }); }); }),
  man('tach-4-sua-bill', suaBill),
  man('tach-5-sua-bill-xong', async function (t) { await suaBill(t); await t.click('[data-tach="2"]'); await chon(t); await t.click('#tcXong'); })
];
