/* Ca kiểm HÀNH VI v964: màn Mẫu tin Zalo. Nạp THẬT 58-crm.js vào DOM giả (cùng khuôn zalo_kb_621.js),
 * máy chủ giả trả đúng hình dạng vagabond/mau_zalo.py. Luật Zalo, chống gửi trùng chạy ở thu_mau_zalo_964.py.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/mau_zalo_964.js
 */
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
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
var NEN = doc('00-nen.js'), KHUON = doc('15-khuon-danh-sach.js');
var HAM = ['h', 'money', 'today', 'vgbChuan', 'vgbKhop', 'anhMon', 'sheet'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(doc('09-tinh-tien-quay.js'), 'posChipNut')], ['dsccHang', 'dsCongCu', 'dsCongCuNoi'].map(function (t) { return layHam(KHUON, t); }),
    [KHUON.match(/var DS_KY = [\s\S]*?\]\];/)[0], 'var VGB_SO_VE = 0;', layHam(doc('01-khung-app.js'), 'vgbManNay'), layHam(doc('13-khuyen-mai.js'), 'kmHangChip'), layHam(doc('03-kho-chung-tu.js'), 'errMsg')]).join('\n');
var MAN = doc('58-crm.js'), P = 'vagabond.mau_zalo.';
var DM = { loai_tin: [{ k: '1', ten: 'Giao dịch', phu: 'a' }, { k: '2', ten: 'Chăm sóc', phu: 'b' }], nut: [{ k: '1', ten: 'Mở web tiệm', phu: 'c' }, { k: '2', ten: 'Gọi điện', phu: 'd' }],
  kieu: [{ k: '1', ten: 'Tên khách hàng', dai: 30, vd: 'Nguyễn Văn A' }, { k: '4', ten: 'Mã số', dai: 30, vd: 'DW-1' }], o_san: [{ ten: 'ten_khach', nhan: 'Tên khách', kieu: '1', vd: 'Nguyễn Văn A' }] };
