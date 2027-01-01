/* v1334: link đếm bánh từ thẻ Việc của ca, và câu hỏi khi Chốt ngày lúc còn món chưa đếm. Dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/dem_banh_ra_ca_1334.js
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
var MA = SRC.slice(dauLoc, cuoiLoc + '\n}());'.length) + '\n' + SRC.slice(dauKk, SRC.indexOf('window.DEM_BANH = (function'));

var HTML = '<div id="kb-tabs"></div><div id="kb-goc"><button id="kb-dem"></button></div><div id="kk" style="display:none">' +
  '<span id="kk-diem-to"></span><div id="kk-chips"></div><div id="kk-phu"></div>' +
  '<button id="kk-dem"></button><button id="kk-them"></button><button id="kk-chot"></button><button id="kk-mo-lai"></button><div id="kk-dachot"></div>' +
  '<div id="kk-bao"></div><div id="kk-them-hop" style="display:none"><input id="kk-tim"><div id="kk-goiy"></div></div>' +
  '<div id="kk-loc"></div><div id="kk-luoi"></div><div id="kk-nuoc"></div></div>';

function bangMay(sua, dong) {
  return { diem: 'TCV', ngay: '2026-12-31', tinh_trang: sua ? 'Dang ban' : 'Da chot', sua_duoc: sua, sua_web: 0, so_dot: 6, ghi_chu: '', do_uong: [], dong: dong };
}

function dungMan(canh) {
  var tai = dg.taiLieuGia();
  tai.body.innerHTML = HTML;
  /* Máy thật: nút chỉ bấm được khi khối của nó đang hiện. */
  ['kb-dem', 'kk-dem'].forEach(function (i) { Object.defineProperty(tai.getElementById(i), 'offsetParent', { get: function () { return tai.getElementById(i === 'kb-dem' ? 'kb-goc' : 'kk').style.display === 'none' ? null : tai.body; } }); });
  tai.getElementById('kb-dem').onclick = function () { g.mo.push(['SALES', '']); };
  tai.readyState = 'complete';
  tai.visibilityState = 'visible';
  var goi = [];
  var g = {
    console: console, Math: Math, JSON: JSON, Date: Date, String: String, Number: Number, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, isNaN: isNaN, parseInt: parseInt, setTimeout: setTimeout, clearTimeout: clearTimeout,
    setInterval: function () { return 1; }, clearInterval: function () {},
    sessionStorage: { getItem: function () { return 'TCV'; }, setItem: function () {} },
    document: tai, location: { search: canh.tim || '' },
    fetch: function (duong, tuy) {
      var ten = String(duong).split('/api/method/vagabond.kiem_kho.')[1];
      var ts = JSON.parse((tuy && tuy.body) || '{}');
      goi.push({ ten: ten, ts: ts });
      var than = ten === 'diem_ds' ? [{ ma: 'TCV', ten: 'District 1', phu: '9 TCV' }]
        : ten === 'bang' ? canh.bang(goi) : { ok: 1 };
      return Promise.resolve({ ok: true, status: 200, json: function () { return Promise.resolve({ message: than }); } });
    }
  };
  g.window = g;
  g.window.addEventListener = function () {};
  g.hoi = []; g.mo = []; g.window.confirm = function (t) { g.hoi.push(t); return canh.dongY !== false; };
  g.DEM_BANH = { mo: function (d, n) { g.mo.push([d, n]); }, hoiChot: function (d, n, cau, lam) { g.mo.push(['chot', d, n]); lam(); } };
  g.csrf_token = 'x';
  vm.runInNewContext(MA, g, { filename: 'kiem-banh-kk.js' });
  return { g: g, tai: tai, goi: goi };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
async function choToi(mo, dk) { for (var i = 0; i < 200; i++) { if (dk()) return; await new Promise(function (r) { setTimeout(r, 0); }); } throw new Error('Cho mai khong thay: ' + mo); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n        ') : e)); }
}

