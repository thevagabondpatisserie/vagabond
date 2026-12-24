/* v1004: chạy nguyên public/js/ma_hang.js với form Item giả: hàng mua vào chỉ lấy ô Tên mặt
 * hàng, hàng bán vẫn nối size, số mã chờ máy chủ cấp.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/ma_hang_1004.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const src = fs.readFileSync(path.resolve(__dirname, '../../../public/js/ma_hang.js'), 'utf8');
const MASTER = { 'Nhóm dụng cụ': 'CCDC', 'Nhóm nguyên liệu': 'NVLT', 'Nhóm bánh': 'BAWC', 'Nhóm trống': '' };
let on; const hoi = [];
const g = {
  frappe: {
    ui: { form: { on: (dt, h) => { assert.strictEqual(dt, 'Item'); on = h; } } }, show_alert() {},
    db: { get_value: (dt, n) => new Promise(r => hoi.push(() => r({ message: { custom_ma_master: MASTER[n] } }))) },
    call: () => Promise.resolve({ message: [{ barcode: '2000000000077' }] })
  }
};
vm.createContext(g); vm.runInContext(src, g);
async function nghi() { for (let i = 0; i < 6; i++) { while (hoi.length) hoi.shift()(); await new Promise(r => setImmediate(r)); } }
function form(doc, moi) {
  const frm = {
    doc: Object.assign({ name: 'new-item-1' }, doc), thuoc: {}, is_new: () => moi, dirty() {}, refresh_field() {},
    fields_dict: { barcodes: { grid: { add_custom_button: (t, f) => { frm.nut = f; } } } },
    add_child: o => { const d = {}; (frm.doc[o] = frm.doc[o] || []).push(d); return d; },
    set_df_property: (o, k, v) => { frm.thuoc[o + '.' + k] = v; },
    set_value: (o, v) => {
      if (frm.doc[o] === v) return Promise.resolve();
      frm.doc[o] = v;
      if (o === 'item_code' && !frm.doc.item_name) frm.doc.item_name = v; /* như item.js của ERPNext */
      if (on[o]) on[o](frm);
      return Promise.resolve();
    }
  };
  return frm;
}
async function go(frm, o, v) { frm.set_value(o, v); await nghi(); }
(async function () {
  let f = form({ item_group: 'Nhóm dụng cụ', stock_uom: 'Cái' }, true);
  on.refresh(f); on.onload_post_render(f); await nghi();
  assert.deepStrictEqual([f.doc.item_code, f.doc.item_name, f.doc.item_group, f.thuoc['item_code.read_only']], ['Máy cấp số khi lưu', '', '', 1]);
  await go(f, 'custom_ten_mat_hang', 'Phới lồng 35 cm');
  await go(f, 'item_group', 'Nhóm dụng cụ');
  await go(f, 'custom_quy_cach', 'Inox 304'); await go(f, 'custom_thuong_hieu', 'Zuvako');
  assert.strictEqual(f.doc.item_name, 'Phới lồng 35 cm');
  assert.strictEqual(f.doc.item_code, 'Máy cấp số khi lưu', 'form không được tự đếm số');
  assert.strictEqual(f.doc.custom_loai_hang, 'Khác (Công cụ dụng cụ, ...)');
  assert(!(f.doc.barcodes || []).length, 'hàng mua vào không tự sinh mã vạch');
  assert(/Không vào tên/.test(f.thuoc['custom_thuong_hieu.description']));

  f = form({}, true);
  await go(f, 'item_group', 'Nhóm bánh');
  await go(f, 'custom_ten_mat_hang', 'Bánh thử'); await go(f, 'custom_quy_cach', 'size 16cm');
  assert.strictEqual(f.doc.item_name, 'Bánh thử, size 16cm');
  assert.strictEqual(f.thuoc['custom_quy_cach.label'], 'Size');
  assert.strictEqual(f.doc.barcodes[0].barcode, '2000000000084', 'mã vạch nội bộ kế tiếp');

  /* Đổi nhóm từ bánh sang nguyên liệu thì tên dựng lại, không giữ phần nối. */
  await go(f, 'item_group', 'Nhóm nguyên liệu');
  assert.strictEqual(f.doc.item_name, 'Bánh thử');

  /* Trả lời của nhóm cũ về trễ thì bỏ. */
  f = form({ custom_ten_mat_hang: 'A', custom_quy_cach: 'B' }, true);
  f.set_value('item_group', 'Nhóm bánh'); const tre = hoi.splice(0);
  f.set_value('item_group', 'Nhóm dụng cụ'); await nghi();
  tre.forEach(x => x()); await nghi();
  assert.strictEqual(f.doc.item_name, 'A');

  /* Mã cũ chưa có ô Tên mặt hàng: điền hãng, quy cách không được đụng tới tên. */
  f = form({ name: 'CCDC00901', item_code: 'CCDC00901', item_name: 'Tên cũ', item_group: 'Nhóm dụng cụ' }, false);
  on.refresh(f); await nghi();
  await go(f, 'custom_quy_cach', 'X'); await go(f, 'custom_thuong_hieu', 'Y');
  assert.deepStrictEqual([f.doc.item_name, f.doc.item_code, f.thuoc['item_code.read_only']], ['Tên cũ', 'CCDC00901', 0]);
  f = form({ name: 'BAWC00901', item_code: 'BAWC00901', item_name: 'Tên cũ', item_group: 'Nhóm bánh' }, false);
  await go(f, 'custom_quy_cach', 'size 16cm');
  assert.strictEqual(f.doc.item_name, 'Tên cũ');

  /* Mã đã đổi tên sau khi khai ô Tên mặt hàng: điền hãng không được kéo tên cũ về. */
  f = form({ name: 'CCDC00902', item_code: 'CCDC00902', item_name: 'Tên mới', custom_ten_mat_hang: 'Tên cũ', item_group: 'Nhóm dụng cụ' }, false);
  await go(f, 'custom_thuong_hieu', 'Y');
  assert.strictEqual(f.doc.item_name, 'Tên mới');
  console.log('đạt');
})().catch(e => { console.error(e.stack); process.exit(1); });
