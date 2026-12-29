/* Nạp phần quyền thật cho các ca chỉ dùng một phần app /bep. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const bep = path.resolve(__dirname, '../../../public/js/bep');
module.exports = function (g, roles) {
  if (!vm.isContext(g)) vm.createContext(g);
  if (!g.S) g.S = {user: 'kiem-thu', roles: []};
  if (roles) g.S.roles = roles;
  const khung = fs.readFileSync(path.join(bep, '01-khung-app.js'), 'utf8');
  const trang = fs.readFileSync(path.join(bep, '02-trang-chu.js'), 'utf8');
  const dau = trang.match(/^var TC_QUYEN = .*;$/m);
  if (!dau) throw new Error('Thiếu khai báo TC_QUYEN thật');
  vm.runInContext(khung.slice(khung.indexOf('function hasRole('), khung.indexOf('/* #482')) + '\n' +
    dau[0] + '\n' + trang.slice(trang.indexOf('/* B2a chỉ đổi cửa')), g);
};
