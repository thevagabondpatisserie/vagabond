/* Ca HÀNH VI v1271: mã QR đã nhận tiền thì nhắc mở bill mới, đủ tiền thì cất mã QR ở tờ sau khi lưu,
 * chip Ngày hoá đơn cho bill ngày cũ ghi sổ bù. Nạp THẬT hàm của 09-tinh-tien-quay, 10-bill-quay. */
'use strict';
var assert = require('assert'), vm = require('vm'), c0 = require('./qr_474_chung'), dg = require('./dom_gia');
var POS = c0.doc('vagabond/public/js/bep/09-tinh-tien-quay.js'), BILL = c0.doc('vagabond/public/js/bep/10-bill-quay.js');
var tai = dg.taiLieuGia(), nhip = null, tra = null;
var g = { console: console, document: tai, money: String, h: function (s) { return String(s == null ? '' : s); },
  setInterval: function (f) { nhip = f; return 1; }, clearInterval: function () { nhip = null; }, posBillVua: null,
  api: function () { return Promise.resolve(tra); }, DS_MAU_HD: {}, tkChip: function () { return null; }, xhdCoNguoiMua: function () { return false; },
  posLaCk: function () { return false; }, flt0: function (v) { return parseFloat(v) || 0; },
  posSepayMa: 'QKTAAAAA', posSepayNhan: 0, posSepayGoiY: 0, posSepayNhieu: null };
c0.nap(g);
/* Đặt sau khi nạp: tài khoản mẫu, ảnh QR mẫu. */
g.posTkCk = function () { return { ten: 'TK mẫu', bank: 'MB', stk: '000' }; }; g.posQrUrl = function () { return 'data:image/svg+xml,x'; };
vm.runInContext(['posNhacMaCu', 'posKhoiQr', 'posQrSheet'].map(function (t) { return c0.ham(POS, t); }).concat([c0.ham(BILL, 'posChipBill')]).join('\n'), g);
(async function () {
  function khoi(nhan, tien) { g.posSepayNhan = nhan; return g.posKhoiQr('QKTAAAAA', tien, '', '', ''); }
  var k = khoi(0, 220000);
  assert(k.includes('<img') && !k.includes('data-macu'), 'chưa có tiền: có mã QR, không nhắc');
  k = khoi(275000, 275000);
  assert(!k.includes('<img') && k.includes('ĐÃ NHẬN ĐỦ') && !k.includes('data-macu'), 'đủ đúng số: cất mã QR, không nhắc');
  k = khoi(275000, 220000);
  assert(!k.includes('<img') && k.includes('data-macu') && k.includes('275000') && k.includes('220000'), 'giỏ đổi số sau khi nhận tiền: nhắc cả hai số');
  k = khoi(100000, 220000);
  assert(k.includes('<img') && k.includes('data-macu'), 'mới nhận một phần: vẫn cho quét, có nhắc');
  g.posSepayMa = 'QKTBBBBB';
  assert(!khoi(275000, 220000).includes('data-macu'), 'tiền của bill khác không nhắc sang bill này');

  g.posQrSheet('QKTAAAAA', 370000, 'HD-MAU', '', '', '');
  var anh = tai.body.querySelector('#qrsAnh');
  assert(anh, 'tờ QR có ảnh');
  tra = { nhan: 0, du: 0 }; await nhip();
  assert.notEqual(anh.style.display, 'none', 'chưa đủ tiền thì giữ mã');
  tra = { nhan: 370000, du: 1 }; await nhip();
  assert.equal(anh.style.display, 'none', 'đủ tiền thì cất mã');

  var chip = function (r) { return g.posChipBill(Object.assign({ docstatus: 1 }, r)); };
  assert(chip({ posting_date: '2026-12-31', vgb_ngay_ban: '2026-10-03' }).includes('Ngày hoá đơn 31/12/2026'), 'chip ngày hoá đơn');
  assert(!chip({ posting_date: '2026-12-31', vgb_ngay_ban: null }).includes('Ngày hoá đơn'), 'bill thường không có chip');
  assert(!chip({ posting_date: '2026-12-31', vgb_ngay_ban: '2026-12-31' }).includes('Ngày hoá đơn'), 'cùng ngày không có chip');
  console.log('PASS 1271');
})().catch(function (e) { console.error(e); process.exit(1); });
