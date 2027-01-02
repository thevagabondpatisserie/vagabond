/* v1021 hành vi: xin mua chỉ dùng mã chung. Nạp thật hai hàm của 04-tao-phieu.js, máy chủ là bảng giả.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/xin_ma_chung_1017.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const MA = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/04-tao-phieu.js'), 'utf8');
const lay = t => { const i = MA.indexOf(t); assert(i >= 0, 'thiếu ' + t); return MA.slice(i, MA.indexOf('\n}\n', i) + 3); };
const ITEM = [{ name: 'CHUNG', stock_uom: 'ML' }, { name: 'HX', stock_uom: 'ML', vgb_ma_chung: 'CHUNG' }, { name: 'HY', stock_uom: 'ML', vgb_ma_chung: 'CHUNG' },
  { name: 'HG', stock_uom: 'Gram', vgb_ma_chung: 'CHUNG' }, { name: 'DUONG', stock_uom: 'Gram' }];
const UOM = [['CHUNG', 'Hộp', 1000], ['HX', 'Hộp', 1000], ['HY', 'Hộp', 500], ['HG', 'Hộp', 1000], ['DUONG', 'Kg', 1000]];
const BIN = [['CHUNG', 2000, 'ML'], ['HX', 5000, 'ML'], ['HY', -300, 'ML'], ['HG', 700, 'Gram']];
function moi(loai) {
  const g = { KHO_TONG: 'Kho tổng 307 - TV', console, JSON, Math, Number, Object, S: { draft: { type: loai, time: '08:00' } }, hm: x => x, hcLaCan: () => false };
  g.num = n => String(n); g.h = x => String(x);
  g.getList = async (dt, a) => {
    if (dt === 'Bin') return BIN.map(x => ({ item_code: x[0], actual_qty: x[1], stock_uom: x[2] }));
    if (dt === 'Item' && !a.filters.name) return ITEM.filter(x => x.vgb_ma_chung);
    const f = a.filters, co = v => (f.name || f.parent || f.item_code)[1].indexOf(v) >= 0;
    if (dt === 'Item') return ITEM.filter(x => co(x.name) && (!f.vgb_ma_chung || x.vgb_ma_chung)).map(x => Object.assign({ item_name: x.name }, x));
    if (dt === 'UOM Conversion Detail') return UOM.filter(x => co(x[0])).map(x => ({ parent: x[0], uom: x[1], conversion_factor: x[2] }));
    return [];
  };
  vm.createContext(g);
  vm.runInContext(lay('function hcLocDvt') + lay('async function xinMaChung') + lay('async function tonKhoTong') + lay('function tonDong') + lay('async function dvmLay') + lay('async function buildItems'), g);
  return g;
}
(async () => {
  const ra = async (reqs, cu, loai) => Array.from(await moi(loai || 'Purchase').buildItems(reqs, cu), x => [x.item_code, x.qty, x.uom, x.boDvt || '']);
  assert.deepEqual(await ra([{ item_code: 'HX', qty: 3, uom: 'Hộp' }, { item_code: 'DUONG', qty: 2, uom: 'Kg' }]),
    [['CHUNG', 3, 'Hộp', ''], ['DUONG', 2, 'Kg', '']], 'mẫu cũ ghi mã theo hãng: ra mã chung, giữ số');
  assert.deepEqual(await ra([{ item_code: 'HY', qty: 3, uom: 'Hộp' }]), [['CHUNG', 0, 'Hộp', 'Hộp']], 'Hộp 500 không thành Hộp 1.000: gõ lại');
  assert.deepEqual(await ra([{ item_code: 'HG', qty: 3, uom: 'Hộp' }]), [['CHUNG', 0, 'Hộp', 'Hộp']], 'khác đơn vị kho: gõ lại');
  assert.deepEqual(await ra([{ item_code: 'HX', qty: 3, uom: 'Hộp' }, { item_code: 'CHUNG', qty: 2, uom: 'Hộp' }]), [['CHUNG', 5, 'Hộp', '']], 'hai mã về một: cộng');
  assert.deepEqual(await ra([{ item_code: 'CHUNG', qty: 2, uom: 'Hộp' }, { item_code: 'HY', qty: 2, uom: 'Hộp' }]), [['CHUNG', 0, 'Hộp', 'Hộp']], 'một phần không quy được: gõ lại cả');
  const cu = [{ item_code: 'CHUNG', qty: 4, uom: 'Hộp' }, { item_code: 'HX', qty: 6, uom: 'Hộp' }];
  assert.deepEqual(await ra([{ item_code: 'CHUNG' }, { item_code: 'HX' }], cu), [['CHUNG', 10, 'Hộp', '']], 'bản nháp đang có cả hai mã: không mất số nào');
  assert.deepEqual(await ra([{ item_code: 'HX' }]), [['CHUNG', 1, 'ML', '']], 'quét mã vạch hộp theo hãng');
  assert.deepEqual(await ra([{ item_code: 'HX', qty: 3, uom: 'Hộp' }], [], 'Material Transfer'), [['HX', 3, 'Hộp', '']], 'chuyển kho vẫn dùng mã đang còn tồn');
  const m = moi('Purchase'), ton = await m.tonKhoTong('Purchase');
  assert.equal(ton.CHUNG, 7000, 'mã chung cộng tồn mã hãng cùng đơn vị, bỏ mã âm và mã khác đơn vị');
  assert.equal((await m.tonKhoTong('Material Transfer')).CHUNG, 2000, 'chuyển kho: tồn của đúng mã đó');
  assert.equal((await m.buildItems([{ item_code: 'CHUNG' }]))[0].ton, 7000, 'bước nhập số lượng cùng một số');
  assert(/Kho tổng còn 7000 ML/.test(m.tonDong(ton, { name: 'CHUNG', stock_uom: 'ML' })));
  assert(/Kho tổng hết/.test(m.tonDong(ton, { name: 'DUONG', stock_uom: 'Gram' })));
  assert.equal(m.tonDong(null, { name: 'CHUNG', stock_uom: 'ML' }), '', 'chưa đọc được tồn thì không báo hết');
  assert(/if \(d\.type === 'Purchase'\) \{ f\.is_purchase_item = 1; f\.vgb_ma_chung = \['is', 'not set'\]; \}/.test(MA));
  console.log('xin_ma_chung_1017: đạt');
})().catch(e => { console.error(e); process.exit(1); });
