/* v1343: mở NGUYÊN app /bep (giao diện mới) trên Chromium 390x844, máy chủ giả, dữ liệu bịa, đi đúng đường người dùng bấm:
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
var goi = [], che = {};
/* Dữ liệu lạ: tên rất dài có thẻ HTML, ô trống. */
function lam_la(o) { return JSON.parse(JSON.stringify(o), function (k, v) { return /^(ten_mon|ten_giay|ten_ma|nhan_xet|vi_sao|nhac|viet)$/.test(k) && typeof v === 'string' ? '<img src=x onerror="window.DINH=1">' + 'TênRấtDàiKhôngCáchChữ'.repeat(6) : /^(ngay|cach_lam|nguoi|ra_duoc|anh|kho)$/.test(k) && typeof v === 'string' ? '' : v; }); }
function tra(m, a) {
  var t = m.replace('vagabond.', '');
  if (m === 'frappe.auth.get_logged_user') return Q.user;
  if (t === 'nhan_su.khoi_dong') return Object.assign({ kho: ['Kho Lab - TV'], nhom: [], vai: VAI, o_trang_chu: Q }, CTX);
  if (t === 'nhan_su.o_duoc_vao') return Q;
  if (t === 'thu_mon.ds_mon') return { ds: [{ name: 'M1', ten_mon: 'Tart Chanh Dây', nhom: '', trang_thai: 'dang_thu', so_lan: 2, gan: gan2 }, { name: 'M2', ten_mon: 'Bánh Nếp Xoài', nhom: '', trang_thai: 'dat', so_lan: 1, gan: Object.assign({}, gan1, { chot: 'Đạt' }) },
    { name: 'M3', ten_mon: 'Flan Dừa Nướng', nhom: '', trang_thai: 'chua_thu', so_lan: 0, gan: null }], dem_tt: { tat: 3, dang_thu: 1, dat: 1, chua_thu: 1 }, tu_khoa: a.tu_khoa || '', tong: 3, tong_loc: 3, con: false, nhom_ban: [], xem_gia: false, sua_duoc: false, he_so: {}, cho: 2, trang_thai: a.trang_thai || '', nhom: '', khoang: '' };
  if (t === 'thu_mon.cac_lan' && a.mon === 'M2') return { mon: 'M2', ten_mon: 'Bánh Nếp Xoài', nhom: '', ket_luan: 'dat', ds: [Object.assign({}, gan1, { chot: 'Đạt' })], xem_gia: false, to_cho: [], me_du: 3, me_da: che.trong ? 0 : 1, me_trong: che.trong ? 2 : 0,
    me_lon: che.trong ? [] : [Object.assign({}, gan1, { ten: 'TM2701-011', lan: 1, me_lon: 1, nhan: 5, ra_duoc: '29 cái', chot: 'Sửa tiếp', cho_xac: 1, cach_lam: 'Nướng thêm 4 phút, lò đầy khay', nhan_xet: 'Viền hơi sậm' }), Object.assign({}, gan1, { ten: 'TM2701-010', lan: 0, me_lon: 1, cu: 1, nhan: 5, ra_duoc: '28 cái', chot: 'Đạt' })],
    me_cho: che.nhieu ? Array.from({ length: 9 }, function (_x, i) { return { ten: 'TM2701-1' + i, lan: 10 + i, ngay: '2027-01-06', me_lon: 1, nhan: 10 }; }) : che.trong ? [] : [{ ten: 'TM2701-012', lan: 2, ngay: '2027-01-06', me_lon: 1, nhan: 10 }, { ten: 'TM2701-013', lan: 3, ngay: '2027-01-04', me_lon: 1, nhan: 5, cu: 1 }], nhan_san: [2, 3, 4, 5, 8, 10, 15, 20].map(function (k) { return { nhan: k, ra: 6 * k + ' cái' }; }) };
  if (t === 'thu_mon.cac_lan') return { mon: a.mon, ten_mon: 'Tart Chanh Dây', nhom: '', ket_luan: 'dang_thu', ds: [gan2, gan1], xem_gia: false, to_cho: [] };
  if (t === 'thu_mon.mot_lan' && che.cheMa) return Object.assign({}, LAN2, { ten: 'TM2701-004', mon: 'M2', ten_mon: 'Bánh Nếp Xoài', lan: 0, me_lon: 1, trang_thai: 'Chờ xem lại', vi_sao: 'Phiếu mẻ lớn không rõ mã tờ. Chọn đúng phiếu đã in' });
  if (t === 'thu_mon.mot_lan' || t === 'thu_mon.xac_dong') return LAN2;
  if (t === 'thu_mon.cho_xem') return { to: [Object.assign({}, gan1, { ten: 'TM2701-004', ten_giay: '', trang_thai: 'Chờ xem lại', vi_sao: 'Giấy không ghi tên món' })], anh: [{ ten: 'AT2701-0003', luc: '2027-01-05 09:12', so_anh: 2, loi: 'Máy chưa đọc được giấy này.' }], mon: che.cheMa ? [{ name: 'M2', ten_mon: 'Bánh Nếp Xoài' }] : [{ name: 'M1', ten_mon: 'Tart Chanh Dây' }], sua_duoc: true };
  if (t === 'thu_mon.in_to' || t === 'thu_mon.in_me_lon' || t === 'giay_bep.tep_in') return { html: giay, ten: 'TM2701-003', lan: 3 };
  return m === 'frappe.client.get_list' ? [] : TRA_THEM(t, a || {});
}
function TRA_THEM(t, a) {
  if (t === 'xuat_noi_bo.khoi_dong') return { muc_dich: [{ ma: 'rnd', ten: 'Mẫu thử, nghiên cứu công thức', mo: '', bo_phan: 'Sonneto Lab' }, { ma: 'marketing', ten: 'Chụp hình', mo: '', bo_phan: 'Marketing' }], kho: [{ name: 'Kho Lab - TV', warehouse_name: 'Kho Lab' }], duoc_duyet: 1, bo_phan: [], cach_phan_bo: [], chon_so_ky: [], toi: Q.user };
  if (t === 'xuat_noi_bo.ds_phieu') return [['rnd', 'Mẫu thử, nghiên cứu công thức', 'Mẫu thử, nghiên cứu công thức. Bộ phận chịu: Sonneto Lab. Món thử Tart Chanh Dây, lần 2, tờ TM2701-002', 0], ['marketing', 'Chụp hình', 'Chụp hình', 1]].filter(function (x) { return !a.muc_dich || x[0] === a.muc_dich; }).map(function (x, i) {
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
      if (che.cham && /thu_mon/.test(m)) await new Promise(function (x) { setTimeout(x, che.cham); });
      if (che.rot && /thu_mon/.test(m)) return r.abort();
      if (che.loi && /thu_mon/.test(m)) return r.fulfill({ status: 417, contentType: 'application/json', body: JSON.stringify({ exc_type: 'ValidationError', _server_messages: JSON.stringify([JSON.stringify({ message: 'Giấy này vừa có người khác sửa.' })]) }) });
      var tl = tra(m, a); if (che.la && /thu_mon\.(mot_lan|cac_lan|cho_xem|ds_mon)/.test(m)) tl = lam_la(tl);
      return r.fulfill({ contentType: 'application/json', body: JSON.stringify({ message: tl }) });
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
  /* PHÁ THỬ: bấm liền, mạng rớt, máy chủ từ chối, rời màn giữa chừng, dữ liệu lạ. */
  var dem = function (ham) { return goi.filter(function (c) { return c[0] === 'vagabond.thu_mon.' + ham; }).length; };
  var mo = async function (ds) { che = {}; await p.goto('http://app.test/bep'); await p.click('[data-nhom="RD"]'); await p.click('[data-go="MTHU"]'); for (var i = 0; i < ds.length; i++) { await p.waitForSelector(ds[i]); await p.click(ds[i]); } };
  var M = '[data-gvtp="M1"]', L = '[data-mthlan="TM2701-002"]', lien = function (s) { return p.evaluate(function (s) { for (var i = 0; i < 5; i++) { var n = document.querySelector(s); if (n) n.click(); } }, s); };
  var canh = async function (ten, f) { n++; try { await f(); } catch (e) { hong.push('phá ' + ten + ': ' + String(e.message).slice(0, 300)); await p.screenshot({ path: path.join(RA, 'pha-loi-' + n + '.png') }).catch(function () { }); } };
  var phai = function (dk, cau) { if (!dk) throw new Error(cau); };
  await canh('phiếu mẻ lớn', async function () {
    await mo(['[data-gvtp="M2"]']); await p.waitForSelector('#mthInMe'); await chup('8-me-lon');
    await p.click('#mthInMe'); await p.waitForSelector('.sh .shi'); phai(await p.$$eval('.sh .shi', function (a) { return a.length; }) === 2, 'phiếu công thức cũ lọt vào danh sách in lại'); await chup('9-in-lai', '.sh');
    await p.click('.sh .shi >> text=In phiếu mới'); await p.waitForSelector('.sh .shi >> text=Nhân 5 lần'); await chup('10-nhan-me', '.sh');
    goi = []; var m = nc.waitForEvent('page'); await p.click('.sh .shi >> text=Nhân 5 lần'); await (await m).close(); await p.waitForTimeout(300);
    var x = goi.filter(function (c) { return c[0] === 'vagabond.thu_mon.in_me_lon'; }); phai(JSON.stringify(x.map(function (c) { return c[1]; })) === '[{"mon":"M2","nhan":5}]', 'gửi sai: ' + JSON.stringify(x));
    await mo([]); che.trong = 1; await p.click('[data-gvtp="M2"]'); await p.waitForSelector('#mthInMe'); await chup('11-me-lon-trong');
    phai(!await p.$('.sh'), 'còn hộp mở'); await mo([]); che.nhieu = 1; await p.click('[data-gvtp="M2"]'); await p.waitForSelector('#mthInMe'); await p.click('#mthInMe'); await p.waitForSelector('.sh .shi');
    phai(await p.$('.sh input'), 'quá 8 phiếu chờ mà không có ô tìm'); await p.fill('.sh input', 'mẻ lớn 15'); phai((await p.$$('.sh .shi')).length === 1, 'ô tìm không lọc'); await chup('12-tim-phieu', '.sh');
  });
  await canh('phiếu mẻ lớn che mã', async function () {
    await p.goto('http://app.test/bep'); await p.click('[data-nhom="RD"]'); await p.click('[data-go="MTHU"]'); await p.waitForSelector('#mthCho'); await p.click('#mthCho'); await p.waitForSelector('[data-mthlan="TM2701-004"]'); che = { cheMa: 1 };
    await p.click('[data-mthlan="TM2701-004"]'); await p.waitForSelector('#mthXep'); await chup('13-che-ma'); goi = []; await p.click('#mthXep'); await p.waitForSelector('.sh .shi'); phai(!/Món thử mới/.test(await p.innerText('.sh')), 'còn mục Món thử mới');
    await p.evaluate(function () { var o = [].slice.call(document.querySelectorAll('.sh .shi')); o[0].click(); }); await p.waitForTimeout(500); var c = await p.innerText('.sh'); await chup('14-chon-phieu', '.sh');
    phai(/Mẻ lớn 2/.test(c) && !/lần thử mới/.test(c) && !/Lần 1/.test(c), 'danh sách còn lần thử: ' + c);
  });
  await canh('in bấm liền', async function () { await mo([M]); await p.waitForSelector('#mthInTo'); goi = []; che.cham = 400; await lien('#mthInTo'); await p.waitForTimeout(900); phai(dem('in_to') === 1, 'bấm 5 lần in ra ' + dem('in_to') + ' tờ'); });
  await canh('xác nhận bấm liền', async function () { await mo([M, L, '[data-mthd="2"]']); await p.waitForSelector('[data-mthok]'); await p.fill('[data-mthsl]', '5'); goi = []; che.cham = 400; await lien('[data-mthok]'); await p.waitForTimeout(900); phai(dem('xac_dong') === 1, 'bấm 5 lần gửi ' + dem('xac_dong') + ' lần'); });
  await canh('số lạ', async function () { await mo([M, L, '[data-mthd="2"]']); goi = []; for (var v of ['', '0', '-5', 'abc']) { await p.evaluate(function (v) { document.querySelector('[data-mthsl]').value = v; document.querySelector('[data-mthok]').click(); }, v); } await p.waitForTimeout(200); phai(!dem('xac_dong'), 'số rỗng, 0, âm, chữ vẫn gửi'); });
  for (var kieu of ['rot', 'loi']) await canh('lưu hỏng ' + kieu, async function () { await mo([M, L, '[data-mthd="2"]']); await p.waitForSelector('[data-mthok]'); await p.fill('[data-mthsl]', '77'); che[kieu] = 1; await p.click('[data-mthok]'); await p.waitForTimeout(500); phai(await p.$eval('[data-mthsl]', function (o) { return o.value; }) === '77', 'mất số đang gõ'); phai(!/undefined|TypeError/.test(await p.evaluate(function () { return document.body.innerText; })), 'câu lỗi lạ'); });
  await canh('mở màn khi rớt mạng rồi thử lại', async function () { await mo([M]); await p.waitForSelector(L); che.rot = 1; await p.click(L); await p.waitForSelector('#mthLai'); che = {}; await p.click('#mthLai'); await p.waitForSelector('[data-mthd]'); });
  await canh('rời màn lúc đang tải', async function () { await mo([M]); await p.waitForSelector(L); che.cham = 600; await p.click(L); await p.waitForTimeout(100); await p.goBack(); await p.waitForTimeout(1500); phai(!await p.$('[data-mthd]'), 'màn cũ trả lời muộn đè màn mới'); });
  await canh('lùi khi hộp xác nhận đang mở', async function () { await mo([M, L, '[data-mthd="2"]']); await p.waitForSelector('[data-mthok]'); await p.goBack(); await p.waitForTimeout(600); phai(!await p.$('[data-mthok]'), 'hộp còn nằm lại sau khi lùi'); });
  await canh('dữ liệu lạ', async function () { await mo([]); await p.waitForSelector(M); await p.goBack(); che.la = 1; await p.click('[data-go="MTHU"]'); await p.waitForSelector(M); await chup('pha-1-ds'); await p.click(M); await p.waitForSelector(L); await chup('pha-2-lan'); await p.click(L); await p.waitForSelector('[data-mthd]'); await chup('pha-3-to'); await p.goBack(); await p.waitForSelector(L); await p.goBack(); await p.click('#mthCho'); await p.waitForSelector('[data-mthdoc]'); await chup('pha-4-cho'); phai(!await p.evaluate(function () { return window.DINH; }), 'chữ trên giấy chạy được thành mã'); });
  if (tt) console.log(goi.map(function (c) { return c[0]; }).join(' '));
  await b.close();
  console.log(hong.length ? 'HỎNG\n' + hong.join('\n') : 'ĐẠT ' + n + ' cảnh');
  process.exit(hong.length ? 1 : 0);
})();
