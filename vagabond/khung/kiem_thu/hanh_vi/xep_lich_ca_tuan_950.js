/* Ca kiểm HÀNH VI v950: Xếp lịch cả tuần theo người và màn từng giờ trong ngày. Nạp nguyên phần 89 với các
 * hàm nền giả tối thiểu; máy chủ giả trả đúng hình dạng cham_cong.xep_lich_xem. Dữ liệu giả.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/xep_lich_ca_tuan_950.js
 */
'use strict';

var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\(')), i = src.indexOf('{', dau), sau = 0;
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  for (var j = i; j < src.length; j++) { if (src[j] === '{') sau++; else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1); }
}
var N0 = doc('00-nen.js'), N9 = doc('09-tinh-tien-quay.js'), N3 = doc('03-kho-chung-tu.js'), CC = doc('87-cham-cong.js');
var NEN = ['h', 'money'].map(function (t) { return layHam(N0, t); }).concat([layHam(N9, 'posChipNut'), layHam(N3, 'errMsg'), CC.match(/var CC_MAU = [\s\S]*?\};/)[0]],
  ['ccChip', 'ccNutChip', 'ccHang', 'ccNhanHang', 'ccCho', 'ccLoi', 'ccDm', 'ccCong'].map(function (t) { return layHam(CC, t); })).join('\n');

function dung1(tra) {
  var tai = dg.taiLieuGia(), khung = new dg.ElementGia('div'), chan = new dg.ElementGia('div'), goi = [], toast = [], mo = [];
  khung.parentNode = chan.parentNode = tai.body; chan.setAttribute('class', 'vf'); tai.body.children.push(khung, chan);
  var g = { document: tai, console: console, setTimeout: setTimeout, S: { stack: [] }, goiHoi: [],
    frame: function (t, html, o) { g._t = t; khung.innerHTML = html; khung._nghe = {}; khung.onclick = null; chan.innerHTML = (o && o.footer) || ''; chan._nghe = {}; chan.onclick = null; return khung; },
    go: function (f, thay) { if (thay && g.S.stack.length) g.S.stack[g.S.stack.length - 1] = f; else g.S.stack.push(f); return f(); },
    toast: function (m) { toast.push(m); }, sheet: function (t, ds, c, chon) { mo.push({ t: t, ds: ds, chon: chon }); },
    hoiCo: function (t) { g.goiHoi.push(t); return Promise.resolve(true); }, nsNutXuat: function () { return ''; },
    api: function (d, ts) { goi.push([d.split('.').pop(), ts]); var r = tra[d.split('.').pop()]; return r instanceof Error ? Promise.reject(r) : Promise.resolve(JSON.parse(JSON.stringify(r || { ok: 1 }))); } };
  g.window = g; vm.runInNewContext(NEN, g); require('./loc_gon_that.js')(g); require('./quyen_o_that.cjs')(g); vm.runInNewContext(doc('89-xep-lich.js'), g);
  return { g: g, khung: khung, chan: chan, goi: goi, toast: toast, mo: mo };
}
var ket = { dat: 0, hong: 0 };
function dung(m, d) { if (!d) throw new Error(m); }
function bang(m, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(m + ': duoc ' + x + ', mong ' + y); }
function tick() { return new Promise(function (r) { setTimeout(r, 5); }); }
async function ca(t, f) { try { await f(); ket.dat++; console.log('  DAT   ' + t); } catch (e) { ket.hong++; console.log('  HONG  ' + t + '\n        ' + e.message); } }
function chu(e) { return (e._chu || '') + (e.children || []).map(chu).join(''); }
function q(m, c) { return m.khung.querySelectorAll(c)[0] || m.chan.querySelectorAll(c)[0]; }
async function bam(m, c) { var e = q(m, c); if (!e) throw new Error('khong co ' + c); e.dispatchEvent(dg.suKien('click', {}, e)); await tick(); }

