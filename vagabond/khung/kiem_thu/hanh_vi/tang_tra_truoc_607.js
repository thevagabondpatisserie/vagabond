/* Bo ca kiem HANH VI v607: khoi Hang tang ly do chon san (54-ly-do-tang.js)
 * va khoi So du tra truoc tren don (55-so-du-tra-truoc.js).
 *
 * CHAY THAT: nap NGUYEN hai tep 54, 55 vao DOM gia, va o nhom cuoi nap
 * nguyen 01-khung-app.js + 08-doanh-so-sales.js de bam chip tren man Chi
 * tiet don Sales. May chu la ban gia ghi lai tung loi goi. Ca kiem bam dung
 * chuoi thao tac cua Sales: chon chip loai, chon ly do, go nguoi nhan, bam
 * Luu; roi doc dung tham so may chu nhan duoc. Khong goi them ham nao cua
 * man ngoai chuoi do (AGENTS, bai hoc 06/09: ham goi "cho chac" che loi).
 *
 * Chay:  node vagabond/khung/kiem_thu/hanh_vi/tang_tra_truoc_607.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var domGia = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }

var ket = { dat: 0, hong: 0, loi: [] };
function dung(mo, dk) { if (!dk) throw new Error(mo + ': duoc false, mong true'); }
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; }
  catch (e) { ket.hong++; ket.loi.push(ten + '\n         ' + (e && e.stack ? e.stack.split('\n').slice(0, 4).join('\n         ') : String(e))); }
}
async function nghi() { for (var i = 0; i < 12; i++) await Promise.resolve(); await new Promise(function (r) { setImmediate(r); }); }

/* Dung y nguyen hang_tang.LY_DO_SAN va cai_dat() ben may chu. Ca kiem
   Python thu_tang_tra_truoc_607 chot rang bang nay trung bang may chu. */
var LY_DO = [
  ['V1', 'vip', 'Tặng sinh nhật khách', 'nguoi'], ['V2', 'vip', 'Quà lễ, Tết, Trung thu cho khách thân thiết', 'nguoi'],
  ['V3', 'vip', 'Quà cảm ơn khách quen', 'nguoi'], ['V4', 'vip', 'Đổi thẻ tích điểm (Croissant)', 'nguoi'],
  ['D1', 'den_bu', 'Giao trễ đơn', 'nguoi'], ['D2', 'den_bu', 'Sót món, sót đơn', 'nguoi'],
  ['D3', 'den_bu', 'Bánh hỏng, sai mẫu', 'nguoi'], ['D4', 'den_bu', 'Phục vụ nhầm tại quầy', 'nguoi'],
  ['M1', 'marketing', 'KOL, KOC đánh giá', 'kol'], ['M2', 'marketing', 'Giveaway, minigame', 'kol'],
  ['M3', 'marketing', 'Chụp hình, quay sản phẩm', 'kol'], ['T1', 'doi_tac', 'Quà doanh nghiệp, đối tác', 'doi_tac'],
  ['T2', 'doi_tac', 'Tài trợ sự kiện', 'doi_tac'], ['N1', 'noi_bo', 'Thử món, kiểm mẻ', ''],
  ['N2', 'noi_bo', 'Sinh nhật, phúc lợi nhân viên', 'nguoi'], ['N3', 'noi_bo', 'Ban giám đốc dùng, biếu', 'nguoi'],
  ['K1', 'khac', 'Từ thiện, cúng dường', ''], ['K2', 'khac', 'Khác', 'tay'],
];
var NHAN_CAN = { nguoi: 'Người nhận', kol: 'Tên KOL hoặc chương trình', doi_tac: 'Tên đối tác', tay: 'Lý do cụ thể' };
var CAI_DAT_TANG = {
  pt: 'Hàng tặng', loai_can_anh: ['den_bu'],
  chip_loai: [['vip', '⭐ Khách VIP'], ['den_bu', '🩹 Đền bù'], ['marketing', '📣 Marketing'], ['doi_tac', '🤝 Đối tác'],
    ['noi_bo', '🧑‍🍳 Nội bộ'], ['khac', '… Khác']].map(function (x) { return { k: x[0], ten: x[1] }; }),
  ly_do_san: LY_DO.map(function (r) {
    return { ma: r[0], loai: r[1], nhan: r[2], can: r[3], nhan_can: NHAN_CAN[r[3]] || '',
      toi_thieu: r[3] === 'tay' ? 10 : (r[3] ? 2 : 0) };
  }),
};

function mayChu(tuy) {
  tuy = tuy || {};
  var goi = [];
  return {
    goi: goi,
    cac: function (m) { return goi.filter(function (g) { return g.m === m; }); },
    api: function (m, a) {
      goi.push({ m: m, a: a });
      if (tuy[m]) { var r = tuy[m](a); return r instanceof Promise ? r : Promise.resolve(r); }
      if (m === 'vagabond.hang_tang.cai_dat') return Promise.resolve(CAI_DAT_TANG);
      /* v838: các ca v607 dựng như giám đốc tự lập (không qua bậc quản lý); bậc quản lý có ca riêng ở cuối tệp. */
      if (m === 'vagabond.hang_tang.goi_y') return Promise.resolve({ khach: 'Nguyễn Hoàng Việt', ghi_chu_pancake: 'Bánh tặng', so_anh: 0, tu_lap_khong_can: 1 });
      if (m === 'vagabond.hang_tang.luu_tang') return Promise.resolve({ ok: 1, cau_thieu: [] });
      if (m === 'vagabond.tra_truoc_khach.ap_dung') return Promise.resolve({ ok: 1 });
      return Promise.resolve({});
    },
  };
}

/* Nap rieng hai tep 54, 55 voi bo tro toi thieu. */
function khoiMoi(tuy) {
  var tl = domGia.taiLieuGia();
  var mc = mayChu(tuy);
  var tin = [];
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date,
    document: tl, setTimeout: function (f) { return 1; }, clearTimeout: function () {}, setInterval: function () { return 2; }, clearInterval: function () {},
    FileReader: function () {},
    __tin: tin, __mc: mc, __chonKhach: null, __chonSheet: null,
  };
  g.window = g;
  vm.createContext(g);
  vm.runInContext([
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast(s) { __tin.push("toast:" + s); }',
    'function busy() {}',
    'function baoTin(s) { __tin.push("baoTin:" + s); return Promise.resolve(); }', 'function nhamHoi() { return Promise.resolve({ k: "giu" }); }',
    'function money(x) { return String(x); }',
    'function errMsg(e) { return String((e && e.message) || e); }',
    'function api(m, a) { return __mc.api(m, a); }',
    'function sheetTimKhach(t, cb) { __tin.push("sheet:" + t); if (__chonKhach) cb(__chonKhach); }',
    'function sheet(t, ds, cur, cb, tim) { __tin.push("sheetChon:" + t + ":" + ds.length + ":" + tim); if (__chonSheet != null) cb(ds[__chonSheet]); }',
  ].join('\n'), g);
  vm.runInContext(doc('54-ly-do-tang.js'), g);
  vm.runInContext(doc('55-so-du-tra-truoc.js'), g);
  return {
    g: g, tl: tl, mc: mc, tin: tin,
    dat: function (html) { var o = tl.createElement('div'); o.innerHTML = html; tl.body.appendChild(o); return o; },
    mot: function (chon) { var r = tl.body.querySelectorAll(chon); if (r.length !== 1) throw new Error('mong dung 1 ' + chon + ', co ' + r.length); return r[0]; },
    tat: function (chon) { return tl.body.querySelectorAll(chon); },
    bam: async function (el) { el.dispatchEvent(domGia.suKien('click', {}, el)); await nghi(); await nghi(); },
    go: async function (el, v) { el.value = v; el.dispatchEvent(domGia.suKien('input', {}, el)); await nghi(); },
  };
}

function donTang(them) {
  return Object.assign({ name: 'SI-95631', docstatus: 0, vgb_pt_thanh_toan: 'Hàng tặng', grand_total: 750000,
    customer: 'KL001', customer_name: 'Nguyễn Hoàng Việt' }, them || {});
}

async function moKhoiTang(tuy, them, ghiChu) {
  var k = khoiMoi(tuy);
  k.dat('<div id="pbTgForm">Đang tải</div>');
  k.sauLuu = [];
  await k.g.tangGan('pb', donTang(them), ghiChu ? function () { return ghiChu; } : null,
    function (kq) { k.sauLuu.push(kq); });
  await nghi();
  return k;
}

function chuTrongKhoi(k) { return k.tl.getElementById('pbTgForm').innerHTML; }

