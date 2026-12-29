/* v1219 Nhắn lại khách hỏi dở: mục trong Cài đặt trợ lý và câu soạn trong khung chat. Dữ liệu bịa, mục cài đặt lấy
 * thẳng từ nhac_khach_thuan.cho_man.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1215_nhac_khach.cjs --che-do bat --khung 390x844 --ra /tmp/anh1215 */
'use strict';
var K = require('./kich_ban_729_hop_thu.cjs'), cp = require('child_process'), path = require('path');
function lay(t) { return K.filter(function (m) { return m.ten === t; })[0]; }
var DS = lay('hop-thu'), HT = lay('hoi-thoai'), CD = lay('cai-dat');
function sao(x) { return JSON.parse(JSON.stringify(x)); }
var NL = JSON.parse(cp.execFileSync('python3', ['-B', '-c', "import json\nfrom vagabond.khung.kiem_thu.nen import gia_lap\ngia_lap()\nfrom vagabond import nhac_khach_thuan as N\nprint(json.dumps(N.cho_man(N.doc_cai(''))))"],
  { cwd: path.resolve(__dirname, '..', '..'), encoding: 'utf8' }).trim().split('\n').pop());
function du(bat) {
  var d = sao(CD.du_lieu), k = sao(NL), c = d['vagabond.hop_thu_khach.cai_dat'].message;
  k.bat = bat; c.goi_y_bat = bat;
  k.nhom.forEach(function (n, i) { n.bat = bat && i !== 6 ? 1 : 0; n.so = bat && i < 2 ? { gui: 12 - i * 5, lai: 8 - i * 4, don: 3 - i } : { gui: 0, lai: 0, don: 0 }; });
  c.nhan_lai = k; return d;
}
var CHAT = sao(HT.du_lieu), DM = sao(DS.du_lieu);
var cau = NL.nhom[0].tin[0].chu.replace(/\[anh\/chị\]/g, 'chị');
CHAT['vagabond.hop_thu_khach.mo'].message.du_thao = [{ name: 'D9', noi_dung: cau, dua_tren: '', nhom: '', nhom_chu: [], luc: '2026-11-20 09:28:30', nhac_lai: 'hoi_gia:1', ly_do_cho: NL.nhom[0].khi_nao.replace(/\.$/, '') + ', im từ 09:28 20/11' }];
DM['vagabond.hop_thu_khach.danh_sach'].message.ds.slice(4, 5).forEach(function (r) { r.cho_nhac = 1; r.co_du_thao = 1; });
async function moCd(t) { await CD.mo(t); await t.waitForSelector('[data-nlbat]'); await t.evaluate(function () { document.querySelector('[data-nlbat]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(400); }
module.exports = [
  { ten: 'nl-cai-dat', cho: '.gwrap', du_lieu: du(1), mo: moCd },
  { ten: 'nl-cai-dat-tat', cho: '.gwrap', du_lieu: du(0), mo: moCd },
  { ten: 'nl-sua-chu', cho: '.gwrap', du_lieu: Object.assign(du(1), { 'vagabond.tin_tu_dong.xem_thu': { message: { chu: cau, loi: [] } } }), mo: async function (t) { await moCd(t); await t.click('[data-nlsua]'); await t.waitForSelector('[data-tdchu]'); await t.waitForTimeout(700); } },
  { ten: 'nl-chat', cho: '.gwrap', du_lieu: CHAT, mo: HT.mo },
  { ten: 'nl-danh-sach', cho: '.gwrap', du_lieu: DM, mo: DS.mo }
];
