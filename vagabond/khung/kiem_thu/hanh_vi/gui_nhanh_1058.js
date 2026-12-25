/* v1058 (anh Việt 25/12/2026 "tốc độ gõ và enter bỗng làm app lag rồi tin nhắn mới đi"): chạy THẬT htkVeDaiTin,
 * htkVeSoan, htkGui của 97-hop-thu.js trên DOM giả, kênh trả lời chậm do ca điều khiển.
 *
 *   node gui_nhanh_1058.js [đường 97-hop-thu.js]     in JSON kết quả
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
  /* 1. Bấm Gửi: hiện ngay, ô trống ngay, ô KHÔNG bị thay, khi kênh còn chưa trả lời. */
  var el = man('A', du([tin('t1', 'Vào', 'Cho hỏi giá')])), ta = go(el, 'Dạ em chào');
  gui(el); await xa();
  kq.ngay = { hien: dem(el, 'Dạ em chào'), dang: chu(el).indexOf('đang gửi') > 0, o_trong: ta.value === '', cung_o: el.querySelector('.hk-soan textarea') === ta, so_goi: cho.length };
  /* Bấm đúp và gõ tiếp câu hai khi câu một chưa xong: câu hai chờ câu một, đúng thứ tự. */
  gui(el);
  go(el, 'Bánh còn ạ'); gui(el); await xa();
  kq.noi_tiep = { hien: [dem(el, 'Dạ em chào'), dem(el, 'Bánh còn ạ')], da_goi: cho.map(function (x) { return x.d.noi_dung; }) };
  /* Bộ hẹn tải về đúng dòng của câu một trước khi lời gửi trả về: không hiện hai lần. */
  el.hkM = du([tin('t1', 'Vào', 'Cho hỏi giá'), tin('t2', 'Ra', 'Dạ em chào', 'Đang gửi')]);
  ctx.htkVeDaiTin(el, 'A', {});
  kq.khong_lap = [dem(el, 'Dạ em chào'), dem(el, 'Bánh còn ạ')];
  ta.value = 'đang gõ dở';
  traMo = du([tin('t1', 'Vào', 'Cho hỏi giá'), tin('t2', 'Ra', 'Dạ em chào')]);
  cho[0].ok({ ok: 1, tin: 't2' }); await xa(); await xa();
  kq.cau_hai_di = cho.map(function (x) { return x.d.noi_dung; });
  traMo = du([tin('t1', 'Vào', 'Cho hỏi giá'), tin('t2', 'Ra', 'Dạ em chào'), tin('t3', 'Ra', 'Bánh còn ạ')]);
  cho[1].ok({ ok: 1, tin: 't3' }); await xa(); await xa();
  kq.xong = { hien: [dem(el, 'Dạ em chào'), dem(el, 'Bánh còn ạ')], dang: chu(el).indexOf('đang gửi') > 0, go_do: el.querySelector('.hk-soan textarea').value, cung_o: el.querySelector('.hk-soan textarea') === ta };

  /* 2. Khách nhận câu trùng chữ với câu cũ: câu mới vẫn hiện. */
  cho = []; el = man('B', du([tin('b1', 'Ra', 'Dạ vâng')]));
  go(el, 'Dạ vâng'); gui(el); await xa();
  kq.trung_chu_cu = dem(el, 'Dạ vâng');
  /* 3. Kênh từ chối: câu nằm lại với nút Gửi lại, dòng Lỗi trong sổ không hiện chồng; Gửi lại dùng CÙNG khoá. */
  traMo = du([tin('b1', 'Ra', 'Dạ vâng'), tin('b2', 'Ra', 'Dạ vâng', 'Lỗi')]);
  cho[0].hong(new Error('Kênh bận')); await xa(); await xa();
  kq.hong = { hien: dem(el, 'Dạ vâng'), nut: !!el.querySelector('[data-chogui]'), bao: baoLoi.length };
  el.querySelector('[data-chogui]').click(); await xa();
  kq.gui_lai = { cung_khoa: cho[1].d.khoa_gui === cho[0].d.khoa_gui && !!cho[0].d.khoa_gui, hien: dem(el, 'Dạ vâng') };
  /* Chưa rõ khách nhận chưa: không mời Gửi lại, dòng trong sổ dặn xem trước. */
  traMo = du([tin('b1', 'Ra', 'Dạ vâng'), tin('b2', 'Ra', 'Dạ vâng', 'Lỗi'), tin('b3', 'Ra', 'Dạ vâng', 'Chưa rõ')]);
  cho[1].hong(new Error('Kênh không trả lời')); await xa(); await xa();
  kq.chua_ro = { nut: !!el.querySelector('[data-chogui]'), dan: chu(el).indexOf('Chưa biết khách đã nhận chưa') > 0 };
  /* Bỏ một câu hỏng: mất khỏi màn, không gửi. */
  cho = []; el = man('C', du([])); go(el, 'Câu hỏng'); gui(el); await xa();
  traMo = du([]); cho[0].hong(new Error('Mất mạng')); await xa(); await xa();
  el.querySelector('[data-chobo]').click(); await xa();
  kq.bo = { hien: dem(el, 'Câu hỏng'), so_goi: cho.length };

  /* 4. Đang gửi ở D thì Sales mở E: lời trả của D không vẽ đè E, quay lại D không còn câu treo. */
  cho = []; el = man('D', du([])); go(el, 'Gửi cho D'); gui(el); await xa();
  var e2 = man('E', du([tin('e1', 'Vào', 'Khách E')]));
  cho[0].ok({ ok: 1, tin: 'd1' }); await xa(); await xa();
  kq.doi_ht = { e: dem(e2, 'Gửi cho D'), con_treo: ctx.htkCho('D').length };

  /* 5. Câu trợ lý soạn: bấm Gửi hai lần chỉ đi một, khung chờ duyệt ẩn ngay. */
  cho = []; el = man('F', du([], [{ name: 'dt1', noi_dung: 'Câu soạn', nhom_chu: [] }]));
  el.querySelector('.hk-goi [data-g]').click();
  ctx.htkGui(el, 'F', {}, 'Câu soạn', 'dt1'); await xa();
  kq.du_thao = { so_goi: cho.length, ma: cho[0].d.du_thao, khung: !!el.querySelector('.hk-goi') };

  /* 6. Codex #1035: gửi hai tin liền nhau, lời tải lại của tin đầu tới SAU của tin hai: tin hai không biến mất. */
  cho = []; giuMo = []; el = man('G', du([tin('r0', 'Vào', 'Khách hỏi')]));
  go(el, 'Tin một'); gui(el); go(el, 'Tin hai'); gui(el); await xa();
  cho[0].ok({ ok: 1, tin: 'r1' }); await xa(); cho[1].ok({ ok: 1, tin: 'r2' }); await xa();
  var r0 = tin('r0', 'Vào', 'Khách hỏi'), r1 = tin('r1', 'Ra', 'Tin một'), r2 = tin('r2', 'Ra', 'Tin hai');
  function ten() { return el.hkM.tin.map(function (t) { return t.name; }).join(); }
  var nguoc = giuMo.length;
  giuMo[1](du([r0, r1, r2])); await xa(); giuMo[0](du([r0, r1])); await xa();
  kq.nguoc = { so_tai: nguoc, con: ten() };
  /* Tải lại (đổi giai đoạn, bộ hẹn) bắt đầu trước khi tin ba gửi xong, trả lời sau: tin ba vẫn còn. */
  giuMo = []; var lai = ctx.htkNapLai(el, 'G', {});
  go(el, 'Tin ba'); gui(el); await xa(); cho[2].ok({ ok: 1, tin: 'r3' }); await xa();
  giuMo[0](du([r0, r1, r2])); await lai; await xa();
  kq.tai_cu = ten();
  /* Lượt tải bắt đầu sau đó thì vẽ bình thường. */
  giuMo[1](du([r0, r1, r2, tin('r3', 'Ra', 'Tin ba'), tin('r4', 'Vào', 'Khách nhắn thêm')])); await xa();
  kq.tai_moi = ten(); giuMo = null;
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
