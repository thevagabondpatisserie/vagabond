/* Ca kiểm HÀNH VI v1055: báo giá tự đổi thuế theo ngày giao.
 *
 * Chạy THẬT 22-bao-gia.js trên DOM giả, máy chủ giả. Dữ liệu bịa. Cuối cùng in
 * "SO:" kèm kết quả tính, ca Python so từng số với máy chủ.
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var MA = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '22-bao-gia.js'), 'utf8');

function nen(homNay) {
  var g = {
    document: dg.taiLieuGia(), console: console, setTimeout: setTimeout,
    today: function () { return homNay || '2026-12-25'; },
    h: function (s) { return String(s == null ? '' : s); },
    money: function (n) { return String(Math.round(Number(n) || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
    vgbSo: function (v) { return Number(String(v).replace(/[^\d,-]/g, '').replace(',', '.')) || 0; },
    posChipNut: function (a, t, chon) { return '<button ' + a + (chon ? ' data-chon="1"' : '') + '>' + t + '</button>'; }
  };
  g.window = g;
  vm.createContext(g);
  vm.runInContext(MA, g, { filename: '22-bao-gia.js' });
  g.BG_CAI = { thue_8_den: '2026-12-31' };
  return g;
}
function to(muc, gom, ngay, kieu) {
  return { trang_thai: 'Nháp', ngay_bao_gia: '2026-12-25', ngay_giao: ngay, kieu_thue: kieu || 'Theo từng dòng', gia_da_gom_vat: gom,
    thue_pt: 8, thue_goc: 0, phi_giao: 108000, thue_phi_giao_pt: 8, kieu_ck: '', chiet_khau_pt: 7, dat_coc_pt: 50,
    dong: muc.map(function (m) { return { so_luong: 1, don_gia: 1080000, chiet_khau: 0, thue_pt: m }; }) };
}
function bang(mo, a, b) { a = JSON.stringify(a); b = JSON.stringify(b); if (a !== b) throw new Error(mo + ': được ' + a + ', mong ' + b); }
function muc(g) { return g.bgTay.dong.map(function (x) { return x.thue_pt; }); }

/* 1. Đổi ngày qua lại; dòng 10% tự chọn đứng yên. */
var g = nen();
g.bgTay = to([8, 10, 0], 1, '');
[['2027-01-01', [10, 10, 0]], ['2026-12-31', [8, 10, 0]], ['2027-02-01', [10, 10, 0]], ['', [8, 10, 0]]].forEach(function (c) {
  g.bgTay.ngay_giao = c[0]; g.bgTinh(); bang('giao ' + c[0], muc(g), c[1]);
});
/* 2. Tờ nháp nằm qua năm, chưa có ngày giao. */
g = nen('2027-01-03'); g.bgTay = to([8], 1, ''); g.bgTinh(); bang('nháp qua năm', muc(g), [10]);
g.bgTay = to([8], 1, ''); g.bgTay.trang_thai = 'Khách duyệt'; g.bgTinh(); bang('khách đã cầm', muc(g), [8]);
/* 3. Gia hạn: hạn đọc từ Cài đặt. */
g = nen(); g.BG_CAI = { thue_8_den: '2027-06-30' }; g.bgTay = to([8], 1, '2027-01-02'); g.bgTinh(); bang('gia hạn', muc(g), [8]);
/* 4. Trên màn: chọn ngày thì ô VAT%, chip và câu nhắc đổi tại chỗ. */
g = nen(); g.bgTay = to([8], 0, '');
var o = {};
['bgf_ngay_giao', 'bgCauThue', 'bgTong', 'dg_0_thue_pt', 'dg_0_vat', 'dg_0_tt'].forEach(function (id) {
  o[id] = { value: undefined, innerHTML: '', textContent: '', style: {} };
});
o.dg_0_thue_pt.value = '8'; o.bgf_ngay_giao.value = '2027-01-05';
g.document.getElementById = function (id) { return o[id] || null; };
g.document.querySelector = function () { return null; };
g.bgVeThue();
bang('ô VAT%', o.dg_0_thue_pt.value, 10);
bang('chip 8% ẩn, chip 10% đang chọn', [/>8%</.test(o.dg_0_vat.innerHTML), /data-vat="0:10" aria-pressed="true"/.test(o.dg_0_vat.innerHTML)], [false, true]);
bang('câu nhắc', o.bgCauThue.textContent, 'Giao ngày 05/01/2027: máy tính thuế GTGT 10%.');
o.bgf_ngay_giao.value = '2026-12-30'; g.bgVeThue();
bang('dời về tháng 12', [o.dg_0_thue_pt.value, />8%</.test(o.dg_0_vat.innerHTML)], [8, true]);
o.dg_0_thue_pt.value = '10'; g.bgVeThue(); o.bgf_ngay_giao.value = '2027-01-05'; g.bgVeThue(); o.bgf_ngay_giao.value = '2026-12-30'; g.bgVeThue();
bang('Sales gõ 10 thì giữ 10', o.dg_0_thue_pt.value, 10);
o.bgf_ngay_giao.value = ''; g.bgVeThue();
bang('chưa chọn ngày', /^Chưa chọn ngày giao nên máy đang tính thuế 8%/.test(o.bgCauThue.textContent), true);
/* 5. Hộp tạo hợp đồng. */
var gy = { tu_10: '2027-01-01', tong_truoc: 2332800, tong_sau: 2376000, tong_bao_gia: 2332800 };
bang('giao 2027', g.bgCauThueHd(gy, { ngay_ky: '2026-12-28', ngay_su_kien: '2027-01-05' }),
  'Máy tính thuế GTGT 10% theo ngày này. Giá trị hợp đồng: 2.376.000 đ. Báo giá đang ghi 2.332.800 đ, báo khách tổng mới trước khi ký.');
