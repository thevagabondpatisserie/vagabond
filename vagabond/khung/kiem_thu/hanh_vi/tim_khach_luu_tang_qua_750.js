/* v750 (Felix 08/12/2026): hai lỗi bấm trên giao diện mới.
 *
 * 1. Ô tìm khách trên màn Tính tiền: máy chủ trả đủ khách nhưng danh sách gợi ý
 *    nằm trong thẻ .card có kính mờ (backdrop-filter), nên position:fixed tính
 *    theo thẻ, bị đẩy xuống và bị overflow:hidden cắt mất. Chốt: hộp gợi ý phải
 *    là con TRỰC TIẾP của body, không nằm trong thẻ nào; máy chủ lỗi thì nói ra.
 * 2. Phiếu Thêm khách nhận quà: nút Lưu nằm ở thanh đáy (.vf) ngoài thân màn,
 *    bấm không chạy. Chốt: bấm Lưu thật sự gọi vagabond.tang_qua.luu.
 * 3. Danh sách hoá đơn: bấm trúng biểu tượng trong nút Hoá đơn mới vẫn chạy.
 *
 * Nạp NGUYÊN tệp nguồn 13-khuyen-mai.js, 34-crm-tang-qua.js, 10-bill-quay.js
 * (phần cần), dữ liệu giả. In JSON kết quả từng ca; ca Python đọc và chốt.
 *
 *   node tim_khach_luu_tang_qua_750.js
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var domGia = require('./dom_gia.js');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
async function nghi() { for (var i = 0; i < 12; i++) await Promise.resolve(); await new Promise(function (r) { setImmediate(r); }); }

/* Bản giả DOM không có hình học: cho mọi phần tử một khung cố định. */
domGia.ElementGia.prototype.getBoundingClientRect = function () {
  return { top: 180, bottom: 230, left: 150, width: 1100, height: 50, right: 1250 };
};

if (!('firstElementChild' in domGia.ElementGia.prototype)) {
  Object.defineProperty(domGia.ElementGia.prototype, 'firstElementChild', {
    get: function () { return (this.children || this.childNodes || []).filter(function (c) { return c && c.tagName; })[0] || null; }
  });
}

var KHACH = [{ name: 'KL900001', customer_name: 'Khách Giả Định', mobile_no: '0900000001', customer_group: 'Khách lẻ' }];

function boiCanh(mayChu) {
  var goi = [];
  /* MutationObserver giả: ghi lại hàm theo dõi để ca gọi khi cây DOM đổi. */
  var theoDoi = [];
  function MO(f) { this.f = f; this.tat = false; theoDoi.push(this); }
  MO.prototype.observe = function () {};
  MO.prototype.disconnect = function () { this.tat = true; };
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, setTimeout: function (f) { f(); return 1; }, clearTimeout: function () {},
    document: domGia.taiLieuGia(), innerHeight: 800,
    __goi: goi, MutationObserver: MO,
    __domDoi: function () { theoDoi.slice().forEach(function (m) { if (!m.tat) m.f([]); }); },
    __api: function (m, a) {
      goi.push({ m: m, a: a });
      var r = mayChu[m];
      if (typeof r === 'function') return r(a);
      return Promise.resolve(r || {});
    },
  };
  g.window = g;
  vm.createContext(g);
  return g;
}

