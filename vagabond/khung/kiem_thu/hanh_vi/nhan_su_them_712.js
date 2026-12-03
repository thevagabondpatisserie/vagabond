/* v712 Nhân sự bổ sung: chạy hàm THẬT của 94-nhan-su-them.js (ô tìm Cài đặt nhân sự, lọc bộ phận trên
 * báo cáo, nút Xuất Excel dùng chung) với các hàm ngoài thay bằng bản ghi lại lời gọi.
 *
 *   node nhan_su_them_712.js     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var src = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '94-nhan-su-them.js'), 'utf8');
function cat(dau) {
  var i = src.indexOf('\n' + dau);
  if (i < 0) throw new Error('không thấy ' + dau);
  return src.slice(i + 1, src.indexOf('\n}\n', i) + 2);
}
function catBien(ten) {
  var i = src.indexOf('\nvar ' + ten + ' = [');
  return src.slice(i + 1, src.indexOf('\n];\n', i) + 3);
}

async function xuat(mayChu) {
  var goi = [];
  var ngoai = {
    api: function (m, a) {
      goi.push('api:' + m + ':' + a.loai + ':' + a.tham_so);
      if (mayChu === 'loi') return Promise.reject(new Error('Màn này chỉ mở cho Kế toán và giám đốc.'));
      if (mayChu === 'rong') return Promise.resolve({});
      return Promise.resolve({ ten: 'bao-cao-nhan-su-2026-12.xlsx', tep: 'QUJD', so_dong: 4 });
    },
    bcTaiVe: function (ten, b64) { goi.push('tai:' + ten + ':' + b64); },
    toast: function (c) { goi.push('bao:' + c); }, errMsg: function (e) { return e.message; }
  };
  var ten = Object.keys(ngoai);
  var ham = new Function(ten.join(','), 'var nsXuatDang = 0;' + cat('async function nsXuat(') + 'return nsXuat;')
    .apply(null, ten.map(function (t) { return ngoai[t]; }));
  /* Bấm hai lần liền nhau: lần hai phải bị bỏ khi lần một chưa xong. */
  var a = ham('bao_cao', { thang: '2026-12', diem: '', loc: 'can' }), b = ham('bao_cao', {});
  await a; await b;
  await ham('nhan_vien', { nhom: '' });
  return goi;
}

(async function () {
  var go = function () {}, scrNsCaiDat = 1, scrQuyenNs = 1, scrKPICau = 1, scrXepLich = 1, nsgMoCdc = function () {};
  var NSG = new Function('go', 'scrNsCaiDat', 'scrQuyenNs', 'scrKPICau', 'scrXepLich', 'nsgMoCdc', catBien('NSG_NHOM') + 'return NSG_NHOM;')(go, scrNsCaiDat, scrQuyenNs, scrKPICau, scrXepLich, nsgMoCdc);
  var f = new Function(cat('function nsgBoDau(') + cat('function nsgLoc(') + cat('function bcnsLoc(') + 'var BCNS_TV_DAU = ' + (/var BCNS_TV_DAU = (\d+);/.exec(src) || [0, 'x'])[1] + ';' + src.slice(src.indexOf('function bcnsDau('), src.indexOf('\n', src.indexOf('function bcnsDau('))) + 'return {nsgLoc: nsgLoc, bcnsLoc: bcnsLoc, nsgBoDau: nsgBoDau, bcnsDau: bcnsDau};')();
  var nsgDem = new Function(cat('function nsgDem(') + 'return nsgDem;')();
  var rut = function (ds) { return ds.map(function (x) { return x.nhom.k + ':' + x.muc.length; }); };
  var bp = [{ ten: 'A', mau: 'r' }, { ten: 'B', mau: 'y' }, { ten: 'C', mau: 'g' }];
  process.stdout.write(JSON.stringify({
    nhom: NSG.map(function (n) { return n.k; }),
    thieu_chu: NSG.reduce(function (s, n) { return s + n.muc.filter(function (m) { return !m.t || !m.p || typeof m.mo !== 'function'; }).length; }, 0),
    co_hoa_hong_moi: NSG.some(function (n) { return n.muc.some(function (m) { return /Mức hoa hồng|Thưởng phụ trách/.test(m.t); }); }),
    tat_ca: rut(f.nsgLoc(NSG, '')).length,
    tim_khong_dau: rut(f.nsgLoc(NSG, 'nhac quen')),
    tim_co_dau: rut(f.nsgLoc(NSG, 'Nhắc quên')),
    tim_ten_nhom: rut(f.nsgLoc(NSG, 'quyen')),
    tim_d: rut(f.nsgLoc(NSG, 'diem lam')),
    tim_rong: rut(f.nsgLoc(NSG, 'khong co gi het')),
    loc_can: f.bcnsLoc(bp, 'can').map(function (x) { return x.ten; }),
    loc_on: f.bcnsLoc(bp, 'on').map(function (x) { return x.ten; }),
    loc_het: f.bcnsLoc(bp, '').length,
    dem: nsgDem(NSG, { chung: ['Thiếu email nhận', 'r'], ho_so: ['Dùng mặc định', 'g'], thu_viec: ['Dùng mặc định', 'g'], diem: ['Đã khai 2 điểm', 'g'],
      ca: ['Đã khai 3 ca', 'g'], cham: ['Nhắc quên chấm: tắt', 'g'], yc: ['Đã khai 2 loại', 'g'], bp: ['Chưa chọn', 'r'], quyen: ['Đã gán 1 tài khoản', 'g'] }),
    tv_gon: f.bcnsDau(new Array(60).fill({}), 0).length, tv_mo: f.bcnsDau(new Array(60).fill({}), 1).length,
    xuat_duoc: await xuat('duoc'), xuat_loi: await xuat('loi'), xuat_rong: await xuat('rong')
  }));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
