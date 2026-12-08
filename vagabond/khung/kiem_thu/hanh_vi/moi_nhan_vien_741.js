/* Ca kiểm HÀNH VI v741: màn Mời nhân viên trên app (98-moi-nhan-vien.js).
 *
 * Nạp THẬT 98-moi-nhan-vien.js cùng các hàm nền nó gọi (h, money, sheet, posChipNut, kmHangChip,
 * errMsg, obChip, dgChip, obDmy, obGanBam, nvCach, tdChuCai) vào DOM giả; máy chủ giả trả đúng
 * hình dạng của moi_nhan_vien.danh_sach, moi, chep_zalo. Mỗi ca bấm đúng chuỗi thao tác của Kế
 * toán hoặc Phòng Nhân sự. Dữ liệu giả cùng dạng.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/moi_nhan_vien_741.js
 */
'use strict';

var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), POS = doc('09-tinh-tien-quay.js'), KM = doc('13-khuyen-mai.js'), KHO = doc('03-kho-chung-tu.js');
var OB = doc('82-onboard.js'), TV = doc('84-thu-viec.js'), NV = doc('85-nhan-vien.js'), TD = doc('60-tuyen-dung.js');
var MAN = doc('98-moi-nhan-vien.js');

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
var HAM = ['h', 'money', 'today', 'vgbChuan', 'vgbKhop', 'sheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(POS, 'posChipNut'), layHam(KM, 'kmHangChip'), layHam(KHO, 'errMsg')])
  .concat(['obChip', 'obDmy', 'coQuyenCaiDatNs'].map(function (t) { return layHam(OB, t); }))
  .concat([layHam(TV, 'dgChip'), layHam(NV, 'nvCach'), layHam(TD, 'tdChuCai')])
  .concat([OB.match(/^var OB_MAU = .*$/m)[0]]).concat(["var OB_VAI_CAI_DAT = ['Accounts Manager', 'AP Kiểm soát (FIN)', 'Giám đốc', 'AP Giám đốc', 'System Manager'];"]).join('\n');

function dong(k, ten, tt, them) {
  return Object.assign({ k: k, loai: 'nhan_vien', ho_ten: ten, email: k.toLowerCase() + '@vi-du.vn', bo_phan: 'BEP', ten_bo_phan: 'Bếp',
    diem: '', ngay_moi: '2026-12-07', ngay_bat_dau: '', nguon: 'Mời trực tiếp', tt: tt, email_tt: '' }, them || {});
}
var DS = {
  dong: [
    dong('HS1', 'Phan Gia Huy', 'cho_mk'),
    dong('HS2', 'Lê Thu Hà', 'cho_hs', { bo_phan: 'QUAY', ten_bo_phan: 'Quầy' }),
    dong('HS3', 'Trần Minh Khoa', 'cho_duyet', { ngay_moi: '2026-10-01', nguon: 'Onboard' }),
    dong('HS4', 'Võ Anh Thư', 'vao_lam', { ngay_moi: '2026-11-20' }),
    dong('pns:ns@doi-tac.vn', 'Phòng Nhân sự Giả', 'cho_mk', { loai: 'pns', bo_phan: '', ten_bo_phan: 'Phòng Nhân sự', nguon: 'Phòng Nhân sự' })
  ],
  hom_nay: '2026-12-08',
  bo_phan: [{ k: 'BEP', ten: 'Bếp' }, { k: 'QUAY', ten: 'Quầy' }],
  diem: [{ k: 'D1', ten: 'Quầy Giả Một' }],
  moi_pns: 1
};
var TRA = {}, LOI = {};

function dungMoi(vai) {
  var tai = dg.taiLieuGia();
  var khung = new dg.ElementGia('div');
  khung.parentNode = tai.body;
  tai.body.children.push(khung);
  var chan = new dg.ElementGia('div');
  chan.setAttribute('class', 'vf');
  chan.parentNode = tai.body;
  tai.body.children.push(chan);
  khung._chan = chan;
  var goi = [], toastDs = [], hoi = [], man = [];
  var that = {
    document: tai, console: console, Math: Math, JSON: JSON, String: String, Array: Array, Object: Object,
    RegExp: RegExp, Promise: Promise, Number: Number, Date: Date, setTimeout: setTimeout, clearTimeout: clearTimeout, isNaN: isNaN, encodeURIComponent: encodeURIComponent,
    navigator: { clipboard: { writeText: function () { return Promise.resolve(); } } },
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
    hoiCo: function (t) { hoi.push(t); return Promise.resolve(true); },
    api: function (duong, ts) {
      goi.push({ duong: duong, ts: ts });
      var t = duong.replace('vagabond.moi_nhan_vien.', '');
      if (LOI[t]) return Promise.reject(new Error(LOI[t]));
      if (t === 'danh_sach') return Promise.resolve(JSON.parse(JSON.stringify(DS)));
      return Promise.resolve(JSON.parse(JSON.stringify(TRA[t] || { ok: 1 })));
    }
  };
  that.window = that;
  vm.runInNewContext(HAM, that, { filename: 'ham-nen.js' });
  vm.runInNewContext(MAN, that, { filename: '98-moi-nhan-vien.js' });
  return { g: that, tai: tai, khung: khung, goi: goi, toast: toastDs, hoi: hoi, man: man };
}

var ket = { dat: 0, hong: 0 };
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function tick() { return new Promise(function (r) { setTimeout(r, 5); }); }
async function ca(ten, ham) {
  try { await ham(); ket.dat++; console.log('  DAT   ' + ten); }
  catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s + (el._chan ? chu(el._chan) : ''); }
function sheet(m) { var ds = m.tai.body.children.filter(function (x) { return x !== m.khung && x !== m.khung._chan; }); return ds.length ? ds[ds.length - 1] : null; }
function bam(el) { if (!el) throw new Error('khong co nut de bam'); el.dispatchEvent(dg.suKien('click', {}, el)); }
function q(el, chon) { return el.querySelectorAll(chon)[0] || (el._chan ? el._chan.querySelectorAll(chon)[0] : undefined); }
function qa(el, chon) { return el.querySelectorAll(chon); }
function goiTen(m, t) { return m.goi.filter(function (x) { return x.duong === 'vagabond.moi_nhan_vien.' + t; }); }
async function mo(vai) { TRA = {}; LOI = {}; var m = dungMoi(vai); m.g.mnvLocS = { tt: '', bp: '', ngay: '', tim: '' }; await m.g.scrMoiNv(); await tick(); return m; }
var KT = ['Accounts Manager'], PNS = ['VGB - Phòng Nhân sự'];

(async function () {
  await ca('người không có quyền: màn khoá, không gọi máy chủ', async function () {
    var m = await mo(['VGB - Tuyển dụng']);
    dung('chữ khoá', chu(m.khung).indexOf('chỉ mở cho Kế toán, giám đốc và Phòng Nhân sự') >= 0);
    bang('không gọi', m.goi.length, 0);
  });

  await ca('Kế toán mở màn: đủ dòng, chip trạng thái có đếm, chip từng dòng', async function () {
    var m = await mo(KT);
    bang('năm dòng', qa(m.khung, '[data-mnvdong]').length, 5);
    var c = chu(q(m.khung, '[data-mnvtt="cho_mk"]'));
    dung('chip Chờ đặt mật khẩu đếm 2: ' + c, c.indexOf('Chờ đặt mật khẩu 2') >= 0);
    dung('chip Tất cả đếm 5', chu(q(m.khung, '[data-mnvtt=""]')).indexOf('Tất cả 5') >= 0);
    dung('chip bộ phận Phòng Nhân sự', !!q(m.khung, '[data-mnvbp="pns"]'));
    dung('dòng có chip Chờ duyệt', chu(m.khung).indexOf('Chờ duyệt') >= 0);
    dung('không hiện mã hồ sơ', chu(m.khung).indexOf('HS1') < 0);
  });

  await ca('bấm chip Chờ đặt mật khẩu rồi chip 30 ngày: chỉ còn dòng khớp, số chip hàng khác theo bộ lọc', async function () {
    var m = await mo(KT);
    bam(q(m.khung, '[data-mnvtt="cho_mk"]')); await tick();
    bang('hai dòng', qa(m.khung, '[data-mnvdong]').length, 2);
    dung('chip bộ phận đếm theo trạng thái đang lọc', chu(q(m.khung, '[data-mnvbp=""]')).indexOf('Mọi bộ phận 2') >= 0);
    bam(q(m.khung, '[data-mnvtt=""]')); await tick();
    bam(q(m.khung, '[data-mnvngay="30"]')); await tick();
    bang('bỏ dòng mời 01/10', qa(m.khung, '[data-mnvdong]').length, 4);
  });

  await ca('lọc không còn dòng: câu rỗng và nút Bỏ lọc đưa về đủ', async function () {
    var m = await mo(KT);
    bam(q(m.khung, '[data-mnvtt="tat"]')); await tick();
    dung('câu rỗng', chu(m.khung).indexOf('Không có lời mời nào khớp bộ lọc') >= 0);
    bam(q(m.khung, '[data-mnvbo]')); await tick();
    bang('đủ năm', qa(m.khung, '[data-mnvdong]').length, 5);
  });

  await ca('máy chủ lỗi: câu lỗi và nút Thử lại gọi lại', async function () {
    var m = dungMoi(KT); m.g.mnvLocS = { tt: '', bp: '', ngay: '', tim: '' };
    LOI = { danh_sach: 'Máy chủ đang bận' };
    await m.g.scrMoiNv(); await tick();
    dung('câu lỗi', chu(m.khung).indexOf('Máy chủ đang bận') >= 0);
    LOI = {};
    bam(q(m.khung, '[data-mnvthu]')); await tick();
    bang('gọi lại', goiTen(m, 'danh_sach').length, 2);
    bang('có dòng', qa(m.khung, '[data-mnvdong]').length, 5);
  });

  await ca('danh sách rỗng: câu hướng dẫn bấm Mời nhân viên', async function () {
    var cu = DS; DS = Object.assign({}, DS, { dong: [] });
    try {
      var m = await mo(KT);
      dung('câu rỗng', chu(m.khung).indexOf('Chưa có lời mời nào') >= 0);
    } finally { DS = cu; }
  });

  await ca('dòng Chờ đặt mật khẩu mời trực tiếp: có Gửi lại, Chép Zalo, Huỷ; dòng onboard Chờ duyệt không có Huỷ', async function () {
    var m = await mo(KT);
    bam(qa(m.khung, '[data-mnvdong]')[0]); await tick();
    var s = chu(sheet(m));
    dung('ba việc: ' + s, s.indexOf('Gửi lại lời mời') >= 0 && s.indexOf('Chép lời mời để dán Zalo') >= 0 && s.indexOf('Huỷ lời mời') >= 0);
    sheet(m).remove ? sheet(m).remove() : null;
    var m2 = await mo(KT);
    var ds = qa(m2.khung, '[data-mnvdong]');
    var i = -1; ds.forEach(function (d, j) { if (chu(d).indexOf('Trần Minh Khoa') >= 0) i = j; });
    bam(ds[i]); await tick();
    var s2 = chu(sheet(m2));
    dung('không Huỷ: ' + s2, s2.indexOf('Huỷ lời mời') < 0 && s2.indexOf('Gửi lại lời mời') >= 0);
  });

  await ca('dòng Đã vào làm: không mở hộp việc, chỉ báo xem ở ô Nhân viên', async function () {
    var m = await mo(KT);
    var ds = qa(m.khung, '[data-mnvdong]');
    var i = -1; ds.forEach(function (d, j) { if (chu(d).indexOf('Võ Anh Thư') >= 0) i = j; });
    bam(ds[i]); await tick();
    dung('không hộp', !sheet(m));
    dung('báo', m.toast.join('|').indexOf('đã vào làm') >= 0);
  });

  await ca('Gửi lại lời mời: hỏi trước, gọi gui_lai đúng khoá dòng, vẽ lại danh sách', async function () {
    var m = await mo(KT);
    bam(qa(m.khung, '[data-mnvdong]')[0]); await tick();
    bam(q(sheet(m), '[data-i="0"]')); await tick(); await tick();
    bang('hỏi một lần', m.hoi.length, 1);
    bang('khoá', goiTen(m, 'gui_lai').map(function (x) { return x.ts.k; }), ['HS1']);
    bang('đọc lại danh sách', goiTen(m, 'danh_sach').length, 2);
  });

  await ca('Chép lời mời để dán Zalo: mở màn chữ từ máy chủ, có nút Chép lời mời', async function () {
    var m = await mo(KT);
    TRA.chep_zalo = { chu: 'Chào Phan Gia Huy, mời bạn vào app.' };
    bam(qa(m.khung, '[data-mnvdong]')[0]); await tick();
    bam(q(sheet(m), '[data-i="1"]')); await tick(); await tick();
    bang('màn', m.g._t, 'Lời mời để dán Zalo');
    dung('chữ', chu(m.khung).indexOf('Chào Phan Gia Huy') >= 0);
    dung('nút chép', !!q(m.khung, '[data-mnvchep]'));
  });

  await ca('form mời nhân viên: thiếu bộ phận bị chặn tại màn, chọn bộ phận qua hộp có tìm, gửi đúng dữ liệu', async function () {
    var m = await mo(KT);
    bam(q(m.khung, '[data-mnvmoi]')); await tick();
    bang('màn form', m.g._t, 'Mời nhân viên');
    m.g.document.getElementById('mnv_ho_ten').value = 'Đỗ Bảo Ngọc';
    m.g.document.getElementById('mnv_email').value = 'ngoc.do@vi-du.vn';
    bam(q(m.khung, '[data-mnvgui]')); await tick();
    dung('chặn thiếu bộ phận', m.toast.indexOf('Chưa chọn bộ phận.') >= 0);
    bang('chưa gọi moi', goiTen(m, 'moi').length, 0);
    bam(q(m.khung, '[data-mnvbpchon]')); await tick();
    dung('hộp có ô tìm', !!q(sheet(m), 'input'));
    bam(q(sheet(m), '[data-i="1"]')); await tick();
    bang('giữ họ tên sau khi vẽ lại', m.g.document.getElementById('mnv_ho_ten').value, 'Đỗ Bảo Ngọc');
    dung('hiện tên bộ phận', chu(q(m.khung, '[data-mnvbpchon]')).indexOf('Quầy') >= 0);
    bam(q(m.khung, '[data-mnvdiem="D1"]')); await tick();
    m.g.document.getElementById('mnv_ngay').value = '2026-12-15';
    TRA.moi = { ok: 1, loi_nhan: 'Đã gửi lời mời tới ngoc.do@vi-du.vn.' };
    bam(q(m.khung, '[data-mnvgui]')); await tick(); await tick();
    var g = goiTen(m, 'moi');
    bang('gọi moi một lần', g.length, 1);
    bang('dữ liệu', JSON.parse(g[0].ts.du_lieu), { loai: 'nhan_vien', ho_ten: 'Đỗ Bảo Ngọc', email: 'ngoc.do@vi-du.vn', sdt: '', bo_phan: 'QUAY', diem: 'D1', ngay_bat_dau: '2026-12-15' });
    dung('báo', m.toast.indexOf('Đã gửi lời mời tới ngoc.do@vi-du.vn.') >= 0);
    bang('về danh sách', m.g._t, 'Mời nhân viên');
    dung('form đã xoá', m.g.mnvForm === null);
  });

  await ca('form mời Phòng Nhân sự: ẩn bộ phận, điểm, ngày; gửi không kèm bộ phận dù đã chọn trước đó', async function () {
    var m = await mo(KT);
    m.g.mnvForm = null;
    bam(q(m.khung, '[data-mnvmoi]')); await tick();
    bam(q(m.khung, '[data-mnvbpchon]')); await tick();
    bam(q(sheet(m), '[data-i="0"]')); await tick();
    bam(q(m.khung, '[data-mnvloai="pns"]')); await tick();
    dung('ẩn bộ phận', !q(m.khung, '[data-mnvbpchon]') && !m.g.document.getElementById('mnv_ngay'));
    m.g.document.getElementById('mnv_ho_ten').value = 'Phòng Nhân sự Giả';
    m.g.document.getElementById('mnv_email').value = 'ns2@doi-tac.vn';
    bam(q(m.khung, '[data-mnvgui]')); await tick(); await tick();
    var d = JSON.parse(goiTen(m, 'moi')[0].ts.du_lieu);
    bang('loại và bộ phận rỗng', [d.loai, d.bo_phan, d.diem, d.ngay_bat_dau], ['pns', '', '', '']);
  });

  await ca('Phòng Nhân sự mời: không có chip Phòng Nhân sự khi máy chủ nói không được mời', async function () {
    var cu = DS; DS = Object.assign({}, DS, { moi_pns: 0 });
    try {
      var m = await mo(PNS);
      m.g.mnvForm = null;
      bam(q(m.khung, '[data-mnvmoi]')); await tick();
      dung('không chip pns', !q(m.khung, '[data-mnvloai="pns"]') && !!q(m.khung, '[data-mnvloai="nhan_vien"]'));
    } finally { DS = cu; }
  });

  await ca('máy chủ từ chối lời mời: báo đúng câu, ở lại form, giữ chữ đã gõ', async function () {
    var m = await mo(KT);
    m.g.mnvForm = null;
    bam(q(m.khung, '[data-mnvmoi]')); await tick();
    m.g.document.getElementById('mnv_ho_ten').value = 'Đỗ Bảo Ngọc';
    m.g.document.getElementById('mnv_email').value = 'ngoc.do@vi-du.vn';
    bam(q(m.khung, '[data-mnvbpchon]')); await tick();
    bam(q(sheet(m), '[data-i="0"]')); await tick();
    LOI.moi = 'Email ngoc.do@vi-du.vn đã có hồ sơ nhân sự';
    bam(q(m.khung, '[data-mnvgui]')); await tick(); await tick();
    dung('báo lỗi', m.toast.join('|').indexOf('đã có hồ sơ nhân sự') >= 0);
    dung('còn form', !!q(m.khung, '[data-mnvgui]'));
    bang('giữ tên', m.g.mnvForm.ho_ten, 'Đỗ Bảo Ngọc');
  });

  console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
