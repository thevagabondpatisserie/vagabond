/* v1404: tin nhân viên gửi đi trong Madeleine nền nhạt chữ đen, đọc rõ cả chữ lẫn link. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1404_mau_tin.cjs --che-do bat --khung 390x844 --ra /tmp/anh1404
 */
'use strict';
var G = require('./kich_ban_729_hop_thu.cjs').filter(function (x) { return x.ten === 'hoi-thoai'; })[0];
var M = 'vagabond.hop_thu_khach.mo', DL = JSON.parse(JSON.stringify(G.du_lieu));
function t(i, ra, chu, them) {
  return Object.assign({ name: 'T' + i, chieu: ra ? 'Ra' : 'Vào', loai: 'Chữ', noi_dung: chu, nguon: 'Sales', ten_nguoi: 'Sales Thử', trang_thai: 'Đã gửi', luc: '2027-01-02 09:0' + i + ':00' }, them || {});
}
DL[M].message.tin = [
  t(1, 0, 'Mai sinh nhật mẹ em, tiệm còn bánh kem dâu không ạ?'),
  t(2, 1, 'Dạ ngày mai bên em còn bánh kem dâu cỡ 16cm và 20cm.'),
  t(3, 1, 'Dạ hình bánh ở đây ạ:\nhttps://thevagabondpatisserie.com/banh'),
  t(4, 0, 'Lấy cỡ 16cm nhé'),
  t(5, 1, 'Dạ giờ nhận ghi ở đây ạ: https://thevagabondpatisserie.com/banh', { trang_thai: 'Lỗi', loi: 'Kênh chưa nhận tin' }),
  t(6, 1, '[Thẻ món] Bánh thử', { loai: 'Thẻ món', the_mon: [{ ten: 'Bánh kem dâu thử', gia: 500000 }] })];
DL[M].message.con_cu = 0;
module.exports = [Object.assign({}, G, { ten: 'mau-tin', du_lieu: DL, mo: async function (p) { await G.mo(p); await p.waitForSelector('.hk-bb.t'); }, kiem: async function (p) {
  return p.evaluate(function () {
    function so(c) { return (c.match(/[\d.]+/g) || []).map(Number); }
    function sang(c) { var a = so(c).slice(0, 3).map(function (x) { x /= 255; return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); }); return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2]; }
    function tp(a, b) { var x = sang(a), y = sang(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
    var loi = [], n = 0;
    document.querySelectorAll('.hk-bb.t').forEach(function (b) {
      var c = getComputedStyle(b);
      if (b.classList.contains('hk-bbt')) { if (so(c.backgroundColor)[3] !== 0 || parseFloat(c.borderTopWidth)) loi.push('thẻ món bị thêm khung'); return; }
      n++;
      var hong = b.classList.contains('loi');
      if (sang(c.backgroundColor) < 0.6) loi.push('nền tin gửi đi còn tối: ' + c.backgroundColor);
      if (tp(c.color, c.backgroundColor) < (hong ? 4.5 : 7)) loi.push('chữ chưa đủ rõ: ' + c.color + ' trên ' + c.backgroundColor);
      b.querySelectorAll('a').forEach(function (a) { var m = getComputedStyle(a).color; if (tp(m, c.backgroundColor) < 4.5) loi.push('link chưa đủ rõ: ' + m + ' trên ' + c.backgroundColor); });
    });
    if (n !== 3) loi.push('phải có 3 tin gửi đi, thấy ' + n);
    return loi;
  });
} })];
