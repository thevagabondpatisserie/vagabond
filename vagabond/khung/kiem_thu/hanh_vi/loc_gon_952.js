/* v952 hàng chip gọn: nạp khối thật của 15-khuon-danh-sach.js vào cây DOM giả, bấm như người dùng. In JSON kết quả cho thu_loc_gon_952.py. */
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js'), lg = require('./loc_gon_that.js');
var tai = dg.taiLieuGia(), bang = null;
var g = {
  document: tai, setTimeout: setTimeout, String: String, Array: Array, console: console,
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); },
  sheet: function (ten, muc, chon, cb, kieu) { bang = { ten: ten, muc: muc, chon: chon, cb: cb, kieu: kieu }; }
};
vm.createContext(g);
/* Bộ nghe của trang thật gắn lên document, ở đây gắn lên thân trang giả. */
g.document.addEventListener = function (l, f) { tai.body.addEventListener(l, f); };
lg(g);
vm.runInContext("document.addEventListener('click', locGonBam);", g);

function chip(attr, chu, on) { return '<button type="button" class="posc' + (on ? ' posc-on' : '') + '" ' + attr + '>' + chu + '</button>'; }
function hang(ma, ds, chon) { return '<div>' + ds.map(function (x) { return chip('data-' + ma + '="' + x[0] + '"', x[1], x[0] === chon); }).join('') + '</div>'; }
var TT = [['', 'Tất cả 5'], ['cho', 'Chờ giao 3'], ['xong', 'Đã giao 2']], NG = [['0', 'Hôm nay'], ['7', '7 ngày'], ['', 'Mọi ngày']];
var goc = { tt: '', ng: '0', diem: '' }, bam = [];
function ve() {
  tai.body.innerHTML = '<div id="man">' + g.locGonThe([
    { ten: 'Khoảng ngày', ngay: 1, html: hang('ng', NG, goc.ng) },
    { ten: 'Trạng thái', html: hang('tt', TT, goc.tt) },
    { ten: 'Điểm', html: hang('diem', DIEM, goc.diem) },
    { ten: 'Rỗng', html: '' }]) + '</div>';
}
var DIEM = [['', 'Mọi điểm']];
for (var i = 1; i <= 9; i++) DIEM.push(['d' + i, 'Điểm giả ' + i]);
function chu(el) { return el.textContent.replace(/\s+/g, ' ').trim(); }
function gon() { return Array.prototype.map.call(tai.body.querySelectorAll('[data-lcgn]'), function (n) { return chu(n) + (n.classList.contains('posc-on') ? '*' : ''); }); }
function o(ten) { return tai.body.querySelector('[data-lcgten="' + ten + '"]'); }
function nut(ten) { var i = o(ten).getAttribute('data-lcgo'); return tai.body.querySelector('[data-lcgn="' + i + '"]'); }
function mo() { return Array.prototype.filter.call(tai.body.querySelectorAll('[data-lcgo]'), function (x) { return x.hidden === false; }).map(function (x) { return x.getAttribute('data-lcgten'); }); }
function cho() { return new Promise(function (ok) { setTimeout(ok, 5); }); }
function gan(ma, k) { Array.prototype.forEach.call(tai.body.querySelectorAll('[data-' + ma + ']'), function (b) { b.onclick = function () { bam.push([ma, b.getAttribute('data-' + ma)]); goc[k] = b.getAttribute('data-' + ma); }; }); }

