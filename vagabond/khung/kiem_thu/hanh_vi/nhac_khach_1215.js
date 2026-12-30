/* v1219: mục Nhắn lại khách hỏi dở của Cài đặt trợ lý, chạy hàm thật trong 97-hop-thu.js.
 *   node nhac_khach_1215.js '<JSON nhac_khach_thuan.cho_man>'     in JSON {tên: [được, mong]} */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var src = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js'), 'utf8');
function cat(ten) {
  var i = src.indexOf('\nfunction ' + ten + '(');
  if (i < 0) throw new Error('Không thấy hàm ' + ten);
  return src.slice(i + 1, src.indexOf('\n}\n', i) + 3);
}
var ctx = { JSON: JSON, h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }, htkIc: function () { return ''; }, htkTt: function (m, c) { return '<i>' + c + '</i>'; } };
vm.createContext(ctx);
vm.runInContext(['htkNhanLaiTin', 'htkNhanLaiHtml', 'htkNhanLaiGoi', 'htkNhanPhu'].map(cat).join('\n'), ctx);
var k = JSON.parse(process.argv[2]), kq = {};
function dem(s, re) { return (s.match(re) || []).length; }
k.bat = 0; k.nhom[0].so = { gui: 5, lai: 3, don: 1 };
var c = { goi_y_bat: 0, nhan_lai: k }, tat = ctx.htkNhanLaiHtml(c, true);
kq['tắt chung: công tắc nhóm khoá'] = [dem(tat, /data-nlnhom="[^"]*" disabled/g), 7];
kq['tắt chung: công tắc chung vẫn bấm được'] = [/data-nlbat disabled/.test(tat), false];
k.bat = 1;
var bat = ctx.htkNhanLaiHtml(c, true);
kq['bật chung: công tắc nhóm mở'] = [dem(bat, /data-nlnhom="[^"]*" disabled/g), 0];
kq['nút sửa đủ 11 câu'] = [dem(bat, /data-nlsua=/g), 11];
kq['nhắc bật Gợi ý'] = [bat.indexOf('Gợi ý cho Sales đang tắt') > 0, true];
kq['số tuần'] = [bat.indexOf('đã gửi 5, khách nhắn lại 3, có đơn 1') > 0, true];
kq['người chỉ xem: mọi nút khoá'] = [[dem(ctx.htkNhanLaiHtml(c, false), /disabled/g), dem(ctx.htkNhanLaiHtml(c, false), /data-nlsua/g)], [8, 0]];
ctx.htkNhanLaiTin(c)[0].chu = 'Chữ mới'; k.nhom[1].bat = 0;
var g = ctx.htkNhanLaiGoi(c);
kq['gói gửi'] = [[g.bat, g.nhom.hoi_gia.chu['1'], g.nhom.hoi_gia.bat, g.nhom.chua_size.bat, Object.keys(g.nhom.phi_giao.chu)], [1, 'Chữ mới', 1, 0, ['1']]];
kq['máy chủ cũ chưa có mục này'] = [[ctx.htkNhanLaiHtml({}, true), ctx.htkNhanLaiGoi({}) === undefined], ['', true]];
kq['chip trên dòng khách'] = [ctx.htkNhanPhu({ cho_nhac: 1, co_du_thao: 1 }), '<i>Nên nhắn lại</i>'];
console.log(JSON.stringify(kq));
