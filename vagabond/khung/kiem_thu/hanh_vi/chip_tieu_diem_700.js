/* v700 (Codex #631, nghiệm thu giao diện mới v698, lỗi có cả ở giao diện cũ):
 *   UI103: chip lọc dựng bằng div (Lệnh sản xuất data-t, data-f) Tab bỏ qua, Enter không lọc.
 *   UI104: chọn trong hộp xong, màn vẽ lại form thay ô đã mở hộp bằng ô mới cùng id, tiêu điểm lạc về body.
 * Ca nạp THẬT vgbChipPhim, hopPhim, hopDanhDau, hopDaDong, hopNutThay của 00-nen.js vào DOM giả.
 *
 *   node chip_tieu_diem_700.js [đường 00-nen.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '00-nen.js');
var src = fs.readFileSync(TEP, 'utf8');
var mt = require('./moi_truong_hop.js').dung(src);
var tai = mt.tai, phim = mt.phim, chayHen = mt.chayHen, hen = mt.hen, xa = mt.xa;
function lopPhu(ten) {
  var o = tai.createElement('div'); o.className = 'sh';
  o.innerHTML = '<div class="shb"><b>' + ten + '</b></div>';
  return require('./moi_truong_hop.js').boQuaHauDue(o);
}

var kq = {};
/* UI103: hàng chip như màn Lệnh sản xuất, kèm một chip chỉ để đọc. */
var man = tai.createElement('div');
man.innerHTML = '<div class="chips"><div class="chip on" data-t="open">Đang làm</div><div class="chip" data-t="chua">Chưa bắt đầu</div></div>' +
  '<div class="chips"><div class="chip" data-f="bep" data-v="">Mọi bếp</div><span class="chip">Chỉ đọc</span><button class="chip" data-x="1">Nút</button></div>';
tai.body.appendChild(man);
var chip = man.querySelectorAll('.chip');
var loc = [];
chip[1].addEventListener('click', function () { loc.push('chua'); });
phim(chip[1], 'Enter'); phim(chip[1], ' ');
kq.chip = {
  vai: chip.map(function (c) { return c.getAttribute('role'); }),
  tab: chip.map(function (c) { return c.getAttribute('tabindex'); }),
  bam_ho: chip.map(function (c) { return c.getAttribute('data-phim'); }),
  dang_chon: [chip[0].getAttribute('aria-pressed'), chip[1].getAttribute('aria-pressed')],
  enter_space_loc: loc
};

/* UI104: ô Dịp (id tqDip) mở hộp; chọn xong màn vẽ lại form, ô cũ bị thay bằng ô mới cùng id. */
var form = tai.createElement('div');
form.innerHTML = '<div class="vxi" id="tqDip" role="button" tabindex="0" data-phim="1">Dịp: Tết</div><input id="tqNam">';
tai.body.appendChild(form);
tai.getElementById('tqDip').focus();
var hop = lopPhu('Dịp');
tai.body.appendChild(hop);
xa(); /* hộp mở xong, bộ theo dõi DOM đã chạy trước thao tác kế của người dùng */
form.innerHTML = '<div class="vxi" id="tqDip" role="button" tabindex="0" data-phim="1">Dịp: Trung thu</div><input id="tqNam">';
tai.body.focus && tai.body.focus();
hop.remove();
chayHen();
var a = tai.activeElement;
kq.ve_lai_cung_id = { id: a && a.getAttribute && a.getAttribute('id'), chu: a && a.textContent, con_trong_trang: !!(a && a.isConnected) };

/* Màn vẽ lại MUỘN (đợi máy chủ): lúc hộp đóng nút cũ đã mất, nút mới chỉ có sau đó. */
var form2 = tai.createElement('div');
form2.innerHTML = '<div class="xktthe" data-xktkho="kho-a" role="button" tabindex="0" data-phim="1">Kho xuất</div>';
tai.body.appendChild(form2);
form2.querySelector('.xktthe').focus();
var hop2 = lopPhu('Kho');
tai.body.appendChild(hop2);
xa(); /* hộp mở xong, bộ theo dõi DOM đã chạy trước thao tác kế của người dùng */
form2.innerHTML = '';
tai.body.focus && tai.body.focus();
hop2.remove();
xa();
if (hen.length) hen.shift()();
form2.innerHTML = '<div class="xktthe" data-xktkho="kho-a" role="button" tabindex="0" data-phim="1">Kho xuất: Kho A</div>';
chayHen();
var b = tai.activeElement;
kq.ve_lai_muon_cung_khoa = { khoa: b && b.getAttribute && b.getAttribute('data-xktkho'), chu: b && b.textContent };

/* Người dùng đã tự đặt tiêu điểm chỗ khác: không giành lại. */
var hop3 = lopPhu('Dịp');
tai.getElementById('tqDip').focus();
tai.body.appendChild(hop3);
xa(); /* hộp mở xong, bộ theo dõi DOM đã chạy trước thao tác kế của người dùng */
tai.getElementById('tqNam').focus();
hop3.remove();
chayHen();
kq.khong_gianh = tai.activeElement && tai.activeElement.getAttribute('id');
process.stdout.write(JSON.stringify(kq));
