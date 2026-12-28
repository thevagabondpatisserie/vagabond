/* Ca kiểm HÀNH VI v874: Bạn đồng hành và Đậu tích phước trên màn Chấm công (87-cham-cong.js).
 *
 * Nạp THẬT 87-cham-cong.js vào node với khung màn giả, máy chủ giả trả dữ liệu giả. Kiểm: máy chủ
 * không trả phần mới thì màn như cũ; cỡ bạn theo số ca; hộp Tặng đậu tích phước bấm hai lần chỉ gọi
 * một lần, món khác phải ghi tên; Hũ đậu bấm chip liên tiếp thì lời đáp cũ không vẽ đè, chỉ hạt
 * nhận được có tặng kèm chưa mời mới có nút "Đã được mời".
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/ban_dong_hanh_874.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }

function phanTu() {
  var el = { innerHTML: '', className: '', disabled: false, conTrongBody: false, setAttribute: function () {}, remove: function () { el.conTrongBody = false; } };
  return el;
}

function moi(traLoi) {
  var ra = { toast: [], api: [], html: '', khung: [] };
  var so = { ve: 0 };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object, Number: Number,
    location: { pathname: '/bep', search: '' }, window: {}, APPVER: '875', inNapJs: function () { return Promise.resolve(1); }, S: { user: 'nv@vi-du.test' },
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    errMsg: function (e) { return (e && e.message) || 'Lỗi'; },
    money: function (n) { return String(n); },
    posChipNut: function (attr, chu, dang) { return '<button type="button" ' + attr + ' data-dang="' + (dang ? 1 : 0) + '" style="">' + g.h(chu) + '</button>'; },
    frame: function (t, html, o) { ra.t = t; ra.html = html; ra.footer = (o && o.footer) || ''; ra.khung.push(html); return { querySelector: function () { return null; }, parentNode: null }; },
    toast: function (m) { ra.toast.push(m); },
    go: function () {}, sheet: function () {},
    api: function (m, a) { ra.api.push([m, a]); return traLoi(m, a); },
    document: {
      body: { appendChild: function (el) { el.conTrongBody = true; ra.ov = el; } },
      createElement: function () { return phanTu(); },
      querySelector: function () { return null; }, getElementById: function () { return null; }
    },
    setTimeout: setTimeout, navigator: {}, localStorage: { getItem: function () { return ''; }, setItem: function () {} }
  };
  /* vgbManNay đúng như 01-khung-app.js: số lần vẽ màn đổi thì lời đáp cũ bỏ. */
  g.vgbManNay = function (man) {
    var n = so.ve, m = 0;
    if (man) m = man.vgbLuot = (man.vgbLuot || 0) + 1;
    return function () { return n === so.ve && (!man || man.vgbLuot === m); };
  };
  g.dieuHuong = function () { so.ve++; };
  vm.createContext(g); require('./loc_gon_that.js')(g);
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  var goc = g.ccGanBam;
  g.ccGanBam = function (k, f) { ra.bam = f; return goc(k, f); };
  return g;
}

var ket = { dat: 0, hong: 0 }, cho = [];
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  cho.push(Promise.resolve().then(ham).then(function () { ket.dat++; console.log('  DAT   ' + ten); },
    function (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }));
}
function dem(s, x) { return s.split(x).length - 1; }
function nut(attr, gt) {
  var el = { disabled: false, getAttribute: function () { return gt; } };
  return { target: { closest: function (s) { return s === '[' + attr + ']' ? el : null; }, matches: function () { return false; } }, el: el };
}
function cho_xong() { return new Promise(function (r) { setTimeout(r, 0); }); }

ca('máy chủ chưa trả phần mới: không vẽ khối bạn đồng hành, không thẻ đậu', function () {
  var g = moi(function () { return Promise.resolve({}); });
  dung('khối trống', g.bdhKhoi({}, false) === '' && g.bdhKhoi(null, false) === '');
  dung('thẻ đậu trống', g.bdhTheDau({}, true) === '');
});

ca('cỡ bạn theo số ca: 0 Mới gặp, 19 còn 1 ca, 20 Thân quen, 60 Tri kỷ, số lạ là 0', function () {
  var g = moi(function () { return Promise.resolve({}); });
  var a = g.bdhCap(0), b = g.bdhCap(19), c = g.bdhCap(20), d = g.bdhCap(60), e = g.bdhCap('x');
  dung('0', a.ten === 'Mới gặp' && a.con === 20);
  dung('19', b.ten === 'Mới gặp' && b.con === 1 && b.ten_sau === 'Thân quen');
  dung('20', c.ten === 'Thân quen' && c.con === 40);
  dung('60', d.ten === 'Tri kỷ' && d.con === 0 && d.phan === 1);
  dung('lạ', e.ten === 'Mới gặp');
  var k = g.bdhKhoi({ ban_dong_hanh: { ma: 'meo-muop', so_ca: 42 } }, false);
  dung('khối có tên, chip cỡ, nút Đổi bạn', k.indexOf('Mèo mướp') >= 0 && k.indexOf('Thân quen · 42 ca') >= 0 && k.indexOf('Đổi bạn') >= 0);
  dung('chưa chọn thì mời chọn', g.bdhKhoi({ ban_dong_hanh: { ma: '', so_ca: 3 } }, false).indexOf('data-bdhchon') >= 0);
  dung('nhãn tặng kèm món khác dùng tên món', g.bdhTenKem({ kem: 'mon_khac', mon: 'Một ly nước mía' }) === 'Tặng kèm Một ly nước mía' && g.bdhTenKem({ kem: 'tra_sua' }) === 'Tặng kèm trà sữa');
});

