/* v1085: phiếu Đếm hôm nay, bấm Chốt phiếu là vào sổ luôn (anh Việt 26/12/2026).
 * Nạp THẬT 06-nhap-kho-kiem-ke.js; máy chủ giả chỉ trả dữ liệu và ghi lời gọi.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/dem_ngay_vao_so_1085.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var MAN = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '06-nhap-kho-kiem-ke.js'), 'utf8');
var CHOT = 'vagabond.kiem_ke.chot_dem_hang_ngay', LUU = 'frappe.client.save';

async function mo(tuGhi, traLoi, dongY, thieu) {
  var tai = dg.taiLieuGia(), khung = new dg.ElementGia('div');
  khung.parentNode = tai.body; tai.body.children.push(khung);
  var goi = [], toastDs = [], hoi = [], chon = [];
  var phieu = { name: 'KK-1', kho: 'Pastry - Nguyên liệu - TV', trang_thai: 'Đang kiểm', pham_vi: 'Tất cả', tu_ghi_so: tuGhi, dem_mu: 1,
    items: [{ name: 'a', item_code: 'M1', item_name: 'Bơ mẫu', dvt: 'Gram', so_luong: 9, da_dem: 1 }, { name: 'b', item_code: 'M2', item_name: 'Kem mẫu', dvt: 'Gram', so_luong: 0, da_dem: thieu ? 0 : 1 }] };
  var g = {
    document: tai, console: console, setTimeout: function () { return 0; }, clearTimeout: function () { }, Promise: Promise, Date: Date, Math: Math, JSON: JSON,
    S: { wh: [], me: {}, user: 'bep@vi-du.vn' }, COMPANY: 'TV', h: String, dmy: String, shortWh: String, shortDep: String, num: String, r3: Number, pad2: String, ymdOf: String, hmOf: String,
    hasRole: function () { return false; }, busy: function () { }, back: function () { }, reset: function () { },
    toast: function (m) { toastDs.push(m); }, errMsg: function (e) { return String(e && e.message || e); },
    loadMasters: async function () { }, getList: async function () { return []; }, srchBox: function () { return ''; }, inChunks: async function () { return []; },
    frame: function (t, html, o) { khung.innerHTML = html + ((o && o.footer) || ''); return khung; }, go: function (f) { return f(); },
    confirmSheet: async function (t, m) { hoi.push(t + ' | ' + m); return dongY[hoi.length - 1]; },
    chonSheet: async function (o) { chon.push(o); hoi.push(o.tieuDe); return dongY[hoi.length - 1]; },
    api: async function (d, ts) {
      goi.push({ d: d, ts: JSON.parse(JSON.stringify(ts || {})) });
      if (d === 'vagabond.kiem_ke.mo_phieu') return phieu;
      if (d === LUU) return ts.doc;
      if (d === CHOT) { var r = traLoi.shift(); if (r instanceof Error) throw r; return r; }
      return {};
    }
  };
  g.window = g;
  vm.runInNewContext(MAN, g, { filename: '06-nhap-kho-kiem-ke.js' });
  await g.scrKkDoc('KK-1');
  goi.length = 0;
  g.kk.dirty = 1; /* người đếm vừa gõ số, máy chưa kịp tự lưu */
  var nut = tai.getElementById('kkdone');
  if (!nut) throw new Error('không thấy nút Chốt phiếu');
  await nut.onclick();
  return { chot: goi.filter(function (x) { return x.d === CHOT; }).map(function (x) { return x.ts; }),
    luu: goi.filter(function (x) { return x.d === LUU; }).map(function (x) { return x.ts.doc.trang_thai; }), g: g, toast: toastDs, hoi: hoi, chon: chon,
    thuTu: goi.map(function (x) { return x.d; }).filter(function (d) { return d === LUU || d === CHOT; }) };
}
var dat = 0, hong = 0;
function bang(mo_, a, b) { a = JSON.stringify(a); b = JSON.stringify(b); if (a !== b) throw new Error(mo_ + ': được ' + a + ', mong ' + b); }
function chac(m, x) { if (!x) throw new Error(m); }
async function ca(ten, f) { try { await f(); dat++; } catch (e) { hong++; console.log('HONG ' + ten + '\n  ' + e.stack); } }

