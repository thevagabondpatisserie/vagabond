/* Ca kiểm HÀNH VI v807 (Codex 4908466301, 4908466303): BC18 "Dữ liệu hao hụt" qua đủ lớp điều hướng.
 *
 * NẠP THẬT vào node với DOM giả (dom_gia.js, cùng cách các ca hành vi màn /bep khác):
 *   - today, addDays của 00-nen.js;
 *   - TOÀN BỘ 01-khung-app.js (frame, go, back, reset, vgbApNac, vgbXuLyPopstate);
 *   - bảng VGB_DUONG, VGB_DIA_NAP, vgbApDiaChi, đường đăng nhập (vgbGhiDich, vgbLayDich),
 *     vgbMoTheoDiaChi và vgbGo THẬT của 02-trang-chu.js;
 *   - TOÀN BỘ 14-bao-cao.js (bchhTuDiaChi chạy lúc nạp như trên trang, scrBaoCaoXem, chip kỳ).
 * Trình duyệt giả có thanh địa chỉ, ngăn xếp lịch sử và kho phiên. Máy chủ giả trả kỳ đúng như
 * bao_cao.chay (tuần, tháng, ngày tính từ mốc; tuỳ chọn trả nguyên tu, den). Mỗi ca bấm đúng
 * chuỗi thao tác của nhân viên: khởi động từ link, bấm chip, đổi ô ngày, rời màn, lùi, F5,
 * hết phiên rồi đăng nhập lại. gia_lap_trang.js là bộ của trang khách (đặt bánh), không nạp app
 * /bep, nên màn /bep dùng dom_gia như chuong_619.js, nhac_viec_802.js.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/bc18_dieu_huong_807.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var m = new RegExp('(?:async )?function ' + ten + '\\(').exec(src);
  if (!m) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', m.index), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(m.index, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
function doan(src, dau, cuoiHam) {
  var a = src.indexOf(dau);
  if (a < 0) throw new Error('Khong thay ' + dau);
  var hm = layHam(src.slice(a), cuoiHam);
  return src.slice(a, src.indexOf(hm, a) + hm.length);
}
var NEN = doc('00-nen.js'), KHUNG = doc('01-khung-app.js'), TC = doc('02-trang-chu.js'), BC = doc('14-bao-cao.js');

var dat = 0, hong = 0;
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); }
  else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
async function nghi() { for (var i = 0; i < 30; i++) await new Promise(function (r) { setImmediate(r); }); }

var APP = 'https://app.thevagabondpatisserie.com';
var HOM_NAY = '2026-12-21';

/* Máy chủ giả: kỳ giống bao_cao.khoang_ngay (tuần từ thứ Hai). */
function ngay(d) { return new Date(d + 'T00:00:00Z'); }
function iso(x) { return x.toISOString().slice(0, 10); }
function kyMayChu(ts) {
  if (ts.ky === 'tuy_chon') return [ts.tu, ts.den];
  var m = ngay(ts.moc);
  if (ts.ky === 'ngay') return [ts.moc, ts.moc];
  if (ts.ky === 'tuan') { var t = new Date(m); t.setUTCDate(t.getUTCDate() - ((t.getUTCDay() + 6) % 7));
    var d = new Date(t); d.setUTCDate(d.getUTCDate() + 6); return [iso(t), iso(d)]; }
  if (ts.ky === 'thang') { var a = new Date(Date.UTC(m.getUTCFullYear(), m.getUTCMonth(), 1));
    var b = new Date(Date.UTC(m.getUTCFullYear(), m.getUTCMonth() + 1, 0)); return [iso(a), iso(b)]; }
  return [ts.moc, ts.moc];
}

