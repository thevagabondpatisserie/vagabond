/* Kiểm BC18 "Dữ liệu hao hụt" (v807, #766, Codex 4908466301 / 4908466303) trong trình duyệt THẬT.
 *
 * Chạy NGUYÊN tệp app_bep.js trong Chromium, đúng như do_dieu_huong.cjs: trang /bep, đoạn head
 * thật, app_bep.js nạp lúc load. KHÔNG thay go, back, reset, __boot, scrLogin, vgbNacDuong hay
 * bất kỳ hàm nào của app. Chỉ máy chủ là giả:
 *   - frappe.auth.get_logged_user trả 'Guest' tới khi trang POST /api/method/login (theo phiên
 *     của từng ngữ cảnh trình duyệt), sau đó trả người dùng thử;
 *   - vagabond.bao_cao.chay tính kỳ như bao_cao.khoang_ngay (tuần từ thứ Hai, tháng, ngày từ
 *     mốc; tuỳ chọn trả nguyên tu, den) và trả một bảng BC18 rỗng đúng dạng;
 *   - mọi lời gọi khác qua du_lieu_thu.cjs như các công cụ ui_b khác.
 *
 * Vì sao không dùng vagabond/khung/kiem_thu/gia_lap_trang.js: tệp đó dựng trang đặt bánh của
 * khách (web_vue), không có khung /bep, router, màn đăng nhập. Ca node hanh_vi/bc18_dieu_huong_807.js
 * giữ vai kiểm tích hợp router; tệp này là bằng chứng cả app.
 *
 * Kịch bản:
 *   A. Đã đăng nhập, mở link cũ /du-lieu-hao-hut?tu=2026-11-23&den=2026-11-29: Tuỳ chọn đúng kỳ.
 *      Bấm Tuần, Tháng, Ngày: mốc gửi máy chủ là ngày bắt đầu kỳ đang xem, địa chỉ theo kỳ mới.
 *   B. Tuỳ chọn, đổi ô Từ ngày, Đến ngày, rồi bấm Tuần: mốc là ngày Từ mới, không còn mốc cũ.
 *   C. F5 (page.reload): mở lại đúng kỳ trên địa chỉ.
 *   D. Chép link đang xem, nút Lùi của trình duyệt về trang chủ, mở lại link: đúng kỳ.
 *   E. Khách chưa đăng nhập mở link: màn đăng nhập, điền, bấm Đăng nhập, trở lại đúng link và kỳ.
 *   F. Link không có kỳ: tuần trước của hôm nay (đồng hồ trang cố định 21/12/2026).
 *
 *   node cong_cu/ui_b/kiem_bc18_807.cjs              chạy bản app_bep.js trong repo
 *   node cong_cu/ui_b/kiem_bc18_807.cjs --app /tmp/cu.js   chạy một bản khác (vd bản 917e698)
 *
 * Mã trả 0: mọi ca đạt; 1: có ca trượt; 2: thiếu Playwright. Không chạm site thật. */
'use strict';
var fs = require('fs');
var path = require('path');
var cp = require('child_process');
var GOC = path.resolve(__dirname, '..', '..');
var CONG = path.join(GOC, 'vagabond', 'public');
var DL = require('./du_lieu_thu.cjs');

function thamSo(ten, macDinh) {
  var i = process.argv.indexOf('--' + ten);
  return i > 0 && process.argv[i + 1] ? process.argv[i + 1] : macDinh;
}
var APP = thamSo('app', '');
var ORIGIN = 'http://vgb.thu';
var NGUOI = 'thu.nghiem@vagabond.thu';
var HOM_NAY = '2026-12-21';

var pw;
try { pw = require('playwright'); } catch (e) { console.log('Thiếu Playwright: npm i playwright'); process.exit(2); }

