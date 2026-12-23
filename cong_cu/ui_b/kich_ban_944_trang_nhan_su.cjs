/* v944: màn Trang nhân sự (Kế toán) và hai màn nhân viên tự sửa sau khi hồ sơ đã duyệt. Dữ liệu bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --khung 390x844 --che-do bat --kich-ban cong_cu/ui_b/kich_ban_944_trang_nhan_su.cjs
 */
'use strict';

var ns = require('./kich_ban_nhan_su.cjs');
function mau(ten) { return ns.filter(function (m) { return m.ten === ten; })[0]; }
var goc = mau('bang-cong'), goc2 = mau('ho-so-nguoi-moi');
var KQ = { link: 'https://hr.thevagabondpatisserie.com',
  ds: [{ ma: 'D1', email: 'nhansu@example.com', ten: 'Người Xem Mẫu', hoat_dong: 1, lan_cuoi: '2026-12-21 16:40' }, { ma: 'D2', email: 'cu@example.com', ten: 'Người Xem Cũ', hoat_dong: 0, lan_cuoi: '' }],
  cho: [{ ma: 'LS1', ho_ten: 'Phan Gia Huy', bo_phan: 'Giao hàng', luc: '2026-12-21 20:15', ngan_hang: 'Ngân hàng Mẫu', so_tai_khoan: '9990000944', chu_tai_khoan: 'PHAN GIA HUY', cu: 'Ngân hàng Cũ · 9990000100', luu_y: 'Tên chủ tài khoản khác họ tên trên hồ sơ. Hỏi lại trước khi xác nhận.' }],
  thieu: [{ ho_ten: 'Trần Mẫu Ngọc', bo_phan: 'Phục vụ', thieu: ['email', 'tài khoản nhận lương'] }, { ho_ten: 'Lê Mẫu Nam', bo_phan: 'Bếp Pastry', thieu: ['lương'] }],
  nguoi: [{ ma: 'H0', ho_ten: 'Giám Đốc Mẫu', bo_phan: 'Giám đốc', hien: 0 }, { ma: 'H1', ho_ten: 'Lê Mẫu Nam', bo_phan: 'Bếp Pastry', hien: 1 }, { ma: 'H2', ho_ten: 'Phan Gia Huy', bo_phan: 'Giao hàng', hien: 1 }, { ma: 'H3', ho_ten: 'Trần Mẫu Ngọc', bo_phan: 'Phục vụ', hien: 1 }] };
var THANG = { che_do: 'thang', thang: '2026-12', hom_nay: '2026-12-22', ke_toan: 1, ky: { khoa: 0 }, nguoi: [] };
var PNS = { thang: '2026-12', ky: { khoa: 0, ban: 0 }, ngay_khoa_ky: 2, co_email: 1, ke_toan: 1, luot: [], gui_luong_tu: '2026-12' };
var HS = JSON.parse(JSON.stringify(goc2.du_lieu['vagabond.ho_so_nhan_su.cua_toi'].message));
Object.assign(HS, { trang_thai: 'Đã duyệt', nhan: ['Đã duyệt', 'g'], da_dong_y: 1, thieu: [], xong: 5, quyen: { luu: 0, gui: 0, duyet: 0, tra_lai: 0 }, tu_sua: 1,
  tk_cho: { tt: 'Chờ Kế toán', moi: 'Ngân hàng Mẫu, số 9990000944', mau: 'y', ly_do: '' } });
HS.phan.forEach(function (p) { p.tt = 'xong'; p.thieu = []; p.sua = 0; });
Object.assign(HS.ho_so, { ngan_hang: 'Ngân hàng Cũ', so_tai_khoan: '9990000100', chu_tai_khoan: 'PHAN GIA HUY' });
function trang(muc) {
  return { ten: 'tns-' + muc, cho: '.gwrap', du_lieu: Object.assign({}, goc.du_lieu, { 'vagabond.trang_doi_tac_ns.quan_ly': { message: KQ }, 'vagabond.cham_cong.bang_cong': { message: THANG },
    'vagabond.luong_ky.tinh_trang': { message: PNS } }), mo: async function (t) {
    await goc.mo(t);
    await t.click('[data-bcpnstrang]');
    await t.waitForSelector('[data-tnsmuc]');
    await t.click('[data-tnsmuc="' + muc + '"]');
    await t.waitForTimeout(300);
  } };
}
function hoSo(ten, nut) {
  return { ten: ten, cho: '.gwrap', du_lieu: Object.assign({}, goc2.du_lieu, { 'vagabond.ho_so_nhan_su.cua_toi': { message: HS } }), mo: async function (t) {
    await goc2.mo(t);
    await t.waitForSelector('[data-hstusua]');
    if (nut) { await t.click(nut); await t.waitForSelector('[data-hstsluu]'); }
    await t.waitForTimeout(300);
  } };
}
module.exports = ['cho', 'thieu', 'nguoi', 'ai'].map(trang).concat([hoSo('hs-da-duyet'), hoSo('hs-tu-sua', '[data-hstusua]'), hoSo('hs-doi-tk', '[data-hsdoitk]')]);