ca('Tặng đậu tích phước: món khác phải ghi tên; bấm Tặng hai lần chỉ gọi máy chủ một lần, gửi đủ khoá, kem, mon', function () {
  var tra;
  var g = moi(function (m) { return m === 'vagabond.dau_tich_phuoc.gui' ? new Promise(function (r) { tra = r; }) : Promise.resolve({}); });
  g.ccKq = { dau: { moi: 0, cung_ca: [{ ma: 'E1', ten: 'Bảo Ngọc' }], tat_ca: [] } };
  var xong = 0;
  g.bdhGuiDau(null, function () { xong++; });
  var ov = g.ra.ov;
  dung('hộp mở, tên hộp đúng', ov.conTrongBody && ov.innerHTML.indexOf('Tặng đậu tích phước') >= 0);
  dung('đủ 7 hạt đậu', dem(ov.innerHTML, 'data-bdhkem=') === 7);
  ov.onclick(nut('data-bdhng', 'E1'));
  ov.onclick(nut('data-bdhgy', '0'));
  ov.onclick(nut('data-bdhkem', 'mon_khac'));
  dung('chọn món khác thì hiện ô Món gì', ov.innerHTML.indexOf('data-bdhmon') >= 0);
  ov.onclick(nut('data-bdhok', '1'));
  dung('chưa ghi món: báo, không gọi', g.ra.api.length === 0 && g.ra.toast.pop() === 'Ghi tên món bạn muốn tặng kèm.');
  ov.oninput({ target: { matches: function (s) { return s === '[data-bdhmon]'; }, value: 'Một ly nước mía' } });
  var n1 = nut('data-bdhok', '1');
  ov.onclick(n1); ov.onclick(nut('data-bdhok', '1'));
  dung('một lần gọi', g.ra.api.length === 1);
  var a = g.ra.api[0][1];
  dung('đủ dữ liệu', a.nguoi_nhan === 'E1' && a.kem === 'mon_khac' && a.mon === 'Một ly nước mía' && a.khoa && a.cau.indexOf('Cảm ơn') === 0);
  tra({ ma: 'DTP-1', ten: 'Bảo Ngọc' });
  return cho_xong().then(function () {
    dung('đóng hộp, báo, gọi màn sau', !ov.conTrongBody && g.ra.toast.pop() === 'Đã tặng một hạt đậu cho Bảo Ngọc.' && xong === 1);
  });
});

ca('Hũ đậu: bấm chip liên tiếp, lời đáp cũ về sau không vẽ đè; nút Đã được mời chỉ ở hạt nhận có tặng kèm chưa mời', function () {
  var cho2 = [];
  var g = moi(function (m, a) {
    if (m === 'vagabond.dau_tich_phuoc.hu_dau') return new Promise(function (r) { cho2.push({ a: a, r: r }); });
    return Promise.resolve({ da_moi: 1 });
  });
  var p1 = g.scrHuDau();
  g.bdhHuS.xem = 'gui';
  var p2 = g.scrHuDau();
  var DONG = [{ ma: 'D1', ten: 'Bảo Ngọc', cau: 'Cảm ơn', kem: 'tra_sua', da_moi: 0, luc: 'Hôm nay 08:00' },
    { ma: 'D2', ten: 'Thu Hà', cau: 'Vui', kem: '', luc: 'Hôm qua 21:00' },
    { ma: 'D3', ten: 'Lan Chi', cau: 'Cảm ơn chị', kem: 'ca_phe', da_moi: 1, luc: 'Thứ Năm 26/11' }];
  cho2[1].r({ dem: { nhan: 3, gui: 1 }, dong: [{ ma: 'G1', ten: 'Quốc Huy', cau: 'Cảm ơn anh', kem: 'do_ca', da_moi: 0, luc: 'Hôm nay 09:00' }] });
  return p2.then(function () {
    var moi2 = g.ra.html;
    cho2[0].r({ dem: { nhan: 3 }, dong: DONG });
    return p1.then(function () {
      dung('lời đáp cũ không vẽ đè', g.ra.html === moi2);
      dung('xem đã tặng: không có nút Đã được mời', g.ra.html.indexOf('data-bdhmoi') < 0 && g.ra.html.indexOf('Tặng Quốc Huy') >= 0);
      dung('chip đếm', g.ra.html.indexOf('>Nhận được <span>3</span><') >= 0 && g.ra.html.indexOf('>Đã tặng <span>1</span><') >= 0);
      g.bdhHuS.xem = 'nhan';
      var p3 = g.scrHuDau();
      cho2[2].r({ dem: { nhan: 3, cho_moi: 1, da_moi: 1 }, dong: DONG });
      return p3;
    }).then(function () {
      var html = g.ra.html;
      dung('một nút Đã được mời, đúng hạt D1', dem(html, 'data-bdhmoi=') === 1 && html.indexOf('data-bdhmoi="D1"') >= 0);
      dung('chip từng dòng', html.indexOf('Tặng kèm trà sữa · Chờ mời') >= 0 && html.indexOf('Tặng kèm cà phê · Đã mời') >= 0);
      dung('chữ từ 13 điểm', !/font-size:(1[0-2]|[0-9])px/.test(html));
      var b = nut('data-bdhmoi', 'D1');
      g.ra.bam(b); g.ra.bam(b);
      var goi = g.ra.api.filter(function (x) { return x[0] === 'vagabond.dau_tich_phuoc.da_moi'; });
      dung('bấm hai lần chỉ gọi một lần, đúng mã', goi.length === 1 && goi[0][1].ma === 'D1');
    });
  });
});

