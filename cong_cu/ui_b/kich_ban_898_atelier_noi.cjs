/* v898 Vagabond Atelier: nút micro nói thay gõ, hai nút trả lời loại app, tìm mặt hàng trên toàn
 * danh mục. Chụp ĐÚNG app_bep.js với máy chủ giả. Dữ liệu bịa, không lấy từ site thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_898_atelier_noi.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh898
 */
'use strict';
var MON = ['Kem whipping mẫu 1 lít', 'Kem whipping mẫu hộp 12 x 1 lít', 'Kem whipping thực vật mẫu', 'Bơ lạt mẫu', 'Bột mì mẫu T55'];
function duLieu() {
  return {
    'vagabond.ghim.lay': { message: { ghim: [], toi_da: 5, atelier: {} } },
    'vagabond.atelier.cua_toi': { message: { tat: false, duoc_tao: true, toi_da_app: 20, ds: [] } },
    'vagabond.atelier.xem_truoc': function () {
      return { message: { cau_hinh: { phan_he: 'thu_mua' }, hoi_lai: ['Bạn muốn so giá nhiều nhà cung cấp, hay theo dõi giá một mặt hàng?'],
        lua_chon: [], thay_doi: [], mo_ta: [], ket_qua: null, luot_con: 97 } };
    },
    'vagabond.tim_kiem.tim': function (t) {
      var q = String(t.tu_khoa || '').toLowerCase();
      return { message: MON.filter(function (x) { return !q || x.toLowerCase().indexOf(q) >= 0; })
        .map(function (x, i) { return { name: 'MH-MAU-' + i, item_name: x, stock_uom: 'Lít', image: '' }; }) };
    }
  };
}
async function moTao(t) {
  await t.click('.gt[data-nhom="TM"]');
  await t.waitForSelector('[data-attao]', { timeout: 10000 });
  await t.waitForTimeout(500);
  await t.click('[data-attao]');
  await t.waitForSelector('#atlCau');
}
async function hoiLoai(t) {
  await moTao(t);
  await t.fill('#atlCau', 'Giá whipping ở đâu rẻ');
  await t.click('#atlXem');
  await t.waitForSelector('[data-atlloai]', { timeout: 10000 });
  await t.waitForTimeout(300);
}
module.exports = [
  { ten: 'v898-dang-nghe', cho: '.gwrap', du_lieu: duLieu(), mo: async function (t) {
    await moTao(t);
    await t.evaluate(function () {
      window.SpeechRecognition = window.webkitSpeechRecognition = function () { window.__rec = this; };
      window.webkitSpeechRecognition.prototype.start = function () {};
      window.webkitSpeechRecognition.prototype.stop = function () {};
      window.webkitSpeechRecognition.prototype.abort = function () {};
    });
    await t.click('[data-atlmic="atlCau"]');
    await t.evaluate(function () {
      var r = [{ transcript: 'so giá whipping cho 12 hộp tính cả phí giao' }]; r.isFinal = false;
      window.__rec.onresult({ resultIndex: 0, results: [r] });
    });
    await t.waitForTimeout(300);
  } },
  { ten: 'v898-hoi-loai-app', cho: '.gwrap', du_lieu: duLieu(), mo: async function (t) {
    await hoiLoai(t);
    await t.evaluate(function () { var s = document.querySelectorAll('.atlnhan')[1]; if (s) s.scrollIntoView({ block: 'start' }); });
    await t.waitForTimeout(300);
  } },
  { ten: 'v898-tim-mat-hang', cho: '.gwrap', du_lieu: duLieu(), mo: async function (t) {
    await hoiLoai(t);
    await t.click('[data-atltim]');
    await t.waitForSelector('#atlTimO');
    await t.fill('#atlTimO', 'whipping');
    await t.waitForTimeout(700);
  } }
];
