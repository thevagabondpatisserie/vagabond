/* v886: nút "Đính UNC cả lô" của màn Lô chi nhận tệp zip UNC của BIZ MBBank, chạy THẬT.
 *
 * Anh Việt 17/12/2026: chọn tệp zip tải từ BIZ MBBank thì màn báo "Tệp nặng quá
 * 12 MB". Codex #843 P1: bản đầu chỉ cắt hai hàm và dò chuỗi; bản này nạp
 * TOÀN BỘ 01-khung-app.js và 19-ho-so-tt.js (lcVeLo, lcGoi, huUpTep, nút
 * lcUncLo thật), hopKhung, baoTin (07-hop-thoai.js), money, csrfTok (00-nen.js),
 * locHang (09-tinh-tien-quay.js). Chỉ thay: api và fetch (máy chủ giả), ô chọn
 * tệp (document.createElement('input') trả tệp của ca khi click).
 *
 * Mỗi ca bấm đúng chuỗi của kế toán: vẽ lô, bấm Đính UNC cả lô, chọn tệp; rồi đọc
 * tệp đã tải lên, lời gọi máy chủ và hộp báo. Dữ liệu giả.
 *
 *   node vagabond/khung/kiem_thu/hanh_vi/unc_lo_zip_886.js
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var KHUNG = doc('01-khung-app.js'), HS = process.env.NGUON_HO_SO_TT ? fs.readFileSync(process.env.NGUON_HO_SO_TT, 'utf8') : doc('19-ho-so-tt.js');
var NEN = doc('00-nen.js'), HOP = doc('07-hop-thoai.js'), QUAY = doc('09-tinh-tien-quay.js');
function layHam(src, ten) {
  var dau = src.indexOf('\nfunction ' + ten + '(');
  if (dau < 0) dau = src.indexOf('\nasync function ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  dau += 1;
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}

var dat = 0, hong = 0;
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); }
  else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}
async function nghi() { for (var i = 0; i < 40; i++) await new Promise(function (r) { setImmediate(r); }); }
var MB = 1048576;

function loGia() {
  return { ma: 'LC-GIA-886', ban: 1, so_dong: 2, tong: 4250000, trang_thai: 'Da xuat', nhan_tt: 'Đã xuất tệp',
    ke_toan_ban: 1, gd_ban: 1, xuat_ban: 1, bgd_ban: 1, quyen: { fin: true, gd: false }, mb: null, unc_lo: {},
    dong: [
      { ho_so: 'APP-GIA-1', ten_ncc: 'Công ty Giả Một', stk4: '0001', so_tien: 1500000, ket_qua: 'Dat', nhan_kq: 'Tiền đã đi', sau_chi: 'chua', nhan_sau_chi: 'Chưa thấy tiền ra', unc: 'chua_unc', nhan_unc: 'Chưa có UNC', ly_do: [], nhac: [] },
      { ho_so: 'APP-GIA-2', ten_ncc: 'Công ty Giả Hai', stk4: '0002', so_tien: 2750000, ket_qua: 'Dat', nhan_kq: 'Tiền đã đi', sau_chi: 'chua', nhan_sau_chi: 'Chưa thấy tiền ra', unc: 'chua_unc', nhan_unc: 'Chưa có UNC', ly_do: [], nhac: [] },
    ] };
}

function napApp(tep, traMayChu) {
  var tl = dg.taiLieuGia();
  tl.head = new dg.ElementGia('head');
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var taoGoc = tl.createElement;
  var oChon = [];
  /* Ô chọn tệp: click thì trả tệp của ca như người dùng chọn. */
  tl.createElement = function (t) {
    var el = taoGoc(t);
    if (String(t).toLowerCase() === 'input') {
      oChon.push(el);
      el.click = function () { el.files = tep ? [tep] : []; if (el.onchange) el.onchange(); };
    }
    return el;
  };
  var goi = [], tai = [];
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date,
    URL: URL, URLSearchParams: URLSearchParams, encodeURIComponent: encodeURIComponent,
    document: tl, location: { hostname: 'app.vi-du.test', pathname: '/bep', search: '', hash: '', href: 'https://app.vi-du.test/bep' },
    APPNAME: 'Vagabond', history: { state: null, pushState: function () {}, replaceState: function () {}, back: function () {} },
    sessionStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    frappe: { session: { user: 'kt@vi-du.test' }, csrf_token: 'gia' },
    requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f) { f(); return 0; }, clearTimeout: function () {},
    FormData: function () { var d = {}; this.append = function (k, v) { d[k] = v; }; this._d = d; },
    fetch: async function (url, o) {
      tai.push({ url: url, tep: o && o.body && o.body._d && o.body._d.file ? o.body._d.file.name : null });
      return { ok: true, status: 200, json: async function () { return { message: { name: 'FILE-GIA-1', file_name: tep.name, file_url: '/private/files/' + tep.name } }; } };
    },
    api: async function (m, ts) {
      goi.push({ m: m, ts: JSON.parse(JSON.stringify(ts || {})) });
      await new Promise(function (r) { setImmediate(r); });
      if (traMayChu && traMayChu[m]) return traMayChu[m](ts);
      throw new Error('máy chủ giả không có ' + m);
    },
  };
  g.window = g;
  g.addEventListener = function () {};
  vm.createContext(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast() {}', 'function sheet() {}', 'function dSkin() {}', 'function vgbCss() {}', 'function busy() {}',
    'function errMsg(e) { return (e && e.message) || ""; }',
    'async function scrHome() { frame(APPNAME, "<div>trang chu</div>"); }',
    layHam(NEN, 'money'), 'function csrfTok() { return "gia"; }', 'function refreshCsrf() { return Promise.resolve(false); }',
    layHam(QUAY, 'locHang'),
    layHam(HOP, 'hopKhung'), layHam(HOP, 'baoTin'),
  ].join('\n;\n'), g);
  vm.runInContext(KHUNG, g, { filename: '01-khung-app.js' });
  vm.runInContext(HS, g, { filename: '19-ho-so-tt.js' });
  return { g: g, tl: tl, goi: goi, tai: tai, oChon: oChon };
}
function hop(a) {
  var t = '';
  a.tl.querySelectorAll('div').forEach(function (d) { var x = d.textContent || ''; if (x.length > t.length && /Tệp quá nặng|Đã đính|Đính mới|Đã lưu tệp zip/.test(x)) t = x; });
  return t;
}

