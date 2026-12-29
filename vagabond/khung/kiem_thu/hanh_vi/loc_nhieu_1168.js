/* v1168 bộ lọc kiểu Pancake: chọn nhiều, loại trừ, dấu X từng bộ lọc, lưu và áp bộ lọc. Nạp khối thật của
   15-khuon-danh-sach.js, locHang và locTim thật của 09-tinh-tien-quay.js, go() thật của 01-khung-app.js. In JSON. */
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js'), tai = dg.taiLieuGia(), BEP = path.join(__dirname, '../../../public/js/bep/');
var ve = 0, tin = [], goi = [], dsLuu = [];
var g = {
  document: tai, setTimeout: setTimeout, Date: Date, console: console, window: {}, location: { href: '' }, history: { pushState: function () {} },
  Event: function (l, t) { return dg.suKien(l, t); }, KeyboardEvent: function (l, t) { return dg.suKien(l, t); },
  h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); },
  money: function (n) { return String(n); }, vgbKhop: function (ds, q) { return !q || ds.join(' ').toLowerCase().indexOf(q.toLowerCase()) >= 0; },
  sheet: function (t, muc, dang, xong) { g.shMo = { muc: muc, xong: xong }; }, busy: function () {}, toast: function (t) { tin.push(t); }, errMsg: String, S: { stack: [], duong: ['/thu'], cuon: [0] },
  VGB_THAY_NAC: false, VGB_CUON: 0, VGB_DANG_GOI: 0, vgbNacDuong: function () { return ''; }, vgbApNac: function () {},
  api: async function (m, a) { goi.push([m.split('.').pop(), a]); return m.slice(-3) === '.ds' ? { ds: dsLuu, duoc_chung: 1 } : { name: 'x' }; },
  render: function () { ve++; return g.S.stack[g.S.stack.length - 1](); }
};
vm.createContext(g);
tai.addEventListener = function (l, f) { tai.body.addEventListener(l, f); };
var S15 = fs.readFileSync(BEP + '15-khuon-danh-sach.js', 'utf8'), Q = fs.readFileSync(BEP + '09-tinh-tien-quay.js', 'utf8'), K = fs.readFileSync(BEP + '01-khung-app.js', 'utf8');
function ham(s, ten) { var a = s.indexOf('function ' + ten + '('); return s.slice(a, s.indexOf('\n}\n', a) + 3); }
vm.runInContext(['locHang', 'locTim', 'posChipNut', 'kmHangChip'].map(function (t) { return ham(Q.indexOf('function ' + t + '(') >= 0 ? Q : S15, t); }).filter(Boolean).join('\n'), g);
if (!g.kmHangChip) g.kmHangChip = function (s) { return '<div>' + s + '</div>'; };
var a = K.indexOf('var VGB_GOM_GO'); vm.runInContext(K.slice(a, K.indexOf('\n}\n', a) + 3), g);
require('./loc_gon_that.js')(g);
vm.runInContext(S15.slice(S15.indexOf('function dsCongCu('), S15.indexOf('/* v631 (Codex #531')) + ham(S15, 'dsccHang') + ham(S15, 'dsCongCuNoi') + "\nvar DS_KY = [];\ndocument.addEventListener('click', locGonBam);", g);

function nghi(ms) { return new Promise(function (ok) { setTimeout(ok, ms || 5); }); }
async function xong() { await nghi(10); for (var i = 0; i < 300 && vm.runInContext('LCG_BO', g); i++) await nghi(10); await nghi(10); }
function chu(e) { return e.textContent.replace(/\s+/g, ' ').trim(); }
function b(s) { return tai.body.querySelector(s); }
function tat(s) { return Array.prototype.slice.call(tai.body.querySelectorAll(s)); }
function gon() { return tat('[data-lcgn]').filter(function (n) { return n.classList.contains('posc-on'); }).map(chu); }

/* Màn 1: hàng chip tự vẽ kiểu locHang, bộ nghe riêng của màn. */
var ROWS = [{ t: 'cho', k: 'A' }, { t: 'dang', k: 'A' }, { t: 'xong', k: 'B' }, { t: 'xong', k: 'C' }, { t: 'huy', k: 'B' }];
var TT = [{ k: '', nhan: 'Tất cả', loc: function () { return true; } }].concat([['cho', 'Chờ'], ['dang', 'Đang giao'], ['xong', 'Đã giao'], ['huy', 'Đã huỷ'], ['treo', 'Treo']].map(function (x) {
  return { k: x[0], nhan: x[1], loc: function (r) { return r.t === x[0]; } }; }));
