/* v1003: nút Tải lại trên đầu mọi màn, chạy trong trình duyệt thật (máy chủ giả, dữ liệu giả).
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1003_tai_lai.cjs --che-do bat --khung 390x844 --ra /tmp/anh
 * Mỗi kịch bản tự dừng với lỗi nếu bấm Tải lại mà rời màn, mất chữ đang gõ hay nhảy lên đầu trang. */
'use strict';
var goc = require('./kich_ban_729_hop_thu.cjs');
function lay(ten) { return goc.filter(function (x) { return x.ten === ten; })[0]; }
function dung(cau, dk) { if (!dk) throw new Error('KHÔNG ĐẠT: ' + cau); }
var DL = lay('hop-thu').du_lieu;

module.exports = [
  { ten: 'dang-tai-lai', cho: '.gwrap', du_lieu: DL, mo: async function (t) {
    await lay('hop-thu').mo(t);
    await t.evaluate(function () { window.scrollTo(0, 120); var b = document.getElementById('vgbBody'); if (b) b.scrollTop = 120; });
    var cho = function () { return t.evaluate(function () { var b = document.getElementById('vgbBody'); return [Math.round(window.scrollY), b ? Math.round(b.scrollTop) : 0].join(','); }); };
    var truoc = await cho();
    var soGoi = 0; t.on('request', function (r) { if (/hop_thu_khach\.danh_sach/.test(r.url())) soGoi++; });
    await t.click('#vgbTai');
    dung('mũi tên đang quay', await t.evaluate(function () { return document.getElementById('vgbTai').classList.contains('quay'); }));
    await t.waitForTimeout(900);
    dung('có hỏi lại danh sách chat', soGoi >= 1);
    dung('hết quay', !await t.evaluate(function () { return document.getElementById('vgbTai').classList.contains('quay'); }));
    dung('vẫn ở Chat tư vấn khách', /Chat tư vấn khách/.test(await t.innerText('.vh')));
    var sau = await cho();
    dung('giữ chỗ đang đọc: ' + truoc + ' thành ' + sau, truoc === sau);
    await t.evaluate(function () { window.scrollTo(0, 0); var b = document.getElementById('vgbBody'); if (b) b.scrollTop = 0; });
    await t.waitForTimeout(200);
  } },
  { ten: 'dang-go-thi-hoi', cho: '.gwrap', du_lieu: DL, mo: async function (t) {
    await lay('hoi-thoai').mo(t);
    var o = await t.$('.gwrap textarea, .vf textarea, textarea');
    dung('có ô soạn tin', !!o);
    await o.click(); await t.keyboard.type('Tin đang soạn dở');
    await t.click('#vgbTai'); await t.waitForTimeout(500);
    dung('có hỏi hoặc báo, chữ còn nguyên', (await t.evaluate(function (x) { return x.value; }, o)) === 'Tin đang soạn dở');
  } }
];
