/* v1144 (anh Việt 28/12/2026): Zalo riêng chỉ chủ số Zalo xem. Chạy THẬT htkVeCaiDat, htkViecKhac, htkDong, htkVeDaiTin của
 * 97-hop-thu.js trên DOM giả, API giả, không mạng. Chặn thật nằm ở máy chủ; ca này kiểm màn không mời bấm việc máy chủ từ chối.
 *   node chat_rieng_1144.js [đường 97-hop-thu.js]     in JSON kết quả */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var doc = dg.taiLieuGia(), sh = null, goi = [], tra = {}, bao = [];
var ctx = {
  console: console, setTimeout: function () { return 0; }, clearTimeout: function () {}, location: { origin: 'https://app.vi-du.test' },
  window: { innerWidth: 390, addEventListener: function () {} }, document: doc,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  toast: function (x) { bao.push(x); }, vgbGo: function () {}, back: function () {}, sheet: function (ten, ds, cur, f) { sh = { ds: ds, chon: f }; },
  vgbODangGo: function () { return null; }, vgbVeGiuO: function (g, html) { g.innerHTML = html; return false; },
  api: function (m, a) { if (m === 'vagabond.so_dia_chi.tien_do') return Promise.resolve({}); goi.push([m, a]); return Promise.resolve(tra[m] || {}); }
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(TEP, 'utf8'), ctx);
var ra = {}, TR = 'pzl_800000000000000001', LUU = 'vagabond.hop_thu_khach.luu_ket_noi';
/* kieu: 'qt' quản trị, 'chu' chủ số Zalo chỉ có vai Sales, 'chuql' chủ là quản lý Sales, 'khac' Sales khác. */
function cd(kieu, rieng) {
  var thay = kieu !== 'khac';
  var kenh = [{ ma: 'zalo_cn', ten: 'Zalo cá nhân', o_nhan: 'zcn_nhan', o_gui: 'zcn_gui', nhan: 1, gui: 1 }], pc = [{ kenh: 'zalo_cn', ten: 'Zalo cá nhân', o_nguon: '', o_trang: 'pc_zcn_trang', o_ma: 'pc_zcn_ma', nguon: 'Pancake', trang: 'pzl_700000000000000001', co_ma: 1, tt: {} }];
  if (thay) {
    kenh.push({ ma: 'zalo_rieng', ten: 'Zalo riêng', o_nhan: 'zcr_nhan', o_gui: 'zcr_gui', nhan: 0, gui: 0 });
    pc.push({ kenh: 'zalo_rieng', ten: 'Zalo riêng', o_nguon: '', o_trang: 'pc_zcr_trang', o_ma: 'pc_zcr_ma', nguon: 'Pancake', trang: '', co_ma: 0, tt: {} });
  }
  return { duoc_sua: kieu === 'qt' || kieu === 'chuql' ? 1 : 0, bat: 1, tro_ly_bat: 0, che_do: 'a', che_do_ds: [{ ma: 'a', ten: 'A', giai_thich: 'Giả' }], quan_trong: [], quan_trong_ds: [], kenh: [], tu_dong_kenh: [],
    gio_tu: '08:00', gio_den: '21:00', so_tay: '', co_khoa_meta: 0, cua_nhan_meta: '/x',
    ket_noi: { sua: kieu === 'qt' ? 1 : 0, bat: 1, don_ve_erp: 0, len_don_erp: 0, khoa: {}, pancake: pc, kenh: kenh,
      rieng: thay ? Object.assign({ chu: kieu === 'qt' ? '' : 'chu@vi-du.test', ten: kieu === 'qt' ? '' : 'Chủ Giả', la_chu: kieu === 'qt' ? 0 : 1, duoc_doi: 1 }, rieng || {}) : null } };
}
function ve(kieu, rieng) { var el = doc.createElement('div'); doc.body.appendChild(el); ctx.htkVeCaiDat(el, cd(kieu, rieng)); return el; }
function o(el, q) { return el.querySelectorAll(q).length; }
async function luu(el) {
  el.querySelector('[data-kntrang="pc_zcr_trang"]').value = TR;
  el.querySelector('[data-knkhoa="pc_zcr_ma"]').value = 'ma-gia';
  el.querySelector('[data-kn="zcr_nhan"]').onclick();
  tra[LUU] = cd('chu').ket_noi;
  await el.querySelector('[data-luukn]').onclick();
  return goi.filter(function (x) { return x[0] === LUU; }).pop()[1].du_lieu;
}
(async function () {
  var v = doc.createElement('div'); v.setAttribute('id', 'vgb'); doc.body.appendChild(v);
  var el = ve('khac');
  ra.sales_khac_khong_thay = el.innerHTML.indexOf('Zalo riêng') < 0 && o(el, '[data-knchu]') === 0 && o(el, '[data-luukn]') === 0;

  el = ve('chu');
  ra.chu_thay_dung_phan_minh = o(el, '[data-knchu]') === 1 && o(el, '[data-luukn]') === 1 && o(el, '[data-kn]') === 2 && o(el, '[data-kntrang]') === 1;
  ra.chu_luu_dung_o = JSON.stringify(JSON.parse(await luu(el))) === JSON.stringify({ zcr_nhan: 1, pc_zcr_trang: TR, pc_zcr_ma: 'ma-gia' });
  el = ve('chuql');
  ra.quan_ly_la_chu_luu_dung_o = JSON.stringify(JSON.parse(await luu(el))) === JSON.stringify({ zcr_nhan: 1, pc_zcr_trang: TR, pc_zcr_ma: 'ma-gia' });

  el = ve('qt');
  ra.quan_tri_mot_nut_luu = o(el, '[data-luukn]') === 1 && o(el, '[data-knchu]') === 1 && o(el, '[data-kn="zcr_nhan"]') === 1;
  ra.quan_tri_khong_xem_nguoi_an = o(el, '[data-kpkds]') === 1;
  tra['vagabond.hop_thu_khach.ds_sales'] = [{ ma: 'chu@vi-du.test', ten: 'Chủ Giả' }];
  el.querySelector('[data-knchu]').onclick();
  await Promise.resolve(); await Promise.resolve(); await Promise.resolve();
  sh.chon(sh.ds[0]);
  ra.hien_ten_vua_chon = el.innerHTML.indexOf('Chủ Giả') >= 0;
  var g = JSON.parse(await luu(el));
  ra.quan_tri_chon_chu = g.zcr_chu === 'chu@vi-du.test' && g.zcr_nhan === 1 && !('zcn_nhan' in g);
  el = ve('qt', { chu: 'chu@vi-du.test', ten: 'Chủ Giả', duoc_doi: 0 });
  ra.dang_co_chat_khoa_nut_doi = el.querySelector('[data-knchu]').hasAttribute('disabled') && el.innerHTML.indexOf('Chỉ chính người này đổi được') >= 0;

  function viec(kenh) { ctx.htkViecKhac({ hkM: { ht: { kenh: kenh } } }, 'HT1', { khach: function () {} }); return sh.ds.map(function (x) { return x.value; }); }
  var r = viec('zalo_rieng'), c = viec('zalo_cn');
  ra.viec_khac = r.indexOf('soan') < 0 && r.indexOf('sales') < 0 && r.indexOf('kpk') >= 0 && r.indexOf('khach') >= 0 && c.indexOf('soan') >= 0 && c.indexOf('sales') >= 0;
  function dong(kenh) { return ctx.htkDong({ name: 'HT1', kenh: kenh, ten_hien: 'Khách Giả', tin_cuoi: 'chào', tin_cuoi_luc: '2026-12-28 10:00:00', tt_mau: 'va', tt_chu: 'Chưa trả lời' }); }
  ra.nhan_dong = dong('zalo_rieng').indexOf('Chỉ bạn thấy') >= 0 && dong('zalo_cn').indexOf('Chỉ bạn thấy') < 0;
  function cauMau(kenh) {
    var e = doc.createElement('div');
    e.innerHTML = '<div class="hk-dai"></div><div class="hk-gopw"></div><div class="hk-tinw"></div><div class="hk-soan"></div>';
    e.hkM = { ht: { name: 'HT1', kenh: kenh, ten_hien: 'Khách Giả' }, giai_doan: [], cua_so: { mo: 1, chu: 'Còn 30 ngày' }, du_thao: [], tin: [{ name: 'b', hoi_thoai: 'HT1', chieu: 'Ra', loai: 'Chữ', noi_dung: 'dạ vâng', luc: '2026-12-28 10:00:00', nguon: 'Sales', trang_thai: 'Đã gửi' }] };
    ctx.htkVeDaiTin(e, 'HT1', {});
    return e.querySelectorAll('[data-tinra]').length;
  }
  ra.luu_cau_mau = cauMau('zalo_rieng') === 0 && cauMau('zalo_cn') === 1;
  process.stdout.write(JSON.stringify(ra));
})().catch(function (e) { process.stdout.write(JSON.stringify({ loi: String(e && e.stack || e) })); });
