/* Ca kiểm HÀNH VI v750: nút Chấm công lớn đầu phân hệ Nhân sự (02-trang-chu.js, scrNhom).
 *
 * Anh Việt 08/12/2026: "chuyển nút Chấm công lên đầu và làm thật to, nổi bật, có người già trong
 * công ty". Nạp THẬT scrNhom, vgbChiaNhom, vgbNutChamCong; khung màn giả ghi lại HTML được vẽ.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/nut_cham_cong_750.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var SRC = fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', '02-trang-chu.js'), 'utf8');
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
var HAM = ['vgbChiaNhom', 'vgbNutChamCong', 'scrNhom'].map(function (t) { return layHam(SRC, t); }).join('\n');

function o(k, ten) { return { html: '<div class="row" data-go="' + k + '">' + ten + '</div>' }; }
function ve(nh, hub) {
  var ra = {};
  var g = {
    btbKhoi: function () { return ""; }, btbBam: function () { return false; }, btbTai: function () {}, VGB_HUB: hub, VGB_NHOM_CO_TIM: {}, root: {}, ra: ra,
    dyKhoiNs: function () { return '<div id="dyKhoi"></div>'; }, dyKhoiTai: function () {}, dyKhoiBam: function () { return 0; }, /* v1231 khối đơn chờ duyệt, kiểm ở khoa_app_1231.js */
    vgbCss: function () {}, vgbUiB: function () { return false; },
    h: function (s) { return String(s == null ? '' : s); },
    frame: function (t, html) { ra.t = t; ra.html = html; return {}; },
    document: { getElementById: function () { return null; } }
  };
  vm.runInNewContext(HAM, g, { filename: '02-trang-chu.js' });
  g.scrNhom(nh);
  return ra;
}
var NS = { k: 'NS', ten: 'Nhân sự', keys: ['TD', 'NSNV', 'NSMOI', 'NSCC', 'NSCD'] };

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  try { ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function dem(s, x) { return s.split(x).length - 1; }

ca('Nhân sự có ô Chấm công: nút lớn đứng TRƯỚC mọi ô khác, bấm vào đúng màn Chấm công', function () {
  var r = ve(NS, { TD: o('TD', 'Tuyển dụng'), NSNV: o('NSNV', 'Nhân viên'), NSMOI: o('NSMOI', 'Mời nhân viên'), NSCC: o('NSCC', 'Chấm công'), NSCD: o('NSCD', 'Cài đặt') });
  var nut = r.html.indexOf('data-go="NSCC"');
  dung('có nút', nut >= 0);
  dung('trước Tuyển dụng', nut < r.html.indexOf('data-go="TD"'));
  dung('đứng đầu màn', r.html.indexOf('<button') === 0);
});

ca('nút lớn: cao từ 112 điểm, chữ Chấm công từ 26 điểm, có dòng phụ', function () {
  var r = ve(NS, { TD: o('TD', 'Tuyển dụng'), NSCC: o('NSCC', 'Chấm công') });
  var cao = +(r.html.match(/min-height:(\d+)px/) || [])[1];
  var chu = +(r.html.match(/font-size:(\d+)px;font-weight:800/) || [])[1];
  dung('cao ' + cao, cao >= 112);
  dung('chữ ' + chu, chu >= 26);
  dung('dòng phụ', r.html.indexOf('Bấm để vào ca, ra ca') >= 0);
});

ca('ô Chấm công không lặp lại trong danh sách bên dưới', function () {
  var r = ve(NS, { TD: o('TD', 'Tuyển dụng'), NSCC: o('NSCC', 'Chấm công') });
  dung('một lần', dem(r.html, 'data-go="NSCC"') === 1);
  dung('không có dòng row NSCC', r.html.indexOf('class="row" data-go="NSCC"') < 0);
});

ca('người chỉ có Chấm công: màn chỉ có nút lớn, không có thẻ rỗng', function () {
  var r = ve(NS, { NSCC: o('NSCC', 'Chấm công') });
  dung('có nút', r.html.indexOf('data-go="NSCC"') >= 0);
  dung('không thẻ rỗng', r.html.indexOf('<div class="card"></div>') < 0);
});

ca('chưa có chấm công (không có ô NSCC): không vẽ nút lớn', function () {
  var r = ve(NS, { TD: o('TD', 'Tuyển dụng') });
  dung('không nút', r.html.indexOf('NSCC') < 0);
});

ca('phân hệ khác có ô NSCC (ví dụ Của tôi) giữ nguyên dạng dòng, không nút lớn', function () {
  var r = ve({ k: 'TOI', ten: 'Của tôi', keys: ['NSCC', 'TD'] }, { TD: o('TD', 'Tuyển dụng'), NSCC: o('NSCC', 'Chấm công') });
  dung('dòng thường', r.html.indexOf('class="row" data-go="NSCC"') >= 0);
  dung('không button', r.html.indexOf('<button') < 0);
});

/* v786 (anh Việt 11/12/2026): đồng hồ lệch khỏi tâm vòng tròn và nền tối, chữ bị đổi màu mực. */
var UIB = fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', '81-ui-b.js'), 'utf8');
function nutLon() {
  var r = ve(NS, { TD: o('TD', 'Tuyển dụng'), NSCC: o('NSCC', 'Chấm công') });
  return r.html.slice(0, r.html.indexOf('</button>') + 9);
}

ca('v786 đồng hồ vẽ bằng SVG, không còn emoji để máy quét giao diện mới thay và thêm lề lệch tâm', function () {
  var n = nutLon();
  dung('có svg', n.indexOf('<svg') >= 0);
  dung('không emoji ngoài BMP: ' + (n.match(/[\uD800-\uDBFF][\uDC00-\uDFFF]/g) || []).join(''), !/[\uD800-\uDBFF][\uDC00-\uDFFF]/.test(n));
  dung('không ký hiệu emoji đồng hồ', !/[⌚⏰-⏳]/.test(n));
  var dia = n.match(/<span aria-hidden="true" style="([^"]*)">\s*<svg/);
  dung('svg nằm thẳng trong đĩa tròn', !!dia);
  dung('đĩa canh giữa hai chiều', /display:flex/.test(dia[1]) && /align-items:center/.test(dia[1]) && /justify-content:center/.test(dia[1]));
  dung('svg display:block (không lệch đường chữ)', /<svg[^>]*style="display:block"/.test(n));
});

