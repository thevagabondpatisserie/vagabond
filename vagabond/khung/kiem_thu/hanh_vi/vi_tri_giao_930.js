/* v930 Codex #917: màn Vận đơn mở lúc chưa chở đơn nào thì máy chủ trả luu 0, máy tắt gửi vị trí
 * và nghỉ 5 phút. Bấm "Đã lấy bánh, bắt đầu giao" phải bật lại NGAY. Chạy THẬT các hàm của
 * 12-van-don.js trong node với geolocation giả, API giả, không mạng.
 *
 *   node vi_tri_giao_930.js [đường 12-van-don.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '12-van-don.js');
var src = fs.readFileSync(TEP, 'utf8');
var xem = [], xoa = [], goi = [], luu = 0;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  hasRole: function (r) { return r === 'Shipper'; },
  navigator: { geolocation: {
    watchPosition: function (ok) { xem.push(ok); return xem.length; },
    clearWatch: function (id) { xoa.push(id); } } },
  vgbXuLyPopstate: function () {}, document: { readyState: 'loading', addEventListener: function () {} }, window: { addEventListener: function () {} },
  api: function (m, a) { goi.push(m); return Promise.resolve({ luu: luu }); }
};
vm.createContext(ctx);
var kq = {};
try {
  vm.runInContext(src, ctx);
  var vitri = { coords: { latitude: 10.78, longitude: 106.69 } };
  ctx.vdBatViTri();
  kq.lan_dau_xem = xem.length;
  xem[0](vitri);
  setImmediate(function () {
    kq.sau_luu0_tat = xoa.length === 1 && ctx.vdVT.id === null;
    ctx.vdBatViTri();
    kq.mo_lai_man_trong_5_phut = xem.length;
    luu = 1;
    ctx.vdSauBatDau();
    kq.sau_bat_dau = xem.length;
    kq.dang_xem = ctx.vdVT.id !== null;
    process.stdout.write(JSON.stringify(kq));
  });
} catch (e) {
  kq.loi = String(e && e.stack || e);
  process.stdout.write(JSON.stringify(kq));
}
