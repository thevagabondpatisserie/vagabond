/* Ca kiểm HÀNH VI v1309: Hẹn giao lại, Nhờ Sales kiểm lại tiền trên vận đơn và màn Đơn hàng.
 * Nạp thật 12-van-don.js, 63-don-dat-truoc.js (khung của mot_man_don_hang_1090.js), chỉ giả biên API. Dữ liệu giả. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var M = require('./mot_man_don_hang_1090.js');
var VD = { name: 'VD-B1', ma_don: 'B1', khach: 'Khách B1', sdt: '0900000001', trang_thai: 'Không giao được', ly_do_loi: 'Khách không nghe máy', kenh: 'Shipper nội bộ', dia_chi: '1 Đường Giả', tien_thu_ho: 500000, mon: [] };
async function moVd(vai, vd, cn) {
  var a = M.napApp(vai);
  vm.runInContext(fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/12-van-don.js'), 'utf8') + ';tdwVdCo = function () { return false; };', a.g);
  a.dap['client.get'] = Object.assign({}, VD, vd); a.dap['van_don.dau_chong_nham'] = cn;
  await a.g.reset(a.g.scrHome); a.g.go(function () { return a.g.scrVdView('VD-B1'); }); await M.nghi(); a.ghi();
  a.o = function (s) { var ds = a.tl.querySelectorAll(s); return ds[ds.length - 1] || null; };
  return a;
}
(async function () {
  var ra = {}, a = await moVd(['Sales User'], {}, { hen_lai: 1 });
  await a.bam(a.o('[data-va="henlai"]'));
  await a.bam(a.o('[data-hlok]')); ra.thieu_gio = [a.toast.pop(), a.ghi().length];
  a.o('#vdHlNgay').value = '2026-11-21';
  await a.bam(a.tl.querySelectorAll('[data-hlgio]').filter(function (x) { return x.getAttribute('data-hlgio') === '13h - 15h'; })[0]);
  await a.bam(a.o('[data-hlok]'));
  ra.hen = a.ghi().filter(function (x) { return /hen_giao_lai/.test(x[0]); }); ra.dong = !a.o('.sh');
  a = await moVd(['Sales User'], {}, { hen_lai: 0 }); ra.don_khac = !!a.o('[data-va="henlai"]');
  a = await moVd(['Shipper'], { trang_thai: 'Đang giao' }, {});
  ra.giao_thay = [!!a.o('[data-va="kiemtien"]'), !!a.o('[data-va="henlai"]')];
  await a.bam(a.o('[data-va="kiemtien"]')); ra.nho = a.ghi().filter(function (x) { return /kiem_tien/.test(x[0]); });
  var cho = { tien: { tt: 'cho', luc: '2026-11-20 09:15:00', boi: 'Người Giao', cu: 500000 } };
  a = await moVd(['Shipper'], { trang_thai: 'Đang giao' }, cho); ra.dang_cho = [!!a.o('[data-va="kiemtien"]'), !!a.o('[data-tiendung]'), /09:15/.test(a.o('[data-vdtien]').textContent)];
  a = await moVd(['Sales User'], { trang_thai: 'Đang giao' }, cho); await a.bam(a.o('[data-tiendung]')); ra.dung = a.ghi().filter(function (x) { return /kiem_tien/.test(x[0]); });
  a = await moVd(['Shipper'], { trang_thai: 'Đang giao', tien_thu_ho: 0 }, { tien: { tt: 'doi', cu: 500000 } }); ra.doi = /không thu tiền khách/.test(a.o('[data-vdtien]').textContent);
  a = M.napApp(['Sales User']);
  a.ds = [M.don('B1', 'xu', { trang_thai: 'Không giao được', ly_do_loi: 'x' }, { don_erp: 'B1' }), M.don('B2', 'xu', { trang_thai: 'Không giao được' }), M.don('E1', 'dang', { trang_thai: 'Đang giao', shipper: 'g', tien: { tt: 'cho' } })];
  await a.mo();
  var nut = async function (i) { return /data-sddviec="henlai"/.test(a.g.sddKhoiGiao(a.ds[i])); };
  ra.don_hang = [await nut(0), await nut(1), await nut(2), /nhờ kiểm lại tiền/.test(a.the('E1').textContent), /nhờ kiểm lại tiền/.test(a.the('B1').textContent)];
  a.g.sddLam(a.ds[0], 'henlai'); ra.mo_bang = !!a.tl.querySelector('#vdHlNgay');
  console.log(JSON.stringify(ra)); process.exit(0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
