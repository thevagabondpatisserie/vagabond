/* v1131 (anh Việt 28/12/2026): Sales chèn câu "hỏi phần còn thiếu" từ Gợi ý cho Sales rồi gửi thì báo máy chủ
 * goi_y=1 để máy chủ ghi câu gốc (học chỗ Sales sửa). Chạy THẬT htkVeSoan, htkLamViec, htkGui trên DOM giả
 * (khung lấy từ gui_nhanh_1058.js).
 *
 *   node goi_y_hoc_1131.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia();
/* DOM giả chỉ hiểu một chặng; mã thật dùng ".hk-soan textarea": đi từng chặng con cháu. */
var goc = Object.getPrototypeOf(doc.createElement('div')), tim = goc.querySelectorAll;
goc.querySelectorAll = function (c) {
  if (c.indexOf(',') >= 0) return tim.call(this, c);
  return c.trim().split(/\s+/).reduce(function (ds, chang) {
    var ra = [];
    ds.forEach(function (n) { tim.call(n, chang).forEach(function (x) { if (ra.indexOf(x) < 0) ra.push(x); }); });
    return ra;
  }, [this]);
};
goc.querySelector = function (c) { return this.querySelectorAll(c)[0] || null; };
var cho = [], goi = [], baoLoi = [], traMo = null, giuMo = null, so = 0;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt, isNaN: isNaN,
  setTimeout: function () { return 0; }, clearTimeout: function () {}, setInterval: function () { return 0; }, clearInterval: function () {},
  location: { origin: 'https://app.vi-du.test' }, window: { innerWidth: 390, addEventListener: function () {} }, document: doc, navigator: {},
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function (c) { baoLoi.push(c); }, vgbGo: function () {}, vgbODangGo: function () { return null; },
  vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; },
  api: function (duong, d) {
    var ten = duong.split('.').pop();
    goi.push([ten, d]);
    if (ten === 'gui') return new Promise(function (ok, hong) { cho.push({ d: d, ok: ok, hong: hong }); });
    if (ten === 'mo' && giuMo) return new Promise(function (ok) { giuMo.push(ok); });
    if (ten === 'mo') return Promise.resolve(JSON.parse(JSON.stringify(traMo)));
    return Promise.resolve({});
  }
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);
function xa() { return new Promise(function (r) { setImmediate(function () { setImmediate(r); }); }); }
function tin(ten, chieu, nd, tt) { return { name: ten, chieu: chieu, loai: 'Chữ', noi_dung: nd, luc: '2026-12-25 21:51:00', trang_thai: tt || (chieu === 'Ra' ? 'Đã gửi' : 'Đã nhận'), nguon: 'Sales', ten_nguoi: 'Sales Giả', the_mon: [] }; }
function du(tins, dt) { return { ht: { kenh: 'instagram', giai_doan: 'Mới hỏi' }, cua_so: { mo: 1, chu: 'Còn 9 giờ' }, goi_y: null, giai_doan: [], du_thao: dt || [], tin: tins, cau_mau: [], gui_duoc: 1 }; }
function man(ht, d) {
  var el = doc.createElement('div');
  ['hk-dai', 'hk-tinw', 'hk-soan'].forEach(function (c) { var x = doc.createElement('div'); x.className = c; el.appendChild(x); });
  doc.body.appendChild(el);
  el.hkM = d; el.hkHt = ht; el.hkLuot = {};
  ctx.HTK_MO = { el: el, ht: ht, o: {} };
  ctx.htkVeDaiTin(el, ht, {});
  ctx.htkVeSoan(el, ht, {});
  return el;
}
function chu(el) { return el.querySelector('.hk-tinw').innerHTML || ''; }
function dem(el, s) { return chu(el).split('>' + s + '</div>').length - 1; }
function go(el, s) { var ta = el.querySelector('.hk-soan textarea'); ta.value = s; return ta; }
function gui(el) { el.querySelector('.hk-soan [data-gui]').click(); }
var kq = {};
(async function () {
  /* 1. Bấm "hỏi phần còn thiếu" ở Gợi ý cho Sales, sửa rồi Gửi: báo máy chủ goi_y=1. */
  var el = man('A', du([tin('t1', 'Vào', 'Cho hỏi giá')])), ta = el.querySelector('.hk-soan textarea');
  ctx.htkLamViec(el, 'A', {}, { ma: 'hoi_thieu', cau: 'Dạ quý khách nhận bánh ngày nào ạ?' });
  ta.value = 'Dạ anh nhận bánh ngày nào ạ?';
  gui(el); await xa();
  kq.sua = [cho[0].d.goi_y, cho[0].d.noi_dung];
  /* Câu sau gõ tay trong cùng ô: không còn dấu Gợi ý. */
  traMo = du([tin('t1', 'Vào', 'Cho hỏi giá')]); cho[0].ok({ ok: 1, tin: 't2' }); await xa(); await xa();
  go(el, 'Dạ vâng ạ'); gui(el); await xa();
  kq.sau = cho[1] ? cho[1].d.goi_y : 'chua_goi';
  /* 2. Gõ tay từ đầu: không có dấu. */
  cho = []; el = man('B', du([])); go(el, 'Dạ em chào'); gui(el); await xa();
  kq.go_tay = cho[0].d.goi_y;
  /* 3. Chèn câu gợi ý rồi bấm Bỏ (xoá ô), gõ câu khác: không có dấu. */
  cho = []; el = man('C', du([], [{ name: 'dt1', noi_dung: 'Câu soạn', nhom_chu: [] }]));
  ctx.htkLamViec(el, 'C', {}, { ma: 'hoi_thieu', cau: 'Dạ quý khách cho xin địa chỉ ạ' });
  var bo = el.querySelector('.hk-soan [data-bosua]'); if (bo) bo.click(); else el.querySelector('.hk-soan textarea').hkGoiY = 0;
  go(el, 'Câu khác'); gui(el); await xa();
  kq.bo = [!!bo, cho[0].d.goi_y];
  /* 4. Gửi câu trợ lý soạn (nháp): không gửi dấu Gợi ý dù ô có dấu. */
  cho = []; el = man('E', du([], [{ name: 'dt1', noi_dung: 'Câu soạn', nhom_chu: [] }]));
  /* Sales mở nháp vào ô soạn rồi chèn thêm câu gợi ý: vẫn là gửi nháp trợ lý. */
  var ta3 = el.querySelector('.hk-soan textarea'); ta3.value = 'Câu soạn'; ta3.hkGoiY = 1;
  ctx.htkGui(el, 'E', {}, 'Câu soạn', 'dt1'); await xa();
  kq.du_thao = [cho[0].d.du_thao, cho[0].d.goi_y];
  /* 5. Ô đang khoá (hết cửa sổ nhắn): vẫn báo như cũ, không đánh dấu. */
  el = man('D', du([])); var ta2 = el.querySelector('.hk-soan textarea'); ta2.disabled = true; var n0 = baoLoi.length;
  ctx.htkLamViec(el, 'D', {}, { ma: 'hoi_thieu', cau: 'Dạ ạ' });
  kq.khoa = [baoLoi.length - n0, !!ta2.hkGoiY];
  /* 6. Codex #1122: chèn câu gợi ý, sửa, ô soạn được vẽ lại (tải lại, nhịp cập nhật) rồi mới Gửi: vẫn báo goi_y=1. */
  cho = []; el = man('H', du([tin('h1', 'Vào', 'Cho hỏi giá')]));
  ctx.htkLamViec(el, 'H', {}, { ma: 'hoi_thieu', cau: 'Dạ quý khách nhận bánh ngày nào ạ?' });
  el.querySelector('.hk-soan textarea').value = 'Dạ chị nhận bánh hôm nào ạ?';
  ctx.htkVeSoan(el, 'H', {});
  gui(el); await xa();
  kq.ve_lai = cho[0] ? [cho[0].d.goi_y, cho[0].d.noi_dung] : 'chua_goi';
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
