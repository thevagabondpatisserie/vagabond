/* Ca kiểm HÀNH VI v794: phần thuần của màn Biến động nhân sự (94-nhan-su-them.js),
 * màn Phép đã dùng từ iPOS (86-chuyen-ho-so.js) và thẻ Gửi Phòng Nhân sự trên Bảng công
 * (90-bang-cong.js). Nạp THẬT các hàm đó từ nguồn bep/. Dữ liệu trong ca là dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/nhan_su_phan_2_794.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var assert = require('assert');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }

function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
function layBien(src, ten) {
  var dau = src.indexOf('var ' + ten + ' = ');
  if (dau < 0) throw new Error('Khong thay bien ' + ten);
  var het = src.indexOf('];', dau);
  return src.slice(dau, het + 2);
}

var NEN = doc('00-nen.js'), NST = doc('94-nhan-su-them.js'), CHS = doc('86-chuyen-ho-so.js'), BC = doc('90-bang-cong.js');
var ma = [layHam(NEN, 'h'), layHam(NEN, 'vgbChuan'), layHam(NEN, 'vgbKhop'),
  layBien(NST, 'BNS_TT'), layBien(NST, 'BNS_LOAI'), layBien(NST, 'BNS_KY'),
  layHam(NST, 'bdKy'), layHam(NST, 'bdLoc'), layHam(NST, 'bdGoi'),
  layBien(CHS, 'PDI_KQ'), layHam(CHS, 'pdiLoc'), layHam(CHS, 'pdiSo'), layHam(BC, 'bcThePns'),
  'function ccChip(t, m) { return "<span data-chip=\\"" + m + "\\">" + t + "</span>"; }'].join('\n');
var that = { Math: Math, JSON: JSON, String: String, Array: Array, Object: Object, RegExp: RegExp, Number: Number, Date: Date };
vm.createContext(that);
require('./loc_gon_that.js')(that);
vm.runInContext(ma, that);

var dat = 0;
function ca(ten, fn) { fn(); dat++; }

ca('bdKy: tháng này, tháng trước, sắp tới, cũ, qua năm', function () {
  assert.strictEqual(that.bdKy('2026-12-03', '2026-12-12'), 'thang');
  assert.strictEqual(that.bdKy('2026-12-20', '2026-12-12'), 'sap');
  assert.strictEqual(that.bdKy('2026-11-30', '2026-12-12'), 'truoc');
  assert.strictEqual(that.bdKy('2026-12-31', '2027-01-05'), 'truoc');
  assert.strictEqual(that.bdKy('2026-10-01', '2026-12-12'), 'cu');
  assert.strictEqual(that.bdKy('', '2026-12-12'), '');
});

var DONG = [
  { tt: 'Chờ duyệt', loai: 'Nghỉ việc', ngay: '2026-12-31', ho_ten: 'Nhân viên A', ten_bo_phan: 'Bếp', noi_dung: 'Nghỉ từ 31/12', ly_do: 'Chuyển nhà' },
  { tt: 'Chờ duyệt', loai: 'Thay đổi', ngay: '2026-12-01', ho_ten: 'Nhân viên B', ten_bo_phan: 'Quầy', noi_dung: 'Lương 6.000.000', ly_do: 'Tăng lương' },
  { tt: 'Đã áp dụng', loai: 'Thay đổi', ngay: '2026-11-15', ho_ten: 'Nhân viên C', ten_bo_phan: 'Bếp', noi_dung: 'Chức vụ', ly_do: '' }
];
ca('bdLoc: lọc ba hàng chip, ô tìm không dấu, bỏ một hàng để đếm', function () {
  assert.strictEqual(that.bdLoc(DONG, { tt: 'Chờ duyệt' }, '2026-12-12').length, 2);
  assert.strictEqual(that.bdLoc(DONG, { tt: 'Chờ duyệt', loai: 'Nghỉ việc' }, '2026-12-12').length, 1);
  assert.strictEqual(that.bdLoc(DONG, { ky: 'sap' }, '2026-12-12').length, 1);
  assert.strictEqual(that.bdLoc(DONG, { ky: 'truoc' }, '2026-12-12').length, 1);
  assert.strictEqual(that.bdLoc(DONG, { tim: 'bep' }, '2026-12-12').length, 2);
  assert.strictEqual(that.bdLoc(DONG, { tt: 'Chờ duyệt', loai: 'Nghỉ việc' }, '2026-12-12', 'tt').length, 1);
  assert.strictEqual(that.bdLoc(DONG, { tt: 'Đã huỷ' }, '2026-12-12', 'tt').length, 3);
  assert.strictEqual(that.bdLoc(null, {}, '2026-12-12').length, 0);
  assert.strictEqual(that.BNS_TT.length, 6);
});

ca('bdGoi: phiếu nghỉ chỉ gửi ngày, lý do; phiếu đổi bỏ ô trống, giữ số 0', function () {
  var n = that.bdGoi({ loai: 'Nghỉ việc', ngay_hieu_luc: '2026-12-31', ly_do: 'x', ngay_bao: '2026-12-01', luong: '9', chuc_vu: 'Bếp' });
  assert.deepStrictEqual(JSON.parse(JSON.stringify(n)), { ngay_hieu_luc: '2026-12-31', ly_do: 'x', ngay_bao: '2026-12-01' });
  var n2 = that.bdGoi({ loai: 'Nghỉ việc', ngay_hieu_luc: '2026-12-31', ly_do: 'x' });
  assert.ok(!('ngay_bao' in n2));
  var d = that.bdGoi({ loai: 'Thay đổi', ngay_hieu_luc: '2027-01-01', ly_do: 'y', luong: '7000000', chuc_vu: '', phu_cap: 0, bo_phan: '  ' });
  assert.deepStrictEqual(JSON.parse(JSON.stringify(d)), { ngay_hieu_luc: '2027-01-01', ly_do: 'y', luong: '7000000', phu_cap: 0 });
});

ca('pdiLoc, pdiSo: lọc kết quả nhập phép và chữ nửa ngày', function () {
  var ds = [{ kq: 'se_ghi', ho_ten: 'Nhân viên A', email: 'a@vi-du.vn' }, { kq: 'loi', ho_ten: 'Nhân viên B', email: 'b@vi-du.vn' }];
  assert.strictEqual(that.pdiLoc(ds, { kq: 'loi' }).length, 1);
  assert.strictEqual(that.pdiLoc(ds, { kq: 'loi' }, 'kq').length, 2);
  assert.strictEqual(that.pdiLoc(ds, { tim: 'a@vi' }).length, 1);
  assert.strictEqual(that.pdiSo(2.5), '2,5');
  assert.strictEqual(that.pdiSo(3), '3');
  assert.strictEqual(that.pdiSo(0), '0');
  assert.strictEqual(that.pdiSo(''), '');
  assert.strictEqual(that.PDI_KQ.length, 5);
});

ca('bcThePns: chưa khoá, đã khoá, thiếu email, tháng chạy thử, lượt gửi', function () {
  var a = that.bcThePns({ thang: '2026-12', ky: { khoa: 0, ban: 0 }, ngay_khoa_ky: 2, gui_luong_tu: '2027-01', co_email: 0, luot: [] });
  assert.ok(a.indexOf('ngày 2 tháng sau') >= 0);
  assert.ok(a.indexOf('Chưa có email Phòng Nhân sự') >= 0);
  assert.ok(a.indexOf('chạy thử song song iPOS') >= 0);
  assert.ok(a.indexOf('data-bcpnstai') < 0);
  var b = that.bcThePns({ thang: '2027-01', ky: { khoa: 1, ban: 2, luc: '2027-02-02 07:10', tu_dong: 1 }, ngay_khoa_ky: 2, gui_luong_tu: '2027-01', co_email: 1, ke_toan: 1, xem_tep: 1, gui_duoc: 1,
    luot: [{ ban: 2, lan: 1, tt: 'Đã gửi', mau: 'g', luc: '07:12', nhan: 'pns@vi-du.vn', so_nguoi: 5 }] });
  assert.ok(b.indexOf('Đã khoá bản 2') >= 0 && b.indexOf('máy tự khoá') >= 0);
  assert.ok(b.indexOf('chạy thử') < 0 && b.indexOf('Chưa có email') < 0);
  assert.ok(b.indexOf('data-bcpnstai') >= 0 && b.indexOf('data-bcpnsgui') >= 0);
  assert.ok(b.indexOf('data-chip="g"') >= 0);
  var c = that.bcThePns({ thang: '2027-01', ky: { khoa: 1, ban: 1 }, co_email: 1, ke_toan: 0, luot: [] });
  assert.ok(c.indexOf('data-bcpnsgui') < 0, 'người không phải Kế toán không thấy Gửi lại');
  var d = that.bcThePns({ thang: '2027-01', ky: { khoa: 0, ban: 1 }, ngay_khoa_ky: 0, co_email: 1, luot: [] });
  assert.ok(d.indexOf('Tự khoá đang tắt') >= 0);
  assert.strictEqual(that.bcThePns(null), '');
  var x = that.bcThePns({ thang: '2027-01', ky: { khoa: 1, ban: 1 }, co_email: 1, luot: [{ ban: 1, lan: 1, tt: 'Lỗi', mau: 'r', loi: '<b>x</b>' }] });
  assert.ok(x.indexOf('<b>x</b>') < 0, 'chữ lỗi phải được thoát');
});

console.log(dat + ' ca dat');