function r(ma, ngay, nv, bp, vao, ra, tt, them) { return Object.assign({ ma: ma, ngay: ngay, ca: 'fs', nhan_vien: nv, ho_ten: 'Người ' + nv, bo_phan: bp, trang_thai: tt || 'Đã gửi', gio_vao: vao, gio_ra: ra, nghi_giua: 0, phat_sinh: 0, da_cham: 0 }, them || {}); }
function kq(them) {
  return Object.assign({ tuan: '2026-12-21', diem: 'd1', bo_phan: '', tat_ca: 1, ds_xem: ['A', 'B'], hom_nay: '2026-12-22', mau: [], ds_diem: [{ ma: 'd1', ten: 'Điểm Một' }],
    ds_bo_phan: [{ ma: 'A', ten: 'Pha chế' }, { ma: 'B', ten: 'Phục vụ' }], can_gio: { 10: 2, 15: 0, 19: null },
    ca: [{ ma: 'fs', ten: 'Full Sáng (7:00-15:30)', vao: '07:00', ra: '15:30', so_nguoi: 1, bo_phan: [] }, { ma: 'ft', ten: 'Full Tối', vao: '14:00', ra: '22:30', so_nguoi: 1, bo_phan: [] },
      { ma: 'rb', ten: 'Riêng Phục vụ', vao: '17:00', ra: '21:00', so_nguoi: 1, bo_phan: ['B'] }],
    nhan_vien: [{ nhan_vien: 'E1', ho_ten: 'Người E1', bo_phan: 'A', loai_nv: 'Toàn thời gian' }, { nhan_vien: 'E2', ho_ten: 'Người E2', bo_phan: 'B', loai_nv: 'Bán thời gian' }, { nhan_vien: 'E3', ho_ten: 'Người E3', bo_phan: 'B', loai_nv: '' }],
    nghi: { E2: ['2026-12-23'] }, dong_khac: [{ ngay: '2026-12-25', nhan_vien: 'E2', ten_diem: 'Điểm Hai', gio_vao: '07:00', gio_ra: '12:00', trang_thai: 'Đã gửi', phat_sinh: 0, nghi_giua: 0 }],
    dong: [r('L1', '2026-12-22', 'E1', 'A', '07:00', '15:30', 'Đã gửi', { nghi_giua: 30 }), r('L2', '2026-12-22', 'E2', 'B', '07:00', '12:00', 'Đăng ký'), r('L3', '2026-12-24', 'E2', 'B', '17:00', '22:30', 'Nháp', { ca: 'ft' }),
      r('L4', '2026-12-24', 'E1', 'A', '08:10', '23:59', 'Đã gửi', { phat_sinh: 1, ca: '' }), r('L5', '2026-12-25', 'E1', 'A', '07:00', '15:30', 'Đã gửi', { da_cham: 1 })] }, them || {});
}
async function mo(k, tra) {
  var m = dung1(Object.assign({ xep_lich_xem: k }, tra || {})); m.g.xepS.tat_ca = 1;
  await m.g.go(m.g.scrXepLich); await tick(); await bam(m, '[data-xtkieu="tuan"]'); return m;
}

