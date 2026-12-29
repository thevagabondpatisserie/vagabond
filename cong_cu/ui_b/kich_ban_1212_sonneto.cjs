/* v1212 tin Facebook, Instagram của Sonneto trong Madeleine: danh sách, khung chat, Việc khác, mục Kết nối kênh. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1212_sonneto.cjs --che-do bat --khung 390x844,1366x768 --ra /tmp/anh1212 */
'use strict';
var chat = require('./kich_ban_729_hop_thu.cjs')[0];
function chep(x) { return JSON.parse(JSON.stringify(x)); }
var P = 'vagabond.hop_thu_khach.', DU = chep(chat.du_lieu), ds = DU[P + 'danh_sach'].message;
var MOI = [{ ma: 'facebook_so', ten: 'Facebook Sonneto', nhan: 1 }, { ma: 'instagram_so', ten: 'Instagram Sonneto', nhan: 1 }];
Object.assign(ds.ds[0], { kenh: 'instagram_so', co_du_thao: 0 }); ds.ds[4].kenh = 'facebook_so';
ds.kenh.splice(2, 0, MOI[0], MOI[1]); ds.dem_kenh.facebook_so = 3; ds.dem_kenh.instagram_so = 5;
var mo = DU[P + 'mo'].message; Object.assign(mo.ht, { kenh: 'instagram_so', ten_kenh: 'Instagram Sonneto' }); mo.du_thao = [];
mo.danh_gia = { duoc: 1, goi_y: 0, cua_hang: [] };
mo.tin.forEach(function (x, i) { x.noi_dung = ['Bên mình còn bánh sinh nhật nhỏ không ạ?', 'Dạ còn ạ, mình cần cho mấy người dùng ạ?', 'Mình cần cho 4 người, chiều mai lấy.'][i]; });
DU[P + 'cai_dat'].message.ket_noi = { sua: 1, bat: 1, khoa: { meta_verify_token: 1, meta_app_secret: 1 }, pancake: [], so_dang_ky: 0,
  kenh: [['facebook', 'Facebook', 'fb', 1], ['instagram', 'Instagram', 'ig', 1], ['facebook_so', 'Facebook Sonneto', 'fbso', 0], ['instagram_so', 'Instagram Sonneto', 'igso', 0], ['zalo', 'Zalo', 'zl', 1]]
    .map(function (k) { return { ma: k[0], ten: k[1], o_nhan: k[2] + '_nhan', o_gui: k[2] + '_gui', nhan: k[3], gui: k[3] }; }) };
DU[P + 'dang_ky_trang'] = { message: { ok: 1, trang: 'Trang Mẫu', ig: 'trang_mau' } };
function canh(ten, lam) { return { ten: ten, cho: '.gwrap', du_lieu: DU, mo: lam }; }
async function chatMo(t) { await chat.mo(t); if (!(await t.$('[data-htksoan]'))) await t.click('.hk-d'); await t.waitForSelector('[data-htksoan][placeholder="Trả lời từ Trang Sonneto"]'); await t.waitForTimeout(500); }
async function cai(t) { await chat.mo(t); await t.click('#vgbAct'); await t.waitForSelector('[data-dktrang="sonneto"]', { timeout: 10000, state: 'attached' }); }
module.exports = [
  canh('danh-sach', async function (t) { await chat.mo(t); }),
  canh('khung-chat', chatMo),
  canh('ket-noi-cong-tac', async function (t) { await cai(t); await t.locator('[data-kn="fbso_nhan"], [data-kn="fbso_gui"]').first().evaluate(function (e) { e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400); }),
  canh('ket-noi-dang-ky', async function (t) { await cai(t); await t.locator('[data-dktrang="sonneto"]').evaluate(function (e) { e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400); }),
  canh('ket-noi-xong', async function (t) { await cai(t); await t.locator('[data-dktrang="sonneto"]').evaluate(function (e) { e.scrollIntoView({ block: 'center' }); }); await t.click('[data-dktrang="sonneto"]'); await t.waitForFunction(function () { return document.querySelector('[data-sotrang]').innerText.indexOf('Đã đăng ký') >= 0; }); await t.waitForTimeout(300); })
];
