/* Môi trường cho ca kiểm hộp và bàn phím (Codex #634 P1): KHÔNG gọi hộ hàm sửa.
 *
 * Nạp các hàm thật của 00-nen.js cùng hopGan(). hopGan tự đăng ký bộ theo dõi DOM (MutationObserver)
 * và trình nghe keydown (pha bắt) trên document, đúng như trên trang. Môi trường giả làm phần của
 * trình duyệt:
 *   - báo thêm/bớt nút cho bộ theo dõi sau mỗi appendChild, remove trên trang;
 *   - phim(el, k): phát keydown qua trình nghe pha bắt trên document trước, rồi nổi bọt từ el lên
 *     (onkeydown và addEventListener của từng tầng, theo dispatchEvent của DOM giả).
 * Bỏ một móc trong hopGan (vgbChipPhim, hopDanhDau, hopDaDong, hopPhim) là ca đỏ.
 *
 *   var mt = require('./moi_truong_hop.js').dung(srcNen, ['sheet', ...], { scanBarcode: ... });
 */
'use strict';
var dg = require('./dom_gia.js');

function cat(src, ten) {
  var i = src.indexOf('\nfunction ' + ten + '(');
  /* Mã cũ chưa có hàm: trả hàm rỗng để ca đỏ ở phép so, không ném lỗi. */
  if (i < 0) return 'function ' + ten + '() { return null; }\n';
  return src.slice(i + 1, src.indexOf('\n}\n', i) + 2);
}
function dong(src, dau) {
  var i = src.indexOf('\n' + dau);
  return i < 0 ? '' : src.slice(i + 1, src.indexOf('\n', i + 1) + 1);
}

var HAM_HOP = ['vgbChipPhim', 'hopPhim', 'hopTren', 'hopDanhDau', 'hopDaDong', 'hopNutThay', 'hopTenNutDong', 'hopDangSua', 'hopDong', 'hopGan'];

function dung(src, them, ngoai) {
  var tai = dg.taiLieuGia();
  var hen = [], boTheoDoi = [], nghe = [];
  function MutationObserverGia(cb) { this.cb = cb; }
  MutationObserverGia.prototype.observe = function () { boTheoDoi.push(this); };
  function baoDoi(a, b) { boTheoDoi.forEach(function (o) { o.cb([{ addedNodes: a || [], removedNodes: b || [] }]); }); }
  var P = dg.ElementGia.prototype;
  if (!P.__baoDoi) {
    var gocThem = P.appendChild, gocBo = P.remove;
    P.appendChild = function (con) { var r = gocThem.call(this, con); if (this.isConnected && P.__baoDoi) P.__baoDoi([con], []); return r; };
    P.remove = function () { var co = this.isConnected; gocBo.call(this); if (co && P.__baoDoi) P.__baoDoi([], [this]); };
  }
  P.__baoDoi = baoDoi;
  tai.addEventListener = function (loai, f, batTruoc) { nghe.push({ loai: loai, f: f, bat: !!batTruoc }); };
  function phim(el, k) {
    var ev = dg.suKien('keydown', { key: k, shiftKey: false }, el);
    nghe.forEach(function (n) { if (n.loai === 'keydown' && n.bat) n.f(ev); });
    if (!ev._dungNoi) el.dispatchEvent(ev);
    nghe.forEach(function (n) { if (n.loai === 'keydown' && !n.bat && !ev._dungNoi) n.f(ev); });
    return ev._daChan ? 1 : 0;
  }
  var ten = HAM_HOP.concat((them || []).filter(function (t) { return HAM_HOP.indexOf(t) < 0; }));
  var ng = Object.assign({ h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); } }, ngoai || {});
  var thamSo = ['document', 'setTimeout', 'MutationObserver'].concat(Object.keys(ng));
  var giaTri = [tai, function (f) { hen.push(f); }, MutationObserverGia].concat(Object.keys(ng).map(function (k) { return ng[k]; }));
  var than = dong(src, 'var HOP_MO') + dong(src, 'var HOP_BAM') + ten.map(function (t) { return cat(src, t); }).join('') +
    '; hopGan(); return {' + ten.map(function (t) { return JSON.stringify(t) + ': ' + t; }).join(', ') + '};';
  var ham = Function.apply(null, thamSo.concat([than])).apply(null, giaTri);
  return {
    tai: tai, ham: ham, phim: phim,
    chayHen: function () { while (hen.length) hen.shift()(); },
    hen: hen
  };
}

/* Bộ chọn hậu duệ ('.shh b', '.shb > div') của hopDanhDau, hopTenNutDong vượt sức DOM giả: trên lớp phủ
   thì trả rỗng thay vì ném lỗi (chỉ phần đặt tên hộp, không đụng phần ghi và trả tiêu điểm). */
function boQuaHauDue(o) {
  var q1 = o.querySelector, qa = o.querySelectorAll;
  o.querySelector = function (c) { try { return q1.call(o, c); } catch (e) { return null; } };
  o.querySelectorAll = function (c) { try { return qa.call(o, c); } catch (e) { return []; } };
  return o;
}

module.exports = { dung: dung, boQuaHauDue: boQuaHauDue };
