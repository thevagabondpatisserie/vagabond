'use strict';
/* v1310 Kho story, Dùng lại, Đăng tay để gắn sticker (anh Việt chọn 31/12/2026). Chụp bằng ĐÚNG
 * app_bep.js, máy chủ giả, story bịa. ANH_STORY=<thư mục có .jpg> để thay ô màu bằng hình thật.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1310_kho_story.cjs --che-do bat --khung 390x844 --ra /tmp/anh1310
 */
var fs = require('fs'), path = require('path');
var D = process.env.ANH_STORY, TEP = D ? fs.readdirSync(D).filter(function (x) { return /\.jpg$/.test(x); }).sort() : [];
function anh(i) {
  if (TEP.length) return 'data:image/jpeg;base64,' + fs.readFileSync(path.join(D, TEP[i % TEP.length])).toString('base64');
  return 'data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 16"><rect width="9" height="16" fill="' + ['#4FDCF2', '#111', '#FAF7F2', '#c98'][i % 4] + '"/></svg>');
}
var MON = [{ ma: 'BASS-GIA-1', ten: 'Mũ mây', anh: '', ngung: 0 }, { ma: 'BASS-GIA-2', ten: 'Pâté sô nhân gà nấm', anh: '', ngung: 0 }, { ma: 'BASS-GIA-3', ten: 'Tháp choux caramel', anh: '', ngung: 1 }];
function han(k, chu, kieu, ngay) { return { k: k, chu: chu, kieu: kieu || '', ngay: ngay || '' }; }
var KHO = [
  { name: 'BD-26-12-0101', tieu_de: 'Mũ mây, chữ nằm sau bánh', luc: '2026-12-29 19:30', so_lan: 1, kenh: [{ k: 'fb' }, { k: 'ig' }], han: han('con', 'Dùng quanh năm'), khong_mon: 0, mon: [MON[0]] },
  { name: 'BD-26-12-0088', tieu_de: 'Pâté sô nóng buổi sáng, ăn cùng ly cà phê đầu ngày ở tiệm', luc: '2026-12-20 07:30', so_lan: 3, kenh: [{ k: 'ig' }], han: han('chua', 'Chưa kiểm hạn'), khong_mon: 0, mon: [MON[1]] },
  { name: 'BD-26-11-0040', tieu_de: 'Tặng khăn tới 15/12', luc: '2026-11-02 11:30', so_lan: 1, kenh: [{ k: 'fb' }, { k: 'ig' }], han: han('het', 'Hết hạn 15/12/2026'), khong_mon: 0, mon: [MON[2], MON[0]] },
  { name: 'BD-26-08-0012', tieu_de: 'Góc cửa sổ ngày mưa', luc: '2026-08-12 19:30', so_lan: 1, kenh: [{ k: 'ig' }], han: han('con', 'Dùng quanh năm'), khong_mon: 1, mon: [] }
].map(function (x, i) { return Object.assign({ anh: anh(i), hieu: 'vagabond' }, x); });
function lich(kho) {
  return { message: { xem: 'bt', moc: '2026-12-31', hom_nay: '2026-12-31', gio_nay: '16:00', loc_kenh: [], duyet: true, gio_vang: [], ky_chu: kho ? '4 story đã đăng' : '1 bản thảo', viec: { cho_duyet: 0, dang_tay: 0, chua_gio: 1, dem: { '': 1 } },
    chu_de: { ds: [{ ma: 'CD-02', ten: 'Story', bt: '📱', cta: [], so: 1, story: 1, hieu: 'vagabond' }, { ma: 'CD-08', ten: 'Seasonal Item', bt: '🍂', cta: [], so: 0, story: 0, hieu: 'vagabond' }], so_sao: 0, tong: 1, khong_chu_de: 0, sua: true }, chon_cd: 'CD-02', chon_the: '',
    kho: kho, bt: kho ? [] : [{ name: 'BD-26-12-0120', tieu_de: 'Caramel muối biển', trich: '', trang_thai: 'Nháp', luc: '2026-12-31 15:01', nguoi: 'Marketing', so_anh: 1, anh: anh(2), chu_de: 'CD-02', the: [], sao: 0, hieu: 'vagabond' }] } };
}
function bai(them) {
  var a = { ten: 'a1', url: anh(0), rong: 1080, cao: 1920, khung: '9:16', cat: false };
  return { message: { duyet: true, la_gd: false, gio_vang: ['07:30', '11:30', '19:30'], bai: Object.assign({ name: 'BD-26-12-0130', tieu_de: 'Mũ mây, chữ nằm sau bánh', ten_tay: 1, trang_thai: 'Nháp', kieu: 'Story', y_chinh: '', kenh_chon: ['fb', 'ig'],
    hen_luc: '2027-01-02 19:30', ban_luu: 2, anh: [a], ban: {}, kenh: [], duyet_luc: '', luu_luc: '16:01', sua: true, tu_dong: ['fb', 'ig'], hieu: 'vagabond', ten_hieu: 'The Vagabond', kenh_hieu: ['fb', 'ig', 'th', 'zl', 'gg'],
    chu_de: { ma: 'CD-02', ten: 'Story', bt: '📱', cta: [] }, goi_y_cd: [], the: [], sao: 0, chan_bai: [], kenh_trong: [], yeu_cau_ai: '', cho_gd: 0, lech: [], cho_kenh: { fb: [a], ig: [a] }, kiem: [{ muc: 'ok', chu: 'Đủ ảnh và chữ cho 2 kênh' }],
    mon: [MON[0]], khong_mon: 0, han: han('con', 'Dùng quanh năm', 'Dùng quanh năm'), dang_tay: 0, link_gan: '', dung_lai_duoc: 0, lan_truoc: { so: 1, ma: 'BD-26-12-0101', luc: '2026-12-29 19:30' } }, them || {}) } };
}
var LINK = 'https://thevagabondpatisserie.com/banh/mu-may';
var TAY = { sua: false, trang_thai: 'Chờ đăng tay', dang_tay: 1, tu_dong: [], link_gan: LINK, duyet_luc: '2026-12-31 16:05', kenh: [{ k: 'fb', tt: 'Đã đăng', luc: '2026-12-31 16:10', link: '' }, { k: 'ig', tt: 'Chờ đăng tay', luc: '', link: '' }] };
function du(b, kho) {
  return { 'vagabond.bai_dang.lich': lich(kho), 'vagabond.bai_dang.xem': b, 'vagabond.bai_dang.luu': b, 'vagabond.kho_story.ghi': b, 'vagabond.kho_story.dung_lai': b, 'vagabond.bai_dang.chu_de_ds': { message: lich().message.chu_de } };
}
async function moKho(t, dang) {
  await t.waitForTimeout(500);
  await t.click('.gt[data-nhom="MKT"]'); await t.waitForSelector('[data-go="BAIDANG"]'); await t.click('[data-go="BAIDANG"]');
  await t.click('[data-bdxem="bt"]'); await t.waitForSelector('.bd-bt');
  await t.click((t.viewportSize().width > 900 ? '.bd-cot' : '.bd-chipcd') + ' [data-bdcd="CD-02"]'); await t.waitForTimeout(400);
  if (dang !== false) { await t.click('[data-bdkho="1"]'); await t.waitForTimeout(400); }
}
async function moBai(t) { await moKho(t); await t.click('[data-bddunglai]'); await t.waitForSelector('[data-ksmon]'); await t.waitForTimeout(4600); }
async function toi(t, chon) { await t.evaluate(function (c) { document.querySelector(c).scrollIntoView({ block: 'center' }); }, chon); }
function m(ten, b, mo, kho) { return { ten: ten, cho: '.gwrap', du_lieu: du(b, kho === undefined ? KHO : kho), mo: async function (t) { await mo(t); await t.waitForTimeout(500); } }; }
module.exports = [
  m('1310-0-ban-thao', bai(), function (t) { return moKho(t, false); }, null),
  m('1310-1-kho', bai(), moKho),
  m('1310-2-soan', bai(), async function (t) { await moBai(t); await toi(t, '[data-kshan]'); }),
  m('1310-3-dang-tay', bai({ dang_tay: 1, link_gan: LINK, tu_dong: [] }), async function (t) { await moBai(t); await toi(t, '[data-kstay]'); }),
  m('1310-4-han', bai(), async function (t) { await moBai(t); await t.click('[data-kshan]'); }),
  m('1310-5-mon', bai({ mon: MON }), async function (t) { await moBai(t); await t.click('[data-ksmon]'); }),
  m('1310-6-cho-dang-tay', bai(TAY), async function (t) { await moBai(t); await toi(t, '[data-kschep]'); }),
  m('1310-7-da-dang', bai({ sua: false, trang_thai: 'Đã đăng', dung_lai_duoc: 1, lan_truoc: null, kenh: [{ k: 'ig', tt: 'Đã đăng', luc: '2026-12-29 19:30', link: 'https://vi-du.test/s' }] }), async function (t) { await moBai(t); await toi(t, '[data-ksmon]'); }),
  m('1310-8-kho-rong', bai(), moKho, [])
];