var KE = [{ k: '', nhan: 'Mọi kênh', loc: function () { return true; } }].concat(['A', 'B', 'C'].map(function (x) { return { k: x, nhan: 'Kênh ' + x, loc: function (r) { return r.k === x; } }; }));
var L = { tt: '', k: '' }, ra;
function man1() {
  var f = g.locTim(TT, L.tt), e = g.locTim(KE, L.k); L.tt = f.k; L.k = e.k;
  ra = ROWS.filter(f.loc).filter(e.loc).length;
  tai.body.innerHTML = '<div id="vgbBody">' + g.locGonThe([{ ten: 'Trạng thái', tap: L.tt, html: g.locHang(TT, L.tt, 'data-tt', ROWS) }, { ten: 'Kênh', tap: L.k, html: g.locHang(KE, L.k, 'data-ke', ROWS) }]) + '</div>';
  tat('[data-tt]').forEach(function (n) { n.onclick = function () { L.tt = n.getAttribute('data-tt'); g.go(man1, true); }; });
  tat('[data-ke]').forEach(function (n) { n.onclick = function () { L.k = n.getAttribute('data-ke'); g.go(man1, true); }; });
}
/* Màn 2: dsCongCu, chip không có dòng nào thì ẩn. */
var M = { diem: '', gio: '' };
function man2() {
  var c = { ma: 'thu', ho: [{ k: 'diem', nhieu: 1, tatCa: 'Mọi điểm', chon: M.diem, dem: { tat_ca: 3, D1: 2, D2: 1 }, ds: [{ k: 'D1', ten: 'Điểm Một' }, { k: 'D2', ten: 'Điểm Hai' }, { k: 'D3', ten: 'Điểm Ba' }] },
    { k: 'gio', tatCa: 'Mọi khung giờ', chon: M.gio, dem: { tat_ca: 3, sang: 3 }, ds: [{ k: 'sang', ten: 'Sáng' }, { k: 'chieu', ten: 'Chiều' }] }] };
  tai.body.innerHTML = '<div id="vgbBody">' + g.dsCongCu(c) + '</div>';
  g.dsCongCuNoi(b('#vgbBody'), c, function (ho, v) { M[ho] = v; g.go(man2, true); });
}

/* Màn 3: dsCongCu có thêm hàng màn tự vẽ (hoThem) với bộ nghe riêng, như Bill chưa khớp đối tác. */
var N = { diem: '', tt: '' };
function man3() {
  var c = { ma: 'thu', ho: [{ k: 'diem', nhieu: 1, tatCa: 'Mọi điểm', chon: N.diem, dem: { tat_ca: 3, D1: 2, D2: 1 }, ds: [{ k: 'D1', ten: 'Điểm Một' }, { k: 'D2', ten: 'Điểm Hai' }, { k: 'D3', ten: 'Điểm Ba' }] }],
    hoThem: [{ ten: 'Trạng thái', tap: N.tt, html: g.locHang(TT, N.tt, 'data-tt', ROWS) }] };
  tai.body.innerHTML = '<div id="vgbBody">' + g.dsCongCu(c) + '</div>';
  g.dsCongCuNoi(b('#vgbBody'), c, function (ho, v) { if (ho === 'diem') N.diem = v; g.go(man3, true); });
  tat('[data-tt]').forEach(function (n) { n.onclick = function () { N.tt = n.getAttribute('data-tt'); g.go(man3, true); }; });
}

