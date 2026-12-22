/* v964: chọn nguồn tin Pancake, công tắc mọi đơn thành đơn đặt trước ERP, chip YCSX. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_964_pancake.cjs --che-do bat --khung 390x844 --ra /tmp/anh964
 */
'use strict';
var K745 = require('./kich_ban_745_so_don.cjs'), K751 = require('./kich_ban_751_tao_don.cjs');
var goc = K745.filter(function (m) { return m.ten === 'so-don'; })[0];
var DL = JSON.parse(JSON.stringify(goc.du_lieu)), kq = DL['vagabond.so_don.danh_sach'].message;
kq.don_ve_erp = 1;
var YC = ['du', 'chua', 'doi', '', 'chua', '', '', 'mot_phan', ''];
kq.rows.forEach(function (r, i) {
  r.ycsx = YC[i]; r.erp_loi = ''; if (YC[i]) { r.so = 'SAL-ORD-2026-0' + (4100 + i); r.ycsx_phieu = YC[i] === 'chua' ? [] : ['MAT-MR-2026-00812']; }
});
kq.rows[4].erp_loi = 'Món chưa có mã trong ERP: 2 (Tart chanh dây). Sửa mã sản phẩm trên Pancake hoặc nhờ tạo mã.'; kq.rows[4].ycsx = ''; kq.rows[4].so = '';
var DU = K751.filter(function (m) { return m.ten === 'cai-dat-nhap'; })[0];
var DC = JSON.parse(JSON.stringify(DU.du_lieu)), kn = DC['vagabond.hop_thu_khach.cai_dat'].message.ket_noi;
kn.don_ve_erp = 1; kn.khoa = { meta_verify_token: 1, meta_app_secret: 1 };
kn.kenh = [['facebook', 'Facebook', 'fb', 1, 1], ['instagram', 'Instagram', 'ig', 1, 0], ['zalo', 'Zalo', 'zl', 1, 1], ['whatsapp', 'WhatsApp', 'wa', 0, 0]].map(function (x) {
  return { ma: x[0], ten: x[1], o_nhan: x[2] + '_nhan', o_gui: x[2] + '_gui', nhan: x[3], gui: x[4] }; });
kn.pancake = [{ kenh: 'facebook', ten: 'Facebook', o_nguon: 'fb_nguon', o_trang: 'pc_fb_trang', o_ma: 'pc_fb_ma', nguon: 'Pancake', trang: '100000000000001', co_ma: 1, tt: { luc: '2026-11-20 09:29:10', ok: 1 } },
  { kenh: 'instagram', ten: 'Instagram', o_nguon: 'ig_nguon', o_trang: 'pc_ig_trang', o_ma: 'pc_ig_ma', nguon: 'Meta', trang: '', co_ma: 0, tt: {} }];
function toi(sel) { return async function (t) {
  await DU.mo(t);
  await t.waitForSelector(sel);
  await t.evaluate(function (s) { document.querySelector(s).scrollIntoView({ block: 'start' }); window.scrollBy(0, -140); }, sel);
  await t.waitForTimeout(500);
}; }
async function moDon(t, i) { await goc.mo(t); await t.evaluate(function (k) { document.querySelectorAll('[data-sddthe]')[k].click(); }, i); await t.waitForSelector('.sh'); await t.waitForTimeout(400);
  await t.evaluate(function () { var b = document.querySelector('.sh .shb'); b.scrollTop = b.scrollHeight; }); await t.waitForTimeout(300); }
module.exports = [
  { ten: 'ket-noi-tren', cho: '.gwrap', du_lieu: DC, mo: toi('[data-kn="bat"]') },
  { ten: 'ket-noi-pancake', cho: '.gwrap', du_lieu: DC, mo: toi('[data-knnguon="fb_nguon"]') },
  { ten: 'so-don-ycsx', cho: '.gwrap', du_lieu: DL, mo: goc.mo },
  { ten: 'so-don-the', cho: '.gwrap', du_lieu: DL, mo: async function (t) { await goc.mo(t); await t.evaluate(function () { document.querySelector('[data-sddthe]').scrollIntoView(); }); await t.waitForTimeout(300); } },
  { ten: 'chi-tiet-doi', cho: '.gwrap', du_lieu: DL, mo: function (t) { return moDon(t, 1); } }
];
