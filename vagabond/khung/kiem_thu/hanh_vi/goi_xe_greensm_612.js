/* Ca kiểm HÀNH VI v612: màn Gọi xe dùng chung cho Ahamove và GreenSM.
 *
 * Anh Việt 26/10/2026: nối GreenSM thật. GreenSM bắt xem giá trước (giá gắn
 * mã fee_id có hạn), và còn ở môi trường thử thì giá là giá giả. Màn phải:
 *   - GreenSM đang thử: hiện cảnh báo, xem giá được, KHÔNG gọi xe được.
 *   - GreenSM thật: xem giá rồi gọi xe, gửi đúng loại xe và dịch vụ thêm đã tick.
 *   - Đổi xe hay dịch vụ thêm sau khi xem giá: giá cũ bỏ, phải xem lại.
 *   - Ahamove vẫn đi đúng ba cửa cũ.
 *   - Hộp "Book xe qua app" chọn GreenSM thì mở màn này, không book thẳng.
 *
 * Nạp THẬT hàm scrVdGoiXe từ 12-van-don.js vào DOM giả, máy chủ giả chỉ ghi
 * lời gọi. Mỗi ca bấm đúng chuỗi của Sales, không gọi hàm nội bộ "cho chắc"
 * (điều 15). Phần máy chủ (giữ bản giá, chặn môi trường thử) chạy thật ở
 * thu_greensm_612.py.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/goi_xe_greensm_612.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), VD = doc('12-van-don.js');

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
function layKhoi(src, dau, cuoi) {
  var i = src.indexOf(dau);
  if (i < 0) throw new Error('Khong thay ' + dau);
  var j = src.indexOf(cuoi, i);
  if (j < 0) throw new Error('Khong thay ' + cuoi);
  return src.slice(i, j);
}
var HAM = ['h', 'money', 'num'].map(function (t) { return layHam(NEN, t); }).join('\n') +
  layKhoi(VD, 'var VD_O_THAY = [', '/* Đơn chưa trả tiền');
var MAN = layKhoi(VD, 'var VD_GOI_XE = {', 'var VD_APPS = [');
/* Bảng chọn hãng và nhánh 'book' của màn chi tiết vận đơn, nạp nguyên văn. */
var PHU = VD.match(/var VD_PHU_NGOAI = .*/)[0] + '\n' + ['vdCxDiem', 'vdMoXe', 'vdChonXe', 'vdDiemNgan', 'vdDiemDiaChi', 'vdNapDiem'].map(function (t) { return layHam(VD, t); }).join('\n');
var BOOK = layKhoi(VD, "    if (k === 'book')", "\n");
var DIEM = [{ ma: 'SALES', ngan: 'Bếp 307/1', dia_chi: '1 Đường Bếp Giả' }, { ma: 'TCV', ngan: '9 Trần Cao Vân', dia_chi: '2 Đường Quầy Giả' }];

var DV_GSM = { dich_vu: [
  { id: 1878, ten: 'Express for partner', xe_may: true, addon: [{ id: 10, ten: 'Giao hàng tận tay' }] },
  { id: 2099, ten: 'Van Express', xe_may: false, addon: [] }], mac_dinh: 1878 };
var DV_AHA = { dich_vu: [{ id: 'SGN-BIKE', ten: 'Siêu Tốc', addon: [{ id: 'SGN-BIKE-FRAGILE', ten: 'Dễ vỡ', gia: 10000 }] }], mac_dinh: 'SGN-BIKE' };

