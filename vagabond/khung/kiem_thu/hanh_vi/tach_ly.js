/* Ca kiểm HÀNH VI: tách riêng từng ly cùng món (quầy bar báo 31/12/2026).
 * Nạp THẬT các hàm của 09 và 10. Chạy: node vagabond/khung/kiem_thu/hanh_vi/tach_ly.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var Q = doc('09-tinh-tien-quay.js'), B = doc('10-bill-quay.js');
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) { if (src[j] === '{') sau++; else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); } }
}
var hop = [], g = { posDon: null, CFGBH: {}, POS_NHOM_NUOC: ['Trà'], posLaPhiGiao: function (m) { return m === 'PHI'; }, go: function (f) { hop.push(['ve']); }, scrPosQuay: 0, h: String, money: String,
  posMoGhiChuMon: function (j, mon) { hop.push(['ghi chú', mon[j].item_code, j]); }, posMoTuyChon: async function (j, mon) { hop.push(['đá đường', mon[j].item_code, j]); return g.tcRong ? false : undefined; } };
vm.runInNewContext(['posDongCong', 'posSlMon', 'posTachDuoc', 'posTachLy', 'posNutTach', 'posTachRoiChon'].map(function (t) { return layHam(Q, t); }).concat(['posLaNuoc', 'pbDongDan', 'pbChipPhieuHtml'].map(function (t) { return layHam(B, t); })).join('\n'), g);
function m(them) { return Object.assign({ item_code: 'NUTR01', qty: 2, rate: 65000, tc: [], gc: '' }, them || {}); }
var xong = 0;
async function ca(ten, f) { await f(); xong++; console.log('  DAT   ' + ten); }
(async function () {
  await ca('LỖI QUẦY BAR BÁO: hai ly cùng món, tách một ly ít ngọt: hai dòng riêng, tổng tiền giữ nguyên, sửa ly này không đụng ly kia', function () {
    var mon = [m(), m({ item_code: 'BA', qty: 1 })];
    assert.equal(g.posTachLy(mon, 0), 1);
    mon[1].tc.push('50% đường');
    assert.deepEqual(mon.map(function (x) { return [x.item_code, x.qty, x.tc.join()]; }), [['NUTR01', 1, ''], ['NUTR01', 1, '50% đường'], ['BA', 1, '']]);
    assert.equal(mon[0].rate, mon[1].rate);
  });
  await ca('Chọn lại món: cộng vào dòng chưa dặn gì; dòng đã dặn đường, dặn ghi chú hay của combo thì ra dòng mới; số trên bảng là tổng mọi dòng', function () {
    assert.equal(g.posDongCong([m({ tc: ['Ít đá'] }), m()], 'NUTR01'), 1);
    [{ tc: ['Ít đá'] }, { gc: 'ít ngọt' }, { combo: 'Bộ' }, { combo_tien: 0 }].forEach(function (x) { assert.equal(g.posDongCong([m(x)], 'NUTR01'), -1); });
    assert.equal(g.posSlMon([m(), m({ qty: 1, gc: 'x' }), m({ item_code: 'K' })], 'NUTR01'), 3);
  });
  await ca('Một ly, món trong combo, phí giao: không có nút tách và không tách được', function () {
    [{ qty: 1 }, { combo: 'Bộ' }, { combo_tien: 50000 }, { item_code: 'PHI' }].forEach(function (x) {
      var mon = [m(x)]; assert.equal(g.posNutTach(mon[0], 0), ''); assert.equal(g.posTachLy(mon, 0), -1); assert.equal(mon.length, 1);
    });
    assert(/data-tach="0"[\s\S]*Tách riêng 1 ly/.test(g.posNutTach(m(), 0)) && /Tách riêng 1 cái/.test(g.posNutTach(m({ item_code: 'BA' }), 0)));
  });
  await ca('Sửa bill: ly tách nhớ dòng gốc, không mang trùng tên dòng; tách tiếp từ ly tách vẫn nhớ gốc', function () {
    var mon = [m({ dong_goc: 'd1', qty: 3 })]; g.posTachLy(mon, 0);
    assert.deepEqual(mon.map(function (x) { return [x.dong_goc, x.tach_tu || '', x.qty]; }), [['d1', '', 2], ['', 'd1', 1]]);
    mon[1].qty = 2; g.posTachLy(mon, 1); assert.equal(mon[2].tach_tu, 'd1');
  });
  await ca('Bấm tách: món nước mở bảng đá đường của đúng ly mới; món không có tuỳ chọn, bánh thì mở ghi chú', async function () {
    hop.length = 0; await g.posTachRoiChon([m()], 0); assert.deepEqual(hop, [['ve'], ['đá đường', 'NUTR01', 1]]);
    hop.length = 0; g.tcRong = 1; await g.posTachRoiChon([m()], 0); assert.deepEqual(hop.slice(2), [['ghi chú', 'NUTR01', 1]]); g.tcRong = 0;
    hop.length = 0; await g.posTachRoiChon([m({ item_code: 'BA' })], 0); assert.deepEqual(hop, [['ve'], ['ghi chú', 'BA', 1]]);
  });
  await ca('Hàng nút khi sửa bill: bánh không có nút đá đường, combo không có nút; chip đã in không vượt số ly của dòng', function () {
    assert(/data-stc/.test(g.pbDongDan(m(), 0)) && !/data-stc/.test(g.pbDongDan(m({ item_code: 'BA' }), 0)));
    assert.equal(g.pbDongDan(m({ combo_tien: 1 }), 0), '');
    assert(/x1</.test(g.pbChipPhieuHtml(2, 1)));
  });
  await ca('Bảng giá điểm vừa đổi khi đang sửa bill: chỉ món thêm mới nhận giá mới, ly tách giữ giá đã chốt', async function () {
    var c = { posSua: { mon: [m({ dong_goc: 'd1' }), m({ dong_goc: '', tach_tu: 'd1', qty: 1 }), m({ qty: 1 })] }, POS_MA_PHI_GIAO: 'PHI', CFGBH: {}, cfgBanHang: async function () {}, posDocGiaChung: async function () { return {}; }, posDiemTheoQuay: function () { return { gia_rieng: { NUTR01: 70000 } }; }, toast: function () {} };
    vm.runInNewContext(layHam(Q, 'posSuaGiaVuaDoi'), c);
    assert.equal(await c.posSuaGiaVuaDoi({ message: 'Bảng giá của điểm vừa đổi' }, 'q'), true);
    assert.deepEqual(c.posSua.mon.map(function (x) { return x.rate; }), [65000, 65000, 70000]);
  });
  await ca('Hộp đá đường báo rõ khi món không có tuỳ chọn, để nút tách mở ghi chú thay', async function () {
    var c = { posCanTaiTc: function () { return false; }, posBayGio: function () { return 0; }, posNhomTc: function () { return []; }, POS_TC_MON: {}, POS_TC: [] };
    vm.runInNewContext(layHam(Q, 'posMoTuyChon'), c);
    assert.equal(await c.posMoTuyChon(0, [m()], function () {}, 'q'), false);
  });
  await ca('Quà ví và món tặng đi cùng ly đã tách: quà là dòng riêng, rút đúng phần quà còn lại, không đụng món khách mua', function () {
    var K13 = doc('13-khuyen-mai.js'), QUA = [{ item_code: 'NUTR01', qty: 1 }], c = { dsItemsCache: [], posGiaTang: function () { return 65000; } };
    vm.runInNewContext(layHam(Q, 'posDongCong') + layHam(K13, 'posThemMonTang') + layHam(K13, 'posBoQuaVi'), c);
    var sl = function () { return JSON.stringify(c.posDon.mon.map(function (x) { return [x.qty, (x.tc || []).join() || x.gc || '', x.qua || 0]; })); };
    var gio = function (mon, qua) { c.posDon = { mon: mon, quaVi: { ma: 'Q', them: qua || QUA } }; c.posThemMonTang(c.posDon.quaVi.them, 1); };
    /* Món tặng của chương trình thường vẫn cộng vào dòng chưa dặn như trước. */
    c.posDon = { mon: [m({ qty: 1 }), m({ qty: 1, tc: ['Ít đá'] })] }; c.posThemMonTang(QUA); assert.equal(sl(), '[[2,"",0],[1,"Ít đá",0]]');
    gio([m({ qty: 1 })]); assert.equal(sl(), '[[1,"",0],[1,"",1]]');
    assert.equal(g.posDongCong(c.posDon.mon, 'NUTR01'), 0); /* khách mua thêm không cộng vào dòng quà */
    c.posBoQuaVi(); assert.equal(sl(), '[[1,"",0]]');
    /* Thu ngân đã xoá dòng quà rồi mới bỏ mã: món khách mua còn nguyên. */
    gio([m({ qty: 1, gc: 'x' }), m({ item_code: 'BA', qty: 1 })]); c.posDon.mon.splice(2, 1); c.posBoQuaVi(); assert.equal(sl(), '[[1,"x",0],[1,"",0]]');
    /* Hai phần quà, tách ly rồi xoá một: chỉ rút phần còn lại; thêm một phần mua trên dòng quà thì giữ phần mua. */
    gio([m({ qty: 1 })], [{ item_code: 'NUTR01', qty: 2 }]); g.posTachLy(c.posDon.mon, 1); assert.equal(sl(), '[[1,"",0],[1,"",1],[1,"",1]]');
    c.posDon.mon.splice(1, 1); c.posDon.mon[1].qty = 2; c.posBoQuaVi(); assert.equal(sl(), '[[1,"",0],[1,"",0]]');
    /* Dòng quà có thêm phần mua, tách ly: dấu quà không nhân đôi. */
    gio([]); c.posDon.mon[0].qty = 2; g.posTachLy(c.posDon.mon, 0); assert.equal(sl(), '[[1,"",1],[1,"",0]]');
  });
  console.log(xong + ' ca dat, 0 ca hong');
})().catch(function (e) { console.error(e); process.exit(1); });
