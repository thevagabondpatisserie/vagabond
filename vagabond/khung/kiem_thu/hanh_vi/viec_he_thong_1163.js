/* v1163: việc trên hệ thống trong thẻ Việc của ca và công tắc từng việc ở Giao việc tự động (anh Việt 28/12/2026).
 * Nạp THẬT 87-cham-cong.js, 94-nhan-su-them.js. Chạy: node vagabond/khung/kiem_thu/hanh_vi/viec_he_thong_1163.js */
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


function dong(ma, k, chan, mo) {
  return { ma: 'ht:' + ma, ht: 1, ten: 'Việc ' + ma, han: '', phu: 'Còn 2 phiếu · làm thế này', bang_chung: '', tt: k === 'xong' ? 'Xong' : (k === 'khong' ? 'Không làm được' : 'Chưa làm'),
    k: k, chu: k === 'xong' ? 'Đã xong' : 'Còn 2', mau: 'r', ai_xong: '', ly_do: '', chan_ra: chan, duoc_xong: 0, chung: 0, mo: mo || { loai: ma }, con: 2 };
}
function ve(ds, con) {
  var g = moi();
  g.ccKq = { co_ho_so: 1, dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, nut: { viec: 'ra', chu: 'Ra ca' }, bay_gio: '2026-12-29 13:58',
    ca: { ma: 'LC-1', ten_ca: 'Ca Sáng', gio: '06:00 - 14:00', ten_ngay: 'Hôm nay', vao: '05:58', diem: '' }, dk: [], chan: '', gan_day: [],
    viec: { ds: ds, xong: 0, tong: ds.length, con_chan: con, cau_chan: 'x', chan_bat: con ? 1 : 0 } };
  g.ccVe();
  return g;
}
ca('còn việc khoá: nút Ra ca khoá; chỉ còn việc nhắc: nút mở', function () {
  var t = ve([dong('nhan_hang', 'chua', 1), dong('khach_cho', 'chua', 0)], 1).ra.html;
  dung('khoá', /data-cccham="1"[^>]*aria-disabled="true"/.test(t) && t.indexOf('Còn 1 việc') >= 0);
  dung('dòng ghi còn mấy phiếu, không có Hạn', t.indexOf('Còn 2 phiếu') >= 0 && t.indexOf('Hạn ') < 0);
  dung('lời dặn', t.indexOf('máy tự ghi Đã xong') >= 0 && t.indexOf('mới Ra ca được') >= 0 && t.indexOf('đánh dấu Đã xong') < 0);
  t = ve([dong('khach_cho', 'chua', 0)], 0).ra.html;
  dung('mở', !/aria-disabled="true"/.test(t) && t.indexOf('mới Ra ca được') < 0);
});
ca('v1210: nút Ra ca nói rõ việc đang giữ; nhiều việc thì ghi số và kể tên', function () {
  function man(ten) {
    var g = ve([dong('chot_ket', 'chua', 1)], ten.length);
    g.ccKq.viec.con_ten = ten; g.ccVe();
    return g.ra.html;
  }
  var t = man(['Chốt két']);
  dung('nút ghi tên việc', t.indexOf('>Còn: Chốt két</span>') >= 0 && t.indexOf('Đang giữ Ra ca: Chốt két. Việc khác chưa xong vẫn Ra ca được.') >= 0);
  t = man(['A', 'B', 'C', 'D']);
  dung('bốn việc', t.indexOf('>Còn 4 việc</span>') >= 0 && t.indexOf('Đang giữ Ra ca: A, B, C và 1 việc nữa.') >= 0);
});
async function demNhap(mo, tra) {
  var v = dong('dem_nhap', 'chua', 0, mo); v.chua_ve = 1;
  var g = ve([v], 0), x = { api: [], mo: [], g: g };
  tra = tra.slice(); g.dmy = String;
  g.hoiChon = function () { return Promise.resolve(tra.shift()); };
  g.api = function (m, a) { x.api.push(m + ' ' + a.phieu); return Promise.resolve({ ok: 1 }); };
  g.vclMo = function (y) { x.mo.push(y.loai + ' ' + y.ma); };
  await g.ccMoDemNhap(v);
  return x;
}
var CHO = (async function () {
  var HAI = { loai: 'nhap_kho', ma: '', ds: [{ ma: 'N1', ten: 'Phiếu nhập N1' }, { ma: 'N2', ten: 'Phiếu nhập N2' }] }, MOT = { loai: 'nhap_kho', ma: 'N1' };
  var kq = [];
  for (var c of [[MOT, ['chua'], 'vagabond.viec_he_thong.hang_chua_ve N1', ''], [MOT, ['dem'], '', 'nhap_kho N1'], [MOT, [null], '', ''],
    [HAI, ['1', 'chua'], 'vagabond.viec_he_thong.hang_chua_ve N2', ''], [HAI, ['0', 'dem'], '', 'nhap_kho N1'], [HAI, [null], '', '']]) {
    var x = await demNhap(c[0], c[1]);
    kq.push([JSON.stringify(c[1]), x.api.join('|') === c[2] && x.mo.join('|') === c[3], x.api.join('|') + ' / ' + x.mo.join('|')]);
  }
  ca('v1210: việc đếm phiếu nhập hỏi hàng về chưa; chưa về thì báo đúng phiếu, về rồi thì mở đúng phiếu, thôi thì không làm gì', function () {
    kq.forEach(function (k) { dung(k[0] + ' ra ' + k[2], k[1]); });
  });
})();
ca('việc nhắc bấm là mở thẳng màn, đúng màn của từng loại, đúng phiếu khi chỉ còn một', function () {
  var goi = [];
  function chay(mo) {
    goi = [];
    var g = ve([dong('x', 'chua', 0, mo)], 0);
    ['scrPosChonQuay', 'scrHopThu'].forEach(function (n) { g[n] = function () { goi.push(n); }; });
    g.scrNhanDcXacNhan = function (m) { goi.push('nhan ' + m); }; g.scrVdView = function (m) { goi.push('vd ' + m); };
    g.vclMo = function (x) { goi.push('vcl ' + x.loai + ' ' + (x.ma || '')); };
    g.go = function (f) { f(); }; g.location = { href: '' };
    g.ccMoViec('ht:x');
    return goi.join('|') || g.location.href;
  }
  [[{ loai: 'chot_ket' }, 'scrPosChonQuay'], [{ loai: 'giao_hang', ma: 'V1' }, 'vd V1'], [{ loai: 'khach_cho' }, 'scrHopThu'],
    [{ loai: 'dem_banh', ma: 'QTHU|2027-01-02' }, '/kiem-banh?diem=QTHU&dem=1&ngay=2027-01-02'],
    [{ loai: 'nhan_hang', ma: 'P1' }, 'nhan P1'], [{ loai: 'nhap_kho', ma: 'N1' }, 'vcl nhap_kho N1'],
    [{ loai: 'xuat_kho', ma: 'X1' }, 'vcl xuat_kho X1'], [{ loai: 'chuyen_kho', ma: 'M1' }, 'vcl chuyen_kho M1'],
    [{ loai: 'gom_mua' }, 'vcl gom_mua '], [{ loai: 'don_mua', ma: 'D1' }, 'vcl don_mua D1']]
    .forEach(function (x) { var c = chay(x[0]); dung(JSON.stringify(x[0]) + ' ra ' + c, c === x[1]); });
});
function chonPhieu(loai, ds, chon) {
  var g = ve([dong('v', 'chua', 0, { loai: loai, ma: '', ds: ds })], 0), x = { mo: [], g: g };
  g.dmy = String; g.shortWh = function (k) { return String(k || '').split(' - ')[0]; };
  g.scrVdView = function (m) { x.mo.push('vd ' + m); }; g.scrNhanDcXacNhan = function (m) { x.mo.push('nhan ' + m); };
  g.go = function (f) { f(); }; g.vclMo = function (o) { x.mo.push(o.loai + ' ' + o.ma); };
  g.hoiChon = function (t, m, l) { x.ds = l; return Promise.resolve(chon); };
  g.ccMoViec('ht:v');
  return x;
}
function hop(k) {
  var g = ve([dong('nhan_hang', k, 1)], k === 'chua' ? 1 : 0), x = { than: '', dong: 0, gui: [], g: g };
  x.box = {}; g.hopKhung = function (t, th) { x.than = th; return { box: x.box, ov: {}, dong: function () { x.dong++; } }; };
  g.scrHangVeKho = 'HVK'; g.hoiChu = function () { return Promise.resolve('Máy treo'); };
  g.api = function (ten, a) { x.gui.push([ten, a]); return Promise.resolve({ ok: 1, viec: {} }); };
  g.errMsg = String; g.ccMoViec('ht:nhan_hang');
  x.bam = function (l) { x.box.onclick({ target: { closest: function (s) { return s === '[data-ccht]' ? { getAttribute: function () { return l; } } : null; } } }); };
  return x;
}
ca('việc khoá: hộp có Mở màn và Không làm được, không có nút Đã xong; đã báo kẹt thì chỉ còn mở màn; xong rồi thì không ra hộp', function () {
  var x = hop('chua');
  dung('hai lối', (x.than.match(/data-ccht=/g) || []).length === 2 && x.than.indexOf('Không làm được') >= 0 && x.than.indexOf('data-ccvc') < 0);
  x.bam('mo'); dung('mở màn', x.g.ra.go.pop() === 'HVK' && x.dong === 1);
  dung('đã báo', (hop('khong').than.match(/data-ccht=/g) || []).length === 1);
  x = hop('xong'); dung('xong', x.than === '' && x.g.ra.toast.length === 1);
});
ca('màn cài đặt: mỗi việc một hàng chip, việc nhắc không có chip Khoá; bấm chip chỉ gửi đúng việc đó', function () {
  var g = moi(), gui = [];
  g.cvCKq = { ban: 3, cv: { cai_dat: { chan_ra: 0 }, quy_tac: [], mau: [], he_thong: { nhan_hang: { che_do: 2 }, khach_cho: { che_do: 1 } } }, chon: {},
    viec_ht: [{ ma: 'nhan_hang', ten: 'Nhận hàng', khoa_duoc: 1, phu: 'a' }, { ma: 'khach_cho', ten: 'Khách chờ', khoa_duoc: 0, phu: 'b' }] };
  g.ccGanBam = function () { }; g.cvCaiVe();
  var t = g.ra.html;
  dung('chip khoá', t.indexOf('data-cvht="nhan_hang:2" aria-pressed="true"') >= 0 && t.indexOf('khach_cho:2') < 0);
  dung('tắt được cả hai', t.indexOf('data-cvht="nhan_hang:0"') >= 0 && t.indexOf('data-cvht="khach_cho:0"') >= 0);
  dung('cao 44', (t.match(/data-cvht="[^>]*min-height:44px/g) || []).length === 5);
  g.cvLuuKhoi = function (p) { gui.push(JSON.stringify(p)); return Promise.resolve(false); };
  g.cvCaiBam({ target: { closest: function (s) { return s === '[data-cvht]' ? { getAttribute: function () { return 'nhan_hang:0'; } } : null; } } });
  dung('gửi ' + gui, gui.join() === '{"he_thong":{"nhan_hang":0}}');
});
(async function () {
  await CHO;
  var x = hop('chua'); x.bam('khong');
  var hai = [{ ma: 'X1', ten: 'Phiếu X1', ngay: '2026-12-28', phu: '' }, { ma: 'X2', ten: 'Phiếu X2', ngay: '2026-12-29', phu: 'Kho D1 - KT' }];
  var cac = ['xuat_kho', 'nhan_hang', 'giao_hang', 'nhap_kho', 'chuyen_kho', 'don_mua'].map(function (l) { return chonPhieu(l, hai, '1'); });
  var p0 = chonPhieu('xuat_kho', hai, null), gm = chonPhieu('don_mua', [{ loai: 'gom_mua', ma: '', ten: 'Gom yêu cầu mua', ngay: '', phu: '2 yêu cầu' }, hai[0]], '0');
  await new Promise(function (r) { setTimeout(r, 20); });
  ca('Không làm được gửi đúng việc và lý do', function () { dung(JSON.stringify(x.gui), JSON.stringify(x.gui) === '[["vagabond.cong_viec.danh_dau",{"ma":"ht:nhan_hang","viec":"khong","ly_do":"Máy treo"}]]'); });
  ca('còn nhiều phiếu: việc nào cũng chọn trong đúng các phiếu máy đếm, mở đúng phiếu; bấm Thôi thì không mở gì', function () {
    dung(JSON.stringify(cac[0].ds), cac[0].ds.length === 2 && cac[0].ds[1].nhan === 'Phiếu X2' && cac[0].ds[1].mo_ta === '2026-12-29 · Kho D1');
    var ra = cac.map(function (x) { return x.mo.join(); }).join('|');
    dung(ra, ra === 'xuat_kho X2|nhan X2|vd X2|nhap_kho X2|chuyen_kho X2|don_mua X2');
    dung('Thôi', !p0.mo.length); dung('Gom yêu cầu mua ' + gm.mo, gm.mo.join() === 'gom_mua ');
  });
  console.log(ket.dat + ' dat, ' + ket.hong + ' hong');
  process.exit(ket.hong ? 1 : 0);
})();