function mau() { return { ten_mau: 'Báo bánh sẵn sàng', loai_tin: '1', tieu_de: 'Bánh sẵn sàng', doan: ['Chào bạn, '], bang: [], doan_cuoi: '', nut: [{ loai: '1', chu: 'Xem đơn', den: 'https://vi-du.vn' }], ghi_chu: '', o: [] }; }
function ban(t) { return Object.assign({ name: 'MTZ-1', trang_thai: 'Nháp', ma_mau: '', ket_qua: '', modified: 'm1', mau: mau(), loi: [] }, t); }
function xem(t) { return Object.assign({ ma: '11', ten: 'Cảm ơn', tt: 'ENABLE', trang_thai: 'Đã duyệt', ly_do: '', gia: '400', loai: 'Giao dịch', xem_truoc: '', tham_so: [{ name: 'ten_khach', maxLength: 30, vd: 'Khách mẫu' }], dung: [], ban: '', sua: 1, sdt: '0900000000' }, t); }
function ds(t) {
  return Object.assign({ ds: [{ ma: '11', ban: '', ten: 'Cảm ơn <b>x</b>', tt: 'ENABLE', trang_thai: 'Đã duyệt', ngay: '2026-12-14', dung: ['Tin cảm ơn'] }, { ma: '', ban: 'MTZ-1', ten: 'Bản nháp', tt: 'NHAP', trang_thai: 'Nháp', ngay: '2026-12-22', dung: [] }],
    dem_tt: { tat_ca: 2, ENABLE: 1, NHAP: 1 }, dem_dung: { tat_ca: 2, dang: 1, chua: 1 }, tong: 2, du: 1, loi: '', trang_thai: [{ k: 'ENABLE', ten: 'Đã duyệt' }, { k: 'REJECT', ten: 'Bị từ chối' }, { k: 'NHAP', ten: 'Nháp' }], sua: 1 }, t);
}
function dungMoi(tra, vai) {
  var tai = dg.taiLieuGia(), khung = new dg.ElementGia('div'), goi = [], bao = [];
  khung.parentNode = tai.body; tai.body.children.push(khung);
  tra = Object.assign({ ds: ds(), xem: xem(), mo_ban: function (t) { return { danh_muc: DM, ban: t.name ? ban() : null }; } }, tra);
  var g = { document: tai, console: console, setTimeout: setTimeout, S: { roles: vai || ['Sales Manager'], stack: [] }, navigator: {}, goi: goi, bao: bao, dongY: true,
    hasRole: function (r) { return g.S.roles.indexOf(r) >= 0; },
    frame: function (t, html, o) { khung.innerHTML = html + ((o && o.footer) || ''); khung.onclick = khung.oninput = null; g.t = t; return khung; },
    go: function (fn, thay) { if (thay) g.S.stack[g.S.stack.length - 1] = fn; else g.S.stack.push(fn); g.VGB_SO_VE++; return fn(); },
    busy: function () {}, toast: function (m) { bao.push(m); }, baoTin: function (m) { bao.push('BAOTIN ' + m); }, back: function () { bao.push('BACK'); },
    hoiCo: function (t) { bao.push('HOI ' + t); return Promise.resolve(g.dongY); },
    api: function (d, ts) { goi.push([d.replace(P, ''), ts]); var f = tra[d.replace(P, '')]; try { return Promise.resolve(typeof f === 'function' ? f(ts) : JSON.parse(JSON.stringify(f))); } catch (e) { return Promise.reject(e); } } };
  g.window = g; g.khung = khung; g.tai = tai;
  tai.getElementById = function (id) { return tai.body.querySelectorAll('#' + id)[0] || null; };
  require('./loc_gon_that.js')(g);
  require('./quyen_vao_gia.cjs')(g);
  vm.runInNewContext(HAM + '\n' + MAN, g, { filename: '58-crm.js' });
  return g;
}
var ket = { dat: 0, hong: 0 };
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function dung(mo, d) { if (!d) throw new Error(mo); }
async function ca(ten, ham) { try { await ham(); ket.dat++; console.log('  DAT   ' + ten); } catch (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.stack); } }
function cho() { return new Promise(function (r) { setTimeout(r, 25); }); }
function mot(g, s) { return g.khung.querySelectorAll(s)[0]; }
async function bam(g, el) { if (!el) throw new Error('khong co nut'); el.dispatchEvent(dg.suKien('click', {}, el)); await cho(); }
async function go(g, el, v) { el.value = v; g.khung.oninput({ target: el }); await cho(); }
function dem(g, t) { return g.goi.filter(function (x) { return x[0] === t; }); }

