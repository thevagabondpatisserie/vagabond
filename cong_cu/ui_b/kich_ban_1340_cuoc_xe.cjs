/* Ghi cuốc xe đặt ở app của hãng, màn Gọi xe GreenSM. Dữ liệu bịa, máy chủ giả.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1340_cuoc_xe.cjs --che-do bat --khung 390x844 --ra /tmp/anh
 */
'use strict';
var TEN = ['Ngọc Lan', 'Thu Hà', 'Quốc Bảo', 'Mai Phương'], GIO = ['14h - 16h', '14h - 16h', '15h - 17h', '16h - 18h'];
var ANH = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="400"><rect width="200" height="400" fill="#e6f4ea"/><rect x="16" y="24" width="168" height="120" rx="12" fill="#00a94f"/><rect x="16" y="168" width="168" height="20" fill="#98a2b3"/><rect x="16" y="208" width="120" height="20" fill="#98a2b3"/></svg>');
var VD = TEN.map(function (t, i) {
  return { name: 'VD-THU-' + i, ma_don: 'VGB2701D000' + i, khach: t, sdt: '090000000' + i, kenh: i ? '' : 'BE', trang_thai: i ? 'Chờ giao' : 'Đang giao', dia_chi: (10 + i) + ' Đường Mẫu, Phường Thử', tag_gio: GIO[i], ngay_giao: '2026-11-20', mon: [{ ma_hang: 'THU', ten: 'Bánh Thử', so_luong: 1 }], tien_thu_ho: 0 };
});
var DIEM = [{ ma: 'SALES', nhan: 'Pickup tại 307/1', ngan: '307/1', dia_chi: '1 Đường Bếp Thử, Phường Thử' }, { ma: 'TCV', nhan: 'Pickup tại 9TCV', ngan: '9TCV', dia_chi: '9 Trần Cao Vân, Phường Sài Gòn' }, { ma: 'NVHTN', nhan: 'Pickup tại NVHTN', ngan: 'NVHTN', dia_chi: '3 Đường Quầy Thử, Phường Thử' }];
var DA = Object.assign({}, VD[0], { cuoc_ngoai: 'CX-THU', booking_id: 'GIATHU0001', cuoc_da_ghi: 1, cuoc_tong: 96000, cuoc_giam: 20000, phi_giao: 32000, ma_giam_gia: 'THU20', kenh: 'GreenSM', diem_lay: 'TCV', anh_cuoc: ANH, tracking_url: 'https://gia.xanhsm.com/t/1' });
var ROWS = VD.map(function (v, i) {
  return { khoa: 'chat:' + v.ma_don, nguon: 'chat', nhan_nguon: 'Chat', ma: v.ma_don, ngay: '2026-11-20', gio: v.tag_gio, khach: v.khach, sdt: v.sdt, mon: [{ ma: 'THU', ten: 'Bánh Thử', sl: 1 }], diem: 'TCV', tu_lay: 0,
    dia_chi: v.dia_chi, tt: 'cho_giao', nhan_tt: v.trang_thai, nhom: i ? 'gan' : 'dang', nguoi_giao: i ? '' : 'Be', anh: '', mo: v.name, man: 'VD', pancake_id: '', tien: null, ghi_chu: '', thu: 0, loi_chuc: '', sales: '', tre: 0, vd: v.name, vdo: v };
});
var DL = { 'vagabond.van_don.danh_sach': { message: VD }, 'vagabond.van_don.bo_loc': { message: {} }, 'vagabond.van_don.ds_shipper': { message: [] }, 'vagabond.van_don.ds_diem_pickup': { message: DIEM }, 'vagabond.van_don.dau_chong_nham': { message: { xn: {}, mon: [] } },
  'vagabond.cuoc_ngoai.mo': { message: { don: VD.map(function (v) { return { name: v.name, ma: v.ma_don, khach: v.khach, sdt: v.sdt, dia_chi: v.dia_chi, gio: v.tag_gio, tt: v.trang_thai, ai: '', khoa: 0, cuoc: '', km: 0, phi: 0, thay: {} }; }), diem: DIEM, kenh: 'BE', goi_tu_app: 0, cuoc: null, phi_cu: 0, diem_lay: 'SALES' } },
  'vagabond.cuoc_ngoai.doc_link': { message: { link: 'https://gia.greensm.com/t/1', hang: 'GreenSM', ma: '', trung: [], cuoc: { hang: 'GreenSM', ma: '01GIATHU0000000000000001AB', ma_giam: '', giam: null, tra: 58000, da_huy: 0, diem_lay: 'TCV', diem: [{ dia_chi: VD[0].dia_chi, km: 3.2, don: ['VD-THU-0'], gan: [] }, { dia_chi: VD[1].dia_chi, km: 1.8, don: ['VD-THU-1'], gan: [] }] } } },
  'vagabond.cuoc_ngoai.doc': { message: { hang: 'GreenSM', ma: 'GIATHU0001', ma_giam: 'THU20', giam: 20000, tra: 96000, da_huy: 0, diem_lay: 'TCV', diem: [{ dia_chi: VD[0].dia_chi, km: 3.2, don: ['VD-THU-0'], gan: [] }, { dia_chi: VD[1].dia_chi, km: 1.8, don: ['VD-THU-1'], gan: [] }, { dia_chi: '12 Đường Mẫu, toà nhà Thử', ten: 'Chị Lễ Tân', km: 2.5, don: [], gan: ['VD-THU-2'] }] } },
  upload_file: { message: { file_url: ANH } },
  'vagabond.van_don.gsm_dich_vu': { message: { dang_thu: false, mac_dinh: 1, dich_vu: [{ id: 1, ten: 'Express for partner', addon: [{ id: 10, ten: 'Giao tận tay' }, { id: 11, ten: 'Hàng dễ vỡ, cần giữ thăng bằng trên đường đi', gia: 10000 }] }, { id: 2, ten: 'Van Express', addon: [] }] } },
  'vagabond.van_don.gsm_bao_gia': { message: { tong: 80000, km: 5.3, ma_gia: 'x' } },
  'vagabond.so_don.danh_sach': { message: { rows: ROWS, tu: '2026-11-13', den: '2027-01-19', hom_nay: '2026-11-20', cac_diem: [{ ma: 'TCV', ten: '9TCV' }], diem_cua_toi: '', nguon: [{ k: 'chat', ten: 'Chat' }],
    nhom: [{ k: 'gan', ten: 'Cần phân công' }, { k: 'dang', ten: 'Đang giao' }], len_don: 1, an: [], diem_giao_web: '' } } };
