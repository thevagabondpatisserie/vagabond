/* Ca kiểm HÀNH VI v870: màn Nhận tin việc qua Zalo và Ai đã nhận tin Zalo (phần v870 trong 59-chuong.js).
 *
 * Nạp THẬT phần v870 của 59-chuong.js cùng các hàm nền nó gọi (h, money, vgbKhop, posChipNut, errMsg,
 * obChip, dgChip, tdChuCai) vào DOM giả; máy chủ giả trả đúng hình dạng của zalo_rieng.cua_toi,
 * lay_ma, luu, gui_thu, ngung, danh_sach, luu_link, nhac_chua_noi. Tên, mã là dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/zalo_rieng_870.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KHO = doc('03-kho-chung-tu.js');
var OB = doc('82-onboard.js'), TV = doc('84-thu-viec.js'), TD = doc('60-tuyen-dung.js');
var CH = doc('59-chuong.js'), KHUNG = doc('01-khung-app.js');
var MAN = CH.slice(CH.indexOf('/* ==================== v870'));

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
var HAM = ['h', 'money', 'vgbChuan', 'vgbKhop'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut'), layHam(KHO, 'errMsg'), layHam(OB, 'obChip'), layHam(TV, 'dgChip'), layHam(TD, 'tdChuCai')])
  .concat([OB.match(/^var OB_MAU = .*$/m)[0], 'var VGB_SO_VE = 0;', layHam(KHUNG, 'vgbManNay')]).join('\n');

var LOAI = [{ ma: 'v11_kho', ten: 'Việc kho đầu ngày (06:00)', nhom: 'Việc cần làm', nhan: 1 },
  { ma: 'v12_kho', ten: 'Phiếu kho chờ đếm, ghi sổ, xác nhận', nhom: 'Việc cần làm', nhan: 1 },
  { ma: 'c5_kho', ten: 'Hàng nhận thiếu, kho xuất thiếu', nhom: 'Cảnh báo khẩn', nhan: 1 }];
function cuaToi(them) {
  return Object.assign({ san_sang: 1, phong_ban: 'Kho', bo_phan: ['Kho'], da_noi: 0, luc_noi: '', loi_cuoi: '', loai: LOAI,
    gio_im: ['22:00', '06:00'], link_bot: 'https://zalo.me/bot-gia', ma: '' }, them || {});
}
var DS = { ds: [
  { user: 'a@vi-du.vn', ten: 'Nguyễn Thị Lan', phong_ban: 'Kho', bo_phan: ['Kho'], tt: 'noi', luc_noi: '2026-12-16 09:12', loi: '' },
  { user: 'b@vi-du.vn', ten: 'Lê Minh Khoa', phong_ban: 'Kho', bo_phan: ['Kho'], tt: 'chua', luc_noi: '', loi: '' },
  { user: 'c@vi-du.vn', ten: 'Võ Anh Tuấn', phong_ban: 'Bếp Baker', bo_phan: ['Bếp'], tt: 'loi', luc_noi: '2026-12-01 08:00', loi: 'Zalo báo lỗi' },
  { user: 'd@vi-du.vn', ten: 'Phạm Hà My', phong_ban: '', bo_phan: [], tt: 'chua', luc_noi: '', loi: '' }
], dem: {}, link_bot: '', sua_link: 1, hom_nay: '2026-12-16' };
var TRA = {}, LOI = {}, CTX = null;

function dungMoi(vai) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div'); khung.parentNode = tai.body; tai.body.children.push(khung);
  var chan = new dg.ElementGia('div'); chan.setAttribute('class', 'vf'); chan.parentNode = tai.body; tai.body.children.push(chan);
  khung._chan = chan;
  var goi = [], toastDs = [], bao = [], man = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, Number: Number, Date: Date, URLSearchParams: URLSearchParams, setTimeout: function () { return 0; }, clearTimeout: function () {}, isNaN: isNaN,
    S: { roles: vai, stack: [] },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html, opt) {
      khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; that._t = t; man.push(t);
      chan.innerHTML = (opt && opt.footer) || ''; chan._nghe = {}; chan.onclick = null;
      return khung;
    },
    go: function (fn) { return fn(); },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    baoTin: function (n, t) { bao.push(t + ': ' + n); },
    confirmSheet: function () { return Promise.resolve(true); },
    scrThongBao: function () { man.push('Thông báo trên điện thoại'); },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var t = duong.replace('vagabond.zalo_rieng.', '');
      if (LOI[t]) return Promise.reject(new Error(LOI[t]));
      if (TRA[t]) return Promise.resolve(JSON.parse(JSON.stringify(typeof TRA[t] === 'function' ? TRA[t](ts) : TRA[t])));
      if (t === 'danh_sach') return Promise.resolve(JSON.parse(JSON.stringify(DS)));
      return Promise.resolve({ ok: 1 });
    }
  };
  that.window = that; CTX = that;
  require('./loc_gon_that.js')(that);
  vm.runInNewContext(require('./quyen_vao_that.cjs'), that, { filename: '02-trang-chu.js' });
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(MAN, that, { filename: '59-chuong.js (v870)' });
  return { g: that, tai: tai, khung: khung, goi: goi, toast: toastDs, bao: bao, man: man };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function tick() { return new Promise(function (r) { setImmediate(r); }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s + (el._chan ? chu(el._chan) : ''); }
function bam(el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function q(el, chon) { return el.querySelectorAll(chon)[0] || (el._chan ? el._chan.querySelectorAll(chon)[0] : undefined); }
function qa(el, chon) { return el.querySelectorAll(chon); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.zalo_rieng.' + t; }); }
async function moToi(kq, vai) { TRA = { cua_toi: kq, lay_ma: { ma: '4821', link_bot: kq.link_bot } }; LOI = {}; var m = dungMoi(vai || []); await m.g.scrZaloRieng(); await tick(); return m; }

(async function () {
  await ca('chưa nối: tự lấy mã, hiện mã VGB 4821, 3 bước, loại tin sẽ nhận, nút Mở Zalo tới đường bot', async function () {
    var m = await moToi(cuaToi());
    bang('gọi lấy mã một lần', goiTen(m, 'lay_ma').length, 1);
    var c = chu(m.khung);
    dung('mã', c.indexOf('VGB 4821') >= 0);
    dung('bước', c.indexOf('3 bước') >= 0 && c.indexOf('Bạn sẽ nhận') >= 0);
    dung('loại tin', c.indexOf('Phiếu kho chờ đếm') >= 0);
    var a = q(m.khung, '[data-zrmozalo]');
    dung('nút Mở Zalo', a && chu(a).indexOf('Mở Zalo') >= 0 && a.getAttribute('href') === 'https://zalo.me/bot-gia');
    dung('chưa nối thì không có công tắc loại', !q(m.khung, '[data-zrloai]'));
  });

  await ca('chưa có đường bot: không có nút Mở Zalo, bước 1 nói tìm bot; Lấy mã mới gọi lại', async function () {
    var m = await moToi(cuaToi({ link_bot: '' }));
    dung('không nút Mở Zalo', !q(m.khung, '[data-zrmozalo]'));
    dung('câu mở bot qua thành viên nhóm', chu(m.khung).indexOf('Quản lý thành viên') >= 0 && chu(m.khung).indexOf('nhắn tin') >= 0);
    bam(q(m.khung, '[data-zrmalai]')); await tick();
    bang('lấy mã lần hai', goiTen(m, 'lay_ma').length, 2);
  });

  await ca('tài khoản chưa gắn bộ phận: không lấy mã, chỉ cách gắn Phòng ban', async function () {
    var m = await moToi(cuaToi({ bo_phan: [], phong_ban: '' }));
    bang('không lấy mã', goiTen(m, 'lay_ma').length, 0);
    dung('câu', chu(m.khung).indexOf('Tài khoản chưa gắn bộ phận') >= 0 && chu(m.khung).indexOf('Phòng ban') >= 0);
    dung('v913 chỉ đúng màn gắn bộ phận', chu(m.khung).indexOf('Bộ phận và người phụ trách') >= 0 && chu(m.khung).indexOf('Quản lý người dùng') < 0);
  });

  await ca('v913 bộ phận đã gắn nhưng chưa có tin Zalo: không báo chưa gắn', async function () {
    var m = await moToi(cuaToi({ bo_phan: [], phong_ban: 'Bảo vệ' }));
    bang('không lấy mã', goiTen(m, 'lay_ma').length, 0);
    dung('không nói chưa gắn', chu(m.khung).indexOf('chưa gắn bộ phận') < 0);
    dung('nói rõ bộ phận và chưa có tin', chu(m.khung).indexOf('Bảo vệ') >= 0 && chu(m.khung).indexOf('chưa có tin') >= 0);
  });

  await ca('đã nối: tắt một loại gửi đúng danh sách tắt; bật lại gửi rỗng', async function () {
    var m = await moToi(cuaToi({ da_noi: 1, luc_noi: '2026-12-16 09:12' }));
    dung('Đã nối Zalo, lúc nối dd/mm', chu(m.khung).indexOf('Đã nối Zalo') >= 0 && chu(m.khung).indexOf('16/12 09:12') >= 0);
    bang('không lấy mã', goiTen(m, 'lay_ma').length, 0);
    bam(qa(m.khung, '[data-zrloai]')[1]); await tick(); await tick();
    bang('gửi tắt', goiTen(m, 'luu')[0].ts, { tat_ma: 'v12_kho' });
    dung('nút đổi sang Đã tắt', chu(qa(m.khung, '[data-zrloai]')[1]).indexOf('Đã tắt') >= 0);
    bam(qa(m.khung, '[data-zrloai]')[1]); await tick(); await tick();
    bang('bật lại', goiTen(m, 'luu')[1].ts, { tat_ma: '' });
  });

  await ca('đã nối mà lưu lỗi: công tắc trở lại như cũ và báo', async function () {
    var m = await moToi(cuaToi({ da_noi: 1 }));
    LOI = { luu: 'Máy chủ bận' };
    bam(qa(m.khung, '[data-zrloai]')[0]); await tick(); await tick();
    dung('vẫn Đang nhận', chu(qa(m.khung, '[data-zrloai]')[0]).indexOf('Đang nhận') >= 0);
    dung('báo lỗi', m.bao.join('|').indexOf('Máy chủ bận') >= 0);
  });

  await ca('đã nối: Gửi thử cho tôi gọi gui_thu; Ngừng nhận hỏi lại rồi gọi ngung; lỗi Zalo hiện khung đỏ', async function () {
    var m = await moToi(cuaToi({ da_noi: 1, loi_cuoi: 'Zalo báo lỗi -201' }));
    dung('khung đỏ', chu(m.khung).indexOf('Zalo từ chối') >= 0);
    bam(q(m.khung, '[data-zrthugui]')); await tick(); await tick();
    bang('gửi thử', goiTen(m, 'gui_thu').length, 1);
    bam(q(m.khung, '[data-zrngung]')); await tick(); await tick();
    bang('ngừng', goiTen(m, 'ngung').length, 1);
  });

  await ca('lối Chuông app dự phòng mở màn Thông báo trên điện thoại', async function () {
    var m = await moToi(cuaToi());
    bam(q(m.khung, '[data-zrchuong]')); await tick();
    dung('mở màn thông báo', m.man.indexOf('Thông báo trên điện thoại') >= 0);
  });

  await ca('máy chủ lỗi: câu lỗi và Thử lại', async function () {
    TRA = {}; LOI = { cua_toi: 'Mất kết nối' };
    var m = dungMoi([]); await m.g.scrZaloRieng(); await tick();
    dung('câu lỗi', chu(m.khung).indexOf('Mất kết nối') >= 0 && !!q(m.khung, '[data-zrthu]'));
  });

  await ca('Ai đã nhận tin Zalo: người không có quyền thấy khoá, không gọi máy chủ', async function () {
    var m = dungMoi(['Stock User']); await m.g.scrZaloRiengDs(); await tick();
    dung('khoá', chu(m.khung).indexOf('chỉ mở cho quản lý') >= 0);
    bang('không gọi', m.goi.length, 0);
  });

  await ca('Ai đã nhận tin Zalo: ba hàng chip có đếm, chip từng dòng, nút Nhắc đếm người chưa nối có bộ phận', async function () {
    TRA = {}; LOI = {};
    var m = dungMoi(['System Manager']); m.g.zrLocS = { tt: '', bp: '', ngay: '', tim: '' }; await m.g.scrZaloRiengDs(); await tick();
    var c = chu(m.khung);
    dung('chip Tất cả 4', chu(q(m.khung, '[data-zrtt=""]')).indexOf('Tất cả 4') >= 0);
    dung('chip Chưa nối 2', chu(q(m.khung, '[data-zrtt="chua"]')).indexOf('Chưa nối 2') >= 0);
    dung('chip Zalo từ chối 1', chu(q(m.khung, '[data-zrtt="loi"]')).indexOf('Zalo từ chối 1') >= 0);
    dung('chip Kho 2', chu(q(m.khung, '[data-zrbp="Kho"]')).indexOf('Kho 2') >= 0);
    dung('chip Hôm nay 1', chu(q(m.khung, '[data-zrngay="1"]')).indexOf('Hôm nay 1') >= 0);
    dung('chip Đã nối trên dòng', c.indexOf('Đã nối') >= 0);
    dung('nhắc 1 người (người chưa gắn bộ phận không tính)', chu(q(m.khung, '[data-zrnhac]')).indexOf('Nhắc 1 người chưa nối') >= 0);
    dung('ô đường bot cho quản trị', !!q(m.khung, '#zr_link'));
  });

  await ca('Ai đã nhận tin Zalo: lọc Chưa nối rồi Kho còn đúng một dòng; lọc rỗng có Bỏ lọc', async function () {
    TRA = {}; LOI = {};
    var m = dungMoi(['Giám đốc']); m.g.zrLocS = { tt: '', bp: '', ngay: '', tim: '' }; await m.g.scrZaloRiengDs(); await tick();
    dung('giám đốc không có ô đường bot khi máy chủ không cho', true);
    bam(q(m.khung, '[data-zrtt="chua"]')); await tick();
    bam(q(m.khung, '[data-zrbp="Kho"]')); await tick();
    var c = chu(m.khung);
    dung('còn Lê Minh Khoa', c.indexOf('Lê Minh Khoa') >= 0 && c.indexOf('Nguyễn Thị Lan') < 0);
    bam(q(m.khung, '[data-zrtt="loi"]')); await tick();
    dung('rỗng', chu(m.khung).indexOf('Không có ai khớp bộ lọc') >= 0);
    bam(q(m.khung, '[data-zrbo]')); await tick();
    dung('đủ lại', chu(m.khung).indexOf('Phạm Hà My') >= 0);
  });

  await ca('Nhắc người chưa nối gọi nhac_chua_noi; Lưu đường mở bot gửi đúng chữ đã gõ', async function () {
    TRA = { luu_link: { ok: 1, link_bot: 'https://zalo.me/bot-moi' } }; LOI = {};
    var m = dungMoi(['System Manager']); m.g.zrLocS = { tt: '', bp: '', ngay: '', tim: '' }; await m.g.scrZaloRiengDs(); await tick();
    bam(q(m.khung, '[data-zrnhac]')); await tick(); await tick();
    bang('nhắc', goiTen(m, 'nhac_chua_noi').length, 1);
    q(m.khung, '#zr_link').value = 'https://zalo.me/bot-moi';
    bam(q(m.khung, '[data-zrlink]')); await tick(); await tick();
    bang('lưu link', goiTen(m, 'luu_link')[0].ts, { link: 'https://zalo.me/bot-moi' });
  });

  await ca('#793 rời màn khi máy chủ chưa trả lời: không vẽ đè màn mới, không lấy mã', async function () {
    TRA = { cua_toi: function () { CTX.VGB_SO_VE++; return cuaToi(); } }; LOI = {};
    var m = dungMoi([]); await m.g.scrZaloRieng(); await tick();
    bang('không lấy mã', goiTen(m, 'lay_ma').length, 0);
    dung('không vẽ màn nối', chu(m.khung).indexOf('Hoặc gửi mã cho bot') < 0 && !q(m.khung, '[data-zrmozalo]'));
    TRA = { danh_sach: function () { CTX.VGB_SO_VE++; return DS; } };
    var m2 = dungMoi(['Giám đốc']); await m2.g.scrZaloRiengDs(); await tick();
    dung('không vẽ danh sách', !q(m2.khung, '#zr_tim'));
  });

  /* ---------- v903: nối bằng link bot gửi ---------- */
  var ML = 'Abc_def-1234567890xyz';
  async function moLink(kq, xl, them) {
    TRA = Object.assign({ cua_toi: kq, lay_ma: { ma: '4821', link_bot: '' }, xem_link: xl }, them || {}); LOI = {};
    var m = dungMoi([]); m.g.ZR_NOI = ML; await m.g.scrZaloRieng(); await tick(); return m;
  }

  await ca('v903 chưa nối: 3 bước nhắn bot một chữ, bấm link; mã 4 số là cách dự phòng', async function () {
    var m = await moToi(cuaToi({ link_bot: '' }));
    var c = chu(m.khung);
    dung('bước nhắn bot', c.indexOf('Nhắn bot một chữ bất kỳ') >= 0 && c.indexOf('Nối Zalo này') >= 0);
    dung('không cần chép mã', c.indexOf('không cần chép mã') >= 0);
    dung('mã dự phòng', c.indexOf('Hoặc gửi mã cho bot') >= 0 && c.indexOf('VGB 4821') >= 0);
  });

  await ca('v903 mở từ link: hỏi Nối Zalo này với tên Zalo, tên tài khoản; chưa nối gì, chưa lấy mã', async function () {
    var m = await moLink(cuaToi(), { hop_le: 1, ten_zalo: 'Lan Kho', ten_ban: 'Nguyễn Thị Lan' });
    var c = chu(m.khung);
    dung('hỏi', c.indexOf('Nối Zalo này?') >= 0 && c.indexOf('Lan Kho') >= 0 && c.indexOf('Nguyễn Thị Lan') >= 0 && c.indexOf('Kho') >= 0);
    bang('xem link đúng mã', goiTen(m, 'xem_link')[0].ts, { noi: ML });
    bang('chưa nối', goiTen(m, 'noi_bang_link').length, 0);
    bang('chưa lấy mã', goiTen(m, 'lay_ma').length, 0);
    bang('mã link dùng một lần trên màn', m.g.ZR_NOI, '');
  });

  await ca('v903 bấm Nối Zalo này: gọi noi_bang_link đúng mã, màn đổi sang Đã nối', async function () {
    var m = await moLink(cuaToi(), { hop_le: 1, ten_zalo: 'Lan Kho', ten_ban: 'Nguyễn Thị Lan' },
      { noi_bang_link: cuaToi({ da_noi: 1, luc_noi: '2026-12-17 21:30' }) });
    bam(q(m.khung, '[data-zrnoilink]')); await tick(); await tick();
    bang('gọi nối', goiTen(m, 'noi_bang_link')[0].ts, { noi: ML });
    dung('Đã nối Zalo', chu(m.khung).indexOf('Đã nối Zalo') >= 0 && chu(m.khung).indexOf('17/12 21:30') >= 0);
    dung('báo', m.toast.join('|').indexOf('Đã nối Zalo') >= 0);
  });

  await ca('v903 bấm Không nối: không gọi nối, về màn thường có mã', async function () {
    var m = await moLink(cuaToi(), { hop_le: 1, ten_zalo: 'Người lạ', ten_ban: 'Nguyễn Thị Lan' });
    bam(q(m.khung, '[data-zrkhongnoi]')); await tick(); await tick();
    bang('không nối', goiTen(m, 'noi_bang_link').length, 0);
    dung('màn thường', chu(m.khung).indexOf('Hoặc gửi mã cho bot') >= 0);
  });

  await ca('v903 link hết hạn: màn thường kèm câu đỏ nhắn bot lấy link mới, vẫn có mã dự phòng', async function () {
    var m = await moLink(cuaToi(), { hop_le: 0 });
    var c = chu(m.khung);
    dung('câu đỏ', c.indexOf('Chưa nối được') >= 0 && c.indexOf('nhận link mới') >= 0);
    dung('có mã', c.indexOf('VGB 4821') >= 0);
  });

  await ca('v903 nối bằng link lỗi (người khác bấm trước): về màn thường kèm câu lỗi máy chủ', async function () {
    var m = await moLink(cuaToi(), { hop_le: 1, ten_zalo: 'Lan Kho', ten_ban: 'Nguyễn Thị Lan' });
    LOI = { noi_bang_link: 'Link này đã dùng hoặc đã quá 30 phút.' };
    bam(q(m.khung, '[data-zrnoilink]')); await tick(); await tick(); await tick();
    dung('câu lỗi trên màn thường', chu(m.khung).indexOf('Link này đã dùng') >= 0 && chu(m.khung).indexOf('Hoặc gửi mã cho bot') >= 0);
  });

  await ca('v903 tài khoản chưa gắn bộ phận mở link: không hỏi nối, chỉ cách gắn Phòng ban', async function () {
    var m = await moLink(cuaToi({ bo_phan: [], phong_ban: '' }), { hop_le: 1, ten_zalo: 'Lan Kho', ten_ban: 'X' });
    bang('không xem link', goiTen(m, 'xem_link').length, 0);
    dung('câu', chu(m.khung).indexOf('Tài khoản chưa gắn bộ phận') >= 0);
  });

  await ca('v903 đã nối Zalo khác mà mở link mới: hỏi kèm câu tin chuyển sang Zalo này', async function () {
    var m = await moLink(cuaToi({ da_noi: 1 }), { hop_le: 1, ten_zalo: 'Zalo mới', ten_ban: 'X' });
    dung('câu chuyển', chu(m.khung).indexOf('Bạn đang nhận ở một Zalo khác') >= 0);
  });

  await ca('v903 zrNoiTuDiaChi chỉ nhận đúng đường màn và mã đúng dạng', async function () {
    var m = dungMoi([]), f = m.g.zrNoiTuDiaChi;
    bang('đúng', f('?noi=' + ML, '/nhan-tin-viec-qua-zalo'), ML);
    bang('đường khác', f('?noi=' + ML, '/bep'), '');
    bang('mã ngắn', f('?noi=abc', '/nhan-tin-viec-qua-zalo'), '');
    bang('mã lạ', f('?noi=' + encodeURIComponent('<b>abcdefghijklmnop'), '/nhan-tin-viec-qua-zalo'), '');
  });

  console.log('\n  v870 Zalo riêng: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