(async function () {
  console.log('v886 hành vi: Đính UNC cả lô nhận tệp zip của BIZ MBBank');
  var daDinh = function (ts) {
    var lo = loGia(); lo.unc_lo = { ten: 'unc-lo.zip', url: '/private/files/unc-lo.zip', luc: '2026-12-17 09:30:00' };
    return { lo: lo, nap: { co_bang: false, thanh_cong: 0, so_dong: 2, loi: [], unc_moi: 2, unc_bo: [], khong_doc: 0, so_to: 2, chua_ref: 0 } };
  };

  /* 1. Đúng tệp anh chụp: zip 13 MB. Trước v886 bị chặn 12 MB, không tải lên. */
  var a = napApp({ name: 'UNC_LC-GIA-886.zip', size: 13 * MB, type: 'application/zip' }, { 'vagabond.lo_chi.dinh_unc_lo': daDinh });
  a.g.lcVeLo(loGia()); await nghi();
  var nut = a.tl.getElementById('lcUncLo');
  la('màn có nút Đính UNC cả lô', !!nut, true);
  await nut.onclick(); await nghi();
  la('ô chọn tệp nhận zip', /\.zip/.test(a.oChon[0] && a.oChon[0].accept), true);
  la('zip 13 MB được tải lên', a.tai.map(function (x) { return x.tep; }), ['UNC_LC-GIA-886.zip']);
  la('gọi đính UNC cả lô đúng lô, đúng tệp', a.goi.map(function (x) { return [x.m, x.ts.ma, JSON.parse(x.ts.tep || '[]').map(function (t) { return t.ma; })]; }),
    [['vagabond.lo_chi.dinh_unc_lo', 'LC-GIA-886', ['FILE-GIA-1']]]);
  la('hộp báo số tờ vừa đính', /Đính mới 2 tờ UNC/.test(hop(a)), true);
  la('màn vẽ lại có tệp zip đã đính', !!(a.tl.getElementById('lcUncLo') && /Đính lại UNC cả lô/.test(a.tl.getElementById('lcUncLo').textContent)), true);

  /* 2. Lô chưa có bảng kết quả: máy chủ báo chưa đính, màn chỉ cách tải bảng. */
  var b = napApp({ name: 'unc.zip', size: 2 * MB }, { 'vagabond.lo_chi.dinh_unc_lo': function () {
    return { lo: loGia(), nap: { co_bang: false, thanh_cong: 0, so_dong: 2, loi: [], unc_moi: 0, unc_bo: [], khong_doc: 0, so_to: 2, chua_ref: 1 } }; } });
  b.g.lcVeLo(loGia()); await nghi();
  await b.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('chưa có bảng: báo đã lưu zip và chỉ nút Tải kết quả từ MB', /Đã lưu tệp zip \(2 tờ UNC\)[\s\S]*Tải kết quả từ MB/.test(hop(b)), true);
  la('chưa có bảng: không nói đã đính tờ', /Đính mới/.test(hop(b)), false);

  /* 3. Zip quá 30 MB: chặn trên màn, không tải lên. */
  var c = napApp({ name: 'unc.zip', size: 31 * MB }, {});
  c.g.lcVeLo(loGia()); await nghi();
  await c.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('zip 31 MB không tải lên', [c.tai.length, c.goi.length], [0, 0]);
  la('zip 31 MB báo quá 30 MB', /quá 30 MB/.test(hop(c)), true);

  /* 4. PDF 13 MB vẫn chặn 12 MB, câu chỉ sang zip. */
  var d = napApp({ name: 'unc.pdf', size: 13 * MB }, {});
  d.g.lcVeLo(loGia()); await nghi();
  await d.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('pdf 13 MB không tải lên', [d.tai.length, d.goi.length], [0, 0]);
  la('pdf 13 MB báo 12 MB và chỉ sang zip', /12 MB[\s\S]*zip/.test(hop(d)), true);

  console.log('\n' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})().catch(function (e) { console.log('  HONG  nổ: ' + (e && e.stack || e)); process.exit(1); });
