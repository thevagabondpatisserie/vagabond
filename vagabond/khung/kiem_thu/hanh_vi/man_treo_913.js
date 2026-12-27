/* v913 (Test chấm công 20/12/2026): Phiếu yêu cầu sản xuất đứng mãi ở đồng hồ cát, không xem được đơn.
 *
 * Nạp THẬT render, vgbManHong, vgbDangCho, vgbCauManHong, vgbTheManHong (01-khung-app.js), errMsg
 * (03-kho-chung-tu.js), h (00-nen.js) và màn scrMRList (03-kho-chung-tu.js) vào DOM giả. Máy chủ giả
 * trả lỗi thiếu quyền như Frappe (403 PermissionError). Mã cũ: màn đứng ở khung chờ, không câu lỗi.
 *
 *   node man_treo_913.js [đường 01-khung-app.js] [đường 03-kho-chung-tu.js]     in JSON kết quả
 */
'use strict';
process.on('unhandledRejection', function () { });
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var khung = fs.readFileSync(process.argv[2] || path.join(BEP, '01-khung-app.js'), 'utf8');
var kho = fs.readFileSync(process.argv[3] || path.join(BEP, '03-kho-chung-tu.js'), 'utf8');
var nen = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8');

function cat(src, ten) {
  var i = src.indexOf('\nfunction ' + ten + '(');
  if (i < 0) i = src.indexOf('\nasync function ' + ten + '(');
  /* Mã cũ chưa có hàm: hàm rỗng để ca đỏ ở phép so, không ném lỗi. */
  if (i < 0) return 'function ' + ten + '() { return null; }\n';
  return src.slice(i + 1, src.indexOf('\n}\n', i) + 2);
}
function catMotDong(src, ten) {
  var i = src.indexOf('\nfunction ' + ten + '(');
  return src.slice(i + 1, src.indexOf('\n', i + 1) + 1);
}

var tai = dg.taiLieuGia();
var root = tai.createElement('div');
tai.body.appendChild(root);
var ctx = {
  document: tai, console: { error: function (a, b) { if (process.env.GO_LOI) process.stderr.write(String(b && b.stack || b) + '\n'); } }, Promise: Promise, JSON: JSON, String: String,
  setTimeout: setTimeout, S: { stack: [] }, VGB_SO_VE: 0, MASTER_NAP: null, mrFilter: { q: '', status: 'Tất cả', bep: 'Tất cả' },
  loiMayChu: null, soLanGoi: 0
};
ctx.frame = function (t, html) { root.innerHTML = '<div class="vh"><b>' + t + '</b></div><div class="vb" id="vgbBody">' + html + '</div>'; return tai.getElementById('vgbBody'); };
ctx.getList = function () {
  ctx.soLanGoi++;
  if (ctx.loiMayChu) return Promise.reject(ctx.loiMayChu);
  return Promise.resolve([]);
};
['startDraft', 'vnSt', 'dmy', 'shortWh', 'bepBadge', 'vgbKhop', 'scanBarcode'].forEach(function (k) { ctx[k] = function (x) { return String(x || ''); }; });
// v931: danh sách Phiếu yêu cầu sản xuất đọc thêm đơn event; máy chủ giả trả rỗng.
ctx.api = function () { return Promise.resolve({ rows: [] }); };
ctx.today = function () { return '2026-12-21'; };
ctx.srchBox = function (id) { return '<input id="' + id + '"><button id="' + id + 'scan"></button>'; };
vm.createContext(ctx); require('./loc_gon_that.js')(ctx);
vm.runInContext(catMotDong(nen, 'h') + cat(kho, 'errMsg') + cat(kho, 'bepMau') + kho.match(/\nvar BEPS = [^\n]*\n/)[0] + 'var MR_MO = null;' + cat(kho, 'scrMRList') + cat(kho, 'mrEvent') + cat(kho, 'mrEventCon') + cat(kho, 'mrDongEvent') +
  ['render', 'vgbDangCho', 'vgbCauManHong', 'vgbTheManHong', 'vgbManHong'].map(function (t) { return cat(khung, t); }).join('') +
  'this.__ham = { render: render, scrMRList: scrMRList, vgbDangCho: vgbDangCho };', ctx);
