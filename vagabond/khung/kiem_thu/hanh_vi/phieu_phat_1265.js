/* Ca kiểm HÀNH VI v1265: thẻ Phiếu phạt của tôi, thẻ gợi ý, chi tiết phiếu. Nạp hàm thật từ bep/.
 * Dữ liệu giả. Chạy: node vagabond/khung/kiem_thu/hanh_vi/phieu_phat_1265.js */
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
vm.runInContext([layHam(NEN, 'h')].concat(['ppGoiYHtml', 'ppCuaToiHtml', 'ppCuaToiBam', 'ppChiTiet'].map(function (t) { return layHam(NST, t); })).join('\n'), c);
function bam(attr, ma) { return { target: { closest: function (s) { return s === '[' + attr + ']' ? { getAttribute: function () { return ma; } } : null; } } }; }
var P = { ma: 'P1', tt: 'Đã duyệt', ngay: '2026-12-29', loi: 'Sai trang phục', mo_ta: '<b>Quên nón</b>', da_xem: 0, y_kien: '', ban_luu: 0 };
(async function () {
  var n = 0;
  assert.strictEqual(c.ppCuaToiHtml([]), ''); assert.strictEqual(c.ppCuaToiHtml(undefined), ''); n++;
  var a = c.ppCuaToiHtml([P]);
  assert.ok(a.indexOf('[Chưa xem|y]') > 0 && a.indexOf('data-ppxem="P1"') > 0 && a.indexOf('data-ppykien="P1"') > 0);
  assert.ok(a.indexOf('<b>Quên nón') < 0, 'chữ người gõ phải được thoát'); n++;
  var b = c.ppCuaToiHtml([Object.assign({}, P, { tt: 'Đã huỷ', huy_vi: 'Lập nhầm người' })]);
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
  console.log(n + ' ca dat');
})().catch(function (e) { console.error(e); process.exit(1); });
