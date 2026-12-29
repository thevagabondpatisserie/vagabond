/* v859: màn Kế hoạch mua hàng (cuối 70-gom-mua.js) và tóm tắt nhập Excel của phiếu Đề xuất
 * công thức (72). CHẠY THẬT các hàm thuần của app trong vm, dữ liệu giả.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/ke_hoach_mua_859.js
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
var SRC = fs.readFileSync(process.env.NGUON || path.join(BEP, '70-gom-mua.js'), 'utf8');
var SRC72 = fs.readFileSync(path.join(BEP, '72-de-xuat-cong-thuc.js'), 'utf8');

function layHam(src, ten) {
  var dau = src.indexOf('function ' + ten + '(');
  if (dau < 0) throw new Error('thieu ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error(ten);
}
function boDau(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd'); }
var g = {
  KHM: { d: { quyen: { mua: 1, du_ban: 1 }, mua: { da_dong: 0 } }, sua: {}, tab: 'nvl', loc: {}, tim: '' },
  h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  kl: function (v, d) { return (d === 'Gram' && v >= 1000) ? String(Math.round(v / 10) / 100).replace('.', ',') + ' kg' : String(v).replace('.', ',') + ' ' + d; },
  num: function (v) { return String(v); }, money: function (v) { return Number(v).toLocaleString('vi-VN'); },
  dmy: function (x) { var p = String(x).slice(0, 10).split('-'); return p[2] + '/' + p[1] + '/' + p[0]; },
  anhMon: function () { return ''; }, vgbChuan: boDau, vgbKhop: function (kho, q) { return boDau(kho).indexOf(q) >= 0; },
  window: { innerWidth: 390 }, Math: Math, Number: Number, String: String, Object: Object, isNaN: isNaN
};
vm.createContext(g);
require('./loc_gon_that.js')(g);
var NEN = require('fs').readFileSync(require('path').resolve(__dirname, '../../../public/js/bep/00-nen.js'), 'utf8');
['slDoc', 'slCham', 'slChuoi'].forEach(function (t) { vm.runInContext(layHam(NEN, t), g); });
['khmGiuSua', 'khmSoMua', 'khmTien', 'khmSeMua', 'khmDonViMua', 'khmChip', 'khmKhoaLoc', 'khmDsLoc', 'khmLoc', 'khmDocSo', 'khmSt', 'khmChips',
  'khmDsNhac', 'khmTomTatNhap', 'khmLaRong', 'khmDuocNhapDb', 'khmChuHao', 'khmChuCan', 'khmNutHao', 'khmTheNvl', 'khmTheDb', 'khmOTen', 'khmBang'].forEach(function (t) { vm.runInContext(layHam(SRC, t), g); });
vm.runInContext(layHam(SRC72, 'dxTomTatExcel'), g);

var ket = { dat: 0, hong: 0 };
function ca(ten, fn) {
  try { fn(); ket.dat++; console.log('  DAT   ' + ten); } catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function js(x) { return JSON.parse(JSON.stringify(x)); }
function nl(x) {
  return Object.assign({ ma: 'N1', ten: 'Bột mẫu', anh: '', can: 52300, ton: 12500, cho_ve: 0, cho_duyet: 0, thieu: 39800, dvt: 'Gram', dvt_mua: 'Bao', he_so: 25000,
    so_mua: 2, gia_mua: 462500, tien: 925000, trang_thai: 'thieu', dung_cho: ['Bánh dứa mẫu'] }, x);
}

ca('1. so mua: so go thang so may; mon da du khong vao yeu cau; chua co gia thi dem rieng, khong cong 0 d', function () {
  var d = { nvl: [nl({}), nl({ ma: 'N2', gia_mua: null, tien: null, so_mua: 3 }), nl({ ma: 'N3', trang_thai: 'du', thieu: 0, so_mua: 0 }), nl({ ma: 'N4', so_mua: 5 })] };
  var m = js(g.khmSeMua(d, { N1: 4, N3: 9, N4: 0 }));
  assert.deepStrictEqual(m.ds, [{ ma: 'N1', sl: 4, thieu: 39800 }, { ma: 'N2', sl: 3, thieu: 39800 }]);
  assert.strictEqual(m.tien, 4 * 462500);
  assert.strictEqual(m.chuaGia, 1);
  assert.strictEqual(g.khmTien(nl({ gia_mua: 0 }), {}), 0);
  assert.strictEqual(g.khmTien(nl({ gia_mua: null }), {}), null);
  assert.deepStrictEqual(js(g.khmGiuSua({ N1: 4, N3: 9, N9: 1, N4: null }, d)), { N1: 4 });
});

ca('2. chip trang thai moi dong, mau kem chu, khong dai qua 22 ky tu', function () {
  var c = function (tab, x) { return js(g.khmChip(tab, x)).map(function (y) { return y.c + ':' + y.t; }); };
  assert.deepStrictEqual(c('nvl', nl({})), ['r:Thiếu 39,8 kg']);
  assert.deepStrictEqual(c('nvl', nl({ gia_mua: null })), ['r:Thiếu 39,8 kg', 'w:Chưa có giá mua']);
  assert.deepStrictEqual(c('nvl', nl({ trang_thai: 'cho', thieu: 0 })), ['w:Đủ khi hàng về']);
  assert.deepStrictEqual(c('nvl', nl({ trang_thai: 'du', thieu: 0, gia_mua: null })), ['g:Đủ']);
  assert.deepStrictEqual(c('btp', { trang_thai: 'lam', lam: 63000, dvt: 'Gram', nhap: 1 }), ['w:Làm thêm 63 kg', 'w:Công thức còn nháp']);
  assert.deepStrictEqual(c('btp', { trang_thai: 'du', nhap: 0 }), ['g:Đủ tồn']);
  assert.deepStrictEqual(c('db', { co_du_ban: 0, cong_thuc: 'thieu' }), ['w:Chưa nhập dự bán', 'r:Chưa có công thức']);
  assert.deepStrictEqual(c('db', { co_du_ban: 1, du_ban: 0, cong_thuc: 'co' }), ['g:Đã nhập']);
});

ca('3. chip loc co dem, loc theo chip va o tim (ten, banh dung no, bo dau)', function () {
  var ds = [nl({}), nl({ ma: 'N2', ten: 'Đường mẫu', trang_thai: 'du', dung_cho: ['Bánh xoài mẫu'] }), nl({ ma: 'N3', ten: 'Sữa mẫu', trang_thai: 'cho' })];
  assert.deepStrictEqual(js(g.khmDsLoc('nvl', ds)).map(function (x) { return x.t + ' ' + x.n; }), ['Tất cả 3', 'Còn thiếu 1', 'Đủ khi hàng về 1', 'Đủ 1']);
  assert.deepStrictEqual(js(g.khmDsLoc('db', [{ co_du_ban: 0 }, { co_du_ban: 1 }, { co_du_ban: 1 }])).map(function (x) { return x.t + ' ' + x.n; }), ['Tất cả 3', 'Chưa nhập 1', 'Đã nhập 2']);
  assert.deepStrictEqual(g.khmLoc('nvl', ds, 'thieu', '').map(function (x) { return x.ma; }), ['N1']);
  assert.deepStrictEqual(g.khmLoc('nvl', ds, '', 'duong').map(function (x) { return x.ma; }), ['N2']);
  assert.deepStrictEqual(g.khmLoc('nvl', ds, '', 'banh xoai').map(function (x) { return x.ma; }), ['N2']);
  assert.deepStrictEqual(g.khmLoc('nvl', ds, 'du', 'bot'), []);
});

ca('4. doc o so: trong la null, sai la NaN, du ban nhan 1.300, so mua nhan 2,5', function () {
  assert.strictEqual(g.khmDocSo(''), null);
  assert.strictEqual(g.khmDocSo('  '), null);
  assert.strictEqual(g.khmDocSo('1.300', true), 1300);
  assert.strictEqual(g.khmDocSo('0', true), 0);
  assert.strictEqual(g.khmDocSo('2,5'), 2.5);
  assert.ok(isNaN(g.khmDocSo('-3')));
  assert.ok(isNaN(g.khmDocSo('abc', true)));
  assert.ok(isNaN(g.khmDocSo('1e5')));
});

ca('5. don vi mua noi ro mot don vi bang bao nhieu; the dien thoai co o so mua chi cho mon thieu va nguoi co quyen mua', function () {
  assert.strictEqual(g.khmDonViMua(nl({})), 'Bao 25 kg');
  assert.strictEqual(g.khmDonViMua(nl({ dvt_mua: 'Gram', he_so: 1 })), 'Gram');
  var the = g.khmTheNvl(nl({}));
  assert.ok(the.indexOf('data-khmsl="N1"') > 0 && the.indexOf('Thiếu 39,8 kg') > 0 && the.indexOf('925.000 đ') > 0);
  assert.ok(g.khmTheNvl(nl({ trang_thai: 'du', thieu: 0 })).indexOf('data-khmsl') < 0);
  /* v881: nut hao so che tren the, chu doi theo so; co hao thi noi ro phep cong. */
  assert.ok(the.indexOf('data-khmhao="N1"') > 0 && the.indexOf('Thêm hao sơ chế') > 0 && the.indexOf('Kho tổng có') > 0);
  var theHao = g.khmTheNvl(nl({ can: 1000, hao: 10, can_hao: 1100 }));
  assert.ok(theHao.indexOf('Hao sơ chế 10%') > 0 && theHao.indexOf('+ hao 10% = 1,1 kg') > 0, theHao);
  assert.ok(g.khmChuHao({ hao: 12.5 }).length <= 22);
  g.KHM.d.quyen.mua = 0;
  assert.ok(g.khmTheNvl(nl({})).indexOf('data-khmsl') < 0);
  assert.ok(g.khmTheNvl(nl({})).indexOf('data-khmhao') < 0, 'khong co quyen mua thi khong co nut hao');
  g.KHM.d.quyen.mua = 1;
  assert.ok(g.khmTheNvl(nl({ ten: '<b>x</b>' })).indexOf('<b>x</b>') < 0, 'ten mon phai duoc thoat ky tu');
});

