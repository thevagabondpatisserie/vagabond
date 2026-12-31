/* v1287: mã mới soạn sẵn trên báo giá; máy mới về chờ chụp tem, khung Mua lại. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1287_may_soan.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var KCT = 'Không chịu thuế (KCT)';
var LD = [['Loại hàng khác hẳn', 'Công dụng khác, không thay cho nhau được']];
function soan(ten, them) { return Object.assign({ ten: ten, nhom: 'Công cụ Dụng cụ', loai: 'Thiết bị, máy móc', quy_cach: 'MG-30X, vạch chia 1 g', thuong_hieu: 'Hãng Mẫu', dvt: 'Cái', loi: '', tai_san: 0, can_ly_do: 0, ly_do_ds: [] }, them || {}); }
function mon(viet, gia, them) { return Object.assign({ viet: viet, dvt_viet: 'Cái', ma: '', ten: '', dvt: '', dvts: [], nhac_dvt: '', nhac: [], chon: [], sl: 1, gia: gia, thue: '', tb: 1, bh: 12, soan: null }, them); }
var KQ = { ncc: 'C', ten_ncc: 'Công ty Thiết bị Mẫu', ncc_viet: 'CÔNG TY THIẾT BỊ MẪU', mst_viet: '', ncc_chon: [], so: 'BG-MAU-07', ngay: '2026-12-31', ngay_can: '2027-01-08', thue: '8%', gom: 0, thue_ly_do: 'Theo báo giá.', thue_chac: 1, tong_doc: null, khac: [], qua_nhieu: 0,
  mon: [mon('Cân đếm điện tử Hãng Mẫu MG-30X 30kg', 2300000, { soan: soan('Cân đếm 30 kg') }),
    mon('Tủ đông đứng 2 cánh Hãng Mẫu FZ-1200', 18500000, { soan: soan('Tủ đông đứng 2 cánh', { quy_cach: 'FZ-1200, 1.200 lít', can_ly_do: 1, ly_do_ds: LD }), chon: [{ ma: 'CC-MAU-2', ten: 'Tủ đông đứng 4 cánh' }] }),
    mon('Máy trộn bột 60 lít Hãng Mẫu', 46000000, { soan: soan('Máy trộn bột 60 lít', { tai_san: 1 }) })] };
function may(name, ten, tt, mau, them) { return Object.assign({ name: name, ten_may: ten, loai: 'Cân điện tử', nhom: 'Dụng cụ làm bánh', diem: '', ten_diem: '', bo_phan_dung: '', ten_bo_phan: '', cho_dat: '', chu_ky_ngay: 90, anh: '', anh_tem: '', hang: 'Hãng Mẫu', model: 'MG-30X', cong_suat: '', so_seri: '',
  bao_hanh_toi: '2027-12-31', gia_tri: 2300000, ngung: 0, ngung_theo: '', tt: tt, mau: mau, con_ngay: 90, han: '2027-03-31', moc: '2026-12-31', cau_han: 'mới về, chờ chụp tem', hong_luc: '', ma_hang: 'CC-MAU-1', don_mua: 'DMH-MAU-021',
  mua: { ma_hang: 'CC-MAU-1', ten_hang: ten, don_mua: 'DMH-MAU-021', phieu_nhap: 'PNK-MAU-033', ngay: '2026-12-31', thue: '8%', ncc: 'C', ten_ncc: 'Công ty Thiết bị Mẫu', gan_nhat: 0 } }, them || {}); }
var CU = { diem: 'Q1', ten_diem: 'Cửa hàng Mẫu', bo_phan_dung: 'Bếp - M', ten_bo_phan: 'Bếp', cho_dat: 'Quầy chính', cau_han: 'còn 41 ngày tới hạn vệ sinh', con_ngay: 41, loai: 'Tủ mát', nhom: 'Tủ lạnh, tủ đông', don_mua: '', ma_hang: '', mua: { ma_hang: '' } };
var SO = [may('TB-00101', 'Cân đếm 30 kg', 'Chờ chụp tem', 'w'), may('TB-00102', 'Cân đếm 30 kg', 'Chờ chụp tem', 'w'), may('TB-00012', 'Tủ mát trưng bày', 'Đúng hạn', 'g', CU)];
var CAI = { diem: [{ ma: 'Q1', ten: 'Cửa hàng Mẫu' }], nhom: [{ ten: 'Tủ lạnh, tủ đông', loai: ['Tủ mát'] }, { ten: 'Dụng cụ làm bánh', loai: ['Cân điện tử'] }], loai: ['Tủ mát', 'Cân điện tử'], nhom_co_hang: ['Tủ lạnh, tủ đông'], buoc: {}, buoc_nhom: {}, chu_ky: { 'Tủ mát': 30, 'Cân điện tử': 90 },
  bo_phan: [{ ma: 'Bếp - M', ten: 'Bếp', nhom_tin: 'Bếp', mo_ta: 'Nhóm Zalo nhận tin: Bếp' }], loi_hong: ['Khác'], con_hang: [], trang_thai: [], sua: 1, nhac_bat: 1, sap_toi: 7, hom_nay: '2026-12-31' };
var DU = { 'vagabond.atelier.cua_toi': { message: { duoc_tao: 0 } }, 'vagabond.mua_hang.ds_po': { message: { don: [], nhom: [], dem: {}, tong_tien: 0, tong_dong: 0 } },
  'vagabond.tep_dinh_kem.nap_tam': { message: { url: '/private/files/bao-gia-mau.pdf', ten: 'bao-gia-mau.pdf', anh: 0, duoi: 'PDF' } }, 'vagabond.bao_gia_mua.doc_bao_gia': { message: { ma: 'mau7' } },
  'vagabond.bao_gia_mua.ket_qua': { message: { trang_thai: 'xong', kq: KQ } }, 'vagabond.bao_gia_mua.xem_thu': { message: { loi: 'Cân đếm điện tử: chưa chọn mã hàng.' } },
  'vagabond.soan_ma.tao': { message: { ma: 'CC-MAU-1', ten: 'Cân đếm 30 kg', dvt: 'Cái', dvts: ['Cái'], nhac_dvt: '', tb: 1, da_co: 0 } },
  'vagabond.bao_tri.cai_dat': { message: CAI }, 'vagabond.bao_tri.danh_sach': { message: { ds: SO, hom_nay: '2026-12-31' } }, 'vagabond.bao_tri.ds_tho': { message: [] },
  'vagabond.bao_tri.chi_tiet': function (a) { return { message: Object.assign({ ghi: [], chi_phi_nam: 0, lan_sua_nam: 0, nam: 2026, sua: 1, tho: '', ten_tho: '', buoc: [], ghi_chu: '' }, SO.find(function (x) { return x.name === (a && a.name); }) || SO[0]) }; } };
async function bg(t) {
  await t.waitForTimeout(500); await t.click('.gt[data-nhom="TM"]'); await t.waitForSelector('[data-go="PO"]'); await t.click('[data-go="PO"]'); await t.waitForSelector('#bgmTep', { state: 'attached' });
  await t.setInputFiles('#bgmTep', { name: 'bao-gia-mau.pdf', mimeType: 'application/pdf', buffer: Buffer.from('%PDF-1.4 mau') });
  await t.waitForSelector('[data-bgmncc]', { timeout: 9000 }); await t.waitForTimeout(500);
}
async function tbi(t, name) {
  await t.click('.gt[data-nhom="KK"]'); await t.waitForSelector('[data-go="TBI"]'); await t.click('[data-go="TBI"]'); await t.waitForSelector('[data-tbimo]', { timeout: 10000 });
  if (name === 'TB-00012') { await t.click('text=Bỏ lọc'); await t.waitForTimeout(400); }
  if (name) { await t.click('[data-tbimo="' + name + '"]'); await t.waitForSelector('.sec', { timeout: 10000 }); await t.waitForTimeout(400); }
}
function toi(t, s, b) { return t.evaluate(function (x) { document.querySelector(x[0]).scrollIntoView({ block: x[1] }); }, [s, b || 'center']); }
function m(ten, mo) { return { ten: ten, cho: '.gwrap', du_lieu: DU, mo: async function (t) { t.setDefaultTimeout(9000); await mo(t); await t.waitForTimeout(400); } }; }
module.exports = [
  m('1-ma-soan-san', async function (t) { await bg(t); await toi(t, '[data-bgmsoantao="0"]'); }),
  m('2-gan-giong-va-tai-san', async function (t) { await bg(t); await toi(t, '[data-bgmsoantao="1"]'); }),
  m('3-sua-ma', async function (t) { await bg(t); await t.click('[data-bgmsoansua="0"]'); await t.waitForSelector('[data-soan="ten"]'); }),
  m('4-ly-do', async function (t) { await bg(t); await t.click('[data-bgmsoantao="1"]'); }),
  m('5-tao-xong', async function (t) { await bg(t); await t.click('[data-bgmsoantao="0"]'); await t.waitForTimeout(600); await toi(t, '[data-bgmbh="0"]'); }),
  m('6-ds-cho-tem', async function (t) { await tbi(t); }),
  m('7-may-moi-ve', async function (t) { await tbi(t, 'TB-00101'); }),
  m('8-may-cu', async function (t) { await tbi(t, 'TB-00012'); })
];
