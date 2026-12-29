/* Màn Đơn hàng (v745 Quản lý đơn hàng đặt trước, v1097 gộp Vận đơn): chụp màn bằng ĐÚNG app_bep.js với máy chủ giả.
 * Dữ liệu bịa (tên, số điện thoại, món, tiền), không lấy từ site thật. Giờ máy chụp cố định
 * 20/11/2026 09:30, nên ngày nhận dưới đây quanh mốc đó.
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_745_so_don.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh745
 *
 * VGB_ANH_MON=<tệp JSON mảng data URI>: ảnh món để chụp cho dễ nhìn, không có thì ô ảnh để biểu tượng bánh.
 */
'use strict';
var ANH = process.env.VGB_ANH_MON ? JSON.parse(require('fs').readFileSync(process.env.VGB_ANH_MON, 'utf8')) : [];
var NHAN_TT = { cho_tt: 'Chờ thanh toán', cho_giao: 'Chờ giao', can_xu: 'Cần xử lý', da_giao: 'Đã giao', da_huy: 'Đã huỷ' };
var NHOM = { xu: 'Cần xử lý', tra: 'Chờ trả tiền', gan: 'Cần phân công', lay: 'Khách tự lấy', dang: 'Đang giao', xong: 'Đã giao', huy: 'Đã huỷ' };
var NHAN_NGUON = { chat: 'Chat', web: 'Web', quay: 'Web tại quầy', dat_truoc: 'Thiết kế riêng', si: 'Sỉ', pancake: 'Pancake' };
var MAN = { chat: 'HTK', web: 'VD', pancake: 'VD', quay: 'DGQ', dat_truoc: 'DDT', si: 'BSI' };
function dong(nguon, ma, ngay, gio, khach, mon, diem, tt, them) {
  return Object.assign({ khoa: nguon + ':' + ma, nguon: nguon, nhan_nguon: NHAN_NGUON[nguon], ma: ma, ngay: ngay, gio: gio, khach: khach,
    sdt: '0900000' + String(100 + ma.length * 7).slice(-3), mon: mon, diem: diem, tu_lay: 0, dia_chi: '', tt: tt, nhan_tt: NHAN_TT[tt],
    nhom: { cho_tt: 'tra', cho_giao: 'gan', can_xu: 'xu', da_giao: 'xong', da_huy: 'huy' }[tt], anh: ANH.length ? ANH[ma.length % ANH.length] : '', mo: ma, man: MAN[nguon], pancake_id: '', tien: null, ghi_chu: '', thu: 0, loi_chuc: '', sales: '', tre: 0 }, them || {});
}
var M_PAN = { ma: 'M-PAN', ten: 'Classic Panettone 680gr', sl: 2 };
var M_KC = { ma: 'M-KC', ten: 'Bánh khúc cây hạt dẻ', sl: 1 };
var M_CRO = { ma: 'M-CRO', ten: 'Croissant bơ', sl: 12 };
var M_TART = { ma: 'M-TART', ten: 'Tart chanh dây', sl: 1 };
/* Khối vận đơn: chỉ ô có giá trị, như máy chủ trả. */
function vd(so, tt, them) { return Object.assign({ name: 'VD-2026-' + so, trang_thai: tt, kenh: 'Shipper nội bộ' }, them || {}); }
var GIAO = 'giao.thu@example.com';
var ROWS = [
  dong('chat', 'VGB-1009', '2026-11-19', '15h - 17h', 'Anh Hoàng Nam', [M_TART], 'TCV', 'cho_giao', { tre: 1, quen: 'hom_qua', thu: 320000, vdo: vd('00009', 'Chờ giao', { dia_chi: '9 Đường Mẫu' }), dia_chi: '9 Đường Mẫu' }),
  dong('web', 'VGB-1042', '2026-11-20', '9h - 11h', 'Ngọc Lan', [M_KC], 'TCV', 'can_xu', { ma_nguon: [{ nhan: 'Mã web', ma: 'DW-2611-00042' }], anh: ANH[0] || '', nhan_tt: 'Không giao được', dia_chi: '18 Đường Mẫu, Phường Tân Định', nguoi_giao: 'Nhân viên Thử', vdo: vd('00042', 'Không giao được', { shipper: GIAO, dia_chi: '18 Đường Mẫu, Phường Tân Định', ly_do_loi: 'Khách không nghe máy' }) }),
  dong('chat', 'VGB-1047', '2026-11-20', '11h - 13h', 'Thu Hà', [M_PAN], 'SALES', 'cho_giao', { anh: ANH[1] || '', dia_chi: '5 Đường Minh Hoạ, Phường Thảo Điền', tien: 1577000, thu: 1577000, loi_chuc: 'Merry Christmas cô Lan', sales: 'Sales ca sáng', vdo: vd('00047', 'Chờ giao', { dia_chi: '5 Đường Minh Hoạ, Phường Thảo Điền', tien_thu_ho: 1577000, goi_truoc: 1, chup_truoc: 1 }) }),
  dong('pancake', '102418', '2026-11-20', '13h - 15h', 'Quốc Bảo', [M_TART, { ma: 'M-THIEP', ten: 'Thiệp chúc mừng', sl: 1 }], '', 'cho_giao', { anh: ANH[2] || '', dia_chi: '42 Đường Ví Dụ, Phường Bến Thành', vdo: vd('00118', 'Chờ giao', { kenh: 'Ahamove', dia_chi: '42 Đường Ví Dụ, Phường Bến Thành', tre_khung_gio: 1 }) }),
  dong('web', 'VGB-1051', '2026-11-20', '13h - 15h', 'Emily Carter', [M_KC], 'TCV', 'cho_giao', { ma_nguon: [{ nhan: 'Mã web', ma: 'DW-2611-00051' }], anh: ANH[3] || '', nhom: 'dang', dia_chi: '7 Đường Thử, Phường An Khánh', nguoi_giao: 'Nhân viên Thử', vdo: vd('00051', 'Đang giao', { shipper: GIAO, dia_chi: '7 Đường Thử, Phường An Khánh' }) }),
  dong('chat', 'VGB-1053', '2026-11-20', '15h - 17h', 'Hoàng Nam', [M_PAN], 'TCV', 'cho_giao', { anh: ANH[5] || '', nhom: 'lay', tu_lay: 1, thu: 650000, tien: 650000, vdo: vd('00053', 'Chờ khách lấy', { kenh: 'Khách tự lấy', diem_pickup: 'TCV', tien_thu_ho: 650000 }) }),
  dong('chat', 'VGB-1056', '2026-11-20', '17h - 19h', 'Mai Phương', [M_KC], 'SALES', 'cho_tt', { anh: ANH[6] || '', don_erp: 'VGB-1056', dia_chi: '88 Đường Mẫu, Phường Xuân Hoà', tien: 697000, vdo: vd('00056', 'Chờ giao', { dia_chi: '88 Đường Mẫu, Phường Xuân Hoà' }) }),
  dong('quay', 'WEBORDER-0031', '2026-11-20', '10:15', 'Khách tại quầy', [M_CRO], 'NVHTN', 'da_giao', { anh: ANH[4] || '', tu_lay: 1 }),
  dong('dat_truoc', 'TKR-0007', '2026-11-21', '09:00', 'Chị Ngọc Lan', [{ ma: 'M-TKR', ten: 'Bánh sinh nhật thiết kế riêng', sl: 1 }], 'SALES', 'cho_giao', { nhom: 'lay', tu_lay: 1 }),
  dong('si', 'SI-0042', '2026-11-21', '07h - 09h', 'Quán cà phê Mẫu', [M_CRO, { ma: 'M-PAIN', ten: 'Pain au chocolat', sl: 20 }], '', 'cho_giao'),
  dong('chat', 'VGB-1061', '2026-11-24', '11h - 13h', 'Ms. Emily Carter', [M_PAN, M_KC], 'TCV', 'cho_tt', { tien: 2337000 }),
  dong('web', 'DW2611240003', '2026-11-24', '13h - 15h', 'Anh Đức Minh', [M_KC], 'SALES', 'da_huy')
];
var DANH_SACH = { message: {
  rows: ROWS, tu: '2026-11-13', den: '2027-01-19', hom_nay: '2026-11-20',
  cac_diem: [{ ma: 'SALES', ten: 'D1' }, { ma: 'TCV', ten: '9TCV' }, { ma: 'NVHTN', ten: 'NVHTN' }],
  diem_cua_toi: '',
  nguon: Object.keys(NHAN_NGUON).map(function (k) { return { k: k, ten: NHAN_NGUON[k] }; }),
  nhom: Object.keys(NHOM).map(function (k) { return { k: k, ten: NHOM[k] }; }), len_don: 1,
  an: [], diem_giao_web: '', sua_cai_dat: 1 } };
