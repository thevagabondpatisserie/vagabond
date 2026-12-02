/* #631 UI104 (v708): mở hộp chọn bằng bàn phím (ô "Dịp" của Đợt tặng quà mới) rồi phím mũi tên không đi
 * được, vì tiêu điểm vẫn nằm ở ô mở hộp bên ngoài hộp. Ca nạp hàm sheet() thật của 00-nen.js cùng hopGan().
 *
 *   node hop_mui_ten_708.js [đường 00-nen.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '00-nen.js');
var src = fs.readFileSync(TEP, 'utf8');
var mt = require('./moi_truong_hop.js').dung(src, ['sheet'], {
  vgbKhop: function (ds, q) { return !q || ds.join(' ').toLowerCase().indexOf(q) >= 0; },
  scanBarcode: function () { return Promise.resolve(null); }
});
var tai = mt.tai;
var DIP = [{ value: 'tet', label: 'Tết' }, { value: 'trung_thu', label: 'Trung thu' }, { value: 'noel', label: 'Giáng sinh' }];
var o = tai.createElement('button');
o.className = 'chon';
tai.body.appendChild(o);

function nhan(el) { return el && el.className ? (el.className + ':' + (el.textContent || '').trim()) : null; }
var kq = {};

/* 1. Hộp không ô tìm, đang chọn Tết: mở, mũi tên xuống, Enter chọn Trung thu. */
o.focus();
var chon = null;
mt.ham.sheet('Dịp tặng quà', DIP, 'tet', function (x) { chon = x.value; });
mt.xa();
kq.mo = nhan(tai.activeElement);
mt.phim(tai.activeElement, 'ArrowDown');
kq.xuong = nhan(tai.activeElement);
mt.phim(tai.activeElement, 'Enter');
mt.chayHen();
kq.chon = chon;
kq.hop_con = tai.querySelectorAll('.sh').length;

/* 2. Hộp không ô tìm, chưa chọn gì: tiêu điểm ở dòng đầu. */
o.focus();
mt.ham.sheet('Dịp tặng quà', DIP, null, function () {});
mt.xa();
kq.chua_chon = nhan(tai.activeElement);
tai.querySelectorAll('.sh').forEach(function (s) { s.remove(); });

/* 3. Hộp có ô tìm: không tự đặt tiêu điểm vào ô tìm (điện thoại bật bàn phím ảo); mũi tên xuống trong ô
   tìm đi vào dòng đầu danh sách. */
o.focus();
mt.ham.sheet('Nhà cung cấp', DIP, null, function () {}, true);
mt.xa();
kq.tim_mo = nhan(tai.activeElement);
var inp = tai.querySelector('.sh').querySelector('input');
inp.focus();
mt.phim(inp, 'ArrowDown');
kq.tim_xuong = nhan(tai.activeElement);

process.stdout.write(JSON.stringify(kq));
