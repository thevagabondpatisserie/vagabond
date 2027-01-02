/* v1406: khách điền form quảng cáo trong Madeleine: danh sách, khung chat có nút gọi, mục Kết nối kênh. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1406_form_quang_cao.cjs --che-do bat --khung 390x844 --ra /tmp/anh1406
 */
'use strict';
var K = require('./kich_ban_729_hop_thu.cjs');
function lay(ten) { return K.filter(function (x) { return x.ten === ten; })[0]; }
var G = lay('hoi-thoai'), P = 'vagabond.hop_thu_khach.';
function du(cho, sdt) {
  var d = JSON.parse(JSON.stringify(G.du_lieu)), ds = d[P + 'danh_sach'].message, m = d[P + 'mo'].message;
  Object.assign(ds.ds[0], { kenh: 'form_qc', ten_hien: 'Khách Minh Hoạ', ten_kenh_khach: 'Khách Minh Hoạ', sdt: sdt, tin_cuoi: 'Khách điền form quảng cáo "Hộp Tết minh hoạ"', co_du_thao: 0, cho_tra_loi: cho, con: 'Còn 29 ngày' });
  ds.kenh.push({ ma: 'form_qc', ten: 'Form quảng cáo', nhan: 1 });
  ds.dem_kenh.form_qc = 1;
  m.ht = Object.assign({}, m.ht, ds.ds[0], { nguon_qc: '' });
  m.tin = [{ name: 'F1', chieu: 'Vào', loai: 'Chữ', nguon: 'Khách', trang_thai: 'Đã nhận', luc: '2026-11-20 09:28:00',
    noi_dung: 'Khách điền form quảng cáo "Hộp Tết minh hoạ":\nHọ tên: Khách Minh Hoạ\nSố điện thoại: ' + (sdt || '') + '\nBạn cần bao nhiêu hộp? 20 tới 50 hộp' }];
  m.ghi_chu = cho ? [] : [{ name: 'N1', noi_dung: 'Đã liên hệ khách.', luc: '2026-11-20 09:29:00', nguoi: '', ten_nguoi: 'Sales ca sáng' }];
  Object.assign(m, { con_cu: 0, du_thao: [], gui_bat: 0, cua_so: { mo: 1, con_giay: 2500000, mien_phi: 1, chu: 'Còn 29 ngày' } });
  return d;
}
function caiDat(ok) {
  var d = du(1, '0900000123');
  d[P + 'cai_dat'].message.ket_noi = { sua: 1, bat: 1, don_ve_erp: 0, len_don_erp: 0, pancake: [], khoa: {},
    form_qc: { luc: '2026-11-20 09:28:00', ok: ok, chu: ok ? '' : 'Meta từ chối. Mã Facebook ở Cài đặt lõi và API cần có quyền leads_retrieval, ads_management, pages_manage_ads, pages_read_engagement, pages_show_list.' },
    kenh: [{ ma: 'facebook', ten: 'Facebook', o_nhan: 'fb_nhan', o_gui: 'fb_gui', nhan: 1, gui: 1 }, { ma: 'form_qc', ten: 'Form quảng cáo', o_nhan: 'fqc_nhan', o_gui: '', nhan: 1, gui: 0 }] };
  return d;
}
async function moChat(t) { await lay('hop-thu').mo(t); await t.click('.hk-d'); await t.waitForSelector('.hk-goif'); await t.waitForTimeout(500); }
async function moCd(t) {
  await lay('cai-dat').mo(t);
  await t.evaluate(function () { Array.prototype.filter.call(document.querySelectorAll('.hk-kv'), function (e) { return /Lần lấy khách/.test(e.textContent); })[0].scrollIntoView({ block: 'center' }); });
  await t.waitForTimeout(300);
}
function kiem(mong) {
  return async function (t) {
    return t.evaluate(function (mong) {
      var loi = [], s = document.querySelector('.hk-soan');
      function co(q, n) { var c = s.querySelectorAll(q).length; if (c !== n) loi.push(q + ': mong ' + n + ', thấy ' + c); }
      co('textarea', 0); co('[data-goi1]', mong.goi); co('[data-nhanzl]', mong.goi); co('[data-dagoi]', mong.nut); co('[data-goilai]', mong.nut);
      var a = s.querySelector('[data-goi1]');
      if (a && a.getAttribute('href') !== 'tel:0900000123') loi.push('link gọi sai: ' + a.getAttribute('href'));
      s.querySelectorAll('.btn').forEach(function (b) { var r = b.getBoundingClientRect(); if (r.height < 44) loi.push('nút thấp: ' + b.textContent); if (b.scrollWidth > b.clientWidth + 1) loi.push('chữ tràn: ' + b.textContent); });
      return loi;
    }, mong);
  };
}
function man(ten, d, mo, k, chi) { return { ten: ten, cho: '.gwrap', du_lieu: d, mo: mo, kiem: k, chi: chi }; }
var MAY = ['1366x768'];
module.exports = [
  man('form-ds', du(1, '0900000123'), lay('hop-thu').mo, undefined, ['390x844']),
  man('form-chat', du(1, '0900000123'), moChat, kiem({ goi: 1, nut: 1 }), ['390x844']),
  man('form-da-goi', du(0, '0900000123'), moChat, kiem({ goi: 1, nut: 0 }), ['390x844']),
  man('form-khong-so', du(1, ''), moChat, kiem({ goi: 0, nut: 1 }), ['390x844']),
  man('form-cai-dat', caiDat(1), moCd, undefined, ['390x844']),
  man('form-cai-dat-loi', caiDat(0), moCd, undefined, ['390x844']),
  man('form-may', du(1, '0900000123'), lay('may-ba-cot').mo, kiem({ goi: 1, nut: 1 }), MAY)
];
