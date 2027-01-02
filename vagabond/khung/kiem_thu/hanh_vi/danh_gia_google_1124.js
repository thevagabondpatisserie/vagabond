/* Ca kiểm HÀNH VI v1127: màn Đánh giá Google (58-crm.js).
 *
 * Nạp THẬT 87-cham-cong.js và 58-crm.js với khung màn giả, máy chủ giả, dữ liệu giả. Kiểm: bộ lọc gom một
 * hàng, chip từng dòng, ba trạng thái phụ, ai thấy nút Kết nối Google, bấm Gửi mới gửi và phải xác nhận,
 * câu đang gõ không bị câu máy chủ trả muộn đè, chữ khách viết không thành mã trang.
 *
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/danh_gia_google_1124.js
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var GOC = path.resolve(__dirname, '..', '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'vagabond', 'public', 'js', 'bep', t), 'utf8'); }
function bo(s) { return s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&'); }

/* Khung màn giả: giữ HTML; ô soạn và hai vùng con là đối tượng riêng, dựng lại mỗi lần gán cả khung. */
function khung(html) {
  var k = { isConnected: true, con: {}, _h: '' };
  Object.defineProperty(k, 'innerHTML', { get: function () { return k._h; }, set: function (v) {
    k._h = v; k.con = {};
    ['dggChu', 'dggThan', 'dggGhi', 'dggDs', 'dggLoc', 'dggTim', 'dggMuc'].forEach(function (id) {
      if (v.indexOf('id="' + id + '"') < 0) return;
      var m = id === 'dggChu' ? v.match(/<textarea[^>]*>([\s\S]*?)<\/textarea>/) : null;
      k.con[id] = { value: m ? bo(m[1]) : '', innerHTML: '', textContent: '', querySelector: function () { return null; } };
    });
  } });
  k.querySelector = function (s) { return k.con[s.replace('#', '')] || null; };
  k.innerHTML = html;
  return k;
}
function moi(traLoi, dongY) {
  var ra = { toast: [], go: [], api: [], hoi: [], back: 0, k: null };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, Object: Object, Number: Number, URLSearchParams: URLSearchParams,
    location: { pathname: '/danh-gia-google', search: '', href: '' }, window: {}, S: { user: 'nv@vi-du.test' },
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    money: function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); },
    errMsg: function (e) { return (e && e.message) || 'Lỗi'; },
    hasRole: function () { return false; }, bdBaoKetNoiGg: function () {},
    posChipNut: function (attr, chu) { return '<button ' + attr + '>' + g.h(chu) + '</button>'; },
    frame: function (t, html) { if (ra.k) ra.k.isConnected = false; ra.t = t; ra.k = khung(html); return ra.k; },
    toast: function (m) { ra.toast.push(m); }, back: function () { ra.back++; },
    go: function (f) { ra.go.push(f); return f(); },
    api: function (m, a) { ra.api.push([m.replace('vagabond.danh_gia_google.', ''), a]); return Promise.resolve().then(function () { return traLoi(m.replace('vagabond.danh_gia_google.', ''), a); }); },
    hoiCo: function (t, than) { ra.hoi.push(than); if (typeof dongY === 'function') return dongY(); return Promise.resolve(dongY !== false); },
    hopKhung: function () { return {}; }, hoiChon: function () { return Promise.resolve(null); }, rndXemAnh: function () {},
    document: { querySelector: function () { return null; }, getElementById: function () { return null; }, activeElement: null },
    setTimeout: function (f) { ra.hen = f; return 0; }, clearTimeout: function () {}, navigator: {}, localStorage: { getItem: function () { return ''; }, setItem: function () {} }
  };
  g.VGB_SO_VE = 0; vm.createContext(g);
  vm.runInContext(doc('01-khung-app.js').match(/function vgbManNay\(man\) \{[\s\S]*?\n\}/)[0], g);
  require('./loc_gon_that.js')(g);
  vm.runInContext(doc('87-cham-cong.js'), g, { filename: '87-cham-cong.js' });
  vm.runInContext(doc('58-crm.js'), g, { filename: '58-crm.js' });
  return g;
}
function bam(g, attr, gt) {
  var el = { getAttribute: function () { return gt || ''; }, disabled: false, textContent: '', closest: function () { return null; } };
  return g.ra.k.onclick({ target: { closest: function (s) { return s === '[' + attr + ']' ? el : null; } } });
}
var ket = { dat: 0, hong: 0 }, chuoi = Promise.resolve();
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function ca(ten, ham) {
  chuoi = chuoi.then(ham).then(function () { ket.dat++; console.log('  DAT   ' + ten); }, function (e) { ket.hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); });
}
var nho = function () { return new Promise(function (r) { setImmediate(r); }); };

