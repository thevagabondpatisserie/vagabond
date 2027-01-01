/* Ca kiểm HÀNH VI v1371: Lịch sử phân công trên Chi tiết vận đơn, kể cả vận đơn đã huỷ (Codex PR 1448). Nạp thật 12-van-don.js. Dữ liệu giả. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var M = require('./mot_man_don_hang_1090.js');
var VD = { name: 'VD-B1', ma_don: 'B1', khach: 'Khách B1', sdt: '0900000001', trang_thai: 'Chờ giao', kenh: 'Shipper nội bộ', dia_chi: '1 Đường Giả', tien_thu_ho: 0, mon: [] };
var CN = { hen_lai: 1, lan_gan: [{ luc: '2026-11-20 08:00', cau: 'Lập vận đơn, giao tận nơi', ai: '' }, { luc: '2026-11-20 09:00', cau: 'Phân công cho Người Giao', ai: 'Nhân viên A' }] };
async function moVd(tt, hong) {
  var a = M.napApp(['Sales User']);
  vm.runInContext(fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/12-van-don.js'), 'utf8') + ';tdwVdCo = function () { return false; };', a.g);
  a.dap['client.get'] = Object.assign({}, VD, { trang_thai: tt });
  a.dap['van_don.dau_chong_nham'] = hong ? null : CN;
  await a.g.reset(a.g.scrHome); a.g.go(function () { return a.g.scrVdView('VD-B1'); }); await M.nghi();
  var o = function (s) { var ds = a.tl.querySelectorAll(s); return ds[ds.length - 1] || null; }, ls = o('[data-vdlangan]');
  return hong ? [!!ls, !!o('[data-vdbuoc]')] : [!!ls && /Phân công cho Người Giao/.test(ls.textContent) && /Nhân viên A/.test(ls.textContent), !!o('[data-va="henlai"]')];
}
(async function () {
  console.log(JSON.stringify({ cho: await moVd('Chờ giao'), huy: await moVd('Huỷ'), hong: await moVd('Huỷ', 1) })); process.exit(0);
})().catch(function (e) { console.log('NO: ' + (e && e.stack || e)); process.exit(1); });
