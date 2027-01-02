/* v1367: khối Khách đang hỏi trong chat ở mục Ý tưởng, chụp bằng ĐÚNG app_bep.js với máy chủ giả. Dữ liệu bịa.
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_1364_khach_hoi.cjs --che-do bat --khung 390x844 --ra /tmp/anh1364
 */
'use strict';
var K = require('./kich_ban_954_ke_hoach.cjs').filter(function (k) { return k.ten === 'v954-9a-y-tuong'; })[0];
var Y = 'vagabond.y_tuong_marketing.danh_sach', d = JSON.parse(JSON.stringify(K.du_lieu[Y].message));
d.tuan = { ket_luan: 'Chưa đủ số để kết luận kênh nào hiệu quả hơn: cần ít nhất 5 bài có số ở mỗi kênh trong 30 ngày.',
  y: [{ k: 't1', ten: 'Bánh Mẫu Đầu Năm', anh: '', mo: 'Còn 12 phần, chưa có bài nào trong 30 ngày qua.', hen: '2027-01-05 19:30', kenh: ['fb', 'ig', 'th'], viet: '' }],
  hoi: [
    { k: 't2', loai: 'mon', ten: 'Tiramisu: trả lời điều khách còn phân vân', anh: '', mo: '18 khách hỏi, 3 khách đã mua.', cach: 'Nói rõ giá, cỡ, ngày nhận được bánh và một ảnh lát cắt.', hen: '2027-01-06 11:30', viet: '' },
    { k: 't3', loai: 'cau', ten: 'Chọn bánh sinh nhật: mấy người ăn thì lấy cỡ nào', mo: '64 trong 520 khách nhắn tuần qua hỏi bánh sinh nhật.', cach: 'Nhiều ảnh, mỗi ảnh một chiếc bánh kèm cỡ, số người ăn và giá.', hen: '2027-01-08 19:30', viet: '' },
    { k: 't4', loai: 'cau', ten: 'Xem bánh có sẵn hôm nay ở đâu', mo: '51 trong 520 khách nhắn tuần qua hỏi hôm nay còn bánh gì.', cach: 'Story quay tủ bánh buổi sáng, gắn link trang bánh có sẵn hôm nay.', hen: '', viet: '2027-01-04' }] };
var du = Object.assign({}, K.du_lieu); du[Y] = { message: d };
async function toi(t) { await K.mo(t); await t.evaluate(function () { document.querySelector('[data-kmkyv="t2"]').scrollIntoView({ block: 'center' }); }); await t.waitForTimeout(300); }
module.exports = [{ ten: 'v1367-1-khach-hoi', cho: '.gwrap', du_lieu: du, mo: toi }];
