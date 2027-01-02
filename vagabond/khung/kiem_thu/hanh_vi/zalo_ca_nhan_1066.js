/* v1066 (anh Việt 26/12/2026): Zalo cá nhân ở Chat tư vấn khách. Chạy THẬT htkViecKhac, htkKhongPhaiKhach và mục
 * Kết nối kênh của 97-hop-thu.js trên DOM giả, API giả, không mạng.
 *
 *   node zalo_ca_nhan_1066.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia();
var goi = [], tra = {}, sh = null;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} },
  document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function () {}, vgbGo: function () {}, back: function () {},
  sheet: function (ten, ds, cur, f, tim) { sh = { ten: ten, ds: ds, chon: f, tim: tim || '' }; },
  confirmSheet: function () { return Promise.resolve(true); },
  vgbODangGo: function () { return null; }, vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; },
  api: function (m, a) {
    if (m === 'vagabond.so_dia_chi.tien_do') return Promise.resolve({});
    goi.push([m, a]);
    return Promise.resolve(tra[m] || {});
  }
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);

var TR = 'pzl_800000000000000001';
function cd() {
  return { duoc_sua: 1, bat: 1, tro_ly_bat: 0, che_do: 'a', che_do_ds: [{ ma: 'a', ten: 'Chế độ A', giai_thich: 'Giả' }],
    quan_trong: [], quan_trong_ds: [{ ma: 'gia', ten: 'Hỏi giá', giai_thich: 'Giả' }], kenh: [], tu_dong_kenh: [], gio_tu: '08:00', gio_den: '21:00',
    cau_hen: '', so_tay: '', co_khoa_meta: 0, cua_nhan_meta: '/api/method/x',
    ket_noi: { sua: 1, bat: 1, don_ve_erp: 0, len_don_erp: 0, khoa: {},
      pancake: [{ kenh: 'zalo_cn', ten: 'Zalo cá nhân', o_nguon: '', o_trang: 'pc_zcn_trang', o_ma: 'pc_zcn_ma', nguon: 'Pancake', trang: '', co_ma: 0, tt: {} }],
      kenh: [{ ma: 'zalo_cn', ten: 'Zalo cá nhân', o_nhan: 'zcn_nhan', o_gui: 'zcn_gui', nhan: 0, gui: 0 }] } };
}

(async function () {
  var kq = { nut: {} };
  ['zalo', 'zalo_cn', 'facebook'].forEach(function (k) {
    ctx.htkViecKhac({ hkM: { ht: { kenh: k } } }, 'HT1', { khach: function () {} });
    kq.nut[k] = sh.ds.some(function (x) { return x.value === 'kpk'; });
  });
  ctx.htkRong = function () { return false; };
  ctx.htkViecKhac({ hkM: { ht: { kenh: 'zalo_cn' } } }, 'HT1', { khach: function () {} });
  await sh.chon({ value: 'kpk' });
  kq.goi = goi[goi.length - 1];

  var v = doc.createElement('div'); v.setAttribute('id', 'vgb'); doc.body.appendChild(v);
  var el = doc.createElement('div'); doc.body.appendChild(el);
  ctx.htkVeCaiDat(el, cd());
  tra['vagabond.hop_thu_khach.ds_khong_phai_khach'] = [{ ht: 'HT9', ten: 'Người Giả', luc: '2026-12-26 08:00:00' }];
  await el.querySelector('[data-kpkds]').onclick();
  await sh.chon(sh.ds[0]);
  kq.lai = goi[goi.length - 1];
  kq.tim = [sh.tim];
  tra['vagabond.hop_thu_khach.ds_khong_phai_khach'] = Array.from({ length: 9 }, function (_, i) { return { ht: 'HT' + i, ten: 'Người ' + i, luc: '2026-12-26 08:00:00' }; });
  await el.querySelector('[data-kpkds]').onclick();
  kq.tim.push(sh.tim);

  el.querySelector('[data-kntrang="pc_zcn_trang"]').value = TR;
  el.querySelector('[data-knkhoa="pc_zcn_ma"]').value = 'ma-gia';
  el.querySelector('[data-kn="zcn_nhan"]').onclick();
  tra['vagabond.hop_thu_khach.luu_ket_noi'] = cd().ket_noi;
  await el.querySelector('[data-luukn]').onclick();
  var g = JSON.parse(goi[goi.length - 1][1].du_lieu);
  kq.luu = { zcn_nhan: g.zcn_nhan, zcn_gui: g.zcn_gui, pc_zcn_trang: g.pc_zcn_trang, pc_zcn_ma: g.pc_zcn_ma };
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
