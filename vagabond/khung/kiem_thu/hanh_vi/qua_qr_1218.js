/* Ca kiểm HÀNH VI v1218 Le Petit Cadeau (#760 mục 1): khách quét QR, đăng nhập là quà vào ví; bấm Dùng cho đơn kế tiếp;
 * thu ngân chỉ gắn khách, mã và món quà tự vào hoá đơn. Chạy THẬT thanh-vien.js và 13-khuyen-mai.js, máy chủ giả, dữ liệu GIẢ.
 *   node vagabond/khung/kiem_thu/hanh_vi/qua_qr_1218.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var K = require('./tv_khung.js'), domGia = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var hong = 0;
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': được ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
async function ca(ten, ham) { try { await ham(); console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n         ' + (e.stack || e).toString().split('\n').slice(0, 4).join('\n         ')); } }
function chu(o) { return String(o && o.textContent || '').replace(/\s+/g, ' ').trim(); }

var MA = 'ma_gia_cho_ca_kiem_1218';
function vi(chon) { return [{ ma: 'QGIA01', ten: 'Quà giả', trang_thai: 'dung_duoc', han: '30/01/2027', uu_dai: '', mon: [{ ten: 'Bánh Giả', sl: 1, anh: '/files/gia.jpg' }], chon: chon ? 1 : 0 }]; }
function toi(v) {
  return { ok: 1, ten: 'Khách Giả', sdt: '0900000001', diem: 0, co_ho_so: true, don: [], don_con_nua: 0, so_don: 0, hang: null, anh: '', muc: { du: 5, tong: 5, thieu_qua: [] },
    ho_so: { ten: 'Khách Giả', sinh_nhat: { ngay: 1, thang: 1, nam: '' }, email: '', so_thich: [], dong_y_zalo: 1, anh_mau: '' }, vi: v, qua: { mo: 0 }, tien_do: null, ma_tv: 'KL0', tu_nam: '2026', the_le: null };
}
var SS = { otp: 1, qua: { mo: 0 } };

/* --- quầy --- */
function quay(o) {
  var goi = [], tin = [], g = { console: console, JSON: JSON, Math: Math, Date: Date, setTimeout: function () { return 1; }, clearTimeout: function () {}, document: domGia.taiLieuGia(), __goi: goi, __tin: tin };
  g.window = g;
  g.api = function (m, a) {
    goi.push(m.split('.').pop());
    if (m === 'vagabond.qua_qr.qua_cho_quay') return o.loi ? Promise.reject(new Error('mất mạng')) : Promise.resolve(a.khach === 'KH-A' ? (o.qua || { ma: 'QGIA01', ten: '1 Khăn Giả', mon: [{ item_code: 'KHAN', ten: 'Khăn Giả', qty: 1, rate: 60000 }] }) : {});
    if (m === 'vagabond.khuyen_mai.xem_truoc') {
      var it = JSON.parse(a.items), kh = it.filter(function (x) { return x.item_code === 'KHAN'; })[0];
      if (a.ma && o.nem) return Promise.reject(new Error('không cộng dồn'));
      return Promise.resolve(a.ma && kh && !o.khongAp() ? { tong_giam: kh.rate, ap: [{ ma: 'KM1', ten: 'Quà', voucher: a.ma, giam: kh.rate }], them_mon: [] } : { tong_giam: 0, ap: [], them_mon: [] });
    }
    return Promise.reject(new Error('api lạ ' + m));
  };
  o.khongAp = o.khongAp || function () { return false; };
  g.toast = function (s) { tin.push(String(s)); }; g.h = g.money = String;
  g.posNguonThuc = function () { return 'Tại chỗ'; }; g.posQuay = { ma: 'TCV' };
  g.posDon = { khach_ma: 'KH-A', maVc: '', ctkm: [], combo: [], mon: [{ item_code: 'BANH', ten: 'Bánh Giả', qty: 1, rate: 100000 }], sdt: '' };
  vm.createContext(g);
  vm.runInContext(fs.readFileSync(path.join(BEP, '13-khuyen-mai.js'), 'utf8'), g);
  /* v1289: phép chọn dòng THẬT của 09-tinh-tien-quay.js. */
  vm.runInContext(/^function posDongCong[\s\S]*?\n\}/m.exec(fs.readFileSync(path.join(BEP, '09-tinh-tien-quay.js'), 'utf8'))[0], g);
  g.gio = function () { return g.posDon.mon.map(function (m) { return [m.item_code, m.qty, m.rate]; }); };
  return g;
}
var BANH = ['BANH', 1, 100000], KHAN = ['KHAN', 1, 60000];

