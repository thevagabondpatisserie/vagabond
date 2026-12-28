/* Ca kiểm HÀNH VI v829 #760 M06a: lý do trên màn Lãi GrabFood theo luật 17
 * (vagabond/public/js/bep/AGENTS.md). Nạp THẬT glDanhGiaHtml, glDsHtml và các
 * hàm chúng gọi từ 80-chi-phi-meta.js, đưa một đợt quảng cáo dài có nhiều lý
 * do, đọc HTML ra: phần luôn hiện chỉ là một dòng đếm số, bấm mới mở, mở ra
 * cũng chỉ in vài mục đầu rồi "và N nữa". Lý do ngắn duy nhất vẫn hiện thẳng.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/grab_ly_do_829.js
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
var bien = GLJS.split('\n').filter(function (d) { return /^var (GL\b|GL_)/.test(d); }).join('\n');
var MA = [layHam(NEN, 'h'), layHam(NEN, 'money'), 'function ccChip(c) { return "<span>" + h(c) + "</span>"; }', bien,
  layHam(GLJS, 'glTien'), layHam(GLJS, 'glNgay'), layHam(GLJS, 'glLyDoHtml'),
  layHam(GLJS, 'glDanhGiaHtml'), layHam(GLJS, 'glDsHtml')].join('\n');
var hop = {};
require('./quyen_vao_gia.cjs')(hop); vm.createContext(hop);
vm.runInContext(MA, hop);

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  try { ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.message)); }
}
/* Phần luôn hiện: bỏ thân mọi <details> nhưng giữ dòng <summary>. */
function phanHien(html) {
  return html.replace(/<details[\s\S]*?<\/details>/g, function (k) { var m = /<summary[\s\S]*?<\/summary>/.exec(k); return m ? m[0] : ''; });
}
function chu(html) { return html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(); }
function lyDoNgay(n) {
  var a = [];
  for (var i = 0; i < n; i++) a.push('Ngày ' + (i + 1) + '/12 thiếu ngày đối chứng cùng thứ đủ dữ liệu nên chưa so được.');
  return a;
}

ca('đợt dài chưa đánh giá được: 30 lý do thu về một dòng đếm số', function () {
  var ly = lyDoNgay(30);
  var html = hop.glDanhGiaHtml({ tin_cay: 'Thấp', ngay_chay: ['2026-11-01', '2026-11-30'], ly_do: ly });
  var hien = chu(phanHien(html));
  dung('phần luôn hiện không được in lý do: ' + hien, hien.indexOf('thiếu ngày đối chứng') < 0);
  dung('phải có dòng đếm 30: ' + hien, /30 lý do/.test(hien));
  var mo = (/<details[\s\S]*<\/details>/.exec(html) || [''])[0];
  dung('mở ra chỉ in tối đa 8 mục', (mo.match(/<li>/g) || []).length <= 8);
  dung('mở ra có "và N nữa": ' + chu(mo), /và 22 lý do nữa/.test(chu(mo)));
  dung('dòng bấm cao ít nhất 44', /<summary[^>]*min-height:44px/.test(html));
});
ca('đợt đã đánh giá: lưu ý dài cũng thu gọn', function () {
  var html = hop.glDanhGiaHtml({ tin_cay: 'Vừa', ngay_chay: ['2026-11-01'], tang_don: 3, so_don_chay: 10, so_don_nen: 7,
    don_quy_nguon: null, lai_tang_truoc_qc: 1, lai_sau_tiem_chiu: 1, lai_neu_tu_tra: 1, qc_tiem_chiu: 1, chi_phi_moi_don_tang: 1, hoa_von_don: 1, ly_do: lyDoNgay(12) });
  var hien = chu(phanHien(html));
  dung('không in thẳng 12 lý do', hien.indexOf('thiếu ngày đối chứng') < 0 && /12 lưu ý/.test(hien));
});
ca('lý do ngắn duy nhất vẫn hiện thẳng, không bắt bấm', function () {
  var html = hop.glDanhGiaHtml({ tin_cay: 'Thấp', ngay_chay: ['2026-11-01'], ly_do: ['Chưa có ngày đối chứng.'] });
  dung('hiện thẳng', chu(phanHien(html)).indexOf('Chưa có ngày đối chứng.') >= 0 && html.indexOf('<details') < 0);
});
ca('từng ngày: nhiều lý do trong một ngày thu về một dòng', function () {
  var r = { ngay: '2026-11-03', trang_thai: 'Chưa đủ dữ liệu', chu_tt: 'y', so_don: 4, thuc_nhan_don: 1, gia_von: 1, lai_truoc_qc: 1, qc_cp: 0,
    do_phu: 50, so_don_du: 2, ly_do: lyDoNgay(5).join('\n') };
  var html = hop.glDsHtml({ dong: [r] });
  var hien = chu(phanHien(html));
  dung('không in thẳng: ' + hien, hien.indexOf('thiếu ngày đối chứng') < 0 && /5 lý do/.test(hien));
});
ca('từng ngày: một lý do dài cũng chỉ một dòng bấm', function () {
  var r = { ngay: '2026-11-04', trang_thai: 'Thiếu báo cáo', chu_tt: 'r', ly_do: 'Báo cáo Grab của ngày này đã bị từ chối ở màn Đối soát nhà cung cấp nên số đã tính trước không còn căn cứ, chờ báo cáo mới.' };
  var hien = chu(phanHien(hop.glDsHtml({ dong: [r] })));
  dung('không in thẳng lý do dài: ' + hien, hien.indexOf('đã bị từ chối') < 0 && /Xem lý do/.test(hien));
});

console.log('\n' + ket.dat + ' dat, ' + ket.hong + ' hong');
process.exit(ket.hong ? 1 : 0);
