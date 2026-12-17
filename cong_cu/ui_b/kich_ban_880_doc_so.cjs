'use strict';
/* v880: Chụp trang sổ công thức thành phiếu đề xuất (anh Việt chọn 16/12/2026).
 * Chụp bằng ĐÚNG app_bep.js, giao diện mới, máy chủ giả. Mã, tên, số là dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_880_doc_so.cjs --che-do bat --khung 390x844 --ra /tmp/anh880
 */
function trangSo(tieuDe, dong) {
  var y = 70, t = dong.map(function (d) { y += 34; return '<text x="28" y="' + y + '">' + d + '</text>'; }).join('');
  var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="420"><rect width="300" height="420" fill="#f6f1e4"/>' +
    '<g font-family="Comic Sans MS, cursive" font-size="20" fill="#24306b"><text x="28" y="50" font-size="24">' + tieuDe + '</text>' + t + '</g></svg>';
  return 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64');
}
var ANH = [trangSo('Đào confit', ['Đào ngâm 300', 'Đường 80', 'Đào 50', 'Trứng 2 quả']), trangSo('Ganache đào', ['Kem 400 ml', 'Đào confit 200'])];
function nl(ma, ten, sl, dvt, them) { return Object.assign({ ma: ma, ten: ten, viet: ten, sl: sl, dvt: dvt || 'Gram' }, them || {}); }
var CHO_DAO = [{ ma: 'NVLT90003', ten: 'Đào ngâm hộp', dvt: 'Gram' }, { ma: 'NVLT90004', ten: 'Đào tươi', dvt: 'Gram' }];
var CHO_KEM = [{ ma: 'NVLT90005', ten: 'Kem sữa béo Mẫu', dvt: 'Ml' }, { ma: 'NVLT90008', ten: 'Kem phô mai Mẫu', dvt: 'Gram' }];
function duLieu(daChon) {
  return { sizes: [], dong: [
    { id: 's0', ten: 'Đào confit', viet: 'Đào confit', dvt: 'Gram', dich: '', gram: {}, con: { me: 430.5, dong: [
      nl('NVLT90003', 'Đào ngâm hộp', 300.5, 'Gram', { viet: 'Đào ngâm' }), nl('NVLT90002', 'Đường cát trắng', 80, 'Gram', { viet: 'Đường' }),
      daChon ? nl('NVLT90004', 'Đào tươi', 50, 'Gram', { viet: 'Đào' }) : nl('', 'Đào', 50, 'Gram', { can_chon: 1, chon: CHO_DAO }),
      daChon ? nl('NVLT90006', 'Trứng gà', 2, 'Quả', { viet: 'Trứng' })
        : nl('NVLT90006', 'Trứng gà', 0, 'Quả', { viet: 'Trứng', xem_so: 'Máy không đọc được số trên sổ: nhập số.' })] } },
    { id: 's1', ten: 'Ganache đào', viet: 'Ganache đào', dvt: 'Gram', dich: daChon ? 'cap1' : '', gram: {}, con: { me: 600, dong: [
      daChon ? nl('NVLT90005', 'Kem sữa béo Mẫu', 400, 'Ml', { viet: 'Kem' }) : nl('', 'Kem', 400, 'Ml', { can_chon: 1, chon: CHO_KEM }),
      { viet: 'Đào confit', ten: 'Đào confit', sl: 200, dvt: 'Gram', dong_id: 's0' }] } }] };
}
function duLieuTrung() {
  /* Codex #839 vòng 3: hai thành phần cùng tên, dòng sổ trùng thì Bếp chọn đúng thành phần. */
  var d = duLieu(true);
  d.dong[1].ten = d.dong[1].viet = 'Đào confit';
  d.dong.push({ id: 's2', ten: 'Bánh Đào Mẫu', viet: 'Bánh Đào Mẫu', dvt: 'Gram', dich: '', gram: {}, con: { me: 0, dong: [
    nl('', 'Đào confit', 120, 'Gram', { dvt_so: '', can_chon: 1, chon: [], chon_trong: [{ id: 's0', ten: 'Đào confit' }, { id: 's1', ten: 'Đào confit' }] })] } });
  return d;
}
function phieu(tt, ai, dl, quyen) {
  return { message: { name: 'DXCT-26-12-0090', loai: 'Mới', ten_banh: ai === 'Đang đọc' ? '' : 'Bánh Đào Mẫu', trang_thai: tt, bom_goc: '', ly_do: '',
    ghi_chu_khai: '', nguoi_de_xuat: 'bep@mau.thu', ten_nguoi_de_xuat: 'Bếp Mẫu', ket_qua: {}, thieu_gia: [], gia: {},
    quyen: quyen || { sua: 1, duyet: 0 }, du_lieu: dl, anh_so: ANH, ai_trang_thai: ai, ai_loi: '' } };
}
var DS = { message: { ds: [
  { name: 'DXCT-26-12-0090', ten_banh: 'Bánh Đào Mẫu', loai: 'Mới', ten_nguoi_de_xuat: 'Bếp Mẫu', modified: '2026-12-16 21:40', trang_thai: 'Nháp' },
  { name: 'DXCT-26-11-0003', ten_banh: 'Bánh Bưởi Mẫu', loai: 'Mới', ten_nguoi_de_xuat: 'Lab Mẫu', modified: '2026-11-14 10:00', trang_thai: 'Đã ghi sổ' }],
  dem: { tat_ca: 2, 'Nháp': 1, 'Đã ghi sổ': 1 }, con_nua: 0 } };
