/* v784: kịch bản máy chụp Gửi BGĐ, UNC cả lô, Chia sẻ UNC của Lô chi MB. Dữ liệu bịa, không lấy từ site thật. */
'use strict';
var goc = require('./kich_ban_lo_chi_780.cjs');
var nen = goc[4].du_lieu;
var SAU = JSON.parse(JSON.stringify(nen['vagabond.lo_chi.chi_tiet'] ? nen['vagabond.lo_chi.chi_tiet'].message : null));
function lay(ten) { for (var i = 0; i < goc.length; i++) if (goc[i].ten === ten) return goc[i]; }
var sauGoc = lay('v780-lo-chi-sau').du_lieu['vagabond.lo_chi.chi_tiet'].message;
var UNC = [['gui', 'Đã gửi email 09:42', true], ['khong_email', 'Chưa có email, cần chia sẻ', true], ['chua_unc', 'Chưa đính UNC', false], ['chia_se', 'Đã mở chia sẻ 10:05', true], ['cho', 'Chờ ghi nhận rồi tự gửi', true]];
var LO = JSON.parse(JSON.stringify(sauGoc));
LO.bgd_ban = 0; LO.bgd_luc = '';
LO.quyen = { fin: true, gd: true, lap: true };
LO.unc_lo = { ten: 'UNC-lo-mau.pdf', url: '/private/files/UNC-lo-mau.pdf', luc: '2026-12-10 16:20:00', boi: 'ketoan@example.com' };
LO.dong.forEach(function (d, i) { var u = UNC[i % UNC.length]; d.unc = u[0]; d.nhan_unc = u[1]; d.co_unc = u[2]; });
var LO_TM = JSON.parse(JSON.stringify(LO)); LO_TM.quyen = { lap: true }; LO_TM.unc_lo = {};
var BGD = { message: { ban: 2, bgd_ban: 0, bgd_luc: '', ly_do: '', tin: 'Lô chi LC-261210-001 bản 2 chờ duyệt lệnh trên MB: 80.400.000 đ, 5 lệnh\n- Nguyên liệu: 52.370.000 đ (2 lệnh)\n- Bao bì: 18.200.000 đ (1 lệnh)\n- Trái cây: 6.350.000 đ (1 lệnh)\n- Khác: 3.480.000 đ (1 lệnh)\nKế toán đã chấp nhận 1 lệnh Cần xem.\nXem lô: app Kế toán > Hồ sơ thanh toán > Lô chi MB.' } };
var DSU = { message: { tep: [{ ten: 'UNC-APP-261210-000112.pdf', url: '/private/files/UNC-mau-112.pdf' }] } };
function dl(lo) { var x = Object.assign({}, nen); x['vagabond.lo_chi.chi_tiet'] = { message: lo }; x['vagabond.lo_chi.xem_bgd'] = BGD; x['vagabond.tra_tien_app.ds_unc'] = DSU; return x; }
async function moLo(t) {
  await t.click('.gt[data-nhom="KT"]'); await t.waitForSelector('[data-go="APPTT"]'); await t.click('[data-go="APPTT"]');
  await t.waitForSelector('#hsLoChi'); await t.click('#hsLoChi'); await t.waitForTimeout(500);
  await t.click('[data-lc="LC-261210-001"]'); await t.waitForTimeout(600);
}
module.exports = [
  { ten: 'v784-lo-sau-unc', cho: '.gwrap', mo: moLo, du_lieu: dl(LO) },
  { ten: 'v784-lo-sau-cuoi', cho: '.gwrap', mo: async function (t) { await moLo(t); await t.evaluate(function () { var s = document.querySelector('.gwrap') || document.scrollingElement; window.scrollTo(0, 99999); document.querySelectorAll('*').forEach(function (e) { if (e.scrollHeight > e.clientHeight + 40) e.scrollTop = 99999; }); }); await t.waitForTimeout(300); }, du_lieu: dl(LO) },
  { ten: 'v784-gui-bgd', cho: '.gwrap', mo: async function (t) { await moLo(t); await t.click('#lcBgd'); await t.waitForTimeout(700); }, du_lieu: dl(LO) },
  { ten: 'v784-dong-chia-se', cho: '.gwrap', mo: async function (t) { await moLo(t); await t.click('[data-lcd="APP-261210-000112"]'); await t.waitForTimeout(400); }, du_lieu: dl(LO) },
  { ten: 'v784-hop-chia-se', cho: '.gwrap', mo: async function (t) { await moLo(t); await t.click('[data-lcd="APP-261210-000112"]'); await t.waitForTimeout(400); await t.click('[data-lccs]'); await t.waitForTimeout(800); }, du_lieu: dl(LO) },
  { ten: 'v784-thu-mua', cho: '.gwrap', mo: moLo, du_lieu: dl(LO_TM) }
];
