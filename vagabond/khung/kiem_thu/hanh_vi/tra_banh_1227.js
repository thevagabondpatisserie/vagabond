/* v1227: việc Gửi bánh có sẵn trong Gợi ý, bảng Bánh có sẵn của màn Đơn hàng. Chạy THẬT 97-hop-thu.js trên DOM giả, API giả. */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

var doc = dg.taiLieuGia();
var goiApi = [], toasts = [], cho = [], loiGui = null;
var MON = [
  { ma: 'M1', ten: 'Bánh Thử Một', gia: 30000, anh: 'https://vd.thu/a.jpg', mo_ta: 'Mô tả một.', link: 'https://vd.thu/mon/M1' },
  { ma: 'M2', ten: 'Bánh Thử Hai', gia: 55000, anh: '', mo_ta: '', link: 'https://vd.thu/banh' },
  { ma: 'M3', ten: 'Bánh Thử Ba', gia: 70000, anh: '', mo_ta: 'Mô tả ba.', link: 'https://vd.thu/banh' }
];
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} },
  document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  money: function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
  anhMon: function (u) { return u ? '<img class="imm" src="' + u + '">' : '<div class="imm immp"></div>'; },
  toast: function (m) { toasts.push(m); },
  vgbGo: function () {},
  sheet: function () {},
  api: function (m, a) {
    goiApi.push([m, a]);
    if (m === 'vagabond.hop_thu_don.mon_de_gui') {
      return new Promise(function (ok) { cho.push({ ok: ok, a: a }); });
    }
    if (m === 'vagabond.hop_thu_don.menu_dang_co') return ctx.__menu instanceof Error ? Promise.reject(ctx.__menu) : Promise.resolve(ctx.__menu);
    if (m === 'vagabond.hop_thu_khach.gui') {
      if (loiGui) { var e = new Error(loiGui); loiGui = null; return Promise.reject(e); }
      return Promise.resolve({ ok: 1 });
    }
    if (m === 'vagabond.hop_thu_khach.mo') return Promise.resolve(ctx.__mo);
    if (m === 'vagabond.tra_banh.bang_tra') return ctx.__bang instanceof Error ? Promise.reject(ctx.__bang) : Promise.resolve(ctx.__bang);
    return Promise.resolve({});
  }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
ctx.vgbChuan = function (s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').trim(); };
ctx.navigator = { clipboard: { writeText: function (t) { ctx.__chep = t; return Promise.resolve(); } } };
ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
doc.head = doc.createElement('head');
vm.createContext(ctx);
/* Lấy phép so bộ lọc THẬT của khuôn danh sách, không giả lại. */
var kds = fs.readFileSync(require('path').join(require('path').dirname(TEP), '15-khuon-danh-sach.js'), 'utf8');
vm.runInContext((kds.match(/^function loc(Tri|Khop)\b[\s\S]*?^}/gm) || []).join('\n'), ctx);
vm.runInContext(src, ctx);

function moi() {
  doc.body.children.length = 0;
  var v = doc.createElement('div'); v.setAttribute('id', 'vgb'); doc.body.appendChild(v);
  var el = doc.createElement('div'); doc.body.appendChild(el);
  ['hk-dai', 'hk-tinw', 'hk-soan'].forEach(function (l) { var d = doc.createElement('div'); d.className = l; el.appendChild(d); });
  return el;
}
function nhanh() { return new Promise(function (ok) { setImmediate(ok); }); }
function sheetMo() { var s = doc.body.querySelectorAll('.sh'); return s.length ? s[s.length - 1] : null; }
function tra(i, ds, nhom) { cho[i].ok({ ds: ds, nhom: nhom || [{ ma: 'Bánh mì', ten: 'Bánh mì', so: 8 }], tong: 24, tran: 10 }); }
function dong(s, ma) { return s.querySelectorAll('.shi').filter(function (r) { return r.innerHTML.indexOf(ma) >= 0; })[0]; }

