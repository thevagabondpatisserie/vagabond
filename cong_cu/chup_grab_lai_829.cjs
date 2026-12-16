/* v829 (#760 M06a), v834 thêm ShopeeFood: chụp và đo màn Lãi GrabFood trên Chromium 390x844, chạy ĐÚNG mã của màn trong
 * 80-chi-phi-meta.js cùng các hàm chip dùng chung (87-cham-cong.js, 09-tinh-tien-quay.js), API giả lập, CSS nền
 * của app. Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút trong màn cao từ 44 điểm; chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_grab_lai_829.cjs /thu/muc/anh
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
var NEN = doc('00-nen.js'), CC = doc('87-cham-cong.js'), QC = doc('80-chi-phi-meta.js');
var a = NEN.indexOf('var CSS = `') + 'var CSS = `'.length, CSS = NEN.slice(a, NEN.indexOf('`;', a));
var HAM = ['h', 'money'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' + layHam(doc('09-tinh-tien-quay.js'), 'posChipNut') + '\n' +
  CC.slice(CC.indexOf('var CC_MAU'), CC.indexOf('var ccKq')) + '\n' +
  ['ccChip', 'ccNutChip', 'ccCongTac', 'ccHang', 'ccNhanHang', 'ccCho', 'ccLoi', 'ccGanBam'].map(function (t) { return layHam(CC, t); }).join('\n') + '\n' +
  QC.slice(QC.indexOf('/* v829 #760 M06a'));
var STUB = [
  'var root = document.getElementById("vgb"); var KQ = null;',
  'function frame(t, html) { root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>"; return document.getElementById("vgbBody"); }',
  'function go(fn) { return fn(); } function toast() {} function errMsg(e) { return e.message; } function hoiChon() { return Promise.resolve(null); }',
  'function hopKhung() { return { box: {}, ov: {}, dong: function () {} }; }',
  'function api(m) { if (m === "vagabond.grab_lai.lai_grab") return Promise.resolve(KQ); if (m === "vagabond.grab_qc.ds_nhap") return Promise.resolve({ban:[],duoc_lap:true,khong_api:"Grab chưa có API quảng cáo chính thức cho đối tác Việt Nam.",tran_that:0}); return Promise.reject(new Error("API giả lập thiếu " + m)); }'
].join('\n');
function hasRole() { return true; }
var DONG = '[{name:"GLN-1",ngay:"2027-01-07",trang_thai:"Đủ dữ liệu",chu_tt:"g",so_don:13,so_don_du:13,do_phu:100,thuc_nhan_don:2860000,gia_von:910000,lai_truoc_qc:585000,qc_cp:70000,ly_do:"",ngay_loai:0},' +
  '{name:"GLN-2",ngay:"2027-01-06",trang_thai:"Chưa đủ dữ liệu",chu_tt:"y",so_don:11,so_don_du:9,do_phu:81.8,thuc_nhan_don:2420000,gia_von:700000,lai_truoc_qc:405000,qc_cp:70000,ly_do:"Đơn GF-7A2 chưa nối chắc hoá đơn bán.\\nĐơn GF-7B9: Hoá đơn chưa trừ kho đủ, giá vốn chưa đủ căn cứ.",ngay_loai:0},' +
  '{name:"GLN-3",ngay:"2027-01-04",trang_thai:"Thiếu báo cáo",chu_tt:"r",so_don:0,so_don_du:0,do_phu:0,thuc_nhan_don:0,gia_von:0,lai_truoc_qc:0,qc_cp:0,ly_do:"Chưa có báo cáo GrabFood của ngày này; máy tự tính lại khi thư tới.",ngay_loai:0},' +
  '{name:"GLN-4",ngay:"2027-01-01",trang_thai:"Đủ dữ liệu",chu_tt:"g",so_don:8,so_don_du:8,do_phu:100,thuc_nhan_don:1760000,gia_von:560000,lai_truoc_qc:360000,qc_cp:0,ly_do:"",ngay_loai:1}]';
var CH = 'cua_hang:[{ma:"5-A",ten:"Trần Cao Vân"},{ma:"5-B",ten:"Delivery Kitchen"},{ma:"5-C",ten:"NVH Thanh Niên"}],merchant:"5-A",kenh:"GrabFood",co_qc:true,kenh_ds:[{ma:"GrabFood",so:3},{ma:"ShopeeFood",so:2}],lan_tinh:"2027-01-08 09:27:00"';
var DEM = 'dem_tt:[{t:"Đủ dữ liệu",so:2},{t:"Chưa đủ dữ liệu",so:1},{t:"Thiếu báo cáo",so:1}],tong:{so_don:32,thuc_nhan_don:7040000,gia_von:2170000,lai_truoc_qc:1350000,qc_cp:140000}';
var DG = '{ngay_chay:["2027-01-05","2027-01-06","2027-01-07"],so_don_chay:34,so_don_nen:30,tang_don:4,don_quy_nguon:12,lai_tang_truoc_qc:180000,lai_sau_tiem_chiu:180000,lai_neu_tu_tra:-30000,qc_tiem_chiu:0,chi_phi_moi_don_tang:52500,hoa_von_don:5,tin_cay:"Cao",ly_do:[]}';
var CA = [
  ['829-1-lai-grab-danh-gia', '({dong:' + DONG + ',danh_gia:' + DG + ',' + CH + ',' + DEM + '})'],
  ['829-2-chua-du-doi-chung', '({dong:' + DONG + ',danh_gia:{ngay_chay:["2027-01-05","2027-01-06"],tin_cay:"Chưa đủ dữ liệu",ly_do:["Ngày 06/01 chưa đủ dữ liệu.","Ngày 05/01 không có ngày đối chứng cùng thứ đủ dữ liệu."]},' + CH + ',' + DEM + '})'],
  ['834-1-shopeefood', '({dong:' + DONG.replace(/GrabFood/g, 'ShopeeFood').replace(/qc_cp:70000/g, 'qc_cp:0') + ',danh_gia:null,cua_hang:[{ma:"90000001",ten:"Trần Cao Vân"},{ma:"90000002",ten:"Delivery Kitchen"}],merchant:"90000001",kenh:"ShopeeFood",co_qc:false,kenh_ds:[{ma:"GrabFood",so:3},{ma:"ShopeeFood",so:2}],lan_tinh:"2027-01-08 09:27:00",' + DEM + '})'],
  ['829-3-chua-co-so', '({dong:[],danh_gia:null,cua_hang:[],merchant:"",kenh:"GrabFood",co_qc:true,kenh_ds:[{ma:"GrabFood",so:0},{ma:"ShopeeFood",so:0}],lan_tinh:"",dem_tt:[{t:"Đủ dữ liệu",so:0},{t:"Chưa đủ dữ liệu",so:0},{t:"Thiếu báo cáo",so:0}],tong:{}})']
];

async function chay() {
  var b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  for (var i = 0; i < CA.length; i++) {
    await trang.evaluate('KQ = ' + CA[i][1] + '; scrGrabLai();');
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
    /* thân màn cuộn trong khung: nới cao cửa sổ cho ảnh thấy cả phần Theo ngày, chụp xong trả về 844 */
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
