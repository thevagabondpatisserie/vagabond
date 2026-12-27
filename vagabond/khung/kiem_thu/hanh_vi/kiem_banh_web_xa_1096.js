/* v1096 (anh Viet chon 27/12/2026): dong "Web nhan dat truoc toi" va tam doi ngay cuoi, so banh tren
 * trang /kiem-banh. Nap THAT khoi Kiem banh ngay vao DOM gia (khung chep tu kiem_banh_loc_571.js),
 * bam dung nhu nguoi dung.
 *
 * Chay:  node vagabond/khung/kiem_thu/hanh_vi/kiem_banh_web_xa_1096.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var TRANG = path.join(GOC, 'vagabond', 'trang');

/* Trang /kiem-banh có HAI khối độc lập trong một tệp: khối Kiểm bánh ngày và
   khối Kiểm kho điểm. Chỉ nạp khối ĐẦU, vì khối sau gọi API khác và sẽ ẩn
   mất thành phần của khối đầu khi danh sách điểm rỗng. Cắt theo dấu đóng
   `})();` ở cột 0 - nếu tệp đổi cấu trúc thì phép cắt hỏng và ca kiểm nổ
   ngay, chứ không lặng lẽ kiểm nhầm khối. */
function napKhoiDau() {
  var src = fs.readFileSync(path.join(TRANG, 'kiem-banh.js'), 'utf8');
  var het = src.indexOf('\n})();');
  if (het < 0) throw new Error('Khong tim thay cuoi khoi dau cua kiem-banh.js');
  var khoi = src.slice(0, het + '\n})();'.length);
  if (khoi.indexOf('function luuO(') < 0) {
    throw new Error('Khoi dau khong chua luuO - tep da doi cau truc, sua lai phep cat');
  }
  return khoi;
}

var HTML_TRANG = [
  '<div id="kb-tabs"></div>',
  '<div id="kb-ngay-to"></div>',
  '<div id="kb-chips"></div>',
  '<div id="kb-luc"></div>',
  '<div id="kb-btp-luc"></div>',
  '<button id="kb-dongbo"></button>',
  '<button id="kb-them"></button>',
  '<button id="kb-tuvan"></button>',
  '<button id="kb-chot"></button>',
  '<div id="kb-dachot"></div>',
  '<div id="kb-bao"></div>',
  '<div id="kb-canh"></div>',
  '<div id="kb-web-xa"></div>',
  '<div id="kb-loc"></div>',
  '<div id="kb-luoi"></div>',
].join('');

/* Một lời hẹn giữ lại được: trả về promise cho mã nguồn, còn ca kiểm giữ dây
   cương để quyết định BAO GIỜ máy chủ trả lời. Không có nó thì không kiểm
   được "trong lúc chờ thì màn hình nói gì". */
function loiHen() {
  var mo = {};
  mo.p = new Promise(function (ok, hong) { mo.ok = ok; mo.hong = hong; });
  return mo;
}

function dungMan(canh) {
  canh = canh || {};
  var tai = dg.taiLieuGia();
  tai.body.innerHTML = HTML_TRANG;
  tai.readyState = 'complete';
  tai.visibilityState = 'visible';

  var goi = [];          // moi loi goi may chu, theo dung thu tu
  var hen = [];          // cac loi hen dang treo, ca kiem tu tha
  var nhip = [];         // cac setInterval bi chan lai

  function traLoi(ten) {
    if (ten === 'kiem_banh.bang' || ten === 'kiem_banh.dong_bo') {
      return { ok: 1, than: canh.bang() };
    }
    if (ten === 'btp.quyen_btp') return { ok: 1, than: { sua: 0, sua_web_xa: canh.sua } };
    if (ten === 'btp.bang_btp') return { ok: 1, than: { dong: [], cap_nhat_luc: '', web_xa: canh.xa } };
    if (ten === 'btp.luu_web_nhan_xa' && canh.loi) return { ok: 0, than: {} };
    return { ok: 1, than: {} };
  }

  var that = {
    console: console, Math: Math, JSON: JSON, Date: Date, String: String,
    Number: Number, Array: Array, Object: Object, RegExp: RegExp,
    Promise: Promise, isNaN: isNaN, parseInt: parseInt, parseFloat: parseFloat,
    setTimeout: setTimeout, clearTimeout: clearTimeout,
    /* Chặn bốn vòng setInterval của boot: ca kiểm này đo một chuỗi thao tác,
       không đời nào muốn một vòng nền chạy chen vào giữa rồi vẽ lại lưới. */
    setInterval: function (f, ms) { nhip.push(ms); return nhip.length; },
    clearInterval: function () {},
    document: tai,
    fetch: function (duong, tuy) {
      var ten = String(duong).split('/api/method/vagabond.')[1] || String(duong);
      var ts = {};
      try { ts = JSON.parse((tuy && tuy.body) || '{}'); } catch (e) { ts = {}; }
      var ban = { ten: ten, ts: ts };
      goi.push(ban);
      var giu = canh.giu && canh.giu(ten);
      if (giu) { hen.push(giu); ban.hen = giu; return giu.p; }
      var kq = traLoi(ten);
      return Promise.resolve({
        ok: !!kq.ok, status: kq.ok ? 200 : 417,
        text: function () { return Promise.resolve(JSON.stringify({ _server_messages: JSON.stringify([JSON.stringify({ message: canh.loi })]) })); },
        json: function () { return Promise.resolve({ message: kq.than }); },
      });
    },
  };
  that.window = that;
  that.globalThis = that;
  that.window.addEventListener = function () {};
  that.window.confirm = function () { return true; };
  that.csrf_token = 'x';

  vm.runInNewContext(napKhoiDau(), that, { filename: 'kiem-banh.js' });
  return { g: that, tai: tai, goi: goi, hen: hen, nhip: nhip };
}

