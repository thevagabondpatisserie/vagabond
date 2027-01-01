/* v1337: mở NGUYÊN app /bep (giao diện mới) trên Chromium 390x844, máy chủ giả, dữ liệu bịa, đi đúng đường người dùng bấm:
 * trang chủ, phân hệ R&D, Món đang thử, các lần thử, một lần thử, xác nhận dòng, Tờ chờ xem lại, Hàng dùng thử.
 * Đo: không tràn ngang, nút và dòng bấm được cao từ 44 điểm, chữ từ 13 điểm, không có chữ undefined, NaN; bấm gửi đúng tham số.
 * Chạy: node cong_cu/chup_mon_thu_1334.cjs /thu/muc/anh   Mã trả 0 đạt, 1 hỏng, 2 thiếu Playwright. */
'use strict';
var fs = require('fs'), path = require('path'), cp = require('child_process'), pw;
try { pw = require('playwright'); } catch (e) { console.log('THIẾU Playwright'); process.exit(2); }
var GOC = path.resolve(__dirname, '..'), PUB = path.join(GOC, 'vagabond/public'), RA = process.argv[2] || '/tmp';
var helper = require(path.join(GOC, 'vagabond/khung/kiem_thu/hanh_vi/du_lieu_o_1113.cjs'));
var APPVER = /var APPVER = '(\d+)'/.exec(fs.readFileSync(path.join(PUB, 'js/bep/12-van-don.js'), 'utf8'))[1];
var VAI = ['Bếp phó', 'Manufacturing User', 'Stock Manager', 'Stock User'];
var CTX = { cham_cong: { nv: 1 }, ho_so_nv: null, quyen_nen: {}, danh_muc: {} };
var Q = Object.assign({ user: 'thu@example.invalid', vai: VAI, ma: helper.tinh(VAI, CTX).ma }, CTX);
var giay = cp.execFileSync('python3', ['-B', '-c',
  'from vagabond.khung.kiem_thu import nen; nen.gia_lap()\nfrom vagabond import thu_mon_thuan as T\nimport sys\nsys.stdout.write(T.html_to("TM2701-003","Tart Chanh Dây",3,[{"ten":"Đường cát","truoc":"120 g"},{"ten":"Kem tươi","truoc":"300 g"},{"ten":"Chanh dây ép","truoc":""}]))'],
  { cwd: GOC, encoding: 'utf8' });
var NEM = [{ ten: 'Độ ngọt', chon: 'Vừa' }, { ten: 'Độ chua', chon: 'Hơi chua' }];
var gan2 = { ten: 'TM2701-002', lan: 2, ngay: '2027-01-04', trang_thai: 'Đã đọc', chot: 'Sửa tiếp', nguoi: 'Người Mẫu', nem: NEM, cach_lam: 'Nướng 165 độ, 14 phút', nhan_xet: 'Vỏ còn hơi mềm',
  so_dong: 4, cho_xac: 2, phieu: ['MAT-STE-2027-00012'], ten_giay: 'Tart Chanh Dây', vi_sao: '', doi: ['Đường cát 135 g thành 120 g', 'Thêm Gelatin 4 g'] };
var gan1 = Object.assign({}, gan2, { ten: 'TM2701-001', lan: 1, ngay: '2027-01-02', cho_xac: 0, doi: [], nem: [{ ten: 'Độ ngọt', chon: 'Quá ngọt' }], cach_lam: '', nhan_xet: '' });
var D = function (i, ten, viet, ma, sl, them) { return Object.assign({ i: i, ten: ten, viet: viet, dvt: 'g', ma: ma, ten_ma: ten, sl: sl, dvt_kho: 'Gram', du: 1, khong_xuat: 0, nhac: '', chon: [], anh: '', phieu: 'nhap', khoa: 0 }, them); };
var LAN2 = Object.assign({}, gan2, { mon: 'M1', ten_mon: 'Tart Chanh Dây', kho: 'Kho Lab - TV', lay_o: 'Lab', ra_duoc: '6 cái', bo_di: '1 cái', lech: [], loi_phieu: '', so_anh: 1, sua_duoc: true, xem_gia: false,
  phieu: [{ ten: 'MAT-STE-2027-00012', tt: 'nhap' }],
  dong: [D(0, 'Đường cát', '120', 'NVLX01', 120), D(1, 'Kem tươi', '300', 'NVLX02', 300),
    D(2, 'Chanh dây ép', '1.500', 'NVLX03', 1500, { du: 0, phieu: '', nhac: 'Số viết 1.500, xem lại trên ảnh' }),
    D(3, 'Bột lạ', '4', '', null, { ten_ma: '', du: 0, phieu: '', nhac: 'Chưa rõ là nguyên liệu nào', chon: [{ ma: 'NVLX09', ten: 'Gelatin Lá', dvt: 'Gram' }] })] });
