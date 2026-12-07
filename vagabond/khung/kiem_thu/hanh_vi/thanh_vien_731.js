/* Bo ca kiem HANH VI v731: lich su don banh cua thanh vien lay tu hoa don cua
 * khach (du don online va mua tai cua hang), chia trang 20 don co nut Xem them,
 * va nut Mua lai giu dung mau banh cua don cu.
 *
 * CHAY THAT www/thanh-vien.html + chu.js + thanh-vien.js tren DOM gia
 * (tv_khung.js). Khach mo trang, bam dung nut; khong goi ham noi bo.
 * Du lieu la du lieu GIA cung dang.
 *
 * Chay:  node vagabond/khung/kiem_thu/hanh_vi/thanh_vien_731.js
 */
'use strict';
var K = require('./tv_khung.js');

var ket = { dat: 0, hong: 0, loi: [] };
function dung(mo, dk) { if (!dk) throw new Error(mo + ': duoc false, mong true'); }
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; ket.loi.push(ten + ' -> ' + (e && e.message)); }
}
function chu(el) { return el ? String(el.textContent || '').replace(/\s+/g, ' ').trim() : ''; }

var SS = { otp: 1, qua: { mo: 0 } };
function don(i, them) {
  var d = { khoa: 'k' + i, ma_don: String(90000 + i), kenh: 'online', ngay_dat: '2026-11-' + String(28 - (i % 28)).padStart(2, '0'), trang_thai: 'Hoàn tất', mau_trang_thai: 'xanh',
    tong: 450000, mon: [{ ma: 'BAWC00139', ten: 'Bánh thử, size 12cm', sl: 1 }] };
  Object.keys(them || {}).forEach(function (k) { d[k] = them[k]; });
  return d;
}
function toi(them) {
  var d = { ok: 1, ten: 'Lan Anh', sdt: '0900000001', diem: 0, co_ho_so: true, don_loi: false, don_chua_mo: false, don: [], don_con_nua: 0, so_don: 0,
    hang: { ten_hang: 'EXPLORER', anh: '', mo_ta: '', giam_gia: 0, tich_diem: 2 },
    ho_so: { ten: 'Lan Anh', sinh_nhat: { ngay: 14, thang: 11, nam: '' }, email: '', so_thich: [], dong_y_zalo: 1, anh_mau: '' },
    anh: '', muc: { du: 5, tong: 5, thieu_qua: [] }, vi: [], qua: { mo: 0 }, tien_do: null, ma_tv: 'KL0001', tu_nam: '2026', the_le: null };
  Object.keys(them || {}).forEach(function (k) { d[k] = them[k]; });
  return d;
}
function tieuDe(t) { return t.tim('don').querySelectorAll('.don').map(function (x) { return chu(x.querySelector('h3')); }); }

