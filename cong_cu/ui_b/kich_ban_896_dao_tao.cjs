/* v896 Pâtisserie University: chụp ĐÚNG app_bep.js giao diện mới với máy chủ giả. Câu hỏi và tên là dữ liệu bịa để chụp,
 * không phải câu hỏi thật của tiệm.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_896_dao_tao.cjs --che-do bat --khung 390x844 --ra /tmp/pu896
 */
'use strict';
var VAI = ['System Manager', 'Giám đốc', 'Quản lý cửa hàng', 'Sales User'];
function khoiDong() {
  return { message: { kho: ['Kho Tổng - TV'], nhom: [], vai: VAI, toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Phục vụ' },
    quyen_nen: null, ho_so_nv: null, cham_cong: { nv: 1, ql: 0, cho_duyet: 0 } } };
}
var CUNG_CA = [], TAT_CA = [];
function ccToi(them) {
  return Object.assign({ co_ho_so: 1, ho_ten: 'Nguyễn Thử Nghiệm', bay_gio: '2026-12-01 05:52', nut: { viec: 'vao', chu: 'Vào ca' }, phien_ban_dong_y: 'CC-1',
    ca: { ma: 'L1', ten_ca: 'Full Sáng', gio: '06:00 - 14:30', ten_ngay: 'Hôm nay 01/12', diem: 'Điểm Mẫu' }, chup_anh: 1, kiem: 'wifi_dinh_vi',
    dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, anh_dang_ky: 'Đã duyệt',
    dk: [{ k: 'wifi', ok: 1, chu: 'Wifi công ty' }, { k: 'vi_tri', ok: 1, chu: 'Đúng vị trí' }],
    gan_day: [{ ma: 'L0', ten_ngay: 'Thứ Hai 30/11', ten_ca: 'Full Sáng', vao: '05:54', ra: '14:30', chu: 'Đúng giờ', mau: 'g' }],
    ban_dong_hanh: { ma: 'gau-truc', so_ca: 42 }, dau: { moi: 2, cung_ca: CUNG_CA, tat_ca: TAT_CA } }, them || {});
}

