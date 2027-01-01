/* v965, v975 (Codex #951): bảng xem đơn của sổ đơn ERP và thẻ Tạo đơn mở ngoài chat, chạy mã THẬT của
 * 01 (khung app), 63 (Quản lý đơn hàng đặt trước) và 97 (thẻ Tạo đơn) trên DOM giả. Kiểm: lên đơn không
 * qua hội thoại, sửa đơn web giữ quà tặng, đơn khoá không hiện thẻ trống, Đã báo bếp, ghi đã trả, huỷ. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), domGia = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
function sao(x) { return JSON.parse(JSON.stringify(x)); }
async function nghi() { for (var i = 0; i < 6; i++) await new Promise(function (r) { setImmediate(r); }); }

function don(ma, them) {
  return Object.assign({ ma: ma, tt: 1, tt_ten: 'Đã xác nhận', khoa: '', phien_ban: 'PB1', nguon: 'Sales lên đơn', huy_ly_do: '', len_luc: '2027-01-02 09:12',
    p: { ten: 'Khách ' + ma, sdt: '0900000001', nhan_rieng: 0, ten_nhan: '', sdt_nhan: '', tu_lay: 0, cua_hang: 'TCV', dia_chi: '1 Đường Giả', ngay: '2027-01-03', khung_gio: '9h - 11h',
      mon: [{ dong: 'a', ma: 'M1', ten: 'Bánh Giả', sl: 2, gia: 100000, giam: 0, anh: '', qua: 0 }], phi_giao: 0, giam: 0, loi_chuc: '', ghi_chu: '', the: [], hd: 0, mst: '', ten_cty: '', dia_chi_cty: '', email_hd: '' },
    tien: { hang: 200000, giam: 0, phi: 0, tong: 200000, da_tra: 0, con: 200000 }, tra: [{ k: 'tien_mat', ten: 'Tiền mặt', so: 0 }], tu_ngan_hang: 0,
    erp: { tt: 'cho_giao', so: '', erp_loi: '', ycsx: '', ycsx_phieu: [] } }, them);
}
/* Một lần mở app. may: máy chủ giả. */
function appMoi(may) {
  var tl = domGia.taiLieuGia(), nghe = {}, hen = [], so = 0, gio = 1790000000000, tin = [];
  if (!tl.head) tl.head = tl.createElement('head');
  tl.addEventListener = function (l, f) { (nghe[l] = nghe[l] || []).push(f); };
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var g = { console: console, document: tl, frappe: { session: { user: 'sales@mau.vn' } }, localStorage: { getItem: function () { return null; }, setItem: function () {}, removeItem: function () {} },
    Date: (function () { function D(x) { return x === undefined ? new Date(gio) : new Date(x); } D.now = function () { return gio; }; D.UTC = Date.UTC; return D; })(),
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace: function () {} },
    history: { pushState: function () {}, replaceState: function () {}, back: function () {} }, requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f, ms) { hen.push({ id: ++so, f: f, luc: gio + (ms || 0) }); return so; }, clearTimeout: function (id) { hen = hen.filter(function (x) { return x.id !== id; }); },
    setInterval: function () { return 0; }, clearInterval: function () {}, __tin: tin, __may: may };
  g.window = g; g.addEventListener = function () {};
  vm.createContext(g);
  vm.runInContext(['var root = document.getElementById("vgb");', 'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast(s) { __tin.push(String(s)); }', 'function busy() {}', 'function dSkin() {}', 'function vgbCss() {}', 'function money(x) { return String(x); }', 'function anhMon() { return ""; }',
    'function errMsg(e) { return String((e && e.message) || e); }', 'function addDays(d) { return d; }', 'function confirmSheet(t, c) { __may.hoi.push(c); return Promise.resolve(true); }',
    'function api(m, a) { __may.goi.push([m, a || {}]); return __may.api(m, a || {}); }',
    'function tinBat() { return false; }', 'function vgbGomNhom() {}', 'function isSales() { return true; }', 'function scrHome() { frame("Nhà", "<div></div>"); }'].join('\n'), g);
  ['01-khung-app.js', '15-khuon-danh-sach.js', '12-van-don.js', '63-don-dat-truoc.js', '97-hop-thu.js'].forEach(function (t) { vm.runInContext(doc(t), g); });
  vm.runInContext('scrSoDonDatTruoc = async function () { __may.ds = (__may.ds || 0) + 1; frame("Quản lý đơn hàng đặt trước", "<div>ds</div>"); };', g);
  async function phat(loai, o) { var ev = domGia.suKien(loai, {}, o); (nghe[loai] || []).forEach(function (f) { f(ev); }); if (o['on' + loai]) o['on' + loai](ev); o.dispatchEvent(ev); await nghi(); }
  var app = { g: g, tl: tl, tin: tin, q: function (s) { return tl.querySelector(s); }, chu: function () { return tl.body.textContent; },
    go: async function (k, chu) { var o = tl.querySelector('[data-o="' + k + '"]'); o.value = chu; if (o.oninput) o.oninput(); await nghi(); },
    bam: async function (s) { var o = tl.querySelector(s); if (!o) throw new Error('không thấy ' + s); if (o.onclick) { await o.onclick.call(o, domGia.suKien('click', {}, o)); await nghi(); } else await phat('click', o); },
    tua: async function (ms) { gio += ms || 2000; var toi = hen.filter(function (x) { return x.luc <= gio; }); hen = hen.filter(function (x) { return x.luc > gio; }); toi.forEach(function (x) { x.f(); }); await nghi(); },
    ds: async function () { tl.querySelectorAll('.sh').forEach(function (x) { x.remove(); }); await g.reset(g.scrSoDonDatTruoc); await nghi(); },
    mo: async function (ma, r) { await app.ds(); await g.sddXem(Object.assign({ khoa: ma, don_erp: ma, man: 'VD', mo: 'VD-1' }, r), { hom_nay: '2027-01-02', cac_diem: [{ ma: 'TCV', ten: '9TCV' }] }); await nghi(); } };
  return app;
}
function the(them) {
  return Object.assign({ ma: '', trang_thai: 'Nháp', p: { ten: '', sdt: '', nguoi_nhan_la_nguoi_dat: 1, tai_quay: 0, mon: [], thanh_toan: 'chuyen_khoan', sales: 'sales@mau.vn', the: [] }, tong: { tong: 0 }, da_len: [],
    ht: { kenh: '', ten_kenh: '', khach: '', ten_kenh_khach: '', anh: '', nguon: 'Sales lên đơn' }, so_dia_chi: [], cua_hang: [{ ma: 'TCV', ten: '9TCV', nhan: 'Nhận tại 9TCV', ngan: '9TCV', dia_chi: '9 Đường Giả' }],
    khung_gio: ['9h - 11h'], thanh_toan: [{ ma: 'chuyen_khoan', ten: 'Chuyển khoản', dung: 1, giai_thich: '' }, { ma: 'tien_mat', ten: 'Tiền mặt', dung: 1, giai_thich: '' }], sales: [{ ma: 'sales@mau.vn', ten: 'Sales Mẫu' }],
    diem_club: 0, erp: 0, ai: 0, phien_ban: '', tu_dien: {} }, them);
}
function mayChu(kho) {
  var may = { goi: [], hoi: [], don: kho || {} }, D = 'vagabond.hop_thu_don.', X = 'vagabond.sua_don.', E = 'vagabond.don_erp.';
  may.api = async function (m, a) {
    if (m === E + 'mo') return { don: sao(may.don[a.ma]), duoc_ghi: may.chi_xem ? 0 : 1 };
    if (m === E + 'doi_trang_thai') { may.don[a.ma].tt = a.tt; if (a.tt === 6) may.don[a.ma].khoa = 'Đơn đã huỷ.'; return sao(may.don[a.ma]); }
    if (m === 'vagabond.huy_don.xem') return { ma: a.ma, ten: 'Khách Giả', khoa: '', ly_do_ds: [{ k: 'Khach doi y', ten: 'Khách đổi ý' }, { k: 'Khac', ten: 'Khác' }], ly_do: '', can_cu: '', trung: [], viec: [], da_nhan: 0, khac: '', tong_tra: 0, tin: null };
    if (m === 'vagabond.huy_don.huy') { may.don[a.ma].tt = 6; may.don[a.ma].khoa = 'Đơn đã huỷ.'; return { ok: 1, ma: a.ma, loi_nhan: 'Đã huỷ.', tin: null, hoan: 0 }; }
    if (m === E + 'ghi_da_tra') return sao(may.don[a.ma]);
    if (m === E + 'lay_qr') return { link: 'https://x/tt/1', so_tien: 5, noi_dung: a.ma, anh: '' };
    if (m === 'vagabond.don_ve_erp.da_bao_bep') { Object.keys(may.don).forEach(function (k) { if (may.don[k].erp.so === a.so) may.don[k].erp.ycsx = 'du'; }); return {}; }
    if (m === D + 'mo_tao_don') return sao(may.nhap || the());
    if (m === D + 'luu_nhap') { if (may.cham) await new Promise(function (r) { may.tha = r; }); may.nhap = the({ ma: 'NHAP-1', p: JSON.parse(a.du_lieu) }); return { ok: 1, ma: 'NHAP-1', phien_ban: 'P1', thieu: [], o_thieu: [], khach: may.khach || '' }; }
    if (m === D + 'xem_tong') return { tong: { tong: 1 }, loi: [], thieu: [], o_thieu: [] };
    if (m === D + 'len_don' && a.soat && may.nhac) return { ok: 0, nhac: may.nhac };
    if (m === D + 'len_don') { may.nhap = null; return { ok: 1, ma_don: 'VGB2701E0009', loi_nhan: 'Đã lên đơn VGB2701E0009.' }; }
    if (m === X + 'mo_sua_don') { if (may.khoa) throw new Error('Đơn đang giao.'); return sao(may.the_sua); }
    if (m === X + 'xem_sua') return { thay_doi: ['Bánh Giả: 2 thành 3'], tong_cu: 1, tong_moi: 2, da_tra: 0, cau: 'Khách còn phải trả 2.', loi: [] };
    if (m === X + 'cap_nhat_don') return { ok: 1, ma_don: a.ma, loi_nhan: 'Đã cập nhật đơn.', gui_qr: may.gui_qr ? 1 : 0 };
    return {};
  };
  may.da = function (duoi) { return may.goi.filter(function (x) { return x[0].slice(-duoi.length) === duoi; }).map(function (x) { return x[1]; }); };
  return may;
}
var SUA = { ma: 'VGBW', ma_don: 'VGBW', nguon: 'ERP', trong_erp: 1, don_goc: 1, tong_cu: 300000, da_tra: 100000, phien_ban: 'PB1', giu_giam: 0 };
var P_WEB = { ten: 'Khách Web', sdt: '0900000001', nguoi_nhan_la_nguoi_dat: 1, tai_quay: 0, cua_hang: 'TCV', dia_chi: '1 Đường Giả', ngay: '2027-01-03', khung_gio: '9h - 11h', ghi_chu: 'Dòng một\nDòng hai',
  mon: [{ dong: 'a', ma: 'M1', ten: 'Bánh Giả', sl: 1, gia: 0, giam: 0, qua: 1, anh: '' }, { dong: 'b', ma: 'M1', ten: 'Bánh Giả', sl: 2, gia: 100000, giam: 20000, qua: 0, anh: '' }], thanh_toan: '', sales: '', the: [] };

