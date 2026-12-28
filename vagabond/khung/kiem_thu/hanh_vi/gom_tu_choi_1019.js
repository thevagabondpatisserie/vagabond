/* v1035 hành vi: từ chối ngay trong Gom yêu cầu mua, dải trần tiền, món vừa từ chối.
 * Nạp thật các hàm của 70-gom-mua.js. Chạy: node vagabond/khung/kiem_thu/hanh_vi/gom_tu_choi_1019.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const MA = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/70-gom-mua.js'), 'utf8');
const lay = t => { const i = MA.indexOf(t); assert(i >= 0, 'thiếu ' + t); return MA.slice(i, MA.indexOf('\n}\n', i) + 3); };
const M = () => ({ ma: 'BO', ten: 'Bơ <giả>', dvt: 'Gram', xin: 3000, ton: 5000, cho_ve: 200, phieu: [{ phieu: 'P1', dong: 'r1', xin: 1000, bo_phan: 'Bếp' }, { phieu: 'P2', dong: 'r2', xin: 2000, may: 1 }] });
function moi(chon, go) {
  const ghi = { api: [], hoi: [], ve: 0, toast: [] };
  const g = { console, JSON, Math, Number, String, Object, ghi, GM: { d: 1, sua: { BO: 5 }, hang: { BO: 1 }, dan: { BO: 1 }, dvm: { BO: 1 }, du: {} }, gmTimMon: ma => ma === 'BO' ? M() : null,
    h: s => String(s).replace(/</g, '&lt;'), kl: (v, d) => v + ' ' + d, num: String, money: String, busy: () => 0, toast: t => ghi.toast.push(t), errMsg: e => e.message,
    scrGomMua: async () => { ghi.ve++; }, gmNutDu: (k, t) => '[' + k + ':' + t + ']', promptSheet: async () => go,
    hoiChon: async (t, m, ds) => { ghi.hoi.push(m); ghi.k = Array.from(ds, x => x.k); return chon; }, api: async (f, a) => { if (go === 'HONG') throw new Error('vừa chốt'); ghi.api.push([f, a.ma, a.ly_do, a.dong]); ghi.cho = JSON.parse(a.cho); } };
  vm.createContext(g);
  vm.runInContext(MA.match(/var GM_NUT_TC = .*\n/)[0] + ['function gmDuTon', 'async function gmTuChoi', 'function gmKhoiTuChoi', 'function gmKhoiTru', 'function gmChoMua'].map(lay).join('\n'), g);
  return g;
}
(async () => {
  let g = moi('Trùng với phiếu khác');
  await g.gmTuChoi('BO', '');
  assert.deepEqual(g.ghi.api, [['vagabond.gom_mua.tu_choi', 'BO', 'Trùng với phiếu khác', null]]);
  assert.deepEqual(Object.entries(g.ghi.cho), [['r1', 1000], ['r2', 2000]], 'gửi kèm số đã thấy của từng phiếu');
  assert(g.ghi.hoi[0].includes('3000 Gram') && g.ghi.k[0].includes('Kho tổng còn 5000') && g.ghi.ve === 1);
  assert.deepEqual([g.GM.sua.BO, g.GM.hang.BO], [undefined, undefined], 'số đã sửa của món bị từ chối được bỏ');
  g = moi('Trùng với phiếu khác'); await g.gmTuChoi('BO', 'r2');
  assert.deepEqual(Object.entries(g.ghi.cho), [['r2', 2000]], 'một phiếu thì chỉ gửi số của phiếu đó');
  assert.deepEqual([g.ghi.api[0][3], g.ghi.hoi[0].includes('2000 Gram'), g.GM.hang.BO], ['r2', true, 1], 'một phiếu: đúng số, giữ hãng đang chọn cho phiếu còn lại');
  g = moi('__khac', '  Hết mùa '); await g.gmTuChoi('BO', ''); assert.equal(g.ghi.api[0][2], 'Hết mùa');
  for (const c of [[null], ['__khac', ''], ['__khac', '   ']]) { g = moi(...c); await g.gmTuChoi('BO', ''); assert.equal(g.ghi.api.length, 0, 'không lý do thì không gửi'); }
  g = moi('Trùng với phiếu khác', 'HONG'); await g.gmTuChoi('BO', '');
  assert.deepEqual([g.ghi.toast[0], g.ghi.ve, g.GM.sua.BO], ['vừa chốt', 0, 5], 'hỏng thì giữ nguyên màn và số đã sửa');

  g = moi();
  assert.deepEqual([[5000, 3000, 0], [2999, 3000, 0], [0, 0, 0], [5000, 3000, 1]].map(x => g.gmDuTon({ ton: x[0], xin: x[1], phieu: [{ may: x[2] }] })), [true, false, false, false]);
  assert.equal(g.gmKhoiTru({}), '');
  const t = { gia_tri: 90, tran: 80, hoan: [{ ten: 'Đường <giả>', con_ngay: 4, tien: 7 }] };
  let v = g.gmKhoiTru({ du_tru: t });
  assert(v.includes('90 đ') && v.includes('trần 80 đ') && v.includes('hoãn 1 món') && !v.includes('Đường'));
  g.GM.du.hoan = 1; v = g.gmKhoiTru({ du_tru: t }); assert(v.includes('Đường &lt;giả>') && v.includes('còn đủ 4 ngày'));
  assert(!g.gmKhoiTru({ du_tru: { gia_tri: 90, tran: 0, hoan: [] } }).includes('trần'), 'chưa đặt trần thì không nói trần');
  assert.equal(g.gmKhoiTuChoi({ tu_choi: [] }), '');
  g.GM.du.tuchoi = 1; v = g.gmKhoiTuChoi({ tu_choi: [{ dong: 'r9', phieu: 'P9', ten: 'Bơ', xin: 5, dvt: 'Gram', bo_phan: 'Bếp', ly_do: 'Trùng' }] });
  assert(v.includes('data-gmlai="r9"') && v.includes('data-gmlaip="P9"') && v.includes('Trả lại') && v.includes('Trùng'));
  console.log('gom_tu_choi_1019: đạt');
})().catch(e => { console.error(e.stack); process.exit(1); });
