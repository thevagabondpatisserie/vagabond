/* Ca kiểm HÀNH VI v898 (Codex #861): chạy THẬT bộ xử lý bấm của màn Dán nhiều câu và Sửa câu hỏi
 * (khối PS trong 94-nhan-su-them.js) với khung màn giả, máy chủ giả.
 * - Dán một câu đúng và một câu lỗi: không gọi máy chủ, chữ đã dán giữ nguyên.
 * - Bỏ câu: hỏi confirmSheet trước; không đồng ý thì không gọi máy chủ; đồng ý thì gọi đúng một lần.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/pu_soan_898.js [tệp nguồn thay thế] */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var src = fs.readFileSync(process.argv[2] || path.join(GOC, 'vagabond/public/js/bep/94-nhan-su-them.js'), 'utf8');
var khoi = src.slice(src.indexOf('var PS_TT'));
function moi(dongY) {
  var ra = { api: [], toast: [], hoi: [], ve: 0 };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Object: Object, Array: Array,
    h: function (s) { return String(s == null ? '' : s); }, errMsg: function (e) { return (e && e.message) || 'Lỗi'; },
    nsgBoDau: function (x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd'); },
    ccCho: function (t) { return t; }, ccLoi: function (t) { return t; }, ccChip: function (t) { return t; }, ccHang: function (t) { return t; },
    ccNhanHang: function (t) { return t; }, ccNutChip: function (a, t) { return t; },
    ccGanBam: function (k, f) { ra.bam = f; }, frame: function () { ra.ve++; return { querySelector: function () { return null; }, querySelectorAll: function () { return []; } }; },
    toast: function (m) { ra.toast.push(m); }, go: function (f) { return f(); }, back: function () {}, vgbManNay: function () { return function () { return true; }; },
    coQuyenCaiDatNs: function () { return true; }, coMoCaiDatNs: function () { return true; },
    confirmSheet: function (t) { ra.hoi.push(t); return Promise.resolve(dongY); },
    api: function (m, a) { ra.api.push([m, a]); return Promise.resolve(m.indexOf('danh_sach') >= 0 ? { cau: [], dem: {} } : { so: 1 }); }
  };
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext(khoi, g, { filename: '94-nhan-su-them.js(PS)' });
  return g;
}
function bam(g, sel) { return g.ra.bam({ target: { closest: function (s) { return s === sel ? { getAttribute: function () { return 'cho_duyet'; } } : null; } } }); }
function dung(mo, dk) { if (!dk) { console.error('HỎNG: ' + mo); process.exit(1); } }
(async function () {
  var g = moi(true);
  var chu = 'Câu đúng?\nA. Có\n*B. Không\nChủ đề: Bảo quản\nĐộ khó: Dễ\n\nCâu lỗi\nA. Có\nB. Không\nChủ đề: Bảo quản\nĐộ khó: Dễ';
  vm.runInContext('psDanChu = ' + JSON.stringify(chu), g);
  g.scrPuDan();
  await bam(g, '[data-psdanluu]');
  dung('còn câu lỗi: không gọi máy chủ', g.ra.api.length === 0);
  dung('giữ nguyên chữ đã dán', vm.runInContext('psDanChu', g) === chu);
  dung('báo còn câu lỗi', /câu lỗi/.test(g.ra.toast.join(' ')));
  vm.runInContext('psDanChu = ' + JSON.stringify(chu.split('\n\n')[0]), g);
  g.scrPuDan();
  await bam(g, '[data-psdanluu]');
  dung('loạt đúng hết: gọi nhap_nhieu một lần', g.ra.api.filter(function (x) { return x[0] === 'vagabond.dao_tao_soan.nhap_nhieu'; }).length === 1);

  var c = { ma: 'C1', cau_hoi: 'Câu?', lua_chon_a: 'Có', lua_chon_b: 'Không', dap_an: 'a', chu_de: 'bao_quan', do_kho: 'de', trang_thai: 'dung' };
  var k = moi(false);
  vm.runInContext('psC = ' + JSON.stringify(c), k);
  k.scrPuCau();
  await bam(k, '[data-psbo]');
  dung('Bỏ câu hỏi trước', k.ra.hoi.length === 1);
  dung('không đồng ý: không gọi máy chủ', k.ra.api.length === 0);
  var y = moi(true);
  vm.runInContext('psC = ' + JSON.stringify(c), y);
  y.scrPuCau();
  await bam(y, '[data-psbo]');
  dung('đồng ý: đổi trạng thái đúng một lần', y.ra.api.filter(function (x) { return x[0] === 'vagabond.dao_tao_soan.doi_trang_thai' && x[1].trang_thai === 'bo'; }).length === 1);
  dung('nút Bỏ câu màu đỏ', /data-psbo="1"[^>]*color:#b42318/.test(src));
  console.log('6 ca dat');
})().catch(function (e) { console.error('HỎNG: ' + (e && e.stack || e)); process.exit(1); });
