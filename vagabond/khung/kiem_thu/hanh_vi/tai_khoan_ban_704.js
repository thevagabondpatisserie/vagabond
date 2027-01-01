/* v704 (Codex #631): Codex không đọc được APPVER vì công cụ trình duyệt bị chặn DevTools, và số v= trên địa chỉ
 * không chứng minh bản đang chạy. Màn Tài khoản phải ghi số bản app và giao diện đang dùng bằng chữ trên màn.
 *
 * Ca nạp THẬT scrAccount của 06-nhap-kho-kiem-ke.js và dòng APPVER của 12-van-don.js vào DOM giả, vẽ ở hai
 * giao diện (thẻ html có hay không có lớp ui-b).
 *
 *   node tai_khoan_ban_704.js [thư mục bep]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var dg = require('./dom_gia.js');
var BEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var s06 = fs.readFileSync(path.join(BEP, '06-nhap-kho-kiem-ke.js'), 'utf8');
var s12 = fs.readFileSync(path.join(BEP, '12-van-don.js'), 'utf8');
function cat(src, ten) {
  var i = src.indexOf('\nasync function ' + ten + '(');
  if (i < 0) i = src.indexOf('\nfunction ' + ten + '(');
  if (i < 0) throw new Error('Không thấy ' + ten);
  return src.slice(i + 1, src.indexOf('\n}\n', i) + 2);
}
var dongVer = s12.slice(s12.indexOf('var APPVER'), s12.indexOf('\n', s12.indexOf('var APPVER')) + 1);
function ve(uiB) {
  var tai = dg.taiLieuGia();
  var lop = uiB ? ['ui-b'] : [];
  tai.documentElement = { classList: { contains: function (c) { return lop.indexOf(c) >= 0; } } };
  var man = tai.createElement('div');
  tai.body.appendChild(man);
  var frame = function (td, html, op) { man.innerHTML = html + ((op && op.footer) || ''); return man; };
  var h = function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;'); };
  new Function('document', 'frame', 'h', 'S', 'shortDep', 'APPNAME', 'confirmSheet', 'busy',
    /* v793: thẻ Ảnh đại diện đầu màn gọi acAnhVe, acTaiAnh (đọc ảnh qua api). */
    'var api = function () { return Promise.resolve({ anh: "" }); };\n' + ['acAnhVe', 'acDatAnh', 'acTaiAnh', 'acKyVe', 'acKyDat', 'acKyTai'].map(function (t) { return cat(s06, t); }).join('\n') +
    dongVer + cat(s06, 'scrAccount') + '; return scrAccount();')(tai, frame, h,
    { roles: ['Stock User'], me: { full_name: 'Tài khoản thử', bo_phan: '' }, user: 'thu@vagabond.test' },
    function (x) { return x; }, 'The Vagabond Pâtisserie', function () { return false; }, function () { });
  var b = tai.getElementById('acBan');
  return b ? b.textContent : null;
}
var soBan = (/var APPVER = '(\d+)'/.exec(dongVer) || [])[1];
process.stdout.write(JSON.stringify({ so_ban: soBan, moi: ve(true), cu: ve(false) }));