function moCC(t) { return t.click('.gt[data-nhom="NS"]').then(function () { return t.waitForSelector('[data-go="NSCC"]'); }).then(function () { return t.click('[data-go="NSCC"]'); }).then(function () { return t.waitForTimeout(700); }); }
var CAU = [
  { ma: 'C1', cau_hoi: 'Bánh kem lạnh đã bày ở quầy đủ 4 giờ, cất ở đâu?', chu_de: 'bao_quan', chu_de_ten: 'Bảo quản', do_kho: 'de',
    lua_chon: [{ k: 'a', chu: 'Tủ mát sau, 2 đến 6 độ' }, { k: 'b', chu: 'Tủ trưng bày' }, { k: 'c', chu: 'Kệ thường' }], da_tra_loi: 0 },
  { ma: 'C2', cau_hoi: 'Khách hỏi bánh có hạt không, em trả lời thế nào?', chu_de: 'chao_khach', chu_de_ten: 'Chào khách', do_kho: 'de',
    lua_chon: [{ k: 'a', chu: 'Chắc là không có' }, { k: 'b', chu: 'Dạ để em kiểm thành phần rồi báo anh chị' }], da_tra_loi: 0 },
  { ma: 'C3', cau_hoi: 'Is this cake nut-free?', chu_de: 'tieng_anh', chu_de_ten: 'Tiếng Anh Pastry', do_kho: 'de',
    lua_chon: [{ k: 'a', chu: 'Yes, it is nut-free.' }, { k: 'b', chu: 'Sorry, it contains almonds.' }], da_tra_loi: 0 }
];
function daTra(c, chon, dap, gt) { return Object.assign({}, c, { da_tra_loi: 1, chon: chon, dap_an: dap, dung: chon === dap ? 1 : 0, giai_thich: gt }); }
var GT = 'Quá 4 giờ thì chuyển bánh về tủ mát sau, ghi lên sổ Kiểm bánh.';
function dl(cc, tq, luot, traLoi) {
  var d = { 'vagabond.nhan_su.khoi_dong': khoiDong(), 'vagabond.cham_cong.cua_toi': { message: cc }, 'vagabond.dao_tao.tong_quan': { message: tq },
    'vagabond.dao_tao.luot_hom_nay': { message: { cau: luot || CAU, xong: 0 } } };
  if (traLoi) d['vagabond.dao_tao.tra_loi'] = function (a) { return { message: { dung: a.chon === 'a' ? 1 : 0, chon: a.chon, dap_an: 'a', giai_thich: GT } }; };
  return d;
}
var TQ = { chuoi: 12, bo_hien_tai: 'de', co_cau_hoi: 1, hom_nay: { da: 0, tong: 3 }, bo: { de: { ten: 'Dễ', bac: 'Học việc', dung: 14, tong: 30 }, vua: { ten: 'Vừa', bac: 'Vững nghề', dung: 0, tong: 0 }, kho: { ten: 'Khó', bac: 'Kèm người mới', dung: 0, tong: 0 } } };
var TQ_TRONG = { chuoi: 0, bo_hien_tai: 'de', co_cau_hoi: 0, hom_nay: { da: 0, tong: 0 }, bo: { de: { dung: 0, tong: 0 }, vua: { dung: 0, tong: 0 }, kho: { dung: 0, tong: 0 } } };
async function moPU(t) { await moCC(t); await t.click('[data-pumo]'); await t.waitForTimeout(700); }
async function moChoi(t) { await moPU(t); await t.click('[data-puchoi]'); await t.waitForTimeout(600); }
module.exports = [
  { ten: 'pu-cham-cong-the', cho: '.gwrap', mo: async function (t) { await moCC(t); await t.evaluate(function () { var x = document.querySelector('[data-pumo]'); if (x) x.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }, du_lieu: dl(ccToi(), TQ) },
  { ten: 'pu-chinh', cho: '.gwrap', mo: moPU, du_lieu: dl(ccToi(), TQ) },
  { ten: 'pu-kho-trong', cho: '.gwrap', mo: moPU, du_lieu: dl(ccToi(), TQ_TRONG) },
  { ten: 'pu-cau-1', cho: '.gwrap', mo: moChoi, du_lieu: dl(ccToi(), TQ, null, 1) },
  { ten: 'pu-cau-dung', cho: '.gwrap', mo: async function (t) { await moChoi(t); await t.click('[data-puchon="a"]'); await t.waitForTimeout(500); }, du_lieu: dl(ccToi(), TQ, null, 1) },
  { ten: 'pu-cau-sai', cho: '.gwrap', mo: async function (t) { await moChoi(t); await t.click('[data-puchon="b"]'); await t.waitForTimeout(500); }, du_lieu: dl(ccToi(), TQ, null, 1) },
  { ten: 'pu-cau-dai', cho: '.gwrap', mo: moChoi, du_lieu: dl(ccToi(), TQ, [Object.assign({}, CAU[0], { cau_hoi: 'Khách nhận bánh kem lúc 10 giờ, nói sẽ để trong xe tới 3 giờ chiều rồi mới về nhà. Bạn dặn khách điều gì trước khi giao bánh?', lua_chon: [{ k: 'a', chu: 'Nên cất bánh vào tủ mát ngay, hoặc hẹn giờ lấy muộn hơn' }, { k: 'b', chu: 'Để trong xe bật máy lạnh là đủ' }, { k: 'c', chu: 'Không cần dặn vì có hộp giấy' }, { k: 'd', chu: 'Hỏi lại quản lý ca rồi mới trả lời khách' }] })], 1) },
  { ten: 'pu-chuoi-dai', cho: '.gwrap', mo: moPU, du_lieu: dl(ccToi(), Object.assign({}, TQ, { chuoi: 1086, hom_nay: { da: 3, tong: 3 } })) },
  { ten: 'pu-xong', cho: '.gwrap', mo: async function (t) { await moChoi(t); for (var i = 0; i < 3; i++) { await t.click('[data-punext]'); await t.waitForTimeout(300); } }, du_lieu: dl(ccToi(), TQ, [daTra(CAU[0], 'a', 'a', GT), daTra(CAU[1], 'b', 'b', 'Hỏi lại bếp trước khi trả lời khách.'), daTra(CAU[2], 'b', 'b', 'almond là hạnh nhân.')]) }
];
