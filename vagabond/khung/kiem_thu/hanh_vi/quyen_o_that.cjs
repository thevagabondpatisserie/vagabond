'use strict';
// Nạp phần quyền thật cho các ca chỉ chạy vài phần app, không giả qvChan.
const fs = require('fs'), path = require('path'), vm = require('vm');
module.exports = function (context) {
  if (!context.window) context.window = context;
  if (!context.location) context.location = {hash: '', pathname: '/bep', search: '', href: 'https://thu.example.invalid/bep'};
  if (!context.S) context.S = {user: 'thu@example.invalid', roles: []};
  const js = path.resolve(__dirname, '../../../public/js');
  const app = fs.readFileSync(path.join(js, 'app_bep.js'), 'utf8');
  const duPhong = app.match(/^var TC_DU_PHONG = .*;$/m);
  if (!duPhong) throw new Error('Thiếu danh bạ ô trong app đã ghép');
  vm.runInNewContext(duPhong[0] + '\n' + fs.readFileSync(path.join(js, 'bep/02-trang-chu.js'), 'utf8'), context);
};
