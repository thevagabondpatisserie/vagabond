/* Ca kiểm HÀNH VI v839 (Codex #812 4941584984): bấm dòng Việc cần làm "Đợt tặng quà hết hạn,
 * chưa đóng" mở màn Đợt tặng quà, bấm dòng phiếu tặng quà thường vẫn mở phiếu.
 *
 * Cùng loại (dò chuỗi thay cho chạy thật), quét cả PR: màn Sao kê chưa có chứng từ vẽ dòng nguồn
 * tiền. NẠP THẬT vclMo của 02-trang-chu.js và scrSaoKeCho, skcNhanNhom của 21-ke-toan-khac.js vào
 * node (vm); máy chủ, khung màn và màn khác là bản giả ghi lại màn nào mở, HTML nào vẽ. Dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/viec_dot_tang_839.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var TC = fs.readFileSync(path.join(BEP, '02-trang-chu.js'), 'utf8');
function layHam(src, ten) {
  var m = new RegExp('(?:async )?function ' + ten + '\\(').exec(src);
  if (!m) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', m.index), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(m.index, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}

var dat = 0, hong = 0;
function la(nhan, duoc, mong) {
  var a = JSON.stringify(duoc), b = JSON.stringify(mong);
  if (a === b) { dat++; console.log('  DAT   ' + nhan); }
  else { hong++; console.log('  HONG  ' + nhan + '\n        duoc ' + a + '\n        mong ' + b); }
}

function moi() {
  var ghi = [];
  var ctx = {
    tq: {},
    go: function (f) { var r = f(); return r; },
    scrTqDot: function () { ghi.push({ man: 'dot' }); return 'dot'; },
    scrTqSua: function () { ghi.push({ man: 'phieu', ma: ctx.tq.form && ctx.tq.form.ma }); return 'phieu'; },
    console: console
  };
  vm.createContext(ctx); require('./loc_gon_that.js')(ctx);
  vm.runInContext(layHam(TC, 'vclMo'), ctx);
  return { ctx: ctx, ghi: ghi };
}

var a = moi();
a.ctx.vclMo({ loai: 'tang_qua', ma: 'DOT-MAU-2026', la_dot: 1, nhom: 'Đợt tặng quà hết hạn, chưa đóng' });
la('dòng nhắc đóng đợt mở màn Đợt tặng quà', a.ghi, [{ man: 'dot' }]);

var b = moi();
b.ctx.vclMo({ loai: 'tang_qua', ma: 'TQV-MAU-0001' });
la('dòng phiếu tặng quà thường vẫn mở đúng phiếu', b.ghi, [{ man: 'phieu', ma: 'TQV-MAU-0001' }]);

var c = moi();
c.ctx.vclMo({ loai: 'tang_qua', ma: 'TQV-MAU-0002', la_dot: 0 });
la('la_dot 0 không mở màn đợt', c.ghi, [{ man: 'phieu', ma: 'TQV-MAU-0002' }]);

/* ---- Sao kê chưa có chứng từ: dòng 🏷️ nguồn tiền ---- */
var KT = fs.readFileSync(path.join(BEP, '21-ke-toan-khac.js'), 'utf8');
async function veSaoKe(rows) {
  var ve = [];
  var ctx = {
    skcLoc: { chieu: '', nhom: '', so_ngay: 0, tim: '' }, skcKq: null, skcDaGan: {}, skcDaNap: {}, skcDaXong: {},
    api: async function (ham) { if (ham !== 'vagabond.sao_ke_cho.danh_sach') throw new Error(ham);
      return { rows: rows, so_dong: rows.length, moc: '2026-11-01', tong: {}, dem_chieu: {}, dem_nhom: [] }; },
    frame: function (td, html) { ve.push(html);
      return { querySelectorAll: function () { return []; }, addEventListener: function () {} }; },
    document: { getElementById: function () { return null; }, addEventListener: function () {} },
    h: function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;'); },
    money: function (n) { return String(n); }, hsNgayVn: function (d) { return String(d || ''); },
    kmHangChip: function (x) { return x; }, posChipNut: function (a, b) { return b; }, go: function () {}
  };
  ctx.S = {user: 'thu@example.invalid'}; ctx.window = ctx;
  vm.createContext(ctx); require('./loc_gon_that.js')(ctx);
  require('./quyen_o_that.cjs')(ctx);
  vm.runInContext(layHam(KT, 'scrSaoKeCho') + '\n' + layHam(KT, 'skcNhanNhom'), ctx);
  await ctx.scrSaoKeCho();
  return ve[ve.length - 1];
}

(async function () {
  var g = { name: 'BT-1', chieu: 'vao', tien: 1, ngay: '2026-12-14', nhan_ngan_hang: 'MB 0000', nhom: 'khac', ten_nhom: 'Chưa rõ', mo_ta: 'CK DW261200001' };
  var co = await veSaoKe([Object.assign({}, g, { nguon_tien: 'Đơn web DW-2612-00001' })]);
  la('dòng có nguồn tiền thì màn vẽ dòng 🏷️', co.indexOf('🏷️ Đơn web DW-2612-00001') >= 0, true);
  var khong = await veSaoKe([Object.assign({}, g, { nguon_tien: '' })]);
  la('không có nguồn tiền thì không vẽ dòng trống', khong.indexOf('🏷️') >= 0, false);
  console.log('\n' + dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
