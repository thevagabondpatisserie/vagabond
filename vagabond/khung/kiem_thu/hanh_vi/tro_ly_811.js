/* v811 (#774 mục 7, anh Việt 14/12/2026): trợ lý học từ Sales, sổ tay chia mục, bộ đề. Chạy THẬT các hàm của
 * 97-hop-thu.js trên DOM giả (dom_gia.js), API giả, không mạng. Mỗi khoá in true khi đúng.
 *
 *   1. Cài đặt trợ lý: công tắc Tư liệu mới, sổ tay chia mục (thêm, xoá, giữ chữ đang gõ, nhãn Cần xem lại),
 *      Lưu cài đặt gửi tl_tu_lieu_moi và so_tay_muc.
 *   2. Màn Câu mẫu trợ lý: ba hàng chip có đếm, chip trạng thái từng dòng, ô tìm, rỗng có câu; Duyệt, Bỏ, Sửa gọi
 *      đúng hàm; người chỉ xem không có nút; công tắc mở chủ đề tự gửi.
 *   3. Màn Bộ đề: nút Muse Ember khoá khi chưa có khoá Meta; chạy gửi đúng mô hình; Lưu khoá; chip trạng thái.
 *   4. Tin đã gửi: Lưu làm câu mẫu, đánh giá Chưa tốt hỏi lý do.
 *
 *   node tro_ly_811.js [đường 97-hop-thu.js]
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');
var doc = dg.taiLieuGia();
var goiApi = [], toasts = [], traVe = {};
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Date: Date, Object: Object, parseInt: parseInt,
  setTimeout: function () { return 0; }, clearTimeout: function () {},
  location: { origin: 'https://app.vi-du.test' }, window: { innerWidth: 390, addEventListener: function () {} }, document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  money: function (n) { return String(n); }, anhMon: function () { return ''; }, toast: function (m) { toasts.push(m); }, vgbGo: function () {}, sheet: function () {},
  go: function () {},
  vgbODangGo: function () { return null; }, vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; },
  api: function (m, a) {
    if (m === 'vagabond.so_dia_chi.tien_do') return Promise.resolve({});
    goiApi.push([m, a]);
    return Promise.resolve(traVe[m] || { ok: 1 });
  }
};
vm.createContext(ctx); require('./loc_gon_that.js')(ctx);
vm.runInContext(src, ctx);

function moi() {
  doc.body.children.length = 0;
  var v = doc.createElement('div'); v.setAttribute('id', 'vgb'); doc.body.appendChild(v);
  var el = doc.createElement('div'); doc.body.appendChild(el);
  return el;
}
function nhanh() { return new Promise(function (ok) { setImmediate(ok); }); }
function sheetMo() { var s = doc.body.querySelectorAll('.sh'); return s.length ? s[s.length - 1] : null; }
function goi(m) { return goiApi.filter(function (g) { return g[0] === m; }); }
function cd() {
  return { duoc_sua: 1, bat: 1, tro_ly_bat: 0, che_do: 'a', che_do_ds: [{ ma: 'a', ten: 'Chế độ A', giai_thich: 'Giả' }],
    quan_trong: [], quan_trong_ds: [], kenh: [{ ma: 'zalo', ten: 'Zalo', nhan: 1, gui: 1 }], tu_dong_kenh: [], gio_tu: '08:00', gio_den: '21:00',
    so_tay: 'Sổ tay chung', tl_tu_lieu_moi: 0, tin_tu_dong: [], link_danh_gia: [],
    so_tay_muc: [{ tieu_de: 'Giao hàng', noi_dung: 'Giao trong bán kính cho phép.', cap_nhat: '2026-09-01', can_xem: 1 }] };
}

(async function () {
  var kq = {};
  /* 1. Cài đặt trợ lý. */
  var el = moi(), c = cd();
  ctx.htkVeCaiDat(el, c);
  kq.cd_co_cong_tac = !!el.querySelector('[data-tlmoi]') && el.querySelector('[data-tlmoi]').getAttribute('aria-checked') === 'false';
  kq.cd_muc_ve = el.querySelectorAll('[data-muc]').length === 1 && el.querySelector('[data-mtd]').value === 'Giao hàng';
  kq.cd_can_xem = el.innerHTML.indexOf('Cần xem lại') >= 0;
  el.querySelector('[data-mtd]').value = 'Giao hàng sửa';
  el.querySelector('[data-o="so_tay"]').value = 'Chung đang gõ';
  el.querySelector('[data-mthem]').onclick();
  kq.cd_them_giu_chu = el.querySelectorAll('[data-muc]').length === 2 && el.querySelector('[data-mtd]').value === 'Giao hàng sửa' &&
    el.querySelector('[data-o="so_tay"]').value === 'Chung đang gõ';
  el.querySelectorAll('[data-mnd]')[1].value = 'Dĩa giấy chỉ tặng khi khách hỏi.';
  el.querySelectorAll('[data-mtd]')[1].value = 'Dĩa nĩa';
  el.querySelector('[data-tlmoi]').onclick();
  kq.cd_bat_tu_lieu = c.tl_tu_lieu_moi === 1 && el.querySelector('[data-tlmoi]').getAttribute('aria-checked') === 'true' &&
    el.querySelectorAll('[data-mnd]')[1].value === 'Dĩa giấy chỉ tặng khi khách hỏi.';
  el.querySelectorAll('[data-mxoa]')[0].onclick();
  kq.cd_xoa_dung_muc = c.so_tay_muc.length === 1 && c.so_tay_muc[0].tieu_de === 'Dĩa nĩa';
  goiApi = [];
  await doc.getElementById('vgb').querySelector('[data-luucd]').onclick.call({});
  await nhanh();
  var luu = goi('vagabond.hop_thu_khach.luu_cai_dat')[0];
  var dl = luu ? JSON.parse(luu[1].du_lieu) : {};
  kq.cd_luu_gui = dl.tl_tu_lieu_moi === 1 && dl.so_tay_muc.length === 1 && dl.so_tay_muc[0].noi_dung === 'Dĩa giấy chỉ tặng khi khách hỏi.';
  el = moi(); ctx.htkVeCaiDat(el, cd()); goiApi = [];
  await doc.getElementById('vgb').querySelector('[data-luucd]').onclick.call({}); await nhanh();
  luu = goi('vagabond.hop_thu_khach.luu_cai_dat')[0];
  kq.cd_luu_tat_giu_tat = !!luu && JSON.parse(luu[1].du_lieu).tl_tu_lieu_moi === 0;
  var c2 = cd(); c2.duoc_sua = 0; el = moi(); ctx.htkVeCaiDat(el, c2);
  kq.cd_chi_xem = !el.querySelector('[data-mthem]') && !el.querySelector('[data-mxoa]') && el.querySelector('[data-tlmoi]').hasAttribute('disabled');

  /* 2. Màn Câu mẫu trợ lý. */
  var d = { dem: { 'Chờ duyệt': 2, 'Đã duyệt': 5, 'Bỏ': 1 }, chu_de: [{ ma: 'hoi_gia', ten: 'Hỏi giá', so: 2 }], duoc_duyet: 1,
    ds: [{ name: 'CM1', chu_de: 'hoi_gia', ten_chu_de: 'Hỏi giá', cau: 'Dạ bánh này 780.000 đ ạ', cau_khach: 'Bánh bao nhiêu', nguon: 'Sales gửi', trang_thai: 'Chờ duyệt' },
      { name: 'CM2', chu_de: '', ten_chu_de: 'Chung', cau: 'Dạ em cảm ơn anh/chị ạ', nguon: 'Rút từ hội thoại', trang_thai: 'Chờ duyệt' }] };
  var bc = { ngay: 14, dong: [{ ma: 'tu_van_chon', ten: 'Tư vấn chọn bánh', nguyen_van: 19, sua: 1, bo: 0, tong: 20, ti_le: 95 }],
    de_xuat: [{ ma: 'tu_van_chon', ten: 'Tư vấn chọn bánh' }], da_mo: [], mo_duoc: [{ ma: 'tu_van_chon', ten: 'Tư vấn chọn bánh' }, { ma: 'bao_quan', ten: 'Bảo quản' }], duoc_duyet: 1 };
  var lan = 0;
  traVe['vagabond.tro_ly_hoc.ds_cau_mau'] = d; traVe['vagabond.tro_ly_hoc.bao_cao'] = bc;
  el = moi();
  ctx.htkVeCm(el, d, bc, function () { lan++; return true; });
  var hang = el.querySelectorAll('[data-lcgo]');
  kq.cm_ba_hang_chip = hang.length === 3 && hang[0].innerHTML.indexOf('Chờ duyệt <b>2</b>') >= 0 && hang[1].innerHTML.indexOf('Hỏi giá <b>2</b>') >= 0 &&
    hang[2].innerHTML.indexOf('30 ngày') >= 0;
  kq.cm_chip_tung_dong = el.querySelectorAll('[data-cm]').every(function (r) { return r.innerHTML.indexOf('hk-tt va') >= 0; });
  kq.cm_o_tim = !!el.querySelector('[data-cmtim]');
  kq.cm_bao_cao_thu_gon_duoi_danh_sach = !el.querySelector('[data-mocd]') && el.querySelector('[data-cmbc]').innerHTML.indexOf('1 nên mở tự gửi') >= 0 &&
    el.innerHTML.indexOf('data-cm=') < el.innerHTML.indexOf('data-cmbc');
  el.querySelector('[data-cmbc]').onclick();
  kq.cm_nen_mo = el.innerHTML.indexOf('Nên mở') >= 0 && el.querySelectorAll('[data-mocd]').length === 2 && el.querySelector('[data-cmbc]').getAttribute('aria-expanded') === 'true';
  goiApi = [];
  el.querySelectorAll('[data-cm]')[0].querySelector('[data-cmd]').onclick(); await nhanh();
  var dy = goi('vagabond.tro_ly_hoc.duyet_cau_mau')[0];
  kq.cm_duyet = !!dy && dy[1].ten === 'CM1' && dy[1].trang_thai === 'Đã duyệt';
  el = moi(); ctx.htkVeCm(el, d, bc, function () { return true; });
  goiApi = [];
  var bo = el.querySelectorAll('[data-cm]')[1].querySelectorAll('[data-cmd]').filter(function (b) { return b.dataset.cmd === 'Bỏ'; })[0];
  bo.onclick(); await nhanh();
  kq.cm_bo = goi('vagabond.tro_ly_hoc.duyet_cau_mau').some(function (g) { return g[1].ten === 'CM2' && g[1].trang_thai === 'Bỏ'; });
  el = moi(); ctx.htkVeCm(el, d, bc, function () { return true; });
  el.querySelectorAll('[data-cm]')[0].querySelector('[data-cms]').onclick();
  var s = sheetMo();
  s.querySelector('[data-cmc]').value = 'Dạ bánh này 780.000 đ, anh/chị dùng hay làm quà ạ?';
  goiApi = [];
  await s.querySelector('[data-cmluu]').onclick.call(s.querySelector('[data-cmluu]')); await nhanh();
  var sua = goi('vagabond.tro_ly_hoc.duyet_cau_mau')[0];
  kq.cm_sua_gui_cau = !!sua && sua[1].cau === 'Dạ bánh này 780.000 đ, anh/chị dùng hay làm quà ạ?' && sua[1].trang_thai === 'Đã duyệt';
  el = moi(); ctx.htkVeCm(el, d, bc, function () { return true; });
  goiApi = [];
  el.querySelector('[data-mocd="tu_van_chon"]').onclick(); await nhanh();
  var mo = goi('vagabond.tro_ly_hoc.dat_chu_de_tu_gui')[0];
  kq.cm_mo_chu_de = !!mo && mo[1].chu_de === 'tu_van_chon' && mo[1].mo === 1;
  goiApi = [];
  el.querySelector('[data-cmrut]').onclick(); await nhanh();
  kq.cm_rut = goi('vagabond.tro_ly_hoc.rut_cau_mau').length === 1;
  /* v1422: Thêm câu mẫu. */
  traVe['vagabond.tro_ly_hoc.them_cau_mau'] = { them: 2, da_co: 0, duyet: 1 };
  el.querySelector('[data-cmthem]').onclick();
  var st = sheetMo(), nl = st.querySelector('[data-cmtl]');
  goiApi = []; await nl.onclick.call(nl); await nhanh();
  kq.cm_them_rong = !goi('vagabond.tro_ly_hoc.them_cau_mau').length;
  st.querySelector('[data-cmt]').value = 'Dạ câu một ạ\nDạ câu hai [ngày] ạ'; st.querySelector('[data-cmk]').value = 'khách hỏi';
  await nl.onclick.call(nl); await nhanh();
  var tm = goi('vagabond.tro_ly_hoc.them_cau_mau')[0], sau = goi('vagabond.tro_ly_hoc.ds_cau_mau')[0];
  kq.cm_them = !!tm && tm[1].chu === 'Dạ câu một ạ\nDạ câu hai [ngày] ạ' && tm[1].khi_nao === 'khách hỏi' && !!sau && sau[1].trang_thai === 'Đã duyệt';
  var d2 = JSON.parse(JSON.stringify(d)); d2.duoc_duyet = 0; var bc2 = JSON.parse(JSON.stringify(bc)); bc2.duoc_duyet = 0;
  el = moi(); ctx.htkVeCm(el, d2, bc2, function () { return true; });
  kq.cm_chi_xem = !el.querySelector('[data-cmd]') && !el.querySelector('[data-cmrut]') && el.querySelector('[data-mocd]').hasAttribute('disabled');
  ctx.HTK_CM.tt = 'Chờ duyệt';
  var d3 = JSON.parse(JSON.stringify(d)); d3.ds = [];
  el = moi(); ctx.htkVeCm(el, d3, null, function () { return true; });
  kq.cm_rong_co_cau = el.innerHTML.indexOf('Không có câu mẫu chờ duyệt') >= 0;

  /* 3. Màn Bộ đề. */
  var bd = { ds: [{ name: 'L1', mo_hinh: 'claude-thu', trang_thai: 'Xong', dat: 55, tong: 60, creation: '2026-12-14 22:00:00' },
    { name: 'L2', mo_hinh: 'muse-ember-1.1', trang_thai: 'Lỗi', dat: 0, tong: 60, creation: '2026-12-14 22:10:00', loi: 'Chạy bộ đề lỗi' }],
    co_khoa_meta: 0, mo_hinh_meta: ['muse-ember-1.1', 'muse-ember-1.0'], duoc_chay: 1 };
  traVe['vagabond.tro_ly_bo_de.ket_qua'] = bd;
  el = moi(); ctx.htkVeBd(el, bd, function () { return true; });
  var nut = el.querySelectorAll('[data-bdchay]');
  kq.bd_muse_khoa_khi_chua_khoa = nut.length === 2 && nut[1].hasAttribute('disabled') && !nut[0].hasAttribute('disabled');
  kq.bd_chip_dem = el.querySelector('.hk-lcg').innerHTML.indexOf('Tất cả <b>2</b>') >= 0 && el.querySelector('.hk-lcg').innerHTML.indexOf('Lỗi <b>1</b>') >= 0;
  kq.bd_chip_dong = el.innerHTML.indexOf('55/60 đạt') >= 0 && el.innerHTML.indexOf('hk-tt do') >= 0;
  goiApi = [];
  nut[0].onclick(); await nhanh();
  var ch = goi('vagabond.tro_ly_bo_de.chay')[0];
  kq.bd_chay_mo_hinh_dang_dung = !!ch && ch[1].mo_hinh === '';
  bd.co_khoa_meta = 1;
  el = moi(); ctx.htkVeBd(el, bd, function () { return true; });
  goiApi = [];
  el.querySelectorAll('[data-bdchay]')[1].onclick(); await nhanh();
  ch = goi('vagabond.tro_ly_bo_de.chay')[0];
  kq.bd_chay_muse = !!ch && ch[1].mo_hinh === 'muse-ember-1.1';
  el.querySelector('[data-bdkhoa]').value = 'khoa-gia';
  goiApi = [];
  el.querySelector('[data-bdluu]').onclick(); await nhanh();
  var kh = goi('vagabond.tro_ly_bo_de.luu_khoa_meta')[0];
  kq.bd_luu_khoa = !!kh && kh[1].khoa === 'khoa-gia';
  el.querySelector('[data-bdtt="Lỗi"]').onclick();
  kq.bd_loc_trang_thai = el.querySelectorAll('[data-bdlan]').length === 1;
  bd.duoc_chay = 0; el = moi(); ctx.htkVeBd(el, bd, function () { return true; });
  kq.bd_chi_xem = !el.querySelector('[data-bdchay]') && !el.querySelector('[data-bdkhoa]');

  /* 4. Tin đã gửi: lưu câu mẫu, đánh giá chưa tốt hỏi lý do. */
  el = moi();
  goiApi = [];
  ctx.htkTinRa(el, 'HT-1', { con: function () { return true; } }, { name: 'T9', noi_dung: 'Dạ em gửi anh menu ạ', chu_de: 'hoi_gia' });
  s = sheetMo();
  await s.querySelector('[data-luumau]').onclick.call(s.querySelector('[data-luumau]')); await nhanh();
  kq.tin_luu_mau = goi('vagabond.tro_ly_hoc.luu_cau_mau').some(function (g) { return g[1].tin === 'T9'; });
  ctx.htkTinRa(el, 'HT-1', { con: function () { return true; } }, { name: 'T9', noi_dung: 'Dạ em gửi anh menu ạ', chu_de: 'hoi_gia' });
  s = sheetMo();
  s.querySelector('[data-dgc]').onclick();
  s = sheetMo();
  goiApi = [];
  s.querySelectorAll('[data-ly]').filter(function (b) { return b.dataset.ly === 'Dài quá'; })[0].onclick(); await nhanh();
  var dgg = goi('vagabond.tro_ly_hoc.danh_gia')[0];
  kq.tin_chua_tot_ly_do = !!dgg && dgg[1].muc === 'chua_tot' && dgg[1].ly_do === 'Dài quá';
  ctx.htkTinRa(el, 'HT-1', { con: function () { return true; } }, { name: 'T8', noi_dung: 'Sales tự gõ' });
  s = sheetMo();
  kq.tin_sales_khong_danh_gia = !s.querySelector('[data-dgt]') && !!s.querySelector('[data-luumau]');
  kq.chu_danh_gia = ctx.htkChuDanhGia('chua_tot:Sai giá') === 'Chưa tốt (Sai giá)' && ctx.htkChuDanhGia('tot') === 'Tốt' && ctx.htkChuDanhGia('') === '';
  kq.ten_mo_hinh = ctx.htkTenMoHinh('muse-ember-1.1') === 'Muse Ember 1.1' && ctx.htkTenMoHinh('claude-sonnet-5-5') === 'Claude Sonnet 5.5';
  kq.ngay_gio = ctx.htkNgayGio('2026-12-14 22:40:00') === '14/12 22:40' && ctx.htkNgayGio('2026-09-01') === '01/09/2026';
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
