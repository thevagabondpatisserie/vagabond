/* Ca kiểm HÀNH VI v1222: Tin soạn sẵn, Chat nhân viên, Máy đã tự gửi của giám đốc (phần v1192, v1222 trong 58-crm.js).
 * Nạp THẬT phần v1192 cùng hopKhung thật vào DOM giả; máy chủ giả trả đúng hình dạng của zalo_gd. Tên, tin là dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/zalo_gd_hen_1222.js */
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
var NEN = doc('00-nen.js'), CRM = doc('58-crm.js');
var HAM = [layHam(NEN, 'h'), layHam(NEN, 'today'), layHam(NEN, 'dmy'), layHam(doc('07-hop-thoai.js'), 'hopKhung'), layHam(CRM, 'hngdTieuDe')].join('\n');
var MAN = CRM.slice(CRM.indexOf('/* ===== v1192'), CRM.indexOf('/* ==================== v964 Mẫu tin Zalo'));
function cuoc(i, them) { return Object.assign({ ma: 'M' + i, dau: 'd' + i, ten: 'Người ' + i, nhom: 0, muc: 'quyet', tt: 'Chờ duyệt', luc: '2026-12-29 15:00', tom_tat: 'Tóm ' + i, soan: 'Soạn ' + i, loi: '', tin: [{ ra: 0, ai: 'A', chu: 'Hỏi ' + i }] }, them || {}); }
function man(ds, them) { return Object.assign({ bat: 1, trang: 'pzl_800000000000000009', co_ma: 1, tt: { luc: '2026-12-29 15:01', ok: 1 }, ds: ds, bo: [] }, them || {}); }
function dungMoi(tra) {
  var tai = dg.taiLieuGia(), khoi = new dg.ElementGia('div'), goi = [], toast = [], hoi = [];
  khoi.id = 'hngdZalo'; khoi.setAttribute('id', 'hngdZalo'); khoi.parentNode = tai.body; tai.body.children.push(khoi);
  var g = { document: tai, console: console, setTimeout: function () { return 0; }, vgbManNay: function () { return function () { return true; }; }, ccChip: function (c) { return '<span class="chip">' + c + '</span>'; },
    errMsg: function (e) { return e.message; }, toast: function (m) { toast.push(m); }, confirmSheet: function (a, b) { hoi.push(b); return Promise.resolve(true); },
    hoiChon: function (a, b, ds) { hoi.push(ds.length); return Promise.resolve(g.chonK); },
    api: function (d, ts) { var t = d.replace('vagabond.', ''); goi.push([t, ts]); var r = tra[t]; return r instanceof Error ? Promise.reject(r) : new Promise(function (x) { setImmediate(function () { x(JSON.parse(JSON.stringify(r))); }); }); } };
  g.window = g;
  vm.runInNewContext(HAM + '\n' + MAN, g, { filename: '58-crm.js (v1192)' });
  return { g: g, tai: tai, khoi: khoi, goi: goi, toast: toast, hoi: hoi };
}
var dat = 0, hong = 0;
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function dung(mo, dk) { if (!dk) throw new Error(mo); }
async function ca(ten, ham) { try { await ham(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.stack); } }
function cho() { return new Promise(function (r) { setTimeout(r, 15); }); }
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function q(m, c) { return m.tai.body.querySelectorAll(c); }
function bam(m, c) { var el = q(m, c)[0]; if (!el) throw new Error('khong co nut ' + c); el.dispatchEvent(dg.suKien('click', {}, el)); }
function hen(i, them) { return Object.assign({ ma: 'H' + i, tt: 'Chờ duyệt', hen: '2026-12-30 08:00', nguoi: 'Người ' + i, k: 'k' + i, ten: 'Người ' + i, chu: 'Chữ ' + i, loi: '' }, them || {}); }
function mh(ds, them) { return man([], Object.assign({ hen: ds }, them || {})); }
function duyet(m) { return m.goi.filter(function (x) { return x[0] === 'zalo_gd_hen.duyet'; }).map(function (x) { return JSON.parse(x[1].tin); }); }
(async function () {
  await ca('không có tin hẹn thì không hiện gì thêm', async function () {
    var m = dungMoi({ 'zalo_gd.cho_man': mh([]) }); await m.g.hzlTai(); bang('không có', chu(m.khoi).indexOf('Tin soạn sẵn'), -1);
  });
  await ca('sửa chữ, dời giờ rồi bấm Duyệt hai lần: một lời gọi, đúng cái đang thấy', async function () {
    var m = dungMoi({ 'zalo_gd.cho_man': mh([hen(1)]), 'zalo_gd_hen.duyet': mh([]) }); await m.g.hzlTai(); m.g.hzhMo('H1');
    var c = m.tai.getElementById('hzhChu'), g = m.tai.getElementById('hzhHen'); c.value = 'Chữ sửa'; c.oninput(); g.value = '2026-12-30T09:15'; g.oninput();
    bam(m, '[data-hzhduyet]'); bam(m, '[data-hzhduyet]'); await cho();
    bang('gọi', duyet(m), [[{ ma: 'H1', k: 'k1', chu: 'Chữ sửa', hen: '2026-12-30 09:15' }]]); bang('đóng', q(m, '.shb').length, 0);
  });
  await ca('Codex #1243: tin Đã duyệt sửa rồi đóng không lưu thì mở lại vẫn là bản máy chủ giữ; tin Chờ duyệt sửa dở thì danh sách hiện đúng chữ sẽ gửi', async function () {
    var m = dungMoi({ 'zalo_gd.cho_man': mh([hen(1, { tt: 'Đã duyệt' }), hen(2)]), 'zalo_gd_hen.khung': { du: 1, ds: [{ k: 'z', ten: 'Người Z', nhom: 0 }] } }); await m.g.hzlTai(); m.g.hzhMo('H1');
    var go = function (c) { var o = m.tai.getElementById('hzhChu'), g = m.tai.getElementById('hzhHen'); o.value = c; o.oninput(); g.value = '2026-12-30T10:00'; g.oninput(); };
    go('Chưa lưu'); m.g.chonK = 'z'; bam(m, '[data-hzhai]'); await cho(); bam(m, '.x');
    var x = m.g.hngdZl.hen[0]; bang('giữ nguyên', [x.chu, x.hen, x.k, x.ten], ['Chữ 1', '2026-12-30 08:00', 'k1', 'Người 1']);
    m.g.hzhMo('H2'); go('Sửa dở'); bam(m, '.x'); dung('danh sách hiện chữ mới', chu(m.khoi).indexOf('Sửa dở') >= 0 && chu(m.khoi).indexOf('Chữ 2') < 0);
  });
  await ca('Duyệt cả: chỉ tin đã đủ người nhận và không có lỗi; hộp hỏi ghi tên từng người', async function () {
    var m = dungMoi({ 'zalo_gd.cho_man': mh([hen(1), hen(2), hen(3, { loi: 'Quá giờ' }), hen(4, { tt: 'Đã duyệt' }), hen(5, { tt: 'Chưa rõ' })]), 'zalo_gd_hen.duyet': mh([]) });
    await m.g.hzlTai(); m.g.hzhDuyetCa(); m.g.hzhDuyetCa(); await cho();
    bang('một lượt', duyet(m).map(function (d) { return d.map(function (x) { return x.ma; }); }), [['H1', 'H2']]); dung('tên', m.hoi[0].indexOf('Người 1') >= 0 && m.hoi[0].indexOf('Người 2') >= 0);
  });
  await ca('tự chọn người khi trùng đúng một khung; trùng hai khung hoặc danh sách thiếu thì để trống và không duyệt được', async function () {
    var kh = { du: 1, ds: [{ k: 'a', ten: 'NGƯỜI  1', nhom: 0 }, { k: 'b', ten: 'Người 2', nhom: 0 }, { k: 'c', ten: 'Người 2', nhom: 1 }] };
    var m = dungMoi({ 'zalo_gd.cho_man': mh([hen(1, { k: '', ten: '' }), hen(2, { k: '', ten: '' })]), 'zalo_gd_hen.khung': kh, 'zalo_gd_hen.duyet': mh([]) }); await m.g.hzlTai(); await cho();
    bang('chọn', m.g.hngdZl.hen.map(function (x) { return x.k; }), ['a', '']); m.g.hzhMo('H2'); bam(m, '[data-hzhduyet]'); await cho(); bang('chưa gọi', duyet(m), []);
    m.g.chonK = 'c'; bam(m, '[data-hzhai]'); await cho(); bam(m, '[data-hzhduyet]'); await cho(); bang('đúng khung đã chọn', duyet(m)[0][0].k, 'c');
    m = dungMoi({ 'zalo_gd.cho_man': mh([hen(1, { k: '', ten: '' })]), 'zalo_gd_hen.khung': Object.assign({}, kh, { du: 0 }) }); await m.g.hzlTai(); await cho(); bang('thiếu', m.g.hngdZl.hen[0].k, '');
  });
  await ca('Đang gửi: chỉ đọc, không nút; Chưa rõ: chỉ có nút bỏ; chữ trong tin không thành thẻ HTML', async function () {
    var m = dungMoi({ 'zalo_gd.cho_man': mh([hen(1, { tt: 'Đang gửi', chu: '<b class="xau">x</b>' }), hen(2, { tt: 'Chưa rõ' })]) }); await m.g.hzlTai();
    m.g.hzhMo('H1'); bang('đang gửi', [q(m, 'textarea').length, q(m, '[data-hzhbo]').length, q(m, '.xau').length], [0, 0, 0]); bam(m, '.x');
    m.g.hzhMo('H2'); bang('chưa rõ', [q(m, 'textarea').length, q(m, '[data-hzhbo]').length, q(m, '[data-hzhduyet]').length], [0, 1, 0]);
  });
  await ca('Cài đặt, Chat nhân viên: lần đầu tích sẵn chat tên VGB; tìm rồi Bỏ chọn tất cả chỉ áp cho dòng thấy, không thay ô đang gõ; Lưu một lời gọi đúng mã', async function () {
    var kh = { du: 1, ds: [{ k: 'a', ten: 'Người Nhà', nhom: 0, nv: 0 }, { k: 'b', ten: 'VGB Mẫu Một', nhom: 0, nv: 0 }, { k: 'c', ten: 'vgb nhóm mẫu <b class="xau">', nhom: 1, nv: 0 }, { k: 'd', ten: 'VGBlala', nhom: 0, nv: 0 }] };
    var m = dungMoi({ 'zalo_gd.cho_man': mh([], { nv: 0 }), 'zalo_gd.luu': mh([]), 'zalo_gd_hen.khung': kh, 'zalo_gd_hen.luu_nhan_vien': mh([], { nv: 1 }) }); await m.g.hzlTai();
    var mo = async function () { m.g.hzlCai(); bam(m, '[data-hznmo]'); await cho(); q(m, '[data-hznk]').forEach(function (c) { c.checked = c.hasAttribute ? c.hasAttribute('checked') : c.getAttribute('checked') != null; }); };
    var tich = function () { return q(m, '[data-hznk]').filter(function (c) { return c.checked; }).map(function (c) { return c.dataset.hznk; }).sort(); };
    await mo(); bang('tích sẵn', tich(), ['b', 'c']); bang('không thành thẻ', q(m, '.xau').length, 0);
    var o = m.tai.getElementById('hznTim'); o.value = 'một'; o.oninput.call(o); bang('ẩn', q(m, '[data-hznd]').filter(function (d) { return d.style.display === 'none'; }).length, 3);
    bam(m, '[data-hznbo]'); bang('chỉ bỏ dòng thấy', tich(), ['c']); dung('ô gõ còn nguyên', m.tai.getElementById('hznTim') === o && o.value === 'một');
    bam(m, '[data-hzlluu="1"]'); bam(m, '[data-hzlluu="1"]'); await cho(); await cho();
    bang('lưu', m.goi.filter(function (x) { return x[0] === 'zalo_gd_hen.luu_nhan_vien'; }).map(function (x) { return x[1].ks; }), ['["c"]']);
    kh.ds[0].nv = 1; await mo(); bang('đã chọn rồi thì theo bản đã lưu', tich(), ['a']);
  });
  await ca('v1251 Cài đặt, Nhóm bếp gửi giấy: mở mới tải, nhóm đang chọn lên đầu, lưu riêng một lời gọi, không đụng Chat nhân viên', async function () {
    var kh = { du: 1, ds: [{ k: 'a', ten: 'Nhóm A', chon: 0 }, { k: 'b', ten: 'Nhóm <b class="xau">', chon: 1 }] };
    var m = dungMoi({ 'zalo_gd.cho_man': mh([], { nv: 1, giay: 1 }), 'giay_bep_zalo.khung': kh, 'giay_bep_zalo.luu_nhom': mh([], { nv: 1, giay: 2 }) }); await m.g.hzlTai(); m.g.hzlCai();
    dung('nút nói đang chọn mấy nhóm', chu(q(m, '[data-hzgmo]')[0]) === 'Đang chọn 1 nhóm, bấm để đổi'); bam(m, '[data-hzgmo]'); await cho();
    var o = q(m, '[data-hzgk]'); bang('đang chọn lên đầu', o.map(function (c) { return c.dataset.hzgk; }), ['b', 'a']); bang('không thành thẻ', q(m, '.xau').length, 0);
    o.forEach(function (c) { c.checked = true; }); bam(m, '[data-hzgluu]'); await cho(); await cho();
    bang('lưu', m.goi.filter(function (x) { return /luu/.test(x[0]); }), [['giay_bep_zalo.luu_nhom', { ks: '["b","a"]' }]]);
  });
  await ca('Máy đã tự gửi: hiện hai tin mới nhất, bấm xem hết; câu sắp tự gửi có chip riêng; người khác không thấy', async function () {
    var g = [1, 2, 3].map(function (i) { return { luc: '2026-12-30 0' + (9 - i) + ':00', ten: 'Người ' + i, chu: 'Đáp ' + i }; });
    var m = dungMoi({ 'zalo_gd.cho_man': man([cuoc(1, { muc: 'tra_loi', tu: 1 })], { da_gui: g, nv: 2, hen: [hen(1, { tt: 'Đã duyệt', tu: 1 })] }) }); await m.g.hzlTai();
    var c = chu(m.khoi); bang('thu gọn', [c.indexOf('Đáp 2') > 0, c.indexOf('Đáp 3') > 0, c.split('Sắp tự gửi').length - 1], [true, false, 2]);
    m.g.hzlHet2 = 1; m.g.hzlVe(); dung('xem hết', chu(m.khoi).indexOf('Đáp 3') > 0);
    m = dungMoi({ 'zalo_gd.cho_man': null }); await m.g.hzlTai(); bang('trống', chu(m.khoi), '');
  });
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
