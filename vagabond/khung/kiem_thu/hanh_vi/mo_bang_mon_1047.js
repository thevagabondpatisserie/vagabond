/* v1047: bấm Thêm món thì bảng Chọn món mở NGAY, không chờ số còn và combo.
 *
 * Nạp cả tệp 09-tinh-tien-quay.js (posThemMon, posTaiSan, posSheetMon thật) vào DOM giả. Máy chủ giả
 * giữ lời đáp lại tới khi ca cho về, đúng cảnh mạng hay máy chủ khựng.
 *
 *   node mo_bang_mon_1047.js [đường 09-tinh-tien-quay.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '09-tinh-tien-quay.js');
var src = fs.readFileSync(TEP, 'utf8');
var COMBO = { name: 'CB1', ma_hang: 'KMCB1', ten: 'Combo thử', dung_duoc: 1, gia_combo: 100, tiet_kiem: 10,
  dong: [{ item_code: 'BANH1', so_luong: 1, gia_goc: 100 }] };

function dung(coMon) {
  var tai = dg.taiLieuGia(), cho = [], bao = [], ban = [];
  var P = dg.ElementGia.prototype;
  if (!P.getBoundingClientRect) P.getBoundingClientRect = function () { return { top: 0, bottom: 10 }; };
  var m = { document: tai, console: console, CFGBH: {}, setTimeout: function () { return 0; }, h: function (s) { return String(s == null ? '' : s); },
    money: function (s) { return String(s || 0); }, num: String, flt0: Number, toast: function (s) { bao.push(s); }, comboKhoa: function (x) { return x; },
    anhNho: function (u) { return u; }, anhNhoThe: function (u) { return '<img src="' + u + '">'; }, anhNhoTai: function () { }, busy: function (b) { ban.push(b); } };
  vm.createContext(m); vm.runInContext(require('./tim_chung.js'), m); vm.runInContext(src, m);
  Object.assign(m, { cfgBanHang: async function () { return m.CFGBH; }, posDoc: function () { }, posQuay: { ma: 'TCV' }, posDon: { mon: [], combo: [] },
    posNguonThuc: function () { return 'Tại chỗ'; }, go: function () { }, scrPosQuay: function () { },
    dsItemsCache: coMon === false ? null : [{ name: 'BANH1', item_name: 'Bánh một', standard_rate: 100 }, { name: 'KMCB1', item_name: 'Combo thử', standard_rate: 100 }],
    getList: function (dt) { return m.api('getList ' + dt); },
    api: function (ten) { return new Promise(function (ok, hong) { cho.push({ ten: ten, ok: ok, hong: hong }); }); } });
  function tra(ten, gt, loi) {
    var n = 0;
    cho.slice().forEach(function (x) { if (x.ten.indexOf(ten) >= 0) { cho.splice(cho.indexOf(x), 1); n++; if (loi) x.hong(new Error('mat mang')); else x.ok(gt); } });
    return n;
  }
  return { m: m, tai: tai, cho: cho, bao: bao, ban: ban, tra: tra };
}
function nghi() { return new Promise(function (r) { setImmediate(r); }); }
function dong(t) { var l = t.tai.body.querySelector('.shl'); return l ? l.querySelectorAll('.shi') : []; }
function chu(t) { var l = t.tai.body.querySelector('.shl'); return l ? l.innerHTML : ''; }
function bam(t, ma) { var l = t.tai.body.querySelector('.shl'), r = dong(t).filter(function (d) { return d.innerHTML.indexOf(ma) >= 0; }).slice(-1)[0]; l.onclick({ target: r }); }

(async function () {
  var kq = {}, t = dung();
  t.m.posThemMon(); await nghi();
  kq.mo_ngay = { dong: dong(t).length, dang_cho: t.cho.map(function (x) { return x.ten.split('.').pop(); }).sort() };
  bam(t, 'BANH1'); bam(t, 'KMCB1');
  kq.bam_khi_cho = { mon: t.m.posDon.mon.map(function (x) { return x.item_code + ':' + x.qty; }), bao: t.bao.slice() };
  t.tra('con_lai', { BANH1: 3 }); await nghi();
  kq.so_con_ve_truoc = { dong: dong(t).length, co_chip: chu(t).indexOf('còn 3') >= 0, combo_van_cho: t.cho.length };
  t.tra('ds_combo', { combo: [COMBO] }); await nghi();
  kq.combo_ve_sau = { dong: dong(t).length };

  /* Mở lần hai: dùng ngay số đã có, trong lúc hỏi số mới. Hỏi hỏng thì bỏ chip cũ. */
  t.tai.body.querySelector('#shXong').onclick();
  t.m.posThemMon(); await nghi();
  kq.lan_hai = { dong: dong(t).length, co_chip: chu(t).indexOf('còn 3') >= 0, hoi_lai: t.cho.length };
  t.tra('con_lai', null, true); await nghi();
  kq.hoi_hong = { dong: dong(t).length, co_chip: chu(t).indexOf('còn 3') >= 0 };
  /* Đóng bảng rồi lời đáp muộn mới về: không vẽ, không ném lỗi. */
  t.tai.body.querySelector('#shXong').onclick();
  t.tra('ds_combo', { combo: [] }); await nghi();
  kq.ve_muon = { bang_con: t.tai.body.querySelectorAll('.sh').length };

  /* Combo hỏng: bấm mã combo thì máy tải lại, không nói "chưa có cấu hình". */
  var c = dung();
  c.m.posThemMon(); await nghi();
  c.tra('ds_combo', null, true); await nghi();
  bam(c, 'KMCB1');
  kq.combo_hong = { bao: c.bao.slice(), hoi_lai: c.cho.filter(function (x) { return /ds_combo/.test(x.ten); }).length, mon: c.m.posDon.mon.length };

  /* Tải sẵn khi vẽ màn: gọi hai lần liền chỉ hỏi một lần mỗi nguồn; bấm Thêm món dùng chung lời gọi đang chờ. */
  var s = dung(false);
  if (s.m.posTaiSan) { s.m.posTaiSan(); s.m.posTaiSan(); }
  await nghi();
  var lan1 = s.cho.map(function (x) { return x.ten.split('.').pop(); }).sort();
  s.m.posThemMon(); await nghi();
  kq.tai_san = { lan1: lan1, sau_bam: s.cho.length, bao_dang_tai: s.ban.slice() };
  s.tra('getList Item', [{ name: 'BANH1', item_name: 'Bánh một', standard_rate: 100 }]); await nghi();
  s.tra('getList Item Barcode', []); await nghi(); await nghi();
  kq.tai_san.dong = dong(s).length; kq.tai_san.het_tai = s.ban.slice(-1)[0];
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { console.error(e); process.exitCode = 1; });
