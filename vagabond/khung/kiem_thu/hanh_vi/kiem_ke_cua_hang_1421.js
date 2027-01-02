/* v1421: phiếu Kho D1, Kho NVHTN tự đếm, chốt xong thì gọi máy ghi sổ (anh Việt 02/01/2027).
 * Nạp THẬT 06-nhap-kho-kiem-ke.js; máy chủ giả chỉ trả dữ liệu và ghi lời gọi.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/kiem_ke_cua_hang_1421.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var MAN = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '06-nhap-kho-kiem-ke.js'), 'utf8');
var CHOT = 'vagabond.kiem_ke.vao_so_cua_hang', LUU = 'frappe.client.save';

async function mo(cuaHang, traLoi, dongY, thieu) {
  var tai = dg.taiLieuGia(), khung = new dg.ElementGia('div');
  khung.parentNode = tai.body; tai.body.children.push(khung);
  var goi = [], toastDs = [], hoi = [], chon = [];
  var phieu = { name: 'KK-1', kho: 'Kho D1 - TV', trang_thai: 'Đang kiểm', pham_vi: 'Tất cả', cua_hang_dem: cuaHang, dem_mu: 1,
    items: [{ name: 'a', item_code: 'M1', item_name: 'Bơ mẫu', dvt: 'Gram', so_luong: 9, da_dem: 1 }, { name: 'b', item_code: 'M2', item_name: 'Kem mẫu', dvt: 'Gram', so_luong: 0, da_dem: thieu ? 0 : 1 }] };
  var g = {
    document: tai, console: console, setTimeout: function () { return 0; }, clearTimeout: function () { }, Promise: Promise, Date: Date, Math: Math, JSON: JSON,
    S: { wh: [], me: {}, user: 'bep@vi-du.vn' }, COMPANY: 'TV', h: String, dmy: String, shortWh: String, shortDep: String, num: String, r3: Number, pad2: String, ymdOf: String, hmOf: String,
    hasRole: function () { return false; }, busy: function () { }, back: function () { }, reset: function () { },
    toast: function (m) { toastDs.push(m); }, errMsg: function (e) { return String(e && e.message || e); },
    loadMasters: async function () { }, getList: async function () { return []; }, srchBox: function () { return ''; }, inChunks: async function () { return []; },
    frame: function (t, html, o) { khung.innerHTML = html + ((o && o.footer) || ''); return khung; }, go: function (f) { return f(); },
    confirmSheet: async function (t, m) { hoi.push(t + ' | ' + m); return dongY[hoi.length - 1]; },
    chonSheet: async function (o) { chon.push(o); hoi.push(o.tieuDe); return dongY[hoi.length - 1]; },
    api: async function (d, ts) {
      goi.push({ d: d, ts: JSON.parse(JSON.stringify(ts || {})) });
      if (d === 'vagabond.kiem_ke.mo_phieu') return phieu;
      if (d === LUU) return ts.doc;
      if (d === CHOT) { var r = traLoi.shift(); if (r instanceof Error) throw r; return r; }
      return {};
    }
  };
  g.window = g;
  vm.runInNewContext(MAN, g, { filename: '06-nhap-kho-kiem-ke.js' });
  await g.scrKkDoc('KK-1');
  goi.length = 0;
  g.kk.dirty = 1; /* người đếm vừa gõ số, máy chưa kịp tự lưu */
  var nut = tai.getElementById('kkdone');
  if (!nut) throw new Error('không thấy nút Chốt phiếu');
  await nut.onclick();
  return { chot: goi.filter(function (x) { return x.d === CHOT; }).map(function (x) { return x.ts; }),
    luu: goi.filter(function (x) { return x.d === LUU; }).map(function (x) { return x.ts.doc.trang_thai; }), g: g, toast: toastDs, hoi: hoi, chon: chon,
    thuTu: goi.map(function (x) { return x.d; }).filter(function (d) { return d === LUU || d === CHOT; }) };
}
var dat = 0, hong = 0;
function bang(mo_, a, b) { a = JSON.stringify(a); b = JSON.stringify(b); if (a !== b) throw new Error(mo_ + ': được ' + a + ', mong ' + b); }
function chac(m, x) { if (!x) throw new Error(m); }
async function ca(ten, f) { try { await f(); dat++; } catch (e) { hong++; console.log('HONG ' + ten + '\n  ' + e.stack); } }

(async function () {
  await ca('chốt rồi gọi ghi sổ đúng một lần', async function () {
    var m = await mo(1, [{ ok: 1, da_ghi: 1 }], [true]);
    bang('lưu số, chốt, ghi sổ', m.thuTu, [LUU, LUU, CHOT]);
    bang('trạng thái lưu', m.luu, ['Đang kiểm', 'Chờ duyệt']);
    bang('đúng phiếu', m.chot, [{ name: 'KK-1' }]);
    bang('báo', m.toast.slice(-1), ['Đã chốt, tồn kho đã cập nhật']);
    chac('nói trước mức 2 triệu', m.hoi[0].indexOf('Lệch dưới 2 triệu thì vào sổ kho luôn') >= 0);
  });
  await ca('lệch nhiều thì nói chờ kế toán', async function () {
    var m = await mo(1, [{ ok: 1, da_ghi: 0, ly_do: 'Phiếu lệch từ 2 triệu trở lên, chờ kế toán xem rồi ghi sổ.' }], [true]);
    chac('báo: ' + m.toast.slice(-1), m.toast.slice(-1)[0].indexOf('chờ kế toán xem') > 0);
  });
  await ca('rớt mạng lúc ghi sổ: phiếu vẫn chốt, không báo lỗi giả', async function () {
    var m = await mo(1, [new Error('mất mạng')], [true]);
    bang('không lưu ngược về Đang kiểm', m.luu, ['Đang kiểm', 'Chờ duyệt']);
    bang('báo', m.toast.slice(-1), ['Đã chốt, máy đang ghi sổ kho.']);
  });
  await ca('kho khác: chốt như cũ, không gọi ghi sổ', async function () {
    var m = await mo(0, [], [true]);
    bang('không gọi', m.chot, []);
    chac('câu hỏi như cũ', m.hoi[0].indexOf('vẫn mở lại được nếu cần') > 0);
  });
  await ca('bấm Thôi thì không chốt', async function () {
    var m = await mo(1, [], [false]);
    bang('không lưu, không ghi', m.thuTu, []);
  });
  console.log(dat + ' đạt, ' + hong + ' hỏng');
  process.exit(hong ? 1 : 0);
})();
