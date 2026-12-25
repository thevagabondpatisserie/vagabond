/* v749 (anh Việt 08/12/2026): mục Kết nối kênh nói lần gần nhất Zalo gửi tin về, nhận
 * được hay bị từ chối vì sao. Chạy THẬT htkKetNoiHtml của 97-hop-thu.js, không mạng.
 *
 *   node zalo_ky_748.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var ctx = {
  console: console, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object,
  location: { origin: 'https://app.vi-du.test' }, window: { innerWidth: 390, addEventListener: function () {} },
  document: { getElementById: function () { return null; }, addEventListener: function () {} },
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);

function hom(gio) {
  var d = new Date();
  return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2) + ' ' + gio;
}
function ve(z, sua) {
  var kn = { sua: sua, bat: 1, khoa: { zalo_oa_khoa_webhook: 1 }, kenh: [], zalo_ky: z };
  return ctx.htkKetNoiHtml({ ket_noi: kn, cua_nhan_meta: '/api/method/x' }, false).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
}
var CHU = 'OA Secret Key đã khai không khớp với Zalo nên tin bị từ chối.';
var kq = {
  chua_co: ve(null, 1).indexOf('Tin Zalo gửi về Chưa có tin') >= 0,
  nhan: ve({ dung: 1, luc: hom('19:49:05'), chu: '' }, 1).indexOf('Tin Zalo gửi về lúc 19:49 Nhận được') >= 0,
  tu_choi: (function () {
    var s = ve({ dung: 0, luc: hom('19:49:05'), ly_do: 'khoa_sai', chu: CHU }, 0);
    return { dong: s.indexOf('Tin Zalo gửi về lúc 19:49 Bị từ chối') >= 0, ly_do: s.indexOf(CHU) >= 0 };
  })(),
  khong_chu: ve({ dung: 0, luc: hom('08:00:00'), ly_do: 'x', chu: '' }, 1).indexOf('Chữ ký của Zalo không khớp.') >= 0
};
process.stdout.write(JSON.stringify(kq));