(async function () {
  var kq = {};
  var m = { ht: { name: 'HT-1', kenh: 'facebook', sdt: '' }, cua_so: { mo: 1, mien_phi: 1 }, gui_bat: 1, cau_mau: [], tin: [], du_thao: [], giai_doan: [], xung: 'chị' };
  var el = moi(); el.hkM = m; el.hkHt = 'HT-1'; ctx.__mo = m;
  var o = { con: function () { return true; }, khach: function () {} };
  function dongHet() { doc.body.children = doc.body.children.filter(function (c) { return c.className !== 'sh'; }); }
  function tick(s) { return s.querySelectorAll('.shi').filter(function (r) { return r.className.indexOf(' on') > 0; }).length; }
  var v = { ma: 'co_san', may: 1, chu: 'Gửi 2 bánh có sẵn', mon: ['M1', 'M3', 'DA-HET'] };

  var tim = el.querySelector.bind(el); el.querySelector = function (q) { return q === '.hk-soan textarea' ? null : tim(q); };
  /* 1. Đang đọc tin mới: việc theo tin cũ khoá, việc máy tra Kiểm bánh vẫn bấm được. */
  var html = ctx.htkGoiYHtml({ bat: 1, dang_doc: 1, viec: [v, { ma: 'gui_mon', chu: 'Gửi món', mon: ['M2'] }] });
  kq.viec_may_khong_khoa = html.split('data-gyv="0"')[1].slice(0, 12).indexOf('disabled') < 0 && html.split('data-gyv="1"')[1].slice(0, 12).indexOf('disabled') >= 0;

  /* 1b. Bấm nút thật trong khung chat khi trợ lý còn đang đọc: việc máy thấy thì chạy, việc theo tin cũ thì không. */
  var da = [], that = ctx.htkLamViec;
  ctx.htkLamViec = function (a, b, c, x) { da.push(x.ma); };
  m.goi_y = { bat: 1, dang_doc: 1, viec: [v, { ma: 'gui_mon', chu: 'Gửi món', mon: ['M2'] }, { ma: 'huy_don', don: 'X', chu: 'Huỷ' }] };
  ctx.htkVeDaiTin(el, 'HT-1', o);
  el.querySelectorAll('[data-gyv]').forEach(function (b) { b.onclick(); });
  kq.bam_duoc_khi_dang_doc = da.join() === 'co_san,huy_don';
  ctx.htkLamViec = that;

  /* 2. Bấm: mở chip Đang có, tick sẵn đúng món còn; chưa gửi gì. */
  ctx.htkLamViec(el, 'HT-1', o, v);
  var s = sheetMo();
  kq.hoi_dung_chip_dang_co = cho[cho.length - 1].a.nhom === '__co_san__';
  cho[cho.length - 1].ok({ ds: MON.map(function (x) { return Object.assign({ con: 2 }, x); }), nhom: [], tong: 24, tran: 10, co_san: 3 }); await nhanh();
  kq.tick_san_dung_mon = tick(s) === 2 && el.hkGm.chon.map(function (x) { return x.ma; }).join() === 'M1,M3';
  kq.nut_ghi_so = s.querySelector('[data-xem]').textContent === 'Xem trước 2 món';
  kq.chua_gui = !goiApi.some(function (x) { return /\.(gui|gui_mon|gui_the)$/.test(x[0]); });

  /* 3. Sales bỏ một món rồi đổi nhóm: không tick lại. */
  s.querySelector('.hk-gm').onclick({ target: { closest: function () { return s.querySelectorAll('.shi')[0]; } } });
  s.querySelector('.hk-gmc').onclick({ target: { closest: function () { return { dataset: { nh: '' } }; } } });
  cho[cho.length - 1].ok({ ds: [MON[0], Object.assign({ het: 1 }, MON[1])], nhom: [], tong: 24, tran: 10, co_san: 3 }); await nhanh();
  kq.giu_y_sales = el.hkGm.chon.map(function (x) { return x.ma; }).join() === 'M3';
  kq.ghi_mon_het = dong(s, 'Bánh Thử Hai').innerHTML.indexOf('hôm nay hết') > 0;
  dongHet();

  /* 4. Hết sạch bánh: mở Gửi món ở Tất cả, bỏ hẳn món đã tick và khoá xem trước của lần trước. */
  el.hkGm = { ht: 'HT-1', chon: [MON[2]], khoa: 'k-cu', chu: 'x', nhom: '__co_san__' };
  ctx.htkLamViec(el, 'HT-1', o, { ma: 'co_san', may: 1, mon: [] });
  kq.het_banh_mo_tat_ca = cho[cho.length - 1].a.nhom === '' && !el.hkGm.chon.length && !el.hkGm.khoa && !el.hkGm.chu;
  dongHet();

  /* 5. Bảng Bánh có sẵn. */
  ctx.__bang = { co_so: 1, luc: '09:20', chu: 'Dạ hôm nay tiệm đang có sẵn: x', ds: [
    { ten: 'Đào <Thử>', anh: '', loai: 'co', con: 3, mai: 2, co: [{ ma: 'D12', cm: 12, gia: 600000, con: 3, giu: 1, mai: 2 }, { ma: 'D16', cm: 16, gia: 900000, con: 0, giu: 0, mai: 0 }] },
    { ten: 'Bánh Hết', anh: '', loai: 'het', con: 0, mai: 0, co: [{ ma: 'H', cm: 0, gia: 0, con: 0, giu: 0, mai: 0 }] }] };
  await ctx.htkBanhCoSan(); await nhanh();
  s = sheetMo(); var ds = s.querySelector('.hk-bcs');
  kq.mo_ra_banh_con = ds.innerHTML.indexOf('còn 3') > 0 && ds.innerHTML.indexOf('giữ chỗ 1') > 0 && ds.innerHTML.indexOf('mai nhận 2') > 0 && ds.innerHTML.indexOf('Bánh Hết') < 0;
  kq.ten_thoat_the_html = ds.innerHTML.indexOf('<Thử>') < 0;
  var inp = s.querySelector('input'), cham = function (k) { s.querySelector('.hk-gmc').onclick({ target: { closest: function () { return { dataset: { l: k } }; } } }); };
  var thay = function () { return [ds.innerHTML.indexOf('Đào') > 0, ds.innerHTML.indexOf('Bánh Hết') > 0].join(); }, on = function () { return s.querySelector('.hk-gmc').innerHTML.split('aria-pressed="true"').length - 1; };
  cham('het'); kq.chon_hai_tinh_trang = thay() === 'true,true' && on() === 2;
  cham('co'); kq.bo_mot_thi_loai_tru = thay() === 'false,true' && on() === 1;
  cham('het'); kq.bo_het_xem_moi_banh = thay() === 'true,true' && on() === 0;
  cham('mai'); kq.nhom_rong_co_cau = ds.innerHTML.indexOf('nhận giao ngày mai') > 0; cham('mai'); cham('co');
  inp.value = 'het'; inp.oninput();
  kq.tim_khong_dau_ra_ca_banh_het = ds.innerHTML.indexOf('Bánh Hết') > 0 && ds.innerHTML.indexOf('Đào') < 0;
  await s.querySelector('[data-chep]').onclick();
  kq.chep_tin = ctx.__chep === ctx.__bang.chu;
  s.querySelector('[data-kb]').onclick();
  kq.mo_kiem_banh = ctx.location.href === '/kiem-banh';
  dongHet();
  ctx.__bang = { co_so: 0, ds: [] }; await ctx.htkBanhCoSan(); await nhanh();
  kq.chua_co_so = sheetMo().querySelector('.hk-shb').innerHTML.indexOf('chưa có số') > 0 && !sheetMo().querySelector('[data-chep]');
  dongHet();
  ctx.__bang = new Error('Mất mạng'); await ctx.htkBanhCoSan(); await nhanh();
  kq.loi_co_cau = sheetMo().querySelector('.hk-shb').innerHTML.indexOf('Chưa đọc được Kiểm bánh') > 0;
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
