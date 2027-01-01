/* v1100 (anh Viet chon 27/12/2026): man duyet menu dat truoc theo thang, mo tu nut Doi tren trang
 * /kiem-banh. Nap THAT khoi Kiem banh ngay vao DOM gia (khung chep tu kiem_banh_loc_571.js),
 * bam dung nhu nguoi dung.
 *
 * Chay:  node vagabond/khung/kiem_thu/hanh_vi/menu_dat_truoc_1100.js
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
    if (ten === 'btp.bang_btp') return { ok: 1, than: { dong: [{ ma_hang: 'BAWC00055', ten_banh: 'Bánh thử', so_btp: 4, so_decor: 0 }], cap_nhat_luc: '', web_xa: canh.xa } };
    if (ten === 'menu_dat_truoc.xem') return canh.loiXem ? { ok: 0, than: {} } : { ok: 1, than: canh.menu };
    if (ten === 'menu_dat_truoc.duyet' && canh.loi) return { ok: 0, than: {} };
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
        text: function () { return Promise.resolve(JSON.stringify({ _server_messages: JSON.stringify([JSON.stringify({ message: canh.loi || canh.loiXem })]) })); },
        json: function () { return Promise.resolve({ message: kq.than }); },
      });
    },
  };
  that.window = that;
  that.globalThis = that;
  that.window.addEventListener = function () {};
  that.window.confirm = function () { return true; };
  that.csrf_token = 'x';
  that.location = { search: canh.tim || '' };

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


function menu(kw) {
  var d = { thang: '2027-01-01', ten: 'nửa đầu tháng 1/2027', duyet: 0, nguoi: '', luc: '', so_co: 0, den: '2027-01-15', dong: 0, banh: [
    { ten: 'Kem <i>', anh: '/k.jpg', deu: 1, ban: 60, chon: 1, sizes: [{ ma: 'K12', cm: 12, ban: 58, goi_y: 3, so: 3 }, { ma: 'K16', cm: 16, ban: 2, goi_y: 0, so: 0 }] },
    { ten: 'Đào', anh: '', deu: 1, ban: 20, chon: 1, sizes: [{ ma: 'D12', cm: 12, ban: 20, goi_y: 2, so: 2 }] },
    { ten: 'Cũ', anh: '', deu: 0, ban: 1, chon: 0, sizes: [{ ma: 'C12', cm: 12, ban: 1, goi_y: 2, so: 0 }] },
  ] };
  Object.keys(kw || {}).forEach(function (k) { d[k] = kw[k]; });
  return d;
}
var CHO = { thang: '2027-01-01', ten: 'nửa đầu tháng 1/2027', duyet: 0, nguoi: '', luc: '', so_co: 0 };
var id = function (m, i) { return m.tai.getElementById(i); };
async function mo(canh) {
  var m = await man(Object.assign({ xa: xa({ menu: [CHO], thang: { BAWC00055: { '2026-12': 5, '2027-01': 2 } } }), sua: 1, menu: menu() }, canh || {}));
  if (!canh || !canh.tim) {
    id(m, 'kb-wx-sua').click();
    m.tai.querySelectorAll('[data-menu]')[0].click();
  }
  await choToi('menu ve xong', function () { return id(m, 'kb-mn-tim') || /\S/.test((id(m, 'kb-mn-than') || {}).className === 'kb-rf-giai kb-mn-loi' ? 'x' : ''); });
  return m;
}
function duyet(m) { return m.goi.filter(function (g) { return g.ten === 'menu_dat_truoc.duyet'; }); }
function tich(m) { return [0, 1, 2].map(function (i) { return id(m, 'kb-mn-t' + i).checked ? 1 : 0; }).join(''); }
/* DOM gia khong noi bot su kien change, input: goi dung su kien len tam nhu trinh duyet. */
function bao(m, loai, el) { el.dispatchEvent({ type: loai, target: el, bubbles: true }); }

ca('dong dau man bao menu cho duyet, the banh ghi so tung thang', async function () {
  var m = await man({ xa: xa({ menu: [CHO], thang: { BAWC00055: { '2026-12': 5, '2027-01': 2 } } }), sua: 1 });
  dung('cho duyet: ' + chuDong(m), /Nửa đầu tháng 1: chờ duyệt/.test(chuDong(m)));
  dung('so tung thang', /tối đa: 5 bánh \(tháng 12\), 2 bánh \(tháng 1\)\./.test(id(m, "kb-luoi").textContent));
});

ca('mo tu nut Doi: may chon san banh ban deu, banh ban it de tat, ten banh khong thanh HTML', async function () {
  var m = await mo();
  bang('tich san', tich(m), '110');
  bang('so san', ['K12', 'K16', 'D12', 'C12'].map(function (k) { return id(m, 'kb-mn-' + k).value; }).join(), '3,0,2,2');
  dung('the i khong lot vao', /<b>Kem &lt;i&gt;<\/b>/.test(id(m, 'kb-mn-b0').innerHTML) && !/<i>/.test(id(m, 'kb-mn-b0').innerHTML));
  dung('o so khai theo luat o so', ['kb-mn-K12', 'kb-mn-D12'].every(function (k) { return id(m, k).getAttribute('type') === 'text' && id(m, k).getAttribute('data-khong-ngan'); }));
  dung('giai thich', /bán đều trong 60 ngày/.test(id(m, 'kb-rf-lop').textContent));
});

