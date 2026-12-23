/* v979: tên, ảnh, giới tính, ngày sinh khách từ Pancake; kênh TikTok; mục Kết nối kênh có TikTok. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_979_ho_so_tiktok.cjs --che-do bat --khung 390x844 --ra /tmp/anh979
 */
'use strict';
var K = require('./kich_ban_729_hop_thu.cjs'), K964 = require('./kich_ban_964_pancake.cjs');
function lay(ds, ten) { return ds.filter(function (m) { return m.ten === ten; })[0]; }
function chep(x) { return JSON.parse(JSON.stringify(x)); }
/* Ảnh khách giả: ô màu vẽ bằng SVG. Dòng thứ hai mang địa chỉ hỏng để thấy chữ viết tắt thay ảnh. */
function anh(mau) { return 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 46 46"><rect width="46" height="46" fill="' + mau + '"/><circle cx="23" cy="18" r="8" fill="#fff"/><rect x="9" y="29" width="28" height="17" rx="8" fill="#fff"/></svg>'); }
var goc = lay(K, 'danh-sach') || K[0], DU = chep(goc.du_lieu), ds = DU['vagabond.hop_thu_khach.danh_sach'].message;
ds.kenh.splice(2, 0, { ma: 'tiktok', ten: 'TikTok', nhan: 1 }); ds.dem_kenh.tiktok = 4;
ds.ds[0].anh_dai_dien = anh('#8aa39b'); ds.ds[1].anh_dai_dien = 'data:image/png;base64,hong';
Object.assign(ds.ds[2], { kenh: 'tiktok', ten_hien: 'bé Mây thích bánh', tin_cuoi: 'Tiệm có bánh kem 2 tầng không ạ', con: 'Còn 47 giờ', anh_dai_dien: anh('#c98f6b') });
var tt = DU['vagabond.hop_thu_khach.thong_tin'].message;
Object.assign(tt.ht, { gioi_tinh_kenh: 'Nữ', ngay_sinh_kenh: '05/03', anh_dai_dien: anh('#8aa39b') });
Object.assign(tt.kenh[0], { gioi_tinh_kenh: 'Nữ', ngay_sinh_kenh: '05/03' });
Object.assign(tt.kenh[1], { kenh: 'tiktok', ten_kenh: 'TikTok', ten_kenh_khach: 'hà.thu.88' });
var CHUA = chep(DU), tc = CHUA['vagabond.hop_thu_khach.thong_tin'].message;
tc.khach = null; tc.crm = {}; tc.ht.khach = ''; tc.ht.sdt = ''; tc.ht.ten_hien = 'Thu Hà Nguyễn'; tc.kenh = [tc.kenh[0]];
var KN = lay(K964, 'ket-noi-pancake'), DK = chep(KN.du_lieu), kn = DK['vagabond.hop_thu_khach.cai_dat'].message.ket_noi;
kn.kenh.splice(2, 0, { ma: 'tiktok', ten: 'TikTok', o_nhan: 'tt_nhan', o_gui: 'tt_gui', nhan: 1, gui: 0 });
kn.pancake.push({ kenh: 'tiktok', ten: 'TikTok', o_nguon: '', o_trang: 'pc_tt_trang', o_ma: 'pc_tt_ma', nguon: 'Pancake', trang: 'ttm_-0001giaGIAgia', co_ma: 1, tt: { luc: '2026-11-20 09:29:10', ok: 1 } });
var ttMo = lay(K, 'thong-tin').mo;
async function cuoi(t, sel) { await t.evaluate(function (s) { var e = document.querySelector(s); if (e) { e.scrollIntoView({ block: 'center' }); } }, sel); await t.waitForTimeout(400); }
module.exports = [
  { ten: 'danh-sach', cho: goc.cho, du_lieu: DU, mo: goc.mo },
  { ten: 'thong-tin-chua-noi', cho: goc.cho, du_lieu: CHUA, mo: async function (t) { await lay(K, 'hoi-thoai').mo(t); await t.click('#vgbAct'); await t.waitForSelector('.hk-hs'); await t.waitForTimeout(500); } },
  { ten: 'thong-tin-da-noi', cho: goc.cho, du_lieu: DU, mo: async function (t) { await ttMo(t); await cuoi(t, '[data-kenhht]'); } },
  { ten: 'ket-noi-tiktok', cho: KN.cho, du_lieu: DK, mo: async function (t) { await KN.mo(t); await cuoi(t, '[data-kntrang="pc_tt_trang"]'); } },
  { ten: 'ket-noi-kenh', cho: KN.cho, du_lieu: DK, mo: async function (t) { await KN.mo(t); await cuoi(t, '[data-kn="tt_nhan"]'); } }
];