function du(ct) { return { 'vagabond.de_xuat_cong_thuc.danh_sach': DS, 'vagabond.de_xuat_cong_thuc.chi_tiet': ct }; }
async function moDs(t) {
  await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="DXCT"]'); await t.click('[data-go="DXCT"]');
  await t.waitForSelector('#dxChup'); await t.waitForTimeout(400);
}
async function moPhieu(t) { await moDs(t); await t.click('[data-dxmo]'); await t.waitForTimeout(900); }
async function cuon(t, sel) { await t.evaluate(function (s) { var e = document.querySelector(s); if (e) e.scrollIntoView({ block: 'start' }); window.scrollBy(0, -80); }, sel); await t.waitForTimeout(300); }
function m(ten, d, fn) { return { ten: ten, cho: '.gwrap', du_lieu: d, mo: async function (t) { await t.waitForTimeout(600); await fn(t); await t.waitForTimeout(400); } }; }
module.exports = [
  m('880-1-trang-chu', du(phieu('Nháp', 'Đã đọc', duLieu(false))), async function (t) { await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="DXCT"]'); }),
  m('880-2-danh-sach', du(phieu('Nháp', 'Đã đọc', duLieu(false))), moDs),
  m('880-3-dang-doc', du(phieu('Nháp', 'Đang đọc', { sizes: [], dong: [] })), moPhieu),
  m('880-4-nhap-dau', du(phieu('Nháp', 'Đã đọc', duLieu(false))), moPhieu),
  m('880-5-dong-vang', du(phieu('Nháp', 'Đã đọc', duLieu(false))), async function (t) { await moPhieu(t); await cuon(t, '[data-dxcchon]'); }),
  m('880-7-trung-thanh-phan', du(phieu('Nháp', 'Đã đọc', duLieuTrung())), async function (t) { await moPhieu(t); await cuon(t, '[data-dxcnoi]'); }),
  m('887-phieu-trong', du(phieu('Nháp', 'Đã đọc', duLieu(false))), async function (t) { await moDs(t); await t.click('#vgbFab'); await t.waitForTimeout(900); await cuon(t, '#dxChupPhieu'); }),
  m('880-6-ke-toan', du(phieu('Chờ Kế toán', 'Đã đọc', duLieu(true), { sua: 1, duyet: 1 })), async function (t) { await moPhieu(t); await cuon(t, '[data-dxdich]'); }),
];
