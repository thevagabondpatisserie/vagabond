/* v1375: lỗi sổ kho lên màn phải là câu CHẶN, không phải câu nhắc phụ đứng trước nó. Chạy thật srvErr, errMsg.
   Dữ liệu giả. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const BEP = path.resolve(__dirname, '../../../public/js/bep');
const NEN = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8'), KHO = fs.readFileSync(path.join(BEP, '03-kho-chung-tu.js'), 'utf8');
function layHam(src, ten) {
  const dau = src.indexOf('\nfunction ' + ten + '(');
  if (dau < 0) return '';
  const het = src.indexOf('\n}', dau);
  return src.slice(dau, het + 2);
}
const c = { JSON, Error };
vm.createContext(c);
vm.runInContext(layHam(NEN, 'cauChan') + layHam(NEN, 'srvErr') + layHam(KHO, 'errMsg'), c);
const phu = JSON.stringify({ message: 'Đã xóa sản phẩm không có thay đổi về số lượng hoặc giá trị.' });
const that = JSON.stringify({ message: 'Chưa ghi sổ được. 1 món:<br><b>Bánh mẫu</b>: đếm 0', raise_exception: 1, indicator: 'red' });
const goi = ds => JSON.stringify({ exc_type: 'NegativeStockError', _server_messages: JSON.stringify(ds) });
let e = c.srvErr(417, goi([phu, that]));
assert(e.message.startsWith('Chưa ghi sổ được'), 'hiện câu chặn: ' + e.message);
assert.strictEqual(e.day_du, 'Chưa ghi sổ được. 1 món:\nBánh mẫu: đếm 0');
assert(c.errMsg({ _server_messages: JSON.stringify([phu, that]) }).startsWith('Chưa ghi sổ được'), 'errMsg cũng vậy');
e = c.srvErr(417, goi([phu]));
assert(e.message.startsWith('Đã xóa'), 'chỉ có một câu thì giữ câu đó');
assert.strictEqual(c.srvErr(503, 'x').message, 'Máy chủ đang bận, thử lại sau');
console.log('PASS 1375');
