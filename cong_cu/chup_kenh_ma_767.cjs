/* v767: chụp và đo hai nút nhận mã (Zalo, WhatsApp) trên Chromium 390x844.
 * Dùng ĐÚNG CSS và markup của trang: thanh-vien.html (form gửi mã), khối thẻ
 * thành viên trang đặt bánh (.tv-hai-nut-ma), trang khách sỉ (.si-hai-nut-ma)
 * và chip trừ điểm của app (kenhMaHtml trong 01-khung-app.js). Dữ liệu giả.
 * Đo: không cuộn ngang; nút cao từ 44 điểm; chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_kenh_ma_767.cjs /thu/muc/anh   Mã trả 0 đạt, 1 hỏng, 2 thiếu Playwright.
 */
'use strict';
var fs = require('fs'), path = require('path');
var GOC = path.resolve(__dirname, '..'), PUB = path.join(GOC, 'vagabond', 'public');
var RA = process.argv[2] || '/tmp';
var pw;
try { pw = require('playwright'); } catch (e) { console.log('THIẾU Playwright'); process.exit(2); }
function doc(p) { return fs.readFileSync(path.join(GOC, p), 'utf8'); }
function css(p) { return '<style>' + doc(p) + '</style>'; }
function layHam(src, ten) {
  var dau = src.search(new RegExp('function ' + ten + '\\('));
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
}
var KHUNG = doc('vagabond/public/js/bep/01-khung-app.js');
var HAM = ['kenhMaChuan', 'kenhMaTen', 'kenhMaKieu', 'kenhMaChu', 'kenhMaHtml', 'kenhMaGan'].map(function (t) { return layHam(KHUNG, t); }).join('\n');
var vm = require('vm'), CTX = vm.createContext({});
vm.runInContext(HAM, CTX);
var kenhMaHtml = CTX.kenhMaHtml;

var tvHtml = doc('vagabond/www/thanh-vien.html');
var form = tvHtml.slice(tvHtml.indexOf('<form id="gui-ma">'), tvHtml.indexOf('</form>', tvHtml.indexOf('<form id="gui-ma">')) + 7);
var CANH = {
  'thanh-vien': '<html><head><meta name="viewport" content="width=device-width,initial-scale=1">' +
    css('vagabond/public/web_order/nen.css') + css('vagabond/public/web_order/thanh-vien.css') + css('vagabond/public/web_order/kieu-trang-chu.css') +
    '</head><body class="trang-dich-vu tv-club"><main class="wrap tv"><section id="dang-nhap" class="tv-man">' + form + '</section></main></body></html>',
  'dat-banh': '<html><head><meta name="viewport" content="width=device-width,initial-scale=1">' + css('vagabond/public/web_vue/banh/banh.css') +
    '</head><body style="background:#231f20;padding:16px"><div class="tv-the"><div class="tv-dau"><div><b class="tv-tieu">Giảm 50.000đ cho đơn đầu tiên</b>' +
    '<small class="tv-phu">Xác thực số điện thoại để nhận ưu đãi.</small></div></div><div class="tv-hai-nut-ma">' +
    '<button type="button" class="tv-nut" id="ddGuiMa">Nhận mã qua Zalo</button><button type="button" class="tv-nut" id="ddGuiMaWa">Nhận mã qua WhatsApp</button></div></div></body></html>',
  'khach-si': '<html><head><meta name="viewport" content="width=device-width,initial-scale=1">' + css('vagabond/public/web_order/nen.css') + css('vagabond/public/web_vue/banh/nut-ve-tinh.css') + css('vagabond/public/web_vue/si/si.css') +
    '</head><body class="si-cua" style="padding:16px"><div class="si-cua"><div class="si-dn"><div class="si-hai-nut-ma">' +
    '<button class="si-btn" type="submit"><span>Nhận mã qua Zalo</span></button><button class="si-btn" type="button"><span>Nhận mã qua WhatsApp</span></button>' +
    '</div></div></div></body></html>',
  'tru-diem-quay': '<html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="font-family:-apple-system,Segoe UI,Roboto,sans-serif;padding:12px">' +
    '<div style="background:#fff;border:1.5px dashed #7dd3fc;border-radius:10px;padding:10px 12px"><div style="font-size:12.5px;color:#0369a1;font-weight:700;margin-bottom:6px">TRỪ TIỀN BẰNG ĐIỂM</div>' +
    kenhMaHtml('pos', 'whatsapp') + '<div style="display:flex;gap:8px"><input placeholder="Số điểm khách muốn dùng" style="flex:1;font-size:14px;padding:9px"><button style="border:0;background:#0b7c93;color:#fff;border-radius:9px;padding:9px 14px;font-size:13.5px;font-weight:700">Gửi mã</button></div></div></body></html>'
};
(async function () {
  var b;
  try { b = await pw.chromium.launch(); } catch (e) { console.log('THIẾU Chromium: ' + e.message.split('\n')[0]); process.exit(2); }
  var hong = 0;
  for (var ten in CANH) {
    var p = await b.newPage({viewport: {width: 390, height: 844}, deviceScaleFactor: 2});
    await p.setContent(CANH[ten]);
    var do_ = await p.evaluate(function () {
      var r = {tran: document.documentElement.scrollWidth > window.innerWidth, nut: []};
      document.querySelectorAll('button').forEach(function (n) {
        var cs = getComputedStyle(n), bb = n.getBoundingClientRect();
        if (cs.display === 'none') return;
        r.nut.push({chu: n.textContent.trim(), cao: Math.round(bb.height), rong: Math.round(bb.width), co: parseFloat(cs.fontSize)});
      });
      return r;
    });
    var loi = [];
    if (do_.tran) loi.push('cuộn ngang');
    do_.nut.filter(function (n) { return /mã qua|^(✓ )?(Zalo|WhatsApp)$/i.test(n.chu); }).forEach(function (n) {
      if (n.cao < 44) loi.push(n.chu + ' cao ' + n.cao);
      if (n.co < 13) loi.push(n.chu + ' chữ ' + n.co);
    });
    await p.screenshot({path: path.join(RA, ten + '.png')});
    console.log((loi.length ? 'HỎNG ' : 'ĐẠT  ') + ten + ' ' + JSON.stringify(do_.nut.filter(function (n) { return /mã qua|^(✓ )?(Zalo|WhatsApp)$/i.test(n.chu); })) + (loi.length ? ' ' + loi.join('; ') : ''));
    hong += loi.length;
    await p.close();
  }
  await b.close();
  process.exit(hong ? 1 : 0);
})();
