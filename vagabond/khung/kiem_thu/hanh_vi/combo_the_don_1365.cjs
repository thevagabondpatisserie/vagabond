/* v1365: combo ở thẻ Tạo đơn, đi đúng chuỗi bấm của Sales. NẠP NGUYÊN app_bep.js; chỉ máy chủ và đồng hồ là giả, mã bịa.
 * Mở thẻ, bấm Thêm món, combo, chọn combo, chọn vị, OK, nhận tổng máy chủ, lưu nháp, Bỏ combo.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --combo-the-don */
'use strict';
const assert = require('assert');
const { run, g, tl } = require('./phan_quyen_a_1113.cjs');
const eq = assert.deepStrictEqual, sao = x => JSON.parse(JSON.stringify(x));
/* Đồng hồ giả: hẹn nào còn hiệu lực thì cho() chạy, đúng như trang chờ xong 0,35 giây. */
let hen = new Map(), so = 0;
g.setTimeout = (f, ms) => { if (ms > 2000) return 0; hen.set(++so, f); return so; };
g.clearTimeout = i => { hen.delete(i); };
const nghi = async () => { for (let i = 0; i < 20; i++) await new Promise(r => setImmediate(r)); };
const cho = async () => { await nghi(); const ds = [...hen.values()]; hen.clear(); ds.forEach(f => f()); await nghi(); };
const mot = s => { const o = tl.querySelectorAll(s); assert.strictEqual(o.length, 1, 'mong đúng một ' + s + ', có ' + o.length); return o[0]; };
const bam = async o => { (typeof o === 'string' ? mot(o) : o).click(); await nghi(); };
/* DOM giả giữ innerHTML lúc dựng, không ghép phần con đổi sau: đọc thêm đúng hai chỗ máy chủ điền vào (số giảm, tổng). */
const the = () => mot('.hk-kb').innerHTML;
const chuGiam = () => tl.querySelectorAll('[data-combochu]').map(o => o.textContent);
const tong = () => mot('.hk-tongw').innerHTML;
const m = x => ({ item_code: x, ten_mon: 'Vị ' + x, so_luong: 4, gia_goc: 160000, anh: '' });
const CB = { combo: 1, name: 'CB-MAU', ten: 'Combo mẫu hai vị', kieu: 'Gia tron goi', gia_combo: 1100000, anh: '', bat_buoc: [],
  nhom_ds: [{ ten: 'Vị', toi_thieu: 2, toi_da: 2, mon: [m('A'), m('B'), m('D')] }] };
const LE = { ma: 'A', ten: 'Vị A', gia: 160000, anh: '' };
let goi = [], loi = '', cham = null;
const gui = ten => goi.filter(x => x[0].endsWith('.' + ten)).map(x => x[1]);
const cuoi = ten => JSON.parse(gui(ten).slice(-1)[0].du_lieu);
const mon = p => p.mon.map(x => [x.ma, x.sl]);
/* Máy chủ giả tính lại từ đúng gói trang gửi lên: trang quên gửi combo thì tổng không giảm, ca đỏ. */
function tinh(p) {
  const combo = (p.combo || []).map(c => Object.assign({}, c, { giam: loi ? 0 : 180000 * c.so_bo, loi: loi, cho: 0 }));
  const hang = p.mon.reduce((t, x) => t + x.sl * 160000, 0), giam = combo.reduce((t, c) => t + c.giam, 0);
  return { tong: { tien_mon: hang, giam, tong: hang - giam, phi_khach: 0 }, mon: p.mon, combo, loi: loi ? [loi] : [], thieu: [], qua_tang: [], qua_doi: 0, qua_lai: 0 };
}
g.reply = async (ten, a) => {
  const t = ten.split('.').pop(); goi.push([ten, sao(a || {})]);
  if (t === 'mo_tao_don') return { ma: '', trang_thai: 'Nháp', ht: { kenh: 'khac', ten_kenh: 'Quầy', nguon: 'Khác' }, p: { mon: [], tai_quay: 1, cua_hang: 'CH', nguoi_nhan_la_nguoi_dat: 1 },
    cua_hang: [{ ma: 'CH', ten: 'Cửa hàng mẫu' }], sales: [], thanh_toan: [{ ma: 'tien_mat', ten: 'Tiền mặt', dung: 1 }], khung_gio: [], tong: { tien_mon: 0, giam: 0, tong: 0, phi_khach: 0 }, dia_nia: [], da_len: [] };
  if (t === 'tim_mon') return +a.combo ? [CB, LE] : [LE];
  if (t === 'xem_tong') { if (cham) await cham; return tinh(JSON.parse(a.du_lieu)); }
  if (t === 'luu_nhap') return { ma: 'NHAP-MAU', phien_ban: '1', p: JSON.parse(a.du_lieu) };
  return {};
};
async function chonTrongBang(chu) {
  await bam('[data-themmon]');
  const l = mot('.shl'), o = l.querySelectorAll('.shi').filter(x => x.innerHTML.includes(chu));
  assert.strictEqual(o.length, 1, 'bảng chọn món có đúng một ' + chu);
  l.onclick({ target: o[0] }); await nghi();
}
const vi = i => bam('[data-cbm="' + i + '"]');

