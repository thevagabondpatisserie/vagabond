'use strict';
/* v989: thẻ Hướng dẫn chế biến trên màn In giấy cho bếp; màn Hướng dẫn chế biến có dòng lệch và hạn dùng chờ soát.
 * Chụp bằng ĐÚNG app_bep.js, máy chủ giả, mã và tên bịa. Danh mục lựa chọn: python3 -c "in json an_toan_mon.danh_muc()" > $DM989
 *   DM989=/tmp/dm989.json node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_989_to_huong_dan.cjs --che-do bat --khung 390x844 --ra /tmp/anh989
 */
var DM = JSON.parse(require('fs').readFileSync(process.env.DM989 || '/tmp/dm989.json', 'utf8'));
var DU = {
  'vagabond.giay_bep.danh_sach_mon_huong_dan': { message: { ds: [
    { ma: 'BTPB90001', ten: 'Mousse xoài Mẫu', anh: '', trang_thai: '' }, { ma: 'BTPB90002', ten: 'Cốt bánh vani Mẫu, loại dùng cho bánh ổ', anh: '', trang_thai: 'Nháp' },
    { ma: 'BAWC90150', ten: 'Bánh Su Kem Mẫu', anh: '', trang_thai: 'Đang dùng' }] } },
  'vagabond.huong_dan_che_bien.danh_sach': { message: { danh_sach: [{ name: 'HDCB-1', ma_mon: 'BTPB90001', ten_mon: 'Mousse xoài Mẫu', trang_thai: 'Nháp', so_buoc: 2 }], so_mon_chua_co: 0 } },
  'vagabond.huong_dan_che_bien.chi_tiet': { message: { name: 'HDCB-1', ma_mon: 'BTPB90001', ten_mon: 'Mousse xoài Mẫu', trang_thai: 'Nháp', phien_ban: 1, me_chuan: 6000, dvt_me: 'Gram',
    dinh_luong: [{ ma_hang: 'NVLT90001', ten: 'Purée xoài Mẫu', so_luong: 2520, dvt: 'Gram' }, { ma_hang: 'NVLT90002', ten: 'Đường cát Mẫu', so_luong: 540, dvt: 'Gram' }],
    buoc: [], tieu_chi: [], dm: DM, cho_soat: { gio: 72, bao_quan: 'BẢO QUẢN ĐÔNG -18°C' }, lech_ct: [{ ten: 'Đường cát Mẫu', co: 540, dung: 480, dvt: 'Gram', phan_tram: 12 }],
    an_toan: { tt: { moc: 'hoan_thien', bao_quan: 'mat', chang: { chinh: 48, dong: 0 } }, di_ung: { co: [], nguon: {}, chua_gan: [], la: [], co_cong_thuc: 1 } } } }
};
async function inGiay(t) {
  await t.click('.gt[data-nhom="SX"]'); await t.waitForSelector('[data-go="INGIAY"]'); await t.click('[data-go="INGIAY"]'); await t.waitForSelector('#igHdChon'); await t.waitForTimeout(300);
}
async function chon(t, ma) {
  await t.click('#igHdChon'); await t.waitForSelector('.shi'); await t.waitForTimeout(200);
  await t.evaluate(function (m) { Array.prototype.filter.call(document.querySelectorAll('.shi'), function (x) { return x.textContent.indexOf(m) >= 0; })[0].click(); }, ma);
  await t.waitForTimeout(300);
}
async function toi(t, s) { await t.evaluate(function (x) { document.querySelector(x).scrollIntoView({ block: 'center' }); }, s); await t.waitForTimeout(300); }
async function soan(t) {
  await t.goto(new URL(t.url()).origin + '/huong-dan-che-bien'); await t.waitForSelector('[data-m]', { timeout: 15000 }); await t.click('[data-m]'); await t.waitForSelector('#hdChep'); await t.waitForTimeout(400);
}
function m(ten, fn) { return { ten: ten, cho: '.gwrap', du_lieu: DU, mo: async function (t) { await t.waitForTimeout(600); await fn(t); await t.waitForTimeout(400); } }; }
module.exports = [
  m('989-1-in-giay', async function (t) { await inGiay(t); await toi(t, '#igHdIn'); }),
  m('989-2-chon', async function (t) { await inGiay(t); await t.click('#igHdChon'); await t.waitForSelector('.shi'); }),
  m('989-3-da-chon', async function (t) { await inGiay(t); await chon(t, 'BTPB90001'); await chon(t, 'BTPB90002'); await toi(t, '#igHdIn'); }),
  m('989-4-cho-soat', async function (t) { await soan(t); }),
  m('989-5-lech', async function (t) { await soan(t); await t.click('details.card summary'); await t.evaluate(function () { document.querySelector('.hd-bang').previousElementSibling.scrollIntoView({ block: 'center' }); }); }),
  m('989-6-hoi-luu', async function (t) { await soan(t); await t.click('#hdLuu'); })
];
