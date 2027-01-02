/* v1163 nút Bỏ lọc (X) đầu hàng chip gọn và dấu X trong ô tìm: nạp khối thật của 15-khuon-danh-sach.js và go() thật
   của 01-khung-app.js vào cây DOM giả, dựng ba kiểu màn đang có trong app. In JSON cho thu_bo_loc_1163.py. */
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js'), lg = require('./loc_gon_that.js');
var tai = dg.taiLieuGia(), nhat = [], ve = 0;
function SuKien(loai, them) { return dg.suKien(loai, them); }
var g = {
  document: tai, setTimeout: setTimeout, String: String, Array: Array, Date: Date, Promise: Promise, console: console,
  Event: SuKien, KeyboardEvent: SuKien, window: {}, history: { pushState: function () {} }, location: { href: '' },
  h: function (s) { return String(s === null || s === undefined ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); },
  sheet: function () {}, S: { stack: [], duong: [''], cuon: [0] }, VGB_THAY_NAC: false, VGB_CUON: 0, VGB_DANG_GOI: 0,
  vgbNacDuong: function () { return ''; }, vgbApNac: function () {},
  render: function () { ve++; return g.S.stack[g.S.stack.length - 1](); }
};
vm.createContext(g);
g.document.addEventListener = function (l, f) { tai.body.addEventListener(l, f); };
lg(g);
var K = fs.readFileSync(path.join(__dirname, '../../../public/js/bep/01-khung-app.js'), 'utf8');
var a = K.indexOf('var VGB_GOM_GO'); vm.runInContext(K.slice(a, K.indexOf('\n}\n', a) + 3), g);
vm.runInContext("document.addEventListener('click', locGonBam);", g);

function chip(ma, k, chu, on) { return '<button type="button" class="posc' + (on ? ' posc-on' : '') + '" data-' + ma + '="' + k + '">' + chu + '</button>'; }
function hang(ma, ds, chon) { return '<div>' + ds.map(function (x) { return chip(ma, x[0], x[1], x[0] === chon); }).join('') + '</div>'; }
function chu(e) { return e.textContent.replace(/\s+/g, ' ').trim(); }
function gon() { return Array.prototype.map.call(tai.body.querySelectorAll('[data-lcgn]'), function (n) { return chu(n) + (n.classList.contains('posc-on') ? '*' : ''); }); }
function x() { return tai.body.querySelector('[data-lcgbo]'); }
function nghi(ms) { return new Promise(function (ok) { setTimeout(ok, ms || 5); }); }
function noi(ma, f) { Array.prototype.forEach.call(tai.body.querySelectorAll('[data-' + ma + ']'), function (b) { b.onclick = function () { f(b.getAttribute('data-' + ma)); }; }); }
async function xong() { for (var i = 0; i < 300 && vm.runInContext('LCG_BO', g); i++) await nghi(10); await nghi(5); }
var TT = [['', 'Tất cả 5'], ['cho', 'Chờ giao 3']], DIEM = [['', 'Mọi điểm'], ['a', 'Điểm A']];
var NG = [['30', '30 ngày'], ['60', '60 ngày'], ['0', 'Tất cả']], HAN = [['qua', 'Quá hạn'], ['nay', 'Cần hôm nay']], BAN = [['q1', 'Quầy 1'], ['q2', 'Quầy 2']];
var kq = {};

/* Màn kiểu 1: đổi biến rồi go(man, true), đủ mọi loại bộ lọc và ô tìm chỉ nghe Enter. */
var L;
function man1() {
  tai.body.innerHTML = '<div id="vgbBody"><input id="oT" type="search" data-tim-enter="1" placeholder="Tìm mã" value="' + L.tim + '">' + g.locGonThe([
    { ten: 'Trạng thái', html: hang('tt', TT, L.tt) }, { ten: 'Điểm', html: hang('diem', DIEM, L.diem) },
    { ten: 'Khoảng ngày', ngay: 1, mac: 1, chu: L.tu ? '01/12 đến 05/12' : '', html: hang('ng', NG, L.tu ? '' : L.ng) },
    { ten: 'Hạn', chon: 1, html: hang('han', HAN, L.han) }, { ten: 'Quầy', phai: 1, html: hang('ban', BAN, L.ban) }],
    { nut: chip('gom', '1', 'Ẩn đã gom', L.gom) }) + '</div>';
  noi('tt', function (k) { L.tt = k; g.go(man1, true); }); noi('diem', function (k) { L.diem = k; g.go(man1, true); });
  noi('ng', function (k) { L.ng = k; L.tu = ''; g.go(man1, true); }); noi('han', function (k) { L.han = L.han === k ? '' : k; g.go(man1, true); });
  noi('ban', function (k) { L.ban = k; g.go(man1, true); }); noi('gom', function () { L.gom = !L.gom; g.go(man1, true); });
  var o = tai.getElementById('oT'); o.value = L.tim;
  o.addEventListener('keydown', function (e) { if (e.key === 'Enter') { L.tim = o.value; g.go(man1, true); } });
}
/* Màn kiểu 2: tự hỏi máy chủ sau mỗi chip, hiện khung chờ, câu trả lời mang theo bộ lọc lúc hỏi. */
var M, goi2 = [];
async function man2() {
  var luc = JSON.stringify(M); goi2.push(luc);
  tai.body.innerHTML = '<div id="vgbBody">Đang tải</div>';
  g.VGB_DANG_GOI++; await nghi(goi2.length % 2 ? 60 : 10); g.VGB_DANG_GOI--;
  M = JSON.parse(luc);
  tai.body.innerHTML = '<div id="vgbBody">' + g.locGonThe([{ ten: 'Trạng thái', html: hang('tt', TT, M.tt) }, { ten: 'Điểm', html: hang('diem', DIEM, M.diem) }]) + '</div>';
  noi('tt', function (k) { M.tt = k; man2(); }); noi('diem', function (k) { M.diem = k; man2(); });
}