var ham = ctx.__ham;
var T = { key: 'Manufacture', title: 'Phiếu yêu cầu sản xuất' };

function loi403() {
  var e = new Error('Không đủ quyền thao tác');
  e.status = 403; e.exc_type = 'PermissionError';
  return e;
}
function cho() { return new Promise(function (ok) { setTimeout(ok, 5); }); }
function than() { var b = tai.getElementById('vgbBody'); return b ? b.innerHTML : ''; }

(async function () {
  var kq = {};
  /* 1. Đúng lời nhân viên báo: mở Phiếu yêu cầu sản xuất, máy chủ báo thiếu quyền. Mở qua go() như
     trang chủ: hàm bọc trả promise của màn. */
  ctx.loiMayChu = loi403();
  ctx.S.stack = [function () { return ham.scrMRList(T); }];
  ham.render();
  await cho();
  var b = than();
  kq.thieu_quyen = {
    con_dong_ho: b.indexOf('⏳') >= 0 ? 1 : 0,
    co_the_loi: b.indexOf('data-vgbmanhong') >= 0 ? 1 : 0,
    noi_quyen: b.indexOf('chưa có quyền xem mục này') >= 0 ? 1 : 0,
    co_nut_thu_lai: tai.querySelector('[data-vgbthulai]') ? 1 : 0
  };
  /* 2. Bấm Thử lại khi máy chủ đã ổn: màn vẽ lại danh sách thật. */
  ctx.loiMayChu = null;
  var n0 = ctx.soLanGoi, nut = tai.querySelector('[data-vgbthulai]');
  if (nut && nut.onclick) nut.onclick();
  await cho();
  kq.thu_lai = { goi_lai: ctx.soLanGoi - n0, het_the_loi: than().indexOf('data-vgbmanhong') < 0 ? 1 : 0, co_o_tim: tai.getElementById('mrq') ? 1 : 0 };
  /* 3. Hết giờ mạng (lỗi không có mã): vẫn có câu lỗi thật, không câu thiếu quyền. */
  ctx.loiMayChu = new Error('Máy chủ chưa trả lời sau 60 giây. Kiểm tra mạng rồi bấm lại');
  ham.render();
  await cho();
  kq.het_gio = { co_cau: than().indexOf('chưa trả lời sau 60 giây') >= 0 ? 1 : 0, khong_noi_quyen: than().indexOf('quyền') < 0 ? 1 : 0 };
  /* 4. Đã bấm sang màn khác trước khi lỗi về: không vẽ đè màn mới. */
  var traLoi;
  ctx.S.stack = [function () { ctx.frame('Cũ', '<div class="emp"><div class="e1">⏳</div></div>'); return new Promise(function (_, tc) { traLoi = tc; }); }];
  ham.render();
  ctx.S.stack = [function () { ctx.frame('Mới', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang tải...</div></div>'); return new Promise(function () { }); }];
  ham.render();
  traLoi(loi403());
  await cho();
  kq.da_sang_man_khac = { giu_man_moi: than().indexOf('Đang tải') >= 0 && than().indexOf('data-vgbmanhong') < 0 ? 1 : 0 };
  /* 5. Màn đã vẽ nội dung thật rồi mới có lỗi phụ: giữ nội dung, không che. */
  ctx.S.stack = [async function () { ctx.frame('Thật', '<div class="lst"><div class="li">Phiếu 1</div></div>'); await cho(); throw loi403(); }];
  ham.render();
  await cho(); await cho();
  kq.da_ve_that = { giu_noi_dung: than().indexOf('Phiếu 1') >= 0 && than().indexOf('data-vgbmanhong') < 0 ? 1 : 0 };
  /* 6. Phép thuần nhận khung chờ. */
  kq.dang_cho = [
    ham.vgbDangCho('<div class="emp"><div class="e1">⏳</div></div>'),
    ham.vgbDangCho('<div class="emp"><div class="e1">⏳</div><div class="e2">Đang gom việc của bạn...</div></div>'),
    ham.vgbDangCho('<div class="li">⏳ Chờ duyệt</div><button>Mở</button>'),
    ham.vgbDangCho('<div class="li">Phiếu 1</div>')
  ].map(function (x) { return x ? 1 : 0; }).join('');
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); });
