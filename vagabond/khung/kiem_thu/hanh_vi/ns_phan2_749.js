/* Ca kiểm HÀNH VI v801 #749 phần 2: giờ ca lệch tên (NS01), thẻ duyệt theo lượt và đúng mã (NS03, NS05),
 * phạm vi "Mọi lúc" (NS04), Thôi giữ lựa chọn bộ phận, hộp chọn nhiều có trạng thái rõ.
 * Khung DOM giả và máy chủ giả chép từ cham_cong_703.js. Dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/ns_phan2_749.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var HT = doc('07-hop-thoai.js'), NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KM = doc('13-khuyen-mai.js'), KHO = doc('03-kho-chung-tu.js');
var TD = doc('60-tuyen-dung.js'), OB = doc('82-onboard.js'), TV = doc('84-thu-viec.js'), NV = doc('85-nhan-vien.js'), CHS = doc('86-chuyen-ho-so.js'), CC = ['87-cham-cong.js', '88-duyet-ns.js', '89-xep-lich.js', '90-bang-cong.js', '91-cai-dat-cham-cong.js', '92-dang-ky-ca.js', '93-quyen-ns.js', '94-nhan-su-them.js'].map(doc);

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
var HAM = ['h', 'money', 'vgbChuan', 'vgbKhop', 'sheet', 'confirmSheet', 'promptSheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg')]).join('\n');

var TRA = null, MOI = null, NVKQ = null, TRA_THEO = {};

function dungMoi(vai, thatHop) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body; tai.body.children.push(khung);
  var chan = new dg.ElementGia('div');
  chan.setAttribute('class', 'vf'); chan.parentNode = tai.body; tai.body.children.push(chan);
  var goi = [], toastDs = [], diDen = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object, RegExp: RegExp,
    Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN, encodeURIComponent: encodeURIComponent,
    S: { roles: vai, stack: [] }, frappe: { csrf_token: 'tk' },
    hasRole: function (r) { return vai.indexOf(r) >= 0; },
    frame: function (t, html, opt) {
      khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; khung.oninput = null; that._t = t;
      chan.innerHTML = (opt && opt.footer) || ''; chan._nghe = {}; chan.onclick = null;
      return khung;
    },
    /* v706: go và back có chồng màn thật, để ca kiểm đúng đường lùi. */
    go: function (fn, rep) { if (rep && that.S.stack.length) that.S.stack[that.S.stack.length - 1] = fn; else that.S.stack.push(fn); return fn(); },
    back: function () { that.S.stack.pop(); var f = that.S.stack[that.S.stack.length - 1]; return f ? f() : null; },
    busy: function () {},
    toast: function (m) { toastDs.push(m); },
    navigator: { clipboard: { writeText: function () { return Promise.resolve(); } } },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var t = TRA_THEO[duong];
      if (t instanceof Error) return Promise.reject(t);
      return Promise.resolve(JSON.parse(JSON.stringify(t === undefined ? { ok: 1 } : (typeof t === 'function' ? t(ts) : t))));
    }
  };
  that.window = that;
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(TD, that, { filename: '60-tuyen-dung.js' });
  vm.runInNewContext(OB, that, { filename: '82-onboard.js' });
  vm.runInNewContext(TV, that, { filename: '84-thu-viec.js' });
  vm.runInNewContext(NV, that, { filename: '85-nhan-vien.js' });
  vm.runInNewContext(CHS, that, { filename: '86-chuyen-ho-so.js' });
  CC.forEach(function (m, i) { vm.runInNewContext(m, that, { filename: 'cc-' + i + '.js' }); });
  that.hoiCo = function (td) { that._hoi = td; return Promise.resolve(that._dongY !== false); };
  that.hoiChu = function (td, nhan) { that._hoiChu = (that._hoiChu || []).concat([nhan]); return Promise.resolve((that._traLoi || []).shift()); };
  that.hoiNgay = function () { return Promise.resolve((that._ngay || []).shift() || ''); };
  that.hoiChonNhieu = function () { return Promise.resolve(that._chonNhieu || null); };
  /* Ca cần hộp chọn THẬT của 07-hop-thoai.js (Thôi, bỏ hết, trạng thái chọn). */
  if (thatHop) vm.runInNewContext('var VGB_NGUONG_TIM = 7;\n' + ['hopKhung', 'hcnTo', 'hoiChonNhieu', 'vgbCanOTim', 'vgbOTim', 'vgbNoiOTim'].map(function (t) { return layHam(HT, t); }).join('\n'), that, { filename: '07-hop-thoai.js' });
  that.obDmy = function (s) { var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/); return m ? m[3] + '/' + m[2] + '/' + m[1] : ''; };
  /* Màn khác mà các màn này mở: ghi lại để ca kiểm biết đã mở đúng màn với đúng mã. */
  that.scrObPhieu = function (uv, ma) { diDen.push(['onboard', uv || '', ma || '']); };
  that.scrHsns = function (ma) { diDen.push(['ho_so', ma || '']); };
  return { g: that, tai: tai, khung: khung, chan: chan, goi: goi, toast: toastDs, di: diDen };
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
function sheet(m) { var ds = m.tai.body.children.filter(function (x) { return x !== m.khung && x !== m.chan; }); return ds.length ? ds[ds.length - 1] : null; }
function bam(el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function q(m, chon) { return m.khung.querySelectorAll(chon)[0] || m.chan.querySelectorAll(chon)[0]; }
function go(m, el, v) { el.value = v; el.dispatchEvent(dg.suKien('input', {}, el)); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.thu_viec.' + t; }); }

var HN = '2026-12-01';
function goiCua(m, d) { return m.goi.filter(function (x) { return x.duong === d; }); }
function nutTheoChu(el, ch) { var ds = el.querySelectorAll('button'); for (var i = 0; i < ds.length; i++) if (chu(ds[i]).indexOf(ch) >= 0) return ds[i]; return null; }
function luaChon(s, ch) { var ds = s.querySelectorAll('.shi'); for (var i = 0; i < ds.length; i++) if (chu(ds[i]).indexOf(ch) === 0) return ds[i]; return null; }


function the(m, ma) { return m.khung.querySelectorAll('[data-dyluot="' + ma + '"]')[0]; }

(async function () {
  /* ---------------- NS01: giờ ca lệch với giờ ghi trong tên ---------------- */
  await ca('NS01 đọc khung giờ trong tên: 12:00 - 20:30, 12h-20h30, 6g tới 14g; số trơn và tên không giờ thì không đoán', async function () {
    var m = dungMoi([]);
    bang('dấu hai chấm', m.g.ccKhungTrongTen('Full 12:00 - 20:30'), { vao: '12:00', ra: '20:30' });
    bang('chữ h', m.g.ccKhungTrongTen('Ca chiều 12h-20h30'), { vao: '12:00', ra: '20:30' });
    bang('chữ g và tới', m.g.ccKhungTrongTen('Sáng 6g tới 14g'), { vao: '06:00', ra: '14:00' });
    bang('số trơn không đoán', m.g.ccKhungTrongTen('Ca 12-20'), null);
    bang('tên không giờ', m.g.ccKhungTrongTen('Full Sáng'), null);
  });

  await ca('NS01 ca tên 12:00 - 20:30 cài 00:00 - 20:30: báo lệch 12 tiếng, nói rõ công tính theo giờ cài đặt, không đổi giờ', async function () {
    var m = dungMoi([]);
    var g = m.g.ccGioCa({ ten: 'Full 12:00 - 20:30', vao: '00:00', ra: '20:30', nghi_giua: 30 });
    dung('lệch 12 tiếng', g.lech.indexOf('giờ vào lệch 12 tiếng') >= 0 && g.lech.indexOf('chọn nhầm SA, CH') >= 0);
    dung('tính theo giờ cài đặt', g.lech.indexOf('tính công theo giờ cài đặt') >= 0);
    bang('đọc đúng giờ cài đặt, độ dài sau nghỉ', g.chu, 'Ca từ 00:00 tới 20:30, dài 20 giờ 30 phút, trừ nghỉ 30 phút còn 20 giờ.');
    bang('bản ngắn cho thẻ', g.lech_ngan, 'Giờ khác tên ca: tên ghi 12:00 - 20:30, công tính theo 00:00 - 20:30.');
    var g2 = m.g.ccGioCa({ ten: 'Gãy 12:30 - 21:00', vao: '00:30', ra: '21:00' });
    dung('00:30 so với 12:30', g2.lech.indexOf('giờ vào lệch 12 tiếng') >= 0);
    var dung1 = m.g.ccGioCa({ ten: 'Full 12:00 - 20:30', vao: '12:00', ra: '20:30', nghi_giua: 30 });
    bang('khớp thì im', [dung1.lech, dung1.lech_ngan, dung1.chu], ['', '', 'Ca từ 12:00 tới 20:30, dài 8 giờ 30 phút, trừ nghỉ 30 phút còn 8 giờ.']);
    var dem = m.g.ccGioCa({ ten: 'Ca đêm 22:00 - 06:00', vao: '22:00', ra: '06:00' });
    bang('qua đêm hợp lệ không báo lệch', [dem.lech, dem.qua_dem, dem.gio], ['', true, '22:00 - 06:00 hôm sau']);
    var lech2 = m.g.ccGioCa({ ten: 'Full 08:00 - 16:00', vao: '08:00', ra: '17:00' });
    dung('lệch giờ ra 1 giờ', lech2.lech.indexOf('giờ ra lệch 1 giờ') >= 0 && lech2.lech.indexOf('SA, CH') < 0);
  });

  var XL = { tuan: '2026-11-30', diem: 'd1', bo_phan: 'BP1', hom_nay: HN, ds_diem: [{ ma: 'd1', ten: 'Điểm Mẫu' }], ds_bo_phan: [{ ma: 'BP1', ten: 'Phục vụ' }],
    ca: [{ ma: 'tr', ten: 'Full 12:00 - 20:30', vao: '00:00', ra: '20:30', nghi_giua: 30, so_nguoi: 1 }, { ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', nghi_giua: 30, so_nguoi: 1 }],
    nhan_vien: [{ nhan_vien: 'E1', ho_ten: 'Người Một' }], nghi: {}, dong: [] };

  await ca('NS01 Xếp lịch: thẻ ca tách tên và giờ cài đặt; ca lệch có một dòng đỏ, ca đúng thì không; nút ngày rộng tối thiểu 44', async function () {
    TRA_THEO = { 'vagabond.cham_cong.xep_lich_xem': XL };
    var m = dungMoi(['Accounts Manager']);
    m.g.xepS = { tuan: '', diem: '', bo_phan: '', ngay: '' };
    await m.g.scrXepLich(); await tick();
    var c = chu(m.khung);
    dung('giờ cài đặt hiện riêng', c.indexOf('00:00 - 20:30 · 20 giờ làm') >= 0);
    dung('báo lệch đúng một lần', c.split('Giờ khác tên ca').length === 2);
    dung('ca đúng giờ không báo', c.indexOf('06:00 - 14:30 · 8 giờ làm') >= 0);
    var nut = m.khung.querySelectorAll('[data-xlngay]');
    bang('bảy nút ngày rộng tối thiểu 44', nut.filter(function (x) { return /min-width:44px/.test(x.getAttribute('style')); }).length, 7);
  });

  var CD = function () {
    return { ban: 5, tinh_trang: {}, ten_kiem: { wifi_dinh_vi: 'Wifi công ty + Định vị' }, ten_yc: {},
      ds_bo_phan: [{ ma: 'BP1 - TV', ten: 'Phục vụ' }, { ma: 'BP2 - TV', ten: 'Pha chế' }],
      cd: { kiem: 'wifi_dinh_vi', quyen: {}, diem: [], loai_nghi: [], yeu_cau: {}, bo_phan: {}, theo_ca: {},
        ca: [{ ma: 'tr', ten: 'Full 12:00 - 20:30', vao: '00:00', ra: '20:30', nghi_giua: 30, so_nguoi: 1, he_so: 1, hoat_dong: 1, diem: [], bo_phan: ['BP1 - TV'] },
          { ma: 'fs', ten: 'Full Sáng', vao: '06:00', ra: '14:30', nghi_giua: 0, so_nguoi: 1, he_so: 1, hoat_dong: 1, diem: [], bo_phan: [] }] } };
  };

  await ca('NS01 Cài đặt: danh sách ca có chip Giờ khác tên đúng một ca; màn sửa đọc cảnh báo; Xong mục này hỏi lại, Huỷ thì không lưu', async function () {
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD(), 'vagabond.cham_cong.cai_dat_luu': CD() };
    var m = dungMoi(['Accounts Manager']);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="ca"]')); await tick();
    bang('một chip Giờ khác tên', chu(m.khung).split('Giờ khác tên').length - 1, 1);
    bam(q(m, '[data-cdcmot="0"]')); await tick();
    dung('màn sửa có cảnh báo', chu(m.khung).indexOf('Tên ca ghi 12:00 - 20:30 nhưng giờ cài đặt là 00:00 - 20:30') >= 0);
    bam(m.chan.querySelectorAll('[data-cdcxong]')[0]); await tick(); await tick();
    var s = sheet(m);
    dung('hỏi lại trước khi lưu', !!s && chu(s).indexOf('Giờ ca khác giờ ghi trong tên') >= 0);
    bam(s.querySelectorAll('[data-n]')[0]); await tick(); await tick();
    bang('Huỷ thì không lưu', goiCua(m, 'vagabond.cham_cong.cai_dat_luu').length, 0);
    bam(m.chan.querySelectorAll('[data-cdcxong]')[0]); await tick(); await tick();
    bam(sheet(m).querySelectorAll('[data-y]')[0]); await tick(); await tick();
    var g = goiCua(m, 'vagabond.cham_cong.cai_dat_luu');
    bang('Vẫn lưu thì lưu đúng giờ cũ, không đổi theo tên', [g.length, JSON.parse(g[0].ts.du_lieu).ca[0].vao], [1, '00:00']);
  });

  await ca('Bộ phận của ca: Thôi giữ nguyên lựa chọn cũ; bỏ chọn hết rồi bấm Dùng cho mọi bộ phận mới thành mọi bộ phận', async function () {
    TRA_THEO = { 'vagabond.cham_cong.cai_dat_xem': CD(), 'vagabond.cham_cong.cai_dat_luu': CD() };
    var m = dungMoi(['Accounts Manager'], true);
    m.g.go(m.g.scrCdCc); await tick();
    bam(q(m, '[data-cdcnhom="ca"]')); await tick();
    bam(q(m, '[data-cdcmot="0"]')); await tick();
    bam(q(m, '[data-cdccabp]')); await tick();
    var s = sheet(m);
    bam(s.querySelectorAll('[data-hcx]')[0]); await tick(); await tick();
    bang('Thôi giữ BP1', m.g.cdcS.sua._mot.bo_phan, ['BP1 - TV']);
    bam(q(m, '[data-cdccabp]')); await tick();
    s = sheet(m);
    bam(s.querySelectorAll('.x')[0]); await tick(); await tick();
    bang('dấu X giữ BP1', m.g.cdcS.sua._mot.bo_phan, ['BP1 - TV']);
    bam(q(m, '[data-cdccabp]')); await tick();
    s = sheet(m);
    bam(s.querySelectorAll('[data-hcn="BP1 - TV"]')[0]); await tick();
    var nut = s.querySelectorAll('[data-hcn-xong]')[0];
    bang('nút nói rõ mọi bộ phận', chu(nut), 'Dùng cho mọi bộ phận');
    bam(nut); await tick(); await tick();
    bang('chủ động bỏ hết thành mọi bộ phận', m.g.cdcS.sua._mot.bo_phan, []);
  });

  await ca('Hộp chọn nhiều: dòng chọn ghi aria-pressed và data-chon; chọn, bỏ chọn, chọn lại đều cập nhật; không có tuy.rong thì bỏ hết không trả gì', async function () {
    var m = dungMoi([], true);
    var hua = m.g.hoiChonNhieu('Người phụ trách', '', [{ k: 'a', nhan: 'Người A', mo_ta: 'a@example.com' }, { k: 'b', nhan: 'Người B' }], ['a'], 'Chọn');
    var s = sheet(m), a = s.querySelectorAll('[data-hcn="a"]')[0], b = s.querySelectorAll('[data-hcn="b"]')[0];
    bang('ban đầu', [a.getAttribute('aria-pressed'), a.getAttribute('data-chon'), b.getAttribute('data-chon')], ['true', '1', '0']);
    bam(a); bam(b);
    bang('đổi chọn', [a.getAttribute('data-chon'), b.getAttribute('data-chon'), b.getAttribute('aria-pressed')], ['0', '1', 'true']);
    bam(b);
    bang('bỏ hết', [a.getAttribute('data-chon'), b.getAttribute('data-chon')], ['0', '0']);
    bam(s.querySelectorAll('[data-hcn-xong]')[0]); await tick();
    dung('không tuy.rong thì nút chốt không đóng hộp', !!sheet(m));
    bam(s.querySelectorAll('[data-hcx]')[0]);
    bang('Thôi trả null', await hua, null);
  });

  /* ---------------- NS03, NS05: thẻ duyệt theo lượt ---------------- */
  var DY = { hom_nay: HN, tu: '2026-09-30', den: '2027-02-01', dong: [
    { ma: 'YC-PM', loai: 'phat_sinh', nhom: 'cham_cong', ten_loai: 'Ca phát sinh', ten_ngay: 'Hôm nay 01/12', ngay: HN, ho_ten: 'Nhân Viên Mẫu', bo_phan: 'BPX - TV', diem: 'd9',
      noi: 'Marketing · Bếp Tổng', tt: 'Chờ duyệt', mau: 'y', ly_do: 'Chấm công khi chưa có lịch', duyet: 1, ban_luu: 0, ban_lich: 3, khoa_ngay: 'E1|' + HN, luot_so: 2, luot_tong: 2,
      gio_vao: '13:00', gio_ra: '17:15', tt_luot: 'Đã ra', giay_luot: 15300, tong_ngay: '8 giờ 15 phút', dau_hieu: [], chu_cong: 'Duyệt lượt này: dự kiến 0,531 công',
      sua: 'ra 17:20 sửa thành 17:15', vao_cham: '13:00', ra_cham: '17:20' },
    { ma: 'YC-AM', loai: 'phat_sinh', nhom: 'cham_cong', ten_loai: 'Ca phát sinh', ten_ngay: 'Hôm nay 01/12', ngay: HN, ho_ten: 'Nhân Viên Mẫu', bo_phan: 'BPX - TV', diem: 'd9',
      noi: 'Marketing · Bếp Tổng', tt: 'Chờ duyệt', mau: 'y', ly_do: 'Chấm công khi chưa có lịch', duyet: 1, ban_luu: 1, ban_lich: 2, khoa_ngay: 'E1|' + HN, luot_so: 1, luot_tong: 2,
      gio_vao: '08:00', gio_ra: '12:00', tt_luot: 'Đã ra', giay_luot: 14400, tong_ngay: '8 giờ 15 phút', dau_hieu: [], chu_cong: 'Duyệt lượt này: dự kiến 0,5 công' },
    { ma: 'YC-K', loai: 'phat_sinh', nhom: 'cham_cong', ten_loai: 'Ca phát sinh', ten_ngay: 'Hôm nay 01/12', ngay: HN, ho_ten: 'Người Khác', bo_phan: 'BPY - TV', diem: 'd1',
      noi: 'Thu ngân · D1', tt: 'Chờ duyệt', mau: 'y', ly_do: 'Chấm công khi chưa có lịch', duyet: 1, ban_luu: 0, ban_lich: 1, khoa_ngay: 'E2|' + HN, luot_so: 1, luot_tong: 1,
      gio_vao: '09:00', gio_ra: '', tt_luot: 'Thiếu giờ ra', giay_luot: 0, tong_ngay: '0 phút', dau_hieu: ['Thiếu giờ ra'], ly_do_chua_tinh: 'Chưa tính được công: thiếu giờ ra.' }] };

  await ca('NS03, NS05 hai lượt cùng người, ngày, lý do: một thẻ ngày, lượt xếp theo giờ, khác nhau ở giờ, thời lượng, công dự kiến; tên nơi làm không lộ mã', async function () {
    TRA_THEO = { 'vagabond.yeu_cau_ns.ds_duyet': DY, 'vagabond.yeu_cau_ns.xu_ly': { tt: 'Đã duyệt' } };
    var m = dungMoi(['Accounts Manager']);
    m.g.dyS = { tt: 'cho', nhom: '', khoang: '' };
    await m.g.scrNsDuyet(); await tick();
    var c = chu(m.khung);
    bang('tên người hiện một lần cho hai lượt', c.split('Nhân Viên Mẫu').length - 1, 1);
    dung('tổng ngày', c.indexOf('Tổng đã ra trong ngày: 8 giờ 15 phút · 2 lượt') >= 0);
    dung('lượt 1 đứng trước lượt 2', c.indexOf('Lượt 1 · 08:00 - 12:00') >= 0 && c.indexOf('Lượt 1 · 08:00 - 12:00') < c.indexOf('Lượt 2 · 13:00 - 17:15'));
    dung('thời lượng từng lượt', chu(the(m, 'YC-AM')).indexOf('4 giờ') >= 0 && chu(the(m, 'YC-PM')).indexOf('4 giờ 15 phút') >= 0);
    dung('giờ sửa của lượt chiều', chu(the(m, 'YC-PM')).indexOf('Đã sửa: ra 17:20 sửa thành 17:15') >= 0);
    dung('công dự kiến', chu(the(m, 'YC-AM')).indexOf('dự kiến 0,5 công') >= 0);
    dung('tên nơi làm', c.indexOf('Marketing · Bếp Tổng') >= 0 && c.indexOf('BPX - TV') < 0 && c.indexOf('d9') < 0);
    dung('lượt thiếu giờ ra có lý do chưa tính', chu(the(m, 'YC-K')).indexOf('Chưa tính được công: thiếu giờ ra.') >= 0);
    dung('lý do nêu một lần trong thẻ ngày', chu(m.khung).split('Lý do: Chấm công khi chưa có lịch').length - 1 === 2);
  });

  await ca('NS05 nút Duyệt ghi rõ lượt và giờ, gửi đúng mã của lượt chiều cùng số lần lưu đơn và dòng lịch; không duyệt gộp', async function () {
    TRA_THEO = { 'vagabond.yeu_cau_ns.ds_duyet': DY, 'vagabond.yeu_cau_ns.xu_ly': { tt: 'Đã duyệt' } };
    var m = dungMoi(['Accounts Manager']);
    m.g.dyS = { tt: 'cho', nhom: '', khoang: '' };
    await m.g.scrNsDuyet(); await tick();
    var nut = nutTheoChu(the(m, 'YC-PM'), 'Duyệt lượt 2 · 13:00 - 17:15');
    dung('nút ghi lượt và giờ', !!nut);
    bam(nut); await tick(); await tick();
    var g = goiCua(m, 'vagabond.yeu_cau_ns.xu_ly');
    bang('một lời gọi đúng mã chiều', g.map(function (x) { return [x.ts.ma, x.ts.viec, x.ts.ban_luu, x.ts.ban_lich]; }), [['YC-PM', 'duyet', '0', '3']]);
  });

  await ca('NS05 lượt chồng giờ: Duyệt hỏi lại nêu lượt và giờ; Huỷ thì không gọi máy chủ', async function () {
    var d = JSON.parse(JSON.stringify(DY));
    d.dong[0].dau_hieu = ['Chồng giờ']; d.dong[1].dau_hieu = ['Chồng giờ'];
    TRA_THEO = { 'vagabond.yeu_cau_ns.ds_duyet': d };
    var m = dungMoi(['Accounts Manager']);
    m.g.dyS = { tt: 'cho', nhom: '', khoang: '' };
    await m.g.scrNsDuyet(); await tick();
    dung('chip chồng giờ', chu(the(m, 'YC-AM')).indexOf('Chồng giờ') >= 0);
    bam(nutTheoChu(the(m, 'YC-AM'), 'Duyệt lượt 1')); await tick();
    var s = sheet(m);
    dung('hỏi lại nêu lượt', !!s && chu(s).indexOf('Duyệt lượt 1 · 08:00 - 12:00?') >= 0);
    bam(s.querySelectorAll('[data-n]')[0]); await tick(); await tick();
    bang('không gọi', goiCua(m, 'vagabond.yeu_cau_ns.xu_ly').length, 0);
  });

  await ca('NS04 khoảng ngày: chip cuối ghi ±62 ngày, câu dưới ghi ngày đầu, ngày cuối và đếm theo đơn', async function () {
    TRA_THEO = { 'vagabond.yeu_cau_ns.ds_duyet': DY };
    var m = dungMoi(['Accounts Manager']);
    m.g.dyS = { tt: 'cho', nhom: '', khoang: '' };
    await m.g.scrNsDuyet(); await tick();
    var c = chu(m.khung);
    dung('không còn chữ Mọi lúc', c.indexOf('Mọi lúc') < 0 && c.indexOf('±62 ngày') >= 0);
    dung('câu phạm vi', c.indexOf('Danh sách có đơn ngày 30/09 tới 01/02. Số trên chip là số đơn.') >= 0);
  });

  console.log('\n  v801 #749 phần 2: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