/* Trình duyệt giả: một thẻ có thanh địa chỉ, lịch sử và kho phiên (giữ qua F5 cùng thẻ). */
function trinhDuyet(dia) {
  var q = dia.indexOf('?');
  var tb = { pathname: q < 0 ? dia : dia.slice(0, q), search: q < 0 ? '' : dia.slice(q), phien: {}, ls: [] };
  return tb;
}
function napApp(tb) {
  var tl = dg.taiLieuGia();
  tl.head = new dg.ElementGia('head');
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var ve = { api: [], ts: [] };
  var loc = { hostname: 'app.thevagabondpatisserie.com', hash: '' };
  Object.defineProperty(loc, 'pathname', { get: function () { return tb.pathname; }, set: function (v) { tb.pathname = v; } });
  Object.defineProperty(loc, 'search', { get: function () { return tb.search; }, set: function (v) { tb.search = v; } });
  Object.defineProperty(loc, 'href', { get: function () { return APP + tb.pathname + tb.search; }, set: function () {} });
  function datDia(u) {
    var s = String(u).replace(APP, ''); var q = s.indexOf('?');
    tb.pathname = q < 0 ? s : s.slice(0, q); tb.search = q < 0 ? '' : s.slice(q);
  }
  var lichSu = {
    state: null,
    pushState: function (st, t, u) { tb.ls.push({ st: st, u: APP + tb.pathname + tb.search }); this.state = st; datDia(u); },
    replaceState: function (st, t, u) { this.state = st; datDia(u); },
    back: function () { var x = tb.ls.pop(); if (x) datDia(x.u); }
  };
  var DateGia = function (a) { return a === undefined ? new Date(HOM_NAY + 'T09:00:00') : new (Function.prototype.bind.apply(Date, [null].concat([].slice.call(arguments))))(); };
  DateGia.now = function () { return new Date(HOM_NAY + 'T09:00:00').getTime(); };
  DateGia.UTC = Date.UTC; DateGia.parse = Date.parse; DateGia.prototype = Date.prototype;
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: DateGia,
    URL: URL, URLSearchParams: URLSearchParams, encodeURIComponent: encodeURIComponent,
    document: tl, location: loc, APPNAME: 'Vagabond', history: lichSu,
    sessionStorage: { getItem: function (k) { return Object.prototype.hasOwnProperty.call(tb.phien, k) ? tb.phien[k] : null; },
      setItem: function (k, v) { tb.phien[k] = String(v); }, removeItem: function (k) { delete tb.phien[k]; } },
    frappe: { session: { user: 'kt@vi-du.test' } },
    requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f) { f(); return 0; }, clearTimeout: function () {},
    api: function (m, ts) {
      ve.api.push(m); ve.ts.push(JSON.parse(JSON.stringify(ts || {})));
      if (m === 'vagabond.bao_cao.chay') {
        var k = kyMayChu(ts);
        return Promise.resolve({ ma: ts.ma, ten: 'Dữ liệu hao hụt', ic: '⚖️', mo: 'mô tả', nhan_ky: k[0] + ' - ' + k[1], tu: k[0], den: k[1],
          khong_loc: 1, pham_vi: 'Bán và lệnh theo ngày ghi sổ trong kỳ.', loc_mo: 'Cả công ty.', ghi_chu: 'Đọc lúc 08:00 14/12.',
          cot: [{ k: 'muc', nhan: 'Việc', kieu: 'chu' }], dong: [], cong: {}, nhap: 0, diem_ban: [] });
      }
      return Promise.reject(new Error('api la ' + m));
    },
  };
  g.window = g;
  g.addEventListener = function () {};
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast() {}', 'function sheet() {}', 'function dSkin() {}', 'function vgbCss() {}', 'function busy() {}',
    'function money(n) { return String(n); }', 'function shortWh(x) { return String(x || ""); }',
    'function posChipNut(attr, chu, dang) { return "<button type=\\"button\\" " + attr + " data-dang=\\"" + (dang ? 1 : 0) + "\\">" + h(chu) + "</button>"; }',
    'function kmHangChip(x) { return "<div class=\\"hang\\">" + x + "</div>"; }',
    'function confirmSheet() { return Promise.resolve(true); }',
    'async function scrHome() { frame(APPNAME, "<div>trang chu</div>"); }',
    'async function scrVclList() { frame("Việc cần làm", "<div>viec</div>"); }',
    'async function scrLogin() { frame("Đăng nhập", "<div>dang nhap</div>"); }',
  ].join('\n'), g);
  vm.runInContext(layHam(NEN, 'today') + '\n' + layHam(NEN, 'addDays'), g);
  vm.runInContext(KHUNG, g, { filename: '01-khung-app.js' });
  vm.runInContext(doan(TC, 'var VGB_DUONG = {', 'vgbMoTheoDiaChi') + '\n' + layHam(TC, 'vgbGo'), g, { filename: '02-trang-chu.js' });
  vm.runInContext(BC, g, { filename: '14-bao-cao.js' });
  return { g: g, tl: tl, ve: ve };
}
/* Khởi động như __boot: reset(scrHome) đưa địa chỉ về /bep, rồi mở màn theo địa chỉ đã nạp. */
async function khoiDong(a) { await a.g.reset(a.g.scrHome); a.g.vgbMoTheoDiaChi(); await nghi(); }
function diaChi(tb) { return tb.pathname + tb.search; }
function tsCuoi(a) { return a.ve.ts[a.ve.ts.length - 1]; }
function chip(a, ky) { return a.tl.querySelectorAll('[data-bcky]').filter(function (n) { return n.getAttribute('data-bcky') === ky; })[0]; }
async function bamChip(a, ky) { var c = chip(a, ky); a.tl.getElementById('vgbBody').onclick({ target: c, preventDefault: function () {} }); await nghi(); }

