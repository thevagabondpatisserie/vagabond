/* v1142 hành vi: Gom yêu cầu mua chốt hàng về nhiều kho. Nạp thật các hàm của 70-gom-mua.js.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/gom_theo_kho_1142.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const MA = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/70-gom-mua.js'), 'utf8');
const TAO = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/04-tao-phieu.js'), 'utf8');
const DON = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/16-mua-hang.js'), 'utf8');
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
const mon = (ma, kho) => ({ ma, ten: 'Món ' + ma, dvt: 'Hộp', xin: 5, mua: 5, gia: 10, thue: 8, hang: [], hang_chon: -1,
  phieu: kho.map((k, i) => ({ phieu: 'P' + i, dong: ma + i, xin: 5, kho: k })) });
function moi(nhom, tra) {
  const g = { console, JSON, Math, Number, String, Object, Array, isNaN, GM: { d: { nhom: [nhom] }, sua: {}, hang: {}, dan: {}, dvm: {}, trung: {} }, poXem: null, poNhom: 'xong', poTim: 'cũ',
    hoi: '', mo: [], busy: () => 0, toast: () => 0, money: String, num: String, h: String, errMsg: e => { throw e; },
    confirmSheet: async (t, m) => { g.hoi = m; return true; }, api: async () => tra, go: f => g.mo.push(f), scrDonMua: 'DANH SÁCH', scrDonMuaXem: 'MỘT ĐƠN', scrGomMua: async () => 0 };
  vm.createContext(g);
  vm.runInContext(['function gmGiuSua', 'function gmSoMua', 'function gmTimHang', 'function gmPhan', 'function gmDongChot', 'function gmChoMua', 'function gmCacKho',
    'function gmTienMon', 'function gmGiaPhan', 'function gmTien', 'function gmThue', 'function gmDauTrung', 'function gmConTrung', 'async function gmChot'].map(t => lay(t, MA)).join('\n') + '\n' + lay('function pvRutGon', TAO), g);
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
  /* Codex PR 1129: mua ít hơn tổng xin thì kho không được chia hàng không tính; giống chia_so ở máy chủ. */
  const dem = (sl, kho) => { const x = moi(hai, {}); x.GM.sua.X = sl; return JSON.stringify(x.gmCacKho({ mon: [mon('X', kho)] })); };
  assert.equal(dem(5, ['A', 'B']), '["A"]');
  assert.equal(dem(6, ['A', 'B']), '["A","B"]');
  assert.equal(dem(20, ['A', 'B', 'C']), '["A","B","C"]');
  assert.equal(dem(12, ['A', 'B', 'C']), '["A","B","C"]');
  assert.equal(dem(10, ['A', 'B', 'C']), '["A","B"]');
  /* Codex PR 1129: đơn có nhiều kho thì đầu đơn và danh sách chỉ ghi vài kho rồi đếm. */
  assert.equal(g.pvRutGon(['K1', 'K2', 'K3', 'K4'], 2, 'kho'), 'K1, K2 và 2 kho nữa');
  assert.equal(g.pvRutGon(['a', 'b'], 1), 'a và 1 tờ nữa');
  ["pvRutGon(d.kho, 2, 'kho')", "pvRutGon(khoNhan, 2, 'kho')"].forEach(x => assert(DON.includes(x), x));
  console.log('gom_theo_kho_1142: đạt');
})().catch(e => { console.error(e.stack); process.exit(1); });
