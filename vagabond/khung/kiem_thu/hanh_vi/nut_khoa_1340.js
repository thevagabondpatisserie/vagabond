/* v1351: ba nút Khoá Ra ca, Chỉ nhắc, Tắt trên mọi việc ở Giao việc tự động, form thêm việc và hộp việc (anh Việt 01/01/2027).
 * Nạp THẬT 87-cham-cong.js, 94-nhan-su-them.js. Chạy: node vagabond/khung/kiem_thu/hanh_vi/nut_khoa_1340.js */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }

function moi() {
  var ra = { toast: [], go: [] };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object, Number: Number,
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    money: function (n) { return String(Math.round(n || 0)).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
    posChipNut: function (attr, chu, dang, x, mau) { return '<button type="button" ' + attr + ' data-dang="' + (dang ? 1 : 0) + '" style="color:' + mau + '">' + g.h(chu) + '</button>'; },
    frame: function (t, html, opt) { ra.t = t; ra.html = html; ra.footer = (opt || {}).footer || ''; return { querySelector: function () { return null; } }; },
    toast: function (m) { ra.toast.push(m); },
    go: function (f) { ra.go.push(f); },
    coQuyenCaiDatNs: function () { return false; }, hasRole: function () { return false; },
    document: { querySelector: function () { return null; }, getElementById: function () { return null; } },
    setTimeout: setTimeout, navigator: {}, localStorage: { getItem: function () { return ''; }, setItem: function () {} }
  };
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('94-nhan-su-them.js'), g, { filename: '94-nhan-su-them.js' });
  return g;
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  try { ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}