ca('v786 nền sáng, không dùng mã màu mà giao diện mới tự đổi chữ (đọc thẳng danh sách trong 81-ui-b.js)', function () {
  var n = nutLon();
  var ma = {};
  (UIB.match(/\[style\*="(?:background:\s?)?(#[0-9a-fA-F]{3,6})"\]/g) || []).forEach(function (x) { ma[x.match(/#[0-9a-fA-F]{3,6}/)[0].toLowerCase()] = 1; });
  dung('đọc được danh sách mã bị đổi (' + Object.keys(ma).length + ')', Object.keys(ma).length >= 4 && ma['#14b8a6']);
  var style = (n.match(/^<button[^>]*style="([^"]*)"/) || [])[1].toLowerCase();
  Object.keys(ma).forEach(function (m) { dung('nút còn mã ' + m, style.indexOf(m) < 0); });
  /* Nền sáng: mọi màu hex trong nền có độ sáng tương đối từ 0,4. */
  var nen = (style.match(/background:([^;]*)/) || [])[1];
  (nen.match(/#[0-9a-f]{6}/g) || []).forEach(function (hx) {
    var c = [1, 3, 5].map(function (i) { var v = parseInt(hx.substr(i, 2), 16) / 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    var L = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    dung('nền ' + hx + ' tối (L=' + L.toFixed(2) + ')', L >= 0.4);
  });
  dung('chữ màu mực', /color:#121619/.test(style));
});

console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
process.exit(ket.hong ? 1 : 0);
