/* Bo ca kiem HANH VI v579 (#420): man Doi soat nha cung cap tren app /bep.
 *
 * CHAY THAT:
 *   - khung app that (01-khung-app.js: go, reset, frame),
 *   - thanh cong cu danh sach that (15-khuon-danh-sach.js),
 *   - man doi soat that (52-doi-soat-vendor.js).
 * May chu va FileReader la ban gia. Ca kiem bam dung chuoi thao tac cua ke
 * toan (bam chip, bam dong, chon tep, bam Nhan), KHONG goi them ham nao cua
 * man de "cho chac" (quy tac 15). Khong do CSS: anh chup nam tren PR.
 *
 * Chay:  node vagabond/khung/kiem_thu/hanh_vi/doi_soat_vendor_579.js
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

/* ---------------- may chu gia ---------------- */
function nguon(name, vendor, tt, them) {
  return Object.assign({ name: name, vendor: vendor, nhom: 'Tiền bán', ten_mau: 'Báo cáo ngày', tu_ngay: '2026-07-17',
    den_ngay: '2026-07-17', trang_thai: tt, trang_thai_tien: '', so_dong: 3, thuc_nhan: 668915, so_chua_noi: 0,
    so_da_noi: 3, kenh_nhan: 'Tải tay' }, them || {});
}

