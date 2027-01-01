/* Ca kiểm HÀNH VI v1342 (anh Việt 01/01/2027): ô đơn khách đang xin đổi thì nhấp nháy, ghi luôn khách muốn gì, có dòng đếm đầu màn.
 * Nạp thật các tệp màn qua khung của mot_man_don_hang_1090.js, chỉ giả biên API. Dữ liệu giả. */
'use strict';
var M = require('./mot_man_don_hang_1090.js');
function nhay(tl, sel, o) { return tl.querySelectorAll(sel).filter(function (x) { return /xd-nhay/.test(x.className); }).map(function (x) { return x.getAttribute(o); }); }
(async function () {
  var ra = {}, a = M.napApp(['Sales User']), so = function () { return a.tl.querySelectorAll('[data-sddthe]').length; };
  var hai = [M.don('X1', 'gan', { xn: { k: 'xin_doi', nd: 'Giờ giao mới: <b>10:30', chu: 'Khách xin đổi giờ giao', luc: 'L1' } }), M.don('X2', 'gan', { xn: { k: 'da_hoi' } }), M.don('X3', 'dang', { trang_thai: 'Đang giao', xn: { k: 'dung_gio' } }), M.don('X4', 'gan', {})];
  a.ds = hai;
  await a.mo();
  ra.nhay = nhay(a.tl, '[data-sddthe]', 'data-sddthe');
  ra.nd = a.tl.querySelectorAll('[data-xdnd]').map(function (x) { return x.textContent; });
  ra.chip = a.the('X1').querySelector('[data-xdlac]').textContent;
  ra.dong = a.tl.querySelector('[data-sdddoi]').textContent; ra.du = so();
  await a.bam(a.tl.querySelector('[data-sdddoi]'));
  ra.loc = [so(), a.tl.querySelector('[data-sdddoi]').textContent, a.goi.length];
  await a.bam(a.tl.querySelector('[data-sdddoi]')); ra.bo = so();
  /* Đang lọc trạng thái, cờ, gõ tìm mà loại đơn xin đổi: bấm Xem vẫn phải ra đủ số đơn đã báo (Codex #1419). */
  ra.lech = [];
  for (var o of [{ tt: 'dang' }, { co: 'roi' }, { tim: 'khong co don nay' }]) {
    Object.assign(a.g.sdd, o); a.g.sddVeLai(); await M.nghi(); var co = function () { return !!a.the('X1'); }, truoc = co();
    await a.bam(a.tl.querySelector('[data-sdddoi]')); ra.lech.push([truoc, co(), so()]);
    await a.bam(a.tl.querySelector('[data-sdddoi]'));
  }
  /* Đang lọc mà đơn cuối vừa được sắp xếp: vẫn còn nút để thôi lọc, không kẹt ở danh sách trống. */
  await a.bam(a.tl.querySelector('[data-sdddoi]')); a.ds = [M.don('X1', 'gan', { xn: { k: 'da_xep' } }), M.don('X4', 'gan', {})];
  await a.g.reset(a.g.scrHome); a.g.go(a.g.scrSoDonDatTruoc); await M.nghi();
  ra.het = [so(), !!a.tl.querySelector('[data-sdddoi]')]; await a.bam(a.tl.querySelector('[data-sdddoi]'));
  ra.xep = [so(), !!a.tl.querySelector('[data-sdddoi]'), nhay(a.tl, '[data-sddthe]', 'data-sddthe')];
  /* Nhân viên giao hàng: màn Vận đơn. */
  a = M.napApp(['Shipper']);
  a.dap['van_don.danh_sach'] = [{ name: 'V1', ma_don: 'X1', khach: 'Khách', trang_thai: 'Đang giao', kenh: 'Shipper nội bộ', xn: hai[0].vdo.xn }, { name: 'V2', ma_don: 'X2', khach: 'Khách', trang_thai: 'Đang giao', kenh: 'Shipper nội bộ' }];
  await a.mo('scrVanDon');
  ra.giao = [nhay(a.tl, '[data-vd]', 'data-vd'), a.tl.querySelectorAll('[data-xdnd]').length, a.tl.querySelectorAll('[data-vd]').length];
  process.stdout.write(JSON.stringify(ra)); process.exit(0);
})().catch(function (e) { console.error(e && e.stack || e); process.exit(1); });
