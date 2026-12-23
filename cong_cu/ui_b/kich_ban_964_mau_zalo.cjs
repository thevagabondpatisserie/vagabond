/* v964: máy chụp màn Mẫu tin Zalo (danh sách, một mẫu, gửi thử, soạn mẫu). Dữ liệu bịa cho việc chụp;
 * danh mục loại tin, loại ô đọc từ chính vagabond/mau_zalo.py.
 *
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --che-do bat --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_964_mau_zalo.cjs
 */
'use strict';
var cp = require('child_process'), path = require('path');
var DM = JSON.parse(cp.execFileSync('python3', ['-B', '-c', [
  'import json', 'from vagabond.khung.kiem_thu.nen import gia_lap', 'gia_lap()', 'from vagabond import mau_zalo as m',
  'print(json.dumps({"danh_muc": m._danh_muc(), "tt": [{"k": k, "ten": t} for k, t in m.TRANG_THAI]}))'].join('\n')],
{ cwd: path.resolve(__dirname, '..', '..'), encoding: 'utf8' }));
var TEN = {}; DM.tt.forEach(function (x) { TEN[x.k] = x.ten; });
function dong(ma, ten, tt, ngay, dung, ban) { return { ma: ma, ten: ten, tt: tt, trang_thai: TEN[tt], ngay: ngay, dung: dung || [], ban: ban || '' }; }
var DS = [dong('', 'Mời dự buổi thử bánh tháng 1', 'NHAP', '2026-12-22', [], 'MTZ-00002'), dong('100003', 'Báo bánh đã sẵn sàng tại tiệm', 'PENDING_REVIEW', '2026-12-21', [], 'MTZ-00001'),
  dong('100001', 'Cảm ơn mua hàng và cập nhật điểm', 'ENABLE', '2026-12-14', ['Cảm ơn khi khách nhận đơn, báo điểm']), dong('100002', 'Mời khách lâu chưa quay lại', 'REJECT', '2026-12-10', [], 'MTZ-00003'),
  dong('100004', 'Mã đăng nhập', 'ENABLE', '2026-11-02', ['Tin xác thực', 'Đăng nhập nhân viên'])];
var MAU = { ten_mau: 'Báo bánh đã sẵn sàng tại tiệm', loai_tin: '1', tieu_de: 'Bánh của bạn đã sẵn sàng', doan: ['Chào <ten_khach>, đơn <ma_don> đã sẵn sàng. Mời bạn ghé tiệm nhận bánh.'],
  bang: [{ nhan: 'Mã đơn', gia_tri: '<ma_don>' }, { nhan: 'Tổng tiền', gia_tri: '<tong_tien>' }], doan_cuoi: 'Cảm ơn bạn đã chọn The Vagabond.',
  nut: [{ loai: '1', chu: 'Xem đơn hàng', den: 'https://thevagabondpatisserie.com' }], ghi_chu: '',
  o: [{ ten: 'ten_khach', kieu: '1', vd: 'Nguyễn Văn A' }, { ten: 'ma_don', kieu: '4', vd: 'DW-0001' }, { ten: 'tong_tien', kieu: '14', vd: '450000' }] };
var XEM = { ma: '100001', ten: 'Cảm ơn mua hàng và cập nhật điểm', tt: 'ENABLE', trang_thai: 'Đã duyệt', ly_do: '', gia: '400', loai: 'Giao dịch', xem_truoc: 'https://vi-du.vn/xem', dung: ['Cảm ơn khi khách nhận đơn, báo điểm'], ban: '', sua: 1, sdt: '0900000000',
  tham_so: [{ name: 'ten_khach', nhan: 'Tên khách', type: 'STRING', maxLength: 30, require: 1, vd: 'Nguyễn Văn A' }, { name: 'ma_don', nhan: 'Mã đơn', type: 'STRING', maxLength: 30, require: 1, vd: 'DW-0001' }, { name: 'diem_tich', nhan: 'Điểm vừa tích', type: 'STRING', maxLength: 20, require: 1, vd: '9.000' }] };