async function moDon(t) {
  await t.fill('.vgbtim', 'đơn hàng'); await t.waitForSelector('#vgbKQ [data-go="QLDT"]'); await t.click('#vgbKQ [data-go="QLDT"]');
  await t.waitForSelector('[data-sddthe]', { timeout: 10000 }); await t.waitForTimeout(400);
}
async function moCt(t) {
  await moDon(t); await t.click('[data-sddthe$="0000"]', { position: { x: 30, y: 20 } }); await t.waitForSelector('#sddMoGoc'); await t.click('#sddMoGoc'); await t.waitForSelector('[data-vdcuoc]'); await t.waitForTimeout(300);
}
async function moGhi(t) { await moCt(t); await t.click('[data-va="cuoc"]'); await t.waitForSelector('#cxMa'); await t.waitForTimeout(300); }
async function docAnh(t) {
  await moGhi(t);
  var cho = t.waitForEvent('filechooser'); await t.click('[data-cxchup]'); var nut = await Promise.race([cho.then(function () { return null; }), t.waitForTimeout(700).then(function () { return 'bang'; })]);
  if (nut) await t.evaluate(function () { var o = document.querySelectorAll('.sho .opt, .sho [data-i], .sho .li'); if (o.length) o[o.length - 1].click(); });
  await (await cho).setFiles({ name: 'cuoc.png', mimeType: 'image/png', buffer: Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==', 'base64') });
  await t.waitForSelector('[data-cxchon]', { timeout: 8000 }); await t.waitForTimeout(400);
}
async function moGoi(t) { await moGhi(t); await t.click('[data-cxhang="GreenSM"]'); await t.click('[data-cxgoi]'); await t.waitForSelector('#gxGia'); await t.waitForTimeout(300); }
function kiem(t) {
  return t.evaluate(function () {
    var loi = [], W = innerWidth, vung = document.getElementById('vgbBody');
    if (document.documentElement.scrollWidth > W) loi.push('tràn ngang');
    vung.querySelectorAll('[data-vdcuoc] *, [data-gxlay], [data-dv], [data-add], [data-cxhang], [data-cxdon] *, [data-cxchon], [data-cxthoi], [data-cxchup], [data-cxthem], [data-cxbo], input').forEach(function (e) {
      var r = e.getBoundingClientRect(), the = e.closest('.card'), k = the && the.getBoundingClientRect(); if (!r.width) return;
      if (k && (r.left < k.left - 1 || r.right > k.right + 1)) loi.push('lọt khỏi khung: ' + (e.innerText || e.id).slice(0, 30));
      if (e.matches('button,input,[role=radio],[role=checkbox]') && r.height < 44) loi.push('thấp ' + Math.round(r.height) + ': ' + (e.innerText || e.id).slice(0, 30));
      if (e.innerText && !e.children.length && parseFloat(getComputedStyle(e).fontSize) < 13) loi.push('chữ nhỏ: ' + e.innerText.slice(0, 30));
    });
    return loi;
  });
}
function canh(ten, mo, v) { return { ten: ten, cho: '.gwrap', kiem: kiem, mo: mo, du_lieu: Object.assign({ 'frappe.client.get': { message: v || VD[0] } }, DL) }; }
function cuon(sel) { return function (t) { return t.evaluate(function (s) { document.querySelector(s).scrollIntoView({ block: 'center' }); }, sel).then(function () { return t.waitForTimeout(300); }); }; }
async function docLink(t) { await moGhi(t); await t.fill('#cxLink', 'https://gia.greensm.com/t/1'); await t.press('#cxLink', 'Tab'); await t.waitForTimeout(900); }
/* v1364: link của khách khác. */
var NHAM = Object.assign({}, DL['vagabond.cuoc_ngoai.doc_link'].message, { cuoc: { hang: 'GreenSM', ma: '01GIATHU0000000000000002AB', ma_giam: '', giam: null, tra: 29000, da_huy: 0, diem_lay: 'TCV', lac: ['VD-THU-1'], diem: [{ dia_chi: VD[1].dia_chi, km: 1.8, don: ['VD-THU-1'], gan: [] }] } });
function linkTra(diem) { return Object.assign({}, NHAM, { cuoc: Object.assign({}, NHAM.cuoc, { lac: [], diem: diem }) }); }
function canhLink(ten, mo, tra) { var c = canh(ten, mo); c.du_lieu = Object.assign({}, c.du_lieu, { 'vagabond.cuoc_ngoai.doc_link': { message: tra } }); return c; }
/* v1371: tài xế GreenSM của cuốc gọi từ hệ thống. */
var TXG = Object.assign({}, VD[0], { kenh: 'GreenSM', booking_id: 'GIA1', phi_giao: 46000, tracking_url: 'https://gia.greensm.com/t/1',
  tai_xe: JSON.stringify({ cuoc: 'GIA1', tt: 'Tài xế đang giao', ten: 'Nguyễn Văn Tài Xế Giả', sdt: '0900000001', bien: '59X1-000.00', xe: 'Xe Giả Evo200 xanh', luc: '14:05' }) });
function canhTx(ten, mo, v) { var c = canh(ten, mo, v), r = JSON.parse(JSON.stringify(DL['vagabond.so_don.danh_sach'])); r.message.rows[0].vdo = v; r.message.rows[0].nguoi_giao = 'GreenSM'; c.du_lieu = Object.assign({}, c.du_lieu, { 'vagabond.so_don.danh_sach': r }); return c; }
module.exports = [
  canh('tai-xe', moCt, TXG),
  canhTx('tai-xe-don-hang', async function (t) { await moDon(t); await t.click('[data-sddthe$="0000"]', { position: { x: 30, y: 20 } }); await t.waitForSelector('[data-goitx]'); await cuon('[data-goitx]')(t); }, TXG),
  canh('tai-xe-be', moCt, Object.assign({}, DA, { kenh: 'BE', booking_id: '1000000001', tai_xe: JSON.stringify({ cuoc: DA.tracking_url, tt: 'Tài xế đã giao hàng', ten: 'Trần Văn Tài Xế Giả', sdt: '0900000002', bien: '59X2-0000', xe: 'Honda Wave', luc: '18:38', viec: 'xong' }) })),
  canh('tai-xe-cho', moCt, Object.assign({}, TXG, { tai_xe: '' })),
  canhLink('dung-khach', docLink, linkTra([{ ten: 'Ngọc Lan', dia_chi: VD[0].dia_chi, km: 3.2, don: ['VD-THU-0'], gan: [] }])),
  canhLink('dia-chi-khac', docLink, linkTra([{ ten: 'Lễ tân toà nhà Thử', dia_chi: '77 Đường Khác, Phường Thử', km: 3.2, don: ['VD-THU-0'], gan: ['VD-THU-2'], khac: 1, hoi: 1 }])),
  canhLink('chua-doc-duoc', docLink, { link: 'https://gia.be.com.vn/t/1', hang: 'BE', ma: '', trung: [], cuoc: null }),
  canhLink('da-gan-don-khac', docLink, Object.assign({}, NHAM, { trung: ['VGB2701D0001'] })),
  canhLink('nham-khach', docLink, NHAM),
  canhLink('nham-khach-chuyen', async function (t) { await docLink(t); await t.click('[data-cxchuyen]'); await t.waitForTimeout(900); }, NHAM),
  canhLink('nhieu-diem', docLink, linkTra([2, 0, 1].map(function (i) { return { ten: 'Người nhận ' + i, dia_chi: VD[i].dia_chi, km: 2, don: ['VD-THU-' + i], gan: [] }; }))),
  canhLink('nhieu-diem-nham', docLink, Object.assign({}, NHAM, { cuoc: Object.assign({}, NHAM.cuoc, { lac: ['VD-THU-1', 'VD-THU-2'], diem: [1, 2].map(function (i) { return { ten: 'Người nhận ' + i, dia_chi: VD[i].dia_chi, km: 2, don: ['VD-THU-' + i], gan: [] }; }) }) })),
  canhLink('hoi-ten-khach', async function (t) { await docLink(t); await t.fill('#cxMa', 'GIATHU0009'); await t.fill('#cxTra', '45000'); await t.click('#cxLuu'); await t.waitForTimeout(600); }, { link: 'https://gia.be.com.vn/t/1', hang: 'BE', ma: '', trung: [], cuoc: null }),
  canh('doc-link', docLink),
  canh('doc-link-duoi', async function (t) { await docLink(t); await cuon('[data-cxthem]')(t); }),
  canh('don-hang', async function (t) { await moDon(t); await t.evaluate(function () { document.querySelector('[data-sddthe]').scrollIntoView(); }); await t.waitForTimeout(300); }),
  canh('chua-ghi', moCt),
  canh('da-ghi', moCt, DA),
  canh('ghi-trong', moGhi),
  canh('ghi-doc-anh', docAnh),
  canh('ghi-doc-anh-duoi', async function (t) { await docAnh(t); await cuon('[data-cxchon]')(t); }),
  canh('ghi-grab', async function (t) { await moGhi(t); await t.click('[data-cxhang="Grab"]'); await t.waitForTimeout(300); await t.evaluate(function () { document.querySelector('[data-cxchep]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }),
  canh('goi-green', moGoi),
  canh('goi-green-gia', async function (t) { await moGoi(t); await t.click('[data-gxlay="TCV"]'); await t.click('[data-add="11"]'); await t.click('#gxGia'); await t.waitForTimeout(400); await cuon('[data-gxghi]')(t); })
];