(async function () {
  var G = dung1({}).g;
  await ca('số người theo giờ: đủ đầu ca, không tính lúc hết ca; đăng ký và ca phát sinh không tính; một người hai ca đếm một', async function () {
    var k = kq();
    bang('07h, 15h, 16h ngày 22', [7, 15, 16].map(function (x) { return G.xtSoNguoi(k, '2026-12-22', x); }), [1, 1, 0]);
    bang('24/12 10h chỉ có ca phát sinh', G.xtSoNguoi(k, '2026-12-24', 10), 0);
    k.dong.push(r('L9', '2026-12-22', 'E1', 'A', '07:00', '09:00')); bang('trùng người', G.xtSoNguoi(k, '2026-12-22', 8), 1);
    k.dong = [r('D', '2026-12-31', 'E1', 'A', '22:00', '06:00')];
    bang('ca đêm qua năm: 23h hôm trước, 5h và 6h hôm sau', [G.xtSoNguoi(k, '2026-12-31', 23), G.xtSoNguoi(k, '2027-01-01', 5), G.xtSoNguoi(k, '2027-01-01', 6)], [1, 1, 0]);
  });
  await ca('giờ tuần: trừ nghỉ giữa ca, cộng ca ở điểm khác, bỏ đăng ký và ca phát sinh', async function () {
    bang('E1, E2, E3', ['E1', 'E2', 'E3'].map(function (x) { return G.xtGioTuan(kq(), x); }), ['16,5', '10,5', '0']);
  });
  await ca('số người cần: 0 là đã khai, để trống là chưa khai; chọn một bộ phận thì không so', async function () {
    bang('cần', [G.xtCan(kq(), 10), G.xtCan(kq(), 15), G.xtCan(kq(), 19), G.xtCan(kq({ tat_ca: 0 }), 10)], [2, 0, null, null]);
  });
  await ca('bảng tuần: nhóm theo bộ phận, tên ca bỏ giờ trong ngoặc, người chưa có ca ẩn tới khi bấm hiện; người ngoài danh sách vẫn hiện ca', async function () {
    var k = kq(); k.dong.push(r('L8', '2026-12-21', 'E9', 'C', '07:00', '15:30')); var m = await mo(k), c = chu(m.khung);
    dung('có hai nhóm', c.indexOf('Pha chế') >= 0 && c.indexOf('Phục vụ') >= 0);
    dung('tên ca gọn', c.indexOf('Full Sáng07:00-15:30') >= 0 && c.indexOf('(7:00') < 0);
    dung('nghỉ, nơi khác', c.indexOf('Nghỉ') >= 0 && c.indexOf('Điểm Hai') >= 0);
    dung('E9 không mất', c.indexOf('Người E9') >= 0 && !q(m, '[data-xttrong="E9|2026-12-22"]'));
    dung('E3 ẩn', c.indexOf('Người E3') < 0 && c.indexOf('Hiện thêm 1 người chưa có ca') >= 0);
    await bam(m, '[data-xtdu]'); dung('E3 hiện', chu(m.khung).indexOf('Người E3') >= 0);
    dung('không còn thẻ xếp từng ngày', !q(m, '[data-xlngay]')); dung('nút cả tuần còn', !!q(m, '[data-xlgui]') && !!q(m, '[data-xlchep]'));
    await bam(m, '[data-xtkieu=""]'); dung('về từng ngày', !!q(m, '[data-xlngay]'));
  });
  await ca('Codex #933: chỉ thấy lịch một điểm thì bảng nói rõ giờ tuần chưa gồm điểm khác; thấy đủ thì không nói', async function () {
    var ds = []; for (var v of [0, 1, undefined]) ds.push(chu((await mo(kq({ du_gio: v }))).khung).indexOf('chỉ tính ca ở điểm bạn phụ trách') >= 0);
    bang('câu nhắc', ds, [true, false, false]);
  });
  await ca('bấm ô trống: chỉ ca đúng bộ phận, xếp đúng người, ngày, điểm; xong vẽ lại tại chỗ', async function () {
    var m = await mo(kq()); await bam(m, '[data-xttrong="E1|2026-12-21"]');
    bang('ca của Pha chế', m.mo[0].ds.map(function (x) { return x.value; }), ['fs', 'ft']);
    m.mo[0].chon(m.mo[0].ds[1]); await tick();
    bang('gọi', m.goi.filter(function (x) { return x[0] === 'xep_them'; }).map(function (x) { return x[1]; }), [{ ngay_ca: '2026-12-21', ca: 'ft', nhan_vien: 'E1', diem: 'd1' }]);
    dung('vẫn ở bảng tuần', !!q(m, '[data-xtngay]')); bang('đọc lại', m.goi.filter(function (x) { return x[0] === 'xep_lich_xem'; }).length, 2);
  });
  await ca('bấm ca đã xếp: đổi ca và chuyển người đi một lượt xep_doi, không tự báo trùng với chính ca đang đổi', async function () {
    var m = await mo(kq()); await bam(m, '[data-xtca="L1"]'); m.mo[0].chon({ value: 'ca' }); await tick();
    var ft = m.mo[1].ds; bang('ca khác, thêm được', ft.map(function (x) { return [x.value, x.mo]; }), [['ft', false]]);
    m.mo[1].chon(ft[0]); await tick();
    m.mo[0].chon({ value: 'nguoi' }); await tick(); bang('người khác', m.mo[2].ds.map(function (x) { return x.value; }), ['E2', 'E3']);
    m.mo[2].chon(m.mo[2].ds[0]); await tick();
    bang('gọi', m.goi.filter(function (x) { return x[0] === 'xep_doi'; }).map(function (x) { return x[1]; }), [{ ma: 'L1', ca: 'ft' }, { ma: 'L1', nhan_vien: 'E2' }]);
  });
  await ca('đăng ký: nhận được tại ô; ca đã chấm và ca phát sinh không mở sửa', async function () {
    var m = await mo(kq()); await bam(m, '[data-xtca="L2"]'); bang('hai việc', m.mo[0].ds.map(function (x) { return x.value; }), ['nhan', 'bo']);
    m.mo[0].chon({ value: 'nhan' }); await tick(); bang('nhận', m.goi.filter(function (x) { return x[0] === 'xep_nhan'; })[0][1], { ma: 'L2' });
    await bam(m, '[data-xtca="L4"]'); await bam(m, '[data-xtca="L5"]'); bang('không mở', [m.mo.length, m.toast.slice(-2).map(function (x) { return x.indexOf('Bảng chấm công') > 0; })], [1, [true, true]]);
  });
  await ca('bỏ ca: hỏi lại trước; máy chủ từ chối thì báo lỗi, bảng giữ nguyên, bấm tiếp được', async function () {
    var m = await mo(kq(), { xep_bo: new Error('Ca này đã có giờ chấm') }); await bam(m, '[data-xtca="L3"]'); m.mo[0].chon({ value: 'bo' }); await tick();
    bang('hỏi', m.g.goiHoi, ['Bỏ ca của Người E2?']); dung('báo lỗi', m.toast.join().indexOf('đã có giờ chấm') >= 0); bang('mở khoá', m.g.xepDang, 0); dung('bảng còn', !!q(m, '[data-xtca="L3"]'));
  });
  await ca('bấm một ngày: mở từng giờ đúng ngày, đổi ngày tại chỗ, ca phát sinh vẫn thấy; thêm người đi hai bước; ngày trống có câu chữ', async function () {
    var m = await mo(kq()); await bam(m, '[data-xtngay="2026-12-24"]'); bang('tiêu đề', m.g._t, 'Từng giờ 24/12');
    dung('có ca phát sinh', chu(m.khung).indexOf('Phát sinh vào 08:10') >= 0); await bam(m, '[data-xtthem]'); var a = m.mo[0].ds;
    bang('đủ người, kèm giờ tuần', [a.length, a[1].phu.indexOf('đã xếp 10,5 giờ tuần này') > 0], [3, true]);
    m.mo[0].chon(a[1]); await tick(); bang('chọn ca', [m.mo[1].t, m.mo[1].ds.length], ['Xếp ca cho Người E2 24/12', 3]);
    await bam(m, '[data-xtdoi="2026-12-27"]'); bang('đổi ngày', [m.g._t, m.g.S.stack.length], ['Từng giờ 27/12', 2]); dung('câu rỗng', chu(m.khung).indexOf('chưa ai có ca') >= 0);
  });
  await ca('Codex #933: ghi xong hoặc đọc lại xong mà đã sang màn khác thì không vẽ lịch đè lên màn đó', async function () {
    for (var giu of ['xep_them', 'xep_lich_xem']) {
      var m = await mo(kq()), goc = m.g.api, tha;
      m.g.api = function (d, ts) { return d.split('.').pop() === giu ? new Promise(function (r) { tha = function () { r(goc(d, ts)); }; }) : goc(d, ts); };
      await bam(m, '[data-xttrong="E1|2026-12-21"]'); m.mo[0].chon(m.mo[0].ds[1]); await tick();
      m.g.go(function () { m.g.frame('Màn khác', 'nội dung màn khác'); }); tha(); await tick(); await tick();
      bang('trễ ở ' + giu, [m.g._t, m.g.xepDang], ['Màn khác', 0]);
    }
  });
  await ca('Codex #933: ca đêm hiện ở màn từng giờ của ngày kế tiếp, đúng khung giờ sáng; ca đêm Chủ Nhật tuần trước hiện ở Thứ Hai, bấm vào thì chỉ sang tuần trước', async function () {
    var k = kq({ dong: [r('N1', '2026-12-22', 'E1', 'A', '22:00', '06:00')], dong_truoc: [r('N0', '2026-12-20', 'E2', 'B', '22:00', '06:00')] }), m = await mo(k);
    await bam(m, '[data-xtngay="2026-12-23"]'); var c = chu(m.khung);
    dung('hiện người và giờ', c.indexOf('Người E1') >= 0 && c.indexOf('từ hôm trước') >= 0 && c.indexOf('0h1') >= 0 && c.indexOf('chưa ai có ca') < 0);
    bang('khung giờ ngày sau', m.g.xtKhoang(m.g.xtDongNgay(k, '2026-12-23')), [0, 22]);
    bang('ngày bắt đầu', m.g.xtKhoang(m.g.xtDongNgay(k, '2026-12-22')), [7, 24]);
    await bam(m, '[data-xtdoi="2026-12-24"]'); dung('hôm sau nữa thì không', chu(m.khung).indexOf('Người E1') < 0);
    await bam(m, '[data-xtdoi="2026-12-21"]'); bang('Thứ Hai lúc 5h', m.g.xtSoNguoi(k, '2026-12-21', 5), 1);
    await bam(m, '[data-xtca="N0"]'); dung('chỉ sang tuần trước', m.toast.join().indexOf('Mở tuần trước') >= 0 && !m.mo.length);
  });
  function chay(them) { return kq(Object.assign({ tat_ca: 0, bo_phan: 'A', tu_chay: [{ bo_phan: 'A', ten: 'Pha chế', da_gui: 1, buoc: [{ k: 'lap', ten: 'Lặp lịch tuần trước', luc: '', so: 4, tt: 'xong' }, { k: 'nhac', ten: 'Nhắc', luc: '', so: 0, tt: 'bo_qua' }, { k: 'gui', ten: 'Gửi lịch', luc: 'Thứ Bảy 26/12, 09:00', so: 0, tt: 'cho' }],
    thieu: [1, 2, 3, 4].map(function (i) { return { ngay: '2026-12-2' + i, ten_ngay: 'Ngày ' + i, ca: 'ft', ten_ca: 'Full Tối', diem: 'd1', gio_vao: '14:00', gio_ra: '22:30', thieu: 1 }; }) }] }, them || {})); }
  async function moNgay(k, tra) { var m = dung1(Object.assign({ xep_lich_xem: k }, tra || {})); await m.g.go(m.g.scrXepLich); await tick(); return m; }
  await ca('v955 lịch tự chạy: chỗ thiếu hiện hai dòng đầu, còn lại thu gọn; các bước là một dòng đóng sẵn; không bật thì không hiện gì', async function () {
    var m = await moNgay(chay()), t = m.khung.innerHTML, gon = t.indexOf('Còn 2 ca thiếu người');
    dung('đếm và thu gọn', t.indexOf('còn 4 chỗ chưa ai nhận') >= 0 && t.slice(0, gon).split('data-tlcho').length === 3 && t.split('data-tlcho').length === 5);
    dung('bước', chu(m.khung).indexOf('Đã lặp 4 ca cho người toàn thời gian') >= 0 && chu(m.khung).indexOf('Thứ Bảy 26/12, 09:00') >= 0 && !/<details[^>]* open/.test(t));
    m = await moNgay(kq({ tat_ca: 0, bo_phan: 'A', tu_chay: [], thieu_sau: [] })); dung('tắt', m.khung.innerHTML.indexOf('Lịch tự chạy') < 0);
  });
  await ca('v955 Chọn người: hỏi đúng chỗ thiếu, xếp vào đúng người rồi đọc lại; không còn ai thì nói cách làm; sang màn khác lúc đang hỏi thì không mở hộp chọn', async function () {
    var ts = { bo_phan: 'A', ngay_ca: '2026-12-22', ca: 'ft', diem: 'd1' };
    var m = await moNgay(chay(), { nguoi_cho: [{ nhan_vien: 'E3', ho_ten: 'Người E3', loai_nv: 'Bán thời gian', gio: '7,5' }], xep_vao: { ma: 'X' } });
    await bam(m, '[data-tlcho="0|1"]'); bang('hỏi', m.goi.filter(function (x) { return x[0] === 'nguoi_cho'; })[0][1], ts); dung('giờ tuần', m.mo[0].ds[0].phu.indexOf('7,5 giờ') >= 0);
    await m.mo[0].chon(m.mo[0].ds[0]); await tick(); bang('xếp', m.goi.filter(function (x) { return x[0] === 'xep_vao'; })[0][1], Object.assign({ nhan_vien: 'E3' }, ts));
    bang('đọc lại', m.goi.filter(function (x) { return x[0] === 'xep_lich_xem'; }).length, 2);
    m = await moNgay(chay(), { nguoi_cho: [] }); await bam(m, '[data-tlcho="0|0"]'); dung('không ai', !m.mo.length && m.toast.join().indexOf('Không còn ai') >= 0);
    m = await moNgay(chay()); var goc = m.g.api, tha; m.g.api = function (d, x) { return /nguoi_cho/.test(d) ? new Promise(function (r) { tha = r; }) : goc(d, x); };
    await bam(m, '[data-tlcho="0|0"]'); m.g.S.stack.push(function () { }); tha([{ nhan_vien: 'E3', ho_ten: 'E3', gio: '0' }]); await tick(); bang('không mở', m.mo.length, 0);
  });
  await ca('v955 đang xem tuần này mà tuần sau thiếu: bấm Xem mở đúng tuần, bộ phận, điểm', async function () {
    var m = await moNgay(kq({ thieu_sau: [{ bo_phan: 'B', ten: 'Phục vụ', diem: 'd1', so: 3 }] }));
    dung('chữ', chu(m.khung).indexOf('Tuần sau còn 3 chỗ chưa ai nhận') >= 0 && chu(m.khung).indexOf('Phục vụ · Điểm Một') >= 0);
    await bam(m, '[data-tlsau="0"]'); bang('mở', m.goi.pop()[1], { tuan: '2026-12-28', diem: 'd1', bo_phan: 'B', tat_ca: 0 });
  });
  console.log('\n  v950 Xếp lịch cả tuần: ' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong');
  process.exit(ket.hong ? 1 : 0);
})();
