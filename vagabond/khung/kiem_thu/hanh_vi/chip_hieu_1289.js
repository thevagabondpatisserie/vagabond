/* v1306 (anh Việt chọn 31/12/2026): nhãn dọc và hai chip lọc Vagabond, Sonneto trong Madeleine. Chạy THẬT htkVeDs, htkDong
 * trên DOM giả, API giả, không mạng.   node chip_hieu_1289.js     in JSON kết quả */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var TEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia(), goi = [];
var ctx = {
  console: console, setTimeout: function () { return 0; }, clearTimeout: function () {}, location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} }, document: doc, localStorage: { getItem: function () { return null; }, setItem: function () {} },
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  vgbODangGo: function () { return null; }, vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; },
  money: function (n) { return String(n); }, toast: function () {}, tcCo: function () { return false; },
  api: function (m, a) { goi.push([m, a]); return new Promise(function () {}); }
};
require('./loc_gon_that.js')(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);
function dong(ma, kenh) { return { name: ma, kenh: kenh, ten_hien: 'Khách Giả', tin_cuoi: 'chào', tin_cuoi_luc: '2026-12-31 10:00:00', tt_mau: 'va', tt_chu: 'Chưa trả lời' }; }
function ve(kenh, ds) {
  ctx.HTK_LOC.kenh = kenh;
  /* Khung chỉ hiểu [data-x]; bộ chọn có tổ tiên (.hk-lcg [data-lcg]) của phần khác trên màn thì trả khối rỗng. */
  var el = doc.createElement('div'), mot = el.querySelector.bind(el), nhieu = el.querySelectorAll.bind(el); doc.body.appendChild(el);
  el.querySelector = function (q) { return / /.test(q) ? doc.createElement('div') : mot(q); }; el.querySelectorAll = function (q) { return / /.test(q) ? [] : nhieu(q); };
  ctx.htkVeDs(el, { bat: 1, ds: ds, tom: {}, kenh: [{ ma: 'facebook', ten: 'Facebook', nhan: 1 }, { ma: 'facebook_so', ten: 'Facebook Sonneto', nhan: 1 }, { ma: 'instagram_so', ten: 'Instagram Sonneto', nhan: 1 }],
    /* Một khách nhắn cả hai hiệu: 5 dòng, Vagabond 4, Sonneto 2. Lấy tổng trừ sẽ ra 3. */
    dem_kenh: { '': 5, facebook: 4, facebook_so: 1, instagram_so: 1 }, dem_hieu: { vgb: 4, so: 2 } }, {});
  return el;
}
function chip(el, ma) { return el.querySelector('[data-hkhieu="' + ma + '"]'); }
function bam(kenh, ma) { var el = ve(kenh, []); goi.length = 0; chip(el, ma).onclick(); return [ctx.HTK_LOC.kenh, goi[0] && goi[0][1].kenh]; }
function bat(kenh) { var el = ve(kenh, []); return ['vgb', 'so'].map(function (m) { return chip(el, m).getAttribute('aria-pressed') === 'true'; }); }
try {
  var ra = {}, el = ve('', [dong('A', 'facebook'), dong('B', 'facebook_so'), dong('C', 'zalo_rieng'), dong('D', 'instagram_so')]);
  ra.nhan_doc = (el.innerHTML.match(/<span class="hk-xh"><span>([^<]*)/g) || []).map(function (x) { return x.split('>').pop(); });
  ra.mot_nhan_moi_dong = (ctx.htkDong(dong('B', 'facebook_so')).match(/>Sonneto</g) || []).length;
  ra.so_dem = ['vgb', 'so'].map(function (m) { return chip(el, m).innerHTML.match(/<b>(\d+)<\/b>/)[1]; });
  var s = el.innerHTML; ra.dung_dau_hang = s.indexOf('data-hkhieu') > s.indexOf('lcg-h') && s.indexOf('data-hkhieu="so"') < s.indexOf('class="lcg-c"');
  ra.rong_van_con_chip = !!chip(ve('facebook_so|instagram_so', []), 'vgb');
  ra.bam_so = bam('', 'so'); ra.bam_vgb = bam('facebook_so|instagram_so', 'vgb'); ra.bam_lai = bam('facebook_so|instagram_so', 'so');
  ra.bat = [bat(''), bat('facebook_so|instagram_so'), bat('instagram_so|facebook_so'), bat('!facebook_so|instagram_so'), bat('facebook_so'), bat('facebook')];
  s = ve('!facebook_so|instagram_so', []).innerHTML;
  ra.chip_kenh = [s.indexOf('Kênh Vagabond') >= 0, s.indexOf('kenh|!facebook_so|instagram_so') >= 0, s.indexOf('Bỏ lọc') >= 0];
  /* Dòng ở màn Bình luận cũng mang lớp hk-d nhưng không có nhãn: lề của nhãn chỉ được áp cho dòng có hiệu. */
  ra.le_chi_dong_co_nhan = !/\.hk-d\{[^}]*(padding-left:40px|min-height:88px)/.test(fs.readFileSync(TEP, 'utf8'));
  ra.loc_hieu = ctx.HTK_HIEU.map(function (t) { return [t.ma, t.kenh]; });
  console.log(JSON.stringify(ra));
} catch (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); }
