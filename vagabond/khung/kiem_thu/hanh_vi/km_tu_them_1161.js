/* Ca kiểm HÀNH VI v1161 (anh Việt 28/12/2026): nút Máy tự thêm vào đơn đặt ở phiếu chương trình Khuyến mãi.
 * Chạy hàm thật của 13-khuyen-mai.js, dữ liệu giả. Chạy: node vagabond/khung/kiem_thu/hanh_vi/km_tu_them_1161.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var src = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '13-khuyen-mai.js'), 'utf8');
function cat(ten) { var a = src.indexOf('function ' + ten + '('); if (a < 0) throw new Error('Thiếu ' + ten); var c = src.slice(a), m = c.split('\n')[0]; return /\}\s*$/.test(m) ? m : c.slice(0, c.indexOf('\n}') + 2); }
var g = { h: String, posChipNut: function (a, c, on) { return '<button ' + a + (on ? ' class="on"' : '') + '>' + c + '</button>'; }, kmO: function (n, id, v) { return '<input id="' + id + '" value="' + (v || '') + '">'; } };
vm.createContext(g);
vm.runInContext((src.match(/^var KM_WEB_CACH = .*$/m) || [''])[0] + '\n' + ['kmLaTang', 'kmTuThem', 'kmHtmlTuThem', 'kmLyDoWeb'].map(cat).join('\n'), g);
var loi = [];
function la(ten, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) loi.push(ten + ': được ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
var co = function (k) { var x = g.kmHtmlTuThem(k); return [/data-kmtt/.test(x), /class="on"/.test(x), /id="kmTenQua"/.test(x), /Mỗi đơn một phần/.test(x), /Đủ bao nhiêu bộ/.test(x)]; };
la('Giảm giá món không có nút', g.kmHtmlTuThem({ cach_thuc: 'Giam gia mon', tu_them: 1 }), '');
la('Tặng món chưa bật', co({ cach_thuc: 'Tang mon', tu_them: 0 }), [true, false, false, false, false]);
la('Tặng món đang bật', co({ cach_thuc: 'Tang mon', tu_them: 1 }), [true, true, true, true, false]);
la('Mua X tặng Y đang bật', co({ cach_thuc: 'Mua X tang Y', tu_them: 1 }), [true, true, true, false, true]);
la('đổi sang cách thức khác thì không còn tự thêm', g.kmTuThem({ cach_thuc: 'Giam tong hoa don', tu_them: 1 }), false);
la('câu web', [g.kmLyDoWeb({ cach_thuc: 'Tang mon', tu_them: 0 }) !== '', g.kmLyDoWeb({ cach_thuc: 'Tang mon', tu_them: 1, kenh: '', quay: '' })], [true, '']);
/* v1168: ô Tổng số món quà nằm trong phiếu, đọc lại lúc lưu, chỉ hiện ở chương trình tặng món; danh sách và màn mùa đếm theo món. */
la('ô số món quà chỉ ở chương trình tặng', [/kmLaTang\(k\) \? kmO\('TỔNG SỐ MÓN QUÀ', 'kmSoQua', k\.so_qua_toi_da/.test(src), /k\.so_qua_toi_da = kmN\('kmSoQua'\)/.test(src)], [true, true]);
var src2 = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '11-khach-ca-hop-dong.js'), 'utf8'), a2 = src2.indexOf('function mvChuQua(');
g.money = String; g.mvNgay = String; vm.runInContext(src2.slice(a2, src2.indexOf('\n}', a2) + 2), g);
var chu = function (q) { return g.mvChuQua([q]).replace(/<[^>]+>/g, ''); };
la('màn mùa', [chu({ ten: 'Khăn', da: 25, so: 0, da_mon: 61, so_mon: 150, con: 1 }), chu({ ten: 'Khăn', da: 25, so: 150, da_mon: 25, so_mon: 0, con: 1 })], ['🎁 Khăn: 61/150 món, 25 đơn', '🎁 Khăn: 25/150 đơn']);
loi.forEach(function (x) { console.log('HỎNG ' + x); });
console.log(loi.length ? 'HỎNG' : 'ĐẠT');
process.exit(loi.length ? 1 : 0);
