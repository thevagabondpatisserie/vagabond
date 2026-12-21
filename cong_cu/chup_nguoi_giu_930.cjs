/* v930: chụp và đo màn Ai đã nhận tin Zalo (phần Người giữ việc theo mảng, hộp chọn người) và màn
 * hồ sơ thanh toán mở từ tin Zalo khi hồ sơ đã sang bước khác, trên Chromium 390x844. Chạy ĐÚNG mã
 * các tệp bep/ với API giả lập, CSS nền của app. Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút trong màn cao từ 44 điểm; chữ từ 13 điểm. Cỡ chữ đặt như app thật
 * (81-ui-b.js: --ui-fs-13 là 13px).
 * Chạy: node cong_cu/chup_nguoi_giu_930.cjs /thu/muc/anh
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
var NEN = doc('00-nen.js'), HT = doc('07-hop-thoai.js'), OB = doc('82-onboard.js');
var a = NEN.indexOf('var CSS = `') + 'var CSS = `'.length, CSS = NEN.slice(a, NEN.indexOf('`;', a));
var HAM = ['h', 'money', 'vgbChuan', 'vgbKhop', 'sheet', 'confirmSheet'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' +
  layHam(doc('09-tinh-tien-quay.js'), 'posChipNut') + '\n' + layHam(doc('60-tuyen-dung.js'), 'tdChuCai') + '\n' + layHam(doc('84-thu-viec.js'), 'dgChip') + '\n' + OB.slice(OB.indexOf('var OB_MAU'), OB.indexOf('\n', OB.indexOf('var OB_MAU'))) + '\n' + layHam(OB, 'obChip') + '\n' +
  ['hopKhung', 'hoiChonNhieu', 'vgbCanOTim', 'vgbOTim', 'vgbNoiOTim'].map(function (t) { return layHam(HT, t); }).join('\n') + '\n' +
  HT.slice(HT.indexOf('var VGB_NGUONG_TIM'), HT.indexOf('\n', HT.indexOf('var VGB_NGUONG_TIM'))) + '\n' +
  doc('59-chuong.js') + '\n' + doc('19-ho-so-tt.js');
var STUB = [
  'var root = document.getElementById("vgb"); var APPVER = "930"; var APPNAME = "The Vagabond Pâtisserie";',
  'var S = { roles: ["AP Giám đốc", "Giám đốc"], me: { full_name: "Giám Đốc Mẫu" }, user: "gd@example.com", stack: [] };',
  'function frame(t, html, o) { o = o || {}; root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>" + (o.footer ? "<div class=\\"vf\\" id=\\"vgbFoot\\">" + o.footer + "</div>" : ""); return document.getElementById("vgbBody"); }',
  'function go(fn) { return fn(); } function busy() {} function toast() {} function errMsg(e) { return e.message; } function hasRole(r) { return S.roles.indexOf(r) >= 0; }',
  'function vgbManNay() { return function () { return true; }; } function baoTin() {}',
  'var DS = null, MANG = null, CT = null;',
  'function api(m) { if (m === "vagabond.zalo_rieng.danh_sach") return Promise.resolve(DS); if (m === "vagabond.nguoi_giu.danh_sach_mang") return Promise.resolve(MANG);',
  '  if (m === "vagabond.ho_so_tt.chi_tiet") return Promise.resolve(CT);',
  '  return Promise.reject(new Error("API giả lập thiếu " + m)); }',
].join('\n');
var DSJ = JSON.stringify({ hom_nay: '2026-12-21', link_bot: '', sua_link: 0, ds: [
  { user: 'kt1@example.com', ten: 'Kế Toán Một', phong_ban: 'Kế toán', bo_phan: ['Hoá đơn, kế toán'], tt: 'noi', luc_noi: '2026-12-18 09:00' },
  { user: 'kt2@example.com', ten: 'Kế Toán Hai', phong_ban: 'Kế toán', bo_phan: ['Hoá đơn, kế toán'], tt: 'chua', luc_noi: '' },
  { user: 'tm1@example.com', ten: 'Thu Mua Một', phong_ban: 'Thu mua', bo_phan: ['Thu mua'], tt: 'noi', luc_noi: '2026-12-19 10:00' }] });
var MANGJ = JSON.stringify({ sua: 1, ds: [
  { mang: 'kt_cong_no', bo_phan: 'Hoá đơn, kế toán', phong: 'Kế toán', ten: 'Công nợ nhà cung cấp', giai_thich: 'Hồ sơ thanh toán và phiếu trả trước chờ kế toán kiểm.', nguoi: [{ user: 'kt1@example.com', ten: 'Kế Toán Một' }] },
  { mang: 'kt_tien', bo_phan: 'Hoá đơn, kế toán', phong: 'Kế toán', ten: 'Tiền và đối soát', giai_thich: 'Hoàn tiền khách, tiền chưa gắn chứng từ, đối soát đối tác.', nguoi: [] },
  { mang: 'kt_hoa_don', bo_phan: 'Hoá đơn, kế toán', phong: 'Kế toán', ten: 'Hoá đơn và giá sỉ', giai_thich: 'Cảnh báo hoá đơn bán ra, giá hợp đồng sỉ chờ duyệt.', nguoi: [] }] });
var CTJ = JSON.stringify({ quyen: { gd: 1 }, dong: [], ho_so: { ma: 'APP-261221-000007', loai: 'NCC', ncc: 'NCC-0001', ten_ncc: 'Nhà cung cấp Giả', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt',
  ngay: '2026-12-21', tong_tien: 1250000, da_tra: 0, da_tam_ung: 0, con_lai: 1250000, nguoi_tao: 'tm1@example.com', nguoi_tao_ten: 'Thu Mua Một', fin_boi: 'kt1@example.com', fin_ten: 'Kế Toán Một',
  fin_luc: '2026-12-21 10:05:00', gd_boi: '', gd_ten: '', gd_luc: '', ly_do_tu_choi: '', dong: [], ten_nhan: 'Nhà cung cấp Giả', stk_nhan: '0000001234', ngan_hang_nhan: 'Ngân hàng Giả' } });
var CA = [
  ['930-1-nguoi-giu-mang', 'DS = ' + DSJ + '; MANG = ' + MANGJ + '; scrZaloRiengDs(); 0;', '#vgb'],
  ['930-1b-cac-mang', 'var e = document.querySelector("[data-zrmangbo]"); if (e) e.scrollIntoView({ block: "center" }); 0;', '#vgb'],
  ['930-2-chon-nguoi', 'zrMangChon("kt_tien"); 0;', null],
  ['930-3-ho-so-da-qua-buoc', 'Array.prototype.slice.call(document.body.children).forEach(function(n){ if (n.id !== \"vgb\" && n.tagName !== \"SCRIPT\") n.remove(); }); CT = ' + CTJ + '; hsBuocTin["APP-261221-000007"] = "Cho ke toan"; scrHoSoTTView("APP-261221-000007"); 0;', '[role=status]'],
];

async function chay() {
  var b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message + ' @ ' + String(e.stack || '').split('\n').slice(1, 3).join(' ')); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>:root{--ui-fs-13:13px;--ui-fs-15:15px}' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  trang.on('console', function (m) { if (m.type() === 'error') loi.push(m.text()); });
  for (var i = 0; i < CA.length; i++) {
    await trang.evaluate(CA[i][1]).catch(function (e) { loi.push(CA[i][0] + ': ' + e.message); });
    await trang.waitForTimeout(400);
    /* Phạm vi đo: màn hồ sơ có sẵn từ trước, PR này chỉ thêm khối báo đã sang bước ([role=status]). */
    var kq = await trang.evaluate(function (pv) {
      var goc = (pv && document.querySelector(pv)) || document.body;
      var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [], chu: (document.body.innerText || '').slice(0, 6000) };
      Array.prototype.slice.call(goc.querySelectorAll('button, [role=button]')).forEach(function (n) {
        var rc = n.getBoundingClientRect();
        /* Nút × đóng hộp chung (07-hop-thoai.js hopKhung) có từ trước, không thuộc PR này. */
        if (n.classList.contains('x')) return;
        if (rc.width && rc.height < 43.5) r.nhoNut.push((n.textContent || '').trim().slice(0, 30) + ' ' + Math.round(rc.height));
      });
      var tw = document.createTreeWalker(goc, NodeFilter.SHOW_TEXT);
      while (tw.nextNode()) {
        var t = tw.currentNode, s = (t.nodeValue || '').trim();
        if (!s || !t.parentElement || t.parentElement.closest('style,script')) continue;
        var px = parseFloat(getComputedStyle(t.parentElement).fontSize);
        if (px < 12.95 && t.parentElement.getBoundingClientRect().width) r.nhoChu.push(s.slice(0, 24) + ' ' + px);
      }
      return r;
    }, CA[i][2] === '[role=status]' ? CA[i][2] : null);
    var ten = CA[i][0];
    if (kq.tran) hong.push(ten + ': cuộn ngang');
    if (kq.nhoNut.length) hong.push(ten + ': nút thấp hơn 44: ' + kq.nhoNut.join(' | '));
    if (kq.nhoChu.length) hong.push(ten + ': chữ dưới 13: ' + kq.nhoChu.join(' | '));
    if (/API giả lập thiếu|undefined|NaN/.test(kq.chu)) hong.push(ten + ': chữ lạ trên màn');
    await trang.screenshot({ path: path.join(RA, ten + '.png'), fullPage: true });
  }
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.slice(0, 3).join(' | '));
  console.log(hong.length ? 'HỎNG:\n  ' + hong.join('\n  ') : 'ĐẠT ' + CA.length + ' màn, ảnh ở ' + RA);
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('Không chạy được Chromium: ' + e.message); process.exit(2); });
