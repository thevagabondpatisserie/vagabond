/* v1389 Khối Đề xuất tháng: nạp THẬT các hàm qcgThang* từ 80-chi-phi-meta.js, máy chủ giả.
 *   node de_xuat_thang_qc_1389.js      in JSON kết quả
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var SRC = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '80-chi-phi-meta.js'), 'utf8');
function layHam(ten) {
  var dau = SRC.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  for (var i = SRC.indexOf('{', dau), sau = 0, j = i; j < SRC.length; j++) {
    if (SRC[j] === '{') sau++;
    else if (SRC[j] === '}' && !--sau) return SRC.slice(dau, j + 1);
  }
}
function layDong(ten) { var dau = SRC.indexOf('var ' + ten + ' = '); return SRC.slice(dau, SRC.indexOf(';\n', dau) + 1); }
var goi = [], hoi = [], bao = [], khoi = { innerHTML: '' }, oChu = { value: '' };
var ctx = {
  h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  ngayNgan: String, errMsg: function (e) { return e.message; }, toast: function (m) { bao.push(m); }, vgbVeGiuO: function (g, html) { g.innerHTML = html; },
  cp2HangChip: function (x) { return x; },
  cp2Chip: function (a, g, c, on) { return '<button ' + a + '="' + g + '"' + (on ? ' aria-pressed="true"' : '') + '>' + c + '</button>'; },
  xacNhan: function (m) { hoi.push(m); return Promise.resolve(ctx.dongY); },
  api: function (m, a) { goi.push([m.split('.').pop(), a]); return ctx.tra(m.split('.').pop(), a); },
  document: { getElementById: function (i) { return i === 'qcgThang' ? khoi : i === 'qcgDxChu' && khoi.innerHTML.indexOf('qcgDxChu') > 0 ? oChu : null; }, querySelectorAll: function () { return []; } }
};
vm.createContext(ctx);
vm.runInContext(['QCG_P', 'QCG_TT', 'QCD'].map(layDong).concat(['qcmChipMau', 'qcgChip', 'qcgTenThang', 'qcgThangHtml', 'qcgThangNut', 'qcgThangVe', 'qcgThangTai', 'qcgThangBam'].map(layHam)).join('\n'), ctx);
function nut(o) { return { disabled: false, getAttribute: function (k) { return o[k]; } }; }
function bam(viec, them) { return ctx.qcgThangBam(nut(Object.assign({ 'data-qcgdx': viec }, them))); }
function bo(sua, viec) {
  return { thang: '2027-01', thang_nay: '2027-01', cac_thang: ['2026-12', '2027-01', '2027-02'], duoc_sua: sua, luc: 'L1', noi_dung: viec.map(function (v) { return v.tieu_de; }).join('\n'), viec: viec };
}
var A = { ma: 'thang:a', tieu_de: 'Giảm <b>mẫu</b>', ly_do: 'Giá cao' }, B = { ma: 'thang:b', tieu_de: 'Tăng mẫu', ly_do: '', trang_thai: { loai: 'Đã chỉnh', luc: '2027-01-02 09:30' } };
(async function () {
  var ra = {};
  ctx.tra = function () { return Promise.resolve(bo(1, [A, B])); };
  await ctx.qcgThangTai(); ra.sua_duoc = khoi.innerHTML;
  ctx.tra = function () { return Promise.resolve(bo(0, [A, B])); };
  await ctx.qcgThangTai(); ra.chi_xem = khoi.innerHTML;
  ctx.tra = function () { return Promise.resolve(bo(0, [])); };
  await ctx.qcgThangTai(); ra.rong = khoi.innerHTML;
  ctx.tra = function () { return Promise.reject(new Error('Mất mạng')); };
  await ctx.qcgThangTai(); ra.loi = khoi.innerHTML;
  // Đã chỉnh: gửi đúng mã, chỉ đọc lại khối.
  ctx.tra = function () { return Promise.resolve(bo(1, [A, B])); };
  await ctx.qcgThangTai(); goi.length = 0;
  await bam('dd', { 'data-i': '0', 'data-loai': 'Đã chỉnh' }); ra.danh_dau = goi.slice();
  // Sửa: chữ đang gõ còn nguyên khi vẽ lại màn, khi lưu lỗi.
  await bam('sua'); ra.o_sua = khoi.innerHTML;
  oChu.value = 'Việc mới | Vì sao'; oChu.oninput(); goi.length = 0;
  await ctx.qcgThangTai(); ra.quay_lai = { goi: goi.slice(), html: khoi.innerHTML };
  ctx.dongY = false; await bam('huy'); ra.huy_khong = { hoi: hoi.slice(), sua: ctx.QCD.sua };
  ctx.tra = function () { return Promise.reject(new Error('Có người vừa sửa')); };
  await bam('luu'); ra.luu_loi = { sua: ctx.QCD.sua, chu: ctx.QCD.chu, bao: bao.slice(-1)[0], goi: goi.slice() };
  hoi.length = 0; goi.length = 0; oChu.value = ' '; oChu.oninput();
  await bam('luu'); ra.xoa_het = { hoi: hoi.slice(), goi: goi.slice() };
  oChu.value = 'Việc mới'; oChu.oninput();
  ctx.tra = function () { return Promise.resolve(bo(1, [A])); };
  await bam('luu'); ra.luu_xong = { sua: ctx.QCD.sua, html: khoi.innerHTML };
  // Đổi tháng nhanh: trả lời đến muộn của tháng cũ bị bỏ.
  var cho = []; ctx.tra = function (m, a) { return new Promise(function (r) { cho.push([a.thang, r]); }); };
  var p1 = bam('thang', { 'data-thang': '2026-12' }), p2 = bam('thang', { 'data-thang': '2027-02' });
  cho[1][1](Object.assign(bo(1, []), { thang: '2027-02' })); cho[0][1](Object.assign(bo(1, [A]), { thang: '2026-12' }));
  await p1; await p2; ra.doi_thang = ctx.QCD.d.thang;
  process.stdout.write(JSON.stringify(ra));
})().catch(function (e) { console.error(e); process.exit(1); });
