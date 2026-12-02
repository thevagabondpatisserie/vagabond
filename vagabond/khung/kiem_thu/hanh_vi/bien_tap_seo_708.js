/* Bo ca kiem HANH VI v708: ba o SEO o the Banh cua trinh bien tap (anh Viet chot
 * 02/12/2026, Codex #641 P1: kiem bang trang chay that, khong do chuoi nguon).
 *
 * Nap THAT chuyen-muc.js va bien-tap-moi.js; chi may chu la ban gia giu dung hop
 * dong banh_web.py (ds_bien_tap, luu). Ca go va bam nhu nguoi dung.
 *
 * Chay: node vagabond/khung/kiem_thu/hanh_vi/bien_tap_seo_708.js
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var url = require('url');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var WEB = path.join(GOC, 'vagabond', 'public', 'web_order');
function doc(t) { return fs.readFileSync(path.join(WEB, t), 'utf8'); }

var ket = { dat: 0, hong: 0, loi: [] };
var xongHet = false;
process.on('exit', function () { if (!xongHet) { console.log('  HONG  bo kiem dung giua chung: co loi hua treo mai'); process.exitCode = 1; } });
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
function dung(mo, x) { if (!x) throw new Error(mo); }
async function ca(ten, ham) { try { await ham(); ket.dat++; } catch (e) { ket.hong++; ket.loi.push(ten + '\n         ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n         ') : e)); } }
async function nghi() { for (var i = 0; i < 16; i++) await Promise.resolve(); await new Promise(function (r) { setImmediate(r); }); }

var AN = 'Đã ẩn', HIEN = 'Đang hiện';
function mayChu(kemPan) {
  return [
    { khoa: 'classic panettone', ten: 'Classic Panettone', trang_thai: AN, mua_vu: 1, loai: 'panettone', anh: [], mo_ta: '', tang: '', ma_hang: ['GIA-P1', 'GIA-P2'],
      kem_theo: kemPan === undefined ? null : kemPan,
      sizes: [{ ma: 'GIA-P1', cm: 0, gia: 780000, nhan: 'Bánh Lớn 680gr' }, { ma: 'GIA-P2', cm: 0, gia: 320000, nhan: 'Bánh Mini 250gr' }] },
    { khoa: 'greenwood buche', ten: 'Greenwood Bûche', trang_thai: AN, mua_vu: 1, loai: 'buche', anh: [], mo_ta: '', tang: '', ma_hang: ['GIA-B1'], kem_theo: null,
      sizes: [{ ma: 'GIA-B1', cm: 0, gia: 900000, nhan: 'Greenwood Bûche' }] },
    { khoa: 'very berry', ten: 'Very Berry', trang_thai: HIEN, mua_vu: 0, loai: '', anh: [{ url: '/files/vb.png', bam: 'aa' }], mo_ta: '', tang: '', ma_hang: ['GIA-V12', 'GIA-V16'], kem_theo: null,
      sizes: [{ ma: 'GIA-V12', cm: 12, gia: 620000, nhan: 'Very Berry 12cm' }, { ma: 'GIA-V16', cm: 16, gia: 900000, nhan: 'Very Berry 16cm' }] },
  ];
}

function appMoi(DL, tuy) {
  tuy = tuy || {};
  var tl = dg.taiLieuGia();
  dg.doc('<main id="bt-moi"><p id="bt-trang-thai"></p><nav id="bt-the"></nav><div id="bt-noi"></div></main><div id="bt-cu" hidden><button id="tai-lai"></button><button id="bt-ve-moi"></button></div>', tl.body);
  var banh = mayChu(tuy.kemPan);
  var B = { khoi: [], dau: {}, thong_tin: { cua_hang: [] }, dau_thong_tin: {}, lien_he: {}, dau_lien_he: '', nhan: { mv_kem_tui_pan: 'Túi giấy Panettone' }, nhan_mau: {}, nhom_nhan: {},
    ve: {}, hom_nay: '2026-11-27', uu_dai_erp: [], tuyen_dung_erp: [], nhap_chua_xuat_ban: 0, phien_ban: 1, banh_cho_anh: 0 };
  var goi = [];
  function tra(msg) { return Promise.resolve({ ok: true, status: 200, json: function () { return Promise.resolve({ message: msg }); } }); }
  function goiDs() { return JSON.parse(JSON.stringify({ banh: banh, dem: { 'Chờ ảnh': 0, 'Đang hiện': 1, 'Đã ẩn': 2 } })); }
  function fetchGia(u, cau) {
    var ham = String(u).split('.').pop();
    var a = cau && cau.body ? JSON.parse(cau.body) : null;
    goi.push({ ham: ham, a: a });
    if (ham === 'bang_moi') return tra(JSON.parse(JSON.stringify(B)));
    if (ham === 'ds_bien_tap') return tra(goiDs());
    if (ham === 'luu') {
      var y = banh.find(function (b) { return b.khoa === a.khoa; });
      /* Giữ đúng hợp đồng banh_web.luu: chuỗi rỗng là về mặc định, mảng là chọn riêng. */
      if (a.kem_theo === '') y.kem_theo = null;
      else if (Array.isArray(a.kem_theo)) y.kem_theo = a.kem_theo;
      /* Giu dung hop dong banh_web.luu: ba o SEO gui chuoi thi luu, link sai dang thi tu choi. */
      if (a.duong_link && !/^[a-z0-9][a-z0-9-]{1,78}[a-z0-9]$/.test(a.duong_link)) return Promise.resolve({ ok: false, status: 417, json: function () { return Promise.resolve({ _server_messages: JSON.stringify([JSON.stringify({ message: 'Đường link chỉ gồm chữ thường không dấu, số và gạch nối, 3 tới 80 ký tự, ví dụ classic-panettone.' })]) }); } });
      ['seo_tieu_de', 'seo_mo_ta', 'duong_link'].forEach(function (k) { if (typeof a[k] === 'string') y[k] = a[k].trim(); });
      var r = goiDs(); r.khoa = a.khoa; return tra(r);
    }
    throw new Error('may chu gia khong biet ' + ham);
  }
  var docu = {
    body: tl.body, readyState: 'complete',
    createElement: tl.createElement, getElementById: tl.getElementById,
    addEventListener: function () {},
    querySelector: function (c) { return c.indexOf('meta') === 0 ? { content: 'csrf' } : tl.querySelector(c); },
    querySelectorAll: function (c) { return tl.querySelectorAll(c); },
  };
  var g = { console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array, Promise: Promise, Error: Error,
    RegExp: RegExp, Date: Date, Intl: Intl, Set: Set, parseInt: parseInt, encodeURIComponent: encodeURIComponent, document: docu, fetch: fetchGia,
    FormData: function () {} };
  g.window = g;
  /* Trang thật nạp du-lieu.js bằng import(); trong node nạp sẵn đúng tệp đó vào chỗ trình biên tập giữ dữ liệu. */
  if (DL) g.VgbDuLieuWeb = DL;
  vm.createContext(g);
  vm.runInContext(doc('chuyen-muc.js'), g, { filename: 'chuyen-muc.js' });
  vm.runInContext(doc('bien-tap-moi.js'), g, { filename: 'bien-tap-moi.js' });
  var app = {
    banh: banh, goi: goi,
    tim: function (c) { return tl.body.querySelectorAll(c); },
    mot: function (c) { var r = tl.body.querySelectorAll(c); if (r.length !== 1) throw new Error('mong dung 1 ' + c + ', co ' + r.length); return r[0]; },
    bam: async function (el) { el.dispatchEvent(dg.suKien('click', {}, el)); await nghi(); },
    cuoi: function (ham) { var r = goi.filter(function (x) { return x.ham === ham; }); return r[r.length - 1]; },
    bao: function () { return String(tl.getElementById('bt-trang-thai').textContent); },
    the: async function (k) { await app.bam(app.mot('[data-the="' + k + '"]')); await nghi(); await nghi(); },
    chon: async function (khoa) { await app.bam(app.mot('[data-banh="' + khoa + '"]')); },
    /* Các đồ kèm đang bật: [mã, size đang chọn] như người dùng thấy trên màn. */
    dangBat: function () {
      return app.tim('[data-kem]').filter(function (h) { return /(^| )dang( |$)/.test(h.className); }).map(function (h) {
        var c = h.querySelectorAll('[data-kem-size]').filter(function (x) { return /(^| )dang( |$)/.test(x.className); }).map(function (x) { return x.dataset.kemSize; });
        return [h.dataset.kem, c.join(',')];
      });
    },
    nutKem: function (ma) { return app.mot('[data-kem="' + ma + '"]').querySelector('.bt-kem-nut'); },
    chipSize: function (ma, sz) { return app.mot('[data-kem="' + ma + '"]').querySelectorAll('[data-kem-size]').find(function (x) { return x.dataset.kemSize === sz; }); },
    trangThai: function () { return String(app.mot('[data-kem-theo]').querySelector('.bt-kem-dau').querySelector('.bt-tt').textContent); },
    luu: async function () { await app.bam(app.mot('[data-luu-banh]')); await nghi(); },
  };
  return app;
}

