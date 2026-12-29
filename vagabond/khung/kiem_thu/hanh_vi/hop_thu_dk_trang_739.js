/* v739 (anh Việt 08/12, nối tin Instagram): màn Cài đặt trợ lý, mục Kết nối Meta có nút
 * "Đăng ký nhận tin Trang". Chạy THẬT htkVeCaiDat của 97-hop-thu.js (API giả, không mạng).
 *
 *   node hop_thu_dk_trang_739.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

function nutGia() { return { onclick: null, disabled: false, textContent: '', dataset: {}, addEventListener: function () {}, querySelector: function () { return nutGia(); } }; }
var thamSo = [], goiApi = [], toasts = [], traApi = null;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} },
  document: { addEventListener: function () {}, querySelector: function () { return nutGia(); }, querySelectorAll: function () { return []; },
    body: { classList: { add: function () {}, remove: function () {} } } },
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function (m) { toasts.push(m); },
  api: function (m, a) { goiApi.push(m); thamSo.push(a); return traApi instanceof Error ? Promise.reject(traApi) : Promise.resolve(traApi); }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(src, ctx);

function cd(sua) {
  return { duoc_sua: sua, bat: 0, tro_ly_bat: 0, che_do: 'a', che_do_ds: [], quan_trong: [], quan_trong_ds: [], kenh: [],
    tu_dong_kenh: [], gio_tu: '08:00', gio_den: '21:00', cau_hen: '', so_tay: '', co_khoa_meta: 0, cua_nhan_meta: '/api/method/x',
    /* v743: nút nằm trong mục Kết nối kênh, máy chủ trả ket_noi cho người được sửa cài đặt */
    ket_noi: { sua: 0, bat: 0, kenh: [], khoa: {} } };
}
function ve(sua) {
  var nut = {};
  var el = { innerHTML: '', querySelector: function (s) {
    if (s === '[data-sotrang]') return nut.tt || (nut.tt = nutGia());
    return nutGia();
  }, querySelectorAll: function (s) {
    if (s !== '[data-dktrang]') return [];
    /* Đọc nút từ chính chữ màn vẽ ra, đúng thứ tự: Trang The Vagabond rồi Trang Sonneto. */
    var ds = [], m, re = /<button class="btn gh" data-dktrang="([a-z]+)"[^>]*>([^<]*)<\/button>/g;
    while ((m = re.exec(this.innerHTML))) { var n = nutGia(); n.dataset.dktrang = m[1]; n.textContent = m[2]; ds.push(n); }
    nut.dk = ds[0]; nut.so = ds[1];
    return ds;
  } };
  ctx.htkVeCaiDat(el, cd(sua));
  return { el: el, nut: nut };
}

(async function () {
  var kq = {};
  var a = ve(1);
  kq.co_nut = /<button class="btn gh" data-dktrang[^>]*>Đăng ký nhận tin Trang<\/button>/.test(a.el.innerHTML);
  kq.co_giai_thich = a.el.innerHTML.indexOf('Cho Meta gửi tin Messenger và Instagram của Trang về đây.') >= 0;
  kq.xem_khong_nut = ve(0).el.innerHTML.indexOf('data-dktrang') < 0;
  traApi = { ok: 1, trang: 'Trang Giả', ig: 'tiem_gia' };
  var p = a.nut.dk.onclick();
  kq.dang_bam = [a.nut.dk.disabled, a.nut.dk.textContent];
  await p;
  kq.goi = goiApi.slice();
  kq.bao_dat = toasts.slice();
  kq.sau_bam = [a.nut.dk.disabled, a.nut.dk.textContent];
  goiApi = []; toasts = [];
  traApi = { ok: 1, trang: 'Trang Giả', ig: '' };
  await a.nut.dk.onclick();
  kq.chua_noi_ig = toasts.slice();
  toasts = [];
  traApi = new Error('Token Facebook thiếu quyền nhắn tin.');
  await a.nut.dk.onclick();
  kq.bao_loi = toasts.slice();
  kq.sau_loi = [a.nut.dk.disabled, a.nut.dk.textContent];
  goiApi = []; toasts = []; thamSo = [];
  traApi = { ok: 1, trang: 'Trang Sonneto Giả', ig: 'sonneto_gia' };
  await a.nut.dk.onclick(); await a.nut.so.onclick();
  kq.sonneto = { goi: goiApi, tham_so: thamSo, bao: toasts[1], tt: a.nut.tt.innerHTML, chu: a.nut.so.textContent };
  var dong = function (k) { return ctx.htkDong({ name: 'HT-1', kenh: k, ten_hien: 'Khách Giả', tt_mau: 'do', tt_chu: 'Chưa trả lời' }).indexOf('>Sonneto<') >= 0; };
  kq.nhan = ['facebook_so', 'instagram_so', 'facebook', 'instagram'].map(dong);
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