/* Màn 4: Đơn hàng, đổi Ngày lên đơn kéo theo ngày nhận, bằng sddDatLen thật của 63-don-dat-truoc.js. */
vm.runInContext("var sdd = { ngay: 'hom_nay', len: '', tu: '', lenCu: 0 };" + ham(fs.readFileSync(BEP + '63-don-dat-truoc.js', 'utf8'), 'sddDatLen') + ham(fs.readFileSync(BEP + '63-don-dat-truoc.js', 'utf8'), 'sddNgayMac'), g);
function man4() {
  var s = g.sdd, muc = [{ k: 'hom_nay', ten: 'Hôm nay' }, { k: 'hom_qua', ten: 'Hôm qua' }], dem = { tat_ca: 2, hom_nay: 1, hom_qua: 1 };
  var c = { ma: 'thu4', ho: [{ k: 'ngay', tatCa: 'Mọi ngày tới', chon: s.ngay, dem: dem, ds: muc }, { k: 'len', ten: 'Ngày lên đơn', tatCa: 'Mọi lúc lên đơn', chon: s.len, dem: dem, ds: muc }] };
  tai.body.innerHTML = '<div id="vgbBody">' + g.dsCongCu(c) + '</div>';
  g.dsCongCuNoi(b('#vgbBody'), c, function (ho, v) { if (ho === 'ngay') s.ngay = v; else g.sddDatLen(v); g.go(man4, true); });
}
/* Màn 5: hàng có hơn 8 lựa chọn nên mở bảng có ô tìm. */
var P = { m: '' };
function man5() {
  var ds = ['', 'a', 'b', 'c', 'd', 'e', 'f', 'g', 'i', 'j'];
  tai.body.innerHTML = '<div id="vgbBody">' + g.locGonThe([{ ten: 'Món', html: '<div>' + ds.map(function (k) { return g.posChipNut('data-mon="' + k + '"', k ? 'Món ' + k : 'Mọi món', P.m === k); }).join('') + '</div>' }]) + '</div>';
  tai.body.onclick = function (e) { var n = e.target.closest('[data-mon]'); if (n) { P.m = n.getAttribute('data-mon'); g.go(man5, true); } };
}

/* Màn 6: như Báo giá, Lệnh sản xuất: hàng không có mục Tất cả, bấm lại chip đang chọn là bỏ lọc. Bếp có mục Tất cả mà cũng bật tắt. */
var T = { v: '', bep: '', tab: 'lam' };
function man6() {
  var hang = function (ten, ds) { return g.kmHangChip(ds.map(function (x) { return g.posChipNut('data-f' + ten + '="' + x[0] + '"', x[1], T[ten] === x[0]); }).join('')); };
  tai.body.innerHTML = '<div id="vgbBody">' + g.locGonThe([{ ten: 'Trạng thái', chon: 1, tap: T.v, html: hang('v', [['nhap', 'Nháp'], ['gui', 'Đã gửi'], ['chot', 'Đã chốt']]) },
    { ten: 'Bếp', tap: T.bep, html: hang('bep', [['', 'Mọi bếp'], ['b1', 'Bếp Một'], ['b2', 'Bếp Hai'], ['b3', 'Bếp Ba']]) },
    { ten: 'Tình trạng', tap: T.tab, html: hang('tab', [['lam', 'Đang làm'], ['xong', 'Đã xong'], ['huy', 'Đã huỷ'], ['all', 'Tất cả']]) }]) + '</div>';
  b('#vgbBody').onclick = function (e) {
    var n = e.target.closest('[data-fv],[data-fbep],[data-ftab]'); if (!n) return;
    if (n.hasAttribute('data-ftab')) { T.tab = n.getAttribute('data-ftab'); return g.go(man6, true); }
    var ho = n.hasAttribute('data-fv') ? 'v' : 'bep', v = n.getAttribute('data-f' + ho);
    T[ho] = T[ho] === v ? '' : v; g.go(man6, true);
  };
}