var CA = {
  'v1128 khoản máy nối không có mã đơn: hiện số tiền, giờ; bấm Gỡ thì hỏi lại, đồng ý mới gỡ đúng khoản; đơn đã khoá vẫn gỡ được, người chỉ xem thì không có nút': async function () {
    var may = mayChu({ VGB1: don('VGB1', { khoa: 'Đã giao.', noi: [{ gd: 'GD-1', tien: 200000, luc: '14:40 27/12' }] }) }), a = appMoi(may), api = may.api;
    may.api = async function (m, x) { if (m === 'vagabond.noi_tien_don.go') { may.don[x.ma].noi = []; return Object.assign(sao(may.don[x.ma]), { loi_nhan: 'Đã gỡ.' }); } return api(m, x); };
    await a.mo('VGB1');
    bang('dòng tiền', [a.chu().indexOf('Máy đã nhận 200000 đ') >= 0, a.chu().indexOf('14:40 27/12') >= 0], [true, true]);
    var goc = a.g.confirmSheet; a.g.confirmSheet = async function () { return false; };
    await a.bam('[data-dde-go]'); bang('chưa đồng ý thì chưa gỡ', may.da('noi_tien_don.go'), []);
    a.g.confirmSheet = goc; await a.bam('[data-dde-go]');
    bang('gỡ đúng khoản', may.da('noi_tien_don.go'), [{ ma: 'VGB1', gd: 'GD-1' }]); bang('hết dòng', !!a.q('[data-dde-noi]'), false);
    may.chi_xem = 1; may.don.VGB1.noi = [{ gd: 'GD-1', tien: 1, luc: 'x' }]; await a.mo('VGB1');
    bang('chỉ xem', [!!a.q('[data-dde-noi]'), !!a.q('[data-dde-go]')], [true, false]);
  },
  'v1357 lịch sử thanh toán: từng khoản có ngày giờ, cách trả; từ hai khoản thì thu gọn; chưa rõ ngày thì ghi rõ': async function () {
    var may = mayChu({ VGB1: don('VGB1', { noi: [{ gd: 'GD-1', tien: 200000, luc: '14:40 27/12' }], lan_tra: [{ cach: 'Chuyển khoản', tien: 200000, luc: '2026-12-27 14:40', gd: 'GD-1' },
      { cach: 'Tiền mặt', tien: 50000, luc: '2027-01-02 09:05', tay: 1 }, { cach: 'Khoản khác', tien: 7000, luc: '' }] }) }), a = appMoi(may);
    await a.mo('VGB1');
    var c = a.q('[data-dde-lan]').textContent;
    bang('nhiều khoản thì thu về một dòng đếm số', [a.q('[data-dde-lan]').tagName.toLowerCase(), a.q('[data-dde-lan]').getAttribute('open'), /3 khoản/.test(a.q('[data-dde-lan]').querySelector('summary').textContent)], ['details', null, true]);
    bang('dòng', ['02/01/2027 09:05', 'Tiền mặt, Sales ghi', '50000', 'Chưa rõ ngày', '200000'].map(function (x) { return c.indexOf(x) >= 0; }), [true, true, true, true, true]);
    may.don.VGB1.lan_tra = may.don.VGB1.lan_tra.slice(0, 1); await a.mo('VGB1'); bang('chỉ có khoản máy tự nối thì không lặp', !!a.q('[data-dde-lan]'), false);
    may.don.VGB1.noi = []; await a.mo('VGB1'); bang('một khoản thì hiện thẳng', a.q('[data-dde-lan]').tagName.toLowerCase(), 'div');
    may.don.VGB1.lan_tra = []; may.don.VGB1.noi = []; await a.mo('VGB1'); bang('chưa trả thì không có khối', !!a.q('[data-dde-lan]'), false);
  },
  'v1373 lịch sử phân công trong đơn: thu gọn một dòng đếm số, mở ra có giờ, việc, người bấm hay Hệ thống; đơn chưa có vận đơn thì không có khối': async function () {
    var may = mayChu({ VGB1: don('VGB1', { lan_gan: [{ luc: '2027-01-02 08:00', cau: 'Lập vận đơn, khách hẹn tự lấy', ai: '' }, { luc: '2027-01-02 09:34', cau: 'Khách lấy tại <Quầy>', ai: 'Nhân viên A' }] }) }), a = appMoi(may);
    await a.mo('VGB1');
    var o = a.q('[data-vdlangan]'), c = o.textContent;
    bang('thu gọn', [o.tagName.toLowerCase(), o.getAttribute('open'), /1 lần/.test(o.querySelector('summary').textContent)], ['details', null, true]);
    bang('dòng', ['08:00 02/01', 'Hệ thống', '09:34 02/01', 'Khách lấy tại &lt;Quầy', 'Nhân viên A'].map(function (x) { return c.indexOf(x) >= 0; }), [true, true, true, true, true]);
    may.don.VGB1.lan_gan.pop(); await a.mo('VGB1'); bang('mới lập', /Chưa phân công/.test(a.q('[data-vdlangan]').querySelector('summary').textContent), true);
    may.don.VGB1.lan_gan = []; await a.mo('VGB1'); bang('không vận đơn', !!a.q('[data-vdlangan]'), false);
  },
  'lên đơn ngoài chat: nháp tự lưu không kèm hội thoại, gõ số điện thoại thì nhận ra khách cũ, tạo xong hiện mã QR': async function () {
    var may = mayChu(), a = appMoi(may); may.khach = 'KH-1';
    await a.ds(); a.g.go(function () { return a.g.scrTaoDonNgoai(''); }); await nghi();
    bang('chưa có hồ sơ', a.chu().indexOf('Khách mới') >= 0, true);
    await a.go('ten', 'Khách Gọi'); await a.go('sdt', '0900000001'); await a.tua();
    var l = may.da('luu_nhap'); bang('nháp', [l.length, l[0].ht, JSON.parse(l[0].du_lieu).ten], [1, '', 'Khách Gọi']);
    bang('khách cũ, còn chữ', [a.chu().indexOf('Khách cũ') >= 0, a.q('[data-o="ten"]').value], [true, 'Khách Gọi']);
    await a.bam('[data-lendon]'); bang('lên đơn', may.da('len_don'), [{ ma: 'NHAP-1', soat: 1, tam: 0 }]); bang('không có gì để nhắc thì không hỏi', may.hoi.length, 0);
    bang('mã QR', [may.da('lay_qr').map(function (x) { return x.ma; }), !!a.q('#ddeCp')], [['VGB2701E0009'], true]);
    bang('không gửi vào chat', may.da('gui_qr').length, 0);
  },
  'có đơn trùng: đọc lại rồi mới tạo; bấm Thôi thì chưa tạo gì, thẻ còn nguyên': async function () {
    var may = mayChu(), a = appMoi(may); may.nhac = ['Số 0900000001 đã có đơn nhận cùng ngày: VGB1.'];
    await a.ds(); a.g.go(function () { return a.g.scrTaoDonNgoai(''); }); await nghi(); await a.go('ten', 'Khách Gọi'); await a.tua();
    var goc = a.g.confirmSheet, dap = false; a.g.confirmSheet = async function (t, m, o) { may.hoi.push([t, m, o]); return dap; };
    await a.bam('[data-lendon]');
    bang('Thôi', [may.da('len_don').length, may.hoi.length, may.hoi[0][1].indexOf('VGB1') >= 0, a.q('[data-o="ten"]').value, a.q('[data-lendon]').disabled], [1, 1, true, 'Khách Gọi', false]);
    dap = true; await a.bam('[data-lendon]');
    bang('Vẫn tạo đơn', [may.da('len_don').slice(1), may.da('lay_qr').length], [[{ ma: 'NHAP-1', soat: 1, tam: 0 }, { ma: 'NHAP-1', tam: 0 }], 1]); a.g.confirmSheet = goc;
  },
  'rời thẻ trước lúc tự lưu thì lưu ngay, mở lại còn đủ': async function () {
    var may = mayChu(), a = appMoi(may);
    await a.ds(); a.g.go(function () { return a.g.scrTaoDonNgoai(''); }); await nghi(); await a.go('ten', 'Khách Dở');
    a.g.go(function () { return a.g.scrTaoDonNgoai(''); }); await nghi();
    bang('lưu ngay', [may.da('luu_nhap').length, a.q('[data-o="ten"]').value], [1, 'Khách Dở']);
  },
  'nháp đang gửi dở mà mở lại thẻ: chờ lưu xong mới đọc, không thấy bản cũ': async function () {
    var may = mayChu(), a = appMoi(may);
    await a.ds(); a.g.go(function () { return a.g.scrTaoDonNgoai(''); }); await nghi(); await a.go('ten', 'Khách Dở');
    may.cham = 1; await a.tua(); a.g.go(function () { return a.g.scrTaoDonNgoai(''); }); await nghi();
    bang('chưa đọc khi đang lưu', may.da('mo_tao_don').length, 1);
    may.cham = 0; may.tha(); await nghi(); bang('đọc bản mới', a.q('[data-o="ten"]').value, 'Khách Dở');
  },
  'sửa đơn web: món quà ghi rõ, ghi chú giữ xuống dòng, không hiện cách trả, Sales chốt; thêm món cùng mã không tăng dòng quà; cập nhật xong về danh sách': async function () {
    var may = mayChu({ VGBW: don('VGBW') }), a = appMoi(may); may.the_sua = the({ p: P_WEB, sua: SUA });
    await a.mo('VGBW'); await a.bam('#ddeSua');
    bang('mở đúng đơn', may.da('mo_sua_don'), [{ ma: 'VGBW' }]);
    var c = a.chu(); bang('nội dung', ['Quà tặng', 'đã giảm 20000', 'Khách đã trả 100000', 'Đơn trong ERP'].map(function (x) { return c.indexOf(x) >= 0; }), [true, true, true, true]);
    bang('ẩn', [!!a.q('[data-tt]'), !!a.q('[data-chonsales]'), !!a.q('[data-the]')], [false, false, false]);
    bang('ghi chú', [a.q('[data-o="ghi_chu"]').tagName, a.q('[data-o="loi_chuc"]').tagName], ['TEXTAREA', 'INPUT']);
    a.g.htkSheetTim = function (x) { a.tim = x; }; await a.bam('[data-themmon]'); a.tim.chon({ ma: 'M1', ten: 'Bánh Giả', gia: 100000 }); await a.tua();
    var n = may.ds; await a.bam('[data-capnhat]'); var g = may.da('cap_nhat_don')[0];
    bang('gửi', [g.ma, g.phien_ban, JSON.parse(g.du_lieu).mon.map(function (m) { return [m.dong, m.sl]; })], ['VGBW', 'PB1', [['a', 1], ['b', 3]]]);
    bang('đọc rồi mới ghi; về danh sách; không lưu nháp', [may.hoi.length, may.ds > n, may.da('luu_nhap').length], [1, true, 0]);
  },
  'v1018 dĩa, nĩa tặng: có bánh mới hiện; một chạm đổi cả hai món, đổi số không nhân đôi dòng, Không thì bỏ; giữ dòng cũ khi sửa đơn': async function () {
    var may = mayChu(), a = appMoi(may), DN = [{ ma: 'D', ten: 'Dĩa Giả', gia: 0, anh: '' }, { ma: 'N', ten: 'Nĩa Giả', gia: 0, anh: '' }];
    may.nhap = the({ dia_nia: DN });
    await a.ds(); a.g.go(function () { return a.g.scrTaoDonNgoai(''); }); await nghi();
    bang('chưa có bánh thì chưa hỏi', !!a.q('[data-diania]'), false);
    a.g.htkSheetTim = function (x) { a.tim = x; }; await a.bam('[data-themmon]');
    bang('món 0 đồng ghi rõ', a.tim.dong(DN[0]).indexOf('Không tính tiền') >= 0, true);
    a.tim.chon({ ma: 'M1', ten: 'Bánh Giả', gia: 100000 }); await nghi();
    var mon = async function () { await a.tua(); var l = may.da('luu_nhap'); return JSON.parse(l[l.length - 1].du_lieu).mon.map(function (m) { return [m.ma, m.sl]; }); };
    may.api = (function (cu) { return async function (m, x) { var r = await cu(m, x); if (may.nhap) may.nhap.dia_nia = DN; return r; }; })(may.api);
    await a.bam('[data-diania="10"]'); bang('mười bộ', await mon(), [['M1', 1], ['D', 10], ['N', 10]]);
    bang('chip đang chọn', a.q('[data-diania="10"]').className.indexOf('on') >= 0, true);
    await a.bam('[data-diania="4"]'); bang('đổi sang bốn', await mon(), [['M1', 1], ['D', 4], ['N', 4]]);
    await a.bam('[data-diania="0"]'); bang('không', await mon(), [['M1', 1]]);
    bang('giữ dòng cũ', sao(a.g.htkDatDiaNia(DN, [{ dong: 'x', ma: 'D', sl: 2 }], 6)).map(function (m) { return [m.dong || '', m.ma, m.sl]; }), [['x', 'D', 6], ['', 'N', 6]]);
  },
  'v1161 quà tặng kèm đơn: máy chủ báo được tặng gì thì hiện món 0 đ, nháp không kèm dòng này; hết điều kiện thì mất dòng; lỡ thêm món tính tiền thì có nút bỏ đúng dòng đó': async function () {
    var may = mayChu(), a = appMoi(may);
    may.nhap = the();
    /* Máy chủ giả: có HOP thì tặng, như chương trình ở màn Khuyến mãi. */
    may.api = (function (cu) { return async function (m, x) {
      var r = await cu(m, x);
      if (/xem_tong$/.test(m)) r.qua_tang = JSON.parse(x.du_lieu).mon.some(function (y) { return y.ma === 'HOP'; }) ? [{ ma: 'KHAN', ten: 'Khăn Kho Giả', anh: '', sl: 1, con: 1130, da_giu: 0 }] : [];
      if (/xem_tong$/.test(m) && may.doi) { r.qua_doi = may.doi; may.doi = null; }
      return r;
    }; })(may.api);
    await a.ds(); a.g.go(function () { return a.g.scrTaoDonNgoai(''); }); await nghi();
    var them = async function (m) { a.g.htkSheetTim = function (x) { a.tim = x; }; await a.bam('[data-themmon]'); a.tim.chon(m); await a.tua(); };
    var mon = async function () { var l = may.da('luu_nhap'); return JSON.parse(l[l.length - 1].du_lieu).mon.map(function (m) { return [m.ma, m.sl]; }); };
    await them({ ma: 'M1', ten: 'Bánh Giả', gia: 100000 }); bang('món khác không có quà', !!a.q('[data-quatang]'), false);
    await them({ ma: 'HOP', ten: 'Hộp Giả', gia: 500000 });
    bang('dòng quà', ['Khăn Kho Giả', 'Quà tặng, 0 đ', 'Máy tự thêm khi lên đơn', 'Còn ' + a.g.money(1130) + ' lượt'].map(function (x) { return a.chu().indexOf(x) >= 0; }), [true, true, true, true]);
    bang('không thêm dòng món, không có nút bỏ', [await mon(), !!a.q('[data-boqua]')], [[['M1', 1], ['HOP', 1]], false]);
    await them({ ma: 'KHAN', ten: 'Khăn Kho Giả', gia: 60000 });
    bang('nhắc đang tính tiền', a.chu().indexOf('Đơn đang tính tiền Khăn Kho Giả') >= 0, true);
    await a.bam('[data-boqua]'); await a.tua(); bang('bỏ đúng dòng khăn', [await mon(), !!a.q('[data-boqua]'), !!a.q('[data-quatang]')], [[['M1', 1], ['HOP', 1]], false, true]);
    await a.bam('[data-bot="1"]'); await a.tua(); bang('bỏ hộp thì mất dòng quà', [await mon(), !!a.q('[data-quatang]')], [[['M1', 1]], false]);
    await them({ ma: 'HOP', ten: 'Hộp Giả', gia: 500000 });
    may.doi = [{ ma: 'KHAN', ten: 'Khăn Kho Giả', sl: 1 }];
    await them({ ma: 'KHAN', ten: 'Khăn Kho Giả', gia: 60000 }); await a.tua();
    bang('lỡ thêm tay thì máy đổi thành quà, chỉ còn dòng 0 đ', [await mon(), !!a.q('[data-boqua]'), !!a.q('[data-quatang]')], [[['M1', 1], ['HOP', 1]], false, true]);
    await them({ ma: 'KHAN', ten: 'Khăn Kho Giả', gia: 60000 }); bang('thêm lần nữa là khách mua thêm', await mon(), [['M1', 1], ['HOP', 1], ['KHAN', 1]]);
    var D = a.g.htkDoiMonQua, pp = { mon: [{ ma: 'KHAN', sl: 3 }, { ma: 'HOP', sl: 1 }] };
    bang('bớt đúng số được tặng, chỉ một lần', [D(pp, [{ ma: 'KHAN', ten: 'K', sl: 1 }]), D(pp, [{ ma: 'KHAN', ten: 'K', sl: 1 }]), D(pp, undefined), pp], [1, 0, 0, { mon: [{ ma: 'KHAN', sl: 2 }, { ma: 'HOP', sl: 1 }], qua_da: ['KHAN'], qua_tay: [{ ma: 'KHAN', sl: 1 }] }]);
    var GIA = [{ ma: 'KHAN', ten: 'K', gia: 60000 }], L = [{ ma: 'KHAN', sl: 1 }];
    bang('hết lượt: khăn trở lại tính tiền, trả lời trùng không cộng thêm', [D(pp, [], L, GIA), D(pp, [], L, GIA), pp], [1, 0, { mon: [{ ma: 'KHAN', sl: 3 }, { ma: 'HOP', sl: 1 }], qua_da: [], qua_tay: [] }]);
    pp = { mon: [], qua_da: ['KHAN'], qua_tay: [{ ma: 'KHAN', sl: 1 }] }; D(pp, [], L, GIA);
    bang('đã hết dòng thì thêm lại dòng có tên, giá', pp.mon, [{ ma: 'KHAN', ten: 'K', gia: 60000, sl: 1 }]);
    bang('mua 2 tặng 1 cùng món thì không nhắc bỏ món khách mua', a.g.htkQuaTangHtml([{ ma: 'HOP', ten: 'H', sl: 1, mua: 1 }], [{ ma: 'HOP', ten: 'H', sl: 2, gia: 5 }]).indexOf('data-boqua'), -1);
    var H = a.g.htkQuaTangHtml, qua = { ma: 'KHAN', ten: 'Khăn', sl: 1, qua: 1, qua_may: 1, gia: 60000 };
    bang('đơn đang sửa: chưa có trả lời thì hiện món trong đơn, không nhắc bỏ ra', [H(undefined, [qua]).indexOf('Đơn này đã được tặng.') >= 0, H(undefined, [qua]).indexOf('data-boqua')], [true, -1]);
    bang('không giới hạn lượt thì không ghi số còn', H([{ ma: 'KHAN', ten: 'K', sl: 1, con: null }], []).indexOf('Còn'), -1);
    bang('máy chủ báo không còn quà', H([], [qua]), '');
  },
  'đơn vừa khoá: chỉ báo lý do, không hiện thẻ trống để lên nhầm đơn mới': async function () {
    var may = mayChu(), a = appMoi(may); may.khoa = 1;
    await a.ds(); a.g.go(function () { return a.g.scrTaoDonNgoai('VGBW'); }); await nghi();
    bang('chỉ có câu báo', [a.chu().indexOf('Đơn đang giao.') >= 0, !!a.q('[data-o]'), !!a.q('[data-lendon]'), may.da('mo_tao_don').length], [true, false, false, 0]);
  },
  'bảng xem đơn: khối yêu cầu sản xuất, Đã báo bếp có cả ở đơn huỷ; người chỉ xem không có nút sửa': async function () {
    var e = { tt: 'cho_giao', so: 'SO-GIA-1', erp_loi: '', ycsx: 'doi', ycsx_phieu: ['MR-GIA-1'] };
    var may = mayChu({ A: don('A', { erp: e }), H: don('H', { tt: 6, khoa: 'Đơn đã huỷ.', huy_ly_do: 'Khách đổi ý', erp: Object.assign({}, e, { tt: 'da_huy', so: 'SO-GIA-2' }) }), L: don('L', { erp: { tt: 'cho_giao', so: '', erp_loi: 'Món chưa có mã', ycsx: '', ycsx_phieu: [] } }) });
    var a = appMoi(may); await a.mo('A');
    bang('thấy số đơn, phiếu', ['SO-GIA-1', 'MR-GIA-1', 'Đổi sau YCSX'].map(function (x) { return a.chu().indexOf(x) >= 0; }), [true, true, true]);
    await a.bam('[data-sddbao]'); bang('đã báo', may.da('da_bao_bep'), [{ so: 'SO-GIA-1' }]);
    await a.mo('H'); bang('đơn huỷ', [!!a.q('[data-sddbao]'), a.chu().indexOf('Huỷ sau YCSX') >= 0, a.chu().indexOf('Khách đổi ý') >= 0, !!a.q('#ddeSua'), !!a.q('#ddeHuy')], [true, true, true, false, false]);
    await a.mo('L'); bang('chưa vào ERP', a.chu().indexOf('Món chưa có mã') >= 0, true);
    may.chi_xem = 1; await a.mo('L'); bang('chỉ xem', [!!a.q('#ddeSua'), !!a.q('#ddeTra'), !!a.q('#ddeQr')], [false, false, false]);
  },
  'ghi nhầm đủ tiền vẫn mở lại sửa được, mở đúng cách đã ghi; hết số còn thu chỉ ẩn mã QR; đơn khoá thì ẩn cả hai': async function () {
    var tra = [{ k: 'tien_mat', ten: 'Tiền mặt', so: 0 }, { k: 'the', ten: 'Quẹt thẻ', so: 200000 }], t = { hang: 200000, giam: 0, phi: 0, tong: 200000, da_tra: 200000, con: 0 };
    var may = mayChu({ A: don('A', { tra: tra, tien: t }), B: don('B'), K: don('K', { tra: tra, tien: t, khoa: 'Đơn đang giao.' }), O: don('O', { tien: Object.assign({}, t, { tong: 0, da_tra: 0 }) }) });
    var a = appMoi(may);
    async function nut(ma) { await a.mo(ma); return [!!a.q('#ddeQr'), !!a.q('#ddeTra')]; }
    bang('còn thu', await nut('B'), [true, true]); bang('đơn khoá', await nut('K'), [false, false]); bang('đơn 0 đồng', await nut('O'), [false, false]);
    bang('đã đủ', await nut('A'), [false, true]);
    await a.bam('#ddeTra'); var o = a.q('[data-sddo="so"]'); bang('số đang ghi', String(o.value).replace(/\D/g, ''), '200000');
    o.value = '100000'; await a.bam('#ddeTraOk');
    bang('gửi', may.da('ghi_da_tra').map(function (x) { return [x.ma, x.cach, x.so]; }), [['A', 'the', 100000]]);
  },
  'v1162 đơn đang giao: còn mã QR và Ghi đã trả, không sửa, không huỷ; đã giao thì ẩn; người chỉ xem không có nút': async function () {
    var may = mayChu({ D: don('D', { tt: 2, khoa: 'Đơn đang giao.', khoa_tra: '' }), X: don('X', { tt: 3, khoa: 'Đơn đã giao.', khoa_tra: 'Đơn đã giao.' }) }), a = appMoi(may);
    async function nut(ma) { await a.mo(ma); return ['#ddeQr', '#ddeTra', '#ddeSua', '#ddeHuy'].map(function (x) { return !!a.q(x); }); }
    bang('đang giao', await nut('D'), [true, true, false, false]); bang('đã giao', await nut('X'), [false, false, false, false]);
    await a.mo('D'); await a.bam('#ddeTra'); a.q('[data-sddo="so"]').value = '50000'; await a.bam('#ddeTraOk');
    bang('gửi', may.da('ghi_da_tra').map(function (x) { return [x.ma, x.so]; }), [['D', 50000]]);
    may.chi_xem = 1; bang('chỉ xem', await nut('D'), [false, false, false, false]);
  },
  'v1382 Kế toán mở đơn cần soát tiền: chỉ có nút Ghi đã trả, chỉ ghi được chuyển khoản; đơn khác thì không có nút': async function () {
    var tra = [{ k: 'tien_mat', ten: 'Tiền mặt', so: 0 }, { k: 'chuyen_khoan', ten: 'Chuyển khoản', so: 150000 }];
    var may = mayChu({ S: don('S', { khoa: '', khoa_tra: '', cho_soat: 1, duoc_soat: 1, tra: tra, tu_ngan_hang: 150000 }), T: don('T', { khoa: '', khoa_tra: '' }) }), a = appMoi(may);
    may.chi_xem = 1;
    async function nut(ma) { await a.mo(ma); return ['#ddeQr', '#ddeTra', '#ddeSua', '#ddeHuy'].map(function (x) { return !!a.q(x); }); }
    bang('đơn khác', await nut('T'), [false, false, false, false]); bang('đơn cần soát', await nut('S'), [false, true, false, false]);
    await a.bam('#ddeTra');
    bang('chỉ chuyển khoản', [!!a.q('[data-ddecach="chuyen_khoan"]'), !!a.q('[data-ddecach="tien_mat"]'), a.chu().indexOf('Vẫn là tiền cọc thì giữ nguyên số') >= 0], [true, false, true]);
    await a.bam('#ddeTraOk');
    bang('gửi', may.da('ghi_da_tra').map(function (x) { return [x.ma, x.cach, x.so]; }), [['S', 'chuyen_khoan', 150000]]);
  },
  'v1310 đổi cách trả ngay ở bảng xem đơn: đang chọn sẵn thì không gửi, chọn cách khác gửi đúng một lần; chưa đổi được thì nói lý do, không có nút': async function () {
    var c = { ma: 'tien_mat', ten: 'Tiền mặt', khoa: '', ds: [{ k: 'chuyen_khoan', ten: 'Chuyển khoản QR', mo_ta: 'Gửi link' }, { k: 'tien_mat', ten: 'Tiền mặt', mo_ta: '' }] }, ly = 'Khách đang ở trang trả thẻ từ 09:30.';
    var may = mayChu({ D: don('D', { tt: 2, khoa: 'Đơn đang giao.', khoa_tra: '', cach: c }), T: don('T', { khoa_tra: '', cach: Object.assign({}, c, { khoa: ly }) }), X: don('X', { khoa: 'Đơn đã giao.', khoa_tra: 'Đơn đã giao.', cach: Object.assign({}, c, { khoa: 'Đơn đã giao.' }) }), W: don('W', { cach: null }) });
    var a = appMoi(may), hoi = [], tra = 'tien_mat', api = may.api;
    a.g.hoiChon = async function (t, m, ds, dang) { hoi.push([ds.map(function (x) { return x.nhan; }), dang]); return tra; };
    may.api = async function (m, x) { if (/doi_cach$/.test(m)) { may.don[x.ma].cach.ten = 'Chuyển khoản QR'; return sao(may.don[x.ma]); } return api(m, x); };
    await a.mo('D'); await a.bam('#ddeCach'); bang('chọn lại cách cũ', [hoi, may.da('doi_cach')], [[[['Chuyển khoản QR', 'Tiền mặt'], 'tien_mat']], []]);
    tra = null; await a.bam('#ddeCach'); bang('bấm Thôi', may.da('doi_cach'), []);
    tra = 'chuyen_khoan'; a.bam('#ddeCach'); await a.bam('#ddeCach'); bang('gửi một lần', may.da('doi_cach'), [{ ma: 'D', cach: 'chuyen_khoan' }]);
    await a.mo('T'); bang('đang trả thẻ', [!!a.q('#ddeCach'), a.chu().indexOf(ly) >= 0], [false, true]);
    await a.mo('X'); bang('đã giao', [!!a.q('#ddeCach'), a.chu().indexOf('Cách trả') >= 0], [false, true]);
    await a.mo('W'); bang('đơn không lên từ thẻ', a.chu().indexOf('Cách trả') >= 0, false);
    may.chi_xem = 1; await a.mo('D'); bang('chỉ xem', !!a.q('#ddeCach'), false);
  },
  'chốt đơn, huỷ đơn: bảng Huỷ đơn hỏi lý do, danh sách tải lại; bấm hai lần chỉ gửi một': async function () {
    var may = mayChu({ A: don('A', { tt: 0, tt_ten: 'Mới' }) }), a = appMoi(may); await a.mo('A');
    var n = may.ds; a.bam('#ddeChot'); await a.bam('#ddeChot'); bang('một lần', [may.da('doi_trang_thai').length, may.ds, !!a.q('#ddeChot'), !!a.q('#ddeHuy')], [1, n + 1, false, true]);
    var m = may.ds; await a.bam('#ddeHuy'); await a.bam('[data-hd="ok"]'); bang('chưa chọn lý do thì chưa huỷ', may.da('huy_don.huy').length, 0);
    await a.bam('[data-hdld="Khach doi y"]'); a.bam('[data-hd="ok"]'); await a.bam('[data-hd="ok"]');
    bang('huỷ xong về danh sách mới', [may.da('huy_don.huy').map(function (x) { return x.ly_do; }), may.ds, !!a.q('#ddeSua'), !!a.q('[data-hd]')], [['Khách đổi ý'], m + 1, false, false]);
  }
};
(async function () {
  var loi = [];
  for (var t in CA) try { await CA[t](); } catch (e) { loi.push(t + ' => ' + (e.stack || e).split('\n').slice(0, 3).join(' | ')); }
  console.log(JSON.stringify({ so: Object.keys(CA).length, loi: loi })); process.exit(loi.length ? 1 : 0);
})();
