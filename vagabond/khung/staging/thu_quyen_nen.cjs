// Kiểm quyền đọc phụ: chỉ bỏ khi server nói rõ false, lỗi thật vẫn truyền lên.
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const assert = require('assert/strict');
const source = fs.readFileSync(path.join(__dirname, '../../public/js/bep/01-khung-app.js'), 'utf8');
const code = source.slice(source.indexOf('function nenCoQuyen('));
(async () => {
  const calls = [];
  const ctx = {S: {}, Promise, getList: (dt, args) => { calls.push({dt,args}); return Promise.resolve(['A']); }};
  vm.createContext(ctx); vm.runInContext(code, ctx);
  assert.equal(ctx.nenCoQuyen('ban_hang'), true);
  await ctx.nenDemDanhSach('Item', {q:1}); assert.equal(calls.length, 1);
  ctx.S.quyenNen = {ban_hang:false, doc:{Item:false}};
  assert.equal(ctx.nenCoQuyen('ban_hang'), false);
  assert.equal((await ctx.nenDemDanhSach('Item', {})).length, 0); assert.equal(calls.length, 1);
  ctx.S.quyenNen.doc.Item = true;
  await ctx.nenDemDanhSach('Item', {q:2}); assert.deepEqual(calls[1], {dt:'Item',args:{q:2}});
  ctx.getList = () => Promise.reject(new Error('network'));
  await assert.rejects(ctx.nenDemDanhSach('Item', {}), /network/);
  // v1113: ô Báo cáo tổng hợp do danh_ba_o.tinh_o ở máy chủ quyết. Chạy phép Python thật:
  // máy chủ nói rõ true/false thì theo đó, vai Sales không lật lại được false.
  const {tinh} = require('../kiem_thu/hanh_vi/du_lieu_o_1113.cjs');
  for (const [cap, vai, expected] of [[true,[],true],[false,['Sales User'],false],[null,['Sales User'],true],[null,[],false]]) {
    const ma = tinh(vai, {quyen_nen: cap === null ? null : {bao_cao: cap}}).ma;
    assert.equal(ma.includes('BCHUB'), expected, JSON.stringify([cap, vai]));
  }
  console.log('PASS quyen nen: explicit false, legacy fallback, permitted read, error propagation');
})().catch(e => {console.error(e);process.exitCode=1;});
