/* v768: chụp và đo màn Hoá đơn mua vào với chip Chữ ký CQT, nút Tải XML, chip Thiếu chữ ký.
 * Chạy ĐÚNG mã scrHdMua, mkBangHd, hdTepNhan, hdChuKy của 16-mua-hang.js cùng khuôn danh
 * sách 15-khuon-danh-sach.js, CSS nền của app, API giả lập. Dữ liệu giả.
 *
 * Đo: không cuộn ngang ở 390 px; nút, chip trong danh sách cao từ 44 điểm; chữ từ 13 điểm.
 * Bấm Tải XML gọi đúng vagabond.chu_ky_cqt.tai_xml với mã tờ của dòng.
 * Chạy: node cong_cu/chup_chu_ky_768.cjs /thu/muc/anh
 * Mã trả 0: đạt; 1: có số đo hỏng; 2: thiếu Playwright/Chromium.
 */
'use strict';
var fs = require('fs'), path = require('path');
var GOC = path.resolve(__dirname, '..'), BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
var RA = process.argv[2] || '/tmp';
var pw;
try { pw = require('playwright'); } catch (e) { console.log('THIẾU Playwright, chưa đo được'); process.exit(2); }
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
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
var NEN = doc('00-nen.js'), MUA = doc('16-mua-hang.js');
var a = NEN.indexOf('var CSS = `') + 'var CSS = `'.length, CSS = NEN.slice(a, NEN.indexOf('`;', a));
var HAM = ['h', 'money'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' +
  layHam(doc('13-khuyen-mai.js'), 'kmHangChip') + '\n' + layHam(doc('09-tinh-tien-quay.js'), 'posChipNut') + '\n' +
  ['ngayNgan', 'mkNhacCat', 'mkOTim', 'mkChipNgay', 'mkChipNhom'].map(function (t) { return layHam(doc('15-khuon-danh-sach.js'), t); }).join('\n') + '\n' +
  'var ktMuaNhom = "", ktMuaNgay = 60, ktMuaTim = "";\n' +
  ['mkBangHd', 'hdTepNhan', 'hdChuKy', 'hdHopThu', 'scrHdMua'].map(function (t) { return layHam(MUA, t); }).join('\n');
var NHOM = [
  { k: '', ten: 'Tất cả', ic: '📋' }, { k: 'nhap', ten: 'Chưa ghi sổ', ic: '📝' }, { k: 'qua_han', ten: 'Quá hạn trả', ic: '🔴' },
  { k: 'con_no', ten: 'Còn nợ', ic: '📒' }, { k: 'da_tra', ten: 'Đã trả xong', ic: '✅' }, { k: 'da_sua', ten: 'Đã sửa', ic: '✏️' },
  { k: 'thieu_ky', ten: 'Thiếu chữ ký', ic: '🏛️' }, { k: 'huy', ten: 'Đã huỷ', ic: '✖️' }];
function dong(so, ncc, tt, tep) {
  return Object.assign({ name: 'HDM-26-12-0' + so, supplier_name: ncc, posting_date: '2026-12-0' + (so % 9 + 1), bill_no: String(1200 + so),
    docstatus: 1, outstanding_amount: 1080000, due_date: '2026-12-20', grand_total: 1080000, custom_minvoice_id: 'MI-GIA-' + so,
    vgb_chu_ky_cqt: tt, tep_xml: '', tep_pdf: '/private/files/HDDT-gia.pdf', tep_ly_do: '' }, tep || {});
}
var DS = [
  dong(1, 'Công ty Bơ Sữa Giả', 'Chưa có XML', { tep_ly_do: 'Thư chỉ có đường dẫn, tải hoá đơn về đính tay' }),
  dong(2, 'Công ty Bao Bì Giả', 'Có chữ ký CQT', { tep_xml: '/private/files/XMLHD-gia.xml' }),
  dong(3, 'Cửa hàng Trái Cây Giả', 'Máy tính tiền, có mã CQT', { tep_xml: '/private/files/XMLHD-gia2.xml' }),
  dong(4, 'Hộ kinh doanh Giả', 'Không mã, không cần ký CQT', { tep_xml: '/private/files/XMLHD-gia3.xml' }),
  dong(5, 'Công ty Hoá Chất Giả', 'Thiếu chữ ký CQT', { tep_xml: '/private/files/XMLHD-gia4.xml' }),
  dong(6, 'Công ty Mới Giả', null)];
var STUB = [
  'var root = document.getElementById("vgb"); window.goiApi = [];',
  'function frame(t, html, o) { root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>"; return document.getElementById("vgbBody"); }',
  'var DS = ' + JSON.stringify(DS) + ', NHOM = ' + JSON.stringify(NHOM) + ';',
  'function api(m, a) { window.goiApi.push([m, a]); if (m === "vagabond.ke_toan.ds_hoa_don_mua") return Promise.resolve({ hd: DS, tong: 6480000, tong_dong: 6, tu: "2026-10-11", den: "2026-12-10", nhom: NHOM, dem: { "": 6, con_no: 6, thieu_ky: 2, da_sua: 0 }, hop_thu: { quyen: 0 } });',
  '  if (m === "vagabond.chu_ky_cqt.tai_xml") return Promise.resolve({ ok: 1, tt: "Có chữ ký CQT", keo: 1, loi: "" }); return Promise.reject(new Error("API giả lập thiếu " + m)); }',
  'function go(f) { return f(); } function busy() {} function toast(m) { window.daBao = m; } function baoTin(m) { window.daBao = m; }',
].join('\n');

async function chay() {
  var b;
  try { b = await pw.chromium.launch({ executablePath: process.env.CHROMIUM || undefined }); }
  catch (e) { console.log('THIẾU Chromium: ' + e.message.split('\n')[0]); process.exit(2); }
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  await trang.evaluate(function () { return scrHdMua(); });
  await trang.waitForTimeout(300);
  var kq = await trang.evaluate(function () {
    var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [] };
    var goc = Array.prototype.slice.call(document.querySelectorAll('.shi'));
    function trong(n) { return goc.some(function (g) { return g.contains(n); }); }
    Array.prototype.slice.call(document.querySelectorAll('.shi button, .shi a, .shi span')).filter(function (n) {
      return /min-height:\s*44px/.test(n.getAttribute('style') || '') || n.tagName === 'BUTTON';
    }).forEach(function (n) {
      var rc = n.getBoundingClientRect();
      if (rc.width && rc.height < 43.5) r.nhoNut.push((n.textContent || '').trim().slice(0, 30) + ' ' + Math.round(rc.height));
    });
    var tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) {
      var t = tw.currentNode, s = (t.nodeValue || '').trim();
      if (!s || !t.parentElement || !trong(t.parentElement)) continue;
      if (!t.parentElement.closest('[data-hdxml], [data-hdtep]') && !/Chữ ký|ký CQT|XML|máy tính tiền|không mã|Máy tính tiền|HĐ không mã|Chưa kiểm/.test(t.parentElement.textContent)) continue;
      var px = parseFloat(getComputedStyle(t.parentElement).fontSize);
      if (px < 12.95 && t.parentElement.getBoundingClientRect().width) r.nhoChu.push(s.slice(0, 24) + ' ' + px);
    }
    r.chip = Array.prototype.map.call(document.querySelectorAll('[data-ktmnhom]'), function (x) { return x.textContent.trim(); });
    r.nut = Array.prototype.map.call(document.querySelectorAll('[data-hdxml]'), function (x) { return x.getAttribute('data-hdxml'); });
    r.chuKy = Array.prototype.map.call(document.querySelectorAll('.shi'), function (x) { return x.innerText.replace(/\s+/g, ' '); });
    return r;
  });
  if (kq.tran) hong.push('cuộn ngang ở 390 px');
  if (kq.nhoNut.length) hong.push('nút, chip thấp hơn 44: ' + kq.nhoNut.join(' | '));
  if (kq.nhoChu.length) hong.push('chữ dưới 13: ' + kq.nhoChu.join(' | '));
  if (!kq.chip.some(function (c) { return /Thiếu chữ ký 2/.test(c); })) hong.push('thiếu chip Thiếu chữ ký có đếm: ' + kq.chip.join(' | '));
  var mong = ['HDM-26-12-01', 'HDM-26-12-05', 'HDM-26-12-06'];
  if (JSON.stringify(kq.nut) !== JSON.stringify(mong)) hong.push('nút Tải XML phải đúng ở tờ chưa đủ: ' + JSON.stringify(kq.nut));
  [['HDM-26-12-02', 'Có ký CQT'], ['HDM-26-12-03', 'Máy tính tiền'], ['HDM-26-12-04', 'HĐ không mã'], ['HDM-26-12-05', 'Thiếu ký CQT'],
    ['HDM-26-12-06', 'Chưa kiểm ký']].forEach(function (p) {
    var d = kq.chuKy.filter(function (x) { return x.indexOf(p[0]) >= 0; })[0] || '';
    if (d.indexOf(p[1]) < 0) hong.push(p[0] + ' thiếu chip ' + p[1]);
  });
  await trang.screenshot({ path: path.join(RA, '768-1-hoa-don-mua.png') });
  await trang.evaluate(function () { document.querySelectorAll('.shi')[3].scrollIntoView(); });
  await trang.screenshot({ path: path.join(RA, '768-2-hoa-don-mua-duoi.png') });
  await trang.click('[data-hdxml="HDM-26-12-01"]');
  await trang.waitForTimeout(300);
  var goi = await trang.evaluate(function () { return { api: window.goiApi.filter(function (x) { return x[0].indexOf('tai_xml') >= 0; }), bao: window.daBao }; });
  if (JSON.stringify(goi.api) !== JSON.stringify([['vagabond.chu_ky_cqt.tai_xml', { ten: 'HDM-26-12-01' }]])) hong.push('bấm Tải XML gọi sai: ' + JSON.stringify(goi.api));
  if (!/Có chữ ký CQT/.test(goi.bao || '')) hong.push('bấm Tải XML không báo kết quả: ' + goi.bao);
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.join(' | '));
  console.log(hong.length ? 'HỎNG:\n- ' + hong.join('\n- ') : 'ĐẠT: 6 dòng, chip Thiếu chữ ký có đếm, 3 nút Tải XML, 390 px không tràn, nút từ 44, chữ từ 13.');
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('LỖI: ' + e.message); process.exit(1); });
