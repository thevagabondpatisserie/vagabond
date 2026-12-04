/* v714: bấm một việc Hồ sơ thanh toán trên màn Việc cần làm phải mở đúng màn, kể cả mã mới
 * APP-yymmdd-nnnnnn dùng chung dãy với phiếu chi (màn đứng ở đồng hồ cát 04/12/2026).
 * Chạy hàm THẬT vclLaPhieuChi, vclMo, payKhongCo, scrPayView; hàm ngoài thay bằng bản ghi.
 *
 *   node mo_ho_so_714.js     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function cat(tep, dau) {
  var src = fs.readFileSync(path.join(BEP, tep), 'utf8');
  var i = src.indexOf('\n' + dau);
  if (i < 0) throw new Error('không thấy ' + dau + ' trong ' + tep);
  return src.slice(i + 1, src.indexOf('\n}\n', i) + 2);
}

function dung(goi, mayChu) {
  var ngoai = {
    go: function (fn) { goi.push('go'); return fn(); },
    scrPayView: null, scrHoSoTTView: function (m) { goi.push('hoso:' + m); },
    frame: function (t, html) { goi.push('frame:' + t + ':' + (html.indexOf('⏳') >= 0 ? 'cho' : html.indexOf('⚠️') >= 0 ? 'loi' : 'khac')); },
    api: function (m, a) { goi.push('api:' + m + ':' + a.name); return mayChu(a); },
    h: function (x) { return String(x); }, errMsg: function (e) { return e && e.message; },
    getList: function () { goi.push('getList'); return Promise.resolve([]); }
  };
  var ten = Object.keys(ngoai);
  var f = new Function(ten.join(','), cat('02-trang-chu.js', 'function vclLaPhieuChi(') + cat('04-tao-phieu.js', 'function payKhongCo(') +
    'return { la: vclLaPhieuChi, khong: payKhongCo };').apply(null, ten.map(function (t) { return ngoai[t]; }));
  /* scrPayView thật, chỉ chạy tới chỗ rẽ (máy chủ trả phiếu thu thì dừng ở thông báo phiếu thu). */
  var pay = new Function(ten.concat(['payKhongCo']).join(','), cat('04-tao-phieu.js', 'async function scrPayView(') + 'return scrPayView;')
    .apply(null, ten.map(function (t) { return ngoai[t]; }).concat([f.khong]));
  return { la: f.la, khong: f.khong, pay: pay };
}

(async function () {
  var goi = [];
  var khongCo = function () { var e = new Error('Không tìm thấy Phiếu thu/chi APP-261203-000062'); e.exc_type = 'DoesNotExistError'; e.status = 404; return Promise.reject(e); };
  var a = dung(goi, khongCo);
  var nhan = function (x) { return a.la(x) ? 'phieu_chi' : 'ho_so'; };
  var kq = {
    nhan: {
      moi_co_o_0: nhan({ ma: 'APP-261203-000062', phieu_chi: 0 }),
      moi_co_o_1: nhan({ ma: 'APP-261203-000070', phieu_chi: 1 }),
      moi_co_o_chuoi: nhan({ ma: 'APP-261203-000070', phieu_chi: '1' }),
      moi_thieu_o: nhan({ ma: 'APP-261203-000062' }),
      cu_phieu_chi_thieu_o: nhan({ ma: 'APP-26-08-534' }),
      cu_ho_so_thieu_o: nhan({ ma: 'APP.26.08.027' }),
      rong: nhan(null)
    },
    khong: [a.khong({ exc_type: 'DoesNotExistError' }), a.khong({ status: 404 }), a.khong({ exc_type: 'PermissionError', status: 403 }), a.khong(new Error('Failed to fetch'))]
  };
  await a.pay('APP-261203-000062');
  kq.mo_ho_so_khi_khong_co_phieu = goi.slice();
  goi.length = 0;
  var b = dung(goi, function () { var e = new Error('Bạn không có quyền'); e.exc_type = 'PermissionError'; e.status = 403; return Promise.reject(e); });
  await b.pay('APP-261203-000070');
  kq.loi_khac_hien_chu = goi.slice();
  goi.length = 0;
  var c = dung(goi, function () { return Promise.resolve({ payment_type: 'Receive' }); });
  await c.pay('APP-261203-000070');
  kq.phieu_that_khong_lui = goi.slice();
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
