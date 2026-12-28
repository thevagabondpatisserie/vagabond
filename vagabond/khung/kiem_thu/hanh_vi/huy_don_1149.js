/* v1149 bảng Huỷ đơn dùng chung (hdyMo, 63-don-dat-truoc.js) và form hoàn tiền điền sẵn (dhMo, 29-don-huy.js).
 * Chạy THẬT các hàm trên DOM giả, máy chủ giả.   node huy_don_1149.js     in JSON kết quả */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var s63 = fs.readFileSync(path.join(BEP, '63-don-dat-truoc.js'), 'utf8'), s29 = fs.readFileSync(path.join(BEP, '29-don-huy.js'), 'utf8');
var s97 = fs.readFileSync(path.join(BEP, '97-hop-thu.js'), 'utf8');
function cat(src, ten) {
  var m = new RegExp('\\n(async )?function ' + ten + '\\(').exec(src);
  if (!m) throw new Error('Không thấy hàm ' + ten);
  var i = m.index + 1, dong = src.slice(i, src.indexOf('\n', i));
  return /\}\s*$/.test(dong) ? dong : src.slice(i, src.indexOf('\n}\n', i) + 3);
}
var tl = dg.taiLieuGia(), goi = [], bao = [], xong = [], man = 1, may = {};
var ctx = {
  console: console, Promise: Promise, JSON: JSON, String: String, Number: Number, document: tl,
  api: function (ten, a) { goi.push([ten.replace('vagabond.', ''), a]); var v = may[ten.replace('vagabond.', '')]; return typeof v === 'function' ? v(a) : Promise.resolve(JSON.parse(JSON.stringify(v))); },
  toast: function (c) { bao.push(c); }, busy: function () {}, errMsg: function (e) { return String(e); },
  h: function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  money: function (n) { return String(Math.round(+n || 0)).replace(/\B(?=(\d{3})+$)/g, '.'); },
  vgbManNay: function () { return function () { return man; }; }, confirmSheet: function (t, m) { bao.push(m); return Promise.resolve(true); },
  go: function (f) { goi.push(['go', f.name]); }, rndLbl: function (x) { return '<label>' + x + '</label>'; }, oTep: function (x) { return '<i class="tep">' + x.ten + '</i>'; }
};
vm.createContext(ctx);
vm.runInContext('var hdyN = null, dhOv = null, dhF = null, dhXong = null;\n' +
  ['sddSheet', 'sddONhap', 'sddChipChon', 'hdyMo', 'hdyDoc', 'hdyVe', 'hdyBam'].map(function (t) { return cat(s63, t); }).join('\n') + '\n' +
  ['dhDong', 'dhGhiKhac', 'dhTraKhac', 'dhMo', 'dhVeForm', 'dhLaAnh', 'dhConThieu', 'dhDocO', 'dhFBam', 'dhGui'].map(function (t) { return cat(s29, t); }).join('\n') +
  '\nasync function scrDonHuy() {}\nthis.hdyMo = hdyMo; this.dhMo = dhMo; this.hdyBam = hdyBam; this.dhGui = dhGui; this.dhFBam = dhFBam; this.layF = function () { return dhF; };', ctx);

async function xa() { for (var i = 0; i < 8; i++) await new Promise(function (r) { setImmediate(r); }); }
function sheet() { var ds = tl.body.querySelectorAll('.sh'); return ds.length ? ds[ds.length - 1] : null; }
function dongHet() { tl.body.querySelectorAll('.sh').forEach(function (x) { x.remove(); }); }
async function bam(sel) { var b = sheet().querySelector(sel); if (!b) throw new Error('Không thấy nút ' + sel); await ctx.hdyBam({ target: b }); await xa(); }
var LD = [{ k: 'Khach doi y', ten: 'Khách đổi ý' }, { k: 'Trung don', ten: 'Trùng đơn' }, { k: 'Khac', ten: 'Khác' }];
function X(k) { return Object.assign({ ma: 'VGB2612E0001', ten: 'Khách Thử', khoa: '', ly_do_ds: LD, ly_do: 'Khach doi y', can_cu: 'cho mình huỷ đơn', trung: [], viec: ['Khoá link thanh toán.'],
  da_nhan: 0, khac: '', tong_tra: 0, tin: { chan: '', chu: 'Đơn đã huỷ.' } }, k || {}); }
function guiDi() { return goi.filter(function (g) { return g[0] === 'huy_don.huy'; }).map(function (g) { return g[1]; }); }

