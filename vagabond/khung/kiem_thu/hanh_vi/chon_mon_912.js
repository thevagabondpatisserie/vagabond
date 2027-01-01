/* v912 (nhân viên 18/12/2026 "thêm món 15-20 giây"): bảng Chọn món ở Tính tiền.
 *
 * Nạp THẬT posSheetMon (09-tinh-tien-quay.js) cùng hopGan và các hàm hộp của 00-nen.js vào DOM giả
 * (moi_truong_hop.js: bộ theo dõi DOM chạy sau đoạn mã như trình duyệt). Bấm dòng bằng chính
 * trình nghe lst.onclick, chạy hẹn giờ 130 ms như trên máy.
 *
 * Bẫy đã gặp:
 *   - mỗi lần bấm một món, bảng vẽ lại CẢ danh sách hàng trăm món (giao diện mới quét lại mọi dòng);
 *   - bộ theo dõi hộp gọi hopTenNutDong(hộp) cho TỪNG dòng thêm vào, mỗi lần quét cả hộp
 *     (bình phương số dòng).
 *
 *   node chon_mon_912.js [đường 00-nen.js] [đường 09-tinh-tien-quay.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var src = fs.readFileSync(process.argv[2] || path.join(BEP, '00-nen.js'), 'utf8') + '\n' +
  fs.readFileSync(process.argv[3] || path.join(BEP, '09-tinh-tien-quay.js'), 'utf8');
var mt = require('./moi_truong_hop.js').dung(src, ['vgbChuan', 'vgbKhop', 'posSheetMon'], {
  scanBarcode: function () { return Promise.resolve(null); },
  posNhomBay: function (ds) { var n = []; ds.forEach(function (x) { if (x.nhom && n.indexOf(x.nhom) < 0) n.push(x.nhom); }); return n; },
  posChipCon: function () { return ''; },
  money: function (n) { return String(n); },
  posNhomChon: ''
});
var tai = mt.tai, ham = mt.ham;
/* Bộ chọn hậu duệ của hopTenNutDong vượt sức DOM giả: hộp trả rỗng thay vì ném (moi_truong_hop.boQuaHauDue). */
var taoGoc = tai.createElement;
tai.createElement = function (t) { return require('./moi_truong_hop.js').boQuaHauDue(taoGoc.call(tai, t)); };
var SO = 30;

function moBang(coCombo, kmcb) {
  tai.querySelectorAll('.sh').forEach(function (o) { o.remove(); });
  mt.chayHen();
  var items = [], dem = {};
  for (var i = 0; i < SO; i++) items.push({ value: 'MON-' + i, label: 'Bánh mẫu ' + i, gia: 45000, nhom: 'Bánh', phu: '45.000 đ' });
  if (coCombo) items[0] = { value: '@CB@CB1', label: 'Combo mẫu', gia: 90000, nhom: 'Bánh', combo: { name: 'CB1' } };
  /* Codex #872: combo cố định chọn qua dòng mã hàng KMCB (dòng danh mục, không mang thuộc tính combo). */
  if (kmcb) items[0] = { value: 'KMCB001', label: 'Combo theo mã hàng', gia: 90000, nhom: 'Bánh' };
  ham.posSheetMon(items, function (o) {
    if (o.combo || /^KMCB/.test(o.value)) { dem['MON-1'] = (dem['MON-1'] || 0) + 1; dem[o.value] = (dem[o.value] || 0) + 1; return 1; }
    dem[o.value] = (dem[o.value] || 0) + 1; return dem[o.value];
  }, null, function (m) { return dem[m] || 0; });
  mt.chayHen();
  var ov = tai.querySelectorAll('.sh').slice(-1)[0];
  return { ov: ov, lst: ov.querySelector('.shl') };
}
function dong(lst) { return lst.querySelectorAll('.shi'); }

var kq = {};

/* 1. Bấm một món: chỉ dòng đó được vẽ lại, các dòng khác giữ nguyên phần tử cũ. */
var b = moBang(false);
var truoc = dong(b.lst);
b.lst.onclick({ target: truoc[3] });
mt.chayHen();
var sau = dong(b.lst);
kq.mot_mon = {
  so_dong: sau.length,
  dong_khac_giu: sau.filter(function (d, i) { return i !== 3 && d === truoc[i]; }).length,
  dong_bam_moi: sau[3] !== truoc[3] ? 1 : 0,
  dong_bam_ma: sau[3].getAttribute('data-i'),
  dong_bam_so: (sau[3].querySelector('b') || { textContent: '' }).textContent,
  thu_tu: sau.map(function (d) { return d.getAttribute('data-i'); }).join(',') === truoc.map(function (d) { return d.getAttribute('data-i'); }).join(',') ? 1 : 0
};
/* Bấm lần hai cùng dòng: số lên 2, vẫn chỉ dòng đó. */
b.lst.onclick({ target: sau[3] });
mt.chayHen();
var sau2 = dong(b.lst);
kq.lan_hai = { so: (sau2[3].querySelector('b') || { textContent: '' }).textContent, dong_khac_giu: sau2.filter(function (d, i) { return i !== 3 && d === sau[i]; }).length };

/* 2. Combo cộng số vào món thành phần: vẽ lại cả bảng để dòng thành phần hiện số. */
var c = moBang(true);
var t2 = dong(c.lst);
c.lst.onclick({ target: t2[0] });
mt.chayHen();
var s2 = dong(c.lst);
kq.combo = { ve_lai_ca_bang: s2[2] !== t2[2] ? 1 : 0, so_thanh_phan: (s2[1].querySelector('b') || { textContent: '' }).textContent };

/* 2b. Combo qua mã hàng KMCB (Codex #872): dòng thành phần đổi số nên vẽ lại cả bảng. */
var k = moBang(false, true);
var t3 = dong(k.lst);
k.lst.onclick({ target: t3[0] });
mt.chayHen();
var s3 = dong(k.lst);
kq.kmcb = { ve_lai_ca_bang: s3[2] !== t3[2] ? 1 : 0, so_thanh_phan: (s3[1].querySelector('b') || { textContent: '' }).textContent };

/* 3. Gõ tìm (vẽ lại cả danh sách): bộ theo dõi hộp quét nút đóng của hộp MỘT lần, không một lần mỗi dòng. */
var d = moBang(false);
var lanQuet = 0, goc = d.ov.querySelectorAll;
d.ov.querySelectorAll = function (chon) { if (chon === '.x, .shh .x') lanQuet++; return goc.call(d.ov, chon); };
var inp = d.ov.querySelector('input');
inp.value = 'mẫu';
inp.oninput();
mt.chayHen();
kq.quet_nut_dong = { lan: lanQuet, so_dong: dong(d.lst).length };

process.stdout.write(JSON.stringify(kq));