(async function () {
  console.log('v807 hành vi: BC18 qua khung app, router, chip kỳ, lùi, F5, đăng nhập');
  var LINK = '/du-lieu-hao-hut?tu=2026-11-23&den=2026-11-29';

  /* 1. Link tin tuần cũ, mở muộn sang tuần sau. */
  var tb = trinhDuyet(LINK);
  var a = napApp(tb);
  await khoiDong(a);
  la('mở đúng kỳ của link', [tsCuoi(a).ky, tsCuoi(a).tu, tsCuoi(a).den], ['tuy_chon', '2026-11-23', '2026-11-29']);
  la('địa chỉ giữ kỳ sau khởi động', diaChi(tb), LINK);

  /* 2. Link cũ rồi bấm chip Tuần, Tháng, Ngày: giữ ngày đang xem (Codex 4908466303). */
  await bamChip(a, 'tuan');
  la('chip Tuần: mốc là ngày bắt đầu kỳ đang xem', [tsCuoi(a).ky, tsCuoi(a).moc], ['tuan', '2026-11-23']);
  la('địa chỉ theo kỳ tuần máy chủ trả', diaChi(tb), '/du-lieu-hao-hut?tu=2026-11-23&den=2026-11-29');
  await bamChip(a, 'thang');
  la('chip Tháng: tháng 11', [tsCuoi(a).ky, tsCuoi(a).moc], ['thang', '2026-11-23']);
  la('địa chỉ tháng 11', diaChi(tb), '/du-lieu-hao-hut?tu=2026-11-01&den=2026-11-30');
  await bamChip(a, 'ngay');
  la('chip Ngày: không nhảy về hôm nay', [tsCuoi(a).ky, tsCuoi(a).moc], ['ngay', '2026-11-23']);

  /* 3. Đổi khoảng Tuỳ chọn bằng ô ngày rồi đổi chip: mốc theo khoảng MỚI, không giữ mốc cũ. */
  await bamChip(a, 'tuy_chon');
  var oTu = a.tl.getElementById('bcTu'), oDen = a.tl.getElementById('bcDen');
  la('có ô ngày Tuỳ chọn', [!!oTu, !!oDen], [true, true]);
  oTu.value = '2026-10-05'; oDen.value = '2026-10-18';
  oTu.onchange(); await nghi();
  la('khoảng mới gửi máy chủ', [tsCuoi(a).ky, tsCuoi(a).tu, tsCuoi(a).den], ['tuy_chon', '2026-10-05', '2026-10-18']);
  la('địa chỉ khoảng mới', diaChi(tb), '/du-lieu-hao-hut?tu=2026-10-05&den=2026-10-18');
  await bamChip(a, 'tuan');
  la('đổi Tuỳ chọn rồi chip Tuần: mốc là ngày đầu khoảng mới', tsCuoi(a).moc, '2026-10-05');
  la('địa chỉ tuần 05/10', diaChi(tb), '/du-lieu-hao-hut?tu=2026-10-05&den=2026-10-11');

  /* 4. Rời màn, quay lại (nút ‹ trong app): kỳ và địa chỉ còn nguyên. */
  var soGoi = a.ve.ts.length;
  a.g.vgbGo('VCL'); await nghi();
  la('rời sang màn Việc cần làm: địa chỉ màn đó, không mang kỳ', [diaChi(tb).indexOf('tu=') < 0, diaChi(tb) !== '/du-lieu-hao-hut'], [true, true]);
  a.g.back(); await nghi();
  la('quay lại: hỏi lại đúng kỳ', [a.ve.ts.length > soGoi, tsCuoi(a).ky, tsCuoi(a).moc], [true, 'tuan', '2026-10-05']);
  la('quay lại: địa chỉ có kỳ', diaChi(tb), '/du-lieu-hao-hut?tu=2026-10-05&den=2026-10-11');

  /* 5. F5: nạp lại app từ địa chỉ đang có. */
  var b = napApp(tb);
  await khoiDong(b);
  la('F5 mở đúng kỳ đang xem', [tsCuoi(b).ky, tsCuoi(b).tu, tsCuoi(b).den], ['tuy_chon', '2026-10-05', '2026-10-11']);
  la('F5 giữ địa chỉ', diaChi(tb), '/du-lieu-hao-hut?tu=2026-10-05&den=2026-10-11');

  /* 6. Hết phiên: khung vẽ màn đăng nhập (reset(scrLogin)) ghi địa chỉ vào kho phiên; đăng nhập
     xong app tải lại đúng chỗ đó và mở đúng kỳ. */
  await b.g.reset(b.g.scrLogin); await nghi();
  la('màn đăng nhập đưa địa chỉ về gốc', diaChi(tb).indexOf('tu=') < 0, true);
  var dich = b.g.vgbLayDich();
  la('đăng nhập xong lấy lại đúng đích', dich, '/du-lieu-hao-hut?tu=2026-10-05&den=2026-10-11');
  var tb2 = trinhDuyet(dich);
  var c = napApp(tb2);
  await khoiDong(c);
  la('sau đăng nhập mở đúng kỳ', [tsCuoi(c).ky, tsCuoi(c).tu, tsCuoi(c).den], ['tuy_chon', '2026-10-05', '2026-10-11']);

  /* 7. Không có kỳ trên địa chỉ: tuần trước như cũ; đổi chip giữ mốc tuần trước. */
  var tb3 = trinhDuyet('/du-lieu-hao-hut');
  var d = napApp(tb3);
  await khoiDong(d);
  la('không kỳ: tuần trước', [tsCuoi(d).ky, tsCuoi(d).moc], ['tuan', '2026-12-14']);
  la('ghi kỳ tuần trước lên địa chỉ', diaChi(tb3), '/du-lieu-hao-hut?tu=2026-12-14&den=2026-12-20');

  console.log('\n' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