function ban(them) { return Object.assign({ name: 'MTZ-00002', trang_thai: 'Nháp', ma_mau: '', ket_qua: '', modified: '1', mau: MAU }, them); }
function du(them) {
  return Object.assign({
    'vagabond.mau_zalo.ds': { message: { ds: DS, dem_tt: { tat_ca: 5, ENABLE: 2, PENDING_REVIEW: 1, REJECT: 1, NHAP: 1 }, dem_dung: { tat_ca: 5, dang: 2, chua: 3 }, tong: 5, du: 1, loi: '', trang_thai: DM.tt, sua: 1 } },
    'vagabond.mau_zalo.xem': { message: XEM }, 'vagabond.mau_zalo.mo_ban': { message: { danh_muc: DM.danh_muc, ban: ban() } }
  }, them);
}
async function cao(t) {
  var h = await t.evaluate(function () { var v = document.getElementById('vgbBody'); return v ? v.scrollHeight - v.clientHeight : 0; }), s = t.viewportSize();
  if (h > 0) { await t.setViewportSize({ width: s.width, height: Math.min(s.height + h + 8, 3600) }); await t.waitForTimeout(300); }
}
async function ds(t) { await t.click('.gt[data-nhom="KHG"]'); await t.waitForSelector('[data-go="MAUZL"]'); await t.click('[data-go="MAUZL"]'); await t.waitForSelector('[data-mzdong]', { timeout: 10000 }); await t.waitForTimeout(300); }
async function xem(t) { await ds(t); await t.click('[data-mzdong="2"]'); await t.waitForSelector('[data-mzthu]'); }
async function soan(t) { await ds(t); await t.click('[data-mzdong="0"]'); await t.waitForSelector('#mzGui'); await t.waitForTimeout(300); }
module.exports = [
  { ten: 'mz-danh-sach', cho: '.gwrap', du_lieu: du(), mo: async function (t) { await ds(t); await cao(t); } },
  { ten: 'mz-mot-mau', cho: '.gwrap', du_lieu: du(), mo: async function (t) { await xem(t); await cao(t); } },
  { ten: 'mz-gui-thu', cho: '.gwrap', du_lieu: du(), mo: async function (t) { await xem(t); await t.click('[data-mzthu]'); await t.waitForSelector('[data-mzgui]'); await t.waitForTimeout(400); } },
  { ten: 'mz-soan', cho: '.gwrap', du_lieu: du(), mo: async function (t) { await soan(t); await cao(t); } },
  { ten: 'mz-soan-loi', cho: '.gwrap', du_lieu: du({ 'vagabond.mau_zalo.luu_ban': { message: ban({ loi: ['Tên mẫu cần ít nhất 10 ký tự, đang có 4.', 'Điền ví dụ cho ô <ma_don>.'] }) } }), mo: async function (t) { await soan(t); await t.click('#mzGui'); await t.waitForSelector('[data-mzloi]'); await t.waitForTimeout(400); } },
  { ten: 'mz-chen-o', cho: '.gwrap', du_lieu: du(), mo: async function (t) { await soan(t); await t.click('[data-mzchen="doan.0"]'); await t.waitForTimeout(500); } },
  { ten: 'mz-gui-do', cho: '.gwrap', du_lieu: du({ 'vagabond.mau_zalo.mo_ban': { message: { danh_muc: DM.danh_muc, ban: ban({ trang_thai: 'Đang gửi', ket_qua: 'Chưa rõ Zalo đã nhận chưa. Đợi 2 phút rồi bấm Hỏi lại Zalo.' }) } } }), mo: async function (t) { await ds(t); await t.click('[data-mzdong="0"]'); await t.waitForSelector('[data-mzhoi]'); await t.waitForTimeout(300); } }
];