function dong(them) {
  var x = { name: 'DGG-1', trang_thai: 'Chưa trả lời', mau: 'r', sao: 2, ten_khach: 'Khách <b>Mẫu', ten_dia_diem: '9 Phố Mẫu', noi_dung: 'Bánh <script>x</script> khô', ban_dich: '', anh: [],
    tao_luc: '2026-12-27 09:00:00', sua_luc: '2026-12-27 09:00:00', tra_loi: '', tra_loi_luc: '', ly_do_tu_choi: '', nhap: 'Câu soạn sẵn', nhap_boi: 'AI', nguoi_gui: '', khach_sua: 0, link: '' };
  for (var k in (them || {})) x[k] = them[k];
  return x;
}
function kq(them) {
  var x = { noi: 1, da_doc: 1, quan_tri: 0, loi: '', luc: '2026-12-27 09:11:00', ho_so: [{ ten: '9 Phố Mẫu', tb: 4.66, tong: 1234 }], dong: [dong()], con_nua: 0,
    dem_tt: [{ t: 'Chưa trả lời', so: 1 }, { t: 'Đã trả lời', so: 6 }], dem_sao: [5, 4, 3, 2, 1].map(function (s) { return { t: s, so: s === 2 ? 1 : 0 }; }), dem_cua_hang: [{ t: '9 Phố Mẫu', so: 1 }] };
  for (var k in (them || {})) x[k] = them[k];
  return x;
}

ca('ảnh khách hiện ngay trên dòng: tối đa bốn ảnh, còn lại ghi số, không ảnh thì không có hàng ảnh', async function () {
  var u = function (n) { var r = []; for (var i = 1; i <= n; i++) r.push('https://anh.vi-du.test/' + i + '.jpg?a=1&b="' + i); return r; };
  var g = moi(function () { return {}; });
  var sau = g.dggDongHtml(dong({ anh: u(6) }), 0), hai = g.dggDongHtml(dong({ anh: u(2) }), 0), khong = g.dggDongHtml(dong(), 0);
  dung('6 ảnh phải hiện 4', (sau.match(/<img /g) || []).length === 4 && sau.indexOf('>+2<') > 0 && sau.indexOf('Khách gửi 6 ảnh') > 0);
  dung('2 ảnh hiện đủ 2, không ghi số dư', (hai.match(/<img /g) || []).length === 2 && !/>\+\d/.test(hai));
  dung('không ảnh thì không có hàng ảnh', khong.indexOf('<img') < 0 && khong.indexOf('Khách gửi') < 0);
  dung('link ảnh không thoát ra mã trang', sau.indexOf('b="1') < 0 && sau.indexOf('&quot;1') > 0);
});