(async function () {
  var kq = {};
  ve();
  kq.chua_loc = gon();
  kq.dau_an = (tai.body.innerHTML.match(/ hidden/g) || []).length;
  nut('Trạng thái').click(); kq.mo_1 = mo(); kq.mo_1_ao = nut('Trạng thái').getAttribute('aria-expanded');
  nut('Khoảng ngày').click(); kq.mo_2 = mo();
  nut('Khoảng ngày').click(); kq.bam_lai = mo();
  goc.tt = 'cho'; goc.ng = '7'; ve(); kq.dang_loc = gon();
  goc.ng = ''; goc.tt = ''; ve(); kq.moi_ngay = gon();
  goc.diem = 'd3'; ve(); kq.dang_dau = gon(); goc.diem = '';

  /* Màn chỉ đổi lớp chip tại chỗ, không vẽ lại cả màn. */
  goc = { tt: '', ng: '0', diem: '' }; ve(); gan('tt', 'tt');
  nut('Trạng thái').click();
  var ds = o('Trạng thái').querySelectorAll('.posc');
  ds[0].classList.remove('posc-on'); ds[1].classList.add('posc-on');
  ds[1].click(); await cho();
  kq.tai_cho = { bam: bam.slice(), gon: gon(), mo: mo() };

  /* Codex #939: màn Atelier. vgbChipPhim THẬT gắn aria-pressed lúc vẽ, atlNLoc, atlLoc THẬT chỉ đổi lớp on. */
  function cat(tep, ten) { var s = fs.readFileSync(path.join(__dirname, '../../../public/js/bep', tep), 'utf8'), i = s.indexOf('\nfunction ' + ten + '('); return s.slice(i, s.indexOf('\n}\n', i) + 3); }
  vm.runInContext(cat('00-nen.js', 'vgbChipPhim') + cat('70-gom-mua.js', 'atlNLoc') + cat('70-gom-mua.js', 'atlLoc'), g);
  kq.atl = {};
  [['atlnloc', 'atlNLoc'], ['atlloc', 'atlLoc']].forEach(function (x) { kq.atl[x[1]] = []; });
  for (var cap of [['atlnloc', 'atlNLoc'], ['atlloc', 'atlLoc']]) {
    tai.body.innerHTML = '<div id="man">' + g.locGon([{ ten: 'Trạng thái', html: '<div class="chips">' + [['tat', 'Tất cả 3'], ['cho', 'Chờ duyệt 2'], ['bo', 'Đã bỏ 1']].map(function (x, i) {
      return '<span class="chip' + (i ? '' : ' on') + '" data-' + cap[0] + '="' + x[0] + '">' + x[1] + '</span>'; }).join('') + '</div>' }]) + '</div>';
    g.vgbChipPhim(tai.getElementById('man'));
    for (var k of ['cho', 'bo', 'tat']) {
      nut('Trạng thái').click();
      var c = tai.body.querySelector('[data-' + cap[0] + '="' + k + '"]');
      g[cap[1]](c); c.click(); await cho();
      kq.atl[cap[1]].push([gon()[0], mo().length, Array.prototype.filter.call(tai.body.querySelectorAll('.chip'), function (y) { return y.getAttribute('aria-pressed') === 'true'; }).length, c.getAttribute('aria-pressed')]);
    }
  }
  goc.diem = '';

  /* Quá 8 lựa chọn: mở bảng có ô tìm, chọn là bấm đúng chip gốc. */
  bam = []; goc.diem = 'd2'; ve(); gan('diem', 'diem');
  nut('Điểm').click();
  kq.nhieu = { mo: mo(), ten: bang.ten, so: bang.muc.length, chon: bang.chon, kieu: bang.kieu, nhan: bang.muc[2].label };
  bang.cb(bang.muc[4]); kq.nhieu.bam = bam.slice();
  /* v1327: chip khai data-lcgdu thì bảng chọn hiện tên đầy đủ, chip vẫn chữ gọn. */
  var chipGon = o('Điểm').querySelector('[data-diem="d1"]'); chipGon.setAttribute('data-lcgdu', 'Điểm giả 1 tên đầy đủ'); nut('Điểm').click();
  kq.ten_du = [bang.muc.filter(function (x) { return x.label === 'Điểm giả 1 tên đầy đủ'; }).length, chu(chipGon)];
  bang = null;

  var on2 = '<div>' + chip('data-a="1"', 'Trễ giao', true) + chip('data-a="2"', 'Có ghi chú', true) + chip('data-a="3"', 'Mới', false) + '</div>';
  var T = function (f) { var t = g.locGonTom(f); return [t.chu, t.dam]; };
  kq.tom = {
    nhieu: T({ ten: 'Đặc điểm', nhieu: 1, html: on2 }),
    chon: T({ ten: 'Xem', chon: 1, html: hang('x', [['1', 'Của tôi'], ['2', 'Cả nhóm']], '1') }),
    chon_khong: T({ ten: 'Xem', chon: 1, html: hang('x', [['1', 'Của tôi'], ['2', 'Cả nhóm']], '') }),
    phai: T({ ten: 'Xếp', phai: 1, html: hang('x', [['1', 'Mới nhất'], ['2', 'Cũ nhất']], '2') }),
    khoang: T({ ten: 'Khoảng ngày', ngay: 1, chu: g.locGonKhoang('2026-12-01', '2026-12-15'), html: hang('x', NG, 'z') }),
    pressed: T({ ten: 'Loại', html: '<button aria-pressed="false">Tất cả</button><button aria-pressed="true">Bánh</button>' }),
    ten_ho: ['Tất cả', 'Mọi điểm', 'Cả các nguồn', 'Mọi ngày'].map(function (x) { return g.dsTenHo(x); })
  };
  kq.khoang = [g.locGonKhoang('2026-12-01', ''), g.locGonKhoang('', '2026-12-15'), g.locGonKhoang('2026-12-01', '2026-12-01'), g.locGonKhoang('', '')];
  kq.rong = [g.locGon([{ ten: 'A', html: '' }]), g.locGonThe([])];
  kq.la = g.locGon([{ ten: 'A', html: '<button class="la">Chip lạ</button>' }]).indexOf('data-lcgten="A"') > 0;
  kq.thoat = g.locGon([{ ten: 'A"<i>', html: chip('data-a', 'x', false) }]).indexOf('<i>') < 0;
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e.stack || e)); process.exit(1); });
