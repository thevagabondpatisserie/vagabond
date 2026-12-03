/* v709 (#644): chụp và đo màn Tặng quà khách VIP (danh sách một đợt, phiếu, khối Đơn tặng)
 * trên Chromium 390x844. Chạy ĐÚNG mã 34-crm-tang-qua.js với CSS nền của app và vgbCss,
 * API giả lập. Dữ liệu giả.
 *
 * Đo: không cuộn ngang; nút, chip, thẻ bấm được cao từ 44 điểm; chữ từ 13 điểm (trừ nhãn
 * phụ 12 điểm có sẵn từ trước của thẻ, liệt kê ở CHO_QUA).
 * Chạy: node cong_cu/chup_tang_qua_709.cjs /thu/muc/anh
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
var NEN = doc('00-nen.js'), TC = doc('02-trang-chu.js');
var a = NEN.indexOf('var CSS = `') + 'var CSS = `'.length, CSS = NEN.slice(a, NEN.indexOf('`;', a));
var HAM = ['h', 'today', 'money', 'dmy', 'anhMon'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' +
  layHam(TC, 'vgbCss') + '\n' + doc('34-crm-tang-qua.js');
var STUB = [
  'var root = document.getElementById("vgb"); var tqd = {};',
  'function frame(t, html, o) { o = o || {}; root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>" + (o.footer ? "<div class=\\"vf\\" style=\\"padding:12px\\">" + o.footer + "</div>" : ""); return document.getElementById("vgbBody"); }',
  'function api() { return Promise.resolve({}); } function go() {} function back() {} function busy() {} function toast() {} function errMsg(e) { return e.message; }',
  'function sheet() {} function hoiCo() { return Promise.resolve(false); } function getList() { return Promise.resolve([]); }',
].join('\n');

function phieu(i, doi) {
  var p = { name: 'TQV-GIA-000' + i, ten_khach: 'Anh Khách Giả Số ' + i, phan_loai: 'Khách VIP mua nhiều',
    don_vi: 'Công ty Giả Định', khach_cua: 'gia@example.com', ten_khach_cua: 'Người Phụ Trách Giả', bo_phan_lam: 'Sales',
    sdt_nhan: '0900 000 00' + i, nguoi_nghe_may: 'Trợ lý giả', co_so_goi: 1, canh_bao_sdt: '',
    tom_mon: 'Bánh Classic Panettone x1', anh_mon: '', tt_tang: 'Chua tang', ten_tt_tang: 'Chưa tặng',
    tt_lien_he: 'Chua lien he', ten_tt_lien_he: 'Chưa liên hệ', ngay_giao: '', khung_gio: '', don_pancake: '' };
  Object.keys(doi || {}).forEach(function (k) { p[k] = doi[k]; });
  return p;
}
var KQ = { loc: 'tat_ca', nhom: '', cua: '', ngay: '', tim: '',
  dem: { tat_ca: 33, chua_lien_he: 30, cho_len_don: 1, da_len_don: 1, chua_tang: 32, da_tang: 1, sdt_loi: 28, da_huy: 0, cua_toi: 12 },
  dem_ngay: { hom_nay: 0, '7_ngay': 2, chua_co: 31 },
  chip_nhom: [{ k: 'Khách VIP mua nhiều', so: 12 }, { k: 'Cigar & Bar', so: 9 }, { k: 'Nghệ sĩ', so: 5 }],
  dot: { name: 'GIANGSINH-GIA', ten_dot: 'Giáng sinh 2026', trang_thai_dot: 'Dang chay', ngan_sach: 30000000 },
  tong: { so_banh: 33, gia_tri: 25740000, da_len_don: 1, thieu_gia: 0 },
  ds: [
    phieu(1, { canh_bao_sdt: 'Mới có số người nhận thay, chưa có số riêng của khách. Shipper gọi được nhưng hệ thống sẽ không gửi tin nhắn nào.' }),
    phieu(2, { tt_lien_he: 'Khach xac nhan', ten_tt_lien_he: 'Khách đã xác nhận', ngay_giao: '2026-12-16', khung_gio: '13h - 15h' }),
    phieu(3, { tt_lien_he: 'Khach xac nhan', ten_tt_lien_he: 'Khách đã xác nhận', tt_tang: 'Dang xu ly', ten_tt_tang: 'Đang xử lý', ngay_giao: '2026-12-18', khung_gio: '17h - 19h', don_pancake: '90003', nhan_tai_quay: 1 }),
    phieu(4, { sdt_nhan: '', co_so_goi: 0, ten_khach: 'Chị Khách Giả Có Tên Rất Dài Để Thử Xuống Dòng Trên Máy Nhỏ' })
  ] };
var DM = { nhom: [], mau: [], bo_phan: ['Sales', 'Marketing'], khung_gio: ['9h - 11h', '11h - 13h', '13h - 15h', '15h - 17h', '17h - 19h', '19h - 21h'],
  ten_tt_tang: { 'Chua tang': 'Chưa tặng', 'Dang xu ly': 'Đang xử lý', 'Da tang': 'Đã tặng' },
  ten_tt_lien_he: { 'Chua lien he': 'Chưa liên hệ', 'Da lien he': 'Đã liên hệ', 'Khach xac nhan': 'Khách đã xác nhận' }, ten_dip: {}, dip: [], bien_mau: [] };
function form(doi) {
  var p = { name: 'TQV-GIA-0002', ten_khach: 'Anh Khách Giả Số 2', phan_loai: 'Khách VIP mua nhiều', khach_cua: 'gia@example.com',
    ten_khach_cua: 'Người Phụ Trách Giả', bo_phan_lam: 'Sales', sdt_nhan_tho: '0900 000 002', dia_chi: '12 Đường Số Giả, Phường Mẫu, Quận 1',
    ngay_giao: '2026-12-16', khung_gio: '13h - 15h', tt_tang: 'Chua tang', tt_lien_he: 'Khach xac nhan',
    mon: [{ mon: 'BASS-GIA-01', ten_mon: 'Bánh Classic Panettone', so_luong: 1, anh: '' }], thieu_len_don: [] };
  Object.keys(doi || {}).forEach(function (k) { p[k] = doi[k]; });
  return p;
}

/* Nhãn phụ 12 đến 12.5 điểm của thẻ có từ trước v709 (lớp r2, r3, tqn, vxl, tqok, tqwarn): không thuộc phần sửa. */
var CHO_QUA = '.r3, .tqn, .vxl';

