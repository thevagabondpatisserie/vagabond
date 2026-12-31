/* v766 (anh Việt duyệt 09/12/2026, chọn hai nút): nút Gửi món của Chat tư vấn khách. Chạy THẬT
 * htkVeSoan, htkGuiMon, htkXemTruocMon và htkVeDaiTin của 97-hop-thu.js trên DOM giả (dom_gia.js),
 * API giả, không mạng. Mỗi khoá in true khi đúng.
 *
 *   1. Bấm Gửi món: sheet tải món kèm chip nhóm có đếm; tick hai món, bỏ tick một, nút Xem trước ghi số.
 *   2. Gõ tìm hai lần, lời trả của lần trước tới SAU không đè danh sách lần sau.
 *   3. Xem trước: tiêu đề ghi kênh, câu kèm gọi khách đúng cách (anh/chị), thẻ có hai nút.
 *   4. Gửi: gọi gui_mon đúng mã theo thứ tự tick, câu kèm đã sửa, có khoá; lỗi thì bấm lại giữ ĐÚNG khoá,
 *      kể cả khi sửa câu kèm (tin đã tới khách không gửi lại); lần gửi mới thì khoá mới.
 *   5. Hết giờ nhắn: không mở sheet, báo lý do.
 *   6. Khung chat vẽ tin Thẻ món thành thẻ có ảnh kèm số thẻ; tin Thẻ món lỗi vẽ như tin thường.
 *
 *   node gui_mon_766.js [đường 97-hop-thu.js]
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

var doc = dg.taiLieuGia();
var goiApi = [], toasts = [], cho = [], loiGui = null;
var MON = [
  { ma: 'M1', ten: 'Bánh Thử Một', gia: 30000, anh: 'https://vd.thu/a.jpg', mo_ta: 'Mô tả một.', link: 'https://vd.thu/mon/M1' },
  { ma: 'M2', ten: 'Bánh Thử Hai', gia: 55000, anh: '', mo_ta: '', link: 'https://vd.thu/banh' },
  { ma: 'M3', ten: 'Bánh Thử Ba', gia: 70000, anh: '', mo_ta: 'Mô tả ba.', link: 'https://vd.thu/banh' }
];
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} },
  document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  money: function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
  anhMon: function (u) { return u ? '<img class="imm" src="' + u + '">' : '<div class="imm immp"></div>'; },
  toast: function (m) { toasts.push(m); },
  vgbGo: function () {},
  sheet: function () {},
  api: function (m, a) {
    goiApi.push([m, a]);
    if (m === 'vagabond.hop_thu_don.mon_de_gui') {
      return new Promise(function (ok) { cho.push({ ok: ok, a: a }); });
    }
    if (m === 'vagabond.hop_thu_khach.gui_mon') {
      if (loiGui) { var e = new Error(loiGui); loiGui = null; return Promise.reject(e); }
      return Promise.resolve({ ok: 1 });
    }
    if (m === 'vagabond.hop_thu_khach.mo') return Promise.resolve(ctx.__mo);
    return Promise.resolve({});
  }
};
ctx.vgbODangGo = function () { return null; }; ctx.vgbVeGiuO = function (g, html) { g.innerHTML = html; return false; };
vm.createContext(ctx);
vm.runInContext(src, ctx);

function moi() {
  doc.body.children.length = 0;
  var v = doc.createElement('div'); v.setAttribute('id', 'vgb'); doc.body.appendChild(v);
  var el = doc.createElement('div'); doc.body.appendChild(el);
  ['hk-dai', 'hk-tinw', 'hk-soan'].forEach(function (l) { var d = doc.createElement('div'); d.className = l; el.appendChild(d); });
  return el;
}
function nhanh() { return new Promise(function (ok) { setImmediate(ok); }); }
function sheetMo() { var s = doc.body.querySelectorAll('.sh'); return s.length ? s[s.length - 1] : null; }
function tra(i, ds, nhom) { cho[i].ok({ ds: ds, nhom: nhom || [{ ma: 'Bánh mì', ten: 'Bánh mì', so: 8 }], tong: 24, tran: 10 }); }
function dong(s, ma) { return s.querySelectorAll('.shi').filter(function (r) { return r.innerHTML.indexOf(ma) >= 0; })[0]; }

(async function () {
  var kq = {};
  var m = { ht: { name: 'HT-1', kenh: 'facebook', sdt: '' }, cua_so: { mo: 1, mien_phi: 1 }, gui_bat: 1, cau_mau: [],
    tin: [], du_thao: [], giai_doan: [], xung: 'chị', xung_chon: 'Chị', danh_gia: { duoc: 0 } };
  var el = moi(); el.hkM = m; el.hkHt = 'HT-1'; ctx.__mo = m;
  var o = { con: function () { return true; }, khach: function () {} };
  ctx.htkVeSoan(el, 'HT-1', o);

  /* 1 */
  el.querySelector('[data-v="mon"]').onclick();
  var s = sheetMo();
  tra(0, MON); await nhanh();
  var chip = s.querySelector('.hk-gmc').querySelectorAll('.chip').map(function (c) { return c.textContent; });
  kq.chip_dem = JSON.stringify(chip) === JSON.stringify(['Tất cả 24', 'Bánh mì 8']);
  var lst = s.querySelector('.hk-gm');
  kq.mo_ta_trong_bao_vang = dong(s, 'Bánh Thử Hai').innerHTML.indexOf('Chưa có mô tả') >= 0;
  lst.onclick({ target: dong(s, 'Bánh Thử Ba') });
  lst.onclick({ target: dong(s, 'Bánh Thử Một') });
  lst.onclick({ target: dong(s, 'Bánh Thử Hai') });
  lst.onclick({ target: dong(s, 'Bánh Thử Hai') });
  var nut = s.querySelector('[data-xem]');
  kq.tick_va_dem = el.hkGm.chon.map(function (x) { return x.ma; }).join(',') === 'M3,M1' && nut.textContent === 'Xem trước 2 món' && !nut.disabled &&
    dong(s, 'Bánh Thử Một').className.indexOf('on') >= 0 && dong(s, 'Bánh Thử Hai').className.indexOf('on') < 0;

  /* 2 */
  var inp = s.querySelector('input');
  inp.value = 'mot'; ctx.setTimeout = function (f) { f(); return 0; }; inp.oninput();
  inp.value = 'hai'; inp.oninput();
  ctx.setTimeout = function () { return 0; };
  tra(2, [MON[1]]); await nhanh();
  tra(1, [MON[0]]); await nhanh();
  kq.tim_muon_khong_de = s.querySelectorAll('.shi').length === 1 && !!dong(s, 'Bánh Thử Hai') &&
    cho[2].a.tim === 'hai' && el.hkGm.chon.length === 2;
  s.querySelector('.hk-gmc').onclick({ target: s.querySelector('.hk-gmc').querySelectorAll('.chip')[1] });
  kq.chip_loc_nhom = cho[3] && cho[3].a.nhom === 'Bánh mì';

  /* 3 */
  nut.onclick();
  s = sheetMo();
  var tieuDe = s.querySelector('.shh').querySelector('b').textContent;
  var ta = s.querySelector('textarea');
  kq.xem_truoc_kenh = tieuDe === 'Xem trước: khách thấy trên Facebook';
  kq.cau_kem_goi_dung = ta.value.indexOf('Dạ The Vagabond gửi chị 2 món ạ.') === 0 && ta.value.indexOf('The Vagabond lên đơn cho chị.') > 0 && !/tiệm/i.test(ta.value);
  kq.the_hai_nut = s.querySelectorAll('.hk-the').length === 2 && s.querySelectorAll('.nut').length === 4 &&
    s.querySelector('.hk-the').innerHTML.indexOf('Bánh Thử Ba') >= 0;
  kq.nut_gui_ghi_so = s.querySelector('[data-gui]').textContent === 'Gửi 2 món';

  /* 4 */
  ta.value = 'Câu kèm đã sửa'; ta.oninput();
  loiGui = 'Kênh từ chối.';
  goiApi = []; toasts = [];
  await s.querySelector('[data-gui]').onclick(); await nhanh();
  var g1 = goiApi.filter(function (x) { return x[0] === 'vagabond.hop_thu_khach.gui_mon'; })[0];
  kq.gui_dung_ma_cau = !!g1 && g1[1].mon === '["M3","M1"]' && g1[1].chu_kem === 'Câu kèm đã sửa' && !!g1[1].khoa_gui && g1[1].ht === 'HT-1';
  kq.loi_bao_va_mo_lai_nut = toasts[0] === 'Kênh từ chối.' && !s.querySelector('[data-gui]').disabled && !!sheetMo();
  goiApi = [];
  ta.value = 'Câu kèm sửa lần hai'; ta.oninput();
  await s.querySelector('[data-gui]').onclick(); await nhanh();
  var g2 = goiApi.filter(function (x) { return x[0] === 'vagabond.hop_thu_khach.gui_mon'; })[0];
  kq.bam_lai_giu_khoa = !!g2 && g2[1].khoa_gui === g1[1].khoa_gui && g2[1].chu_kem === 'Câu kèm sửa lần hai';
  kq.gui_xong_dong_sheet = !sheetMo() && el.hkGm === null && toasts[toasts.length - 1] === 'Đã gửi 2 món cho khách.';
  /* Lần gửi mới: chọn lại, sửa câu thì khoá khác. */
  el.querySelector('[data-v="mon"]').onclick(); s = sheetMo();
  tra(cho.length - 1, MON); await nhanh();
  s.querySelector('.hk-gm').onclick({ target: dong(s, 'Bánh Thử Một') });
  s.querySelector('[data-xem]').onclick(); s = sheetMo();
  goiApi = [];
  await s.querySelector('[data-gui]').onclick(); await nhanh();
  var g3 = goiApi.filter(function (x) { return x[0] === 'vagabond.hop_thu_khach.gui_mon'; })[0];
  kq.lan_moi_khoa_moi = !!g3 && g3[1].khoa_gui !== g1[1].khoa_gui && g3[1].mon === '["M1"]';

  /* 5 */
  m.cua_so.mo = 0; ctx.htkVeSoan(el, 'HT-1', o);
  doc.body.children = doc.body.children.filter(function (c) { return c.className !== 'sh'; });
  toasts = [];
  el.querySelector('[data-v="mon"]').onclick();
  kq.het_gio_khong_mo = !sheetMo() && /Không nhắn được/.test(toasts[0] || '');

  /* 6 */
  m.cua_so.mo = 1;
  m.tin = [{ chieu: 'Ra', loai: 'Thẻ món', noi_dung: '[Thẻ món] x', the_mon: [MON[0], MON[1]], trang_thai: 'Đã gửi', nguon: 'Sales', ten_nguoi: 'Sales ca sáng', luc: '2026-12-09 09:31:00' },
    { chieu: 'Ra', loai: 'Thẻ món', noi_dung: '[Thẻ món] lỗi', the_mon: [MON[0]], trang_thai: 'Lỗi', loi: 'Kênh từ chối', nguon: 'Sales', luc: '2026-12-09 09:32:00' }];
  ctx.htkVeDaiTin(el, 'HT-1', o);
  var tw = el.querySelector('.hk-tinw');
  kq.khung_chat_ve_the = tw.querySelector('.hk-bbt').querySelectorAll('.hk-the').length === 2 && tw.innerHTML.indexOf('2 thẻ món') >= 0 &&
    tw.innerHTML.indexOf('https://vd.thu/a.jpg') >= 0;
  kq.the_loi_ve_nhu_tin = tw.querySelectorAll('.hk-bbt').length === 1 && tw.innerHTML.indexOf('[Thẻ món] lỗi') >= 0 && tw.innerHTML.indexOf('Chưa gửi được') >= 0;

  /* 7 (v789 BL-04, kiểm thử Sales 11/12): Xem trước 2 món, Chọn lại thêm món thứ ba thì câu kèm máy soạn ghi 3 món;
     câu Sales đã sửa thì Chọn lại không đè. Chạy đúng chuỗi bấm trên màn thật. */
  ctx.htkVeSoan(el, 'HT-1', o);
  doc.body.children = doc.body.children.filter(function (c) { return c.className !== 'sh'; });
  el.querySelector('[data-v="mon"]').onclick(); s = sheetMo();
  tra(cho.length - 1, MON); await nhanh();
  s.querySelector('.hk-gm').onclick({ target: dong(s, 'Bánh Thử Một') });
  s.querySelector('.hk-gm').onclick({ target: dong(s, 'Bánh Thử Hai') });
  s.querySelector('[data-xem]').onclick(); s = sheetMo();
  var c2 = s.querySelector('textarea').value;
  s.querySelector('[data-lai]').onclick(); s = sheetMo();
  if (cho.length && cho[cho.length - 1].ok) { tra(cho.length - 1, MON); await nhanh(); }
  s.querySelector('.hk-gm').onclick({ target: dong(s, 'Bánh Thử Ba') });
  s.querySelector('[data-xem]').onclick(); s = sheetMo();
  var c3 = s.querySelector('textarea').value;
  kq.chon_lai_cau_theo_so_moi = c2.indexOf('gửi chị 2 món') > 0 && c3.indexOf('gửi chị 3 món') > 0 && s.querySelector('[data-gui]').textContent === 'Gửi 3 món';
  var taS = s.querySelector('textarea'); taS.value = 'Câu Sales tự viết'; taS.oninput();
  s.querySelector('[data-lai]').onclick(); s = sheetMo();
  if (cho.length && cho[cho.length - 1].ok) { tra(cho.length - 1, MON); await nhanh(); }
  s.querySelector('.hk-gm').onclick({ target: dong(s, 'Bánh Thử Ba') });
  s.querySelector('[data-xem]').onclick(); s = sheetMo();
  kq.chon_lai_giu_cau_sales = s.querySelector('textarea').value === 'Câu Sales tự viết' && s.querySelector('[data-gui]').textContent === 'Gửi 2 món';
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
