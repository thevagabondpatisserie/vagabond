/* v1239: chạy THẬT các hàm vẽ kết quả soát phiếu hoàn tiền trong 11-khach-ca-hop-dong.js với máy chủ giả.
 * In một dòng JSON {dat, hong, loi}; mã 0 là đạt. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var N11 = fs.readFileSync(path.join(BEP, '11-khach-ca-hop-dong.js'), 'utf8'), N19 = fs.readFileSync(path.join(BEP, '19-ho-so-tt.js'), 'utf8');
function layHam(src, ten) {
  var dau = src.search(new RegExp('\\n(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) { if (src[j] === '{') sau++; else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); } }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
function moi(tra) {
  var goi = [], nut = {};
  var g = { console: console, Promise: Promise, JSON: JSON, String: String, Number: Number,
    h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); },
    api: function (m, a) { goi.push([m, a]); return Promise.resolve().then(function () { return tra(m, a); }); }, rndXemAnh: function () {},
    document: { contains: function (n) { return !n.roi; } } };
  vm.runInNewContext(N19.match(/\nvar LC_MAU = \{[\s\S]*?\n\};/)[0] + N11.match(/\nvar HT_SOAT_MAU = .*/)[0] + ['lcChip', 'raCauHien'].map(function (t) { return layHam(N19, t); }).join('\n') +
    ['htSoatDoan', 'htSoatThan', 'htSoatTai', 'htSoatDs', 'htSoatDong'].map(function (t) { return layHam(N11, t); }).join('\n'), g);
  return { g: g, goi: goi, nut: nut };
}
var ket = { dat: 0, hong: 0, loi: [] };
async function ca(ten, ham) { try { await ham(); ket.dat++; } catch (e) { ket.hong++; ket.loi.push(ten + ': ' + e.message); } }
function dung(nhan, v) { if (!v) throw new Error(nhan); }
var ROW = { ma: 'HT-THU-1', muc: 'Can xem', nhan: 'Cần xem', dong: [{ ma: 'tien', ten: 'Tiền khách đã trả', muc: 'Dat', cau: 'Khách đã trả 738.000 đ.' }, { ma: 'chat', ten: 'Khách nhắn trong chat', muc: 'Can xem', cau: '<b>x</b>' }],
  doan: [{ khach: 1, loai: 'Chữ', chu: '<img src=x onerror=1>', luc: '09:20 05/03', dam: 1, tep: '' }, { khach: 1, loai: 'Ảnh', chu: '', luc: '09:21 05/03', dam: 0, tep: 'https://a.thu/x.jpg' }] };
function the() { var con = {}; return { innerHTML: '', style: {}, querySelector: function (s) { return this.innerHTML.indexOf(s.slice(1, -1)) < 0 ? null : (con[s] = con[s] || { style: { display: 'none' }, setAttribute: function () {} }); }, querySelectorAll: function () { return []; } }; }
(async function () {
  await ca('thẻ soát vẽ đủ dòng, chữ khách nhắn không thành mã HTML', async function () {
    var x = moi(function () { return { row: ROW }; }), o = the();
    await x.g.htSoatTai(o, 'HT-THU-1');
    dung('hai dòng', o.innerHTML.split('data-htsd=').length === 3);
    dung('không lọt HTML', o.innerHTML.indexOf('<img') < 0 && o.innerHTML.indexOf('<b>x') < 0);
    dung('có nút xem ảnh', o.innerHTML.indexOf('data-htsanh="https://a.thu/x.jpg"') > 0);
    var n = o.querySelector('[data-htsmo]'); n.onclick(); dung('mở đoạn chat', o.querySelector('[data-htsdoan]').style.display === '' && n.textContent === 'Ẩn đoạn chat');
    n.onclick(); dung('đóng lại', o.querySelector('[data-htsdoan]').style.display === 'none');
  });
  await ca('phiếu không còn chờ chi thì thẻ ẩn; máy chủ lỗi thì có nút Soát lại', async function () {
    var x = moi(function () { return { row: null }; }), o = the(); await x.g.htSoatTai(o, 'A'); dung('ẩn', o.style.display === 'none');
    x = moi(function () { throw new Error('mất mạng'); }); o = the(); await x.g.htSoatTai(o, 'A'); dung('nút soát lại', o.innerHTML.indexOf('data-htslai') > 0 && o.innerHTML.indexOf('mất mạng') > 0);
  });
  await ca('danh sách 12 phiếu chờ chi: ba lượt, đủ 12 dòng có chip; phiếu đã chi không hỏi; rời màn thì dừng', async function () {
    var ds = []; for (var i = 0; i < 12; i++) ds.push({ name: 'HT-' + i, trang_thai: 'Cho chi' }); ds.push({ name: 'XONG', trang_thai: 'Hoan thanh' });
    var tra = function (m, a) { var r = {}; JSON.parse(a.ds).forEach(function (k) { r[k] = { muc: 'Can xem', cau: 'Cần xem: chưa có chat của khách' }; }); return { ds: r }; };
    var x = moi(tra), nut = ds.map(function (d) { return { innerHTML: '', getAttribute: function () { return d.name; } }; }), b = { querySelectorAll: function () { return nut; } };
    await x.g.htSoatDs(b, ds);
    dung('ba lượt', x.goi.length === 3); dung('đủ chip', nut.filter(function (n) { return n.innerHTML.indexOf('Chưa có chat của khách') > 0; }).length === 12);
    x = moi(tra); nut.forEach(function (n) { n.roi = 1; }); await x.g.htSoatDs(b, ds); dung('dừng', x.goi.length === 1);
  });
  console.log(JSON.stringify(ket)); process.exit(ket.hong ? 1 : 0);
})();
