/* v757 Tin tự động gửi khách: chụp bằng ĐÚNG app_bep.js với máy chủ giả. Dữ liệu bịa, lấy chữ
 * mặc định từ vagabond/tin_tu_dong_thuan.py (dựng lại bằng tay khi chữ mặc định đổi).
 *
 *   node cong_cu/ui_b/chup.cjs --kich-ban cong_cu/ui_b/kich_ban_757_tin_tu_dong.cjs --che-do bat \
 *     --khung 390x844 --ra /tmp/anh757
 */
'use strict';
var K729 = require('./kich_ban_729_hop_thu.cjs');
var GOC = K729.filter(function (m) { return m.ten === 'cai-dat'; })[0];
var HT = K729.filter(function (m) { return m.ten === 'hoi-thoai'; })[0];
function sao(x) { return JSON.parse(JSON.stringify(x)); }
var DU = sao(GOC.du_lieu);
var TIN = [
 {
  "ma": "hen",
  "ten": "Câu hẹn ngoài giờ",
  "khi_nao": "Tự gửi khi khách nhắn ngoài giờ trợ lý làm việc, mỗi khách một lần mỗi ngày.",
  "kieu": "tu_dong",
  "bat": 1,
  "chu": "Dạ tiệm đã nhận tin của [anh/chị]. Ngoài giờ làm việc nên sáng mai từ 8 giờ Sales sẽ trả lời [anh/chị] ngay ạ. Cảm ơn [anh/chị] đã nhắn The Vagabond ❤️",
  "chu_mac_dinh": "Dạ tiệm đã nhận tin của [anh/chị]. Ngoài giờ làm việc nên sáng mai từ 8 giờ Sales sẽ trả lời [anh/chị] ngay ạ. Cảm ơn [anh/chị] đã nhắn The Vagabond ❤️",
  "da_sua": 0,
  "o": [
   "[anh/chị]"
  ],
  "bat_buoc": []
 },
 {
  "ma": "qr",
  "ten": "Gửi mã QR chuyển khoản",
  "khi_nao": "Gửi khi Sales bấm Gửi QR ở thẻ Tạo đơn.",
  "kieu": "sales",
  "bat": null,
  "chu": "Dạ tiệm gửi [anh/chị] mã QR đơn [Mã đơn], số tiền [Số tiền] đ ạ: [Link QR]",
  "chu_mac_dinh": "Dạ tiệm gửi [anh/chị] mã QR thanh toán đơn [Mã đơn], số tiền [Số tiền] đ. [anh/chị] bấm link để mở mã QR, quét bằng app ngân hàng là xong ạ: [Link QR]",
  "da_sua": 1,
  "o": [
   "[anh/chị]",
   "[Mã đơn]",
   "[Số tiền]",
   "[Link QR]"
  ],
  "bat_buoc": [
   "[Link QR]"
  ]
 },
 {
  "ma": "the",
  "ten": "Gửi link thanh toán thẻ",
  "khi_nao": "Gửi khi Sales bấm gửi link thẻ ở thẻ Tạo đơn.",
  "kieu": "sales",
  "bat": null,
  "chu": "Dạ tiệm gửi [anh/chị] link thanh toán thẻ cho đơn [Mã đơn], số tiền [Số tiền] đ: [Link thẻ]. [anh/chị] thanh toán xong tiệm xác nhận lại ngay ạ.",
  "chu_mac_dinh": "Dạ tiệm gửi [anh/chị] link thanh toán thẻ cho đơn [Mã đơn], số tiền [Số tiền] đ: [Link thẻ]. [anh/chị] thanh toán xong tiệm xác nhận lại ngay ạ.",
  "da_sua": 0,
  "o": [
   "[anh/chị]",
   "[Mã đơn]",
   "[Số tiền]",
   "[Link thẻ]"
  ],
  "bat_buoc": [
   "[Link thẻ]"
  ]
 },
 {
  "ma": "xac_nhan",
  "ten": "Xác nhận đơn",
  "khi_nao": "Tự gửi khi Sales bấm Lên đơn thành công.",
  "kieu": "tu_dong",
  "bat": 1,
  "chu": "Dạ tiệm xác nhận đơn [Mã đơn] của [anh/chị] ạ:\n[Danh sách món]\n[Cách nhận] lúc [Giờ nhận] ngày [Ngày nhận]\nĐịa chỉ: [Địa chỉ]\nTổng: [Tổng tiền] đ ([Thanh toán]).\n[anh/chị] kiểm giúp tiệm, cần đổi gì cứ nhắn tiệm nha.",
  "chu_mac_dinh": "Dạ tiệm xác nhận đơn [Mã đơn] của [anh/chị] ạ:\n[Danh sách món]\n[Cách nhận] lúc [Giờ nhận] ngày [Ngày nhận]\nĐịa chỉ: [Địa chỉ]\nTổng: [Tổng tiền] đ ([Thanh toán]).\n[anh/chị] kiểm giúp tiệm, cần đổi gì cứ nhắn tiệm nha.",
  "da_sua": 0,
  "o": [
   "[anh/chị]",
   "[Mã đơn]",
   "[Danh sách món]",
   "[Cách nhận]",
   "[Giờ nhận]",
   "[Ngày nhận]",
   "[Địa chỉ]",
   "[Tổng tiền]",
   "[Thanh toán]",
   "[Cửa hàng]"
  ],
  "bat_buoc": []
 },
 {
  "ma": "nhan_tien",
  "ten": "Đã nhận tiền chuyển khoản",
  "khi_nao": "Tự gửi khi tiền chuyển khoản về khớp đơn. Chỉ đơn lên thẳng ERP.",
  "kieu": "tu_dong",
  "bat": 0,
  "chu": "Dạ tiệm đã nhận [Số tiền] đ cho đơn [Mã đơn]. Cảm ơn [anh/chị] nhiều ạ, tiệm chuẩn bị bánh đúng hẹn [Giờ nhận] ngày [Ngày nhận] nha.",
  "chu_mac_dinh": "Dạ tiệm đã nhận [Số tiền] đ cho đơn [Mã đơn]. Cảm ơn [anh/chị] nhiều ạ, tiệm chuẩn bị bánh đúng hẹn [Giờ nhận] ngày [Ngày nhận] nha.",
  "da_sua": 0,
  "o": [
   "[anh/chị]",
   "[Mã đơn]",
   "[Số tiền]",
   "[Giờ nhận]",
   "[Ngày nhận]"
  ],
  "bat_buoc": []
 },
 {
  "ma": "goi_xe",
  "ten": "Đã gọi xe, kèm link theo dõi",
  "khi_nao": "Tự gửi khi màn Vận đơn bấm Gọi xe Ahamove, GreenSM thành công cho đơn lên từ chat.",
  "kieu": "tu_dong",
  "bat": 1,
  "chu": "Dạ bánh đơn [Mã đơn] đã có tài xế [Hãng xe] nhận giao ạ. [anh/chị] theo dõi tài xế tại đây: [Link theo dõi]. Tài xế sẽ gọi [anh/chị] khi tới nơi, [anh/chị] để ý điện thoại giúp tiệm nha.",
  "chu_mac_dinh": "Dạ bánh đơn [Mã đơn] đã có tài xế [Hãng xe] nhận giao ạ. [anh/chị] theo dõi tài xế tại đây: [Link theo dõi]. Tài xế sẽ gọi [anh/chị] khi tới nơi, [anh/chị] để ý điện thoại giúp tiệm nha.",
  "da_sua": 0,
  "o": [
   "[anh/chị]",
   "[Mã đơn]",
   "[Hãng xe]",
   "[Link theo dõi]"
  ],
  "bat_buoc": [
   "[Link theo dõi]"
  ]
 },
 {
  "ma": "tai_xe_huy",
  "ten": "Tài xế huỷ, đang gọi xe mới",
  "khi_nao": "Tự gửi khi Ahamove báo tài xế huỷ chuyến của đơn lên từ chat.",
  "kieu": "tu_dong",
  "bat": 0,
  "chu": "Dạ tài xế vừa huỷ chuyến giao đơn [Mã đơn], tiệm đang gọi xe mới cho [anh/chị] ngay ạ. Có tài xế mới tiệm gửi link theo dõi liền nha.",
  "chu_mac_dinh": "Dạ tài xế vừa huỷ chuyến giao đơn [Mã đơn], tiệm đang gọi xe mới cho [anh/chị] ngay ạ. Có tài xế mới tiệm gửi link theo dõi liền nha.",
  "da_sua": 0,
  "o": [
   "[anh/chị]",
   "[Mã đơn]",
   "[Hãng xe]"
  ],
  "bat_buoc": []
 },
 {
  "ma": "giao_xong",
  "ten": "Đã giao xong",
  "khi_nao": "Tự gửi khi tài xế hoặc quầy bấm Giao xong trên Vận đơn của đơn lên từ chat.",
  "kieu": "tu_dong",
  "bat": 0,
  "chu": "Dạ bánh đơn [Mã đơn] đã giao tới [anh/chị] rồi ạ. Chúc [anh/chị] ngon miệng, có góp ý gì cứ nhắn tiệm nha. Cảm ơn [anh/chị] đã chọn The Vagabond ❤️",
  "chu_mac_dinh": "Dạ bánh đơn [Mã đơn] đã giao tới [anh/chị] rồi ạ. Chúc [anh/chị] ngon miệng, có góp ý gì cứ nhắn tiệm nha. Cảm ơn [anh/chị] đã chọn The Vagabond ❤️",
  "da_sua": 0,
  "o": [
   "[anh/chị]",
   "[Mã đơn]"
  ],
  "bat_buoc": []
 },
 {
  "ma": "san_sang",
  "ten": "Bánh sẵn sàng tại cửa hàng",
  "khi_nao": "Tự gửi khi đơn khách tự lấy đã tới quầy (Vận đơn chuyển sang Chờ khách lấy).",
  "kieu": "tu_dong",
  "bat": 0,
  "chu": "Dạ bánh đơn [Mã đơn] đã sẵn sàng tại [Cửa hàng] ạ. [anh/chị] ghé lấy giúp tiệm trước [Giờ nhận] nha, tới quầy đọc mã đơn là được.",
  "chu_mac_dinh": "Dạ bánh đơn [Mã đơn] đã sẵn sàng tại [Cửa hàng] ạ. [anh/chị] ghé lấy giúp tiệm trước [Giờ nhận] nha, tới quầy đọc mã đơn là được.",
  "da_sua": 0,
  "o": [
   "[anh/chị]",
   "[Mã đơn]",
   "[Cửa hàng]",
   "[Giờ nhận]"
  ],
  "bat_buoc": []
 },
 {
  "ma": "danh_gia",
  "ten": "Mời đánh giá Google",
  "khi_nao": "Gửi khi Sales bấm Mời đánh giá trên hội thoại. Không kèm quà: Google cấm đổi quà lấy đánh giá.",
  "kieu": "sales",
  "bat": null,
  "chu": "Dạ tiệm vui quá khi [anh/chị] thích bánh ạ. Nếu tiện, [anh/chị] để lại vài dòng đánh giá cho tiệm trên Google giúp tiệm nha, tiệm đọc hết từng đánh giá để làm bánh ngon hơn: [Link đánh giá]. Cảm ơn [anh/chị] nhiều ❤️",
  "chu_mac_dinh": "Dạ tiệm vui quá khi [anh/chị] thích bánh ạ. Nếu tiện, [anh/chị] để lại vài dòng đánh giá cho tiệm trên Google giúp tiệm nha, tiệm đọc hết từng đánh giá để làm bánh ngon hơn: [Link đánh giá]. Cảm ơn [anh/chị] nhiều ❤️",
  "da_sua": 0,
  "o": [
   "[anh/chị]",
   "[Cửa hàng]",
   "[Link đánh giá]"
  ],
  "bat_buoc": [
   "[Link đánh giá]"
  ]
 }
];
DU['vagabond.hop_thu_khach.cai_dat'].message.tin_tu_dong = TIN;
DU['vagabond.hop_thu_khach.cai_dat'].message.link_danh_gia = [
  { ma: 'Q1', ten: 'The Vagabond Cửa hàng Một', url: 'https://g.page/r/vi-du-mot/review' },
  { ma: 'Q3', ten: 'The Vagabond Cửa hàng Ba', url: '' }];
