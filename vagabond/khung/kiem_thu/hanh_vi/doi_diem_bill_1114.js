/* Ca kiểm HÀNH VI v1114: danh sách bill Tạm tính trên màn Tính tiền và khối Đổi điểm tích lũy
 * trên bill Tạm tính (quầy báo 27/12/2026). Nạp THẬT các hàm của 00-nen, 01-khung-app,
 * 09-tinh-tien-quay, 10-bill-quay vào DOM giả, bấm đúng chuỗi của thu ngân.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/doi_diem_bill_1114.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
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
var NEN = doc('00-nen.js'), KHUNG = doc('01-khung-app.js'), POS = doc('09-tinh-tien-quay.js'), BILL = doc('10-bill-quay.js');
var MA = ['h', 'money', 'khachTrenDon'].map(function (t) { return layHam(NEN, t); })
  .concat(['kenhMaChuan', 'kenhMaTen', 'kenhMaKieu', 'kenhMaChu', 'kenhMaHtml', 'kenhMaGan', 'kenhMaLoi', 'diemDonHtml', 'diemDonGan', 'diemDonDem'].map(function (t) { return layHam(KHUNG, t); }))
  .concat(['posTamGom', 'posTamKhoi', 'posTamVe', 'posDemHomNay'].map(function (t) { return layHam(POS, t); }))
  .concat(['pbLaKhachChung', 'pbKhoiDiem', 'pbNoiDiem', 'pbKhoiTv', 'pbNoiTv', 'pbCauTraDiem'].map(function (t) { return layHam(BILL, t); }))
  .concat(["var POS_TAM_DAU = 5, posTamMo = false, posTamDs = null, posHomNayTxt = null, posQuay = { ma: 'TCV' };"]).join('\n');

var ket = { dat: 0, hong: 0 };
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function dung(mo, dk) { if (!dk) throw new Error(mo); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + (e && e.stack ? e.stack.split('\n').slice(0, 3).join('\n        ') : e)); }
}
function nghi() { return new Promise(function (r) { setTimeout(r, 5); }); }
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += ' ' + chu(c); }); return s.replace(/\s+/g, ' '); }

function moi(tra, o) {
  o = o || {};
  var tai = dg.taiLieuGia(), goi = [], tin = [], ve = [];
  var g = { document: tai, console: console, JSON: JSON, String: String, Object: Object, Promise: Promise, RegExp: RegExp, Math: Math, Number: Number, Array: Array,
    Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, setInterval: function () { return 1; }, clearInterval: function () {}, busy: function () {},
    toast: function (s) { tin.push(String(s)); }, confirmSheet: function () { return Promise.resolve(o.dongY !== false); },
    api: function (m, ts) { goi.push([m, ts]); var f = tra[m]; if (!f) return Promise.reject(new Error('api la: ' + m)); try { return Promise.resolve(f(ts)); } catch (e) { return Promise.reject(e); } } };
  vm.createContext(g); vm.runInContext(MA, g);
  var goc = tai.createElement('div'); tai.body.appendChild(goc);
  return { g: g, tai: tai, goc: goc, goi: goi, tin: tin, ve: ve, id: function (x) { return tai.getElementById(x); } };
}
function hd(ten, ban, khach, gio, tien, them) {
  return Object.assign({ name: ten, docstatus: 0, vgb_tam_tinh: 1, vgb_huy: 0, vgb_so_ban: ban, ten_tren_don: khach, creation: '2026-12-27 ' + gio + ':00', posting_date: '2026-12-27', grand_total: tien, custom_nguon: 'QR tại bàn' }, them || {});
}
var TT = { da_tru: 0, giam_diem: 0, dung_duoc: 1, toi_da: 90000, so_du: 120000, quy_doi: 1 };
var D = { name: 'HD-MAU-1', customer: 'CUST-0001', customer_name: 'Khách Mẫu', vgb_giam_diem: 0 };
async function moBill(tra, d, o) {
  var m = moi(tra, o);
  m.goc.innerHTML = m.g.pbKhoiDiem(m.g.pbLaKhachChung(d.customer) ? null : {}) + m.g.pbKhoiTv(d);
  m.g.pbNoiDiem(d, function () { m.ve.push(1); });
  await nghi();
  return m;
}

(async function () {
  await ca('màn Tính tiền hiện bill tạm tính: bill ngày trước trên cùng kèm ngày, rồi bàn chờ lâu nhất; bỏ bill đã chốt, đã huỷ, đã ghi sổ', async function () {
    var m = moi({ 'vagabond.ban_hang.pos_ds_bill': function () { return { bill: [
      hd('A', '8', 'Khách bàn 8', '19:10', 200000), hd('B', '5', 'Chị Mẫu', '18:05', 150000), hd('C', '1', '', '17:00', 9, { vgb_tam_tinh: 0 }),
      hd('D', '2', '', '17:01', 9, { vgb_huy: 1 }), hd('E', '3', '', '17:02', 9, { docstatus: 1 })],
    tam_cu: [hd('Z', '', 'Anh Mẫu', '21:40', 50000, { posting_date: '2026-12-26' })] }; } });
    m.goc.innerHTML = '<div id="posTamKhung"></div><div id="posHomNay"></div>';
    await m.g.posDemHomNay();
    var dong = m.goc.querySelectorAll('[data-tam]');
    bang('thứ tự', dong.map(function (x) { return x.getAttribute('data-tam'); }), ['Z', 'B', 'A']);
    dung('đầu thẻ: ' + chu(m.goc), chu(m.goc).indexOf('3 bill tạm tính chưa thu · 400.000 đ') >= 0);
    dung('ngày cũ', chu(dong[0]).indexOf('Từ ngày 26/12') >= 0 && chu(dong[0]).indexOf('Anh Mẫu') >= 0);
    dung('bàn và tên khách', chu(dong[1]).indexOf('Bàn 5 · Chị Mẫu') >= 0 && chu(dong[1]).indexOf('150.000 đ') >= 0);
    dung('không lặp số bàn: ' + chu(dong[2]), chu(dong[2]).indexOf('Khách bàn') < 0);
    bang('một lượt gọi', m.goi.length, 1);
  });
  await ca('khung danh sách không trùng id với nút Tạm tính ở chân màn: bấm bill không được thành lệnh in tạm tính', async function () {
    var id = POS.match(/id="(posTam[A-Za-z]*)"/g);
    bang('mỗi id một phần tử', id.slice().sort(), ['id="posTam"', 'id="posTamKhung"']);
    dung('nút chân màn vẫn là nút in', /<button class="btn gh" id="posTam"/.test(POS));
  });
  await ca('hết bill tạm tính thì ẩn; quá 5 bill thì gập, bấm xem cả thì đủ', async function () {
    var m = moi({});
    bang('ẩn', m.g.posTamKhoi([]), '');
    var ds = []; for (var i = 0; i < 12; i++) ds.push(hd('HD' + i, String(i), '', '18:1' + (i % 10), 1000));
    m.goc.innerHTML = m.g.posTamKhoi(ds);
    bang('gập', [m.goc.querySelectorAll('[data-tam]').length, chu(m.goc).indexOf('Xem cả 12 bill tạm tính') >= 0], [5, true]);
    m.goc.innerHTML = m.g.posTamKhoi(ds, true);
    bang('mở hết', m.goc.querySelectorAll('[data-tam]').length, 12);
  });
  await ca('đổi quầy trong lúc chờ: câu trả lời của quầy cũ không đè lên quầy đang đứng', async function () {
    var xong, m = moi({ 'vagabond.ban_hang.pos_ds_bill': function () { return new Promise(function (r) { xong = r; }); } });
    m.goc.innerHTML = '<div id="posTamKhung"></div><div id="posHomNay">cũ</div>';
    var p = m.g.posDemHomNay();
    vm.runInContext("posQuay = { ma: 'NVHTN' };", m.g);
    xong({ bill: [hd('A', '8', '', '19:10', 200000)] }); await p;
    bang('không vẽ', [m.goc.querySelectorAll('[data-tam]').length, chu(m.id('posHomNay')).trim()], [0, 'cũ']);
  });
  await ca('bill chưa gắn khách: chỉ đường gắn khách, không hỏi điểm', async function () {
    var m = await moBill({}, { name: 'HD-MAU-1', customer: 'Khách lẻ Online' });
    dung('có nút', !!m.id('pbDiemGan')); bang('không gọi máy chủ', m.goi.length, 0);
  });
  await ca('đổi điểm trọn chuỗi: mở, dùng tối đa, gửi mã, nhập mã, nạp lại cả bill; lúc xác nhận KHÔNG gửi số điểm', async function () {
    var m = await moBill({ 'vagabond.diem_otp.tinh_trang': function () { return TT; },
      'vagabond.diem_otp.xin_ma': function () { return { ok: 1, so_diem: 90000, so_tien: 90000, duoi_so: '3412', song_giay: 180, kenh: 'zalo' }; },
      'vagabond.diem_otp.xac_nhan': function () { return { ok: 1, so_diem: 90000, so_tien: 90000 }; } }, D);
    dung('số điểm', chu(m.id('pbDiem')).indexOf('120.000') >= 0 && chu(m.id('pbDiem')).indexOf('90.000') >= 0);
    m.id('pbDiemMo').onclick();
    m.id('pbdHetMuc').onclick();
    bang('điền tối đa', String(m.id('pbdDiemNhap').value), '90000');
    await m.id('pbdXinMa').onclick();
    bang('gửi mã', m.goi[1], ['vagabond.diem_otp.xin_ma', { so_diem: 90000, kenh: 'zalo', si_name: 'HD-MAU-1', tu_bill: 1 }]);
    dung('đuôi số', chu(m.id('pbDiem')).indexOf('3412') >= 0);
    m.id('pbdMaNhap').value = '246810';
    await m.id('pbdXacNhan').onclick();
    bang('xác nhận', m.goi[2], ['vagabond.diem_otp.xac_nhan', { ma: '246810', si_name: 'HD-MAU-1', tu_bill: 1 }]);
    bang('nạp lại bill', m.ve.length, 1);
  });
  await ca('vượt mức thì không gửi mã; mã sai thì báo câu của máy chủ, xoá ô, giữ lượt', async function () {
    var m = await moBill({ 'vagabond.diem_otp.tinh_trang': function () { return TT; },
      'vagabond.diem_otp.xin_ma': function () { return { ok: 1, so_diem: 5, so_tien: 5, duoi_so: '3412', song_giay: 180, kenh: 'zalo' }; },
      'vagabond.diem_otp.xac_nhan': function () { throw new Error('Mã không đúng. Còn 2 lần nhập.'); } }, D);
    m.id('pbDiemMo').onclick();
    m.id('pbdDiemNhap').value = '90001';
    await m.id('pbdXinMa').onclick();
    bang('chưa gửi', m.goi.length, 1);
    m.id('pbdDiemNhap').value = '5';
    await m.id('pbdXinMa').onclick();
    m.id('pbdMaNhap').value = '111111';
    await m.id('pbdXacNhan').onclick();
    bang('báo, xoá ô, không nạp lại', [m.tin[m.tin.length - 1], m.id('pbdMaNhap').value, m.ve.length], ['Mã không đúng. Còn 2 lần nhập.', '', 0]);
  });
  await ca('đang dùng điểm: có nút Bỏ dùng điểm, khối khách vẫn đổi, gỡ được và báo số điểm máy trả lại; không đồng ý thì không gọi', async function () {
    var tra = { 'vagabond.diem_otp.tinh_trang': function () { return Object.assign({}, TT, { da_tru: 40000, giam_diem: 40000, dung_duoc: 0 }); }, 'vagabond.diem_otp.go_luot_tru': function () { return { ok: 1, da_hoan: 40000 }; } };
    var d = Object.assign({}, D, { vgb_giam_diem: 40000 });
    var m = await moBill(tra, d);
    bang('khối khách', [!!m.id('pbTvDoi'), !!m.id('pbTvGo')], [true, true]);
    tra['vagabond.tich_diem_ban.gan_quay'] = function () { return { ok: 1, khach: '', tra_diem: 40000 }; };
    m.g.pbNoiTv(d, function () { m.ve.push('tv'); });
    await m.id('pbTvGo').onclick();
    await new Promise(function (r) { setTimeout(r, 0); });
    bang('báo trả điểm', m.tin[m.tin.length - 1], 'Đã gỡ khách, bill về khách chung. Máy đã trả lại 40.000 điểm cho khách, xem lại tổng tiền.');
    bang('không trả điểm thì không thêm câu', [m.g.pbCauTraDiem({ tra_diem: 0 }), m.g.pbCauTraDiem(null)], ['', '']);
    m = await moBill(tra, d);
    await m.id('pbdGoDiem').onclick();
    bang('gỡ', [m.goi[1], m.ve.length], [['vagabond.diem_otp.go_luot_tru', { si_name: 'HD-MAU-1', tu_bill: 1 }], 1]);
    m = await moBill(tra, d, { dongY: false });
    await m.id('pbdGoDiem').onclick();
    bang('không gọi', m.goi.length, 1);
  });
  /* Codex #1096: mở bill A, sang bill B, câu trả lời của A về muộn. */
  function doiBill(m, ten) {
    var d = Object.assign({}, D, { name: ten });
    m.goc.innerHTML = m.g.pbKhoiDiem({}) + m.g.pbKhoiTv(d);
    m.g.pbNoiDiem(d, function () { m.ve.push(ten); });
  }
  await ca('đọc điểm của bill A về sau khi đã sang bill B: không đè khối của B, bấm Bỏ dùng điểm chỉ gửi tên B', async function () {
    var xongA, m = await moBill({ 'vagabond.diem_otp.tinh_trang': function (ts) {
      return ts.si_name === 'HD-MAU-1' ? new Promise(function (r) { xongA = r; }) : Object.assign({}, TT, { da_tru: 7000, giam_diem: 7000, dung_duoc: 0 }); },
      'vagabond.diem_otp.go_luot_tru': function () { return { ok: 1, da_hoan: 1 }; } }, D);
    doiBill(m, 'HD-MAU-2'); await nghi();
    xongA(Object.assign({}, TT, { da_tru: 40000, giam_diem: 40000, dung_duoc: 0 })); await nghi();
    dung('vẫn là số của B: ' + chu(m.id('pbDiem')), chu(m.id('pbDiem')).indexOf('7.000') >= 0 && chu(m.id('pbDiem')).indexOf('40.000') < 0);
    await m.id('pbdGoDiem').onclick();
    bang('gửi B', m.goi[m.goi.length - 1], ['vagabond.diem_otp.go_luot_tru', { si_name: 'HD-MAU-2', tu_bill: 1 }]);
    bang('nạp lại B', m.ve, ['HD-MAU-2']);
  });
  await ca('gửi mã, trừ điểm của bill A về sau khi đã sang bill B: không vẽ ô mã của A lên B, không kéo về bill A, đồng hồ của A dừng', async function () {
    var xong = {}, cho = function (k) { return function () { return new Promise(function (r) { xong[k] = r; }); }; };
    var tra = { 'vagabond.diem_otp.tinh_trang': function () { return TT; }, 'vagabond.diem_otp.xin_ma': cho('ma'), 'vagabond.diem_otp.xac_nhan': cho('tru') };
    var MA_TRA = { ok: 1, so_diem: 500, so_tien: 500, duoi_so: '3412', song_giay: 180, kenh: 'zalo' };
    var m = await moBill(tra, D);
    m.id('pbDiemMo').onclick(); m.id('pbdDiemNhap').value = '500';
    var p = m.id('pbdXinMa').onclick();
    doiBill(m, 'HD-MAU-2'); await nghi();
    xong.ma(MA_TRA); await p;
    bang('B không có ô mã của A', [!!m.id('pbdMaNhap'), !!m.id('pbDiemMo')], [false, true]);

    m = await moBill(tra, D);
    var nhip = []; m.g.setInterval = function (f) { nhip.push(f); return nhip.length; };
    m.id('pbDiemMo').onclick(); m.id('pbdDiemNhap').value = '500';
    p = m.id('pbdXinMa').onclick(); xong.ma(MA_TRA); await p;
    m.id('pbdMaNhap').value = '246810';
    p = m.id('pbdXacNhan').onclick();
    doiBill(m, 'HD-MAU-2'); await nghi();
    m.id('pbDiemMo').onclick(); m.id('pbdDiemNhap').value = '500';
    var p2 = m.id('pbdXinMa').onclick(); xong.ma(MA_TRA); await p2;
    m.id('pbdDem').textContent = 'của B'; nhip[0]();
    bang('đồng hồ A không ghi lên B', m.id('pbdDem').textContent, 'của B');
    xong.tru({ ok: 1, so_diem: 500, so_tien: 500 }); await p;
    bang('không kéo về A', m.ve, []);
  });
  await ca('không đọc được điểm: có nút đọc lại; khách không dùng được điểm thì nói lý do', async function () {
    var lan = 0, m = await moBill({ 'vagabond.diem_otp.tinh_trang': function () { if (!lan++) throw new Error('mạng'); return Object.assign({}, TT, { dung_duoc: 0, vi_sao: 'Khách chưa đủ điểm, hoặc đơn nhỏ quá.' }); } }, D);
    await m.id('pbDiemThu').onclick(); await nghi();
    dung('lý do', chu(m.id('pbDiem')).indexOf('Khách chưa đủ điểm') >= 0);
  });
  console.log('\n' + ket.dat + ' ca đạt, ' + ket.hong + ' ca hỏng.');
  process.exit(ket.hong ? 1 : 0);
})();