(async function () {
  await ca('Đơn tặng chưa khai: bấm Lưu không gọi máy chủ, nói rõ chọn loại', async function () {
    var k = await moKhoiTang();
    dung('có sáu chip loại', k.tat('[data-tgl]').length === 6);
    bang('chưa có lý do nào khi chưa chọn loại', k.tat('[data-tgm]').length, 0);
    await k.bam(k.mot('#pbTgLuu'));
    bang('không gọi luu_tang', k.mc.cac('vagabond.hang_tang.luu_tang').length, 0);
    dung('nhắc chọn loại', k.tin.indexOf('toast:Chọn loại tặng.') >= 0);
  });

  await ca('Khách VIP, Tặng sinh nhật: người nhận lấy sẵn tên khách, lưu đúng một lần với mã và người nhận', async function () {
    var k = await moKhoiTang(null, null, 'ghi chú bill');
    await k.bam(k.mot('[data-tgl="vip"]'));
    bang('đúng bốn lý do của loại VIP', k.tat('[data-tgm]').map(function (b) { return b.getAttribute('data-tgm'); }),
      ['V1', 'V2', 'V3', 'V4']);
    await k.bam(k.mot('[data-tgm="V1"]'));
    bang('ô người nhận điền sẵn tên khách', k.mot('#pbTgThem').value || k.mot('#pbTgThem').getAttribute('value'), 'Nguyễn Hoàng Việt');
    dung('xem trước câu sẽ lưu', chuTrongKhoi(k).indexOf('Tặng sinh nhật khách: Nguyễn Hoàng Việt') >= 0);
    await k.bam(k.mot('#pbTgLuu'));
    var g = k.mc.cac('vagabond.hang_tang.luu_tang');
    bang('gọi luu_tang đúng một lần', g.length, 1);
    bang('tham số gửi lên', [g[0].a.name, g[0].a.ma_ly_do, g[0].a.them, g[0].a.ghi_chu],
      ['SI-95631', 'V1', 'Nguyễn Hoàng Việt', 'ghi chú bill']);
    bang('không gọi cửa cũ pos_chot', k.mc.cac('vagabond.ban_hang.pos_chot').length, 0);
    bang('chạy tiếp sau khi lưu', k.sauLuu.length, 1);
  });

  await ca('Đền bù chưa có ảnh: không lưu; đơn đã có ảnh trên máy chủ thì lưu được', async function () {
    var k = await moKhoiTang();
    await k.bam(k.mot('[data-tgl="den_bu"]'));
    await k.bam(k.mot('[data-tgm="D3"]'));
    await k.bam(k.mot('#pbTgLuu'));
    bang('không gọi luu_tang khi thiếu ảnh', k.mc.cac('vagabond.hang_tang.luu_tang').length, 0);
    dung('nói rõ thiếu ảnh', k.tin.some(function (t) { return t.indexOf('ảnh chứng minh') >= 0; }));
    var k2 = await moKhoiTang({ 'vagabond.hang_tang.goi_y': function () { return { khach: 'Chị Mai', ghi_chu_pancake: '', so_anh: 1, tu_lap_khong_can: 1 }; } });
    await k2.bam(k2.mot('[data-tgl="den_bu"]'));
    await k2.bam(k2.mot('[data-tgm="D3"]'));
    await k2.bam(k2.mot('#pbTgLuu'));
    bang('có ảnh rồi thì gửi', k2.mc.cac('vagabond.hang_tang.luu_tang').map(function (g) { return [g.a.ma_ly_do, g.a.them]; }),
      [['D3', 'Chị Mai']]);
  });

  await ca('Lý do Khác: gõ ngắn bị chặn tại chỗ, đủ 10 ký tự thì gửi', async function () {
    var k = await moKhoiTang();
    await k.bam(k.mot('[data-tgl="khac"]'));
    await k.bam(k.mot('[data-tgm="K2"]'));
    await k.go(k.mot('#pbTgThem'), 'tặng ai');
    dung('dòng thiếu hiện', k.mot('#pbTgThieu').style.display === 'block');
    await k.bam(k.mot('#pbTgLuu'));
    bang('chưa gọi', k.mc.cac('vagabond.hang_tang.luu_tang').length, 0);
    await k.go(k.mot('#pbTgThem'), 'Tặng chủ nhà mặt bằng dịp khai trương');
    dung('dòng thiếu ẩn', k.mot('#pbTgThieu').style.display === 'none');
    await k.bam(k.mot('#pbTgLuu'));
    bang('gửi đúng', k.mc.cac('vagabond.hang_tang.luu_tang').map(function (g) { return [g.a.ma_ly_do, g.a.them]; }),
      [['K2', 'Tặng chủ nhà mặt bằng dịp khai trương']]);
  });

  await ca('Ghi chú Pancake chỉ hiện để bấm chép, không tự đổ vào ô', async function () {
    var k = await moKhoiTang();
    dung('ghi chú Pancake hiện', chuTrongKhoi(k).indexOf('Ghi chú Pancake: &quot;Bánh tặng&quot;') >= 0 ||
      chuTrongKhoi(k).indexOf('Bánh tặng') >= 0);
    await k.bam(k.mot('[data-tgl="marketing"]'));
    await k.bam(k.mot('[data-tgm="M1"]'));
    bang('ô KOL trống, không tự chép', k.mot('#pbTgThem').getAttribute('value'), '');
    await k.bam(k.mot('[data-tgchep]'));
    bang('bấm Chép vào thì mới có', k.mot('#pbTgThem').getAttribute('value'), 'Bánh tặng');
  });

  await ca('Đơn cũ gõ tay tự do (không có mã): giữ loại, không tự đổ ghi chú Pancake, người nhận lấy tên khách', async function () {
    var k = await moKhoiTang(null, { vgb_tang_loai: 'vip', vgb_tang_ly_do: 'Bánh tặng' });
    dung('chip VIP đang chọn', k.mot('[data-tgl="vip"]').getAttribute('style').indexOf('font-weight:700') >= 0);
    await k.bam(k.mot('[data-tgm="V1"]'));
    bang('người nhận là tên khách, không phải ghi chú Pancake', k.mot('#pbTgThem').getAttribute('value'), 'Nguyễn Hoàng Việt');
  });

  await ca('Mở lại đơn đã khai: chọn lại đúng loại, lý do và phần người nhận', async function () {
    var k = await moKhoiTang(null, { vgb_tang_loai: 'marketing', vgb_tang_ma_ly_do: 'M1', vgb_tang_ly_do: 'KOL, KOC đánh giá: Linh Ngọc Đàm' });
    dung('chip Marketing đang chọn', k.mot('[data-tgl="marketing"]').getAttribute('style').indexOf('font-weight:700') >= 0);
    bang('phần thêm tách lại đúng', k.mot('#pbTgThem').getAttribute('value'), 'Linh Ngọc Đàm');
  });

  await ca('Máy chủ từ chối: báo lỗi, không chạy bước sau lưu', async function () {
    var k = await moKhoiTang({ 'vagabond.hang_tang.luu_tang': function () { return Promise.reject(new Error('Đơn đã ghi sổ')); } });
    await k.bam(k.mot('[data-tgl="noi_bo"]'));
    await k.bam(k.mot('[data-tgm="N1"]'));
    await k.bam(k.mot('#pbTgLuu'));
    dung('báo lỗi', k.tin.indexOf('baoTin:Đơn đã ghi sổ') >= 0);
    bang('không chạy tiếp', k.sauLuu.length, 0);
  });

  /* ---------------- So du tra truoc tren don ---------------- */
  async function moSoDu(soDu, them) {
    var k = khoiMoi({ 'vagabond.tra_truoc_khach.so_du': function (a) { k.hoi = a; return soDu; } });
    k.dat('<div id="dsvSoDu"></div>');
    k.sauLuu = 0;
    await k.g.sdtKhoiDon('dsv', Object.assign({ name: 'SI-1', grand_total: 1250000, customer: 'KL040476', customer_name: 'Mỹ Dung' }, them || {}),
      ['Tiền mặt', 'Chuyển khoản', 'Hàng tặng', 'Công nợ', 'Số dư trả trước'], function () { k.sauLuu++; });
    await nghi();
    return k;
  }

  await ca('Đủ số dư: trừ cả đơn, lưu một lần không kèm phương thức phụ', async function () {
    var k = await moSoDu({ kha_dung_tam: 48987500, cho_ghi_so: 0 });
    bang('hỏi số dư đúng khách và trừ chính đơn này', [k.hoi.khach, k.hoi.si], ['KL040476', 'SI-1']);
    bang('không bắt chọn phần còn lại', k.tat('[data-sdtpc]').length, 0);
    await k.bam(k.mot('[data-sdtluu]'));
    bang('gửi áp số dư', k.mc.cac('vagabond.tra_truoc_khach.ap_dung').map(function (g) { return [g.a.si_name, g.a.khach, g.a.pt_con_lai]; }),
      [['SI-1', 'KL040476', '']]);
    bang('chạy tiếp', k.sauLuu, 1);
  });

  await ca('Thiếu số dư: phải chọn phương thức phần còn lại, chip không có Hàng tặng, Công nợ, Số dư', async function () {
    var k = await moSoDu({ kha_dung_tam: 300000, cho_ghi_so: 0 });
    bang('chip phần còn lại', k.tat('[data-sdtpc]').map(function (b) { return b.getAttribute('data-sdtpc'); }), ['Tiền mặt', 'Chuyển khoản']);
    await k.bam(k.mot('[data-sdtluu]'));
    bang('chưa chọn thì không gửi', k.mc.cac('vagabond.tra_truoc_khach.ap_dung').length, 0);
    await k.bam(k.mot('[data-sdtpc="Chuyển khoản"]'));
    await k.bam(k.mot('[data-sdtluu]'));
    bang('gửi kèm phương thức phần còn lại', k.mc.cac('vagabond.tra_truoc_khach.ap_dung').map(function (g) { return g.a.pt_con_lai; }), ['Chuyển khoản']);
  });

  await ca('Đơn đang mang khách lẻ: phải chọn khách trước, chọn xong mới hỏi số dư khách đó', async function () {
    var k = khoiMoi({ 'vagabond.tra_truoc_khach.so_du': function (a) { k.hoi = a; return { kha_dung_tam: 5000000 }; } });
    k.g.__chonKhach = { name: 'KL040476', customer_name: 'Mỹ Dung' };
    k.dat('<div id="pbSoDu"></div>');
    await k.g.sdtKhoiDon('pb', { name: 'SI-2', grand_total: 100000, customer: 'Khách lẻ Online' }, ['Tiền mặt'], null);
    await nghi();
    bang('chưa hỏi số dư', k.mc.cac('vagabond.tra_truoc_khach.so_du').length, 0);
    bang('chưa có nút lưu', k.tat('[data-sdtluu]').length, 0);
    await k.bam(k.mot('[data-sdtkh]'));
    await nghi();
    bang('hỏi số dư của khách vừa chọn', k.hoi && k.hoi.khach, 'KL040476');
    bang('có nút lưu', k.tat('[data-sdtluu]').length, 1);
  });

  await ca('Khách chưa có số dư: không có nút lưu, nói rõ đi nạp', async function () {
    var k = await moSoDu({ kha_dung_tam: 0 });
    bang('không có nút lưu', k.tat('[data-sdtluu]').length, 0);
    dung('nói rõ', k.tl.getElementById('dsvSoDu').innerHTML.indexOf('chưa còn số dư') >= 0);
  });

  /* ---------------- Man Chi tiet don Sales that ---------------- */
  var GIA_RONG = ['khachTrenDon', 'khachMotDong', 'veKhachNo', 'dsvTaiHt', 'dsvVeHt', 'dsvKhoiHt', 'dsvVeThayThe',
    'dsvVeThu', 'dsvVeDiem', 'dsvVeTruDiem', 'dsvTheAnh', 'dsvHoiHt', 'dsvGanTruDiem', 'dsvGanHt', 'dsvChayDongHo',
    'dsvnNapKhoiHd', 'dsvnKhoiHd', 'dsvOSo', 'dsvNapLai', 'dsvTaiThe', 'ttnVe', 'tkNapKhoi', 'tkKhoiChiTiet',
    'promptSheet', 'posXinPhep', 'posTaiKhoan', 'posQrUrl', 'posNoiDungCk', 'hopKhung', 'hoanMoFormHuy', 'hoanMoFormDu', 'hoanMoForm',
    'hddtChoXuatChu', 'hdGanBind', 'hdAiLamGi', 'dstGanNganCach', 'dstDiemDs', 'dstSoThuan', 'dstNganCach', 'dsTayDoc',
    'veOMtc', 'xacNhan', 'confirmSheet', 'dsvGanThe', 'veTruDiem', 'sheetTimKhach'];
  function manSales(don) {
    var tl = domGia.taiLieuGia();
    var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
    var mc = mayChu({
      'frappe.client.get': function () { return don; },
      'vagabond.ban_hang.cau_hinh_ban_hang': function () {
        return { pt: [{ v: 'Tiền mặt' }, { v: 'Chuyển khoản' }, { v: 'Hàng tặng' }, { v: 'Số dư trả trước' }],
          pt_pancake: ['Tiền mặt', 'Chuyển khoản', 'Hàng tặng', 'Số dư trả trước'], nguon: [] };
      },
      'vagabond.tra_truoc_khach.so_du': function () { return { kha_dung_tam: 9000000 }; },
    });
    var tin = [];
    var g = {
      console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
      Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date,
      document: tl, frappe: { session: { user: 'sales@vagabond.vn' } },
      location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace: function () {} },
      history: { pushState: function () {}, replaceState: function () {}, back: function () {} },
      requestAnimationFrame: function (f) { f(); },
      /* Chip phuong thuc ve lai cac khoi bang setTimeout(0): chay ngay de ca
         kiem thay dung cai Sales thay sau mot nhip. */
      setTimeout: function (f) { if (typeof f === 'function') f(); return 1; }, clearTimeout: function () {},
      setInterval: function () { return 1; }, clearInterval: function () {},
    };
    g.window = g;
    vm.createContext(g);
    vm.runInContext([
      'var root = document.getElementById("vgb");',
      'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
      'function toast(s) { __tin.push("toast:" + s); }', 'function busy() {}',
      'function baoTin(s) { __tin.push("baoTin:" + s); return Promise.resolve(); }', 'function nhamHoi() { return Promise.resolve({ k: "giu" }); }', 'function dSkin() {}',
      'function money(x) { return String(x); }', 'function num(x) { return Number(x) || 0; }',
      'function today() { return "2026-10-20"; }', 'function posNgayVn(x) { return x; }', 'function hasRole() { return true; }',
      'function errMsg(e) { return String((e && e.message) || e); }', 'function api(m, a) { return __mc.api(m, a); }',
      'var DS_MAU_HD = {}, KHACH_NO = {}, XHD_NHAC_MST = "nhắc";', 'async function scrHome() { frame(APPNAME, "<div></div>"); }',
    ].concat(GIA_RONG.map(function (t) { return 'function ' + t + '() { return ""; }'; })).join('\n'),
    Object.assign(g, { __tin: tin, __mc: mc }));
    vm.runInContext(doc('01-khung-app.js'), g);
    require('./nap_quyen_vao_that.cjs')(g);
    /* v617: màn Chi tiết đơn vẽ thanh bước bằng veBuoc THẬT của 15-khuon-danh-sach.js. */
    vm.runInContext((function () { var s = doc('15-khuon-danh-sach.js'), i = s.indexOf('function veBuoc('); return s.slice(i, s.indexOf('\nfunction ', i + 10)); })(), g);
    ['posCfgCk', 'posLaCk'].forEach(function (t) { vm.runInContext(layHam(t), g); });
    vm.runInContext(doc('08-doanh-so-sales.js'), g);
    vm.runInContext(doc('54-ly-do-tang.js'), g);
    vm.runInContext(doc('55-so-du-tra-truoc.js'), g);
    return { g: g, tl: tl, mc: mc, tin: tin,
      mot: function (chon) { var r = tl.body.querySelectorAll(chon); if (r.length !== 1) throw new Error('mong dung 1 ' + chon + ', co ' + r.length); return r[0]; },
      bam: async function (el) { el.dispatchEvent(domGia.suKien('click', {}, el)); await nghi(); await nghi(); },
      tat: function (chon) { return tl.body.querySelectorAll(chon); },
      go: async function (el, v) { el.value = v; el.dispatchEvent(domGia.suKien('input', {}, el)); await nghi(); await nghi(); } };
  }
  function donSales(them) {
    return Object.assign({ name: 'ACC-SINV-2026-00009', docstatus: 0, posting_date: '2026-10-20', custom_nguon: 'Pancake',
      custom_pancake_display_id: '95631', items: [{ item_name: 'Bánh', qty: 1, rate: 750000, price_list_rate: 750000, amount: 750000 }],
      grand_total: 750000, vgb_pt_thanh_toan: 'Tiền mặt', customer: 'KL040476', customer_name: 'Mỹ Dung' }, them || {});
  }

  await ca('Màn Doanh thu Sales: bấm chip Hàng tặng thì khối lý do chọn sẵn hiện, lưu qua luu_tang', async function () {
    var app = manSales(donSales());
    await app.g.scrDsView('ACC-SINV-2026-00009'); await nghi(); await nghi();
    var ot = app.tl.getElementById('dsvTang');
    dung('có khối Hàng tặng', !!ot);
    bang('khối đang ẩn khi chọn Tiền mặt', ot.style.display, 'none');
    await app.bam(app.mot('#dsvPt [data-pt="Hàng tặng"]'.replace('#dsvPt ', '')));
    bang('khối hiện sau khi bấm chip', ot.style.display, 'block');
    await app.bam(app.mot('[data-tgl="noi_bo"]'));
    await app.bam(app.mot('[data-tgm="N1"]'));
    await app.bam(app.mot('#dsvTgLuu'));
    bang('lưu qua một cửa', app.mc.cac('vagabond.hang_tang.luu_tang').map(function (g) { return [g.a.name, g.a.ma_ly_do]; }),
      [['ACC-SINV-2026-00009', 'N1']]);
    bang('không đi cửa luu_thanh_toan', app.mc.cac('vagabond.ban_hang.luu_thanh_toan').length, 0);
  });

  await ca('Màn Doanh thu Sales: bấm chip Số dư trả trước thì khối số dư hiện và hỏi đúng khách trên đơn', async function () {
    var app = manSales(donSales());
    await app.g.scrDsView('ACC-SINV-2026-00009'); await nghi(); await nghi();
    var os = app.tl.getElementById('dsvSoDu');
    bang('ẩn lúc đầu', os.style.display, 'none');
    await app.bam(app.mot('[data-pt="Số dư trả trước"]'));
    await nghi();
    bang('hiện sau khi bấm', os.style.display, 'block');
    bang('hỏi số dư đúng khách', app.mc.cac('vagabond.tra_truoc_khach.so_du').map(function (g) { return g.a.khach; }).slice(-1), ['KL040476']);
    await app.bam(app.mot('[data-sdtluu]'));
    bang('áp số dư', app.mc.cac('vagabond.tra_truoc_khach.ap_dung').map(function (g) { return [g.a.khach, g.a.pt_con_lai]; }), [['KL040476', '']]);
  });

  await ca('Màn Nạp tiền: thiếu khách hay thiếu ảnh thì không lập phiếu; đủ thì gửi đúng khách, số tiền, nguồn', async function () {
    var app = manSales(donSales());
    app.mc.api = (function (cu) {
      return function (m, a) {
        if (m === 'vagabond.tra_truoc_khach.cai_dat') {
          app.mc.goi.push({ m: m, a: a });
          return Promise.resolve({ nguon: [
            { ma: 'ck_cty', nhan: 'Chuyển khoản vào tài khoản công ty', can_anh: 1, can_quay: 0, giai_thich: '' },
            { ma: 'gd_thu_ho', nhan: 'Tài khoản cá nhân Giám đốc', can_anh: 1, can_quay: 0, giai_thich: '' }],
            quay: [], thieu_tk_gd: 0 });
        }
        if (m === 'vagabond.tra_truoc_khach.tao_phieu_nap' || m === 'vagabond.tra_truoc_khach.so_khach') {
          app.mc.goi.push({ m: m, a: a });
          return Promise.resolve({ ok: 1, dong: [] });
        }
        return cu(m, a);
      };
    })(app.mc.api);
    app.g.xacNhan = function () { return Promise.resolve(true); };
    app.g.sheetTimKhach = function (t, cb) { cb({ name: 'KL040476', customer_name: 'Mỹ Dung' }); };
    await app.g.scrSoDuNap(); await nghi();
    await app.bam(app.mot('#sdtLuuNap'));
    bang('thiếu khách: không lập', app.mc.cac('vagabond.tra_truoc_khach.tao_phieu_nap').length, 0);
    await app.bam(app.mot('#sdtChonKh')); await nghi();
    app.mot('#sdtSoTien').value = '50.000.000';
    await app.bam(app.mot('[data-sdtng="gd_thu_ho"]')); await nghi();
    await app.bam(app.mot('#sdtLuuNap'));
    bang('thiếu ảnh: không lập', app.mc.cac('vagabond.tra_truoc_khach.tao_phieu_nap').length, 0);
    dung('nhắc đính ảnh', app.tin.some(function (t) { return t.indexOf('Đính ảnh') >= 0; }));
    app.g.sdtNap.anh = [{ ten: 'ck.jpg', noi_dung: 'data:image/jpeg;base64,AAA' }];
    await app.bam(app.mot('#sdtLuuNap'));
    var g = app.mc.cac('vagabond.tra_truoc_khach.tao_phieu_nap');
    bang('lập đúng một phiếu', g.length, 1);
    bang('tham số', [g[0].a.khach, g[0].a.so_tien, g[0].a.nguon, JSON.parse(g[0].a.anh).length], ['KL040476', 50000000, 'gd_thu_ho', 1]);
  });

  /* v615 (anh Việt 27/10/2026: "Không biết khai chỗ này ở đâu? ... mở luôn ô để khai ngay
     bên cạnh"). Chuỗi thao tác thật của kế toán: chọn Tài khoản cá nhân Giám đốc, thấy
     lời báo thiếu, bấm Chọn tài khoản, gõ tìm, bấm tài khoản, đồng ý; rồi lập phiếu. */
  function manNapTkGd(suaDuoc, luuLoi) {
    var app = manSales(donSales());
    var cd = { nguon: [{ ma: 'gd_thu_ho', nhan: 'Tài khoản cá nhân Giám đốc', can_anh: 1, can_quay: 0, giai_thich: '' }],
      quay: [], thieu_tk_gd: 1, sua_tk_gd: suaDuoc ? 1 : 0 };
    app.mc.api = (function (cu) {
      return function (m, a) {
        if (m === 'vagabond.tra_truoc_khach.cai_dat') { app.mc.goi.push({ m: m, a: a }); return Promise.resolve(cd); }
        if (m === 'vagabond.tra_truoc_khach.tim_tk_gd') {
          app.mc.goi.push({ m: m, a: a });
          var ds = [{ name: '1388 - Phải thu Giám đốc - VGB', ten: 'Phải thu Giám đốc', so: '1388' },
            { name: '1381 - Tài sản thiếu chờ xử lý - VGB', ten: 'Tài sản thiếu chờ xử lý', so: '1381' }];
          return Promise.resolve(ds.filter(function (x) { return !a.tu || x.name.indexOf(a.tu) >= 0; }));
        }
        if (m === 'vagabond.tra_truoc_khach.luu_tk_gd') {
          app.mc.goi.push({ m: m, a: a });
          return luuLoi ? Promise.reject(new Error(luuLoi)) : Promise.resolve({ ok: 1, tk: a.tk });
        }
        if (m === 'vagabond.tra_truoc_khach.tao_phieu_nap' || m === 'vagabond.tra_truoc_khach.so_khach') {
          app.mc.goi.push({ m: m, a: a }); return Promise.resolve({ ok: 1, dong: [] });
        }
        return cu(m, a);
      };
    })(app.mc.api);
    app.g.xacNhan = function () { return Promise.resolve(true); };
    app.g.sheetTimKhach = function (t, cb) { cb({ name: 'KL040476', customer_name: 'Mỹ Dung' }); };
    return app;
  }

  await ca('v615 kế toán: thiếu tài khoản Giám đốc thu hộ thì chọn ngay trên màn nạp, lưu đúng tài khoản, lời báo biến mất', async function () {
    var app = manNapTkGd(true);
    await app.g.scrSoDuNap(); await nghi();
    await app.bam(app.mot('[data-sdtng="gd_thu_ho"]')); await nghi();
    dung('lời báo nói rõ chọn ngay ở đây', app.tl.getElementById('vgb').innerHTML.indexOf('Chọn ngay ở đây') >= 0);
    bang('không còn câu bảo vào Cài đặt', app.tl.getElementById('vgb').innerHTML.indexOf('trong Cài đặt. Nhờ kế toán khai'), -1);
    await app.bam(app.mot('#sdtChonTkGd')); await nghi();
    bang('mở hộp chọn: hỏi danh sách một lần', app.mc.cac('vagabond.tra_truoc_khach.tim_tk_gd').length, 1);
    await app.go(app.mot('#sdtTimTk'), '1388'); await nghi();
    bang('gõ 1388: còn đúng một tài khoản', app.tat('[data-tkgd]').length, 1);
    await app.bam(app.mot('[data-tkgd="1388 - Phải thu Giám đốc - VGB"]')); await nghi();
    bang('lưu đúng tài khoản', app.mc.cac('vagabond.tra_truoc_khach.luu_tk_gd').map(function (g) { return g.a.tk; }),
      ['1388 - Phải thu Giám đốc - VGB']);
    bang('hộp chọn đã đóng', app.tat('#sdtTimTk').length, 0);
    bang('màn vẽ lại không còn lời báo thiếu', app.tat('#sdtChonTkGd').length, 0);
    dung('báo đã lưu', app.tin.some(function (t) { return t.indexOf('Đã lưu tài khoản 1388') >= 0; }));
    await app.bam(app.mot('#sdtChonKh')); await nghi();
    app.mot('#sdtSoTien').value = '30.000.000';
    app.g.sdtNap.anh = [{ ten: 'ck.jpg', noi_dung: 'data:image/jpeg;base64,AAA' }];
    await app.bam(app.mot('#sdtLuuNap')); await nghi();
    bang('lập phiếu nạp Giám đốc thu hộ', app.mc.cac('vagabond.tra_truoc_khach.tao_phieu_nap').map(function (g) { return g.a.nguon; }), ['gd_thu_ho']);
  });

  await ca('v615 kế toán: máy chủ từ chối tài khoản thì giữ hộp chọn, hiện lời máy chủ, không coi là đã khai', async function () {
    var app = manNapTkGd(true, 'Tài khoản 1381 đang theo dõi theo đối tượng.');
    await app.g.scrSoDuNap(); await nghi();
    await app.bam(app.mot('[data-sdtng="gd_thu_ho"]')); await nghi();
    await app.bam(app.mot('#sdtChonTkGd')); await nghi();
    await app.bam(app.mot('[data-tkgd="1381 - Tài sản thiếu chờ xử lý - VGB"]')); await nghi();
    dung('hiện lời máy chủ', app.tin.some(function (t) { return t.indexOf('theo dõi theo đối tượng') >= 0; }));
    bang('hộp chọn vẫn mở', app.tat('#sdtTimTk').length, 1);
    bang('vẫn đánh dấu thiếu', app.g.SDT_CD.thieu_tk_gd, 1);
  });

  await ca('v615 Codex #507 P1: lần tìm sau hỏng thì báo lỗi, bỏ kết quả cũ, không cho chọn tài khoản ngoài kết quả tìm', async function () {
    var app = manNapTkGd(true);
    var lan = 0;
    app.mc.api = (function (cu) {
      return function (m, a) {
        if (m === 'vagabond.tra_truoc_khach.tim_tk_gd' && ++lan === 2) { app.mc.goi.push({ m: m, a: a }); return Promise.reject(new Error('Mất kết nối')); }
        return cu(m, a);
      };
    })(app.mc.api);
    await app.g.scrSoDuNap(); await nghi();
    await app.bam(app.mot('[data-sdtng="gd_thu_ho"]')); await nghi();
    await app.bam(app.mot('#sdtChonTkGd')); await nghi();
    bang('lần đầu: hai tài khoản', app.tat('[data-tkgd]').length, 2);
    await app.go(app.mot('#sdtTimTk'), '1388'); await nghi();
    bang('tìm hỏng: không còn dòng nào bấm chọn được', app.tat('[data-tkgd]').length, 0);
    dung('tìm hỏng: báo lỗi và cách thử lại', app.tat('[data-tkloi]').length === 1);
    await app.go(app.mot('#sdtTimTk'), '1388'); await nghi();
    bang('gõ lại được: hết lời báo lỗi', app.tat('[data-tkloi]').length, 0);
    bang('gõ lại được: đúng kết quả của chữ vừa gõ', app.tat('[data-tkgd]').length, 1);
  });

  await ca('v615 Codex #507: kết quả lần gõ trước về muộn không đè kết quả lần gõ sau', async function () {
    var app = manNapTkGd(true);
    var treo = null;
    app.mc.api = (function (cu) {
      return function (m, a) {
        if (m === 'vagabond.tra_truoc_khach.tim_tk_gd' && a.tu === '13') {
          app.mc.goi.push({ m: m, a: a });
          return new Promise(function (ok) { treo = function () { ok([{ name: 'A', ten: 'A', so: '' }, { name: 'B', ten: 'B', so: '' }]); }; });
        }
        return cu(m, a);
      };
    })(app.mc.api);
    await app.g.scrSoDuNap(); await nghi();
    await app.bam(app.mot('[data-sdtng="gd_thu_ho"]')); await nghi();
    await app.bam(app.mot('#sdtChonTkGd')); await nghi();
    await app.go(app.mot('#sdtTimTk'), '13'); await nghi();
    await app.go(app.mot('#sdtTimTk'), '1388'); await nghi();
    bang('kết quả của 1388', app.tat('[data-tkgd]').length, 1);
    treo(); await nghi(); await nghi();
    bang('lần gõ 13 về muộn: vẫn là kết quả của 1388', app.tat('[data-tkgd="1388 - Phải thu Giám đốc - VGB"]').length, 1);
    bang('không lẫn kết quả cũ', app.tat('[data-tkgd="A"]').length, 0);
  });

  await ca('v615 Codex #507 vòng 2: đang chờ kết quả tìm thì không còn dòng cũ nào bấm chọn được', async function () {
    var app = manNapTkGd(true);
    var treo = null;
    app.mc.api = (function (cu) {
      return function (m, a) {
        if (m === 'vagabond.tra_truoc_khach.tim_tk_gd' && a.tu === '1388') {
          app.mc.goi.push({ m: m, a: a });
          return new Promise(function (ok) { treo = function () { cu(m, a).then(ok); }; });
        }
        return cu(m, a);
      };
    })(app.mc.api);
    await app.g.scrSoDuNap(); await nghi();
    await app.bam(app.mot('[data-sdtng="gd_thu_ho"]')); await nghi();
    await app.bam(app.mot('#sdtChonTkGd')); await nghi();
    bang('lần đầu: hai tài khoản', app.tat('[data-tkgd]').length, 2);
    await app.go(app.mot('#sdtTimTk'), '1388'); await nghi();
    bang('đang chờ: không dòng nào bấm chọn được', app.tat('[data-tkgd]').length, 0);
    bang('đang chờ: có dòng đang tìm', app.tat('[data-tkdang]').length, 1);
    treo(); await nghi(); await nghi();
    bang('kết quả về: đúng một tài khoản của 1388', app.tat('[data-tkgd]').length, 1);
    bang('hết dòng đang tìm', app.tat('[data-tkdang]').length, 0);
  });

  await ca('v615 Sales không có quyền: không có nút chọn, lời báo chỉ đúng người và đúng chỗ', async function () {
    var app = manNapTkGd(false);
    await app.g.scrSoDuNap(); await nghi();
    await app.bam(app.mot('[data-sdtng="gd_thu_ho"]')); await nghi();
    bang('không có nút chọn tài khoản', app.tat('#sdtChonTkGd').length, 0);
    dung('chỉ rõ kế toán chọn ngay trên màn này', app.tl.getElementById('vgb').innerHTML.indexOf('Nhờ kế toán mở màn Nạp tiền trả trước') >= 0);
  });

  await ca('Codex #493 vòng 3: lần Lưu đầu mất phản hồi, bấm lại gửi CÙNG mã lần gửi; lập xong thì form mới có mã mới', async function () {
    var app = manSales(donSales());
    var lan = 0;
    app.mc.api = (function (cu) {
      return function (m, a) {
        if (m === 'vagabond.tra_truoc_khach.cai_dat') {
          app.mc.goi.push({ m: m, a: a });
          return Promise.resolve({ nguon: [{ ma: 'tien_mat', nhan: 'Tiền mặt tại quầy', can_anh: 0, can_quay: 1, giai_thich: '' }],
            quay: [{ ma: 'TCV', ten: 'Trần Cao Vân' }], thieu_tk_gd: 0 });
        }
        if (m === 'vagabond.tra_truoc_khach.tao_phieu_nap') {
          app.mc.goi.push({ m: m, a: a });
          lan++;
          /* Lần đầu máy chủ ĐÃ lập nhưng phản hồi mất giữa đường. */
          if (lan === 1) return Promise.reject(new Error('Mất kết nối'));
          return Promise.resolve({ ok: 1, doctype: 'Payment Entry', name: 'ACC-PAY-1', trung: 1 });
        }
        if (m === 'vagabond.tra_truoc_khach.so_khach') { app.mc.goi.push({ m: m, a: a }); return Promise.resolve({ dong: [] }); }
        return cu(m, a);
      };
    })(app.mc.api);
    app.g.xacNhan = function () { return Promise.resolve(true); };
    app.g.sheetTimKhach = function (t, cb) { cb({ name: 'KL040476', customer_name: 'Mỹ Dung' }); };
    await app.g.scrSoDuNap(); await nghi();
    await app.bam(app.mot('#sdtChonKh')); await nghi();
    app.mot('#sdtSoTien').value = '2.000.000';
    await app.bam(app.mot('[data-sdtng="tien_mat"]')); await nghi();
    await app.bam(app.mot('[data-sdtq="TCV"]')); await nghi();
    await app.bam(app.mot('#sdtLuuNap')); await nghi();
    await app.bam(app.mot('#sdtLuuNap')); await nghi();
    var g = app.mc.cac('vagabond.tra_truoc_khach.tao_phieu_nap');
    bang('hai lần gửi', g.length, 2);
    dung('có mã lần gửi: ' + g[0].a.ma_lan, /^[a-z0-9-]{16,64}$/.test(String(g[0].a.ma_lan)));
    bang('lần bấm lại dùng đúng mã cũ', g[1].a.ma_lan, g[0].a.ma_lan);
    dung('báo đã lập ở lần trước', app.tin.some(function (t) { return t.indexOf('đã lập ở lần bấm trước') >= 0; }));
    /* Form mới sau khi lập xong: mã mới. */
    await app.g.scrSoDuNap(); await nghi();
    dung('form mới có mã khác', app.g.sdtNap.ma_lan && app.g.sdtNap.ma_lan !== g[0].a.ma_lan);
  });

  await ca('Codex #493 vòng 5: Doanh thu Sales bấm Ghi sổ không bấm chip thì gửi doi_pt=0; bấm chip rồi Ghi sổ thì doi_pt=1', async function () {
    for (var lan = 0; lan < 2; lan++) {
      var app = manSales(donSales({ vgb_pt_thanh_toan: 'Tiền mặt', grand_total: 700000 }));
      app.g.xacNhan = function () { return Promise.resolve(true); };
      /* Kế toán mới thấy nút Ghi sổ (dsDuocGhiSo); 01 nạp sau ghi đè hasRole giả. */
      app.g.hasRole = function () { return true; };
      /* Ghi sổ xong màn quay về danh sách; danh sách không phải phần đang kiểm. */
      app.g.scrDoanhSo = async function () {};
      await app.g.scrDsView('ACC-SINV-2026-00009'); await nghi(); await nghi();
      if (lan === 1) await app.bam(app.mot('#dsvPt [data-pt="Tiền mặt"]'.replace('#dsvPt ', '')));
      await app.bam(app.mot('#dsvChot')); await nghi(); await nghi();
      var g = app.mc.cac('vagabond.ban_hang.chot_mot_don');
      bang('lần ' + lan + ': gọi ghi sổ một lần', g.length, 1);
      bang('lần ' + lan + ': doi_pt', [g[0].a.pt, g[0].a.doi_pt], ['Tiền mặt', lan]);
    }
  });

  await ca('Codex #493 vòng 5: Doanh thu Sales bấm Lưu không bấm chip thì luu_thanh_toan nhận doi_pt=0', async function () {
    var app = manSales(donSales({ vgb_pt_thanh_toan: 'Tiền mặt', grand_total: 700000 }));
    await app.g.scrDsView('ACC-SINV-2026-00009'); await nghi(); await nghi();
    await app.bam(app.mot('#xhdLuu')); await nghi();
    var g = app.mc.cac('vagabond.ban_hang.luu_thanh_toan');
    bang('một lần lưu, doi_pt 0', g.map(function (x) { return x.a.doi_pt; }), [0]);
  });

  /* ---------------- Man Duyet don tang: noi truoc con thieu gi ---------------- */
  function manDuyet(ct) {
    var goi = [], tin = [];
    var g = { console: console, JSON: JSON, String: String, Object: Object, Array: Array, Promise: Promise,
      h: function (s) { return String(s == null ? '' : s); }, money: function (x) { return String(x); },
      api: function (m, a) { goi.push({ m: m, a: a }); return Promise.resolve({ ok: 1, nguoi: 'ntla@x', ten: 'Loan Anh' }); },
      toast: function (m) { tin.push(m); }, baoTin: function (m) { tin.push(m); return Promise.resolve(); },
      errMsg: function (e) { return String(e && e.message); }, go: function () {}, hoiChu: function () { return Promise.resolve('ok'); },
      scrDuyetTang: function () {}, scrPosBill: function () {}, scrTangBaoCao: function () {} };
    vm.createContext(g);
    require('./nap_quyen_vao_that.cjs')(g, ['Accounts User']);
    vm.runInContext(doc('41-duyet-don-tang.js'), g);
    g.dtgChiTiet['SI-95631'] = ct;
    return { g: g, goi: goi, tin: tin };
  }
  var DONG = { name: 'SI-95631', vgb_tang_duyet: 'Chờ duyệt', da_ghi_so: 0 };

  await ca('Màn duyệt: đơn thiếu lý do hiện thiếu gì ngay, không có nút Duyệt, có nút Nhắc người lập', async function () {
    var m = manDuyet({ mon: [], anh: [], cau_thieu: ['Đơn hàng tặng phải ghi rõ LÝ DO tặng cho ai.'] });
    var s = m.g.dtgThan(DONG, { duyet_duoc: 1 });
    dung('nói chưa duyệt được', s.indexOf('Chưa duyệt được, còn thiếu') >= 0);
    dung('liệt kê câu thiếu', s.indexOf('LÝ DO tặng cho ai') >= 0);
    bang('không có nút Duyệt', s.indexOf('data-dtgok'), -1);
    dung('có nút Nhắc', s.indexOf('data-dtgnhac="SI-95631"') >= 0);
    await m.g.dtgBam({ target: { closest: function (c) { return c === '[data-dtgnhac]' ? { getAttribute: function () { return 'SI-95631'; } } : null; } } });
    bang('gọi nhắc đúng đơn', m.goi.map(function (x) { return [x.m, x.a.name]; }), [['vagabond.hang_tang.nhac_nguoi_lap', 'SI-95631']]);
    dung('báo đã nhắc ai', m.tin.some(function (t) { return t.indexOf('Loan Anh') >= 0; }));
  });

  await ca('Màn duyệt: đơn đủ thông tin vẫn có nút Duyệt như cũ, không có nút Nhắc', async function () {
    var m = manDuyet({ mon: [], anh: [], cau_thieu: [] });
    var s = m.g.dtgThan(DONG, { duyet_duoc: 1 });
    dung('có nút Duyệt', s.indexOf('data-dtgok="SI-95631"') >= 0);
    bang('không có Nhắc', s.indexOf('data-dtgnhac'), -1);
    bang('không có khung thiếu', s.indexOf('Chưa duyệt được, còn thiếu'), -1);
  });

  /* v838 (bench staging #296): giám đốc mở đơn còn chờ quản lý vẫn có nút Duyệt đơn (duyệt tính luôn bước quản lý);
     quản lý được xin có Duyệt cho giao; người khác chỉ thấy đang chờ ai. */
  await ca('v838 màn duyệt: đơn Chờ quản lý: giám đốc có Duyệt đơn, quản lý được xin có Duyệt cho giao, người khác không có nút', async function () {
    var m = manDuyet({ mon: [], anh: [], cau_thieu: [] });
    var cho = { name: 'SI-95631', vgb_tang_duyet: 'Chờ duyệt', da_ghi_so: 0, chang: 'cho_quan_ly', vgb_tang_ql_tt: 'Chờ quản lý', vgb_tang_ql_ten: 'Quản Lý Mẫu A' };
    var gd = m.g.dtgThan(Object.assign({ ql_duoc: 1 }, cho), { duyet_duoc: 1 });
    dung('giám đốc có Duyệt đơn', gd.indexOf('data-dtgok="SI-95631"') >= 0);
    dung('giám đốc được báo duyệt tính luôn bước quản lý', gd.indexOf('tính luôn bước quản lý') >= 0);
    var ql = m.g.dtgThan(Object.assign({ ql_duoc: 1 }, cho), { duyet_duoc: 0 });
    dung('quản lý có Duyệt cho giao', ql.indexOf('data-dtgqlok="SI-95631"') >= 0);
    bang('quản lý không có Duyệt đơn của giám đốc', ql.indexOf('data-dtgok'), -1);
    var khac = m.g.dtgThan(Object.assign({ ql_duoc: 0 }, cho), { duyet_duoc: 0 });
    bang('người khác không có nút duyệt', [khac.indexOf('data-dtgok'), khac.indexOf('data-dtgqlok')], [-1, -1]);
    dung('người khác thấy đang chờ ai', khac.indexOf('Đang chờ Quản Lý Mẫu A') >= 0);
  });

  /* ---------------------------------------------- Codex #493 vòng 6 (SHA 4cf9ceae9)
     Màn Bill quầy THẬT: nạp nguyên 01 + 08 + 10 + 54 + 55, cộng vài hàm lấy
     nguyên văn từ 00-nen.js và 09 (00-nen là phần mở đầu của bản ghép nên
     không nạp nguyên tệp được). Bấm đúng chuỗi của thu ngân: Sửa hoá đơn,
     chip phương thức, khối số dư, Lưu thay đổi. Không gọi hàm nào khác của
     màn ngoài các cú bấm đó. */
  function layHam(ten) {
    var ds = fs.readdirSync(BEP).filter(function (t) { return /\.js$/.test(t); });
    for (var i = 0; i < ds.length; i++) {
      var x = doc(ds[i]);
      var m = new RegExp('\\n(async )?function ' + ten + '\\(').exec(x);
      if (m) { var a = m.index + 1; return x.slice(a, x.indexOf('\n}', a) + 2); }
    }
    throw new Error('không thấy hàm ' + ten);
  }
  function manBill(don, them) {
    var tl = domGia.taiLieuGia();
    var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
    var PT4 = ['Tiền mặt', 'Chuyển khoản', 'Hàng tặng', 'Số dư trả trước'];
    var mc = mayChu(Object.assign({
      'frappe.client.get': function () { return JSON.parse(JSON.stringify(don)); },
      'vagabond.ban_hang.cau_hinh_ban_hang': function () {
        return { pt: PT4.map(function (v) { return { v: v }; }), pt_pancake: [], nguon: [{ v: 'Tại quầy', pt: PT4 }] };
      },
      'vagabond.tra_truoc_khach.so_du': function () { return { kha_dung_tam: 100000 }; },
      /* Như máy chủ: ap_dung tách 100.000 số dư + phần còn lại, ô chính là dòng lớn nhất. */
      'vagabond.tra_truoc_khach.ap_dung': function (a) {
        don.vgb_pt_thanh_toan = a.pt_con_lai;
        don.vgb_thanh_toan_nhieu = [{ pt: 'Số dư trả trước', so_tien: 100000 }, { pt: a.pt_con_lai, so_tien: don.grand_total - 100000 }];
        return { ok: 1 };
      },
    }, them || {}));
    var tin = [];
    var g = {
      console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
      Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date,
      document: tl, frappe: { session: { user: 'quay@vagabond.vn' } }, navigator: {},
      location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace: function () {} },
      history: { pushState: function () {}, replaceState: function () {}, back: function () {} },
      requestAnimationFrame: function (f) { f(); },
      setTimeout: function (f) { if (typeof f === 'function') f(); return 1; }, clearTimeout: function () {},
      setInterval: function () { return 1; }, clearInterval: function () {},
    };
    g.window = g;
    vm.createContext(g);
    vm.runInContext([
      'var root = document.getElementById("vgb");',
      'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
      'function toast(s) { __tin.push("toast:" + s); }', 'function busy() {}',
      'function baoTin(s) { __tin.push("baoTin:" + s); return Promise.resolve(); }', 'function nhamHoi() { return Promise.resolve({ k: "giu" }); }', 'function dSkin() {}',
      'function money(x) { return String(x); }', 'function num(x) { return Number(x) || 0; }',
      'function today() { return "2026-10-20"; }', 'function posNgayVn(x) { return x; }', 'function hasRole() { return true; }',
      'function errMsg(e) { return String((e && e.message) || e); }', 'function api(m, a) { return __mc.api(m, a); }',
      'var DS_MAU_HD = {}, KHACH_NO = {}, XHD_NHAC_MST = "nhắc";', 'async function scrHome() { frame(APPNAME, "<div></div>"); }',
      /* Hộp xác nhận: thu ngân bấm Đồng ý. Quyền bỏ món "tự do" để Sửa không đòi OTP. */
      'function confirmSheet() { return Promise.resolve(true); }', 'function posQuyenBoMon() { return "tu_do"; }',
      /* Khối mã QR chuyển khoản không phải phần đang kiểm. */
      'function posKhoiQr() { return ""; }', 'function posNoiDungCk() { return ""; }',
    ].join('\n'), Object.assign(g, { __tin: tin, __mc: mc }));
    vm.runInContext(doc('01-khung-app.js'), g);
    require('./nap_quyen_vao_that.cjs')(g);
    /* v617: màn Chi tiết đơn vẽ thanh bước bằng veBuoc THẬT của 15-khuon-danh-sach.js. */
    vm.runInContext((function () { var s = doc('15-khuon-danh-sach.js'), i = s.indexOf('function veBuoc('); return s.slice(i, s.indexOf('\nfunction ', i + 10)); })(), g);
    vm.runInContext(doc('08-doanh-so-sales.js'), g);
    /* v1289: hàng nút dưới món khi sửa bill gọi các phép THẬT của 09-tinh-tien-quay.js. */
    vm.runInContext(doc('09-tinh-tien-quay.js').match(/^var POS_MA_PHI_GIAO = .*$/m)[0], g);
    vm.runInContext(['function posLaPhiGiao(', 'function posTachDuoc(', 'function posNutTach('].map(function (dau) {
      var s9 = doc('09-tinh-tien-quay.js'), i9 = s9.indexOf(dau); return s9.slice(i9, s9.indexOf('\n}', i9) + 2); }).join('\n'), g);
    /* v1367: màn bill đẩy sang màn hình khách. Nạp THẬT tệp 25; DOM giả không có BroadcastChannel nên nó tự đứng yên. */
    vm.runInContext('var posSepayMa = "", posSepayNhan = 0, posSepayGoiY = 0, posSepayNhieu = null;', g);
    vm.runInContext(doc('25-man-hinh-khach.js'), g);
    vm.runInContext(doc('10-bill-quay.js'), g);
    vm.runInContext(doc('49-tru-kho-bu.js'), g);
    vm.runInContext(doc('54-ly-do-tang.js'), g);
    vm.runInContext(doc('55-so-du-tra-truoc.js'), g);
    ['khachMotDong', 'khachTrenDon', 'posSoTien', 'posDiemTheoQuay', 'posNutPt', 'posONhan', 'posCfgCk', 'posLaCk'].forEach(function (t) { vm.runInContext(layHam(t), g); });
    /* Chốt xong màn quay về danh sách bill; danh sách không phải phần đang kiểm. */
    g.scrPosDs = async function () {};
    return { g: g, tl: tl, mc: mc, tin: tin,
      mot: function (chon) { var r = tl.body.querySelectorAll(chon); if (r.length !== 1) throw new Error('mong dung 1 ' + chon + ', co ' + r.length); return r[0]; },
      bam: async function (el) { el.dispatchEvent(domGia.suKien('click', {}, el)); await nghi(); await nghi(); } };
  }
  function donBill(them) {
    return Object.assign({ name: 'SI-95631', docstatus: 0, custom_nguon: 'Tại quầy', grand_total: 700000,
      vgb_pt_thanh_toan: 'Tiền mặt', customer: 'KL040476', customer_name: 'Mỹ Dung',
      items: [{ item_code: 'B1', item_name: 'Bánh', qty: 1, rate: 700000, name: 'dong1' }] }, them || {});
  }

  await ca('Codex #493 vòng 6: Bill quầy đang Sửa hoá đơn, áp số dư một phần rồi Lưu thay đổi thì KHÔNG gửi lại lựa chọn cũ', async function () {
    var app = manBill(donBill());
    await app.g.scrPosBill('SI-95631'); await nghi();
    await app.bam(app.mot('#pbSua')); await nghi();
    await app.bam(app.mot('[data-pt="Số dư trả trước"]'));
    bang('khối số dư hiện', app.tl.getElementById('pbSoDu').style.display, 'block');
    await app.bam(app.mot('[data-sdtpc="Tiền mặt"]'));
    await app.bam(app.mot('[data-sdtluu]')); await nghi();
    var ap = app.mc.cac('vagabond.tra_truoc_khach.ap_dung');
    bang('áp số dư một lần, phần còn lại tiền mặt', ap.map(function (x) { return x.a.pt_con_lai; }), ['Tiền mặt']);
    await app.bam(app.mot('#pbLuuSua')); await nghi();
    var sd = app.mc.cac('vagabond.ban_hang.pos_sua_don');
    /* Trước vòng 6: {pt:"Số dư trả trước", doi_pt:1} nên máy chủ bỏ bảng tách vừa áp. */
    bang('Lưu thay đổi gửi phương thức đọc lại từ đơn, không bấm chip', sd.map(function (x) { return [x.a.pt, x.a.doi_pt]; }), [['Tiền mặt', 0]]);
  });

  await ca('Codex #493 vòng 6: Bill quầy đang Sửa hoá đơn, bấm chip rồi Lưu thay đổi thì doi_pt=1; không bấm chip thì 0', async function () {
    for (var lan = 0; lan < 2; lan++) {
      var app = manBill(donBill());
      await app.g.scrPosBill('SI-95631'); await nghi();
      await app.bam(app.mot('#pbSua')); await nghi();
      if (lan === 1) await app.bam(app.mot('[data-pt="Chuyển khoản"]'));
      await app.bam(app.mot('#pbLuuSua')); await nghi();
      var sd = app.mc.cac('vagabond.ban_hang.pos_sua_don');
      bang('lần ' + lan, sd.map(function (x) { return [x.a.pt, x.a.doi_pt]; }), [[lan ? 'Chuyển khoản' : 'Tiền mặt', lan]]);
    }
  });

  await ca('Codex #493 vòng 6: Bill quầy tạm tính, bấm Chốt không bấm chip gửi doi_pt=0; bấm chip rồi Chốt gửi doi_pt=1', async function () {
    for (var lan = 0; lan < 2; lan++) {
      var app = manBill(donBill({ vgb_tam_tinh: 1 }));
      await app.g.scrPosBill('SI-95631'); await nghi();
      if (lan === 1) await app.bam(app.mot('[data-pt="Chuyển khoản"]'));
      await app.bam(app.mot('#pbChot')); await nghi();
      var c = app.mc.cac('vagabond.ban_hang.pos_chot');
      bang('lần ' + lan, c.map(function (x) { return [x.a.pt, x.a.doi_pt]; }), [[lan ? 'Chuyển khoản' : 'Tiền mặt', lan]]);
    }
  });

  /* ------------------------------------------- v607 ưu đãi hạng (anh Việt 21/10/2026)
     Nạp NGUYÊN 13-khuyen-mai.js. Thu ngân gõ số điện thoại vào ô Số điện thoại
     (không chọn khách trong danh sách): máy phải tự gắn đúng một hồ sơ khớp số,
     rồi hỏi máy chủ tính khuyến mãi dù không chọn chương trình nào. */
  function khoiKm(dsKhach) {
    var mc = mayChu({
      'vagabond.cong_no.tim_khach': function () { return { khach: dsKhach }; },
      'vagabond.khuyen_mai.xem_truoc': function () {
        return { tong_giam: 70000, ap: [{ loai: 'hang', ma: 'AMBASSADOR', ten: 'Ưu đãi hạng AMBASSADOR', giam: 70000, dien_giai: 'giảm 10%' }], bo: [] };
      },
    });
    var g = { console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
      Promise: Promise, Error: Error, RegExp: RegExp, setTimeout: function (f) { f(); return 1; }, clearTimeout: function () {},
      document: domGia.taiLieuGia() };
    g.window = g;
    vm.createContext(g);
    vm.runInContext([
      'var posDon = { mon: [{ item_code: "BANH", qty: 1, rate: 700000 }], ctkm: [], combo: [], maVc: "", khach_ma: "", khach_no: null, sdt: "", ten: "", kmKq: null };',
      'var posQuay = { ma: "TCV" }; var __ve = 0;',
      'function posNguonThuc() { return "Tại chỗ"; }',
      /* posDoc that doc o So dien thoai vao posDon.sdt; o day doc dung o do (co thi doc). */
      'function posDoc() { var o = document.getElementById("posSdt"); if (o) posDon.sdt = o.value; }',
      'function scrPosQuay() {} function go() { __ve++; } function toast() {}',
      'function h(s) { return String(s == null ? "" : s); } function money(x) { return String(x); }',
      'function posChipNut(a, t) { return "<button " + a + ">" + t + "</button>"; }',
      'function api(m, a) { return __mc.api(m, a); }',
    ].join('\n'), Object.assign(g, { __mc: mc }));
    vm.runInContext(doc('10-bill-quay.js').match(/function pbSoMoi\(q\) \{[\s\S]*?\n\}/)[0], g);
    vm.runInContext(doc('13-khuyen-mai.js'), g);
    return { g: g, mc: mc };
  }
  var MOT = [{ name: 'KL013432', customer_name: 'Chị Ambassador', mobile_no: '+84 901 234 567' },
    { name: 'KL099999', customer_name: 'Khác', mobile_no: '0909999999' }];

  await ca('v607 ưu đãi hạng: gõ số điện thoại khớp đúng một hồ sơ thì tự gắn khách', async function () {
    var k = khoiKm(MOT);
    k.g.posDon.sdt = '0901 234 567'; /* ô Số điện thoại đang mang đúng số vừa rời */
    await k.g.posGanKhachTheoSdt('0901 234 567');
    bang('gắn khách', [k.g.posDon.khach_ma, k.g.posDon.ten], ['KL013432', 'Chị Ambassador']);
    bang('vẽ lại màn một lần', k.g.__ve, 1);
  });

  await ca('v607 ưu đãi hạng: ô Số điện thoại trên màn tính tiền thật sự gắn sự kiện, rời ô là gắn khách', async function () {
    var k = khoiKm(MOT);
    var tl = k.g.document;
    var vung = tl.createElement('div');
    vung.innerHTML = '<input id="posTen"><div id="posTenGoi"></div><input id="posSdt">';
    tl.body.appendChild(vung);
    k.g.posNoiTimKhach();
    var o = tl.getElementById('posSdt');
    o.value = '0901234567';
    o.dispatchEvent(domGia.suKien('change', {}, o));
    await nghi(); await nghi();
    bang('gắn khách qua sự kiện của ô', k.g.posDon.khach_ma, 'KL013432');
  });

  await ca('v607 ưu đãi hạng: nhiều hồ sơ cùng số, số ngắn, hay đã chọn khách thì không tự gắn', async function () {
    var k = khoiKm([MOT[0], { name: 'KL2', customer_name: 'Trùng', mobile_no: '0901234567' }]);
    await k.g.posGanKhachTheoSdt('0901234567');
    bang('hai hồ sơ trùng số: không đoán', k.g.posDon.khach_ma, '');
    k = khoiKm(MOT);
    await k.g.posGanKhachTheoSdt('12345');
    bang('số ngắn: không hỏi máy chủ', k.mc.cac('vagabond.cong_no.tim_khach').length, 0);
    k = khoiKm(MOT);
    k.g.posDon.khach_ma = 'KL099999';
    await k.g.posGanKhachTheoSdt('0901234567');
    bang('đã chọn khách: giữ khách đã chọn', k.g.posDon.khach_ma, 'KL099999');
  });

  await ca('v607 ưu đãi hạng (Codex vòng 9): sửa số trong lúc chờ máy chủ thì câu trả lời cũ không được gắn khách', async function () {
    /* Chuỗi của thu ngân: gõ số A, rời ô (hỏi máy chủ, chưa về), sửa thành số B,
       rời ô (hỏi lần hai). Câu trả lời của B về TRƯỚC, câu của A về SAU. Khách
       phải là của B. Trước sửa: A về sau thấy đã có khách nên bỏ, nhưng nếu B
       chưa khớp ai (số lạ) thì A gắn nhầm khách A vào đơn mang số B. */
    var treo = {};
    var k = khoiKm(MOT);
    k.mc.api = (function (goc) {
      return function (m, a) {
        if (m === 'vagabond.cong_no.tim_khach') {
          k.mc.goi.push({ m: m, a: a });
          return new Promise(function (res) { treo[a.tu_khoa] = function () { res({ khach: MOT }); }; });
        }
        return goc(m, a);
      };
    })(k.mc.api);
    var tl = k.g.document;
    var vung = tl.createElement('div');
    vung.innerHTML = '<input id="posSdt">';
    tl.body.appendChild(vung);
    var o = tl.getElementById('posSdt');
    o.value = '0901234567';
    var pA = k.g.posGanKhachTheoSdt(o.value);
    o.value = '0912 000 000';
    var pB = k.g.posGanKhachTheoSdt(o.value);
    await nghi();
    bang('hỏi máy chủ hai lần, đúng hai số', k.mc.cac('vagabond.cong_no.tim_khach').map(function (c) { return c.a.tu_khoa; }), ['901234567', '912000000']);
    treo['912000000'](); await pB; await nghi();
    bang('số B lạ: chưa gắn ai', k.g.posDon.khach_ma, '');
    treo['901234567'](); await pA; await nghi();
    bang('câu trả lời cũ của A về sau: KHÔNG gắn khách A vào đơn mang số B', k.g.posDon.khach_ma, '');
    bang('không vẽ lại màn', k.g.__ve, 0);
    /* Ngược lại: số không đổi thì câu trả lời về muộn vẫn gắn bình thường. */
    o.value = '0901234567';
    var pC = k.g.posGanKhachTheoSdt(o.value);
    await nghi();
    treo['901234567'](); await pC; await nghi();
    bang('số không đổi: gắn đúng khách A', k.g.posDon.khach_ma, 'KL013432');
  });

  await ca('v607 ưu đãi hạng: đã có khách thì hỏi máy chủ tính giảm dù không chọn chương trình, dòng hạng không có nút bỏ', async function () {
    var k = khoiKm(MOT);
    await k.g.posTinhKm();
    bang('chưa có khách: không hỏi', k.mc.cac('vagabond.khuyen_mai.xem_truoc').length, 0);
    k.g.posDon.khach_ma = 'KL013432';
    await k.g.posTinhKm();
    var x = k.mc.cac('vagabond.khuyen_mai.xem_truoc');
    bang('hỏi một lần với đúng khách', x.map(function (c) { return c.a.khach; }), ['KL013432']);
    bang('giảm 70.000', k.g.posDon.kmKq.tong_giam, 70000);
    var html = k.g.posKhoiKm();
    dung('hiện dòng ưu đãi hạng', html.indexOf('Ưu đãi hạng AMBASSADOR') >= 0);
    bang('không có nút bỏ dòng hạng', html.indexOf('data-kmbo="AMBASSADOR"'), -1);
  });

  /* ------------------------------------------- v643 ưu đãi khách tự chọn tại bàn
     Màn Bill quầy THẬT (manBill). Bill tạm tính có ưu đãi khách chọn: thu
     ngân thấy ưu đãi, số đã trừ, bỏ được kèm lý do; Sửa hoá đơn thì ô Giảm giá
     chỉ là phần TAY (trước v643 ô nạp cả discount_amount nên lưu lại là phần
     ưu đãi, phần điểm bị cộng hai lần ở máy chủ). */
  var UD = JSON.stringify({ loai: 'ma', ma: 'VC-8K2Q', ten: 'Giảm 10% hoá đơn', giam: 18500, sdt: '0909123412', khach: 'KL1' });
  function donUd(them) {
    return donBill(Object.assign({ vgb_tam_tinh: 1, grand_total: 671500, discount_amount: 28500, vgb_giam_ud: 18500, vgb_ud_ban: UD }, them || {}));
  }

  await ca('v643 Bill quầy tạm tính có ưu đãi khách chọn tại bàn: thấy tên, mã, số che, số đã trừ; Bỏ ưu đãi hỏi lý do rồi gọi bo_quay', async function () {
    var app = manBill(donUd());
    app.g.promptSheet = function () { return Promise.resolve('khách đổi ý'); };
    await app.g.scrPosBill('SI-95631'); await nghi();
    var k = app.tl.getElementById('pbUdBan');
    dung('có khối ưu đãi', !!k);
    var c = k.textContent;
    dung('tên, mã, số che: ' + c, c.indexOf('Giảm 10% hoá đơn') >= 0 && c.indexOf('Mã VC-8K2Q') >= 0 && c.indexOf('0909 *** 412') >= 0);
    /* v678: chữ "Máy" đổi thành "Hệ thống" theo quy tắc chữ ERP. */
    dung('hệ thống đã trừ, không cần OTP', c.indexOf('Hệ thống đã trừ 18500 đ') >= 0 && c.indexOf('không cần OTP') >= 0);
    dung('không lộ số đầy đủ', c.indexOf('0909123412') < 0);
    await app.bam(app.mot('#pbBoUd')); await nghi();
    var b = app.mc.cac('vagabond.uu_dai_ban.bo_quay');
    bang('gọi bỏ đúng bill, kèm lý do', b.map(function (x) { return [x.a.name, x.a.ly_do]; }), [['SI-95631', 'khách đổi ý']]);
  });

  await ca('v643 Bill quầy: ưu đãi đã ghi lượt (bill đã chốt) thì không còn nút Bỏ; chưa đủ điều kiện thì nói lý do', async function () {
    var app = manBill(donUd({ vgb_tam_tinh: 0, vgb_ud_ban: JSON.stringify(Object.assign(JSON.parse(UD), { da_ghi: 1 })) }));
    await app.g.scrPosBill('SI-95631'); await nghi();
    dung('không có nút Bỏ', !app.tl.getElementById('pbBoUd'));
    dung('đã ghi lượt', app.tl.getElementById('pbUdBan').textContent.indexOf('Đã ghi lượt dùng') >= 0);
    /* Codex PR #597 vòng 3: bill đã chốt (hết tạm tính) mà ưu đãi chưa ghi lượt cũng không còn nút Bỏ, khớp cửa máy chủ. */
    var app3 = manBill(donUd({ vgb_tam_tinh: 0 }));
    await app3.g.scrPosBill('SI-95631'); await nghi();
    dung('bill đã chốt, chưa ghi lượt: không có nút Bỏ', !!app3.tl.getElementById('pbUdBan') && !app3.tl.getElementById('pbBoUd'));
    var app2 = manBill(donUd({ discount_amount: 0, vgb_giam_ud: 0, grand_total: 700000,
      vgb_ud_ban: JSON.stringify(Object.assign(JSON.parse(UD), { giam: 0, ly_do: 'hoá đơn chưa đủ 150.000 đ' })) }));
    await app2.g.scrPosBill('SI-95631'); await nghi();
    dung('chưa trừ kèm lý do', app2.tl.getElementById('pbUdBan').textContent.indexOf('Chưa trừ: hoá đơn chưa đủ 150.000 đ') >= 0);
  });

  /* v678 Dễ báo 20/11/2026: bill gọi QR không có mục Chương trình, Nhập mã. */
  await ca('v678 Bill Tạm tính chưa có ưu đãi: khối Khuyến mãi; Chương trình mở danh sách, bấm dòng áp được thì gọi ap_quay, dòng không áp được thì báo lý do; cần OTP thì hỏi rồi gọi lại', async function () {
    var lan = 0;
    var app = manBill(donBill({ vgb_tam_tinh: 1 }), {
      'vagabond.uu_dai_ban.ds_quay': function () {
        return { ok: 1, ds: [{ ma: 'CTKM-10', ten: 'Giảm 10%', giam: 70000, dung_duoc: 1 },
          { ma: 'CTKM-OTP', ten: 'Giảm sâu', giam: 210000, dung_duoc: 1, can_otp: 1 },
          { ma: 'MIN', ten: 'Giảm 15% hoá đơn từ 1.000.000 đ', giam: 0, dung_duoc: 0, ly_do: 'hoá đơn chưa đủ 1.000.000 đ' }] };
      },
      'vagabond.uu_dai_ban.ap_quay': function (a) {
        lan++;
        if (a.ma === 'CTKM-OTP' && !a.otp) return { ok: 0, can_otp: 1, cau: 'cần OTP' };
        return { ok: 1, ten: a.ma, giam: 70000 };
      }
    });
    app.g.promptSheet = function () { return Promise.resolve('123456'); };
    await app.g.scrPosBill('SI-95631'); await nghi();
    dung('có khối Khuyến mãi, chưa có khối ưu đãi', !!app.tl.getElementById('pbKm') && !app.tl.getElementById('pbUdBan'));
    await app.bam(app.mot('#pbKmCt')); await nghi();
    var dong = app.tl.querySelectorAll('[data-kmq]');
    bang('ba dòng', dong.length, 3);
    await app.bam(dong[2]); await nghi();
    bang('dòng không áp được không gọi áp', app.mc.cac('vagabond.uu_dai_ban.ap_quay').length, 0);
    await app.bam(dong[1]); await nghi(); await nghi();
    bang('cần OTP: gọi lại kèm mã', app.mc.cac('vagabond.uu_dai_ban.ap_quay').map(function (x) { return [x.a.name, x.a.loai, x.a.ma, x.a.otp]; }),
      [['SI-95631', 'ctkm', 'CTKM-OTP', ''], ['SI-95631', 'ctkm', 'CTKM-OTP', '123456']]);
    var app2 = manBill(donBill({ vgb_tam_tinh: 1 }), { 'vagabond.uu_dai_ban.ap_quay': function () { return { ok: 1, giam: 1 }; } });
    app2.g.promptSheet = function () { return Promise.resolve(' vc-8k2q '); };
    await app2.g.scrPosBill('SI-95631'); await nghi();
    await app2.bam(app2.mot('#pbKmMa')); await nghi();
    bang('Nhập mã: gửi mã in hoa', app2.mc.cac('vagabond.uu_dai_ban.ap_quay').map(function (x) { return [x.a.loai, x.a.ma]; }), [['ma', 'VC-8K2Q']]);
    var app3 = manBill(donUd());
    await app3.g.scrPosBill('SI-95631'); await nghi();
    dung('đã có ưu đãi: không hiện khối Khuyến mãi', !app3.tl.getElementById('pbKm'));
    var app4 = manBill(donBill({ vgb_tam_tinh: 1, vgb_km: '[{"ten":"X"}]' }));
    await app4.g.scrPosBill('SI-95631'); await nghi();
    dung('có khuyến mãi lúc tạo: không hiện', !app4.tl.getElementById('pbKm'));
  });

  await ca('v643 Bill quầy Sửa hoá đơn có ưu đãi khách chọn và giảm điểm: ô Giảm giá chỉ phần tay, Lưu gửi đúng phần tay, tổng xem trước không đổi', async function () {
    var app = manBill(donUd({ discount_amount: 38500, vgb_giam_diem: 10000, grand_total: 661500 }));
    await app.g.scrPosBill('SI-95631'); await nghi();
    await app.bam(app.mot('#pbSua')); await nghi();
    /* 38.500 = 10.000 tay + 10.000 điểm + 18.500 ưu đãi. */
    bang('ô Giảm giá chỉ phần tay', app.mot('#pbGiam').value, '10000');
    dung('tổng xem trước vẫn 661500', app.tl.getElementById('vgb').textContent.indexOf('661500 đ') >= 0);
    await app.bam(app.mot('#pbLuuSua')); await nghi();
    var sd = app.mc.cac('vagabond.ban_hang.pos_sua_don');
    bang('gửi giảm tay 10.000 (máy chủ tự cộng phần riêng)', sd.map(function (x) { return x.a.giam_gia; }), [10000]);
  });

  /* v838 (anh Việt chốt 16/12/2026): quầy xin một quản lý duyệt hàng tặng trước khi giao. */
  var DS_QL = [{ u: 'ql1@gia', u_ten: 'Quản Lý Mẫu A', giai: 'Quản lý cửa hàng' }, { u: 'gd@gia', u_ten: 'Giám Đốc Mẫu', giai: 'Giám đốc' }];
  function gyQl(o) {
    return function () { return Object.assign({ khach: 'Chị Mai', ghi_chu_pancake: '', so_anh: 0, ql_tt: '', tu_lap_khong_can: 0, ds_ql: DS_QL }, o || {}); };
  }
  await ca('v838 quầy: chưa chọn quản lý thì không gọi máy chủ và nói rõ; chọn quản lý thì luu_tang gửi đúng người, nút là Gửi quản lý duyệt', async function () {
    var k = await moKhoiTang({ 'vagabond.hang_tang.goi_y': gyQl() });
    dung('nút ghi Gửi quản lý duyệt', k.mot('#pbTgLuu').textContent.indexOf('Gửi quản lý duyệt') >= 0);
    bang('danh sách quản lý để chọn', k.tat('[data-tgql]').map(function (b) { return b.getAttribute('data-tgql'); }), ['ql1@gia', 'gd@gia']);
    await k.bam(k.mot('[data-tgl="vip"]'));
    await k.bam(k.mot('[data-tgm="V1"]'));
    await k.bam(k.mot('#pbTgLuu'));
    bang('không gọi luu_tang khi chưa chọn quản lý', k.mc.cac('vagabond.hang_tang.luu_tang').length, 0);
    dung('nhắc chọn quản lý', k.tin.some(function (t) { return t.indexOf('Chọn quản lý duyệt') >= 0; }));
    await k.bam(k.mot('[data-tgql="ql1@gia"]'));
    await k.bam(k.mot('#pbTgLuu'));
    var g = k.mc.cac('vagabond.hang_tang.luu_tang');
    bang('gửi đúng quản lý', g.map(function (x) { return [x.a.ma_ly_do, x.a.quan_ly]; }), [['V1', 'ql1@gia']]);
  });

  await ca('v838 quầy: đơn đang chờ quản lý hiện hộp cam nói chờ ai; quản lý đã duyệt thì hộp xanh, không còn mục chọn quản lý; giám đốc tự lập không thấy mục chọn', async function () {
    var k = await moKhoiTang({ 'vagabond.hang_tang.goi_y': gyQl({ ql_tt: 'Chờ quản lý', ql: 'ql1@gia', ql_ten: 'Quản Lý Mẫu A', ql_luc_xin: '10:16' }) },
      { vgb_tang_loai: 'vip', vgb_tang_ma_ly_do: 'V1', vgb_tang_ly_do: 'Tặng sinh nhật khách: Chị Mai' });
    dung('hộp chờ nói tên quản lý', chuTrongKhoi(k).indexOf('Đang chờ Quản Lý Mẫu A duyệt') >= 0);
    bang('chọn sẵn quản lý đã xin', k.mot('[data-tgql="ql1@gia"]').getAttribute('aria-pressed'), 'true');
    var k2 = await moKhoiTang({ 'vagabond.hang_tang.goi_y': gyQl({ ql_tt: 'Quản lý đã duyệt', ql: 'ql1@gia', ql_ten: 'Quản Lý Mẫu A', ql_luc: '10:18' }) },
      { vgb_tang_loai: 'vip', vgb_tang_ma_ly_do: 'V1', vgb_tang_ly_do: 'Tặng sinh nhật khách: Chị Mai' });
    dung('hộp xanh đã duyệt', chuTrongKhoi(k2).indexOf('Quản Lý Mẫu A đã duyệt') >= 0);
    bang('không còn mục chọn quản lý', k2.tat('[data-tgql]').length, 0);
    /* Codex #802: đã duyệt mà đổi lý do (V1 sang V3) là lần xin mới: hiện lại phần chọn quản lý, chưa chọn thì không gọi máy chủ. */
    await k2.bam(k2.mot('[data-tgm="V3"]'));
    bang('đổi lý do: hiện lại danh sách quản lý', k2.tat('[data-tgql]').length, 2);
    await k2.bam(k2.mot('#pbTgLuu'));
    bang('đổi lý do mà chưa chọn quản lý: không gọi luu_tang', k2.mc.cac('vagabond.hang_tang.luu_tang').length, 0);
    await k2.bam(k2.mot('[data-tgql="ql1@gia"]'));
    await k2.bam(k2.mot('#pbTgLuu'));
    bang('đổi lý do: gửi kèm quản lý', k2.mc.cac('vagabond.hang_tang.luu_tang').map(function (x) { return [x.a.ma_ly_do, x.a.quan_ly]; }), [['V3', 'ql1@gia']]);
    var k4 = await moKhoiTang({ 'vagabond.hang_tang.goi_y': gyQl({ ql_tt: 'Không cần quản lý' }) },
      { vgb_tang_loai: 'vip', vgb_tang_ma_ly_do: 'V1', vgb_tang_ly_do: 'Tặng sinh nhật khách: Chị Mai' });
    bang('đơn Không cần quản lý: không có mục chọn', k4.tat('[data-tgql]').length, 0);
    await k4.bam(k4.mot('[data-tgm="V3"]'));
    await k4.bam(k4.mot('#pbTgLuu'));
    bang('đơn Không cần quản lý lưu lại không cần chọn', k4.mc.cac('vagabond.hang_tang.luu_tang').map(function (x) { return [x.a.ma_ly_do, x.a.quan_ly || '']; }), [['V3', '']]);
    var k3 = await moKhoiTang({ 'vagabond.hang_tang.goi_y': gyQl({ tu_lap_khong_can: 1 }) });
    bang('giám đốc tự lập: không có mục chọn quản lý', k3.tat('[data-tgql]').length, 0);
  });

  /* Codex #802 vòng 2 (AGENTS bep điều 2): hơn 8 quản lý thì một thẻ chạm mở sheet có ô tìm, không xổ 9 nút. */
  await ca('v838 quầy: hơn 8 quản lý thì thẻ chọn mở sheet có ô tìm (không nút quét), chọn rồi gửi đúng người', async function () {
    var nhieu = [];
    for (var i = 1; i <= 9; i++) nhieu.push({ u: 'ql' + i + '@gia', u_ten: 'Quản Lý Mẫu ' + i, giai: 'Quản lý cửa hàng' });
    var k = await moKhoiTang({ 'vagabond.hang_tang.goi_y': gyQl({ ds_ql: nhieu }) });
    bang('không xổ nút từng người', k.tat('[data-tgql]').length, 0);
    await k.bam(k.mot('[data-tgl="vip"]'));
    await k.bam(k.mot('[data-tgm="V1"]'));
    k.g.__chonSheet = 2;
    await k.bam(k.mot('[data-tgqlmo]'));
    dung('mở sheet có ô tìm, đủ 9 người', k.tin.indexOf('sheetChon:Chọn quản lý duyệt:9:tim') >= 0);
    dung('thẻ hiện người vừa chọn', chuTrongKhoi(k).indexOf('Quản Lý Mẫu 3') >= 0);
    await k.bam(k.mot('#pbTgLuu'));
    bang('gửi đúng người chọn trong sheet', k.mc.cac('vagabond.hang_tang.luu_tang').map(function (x) { return x.a.quan_ly; }), ['ql3@gia']);
  });

  console.log('Bo ca kiem HANH VI v607 (ly do tang chon san, so du tra truoc)');
  ket.loi.forEach(function (l) { console.log('  HONG ' + l); });
  console.log(ket.dat + ' ca đạt, ' + ket.hong + ' ca hỏng, tổng ' + (ket.dat + ket.hong) + ' ca.');
  process.exit(ket.hong ? 1 : 0);
})();
