/* v1143 (Codex PR 1140): nạp cả màn tạo Yêu cầu mua hàng (01, 04, 48) và màn Gom yêu cầu mua (01, 70, 48),
 * bấm đúng nút người dùng bấm rồi đọc dữ liệu gửi máy chủ.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --don-vi-mua */
'use strict';
const assert = require('assert/strict');
const XIN = require('./mo_lai_nhap_xin_mua_1017.js');
const GOM = require('./gom_mua_ban_nhap_646.js');

/* Bấm như người dùng: sự kiện nổi từ nút lên khung màn. */
async function bam(tl, chon, nghi) {
  const el = tl.querySelector(chon);
  assert(el, 'thiếu nút ' + chon);
  el.click();
  await nghi();
}
/* Mảng sinh trong vm khác lớp với mảng của ca. */
const thuong = x => JSON.parse(JSON.stringify(x));

async function manXin() {
  const moi = async () => {
    const dong = XIN.mon('DUONG', 3, 'Gram', 1);
    dong.uoms = [{ uom: 'Gram', cf: 1 }, { uom: 'Kg', cf: 1000 }];
    const a = await XIN.app('scrStep3', [dong], { goi_y: { DUONG: { dvt: 'Kg', he_so: 1000 } } });
    a.hoi = []; a.dap = false;
    a.g.confirmSheet = async (t, m) => { a.hoi.push(m); return a.dap; };
    return a;
  };
  /* Bấm Tiếp tục khi còn nghi nhầm: bị hỏi, bấm Huỷ thì ở lại bước 3. */
  let a = await moi();
  assert(/đang xin 3 Gram/.test(a.chu()), 'màn hiện khối nhắc');
  await a.bam('s3next');
  assert.equal(a.hoi.length, 1);
  assert(/đang xin 3 Gram, thường mua theo Kg/.test(a.hoi[0]), a.hoi[0]);
  assert(a.coNut('s3next') && !a.coNut('s4send'), 'huỷ thì ở lại danh sách');
  /* Bấm nút Đổi thành 3 Kg, đi tiếp không hỏi nữa, phiếu gửi đúng 3 Kg. */
  await bam(a.tl, '[data-dvmdoi="0"]', XIN.nghi);
  assert.deepEqual(thuong(a.ds()), [['DUONG', 3, 'Kg']], 'nút đổi đúng đơn vị, giữ số');
  assert(!/Kiểm lại đơn vị/.test(a.chu()), 'đổi xong hết nhắc');
  await a.bam('s3next');
  assert.equal(a.hoi.length, 1, 'đúng đơn vị thì không hỏi lại');
  await a.bam('s4send');
  const gui = a.goi.filter(x => x.m === 'frappe.client.insert');
  assert.equal(gui.length, 1);
  const d = gui[0].a.doc.items[0];
  assert.deepEqual([d.item_code, d.qty, d.uom, d.conversion_factor], ['DUONG', 3, 'Kg', 1000], 'phiếu gửi máy chủ');
  /* Người dùng xác nhận đúng số thì vẫn gửi được 3 Gram, máy không chặn. */
  a = await moi(); a.dap = true;
  await a.bam('s3next'); await a.bam('s4send');
  assert.deepEqual(thuong(a.luu()), [[['DUONG', 3, 'Gram']]], 'đúng số thì đi tiếp');
}

