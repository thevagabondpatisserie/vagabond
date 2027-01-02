/* v1331: màn Chi tiết đơn (scrDsView, 08-doanh-so-sales.js) của đơn đã huỷ.
 * Kế toán thấy nút Gỡ dấu huỷ, bấm rồi xác nhận mới gọi máy chủ; Sales không thấy.
 * CHẠY THẬT 01-khung-app.js và nguyên tệp 08; máy chủ là bản giả.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/go_huy_don_1331.js
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), domGia = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var KHUNG = fs.readFileSync(path.join(BEP, '01-khung-app.js'), 'utf8'), MAN = fs.readFileSync(path.join(BEP, '08-doanh-so-sales.js'), 'utf8');
// Hàm của màn khác mà scrDsView gọi tới: bản giả rỗng, như ca xhd_khong_mst_456.js.
var RONG = (  'veBuoc khachTrenDon khachMotDong veKhachNo dsvTaiHt dsvVeHt dsvKhoiHt dsvVeQr dsvVeThayThe dsvVeThu dsvVeDiem dsvVeTruDiem ' +
  'dsvTheAnh dsvHoiHt dsvGanTruDiem dsvGanHt dsvChayDongHo dsvTuPancake dsvnNapKhoiHd dsvnKhoiHd dsvOSo dsvNapLai dsvTaiThe ttnVe ' +
  'tkNapKhoi tkKhoiChiTiet sheetTimKhach posTaiKhoan posQrUrl posNoiDungCk posLaCk posTkCk hopKhung hoanMoFormHuy hoanMoFormDu hoanMoForm ' +
  'hddtChoXuatChu hdGanBind hdAiLamGi dstGanNganCach dstDiemDs dstSoThuan dstNganCach dsTayDoc cfgBanHang nguonBH veOMtc xacNhan ' +
  'dsvGanThe veTruDiem tangGan sdtKhoiDon posNgayVn ' +
  '').trim().split(' ');
async function nghi() { for (var i = 0; i < 30; i++) await new Promise(function (r) { setImmediate(r); }); }

async function mo(vai, don, gat) {
  var tl = domGia.taiLieuGia(), v = tl.createElement('div'), goi = [], tin = [], hoi = [];
  v.id = 'vgb'; tl.body.appendChild(v);
  var g = { console: console, document: tl, frappe: { session: { user: 'thu@example.com' } },
    location: { href: '', pathname: '/bep', hostname: 'app.test', search: '', hash: '', replace: function () {} },
    history: { pushState: function () {}, replaceState: function () {}, back: function () {} }, requestAnimationFrame: function (f) { f(); },
    setTimeout: function () { return 1; }, clearTimeout: function () {}, setInterval: function () { return 1; }, clearInterval: function () {},
    toast: function (s) { tin.push(s); }, busy: function () {}, baoTin: function (s) { tin.push(s); },
    confirmSheet: function (t, n) { hoi.push(t + ' ' + n); return Promise.resolve(gat !== false); },
    promptSheet: function () { return Promise.resolve('khách đổi món'); }, posXinPhep: function () { return Promise.resolve(''); },
    api: function (m, a) { goi.push({ m: m, a: a }); return Promise.resolve(m === 'frappe.client.get' ? don : {}); } };
  g.window = g;
  vm.createContext(g);
  vm.runInContext('var root = document.getElementById("vgb"); var DSV_PT = "", DS_MAU_HD = {}, KHACH_NO = {}, dsvKhach = { ma: "" };' +
    'function h(s) { return String(s == null ? "" : s); } function money(x) { return String(x); } function num(x) { return Number(x) || 0; }' +
    'function today() { return "2026-11-20"; } function dSkin() {} function errMsg(e) { return e.message; } async function scrHome() {}' +
    RONG.map(function (t) { return 'function ' + t + '() { return ""; }'; }).join(''), g);
  vm.runInContext('function ptTheoNguon() { return []; }', g);
  vm.runInContext(KHUNG, g); g.S.roles = vai; vm.runInContext(MAN, g);
  await g.scrDsView('HD-1'); await nghi();
  return { goi: goi, tin: tin, hoi: hoi, nut: function (id) { return tl.getElementById(id); },
    bam: async function (id) { var o = tl.getElementById(id); o.dispatchEvent(domGia.suKien('click', {}, o)); await nghi(); },
    ghi: function () { return goi.filter(function (x) { return /bo_danh_dau_huy|pos_xoa/.test(x.m); }); } };
}
function don(huy) {
  return { name: 'HD-1', docstatus: 0, vgb_huy: huy, vgb_huy_ly_do: huy ? 'khách đổi món' : '', posting_date: '2026-11-20', custom_nguon: 'Pancake',
    custom_pancake_display_id: 'VGB-THU-1', items: [{ item_name: 'Bánh', qty: 1, rate: 100000, amount: 100000 }], grand_total: 100000 };
}
function bang(ten, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(ten + ': được ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }

(async function () {
  var a = await mo(['Accounts User'], don(1));
  bang('kế toán thấy nút', !!a.nut('dsvGoHuy'), true);
  await a.bam('dsvGoHuy');
  bang('gọi đúng cửa', a.ghi(), [{ m: 'vagabond.chung_tu.bo_danh_dau_huy', a: { doctype: 'Sales Invoice', name: 'HD-1' } }]);
  bang('báo xong', a.tin, ['Đã gỡ dấu huỷ.']);
  a = await mo(['Accounts User'], don(1), false);
  await a.bam('dsvGoHuy');
  bang('không xác nhận thì không gọi', a.ghi(), []);
  bang('Sales không thấy nút', !!(await mo(['Sales User'], don(1))).nut('dsvGoHuy'), false);
  a = await mo(['Accounts User'], don(0));
  bang('đơn chưa huỷ không có nút gỡ', !!a.nut('dsvGoHuy'), false);
  await a.bam('dsvHuy');
  bang('hộp huỷ nói rõ không lập lại và ai gỡ được', /không lập hoá đơn mới/.test(a.hoi[0]) && /kế toán bấm Gỡ dấu huỷ/.test(a.hoi[0]), true);
  bang('huỷ qua cửa cũ', a.ghi().map(function (x) { return x.m; }), ['vagabond.ban_hang.pos_xoa']);
  console.log('ĐẠT');
})().catch(function (e) { console.error(e.stack || e); process.exit(1); });
