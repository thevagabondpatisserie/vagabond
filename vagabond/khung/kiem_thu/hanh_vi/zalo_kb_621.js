/* Ca kiểm HÀNH VI v621: màn Tin Zalo tự động trong phân hệ Khách hàng.
 *
 * Nạp THẬT 58-crm.js cùng các hàm nền nó dùng vào DOM giả (cùng khuôn với
 * crm_614.js). Máy chủ giả trả đúng hình dạng vagabond/zalo_kich_ban.py và ghi
 * lại lời gọi; luật gửi, trần, hạn mức, đồng ý chạy thật ở
 * thu_zalo_kich_ban_621.py. Mỗi ca bấm đúng chuỗi thao tác của quản lý, không
 * gọi thêm hàm nội bộ nào "cho chắc".
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/zalo_kb_621.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KHUON = doc('15-khuon-danh-sach.js');
var KM = doc('13-khuyen-mai.js'), KHO = doc('03-kho-chung-tu.js'), TC = doc('02-trang-chu.js');
var MAN = doc('58-crm.js');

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
var HAM = ['h', 'money', 'today', 'vgbChuan', 'vgbKhop', 'anhMon', 'sheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut')])
  .concat(['dsccHang', 'dsCongCu', 'dsCongCuNoi', 'veBuoc'].map(function (t) { return layHam(KHUON, t); }))
  .concat(['var scanBarcode = function () { return Promise.resolve(null); };'])
  .concat([KHUON.match(/var DS_KY = [\s\S]*?\]\];/)[0]])
  .concat([layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg')]).join('\n');

var QL = ['Sales Manager'];
var SALES = ['Sales User'];
var P = 'vagabond.zalo_kich_ban.';

function dlMau(them) {
  var d = {
    sua: 1, ctkm: [{ name: 'KM-SN', ten: 'Quà sinh nhật 10%' }, { name: 'KM-QL', ten: 'Mời quay lại 50k' }],
    han_muc: { ok: 1, ngay: 5000, con_ngay: 4999, km_thang: 0, con_km_thang: 0, con_km_ngay: 0, km_thang_sau: 0 },
    ds: [
      { ma: 'sau_mua', ten: 'Cảm ơn sau mua hàng, báo điểm', giai_thich: 'Gửi một lần cho mỗi hoá đơn có tích điểm.', km: 0, bat: 1, san_sang: 1, ly_do: '',
        ma_mau: '659376', mau_trang_thai: 'Đã duyệt', mau_duyet: 1, mau_ly_do: '', mau_gia: '400', tham_so: [], so_ngay: 0, nhac_lai_ngay: 0, ctkm: '',
        han_ngay: 14, ten_uu_dai: '', dieu_kien: '', tran_ngay: 300, gio_tu: 8, gio_den: 20, ket_qua_luot: '10:05 29/10 Đã gửi 3 tin.',
        dem: { hom_nay: { 'Đã gửi': 3, 'Chờ gửi': 1 }, ba_muoi: { 'Đã gửi': 3 }, phi: 1200 } },
      { ma: 'sinh_nhat', ten: 'Chúc mừng sinh nhật kèm voucher', giai_thich: 'Gửi trước sinh nhật.', km: 1, bat: 0, san_sang: 0, ly_do: 'Kịch bản đang tắt.',
        ma_mau: '659377', mau_trang_thai: 'Đang chờ Zalo duyệt', mau_duyet: 0, mau_ly_do: '', mau_gia: '500', tham_so: [], so_ngay: 3, nhac_lai_ngay: 0, ctkm: '',
        /* v645: chữ ô số ngày do máy chủ trả (zalo_kich_ban._the). */ nhan_ngay: 'GỬI TRƯỚC SINH NHẬT (NGÀY)', goi_y_ngay: 'Để 0 là gửi đúng ngày sinh nhật.',
        han_ngay: 14, ten_uu_dai: '', dieu_kien: '', tran_ngay: 300, gio_tu: 8, gio_den: 20, ket_qua_luot: '', dem: {} },
      { ma: 'quay_lai', ten: 'Mời khách lâu chưa quay lại', giai_thich: 'Khách quá số ngày chưa mua.', km: 1, bat: 0, san_sang: 0, ly_do: 'Kịch bản đang tắt.',
        ma_mau: '659378', mau_trang_thai: 'Bị từ chối', mau_duyet: 0, mau_ly_do: 'Nội dung chưa rõ ràng', mau_gia: '500', tham_so: [], so_ngay: 60, nhac_lai_ngay: 120,
        nhan_ngay: 'KHÁCH CHƯA MUA BAO NHIÊU NGÀY THÌ GỬI', goi_y_ngay: 'Tính từ lần mua cuối, máy cập nhật mỗi đêm.', nhan_nhac: 'KHÔNG GỬI LẠI TRONG (NGÀY)',
        ctkm: 'KM-QL', han_ngay: 14, ten_uu_dai: '', dieu_kien: '', tran_ngay: 300, gio_tu: 8, gio_den: 20, ket_qua_luot: '', dem: {} }
    ]
  };
  Object.keys(them || {}).forEach(function (k) { d[k] = them[k]; });
  return d;
}

