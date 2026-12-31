/* v1289 (Codex PR 1340): tách riêng từng ly, NẠP NGUYÊN app_bep.js, bấm đúng nút thu ngân bấm ở màn Tính tiền
 * và màn Sửa hoá đơn, qua hộp đá đường và hộp ghi chú thật, lưu, mở lại. Chỉ máy chủ là giả, tên và mã bịa.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --tach-ly */
'use strict';
const assert = require('assert');
const { run, g, tl } = require('./phan_quyen_a_1113.cjs');
const cho = async () => { for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r)); };
const mot = s => { const o = tl.querySelectorAll(s); assert.strictEqual(o.length, 1, 'mong đúng một ' + s + ', có ' + o.length); return o[0]; };
const bam = async o => { (typeof o === 'string' ? mot(o) : o).click(); await cho(); };
const than = () => tl.getElementById('vgbBody').innerHTML;
/* Máy chủ ghi lời dặn vào mô tả dòng: [đá, đường] rồi ※ ghi chú, đúng dạng màn đọc lại. */
const mon = { NUTR90002: ['Trà sữa mẫu', 'Trà', 65000], BAWC90001: ['Bánh mẫu dâu', 'Entremet', 90000] };
let goi = [], so = 0, bill = null, hetHan = false;
const dong = x => ({ name: 'dong-' + (++so), item_code: x.item_code, item_name: mon[x.item_code][0], item_group: mon[x.item_code][1], qty: x.qty, rate: x.rate, amount: x.qty * x.rate,
  description: mon[x.item_code][0] + (x.tuy_chon ? '\n[' + x.tuy_chon + ']' : '') + (x.ghi_chu ? '\n※ ' + x.ghi_chu : '') });
const ghi = ds => { bill.items = ds.map(dong); bill.grand_total = bill.net_total = bill.items.reduce((t, x) => t + x.amount, 0); };
const TC = { tc: [{ nhom: 'Đường', lua_chon: ['100% đường', '50% đường'], mac_dinh: '100% đường' }, { nhom: 'Đá', lua_chon: ['Đá bình thường', 'Ít đá'], mac_dinh: 'Đá bình thường' }], mon: {} };
g.reply = async (m, a) => {
  const t = m.split('.').pop(); goi.push([t, a || {}]);
  if (t === 'cau_hinh_ban_hang') return { quay: [{ ma: 'TCV', ten: 'Quầy mẫu', tai_cho: 'Tại chỗ', mang_ve: 'Mang về' }], nguon: [{ v: 'Tại chỗ', pt: ['Tiền mặt'] }], pt: [{ v: 'Tiền mặt', ten: 'Tiền mặt' }], tien_to: { TCV: 'TCV' } };
  if (t === 'pos_ds_tuy_chon') return TC;
  if (t === 'tao_don_tay') { bill = { doctype: 'Sales Invoice', name: 'HD-MAU-1', docstatus: 0, vgb_tam_tinh: 1, vgb_quay: 'TCV', custom_nguon: 'Tại chỗ', vgb_pt_thanh_toan: 'Tiền mặt', creation: '2026-12-31 09:00:00', posting_date: '2026-12-31', discount_amount: 0 }; ghi(JSON.parse(a.items)); return { name: bill.name, grand_total: bill.grand_total }; }
  if (t === 'pos_sua_don') { ghi(JSON.parse(a.items)); return { ok: 1 }; }
  if (m === 'frappe.client.get') return JSON.parse(JSON.stringify(bill));
  if (m === 'frappe.client.get_list') return a && a.doctype === 'Item' ? Object.keys(mon).map(k => ({ name: k, item_name: mon[k][0], item_group: mon[k][1], standard_rate: mon[k][2] })) : [];
  if (t === 'qua_cho_quay') return { ma: 'QMAU1', ten: 'Quà mẫu', mon: [{ item_code: 'BAWC90001', ten: 'Bánh mẫu dâu', qty: 1, rate: 90000 }] };
  if (t === 'xem_truoc') { const co = a.ma && !hetHan && JSON.parse(a.items).some(x => x.item_code === 'BAWC90001'); return co ? { tong_giam: 90000, ap: [{ ma: 'KM', loai: 'ctkm', ten: 'Quà mẫu', voucher: a.ma, giam: 90000 }], them_mon: [] } : { tong_giam: 0, ap: [], them_mon: [] }; }
  if (t === 'pos_ds_bill') return { bill: [], tam_cu: [] };
  return {};
};
const gui = t => { const c = goi.filter(x => x[0] === t); assert.strictEqual(c.length, 1, t + ' gửi ' + c.length + ' lần'); return JSON.parse(c[0][1].items); };
const gon = ds => ds.map(x => [x.item_code, x.qty, x.rate, x.tuy_chon, x.ghi_chu]);
const tomTat = x => { const r = JSON.parse(JSON.stringify(run(x))); return r.map(m => [m.item_code, m.qty, m.tc.join(', '), m.gc]); };
/* Chọn đá đường trong hộp thật rồi bấm Xong. */
async function chonTc(...ds) { for (const c of ds) await bam('[data-tc="' + c + '"]'); await bam('#tcXong'); assert.strictEqual(tl.querySelectorAll('.sh').length, 0, 'hộp đã đóng'); }