ca('Hũ đậu lỗi máy chủ: có câu lỗi và nút Thử lại; lỗi về muộn không vẽ đè màn mới', function () {
  var lan = 0, cho3 = [];
  var g = moi(function () { lan++; return new Promise(function (r, j) { cho3.push({ r: r, j: j }); }); });
  var p1 = g.scrHuDau(), p2 = g.scrHuDau();
  cho3[1].j(new Error('Mất mạng'));
  return p2.then(function () {
    dung('câu lỗi', g.ra.html.indexOf('Mất mạng') >= 0 && g.ra.html.indexOf('data-bdhlai') >= 0);
    var truoc = g.ra.khung.length;
    cho3[0].r({ dem: {}, dong: [] });
    return p1.then(function () {
      dung('lời đáp cũ không vẽ', g.ra.khung.length === truoc && lan === 2);
      g.ra.bam(nut('data-bdhlai', '1'));
      dung('bấm Thử lại trên khung lỗi thì tải lại', lan === 3);
    });
  });
});

ca('Góc tĩnh: chỉ hiện khi máy chủ trả phần mới; hai ô dùng hình webp mới; bấm nạp mã toàn màn hình rồi mở đúng loại, mất mạng thì báo', function () {
  var g = moi(function () { return Promise.resolve({}); });
  dung('không phần mới: không Góc tĩnh', g.bdhGocTinh({}) === '');
  var html = g.bdhGocTinh({ ban_dong_hanh: { ma: '', so_ca: 0 } });
  dung('hai ô', dem(html, 'data-bdhtinh=') === 2 && html.indexOf('Lần chuỗi tịnh tâm') >= 0 && html.indexOf('Gõ mõ tịnh khẩu') >= 0);
  dung('hình webp mới của bạn cá và hạt cái', html.indexOf('toan-man/ca-nghi.webp?v=875') >= 0 && html.indexOf('toan-man/cai-mo.webp?v=875') >= 0 && html.indexOf('tinh-tam/') < 0);
  dung('loại lạ không mở', g.bdhTinhTam('xx') === undefined);
  var nap = [], mo = [], loi = [];
  g.inNapJs = function (d) { nap.push(d); return Promise.resolve(1); };
  g.window.VGB_TINH_TAM = { mo: function (l) { mo.push(l); } };
  g.toast = function (m) { loi.push(m); };
  g.bdhTinhTam('mo');
  return Promise.resolve().then(function () { return Promise.resolve(); }).then(function () {
    dung('nạp đúng tệp có số phiên bản', nap.length === 1 && /^\/assets\/vagabond\/js\/tinh_tam_toan_man\.js\?v=/.test(nap[0]));
    dung('mở loại mõ toàn màn hình', mo.join() === 'mo' && loi.length === 0);
    g.inNapJs = function () { return Promise.reject(new Error('x')); };
    g.bdhTinhTam('chuoi');
    return Promise.resolve().then(function () { return Promise.resolve(); }).then(function () { return Promise.resolve(); });
  }).then(function () {
    dung('mất mạng: báo, không mở', loi.length === 1 && mo.length === 1);
    // Codex #808 loại 8: nạp chậm, nhân viên đã chuyển màn thì không mở lớp toàn màn hình che màn mới.
    var xong; g.inNapJs = function () { return new Promise(function (r) { xong = r; }); };
    g.bdhTinhTam('mo');
    g.dieuHuong();
    xong(1);
    return Promise.resolve().then(function () { return Promise.resolve(); }).then(function () {
      dung('đã chuyển màn trong lúc nạp: không mở', mo.length === 1 && loi.length === 1);
      var xong2; g.inNapJs = function () { return new Promise(function (r) { xong2 = r; }); };
      g.bdhTinhTam('chuoi'); xong2(1);
      return Promise.resolve().then(function () { return Promise.resolve(); }).then(function () {
        dung('vẫn ở màn cũ: mở bình thường', mo.length === 2 && mo[1] === 'chuoi');
      });
    });
  });
});

Promise.all(cho).then(function () {
  console.log(ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
});