/* ---------- cong cu ---------- */

var ket = { dat: 0, hong: 0 };

function dung(mo, dk) { if (!dk) throw new Error(mo + ': duoc false, mong true'); }
function bang(mo, a, b) {
  if (a !== b) throw new Error(mo + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b));
}

/* Chờ tới khi điều kiện đúng, TỐI ĐA `tran` nhịp. Hết nhịp là NÉM LỖI.
   Không dùng ngủ cố định: ngủ cố định thì máy chậm một chút là đỏ oan, mà
   máy nhanh thì phí thời gian. */
async function choToi(mo, dieuKien, tran) {
  tran = tran || 200;
  for (var i = 0; i < tran; i++) {
    if (dieuKien()) return i;
    await new Promise(function (r) { setTimeout(r, 0); });
  }
  throw new Error('Cho mai khong thay: ' + mo);
}

function oTheo(m, id) {
  return m.tai.querySelectorAll('[data-id]').filter(function (e) {
    return e.getAttribute('data-id') === id;
  })[0] || null;
}

/* Đọc số trong một ô theo NHÃN, đúng như người nhìn bảng. */
function soTheoNhan(m, nhan) {
  var o = m.tai.querySelectorAll('.kb-o').filter(function (e) {
    var l = e.querySelector('label');
    return l && l.textContent.trim() === nhan;
  })[0];
  if (!o) throw new Error('Khong thay o co nhan ' + nhan);
  var b = o.querySelector('b');
  return b ? b.textContent.trim() : null;
}

function dong(kw) {
  var d = {
    ma_hang: 'BAWC00055', ten_banh: 'Bánh thử', hinh: '',
    ton_cu: 0, nsx_cu: '', ton_d2: 0, nsx_d2: '', ton_d1: 0, nsx_d1: '',
    sx: 0, huy: 0, da_dat: 0, phat_sinh: 0, ten_khach_ps: '',
    cho_chot: 0, ten_khach_cho: '', don_khac: 0, ten_khach_khac: '',
    co_the_ban: 0, tat_web: 0, tat_web_den: '',
  };
  Object.keys(kw || {}).forEach(function (k) { d[k] = kw[k]; });
  d.co_the_ban = d.ton_cu + d.ton_d2 + d.ton_d1 + d.sx
    - d.huy - d.da_dat - d.phat_sinh - d.cho_chot - d.don_khac;
  return d;
}

/* Ngay theo GIO DIA PHUONG, dung cach trang ghep (ngayISO trong kiem-banh.js).
   Truoc day dung toISOString() la gio UTC: trang gui ngay dia phuong, bo ca
   tra ve ngay UTC, nhan() thay lech ngay thi bo qua, luoi khong ve, 7/7 ca
   hong khi may chay o mui gio lech UTC qua nua dem (Codex neu tren PR #223).
   Cong deploy chay tep nay them o hai mui gio doi nhau de bat lai loi nay. */
function ngayDiaPhuong(d) {
  return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
}

function bangCua(ds, tinh_trang) {
  return {
    ngay: ngayDiaPhuong(new Date()),
    co_so: 1, tinh_trang: tinh_trang || 'Dang ban',
    dong_bo_luc: '', chot_luc: '', dong: ds,
  };
}

async function moMan(canh) {
  var m = dungMan(canh);
  await choToi('luoi ve xong lan dau', function () {
    return m.tai.querySelectorAll('[data-id]').length > 0;
  });
  return m;
}


var CA = [];
function ca(ten, ham) { CA.push([ten, ham]); }

