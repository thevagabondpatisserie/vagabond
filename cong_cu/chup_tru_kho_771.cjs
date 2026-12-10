/* v771: chụp và đo màn Hoá đơn chưa trừ kho khi nhóm có hơn 500 tờ (Khải 10/12/2026).
 * Chạy ĐÚNG scrTruKho, tkNhacCat của 49-tru-kho-bu.js cùng thanh công cụ chung
 * 15-khuon-danh-sach.js, CSS nền của app, API giả lập. Dữ liệu giả.
 *
 * Đo: không cuộn ngang ở 390 px; nút Xem thêm, nút Excel cao từ 44 điểm, chữ khối báo từ 13 điểm;
 * nút Excel ghi đủ 1234; bấm Xem thêm xin so = số thẻ đang hiện + 500.
 * Chạy: node cong_cu/chup_tru_kho_771.cjs /thu/muc/anh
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
var NEN = doc('00-nen.js');
var a = NEN.indexOf('var CSS = `') + 'var CSS = `'.length, CSS = NEN.slice(a, NEN.indexOf('`;', a));
var HAM = ['h', 'money'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' +
  layHam(doc('13-khuyen-mai.js'), 'kmHangChip') + '\n' + layHam(doc('09-tinh-tien-quay.js'), 'posChipNut') + '\n' +
  doc('15-khuon-danh-sach.js') + '\n' + doc('49-tru-kho-bu.js');
var CHANG = [{ k: 'cho', ten: 'Chưa trừ kho', ic: '📦' }, { k: 'kho_du', ten: 'Kho đủ để trừ bù', ic: '✅' },
  { k: 'kho_mot_phan', ten: 'Kho đủ một phần', ic: '🟠' }, { k: 'kho_het', ten: 'Kho chưa có hàng', ic: '⛔' },
  { k: 'mot_phan', ten: 'Đã trừ một phần', ic: '📦' }, { k: 'go_tay', ten: 'Phiếu bù bị gỡ tay', ic: '✋' },
  { k: 'da_tru_bu', ten: 'Đã trừ bù', ic: '🔁' }];
var HD = [];
for (var i = 0; i < 6; i++) {
  HD.push({ name: 'HDB-26-12-0' + (1100 + i), posting_date: '2026-12-0' + (9 - i % 3), posting_time: '10:1' + i + ':00', diem: 'TCV',
    ten_diem: 'District 1', tt_kho: 'chua_tru', kho_nay: 'kho_het', vgb_tru_bu: '', vgb_chua_tru_kho: 1, docstatus: 1,
    vgb_ly_do_chua_tru_kho: 'Còn chờ hàng về: BANU-GIA tại Kho Giả cần 1, còn 0', phieu: [],
    dong: [{ ma: 'BANU-GIA', ten: 'Bánh giả ' + i, dvt: 'Cái', can: 1, da_tru: 0, ton: 0, nhan: 'het' }] });
}
var STUB = [
  'var root = document.getElementById("vgb"); window.goiApi = [];',
  'function frame(t, html, o) { root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>"; return document.getElementById("vgbBody"); }',
  'var HD = ' + JSON.stringify(HD) + ', CHANG = ' + JSON.stringify(CHANG) + ';',
  'function api(m, a) { window.goiApi.push([m, JSON.parse(JSON.stringify(a))]); if (m === "vagabond.tru_kho_bu.ds_chua_tru_kho") return Promise.resolve({ hd: HD, dem: { "": 2468, cho: 1234, kho_du: 0, kho_mot_phan: 0, kho_het: 1234, mot_phan: 0, go_tay: 0, da_tru_bu: 1234 },',
  '  tong: 1234, bi_cat: 1228, gioi_han: 6, chang: CHANG, duoc_tru: 1, diem: [{ ma: "SALES", ten: "Sales Online" }, { ma: "TCV", ten: "District 1" }] });',
  '  return Promise.reject(new Error("API giả lập thiếu " + m)); }',
  'function go(f) { return f(); } function busy() {} function toast(m) { window.daBao = m; } function baoTin(m) { window.daBao = m; } function errMsg(e) { return String(e && e.message || e); }',
  'function scanBarcode() { return Promise.resolve(""); } function bcTaiVe() {}',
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
  await trang.evaluate(function () { return scrTruKho(); });
  await trang.waitForTimeout(300);
  var kq = await trang.evaluate(function () {
    var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [] };
    ['#tkXemThem', '[data-dsxuat]'].forEach(function (c) {
      var n = document.querySelector(c);
      if (!n) { r.nhoNut.push('thiếu ' + c); return; }
      var rc = n.getBoundingClientRect();
      if (rc.height < 43.5) r.nhoNut.push(c + ' ' + Math.round(rc.height));
      if (parseFloat(getComputedStyle(n).fontSize) < 12.95) r.nhoChu.push(c + ' ' + getComputedStyle(n).fontSize);
    });
    var khoi = document.querySelector('#tkXemThem').parentNode;
    if (parseFloat(getComputedStyle(khoi).fontSize) < 12.95) r.nhoChu.push('khối báo ' + getComputedStyle(khoi).fontSize);
    r.excel = document.querySelector('[data-dsxuat]').textContent.trim();
    r.bao = khoi.innerText.replace(/\s+/g, ' ');
    return r;
  });
  if (kq.tran) hong.push('cuộn ngang ở 390 px');
  if (kq.nhoNut.length) hong.push('nút thấp hơn 44: ' + kq.nhoNut.join(' | '));
  if (kq.nhoChu.length) hong.push('chữ dưới 13: ' + kq.nhoChu.join(' | '));
  if (!/Xuất Excel 1[.,]?234/.test(kq.excel)) hong.push('nút Excel không ghi đủ 1234: ' + kq.excel);
  if (!/Đang hiện 6 \/ 1[.,]?234/.test(kq.bao)) hong.push('khối báo sai: ' + kq.bao);
  await trang.evaluate(function () { document.querySelector('#tkXemThem').scrollIntoView({ block: 'center' }); });
  await trang.evaluate(function () { window.scrollTo(0, 0); });
  await trang.screenshot({ path: path.join(RA, '771-1-hoa-don-chua-tru-kho.png') });
  await trang.click('#tkXemThem');
  await trang.waitForTimeout(300);
  var goi = await trang.evaluate(function () { return window.goiApi.filter(function (x) { return x[0].indexOf('ds_chua_tru_kho') >= 0; }).map(function (x) { return x[1].so; }); });
  if (JSON.stringify(goi) !== JSON.stringify([500, 506])) hong.push('Xem thêm xin sai số thẻ: ' + JSON.stringify(goi));
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.join(' | '));
  console.log(hong.length ? 'HỎNG:\n- ' + hong.join('\n- ') : 'ĐẠT: nút Excel ghi đủ, khối báo Đang hiện 6 / 1.234, Xem thêm xin 506, 390 px không tràn, nút từ 44, chữ từ 13.');
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('LỖI: ' + e.message); process.exit(1); });
