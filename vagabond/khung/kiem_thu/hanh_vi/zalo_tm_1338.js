/* Ca kiểm HÀNH VI v1338: khối Tin Zalo nhà cung cấp trên màn Đơn mua hàng (phần v1338 trong 16-mua-hang.js).
 * Nạp THẬT phần đó cùng hopKhung thật vào DOM giả, máy chủ giả trả đúng hình dạng của zalo_tm. Tên, tin, số là dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/zalo_tm_1338.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  for (var j = src.indexOf('{', dau), sau = 0; j < src.length; j++) {
    if (src[j] === '{') sau++; else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1);
  }
}
var NEN = doc('00-nen.js'), MUA = doc('16-mua-hang.js');
var HAM = [layHam(NEN, 'h'), layHam(NEN, 'addDays'), layHam(doc('07-hop-thoai.js'), 'hopKhung'), layHam(doc('15-khuon-danh-sach.js'), 'ngayNgan'), layHam(doc('15-khuon-danh-sach.js'), 'locTri'), layHam(doc('15-khuon-danh-sach.js'), 'locQua')].join('\n');
var dau = MUA.indexOf('/* ---------------- Tin Zalo nhà cung cấp (v1338)'), MAN = MUA.slice(dau, MUA.indexOf('/* ---------------- Đặt trên sàn', dau));
function viec(i, them) { return Object.assign({ ma: 'V' + i, loai: 'khac', tt: 'Mới', luc: '2027-01-04 09:00', nhac: '', den_hen: 0, ten: 'Nhà Giả ' + i, moi: 0, tom_tat: 'Tóm ' + i, gui: '' }, them || {}); }
function man(ds, them) { return Object.assign({ bat: 1, trang: 'pzl_8', co_ma: 1, tt: { luc: '2027-01-04 09:30', ok: 1 }, so_chat: 3, ds: ds }, them || {}); }
function dungMoi(tra) {
  var tai = dg.taiLieuGia(), khoi = new dg.ElementGia('div'), goi = [], toast = [], g;
  khoi.id = 'ztmKhoi'; khoi.setAttribute('id', 'ztmKhoi'); khoi.parentNode = tai.body; tai.body.children.push(khoi);
  g = { document: tai, console: console, encodeURIComponent: encodeURIComponent, vgbManNay: function () { return function () { return true; }; }, ccChip: function (c) { return '<span class="chip">' + c + '</span>'; }, today: function () { return '2027-01-04'; },
    money: function (x) { return Math.round(x).toString().replace(/\B(?=(\d{3})+$)/g, '.'); }, kmHangChip: function (x) { return '<div>' + x + '</div>'; }, posChipNut: function (a, c) { return '<button ' + a + '>' + c + '</button>'; }, locGon: function (x) { return x[0].html; },
    errMsg: function (e) { return e.message; }, toast: function (m) { toast.push(m); }, busy: function () {}, confirmSheet: function () { return Promise.resolve(g.dongY !== false); }, hoiNgay: function () { return Promise.resolve(g.ngay); }, hoiChon: function () { return Promise.resolve(g.buoc); },
    gmChonNcc: function () { return Promise.resolve(g.ncc); }, hsCopy: function (c) { g.chep = c; }, sheet: function (a, b, c, d) { g.chonDs = b; d(b[g.chonI || 0]); }, slDoc: function (v) { return Number(v); }, vgbKhop: function (k, q) { return k.join(' ').toLowerCase().indexOf(String(q || '').toLowerCase()) >= 0; },
    api: function (d, ts) { var t = d.replace('vagabond.zalo_tm.', ''); goi.push([t, ts]); var r = typeof tra[t] === 'function' ? tra[t](ts) : tra[t]; return r instanceof Error ? Promise.reject(r) : new Promise(function (x) { setImmediate(function () { x(r == null ? r : JSON.parse(JSON.stringify(r))); }); }); } };
  g.window = g;
  vm.runInNewContext(HAM + '\n' + MAN, g, { filename: '16-mua-hang.js (v1338)' });
  return { g: g, tai: tai, khoi: khoi, goi: goi, toast: toast };
}
var dat = 0, hong = 0;
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function dung(mo, dk) { if (!dk) throw new Error(mo); }
async function ca(ten, ham) { try { await ham(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.stack); } }
function cho() { return new Promise(function (r) { setTimeout(r, 15); }); }
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function q(m, c) { return m.tai.body.querySelectorAll(c); }
async function bam(m, c, i) { var el = q(m, c)[i || 0]; if (!el) throw new Error('khong co nut ' + c); el.dispatchEvent(dg.suKien('click', {}, el)); await cho(); }
var DON = { ma: 'V1', loai: 'giao', tt: 'Mới', luc: '2027-01-04 09:00', ncc: 'N1', ten: 'Nhà Giả 1', ten_chat: 'Nhóm Giả', tin: [{ ra: 0, ai: 'A', chu: 'mai giao' }], ngay: '', gui: '',
  don: [{ ma: 'PO-1', hen: '2027-01-02', tien: 5, nhan: 0 }, { ma: 'PO-2', hen: '', tien: 6, nhan: 0 }], chon: '', cau: 'Câu đầu', mau: ['Hỏi ngày của đơn @don.', 'Ghi nhận đơn @don giao ngày @ngay.'] };
(async function () {
  await ca('người không dùng phần này: khối trống hoàn toàn', async function () {
    var m = dungMoi({ cho_man: null }); await m.g.ztmTai(); bang('trống', chu(m.khoi), '');
  });
  await ca('chưa khai, giám đốc, đang tắt, chưa chọn chat, đọc hỏng, mất mạng: mỗi trạng thái một câu và đúng nút', async function () {
    for (var x of [[{ khai: 1 }, 'Nối Zalo', 'cai'], [{ gd: 1, trang: '', tt: {} }, 'Chưa nối', 'cai'], [{ gd: 1, bat: 1, trang: 'p', tt: { luc: 'x', ok: 1 } }, 'Đang chạy', 'cai'], [man([], { bat: 0 }), 'Đang tắt', 'cai'], [man([], { so_chat: 0 }), 'Chọn nhóm', 'chat'],
      [man([], { tt: { luc: 'x', ok: 0, chu: 'Mã hết hạn' } }), 'Mã hết hạn', 'gui'], [new Error('Mất mạng'), 'Mất mạng', 'tai']]) {
      var m = dungMoi({ cho_man: x[0] }); await m.g.ztmTai(); dung(x[1], chu(m.khoi).indexOf(x[1]) >= 0 && q(m, '[data-ztm="' + x[2] + '"]').length === 1);
    }
  });
  await ca('danh sách: chữ trong tin không chạy thành mã; quá 4 việc thì có Xem thêm; lọc theo loại', async function () {
    var m = dungMoi({ cho_man: man([viec(1, { tom_tat: '<img src=x>' }), viec(2, { loai: 'gia' }), viec(3), viec(4), viec(5)]) }); await m.g.ztmTai();
    bang('bốn dòng, không có ảnh', [q(m, '[data-ztmx]').length, q(m, 'img').length], [4, 0]);
    m.g.ztmBam(q(m, '[data-ztm="het"]')[0]); bang('đủ', q(m, '[data-ztmx]').length, 5);
    m.g.ztmBam(q(m, '[data-ztmloc="gia"]')[0]); bang('lọc', q(m, '[data-ztmx]').map(function (x) { return x.getAttribute('data-ztmx'); }), ['V2']);
    var nhieu = q(m, '[data-ztmloc="gia"]')[0]; nhieu.setAttribute('data-ztmloc', '!gia'); m.g.ztmBam(nhieu);
    bang('loại trừ báo giá', q(m, '[data-ztmx]').map(function (x) { return x.getAttribute('data-ztmx'); }).indexOf('V2'), -1);
  });
  await ca('giao hàng: chưa chọn đơn, chưa chọn ngày thì nhắc, không gọi; đổi đơn đổi ngày thì câu trả lời đổi theo; ghi đúng đơn, đúng ngày', async function () {
    var m = dungMoi({ xem: DON, lam: { bao: 'Đã ghi', man: man([]) }, cho_man: man([]) }); m.g.ztmXem('V1'); await cho();
    await bam(m, '[data-ztmlam="hen"]'); bang('chưa gọi', m.goi.length, 1);
    await bam(m, '[data-ztmdon="PO-2"]'); dung('đơn vào câu', m.g.document.body.querySelectorAll('#ztmCau')[0].innerHTML !== undefined);
    await bam(m, '[data-ztmchep]'); bang('câu theo đơn', m.g.chep, 'Hỏi ngày của đơn PO-2.');
    await bam(m, '[data-ztmlam="hen"]'); bang('thiếu ngày', m.goi.length, 1);
    m.g.ngay = '2027-01-06'; await bam(m, '[data-ztmngay]'); await bam(m, '[data-ztmchep]'); bang('câu theo ngày', m.g.chep, 'Ghi nhận đơn PO-2 giao ngày 06/01.');
    await bam(m, '[data-ztmlam="hen"]'); bang('ghi', m.goi[1], ['lam', { ma: 'V1', viec: 'hen', don: 'PO-2', ngay: '2027-01-06' }]); bang('đóng', q(m, '.shb').length, 0);
  });
  await ca('thanh toán: gửi kèm uỷ nhiệm chi của đúng hoá đơn đang chọn; tờ chưa trả thì không kèm; gửi xong Chưa rõ thì mất nút Gửi', async function () {
    var hd = [{ ma: 'H1', so: '1', ngay: '2026-12-01', tong: 5, con: 0, te: 'VND', tra: [{ ngay: '2026-12-29', tien: 5 }], unc: 1, cau: 'Câu H1' }, { ma: 'H2', so: '2', ngay: '2026-12-02', tong: 7, con: 7, te: 'VND', tra: [], unc: 0, cau: 'Câu H2' }], ra = { tt: 'Mới', bao: 'Bị từ chối' };
    var m = dungMoi({ xem: Object.assign({}, DON, { loai: 'tien', don: undefined, mau: undefined, hd: hd, chon: 'H1', cau: 'Câu H1' }), gui: function () { return ra; }, cho_man: man([]) }); m.g.ztmXem('V1'); await cho();
    await bam(m, '[data-ztmgui]'); bang('kèm', m.goi[1], ['gui', { ma: 'V1', chu: 'Câu H1', hd: 'H1' }]); bang('còn nút', q(m, '[data-ztmgui]').length, 1);
    ra = { tt: 'Chưa rõ', bao: 'Mất phản hồi' }; await bam(m, '[data-ztmhd="H2"]'); await bam(m, '[data-ztmgui]');
    bang('không kèm', m.goi.filter(function (x) { return x[0] === 'gui'; })[1], ['gui', { ma: 'V1', chu: 'Câu H2', hd: '' }]); bang('hết nút gửi', q(m, '[data-ztmgui]').length, 0);
  });
  await ca('gửi chứng từ: chọn sẵn hết trừ tờ Chưa rõ; bỏ tích thì không gửi; gửi lần lượt; tờ hỏng ở lại kèm lý do', async function () {
    var to = function (i, g) { return { k: 'K' + i, kieu: 'don', ten: 'N' + i, ten_chat: 'C' + i, nhom: 1, chu: 'Đơn ' + i, tien: 5, gui: g || '' }; };
    var m = dungMoi({ ds_gui: { ds: [to(1), to(2), to(3), to(4, 'Chưa rõ')] }, gui_tep: function (ts) { return ts.k === 'K3' ? new Error('Pancake từ chối') : { tt: 'Đã gửi', bao: '' }; } }); m.g.ztmDsGui(); await cho();
    dung('ba tờ', chu(q(m, '[data-zggui]')[0]).indexOf('Gửi 3 chứng từ') >= 0); bang('chưa gửi gì', m.goi.length, 1);
    await bam(m, '[data-zgbo]'); await bam(m, '[data-zggui]'); bang('bỏ hết thì không gửi', m.goi.length, 1); await bam(m, '[data-zghet]');
    var o = q(m, '[data-zgk="K2"]')[0]; o.checked = false; await bam(m, '[data-zgk="K2"]');
    await bam(m, '[data-zggui]'); await cho(); await cho();
    bang('đúng tờ, mỗi tờ một lần', m.goi.slice(1).map(function (x) { return x[1].k; }), ['K1', 'K3']);
    var c = chu(q(m, '.shb')[0]); dung('tờ hỏng ở lại', c.indexOf('Pancake từ chối') >= 0 && c.indexOf('Đơn 1') < 0 && c.indexOf('Đơn 2') >= 0);
  });
  await ca('chọn chat: gửi đúng chat đang tích kèm nhà cung cấp; Chọn tất cả chỉ áp cho dòng tìm thấy', async function () {
    var m = dungMoi({ khung: { du: 1, ncc: [{ k: 'N1', ten: 'Nhà Một' }], ds: [{ k: 'a', ten: 'Bơ giả', nhom: 1, chon: 1, ncc: 'N1' }, { k: 'b', ten: 'Gia đình giả', nhom: 1, chon: 0, ncc: '' }, { k: 'c', ten: 'Bơ hai', nhom: 0, chon: 0, ncc: '' }] }, luu_chat: man([]) });
    m.g.ztmChat(); await cho(); q(m, '#zkTim')[0].value = 'bơ'; await bam(m, '[data-zkhet]'); await bam(m, '[data-zkluu]');
    bang('lưu', JSON.parse(m.goi[1][1].ds), [{ k: 'a', ncc: 'N1' }, { k: 'c', ncc: '' }]);
  });
  await ca('cài đặt: giám đốc đổi tài khoản phải xác nhận; thôi thì không gọi', async function () {
    var z = { gd: 1, bat: 1, trang: 'pzl_8', co_ma: 1, chu: 'a', nguoi: [{ k: 'b', ten: 'Người B' }], tt: {} }, m = dungMoi({ cho_man: z, luu: z, thu: { so: 2, du: 0 } }); await m.g.ztmTai();
    m.g.ztmCai(); await bam(m, '[data-zcai]'); m.g.dongY = false; await bam(m, '[data-zcluu="1"]'); bang('chưa gọi', m.goi.length, 1);
    m.g.dongY = true; await bam(m, '[data-zcluu="1"]'); bang('lưu', [m.goi[1][0], m.goi[1][1].chu], ['luu', 'b']);
  });
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