function mayChu(canh) {
  canh = canh || {};
  var goi = [];
  return {
    goi: goi,
    cuoi: function (m) { var r = goi.filter(function (x) { return x.m === m; }); return r[r.length - 1]; },
    dem: function (m) { return goi.filter(function (x) { return x.m === m; }).length; },
    api: async function (m, a) {
      goi.push({ m: m, a: JSON.parse(JSON.stringify(a || {})) });
      if (m === 'vagabond.doi_soat_vendor.ds') {
        if (canh.dsLoi) throw new Error('Đối soát nhà cung cấp chỉ mở cho Kế toán và Giám đốc.');
        return { hang: [nguon('DSN-1', 'GrabFood', 'Đã nhận', { so_chua_noi: 2 }), nguon('DSN-2', 'Payoo', 'Cần xử lý')],
          dem: { tat_ca: 2, 'Cần xử lý': 1, 'Chưa thấy tiền về': 1, 'Lệch tiền về': 2, 'Cần chọn tiền về': 3, 'Chờ tiền về': 6,
            'nhom:Tiền bán': 2, 'nhom:Thẻ tín dụng': 1 },
          dem_vendor: { tat_ca: 2, GrabFood: 1, Payoo: 1 }, vendor: ['GrabFood', 'Payoo'], con: canh.nhieuNguon && (a.trang || 0) < 1 ? 1 : 0,
          tong: a.trang_thai ? { tat_ca: 1023532, theo_loc: 668915 } : { tat_ca: 1023532 },
          cong_ty_nhan: canh.ctNhan || ['Vagabond'], nhan_cong_ty: canh.ctTen || {} };
      }
      if (m === 'vagabond.doi_soat_vendor.suc_khoe') {
        return [{ vendor: 'GrabFood', so_nguon: 1, ky_moi: '2026-07-17' }, { vendor: 'Be', so_nguon: 0 }];
      }
      if (m === 'vagabond.doi_soat_vendor.tai_len') return { file_url: '/private/files/x.pdf', ten: a.ten };
      if (m === 'vagabond.doi_soat_vendor.xem_truoc') {
        if (canh.daCo) return [{ ten_tep: 'x.pdf', ten_mau: 'GrabFood: báo cáo ngày', da_co: 'DSN-1', mau: 'grabfood', loi: [], so: {} }];
        if (canh.tuChoi) return [{ ten_tep: 'x.pdf', ten_mau: 'GrabFood: báo cáo ngày', da_co: 'DSN-1', doc_lai: '', tu_choi: 1,
          mau: 'grabfood', trang_thai: 'Cần xử lý', loi: [], so: { moi: 4 } }];
        if (canh.khacPhap) return [{ ten_tep: 'x.pdf', ten_mau: 'GrabFood: báo cáo ngày', da_co: '', doc_lai: '', phap_nhan_khac: 1,
          mau: 'grabfood', loi: [], so: { moi: 4 } }];
        return [{ ten_tep: 'x.pdf', ten_mau: 'GrabFood: báo cáo ngày', mau: 'grabfood', nhom: 'Tiền bán', trang_thai: 'Cần xử lý',
          tu_ngay: '2026-07-17', den_ngay: '2026-07-17', ngay_tien_ve: '2026-07-18', so: { moi: 4, trung: 0, loi: 1 },
          tong: { thuc_nhan: 668915 }, tong_tep: { thuc_nhan: 668915 }, loi: [], canh_bao: [],
          dong_loi: [{ vi_tri: 9, ly_do: 'Dòng đơn không đọc được' }] }];
      }
      if (m === 'vagabond.doi_soat_vendor.nhan') return [{ name: 'DSN-9' }];
      if (m === 'vagabond.doi_soat_vendor.chi_tiet') {
        var dong = [
          { name: 'a', ma_don: 'GF-101', loai: 'ban', ngay: '2026-07-17', gio: '21:28:00', thuc_nhan: 210641, phi: 49359,
            trang_thai_khop: 'Đã nối', sales_invoice: 'HDB-1' },
          { name: 'b', ma_don: '', mo_ta: '', loai: 'phi_ky', ngay: '2026-07-17', thuc_nhan: -49140, trang_thai_khop: 'Không áp dụng' },
          { name: 'c', ma_don: 'GF-103F', loai: 'ban', ngay: '2026-07-17', thuc_nhan: 144976, trang_thai_khop: 'Không thấy chứng từ',
            ghi_chu_khop: 'Không có hoá đơn bán cùng mã hoặc cùng tiền trong khoảng ngày.' }];
        if (canh.theoTien) dong.push({ name: 'd', ma_don: 'GF-104', loai: 'ban', ngay: '2026-07-17', thuc_nhan: 99000,
          trang_thai_khop: canh.daXacNhan ? 'Đã nối' : 'Nối theo tiền', sales_invoice: 'HDB-4', ghi_chu_khop: 'Chỉ khớp số tiền.' });
        if (a.loc === 'chua_noi') dong = dong.filter(function (d) { return d.trang_thai_khop !== 'Đã nối' && d.trang_thai_khop !== 'Không áp dụng'; });
        return { nguon: nguon(a.name, 'GrabFood', 'Đã nhận', { trang_thai_tien: 'Đã thấy tiền về', giao_dich_ngan_hang: 'BT-1', tong_tep: 668915,
          so_chua_noi: 1, so_da_noi: 1 }), buoc: { tt: 'xnxxvn', hien: 5, ghi: '1/2 dòng đã nối', xac_nhan_duoc: 0,
            nhan: ['Tải tay', 'Tải tay trước khi có duyệt, chưa xác thực', 'Đọc đủ dòng, khớp tổng trên tệp', 'Tiền về ngân hàng khớp',
              '1/2 dòng đã nối', 'Mở khi năm bước trước xanh'] }, quyen: { xac_nhan: 1 }, them: { tien_ve: '', ban_sua: canh.banSua && !canh.daDungSua ? [{ khoa: 'K-GF-101', vi_tri: 1,
            ma: 'GF-101', ngay: '2026-07-17', dau_cu: 'dau-A', moi: { mo_ta: 'GrabFood tiền mặt', thuc_nhan: 210641 },
            cu: { nguon: 'DSN-0', mo_ta: 'GrabFood thẻ/ví', thuc_nhan: 210641 } }] : [] },
          dong: dong, con: canh.nhieu && (a.trang || 0) < 2 ? 1 : 0 };
      }
      if (m === 'vagabond.doi_soat_vendor.doi_chieu_lai') return { ok: 1 };
      if (m === 'vagabond.doi_soat_vendor.dung_ban_sua') { canh.daDungSua = true; return { ok: 1, nguon: a.name }; }
      if (m === 'vagabond.doi_soat_vendor.xac_nhan_noi') { canh.daXacNhan = true; return { ok: 1, nguon: 'DSN-1' }; }
      if (m === 'vagabond.doi_soat_vendor.quet_email') return { so_tep: 2 };
      /* v641: khối hộp thư doisoat@ và nút Đọc hộp thư ngay. */
      if (m === 'vagabond.doi_soat_vendor.hop_thu') return { trang: 'chay', dia_chi: 'doisoat@x.vn', doc_luc: '2026-11-06 12:15:00',
        ve_hom_nay: 7, chua_ve: 1, bi_chan: 1, cho_duyet: 2, quan_tri: 0 };
      if (m === 'vagabond.doi_soat_vendor.doc_hop_thu_ngay') return { so_thu: 2 };
      if (m === 'vagabond.doi_soat_vendor.cua_hoa_don') {
        return [{ vendor: 'GrabFood', ma_don: 'GF-101', trang_thai_khop: 'Đã nối', tien_hang: 260000, phi: 49359, thuc_nhan: 210641, nguon: 'DSN-1' }];
      }
      /* v647: bill thu ngân chọn thẻ/sàn đối chiếu ngược với báo cáo đối tác. */
      if (m === 'vagabond.doi_soat_vendor.bill_doi_tac') {
        if (canh.billLoi) throw new Error('Đối soát nhà cung cấp chỉ mở cho Kế toán và Giám đốc.');
        if (a.chi_dem) return { can_xu_ly: 3, dem: { 'Không có trên báo cáo': 1, 'Sai mã': 1, 'Lệch tiền': 1, 'Khớp': 9 } };
        var hb = [
          { name: 'HDB-26-0901', kieu: 'shinhan', ngay: '2026-11-09', tien: 450000, ma: ['A1B2C9'], diem: 'TCV',
            trang_thai: 'Sai mã', ghi_chu: 'Báo cáo Thẻ Shinhan POS có giao dịch cùng tiền nhưng mã A1B2C3, bill ghi A1B2C9.' },
          { name: 'HDB-26-0902', kieu: 'payoo', ngay: '2026-11-09', tien: 320000, ma: ['123456'], diem: 'TCV',
            trang_thai: 'Không có trên báo cáo', ghi_chu: 'Báo cáo Thẻ Payoo không có giao dịch nào của bill này.' },
          { name: 'HDB-26-0850', kieu: 'shinhan', ngay: '2026-11-08', tien: 210000, ma: ['ZZ0001'], diem: 'SALES',
            trang_thai: 'Lệch tiền', ghi_chu: 'Bill 210.000, báo cáo Thẻ Shinhan POS ghi 200.000.' }];
        if (a.trang_thai) hb = hb.filter(function (x) { return x.trang_thai === a.trang_thai; });
        if (a.diem) hb = hb.filter(function (x) { return x.diem === a.diem; });
        /* Codex #550: máy chủ giả có trang sau khi chưa lọc gì. */
        var con = canh.billNhieu && !a.trang ? 1 : 0;
        if (canh.billNhieu && a.trang) hb = [{ name: 'HDB-26-0001', kieu: 'payoo', ngay: '2026-10-28', tien: 1000, ma: ['M1'], diem: 'TCV',
          trang_thai: 'Không có trên báo cáo', ghi_chu: '' }];
        return { hang: hb, con: con, moi_trang: 200, cat: a.ky === 'tuy_chon' ? 1 : 0, dem: { 'Không có trên báo cáo': 1, 'Sai mã': 1, 'Lệch tiền': 1, 'Khớp': 9 }, can_xu_ly: 3,
          dem_diem: { TCV: 2, SALES: 1 }, dem_kieu: { shinhan: 2, payoo: 1 }, ten_diem: { TCV: 'Trần Cao Vân', SALES: 'Sales Online' },
          ten_kieu: { shinhan: 'Thẻ Shinhan POS', payoo: 'Thẻ Payoo' }, tu: '2026-10-27', den: '2026-11-09' };
      }
      throw new Error('API ngoài dự kiến ' + m);
    },
  };
}

