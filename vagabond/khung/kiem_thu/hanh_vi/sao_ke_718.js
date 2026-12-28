/* Ca kiểm HÀNH VI v718: gắn sao kê cho bút toán và màn Sao kê chưa có chứng từ.
 *
 * Nạp THẬT 21-ke-toan-khac.js và 23-khop-sepay.js vào DOM giả; máy chủ giả trả đúng hình dạng
 * but_toan.*, but_toan_sao_ke.*, sao_ke_cho.*. Mỗi ca bấm đúng chuỗi thao tác của Kế toán.
 * Dữ liệu trong ca là dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/sao_ke_718.js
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

var MB = '11211 - Tiền gửi MB Mẫu - TV', SH = '11212 - Tiền gửi Shinhan Mẫu - TV';
function BT(sao_ke) {
  return { ma: 'PKT-MAU-00219', ngay: '2026-11-10', dien_giai: 'Chuyển tiền nội bộ mẫu', trang_thai: 'Đã ghi sổ', nhap: 0, tong: 200000000,
    ghi_duoc: 1, sua_duoc: 0, duyet_o_cong_no: 0, sao_ke: sao_ke,
    dong: [{ ma_dong: 'r1', tk: MB, ten_tk: '11211 - Tiền gửi MB Mẫu', no: 200000000, co: 0, ben: '', doi_duoc: 0 },
      { ma_dong: 'r2', tk: SH, ten_tk: '11212 - Tiền gửi Shinhan Mẫu', no: 0, co: 200000000, ben: '', doi_duoc: 0 }] };
}
function PHIA(them) {
  return Object.assign({ tk: MB, nhan: 'MB · 0000', chieu: 'vao', tien: 200000000, bank_account: ['MB-MAU'], dong_bo: 1, da_gan: 0, con: 200000000,
    trang_thai: 'chua', nhan_trang_thai: 'Chưa gắn sao kê', gan: [], gan_duoc: 1, goi_y: null }, them || {});
}
var SHINHAN = { tk: SH, nhan: 'Shinhan · 0001', chieu: 'ra', tien: 200000000, bank_account: [], dong_bo: 0, da_gan: 0, con: 200000000,
  trang_thai: 'khong_dong_bo', nhan_trang_thai: 'Không cần gắn', gan: [], gan_duoc: 0, goi_y: null };
var GY = { name: 'BT-MAU-1', ngay: '2026-11-10', tien: 200000000, mo_ta: 'CHUYEN TIEN NOI BO MAU' };
function UV(rows) {
  return { rows: rows, tong: rows.length, con_nua: 0, bat_dau: 0, so_tien: 200000000, chon_bo: 1,
    tai_khoan_sepay: [{ ma: 'MB-MAU', nhan: 'MB · 0000' }], chan_doan: { so_dong_quet: rows.length, so_ngay: 45 } };
}
function DONG(name, tien, them) {
  return Object.assign({ name: name, tien: tien, con_lai: tien, date: '2026-11-10', bank_account: 'MB-MAU', nhan_ngan_hang: 'MB · 0000',
    mo_ta: 'NOI DUNG MAU ' + name, dung_duoc: 1, vi_sao_khong: '', dung_tien: tien === 200000000 ? 1 : 0, khop_ma: 0, lech: 0 }, them || {});
}

(async function () {
  await ca('bút toán chuyển tiền: hai thẻ sao kê, MB có gợi ý và chip Chưa gắn, Shinhan Không cần gắn; Gắn dòng này gửi đúng dòng rồi tải lại', async function () {
    TRA = { 'vagabond.but_toan.xem': BT({ phia: [PHIA({ goi_y: GY }), SHINHAN], tom_tat: 'chua', ghi_chu: '' }),
      'vagabond.but_toan_sao_ke.gan': { ok: 1, loi_nhan: 'Đã gắn' } };
    var m = dungMoi();
    await m.g.go(function () { return m.g.scrButToanXem('PKT-MAU-00219'); }); await tick();
    bang('hai thẻ', m.khung.querySelectorAll('[data-btphia]').length, 2);
    bang('chip trạng thái', m.khung.querySelectorAll('[data-btsktt]').map(function (n) { return [n.getAttribute('data-btsktt'), chu(n)]; }),
      [['chua', 'Chưa gắn sao kê'], ['khong_dong_bo', 'Không cần gắn']]);
    dung('Shinhan nói rõ lý do, không có nút', chu(m.khung).indexOf('chưa đồng bộ sao kê nên không cần gắn') >= 0 && m.khung.querySelectorAll('[data-btgan]').length === 1);
    dung('có gợi ý kèm nút phụ chọn dòng khác', !!q(m, '[data-btgoiy]') && chu(q(m, '[data-btgan]')).indexOf('Chọn dòng sao kê khác') >= 0);
    bam(q(m, '[data-btgandong]')); await tick(); await tick();
    dung('hỏi lại nói không đổi bút toán, nút nhắc số tiền', m.g._hoi[1].indexOf('không đổi bút toán') >= 0 && m.g._hoi[2].indexOf('Gắn 200.000.000') === 0);
    bang('gửi gắn', goiCua(m, 'vagabond.but_toan_sao_ke.gan').map(function (x) { return [x.ts.ma, x.ts.tk, JSON.parse(x.ts.dong)]; }),
      [['PKT-MAU-00219', MB, [{ name: 'BT-MAU-1', phan_bo: 200000000 }]]]);
    bang('tải lại bút toán, không thêm nấc màn', [goiCua(m, 'vagabond.but_toan.xem').length, m.g.S.stack.length], [2, 1]);
  });

  await ca('bấm Thôi ở hộp hỏi lại thì không gắn; máy chủ từ chối thì báo câu của máy chủ và không tải lại', async function () {
    TRA = { 'vagabond.but_toan.xem': BT({ phia: [PHIA({ goi_y: GY })], tom_tat: 'chua', ghi_chu: '' }) };
    var m = dungMoi();
    m.g._dongY = false;
    await m.g.go(function () { return m.g.scrButToanXem('PKT-MAU-00219'); }); await tick();
    bam(q(m, '[data-btgandong]')); await tick();
    bang('không gọi gắn', goiCua(m, 'vagabond.but_toan_sao_ke.gan').length, 0);
    m.g._dongY = true;
    TRA['vagabond.but_toan_sao_ke.gan'] = new Error('Dòng sao kê BT-MAU-1 đang thuộc hồ sơ thanh toán APP-MAU. Kiểm chứng từ đó trước.');
    bam(q(m, '[data-btgandong]')); await tick(); await tick();
    bang('báo đúng câu', m.tin, ['Dòng sao kê BT-MAU-1 đang thuộc hồ sơ thanh toán APP-MAU. Kiểm chứng từ đó trước.']);
    bang('không tải lại', goiCua(m, 'vagabond.but_toan.xem').length, 1);
  });

  await ca('Gắn sao kê mở màn chọn chung với đúng bút toán, đúng tài khoản; chọn hai dòng ngân hàng tách lệnh đủ tiền rồi Gán; xong quay lại bút toán', async function () {
    TRA = { 'vagabond.but_toan.xem': BT({ phia: [PHIA()], tom_tat: 'chua', ghi_chu: '' }),
      'vagabond.but_toan_sao_ke.ung_vien': UV([DONG('BT-MAU-2', 150000000), DONG('BT-MAU-3', 50000000), DONG('BT-MAU-4', 9000000, { dung_duoc: 0, vi_sao_khong: 'Giao dịch đã được hồ sơ thanh toán APP-MAU dùng.' })]),
      'vagabond.but_toan_sao_ke.gan': { ok: 1, loi_nhan: 'Đã gắn 2 dòng' } };
    var m = dungMoi();
    await m.g.go(function () { return m.g.scrButToanXem('PKT-MAU-00219'); }); await tick();
    dung('không gợi ý thì nút chính là Gắn sao kê', chu(q(m, '[data-btgan]')) === 'Gắn sao kê');
    bam(q(m, '[data-btgan]')); await tick(); await tick();
    var u = goiCua(m, 'vagabond.but_toan_sao_ke.ung_vien')[0].ts;
    bang('hỏi ứng viên', [u.ma, u.tk, u.tai_khoan], ['PKT-MAU-00219', MB, 'MB-MAU']);
    var ds = m.khung.querySelectorAll('.ksDong');
    bam(ds[2]); await tick();
    dung('dòng đã có chủ nói lý do, không chọn được', m.tin[0].indexOf('APP-MAU') >= 0);
    bam(ds[0]); await tick();
    dung('chưa đủ thì nút Gán khoá', m.tai.getElementById('ksGan').disabled === true);
    bam(ds[1]); await tick();
    bam(m.tai.getElementById('ksGan')); await tick(); await tick(); await tick();
    var g = goiCua(m, 'vagabond.but_toan_sao_ke.gan')[0].ts;
    bang('gắn hai dòng đúng phần', JSON.parse(g.dong).sort(function (a, b) { return a.name < b.name ? -1 : 1; }),
      [{ name: 'BT-MAU-2', phan_bo: 150000000 }, { name: 'BT-MAU-3', phan_bo: 50000000 }]);
    bang('quay lại đúng màn bút toán', [m.g.S.stack.length, m.g._t, goiCua(m, 'vagabond.but_toan.xem').length], [1, 'Bút toán', 2]);
  });

  await ca('dòng đã gắn có nút Bỏ gắn: hỏi lại nói tin sẽ nhắc lại, gửi đúng dòng; bút toán cấp quỹ chỉ có ghi chú, không nút', async function () {
    var da = PHIA({ trang_thai: 'du', da_gan: 200000000, con: 0, gan_duoc: 0, gan: [{ name: 'BT-MAU-1', ngay: '2026-11-10', tien: 200000000, mo_ta: 'NOI DUNG MAU', bo_duoc: 1 }] });
    TRA = { 'vagabond.but_toan.xem': BT({ phia: [da], tom_tat: 'du', ghi_chu: '' }), 'vagabond.but_toan_sao_ke.bo_gan': { ok: 1, loi_nhan: 'Đã bỏ gắn' } };
    var m = dungMoi();
    await m.g.go(function () { return m.g.scrButToanXem('PKT-MAU-00219'); }); await tick();
    bang('chip xanh, không còn nút gắn', [chu(q(m, '[data-btsktt]')), m.khung.querySelectorAll('[data-btgan]').length], ['Đã gắn sao kê', 0]);
    bam(q(m, '[data-btbo]')); await tick(); await tick();
    dung('hỏi lại nói hậu quả', m.g._hoi[1].indexOf('tin 08:00 sẽ nhắc lại') >= 0 && m.g._hoi[2] === 'Bỏ gắn');
    bang('gửi bỏ gắn', goiCua(m, 'vagabond.but_toan_sao_ke.bo_gan').map(function (x) { return x.ts; }), [{ ma: 'PKT-MAU-00219', giao_dich: 'BT-MAU-1' }]);
    da.gan[0].bo_duoc = 0;
    TRA['vagabond.but_toan.xem'] = BT({ phia: [da], tom_tat: 'du', ghi_chu: 'Bút toán cấp quỹ tạm ứng: sao kê gắn và bỏ ở màn Tạm ứng.' });
    m = dungMoi();
    await m.g.go(function () { return m.g.scrButToanXem('PKT-MAU-00219'); }); await tick();
    dung('cấp quỹ: không nút, có ghi chú', !q(m, '[data-btbo]') && chu(m.khung).indexOf('màn Tạm ứng') >= 0);
    TRA['vagabond.but_toan.xem'] = BT({ loi: 1, phia: [] });
    m = dungMoi();
    await m.g.go(function () { return m.g.scrButToanXem('PKT-MAU-00219'); }); await tick();
    dung('đọc sao kê lỗi: màn vẫn mở, nói cách thử lại', chu(m.khung).indexOf('Chưa đọc được trạng thái gắn sao kê') >= 0 && chu(m.khung).indexOf('Định khoản') >= 0);
  });

  await ca('danh sách Bút toán: hàng chip Sao kê có đếm, chip từng dòng, hàng chip khoảng ngày; bấm chip gửi đúng bộ lọc; lọc rỗng nói cách bỏ lọc', async function () {
    var ROWS = [{ name: 'PKT-MAU-1', posting_date: '2026-11-10', docstatus: 1, total_debit: 200000000, user_remark: 'Chuyển tiền mẫu', sao_ke: 'chua' },
      { name: 'PKT-MAU-2', posting_date: '2026-11-12', docstatus: 1, total_debit: 5000000, user_remark: 'Phí mẫu', sao_ke: 'du' },
      { name: 'PKT-MAU-3', posting_date: '2026-11-13', docstatus: 0, total_debit: 1000, user_remark: 'Nháp mẫu', sao_ke: '' }];
    TRA = { 'vagabond.but_toan.danh_sach': function (ts) {
      var r = ROWS.filter(function (x) { return !ts.sao_ke || x.sao_ke === ts.sao_ke; });
      return { rows: ts.tu_khoa ? [] : r, dem: { nhap: 1, da_ghi: 2, da_huy: 0, chua_gan: 1, da_gan: 1 }, tat_ca: 3, so_dong: ts.tu_khoa ? 0 : r.length, so_ngay: ts.so_ngay, con_nua: 0, lap_duoc: 1 };
    } };
    var m = dungMoi();
    await m.g.go(m.g.scrButToan); await tick();
    bang('chip sao kê có đếm', m.khung.querySelectorAll('[data-btsk]').map(chu), ['Mọi bút toán', 'Chưa gắn sao kê · 1', 'Đã gắn sao kê · 1']);
    bang('chip từng dòng', m.khung.querySelectorAll('[data-btsktag]').map(function (n) { return [n.getAttribute('data-btsktag'), chu(n)]; }),
      [['chua', 'Chưa gắn sao kê'], ['du', 'Đã gắn sao kê']]);
    bang('chip ngày', m.khung.querySelectorAll('[data-btng]').map(chu), ['30 ngày', '60 ngày', '90 ngày', '180 ngày']);
    bam(m.khung.querySelectorAll('[data-btsk]')[1]); await tick();
    bang('lọc chưa gắn', [goiCua(m, 'vagabond.but_toan.danh_sach')[1].ts.sao_ke, m.khung.querySelectorAll('[data-bt]').length], ['chua', 1]);
    bam(m.khung.querySelectorAll('[data-btng]')[2]); await tick();
    bang('90 ngày, giữ lọc sao kê', [goiCua(m, 'vagabond.but_toan.danh_sach')[2].ts.so_ngay, goiCua(m, 'vagabond.but_toan.danh_sach')[2].ts.sao_ke], [90, 'chua']);
    var o = m.tai.getElementById('btQ'); o.value = 'zzz'; o.onchange(); await tick();
    dung('lọc rỗng nói cách bỏ lọc', chu(m.khung).indexOf('Không có bút toán nào khớp bộ lọc') >= 0);
    bang('không đổi nấc màn khi lọc', m.g.S.stack.length, 1);
  });

  await ca('mẫu Chuyển tiền giữa hai tài khoản ngân hàng: hỏi tài khoản nhận rồi tài khoản chuyển (bỏ tài khoản đã chọn), bày Nợ nhận, Có chuyển tự tính', async function () {
    TRA = { 'vagabond.but_toan.danh_sach_mau': { lap_duoc: 1, tk_ngan_hang: [{ tk: MB, ten: '11211 - Tiền gửi MB Mẫu', mo_ta: 'MB · 0000' }, { tk: SH, ten: '11212 - Tiền gửi Shinhan Mẫu', mo_ta: 'Shinhan · 0001' }],
      mau: [{ k: 'chuyen_ngan_hang', ten: 'Chuyển tiền giữa hai tài khoản ngân hàng', icon: '🔁', mo_ta: '', dong: [], thieu_tk: [], chon_ngan_hang: 1 }] } };
    var m = dungMoi();
    m.g._chon = ['chuyen_ngan_hang', MB, SH];
    await m.g.btChonMau(); await tick();
    bang('ba câu hỏi', m.g._hoiChon.map(function (x) { return x.td; }), ['Lập bút toán', 'Tiền vào tài khoản nào', 'Tiền ra từ tài khoản nào']);
    bang('câu hai bỏ tài khoản đã chọn', m.g._hoiChon[2].ds.map(function (x) { return x.k; }), [SH]);
    bang('màn lập bày đúng hai dòng', m.khung.querySelectorAll('[data-btso]').length, 2);
    dung('dòng Có tự tính', m.khung.querySelectorAll('[data-btso]')[1].getAttribute('readonly') != null);
    dung('không mang dấu lập từ sao kê', !q(m, '[data-bttusk]'));
  });

  var SK = { moc: '2026-11-01', lap_duoc: 1, so_dong: 3, so_ngay: 0, con_nua: 0, tong: { vao: 205995000, ra: 9243102 },
    dem_chieu: { '': 3, vao: 2, ra: 1 }, dem_nhom: [{ ma: 'noi_bo', ten: 'Chuyển nội bộ giữa tài khoản công ty', so: 1 }, { ma: 'pancake', ten: 'Khách chuyển cho đơn Pancake chưa có bill', so: 1 }, { ma: 'the', ten: 'Trừ thẻ Visa (Meta, phần mềm, phí ngoại tệ)', so: 1 }],
    rows: [{ name: 'BT-MAU-1', chieu: 'vao', tien: 200000000, ngay: '2026-11-10', mo_ta: 'CHUYEN TIEN NOI BO MAU', nhom: 'noi_bo', ten_nhom: 'Chuyển nội bộ giữa tài khoản công ty', viec: 'Kế toán lập bút toán chuyển tiền ở Bút toán rồi bấm Gắn sao kê.', nhan_ngan_hang: 'MB · 0000', tk: MB, bank_account: 'MB-MAU', but_toan_duoc: 1 },
      { name: 'BT-MAU-5', chieu: 'ra', tien: 9243102, ngay: '2026-11-20', mo_ta: 'RETAIL VISA MAU', nhom: 'the', ten_nhom: 'Trừ thẻ Visa (Meta, phần mềm, phí ngoại tệ)', viec: 'Kế toán lập phiếu chi.', nhan_ngan_hang: 'MB · 0000', tk: MB, bank_account: 'MB-MAU', but_toan_duoc: 1 },
      { name: 'BT-MAU-6', chieu: 'vao', tien: 5995000, ngay: '2026-11-21', mo_ta: 'S1O2T MAU', nhom: 'pancake', ten_nhom: 'Khách chuyển cho đơn Pancake chưa có bill', viec: 'Sales tạo bill hoặc gắn ở Đối soát chuyển khoản.', nhan_ngan_hang: 'MB · 0000', tk: MB, bank_account: 'MB-MAU', but_toan_duoc: 0 }] };

  await ca('Sao kê chưa có chứng từ: ô tìm, thẻ tổng, ba hàng chip có đếm, chip từng dòng; bấm chip gửi đúng bộ lọc; nhóm Pancake chỉ chỉ đường, không mời lập bút toán', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    dung('có ô tìm và thẻ tổng', !!m.tai.getElementById('skcQ') && chu(m.khung).indexOf('205.995.000') >= 0 && chu(m.khung).indexOf('9.243.102') >= 0);
    bang('chip chiều', m.khung.querySelectorAll('[data-skcchieu]').map(chu), ['Tất cả · 3', 'Tiền vào · 2', 'Tiền ra · 1']);
    bang('chip nhóm gọn', m.khung.querySelectorAll('[data-skcnhom]').map(chu), ['Mọi nhóm', 'Chuyển nội bộ · 1', 'Đơn Pancake · 1', 'Thẻ Visa · 1']);
    dung('chip nhóm không quá 16 ký tự phần chữ', m.khung.querySelectorAll('[data-skcnhom]').every(function (n) { return chu(n).split(' · ')[0].length <= 16; }));
    bang('chip ngày', m.khung.querySelectorAll('[data-skcngay]').map(chu), ['Từ 01/11', '7 ngày', '30 ngày']);
    bang('mỗi dòng có chip trạng thái', m.khung.querySelectorAll('[data-skc]').map(function (n) { return chu(n).indexOf('Chưa có chứng từ') >= 0; }), [true, true, true]);
    bam(m.khung.querySelectorAll('[data-skcchieu]')[1]); await tick();
    bam(m.khung.querySelectorAll('[data-skcnhom]')[1]); await tick();
    bam(m.khung.querySelectorAll('[data-skcngay]')[2]); await tick();
    var t = goiCua(m, 'vagabond.sao_ke_cho.danh_sach')[3].ts;
    bang('bộ lọc gửi đi', [t.chieu, t.nhom, t.so_ngay], ['vao', 'noi_bo', 30]);
    bang('lọc không thêm nấc màn', m.g.S.stack.length, 1);
    bam(m.khung.querySelectorAll('[data-skc]')[2]); await tick();
    dung('Pancake: nói việc của Sales, không có nút lập bút toán', chu(m.khung).indexOf('Sales tạo bill') >= 0 && !m.tai.getElementById('skcLap') && chu(m.khung).indexOf('Nhóm này không lập bút toán ở đây') >= 0);
    bang('mở chi tiết là một nấc mới', m.g.S.stack.length, 2);
  });

  await ca('lập bút toán từ dòng chuyển nội bộ: chọn tài khoản bên kia, màn lập điền sẵn và mang dấu; Lưu và ghi sổ luôn thì gắn đúng dòng; quay lại thấy Đã gắn', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK,
      'vagabond.but_toan.danh_sach_mau': { tk_ngan_hang: [{ tk: MB, ten: '11211 - Tiền gửi MB Mẫu', mo_ta: '' }, { tk: SH, ten: '11212 - Tiền gửi Shinhan Mẫu', mo_ta: '' }], mau: [] },
      'vagabond.but_toan.tao': { ok: 1, ma: 'PKT-MAU-9', loi_nhan: 'Đã lập' }, 'vagabond.but_toan_sao_ke.gan': { ok: 1, loi_nhan: 'Đã gắn' },
      'vagabond.but_toan.xem': BT({ phia: [], tom_tat: '' }) };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    m.g._chon = [SH];
    bam(m.tai.getElementById('skcLap')); await tick(); await tick();
    bang('hỏi tài khoản bên kia, bỏ chính tài khoản của dòng', m.g._hoiChon[0].ds.map(function (x) { return x.k; }), [SH]);
    dung('màn lập mang dấu dòng sao kê', !!q(m, '[data-bttusk]') && chu(q(m, '[data-bttusk]')).indexOf('200.000.000') >= 0);
    bang('số tiền điền sẵn, dòng kia tự tính', m.khung.querySelectorAll('[data-btso]').map(function (n) { return n.getAttribute('value'); }), ['200.000.000', '200.000.000']);
    bam(m.tai.getElementById('btLuuGhi')); await tick(); await tick(); await tick();
    var t = goiCua(m, 'vagabond.but_toan.tao')[0].ts;
    bang('lập đúng định khoản, đúng ngày sao kê', [JSON.parse(t.dong), t.ngay, t.ghi_so],
      [[{ tk: MB, no: 200000000, co: 0, ben: '' }, { tk: SH, no: 0, co: 200000000, ben: '' }], '2026-11-10', 1]);
    bang('gắn đúng dòng vào bút toán vừa ghi sổ', goiCua(m, 'vagabond.but_toan_sao_ke.gan').map(function (x) { return [x.ts.ma, x.ts.tk, JSON.parse(x.ts.dong)]; }),
      [['PKT-MAU-9', MB, [{ name: 'BT-MAU-1', phan_bo: 200000000 }]]]);
    m.g.back(); await tick();
    dung('quay lại dòng sao kê: Đã gắn, không mời lập lần hai', chu(m.khung).indexOf('Đã gắn vào bút toán PKT-MAU-9') >= 0 && !m.tai.getElementById('skcLap'));
  });

  await ca('Lưu nháp từ dòng sao kê thì KHÔNG gắn; gắn hỏng sau ghi sổ thì nói bút toán đã ghi sổ và cách gắn tay', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK, 'vagabond.but_toan.tao': { ok: 1, ma: 'PKT-MAU-9', loi_nhan: 'Đã lập' },
      'vagabond.but_toan.xem': BT({ phia: [], tom_tat: '' }), 'vagabond.but_toan_sao_ke.gan': new Error('Các dòng đã chọn cộng 9.243.102 đ, phía này cần gắn đúng 9.000.000 đ.') };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[1]); await tick();
    bam(m.tai.getElementById('skcLap')); await tick();
    m.g.btDong.push({ tk: '6427 - Mẫu - TV', ten: '6427', ben: 'no', nhan: '6427', so: 9243102, tu_tinh: 0 });
    await m.g.btGui(0); await tick();
    bang('nháp: không gắn', goiCua(m, 'vagabond.but_toan_sao_ke.gan').length, 0);
    m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[1]); await tick();
    bam(m.tai.getElementById('skcLap')); await tick();
    m.g.btDong.push({ tk: '6427 - Mẫu - TV', ten: '6427', ben: 'no', nhan: '6427', so: 9243102, tu_tinh: 0 });
    await m.g.btGui(1); await tick();
    dung('nói rõ đã ghi sổ và cách gắn', m.tin.length === 1 && m.tin[0].indexOf('Đã ghi sổ bút toán PKT-MAU-9 nhưng chưa gắn được dòng sao kê') === 0 && m.tin[0].indexOf('bấm Gắn sao kê') >= 0);
    bang('vẫn mở bút toán', goiCua(m, 'vagabond.but_toan.xem').length, 1);
  });

  await ca('Gắn bút toán có sẵn: bút toán đúng số tiền thì hỏi rồi gắn và quay lại thấy Đã gắn; khác số tiền thì mở bút toán để chọn đủ dòng', async function () {
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK, 'vagabond.but_toan_sao_ke.gan': { ok: 1, loi_nhan: 'Đã gắn' }, 'vagabond.but_toan.xem': BT({ phia: [], tom_tat: '' }),
      'vagabond.sao_ke_cho.but_toan_cho': { con: 200000000, tk: MB, con_nua: 0, rows: [{ ma: 'PKT-MAU-00219', ngay: '2026-11-10', con: 200000000, dien_giai: 'Chuyển tiền nội bộ mẫu', dung_tien: 1 },
        { ma: 'PKT-MAU-7', ngay: '2026-11-11', con: 350000000, dien_giai: 'Gom hai lần chuyển mẫu', dung_tien: 0 }] } };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    bam(m.tai.getElementById('skcGan')); await tick(); await tick();
    bang('hỏi đúng dòng', goiCua(m, 'vagabond.sao_ke_cho.but_toan_cho')[0].ts, { giao_dich: 'BT-MAU-1' });
    bang('chip đúng, khác số tiền', m.khung.querySelectorAll('[data-skcbt]').map(function (n) { return chu(n).indexOf('Đúng số tiền') >= 0; }), [true, false]);
    bam(m.khung.querySelectorAll('[data-skcbt]')[1]); await tick();
    bang('khác số tiền: mở bút toán, chưa gắn', [goiCua(m, 'vagabond.but_toan.xem')[0].ts.ma, goiCua(m, 'vagabond.but_toan_sao_ke.gan').length], ['PKT-MAU-7', 0]);
    m.g.back(); await tick(); await tick();
    bam(m.khung.querySelectorAll('[data-skcbt]')[0]); await tick(); await tick(); await tick();
    bang('gắn đúng', goiCua(m, 'vagabond.but_toan_sao_ke.gan').map(function (x) { return [x.ts.ma, x.ts.tk, JSON.parse(x.ts.dong)]; }),
      [['PKT-MAU-00219', MB, [{ name: 'BT-MAU-1', phan_bo: 200000000 }]]]);
    dung('về màn dòng sao kê, thấy Đã gắn', m.g.S.stack.length === 2 && chu(m.khung).indexOf('Đã gắn vào bút toán PKT-MAU-00219') >= 0);
  });

  await ca('gắn từ màn Sao kê chưa có chứng từ rồi mở bút toán bấm Bỏ gắn: dòng sao kê mở lại có đủ hai nút, gắn lại được ngay (Codex #654)', async function () {
    var da = PHIA({ trang_thai: 'du', da_gan: 200000000, con: 0, gan_duoc: 0, gan: [{ name: 'BT-MAU-1', ngay: '2026-11-10', tien: 200000000, mo_ta: 'NOI DUNG MAU', bo_duoc: 1 }] });
    TRA = { 'vagabond.sao_ke_cho.danh_sach': SK, 'vagabond.but_toan_sao_ke.gan': { ok: 1, loi_nhan: 'Đã gắn' },
      'vagabond.but_toan_sao_ke.bo_gan': { ok: 1, loi_nhan: 'Đã bỏ gắn' }, 'vagabond.but_toan.xem': BT({ phia: [da], tom_tat: 'du', ghi_chu: '' }),
      'vagabond.sao_ke_cho.but_toan_cho': { con: 200000000, tk: MB, con_nua: 0, rows: [{ ma: 'PKT-MAU-00219', ngay: '2026-11-10', con: 200000000, dien_giai: 'Chuyển tiền nội bộ mẫu', dung_tien: 1 }] } };
    var m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    bam(m.tai.getElementById('skcGan')); await tick(); await tick();
    bam(m.khung.querySelectorAll('[data-skcbt]')[0]); await tick(); await tick(); await tick();
    dung('đã gắn', chu(m.khung).indexOf('Đã gắn vào bút toán PKT-MAU-00219') >= 0);
    bam(m.tai.getElementById('skcXemBt')); await tick(); await tick();
    bam(q(m, '[data-btbo]')); await tick(); await tick(); await tick();
    bang('đã gọi bỏ gắn', goiCua(m, 'vagabond.but_toan_sao_ke.bo_gan').map(function (x) { return x.ts.giao_dich; }), ['BT-MAU-1']);
    m.g.back(); await tick(); await tick();
    dung('màn dòng sao kê hết báo Đã gắn, có lại hai nút', chu(m.khung).indexOf('Đã gắn vào bút toán') < 0 && !!m.tai.getElementById('skcLap') && !!m.tai.getElementById('skcGan'));
    /* Dấu trong phiên còn sót (bỏ gắn ở máy khác, ở Desk): danh sách tải mới còn dòng đó thì dấu phải nhường. */
    m.g.skcDaGan['BT-MAU-1'] = 'PKT-MAU-00219';
    m.g.back(); await tick(); await tick();
    bam(m.khung.querySelectorAll('[data-skc]')[0]); await tick();
    dung('danh sách tải mới còn dòng này thì mở ra vẫn có hai nút', !!m.tai.getElementById('skcLap') && !!m.tai.getElementById('skcGan'));
  });

  await ca('màn Sao kê chưa có chứng từ: lượt đọc cũ trả lời muộn không vẽ đè lượt mới; đọc lỗi nói cách thử lại; hết việc thì báo đã đủ chứng từ', async function () {
    var cho = [];
    var m = dungMoi();
    m.g.api = function (d, ts) { return new Promise(function (r) { cho.push(function (v) { r(v); }); }); };
    var a = m.g.go(m.g.scrSaoKeCho), b = m.g.go(m.g.scrSaoKeCho, true);
    cho[1](Object.assign({}, SK, { rows: SK.rows.slice(0, 1), so_dong: 1 })); await b; await tick();
    cho[0](SK); await a; await tick();
    bang('giữ kết quả của lượt mới', m.khung.querySelectorAll('[data-skc]').length, 1);
    TRA = { 'vagabond.sao_ke_cho.danh_sach': new Error('Mất kết nối máy chủ.') };
    m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    dung('lỗi có cách thử lại', chu(m.khung).indexOf('Mất kết nối máy chủ.') >= 0 && chu(m.khung).indexOf('tải lại') >= 0);
    TRA = { 'vagabond.sao_ke_cho.danh_sach': Object.assign({}, SK, { rows: [], so_dong: 0, dem_chieu: { '': 0, vao: 0, ra: 0 }, dem_nhom: [], tong: { vao: 0, ra: 0 } }) };
    m = dungMoi();
    await m.g.go(m.g.scrSaoKeCho); await tick();
    dung('rỗng không lọc: báo đã đủ chứng từ', chu(m.khung).indexOf('đều đã có chứng từ') >= 0);
  });

  console.log('\n  v718 Sao kê và bút toán: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