function dungMoi(vai, traLoi) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body;
  tai.body.children.push(khung);
  var goi = [], toastDs = [], hoi = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, isNaN: isNaN, parseInt: parseInt,
    navigator: {}, S: { roles: vai, stack: [] }, khMa: '',
    scrKhachChiTiet: function () { that._moKh = that.khMa; },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html) { khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; that._t = t; return khung; },
    go: function (fn) { return fn(); },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    baoTin: function (m, t) { toastDs.push('BAOTIN ' + t + '|' + m); },
    hoiCo: function (t, m) { hoi.push(t + '|' + m); return Promise.resolve(that._dongY !== false); },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var f = (traLoi || {})[duong.replace(P, '')];
      if (typeof f === 'function') { try { return Promise.resolve(f(ts)); } catch (e) { return Promise.reject(e); } }
      if (f !== undefined) return Promise.resolve(JSON.parse(JSON.stringify(f)));
      return Promise.resolve(dlMau());
    },
  };
  that.window = that;
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(MAN, that, { filename: '58-crm.js' });
  return { g: that, tai: tai, khung: khung, goi: goi, toast: toastDs, hoi: hoi };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
async function choDen(dk) { for (var i = 0; i < 80 && !dk(); i++) await new Promise(function (r) { setTimeout(r, 10); }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function sheet(m) { var ds = m.tai.body.children; return ds.length > 1 ? ds[ds.length - 1] : null; }
function bam(m, el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === P + t; }); }
function mot(el, chon) { return el.querySelectorAll(chon)[0]; }