function appMoi(canh) {
  canh = canh || {};
  var tl = domGia.taiLieuGia();
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  var mc = mayChu(canh);
  var tin = [], tep = { doc: 0 };
  var g = {
    console: console, JSON: JSON, Math: Math, Number: Number, String: String, Object: Object, Array: Array,
    Promise: Promise, Error: Error, RegExp: RegExp, parseFloat: parseFloat, parseInt: parseInt, isNaN: isNaN, Date: Date,
    document: tl,
    frappe: { session: { user: 'ketoan@vagabond.vn' } },
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace: function () {} },
    history: { pushState: function () {}, replaceState: function () {}, back: function () {} },
    requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f) { f(); return 1; }, clearTimeout: function () {},
    /* FileReader gia: doc xong la goi onload ngay, nhu trinh duyet sau khi doc tep. */
    FileReader: function () {
      var r = this;
      r.readAsDataURL = function (f) { tep.doc++; r.result = 'data:application/pdf;base64,JVBERi0='; Promise.resolve().then(function () { r.onload(); }); };
    },
  };
  g.window = g;
  vm.createContext(g);
  vm.runInContext([
    'var root = document.getElementById("vgb");',
    'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast(s) { __tin.push("toast:" + s); }',
    'var __ban = 0; function busy(b) { __ban += b ? 1 : -1; }',
    'function baoTin(s) { __tin.push("baoTin:" + s); return Promise.resolve(); }',
    'function dSkin() {}',
    'function money(x) { return String(x); }',
    'function dmy(x) { var p = String(x || "").split("-"); return p.length === 3 ? p[2] + "/" + p[1] + "/" + p[0] : ""; }',
    'function posChipNut(thuoc, nhan, bat) { return "<button class=\\"chip\\" data-bat=\\"" + (bat ? 1 : 0) + "\\" " + thuoc + ">" + nhan + "</button>"; }',
    'function kmHangChip(noiDung) { return "<div>" + noiDung + "</div>"; }',
    'function errMsg(e) { return String((e && e.message) || e); }',
    /* Hop xac nhan gia: ghi lai noi dung hoi va tra loi theo canh (dongY). */
    'var __hoi = []; function confirmSheet(t, m, ok, nguy) { __hoi.push(t + "|" + m); return Promise.resolve(__canh.dongY !== false); }',
    'function api(m, a) { return __mc.api(m, a); }',
    'var __xemDon = []; function scrDsView(si) { __xemDon.push(si); frame("Đơn " + si, "<div>don</div>"); }',
    'async function scrHome() { frame(APPNAME, "<div></div>"); }',
  ].join('\n'), Object.assign(g, { __tin: tin, __mc: mc, __canh: canh }));
  vm.runInContext(doc('01-khung-app.js'), g);
  require('./quyen_o_that.cjs')(g);
  vm.runInContext(doc('15-khuon-danh-sach.js'), g);
  vm.runInContext(doc('52-doi-soat-vendor.js'), g);
  /* Quyen that cua khung app (coQuyenKeToan doc S.roles), khong bia lai. */
  vm.runInContext('S.roles = ' + JSON.stringify(canh.keToan === false ? ['Thu ngân'] : ['Accounts User']) + ';', g);
  return {
    g: g, tl: tl, mc: mc, tin: tin, tep: tep,
    tim: function (chon) { return tl.body.querySelectorAll(chon); },
    mot: function (chon) { var r = tl.body.querySelectorAll(chon); if (r.length !== 1) throw new Error('mong dung 1 ' + chon + ', co ' + r.length); return r[0]; },
    bam: async function (el) { el.dispatchEvent(domGia.suKien('click', {}, el)); await nghi(); await nghi(); },
    chu: function () { return tl.body.outerHTML; },
  };
}

async function moTrungTam(canh) {
  var app = appMoi(canh);
  await app.g.reset(app.g.scrDsvn); await nghi(); await nghi();
  return app;
}

