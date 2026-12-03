/* Kiểm bố cục màn Dự chi công nợ (v711, #646) bằng CSS và hàm vẽ thật của app,
 * toàn bộ API giả, dữ liệu bịa. Không kết nối ERP.
 *   node cong_cu/ui_b/kiem_du_chi.cjs --ra /tmp/du-chi [--che-do tat] [--dot-bien <tên>]
 * --dot-bien nut-chon | dot-xuong-day | mo-san: cố ý làm hỏng bản trong bộ nhớ, phải trả mã 1.
 * Đo: nút soạn đợt và đợt đầu nằm trong màn đầu 390x844; ô chọn hoá đơn cùng hàng
 * với chữ hoá đơn; vùng bấm từ 44 điểm; không tràn ngang; đợt 40 nhà cung cấp đóng
 * sẵn không dài quá 6 màn hình. */
'use strict';
var fs = require('fs'), path = require('path'), cp = require('child_process');
var GOC = path.resolve(__dirname, '..', '..'), CONG = path.join(GOC, 'vagabond', 'public');
var DL = require('./du_lieu_thu.cjs');
function thamSo(ten, md) { var i = process.argv.indexOf('--' + ten); return i > 0 && process.argv[i + 1] ? process.argv[i + 1] : md; }
var RA = thamSo('ra', '/tmp/du-chi'), BAT = thamSo('che-do', 'bat') === 'bat', DOT_BIEN = thamSo('dot-bien', '');
fs.mkdirSync(RA, { recursive: true });
var ORIGIN = 'http://vgb.thu', pw;
try { pw = require('playwright'); } catch (e) { console.log('Thiếu Playwright: npm i playwright'); process.exit(2); }

var HOM = '2026-12-03', SO_NCC = 40;
function hoaDon() {
  var ra = [];
  for (var i = 0; i < SO_NCC; i++) {
    var n = 1 + (i * 7) % 9;
    for (var j = 0; j < n; j++) {
      var co = 150000 + ((i * 37 + j * 91) % 200) * 53000, toi = (i + j) % 3 !== 0;
      ra.push({ idx: ra.length + 1, ncc: 'NCC-THU-' + i, ten_ncc: 'CÔNG TY TNHH THỬ NGHIỆM NGUYÊN LIỆU SỐ ' + (i + 1), nhom: 'Công ty',
        hoa_don: 'HDM-THU-' + i + '-' + j, so_hd: String(1000 + i * 10 + j), ngay_hd: '2026-11-' + ('0' + (1 + (i + j) % 27)).slice(-2),
        han: toi ? '2026-12-0' + (1 + j % 8) : '2026-12-2' + (j % 9), con_no: co, dang_giu: 0, co_the_tra: co, so_tra: toi ? co : 0,
        gia_han: toi ? 0 : co, ghi_chu: '', hen_dot: '', app: '', ket_qua: '' });
    }
  }
  return ra;
}
var DONG = hoaDon();
function dot(tt) {
  var tra = 0, gh = 0; DONG.forEach(function (r) { tra += r.so_tra; gh += r.gia_han; });
  return { ma: 'DC-26-12-10', ngay_dot: '2026-12-10', trang_thai: tt || 'Nhap', nhan: 'Thu mua đang thương lượng', tong_tra: tra, tong_gia_han: gh,
    tong_de_nghi: tra + gh, so_du: 900000000, an_so_du: 0, dong: JSON.parse(JSON.stringify(DONG)), so_ngay_no: {},
    quyen: { sua: 1, fin: 1, gd: 1 }, ly_do_tra_lai: '', fin_boi: '', gd_boi: '', fin_luc: '', gd_luc: '' };
}
function lich() {
  var ngay = [];
  ['2026-12-03', '2026-12-05', '2026-12-10', '2026-12-20', '2026-12-31'].forEach(function (n, k) {
    var muc = [], tong = 0;
    DONG.filter(function (r, i) { return i % 5 === k; }).forEach(function (r) {
      muc.push({ khoa: 'may:' + r.hoa_don, nguon: 'may', nhan_nguon: 'Máy đề xuất', ngay: n, so_tien: r.co_the_tra, noi_dung: 'Công nợ ' + r.ten_ncc,
        nguoi_nhan: r.ten_ncc, ma: r.hoa_don, han: r.han, tre: 0, co: k === 0 ? 'qua_han' : 'dot', qua_ngay: 0, thang: '', dot: '', da_tinh_noi_khac: 0 });
      tong += r.co_the_tra;
    });
    if (k === 3) { muc.push({ khoa: 'lich:L1', nguon: 'lich', nhan_nguon: 'Theo lịch hằng tháng', ngay: n, so_tien: 50000000, noi_dung: 'Tiền thuê mặt bằng thử',
      nguoi_nhan: 'Chủ nhà thử nghiệm', ma: 'L1', han: '', tre: 0, co: '', qua_ngay: 0, thang: '2026-12', dot: '', da_tinh_noi_khac: 0 }); tong += 50000000; }
    ngay.push({ ngay: n, tong: tong, ve: k === 1 ? 12000000 : 0, con_lai: 900000000 - tong * (k + 1), khong_du: 0, muc: muc });
  });
  return { hom_nay: HOM, den: '2027-01-07', ngay: ngay, so_du: { so_tien: 900000000, nguon: 'Số dư ngân hàng thử', luc: HOM + ' 08:00:00', chi_sau: 0 },
    du_kien_ve: { trong_khung: 12000000, qua_han: 0 }, thieu_dau: { ngay: '2026-12-20', so_tien: 35000000 },
    can_thuong_luong: [1, 2, 3, 4].map(function (i) { return { nguoi_nhan: 'CÔNG TY TNHH THỬ NGHIỆM NGUYÊN LIỆU SỐ ' + i, so_tien: 20000000 * i, ngay: '2026-12-20' }; }),
    lich_chi: [{ name: 'L1', noi_dung: 'Tiền thuê mặt bằng thử', nguoi_nhan: 'Chủ nhà thử nghiệm', so_tien: 50000000, ngay_trong_thang: 20, bat: 1, so_thang_thay: 3 }],
    quyen: { sua: 1, xem_so: 1 } };
}
DL.dat({
  'vagabond.du_chi.ds': function () { return { message: { dot: [{ name: 'DC-26-12-10', ngay_dot: '2026-12-10', trang_thai: 'Nhap', nhan: 'Thu mua đang thương lượng', tong_tra: dot().tong_tra, tong_gia_han: dot().tong_gia_han },
    { name: 'DC-26-11-20', ngay_dot: '2026-11-20', trang_thai: 'Da chot', nhan: 'Đã lập APP nháp', tong_tra: 410000000, tong_gia_han: 90000000 }],
    ke_tiep: '2026-12-10', ma_ke_tiep: 'DC-26-12-10', da_co: 1, hom_nay: HOM, xa_nhat: 92, quyen: { sua: 1 } } }; },
  'vagabond.lich_du_chi.lich': function () { return { message: lich() }; },
  'vagabond.du_chi.chi_tiet': function () { return { message: dot() }; }
});