(async function () {
  console.log('v621 Tin Zalo tự động: màn trong phân hệ Khách hàng');

  await ca('màn: ba thẻ kịch bản đúng trạng thái, mẫu, số đếm; hạn mức khuyến mãi 0 thì nói rõ; KHÔNG có ô soạn tin tự do', async function () {
    var m = dungMoi(QL);
    await m.g.scrCrmZalo();
    var t = chu(m.khung);
    bang('tiêu đề', m.g._t, 'Tin Zalo tự động');
    bang('ba thẻ', m.khung.querySelectorAll('[data-crmzlthe]').length, 3);
    dung('đang chạy', t.indexOf('Đang chạy') >= 0);
    dung('đang tắt', t.indexOf('Đang tắt') >= 0);
    dung('mẫu chờ duyệt hiện chữ', t.indexOf('Đang chờ Zalo duyệt') >= 0);
    dung('mẫu bị từ chối kèm lý do Zalo ghi', t.indexOf('Zalo ghi: Nội dung chưa rõ ràng') >= 0);
    var dem = mot(m.khung, '[data-crmzldem="sau_mua"]').querySelectorAll('b').map(function (b) { return chu(b); });
    bang('số đếm hôm nay: gửi, chờ, lỗi', dem, ['3', '1', '0']);
    dung('hạn mức 0 có câu giải thích', t.indexOf('Zalo chưa cấp hạn mức tin khuyến mãi') >= 0);
    dung('không có ô soạn tin', m.khung.querySelectorAll('textarea').length === 0);
    bang('hỏi máy chủ đúng một lần', goiTen(m, 'ds_kich_ban').length, 1);
  });

  /* v661 (anh Việt 15/11/2026): chip lọc và mức giảm trên thẻ, trên tấm cài đặt. */
  function dlUuDai() {
    var d = dlMau();
    d.ctkm = [{ name: 'KM-SN', ten: 'Quà sinh nhật 10%', muc_giam: 'Giảm 10%, tối đa 70.000đ' }, { name: 'KM-QL', ten: 'Mời quay lại 50k', muc_giam: 'Giảm 50.000đ, hoá đơn từ 300.000đ' }];
    d.ds[1].can_ctkm = 1;
    d.ds[2].can_ctkm = 1; d.ds[2].ten_ctkm = 'Mời quay lại 50k'; d.ds[2].muc_giam = 'Giảm 50.000đ, hoá đơn từ 300.000đ';
    d.ds.push({ ma: 'nhac_dip', ten: 'Nhắc dịp sắp tới', giai_thich: 'Nhắc trước ngày khách đã lưu.', km: 1, bat: 1, san_sang: 0, ly_do: 'Mẫu chưa được Zalo duyệt',
      ma_mau: '', mau_trang_thai: 'Chưa kiểm', mau_duyet: 0, can_ctkm: 1, ctkm: 'KM-SN', ten_ctkm: 'Quà sinh nhật 10%', muc_giam: 'Giảm 10%, tối đa 70.000đ',
      han_ngay: 12, tran_ngay: 100, gio_tu: 8, gio_den: 20, dem: {} });
    return d;
  }
  function chipLoc(m) { return m.khung.querySelectorAll('[data-dscc]').map(function (c) { return chu(c).replace(/\s+/g, ' ').trim(); }); }

  await ca('v661 chip lọc: Tất cả, Đang chạy, Cần xử lý, Đang tắt, Có ưu đãi kèm số; bấm chip chỉ còn thẻ khớp và KHÔNG hỏi lại máy chủ; lọc hết thẻ thì tự về Tất cả', async function () {
    var m = dungMoi(QL, { ds_kich_ban: dlUuDai() });
    await m.g.scrCrmZalo();
    bang('năm chip kèm số', chipLoc(m), ['Tất cả 4', 'Đang chạy 1', 'Cần xử lý 1', 'Đang tắt 2', 'Có ưu đãi 3']);
    bang('đủ bốn thẻ', m.khung.querySelectorAll('[data-crmzlthe]').length, 4);
    bam(m, mot(m.khung, '[data-dscc="chang|can"]'));
    bang('chỉ còn thẻ cần xử lý', m.khung.querySelectorAll('[data-crmzlthe]').map(function (x) { return x.getAttribute('data-crmzlthe'); }), ['nhac_dip']);
    dung('nói đang xem mấy trên mấy', chu(m.khung).indexOf('Đang xem 1 trên 4 kịch bản') >= 0);
    bam(m, mot(m.khung, '[data-dscc="chang|km"]'));
    bang('có ưu đãi: ba thẻ', m.khung.querySelectorAll('[data-crmzlthe]').length, 3);
    bang('không hỏi lại máy chủ khi đổi chip', goiTen(m, 'ds_kich_ban').length, 1);
    bam(m, mot(m.khung, '[data-dscc="chang|can"]'));
    var d2 = dlUuDai(); d2.ds[3].san_sang = 1;
    await m.g.scrCrmZalo(d2);
    bang('hết thẻ cần xử lý thì về Tất cả', m.khung.querySelectorAll('[data-crmzlthe]').length, 4);
  });

  await ca('v661 mức giảm trên thẻ: thẻ có chương trình ghi mức giảm, tên chương trình và nút Sửa mức giảm mở đúng chương trình; chưa chọn thì báo và có nút Chọn chương trình; tin chăm sóc không có khối ưu đãi', async function () {
    var m = dungMoi(QL, { ds_kich_ban: dlUuDai() });
    var mo = [];
    m.g.kmSheetCtkm = function (ma) { mo.push(ma); };
    await m.g.scrCrmZalo();
    dung('tin chăm sóc không có khối ưu đãi', !mot(m.khung, '[data-crmzlud="sau_mua"]'));
    var ql = chu(mot(m.khung, '[data-crmzlud="quay_lai"]'));
    dung('ghi mức giảm', ql.indexOf('Giảm 50.000đ, hoá đơn từ 300.000đ') >= 0);
    dung('ghi tên chương trình và hạn voucher', ql.indexOf('Chương trình: Mời quay lại 50k') >= 0 && ql.indexOf('voucher dùng trong 14 ngày') >= 0);
    var sn = mot(m.khung, '[data-crmzlud="sinh_nhat"]');
    dung('chưa chọn chương trình thì nói rõ', chu(sn).indexOf('Chưa chọn chương trình phát voucher') >= 0);
    dung('có nút Chọn chương trình mở cài đặt', !!sn.querySelector('[data-crmzlcd="sinh_nhat"]') && !sn.querySelector('[data-crmzlgiam]'));
    bam(m, mot(m.khung, '[data-crmzlud="nhac_dip"]').querySelector('[data-crmzlgiam]'));
    bang('Sửa mức giảm mở đúng chương trình', mo, ['KM-SN']);
    var x = dungMoi(SALES, { ds_kich_ban: (function () { var d = dlUuDai(); d.sua = 0; return d; })() });
    await x.g.scrCrmZalo();
    dung('vai chỉ xem vẫn thấy mức giảm', chu(mot(x.khung, '[data-crmzlud="quay_lai"]')).indexOf('Giảm 50.000đ') >= 0);
    bang('vai chỉ xem không có nút sửa mức giảm', x.khung.querySelectorAll('[data-crmzlgiam]').length, 0);
  });

  await ca('v661 tấm cài đặt: chia ba mục, đổi chip chương trình thì dòng Mức giảm đang áp đổi theo, nút Sửa mức giảm mở đúng chương trình vừa chọn', async function () {
    var m = dungMoi(QL, { ds_kich_ban: dlUuDai() });
    var mo = [];
    m.g.kmSheetCtkm = function (ma) { mo.push(ma); };
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlthe="quay_lai"]').querySelectorAll('[data-crmzlcd]')[0]);
    var sh = sheet(m);
    bang('ba mục', sh.querySelectorAll('[data-crmzlmuc]').map(function (x) { return chu(x); }), ['Mẫu tin và lúc gửi', 'Ưu đãi trong tin', 'Giới hạn gửi']);
    dung('mức giảm của chương trình đang chọn', chu(mot(sh, '[data-crmzlmg]')).indexOf('Giảm 50.000đ, hoá đơn từ 300.000đ') >= 0);
    bam(m, mot(sh, '[data-crmzlkm="KM-SN"]'));
    sh = sheet(m);
    dung('đổi chip thì mức giảm đổi theo', chu(mot(sh, '[data-crmzlmg]')).indexOf('Giảm 10%, tối đa 70.000đ') >= 0);
    bam(m, mot(sh, '[data-crmzlmg]').querySelector('[data-crmzlgiam]'));
    bang('mở đúng chương trình vừa chọn', mo, ['KM-SN']);
    bang('chưa lưu gì lên máy chủ', goiTen(m, 'luu_kich_ban').length, 0);
  });

  await ca('vai chỉ xem: không công tắc, không Cài đặt, không Gửi thử; vẫn xem được tin đã gửi', async function () {
    var m = dungMoi(SALES, { ds_kich_ban: dlMau({ sua: 0 }) });
    await m.g.scrCrmZalo();
    bang('không công tắc', m.khung.querySelectorAll('[data-crmzlbat]').length, 0);
    bang('không cài đặt', m.khung.querySelectorAll('[data-crmzlcd]').length, 0);
    bang('không gửi thử', m.khung.querySelectorAll('[data-crmzlthu]').length, 0);
    bang('vẫn có tin đã gửi', m.khung.querySelectorAll('[data-crmzltin]').length, 3);
    dung('có câu nói ai được sửa', chu(m.khung).indexOf('Chỉ Sales Manager và quản trị') >= 0);
  });

  await ca('bật công tắc: hỏi xác nhận nói rõ máy sẽ gửi tin thật; đồng ý thì lưu bat=1; bấm Thôi thì không gọi máy chủ', async function () {
    var m = dungMoi(QL);
    await m.g.scrCrmZalo();
    m.g._dongY = false;
    bam(m, mot(m.khung, '[data-crmzlbat="sinh_nhat"]'));
    await choDen(function () { return m.hoi.length; });
    bang('Thôi: không lưu', goiTen(m, 'luu_kich_ban').length, 0);
    dung('câu hỏi nói phát voucher và trần', m.hoi[0].indexOf('phát voucher') >= 0 && m.hoi[0].indexOf('300 tin mỗi ngày') >= 0);
    dung('mẫu chưa duyệt thì nói máy chờ', m.hoi[0].indexOf('chưa được Zalo duyệt') >= 0);
    m.g._dongY = true;
    bam(m, mot(m.khung, '[data-crmzlbat="sinh_nhat"]'));
    await choDen(function () { return goiTen(m, 'luu_kich_ban').length; });
    var g = goiTen(m, 'luu_kich_ban')[0].ts;
    bang('lưu đúng kịch bản và bật', [g.ma, JSON.parse(g.dat)], ['sinh_nhat', { bat: 1 }]);
  });

  await ca('tắt công tắc: không hỏi, lưu bat=0', async function () {
    var m = dungMoi(QL);
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlbat="sau_mua"]'));
    await choDen(function () { return goiTen(m, 'luu_kich_ban').length; });
    bang('không hỏi', m.hoi.length, 0);
    bang('tắt', JSON.parse(goiTen(m, 'luu_kich_ban')[0].ts.dat), { bat: 0 });
  });

  await ca('cài đặt sinh nhật: chọn chương trình không làm mất số vừa gõ; lưu gửi đủ ô, đúng chương trình', async function () {
    var m = dungMoi(QL);
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlcd="sinh_nhat"]'));
    var sh = sheet(m);
    dung('có ô số ngày trước sinh nhật', chu(sh).indexOf('GỬI TRƯỚC SINH NHẬT') >= 0);
    dung('không có ô không gửi lại (chỉ của quay lại)', !mot(sh, '#crmZlNhac'));
    mot(sh, '#crmZlTran').value = '150';
    mot(sh, '#crmZlNgay').value = '5';
    bam(m, mot(sh, '[data-crmzlkm="KM-SN"]'));
    bang('số vừa gõ còn nguyên', [mot(sheet(m), '#crmZlTran').value, mot(sheet(m), '#crmZlNgay').value], ['150', '5']);
    mot(sheet(m), '#crmZlTenUd').value = 'Quà sinh nhật';
    bam(m, mot(sheet(m), '[data-crmzlluu]'));
    await choDen(function () { return goiTen(m, 'luu_kich_ban').length; });
    var dat = JSON.parse(goiTen(m, 'luu_kich_ban')[0].ts.dat);
    bang('ô lưu', [dat.ctkm, dat.tran_ngay, dat.so_ngay, dat.ten_uu_dai, dat.ma_mau, dat.gio_tu, dat.gio_den],
      ['KM-SN', '150', '5', 'Quà sinh nhật', '659377', '8', '20']);
  });

  await ca('PR517 Codex: hơn 8 chương trình thì hiện thẻ chọn, mở tấm có ô tìm; gõ tìm, chọn, số vừa gõ còn nguyên, lưu đúng chương trình', async function () {
    /* Tái hiện finding Codex trên 5ed80e8: 12 chương trình đổ thành 12 chip,
       không có ô tìm (AGENTS.md mục 2b.2: hơn 8 lựa chọn phải mở tấm có ô tìm). */
    var nhieu = [];
    for (var i = 1; i <= 12; i++) nhieu.push({ name: 'KM-' + i, ten: 'Chương trình ' + i, phu: 'Đến hết 30/11/2026' });
    nhieu.push({ name: 'KM-SN', ten: 'Quà sinh nhật 10%', phu: 'Không giới hạn ngày' });
    var m = dungMoi(QL, { ds_kich_ban: dlMau({ ctkm: nhieu }) });
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlcd="sinh_nhat"]'));
    var sh = sheet(m);
    bang('không đổ chip', sh.querySelectorAll('[data-crmzlkm]').length, 0);
    var the = mot(sh, '[data-crmzlkmchon]');
    dung('có thẻ chọn', !!the);
    dung('thẻ mời chọn khi chưa chọn', chu(the).indexOf('Chọn chương trình') >= 0);
    mot(sh, '#crmZlTran').value = '120';
    bam(m, the);
    var tam = sheet(m);
    var o = mot(tam, 'input');
    dung('tấm có ô tìm', !!o);
    bang('tấm liệt kê đủ', tam.querySelectorAll('.shi').length, 13);
    o.value = 'sinh nhat';
    o.oninput();
    var hang = tam.querySelectorAll('.shi');
    bang('gõ không dấu vẫn tìm ra', hang.map(function (x) { return chu(x).indexOf('Quà sinh nhật 10%') >= 0; }), [true]);
    bam(m, hang[0]);
    var sh2 = sheet(m);
    dung('thẻ hiện chương trình vừa chọn', chu(mot(sh2, '[data-crmzlkmchon]')).indexOf('Quà sinh nhật 10%') >= 0);
    bang('số vừa gõ còn nguyên', mot(sh2, '#crmZlTran').value, '120');
    bam(m, mot(sh2, '[data-crmzlluu]'));
    await choDen(function () { return goiTen(m, 'luu_kich_ban').length; });
    var dat = JSON.parse(goiTen(m, 'luu_kich_ban')[0].ts.dat);
    bang('lưu đúng', [dat.ctkm, dat.tran_ngay], ['KM-SN', '120']);
  });

  await ca('PR517: chương trình đã chọn không còn trong danh sách (hết hạn, đã tắt) thì nói rõ phải chọn lại', async function () {
    var m = dungMoi(QL);
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlcd="quay_lai"]'));
    dung('không cảnh báo khi còn', chu(sheet(m)).indexOf('chọn lại') < 0);
    var d = dlMau(); d.ds[2].ctkm = 'KM-CU';
    m = dungMoi(QL, { ds_kich_ban: d });
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlcd="quay_lai"]'));
    dung('có câu chọn lại', chu(sheet(m)).indexOf('đã hết hạn hoặc đã tắt, chọn lại') >= 0);
    dung('không hiện mã nội bộ', chu(sheet(m)).indexOf('KM-CU') < 0);
  });

  await ca('PR517 Codex vòng 12: chip chương trình gọn tối đa 16 ký tự, tên đầy đủ trong title; bấm chip vẫn lưu đúng chương trình', async function () {
    var d = dlMau(); d.ctkm = [{ name: 'QUA-CHAO-MUNG', ten: 'Quà chào mừng thành viên' }, { name: 'KM-SN', ten: 'Quà sinh nhật 10%' }, { name: 'KM-QL', ten: 'Mời quay lại 50k' }];
    var m = dungMoi(QL, { ds_kich_ban: d });
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlcd="quay_lai"]'));
    var chip = sheet(m).querySelectorAll('[data-crmzlkm]');
    bang('đủ ba chip', chip.length, 3);
    chip.forEach(function (c) { dung('chip "' + chu(c) + '" tối đa 16 ký tự', chu(c).trim().length <= 16); });
    var dai = mot(sheet(m), '[data-crmzlkm="QUA-CHAO-MUNG"]');
    bang('tên dài để trong title', dai.getAttribute('title'), 'Quà chào mừng thành viên');
    bang('tên ngắn giữ nguyên', chu(mot(sheet(m), '[data-crmzlkm="KM-QL"]')).trim(), 'Mời quay lại 50k');
    bam(m, dai);
    bam(m, mot(sheet(m), '[data-crmzlluu]'));
    await choDen(function () { return goiTen(m, 'luu_kich_ban').length; });
    bang('lưu đúng mã chương trình', JSON.parse(goiTen(m, 'luu_kich_ban')[0].ts.dat).ctkm, 'QUA-CHAO-MUNG');
  });

  await ca('PR517 Codex vòng 7: chương trình giới hạn đối tượng thì thẻ cài đặt nói rõ khách ngoài phạm vi được bỏ qua', async function () {
    var m = dungMoi(QL);
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlcd="quay_lai"]'));
    dung('mọi khách: không có câu đối tượng', !mot(sheet(m), '[data-crmzldt]'));
    var d = dlMau(); d.ctkm[1].doi_tuong = 'Chỉ áp cho khách hạng VOYAGER, khách khác được bỏ qua';
    m = dungMoi(QL, { ds_kich_ban: d });
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlcd="quay_lai"]'));
    var o = mot(sheet(m), '[data-crmzldt]');
    dung('có câu đối tượng', o && chu(o).indexOf('khách hạng VOYAGER, khách khác được bỏ qua, không phát mã') >= 0);
  });

  await ca('cài đặt sau mua: không có ô chương trình, voucher, số ngày', async function () {
    var m = dungMoi(QL);
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlcd="sau_mua"]'));
    var sh = sheet(m);
    bang('không ô voucher', [!!mot(sh, '#crmZlHan'), !!mot(sh, '#crmZlNgay'), sh.querySelectorAll('[data-crmzlkm]').length], [false, false, 0]);
    bam(m, mot(sh, '[data-crmzlluu]'));
    await choDen(function () { return goiTen(m, 'luu_kich_ban').length; });
    var dat = JSON.parse(goiTen(m, 'luu_kich_ban')[0].ts.dat);
    bang('không gửi ô của tin khuyến mãi', [dat.ctkm, dat.so_ngay, dat.ten_uu_dai], [undefined, undefined, undefined]);
  });

  await ca('gửi thử: mẫu đã duyệt thì gửi đúng số đã gõ; mẫu chưa duyệt thì nút khoá', async function () {
    var m = dungMoi(QL, { gui_thu: { ok: 1, loi: '', sdt: '•••• 6556' } });
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlthu="sau_mua"]'));
    mot(sheet(m), '#crmZlSdt').value = '0901486556';
    bam(m, mot(sheet(m), '[data-crmzlgui]'));
    await choDen(function () { return goiTen(m, 'gui_thu').length; });
    bang('gửi', goiTen(m, 'gui_thu')[0].ts, { ma: 'sau_mua', sdt: '0901486556' });
    await choDen(function () { return m.toast.length; });
    dung('báo đã gửi', m.toast[m.toast.length - 1].indexOf('Đã gửi tin thử tới •••• 6556') >= 0);
    bam(m, mot(m.khung, '[data-crmzlthu="sinh_nhat"]'));
    var nut = mot(sheet(m), '[data-crmzlgui]');
    dung('nút khoá', nut.getAttribute('disabled') != null);
  });

  await ca('tin đã gửi: mở đúng kịch bản; chip Lỗi hỏi máy chủ lọc Lỗi; bấm dòng mở hồ sơ khách', async function () {
    var m = dungMoi(['Sales Manager', 'System Manager'], { ds_tin: function (ts) {
      return { ds: [{ kich_ban: 'sau_mua', khach: 'KH-1', ten_khach: 'Lan Anh', sdt: '•••• 6556', hoa_don: 'HDB-1', voucher: '', trang_thai: ts.trang_thai || 'Đã gửi',
        loi: ts.trang_thai === 'Lỗi' ? 'Số này chưa dùng Zalo (mã -118)' : '', luc: '2026-10-29 10:05:00' }], con_nua: 0 }; } });
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzltin="sau_mua"]'));
    await choDen(function () { return chu(m.khung).indexOf('Lan Anh') >= 0; });
    bang('đúng kịch bản', goiTen(m, 'ds_tin')[0].ts.ma, 'sau_mua');
    dung('dòng có hoá đơn', chu(m.khung).indexOf('HDB-1') >= 0);
    var nutLoi = m.khung.querySelectorAll('button').filter(function (b) { return chu(b).indexOf('Lỗi') >= 0; })[0];
    bam(m, nutLoi);
    await choDen(function () { return chu(m.khung).indexOf('mã -118') >= 0; });
    bang('lọc Lỗi', goiTen(m, 'ds_tin')[1].ts.trang_thai, 'Lỗi');
    dung('hiện lý do lỗi', chu(m.khung).indexOf('mã -118') >= 0);
    bam(m, mot(m.khung, '[data-crmzltinkh="KH-1"]'));
    bang('mở hồ sơ', m.g._moKh, 'KH-1');
  });

  await ca('PR517 Codex vòng 2: sổ tin có ô tìm (tên, số, hoá đơn, voucher); tìm hỏi máy chủ; mở kịch bản khác thì ô tìm trống', async function () {
    /* Tái hiện finding Codex trên 87c103b: màn sổ tin chỉ có chip trạng thái
       và nút tải thêm 50 dòng, không có ô tìm (AGENTS.md 2b.5). */
    var m = dungMoi(QL, { ds_tin: function (ts) {
      var ds = ts.tim ? [{ kich_ban: 'sau_mua', khach: 'KH-9', ten_khach: 'Bảo Ngọc', sdt: '•••• 1234', hoa_don: 'HDB-26-0012', voucher: '', trang_thai: 'Đã gửi', loi: '', luc: '2026-10-20 10:05:00' }]
        : [{ kich_ban: 'sau_mua', khach: 'KH-1', ten_khach: 'Lan Anh', sdt: '•••• 6556', hoa_don: 'HDB-1', voucher: '', trang_thai: 'Đã gửi', loi: '', luc: '2026-10-29 10:05:00' }];
      return { ds: ds, con_nua: ts.tim ? 0 : 1 }; } });
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzltin="sau_mua"]'));
    await choDen(function () { return chu(m.khung).indexOf('Lan Anh') >= 0; });
    var o = mot(m.khung, '#crmZlTinDsTim');
    dung('có ô tìm', !!o);
    dung('gợi ý nói tìm được gì', (o.getAttribute('placeholder') || '').indexOf('hoá đơn') >= 0);
    o.value = 'HDB-26-0012';
    o.dispatchEvent(dg.suKien('change', {}, o));
    await choDen(function () { return chu(m.khung).indexOf('Bảo Ngọc') >= 0; });
    var g = goiTen(m, 'ds_tin');
    bang('hỏi máy chủ đúng chữ tìm, từ đầu', [g[g.length - 1].ts.tim, g[g.length - 1].ts.bat_dau], ['HDB-26-0012', 0]);
    dung('ra dòng cũ chưa tải', chu(m.khung).indexOf('HDB-26-0012') >= 0);
    bang('ô tìm giữ chữ', mot(m.khung, '#crmZlTinDsTim').value, 'HDB-26-0012');
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzltin="sinh_nhat"]'));
    await choDen(function () { return goiTen(m, 'ds_tin').length >= 3; });
    var g2 = goiTen(m, 'ds_tin');
    bang('mở kịch bản khác: không tìm, không lọc', [g2[g2.length - 1].ts.ma, g2[g2.length - 1].ts.tim, g2[g2.length - 1].ts.trang_thai], ['sinh_nhat', '', '']);
  });

  await ca('PR517 Codex vòng 6: sổ tin có chip khoảng ngày và số đếm trên chip trạng thái; chọn ngày hỏi máy chủ; mở kịch bản khác thì về Mọi ngày', async function () {
    /* Tái hiện finding Codex trên 87c3551: chip trạng thái không có số đếm
       (dem: null), không có chip ngày (AGENTS.md mục 3). */
    var m = dungMoi(QL, { ds_tin: function (ts) {
      return { ds: [{ kich_ban: 'sau_mua', khach: 'KH-1', ten_khach: 'Lan Anh', sdt: '•••• 6556', hoa_don: 'HDB-1', voucher: '', trang_thai: 'Lỗi', loi: 'x', luc: '2026-10-29 10:05:00' }],
        con_nua: 0, dem: ts.ky === 'hom_nay' ? { 'Lỗi': 1, tat_ca: 1 } : { 'Lỗi': 4, 'Đã gửi': 12, tat_ca: 16 } }; } });
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzltin="sau_mua"]'));
    await choDen(function () { return chu(m.khung).indexOf('Lan Anh') >= 0; });
    var t = chu(m.khung);
    dung('chip Lỗi có số 4', /Lỗi\s*4/.test(t));
    dung('chip Tất cả có số 16', /Tất cả\s*16/.test(t));
    var hn = m.khung.querySelectorAll('[data-dscc]').filter(function (b) { return b.getAttribute('data-dscc') === 'ky|hom_nay'; })[0];
    dung('có chip Hôm nay', !!hn);
    bam(m, hn);
    await choDen(function () { var g = goiTen(m, 'ds_tin'); return g.length >= 2; });
    var g = goiTen(m, 'ds_tin');
    bang('hỏi máy chủ theo Hôm nay', [g[g.length - 1].ts.ky, g[g.length - 1].ts.bat_dau], ['hom_nay', 0]);
    await choDen(function () { return /Lỗi\s*1/.test(chu(m.khung)); });
    dung('số đếm đổi theo ngày', /Lỗi\s*1/.test(chu(m.khung)));
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzltin="sinh_nhat"]'));
    await choDen(function () { return goiTen(m, 'ds_tin').length >= 3; });
    var g2 = goiTen(m, 'ds_tin');
    bang('mở kịch bản khác: Mọi ngày', g2[g2.length - 1].ts.ky, '');
  });

  /* v886 (anh Việt 17/12/2026, Codex #844 P1): nút Xem trước của kịch bản Mời khách thêm ngày
     sinh. Mở màn thật, bấm nút trên thẻ qua trình xử lý của màn, đọc tấm hiện ra. */
  function dlXemTruoc() {
    var d = dlMau();
    d.ds.push({ ma: 'moi_sinh_nhat', ten: 'Mời khách thêm ngày sinh', giai_thich: 'Gửi khách đã đồng ý mà chưa có ngày sinh.', km: 0, bat: 0, san_sang: 0,
      ly_do: 'Kịch bản đang tắt.', ma_mau: '', mau_trang_thai: 'Chưa kiểm', mau_duyet: 0, xem_truoc: 1, nhac_lai_ngay: 180, nhan_nhac: 'KHÔNG GỬI LẠI TRONG (NGÀY)',
      tran_ngay: 200, gio_tu: 8, gio_den: 20, ket_qua_luot: '', dem: {} });
    return d;
  }
  var XT = { se_nhan: 880, so_ngay: 5, ten: 'Mời khách thêm ngày sinh', bat: 0,
    dong: ['1.000 khách đã đồng ý nhận tin Zalo mà chưa có ngày sinh.', '120 khách đã nhận lời mời trong 180 ngày qua, chưa gửi lại.', 'Sẽ nhận tin: 880 khách.'] };

  await ca('v886 Xem trước: chỉ thẻ có cờ máy chủ mới có nút; bấm trên thẻ gọi đúng hàm, tấm hiện số khách sẽ nhận và đúng câu máy chủ soạn, không lưu gì', async function () {
    var m = dungMoi(QL, { ds_kich_ban: dlXemTruoc(), xem_truoc_kich_ban: XT });
    await m.g.scrCrmZalo();
    bang('chỉ một nút Xem trước, đúng thẻ', m.khung.querySelectorAll('[data-crmzlxt]').map(function (b) { return b.getAttribute('data-crmzlxt'); }), ['moi_sinh_nhat']);
    bam(m, mot(m.khung, '[data-crmzlthe="moi_sinh_nhat"]').querySelector('[data-crmzlxt]'));
    await choDen(function () { return !!sheet(m); });
    bang('gọi đúng hàm và mã', goiTen(m, 'xem_truoc_kich_ban').map(function (x) { return x.ts; }), [{ ma: 'moi_sinh_nhat' }]);
    var t = chu(sheet(m));
    dung('số khách sẽ nhận', chu(mot(sheet(m), '[data-crmzlxtso]')).indexOf('880') >= 0 && t.indexOf('khách sẽ nhận tin') >= 0);
    XT.dong.forEach(function (d) { dung('có câu: ' + d, t.indexOf(d) >= 0); });
    dung('nói kịch bản đang tắt', t.indexOf('Kịch bản đang tắt') >= 0);
    bang('không lưu gì', goiTen(m, 'luu_kich_ban').length, 0);
    var x = dungMoi(SALES, { ds_kich_ban: (function () { var d = dlXemTruoc(); d.sua = 0; return d; })(), xem_truoc_kich_ban: XT });
    await x.g.scrCrmZalo();
    bang('vai chỉ xem vẫn có nút Xem trước', x.khung.querySelectorAll('[data-crmzlxt]').length, 1);
  });

  await ca('v886 Xem trước lỗi máy chủ: báo câu lỗi, không mở tấm', async function () {
    var m = dungMoi(QL, { ds_kich_ban: dlXemTruoc(), xem_truoc_kich_ban: function () { throw new Error('Kịch bản này chưa có phần xem trước.'); } });
    await m.g.scrCrmZalo();
    bam(m, mot(m.khung, '[data-crmzlxt]'));
    await choDen(function () { return m.toast.length > 0; });
    dung('báo lỗi', m.toast.join(' ').indexOf('chưa có phần xem trước') >= 0);
    dung('không mở tấm', !sheet(m));
  });

  await ca('đường vào: thẻ Tin Zalo tự động có trong phân hệ Khách hàng, đường dẫn tin-zalo-tu-dong mở màn này', async function () {
    var nhom = TC.slice(TC.indexOf("k: 'KHG'"), TC.indexOf("k: 'KHG'") + 600);
    dung('có trong danh sách khoá của phân hệ', /keys: \[[^\]]*'CRMZL'/.test(nhom));
    var duong = {}; vm.runInNewContext('var X = {' + TC.slice(TC.indexOf("'cai-dat-cuoi-ngay'"), TC.indexOf("'ton-kho'")) + '};', duong);
    bang('đường dẫn', duong.X['tin-zalo-tu-dong'], 'CRMZL');
    var mo = [];
    var g = { go: function (f) { mo.push(f); }, scrCrmZalo: function () { mo.push('ZL'); } };
    vm.runInNewContext("function moKey(k) {\n" + TC.slice(TC.indexOf("  if (k === 'CRMZL')"), TC.indexOf("  if (k === 'CRMZL')") + 50).split('\n')[0] + '\n}', g);
    g.moKey('CRMZL');
    bang('mở đúng màn', mo.length === 1 && mo[0] === g.scrCrmZalo, true);
  });

  console.log('\n' + ket.dat + ' ca đạt, ' + ket.hong + ' ca hỏng.');
  process.exit(ket.hong ? 1 : 0);
})();