(async function () {
  await ca('Trung tâm: bốn ô việc cần làm, ba nhóm, danh sách đọc từ máy chủ, không tự đếm', async function () {
    var app = await moTrungTam();
    var ds = app.mc.cuoi('vagabond.doi_soat_vendor.ds');
    bang('lọc mặc định', [ds.a.nhom, ds.a.trang_thai, ds.a.ky], ['Tiền bán', '', '']);
    var c = app.chu();
    dung('ô cần xử lý', c.indexOf('Cần xử lý') >= 0);
    dung('sức khoẻ: 1/2 nguồn, 1 chưa có tệp', c.indexOf('1/2 nguồn đã từng nhận') >= 0 && c.indexOf('1 nguồn chưa có tệp nào') >= 0);
    bang('hai dòng nguồn', app.tim('[data-dsvnct]').length, 2);
    dung('tiền về trống hiện Chưa đối chiếu, không hiện ô rỗng', c.indexOf('Chưa đối chiếu') >= 0);
    dung('đếm nhóm Thẻ tín dụng lấy từ máy chủ', c.indexOf('Thẻ tín dụng 1') >= 0);
  });

  await ca('Bấm nhóm Thẻ tín dụng: hỏi lại máy chủ đúng nhóm, bỏ lọc nguồn cũ', async function () {
    var app = await moTrungTam();
    app.g.DSVN.vendor = 'Payoo';
    await app.bam(app.mot('[data-dsvnnhom="Thẻ tín dụng"]'));
    var ds = app.mc.cuoi('vagabond.doi_soat_vendor.ds');
    bang('nhóm và nguồn', [ds.a.nhom, ds.a.vendor], ['Thẻ tín dụng', '']);
  });

  await ca('Thanh công cụ dùng chung: chip ngày 7 ngày và chip nguồn gửi đúng khoá lên máy chủ', async function () {
    var app = await moTrungTam();
    await app.bam(app.mot('[data-dscc="ky|7_ngay"]'));
    bang('kỳ', app.mc.cuoi('vagabond.doi_soat_vendor.ds').a.ky, '7_ngay');
    await app.bam(app.mot('[data-dscc="ven|Payoo"]'));
    bang('nguồn', app.mc.cuoi('vagabond.doi_soat_vendor.ds').a.vendor, 'Payoo');
    await app.bam(app.mot('[data-dscc="tt|Cần xử lý"]'));
    bang('trạng thái', app.mc.cuoi('vagabond.doi_soat_vendor.ds').a.trang_thai, 'Cần xử lý');
  });

  await ca('Bấm ô Cần xử lý trong việc cần làm thì lọc đúng trạng thái', async function () {
    var app = await moTrungTam();
    await app.bam(app.mot('[data-dsvntt="Cần xử lý"]'));
    bang('trạng thái', app.mc.cuoi('vagabond.doi_soat_vendor.ds').a.trang_thai, 'Cần xử lý');
  });

  await ca('Codex #450: ô Chờ tiền về hiện số máy chủ gộp và bấm vào lọc đúng khoá gộp đó', async function () {
    var app = await moTrungTam();
    var o = app.mot('[data-dsvntt="Chờ tiền về"]');
    dung('số trên ô là số gộp của máy chủ (6), không tự cộng', o.outerHTML.indexOf('>6 <span') >= 0);
    await app.bam(o);
    bang('lọc khoá gộp', app.mc.cuoi('vagabond.doi_soat_vendor.ds').a.trang_thai, 'Chờ tiền về');
    await app.bam(app.mot('[data-dscc="tt|Cần chọn tiền về"]'));
    bang('chip Trùng số tiền lọc riêng', app.mc.cuoi('vagabond.doi_soat_vendor.ds').a.trang_thai, 'Cần chọn tiền về');
  });

  await ca('Không có quyền: máy chủ chặn thì hiện lời của máy chủ, không vẽ danh sách rỗng giả', async function () {
    var app = await moTrungTam({ dsLoi: true });
    dung('lời chặn', app.chu().indexOf('chỉ mở cho Kế toán và Giám đốc') >= 0);
    bang('không có nút tải', app.tim('#dsvnTai').length, 0);
  });

  /* v641: nút "Nhận lại từ email" (chỉ nhận ra đối tác bằng ô người gửi, giả
     được) thay bằng "Đọc hộp thư ngay" đọc hộp doisoat@ có kiểm chữ ký số. */
  await ca('v641 Đọc hộp thư ngay: gọi máy chủ đọc hộp thư rồi báo số thư mới', async function () {
    var app = await moTrungTam();
    bang('không còn nút email cũ', app.tim('#dsvnEmail').length, 0);
    await app.bam(app.mot('#dsvnDocThu'));
    bang('gọi đọc hộp thư', app.mc.dem('vagabond.doi_soat_vendor.doc_hop_thu_ngay'), 1);
    dung('báo', app.tin.some(function (t) { return t.indexOf('Đã đọc 2 thư mới') >= 0; }));
  });

  await ca('Tải file: chọn tệp, xem trước rồi mới nhận; dòng lỗi hiện kèm lý do; nhận một nguồn thì mở thẳng chi tiết', async function () {
    var app = await moTrungTam();
    await app.bam(app.mot('#dsvnTai'));
    bang('chưa xem trước thì chưa có nút Nhận', app.tim('#dsvnNhan').length, 0);
    var inp = app.mot('#dsvnFile');
    inp.files = [{ name: 'GrabFood-20260717.pdf' }];
    inp.onchange(); await nghi(); await nghi(); await nghi();
    bang('tải lên đúng tên', app.mc.cuoi('vagabond.doi_soat_vendor.tai_len').a.ten, 'GrabFood-20260717.pdf');
    bang('xem trước đúng tệp vừa tải', app.mc.cuoi('vagabond.doi_soat_vendor.xem_truoc').a.file_url, '/private/files/x.pdf');
    bang('chưa nhận gì khi mới xem trước', app.mc.dem('vagabond.doi_soat_vendor.nhan'), 0);
    var c = app.chu();
    dung('lý do dòng lỗi', c.indexOf('Dòng 9: Dòng đơn không đọc được') >= 0);
    dung('nói rõ chưa ghi sổ', c.indexOf('Chưa ghi sổ hoặc thanh toán') >= 0);
    var nb = app.mot('#dsvnNhan');
    dung('nhãn đếm dòng hợp lệ, nói gửi giám đốc duyệt', nb.outerHTML.indexOf('Nhận 4 dòng, gửi giám đốc duyệt') >= 0);
    /* v641: chưa ghi lý do tải tay thì không gửi lên máy chủ. */
    await app.bam(nb); await nghi();
    bang('thiếu lý do: chưa nhận', app.mc.dem('vagabond.doi_soat_vendor.nhan'), 0);
    dung('nhắc ghi lý do', app.tin.some(function (t) { return t.indexOf('Ghi lý do tải tay') >= 0; }));
    app.mot('#dsvnLyDo').value = 'GrabFood không gửi thư ngày 17/07';
    await app.bam(nb); await nghi();
    bang('nhận đúng tệp', app.mc.cuoi('vagabond.doi_soat_vendor.nhan').a.file_url, '/private/files/x.pdf');
    bang('gửi lý do', app.mc.cuoi('vagabond.doi_soat_vendor.nhan').a.ly_do, 'GrabFood không gửi thư ngày 17/07');
    bang('mở chi tiết nguồn vừa nhận', app.mc.cuoi('vagabond.doi_soat_vendor.chi_tiet').a.name, 'DSN-9');
    bang('busy cân bằng', app.g.__ban, 0);
  });

  await ca('Tệp đã nhận trước: không có nút Nhận, có nút mở nguồn cũ', async function () {
    var app = await moTrungTam({ daCo: true });
    await app.bam(app.mot('#dsvnTai'));
    var inp = app.mot('#dsvnFile');
    inp.files = [{ name: 'GrabFood-20260717.pdf' }];
    inp.onchange(); await nghi(); await nghi(); await nghi();
    bang('không nhận lần hai', app.tim('#dsvnNhan').length, 0);
    await app.bam(app.mot('[data-dsvnct="DSN-1"]'));
    bang('mở nguồn cũ', app.mc.cuoi('vagabond.doi_soat_vendor.chi_tiet').a.name, 'DSN-1');
  });

  await ca('Codex #544 vòng 2: tệp giám đốc đã từ chối: nói rõ không nhận lại, không có nút Nhận, không mời đọc lại', async function () {
    var app = await moTrungTam({ tuChoi: true });
    await app.bam(app.mot('#dsvnTai'));
    var inp = app.mot('#dsvnFile');
    inp.files = [{ name: 'GrabFood-20260717.pdf' }];
    inp.onchange(); await nghi(); await nghi(); await nghi();
    var c = app.chu();
    dung('chip từ chối', c.indexOf('Giám đốc từ chối') >= 0);
    dung('lời giải thích', c.indexOf('Tệp này đã bị giám đốc từ chối, không nhận lại được.') >= 0);
    dung('không mời đọc lại', c.indexOf('Bấm Nhận để đọc lại') < 0);
    bang('không có nút Nhận', app.tim('#dsvnNhan').length, 0);
  });

  await ca('Chi tiết: sáu bước (v641), loại dòng tiếng Việt không lộ mã, chip Chưa nối lọc ở máy chủ, bấm hoá đơn mở đơn', async function () {
    var app = await moTrungTam();
    await app.bam(app.tim('[data-dsvnct="DSN-1"]')[0]);
    var c = app.chu();
    dung('sáu bước', ['1 · Nhận thư', '2 · Xác thực', '3 · Đọc tệp', '4 · Khớp tiền', '5 · Nối chứng từ', '6 · Kế toán xác nhận']
      .every(function (x) { return c.indexOf(x) >= 0; }));
    dung('khớp tổng tệp', c.indexOf('Tổng in trên tệp 668915') >= 0);
    dung('nguồn cũ chưa xác thực có khối báo', c.indexOf('Tải tay trước khi có hộp thư, chưa xác thực') >= 0);
    dung('không lộ mã phi_ky', c.indexOf('phi_ky') < 0 && c.indexOf('Phí trong kỳ') >= 0);
    dung('nói không lập phiếu', c.indexOf('không lập phiếu') >= 0);
    await app.bam(app.mot('[data-dsvnloc="chua_noi"]'));
    bang('lọc máy chủ', app.mc.cuoi('vagabond.doi_soat_vendor.chi_tiet').a.loc, 'chua_noi');
    bang('chỉ còn một dòng', app.tim('[data-dsvnsi]').length, 0);
    await app.bam(app.mot('[data-dsvnloc=""]'));
    await app.bam(app.mot('[data-dsvnsi="HDB-1"]'));
    bang('mở đơn', app.g.__xemDon, ['HDB-1']);
  });

  await ca('Chi tiết: Đối chiếu lại gọi máy chủ đúng nguồn rồi vẽ lại', async function () {
    var app = await moTrungTam();
    await app.bam(app.tim('[data-dsvnct="DSN-2"]')[0]);
    var truoc = app.mc.dem('vagabond.doi_soat_vendor.chi_tiet');
    await app.bam(app.mot('#dsvnLai'));
    bang('đúng nguồn', app.mc.cuoi('vagabond.doi_soat_vendor.doi_chieu_lai').a.name, 'DSN-2');
    bang('vẽ lại', app.mc.dem('vagabond.doi_soat_vendor.chi_tiet'), truoc + 1);
  });

  await ca('Chi tiết đơn: kế toán thấy khối đối soát và nút sang nguồn; nhân viên khác không gọi máy chủ', async function () {
    var app = appMoi();
    app.g.frame('Đơn', app.g.dsvnKhoiHd());
    await app.g.dsvnNapKhoiHd('HDB-1'); await nghi();
    dung('khối', app.mot('#dsvnKhoiHd').outerHTML.indexOf('ĐỐI SOÁT TIỀN BÁN') >= 0);
    await app.bam(app.mot('[data-dsvnnguon="DSN-1"]'));
    bang('sang nguồn', app.mc.cuoi('vagabond.doi_soat_vendor.chi_tiet').a.name, 'DSN-1');
    var app2 = appMoi({ keToan: false });
    app2.g.frame('Đơn', app2.g.dsvnKhoiHd());
    await app2.g.dsvnNapKhoiHd('HDB-1'); await nghi();
    bang('không gọi', app2.mc.dem('vagabond.doi_soat_vendor.cua_hoa_don'), 0);
  });

  await ca('Codex #450: nguồn quá 100 dòng xem được trang sau; đổi bộ lọc về trang đầu', async function () {
    var app = await moTrungTam({ nhieu: true });
    await app.bam(app.tim('[data-dsvnct="DSN-1"]')[0]);
    bang('trang đầu không có nút trước', [app.tim('[data-dsvntrang="dong:-1"]').length, app.tim('[data-dsvntrang="dong:1"]').length], [0, 1]);
    await app.bam(app.mot('[data-dsvntrang="dong:1"]'));
    bang('hỏi máy chủ trang 2', app.mc.cuoi('vagabond.doi_soat_vendor.chi_tiet').a.trang, 1);
    await app.bam(app.mot('[data-dsvntrang="dong:1"]'));
    bang('trang 3', app.mc.cuoi('vagabond.doi_soat_vendor.chi_tiet').a.trang, 2);
    bang('trang cuối chỉ còn nút trước', [app.tim('[data-dsvntrang="dong:-1"]').length, app.tim('[data-dsvntrang="dong:1"]').length], [1, 0]);
    dung('nói đang xem dòng nào', app.chu().indexOf('Dòng 201 đến 300') >= 0);
    await app.bam(app.mot('[data-dsvntrang="dong:-1"]'));
    bang('lùi về trang 2', app.mc.cuoi('vagabond.doi_soat_vendor.chi_tiet').a.trang, 1);
    await app.bam(app.mot('[data-dsvnloc="chua_noi"]'));
    bang('đổi lọc thì về trang đầu', app.mc.cuoi('vagabond.doi_soat_vendor.chi_tiet').a.trang, 0);
  });

  await ca('Codex #450: danh sách quá 50 nguồn có trang sau; đổi nhóm về trang đầu', async function () {
    var app = await moTrungTam({ nhieuNguon: true });
    bang('trang đầu', app.mc.cuoi('vagabond.doi_soat_vendor.ds').a.trang, 0);
    await app.bam(app.mot('[data-dsvntrang="nguon:1"]'));
    bang('hỏi máy chủ trang 2', app.mc.cuoi('vagabond.doi_soat_vendor.ds').a.trang, 1);
    await app.bam(app.tim('[data-dsvnnhom="Thẻ tín dụng"]')[0]);
    bang('đổi nhóm về trang đầu', app.mc.cuoi('vagabond.doi_soat_vendor.ds').a.trang, 0);
  });

  await ca('Codex #450: dòng Nối theo tiền có nút xác nhận; bấm thì gửi đúng dòng và vẽ lại thành Đã nối', async function () {
    var app = await moTrungTam({ theoTien: true });
    await app.bam(app.tim('[data-dsvnct="DSN-1"]')[0]);
    bang('chỉ dòng nối theo tiền có nút', app.tim('[data-dsvnxn]').length, 1);
    var truoc = app.mc.dem('vagabond.doi_soat_vendor.chi_tiet');
    await app.bam(app.mot('[data-dsvnxn="d"]'));
    bang('gửi đúng dòng', app.mc.cuoi('vagabond.doi_soat_vendor.xac_nhan_noi').a.name, 'd');
    bang('vẽ lại từ máy chủ', app.mc.dem('vagabond.doi_soat_vendor.chi_tiet'), truoc + 1);
    bang('hết nút sau khi xác nhận', app.tim('[data-dsvnxn]').length, 0);
  });

  await ca('Codex #450: thẻ tóm tắt hiện tổng thực nhận; đang lọc thì có thanh Tổng theo bộ lọc', async function () {
    var app = await moTrungTam();
    var c = app.chu();
    dung('tổng thực nhận', c.indexOf('Tổng thực nhận') >= 0 && c.indexOf('1023532 đ') >= 0);
    dung('chưa lọc thì không có thanh lọc', c.indexOf('Tổng theo bộ lọc') < 0);
    await app.bam(app.mot('[data-dsvntt="Cần xử lý"]'));
    c = app.chu();
    dung('đang lọc: thanh Tổng theo bộ lọc lấy số máy chủ', c.indexOf('Tổng theo bộ lọc') >= 0 && c.indexOf('668915 đ') >= 0);
  });

  await ca('Codex #450 vòng 14: bản sửa của vendor hiện hai bản để so; bấm Dùng bản sửa gửi đúng nguồn và khoá rồi vẽ lại', async function () {
    var app = await moTrungTam({ banSua: true });
    await app.bam(app.tim('[data-dsvnct="DSN-1"]')[0]);
    var c = app.chu();
    dung('có khối bản sửa', c.indexOf('1 bản sửa của vendor chờ chọn') >= 0);
    dung('thấy bản đang tính và bản sửa', c.indexOf('Đang tính: GrabFood thẻ/ví') >= 0 && c.indexOf('Bản sửa: GrabFood tiền mặt') >= 0);
    dung('không lộ khoá máy ra chữ', c.replace(/data-dsvnbs="[^"]*"/g, '').indexOf('K-GF-101') < 0);
    var truoc = app.mc.dem('vagabond.doi_soat_vendor.chi_tiet');
    await app.bam(app.mot('[data-dsvnbs]'));
    var hoi = app.g.__hoi[app.g.__hoi.length - 1] || '';
    dung('hỏi lại, cho thấy cả hai bản', hoi.indexOf('Đang tính: GrabFood thẻ/ví · 210641 đ') >= 0 && hoi.indexOf('Bản sửa: GrabFood tiền mặt · 210641 đ') >= 0);
    bang('gửi đúng nguồn, khoá và dấu bản đang tính đã cho xem', app.mc.cuoi('vagabond.doi_soat_vendor.dung_ban_sua').a,
      { name: 'DSN-1', khoa: 'K-GF-101', dau_cu: 'dau-A' });
    bang('vẽ lại từ máy chủ', app.mc.dem('vagabond.doi_soat_vendor.chi_tiet'), truoc + 1);
    bang('hết khối bản sửa', app.tim('[data-dsvnbs]').length, 0);
  });

  await ca('Codex #450 vòng 15: bấm Dùng bản sửa rồi Huỷ thì không gửi gì', async function () {
    var app = await moTrungTam({ banSua: true, dongY: false });
    await app.bam(app.tim('[data-dsvnct="DSN-1"]')[0]);
    await app.bam(app.mot('[data-dsvnbs]'));
    bang('có hỏi', app.g.__hoi.length, 1);
    bang('không gọi máy chủ', app.mc.dem('vagabond.doi_soat_vendor.dung_ban_sua'), 0);
    bang('khối bản sửa còn nguyên', app.tim('[data-dsvnbs]').length, 1);
  });

  async function chonTep(app) {
    var inp = app.mot('#dsvnFile');
    inp.files = [{ name: 'GrabFood-20260717.pdf' }];
    inp.onchange(); await nghi(); await nghi(); await nghi();
  }

  await ca('Codex #450 vòng 16: hai pháp nhân thì phải chọn trước; xem trước và nhận gửi đúng pháp nhân đã chọn', async function () {
    var app = await moTrungTam({ ctNhan: ['Vagabond', 'Vagabond Bakery'] });
    await app.bam(app.mot('#dsvnTai'));
    function bat() { return app.tim('[data-dsvnphap]').filter(function (x) { return / on/.test(x.className || ''); }).map(function (x) { return x.getAttribute('data-dsvnphap'); }); }
    bang('hai chip pháp nhân, chưa chip nào bật', [app.tim('[data-dsvnphap]').length, bat()], [2, []]);
    var mo = 0;
    app.mot('#dsvnFile').click = function () { mo++; };
    await app.bam(app.mot('#dsvnChon'));
    bang('chưa chọn pháp nhân: không mở hộp chọn file', mo, 0);
    dung('nhắc chọn pháp nhân', app.tin.some(function (t) { return t.indexOf('Chọn pháp nhân nhận tệp trước') >= 0; }));
    await app.bam(app.mot('[data-dsvnphap="Vagabond Bakery"]'));
    bang('chip đã bật', bat(), ['Vagabond Bakery']);
    app.mot('#dsvnFile').click = function () { mo++; };
    await app.bam(app.mot('#dsvnChon'));
    bang('đã chọn thì mở hộp chọn file', mo, 1);
    await chonTep(app);
    bang('xem trước theo pháp nhân đã chọn', app.mc.cuoi('vagabond.doi_soat_vendor.xem_truoc').a.cong_ty, 'Vagabond Bakery');
    /* Đổi ý sau khi đã xem trước: xem trước lại theo pháp nhân mới. */
    await app.bam(app.mot('[data-dsvnphap="Vagabond"]')); await nghi();
    bang('xem trước lại', [app.mc.dem('vagabond.doi_soat_vendor.xem_truoc'), app.mc.cuoi('vagabond.doi_soat_vendor.xem_truoc').a.cong_ty],
      [2, 'Vagabond']);
    app.mot('#dsvnLyDo').value = 'Đối tác không gửi thư';
    await app.bam(app.mot('#dsvnNhan')); await nghi();
    bang('nhận đúng pháp nhân đã xem trước', app.mc.cuoi('vagabond.doi_soat_vendor.nhan').a,
      { file_url: '/private/files/x.pdf', cong_ty: 'Vagabond', ly_do: 'Đối tác không gửi thư' });
    bang('không tải lại tệp', app.mc.dem('vagabond.doi_soat_vendor.tai_len'), 1);
    bang('busy cân bằng', app.g.__ban, 0);
  });

  await ca('Codex #450 vòng 17: chip pháp nhân mang nhãn ngắn, tên đầy đủ trong title và dưới hàng chip, gửi lên tên đầy đủ', async function () {
    var DAI = 'CÔNG TY TNHH PATISSERIE VAGABOND', DAI2 = 'CÔNG TY TNHH VAGABOND BAKERY';
    var ten = {}; ten[DAI] = 'TPV'; ten[DAI2] = 'VAGABOND BAKERY';
    var app = await moTrungTam({ ctNhan: [DAI, DAI2], ctTen: ten });
    await app.bam(app.mot('#dsvnTai'));
    var chip = app.tim('[data-dsvnphap]');
    bang('nhãn ngắn trên chip', chip.map(function (x) { return x.textContent; }), ['TPV', 'VAGABOND BAKERY']);
    bang('tên đầy đủ trong title', chip.map(function (x) { return x.getAttribute('title'); }), [DAI, DAI2]);
    dung('hàng chip chừa lề hai bên', app.chu().indexOf('class="chips" style="padding:0 2px"') >= 0);
    await app.bam(app.mot('[data-dsvnphap="' + DAI + '"]'));
    dung('đã chọn thì hiện tên đầy đủ', app.chu().indexOf('>' + DAI + '</div>') >= 0);
    await chonTep(app);
    bang('gửi lên tên đầy đủ', app.mc.cuoi('vagabond.doi_soat_vendor.xem_truoc').a.cong_ty, DAI);
  });

  await ca('Codex #450 vòng 16: một pháp nhân thì không bắt chọn, ghi rõ tên và gửi đúng pháp nhân đó', async function () {
    var app = await moTrungTam({ ctNhan: ['Vagabond Bakery'] });
    await app.bam(app.mot('#dsvnTai'));
    bang('không có chip', app.tim('[data-dsvnphap]').length, 0);
    dung('ghi rõ nhận vào đâu', app.chu().indexOf('Nhận vào pháp nhân <b>Vagabond Bakery</b>') >= 0);
    await chonTep(app);
    bang('xem trước', app.mc.cuoi('vagabond.doi_soat_vendor.xem_truoc').a.cong_ty, 'Vagabond Bakery');
    app.mot('#dsvnLyDo').value = 'Đối tác không gửi thư';
    await app.bam(app.mot('#dsvnNhan')); await nghi();
    bang('nhận', app.mc.cuoi('vagabond.doi_soat_vendor.nhan').a.cong_ty, 'Vagabond Bakery');
  });

  await ca('Codex #450 vòng 16: tệp đã nhận vào pháp nhân khác thì không có nút Nhận, không có nút mở nguồn', async function () {
    var app = await moTrungTam({ khacPhap: true });
    await app.bam(app.mot('#dsvnTai'));
    await chonTep(app);
    bang('không nút Nhận, không nút mở', [app.tim('#dsvnNhan').length, app.tim('[data-dsvnct]').length], [0, 0]);
    dung('nói rõ lý do', app.chu().indexOf('đã nhận vào một pháp nhân khác') >= 0);
  });

  await ca('v647 ô Bill chưa khớp đối tác: số do máy chủ đếm; bấm mở danh sách theo ngày, chip lọc ở máy chủ, bấm bill mở đúng bill', async function () {
    var app = await moTrungTam();
    bang('số trên ô', app.mot('#dsvnBillSo').textContent, '3');
    dung('hỏi chỉ đếm', !!app.mc.cuoi('vagabond.doi_soat_vendor.bill_doi_tac').a.chi_dem);
    await app.bam(app.mot('[data-dsvnbill]'));
    var c = app.chu();
    dung('đủ ba bill', ['HDB-26-0901', 'HDB-26-0902', 'HDB-26-0850'].every(function (x) { return c.indexOf(x) >= 0; }));
    dung('nhóm theo ngày, mới trước', c.indexOf('09/11/2026') >= 0 && c.indexOf('09/11/2026') < c.indexOf('08/11/2026'));
    dung('tên điểm và đối tác tiếng Việt, không lộ mã', c.indexOf('Trần Cao Vân · Thẻ Shinhan POS') >= 0 && c.indexOf('· shinhan') < 0);
    dung('có lời giải thích chip đang chọn', c.indexOf('Ba loại dưới đây gộp lại') >= 0);
    await app.bam(app.mot('[data-dsvnbchip="tt|Sai mã"]'));
    bang('gửi đúng trạng thái', app.mc.cuoi('vagabond.doi_soat_vendor.bill_doi_tac').a.trang_thai, 'Sai mã');
    dung('giải thích Sai mã', app.chu().indexOf('sửa mã chuẩn chi trên bill') >= 0);
    bang('chỉ còn bill sai mã', app.tim('[data-dsvnbill-si]').length, 1);
    await app.bam(app.mot('[data-dsvnbchip="tt|"]'));
    await app.bam(app.mot('[data-dsvnbchip="diem|SALES"]'));
    bang('gửi đúng điểm', app.mc.cuoi('vagabond.doi_soat_vendor.bill_doi_tac').a.diem, 'SALES');
    await app.bam(app.mot('[data-dsvnbill-si="HDB-26-0850"]'));
    bang('mở đúng bill', app.g.__xemDon.slice(-1), ['HDB-26-0850']);
  });

  await ca('Codex #550: màn bill có chip ngày, ô tìm và trang sau, đều gửi xuống máy chủ; đổi bộ lọc về trang đầu', async function () {
    var app = await moTrungTam({ billNhieu: true });
    await app.bam(app.mot('[data-dsvnbill]'));
    dung('nói rõ Mọi ngày là 14 ngày', app.chu().indexOf('Mọi ngày là 14 ngày gần nhất') >= 0);
    await app.bam(app.mot('[data-dsvntrang="bill:1"]'));
    bang('trang sau gửi trang 1', app.mc.cuoi('vagabond.doi_soat_vendor.bill_doi_tac').a.trang, 1);
    dung('mở được bill ở trang sau', app.tim('[data-dsvnbill-si="HDB-26-0001"]').length === 1);
    await app.bam(app.mot('[data-dscc="ky|thang_truoc"]'));
    var a = app.mc.cuoi('vagabond.doi_soat_vendor.bill_doi_tac').a;
    bang('chip Tháng trước, về trang đầu', [a.ky, a.trang], ['thang_truoc', 0]);
    var o = app.mot('#dsvnbDsTim'); o.value = 'A1B2C9';
    o.dispatchEvent(require('./dom_gia.js').suKien('change', {}, o)); await nghi(); await nghi();
    bang('ô tìm gửi đúng chữ', app.mc.cuoi('vagabond.doi_soat_vendor.bill_doi_tac').a.tim, 'A1B2C9');
    await app.bam(app.mot('[data-dscc="ky|tuy_chon"]'));
    dung('khoảng dài quá thì nói rõ', app.chu().indexOf('chỉ xét 92 ngày cuối') >= 0);
  });

  await ca('v647 ô Bill chưa khớp: máy chủ lỗi thì ô hiện dấu hỏi, trung tâm vẫn mở; màn danh sách hiện lời máy chủ', async function () {
    var app = await moTrungTam({ billLoi: true });
    bang('ô hiện ?', app.mot('#dsvnBillSo').textContent, '?');
    dung('trung tâm vẫn có danh sách nguồn', app.tim('[data-dsvnct]').length === 2);
    await app.bam(app.mot('[data-dsvnbill]'));
    dung('lời máy chủ', app.chu().indexOf('chỉ mở cho Kế toán và Giám đốc') >= 0);
  });

  console.log('Doi soat vendor 579: ' + ket.dat + ' dat, ' + ket.hong + ' hong');
  if (ket.hong) { console.log('  HONG  ' + ket.loi.join('\n  HONG  ')); process.exit(1); }
})().catch(function (e) { console.error(e); process.exit(1); });
