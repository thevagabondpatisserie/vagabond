/* v830 (#760 M06b): chụp và đo phần Phương án quảng cáo (nháp) của màn Lãi GrabFood trên Chromium 390x844, chạy ĐÚNG mã của màn trong
 * 80-chi-phi-meta.js cùng các hàm chip dùng chung (87-cham-cong.js, 09-tinh-tien-quay.js), API giả lập, CSS nền
 * của app. Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút trong màn cao từ 44 điểm; chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_grab_qc_830.cjs /thu/muc/anh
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
var HAM = ['h', 'money', 'anhMon'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' + layHam(doc('09-tinh-tien-quay.js'), 'posChipNut') + '\n' +
  CC.slice(CC.indexOf('var CC_MAU'), CC.indexOf('var ccKq')) + '\n' +
  ['ccChip', 'ccNutChip', 'ccCongTac', 'ccHang', 'ccNhanHang', 'ccCho', 'ccLoi', 'ccGanBam'].map(function (t) { return layHam(CC, t); }).join('\n') + '\n' +
  QC.slice(QC.indexOf('/* v829 #760 M06a'));
var STUB = [
  'var root = document.getElementById("vgb"); var KQ = null;',
  'function frame(t, html) { root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>"; return document.getElementById("vgbBody"); }',
  'function go(fn) { return fn(); } function toast() {} function errMsg(e) { return e.message; } function hoiChon() { return Promise.resolve(null); }',
  'function hopKhung() { return { box: {}, ov: {}, dong: function () {} }; }',
  'var QC = null; function api(m) { if (m === "vagabond.grab_lai.lai_grab") return Promise.resolve(KQ); if (m === "vagabond.grab_qc.ds_nhap") return Promise.resolve(QC); return Promise.reject(new Error("API giả lập thiếu " + m)); }'
].join('\n');
function hasRole() { return true; }
var DONG = '[{name:"GLN-1",ngay:"2027-01-07",trang_thai:"Đủ dữ liệu",chu_tt:"g",so_don:13,so_don_du:13,do_phu:100,thuc_nhan_don:2860000,gia_von:910000,lai_truoc_qc:585000,qc_cp:70000,ly_do:"",ngay_loai:0},' +
  '{name:"GLN-2",ngay:"2027-01-06",trang_thai:"Chưa đủ dữ liệu",chu_tt:"y",so_don:11,so_don_du:9,do_phu:81.8,thuc_nhan_don:2420000,gia_von:700000,lai_truoc_qc:405000,qc_cp:70000,ly_do:"Đơn GF-7A2 chưa nối chắc hoá đơn bán.\\nĐơn GF-7B9: Hoá đơn chưa trừ kho đủ, giá vốn chưa đủ căn cứ.",ngay_loai:0},' +
  '{name:"GLN-3",ngay:"2027-01-04",trang_thai:"Thiếu báo cáo",chu_tt:"r",so_don:0,so_don_du:0,do_phu:0,thuc_nhan_don:0,gia_von:0,lai_truoc_qc:0,qc_cp:0,ly_do:"Chưa có báo cáo GrabFood của ngày này; máy tự tính lại khi thư tới.",ngay_loai:0},' +
  '{name:"GLN-4",ngay:"2027-01-01",trang_thai:"Đủ dữ liệu",chu_tt:"g",so_don:8,so_don_du:8,do_phu:100,thuc_nhan_don:1760000,gia_von:560000,lai_truoc_qc:360000,qc_cp:0,ly_do:"",ngay_loai:1}]';
var CH = 'cua_hang:[{ma:"5-A",ten:"Trần Cao Vân"},{ma:"5-B",ten:"Delivery Kitchen"},{ma:"5-C",ten:"NVH Thanh Niên"}],merchant:"5-A",kenh:"GrabFood",co_qc:true,kenh_ds:[{ma:"GrabFood",so:3},{ma:"ShopeeFood",so:2}],lan_tinh:"2027-01-08 09:27:00"';
var DEM = 'dem_tt:[{t:"Đủ dữ liệu",so:2},{t:"Chưa đủ dữ liệu",so:1},{t:"Thiếu báo cáo",so:1}],tong:{so_don:32,thuc_nhan_don:7040000,gia_von:2170000,lai_truoc_qc:1350000,qc_cp:140000}';
var DG = '{ngay_chay:["2027-01-05","2027-01-06","2027-01-07"],so_don_chay:34,so_don_nen:30,tang_don:4,don_quy_nguon:12,lai_tang_truoc_qc:180000,lai_sau_tiem_chiu:180000,lai_neu_tu_tra:-30000,qc_tiem_chiu:0,chi_phi_moi_don_tang:52500,hoa_von_don:5,tin_cay:"Cao",ly_do:[]}';
var KQ0 = '({dong:' + DONG + ',danh_gia:' + DG + ',' + CH + ',' + DEM + '})';
var CHAN = '["Grab chưa có API quảng cáo chính thức cho đối tác Việt Nam: API đối tác GrabFood chỉ có khuyến mãi giảm giá, không có quảng cáo. Phương án chỉ là nháp, người làm tay trên app Grab Merchant.","Trần chi thật đang là 0 đ.","Ngân sách 210.000 đ vượt ngưỡng kiểm 180.000 đ, cần giám đốc duyệt riêng.","Chưa biết số dư tài khoản quảng cáo Grab.","Chưa rõ còn chiến dịch dùng chung tài khoản hay không.","Chưa biết hạn gói tín dụng quảng cáo.","Chưa biết phí ngoài gói tín dụng.","Tự chạy chưa có chính sách được duyệt riêng."]';
var ND = '{doi_chung:{truoc:["2026-12-29","2026-12-30","2026-12-31"],sau:["2027-01-12","2027-01-13","2027-01-14"]},kich_ban:[{tang_don:4,lai_tai_tro:null,lai_tu_tra:-30000},{tang_don:5,lai_tai_tro:null,lai_tu_tra:15000},{tang_don:6,lai_tai_tro:null,lai_tu_tra:60000}],' +
  'mon:[{item:"CRO-01",ten:"Croissant bơ",anh:"",lai_moi_phan:40000,ly_do:"Lãi 40.000 đ mỗi phần, tồn 40 đủ cho 3 ngày."},{item:"PAC-01",ten:"Pain au chocolat",anh:"",lai_moi_phan:38000,ly_do:"Lãi 38.000 đ mỗi phần, món làm theo đơn (không giữ tồn)."}],' +
  'mon_loai:[{item:"TRA-01",ten:"Trà đào cam sả",anh:"",ly_do:"Chưa đủ giá vốn thực tế hoặc tiền thực nhận để tính lãi."},{item:"TAR-01",ten:"Tart chanh",anh:"",ly_do:"Tồn 3 phần, cần khoảng 6 phần cho 3 ngày."}],tu_khoa:["croissant","bánh sừng bò","croissant bơ","pain au chocolat","bánh sừng bò sô cô la"]}';
var BAN = '[{name:"GQC-2",phien_ban:2,trang_thai:"Nháp",tu_ngay:"2027-01-05",den_ngay:"2027-01-07",so_ngay:3,ngan_sach_ngay:70000,tong_ngan_sach:210000,tran_that:0,nguong_kiem:180000,nguong_so_du:280000,lai_moi_don:45000,hoa_von_don:5,chan:' + CHAN + ',noi_dung:' + ND + ',tao_luc:"2027-01-04 10:12:00"},' +
  '{name:"GQC-1",phien_ban:1,trang_thai:"Đã thay",tu_ngay:"2027-01-05",den_ngay:"2027-01-09",so_ngay:5,ngan_sach_ngay:50000,tong_ngan_sach:250000,chan:[],noi_dung:{}}]';
var KA = '"Grab chưa có API quảng cáo chính thức cho đối tác Việt Nam: API đối tác GrabFood chỉ có khuyến mãi giảm giá, không có quảng cáo. Phương án chỉ là nháp, người làm tay trên app Grab Merchant."';
var CA = [
  ['830-1-phuong-an-nhap', '({ban:' + BAN + ',duoc_lap:true,khong_api:' + KA + ',tran_that:0})', ''],
  ['830-2-lap-phuong-an', '({ban:' + BAN + ',duoc_lap:true,khong_api:' + KA + ',tran_that:0})', 'GLQ.mo = true;'],
  ['830-3-chua-co-phuong-an', '({ban:[],duoc_lap:true,khong_api:' + KA + ',tran_that:0})', '']
];

async function chay() {
  var b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  for (var i = 0; i < CA.length; i++) {
    await trang.evaluate('GLQ.mo = false; KQ = ' + KQ0 + '; QC = ' + CA[i][1] + '; ' + CA[i][2] + ' scrGrabLai();');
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
    await trang.setViewportSize({ width: 390, height: 2400 });
    var hop = await trang.evaluate(function () { var t = Array.prototype.slice.call(document.querySelectorAll('#vgbBody div')).filter(function (x) { return x.textContent === 'Phương án quảng cáo (nháp)'; })[0]; var r = t.getBoundingClientRect(); return { y: Math.max(0, r.top - 8) }; });
    await trang.screenshot({ path: path.join(RA, ten + '.png'), clip: { x: 0, y: hop.y, width: 390, height: Math.min(1500, 2400 - hop.y) } });
    await trang.setViewportSize({ width: 390, height: 844 });
  }
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.slice(0, 3).join(' | '));
  console.log(hong.length ? 'HỎNG:\n- ' + hong.join('\n- ') : 'Đạt: không cuộn ngang, nút từ 44 điểm, chữ từ 13 điểm.');
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('Lỗi chạy: ' + e.message); process.exit(2); });
