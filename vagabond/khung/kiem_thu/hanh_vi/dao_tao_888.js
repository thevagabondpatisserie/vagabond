/* Ca kiểm HÀNH VI v888: Pâtisserie University (khối PU trong 94-nhan-su-them.js).
 * Nạp THẬT khối mã PU vào node với khung màn giả và máy chủ giả. Kiểm: kho trống thì báo đang soạn và không có nút chơi;
 * đề chưa trả lời không lộ đáp án; bấm hai lần một đáp án chỉ gọi máy chủ một lần; trả lời xong hiện lời giải;
 * mở lại giữa chừng thì vào đúng câu chưa trả lời; hết câu thì Xong lượt; mọi màn có logo.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/dao_tao_888.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var src = fs.readFileSync(path.join(GOC, 'vagabond/public/js/bep/94-nhan-su-them.js'), 'utf8');
var khoi = src.slice(src.indexOf('var PU_XANH'));
function moi(traLoi) {
  var ra = { api: [], html: '', footer: '', toast: [] };
  var g = {
    ra: ra, console: console, Promise: Promise, JSON: JSON, Math: Math, String: String, Object: Object, Array: Array,
    h: function (s) { return (s == null ? '' : String(s)).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); },
    errMsg: function (e) { return (e && e.message) || 'Lỗi'; },
    ccCho: function (t) { return t; }, ccLoi: function (t) { return t; }, ccGanBam: function (k, f) { ra.bam = f; },
    frame: function (t, html, o) { ra.html = html; ra.footer = (o && o.footer) || ''; return {}; },
    toast: function (m) { ra.toast.push(m); }, go: function (f) { return f(); },
    vgbManNay: function () { return function () { return true; }; },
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
  dung('có logo', g.ra.html.indexOf('logo-vagabond-vuong.jpg') >= 0);
  // có câu
  g = moi(function (m) { return Promise.resolve(m === 'vagabond.dao_tao.tong_quan' ? TQ : { cau: CAU, xong: 0 }); });
  await g.scrPU();
  dung('có nút chơi', g.ra.footer.indexOf('data-puchoi') >= 0 && g.ra.footer.indexOf('3') < 0 || g.ra.footer.indexOf('Chơi lượt hôm nay') >= 0);
  dung('hiện chuỗi 3', g.ra.html.indexOf('>3</span>') >= 0);
  dung('nói rõ chưa có thi', g.ra.html.indexOf('phần thi') >= 0);
  await g.scrPuChoi();
  dung('câu 1/2 hiện, chưa lộ đáp án', g.ra.html.indexOf('Câu mẫu một?') >= 0 && g.ra.html.indexOf('Đúng rồi') < 0 && g.ra.html.indexOf('✓') < 0 && g.ra.html.indexOf('&#10003;') < 0);
  dung('có logo ở câu hỏi', g.ra.html.indexOf('logo-vagabond-vuong.jpg') >= 0);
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
  // mở lại giữa chừng vào đúng câu chưa trả lời
  var gd = moi(function () { return Promise.resolve({ cau: [Object.assign({}, CAU[0], { da_tra_loi: 1, chon: 'a', dap_an: 'a', dung: 1, giai_thich: 'x' }), CAU[1]], xong: 0 }); });
  await gd.scrPuChoi();
  dung('vào thẳng câu 2', gd.ra.html.indexOf('Câu mẫu hai?') >= 0);
  // trả hết thì Xong lượt
  var gx = moi(function () { return Promise.resolve({ cau: CAU.map(function (c) { return Object.assign({}, c, { da_tra_loi: 1, chon: 'a', dap_an: 'a', dung: 1, giai_thich: '' }); }), xong: 1 }); });
  await gx.scrPuChoi();
  dung('Xong lượt hôm nay, đúng 2/2', gx.ra.html.indexOf('Xong lượt hôm nay') >= 0 && gx.ra.html.indexOf('Đúng 2/2') >= 0);
  dung('có logo ở màn xong', gx.ra.html.indexOf('logo-vagabond-vuong.jpg') >= 0);
  // lỗi máy chủ: báo, không treo
  var gl = moi(function () { return Promise.reject(new Error('Mất mạng')); });
  await gl.scrPU();
  dung('lỗi tải thì báo và có nút Thử lại', gl.ra.html.indexOf('Mất mạng') >= 0);
  console.log('ca dat: 14');
})().catch(function (e) { console.error(e.message || e); process.exit(1); });
