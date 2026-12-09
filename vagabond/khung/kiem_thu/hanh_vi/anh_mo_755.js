/* v755 (Codex #692): báo ảnh mờ lúc tải ảnh lấy đúng mức mờ máy chủ trả (cho_kenh[k][i].mo),
 * không tự tính ngưỡng riêng. Nạp THẬT bdAnhMoTai, bdChuAnhMo, bdNhanMo, bdKenh và BD_KENH
 * từ 75-bai-dang.js. Dữ liệu vào là JSON do thu_anh_mo_755.py dựng bằng anh_cho_kenh thật.
 *
 *   node anh_mo_755.js < vao.json      in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var SRC = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '75-bai-dang.js'), 'utf8');
function layHam(ten) {
  var dau = SRC.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = SRC.indexOf('{', dau), sau = 0;
  for (var j = i; j < SRC.length; j++) {
    if (SRC[j] === '{') sau++;
    else if (SRC[j] === '}') { sau--; if (!sau) return SRC.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
function layKhai(ten) {
  var dau = SRC.indexOf('var ' + ten + ' = [');
  if (dau < 0) throw new Error('Khong thay ' + ten);
  return SRC.slice(dau, SRC.indexOf('\n];', dau) + 3);
}
var ctx = { h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); } };
vm.createContext(ctx);
vm.runInContext([layKhai('BD_KENH'), layHam('bdKenh'), layHam('bdAnhMoTai'), layHam('bdChuAnhMo'), layHam('bdNhanMo')].join('\n') +
  '\nthis.bdAnhMoTai = bdAnhMoTai; this.bdChuAnhMo = bdChuAnhMo; this.bdNhanMo = bdNhanMo;', ctx);

var vao = JSON.parse(fs.readFileSync(0, 'utf8'));
var ra = {};
Object.keys(vao).forEach(function (ten) {
  var c = vao[ten];
  var ds = c.urls.map(function (u) { return ctx.bdAnhMoTai(c.dl, u); });
  ra[ten] = { chu: ctx.bdChuAnhMo(ds), nhan: ((c.dl.bai.cho_kenh || {})[c.k] || []).map(function (a) { return ctx.bdNhanMo(a, 'left:0').replace(/<[^>]+>/g, ''); }) };
});
process.stdout.write(JSON.stringify(ra));
