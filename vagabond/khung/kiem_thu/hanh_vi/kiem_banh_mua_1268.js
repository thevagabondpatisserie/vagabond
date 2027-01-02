/* v1268: khối "Bánh mùa giao ngày này" trên trang /kiem-banh, chỉ để xem.
 * Nạp THẬT khối Kiểm bánh ngày bằng đúng phần dựng màn của kiem_banh_loc_571.js (một nguồn), thêm hộp #kb-mua.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/kiem_banh_mua_1268.js   Dữ liệu giả. */
'use strict';
var fs = require('fs'), path = require('path');
var nguon = fs.readFileSync(path.join(__dirname, 'kiem_banh_loc_571.js'), 'utf8');
var het = nguon.indexOf('\nvar CA = [];');
var khuon = nguon.slice(0, het).replace("'<div id=\"kb-luoi\"></div>',", "'<div id=\"kb-mua\"></div>', '<div id=\"kb-luoi\"></div>',");
if (het < 0 || khuon.indexOf('kb-mua') < 0) throw new Error('kiem_banh_loc_571.js đổi cấu trúc, sửa lại phép cắt');
var k = new Function('require', '__dirname', khuon.replace("'use strict';", '')
  + '\nreturn {moMan: moMan, dong: dong, bangCua: bangCua, choToi: choToi, bang: bang, dung: dung};')(require, __dirname);

function mon(kw) { return Object.assign({ ma: 'BASS00901', ten: 'Bánh Mùa Thử', hinh: '', so: 3, cho: 1, co_dong: 0, don: [['901', 2, 0], ['902', 1, 1]] }, kw || {}); }
function canh(ds, tt) {
  return { bang: function () { return Object.assign(k.bangCua([k.dong({ sx: 2 })], tt), { don_mua: ds }); } };
}
function hop(m) { return m.tai.getElementById('kb-mua'); }
function nut(m, thuoc) { return hop(m).querySelectorAll('[' + thuoc + ']'); }
/* v1419: khối luôn gập sẵn, kể cả chỉ một món, để bánh trong tủ không bị đẩy xuống. */
async function moRa(c) { var m = await k.moMan(c); nut(m, 'data-mua-mo')[0].click(); return m; }
var CA = [
  ['hiện món, tổng số, số chờ chốt, mã đơn; lưới vẫn một dòng', async function () {
    var m = await k.moMan(canh([mon()]));
    k.dung('gập sẵn, đầu khối vẫn có tổng', /1 món, 3 cái/.test(hop(m).textContent) && nut(m, 'data-mua-them').length === 0);
    nut(m, 'data-mua-mo')[0].click(); var chu = hop(m).textContent;
    k.dung('đủ chữ, được: ' + chu, /1 món, 3 cái, 1 cái chờ chốt/.test(chu) && /Bánh Mùa Thử/.test(chu) && /Đơn 901 \(2\), 902\. Chờ chốt 1 cái/.test(chu));
    k.bang('lưới không thêm dòng', m.tai.querySelectorAll('.kb-the').length, 1);
  }],
  ['không có đơn mùa thì không hiện khối', async function () {
    k.bang('rỗng', hop(await k.moMan(canh([]))).innerHTML, '');
  }],
  ['nhiều món thì thu gọn, bấm đầu khối thì mở, bấm nữa thì gọn', async function () {
    var m = await k.moMan(canh([1, 2, 3, 4].map(function (i) { return mon({ ma: 'BASS0090' + i, cho: 0 }); })));
    k.dung('tổng vẫn thấy', /4 món, 12 cái/.test(hop(m).textContent));
    k.bang('đang gọn', nut(m, 'data-mua-them').length, 0);
    nut(m, 'data-mua-mo')[0].click();
    k.bang('mở', nut(m, 'data-mua-them').length, 4);
    nut(m, 'data-mua-mo')[0].click();
    k.bang('gọn lại', nut(m, 'data-mua-them').length, 0);
  }],
  ['bấm Thêm vào bảng gửi đúng ngày, đúng mã, rồi tải lại bảng', async function () {
    var m = await moRa(canh([mon()]));
    nut(m, 'data-mua-them')[0].click();
    await k.choToi('gửi', function () { return m.goi.some(function (g) { return /them_dong$/.test(g.ten); }); });
    var i = m.goi.findIndex(function (g) { return /them_dong$/.test(g.ten); });
    k.bang('mã', m.goi[i].ts.ma_hang, 'BASS00901');
    k.bang('ngày', m.goi[i].ts.ngay, k.bangCua([]).ngay);
    await k.choToi('tải lại', function () { return m.goi.slice(i + 1).some(function (g) { return g.ten === 'kiem_banh.bang'; }); });
  }],
  ['món đã có dòng, bảng đã chốt: không có nút thêm', async function () {
    var m = await moRa(canh([mon({ co_dong: 1 })]));
    k.bang('đã có dòng', nut(m, 'data-mua-them').length, 0);
    k.dung('ghi rõ', /Đã có trên bảng/.test(hop(m).textContent));
    k.bang('đã chốt', nut(await moRa(canh([mon()], 'Da chot')), 'data-mua-them').length, 0);
  }],
  ['tên món có ký tự lạ thì hiện nguyên chữ, không thành mã trang', async function () {
    k.bang('không có thẻ img', hop(await moRa(canh([mon({ ten: '<img src=x>' })]))).querySelectorAll('img').length, 0);
  }],
];
(async function () {
  var hong = 0;
  for (var c of CA) {
    try { await c[1](); console.log('  dat   ' + c[0]); } catch (e) { hong++; console.log('  HONG  ' + c[0] + '\n        ' + e.message); }
  }
  console.log((CA.length - hong) + ' ca dat, ' + hong + ' ca hong.');
  process.exit(hong ? 1 : 0);
})();
