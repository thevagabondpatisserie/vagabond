/* v700 (anh Việt 29/11): bấm "Quên mật khẩu?" phải chuyển sang màn chỉ có MỘT ô email và nút gửi,
 * không gửi thư ngay từ màn đăng nhập, không để ô mật khẩu nằm cạnh câu báo đã gửi.
 * Ca nạp THẬT scrLogin của 06-nhap-kho-kiem-ke.js vào DOM giả, đi đúng thao tác người dùng:
 * gõ email, bấm Quên mật khẩu?, bấm Gửi thư, bấm Quay lại đăng nhập. Máy chủ giả trả 200, 404, 429.
 *
 *   node dang_nhap_quen_mk_700.js [đường 06-nhap-kho-kiem-ke.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '06-nhap-kho-kiem-ke.js');
var src = fs.readFileSync(TEP, 'utf8');
var i = src.indexOf('/* ---------- 14. Dang nhap - Tai khoan ---------- */');
var j = src.indexOf('\nasync function scrAccount() {');
if (i < 0 || j < 0) throw new Error('Không thấy màn đăng nhập trong 06-nhap-kho-kiem-ke.js');

function dung(traLoi) {
  var tai = dg.taiLieuGia();
  var root = tai.createElement('div');
  tai.body.appendChild(root);
  var goi = [];
  var g = {
    document: tai, root: root, console: console, JSON: JSON, String: String, Promise: Promise, setTimeout: setTimeout,
    h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); },
    busy: function () { }, clearFresh: function () { }, hardNavDich: function () { goi.push('vao-app'); },
    fetch: function (url, o) { goi.push(url.split('/').pop() + ' ' + o.body); return Promise.resolve({ ok: traLoi === 200, status: traLoi }); }
  };
  g.window = g;
  vm.createContext(g);
  vm.runInContext(src.slice(i, j), g);
  return { g: g, tai: tai, goi: goi };
}
function nghi() { return new Promise(function (r) { setTimeout(r, 5); }); }
function co(tai, id) { return !!tai.getElementById(id); }

(async function () {
  var kq = {};
  /* 1. Gõ email ở màn đăng nhập, bấm Quên mật khẩu?: sang màn chỉ có ô email, chưa gửi gì. */
  var a = dung(200);
  a.g.scrLogin();
  a.tai.getElementById('lgU').value = 'nhanvien@vagabond.vn';
  await a.tai.getElementById('lgFp').onclick();
  await nghi();
  kq.mo_quen = {
    o_mat_khau: co(a.tai, 'lgP'), o_email: co(a.tai, 'lgQE'), email_dien_san: a.tai.getElementById('lgQE') ? a.tai.getElementById('lgQE').value : null,
    nut_gui: co(a.tai, 'lgQGo'), nut_quay_lai: co(a.tai, 'lgQVe'), da_gui: a.goi.length
  };
  /* 2. Bấm Gửi thư: gửi đúng email, thay form bằng câu báo đã gửi, không còn ô nhập. */
  await a.tai.getElementById('lgQGo').onclick();
  await nghi();
  kq.gui = { goi: a.goi.slice(), bao: co(a.tai, 'lgQOk'), con_o_nhap: co(a.tai, 'lgQE') || co(a.tai, 'lgP') };
  /* v704 (Codex #631 UI106): máy chủ không cho biết email có tài khoản không, nên câu báo có điều kiện,
     không khẳng định đã gửi, có bước tiếp theo và nút nhập lại email. */
  var chuBao = (a.tai.getElementById('lgC') || {}).textContent || '';
  var a2chu = chuBao;
  /* DOM giả đọc chữ của thẻ trước chữ của thẻ con, nên đọc riêng câu mở đầu và email in đậm. */
  var ok = a.tai.getElementById('lgQOk'), bOk = ok && ok.querySelector('b');
  kq.cau_bao = { co_dieu_kien: !!ok && ok.textContent.indexOf('Nếu') === 0 && ok.textContent.indexOf('là email đăng nhập của một tài khoản') > 0 &&
      !!bOk && bOk.textContent === 'nhanvien@vagabond.vn',
    khang_dinh_da_gui: /Đã gửi thư|đã gửi tới/.test(chuBao), buoc_tiep: co(a.tai, 'lgQKhong'), nhap_lai: co(a.tai, 'lgQLai') };
  /* 2b. Nhập lại email: về màn lấy lại mật khẩu, giữ email vừa gõ để sửa. */
  a.tai.getElementById('lgQLai').onclick();
  kq.nhap_lai = { o_email: co(a.tai, 'lgQE'), email: a.tai.getElementById('lgQE') ? a.tai.getElementById('lgQE').value : null, o_mat_khau: co(a.tai, 'lgP') };
  a.tai.getElementById('lgQVe').onclick();
  a.tai.getElementById('lgFp').onclick && await a.tai.getElementById('lgFp').onclick();
  await nghi();
  await a.tai.getElementById('lgQGo').onclick();
  await nghi();
  /* 3. Quay lại đăng nhập: về màn đăng nhập, giữ email. */
  a.tai.getElementById('lgQVe').onclick();
  kq.quay_lai = { o_mat_khau: co(a.tai, 'lgP'), email: a.tai.getElementById('lgU') ? a.tai.getElementById('lgU').value : null };
  /* 4. Màn lấy lại mật khẩu mà ô email trống: báo, không gửi. */
  var b = dung(200);
  b.g.scrLogin('quen');
  await b.tai.getElementById('lgQGo').onclick();
  kq.trong = { goi: b.goi.length, loi: (b.tai.getElementById('lgE') || {}).textContent || '' };
  /* 5. Máy chủ (bản cũ) trả 404: báo CÙNG câu có điều kiện như 200, không lộ email có tài khoản hay không.
     429: báo chờ, giữ form. */
  var c = dung(404); c.g.scrLogin('quen');
  c.tai.getElementById('lgQE').value = 'sai@vagabond.vn';
  await c.tai.getElementById('lgQGo').onclick(); await nghi();
  var d = dung(429); d.g.scrLogin('quen');
  d.tai.getElementById('lgQE').value = 'nhanvien@vagabond.vn';
  await d.tai.getElementById('lgQGo').onclick(); await nghi();
  kq.loi = { k404_cung_cau: ((c.tai.getElementById('lgC') || {}).textContent || '') === ((a2chu || '').replace('nhanvien@vagabond.vn', 'sai@vagabond.vn')),
    k404_lo_tai_khoan: /Không có tài khoản/.test((c.tai.getElementById('lgC') || {}).textContent || ''),
    k429: d.tai.getElementById('lgE').textContent, con_form_429: co(d.tai, 'lgQE') };
  /* 6. Đăng nhập vẫn chạy như cũ. */
  var e = dung(200); e.g.scrLogin();
  e.tai.getElementById('lgU').value = 'nhanvien@vagabond.vn';
  e.tai.getElementById('lgP').value = 'mat-khau-thu';
  await e.tai.getElementById('lgGo').onclick(); await nghi();
  kq.dang_nhap = e.goi;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (er) { process.stdout.write(JSON.stringify({ loi_ca: String(er && er.message || er) })); });