function dauTrang(bat) {
  var ver = fs.readFileSync(path.join(CONG, 'js/app_bep.js'), 'utf8').match(/var APPVER = ['"](\d+)['"]/)[1];
  var ma = 'import sys; sys.path.insert(0, %r); from vagabond.giao_dien import dau_trang_html; sys.stdout.write(dau_trang_html(%d, ' + ver + '))';
  var r = cp.spawnSync('python3', ['-B', '-c', ma.replace('%r', JSON.stringify(GOC)).replace('%d', bat ? 1 : 0)], { encoding: 'utf8' });
  if (r.status !== 0) throw new Error('Không lấy được đoạn head: ' + r.stderr);
  return r.stdout;
}
function trangHtml() {
  return '<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">' +
    '<title>Màn hình nghiệp vụ</title>' + dauTrang(BAT) + '<script>window.frappe={csrf_token:"thu",session:{user:"thu.nghiem@vagabond.thu"},boot:{}};</script></head>' +
    '<body><div id="vgb"></div><script>window.addEventListener("load",function(){var s=document.createElement("script");s.src="/assets/vagabond/js/app_bep.js";document.body.appendChild(s);});</script></body></html>';
}
var DB = {
  'nut-chon': ['<span data-dcnchon="\' + h(r.hoa_don) + \'" role="checkbox" tabindex="0"', '<button type="button" data-dcnchon="\' + h(r.hoa_don) + \'" role="checkbox" tabindex="0"'],
  'dot-xuong-day': ["    ldcKhoi(LDC.l);\n  var b = frame('Dự chi công nợ', html", "    '';\n  html = ldcKhoi(LDC.l) + html;\n  var b = frame('Dự chi công nợ', html"],
  'mo-san': ['mo = !!DCN.moNcc[g.ncc];', 'mo = !DCN.moNcc[g.ncc];']
};
function appThu(src) {
  if (!DOT_BIEN) return src;
  var d = DB[DOT_BIEN];
  if (!d || src.split(d[0]).length !== 2) throw Error('Không áp được đột biến ' + DOT_BIEN + ' (mẫu phải khớp đúng một lần)');
  return src.replace(d[0], d[1]);
}
var LOAI = { '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.json': 'application/json' };
var ANH = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');

async function moTrang(trinh) {
  var ctx = await trinh.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, locale: 'vi-VN', timezoneId: 'Asia/Ho_Chi_Minh', isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
  var trang = await ctx.newPage(), loi = [], thieu = {};
  trang.on('pageerror', function (e) { loi.push(String(e.message || e)); });
  await ctx.route('**/*', async function (route) {
    var u = new URL(route.request().url());
    if (u.origin !== ORIGIN) return route.abort();
    var p = decodeURIComponent(u.pathname);
    if (p.indexOf('/api/') === 0) {
      var than = {};
      try { than = JSON.parse(route.request().postData() || '{}'); } catch (e) { }
      var kq = DL.tra(p, than, 'quan-tri');
      if (kq === undefined) { thieu[p] = 1; kq = { message: null }; }
      return route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(kq) });
    }
    if (p.indexOf('/assets/vagabond/') === 0) {
      var tep = path.join(CONG, p.slice('/assets/vagabond/'.length));
      if (fs.existsSync(tep)) return route.fulfill({ status: 200, contentType: LOAI[path.extname(tep)] || 'application/octet-stream',
        body: p === '/assets/vagabond/js/app_bep.js' ? appThu(fs.readFileSync(tep, 'utf8')) : fs.readFileSync(tep) });
      return route.fulfill({ status: 404, body: '' });
    }
    if (/\.(png|jpe?g|webp|gif|ico)$/i.test(p) || p.indexOf('/files/') === 0) return route.fulfill({ status: 200, contentType: 'image/png', body: ANH });
    if (p === '/sw.js') return route.fulfill({ status: 404, body: '' });
    return route.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: trangHtml() });
  });
  await trang.addInitScript(function () { try { Object.defineProperty(navigator, 'serviceWorker', { get: function () { return undefined; } }); } catch (e) { } });
  return { ctx: ctx, trang: trang, loi: loi };
}
/* Vùng bấm, tràn ngang, cỡ chữ: đo thật trên trang. */
function doChung(bat) {
  var loi = [], b = document.getElementById('vgbBody');
  if (document.documentElement.scrollWidth > window.innerWidth + 1 || (b && b.scrollWidth > b.clientWidth + 1)) loi.push('Tràn ngang cả trang');
  document.querySelectorAll('#vgbBody button, #vgbBody [role=button], #vgbBody [role=checkbox], #vgbBody input, .vf button, #vgbBody [data-dcnxem]').forEach(function (e) {
    var r = e.getBoundingClientRect();
    if (!r.width || !r.height) return;
    if (r.height < 43.5) loi.push('Vùng bấm thấp ' + Math.round(r.height) + ': ' + (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 30));
    if (r.right > window.innerWidth + 1 && !e.closest('.chips')) loi.push('Ra ngoài màn: ' + (e.textContent || '').trim().slice(0, 30));
  });
  document.querySelectorAll('#vgbBody *').forEach(function (e) {
    if (e.children.length || !(e.textContent || '').trim()) return;
    var cs = getComputedStyle(e), r = e.getBoundingClientRect();
    /* Giao diện cũ: lớp .l2 dùng chung cỡ 12.5 có từ trước, ngoài phạm vi màn này. */
    if (!bat && e.classList.contains('l2')) return;
    if (r.width && parseFloat(cs.fontSize) < 12.9 && !e.closest('[aria-hidden=true]')) loi.push('Chữ nhỏ ' + cs.fontSize + ': ' + e.textContent.trim().slice(0, 30));
  });
  return loi;
}
(async function () {
  var trinh = await pw.chromium.launch(), m = await moTrang(trinh), t = m.trang, loi = [];
  function ghi(ten, ds) { ds.forEach(function (x) { loi.push(ten + ': ' + x); }); }
  async function chup(ten) { await t.waitForTimeout(250); await t.screenshot({ path: path.join(RA, ten + '.png') }); }
  await t.goto(ORIGIN + '/du-chi-cong-no'); await t.waitForSelector('[data-dcnxem]', { timeout: 20000 });
  await chup('1-man-chinh');
  ghi('màn chính', await t.evaluate(doChung, BAT));
  ghi('màn chính', await t.evaluate(function () {
    var l = [], s = document.getElementById('dcnSoan'), d = document.querySelector('[data-dcnxem]');
    if (!s || s.getBoundingClientRect().bottom > 844) l.push('Nút Soạn đợt dự chi không nằm trong màn đầu');
    if (!d || d.getBoundingClientRect().bottom > 844) l.push('Đợt đầu không nằm trong màn đầu');
    var k = document.querySelector('[data-ldcgon]');
    if (s && k && k.getBoundingClientRect().top < s.getBoundingClientRect().bottom) l.push('Lịch dự chi đứng trên nút soạn đợt');
    if (document.getElementById('vgbBody').scrollHeight > 844 * 2) l.push('Màn chính đóng sẵn dài quá 2 màn hình: ' + document.getElementById('vgbBody').scrollHeight);
    return l;
  }));
  await t.click('[data-ldcgon^="ngay|"]'); await chup('2-mot-ngay-mo');
  ghi('một ngày mở', await t.evaluate(doChung, BAT));
  await t.click('#dcnSoan'); await t.waitForSelector('#dcnNgay'); await chup('3-soan-dot');
  ghi('soạn đợt', await t.evaluate(doChung, BAT));
  await t.goBack(); await t.waitForSelector('[data-dcnxem]');
  await t.click('[data-dcnxem]'); await t.waitForSelector('[data-dcnnhom]'); await chup('4-dot-dong');
  ghi('đợt đóng', await t.evaluate(doChung, BAT));
  ghi('đợt đóng', await t.evaluate(function (n) {
    var l = [], cao = document.getElementById('vgbBody').scrollHeight;
    if (document.querySelectorAll('[data-dcnnhom]').length !== n) l.push('Thiếu thẻ nhà cung cấp');
    if (document.querySelectorAll('[data-dcndong]').length) l.push('Thẻ nhà cung cấp không đóng sẵn');
    if (cao > 844 * 6) l.push('Đợt ' + n + ' nhà cung cấp dài ' + (cao / 844).toFixed(1) + ' màn hình, quá 6');
    var c = document.querySelector('.chips'); if (c && c.getBoundingClientRect().height > 80) l.push('Chip lọc cao quá một hàng');
    return l;
  }, SO_NCC));
  var dai = await t.evaluate(function () { return (document.getElementById('vgbBody').scrollHeight / 844).toFixed(1); });
  await t.evaluate(function () { var c = document.querySelectorAll('[data-dcnnccmo]')[1]; c.scrollIntoView(); c.click(); });
  await t.waitForSelector('[data-dcndong]'); await t.evaluate(function () { document.querySelector('[data-dcnnhom="1"]').scrollIntoView(); });
  await chup('5-mot-nha-mo');
  ghi('một nhà mở', await t.evaluate(doChung, BAT));
  ghi('một nhà mở', await t.evaluate(function () {
    var l = [];
    document.querySelectorAll('[data-dcndong]').forEach(function (d) {
      var o = d.querySelector('[data-dcnchon]'), ch = d.querySelector('.l1'), so = d.querySelector('[data-dcntra]');
      if (!o || !ch || !so) { l.push('Dòng hoá đơn thiếu ô chọn, chữ hoặc ô số'); return; }
      var ro = o.getBoundingClientRect(), rc = ch.getBoundingClientRect(), rs = so.getBoundingClientRect();
      if (!(ro.right <= rc.left + 1 && rc.top < ro.bottom && ro.top < rc.bottom + 30)) l.push('Ô chọn không nằm cùng hàng, bên trái chữ hoá đơn');
      if (!(rs.left >= rc.right - 1 && Math.abs(rs.top - ro.top) < 30)) l.push('Ô số trả không nằm cùng hàng, bên phải');
    });
    if (document.querySelectorAll('[data-dcnpt^="ncc|"]').length !== 4) l.push('Thiếu bốn nút chi nhanh của nhà cung cấp');
    return l;
  }));
  /* Bấm 50% cho cả nhà: số trả từng hoá đơn bằng nửa phần còn đề nghị được. */
  await t.click('[data-dcnpt^="ncc|"][data-pt="50"]'); await t.waitForTimeout(200);
  ghi('bấm 50%', await t.evaluate(function () {
    var l = [];
    document.querySelectorAll('[data-dcntra]').forEach(function (o) { if (!(+o.value > 0)) l.push('Bấm 50% mà số trả không dương'); });
    return l;
  }));
  await chup('6-bam-50');
  if (m.loi.length) ghi('lỗi trang', m.loi);
  await trinh.close();
  console.log('Đợt ' + SO_NCC + ' nhà cung cấp, ' + DONG.length + ' hoá đơn, đóng sẵn dài ' + dai + ' màn hình. Ảnh: ' + RA);
  if (loi.length) { console.log('TRƯỢT ' + loi.length + ':\n- ' + Array.from(new Set(loi)).slice(0, 30).join('\n- ')); process.exit(1); }
  console.log('ĐẠT');
})().catch(function (e) { console.log('LỖI CHẠY: ' + (e && e.stack || e)); process.exit(2); });
