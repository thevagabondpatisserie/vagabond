/* v1101: hộp nhắc đồng ý chấm công mỗi lần vào app, thẻ đầu màn Chấm công, dòng xem lại lựa chọn. Dữ liệu giả.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1101_nhac_dong_y.cjs --che-do bat --khung 390x844 --ra <thư mục> */
'use strict';
var ns = require('./kich_ban_nhan_su.cjs');
var CC = ns.filter(function (m) { return m.ten === 'cham-cong'; })[0], CUA_TOI = 'vagabond.cham_cong.cua_toi';
function d(tat) {
  var x = JSON.parse(JSON.stringify(CC.du_lieu));
  Object.assign(x[CUA_TOI].message, { dong_y: { anh: 1, vi_tri: tat.indexOf('vi_tri') < 0 ? 1 : 0, thiet_bi: tat.indexOf('thiet_bi') < 0 ? 1 : 0 }, dong_y_tat: tat });
  x['vagabond.thong_bao.tinh_hinh'] = { message: { may_cua_toi: 0, hoi_vi_tri: tat.length ? 0 : 1, dong_y_tat: tat, co_thu_vien: 1, co_khoa: 1, tong_may: 1 } };
  return x;
}
/* Máy chụp không phải điện thoại thật: đặt kết quả đọc máy như một iPhone đã thêm app ra màn hình chính. */
async function moHop(t) {
  await t.addInitScript(function () {
    Object.defineProperty(navigator, 'userAgent', { get: function () { return 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)'; } });
    Object.defineProperty(navigator, 'standalone', { get: function () { return true; } });
    Object.defineProperty(screen, 'width', { get: function () { return 390; } });
    window.Notification = { permission: 'default', requestPermission: function () { return Promise.resolve('granted'); } }; window.PushManager = window.PushManager || function () { };
    /* chup.cjs khoá serviceWorker thành rỗng, nên bọc navigator để dòng Thông báo ra như điện thoại thật. */
    var that = window.navigator, sw = { ready: new Promise(function () { }), register: function () { return Promise.resolve({}); }, addEventListener: function () { } };
    Object.defineProperty(window, 'navigator', { configurable: true, value: new Proxy(that, { get: function (o, k) { if (k === 'serviceWorker') return sw; var v = Reflect.get(o, k, o); return typeof v === 'function' ? v.bind(o) : v; } }) });
    navigator.permissions.query = function () { return Promise.resolve({ state: 'prompt' }); };
  });
  await t.goto('http://vgb.thu/bep'); await t.waitForSelector('[data-qdcho]', { timeout: 15000 }); await t.waitForTimeout(400);
}
async function bamVao(t) { await CC.mo(t); await t.locator('[data-cccham]').click(); await t.waitForSelector('[data-qdcho]', { timeout: 15000 }); await t.waitForTimeout(400); }
async function cuon(t) { await CC.mo(t); await t.locator('[data-ccdysua]').last().scrollIntoViewIfNeeded(); await t.waitForTimeout(400); }
module.exports = [
  { ten: '1-hop-nhac', cho: '.gwrap', mo: moHop, du_lieu: d(['vi_tri', 'thiet_bi']) },
  { ten: '2-the-dau-man', cho: '.gwrap', mo: CC.mo, du_lieu: d(['vi_tri', 'thiet_bi']) },
  { ten: '3-xem-lai', cho: '.gwrap', mo: cuon, du_lieu: d([]) },
  { ten: '4-bam-vao-ca', cho: '.gwrap', mo: bamVao, du_lieu: d(['vi_tri', 'thiet_bi']) }
];
