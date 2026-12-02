/* v708 (Codex #643 P2): công tắc CRM và Đặt bàn đổi sang nút vùng bấm trong suốt + rãnh thẻ con. Hàm đổi
 * trạng thái (crmDatCongTac, dbDatCongTac) phải tô màu RÃNH và dời NÚM, không tô lên nút, không dời rãnh.
 * Ca dựng nút bằng hàm thật rồi gọi hàm đổi thật.
 *
 *   node cong_tac_doi_708.js [thư mục bep]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var dg = require('./dom_gia.js');
var BEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function cat(tep, ten) {
  var m = fs.readFileSync(path.join(BEP, tep), 'utf8');
  var i = m.indexOf('\nfunction ' + ten + '(');
  return m.slice(i + 1, m.indexOf('\n}\n', i) + 2);
}
var ham = new Function(cat('58-crm.js', 'crmCongTac') + cat('58-crm.js', 'crmDatCongTac') + cat('57-dat-ban.js', 'dbCongTac') +
  cat('57-dat-ban.js', 'dbDatCongTac') + 'return { crmCongTac: crmCongTac, crmDatCongTac: crmDatCongTac, dbCongTac: dbCongTac, dbDatCongTac: dbDatCongTac };')();
var tai = dg.taiLieuGia();
function thu(html, dat, mauBat, mauTat) {
  var o = tai.createElement('div');
  o.innerHTML = html;
  tai.body.appendChild(o);
  var nut = o.children[0];
  function chup() {
    var ranh = nut.children[0], num = ranh.children[0];
    return { checked: nut.getAttribute('aria-checked'), nen_nut: nut.style.background || '', nen_ranh: ranh.style.background,
      num_trai: num.style.left || '', num_phai: num.style.right || '', ranh_trai: ranh.style.left || '', ranh_phai: ranh.style.right || '' };
  }
  dat(nut, true); var bat = chup();
  dat(nut, false); var tat = chup();
  return { bat: bat, tat: tat, mau: [mauBat, mauTat] };
}
process.stdout.write(JSON.stringify({
  crm: thu(ham.crmCongTac('data-x="1"', false), ham.crmDatCongTac, '#12a150', '#d0d5dd'),
  db: thu(ham.dbCongTac('dbThu', false, false), ham.dbDatCongTac, '#0d9488', '#d0d5dd')
}));
