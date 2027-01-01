/* v1299: từ 20:00 món chưa đếm không hiện số Còn trên tab quầy của /kiem-banh. Máy chủ giả trả bảng như kiem_kho.bang
 * (an_con = 1 thì co_the_ban, da_ban là null). Dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/an_so_con_1296.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var SRC = fs.readFileSync(path.join(GOC, 'vagabond', 'trang', 'kiem-banh.js'), 'utf8');
/* Bộ lọc dùng chung KB_LOC (đầu tệp) và khối Kiểm kho điểm (khối cuối). Cắt
   theo mốc ở cột 0; tệp đổi cấu trúc thì phép cắt hỏng và ca nổ ngay. */
var dauLoc = SRC.indexOf('var KB_LOC = (function () {'), cuoiLoc = SRC.indexOf('\n}());', dauLoc);
var dauKk = SRC.lastIndexOf('\n(function () {');
if (dauLoc < 0 || cuoiLoc < 0 || dauKk < 0 || SRC.slice(dauKk).indexOf('vagabond.kiem_kho.') < 0) throw new Error('kiem-banh.js doi cau truc, sua phep cat');
var MA = SRC.slice(dauLoc, cuoiLoc + '\n}());'.length) + '\n' + SRC.slice(dauKk);

var HTML = '<div id="kb-tabs"></div><div id="kb-goc"></div><div id="kk" style="display:none">' +
  '<span id="kk-diem-to"></span><div id="kk-chips"></div><div id="kk-phu"></div>' +
  '<button id="kk-them"></button><button id="kk-chot"></button><button id="kk-mo-lai"></button><div id="kk-dachot"></div>' +
  '<div id="kk-bao"></div><div id="kk-them-hop" style="display:none"><input id="kk-tim"><div id="kk-goiy"></div></div>' +
  '<div id="kk-loc"></div><div id="kk-luoi"></div><div id="kk-nuoc"></div></div>';

function mon(ma, ten, them) {
  return Object.assign({ ma_hang: ma, ten_banh: ten, hinh: '', ton_dau: 5, nhap: [2, 0, 0, 0, 0, 0], tong_nhap: 2, da_ban: 3, hong: 0,
    dieu_chinh: 0, co_the_ban: 4, kiem_tay: 0, da_kiem: 0, theo_doi: 1, lech: 0, an_con: 0, ghi_chu: '' }, them);
}
function bangMay(sua, dong) {
  return { diem: 'TCV', ngay: '2026-12-31', tinh_trang: sua ? 'Dang ban' : 'Da chot', sua_duoc: sua, sua_web: 0, so_dot: 6, ghi_chu: '', do_uong: [], dong: dong };
}
var AN = { an_con: 1, co_the_ban: null, da_ban: null };

