/* v1147 hành vi: nạp thật purchase_receipt.js, mở phiếu nhập như Desk. set_value giả làm đúng việc ERPNext làm:
 * đổi set_warehouse thì chép xuống mọi dòng. Chạy: node vagabond/khung/kiem_thu/hanh_vi/pnk_kho_1147.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const nghe = {};
const g = { frappe: { user_roles: ['Purchase Manager'], ui: { form: { on: (dt, h) => { assert.equal(dt, 'Purchase Receipt'); Object.keys(h).forEach(k => (nghe[k] = nghe[k] || []).push(h[k])); } } },
  call() {}, utils: { escape_html: String } }, setTimeout: () => 0 };
vm.createContext(g);
vm.runInContext(fs.readFileSync(path.resolve(__dirname, '../../../public/js/purchase_receipt.js'), 'utf8'), g);

function mo(kho, them) {
  const frm = { doc: Object.assign({ docstatus: 0, set_warehouse: null, items: kho.map(k => ({ warehouse: k })) }, them), doi: 0, dashboard: { add_comment() {} }, fields_dict: {},
    set_value(o, v) { this.doi++; this.doc[o] = v; if (o === 'set_warehouse') this.doc.items.forEach(d => { d.warehouse = v; }); } };
  ['refresh', 'onload_post_render', 'refresh'].forEach(k => (nghe[k] || []).forEach(f => f(frm)));
  return [frm.doc.set_warehouse, frm.doc.items.map(d => d.warehouse), frm.doi];
}
const K1 = 'Kho giả 1 - TV', K2 = 'Kho giả 2 - TV';
assert.deepEqual(mo([K1, K2, K2]), [null, [K1, K2, K2], 0], 'hai kho: không đụng dòng nào');
assert.deepEqual(mo([K2, K2, K1]), [null, [K2, K2, K1], 0], 'kho khác nằm cuối cũng không đụng');
assert.deepEqual(mo([K1, K1]), [K1, [K1, K1], 1], 'một kho: điền ô đầu phiếu một lần');
assert.deepEqual(mo([K1, '']), [null, [K1, ''], 0], 'dòng chưa có kho: không đoán');
assert.deepEqual(mo(['', K1]), [null, ['', K1], 0]);
assert.deepEqual(mo([]), [null, [], 0], 'phiếu trống');
assert.deepEqual(mo([K1, K1], { docstatus: 1 }), [null, [K1, K1], 0], 'phiếu đã ghi sổ không đụng');
assert.deepEqual(mo([K1, K1], { set_warehouse: K2 }), [K2, [K1, K1], 0], 'người dùng đã chọn thì giữ');
console.log('pnk_kho_1147: đạt');
