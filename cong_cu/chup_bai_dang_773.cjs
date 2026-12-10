/* Chụp và đo màn Bài đăng đổi ở v773 (anh Việt 10/12/2026) trên Chromium 390x844,
 * chạy ĐÚNG mã 75-bai-dang.js thật với API giả lập:
 *   1. giám đốc vừa sửa ô Nội dung gốc bài Marketing gửi: khối đỏ dưới ô gốc, ba lựa
 *      chọn, bảng Kiểm có lỗi đỏ, nút Duyệt khoá, dải xanh Giám đốc đã sửa ở đầu bài;
 *   2. bài đã duyệt (khoá) Marketing mở lại: dải Giám đốc đã sửa, mở mục xem bản gửi.
 * Dữ liệu kênh lệch và bảng Kiểm dựng bằng chính bai_dang.kenh_lech, kiem_bai (python).
 * Đo: không cuộn ngang, không ô lòi mép, chữ từ 13px, nút cao từ 44px.
 * Chạy: node cong_cu/chup_bai_dang_773.cjs /thu/muc/anh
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

var py = [
  'import json, sys', 'sys.path.insert(0, sys.argv[1])',
  'from vagabond.khung.kiem_thu import nen', 'nen.gia_lap()',
  'from vagabond import bai_dang as x',
  'import datetime as dt',
  'goc = "SAIGONETTONE - PANETTONE LẠP XƯỞNG TRỨNG MUỐI\\nSalted Egg Yolk x Lạp Xưởng x bơ AOP\\n\\nPanettone không phải lúc nào cũng ngọt. Ở miền Bắc nước Ý, bàn tiệc Giáng sinh còn có panettone mặn, cắt ngang thành nhiều tầng."',
  'cu = "Panettone mặn mùa Noel, đặt trước 48 tiếng."',
  'anh = [{"name": "a1", "ten": "p.jpg", "url": "/assets/vagabond/images/quay-tcv.jpg", "khung": "4:5", "rong": 1080, "cao": 1350}]',
  'ban = {k: {"chu": "Bản cũ cho " + k + ": " + cu, "bam": x.bam_goc(cu)} for k in ("fb", "ig", "th")}',
  'bai = {"name": "BD-26-12-0101", "tieu_de": "SAIGONETTONE", "trang_thai": "Chờ duyệt", "kieu": "Bài đăng", "y_chinh": goc,',
  '  "kenh_chon": ["fb", "ig", "th"], "hen_luc": "", "ban_luu": 7, "anh": anh, "ban": ban, "kenh": [], "duyet_luc": "", "luu_luc": "16:41",',
  '  "sua": True, "tu_dong": ["fb", "ig"], "hieu": "vagabond", "ten_hieu": "The Vagabond", "kenh_hieu": ["fb", "ig", "th", "zl", "gg"],',
  '  "chu_de": None, "the": ["peachruby"], "sao": 0, "chan_bai": [], "yeu_cau_ai": "",',
  '  "cho_gd": 1, "gui_gd": "Nhân viên Marketing", "gui_gd_luc": "2026-12-10 15:10", "gd_dong_y_luc": "", "ly_do_tra": "",',
  '  "da_sua": {"nguoi": "Giám đốc", "gd": 1, "luc": "2026-12-10 16:41", "phan": "nội dung gốc", "goc_truoc": cu}}',
  'bai["lech"] = x.kenh_lech(goc, ban, bai["kenh_chon"])',
  'bai["kiem"] = x.kiem_bai(bai, dt.datetime(2026, 12, 10, 16, 41), [], [], {"fb", "ig"})',
  'bai["cho_kenh"] = {k: x.anh_cho_kenh(anh, k) for k in bai["kenh_chon"]}',
  'ban2 = {k: {"chu": x.chep_goc(goc, []), "bam": x.bam_goc(goc)} for k in ("fb", "ig", "th")}',
  'xong = dict(bai, trang_thai="Đã hẹn giờ", sua=False, cho_gd=0, kiem=[], lech=[], ban=ban2, hen_luc="2026-12-11 07:30",',
  '  da_sua=dict(bai["da_sua"], phan="nội dung gốc, chữ Facebook, Instagram, Threads"),',
  '  kenh=[{"k": "fb", "tt": "Đã hẹn giờ", "link": "", "luc": "", "tu": 1, "loi": "", "dang_duoc": 0},',
  '   {"k": "ig", "tt": "Đã hẹn giờ", "link": "", "luc": "", "tu": 1, "loi": "", "dang_duoc": 0},',
  '   {"k": "th", "tt": "Đã hẹn giờ", "link": "", "luc": "", "tu": 0, "loi": "", "dang_duoc": 0}])',
  'sys.stdout.write(json.dumps({"bai": bai, "xong": xong}, ensure_ascii=False, default=str))'
].join('\n');
var DL = JSON.parse(cp.execFileSync('python3', ['-c', py, GOC], { encoding: 'utf8' }));

var STUB = [
  'var S = { stack: [], chuaLuu: "", chuaLuuNac: null };',
  'function frame(t, html, opt) { document.getElementById("tieuDe").textContent = t; var b = document.getElementById("vgbBody");',
  '  b.innerHTML = html; document.getElementById("chan").innerHTML = (opt && opt.footer) || ""; b.onclick = null; return b; }',
  'function api(d, ts) {',
  '  if (d === "vagabond.bai_dang.chu_de_ds") return Promise.resolve(JSON.parse(JSON.stringify(DL.cd)));',
  '  if (d === "vagabond.bai_dang.cai_dat") return Promise.resolve({ gio_vang: ["07:30", "11:30", "19:30"], sua: true, quan_tri: true, ket_noi: DL.kn, ket_noi_so: DL.so, kenh_so: ["fb", "ig", "th"] });',
  '  return new Promise(function () {}); }',
  'function go(f) { S.stack.push(f); return f(); } function back() {} function toast() {} function busy() {} function errMsg(e) { return String(e); }',
  'function hasRole() { return true; } function vgbBoChuaLuu() {} function confirmSheet() { return Promise.resolve(false); } function scrCaiDatLoi() {}'
].join('\n');

(async function () {
  var b;
  try { b = await pw.chromium.launch(); } catch (e) { console.log('THIẾU Chromium: ' + e.message); process.exit(2); }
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
  await pg.evaluate(function () { return scrBaiDangSoan(DL.bai.name, { bai: DL.bai, duyet: true, gio_vang: ['07:30', '11:30', '19:30'], la_gd: true }); });
  await pg.waitForTimeout(400);
  await doMan('1. Giám đốc sửa nội dung gốc', '#vgb');
  await pg.screenshot({ path: path.join(RA, 'bd773-1-toan-man.png'), fullPage: true });
  await pg.evaluate(function () { document.querySelector('[data-bddasua]').scrollIntoView({ block: 'start' }); });
  await pg.screenshot({ path: path.join(RA, 'bd773-1a-dau-bai.png') });
  await pg.evaluate(function () { document.getElementById('bdLechO').scrollIntoView({ block: 'center' }); });
  await pg.waitForTimeout(200);
  await pg.screenshot({ path: path.join(RA, 'bd773-1b-khoi-lech.png') });
  var kiem = await pg.$('[data-bdkiem]');
  if (kiem) await kiem.screenshot({ path: path.join(RA, 'bd773-1c-bang-kiem.png') });
  var nut = await pg.evaluate(function () { var n = document.querySelector('[data-bdduyet]'); return n ? n.disabled + ' ' + n.textContent : 'không có'; });
  console.log('   Nút Duyệt: ' + nut);
  /* Giám đốc mở bài chờ mình duyệt mà còn lỗi đỏ: thanh đáy chỉ còn Đồng ý nội dung, Trả lại (v666). */
  if (nut !== 'không có' && !/^true Còn 1 lỗi đỏ/.test(nut)) hong.push('nút Duyệt chưa khoá');

  await pg.evaluate(function () { return scrBaiDangSoan(DL.xong.name, { bai: DL.xong, duyet: true, gio_vang: [], la_gd: false }); });
  await pg.waitForTimeout(400);
  await pg.evaluate(function () { var d = document.querySelector('[data-bddasua] details'); if (d) d.open = true; document.querySelector('[data-bddasua]').scrollIntoView({ block: 'start' }); });
  await doMan('2. Marketing mở bài đã duyệt', '#vgb');
  await pg.screenshot({ path: path.join(RA, 'bd773-2-marketing-thay.png') });

  await b.close();
  console.log(hong.length ? 'HỎNG: ' + hong.join(', ') : 'ĐẠT');
  process.exit(hong.length ? 1 : 0);
})();
