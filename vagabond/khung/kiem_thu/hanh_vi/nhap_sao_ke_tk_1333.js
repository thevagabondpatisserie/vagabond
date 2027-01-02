/* Ca kiểm HÀNH VI: màn Nhập sao kê không chọn sẵn tài khoản (v1333). Nạp THẬT 17-cai-dat.js, dữ liệu bịa.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/nhap_sao_ke_tk_1333.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var hong = 0, goi = [], html = '';
function dung(nhan, dk) { console.log((dk ? '  DAT   ' : '  HONG  ') + nhan); if (!dk) hong++; }
var DS = [{ ma: 'BA-1', ten: 'CONG TY THU', ngan_hang: 'MB Bank', so_tk: '0001' }, { ma: 'BA-2', ten: 'NGUOI THU', ngan_hang: 'ACB', so_tk: '0002' }];
var g = { console: console, h: function (x) { return String(x == null ? '' : x); }, money: String, dmy: String, window: {},
  frame: function (t, x) { html = x; return {}; }, busy: function () {}, toast: function () {}, baoTin: function () {}, go: function () {},
  api: async function (m, a) {
    goi.push([m.split('.').pop(), a]);
    if (/danh_sach/.test(m)) return { ds: DS, xem_so_cai: 0 };
    if (/tai_len/.test(m)) return { file_url: 'x', ten: 'a.xlsx' };
    return { tai_khoan: 'BA-2', doi_tai_khoan: 0 };
  },
  FileReader: function () { var t = this; this.readAsDataURL = function () { t.result = 'x'; t.xong = t.onload(); g.xong = t.xong; }; },
  document: { getElementById: function () { return null; } } };
vm.createContext(g);
vm.runInContext(fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/17-cai-dat.js'), 'utf8'), g);
(async function () {
  await g.scrNhapSaoKe();
  dung('không chọn sẵn tài khoản nào', html.indexOf('Chọn tài khoản') > 0 && html.indexOf('0001') < 0);
  g.skTaiLen({ size: 1, name: 'a.xlsx' });
  await g.xong;
  var x = goi.filter(function (y) { return y[0] === 'xem_truoc'; })[0];
  dung('chưa chọn vẫn gửi tệp lên cho máy nhận', x && !x[1].tai_khoan);
  await g.scrNhapSaoKe();
  dung('máy nhận xong thì màn hiện đúng tài khoản', html.indexOf('0002') > 0);
  process.exit(hong ? 1 : 0);
})();
