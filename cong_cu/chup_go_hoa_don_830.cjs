/* v830: chụp và đo khối "Hoá đơn đã nối" với nút Gỡ hoá đơn đã nối ở 390 px.
 * Chạy ĐÚNG mã pvKhoiGoHd của 04-tao-phieu.js với CSS nền của app. Dữ liệu giả.
 * Đo: không cuộn ngang; nút cao từ 44 điểm; chữ từ 13 điểm (trừ tiêu đề .sec chung của app, 12.5).
 * Chạy: node cong_cu/chup_go_hoa_don_830.cjs /thu/muc/anh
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
var HAM = ['h', 'money'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' + layHam(doc('04-tao-phieu.js'), 'pvRutGon') + '\n' + layHam(doc('04-tao-phieu.js'), 'pvKhoiGoHd');
/* Ca xau nhat (Codex 4933306654): 60 to da noi, danh sach phai thu gon. */
var DS = [];
for (var i = 1; i <= 60; i++) DS.push({ hoa_don: 'HDM-26-11-' + String(i).padStart(4, '0'), tien: 60000 + i * 1000 });

(async function () {
  var b;
  try { b = await pw.chromium.launch({ executablePath: process.env.CHROMIUM || undefined }); }
  catch (e) { console.log('THIẾU Chromium: ' + e.message.split('\n')[0]); process.exit(2); }
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS +
    '</style></head><body><div id="vgb"><div class="vb" style="padding:14px">' +
    '<div class="card"><div class="kv"><span>Số phiếu</span><b>APP-26-11-999</b></div><div class="kv"><span>Trạng thái</span><b>Đã chuyển tiền, đã ghi sổ</b></div></div>' +
    '<div id="khoi"></div></div></div></body></html>');
  await trang.addScriptTag({ content: HAM + '\ndocument.getElementById("khoi").innerHTML = pvKhoiGoHd(' + JSON.stringify(DS) + ');' });
  var kq = await trang.evaluate(function () {
    var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nut: [], nhoChu: [] };
    var n = document.getElementById('pvGoHd'), rc = n.getBoundingClientRect();
    r.nut = [n.textContent.trim(), Math.round(rc.height), Math.round(rc.bottom)];
    var sm = document.querySelector('#pvGoDs summary');
    r.xem = sm ? [sm.textContent.trim(), Math.round(sm.getBoundingClientRect().height)] : null;
    var tw = document.createTreeWalker(document.getElementById('khoi'), NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) {
      var t = tw.currentNode; if (!t.textContent.trim()) continue;
      var fs = parseFloat(getComputedStyle(t.parentElement).fontSize);
      if (fs < 13 && !t.parentElement.closest('.sec')) r.nhoChu.push(t.textContent.trim().slice(0, 30) + ' ' + fs);
    }
    return r;
  });
  await trang.screenshot({ path: path.join(RA, 'go-hoa-don-da-noi-390.png') });
  await b.close();
  console.log(JSON.stringify(kq));
  var hong = kq.tran || kq.nut[1] < 44 || kq.nut[2] > 844 || !kq.xem || kq.xem[1] < 44 || kq.nhoChu.length;
  console.log(hong ? 'HONG' : 'DAT');
  process.exit(hong ? 1 : 0);
})();