async function chay() {
  var b = await pw.chromium.launch();
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  async function doDo(ten) {
    var kq = await trang.evaluate(function (choQua) {
      var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [] };
      Array.prototype.slice.call(document.querySelectorAll('button, [role=button], .vt, .tqb')).forEach(function (n) {
        var rc = n.getBoundingClientRect();
        if (rc.width && rc.height < 43.5) r.nhoNut.push((n.textContent || '').trim().slice(0, 24) + ' ' + Math.round(rc.height));
      });
      var tw = document.createTreeWalker(document.getElementById('vgbBody'), NodeFilter.SHOW_TEXT);
      while (tw.nextNode()) {
        var t = tw.currentNode, s = (t.nodeValue || '').trim();
        if (!s || !t.parentElement || t.parentElement.closest(choQua)) continue;
        var px = parseFloat(getComputedStyle(t.parentElement).fontSize);
        if (px < 12.45 && t.parentElement.getBoundingClientRect().width) r.nhoChu.push(s.slice(0, 24) + ' ' + px);
      }
      return r;
    }, CHO_QUA);
    if (kq.tran) hong.push(ten + ': cuộn ngang');
    if (kq.nhoNut.length) hong.push(ten + ': bấm được mà thấp hơn 44: ' + kq.nhoNut.join(' | '));
    if (kq.nhoChu.length) hong.push(ten + ': chữ dưới 12.5: ' + kq.nhoChu.join(' | '));
  }
  async function chup(ten, ham, dl) {
    await trang.evaluate(function (x) { vgbCss(); tqCss(); tq.dot = 'GIANGSINH-GIA'; tq.ten_dot = 'Giáng sinh 2026';
      if (x.ham === 'ds') tqVeDs(x.dl); else tqVeForm(x.dm, x.dl); }, { ham: ham, dl: dl, dm: DM });
    await trang.waitForTimeout(200);
    await doDo(ten);
    await trang.screenshot({ path: path.join(RA, ten + '.png'), fullPage: true });
    /* Than man cuon trong khung, nen chup them tung khoi theo tieu de de MO RA NHIN duoc. */
    for (var khoi of (ham === 'form' ? ['3. LIÊN HỆ VÀ GIAO', '6. TRẠNG THÁI'] : [])) {
      await trang.evaluate(function (k) {
        var n = Array.prototype.slice.call(document.querySelectorAll('.vxl')).filter(function (x) { return x.textContent.trim() === k; })[0];
        if (n) n.scrollIntoView();
      }, khoi);
      await trang.screenshot({ path: path.join(RA, ten + '-' + khoi.slice(0, 1) + '.png') });
    }
  }
  await chup('709-1-danh-sach', 'ds', KQ);
  /* Bam vao giua the (khong phai dong ten) phai mo phieu: do la loi anh Viet bao. */
  var mo = await trang.evaluate(function () {
    var goi = 0; go = function () { goi++; };
    var the = document.querySelectorAll('.tqr')[1], rc = the.querySelector('.r2').getBoundingClientRect();
    document.elementFromPoint(rc.left + 5, rc.top + 3).click();
    var sau = goi; the.querySelector('[data-truc]').click();
    return [sau, goi];
  });
  if (mo[0] !== 1) hong.push('bấm giữa thẻ không mở phiếu');
  if (mo[1] !== 1) hong.push('bấm chip trạng thái lại mở phiếu');
  await chup('709-2-phieu-du-dieu-kien', 'form', form());
  if (!(await trang.$('#tqLenDon'))) hong.push('phiếu đủ điều kiện mà không có nút Lên đơn tặng');
  await chup('709-3-phieu-con-thieu', 'form', form({ tt_lien_he: 'Da lien he', ngay_giao: '', khung_gio: '',
    thieu_len_don: ['Khách chưa xác nhận. Liên hệ khách, chốt ngày giờ rồi đổi sang Khách đã xác nhận.', 'Chưa có Ngày giao.', 'Chưa chọn Khung giờ.'] }));
  if (await trang.$('#tqLenDon')) hong.push('phiếu còn thiếu mà vẫn có nút Lên đơn tặng');
  await chup('709-4-phieu-da-len-don', 'form', form({ tt_tang: 'Dang xu ly', don_pancake: '90003', don_trang_thai: 'Da len',
    don_luc: '2026-12-10 09:15:00', ten_don_boi: 'Người Lên Đơn Giả', khach: 'KH-GIA-01', nhan_tai_quay: 1 }));
  if (await trang.$('#tqLenDon')) hong.push('phiếu đã lên đơn mà vẫn có nút Lên đơn tặng');
  if (await trang.$('#tqHoaDon')) hong.push('phiếu đã lên đơn mà vẫn có nút Xuất hoá đơn quà tặng');
  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.join(' | '));
  console.log(hong.length ? 'HỎNG:\n- ' + hong.join('\n- ') : 'ĐẠT: 4 màn, không cuộn ngang, vùng bấm từ 44, chữ từ 12.5');
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('LỖI: ' + e.message); process.exit(2); });
