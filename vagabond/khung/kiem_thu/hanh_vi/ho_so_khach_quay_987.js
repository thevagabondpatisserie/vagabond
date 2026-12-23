/* v987 (quầy TCV 23/12/2026): nhập số khách mới ở màn Tính tiền thì màn phải nói
 * rõ số đang ra sao, không im lặng. Nạp NGUYÊN 13-khuyen-mai.js, pbSoMoi thật của
 * 10-bill-quay.js, gõ đúng chuỗi thao tác của thu ngân. Dữ liệu giả.
 * In JSON, ca Python (thu_ho_so_khach_quay_987.py) đọc và chốt. */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var domGia = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
async function nghi() { for (var i = 0; i < 12; i++) await Promise.resolve(); await new Promise(function (r) { setImmediate(r); }); }
domGia.ElementGia.prototype.getBoundingClientRect = function () {
  return { top: 180, bottom: 230, left: 15, width: 360, height: 50, right: 375 };
};
if (!('firstElementChild' in domGia.ElementGia.prototype)) {
  Object.defineProperty(domGia.ElementGia.prototype, 'firstElementChild', {
    get: function () { return (this.children || this.childNodes || []).filter(function (c) { return c && c.tagName; })[0] || null; }
  });
}
function khoi(tra, cheDo) {
  var g = { console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, setTimeout: function (f) { f(); return 1; }, clearTimeout: function () {},
    document: domGia.taiLieuGia(), innerHeight: 800, __goi: [], __ve: 0,
    __api: function (m, a) { g.__goi.push(a); return tra(a); } };
  g.window = g;
  vm.createContext(g);
  vm.runInContext([
    'var posDon = { mon: [], ctkm: [], combo: [], che_do: ' + JSON.stringify(cheDo || 'Tại chỗ') + ', khach_ma: "", khach_no: null, sdt: "", ten: "", kmKq: null };',
    'var posQuay = { ma: "TCV" };',
    'function posDoc() { var a = document.getElementById("posSdt"), b = document.getElementById("posTen"); if (a) posDon.sdt = a.value; if (b) posDon.ten = b.value; }',
    'function scrPosQuay() {} function go() { __ve++; } function toast() {}',
    'function h(s) { return String(s == null ? "" : s).replace(/</g, "&lt;"); } function money(x) { return String(x); }',
    'function errMsg(e) { return (e && e.message) || String(e); }',
    'function posChipNut(a, t) { return "<button " + a + ">" + t + "</button>"; }',
    'function api(m, a) { return __api(m, a); }',
    doc('10-bill-quay.js').match(/function pbSoMoi\(q\) \{[\s\S]*?\n\}/)[0],
  ].join('\n'), g);
  vm.runInContext(doc('13-khuyen-mai.js'), g);
  var tl = g.document, the = tl.createElement('div');
  the.innerHTML = '<input id="posTen"><div id="posTenGoi"></div><input id="posSdt"><div id="posSdtBao"></div>';
  tl.body.appendChild(the);
  g.posNoiTimKhach();
  return g;
}
function chu(g) { return String(g.document.getElementById('posSdtBao').innerHTML).replace(/<[^>]*>/g, ''); }
async function go_so(g, so) {
  var o = g.document.getElementById('posSdt');
  o.value = so;
  o.dispatchEvent(domGia.suKien('input', {}, o));
  o.dispatchEvent(domGia.suKien('change', {}, o));
  await nghi();
}
function ds(a) { return function () { return Promise.resolve({ khach: a }); }; }
var A = { name: 'KL1', customer_name: 'Khách Giả A', mobile_no: '0901234567' };
var B = { name: 'KL2', customer_name: 'Khách Giả B', mobile_no: '+84 901 234 567' };
var C = { name: 'KS1', customer_name: 'Công ty Giả C', mobile_no: '' };

