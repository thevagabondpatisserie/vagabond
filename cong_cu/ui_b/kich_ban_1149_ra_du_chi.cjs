/* v1149: kết quả rà ngay trên đợt dự chi chờ duyệt, chụp bằng ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1149_ra_du_chi.cjs --che-do bat --khung 390x844 --ra /tmp/anh1149 */
'use strict';
var MA = 'DC-26-12-20';
var NHA = [['CÔNG TY BAO BÌ MẪU', 222500000, 222500000], ['CÔNG TY TNHH THƯƠNG MẠI RAU QUẢ VÀ THỰC PHẨM MẪU', 5108000, 5108000], ['CÔNG TY SỮA MẪU', 17064000, 17064000],
  ['CÔNG TY TRỨNG MẪU', 6900000, 6900000], ['HỘ KINH DOANH TÚI MẪU', 3650000, 7300000], ['CÔNG TY RƯỢU MẪU', 0, 23253000]];
var DONG = NHA.map(function (x, i) { return { idx: i + 1, ncc: 'N' + i, ten_ncc: x[0], nhom: 'Công ty', hoa_don: 'HDM-MAU-' + i, so_hd: String(100 + i), ngay_hd: '2026-11-20', han: '2026-12-10',
  con_no: x[2], dang_giu: 0, co_the_tra: x[2], so_tra: x[1], gia_han: x[2] - x[1], ghi_chu: '', hen_dot: '', app: '', ket_qua: '' }; });
var TRA = NHA.reduce(function (a, x) { return a + x[1]; }, 0), CO = NHA.reduce(function (a, x) { return a + x[2]; }, 0);
var DOT = { ma: MA, ngay_dot: '2026-12-20', trang_thai: 'Cho giam doc', nhan: 'Chờ giám đốc duyệt', tong_tra: TRA, tong_gia_han: CO - TRA, tong_de_nghi: CO,
  so_du: 1350000000, so_du_thieu: ['Ngân hàng Mẫu ···0001'], an_so_du: 0, dong: DONG, so_ngay_no: {}, tra_truoc: {}, quyen: { sua: 0, fin: 0, gd: 1 }, ly_do_tra_lai: '', fin_boi: 'Kế Toán Mẫu', fin_luc: '2026-12-19', gd_boi: '', gd_luc: '' };
function r(i, muc, nhan, ly, nhac) { return { ncc: 'N' + i, ten: NHA[i][0], tien: NHA[i][1], so_hd: 1, muc: muc, nhan: nhan, ly: ly.map(function (c) { return { muc: muc, cau: c }; }), nhac: nhac || [] }; }
var DAT = [r(2, 'Dat', 'Nên duyệt', []), r(3, 'Dat', 'Nên duyệt', []), r(4, 'Dat', 'Nên duyệt', [], ['Đã trả trước 3.650.000 đ chưa nối hoá đơn, cộng đợt này vẫn trong số còn nợ.'])];
function ket(rows, muc, nhan) { return { message: { ket: { ma: MA, muc: muc, nhan: nhan, rows: rows, qua_han: [{ ten: NHA[5][0], tien: 23253000, so: 3 }] } } }; }
var XEM = ket([r(0, 'Can xem', 'Cần xem', ['Số tiền gấp 3,1 lần mức thường trả (70.696.800 đ).', 'Khoản từ 100.000.000 đ trở lên, giám đốc xem trực tiếp.'], ['Hoá đơn HDM-MAU-0 có hàng nhập kho nhưng chưa nối phiếu nhập, chưa so được số lượng.']),
  r(1, 'Can xem', 'Cần xem', ['Bơ mẫu tăng giá 24% so lần mua 01/12/2026, dòng này chênh 950.000 đ.'])].concat(DAT), 'Can xem', 'Cần xem');
function man(ten, tra, them) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.du_chi.ds': { message: { dot: [{ name: MA, ngay_dot: '2026-12-20', trang_thai: 'Cho giam doc', nhan: DOT.nhan, tong_tra: TRA, tong_gia_han: CO - TRA }],
    ke_tiep: '2026-12-20', hom_nay: '2026-12-19', xa_nhat: 60, quyen: { sua: 0 } } }, 'vagabond.lich_du_chi.lich': { message: { ngay: [], so_du: {}, quyen: {} } },
    'vagabond.du_chi.chi_tiet': { message: DOT }, 'vagabond.ra_du_chi.dot': tra },
    mo: async function (t) {
      await t.goto('http://vgb.thu/du-chi-cong-no'); await t.waitForSelector('[data-dcnxem]', { timeout: 10000 }); await t.click('[data-dcnxem]');
      await t.waitForSelector('#dcnRa'); await t.waitForTimeout(700); if (them) await them(t);
    } };
}
module.exports = [
  man('v1149-can-xem', XEM),
  man('v1149-cuon', XEM, async function (t) { await t.evaluate(function () { document.getElementById('dcnRa').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); }),
  man('v1149-mo-du', XEM, async function (t) { await t.click('#dcnRa [data-ra="mo"]'); await t.evaluate(function () { document.getElementById('dcnRa').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); }),
  man('v1149-nhieu-nha', ket([0, 1, 2, 3, 4, 0, 1, 2, 3, 4, 0, 1].map(function (i) { return r(i, 'Can xem', 'Cần xem', ['Bơ mẫu tăng giá 24% so lần mua 01/12/2026, dòng này chênh 950.000 đ.']); }), 'Can xem', 'Cần xem'),
    async function (t) { await t.evaluate(function () { document.getElementById('dcnRa').scrollIntoView({ block: 'start' }); }); await t.waitForTimeout(300); }),
  man('v1149-nen-duyet', ket(DAT, 'Dat', 'Nên duyệt')),
  man('v1149-hoi-lai', XEM, async function (t) { await t.click('#dcnGd'); await t.waitForTimeout(500); })
];