bang('giao 31/12', g.bgCauThueHd(gy, { ngay_ky: '2026-12-28', ngay_su_kien: '2026-12-31' }), 'Máy tính thuế GTGT 8% theo ngày này. Giá trị hợp đồng: 2.332.800 đ.');
bang('chưa có ngày giao thì theo ngày ký', /10%/.test(g.bgCauThueHd(gy, { ngay_ky: '2027-01-01', ngay_su_kien: '' })), true);

/* 6. Khối số liệu của dòng món (anh Việt 25/12/2026: "lệch, khó nhìn, khó nhập"): một lưới ba cột, ô nào cũng có nhãn riêng và không hàng nào tự xuống dòng. */
['', 'So tien'].forEach(function (k) {
  var html = g.bgLuoiDong(0, { so_luong: 50, dvt: 'hộp', don_gia: 250000, chiet_khau: 1500000, kieu_ck: k, thue_pt: 8, thanh_tien: 1 });
  bang('một lưới, không xuống dòng', [html.split('grid-template-columns').length - 1, /flex-wrap/.test(html)], [1, false]);
  ['so_luong', 'dvt', 'don_gia', 'chiet_khau', 'thue_pt'].forEach(function (f) {
    bang('nhãn và ô ' + f, [html.split('for="dg_0_' + f + '"').length - 1, html.split(' id="dg_0_' + f + '"').length - 1], [1, 1]);
  });
  bang('kiểu chiết khấu đang chọn', /data-ckd="0:So tien"[^>]*aria-pressed="true"/.test(html), k === 'So tien');
  bang('chiết khấu tiền có dấu chấm nghìn', /value="1\.500\.000"/.test(html), k === 'So tien');
});

var ra = [];
[1, 0].forEach(function (gom) { ['2026-12-31', '2027-01-01'].forEach(function (ngay) { ['Theo từng dòng', 'Theo tờ (cũ)'].forEach(function (kieu) {
  g = nen(); var m = [8, 10, 5, 0]; g.bgTay = to(m, gom, ngay, kieu); g.bgTinh();
  ra.push({ muc: m, gom: gom, ngay: ngay, kieu: kieu, ra: [g.bgTay.tong_cong, g.bgTay.thue_tien, muc(g)] });
}); }); });
console.log('SO:' + JSON.stringify(ra));
