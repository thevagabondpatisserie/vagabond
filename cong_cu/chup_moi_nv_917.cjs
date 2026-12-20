/* v917: chụp và đo màn Mời nhân viên bằng số điện thoại (form chỉ số, màn chép lời mời, danh sách
 * có dòng mời bằng số) và phần Công việc ở tiệm trong Hồ sơ nhân sự trên Chromium 390x844. Chạy
 * ĐÚNG mã các tệp bep/ với API giả lập, CSS nền của app. Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút trong màn cao từ 44 điểm; chữ từ 13 điểm.
 * Chạy: node cong_cu/chup_moi_nv_917.cjs /thu/muc/anh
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
var HAM = ['h', 'money', 'vgbChuan', 'vgbKhop', 'sheet', 'confirmSheet'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' +
  layHam(doc('09-tinh-tien-quay.js'), 'posChipNut') + '\n' + layHam(doc('13-khuyen-mai.js'), 'kmHangChip') + '\n' +
  layHam(doc('84-thu-viec.js'), 'dgChip') + '\n' + layHam(doc('85-nhan-vien.js'), 'nvCach') + '\n' + layHam(doc('60-tuyen-dung.js'), 'tdChuCai') + '\n' + doc('82-onboard.js') + '\n' + doc('83-ho-so-nhan-su.js') + '\n' + doc('98-moi-nhan-vien.js');
var STUB = [
  'var root = document.getElementById("vgb"); var KQ = null, DS = null; var APPVER = "917"; var APPNAME = "The Vagabond Pâtisserie";',
  'var S = { roles: ["Accounts Manager"], me: { full_name: "Kế Toán Mẫu", bo_phan: "" }, user: "kt@example.com", stack: [] };',
  'function frame(t, html, o) { o = o || {}; root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>" + (o.footer ? "<div class=\\"vf\\" id=\\"vgbFoot\\">" + o.footer + "</div>" : ""); return document.getElementById("vgbBody"); }',
  'function go(fn) { return fn(); } function busy() {} function toast() {} function errMsg(e) { return e.message; } function hasRole(r) { return S.roles.indexOf(r) >= 0; }',
  'function vgbManNay() { return true; } function shortDep(x) { return x; } function hoiCo() { return Promise.resolve(false); }',
  'function api(m) { if (m === "vagabond.ho_so_nhan_su.xem") return Promise.resolve(KQ); if (m === "vagabond.moi_nhan_vien.danh_sach") return Promise.resolve(DS);',
  '  return Promise.reject(new Error("API giả lập thiếu " + m)); }',
].join('\n');
var DSKQ = JSON.stringify({ moi_pns: 1, diem: [{ k: 'D1', ten: 'Cửa hàng Một' }], bo_phan: [{ k: 'BP1', ten: 'Phục vụ' }], cho_onboard: [], hom_nay: '2026-12-19',
  dong: [
    { k: 'HSNS-1', ho_ten: '', sdt: '0900000412', theo_so: 1, zalo_tt: 'da', tt: 'cho_mk', ten_bo_phan: '', noi_lam: '', ngay_bat_dau: '', ngay_moi: '2026-12-19', email_tt: '' },
    { k: 'HSNS-2', ho_ten: 'Lê Văn Bình', sdt: '0900000413', theo_so: 1, zalo_tt: 'chua', tt: 'cho_mk', ten_bo_phan: '', noi_lam: '', ngay_bat_dau: '', ngay_moi: '2026-12-19', email_tt: '' },
    { k: 'HSNS-3', ho_ten: 'Trần Thị Mai Anh', email: 'mai.anh@example.com', theo_so: 0, tt: 'vao_lam', ten_bo_phan: 'Phục vụ', noi_lam: 'Cửa hàng Một', ngay_bat_dau: '2026-12-01', ngay_moi: '2026-11-28', email_tt: 'da' }] });
function phan(tt) { return [['co_ban', 'Thông tin cơ bản'], ['cccd', 'Căn cước công dân'], ['ngan_hang', 'Tài khoản nhận lương'], ['hoc_van', 'Học vấn và giấy tờ'], ['them', 'Thông tin thêm']].map(function (x) { return { k: x[0], ten: x[1], tt: tt, mo: 'Đã điền đủ', thieu: [], bi_tra: 0 }; }); }
function man(cv, o) {
  return JSON.stringify(Object.assign({ ma: 'HSNS-26-12-0001', trang_thai: 'Chưa gửi', nhan: ['Chưa gửi', 'y'], ban_luu: 4, la_chu: 1, duyet_duoc: 0, quyen: { luu: 1, gui: 1 },
    ho_ten: 'Lê Văn Bình', ten_bo_phan: '', ngay_bat_dau: '', phan: phan('xong'), xong: 5, tong: 5, da_dong_y: 1, thieu: [], nhat_ky: [], nguoi_duyet_chu: 'Kế toán hoặc giám đốc',
    cong_viec: cv }, o || {}));
}
var CHON = { bo_phan: [{ k: 'BP1', ten: 'Phục vụ' }, { k: 'BP2', ten: 'Bếp bánh' }], diem: [{ k: 'D1', ten: 'Cửa hàng Một' }, { k: 'D2', ten: 'Cửa hàng Hai' }], loai_nv: ['Toàn thời gian', 'Bán thời gian'] };
var CV_TRONG = { ten: 'Công việc ở tiệm', sua: 1, bi_tra: 0, gt: { ho_ten: 'Lê Văn Bình' }, thieu: ['Bộ phận', 'Ngày bắt đầu làm', 'Loại nhân viên'], chon: CHON };
var CV_DU = { ten: 'Công việc ở tiệm', sua: 1, bi_tra: 0, gt: { ho_ten: 'Lê Văn Bình', bo_phan: 'BP2', ten_bo_phan: 'Bếp bánh', chi_nhanh: 'Cửa hàng Hai', ngay_bat_dau: '2026-12-22', loai_nv: 'Bán thời gian' }, thieu: [], chon: CHON };
var CA = [
  ['917-1-form-chi-so', 'mnvKq = DS; mnvForm = mnvFormMoi("tay"); scrMoiNvForm();'],
  ['917-2-chep-loi-moi', 'scrMoiNvZalo({ k: "HSNS-2", theo_so: 1, ho_ten: "", sdt: "0900000413" }, "Chào bạn, The Vagabond Pâtisserie mời bạn vào app nhân viên.\\n1. Mở https://app.example.com/bep\\n2. Bấm Đăng nhập bằng mã Zalo, nhập số 0900000413, nhập mã 6 số Zalo gửi về.\\n3. Điền hồ sơ nhân sự (bộ phận, ngày bắt đầu, căn cước, tài khoản nhận lương), bấm Gửi duyệt.\\nHồ sơ được duyệt là chấm công được ngay.");'],
  ['917-3-danh-sach', 'mnvKq = null; scrMoiNv();'],
  ['917-4-ho-so-dong-cong-viec', 'KQ = ' + man(CV_TRONG, { thieu: ['Công việc ở tiệm: bộ phận', 'Công việc ở tiệm: ngày bắt đầu làm', 'Công việc ở tiệm: loại nhân viên'] }) + '; scrHsns("HSNS-26-12-0001");'],
  ['917-5-cong-viec-trong', 'hsCvTay = null; hsCongViecVe(' + man(CV_TRONG) + ');'],
  ['917-6-cong-viec-du', 'hsCvTay = null; hsCongViecVe(' + man(CV_DU) + ');'],
];

async function chay() {
  var b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\nDS = ' + DSKQ + ';\n' + HAM });
  for (var i = 0; i < CA.length; i++) {
    await trang.evaluate(CA[i][1]);
    await trang.waitForTimeout(300);
    var kq = await trang.evaluate(function () {
      var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [], chu: (document.getElementById('vgb').innerText || '').slice(0, 4000) };
      Array.prototype.slice.call(document.querySelectorAll('#vgb button, #vgb [role=button]')).forEach(function (n) {
        var rc = n.getBoundingClientRect();
        if (rc.width && rc.height < 43.5) r.nhoNut.push((n.textContent || '').trim().slice(0, 30) + ' ' + Math.round(rc.height));
      });
      var tw = document.createTreeWalker(document.getElementById('vgb'), NodeFilter.SHOW_TEXT);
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
    if (/API giả lập thiếu|undefined|NaN/.test(kq.chu)) hong.push(ten + ': chữ lạ trên màn');
    await trang.screenshot({ path: path.join(RA, ten + '.png'), fullPage: true });
  }
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.slice(0, 3).join(' | '));
  console.log(hong.length ? 'HỎNG:\n  ' + hong.join('\n  ') : 'ĐẠT ' + CA.length + ' màn, ảnh ở ' + RA);
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('Không chạy được Chromium: ' + e.message); process.exit(2); });