function dauTrang() {
  var ma = 'import sys; sys.path.insert(0, %r); from vagabond.giao_dien import dau_trang_html, doc_appver; sys.stdout.write(dau_trang_html(1, doc_appver()))';
  var r = cp.spawnSync('python3', ['-B', '-c', ma.replace('%r', JSON.stringify(GOC))], { encoding: 'utf8' });
  if (r.status !== 0) throw new Error('Không lấy được đoạn head: ' + r.stderr);
  return r.stdout;
}
var DAU = dauTrang();
function trangHtml(user) {
  return '<!doctype html><html lang="vi"><head><meta charset="utf-8">' +
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">' +
    '<title>Màn hình nghiệp vụ</title>' + DAU +
    '<script>window.frappe={csrf_token:"thu",session:{user:' + JSON.stringify(user) + '},boot:{}};</script></head>' +
    '<body><div id="vgb"></div><script>window.addEventListener("load",function(){var s=document.createElement("script");' +
    's.src="/assets/vagabond/js/app_bep.js";document.body.appendChild(s);});</script></body></html>';
}
var LOAI = { '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.json': 'application/json' };
var ANH = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==', 'base64');

/* Kỳ như vagabond.bao_cao.khoang_ngay. */
function ngay(d) { return new Date(d + 'T00:00:00Z'); }
function iso(x) { return x.toISOString().slice(0, 10); }
function kyMayChu(ts) {
  if (ts.ky === 'tuy_chon') return [ts.tu, ts.den];
  var m = ngay(ts.moc);
  if (ts.ky === 'tuan') {
    var t = new Date(m); t.setUTCDate(t.getUTCDate() - ((t.getUTCDay() + 6) % 7));
    var d = new Date(t); d.setUTCDate(d.getUTCDate() + 6); return [iso(t), iso(d)];
  }
  if (ts.ky === 'thang') return [iso(new Date(Date.UTC(m.getUTCFullYear(), m.getUTCMonth(), 1))), iso(new Date(Date.UTC(m.getUTCFullYear(), m.getUTCMonth() + 1, 0)))];
  return [ts.moc, ts.moc];
}
function cong(d, n) { var x = ngay(d); x.setUTCDate(x.getUTCDate() + n); return iso(x); }

async function moNguCanh(trinh) {
  var ctx = await trinh.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, locale: 'vi-VN',
    timezoneId: 'Asia/Ho_Chi_Minh', isMobile: true, hasTouch: true, reducedMotion: 'reduce' });
  var pc = { dang_nhap: false, chay: [], login: 0, loi: [] };
  await ctx.route('**/*', async function (route) {
    var u = new URL(route.request().url());
    if (u.origin !== ORIGIN) return route.abort();
    var p = decodeURIComponent(u.pathname);
    if (p.indexOf('/api/') === 0) {
      var than = {};
      try { than = JSON.parse(route.request().postData() || '{}'); } catch (e) {
        try { new URLSearchParams(route.request().postData() || '').forEach(function (v, k) { than[k] = v; }); } catch (e2) { }
      }
      u.searchParams.forEach(function (v, k) { if (!(k in than)) than[k] = v; });
      var m = p.replace('/api/method/', '');
      var kq;
      if (m === 'login') {
        pc.login++;
        if (than.usr && than.pwd) { pc.dang_nhap = true; kq = { message: 'Logged In', full_name: 'Người thử' }; }
        else return route.fulfill({ status: 401, contentType: 'application/json', body: '{}' });
      } else if (m === 'frappe.auth.get_logged_user') {
        kq = { message: pc.dang_nhap ? NGUOI : 'Guest' };
      } else if (!pc.dang_nhap) {
        return route.fulfill({ status: 403, contentType: 'application/json', body: JSON.stringify({ exc_type: 'PermissionError' }) });
      } else if (m === 'vagabond.bao_cao.chay') {
        var k = kyMayChu(than);
        pc.chay.push({ ky: than.ky, moc: than.moc || '', tu: than.tu || '', den: than.den || '', ma: than.ma });
        kq = { message: { ma: than.ma, ten: 'Dữ liệu hao hụt', ic: '⚖️', mo: 'Việc cần kiểm trước khi tính hao hụt.',
          nhan_ky: k[0] + ' - ' + k[1], tu: k[0], den: k[1], khong_loc: 1,
          pham_vi: 'Bán và lệnh theo ngày ghi sổ trong kỳ.', loc_mo: 'Cả công ty.', ghi_chu: 'Dữ liệu giả của ca kiểm.',
          cot: [{ k: 'muc', nhan: 'Việc', kieu: 'chu' }], dong: [], cong: {}, nhap: 0, diem_ban: [] } };
      } else {
        kq = DL.tra(p, than, 'quan-tri');
        if (kq === undefined) kq = { message: null };
      }
      try { await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(kq) }); } catch (e) { }
      return;
    }
    if (p.indexOf('/assets/vagabond/') === 0) {
      var tep = path.join(CONG, p.slice('/assets/vagabond/'.length));
      if (APP && p === '/assets/vagabond/js/app_bep.js') tep = APP;
      if (fs.existsSync(tep)) return route.fulfill({ status: 200, contentType: LOAI[path.extname(tep)] || 'application/octet-stream', body: fs.readFileSync(tep) });
      return route.fulfill({ status: 404, body: '' });
    }
    if (/\.(png|jpe?g|webp|gif|ico)$/i.test(p) || p.indexOf('/files/') === 0) return route.fulfill({ status: 200, contentType: 'image/png', body: ANH });
    if (p === '/sw.js') return route.fulfill({ status: 404, body: '' });
    return route.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: trangHtml(pc.dang_nhap ? NGUOI : 'Guest') });
  });
  var trang = await ctx.newPage();
  trang.on('pageerror', function (e) { pc.loi.push(String(e.message || e)); });
  await trang.addInitScript(function () {
    try { Object.defineProperty(navigator, 'serviceWorker', { get: function () { return undefined; } }); } catch (e) { }
  });
  /* Đồng hồ của trang cố định cho ca F (tuần trước của hôm nay); bộ hẹn giờ vẫn chạy. */
  await trang.clock.setFixedTime(new Date(HOM_NAY + 'T09:00:00+07:00'));
  return { ctx: ctx, trang: trang, pc: pc };
}

