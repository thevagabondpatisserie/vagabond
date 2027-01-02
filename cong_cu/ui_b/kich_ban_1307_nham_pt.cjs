/* v1307: nhắc chọn nhầm phương thức, nguồn đơn ở màn Tính tiền. Dùng lại màn giả của kịch bản 1283, tên và mã bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1307_nham_pt.cjs --che-do bat --khung 390x844 --ra /tmp/anh1307
 */
'use strict';
var goc = require('./kich_ban_1283_pos_o_anh.cjs');
var GRAB = { loai: 'ma_khac', cau: 'Mã GF-689 là mã của GrabFood, nhưng đang chọn Thẻ - Payoo.', doi: [{ pt: 'GrabFood', nguon: 'GrabFood' }] };
var CK = { loai: 'tien_da_ve', cau: 'Ngân hàng đã nhận 145.000 đ ghi đúng mã bill TCVQ4PFX, nhưng đang chọn Tiền mặt.', doi: [{ pt: 'Chuyển khoản', nguon: '' }] };
function man(ten, viec, nhac) {
  var m = Object.assign({}, goc[0], { ten: ten });
  var cfg = JSON.parse(JSON.stringify(goc[0].du_lieu['vagabond.ban_hang.cau_hinh_ban_hang']));
  cfg.message.pt.forEach(function (p) { if (/^Thẻ/.test(p.v)) { p.bat = 1; p.nhan = 'Mã chuẩn chi trên bill cà thẻ'; p.vd = '249853'; } });
  m.du_lieu = Object.assign({}, goc[0].du_lieu, { 'vagabond.ban_hang.cau_hinh_ban_hang': cfg, 'vagabond.ban_hang.soi_nham': { message: { nhac: nhac } } });
  m.mo = async function (t) {
    await goc[0].mo(t);
    /* Máy rộng chạm ô món; máy hẹp chọn trong bảng Chọn món. */
    if (await t.$('.posx-o')) { await t.$$eval('.posx-o', function (o) { if (!document.querySelector('.posx .posmon')) o[1].click(); }); } else {
      await t.click('#posThem'); await t.waitForSelector('.shl .shi'); await t.click('.shl .shi'); await t.click('#shXong');
    }
    await t.waitForTimeout(500); await viec(t); await t.waitForTimeout(900);
  };
  return m;
}
async function theGrab(t) {
  await t.click('#posPt [data-pt="Thẻ - Payoo"]'); await t.waitForTimeout(400);
  await t.fill('#posMtc', 'GF-689'); await t.$eval('#posMtc', function (o) { o.dispatchEvent(new Event('change')); }); await t.waitForTimeout(500);
  await t.$eval('#posNham', function (o) { o.scrollIntoView({ block: 'center' }); });
}
module.exports = [
  man('1307-1-nhac-duoi-o-ma', theGrab, [GRAB]),
  man('1307-2-hop-truoc-khi-luu', async function (t) { await theGrab(t); await t.click('#posLuu'); }, [GRAB]),
  man('1307-4-khach-tra-bang-gi', async function (t) { await t.click('#posLuu'); }, []),
  man('1307-5-luu-trung', async function (t) { await t.click('#posPt [data-pt="Tiền mặt"]'); await t.waitForTimeout(400); await t.click('#posLuu'); },
    [{ loai: 'bill_cho', doi: [], cau: 'Đang có bill tạm tính TCVBBBBB, bàn B11 lúc 14:05, cùng món và cùng 145.000 đ, chưa thu tiền. Nếu là của khách này thì mở bill đó để thu, đừng lập bill mới.' }]),
  man('1307-3-tien-da-ve', async function (t) { await t.click('#posPt [data-pt="Tiền mặt"]'); await t.waitForTimeout(400); await t.click('#posLuu'); }, [CK]),
];
