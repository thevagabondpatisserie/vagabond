/* Chụp và đo các phần AI soạn chữ đổi ở v774 (Marketing chê AI viết chán, không đổi được;
 * anh Việt chọn gói A + B + C ngày 10/12/2026) trên Chromium 390x844, chạy ĐÚNG mã
 * 75-bai-dang.js thật với API giả lập:
 *   1. màn soạn: khối AI có dòng giải thích mới và nút Giọng văn AI; nút Sửa bằng AI dưới thẻ kênh;
 *   2. sheet Sửa chữ bằng AI (chip góp ý, ô gõ góp ý, ba nút);
 *   3. sheet chọn câu mở bài;
 *   4. sheet Giọng văn AI.
 * Đo: không cuộn ngang, không ô nào lòi mép, chữ từ 13px, nút và ô bấm cao từ 44px.
 * Bằng chứng loại "tệp trong repo, API giả lập, CSS nền của app"; KHÔNG thay được ảnh site thật.
 *
 * Chạy: node cong_cu/chup_ai_bai_dang_774.cjs /thu/muc/anh
 * Mã trả 0: đạt hết; 1: có số đo hỏng; 2: thiếu Playwright/Chromium.
 */
'use strict';
var fs = require('fs');
var path = require('path');
var cp = require('child_process');
var GOC = path.resolve(__dirname, '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
var PUB = path.join(GOC, 'vagabond', 'public');
var RA = process.argv[2] || '/tmp';
var pw;
try { pw = require('playwright'); } catch (e) { console.log('THIẾU Playwright, chưa đo được'); process.exit(2); }

function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var dau = src.indexOf('function ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
function cssNen() {
  var n = doc('00-nen.js');
  var a = n.indexOf('var CSS = `') + 'var CSS = `'.length;
  return n.slice(a, n.indexOf('`;', a));
}
var NEN = doc('00-nen.js');
var HAM = ['h', 'money'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' +
  ['crmTrong', 'crmMoSheet'].map(function (t) { return layHam(doc('58-crm.js'), t); }).join('\n');

var GIONG = fs.readFileSync(path.join(GOC, 'vagabond', 'giong_van_bai_dang.md'), 'utf8');
var CHU_FB = 'Vỏ quế không chỉ là gia vị. Nó là ngọn lửa nhỏ thắp lên từ trong lòng bánh, ấm cả người trong những ngày gió mùa về.\n\n' +
  'Cinnamon Roll mùa này dùng quế Trà My, cuộn chặt cùng đường nâu và bơ quế, nướng mỗi sáng tại xưởng.\n\n⏰ Đặt trước 24 tiếng';
var BAI = { name: 'BD-26-12-0001', tieu_de: 'Cinnamon Roll', trang_thai: 'Nháp', kieu: 'Bài đăng', y_chinh: 'Cinnamon roll Noel, quế Trà My, không ưu đãi.',
  kenh_chon: ['fb', 'th'], hen_luc: '', ban_luu: 4, anh: [], ban: { fb: { chu: CHU_FB, ai: 1 }, th: { chu: CHU_FB.slice(0, 300), ai: 1 } }, kenh: [], duyet_luc: '',
  luu_luc: '10:46', sua: true, tu_dong: [], hieu: 'vagabond', ten_hieu: 'The Vagabond', kenh_hieu: ['fb', 'ig', 'th', 'zl', 'gg'],
  chu_de: { ma: 'CD-1', ten: 'Giới thiệu bánh nướng', bt: '🥐', cta: [] }, the: [], sao: 0, chan_bai: [], yeu_cau_ai: '', cho_gd: 0, kiem: [], cho_kenh: { fb: [], th: [] } };
var DL = { bai: BAI, giong: GIONG, mo: ['Có những mùi hương gọi mùa đông về trước cả gió: mùi quế nướng lúc sáu giờ sáng ở xưởng.',
  'Quế Trà My mọc trên núi cao Quảng Nam, nơi vỏ cây tích dầu thơm qua nhiều mùa nắng gió.', 'Một vòng bột, một lớp quế, một buổi sáng ấm.'] };
var STUB = [
  'var S = { stack: [], chuaLuu: "", chuaLuuNac: null };',
  'function frame(t, html, opt) { document.getElementById("tieuDe").textContent = t; var b = document.getElementById("vgbBody");',
  '  b.innerHTML = html; document.getElementById("chan").innerHTML = (opt && opt.footer) || ""; b.onclick = null; return b; }',
  'function api(d, ts) {',
  '  if (d === "vagabond.bai_dang.viet_lai_ai") return Promise.resolve({ mo: DL.mo, kenh: ts.kenh });',
  '  if (d === "vagabond.bai_dang.giong_ai") return Promise.resolve({ hieu: "vagabond", ten_hieu: "The Vagabond", chu: DL.giong, rieng: 0, sua: 1, tran: 30000 });',
  '  return new Promise(function () {}); }',
  'function go(f) { S.stack.push(f); return f(); } function back() {} function toast() {} function busy() {} function errMsg(e) { return String(e); }',
  'function hasRole() { return true; } function vgbBoChuaLuu() {} function confirmSheet() { return Promise.resolve(false); }'
].join('\n');

(async function () {
  var b;
  try { b = await pw.chromium.launch(process.env.CHROMIUM ? { executablePath: process.env.CHROMIUM } : {}); } catch (e) { console.log('THIẾU Chromium: ' + e.message); process.exit(2); }
  var pg = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  await pg.route('http://app.test/**', function (r) {
    var u = new URL(r.request().url());
    if (u.pathname.indexOf('/assets/vagabond/') === 0) {
      var t = path.join(PUB, u.pathname.slice('/assets/vagabond/'.length));
      if (fs.existsSync(t)) return r.fulfill({ body: fs.readFileSync(t), contentType: /\.svg$/.test(t) ? 'image/svg+xml' : /\.png$/.test(t) ? 'image/png' : 'image/jpeg' });
      return r.fulfill({ status: 404, body: '' });
    }
    return r.fulfill({ contentType: 'text/html; charset=utf-8', body: '<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">' +
      /* Trang /bep thật nạp CSS nền của Frappe (bootstrap) đặt box-sizing border-box cho mọi phần tử,
         kể cả sheet gắn vào body ngoài #vgb; trang đo phải có đúng nền đó. */
      '<style>*,*::before,*::after{box-sizing:border-box}' + cssNen() + '</style></head><body><div id="vgb"><div style="background:#4dd8ef;padding:18px 16px;font-size:20px;font-weight:700;text-align:center" id="tieuDe"></div>' +
      '<div id="vgbBody" style="padding:12px"></div><div id="chan" style="padding:0 12px 20px"></div></div></body></html>' });
  });
  await pg.goto('http://app.test/');
  await pg.addScriptTag({ content: 'var DL = ' + JSON.stringify(DL) + ';\n' + HAM + '\n' + STUB + '\n' + doc('75-bai-dang.js') });
  await pg.goto('http://app.test/');
  await pg.addScriptTag({ content: 'var DL = ' + JSON.stringify(DL) + ';\n' + HAM + '\n' + STUB + '\n' + doc('75-bai-dang.js') });
  var hong = [];
  async function doMan(ten, vung) {
    var so = await pg.evaluate(function (vung) {
      var ra = { cuonNgang: document.documentElement.scrollWidth - window.innerWidth, chuNho: [], tran: [], thap: [] };
      var goc = document.querySelector(vung) || document.body;
      goc.querySelectorAll('input, textarea, button, a, .card, [data-bdbai]').forEach(function (e) {
        var r = e.getBoundingClientRect();
        if (!r.width) return;
        var cuon = false;
        for (var a = e.parentElement; a; a = a.parentElement) { var ox = getComputedStyle(a).overflowX; if (ox === 'auto' || ox === 'scroll') { cuon = true; break; } }
        if (!cuon && r.right > window.innerWidth + 0.5) ra.tran.push((e.getAttribute('data-bdcdhieu') || e.className || e.tagName) + ' ' + Math.round(r.right) + 'px');
        if ((e.tagName === 'BUTTON' || e.tagName === 'A' || e.tagName === 'INPUT') && !e.closest('[aria-hidden]') && r.height < 44 - 0.5 && getComputedStyle(e).display !== 'none')
          ra.thap.push((e.textContent || e.getAttribute('placeholder') || e.tagName).trim().slice(0, 30) + ' ' + Math.round(r.height) + 'px');
      });
      goc.querySelectorAll('*').forEach(function (e) {
        if (![].some.call(e.childNodes, function (n) { return n.nodeType === 3 && n.textContent.trim(); })) return;
        var c = parseFloat(getComputedStyle(e).fontSize);
        if (c < 13 && e.getBoundingClientRect().width) ra.chuNho.push(e.textContent.trim().slice(0, 30) + ' ' + c + 'px');
      });
      return ra;
    }, vung);
    console.log(ten + ': cuộn ngang ' + so.cuonNgang + 'px, chữ dưới 13px ' + so.chuNho.length + ', ô lòi mép ' + so.tran.length + ', nút thấp hơn 44px ' + so.thap.length);
    so.chuNho.concat(so.tran, so.thap).forEach(function (x) { console.log('   ' + x); });
    if (so.cuonNgang > 0 || so.chuNho.length || so.tran.length || so.thap.length) hong.push(ten);
  }
  var dong = function () { return pg.evaluate(function () { document.querySelectorAll('.sh').forEach(function (e) { e.remove(); }); }); };

  await pg.evaluate(function () { BD.xemK = 'fb'; return scrBaiDangSoan(DL.bai.name, { bai: DL.bai, duyet: true, gio_vang: [], la_gd: false }); });
  await pg.waitForTimeout(400);
  await doMan('1. Màn soạn: khối AI, nút Giọng văn AI, nút Sửa bằng AI', '#vgb');
  await pg.evaluate(function () { var e = document.getElementById('bdYc'); if (e) e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -40); });
  await pg.screenshot({ path: path.join(RA, 'ai774-1-khoi-ai.png') });
  await pg.evaluate(function () { var e = document.querySelector('[data-bdsuaai="fb"]'); if (e) e.scrollIntoView({ block: 'end' }); window.scrollBy(0, 120); });
  await pg.screenshot({ path: path.join(RA, 'ai774-1b-nut-sua-bang-ai.png') });

  await pg.evaluate(function () { bdSheetSuaAi('fb'); var c = document.querySelector('[data-bdgopy="ngan"]'); if (c) c.click(); var o = document.getElementById('bdGopY'); if (o) o.value = 'Mở bằng chuyện quế Trà My, bỏ câu về giao hàng.'; });
  await pg.waitForTimeout(300);
  await doMan('2. Sheet Sửa chữ bằng AI', '.sh');
  await pg.screenshot({ path: path.join(RA, 'ai774-2-sheet-sua.png') });
  await dong();

  await pg.evaluate(function () { return bdMoBai('fb'); });
  await pg.waitForTimeout(300);
  await doMan('3. Sheet chọn câu mở bài', '.sh');
  await pg.screenshot({ path: path.join(RA, 'ai774-3-cau-mo.png') });
  await dong();

  await pg.evaluate(function () { return bdSheetGiong(); });
  await pg.waitForTimeout(300);
  await doMan('4. Sheet Giọng văn AI', '.sh');
  await pg.screenshot({ path: path.join(RA, 'ai774-4-giong-van.png') });
  await b.close();
  console.log(hong.length ? 'HỎNG: ' + hong.join(', ') : 'ĐẠT cả 4 màn');
  process.exit(hong.length ? 1 : 0);
})();