function dungMoi(dangThu, them) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body;
  tai.body.children.push(khung);
  var goi = [], hoi = [], tin = [], sheetCb = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object,
    Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout,
    frame: function (t, html, o) {
      khung.innerHTML = html + ((o && o.footer) || ''); khung._nghe = {}; khung.onclick = null; that._t = t; return khung;
    },
    go: function (fn) { return fn(); },
    busy: function () {},
    toast: function (m) { tin.push(m); },
    baoTin: function (m) { tin.push('LOI ' + m); },
    xacNhan: function (m) { hoi.push(m); if (that._treXn) return new Promise(function (ok) { that._dongY = function () { ok(true); }; }); return Promise.resolve(true); },
    scrVdView: function () { that._ve = 'view'; },
    vtDiem: null, vdLogoApp: function () { return ''; }, vdApp: function () { return {}; },
    scrVdCuoc: function (n, k) { that._cuoc = [n, k]; },
    sheet: function (t, ops, cur, cb) { sheetCb.push({ t: t, ops: ops, cb: cb }); },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      if (duong === 'frappe.client.get') return Promise.resolve({ name: 'VD-1', ma_don: '91500', khach: 'Chị Lan', dia_chi: '208 Nguyễn Hữu Cảnh', diem_pickup: (them || {}).diem_pickup });
      if (duong === 'vagabond.van_don.ds_diem_pickup') return Promise.resolve(JSON.parse(JSON.stringify(DIEM)));
      if (duong === 'vagabond.van_don.gsm_dich_vu') return Promise.resolve(Object.assign({ dang_thu: dangThu }, JSON.parse(JSON.stringify(DV_GSM))));
      if (duong === 'vagabond.van_don.aha_dich_vu') return Promise.resolve(JSON.parse(JSON.stringify(DV_AHA)));
      // v616: GreenSM trả mã bản giá; mỗi lần hỏi là một mã mới (fee-1, fee-2...).
      if (duong === 'vagabond.van_don.gsm_bao_gia' && that._treGia) { that._soGia = (that._soGia || 0) + 1; var so = that._soGia; return new Promise(function (ok) { that._traGia = function () { ok({ tong: 123000, km: 6, dang_thu: dangThu, ma_gia: 'fee-' + so }); }; }); }
      if (duong === 'vagabond.van_don.gsm_bao_gia') { that._soGia = (that._soGia || 0) + 1; return Promise.resolve({ tong: 80000 + 1000 * (that._soGia - 1), km: 5.33, dang_thu: dangThu, ma_gia: 'fee-' + that._soGia }); }
      if (/bao_gia$/.test(duong)) return Promise.resolve({ tong: 80000, km: 5.33, dang_thu: dangThu });
      return Promise.resolve({});
    },
  };
  that.window = that;
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(PHU, that);
  vm.runInNewContext(MAN, that, { filename: '12-van-don.js#goi-xe' });
  return { g: that, tai: tai, khung: khung, goi: goi, hoi: hoi, tin: tin, sheetCb: sheetCb };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) {
  var x = JSON.stringify(a), y = JSON.stringify(b);
  if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y);
}
function tick() { return new Promise(function (r) { setTimeout(r, 5); }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function bam(el) { el.dispatchEvent(dg.suKien('click', {}, el)); }
function nut(m, id) { return m.tai.getElementById(id); }
function khoa(el) { return el.hasAttribute('disabled'); }
async function bamNut(m, id) { await nut(m, id).onclick(); await tick(); }
function cua(m, duong) { return m.goi.filter(function (x) { return x.duong === duong; }); }

async function mo(kenh, dangThu, them) {
  var m = dungMoi(dangThu, them);
  await m.g.scrVdGoiXe('VD-1', kenh);
  await tick();
  return m;
}

(async function () {
  console.log('v612 Gọi xe GreenSM: xem giá, gọi xe, môi trường thử');

  await ca('GreenSM đang chạy thử: có cảnh báo, xem giá được, nút Gọi xe khoá và bấm không gọi máy chủ', async function () {
    var m = await mo('GreenSM', true);
    bang('tiêu đề', m.g._t, 'Gọi xe GreenSM');
    dung('cảnh báo chạy thử', chu(m.khung).indexOf('GreenSM đang chạy thử') >= 0);
    dung('xe máy chọn sẵn', chu(m.khung.querySelectorAll('[data-dv="1878"]')[0]).indexOf('✓') >= 0);
    dung('Gọi xe khoá trước khi xem giá', khoa(nut(m, 'gxDat')));
    await bamNut(m, 'gxGia');
    bang('hỏi giá đúng cửa và tham số', cua(m, 'vagabond.van_don.gsm_bao_gia')[0].ts, { name: 'VD-1', service_id: 1878, diem_lay: 'SALES', addon_ids: '[]' });
    dung('hiện cước và chữ giá thử', chu(m.khung).indexOf('Cước: 80.000 đ') >= 0 && chu(m.khung).indexOf('giá thử') >= 0);
    dung('Gọi xe VẪN khoá ở môi trường thử', khoa(nut(m, 'gxDat')));
    await bamNut(m, 'gxDat');
    bang('không gọi book_xe', cua(m, 'vagabond.van_don.book_xe').length, 0);
    bang('không hỏi xác nhận', m.hoi.length, 0);
  });

  await ca('GreenSM thật: tick Giao hàng tận tay, xem giá, gọi xe gửi đúng xe và dịch vụ thêm', async function () {
    var m = await mo('GreenSM', false);
    dung('không có cảnh báo chạy thử', chu(m.khung).indexOf('đang chạy thử') < 0);
    bam(m.khung.querySelectorAll('[data-add="10"]')[0]);
    await bamNut(m, 'gxGia');
    bang('hỏi giá kèm add-on', cua(m, 'vagabond.van_don.gsm_bao_gia')[0].ts.addon_ids, '["10"]');
    dung('Gọi xe mở', !khoa(nut(m, 'gxDat')));
    await bamNut(m, 'gxDat');
    await tick();
    bang('hỏi xác nhận có số tiền', m.hoi, ['Gọi xe GreenSM cho đơn này, cước 80.000 đ?']);
    bang('book_xe đúng tham số', cua(m, 'vagabond.van_don.book_xe')[0].ts,
      { name: 'VD-1', kenh: 'GreenSM', service_id: 1878, requests_them: '["10"]', ma_gia: 'fee-1', diem_lay: 'SALES' });
    bang('về màn vận đơn', m.g._ve, 'view');
  });

  await ca('đổi loại xe hay dịch vụ thêm sau khi xem giá: bỏ giá cũ, khoá Gọi xe', async function () {
    var m = await mo('GreenSM', false);
    await bamNut(m, 'gxGia');
    dung('có giá', !khoa(nut(m, 'gxDat')));
    bam(m.khung.querySelectorAll('[data-add="10"]')[0]);
    dung('tick thêm: khoá lại', khoa(nut(m, 'gxDat')));
    dung('bảo bấm Xem giá', chu(m.khung).indexOf('Bấm Xem giá để GreenSM báo cước') >= 0);
    await bamNut(m, 'gxGia');
    bam(m.khung.querySelectorAll('[data-dv="2099"]')[0]);
    dung('đổi xe: khoá lại', khoa(nut(m, 'gxDat')));
    dung('đổi xe thì bỏ tick cũ', m.khung.querySelectorAll('[data-add][aria-checked="true"]').length === 0);
    await bamNut(m, 'gxGia');
    bang('lần hỏi sau theo xe mới', cua(m, 'vagabond.van_don.gsm_bao_gia')[2].ts, { name: 'VD-1', service_id: '2099', diem_lay: 'SALES', addon_ids: '[]' });
  });

  await ca('v616 (Codex #499 4395850127): xem giá hai lần thì Gọi xe gửi mã của bản giá đang hiện và hỏi xác nhận đúng cước đó', async function () {
    var m = await mo('GreenSM', false);
    await bamNut(m, 'gxGia');
    await bamNut(m, 'gxGia');
    dung('màn hiện cước lần sau', chu(m.khung).indexOf('Cước: 81.000 đ') >= 0);
    await bamNut(m, 'gxDat');
    await tick();
    bang('xác nhận đúng cước đang hiện', m.hoi, ['Gọi xe GreenSM cho đơn này, cước 81.000 đ?']);
    bang('gửi mã bản giá đang hiện', cua(m, 'vagabond.van_don.book_xe')[0].ts.ma_gia, 'fee-2');
  });

  await ca('v616 (Codex #499 4395961827): đang chờ giá mới thì không Gọi xe được; giá mới về khi hộp xác nhận đang mở thì vẫn gửi mã của cước đã xác nhận', async function () {
    var m = await mo('GreenSM', false);
    await bamNut(m, 'gxGia');
    // Chuỗi 1: bấm Xem giá lần nữa, giá chưa về.
    m.g._treGia = true;
    var cho = nut(m, 'gxGia').onclick();
    await tick();
    dung('đang hỏi giá thì Gọi xe khoá', khoa(nut(m, 'gxDat')));
    await nut(m, 'gxDat').onclick(); await tick();
    bang('bấm Gọi xe lúc đang hỏi giá: không hỏi xác nhận, không gọi máy chủ', [m.hoi.length, cua(m, 'vagabond.van_don.book_xe').length], [0, 0]);
    m.g._traGia(); await cho; await tick();
    // Chuỗi 2 (đúng chuỗi Codex): mở xác nhận ở cước đang hiện, giá mới về trong lúc hộp còn mở, rồi Đồng ý.
    m.g._treGia = true; m.g._treXn = true;
    var xn = nut(m, 'gxDat').onclick(); await tick();
    bang('xác nhận cước đang hiện', m.hoi[m.hoi.length - 1], 'Gọi xe GreenSM cho đơn này, cước 123.000 đ?');
    var cho2 = nut(m, 'gxGia').onclick(); await tick();
    m.g._traGia(); await cho2; await tick();
    m.g._dongY(); await xn; await tick();
    bang('gửi mã của cước đã xác nhận, không phải mã mới về', cua(m, 'vagabond.van_don.book_xe')[0].ts.ma_gia, 'fee-2');
  });

  await ca('Ahamove vẫn đi ba cửa cũ, không bị khoá vì cờ chạy thử của GreenSM', async function () {
    var m = await mo('Ahamove', false);
    bang('hỏi danh sách xe Ahamove', cua(m, 'vagabond.van_don.aha_dich_vu').length, 1);
    bam(m.khung.querySelectorAll('[data-add="SGN-BIKE-FRAGILE"]')[0]);
    await bamNut(m, 'gxGia');
    bang('báo giá Ahamove', cua(m, 'vagabond.van_don.aha_bao_gia')[0].ts,
      { name: 'VD-1', service_id: 'SGN-BIKE', diem_lay: 'SALES', requests_them: '["SGN-BIKE-FRAGILE"]' });
    await bamNut(m, 'gxDat');
    await tick();
    bang('gọi xe Ahamove', cua(m, 'vagabond.van_don.book_xe')[0].ts,
      { name: 'VD-1', kenh: 'Ahamove', service_id: 'SGN-BIKE', requests_them: '["SGN-BIKE-FRAGILE"]', ma_gia: '', diem_lay: 'SALES' });
  });

  await ca('v1360 chọn 9 Trần Cao Vân: bỏ giá cũ, hỏi giá và gọi xe đều gửi đúng điểm lấy', async function () {
    var m = await mo('GreenSM', false);
    bang('bếp chọn sẵn, hiện đủ hai điểm', m.khung.querySelectorAll('[data-gxlay]').map(function (x) { return [x.getAttribute('data-gxlay'), x.getAttribute('aria-pressed')]; }), [['SALES', 'true'], ['TCV', 'false']]);
    await bamNut(m, 'gxGia');
    bam(m.khung.querySelectorAll('[data-gxlay="TCV"]')[0]);
    dung('đổi điểm lấy: khoá Gọi xe', khoa(nut(m, 'gxDat')));
    dung('hiện địa chỉ quầy', chu(m.khung).indexOf('2 Đường Quầy Giả') >= 0);
    await bamNut(m, 'gxGia'); await bamNut(m, 'gxDat'); await tick();
    bang('điểm lấy khi hỏi giá', cua(m, 'vagabond.van_don.gsm_bao_gia')[1].ts.diem_lay, 'TCV');
    bang('điểm lấy khi gọi xe', cua(m, 'vagabond.van_don.book_xe')[0].ts.diem_lay, 'TCV');
  });

  await ca('v1360 đổi điểm lấy lúc hãng còn đang báo giá: giá cũ về sau không được nhận', async function () {
    var m = await mo('GreenSM', false);
    m.g._treGia = true;
    var cho = nut(m, 'gxGia').onclick(); await tick();
    bam(m.khung.querySelectorAll('[data-gxlay="TCV"]')[0]);
    m.g._traGia(); await cho; await tick();
    dung('không hiện cước của điểm cũ', chu(m.khung).indexOf('123.000') < 0);
    dung('Gọi xe vẫn khoá', khoa(nut(m, 'gxDat')));
  });

  await ca('v1360 đơn chở ra quầy: không để sẵn điểm lấy trùng đúng quầy đó', async function () {
    var m = await mo('GreenSM', false, { diem_pickup: 'SALES' });
    bang('điểm lấy chọn sẵn', m.khung.querySelectorAll('[data-gxlay][aria-pressed="true"]')[0].getAttribute('data-gxlay'), 'TCV');
  });

  await ca('v1360 chọn hãng: Ahamove mở màn gọi xe, Be, Grab, Green mở chỗ ghi cuốc, không hãng nào đặt thẳng', async function () {
    var m = dungMoi(false), mo2 = [];
    m.g.scrVdGoiXe = function (name, kenh) { mo2.push(['goi', kenh]); };
    m.g.scrVdCuoc = function (name, kenh) { mo2.push(['ghi', kenh]); };
    vm.runInNewContext('var k = "book", name = "VD-1"; (async function(){' + BOOK + '})()', m.g);
    await tick();
    var s = m.sheetCb[0];
    bang('đủ hãng', s.ops.map(function (o) { return o.value; }), ['GreenSM', 'BE', 'Grab', 'Ahamove', 'Lalamove']);
    for (var i = 0; i < s.ops.length; i++) await s.cb(s.ops[i]);
    bang('mở đúng chỗ', mo2, [['ghi', 'GreenSM'], ['ghi', 'BE'], ['ghi', 'Grab'], ['goi', 'Ahamove'], ['ghi', 'Lalamove']]);
    bang('không đặt thẳng', cua(m, 'vagabond.van_don.book_xe').length, 0);
  });

  console.log('\n' + ket.dat + ' ca đạt, ' + ket.hong + ' ca hỏng.');
  process.exit(ket.hong ? 1 : 0);
})();