(async function () {
  var kq = { thuan: {
    khop: [g.locKhop('', 'a'), g.locKhop('a', 'a'), g.locKhop('a|b', 'b'), g.locKhop('a|b', 'c'), g.locKhop('!a|b', 'b'), g.locKhop('!a|b', 'c'), g.locKhop('!a', ''), g.locKhop('a', ['c', 'a']), g.locKhop('!a', ['c', 'a'])],
    ten: ['5 sao <span>20</span>', '📝 Còn nháp · 0', 'Đã đếm (1.204)', 'Kho 2', '<b>3</b> Chờ duyệt'].map(g.locTapTen),
    chu: [g.locChu('a', String), g.locChu('!a|b', String), g.locChu('mot muc rat dai|hai muc rat dai|ba', String)],
    tim: [g.locTim(TT, 'cho|la').k, g.locTim(TT, '!la').k, g.locTim(TT, '!cho|xong').nhan, g.locTim(TT, 'dang').nhan],
    ghep: [g.locGhep([], true), g.locGhep(['a', 'b'], true), g.locGhep(['a'], false)]
  } };
  g.S.stack = [man1]; man1();
  kq.dau = { gon: gon(), luu: chu(b('[data-lcgluu]')), nhieu: tat('[data-locnhieu]').length };
  /* Mở bảng chọn nhiều của Trạng thái, chọn hai mục, loại trừ. */
  b('[data-locnhieu]').click();
  kq.bang = { muc: tat('[data-ln]').map(chu), tc: chu(b('[data-lntc]')) };
  b('[data-ln="xong"]').click(); b('[data-ln="huy"]').click(); b('[data-lnk="1"]').click();
  kq.nut = chu(b('[data-lnok]')); b('[data-lnok]').click(); await xong();
  kq.tru = { tt: L.tt, ra: ra, gon: gon(), bang: !!b('.sh'), chip: tat('[data-tt]').map(function (n) { return n.getAttribute('data-tt'); }) };
  b('[data-ke="A"]').click(); await xong();
  kq.hai = { ra: ra, gon: gon() };
  /* Lưu bộ đang chọn. */
  b('[data-lcgluu]').click(); await xong(); b('[data-llm]').click(); b('[data-lsten]').value = 'Bộ thử'; b('[data-lschung]').checked = true; b('[data-lsok]').click(); await xong();
  var l = goi[goi.length - 1]; kq.luu = [l[0], l[1].man, l[1].ten, JSON.parse(l[1].loc), l[1].chung];
  /* X một bộ lọc: chỉ bộ đó về mặc định. */
  b('[data-lcgdx="Kênh"]').click(); await xong(); kq.x = { L: Object.assign({}, L), ra: ra };
  b('[data-lcgbo]').click(); await xong(); kq.bo = Object.assign({}, L);
  /* Áp lại bộ đã lưu, có mục đang 0 dòng (treo) nên không có chip trên màn. */
  dsLuu = [{ name: 'b1', ten: 'Bộ thử', loc: { 'Trạng thái': ['tt=!xong|huy'], 'Kênh': ['ke=A'] }, sua: 1, mo_ta: '' }, { name: 'b2', ten: 'Treo', loc: { 'Trạng thái': ['tt=treo'] }, sua: 1, mo_ta: '' },
    { name: 'b3', ten: 'Cũ', loc: { 'Kênh': ['chu=Kênh lạ'] }, sua: 1, mo_ta: '' }];
  b('[data-lcgluu]').click(); await xong(); b('[data-lla="b1"]').click(); await xong();
  kq.ap = { L: Object.assign({}, L), ra: ra, ten: chu(b('[data-lcgluu]')), tin: tin.length };
  b('[data-lcgluu]').click(); await xong(); b('[data-lla="b2"]').click(); await xong();
  kq.ap_an = { L: Object.assign({}, L), ra: ra, ten: chu(b('[data-lcgluu]')) };
  tin = []; b('[data-lcgluu]').click(); await xong(); b('[data-lla="b3"]').click(); await xong(); kq.ap_la = tin.length;
  /* dsCongCu. */
  g.S.stack = [man2]; g.S.duong = ['/thu2']; man2();
  kq.cc_nhieu = tat('[data-locnhieu]').map(function (n) { return n.getAttribute('data-locnhieu'); });
  dsLuu = [{ name: 'c1', ten: 'Ba chiều', loc: { 'Điểm': ['dscc=diem|D3'], 'Khung giờ': ['dscc=gio|chieu'] }, sua: 0, mo_ta: '' }];
  b('[data-lcgluu]').click(); await xong(); b('[data-lla="c1"]').click(); await xong();
  kq.cc = { M: Object.assign({}, M), gon: gon(), ten: chu(b('[data-lcgluu]')), man: goi[goi.length - 1][1].man };
  b('[data-locnhieu]').click(); b('[data-ln="D1"]').click(); b('[data-lnok]').click(); await xong(); kq.cc2 = { diem: M.diem, gon: gon() };
  g.S.stack = [man3]; g.S.duong = ['/thu3']; man3();
  dsLuu = [{ name: 'd1', ten: 'Hàng tự vẽ', loc: { 'Điểm': ['dscc=diem|!D1|D3'], 'Trạng thái': ['tt=!cho|dang'] }, sua: 0, mo_ta: '' },
    { name: 'd2', ten: 'Mã đã bỏ', loc: { 'Trạng thái': ['kieu=!x|y'], 'Hàng cũ': ['kieu=z'] }, sua: 0, mo_ta: '' }];
  b('[data-lcgluu]').click(); await xong(); b('[data-lla="d1"]').click(); await xong();
  kq.tu_ve = { N: Object.assign({}, N), ten: chu(b('[data-lcgluu]')) };
  tin = []; b('[data-lcgluu]').click(); await xong(); b('[data-lla="d2"]').click(); await xong(); kq.tu_ve_la = tin.length;
  /* Đang chọn dở thì màn tự tải lại, rồi mới bấm áp dụng. */
  L.tt = L.k = ''; g.S.stack = [man1]; g.S.duong = ['/thu']; man1(); tin = [];
  b('[data-locnhieu]').click(); b('[data-ln="xong"]').click();
  var hop = b('.sh'); man1(); tai.body.appendChild(hop);
  b('[data-ln="huy"]').click(); b('[data-lnok]').click(); await xong();
  kq.tai_lai = { tt: L.tt, tin: tin.length };
  b('[data-locnhieu]').click(); b('[data-ln="xong"]').click(); hop = b('.sh'); tai.body.innerHTML = ''; tai.body.appendChild(hop); b('[data-lnok]').click(); await xong();
  kq.mat_hang = [L.tt, tin.length];
  g.S.stack = [man5]; man5(); b('[data-lcgn]').click(); man5(); g.shMo.xong(g.shMo.muc.filter(function (x) { return x.label === 'Món i'; })[0]); await xong();
  kq.bang_tim = P.m;
  /* Bộ đã lưu ghi rõ cả ngày nhận lẫn ngày lên đơn; bộ chỉ ghi ngày lên đơn; bấm tay. */
  var ap4 = async function (loc, dau) {
    Object.assign(g.sdd, { ngay: '', len: '', tu: '', lenCu: 0 }, dau); g.S.stack = [man4]; g.S.duong = ['/thu4']; man4();
    dsLuu = [{ name: 'e', ten: 'E', loc: loc, sua: 0, mo_ta: '' }];
    b('[data-lcgluu]').click(); await xong(); b('[data-lla="e"]').click(); await xong();
    return [g.sdd.ngay, g.sdd.len];
  };
  var caHai = { 'Ngày tới': ['dscc=ngay|hom_nay'], 'Ngày lên đơn': ['dscc=len|hom_qua'] }, chiLen = { 'Ngày lên đơn': ['dscc=len|hom_qua'] };
  kq.ten4 = (man4(), tat('[data-lcgo]').map(function (o) { return o.getAttribute('data-lcgten'); }));
  if (kq.ten4[0] !== 'Ngày tới') { caHai[kq.ten4[0]] = caHai['Ngày tới']; delete caHai['Ngày tới']; }
  kq.hai_ngay = [await ap4(caHai, {}), await ap4(caHai, { ngay: 'hom_nay' }), await ap4(chiLen, { ngay: 'hom_nay' })];
  Object.assign(g.sdd, { ngay: 'hom_nay', len: '', lenCu: 0 }); g.sddDatLen('hom_qua'); var tay = [g.sdd.ngay]; g.sddDatLen(''); kq.tay = tay.concat(g.sdd.ngay);
  /* Hàng không có mục Tất cả: X từng bộ lọc, Bỏ lọc, áp bộ đã lưu, bỏ hết trong bảng, bấm áp dụng mà không đổi gì. */
  g.S.stack = [man6]; g.S.duong = ['/thu6']; kq.khong_ca = [];
  var dat6 = async function (v, viec) {
    if (b('.sh')) b('.sh').remove();
    T.v = v; T.bep = 'b1'; man6(); await viec(); await xong();
    kq.khong_ca.push([v, T.v, T.bep, !!b('.sh')]);
  };
  for (var gt of ['nhap', 'nhap|gui', '!nhap', '!nhap|gui']) {
    await dat6(gt, function () { b('[data-lcgdx="Trạng thái"]').click(); });
    await dat6(gt, function () { b('[data-lcgbo]').click(); });
    await dat6(gt, async function () {
      dsLuu = [{ name: 'g', ten: 'Chỉ bếp', loc: { 'Bếp': ['fbep=b2'] }, sua: 0, mo_ta: '' }];
      b('[data-lcgluu]').click(); await xong(); b('[data-lla="g"]').click();
    });
    await dat6(gt, function () { b('[data-locnhieu]').click(); tat('[data-ln]').filter(function (n) { return n.classList.contains('on'); }).forEach(function (n) { b('[data-ln="' + n.getAttribute('data-ln') + '"]').click(); }); b('[data-lnok]').click(); });
    await dat6(gt, function () { b('[data-locnhieu]').click(); b('[data-lnok]').click(); });
  }
  T.bep = '!b1|b2'; T.v = ''; man6(); tat('[data-locnhieu]')[1].click(); b('[data-lnok]').click(); await xong(); kq.bep_giu = T.bep;
  tat('[data-locnhieu]')[2].click(); b('[data-ln="lam"]').click(); b('[data-lnok]').click(); await xong(); kq.bo_het = T.tab;
  process.stdout.write(JSON.stringify(kq));
  process.exit(0);
})().catch(function (e) { console.error(e && e.stack || e); process.exit(1); });
