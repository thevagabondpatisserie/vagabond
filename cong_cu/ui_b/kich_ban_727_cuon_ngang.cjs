/* v727 (Felix 07/12/2026, ảnh màn hoá đơn quầy trên máy tính): hàng chip lọc giấu thanh cuộn,
 * chuột không vuốt được nên chip phía sau bị che. Phần 95-cuon-ngang.js gắn nút ‹ ›, lăn chuột
 * và kéo chuột cho mọi hàng .cuon-ngang đang tràn.
 *
 * Chạy ĐÚNG app_bep.js với máy chủ giả, dùng lại 13 vận đơn bịa của kịch bản 724.
 * Đo trên hàng chip đầu đang tràn:
 *   - có nút › hiện, nút ‹ ẩn, nút cao rộng từ 44 điểm, nằm trong khung hàng;
 *   - bấm › thì hàng lướt sang phải và hiện ‹; bấm ‹ lướt về;
 *   - lăn chuột dọc trên hàng thì hàng lướt ngang;
 *   - kéo chuột thì hàng lướt, và lần nhả chuột không chọn chip (aria-pressed không đổi);
 *   - hàng không tràn không có nút.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_727_cuon_ngang.cjs --che-do ca-hai \
 *     --khung 390x844,1440x900 --ra /tmp/anh727
 */
'use strict';
var goc = require('./kich_ban_724_van_don_chip.cjs')[0];
module.exports = [{ ten: 'cuon-ngang-727', cho: goc.cho, du_lieu: goc.du_lieu,
  mo: async function (t) { await goc.mo(t); await t.waitForTimeout(400); },
  kiem: async function (t) {
    var loi = [];
    var tim = await t.evaluate(function () {
      var ds = Array.prototype.slice.call(document.querySelectorAll('.cuon-ngang'));
      var tran = ds.filter(function (r) { return r.scrollWidth > r.clientWidth + 2; });
      var khong = ds.filter(function (r) { return r.clientWidth > 0 && r.scrollWidth <= r.clientWidth + 2; });
      tran.forEach(function (r, i) { r.setAttribute('data-thu727', 'tran' + i); });
      return { tran: tran.length, khongCoNut: khong.filter(function (r) { return r.querySelector('[data-cnmui]'); }).length };
    });
    /* Màn rộng đủ chỗ cho mọi chip thì không có gì để lướt: chỉ cần không có nút thừa. */
    if (!tim.tran) return loi;
    if (tim.khongCoNut) loi.push(tim.khongCoNut + ' hàng không tràn mà vẫn có nút mũi tên');
    var sel = '[data-thu727="tran0"]';
    async function doc() {
      return t.evaluate(function (s) {
        var r = document.querySelector(s), kh = r.getBoundingClientRect();
        function nut(c) {
          var b = r.querySelector(':scope > .cn-' + c); if (!b) return null;
          var st = getComputedStyle(b), q = b.getBoundingClientRect();
          return { hien: st.display !== 'none', w: q.width, h: q.height, trong: q.left >= kh.left - 0.5 && q.right <= kh.right + 0.5 };
        }
        var on = r.querySelector('[aria-pressed="true"]');
        return { s: r.scrollLeft, trai: nut('trai'), phai: nut('phai'), chon: on ? on.textContent : '' };
      }, sel);
    }
    var a = await doc();
    if (!a.phai || !a.phai.hien) loi.push('hàng tràn mà không hiện nút ›');
    else {
      if (a.phai.w < 44 || a.phai.h < 44) loi.push('nút › nhỏ hơn 44 điểm: ' + Math.round(a.phai.w) + 'x' + Math.round(a.phai.h));
      if (!a.phai.trong) loi.push('nút › nằm ngoài khung hàng');
    }
    if (a.trai && a.trai.hien) loi.push('đang ở đầu hàng mà vẫn hiện nút ‹');
    await t.click(sel + ' > .cn-phai'); await t.waitForTimeout(700);
    var b = await doc();
    if (!(b.s > a.s + 50)) loi.push('bấm › mà hàng không lướt (' + a.s + ' -> ' + b.s + ')');
    if (!b.trai || !b.trai.hien) loi.push('đã lướt sang mà không hiện nút ‹');
    if (b.chon !== a.chon) loi.push('bấm › làm đổi chip đang chọn');
    await t.click(sel + ' > .cn-trai'); await t.waitForTimeout(700);
    var c = await doc();
    if (!(c.s < b.s - 50)) loi.push('bấm ‹ mà hàng không lướt về');
    /* Lăn chuột dọc. */
    await t.evaluate(function (s) { document.querySelector(s).scrollLeft = 0; }, sel); await t.waitForTimeout(100);
    var bb = await (await t.$(sel)).boundingBox();
    await t.mouse.move(bb.x + bb.width * 0.4, bb.y + bb.height / 2);
    await t.mouse.wheel(0, 300); await t.waitForTimeout(400);
    var d = await doc();
    if (!(d.s > 50)) loi.push('lăn chuột dọc trên hàng mà hàng không lướt ngang');
    /* Kéo chuột: lướt mà không chọn chip. */
    await t.evaluate(function (s) { document.querySelector(s).scrollLeft = 0; }, sel); await t.waitForTimeout(100);
    var truoc = await doc();
    await t.mouse.move(bb.x + bb.width * 0.6, bb.y + bb.height / 2);
    await t.mouse.down(); await t.mouse.move(bb.x + bb.width * 0.6 - 60, bb.y + bb.height / 2, { steps: 4 });
    await t.mouse.move(bb.x + bb.width * 0.6 - 160, bb.y + bb.height / 2, { steps: 6 }); await t.mouse.up();
    await t.waitForTimeout(700);
    var e = await doc();
    if (!(e.s > 100)) loi.push('kéo chuột mà hàng không lướt (' + e.s + ')');
    if (e.chon !== truoc.chon) loi.push('kéo chuột xong lại chọn nhầm chip: ' + e.chon);
    await t.evaluate(function (s) { document.querySelector(s).scrollLeft = 0; }, sel); await t.waitForTimeout(300);
    return loi;
  } }];
