/* v1148: món được xin hai lần về cùng một kho. Nạp cả màn Gom yêu cầu mua, bấm đúng nút người dùng bấm.
 * Chạy: node vagabond/khung/kiem_thu/gia_lap_trang.js --xin-trung */
'use strict';
const assert = require('assert/strict');
const XIN = require('./mo_lai_nhap_xin_mua_1017.js');
const GOM = require('./gom_mua_ban_nhap_646.js');

async function bam(a, chon) {
  const el = a.tl.querySelector(chon);
  assert(el, 'thiếu nút ' + chon);
  el.click();
  await GOM.nghi();
}
const phieu = (dong, xin, nguoi, tao, kho) => ({ phieu: 'YC-' + dong, dong, xin, kho: kho || 'Kho D1', nguoi, bo_phan: 'Bếp giả', tao });
const A = phieu('A', 5, 'Người Một', '2026-12-14 08:00'), B = phieu('B', 7, 'Người Hai', '2026-12-27 09:30'), C = phieu('C', 2, 'Người Ba', '2026-12-28 10:00');
const du = (ds, trung) => ({ so_dong: ds.length, so_phieu: ds.length, nhom: [{ ncc: 'NCC-A', ten_ncc: 'Nhà A', so_mon: 1, so_phieu: ds.length,
  mon: [{ ma: 'TAO', ten: 'Bột tảo giả', mua: ds.reduce((t, p) => t + p.xin, 0), xin: ds.reduce((t, p) => t + p.xin, 0), dvt: 'Gói', ton: 0, cho_ve: 0, gia: 10, phieu: ds, trung }] }] });
const chu = a => a.tl.getElementById('vgbBody').innerHTML;
const goi = (a, m) => a.goi.filter(x => x.m === 'vagabond.gom_mua.' + m);

exports.main = async function () {
  /* Khung nhắc ghi rõ ai xin, bao nhiêu, lập lúc nào; hộp chốt nhắc, vẫn chốt đủ 12. */
  const kho = GOM.khoMay(), may = { d: du([A, B], [['A', 'B']]), so: 0 };
  let a = GOM.appMoi(kho, may), hoi = [];
  const nghe = x => { x.g.confirmSheet = (t, m) => { hoi.push(m); return Promise.resolve(true); }; };
  await a.moMan();
  assert(/Món này được xin 2 lần về Kho D1/.test(chu(a)) && /Người Một, Bếp giả xin [^\n]{0,60}08:00/.test(chu(a)) && /5 Gói/.test(chu(a)) && /Lấy phiếu mới nhất: 7 Gói/.test(chu(a)), chu(a));
  assert(/Xin hai lần <span>1<\/span>/.test(chu(a)), 'có chip lọc đếm số');
  assert.equal(String(a.o('TAO').value), '12', 'không tự bớt số');

  /* Cần cả hai: hết nhắc, còn sau khi tải lại trang; phiếu thứ ba tới thì nhắc lại. */
  await bam(a, '[data-gmca="TAO"]');
  assert(/Đã chọn cần cả hai phiếu/.test(chu(a)) && !/data-gmmoi/.test(chu(a)));
  await a.tua(5000);
  a = GOM.appMoi(kho, may); await a.moMan();
  assert(/Đã chọn cần cả hai phiếu/.test(chu(a)), 'mở lại bản nháp vẫn nhớ');
  const kho3 = GOM.khoMay(); kho._m.forEach((v, k) => kho3.setItem(k, v));
  const ba = GOM.appMoi(kho3, { d: du([A, B, C], [['A', 'B', 'C']]), so: 0 }); await ba.moMan();
  assert(/được xin 3 lần/.test(chu(ba)), 'có phiếu mới thì nhắc lại');
  nghe(a); await a.bamChot(0);
  assert(!/Xin hai lần/.test(hoi.pop()), 'đã chọn thì hộp chốt không nhắc');

  /* Chưa chọn mà bấm Chốt: chỉ nhắc, vẫn chốt đủ số. */
  a = GOM.appMoi(GOM.khoMay(), { d: du([A, B], [['A', 'B']]), so: 0 }); nghe(a); await a.moMan();
  await a.bamChot(0);
  assert(/Xin hai lần, chưa chọn: Bột tảo giả/.test(hoi.pop()));
  assert.deepEqual(JSON.parse(goi(a, 'chot')[0].a.dong), [{ ma: 'TAO', sl: 12 }], 'không chặn, không bớt');

  /* Lấy phiếu mới nhất: gửi đúng hai dòng của khung đang nhìn; bấm Huỷ thì không gửi. Kho khác không dính. */
  const D = phieu('D', 9, 'Người Bốn', '2026-12-28 11:00', 'Kho tổng');
  a = GOM.appMoi(GOM.khoMay(), { d: du([A, B, D], [['A', 'B']]), so: 0 }); await a.moMan();
  a.g.confirmSheet = () => Promise.resolve(false);
  await bam(a, '[data-gmmoi="TAO"]');
  assert.equal(goi(a, 'lay_phieu_moi').length, 0, 'huỷ thì thôi');
  nghe(a); await bam(a, '[data-gmmoi="TAO"]'); await GOM.nghi();
  assert(/Mua 7 Gói theo phiếu YC-B[\s\S]*5 Gói của Người Một/.test(hoi.pop()));
  assert.deepEqual(goi(a, 'lay_phieu_moi').map(x => [x.a.ma, JSON.parse(x.a.cho)]), [['TAO', { A: 5, B: 7 }]]);

  /* Lúc xin: phiếu khác cùng kho chưa mua thì nhắc; khác kho thì không. */
  const x = await XIN.app('scrStep3', [XIN.mon('DUONG', 3, 'Gram', 1)]);
  if (!x.g.kl) x.g.kl = (v, d) => v + ' ' + d;
  const cho = k => { x.g.ddNho(x.g.S.draft).cho.DUONG = [{ phieu: 'YC-1', kho: k, nguoi: 'Người Một', bo_phan: 'Bếp giả', sl: 48, dvt: 'Hộp', tao: '2026-12-27' }]; return x.g.ddKhoi(x.g.S.draft, x.g.S.draft.items[0]); };
  x.g.S.draft.type = 'Purchase'; x.g.S.draft.set_warehouse = 'Kho D1 - TV';
  assert(/đã có người xin về kho này[\s\S]*Người Một, Bếp giả xin 48 Hộp/.test(cho('Kho D1 - TV')), cho('Kho D1 - TV'));
  assert.equal(cho('Kho tổng - TV'), '');
  console.log('xin_trung_1148: đạt');
};
