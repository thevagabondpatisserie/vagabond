/* v1091 màn Nhận bánh in tem: chạy THẬT 31-nhan-banh.js với máy chủ giả.
 * Điều cần chốt: cửa sổ in mở TRƯỚC lượt chờ máy chủ (mở trễ là trình duyệt chặn), ghi hỏng thì đóng cửa sổ và không
 * in, tem của lần ghi trước chưa in được in kèm, bộ lọc không làm nút ghi luôn cả món đang bị ẩn, mã vạch có cỡ ở
 * thuộc tính (đặt margin lên SVG thì in ngầm cắt mất nửa mã). In JSON kết quả. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var src = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/31-nhan-banh.js'), 'utf8');
var so = [], hong = 0, homNay = '2026-11-20', html = [], traTem = [];
function ngay(d, n) { var x = new Date(d + 'T00:00:00Z'); x.setUTCDate(x.getUTCDate() + n); return x.toISOString().slice(0, 10); }
function dmy(d) { return d ? d.split('-').reverse().join('/') : ''; }
var nutGia = { style: {}, onclick: null, textContent: '' };
var ctx = {
  console: console, location: { origin: 'http://thu' }, S: { user: 'thu' }, addDays: ngay, today: function () { return homNay; }, dmy: dmy,
  h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;'); }, money: String, shortWh: String, busy: function () { },
  toast: function (s) { so.push('bao:' + s.slice(0, 18)); }, errMsg: function (e) { return e.message; }, vgbManNay: function () { return function () { return true; }; },
  vgbKhop: function (ds, q) { return ds.join(' ').toLowerCase().indexOf(q.toLowerCase()) >= 0; },
  frame: function (t, b, o) { html.push(b + ((o || {}).footer || '')); return { querySelector: function () { return null; } }; },
  document: { getElementById: function () { return nutGia; } }, anhMon: function () { return ''; }, kmHangChip: String, posChipNut: function (a, c) { return c; },
  dsCongCu: function () { return ''; }, dsCongCuNoi: function () { }, dsDemTheo: function () { return {}; }, inNgamDo: function (e, d) { so.push('do:' + d); return Promise.resolve(0); }, IN_QZ: { do_roi: 1, co: 0, may: [] }, inChonMay: function () { return null; }, navigator: { userAgent: '' },
  inMoCuaSoNeuCan: function () { so.push('mo'); return ctx.cua; }, inTo: async function (v, t, s) { so.push('in:' + (s.match(/<div class="tem">/g) || []).length); ctx.to = s; },
  api: async function (m, d) {
    m = m.split('.').pop(); so.push(m + (d && d.da_in !== undefined ? ':' + d.da_in : '')); ctx.gui = d;
    if (hong === 2) { if (m === 'bang') return daGhi(); throw new Error('Rớt mạng'); }
    if (hong) throw new Error('Có người vừa ghi');
    return Object.assign(bang(), m === 'bang' ? {} : { cho: [], tem: traTem });
  }
};
ctx.cua = { close: function () { so.push('dong'); } };
function bang() {
  return { ngay: homNay, diem: 'Kho Thử', tinh_trang: 'Dang nhan', noi_in: { diem: 'THU', kho_tem: { rong: 40, cao: 30 }, co_may: 1 },
    dong: [{ ma_hang: 'D', ten_banh: 'Trà', nhom: 'Lạnh', tong_nhan: 8, so_tem: 1, tem_cho: 1 }, { ma_hang: 'E', ten_banh: 'Sen', nhom: 'Lạnh', tong_nhan: 2, so_tem: 2, tem_cho: 0 }],
    cho: [{ ma_hang: 'A', ten_banh: 'Hồng, size 16cm', nhom: 'Ổ', so_luong: 2, da_nhan: 0, dien_san: 2, han_ngay: 3, moi_banh_mot_tem: 1 },
      { ma_hang: 'B', ten_banh: 'Xoài', nhom: 'Lạnh', so_luong: 12, da_nhan: 0, dien_san: 12, han_ngay: null, moi_banh_mot_tem: 0 },
      { ma_hang: 'C', ten_banh: 'Dừa', nhom: 'Lạnh', so_luong: 9, da_nhan: 5, dien_san: 0, han_ngay: 3, moi_banh_mot_tem: 0 }] };
}
/* Sổ đã ghi 5 bánh B mà màn không nhận được trả lời. */
function daGhi() { var b = bang(); b.dong.push({ ma_hang: 'B', ten_banh: 'Xoài', nhom: 'Lạnh', tong_nhan: 5, so_tem: 1, tem_cho: 0 }); b.cho[1].da_nhan = 5; b.cho[1].dien_san = 0; return b; }
vm.createContext(ctx); require('./loc_gon_that.js')(ctx); vm.runInContext(src, ctx);
var nb = ctx.nb, ra = {};
function dat(them) { so = []; hong = 0; ctx.cua = { close: function () { so.push('dong'); } }; Object.assign(nb, { ngay: homNay, diem: 'Kho Thử', bang: bang(), sua: {}, tt: '', nhom: '', tim: '', goi: 0, xoaSo: false, xem: 'tem' }, them || {}); }
var T = { ma_hang: 'A', ten: 'Bánh Hoa <Hồng> Mùa Đông, size 16cm', n: 2, dong_goi: '2026-11-20', han: '2026-11-23', bao_quan: 'BẢO QUẢN TỦ MÁT 2 - 4°C', bq_hinh: '<svg class="ic" width="2.8mm" height="2.8mm" viewBox="0 0 24 24"></svg>', ma_vach: '2009999990017', vach: '<svg class="ean" viewBox="0 0 113 10"></svg>' };
(async function () {
  traTem = [T];
  dat(); var v = ctx.nbViec(); ra.viec = [v.ghi, v.in, v.tem, ctx.nbNhanNut(v)];
  dat({ sua: { A: { moc: 0, so: 0 }, B: { moc: 0, so: 3, tem: 2 } } }); ra.sua_so = ctx.nbViec().ghi;
  dat({ nhom: 'Ổ' }); v = ctx.nbViec(); ra.loc = [v.ghi.map(function (x) { return x.ma_hang; }), v.in];
  dat({ xoaSo: true }); ra.xoa_so = ctx.nbViec().ghi.length;
  dat(); nb.bang.tinh_trang = 'Da chot'; v = ctx.nbViec(); ra.da_chot = [v.ghi.length, ctx.nbNhanNut(v)];
  dat({ goi: 1 }); await ctx.nbNhan(1); ra.in_luon = [so.slice(), ctx.gui.ngay_dong_goi];
  dat(); await ctx.nbNhan(0); ra.in_sau = so.slice();
  dat(); hong = 1; var g = ctx.nbNhan(1); hong = 1; await g; ra.hong = so.slice();
  dat({ nhom: 'Lạnh', sua: { B: { moc: 0, so: 5 } } }); hong = 2; await ctx.nbNhan(1); ra.rot_mang = [so.slice(-1)[0], ctx.nbViec().ghi];
  dat({ sua: { B: { moc: 0, so: 5 } } }); ra.hong_that = ctx.nbViec().ghi[1].so_luong;
  dat(); ctx.cua = 'chan'; await ctx.nbNhan(1); ra.chan = so.slice();
  dat({ ngay: '2026-11-19' }); await ctx.nbNhan(1); ra.qua_dem = [so.slice(), nb.ngay];
  dat(); await ctx.nbLayTemIn('A', 1, 1); ra.in_mot = so.slice();
  dat(); ctx.cua = null; traTem = [Object.assign({}, T, { n: 90 })]; await ctx.nbInLai('E'.replace('E', 'D')); ra.chia_lo = so.filter(function (x) { return /^in:/.test(x); }); ra.y_in = [ctx.gui.in_lai]; await ctx.nbLayTemIn('E', 0, 1); ra.y_in.push(ctx.gui.in_lai);
  var s = ctx.nbTemHtml([T], { rong: 62, cao: 45 });
  ra.to = { trang: /@page\{size:62mm 45mm/.test(s), chu: /Nên dùng trước<\/span><b>23\/11\/2026/.test(s), goi: /Đóng gói<\/span><b>20\/11\/2026/.test(s), thoat: s.indexOf('<Hồng>') < 0, size: /<div>size 16cm<\/div>/.test(s),
    vach: (s.match(/<svg width="[\d.]+mm" height="[\d.]+mm" class="ean"/) || []).length, hinh: (s.match(/<svg width="[\d.]+mm" height="[\d.]+mm" class="ic"/) || []).length, le: /\.(ean|ic)\{[^}]*margin/.test(s) };
  ra.thieu = /\.\.\.\. \/ \.\.\.\./.test(ctx.nbTemHtml([Object.assign({}, T, { han: '', vach: '', bao_quan: '' })], { rong: 40, cao: 30 }));
  process.stdout.write(JSON.stringify(ra));
})().catch(function (e) { console.error(e); process.exit(1); });
