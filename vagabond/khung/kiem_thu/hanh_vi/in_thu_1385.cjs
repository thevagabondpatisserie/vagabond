/* v1386: nút In thử ở Cài đặt, Mẫu in ấn. Nạp NGUYÊN app_bep.js, mở màn, gõ ô, bấm nút thật.
 * Chỉ máy chủ và cửa sổ in của trình duyệt là giả, mã điểm và chữ bịa.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --in-thu */
'use strict';
const assert = require('assert');
const { run, g, tl } = require('./phan_quyen_a_1113.cjs');
const cho = async () => { for (let i = 0; i < 12; i++) await new Promise(r => setImmediate(r)); };
const chep = x => JSON.parse(JSON.stringify(x));

let mau = { chung: { hoa_don: { chan_trang: 'Câu cũ mẫu' }, phieu_mon: {}, tem: {} }, diem: {} };
const O = { hoa_don: [{ k: 'chan_trang', loai: 'chu', ten: 'Dòng cảm ơn', dai: 80 }], phieu_mon: [], tem: [] };
const VAI = [{ k: 'hoa_don', ten: 'Hoá đơn cho khách' }, { k: 'phieu_mon', ten: 'Phiếu làm món' }, { k: 'tem', ten: 'Tem' }];
let goi = [], giay = [], hong = false;
g.reply = async (m, a) => {
  goi.push(m);
  const ds = () => chep({ sua_duoc: 1, diem: [{ ma: 'DIEMGIA', ten: 'Điểm mẫu' }], mau, vai_tro: VAI, o: O });
  if (m === 'vagabond.mau_in_quay.danh_sach') return ds();
  if (m === 'vagabond.mau_in_quay.luu') { mau.chung = JSON.parse(a.mau); return ds(); }
  if (m === 'vagabond.ban_hang.cau_hinh_ban_hang') {
    if (hong) throw new Error('mất mạng mẫu');
    return chep({ quay: [], nguon: [], pt: [], mau_in: mau.chung, mau_in_diem: {} });
  }
  if (/^vagabond\.ban_hang\.cfg$/.test(m)) throw new Error('máy chủ không có hàm này');
  return {};
};
g.open = () => { const t = { chu: '' }; giay.push(t); return { document: { write: s => { t.chu += s; }, close() {} }, close() {} }; };

const nut = v => { const o = tl.querySelectorAll('[data-inthu="' + v + '"]'); assert.strictEqual(o.length, 1, 'có nút In thử ' + v); return o[0]; };
const moMan = async () => { run('CFGBH=null;go(scrMauIn);'); await cho(); giay = []; };
const loi = () => g.baoLoi.slice();

exports.main = async function () {
  g.baoLoi = [];
  run('rawCall=function(m,a){return window.reply(m,a);};S.roles=["System Manager"];var bt0=baoTin;baoTin=function(s){window.baoLoi.push(String(s));};');

  /* 1. Mở thẳng màn, gõ câu mới CHƯA lưu, bấm in từng loại. */
  await moMan();
  tl.getElementById('mu_hoa_don_chan_trang').value = 'Câu mới chưa lưu';
  nut('hoa_don').click();
  for (let i = 0; i < 5; i++) await Promise.resolve();
  assert(giay.length >= 1, 'cửa sổ in mở ngay trong cú chạm, không chờ mạng');
  await cho();
  assert.deepStrictEqual(loi(), [], 'không báo lỗi');
  assert(giay[0].chu.includes('Câu mới chưa lưu') && giay[0].chu.includes('Croissant bơ Pháp'), 'hoá đơn ra bản đang sửa');
  assert.strictEqual(run('CFGBH.mau_in.hoa_don.chan_trang'), 'Câu cũ mẫu', 'in xong trả lại mẫu cũ cho màn Tính tiền');
  for (const v of ['phieu_mon', 'tem']) {
    giay = []; nut(v).click(); await cho();
    assert(giay.some(t => t.chu.includes('Americano Dừa Xiêm Xanh')), 'in thử ' + v + ' ra giấy có món');
  }
  assert.deepStrictEqual(loi(), []);

  /* 2. Lưu xong bấm in lại vẫn ra, cửa sổ vẫn mở ngay. */
  tl.getElementById('muLuu').click(); await cho(); giay = [];
  nut('hoa_don').click();
  for (let i = 0; i < 5; i++) await Promise.resolve();
  assert(giay.length >= 1, 'lưu xong vẫn mở cửa sổ in ngay'); await cho();
  assert(giay[0].chu.includes('Câu mới chưa lưu'));

  /* 3. Mất mạng thì báo và không mở cửa sổ trắng; có mạng lại thì bấm là được. */
  hong = true; await moMan();
  nut('hoa_don').click(); await cho();
  assert.strictEqual(giay.length, 0);
  assert.deepStrictEqual(loi(), ['Chưa đọc được cấu hình bán hàng, thử lại.']);
  hong = false; nut('hoa_don').click(); await cho();
  assert(giay.length >= 1 && loi().length === 1, 'có mạng lại thì in được');
  assert(!goi.includes('vagabond.ban_hang.cfg'));
  console.log('in_thu_1385: đạt');
};
