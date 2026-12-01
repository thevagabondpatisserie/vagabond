/* Codex #631 UI107 (v704): ở Lệnh sản xuất, Tab tới chip lọc rồi Enter hoặc Space thì lọc đúng, nhưng màn
 * VẼ LẠI cả danh sách nên tiêu điểm rơi về body; Tab kế tiếp bắt đầu lại từ đầu trang. Lỗi có ở cả hai giao diện.
 *
 * Ca nạp hàm thật của 00-nen.js cùng hopGan() (moi_truong_hop.js): chip được vgbChipPhim gắn vai nút qua bộ
 * theo dõi DOM, phím đi qua trình nghe hopGan đăng ký trên document. Màn trong ca dựng chip đúng khuôn của
 * draw() trong 05-san-xuat.js (data-t cho trạng thái; data-f cùng data-v cho bếp, hạn) và vẽ lại bằng
 * innerHTML mỗi lần bấm, như frame().
 *
 *   node chip_ve_lai_704.js [đường 00-nen.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '00-nen.js');
var src = fs.readFileSync(TEP, 'utf8');
var mt = require('./moi_truong_hop.js').dung(src);
var tai = mt.tai;

/* Trạng thái lọc và hàm vẽ theo khuôn draw() của Lệnh sản xuất. */
var loc = { tab: 'open', bep: '', han: '' }, soLanVe = 0, sauVe = null;
var man = tai.createElement('div');
man.id = 'app';
tai.body.appendChild(man);
function h(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }
function ve() {
  soLanVe++;
  var cTt = [['open', 'Đang làm'], ['chua', 'Chưa bắt đầu'], ['dang', 'Làm dở'], ['done', 'Đã xong'], ['all', 'Tất cả']]
    .map(function (c) { return '<div class="chip' + (loc.tab === c[0] ? ' on' : '') + '" data-t="' + c[0] + '">' + c[1] + '</div>'; }).join('');
  var cLoc = [['bep', '', 'Mọi bếp'], ['bep', 'b1', 'Bếp A'], ['bep', 'b2', 'Bếp B'], ['han', 'qua', 'Quá hạn']]
    .map(function (c) {
      var on = c[0] === 'bep' ? loc.bep === c[1] : loc.han === c[1];
      return '<div class="chip' + (on ? ' on' : '') + '" data-f="' + c[0] + '" data-v="' + h(c[1]) + '">' + c[2] + '</div>';
    }).join('');
  man.innerHTML = '<button class="btn gh" id="mQuet">Quét mã mẻ</button>' +
    '<div class="chips">' + cTt + '</div><div class="chips">' + cLoc + '</div>' +
    '<input id="tim" class="tim"><div class="lst">' + soLanVe + '</div>';
  if (sauVe) sauVe();
}
man.onclick = function (e) {
  var c = e.target.closest('[data-t]');
  if (c) { loc.tab = c.getAttribute('data-t'); return ve(); }
  var lo = e.target.closest('[data-f]');
  if (lo) {
    var v = lo.getAttribute('data-v');
    if (lo.getAttribute('data-f') === 'bep') loc.bep = (loc.bep === v ? '' : v); else loc.han = (loc.han === v ? '' : v);
    return ve();
  }
};
ve();
mt.xa();

function chip(chon) { return man.querySelector(chon); }
function ten(a) {
  if (a.getAttribute('data-t')) return a.getAttribute('data-t');
  if (a.getAttribute('data-f')) return a.getAttribute('data-f') + ':' + (a.getAttribute('data-v') || '');
  return a.id || a.tagName;
}
function dangO() {
  var a = tai.activeElement;
  return a && a.isConnected ? ten(a) : null;
}
/* Tab của trình duyệt đi tới phần tử nhận tiêu điểm kế tiếp theo thứ tự trong trang. */
function keTiep() {
  var ds = [];
  (function di(n) {
    (n.children || []).forEach(function (c) {
      var t = c.getAttribute('tabindex');
      if (c.tagName === 'BUTTON' || c.tagName === 'INPUT' || t === '0') ds.push(c);
      di(c);
    });
  })(man);
  var i = ds.indexOf(tai.activeElement);
  var k = i >= 0 ? ds[i + 1] : null;
  return k ? ten(k) : null;
}
var kq = {};

/* 1. Tab tới "Làm dở", Enter. */
var lamDo = chip('[data-t="dang"]');
kq.vai_truoc = [lamDo.getAttribute('role'), lamDo.getAttribute('tabindex')];
lamDo.focus();
var ve1 = soLanVe;
mt.phim(lamDo, 'Enter');
mt.chayHen();
kq.enter = {
  da_loc: loc.tab, da_ve_lai: soLanVe > ve1, chip_cu_con_trong_trang: lamDo.isConnected,
  tieu_diem: dangO(), dang_bam: tai.activeElement && tai.activeElement.isConnected ? tai.activeElement.getAttribute('aria-pressed') : null,
  tab_ke_tiep: keTiep(), tabindex: tai.activeElement && tai.activeElement.isConnected ? tai.activeElement.getAttribute('tabindex') : null
};

/* 2. Space trên "Đang làm". */
var dangLam = chip('[data-t="open"]');
dangLam.focus();
mt.phim(dangLam, ' ');
mt.chayHen();
kq.space = { da_loc: loc.tab, tieu_diem: dangO(), tab_ke_tiep: keTiep() };

/* 3. Chip bếp: nhiều chip chung data-f="bep", phải về đúng chip vừa chọn, không về chip đầu nhóm. */
var bepB = chip('[data-f="bep"][data-v="b2"]');
bepB.focus();
mt.phim(bepB, 'Enter');
mt.chayHen();
kq.chip_bep = { da_loc: loc.bep, tieu_diem: dangO(), tab_ke_tiep: keTiep() };

/* 4. Màn tự đặt tiêu điểm chỗ khác sau khi vẽ (ví dụ ô tìm): không giành. */
sauVe = function () { var o = man.querySelector('#tim'); if (o) o.focus(); };
var quaHan = chip('[data-f="han"]');
quaHan.focus();
mt.phim(quaHan, 'Enter');
mt.chayHen();
sauVe = null;
kq.khong_gianh = dangO();

/* 5. Bấm chuột thì không đụng tiêu điểm (chuột không cần trả tiêu điểm). */
var tatCa = chip('[data-t="all"]');
tai.activeElement && tai.activeElement.blur && tai.activeElement.blur();
tatCa.click();
mt.chayHen();
kq.chuot = { da_loc: loc.tab, tieu_diem: dangO() };

process.stdout.write(JSON.stringify(kq));
