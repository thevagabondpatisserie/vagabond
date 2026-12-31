/* v1295: nút Vào ca, Ra ca phải nằm trọn trong màn đầu, trên thanh nút đáy, không phải cuộn. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1289_nut_len_dau.cjs --che-do bat --khung 320x568,375x667,393x771 --ra <thư mục>
 * 393x771 là iPhone 393x852 trừ vùng tai thỏ và vạch đáy, vì Chromium không giả được hai vùng đó. */
'use strict';
var CC = require('./kich_ban_nhan_su.cjs').filter(function (m) { return m.ten === 'cham-cong'; })[0], K = 'vagabond.cham_cong.cua_toi';
var BAN = { ban_dong_hanh: { ma: 'rua-cham-rai', so_ca: 0 } }, RA = { nut: { viec: 'ra', chu: 'Ra ca' } };
function m(ten, them, thieuDongY) {
  var x = JSON.parse(JSON.stringify(CC.du_lieu));
  Object.assign(x[K].message, { bay_gio: '2026-12-31 12:35' }, BAN, them);
  return { ten: ten, cho: '.gwrap', du_lieu: x, mo: async function (t) {
    await CC.mo(t); await t.waitForTimeout(300);
    var r = await t.evaluate(function () {
      window.scrollTo(0, 0);
      var b = document.querySelector('[data-cccham],[data-ccchuahs]').getBoundingClientRect(), f = document.querySelector('[data-cclich]');
      return { tren: Math.round(b.top), duoi: Math.round(b.bottom), san: Math.round(f ? f.parentNode.parentNode.getBoundingClientRect().top : innerHeight), cao: innerHeight };
    });
    console.log('      ' + ten + ' ' + JSON.stringify(r) + (r.duoi <= r.san ? ' LOT' : ' BI CHE'));
    if (r.duoi > r.san && !thieuDongY) throw new Error('nút chấm bị khuất, phải cuộn mới thấy');
  } };
}
var VIEC = { ds: [], xong: 0, tong: 1, con_chan: 1, con_ten: ['Đếm 10 món đầu ngày ở quầy bánh'], chan_bat: 1, cau_chan: 'Còn việc' };
module.exports = [
  m('phat-sinh', { nut: { viec: 'vao', chu: 'Vào ca phát sinh' }, ca: null, ps_thang: { cau: 'Tháng này còn phải làm 42 tiếng.' } }),
  m('vao-ca', {}),
  m('ra-ca', Object.assign({ ca: Object.assign({}, CC.du_lieu[K].message.ca, { vao: '05:54' }), hoi: { k: 'ra', con: -35, tc: 1, het: '14:30' } }, RA)),
  m('con-viec', Object.assign({ viec: VIEC }, RA)),
  m('nhac-nhieu', { thieu: { dau: 'ra', ten_ngay: 'Thứ Tư 30/12', ten_ca: 'Full Sáng', co: '05:54' }, nhac_hs: { so: 3, ma: 'HS1', tt: 'qua_han', chu: 'Quá hạn', cau: 'Căn cước, ảnh thẻ, sổ hộ khẩu', canh_bao: 'Quá hạn bổ sung hồ sơ.' } }),
  m('chua-chon-ban', { ban_dong_hanh: { ma: '', so_ca: 0 } }),
  m('chua-ho-so', { co_ho_so: 0 }),
  m('chua-dong-y', { dong_y_tat: ['vi_tri'] }, 1)
];
