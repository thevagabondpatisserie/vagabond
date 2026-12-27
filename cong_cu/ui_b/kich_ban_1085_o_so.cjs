/* v1087 (anh Việt 27/12/2026): số ở mọi ô điền phải có dấu ngăn cách. Gõ bằng bàn phím của trình duyệt trên
 * đúng app_bep.js, máy chủ giả: ô thấy "26.500" mà máy chủ nhận 26500. Dữ liệu bịa, dùng lại của v890.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1085_o_so.cjs --che-do bat --khung 390x844 --ra /tmp/anh1085
 */
'use strict';
var SI = require('./kich_ban_890_gia_si.cjs');
function lay(ten) { return SI.filter(function (m) { return m.ten === ten; })[0]; }
function them(goc, ten, kiem) { return Object.assign({}, goc, { ten: ten, kiem: kiem }); }

function doc(t, c) {
  return t.evaluate(function (c) {
    var o = document.querySelector(c), goc = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
    return { hien: goc.get.call(o), so: o.value, tro: o.selectionStart, dang: document.activeElement === o };
  }, c);
}

/* v1111: gõ như bộ gõ tiếng Việt trên Windows, bằng đúng đường soạn chữ của Chromium. */
async function boGo(t, chu, chot) {
  var s = await t.context().newCDPSession(t);
  for (var i = 1; i <= chu.length; i++) await s.send('Input.imeSetComposition', { text: chu.slice(0, i), selectionStart: i, selectionEnd: i });
  if (chot) await s.send('Input.insertText', { text: chu });
}
var POS = require('./kich_ban_989_ho_so_khach.cjs')[0];

module.exports = [
  { ten: 'v1111-bo-go-tinh-tien', cho: '.gwrap', du_lieu: POS.du_lieu, mo: async function (t) {
    await POS.mo(t); await t.$eval('#posGiam', function (o) { o.scrollIntoView({ block: 'center' }); });
  }, kiem: async function (t) {
    var loi = [], d;
    await t.click('#posGiam'); await boGo(t, '198108', true);
    d = await doc(t, '#posGiam'); if (d.hien !== '198.108' || d.so !== '198108') loi.push('chốt cụm: ' + JSON.stringify(d));
    await t.keyboard.press('Control+A'); await boGo(t, '50000', false);
    await t.$eval('#posGiam', function (o) { o.blur(); }); await t.waitForTimeout(300);
    d = await doc(t, '#posGiam'); if (d.hien !== '50.000' || d.so !== '50000') loi.push('rời ô khi đang soạn: ' + JSON.stringify(d));
    return loi;
  } },
  them(lay('v899-2-sheet-ngung-ban'), 'v1087-1-gia-hop-dong', async function (t) {
    var loi = [], o = '#bsiGia';
    function sai(vi, d, hien, so, tro) { if (d.hien !== hien || d.so !== so || (tro != null && d.tro !== tro)) loi.push(vi + ': ' + JSON.stringify(d) + ', phải là ' + hien + ' / ' + so); }
    sai('vừa mở', await doc(t, o), '26.500', '26500');
    await t.click(o); await t.keyboard.press('Control+A'); await t.keyboard.type('1234567', { delay: 30 });
    sai('gõ mới', await doc(t, o), '1.234.567', '1234567', 9);
    await t.keyboard.press('Backspace'); await t.keyboard.press('Backspace');
    sai('xoá hai số', await doc(t, o), '12.345', '12345');
    await t.keyboard.press('Home'); await t.keyboard.press('ArrowRight'); await t.keyboard.type('9');
    var d = await doc(t, o); sai('sửa giữa số', d, '192.345', '192345', 2);
    if (!d.dang) loi.push('mất con trỏ khi đang gõ');
    await t.keyboard.press('Control+A'); await t.keyboard.type('26500');
    return loi;
  }),
  them(Object.assign({}, lay('v890-1-bang-gia-si'), { mo: async function (t) {
    /* Từ v914 Bảng giá sỉ là thẻ thứ hai trong màn Khách sỉ. */
    await t.click('.gt[data-nhom="BH"]'); await t.click('[data-go="BSIKH"]');
    await t.click('[data-vgbcap="BGSI"]'); await t.waitForSelector('[data-gsgia]'); await t.waitForTimeout(400);
  } }), 'v1087-2-bang-gia-si', async function (t) {
    /* Quét cả màn: không ô số nào từ một nghìn trở lên mà hiện liền một dãy. */
    return t.evaluate(function () {
      var goc = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value'), n = 0, loi = [];
      document.querySelectorAll('input[data-oso]').forEach(function (o) { n++; if (/\d{4}/.test(goc.get.call(o))) loi.push('ô còn hiện ' + goc.get.call(o)); });
      if (!n) loi.push('không thấy ô số nào');
      return loi;
    });
  })
];
