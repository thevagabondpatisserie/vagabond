/* Ca kiểm HÀNH VI v1250: màn Bình luận trong Madeleine (97-hop-thu.js), khối Tuần này nên đăng (75-bai-dang.js).
 *
 * Nạp THẬT khối mã của hai tệp với khung màn giả, máy chủ giả, dữ liệu giả. Kiểm: địa chỉ từ chuông, bộ lọc,
 * chip từng dòng, chữ khách không thành mã trang, bấm Gửi phải xác nhận và gửi đúng câu đang thấy kèm lời khách
 * đang đọc, câu đang gõ không bị đè, bật Tự gửi phải xác nhận, vai thường không thấy nút đổi mức.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/cham_kenh_1240.js
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }
function bo(s) { return s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&'); }
function ham(s, ten) { var m = s.match(new RegExp('^(?:async )?function ' + ten + '\\([\\s\\S]*?\\n?\\}\\n', 'm')); if (!m) throw new Error('Không thấy ' + ten); return m[0]; }

function khung(html) {
  var vf = { innerHTML: '', style: {}, onclick: null }, k = { isConnected: true, con: {}, _h: '', vf: vf, parentNode: { querySelector: function (s) { return s === '.vf' ? vf : null; } } };
  Object.defineProperty(k, 'innerHTML', { get: function () { return k._h; }, set: function (v) {
    k._h = v; k.con = {};
    ['blChu', 'blThan', 'blGhi', 'blDs', 'blLoc', 'blTim', 'blMuc'].forEach(function (id) {
      if (v.indexOf('id="' + id + '"') < 0) return;
      var m = id === 'blChu' ? v.match(/<textarea[^>]*>([\s\S]*?)<\/textarea>/) : null;
      k.con[id] = { value: m ? bo(m[1]) : '', innerHTML: '', textContent: '', querySelector: function () { return null; } };
    });
  } });
  k.querySelector = function (s) { return k.con[s.replace('#', '')] || null; };
  k.innerHTML = html;
  return k;
}
function moi(traLoi, dongY, search) {
  var ra = { toast: [], go: [], api: [], hoi: [], back: 0, k: null };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object, Number: Number, URLSearchParams: URLSearchParams,
    location: { pathname: '/bep/chat-tu-van-khach', search: search || '' }, window: {},
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    money: function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
    errMsg: function (e) { return (e && e.message) || 'Lỗi'; },
    frame: function (t, html) { if (ra.k) ra.k.isConnected = false; ra.t = t; ra.k = khung(html); return ra.k; },
    toast: function (m) { ra.toast.push(m); }, back: function () { ra.back++; }, go: function (f) { ra.go.push(f); return f(); },
    dggLuc: function (s) { return s || ''; }, bdLucChu: function (s) { return s; }, bdAvatar: function (k) { return '[' + k + ']'; }, hasRole: function () { return false; },
    api: function (m, a) { m = m.replace('vagabond.binh_luan.', ''); ra.api.push([m, a]); return Promise.resolve().then(function () { return traLoi(m, a); }); },
    hoiCo: function (t, than) { ra.hoi.push(than); return typeof dongY === 'function' ? dongY() : Promise.resolve(dongY !== false); },
    document: { querySelector: function () { return null; }, activeElement: null },
    setTimeout: function (f) { ra.hen = f; return 0; }, clearTimeout: function () {}, navigator: {}, localStorage: { getItem: function () { return ''; }, setItem: function () {} }
  };
  g.VGB_SO_VE = 0; vm.createContext(g);
  vm.runInContext(doc('01-khung-app.js').match(/function vgbManNay\(man\) \{[\s\S]*?\n\}/)[0], g);
  vm.runInContext(doc('01-khung-app.js').match(/function vgbMoTuDiaChi\([\s\S]*?\n\}\n/)[0] + ham(doc('02-trang-chu.js'), 'vgbBoBep'), g);
  require('./loc_gon_that.js')(g);
  vm.runInContext(doc('87-cham-cong.js'), g);
  var s = doc('97-hop-thu.js'), i = s.indexOf('/* ===== v1250 Bình luận');
  if (i < 0) throw new Error('Không thấy khối Bình luận');
  vm.runInContext(s.slice(i), g, { filename: '97-hop-thu.js (Bình luận)' });
  ['htkChu', 'htkNgay', 'htkLuc', 'htkTt'].forEach(function (x) { vm.runInContext(ham(s, x), g); });
  g.htkCss = g.blCss = function () {}; g.htkIc = function () { return ''; }; g.anhMon = function (u) { return '[' + (u || '') + ']'; };
  vm.runInContext(ham(doc('75-bai-dang.js'), 'kmkTuan') + ham(doc('75-bai-dang.js'), 'kmkHoi'), g);
  return g;
}
function bam(g, attr, gt) {
  var el = { getAttribute: function () { return gt || ''; }, disabled: false, textContent: '', closest: function () { return null; } };
  return g.ra.k.onclick({ target: { closest: function (s) { return s === '[' + attr + ']' ? el : null; } } });
}
var ket = { dat: 0, hong: 0 }, chuoi = Promise.resolve();
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, f) { chuoi = chuoi.then(f).then(function () { ket.dat++; console.log('  DAT   ' + ten); }, function (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }); }
var nho = function () { return new Promise(function (r) { setImmediate(r); }); };
var dong = function (o) { return Object.assign({ name: 'BL-000001', trang_thai: 'Chưa trả lời', mau: 'r', loai: 'Hỏi', kenh: 'fb', chu_bai: 'Hộp Tết', ten: 'Khách <b>A</b>', noi_dung: 'Giá <script>x</script>?', luc: '2026-12-30 08:00:00',
  link: 'https://vi-du.test/1', link_bai: '', nhap: 'Câu soạn sẵn', nhap_boi: 'Máy soạn', giu_vi: '', tra_loi: '', tra_loi_luc: '', nguoi_gui: '', loi: '', sdt: 0, may_gui: 0 }, o); };
var muc = function (m) { return ['fb', 'ig', 'th'].map(function (k) { return { k: k, ten: { fb: 'Facebook', ig: 'Instagram', th: 'Threads' }[k], muc: m || 'soan', boi: '', luc: '' }; }); };
var kq = function (o) { return Object.assign({ dong: [dong()], tong: 1, con_nua: 0, dem_tt: [{ t: 'Chưa trả lời', so: 34 }, { t: 'Đã trả lời', so: 6 }], dem_kenh: [{ t: 'fb', ten: 'Facebook', so: 1 }], dem_loai: [{ t: 'Hỏi', so: 1 }],
  luc: '2026-12-30 08:30:00', loi: [], muc: muc(), doi_muc: 0 }, o); };
var goi = function (g, m) { return g.ra.api.filter(function (x) { return x[0] === m; }); };

ca('chuông mở thẳng đúng chỗ, một lần; địa chỉ lạ thì vào Madeleine như thường', async function () {
  var g = moi(function (m) { return m === 'xem' ? dong() : kq(); }, true, '?mo=BL-000001');
  dung('đi', g.blMoLink() === true); await nho(); await nho();
  dung('mở đúng bình luận', goi(g, 'xem')[0][1].ten === 'BL-000001');
  dung('lần sau không đi nữa', g.blMoLink() === false);
  g = moi(function () { return kq(); }, true, '?mo=binh-luan'); g.blMoLink(); await nho();
  dung('danh sách', goi(g, 'danh_sach').length === 1);
  dung('mã lạ', moi(function () { return kq(); }, true, '?mo=HT-1').blMoLink() === false && moi(function () { return kq(); }).blMoLink() === false);
});
ca('danh sách: mặc định Chưa trả lời, bộ lọc có đếm, chip từng dòng, chữ khách không thành mã trang', async function () {
  var g = moi(function () { return kq({ dong: [dong({ sdt: 1, giu_vi: 'Câu có link lạ' })] }); });
  await g.scrBinhLuan();
  var s = g.ra.k.innerHTML;
  dung('đọc một lần', g.ra.api.length === 1 && g.ra.api[0][1].tt === 'Chưa trả lời' && g.ra.api[0][1].khoang === '7_ngay');
  dung('bốn bộ lọc', ['Trạng thái', 'Kênh', 'Loại', 'Khoảng ngày'].every(function (x) { return s.indexOf(x) >= 0; }));
  dung('đếm, nhãn cần đọc, nhãn lộ số điện thoại', s.indexOf('34') >= 0 && s.indexOf('Cần bạn đọc') >= 0 && s.indexOf('Lộ số điện thoại') >= 0);
  dung('thoát chữ khách', s.indexOf('<script>') < 0 && s.indexOf('Khách <b>') < 0);
  await bam(g, 'data-blkenh', 'fb');
  dung('lọc xuống máy chủ', g.ra.api[1][1].kenh === 'fb');
});
ca('ba trạng thái phụ: hết việc, chưa đọc lượt nào, lỗi có Thử lại; kênh hỏng thì nói rõ kênh', async function () {
  var g = moi(function () { return kq({ dong: [] }); }); await g.scrBinhLuan();
  dung('hết việc', g.ra.k.innerHTML.indexOf('Không còn bình luận nào chờ trả lời') >= 0);
  g = moi(function () { return kq({ dong: [], luc: '', loi: ['Threads chưa cho đọc: thiếu quyền <x>'] }); }); await g.scrBinhLuan();
  dung('chưa đọc, có lỗi', g.ra.k.innerHTML.indexOf('chưa đọc lượt nào') >= 0 && g.ra.k.innerHTML.indexOf('thiếu quyền &lt;x&gt;') >= 0);
  g = moi(function () { throw new Error('Mất mạng'); }); await g.scrBinhLuan();
  dung('thử lại', g.ra.k.innerHTML.indexOf('data-blthu') >= 0);
});
ca('bấm Gửi: hỏi trước; không đồng ý thì không gửi và mở khoá ô; đồng ý thì gửi đúng câu, kèm lời khách đang đọc', async function () {
  var g = moi(function () { return dong(); }, false);
  await g.scrBlMo('BL-000001', dong()); await bam(g, 'data-blgui');
  dung('không gửi', !goi(g, 'gui').length && g.ra.hoi.length === 1 && g.ra.k.con.blChu.readOnly === false);
  g = moi(function (m) { return m === 'gui' ? { ok: 1, bao: 'Đã trả lời trên Facebook.', dong: dong() } : dong(); });
  await g.scrBlMo('BL-000001', dong());
  dung('nút ở thanh đáy, bấm được', g.ra.k.vf.innerHTML.indexOf('Gửi lên Facebook') > 0 && g.ra.k.vf.onclick === g.ra.k.onclick);
  g.ra.k.con.blChu.value = 'Gọi 0900 000 000'; await bam(g, 'data-blgui');
  var c = goi(g, 'gui');
  dung('một lần, đúng câu, đúng lời khách', c.length === 1 && c[0][1].chu === 'Gọi 0900 000 000' && c[0][1].thay === dong().noi_dung);
  dung('nhắc số điện thoại, lùi về', g.ra.hoi[0].indexOf('số điện thoại') >= 0 && g.ra.back === 1);
  g.ra.k.con.blChu.value = ' '; await bam(g, 'data-blgui');
  dung('câu trống không gửi', goi(g, 'gui').length === 1);
});
ca('bấm Gửi hai lần liền thì chỉ một lệnh; mất mạng thì hỏi lại trạng thái và khoá nút', async function () {
  var tha, g = moi(function (m) { return m === 'gui' ? new Promise(function (r) { tha = r; }) : dong(); });
  await g.scrBlMo('BL-000001', dong());
  var a = bam(g, 'data-blgui'), b = bam(g, 'data-blgui'); await nho(); await nho();
  dung('một lệnh', goi(g, 'gui').length === 1 && g.ra.hoi.length === 1); tha({ ok: 1, bao: 'x', dong: dong() }); await a; await b;
  var gui = 0;
  g = moi(function (m) { if (m === 'gui') { gui = 1; throw new Error('Mất kết nối lúc gửi.'); } return gui ? dong({ trang_thai: 'Đang gửi', tra_loi: 'Câu soạn sẵn', nhap: '' }) : dong(); });
  await g.scrBlMo('BL-000001', dong()); await bam(g, 'data-blgui');
  dung('hết ô, hết nút gửi ở thanh đáy', !g.ra.k.con.blChu && g.ra.k.vf.innerHTML === '' && g.ra.k.vf.style.display === 'none' && g.ra.k.innerHTML.indexOf('Đừng gửi lại') >= 0);
});
ca('đang gõ mà bản mới về: giữ chữ; gõ trong lúc AI soạn: giữ chữ và lưu; không gõ thì nhận câu AI', async function () {
  var tha, g = moi(function () { return new Promise(function (r) { tha = r; }); }), p = g.scrBlMo('BL-000001', dong()); await nho();
  var o = g.ra.k.con.blChu; o.value = 'Tôi đang gõ'; o.oninput(); tha(dong({ nhap: 'Câu khác', loi: 'Lỗi mới' })); await p;
  dung('giữ ô', g.ra.k.con.blChu === o && o.value === 'Tôi đang gõ' && g.ra.k.con.blThan.innerHTML.indexOf('Lỗi mới') >= 0);
  g = moi(function (m) { return m === 'soan' ? new Promise(function (r) { tha = r; }) : dong(); });
  await g.scrBlMo('BL-000001', dong()); p = bam(g, 'data-blsoan'); await nho(); await nho();
  await bam(g, 'data-blgui'); dung('đang soạn thì chưa gửi', !g.ra.hoi.length);
  o = g.ra.k.con.blChu; o.value = 'Chữ gõ lúc chờ'; o.oninput(); tha({ dong: dong({ nhap: 'Câu AI mới' }) }); await p; await nho();
  dung('giữ chữ, lưu lại', o.value === 'Chữ gõ lúc chờ' && goi(g, 'luu_nhap').pop()[1].chu === 'Chữ gõ lúc chờ');
  p = bam(g, 'data-blsoan'); await nho(); await nho(); tha({ dong: dong({ nhap: 'Câu AI mới' }) }); await p;
  dung('nhận câu AI', g.ra.k.con.blChu.value === 'Câu AI mới');
});
ca('đã trả lời hay đã gỡ thì hết ô; không cần trả lời thì lùi về, mở lại được', async function () {
  for (var tt of ['Đã trả lời', 'Đã gỡ', 'Đang gửi']) {
    var g = moi(function () { return dong({ trang_thai: tt, nhap: '', tra_loi: 'x' }); }); await g.scrBlMo('BL-000001');
    dung(tt, !g.ra.k.con.blChu && g.ra.k.vf.innerHTML === '');
  }
  g = moi(function (m) { return m === 'khong_can' ? { dong: dong({ trang_thai: 'Không cần trả lời' }) } : dong(); });
  await g.scrBlMo('BL-000001', dong()); await bam(g, 'data-blkhong');
  dung('đánh dấu', goi(g, 'khong_can')[0][1].mo_lai === 0 && g.ra.back === 1);
});
ca('Tự gửi: vai thường chỉ xem; giám đốc bật phải xác nhận, tắt thì tắt ngay', async function () {
  var tra = function (m0, doi) { return function (m, a) { return m === 'dat_muc' ? Object.assign(muc()[0], { muc: a.muc, boi: 'GĐ Mẫu', luc: '2026-12-30 09:00:00' }) : kq({ muc: muc(m0), doi_muc: doi }); }; };
  var g = moi(tra('soan', 0)); await g.scrBinhLuan(); await bam(g, 'data-blmucmo');
  dung('không nút', g.ra.k.con.blMuc.innerHTML.indexOf('data-blmuc=') < 0 && g.ra.k.con.blMuc.innerHTML.indexOf('Chỉ soạn') >= 0);
  g = moi(tra('soan', 1), false); await g.scrBinhLuan(); await bam(g, 'data-blmuc', 'fb:gui');
  dung('không đồng ý thì không bật', g.ra.hoi.length === 1 && !goi(g, 'dat_muc').length);
  g = moi(tra('soan', 1)); await g.scrBinhLuan(); await bam(g, 'data-blmuc', 'fb:gui');
  dung('bật', goi(g, 'dat_muc')[0][1].muc === 'gui' && g.ra.k.con.blMuc.innerHTML.indexOf('Đang bật ở Facebook') >= 0);
  await bam(g, 'data-blmuc', 'fb:tat');
  dung('tắt khỏi hỏi', g.ra.hoi.length === 1 && goi(g, 'dat_muc')[1][1].muc === 'tat');
});
ca('gõ tìm: chỉ thay danh sách và chip, ô đang gõ giữ nguyên', async function () {
  var g = moi(function () { return kq(); }); await g.scrBinhLuan();
  var k = g.ra.k, o = k.con.blTim; o.value = 'hộp'; o.oninput(); g.ra.hen(); await nho(); await nho();
  dung('tìm', g.ra.api[1][1].tim === 'hộp' && g.ra.k === k && k.con.blTim === o && k.con.blLoc.innerHTML.indexOf('data-bltt') >= 0);
});
ca('Tuần này nên đăng: có lý do, giờ, một nút; đã có bài thì Mở bài; chưa có đề xuất thì không hiện', async function () {
  var g = moi(function () { return kq(); });
  dung('trống', g.kmkTuan(null) === '' && g.kmkTuan({ y: [], ket_luan: '' }) === '');
  var s = g.kmkTuan({ ket_luan: 'Chưa đủ số', y: [{ k: 't1', ten: 'Bánh <A>', mo: 'Còn 5 phần', hen: '2026-12-31 19:30', kenh: ['fb', 'th'] }, { k: 't2', ten: 'B', mo: 'x', hen: '', kenh: [], viet: 'BD-1' }] });
  dung('nút, chữ', s.indexOf('data-kmkyv="t1">Viết bài') > 0 && s.indexOf('data-kmkyv="t2">Mở bài') > 0 && s.indexOf('Bánh &lt;A&gt;') > 0 && s.indexOf('Chưa đủ số') > 0);
});
ca('v1364 Khách đang hỏi trong chat: món có ảnh, câu hỏi không ảnh, một nút; không có ý thì không hiện', async function () {
  var g = moi(function () { return kq(); });
  dung('trống', g.kmkHoi(null) === '' && g.kmkHoi({ y: [] }) === '' && g.kmkHoi({ hoi: [] }) === '');
  var s = g.kmkHoi({ hoi: [{ k: 't1', loai: 'mon', ten: 'Bánh <A>', anh: '/a.jpg', mo: '9 khách hỏi', cach: 'Nói giá', hen: '2027-01-05 19:30' }, { k: 't2', loai: 'cau', ten: 'Cỡ nào', mo: 'x', cach: 'y', hen: '', viet: 'BD-1' }] });
  dung('nút, chữ', s.indexOf('data-kmkyv="t1">Viết bài') > 0 && s.indexOf('data-kmkyv="t2">Mở bài') > 0 && s.indexOf('Bánh &lt;A&gt;') > 0 && s.indexOf('9 khách hỏi') > 0);
  dung('ảnh chỉ ở món', s.split('[/a.jpg]').length === 2 && s.indexOf('[]') < 0);
});
chuoi.then(function () { console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong'); process.exit(ket.hong ? 1 : 0); });