(async function () {
  await ca('lịch sử có đơn online lẫn đơn mua tại cửa hàng: đơn online ghi số đơn, đơn tại cửa hàng ghi "Mua tại cửa hàng" và không có nút Mua lại; ô Đơn bánh là tổng máy chủ đếm', async function () {
    var ds = [don(1, { ngay_dat: '2026-11-27' }), don(2, { kenh: 'tiem', ma_don: '', ngay_dat: '2026-11-20' })];
    var t = await K.dungTrang({ san_sang: SS, toi: toi({ don: ds, so_don: 37 }), cap_vi_tv: { ok: 1, moi: [] } }, '');
    bang('hai dòng', tieuDe(t), ['Đơn 90001 · 27/11/2026', 'Mua tại cửa hàng · 20/11/2026']);
    bang('ô Đơn bánh', chu(t.tim('so-don')), '37');
    bang('chỉ đơn online có nút Mua lại', t.tim('don').querySelectorAll('.don').map(function (x) { return x.querySelectorAll('.mua-lai').length; }), [1, 0]);
    dung('không còn nút Xem thêm khi máy chủ báo hết', !t.tim('don-xem-them'));
  });

  await ca('hơn 20 đơn: nút Xem thêm gọi máy chủ từ đơn thứ 21, nối đơn cũ hơn xuống dưới, không lặp đơn đã có; hết thì nút biến mất', async function () {
    var dau = [], hai = [], ba = [];
    for (var i = 1; i <= 20; i++) dau.push(don(i));
    for (i = 21; i <= 40; i++) hai.push(don(i));
    hai[0] = don(20); /* máy chủ trả lại một đơn đã hiện (có đơn mới chen vào giữa hai lượt đọc) */
    for (i = 41; i <= 45; i++) ba.push(don(i));
    var t = await K.dungTrang({ san_sang: SS, toi: toi({ don: dau, don_con_nua: 1, so_don: 45 }), cap_vi_tv: { ok: 1, moi: [] },
      don_them: function (a) { return a.bat_dau === 20 ? { ok: 1, don: hai, don_con_nua: 1 } : { ok: 1, don: ba, don_con_nua: 0 }; } }, '');
    bang('trang đầu 20 đơn', tieuDe(t).length, 20);
    var nut = t.tim('don-xem-them');
    bang('chữ nút', chu(nut), 'Xem thêm đơn cũ hơn');
    nut.onclick(); await K.nghi(4);
    bang('gọi từ đơn thứ 21', t.cac('don_them').map(function (x) { return x.a.bat_dau; }), [20]);
    bang('39 đơn, bỏ đơn lặp', tieuDe(t).length, 39);
    bang('đơn lặp chỉ một lần', t.tim('don').querySelectorAll('.don').filter(function (x) { return x.getAttribute('data-don') === 'k20'; }).length, 1);
    t.tim('don-xem-them').onclick(); await K.nghi(4);
    bang('lượt hai đọc tiếp từ 40', t.cac('don_them').map(function (x) { return x.a.bat_dau; }), [20, 40]);
    bang('đủ 44 đơn', tieuDe(t).length, 44);
    dung('hết thì bỏ nút', !t.tim('don-xem-them'));
    bang('ô Đơn bánh vẫn là tổng', chu(t.tim('so-don')), '45');
  });

  await ca('Xem thêm lỗi mạng: báo cho khách, nút bấm lại được, danh sách giữ nguyên', async function () {
    var dau = [];
    for (var i = 1; i <= 20; i++) dau.push(don(i));
    var lan = 0;
    var t = await K.dungTrang({ san_sang: SS, toi: toi({ don: dau, don_con_nua: 1, so_don: 30 }), cap_vi_tv: { ok: 1, moi: [] },
      don_them: function () { lan++; return lan === 1 ? { ok: 0, ly_do: 'chua_dang_nhap' } : { ok: 1, don: [don(21)], don_con_nua: 0 }; } }, '');
    t.tim('don-xem-them').onclick(); await K.nghi(4);
    bang('giữ 20 đơn', tieuDe(t).length, 20);
    var nut = t.tim('don-xem-them');
    dung('nút còn và bấm được', nut && !nut.disabled && chu(nut) === 'Xem thêm đơn cũ hơn');
    nut.onclick(); await K.nghi(4);
    bang('bấm lại thì ra đơn', tieuDe(t).length, 21);
  });

  await ca('Codex #673: Xem thêm mà máy chủ báo đọc lỗi (ok 1, don_loi) thì không coi là hết đơn: báo cho khách, nút còn để bấm lại, vị trí đọc tiếp giữ nguyên', async function () {
    var dau = [];
    for (var i = 1; i <= 20; i++) dau.push(don(i));
    var lan = 0;
    var t = await K.dungTrang({ san_sang: SS, toi: toi({ don: dau, don_con_nua: 1, so_don: 30 }), cap_vi_tv: { ok: 1, moi: [] },
      don_them: function () { lan++; return lan === 1 ? { ok: 1, don: [], don_con_nua: 0, so_don: 0, don_loi: true } : { ok: 1, don: [don(21)], don_con_nua: 0 }; } }, '');
    t.tim('don-xem-them').onclick(); await K.nghi(4);
    bang('giữ 20 đơn', tieuDe(t).length, 20);
    var nut = t.tim('don-xem-them');
    dung('nút còn và bấm được', nut && !nut.disabled && chu(nut) === 'Xem thêm đơn cũ hơn');
    nut.onclick(); await K.nghi(4);
    bang('bấm lại thì ra đơn', tieuDe(t).length, 21);
    bang('hai lượt đều đọc từ đơn thứ 21', t.cac('don_them').map(function (x) { return x.a.bat_dau; }), [20, 20]);
  });

  await ca('Codex #673: Mua lại khi bánh đã có sẵn trong giỏ: số lượng cộng thêm, màu của đơn mua lại nối sau các chiếc đang có (ô đầu để trống cho chiếc cũ giữ màu)', async function () {
    var kho = { 'vgb-gio-v1': JSON.stringify({ luc: 1, gio: [{ id: 'BAWC00140', qty: 1, cm: 16, nguon: 'order', chiec: [{ id: 'c1', mau: 'MAU16-GOC' }] }] }) };
    var d = don(1, { mon: [{ ma: 'BAWC00140', ten: 'Bánh nến thử, size 16cm', sl: 2 },
      { ma: 'BATP00021', ten: 'Chọn bánh màu Đỏ, Size 16 cm', sl: 2, mau: ['Đỏ', 16] }] });
    var t = await K.dungTrang({ san_sang: SS, toi: toi({ don: [d], so_don: 1 }), cap_vi_tv: { ok: 1, moi: [] } }, '');
    t.g.sessionStorage = { getItem: function (k) { return kho[k] || null; }, setItem: function (k, v) { kho[k] = v; } };
    t.tl.body.querySelectorAll('.mua-lai')[0].onclick();
    var gio = JSON.parse(kho['vgb-gio-v1']).gio;
    bang('một dòng, ba chiếc', gio.map(function (x) { return [x.id, x.qty]; }), [['BAWC00140', 3]]);
    bang('màu nối sau chiếc cũ', gio[0].mau_co, { 16: ['', 'Đỏ', 'Đỏ'] });
    bang('chiếc cũ giữ nguyên', gio[0].chiec, [{ id: 'c1', mau: 'MAU16-GOC' }]);
    /* Mua lại lần nữa khi dòng còn màu chờ gắn: nối tiếp, không đè. */
    t.tl.body.querySelectorAll('.mua-lai')[0].onclick();
    bang('lần hai nối tiếp', JSON.parse(kho['vgb-gio-v1']).gio[0].mau_co, { 16: ['', 'Đỏ', 'Đỏ', 'Đỏ', 'Đỏ'] });
  });

  await ca('chưa có đơn nào: câu rỗng không còn nói riêng đơn online', async function () {
    var t = await K.dungTrang({ san_sang: SS, toi: toi(), cap_vi_tv: { ok: 1, moi: [] } }, '');
    bang('câu rỗng', chu(t.tim('don')), 'Chưa có đơn nào để hiển thị.');
    bang('ô Đơn bánh', chu(t.tim('so-don')), '0');
  });

  await ca('Mua lại đơn có màu bánh: dòng "Chọn bánh màu" không vào giỏ như một món, tên màu đi kèm dòng bánh theo cỡ để trang Chọn bánh chọn lại đúng màu từng chiếc', async function () {
    var kho = {};
    var d = don(1, { mon: [{ ma: 'BAWC00140', ten: 'Bánh nến thử, size 16cm', sl: 2 },
      { ma: 'BATP00021', ten: 'Chọn bánh màu Đỏ, Size 16 cm', sl: 1, mau: ['Đỏ', 16] },
      { ma: 'BATP00020', ten: 'Chọn bánh màu Xanh Dương, Size 16 cm', sl: 1, mau: ['Xanh Dương', 16] },
      { ma: 'BKMN00011', ten: 'Bánh lá thử', sl: 1 }] });
    var t = await K.dungTrang({ san_sang: SS, toi: toi({ don: [d], so_don: 1 }), cap_vi_tv: { ok: 1, moi: [] } }, '');
    t.g.sessionStorage = { getItem: function (k) { return kho[k] || null; }, setItem: function (k, v) { kho[k] = v; } };
    t.tl.body.querySelectorAll('.mua-lai')[0].onclick();
    var gio = JSON.parse(kho['vgb-gio-v1']).gio;
    bang('chỉ hai món thật', gio.map(function (x) { return [x.id, x.qty]; }), [['BAWC00140', 2], ['BKMN00011', 1]]);
    bang('màu theo cỡ đi kèm', gio[0].mau_co, { 16: ['Đỏ', 'Xanh Dương'] });
    bang('chuyển trang', t.g.location.href, '/banh');
  });

  await ca('Mua lại đơn không có màu: giỏ như trước v731, không kèm khoá màu', async function () {
    var kho = {};
    var t = await K.dungTrang({ san_sang: SS, toi: toi({ don: [don(1)], so_don: 1 }), cap_vi_tv: { ok: 1, moi: [] } }, '');
    t.g.sessionStorage = { getItem: function (k) { return kho[k] || null; }, setItem: function (k, v) { kho[k] = v; } };
    t.tl.body.querySelectorAll('.mua-lai')[0].onclick();
    bang('dòng giỏ', JSON.parse(kho['vgb-gio-v1']).gio, [{ id: 'BAWC00139', qty: 1, cm: 1, nguon: 'order' }]);
  });

  console.log('Bo ca kiem HANH VI v731 (lich su don tu hoa don, Xem them, Mua lai giu mau)');
  ket.loi.forEach(function (l) { console.log('  HONG ' + l); });
  console.log(ket.dat + ' ca đạt, ' + ket.hong + ' ca hỏng, tổng ' + (ket.dat + ket.hong) + ' ca.');
  process.exit(ket.hong ? 1 : 0);
})();
