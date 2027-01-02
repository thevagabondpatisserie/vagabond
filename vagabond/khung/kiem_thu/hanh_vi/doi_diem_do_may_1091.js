/* Codex #1074: đổi điểm nhận trong lúc máy còn dò máy in của điểm cũ. Chạy THẬT phần dò của 27-in-ngam.js.
 * Chốt: chưa dò xong điểm đang chọn thì không sẵn sàng in ngầm, dò xong thì tuyến đúng điểm đang chọn. In JSON. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var src = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/27-in-ngam.js'), 'utf8');
var hen = [], goi = [];
var ctx = {
  console: console, setTimeout: setTimeout, document: {}, window: {}, toast: function () { },
  api: function (m, d) { goi.push(d.diem); return new Promise(function (ok) { hen.push(function () { ok({ da_bat: 1, tuyen: { tem: ['tem ' + d.diem] } }); }); }); }
};
vm.createContext(ctx); vm.runInContext(src, ctx);
ctx.inNoiQz = async function () { return 1; };
ctx.qz = { printers: { find: async function () { return ['Tem A', 'Tem B', 'Tem ']; } } };
function cho() { return new Promise(function (ok) { setTimeout(ok, 5); }); }
async function tra() { hen.shift()(); await cho(); }
function may() { return ctx.inSanSang('tem') ? ctx.inChonMay('tem') : ''; }
(async function () {
  var ra = {};
  ctx.inNgamDo(0, 'a'); ctx.inNgamDo(0, 'b');
  await tra(); ra.do_xong_diem_cu = may();
  await tra(); ra.do_xong_diem_moi = may();
  ctx.inNgamDo(0, 'a'); ra.vua_doi = may();
  ctx.inNgamDo(0, 'b'); ctx.inNgamDo(0, 'a'); await tra(); ra.doi_qua_doi_lai = [may(), hen.length];
  ctx.inNgamDo(); ra.khong_doi = [may(), hen.length];
  ctx.inNgamDo(0, ''); await tra(); ra.kho_khong_diem = [goi[goi.length - 1], ctx.IN_QZ.diem];
  process.stdout.write(JSON.stringify(ra));
})().catch(function (e) { console.error(e); process.exit(1); });
