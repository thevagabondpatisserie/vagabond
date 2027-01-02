/* v1349: bấm Vào ca sau khi app ngưng, câu báo giờ vào được tính đúng. Dữ liệu giả, ccBienNhan và khay báo thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1342_app_ngung.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var goc = require('./kich_ban_1252_gio_thang.cjs').filter(function (m) { return m.ten === '1-truoc-khi-vao'; })[0];
var dl = JSON.parse(JSON.stringify(goc.du_lieu));
Object.assign(dl['vagabond.cham_cong.cua_toi'].message, { chup_anh: 0, ps_thang: null, chan: '', dong_y: { anh: 0, vi_tri: 0, thiet_bi: 1 } });
dl['vagabond.cham_cong.cham'] = { message: { ok: 1, loai: 'Vào ca', luc: '05:06', cho_xac_nhan: 0, them: 'App ngưng 04:58 tới 05:04 nên giờ vào tính 05:00, không bị trễ.', gio_thang: '' } };
module.exports = [{ ten: 'vao-ca-sau-khi-app-ngung', cho: '.gwrap', du_lieu: dl, mo: async function (t) {
  await goc.mo(t); await t.click('[data-cccham]'); await t.waitForFunction(function () { return /không bị trễ/.test(document.body.innerText); }, null, { timeout: 15000 }); await t.waitForTimeout(400);
} }];