function xa(kw) {
  var d = { den: '2027-01-31', tran: 5, nguoi: '', luc: '', mo: 1, cuoi: '2027-01-31', ma: ['BAWC00055'], xa_nhat: '2027-02-26' };
  Object.keys(kw || {}).forEach(function (k) { d[k] = kw[k]; });
  return d;
}
async function man(canh) {
  canh.bang = function () { return bangCua([dong({ ton_d1: 5 })]); };
  var m = await moMan(canh);
  await choToi('dong web nhan', function () { return m.tai.getElementById('kb-web-xa').textContent; });
  await choToi('hoi quyen', function () { return m.goi.some(function (g) { return g.ten === 'btp.quyen_btp'; }); });
  await new Promise(function (r) { setTimeout(r, 5); });
  return m;
}
function chuDong(m) { return m.tai.getElementById('kb-web-xa').textContent; }

ca('dang mo: noi ro ngay cuoi, so banh moi co mot ngay, ai doi gan nhat', async function () {
  var m = await man({ xa: xa({ nguoi: 'Nguoi <b>Thu</b>', luc: '2026-12-27 11:30' }), sua: 1 });
  dung('ngay cuoi: ' + chuDong(m), /Web nhận đặt trước tới 31\/01\/2027/.test(chuDong(m)));
  dung('so banh', /mỗi cỡ bánh tối đa 5 bánh một ngày/.test(chuDong(m)));
  dung('ai doi, gio, ngay', /Thu.* đổi 11:30 27\/12/.test(chuDong(m)));
  dung('ten nguoi khong thanh the HTML', m.tai.getElementById('kb-web-xa').querySelectorAll('b').length === 1);
});

ca('dang dong: noi web chi nhan 3 ngay toi', async function () {
  var m = await man({ xa: xa({ den: '', mo: 0, cuoi: '', ma: [] }), sua: 1 });
  dung('chu: ' + chuDong(m), /Web chỉ nhận đặt trước trong 3 ngày tới/.test(chuDong(m)));
});

ca('nguoi khong co quyen thi thay so nhung khong co nut Doi', async function () {
  var m = await man({ xa: xa(), sua: 0 });
  bang('khong co nut', m.tai.getElementById('kb-wx-sua'), null);
});

ca('bam Doi, sua hai o, Luu: gui dung cua voi dung so, tam dong lai, doc lai bang', async function () {
  var m = await man({ xa: xa(), sua: 1 });
  m.tai.getElementById('kb-wx-sua').click();
  bang('ngay dang luu', m.tai.getElementById('kb-wx-den').value, '2027-01-31');
  bang('so dang luu', m.tai.getElementById('kb-wx-tran').value, '5');
  m.tai.getElementById('kb-wx-den').value = '2027-01-20';
  m.tai.getElementById('kb-wx-tran').value = '3';
  var truoc = m.goi.filter(function (g) { return g.ten === 'btp.bang_btp'; }).length;
  m.tai.getElementById('kb-rf-luu').click();
  m.tai.getElementById('kb-rf-luu').click();
  await choToi('tam dong', function () { return !m.tai.getElementById('kb-rf-lop'); });
  var luu = m.goi.filter(function (g) { return g.ten === 'btp.luu_web_nhan_xa'; });
  bang('bam hai lan chi gui mot', luu.length, 1);
  bang('dung so', JSON.stringify(luu[0].ts), JSON.stringify({ den: '2027-01-20', tran: '3' }));
  await choToi('doc lai bang', function () { return m.goi.filter(function (g) { return g.ten === 'btp.bang_btp'; }).length > truoc; });
});

ca('may chu tu choi: tam con nguyen so vua go, hien dung cau bao, bam Luu lai duoc', async function () {
  var m = await man({ xa: xa(), sua: 1, loi: 'Ngày cuối đã qua.' });
  m.tai.getElementById('kb-wx-sua').click();
  m.tai.getElementById('kb-wx-tran').value = '9';
  m.tai.getElementById('kb-rf-luu').click();
  await choToi('cau bao', function () { return m.tai.getElementById('kb-rf-bao').textContent; });
  dung('dung cau: ' + m.tai.getElementById('kb-rf-bao').textContent, /Ngày cuối đã qua/.test(m.tai.getElementById('kb-rf-bao').textContent));
  bang('so vua go con nguyen', m.tai.getElementById('kb-wx-tran').value, '9');
  dung('nut Luu bam lai duoc', !m.tai.getElementById('kb-rf-luu').disabled);
});

/* ---------- chay ---------- */

async function chay() {
  console.log('Web nhan dat truoc tren trang /kiem-banh (v1096, DOM gia)');
  console.log('');
  for (var i = 0; i < CA.length; i++) {
    var ten = CA[i][0];
    try {
      await CA[i][1]();
      ket.dat++;
      console.log('  dat   ' + ten);
    } catch (e) {
      ket.hong++;
      console.log('  HONG  ' + ten);
      console.log('        ' + (e && e.message ? e.message : e));
    }
  }
  console.log('');
  console.log(ket.dat + ' ca dat, ' + ket.hong + ' ca hong, tong ' + CA.length + ' ca.');
  process.exit(ket.hong ? 1 : 0);
}

chay();
