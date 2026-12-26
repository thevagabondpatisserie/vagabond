/* v1071 (anh Việt 26/12/2026): bàn phím iPhone mở thì đầu màn chat đứng yên. Chạy THẬT htkNghePhim, htkTheoPhim của
 * 97-hop-thu.js trên DOM giả, visualViewport giả, không mạng.
 *
 *   node chat_ban_phim_1071.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia(), nghe = {}, lanNghe = 0;
doc.addEventListener = function (l, f) { nghe[l] = f; lanNghe++; };
var vv = { height: 844, offsetTop: 0, scale: 1, addEventListener: function (l, f) { nghe[l] = f; lanNghe++; } };
var ctx = { console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  window: { innerWidth: 390, innerHeight: 844, visualViewport: vv, addEventListener: function () {} }, document: doc };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);

function the(ten, id, cha) { var e = doc.createElement(ten); if (id) e.setAttribute('id', id); cha.appendChild(e); return e; }
var v = the('div', 'vgb', doc.body), than = the('div', 'vgbBody', v), ht = the('div', 'hkHt', than);
var ta = the('textarea', '', ht); ta.setAttribute('data-htksoan', '1');
var khac = the('input', 'oKhac', doc.body), dang = null;
Object.defineProperty(doc, 'activeElement', { configurable: true, get: function () { return dang; } });
function xem() { return [v.style.top || '', v.style.height || '', v.style.bottom || '', v.classList.contains('hk-phim')]; }
function dat(cao, tren, phong) { vv.height = cao; vv.offsetTop = tren; vv.scale = phong || 1; nghe.resize(); return xem(); }

lanNghe = 0;
ctx.htkNghePhim(); ctx.htkNghePhim();
var kq = { nghe: lanNghe };
dang = ta;
than.scrollHeight = 2000; than.clientHeight = 700; than.scrollTop = 1300;
kq.mo = dat(508.4, 300);
kq.day = than.scrollTop;
vv.offsetTop = 120; nghe.scroll(); kq.keo = xem();
than.scrollTop = 200; vv.offsetTop = 0; nghe.scroll(); kq.docCu = than.scrollTop;
kq.dong = dat(820, 0);      /* iOS 26 để lại 24 điểm */
kq.phong = dat(400, 50, 2); /* phóng to bằng hai ngón */
dat(508, 300); dang = khac; nghe.focusin(); kq.oKhac = xem();
kq.oKhacMo = dat(508, 300);
dang = null; kq.khongO = dat(508, 300);
console.log(JSON.stringify(kq));
