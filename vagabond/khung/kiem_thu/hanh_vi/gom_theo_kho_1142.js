/* v1142 hành vi: Gom yêu cầu mua chốt hàng về nhiều kho. Nạp thật các hàm của 70-gom-mua.js.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/gom_theo_kho_1142.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const MA = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/70-gom-mua.js'), 'utf8');
function lay(dau) {
  const i = MA.indexOf(dau + '(');
  assert(i >= 0, 'thiếu ' + dau);
  let sau = 0;
  for (let j = MA.indexOf('{', i); j < MA.length; j++) {
    if (MA[j] === '{') sau++;
    else if (MA[j] === '}' && !--sau) return MA.slice(i, j + 1);
  }
  throw new Error(dau);
}
const mon = (ma, kho) => ({ ma, ten: 'Món ' + ma, dvt: 'Hộp', xin: 5, mua: 5, gia: 10, thue: 8, hang: [], hang_chon: -1,
  phieu: kho.map((k, i) => ({ phieu: 'P' + i, dong: ma + i, xin: 5, kho: k })) });
function moi(nhom, tra) {
  const g = { console, JSON, Math, Number, String, Object, Array, isNaN, GM: { d: { nhom: [nhom] }, sua: {}, hang: {}, dan: {} }, poXem: null, poNhom: 'xong', poTim: 'cũ',
    hoi: '', mo: [], busy: () => 0, toast: () => 0, money: String, num: String, h: String, errMsg: e => { throw e; },
    confirmSheet: async (t, m) => { g.hoi = m; return true; }, api: async () => tra, go: f => g.mo.push(f), scrDonMua: 'DANH SÁCH', scrDonMuaXem: 'MỘT ĐƠN', scrGomMua: async () => 0 };
  vm.createContext(g);
  vm.runInContext(['function gmGiuSua', 'function gmSoMua', 'function gmTimHang', 'function gmPhan', 'function gmDongChot', 'function gmChoMua', 'function gmCacKho',
    'function gmTienMon', 'function gmTien', 'function gmThue', 'async function gmChot'].map(lay).join('\n'), g);
  return g;
}
(async () => {
  const hai = { ncc: 'A', ten_ncc: 'Nhà A', so_phieu: 2, mon: [mon('S1', ['Kho 1']), mon('S2', ['Kho 2', 'Kho 1'])] };
  let g = moi(hai, { don: 'PO1', cac_don: ['PO1', 'PO2'], ghi_chu: '' });
  await g.gmChot(hai);
  assert(g.hoi.includes('Hàng về 2 kho: Kho 1, Kho 2. Mỗi kho một đơn mua riêng'), g.hoi);
  assert.deepEqual([g.mo[0], g.poNhom, g.poTim], ['DANH SÁCH', '', ''], 'hai đơn: mở danh sách, bỏ lọc cũ');
  g = moi(hai, { don: 'PO1', cac_don: ['PO1'], ghi_chu: '' });
  g.GM.sua.S2 = 0;
  await g.gmChot(hai);
  assert(!g.hoi.includes('Mỗi kho'), 'món gõ 0 không kéo thêm kho');
  assert.deepEqual([g.mo[0], g.poXem], ['MỘT ĐƠN', 'PO1']);
  console.log('gom_theo_kho_1142: đạt');
})().catch(e => { console.error(e.stack); process.exit(1); });