ca('6. du ban: mua da dong hoac khong co quyen thi o bi khoa; bang man rong co du cot va o nhap', function () {
  var x = { ma: 'BASS1', ten: 'Bánh dứa mẫu', anh: '', la_hop: 0, co_du_ban: 1, du_ban: 0, du_ban_luc: '2026-12-16 10:00:00', du_ban_boi: 'Nhân viên mẫu', da_lam: 4, tu_hop: 6, can_lam: 2, cong_thuc: 'co' };
  assert.ok(g.khmTheDb(x).indexOf('value="0"') > 0, 'du ban 0 da nhap phai hien 0, khong hien o trong');
  assert.ok(g.khmTheDb(Object.assign({}, x, { co_du_ban: 0, du_ban: null })).indexOf('value=""') > 0);
  assert.ok(g.khmTheDb(x).indexOf(' disabled') < 0);
  g.KHM.d.mua.da_dong = 1;
  assert.ok(g.khmTheDb(x).indexOf(' disabled') > 0);
  g.KHM.d.mua.da_dong = 0; g.KHM.d.quyen.du_ban = 0;
  assert.ok(g.khmTheDb(x).indexOf(' disabled') > 0);
  g.KHM.d.quyen.du_ban = 1;
  var b = g.khmBang('nvl', [nl({}), nl({ ma: 'N2', trang_thai: 'du', thieu: 0 })]);
  assert.strictEqual((b.match(/<th[ >]/g) || []).length, 11);
  assert.ok(b.indexOf('Hao sơ chế') > 0 && b.indexOf('Tồn Kho tổng') > 0 && b.indexOf('Tồn mọi kho') < 0);
  assert.strictEqual((b.match(/data-khmhao=/g) || []).length, 2, 'mon du cung sua duoc hao');
  assert.strictEqual((b.match(/data-khmsl=/g) || []).length, 1);
  assert.strictEqual((g.khmBang('db', [x]).match(/data-khmdb=/g) || []).length, 1);
  assert.strictEqual((g.khmBang('btp', [{ ma: 'K', ten: 'Kem mẫu', trang_thai: 'lam', can: 5000, ton: 1000, lam: 4000, me: 1000, so_me: 4, dvt: 'Gram', dung_cho: [] }]).match(/<th[ >]/g) || []).length, 7);
});

