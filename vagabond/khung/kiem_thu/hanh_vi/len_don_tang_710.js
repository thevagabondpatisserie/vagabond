/* v710 (Codex #645 P1): nút Kiểm lại và lên đơn tặng. Chạy hàm tqLenDon và tqGuiLenDon THẬT của
 * 34-crm-tang-qua.js, thay các hàm ngoài (hộp hỏi lại, lưu phiếu, gọi máy chủ) bằng bản ghi lại lời gọi.
 *
 * Bẫy cần chốt: phiếu Đang gửi mà lưu trước khi kiểm thì số điện thoại mới sửa được đem đi tìm đơn cũ,
 * tìm không thấy, hệ thống gửi đơn thứ hai. Nhánh thường thì ngược lại: phải lưu trước rồi mới lên đơn.
 *
 *   node len_don_tang_710.js [đường 34-crm-tang-qua.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '34-crm-tang-qua.js');
var src = fs.readFileSync(TEP, 'utf8');
function cat(ten) {
  var i = src.indexOf('\nasync function ' + ten + '(');
  if (i < 0) return '';
  return src.slice(i + 1, src.indexOf('\n}\n', i) + 2);
}

async function chay(phieu, dongY, luuDuoc, mayChu) {
  var goi = [];
  var ngoai = {
    hoiCo: function (tieuDe, cau, nut) { goi.push('hoi:' + nut); return Promise.resolve(dongY); },
    tqLuu: function (p) { goi.push('luu:' + p.sdt_nhan); return Promise.resolve(luuDuoc); },
    api: function (m, a) {
      goi.push('api:' + m + ':' + a.ma);
      return mayChu === 'loi' ? Promise.reject(new Error('Chờ một phút')) : Promise.resolve({ loi_nhan: 'Đã lên đơn 90003' });
    },
    busy: function () {}, toast: function (c) { goi.push('bao:' + c); }, errMsg: function (e) { return e.message; },
    dmy: function (x) { return String(x); }, tq: {}, scrTqSua: function () { goi.push('ve_lai'); }
  };
  var ten = Object.keys(ngoai);
  var ham = new Function(ten.join(','), cat('tqLenDon') + cat('tqGuiLenDon') + 'return tqLenDon;')
    .apply(null, ten.map(function (t) { return ngoai[t]; }));
  await ham({}, phieu);
  return { goi: goi, form: ngoai.tq.form || null };
}

(async function () {
  /* Phiếu trên màn đang mang số MỚI SỬA chưa lưu (0900000009); bản đã lưu của lần gửi đầu là số khác. */
  var dangGui = { name: 'TQV-THU-1', ten_khach: 'Anh Giả Định', don_trang_thai: 'Dang gui', sdt_nhan: '0900000009' };
  var thuong = { name: 'TQV-THU-2', ten_khach: 'Chị Giả Định', don_trang_thai: '', sdt_nhan: '0900000001', ngay_giao: '2026-12-16', khung_gio: '13h - 15h' };
  process.stdout.write(JSON.stringify({
    dang_gui: await chay(dangGui, true, true),
    dang_gui_khong_dong_y: await chay(dangGui, false, true),
    dang_gui_may_chu_loi: await chay(dangGui, true, true, 'loi'),
    thuong: await chay(thuong, true, true),
    thuong_luu_hong: await chay(thuong, true, false),
    thuong_khong_dong_y: await chay(thuong, false, true)
  }));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
