/* v854 bảng Bản mới: chạy THẬT 73-ban-moi.js trên DOM giả (dom_gia.js).
   Dùng bởi thu_ban_moi_657.py: in một JSON kết quả ra stdout.
   Đối số: đường dẫn 73-ban-moi.js. Dữ liệu bản tin là dữ liệu giả. */
'use strict';
var vm = require('vm'), fs = require('fs'), path = require('path');
var dg = require(path.join(__dirname, 'dom_gia.js'));
var TEP = process.argv[2];

var TIN = {
  den: 848, nhom: 'Bếp / Kho', cac_nhom: ['Sales / Quầy', 'Bếp / Kho', 'Kế toán / Thu mua', 'Marketing'],
  ban: [{ so: 848, ngay: '2026-11-19 22:10',
    moi: [{ chu: 'Màn A mới cho ca thử.', muc: 'Mục A' }, { chu: 'Nút B gọn hơn.', muc: '' }],
    viec: { 'Sales / Quầy': [{ chu: 'Việc quầy một.', muc: 'Mục Q' }, { chu: 'Việc quầy hai.', muc: 'Mục Q' }],
      'Bếp / Kho': [{ chu: 'Việc bếp một.', muc: 'Mục B' }], 'Kế toán / Thu mua': [], 'Marketing': [] } }]
};

/* Màn Các bản đã lên (dữ liệu giả): bản 848 đang xem và hai bản cũ hơn. */
var CAC_BAN = { den: 848, nhom: 'Bếp / Kho', cac_nhom: TIN.cac_nhom, ban: [TIN.ban[0],
  { so: 846, ngay: '2026-11-10 21:00', moi: [{ chu: 'Bản cũ A.', muc: '' }], viec: { 'Bếp / Kho': [{ chu: 'Việc cũ.', muc: 'Mục C' }] } },
  { so: 845, ngay: '2026-11-08 21:00', moi: [{ chu: 'Bản cũ B.', muc: '' }], viec: {} }] };

function moi(o) {
  var doc = dg.taiLieuGia();
  doc.head = new dg.ElementGia('head');
  doc.hidden = false;
  var goc = new dg.ElementGia('div');
  goc.setAttribute('id', 'vgb');
  goc.innerHTML = '<div class="vh"><button id="vgbBack">Quay</button><button id="vgbHome">Nhà</button><button id="vgbAcc">TK</button></div><div class="vb"></div>';
  doc.body.appendChild(goc);
  var ss = {}, ls = {}, nav = [], goi = [], diToi = [];
  var c = {
    APPVER: o.appver, S: o.S, document: doc, VGB_SO_GOI: 0,
    hardNav: function () { nav.push(1); },
    sessionStorage: { getItem: function (k) { return k in ss ? ss[k] : null; }, setItem: function (k, v) { ss[k] = String(v); } },
    localStorage: { getItem: function (k) { return k in ls ? ls[k] : null; }, setItem: function (k, v) { ls[k] = String(v); } },
    fetch: function (url) {
      goi.push(url);
      if (o.loiMang) return Promise.reject(new Error('mất mạng'));
      var tl = url.indexOf('cac_ban') >= 0 ? (o.cacBan || CAC_BAN) : (o.tin || TIN);
      return Promise.resolve({ ok: true, json: function () { return Promise.resolve({ message: tl }); } });
    },
    h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
    uiBSvg: function (t) { return '<svg class="uii" data-ten="' + t + '"></svg>'; },
    uiB: function () { return false; },
    go: function (f) { diToi.push(f.name || 'an'); },
    scrSoTay: function scrSoTay() {}, stMoMuc: function (t) { diToi.push('muc:' + t); },
    setInterval: function () {}, setTimeout: function () {},
    window: { innerWidth: 390, addEventListener: function () {} },
    Date: Date, parseInt: parseInt, isFinite: isFinite, String: String, Promise: Promise, Object: Object, Math: Math, Error: Error,
    encodeURIComponent: encodeURIComponent
  };
  c.scrHome = function scrHome() {};
  if (o.trangChu) c.S.stack = [c.scrHome];
  vm.createContext(c);
  require('./loc_gon_that.js')(c);
  vm.runInContext(fs.readFileSync(TEP, 'utf8'), c);
  c.nav = nav; c.ss = ss; c.ls = ls; c.goi = goi; c.diToi = diToi; c.goc = goc;
  return c;
}
function cho() { return new Promise(function (r) { setImmediate(r); }); }
async function choLau() { for (var i = 0; i < 6; i++) await cho(); }
function bam(el) { el.dispatchEvent(dg.suKien('click', {}, el)); }
/* Chữ thấy trên màn: đi qua các con, không đọc chuỗi HTML gán lúc đầu. */
function chu(el) {
  if (!el) return '';
  var t = el._chu || '';
  el.children.forEach(function (c) { t += ' ' + chu(c); });
  return t.replace(/\s+/g, ' ').trim();
}
function thuTu(vh) { return vh.children.map(function (x) { return x.getAttribute('id'); }); }

