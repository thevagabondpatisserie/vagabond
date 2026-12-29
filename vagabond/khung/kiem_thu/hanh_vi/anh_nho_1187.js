/* v1187: ảnh tải lên trình biên tập web phải thu nhỏ TRƯỚC khi gửi. Nạp thật anh-nho.js và
 * bien-tap-moi.js không cần trình duyệt; canvas, Image là bản giả ghi lại cỡ đã vẽ. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var GOC = path.join(__dirname, '..', '..', '..');
function doc(t) { return fs.readFileSync(path.join(GOC, 'public/web_order', t), 'utf8'); }
var dat = 0, hong = 0;
async function ca(ten, chay) {
  try { await chay(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function bang(ten, co, can) { if (JSON.stringify(co) !== JSON.stringify(can)) throw new Error(ten + ': có ' + JSON.stringify(co) + ', cần ' + JSON.stringify(can)); }
function Tep(khuc, ten, o) { this.size = khuc[0].size; this.name = ten; this.type = o.type; }
function may(o) {
  var ve = [];
  var g = { console: console, Math: Math, String: String, Promise: Promise, Error: Error, File: Tep,
    URL: { createObjectURL: function () { return 'blob:gia'; }, revokeObjectURL: function () { ve.push('nha'); } },
    Image: function () { var t = this; Object.defineProperty(t, 'src', { set: function () { setTimeout(function () {
      if (o.hong) return t.onerror(); t.naturalWidth = o.rong; t.naturalHeight = o.cao; t.onload(); }, 0); } }); },
    document: { createElement: function () { return { getContext: function () { return {
      drawImage: function (a, x, y, w, h) { ve.push([w, h]); },
      getImageData: function () { return { data: [1, 1, 1, 255, 1, 1, 1, o.trong ? 0 : 255] }; } }; },
      toBlob: function (r, kieu) { r(o.khongBlob ? null : { size: o.ra || 300000, type: o.kieuRa || kieu }); } }; } } };
  g.window = g; vm.createContext(g); vm.runInContext(doc('anh-nho.js'), g);
  return { thu: g.VgbAnhNho.thuNho, ve: ve };
}
var MB = 1024 * 1024;
(async function () {
  await ca('ảnh điện thoại 8 MB 4000 x 3000 còn 1600 x 1200, tên đổi đuôi jpg, nhả đường dẫn tạm', async function () {
    var m = may({ rong: 4000, cao: 3000 }), r = await m.thu({ name: 'banh.kem.PNG', size: 8 * MB, type: 'image/png' });
    bang('cỡ vẽ', m.ve, ['nha', [1600, 1200]]);
    bang('tệp gửi', [r.name, r.type, r.size], ['banh.kem.jpg', 'image/jpeg', 300000]);
  });
  await ca('ảnh dọc thu theo cạnh dài; ảnh nhỏ mà nặng thì không phóng to', async function () {
    var m = may({ rong: 3000, cao: 4000 }); await m.thu({ name: 'a.jpg', size: 8 * MB, type: 'image/jpeg' });
    bang('dọc', m.ve[1], [1200, 1600]);
    m = may({ rong: 800, cao: 600 }); await m.thu({ name: 'a.jpg', size: 2 * MB, type: 'image/jpeg' });
    bang('nhỏ', m.ve[1], [800, 600]);
  });
  await ca('logo nền trong giữ PNG, không thành nền đen', async function () {
    var r = await may({ rong: 3000, cao: 3000, trong: 1 }).thu({ name: 'logo.png', size: 2 * MB, type: 'image/png' });
    bang('kiểu', [r.name, r.type], ['logo.png', 'image/png']);
  });
  await ca('không thu được, nén ra nặng hơn, tệp nhẹ, tệp lạ: gửi nguyên tệp gốc', async function () {
    var f = { name: 'a.jpg', size: 2 * MB, type: 'image/jpeg' };
    for (var o of [{ hong: 1 }, { khongBlob: 1 }, { ra: 3 * MB }, { kieuRa: 'image/webp' }]) {
      bang(JSON.stringify(o), (await may(Object.assign({ rong: 4000, cao: 3000 }, o)).thu(f)) === f, true);
    }
    for (var x of [{ name: 'a.jpg', size: 400000, type: 'image/jpeg' }, { name: 'a.pdf', size: 2 * MB, type: 'application/pdf' }]) {
      var m = may({ rong: 4000, cao: 3000 }); bang(x.name, [(await m.thu(x)) === x, m.ve.length], [true, 0]);
    }
  });
  await ca('mọi chỗ gọi cửa tai_anh của trình biên tập đều thu nhỏ trước; trang nạp anh-nho.js trước hai tệp kia', async function () {
    var html = fs.readFileSync(path.join(GOC, 'www/bien-tap-web.html'), 'utf8');
    ['bien-tap.js', 'bien-tap-moi.js'].forEach(function (t) {
      var ma = doc(t);
      bang(t + ' một cửa', ma.split('noi_dung_web.tai_anh').length, 2);
      var i = ma.indexOf('VgbAnhNho.thuNho(f)'); bang(t + ' thu trước khi gói', i > 0 && i < ma.indexOf("form.append('file', f)"), true);
      bang(t + ' nạp sau', html.indexOf('/anh-nho.js') > 0 && html.indexOf('/anh-nho.js') < html.indexOf('/' + t), true);
    });
  });
  console.log('\n' + dat + ' ca đạt, ' + hong + ' ca hỏng.');
  process.exit(hong ? 1 : 0);
}());