var DU_LIEU = { 'vagabond.so_don.danh_sach': DANH_SACH,
  'vagabond.tim_ma_don.tim': { message: { ds: [{ ma: 'DW-2610-00017', nguon: 'Web', ngay: '2026-10-12', khach: 'Khách Mẫu', ghi_chu: '', khoa: 'x', man: '', mo: '' }] } }, 'vagabond.so_don.luu_diem_giao_web': { message: { ok: 1 } },
  'vagabond.van_don.ds_shipper': { message: [{ user: GIAO, ten: 'Nhân viên Thử' }, { user: 'giao2.thu@example.com', ten: 'Nhân viên Mẫu' }] },
  'vagabond.van_don.ds_diem_pickup': { message: [{ ma: 'TCV', ngan: '9TCV', nhan: 'Pickup tại 9TCV', dia_chi: '9 Đường Mẫu' }] } };

/* v1216: ghi chú của từng đơn tách bằng ĐÚNG phép của máy chủ (ghi_chu_don.ghep), để ảnh không khác màn thật. */
var EPI = 'Bánh Ổ Epi, size 12cm', CANDLE = 'Bánh Ổ Candle, size 16cm', ROSE = 'Bánh Ổ Rose, size 16cm';
function m(ma, ten, sl, kem) { return Object.assign({ ma: ma, ten: ten, sl: sl, anh: ANH[ma.charCodeAt(ma.length - 1) % (ANH.length || 1)] || '' }, kem ? { kem: 1 } : {}); }
var THE = [
  dong('web', 'VGB2611E0104', '2026-11-20', '9h - 11h', 'Khách Mẫu A', [m('B-1', EPI, 1)], 'TCV', 'cho_giao', { ma_nguon: [{ nhan: 'Mã web', ma: 'DW-2611-00104' }], dat: '2026-11-19 21:10', dia_chi: '18 Đường Mẫu, Phường Tân Định', ghi: 'BÁNH TẶNG - KHÔNG KÈM HOÁ ĐƠN\n1. Epi Ø12cm | lời chúc: Chúc mừng sinh nhật Bé Na 5 tuổi', vdo: vd('00104', 'Chờ giao', { dia_chi: '18 Đường Mẫu, Phường Tân Định', goi_truoc: 1 }) }),
  dong('web', 'VGB2611E0105', '2026-11-20', '11h - 13h', 'Khách Mẫu B', [m('B-2', CANDLE, 1), m('B-3', ROSE, 2), m('X-1', 'Chọn bánh màu hồng', 1, 1), m('N-1', 'Nến số 5', 1, 1), m('D-1', 'Dĩa giấy', 10, 1)], 'SALES', 'cho_giao', { dat: '2026-11-20 08:05', dia_chi: '5 Đường Minh Hoạ, Phường Thảo Điền', tien: 1577000, thu: 1577000,
    ghi: 'DỊ ỨNG: hạt điều\n1. Candle Ø16cm | màu bánh: Hồng | lời chúc: Happy Birthday Mom | thiệp nhỏ: Con chúc mẹ luôn vui, khoẻ và trẻ mãi. Cả nhà thương mẹ nhiều. | kèm: Nến số 5\n2. Rose Ø16cm | lời chúc: Mừng thọ bà ngoại', vdo: vd('00105', 'Chờ giao', { dia_chi: '5 Đường Minh Hoạ, Phường Thảo Điền', tien_thu_ho: 1577000, chup_truoc: 1 }) }),
  dong('chat', 'VGB2611E0106', '2026-11-20', '15h - 17h', 'Khách Mẫu C', [m('B-1', EPI, 3)], 'TCV', 'cho_giao', { nhom: 'lay', tu_lay: 1, dat: '2026-11-18 15:00', ghi: 'Chúc mừng khai trương\nXuất hoá đơn Công ty Giả, MST 0100000000, ke.toan@vi-du.test', ghi_chu: 'Khách lấy sớm 10 phút', vdo: vd('00106', 'Chờ khách lấy', { kenh: 'Khách tự lấy', diem_pickup: 'TCV' }) })
];
THE.forEach(function (r) {
  var ra = JSON.parse(require('child_process').execFileSync('python3', ['-B', '-c', 'import sys,json\nfrom vagabond import ghi_chu_don as g\nd=json.load(sys.stdin)\nd["gc"]=g.ghep(d["mon"],d["ghi"],d["ghi_chu"])\nprint(json.dumps(d))'],
    { input: JSON.stringify(r), cwd: require('path').resolve(__dirname, '..', '..') }));
  r.mon = ra.mon; r.gc = ra.gc; r.anh = r.mon[0].anh; r.loi_chuc = r.ghi;
});
var DU_LIEU_THE = Object.assign({}, DU_LIEU, { 'vagabond.so_don.danh_sach': { message: Object.assign({}, DANH_SACH.message, { rows: THE }) } });

