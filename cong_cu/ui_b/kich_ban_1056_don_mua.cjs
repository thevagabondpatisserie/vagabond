/* v1056: soạn đơn mua từ báo giá, dòng thuế, hồ sơ của đơn. Chạy đúng app_bep.js với máy chủ giả, mọi tên và số là dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1056_don_mua.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var KCT = 'Không chịu thuế (KCT)';
var DS = { message: { don: [
  { name: 'DMH-MAU-012', supplier_name: 'Công ty Bao bì Mẫu', supplier: 'A', ngay: '2026-11-18', hen: '2026-11-30', nhom: 'cho_nhan', con_nhan: 500, so_mon_con: 2, grand_total: 24500000, per_received: 0, trang_thai_gui_email: 'Đã gửi' },
  { name: 'DMH-MAU-011', supplier_name: 'Nhà vườn Mẫu', supplier: 'B', ngay: '2026-11-17', hen: '2026-11-18', nhom: 'xong', con_nhan: 0, grand_total: 3200000, per_received: 100 }],
  nhom: [{ k: 'cho_nhan', ten: 'Chờ giao', ic: '🚚' }, { k: 'xong', ten: 'Đã xong', ic: '✅' }], dem: { cho_nhan: 1, xong: 1 }, tong_tien: 27700000, tong_dong: 2 } };
var M = [['HM1', 'Hộp lớn Mùa mẫu', 500, 'Cái', 100000, 'Hộp lớn 26 x 26 cm'], ['HM2', 'Hộp con Mùa mẫu', 500, 'Bộ', 20000, 'Hộp con, 9 cái một bộ'], ['', '', 500, 'Cái', 10000, 'Túi giấy 28 x 29 cm']];
function kq(thue, them) { return Object.assign({ ncc: 'C', ten_ncc: 'Nhà in Mẫu', ncc_viet: 'NHÀ IN MẪU', mst_viet: '', ncc_chon: [], so: 'BG-MAU-01', ngay: '2026-11-20', ngay_can: '2026-12-30', thue: thue, gom: 0,
  thue_ly_do: 'Báo giá không ghi thuế, nhà cung cấp là cá nhân. Kiểm lại trước khi lưu.', thue_chac: 0, tong_doc: 65000000, khac: ['Phí giao hàng 200.000 đ', 'Đặt cọc 50%'], qua_nhieu: 0,
  mon: M.map(function (m, i) { return { viet: m[5], dvt_viet: m[3], ma: m[0], ten: m[1], dvt: m[0] ? m[3] : '', dvts: i === 1 ? ['Cái', 'Bộ'] : (m[0] ? [m[3]] : []), nhac_dvt: '', nhac: i === 2 ? ['Chữ trên báo giá không rõ, so lại với tờ gốc.'] : [], chon: i === 2 ? [{ ma: 'HM3', ten: 'Túi hộp Mùa mẫu' }] : [], sl: m[2], gia: m[4], thue: '' }; }) }, them || {}); }
function xong(k) { return { message: { trang_thai: 'xong', kq: k } }; }
var DU = kq(KCT); DU.mon = DU.mon.map(function (m, i) { return i === 2 ? Object.assign({}, m, { ma: 'HM3', ten: 'Túi hộp Mùa mẫu', dvt: 'Cái', dvts: ['Cái'], nhac: [], chon: [] }) : m; });
var RIENG = Object.assign({}, DU, { thue: 'Mỗi món một mức', tong_doc: null, thue_ly_do: 'Báo giá ghi thuế khác nhau giữa các món.', mon: DU.mon.map(function (m, i) { return Object.assign({}, m, { thue: ['10%', KCT, ''][i] }); }) });
function don(docstatus, thue, thieu) { return { message: { name: 'DMH-MAU-013', ncc: 'C', ten_ncc: 'Nhà in Mẫu', ngay: '2026-11-20', hen: '2026-12-30', da_nhan: 0, da_hoa_don: 0, con_nhan: 1500, so_mon_con: 3, docstatus: docstatus, nhom: docstatus ? 'cho_nhan' : 'nhap', tre_ngay: 0,
  mon: DU.mon.map(function (m, i) { return { dong: 'd' + i, ma: m.ma, ten: m.ten, sl: m.sl, dvt: m.dvt, gia: m.gia, tien: m.sl * m.gia, da_nhan: 0, con_lai: m.sl, thue: '' }; }), tong_hang: 65000000, thue: 0, tong: 65000000,
  thue_dong: { chon: thue, nhan: thieu ? 'chưa chọn' : 'KCT', tien: 0, phi: 0, thieu: thieu, gom: 0 },
  ho_so: [['bao-gia', 'Báo giá', 'bao-gia', 'BG final (2) sua lai.pdf', 'pdf'], ['hop-dong', 'Hợp đồng', 'hop-dong', 'scan0007.pdf', 'pdf'], ['mau-da-duyet', 'Mẫu đã duyệt', 'mau-da-duyet', 'IMG_4821.jpg', 'jpg'], ['giao-hang', 'Biên bản giao hàng', 'giao-hang', 'IMG_4822.jpg', 'jpg'], ['hoa-don', 'Hoá đơn', 'hoa-don', 'hd.pdf', 'pdf']].map(function (x, i) {
    return { tep: 't' + i, loai: x[0], ten_loai: x[1], ten: 'DMH-MAU-013_' + x[2] + '_nha-in-mau_1.' + x[4], goc: x[3], url: '/api/method/vagabond.ten_ho_so.mo?tep=t' + i }; }),
  lich_su_nhan: [], phieu_nhap: [], hoa_don: [], gui_thu: {} } }; }
var TIEN = { message: { tien_hang: 65000000, thue: { chon: KCT, nhan: 'KCT', tien: 0, phi: 0, thieu: 0 }, tong: 65000000, ngay_can: '2026-12-30', doi_10: 0, so: { khop: 1, lech: 0 } } };
var TIEN10 = { message: { tien_hang: 65000000, thue: { chon: 'x', nhan: 'mỗi món một mức', tien: 5000000, phi: 0, thieu: 1 }, tong: 70000000, ngay_can: '2027-01-05', doi_10: 1, so: { khop: null, lech: 0 } } };
var LOI = { message: { loi: 'Túi giấy 28 x 29 cm: chưa chọn mã hàng.' } };

async function vao(t) { await t.waitForTimeout(500); await t.click('.gt[data-nhom="TM"]'); await t.waitForSelector('[data-go="PO"]'); await t.click('[data-go="PO"]'); await t.waitForSelector('[data-po]'); }
async function tha(t) { await t.setInputFiles('#bgmTep', { name: 'bao-gia-mau.pdf', mimeType: 'application/pdf', buffer: Buffer.from('%PDF-1.4 mau') }); }
async function kiem(t) { await tha(t); await t.waitForSelector('[data-bgmncc]', { timeout: 9000 }); await t.waitForTimeout(500); }
async function moDon(t) { await t.click('[data-po]'); await t.waitForSelector('[data-bgmthem]'); }
function toi(t, s) { return t.evaluate(function (x) { document.querySelector(x).scrollIntoView({ block: 'center' }); }, s); }
function m(ten, dl, fn) {
  return { ten: ten, cho: '.gwrap', du_lieu: Object.assign({ 'vagabond.atelier.cua_toi': { message: { duoc_tao: 0 } }, 'vagabond.mua_hang.ds_po': DS, 'vagabond.mua_hang.xem_po': don(0, 'Chưa chọn', 1),
    'vagabond.tep_dinh_kem.nap_tam': { message: { url: '/private/files/bao-gia-mau.pdf', ten: 'bao-gia-mau.pdf', anh: 0, duoi: 'PDF' } },
    'vagabond.bao_gia_mua.doc_bao_gia': { message: { ma: 'mau1' } }, 'vagabond.bao_gia_mua.ket_qua': xong(kq(KCT)), 'vagabond.bao_gia_mua.xem_thu': TIEN,
    'vagabond.bao_gia_mua.tim_mon': { message: { ds: DU.mon.map(function (x) { return { ma: x.ma, ten: x.ten, dvt: x.dvt }; }) } } }, dl),
    mo: async function (t) { await vao(t); await fn(t); await t.waitForTimeout(400); } };
}
module.exports = [
  m('1-don-mua', {}, async function () {}),
  m('2-dang-doc', { 'vagabond.bao_gia_mua.ket_qua': { message: { trang_thai: 'dang' } } }, async function (t) { await tha(t); await t.waitForSelector('#bgmCho'); }),
  m('3-doc-loi', { 'vagabond.bao_gia_mua.ket_qua': { message: { trang_thai: 'loi', loi: 'Hệ thống không thấy dòng hàng nào trên tệp. Kiểm lại đúng tệp báo giá chưa.' } } }, async function (t) { await tha(t); await t.waitForSelector('[data-bgmlai]', { timeout: 9000 }); }),
  m('4-kiem-du', { 'vagabond.bao_gia_mua.ket_qua': xong(DU) }, kiem),
  m('5-kiem-thue', { 'vagabond.bao_gia_mua.ket_qua': xong(DU) }, async function (t) { await kiem(t); await toi(t, '#bgmTien'); }),
  m('6-thieu-ma', { 'vagabond.bao_gia_mua.xem_thu': LOI }, async function (t) { await kiem(t); await toi(t, '[data-bgmgy]'); }),
  m('7-moi-mon-mot-muc', { 'vagabond.bao_gia_mua.ket_qua': xong(RIENG), 'vagabond.bao_gia_mua.xem_thu': TIEN10 }, async function (t) { await kiem(t); await toi(t, '#bgmTien'); }),
  m('8-chon-ma', { 'vagabond.bao_gia_mua.xem_thu': LOI }, async function (t) { await kiem(t); await t.click('[data-bgmma="2"]'); await t.waitForSelector('.shi'); }),
  m('9-don-nhap', {}, moDon),
  m('10-ho-so', { 'vagabond.mua_hang.xem_po': don(1, KCT, 0) }, async function (t) { await moDon(t); await toi(t, '[data-bgmhsthem]'); }),
  m('11-doi-thue', {}, async function (t) { await moDon(t); await t.click('[data-bgmdoithue]'); await t.click('[data-bgmthue="Mỗi món một mức"]'); }),
  m('12-them-ho-so', {}, async function (t) { await moDon(t); await t.click('[data-bgmthem]'); await t.waitForSelector('#bgmGiay'); })
];
