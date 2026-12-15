/* v699: chụp và đo màn Phiếu onboard (bốn bước) và Cài đặt nhân sự trên Chromium
 * 390x844, chạy ĐÚNG mã 82-onboard.js cùng các hàm nền (sheet, confirmSheet,
 * promptSheet, posChipNut, kmHangChip, tdCongTac) với API giả lập, CSS nền của app.
 * Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút, chip trong màn cao từ 44 điểm; chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_onboard_699.cjs /thu/muc/anh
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
var HAM = ['h', 'money', 'today', 'sheet', 'confirmSheet', 'promptSheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(doc('09-tinh-tien-quay.js'), 'posChipNut'), layHam(doc('13-khuyen-mai.js'), 'kmHangChip'), layHam(doc('60-tuyen-dung.js'), 'tdCongTac')])
  .join('\n') + '\nvar tdKq = null;\n' + doc('82-onboard.js');
var PHIEU = '{ho_ten:"Phan Gia Huy",sdt:"0900000318",email:"giahuy@example.com",bo_phan:"Giao hàng - VGB",ten_bo_phan:"Giao hàng",truong_bo_phan:"Người phụ trách Giao hàng",' +
  'noi_lam:"Bếp NVT",hinh_thuc:"Toàn thời gian",ngay_bat_dau:"2026-12-01",luong_chinh_thuc:7000000,ten_phu_cap:"Xe máy cá nhân",phu_cap:500000,ty_le_thu_viec:85,thang_thu_viec:2,het_thu_viec:"2027-01-31"}';
var STUB = [
  'var root = document.getElementById("vgb"); var VAI = ["VGB - Tuyển dụng"]; var KQ = null;',
  'function hasRole(r) { return VAI.indexOf(r) >= 0; }',
  'function frame(t, html, o) { o = o || {}; root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>"; return document.getElementById("vgbBody"); }',
  'function go(fn) { return fn(); } function busy() {} function toast() {} function errMsg(e) { return e.message; }',
  'function man(tt, quyen, them) { var q = {luu:0,de_xuat:0,duyet:0,tra_lai:0,gui:0,pns_duyet:0,pns_tra_lai:0}; for (var k in quyen) q[k] = quyen[k];',
  '  return Object.assign({ma: tt ? "OB-26-11-0001" : "", ung_vien:"UV-26-11-0007", trang_thai: tt, ban_luu: 3, phieu: ' + PHIEU + ', quyen: q, ghi_nhan_thay: 1, co_email_pns: 1,',
  '    email_pns: ["nhansu@example.com"], email_tt: "", gui_lan: 0, ly_do_tra_lai: "", tra_lai_boi: "",',
  '    lua_chon: {cach_tinh_luong:["Theo tháng","Theo giờ"], hinh_thuc:["Toàn thời gian","Bán thời gian","Thời vụ"], phan_loai:["Chính thức","Thực tập"], noi_lam:["Bếp NVT","Xưởng Mẫu"],',
  '      thoi_han_hd:["1 tháng","3 tháng","6 tháng","12 tháng","24 tháng","36 tháng","Không xác định thời hạn"]},',
  '    xem_truoc: {tieu_de: "Onboard nhân viên mới: Phan Gia Huy, bắt đầu 01/12/2026", than: "Kính gửi Phòng Nhân sự, The Vagabond Pâtisserie gửi thông tin nhân viên mới như sau:\\n\\n1. Họ và tên: Phan Gia Huy\\n2. Số điện thoại: 0900000318\\n3. Email: giahuy@example.com\\n4. Bộ phận: Giao hàng, trưởng bộ phận: Người phụ trách Giao hàng\\n5. Ngày bắt đầu tính lương: 01/12/2026\\n6. Lương chính thức: 7.000.000 đ/tháng, phụ cấp xe máy cá nhân 500.000 đ/tháng\\n7. Lương thử việc: 85% lương chính thức\\n8. Thời gian thử việc: 2 tháng từ 01/12/2026, tới 31/01/2027"},',
  '    nhat_ky: [{luc:"2026-11-28 13:50:00",nguoi:"Quản lý",viec:"Đề xuất onboard",ghi_chu:""},{luc:"2026-11-28 14:02:00",nguoi:"Kế toán",viec:"Duyệt đề xuất",ghi_chu:""}]}, them || {}); }',
  'function api(m) { if (m === "vagabond.onboard.xem") return Promise.resolve(KQ);',
  '  if (m === "vagabond.onboard.cai_dat_xem") return Promise.resolve({tho:{ty_le_thu_viec:null,thang_thu_viec:null,dong_gui_ke_toan:null},mac_dinh:{ty_le_thu_viec:85,thang_thu_viec:2,dong_gui_ke_toan:1,tieu_de_email:"Onboard nhân viên mới: {ho_ten}, bắt đầu {ngay_bat_dau}",loi_mo_dau:"Kính gửi Phòng Nhân sự"},',
  '    email_phong_nhan_su:["nhansu@example.com"],tai_khoan_phong_nhan_su:"",ten_tai_khoan:"",tai_khoan_chon:[{k:"pns@example.com",ten:"Phòng Nhân sự"}]});',
  '  return Promise.reject(new Error("API giả lập thiếu " + m)); }',
].join('\n');

async function chay() {
  var b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  async function doDo(ten) {
    var kq = await trang.evaluate(function () {
      var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [] };
      var goc = document.getElementById('vgbBody');
      Array.prototype.slice.call(goc.querySelectorAll('button, [role=button], input')).forEach(function (n) {
        var rc = n.getBoundingClientRect();
        if (rc.width && rc.height < 43.5) r.nhoNut.push((n.textContent || n.id || '').trim().slice(0, 30) + ' ' + Math.round(rc.height));
      });
      var tw = document.createTreeWalker(goc, NodeFilter.SHOW_TEXT);
      while (tw.nextNode()) {
        var t = tw.currentNode, s = (t.nodeValue || '').trim();
        if (!s || !t.parentElement) continue;
        var px = parseFloat(getComputedStyle(t.parentElement).fontSize);
        if (px < 12.95 && t.parentElement.getBoundingClientRect().width) r.nhoChu.push(s.slice(0, 24) + ' ' + px);
      }
      return r;
    });
    if (kq.tran) hong.push(ten + ': cuộn ngang');
    if (kq.nhoNut.length) hong.push(ten + ': nút thấp hơn 44: ' + kq.nhoNut.join(' | '));
    if (kq.nhoChu.length) hong.push(ten + ': chữ dưới 13: ' + kq.nhoChu.join(' | '));
  }
  var CA = [
    ['699-1-de-xuat', '["VGB - Tuyển dụng"]', 'man("", {luu:1, de_xuat:1}, {phieu: Object.assign(' + PHIEU + ', {ngay_bat_dau:null, luong_chinh_thuc:null, phu_cap:null, ten_phu_cap:"", truong_bo_phan:""}), nhat_ky: []})'],
    ['699-2-cho-duyet', '["Accounts Manager"]', 'man("Chờ duyệt", {duyet:1, tra_lai:1}, {nhat_ky: [{luc:"2026-11-28 13:50:00",nguoi:"Quản lý",viec:"Đề xuất onboard",ghi_chu:""}]})'],
    ['699-3-gui', '["Accounts Manager"]', 'man("Đã duyệt", {gui:1})'],
    ['699-4-ghi-nhan', '["Accounts Manager"]', 'man("Đã gửi Phòng Nhân sự", {pns_duyet:1, pns_tra_lai:1})'],
    /* v824: không thử việc (ẩn ô lương thử việc, câu 100%), chip Thời hạn hợp đồng có ngày; phiếu đã gửi chỉ đọc kèm email mới. */
    ['824-1-khong-thu-viec', '["VGB - Tuyển dụng"]', 'man("", {luu:1, de_xuat:1}, {phieu: Object.assign(' + PHIEU + ', {ngay_bat_dau:"2026-12-16", hinh_thuc:"Thời vụ", cach_tinh_luong:"Theo giờ", luong_gio:28000, luong_chinh_thuc:null, phu_cap:null, ten_phu_cap:"", thang_thu_viec:0, ty_le_thu_viec:100, het_thu_viec:null, thoi_han_hd:"6 tháng"}), nhat_ky: []})'],
    ['824-2-co-thu-viec', '["VGB - Tuyển dụng"]', 'man("", {luu:1, de_xuat:1}, {phieu: Object.assign(' + PHIEU + ', {thoi_han_hd:""}), nhat_ky: []})'],
    ['824-3-da-gui', '["Accounts Manager"]', 'man("Đã gửi Phòng Nhân sự", {pns_duyet:1, pns_tra_lai:1}, {phieu: Object.assign(' + PHIEU + ', {ngay_bat_dau:"2026-12-16", hinh_thuc:"Thời vụ", cach_tinh_luong:"Theo giờ", luong_gio:28000, luong_chinh_thuc:null, phu_cap:null, ten_phu_cap:"", thang_thu_viec:0, ty_le_thu_viec:100, het_thu_viec:null, thoi_han_hd:"6 tháng"}),' +
      ' xem_truoc: {tieu_de: "Onboard nhân viên mới: Phan Gia Huy, bắt đầu 16/12/2026", than: "1. Họ và tên: Phan Gia Huy\\n8. Ngày bắt đầu tính lương: 16/12/2026\\n9. Lương chính thức: 28.000 đ/giờ, tính theo giờ công\\n10. Thử việc: không thử việc, hưởng 100% lương giờ từ ngày bắt đầu\\n11. Thời hạn hợp đồng: 6 tháng, hợp đồng lao động từ 16/12/2026 tới 15/06/2027"}})'],
  ];
  for (var i = 0; i < CA.length; i++) {
    await trang.evaluate('VAI = ' + CA[i][1] + '; KQ = ' + CA[i][2] + '; scrObPhieu("UV-26-11-0007");');
    await trang.waitForTimeout(250);
    await doDo(CA[i][0]);
    await trang.screenshot({ path: path.join(RA, CA[i][0] + '.png'), fullPage: true });
    /* v824: màn cuộn trong khung nên ảnh cả trang không tới phần thử việc: chụp riêng thẻ có
       Thời hạn hợp đồng (và thẻ email nếu có). */
    if (CA[i][0].indexOf('824') === 0) {
      await trang.setViewportSize({ width: 390, height: 2600 }); await trang.waitForTimeout(100);
      await trang.locator('.card', { hasText: 'Thời hạn hợp đồng' }).first().screenshot({ path: path.join(RA, CA[i][0] + '-the.png') });
      var mail = trang.locator('[data-obmail]');
      if (await mail.count()) await mail.first().screenshot({ path: path.join(RA, CA[i][0] + '-email.png') });
      await trang.setViewportSize({ width: 390, height: 844 });
    }
  }
  await trang.evaluate('VAI = ["Accounts Manager"]; scrNsCaiDat();');
  await trang.waitForTimeout(250);
  await doDo('699-5-cai-dat');
  await trang.screenshot({ path: path.join(RA, '699-5-cai-dat.png'), fullPage: true });
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.slice(0, 3).join(' | '));
  console.log(hong.length ? 'HỎNG:\n- ' + hong.join('\n- ') : 'Đạt: không cuộn ngang, nút và ô từ 44 điểm, chữ từ 13 điểm.');
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('Lỗi chạy: ' + e.message); process.exit(2); });
