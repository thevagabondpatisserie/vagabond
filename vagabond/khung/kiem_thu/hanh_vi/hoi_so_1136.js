/* v1136: hộp hỏi số là ô số một dòng, và dòng báo máy in của màn Nhận bánh. In JSON kết quả.
 * Phần đầu soi hàm thuần; phần `app` chạy NGUYÊN app_bep.js (khung của o_so_app_1085.js, có lõi ô số và sự kiện
 * gõ phím): gõ trên dòng, bấm nút thật, đọc đúng thứ máy chủ nhận (Codex #1123). */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var BEP = path.resolve(__dirname, '../../../public/js/bep');
var nen = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8'), nhan = fs.readFileSync(path.join(BEP, '31-nhan-banh.js'), 'utf8');
var i = nen.indexOf('function promptSheet('), ham = nen.slice(i, nen.indexOf('\n}\n', i) + 3);
var hop, o;
var ctx = {
  h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  setTimeout: function (f) { f(); }, Promise: Promise, shortWh: function (k) { return String(k).replace(' - TV', ''); }, navigator: { userAgent: '' },
  document: { body: { appendChild: function () { } }, createElement: function () {
    o = { value: '', chon: 0, focus: function () { }, select: function () { this.chon++; } };
    hop = { innerHTML: '', remove: function () { hop.go = 1; }, querySelector: function () { o.value = (/ value="([^"]*)"/.exec(hop.innerHTML) || [])[1] || ''; return o; } };
    return hop;
  } }
};
vm.createContext(ctx); vm.runInContext(ham + nhan, ctx);
function bam(nut) { hop.onclick({ target: { hasAttribute: function (a) { return a === nut; } } }); }
var A = require('./o_so_app_1085.js');
function mon(ma, sl, mot) { return { ma_hang: ma, ten_banh: 'Bánh ' + ma, nhom: 'Lạnh', hinh: '', so_luong: sl, da_nhan: 0, dien_san: sl, han_ngay: 3, moi_banh_mot_tem: mot }; }
async function chayApp() {
  var ra = {}, bang = { diem: 'Kho A - TV', tinh_trang: 'Dang nhan', so_dot: 1, dong: [{ ma_hang: 'D', ten_banh: 'Bánh D', nhom: 'Lạnh', ton_dau: 0, goi_y_ton: 5, tong_nhan: 7, tong_co: 7, cac_dot: { 1: 7 }, so_tem: 1, tem_cho: 0 }],
    cho: [mon('A', 8, 0), mon('B', 6, 0), mon('C', 4, 1), mon('E', 9, 0)], noi_in: { diem: 'THU', co_may: 1, may_tem: 'HPRT', kho_tem: { rong: 40, cao: 30 }, noi_khac: [] } };
  var tra = {}, m;
  ['bang', 'ghi_nhan', 'sua_so', 'dat_ton_dau'].forEach(function (k) { tra['vagabond.nhan_banh.' + k] = bang; });
  async function mo() { m = A.moApp(tra); m.chay('window.open = function () { return { document: { write: function () {}, close: function () {} }, close: function () {} }; }; nb.ngay = nbHomNay(); nb.diem = "Kho A - TV"; go(scrNhanBanh)'); bang.ngay = m.chay('nbHomNay()'); await A.nghi(); }
  /* Chạm vào ô là cả số được chọn: phím đầu thay hết chữ cũ. */
  function goDe(o, chu) { o._v = ''; o.selectionStart = 0; m.phim(o, chu); }
  function o(loai, ma) { return m.nut('[data-' + loai + '="' + ma + '"]'); }
  await mo();
  ra.hop_van_ban = !!m.nut('textarea');
  ra.dau = [o('nbso', 'A')._v, o('nbtem', 'A')._v, !!o('nbtem', 'C')];
  goDe(o('nbso', 'A'), '1200'); goDe(o('nbtem', 'A'), '1500');
  goDe(o('nbtem', 'B'), '0'); goDe(o('nbso', 'C'), '3'); goDe(o('nbso', 'E'), '0');
  ra.thay = [o('nbso', 'A')._v, o('nbtem', 'A')._v, o('nbtem', 'E')._v, m.o('nbIn').textContent];
  m.boGo(o('nbtem', 'B'), '2'); ra.bo_go = o('nbtem', 'B')._v;
  goDe(o('nbtem', 'B'), '0');
  /* Bấm nút thì trình duyệt chuyển con trỏ sang nút. */
  m.o('nbIn').focus(); m.o('nbIn').click(); await A.nghi();
  ra.gui = m.gui('vagabond.nhan_banh.ghi_nhan').map(function (a) { return JSON.parse(a.cac_dong); })[0];
  await mo(); m.nut('[data-nbxem="so"]').click(); await A.nghi();
  m.nut('[data-dot="1"]').click(); await A.nghi();
  var h = m.nut('.sh'), i = h.querySelector('.nt'); ra.dot_san = [i.tagName, i._v];
  goDe(i, '1200'); h.querySelector('[data-y]').click(); await A.nghi();
  ra.dot = m.gui('vagabond.nhan_banh.sua_so').map(function (a) { return [a.ma_hang, a.dot, a.so_luong]; });
  m.nut('[data-dot="1"]').click(); await A.nghi();
  h = m.nut('.sh'); goDe(h.querySelector('.nt'), '0'); h.querySelector('[data-y]').click(); await A.nghi();
  ra.dot_0 = m.gui('vagabond.nhan_banh.sua_so').slice(-1)[0].so_luong;
  m.chay('window.__ma = "cho"; promptSheet("Mã OTP", "", "ma").then(function (v) { window.__ma = v; })'); await A.nghi();
  h = m.nut('.sh'); goDe(h.querySelector('.nt'), '012345'); ra.otp_thay = h.querySelector('.nt')._v; h.querySelector('[data-y]').click(); await A.nghi();
  ra.otp = m.chay('window.__ma');
  return ra;
}
(async function () {
  var ra = {}, p;
  p = ctx.promptSheet('Số tem', 'Số tem cần in', 'so', 1);
  ra.so = [/<textarea/.test(hop.innerHTML), /<input[^>]*data-oso="tien"/.test(hop.innerHTML), o.value, o.chon]; o.value = '12';
  o.onkeydown({ key: 'Enter', preventDefault: function () { } }); ra.enter = [await p, hop.go];
  p = ctx.promptSheet('Tồn', '', 'so', 0); ra.so_0 = o.value; bam('data-n'); ra.huy = await p;
  p = ctx.promptSheet('OTP', 'Nhập 6 số', 'ma'); ra.ma = [/data-khong-ngan="mã xác nhận"/.test(hop.innerHTML), /data-oso/.test(hop.innerHTML)]; o.value = '012345'; bam('data-y'); ra.ma_tra = await p;
  p = ctx.promptSheet('Lý do', 'Vì sao'); ra.chu = [/<textarea[^>]*placeholder="Vì sao"/.test(hop.innerHTML), !!o.onkeydown]; bam('data-n'); await p;
  ctx.nb.diem = 'Kho A - TV';
  var noi = { co_may: 1, may_tem: 'HPRT', kho_tem: { rong: 40, cao: 30 }, noi_khac: [{ kho: 'Kho B - TV', manh: 'Brother' }] };
  function m(xong, co, may, ten, dt, n) { var k = ctx.nbMayIn(n || noi, xong, co, may, ten, dt); return [k.mau, k.chu, k.kho || '', k.qz || 0]; }
  ra.san_sang = m(1, 1, ['HPRT', 'Brother_QL_820NWB'], 'HPRT');
  ra.dang_do = m(0, 0, [], '');
  ra.nham_diem = m(1, 1, ['Brother_QL_820NWB'], null);
  ra.khong_thay = m(1, 1, ['EPSON'], null);
  ra.khong_qz = m(1, 0, [], '');
  ra.qz_tat_con_ten_cu = m(1, 0, ['Brother_QL_820NWB'], '');
  ra.dien_thoai = m(1, 0, [], '', true);
  ra.chua_khai = m(1, 0, [], '', false, { co_may: 0 });
  ra.app = await chayApp();
  process.stdout.write(JSON.stringify(ra), function () { process.exit(0); });
})().catch(function (e) { console.error(e); process.exit(1); });
