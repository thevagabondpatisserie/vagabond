/* v978: màn Chấm công có thẻ mục đồng ý đang tắt, màn mở lại lựa chọn, đơn chờ duyệt ghi rõ lý do. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_978_cham_cong_ly_do.cjs --che-do bat --khung 390x844 --ra /tmp/anh978
 */
'use strict';
var ns = require('./kich_ban_nhan_su.cjs');
function lay(t) { return JSON.parse(JSON.stringify(ns.filter(function (m) { return m.ten === t; })[0].du_lieu)); }
function moCua(t) { return ns.filter(function (m) { return m.ten === t; })[0].mo; }
var cc = lay('cham-cong'), dy = lay('duyet-ns');
Object.assign(cc['vagabond.cham_cong.cua_toi'].message, { dong_y: { anh: 1, vi_tri: 0, thiet_bi: 0 }, dong_y_tat: ['vi_tri', 'thiet_bi'], chan: '', dk: [
  { k: 'wifi', ok: 0, chu: 'Wifi công ty', cach: 'Bạn chưa đồng ý ghi địa chỉ mạng: lượt chấm chờ quản lý xác nhận.' },
  { k: 'vi_tri', ok: 0, chu: 'Đúng vị trí', cach: '' }, { k: 'thiet_bi', ok: 0, chu: 'Thiết bị đúng', cach: '' }] });
var LD = ['Ra ca lúc 22:33: không đúng Wifi công ty, điện thoại không lấy được định vị', 'Ra ca lúc 15:10: không đúng Wifi công ty, đứng cách Điểm Mẫu khoảng 2,3 km'];
var ds = dy['vagabond.yeu_cau_ns.ds_duyet'].message.dong;
ds.slice(0, 2).forEach(function (x, i) { Object.assign(x, { loai: 'xac_nhan', nhom: 'cham_cong', ten_loai: 'Xác nhận lượt chấm', ly_do: LD[i], tom_tat: '', phu: '', canh_bao: '', co_anh: 1, luot_cham: 'LC' + i, tt: 'Chờ duyệt', mau: 'y' }); });
Object.assign(ds[0], { bang_chung: [{ chu: 'Wifi lạ', mau: 'y' }, { chu: 'Không định vị', mau: 'x' }, { chu: 'Đúng điện thoại', mau: 'g' }, { chu: 'Có ảnh', mau: 'g' }],
  goi_y: '3 đồng nghiệp đứng đúng Điểm Mẫu cũng dùng mạng này. Nhiều khả năng Wifi tiệm vừa đổi: Kế toán bấm Thêm mạng này ở Cài đặt chấm công thì hệ thống tự duyệt các đơn đủ bằng chứng.' });
Object.assign(ds[1], { bang_chung: [{ chu: 'Wifi lạ', mau: 'y' }, { chu: 'Cách 2,3 km', mau: 'r' }, { chu: 'Máy dùng chung', mau: 'r' }, { chu: 'Có ảnh', mau: 'g' }],
  canh_bao: 'Điện thoại này trong 30 ngày qua còn chấm công cho người khác. Hỏi lại trước khi duyệt.' });
var dd = JSON.parse(JSON.stringify(dy)), d0 = dd['vagabond.yeu_cau_ns.ds_duyet'].message.dong[0];
Object.assign(d0, { tt: 'Đã duyệt', mau: 'g', duyet: 0, bang_chung: [], goi_y: '', tu_duyet: 'Hệ thống tự duyệt: đúng Wifi Điểm Mẫu, đúng điện thoại đã đăng ký, có ảnh.' });
async function cuon(t) { await t.evaluate(function () { var e = document.querySelector('[data-ccdythe]'); if (e) e.scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }
var wf = JSON.parse(JSON.stringify(cc));
Object.assign(wf['vagabond.cham_cong.cua_toi'].message, { kiem: 'wifi', dong_y: { anh: 1, vi_tri: 1, thiet_bi: 1 }, dong_y_tat: [], chan: '', viec: null, dk: [
  { k: 'wifi', ok: 0, chu: 'Wifi công ty', cach: 'Chưa vào Wifi công ty. Nối Wifi rồi hãy bấm: bấm lúc này thì lượt chấm chờ quản lý duyệt.' }, { k: 'thiet_bi', ok: 1, chu: 'Thiết bị đúng', cach: '' }] });
module.exports = [
  { ten: 'v978-wifi', cho: '.gwrap', du_lieu: wf, mo: async function (t) { await moCua('cham-cong')(t); await t.waitForTimeout(600); } },
  { ten: 'v978-hoi-wifi', cho: '.gwrap', du_lieu: wf, mo: async function (t) { await moCua('cham-cong')(t); await t.waitForTimeout(600); await t.click('[data-cccham]'); await t.waitForTimeout(400); } },
  { ten: 'v978-the', cho: '.gwrap', du_lieu: cc, mo: async function (t) { await moCua('cham-cong')(t); await t.waitForTimeout(600); await cuon(t); } },
  { ten: 'v978-lua-chon', cho: '.gwrap', du_lieu: cc, mo: async function (t) { await moCua('cham-cong')(t); await t.waitForTimeout(600); await t.click('[data-ccdysua]'); await t.waitForTimeout(400); } },
  { ten: 'v978-duyet', cho: '.gwrap', du_lieu: dy, mo: async function (t) { await moCua('duyet-ns')(t); await t.waitForTimeout(400); await t.evaluate(function () { var e = document.querySelector('[data-dybc]'); if (e) e.parentNode.scrollIntoView(); }); await t.waitForTimeout(300); } },
  { ten: 'v978-da-duyet', cho: '.gwrap', du_lieu: dd, mo: async function (t) { await moCua('duyet-ns')(t); await t.waitForTimeout(400); await t.click('[data-dytt="da_duyet"]'); await t.waitForTimeout(400); await t.evaluate(function () { var e = document.querySelector('[data-dyxuat]'); if (e) e.scrollIntoView(); }); await t.waitForTimeout(300); } }
];
