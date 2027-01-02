/* v762 Màn Quảng cáo Meta: nạp THẬT các hàm vẽ thẻ và nút Áp dụng từ 80-chi-phi-meta.js.
 * Dữ liệu vào là JSON do thu_qc_meta_gio_762.py dựng bằng goi_y, gop_khung thật.
 *
 *   node qc_meta_762.js < vao.json      in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var SRC = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '80-chi-phi-meta.js'), 'utf8');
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
function layDong(ten) {
  var dau = SRC.indexOf('var ' + ten + ' = ');
  if (dau < 0) throw new Error('Khong thay ' + ten);
  return SRC.slice(dau, SRC.indexOf(';\n', dau) + 1);
}
var goi = [], hoi = [];
var ctx = {
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  ngayNgan: function (s) { return String(s || ''); },
  cp2Chip: function (a, g, c, on, so) { return '<button ' + a + '="' + g + '"' + (on ? ' aria-pressed="true"' : '') + '>' + c + (so !== undefined ? ' ' + so : '') + '</button>'; },
  cp2HangChip: function (x) { return '<div>' + x + '</div>'; },
  toast: function () {}, errMsg: function (e) { return String(e && e.message || e); },
  scrQcMeta: function () { goi.push(['ve_lai']); },
  api: function (m, a) { goi.push([m, a]); return Promise.resolve({ loi_nhan: 'ok' }); },
  xacNhan: function (m) { hoi.push(m); return Promise.resolve(ctx.__dong_y); },
  QCD: { sua: 0, d: null },
  QCM: { tab: 'gy', tk: '', loai: '', soGy: null }
};
require('./quyen_vao_gia.cjs')(ctx); vm.createContext(ctx); require('./loc_gon_that.js')(ctx);
vm.runInContext([layDong('QCG_P'), layDong('QCG_LOAI'), layDong('QCG_TT'), layDong('QCG_KQ'), layHam('qcmChipMau'), layHam('qcgChip'), layHam('qcgTr'), layHam('qcgK'),
  layHam('qcmTabs'), layHam('qcgTheCd'), layHam('qcgTheGio'), layHam('qcgTheGy'), layHam('qcgApDung'), layHam('qcgDanhDau')].join('\n') +
  '\nthis.f = { qcgTheCd: qcgTheCd, qcgTheGio: qcgTheGio, qcgTheGy: qcgTheGy, qcgApDung: qcgApDung, qcgDanhDau: qcgDanhDau, qcmTabs: qcmTabs };', ctx);

function nut(i, loai) { return { disabled: false, getAttribute: function (k) { return k === 'data-loai' ? loai : String(i); } }; }
(async function () {
  var vao = JSON.parse(fs.readFileSync(0, 'utf8')), ra = {};
  for (var ten of Object.keys(vao)) {
    var c = vao[ten];
    ctx.QCM.loai = c.loai || ''; ctx.QCM.tk = c.tk || '';
    if (c.ve) { ra[ten] = ctx.f[c.ve](c.d, c.kq || 'đơn'); continue; }
    goi.length = 0; hoi.length = 0; ctx.__dong_y = c.dong_y;
    if (c.bam === 'ap') await ctx.f.qcgApDung(nut(c.i), c.d);
    else await ctx.f.qcgDanhDau(nut(c.i, c.loai_dd), c.d);
    ra[ten] = { goi: JSON.parse(JSON.stringify(goi)), hoi: hoi.slice() };
  }
  process.stdout.write(JSON.stringify(ra));
})();