function kq() {
  return { ban: 3, hom_nay: '2027-01-01', chon: { ca: [{ ma: 'FT', ten: 'Full Tối' }], diem: [] }, viec_ht: [{ ma: 'giay_bep', ten: 'Gửi giấy bếp', phu: 'a' }],
    cv: { cai_dat: { chan_dem: 1, muc_dat: 8, giu_video_ngay: 30, bao_khong: 1 }, mau: [], he_thong: {},
      quy_tac: [{ ma: 'q-1', ten: 'Đóng cửa', hoat_dong: 1, chan_ra: 0, doi_tuong: 'ca', gia_tri: ['FT'], viec: [{ ten: 'Tắt đèn' }], lap: 'ngay' }] } };
}
function bam(g, ham, sel, val) {
  return ham({ target: { closest: function (s) { return s === '[' + sel + ']' ? { getAttribute: function () { return val; } } : null; } } });
}
ca('mỗi việc đủ ba nút đúng nấc đang chọn, cao 44; phiếu Đếm hôm nay có Khoá, Tắt; không còn công tắc chung', function () {
  var g = moi(); g.cvCKq = kq(); g.ccGanBam = function () { }; g.cvCaiVe();
  var t = g.ra.html;
  dung('việc tự thêm', /data-cvqcd="q-1:2" aria-pressed="false"/.test(t) && /data-cvqcd="q-1:1" aria-pressed="true"/.test(t) && /data-cvqcd="q-1:0" aria-pressed="false"/.test(t));
  dung('việc hệ thống', /data-cvht="giay_bep:2" aria-pressed="false"/.test(t) && /data-cvht="giay_bep:0" aria-pressed="true"/.test(t));
  dung('đếm 10 món', /data-cvdem="1" aria-pressed="true"/.test(t) && /data-cvdem="0" aria-pressed="false"/.test(t) && (t.match(/data-cvdem=/g) || []).length === 2);
  dung('cao 44', (t.match(/data-cv(qcd|ht|dem)="[^>]*min-height:44px/g) || []).length === 8);
  dung('bỏ công tắc chung', t.indexOf('data-cvcong="chan_ra"') < 0 && t.indexOf('data-cvcong="chan_dem"') < 0);
  dung('nút thêm việc', g.ra.footer.indexOf('+ Thêm việc mới') >= 0);
});
ca('bấm nút nào chỉ gửi đúng việc đó, không mở form', function () {
  var g = moi(), gui = []; g.cvCKq = kq(); g.cvLuuKhoi = function (p) { gui.push(JSON.stringify(p)); return Promise.resolve(false); };
  bam(g, g.cvCaiBam, 'data-cvqcd', 'q-1:2'); bam(g, g.cvCaiBam, 'data-cvdem', '0'); bam(g, g.cvCaiBam, 'data-cvht', 'giay_bep:2');
  dung(gui.join(), gui.join() === '{"che_do":{"q-1":2}},{"cai_dat":{"chan_dem":0}},{"he_thong":{"giay_bep":2}}' && !g.ra.go.length);
});
ca('form thêm việc: ba nút, mặc định Chỉ nhắc; Khoá, Tắt, rồi Chỉ nhắc đổi đúng', function () {
  var g = moi(); g.cvCKq = kq(); g.cvQ = g.cvQMoi('', '2027-01-01'); g.ccGanBam = function () { }; g.cvQVe();
  dung('mặc định', /data-cvqnac="1" aria-pressed="true"/.test(g.ra.html) && g.ra.html.indexOf('data-cvqct="chan_ra"') < 0 && g.ra.html.indexOf('data-cvqct="hoat_dong"') < 0);
  bam(g, g.cvQBam, 'data-cvqnac', '2'); dung('khoá', g.cvQ.chan_ra === 1 && g.cvQ.hoat_dong === 1);
  bam(g, g.cvQBam, 'data-cvqnac', '0'); dung('tắt', g.cvQ.hoat_dong === 0);
  bam(g, g.cvQBam, 'data-cvqnac', '1'); dung('nhắc', g.cvQ.chan_ra === 0 && g.cvQ.hoat_dong === 1);
});
ca('đếm phiếu nhập đang Khoá: có lối Không làm được, mở màn vẫn hỏi hàng về chưa; Chỉ nhắc thì hỏi ngay', function () {
  function hop(khoa) {
    var g = moi(), x = { than: '', hoi: 0, box: {} };
    g.hopKhung = function (t, th) { x.than = th; return { box: x.box, ov: {}, dong: function () { } }; };
    g.hoiChon = function () { x.hoi++; return Promise.resolve(null); };
    g.ccMoViecHt({ ma: 'ht:dem_nhap', ht: 1, ten: 'Đếm', phu: '', k: 'chua', chan_ra: khoa, chua_ve: 1, mo: { loai: 'nhap_kho', ma: 'PN-1' } });
    return x;
  }
  var a = hop(1); dung('khoá', a.than.indexOf('Không làm được') >= 0 && a.hoi === 0);
  a.box.onclick({ target: { closest: function (s) { return s === '[data-ccht]' ? { getAttribute: function () { return 'mo'; } } : null; } } });
  dung('mở thì hỏi hàng về chưa', a.hoi === 1);
  var b = hop(0); dung('nhắc', b.than === '' && b.hoi === 1);
});
ca('giấy bếp mở Bảng thông báo ở Nhân sự; việc tự thêm Chỉ nhắc ghi rõ là không giữ Ra ca', function () {
  var g = moi(), mo = []; g.vgbGo = function (k) { mo.push(k); }; g.ccMoManHt({ loai: 'giay_bep' });
  dung(mo.join(), mo.join() === 'PH:NS');
  var v = { ma: 'V', ten: 'Lau kính', han: '21:00 - 22:00', k: 'chua', chu: 'Chưa làm', mau: 'y', chan_ra: 0 };
  dung('chỉ nhắc', g.ccTheViec({ ds: [v], xong: 0, tong: 1 }).indexOf('Chỉ nhắc, không giữ Ra ca · Hạn') >= 0);
  dung('khoá', g.ccTheViec({ ds: [Object.assign({}, v, { chan_ra: 1 })], xong: 0, tong: 1 }).indexOf('Chỉ nhắc') < 0);
});
console.log(ket.dat + ' dat, ' + ket.hong + ' hong');
process.exit(ket.hong ? 1 : 0);
