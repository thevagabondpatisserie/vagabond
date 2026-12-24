/* v1032: phép lọc của ô tìm màn Trợ lý trả lời khách. Chạy THẬT htkCdKhop (97-hop-thu.js) với vgbKhop, vgbChuan (00-nen.js). */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function cat(tep, ten) {
  var s = fs.readFileSync(path.join(BEP, tep), 'utf8'), i = s.indexOf('\nfunction ' + ten + '(');
  if (i < 0) throw new Error('Không thấy ' + ten);
  return s.slice(i, s.indexOf('\n}\n', i) + 3);
}
var ctx = {};
vm.createContext(ctx);
vm.runInContext(cat('00-nen.js', 'vgbChuan') + cat('00-nen.js', 'vgbKhop') + cat('97-hop-thu.js', 'htkCdKhop') + cat('97-hop-thu.js', 'htkCdChu'), ctx);
var DS = [
  { ma: 'bat', muc: '', phu: '', chu: 'Bật trợ lý', loai: '', lien: '', the: 0 },
  { ma: 'cd1', muc: 'Trợ lý trả lời thế nào', phu: '', chu: 'Duyệt từng tin', loai: '', lien: 'chon', the: 1 },
  { ma: 'cd2', muc: 'Trợ lý trả lời thế nào', phu: '', chu: 'Tự động', loai: '', lien: 'chon', the: 1 },
  { ma: 'ig', muc: 'Kết nối kênh', phu: '', chu: 'Instagram Nhận Trả lời', loai: '', lien: '', the: 2 },
  { ma: 'zl', muc: 'Kết nối kênh', phu: '', chu: 'Zalo Nhận Trả lời', loai: '', lien: '', the: 2 },
  { ma: 'phuIg', muc: 'Kết nối kênh', phu: 'Instagram lấy tin từ', chu: 'Instagram lấy tin từ', loai: 'phu', lien: '', the: 2 },
  { ma: 'chonIg', muc: 'Kết nối kênh', phu: 'Instagram lấy tin từ', chu: 'Meta Pancake', loai: '', lien: '', the: 2 },
  { ma: 'luu', muc: 'Kết nối kênh', phu: 'Zalo OA', chu: 'Lưu kết nối', loai: 'luu', lien: '', the: 2 }
];
function tim(q) { var r = ctx.htkCdKhop(DS, q); return DS.filter(function (x, i) { return r[i]; }).map(function (x) { return x.ma; }).join(' '); }
function dong(chu, nguon, o) {
  return { nodeType: 1, childNodes: chu.map(function (c) { return { nodeType: 1, childNodes: [{ nodeType: 3, nodeValue: c }] }; }), querySelectorAll: function (c) { return c.indexOf('knnguon') >= 0 ? nguon : o; } };
}
var CHIP = ctx.htkCdChu(dong(['12 giờ', '24 giờ', '3 ngày'], [], []));
process.stdout.write(JSON.stringify({ chip: [ctx.vgbKhop(CHIP, '12 giờ'), ctx.vgbKhop(CHIP, '3 ngay')], o_go: ctx.htkCdChu(dong(['Tên mục'], [], [{ value: 'Giao hàng' }])),
  nguon: ctx.htkCdChu(dong(['Meta', 'Tin từ Instagram'], [{ textContent: 'Meta' }, { textContent: 'Pancake' }], [])), trong: tim('  '), ig: tim('instagram'), zalo: tim('ZALO'), muc: tim('ket noi kenh'), chon: tim('tu dong'), khong: tim('khongcogi') }));
