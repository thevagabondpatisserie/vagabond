/* Ca kiểm HÀNH VI v830 #760 M06b: phần Phương án quảng cáo (nháp) trên màn Lãi
 * GrabFood theo luật 17 (vagabond/public/js/bep/AGENTS.md). Nạp THẬT glQcHtml,
 * glQcBanHtml và các hàm chúng gọi từ 80-chi-phi-meta.js: lời giải thích "không
 * có API" thu về một dòng và nằm DƯỚI nút Lập phương án mới; danh sách lý do chặn,
 * từ khoá, món không chọn, các bản trước đều là đếm số hoặc vài mục rồi "và ... nữa".
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/grab_qc_ly_do_830.js
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), GLJS = doc('80-chi-phi-meta.js');

function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) return '';
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
var bien = GLJS.split('\n').filter(function (d) { return /^var (GL\b|GL_|GLQ|glQc\b)/.test(d); }).join('\n');
var MA = [layHam(NEN, 'h'), layHam(NEN, 'money'), bien,
  'function ccChip(c) { return "<span>" + h(c) + "</span>"; }',
  'function ccCho(c) { return "<div>" + h(c) + "</div>"; }',
  'function ccLoi(c) { return "<div>" + h(c) + "</div>"; }',
  'function anhMon() { return "<i></i>"; }',
  'function ccNhanHang(c) { return "<b>" + h(c) + "</b>"; }',
  'function ccHang(c) { return "<div>" + c + "</div>"; }',
  'function ccNutChip(a, c) { return "<button " + a + ">" + h(c) + "</button>"; }',
  layHam(GLJS, 'glTien'), layHam(GLJS, 'glNgay'), layHam(GLJS, 'glLyDoHtml'),
  layHam(GLJS, 'glQcDong'), layHam(GLJS, 'glQcBanHtml'), layHam(GLJS, 'glQcFormHtml'), layHam(GLJS, 'glQcHtml')].join('\n');
var hop = {};
require('./quyen_vao_gia.cjs')(hop); vm.createContext(hop);
vm.runInContext(MA, hop);

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  try { ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.message)); }
}
function phanHien(html) {
  return html.replace(/<details[\s\S]*?<\/details>/g, function (k) { var m = /<summary[\s\S]*?<\/summary>/.exec(k); return m ? m[0] : ''; });
}
function chu(html) { return html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(); }

var KHONG_API = 'Grab chưa có API quảng cáo chính thức cho đối tác: API đối tác chỉ có khuyến mãi giảm giá, không có quảng cáo. Phương án chỉ là nháp.';
function ban(pb, them) {
  var b = { phien_ban: pb, tu_ngay: '2027-01-10', den_ngay: '2027-01-12', trang_thai: 'Nháp', ngan_sach_ngay: 50000, so_ngay: 3, tong_ngan_sach: 150000,
    tran_that: 0, nguong_kiem: null, nguong_so_du: null, lai_moi_don: 20000, hoa_von_don: 8, tao_luc: '2027-01-09 10:00:00', chan: [],
    noi_dung: { kich_ban: [], doi_chung: { truoc: ['2027-01-03'], sau: ['2027-01-17'] }, mon: [], mon_loai: [], tu_khoa: [] } };
  Object.keys(them || {}).forEach(function (k) { b[k] = them[k]; });
  return b;
}
function ve(q) { hop.GL.merchant = 'MC-GIA'; hop.GLQ.mo = false; vm.runInContext('glQc = ' + JSON.stringify(q) + ';', hop); return hop.glQcHtml(); }

ca('lời "không có API" thu về một dòng và nằm dưới nút Lập phương án mới', function () {
  var html = ve({ ban: [], duoc_lap: 1, khong_api: KHONG_API, tran_that: 0 });
  var nut = html.indexOf('data-glqmo'), api = html.indexOf(KHONG_API.slice(0, 20));
  dung('có nút', nut >= 0);
  dung('lời giải thích nằm dưới nút', api > nut);
  dung('phần luôn hiện không in nguyên lời giải thích: ' + chu(phanHien(html)), chu(phanHien(html)).indexOf('khuyến mãi giảm giá') < 0);
  dung('dòng bấm cao 44', /<summary[^>]*min-height:44px/.test(html));
});
ca('6 lý do chặn tạo thu về một dòng đếm số', function () {
  var chan = ['Chưa đặt ngưỡng kiểm ngân sách.', 'Chưa đặt ngưỡng số dư.', 'Trần chi thật đang 0 đ.', 'Grab không có API quảng cáo.', 'Chưa có số dư tài khoản quảng cáo.', 'Chưa có món đủ điều kiện.'];
  var hien = chu(phanHien(ve({ ban: [ban(1, { chan: chan })], duoc_lap: 1, khong_api: KHONG_API })));
  dung('không in thẳng: ' + hien, hien.indexOf('Chưa đặt ngưỡng số dư') < 0 && /6 lý do còn chặn/.test(hien));
});
ca('một lý do chặn ngắn hiện thẳng và nói rõ là đang chặn', function () {
  var hien = chu(phanHien(ve({ ban: [ban(1, { chan: ['Trần chi thật đang 0 đ.'] })], duoc_lap: 1, khong_api: KHONG_API })));
  dung(hien, hien.indexOf('Còn chặn tạo quảng cáo: Trần chi thật đang 0 đ.') >= 0);
});
ca('từ khoá, món không chọn, các bản trước: vài mục rồi "và ... nữa"', function () {
  var tk = [], loai = [], ds = [];
  for (var i = 0; i < 20; i++) tk.push('bánh số ' + i);
  for (var j = 0; j < 9; j++) loai.push({ item: 'M' + j, ten: 'Món giả ' + j, ly_do: 'Hết hàng.' });
  for (var k = 10; k > 0; k--) ds.push(ban(k));
  ds[0].noi_dung.tu_khoa = tk; ds[0].noi_dung.mon_loai = loai;
  var hien = chu(phanHien(ve({ ban: ds, duoc_lap: 1, khong_api: KHONG_API })));
  dung('từ khoá: ' + hien, hien.indexOf('bánh số 7') >= 0 && hien.indexOf('bánh số 8') < 0 && /và 12 từ nữa/.test(hien));
  dung('món không chọn', hien.indexOf('Món giả 4') >= 0 && hien.indexOf('Món giả 5') < 0 && /và 4 món nữa không chọn/.test(hien));
  dung('các bản trước', hien.indexOf('bản 7 ') >= 0 && hien.indexOf('bản 6 ') < 0 && /và các bản cũ hơn/.test(hien));
});

console.log('\n' + ket.dat + ' dat, ' + ket.hong + ' hong');
process.exit(ket.hong ? 1 : 0);
