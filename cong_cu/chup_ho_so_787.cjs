/* v787: chụp và đo màn Hồ sơ nhân sự (thẻ Máy kiểm hồ sơ) trên Chromium 390x844, chạy
 * ĐÚNG mã 83-ho-so-nhan-su.js cùng các hàm nền với API giả lập, CSS nền của app. Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút trong màn cao từ 44 điểm; chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_ho_so_787.cjs /thu/muc/anh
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
var HAM = ['h', 'sheet', 'confirmSheet'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' + doc('83-ho-so-nhan-su.js');
var STUB = [
  'var root = document.getElementById("vgb"); var KQ = null;',
  'function frame(t, html, o) { o = o || {}; root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>" + (o.footer ? "<div class=\\"vf\\" id=\\"vgbFoot\\">" + o.footer + "</div>" : ""); return document.getElementById("vgbBody"); }',
  'function go(fn) { return fn(); } function busy() {} function toast() {} function errMsg(e) { return e.message; }',
  'function api(m) { if (m === "vagabond.ho_so_nhan_su.xem") return Promise.resolve(KQ); return Promise.reject(new Error("API giả lập thiếu " + m)); }',
  'function phan(tt) { return [["co_ban","Thông tin cơ bản"],["cccd","Căn cước công dân"],["ngan_hang","Tài khoản nhận lương"],["hoc_van","Học vấn và giấy tờ"],["them","Thông tin thêm"]].map(function (x) { return {k:x[0],ten:x[1],tt:tt,mo:"Đã điền đủ",thieu:[],bi_tra:0}; }); }',
  'function man(o) { return Object.assign({ma:"HSNS-26-12-0001",trang_thai:"Chưa gửi",nhan:["Chưa gửi","y"],ban_luu:4,la_chu:1,duyet_duoc:0,quyen:{luu:1,gui:1},ho_ten:"Trần Thị Mai Anh",ten_bo_phan:"Phục vụ",ngay_bat_dau:"2026-12-15",',
  '  phan:phan("xong"),xong:5,tong:5,da_dong_y:1,thieu:[],nhat_ky:[],nguoi_duyet_chu:"Kế toán hoặc giám đốc"}, o); }',
].join('\n');
var CA1 = 'man({tu_kiem:{tt:"can_sua",muc:[{phan:["cccd","co_ban"],loi:1,chu:"Số căn cước cho năm sinh 1999, khác ngày sinh đã điền (2001). Sửa số căn cước hoặc ngày sinh cho khớp thẻ."},{phan:["cccd","co_ban"],loi:1,chu:"Số căn cước cho giới tính Nam, khác giới tính đã điền (Nữ)."},{phan:["cccd"],loi:0,chu:"Ảnh căn cước mặt sau hơi mờ, chữ có thể khó đọc. Nên chụp lại khi máy lấy nét."}],loi:["Số căn cước cho năm sinh 1999, khác ngày sinh đã điền (2001). Sửa số căn cước hoặc ngày sinh cho khớp thẻ.","Số căn cước cho giới tính Nam, khác giới tính đã điền (Nữ)."],canh_bao:["Ảnh căn cước mặt sau hơi mờ, chữ có thể khó đọc. Nên chụp lại khi máy lấy nét."]}})';
var CA = [
  ['787-1-can-sua', CA1],
  ['787-1b-mo-the', CA1, 'mo'],
  ['787-1c-phan-can-cuoc', CA1, 'phan'],
  ['787-2-dat', 'man({tu_kiem:{tt:"dat",loi:[],canh_bao:[]}})'],
  ['787-3-ke-toan-duyet', 'man({la_chu:0,duyet_duoc:1,trang_thai:"Chờ duyệt",nhan:["Chờ duyệt","y"],quyen:{duyet:1,tra_lai:1},tu_kiem:{tt:"luu_y",loi:[],canh_bao:["Tên chủ tài khoản (TRAN MAI ANH) khác họ tên (TRAN THI MAI ANH). Kiểm lại tài khoản nhận lương."]}})'],
];

async function chay() {
  var b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  for (var i = 0; i < CA.length; i++) {
    await trang.evaluate('KQ = ' + CA[i][1] + '; hsTkMo = ' + (CA[i][2] === 'mo') + '; ' + (CA[i][2] === 'phan' ? 'hsPhanVe(KQ, "cccd");' : 'scrHsns("HSNS-26-12-0001");'));
    await trang.waitForTimeout(250);
    var kq = await trang.evaluate(function () {
      var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [], the: !!document.querySelector('[data-hstukiem]'), phan: !!document.querySelector('[data-hstkphan]') };
      Array.prototype.slice.call(document.querySelectorAll('#vgb button, #vgb [role=button]')).forEach(function (n) {
        var rc = n.getBoundingClientRect();
        if (rc.width && rc.height < 43.5) r.nhoNut.push((n.textContent || '').trim().slice(0, 30) + ' ' + Math.round(rc.height));
      });
      var tw = document.createTreeWalker(document.getElementById('vgbBody'), NodeFilter.SHOW_TEXT);
      while (tw.nextNode()) {
        var t = tw.currentNode, s = (t.nodeValue || '').trim();
        if (!s || !t.parentElement) continue;
        var px = parseFloat(getComputedStyle(t.parentElement).fontSize);
        if (px < 12.95 && t.parentElement.getBoundingClientRect().width) r.nhoChu.push(s.slice(0, 24) + ' ' + px);
      }
      return r;
    });
    var ten = CA[i][0];
    if (!kq.the && CA[i][2] !== 'phan') hong.push(ten + ': không thấy thẻ Máy kiểm hồ sơ');
    if (CA[i][2] === 'phan' && !kq.phan) hong.push(ten + ': phần Căn cước không có khối máy kiểm');
    if (kq.tran) hong.push(ten + ': cuộn ngang');
    if (kq.nhoNut.length) hong.push(ten + ': nút thấp hơn 44: ' + kq.nhoNut.join(' | '));
    if (kq.nhoChu.length) hong.push(ten + ': chữ dưới 13: ' + kq.nhoChu.join(' | '));
    await trang.screenshot({ path: path.join(RA, ten + '.png'), fullPage: true });
  }
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.slice(0, 3).join(' | '));
  console.log(hong.length ? 'HỎNG:\n- ' + hong.join('\n- ') : 'Đạt: có thẻ Máy kiểm, không cuộn ngang, nút từ 44 điểm, chữ từ 13 điểm.');
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('Lỗi chạy: ' + e.message); process.exit(2); });