exports.main = async function () {
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=["System Manager","Sales User"];window.tin=[];toast=function(x){window.tin.push(x);};');
  await run('go(function(){return scrTaoDonNgoai("");},true)'); await cho();
  assert(the().includes('Thêm món, combo'), 'thẻ mở, có lối thêm combo');

  /* 1. Một bánh lẻ, rồi combo: chưa đủ vị thì bấm OK không thêm gì. */
  await chonTrongBang('160.000 đ'); await cho();
  eq(mon(cuoi('xem_tong')), [['A', 1]]);
  await chonTrongBang('Combo mẫu hai vị'); assert(mot('.sh').innerHTML.includes('thêm vào đơn'));
  await vi(0); await bam('#cbcOk'); assert(!the().includes('data-bocombo'), 'một vị chưa đủ');
  let xong; cham = new Promise(r => { xong = r; }); await vi(1); await bam('#cbcOk'); eq(tl.querySelectorAll('.sh').length, 0, 'chọn xong bảng đóng');
  eq(chuGiam(), ['Đang tính giá combo...'], 'chưa có số máy chủ'); cham = null; xong();

  /* 2. Gói gửi máy chủ mang đủ bánh và combo; số giảm, tổng hiện theo máy chủ. */
  await cho(); let p = cuoi('xem_tong');
  eq([mon(p), p.combo.map(c => [c.ma, c.so_bo, c.chon.map(x => x.item_code)])], [[['A', 5], ['B', 4]], [['CB-MAU', 1, ['A', 'B']]]]);
  eq(chuGiam(), ['Giảm 180.000 đ']); assert(tong().includes('1.260.000'), 'thẻ hiện tổng máy chủ trả');

  /* 3. Thêm đúng combo đó lần nữa: hai bộ. Nháp tự lưu mang combo. */
  await chonTrongBang('Combo mẫu hai vị'); await vi(0); await vi(1); await bam('#cbcOk'); await cho();
  assert(the().includes('Combo mẫu hai vị x2')); eq(chuGiam(), ['Giảm 360.000 đ']); await cho();
  p = cuoi('luu_nhap'); eq([mon(p), p.combo[0].so_bo], [[['A', 9], ['B', 8]], 2], 'nháp giữ combo');

  /* 4. Bớt bánh của combo: máy chủ báo thiếu thì thẻ hiện đúng câu đó, không hiện giảm. */
  loi = 'đơn còn thiếu 1 Vị B'; await bam('[data-bot="1"]'); await cho();
  eq(chuGiam(), ['Chưa giảm: đơn còn thiếu 1 Vị B']); loi = '';
  await bam('[data-them="1"]'); await cho(); eq(chuGiam(), ['Giảm 360.000 đ']);

  /* 5. Bấm Bỏ combo: bánh của combo ra hết, bánh lẻ còn nguyên, máy chủ nhận đơn không combo. */
  await bam('[data-bocombo]'); await cho(); p = cuoi('xem_tong');
  eq([mon(p), p.combo], [[['A', 1]], []]); assert(!the().includes('data-bocombo') && tong().includes('160.000'));
  console.log('combo-the-don: đạt');
};
