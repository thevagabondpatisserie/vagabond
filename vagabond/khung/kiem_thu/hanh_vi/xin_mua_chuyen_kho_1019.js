/* v1035 hành vi: gửi yêu cầu mua món Kho tổng còn đủ thì đề nghị xin chuyển kho.
 * Nạp thật các hàm của 04-tao-phieu.js, máy chủ và hộp hỏi là bản giả.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/xin_mua_chuyen_kho_1019.js */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert/strict');
const MA = fs.readFileSync(path.resolve(__dirname, '../../../public/js/bep/04-tao-phieu.js'), 'utf8');
const lay = t => { const i = MA.indexOf(t); assert(i >= 0, 'thiếu ' + t); return MA.slice(i, MA.indexOf('\n}\n', i) + 3); };
const KT = 'Kho tổng 307 - TV', KB = 'Kho bếp giả - TV';
const mon = (ma, qty, x) => Object.assign({ item_code: ma, item_name: 'Món ' + ma, qty, uom: 'Kg', stock_uom: 'Gram', cf: 1000, note: '' }, x);
/* bin: [mã, tồn]; con: mã theo hãng về mã chung; chon: lựa chọn bấm lần lượt */
function moi(o) {
  const luu = {}, ghi = { kem: [], hoi: [], gui: [], toast: [], doc: 0 };
  const chon = (o.chon || []).slice();
  const g = { console, JSON, Math, Number, Object, Promise, ghi, COMPANY: 'TV', S: { user: 'u', wh: [KT, KB, 'Kho khác - TV'], draft: o.d },
    localStorage: { getItem: k => (o.nho && o.nho[k]) || luu[k] || null, setItem: (k, v) => { luu[k] = v; } }, luu,
    h: x => String(x), num: String, hm: x => x || '', today: () => '2026-12-24', shortDep: x => x, shortWh: x => String(x).replace(' - TV', ''), errMsg: e => e.message,
    busy: () => 0, toast: t => ghi.toast.push(t), go: () => 0, reset: () => 0, scrHome: 0, scrMRList: () => 0, typeOf: () => ({}), scrStep3: 0,
    mcDung: async () => false, donDatCuaPhieu: () => '', laKhoCuaToi: k => !!o.kho && k === KT, khoGiuCuaToi: () => o.giu || [] };
  g.hoiChon = async (t, m, ds) => { ghi.hoi.push({ t, m, k: Array.from(ds, x => x.k) }); return chon.length ? chon.shift() : null; };
  g.getList = async (dt, a) => {
    if (o.hong) throw new Error('mất mạng');
    if (dt === 'Bin') return (o.bin || []).map(x => ({ item_code: x[0], actual_qty: x[1], stock_uom: 'Gram' }));
    if (!a.filters.name) return Object.keys(o.con || {}).map(k => ({ name: k, vgb_ma_chung: o.con[k] }));
    return a.filters.name[1].map(n => ({ name: n, stock_uom: 'Gram' }));
  };
  g.location = { href: '' };
  g.api = async (f, a) => {
    if (f === 'vagabond.mua_vu_dem.nhac_xin') { ghi.nhac = JSON.parse(a.ma); if (o.nhac === 'hong') throw new Error('mất mạng'); return { ds: o.nhac || [] }; }
    if (f === 'frappe.client.insert') {
      if (a.doc.doctype === 'File') { ghi.kem.push([a.doc.attached_to_name, a.doc.content]); return {}; }
      if (o.hongMua && a.doc.material_request_type === 'Purchase' && !ghi.doc++) throw new Error('hỏng');
      const d = Object.assign({ name: 'MR-' + (ghi.gui.length + 1) }, JSON.parse(JSON.stringify(a.doc))); ghi.gui.push(d); return d;
    }
    if (f === 'frappe.client.get') return ghi.gui.find(x => x.name === a.name);
    if (f === 'frappe.desk.form.utils.add_comment') { ghi.kem.push([a.reference_name, a.content]); return {}; }
    if (f === 'frappe.client.submit') { a.doc.docstatus = 1; return a.doc; }
    throw new Error(f);
  };
  g.SD = { dk: '' }; g.sdLuuNgay = () => { ghi.nhap = 1; }; g.sdDaLuu = () => 0;
  vm.createContext(g);
  vm.runInContext("var KHO_TONG = '" + KT + "';" + MA.match(/var MR_CHUP[^\n]*\nfunction mrChup\([^\n]*\n/)[0] + ['async function tonKhoTong', 'function monKhoDu', 'function dongChuyen', 'async function hoiChuyenKho', 'async function ghiKem', 'async function muaHoi', 'async function saveDraft'].map(lay).join('\n'), g);
  return g;
}
const nhap = (items, x) => Object.assign({ type: 'Purchase', T: { key: 'Purchase' }, set_warehouse: KT, schedule_date: '2026-12-25', bo_phan: 'Bếp giả', items, photos: [] }, x);
const gon = d => [d.material_request_type, d.docstatus || 0, d.set_from_warehouse || '', d.set_warehouse, d.items.map(i => [i.item_code, i.qty, i.uom, i.conversion_factor])];
(async () => {
  let m = moi({ d: nhap([mon('A', 2), mon('B', 5)]), bin: [['A', 2000], ['B', 4999]], chon: ['__kho', KB] });
  await m.saveDraft(1);
  assert.deepEqual(m.ghi.gui.map(gon), [['Material Transfer', 1, KT, KB, [['A', 2, 'Kg', 1000]]], ['Purchase', 1, '', KT, [['B', 5, 'Kg', 1000]]]], 'đủ thì chuyển, thiếu 1 gram thì mua');
  assert(m.ghi.hoi[0].t.includes('1 món') && m.ghi.toast[0].includes('MR-1'), 'nói rõ mấy món, số phiếu chuyển');
  assert(!m.ghi.hoi[1].k.includes(KT), 'không chuyển về chính Kho tổng');

  m = moi({ d: nhap([mon('A', 1)]), bin: [['A', 5000]], chon: [KB], giu: [KB] });
  await m.saveDraft(1);
  assert.deepEqual([m.ghi.hoi.length, m.ghi.gui.length, m.ghi.hoi[0].k[0]], [1, 1, KB], 'người giữ một kho: một chạm, không lập phiếu mua rỗng');
  assert.equal(m.S.draft, null);

  m = moi({ d: nhap([mon('A', 1)]), bin: [['A', 5000]], chon: ['__mua'] });
  await m.saveDraft(1);
  assert.deepEqual(m.ghi.gui.map(gon), [['Purchase', 1, '', KT, [['A', 1, 'Kg', 1000]]]], 'vẫn xin mua');

  for (const chon of [[], ['__kho']]) {
    m = moi({ d: nhap([mon('A', 1)]), bin: [['A', 5000]], chon });
    await m.saveDraft(1);
    assert.deepEqual([m.ghi.gui.length, m.S.draft.items.length], [0, 1], 'đóng hộp hỏi: không gửi gì, phiếu còn nguyên');
  }
  for (const o of [{ d: nhap([mon('A', 1)]), kho: 1 }, { d: nhap([mon('A', 1)], { set_warehouse: KB }) }, { d: nhap([mon('A', 1)]), hong: 1 },
    { d: nhap([mon('A', 1)], { type: 'Material Transfer', T: { key: 'Material Transfer' } }) }]) {
    m = moi(Object.assign({ bin: [['A', 5000]] }, o));
    await m.saveDraft(1);
    assert.deepEqual([m.ghi.hoi.length, m.ghi.gui.length], [0, 1], 'người giữ Kho tổng, kho nhận khác, đọc tồn hỏng, phiếu chuyển: gửi như cũ');
  }
  m = moi({ d: nhap([mon('A', 1)]), bin: [['A', 5000]] });
  await m.saveDraft(0);
  assert.deepEqual([m.ghi.hoi.length, m.ghi.gui[0].docstatus || 0], [0, 0], 'lưu nháp không hỏi');

  /* Hàng của mã chung còn nằm ở mã theo hãng: phiếu chuyển lấy đúng mã đang có hàng. */
  const con = { HX: 'C', HY: 'C' };
  const ra = async (qty, bin) => { const x = moi({ d: nhap([mon('C', qty)]), bin, con, chon: ['__kho', KB] }); await x.saveDraft(1); return x.ghi.gui.map(gon); };
  const ck = dong => [['Material Transfer', 1, KT, KB, dong]];
  assert.deepEqual(await ra(3, [['C', 1000], ['HX', 4000], ['HY', 3500]]), ck([['HX', 3000, 'Gram', 1]]), 'một mã đủ thì một dòng');
  assert.deepEqual(await ra(3, [['C', 3000], ['HX', 4000]]), ck([['C', 3, 'Kg', 1000]]), 'chính mã chung đủ thì giữ đơn vị người gõ');
  assert.deepEqual(await ra(5, [['C', 1000], ['HX', 4500], ['HY', -900]]), ck([['HX', 4500, 'Gram', 1], ['C', 500, 'Gram', 1]]), 'cộng hai mã, bỏ mã âm');
  assert.deepEqual(await ra(3, [['C', -500], ['HX', 3000]]), ck([['HX', 3000, 'Gram', 1]]), 'mã chung âm không ăn vào hàng thật của mã theo hãng');

  /* Codex vòng 2 #997: ghi chú chung và ảnh đi theo cả phiếu chuyển lẫn phiếu mua. */
  const kem = { note: 'Giao cửa sau', photos: [{ name: 'a.jpg', b64: 'ANH' }] };
  m = moi({ d: nhap([mon('A', 1)], kem), bin: [['A', 5000]], chon: ['__kho', KB] });
  await m.saveDraft(1);
  assert.deepEqual(m.ghi.kem, [['MR-1', 'Giao cửa sau'], ['MR-1', 'ANH']], 'chuyển hết thì phiếu chuyển giữ ghi chú, ảnh');
  m = moi({ d: nhap([mon('A', 2), mon('B', 5)], kem), bin: [['A', 2000]], chon: ['__kho', KB] });
  await m.saveDraft(1);
  assert.deepEqual(m.ghi.kem, [['MR-1', 'Giao cửa sau'], ['MR-1', 'ANH'], ['MR-2', 'Giao cửa sau'], ['MR-2', 'ANH']], 'tách hai phiếu thì cả hai có');

  /* Phiếu mua hỏng sau khi phiếu chuyển đã gửi, bấm lại: không gửi chuyển lần hai. */
  m = moi({ d: nhap([mon('A', 2), mon('B', 5)]), bin: [['A', 2000]], chon: ['__kho', KB], hongMua: 1 });
  await m.saveDraft(1); await m.saveDraft(1);
  assert.deepEqual(m.ghi.gui.map(x => gon(x)[0]), ['Material Transfer', 'Purchase'], 'bấm lại');

  /* v1229 xin bếp làm bánh mùa: số đếm cũ hay đang thừa thì hỏi đếm lại trước; chỉ nhắc, không chặn. */
  const lam = x => moi(Object.assign({ d: nhap([mon('A', 2)], { type: 'Manufacture' }) }, x));
  m = lam({ nhac: ['A: còn 40 cái'], chon: ['dem'] }); await m.saveDraft(1);
  assert.deepEqual([m.ghi.gui.length, m.ghi.nhap, m.location.href, m.ghi.nhac], [0, 1, '/kiem-banh?diem=SALES&dem=1', ['A']], 'đếm lại trước: chưa gửi, giữ nháp, mở tấm đếm');
  m = lam({ nhac: ['A: còn 40 cái'], chon: [null] }); await m.saveDraft(1);
  assert.deepEqual([m.ghi.gui.length, m.location.href], [0, ''], 'đóng hộp thì đứng yên');
  for (const [ten, x] of [['vẫn gửi bếp', { nhac: ['A: còn 40 cái'], chon: ['gui'] }], ['không có gì để nhắc', {}], ['không đọc được số', { nhac: 'hong' }]]) {
    m = lam(x); await m.saveDraft(1); assert.equal(m.ghi.gui.length, 1, ten);
  }
  m = moi({ d: nhap([mon('B', 5)]), nhac: ['B: còn 40 cái'] }); await m.saveDraft(1);
  assert.equal(m.ghi.nhac, undefined, 'phiếu mua không hỏi');
  console.log('xin_mua_chuyen_kho_1019: đạt');
})().catch(e => { console.error(e.stack); process.exit(1); });
