/* v724 (Sales báo 06/12/2026, ảnh iPhone dọc): ba hàng chip lọc màn Vận đơn bị thẻ cắt mép phải
 * và không lướt ngang được, phải xoay ngang máy mới xem hết.
 * Nguyên nhân: style viết thẳng flex:0 0 auto của locHang thắng luật ui-b flex:1 1 100% (không
 * !important), nên hàng chip rộng bằng tổng chip (750 tới 1190 điểm) và không còn gì để cuộn.
 *
 * Chạy ĐÚNG app_bep.js với máy chủ giả, dữ liệu bịa 13 vận đơn nhiều kênh, nhiều khung giờ.
 * Đo: mỗi hàng .lochang không rộng hơn thẻ; hàng nhiều chip cuộn ngang được; vuốt bánh xe ngang
 * trên hàng đầu thì hàng chạy thật.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_724_van_don_chip.cjs --che-do ca-hai \
 *     --khung 360x780,390x844 --vai thu-mua --ra /tmp/anh724
 * v1097: Sales, quản lý, kế toán mở màn này thì vào màn Đơn hàng, nên chụp bằng vai còn giữ màn Vận đơn.
 */
'use strict';
async function moMan(t, tu, tieuDe) {
  await t.fill('.vgbtim', tu);
  await t.waitForSelector('#vgbKQ .hub');
  await t.evaluate(function (td) {
    var h = Array.prototype.slice.call(document.querySelectorAll('#vgbKQ .hub')).filter(function (x) { return (x.innerText || '').indexOf(td) >= 0; })[0];
    h.click();
  }, tieuDe);
  await t.waitForSelector('#vgbBack');
  await t.waitForTimeout(600);
}
var DS = [];
var kenh = ['BE', 'Shipper nội bộ', 'Ahamove', 'Grab Express', 'Khách tự lấy'];
var gio = ['10h - 12h', '13h - 15h', '15h - 17h', '17h - 19h', '19h - 21h'];
for (var i = 0; i < 13; i++) DS.push({ name: 'VD-THU-' + i, ma_don: '900' + i, khach: 'Khách Thử ' + i, tag_gio: i < 3 ? '' : gio[i % 5], phuong: 'Phường Thử ' + (i % 4), kenh: kenh[i % 5], shipper: 'Shipper Giả ' + (i % 3),
  dia_chi: i + ' Đường Mẫu', mon_chinh: 'Bánh Thử', so_mon: 1, trang_thai: 'Đang giao', tien_thu_ho: i % 2 ? 100000 : 0, goi_truoc: i % 2, chup_truoc: i % 3 === 0 ? 1 : 0 });
module.exports = [{ ten: 'van-don-chip', cho: '.gwrap',
  du_lieu: { 'vagabond.van_don.danh_sach': { message: DS }, 'vagabond.van_don.bo_loc': { message: { so_thieu_the_gio: 3 } },
    'vagabond.van_don.ds_shipper': { message: [] }, 'vagabond.van_don.ds_diem_pickup': { message: [] } },
  mo: async function (t) { await moMan(t, 'vận đơn', 'Vận đơn'); await t.waitForSelector('.lochang'); await t.evaluate(function () { document.querySelector('.lochang').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); },
  kiem: async function (t, bat) {
    var loi = await t.evaluate(function () {
      var loi = [];
      Array.prototype.slice.call(document.querySelectorAll('.lochang')).forEach(function (r, i) {
        var cha = r.parentElement.getBoundingClientRect(), b = r.getBoundingClientRect();
        if (b.right > cha.right + 0.5) loi.push('hàng ' + i + ' rộng ' + Math.round(b.width) + ' tràn khung ' + Math.round(cha.width));
        var cuoi = r.lastElementChild;
        if (r.scrollWidth > r.clientWidth + 1) {
          var tr = r.scrollLeft; r.scrollLeft = 9999; var sau = r.scrollLeft; r.scrollLeft = tr;
          if (sau <= tr) loi.push('hàng ' + i + ' không cuộn được');
        } else if (cuoi && cuoi.getBoundingClientRect().right > cha.right + 0.5) loi.push('hàng ' + i + ' chip cuối bị cắt, không cuộn được');
      });
      return loi;
    });
    /* Vuốt thật bằng bánh xe ngang trên hàng đầu: chip cuối phải vào được tầm nhìn. */
    var r = await t.$('.lochang');
    var bb = await r.boundingBox();
    await t.mouse.move(bb.x + bb.width / 2, bb.y + bb.height / 2);
    var truoc = await r.evaluate(function (e) { return e.scrollLeft; });
    await t.mouse.wheel(600, 0); await t.waitForTimeout(400);
    var sau = await r.evaluate(function (e) { return { s: e.scrollLeft, can: e.scrollWidth > e.clientWidth + 1 }; });
    if (sau.can && sau.s <= truoc) loi.push('vuốt ngang hàng đầu không chạy');
    return loi;
  } }];
