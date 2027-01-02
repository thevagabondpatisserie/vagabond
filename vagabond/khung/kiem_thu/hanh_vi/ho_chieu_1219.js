/* Ca kiểm HÀNH VI v1219 Hộ chiếu bánh (#760 mục 2). Chạy THẬT thanh-vien.js và 13-khuyen-mai.js, máy chủ giả, dữ liệu GIẢ.
 *   node vagabond/khung/kiem_thu/hanh_vi/ho_chieu_1219.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var K = require('./tv_khung.js'), domGia = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var hong = 0;
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': được ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
async function ca(ten, ham) { try { await ham(); console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n         ' + (e.stack || e).toString().split('\n').slice(0, 4).join('\n         ')); } }
function chu(o) { return String(o && o.textContent || '').replace(/\s+/g, ' ').trim(); }
function toi(hc) {
  return { ok: 1, ten: 'Khách Giả', sdt: '0900000001', diem: 0, co_ho_so: true, don: [], don_con_nua: 0, so_don: 0, hang: null, anh: '', muc: { du: 5, tong: 5, thieu_qua: [] },
    ho_so: { ten: 'Khách Giả', sinh_nhat: { ngay: 1, thang: 1, nam: '' }, email: '', so_thich: [], dong_y_zalo: 1, anh_mau: '' }, vi: [], vi_cho: 0, qua: { mo: 0 }, tien_do: null, ma_tv: 'KL0', tu_nam: '2026', the_le: null, ho_chieu: hc };
}
var SS = { otp: 1, qua: { mo: 0 } };
function hc(co, them) {
  var ngay = []; for (var i = 0; i < co; i++) ngay.push('0' + (i % 9 + 1) + '/12/2026');
  return { cho: co >= 10 ? 1 : 0, duong: [Object.assign({ can: 10, co: co, ngay: ngay, qua: '1 Bánh Giả', anh: '', da_doi: 0, moi_dau: 100000, het: 0 }, them || {})] };
}
async function trang(h, them) {
  var t = await K.dungTrang(Object.assign({ san_sang: SS, toi: toi(h), cap_vi_tv: { ok: 1, moi: [] } }, them || {}), '');
  t.hc = t.tl.body.querySelectorAll('[data-ho-chieu]')[0];
  return t;
}
(async function () {
  var MON = [{ ma: 'M1', ten: 'Bánh Giả Một', sl: 1, anh: '/files/m1.jpg', het: 0 }, { ma: 'M2', ten: 'Bánh Giả Hai', sl: 2, anh: '/files/m2.jpg', het: 0 }, { ma: 'M3', ten: 'Bánh Giả Ba', sl: 1, anh: '', het: 1 }];
  var chonQua = function (co, them) { return Object.assign(hc(co, Object.assign({ tu_chon: 1, ct: 'KM1', vong: co >= 10 ? 1 : 0, mon: MON }, them || {})), { cho: 0 }); };
  var hop = function (t) { return t.tl.body.querySelectorAll('.hc-hop')[0]; };
  await ca('mười điểm dừng: đã tới là hành tinh ghi ngày, điểm kế tiếp nổi lên, còn lại là số; nói còn mấy dấu, quà gì, luật bao nhiêu tiền; chưa đủ thì không xin quà', async function () {
    var t = await trang(hc(7)), o = t.hc.querySelectorAll('li');
    bang('mười ô', o.map(chu), ['01/12', '02/12', '03/12', '04/12', '05/12', '06/12', '07/12', '8', '9', '10']);
    bang('đóng dấu, kế tiếp', [t.hc.querySelectorAll('.co').length, t.hc.querySelectorAll('.ke').map(chu)], [7, ['8']]);
    var c = chu(t.hc); bang('câu', ['7/10 hành tinh', 'Còn 3 hành tinh nữa để nhận 1 Bánh Giả.', 'Một hành tinh tương đương 100.000đ giá trị hoá đơn', 'Đã nhận'].map(function (x) { return c.indexOf(x) >= 0; }), [true, true, true, false]);
    bang('không xin quà', t.cac('cap_vi_tv').length, 0);
  });
  await ca('v1409 bill quầy vừa thu tiền: hành tinh hiện ngay, mờ, ghi Chờ; câu còn mấy hành tinh tính cả phần chờ; chưa xác nhận thì không có nút chọn quà', async function () {
    var t = await trang(chonQua(5, { cho_ghi: 2 })), c = chu(t.hc);
    bang('ô', [t.hc.querySelectorAll('.co').length, t.hc.querySelectorAll('.cho').map(chu), t.hc.querySelectorAll('.ke').map(chu)], [5, ['Chờ', 'Chờ'], ['8']]);
    bang('câu', ['7/10 hành tinh', 'Còn 3 hành tinh nữa để chọn 1 trong 3 món quà.', '2 hành tinh đang chờ xác nhận'].map(function (x) { return c.indexOf(x) >= 0; }), [true, true, true]);
    t = await trang(chonQua(8, { cho_ghi: 9 })); c = chu(t.hc);
    bang('đủ nhưng còn chờ', [t.hc.querySelectorAll('li').length, t.hc.querySelectorAll('.cho').length, c.indexOf('10/10 hành tinh') >= 0, c.indexOf('Quà sẽ mở khi các hành tinh được xác nhận.') >= 0, c.indexOf('Chọn quà') < 0, c.indexOf('được chọn 1 trong') < 0], [10, 2, true, true, true, true]);
    t.hc.querySelectorAll('.hc-dich')[0].onclick(); bang('hộp chỉ xem', [hop(t).querySelectorAll('.hc-nhan').length, chu(hop(t)).indexOf('Quà sẽ mở') >= 0], [0, true]);
    t = await trang(chonQua(5)); bang('máy chủ cũ không gửi cho_ghi', [t.hc.querySelectorAll('.cho').length, chu(t.hc).indexOf('chờ xác nhận') < 0], [0, true]);
  });
  await ca('13 hình hộ chiếu: Marketing thay được ở trình biên tập; để trống hay ảnh lạ thì về hình có sẵn', async function () {
    var m = (await import('../../../public/web_vue/banh/du-lieu.js')).ANH_O_MAC_DINH, khoa = Object.keys(m).filter(function (k) { return /^anh_hc_/.test(k); }).sort();
    var KHOA = ['anh_hc_bia'].concat([0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(function (i) { return 'anh_hc_hanh_tinh_' + i; }), 'anh_hc_sao', 'anh_hc_troi');
    bang('đủ ô', khoa, KHOA);
    var dang = async function (nhan) {
      var t = await trang(hc(10), { __nhan: nhan }), nen = function (c) { return String(t.hc.querySelectorAll(c)[0].style.backgroundImage).replace(/^url\("|"\)$/g, ''); };
      return [t.hc.querySelectorAll('.hc-bia')[0].src].concat(t.hc.querySelectorAll('li').map(function (o) { return o.querySelectorAll('img')[0]; }).map(function (a) { return a.src; }), nen('.hc-dich'), nen('.hc-ban'));
    };
    var san = KHOA.map(function (k) { return m[k]; }), moi = {}, la = {};
    KHOA.forEach(function (k, i) { moi[k] = '/files/hc-' + i + '.webp'; la[k] = i % 2 ? '/files/a.png") , url("x' : 'https://evil.example/a.png'; });
    bang('có sẵn, trùng bảng của trình biên tập', await dang({}), san);
    bang('đã thay', await dang(moi), KHOA.map(function (k) { return moi[k]; }));
    bang('ảnh lạ', await dang(la), san);
  });
  await ca('mọi hành tinh nằm trong bản đồ, không đè nhau, không đè ngôi sao đích, với 1 tới 30 dấu', async function () {
    for (var n = 1; n <= 30; n++) {
      var t = await trang(hc(0, { can: n })), hop = /viewBox="0 0 (\d+) (\d+)"/.exec(t.hc.querySelectorAll('.hc-ve')[0].innerHTML), H = +hop[2];
      var W = 0, p = t.hc.querySelectorAll('li').map(function (x) { W = parseFloat(x.style.width) * 3.6; return [parseFloat(x.style.left) * 3.6, parseFloat(x.style.top) * H / 100]; });
      bang('số ô ' + n, p.length, n); if (W < 33.9) throw new Error(n + ' dấu: hành tinh còn ' + W);
      p.concat([[284, 346, 30]]).forEach(function (a, i, ds) {
        if (!(a[0] >= W / 2 && a[0] <= 360 - W / 2 && a[1] >= W / 2 && a[1] <= H - W / 2)) throw new Error(n + ' dấu: điểm ' + (i + 1) + ' ra ngoài ' + a);
        ds.slice(0, i).forEach(function (b, k) { if (Math.hypot(a[0] - b[0], a[1] - b[1]) < W + (a[2] || 0) - 1) throw new Error(n + ' dấu: điểm ' + (i + 1) + ' đè điểm ' + (k + 1)); });
      });
    }
  });
  await ca('đủ hành tinh: trang tự xin quà một lần, khách không bấm gì; xong thì đi chuyến mới và ghi đã nhận', async function () {
    var da = 0, t = await trang(null, { toi: function () { return toi(da ? hc(2, { da_doi: 1 }) : hc(10)); }, cap_vi_tv: function () { da = 1; return { ok: 1, moi: [{ ma: 'QGIA02' }] }; } });
    bang('gọi một lần', t.cac('cap_vi_tv').length, 1);
    bang('chặng mới', [t.hc.querySelectorAll('.co').length, chu(t.hc).indexOf('Đã nhận 1 phần quà') >= 0], [2, true]);
  });
  await ca('ngôi sao đích không có ảnh món; bấm mới mở hộp có ảnh; chưa đủ hành tinh thì chỉ xem, không có nút nhận; bấm Đóng là gỡ hộp', async function () {
    var t = await trang(chonQua(7)), sao = t.hc.querySelectorAll('.hc-dich')[0];
    bang('trước khi bấm', [sao.querySelectorAll('img').length, chu(t.hc).indexOf('Bánh Giả') >= 0, !!hop(t), chu(t.hc).indexOf('Còn 3 hành tinh nữa để chọn 1 trong 3 món quà.') >= 0], [0, false, false, true]);
    sao.onclick(); var h = hop(t);
    bang('trong hộp: đủ ảnh và tên mọi món cùng lúc, ba cột', [h.querySelectorAll('img').map(function (a) { return a.src; }), h.querySelectorAll('.hc-m').map(chu), h.querySelectorAll('.hc-nhan').length, h.querySelectorAll('.hc-mon')[0].style.gridTemplateColumns], [['/files/m1.jpg', '/files/m2.jpg'], ['Bánh Giả Một', '2 Bánh Giả Hai', 'Bánh Giả BaTạm hết'], 0, 'repeat(3,minmax(0,1fr))']);
    h.querySelectorAll('.hc-dong')[0].onclick(); bang('đóng', !!hop(t), false);
  });
  await ca('đủ hành tinh: không tự xin quà; chọn một món, đổi ý được, bấm Nhận quà mới gửi đúng món và đúng chuyến; món hết không chọn được; lỗi thì hộp còn nguyên và nói rõ', async function () {
    var da = 0, lan = 0, t = await trang(null, { toi: function () { return toi(da ? chonQua(0, { da_doi: 1 }) : chonQua(10)); },
      'ho_chieu.chon_qua': function () { lan++; if (lan === 1) return { ok: 0, ly_do: 'qua_mon_het' }; da = 1; return { ok: 1, ma: 'QGIA04', qua: '1 Bánh Giả Một' }; } });
    bang('không tự xin', t.cac('cap_vi_tv').length, 0);
    var mo = t.hc.querySelectorAll('.hc-chu')[0].querySelectorAll('button')[0]; bang('nút', chu(mo), 'Chọn quà'); mo.onclick();
    var h = hop(t), m = h.querySelectorAll('.hc-m'), nhan = h.querySelectorAll('.hc-nhan')[0];
    bang('chưa chọn', [nhan.disabled, m.map(function (x) { return !!x.disabled; })], [true, [false, false, true]]);
    m[1].onclick(); m[0].onclick(); bang('chỉ một món được chọn', [m.slice(0, 2).map(function (x) { return x.getAttribute('aria-pressed'); }), nhan.disabled], [['true', 'false'], false]);
    await nhan.onclick(); bang('món vừa hết', [chu(h.querySelectorAll('.hc-loi')[0]), !!hop(t), nhan.disabled], ['Món quà này vừa hết. Quý khách vui lòng chọn món khác.', true, false]);
    await nhan.onclick();
    bang('gửi', t.cac('ho_chieu.chon_qua').map(function (x) { return x.a; }), [{ ct: 'KM1', mon: 'M1', vong: 1 }, { ct: 'KM1', mon: 'M1', vong: 1 }]);
    t.hc = t.tl.body.querySelectorAll('[data-ho-chieu]')[0];
    bang('xong', [!!hop(t), chu(t.hc).indexOf('0/10 hành tinh') >= 0, chu(t.tl.body).indexOf('Quà 1 Bánh Giả Một đã vào Ví của Quý khách.') >= 0], [false, true, true]);
  });
  await ca('hết quà: nói thẳng, không hứa tiếp, không ô nào mời đi tiếp', async function () {
    var t = await trang(hc(4, { het: 1, da_doi: 1 })), c = chu(t.hc);
    bang('câu', [c.indexOf('Chương trình đã phát hết quà.') >= 0, c.indexOf('nữa để nhận') < 0, t.hc.querySelectorAll('.ke').length], [true, true, 0]);
  });
  await ca('tên Le Passeport Vagabond là cụm chữ có tên đọc được, trên vé quà của hộ chiếu, và bìa hộ chiếu cũng có tên', async function () {
    var d = toi(hc(2)); d.vi = [{ ma: 'QGIA03', ten: 'Quà giả', hieu: 'passeport', trang_thai: 'dung_duoc', han: '30/01/2027', uu_dai: '', mon: [{ ten: 'Khăn Giả', sl: 1, anh: '' }], chon: 0 }];
    var t = await trang(null, { toi: d }), n = t.tl.body.querySelectorAll('.ten-ct').map(function (x) { return x.getAttribute('aria-label'); });
    bang('tên', [n, t.tl.body.querySelectorAll('.hc-bia').map(function (x) { return x.alt; })], [['Le Passeport Vagabond'], ['Le Passeport Vagabond']]);
  });
  await ca('chưa có chương trình hay khách đối chứng: không có khối hộ chiếu, ví như cũ', async function () {
    var t = await trang(null);
    bang('không khối', [t.hc === undefined, t.cac('cap_vi_tv').length], [true, 0]);
  });
  await ca('phiếu chương trình: khai nhiều món thì nói khách chọn 1, khai một món thì chỉ cách thêm', async function () {
    var g = { console: console, document: domGia.taiLieuGia(), setTimeout: setTimeout, clearTimeout: clearTimeout }; g.window = g; g.h = g.money = String;
    vm.createContext(g); vm.runInContext(fs.readFileSync(path.join(BEP, '13-khuyen-mai.js'), 'utf8'), g); g.posChipNut = function () { return ''; };
    var x = function (n) { return g.kmHtmlHc({ hc_che_do: 'Tu chay', dong_mon: MON.slice(0, n) }); };
    bang('câu', [x(3).indexOf('Khách tự chọn 1 trong 3 món') >= 0, x(1).indexOf('Khách tự chọn 1') >= 0, x(1).indexOf('thêm từ 2 tới 6 món') >= 0], [true, false, true]);
  });
  await ca('phiếu chương trình: tắt thì gọn; mở thì đủ ô, ngân sách chung chỉ một ô; hai mục không cùng mở', async function () {
    var g = { console: console, document: domGia.taiLieuGia(), setTimeout: setTimeout, clearTimeout: clearTimeout }; g.window = g; g.h = g.money = String;
    vm.createContext(g); vm.runInContext(fs.readFileSync(path.join(BEP, '13-khuyen-mai.js'), 'utf8'), g);
    g.posChipNut = function (t, n, b) { return '[' + (b ? '*' : '') + n + ']'; };
    bang('tắt', [/\[\*Tắt\]/.test(g.kmHtmlHc({})), /kmHcMoc|kmQrNs/.test(g.kmHtmlHc({}))], [true, false]);
    var x = g.kmHtmlHc({ hc_che_do: 'Mo phong', hc_moc: 0, qr_doi_chung: 0, name: 'KM1' }) + g.kmHtmlQr({ qr_che_do: 'Tat' });
    bang('đủ ô, mỗi ô một lần', ['kmHcMoc', 'kmHcTien', 'kmHcTu', 'kmQrNs', 'kmQrHan', 'kmQrDc', 'kmQrSo'].map(function (i) { return x.split('id="' + i + '"').length - 1; }), [1, 1, 1, 1, 1, 1, 1]);
    bang('chưa khai thì gợi ý sẵn 100.000 và 10', [/id="kmHcTien"[^>]*value="100[.]?000"/.test(x), /id="kmHcMoc"[^>]*value="10"/.test(g.kmHtmlHc({ hc_che_do: 'Mo phong' }))], [true, true]);
    bang('số 0 giữ nguyên', (x.match(/id="(kmHcMoc|kmQrDc)"[^>]*value="0"/g) || []).length, 2);
  });
  process.exit(hong ? 1 : 0);
})();
