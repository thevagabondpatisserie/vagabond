/* v830: chụp và đo màn Duyệt phiếu chi có nút Gỡ hoá đơn đã nối ở 390x844.
 * Chạy THẬT scrPayView của 04-tao-phieu.js (Codex 4934100205: đo qua cả màn,
 * không chỉ khối) với CSS nền của app. Phiếu giả nối 60 hoá đơn, danh sách
 * "Hoá đơn thanh toán" của màn cũng 60 dòng. Chỉ thay api, frame (khung
 * vh/vb/vf như bản thật), go, busy, toast, hasRole. Dữ liệu giả.
 * Đo: không cuộn ngang; nút cao từ 44 điểm và đáy nút nằm trên thanh đáy
 * (màn đầu, không cuộn); dòng Xem cao từ 44; chữ từ 13 điểm trong khối mới
 * (trừ tiêu đề .sec chung của app, 12.5).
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
  var m = new RegExp('\\n(?:async )?function ' + ten + '\\(').exec(src);
  if (!m) throw new Error('Khong thay ham ' + ten);
  var dau = m.index + 1, i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
function layBien(src, ten) {
  var a = src.indexOf('\nvar ' + ten + ' = ');
  if (a < 0) throw new Error('Khong thay bien ' + ten);
  var dong = src[src.indexOf('=', a) + 2] === '[' ? '\n];' : '\n};';
  return src.slice(a + 1, src.indexOf(dong, a) + 3);
}
var NEN = doc('00-nen.js'), TP = doc('04-tao-phieu.js'), KCT = doc('03-kho-chung-tu.js'), HS = doc('19-ho-so-tt.js');
var a = NEN.indexOf('var CSS = `') + 'var CSS = `'.length, CSS = NEN.slice(a, NEN.indexOf('`;', a));
var HAM = [
  layHam(NEN, 'h'), layHam(NEN, 'money'), layHam(NEN, 'dmy'), layHam(NEN, 'getList'),
  layHam(KCT, 'errMsg'), layHam(HS, 'hsCoQuyenCanCoc'),
  layBien(TP, 'PAYFLOW'), layBien(TP, 'PAYNHAN'), layHam(TP, 'payNhan'), layHam(TP, 'payKhongCo'),
  layHam(TP, 'pvLaTraTruoc'), layHam(TP, 'pvRutGon'), layHam(TP, 'pvKhoiGoHd'), layHam(TP, 'pvNoiGoHd'),
  layHam(TP, 'scrPayView'),
].join('\n;\n');

/* Ca xấu nhất: 60 tờ, số giả. */
var REFS = [];
for (var i = 1; i <= 60; i++) REFS.push({ reference_doctype: 'Purchase Invoice', reference_name: 'HDM-26-11-' + String(i).padStart(4, '0'), allocated_amount: 60000 + i * 1000 });
var PE = { name: 'APP-26-11-999', docstatus: 1, payment_type: 'Pay', party_type: 'Supplier', party: 'NCC-GIA', party_name: 'Nhà cung cấp giả',
  paid_amount: 5430000, posting_date: '2026-11-05', workflow_state: 'Đã duyệt - Đã ghi sổ', mode_of_payment: 'Chuyển khoản',
  paid_from: '1121 - Ngân hàng giả', owner: 'ketoan@gia', vgb_lan_can_coc: '{"CC-gia":{}}', references: REFS };

var GIA = 'var PE = ' + JSON.stringify(PE) + ';\n' +
  'var root = document.getElementById("vgb");\n' +
  'function hasRole(v) { return v === "Accounts User"; }\n' +
  'function busy() {} function toast() {} function go(f) { return f(); }\n' +
  'async function api(d, ts) {\n' +
  '  if (d === "frappe.client.get") return JSON.parse(JSON.stringify(PE));\n' +
  '  if (d === "frappe.client.get_list") return [];\n' +
  '  if (d === "vagabond.coc_app.go_duoc") return { rows: PE.references.map(function (r) { return { hoa_don: r.reference_name, tien: r.allocated_amount }; }) };\n' +
  '  throw new Error("api chua gia lap " + d);\n' +
  '}\n' +
  /* Khung như nhánh cũ của frame thật: đầu trang .vh, thân .vb, thanh đáy .vf. */
  'function frame(t, body, opt) {\n' +
  '  root.innerHTML = \'<div class="vh"><button class="ic">&#8249;</button><b>\' + h(t) + \'</b><span class="ic"></span></div>\' +\n' +
  '    \'<div class="vb" id="vgbBody">\' + body + \'</div>\' + (opt && opt.footer ? \'<div class="vf">\' + opt.footer + \'</div>\' : "");\n' +
  '  return document.getElementById("vgbBody");\n' +
  '}\n';

(async function () {
  var b;
  try { b = await pw.chromium.launch({ executablePath: process.env.CHROMIUM || undefined }); }
  catch (e) { console.log('THIẾU Chromium: ' + e.message.split('\n')[0]); process.exit(2); }
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS +
    '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: HAM + '\n' + GIA + '\nwindow.__xong = scrPayView(PE.name);' });
  await trang.evaluate(function () { return window.__xong; });
  var kq = await trang.evaluate(function () {
    var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nut: null, xem: null, nhoChu: [] };
    var n = document.getElementById('pvGoHd');
    if (!n) return r;
    var rc = n.getBoundingClientRect(), vf = document.querySelector('.vf');
    r.nut = [n.textContent.trim(), Math.round(rc.height), Math.round(rc.bottom), vf ? Math.round(vf.getBoundingClientRect().top) : 844];
    var sm = document.querySelector('#pvGoDs summary');
    r.xem = sm ? [sm.textContent.trim(), Math.round(sm.getBoundingClientRect().height)] : null;
    var tw = document.createTreeWalker(n.parentElement, NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) {
      var t = tw.currentNode; if (!t.textContent.trim()) continue;
      var fs = parseFloat(getComputedStyle(t.parentElement).fontSize);
      if (fs < 13 && !t.parentElement.closest('.sec')) r.nhoChu.push(t.textContent.trim().slice(0, 30) + ' ' + fs);
    }
    return r;
  });
  kq.loi = loi;
  await trang.screenshot({ path: path.join(RA, 'go-hoa-don-da-noi-390.png') });
  await b.close();
  console.log(JSON.stringify(kq));
  var hong = loi.length || kq.tran || !kq.nut || kq.nut[1] < 44 || kq.nut[2] > kq.nut[3] || !kq.xem || kq.xem[1] < 44 || kq.nhoChu.length;
  console.log(hong ? 'HONG' : 'DAT');
  process.exit(hong ? 1 : 0);
})();