DU['vagabond.tin_tu_dong.xem_thu'] = { message: { chu: 'Dạ tiệm gửi chị mã QR đơn CHT2612D0042, số tiền 780.000 đ ạ: https://order.thevagabondpatisserie.com/tt?m=thu', loi: [] } };
var MO = DU['vagabond.hop_thu_khach.mo'].message;
MO.xung = 'chị'; MO.xung_chon = '';
MO.danh_gia = { duoc: 1, ly_do: '', goi_y: 1, cua_hang: [{ ma: 'Q1', ten: 'The Vagabond Cửa hàng Một' }], mac_dinh: 'Q1' };
MO.tin = MO.tin.concat([{ name: 'T4', chieu: 'Vào', loai: 'Chữ', noi_dung: 'Bánh ngon quá em ơi, cả nhà khen hết', luc: '2026-11-20 09:30:00', nguon: 'Khách', trang_thai: 'Đã nhận' }]);

async function moCaiDat(t) { await GOC.mo(t); await t.waitForSelector('[data-tdsua]'); }
module.exports = [
  { ten: 'tin-tu-dong', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moCaiDat(t);
    await t.evaluate(function () { var w = document.querySelector('[data-tdsua]'); w.scrollIntoView({ block: 'start' }); window.scrollBy(0, -120); });
    await t.waitForTimeout(400);
  } },
  { ten: 'tin-tu-dong-duoi', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moCaiDat(t);
    await t.evaluate(function () { var w = document.querySelector('[data-tdsua="danh_gia"]'); w.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(400);
  } },
  { ten: 'sua-chu-qr', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moCaiDat(t); await t.click('[data-tdsua="qr"]'); await t.waitForSelector('[data-tdchu]'); await t.waitForTimeout(600);
  } },
  { ten: 'sua-link-danh-gia', cho: '.gwrap', du_lieu: DU, mo: async function (t) {
    await moCaiDat(t); await t.click('[data-tdsua="danh_gia"]'); await t.waitForSelector('[data-tdlk]'); await t.waitForTimeout(600);
    await t.evaluate(function () { var w = document.querySelector('[data-tdlk]'); w.scrollIntoView({ block: 'center' }); });
    await t.waitForTimeout(300);
  } },
  { ten: 'o-soan', cho: '.gwrap', du_lieu: DU, mo: async function (t) { await HT.mo(t); await t.waitForSelector('[data-v="dg"]'); await t.waitForTimeout(300); } }
];
