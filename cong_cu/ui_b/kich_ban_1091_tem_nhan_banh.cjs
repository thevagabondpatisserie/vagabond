/* v1091: màn Nhận bánh in tem hộp lúc nhận bánh, và chính con tem ở hai khổ giấy (40x30 và Brother 62x45).
 *   node cong_cu/ui_b/chup.cjs --ra /tmp/anh --che-do bat --khung 390x844 --kich-ban cong_cu/ui_b/kich_ban_1091_tem_nhan_banh.cjs
 * TEM=<thư mục>: ghi thêm tờ tem app gửi đi in (tem_40.html, tem_62.html) để chụp hoặc in thử.
 * ANH=<thư mục>: lấy ảnh món từ thư mục đó thay ảnh trống. */
'use strict';
var fs = require('fs'), path = require('path');
var KHO = { 40: { k: 'tem_40x30', rong: 40, cao: 30, cuon: 0, ngang: 0, doc: 0 }, 62: { k: 'tem_62x45', rong: 62, cao: 45, cuon: 0, ngang: 0, doc: 0 } };
function cho(ma, ten, nhom, sl, han, mot) { return { ma_hang: ma, ten_banh: ten, nhom: nhom, so_luong: sl, da_nhan: 0, dien_san: sl, hinh: '/files/' + ma + '.jpg', han_ngay: han, moi_banh_mot_tem: mot }; }
function bang(kho) {
  return { ngay: '2026-11-20', diem: 'Kho Thử - TV', so_dot: 1, dot_moi: 2, tinh_trang: 'Dang nhan', noi_in: { diem: 'THU', kho_tem: KHO[kho], co_may: 1 },
    dong: [{ ma_hang: 'THU-1', ten_banh: 'Bánh Ổ Thử Cà Phê, size 12cm', nhom: 'Bánh ổ sinh nhật', hinh: '/files/THU-1.jpg', ton_dau: 0, cac_dot: { 1: 5 }, tong_nhan: 5, tong_co: 5, so_tem: 5, tem_cho: 0, han_dung: '2026-11-23' },
      { ma_hang: 'THU-2', ten_banh: 'Bánh Thử Trà Xanh', nhom: 'Bánh lạnh', hinh: '/files/THU-2.jpg', ton_dau: 0, cac_dot: { 1: 8 }, tong_nhan: 8, tong_co: 8, so_tem: 1, tem_cho: 1, han_dung: '2026-11-23' }],
    cho: [cho('THU-3', 'Bánh Ổ Thử Hoa Hồng, size 16cm', 'Bánh ổ sinh nhật', 2, 3, 1), cho('THU-4', 'Bánh Hộp Thử Mùa Đông', 'Hộp bánh theo mùa', 4, null, 1),
      cho('THU-5', 'Bánh Thử Xoài', 'Bánh lạnh', 12, 3, 0)] };
}
/* Icon và mã vạch do máy chủ vẽ: gọi đúng hàm máy chủ (tem_lenh.py), mã vạch giả. */
var VE = JSON.parse(require('child_process').execFileSync('python3', ['-B', '-c',
  'import json\nfrom vagabond.khung.kiem_thu import nen; nen.gia_lap()\nfrom vagabond import tem_lenh as T\nprint(json.dumps({"v": T.ean13_svg("2009999990017"), "h": {k: T.hinh_bao_quan(k) for k in T.HINH_BAO_QUAN}}))'],
  { cwd: path.resolve(__dirname, '..', '..'), encoding: 'utf8' }).trim().split('\n').pop());
function tem(ten, n, han, bq, hinh) { return { ma_hang: 'T', ten: ten, n: n, dong_goi: '2026-11-20', han: han, bao_quan: bq, bq_hinh: VE.h[hinh] || '', ma_vach: bq ? '2009999990017' : '', vach: bq ? VE.v : '' }; }
var TEM = [tem('Bánh Ổ Thử Hoa Hồng, size 16cm', 1, '2026-11-23', 'BẢO QUẢN TỦ MÁT 2 - 4°C', 'mat'), tem('Bánh Hộp Thử Mùa Đông', 1, '', ''),
  tem('Bánh Ổ Thử Tên Rất Dài Mille Crêpes Đào Ruby Mùa Hè, size 18cm', 1, '2026-11-24', 'BẢO QUẢN NHIỆT ĐỘ PHÒNG', 'phong'),
  tem('Bánh Thử Cấp Đông', 1, '2026-12-20', 'BẢO QUẢN TỦ ĐÔNG -18°C', 'dong'), tem('Bánh Quy Thử', 1, '2026-12-20', 'HỘP KÍN, KHÔNG ĐỂ TỦ MÁT', 'hop_kin')];
function man(ten, kho, lam) {
  return { ten: ten, cho: '.gwrap', du_lieu: { 'vagabond.nhan_banh.bang': { message: bang(kho) },
      'vagabond.nhan_banh.ghi_nhan': { message: Object.assign(bang(kho), { cho: [], tem: TEM }) }, 'vagabond.nhan_banh.in_tem': { message: Object.assign(bang(kho), { tem: [] }) } },
    mo: async function (t) {
      if (process.env.ANH) await t.route('**/files/**', function (r) {
        var f = path.join(process.env.ANH, path.basename(r.request().url()));
        return fs.existsSync(f) ? r.fulfill({ status: 200, contentType: 'image/jpeg', body: fs.readFileSync(f) }) : r.fallback();
      });
      await t.waitForTimeout(500);
      await t.click('.gt[data-nhom="NK"], .gt[data-nhom="TM"]');
      await t.waitForTimeout(500);
      await t.evaluate(function () { var e = document.querySelector('[data-go]:not(.gt)'); e.setAttribute('data-go', 'NBANH'); e.click(); });
      await t.waitForSelector('#nbIn');
      if (lam) await lam(t);
      await t.waitForTimeout(400);
    } };
}
function inThu(kho) {
  return async function (t) {
    await t.evaluate(function () { window.open = function () { return { document: { write: function (s) { window.__tem = s; }, close: function () { } }, close: function () { }, location: {} }; }; });
    await t.click('#nbIn');
    await t.waitForFunction(function () { return window.__tem; });
    var s = await t.evaluate(function () { return window.__tem; });
    if (process.env.TEM) fs.writeFileSync(path.join(process.env.TEM, 'tem_' + kho + '.html'), s);
  };
}
module.exports = [
  man('tem-nhan', 40),
  man('tem-cuoi', 40, async function (t) { await t.evaluate(function () { var b = document.getElementById('vgbBody'); b.scrollTop = b.scrollHeight; }); }),
  man('tem-so', 40, async function (t) { await t.click('[data-nbxem="so"]'); }),
  man('tem-in-40', 40, inThu(40)),
  man('tem-in-62', 62, inThu(62))
];
