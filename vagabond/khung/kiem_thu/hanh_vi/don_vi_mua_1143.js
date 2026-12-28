/* v1143 hành vi: đơn vị mua gợi ý ở màn tạo Yêu cầu mua hàng và Gom yêu cầu mua. Nạp thật các hàm của 04 và 70.
 * Chạy qua thu_don_vi_mua_1143.py (truyền bảng NHAM để màn và máy chủ cùng một phép). */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const doc = n => fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep', n), 'utf8');
const TAO = doc('04-tao-phieu.js'), GOM = doc('70-gom-mua.js');
function lay(dau, MA) {
  const i = MA.indexOf(dau + '(');
  assert(i >= 0, 'thiếu ' + dau);
  let sau = 0;
  for (let j = MA.indexOf('{', i); j < MA.length; j++) {
    if (MA[j] === '{') sau++;
    else if (MA[j] === '}' && !--sau) return MA.slice(i, j + 1);
  }
  throw new Error(dau);
}
const CHAI = { dvt: 'Chai', he_so: 900 }, UOMS = [{ uom: 'ML', cf: 1 }, { uom: 'Chai', cf: 900 }];
function moi(gy, loai) {
  const g = { console, JSON, Math, Number, String, Object, Array, isNaN, S: { draft: { type: loai || 'Purchase', time: '08:00', items: [] } }, GM: { sua: {} }, goi: [], hoi: '',
    num: String, h: String, hm: String, kl: (s, d) => s + ' ' + d, hcLocDvt: u => u, xinMaChung: async r => r, tonKhoTong: async () => ({}),
    confirmSheet: async (t, m) => { g.hoi = m; return false; },
    api: async (m, a) => { g.goi.push([m, a.ma_hang]); if (gy instanceof Error) throw gy; return { mon: gy }; },
    getList: async dt => dt === 'Item' ? [{ name: 'DAU', item_name: 'Dầu mẫu', stock_uom: 'ML' }] : [{ parent: 'DAU', uom: 'Chai', conversion_factor: 900 }] };
  vm.createContext(g);
  vm.runInContext(['async function buildItems', 'async function dvmLay', 'function dvmNghi', 'function dvmKhoi', 'function dvmVe', 'async function dvmTai', 'async function dvmHoi'].map(t => lay(t, TAO)).join('\n') + '\n' + lay('function gmDonViNho', GOM), g);
  return g;
}
(async () => {
  let g = moi({ DAU: CHAI });
  let it = (await g.buildItems([{ item_code: 'DAU' }]))[0];
  assert.deepEqual([it.uom, it.cf, it.qty], ['Chai', 900, 1], 'món mới tự ra Chai');
  assert.equal(g.goi[0][0], 'vagabond.don_vi_mua.goi_y');
  it = (await g.buildItems([{ item_code: 'DAU', uom: 'ML', qty: 3 }]))[0];
  assert.deepEqual([it.uom, it.qty], ['ML', 3], 'mẫu đã ghi ML thì giữ, chỉ nhắc');
  const d = g.S.draft; d.items = [it];
  assert(/đang xin 3 ML/.test(g.dvmKhoi(d, it, 0)) && /Đổi thành 3 Chai/.test(g.dvmKhoi(d, it, 0)));
  assert.equal(await g.dvmHoi(d), false); assert(/Dầu mẫu: đang xin 3 ML, thường mua theo Chai 900 ML/.test(g.hoi), g.hoi);
  it.uom = 'Chai'; it.cf = 900; g.hoi = '';
  assert.equal(g.dvmKhoi(d, it, 0), ''); assert.equal(await g.dvmHoi(d), true); assert.equal(g.hoi, '', 'đúng đơn vị thì không hỏi');

  g = moi(new Error('mất mạng'));
  assert.equal((await g.buildItems([{ item_code: 'DAU' }]))[0].uom, 'ML', 'gợi ý hỏng vẫn lên được phiếu');
  g = moi({ DAU: CHAI }, 'Material Transfer');
  assert.equal((await g.buildItems([{ item_code: 'DAU' }]))[0].uom, 'ML'); assert.equal(g.goi.length, 0, 'phiếu chuyển kho không dùng đơn vị mua');

  /* Bản nháp cũ chưa có ô mua: đọc bù rồi nhắc. */
  g = moi({ DAU: CHAI });
  const o = { innerHTML: '' }, cu = { item_code: 'DAU', item_name: 'Dầu mẫu', stock_uom: 'ML', uom: 'ML', cf: 1, qty: 3, uoms: UOMS };
  g.S.draft.items = [cu];
  await g.dvmTai({ querySelector: () => o }, g.S.draft);
  assert(/Kiểm lại đơn vị/.test(o.innerHTML), 'nháp cũ cũng được nhắc');

  JSON.parse(process.argv[2]).forEach(([so, cf, y, co]) => assert.equal(g.dvmNghi(g.S.draft,
    { qty: so, cf, mua: { dvt: 'X', he_so: y }, uoms: [{ uom: 'X', cf: y }] }), co, 'cùng phép với máy chủ: ' + [so, cf, y]));

  const m = { ma: 'DAU', dvt: 'ML', don_vi_nho: { dvt: 'Chai', he_so: 900, nen: 5400, phieu: [{ phieu: 'P1', so: 3, dvt: 'ML' }] } };
  assert(/P1 xin 3 ML/.test(g.gmDonViNho(m)) && /data-gmdonvi="DAU"[^>]*>Tính theo Chai: mua 5400 ML/.test(g.gmDonViNho(m)));
  g.GM.sua.DAU = 5400;
  assert(/đang tính là 3 Chai/.test(g.gmDonViNho(m)) && !/data-gmdonvi/.test(g.gmDonViNho(m)), 'bấm rồi thì hết nút');
  assert.equal(g.gmDonViNho({ ma: 'A' }), '');
  console.log('don_vi_mua_1143: đạt');
})().catch(e => { console.error(e); process.exit(1); });