(async function () {
  await ca('quét mã khi chưa đăng nhập: thấy tên quà và hạn, chưa nhận hộ ai', async function () {
    var t = await K.dungTrang({ san_sang: SS, toi: { ok: 0, ly_do: 'chua_dang_nhap' }, ['qua_qr.xem?ma=' + MA]: { ok: 1, qua: '1 Bánh Giả', han: '30/01/2027' } }, '?mo-qua=' + MA);
    bang('câu mời', chu(t.tl.querySelector('.cl-cau')), 'Quà của Quý khách: 1 Bánh Giả. Đăng nhập bằng số điện thoại để nhận, đến hết 30/01/2027.');
    bang('chưa gọi nhận', t.cac('qua_qr.nhan').length, 0);
  });
  await ca('đã đăng nhập: quà tự vào ví, một nút Dùng cho đơn kế tiếp, bấm gửi đúng mã; bấm lại được Để dùng sau', async function () {
    var chon = 0;
    var t = await K.dungTrang({ san_sang: SS, toi: function () { return toi(vi(chon)); }, cap_vi_tv: { ok: 1, moi: [] }, 'qua_qr.nhan': { ok: 1, cu: 0, qua: '1 Bánh Giả', ma: 'QGIA01', han: '30/01/2027', trang_thai: 'dung_duoc' },
      'qua_qr.chon': function (a) { chon = a.bat; return { ok: 1, chon: a.bat }; } }, '?mo-qua=' + MA);
    bang('nhận đúng mã, một lần', t.cac('qua_qr.nhan').map(function (x) { return x.a.ma; }), [MA]);
    bang('báo', chu(t.tim('trang-thai')).indexOf('Quý khách đã nhận quà 1 Bánh Giả') >= 0, true);
    var nut = t.tl.body.querySelectorAll('[data-chon]');
    bang('nút', nut.map(chu), ['Dùng cho đơn kế tiếp']);
    await nut[0].onclick(); await K.nghi(4);
    bang('gửi', t.cac('qua_qr.chon').map(function (x) { return x.a; }), [{ ma: 'QGIA01', bat: 1 }]);
    nut = t.tl.body.querySelectorAll('[data-chon]');
    bang('nút sau khi chọn', nut.map(chu), ['Để dùng sau']);
    await nut[0].onclick(); await K.nghi(4);
    bang('bỏ chọn', [t.cac('qua_qr.chon')[1].a.bat, chu(t.tl.body.querySelectorAll('[data-chon]')[0])], [0, 'Dùng cho đơn kế tiếp']);
  });
  await ca('vé quà: tên chương trình là cụm chữ có tên đọc được, vé khác giữ tên chữ thường; đủ món, mã, hạn, cuống vé; vé đã dùng thì mờ, không nút', async function () {
    var ve = [Object.assign(vi(0)[0], { hieu: 'cadeau' }), { ma: 'GIAM01', ten: 'Quà sinh nhật', trang_thai: 'dung_duoc', han: '30/01/2027', uu_dai: 'Giảm 10%', dieu_kien: 'Đơn từ 200.000đ' },
      Object.assign(vi(0)[0], { ma: 'QGIA02', hieu: 'la_lam', trang_thai: 'da_dung', ngay_dung: '02/01/2027' })];
    var t = await K.dungTrang({ san_sang: SS, toi: toi(ve), cap_vi_tv: { ok: 1, moi: [] } }, ''), v = t.tl.body.querySelectorAll('[data-vc]');
    var cum = v.map(function (x) { var c = x.querySelectorAll('.ten-ct')[0]; return c ? c.getAttribute('aria-label') : chu(x.querySelectorAll('.ve-ten')[0]); });
    bang('tên', cum, ['Le Petit Cadeau', 'Quà sinh nhật', 'Quà giả']);
    bang('vé quà đủ thông tin', ['1 Bánh Giả', 'QGIA01', 'Hạn 30/01/2027', 'Voucher', 'Dùng được'].filter(function (x) { return chu(v[0]).indexOf(x) < 0; }), []);
    bang('vé giảm giá đủ thông tin', ['Giảm 10%', 'Đơn từ 200.000đ', 'GIAM01'].filter(function (x) { return chu(v[1]).indexOf(x) < 0; }), []);
    bang('vé đã dùng', [v[2].classList.contains('mo'), v[2].querySelectorAll('[data-chon]').length, chu(v[2]).indexOf('Đã dùng ngày 02/01/2027') >= 0], [true, 0, true]);
  });
  await ca('quà đã có người khác nhận: vào ví, nói rõ, không có gì được thêm', async function () {
    var t = await K.dungTrang({ san_sang: SS, toi: toi([]), cap_vi_tv: { ok: 1, moi: [] }, 'qua_qr.nhan': { ok: 0, ly_do: 'qua_nguoi_khac' } }, '?mo-qua=' + MA);
    bang('câu', chu(t.tim('trang-thai')), 'Phần quà này đã có người nhận.');
  });
  await ca('mở trang thường: không gọi gì của quà QR', async function () {
    var t = await K.dungTrang({ san_sang: SS, toi: toi([]), cap_vi_tv: { ok: 1, moi: [] } }, '');
    bang('không gọi', t.goi.filter(function (x) { return /qua_qr/.test(x.ham); }).length, 0);
  });

  await ca('quầy: gắn khách là đủ, món quà vào giỏ theo giá bán và trừ đúng bằng đó; vẽ lại nhiều lần không thêm món thứ hai', async function () {
    var g = quay({});
    await g.posTinhKm(); await g.posTinhKm(); await g.posTinhKm();
    bang('giỏ', g.gio(), [BANH, KHAN]);
    bang('mã, tiền giảm', [g.posDon.maVc, g.posDon.kmKq.tong_giam], ['QGIA01', 60000]);
    bang('hỏi máy chủ một lần', g.__goi.filter(function (x) { return x === 'qua_cho_quay'; }).length, 1);
  });
  await ca('quầy: khách đang mua đúng món được tặng thì được thêm một phần, không mất phần nào khi gỡ khách', async function () {
    var g = quay({}); g.posDon.mon.push({ item_code: 'KHAN', ten: 'Khăn Giả', qty: 1, rate: 60000 });
    await g.posTinhKm();
    bang('hai phần, quà là dòng riêng', g.gio(), [BANH, KHAN, KHAN]);
    g.posDon.khach_ma = ''; await g.posTinhKm();
    bang('gỡ khách: còn đúng món khách mua', [g.gio(), g.posDon.maVc], [[BANH, KHAN], '']);
  });
  await ca('quầy: thu ngân đổi sang mã khác hay xoá mã thì món quà cũ rời giỏ, mã mới giữ nguyên, máy không tự áp lại quà', async function () {
    var g = quay({}); await g.posTinhKm(); g.posDon.maVc = 'MAKHAC'; await g.posTinhKm(); await g.posTinhKm();
    bang('đổi mã', [g.gio(), g.posDon.maVc], [[BANH], 'MAKHAC']);
    g = quay({}); g.posDon.mon.push({ item_code: 'KHAN', ten: 'Khăn Giả', qty: 1, rate: 60000 }); await g.posTinhKm(); g.posDon.maVc = ''; await g.posTinhKm(); await g.posTinhKm();
    bang('xoá mã, còn đúng món khách mua', [g.gio(), g.posDon.maVc], [[BANH, KHAN], '']);
  });
  await ca('quầy: đổi sang khách không có quà thì món quà rời giỏ', async function () {
    var g = quay({}); await g.posTinhKm(); g.posDon.khach_ma = 'KH-B'; await g.posTinhKm();
    bang('giỏ', [g.gio(), g.posDon.maVc], [[BANH], '']);
  });
  await ca('quầy: hoá đơn không còn đủ điều kiện, hoặc mã bị từ chối, thì máy tự rút món quà, không để tính tiền khách, không hỏi vòng', async function () {
    var ngung = false, g = quay({ khongAp: function () { return ngung; } });
    await g.posTinhKm(); ngung = true; g.posDon.mon[0].qty = 2; await g.posTinhKm(); await g.posTinhKm();
    bang('rút', [g.gio(), g.posDon.maVc], [[['BANH', 2, 100000]], '']);
    g = quay({ nem: 1 }); await g.posTinhKm(); await g.posTinhKm();
    bang('mã bị từ chối', [g.gio(), g.posDon.maVc, g.__goi.filter(function (x) { return x === 'qua_cho_quay'; }).length], [[BANH], '', 1]);
  });
  await ca('quầy: thu ngân bỏ mã thì không tự áp lại; hết hàng thì báo một lần; mất mạng thì vẫn bán', async function () {
    var g = quay({}); await g.posTinhKm(); g.posThoiQuaVi(); await g.posTinhKm();
    bang('bỏ', [g.gio(), g.posDon.maVc], [[BANH], '']);
    g = quay({ qua: { het: 1, ten: '1 Khăn Giả' } }); await g.posTinhKm(); g.posDon.quaVi.luc = 0; await g.posTinhKm();
    bang('hết hàng', [g.gio(), g.__tin.length], [[BANH], 1]);
    g = quay({ loi: 1 }); await g.posTinhKm();
    bang('mất mạng', [g.gio(), g.__tin.length], [[BANH], 0]);
  });
  await ca('phiếu chương trình: mở ra là đọc số liệu ngay, không phải bấm chip nào', async function () {
    var g = quay({}), hoi = [];
    require('./loc_gon_that.js')(g);
    g.posChipNut = function (t, n) { return '<span ' + t + '>' + n + '</span>'; }; g.num = String; g.go = g.scrKhuyenMai = function () {}; g.CFGBH = null;
    g.api = function (m, a) {
      if (m === 'vagabond.khuyen_mai.xem_ctkm') return Promise.resolve({ km: { name: 'KM1', ten: 'Quà', cach_thuc: 'Tang mon', cach_ma: 'Ma dung mot lan', qr_che_do: 'Mo phong', dong_mon: [], dong_bac: [] } });
      if (m === 'vagabond.qua_qr.so_lieu') { hoi.push(a.ctkm); return Promise.resolve({ cap: 7, nhan: 3, doi: 2, von_doi: 0, giu_ngan_sach: 0, ngoai_le: 0, cac_le: [] }); }
      return Promise.resolve({});
    };
    await g.kmSheetCtkm('KM1'); await K.nghi(6);
    bang('hỏi', hoi, ['KM1']);
    bang('số', /Đã phát7 phần/.test(chu(g.document.body.querySelector('#kmQrSo'))), true);
  });
  process.exit(hong ? 1 : 0);
})();