(async function () {
  var kq = {};
  try {
    /* 1. Máy chọn sẵn lý do, bấm một lần là huỷ; tin không sửa thì để máy chủ soạn. */
    may['huy_don.xem'] = X(); may['huy_don.huy'] = { ma: 'VGB2612E0001', loi_nhan: 'Đã huỷ.', tin: { ok: 1 }, hoan: 0 };
    await ctx.hdyMo({ ma: 'VGB2612E0001', ht: 'HT-1', xong: function () { xong.push('chat'); } }); await xa();
    kq.chu = sheet().textContent; kq.chua_huy = guiDi().length;
    await bam('[data-hd="ok"]');
    kq.mot_cham = guiDi()[0]; kq.xong = xong.slice(); kq.dong = !sheet(); kq.bao = bao.slice(-1)[0];
    /* 2. Sửa tin, đổi lý do Khác phải ghi rõ, chữ đang gõ không mất khi chạm chip. */
    goi = []; await ctx.hdyMo({ ma: 'VGB2612E0001' }); await xa();
    sheet().querySelector('[data-sddo="tinhuy"]').value = 'Tin Sales sửa';
    await bam('[data-hdld="Khac"]'); await bam('[data-hd="ok"]');
    kq.khac_trong = [guiDi().length, bao.slice(-1)[0]];
    sheet().querySelector('[data-sddo="ldkhac"]').value = 'Khách dời sang năm sau';
    await bam('[data-hd="ok"]'); kq.sua = guiDi()[0];
    /* 3. Không nhắn khách. */
    goi = []; await ctx.hdyMo({ ma: 'VGB2612E0001' }); await xa(); await bam('[data-hdgui="0"]');
    kq.nut_khong_nhan = sheet().querySelector('[data-hd="ok"]').textContent; await bam('[data-hd="ok"]'); kq.khong_nhan = guiDi()[0].gui_tin;
    /* 4. Đơn khoá: có câu bước tiếp, không có nút huỷ. */
    may['huy_don.xem'] = X({ khoa: 'Bánh đang trên đường giao.' }); await ctx.hdyMo({ ma: 'A' }); await xa();
    kq.khoa = [/đang trên đường/.test(sheet().textContent), !!sheet().querySelector('[data-hd="ok"]')]; dongHet();
    /* 5. Chưa rõ lý do: phải chọn. Kênh chưa nhắn được: nói vì sao, vẫn huỷ được, không gửi tin. */
    goi = []; may['huy_don.xem'] = X({ ly_do: '', can_cu: '', tin: { chan: 'Quá 24 giờ.', chu: '' } }); await ctx.hdyMo({ ma: 'A' }); await xa();
    await bam('[data-hd="ok"]'); kq.chua_chon = guiDi().length; await bam('[data-hdld="Trung don"]'); await bam('[data-hd="ok"]');
    kq.kenh_chan = [guiDi()[0].gui_tin, guiDi()[0].ly_do];
    /* 6. Máy chủ báo lỗi: bảng còn nguyên, bấm lại được. */
    may['huy_don.xem'] = X(); may['huy_don.huy'] = function () { return Promise.reject('Đang bận'); }; goi = [];
    await ctx.hdyMo({ ma: 'A' }); await xa(); await bam('[data-hd="ok"]'); await bam('[data-hd="ok"]'); kq.loi = [!!sheet(), guiDi().length]; dongHet();
    /* 7. Rời màn trong lúc chờ: không hiện bảng lên màn khác. */
    man = 0; await ctx.hdyMo({ ma: 'A' }); await xa(); kq.roi_man = !sheet(); man = 1;
    /* 8. Khách đã chuyển khoản: huỷ xong mở form hoàn tiền điền sẵn, có ảnh khung chat, gửi xong ở lại chat. */
    goi = []; xong = [];
    may['huy_don.xem'] = X({ da_nhan: 780000, tong_tra: 780000 });
    may['huy_don.huy'] = { ma: 'VGB2612E0001', loi_nhan: 'Đã huỷ.', tin: { ok: 0, loi: 'Kênh chưa nhận tin.' }, hoan: 1 };
    may['don_huy.xem_hoan'] = { duoc: 1, ma_don: 'VGB2612E0001', ma_hien_thi: 'VGB2612E0001', ten_khach: 'Khách Thử', da_nhan: 780000, muc_hoan: 780000, tong_don: 780000,
      ly_do_chon: LD, dien: { ly_do: 'Khach doi y', so_tk: '0123456789', ngan_hang: 'VCB - Ngân hàng Thử', ten_tk: 'KHACH THU', luc: '2026-12-28 14:05', co_chat: 1 } };
    may['huy_don.bang_chung_chat'] = { ma: 'F1', ten: 'khung-chat.png', url: '/private/files/k.png' };
    may['don_huy.tao_hoan'] = { ho_so: 'HT-1' };
    await ctx.hdyMo({ ma: 'VGB2612E0001', xong: function () { xong.push('chat'); } }); await xa(); await bam('[data-hd="ok"]');
    var f = ctx.layF();
    kq.hoan = [f.ly_do, f.so_tk, f.ngan_hang, f.ten_tk, f.bang_chung.length, !!sheet().querySelector('[data-dhok]'), sheet().querySelector('[data-dhok]').hasAttribute('disabled')];
    kq.hoan_doc = /Máy đọc từ tin khách lúc 14:05 ngày 28\/12/.test(sheet().textContent); kq.tin_hong = bao.filter(function (b) { return /chưa tới khách/.test(b); }).length;
    await ctx.dhGui(); await xa();
    kq.hoan_xong = [xong.length, goi.some(function (g) { return g[0] === 'go'; })];
    /* 9. Ảnh khung chat chép hỏng: form vẫn mở để chọn ảnh tay. */
    may['huy_don.bang_chung_chat'] = function () { return Promise.reject('hỏng'); };
    await ctx.dhMo('VGB2612E0001'); await xa(); kq.anh_hong = [!!sheet(), ctx.layF().bang_chung.length]; await ctx.dhGui(); dongHet();
    /* 10. Khách trả hết bằng thẻ: không mở form chuyển khoản, bấm Đã hoàn xong thì ghi. */
    goi = []; may['don_huy.xem_hoan'] = { duoc: 0, ma_don: 'A', da_nhan: 0, tra_khac: 500000, khac_con: 500000, tra_khac_chu: 'Thẻ OnePay 500.000 đ', trang_thai: 'Cho hoan', vi_sao: 'Khách trả bằng thẻ.' };
    may['don_huy.xong_tra_khac'] = { con_giu: 0 }; await ctx.dhMo('A'); await xa(); kq.the = goi.map(function (g) { return g[0]; });
    /* 10b. Đơn trả hai cách (Codex #1148): hồ sơ chuyển khoản đã xong, còn tiền mặt; và ghi phần tiền mặt ngay trong form. */
    goi = []; may['don_huy.xem_hoan'] = { duoc: 0, ma_don: 'A', da_nhan: 300000, tra_khac: 100000, khac_con: 100000, tra_khac_chu: 'Tiền mặt 100.000 đ', trang_thai: 'Cho hoan', vi_sao: 'Đã có hồ sơ.' };
    await ctx.dhMo('A'); await xa(); kq.hai_cach = goi.map(function (g) { return g[0]; });
    goi = []; may['don_huy.xem_hoan'] = { duoc: 1, ma_don: 'A', da_nhan: 300000, muc_hoan: 300000, tra_khac: 100000, khac_con: 100000, tra_khac_chu: 'Tiền mặt 100.000 đ', trang_thai: 'Cho hoan', ly_do_chon: LD, dien: {} };
    await ctx.dhMo('A'); await xa(); sheet().querySelector('#dhSTK').value = '0123456789';
    await ctx.dhFBam({ target: sheet().querySelector('[data-dhkx]') }); await xa();
    kq.hai_cach_form = [goi.filter(function (g) { return g[0] === 'don_huy.xong_tra_khac'; }).length, ctx.layF().so_tk, !!sheet(), !!sheet().querySelector('[data-dhkx]')]; dongHet();
    /* 11. Dòng đơn trong chat. */
    var c97 = vm.createContext({ h: ctx.h, money: ctx.money, htkChipNgay: function () { return ['', '']; }, htkConTra: function () { return 0; }, htkIc: function () { return ''; },
      htkTt: function () { return ''; }, anhMon: function () { return ''; }, htkChiTietDon: function () { return ''; }, String: String });
    vm.runInContext(cat(s97, 'htkDongDon') + '\nthis.f = htkDongDon;', c97);
    var D = { name: 'D1', ma_don: 'VGB1', mon: [], ngay: '2026-12-30', tien: {}, xac_nhan_luc: 'x', da_gui_ma: 1 };
    function dong(k, mo) { var x = c97.f(Object.assign({}, D, k), { mo: mo ? 'D1' : '' }, '2026-12-28'); return [/data-huydon/.test(x) ? 1 : 0, /data-hoandon/.test(x) ? 1 : 0]; }
    kq.dong_don = { mo: dong({ huy_duoc: 1 }, 1), gap: dong({ huy_duoc: 1 }, 0), huy: dong({ huy_duoc: 0, tien: { ma: 'da_huy' } }, 1),
      cho_hoan_gap: dong({ huy_duoc: 0, cho_hoan: 1, tien: { ma: 'da_huy' } }, 0) };
  } catch (e) { kq.loi_chay = String(e && e.stack || e); }
  console.log(JSON.stringify(kq));
})();