(async function () {
  var ra = {}, g;
  g = khoi(ds([])); await go_so(g, '0901 234 567'); ra.moi = chu(g);
  ra.ve_lai_con = String(g.posSdtBaoHtml()).indexOf('Số mới') >= 0;
  /* Sửa số thì câu cũ mất ngay, chưa cần rời ô. */
  var o = g.document.getElementById('posSdt');
  o.value = '0901 234 56'; o.dispatchEvent(domGia.suKien('input', {}, o));
  ra.dang_sua = chu(g);
  /* Mở hoá đơn mới: không còn câu của khách trước. */
  await go_so(g, '0901234567');
  vm.runInContext('posDon = { che_do: "Tại chỗ", sdt: "", ten: "", khach_ma: "" };', g);
  ra.hoa_don_moi = g.posSdtBaoHtml();
  g = khoi(ds([A, B])); await go_so(g, '0901234567'); ra.nhieu = [chu(g), g.posDon.khach_ma];
  g = khoi(ds([C])); await go_so(g, '0901234567'); ra.khac = [chu(g), g.posDon.khach_ma];
  g = khoi(ds([])); await go_so(g, '0951234567'); ra.sai = [chu(g), g.__goi.length];
  await go_so(g, ''); ra.xoa_trang = chu(g);
  g = khoi(function () { return Promise.reject(new Error('mất mạng')); }); await go_so(g, '0901234567'); ra.loi = chu(g);
  g = khoi(ds([A])); await go_so(g, '0901234567'); ra.mot = [chu(g), g.posDon.khach_ma, g.__ve];
  g = khoi(ds([]), 'GrabFood'); await go_so(g, '0901234567'); ra.app = chu(g);
  /* Câu trả lời của số cũ về sau khi đã sửa sang số khác. */
  var treo = [];
  g = khoi(function () { return new Promise(function (r) { treo.push(r); }); });
  await go_so(g, '0901234567'); await go_so(g, '0912345678');
  treo[1]({ khach: [] }); await nghi();
  treo[0]({ khach: [A, B] }); await nghi();
  ra.tra_loi_muon = [chu(g), g.posDon.khach_ma];
  /* Gõ số vào ô tìm tên rồi bấm nút chuyển. */
  async function tim(g2, q) {
    var t = g2.document.getElementById('posTen');
    t.value = q; t.dispatchEvent(domGia.suKien('input', {}, t)); await nghi();
    return g2.document.getElementById('posDungSo');
  }
  g = khoi(ds([]));
  var nut = await tim(g, '0901 234 567');
  ra.co_nut = !!nut;
  if (nut) { nut.click(); await nghi(); }
  ra.sau_bam = [g.document.getElementById('posTen').value, g.document.getElementById('posSdt').value, g.posDon.sdt, g.posDon.ten, chu(g)];
  ra.ten_thuong_khong_nut = !(await tim(khoi(ds([])), 'Lan Anh'));
  ra.app_khong_nut = !(await tim(khoi(ds([]), 'GrabFood'), '0901234567'));
  /* Codex #967: đang gắn khách A, đã xác nhận trừ điểm của A, rồi gõ số khách mới
     vào ô tìm tên và bấm nút: phải gỡ A cùng hạng, khuyến mãi, vé điểm. */
  g = khoi(ds([]));
  vm.runInContext('Object.assign(posDon, { khach_ma: "KL1", khach_hang: "VIP", ten: "Khách Giả A", sdt: "0912345678", diemVe: { ve: "VE-A" }, kmKq: { tong_giam: 5000 } });', g);
  g.document.getElementById('posSdt').value = '0912345678';
  g.__goi.length = 0;
  nut = await tim(g, '0901234567');
  if (nut) { nut.click(); await nghi(); }
  ra.dang_gan = [g.posDon.khach_ma, g.posDon.khach_hang, g.posDon.ten, g.posDon.sdt, g.posDon.diemVe || null, g.posDon.kmKq];
  ra.dang_gan_ve = [g.__goi.filter(function (a) { return a && a.phien; }).map(function (a) { return a.phien; }), g.__ve];
  ra.dang_gan_chu = String(g.posSdtBaoHtml());
  /* Đang bán công nợ cho khách sỉ: không có nút tạo khách lẻ. */
  g = khoi(ds([]));
  vm.runInContext('posDon.khach_no = { ma: "KS1" };', g);
  ra.cong_no_khong_nut = !(await tim(g, '0901234567'));
  process.stdout.write(JSON.stringify(ra));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
