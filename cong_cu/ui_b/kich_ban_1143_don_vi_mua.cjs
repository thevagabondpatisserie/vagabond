/* v1143: nhắc đơn vị mua ở Yêu cầu mua hàng và Gom yêu cầu mua. Chạy đúng app_bep.js với máy chủ giả, dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1143_don_vi_mua.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var CHAI = { dvt: 'Chai', he_so: 900 }, UOMS = [{ uom: 'ML', cf: 1 }, { uom: 'Chai', cf: 900 }];
function p(so, xin) { return { phieu: 'MAT-MR-2026-0910' + so, dong: 'd' + so, bo_phan: 'Bếp mẫu', xin: xin, ngay: '2026-11-21', kho: 'Kho mẫu quận 1' }; }
var GOM = { message: { so_phieu: 2, so_mon: 1, so_dong: 2, nhom: [{ ncc: 'NCC-MAU', ten_ncc: 'Công ty Dầu ăn Mẫu', so_mon: 1, so_phieu: 2, mon: [{ ma: 'NVLT90021', ten: 'Dầu bắp mẫu', dvt: 'ML', xin: 2703, mua: 2703, gia: 70, ton: 0, cho_ve: 0, thue: 8,
  ngay_can: '2026-11-21', hang: [], hang_chon: -1, phieu: [Object.assign(p(1, 3), { dung: 2700 }), p(2, 2700)], don_vi_nho: { dvt: 'Chai', he_so: 900, nen: 5400, phieu: [{ phieu: 'MAT-MR-2026-09101', so: 3, dvt: 'ML' }] } }] }] } };
async function gom(t) { await t.waitForTimeout(500); await t.click('.gt[data-nhom="TM"]'); await t.waitForSelector('[data-go="GOMMUA"]'); await t.click('[data-go="GOMMUA"]'); await t.waitForSelector('[data-gmdonvi]'); }
function mon(ma, ten, dvt, cf, qty) { return { item_code: ma, item_name: ten, image: '', stock_uom: 'ML', uom: dvt, cf: cf, uoms: UOMS, mua: CHAI, qty: qty, time: '08:00', note: '', ton: 0 }; }
/* Mở từ bản đang soạn dở lưu trên máy: đi đúng đường người dùng mở lại phiếu. */
async function xin(t) {
  await t.waitForTimeout(500);
  await t.evaluate(function (ds) {
    var k = 'vgbSoanDo:' + frappe.session.user + ':phieu_kho:Purchase';
    localStorage.setItem(k, JSON.stringify({ v: 1, loai: 'phieu_kho', man: 'scrStep3', ma: 'Purchase', luc: Date.now(),
      js: JSON.stringify({ s: { type: 'Purchase', schedule_date: '2026-11-21', set_warehouse: 'Kho mẫu quận 1', note: '', items: ds }, o: {} }) }));
  }, [mon('NVLT90021', 'Dầu bắp mẫu', 'ML', 1, 3), mon('NVLT90022', 'Dầu ô liu mẫu', 'Chai', 900, 2)]);
  await t.reload();
  await t.waitForSelector('[data-sdmo]');
  await t.click('[data-sdmo] .ht');
  await t.waitForSelector('[data-dvmdoi]');
}
function m(ten, mo) { return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.atelier.cua_toi': { message: { duoc_tao: 0 } }, 'vagabond.gom_mua.ds': GOM }, mo: async function (t) { await mo(t); await t.waitForTimeout(500); } }; }
module.exports = [
  m('1-xin-nhac', xin),
  m('2-xin-da-doi', async function (t) { await xin(t); await t.click('[data-dvmdoi]'); }),
  m('3-xin-hoi', async function (t) { await xin(t); await t.click('#s3next'); }),
  m('4-gom-nhac', gom),
  m('5-gom-da-tinh', async function (t) { await gom(t); await t.click('[data-gmdonvi]'); })
];
