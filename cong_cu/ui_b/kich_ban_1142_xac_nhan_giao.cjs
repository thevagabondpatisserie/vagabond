/* Khách xác nhận trước khi giao: chip và khối trên Vận đơn, Đơn hàng. Dữ liệu bịa, máy chủ giả.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1142_xac_nhan_giao.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh1142
 * Hai cảnh giao-hang-*: chạy thêm --vai giao-hang (Sales mở Vận đơn thì vào màn Đơn hàng).
 */
'use strict';
var XN = [{ k: 'xin_doi', chu: 'Khách xin đổi giờ giao', nd: 'Giờ giao mới: sau 17h\nYêu cầu khác: để ở sảnh A', luc: '2026-11-20 08:40:00' }, { k: 'nguoi_khac', ten: 'Nguyễn Văn Mẫu', sdt: '0900000009' }, { k: 'da_hoi' }, { k: 'dung_gio' }, { k: 'dung_gio' }, { k: '', thieu_sdt: 1 }];
var TEN = ['Ngọc Lan', 'Thu Hà', 'Quốc Bảo', 'Mai Phương', 'Thanh Trúc', 'Đức Minh'];
var VD = XN.map(function (x, i) {
  return { name: 'VD-THU-' + i, ma_don: 'VGB2611D000' + i, khach: TEN[i], sdt: x.thieu_sdt ? '' : '090000000' + i, kenh: 'Shipper nội bộ', trang_thai: 'Đang giao', shipper: 'thu.nghiem@vagabond.thu',
    dia_chi: (10 + i) + ' Đường Mẫu, Phường Thử', tag_gio: '14h - 16h', ngay_giao: '2026-11-20', mon: [{ ma_hang: 'THU', ten: 'Bánh Thử', so_luong: 1 }], tien_thu_ho: 0, xn: x };
});
var ROWS = VD.map(function (v) {
  return { khoa: 'chat:' + v.ma_don, nguon: 'chat', nhan_nguon: 'Chat', ma: v.ma_don, ngay: '2026-11-20', gio: v.tag_gio, khach: v.khach, sdt: v.sdt, mon: [{ ma: 'THU', ten: 'Bánh Thử', sl: 1 }], diem: 'TCV', tu_lay: 0,
    dia_chi: v.dia_chi, tt: 'cho_giao', nhan_tt: 'Đang giao', nhom: 'dang', nguoi_giao: 'Nhân viên Thử', anh: '', mo: v.name, man: 'VD', pancake_id: '', tien: null, ghi_chu: '', thu: 0, loi_chuc: '', sales: '', tre: 0, vd: v.name, vdo: v };
});
VD.forEach(function (v) { v.mon_chinh = 'Bánh Thử'; v.so_mon = 1; });
var DL = { 'vagabond.van_don.danh_sach': { message: VD }, 'vagabond.van_don.bo_loc': { message: {} }, 'vagabond.van_don.ds_shipper': { message: [{ user: 'thu.nghiem@vagabond.thu', ten: 'Nhân viên Thử' }] },
  'vagabond.van_don.ds_diem_pickup': { message: [] }, 'vagabond.van_don.dau_chong_nham': { message: { xn: XN[0], mon: [] } },
  'vagabond.so_don.danh_sach': { message: { rows: ROWS, tu: '2026-11-13', den: '2027-01-19', hom_nay: '2026-11-20', cac_diem: [{ ma: 'TCV', ten: '9TCV' }], diem_cua_toi: '', nguon: [{ k: 'chat', ten: 'Chat' }],
    nhom: [{ k: 'gan', ten: 'Cần phân công' }, { k: 'dang', ten: 'Đang giao' }], len_don: 1, an: [], diem_giao_web: '' } } };
async function moDon(t) {
  await t.fill('.vgbtim', 'đơn hàng'); await t.waitForSelector('#vgbKQ [data-go="QLDT"]'); await t.click('#vgbKQ [data-go="QLDT"]');
  await t.waitForSelector('[data-sddthe]', { timeout: 10000 }); await t.waitForTimeout(400);
}
async function moCt(t) {
  await moDon(t); await t.click('[data-sddthe]', { position: { x: 30, y: 20 } }); await t.waitForSelector('#sddMoGoc'); await t.click('#sddMoGoc'); await t.waitForSelector('[data-vdbuoc]');
}
function kiem(t) {
  return t.evaluate(function () {
    var loi = [], b = document.querySelector('[data-xnxong]');
    if (b && b.getBoundingClientRect().height < 44) loi.push('nút Đã báo lại khách thấp');
    if (document.documentElement.scrollWidth > innerWidth) loi.push('tràn ngang');
    return loi;
  });
}
function canh(ten, mo, i) { return { ten: ten, cho: '.gwrap', kiem: kiem, mo: mo, du_lieu: Object.assign({ 'frappe.client.get': { message: VD[i || 0] } }, DL, i ? { 'vagabond.van_don.dau_chong_nham': { message: { xn: XN[i], mon: [] } } } : {}) }; }
/* Nhân viên giao hàng: màn Vận đơn, danh sách và chi tiết. */
async function moVd(t) {
  await t.fill('.vgbtim', 'vận đơn'); await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function () { Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf('Vận đơn') >= 0; })[0].click(); });
  await t.waitForSelector('[data-vd]'); await t.evaluate(function () { document.querySelector('[data-vd="VD-THU-3"]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400);
}
module.exports = [
  canh('don-hang-da-xac-nhan', async function (t) { await moDon(t); await t.evaluate(function () { document.querySelector('[data-sddthe$="0003"]').scrollIntoView(); }); await t.waitForTimeout(300); }),
  canh('don-hang-ct-da-xac-nhan', async function (t) { await moDon(t); await t.click('[data-sddthe$="0003"]', { position: { x: 30, y: 20 } }); await t.waitForSelector('#sddMoGoc'); await t.evaluate(function () { var x = document.querySelectorAll('[data-chipxn]'); x[x.length - 1].scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }),
  canh('giao-hang-danh-sach', moVd, 3),
  canh('giao-hang-chi-tiet', async function (t) { await moVd(t); await t.click('[data-vd="VD-THU-3"] .h1'); await t.waitForSelector('[data-vdbuoc]'); await t.waitForTimeout(300); }, 3),
  canh('don-hang', async function (t) { await moDon(t); await t.evaluate(function () { document.querySelector('[data-sddthe]').scrollIntoView(); }); await t.waitForTimeout(300); }),
  canh('don-hang-chi-tiet', async function (t) { await moDon(t); await t.click('[data-sddthe$="0000"]', { position: { x: 30, y: 20 } }); await t.waitForSelector('[data-vdxn]'); }),
  canh('van-don-xin-doi', async function (t) { await moCt(t); await t.waitForSelector('[data-vdxn]'); await t.waitForTimeout(300); }),
  canh('van-don-nhan-ho', async function (t) { await moCt(t); await t.waitForSelector('[data-vdxn]'); await t.waitForTimeout(300); }, 1)
];