ca('mở màn: chỉ gọi hàm đọc, mặc định Chưa trả lời, bộ lọc có đếm, chip từng dòng, chữ khách không thành mã trang', async function () {
  var g = moi(function () { return kq(); });
  await g.scrDanhGiaGoogle();
  var s = g.ra.k.innerHTML;
  dung('một lời đọc', g.ra.api.length === 1 && g.ra.api[0][0] === 'danh_sach' && g.ra.api[0][1].tt === 'Chưa trả lời');
  dung('bốn bộ lọc', ['Trạng thái', 'Số sao', 'Cửa hàng', 'Khoảng ngày'].every(function (x) { return s.indexOf(x) >= 0; }));
  dung('đếm', /Chưa trả lời[^<]*1/.test(s) || s.indexOf('Chưa trả lời 1') >= 0);
  dung('điểm của Google', s.indexOf('4,7') >= 0 && s.indexOf('1.234 đánh giá') >= 0);
  dung('nói đã soạn sẵn', s.indexOf('Đã soạn sẵn câu trả lời') >= 0);
  dung('đã thoát chữ khách', s.indexOf('<script>') < 0 && s.indexOf('Khách <b>') < 0);
  dung('không có nút nối', s.indexOf('data-dggnoi') < 0);
});
ca('chưa nối Google: quản trị thấy nút Kết nối, người khác thấy câu nhờ ai; nối thì về lại màn này', async function () {
  var g = moi(function () { return kq({ noi: 0, da_doc: 0, dong: [] }); });
  await g.scrDanhGiaGoogle();
  dung('không nút', g.ra.k.innerHTML.indexOf('data-dggnoi') < 0 && g.ra.k.innerHTML.indexOf('Quản trị hệ thống mở màn này') >= 0);
  g = moi(function (m) { return m === 'vagabond.mxh.gg_bat_dau' ? { url: 'https://vi-du.test/noi' } : kq({ noi: 0, da_doc: 0, quan_tri: 1, dong: [] }); });
  await g.scrDanhGiaGoogle();
  await bam(g, 'data-dggnoi');
  var c = g.ra.api[g.ra.api.length - 1];
  dung('nối và về đúng màn', c[0] === 'vagabond.mxh.gg_bat_dau' && c[1].ve === 'danh_gia' && g.location.href === 'https://vi-du.test/noi');
});
ca('trả lời hết thì nói đã xong; lỗi máy chủ thì có Thử lại; lọc gửi đúng xuống máy chủ', async function () {
  var g = moi(function () { return kq({ dong: [] }); });
  await g.scrDanhGiaGoogle();
  dung('hết việc', g.ra.k.innerHTML.indexOf('Đã trả lời hết đánh giá') >= 0);
  await bam(g, 'data-dggsao', '1');
  dung('lọc sao', g.ra.api[1][1].sao === '1' && g.ra.api[1][1].tt === 'Chưa trả lời');
  g = moi(function () { throw new Error('Mất mạng'); });
  await g.scrDanhGiaGoogle();
  dung('thử lại', g.ra.k.innerHTML.indexOf('data-dggthu') >= 0 && g.ra.k.innerHTML.indexOf('Mất mạng') >= 0);
});
ca('đổi lọc hay sang màn khác khi đang tải: lời đáp cũ không vẽ đè', async function () {
  var tha = [], g = moi(function () { return new Promise(function (r) { tha.push(r); }); });
  var a = g.scrDanhGiaGoogle(), b = g.scrDanhGiaGoogle();
  await nho();
  tha[1](kq({ dong: [dong({ ten_khach: 'Bản mới' })] })); await b;
  tha[0](kq({ dong: [dong({ ten_khach: 'Bản cũ' })] })); await a;
  dung('giữ bản mới', g.ra.k.innerHTML.indexOf('Bản mới') >= 0 && g.ra.k.innerHTML.indexOf('Bản cũ') < 0);
  var c = g.scrDanhGiaGoogle(); await nho();
  g.VGB_SO_VE++; var khac = g.frame('Màn khác', 'x');
  tha[2](kq()); await c;
  dung('không vẽ đè màn khác', g.ra.k === khac);
});
ca('mở một đánh giá: câu soạn sẵn nằm trong ô; chỉ đọc, không gửi gì', async function () {
  var g = moi(function () { return dong(); });
  await g.scrDggMo('DGG-1', dong());
  dung('chỉ xem', g.ra.api.length === 1 && g.ra.api[0][0] === 'xem');
  dung('câu soạn sẵn', g.ra.k.con.dggChu.value === 'Câu soạn sẵn');
});
ca('bấm Gửi: hỏi lại trước; không đồng ý thì không gửi; đồng ý thì gửi đúng câu đang thấy rồi lùi về', async function () {
  var g = moi(function () { return dong(); }, false);
  await g.scrDggMo('DGG-1', dong());
  await bam(g, 'data-dgggui');
  dung('không gửi', !g.ra.api.some(function (x) { return x[0] === 'gui'; }) && g.ra.hoi.length === 1);
  g = moi(function (m) { return m === 'gui' ? { ok: 1, bao: 'Đã trả lời trên Google.', dong: dong() } : dong(); });
  await g.scrDggMo('DGG-1', dong());
  g.ra.k.con.dggChu.value = 'Gọi 0900 000 000 giúp chúng tôi';
  await bam(g, 'data-dgggui');
  var c = g.ra.api.filter(function (x) { return x[0] === 'gui'; });
  dung('gửi một lần đúng câu', c.length === 1 && c[0][1].chu === 'Gọi 0900 000 000 giúp chúng tôi' && c[0][1].thay === '');
  dung('nhắc số điện thoại', g.ra.hoi[0].indexOf('số điện thoại') >= 0);
  dung('lùi về', g.ra.back === 1);
  g.ra.k.con.dggChu.value = '  ';
  await bam(g, 'data-dgggui');
  dung('câu trống không gửi', g.ra.api.filter(function (x) { return x[0] === 'gui'; }).length === 1);
});
ca('đang gõ mà bản mới từ Google về: giữ chữ đang gõ, vẫn hiện câu người khác vừa trả lời', async function () {
  var tha, g = moi(function () { return new Promise(function (r) { tha = r; }); });
  var p = g.scrDggMo('DGG-1', dong());
  await nho();
  var o = g.ra.k.con.dggChu; o.value = 'Tôi đang gõ'; o.oninput();
  tha(dong({ trang_thai: 'Đã trả lời', mau: 'g', tra_loi: 'Câu người khác', tra_loi_luc: '2026-12-27 10:00:00', nhap: '' }));
  await p;
  dung('giữ ô', g.ra.k.con.dggChu === o && o.value === 'Tôi đang gõ');
  dung('hiện câu mới', g.ra.k.con.dggThan.innerHTML.indexOf('Câu người khác') >= 0);
});
ca('gõ thêm trong lúc chờ AI soạn: giữ chữ người gõ và lưu lại; không gõ gì thì nhận câu AI', async function () {
  var tha, g = moi(function (m) { return m === 'soan' ? new Promise(function (r) { tha = r; }) : dong(); });
  await g.scrDggMo('DGG-1', dong());
  var p = bam(g, 'data-dggsoan'); await nho();
  var o = g.ra.k.con.dggChu; o.value = 'Chữ gõ lúc chờ'; o.oninput();
  tha({ nhap: 'Câu AI mới', nhap_boi: 'AI' }); await p; await nho();
  dung('giữ chữ', o.value === 'Chữ gõ lúc chờ');
  var c = g.ra.api[g.ra.api.length - 1];
  dung('lưu lại chữ người gõ', c[0] === 'luu_nhap' && c[1].chu === 'Chữ gõ lúc chờ');
  p = bam(g, 'data-dggsoan'); await nho(); await nho();
  tha({ nhap: 'Câu AI mới', nhap_boi: 'AI' }); await p;
  dung('nhận câu AI', o.value === 'Câu AI mới');
});
ca('AI đang soạn thì không gửi được; đang hỏi lại thì không soạn được, bản mới về cũng không đổi câu sẽ gửi (Codex #1105 vòng 2)', async function () {
  var tha, g = moi(function (m) { return m === 'soan' ? new Promise(function (r) { tha = r; }) : m === 'gui' ? { ok: 1, bao: 'x', dong: dong() } : dong(); });
  await g.scrDggMo('DGG-1', dong());
  var dem = function (gg, m) { return gg.ra.api.filter(function (x) { return x[0] === m; }).length; };
  var p = bam(g, 'data-dggsoan'); await nho();
  await bam(g, 'data-dgggui');
  dung('đang soạn: không hỏi, không gửi', !g.ra.hoi.length && !dem(g, 'gui'));
  tha({ nhap: 'Câu AI mới', nhap_boi: 'AI' }); await p;
  await bam(g, 'data-dgggui');
  dung('soạn xong thì gửi đúng câu đang thấy', g.ra.api[g.ra.api.length - 1][1].chu === 'Câu AI mới');
  var thaHoi, thaXem;
  g = moi(function (m) { return m === 'xem' ? new Promise(function (r) { thaXem = r; }) : m === 'gui' ? { ok: 1, bao: 'x', dong: dong() } : dong(); }, function () { return new Promise(function (r) { thaHoi = r; }); });
  var mo = g.scrDggMo('DGG-1', dong()); await nho();
  var o = g.ra.k.con.dggChu; p = bam(g, 'data-dgggui'); await nho();
  dung('ô khoá khi đang hỏi', o.readOnly === true);
  await bam(g, 'data-dggsoan'); await bam(g, 'data-dgggui');
  dung('không soạn, không hỏi lần hai', !dem(g, 'soan') && g.ra.hoi.length === 1);
  thaXem(dong({ nhap: 'Câu khác', trang_thai: 'Đã trả lời', tra_loi: 'Câu người khác', tra_loi_luc: '2026-12-27 10:00:00' })); await mo;
  dung('ô giữ nguyên câu đã xác nhận', g.ra.k.con.dggChu === o && o.value === 'Câu soạn sẵn');
  thaHoi(true); await p;
  var c = g.ra.api[g.ra.api.length - 1];
  dung('gửi đúng câu đã xác nhận, không nhận là đã xem câu mới về', c[0] === 'gui' && c[1].chu === 'Câu soạn sẵn' && c[1].thay === '');
  g = moi(function () { return dong(); }, false);
  await g.scrDggMo('DGG-1', dong()); await bam(g, 'data-dgggui');
  dung('không đồng ý thì mở khoá ô', g.ra.k.con.dggChu.readOnly === false);
  await bam(g, 'data-dgggui');
  dung('bấm lại vẫn hỏi', g.ra.hoi.length === 2);
});
ca('người khác lưu câu khác trong lúc AI soạn: hiện đúng câu đang lưu và nói rõ, không nhận câu AI (Codex #1108)', async function () {
  var g = moi(function (m) { return m === 'soan' ? { giu: 1, bao: 'Vừa có người khác sửa.', dong: dong({ nhap: 'Câu của người khác', nhap_boi: 'Nhân Viên Giả' }) } : dong(); });
  await g.scrDggMo('DGG-1', dong());
  await bam(g, 'data-dggsoan');
  dung('câu đang lưu', g.ra.k.con.dggChu.value === 'Câu của người khác' && g.ra.k.innerHTML.indexOf('Nhân Viên Giả') >= 0);
  dung('nói rõ', g.ra.toast.indexOf('Vừa có người khác sửa.') >= 0);
  await bam(g, 'data-dggsoan');
  dung('bấm Soạn lại được ngay', g.ra.api.filter(function (x) { return x[0] === 'soan'; }).length === 2);
});
ca('lời đọc lúc mở màn về muộn: không thay câu AI vừa soạn, không lùi câu mới hơn; đã gỡ thì vẫn báo gỡ (Codex #1108)', async function () {
  var thu = async function (tra, nut, muon) {
    var tha, g = moi(function (m) { return m === 'xem' ? new Promise(function (r) { tha = r; }) : tra; });
    var mo = g.scrDggMo('DGG-1', dong()); await nho();
    await bam(g, nut); await nho();
    tha(muon); await mo;
    return g.ra;
  };
  var ra = await thu({ nhap: 'Câu AI mới', nhap_boi: 'AI' }, 'data-dggsoan', dong({ khach_sua: 1 }));
  dung('giữ câu AI mới', ra.k.con.dggChu.value === 'Câu AI mới');
  dung('phần trên vẫn theo bản đọc', ra.k.innerHTML.indexOf('Khách sửa đánh giá') >= 0);
  ra = await thu({ giu: 1, bao: 'x', dong: dong({ nhap: 'Câu của người khác' }) }, 'data-dggsoan', dong());
  dung('giữ câu người khác vừa lưu', ra.k.con.dggChu.value === 'Câu của người khác');
  ra = await thu({ ok: 0, da_co: 1, bao: 'x', dong: dong({ tra_loi: 'Câu trên Google' }) }, 'data-dgggui', dong());
  dung('không lùi câu trên Google', ra.k.con.dggThan.innerHTML.indexOf('Câu trên Google') >= 0);
  ra = await thu({ nhap: 'Câu AI mới', nhap_boi: 'AI' }, 'data-dggsoan', dong({ trang_thai: 'Đã gỡ trên Google', noi_dung: '' }));
  dung('đã gỡ thì hết ô', !ra.k.con.dggChu);
});
ca('v1171 tự trả lời: Sales chỉ thấy mức đang bật; giám đốc bật phải xác nhận, tắt thì tắt ngay', async function () {
  var tg = function (muc, doi) { return kq({ tu_gui: { muc: muc, boi: muc === 'tat' ? '' : 'Giám Đốc <b>', luc: '2026-12-28 09:00:00', doi: doi } }); };
  var tra = function (muc, doi) { return function (m, a) { return m === 'dat_tu_gui' ? { muc: a.muc, boi: 'Giám Đốc Mẫu', luc: '2026-12-28 10:00:00' } : tg(muc, doi); }; };
  var goi = function (g) { return g.ra.api.filter(function (x) { return x[0] === 'dat_tu_gui'; }); };
  var g = moi(tra('khen', 0)); await g.scrDanhGiaGoogle();
  dung('thấy mức, không có nút', g.ra.k.innerHTML.indexOf('Đang bật') >= 0 && g.ra.k.innerHTML.indexOf('data-dggmuc') < 0 && g.ra.k.innerHTML.indexOf('Giám Đốc <b>') < 0);
  g = moi(tra('tat', 1), false); await g.scrDanhGiaGoogle(); await bam(g, 'data-dggmuc', 'khen');
  dung('không đồng ý thì không bật', g.ra.hoi.length === 1 && !goi(g).length);
  g = moi(tra('tat', 1)); await g.scrDanhGiaGoogle(); await bam(g, 'data-dggmuc', 'tat');
  dung('bấm mức đang có: không làm gì', !g.ra.hoi.length && !goi(g).length);
  await bam(g, 'data-dggmuc', 'moi');
  dung('xác nhận rồi bật, màn đổi theo', g.ra.hoi.length === 1 && goi(g)[0][1].muc === 'moi' && g.ra.k.con.dggMuc.innerHTML.indexOf('Đang bật') >= 0);
  await bam(g, 'data-dggmuc', 'tat');
  dung('tắt khỏi hỏi', g.ra.hoi.length === 1 && goi(g)[1][1].muc === 'tat' && g.ra.k.con.dggMuc.innerHTML.indexOf('Đang tắt') >= 0);
  g = moi(function () { return kq({ noi: 0, da_doc: 0, dong: [] }); }); await g.scrDanhGiaGoogle();
  dung('chưa nối Google thì chưa hiện', g.ra.k.innerHTML.indexOf('Tự trả lời đánh giá mới') < 0);
});
ca('v1171 câu do người bấm soạn vẫn ghi là AI soạn, không ghi như tên một người', async function () {
  var g = moi(function () { return kq(); });
  dung('AI', g.dggGhi({ nhap: 'x', nhap_boi: 'AI, bấm soạn' }) === g.dggGhi({ nhap: 'x', nhap_boi: 'AI' }));
  dung('câu mẫu', g.dggGhi({ nhap: 'x', nhap_boi: 'Câu mẫu, bấm soạn' }) === g.dggGhi({ nhap: 'x', nhap_boi: 'Câu mẫu' }));
  dung('tên người', g.dggGhi({ nhap: 'x', nhap_boi: 'Aida Mẫu' }).indexOf('Aida Mẫu') >= 0);
});
ca('chữ vừa gõ được lưu xong rồi mới nhờ AI soạn', async function () {
  var tha, g = moi(function (m) { return m === 'luu_nhap' ? new Promise(function (r) { tha = r; }) : m === 'soan' ? { nhap: 'Câu AI', nhap_boi: 'AI' } : dong(); });
  await g.scrDggMo('DGG-1', dong());
  var o = g.ra.k.con.dggChu; o.value = ''; o.oninput();
  var p = bam(g, 'data-dggsoan'); await nho();
  dung('chưa soạn khi chưa lưu xong', !g.ra.api.some(function (x) { return x[0] === 'soan'; }) && tha);
  tha({ ok: 1 }); await p;
  dung('nhận câu AI', o.value === 'Câu AI');
});
ca('gõ tìm: số trên chip đổi theo kết quả, ô đang gõ giữ nguyên (Codex #1108)', async function () {
  var g = moi(function (m, a) { return a.tim ? kq({ dem_tt: [{ t: 'Chưa trả lời', so: 3 }, { t: 'Đã trả lời', so: 4 }] }) : kq({ dem_tt: [{ t: 'Chưa trả lời', so: 34 }, { t: 'Đã trả lời', so: 6 }] }); });
  await g.scrDanhGiaGoogle();
  dung('trước khi tìm', g.ra.k.innerHTML.indexOf('34') >= 0);
  var k = g.ra.k, o = k.con.dggTim; o.value = 'khô'; o.oninput(); g.ra.hen(); await nho(); await nho();
  dung('gửi chữ tìm', g.ra.api[1][1].tim === 'khô');
  var s = k.con.dggLoc.innerHTML;
  dung('chip theo số mới', s.indexOf('data-dggtt') >= 0 && s.indexOf('34') < 0 && />[^<]*3\b/.test(s));
  dung('không vẽ lại màn, ô còn nguyên', g.ra.k === k && k.con.dggTim === o && o.value === 'khô');
});
ca('Google đã có câu khác lúc bấm Gửi: không lùi, hiện câu đó, chữ của mình còn nguyên', async function () {
  var g = moi(function (m) { return m === 'gui' ? { ok: 0, da_co: 1, bao: 'Đã có câu khác.', dong: dong({ trang_thai: 'Đã trả lời', tra_loi: 'Câu người khác', tra_loi_luc: '2026-12-27 10:00:00' }) } : dong(); });
  await g.scrDggMo('DGG-1', dong());
  var o = g.ra.k.con.dggChu; o.value = 'Câu của tôi'; o.oninput();
  await bam(g, 'data-dgggui');
  dung('ở lại', g.ra.back === 0 && g.ra.k.con.dggChu.value === 'Câu của tôi' && g.ra.k.con.dggThan.innerHTML.indexOf('Câu người khác') >= 0);
  await bam(g, 'data-dgggui');
  dung('lần sau báo rõ đã xem câu nào', g.ra.api[g.ra.api.length - 1][1].thay === 'Câu người khác');
});
ca('đánh giá đã gỡ: không còn ô trả lời', async function () {
  var g = moi(function () { return dong({ trang_thai: 'Đã gỡ trên Google', mau: 'x', noi_dung: '', ten_khach: '', nhap: '' }); });
  await g.scrDggMo('DGG-1', dong());
  dung('không ô', !g.ra.k.con.dggChu && g.ra.k.innerHTML.indexOf('data-dgggui') < 0);
});

chuoi.then(function () { console.log('\n' + ket.dat + ' ca dat, ' + ket.hong + ' ca hong'); process.exit(ket.hong ? 1 : 0); });
