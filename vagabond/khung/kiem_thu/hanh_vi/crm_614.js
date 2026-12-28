/* Ca kiểm HÀNH VI v614: phân hệ Khách hàng (CRM) đợt 1.
 *
 * Anh Việt 27/10/2026 duyệt 8 màn mẫu. Nạp THẬT 58-crm.js cùng các hàm nền nó
 * dùng vào DOM giả. Máy chủ giả chỉ trả dữ liệu dựng sẵn và ghi lại lời gọi;
 * luật đồng ý, đối chứng, chốt danh sách chạy thật ở thu_crm_614.py. Mỗi ca bấm
 * đúng chuỗi thao tác của thu ngân, Sales hay quản lý, không gọi thêm hàm nội
 * bộ nào "cho chắc" (điều 15).
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/crm_614.js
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
var KM = doc('13-khuyen-mai.js'), KHO = doc('03-kho-chung-tu.js');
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
var HAM = ['h', 'money', 'today', 'vgbChuan', 'vgbKhop', 'anhMon'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut')])
  .concat(['dsccHang', 'dsCongCu', 'dsCongCuNoi', 'veBuoc'].map(function (t) { return layHam(KHUON, t); }))
  .concat(['var scanBarcode = function () { return Promise.resolve(null); };'])
  .concat([layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg')]).join('\n');

var SALES = ['Sales User'];
var QL = ['Sales Manager'];
var GD = ['Sales Manager', 'System Manager'];
var KHO_VAI = ['Stock User'];
var CAU = 'Dạ anh/chị có muốn tiệm báo món mới và ưu đãi dịp lễ qua Zalo hoặc gọi điện không ạ? Anh/chị đổi ý lúc nào cũng được.';
var KQ = ['Quan tâm', 'Đã đặt đơn', 'Không nghe máy', 'Hẹn gọi lại', 'Không muốn nhận tin nữa'];

function dongGoi() {
  return [
    { name: 'L1', chien_dich: 'CD-26-0001', ten_chien_dich: 'Giáng sinh 2026', khach: 'KH-1', ten_khach: 'Nguyễn Minh Anh', sdt: '0909 123 456',
      trang_thai: 'Chưa gọi', kenh_duoc: 'Gọi điện, Zalo', tin_zalo: 'Chào Nguyễn Minh Anh, tiệm có món mới', kich_ban: 'Dạ chào anh chị', mua_cuoi: '2025-12-20', nhom: 'Sắp rời đi', hang: 'Vàng' },
    { name: 'L2', chien_dich: 'CD-26-0001', ten_chien_dich: 'Giáng sinh 2026', khach: 'KH-2', ten_khach: 'Trần Hoàng Long', sdt: '0912345678',
      trang_thai: 'Chưa gọi', kenh_duoc: 'Zalo', tin_zalo: 'Chào Trần Hoàng Long', kich_ban: 'Dạ chào anh chị', nhom: 'Đã ngủ' },
    { name: 'L3', chien_dich: 'CD-26-0001', ten_chien_dich: 'Giáng sinh 2026', khach: 'KH-3', ten_khach: 'Lê Thu', sdt: '0987654321',
      trang_thai: 'Hẹn gọi lại', kenh_duoc: 'Gọi điện', ket_qua: 'Không nghe máy', lan_cuoi: '2026-10-27 10:12:00', kich_ban: 'Dạ chào anh chị' },
    { name: 'L4', chien_dich: 'CD-26-0002', ten_chien_dich: 'Tết 2027', khach: 'KH-4', ten_khach: 'Phạm Thu Hà', sdt: '0901111222',
      trang_thai: 'Đã xong', kenh_duoc: 'Gọi điện', ket_qua: 'Đã đặt đơn' },
  ];
}

function cdMau(them) {
  var c = { name: 'CD-26-0001', ten: 'Giáng sinh 2026', trang_thai: 'Nháp', loc: { nhom: ['Sắp rời đi'] }, bo_loc: '', mo_ta_loc: 'Nhóm Sắp rời đi',
    kenh_goi: 1, kenh_zalo: 0, ty_le_doi_chung: 10, mon: [], sales: [{ nguoi: 'a@x', ten: 'Loan Anh' }, { nguoi: 'b@x', ten: 'Sales 2' },
      { nguoi: 'c@x', ten: 'Sales 3' }, { nguoi: 'd@x', ten: 'Sales 4' }],
    kich_ban: 'Dạ chào anh chị, tiệm có món mới mùa Giáng sinh', noi_dung_zalo: '', ctkm: '', ma_uu_dai: '', han: '',
    kich_ban_duyet: 1, duoc_lap: 1, duoc_duyet: 0, ly_do_chua_chot: '',
    dong_chay: { trong_nhom: 4446, chua_dong_y: 3180, khong_quang_cao: 12, du_dieu_kien: 1254, doi_chung: 125, nhan: 1129, so_sales: 4 } };
  Object.keys(them || {}).forEach(function (k) { c[k] = them[k]; });
  return c;
}

function dungMoi(vai, traLoi) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body;
  tai.body.children.push(khung);
  var goi = [], toastDs = [], hoi = [], dongY = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, isNaN: isNaN, parseInt: parseInt,
    navigator: {}, S: { roles: vai, stack: [] }, khMa: '',
    /* Màn Chi tiết khách hàng (18-doi-chieu-may-in.js) không nạp: ghi lại mã khách được mở. */
    scrKhachChiTiet: function () { that._moKh = that.khMa; },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html) {
      khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; that._t = t; return khung;
    },
    go: function (fn) { return fn(); },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    baoTin: function (m, t) { toastDs.push('BAOTIN ' + t + '|' + m); },
    confirmSheet: function (t, m) { hoi.push(t + '|' + m); return Promise.resolve(that._dongY !== false); },
    hoiChon: function () { return Promise.resolve(that._chon || null); },
    hoiChonNhieu: function () { return Promise.resolve(that._chonNhieu || null); },
    vgbChonMon: function () { return Promise.resolve(that._mon || []); },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var f = (traLoi || {})[duong.replace('vagabond.crm.', '')];
      if (typeof f === 'function') { try { return Promise.resolve(f(ts)); } catch (e) { return Promise.reject(e); } }
      if (f !== undefined) return Promise.resolve(JSON.parse(JSON.stringify(f)));
      return Promise.resolve({ ok: 1, doi: 2, trang_thai: 'Đã xong' });
    },
  };
  that.window = that;
  require('./loc_gon_that.js')(that);
  require('./quyen_vao_gia.cjs')(that);
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(MAN, that, { filename: '58-crm.js' });
  return { g: that, tai: tai, khung: khung, goi: goi, toast: toastDs, hoi: hoi, dongY: dongY };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) {
  var x = JSON.stringify(a), y = JSON.stringify(b);
  if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y);
}
function tick() { return new Promise(function (r) { setTimeout(r, 5); }); }
async function choDen(dk) { for (var i = 0; i < 80 && !dk(); i++) await new Promise(function (r) { setTimeout(r, 25); }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function sheet(m) { var ds = m.tai.body.children; return ds.length > 1 ? ds[ds.length - 1] : null; }
function bam(m, el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.crm.' + t; }); }
function mot(el, chon) { return el.querySelectorAll(chon)[0]; }

(async function () {
  console.log('v614 Khách hàng (CRM): hỏi đồng ý, danh sách gọi, chiến dịch, hiệu quả');

  /* ------------------------------------------------ đồng ý ở quầy */

  await ca('quầy: dải nhắc chỉ hiện khi khách chưa được hỏi cả gọi điện lẫn Zalo', async function () {
    var m = dungMoi(SALES);
    var t = function (dy) { return m.g.crmTheHoi(dy); };
    dung('chưa hỏi: có dải và nút Hỏi khách', t({ co: 1, can_hoi: 1 }).indexOf('data-crmhoimo') >= 0 && t({ co: 1, can_hoi: 1 }).indexOf('Chưa hỏi khách nhận tin ưu đãi') >= 0);
    bang('đã hỏi rồi: không hiện', t({ co: 1, can_hoi: 0 }), '');
    bang('giỏ dùng chung: không hiện', t({ co: 0, khach: 'Khách lẻ' }), '');
    bang('chưa đọc được (lỗi mạng): không hiện, không chặn thu tiền', t(null), '');
  });

  await ca('tấm hỏi: đọc câu cho khách, bật Zalo, tắt gọi điện đang đồng ý thì ghi Từ chối, kênh chưa hỏi để nguyên', async function () {
    var m = dungMoi(SALES);
    var xong = [];
    m.g.crmSheetDongY('KH-1', 'Nguyễn Minh Anh', { co: 1, 'Zalo': 'Chưa hỏi', 'Gọi điện': 'Đồng ý', 'Email': 'Chưa hỏi', cau_hoi: CAU }, 'Quầy',
      function (kq) { xong.push(kq); });
    var sh = sheet(m), s = chu(sh);
    dung('có câu đọc nguyên văn', chu(mot(sh, '[data-crmcau]')).indexOf(CAU) >= 0);
    dung('có tên khách', s.indexOf('Nguyễn Minh Anh') >= 0);
    dung('dặn bấm ra ngoài là chưa hỏi', s.indexOf('khách vẫn là "chưa hỏi"') >= 0);
    var sw = function (k) { return mot(sh, '[data-crmsw="' + k + '"]'); };
    bang('công tắc theo trạng thái cũ', ['Zalo', 'Gọi điện', 'Email'].map(function (k) { return sw(k).getAttribute('aria-checked'); }), ['false', 'true', 'false']);
    bam(m, sw('Zalo'));
    bam(m, sw('Gọi điện'));
    bang('công tắc đổi', [sw('Zalo').getAttribute('aria-checked'), sw('Gọi điện').getAttribute('aria-checked')], ['true', 'false']);
    bam(m, mot(sh, '[data-crmluu]'));
    await choDen(function () { return goiTen(m, 'ghi_dong_y').length; });
    var g = goiTen(m, 'ghi_dong_y')[0].ts;
    bang('gọi đúng khách và nơi ghi', [g.khach, g.noi_ghi], ['KH-1', 'Quầy']);
    bang('Zalo đồng ý, gọi điện rút lại, Email không gửi', JSON.parse(g.dat), { 'Zalo': 'Đồng ý', 'Gọi điện': 'Từ chối' });
    await choDen(function () { return xong.length; });
    dung('đóng tấm và báo số kênh', sheet(m) === null && m.toast[0] === 'Đã ghi 2 kênh vào sổ đồng ý');
    bang('báo về cho quầy vẽ lại', xong.length, 1);
  });

  await ca('tấm hỏi: Khách từ chối hết ghi Từ chối cả ba kênh; bấm ra ngoài thì không ghi gì', async function () {
    var m = dungMoi(SALES);
    m.g.crmSheetDongY('KH-2', 'Long', { co: 1, cau_hoi: CAU }, 'Quầy');
    bam(m, mot(sheet(m), '[data-crmtuchoi]'));
    await choDen(function () { return goiTen(m, 'ghi_dong_y').length; });
    bang('ba kênh từ chối', JSON.parse(goiTen(m, 'ghi_dong_y')[0].ts.dat), { 'Zalo': 'Từ chối', 'Gọi điện': 'Từ chối', 'Email': 'Từ chối' });
    var m2 = dungMoi(SALES);
    var ov = m2.g.crmSheetDongY('KH-2', 'Long', { co: 1, cau_hoi: CAU }, 'Quầy');
    bam(m2, ov);
    dung('đóng tấm', sheet(m2) === null);
    bang('không gọi máy chủ', m2.goi.length, 0);
  });

  await ca('tấm hỏi: bật hết rồi Lưu khi khách chưa hỏi gì gửi đủ ba Đồng ý; không bật gì thì không tự ghi Từ chối', async function () {
    var m = dungMoi(SALES);
    m.g.crmSheetDongY('KH-3', 'Thu', { co: 1 }, 'Hồ sơ khách');
    var sh = sheet(m);
    bam(m, mot(sh, '[data-crmluu]'));
    await choDen(function () { return goiTen(m, 'ghi_dong_y').length; });
    bang('im lặng không thành từ chối', JSON.parse(goiTen(m, 'ghi_dong_y')[0].ts.dat), {});
    bang('nơi ghi hồ sơ', goiTen(m, 'ghi_dong_y')[0].ts.noi_ghi, 'Hồ sơ khách');
    var m2 = dungMoi(SALES);
    m2.g.crmSheetDongY('KH-3', 'Thu', { co: 1 }, 'Quầy');
    var s2 = sheet(m2);
    ['Zalo', 'Gọi điện', 'Email'].forEach(function (k) { bam(m2, mot(s2, '[data-crmsw="' + k + '"]')); });
    bam(m2, mot(s2, '[data-crmluu]'));
    await choDen(function () { return goiTen(m2, 'ghi_dong_y').length; });
    bang('ba kênh đồng ý', JSON.parse(goiTen(m2, 'ghi_dong_y')[0].ts.dat), { 'Zalo': 'Đồng ý', 'Gọi điện': 'Đồng ý', 'Email': 'Đồng ý' });
  });

  await ca('tấm hỏi: máy chủ từ chối thì báo đúng câu, tấm vẫn mở để bấm lại', async function () {
    var m = dungMoi(SALES, { ghi_dong_y: function () { throw new Error('Tài khoản của bạn chưa được ghi đồng ý nhận tin.'); } });
    m.g.crmSheetDongY('KH-1', 'Minh Anh', { co: 1 }, 'Quầy');
    var sh = sheet(m);
    bam(m, mot(sh, '[data-crmtuchoi]'));
    await choDen(function () { return m.toast.length; });
    dung('báo câu máy chủ: ' + m.toast[0], m.toast[0].indexOf('chưa được ghi đồng ý') >= 0);
    dung('tấm còn', sheet(m) === sh);
  });

  /* ------------------------------------------------ danh sách gọi */

  async function moGoi(vai) {
    var m = dungMoi(vai || SALES, { ds_goi_cua_toi: { dong: dongGoi(), ket_qua: KQ } });
    vm.runInNewContext('crmGoiTt = "Chưa gọi"; crmGoiCd = ""; crmGoiTim = "";', m.g);
    await m.g.scrCrmGoi();
    await tick();
    return m;
  }
  function dongHien(m) { return m.khung.querySelectorAll('[data-crmdong]').map(function (x) { return x.getAttribute('data-crmdong'); }); }

  await ca('danh sách gọi: mặc định khách Chưa gọi, chip có đếm, tiến độ từng chiến dịch, nút theo kênh khách đồng ý', async function () {
    var m = await moGoi();
    bang('tiêu đề', m.g._t, 'Danh sách gọi của tôi');
    bang('hỏi máy chủ một lần', goiTen(m, 'ds_goi_cua_toi').length, 1);
    bang('chỉ khách chưa gọi', dongHien(m), ['L1', 'L2']);
    var chip = m.khung.querySelectorAll('[data-dscc]').map(function (x) { return x.getAttribute('data-dscc') + '=' + chu(x); });
    bang('chip trạng thái và chiến dịch có đếm', chip, ['chang|=Tất cả 4', 'chang|Chưa gọi=Chưa gọi 2', 'chang|Hẹn gọi lại=Hẹn gọi lại 1',
      'chang|Đã xong=Đã xong 1', 'cd|=Mọi chiến dịch 4', 'cd|CD-26-0001=Giáng sinh 2026 3', 'cd|CD-26-0002=Tết 2027 1']);
    dung('tiến độ', chu(mot(m.khung, '[data-crmcd="CD-26-0001"]')).indexOf('Đã gọi 1 / 3') >= 0);
    var l1 = mot(m.khung, '[data-crmdong="L1"]'), l2 = mot(m.khung, '[data-crmdong="L2"]');
    bang('L1 đồng ý cả hai: Gọi số không dấu cách', mot(l1, '[data-crmgoi]').getAttribute('href'), 'tel:0909123456');
    dung('L1 có Chép tin', !!mot(l1, '[data-crmchep]'));
    dung('L2 chỉ đồng ý Zalo: không có nút Gọi', !mot(l2, '[data-crmgoi]') && !!mot(l2, '[data-crmchep]'));
    dung('dòng nêu nhóm, ngày mua, kênh', chu(l1).indexOf('Mua lần cuối 20/12/2025 · Sắp rời đi · đồng ý: Gọi điện, Zalo') >= 0);
    dung('nhắc luật từ chối', chu(m.khung).indexOf('ghi ngay vào Sổ đồng ý') >= 0);
  });

  await ca('danh sách gọi: bấm chip Hẹn gọi lại, chip chiến dịch, gõ số có dấu cách; không hỏi lại máy chủ', async function () {
    var m = await moGoi();
    bam(m, mot(m.khung, '[data-dscc="chang|Hẹn gọi lại"]'));
    bang('hẹn gọi lại', dongHien(m), ['L3']);
    var s3 = chu(mot(m.khung, '[data-crmdong="L3"]')); dung('lần trước: ' + s3, s3.indexOf('Lần trước:') >= 0 && s3.indexOf('Không nghe máy') >= 0 && s3.indexOf('lúc 10:12 27/10') >= 0);
    bam(m, mot(m.khung, '[data-dscc="chang|"]'));
    bam(m, mot(m.khung, '[data-dscc="cd|CD-26-0002"]'));
    bang('một chiến dịch', dongHien(m), ['L4']);
    bam(m, mot(m.khung, '[data-dscc="cd|"]'));
    var o = m.tai.getElementById('crmGoiDsTim');
    o.value = '909 123';
    o.dispatchEvent(dg.suKien('change', {}, o));
    bang('tìm số có dấu cách', dongHien(m), ['L1']);
    dung('thanh đang tìm', chu(mot(m.khung, '[data-crmgoiloc]')).indexOf('1 khách') >= 0);
    o = m.tai.getElementById('crmGoiDsTim');
    o.value = 'tran hoang';
    o.dispatchEvent(dg.suKien('change', {}, o));
    bang('tìm tên không dấu', dongHien(m), ['L2']);
    bang('không hỏi lại máy chủ', goiTen(m, 'ds_goi_cua_toi').length, 1);
  });

  await ca('kết quả gọi: chưa chọn thì không gửi; chọn Không muốn nhận tin nữa gửi đúng tham số, dòng rời nhóm Chưa gọi', async function () {
    var m = await moGoi();
    bam(m, mot(mot(m.khung, '[data-crmdong="L1"]'), '[data-crmkq]'));
    var sh = sheet(m);
    bang('năm kết quả', sh.querySelectorAll('[data-crmkqc]').map(chu), KQ);
    bam(m, mot(sh, '[data-crmkqluu]'));
    await tick();
    bang('chưa chọn: không gửi', goiTen(m, 'ghi_ket_qua').length, 0);
    dung('nhắc chọn', m.toast[0] === 'Chọn một kết quả trước.');
    bam(m, mot(sh, '[data-crmkqc="Không muốn nhận tin nữa"]'));
    mot(sh, '#crmKqGhi').value = '  khách bảo đừng gọi  ';
    bam(m, mot(sh, '[data-crmkqluu]'));
    await choDen(function () { return goiTen(m, 'ghi_ket_qua').length; });
    await tick();
    bang('gửi', goiTen(m, 'ghi_ket_qua')[0].ts, { name: 'L1', ket_qua: 'Không muốn nhận tin nữa', ghi_chu: 'khách bảo đừng gọi' });
    dung('báo khách bị loại', m.toast[m.toast.length - 1].indexOf('không được gọi hay nhắn quảng cáo nữa') >= 0);
    bang('L1 rời nhóm Chưa gọi', dongHien(m), ['L2']);
    bang('vẽ lại không hỏi máy chủ', goiTen(m, 'ds_goi_cua_toi').length, 1);
  });

  await ca('Chép tin: chép đúng tin của khách; trình duyệt không cho chép thì hiện tin để chép tay', async function () {
    var m = await moGoi();
    var chep = [];
    m.g.navigator.clipboard = { writeText: function (t) { chep.push(t); return Promise.resolve(); } };
    bam(m, mot(mot(m.khung, '[data-crmdong="L2"]'), '[data-crmchep]'));
    await tick();
    bang('chép tin L2', chep, ['Chào Trần Hoàng Long']);
    dung('báo mở Zalo dán', m.toast[0].indexOf('Đã chép tin cho Trần Hoàng Long') === 0);
    var m2 = await moGoi();
    bam(m2, mot(mot(m2.khung, '[data-crmdong="L1"]'), '[data-crmchep]'));
    dung('hiện tin chép tay', m2.toast[0].indexOf('BAOTIN Chép tin này gửi khách|Chào Nguyễn Minh Anh') === 0);
  });

  await ca('không có quyền: không hỏi máy chủ, nói rõ ai dùng được', async function () {
    var m = dungMoi(KHO_VAI);
    await m.g.scrCrmGoi();
    await m.g.scrCrmNhom();
    await m.g.scrCrmDongY();
    await m.g.scrCrmCdDs();
    bang('không gọi', m.goi.length, 0);
    dung('câu khoá', chu(m.khung).indexOf('chỉ mở cho Sales, quản lý cửa hàng và Marketing') >= 0);
    dung('Sales User có quyền', dungMoi(SALES).g.coQuyenCrm() && !dungMoi(SALES).g.crmCoLap());
    dung('Sales Manager lập được', dungMoi(QL).g.crmCoLap());
  });

  /* ------------------------------------------------ chiến dịch */

  async function moCd(vai, cd, them) {
    var tl = Object.assign({ doc_chien_dich: cd, chot_chien_dich: cdMau({ trang_thai: 'Đang chạy', ngay_chot: '2026-10-27 15:00:00' }) }, them || {});
    var m = dungMoi(vai || QL, tl);
    await m.g.scrCrmCd(cd ? cd.name : '');
    await tick();
    return m;
  }

  await ca('chiến dịch nháp: khung Ai sẽ được liên hệ hiện đúng số máy chủ tính (4.446 -> 1.129)', async function () {
    var m = await moCd(QL, cdMau());
    var dc = m.khung.querySelectorAll('[data-crmdcd]').map(function (x) { return x.getAttribute('data-crmdcd') + '=' + chu(x); });
    bang('năm dòng', dc, ['tong=Trong nhóm4.446', 'loai=Loại: chưa đồng ý kênh đã chọn− 3.180',
      'loai=Loại: trong Danh sách không quảng cáo− 12', 'dc=Đối chứng 10%: giữ lại, không liên hệ125', 'ok=Chia cho 4 Sales1.129']);
    dung('nói rõ đối chứng ngẫu nhiên và khoá', chu(m.khung).indexOf('Máy chọn đối chứng ngẫu nhiên và khoá cố định lúc chốt') >= 0);
    /* v617 đợt 2: Zalo OA thành một kênh chọn được, có dòng giải thích. */
    dung('có chip Zalo OA', !!mot(m.khung, '[data-crmcdk="oa"]'));
    dung('kênh nào cũng có một dòng giải thích', chu(mot(m.khung, '[data-crmcdkenhgiai]')).indexOf('Máy gửi tin Truyền thông qua OA') >= 0);
  });

  await ca('chốt: còn lý do thì nút khoá, bấm không gọi máy chủ; hết lý do thì hỏi xác nhận kèm số rồi chốt', async function () {
    var m = await moCd(QL, cdMau({ kich_ban_duyet: 0, ly_do_chua_chot: 'Kịch bản gọi chưa được duyệt. Nhờ giám đốc duyệt rồi chốt.' }));
    var nut = mot(m.khung, '[data-crmcdchot]');
    dung('nút khoá', nut.hasAttribute('disabled'));
    dung('nói lý do', chu(mot(m.khung, '[data-crmlydo]')).indexOf('Kịch bản gọi chưa được duyệt') === 0);
    dung('Sales Manager không thấy nút Duyệt', !mot(m.khung, '[data-crmcdduyet]'));
    bam(m, nut);
    await tick();
    bang('không gọi chốt', goiTen(m, 'chot_chien_dich').length, 0);
    bang('không hỏi xác nhận', m.hoi.length, 0);

    var m2 = await moCd(QL, cdMau());
    bam(m2, mot(m2.khung, '[data-crmcdchot]'));
    await choDen(function () { return goiTen(m2, 'chot_chien_dich').length; });
    dung('hỏi kèm số: ' + m2.hoi[0], m2.hoi[0] === 'Chốt danh sách?|Máy giữ 125 khách làm đối chứng và chia 1.129 khách cho 4 Sales. Sau khi chốt, danh sách không đổi nữa.');
    bang('chốt đúng chiến dịch', goiTen(m2, 'chot_chien_dich')[0].ts, { name: 'CD-26-0001' });
    await tick();
    dung('sau chốt: khoá, có Xem hiệu quả, hết nút chốt', !mot(m2.khung, '[data-crmcdchot]') && !!mot(m2.khung, '[data-crmcdhq]'));

    var m3 = await moCd(QL, cdMau());
    m3.g._dongY = false;
    bam(m3, mot(m3.khung, '[data-crmcdchot]'));
    await tick(); await tick();
    bang('bấm Không ở hộp xác nhận: không chốt', goiTen(m3, 'chot_chien_dich').length, 0);
  });

  await ca('đã chốt: mọi ô khoá, không còn Lưu, Chốt, Thêm Sales; bấm ô khoá không gọi gì', async function () {
    var m = await moCd(QL, cdMau({ trang_thai: 'Đang chạy', ngay_chot: '2026-10-27 15:00:00' }));
    dung('ô tên khoá', mot(m.khung, '#crmCdTen').hasAttribute('disabled'));
    dung('kịch bản khoá', mot(m.khung, '#crmCdKb').hasAttribute('disabled'));
    dung('không Lưu, Chốt, Thêm Sales, Thêm món', !mot(m.khung, '[data-crmcdluu]') && !mot(m.khung, '[data-crmcdchot]') &&
      !mot(m.khung, '[data-crmcdsl]') && !mot(m.khung, '[data-crmcdmon]') && !mot(m.khung, '[data-crmcdk]'));
    dung('nói danh sách đã khoá', chu(m.khung).indexOf('Danh sách đã khoá, không đổi theo nhóm chạy đêm') >= 0);
    dung('có Kết thúc cho người lập', !!mot(m.khung, '[data-crmcdkt]'));
    var truoc = m.goi.length;
    bam(m, mot(m.khung, '[data-crmcdloc]'));
    await tick();
    bang('nút nhóm khoá không gọi', m.goi.length, truoc);
    var m2 = await moCd(SALES, cdMau({ trang_thai: 'Đang chạy', duoc_lap: 0 }));
    dung('Sales không có Kết thúc', !mot(m2.khung, '[data-crmcdkt]'));
  });

  await ca('giám đốc duyệt kịch bản: chỉ System Manager thấy nút, bấm gọi đúng hàm', async function () {
    var m = await moCd(GD, cdMau({ kich_ban_duyet: 0, duoc_duyet: 1, ly_do_chua_chot: 'Kịch bản gọi chưa được duyệt. Nhờ giám đốc duyệt rồi chốt.' }),
      { duyet_kich_ban: cdMau({ duoc_duyet: 1 }) });
    bam(m, mot(m.khung, '[data-crmcdduyet]'));
    await choDen(function () { return goiTen(m, 'duyet_kich_ban').length; });
    bang('duyệt', goiTen(m, 'duyet_kich_ban')[0].ts, { name: 'CD-26-0001' });
    await tick();
    dung('nhãn đã duyệt, hết nút', chu(m.khung).indexOf('· đã duyệt') >= 0 && !mot(m.khung, '[data-crmcdduyet]'));
  });

  await ca('chiến dịch mới từ nhóm: đổi kênh, thêm Sales, gõ tên và kịch bản; Lưu gửi đủ dữ liệu', async function () {
    var m = dungMoi(QL, {
      ds_sales: { ds: [{ name: 'a@x', ten: 'Loan Anh' }, { name: 'b@x', ten: 'Sales 2' }] },
      luu_chien_dich: function (ts) { return cdMau({ ten: JSON.parse(ts.dat).ten }); },
    });
    vm.runInNewContext('crmCdMoi = { loc: { nhom: ["Đã ngủ"] }, ten_loc: "Nhóm Đã ngủ" };', m.g);
    await m.g.scrCrmCd('');
    bang('tiêu đề', m.g._t, 'Chiến dịch mới');
    dung('nhóm điền sẵn', chu(mot(m.khung, '[data-crmcdloc]')).indexOf('Nhóm Đã ngủ') >= 0);
    dung('chưa có nút chốt khi chưa lưu', !mot(m.khung, '[data-crmcdchot]'));
    mot(m.khung, '#crmCdTen').value = 'Gọi khách đã ngủ';
    mot(m.khung, '#crmCdKb').value = 'Dạ chào anh chị, lâu rồi chưa ghé tiệm';
    bam(m, mot(m.khung, '[data-crmcdk="zalo"]'));
    dung('giữ chữ đã gõ khi vẽ lại', mot(m.khung, '#crmCdTen').value === 'Gọi khách đã ngủ');
    m.g._chonNhieu = ['b@x', 'a@x'];
    bam(m, mot(m.khung, '[data-crmcdsl]'));
    await choDen(function () { return chu(m.khung).indexOf('Sales 2') >= 0; });
    bam(m, mot(m.khung, '[data-crmcdluu]'));
    await choDen(function () { return goiTen(m, 'luu_chien_dich').length; });
    var dat = JSON.parse(goiTen(m, 'luu_chien_dich')[0].ts.dat);
    bang('dữ liệu lưu', [dat.name, dat.ten, dat.loc, dat.kenh_goi, dat.kenh_zalo, dat.kich_ban, dat.sales, dat.ty_le_doi_chung],
      ['', 'Gọi khách đã ngủ', { nhom: ['Đã ngủ'] }, 1, 1, 'Dạ chào anh chị, lâu rồi chưa ghé tiệm', ['b@x', 'a@x'], 10]);
    await tick();
    dung('lưu xong có khung số và nút chốt', !!mot(m.khung, '[data-crmdc]') && !!mot(m.khung, '[data-crmcdchot]'));
  });

  await ca('mã ưu đãi: chưa có CTKM mã cố định thì chỉ đường tạo; có thì chọn và ghi mã', async function () {
    var m = await moCd(QL, cdMau(), { ds_ctkm_ma: { ds: [] } });
    bam(m, mot(m.khung, '[data-crmcdkm]'));
    await choDen(function () { return m.toast.length; });
    dung('chỉ đường: ' + m.toast[0], m.toast[0].indexOf('BAOTIN Chưa có mã để chọn|') === 0 && m.toast[0].indexOf('Mã cố định') >= 0);
    var m2 = await moCd(QL, cdMau(), { ds_ctkm_ma: { ds: [{ name: 'CTKM-9', ten: 'Giáng sinh giảm 10%', ma: 'XMAS10' }] } });
    m2.g._chon = 'CTKM-9';
    bam(m2, mot(m2.khung, '[data-crmcdkm]'));
    await choDen(function () { return chu(m2.khung).indexOf('XMAS10') >= 0; });
    dung('hiện mã', chu(mot(m2.khung, '[data-crmcdkm]')).indexOf('Cả chiến dịch chung mã XMAS10') >= 0);
    /* v617: chương trình "Mã dùng một lần" thì mỗi khách một mã riêng, máy phát lúc chốt. */
    var m3 = await moCd(QL, cdMau(), { ds_ctkm_ma: { ds: [{ name: 'CTKM-7', ten: 'Tết mã riêng', ma: '', rieng: 1 }] } });
    m3.g._chon = 'CTKM-7';
    bam(m3, mot(m3.khung, '[data-crmcdkm]'));
    await choDen(function () { return chu(m3.khung).indexOf('Mỗi khách một mã riêng') >= 0; });
    dung('mã riêng: nói rõ máy phát lúc chốt', chu(mot(m3.khung, '[data-crmcdkm]')).indexOf('Mỗi khách một mã riêng, dùng một lần, máy phát lúc chốt') >= 0);
  });

  /* ------------------------------------------------ hiệu quả */

  await ca('hiệu quả: so bình quân mỗi khách, ghi phép tính; không có đối chứng thì nói rõ', async function () {
    var d = { ten: 'Giáng sinh 2026', tu: '2026-10-27', den: '2026-11-10', dang_do: 1, co_doi_chung: 1, mang_ve_them: 73385000,
      nhan: { so_khach: 1129, ty_le_mua: 18.4, binh_quan: 120000 }, doi_chung: { so_khach: 125, ty_le_mua: 9.6, binh_quan: 55000 },
      ctkm: 'CTKM-9', ma_uu_dai: 'XMAS10', don_dung_ma: 86, khach_tu_choi: 14, theo_sales: [{ ten: 'Loan Anh', so_khach: 283, da_xong: 120, so_don: 31 }] };
    var m = dungMoi(QL, { hieu_qua_chien_dich: d });
    await m.g.scrCrmHieuQua('CD-26-0001');
    var s = chu(m.khung);
    bang('số mang về thêm', chu(mot(m.khung, '[data-crmhqthem]')), '≈ 73.385.000 đ');
    dung('phép tính', s.indexOf('(120.000 − 55.000) × 1.129 khách') >= 0);
    dung('đang đo', s.indexOf('đang đo, số còn tăng') >= 0);
    dung('tỉ lệ mua dấu phẩy', s.indexOf('18,4%') >= 0 && s.indexOf('9,6%') >= 0);
    dung('đơn dùng mã', s.indexOf('Đơn dùng mã XMAS10') >= 0 && s.indexOf('86 đơn') >= 0);
    dung('theo Sales', s.indexOf('Loan Anh · 283 khách, đã gọi xong 120') >= 0);
    var d2 = JSON.parse(JSON.stringify(d)); d2.co_doi_chung = 0; d2.mang_ve_them = null;
    var m2 = dungMoi(QL, { hieu_qua_chien_dich: d2 });
    await m2.g.scrCrmHieuQua('CD-26-0001');
    dung('không đối chứng: không có số mang về thêm', !mot(m2.khung, '[data-crmhqthem]'));
    dung('nói lý do', chu(m2.khung).indexOf('không giữ nhóm đối chứng (dưới 10 khách đủ điều kiện)') >= 0);
  });

  /* ------------------------------------------------ Codex PR #505 vòng 1 */

  await ca('Codex #505: khách rút đồng ý sau khi chốt thì dòng gọi không còn nút Gọi, Chép tin, có dòng nhắc, vẫn ghi kết quả', async function () {
    var ds = [{ name: 'N1', chien_dich: 'CD-1', ten_chien_dich: 'Giáng sinh', khach: 'KH-9', ten_khach: 'Khách rút', sdt: '0909 111 222',
      trang_thai: 'Chưa gọi', kenh_duoc: '', ngung: 1, tin_zalo: '' },
      { name: 'N2', chien_dich: 'CD-1', ten_chien_dich: 'Giáng sinh', khach: 'KH-8', ten_khach: 'Khách còn', sdt: '0909 333 444',
      trang_thai: 'Chưa gọi', kenh_duoc: 'Gọi điện', ngung: 0, tin_zalo: '' }];
    var m = dungMoi(SALES, { ds_goi_cua_toi: { dong: ds, ket_qua: KQ } });
    vm.runInNewContext('crmGoiTt = "Chưa gọi"; crmGoiCd = ""; crmGoiTim = "";', m.g);
    await m.g.scrCrmGoi();
    var n1 = mot(m.khung, '[data-crmdong="N1"]'), n2 = mot(m.khung, '[data-crmdong="N2"]');
    dung('không nút Gọi, không Chép tin', !mot(n1, '[data-crmgoi]') && !mot(n1, '[data-crmchep]'));
    dung('có dòng nhắc', chu(mot(n1, '[data-crmngung]')).indexOf('Khách đã rút đồng ý hoặc xin không nhận quảng cáo') === 0);
    dung('vẫn có nút Kết quả', !!mot(n1, '[data-crmkq]'));
    dung('khách còn đồng ý: có Gọi, không nhắc', !!mot(n2, '[data-crmgoi]') && !mot(n2, '[data-crmngung]'));
  });

  await ca('Codex #505: bản nháp chiến dịch mới mở lại đủ tên, kịch bản, kênh, Sales; bản nháp của chiến dịch khác hay đã chốt thì không ghép', async function () {
    var m = dungMoi(QL, {});
    var nhap = { name: '', ten: 'Gọi khách đã ngủ', loc: { nhom: ['Đã ngủ'] }, mo_ta_loc: 'Nhóm Đã ngủ', kenh_goi: 1, kenh_zalo: 1,
      mon: [{ item: 'BANH-1', ten: 'Entremet' }], sales: [{ nguoi: 'b@x', ten: 'Sales 2' }], kich_ban: 'Dạ chào anh chị, lâu rồi chưa ghé tiệm',
      noi_dung_zalo: 'Chào {ten}', ty_le_doi_chung: 10 };
    m.g.crmCdKhoiPhuc = JSON.parse(JSON.stringify(nhap));
    await m.g.scrCrmCd('');
    bang('tên', mot(m.khung, '#crmCdTen').getAttribute('value'), 'Gọi khách đã ngủ');
    dung('kịch bản', chu(mot(m.khung, '#crmCdKb')).indexOf('lâu rồi chưa ghé tiệm') >= 0);
    dung('nhóm, món, Sales', chu(m.khung).indexOf('Nhóm Đã ngủ') >= 0 && chu(m.khung).indexOf('Entremet') >= 0 && chu(m.khung).indexOf('Sales 2') >= 0);
    bang('đã dùng xong bản nháp', m.g.crmCdKhoiPhuc, null);
    var lay = m.g.crmCdNhap();
    bang('đọc lại để tự lưu', [lay.ten, lay.kenh_zalo, lay.sales.length, lay.kich_ban], ['Gọi khách đã ngủ', 1, 1, 'Dạ chào anh chị, lâu rồi chưa ghé tiệm']);
    m.g.crmCdKhoiPhuc = JSON.parse(JSON.stringify(nhap));
    m.g.crmCdKhoiPhuc.name = 'CD-26-0009';
    await m.g.scrCrmCd('');
    bang('bản nháp của chiến dịch khác: không ghép', mot(m.khung, '#crmCdTen').getAttribute('value'), '');
    var m2 = await moCd(QL, cdMau({ trang_thai: 'Đang chạy' }));
    bang('đã chốt: không tự lưu bản nháp', m2.g.crmCdNhap(), null);
    var m3 = await moCd(SALES, cdMau({ duoc_lap: 0 }));
    bang('không quyền lập: không tự lưu', m3.g.crmCdNhap(), null);
  });

  await ca('Codex #505: màn hiệu quả ghi mốc đo theo giờ chốt', async function () {
    var d = { ten: 'Giáng sinh 2026', tu: '2026-10-27 18:00:00', den: '2026-11-10 18:00:00', dang_do: 0, co_doi_chung: 0,
      nhan: { so_khach: 9, ty_le_mua: 0, binh_quan: 0 }, doi_chung: { so_khach: 0, ty_le_mua: 0, binh_quan: 0 }, ctkm: '', khach_tu_choi: 0, theo_sales: [] };
    var m = dungMoi(QL, { hieu_qua_chien_dich: d });
    await m.g.scrCrmHieuQua('CD-26-0001');
    bang('mốc đo', chu(mot(m.khung, '[data-crmhqmoc]')), 'Đo từ 18:00 27/10 (lúc chốt) tới 18:00 10/11, cùng mốc cho cả hai nhóm');
  });

  /* ------------------------------------------------ Codex PR #505 vòng 2 (rà 9ffd042) */

  await ca('Codex #505 v2: ghi Không muốn nhận tin nữa rồi sang chip Đã xong: không còn Gọi, Chép tin; dòng cùng khách ở chiến dịch khác cũng khoá', async function () {
    var ds = dongGoi();
    ds.push({ name: 'L5', chien_dich: 'CD-26-0002', ten_chien_dich: 'Tết 2027', khach: 'KH-1', ten_khach: 'Nguyễn Minh Anh', sdt: '0909 123 456',
      trang_thai: 'Chưa gọi', kenh_duoc: 'Gọi điện, Zalo', tin_zalo: 'Chào Minh Anh, Tết này', kich_ban: 'Dạ chào' });
    var m = dungMoi(SALES, { ds_goi_cua_toi: { dong: ds, ket_qua: KQ } });
    vm.runInNewContext('crmGoiTt = "Chưa gọi"; crmGoiCd = ""; crmGoiTim = "";', m.g);
    await m.g.scrCrmGoi();
    await tick();
    bam(m, mot(mot(m.khung, '[data-crmdong="L1"]'), '[data-crmkq]'));
    var sh = sheet(m);
    bam(m, mot(sh, '[data-crmkqc="Không muốn nhận tin nữa"]'));
    bam(m, mot(sh, '[data-crmkqluu]'));
    await choDen(function () { return goiTen(m, 'ghi_ket_qua').length; });
    await tick();
    bam(m, mot(m.khung, '[data-dscc="chang|Đã xong"]'));
    var l1 = mot(m.khung, '[data-crmdong="L1"]');
    dung('L1 nằm ở Đã xong', !!l1);
    dung('L1 không còn Gọi, Chép tin', !mot(l1, '[data-crmgoi]') && !mot(l1, '[data-crmchep]'));
    dung('L1 có dòng nhắc rút đồng ý', !!mot(l1, '[data-crmngung]'));
    bam(m, mot(m.khung, '[data-dscc="chang|Chưa gọi"]'));
    var l5 = mot(m.khung, '[data-crmdong="L5"]');
    dung('L5 cùng khách, chiến dịch khác: không Gọi, Chép tin', !!l5 && !mot(l5, '[data-crmgoi]') && !mot(l5, '[data-crmchep]') && !!mot(l5, '[data-crmngung]'));
    var l2 = mot(m.khung, '[data-crmdong="L2"]');
    dung('khách khác giữ nguyên', !!mot(l2, '[data-crmchep]'));
    var chep = [];
    m.g.navigator.clipboard = { writeText: function (t) { chep.push(t); return Promise.resolve(); } };
    m.g.crmChep(m.g.crmGoiDs.filter(function (r) { return r.name === 'L5'; })[0]);
    bang('không chép được tin của khách đã rút', chep.length, 0);
    bang('vẫn không hỏi lại máy chủ', goiTen(m, 'ds_goi_cua_toi').length, 1);
  });

  await ca('Codex #505 v2: sửa kịch bản chưa Lưu nháp rồi bấm Chốt: không chốt, nhắc lưu; Lưu xong mới chốt được', async function () {
    var m = await moCd(QL, cdMau(), { luu_chien_dich: function (ts) { var x = JSON.parse(ts.dat); return cdMau({ kich_ban: x.kich_ban, kich_ban_duyet: 0,
      ly_do_chua_chot: 'Kịch bản gọi chưa được duyệt. Nhờ giám đốc duyệt rồi chốt.' }); } });
    dung('mở ra chưa sửa: nút chốt sáng', !mot(m.khung, '[data-crmcdchot]').hasAttribute('disabled'));
    mot(m.khung, '#crmCdKb').value = 'Kịch bản mới chưa ai đọc';
    bam(m, mot(m.khung, '[data-crmcdchot]'));
    await tick(); await tick();
    bang('không gọi chốt', goiTen(m, 'chot_chien_dich').length, 0);
    bang('không hỏi xác nhận', m.hoi.length, 0);
    dung('nhắc lưu: ' + m.toast[0], m.toast[0].indexOf('Có thay đổi chưa lưu') === 0);
    dung('vẽ lại: giữ chữ đang sửa, nút chốt khoá kèm lý do', mot(m.khung, '#crmCdKb').value === 'Kịch bản mới chưa ai đọc' &&
      mot(m.khung, '[data-crmcdchot]').hasAttribute('disabled') && chu(mot(m.khung, '[data-crmlydo]')).indexOf('Có thay đổi chưa lưu') === 0);
    bam(m, mot(m.khung, '[data-crmcdluu]'));
    await choDen(function () { return goiTen(m, 'luu_chien_dich').length; });
    await tick();
    bang('lưu đúng bản đang sửa', JSON.parse(goiTen(m, 'luu_chien_dich')[0].ts.dat).kich_ban, 'Kịch bản mới chưa ai đọc');
    dung('lưu xong: lý do là chờ duyệt lại, không còn chưa lưu', chu(mot(m.khung, '[data-crmlydo]')).indexOf('Kịch bản gọi chưa được duyệt') === 0);

    var m2 = await moCd(QL, cdMau());
    bam(m2, mot(m2.khung, '[data-crmcdk="zalo"]'));
    dung('đổi kênh bằng chip: nút chốt khoá ngay', mot(m2.khung, '[data-crmcdchot]').hasAttribute('disabled'));
    bam(m2, mot(m2.khung, '[data-crmcdk="zalo"]'));
    dung('đổi lại như cũ: nút chốt sáng lại', !mot(m2.khung, '[data-crmcdchot]').hasAttribute('disabled'));
    bam(m2, mot(m2.khung, '[data-crmcdbosl="0"]'));
    bam(m2, mot(m2.khung, '[data-crmcdchot]'));
    await tick();
    bang('bỏ một Sales chưa lưu: không chốt', goiTen(m2, 'chot_chien_dich').length, 0);

    var m3 = await moCd(QL, cdMau(), { luu_chien_dich: function (ts) { return cdMau({ noi_dung_zalo: JSON.parse(ts.dat).noi_dung_zalo }); } });
    mot(m3.khung, '#crmCdZalo').value = 'Chào {ten}, tiệm có quà';
    bam(m3, mot(m3.khung, '[data-crmcdluu]'));
    await choDen(function () { return goiTen(m3, 'luu_chien_dich').length; });
    await tick();
    dung('lưu xong, máy chủ không đòi gì thêm: nút chốt sáng', !mot(m3.khung, '[data-crmcdchot]').hasAttribute('disabled') && !mot(m3.khung, '[data-crmlydo]'));
    bam(m3, mot(m3.khung, '[data-crmcdchot]'));
    await choDen(function () { return goiTen(m3, 'chot_chien_dich').length; });
    bang('chốt bản vừa lưu', goiTen(m3, 'chot_chien_dich').length, 1);
  });

  await ca('Codex #505 v2: giám đốc sửa kịch bản chưa lưu rồi bấm Duyệt: không duyệt bản cũ', async function () {
    var m = await moCd(GD, cdMau({ kich_ban_duyet: 0, duoc_duyet: 1, ly_do_chua_chot: 'Kịch bản gọi chưa được duyệt.' }), { duyet_kich_ban: cdMau({ duoc_duyet: 1 }) });
    mot(m.khung, '#crmCdKb').value = 'Kịch bản giám đốc vừa sửa';
    bam(m, mot(m.khung, '[data-crmcdduyet]'));
    await tick(); await tick();
    bang('không gọi duyệt', goiTen(m, 'duyet_kich_ban').length, 0);
    dung('nút Duyệt khoá sau khi vẽ lại', mot(m.khung, '[data-crmcdduyet]').hasAttribute('disabled'));
    /* Duyệt trả về bản máy chủ (người khác vừa lưu tin Zalo): màn hiện bản đó, không coi là chưa lưu. */
    var m2 = await moCd(GD, cdMau({ kich_ban_duyet: 0, duoc_duyet: 1, ly_do_chua_chot: 'Kịch bản gọi chưa được duyệt.' }),
      { duyet_kich_ban: cdMau({ duoc_duyet: 1, noi_dung_zalo: 'Chào {ten}, bản người khác vừa lưu' }) });
    bam(m2, mot(m2.khung, '[data-crmcdduyet]'));
    await choDen(function () { return goiTen(m2, 'duyet_kich_ban').length; });
    await tick();
    dung('duyệt xong: nút chốt sáng theo bản máy chủ', !mot(m2.khung, '[data-crmcdchot]').hasAttribute('disabled'));
  });

  await ca('Codex #505 v2: Sổ đồng ý tìm khách cũ qua máy chủ, chip trạng thái, Xem thêm lấy tiếp dòng cũ hơn', async function () {
    var trang = function (tu, n) { var r = []; for (var i = 0; i < n; i++) r.push({ name: 'NK-' + (tu + i), khach: 'KH-' + (tu + i), ten_khach: 'Khách ' + (tu + i), kenh: 'Zalo', trang_thai: 'Đồng ý', noi_ghi: 'Quầy', ten_nguoi: 'Thu ngân', luc: '2026-10-27 10:00:00' }); return r; };
    var tong = { 'Zalo': { 'Đồng ý': 300 }, 'Gọi điện': {}, 'Email': {} };
    var m = dungMoi(QL, { so_dong_y: function (ts) {
      if (ts.tim) return { tong: tong, dong: [{ name: 'NK-7', khach: 'KH-7', ten_khach: 'Nguyễn Minh Anh', kenh: 'Gọi điện', trang_thai: 'Từ chối', noi_ghi: 'Sales gọi', ten_nguoi: 'Loan', luc: '2025-11-02 09:00:00' }], khong_quang_cao: 0, con_nua: 0 };
      return { tong: tong, dong: trang(+ts.bat_dau || 0, 100), khong_quang_cao: 0, con_nua: (+ts.bat_dau || 0) < 200 ? 1 : 0 };
    } });
    vm.runInNewContext('crmDyLoc = ""; crmDyTim = "";', m.g);
    await m.g.scrCrmDongY();
    bang('trang đầu 100 dòng', m.khung.querySelectorAll('[data-crmdykh]').length, 100);
    bang('hỏi lần đầu', goiTen(m, 'so_dong_y')[0].ts, { trang_thai: '', tim: '', bat_dau: 0, noi_ghi: '', kenh: '' });
    bam(m, mot(m.khung, '[data-crmdythem]'));
    await choDen(function () { return goiTen(m, 'so_dong_y').length > 1; });
    await tick();
    bang('Xem thêm lấy từ dòng 100', goiTen(m, 'so_dong_y')[1].ts.bat_dau, 100);
    bang('nối thêm, không thay', m.khung.querySelectorAll('[data-crmdykh]').length, 200);
    dung('dòng cũ hơn hiện ra', !!mot(m.khung, '[data-crmdykh="KH-150"]') && !!mot(m.khung, '[data-crmdykh="KH-0"]'));
    var o = m.tai.getElementById('crmDyDsTim');
    dung('có ô tìm', !!o);
    o.value = 'Minh Anh';
    o.dispatchEvent(dg.suKien('change', {}, o));
    await choDen(function () { return goiTen(m, 'so_dong_y').length > 2; });
    await tick();
    bang('tìm hỏi máy chủ, từ đầu', goiTen(m, 'so_dong_y')[2].ts, { trang_thai: '', tim: 'Minh Anh', bat_dau: 0, noi_ghi: '', kenh: '' });
    bang('chỉ dòng khớp', m.khung.querySelectorAll('[data-crmdykh]').map(function (x) { return x.getAttribute('data-crmdykh'); }), ['KH-7']);
    dung('thanh đang tìm', chu(mot(m.khung, '[data-crmdyloc]')).indexOf('1 dòng') >= 0);
    dung('hết dòng thì không còn Xem thêm', !mot(m.khung, '[data-crmdythem]'));
    bam(m, mot(m.khung, '[data-dscc="chang|Từ chối"]'));
    await choDen(function () { return goiTen(m, 'so_dong_y').length > 3; });
    bang('chip giữ chữ tìm', goiTen(m, 'so_dong_y')[3].ts, { trang_thai: 'Từ chối', tim: 'Minh Anh', bat_dau: 0, noi_ghi: '', kenh: '' });
  });

  /* ------------------------------------------------ Codex PR #505 vòng 3 (rà 808a738) */

  var HS_CRM = { nhom: 'Sắp rời đi', giai_thich_nhom: 'Lâu chưa quay lại', dip: [], dong_y: { 'Zalo': 'Đồng ý', 'Gọi điện': 'Chưa hỏi', 'Email': 'Chưa hỏi' },
    khong_quang_cao: 0, duoc_dat_kqc: 0, lien_he: [], khac: { chua_ghi_so: 0, huy: 0, tra: 0 },
    mon: [{ item_code: 'BANH-1', ten: 'Entremet', so_don: 3, anh: '/files/entremet.jpg' }, { item_code: 'BANH-2', ten: 'Tart chanh', so_don: 1, anh: null }] };
  var SO_DY = { tong: { 'Zalo': {}, 'Gọi điện': {}, 'Email': {} }, khong_quang_cao: 0, con_nua: 0,
    dong: [{ name: 'NK-7', khach: 'KH-7', ten_khach: 'Nguyễn Minh Anh', kenh: 'Zalo', trang_thai: 'Đồng ý', noi_ghi: 'Quầy', ten_nguoi: 'Thu ngân', luc: '2026-10-27 10:00:00' }] };

  await ca('Codex #505 v3: Marketing bấm khách trong Sổ đồng ý mở màn Chăm sóc khách, không vào hồ sơ bán hàng; Sales vẫn mở hồ sơ đầy đủ', async function () {
    var m = dungMoi(['Marketing'], { so_dong_y: SO_DY, ho_so_crm: HS_CRM });
    vm.runInNewContext('crmDyLoc = ""; crmDyTim = "";', m.g);
    await m.g.scrCrmDongY();
    bam(m, mot(m.khung, '[data-crmdykh="KH-7"]'));
    await choDen(function () { return goiTen(m, 'ho_so_crm').length && mot(m.khung, '[data-crmhsmon]'); });
    bang('không mở hồ sơ bán hàng', m.g._moKh, undefined);
    bang('màn Chăm sóc khách', m.g._t, 'Chăm sóc khách');
    bang('đọc phần CRM đúng khách', goiTen(m, 'ho_so_crm')[0].ts, { khach: 'KH-7' });
    dung('có tên khách và lời nói rõ phạm vi', chu(m.khung).indexOf('Nguyễn Minh Anh') >= 0 && chu(m.khung).indexOf('chỉ Sales và kế toán xem') >= 0);
    var m2 = dungMoi(SALES, { so_dong_y: SO_DY });
    vm.runInNewContext('crmDyLoc = ""; crmDyTim = "";', m2.g);
    await m2.g.scrCrmDongY();
    bam(m2, mot(m2.khung, '[data-crmdykh="KH-7"]'));
    bang('Sales mở hồ sơ đầy đủ', m2.g._moKh, 'KH-7');
    bang('Sales không cần màn CRM riêng', goiTen(m2, 'ho_so_crm').length, 0);
    var m3 = dungMoi(['VGB - Quản lý cửa hàng'], { ds_goi_cua_toi: { dong: dongGoi(), ket_qua: KQ }, ho_so_crm: HS_CRM });
    vm.runInNewContext('crmGoiTt = "Chưa gọi"; crmGoiCd = ""; crmGoiTim = "";', m3.g);
    await m3.g.scrCrmGoi();
    bam(m3, mot(mot(m3.khung, '[data-crmdong="L1"]'), '[data-crmmohs]'));
    await choDen(function () { return goiTen(m3, 'ho_so_crm').length; });
    dung('quản lý cửa hàng từ danh sách gọi: màn Chăm sóc khách', m3.g._moKh === undefined && m3.g._t === 'Chăm sóc khách');
  });

  await ca('Codex #505 v3: Món hay mua hiện ảnh món, chưa có ảnh thì ô 🍰', async function () {
    var m = dungMoi(['Marketing'], { ho_so_crm: HS_CRM });
    await m.g.scrCrmHoSo('KH-7', 'Nguyễn Minh Anh');
    await choDen(function () { return mot(m.khung, '[data-crmhsmon]'); });
    var b1 = mot(m.khung, '[data-crmhsmon="BANH-1"]'), b2 = mot(m.khung, '[data-crmhsmon="BANH-2"]');
    bang('ảnh món', mot(b1, 'img').getAttribute('src'), '/files/entremet.jpg');
    dung('chưa có ảnh: ô 🍰', !mot(b2, 'img') && chu(mot(b2, '.immp')) === '🍰');
    dung('tên và số đơn', chu(b1).indexOf('Entremet') >= 0 && chu(b1).indexOf('3 đơn') >= 0);
  });

  await ca('Codex #505 v3: danh sách chiến dịch hỏi máy chủ theo chip và chữ tìm, Xem thêm lấy tiếp chiến dịch cũ', async function () {
    var trang = function (tu, n) { var r = []; for (var i = 0; i < n; i++) r.push({ name: 'CD-' + (tu + i), ten: 'Chiến dịch ' + (tu + i), trang_thai: 'Đã kết thúc', ngay_chot: '2026-01-02 10:00:00', tien_do: {} }); return r; };
    var m = dungMoi(QL, { ds_chien_dich: function (ts) {
      if (ts.tim) return { ds: [{ name: 'CD-2025-0003', ten: 'Trung thu 2025', trang_thai: 'Đã kết thúc', ngay_chot: '2025-09-01 09:00:00', tien_do: {} }], dem: { 'Đã kết thúc': 1, tat_ca: 1 }, con_nua: 0, duoc_lap: 1 };
      return { ds: trang(+ts.bat_dau || 0, 50), dem: { 'Nháp': 2, 'Đang chạy': 3, 'Đã kết thúc': 120, tat_ca: 125 }, con_nua: (+ts.bat_dau || 0) < 100 ? 1 : 0, duoc_lap: 1 };
    } });
    vm.runInNewContext('crmCdTt = ""; crmCdTim = "";', m.g);
    await m.g.scrCrmCdDs();
    bang('hỏi trang đầu', goiTen(m, 'ds_chien_dich')[0].ts, { bat_dau: 0, trang_thai: '', tim: '' });
    dung('chip đếm theo máy chủ', chu(mot(m.khung, '[data-dscc="chang|Đã kết thúc"]')).indexOf('120') >= 0);
    bang('50 dòng', m.khung.querySelectorAll('[data-crmcdmo]').length, 50);
    bam(m, mot(m.khung, '[data-crmcdthem]'));
    await choDen(function () { return goiTen(m, 'ds_chien_dich').length > 1; });
    await tick();
    bang('Xem thêm từ dòng 50', goiTen(m, 'ds_chien_dich')[1].ts.bat_dau, 50);
    bang('nối thêm', m.khung.querySelectorAll('[data-crmcdmo]').length, 100);
    var o = m.tai.getElementById('crmCdDsTim');
    o.value = 'Trung thu';
    o.dispatchEvent(dg.suKien('change', {}, o));
    await choDen(function () { return goiTen(m, 'ds_chien_dich').length > 2; });
    await tick();
    bang('tìm ở máy chủ, từ đầu', goiTen(m, 'ds_chien_dich')[2].ts, { bat_dau: 0, trang_thai: '', tim: 'Trung thu' });
    bang('ra chiến dịch cũ', m.khung.querySelectorAll('[data-crmcdmo]').map(function (x) { return x.getAttribute('data-crmcdmo'); }), ['CD-2025-0003']);
    dung('hết thì không còn Xem thêm', !mot(m.khung, '[data-crmcdthem]'));
  });

  await ca('Codex #505 v3: Hiệu quả chiến dịch có ô tìm, chỉ hỏi chiến dịch đã chốt, Xem thêm', async function () {
    var m = dungMoi(QL, { ds_chien_dich: function (ts) {
      var r = []; for (var i = 0; i < (ts.tim ? 1 : 50); i++) r.push({ name: 'CD-' + i, ten: ts.tim ? 'Tết 2026' : 'Chiến dịch ' + i, trang_thai: 'Đã kết thúc', ngay_chot: '2026-01-02 10:00:00', so_nhan: 10, so_doi_chung: 1 });
      return { ds: r, dem: { 'Đã kết thúc': ts.tim ? 1 : 80, tat_ca: ts.tim ? 1 : 80 }, con_nua: ts.tim ? 0 : 1, duoc_lap: 1 };
    } });
    vm.runInNewContext('crmHqTt = ""; crmHqTim = "";', m.g);
    await m.g.scrCrmHqDs();
    bang('chỉ chiến dịch đã chốt', goiTen(m, 'ds_chien_dich')[0].ts, { bat_dau: 0, trang_thai: '', tim: '', da_chot: 1 });
    var o = m.tai.getElementById('crmHqDsTim');
    dung('có ô tìm', !!o);
    dung('có Xem thêm', !!mot(m.khung, '[data-crmhqthem]'));
    o.value = 'Tết';
    o.dispatchEvent(dg.suKien('change', {}, o));
    await choDen(function () { return goiTen(m, 'ds_chien_dich').length > 1; });
    await tick();
    bang('tìm gửi máy chủ', goiTen(m, 'ds_chien_dich')[1].ts, { bat_dau: 0, trang_thai: '', tim: 'Tết', da_chot: 1 });
    bang('một dòng khớp', m.khung.querySelectorAll('[data-crmhqmo]').length, 1);
  });

  /* ------------------------------------------------ Codex PR #505 vòng 4 (rà fe4ddf4) */

  await ca('Codex #505 v4: món giới thiệu của chiến dịch hiện ảnh món; món mới chọn giữ ảnh từ bảng chọn món', async function () {
    var m = await moCd(QL, cdMau({ mon: [{ item: 'BANH-1', ten: 'Entremet', anh: '/files/entremet.jpg' }, { item: 'BANH-2', ten: 'Tart chanh', anh: '' }] }),
      { luu_chien_dich: function (ts) { return cdMau({ mon: JSON.parse(ts.dat).mon }); } });
    var b1 = mot(m.khung, '[data-crmcdmonr="BANH-1"]'), b2 = mot(m.khung, '[data-crmcdmonr="BANH-2"]');
    bang('ảnh món', mot(b1, 'img').getAttribute('src'), '/files/entremet.jpg');
    dung('chưa có ảnh: ô 🍰', !mot(b2, 'img') && chu(mot(b2, '.immp')) === '🍰');
    m.g._mon = [{ ma: 'BANH-3', ten: 'Mousse xoài', hinh: '/files/mousse.jpg' }];
    bam(m, mot(m.khung, '[data-crmcdmon]'));
    await choDen(function () { return mot(m.khung, '[data-crmcdmonr="BANH-3"]'); });
    bang('món mới chọn có ảnh', mot(mot(m.khung, '[data-crmcdmonr="BANH-3"]'), 'img').getAttribute('src'), '/files/mousse.jpg');
    bam(m, mot(m.khung, '[data-crmcdbomon="1"]'));
    dung('bỏ món vẫn được', !mot(m.khung, '[data-crmcdmonr="BANH-2"]'));
  });

  /* ------------------------------------------------ Codex PR #505 vòng 5 (rà 3a79937) */

  var NHOM_KH = { tinh_luc: '2026-10-27 02:30:00', duoc_lap: 1,
    nhom: ['Trung thành', 'Mới', 'Sắp rời đi', 'Đã ngủ', 'Chỉ mua dịp lễ', 'Chưa mua'].map(function (n, i) {
      return { nhom: n, giai_thich: 'Giải thích ' + n, so: 10 + i, zalo: 3, goi: 4, tu_choi: 1, it_nhat_mot: 5 }; }),
    bo_loc: [{ name: 'BL-1', ten: 'Khách mùa lễ năm ngoái', mo_ta: 'mua lần cuối từ 01/12/2025', so: 120, loc: { lan_cuoi_tu: '2025-12-01' } },
      { name: 'BL-2', ten: 'Khách mua Entremet', mo_ta: 'đã mua Entremet (từ 08/2026)', so: 40, loc: { mon: 'BANH-1' } },
      { name: 'BL-3', ten: 'Khách lâu chưa quay lại', mo_ta: 'đã 90 ngày chưa mua', so: 300, loc: { chua_mua_ngay: 90 } }] };

  await ca('Codex #505 v5: Bộ lọc đã lưu có ô tìm (bỏ dấu, theo tên và mô tả), không khớp thì nói rõ', async function () {
    var m = dungMoi(QL, { nhom_khach: NHOM_KH });
    vm.runInNewContext('crmBlTim = "";', m.g);
    await m.g.scrCrmNhom();
    var o = m.tai.getElementById('crmBlDsTim');
    dung('có ô tìm', !!o);
    bang('đủ ba bộ lọc', m.khung.querySelectorAll('[data-crmbl]').length, 3);
    o.value = 'mua le';
    o.dispatchEvent(dg.suKien('change', {}, o));
    bang('tìm không dấu theo tên', m.khung.querySelectorAll('[data-crmbl]').map(function (x) { return x.getAttribute('data-crmbl'); }), ['BL-1']);
    o = m.tai.getElementById('crmBlDsTim');
    o.value = 'entremet';
    o.dispatchEvent(dg.suKien('change', {}, o));
    bang('tìm theo mô tả', m.khung.querySelectorAll('[data-crmbl]').map(function (x) { return x.getAttribute('data-crmbl'); }), ['BL-2']);
    o = m.tai.getElementById('crmBlDsTim');
    o.value = 'khong co';
    o.dispatchEvent(dg.suKien('change', {}, o));
    dung('không khớp thì nói rõ', chu(m.khung).indexOf('Không có bộ lọc nào khớp chữ tìm.') >= 0);
    bang('lọc trên máy, không hỏi lại máy chủ', goiTen(m, 'nhom_khach').length, 1);
  });

  await ca('Codex #505 v5: Xem khách trong nhóm có ô tìm, tìm hỏi máy chủ trong số khách khớp bộ lọc', async function () {
    var m = dungMoi(QL, { nhom_khach: NHOM_KH, ds_khach_loc: function (ts) {
      var dong = ts.tim ? [{ khach: 'KH-77', ten: 'Nguyễn Minh Anh', nhom: 'Sắp rời đi', lan_cuoi: '2025-03-02' }]
        : [{ khach: 'KH-1', ten: 'Khách 1', nhom: 'Sắp rời đi' }, { khach: 'KH-2', ten: 'Khách 2', nhom: 'Sắp rời đi' }];
      return { so: 312, mo_ta: 'nhóm Sắp rời đi', dong: dong };
    } });
    vm.runInNewContext('crmBlTim = ""; crmNhomChon = "Sắp rời đi";', m.g);
    await m.g.scrCrmNhom();
    bam(m, mot(m.khung, '[data-crmxemkh]'));
    await choDen(function () { return sheet(m); });
    bang('lần đầu không có chữ tìm', goiTen(m, 'ds_khach_loc')[0].ts, { loc: JSON.stringify({ nhom: ['Sắp rời đi'] }), so_dong: 30, tim: '' });
    var o = m.tai.getElementById('crmXDsTim');
    dung('có ô tìm trong tấm', !!o);
    o.value = 'Minh Anh';
    o.dispatchEvent(dg.suKien('change', {}, o));
    await choDen(function () { return goiTen(m, 'ds_khach_loc').length > 1 && sheet(m) && mot(sheet(m), '[data-crmxkh="KH-77"]'); });
    bang('tìm gửi máy chủ', goiTen(m, 'ds_khach_loc')[1].ts.tim, 'Minh Anh');
    bang('chỉ một tấm mở', m.tai.body.children.length, 2);
    dung('ra khách ngoài 30 khách đầu', !!mot(sheet(m), '[data-crmxkh="KH-77"]') && !mot(sheet(m), '[data-crmxkh="KH-1"]'));
    dung('nói rõ đang tìm', chu(sheet(m)).indexOf('khớp chữ tìm 1 khách') >= 0);
  });

  await ca('Codex #505 v5: tấm Bộ lọc mới: món đã chọn hiện ảnh món; bỏ điều kiện món thì hết ảnh', async function () {
    var m = dungMoi(QL, {});
    m.g.crmSheetBoLoc(null, function () {});
    m.g._mon = [{ ma: 'BANH-1', ten: 'Entremet', hinh: '/files/entremet.jpg' }];
    bam(m, mot(sheet(m), '[data-crmblmon]'));
    await choDen(function () { return mot(sheet(m), 'img'); });
    var nut = mot(sheet(m), '[data-crmblmon]');
    bang('ảnh món đã chọn', mot(nut, 'img').getAttribute('src'), '/files/entremet.jpg');
    dung('tên món', chu(nut).indexOf('Entremet') >= 0);
    bam(m, mot(sheet(m), '[data-crmblbomon]'));
    dung('bỏ món: hết ảnh', !mot(sheet(m), 'img') && chu(mot(sheet(m), '[data-crmblmon]')).indexOf('Chọn món từ danh mục') >= 0);
    m.g._mon = [{ ma: 'BANH-2', ten: 'Tart chanh' }];
    bam(m, mot(sheet(m), '[data-crmblmon]'));
    await choDen(function () { return chu(mot(sheet(m), '[data-crmblmon]')).indexOf('Tart chanh') >= 0; });
    dung('món chưa có ảnh: ô 🍰', chu(mot(mot(sheet(m), '[data-crmblmon]'), '.immp')) === '🍰');
  });

  await ca('Codex #505 v5: Nhật ký liên hệ trong hồ sơ có Xem thêm, nối tiếp dòng cũ hơn', async function () {
    var lh = function (tu, n) { var r = []; for (var i = 0; i < n; i++) r.push({ name: 'LH-' + (tu + i), kenh: 'Gọi điện', ket_qua: 'Quan tâm', ten_nguoi: 'Loan', luc: '2026-10-01 10:00:00' }); return r; };
    var m = dungMoi(['Marketing'], { ho_so_crm: function (ts) {
      var tu = +ts.lh_bat_dau || 0;
      return Object.assign(JSON.parse(JSON.stringify(HS_CRM)), { lien_he: lh(tu, tu ? 5 : 20), lh_con_nua: tu ? 0 : 1 });
    } });
    await m.g.scrCrmHoSo('KH-7', 'Nguyễn Minh Anh');
    await choDen(function () { return mot(m.khung, '[data-crmlhthem]'); });
    bang('20 dòng đầu', m.khung.querySelectorAll('[data-crmlh]').length, 20);
    bam(m, mot(m.khung, '[data-crmlhthem]'));
    await choDen(function () { return goiTen(m, 'ho_so_crm').length > 1 && m.khung.querySelectorAll('[data-crmlh]').length > 20; });
    bang('lấy tiếp từ dòng 20', goiTen(m, 'ho_so_crm')[1].ts, { khach: 'KH-7', lh_bat_dau: 20 });
    bang('nối thêm', m.khung.querySelectorAll('[data-crmlh]').length, 25);
    dung('hết thì không còn Xem thêm', !mot(m.khung, '[data-crmlhthem]'));
  });


  /* ------------------------------------------------ v617 đợt 2 */

  await ca('v617 Sổ đồng ý: chip Ghi ở đâu có đếm; bấm Web hỏi máy chủ đúng nơi ghi, giữ chữ tìm; dòng do khách tự bấm ghi rõ', async function () {
    var tong = { 'Zalo': {}, 'Gọi điện': {}, 'Email': {} };
    var m = dungMoi(QL, { so_dong_y: function (ts) {
      return { tong: tong, khong_quang_cao: 0, con_nua: 0, theo_noi: { 'Quầy': 40, 'Web': 7, 'Zalo OA': 3 },
        dong: [{ name: 'NK-1', khach: 'KH-1', ten_khach: 'An', kenh: 'Zalo', trang_thai: 'Đồng ý', noi_ghi: ts.noi_ghi || 'Web', nguoi: 'Guest', ten_nguoi: 'Guest', luc: '2026-10-28 10:00:00' }] };
    } });
    vm.runInNewContext('crmDyLoc = ""; crmDyTim = "Minh"; crmDyNoi = ""; crmDyKenh = "";', m.g);
    await m.g.scrCrmDongY();
    var chip = mot(m.khung, '[data-dscc="noi|Web"]');
    dung('có chip Web', !!chip);
    dung('chip có đếm 7', chu(chip).indexOf('7') >= 0);
    dung('có chip Zalo OA', !!mot(m.khung, '[data-dscc="noi|Zalo OA"]'));
    dung('dòng khách tự bấm: không ghi tên Guest', chu(mot(m.khung, '[data-crmdykh]')).indexOf('khách tự bấm') >= 0 && chu(mot(m.khung, '[data-crmdykh]')).indexOf('Guest') < 0);
    dung('dòng có chip nơi ghi', !!mot(m.khung, '[data-crmnoighi="Web"]'));
    bam(m, chip);
    await choDen(function () { return goiTen(m, 'so_dong_y').length > 1; });
    bang('hỏi đúng nơi ghi, giữ chữ tìm', goiTen(m, 'so_dong_y')[1].ts, { trang_thai: '', tim: 'Minh', bat_dau: 0, noi_ghi: 'Web', kenh: '' });
    await tick();
    bam(m, mot(m.khung, '[data-dscc="kenh|Gọi điện"]'));
    await choDen(function () { return goiTen(m, 'so_dong_y').length > 2; });
    bang('chip kênh giữ nơi ghi', goiTen(m, 'so_dong_y')[2].ts, { trang_thai: '', tim: 'Minh', bat_dau: 0, noi_ghi: 'Web', kenh: 'Gọi điện' });
  });

  await ca('v617 thanh 5 bước chiến dịch: nháp đã duyệt đứng ở bước Chốt; đang chạy ở bước Đang liên hệ; kết thúc tô xanh hết', async function () {
    var m = await moCd(QL, cdMau({ buoc: 2 }));
    var t = mot(mot(m.khung, '[data-crmcdbuocthe]'), '.buoc');
    bang('đứng ở bước 3', t.getAttribute('data-buoc'), '2');
    bang('năm bước đúng chữ', t.querySelectorAll('.t').map(chu), ['Soạn nháp', 'Duyệt nội dung', 'Chốt danh sách', 'Đang liên hệ', 'Kết thúc']);
    bang('hai bước đầu xong', t.querySelectorAll('.b.xong').length, 2);
    bang('bước đang làm có dấu', mot(t, '[aria-current="step"]').getAttribute('data-buocso'), '3');
    var m2 = await moCd(QL, cdMau({ trang_thai: 'Đã kết thúc', ngay_chot: '2026-10-20 10:00:00', buoc: 5 }));
    bang('kết thúc: cả 5 bước xong', mot(mot(m2.khung, '[data-crmcdbuocthe]'), '.buoc').querySelectorAll('.b.xong').length, 5);
  });

  await ca('v617 danh sách gọi: mỗi chiến dịch có thanh 3 bước kèm đếm; hết Chưa gọi thì sang bước Hẹn gọi lại', async function () {
    var m = dungMoi(SALES, { ds_goi_cua_toi: { dong: dongGoi(), ket_qua: KQ } });
    vm.runInNewContext('crmGoiTt = "Chưa gọi"; crmGoiCd = ""; crmGoiTim = "";', m.g);
    await m.g.scrCrmGoi();
    var the = mot(m.khung, '[data-crmcd="CD-26-0001"]');
    var b = mot(the, '.buoc');
    bang('đếm từng bước', b.querySelectorAll('.n').map(chu), ['2', '1', '0']);
    bang('còn Chưa gọi: bước 1', b.getAttribute('data-buoc'), '0');
    var b2 = mot(mot(m.khung, '[data-crmcd="CD-26-0002"]'), '.buoc');
    bang('chiến dịch đã gọi xong hết: 3 bước xanh', b2.querySelectorAll('.b.xong').length, 3);
    bang('THUẦN: hết Chưa gọi còn Hẹn gọi lại', m.g.crmBuocGoiDang({ 'Hẹn gọi lại': 2, 'Đã xong': 1 }), 1);
  });

  await ca('v617 kênh Zalo OA: bật chip thì hiện ô tiêu đề; Lưu gửi kenh_oa, tiêu đề và mốc sửa lúc mở', async function () {
    var m = await moCd(QL, cdMau({ modified: '2026-10-28 09:00:00.000001', kenh_goi: 0 }));
    dung('chưa bật: không có ô tiêu đề', !m.tai.getElementById('crmCdOaTd'));
    bam(m, mot(m.khung, '[data-crmcdk="oa"]'));
    await tick();
    var o = m.tai.getElementById('crmCdOaTd');
    dung('bật: có ô tiêu đề', !!o);
    dung('Sales không bắt buộc khi chỉ có OA', chu(m.khung).indexOf('chỉ Zalo OA thì không cần') >= 0);
    o.value = 'Quà Giáng sinh cho anh chị';
    bam(m, mot(m.khung, '[data-crmcdluu]'));
    await choDen(function () { return goiTen(m, 'luu_chien_dich').length; });
    var dat = JSON.parse(goiTen(m, 'luu_chien_dich')[0].ts.dat);
    bang('gửi kênh, tiêu đề, mốc sửa', [dat.kenh_oa, dat.kenh_goi, dat.tieu_de_oa, dat.modified], [1, 0, 'Quà Giáng sinh cho anh chị', '2026-10-28 09:00:00.000001']);
  });

  await ca('v617 gửi thử tin OA: chưa lưu thì nhắc lưu, không gửi; đã lưu thì gọi đúng hàm, Zalo từ chối thì hiện đúng câu', async function () {
    var m = await moCd(QL, cdMau({ kenh_oa: 1, kenh_goi: 0 }), { 'vagabond.zalo_oa.gui_thu_oa': { ok: 0, loi: 'Người dùng chưa quan tâm OA (mã -213)' } });
    var o = m.tai.getElementById('crmCdZalo'); o.value = 'Tin mới chưa lưu, đủ hai mươi chữ cái';
    bam(m, mot(m.khung, '[data-crmoathu]'));
    await tick();
    bang('chưa lưu: không gửi', m.goi.filter(function (x) { return x.duong === 'vagabond.zalo_oa.gui_thu_oa'; }).length, 0);
    var m2 = await moCd(QL, cdMau({ kenh_oa: 1, kenh_goi: 0 }), { 'vagabond.zalo_oa.gui_thu_oa': { ok: 0, loi: 'Người dùng chưa quan tâm OA (mã -213)' } });
    bam(m2, mot(m2.khung, '[data-crmoathu]'));
    await choDen(function () { return m2.toast.length; });
    bang('gọi đúng chiến dịch', m2.goi.filter(function (x) { return x.duong === 'vagabond.zalo_oa.gui_thu_oa'; })[0].ts, { name: 'CD-26-0001' });
    dung('hiện câu Zalo trả về: ' + m2.toast[0], m2.toast[0].indexOf('Gửi thử chưa được|') > 0 && m2.toast[0].indexOf('mã -213') > 0);
  });

  await ca('v617 chiến dịch đã chốt có kênh OA: thẻ gửi đếm từng trạng thái; OA tắt thì không có nút gửi; bật thì hỏi rồi gửi', async function () {
    var chot = { trang_thai: 'Đang chạy', ngay_chot: '2026-10-27 15:00:00', kenh_oa: 1, kenh_goi: 0, buoc: 3,
      oa_dem: { 'Chưa gửi': 90, 'Đã gửi': 10, 'Lỗi': 2 }, oa_trang_thai: '', oa_ket_qua: 'Đã gửi 10 khách, lỗi 2, bỏ qua 0.' };
    var m = await moCd(QL, cdMau(Object.assign({ oa_bat: 0 }, chot)));
    var the = mot(m.khung, '[data-crmoathe]');
    bang('đếm bốn trạng thái', the.querySelectorAll('.n').map(chu), ['90', '10', '2', '0']);
    dung('lỗi tô đỏ', !!mot(the, '.b.loi'));
    dung('OA tắt: không nút gửi, chỉ đường bật', !mot(the, '[data-crmoagui]') && chu(the).indexOf('Kênh Zalo OA đang tắt') >= 0);
    var m2 = await moCd(QL, cdMau(Object.assign({ oa_bat: 1 }, chot)), { 'vagabond.zalo_oa.gui_chien_dich_oa': { ok: 1, dang_gui: 1 } });
    var nut = mot(m2.khung, '[data-crmoagui]');
    dung('nút ghi số khách sẽ gửi (chưa gửi + lỗi)', chu(nut).indexOf('92 khách') >= 0);
    bam(m2, nut);
    await choDen(function () { return m2.goi.some(function (x) { return x.duong === 'vagabond.zalo_oa.gui_chien_dich_oa'; }); });
    dung('hỏi xác nhận trước', m2.hoi[0].indexOf('Gửi tin Zalo OA?') === 0);
    dung('báo đã xếp việc, chưa nói đã gửi', m2.toast.some(function (t) { return t.indexOf('Đã xếp việc gửi') === 0; }));
    var m3 = await moCd(QL, cdMau(Object.assign({}, chot, { oa_bat: 1, oa_trang_thai: 'Đang gửi' })));
    dung('đang gửi: không bấm gửi lần hai', !mot(m3.khung, '[data-crmoagui]') && chu(m3.khung).indexOf('Máy đang gửi') >= 0);
  });

  await ca('v617 tấm hỏi ở quầy: có mã QR mời quan tâm OA khi OA bật; không có đường dẫn thì không hiện', async function () {
    var m = dungMoi(SALES);
    m.g.inQrAnh = function (t) { return Promise.resolve('data:image/png;base64,' + t.length); };
    m.g.crmSheetDongY('KH-1', 'An', { co: 1, cau_hoi: CAU, oa_link: 'https://zalo.me/1234567890' }, 'Quầy');
    var sh = sheet(m);
    dung('có khối mời OA', !!mot(sh, '[data-crmoamoi]'));
    await choDen(function () { return mot(sh, '[data-crmoaqr]').getAttribute('src'); });
    bang('QR từ đúng đường dẫn OA', mot(sh, '[data-crmoaqr]').getAttribute('src'), 'data:image/png;base64,' + 'https://zalo.me/1234567890'.length);
    var m2 = dungMoi(SALES);
    m2.g.crmSheetDongY('KH-1', 'An', { co: 1, cau_hoi: CAU }, 'Quầy');
    dung('OA tắt: không có khối mời', !mot(sheet(m2), '[data-crmoamoi]'));
  });

  await ca('v617 bản soạn dở mở từ bản cũ hơn bản đang lưu: không ghép, báo rõ; cùng mốc thì ghép', async function () {
    var cd = cdMau({ modified: '2026-10-28 10:00:00.000002' });
    var m = dungMoi(QL, { doc_chien_dich: cd });
    vm.runInNewContext('crmCdKhoiPhuc = ' + JSON.stringify({ name: 'CD-26-0001', ten: 'Tên soạn dở', modified: '2026-10-28 09:00:00.000001' }) + ';', m.g);
    await m.g.scrCrmCd('CD-26-0001');
    await tick();
    bang('giữ tên bản mới', m.tai.getElementById('crmCdTen').getAttribute('value'), 'Giáng sinh 2026');
    dung('báo người khác vừa sửa', m.toast.some(function (t) { return t.indexOf('người khác sửa sau lần bạn soạn dở') >= 0; }));
    var m2 = dungMoi(QL, { doc_chien_dich: cd });
    vm.runInNewContext('crmCdKhoiPhuc = ' + JSON.stringify({ name: 'CD-26-0001', ten: 'Tên soạn dở', modified: '2026-10-28 10:00:00.000002' }) + ';', m2.g);
    await m2.g.scrCrmCd('CD-26-0001');
    await tick();
    bang('cùng mốc: ghép', m2.tai.getElementById('crmCdTen').getAttribute('value'), 'Tên soạn dở');
  });

  await ca('v931 tấm Bộ lọc mới: dán danh sách số điện thoại, Đếm thử và Lưu gửi đúng danh sách', async function () {
    var m = dungMoi(QL, { ds_khach_loc: { so: 2, mo_ta: 'Trong danh sách 3 số điện thoại', ds: [] }, luu_bo_loc: { ok: 1, name: 'BL-9' } });
    m.g.crmSheetBoLoc(null, function () {});
    dung('có ô dán số và dòng giải thích', !!mot(sheet(m), '#crmBlSdt') && chu(sheet(m)).indexOf('Hệ thống bỏ số trùng') >= 0);
    mot(sheet(m), '#crmBlTen').value = 'Khách hộp Tết 2026';
    mot(sheet(m), '#crmBlSdt').value = '0909123456\n84912345678, 0987654321;\n\n';
    bam(m, mot(sheet(m), '[data-crmbldem]'));
    await choDen(function () { return goiTen(m, 'ds_khach_loc').length; });
    bang('Đếm thử gửi danh sách số', JSON.parse(goiTen(m, 'ds_khach_loc')[0].ts.loc).sdt, ['0909123456', '84912345678', '0987654321']);
    bam(m, mot(sheet(m), '[data-crmblluu]'));
    await choDen(function () { return goiTen(m, 'luu_bo_loc').length; });
    var ts = goiTen(m, 'luu_bo_loc')[0].ts;
    bang('Lưu gửi tên và danh sách số', [ts.ten, JSON.parse(ts.loc).sdt], ['Khách hộp Tết 2026', ['0909123456', '84912345678', '0987654321']]);
  });

  await ca('v931 chiến dịch: công tắc Gọi cả khách chưa được hỏi chỉ hiện khi có kênh Gọi điện; Lưu gửi đúng cờ', async function () {
    var m = await moCd(QL, cdMau({ modified: '2026-12-21 09:00:00.000001' }), { luu_chien_dich: function (ts) { return cdMau({ goi_chua_hoi: JSON.parse(ts.dat).goi_chua_hoi }); } });
    var sw = mot(m.khung, '[data-crmcdchuahoi]');
    dung('có công tắc, mặc định tắt', !!sw && sw.getAttribute('aria-checked') === 'false');
    dung('nói rõ khách từ chối vẫn bị loại', chu(m.khung).indexOf('Khách đã từ chối và khách trong Danh sách không quảng cáo vẫn bị loại') >= 0);
    bam(m, sw);
    dung('bật', mot(m.khung, '[data-crmcdchuahoi]').getAttribute('aria-checked') === 'true');
    bam(m, mot(m.khung, '[data-crmcdluu]'));
    await choDen(function () { return goiTen(m, 'luu_chien_dich').length; });
    bang('lưu cờ bật', JSON.parse(goiTen(m, 'luu_chien_dich')[0].ts.dat).goi_chua_hoi, 1);
    var m2 = await moCd(QL, cdMau({ goi_chua_hoi: 1 }), { luu_chien_dich: function (ts) { return cdMau(); } });
    bam(m2, mot(m2.khung, '[data-crmcdk="goi"]'));
    dung('bỏ kênh Gọi điện: hết công tắc', !mot(m2.khung, '[data-crmcdchuahoi]'));
    bam(m2, mot(m2.khung, '[data-crmcdk="zalo"]'));
    bam(m2, mot(m2.khung, '[data-crmcdluu]'));
    await choDen(function () { return goiTen(m2, 'luu_chien_dich').length; });
    bang('không có kênh gọi thì cờ về 0', JSON.parse(goiTen(m2, 'luu_chien_dich')[0].ts.dat).goi_chua_hoi, 0);
    var m3 = await moCd(SALES, cdMau({ goi_chua_hoi: 1, trang_thai: 'Đang chạy' }));
    dung('đã chốt: chỉ hiện chữ, không có công tắc', !mot(m3.khung, '[data-crmcdchuahoi]') && chu(m3.khung).indexOf('Đang bật') >= 0);
  });

  console.log('\n' + ket.dat + ' ca đạt, ' + ket.hong + ' ca hỏng.');
  process.exit(ket.hong ? 1 : 0);
})();