exports.main = async function () {
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=["System Manager","Sales User"];window.hoi=[];confirmSheet=async function(t,c){window.hoi.push(t);return true;};posQuyenBoMon=function(){return "tu_do";};');
  await run('cfgBanHang()'); run('posQuay=CFGBH.quay[0];posDon=posMoi();posDon.pt="Tiền mặt";');
  await run('go(scrPosQuay)'); await cho();

  /* Màn Tính tiền: chọn trà hai lần, bánh hai lần trong bảng Chọn món thật. */
  await bam('#posThem');
  const l = () => tl.body.querySelector('.shl');
  for (const ma of ['Trà sữa mẫu', 'Trà sữa mẫu', 'Bánh mẫu dâu', 'Bánh mẫu dâu']) { const r = l().querySelectorAll('.shi').filter(o => o.innerHTML.includes(ma)).slice(-1)[0]; assert(r, 'bảng có ' + ma); l().onclick({ target: r }); await cho(); }
  await bam('#shXong');
  assert.deepStrictEqual(tomTat('posDon.mon'), [['NUTR90002', 2, '', ''], ['BAWC90001', 2, '', '']]);
  await bam('[data-tach="0"]'); await chonTc('50% đường', 'Ít đá');
  assert(than().includes('50% đường'), 'dòng tách hiện lời dặn');
  assert.strictEqual(tl.querySelectorAll('[data-tach]').length, 1, 'còn một ly thì hết nút tách, bánh vẫn còn');
  /* Bánh không có đá đường: mở thẳng hộp ghi chú, gõ lời dặn. */
  await bam('[data-tach="2"]');
  const o = mot('#gcO'); o.value = 'Cắt sẵn'; if (o.oninput) o.oninput();
  await bam('#gcXong');
  /* Chọn thêm trà: cộng vào ly chưa dặn, không cộng vào ly 50% đường. */
  await bam('#posThem'); l().onclick({ target: l().querySelectorAll('.shi').filter(x => x.innerHTML.includes('Trà sữa mẫu')).slice(-1)[0] }); await cho(); await bam('#shXong');
  const mong = [['NUTR90002', 2, 65000, '', ''], ['NUTR90002', 1, 65000, '50% đường, Ít đá', ''], ['BAWC90001', 1, 90000, '', ''], ['BAWC90001', 1, 90000, '', 'Cắt sẵn']];
  await bam('#posLuu');
  assert.deepStrictEqual(gon(gui('tao_don_tay')), mong, 'dữ liệu gửi lưu ở màn Tính tiền');
  await bam('[data-y]');

  /* Mở lại hoá đơn vừa lưu, Sửa hoá đơn, tách ly thứ hai, đổi lời dặn, lưu. */
  await run('go(function(){return scrPosBill("HD-MAU-1");})'); await cho();
  assert(than().includes('50% đường') && !tl.querySelectorAll('[data-tach]').length, 'chỉ xem thì không có nút tách');
  const goc = bill.items.map(x => x.name), tong = bill.grand_total;
  await bam('#pbSua'); await bam('[data-tach="0"]'); await chonTc('Ít đá');
  await bam('[data-stc="2"]'); await chonTc('100% đường'); /* mức mặc định: gỡ 50%, giữ Ít đá */
  await bam('[data-sgc="1"]'); mot('#gcO').value = 'Mang đi'; await bam('#gcXong');
  await bam('#pbLuuSua');
  const ds = gui('pos_sua_don');
  assert.deepStrictEqual(ds.map(x => [x.dong_goc, x.tach_tu]), [[goc[0], ''], ['', goc[0]], [goc[1], ''], [goc[2], ''], [goc[3], '']], 'dòng gốc và dấu tách');
  assert.deepStrictEqual(gon(ds).map(x => x.slice(0, 2)), [['NUTR90002', 1], ['NUTR90002', 1], ['NUTR90002', 1], ['BAWC90001', 1], ['BAWC90001', 1]]);
  assert.deepStrictEqual([ds[0].tuy_chon, ds[1].tuy_chon, ds[2].tuy_chon, ds[1].ghi_chu, ds[2].ghi_chu, ds[4].ghi_chu], ['', 'Ít đá', 'Ít đá', 'Mang đi', '', 'Cắt sẵn'], 'lời dặn của ly nào ở ly đó');
  assert.strictEqual(bill.grand_total, tong, 'tổng không đổi');

  /* Mở lại lần nữa: từng ly đọc lại đúng, sửa rồi lưu không đổi gì thì gửi y nguyên. */
  const truoc = gon(ds); goi = [];
  await run('go(function(){return scrPosBill("HD-MAU-1");})'); await cho();
  await bam('#pbSua'); await bam('#pbLuuSua');
  assert.deepStrictEqual(gon(gui('pos_sua_don')), truoc, 'mở lại giữ đúng từng ly');

  /* Quà ví cùng mã món khách mua (Codex PR #1339): xoá dòng quà rồi bỏ mã, hoặc mã tự mất hiệu lực,
     thì bánh khách mua còn nguyên lời dặn, tiền đủ. */
  for (const cach of ['bỏ mã', 'mất hiệu lực', 'bớt rồi bỏ mã']) {
    goi = []; hetHan = false;
    run('posDon=posMoi();posDon.pt="Tiền mặt";posDon.khach_ma="KH-MAU";posDon.mon=[{item_code:"BAWC90001",ten:"Bánh mẫu dâu",qty:1,rate:90000,anh:"",nhom:"",tc:[],gc:"Cắt sẵn"},{item_code:"NUTR90002",ten:"Trà sữa mẫu",qty:1,rate:65000,anh:"",nhom:"Trà",tc:[],gc:""}];');
    await run('go(scrPosQuay,true)'); await cho();
    assert.deepStrictEqual(tomTat('posDon.mon').map(x => [x[0], x[1], x[3]]), [['BAWC90001', 1, 'Cắt sẵn'], ['NUTR90002', 1, ''], ['BAWC90001', 1, '']], 'quà vào dòng riêng');
    assert.strictEqual(than().split('Quà trong ví của khách').length, 2, 'đúng một dòng ghi là quà');
    if (cach === 'mất hiệu lực') hetHan = true;
    await bam(cach === 'bớt rồi bỏ mã' ? '[data-bot="2"]' : '[data-x="2"]');
    if (cach !== 'mất hiệu lực') { await bam('[data-kmbo]'); }
    assert.strictEqual(run('posDon.maVc'), '', cach + ': mã đã gỡ');
    await bam('#posLuu');
    assert.deepStrictEqual(gon(gui('tao_don_tay')), [['BAWC90001', 1, 90000, '', 'Cắt sẵn'], ['NUTR90002', 1, 65000, '', '']], cach + ': đủ món khách mua');
    assert.strictEqual(bill.grand_total, 155000, cach + ': đủ tiền');
    await bam('[data-y]');
  }
  console.log('tach_ly_trang: đạt');
};
if (require.main === module) exports.main().catch(e => { console.error(e); process.exitCode = 1; });
