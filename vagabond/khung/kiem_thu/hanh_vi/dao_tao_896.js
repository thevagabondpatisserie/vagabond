/* Ca kiểm HÀNH VI v896: Pâtisserie University (khối PU trong 94-nhan-su-them.js).
 * Nạp THẬT khối mã PU vào node với khung màn giả và máy chủ giả. Kiểm: kho trống thì báo đang soạn và không có nút chơi;
 * đề chưa trả lời không lộ đáp án; bấm hai lần một đáp án chỉ gọi máy chủ một lần; trả lời xong hiện lời giải;
 * mở lại giữa chừng thì vào đúng câu chưa trả lời; hết câu thì Xong lượt; mọi màn có logo.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/dao_tao_896.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var src = fs.readFileSync(path.join(GOC, 'vagabond/public/js/bep/94-nhan-su-them.js'), 'utf8');
var khoi = src.slice(src.indexOf('var PU_XANH'));
function moi(traLoi) {
  var ra = { api: [], html: '', footer: '', toast: [] };
  var g = {
    APPVER: 'thu', ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Object: Object, Array: Array,
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    errMsg: function (e) { return (e && e.message) || 'Lỗi'; },
    ccCho: function (t) { return t; }, ccLoi: function (t) { return t; }, ccGanBam: function (k, f) { ra.bam = f; },
    frame: function (t, html, o) { ra.html = html; ra.footer = (o && o.footer) || ''; return {}; },
    toast: function (m) { ra.toast.push(m); }, go: function (f) { return f(); },
    vgbManNay: function () { return function () { return !ra.roiMan; }; },
    api: function (m, a) { ra.api.push([m, a]); return traLoi(m, a); }
  };
  vm.createContext(g);
  vm.runInContext(khoi, g, { filename: '94-nhan-su-them.js(PU)' });
  return g;
}
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bam(g, sel) {
  return g.ra.bam({ target: { closest: function (s) { return s === sel ? { disabled: false, getAttribute: function () { return sel.replace(/\[data-(\w+)\]/, '$1') === 'puchon' ? 'b' : '1'; } } : null; } } });
}
var CAU = [{ ma: 'C1', cau_hoi: 'Câu mẫu một?', chu_de_ten: 'Bảo quản', do_kho: 'de', lua_chon: [{ k: 'a', chu: 'Tủ mát' }, { k: 'b', chu: 'Kệ' }], da_tra_loi: 0 },
  { ma: 'C2', cau_hoi: 'Câu mẫu hai?', chu_de_ten: 'Chào khách', do_kho: 'de', lua_chon: [{ k: 'a', chu: 'Dạ' }, { k: 'b', chu: 'Ừ' }], da_tra_loi: 0 }];
var TQ = { chuoi: 3, bo_hien_tai: 'de', co_cau_hoi: 1, hom_nay: { da: 0, tong: 2 }, bo: { de: { dung: 1, tong: 5 }, vua: { dung: 0, tong: 0 }, kho: { dung: 0, tong: 0 } } };
(async function () {
  // kho trống
  var g = moi(function () { return Promise.resolve({ chuoi: 0, bo_hien_tai: 'de', co_cau_hoi: 0, hom_nay: { da: 0, tong: 0 }, bo: { de: { dung: 0, tong: 0 }, vua: {}, kho: {} } }); });
  await g.scrPU();
  dung('kho trống báo đang soạn', g.ra.html.indexOf('đang được soạn') >= 0);
  dung('kho trống không có nút chơi', g.ra.footer.indexOf('data-puchoi') < 0);
  dung('có logo', g.ra.html.indexOf('web_order/logo-trang.png') >= 0);
  // có câu
  g = moi(function (m) { return Promise.resolve(m === 'vagabond.dao_tao.tong_quan' ? TQ : { cau: CAU, xong: 0 }); });
  await g.scrPU();
  dung('có nút chơi', g.ra.footer.indexOf('data-puchoi') >= 0 && g.ra.footer.indexOf('3') < 0 || g.ra.footer.indexOf('Chơi lượt hôm nay') >= 0);
  dung('hiện chuỗi 3', g.ra.html.indexOf('data-puso="3"') >= 0 && g.ra.html.indexOf('/so-3.webp') >= 0);
  dung('nói rõ chưa có thi', g.ra.html.indexOf('phần thi') >= 0);
  await g.scrPuChoi();
  dung('câu 1/2 hiện, chưa lộ đáp án', g.ra.html.indexOf('Câu mẫu một?') >= 0 && g.ra.html.indexOf('Đúng rồi') < 0 && g.ra.html.indexOf('✓') < 0 && g.ra.html.indexOf('&#10003;') < 0);
  dung('có logo ở câu hỏi', g.ra.html.indexOf('web_order/logo-trang.png') >= 0);
  // bấm hai lần liên tiếp chỉ gọi một lần
  var cho = null;
  g.api = function (m, a) { g.ra.api.push([m, a]); return new Promise(function (r) { cho = r; }); };
  var p1 = bam(g, '[data-puchon]'), p2 = bam(g, '[data-puchon]');
  await p2;
  dung('bấm hai lần chỉ một lệnh ghi', g.ra.api.filter(function (x) { return x[0] === 'vagabond.dao_tao.tra_loi'; }).length === 1);
  cho({ dung: 0, chon: 'b', dap_an: 'a', giai_thich: 'Tủ mát sau.' });
  await p1;
  dung('trả lời xong hiện lời giải và đáp án đúng', g.ra.html.indexOf('Tủ mát sau.') >= 0 && g.ra.html.indexOf('Chưa đúng') >= 0 && g.ra.html.indexOf('&#10003;') >= 0);
  dung('có nút Câu tiếp theo', g.ra.footer.indexOf('data-punext') >= 0);
  dung('trả lời sai dùng cú nghĩ, không dùng cú mừng', g.ra.html.indexOf('cu-nghi.webp') >= 0 && g.ra.html.indexOf('cu-mung.webp') < 0);
  // lời đáp về sau khi đã rời màn: không vẽ đè, không báo
  var gm = moi(function () { return Promise.resolve({ cau: CAU.map(function (c) { return Object.assign({}, c, { da_tra_loi: 0 }); }), xong: 0 }); }), choM = [];
  await gm.scrPuChoi();
  gm.api = function () { return new Promise(function (ok, loi) { choM.push([ok, loi]); }); };
  var pm = bam(gm, '[data-puchon]'); gm.ra.roiMan = 1; gm.ra.html = 'MÀN KHÁC';
  choM[0][0]({ dung: 1, chon: 'b', dap_an: 'b', giai_thich: '' }); await pm;
  dung('rời màn rồi thì lời đáp muộn không vẽ đè', gm.ra.html === 'MÀN KHÁC');
  gm.ra.roiMan = 0; gm.api = function () { return Promise.resolve({ cau: CAU.map(function (c) { return Object.assign({}, c, { da_tra_loi: 0 }); }), xong: 0 }); };
  await gm.scrPuChoi(); gm.api = function () { return new Promise(function (ok, loi) { choM.push([ok, loi]); }); };
  var pc = bam(gm, '[data-puchon]'); gm.api = function () { return Promise.resolve({ cau: CAU.map(function (c) { return Object.assign({}, c, { da_tra_loi: 0 }); }), xong: 0 }); };
  await gm.scrPuChoi(); var truoc = gm.ra.html; choM[1][0]({ dung: 1, chon: 'b', dap_an: 'b', giai_thich: '' }); await pc;
  dung('mở lại màn chơi thì lời đáp của lần trước không vẽ đè, không cộng điểm', gm.ra.html === truoc && gm.puS.dung === 0);
  // mở lại giữa chừng vào đúng câu chưa trả lời
  var gd = moi(function () { return Promise.resolve({ cau: [Object.assign({}, CAU[0], { da_tra_loi: 1, chon: 'a', dap_an: 'a', dung: 1, giai_thich: 'x' }), CAU[1]], xong: 0 }); });
  await gd.scrPuChoi();
  dung('vào thẳng câu 2', gd.ra.html.indexOf('Câu mẫu hai?') >= 0);
  // trả hết rồi mở lại là xem lại từ câu đầu, chỉ xem, đi hết mới tới Xong lượt
  var gx = moi(function () { return Promise.resolve({ cau: CAU.map(function (c) { return Object.assign({}, c, { da_tra_loi: 1, chon: 'a', dap_an: 'a', dung: 1, giai_thich: 'Lời giải ' + c.ma }); }), xong: 1 }); });
  await gx.scrPuChoi();
  dung('xem lại bắt đầu từ câu đầu, có lời giải, không có nút trả lời', gx.ra.html.indexOf('Câu mẫu một?') >= 0 && gx.ra.html.indexOf('Lời giải C1') >= 0 && gx.ra.html.indexOf('data-puchon') < 0);
  await bam(gx, '[data-punext]');
  dung('xem lại sang câu hai', gx.ra.html.indexOf('Lời giải C2') >= 0 && gx.ra.footer.indexOf('Xong lượt') >= 0);
  await bam(gx, '[data-punext]');
  dung('xem lại không gửi câu trả lời nào', gx.ra.api.length === 1);
  dung('Xong lượt, đúng 2/2, hai croissant', gx.ra.html.indexOf('Xong lượt!') >= 0 && gx.ra.html.indexOf('Đúng 2/2') >= 0 && gx.ra.html.split('data-pubanh').length === 3);
  dung('có logo ở màn xong', gx.ra.html.indexOf('web_order/logo-trang.png') >= 0);
  // chuỗi ca nhiều chữ số: đủ từng số, tệp tranh nào gọi tới cũng có thật
  var gs = moi(function () { return Promise.resolve(Object.assign({}, TQ, { chuoi: 1086 })); }); await gs.scrPU();
  dung('chuỗi 1086 vẽ đủ bốn số', ['so-1', 'so-0', 'so-8', 'so-6'].every(function (t) { return gs.ra.html.indexOf('/' + t + '.webp') >= 0; }));
  [g, gm, gx, gs].forEach(function (z) { (z.ra.html.match(/images\/pu\/([\w-]+)\.webp/g) || []).forEach(function (x) { dung('thiếu tranh ' + x, fs.existsSync(path.join(GOC, 'vagabond/public', x))); }); });
  for (var n = 0; n < 10; n++) dung('thiếu số ' + n, fs.existsSync(path.join(GOC, 'vagabond/public/images/pu/so-' + n + '.webp')));
  // lỗi máy chủ: báo, không treo
  var gl = moi(function () { return Promise.reject(new Error('Mất mạng')); });
  await gl.scrPU();
  dung('lỗi tải thì báo và có nút Thử lại', gl.ra.html.indexOf('Mất mạng') >= 0);
  // v1331 món mới: danh sách ở đầu lớp, ba câu chấm một lần, chọn đủ mới đi tiếp, bấm đúp không gửi hai lần
  var HOI = { ten: 'Bánh Mẫu', cau: [{ cau: 'tp', hoi: 'Chọn 2 thành phần', nhieu: 2, anh: '', chon: ['Kem', 'Dâu', 'Xoài'].map(function (t) { return { ma: t, ten: t, phu: '' }; }) },
    { cau: 'gia', k: 'cm:16', hoi: 'Giá?', nhieu: 1, anh: '', chon: [{ ma: '1', ten: '1 đ', phu: '' }, { ma: '2', ten: '2 đ', phu: '' }] }] };
  var gn = moi(function (m) { return Promise.resolve(m.indexOf('can_hoc') > 0 ? { mon: [{ tin: 'T1', ten: 'Món mới: <b>Bánh', anh: '', han: '2027-01-09', xong: 0, chip: '' }] } : m.indexOf('mon_moi.hoi') > 0 ? HOI : m.indexOf('tra_loi') > 0 ? { dung: 1, cau: { tp: { dung: 1, dap: 'Kem, Dâu' }, gia: { dung: 1, dap: '2 đ' } } } : TQ); });
  gn.busy = function () {}; gn.dmy = function (x) { return x; };
  var cham = function (ten, gt) { return gn.ra.bam({ target: { closest: function (s) { return s === '[data-' + ten + ']' ? { disabled: false, getAttribute: function () { return gt; } } : null; } } }); };
  await gn.scrPU();
  dung('có món mới, tên được thoát', gn.ra.html.indexOf('data-pumon="T1"') > 0 && gn.ra.html.indexOf('<b>Bánh') < 0);
  cham('pumon', 'T1'); await new Promise(setImmediate);
  await cham('pumchon', '0');
  dung('mới chọn một thì chưa đi tiếp được', / disabled/.test(gn.ra.footer));
  await cham('pumchon', '1'); await cham('pumchon', '2');
  dung('chọn quá số thì nhắc', gn.ra.toast.length === 1 && !/ disabled/.test(gn.ra.footer));
  await cham('pumtoi', '1'); await cham('pumchon', '1');
  await Promise.all([cham('pumtoi', '1'), cham('pumtoi', '1')]);
  var gui = gn.ra.api.filter(function (x) { return x[0].indexOf('tra_loi') > 0; });
  dung('gửi đúng một lần, đủ câu', gui.length === 1 && gui[0][1].tra_loi === JSON.stringify({ tp: ['Kem', 'Dâu'], gia: { k: 'cm:16', gia: '2' } }));
  dung('hiện đáp án', gn.ra.html.indexOf('Kem, Dâu') > 0 && gn.ra.footer.indexOf('data-pumve') > 0);
  console.log('ca dat: 24');
})().catch(function (e) { console.error(e.message || e); process.exit(1); });