async function moSoDon(t) {
  await t.fill('.vgbtim', 'đơn hàng');
  await t.waitForSelector('#vgbKQ [data-go="QLDT"]');
  await t.click('#vgbKQ [data-go="QLDT"]');
  await t.waitForSelector('[data-sddso]', { timeout: 10000 });
  await t.waitForTimeout(500);
}
/* Bấm phần tên khách của thẻ: giữa thẻ có thể trúng nút việc kế tiếp. */
async function bamDon(t, ma) { await t.click('[data-sddthe$="' + ma + '"]', { position: { x: 30, y: 20 } }); await t.waitForTimeout(500); }
function canh(ten, lam) { return { ten: ten, cho: '.gwrap', du_lieu: DU_LIEU, mo: async function (t) { await moSoDon(t); if (lam) await lam(t); await t.waitForTimeout(300); } }; }

module.exports = [
  { ten: 'so-don-the', cho: '.gwrap', du_lieu: DU_LIEU_THE, mo: async function (t) { await moSoDon(t); await t.evaluate(function () { document.querySelector('[data-sddthe]').scrollIntoView(); }); await t.waitForTimeout(300); } },
  { ten: 'so-don-the-2', cho: '.gwrap', du_lieu: DU_LIEU_THE, mo: async function (t) { await moSoDon(t); await t.evaluate(function () { document.querySelectorAll('[data-sddthe]')[1].scrollIntoView(); }); await t.waitForTimeout(300); } },
  { ten: 'so-don-the-xem', cho: '.gwrap', du_lieu: DU_LIEU_THE, mo: async function (t) { await moSoDon(t); await bamDon(t, 'VGB2611E0105'); await t.waitForTimeout(400); } },
  canh('so-don', async function (t) {
    /* Nút việc không được đè lên tiền thu, người giao (v1134: ở 390 px nút Phân công giao hàng che số tiền). */
    var de = await t.evaluate(function () { return [].slice.call(document.querySelectorAll('[data-sddthe] [data-sddviec]')).filter(function (n) {
      var a = n.getBoundingClientRect();
      return [].slice.call(n.parentNode.querySelectorAll('b')).some(function (b) { var c = b.getBoundingClientRect(); return c.width && c.right > a.left + 1 && c.left < a.right - 1 && c.bottom > a.top + 1 && c.top < a.bottom - 1; });
    }).length; });
    if (de) throw new Error(de + ' nút đè lên chữ bên cạnh');
    var tran = await t.evaluate(function () { return [].slice.call(document.querySelectorAll('[data-sddmanguon]')).filter(function (n) {
      return n.scrollWidth > n.clientWidth + 1 || n.getBoundingClientRect().right > n.closest('[data-sddthe]').getBoundingClientRect().right - 8; }).length; });
    if (tran) throw new Error(tran + ' chip mã tràn khỏi thẻ'); }),
  canh('so-don-tim-ma', async function (t) { await t.fill('#sddDsTim', 'DW-2610-00017'); await t.waitForSelector('[data-sddxak]', { timeout: 5000 }); }),
  canh('so-don-cuon', async function (t) { await t.evaluate(function () { var s = document.querySelector('[data-sddthe]'); if (s) s.scrollIntoView(); }); }),
  canh('so-don-cuon-dang-xem', async function (t) { await bamDon(t, 'VGB-1047'); await t.mouse.move(300, 500); await t.mouse.wheel(0, 700); await t.waitForTimeout(500);
    /* Máy tính: danh sách cuộn, khung đơn đang xem phải còn trên màn. */
    var o = await t.evaluate(function () { var e = document.getElementById('sddCt'), d = document.querySelector('[data-sddthe]'); return innerWidth > 1000 ? [d.getBoundingClientRect().top, e.getBoundingClientRect().top] : null; });
    if (o && (o[0] > 0 || o[1] < 0 || o[1] > 300)) throw new Error('khung đơn không đứng yên khi cuộn: ' + o.join(' ')); }),
  canh('so-don-loc', async function (t) { await t.click('[data-sddso="gan"]'); }),
  canh('so-don-chi-tiet', async function (t) { await bamDon(t, 'VGB-1047'); }),
  canh('so-don-dieu-chuyen', async function (t) { await bamDon(t, 'PXC-26-11-0007'); }),
  canh('so-don-nhieu', async function (t) { await t.click('#sddNhieu'); await t.waitForSelector('.shi'); }),
  canh('so-don-gop', async function (t) { await t.click('#sddNhieu'); await t.click('.shi'); await t.waitForSelector('#sddChot'); await bamDon(t, 'VGB-1047'); }),
  canh('so-don-phan-cong', async function (t) { await t.click('[data-sddthe$="VGB-1047"] [data-sddviec]'); await t.waitForSelector('.shi'); }),
  canh('so-don-tre-giao', async function (t) { await t.click('[data-sddquen]'); await t.waitForSelector('[data-sddthe]'); }),
  canh('so-don-cai-dat', async function (t) { await t.click('#vgbAct'); await t.waitForSelector('[data-hc]'); })
];