ca('sua so, bo mot banh, Duyet hai lan: gui mot lan, chi banh dang chon, kem ban dang xem', async function () {
  var m = await mo({ menu: menu({ duyet: 1, nguoi: 'Người Thử', luc: '2026-12-27 15:00:00', lan: 3 }) });
  id(m, 'kb-mn-K16').value = '1';
  id(m, 'kb-mn-t1').checked = false; bao(m, 'change', id(m, 'kb-mn-t1'));
  dung('banh bo chon an o so', /tat/.test(id(m, 'kb-mn-b1').className));
  id(m, 'kb-rf-luu').click(); id(m, 'kb-rf-luu').click();
  await choToi('tam dong', function () { return !id(m, 'kb-rf-lop'); });
  bang('mot lan', duyet(m).length, 1);
  bang('noi dung', JSON.stringify(duyet(m)[0].ts), JSON.stringify({ thang: '2027-01-01', so: '{"K12":"3","K16":"1"}', lan: 3 }));
});

ca('tim khong dau, Chon va Bo chon tat ca chi ap cho banh dang hien', async function () {
  var m = await mo();
  id(m, 'kb-mn-tim').value = 'dao'; bao(m, 'input', id(m, 'kb-mn-tim'));
  bang('chi hien Dao', [0, 1, 2].map(function (i) { return id(m, 'kb-mn-b' + i).style.display; }).join(), 'none,,none');
  id(m, 'kb-mn-bo').click(); bang('bo chon', tich(m), '100');
  id(m, 'kb-mn-tim').value = ''; bao(m, 'input', id(m, 'kb-mn-tim'));
  id(m, 'kb-mn-het').click(); bang('chon het', tich(m), '111');
});

ca('banh dang chon ma moi co deu 0: khong gui, noi ro ten banh', async function () {
  var m = await mo();
  id(m, 'kb-mn-D12').value = '0'; id(m, 'kb-rf-luu').click();
  dung('cau bao', /Đào đang chọn mà mọi cỡ đều 0/.test(id(m, 'kb-rf-bao').textContent));
  bang('khong gui', duyet(m).length, 0);
});

ca('may chu tu choi: tam con nguyen, hien dung cau, bam lai duoc', async function () {
  var m = await mo({ loi: 'Menu vừa được người khác duyệt.' });
  id(m, 'kb-mn-K12').value = '4'; id(m, 'kb-rf-luu').click();
  await choToi('cau bao', function () { return id(m, 'kb-rf-bao').textContent; });
  dung('dung cau', /vừa được người khác duyệt/.test(id(m, 'kb-rf-bao').textContent));
  bang('so vua go', id(m, 'kb-mn-K12').value, '4');
  dung('bam lai duoc', !id(m, 'kb-rf-luu').disabled);
});

ca('link trong tin nhac mo thang menu, mot lan; khong co quyen thi khong mo', async function () {
  var m = await mo({ tim: '?menu=2027-01' });
  bang('hoi dung thang', m.goi.filter(function (g) { return g.ten === 'menu_dat_truoc.xem'; })[0].ts.thang, '2027-01');
  id(m, 'kb-rf-huy').click();
  await new Promise(function (r) { setTimeout(r, 5); });
  bang('dong roi khong tu mo lai', id(m, 'kb-rf-lop'), null);
  m = await man({ xa: xa({ menu: [CHO] }), sua: 0, tim: '?menu=2027-01' });
  bang('khong quyen', id(m, 'kb-rf-lop'), null);
});

ca('v1334 nua sau thang: link co ngay mo dung ky, man noi dang dung lai menu nua dau, Duyet gui dung khoa ky', async function () {
  var sau = { thang: '2027-01-16', ten: 'nửa sau tháng 1/2027', co_menu: 1, den: '2027-01-31', lan: 1 };
  var m = await mo({ tim: '?menu=2027-01-16', menu: menu(sau) });
  bang('hoi dung ky', m.goi.filter(function (g) { return g.ten === 'menu_dat_truoc.xem'; })[0].ts.thang, '2027-01-16');
  dung('noi ro', /nửa sau tháng 1\/2027/.test(id(m, 'kb-rf-lop').textContent) && /Đang dùng lại menu nửa đầu tháng/.test(id(m, 'kb-rf-lop').textContent) && /hết ngày 31\/01\/2027/.test(id(m, 'kb-rf-lop').textContent));
  id(m, 'kb-rf-luu').click();
  await choToi('tam dong', function () { return !id(m, 'kb-rf-lop'); });
  bang('gui dung ky', duyet(m)[0].ts.thang, '2027-01-16');
  /* Tin cu chi co thang: gui duyet theo ky may chu tra ve, khong gui lai chu tren link. */
  m = await mo({ tim: '?menu=2027-01', menu: menu(sau) });
  id(m, 'kb-rf-luu').click();
  await choToi('tam dong', function () { return !id(m, 'kb-rf-lop'); });
  bang('link cu', duyet(m)[0].ts.thang, '2027-01-16');
});

ca('chua tai duoc menu thi noi loi; web dang dong thi khong co nut Duyet', async function () {
  var m = await mo({ loiXem: 'Tháng này chưa mở.' });
  dung('cau loi', /Tháng này chưa mở/.test(id(m, 'kb-mn-than').textContent));
  m = await mo({ menu: menu({ dong: 1 }) });
  bang('khong co nut', id(m, 'kb-rf-luu'), null);
  dung('noi cach mo', /Đặt lại số bánh tối đa/.test(id(m, 'kb-rf-lop').textContent));
});

/* ---------- chay ---------- */

async function chay() {
  console.log('Duyet menu dat truoc tren trang /kiem-banh (v1100, DOM gia)');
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