(async function () {
  var DL = await import(url.pathToFileURL(path.join(GOC, 'vagabond', 'public', 'web_vue', 'banh', 'du-lieu.js')).href);
  function oSeo(app, ten) { return app.mot('[data-seo-banh]').parentNode.querySelectorAll('[name="' + ten + '"]')[0]; }
  async function go(o, chu) { o.value = chu; o.dispatchEvent(dg.suKien('input', {}, o)); if (o.oninput) o.oninput(); await nghi(); }

  await ca('The banh mua vu co du ba o SEO; go ba o roi Luu banh: may chu nhan dung ba gia tri', async function () {
    var app = appMoi(DL); await nghi(); await app.the('banh');
    await app.chon('classic panettone');
    bang('ba o trong luc dau', ['seo_tieu_de_banh', 'duong_link_banh', 'seo_mo_ta_banh'].map(function (t) { return oSeo(app, t).value; }), ['', '', '']);
    await go(oSeo(app, 'seo_tieu_de_banh'), 'Classic Panettone thử · Tiệm');
    await go(oSeo(app, 'duong_link_banh'), 'classic-panettone');
    await go(oSeo(app, 'seo_mo_ta_banh'), 'Mô tả thử cho Google.');
    await app.luu();
    var g = app.cuoi('luu').a;
    bang('du lieu gui luu', [g.khoa, g.seo_tieu_de, g.duong_link, g.seo_mo_ta], ['classic panettone', 'Classic Panettone thử · Tiệm', 'classic-panettone', 'Mô tả thử cho Google.']);
    bang('may chu da giu', [app.banh[0].seo_tieu_de, app.banh[0].duong_link, app.banh[0].seo_mo_ta], ['Classic Panettone thử · Tiệm', 'classic-panettone', 'Mô tả thử cho Google.']);
  });

  await ca('Mo lai the sau khi luu: ba o hien dung chu da luu; xoa trang mot o roi Luu thi may chu nhan chuoi rong', async function () {
    var app = appMoi(DL); await nghi(); await app.the('banh');
    await app.chon('classic panettone');
    await go(oSeo(app, 'seo_tieu_de_banh'), 'Tiêu đề A'); await go(oSeo(app, 'duong_link_banh'), 'banh-a'); await go(oSeo(app, 'seo_mo_ta_banh'), 'Mô tả A');
    await app.luu();
    await app.chon('greenwood buche'); await app.chon('classic panettone');
    bang('mo lai', ['seo_tieu_de_banh', 'duong_link_banh', 'seo_mo_ta_banh'].map(function (t) { return oSeo(app, t).value; }), ['Tiêu đề A', 'banh-a', 'Mô tả A']);
    bang('the khac khong dinh chu', oSeo(app, 'duong_link_banh').value, 'banh-a');
    await go(oSeo(app, 'duong_link_banh'), '');
    await app.luu();
    bang('gui chuoi rong de xoa link', app.cuoi('luu').a.duong_link, '');
    bang('may chu xoa link, giu hai o kia', [app.banh[0].duong_link, app.banh[0].seo_tieu_de], ['', 'Tiêu đề A']);
  });

  await ca('Buche (mot size) cung co ba o va luu rieng theo the; banh thuong khong phai mua vu thi khong hien ba o', async function () {
    var app = appMoi(DL); await nghi(); await app.the('banh');
    await app.chon('greenwood buche');
    await go(oSeo(app, 'duong_link_banh'), 'greenwood-buche');
    await app.luu();
    bang('luu dung the', [app.cuoi('luu').a.khoa, app.banh[1].duong_link, app.banh[0].duong_link || ''], ['greenwood buche', 'greenwood-buche', '']);
    await app.chon('very berry');
    bang('banh thuong khong co o SEO', app.tim('[data-seo-banh]').length, 0);
    bang('va khong co o nao mang ten SEO', app.tim('[name="seo_mo_ta_banh"]').length, 0);
  });

  await ca('Link sai dang: may chu tu choi, man bao loi va GIU chu dang go, khong coi la da luu', async function () {
    var app = appMoi(DL); await nghi(); await app.the('banh');
    await app.chon('classic panettone');
    await go(oSeo(app, 'duong_link_banh'), 'Classic Panettone');
    await app.luu();
    dung('man bao dung cau cua may chu: ' + app.bao(), app.bao().indexOf('chữ thường không dấu') >= 0);
    bang('o van giu chu dang go', oSeo(app, 'duong_link_banh').value, 'Classic Panettone');
    bang('may chu khong luu', app.banh[0].duong_link || '', '');
  });

  xongHet = true;
  console.log(ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  ket.loi.forEach(function (l) { console.log('  HONG  ' + l); });
  process.exitCode = ket.hong ? 1 : 0;
})();