(async function () {
  await ca('chốt là gọi vào sổ, không tự chuyển Chờ duyệt', async function () {
    var m = await mo(1, [{ ok: 1, da_ghi: 1 }], [true]);
    bang('lưu số vừa gõ rồi mới chốt', m.thuTu, [LUU, CHOT]);
    bang('một lời gọi', m.chot, [{ name: 'KK-1' }]);
    bang('chỉ lưu số đếm', m.luu, ['Đang kiểm']);
    bang('báo', m.toast.slice(-1), ['Đã chốt, tồn kho đã cập nhật']);
    chac('nhắc món đang ghi 0', m.hoi[0].indexOf('trong kho hết sạch: Kem mẫu.') >= 0);
  });
  await ca('v1146: còn món chưa nhập số thì không chốt, không bỏ món khỏi phiếu', async function () {
    var m = await mo(1, [{ ok: 1, da_ghi: 1 }], [true], 1);
    bang('không hỏi, không gọi máy chủ', [m.hoi, m.chot], [[], []]);
    chac('báo món thiếu', /Còn 1 món chưa nhập số/.test(m.toast.join()));
    chac('không có nút bỏ món', m.g.kkRowHtml(m.g.kk.rows[1], 1, true).indexOf('data-x=') < 0);
    await m.g.kkDel(1);
    m.g.kk.rows = []; for (var i = 1; i <= 10; i++) m.g.kk.rows.push({ item_code: 'Z' + i, item_name: 'Món ' + i, so_luong: 0, da_dem: 1 });
    await m.g.kkFinishNgay();
    chac('mười món ghi 0: nêu số lượng, ba tên đầu và số còn lại', m.hoi[0].indexOf('Đang ghi 0 (10 món), nghĩa là trong kho hết sạch: Món 1, Món 2, Món 3 và 7 món nữa.') >= 0);
    m.g.kk.rows.length = 2; m.hoi.length = 0;
    bang('món vẫn còn, không hỏi bỏ', [m.g.kk.rows.length, m.hoi.length], [2, 0]);
    var t = await mo(0, [], [true, true], 1);
    chac('phiếu lập tay còn nút bỏ món', t.g.kkRowHtml(t.g.kk.rows[1], 1, true).indexOf('data-x=') >= 0);
    await t.g.kkDel(1);
    bang('phiếu lập tay vẫn bỏ được', t.g.kk.rows.length, 1);
  });
  await ca('số lạ: hỏi lại, đồng ý thì gửi xác nhận', async function () {
    var m = await mo(1, [{ ok: 0, hoi: [{ ten: 'Bơ mẫu', sl: 9, dvt: 'Gram' }] }, { ok: 1, da_ghi: 1 }], [true, true]);
    bang('từng món một dòng trong danh sách cuộn, không nối vào lời hỏi', [m.chon[0].ds, m.chon[0].loi.indexOf('Bơ mẫu')], [[{ ten: 'Bơ mẫu', phu: '9 Gram' }], -1]);
    bang('hai lời gọi', m.chot, [{ name: 'KK-1' }, { name: 'KK-1', da_xac_nhan: 1 }]);
  });
  await ca('số lạ mà người đếm quay lại sửa: không gửi xác nhận', async function () {
    var m = await mo(1, [{ ok: 0, hoi: [{ ten: 'Bơ mẫu', sl: 9, dvt: 'Gram' }] }], [true, false]);
    bang('một lời gọi', m.chot.length, 1); bang('không báo đã chốt', m.toast.filter(function (x) { return /Đã chốt/.test(x); }), []);
  });
  await ca('chưa vào sổ được: nói rõ số đếm đã lưu và lý do', async function () {
    var m = await mo(1, [{ ok: 1, da_ghi: 0, ly_do: 'chưa có giá vốn' }], [true]);
    bang('báo', m.toast.slice(-1), ['Đã chốt, số đếm đã lưu. Chưa vào sổ được: chưa có giá vốn']);
  });
  await ca('phiếu lập tay: vẫn chuyển Chờ duyệt, không gọi cửa vào sổ', async function () {
    var m = await mo(0, [], [true]);
    bang('không gọi', m.chot, []); bang('chờ duyệt', m.luu.slice(-1), ['Chờ duyệt']);
  });
  await ca('v1185: đang đếm mù thì màn nhập số không nói gì về tồn trên máy', async function () {
    var m = await mo(1, [{ ok: 1, da_ghi: 1 }], [true]), g = m.g, r = { item_code: 'M1', ton_he_thong: 150, dvt: 'Cái' };
    bang('đang mù', [g.kkCauTon(r), g.kkCauTon({ ton_he_thong: 0 })], ['', '']);
    g.kk.mu = 0;
    bang('quản lý xem phiếu lập tay', [g.kkCauTon(r), g.kkCauTon({ ton_he_thong: 0 })], [' · máy đang có 150 Cái', ' · máy chưa có tồn']);
    var nhan = []; g.kkCountSheet = async function (t, l) { nhan.push(l); return null; };
    g.kk.mu = 1; g.kk.rows[0].ton_he_thong = 150;
    await g.kkPackAsk(0);
    chac('không lộ ở hộp đếm: ' + nhan, nhan.length === 1 && nhan[0].indexOf('máy') < 0);
  });
  await ca('Kho tổng: bộ phận Kho, người giữ kho sửa được; bếp chỉ xem', async function () {
    var m = await mo(1, [{ ok: 1, da_ghi: 1 }], [true]), g = m.g, T = 'Kho tổng 307 - TV';
    function voi(me) { g.S.me = me; return [g.kkCanEditWh(T), g.kkCanEditWh('Pastry - Nguyên liệu - TV')]; }
    bang('bộ phận Kho', voi({ bo_phan: 'Kho' }), [true, true]);
    bang('giữ kho', voi({ bo_phan: 'Vận hành', khoGiu: [T] }), [true, true]);
    bang('bếp', voi({ bo_phan: 'Bếp Pastry', khoGiu: ['Kho D1 - TV'] }), [false, true]);
  });
  console.log((hong ? 'HONG ' + hong + ' / ' : 'PASS ') + dat + ' ca');
  process.exit(hong ? 1 : 0);
})();
