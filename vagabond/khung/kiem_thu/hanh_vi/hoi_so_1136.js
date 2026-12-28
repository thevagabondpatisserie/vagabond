/* v1136: hộp hỏi số là ô số một dòng, và dòng báo máy in của màn Nhận bánh. Nạp thật cả app vào trang giả
 * có DOM (Playwright không bắt buộc): promptSheet, nbMayIn chạy từ nguồn. In JSON kết quả. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var BEP = path.resolve(__dirname, '../../../public/js/bep');
var nen = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8'), nhan = fs.readFileSync(path.join(BEP, '31-nhan-banh.js'), 'utf8');
var i = nen.indexOf('function promptSheet('), ham = nen.slice(i, nen.indexOf('\n}\n', i) + 3);
var hop, o;
var ctx = {
  h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  setTimeout: function (f) { f(); }, Promise: Promise, shortWh: function (k) { return String(k).replace(' - TV', ''); }, navigator: { userAgent: '' },
  document: { body: { appendChild: function () { } }, createElement: function () {
    o = { value: '', chon: 0, focus: function () { }, select: function () { this.chon++; } };
    hop = { innerHTML: '', remove: function () { hop.go = 1; }, querySelector: function () { o.value = (/ value="([^"]*)"/.exec(hop.innerHTML) || [])[1] || ''; return o; } };
    return hop;
  } }
};
vm.createContext(ctx); vm.runInContext(ham + nhan, ctx);
function bam(nut) { hop.onclick({ target: { hasAttribute: function (a) { return a === nut; } } }); }
(async function () {
  var ra = {}, p;
  p = ctx.promptSheet('Số tem', 'Số tem cần in', 'so', 1);
  ra.so = [/<textarea/.test(hop.innerHTML), /<input[^>]*data-oso="tien"/.test(hop.innerHTML), o.value, o.chon]; o.value = '12';
  o.onkeydown({ key: 'Enter', preventDefault: function () { } }); ra.enter = [await p, hop.go];
  p = ctx.promptSheet('Tồn', '', 'so', 0); ra.so_0 = o.value; bam('data-n'); ra.huy = await p;
  p = ctx.promptSheet('OTP', 'Nhập 6 số', 'ma'); ra.ma = [/data-khong-ngan="mã xác nhận"/.test(hop.innerHTML), /data-oso/.test(hop.innerHTML)]; o.value = '012345'; bam('data-y'); ra.ma_tra = await p;
  p = ctx.promptSheet('Lý do', 'Vì sao'); ra.chu = [/<textarea[^>]*placeholder="Vì sao"/.test(hop.innerHTML), !!o.onkeydown]; bam('data-n'); await p;
  ctx.nb.diem = 'Kho A - TV';
  var noi = { co_may: 1, may_tem: 'HPRT', kho_tem: { rong: 40, cao: 30 }, noi_khac: [{ kho: 'Kho B - TV', manh: 'Brother' }] };
  function m(xong, co, may, ten, dt, n) { var k = ctx.nbMayIn(n || noi, xong, co, may, ten, dt); return [k.mau, k.chu, k.kho || '', k.qz || 0]; }
  ra.san_sang = m(1, 1, ['HPRT', 'Brother_QL_820NWB'], 'HPRT');
  ra.dang_do = m(0, 0, [], '');
  ra.nham_diem = m(1, 1, ['Brother_QL_820NWB'], null);
  ra.khong_thay = m(1, 1, ['EPSON'], null);
  ra.khong_qz = m(1, 0, [], '');
  ra.qz_tat_con_ten_cu = m(1, 0, ['Brother_QL_820NWB'], '');
  ra.dien_thoai = m(1, 0, [], '', true);
  ra.chua_khai = m(1, 0, [], '', false, { co_may: 0 });
  process.stdout.write(JSON.stringify(ra));
})().catch(function (e) { console.error(e); process.exit(1); });
