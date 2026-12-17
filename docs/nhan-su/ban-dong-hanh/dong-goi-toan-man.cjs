/* node dong-goi-toan-man.cjs <ra.html>: gộp mã và hình thành một tệp xem không cần mạng. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
function dongGoi() {
  const { HINH } = require('./toan-man.js');
  const doc = (...ten) => fs.readFileSync(path.join(__dirname, ...ten));
  const hinh = Object.fromEntries(Object.keys(HINH).map(ten => [ten, 'data:image/webp;base64,' + doc('toan-man', ten + '.webp').toString('base64')]));
  const { NEN } = require('./nen-tinh-tam.js');
  const nen = Object.fromEntries(Object.keys(NEN).filter(ten => ten !== 'tron').flatMap(ten => [ten, ten + '-nho']).map(ten => [ten, 'data:image/webp;base64,' + doc('nen', ten + '.webp').toString('base64')]));
  const ma = 'window.HINH_NEN_TINH_TAM=' + JSON.stringify(nen) + ';\n' + doc('nen-tinh-tam.js').toString('utf8') + '\nwindow.HINH_TINH_TAM=' + JSON.stringify(hinh) + ';\n' + doc('toan-man.js').toString('utf8');
  const the = '<script src="nen-tinh-tam.js"></script>\n<script src="toan-man.js"></script>';
  const html = doc('thu-toan-man.html').toString('utf8');
  if (html.split(the).length !== 2) throw Error('Không thấy đúng một cặp thẻ nạp mã.');
  // Hàm thay thế: tránh dấu $ trong mã bị hiểu thành mẫu thay.
  const ra = html.replace(the, () => '<script>\n' + ma.replace(/<\/script/gi, '<\\/script') + '\n</script>');
  if (/<script\b[^>]*\bsrc=|<(?:img|link)\b[^>]*(?:src|href)=/i.test(ra)) throw Error('Còn tài nguyên bên ngoài.');
  return ra;
}
module.exports = dongGoi;
if (require.main === module) {
  const ra = process.argv[2];
  if (!ra || path.extname(ra).toLowerCase() !== '.html') { console.error('Dùng: node dong-goi-toan-man.cjs <ra.html>'); process.exitCode = 1; }
  else { fs.writeFileSync(ra, dongGoi(), { flag: 'wx' }); console.log('Đã đóng gói: ' + path.resolve(ra)); }
}