async function manGom() {
  const du = () => ({ so_dong: 2, so_phieu: 2, nhom: [{ ncc: 'NCC-A', ten_ncc: 'Nhà A', so_mon: 1, so_phieu: 2,
    mon: [{ ma: 'DAU', ten: 'Dầu mẫu', mua: 2703, xin: 2703, dvt: 'ML', ton: 0, cho_ve: 0, gia: 1,
      don_vi_nho: { dvt: 'Chai', he_so: 900, nen: 5400, phieu: [{ phieu: 'YC-1', so: 3, dvt: 'ML' }] },
      phieu: [{ phieu: 'YC-1', dong: 'D-1', xin: 3, dung: 2700, kho: 'KA' }, { phieu: 'YC-2', dong: 'D-2', xin: 2700, kho: 'KB' }] }] }] });
  const dongGui = a => { const c = a.goi.filter(x => x.m === 'vagabond.gom_mua.chot'); assert.equal(c.length, 1, 'chốt một lần'); return JSON.parse(c[0].a.dong); };
  const kho = GOM.khoMay(), may = { d: du(), so: 0 };
  let a = GOM.appMoi(kho, may);
  await a.moMan();
  assert.equal(String(a.o('DAU').value), '2.703');
  await bam(a.tl, '[data-gmdonvi="DAU"]', GOM.nghi);
  assert.equal(String(a.o('DAU').value), '5.400', 'bấm nút thì ô số mua đổi');
  /* Tải lại trang giữa chừng: lựa chọn còn, chốt vẫn gửi cờ. */
  await a.tua(5000);
  a = GOM.appMoi(kho, may);
  await a.moMan();
  assert.equal(String(a.o('DAU').value), '5.400', 'tải lại trang còn số đã tính');
  let hoi = '';
  a.g.confirmSheet = (t, m) => { hoi = m; return Promise.resolve(true); };
  await a.bamChot(0);
  assert(/Hàng về 2 kho: KA, KB/.test(hoi), hoi);
  assert.deepEqual(dongGui(a), [{ ma: 'DAU', sl: 5400, theo_dvt: { dvt: 'Chai', he_so: 900 } }], 'gửi cờ tính lại để máy chủ chia theo từng kho');
  /* QA PR 1140: bấm tính lại cho phiếu A, chưa chốt. Phiếu A có người khác xử lý xong, phiếu B cùng món cũng
     xin 3 ML thật. Tải lại (cùng phiên hay mở bản nháp) thì bỏ cờ và số cũ, chốt đúng 3 ML. */
  const mot = dong => { const x = du(), n = x.nhom[0].mon[0]; Object.assign(n, { mua: 3, xin: 3, phieu: [{ phieu: 'YC-' + dong, dong, xin: 3, dung: 2700, kho: 'KA' }] });
    n.don_vi_nho = { dvt: 'Chai', he_so: 900, nen: 2700, phieu: [{ phieu: 'YC-' + dong, so: 3, dvt: 'ML' }] }; return x; };
  const doi = async (sau, cungPhien) => {
    const k = GOM.khoMay(), m = { d: mot('D-A'), so: 0 };
    let b = GOM.appMoi(k, m);
    await b.moMan();
    await bam(b.tl, '[data-gmdonvi="DAU"]', GOM.nghi);
    assert.equal(String(b.o('DAU').value), '2.700');
    m.d = sau;
    if (cungPhien) { b.g.GM.d = null; await b.moMan(); } else { await b.tua(5000); b = GOM.appMoi(k, m); await b.moMan(); }
    await b.bamChot(0);
    return dongGui(b);
  };
  const quyCach = () => { const x = mot('D-A'); x.nhom[0].mon[0].don_vi_nho.he_so = 1000; return x; };
  for (const cungPhien of [true, false]) {
    assert.deepEqual(await doi(mot('D-B'), cungPhien), [{ ma: 'DAU', sl: 3 }], 'phiếu khác: bỏ cờ và số cũ');
    assert.deepEqual(await doi(quyCach(), cungPhien), [{ ma: 'DAU', sl: 3 }], 'đổi quy cách: bỏ');
    assert.deepEqual(await doi(mot('D-A'), cungPhien), [{ ma: 'DAU', sl: 2700, theo_dvt: { dvt: 'Chai', he_so: 900 } }], 'vẫn phiếu A thì giữ');
  }
  /* Bấm lần nữa: trả về số trên phiếu xin, chốt không có cờ. */
  a = GOM.appMoi(GOM.khoMay(), { d: du(), so: 0 });
  await a.moMan();
  await bam(a.tl, '[data-gmdonvi="DAU"]', GOM.nghi);
  await bam(a.tl, '[data-gmdonvi="DAU"]', GOM.nghi);
  assert.equal(String(a.o('DAU').value), '2.703', 'trả về số trên phiếu xin');
  await a.bamChot(0);
  assert.deepEqual(dongGui(a), [{ ma: 'DAU', sl: 2703 }], 'không còn cờ');
}

exports.main = async function () {
  await manXin();
  await manGom();
  console.log('don_vi_mua_nut_1143: đạt');
};