(async function () {
  var kq = {};
  // Hành vi cũ v657 giữ nguyên.
  var a = moi({ appver: '656', S: { stack: [], draft: null }, trangChu: 1 });
  kq.can = [a.banMoiCanTai('656', 657), a.banMoiCanTai('657', 657), a.banMoiCanTai('657', -1), a.banMoiCanTai('657', 'x'), a.banMoiCanTai('657', 658)];
  kq.trangChu = [a.banMoiXuLy(657), a.nav.length, !!a.document.getElementById('vgbBanMoiNut')];
  kq.lan2 = [a.banMoiXuLy(657), a.nav.length, !!a.document.getElementById('vgbBanMoiNut')];
  var g = moi({ appver: '656', S: { stack: [], draft: null }, trangChu: 1 });
  g.S.stack.push(function () {});
  kq.trenTrangChu = [g.banMoiXuLy(657), g.nav.length];
  var d = moi({ appver: '656', S: { stack: [], draft: { items: [1] } }, trangChu: 1 });
  kq.phieuDo = [d.banMoiXuLy(657), d.nav.length];
  var e = moi({ appver: '657', S: { stack: [], draft: null }, trangChu: 1 });
  kq.bangNhau = [e.banMoiXuLy(657), e.nav.length, !!e.document.getElementById('vgbBanMoiNut')];
  kq.mayChuLoi = moi({ appver: '656', S: { stack: [], draft: null }, trangChu: 1 }).banMoiXuLy(undefined);

  // Đang làm dở: nút tròn chen vào đầu trang trước nút Trang chủ, bong bóng hiện.
  var b = moi({ appver: '847', S: { stack: [function () {}, function () {}], draft: null, me: { bo_phan: 'Bếp Baker - TV' } } });
  kq.dangLam = [b.banMoiXuLy(848), b.nav.length];
  var vh = b.goc.querySelector('.vh');
  kq.thuTuNut = thuTu(vh);
  kq.khungTop = b.goc.style.top || '';
  kq.khongDaiCu = !b.document.getElementById('vgbBanMoi');
  kq.bbTruocTin = chu(b.document.getElementById('vgbBmBb'));
  await choLau();
  kq.goiTin = b.goi.filter(function (u) { return u.indexOf('ban_tin') >= 0; }).length;
  kq.thamSo = b.goi[0] || '';
  kq.bb = chu(b.document.getElementById('vgbBmBb'));
  // Vẽ lại đầu trang (frame gọi banMoiSauKhung) không gắn trùng nút.
  b.banMoiSauKhung(vh); b.banMoiSauKhung(vh);
  kq.motNut = vh.querySelectorAll('#vgbBanMoiNut').length;
  // Bấm Xem trên bong bóng: bong bóng gọn lại, bảng Bản mới mở.
  bam(b.document.querySelector('[data-bmbb="xem"]'));
  await choLau();
  kq.bbSauXem = !!b.document.getElementById('vgbBmBb');
  kq.bbGhiDong = b.ss.vgb_bm_bb;
  var bang = b.document.getElementById('vgbBmBang');
  kq.coBang = !!bang;
  kq.bangChu = chu(bang);
  kq.nhomKhac = bang.querySelectorAll('[data-bmnhom]').map(function (x) { return [x.getAttribute('data-bmnhom'), x.getAttribute('aria-expanded'), x.hasAttribute('disabled')]; });
  // Mở nhóm Sales / Quầy: thấy hai việc của quầy.
  bam(bang.querySelector('[data-bmnhom="Sales / Quầy"]'));
  kq.moQuay = [bang.querySelector('[data-bmnhom="Sales / Quầy"]').getAttribute('aria-expanded'), chu(bang).indexOf('Việc quầy hai.') >= 0];
  // Bấm Xem hướng dẫn: mở đúng mục sổ tay, đánh dấu đã đọc.
  bam(bang.querySelector('[data-bmmuc="Mục B"]'));
  kq.moMuc = [b.diToi.slice(-1)[0], !!b.document.getElementById('vgbBmBang'), b.ls.vgb_bm_da_xem || ''];
  // Bấm nút tròn mở lại bảng, Tải lại ngay: tải lại, ghi đã thử số này.
  bam(vh.querySelector('#vgbBanMoiNut'));
  await choLau();
  bam(b.document.getElementById('vgbBmBang').querySelector('[data-bmb="tai"]'));
  kq.taiLai = [b.nav.length, b.ss.vgb_ban_moi];

  // Để sau: bảng đóng, chưa tính là đã đọc, bong bóng không hiện lại trong phiên.
  var k = moi({ appver: '847', S: { stack: [function () {}, function () {}], draft: null, me: { bo_phan: 'Kế toán' } } });
  k.banMoiXuLy(848); await choLau();
  await k.bmMoBang('moi');
  bam(k.document.getElementById('vgbBmBang').querySelector('[data-bmb="sau"]'));
  k.banMoiXuLy(848); await choLau();
  kq.deSau = [!!k.document.getElementById('vgbBmBang'), k.ls.vgb_bm_da_xem || '', !!k.document.getElementById('vgbBmBb'), !!k.document.getElementById('vgbBanMoiNut')];

  // v903: tải xong (máy chưa đọc bản nào): hỏi cả đợt deploy, không tự mở
  // bảng; nút tròn và bong bóng nhấp nháy tới khi mở xem.
  var t = moi({ appver: '848', S: { stack: [], draft: null, user: 'nv@vd.vn', me: { bo_phan: '' } }, trangChu: 1 });
  kq.sauTai1 = await t.bmSauTai();
  kq.sauTaiHoi = t.goi[0] || '';
  var nut = t.document.getElementById('vgbBanMoiNut'), bbT = t.document.getElementById('vgbBmBb');
  kq.sauTaiBao = [!!t.document.getElementById('vgbBmBang'), !!nut && nut.getAttribute('class'), !!bbT && bbT.getAttribute('class'), chu(bbT)];
  // Bấm Xem trên bong bóng: bảng mở, thôi nhấp nháy, dưới có Các bản trước.
  bam(bbT.querySelector('[data-bmbb="xem"]'));
  await choLau();
  var b2 = t.document.getElementById('vgbBmBang');
  kq.sauTaiChu = chu(b2);
  kq.sauTaiNhom = b2.querySelectorAll('[data-bmnhom]').length;
  kq.thoiNhay = [nut.getAttribute('class'), t.ss.vgb_bm_mo];
  kq.cacBanTruoc = b2.querySelectorAll('[data-bmso]').map(function (x) { return x.getAttribute('data-bmso'); });
  kq.hoiCacBan = t.goi.filter(function (u) { return u.indexOf('cac_ban') >= 0; })[0] || '';
  bam(b2.querySelector('[data-bmb="doc"]'));
  kq.sauTaiDoc = t.ls.vgb_bm_da_xem;
  kq.sauDocNut = [!!t.document.getElementById('vgbBanMoiNut'), !!t.document.getElementById('vgbBmBb')];
  kq.sauTai2 = await t.bmSauTai();
  // Đã đọc tới 846: chỉ hỏi từ 846, không hỏi cả đợt.
  var tq = moi({ appver: '848', S: { stack: [], draft: null, user: 'nv@vd.vn' }, trangChu: 1 });
  tq.ls.vgb_bm_da_xem = '846';
  await tq.bmSauTai();
  kq.hoiTuDaDoc = tq.goi[0] || '';
  // Nút tròn: bấm mở bảng; bản trước trong bảng bấm vào mở đúng bản đó.
  var tn = moi({ appver: '848', S: { stack: [], draft: null, user: 'nv@vd.vn' }, trangChu: 1 });
  await tn.bmSauTai();
  bam(tn.document.getElementById('vgbBmBb').querySelector('[data-bmbb="dong"]'));
  var nutN = tn.document.getElementById('vgbBanMoiNut');
  kq.gonBb = [!!tn.document.getElementById('vgbBmBb'), nutN.getAttribute('class')];
  bam(nutN);
  await choLau();
  bam(tn.document.getElementById('vgbBmBang').querySelector('[data-bmso="846"]'));
  await choLau();
  var bx = tn.document.getElementById('vgbBmBang');
  kq.moBanCu = [chu(bx).indexOf('Đã lên bản v846') >= 0, chu(bx).indexOf('Bản cũ A.') >= 0, tn.ls.vgb_bm_da_xem || ''];
  // Bản sửa ngầm (không có gì mới): không mở bảng, vẫn ghi đã đọc.
  var r = moi({ appver: '848', S: { stack: [], draft: null, user: 'nv@vd.vn' }, trangChu: 1,
    tin: { den: 848, nhom: '', cac_nhom: TIN.cac_nhom, ban: [{ so: 848, moi: [], viec: {} }] } });
  kq.ngam = [await r.bmSauTai(), !!r.document.getElementById('vgbBmBang'), r.ls.vgb_bm_da_xem];
  // Đang làm dở: chỉ báo bằng nút và bong bóng, không mở bảng đè lên.
  var c2 = moi({ appver: '848', S: { stack: [function () {}, function () {}], draft: null, user: 'nv@vd.vn' } });
  kq.cho = [await c2.bmSauTai(), !!c2.document.getElementById('vgbBmBang'), !!c2.document.getElementById('vgbBanMoiNut')];
  // Mất mạng lúc mở bảng: báo bằng chữ, vẫn có nút Tải lại ngay.
  var m = moi({ appver: '847', loiMang: 1, S: { stack: [function () {}, function () {}], draft: null } });
  m.banMoiXuLy(848); await choLau();
  await m.bmMoBang('moi');
  var bm = m.document.getElementById('vgbBmBang');
  kq.loi = [chu(bm).indexOf('Chưa tải được') >= 0 || chu(bm).indexOf('mất mạng') >= 0, !!bm.querySelector('[data-bmb="tai"]')];

  // Codex #817: tải thẳng từ bong bóng không tính đã đọc, sau tải bảng vẫn hiện.
  var bt = moi({ appver: '847', S: { stack: [function () {}, function () {}], draft: null } });
  bt.banMoiXuLy(848); await choLau();
  bam(bt.document.querySelector('[data-bmbb="tai"]'));
  kq.bbTai = [bt.nav.length, bt.ls.vgb_bm_da_xem || ''];
  // Bảng chưa tải xong nội dung (mất mạng) mà bấm Tải lại ngay, Đóng: không tính đã đọc.
  var mt = moi({ appver: '847', loiMang: 1, S: { stack: [function () {}, function () {}], draft: null } });
  mt.banMoiXuLy(848); await choLau();
  await mt.bmMoBang('moi');
  bam(mt.document.getElementById('vgbBmBang').querySelector('[data-bmb="tai"]'));
  kq.bangTaiChuaVe = [mt.nav.length, mt.ls.vgb_bm_da_xem || ''];
  // Lối vào thường trực: Sổ tay có ô Các bản đã lên mở màn đó.
  var st = { diToi: [] };
  var cst = { h: t.h, go: function (f) { st.diToi.push(f.name); }, scrBmCacBan: function scrBmCacBan() {}, Object: Object };
  vm.createContext(cst);
  require('./loc_gon_that.js')(cst);
  vm.runInContext(fs.readFileSync(path.join(path.dirname(TEP), '50-so-tay.js'), 'utf8'), cst);
  cst.stS.d = { chuong: [{ ma: 'c1', ten: 'Chương giả', muc: [] }] };
  var ds = new dg.ElementGia('div');
  ds.innerHTML = cst.stDsHtml();
  var o = ds.querySelector('[data-stbm]');
  kq.soTay = [!!o, chu(o)];
  cst.stS.tim = 'x';
  kq.soTayKhiTim = cst.stDsHtml().indexOf('data-stbm') >= 0;

  // Codex #817 vòng 3: lỗi mạng ở nhịp sau tải không chặn các nhịp sau.
  var ln = { appver: '848', loiMang: 1, S: { stack: [], draft: null, user: 'nv@vd.vn' }, trangChu: 1 };
  var lm = moi(ln);
  lm.bmSauTaiNhip(); await choLau();
  var sauLoi = [lm.BM_SAU_TAI.xong, !!lm.document.getElementById('vgbBmBb')];
  ln.loiMang = 0;
  lm.bmSauTaiNhip(); await choLau();
  kq.thuLaiSauLoi = sauLoi.concat([lm.BM_SAU_TAI.xong, !!lm.document.getElementById('vgbBmBb')]);

  // Lọc màn Các bản đã lên.
  var ds = [
    { so: 848, ngay: '2026-11-19 22:10', moi: [{ chu: 'Gọi món tại bàn cuộn' }], viec: { 'Bếp / Kho': [{ chu: 'x' }] } },
    { so: 846, ngay: '2026-11-01 10:00', moi: [{ chu: 'Báo cáo BC19' }], viec: {} },
    { so: 840, ngay: '', moi: [{ chu: 'Khác' }], viec: { 'Marketing': [{ chu: 'y' }] } }
  ];
  var nay = new Date(2026, 10, 20, 9, 30).getTime();
  function so(x) { return x.map(function (q) { return q.so; }); }
  kq.loc = {
    tatCa: so(t.bmLocBan(ds, 'tat_ca', '', '', '', nay)),
    coViec: so(t.bmLocBan(ds, 'co_viec', '', '', '', nay)),
    coViecBep: so(t.bmLocBan(ds, 'co_viec', 'Bếp / Kho', '', '', nay)),
    bayNgay: so(t.bmLocBan(ds, 'tat_ca', '', '', '7', nay)),
    baMuoi: so(t.bmLocBan(ds, 'tat_ca', '', '', '30', nay)),
    tim: so(t.bmLocBan(ds, 'tat_ca', '', 'bc19', '', nay)),
    timSo: so(t.bmLocBan(ds, 'tat_ca', '', 'v840', '', nay))
  };
  kq.ngay = [t.bmNgay('2026-12-16 22:35'), t.bmNgay(''), t.bmNgay('x')];
  var gg = t.bmGop({ nhom: '', cac_nhom: ['Bếp / Kho'], ban: [
    { so: 848, moi: [{ chu: 'M1' }], viec: { 'Bếp / Kho': [{ chu: 'V1' }] } },
    { so: 847, moi: [{ chu: 'M2' }], viec: { 'Bếp / Kho': [{ chu: 'V2' }], 'Marketing': [{ chu: 'V3' }] } }] });
  kq.gop = [gg.moi.length, gg.viec['Bếp / Kho'].length, gg.cacNhom, gg.so, t.bmCauBb(gg, 848).dong];
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
