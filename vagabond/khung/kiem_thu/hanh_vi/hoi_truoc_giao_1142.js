/* Xác nhận trước khi giao (28/12/2026): chạy THẬT script của templates/theo_doi_giao.html trong node.
 * Dữ liệu trang đọc từ stdin. Vẽ lại phần nào thì ô gõ trong phần đó trống lại, như trình duyệt. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
var D = JSON.parse(fs.readFileSync(0, 'utf8'));
var html = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'templates', 'theo_doi_giao.html'), 'utf8');
var src = html.split('<script>')[1].split('</script>')[0].replace('__DU_LIEU__', JSON.stringify(D)).replace('__MA__', 'k7m2xq9pab');
var man = '', go = {}, bam = null, nhip = null, goi = [], tra = null;
var w = { get innerHTML() { return man; }, set innerHTML(v) { man = v; go = {}; } };
var loi = { textContent: '' };
var XN = /<div class="the xn"[\s\S]*?<p class="loi"[\s\S]*?<\/p><\/div>/;
var document = {
  hidden: false,
  addEventListener: function (t, f) { bam = f; },
  getElementById: function (id) {
    if (id === 'w') return w;
    if (id === 'xn') return XN.test(man) ? { set outerHTML(v) { man = man.replace(XN, function () { return v; }); go = {}; loi.textContent = ''; } } : null;
    return man.indexOf('id="' + id + '"') >= 0 ? { value: go[id] || '' } : null;
  },
  querySelector: function (s) { return s === '#xn .loi' ? loi : null; }
};
vm.runInNewContext(src, { document: document, String: String, JSON: JSON,
  setInterval: function (f) { nhip = f; },
  fetch: function (u, o) { goi.push([u, o || {}]); return tra(); } });
function nut(k) { assert(man.indexOf('data-xn="' + k + '"') >= 0, 'thiếu nút ' + k); bam({ target: { closest: function () { return { getAttribute: function () { return k; } }; } } }); }
function cho() { return new Promise(function (x) { setTimeout(x, 5); }); }
function ok(m) { return function () { return Promise.resolve({ ok: true, json: function () { return Promise.resolve({ message: m }); } }); }; }
(async function () {
  assert(!/\d{3}\.\d{3}|đ</.test(man), 'trang có giá');
  // Ngày và giờ là hai chip, chỉ hiện một chỗ (trong khối xác nhận khi có khối đó).
  function chip() { return (man.match(/<li>[^<]*<\/li>/g) || []).join(''); }
  var haiChip = '<li>' + D.lich.ngay + '</li><li>' + D.lich.gio + '</li>';
  assert(D.lich.ngay && D.lich.gio, 'thiếu lịch');
  assert.strictEqual(chip(), haiChip, 'chip ngày giờ sai');
  nut('doi'); go.xnGio = 'Giao sau 17h'; go.xnDc = '1 Đường Giả';
  nhip();
  assert.strictEqual(goi.length, 0, 'nhịp làm mới chạy khi khách đang gõ');
  tra = function () { return Promise.reject(new Error('mạng')); };
  nut('gui_doi'); await cho();
  assert.strictEqual(go.xnGio, 'Giao sau 17h', 'mạng hỏng mà mất chữ');
  assert(/thử lại/.test(loi.textContent), 'không báo mạng hỏng');
  tra = ok({ loi: 'Quý khách vui lòng ghi giờ' });
  nut('gui_doi'); await cho();
  assert.strictEqual(go.xnGio, 'Giao sau 17h', 'câu báo thiếu mà mất chữ');
  var moi = JSON.parse(JSON.stringify(D)); moi.xn.k = 'xin_doi'; moi.xn.chu = 'Đã ghi nhận'; moi.xn.chi_tiet = '<b>Giao sau 17h';
  tra = ok({ trang: moi });
  nut('gui_doi'); nut('gui_doi'); await cho();
  assert.strictEqual(goi.length, 3, 'bấm hai lần gửi hai lượt');
  var g = JSON.parse(goi[2][1].body);
  assert.deepStrictEqual([g.viec, g.dau, g.gio, g.dia_chi, g.khac, goi[2][1].credentials], ['xin_doi', D.xn.dau, 'Giao sau 17h', '1 Đường Giả', '', 'omit']);
  assert(man.indexOf('Đã ghi nhận') >= 0 && man.indexOf('&lt;b&gt;Giao sau 17h') >= 0, 'không hiện câu ghi nhận');
  nut('lai'); assert(man.indexOf('data-xn="dung_gio"') >= 0, 'không chọn lại được');
  nut('nguoi'); assert(man.indexOf('id="xnSdt"') >= 0, 'thiếu ô số');
  nut('quay'); assert(man.indexOf('id="xnSdt"') < 0, 'không quay lại');
  tra = ok(moi); nhip(); assert.strictEqual(goi.length, 4, 'nhịp làm mới không chạy lại');
  await cho();
  var kx = JSON.parse(JSON.stringify(moi)); kx.xn = null; tra = ok(kx); nhip(); await cho();
  assert.strictEqual(chip(), haiChip, 'hết khối xác nhận thì mất chip');
  // v1247: BE đặt ngoài app nên không có link bản đồ; trang không được bảo khách bấm một nút không có.
  for (var link of ['', 'https://hang-xe.example/thu']) {
    var xe = JSON.parse(JSON.stringify(moi)); xe.the = { loai: 'hang_xe', hang: 'BE', link: link };
    tra = ok(xe); nhip(); await cho();
    assert.strictEqual(chip(), haiChip, 'mất chip');
    assert(man.indexOf('Tài xế BE') >= 0, 'không vẽ thẻ hãng xe');
    assert.strictEqual(/Bấm nút dưới/.test(man), !!link, 'câu bấm nút sai khi link là "' + link + '"');
    assert.strictEqual(man.indexOf('Xem tài xế BE') >= 0, !!link, 'nút xem tài xế sai khi link là "' + link + '"');
  }
})().catch(function (e) { console.error(e.stack); process.exit(1); });