var goi = [];
function tra(m, a) {
  var t = m.replace('vagabond.', '');
  if (m === 'frappe.auth.get_logged_user') return Q.user;
  if (t === 'nhan_su.khoi_dong') return Object.assign({ kho: ['Kho Lab - TV'], nhom: [], vai: VAI, o_trang_chu: Q }, CTX);
  if (t === 'nhan_su.o_duoc_vao') return Q;
  if (t === 'thu_mon.ds_mon') return { ds: [{ name: 'M1', ten_mon: 'Tart Chanh Dây', nhom: '', trang_thai: 'dang_thu', so_lan: 2, gan: gan2 }, { name: 'M2', ten_mon: 'Bánh Nếp Xoài', nhom: '', trang_thai: 'dat', so_lan: 1, gan: Object.assign({}, gan1, { chot: 'Đạt' }) },
    { name: 'M3', ten_mon: 'Flan Dừa Nướng', nhom: '', trang_thai: 'chua_thu', so_lan: 0, gan: null }], dem_tt: { tat: 3, dang_thu: 1, dat: 1, chua_thu: 1 }, tu_khoa: a.tu_khoa || '', tong: 3, tong_loc: 3, con: false, nhom_ban: [], xem_gia: false, sua_duoc: false, he_so: {}, cho: 2, trang_thai: a.trang_thai || '', nhom: '', khoang: '' };
  if (t === 'thu_mon.cac_lan') return { mon: a.mon, ten_mon: 'Tart Chanh Dây', nhom: '', ket_luan: 'dang_thu', ds: [gan2, gan1], xem_gia: false, to_cho: [] };
  if (t === 'thu_mon.mot_lan' || t === 'thu_mon.xac_dong') return LAN2;
  if (t === 'thu_mon.cho_xem') return { to: [Object.assign({}, gan1, { ten: 'TM2701-004', ten_giay: '', trang_thai: 'Chờ xem lại', vi_sao: 'Giấy không ghi tên món' })], anh: [{ ten: 'AT2701-0003', luc: '2027-01-05 09:12', so_anh: 2, loi: 'Máy chưa đọc được giấy này.' }], mon: [{ name: 'M1', ten_mon: 'Tart Chanh Dây' }], sua_duoc: true };
  if (t === 'thu_mon.in_to' || t === 'giay_bep.tep_in') return { html: giay, ten: 'TM2701-003', lan: 3 };
  return m === 'frappe.client.get_list' ? [] : TRA_THEM(t);
}
function TRA_THEM(t) {
  if (t === 'xuat_noi_bo.khoi_dong') return { muc_dich: [{ ma: 'rnd', ten: 'Mẫu thử, nghiên cứu công thức', mo: '', bo_phan: 'Sonneto Lab' }, { ma: 'marketing', ten: 'Chụp hình', mo: '', bo_phan: 'Marketing' }], kho: [{ name: 'Kho Lab - TV', warehouse_name: 'Kho Lab' }], duoc_duyet: 1, bo_phan: [], cach_phan_bo: [], chon_so_ky: [], toi: Q.user };
  if (t === 'xuat_noi_bo.ds_phieu') return [['rnd', 'Mẫu thử, nghiên cứu công thức', 'Mẫu thử, nghiên cứu công thức. Bộ phận chịu: Sonneto Lab. Món thử Tart Chanh Dây, lần 2, tờ TM2701-002', 0], ['marketing', 'Chụp hình', 'Chụp hình', 1]].map(function (x, i) {
    return { name: 'MAT-STE-2027-0001' + i, posting_date: '2027-01-04', docstatus: x[3], from_warehouse: 'Kho Lab - TV', total_outgoing_value: 86000, owner: Q.user, nguoi_tao: 'Hệ thống', remarks: x[2], vgb_muc_dich_xuat: x[0], ten_muc_dich: x[1], trang_thai: x[3] ? 'Đã ghi sổ' : 'Chờ ghi sổ', so_dong: 2 };
  });
  return {};
}
(async function () {
  var b = await pw.chromium.launch(), hong = [], n = 0, tt = process.env.XEM;
  var nc = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 }), p = await nc.newPage();
  p.setDefaultTimeout(8000);
  p.on('pageerror', function (e) { hong.push('lỗi trang: ' + e.message); });
  var anhGiay = null;
  await nc.route('**/*', async function (r) {
    var u = new URL(r.request().url());
    if (u.hostname !== 'app.test') return r.abort();
    if (u.pathname === '/api/method/vagabond.thu_mon.anh') return r.fulfill({ contentType: 'image/png', body: anhGiay });
    if (u.pathname.startsWith('/api/method/')) {
      var a = {}; try { a = JSON.parse(r.request().postData() || '{}'); } catch (e) { }
      var m = u.pathname.slice(12); goi.push([m, a]);
      return r.fulfill({ contentType: 'application/json', body: JSON.stringify({ message: tra(m, a) }) });
    }
    if (u.pathname.startsWith('/assets/vagabond/')) { var f = path.join(PUB, u.pathname.slice(17)); return fs.existsSync(f) ? r.fulfill({ path: f }) : r.fulfill({ status: 404 }); }
    return r.fulfill({ contentType: 'text/html', body: '<!doctype html><html class="ui-b"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><script>window.__VGB_UI={b:1,v:"' + APPVER + '"};window.frappe={session:{user:"thu@example.invalid"},csrf_token:"x",boot:{}};</script></head><body><div id="vgb"></div><script src="/assets/vagabond/js/app_bep.js"></script></body></html>' });
  });
  var g = await nc.newPage(); await g.setViewportSize({ width: 800, height: 1120 }); await g.setContent(giay.replace(/<script[\s\S]*?<\/script>/g, '')); anhGiay = await g.screenshot({ path: path.join(RA, '0-to-giay.png') }); await g.close();
  async function chup(ten, goc) {
    await p.waitForTimeout(450); n++;
    var kq = await p.evaluate(function (goc) {
      var ra = [], g = document.querySelector(goc || '#vgbBody') || document.body;
      if (document.scrollingElement.scrollWidth > innerWidth + 1) ra.push('tràn ngang');
      g.querySelectorAll('button,[role=button],.gvt-the[data-gvtp],.gvt-the[data-mthlan],.gvt-the[data-mthd],input,.shi').forEach(function (x) { var r = x.getBoundingClientRect(); if (r.width && r.height < 43.5 && !x.classList.contains('x')) ra.push('thấp ' + Math.round(r.height) + ': ' + (x.textContent || x.placeholder || '').trim().slice(0, 30)); });
      var w = document.createTreeWalker(g, NodeFilter.SHOW_TEXT), t;
      while ((t = w.nextNode())) { var s = t.nodeValue.trim(), e = t.parentElement; if (s && !e.closest('style,script') && e.getBoundingClientRect().width && parseFloat(getComputedStyle(e).fontSize) < 12.95) ra.push('chữ nhỏ: ' + s.slice(0, 30)); }
      if (/undefined|NaN|\[object/.test(g.innerText)) ra.push('chữ lạ');
      return ra;
    }, goc);
    kq.forEach(function (x) { hong.push(ten + ': ' + x); });
    await p.screenshot({ path: path.join(RA, ten + '.png') });
  }
  try {
    await p.goto('http://app.test/bep');
    await p.click('[data-nhom="RD"]'); await chup('1-phan-he-rd');
    await p.click('[data-go="MTHU"]'); await p.waitForSelector('[data-gvtp="M1"]'); await chup('2-mon-dang-thu');
    await p.click('[data-gvtp="M1"]'); await p.waitForSelector('[data-mthlan]'); await chup('3-cac-lan-thu');
    await p.click('[data-mthlan="TM2701-002"]'); await p.waitForSelector('[data-mthd]'); await chup('4-mot-lan-thu');
    await p.$eval('[data-mthd="2"]', function (o) { o.scrollIntoView({ block: 'center' }); }); await chup('4b-dong');
    await p.click('[data-mthd="2"]'); await p.waitForSelector('[data-mthsl]'); await chup('5-xac-nhan-dong', '.sh');
    await p.fill('[data-mthsl]', '150,5'); await p.click('[data-mthok]'); await p.waitForTimeout(300);
    var x = goi.filter(function (c) { return c[0] === 'vagabond.thu_mon.xac_dong'; }).pop();
    if (!x || JSON.stringify(x[1]) !== JSON.stringify({ ten: 'TM2701-002', i: 2, viet: '1.500', ma: 'NVLX03', sl: 150.5 })) hong.push('xác nhận dòng gửi sai: ' + JSON.stringify(x));
    await p.goBack(); await p.waitForSelector('#mthInTo');
    var mo = nc.waitForEvent('page'); await p.click('#mthInTo'); var w = await mo; await w.waitForTimeout(300);
    if (!/TỜ THỬ MÓN/.test(await w.content())) hong.push('cửa sổ in không có tờ'); await w.close();
    await p.goBack(); await p.waitForSelector('#mthCho'); await p.click('#mthCho'); await p.waitForSelector('[data-mthdoc]'); await chup('6-to-cho-xem-lai');
    await p.goBack(); await p.waitForSelector('#mthCho'); await p.goBack(); await p.waitForSelector('[data-go="HTHU"]');
    await p.click('[data-go="HTHU"]'); await p.waitForTimeout(600); await chup('7-hang-dung-thu');
    var chu = await p.evaluate(function () { return document.getElementById('vgb').innerText; });
    if (!/Tart Chanh Dây, lần 2/.test(chu) || /Chụp hình/.test(chu)) hong.push('Hàng dùng thử phải lọc sẵn mẫu thử');
  } catch (e) { hong.push(String(e.message).slice(0, 500)); await p.screenshot({ path: path.join(RA, 'loi.png') }).catch(function () { }); }
  if (tt) console.log(goi.map(function (c) { return c[0]; }).join(' '));
  await b.close();
  console.log(hong.length ? 'HỎNG\n' + hong.join('\n') : 'ĐẠT ' + n + ' màn');
  process.exit(hong.length ? 1 : 0);
})();
