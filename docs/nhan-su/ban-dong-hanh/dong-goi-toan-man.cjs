/* node dong-goi-toan-man.cjs <three.min.js> <ra.html> */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
function dongGoi(three) {
  if (!/REVISION/.test(three) || !/["']160["']/.test(three)) throw Error('Cần three.js r160 (bản 0.160.1 theo trang thử).');
  const scripts = { 'https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.min.js': three };
  for (const name of ['tinh-tam.js', 'toan-man.js']) scripts[name] = fs.readFileSync(path.join(__dirname, name), 'utf8');
  const html = fs.readFileSync(path.join(__dirname, 'thu-toan-man.html'), 'utf8').replace(/<script src="([^"]+)"><\/script>/g, (_, src) => {
    if (!(src in scripts)) throw Error('Script chưa được nhúng: ' + src);
    // JS cho phép escape dấu / trong chuỗi và regexp, HTML không còn thấy thẻ kết thúc.
    return '<script>\n' + scripts[src].replace(/<\/script/gi, '<\\/script') + '\n</script>';
  });
  if (/<script\b[^>]*\bsrc=|<(?:img|link)\b[^>]*(?:src|href)=/i.test(html)) throw Error('Còn tài nguyên bên ngoài.');
  return html;
}
module.exports = dongGoi;
if (require.main === module) {
  try {
    const [input, output] = process.argv.slice(2);
    if (!input || !output) throw Error('Dùng: node dong-goi-toan-man.cjs <three.min.js> <ra.html>');
    const dest = path.resolve(output);
    if (path.extname(dest).toLowerCase() !== '.html') throw Error('Đầu ra phải là .html.');
    if (fs.existsSync(dest)) throw Error('Tệp đầu ra đã có, hãy chọn tên mới.');
    fs.writeFileSync(dest, dongGoi(fs.readFileSync(input, 'utf8')), { flag: 'wx' });
    console.log('Đã đóng gói: ' + dest);
  } catch (error) { console.error(error.message); process.exitCode = 1; }
}
