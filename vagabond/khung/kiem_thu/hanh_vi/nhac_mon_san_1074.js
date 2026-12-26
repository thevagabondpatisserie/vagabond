/* v1074: khối Món trên Grab, ShopeeFood ở màn /kiem-banh. Nạp THẬT KB_LOC, MON_SAN và khối Kiểm kho điểm vào DOM giả, bấm đúng
 * chuỗi người dùng rồi đọc cửa đã gọi. Chạy: node vagabond/khung/kiem_thu/hanh_vi/nhac_mon_san_1074.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var SRC = fs.readFileSync(path.join(GOC, 'vagabond', 'trang', 'kiem-banh.js'), 'utf8');
var a = SRC.indexOf('var KB_LOC = (function () {'), b = SRC.indexOf('\n}());', a), c = SRC.indexOf('window.MON_SAN = (function () {');
if (a < 0 || b < 0 || c < 0) throw new Error('kiem-banh.js doi cau truc, sua phep cat');
var MA = SRC.slice(a, b + 6) + '\n' + SRC.slice(c);
var HTML = '<div id="kb-tabs"></div><div id="gb-nhac" style="display:none"></div><div id="kb-goc"></div><div id="kk" style="display:none">' +
  '<span id="kk-diem-to"></span><div id="kk-chips"></div><div id="kk-phu"></div>' +
  '<button id="kk-them"></button><button id="kk-chot"></button><button id="kk-mo-lai"></button><div id="kk-dachot"></div>' +
  '<div id="kk-bao"></div><div id="kk-them-hop" style="display:none"><input id="kk-tim"><div id="kk-goiy"></div></div>' +
  '<div id="kk-loc"></div><div id="kk-luoi"></div><div id="kk-nuoc"></div></div>';

function mon(ma, con, luc) { return { ma: ma, ten: 'Bánh ' + ma, hinh: '', con: con, luc: luc || '' }; }
function san(k, tat, mo, da) { var g = k === 'grab'; return { k: k, ten: g ? 'Grab' : 'ShopeeFood', app: g ? 'GrabMerchant' : 'Shopee Partner', cach: g ? '"Hết hàng đến ngày mai"' : 'hết hàng trong hôm nay', tat: tat || [], mo: mo || [], da_tat: da || [] }; }
function tra(diem, tat, mo, da, shopee) { return { hien: 1, diem: diem || 'SALES', ten: diem || 'Sales Online', kenh: [san('grab', tat, mo, da), shopee || san('shopee')] }; }

function dung_man(o) {
  var tai = dg.taiLieuGia(), goi = [];
  tai.body.innerHTML = HTML; tai.readyState = 'complete'; tai.visibilityState = 'visible';
  if (!tai.addEventListener) tai.addEventListener = function () {};
  var g = {
    console: console, Math: Math, JSON: JSON, Date: Date, String: String, Number: Number, Array: Array, Object: Object, Error: Error,
    RegExp: RegExp, Promise: Promise, setTimeout: setTimeout, clearTimeout: clearTimeout, setInterval: function () { return 1; }, clearInterval: function () {},
    sessionStorage: { getItem: function () { return o.nho || ''; }, setItem: function () {} }, location: { search: o.link || '' }, document: tai,
    fetch: function (duong, t) {
      var ten = String(duong).split('/api/method/vagabond.')[1], ts = JSON.parse(t.body);
      goi.push({ ten: ten, ts: ts });
      var than = ten === 'kiem_kho.diem_ds' ? (o.diem || [{ ma: 'TCV', ten: 'District 1' }])
        : ten === 'kiem_kho.bang' ? { dong: [], do_uong: [], sua_duoc: 1 } : o.grab(ten.split('.')[1], ts);
      return Promise.resolve(than).then(function (x) {
        return x === 'LOI' ? { ok: false, status: 500, json: function () { return Promise.resolve({}); } }
          : { ok: true, status: 200, json: function () { return Promise.resolve({ message: x }); } };
      });
    }
  };
  g.window = g; g.addEventListener = function () {}; g.confirm = function () { return true; }; g.csrf_token = 'x';
  vm.runInNewContext(MA, g, { filename: 'kiem-banh-grab.js' });
  return { g: g, tai: tai, goi: goi, o: tai.getElementById('gb-nhac') };
}
var ket = { dat: 0, hong: 0 };
function bang(mo, x, y) { x = JSON.stringify(x); y = JSON.stringify(y); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (n) { s += chu(n); }); return s; }
function co(m, t) { return chu(m.o).indexOf(t) >= 0; }
async function toi(mo, dk) { for (var i = 0; i < 200; i++) { if (dk()) return; await new Promise(function (r) { setTimeout(r, 0); }); } throw new Error('Cho mai khong thay: ' + mo); }
function bam(m, el, chon) { var n = el.querySelector(chon); if (!n) throw new Error('khong co ' + chon); el.dispatchEvent(dg.suKien('click', {}, n)); }
function ghi(m) { return m.goi.filter(function (x) { return x.ten === 'nhac_mon_san.danh_dau'; }).map(function (x) { return x.ts; }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.stack.split('\n').slice(0, 3).join('\n        ')); }
}
(async function () {
  await ca('Tab Kiểm bánh ngày: hỏi cửa hàng không quầy, hiện món cần tắt với số còn', async function () {
    var m = dung_man({ grab: function () { return tra('', [mon('A', 1), mon('B', 0), mon('C', -2)]); } });
    await toi('khối', function () { return co(m, 'Cần tắt (3)'); });
    bang('hỏi đúng tab', m.goi.filter(function (x) { return x.ten === 'nhac_mon_san.bang'; })[0].ts, { diem: '' });
    ['Còn 1', 'Hết', 'đang nhận lố 2', 'Hết hàng đến ngày mai', 'Đã tắt cả 3'].forEach(function (t) { if (!co(m, t)) throw new Error('thieu ' + t); });
    bang('hiện', m.o.style.display, '');
  });
  await ca('Không có việc hoặc không có quyền: khối ẩn', async function () {
    for (var x of [{ hien: 0 }, tra('', [])]) {
      var m = dung_man({ grab: (function (y) { return function () { return y; }; })(x) });
      await toi('đã hỏi', function () { return m.goi.some(function (y) { return y.ten === 'nhac_mon_san.bang'; }); });
      await new Promise(function (r) { setTimeout(r, 10); });
      bang('ẩn', [m.o.style.display, chu(m.o)], ['none', '']);
    }
  });
  await ca('Bấm Đã tắt một món: gửi đúng cửa hàng và mã; bấm đúp chỉ gửi một lần; món sang nhóm Đang tắt', async function () {
    var m = dung_man({ nho: 'TCV', grab: function (h) { return h === 'bang' ? tra('TCV', [mon('A', 1), mon('B', 0)]) : tra('TCV', [mon('B', 0)], [], [mon('A', 1, '10:05')]); } });
    await toi('khối', function () { return co(m, 'Cần tắt (2)'); });
    bam(m, m.o, '[data-gb="A"]'); bam(m, m.o, '[data-gb="B"]');
    await toi('xong', function () { return co(m, 'Đang tắt trên Grab (1)'); });
    bang('một lần gửi', ghi(m), [{ diem: 'TCV', kenh: 'grab', ds_ma: ['A'], tat: 1 }]);
    if (!co(m, 'Tắt lúc 10:05')) throw new Error('thieu gio tat');
  });
  await ca('Trên 5 món thì thu gọn; nút tắt cả danh sách gửi đủ mọi món; Đã mở gửi tat 0', async function () {
    var ds = 'ABCDEFG'.split('').map(function (x) { return mon(x, 0); });
    var m = dung_man({ grab: function (h) { return h === 'bang' ? tra('', ds, [mon('M', 4)]) : tra('', [], [mon('M', 4)]); } });
    await toi('khối', function () { return co(m, 'Xem thêm 2 món'); });
    bam(m, m.o, '[data-gb-them]');
    if (co(m, 'Xem thêm')) throw new Error('chua mo het');
    bam(m, m.o, '[data-gb-het="1"]');
    await toi('xong', function () { return !co(m, 'Cần tắt'); });
    bam(m, m.o, '[data-gb="M"]');
    await toi('gửi mở', function () { return ghi(m).length === 2; });
    bang('đủ', [ghi(m)[0].ds_ma.length, ghi(m)[1]], [7, { diem: '', kenh: 'grab', ds_ma: ['M'], tat: 0 }]);
  });
  await ca('Đổi tab khi câu trả lời cũ về muộn: không đè cửa hàng đang xem', async function () {
    var tha;
    var m = dung_man({ grab: function (h, ts) { return ts.diem ? tra('TCV', [mon('T', 0)]) : new Promise(function (r) { tha = r; }); } });
    await toi('hỏi lần đầu', function () { return !!tha; });
    m.g.MON_SAN.doi('TCV');
    await toi('tab mới', function () { return co(m, 'Bánh T'); });
    tha(tra('', [mon('CU', 0)]));
    await new Promise(function (r) { setTimeout(r, 10); });
    bam(m, m.o, '[data-gb-san="grab"]');
    bang('giữ tab mới', [co(m, 'Bánh T'), co(m, 'Bánh CU')], [true, false]);
  });
  await ca('Lưu lỗi: báo câu dễ hiểu, danh sách còn nguyên, bấm lại được', async function () {
    var lan = 0;
    var m = dung_man({ grab: function (h) { return h === 'bang' ? tra('', [mon('A', 0)]) : (++lan === 1 ? 'LOI' : tra('', [], [], [mon('A', 0, '09:00')])); } });
    await toi('khối', function () { return co(m, 'Cần tắt (1)'); });
    bam(m, m.o, '[data-gb="A"]');
    await toi('báo lỗi', function () { return co(m, 'Chưa lưu được'); });
    if (!co(m, 'Cần tắt (1)')) throw new Error('mat danh sach');
    bam(m, m.o, '[data-gb="A"]');
    await toi('lần hai được', function () { return co(m, 'Đang tắt trên Grab (1)') && !co(m, 'Chưa lưu được'); });
  });
  await ca('Link từ chuông mở đúng tab dù máy đang nhớ tab khác; SALES là tab Kiểm bánh ngày', async function () {
    var grab = function (h, ts) { return tra(ts.diem, [mon('A', 0)]); };
    for (var x of [['', '?diem=TCV', 'TCV'], ['TCV', '?diem=SALES', ''], ['TCV', '', 'TCV']]) {
      var m = dung_man({ nho: x[0], link: x[1], grab: grab });
      await toi('khối', function () { return co(m, 'Cần tắt'); });
      bang('tab', m.goi.filter(function (y) { return y.ten === 'nhac_mon_san.bang'; }).map(function (y) { return y.ts.diem; }), [x[2]]);
    }
  });
  await ca('ShopeeFood: chọn sàn, tắt gửi đúng sàn; Grab còn nguyên; xong sàn này màn không tự nhảy sàn', async function () {
    var sp = [mon('S', 0)];
    var m = dung_man({ grab: function (h) { return h === 'bang' ? tra('', [mon('A', 0)], [], [], san('shopee', sp)) : tra('', [mon('A', 0)], [], [], san('shopee', [], [], sp)); } });
    await toi('khối', function () { return co(m, 'Bánh A'); });
    if (co(m, 'Bánh S')) throw new Error('lan hai san');
    bam(m, m.o, '[data-gb-san="shopee"]');
    if (!co(m, 'Shopee Partner') || co(m, 'Bánh A')) throw new Error('chua sang san');
    bam(m, m.o, '[data-gb="S"]');
    await toi('xong', function () { return co(m, 'Đang tắt trên ShopeeFood (1)'); });
    bang('gửi', ghi(m), [{ diem: '', kenh: 'shopee', ds_ma: ['S'], tat: 1 }]);
    if (!co(m, 'ShopeeFood · xong')) throw new Error('thieu trang thai xong');
  });
  await ca('Grab không có việc, ShopeeFood có: mở sẵn ShopeeFood', async function () {
    var m = dung_man({ grab: function () { return tra('', [], [], [], san('shopee', [mon('S', 1)])); } });
    await toi('khối', function () { return co(m, 'Bánh S'); });
  });
  await ca('Không có điểm có quầy nào: khối của Sales Online vẫn hiện', async function () {
    var m = dung_man({ diem: [], grab: function () { return tra('', [mon('A', 0)]); } });
    await toi('khối', function () { return co(m, 'Cần tắt (1)'); });
  });
  console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
