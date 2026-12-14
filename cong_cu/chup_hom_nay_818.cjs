/* v818 (#760 M01, M02): chụp và đo màn Hôm nay trên Chromium 390x844, chạy ĐÚNG mã của màn trong
 * 58-crm.js cùng các hàm chip dùng chung (87-cham-cong.js, 09-tinh-tien-quay.js), API giả lập, CSS nền
 * của app. Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút trong màn cao từ 44 điểm; chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_hom_nay_818.cjs /thu/muc/anh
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
var NEN = doc('00-nen.js'), CC = doc('87-cham-cong.js'), CRM = doc('58-crm.js');
var a = NEN.indexOf('var CSS = `') + 'var CSS = `'.length, CSS = NEN.slice(a, NEN.indexOf('`;', a));
var HAM = ['h', 'money'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' + layHam(doc('09-tinh-tien-quay.js'), 'posChipNut') + '\n' +
  CC.slice(CC.indexOf('var CC_MAU'), CC.indexOf('var ccKq')) + '\n' +
  ['ccChip', 'ccNutChip', 'ccCongTac', 'ccHang', 'ccNhanHang', 'ccCho', 'ccLoi', 'ccGanBam'].map(function (t) { return layHam(CC, t); }).join('\n') + '\n' +
  CRM.slice(CRM.indexOf('/* ==================== v818 Hôm nay'));
var STUB = [
  'var root = document.getElementById("vgb"); var KQ = null;',
  'function frame(t, html) { root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>"; return document.getElementById("vgbBody"); }',
  'function go(fn) { return fn(); } function toast() {} function errMsg(e) { return e.message; } function hoiChon() { return Promise.resolve(null); }',
  'function hopKhung() { return { box: {}, ov: {}, dong: function () {} }; }',
  'function api(m) { if (m === "vagabond.co_hoi.hom_nay") return Promise.resolve(KQ); return Promise.reject(new Error("API giả lập thiếu " + m)); }'
].join('\n');
var DONG = '[{name:"CH-00001",nguon:"Đơn web",kenh:"",ten_khach:"Nguyễn Thị Mẫu",ly_do_chu:"Lỗi hệ thống",muc_tin_cay:"Cao",gia_tri_uoc_tinh:450000,nguon_gia_tri:"Tiền bánh của đơn web",trang_thai:"Mở",chu_tt:"Cần xử lý",mau:"r",hanh_dong:"Mô phỏng, chưa gửi: Tin Zalo",su_kien_luc:"2026-12-14 10:05:00",hoi_thoai:""},' +
  '{name:"CH-00002",nguon:"Chat",kenh:"zalo",ten_khach:"Anh Trần Mẫu",ly_do_chu:"Chưa rõ",muc_tin_cay:"Cao",gia_tri_uoc_tinh:null,nguon_gia_tri:"",trang_thai:"Mở",chu_tt:"Cần xử lý",mau:"r",hanh_dong:"Mô phỏng, chưa gửi: Nhắc trong chat",su_kien_luc:"2026-12-14 08:40:00",hoi_thoai:"HT-000001"},' +
  '{name:"CH-00003",nguon:"Form khách",kenh:"facebook",ten_khach:"Chị Lê Mẫu",ly_do_chu:"Chưa rõ",muc_tin_cay:"Vừa",gia_tri_uoc_tinh:null,nguon_gia_tri:"",trang_thai:"Mở",chu_tt:"Cần xử lý",mau:"r",hanh_dong:"Bỏ qua: Khách chưa đồng ý nhận tin",su_kien_luc:"2026-12-14 07:10:00",hoi_thoai:"HT-000002"}]';
var CHUNG = 'dem_tt:[{t:"Mở",so:3},{t:"Đã tự đóng",so:5},{t:"Đã xử lý",so:2},{t:"Bỏ qua",so:1}],dem_nguon:[{t:"Chat",so:7},{t:"Form khách",so:2},{t:"Đơn web",so:2}],' +
  'tong_ket:{tong:11,tu_dong:5,nhan_vien:3,da_mua:4},dung_khan:0,lan_quet:{luc:"2026-12-14 14:48:00"},quet_tre:false,duoc_lam:true,gio_im:4,tran:2,con_nua:0';
var QT = function (cd) { return '[{ma:"m01_chat",ten:"Chat khách chưa chốt",mo_ta:"Chat đã tới Lên đơn hoặc Thanh toán, tiệm nhắn sau cùng, khách im quá số giờ đã cài.",che_do:"' + cd + '"},' +
  '{ma:"m01_form",ten:"Form khách mở rồi bỏ",mo_ta:"Khách đã mở form đặt bánh nhưng form hết hạn mà chưa gửi.",che_do:"' + cd + '"},' +
  '{ma:"m01_web",ten:"Đơn web bị từ chối",mo_ta:"Khách đặt trên web nhưng hệ thống bán hàng từ chối đơn, khách chưa có đơn khác.",che_do:"Tắt"}]'; };
var CA = [
  ['818-1-sales-can-xu-ly', '({dong:' + DONG + ',quy_tac:' + QT('Mô phỏng') + ',duoc_doi:false,' + CHUNG + '})'],
  ['818-2-giam-doc-quy-tac', '({dong:' + DONG + ',quy_tac:' + QT('Mô phỏng') + ',duoc_doi:true,' + CHUNG + '})'],
  ['818-3-moi-tat', '({dong:[],quy_tac:' + QT('Tắt') + ',duoc_doi:true,dem_tt:[{t:"Mở",so:0},{t:"Đã tự đóng",so:0},{t:"Đã xử lý",so:0},{t:"Bỏ qua",so:0}],dem_nguon:[{t:"Chat",so:0},{t:"Form khách",so:0},{t:"Đơn web",so:0}],tong_ket:{tong:0},dung_khan:0,lan_quet:{},quet_tre:true,duoc_lam:true,gio_im:4,tran:2,con_nua:0})']
];

async function chay() {
  var b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  for (var i = 0; i < CA.length; i++) {
    await trang.evaluate('KQ = ' + CA[i][1] + '; scrHomNay();');
    await trang.waitForTimeout(250);
    var kq = await trang.evaluate(function () {
      var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [] };
      Array.prototype.slice.call(document.querySelectorAll('#vgbBody button, #vgbBody [role=button]')).forEach(function (n) {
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
    if (kq.tran) hong.push(ten + ': cuộn ngang');
    if (kq.nhoNut.length) hong.push(ten + ': nút thấp hơn 44: ' + kq.nhoNut.join(' | '));
    if (kq.nhoChu.length) hong.push(ten + ': chữ dưới 13: ' + kq.nhoChu.join(' | '));
    /* thân màn cuộn trong khung: nới cao cửa sổ cho ảnh thấy cả phần Quy tắc, chụp xong trả về 844 */
    await trang.setViewportSize({ width: 390, height: 1900 });
    await trang.screenshot({ path: path.join(RA, ten + '.png') });
    await trang.setViewportSize({ width: 390, height: 844 });
  }
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.slice(0, 3).join(' | '));
  console.log(hong.length ? 'HỎNG:\n- ' + hong.join('\n- ') : 'Đạt: không cuộn ngang, nút từ 44 điểm, chữ từ 13 điểm.');
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('Lỗi chạy: ' + e.message); process.exit(2); });
