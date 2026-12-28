/* Ca kiểm HÀNH VI v728: duyệt một nút cho tiền đối tác về và tiền khách trả trước trên màn
 * Sao kê chưa có chứng từ (anh Việt duyệt 07/12/2026).
 *
 * Nạp THẬT 21-ke-toan-khac.js vào DOM giả (cùng khung với sao_ke_718.js); máy chủ giả trả đúng
 * hình dạng sao_ke_cho.danh_sach, sao_ke_duyet.*. Dữ liệu trong ca là dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/sao_ke_duyet_728.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KM = doc('13-khuyen-mai.js');
var KT = doc('21-ke-toan-khac.js'), KS = doc('23-khop-sepay.js');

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
var HAM = ['h', 'money'].map(function (t) { return layHam(NEN, t); }).concat([layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip')]).join('\n');

var TRA = {};

function dungMoi() {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body; tai.body.children.push(khung);
  var goi = [], tin = [], toastDs = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object, RegExp: RegExp,
    Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN,
    S: { stack: [] },
    frame: function (t, html) { khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; that._t = t; return khung; },
    go: function (fn, rep) { if (rep && that.S.stack.length) that.S.stack[that.S.stack.length - 1] = fn; else that.S.stack.push(fn); return fn(); },
    back: function () { that.S.stack.pop(); var f = that.S.stack[that.S.stack.length - 1]; return f ? f() : null; },
    busy: function () {}, toast: function (m) { toastDs.push(m); },
    baoTin: function (m) { tin.push(m); return Promise.resolve(); },
    hsNgayVn: function (s) { var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/); return m ? m[3] + '/' + m[2] + '/' + m[1] : String(s || ''); },
    today: function () { return '2026-12-04'; },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var t = TRA[duong];
      if (t instanceof Error) return Promise.reject(t);
      return Promise.resolve(JSON.parse(JSON.stringify(t === undefined ? { ok: 1 } : (typeof t === 'function' ? t(ts) : t))));
    }
  };
  that.window = that;
  require('./loc_gon_that.js')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  require('./quyen_o_that.cjs')(that);
  vm.runInNewContext(KT, that, { filename: '21-ke-toan-khac.js' });
  vm.runInNewContext(KS, that, { filename: '23-khop-sepay.js' });
  that.hoiCo = function (td, nd, nut) { that._hoi = [td, nd, nut]; return Promise.resolve(that._dongY !== false); };
  that.confirmSheet = function (td, nd, nut) { that._hoi = [td, nd, nut]; return Promise.resolve(that._dongY !== false); };
  that.xacNhan = function () { return Promise.resolve(true); };
  that.hoiChon = function (td, mo, ds) { that._hoiChon = (that._hoiChon || []).concat([{ td: td, ds: ds }]); return Promise.resolve((that._chon || []).shift()); };
  that.hoiChu = function () { return Promise.resolve(null); };
  that.hoiNgay = function () { return Promise.resolve(''); };
  that.sheetTimKhach = function (td, cb) { that._sheetKh = td; (that._khach || []).length && cb(that._khach.shift()); };
  return { g: that, tai: tai, khung: khung, goi: goi, tin: tin, toast: toastDs };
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
function bam(el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function q(m, chon) { return m.khung.querySelectorAll(chon)[0]; }
function goiCua(m, d) { return m.goi.filter(function (x) { return x.duong === d; }); }


var MB = '11211 - Tiền gửi MB Mẫu - TV', SH = '11212 - Tiền gửi Shinhan Mẫu - TV', CHO = '1131 - Chờ tiền về Mẫu - TV';
function DONG(name, them) {
  return Object.assign({ name: name, chieu: 'vao', tien: 30000000, ngay: '2026-11-23', mo_ta: 'PVS0000001 OnePay tam ung VAGABOND VIETQR MAU',
    nhom: 'doi_tac', ten_nhom: 'Tiền đối tác về (Grab, ShopeeFood, OnePay, Xanh SM, beFood, Payoo, thẻ Shinhan)',
    viec: 'Máy soạn sẵn bút toán: kế toán mở Sao kê chưa có chứng từ, kiểm rồi bấm Duyệt và ghi sổ.', nhan_ngan_hang: 'MB · 0000', tk: MB,
    bank_account: 'MB-MAU', but_toan_duoc: 0, doi_tac: 'onepay', hinh_thuc: 'OnePay', may_soan: 1,
    soan: [{ tk: MB, no: 30000000, co: 0, nhan: 'MB · 0000' }, { tk: CHO, no: 0, co: 30000000, nhan: 'Chờ tiền về OnePay · 1131 - Chờ tiền về Mẫu' }] }, them || {});
}
var KHAC = DONG('BT-MAU-9', { tien: 29000000, mo_ta: 'TT KIEM THU 50 PERCENT DEPOSIT MAU', nhom: 'khac', ten_nhom: 'Chưa rõ nguồn', viec: 'Kế toán xác định từng khoản.',
  but_toan_duoc: 1, doi_tac: '', hinh_thuc: '', may_soan: 0, soan: [] });
function SK(rows, them) {
  return Object.assign({ moc: '2026-11-01', lap_duoc: 1, duyet_duoc: 1, so_dong: rows.length, so_ngay: 0, con_nua: 0, tong: { vao: 0, ra: 0 },
    dem_chieu: { '': rows.length, vao: rows.length, ra: 0 }, dem_nhom: [], rows: rows,
    may_soan: { so: rows.filter(function (r) { return r.may_soan; }).length, tien: rows.reduce(function (a, r) { return a + (r.may_soan ? r.tien : 0); }, 0) } }, them || {});
}

(async function () {
  await ca('danh sách: dòng máy soạn có chip Máy soạn sẵn; nút Duyệt N khoản chỉ hiện cho người ghi sổ được và đếm đúng khoản máy soạn', async function () {
    var ds = [DONG('BT-MAU-1'), DONG('BT-MAU-2', { tien: 36000000, mo_ta: 'Shinhan thanh toan cho MID 00000000001 ngay 07/12/2026', doi_tac: 'shinhan' }),
      DONG('BT-MAU-3', { tien: 9000000, mo_ta: 'Grab TT MAU', doi_tac: 'grab', hinh_thuc: '', may_soan: 0, soan: [] }), KHAC];
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK(ds) };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bang('chip Máy soạn sẵn trên đúng dòng', m.khung.querySelectorAll('[data-skc]').map(function (n) { return chu(n).indexOf('Máy soạn sẵn') >= 0; }), [true, true, false, false]);
    var n = m.tai.getElementById('skcLoat');
    dung('nút duyệt cả loạt đếm 2 khoản, 66 triệu: ' + (n && chu(n)), n && chu(n) === 'Duyệt 2 khoản máy soạn sẵn · 66.000.000 đ');
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK(ds, { duyet_duoc: 0 }) };
    m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    dung('không có quyền ghi sổ: không có nút duyệt cả loạt', !m.tai.getElementById('skcLoat'));
  });

  await ca('chi tiết dòng máy soạn: bày hai dòng Nợ, Có đúng tài khoản và số tiền; Duyệt và ghi sổ hỏi lại, gửi đúng dòng; quay về danh sách đọc lại', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK([DONG('BT-MAU-1')]), 'vagabond.sao_ke_duyet.duyet_doi_tac': { ok: 1, ma: 'PKT-MAU-7', loi_nhan: 'Đã ghi sổ' },
      'vagabond.but_toan.xem': { ma: 'PKT-MAU-7', dong: [], sao_ke: { phia: [] } } };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    var c = chu(m.khung);
    dung('khối Bút toán máy soạn có Nợ MB, Có tài khoản chờ tiền về', c.indexOf('Bút toán máy soạn') >= 0 && c.indexOf('Nợ') >= 0 && c.indexOf('Chờ tiền về OnePay') >= 0 && c.indexOf(CHO) >= 0);
    dung('không mời lập bút toán tay ở nút chính', !!m.tai.getElementById('skcDuyet') && !m.tai.getElementById('skcLap'));
    bam(m.tai.getElementById('skcDuyet')); await tick(); await tick();
    dung('hỏi lại nói ghi sổ và gắn sao kê', m.g._hoi && m.g._hoi[0] === 'Duyệt và ghi sổ' && m.g._hoi[1].indexOf('30.000.000') >= 0);
    bang('gửi đúng dòng', goiCua(m, 'vagabond.sao_ke_duyet.duyet_doi_tac').map(function (x) { return x.ts.giao_dich; }), ['BT-MAU-1']);
    bang('duyệt xong quay về danh sách và đọc lại máy chủ', [m.g.S.stack.length, goiCua(m, 'vagabond.sao_ke_cho.danh_sach').length], [1, 2]);
    dung('báo kết quả', m.toast.indexOf('Đã ghi sổ') >= 0);
  });

  await ca('chi tiết: không đồng ý ở hộp hỏi thì không gửi; máy chủ báo lỗi thì nói đúng câu lỗi, không đánh dấu đã gắn', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK([DONG('BT-MAU-1')]), 'vagabond.sao_ke_duyet.duyet_doi_tac': new Error('Khoản này đã thuộc về phiếu mẫu.') };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    m.g._dongY = false;
    bam(m.tai.getElementById('skcDuyet')); await tick();
    bang('không gửi khi không đồng ý', goiCua(m, 'vagabond.sao_ke_duyet.duyet_doi_tac').length, 0);
    m.g._dongY = true;
    bam(m.tai.getElementById('skcDuyet')); await tick(); await tick();
    bang('câu lỗi máy chủ', m.tin, ['Khoản này đã thuộc về phiếu mẫu.']);
    dung('vẫn còn nút duyệt', !!m.tai.getElementById('skcDuyet'));
  });

  await ca('chi tiết dòng đối tác chưa khai tài khoản chờ tiền về: nói việc của quản trị, không có nút duyệt; người không có quyền ghi sổ thấy câu nhờ Kế toán', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK([DONG('BT-MAU-3', { doi_tac: 'grab', may_soan: 0, soan: [] }), DONG('BT-MAU-1')], { duyet_duoc: 1 }) };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    dung('chưa khai tài khoản', chu(m.khung).indexOf('chưa khai tài khoản chờ tiền về') >= 0 && !m.tai.getElementById('skcDuyet'));
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK([DONG('BT-MAU-1')], { duyet_duoc: 0 }) };
    m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    dung('không quyền: câu nhờ Kế toán, không nút', chu(m.khung).indexOf('Chỉ Kế toán có quyền ghi sổ') >= 0 && !m.tai.getElementById('skcDuyet'));
  });

  await ca('duyệt cả loạt: bày đủ khoản, hỏi lại một lần, gửi theo lô 50, khoản lỗi ghi lý do trên dòng, khoản đạt ghi mã bút toán', async function () {
    var ds = [];
    for (var i = 1; i <= 51; i++) ds.push(DONG('BT-L-' + (i < 10 ? '0' : '') + i, { tien: 1000000 }));
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK(ds),
      'vagabond.sao_ke_duyet.duyet_loat': function (ts) {
        var t = JSON.parse(ts.ds);
        return { rows: t.map(function (x) { return x === 'BT-L-02' ? { name: x, ok: 0, loi: 'Khoản này đã thuộc về phiếu mẫu.' } : { name: x, ok: 1, ma: 'PKT-' + x }; }) };
      } };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.tai.getElementById('skcLoat')); await tick();
    bang('bày đủ 51 dòng chờ duyệt', m.khung.querySelectorAll('[data-skcl]').length, 51);
    bam(m.tai.getElementById('skcLoatOk')); await tick(); await tick(); await tick();
    dung('hỏi lại nói tổng tiền', m.g._hoi[1].indexOf('51 bút toán') >= 0 && m.g._hoi[1].indexOf('51.000.000') >= 0);
    bang('hai lô 50 + 1', goiCua(m, 'vagabond.sao_ke_duyet.duyet_loat').map(function (x) { return JSON.parse(x.ts.ds).length; }), [50, 1]);
    dung('dòng lỗi ghi lý do', chu(m.tai.getElementById('skcL_BT-L-02')).indexOf('Khoản này đã thuộc về phiếu mẫu.') >= 0);
    dung('dòng đạt ghi mã', chu(m.tai.getElementById('skcL_BT-L-01')).indexOf('Đã ghi sổ PKT-BT-L-01') >= 0);
    dung('báo 50 đạt, 1 chưa ghi', m.toast[m.toast.length - 1].indexOf('Đã ghi sổ 50 khoản, 1 khoản chưa ghi') === 0);
  });

  await ca('tiền khách trả trước: chỉ dòng Chưa rõ nguồn và người ghi sổ được mới có nút; chọn phiếu hợp đồng gợi ý thì lấy luôn khách; thiếu ảnh thì nhắc; đủ thì gửi đúng tham số và quay lại thấy đã ghi', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK([DONG('BT-MAU-1'), KHAC]),
      'vagabond.sao_ke_duyet.goi_y_tra_truoc': { rows: [{ name: 'PTHD-26-12-00001', so_hop_dong: 'HD-26-12-001', khach: 'KH-MAU', ten_khach: 'Công ty Mẫu', con: 29000000, co_ma: 0, dung_tien: 1 }] },
      'vagabond.sao_ke_duyet.ghi_tra_truoc': { ok: 1, ma: 'PTT-MAU-1', loi_nhan: 'Đã ghi sổ phiếu nạp' } };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    dung('dòng đối tác không có nút trả trước', !m.tai.getElementById('skcTraTruoc'));
    m.g.back(); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[1]); await tick();
    dung('dòng Chưa rõ nguồn có nút trả trước và vẫn còn lập bút toán', !!m.tai.getElementById('skcTraTruoc') && !!m.tai.getElementById('skcLap'));
    bam(m.tai.getElementById('skcTraTruoc')); await tick(); await tick();
    bang('hỏi gợi ý đúng dòng', goiCua(m, 'vagabond.sao_ke_duyet.goi_y_tra_truoc').map(function (x) { return x.ts.giao_dich; }), ['BT-MAU-9']);
    bam(q(m, '[data-skctp]')); await tick();
    dung('chọn phiếu lấy luôn khách', chu(m.tai.getElementById('skcTtKh')).indexOf('KH-MAU') >= 0);
    bam(m.tai.getElementById('skcTtOk')); await tick();
    bang('thiếu ảnh: nhắc, không gửi', [m.toast[m.toast.length - 1], goiCua(m, 'vagabond.sao_ke_duyet.ghi_tra_truoc').length], ['Đính ảnh chuyển khoản khách gửi.', 0]);
    m.g.skcTt.anh = [{ ten: 'unc.jpg', noi_dung: 'data:image/jpeg;base64,AAAA' }];
    bam(m.tai.getElementById('skcTtOk')); await tick(); await tick();
    var t = goiCua(m, 'vagabond.sao_ke_duyet.ghi_tra_truoc')[0].ts;
    bang('gửi đúng dòng, khách, phiếu, ảnh', [t.giao_dich, t.khach, t.phieu_hd, JSON.parse(t.anh).length], ['BT-MAU-9', 'KH-MAU', 'PTHD-26-12-00001', 1]);
    dung('quay lại dòng sao kê thấy đã ghi phiếu nạp, không còn nút', chu(m.khung).indexOf('Đã ghi sổ phiếu nạp trả trước PTT-MAU-1') >= 0 && !m.tai.getElementById('skcTraTruoc'));
    TRA['vagabond.sao_ke_cho.danh_sach'] = SK([KHAC], { duyet_duoc: 0 });
    m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    dung('không quyền ghi sổ: không có nút trả trước', !m.tai.getElementById('skcTraTruoc'));
  });

  await ca('tiền khách trả trước: đổi sang khách khác thì bỏ phiếu hợp đồng của khách cũ', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK([KHAC]),
      'vagabond.sao_ke_duyet.goi_y_tra_truoc': { rows: [{ name: 'PTHD-26-12-00001', so_hop_dong: 'HD-26-12-001', khach: 'KH-MAU', ten_khach: 'Công ty Mẫu', con: 29000000, co_ma: 1, dung_tien: 1 }] },
      'vagabond.sao_ke_duyet.ghi_tra_truoc': { ok: 1, ma: 'PTT-MAU-2', loi_nhan: 'Đã ghi' } };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    bam(m.tai.getElementById('skcTraTruoc')); await tick(); await tick();
    bam(q(m, '[data-skctp]')); await tick();
    m.g._khach = [{ name: 'KH-KHAC', customer_name: 'Khách khác mẫu' }];
    bam(m.tai.getElementById('skcTtKh')); await tick();
    m.g.skcTt.anh = [{ ten: 'unc.jpg', noi_dung: 'data:image/jpeg;base64,AAAA' }];
    bam(m.tai.getElementById('skcTtOk')); await tick(); await tick();
    var t = goiCua(m, 'vagabond.sao_ke_duyet.ghi_tra_truoc')[0].ts;
    bang('gửi khách mới, không kèm phiếu của khách cũ', [t.khach, t.phieu_hd], ['KH-KHAC', '']);
  });

  await ca('v729 (chị Dung): dòng 131 chọn khách bằng ô tìm, dòng 331 chọn nhà cung cấp; chưa chọn thì không gửi; gửi đúng mã đã chọn', async function () {
    TRA = { 'vagabond.but_toan.tao': { ok: 1, ma: 'PKT-MAU-31', loi_nhan: 'Đã lập' },
      'vagabond.but_toan.tim_ncc': { ds: [{ ncc: 'NCC-MAU-1', ten: 'Nhà cung cấp Mẫu', mst: '0000000001' }] } };
    var m = dungMoi();
    vm.runInNewContext("btMau = null; btNgay = '2026-12-06'; btDienGiai = 'Cọc mẫu'; btTuSaoKe = null; btDong = [" +
      "{ tk: '11211 - Tiền gửi MB Mẫu - TV', ten: 'MB', ben: 'no', nhan: 'Tiền vào MB', so: 25000000, tu_tinh: 0, can_ben: 0, ben_ten: '' }," +
      "{ tk: '131 - Phải thu khách hàng - TV', ten: '131 - Phải thu khách hàng', ben: 'co', nhan: 'Phải thu khách', so: 20000000, tu_tinh: 0, can_ben: 1, loai_ben: 'Customer', ben_ten: '' }," +
      "{ tk: '331 - Phải trả người bán - TV', ten: '331 - Phải trả người bán', ben: 'co', nhan: 'Phải trả NCC', so: 5000000, tu_tinh: 0, can_ben: 1, loai_ben: 'Supplier', ben_ten: '' }];", m.g);
    await m.g.go(m.g.scrBtLap); await tick();
    var nut = m.khung.querySelectorAll('[data-btben]');
    bang('ô chọn là nút, không ô gõ', nut.map(function (n) { return n.tagName.toLowerCase(); }), ['button', 'button']);
    dung('nút nói đúng chọn gì', chu(nut[0]).indexOf('Chọn khách hàng') >= 0 && chu(nut[1]).indexOf('Chọn nhà cung cấp') >= 0);
    bam(m.tai.getElementById('btLuuGhi')); await tick(); await tick();
    dung('chưa chọn khách: không gửi, nói cách làm', !goiCua(m, 'vagabond.but_toan.tao').length && m.tin.join(' ').indexOf('Chọn khách hàng') >= 0);
    m.g._khach = [{ name: 'KH-MAU-1', customer_name: 'Công ty Mẫu Một' }];
    bam(m.khung.querySelectorAll('[data-btben]')[0]); await tick();
    m.g._chon = ['NCC-MAU-1'];
    bam(m.khung.querySelectorAll('[data-btben]')[1]); await tick(); await tick();
    nut = m.khung.querySelectorAll('[data-btben]');
    dung('hiện tên và mã đã chọn', chu(nut[0]).indexOf('Công ty Mẫu Một · KH-MAU-1') >= 0 && chu(nut[1]).indexOf('Nhà cung cấp Mẫu · NCC-MAU-1') >= 0);
    bam(m.tai.getElementById('btLuuGhi')); await tick(); await tick();
    var t = goiCua(m, 'vagabond.but_toan.tao')[0].ts;
    bang('gửi đúng mã từng dòng', JSON.parse(t.dong).map(function (x) { return x.ben; }), ['', 'KH-MAU-1', 'NCC-MAU-1']);
  });

  console.log('\n  v728 Duyệt sao kê một nút: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
