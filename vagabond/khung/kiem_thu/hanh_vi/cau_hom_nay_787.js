/* Ca kiểm HÀNH VI v787: Câu cho hôm nay, lời chào theo tên, Thở 3 nhịp trên màn Chấm công (87).
 *
 * Anh Việt 11/12/2026: dưới nút Vào ca có câu ngạn ngữ xoay vòng từ sách kinh điển Đông Tây,
 * lời chào theo tên, Thở 3 nhịp. Khung DOM giả chép từ cham_cong_703.js, nạp THẬT các phần
 * 87 tới 94. Dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/cau_hom_nay_787.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KM = doc('13-khuyen-mai.js'), KHO = doc('03-kho-chung-tu.js');
var TD = doc('60-tuyen-dung.js'), OB = doc('82-onboard.js'), TV = doc('84-thu-viec.js'), NV = doc('85-nhan-vien.js'), CHS = doc('86-chuyen-ho-so.js'), CC = ['87-cham-cong.js', '88-duyet-ns.js', '89-xep-lich.js', '90-bang-cong.js', '91-cai-dat-cham-cong.js', '92-dang-ky-ca.js', '93-quyen-ns.js', '94-nhan-su-them.js'].map(doc);

function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
var HAM = ['h', 'money', 'vgbChuan', 'vgbKhop', 'sheet', 'confirmSheet', 'promptSheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg')]).join('\n');

var TRA = null, MOI = null, NVKQ = null, TRA_THEO = {};

function dungMoi(vai) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body; tai.body.children.push(khung);
  var chan = new dg.ElementGia('div');
  chan.setAttribute('class', 'vf'); chan.parentNode = tai.body; tai.body.children.push(chan);
  var goi = [], toastDs = [], diDen = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object, RegExp: RegExp,
    Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN, encodeURIComponent: encodeURIComponent,
    S: { roles: vai, stack: [] }, frappe: { csrf_token: 'tk' },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html, opt) {
      khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; khung.oninput = null; that._t = t;
      chan.innerHTML = (opt && opt.footer) || ''; chan._nghe = {}; chan.onclick = null;
      return khung;
    },
    /* v706: go và back có chồng màn thật, để ca kiểm đúng đường lùi. */
    go: function (fn, rep) { if (rep && that.S.stack.length) that.S.stack[that.S.stack.length - 1] = fn; else that.S.stack.push(fn); return fn(); },
    back: function () { that.S.stack.pop(); var f = that.S.stack[that.S.stack.length - 1]; return f ? f() : null; },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    navigator: { clipboard: { writeText: function () { return Promise.resolve(); } } },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var t = TRA_THEO[duong];
      if (t instanceof Error) return Promise.reject(t);
      return Promise.resolve(JSON.parse(JSON.stringify(t === undefined ? { ok: 1 } : (typeof t === 'function' ? t(ts) : t))));
    }
  };
  that.window = that;
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(TD, that, { filename: '60-tuyen-dung.js' });
  vm.runInNewContext(OB, that, { filename: '82-onboard.js' });
  vm.runInNewContext(TV, that, { filename: '84-thu-viec.js' });
  vm.runInNewContext(NV, that, { filename: '85-nhan-vien.js' });
  vm.runInNewContext(CHS, that, { filename: '86-chuyen-ho-so.js' });
  CC.forEach(function (m, i) { vm.runInNewContext(m, that, { filename: 'cc-' + i + '.js' }); });
  that.hoiCo = function (td) { that._hoi = td; return Promise.resolve(that._dongY !== false); };
  that.hoiChu = function (td, nhan) { that._hoiChu = (that._hoiChu || []).concat([nhan]); return Promise.resolve((that._traLoi || []).shift()); };
  that.hoiNgay = function () { return Promise.resolve((that._ngay || []).shift() || ''); };
  that.hoiChonNhieu = function () { return Promise.resolve(that._chonNhieu || null); };
  that.obDmy = function (s) { var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/); return m ? m[3] + '/' + m[2] + '/' + m[1] : ''; };
  /* Màn khác mà các màn này mở: ghi lại để ca kiểm biết đã mở đúng màn với đúng mã. */
  that.scrObPhieu = function (uv, ma) { diDen.push(['onboard', uv || '', ma || '']); };
  that.scrHsns = function (ma) { diDen.push(['ho_so', ma || '']); };
  return { g: that, tai: tai, khung: khung, chan: chan, goi: goi, toast: toastDs, di: diDen };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function tick() { return new Promise(function (r) { setTimeout(r, 5); }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function sheet(m) { var ds = m.tai.body.children.filter(function (x) { return x !== m.khung && x !== m.chan; }); return ds.length ? ds[ds.length - 1] : null; }
function bam(el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function q(m, chon) { return m.khung.querySelectorAll(chon)[0] || m.chan.querySelectorAll(chon)[0]; }
function go(m, el, v) { el.value = v; el.dispatchEvent(dg.suKien('input', {}, el)); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.thu_viec.' + t; }); }

var HN = '2026-12-01';
function goiCua(m, d) { return m.goi.filter(function (x) { return x.duong === d; }); }
function nutTheoChu(el, ch) { var ds = el.querySelectorAll('button'); for (var i = 0; i < ds.length; i++) if (chu(ds[i]).indexOf(ch) >= 0) return ds[i]; return null; }
function luaChon(s, ch) { var ds = s.querySelectorAll('.shi'); for (var i = 0; i < ds.length; i++) if (chu(ds[i]).indexOf(ch) === 0) return ds[i]; return null; }


function kqVao(them) {
  return Object.assign({ co_ho_so: 1, ho_ten: 'Trần Thử Ngọc', dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, nut: { viec: 'vao', chu: 'Vào ca' }, bay_gio: '2026-12-01 05:52',
    ca: { ma: 'L1', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', ten_ngay: 'Hôm nay 01/12', diem: 'Điểm Mẫu' }, chup_anh: 0, kiem: 'wifi_dinh_vi',
    dk: [{ k: 'wifi', ok: 1, chu: 'Wifi công ty' }], gan_day: [] }, them || {});
}
function khoGia() { var d = {}; return { getItem: function (k) { return k in d ? d[k] : null; }, setItem: function (k, v) { d[k] = String(v); }, _d: d }; }
function moMan(kq, rnd) {
  TRA_THEO = { 'vagabond.cham_cong.cua_toi': kq };
  var m = dungMoi([]);
  m.g.localStorage = khoGia();
  var ds = (rnd || []).slice();
  m.g.Math = Object.create(Math);
  m.g.Math.random = function () { return ds.length ? ds.shift() : 0.5; };
  return m;
}
function viTri(m, chon) { var s = m.khung.innerHTML || ''; return s.indexOf(chon); }

(async function () {
  var G = dungMoi([]).g;

  await ca('lời chào theo buổi và đủ họ tên; thiếu giờ, thiếu tên vẫn có câu chào', async function () {
    bang('sáng', G.ccLoiChao('2026-12-01 05:52', 'Trần Thử Ngọc'), 'Chào buổi sáng, Trần Thử Ngọc');
    bang('10:59 còn sáng', G.ccLoiChao('2026-12-01 10:59', 'Ngọc'), 'Chào buổi sáng, Ngọc');
    bang('trưa', G.ccLoiChao('2026-12-01 11:00', 'Lê Nam'), 'Chào buổi trưa, Lê Nam');
    bang('chiều', G.ccLoiChao('2026-12-01 13:00', 'Lê Nam'), 'Chào buổi chiều, Lê Nam');
    bang('tối', G.ccLoiChao('2026-12-01 18:00', '  Lê   Nam  '), 'Chào buổi tối, Lê Nam');
    bang('nửa đêm là tối', G.ccLoiChao('2026-12-01 23:59', 'Nam'), 'Chào buổi tối, Nam');
    bang('thiếu giờ', G.ccLoiChao('', 'Nam'), 'Chào, Nam');
    bang('thiếu tên', G.ccLoiChao('2026-12-01 05:00', ''), 'Chào buổi sáng');
  });

  await ca('chọn câu: không bao giờ trùng câu vừa hiện, phủ đủ mọi câu khác; số trước hỏng vẫn chọn trong khoảng', async function () {
    var n = G.CC_CAU.length;
    for (var truoc = 0; truoc < n; truoc++) {
      var gap = {};
      for (var k = 0; k <= 200; k++) {
        var i = G.ccChonCau(n, truoc, k / 200);
        dung('trong khoảng ' + i, i >= 0 && i < n && i === Math.floor(i));
        dung('trùng câu trước ' + truoc, i !== truoc);
        gap[i] = 1;
      }
      bang('phủ đủ câu khác khi trước là ' + truoc, Object.keys(gap).length, n - 1);
    }
    [-1, NaN, n, 2.5, 'x', null, undefined].forEach(function (t) {
      var i = G.ccChonCau(n, t, 0.999999);
      dung('trước hỏng ' + t + ' cho ' + i, i >= 0 && i < n);
    });
    bang('một câu', G.ccChonCau(1, 0, 0.7), 0);
    bang('r = 1 vẫn trong khoảng', G.ccChonCau(5, 4, 1) < 5 && G.ccChonCau(5, 4, 1) !== 4, true);
  });

  await ca('bộ câu: đủ ba mươi lăm câu trở lên, mỗi câu có lời, tác giả, ý cho ca; không trùng; không có gạch dài', async function () {
    var ds = G.CC_CAU, thay = {};
    dung('đủ câu: ' + ds.length, ds.length >= 35);
    ds.forEach(function (q, i) {
      dung('câu ' + i + ' thiếu phần', q.c && q.tg && q.y && q.c.length <= 200);
      dung('câu ' + i + ' trùng', !thay[q.c]); thay[q.c] = 1;
      dung('câu ' + i + ' có gạch dài', !/[\u2013\u2014]/.test(q.c + q.tg + q.tp + q.y));
    });
    var tg = {}; ds.forEach(function (q) { tg[q.tg] = 1; });
    ['Lão Tử', 'Aristotle', 'Plato', 'Machiavelli', 'Khổng Tử', 'Marcus Aurelius'].forEach(function (t) { dung('thiếu tác giả ' + t, tg[t]); });
  });

  await ca('nút Vào ca: lời chào ở đầu thẻ, thẻ Câu cho hôm nay ngay dưới nút có tác giả, ý cho ca, nút Câu khác cao 44 và dòng Thở 3 nhịp', async function () {
    var m = moMan(kqVao(), [0]);
    await m.g.scrCc(); await tick();
    var c = chu(m.khung);
    dung('lời chào', c.indexOf('Chào buổi sáng, Trần Thử Ngọc') >= 0);
    var the = q(m, '[data-ccthecau]');
    dung('có thẻ câu', !!the);
    var q0 = m.g.CC_CAU[+q(m, '[data-cccau]').getAttribute('data-cccau')];
    dung('đúng câu đang hiện', chu(the).indexOf(q0.c) >= 0 && chu(the).indexOf(q0.tg) >= 0 && chu(the).indexOf('Ý cho ca hôm nay: ' + q0.y) >= 0);
    dung('nút Câu khác cao 44', /min-height:44px/.test(q(m, '[data-cccaukhac]').getAttribute('style')));
    dung('có Thở 3 nhịp', !!q(m, '[data-cctho]'));
    dung('nhãn Pháp ngữ hôm nay', chu(the).indexOf('PHÁP NGỮ HÔM NAY') >= 0);
    dung('thẻ câu ngay sau nút chấm', viTri(m, 'data-cccham') < viTri(m, 'data-ccthecau') && viTri(m, 'data-ccthecau') < viTri(m, 'data-ccdk'));
  });

  await ca('v1171 Khách gửi lời khen: ngay dưới Pháp ngữ, năm sao vẽ tay khác nhau, chữ khách không thành thẻ HTML; không có câu thì không có thẻ', async function () {
    var m = moMan(kqVao({ loi_khen: { cau: 'Bánh ngon <b>lắm</b>', cua_hang: '9 Phố Mẫu', thang: '12/2026' } }), [0]);
    await m.g.scrCc(); await tick();
    var the = q(m, '[data-cckhen]');
    dung('có thẻ', the && chu(the).indexOf('KHÁCH GỬI LỜI KHEN') >= 0 && chu(the).indexOf('Khách đánh giá trên Google, 9 Phố Mẫu, tháng 12/2026') >= 0);
    dung('chữ khách không thành thẻ', m.g.ccTheKhen({ loi_khen: { cau: 'Bánh ngon <b>lắm</b>' } }).indexOf('Bánh ngon &lt;b&gt;lắm&lt;/b&gt;') >= 0);
    dung('ngay sau Pháp ngữ', viTri(m, 'data-ccthecau') < viTri(m, 'data-cckhen') && viTri(m, 'data-cckhen') < viTri(m, 'data-ccdk'));
    var sao = {}; [0, 1, 2, 3, 4].forEach(function (i) { sao[m.g.ccSaoTay(i)] = 1; });
    dung('năm ngôi khác nhau, vẽ lại vẫn thế', Object.keys(sao).length === 5 && m.g.ccSaoTay(2) === m.g.ccSaoTay(2) && !/NaN/.test(Object.keys(sao).join('')));
    var ra = moMan(kqVao({ nut: { viec: 'ra', chu: 'Ra ca' }, loi_khen: { cau: 'Bánh ngon' } }));
    await ra.g.scrCc(); await tick();
    dung('lúc Ra ca cũng có', !!q(ra, '[data-cckhen]'));
    var kh = moMan(kqVao({ loi_khen: null })); await kh.g.scrCc(); await tick();
    dung('không có câu', !q(kh, '[data-cckhen]') && !!q(kh, '[data-ccthecau]'));
  });

  await ca('nút Ra ca: thẻ việc của ca đứng trước thẻ câu, không có dòng Thở 3 nhịp', async function () {
    var m = moMan(kqVao({ nut: { viec: 'ra', chu: 'Ra ca' }, viec: { chan_bat: 1, xong: 1, tong: 2, ds: [{ ma: 'V1', ten: 'Lau tủ bánh', xong: 0, bat_buoc: 1 }] } }));
    await m.g.scrCc(); await tick();
    dung('có thẻ câu', !!q(m, '[data-ccthecau]'));
    dung('không Thở 3 nhịp', !q(m, '[data-cctho]'));
    var viec = viTri(m, 'data-ccthe-viec');
    dung('có thẻ việc', viec >= 0);
    dung('việc trước câu', viec < viTri(m, 'data-ccthecau'));
  });

  await ca('bấm Câu khác: đổi sang câu khác ngay trên màn, không gọi máy chủ, giữ dòng Thở, lưu câu vào máy', async function () {
    var m = moMan(kqVao(), [0, 0]);
    await m.g.scrCc(); await tick();
    var dau = q(m, '[data-cccau]').getAttribute('data-cccau'), goiTruoc = m.goi.length;
    bam(q(m, '[data-cccaukhac]')); await tick();
    var sau = q(m, '[data-cccau]').getAttribute('data-cccau');
    dung('đổi câu ' + dau + ' thành ' + sau, sau !== dau);
    bang('chỉ một thẻ câu', m.khung.querySelectorAll('[data-ccthecau]').length, 1);
    bang('không gọi máy chủ', m.goi.length, goiTruoc);
    dung('còn dòng Thở', !!q(m, '[data-cctho]'));
    bang('lưu vào máy', m.g.localStorage.getItem('vgb_cau_cc'), sau);
  });

  await ca('mở lại màn sau hơn 2 phút: câu khác câu đã lưu trong máy; vẽ lại ngay sau lượt chấm: giữ câu đang đọc', async function () {
    var m = moMan(kqVao(), [0.5, 0.5, 0.5]);
    await m.g.scrCc(); await tick();
    var a = q(m, '[data-cccau]').getAttribute('data-cccau');
    await m.g.scrCc(); await tick();
    bang('vẽ lại liền: giữ câu', q(m, '[data-cccau]').getAttribute('data-cccau'), a);
    var thatNow = Date.now;
    m.g.Date = { parse: Date.parse, now: function () { return thatNow() + 3 * 60000; } };
    await m.g.scrCc(); await tick();
    m.g.Date = Date;
    var b = q(m, '[data-cccau]').getAttribute('data-cccau');
    dung('mở lại: đổi câu ' + a + ' thành ' + b, b !== a);
    var m2 = moMan(kqVao(), [0.5]);
    m2.g.localStorage.setItem('vgb_cau_cc', b);
    await m2.g.scrCc(); await tick();
    dung('máy mới mở: khác câu đã lưu', q(m2, '[data-cccau]').getAttribute('data-cccau') !== b);
  });

  await ca('Thở 3 nhịp: hít 4 giây, thở ra 6 giây, đủ 3 nhịp là 30 giây rồi xong', async function () {
    bang('giây 0', G.ccThoLuc(0), { xong: 0, nhip: 1, chu: 'Hít vào', con: 4, to: 1 });
    bang('giây 3', G.ccThoLuc(3).chu + G.ccThoLuc(3).con, 'Hít vào1');
    bang('giây 4', G.ccThoLuc(4), { xong: 0, nhip: 1, chu: 'Thở ra', con: 6, to: 0 });
    bang('giây 9', G.ccThoLuc(9).con, 1);
    bang('giây 10 nhịp 2', [G.ccThoLuc(10).nhip, G.ccThoLuc(10).chu], [2, 'Hít vào']);
    bang('giây 29', [G.ccThoLuc(29).nhip, G.ccThoLuc(29).chu, G.ccThoLuc(29).con], [3, 'Thở ra', 1]);
    bang('giây 30 xong', G.ccThoLuc(30).xong, 1);
    bang('số hỏng', G.ccThoLuc(-5).chu, 'Hít vào');
  });

  await ca('bấm Thở 3 nhịp: hộp gắn vào body, đếm nhịp, nút Xong cao 48 đóng hộp và dừng đồng hồ', async function () {
    var m = moMan(kqVao());
    var hen = [], dung2 = [];
    m.g.setInterval = function (f) { hen.push(f); return hen.length; };
    m.g.clearInterval = function (id) { dung2.push(id); };
    await m.g.scrCc(); await tick();
    bam(q(m, '[data-cctho]')); await tick();
    var hop = m.tai.getElementById('ccThoHop');
    dung('có hộp', !!hop);
    dung('gắn thẳng vào body', hop.parentNode === m.tai.body);
    dung('đang hít vào', chu(hop).indexOf('Hít vào') >= 0 && chu(hop).indexOf('Nhịp 1 trên 3') >= 0);
    for (var s = 0; s < 30; s++) hen[0]();
    dung('xong 3 nhịp', chu(hop).indexOf('Sẵn sàng vào ca') >= 0);
    dung('dừng đồng hồ khi xong', dung2.length >= 1);
    var xong = hop.querySelectorAll('[data-ccthoxong]')[0];
    dung('nút Xong cao 48', /min-height:48px/.test(xong.getAttribute('style')));
    bam(xong); await tick();
    dung('đóng hộp', !m.tai.getElementById('ccThoHop'));
    bang('không gọi chấm', goiCua(m, 'vagabond.cham_cong.cham').length, 0);
  });

  await ca('chữ trên thẻ câu đều từ 13 điểm; câu có ký tự đặc biệt được thoát', async function () {
    var m = moMan(kqVao());
    await m.g.scrCc(); await tick();
    var s = q(m, '[data-ccthecau]').outerHTML || m.khung.innerHTML;
    (s.match(/font-size:(\d+)px/g) || []).forEach(function (x) { dung(x, +x.match(/\d+/)[0] >= 13); });
    var cu = m.g.CC_CAU[0].c;
    m.g.CC_CAU[0].c = '<b>thử</b> & "x"';
    var html = m.g.ccTheCau(0, true);
    m.g.CC_CAU[0].c = cu;
    dung('thoát', html.indexOf('<b>') < 0 && html.indexOf('&lt;b&gt;') >= 0);
  });

  await ca('Codex #738: hộp Thở thuộc khung hộp thoại chung (hopTren nhận), Escape đóng hộp, dừng đồng hồ', async function () {
    var m = moMan(kqVao());
    var dung2 = [];
    m.g.setInterval = function () { return 7; };
    m.g.clearInterval = function (id) { dung2.push(id); };
    vm.runInNewContext(['hopTren', 'hopDong', 'hopDangSua', 'vgbGiuTieuDiem', 'hopPhim'].map(function (t) { return layHam(NEN, t); }).join('\n'), m.g, { filename: 'hop-nen.js' });
    await m.g.scrCc(); await tick();
    bam(q(m, '[data-cctho]')); await tick();
    var hop = m.tai.getElementById('ccThoHop');
    dung('hopTren nhận hộp Thở', m.g.hopTren() === hop);
    var xong = hop.querySelectorAll('[data-ccthoxong]')[0];
    xong.focus();
    /* Tab giữ trong hộp: DOM giả không hiểu bộ chọn của hopPhim, đo bằng Chromium thật (kich_ban Thở, phím Tab). */
    m.g.hopPhim({ key: 'Escape', target: xong, preventDefault: function () {}, stopPropagation: function () {} });
    await tick();
    dung('Escape đóng hộp', !m.tai.getElementById('ccThoHop'));
    dung('dừng đồng hồ', dung2.indexOf(7) >= 0);
  });

  await ca('anh Việt 11/12: câu dưới nút khi phải chụp ảnh là "Chụp ảnh để chấm công vào ca" (ra ca khi nút là Ra ca)', async function () {
    var m = moMan(kqVao({ chup_anh: 1, anh_dang_ky: 'Đã duyệt' }));
    await m.g.scrCc(); await tick();
    dung('vào ca', chu(m.khung).indexOf('Chụp ảnh để chấm công vào ca.') >= 0);
    dung('không còn câu cũ', chu(m.khung).indexOf('chụp một ảnh là xong') < 0);
    var m2 = moMan(kqVao({ chup_anh: 1, anh_dang_ky: 'Đã duyệt', nut: { viec: 'ra', chu: 'Ra ca' } }));
    await m2.g.scrCc(); await tick();
    dung('ra ca', chu(m2.khung).indexOf('Chụp ảnh để chấm công ra ca.') >= 0);
  });

  /* v1235 (anh Việt 30/12/2026): nút tròn có mũi tên đổi thành cánh cửa. */
  await ca('nút hình cửa: Vào ca nền xanh, cửa mở; Ra ca nền cam, cửa đóng; còn việc thì xám, cửa đóng', async function () {
    var ten = kqVao({}).ho_ten, luc = kqVao({}).bay_gio, mau = G.ccCuaMau(ten, luc);
    function net(t) { return (t.match(/ d="[^"]*"/g) || []).join(); }
    function laCua(n, mo) { return net(n.innerHTML).indexOf(net(G.CC_CUA.ve(mau, mo, 7))) >= 0; }
    async function nut(them) { var m = moMan(kqVao(them)); await m.g.scrCc(); await tick(); return m.khung.querySelector('[data-cccham]'); }
    var v = await nut({}), r = await nut({ nut: { viec: 'ra', chu: 'Ra ca' } });
    var x = await nut({ nut: { viec: 'ra', chu: 'Ra ca' }, viec: { ds: [], xong: 0, tong: 1, con_chan: 1, con_ten: ['Lau quầy'], chan_bat: 1 } });
    bang('màu', [v, r, x].map(function (n) { return n.getAttribute('data-ccmau'); }), ['xanh', 'cam', 'xam']);
    dung('vào: mở', laCua(v, 1) && !laCua(v, 0));
    dung('ra: đóng', laCua(r, 0) && !laCua(r, 1));
    dung('xám: đóng, ghi việc', laCua(x, 0) && chu(x).indexOf('Còn: Lau quầy') >= 0);
    dung('chữ in hoa, không emoji', /text-transform:uppercase/.test(v.innerHTML) && !/[\u{1F300}-\u{1FAFF}\u2600-\u27BF]/u.test(v.innerHTML));
  });

  await ca('máy xáo 10 mẫu cửa: đủ 10 mới lặp, hai ngày liền không trùng, mỗi người một thứ tự, cả ngày một cửa', async function () {
    bang('10 mẫu', G.CC_CUA.ds.length, 10);
    function ngay(i) { return new Date(Date.UTC(2026, 11, 28) + i * 864e5).toISOString().slice(0, 10); }
    var thuTu = {};
    for (var n = 0; n < 60; n++) {
      var ten = 'Người Mẫu ' + n, truoc = '', dau = -1, dem = {}, chuoi = [];
      for (var i = 0; i < 80; i++) {
        var m = G.ccCuaMau(ten, ngay(i) + ' 05:52');
        if (m !== G.ccCuaMau(ten, ngay(i) + ' 23:10')) throw new Error('đổi cửa giữa ngày');
        if (m === truoc) throw new Error('hai ngày liền cùng cửa: ' + ten + ' ' + ngay(i));
        truoc = m; chuoi.push(m);
        var vong = Math.floor(Date.UTC(2026, 11, 28 + i) / 864e5 / 10);
        if (vong !== dau) { if (dau >= 0 && i >= 20 && Object.keys(dem).length !== 10) throw new Error('vòng thiếu mẫu'); dau = vong; dem = {}; }
        dem[m] = 1;
      }
      thuTu[chuoi.join()] = 1;
    }
    dung('thứ tự khác nhau', Object.keys(thuTu).length > 55);
    dung('thiếu tên, thiếu giờ vẫn có cửa', G.CC_CUA.ds.indexOf(G.ccCuaMau('', '')) >= 0);
  });

  await ca('mọi mẫu cửa vẽ được khi mở, đóng, giữa chừng: không NaN, mở khác đóng', async function () {
    G.CC_CUA.ds.forEach(function (m) {
      var a = [0, .45, 1].map(function (mo) { return G.CC_CUA.ve(m, mo, 7); });
      dung(m, a.every(function (t) { return !/NaN|undefined|Infinity/.test(t); }) && a[0] !== a[2] && a[1] !== a[0]);
    });
  });

  await ca('chấm xong: Vào ca chạy tới cửa đóng, Ra ca tới cửa mở; máy đặt Giảm chuyển động thì bỏ qua', async function () {
    for (var ra of [false, true]) {
      var kq = kqVao(ra ? { nut: { viec: 'ra', chu: 'Ra ca' } } : {}), m = moMan(kq);
      await m.g.scrCc(); await tick();
      var o = m.khung.querySelector('[data-cccua]'), mau = m.g.ccCuaMau(kq.ho_ten, kq.bay_gio), dau = o.innerHTML;
      m.g.matchMedia = function () { return { matches: true }; };
      bang('giảm chuyển động', await m.g.ccCuaChay(ra, kq.ho_ten, kq.bay_gio), 0);
      bang('cửa đứng yên', o.innerHTML, dau);
      m.g.matchMedia = function () { return { matches: false }; };
      bang('có chạy', await m.g.ccCuaChay(ra, kq.ho_ten, kq.bay_gio), 1);
      bang('hình cuối', o.innerHTML, m.g.CC_CUA.ve(mau, ra ? 1 : 0, 7));
    }
  });

  await ca('anh Việt 11/12 20:58: bộ câu Ra ca về nghỉ ngơi, thiền, có Quy Sơn Cảnh Sách; không trùng bộ Vào ca; không gạch dài', async function () {
    var ds = G.CC_CAU_RA, thay = {}, vao = {};
    G.CC_CAU.forEach(function (q) { vao[q.c] = 1; });
    dung('đủ câu: ' + ds.length, ds.length >= 15);
    ds.forEach(function (q, i) {
      dung('câu ra ' + i + ' thiếu phần', q.c && q.tg && q.y && q.c.length <= 200);
      dung('câu ra ' + i + ' trùng', !thay[q.c] && !vao[q.c]); thay[q.c] = 1;
      dung('câu ra ' + i + ' có gạch dài', !/[\u2013\u2014]/.test(q.c + q.tg + q.tp + q.y));
    });
    dung('có Quy Sơn Cảnh Sách', ds.some(function (q) { return q.tp === 'Quy Sơn Cảnh Sách'; }));
  });

  await ca('v873 anh Việt 16/12: mỗi bộ 100 câu, không còn câu tiêu cực (chết, vô thường kiểu doạ, khổ nặng, trách móc), có Làng Mai và các tác giả anh nêu', async function () {
    var CAM = /chết|bất hạnh|kẻ thù|hổ thẹn|vô thường|khổ tâm|không đáng sống|cuối cùng của đời|sáng còn chiều mất|tệ hại|trăm trận/i;
    bang('bộ Vào ca 100 câu', G.CC_CAU.length, 100);
    bang('bộ Ra ca 100 câu', G.CC_CAU_RA.length, 100);
    G.CC_CAU.concat(G.CC_CAU_RA).forEach(function (q, i) {
      dung('câu ' + i + ' có chữ tiêu cực: ' + q.c, !CAM.test(q.c + ' ' + q.y));
    });
    var tg = {}; G.CC_CAU.concat(G.CC_CAU_RA).forEach(function (q) { tg[q.tg] = (tg[q.tg] || 0) + 1; });
    ['Thiền sư Thích Nhất Hạnh', 'Montaigne', 'Nietzsche', 'Rabindranath Tagore', 'Kahlil Gibran', 'Antoine de Saint-Exupéry', 'Mary Oliver', 'Maya Angelou', 'Epictetus', 'Seneca'].forEach(function (t) { dung('thiếu tác giả ' + t, tg[t] >= 1); });
    dung('Làng Mai đủ nhiều', tg['Thiền sư Thích Nhất Hạnh'] >= 10);
  });

  await ca('nút Ra ca: thẻ Pháp ngữ lấy từ bộ nghỉ ngơi, dòng "Ý cho lúc nghỉ"; Câu khác vẫn trong bộ Ra ca, lưu khoá riêng', async function () {
    var m = moMan(kqVao({ nut: { viec: 'ra', chu: 'Ra ca' } }), [0, 0.5]);
    await m.g.scrCc(); await tick();
    var the = q(m, '[data-ccthecau]');
    bang('bộ ra', the.getAttribute('data-ccbo'), 'ra');
    var i = +q(m, '[data-cccau]').getAttribute('data-cccau'), qr = m.g.CC_CAU_RA[i];
    dung('câu bộ ra', chu(the).indexOf(qr.c) >= 0 && chu(the).indexOf('Ý cho lúc nghỉ: ' + qr.y) >= 0);
    dung('không có ý cho ca', chu(the).indexOf('Ý cho ca hôm nay') < 0);
    bam(q(m, '[data-cccaukhac]')); await tick();
    var j = +q(m, '[data-cccau]').getAttribute('data-cccau');
    dung('đổi câu', j !== i);
    dung('vẫn bộ ra', chu(q(m, '[data-ccthecau]')).indexOf(m.g.CC_CAU_RA[j].c) >= 0 && q(m, '[data-ccthecau]').getAttribute('data-ccbo') === 'ra');
    bang('lưu khoá ra', m.g.localStorage.getItem('vgb_cau_cc_ra'), String(j));
    bang('không đụng khoá vào', m.g.localStorage.getItem('vgb_cau_cc'), null);
  });

  await ca('vừa Vào ca xong (dưới 2 phút) màn vẽ lại thành Ra ca: đổi sang bộ nghỉ ngơi, không giữ số câu của bộ Vào ca', async function () {
    var m = moMan(kqVao(), [0.99, 0.99, 0.99, 0.2, 0.2]);
    await m.g.scrCc(); await tick();
    bang('bộ vào', q(m, '[data-ccthecau]').getAttribute('data-ccbo'), 'vao');
    TRA_THEO = { 'vagabond.cham_cong.cua_toi': kqVao({ nut: { viec: 'ra', chu: 'Ra ca' } }) };
    await m.g.scrCc(); await tick();
    var the = q(m, '[data-ccthecau]');
    bang('bộ ra', the.getAttribute('data-ccbo'), 'ra');
    var i = +q(m, '[data-cccau]').getAttribute('data-cccau');
    bang('đổi bộ đang hiện', m.g.ccCauBo, 'ra');
    dung('số câu trong bộ ra', i >= 0 && i < m.g.CC_CAU_RA.length && chu(the).indexOf(m.g.CC_CAU_RA[i].c) >= 0);
  });

  console.log('\n  v787 Câu cho hôm nay: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
