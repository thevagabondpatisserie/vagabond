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
var zlib = require('zlib');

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

/* Tệp zip thật dựng trong ca (như BIZ MBBank: mỗi lệnh một tờ PDF, nén deflate). */
var CRC = (function () { var t = []; for (var n = 0; n < 256; n++) { var c = n; for (var k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
function crc32(b) { var c = 0xFFFFFFFF; for (var i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xFF] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
function taoZip(ds) {
  var phan = [], muc = [], o = 0;
  ds.forEach(function (x) {
    var ten = Buffer.from(x.ten), goc = Buffer.isBuffer(x.b) ? x.b : Buffer.from(x.b), nen = x.nen === false ? goc : zlib.deflateRawSync(goc), cach = x.nen === false ? 0 : 8;
    var dh = Buffer.alloc(30); dh.writeUInt32LE(0x04034b50, 0); dh.writeUInt16LE(20, 4); dh.writeUInt16LE(cach, 8);
    dh.writeUInt32LE(crc32(goc), 14); dh.writeUInt32LE(nen.length, 18); dh.writeUInt32LE(x.gocKhai || goc.length, 22); dh.writeUInt16LE(ten.length, 26);
    var ml = Buffer.alloc(46); ml.writeUInt32LE(0x02014b50, 0); ml.writeUInt16LE(20, 4); ml.writeUInt16LE(20, 6); ml.writeUInt16LE(cach, 10);
    ml.writeUInt32LE(crc32(goc), 16); ml.writeUInt32LE(nen.length, 20); ml.writeUInt32LE(x.gocKhai || goc.length, 24); ml.writeUInt16LE(ten.length, 28); ml.writeUInt32LE(o, 42);
    phan.push(dh, ten, nen); muc.push(ml, ten); o += 30 + ten.length + nen.length;
  });
  var m = Buffer.concat(muc), e = Buffer.alloc(22);
  e.writeUInt32LE(0x06054b50, 0); e.writeUInt16LE(ds.length, 8); e.writeUInt16LE(ds.length, 10); e.writeUInt32LE(m.length, 12); e.writeUInt32LE(o, 16);
  return Buffer.concat(phan.concat([m, e]));
}
function toGia(i) { return Buffer.from('%PDF-1.4 to UNC gia ' + i + ' ' + 'x'.repeat(5000)); }
function zipGia(ten, them) {
  var ds = [{ ten: 'LC-GIA/99990001_FT2688000000001.pdf', b: toGia(1) }, { ten: 'LC-GIA/99990001_FT2688000000002.pdf', b: toGia(2) },
    { ten: 'LC-GIA/', b: '', nen: false }, { ten: 'doc-truoc.txt', b: 'khong phai to' }].concat(them || []);
  return new File([taoZip(ds)], ten, { type: 'application/zip' });
}

function loGia() {
  return { ma: 'LC-GIA-886', ban: 1, so_dong: 2, tong: 4250000, trang_thai: 'Da xuat', nhan_tt: 'Đã xuất tệp',
    ke_toan_ban: 1, gd_ban: 1, xuat_ban: 1, bgd_ban: 1, quyen: { fin: true, gd: false }, mb: null, unc_lo: {},
    dong: [
      { ho_so: 'APP-GIA-1', ten_ncc: 'Công ty Giả Một', stk4: '0001', so_tien: 1500000, ket_qua: 'Dat', nhan_kq: 'Tiền đã đi', sau_chi: 'chua', nhan_sau_chi: 'Chưa thấy tiền ra', unc: 'chua_unc', nhan_unc: 'Chưa có UNC', ly_do: [], nhac: [] },
      { ho_so: 'APP-GIA-2', ten_ncc: 'Công ty Giả Hai', stk4: '0002', so_tien: 2750000, ket_qua: 'Dat', nhan_kq: 'Tiền đã đi', sau_chi: 'chua', nhan_sau_chi: 'Chưa thấy tiền ra', unc: 'chua_unc', nhan_unc: 'Chưa có UNC', ly_do: [], nhac: [] },
    ] };
}

function napApp(tep, traMayChu, tuyChon) {
  tuyChon = tuyChon || {};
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
      el.click = function () { el.files = tep ? [].concat(tep) : []; if (el.onchange) el.onchange(); };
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
    File: File, Blob: Blob, Response: Response, DecompressionStream: tuyChon.khongGiaiNen ? undefined : DecompressionStream,
    TextDecoder: TextDecoder, DataView: DataView, Uint8Array: Uint8Array,
    fetch: async function (url, o) {
      var f = o && o.body && o.body._d && o.body._d.file;
      var byte = f && f.arrayBuffer ? Buffer.from(await f.arrayBuffer()) : null;
      tai.push({ url: url, tep: f ? f.name : null, byte: byte });
      if (tuyChon.tran && f && f.size > tuyChon.tran) return { ok: false, status: 413, json: async function () { throw new Error('html'); } };
      var ma = 'FILE-GIA-' + tai.length;
      return { ok: true, status: 200, json: async function () { return { message: { name: ma, file_name: f ? f.name : '', file_url: '/private/files/' + ma } }; } };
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
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast() {}', 'function sheet() {}', 'function dSkin() {}', 'function vgbCss() {}', 'function busy() {}',
    'function errMsg(e) { return (e && e.message) || ""; }',
    'async function scrHome() { frame(APPNAME, "<div>trang chu</div>"); }',
    layHam(NEN, 'money'), 'function csrfTok() { return "gia"; }', 'function refreshCsrf() { return Promise.resolve(false); }',
    layHam(QUAY, 'locHang'), layHam(QUAY, 'locTim'),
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
  console.log('v886, v889 hành vi: Đính UNC cả lô nhận tệp zip của BIZ MBBank');
  var daDinh = function (ts) {
    var lo = loGia(); lo.unc_lo = { ten: 'unc-lo.zip', url: '/private/files/unc-lo.zip', luc: '2026-12-17 09:30:00' };
    return { lo: lo, nap: { co_bang: false, thanh_cong: 0, so_dong: 2, loi: [], unc_moi: 2, unc_bo: [], khong_doc: 0, so_to: 2, chua_ref: 0 } };
  };

  /* 1. Đúng tệp anh chụp: zip 12 MB. v886 gửi nguyên zip thì máy chủ trả 413 (trần
     tải lên của site); v889 giải nén trên máy, gửi từng tờ PDF, máy chủ gộp lại. */
  var zip1 = zipGia('UNC_LC-GIA-886.zip', [{ ten: 'rac.bin', b: Buffer.alloc(12 * MB), nen: false }]);
  var a = napApp(zip1, { 'vagabond.lo_chi.dinh_unc_lo': daDinh }, { tran: 10 * MB });
  a.g.lcVeLo(loGia()); await nghi();
  var nut = a.tl.getElementById('lcUncLo');
  la('màn có nút Đính UNC cả lô', !!nut, true);
  await nut.onclick(); await nghi();
  la('ô chọn tệp nhận zip', /\.zip/.test(a.oChon[0] && a.oChon[0].accept), true);
  la('zip 12 MB: chỉ gửi từng tờ PDF, không gửi nguyên zip', a.tai.map(function (x) { return x.tep; }),
    ['99990001_FT2688000000001.pdf', '99990001_FT2688000000002.pdf']);
  la('tờ giải nén đúng từng byte', a.tai.map(function (x) { return x.byte.equals(toGia(x.tep.indexOf('01.pdf') > 0 ? 1 : 2)); }), [true, true]);
  la('gọi đính UNC cả lô đúng lô, đủ tờ, kèm tên zip', a.goi.map(function (x) { return [x.m, x.ts.ma, JSON.parse(x.ts.tep || '[]').map(function (t) { return t.ma; }), x.ts.zip_ten]; }),
    [['vagabond.lo_chi.dinh_unc_lo', 'LC-GIA-886', ['FILE-GIA-1', 'FILE-GIA-2'], 'UNC_LC-GIA-886.zip']]);
  la('hộp báo số tờ vừa đính', /Đính mới 2 tờ UNC/.test(hop(a)), true);
  la('màn vẽ lại có tệp zip đã đính', !!(a.tl.getElementById('lcUncLo') && /Đính thêm UNC cả lô/.test(a.tl.getElementById('lcUncLo').textContent)), true);

  /* 2. Lô chưa có bảng kết quả: máy chủ báo chưa đính, màn chỉ cách tải bảng. */
  var b = napApp(zipGia('unc.zip'), { 'vagabond.lo_chi.dinh_unc_lo': function () {
    return { lo: loGia(), nap: { co_bang: false, thanh_cong: 0, so_dong: 2, loi: [], unc_moi: 0, unc_bo: [], khong_doc: 0, so_to: 2, chua_ref: 1 } }; } });
  b.g.lcVeLo(loGia()); await nghi();
  await b.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('chưa có bảng: báo đã lưu zip và chỉ nút Tải kết quả từ MB', /Đã lưu tệp zip \(2 tờ UNC\)[\s\S]*Tải kết quả từ MB/.test(hop(b)), true);
  la('chưa có bảng: không nói đã đính tờ', /Đính mới/.test(hop(b)), false);

  /* v889: tờ không giải nén được, zip trống, trình duyệt cũ, tờ vẫn quá trần. */
  var e1 = napApp(new File([Buffer.from('khong phai zip')], 'hong.zip'), {});
  e1.g.lcVeLo(loGia()); await nghi(); await e1.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('zip hỏng: báo, không gửi gì', [e1.tai.length, e1.goi.length, /không phải tệp zip/.test(e1.tl.body.textContent)], [0, 0, true]);
  var e2 = napApp(new File([taoZip([{ ten: 'ghi-chu.txt', b: 'x' }])], 'trong.zip'), {});
  e2.g.lcVeLo(loGia()); await nghi(); await e2.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('zip không có tờ PDF: báo, không gửi gì', [e2.tai.length, e2.goi.length, /không có tờ PDF/.test(e2.tl.body.textContent)], [0, 0, true]);
  var e3 = napApp(zipGia('unc.zip'), {}, { khongGiaiNen: true });
  e3.g.lcVeLo(loGia()); await nghi(); await e3.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('trình duyệt không giải nén được: báo cập nhật, không gửi gì', [e3.tai.length, e3.goi.length, /Cập nhật trình duyệt/.test(e3.tl.body.textContent)], [0, 0, true]);
  var e4 = napApp(zipGia('unc.zip'), {}, { tran: 1000 });
  e4.g.lcVeLo(loGia()); await nghi(); await e4.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('tờ vẫn quá trần máy chủ: báo đúng tờ, không gọi đính', [e4.goi.length, /tờ 99990001_FT2688000000001\.pdf nặng quá mức máy chủ nhận/.test(e4.tl.body.textContent)], [0, true]);

  /* Codex #847: tờ hỏng một byte mà vẫn giải được (kiểu lưu thẳng và kiểu nén) thì chặn, không gửi. */
  for (var kieu of [false, true]) {
    var zb = taoZip([{ ten: '99990001_FT2688000000001.pdf', b: toGia(1), nen: kieu }]);
    if (kieu) { zb = taoZip([{ ten: '99990001_FT2688000000001.pdf', b: toGia(1), nen: true }]); var o = zb.readUInt32LE(zb.length - 6); var dauCrc = o + 16; zb.writeUInt32LE((zb.readUInt32LE(dauCrc) ^ 1) >>> 0, dauCrc); }
    else zb[30 + '99990001_FT2688000000001.pdf'.length + 20] ^= 1;
    var e5 = napApp(new File([zb], 'hong-byte.zip'), {});
    e5.g.lcVeLo(loGia()); await nghi(); await e5.tl.getElementById('lcUncLo').onclick(); await nghi();
    la('tờ hỏng (' + (kieu ? 'nén, lệch CRC' : 'lưu thẳng, lệch một byte') + '): báo, không gửi gì', [e5.tai.length, e5.goi.length, /bị hỏng/.test(e5.tl.body.textContent)], [0, 0, true]);
  }

  /* Codex #847: zip nhỏ bung ra rất lớn. Chặn theo số khai trong mục lục trước khi
     giải, cộng dồn qua mọi zip của lượt, và cắt luồng giải khi dữ liệu thật vượt số khai. */
  function toLon(i, mb) { var b = Buffer.alloc(mb * MB); b.write('%PDF-1.4 to ' + i); return b; }
  var muoiHai = []; for (var q = 0; q < 12; q++) muoiHai.push({ ten: 'to' + q + '.pdf', b: toLon(q, 8) });
  var g1 = napApp(new File([taoZip(muoiHai)], 'bom.zip'), {});
  g1.g.lcVeLo(loGia()); await nghi(); await g1.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('12 tờ 8 MB (96 MB giải nén): báo quá 80 MB, không gửi gì', [g1.tai.length, g1.goi.length, /quá 80 MB/.test(g1.tl.body.textContent)], [0, 0, true]);
  var g2 = napApp(new File([taoZip([{ ten: 'to.pdf', b: toLon(1, 9) }])], 'to9.zip'), {});
  g2.g.lcVeLo(loGia()); await nghi(); await g2.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('tờ 9 MB: báo quá 8 MB, không gửi gì', [g2.tai.length, g2.goi.length, /nặng quá 8 MB/.test(g2.tl.body.textContent)], [0, 0, true]);
  var g3 = napApp(new File([taoZip([{ ten: 'to.pdf', b: toLon(1, 6), gocKhai: 5000 }])], 'khai-sai.zip'), {});
  g3.g.lcVeLo(loGia()); await nghi(); await g3.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('mục lục khai 5 KB mà bung 6 MB: dừng giải, báo hỏng, không gửi gì', [g3.tai.length, g3.goi.length, /bị hỏng/.test(g3.tl.body.textContent)], [0, 0, true]);
  var nua = function (t) { var ds = []; for (var q = 0; q < 6; q++) ds.push({ ten: t + q + '.pdf', b: toLon(q, 8) }); return new File([taoZip(ds)], t + '.zip'); };
  var g4 = napApp([nua('a'), nua('b')], {});
  g4.g.lcVeLo(loGia()); await nghi(); await g4.tl.getElementById('lcMb').onclick(); await nghi();
  la('Tải kết quả từ MB hai zip 48 MB: cộng dồn quá 80 MB, không gọi đọc', [g4.goi.length, /quá 80 MB/.test(g4.tl.body.textContent)], [0, true]);

  /* Codex #847: mục thư mục không tính vào trần 200 tệp (như máy chủ). */
  var haiTram = [{ ten: 'LC-GIA/', b: '', nen: false }]; for (var q = 0; q < 200; q++) haiTram.push({ ten: 'LC-GIA/to' + q + '.pdf', b: toGia(q) });
  var h1 = napApp(new File([taoZip(haiTram)], '200to.zip'), { 'vagabond.lo_chi.dinh_unc_lo': daDinh });
  h1.g.lcVeLo(loGia()); await nghi(); await h1.tl.getElementById('lcUncLo').onclick(); await nghi(); await nghi();
  la('200 tờ trong một thư mục: nhận đủ 200 tờ', [h1.tai.length, h1.goi.length], [200, 1]);
  haiTram.push({ ten: 'LC-GIA/to200.pdf', b: toGia(200) });
  var h2 = napApp(new File([taoZip(haiTram)], '201to.zip'), {});
  h2.g.lcVeLo(loGia()); await nghi(); await h2.tl.getElementById('lcUncLo').onclick(); await nghi();
  la('201 tờ: báo hơn 200 tệp, không gửi gì', [h2.tai.length, h2.goi.length, /hơn 200 tệp/.test(h2.tl.body.textContent)], [0, 0, true]);

  /* v889: nút Tải kết quả từ MB chọn bảng (PDF) và zip: bảng đi đường cũ, zip gửi từng tờ. */
  var m = napApp([new File([toGia(9)], 'Ket qua giao dich.pdf', { type: 'application/pdf' }), zipGia('unc.zip', [{ ten: 'rac.bin', b: Buffer.alloc(12 * MB), nen: false }])],
    { 'vagabond.ho_so_bo_sung.nen_tep': function (ts) { return { ma: ts.tep, ten: 'Ket qua giao dich.pdf', url: '/x' }; },
      'vagabond.lo_chi.nap_ket_qua_mb': function () { return { lo: loGia(), nap: { co_bang: true, thanh_cong: 2, so_dong: 2, loi: [], unc_moi: 2, unc_bo: [], khong_doc: 0 } }; } },
    { tran: 10 * MB });
  m.g.lcVeLo(loGia()); await nghi();
  await m.tl.getElementById('lcMb').onclick(); await nghi();
  la('Tải kết quả từ MB: gửi bảng và từng tờ, không gửi nguyên zip', m.tai.map(function (x) { return x.tep; }),
    ['Ket qua giao dich.pdf', '99990001_FT2688000000001.pdf', '99990001_FT2688000000002.pdf']);
  la('Tải kết quả từ MB: gọi đọc với đủ 3 tệp', m.goi.filter(function (x) { return x.m === 'vagabond.lo_chi.nap_ket_qua_mb'; }).map(function (x) { return JSON.parse(x.ts.tep).length; }), [3]);

  /* v1180: kết quả có tệp tải nhầm thì hộp thoại cảnh báo, không báo "Đã đọc" như thường. */
  for (var ca of [[{ bo_tep: ['Tệp nham.pdf là bảng kết quả của lô khác (LC-GIA-2).'], thanh_cong: 2 }, /Có tệp tải nhầm/, /nham\.pdf[\s\S]*Máy đã bỏ tệp này/],
    [{ bo_tep: [], thanh_cong: 0 }, /Chưa lệnh nào thành công/, /0\/2 lệnh/], [{ thanh_cong: 2 }, /Đã đọc kết quả MB/, /2\/2 lệnh/]]) {
    var w = napApp([new File([toGia(9)], 'kq.pdf', { type: 'application/pdf' })],
      { 'vagabond.ho_so_bo_sung.nen_tep': function (ts) { return { ma: ts.tep, ten: 'kq.pdf', url: '/x' }; },
        'vagabond.lo_chi.nap_ket_qua_mb': function () { return { lo: loGia(), nap: Object.assign({ co_bang: true, so_dong: 2, loi: [], unc_moi: 0, unc_bo: [], khong_doc: 0 }, ca[0]) }; } }, { tran: 10 * MB });
    w.g.lcVeLo(loGia()); await nghi(); await w.tl.getElementById('lcMb').onclick(); await nghi();
    var chu = w.tl.body.textContent;
    la('tải nhầm: ' + ca[1], [ca[1].test(chu), ca[2].test(chu), /Có tệp tải nhầm/.test(chu)], [true, true, !!(ca[0].bo_tep || []).length]);
  }

  /* v1181: thả tệp ở danh sách lô: gửi mọi tờ, không hỏi lô nào, báo từng lô; lỗi thì không vẽ lại. */
  var dsLo = { 'vagabond.lo_chi.ds': function () { return { rows: [], nhan: {}, quyen: { fin: true } }; } };
  var th = napApp(zipGia('unc.zip'), Object.assign({ 'vagabond.lo_chi.nap_tep_mb': function () { return { khong_doc: 0, bo: ['1 tờ UNC chưa đính.'],
    lo: [{ ma: 'LC-A', ok: 1, cau: 'LC-A: 2/2 lệnh thành công', loi: [] }, { ma: 'LC-B', ok: 0, cau: 'LC-B: Lô LC-B đã huỷ.', loi: [] }] }; } }, dsLo));
  await th.g.scrLoChi(); await nghi(); await th.tl.getElementById('lcTha').onclick(); await nghi();
  var gt = th.goi.filter(function (x) { return x.m === 'vagabond.lo_chi.nap_tep_mb'; });
  la('thả ở danh sách: gửi đủ tờ, không gửi mã lô', [gt.length, gt[0] && JSON.parse(gt[0].ts.tep).length, gt[0] && Object.keys(gt[0].ts)], [1, 2, ['tep']]);
  la('thả ở danh sách: báo từng lô và tệp chưa xếp', [/✓ LC-A: 2\/2/, /✕ LC-B: Lô LC-B đã huỷ/, /✕ 1 tờ UNC chưa đính/, /Có tệp cần xem lại/].map(function (r) { return r.test(th.tl.body.textContent); }), [true, true, true, true]);
  var kt = napApp(zipGia('unc.zip'), { 'vagabond.lo_chi.ds': function () { return { rows: [], nhan: {}, quyen: { lap: true } }; } });
  await kt.g.scrLoChi(); await nghi();
  la('Thu mua không có nút thả tệp', !!kt.tl.getElementById('lcTha'), false);
  /* Codex #1182: năm lô, mỗi lô năm lỗi: mười dòng hiện sẵn, đủ phần còn lại trong phần gập. */
  var nhieu = [1, 2, 3, 4, 5].map(function (i) { return { ma: 'LC-' + i, ok: 1, cau: 'LC-' + i + ': xong', loi: [1, 2, 3, 4, 5].map(function (j) { return 'loi-' + i + '-' + j; }) }; });
  var tn = napApp(zipGia('unc.zip'), Object.assign({ 'vagabond.lo_chi.nap_tep_mb': function () { return { khong_doc: 0, bo: ['tep-la'], lo: nhieu }; } }, dsLo)), hop0 = '';
  await tn.g.scrLoChi(); await nghi();
  var khungCu = tn.g.hopKhung; tn.g.hopKhung = function (a, b, c) { hop0 = b; return khungCu(a, b, c); };
  await tn.tl.getElementById('lcTha').onclick(); await nghi();
  var gap0 = hop0.indexOf('data-lcbaodu');
  la('thả nhiều lô nhiều lỗi: 10 dòng hiện, 21 dòng gập, không mất dòng nào',
    [hop0.slice(0, gap0).split('\n').length, /Xem 21 dòng còn lại/.test(hop0), hop0.indexOf('tep-la') < gap0, hop0.indexOf('LC-5: loi-5-5') > gap0], [10, true, true, true]);
  var the = th.g.lcTheMb(null, { fin: true }, [{ ref4: '0001', ngay: '2026-01-02', tien: 5000, so_lenh: 2, ro: 1, tk: 'MB ···0101', unc: 1 }]);
  la('thẻ từng lần chuyển', [/UNC 1\/2/.test(the), /02\/01\/2026 · MB ···0101 · tham chiếu ···0001/.test(the)], [true, true]);
  var nam = [1, 2, 3, 4, 5].map(function (i) { return { ref4: '000' + i, ngay: '2026-01-0' + i, tien: 5000, so_lenh: 1, ro: 1, tk: '', unc: 1 }; });
  the = th.g.lcTheMb(null, { fin: true }, nam); var gapLan = the.indexOf('data-lclancu');
  la('năm lần chuyển: ba lần mới trên nút, hai lần cũ gập dưới nút', [the.indexOf('···0003') < the.indexOf('id="lcMb"'), the.indexOf('···0001') > gapLan, the.indexOf('···0002') > gapLan, gapLan > the.indexOf('id="lcMb"'), /Xem 2 lần chuyển trước/.test(the)], [true, true, true, true, true]);

  /* Codex #1176 (quy tắc 17): 30 lần đính vẫn một dòng đếm, nằm dưới nút, tệp nào cũng mở được. */
  var tc = napApp(null, {}), l30 = loGia(), cu30 = [];
  for (var q3 = 0; q3 < 30; q3++) cu30.push({ ten: 'dot-' + q3 + '.zip', url: '/private/files/dot-' + q3 + '.zip' });
  l30.unc_lo = { ten: 'moi.zip', url: '/x', luc: '2026-12-29 09:00:00', cu: cu30 };
  tc.g.lcVeLo(l30); await nghi();
  var h30 = tc.tl.getElementById('vgbBody').innerHTML, dt = h30.indexOf('data-lctepcu2'), cuoiDt = h30.indexOf('</details>', dt);
  la('30 tệp đính trước: một dòng đếm, dưới nút, mọi tệp nằm trong phần gập',
    [/Xem 30 tệp đính trước/.test(h30), dt > h30.indexOf('id="lcUncLo"'), h30.indexOf('dot-0.zip') > dt, h30.lastIndexOf('dot-29.zip') < cuoiDt], [true, true, true, true]);
  la('chưa có tệp cũ: không vẽ', tc.g.lcTepCu([]) + tc.g.lcTepCu(null), '');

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
