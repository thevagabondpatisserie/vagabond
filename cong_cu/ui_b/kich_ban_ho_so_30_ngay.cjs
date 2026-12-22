/* v943 Bổ sung hồ sơ trong 30 ngày (anh Việt 22/12/2026): Cài đặt nhân sự, thẻ nhắc Chấm công, hồ sơ còn thiếu.
 * Dữ liệu bịa cho việc chụp, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_ho_so_30_ngay.cjs --che-do bat --khung 390x844
 */
'use strict';
var ns = require('./kich_ban_nhan_su.cjs'), bdh = require('./kich_ban_ban_dong_hanh.cjs');
function lay(ds, ten) { return ds.filter(function (x) { return x.ten === ten; })[0]; }
function chep(o) { return JSON.parse(JSON.stringify(o)); }
var CD = lay(ns, 'cai-dat-nhan-su'), CC = lay(bdh, 'bdh-vao-ca');
var dlCd = chep(CD.du_lieu), hs = dlCd['vagabond.onboard.cai_dat_xem'].message.ho_so;
hs.muc = [['ngay_sinh', 'Thông tin cơ bản', 'Ngày sinh', 'bb', 1], ['so_cccd', 'Căn cước', 'Số và ngày cấp căn cước', 'bb', 0],
  ['bang_thpt', 'Học vấn và giấy tờ', 'Trình độ và bằng tốt nghiệp THPT', 'han', 0], ['bang_sau', 'Học vấn và giấy tờ', 'Bằng sau THPT', 'han', 0],
  ['syll', 'Học vấn và giấy tờ', 'Sơ yếu lý lịch có xác nhận địa phương', 'han', 0], ['kham_sk', 'Học vấn và giấy tờ', 'Giấy khám sức khoẻ', 'han', 0],
  ['khan_cap', 'Thông tin thêm', 'Liên hệ khẩn cấp', 'khong', 0], ['dan_toc', 'Thông tin thêm', 'Dân tộc, tôn giáo', 'an', 0]].map(function (x) {
  return { k: x[0], ten_phan: x[1], ten: x[2], mac_dinh: x[3] === 'han' ? 'khong' : x[3], dung: x[3], khoa: x[4] }; });
function cuon(chon) { return function (t) { return t.evaluate(function (c) { var x = document.querySelector(c); if (x) x.scrollIntoView({ block: 'center' }); }, chon).then(function () { return t.waitForTimeout(300); }); }; }

async function moMuc(t) { await CD.mo(t); await t.click('text=Mục hồ sơ bắt buộc và ẩn'); await t.waitForSelector('[data-nscdmuc]'); await t.waitForTimeout(400); }

function phan(k, ten, mo, tt, sau, sua) { return { k: k, ten: ten, mo: mo, tt: tt, thieu: [], thieu_han: sau || [], sua: sua || 0, bi_tra: 0 }; }
var HO_SO = { ma: 'HSNS-GIA-1', trang_thai: 'Đã duyệt', nhan: ['Đã duyệt', 'g'], ban_luu: 7, la_chu: 1, duyet_duoc: 0, quyen: { luu: 0, gui: 0, duyet: 0, tra_lai: 0 },
  ho_ten: 'Nguyễn Thử Nghiệm', email: '', sdt: '0900000318', ten_bo_phan: 'Phục vụ', ngay_bat_dau: '2026-11-11', bo_sung: 1,
  phan: [phan('co_ban', 'Thông tin cơ bản', 'Ngày sinh, giới tính, nơi ở', 'xong'), phan('cccd', 'Căn cước', 'Số, ngày cấp, ảnh 2 mặt', 'xong'),
    phan('ngan_hang', 'Tài khoản nhận lương', 'Ngân hàng, số tài khoản', 'xong'), phan('hoc_van', 'Học vấn và giấy tờ', 'Bằng THPT', 'han', ['Sơ yếu lý lịch', 'Giấy khám sức khoẻ'], 1),
    phan('them', 'Thông tin thêm', 'Liên hệ khẩn cấp', 'co')],
  xong: 4, tong: 5, che_do: { syll: 'han', kham_sk: 'han', bang_sau: 'khong', chung_chi: 'khong', bang_thpt: 'bb' },
  ho_so: { trinh_do: 'THPT', bang_cap: [], chung_chi: [], tep: { bang_thpt: { ten: 'nguyen-thu-nghiem-bang-thpt.jpg', kb: 210, loai: 'anh' } } }, da_dong_y: 1, thieu: [], phan_tra_lai: [], nen: { canh_dai: 1600, kb: 500 },
  chon: { trinh_do: ['Dưới THPT', 'THPT', 'Trung cấp', 'Cao đẳng', 'Đại học', 'Sau đại học'], gioi_tinh: ['Nam', 'Nữ', 'Khác'], hon_nhan: [] }, nhat_ky: [],
  nhac: { so: 3, thieu: ['Học vấn và giấy tờ: sơ yếu lý lịch', 'Học vấn và giấy tờ: giấy khám sức khoẻ', 'Công việc ở tiệm: email'], han: '2026-12-11', con: 10, tt: 'cho_lam', chu: 'Còn 10 ngày', canh_bao: 'Hết ngày 11/12/2026 mà chưa đủ, bạn sẽ không được chấm công nữa.' },
  cong_viec: { ten: 'Công việc ở tiệm', gt: { ho_ten: 'Nguyễn Thử Nghiệm', bo_phan: 'PV', ten_bo_phan: 'Phục vụ', chi_nhanh: 'Điểm Mẫu', ngay_bat_dau: '2026-11-11', loai_nv: 'Toàn thời gian', email: '' },
    thieu: [], thieu_han: ['Email'], sua: 0, sua_email: 1, bi_tra: 0 } };