ca('7. loi nhac mot dong; tom tat tep Excel truoc khi dong y (du ban cu thanh moi, so mua, loi); tom tat tep cong thuc', function () {
  assert.deepStrictEqual(js(g.khmDsNhac({ chua_du_ban: ['a', 'b'], thieu_cong_thuc: [], cong_thuc_nhap: ['c'] })), ['2 bánh chưa có dự bán', '1 bánh tính theo công thức nháp']);
  assert.deepStrictEqual(js(g.khmDsNhac({})), []);
  var t = g.khmTomTatNhap({ du_ban: [{ ten: 'Bánh dứa mẫu', cu: null, moi: 1500 }, { ten: 'Bánh xoài mẫu', cu: 10, moi: 0 }], sua: { N1: 3 }, bo_qua: [], so_loi: 0 });
  assert.ok(t.indexOf('Bánh dứa mẫu: chưa nhập thành 1500') > 0 && t.indexOf('Bánh xoài mẫu: 10 thành 0') > 0 && t.indexOf('Số mua đổi 1 nguyên liệu') > 0);
  assert.ok(g.khmTomTatNhap({ du_ban: [], sua: {}, so_loi: 2, loi: ['Dòng 3: sai', 'Dòng 4: sai'] }).indexOf('2 dòng lỗi') === 0);
  assert.strictEqual(g.dxTomTatExcel({ du_lieu: { sizes: ['16', '18'], dong: [1, 2, 3] }, so_co_san: 2, so_moi: 1 }), '3 thành phần (2 mã có sẵn, 1 thành phần mới), 2 size');
});

console.log(ket.dat + ' dat, ' + ket.hong + ' hong');
process.exit(ket.hong ? 1 : 0);
