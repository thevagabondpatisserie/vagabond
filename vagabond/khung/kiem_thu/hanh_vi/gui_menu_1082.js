/* v1082: nút Gửi menu bánh đang có. Chạy THẬT 97-hop-thu.js trên DOM giả, API giả, không mạng. Mỗi khoá in true khi đúng. */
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
    return Promise.resolve({});
  }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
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
  var m = { ht: { name: 'HT-1', kenh: 'facebook', sdt: '' }, cua_so: { mo: 1, mien_phi: 1 }, gui_bat: 1, cau_mau: [],
    tin: [], du_thao: [], giai_doan: [], xung: 'chị', xung_chon: 'Chị', danh_gia: { duoc: 0 } };
  var el = moi(); el.hkM = m; el.hkHt = 'HT-1'; ctx.__mo = m;
  var o = { con: function () { return true; }, khach: function () {} };
  ctx.htkVeSoan(el, 'HT-1', o);

  var nut = function () { return el.querySelector('[data-v="menu"]'); };
  function dongHet() { doc.body.children = doc.body.children.filter(function (c) { return c.className !== 'sh'; }); }
  var gui = function () { return goiApi.filter(function (x) { return x[0] === 'vagabond.hop_thu_khach.gui'; }); };

  /* 1. Bấm Gửi menu: tin soạn sẵn, báo bánh chưa bày, chưa gửi gì cho khách. */
  ctx.__menu = { chu: 'Dạ hôm nay tiệm đang có sẵn:\n- Thử: 12cm 600.000 đ', so: 1, ngoai: ['Bánh <Lạ>'] };
  await nut().onclick(); await nhanh();
  var s = sheetMo();
  kq.co_tin_soan_san = s.querySelector('textarea').value.indexOf('- Thử: 12cm 600.000 đ') > 0;
  kq.bao_banh_chua_bay = s.querySelector('.hk-shb').innerHTML.indexOf('Bánh &lt;Lạ>') > 0;
  kq.chua_gui_khi_moi_mo = gui().length === 0;

  /* 2. Sửa rồi gửi: lỗi thì giữ sheet và giữ đúng khoá, bấm lại gửi chữ mới, xong thì đóng. */
  var ta = s.querySelector('textarea'); ta.value = 'Menu đã sửa';
  loiGui = 'Kênh từ chối.';
  await s.querySelector('[data-gui]').onclick(); await nhanh();
  kq.loi_giu_sheet = !!sheetMo() && !s.querySelector('[data-gui]').disabled && toasts[0] === 'Kênh từ chối.';
  await s.querySelector('[data-gui]').onclick(); await nhanh();
  var g = gui();
  kq.gui_dung = g.length === 2 && g[1][1].noi_dung === 'Menu đã sửa' && g[1][1].ht === 'HT-1' && !!g[0][1].khoa_gui && g[0][1].khoa_gui === g[1][1].khoa_gui;
  kq.gui_xong_dong = !sheetMo();

  /* 3. Chọn từng bánh: mở Gửi món đứng sẵn ở chip Đang có, dòng ghi số còn. */
  await nut().onclick(); await nhanh();
  sheetMo().querySelector('[data-chon]').onclick();
  s = sheetMo();
  kq.chon_tung_banh = cho[cho.length - 1].a.nhom === '__co_san__';
  cho[cho.length - 1].ok({ ds: [Object.assign({ con: 2 }, MON[0])], nhom: [], tong: 24, tran: 10, co_san: 1 }); await nhanh();
  var chip = s.querySelector('.hk-gmc').querySelectorAll('.chip');
  kq.chip_dang_co = chip[0].textContent === 'Đang có 1' && chip[0].className.indexOf('on') > 0 && chip[1].className.indexOf('on') < 0;
  kq.dong_ghi_so_con = dong(s, 'Bánh Thử Một').innerHTML.indexOf('hôm nay còn 2') > 0;
  dongHet();

  /* 4. Hết bánh: không có nút gửi, mở được Gửi món. Tải lỗi: có câu báo. Hết giờ nhắn: không mở. */
  ctx.__menu = { chu: '', so: 0, ngoai: [] };
  await nut().onclick(); await nhanh();
  s = sheetMo();
  kq.het_banh = !s.querySelector('[data-gui]') && s.querySelector('.hk-shb').innerHTML.indexOf('không còn bánh bán được') > 0 && !!s.querySelector('[data-chon]');
  dongHet();
  ctx.__menu = new Error('Mất mạng');
  await nut().onclick(); await nhanh();
  kq.tai_loi_co_cau = sheetMo().querySelector('.hk-shb').innerHTML.indexOf('Chưa lấy được menu') > 0;
  dongHet();
  m.cua_so.mo = 0; ctx.htkVeSoan(el, 'HT-1', o);
  await nut().onclick();
  kq.het_gio_khong_mo = !sheetMo();
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