(async function () {
  await ca('danh sách: chip có đếm, chip từng dòng, tên thoát HTML; bấm chip lọc không hỏi Zalo lại', async function () {
    var g = dungMoi(); await g.go(g.scrMauZalo);
    bang('hai dòng', g.khung.querySelectorAll('[data-mzdong]').length, 2);
    dung('thoát HTML', g.khung.innerHTML.indexOf('<b>x</b>') < 0);
    dung('chip 0 mẫu không hiện', g.khung.innerHTML.indexOf('Bị từ chối') < 0);
    bang('mở màn hỏi mới', g.goi[0][1].moi, 1);
    g.mzLoc.tt = 'ENABLE'; await g.mzDs(0);
    bang('lọc', [g.goi[1][1].moi, g.goi[1][1].tt], [0, 'ENABLE']);
  });
  await ca('danh sách đọc thiếu thì nói rõ; người chỉ xem không có nút soạn; vai khác bị chặn', async function () {
    var g = dungMoi({ ds: ds({ du: 0, loi: 'Zalo bận', sua: 0 }) }, ['Sales User']); await g.go(g.scrMauZalo);
    dung('nói thiếu', g.khung.innerHTML.indexOf('Danh sách có thể thiếu') >= 0 && g.khung.innerHTML.indexOf('Zalo bận') >= 0);
    dung('không nút soạn', !mot(g, '[data-mzmoi]'));
    g = dungMoi({}, ['Stock User']); await g.go(g.scrMauZalo); bang('không gọi máy chủ', g.goi.length, 0);
  });
  await ca('trả lời về muộn khi đã sang màn khác thì không vẽ đè', async function () {
    var g = dungMoi(); var p = g.go(g.scrMauZalo); g.go(function () { g.frame('Màn khác', 'KHAC'); }); await p;
    bang('giữ màn mới', g.t, 'Màn khác');
  });
  await ca('gửi thử: điền sẵn số và ví dụ, bấm hai lần chỉ gửi một tin', async function () {
    var g = dungMoi({ gui_thu: { ok: 1, sdt: '09xxxx000' } }); await g.go(function () { return g.scrMauZaloXem('11'); });
    await bam(g, mot(g, '[data-mzthu]'));
    var ov = g.tai.body.children[g.tai.body.children.length - 1], nut = ov.querySelectorAll('[data-mzgui]')[0];
    nut.onclick(); nut.onclick(); await cho();
    bang('một lần', dem(g, 'gui_thu').length, 1);
    bang('đúng dữ liệu', [dem(g, 'gui_thu')[0][1].sdt, JSON.parse(dem(g, 'gui_thu')[0][1].du_lieu)], ['0900000000', { ten_khach: 'Khách mẫu' }]);
  });
  await ca('nút theo trạng thái: chờ duyệt không gửi thử; bị từ chối có bản soạn mới sửa được', async function () {
    var g = dungMoi({ xem: xem({ tt: 'PENDING_REVIEW' }) }); await g.go(function () { return g.scrMauZaloXem('11'); });
    dung('không gửi thử', !mot(g, '[data-mzthu]') && !mot(g, '[data-mzsua]'));
    g = dungMoi({ xem: xem({ tt: 'REJECT', ban: 'MTZ-1' }) }); await g.go(function () { return g.scrMauZaloXem('11'); }); dung('sửa', mot(g, '[data-mzsua]'));
    g = dungMoi({ xem: xem({ tt: 'REJECT' }) }); await g.go(function () { return g.scrMauZaloXem('11'); }); dung('mẫu ngoài app không sửa', !mot(g, '[data-mzsua]'));
  });
  await ca('soạn: gõ ô tự điền thì có ngay dòng ví dụ và xem trước; chèn ô đúng chỗ con trỏ', async function () {
    var g = dungMoi(); await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); });
    bang('chưa sửa thì không có gì để giữ nháp', g.mzNhap(), null);
    await go(g, mot(g, '[data-mzf="doan.0"]'), 'Chào <ten_khach>, mã <ma_la>');
    bang('ô', g.MZ.mau.o.map(function (o) { return [o.ten, o.kieu]; }), [['ten_khach', '1'], ['ma_la', '']]);
    dung('xem trước thay ví dụ', mot(g, '#mzXt').innerHTML.indexOf('Nguyễn Văn A') >= 0);
    dung('cảnh báo ô lạ', mot(g, '#mzO').innerHTML.indexOf('Hệ thống chưa biết ô này') >= 0);
    dung('có nháp để giữ', g.mzNhap().mau.doan[0].indexOf('<ma_la>') > 0);
    var el = mot(g, '[data-mzf="tieu_de"]'); el.selectionStart = 5;
    await bam(g, mot(g, '[data-mzchen="tieu_de"]'));
    var sh = g.tai.body.children[g.tai.body.children.length - 1].querySelectorAll('.shi')[0]; await bam(g, sh);
    bang('chèn giữa', g.MZ.mau.tieu_de, 'Bánh <ten_khach>sẵn sàng');
  });
  await ca('lưu nháp bản mới: màn đứng ở đúng bản vừa lưu, lần sau lưu tiếp bản đó chứ không tạo thêm', async function () {
    var g = dungMoi({ luu_ban: function () { return ban({ modified: 'm2' }); } }); await g.go(function () { return g.scrMauZaloSoan(''); });
    await bam(g, g.tai.getElementById('mzLuu')); await cho();
    await g.S.stack[g.S.stack.length - 1]();
    bang('mở lại đúng bản', g.MZ.name, 'MTZ-1');
    await bam(g, g.tai.getElementById('mzLuu'));
    bang('lần hai kèm mã', dem(g, 'luu_ban').map(function (x) { return x[1].name; }), ['', 'MTZ-1']);
  });
  await ca('gửi duyệt: còn lỗi thì không hỏi, không gửi, hiện chỗ sửa có cả tên ô', async function () {
    var g = dungMoi({ luu_ban: ban({ loi: ['Điền ví dụ cho ô <ma_don>.'] }) }); await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); });
    await bam(g, g.tai.getElementById('mzGui')); await cho();
    bang('không gửi', dem(g, 'gui_duyet').length, 0);
    dung('hiện lỗi', mot(g, '[data-mzloi]').innerHTML.indexOf('&lt;ma_don&gt;') >= 0);
  });
  await ca('gửi duyệt: bấm hai lần chỉ gửi một; bấm Thôi thì không gửi; gửi xong sang màn xem mẫu', async function () {
    var tra = { luu_ban: ban({ modified: 'm2' }), gui_duyet: ban({ ok: 1, ma_mau: '500', trang_thai: 'Đã gửi Zalo' }) };
    var g = dungMoi(tra); g.dongY = false; await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); });
    await bam(g, g.tai.getElementById('mzGui')); await cho(); bang('Thôi', dem(g, 'gui_duyet').length, 0);
    g.dongY = true; var n = g.tai.getElementById('mzGui'); n.onclick(); n.onclick(); await cho(); await cho();
    bang('một lần, kèm mốc bản vừa lưu', dem(g, 'gui_duyet').map(function (x) { return x[1]; }), [{ name: 'MTZ-1', modified: 'm2' }]);
    bang('sang xem mẫu', [g.t, dem(g, 'xem')[0][1].ma, g.S.stack.length], ['Chi tiết mẫu Zalo', '500', 1]);
  });
  await ca('bản gửi dở: khoá ô, không có nút gửi, chỉ có Hỏi lại Zalo', async function () {
    var g = dungMoi({ mo_ban: { danh_muc: DM, ban: ban({ trang_thai: 'Đang gửi' }) }, hoi_lai: ban({ ket_qua: 'Zalo chưa nhận' }) }); await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); });
    dung('không nút gửi', !g.tai.getElementById('mzGui') && !mot(g, '[data-mzchen]'));
    await bam(g, mot(g, '[data-mzhoi]')); bang('hỏi lại', dem(g, 'hoi_lai').length, 1);
  });
  await ca('mở lại nháp tự lưu: ghép đúng bản cùng mốc; bản đã bị người khác sửa thì bỏ nháp và báo', async function () {
    var g = dungMoi(), m = mau(); m.tieu_de = 'Chữ đang gõ dở';
    g.mzKhoiPhuc = { name: 'MTZ-1', modified: 'm1', mau: m }; await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); }); bang('ghép', g.MZ.mau.tieu_de, 'Chữ đang gõ dở');
    g.mzKhoiPhuc = { name: 'MTZ-1', modified: 'cu', mau: m }; await g.scrMauZaloSoan('MTZ-1'); bang('không đè bản mới', g.MZ.mau.tieu_de, 'Bánh sẵn sàng');
    dung('có báo', g.bao.join('|').indexOf('người khác sửa') >= 0);
  });
  await ca('Codex #949: rời màn trong lúc chờ (lưu, gửi, hỏi lại, xoá) thì không đổi màn mới, không mở hộp hỏi, không gửi Zalo', async function () {
    var viec = { luu_ban: '#mzLuu', luu_gui: '#mzGui', gui_duyet: '#mzGui', hoi_lai: '[data-mzhoi]', xoa_ban: '[data-mzxoa]' };
    for (var v in viec) {
      for (var hong = 0; hong < 2; hong++) {
        var tha, m = v === 'luu_gui' ? 'luu_ban' : v, tra = { luu_ban: ban(), mo_ban: { danh_muc: DM, ban: ban(v === 'hoi_lai' ? { trang_thai: 'Đang gửi' } : {}) } };
        tra[m] = function () { return new Promise(function (ok, no) { tha = function () { return hong ? no(new Error('đứt mạng')) : ok(ban({ ok: 1, ma_mau: '500', trang_thai: 'Đã gửi Zalo', ket_qua: 'Zalo đã nhận mẫu.' })); }; }); };
        var g = dungMoi(tra); await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); });
        await bam(g, viec[v][0] === '#' ? g.tai.getElementById(viec[v].slice(1)) : mot(g, viec[v])); await cho();
        dung(v + ' đã gọi máy chủ', dem(g, m).length === 1);
        g.S.stack.pop(); var khac = function () { g.frame('Màn khác', 'KHAC'); }; g.go(khac); g.bao.length = 0;
        tha(); await cho(); await cho();
        bang(v + ' giữ màn mới, lượt hỏng ' + hong, [g.t, g.khung.innerHTML, g.S.stack.length, g.S.stack[0] === khac], ['Màn khác', 'KHAC', 1, true]);
        bang(v + ' không hộp hỏi, hộp báo, không lùi', g.bao.filter(function (x) { return /^(HOI|BAOTIN|BACK)/.test(x); }), []);
        dung(v + ' vẫn báo kết quả', g.bao.length === 1);
        if (v === 'luu_gui') bang('không gửi Zalo', dem(g, 'gui_duyet').length, 0);
      }
    }
  });
  await ca('Codex #949: chọn trong hộp sau khi đã rời màn thì không vẽ đè; xoá nháp gửi kèm mốc sửa', async function () {
    var g = dungMoi({ xoa_ban: { ok: 1 } }); await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); });
    await bam(g, mot(g, '[data-mzchen="tieu_de"]'));
    var sh = g.tai.body.children[g.tai.body.children.length - 1].querySelectorAll('.shi')[0];
    g.go(function () { g.frame('Màn khác', 'KHAC'); }); await bam(g, sh); bang('giữ màn mới', g.khung.innerHTML, 'KHAC');
    g = dungMoi({ xoa_ban: { ok: 1 } }); await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); });
    await bam(g, mot(g, '[data-mzxoa]')); bang('mốc', dem(g, 'xoa_ban')[0][1], { name: 'MTZ-1', modified: 'm1' }); dung('lùi về', g.bao.indexOf('BACK') >= 0);
  });
  await ca('v1196 hình đầu tin: chọn thì đứng thay logo và đi theo bản lưu; bỏ thì về logo; tải xong lúc đã rời màn thì không vẽ đè', async function () {
    var g = dungMoi({ luu_ban: ban({ loi: ['x'] }) }), xong; g.kmChonAnhWeb = function (f) { xong = f; };
    await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); });
    var xt = function () { return g.khung.querySelectorAll('#mzXt')[0].innerHTML; };
    dung('ban đầu là logo', xt().indexOf('logo-zns-sang') >= 0 && !mot(g, '[data-mzboanh]'));
    await bam(g, mot(g, '[data-mzanh]')); xong('/files/tet.jpg'); await cho();
    dung('hình thay logo', xt().indexOf('/files/tet.jpg') >= 0 && xt().indexOf('logo-zns-sang') < 0);
    await bam(g, g.tai.getElementById('mzLuu')); bang('lưu kèm hình', JSON.parse(dem(g, 'luu_ban')[0][1].mau).anh, '/files/tet.jpg');
    g = dungMoi(); g.kmChonAnhWeb = function (f) { xong = f; }; await g.go(function () { return g.scrMauZaloSoan('MTZ-1'); });
    await bam(g, mot(g, '[data-mzanh]')); xong('/files/tet.jpg'); await cho(); await bam(g, mot(g, '[data-mzboanh]'));
    bang('bỏ hình', [g.MZ.mau.anh, g.khung.querySelectorAll('#mzXt')[0].innerHTML.indexOf('logo-zns-sang') >= 0], ['', true]);
    await bam(g, mot(g, '[data-mzanh]')); g.go(function () { g.frame('Màn khác', 'KHAC'); }); xong('/files/tet.jpg'); await cho();
    bang('giữ màn mới', g.khung.innerHTML, 'KHAC');
  });
  console.log('\nKet qua: ' + ket.dat + ' dat, ' + ket.hong + ' hong');
  process.exit(ket.hong ? 1 : 0);
})();
