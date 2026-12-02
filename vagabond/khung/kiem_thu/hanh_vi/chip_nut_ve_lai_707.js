/* #631 UI107 lượt 02/12 (v707): chip lọc dạng thẻ BUTTON (Đối soát chuyển khoản, Xuất bán sỉ) chọn bằng Enter
 * hay Space thì trình duyệt tự bấm, màn vẽ lại SAU KHI hỏi máy chủ và tiêu điểm rơi về đầu trang. Bản v704 chỉ
 * giữ tiêu điểm cho chip dạng thẻ div.
 *
 * Ca nạp hàm thật của 00-nen.js cùng hopGan() (moi_truong_hop.js). Phím đi qua trình nghe hopGan; sau phím ca
 * bấm hộ như trình duyệt (BUTTON tự nhận click khi Enter, Space). Màn vẽ lại sau 1200 ms giả để thử lần chờ.
 * Màn dựng theo khuôn Đối soát chuyển khoản: thẻ tóm tắt có ô số bấm được (button.btn data-k) và hàng chip
 * posChipNut (button.posc, aria-pressed chỉ khi đang chọn) CÙNG khoá data-k.
 *
 *   node chip_nut_ve_lai_707.js [đường 00-nen.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '00-nen.js');
var src = fs.readFileSync(TEP, 'utf8');
var mt = require('./moi_truong_hop.js').dung(src);
var tai = mt.tai;

var loc = 'chua', soLanVe = 0, treMs = 1200, moHop = false;
var man = tai.createElement('div');
man.id = 'app';
tai.body.appendChild(man);
function ve() {
  soLanVe++;
  var tom = ['chua', 'du'].map(function (k) {
    return '<button class="btn gh" data-k="' + k + '">' + k + '</button>';
  }).join('');
  var chip = ['', 'chua', 'du'].map(function (k) {
    var on = loc === k;
    return '<button class="posc' + (on ? ' posc-on' : '') + '" data-k="' + k + '"' + (on ? ' aria-pressed="true"' : '') + '>' + (k || 'tat') + '</button>';
  }).join('');
  man.innerHTML = '<div class="tom">' + tom + '</div><div class="hang">' + chip +
    '<button class="posc" data-mo="1" aria-pressed="false">mo hop</button></div><div class="lst">' + soLanVe + '</div>';
}
man.onclick = function (e) {
  var m = e.target.closest('[data-mo]');
  if (m) {
    var sh = tai.createElement('div');
    sh.className = 'sh';
    sh.innerHTML = '<div class="shb"><button class="x">x</button></div>';
    tai.body.appendChild(sh);
    moHop = true;
    return;
  }
  var c = e.target.closest('[data-k]');
  if (c) { loc = c.getAttribute('data-k'); mt.henGio(ve, treMs); }
};
ve();
mt.xa();

function dangO() {
  var a = tai.activeElement;
  if (!a || !a.isConnected || a === tai.body) return null;
  return a.className + ':' + (a.getAttribute('data-k') == null ? (a.getAttribute('data-mo') ? 'mo' : '') : a.getAttribute('data-k'));
}
/* Trình duyệt: keydown qua mọi trình nghe, rồi BUTTON tự nhận click (Space nhận ở keyup, cùng kết quả). */
function bamPhim(el, k) {
  el.focus();
  mt.phim(el, k);
  el.click();
}
/* DOM giả không hiểu bộ chọn hậu duệ: tìm chip trong hàng theo lớp posc rồi so khoá. */
function chip(k) { return man.querySelectorAll('.posc').filter(function (b) { return b.getAttribute('data-k') === k; })[0]; }
var kq = {};

/* 1. Enter trên chip "du" (chưa chọn, không có aria-pressed): màn vẽ lại sau 1200 ms, tiêu điểm về chip
   posc "du" mới, không về ô số button.btn "du" đứng trước trong trang. */
var c1 = chip('du');
var ve1 = soLanVe;
bamPhim(c1, 'Enter');
mt.chayHen();
kq.enter = { da_loc: loc, da_ve_lai: soLanVe > ve1, chip_cu_con: c1.isConnected, tieu_diem: dangO(),
  dang_bam: tai.activeElement && tai.activeElement.getAttribute ? tai.activeElement.getAttribute('aria-pressed') : null };

/* 2. Space trên chip "tất cả". */
var c2 = chip('');
bamPhim(c2, ' ');
mt.chayHen();
kq.space = { da_loc: loc, tieu_diem: dangO() };

/* 3. Người dùng thao tác khác (phím trên trang) trước khi màn vẽ lại: không kéo tiêu điểm về. */
var c3 = chip('chua');
c3.focus();
mt.phim(c3, 'Enter');
c3.click();
mt.phim(tai.body, 'Shift');
mt.chayHen();
kq.da_thao_tac_khac = { da_loc: loc, tieu_diem: dangO() };

/* 4. Chip mở hộp (không vẽ lại màn): tiêu điểm không bị kéo về nút nằm dưới hộp. */
var c4 = man.querySelector('[data-mo]');
bamPhim(c4, 'Enter');
c4.blur && c4.blur();
mt.chayHen();
kq.mo_hop = { hop_mo: moHop, tieu_diem_ngoai_hop: dangO() === 'posc:mo' };

process.stdout.write(JSON.stringify(kq));
