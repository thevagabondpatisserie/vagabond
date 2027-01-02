/* Ca kiểm HÀNH VI v1329: màn Cài đặt phiếu phạt. Nạp hàm thật từ bep/, dữ liệu giả.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/cai_dat_phieu_phat_1329.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\(')), i = src.indexOf('{', dau), sau = 0;
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  for (var j = i; j < src.length; j++) { if (src[j] === '{') sau++; else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1); }
}
var doc = function (t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }, NST = doc('94-nhan-su-them.js');
var html = '', goi = [], toa = [], loi = null, con = true, o = [];
var CD = { loi: [{ ten: 'Sai trang phục', mo: '<i>Thiếu nón</i>', dung: 1, he_thong: 0 }, { ten: 'Đi muộn không xin phép', mo: '', dung: 1, he_thong: 1 }, { ten: 'Lỗi khác', mo: '', dung: 1, he_thong: 1 }], muon_tu: 5, som_tu: 0, goi_y_nghi: 1 };
var c = { String: String, JSON: JSON, Array: Array, console: console, busy: function () {}, toast: function (x) { toa.push(x); }, errMsg: function (e) { return e.message; }, go: function () {},
  ccChip: function (t) { return '[' + t + ']'; }, ccCho: String, ccLoi: function (t) { return 'LOI ' + t; }, ccGanBam: function (k, f) { c.bam = f; }, vgbManNay: function () { return function () { return con; }; },
  frame: function (t, x) { html = x; return { querySelectorAll: function (s) { o = []; var re = new RegExp(s.slice(1, -1) + '="([^"]+)"', 'g'), m; while ((m = re.exec(x))) (function (v) { o.push(c['o_' + v] = { getAttribute: function () { return v; }, value: '' }); })(m[1]); return o; } }; },
  api: async function (m, a) { goi.push([m, a]); if (loi) throw loi; return m.indexOf('xem') > 0 ? { cd: JSON.parse(JSON.stringify(CD)), ban: 3 } : { cd: JSON.parse(a.du_lieu), ban: 4 }; } };
vm.createContext(c);
vm.runInContext('var ppCai=null;' + [layHam(doc('00-nen.js'), 'h'), layHam(doc('87-cham-cong.js'), 'ccCongTac')].concat(['scrPpCai', 'ppCaiO', 'ppCaiDong', 'ppCaiVe', 'ppCaiBam', 'ppGoiYHtml'].map(function (t) { return layHam(NST, t); })).join('\n'), c);
function bam(attr, ma) { return c.bam({ target: { closest: function (s) { return s === '[' + attr + ']' ? { getAttribute: function () { return String(ma); } } : null; } } }); }
function go(k, v) { c['o_' + k].value = v; c['o_' + k].oninput(); }
(async function () {
  var n = 0;
  await c.scrPpCai();
  assert.ok(html.indexOf('Sai trang phục') > 0 && html.indexOf('<i>Thiếu') < 0 && html.indexOf('value="5"') > 0 && html.indexOf('value="0"') > 0); n++;
  await bam('data-pcmo', 1); assert.ok(html.indexOf('data-pco="ten"') < 0 && html.indexOf('data-pcxoa') < 0 && html.indexOf('data-pcdung="1"') > 0, 'lỗi hệ thống chỉ tắt được');
  await bam('data-pcmo', 2); assert.ok(html.indexOf('data-pcdung') < 0, 'Lỗi khác không tắt được'); n++;
  await bam('data-pcthem', 1); assert.strictEqual(c.ppCai.cd.loi.length, 4); assert.strictEqual(c.ppCai.cd.loi[3].ten, 'Lỗi khác');
  go('ten', 'Dùng điện thoại'); go('mo', 'Trong ca'); go('muon_tu', '10');
  await bam('data-pcdung', 2); assert.ok(html.indexOf('value="Dùng điện thoại"') > 0 && html.indexOf('value="10"') > 0, 'gạt công tắc không mất chữ đang gõ'); n++;
  await bam('data-pcnghi', 1); loi = new Error('Cài đặt vừa được người khác lưu.'); await bam('data-pcluu', 1);
  assert.strictEqual(toa.pop(), 'Cài đặt vừa được người khác lưu.'); assert.strictEqual(c.ppCai.cd.loi[2].ten, 'Dùng điện thoại', 'lưu hỏng giữ nguyên phần đang sửa'); n++;
  loi = null; await bam('data-pcluu', 1); var g = goi.pop(), d = JSON.parse(g[1].du_lieu);
  assert.deepStrictEqual([g[0], g[1].ban, d.muon_tu, d.goi_y_nghi, d.loi[2].ten, d.loi[2].dung], ['vagabond.phieu_phat_ns.cai_dat_luu', 3, '10', 0, 'Dùng điện thoại', 0]); assert.strictEqual(c.ppCai.ban, 4); n++;
  await bam('data-pcmo', 0); await bam('data-pcxoa', 0); assert.strictEqual(c.ppCai.cd.loi[0].ten, 'Đi muộn không xin phép'); n++;
  con = false; html = 'MAN KHAC'; await bam('data-pcluu', 1); assert.strictEqual(html, 'MAN KHAC', 'đã rời màn thì lời đáp muộn không vẽ đè'); con = true; n++;
  loi = new Error('Không có quyền'); await c.scrPpCai(); assert.ok(html.indexOf('LOI Không có quyền') === 0); n++;
  assert.ok(c.ppGoiYHtml([1], 'Đi muộn trên 10 phút').indexOf('Đi muộn trên 10 phút') > 0); n++;
  console.log(n + ' ca dat');
})().catch(function (e) { console.error(e); process.exit(1); });
