'use strict';
/* v957: tiêu đề riêng và chủ đề đoán sẵn ở màn Bài đăng (anh Việt 22/12/2026). Chụp bằng ĐÚNG
 * app_bep.js, máy chủ giả, bài viết bịa. Gợi ý trong ảnh là kết quả thật của goi_y_bai.doan_chu_de.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_957_goi_y_bai.cjs --che-do bat --khung 390x844 --ra /tmp/anh957
 */
var cp = require('child_process'), path = require('path');
var NOI = 'Mùa Giáng sinh năm nay, tiệm bày một bàn tiệc nhỏ với cành thông và cam sấy. Không gian ấm cúng để thực khách nếm năm món bánh theo mùa.\n\n' +
  'Bếp làm bánh khúc cây hạt dẻ, vỏ quế và trái cây ngâm, gửi lời chúc năm mới tới mọi người.';
var CD = JSON.parse(cp.execFileSync('python3', ['-c', [
  'import json,sys', 'from vagabond.khung.kiem_thu.nen import gia_lap', 'gia_lap()', 'from vagabond import bai_dang as x, goi_y_bai as g',
  'cds=[{"ma":"CD-%02d"%i,"ten":t,"bt":b,"hieu":"sonneto" if "Sonneto" in t else "vagabond"} for i,(b,t) in enumerate(x.CHU_DE_GIEO,1)]',
  'print(json.dumps({"ds":cds,"goi":g.doan_chu_de(sys.argv[1],cds)}))'].join('\n'), NOI], { cwd: path.resolve(__dirname, '..', '..') }).toString());
function bai(them) {
  return { message: { duyet: true, la_gd: false, gio_vang: ['07:30', '11:30', '19:30'], bai: Object.assign({ name: 'BD-26-12-0099', tieu_de: 'Mùa Giáng sinh năm nay, tiệm bày một bàn tiệc nhỏ với cành thông và cam sấy', ten_tay: 0,
    trang_thai: 'Nháp', kieu: 'Bài đăng', y_chinh: NOI, kenh_chon: ['fb', 'ig'], hen_luc: '', ban_luu: 4, anh: [], ban: { fb: { chu: '' }, ig: { chu: '' } }, kenh: [], duyet_luc: '',
    luu_luc: '16:01', sua: true, tu_dong: [], hieu: 'vagabond', ten_hieu: 'The Vagabond', kenh_hieu: ['fb', 'ig', 'th', 'zl', 'gg'], chu_de: null, goi_y_cd: CD.goi, the: [], sao: 0,
    chan_bai: [], kenh_trong: ['fb', 'ig'], yeu_cau_ai: '', cho_gd: 0, kiem: [], lech: [], cho_kenh: { fb: [], ig: [] } }, them || {}) } };
}
var LICH = { message: { xem: 'bt', moc: '2026-12-22', hom_nay: '2026-12-22', gio_nay: '16:00', loc_kenh: [], duyet: true, gio_vang: [], ky_chu: '',
  viec: { cho_duyet: 0, dang_tay: 0, chua_gio: 1, dem: { '': 1 } }, chu_de: { ds: [], so_sao: 0, tong: 1, khong_chu_de: 1, sua: true }, chon_cd: '',
  bt: [{ name: 'BD-26-12-0099', tieu_de: 'Bàn tiệc Giáng sinh ở tiệm', trich: NOI, trang_thai: 'Nháp', luc: '2026-12-22 16:01', nguoi: 'Marketing', so_anh: 0, anh: '', chu_de: '', the: [], sao: 0, hieu: 'vagabond' }] } };
function du(b) {
  return { 'vagabond.bai_dang.lich': LICH, 'vagabond.bai_dang.xem': b, 'vagabond.bai_dang.luu': b,
    'vagabond.bai_dang.chu_de_ds': { message: { ds: CD.ds.map(function (x) { return Object.assign({ cta: ['a', 'b', 'c', 'd'], so: 0 }, x); }), sua: true } },
    'vagabond.bai_dang.goi_y_ai': { message: { y_chinh: NOI, tieu_de: ['Bàn tiệc Giáng sinh ở tiệm', 'Năm món bánh cho một mùa lễ', 'Khúc cây hạt dẻ và lời chúc năm mới'], chu_de: [Object.assign({ vi: 'AI đọc bài và chọn' }, CD.ds[7])] } } };
}
var DIEN = { tieu_de: 'Bàn tiệc Giáng sinh ở tiệm', ten_tay: 1, chu_de: { ma: 'CD-08', ten: 'Seasonal Item', bt: '🍂', cta: [] }, the: ['giangsinh', 'khuccay'], hen_luc: '2026-12-23 07:30',
  goi_y_cd: [], chan_bai: ['🛒 Đặt bánh online ở trang tiệm'], ban_luu: 5 };
