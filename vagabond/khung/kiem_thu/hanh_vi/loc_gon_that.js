/* Nạp hàng chip gọn THẬT (v952: locGon, locGonThe, dsTenHo...) của 15-khuon-danh-sach.js vào khung của một ca.
   Ca chỉ trích vài hàm của màn thì gọi require('./loc_gon_that.js')(g) một lần sau khi dựng khung g;
   ca nạp trọn 15-khuon-danh-sach.js thì không cần. Không gắn bộ nghe của trang: thu, sổ kiểm ở loc_gon_952.js. */
var fs = require('fs'), path = require('path'), vm = require('vm');
var S = fs.readFileSync(path.join(__dirname, '..', '..', '..', 'public', 'js', 'bep', '15-khuon-danh-sach.js'), 'utf8');
var a = S.indexOf('var LCG_NHIEU'), b = S.indexOf('function dsCongCu(');
if (a < 0 || b < a) throw new Error('Không thấy khối hàng chip gọn trong 15-khuon-danh-sach.js');
var MA = S.slice(a, b).replace(/^if \(typeof document .*$/m, '');
module.exports = function (g) {
  if (!vm.isContext(g)) vm.createContext(g);
  vm.runInContext(MA, g, { filename: '15-khuon-danh-sach.js (hàng chip gọn)' });
  return g;
};
module.exports.MA = MA;
