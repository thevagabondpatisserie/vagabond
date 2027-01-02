/* Ca kiểm HÀNH VI v1273: thẻ Phiếu phạt của tôi, thẻ gợi ý, chi tiết phiếu. Nạp hàm thật từ bep/.
 * Dữ liệu giả. Chạy: node vagabond/khung/kiem_thu/hanh_vi/phieu_phat_1273.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\(')), i = src.indexOf('{', dau), sau = 0;
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  for (var j = i; j < src.length; j++) { if (src[j] === '{') sau++; else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1); }
}
var NEN = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8'), NST = fs.readFileSync(path.join(BEP, '94-nhan-su-them.js'), 'utf8') + fs.readFileSync(path.join(BEP, '83-ho-so-nhan-su.js'), 'utf8');
var goi = [], loi = null, chu = null, toa = [];
var c = { String: String, JSON: JSON, console: console, busy: function () {}, toast: function (x) { toa.push(x); }, errMsg: function (e) { return e.message; }, hsVe: function (k) { c.ve = k; },
  hoiChu: async function () { return chu; }, obDmy: function (n) { return n; }, hsDmy: function (n) { return n; }, hsChip: function (t, m) { return '[' + t + '|' + m + ']'; },
  api: async function (m, a) { goi.push([m, a]); if (loi) throw loi; return { phieu: [{ ma: 'P1', tt: 'Đã duyệt', loi: 'Sai trang phục', da_xem: 1, y_kien: a.y_kien, ban_luu: 1 }] }; } };
vm.createContext(c);
vm.runInContext([layHam(NEN, 'h')].concat(['ppGoiYHtml', 'scrPpTao', 'ppLaMoi', 'ppCuaToiDong', 'ppLichSuHtml', 'ppCuaToiHtml', 'ppCuaToiBam', 'ppChiTiet'].map(function (t) { return layHam(NST, t); })).join('\n'), c);
function bam(attr, ma) { return { target: { closest: function (s) { return s === '[' + attr + ']' ? { getAttribute: function () { return ma; } } : null; } } }; }
var P = { ma: 'P1', tt: 'Đã duyệt', ngay: '2026-12-29', loi: 'Sai trang phục', mo_ta: '<b>Quên nón</b>', da_xem: 0, y_kien: '', ban_luu: 0 };
(async function () {
  var n = 0;
  assert.strictEqual(c.ppCuaToiHtml([]), ''); assert.strictEqual(c.ppCuaToiHtml(undefined), ''); n++;
  var a = c.ppCuaToiHtml([P]);
  assert.ok(a.indexOf('[Chưa xem|y]') > 0 && a.indexOf('data-ppxem="P1"') > 0 && a.indexOf('data-ppykien="P1"') > 0);
  assert.ok(a.indexOf('<b>Quên nón') < 0, 'chữ người gõ phải được thoát'); n++;
  var b = c.ppLichSuHtml([Object.assign({}, P, { tt: 'Đã huỷ', huy_vi: 'Lập nhầm người' })], 10);
  assert.ok(b.indexOf('Lập nhầm người') > 0 && b.indexOf('data-ppxem') < 0 && b.indexOf('data-ppykien') < 0); n++;
  assert.strictEqual(await c.ppCuaToiBam(bam('data-hsphan', 'x'), { phieu_phat: [P] }), false); assert.strictEqual(goi.length, 0); n++;
  var kq = { phieu_phat: [P] };
  assert.strictEqual(await c.ppCuaToiBam(bam('data-ppxem', 'P1'), kq), true);
  assert.deepStrictEqual(JSON.parse(JSON.stringify(goi[0])), ['vagabond.phieu_phat_ns.phan_hoi', { ma: 'P1', y_kien: '', ban_luu: 0 }]);
  assert.strictEqual(c.ve, kq); assert.strictEqual(kq.phieu_phat[0].da_xem, 1); n++;
  chu = null; await c.ppCuaToiBam(bam('data-ppykien', 'P1'), kq); chu = '   '; await c.ppCuaToiBam(bam('data-ppykien', 'P1'), kq);
  assert.strictEqual(goi.length, 1, 'bấm Thôi hoặc để trống thì không gửi'); n++;
  chu = 'Em xin lỗi'; await c.ppCuaToiBam(bam('data-ppykien', 'P1'), kq); assert.strictEqual(goi[1][1].y_kien, 'Em xin lỗi'); n++;
  loi = new Error('mất mạng'); var truoc = kq.phieu_phat; await c.ppCuaToiBam(bam('data-ppykien', 'P1'), kq);
  assert.strictEqual(kq.phieu_phat, truoc); assert.strictEqual(toa.pop(), 'mất mạng'); n++;
  assert.strictEqual(c.ppGoiYHtml([]), ''); assert.ok(c.ppGoiYHtml([1, 2]).indexOf('2 lỗi giờ giấc') > 0); n++;
  var ct = c.ppChiTiet({ ngay: 'd', ly_do: 's', nguoi_de_xuat: 'A', luc: 'l', tt: 'Đã duyệt', luc_xem: '', y_kien: 'k' });
  assert.ok(ct.indexOf('Nhân viên chưa xem') > 0 && ct.indexOf('Ý kiến nhân viên: k') > 0);
  assert.ok(c.ppChiTiet({ tt: 'Chờ duyệt' }).indexOf('chưa xem') < 0); n++;
  /* Codex #1309: mở tiếp bản nháp của phiếu bắt đầu từ gợi ý phải giữ loại lỗi đã sửa. */
  loi = null; var X = { ho_so: 'H1', ho_ten: 'A', ngay: '2026-12-29', loi: 'Đi muộn không xin phép', mo_ta: 'trễ', lich: 'L1' };
  c.vgbManNay = function () { return function () { return true; }; }; c.frame = function () { return {}; }; c.ccCho = c.ccLoi = String; c.ppTaoVe = function () {};
  c.ppKhoiPhuc = Object.assign({}, X, { loi: 'Khác', mo_ta: 'đã sửa' }); await c.scrPpTao(X);
  assert.strictEqual(c.ppTay.loi, 'Khác'); assert.strictEqual(c.ppTay.mo_ta, 'đã sửa'); assert.strictEqual(c.ppTay.lich, 'L1');
  await c.scrPpTao(X); assert.strictEqual(c.ppTay.loi, X.loi, 'không chọn mở tiếp thì theo gợi ý');
  c.ppKhoiPhuc = Object.assign({}, X, { ho_so: 'H2' }); await c.scrPpTao(X); assert.strictEqual(c.ppTay.ho_so, 'H1', 'nháp của người khác không được áp'); n++;
  /* Codex #1309: 25 phiếu cũ thu về một dòng, 3 phiếu chưa xem chỉ hiện 2. */
  function dem(s, t) { return s.split(t).length - 1; }
  var nhieu = []; for (var i = 0; i < 28; i++) nhieu.push(Object.assign({}, P, { ma: 'N' + i, da_xem: i < 3 ? 0 : 1 }));
  var tren = c.ppCuaToiHtml(nhieu); assert.strictEqual(dem(tren, 'data-ppykien'), 2); assert.ok(tren.indexOf('Còn 1 phiếu chưa xem') > 0);
  var gon = c.ppLichSuHtml(nhieu, 0); assert.strictEqual(dem(gon, 'data-ppykien'), 0); assert.ok(gon.indexOf('25 phiếu') > 0);
  assert.strictEqual(c.ppCuaToiHtml(nhieu.slice(3)), ''); assert.strictEqual(c.ppLichSuHtml(nhieu.slice(0, 3), 0), '');
  var kn = { phieu_phat: nhieu }; await c.ppCuaToiBam(bam('data-ppls', '10'), kn); assert.strictEqual(kn.pp_mo, 10); assert.strictEqual(c.ve, kn);
  var m10 = c.ppLichSuHtml(nhieu, 10); assert.strictEqual(dem(m10, 'data-ppykien'), 10); assert.ok(m10.indexOf('còn 15 phiếu') > 0 && m10.indexOf('data-ppls="20"') > 0);
  assert.strictEqual(dem(c.ppLichSuHtml(nhieu, 30), 'data-ppykien'), 25); assert.ok(c.ppLichSuHtml(nhieu, 30).indexOf('Xem thêm') < 0); n++;
  console.log(n + ' ca dat');
})().catch(function (e) { console.error(e); process.exit(1); });