var DAT = 0, HONG = 0;
function la(ten, thuc, mong) {
  var a = JSON.stringify(thuc), b = JSON.stringify(mong);
  if (a === b) { DAT++; console.log('  DAT   ' + ten); }
  else { HONG++; console.log('  HONG  ' + ten + '\n        được ' + a + '\n        cần  ' + b); }
}
function cho(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

/* Chờ màn BC18 vẽ xong kỳ (tu, den) mới: lời gọi chay thứ n đã về, chip kỳ có mặt, địa chỉ đã ghi. */
async function choKy(t, soCu, han) {
  var den = Date.now() + (han || 15000);
  while (Date.now() < den) {
    if (t.pc.chay.length > soCu) {
      var xong = await t.trang.evaluate(function () {
        return !!document.querySelector('[data-bcky]') && !/Đang cộng sổ/.test((document.getElementById('vgbBody') || document.body).textContent);
      });
      if (xong) { await cho(120); return true; }
    }
    await cho(30);
  }
  return false;
}
async function trangThai(t) {
  return t.trang.evaluate(function () {
    var c = document.querySelector('[data-bcky].on, [data-bcky][aria-pressed="true"], [data-bcky].chon');
    return { dia: location.pathname + location.search, chip: c ? c.getAttribute('data-bcky') : '',
      bcTu: (document.getElementById('bcTu') || {}).value || '', bcDen: (document.getElementById('bcDen') || {}).value || '' };
  });
}
function diaKy(tu, den) { return '/du-lieu-hao-hut?tu=' + tu + '&den=' + den; }
function cuoi(t) { var x = t.pc.chay[t.pc.chay.length - 1] || {}; return x; }

async function bamChip(t, k) {
  var n = t.pc.chay.length;
  /* v952: chip kỳ nằm trong ô sổ của hàng chip gọn, bấm chip Khoảng ngày trước như người dùng. */
  if (!await t.trang.isVisible('[data-bcky="' + k + '"]')) await t.trang.click('.lcg:has([data-bcky]) [data-lcgn]');
  await t.trang.click('[data-bcky="' + k + '"]');
  if (!await choKy(t, n)) throw new Error('Bấm chip ' + k + ' không vẽ lại kỳ');
}

(async function () {
  var trinh = await pw.chromium.launch();
  try {
    /* ---------- A, B, C, D: đã đăng nhập ---------- */
    console.log('A-D. Đã đăng nhập, mở link cũ của tin tuần');
    var t = await moNguCanh(trinh);
    t.pc.dang_nhap = true;
    await t.trang.goto(ORIGIN + diaKy('2026-11-23', '2026-11-29'));
    if (!await choKy(t, 0, 30000)) throw new Error('BC18 không mở từ link');
    var s = await trangThai(t);
    la('A1 link cũ: gọi máy chủ kỳ Tuỳ chọn đúng tu, den của link', [cuoi(t).ma, cuoi(t).ky, cuoi(t).tu, cuoi(t).den], ['BC18', 'tuy_chon', '2026-11-23', '2026-11-29']);
    la('A1 link cũ: địa chỉ giữ kỳ, ô Từ/Đến đúng kỳ', [s.dia, s.bcTu, s.bcDen], [diaKy('2026-11-23', '2026-11-29'), '2026-11-23', '2026-11-29']);

    await bamChip(t, 'tuan'); s = await trangThai(t);
    la('A2 bấm Tuần: mốc là ngày đầu kỳ đang xem (23/11), không phải hôm nay hay tuần trước', [cuoi(t).ky, cuoi(t).moc], ['tuan', '2026-11-23']);
    la('A2 bấm Tuần: địa chỉ theo kỳ máy chủ trả', s.dia, diaKy('2026-11-23', '2026-11-29'));
    await bamChip(t, 'thang'); s = await trangThai(t);
    la('A3 bấm Tháng: mốc 23/11, kỳ tháng 11', [cuoi(t).ky, cuoi(t).moc, s.dia], ['thang', '2026-11-23', diaKy('2026-11-01', '2026-11-30')]);
    await bamChip(t, 'ngay'); s = await trangThai(t);
    la('A4 bấm Ngày: mốc 23/11', [cuoi(t).ky, cuoi(t).moc, s.dia], ['ngay', '2026-11-23', diaKy('2026-11-23', '2026-11-23')]);

    /* B: Tuỳ chọn, đổi khoảng, rồi chip. */
    await bamChip(t, 'tuy_chon');
    var n = t.pc.chay.length;
    await t.trang.fill('#bcTu', '2026-10-07');
    if (!await choKy(t, n)) throw new Error('Đổi Từ ngày không vẽ lại');
    n = t.pc.chay.length;
    await t.trang.fill('#bcDen', '2026-10-20');
    if (!await choKy(t, n)) throw new Error('Đổi Đến ngày không vẽ lại');
    s = await trangThai(t);
    la('B1 đổi ô Từ, Đến: máy chủ nhận khoảng mới, địa chỉ theo khoảng mới', [cuoi(t).ky, cuoi(t).tu, cuoi(t).den, s.dia], ['tuy_chon', '2026-10-07', '2026-10-20', diaKy('2026-10-07', '2026-10-20')]);
    await bamChip(t, 'tuan'); s = await trangThai(t);
    la('B2 rồi bấm Tuần: mốc là Từ ngày MỚI (07/10), không còn mốc cũ 23/11', [cuoi(t).ky, cuoi(t).moc, s.dia], ['tuan', '2026-10-07', diaKy('2026-10-05', '2026-10-11')]);

    /* C: F5. */
    n = t.pc.chay.length;
    await t.trang.reload();
    if (!await choKy(t, n, 30000)) throw new Error('F5 không mở lại BC18');
    s = await trangThai(t);
    la('C F5: mở lại đúng kỳ trên địa chỉ (Tuỳ chọn 05/10 - 11/10)', [cuoi(t).ky, cuoi(t).tu, cuoi(t).den, s.dia], ['tuy_chon', '2026-10-05', '2026-10-11', diaKy('2026-10-05', '2026-10-11')]);
    await bamChip(t, 'thang'); s = await trangThai(t);
    la('C sau F5 bấm Tháng: mốc 05/10, tháng 10', [cuoi(t).moc, s.dia], ['2026-10-05', diaKy('2026-10-01', '2026-10-31')]);

    /* D: chép link đang xem, rời màn bằng nút Lùi của trình duyệt (về trang chủ), rồi mở lại
       link đã chép. App cắt chồng màn khi Lùi nên nút Tiến của trình duyệt không mở lại màn
       (hành vi sẵn có của khung app, không thuộc PR này); quay lại qua router của app (go, back)
       đã kiểm ở hanh_vi/bc18_dieu_huong_807.js. */
    var link = (await trangThai(t)).dia;
    await t.trang.goBack();
    await t.trang.waitForSelector('#vgbBody .gwrap .gt[data-nhom]', { timeout: 15000 });
    s = await trangThai(t);
    la('D1 nút Lùi của trình duyệt: về trang chủ, địa chỉ rời /du-lieu-hao-hut', s.dia.indexOf('/du-lieu-hao-hut') === 0, false);
    n = t.pc.chay.length;
    await t.trang.goto(ORIGIN + link);
    var ve = await choKy(t, n, 30000);
    s = await trangThai(t);
    la('D2 mở lại link đã chép: BC18 đúng kỳ tháng 10 đang xem', [ve, cuoi(t).ky, cuoi(t).tu, cuoi(t).den, s.dia], [true, 'tuy_chon', '2026-10-01', '2026-10-31', diaKy('2026-10-01', '2026-10-31')]);
    la('A-D không lỗi JavaScript trên trang', t.pc.loi, []);
    await t.ctx.close();

    /* ---------- E: khách chưa đăng nhập ---------- */
    console.log('E. Chưa đăng nhập mở link, đăng nhập rồi trở lại đúng link');
    var g = await moNguCanh(trinh);
    await g.trang.goto(ORIGIN + diaKy('2026-11-23', '2026-11-29'));
    await g.trang.waitForSelector('#lgU', { timeout: 30000 });
    la('E1 chưa đăng nhập: hiện màn đăng nhập, chưa gọi báo cáo', [await g.trang.isVisible('#lgGo'), g.pc.chay.length], [true, 0]);
    await g.trang.fill('#lgU', 'thu.nghiem@vagabond.thu');
    await g.trang.fill('#lgP', 'mat-khau-gia');
    await g.trang.click('#lgGo');
    if (!await choKy(g, 0, 30000)) throw new Error('Sau đăng nhập không mở BC18');
    s = await trangThai(g);
    la('E2 đăng nhập xong: mở đúng BC18 kỳ của link', [g.pc.login, cuoi(g).ma, cuoi(g).ky, cuoi(g).tu, cuoi(g).den], [1, 'BC18', 'tuy_chon', '2026-11-23', '2026-11-29']);
    la('E2 địa chỉ về đúng link (bỏ v, t của lần nạp lại)', s.dia, diaKy('2026-11-23', '2026-11-29'));
    await bamChip(g, 'tuan'); s = await trangThai(g);
    la('E3 sau đăng nhập bấm Tuần: mốc 23/11', [cuoi(g).moc, s.dia], ['2026-11-23', diaKy('2026-11-23', '2026-11-29')]);
    la('E không lỗi JavaScript trên trang', g.pc.loi, []);
    await g.ctx.close();

    /* ---------- F: link không có kỳ ---------- */
    console.log('F. Link không có kỳ');
    var f = await moNguCanh(trinh);
    f.pc.dang_nhap = true;
    await f.trang.goto(ORIGIN + '/du-lieu-hao-hut');
    if (!await choKy(f, 0, 30000)) throw new Error('BC18 không mở từ /du-lieu-hao-hut');
    s = await trangThai(f);
    var tuanTruoc = kyMayChu({ ky: 'tuan', moc: cong(HOM_NAY, -7) });
    la('F không có kỳ: tuần trước của hôm nay (21/12 -> 14/12 - 20/12)', [cuoi(f).ky, cuoi(f).moc, s.dia], ['tuan', cong(HOM_NAY, -7), diaKy(tuanTruoc[0], tuanTruoc[1])]);
    la('F không lỗi JavaScript trên trang', f.pc.loi, []);
    await f.ctx.close();
  } catch (e) {
    HONG++;
    console.log('  HONG  ' + (e && e.message || e));
  } finally {
    await trinh.close();
  }
  console.log('\nBC18 trình duyệt thật, nguyên app_bep.js: ' + DAT + ' ca dat, ' + HONG + ' ca hong');
  process.exit(HONG ? 1 : 0);
})();
