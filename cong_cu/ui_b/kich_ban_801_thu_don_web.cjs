/* v801 Thu tiền đơn web (quầy thu hộ cho Sales): chụp màn bằng ĐÚNG app_bep.js với máy chủ giả.
 * Dữ liệu bịa (tên, số điện thoại, món, tiền), không lấy từ site thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_801_thu_don_web.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh801
 */
'use strict';
function don(ma, pc, tt, ten, mon, tong, them) {
  var nhan = { chua_thu: 'Chưa thu', thieu: 'Còn thiếu', quay_da_thu: 'Quầy đã thu', da_tra_online: 'Đã trả online', da_huy: 'Đã huỷ' };
  return Object.assign({ ma: ma, pc: pc, tt: tt, tt_chu: nhan[tt], luc: '2026-11-20 09:10', nhan: '2026-11-20 15:00', ten: ten,
    sdt: '0900000123', nguoi_nhan: '', tu_lay: 1, noi: '9TCV', mon: mon, tong: tong, phi_sau: 0, giam: 50000, da_online: 0,
    cach_chon: 'Thẻ ATM nội địa', con: tt === 'chua_thu' ? tong : 0, quay: '', pt: '', so: 0, thu_luc: '', ma_the: '' }, them || {});
}
var M_KC = { ten: 'Bánh khúc cây hạt dẻ', sl: 1, anh: '' };
var M_PAN = { ten: 'Classic Panettone 680gr', sl: 2, anh: '' };
var M_TART = { ten: 'Tart chanh dây', sl: 1, anh: '' };
var DS = [
  don('DW-2611-00101', '55101', 'chua_thu', 'Chị Thu Hà', [M_KC], 1020000),
  don('DW-2611-00102', '55102', 'quay_da_thu', 'Anh Quốc Bảo', [M_PAN], 1527000, { quay: 'TCV', pt: 'Tiền mặt', so: 1527000, thu_luc: '2026-11-20 09:25' }),
  don('DW-2611-00103', '55103', 'da_tra_online', 'Chị Mai Phương', [M_TART], 400000, { da_online: 400000, cach_chon: 'Thẻ quốc tế' }),
  don('DW-2611-00104', '55104', 'quay_da_thu', 'Anh Đức Minh', [M_TART, M_KC], 1370000, { quay: 'TCV', pt: 'Thẻ - ShinhanBank', so: 1370000, thu_luc: '2026-11-20 09:40', ma_the: '123456' }),
  don('DW-2611-00105', '', 'da_huy', 'Chị Ngọc Lan', [M_KC], 1020000)
];
var DANH_SACH = { message: { ds: DS, diem: 'TCV', cac_diem: [{ ma: 'TCV', ten: '9TCV' }, { ma: 'NVHTN', ten: 'NVHTN' }], khoang: 'dat1', ca_mo: 1,
  pt: [{ ten: 'Tiền mặt', can_ma: 0, nhan: 'Tiền mặt', vd: '', lg: '' }, { ten: 'Thẻ - ShinhanBank', can_ma: 1, nhan: '', vd: '', lg: '' }] } };
var DU_LIEU = { 'vagabond.thu_ho_quay.danh_sach': DANH_SACH, 'vagabond.thu_ho_quay.thu': { message: { ok: 1 } } };

async function moMan(t) {
  /* Từ v1010 màn này là thẻ Thu tại quầy trong ô Đơn giao của quầy. */
  await t.fill('.vgbtim', 'thu tại quầy');
  await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function () {
    var h = Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf('Đơn giao của quầy') >= 0; })[0];
    h.click();
  });
  await t.click('text="Thu tại quầy"');
  await t.waitForSelector('[data-tdwthu]', { timeout: 10000 });
  await t.waitForTimeout(500);
}

/* v1298 nút Khách đã lấy: trả đủ (nút đậm), còn nợ (nút viền), đã lấy (ghi giờ). */
var DU_LAY = JSON.parse(JSON.stringify(DU_LIEU)), DL = DU_LAY['vagabond.thu_ho_quay.danh_sach'].message;
DL.ds = [DL.ds[0], DL.ds[2], DL.ds[1]];
DL.ds[0].lay = { vd: 'V1', da: 0, toi: 1 }; DL.ds[1].lay = { vd: 'V2', da: 0, toi: 1 }; DL.ds[2].lay = { vd: 'V3', da: 1, luc: '2026-11-20 10:05' };
DU_LAY['vagabond.van_don.dau_chong_nham'] = { message: { mon: [M_TART], loi_chuc: '', gc: null, dau_hop: 'x' } };
async function moLay(t, bam) {
  await moMan(t);
  await t.evaluate(function () { document.querySelector('[data-tdw]').scrollIntoView(); });
  if (bam) { await t.click('[data-tdwlay="' + bam + '"]'); await t.waitForSelector('.sh'); }
  await t.waitForTimeout(500);
}

module.exports = [
  { ten: 'thu-don-web', cho: '.gwrap', du_lieu: DU_LIEU, mo: moMan },
  { ten: 'thu-don-web-cuon', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moMan(t); await t.evaluate(function () { var s = document.querySelectorAll('[data-tdw]'); if (s.length > 2) s[2].scrollIntoView(); }); await t.waitForTimeout(300); } },
  { ten: 'thu-don-web-thu', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moMan(t); await t.click('[data-tdwthu]'); await t.waitForSelector('.sh'); await t.waitForTimeout(400); } },
  { ten: 'thu-don-web-quet-the', cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moMan(t); await t.click('[data-tdwthu]'); await t.waitForSelector('[data-tdwpt]'); var c = await t.$$('[data-tdwpt]'); if (c[1]) await c[1].click(); await t.waitForTimeout(400); } },
  { ten: 'khach-da-lay', cho: '.gwrap', du_lieu: DU_LAY, mo: function (t) { return moLay(t); } },
  { ten: 'khach-da-lay-doi-chieu', cho: '.gwrap', du_lieu: DU_LAY, mo: function (t) { return moLay(t, 'DW-2611-00103'); } },
  { ten: 'khach-da-lay-con-no', cho: '.gwrap', du_lieu: DU_LAY, mo: function (t) { return moLay(t, 'DW-2611-00101'); } }
];
