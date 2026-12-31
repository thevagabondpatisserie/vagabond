/* v1292: hàm thật htkDatDiaChi, htkMoNhanQua, htkGhepAi của 97-hop-thu.js. Vào: JSON [[địa chỉ, ô sẵn có]...]; ra JSON. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var src = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js'), 'utf8');
function cat(ten) { var i = src.indexOf('\nfunction ' + ten + '('); if (i < 0) throw new Error(ten); return src.slice(i + 1, src.indexOf('\n}\n', i) + 3); }
var c = {}; vm.createContext(c); vm.runInContext(['htkDatDiaChi', 'htkMoNhanQua', 'htkGhepAi'].map(cat).join('\n'), c);
function don(p) { return Object.assign({ sdt: '0900000001', nguoi_nhan_la_nguoi_dat: 1, ten_nhan: '', sdt_nhan: '', tai_quay: 0 }, p || {}); }
function xem(p) { return [+p.nguoi_nhan_la_nguoi_dat, p.ten_nhan, p.sdt_nhan, p.dia_chi]; }
var kq = {};
kq.dc = JSON.parse(process.argv[2]).map(function (x) { var p = don(x[1]); c.htkDatDiaChi(p, x[0]); return xem(p); });
kq.qua = [[{}, [1]], [{}, [1, 0]], [{ ten_nhan: 'Thử Duyên', nguoi_nhan_la_nguoi_dat: 0 }, [0]], [{ sales_chon: ['nguoi_nhan_la_nguoi_dat'] }, [1]], [{ tai_quay: 1 }, [1]]].map(function (x) {
  var p = don(x[0]); x[1].forEach(function (b) { c.htkMoNhanQua(p, !!b); }); return +p.nguoi_nhan_la_nguoi_dat; });
var a = don({ dia_chi: '' }), da = c.htkGhepAi(a, { dia_chi: 'NN Thử Duyên 0900000002, 9 Đường Mẫu' });
var b = don({ dia_chi: '' }); c.htkGhepAi(b, { ten_nhan: 'Anh Nhận', sdt_nhan: '0900000003', dia_chi: '9 Đường Mẫu 0900000003' });
kq.ai = [da, xem(a), xem(b)];
console.log(JSON.stringify(kq));
