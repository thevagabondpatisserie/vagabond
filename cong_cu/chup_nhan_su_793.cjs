/* v793: chụp và đo ô Nhân viên (lọc Địa điểm làm việc, Chức vụ, Loại nhân viên, ảnh đại diện),
 * màn Ngày chính thức từ iPOS và thẻ Ảnh đại diện ở màn Tài khoản trên Chromium 390x844. Chạy
 * ĐÚNG mã các tệp bep/ với API giả lập, CSS nền của app. Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút trong màn cao từ 44 điểm; chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_nhan_su_793.cjs /thu/muc/anh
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
  doc('60-tuyen-dung.js') + '\n' + doc('82-onboard.js') + '\n' + doc('84-thu-viec.js') + '\n' + doc('85-nhan-vien.js') + '\n' + doc('94-nhan-su-them.js') + '\n' + doc('86-chuyen-ho-so.js');
var ANH = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80"><rect width="80" height="80" fill="#c08457"/><circle cx="40" cy="32" r="14" fill="#fde68a"/></svg>');
var STUB = [
  'var root = document.getElementById("vgb"); var NVKQ = null, TVKQ = null; var APPVER = "793"; var APPNAME = "The Vagabond Pâtisserie";',
  'var S = { roles: ["VGB - Phòng Nhân sự"], me: { full_name: "Nhân Viên Mẫu", bo_phan: "" }, user: "mau@example.com", stack: [] };',
  'function frame(t, html, o) { o = o || {}; root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>" + (o.footer ? "<div class=\\"vf\\" id=\\"vgbFoot\\">" + o.footer + "</div>" : ""); return document.getElementById("vgbBody"); }',
  'function go(fn) { return fn(); } function busy() {} function toast() {} function errMsg(e) { return e.message; } function hasRole(r) { return S.roles.indexOf(r) >= 0; }',
  'function shortDep(x) { return x; } function hoiCo() { return Promise.resolve(false); } function obDmy(s) { var m = String(s || "").match(/^(\\d{4})-(\\d{2})-(\\d{2})/); return m ? m[3] + "/" + m[2] + "/" + m[1] : ""; }',
  'function api(m) { if (m === "vagabond.thu_viec.nhan_vien") return Promise.resolve(NVKQ); if (m === "vagabond.chuyen_ho_so.chay_thu_tv") return Promise.resolve(TVKQ);',
  '  if (m === "vagabond.anh_dai_dien.anh_toi") return Promise.resolve({ anh: "" }); return Promise.reject(new Error("API giả lập thiếu " + m)); }',
].join('\n');
function nv(k, ten, o) {
  return Object.assign({ k: k, ho_ten: ten, bo_phan: 'PV', ten_bo_phan: 'Phục vụ', ngay_vao: '2025-06-01', het_thu_viec: '', nhom: 'chinh_thuc', chu: 'Chính thức', mau: 'g',
    phu: 'Chính thức từ 01/08/2025', ho_so: k, ho_so_nhan: ['Đã duyệt', 'g'], ho_so_duyet: 0, xem_ho_so: 1, onboard: '', danh_gia: '', dg_tt: '', nhan_vien: 'E' + k,
    nguon: 'iPOS HRM', chi_nhanh: 'Điểm Quận 1', chuc_vu: 'Nhân viên', loai_nv: 'Toàn thời gian', anh: '', chua_tk: 0 }, o || {});
}
var NV = JSON.stringify({ hom_nay: '2026-12-12', quyen_danh_gia: 1, chuyen_ho_so: 1, dong: [
  nv('1', 'Trần Thị Mai Anh', { anh: ANH }),
  nv('2', 'Lê Văn Bình', { chi_nhanh: 'Điểm Tân Bình', bo_phan: 'BEP', ten_bo_phan: 'Bếp bánh', chuc_vu: 'Quản lý điểm bán' }),
  nv('3', 'Phạm Thu Hà', { chi_nhanh: 'Xưởng sản xuất', loai_nv: 'Bán thời gian', nhom: 'thu_viec', chu: 'Thử việc iPOS', mau: 'y', phu: 'Hết thử việc 07/02/2027', het_thu_viec: '2027-02-07' }),
  nv('4', 'Võ Minh Quân', { chi_nhanh: 'Điểm Tân Bình', nhom: 'thu_viec', chu: 'Quá hạn ghi nhận', mau: 'r', phu: 'Hết thử việc 11/07/2026, chưa ghi nhận Chính thức hay Đã nghỉ', het_thu_viec: '2026-07-11' }),
  nv('5', 'Đỗ Ngọc Lan', { chi_nhanh: '' })] });
function tv(e, ten, kq, o) { return Object.assign({ so_dong: 2, email: e + '@example.com', ho_ten: ten, bd: '2026-05-14', kt: '2026-07-13', ngay: '', ho_so: 'HS', kq: kq, ly_do: '', tt: kq === 'thu_viec' ? 'dang' : 'dat' }, o || {}); }
var TV = JSON.stringify({ hom_nay: '2026-12-12', dong: [tv('mai.anh', 'Trần Thị Mai Anh', 'chinh_thuc', { ngay: '2026-07-14' }), tv('binh.le', 'Lê Văn Bình', 'thu_viec', { bd: '2026-12-10', kt: '2027-02-07', ngay: '2027-02-07' }),
  tv('ha.pham', 'Phạm Thu Hà', 'giu', { ly_do: 'Đã có đúng ngày chính thức.' }), tv('khong.co', 'Nguyễn Văn Khách', 'khong_thay', { ly_do: 'Không có hồ sơ nhân sự nào mang email này.' }),
  tv('quan.vo', 'Võ Minh Quân', 'loi', { kt: '', ly_do: 'Thiếu ngày kết thúc thử việc.' })], dem: { chinh_thuc: 1, thu_viec: 1, giu: 1, khong_thay: 1, loi: 1 } });
var CA = [
  ['793-1-nhan-vien', 'NVKQ = ' + NV + '; nvLocS = nvLocMoi(); scrNv();'],
  ['793-2-loc-dia-diem', 'nvLocS.dd = "Điểm Tân Bình"; nvVe();'],
  ['793-3-ngay-chinh-thuc', 'TVKQ = ' + TV + '; tviS = tviKhoi(); tviS.tep = "x"; tviS.tenTep = "ky-thu-viec.xlsx"; tviChayThu();'],
  ['793-4-chua-chon-tep', 'tviS = null; scrTvIpos();'],
  ['793-6-chuyen-ho-so', 'chsS = null; scrChuyenHs();'],
  /* Màn Tài khoản: chỉ đo thẻ Ảnh đại diện mới; dòng Vai trò, tên app cũ (12, 12,5 điểm) có từ trước bản này. */
  ['793-5-tai-khoan', 'scrAccount();', 'acAnhThe'],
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