function duDien() {
  var d = du(bai()), b5 = bai(DIEN);
  d['vagabond.bai_dang.dien_giup'] = { message: Object.assign({}, b5.message, { da_dien: [['Tiêu đề', DIEN.tieu_de], ['Chủ đề', 'Seasonal Item'], ['Thẻ', '#giangsinh #khuccay'], ['Lúc đăng', '07:30 ngày 23/12'], ['Chân bài', DIEN.chan_bai[0]]],
    goi_y: { y_chinh: NOI, tieu_de: ['Năm món bánh cho một mùa lễ', 'Khúc cây hạt dẻ và lời chúc năm mới'] } }) };
  d['vagabond.bai_dang.soan_ai'] = bai(Object.assign({}, DIEN, { ban_luu: 6, kenh_trong: [], ban: { fb: { chu: 'Bàn tiệc nhỏ của tiệm đã lên đèn.' }, ig: { chu: 'Mùa lễ ở tiệm.' } } }));
  return d;
}
/* Lượt soạn chữ chưa xong: kênh vẫn trống, nút điền tiếp nằm dưới bảng. */
function duDienDo() {
  var d = duDien();
  d['vagabond.bai_dang.soan_ai'] = { message: Object.assign({ xung_dot: 1 }, bai(DIEN).message) };
  return d;
}
/* v978: AI trả lời sai dạng cả hai lượt, chỉ điền được chủ đề đoán theo chữ. */
function duAiHong() {
  var d = duDien(), it = { chu_de: DIEN.chu_de, goi_y_cd: [], hen_luc: DIEN.hen_luc, ban_luu: 5, kenh_trong: [] };
  d['vagabond.bai_dang.dien_giup'] = { message: Object.assign({}, bai(it).message, { ai_hong: 1, da_dien: [['Chủ đề', 'Seasonal Item'], ['Lúc đăng', '07:30 ngày 23/12']], goi_y: { y_chinh: NOI, tieu_de: [] } }) };
  return d;
}
async function moBai(t) {
  await t.click('.gt[data-nhom="KHG"]'); await t.waitForSelector('[data-go="BAIDANG"]'); await t.click('[data-go="BAIDANG"]');
  await t.click('[data-bdxem="bt"]'); await t.waitForSelector('[data-bdbai]'); await t.click('[data-bdbai]'); await t.waitForSelector('[data-bdman]', { state: 'attached' }); await t.waitForTimeout(400);
}
async function cuon(t) { await t.evaluate(function () { var e = document.getElementById('bdTen') || document.querySelector('.bd-trai'); e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }
function m(ten, b, fn) { return { ten: ten, cho: '.gwrap', du_lieu: du(b), mo: async function (t) { await t.waitForTimeout(600); await moBai(t); await cuon(t); if (fn) await fn(t); await t.waitForTimeout(500); } }; }
module.exports = [
  m('957-1-goi-y', bai()),
  m('957-2-tieu-de-ai', bai(), async function (t) { await t.click('[data-bdgoiten]'); await t.waitForSelector('[data-bdchonten]'); await cuon(t); }),
  m('957-3-hop-chu-de', bai(), async function (t) { await t.click('[data-bdchude]'); await t.waitForSelector('[data-bdchoncd]'); }),
  m('957-4-da-dat', bai({ tieu_de: 'Bàn tiệc Giáng sinh ở tiệm', ten_tay: 1, chu_de: { ma: 'CD-08', ten: 'Seasonal Item', bt: '🍂', cta: [] } })),
  m('957-5-story', bai({ kieu: 'Story', y_chinh: '', tieu_de: '', kenh_chon: ['fb'], goi_y_cd: [Object.assign({ vi: 'Kiểu bài là Story' }, CD.ds[1])] })),
  m('957-6-da-dang', bai({ sua: false, trang_thai: 'Đã đăng', tieu_de: 'Bàn tiệc Giáng sinh ở tiệm', ten_tay: 1, goi_y_cd: [] })),
  m('957-7-nut-dien', bai(), async function (t) { await t.evaluate(function () { document.querySelector('[data-bddien]').scrollIntoView({ block: 'center' }); }); }),
  Object.assign(m('957-8-da-dien', bai(), async function (t) { await t.click('[data-bddien]'); await t.waitForSelector('[data-bdandien]'); await t.evaluate(function () { document.querySelector('[data-bdandien]').scrollIntoView({ block: 'center' }); }); }), { du_lieu: duDien() }),
  Object.assign(m('957-9-dien-do', bai(), async function (t) { await t.click('[data-bddien]'); await t.waitForSelector('[data-bdandien]'); await t.evaluate(function () { document.querySelector('[data-bdandien]').scrollIntoView({ block: 'center' }); }); }), { du_lieu: duDienDo() }),
  Object.assign(m('978-1-ai-hong', bai(), async function (t) { await t.click('[data-bddien]'); await t.waitForSelector('[data-bdandien]'); await t.evaluate(function () { document.querySelector('[data-bdandien]').scrollIntoView({ block: 'center' }); }); }), { du_lieu: duAiHong() })
];
