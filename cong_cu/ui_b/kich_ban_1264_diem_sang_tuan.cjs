/* Điểm sáng trong tuần trên màn Hôm nay của giám đốc: ba bìa, cả báo cáo, tuần đều nhau, tuần gần như trống. Số bịa.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1264_diem_sang_tuan.cjs --che-do bat --khung 390x844 --ra /tmp/anh1264
 */
'use strict';
var GOC = require('./kich_ban_822_hom_nay_gd.cjs')[1].du_lieu['vagabond.hom_nay_gd.tong_hop'];
var THU = ['T6', 'T7', 'CN', 'T2', 'T3', 'T4', 'T5'];
function tuan(kieu, so, them) {
  var dinh = so.indexOf(Math.max.apply(0, so)), d = { kieu: kieu, tuan: 21, dinh: dinh, khoang: 'Từ thứ Sáu 06/02 tới thứ Năm 12/02', dt: '412', so_voi: 'Tăng 12% so với tuần trước',
    ngay: so.map(function (t, i) { return { thu: THU[i], ngay: ('0' + (6 + i)).slice(-2) + '/02', t: t }; }),
    banh: [{ ma: 'A', ten: 'Mẫu Bûche Rừng Xanh', sl: 41, cu: 12, hinh: 'khuc' }, { ma: 'B', ten: 'Bánh Mẫu Dâu', sl: 1200, cu: 64, hinh: '' }, { ma: 'C', ten: 'Bánh Mẫu Tên Rất Dài Đào Ruby Mùa Hè size 18cm', sl: 77, cu: 0, hinh: '' }],
    khen: 'Bánh rất ngon, nhân viên dễ thương', sao: 6, sao_cu: 2, gg: 7, gg_het: 1, khach: 512, khach_cu: 430, quen10: 4,
    giao: 320, giao_cu: 251, giao_dinh: 74, giao_ngay: '08/02', tin: 640, tin_cu: 512,
    viec: [{ bo_phan: 'Phục vụ', xong: 40, tong: 40 }, { bo_phan: 'Pha chế', xong: 51, tong: 53 }],
    nhin: ['Bán nhiều nhất là chủ nhật 08/02, chiếm 24% cả tuần.', 'Tuần trước có 2 đơn rất lớn, cộng 120 triệu. Không tính các đơn đó thì tuần này tăng 41%.'] };
  Object.keys(them || {}).forEach(function (k) { d[k] = them[k]; });
  return d;
}
function kq(d, luc) { var k = JSON.parse(JSON.stringify(GOC)); k.message.luc = luc || '2099-02-13 07:10:00'; k.message.diem_sang = d; return { 'vagabond.hom_nay_gd.tong_hop': k }; }
function mo(cao, het) {
  return async function (t) {
    await t.setViewportSize({ width: 390, height: cao });
    await t.goto('http://vgb.thu/hom-nay-giam-doc');
    await t.waitForSelector('.bct');
    if (het) await t.click('[data-dstmo]');
    await t.evaluate(function () { return document.fonts.load('30px "Vagabond Sans"').then(function () { return document.fonts.ready; }); });
    await t.waitForTimeout(900);
  };
}
var THUONG = [52, 71, 98, 41, 47, 49, 54], DEU = [60, 60, 60, 61, 60, 60, 60], CUOI = [20, 22, 19, 0, 30, 88, 90];
var IT = { banh: [], khen: '', sao: 1, sao_cu: 0, gg: 2, gg_het: 0, khach: 9, khach_cu: 0, quen10: 0, giao: 0, tin: 12, tin_cu: 0, viec: [], so_voi: '', nhin: ['Bán nhiều nhất là thứ Sáu 06/02, chiếm 100% cả tuần.'] };
module.exports = [
  { ten: 'pho', cho: '.gwrap', mo: mo(844), du_lieu: kq(tuan('pho', THUONG)) },
  { ten: 'vutru', cho: '.gwrap', mo: mo(844), du_lieu: kq(tuan('vutru', THUONG)) },
  { ten: 'tau', cho: '.gwrap', mo: mo(844), du_lieu: kq(tuan('tau', THUONG)) },
  { ten: 'pho-cuoi', cho: '.gwrap', mo: mo(844), du_lieu: kq(tuan('pho', CUOI)) },
  { ten: 'vutru-deu', cho: '.gwrap', mo: mo(844), du_lieu: kq(tuan('vutru', DEU)) },
  { ten: 'vutru-cuoi', cho: '.gwrap', mo: mo(844), du_lieu: kq(tuan('vutru', CUOI)) },
  { ten: 'tau-cuoi', cho: '.gwrap', mo: mo(844), du_lieu: kq(tuan('tau', CUOI)) },
  { ten: 'ca-tuan', cho: '.gwrap', mo: mo(2900, 1), du_lieu: kq(tuan('pho', THUONG)) },
  { ten: 'it', cho: '.gwrap', mo: mo(1900, 1), du_lieu: kq(tuan('tau', [9, 0, 0, 0, 0, 0, 0], IT)) },
  { ten: 'ngay-khac', cho: '.gwrap', mo: mo(1700), du_lieu: kq(tuan('vutru', THUONG), '2099-02-10 07:10:00') }
];