(async function () {
  console.log('v1334 đếm bánh giữ Ra ca: trang Kiểm bánh');
  var may = function () { return bangMay(1, []); };
  await ca('Link từ việc Ra ca mở thẳng tấm Đếm bánh của quầy, đúng ngày vào ca; link của Sales mở tấm Sales', async function () {
    var m = dungMan({ bang: may, tim: '?diem=TCV&dem=1&ngay=2026-12-30' });
    await choToi('tấm', function () { return m.g.mo.length; });
    bang('quầy, ngày', m.g.mo, [['TCV', '2026-12-30']]);
    m = dungMan({ bang: may, tim: '?diem=SALES&dem=1' });
    await choToi('tấm', function () { return m.g.mo.length; });
    bang('Sales', m.g.mo, [['SALES', '']]);
  });
  await ca('Chốt ngày ở quầy đi qua câu hỏi chung rồi mới chốt', async function () {
    var m = dungMan({ bang: may, tim: '?diem=TCV&ngay=2026-12-30' });
    await choToi('nút', function () { return m.tai.getElementById('kk-chot').onclick; });
    await choToi('bảng', function () { return m.goi.some(function (x) { return x.ten === 'bang'; }); });
    m.tai.getElementById('kk-chot').onclick();
    bang('hỏi đúng quầy, ngày', m.g.mo, [['chot', 'TCV', '2026-12-30']]);
    dung('có gọi chốt', m.goi.some(function (x) { return x.ten === 'chot' && x.ts.ngay === '2026-12-30'; }));
  });
  await ca('Còn món chưa đếm: câu hỏi nói còn mấy món; đếm đủ, hay máy chủ hỏng thì câu thường; không đồng ý thì không chốt', async function () {
    var tam = SRC.slice(SRC.indexOf('window.DEM_BANH = (function')), x = function (co, ket) { return { ma: 'M', co: co, ket: ket }; };
    async function thu(diem, dong, dongY, nhac) {
      var hoi = [], lam = 0, g = { console: console, JSON: JSON, Promise: Promise, document: {}, confirm: function (t) { hoi.push(t); return dongY; },
        fetch: function () { return dong ? Promise.resolve({ ok: true, status: 200, json: function () { return Promise.resolve({ message: { dong: dong, nhac_dem_lai: nhac } }); } }) : Promise.reject(new Error('mất mạng')); } };
      g.window = g; vm.runInNewContext(tam, g);
      await g.DEM_BANH.hoiChot(diem, '2026-12-30', 'Chốt?', function () { lam++; });
      return [hoi[0], lam];
    }
    bang('quầy', await thu('TCV', [x(1, null), x(1, null), x(1, {}), x(0, null)], true), ['Còn 2 món chưa đếm. Người về sau cùng phải đếm xong mới Ra ca được, chốt rồi thì phải bấm Mở lại ngày mới đếm được.\n\nChốt?', 1]);
    bang('Sales, không đồng ý', await thu('SALES', [x(1, null)], false), ['Còn 1 món chưa đếm. Người về sau cùng phải đếm xong mới Ra ca được, chốt rồi thì không đếm thêm được nữa.\n\nChốt?', 0]);
    bang('đếm đủ', await thu('TCV', [x(1, {}), x(0, null)], true), ['Chốt?', 1]);
    var g2 = function (dongY, nhac) { return thu('NVHTN', [x(1, null), { ma: 'S', co: 1, ket: null, dem_lai: '10:18' }], dongY, nhac); };
    bang('v1337 món đếm sớm: cùng một hộp, không cộng vào chưa đếm', await g2(true, '1 món đếm trước 18:00.'),
      ['1 món đếm trước 18:00.\n\nCòn 1 món chưa đếm. Người về sau cùng phải đếm xong mới Ra ca được, chốt rồi thì phải bấm Mở lại ngày mới đếm được.\n\nChốt?', 1]);
    bang('hỏng mạng', await thu('TCV', null, true), ['Chốt?', 1]);
  });

  console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