function dungMan(canh) {
  var tai = dg.taiLieuGia();
  tai.body.innerHTML = HTML;
  tai.readyState = 'complete';
  tai.visibilityState = 'visible';
  var goi = [];
  var g = {
    console: console, Math: Math, JSON: JSON, Date: Date, String: String, Number: Number, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, isNaN: isNaN, parseInt: parseInt, setTimeout: setTimeout, clearTimeout: clearTimeout,
    setInterval: function () { return 1; }, clearInterval: function () {},
    sessionStorage: { getItem: function () { return 'TCV'; }, setItem: function () {} },
    document: tai,
    fetch: function (duong, tuy) {
      var ten = String(duong).split('/api/method/vagabond.kiem_kho.')[1];
      var ts = JSON.parse((tuy && tuy.body) || '{}');
      goi.push({ ten: ten, ts: ts });
      var than = ten === 'diem_ds' ? [{ ma: 'TCV', ten: 'District 1', phu: '9 TCV' }]
        : ten === 'bang' ? canh.bang(goi) : ten === 'chot' && canh.chot ? canh.chot(ts) : { ok: 1 };
      return Promise.resolve({ ok: true, status: 200, json: function () { return Promise.resolve({ message: than }); } });
    }
  };
  g.window = g;
  g.window.addEventListener = function () {};
  g.window.confirm = function (t) { (canh.hoi = canh.hoi || []).push(t); return !!canh.dongY; };
  g.csrf_token = 'x';
  vm.runInNewContext(MA, g, { filename: 'kiem-banh-kk.js' });
  /* Tấm Đếm bánh nằm cùng khối cắt ra: thay sau khi nạp để biết màn mở nó với gì. */
  g.window.DEM_BANH = { mo: function (d, n, ma) { (canh.moDem = canh.moDem || []).push([d, ma]); }, hoiChot: function (d, n, cau, lam) { lam(0); } };
  return { g: g, tai: tai, goi: goi };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
async function choToi(mo, dk) { for (var i = 0; i < 200; i++) { if (dk()) return; await new Promise(function (r) { setTimeout(r, 0); }); } throw new Error('Cho mai khong thay: ' + mo); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n        ') : e)); }
}

(async function () {
  console.log('v1299 giấu số Còn ở quầy tới khi đếm');
  var the = function (m, ma) { return m.tai.getElementById('kk-luoi').querySelectorAll('.kb-the').filter(function (x) { return chu(x).indexOf(ma) >= 0; })[0]; };
  var o = function (t, truong) { return chu(t.querySelector('[data-truong="' + truong + '"]')); };

  await ca('Món giấu: ô CÒN, Đã bán trống, không phép tính, không nút Xoá dòng; món đã đếm hiện đủ', async function () {
    var m = dungMan({ bang: function () { return bangMay(1, [mon('BANU00001', 'Bánh Một', Object.assign({ ton_dau: 0, tong_nhap: 0 }, AN)), mon('BANU00002', 'Bánh Hai', { da_kiem: 1, kiem_tay: 4 })]); } });
    await choToi('hai thẻ', function () { return m.tai.getElementById('kk-luoi').querySelectorAll('.kb-the').length === 2; });
    var a = the(m, 'BANU00001'), b = the(m, 'BANU00002');
    bang('ô của món giấu', [o(a, 'co_the_ban'), o(a, 'da_ban'), chu(a.querySelector('.kb-phep'))], ['CÒN·', 'Đã bán·', 'Đếm món này xong thì hiện số Còn.']);
    dung('không chữ null', chu(a).indexOf('null') < 0);
    bang('không nút Xoá dòng', a.querySelectorAll('[data-xoa]').length, 0);
    bang('món đã đếm', [o(b, 'co_the_ban'), o(b, 'da_ban'), chu(b.querySelector('.kb-phep'))], ['CÒN4', 'Đã bán3', 'Tồn đầu 5 + nhập 2 - đã bán 3']);
    dung('đầu màn nói vì sao', chu(m.tai.getElementById('kk-phu')).indexOf('Số Còn hiện sau khi đếm từng món') >= 0);
    var chip = m.tai.getElementById('kk-loc-chip');
    chip.onclick({ target: chip.querySelector('[data-loc="tt"]') });
    bang('bộ lọc: Còn hàng chỉ có món đã đếm, Hết không có món nào', ['con', 'het', 'chua_kiem'].map(function (k) {
      return chu(m.tai.body.querySelector('[data-chon="' + k + '"]'));
    }), ['Còn hàng1', 'Hết0', 'Chưa kiểm tay1']);
  });

  await ca('Đã chốt trong tối: vẫn giấu, không mời đếm; ban ngày không có dòng nhắc', async function () {
    var m = dungMan({ bang: function () { return bangMay(0, [mon('BANU00001', 'Bánh Một', AN)]); } });
    await choToi('một thẻ', function () { return m.tai.getElementById('kk-luoi').querySelectorAll('.kb-the').length === 1; });
    bang('câu', chu(the(m, 'BANU00001').querySelector('.kb-phep')), 'Món này chưa đếm.');
    m = dungMan({ bang: function () { return bangMay(1, [mon('BANU00001', 'Bánh Một')]); } });
    await choToi('một thẻ', function () { return m.tai.getElementById('kk-luoi').querySelectorAll('.kb-the').length === 1; });
    bang('đầu màn', chu(m.tai.getElementById('kk-phu')), 'Đang bán');
  });

  await ca('v1337 món đếm trước 18:00: mời đếm lại, có giờ đếm cũ, không có số; đã chốt thì ghi Chưa đếm lại', async function () {
    var SOM = Object.assign({ dem_som: '10:18' }, AN);
    var m = dungMan({ bang: function () { return bangMay(1, [mon('BANU00001', 'Bánh Một', SOM)]); } });
    await choToi('một thẻ', function () { return m.tai.getElementById('kk-luoi').querySelectorAll('.kb-the').length === 1; });
    bang('thẻ', [o(the(m, 'BANU00001'), 'kiem_tay'), chu(the(m, 'BANU00001').querySelector('.kb-phep'))],
      ['Kiểm tayĐếm lại', 'Đếm lúc 10:18, chưa phải số cuối ngày. Đếm lại xong thì hiện số Còn.']);
    m = dungMan({ bang: function () { return bangMay(0, [mon('BANU00001', 'Bánh Một', SOM)]); } });
    await choToi('một thẻ', function () { return m.tai.getElementById('kk-luoi').querySelectorAll('.kb-the').length === 1; });
    bang('đã chốt', [o(the(m, 'BANU00001'), 'kiem_tay'), chu(the(m, 'BANU00001').querySelector('.kb-phep'))], ['Kiểm tayChưa đếm lại', 'Đếm lúc 10:18, chưa phải số cuối ngày.']);
  });

  await ca('v1337 Chốt ngày: máy hỏi đếm lại, bấm Huỷ mở tấm Đếm bánh, đồng ý thì chốt kèm cờ', async function () {
    for (var i = 0; i < 2; i++) {
      var canh = { dongY: i, bang: function () { return bangMay(1, [mon('BANU00001', 'Bánh Một')]); },
        chot: function (ts) { return ts.dong_y_som ? { ok: 1 } : { hoi_lai: 1, dem_lai: 1, cau_hoi: '1 món đếm trước 18:00' }; } };
      var m = dungMan(canh);
      await choToi('một thẻ', function () { return m.tai.getElementById('kk-luoi').querySelectorAll('.kb-the').length === 1; });
      var chot = function () { return m.goi.filter(function (x) { return x.ten === 'chot'; }).map(function (x) { return x.ts.dong_y_som; }); };
      canh.dongY = 1; m.tai.getElementById('kk-chot').onclick();
      canh.dongY = i;
      await choToi('xong', function () { return i ? chot().length === 2 : (canh.moDem || []).length; });
      bang('lượt gọi chốt', chot(), i ? [0, 1] : [0]);
      bang('mở tấm đếm', canh.moDem || [], i ? [] : [['TCV', '']]);
    }
  });

  console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
