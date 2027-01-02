/* Dải báo và thẻ Bàn cần trợ giúp ở quầy (v1370). Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_tro_giup_1369.cjs --che-do bat \
 *     --khung 390x844,1366x768 --ra /tmp/tro-giup --app <bản app_bep.js có window.__gmbThu(ds, tg, mo)>
 * Cách dựng bản có __gmbThu: xem kich_ban_gmb_cuon.cjs. */
'use strict';
var bill = { hoa_don: 'SI-GIA-1', bill: 'A5-0012', tam_tinh: 285000 };
var TG = [
  Object.assign({ ma: 'GNV-1', ban: 'A5', ly_do: 'Xin tính tiền', chi_tiet: 'Thu tại bàn, tiền mặt hoặc thẻ', phut: 7 }, bill),
  Object.assign({ ma: 'GNV-2', ban: 'A5', ly_do: 'Xin thêm nước lọc, đá', chi_tiet: '', phut: 2 }, bill),
  { ma: 'GNV-3', ban: 'S2', ly_do: 'Việc khác', chi_tiet: 'Xin ghế cho em bé', phut: 1 },
  { ma: 'GNV-4', ban: 'T12', ly_do: 'Xin thêm dao, nĩa, khăn giấy', chi_tiet: '', phut: 0 },
  { ma: 'GNV-5', ban: 'T12', ly_do: 'Gọi nhân viên tới bàn', chi_tiet: '', phut: 0 }];
var DS = [{ ma: 'GMB-GIA-1', ban: 'A3', phut: 2, so_mon: 2, tam_tinh: 145000, ghi_chu: '', ten_goi: '',
  mon: [{ ma: 'M1', ten: 'Croissant', sl: 1, nhom: 'Bánh', anh: '', tc: [] }, { ma: 'M2', ten: 'Cà phê Latte, Đá', sl: 1, nhom: 'Cà phê', anh: '', tc: ['50% đường'] }] }];
module.exports = [
  { ten: 'dai-tro-giup', mo: async function (t) { await t.evaluate(function (a) { window.__gmbThu(a[0], a[1], 0); }, [DS, TG]); await t.waitForSelector('[data-gmbchip]'); await t.waitForTimeout(300); } },
  { ten: 'the-tro-giup', mo: async function (t) { await t.evaluate(function (a) { window.__gmbThu(a[0], a[1], 1); }, [DS, TG]); await t.waitForSelector('#gmbSheet [data-gmbtg]'); await t.waitForTimeout(300); } }
];
