/* v794: chụp và đo màn Biến động nhân sự (danh sách, phiếu Báo nghỉ việc, Đổi lương, chức vụ), màn
 * Phép đã dùng từ iPOS và thẻ Gửi Phòng Nhân sự của Bảng chấm công trên Chromium 390x844. Chạy
 * ĐÚNG mã các tệp bep/ với API giả lập, CSS nền của app. Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút trong màn cao từ 44 điểm; chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_nhan_su_794.cjs /thu/muc/anh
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
var NEN = doc('00-nen.js'), NK = doc('06-nhap-kho-kiem-ke.js');
var a = NEN.indexOf('var CSS = `') + 'var CSS = `'.length, CSS = NEN.slice(a, NEN.indexOf('`;', a));
var HAM = ['h', 'money', 'vgbChuan', 'vgbKhop', 'sheet', 'confirmSheet'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' +
  layHam(doc('09-tinh-tien-quay.js'), 'posChipNut') + '\n' + layHam(doc('13-khuyen-mai.js'), 'kmHangChip') + '\n' +
  ['acAnhVe', 'acDatAnh', 'acTaiAnh', 'scrAccount'].map(function (t) { return layHam(NK, t); }).join('\n') + '\n' +
  doc('60-tuyen-dung.js') + '\n' + doc('82-onboard.js') + '\n' + doc('84-thu-viec.js') + '\n' + doc('85-nhan-vien.js') + '\n' + doc('94-nhan-su-them.js') + '\n' + doc('86-chuyen-ho-so.js') + '\n' + doc('87-cham-cong.js') + '\n' + layHam(doc('90-bang-cong.js'), 'bcThePns');
var STUB = [
  'var root = document.getElementById("vgb"); var BDKQ = null, CUKQ = null, PDIKQ = null; var APPVER = "794"; var APPNAME = "The Vagabond Pâtisserie";',
  'var S = { roles: ["Accounts Manager"], me: { full_name: "Kế Toán Mẫu", bo_phan: "" }, user: "kt@example.com", stack: [] };',
  'function frame(t, html, o) { o = o || {}; root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>" + (o.footer ? "<div class=\\"vf\\" id=\\"vgbFoot\\">" + o.footer + "</div>" : ""); return document.getElementById("vgbBody"); }',
  'function go(fn) { return fn(); } function busy() {} function toast() {} function errMsg(e) { return e.message; } function hasRole(r) { return S.roles.indexOf(r) >= 0; }',
  'function shortDep(x) { return x; } function hoiCo() { return Promise.resolve(false); } function obDmy(s) { var m = String(s || "").match(/^(\\d{4})-(\\d{2})-(\\d{2})/); return m ? m[3] + "/" + m[2] + "/" + m[1] : ""; }',
  'function api(m) { if (m === "vagabond.bien_dong_ns.ds") return Promise.resolve(BDKQ); if (m === "vagabond.bien_dong_ns.cu_cua") return Promise.resolve(CUKQ);',
  '  if (m === "vagabond.chuyen_ho_so.loai_phep") return Promise.resolve({ loai: [{ ma: "phep", ten: "Nghỉ phép năm", ngay_nam: 12 }], nam: 2026 });',
  '  if (m === "vagabond.chuyen_ho_so.chay_thu_phep") return Promise.resolve(PDIKQ); return Promise.reject(new Error("API giả lập thiếu " + m)); }',
].join('\n');
function p(ma, ten, loai, tt, mau, o) {
  return Object.assign({ ma: ma, ho_ten: ten, loai: loai, tt: tt, mau: mau, ngay: '2026-12-31', ten_bo_phan: 'Phục vụ', noi_dung: '', ly_do: '', ap_ghi: '',
    nguoi_de_xuat: 'Quản Lý Mẫu', luc: '10/12 09:30', duyet_duoc: 1, huy_duoc: 1, ban_luu: 0, den_han: 0 }, o || {});
}
var BD = JSON.stringify({ hom_nay: '2026-12-12', dong: [
  p('BD1', 'Trần Thị Mai Anh', 'Nghỉ việc', 'Chờ duyệt', 'y', { ly_do: 'Chuyển chỗ ở về quê', bao_truoc: ['Báo trước 21 ngày, dưới 30 ngày', 'y'] }),
  p('BD2', 'Lê Văn Bình', 'Thay đổi', 'Chờ duyệt', 'y', { ngay: '2027-01-01', ten_bo_phan: 'Bếp bánh', noi_dung: 'Lương 7.000.000 đ/tháng (cũ 6.500.000 đ) · Chức vụ Quản lý điểm bán' }),
  p('BD3', 'Phạm Thu Hà', 'Thay đổi', 'Đã áp dụng', 'g', { ngay: '2026-12-01', noi_dung: 'Loại nhân viên Toàn thời gian (cũ Bán thời gian)', ap_ghi: 'Đã ghi vào hồ sơ.' }),
  p('BD4', 'Võ Minh Quân', 'Nghỉ việc', 'Từ chối', 'r', { ngay: '2026-11-30', ly_do: 'Nghỉ học thêm' })] });
var CU = JSON.stringify({ cu: { cach_luong: 'Theo tháng', luong: 6500000, ten_phu_cap: 'Ăn trưa', phu_cap: 500000, chuc_vu: 'Nhân viên', loai_nv: 'Toàn thời gian', bo_phan: 'BEP', chi_nhanh: 'Điểm Quận 1' },
  chon: { chuc_vu: { 'Nhân viên': 1, 'Quản lý điểm bán': 1, 'Trưởng bộ phận': 1 }, loai_nv: { 'Toàn thời gian': 1, 'Bán thời gian': 1 }, bo_phan: { BEP: 'Bếp bánh', PV: 'Phục vụ' }, chi_nhanh: {} } });
function ph(e, ten, kq, so, o) { return Object.assign({ so_dong: 2, email: e + '@example.com', ho_ten: ten, so: so, cu: null, kq: kq, ly_do: '' }, o || {}); }
var PDI = JSON.stringify({ loai_nghi: 'phep', ten_loai: 'Nghỉ phép năm', nam: 2026, dong: [ph('mai.anh', 'Trần Thị Mai Anh', 'se_ghi', 2.5), ph('binh.le', 'Lê Văn Bình', 'giu', 3, { cu: 3, ly_do: 'Đã có đúng số này.' }),
  ph('khong.co', 'Nguyễn Văn Khách', 'khong_thay', 1, { ly_do: 'Không có hồ sơ nhân sự nào mang email này.' }), ph('quan.vo', 'Võ Minh Quân', 'loi', null, { ly_do: 'Số ngày phải là bội của 0,5.' })],
  dem: { se_ghi: 1, giu: 1, khong_thay: 1, loi: 1 } });
var PNS1 = JSON.stringify({ thang: '2026-12', ky: { khoa: 0, ban: 0 }, ngay_khoa_ky: 2, gui_luong_tu: '2027-01', co_email: 1, ke_toan: 1, luot: [] });
var PNS2 = JSON.stringify({ thang: '2027-01', ky: { khoa: 1, ban: 2, luc: '02/02 07:10', tu_dong: 1 }, ngay_khoa_ky: 2, gui_luong_tu: '2027-01', co_email: 1, ke_toan: 1,
  luot: [{ ban: 1, lan: 1, tt: 'Không gửi', mau: 'x', loi: 'Kỳ công đã mở lại, bản này không gửi.' }, { ban: 2, lan: 2, tt: 'Đã gửi', mau: 'g', luc: '02/02 07:12', nhan: 'pns@example.com', so_nguoi: 63 }] });
var CA = [
  ['794-1-bien-dong', 'BDKQ = ' + BD + '; bdS = { tt: "", loai: "", ky: "", tim: "" }; scrBienDong();'],
  ['794-2-bien-dong-cho-duyet', 'bdS.tt = "Chờ duyệt"; bdVe();'],
  ['794-3-doi-luong-chuc-vu', 'CUKQ = ' + CU + '; bdTay = null; scrBdTao("HS2", "Lê Văn Bình", "Thay đổi");'],
  ['794-4-bao-nghi-viec', 'bdTay = null; scrBdTao("HS1", "Trần Thị Mai Anh", "Nghỉ việc");'],
  ['794-5-phep-ipos', 'PDIKQ = ' + PDI + '; pdiS = null; scrPhepIpos().then(function () { pdiS.tep = "x"; pdiS.ten = "phep-da-dung.xlsx"; return pdiChayThu(); });'],
  ['794-6-the-pns-chua-khoa', 'frame("Bảng chấm công", bcThePns(' + PNS1 + '));'],
  ['794-7-the-pns-da-gui', 'frame("Bảng chấm công", bcThePns(' + PNS2 + '));'],
];

async function chay() {
  var b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  for (var i = 0; i < CA.length; i++) {
    await trang.evaluate(CA[i][1]);
    await trang.waitForTimeout(300);
    var kq = await trang.evaluate(function (vung) {
      var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [] };
      Array.prototype.slice.call(document.querySelectorAll('#vgb button, #vgb [role=button], #vgb label.btn')).forEach(function (n) {
        var rc = n.getBoundingClientRect();
        if (rc.width && rc.height < 43.5) r.nhoNut.push((n.textContent || '').trim().slice(0, 30) + ' ' + Math.round(rc.height));
      });
      var tw = document.createTreeWalker(document.getElementById(vung || 'vgbBody'), NodeFilter.SHOW_TEXT);
      while (tw.nextNode()) {
        var t = tw.currentNode, s = (t.nodeValue || '').trim();
        if (!s || !t.parentElement) continue;
        var px = parseFloat(getComputedStyle(t.parentElement).fontSize);
        if (px < 12.95 && t.parentElement.getBoundingClientRect().width) r.nhoChu.push(s.slice(0, 24) + ' ' + px);
      }
      return r;
    }, CA[i][2] || '');
    var ten = CA[i][0];
    if (kq.tran) hong.push(ten + ': cuộn ngang');
    if (kq.nhoNut.length) hong.push(ten + ': nút thấp hơn 44: ' + kq.nhoNut.join(' | '));
    if (kq.nhoChu.length) hong.push(ten + ': chữ dưới 13: ' + kq.nhoChu.join(' | '));
    /* Chụp cả thân màn (thân màn tự cuộn trong khung app): mở rộng chiều cao để thấy mọi dòng. */
    await trang.addStyleTag({ content: 'html,body,#vgb,.vb{height:auto!important;max-height:none!important;overflow:visible!important;position:static!important}' });
    await trang.screenshot({ path: path.join(RA, ten + '.png'), fullPage: true });
  }
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.slice(0, 3).join(' | '));
  console.log(hong.length ? 'HỎNG\n' + hong.join('\n') : 'ĐẠT: ' + CA.length + ' màn, không cuộn ngang, nút từ 44, chữ từ 13');
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('LỖI ' + e.message); process.exit(2); });
