/* v1422: từ 20:00 bảng Kiểm bánh của Sales giấu số Còn của món chưa đếm. Nạp THẬT trang bằng phần dựng màn của
 * kiem_banh_loc_571.js (một nguồn). Chạy: node vagabond/khung/kiem_thu/hanh_vi/an_so_con_sales_1422.js   Dữ liệu giả. */
'use strict';
var fs = require('fs'), path = require('path');
var nguon = fs.readFileSync(path.join(__dirname, 'kiem_banh_loc_571.js'), 'utf8');
var het = nguon.indexOf('\nvar CA = [];');
if (het < 0) throw new Error('kiem_banh_loc_571.js đổi cấu trúc, sửa lại phép cắt');
var k = new Function('require', '__dirname', nguon.slice(0, het).replace("'use strict';", '')
  + '\nreturn {moMan: moMan, dong: dong, bangCua: bangCua, bang: bang, dung: dung};')(require, __dirname);

var AN = { an_con: 1, co_the_ban: null, da_dat: null, phat_sinh: null, don_khac: null, ten_khach_ps: '', ten_khach_khac: '' };
function mon(ma, ten, kw, an) { return Object.assign(k.dong(Object.assign({ ma_hang: ma, ten_banh: ten }, kw)), an ? AN : {}); }
var DS = function () {
  return [mon('BAEN00001', 'Bánh Giấu', { ton_d1: 5, cho_chot: 1 }, 1), mon('BAEN00002', 'Bánh Đếm Rồi', { ton_d1: 4, da_dat: 1 }), mon('BAEN00003', 'Bánh Hết', { ton_d1: 1, huy: 1 })];
};
function mo(ds) { return k.moMan({ bang: function () { return k.bangCua(ds); } }); }
function the(m, ten) { return m.tai.querySelectorAll('.kb-the').filter(function (t) { return t.textContent.indexOf(ten) >= 0; })[0]; }

(async function () {
  var m = await mo(DS()), a = the(m, 'Bánh Giấu'), b = the(m, 'Bánh Đếm Rồi');
  k.dung('dòng gọn: Chưa đếm, không số: ' + a.textContent, /Chưa đếm/.test(a.textContent) && !/null|NaN|Hết|Còn bán/.test(a.textContent));
  k.bang('ô số của dòng gọn', [a, b].map(function (t) { return t.querySelector('.kb-gon').querySelector('u').textContent; }).join('|'), '·|3');
  k.dung('đầu màn nói vì sao', /Số Còn hiện sau khi đếm từng món/.test(m.tai.getElementById('kb-luc').textContent));
  a.querySelector('[data-mo]').click(); a = the(m, 'Bánh Giấu');
  k.dung('mở thẻ: câu nhắc, không ô đơn: ' + a.textContent, /Đếm món này xong thì hiện số Còn/.test(a.textContent) && !/null|NaN|Đã đặt|Phát sinh/.test(a.textContent));
  k.dung('số người gõ vẫn sửa được', /Khách chờ 1/.test(a.textContent));
  var nut = m.tai.querySelectorAll('[data-loc]').filter(function (x) { return x.getAttribute('data-loc') === 'tt'; })[0];
  nut.click();
  var dem = ['con', 'het', 'dem'].map(function (v) { return m.tai.querySelectorAll('[data-chon="' + v + '"]')[0].textContent.replace(/\s+/g, ''); });
  k.bang('bộ lọc', dem.join('|'), 'Cònbán1|Hết1|Chưađếm1');
  m = await mo([DS()[1]]);
  k.dung('không món nào giấu thì không có câu nhắc', !/sau khi đếm/.test(m.tai.getElementById('kb-luc').textContent));
  console.log('DAT an_so_con_sales_1422');
})().catch(function (e) { console.log('HONG ' + (e && e.stack || e)); process.exit(1); });
