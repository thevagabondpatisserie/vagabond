/* Ca kiểm HÀNH VI v1220 nhắc sinh nhật (#760 mục 3). Chạy THẬT thanh-vien.js và 58-crm.js, máy chủ giả, dữ liệu GIẢ.
 *   node vagabond/khung/kiem_thu/hanh_vi/nhac_sinh_nhat_1220.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var K = require('./tv_khung.js'), domGia = require('./dom_gia.js');
var hong = 0;
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': được ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
async function ca(ten, ham) { try { await ham(); console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n         ' + (e.stack || e).toString().split('\n').slice(0, 4).join('\n         ')); } }
function chu(o) { return String(o && o.textContent || '').replace(/\s+/g, ' ').trim(); }
function toi(sn, kenh) {
  return { ok: 1, ten: 'Khách Giả', sdt: '0900000001', diem: 0, co_ho_so: true, don: [], don_con_nua: 0, so_don: 0, hang: null, anh: '', muc: { du: 5, tong: 5, thieu_qua: [] },
    ho_so: { ten: 'Khách Giả', sinh_nhat: { ngay: 1, thang: 1, nam: '' }, email: '', so_thich: [], dong_y_zalo: 1, anh_mau: '', kenh_nhac: kenh || 'Zalo' }, vi: [], vi_cho: 0, qua: { mo: 0 },
    tien_do: null, ma_tv: 'KL0', tu_nam: '2026', the_le: null, sinh_nhat: sn };
}
function sn(them) {
  return Object.assign({ gan: 1, ten: '', kenh: 'trang', them_duoc: 1, nhac: [{ ma: '', ten: '', ngay_hien: '01/01', con: 14 }], da_mua: [], ngay: '01/01/2027', con: 14, nguoi: 0, ngan_sach: 0, da_dat: '', nhan: '01/01/2027',
    banh: [{ ten: 'Bánh Giả A', cm: 16, gia: 880000, anh: '/files/a.jpg', link: '/banh/banh-gia-a?co=GIA01', nguoi: [6, 8] }] }, them || {});
}
var SS = { otp: 1, qua: { mo: 0 } };
async function trang(s, them, kenh) { return K.dungTrang(Object.assign({ san_sang: SS, toi: toi(s, kenh), luu_ho_so: { ok: 1 } }, them || {}), ''); }
(async function () {
  await ca('gợi ý: bánh, cỡ, số người, giá, bấm là vào đúng bánh đúng cỡ', async function () {
    var t = await trang(sn()), k = t.tim('sinh-nhat'), a = k.querySelectorAll('a')[0];
    bang('hiện', K.an(k), false);
    bang('banner', [k.querySelectorAll('.ten-ct').map(function (x) { return x.getAttribute('aria-label'); }), chu(k.querySelectorAll('h2')[0])], [['Birthday Concierge'], 'Trợ lý riêng nhắc tiệc cho bạn']);
    bang('còn mấy ngày', chu(k).indexOf('Còn 14 ngày tới sinh nhật 01/01') >= 0, true);
    bang('thẻ', [chu(a), a.getAttribute('href') || a.href], ['Bánh Giả A16 cm · 6 tới 8 người880.000đĐặt bánh', '/banh/banh-gia-a?co=GIA01']);
  });
  await ca('bấm số người, ngân sách: máy chủ nhận cả hai lựa chọn; bấm nhanh thì câu trả lời cũ không đè', async function () {
    var cho = [], t = await trang(sn(), { goi_y_sinh_nhat: function (a) { cho.push(a); return { ok: 1, sinh_nhat: sn({ nguoi: a.nguoi, ngan_sach: a.ngan_sach, banh: [] }) }; } });
    var nut = function (o, v) { return t.tim('sinh-nhat').querySelectorAll('[data-sn-' + o + ']').filter(function (b) { return b.getAttribute('data-sn-' + o) === String(v); })[0]; };
    nut('nguoi', 8).onclick(); await K.nghi(4);
    nut('tien', 700000).onclick(); await K.nghi(4);
    bang('tham số', cho, [{ nguoi: 8, ngan_sach: 0 }, { nguoi: 8, ngan_sach: 700000 }]);
    bang('hết bánh có câu chữ', /Chưa có bánh phù hợp/.test(chu(t.tim('sinh-nhat'))), true);
    var mo = [], goc = t.g.fetch;
    t.g.fetch = function (u, c) { var b = JSON.parse(c.body); return new Promise(function (r) { mo.push(function () { r({ ok: true, json: async function () { return { message: { ok: 1, sinh_nhat: sn({ nguoi: b.nguoi }) } }; } }); }); }); };
    nut('nguoi', 4).onclick(); nut('nguoi', 12).onclick();
    mo[1](); await K.nghi(4); mo[0](); await K.nghi(4); t.g.fetch = goc;
    bang('lựa chọn cuối còn nguyên', nut('nguoi', 12).getAttribute('aria-pressed'), 'true');
    var gui = [];
    t.g.fetch = function (u, c) { gui.push(JSON.parse(c.body)); return new Promise(function () {}); };
    nut('nguoi', 8).onclick(); nut('tien', 700000).onclick();
    bang('bấm liền hai nhóm, máy chủ chưa kịp trả về: lần sau gửi đủ cả hai', gui.map(function (b) { return [b.nguoi, b.ngan_sach]; }), [[8, 0], [8, 700000]]);
    bang('nút sáng ngay', [nut('nguoi', 8), nut('nguoi', 12), nut('tien', 700000)].map(function (b) { return b.getAttribute('aria-pressed'); }), ['true', 'false', 'true']);
    t.g.fetch = function () { return Promise.reject(new Error('mất mạng')); };
    nut('tien', 1000000).onclick(); await K.nghi(6); t.g.fetch = goc;
    bang('lỗi mạng: trả về đúng lựa chọn của danh sách đang hiện', [nut('nguoi', 12), nut('tien', 0)].map(function (b) { return b.getAttribute('aria-pressed'); }), ['true', 'true']);
  });
  await ca('hình bellboy: Marketing thay được ở trình biên tập; ảnh lạ thì về hình có sẵn', async function () {
    var xem = async function (v) { var t = await trang(sn(), { __nhan: { anh_tv_bellboy: v } }); return t.tim('sinh-nhat').querySelectorAll('img')[0].src; };
    var san = '/assets/vagabond/web_order/hoa-tiet/bellboy.webp?v=1225';
    bang('ảnh', [await xem('/files/moi.webp'), await xem(''), await xem('https://evil.example/a.png'), await xem('/files/a.svg')], ['/files/moi.webp', san, san, san]);
    var m = await import('../../../public/web_vue/banh/du-lieu.js');
    bang('ảnh có sẵn ở trình biên tập đúng là ảnh trang đang dùng', m.ANH_O_MAC_DINH.anh_tv_bellboy, san);
  });
  await ca('đã đặt thì chỉ báo đã nhận đơn; không có dịp thì không hiện khối', async function () {
    var t = await trang(sn({ da_dat: 'đơn web, nhận 01/01/2027', banh: undefined }));
    bang('đã đặt', [/đã nhận đơn bánh/.test(chu(t.tim('sinh-nhat'))), t.tim('sinh-nhat').querySelectorAll('a').length], [true, 0]);
    bang('ẩn', K.an((await trang(null)).tim('sinh-nhat')), true);
  });
  var MUA = [[1, 1, 1], [14, 2, 0], [8, 3, 0], [2, 6, 0], [20, 10, 0], [20, 11, 0]].map(function (x) {
    return { ngay: x[0], thang: x[1], nam: [2026, 2025], banh: 'Bánh Giả ' + x[1], dang_nhac: x[2], ngay_hien: ('0' + x[0]).slice(-2) + '/' + ('0' + x[1]).slice(-2), con: 9 };
  });
  await ca('trợ lý: liệt kê ngày đang nhắc và mọi ngày đã đặt bánh; năm dòng đầu, xem tất cả ra đủ; bấm Nhắc là lưu đúng ngày, bấm Bỏ là bỏ đúng dòng', async function () {
    var gui = [], tra = function (ten) { return function (a) { gui.push([ten, a]); return { ok: 1, sinh_nhat: sn({ da_mua: MUA, nhac: [{ ma: 'M1', ten: 'Sinh nhật mẹ', ngay_hien: '14/02', con: 40 }] }) }; }; };
    var t = await trang(sn({ da_mua: MUA, nhac: [{ ma: '', ten: '', ngay_hien: '01/01', con: 0 }, { ma: 'M1', ten: 'Sinh nhật mẹ', ngay_hien: '14/02', con: 40 }] }), { them_ngay_nhac: tra('them'), bo_ngay_nhac: tra('bo') });
    var k = t.tim('sinh-nhat'), mua = function () { return k.querySelectorAll('[data-da-mua]')[0].querySelectorAll('li').map(chu); };
    bang('đang nhắc', k.querySelectorAll('[data-dang-nhac]')[0].querySelectorAll('li').map(chu), ['01/01Sinh nhật Quý kháchhôm nay', '14/02Sinh nhật mẹcòn 40 ngàyBỏ']);
    bang('sinh nhật của khách không có nút Bỏ', k.querySelectorAll('[data-bo-ngay]').length, 1);
    bang('đã mua', [mua().length, mua()[0], mua()[1]], [5, '01/01Bánh Giả 12026, 2025Đang nhắc', '14/02Bánh Giả 22026, 2025Nhắc']);
    k.querySelectorAll('[data-xem-het]')[0].onclick(); bang('xem tất cả', [mua().length, k.querySelectorAll('[data-xem-het]').length], [6, 0]);
    k.querySelectorAll('[data-nhac-ngay]')[1].onclick(); await K.nghi(4);
    k.querySelectorAll('[data-bo-ngay]')[0].onclick(); await K.nghi(4);
    bang('gửi', gui, [['them', { ngay: 8, thang: 3, ten: '' }], ['bo', { ma: 'M1' }]]);
  });
  await ca('thêm ngày: mở ô, thiếu ngày thì nhắc chứ không gửi, lưu lỗi thì giữ nguyên chữ đang gõ, lưu được thì đóng ô', async function () {
    var gui = [], loi = 1, t = await trang(sn({ nhac: [], gan: 0, con: null, ngay: '', banh: [] }), { them_ngay_nhac: function (a) { gui.push(a); return loi ? { ok: 0, ly_do: 'ngay_nhac_khong_dung' } : { ok: 1, sinh_nhat: sn() }; } }), k = t.tim('sinh-nhat');
    bang('chưa có ngày', [/Chưa có ngày nào/.test(chu(k)), /thêm ngày, The Vagabond nhớ giúp/.test(chu(k)), k.querySelectorAll('[data-sn-nguoi]').length], [true, true, 0]);
    var f = k.querySelectorAll('.sn-form')[0], nop = async function () { f.onsubmit({ preventDefault: function () {} }); await K.nghi(4); };
    bang('đóng sẵn', K.an(f), true); k.querySelectorAll('[data-them-ngay]')[0].onclick(); bang('mở', K.an(f), false);
    await nop(); bang('thiếu ngày không gửi', gui.length, 0);
    var o = f.querySelectorAll('input')[0], s = f.querySelectorAll('select'); o.value = 'Ngày cưới'; s[0].value = '31'; s[1].value = '4';
    await nop(); bang('ngày không có thật: giữ chữ', [gui[0], k.querySelectorAll('.sn-form')[0] === f, o.value], [{ ngay: '31', thang: '4', ten: 'Ngày cưới' }, true, 'Ngày cưới']);
    loi = 0; s[0].value = '30'; await nop(); bang('đóng ô', K.an(k.querySelectorAll('.sn-form')[0]), true);
  });
  await ca('nơi nhắc nói đúng sự thật: chỉ hứa Zalo khi máy chủ nói zalo; đủ 20 ngày thì không còn nút thêm; dịp có tên hiện ở banner', async function () {
    var c = []; for (var x of ['zalo', 'can_dong_y', 'trang']) c.push(/nhắc Quý khách qua Zalo/.test(chu((await trang(sn({ kenh: x }))).tim('sinh-nhat'))));
    bang('kênh', c, [true, false, false]);
    var k = (await trang(sn({ them_duoc: 0, da_mua: MUA, ten: 'Ngày cưới', con: 3 }))).tim('sinh-nhat');
    bang('đủ', [k.querySelectorAll('[data-them-ngay],[data-nhac-ngay]').length, /Còn 3 ngày tới Ngày cưới 01\/01/.test(chu(k))], [0, true]);
  });
  await ca('hồ sơ: chọn ngừng nhắc rồi lưu thì máy chủ nhận đúng; đổi hình bánh không làm mất lựa chọn', async function () {
    var t = await trang(null, {}, 'Trang thành viên'), f = t.tim('form-ho-so'), n = f.querySelectorAll('[data-kenh-nhac]');
    bang('đang chọn', n.map(function (b) { return b.getAttribute('aria-pressed'); }), ['false', 'true', 'false']);
    n[2].onclick(); f.onsubmit({ preventDefault: function () {} }); await K.nghi(5);
    var a = t.cac('luu_ho_so')[0].a.dat; a = typeof a === 'string' ? JSON.parse(a) : a;
    bang('gửi', a.kenh_nhac, 'Không nhắc');
  });
  await ca('thẻ kịch bản: tắt có nút Mô phỏng, đang mô phỏng nói rõ chưa gửi ai, đang bật không còn nút; chưa đủ khách thì không kết luận', async function () {
    var g = { console: console, document: domGia.taiLieuGia(), setTimeout: setTimeout, clearTimeout: clearTimeout }; g.window = g; g.h = String; g.money = function (x) { return String(x); };
    vm.createContext(g); vm.runInContext(fs.readFileSync(path.join(__dirname, '..', '..', '..', 'public', 'js', 'bep', '58-crm.js'), 'utf8'), g);
    var s = function (nac, bat, them) { return { ma: 'nhac_sinh_nhat', bat: bat, sinh_nhat: Object.assign({ nac: nac, moc: '14, 7, 3, 0', mp_nhac: 5, mp_bo: 2, n_nhan: 0, n_dc: 0 }, them) }; };
    bang('tắt', /data-crmzlmp="1"/.test(g.crmZlSinhNhat(s('tat', 0), 1)), true);
    var m = g.crmZlSinhNhat(s('mo_phong', 0), 1);
    bang('mô phỏng', [/data-crmzlmp="0"/.test(m), /sẽ nhắc <b>5<\/b>/.test(m), /chưa gửi ai/.test(g.crmZlTrangThai(s('mo_phong', 0)))], [true, true, true]);
    var c = g.crmZlSinhNhat(s('chay', 1, { n_nhan: 12, n_dc: 1, tl_nhan: 25.5, tl_dc: 0, du: 0, lai_them: null }), 1);
    bang('chạy', [/data-crmzlmp/.test(c), /25,5%/.test(c), /30 khách/.test(c), /null/.test(c)], [false, true, true, false]);
    bang('người chỉ xem không có nút', /<button/.test(g.crmZlSinhNhat(s('tat', 0), 0)), false);
    bang('kịch bản khác không đụng', g.crmZlSinhNhat({ ma: 'sau_mua' }, 1), '');
  });
  process.exit(hong ? 1 : 0);
})();