function ccNhac(them) {
  var d = chep(CC.du_lieu);
  d['vagabond.cham_cong.cua_toi'].message.nhac_hs = Object.assign({ ma: 'HSNS-GIA-1', so: 3, cau: 'Còn thiếu: Học vấn và giấy tờ (sơ yếu lý lịch, giấy khám sức khoẻ); Công việc ở tiệm (email)',
    han: '2026-12-11', con: 10, tt: 'cho_lam', chu: 'Còn 10 ngày', canh_bao: 'Hết ngày 11/12/2026 mà chưa đủ, bạn sẽ không được chấm công nữa.', cho_duyet: 0 }, them || {});
  d['vagabond.ho_so_nhan_su.xem'] = { message: HO_SO };
  return d;
}
function moHs(t) { return CC.mo(t).then(function () { return t.click('[data-ccnhachs]'); }).then(function () { return t.waitForTimeout(700); }); }
function hsTaiLai(laChu, them) {
  var d = ccNhac(), x = chep(HO_SO);
  x.ho_so.tep.bang_thpt.mo_lai = them ? '' : 'Ảnh mờ, không đọc được số hiệu bằng'; x.ho_so.tep.bang_thpt.thay = laChu ? 1 : 0;
  x.la_chu = laChu; x.cho_mo_lai = laChu ? 0 : 1; if (!laChu) { x.bo_sung = 0; x.phan[3].sua = 0; }
  if (!them) x.phan[3].tai_lai = ['Bằng tốt nghiệp THPT'];
  d['vagabond.ho_so_nhan_su.xem'] = { message: x };
  return d;
}
async function moHv(t) { await moHs(t); await t.click('[data-hsphan="hoc_van"]'); await t.waitForTimeout(500); }
module.exports = [
  { ten: 'hs30-nv-can-tai-lai', cho: '.gwrap', mo: moHs, du_lieu: hsTaiLai(1) },
  { ten: 'hs30-nv-tai-lai', cho: '.gwrap', mo: moHv, du_lieu: hsTaiLai(1) },
  { ten: 'hs30-kt-cho-tai-lai', cho: '.gwrap', mo: moHv, du_lieu: hsTaiLai(0, 1) },
  { ten: 'hs30-kt-da-cho', cho: '.gwrap', mo: moHv, du_lieu: hsTaiLai(0) },
  { ten: 'hs30-cai-dat', cho: '.gwrap', mo: async function (t) { await moMuc(t); await cuon('[data-nscdmuc="bang_sau"]')(t); }, du_lieu: dlCd },
  { ten: 'hs30-cai-dat-chon', cho: '.gwrap', mo: async function (t) { await moMuc(t); await t.click('[data-nscdmuc="khan_cap"]'); await t.waitForTimeout(500); }, du_lieu: dlCd },
  { ten: 'hs30-cham-cong', cho: '.gwrap', mo: CC.mo, du_lieu: ccNhac() },
  { ten: 'hs30-cham-cong-qua-han', cho: '.gwrap', mo: CC.mo, du_lieu: ccNhac({ so: 1, cau: 'Còn thiếu: Học vấn và giấy tờ (sơ yếu lý lịch)', con: -4, tt: 'qua_han', chu: 'Quá hạn 4 ngày', canh_bao: 'Đã quá hạn từ 11/12/2026. Bổ sung ngay, nếu không bạn sẽ không được chấm công nữa.' }) },
  { ten: 'hs30-ho-so', cho: '.gwrap', mo: moHs, du_lieu: ccNhac() },
  { ten: 'hs30-hoc-van', cho: '.gwrap', mo: async function (t) { await moHs(t); await t.click('[data-hsphan="hoc_van"]'); await t.waitForTimeout(500); }, du_lieu: ccNhac() },
  { ten: 'hs30-email', cho: '.gwrap', mo: async function (t) { await moHs(t); await t.click('[data-hscv]'); await t.waitForTimeout(500); await cuon('[data-hscvo="email"]')(t); }, du_lieu: ccNhac() }
];