async function caTimKhach(loi) {
  var g = boiCanh({
    'vagabond.cong_no.tim_khach': function () { return loi ? Promise.reject(new Error('Tài khoản của bạn chưa được cấp quyền bán hàng.')) : Promise.resolve({ khach: KHACH }); },
  });
  vm.runInContext([
    'var posDon = { mon: [], ctkm: [], combo: [], maVc: "", khach_ma: "", khach_no: null, sdt: "", ten: "", kmKq: null };',
    'var posQuay = { ma: "TCV" };',
    'function posDoc() {} function scrPosQuay() {} function go() {} function toast() {}',
    'function h(s) { return String(s == null ? "" : s); } function money(x) { return String(x); }',
    'function errMsg(e) { return (e && e.message) || String(e); }',
    'function posChipNut(a, t) { return "<button " + a + ">" + t + "</button>"; }',
    'function api(m, a) { return __api(m, a); }',
  ].join('\n'), g);
  vm.runInContext(doc('13-khuyen-mai.js'), g);
  var tl = g.document;
  /* Đúng bố cục màn thật: ô tìm và chỗ gợi ý cũ nằm TRONG thẻ .card. */
  var the = tl.createElement('div');
  the.className = 'card';
  the.innerHTML = '<input id="posTen"><div id="posTenGoi"></div><input id="posSdt">';
  tl.body.appendChild(the);
  g.posNoiTimKhach();
  var o = tl.getElementById('posTen');
  o.value = 'KL900001';
  o.dispatchEvent(domGia.suKien('input', {}, o));
  await nghi();
  var hop = tl.getElementById('posTenNoi');
  var dong = hop ? hop.querySelectorAll('[data-kchon]') : [];
  var kq = {
    co_hop: !!hop,
    hop_la_con_body: !!hop && hop.parentNode === tl.body,
    hop_trong_the: !!hop && the.contains(hop),
    so_dong: dong.length,
    chu: hop ? String(hop.innerHTML).indexOf(loi ? 'chưa được cấp quyền bán hàng' : 'Khách Giả Định') >= 0 : false,
    goi_may_chu: g.__goi.filter(function (x) { return x.m === 'vagabond.cong_no.tim_khach'; }).length,
  };
  if (!loi && dong.length) {
    dong[0].click();
    await nghi();
    kq.chon_khach = g.posDon.khach_ma;
  }
  /* Codex #687 P2: hộp đang mở, rời màn bằng nút Back (màn bị thay, ô KHÔNG
     phát blur). Hộp phải tự gỡ khi ô tìm rời khỏi trang. */
  if (!loi) {
    o.dispatchEvent(domGia.suKien('input', {}, o));
    await nghi();
    kq.co_dong_truoc_khi_roi = tl.getElementById('posTenNoi') ? tl.getElementById('posTenNoi').querySelectorAll('[data-kchon]').length : 0;
    the.remove();
    g.__domDoi();
    kq.so_hop_sau_khi_roi_man = tl.body.querySelectorAll('#posTenNoi').length;
  }
  /* Vẽ lại màn (thẻ cũ bị thay): lần gắn sau không để sót hộp gợi ý cũ. */
  the.remove();
  var the2 = tl.createElement('div');
  the2.className = 'card';
  the2.innerHTML = '<input id="posTen"><div id="posTenGoi"></div>';
  tl.body.appendChild(the2);
  g.posNoiTimKhach();
  kq.so_hop_sau_ve_lai = tl.body.querySelectorAll('#posTenNoi').length;
  return kq;
}

async function caLuuTangQua() {
  var g = boiCanh({
    'vagabond.tang_qua.luu': function () { return Promise.resolve({ ma: 'TQV-THU-9' }); },
    'vagabond.tang_qua.xem_truoc_loi_chuc': function () { return Promise.resolve({ loi_chuc: 'Chúc mừng' }); },
  });
  var tl = g.document;
  var bao = [];
  vm.runInContext([
    'var S = { stack: [1, 2] };',
    'function h(s) { return String(s == null ? "" : s); } function money(x) { return String(x); }',
    'function anhMon() { return ""; }',
    'function dmy(x) { return String(x || ""); } function busy() {} function back() { __bao.push("back"); }',
    'function toast(c) { __bao.push(c); } function errMsg(e) { return (e && e.message) || String(e); }',
    'function api(m, a) { return __api(m, a); } function go() {}',
    /* frame giả đúng bố cục thật (01-khung-app.js): thân #vgbBody và thanh đáy .vf là anh em. */
    'function frame(t, than, opt) { document.body.innerHTML = ""; var r = document.createElement("div"); r.id = "vgb";' +
    ' r.innerHTML = \'<div class="vb" id="vgbBody">\' + than + "</div>" + (opt && opt.footer ? \'<div class="vf">\' + opt.footer + "</div>" : "");' +
    ' document.body.appendChild(r); return document.getElementById("vgbBody"); }',
  ].join('\n'), Object.assign(g, { __bao: bao }));
  vm.runInContext(doc('34-crm-tang-qua.js'), g);
  /* Phiếu mới như Felix điền: đủ tên, phân loại, một món quà. Dữ liệu giả. */
  var p = { ten_khach: 'Khách Giả Định', phan_loai: 'Nhóm Kinh Doanh', mon: [{ mon: 'BANH-GIA', so_luong: 1 }],
    nhan_tai_quay: 1, ngay_giao: '2026-12-12', khung_gio: '11h - 13h', tt_tang: 'Chưa tặng', tt_lien_he: 'Chưa liên hệ' };
  var dm = { phan_loai: [], mau: [], bo_phan: [], nguoi: [], mon: [] };
  var loiVe = '';
  try { vm.runInContext('tq.dot = "DOT-GIA"; tq.form = null;', g); g.tqVe(dm, p); } catch (e) { loiVe = String(e && e.message || e); }
  var kq = { loi_ve: loiVe };
  var nut = tl.getElementById('tqLuu');
  kq.co_nut = !!nut;
  kq.nut_ngoai_than = !!nut && !tl.getElementById('vgbBody').contains(nut);
  if (nut) { nut.click(); await nghi(); }
  kq.goi_luu = g.__goi.filter(function (x) { return x.m === 'vagabond.tang_qua.luu'; }).length;
  kq.bao = bao;
  return kq;
}

(async function () {
  process.stdout.write(JSON.stringify({
    tim_khach: await caTimKhach(false),
    tim_khach_loi: await caTimKhach(true),
    luu_tang_qua: await caLuuTangQua(),
  }));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