(async function () {
  L = { tt: '', diem: '', ng: '60', tu: '', han: '', ban: 'q2', gom: false, tim: '' };
  g.S.stack = [man1]; man1();
  kq.chua_loc = [!!x(), gon()];
  L.tim = 'abc'; man1(); kq.chi_tim = !!x();

  L = { tt: 'cho', diem: 'a', ng: '60', tu: '2026-12-01', han: 'nay', ban: 'q2', gom: true, tim: 'abc' };
  man1(); ve = 0;
  kq.dau_hang = tai.body.querySelector('.lcg-c').children[0].hasAttribute('data-lcgbo');
  var nhan = SuKien('mousedown'); nhan.target = x().children[0]; g.locGonGiuO(nhan); var la = SuKien('mousedown'); la.target = tai.getElementById('oT'); g.locGonGiuO(la);
  kq.giu_o = [nhan.defaultPrevented === true || !!nhan._daChan, la.defaultPrevented === true || !!la._daChan];
  x().click(); await xong();
  kq.mot_lan = { L: L, ve: ve, con_x: !!x(), gon: gon() };

  M = { tt: 'cho', diem: 'a' }; g.S.stack = [man2]; await man2(); goi2 = [];
  x().click(); await xong();
  kq.may_chu = { M: M, goi: goi2.slice(), con_x: !!x() };

  /* Đang chờ máy chủ thì người dùng sang màn khác: không kéo về màn cũ. */
  M = { tt: 'cho', diem: 'a' }; g.S.stack = [man2]; await man2(); goi2 = [];
  var khac = 0; x().click(); await nghi(5); g.go(function () { khac++; tai.body.innerHTML = '<div id="vgbBody">Màn khác</div>'; }, false);
  await xong(); kq.roi_man = { khac: khac, goi: goi2.length, khoa: vm.runInContext('LCG_BO', g), gom: vm.runInContext('VGB_GOM_GO', g) };

  /* Màn tự xử bằng thuộc tính riêng, và màn khai không có nút. */
  var ds = [{ ten: 'Trạng thái', html: hang('tt', TT, 'cho') }];
  kq.rieng = [g.locGon(ds, { bo: 'pbo' }).indexOf('data-pbo="1"') > 0, g.locGon(ds, { bo: 'pbo' }).indexOf('data-lcgbo=') < 0, g.locGon(ds, { bo: 'khong' }).indexOf('lcg-x') < 0,
    g.locGon([{ ten: 'Trạng thái', html: hang('tt', TT, '') }], { bo: 'pbo', boHien: 1 }).indexOf('data-pbo="1"') > 0];

  /* Codex #1158: khoảng ngày tự điền có mục Tất cả thì về Tất cả dù khai mac; chip bật tắt riêng cũng là đang lọc. */
  var NGAY = [['30', '30 ngày'], ['60', '60 ngày'], ['0', 'Tất cả']], KG;
  function man3() {
    tai.body.innerHTML = '<div id="vgbBody">' + g.locGonThe([{ ten: 'Mọi ngày', ngay: 1, mac: 1, chu: KG.tu ? '01/12 đến 05/12' : '', html: hang('ng', KG.ds, KG.tu ? '' : KG.ng) }],
      { nut: chip('gom', '1', 'Ẩn đã gom', KG.gom) + (KG.cu === undefined ? '' : chip('mo-rong="1" data-cu', '1', 'Xem cả bản cũ', KG.cu)) }) + '</div>';
    noi('ng', function (k) { KG.ng = k; KG.tu = ''; g.go(man3, true); }); noi('gom', function () { KG.gom = !KG.gom; g.go(man3, true); }); noi('cu', function () { KG.cu = !KG.cu; g.go(man3, true); });
  }
  async function bam() { if (x()) x().click(); await xong(); }
  g.S.stack = [man3];
  KG = { ds: NGAY, tu: '2026-12-01', ng: '60', gom: false }; man3(); await bam(); kq.ngay_co_ca = KG.ng;
  KG = { ds: NGAY.slice(0, 2), tu: '2026-12-01', ng: '30', gom: false }; man3(); await bam(); kq.ngay_khong_ca = KG.ng;
  KG = { ds: NGAY, tu: '', ng: '60', gom: true }; man3(); kq.chip_rieng = [!!x()]; g.locGonLamMoi(tai.body.querySelector('[data-lcg]')); kq.chip_rieng.push(!!x());
  await bam(); kq.chip_rieng.push(KG.gom, !!x());
  KG = { ds: NGAY, tu: '', ng: '60', gom: false, cu: true }; man3(); kq.mo_rong = [!!x()]; KG.gom = true; man3(); await bam(); kq.mo_rong.push(KG.cu, KG.gom);

  /* Codex #1158 vòng 2: bộ lọc ngoài hàng chip. Khoảng số vẽ bằng kgThanhLoc thật; ô bước bấm lại là tắt. */
  var P = { ts: { so_ngay: 0, tien_tu: '5000', tien_den: '0', khach: 'KH1', ma: 'M1' }, buoc: '4' };
  vm.runInContext('var kgLocThu; function kgTs() { return kgLocThu; } function money(x) { return String(x); } function kmHangChip(s) { return s; } function posChipNut(a, c, on) { return "<button class=\\"posc" + (on ? " posc-on" : "") + "\\" " + a + ">" + c + "</button>"; }', g);
  var M15 = fs.readFileSync(path.join(__dirname, '../../../public/js/bep/15-khuon-danh-sach.js'), 'utf8'), ka = M15.indexOf('function kgThanhLoc');
  vm.runInContext(M15.slice(ka, M15.indexOf('\n}\n', ka) + 3), g);
  function man4() {
    g.kgLocThu = P.ts;
    tai.body.innerHTML = '<div id="vgbBody"><div data-buoc="4"' + (P.buoc ? ' data-oloc="1"' : '') + '>Bước 4</div>' + g.kgThanhLoc({ ma: 'x', loc: [{ kieu: 'ngay' }, { kieu: 'tim_chu', k: 'ma', nhan: 'Mã' }, { kieu: 'chon_mot', k: 'khach', nhan: 'Khách' }, { kieu: 'khoang_so', k: 'tien', nhan: 'Tiền' }] }) + '</div>';
    noi('buoc', function (k) { P.buoc = P.buoc === k ? '' : k; g.go(man4, true); });
    Array.prototype.forEach.call(tai.body.querySelectorAll('[data-kgtxt]'), function (n) { n.tagName = 'INPUT'; n.value = n.getAttribute('value') || ''; n.addEventListener('change', function () { P.ts[n.getAttribute('data-kgtxt')] = n.value; g.go(man4, true); }); });
  }
  g.S.stack = [man4]; man4(); kq.ngoai = [!!x()]; ve = 0; await bam();
  kq.ngoai.push(P.ts.tien_tu, P.ts.khach, P.ts.ma, P.buoc, ve, !!x());

  /* Ô tìm: chạm cuối ô thì xoá và báo cho màn; chạm giữa ô, ô số, ô trống thì không. */
  function o(thuoc, gt) {
    tai.body.innerHTML = '<input ' + thuoc + '>'; var n = tai.body.querySelector('input'); n.value = gt; n.tagName = 'INPUT';
    n.getBoundingClientRect = function () { return { left: 0, right: 300 }; }; n.focus = function () {};
    nhat = []; ['input', 'change', 'keydown'].forEach(function (l) { n.addEventListener(l, function (e) { nhat.push(l + (e.key || '') + ':' + n.value); }); });
    return n;
  }
  function cham(n, px) { g.oTimBam({ target: n, clientX: px }); return [n.value, nhat.join(' ')]; }
  kq.o = {
    cuoi: cham(o('type="search" placeholder="Mã vé"', 'abc'), 280), giua: cham(o('type="search" placeholder="Mã vé"', 'abc'), 150),
    enter: cham(o('placeholder="Tìm mã phiếu" data-tim-enter="1"', 'abc'), 280), go_ten: cham(o('placeholder="Gõ tên khách"', 'abc'), 280),
    khai: cham(o('placeholder="Mã hoá đơn" data-otim="1"', 'abc'), 280), thuong: cham(o('placeholder="Ghi chú"', 'abc'), 280), so: cham(o('placeholder="Tìm số" data-oso="1"', '12'), 280), trong: cham(o('type="search" placeholder="Tìm"', ''), 280)
  };
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e.stack || e)); process.exit(1); });
