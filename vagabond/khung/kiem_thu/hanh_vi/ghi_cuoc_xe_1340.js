/* Ca kiểm HÀNH VI v1360: ghi cuốc xe đặt ở app của hãng (anh Việt 01/01/2027).
 *
 * Nạp THẬT scrVdCuoc từ 12-van-don.js vào DOM giả, máy chủ giả chỉ ghi lời gọi. Luật chia cước, dò địa chỉ,
 * khoá và quyền nằm ở máy chủ: thu_cuoc_ngoai_1340.py và ca bench thu_cuoc_ngoai_1340.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/ghi_cuoc_xe_1340.js
 */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
var NEN = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8'), VD = fs.readFileSync(path.join(BEP, '12-van-don.js'), 'utf8');
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Không thấy hàm ' + ten);
  for (var j = src.indexOf('{', dau), sau = 0; j < src.length; j++) { if (src[j] === '{') sau++; else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1); }
}
function khoi(dau, cuoi) { var i = VD.indexOf(dau), j = VD.indexOf(cuoi, i); if (i < 0 || j < 0) throw new Error('Không thấy ' + dau); return VD.slice(i, j); }
var MA = ['h', 'money', 'num'].map(function (t) { return layHam(NEN, t); }).join('\n') + VD.match(/var VD_PHU_NGOAI = .*/)[0] + layHam(VD, 'vdCxDiem') + layHam(VD, 'vdLaBookApp') +
  layHam(VD, 'vdDiemNgan') + layHam(VD, 'vdXeQuaLink') + layHam(VD, 'vdTaiXe') + layHam(VD, 'vdDongTaiXe') + khoi('/* ---------- Ghi cuốc xe đặt ở app của hãng', '/* Mot o, hai viec khac nhau: AI CHO');
function don(i, them) { return Object.assign({ name: 'VD-' + i, ma: 'D' + i, khach: 'Khách Mẫu ' + i, dia_chi: i + ' Đường Giả', sdt: '090000000' + i, gio: '14h', tt: 'Chờ giao', ai: '', khoa: 0, cuoc: '', km: 0, phi: 0, thay: { kenh: '', shipper: 'k' + i } }, them || {}); }
function napMan(them) {
  var tai = dg.taiLieuGia(), khung = new dg.ElementGia('div'), m = { goi: [], tin: [], toast: [], hoi: [], sheet: [], den: [], traLoi: [], doc: null, dongY: true };
  khung.parentNode = tai.body; tai.body.children.push(khung);
  var mo = Object.assign({ don: [don(1), don(2), don(3), don(4, { khoa: 1 })], diem: [{ ma: 'SALES', ngan: '307/1', dia_chi: '1 Bếp Giả' }, { ma: 'TCV', ngan: '9TCV', dia_chi: '2 Quầy Giả' }], dau: 'DAU-LUC-MO', kenh: '', goi_tu_app: 0, cuoc: null, phi_cu: 0, diem_lay: 'SALES' }, them || {});
  var g = { document: tai, console: console, Math: Math, JSON: JSON, String: String, Number: Number, Object: Object, Promise: Promise, vtDiem: mo.diem,
    vgbManNay: function () { return function () { return true; }; },
    frame: function (t, html, o) { khung.innerHTML = html + ((o && o.footer) || ''); khung._nghe = {}; m.opt = o; return khung; },
    api: function (d, ts) { m.goi.push([d, ts]); if (/doc_link$/.test(d)) return Promise.resolve(m.link); if (/\.mo$/.test(d)) return Promise.resolve(JSON.parse(JSON.stringify(mo))); return m.doc instanceof Error ? Promise.reject(m.doc) : Promise.resolve(JSON.parse(JSON.stringify(m.doc))); },
    vdGoiThay: function (d, ts, thay) { m.goi.push([d, Object.assign({}, ts, { du: JSON.parse(ts.du) }), JSON.parse(JSON.stringify(thay))]); return Promise.resolve(m.traLoi.length ? m.traLoi.shift() : { ok: 1, so_don: 1, don: [] }); },
    vdChupAnh: function (cb, nguon, canh) { m.canh = canh; m.xong = cb('BLOB'); }, vdUpload: function (b, dt, n, o) { m.goi.push(['tai', [dt, n, o]]); return Promise.resolve('/private/files/anh' + m.goi.length + '.jpg'); },
    sheet: function (t, ds, c, cb) { m.sheet.push({ t: t, ds: ds, cb: cb }); }, confirmSheet: function (t, n) { m.hoi.push(n); return Promise.resolve(m.dongY); },
    go: function (f) { return f(); }, scrVdView: function (n) { m.den.push(['xem', n]); }, scrVdGoiXe: function (n, k) { m.den.push(['goi', k]); },
    busy: function () {}, toast: function (x) { m.toast.push(x); }, baoTin: function (x) { m.tin.push(x); }, errMsg: function (e) { return e.message; }, isSales: function () { return true; }, SD: { dk: '', loai: '' }, window: { addEventListener: function (l, f) { m[l] = f; } }, navigator: { clipboard: { readText: function () { m.soDoc = (m.soDoc || 0) + 1; return m.khay instanceof Error ? Promise.reject(m.khay) : Promise.resolve(m.khay || ''); }, writeText: function (x) { m.khay = x; return Promise.resolve(); } }, permissions: { query: function () { return Promise.resolve({ state: m.quyen || 'prompt' }); } } }, oTep: function (o) { return '<i ' + (o.go || '') + '></i>'; }, rndXemAnh: function () {} };
  vm.runInNewContext(MA, g);
  m.g = g; m.khung = khung; m.may = mo;
  m.chu = function () { var f = function (e) { return (e._chu || '') + (e.children || []).map(f).join(''); }; return f(khung); };
  m.bam = async function (sel) { var e = khung.querySelectorAll(sel)[0]; if (!e) throw new Error('Không thấy ' + sel); e.dispatchEvent(dg.suKien('click', {}, e)); await nghi(); };
  m.go = function (id, v) { tai.getElementById(id).value = v; };
  m.o = function (id) { return tai.getElementById(id).value; };
  m.luu = async function () { await tai.getElementById('cxLuu').onclick(); await nghi(); };
  m.ghi = function () { return m.goi.filter(function (x) { return /\.luu$/.test(x[0]); }); };
  m.mo = async function (kenh) { await g.scrVdCuoc('VD-1', kenh); await nghi(); };
  return m;
}
function nghi() { return new Promise(function (r) { setTimeout(r, 4); }); }
var dat = 0, hong = 0;
function la(a, b, c) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error((c || '') + ' được ' + x + ', mong ' + y); }
async function ca(ten, f) { try { await f(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); } }
var ANH = { hang: 'GreenSM', ma: 'GIA0001', ma_giam: 'TEST10', giam: 15000, tra: 70000, da_huy: 0, diem_lay: 'TCV',
  diem: [{ dia_chi: '1 Đường Giả', km: 2, don: ['VD-1'], gan: [] }, { dia_chi: '2 Đường Giả', km: 3, don: ['VD-2'], gan: [] }, { dia_chi: 'Số lạ', ten: 'Người lạ', km: 4, don: [], gan: ['VD-3'] }] };

(async function () {
  await ca('chụp ảnh cuốc ba điểm: điền đủ ô, tự ghép đơn, điểm lạ để nhân viên chọn, lưu gửi đúng km từng đơn', async function () {
    var m = napMan(); m.doc = ANH; await m.mo('BE');
    la(m.khung.querySelectorAll('[data-cxhang][aria-pressed="true"]').map(function (x) { return x.getAttribute('data-cxhang'); }), ['BE'], 'hãng chọn ở bước phân công');
    await m.bam('[data-cxchup]'); await nghi();
    la(m.canh, 2200, 'ảnh giữ đủ nét để đọc mã');
    la(m.goi.filter(function (x) { return x[0] === 'tai'; })[0][1], ['Van Don', 'VD-1', 'anh_cuoc']);
    la([m.o('cxMa'), m.o('cxTra'), m.o('cxGiam'), m.o('cxMaGiam')], ['GIA0001', '70000', '15000', 'TEST10']);
    la(m.khung.querySelectorAll('[data-cxdon]').map(function (x) { return x.getAttribute('data-cxdon'); }), ['VD-1', 'VD-2']);
    la(m.ghi().length, 0, 'đọc ảnh không tự lưu');
    await m.bam('[data-cxchon]');
    la(m.sheet[0].ds.map(function (x) { return x.value; }), ['VD-3'], 'đơn đã đối soát và đơn đã chọn không mời');
    m.sheet[0].cb(m.sheet[0].ds[0]);
    await m.luu();
    la(m.ghi()[0][1].du, { dau: 'DAU-LUC-MO', kenh: 'GreenSM', ma: 'GIA0001', ma_giam: 'TEST10', link: '', tra: '70000', giam: '15000', diem_lay: 'TCV', anh: ['/private/files/anh2.jpg'], don: [{ name: 'VD-1', km: 2 }, { name: 'VD-2', km: 3 }, { name: 'VD-3', km: 4 }], dong_y: [] });
    la(Object.keys(m.ghi()[0][2]), ['VD-1', 'VD-2', 'VD-3'], 'kèm trạng thái đơn theo màn để bắt hai người cùng sửa');
    la(m.hoi.length, 0); la(m.den, [['xem', 'VD-1']]);
  });
  await ca('ảnh thiếu mã giảm giá thì giữ chữ đã gõ; đọc hỏng thì vẫn gõ tay và lưu được, ảnh còn nguyên', async function () {
    var m = napMan(); await m.mo('Grab'); m.go('cxMaGiam', 'TUGO'); m.go('cxMa', 'CU1');
    m.khung.dispatchEvent(dg.suKien('input', {}, m.khung));
    m.doc = { hang: '', ma: '', ma_giam: '', giam: null, tra: 0, da_huy: 0, diem_lay: '', diem: [] };
    await m.bam('[data-cxchup]'); await nghi();
    la([m.o('cxMaGiam'), m.o('cxMa'), m.o('cxTra')], ['TUGO', 'CU1', '0'], 'cước 0 đ trên ảnh là số thật');
    m.doc = new Error('Ảnh mờ quá'); await m.bam('[data-cxchup]'); await nghi();
    if (m.chu().indexOf('Ảnh mờ quá') < 0) throw new Error('không báo lỗi đọc ảnh');
    await m.luu(); la([m.ghi()[0][1].du.kenh, m.ghi()[0][1].du.anh.length, m.ghi()[0][1].du.tra], ['Grab', 2, '0']);
  });
  await ca('máy chủ hỏi lại (mã đã có ở đơn khác): đồng ý thì gửi kèm câu đã trả lời, không đồng ý thì không ghi thêm', async function () {
    var m = napMan(); await m.mo('BE'); m.go('cxMa', 'GIA2'); m.go('cxTra', '50000');
    m.traLoi = [{ hoi: [{ k: 'gop', cau: 'Mã đã ghi ở đơn D9. Gộp?' }] }, { ok: 1, so_don: 2, don: [{ ma: 'D1', phi: 25000 }, { ma: 'D9', phi: 25000 }] }];
    await m.luu(); la(m.ghi().map(function (x) { return x[1].du.dong_y; }), [[], ['gop']]); la(/D1 25.000 đ, D9 25.000 đ/.test(m.toast[0]), true);
    var k = napMan(); await k.mo('BE'); k.go('cxMa', 'GIA2'); k.go('cxTra', '50000'); k.dongY = false; k.traLoi = [{ hoi: [{ k: 'gop', cau: 'x' }] }];
    await k.luu(); la([k.ghi().length, k.den.length, k.o('cxMa')], [1, 0, 'GIA2']);
  });
  await ca('màn vẽ lại khi máy chủ đã đổi: vẫn gửi dấu và trạng thái đơn lúc người này mở, để máy chủ biết mà hỏi', async function () {
    var m = napMan(); await m.mo('BE'); m.g.SD.dk = 'x'; m.g.SD.loai = 'cuoc_xe'; m.go('cxMa', 'GIA5'); m.go('cxTra', '1');
    m.khung.dispatchEvent(dg.suKien('input', {}, m.khung));
    m.may.dau = 'DAU-MOI'; m.may.don[0].thay = { kenh: 'BE', shipper: 'nguoi khac' }; await m.mo('BE'); la(m.o('cxMa'), 'GIA5');
    await m.luu(); la([m.ghi()[0][1].du.dau, m.ghi()[0][2]['VD-1'].shipper], ['DAU-LUC-MO', 'k1']);
  });
  await ca('thiếu mã, thiếu cước: nhắc một lần rồi cho lưu, không chặn; chưa chọn hãng thì báo', async function () {
    var m = napMan(); await m.mo('BE'); await m.luu();
    la(m.hoi.length, 1); la(/Chưa có mã cuốc/.test(m.hoi[0]) && /Chưa có cước/.test(m.hoi[0]), true); la(m.ghi().length, 1);
    var k = napMan(); await k.mo(''); await k.luu(); la([k.tin.length, k.ghi().length], [1, 0]);
  });
  await ca('mở lại cuốc đã ghi: hiện đúng cái đã lưu, bỏ bớt đơn được, không bỏ được đơn đang mở; cước cũ gõ tay tự điền', async function () {
    var m = napMan({ kenh: 'BE', don: [don(1, { km: 2 }), don(2, { km: 3 }), don(3)], cuoc: { nhom: 'CX-1', ma: 'GIA3', ma_giam: '', giam: 0, tra: 0, don: ['VD-1', 'VD-2'], anh: ['/a.jpg'] } });
    await m.mo('BE'); la([m.o('cxMa'), m.o('cxTra')], ['GIA3', '0']); la(m.khung.querySelectorAll('[data-cxbo]').length, 1);
    await m.bam('[data-cxbo="VD-2"]'); await m.luu(); la(m.ghi()[0][1].du.don, [{ name: 'VD-1', km: 2 }]);
    var c = napMan({ kenh: 'BE', phi_cu: 45000 }); await c.mo('BE'); la(c.o('cxTra'), '45000');
  });
  await ca('dán câu chia sẻ: lấy link, điền hãng và mã; lưu gửi link; link lạ thì nhắc; mã đã gõ không bị đè', async function () {
    var m = napMan(); await m.mo(''); m.link = { link: 'https://gia.be.com.vn/t/1', hang: 'BE', ma: 'GIA778899' };
    m.go('cxLink', 'Xem chuyến: https://gia.be.com.vn/t/1'); await m.g.document.getElementById('cxLink').onchange(); await nghi();
    la([m.o('cxLink'), m.o('cxMa')], ['https://gia.be.com.vn/t/1', 'GIA778899']); m.go('cxTra', '1000'); await m.luu();
    la([m.ghi()[0][1].du.link, m.ghi()[0][1].du.kenh], ['https://gia.be.com.vn/t/1', 'BE']);
    var k = napMan(); await k.mo('Grab'); k.link = { link: 'https://la.example/x', hang: '', ma: 'KHAC123' }; k.go('cxMa', 'TUGO1'); k.go('cxLink', 'https://la.example/x');
    await k.g.document.getElementById('cxLink').onchange(); await nghi(); la([k.o('cxMa'), /Kiểm lại trước khi lưu/.test(k.chu())], ['TUGO1', true]);
  });
  await ca('dán link GreenSM: máy chủ đọc được chuyến thì điền mã, cước, đơn đi chung; giữ mã giảm giá đã gõ; link của đơn khác thì KHÔNG điền', async function () {
    var L = 'https://gia.greensm.com/a', cuoc = { hang: 'GreenSM', ma: 'GIA0009', ma_giam: '', giam: null, tra: 0, da_huy: 0, diem_lay: 'TCV', diem: [{ dia_chi: '1 Đường Giả', km: 1, don: ['VD-1'], gan: [] }, { dia_chi: '2 Đường Giả', km: 3, don: ['VD-2'], gan: [] }] };
    var dan = async function (sua) { var m = napMan(); await m.mo('GreenSM'); m.go('cxMaGiam', 'GIAM5'); m.khay = L; m.link = Object.assign({ link: L, hang: 'GreenSM', ma: '', trung: [], cuoc: cuoc }, sua); await m.bam('[data-cxdan]'); return m; };
    var m = await dan(); la([m.o('cxMa'), m.o('cxTra'), m.o('cxMaGiam')], ['GIA0009', '0', 'GIAM5']);
    la([/không cần chụp màn hình/.test(m.chu()), /cước 0 đ, 2 điểm giao/.test(m.chu())], [true, true]);
    await m.luu(); la(m.ghi()[0][1].du.don, [{ name: 'VD-1', km: 1 }, { name: 'VD-2', km: 3 }]); la([m.ghi()[0][1].du.diem_lay, m.ghi()[0][1].du.link, m.hoi.length], ['TCV', L, 0]);
    var k = await dan({ trung: ['D9'] }); la([k.o('cxMa'), /đang gắn cho đơn D9/.test(k.chu())], ['', true], 'link đơn khác');
    var n = await dan({ cuoc: null }); la([n.o('cxMa'), /chụp màn hình cuốc xe rồi đưa vào/.test(n.chu()), /chỉ xem được khi xe đang chạy/.test(n.chu()), /chỉ xem được khi/.test(m.chu())], ['', true, true, false], 'link hết hạn thì nói rõ, vẫn mời chụp');
    var t = napMan(); await t.mo('GreenSM'); t.link = { link: L, hang: 'GreenSM', ma: '', trung: [], cuoc: Object.assign({}, cuoc, { tra: null }) }; t.go('cxTra', '5000'); t.khay = L; await t.bam('[data-cxdan]');
    la([t.o('cxTra'), /không cần chụp/.test(t.chu())], ['5000', true], 'link không có cước thì giữ số đã gõ');
  });
  await ca('trang đặt xe của hãng: Grab, Lalamove có nút mở đúng trang, hãng khác không có; chép địa chỉ, số điện thoại đúng đơn', async function () {
    var m = napMan(), web = function () { return m.khung.querySelectorAll('[data-cxweb]').map(function (x) { return x.getAttribute('href'); }); };
    await m.mo('Grab'); la(web(), ['https://express.grab.com/']); await m.bam('[data-cxhang="Lalamove"]'); la(web(), ['https://web.lalamove.com/']);
    await m.bam('[data-cxhang="GreenSM"]'); la(web(), []); await m.bam('[data-cxchep="sdt"]'); la(m.khay, '0900000001'); await m.bam('[data-cxchep="dia_chi"]'); la(m.khay, '1 Đường Giả');
  });
  await ca('bấm Dán link vừa chép: lấy link; khay không có link hay không được đọc thì báo và không đổi phiếu', async function () {
    var m = napMan(); await m.mo('Grab'); m.khay = 'so dien thoai'; await m.bam('[data-cxdan]'); la([m.tin.length, m.o('cxLink')], [1, '']);
    m.khay = new Error('chan'); await m.bam('[data-cxdan]'); la([/Giữ vào ô link/.test(m.tin[1]), m.o('cxLink')], [true, '']);
    m.khay = 'Theo dõi chuyến\n https://gia.grab.com/1'; m.link = { link: 'https://gia.grab.com/1', hang: 'Grab', ma: '', trung: ['D9'] }; await m.bam('[data-cxdan]');
    la([m.o('cxLink'), /đang gắn cho đơn D9/.test(m.chu())], ['https://gia.grab.com/1', true], 'link của đơn khác thì nhắc');
  });
  await ca('quay lại từ trang Grab: tự lấy link mới; KHÔNG tự lấy khi chưa cho phép, link cũ, link hãng khác, link đã gắn đơn khác, ô đã có link, chưa bấm mở trang', async function () {
    var thu = async function (sua) {
      var m = napMan(); await m.mo('Grab'); m.quyen = 'granted'; m.khay = 'cu'; m.link = { link: 'https://gia.grab.com/2', hang: 'Grab', ma: 'GIA22', trung: [] }; sua = sua || {};
      if (sua.truoc) sua.truoc(m); if (!sua.khongMo) await m.bam('[data-cxweb]'); if (!sua.cu) m.khay = 'https://gia.grab.com/2'; if (sua.sau) sua.sau(m);
      await m.focus(); await nghi(); return m;
    };
    var m = await thu(); la([m.o('cxLink'), m.o('cxMa'), m.toast.length], ['https://gia.grab.com/2', 'GIA22', 1]);
    var k = await thu({ truoc: function (x) { x.quyen = 'prompt'; } }); la([k.o('cxLink'), k.soDoc || 0], ['', 0], 'chưa cho phép thì không đọc khay');
    var ds = { 'link cũ': { cu: 1, truoc: function (x) { x.khay = 'https://gia.grab.com/2'; } }, 'hãng khác': { sau: function (x) { x.link.hang = 'BE'; } }, 'đơn khác': { sau: function (x) { x.link.trung = ['D9']; } }, 'chưa mở trang': { khongMo: 1 } };
    for (var t in ds) la((await thu(ds[t])).o('cxLink'), '', t);
    var d = await thu({ sau: function (x) { x.go('cxLink', 'https://tu.go/1'); x.khung.dispatchEvent(dg.suKien('input', {}, x.khung)); } }); la(d.o('cxLink'), 'https://tu.go/1');
  });
  var NHAM = { hang: 'GreenSM', ma: 'GIA0022', ma_giam: '', giam: null, tra: 29000, da_huy: 0, diem_lay: 'TCV', diem: [{ dia_chi: '2 Đường Giả', km: 3, don: ['VD-2'], gan: [] }], lac: ['VD-2'] };
  await ca('v1364 dán link của khách khác: báo đỏ đúng khách, KHÔNG điền gì vào đơn đang mở; bấm Chuyển thì link, mã, cước sang đúng đơn và đơn cũ sạch', async function () {
    var L = 'https://gia.greensm.com/b', m = napMan(); await m.mo('GreenSM'); m.khay = L; m.link = { link: L, hang: 'GreenSM', ma: '', trung: [], cuoc: NHAM }; await m.bam('[data-cxdan]');
    la([m.o('cxMa'), m.o('cxTra'), m.khung.querySelectorAll('[data-cxdon]').length], ['', '', 1], 'chưa điền');
    la([/Nhầm khách/.test(m.chu()), ['Link này giao tới', 'Khách Mẫu 2', '0900000002', '2 Đường Giả', 'Khớp đơn D2', 'Đơn đang mở D1', 'Khách Mẫu 1'].every(function (x) { return m.chu().indexOf(x) >= 0; }), /Chuyển sang đơn D2/.test(m.chu())], [true, true, true]);
    m.dongY = false; await m.luu(); la([m.ghi().length, m.hoi.length, /giao cho Khách Mẫu 2, 2 Đường Giả, không phải đơn đang mở/.test(m.hoi[0])], [0, 1, true], 'lưu thì hỏi lại, một hộp');
    m.dongY = true; m.hoi.length = 0; await m.bam('[data-cxchuyen]');
    la([m.o('cxLink'), m.o('cxMa'), m.o('cxTra'), m.khung.querySelectorAll('[data-cxsoi="do"]').length], [L, 'GIA0022', '29000', 0]);
    await m.luu(); la([m.ghi()[0][1].name, m.ghi()[0][1].du.don, m.ghi()[0][1].du.link, m.hoi.length], ['VD-2', [{ name: 'VD-2', km: 3 }], L, 0]);
    await m.mo('GreenSM'); la([m.o('cxLink'), m.o('cxMa')], ['', ''], 'mở lại đơn cũ: không còn link nhầm');
  });
  await ca('v1364 chụp nhầm ảnh cuốc của khách khác cũng báo, chuyển mang cả ảnh; người bấm Đúng là xe chở đơn này thì điền như đi chung', async function () {
    var m = napMan(); m.doc = NHAM; await m.mo('BE'); await m.bam('[data-cxchup]'); await nghi();
    la([m.o('cxMa'), m.khung.querySelectorAll('[data-cxsoi="do"]').length, /Đã đọc ảnh/.test(m.chu())], ['', 1, false]);
    await m.bam('[data-cxchuyen]'); await m.luu(); la([m.ghi()[0][1].name, m.ghi()[0][1].du.anh.length, m.ghi()[0][1].du.link], ['VD-2', 1, '']);
    var k = napMan(); k.doc = NHAM; await k.mo('BE'); await k.bam('[data-cxchup]'); await nghi(); await k.bam('[data-cxvan]'); await k.luu();
    la([k.ghi()[0][1].name, k.ghi()[0][1].du.ma, k.ghi()[0][1].du.don.length, k.hoi.length], ['VD-1', 'GIA0022', 2, 0]);
  });
  await ca('v1364 mất mạng lúc mở đơn đích: mở lại đơn đó thì link, mã còn nguyên', async function () {
    var m = napMan(); await m.mo('BE'); m.doc = NHAM; await m.bam('[data-cxchup]'); await nghi(); var api = m.g.api; m.g.api = function () { return Promise.reject(new Error('mất mạng')); };
    await m.bam('[data-cxchuyen]'); la(/mất mạng/.test(m.chu()), true); m.g.api = api; await m.g.scrVdCuoc('VD-2', 'BE'); await nghi(); la(m.o('cxMa'), 'GIA0022');
  });
  await ca('v1364 đơn đúng đã ghi cuốc khác: chuyển sang thì báo sẽ thay, chưa lưu gì', async function () {
    var m = napMan(); await m.mo('BE'); m.doc = NHAM; await m.bam('[data-cxchup]'); await nghi();
    m.may.cuoc = { nhom: 'CX-9', ma: 'GIACU', ma_giam: '', giam: 0, tra: 1000, don: ['VD-2'], anh: [], link: '' };
    await m.bam('[data-cxchuyen]'); la([/đã ghi cuốc GIACU/.test(m.chu()), m.ghi().length], [true, 0]);
    var k = napMan(); await k.mo('BE'); k.doc = NHAM; await k.bam('[data-cxchup]'); await nghi();
    k.may.cuoc = { nhom: 'CX-9', ma: 'GIACU', ma_giam: 'CU10', giam: 9000, tra: 90000, don: ['VD-2', 'VD-3'], anh: ['/cu.jpg'], link: 'https://gia.greensm.com/cu' };
    await k.bam('[data-cxchuyen]'); la(/đi chung vẫn ở cuốc cũ/.test(k.chu()), true); await k.luu(); var d = k.ghi()[0][1].du;
    la([d.don, d.ma, d.ma_giam, d.giam, d.tra, d.link, d.anh.length, d.cuoc_moi], [[{ name: 'VD-2', km: 3 }], 'GIA0022', '', '', '29000', '', 1, 1], 'không lẫn cuốc cũ');
    var q = napMan(); await q.mo('BE'); q.doc = NHAM; await q.bam('[data-cxchup]'); await nghi(); q.may.cuoc = Object.assign({}, k.may.cuoc, { ma: 'gia-0022' });
    await q.bam('[data-cxchuyen]'); await q.luu(); la([q.ghi()[0][1].du.don.length, q.ghi()[0][1].du.cuoc_moi || 0, q.ghi()[0][1].du.link, q.ghi()[0][1].du.anh.length], [2, 0, 'https://gia.greensm.com/cu', 2], 'cùng cuốc, mã khác dấu gạch: giữ đơn đi chung');
  });
  await ca('v1364 link máy không đọc được: lưu thì hỏi lại đúng tên khách một lần; link đọc được, link đã lưu từ trước, hay không có link thì KHÔNG hỏi', async function () {
    var L = 'https://gia.be.com.vn/t/9', m = napMan(); await m.mo('BE'); m.khay = L; m.link = { link: L, hang: 'BE', ma: 'GIA778899', trung: [], cuoc: null }; await m.bam('[data-cxdan]'); m.go('cxTra', '1000');
    m.dongY = false; await m.luu(); la([m.ghi().length, m.hoi.length, /Khách Mẫu 1, 1 Đường Giả/.test(m.hoi[0])], [0, 1, true]);
    m.dongY = true; await m.luu(); la([m.ghi().length, m.hoi.length], [1, 2]);
    var k = napMan({ kenh: 'BE', cuoc: { nhom: 'CX-1', ma: 'GIA3', ma_giam: '', giam: 0, tra: 5, don: ['VD-1'], anh: [], link: L } }); await k.mo('BE'); await k.luu(); la([k.ghi().length, k.hoi.length], [1, 0], 'link cũ');
    var n = napMan(); await n.mo('BE'); n.go('cxMa', 'GIA4'); n.go('cxTra', '5'); await n.luu(); la([n.ghi().length, n.hoi.length], [1, 0], 'không link');
  });
  await ca('v1364 khung dưới ô link: mỗi trường hợp một màu, nói rõ giao cho ai; chỉ hỏi lại lúc lưu khi thật sự đáng ngờ', async function () {
    var L = 'https://gia.greensm.com/c', P = function (i, t) { return Object.assign({ dia_chi: i + ' Đường Giả', ten: 'Người ' + i, km: 1, don: ['VD-' + i], gan: [] }, t); };
    var thu = async function (diem, kq, truoc) { var m = napMan(); await m.mo('GreenSM'); m.khay = L; m.link = Object.assign({ link: L, hang: 'GreenSM', ma: '', trung: [], cuoc: diem && Object.assign({}, NHAM, { lac: [], diem: diem }) }, kq); await m.bam('[data-cxdan]');
      if (truoc) await truoc(m); var k = m.khung.querySelectorAll('[data-cxsoi]')[0], chu = m.chu(); if (!m.o('cxMa')) m.go('cxMa', 'G1'); if (!m.o('cxTra')) m.go('cxTra', '1'); await m.luu(); return [k && k.getAttribute('data-cxsoi'), m.hoi.length, chu]; };
    var xem = function (r, mau, hoi, mong, ten) { la(r.slice(0, 2), [mau, hoi], ten); mong.source.split(/\.\*| · /).forEach(function (x) { if (r[2].indexOf(x) < 0) throw new Error(ten + ': thiếu chữ ' + x); }); };
    xem(await thu([P(1)]), 'xanh', 0, /Đúng link của đơn này.*Người 1 · 0900000001.*Khớp đơn D1/, 'đúng đơn');
    xem(await thu([P(1), P(2)]), 'xanh', 0, /cuốc có 2 điểm giao.*điểm 2.*Khớp đơn D2/, 'đi chung');
    xem(await thu([P(1, { dia_chi: '1 Đường Gia', khac: 1, hoi: 0 })]), 'vang', 0, /Gần đúng.*1 Đường Gia.*Đơn đang mở D1.*1 Đường Giả/, 'viết khác chút');
    xem(await thu([P(1, { dia_chi: '77 Xa Lạ', khac: 1, hoi: 1, gan: ['VD-3'] })]), 'vang', 1, /Có thể nhầm link.*Gần giống đơn D3/, 'địa chỉ lạ');
    xem(await thu([P(2), { dia_chi: '88 Lạ', ten: 'Lạ', km: 1, don: [], gan: [] }]), 'vang', 1, /Chưa thấy điểm nào của đơn đang mở.*Chưa khớp đơn nào/, 'nhiều điểm, không có mình');
    xem(await thu(null), 'xam', 1, /Máy chưa đọc được link này.*Đơn đang mở D1.*Mở link xem thử/, 'không đọc được');
    xem(await thu([P(1)], { trung: ['D2'] }), 'do', 1, /đang gắn cho đơn D2/, 'link đã gắn đơn khác');
    xem(await thu([P(1)], { trung: ['D2'] }, async function (m) { await m.bam('[data-cxthem]'); m.sheet[0].cb({ value: 'VD-2' }); }), 'xanh', 0, /Đúng link/, 'thêm đơn đó đi chung thì hết báo');
    xem(await thu([P(1)], { cuoc: Object.assign({}, NHAM, { lac: [], da_huy: 1, diem: [P(1)] }) }), 'do', 1, /đã huỷ trên app của hãng/, 'chuyến huỷ');
  });
  var DUNG = Object.assign({}, NHAM, { ma: 'GIA0011', lac: [], diem: [{ dia_chi: '1 Đường Giả', km: 1, don: ['VD-1'], gan: [] }] }), LX = 'https://gia.greensm.com/d';
  var linkTra = function (cuoc) { return { link: LX, hang: 'GreenSM', ma: '', trung: [], cuoc: cuoc }; }, mau = function (m) { return m.khung.querySelectorAll('[data-cxsoi]').map(function (x) { return x.getAttribute('data-cxsoi'); }).join(); };
  await ca('v1364 link nhầm, ảnh đúng (Codex #1435): đưa ảnh vào hay xoá ảnh đi thì cảnh báo link vẫn còn, lưu vẫn hỏi; chuyển đi thì ảnh của đơn này không đi theo', async function () {
    for (var xoa = 0; xoa < 2; xoa++) {
      var m = napMan(); await m.mo('GreenSM'); m.khay = LX; m.link = linkTra(NHAM); await m.bam('[data-cxdan]'); m.doc = DUNG; await m.bam('[data-cxchup]'); await nghi();
      la([m.o('cxMa'), mau(m)], ['GIA0011', 'do'], 'có ảnh đúng'); if (xoa) { await m.bam('[data-cxgo]'); la(mau(m), 'do', 'xoá ảnh'); }
      m.dongY = false; await m.luu(); la([m.ghi().length, m.hoi.length, /giao cho Khách Mẫu 2/.test(m.hoi[0])], [0, 1, true], 'xoá ảnh ' + xoa);
    }
    var k = napMan(); await k.mo('GreenSM'); k.khay = LX; k.link = linkTra(NHAM); await k.bam('[data-cxdan]'); k.doc = DUNG; await k.bam('[data-cxchup]'); await nghi(); await k.bam('[data-cxchuyen]'); await k.luu();
    la([k.ghi()[0][1].name, k.ghi()[0][1].du.link, k.ghi()[0][1].du.anh.length, k.ghi()[0][1].du.ma], ['VD-2', LX, 0, 'GIA0022']);
  });
  await ca('v1364 chuyển đơn chỉ mang thứ thuộc đơn đích (Codex #1435): link đơn A, ảnh đơn B thì link ở lại; link B, ảnh C thì ảnh ở lại; link chưa đọc được đi cùng ảnh thì lưu vẫn hỏi', async function () {
    var ANHC = Object.assign({}, NHAM, { ma: 'GIA0033', lac: ['VD-3'], diem: [{ dia_chi: '3 Đường Giả', km: 1, don: ['VD-3'], gan: [] }] });
    var thu = async function (link, anh) { var m = napMan(); await m.mo('GreenSM'); m.khay = LX; m.link = linkTra(link); await m.bam('[data-cxdan]'); m.doc = anh; await m.bam('[data-cxchup]'); await nghi(); await m.bam('[data-cxchuyen]'); await m.luu(); var d = m.ghi()[0][1]; return [d.name, d.du.link, d.du.anh.length, d.du.ma, m.hoi.length]; };
    la(await thu(DUNG, NHAM), ['VD-2', '', 1, 'GIA0022', 0], 'link A, ảnh B'); la(await thu(NHAM, ANHC), ['VD-2', LX, 0, 'GIA0022', 0], 'link B, ảnh C');
    la(await thu(NHAM, NHAM), ['VD-2', LX, 1, 'GIA0022', 0], 'link, ảnh cùng của B'); la(await thu(null, NHAM), ['VD-2', LX, 1, 'GIA0022', 1], 'link chưa đọc được');
    la(await thu(NHAM, Object.assign({}, NHAM, { da_huy: 1 })), ['VD-2', LX, 1, 'GIA0022', 1], 'ảnh cuốc đã huỷ cùng của B: vẫn hỏi'); la(await thu(Object.assign({}, NHAM, { da_huy: 1 }), NHAM), ['VD-2', LX, 1, 'GIA0022', 1], 'link cuốc đã huỷ');
    var HAI = function (ma) { return Object.assign({}, NHAM, { ma: ma, lac: ['VD-2', 'VD-3'], diem: NHAM.diem.concat([{ dia_chi: '3 Đường Giả', km: 4, don: ['VD-3'], gan: [] }]) }); }, donGui = async function (link, anh) { var m = napMan(); await m.mo('GreenSM'); m.khay = LX; m.link = linkTra(link); await m.bam('[data-cxdan]'); m.doc = anh; await m.bam('[data-cxchup]'); await nghi(); await m.bam('[data-cxchuyen]'); await m.luu(); return m.ghi()[0][1].du.don; }, HAIDON = [{ name: 'VD-2', km: 3 }, { name: 'VD-3', km: 4 }];
    la(await donGui(NHAM, HAI('gia-0022')), HAIDON, 'ảnh đủ hai điểm'); la(await donGui(HAI('GIA0022'), NHAM), HAIDON, 'link đủ hai điểm'); la(await donGui(NHAM, HAI('GIA0099')), [HAIDON[0]], 'hai cuốc khác nhau thì không gộp');
    var C1 = Object.assign({}, NHAM, { diem: [{ dia_chi: 'x', km: 4, don: ['VD-2'], gan: [] }] }), C2 = Object.assign({}, NHAM, { lac: ['VD-2', 'VD-3'], diem: [{ dia_chi: 'x', km: 4, don: ['VD-2', 'VD-3'], gan: [] }] }), DEU = [{ name: 'VD-2', km: 2 }, { name: 'VD-3', km: 2 }];
    la(await donGui(C2, C1), DEU, 'cùng một điểm, ảnh chỉ nhận ra một đơn'); la(await donGui(C1, C2), DEU, 'cùng một điểm, link chỉ nhận ra một đơn');
    la((await thu(NHAM, HAI('GIA0099')))[4], 1, 'hai cuốc khác nhau thì hỏi');
  });
  await ca('v1364 chiều ngược lại: ảnh nhầm, link đúng thì lưu vẫn hỏi về ảnh; xoá ảnh nhầm là hết hỏi; còn ảnh thì đọc lại; kiểm link lỗi cũng hỏi', async function () {
    var m = napMan(); await m.mo('GreenSM'); m.doc = NHAM; await m.bam('[data-cxchup]'); await nghi(); m.khay = LX; m.link = linkTra(DUNG); await m.bam('[data-cxdan]');
    la(mau(m), 'do'); m.dongY = false; await m.luu(); la([m.ghi().length, m.hoi.length], [0, 1]);
    await m.bam('[data-cxchup]'); await nghi(); m.doc = DUNG; await m.bam('[data-cxgo]'); await nghi(); la([mau(m), m.goi.filter(function (x) { return /\.doc$/.test(x[0]); }).length], ['xanh', 3], 'đọc lại ảnh còn lại');
    m.doc = NHAM; await m.bam('[data-cxchup]'); await nghi(); la(mau(m), 'do'); m.doc = DUNG; await m.bam('[data-cxgo]'); await nghi(); await m.bam('[data-cxgo]'); la(mau(m), 'xanh');
    m.hoi.length = 0; await m.luu(); la([m.ghi().length, m.hoi.length], [1, 0]);
    var k = napMan(); await k.mo('BE'); k.link = null; k.go('cxLink', LX); await k.g.document.getElementById('cxLink').onchange(); await nghi(); k.go('cxMa', 'G1'); k.go('cxTra', '1'); k.dongY = false; await k.luu(); la([k.ghi().length, k.hoi.length], [0, 1], 'máy chủ lỗi lúc kiểm link');
    var n = napMan(); await n.mo('GreenSM'); n.doc = NHAM; await n.bam('[data-cxchup]'); await nghi(); n.khay = LX; n.link = linkTra(NHAM); await n.bam('[data-cxdan]'); await n.bam('[data-cxvan]'); await n.luu(); la([n.ghi()[0][1].name, n.hoi.length], ['VD-1', 0], 'xác nhận một lần cho cả link và ảnh');
  });
  await ca('v1364 cuốc nhiều điểm: chỉ hiện điểm của đơn đang mở, phần còn lại thu gọn nằm dưới nút; danh sách dài thì đếm số', async function () {
    var P = function (i) { return { dia_chi: i + ' Đường Giả', ten: 'Người ' + i, km: 1, don: ['VD-' + i], gan: [] }; }, thu = async function (cuoc, trung) { var m = napMan(); await m.mo('GreenSM'); m.khay = LX; m.link = Object.assign(linkTra(cuoc), { trung: trung || [] }); await m.bam('[data-cxdan]'); return m; };
    var gap = function (m) { return m.khung.querySelectorAll('[data-cxdiem]').map(function (x) { return x.getAttribute('data-cxdiem'); }).join(); }, trong = function (m) { var f = function (e) { return (e._chu || '') + (e.children || []).map(f).join(''); }; return f(m.khung.querySelectorAll('[data-cxdiem]')[0]); };
    var m = await thu(Object.assign({}, DUNG, { diem: [P(2), P(1), P(3)] })); la([gap(m), /Người 2/.test(trong(m)), /Người 3/.test(trong(m)), /Người 1/.test(trong(m)), m.chu().split('Người 2').length], ['2', true, true, false, 2]);
    la(gap(await thu(DUNG)), '', 'một điểm thì hiện luôn');
    var k = await thu(Object.assign({}, NHAM, { lac: ['VD-2', 'VD-3'], diem: [P(2), P(3)] })), html = k.khung.innerHTML; la([gap(k), html.indexOf('data-cxchuyen') < html.indexOf('data-cxdiem')], ['1', true], 'nút nằm trên phần thu gọn');
    la(/đơn D6, D7 và 2 đơn nữa/.test((await thu(DUNG, ['D6', 'D7', 'D8', 'D9'])).chu()), true);
  });
  await ca('hai đơn cùng một điểm: km chặng chia cho hai đơn, không đếm hai lần', async function () {
    var m = napMan(); m.doc = Object.assign({}, ANH, { diem: [{ dia_chi: 'x', km: 4, don: ['VD-1', 'VD-2'], gan: [] }] }); await m.mo('BE'); await m.bam('[data-cxchup]'); await nghi(); await m.luu();
    la(m.ghi()[0][1].du.don, [{ name: 'VD-1', km: 2 }, { name: 'VD-2', km: 2 }]);
  });
  await ca('v1364 không chuyển đơn: link rồi ảnh cùng cuốc, chung điểm thì km chặng vẫn tính một lần; đơn đã bỏ không tự quay lại', async function () {
    var P = function (don) { return Object.assign({}, DUNG, { diem: [{ dia_chi: 'x', km: 4, don: don, gan: [] }] }); }, thu = async function (bo) { var m = napMan(); await m.mo('GreenSM'); m.khay = LX; m.link = linkTra(P(['VD-1', 'VD-2'])); await m.bam('[data-cxdan]'); if (bo) await m.bam('[data-cxbo="VD-2"]'); m.doc = P(['VD-1']); await m.bam('[data-cxchup]'); await nghi(); await m.luu(); return m.ghi()[0][1].du.don; };
    la(await thu(), [{ name: 'VD-1', km: 2 }, { name: 'VD-2', km: 2 }]); la(await thu(1), [{ name: 'VD-1', km: 4 }]);
  });
  await ca('khối cuốc trên chi tiết đơn: nhắc khi chưa ghi, khoá nút khi đã đối soát, chỉ hiện cho đơn đi xe hãng', async function () {
    var g = napMan().g, k = function (d, q) { return g.vdKhoiCuoc(d, q !== false); };
    la(/Chưa ghi cuốc nào/.test(k({ kenh: 'BE' })) && /data-va="cuoc"/.test(k({ kenh: 'BE' })), true);
    la(k({ kenh: 'Shipper nội bộ' }), ''); la(/data-va/.test(k({ kenh: 'BE' }, false)), false);
    var da = { kenh: 'BE', cuoc_ngoai: 'CX-1', booking_id: 'GIA4', cuoc_da_ghi: 1, cuoc_tong: 90000, phi_giao: 30000 };
    la([/30.000 đ/.test(k(da)), /cả cuốc 90.000 đ/.test(k(da)), /Sửa cuốc xe/.test(k(da)), /data-va/.test(k(Object.assign({ da_doi_soat: 1 }, da)))], [true, true, true, false]);
    la(/data-va="phi_book"/.test(k({ kenh: 'GreenSM', booking_id: 'API1', phi_giao: 1 })), true, 'cuốc gọi từ hệ thống giữ đường sửa cước cũ');
  });
  await ca('v1371 tài xế GreenSM: có tên, biển số, nút gọi; cuốc đã đổi thì không hiện người cũ; chữ lạ không thành thẻ', async function () {
    var g = napMan().g, TX = { cuoc: 'API1', tt: 'Tài xế đang giao', ten: '<i>Tài Xế Giả', sdt: '0900000001', bien: '59X1-000.00', xe: 'Xe Giả xanh', luc: '09:05' };
    var d = { kenh: 'GreenSM', trang_thai: 'Đang giao', booking_id: 'API1', phi_giao: 1, tai_xe: JSON.stringify(TX) }, k = function (o) { return g.vdKhoiCuoc(Object.assign({}, d, o), true); };
    la([/href="tel:0900000001"/, /min-height:44px/, /59X1-000.00/, /lúc 09:05/, /&lt;i&gt;Tài Xế Giả/, /<i>/].map(function (r) { return r.test(k()); }), [true, true, true, true, true, false]);
    la([/0900000001/.test(k({ booking_id: 'API2' })), /Đang hỏi GreenSM/.test(k({ booking_id: 'API2' }))], [false, true]);
    la([/lúc 09:05/.test(k({ trang_thai: 'Đã giao' })), /Tài xế/.test(k({ trang_thai: 'Đã giao', tai_xe: '{hỏng' })), /tel:/.test(k({ tai_xe: JSON.stringify(Object.assign({}, TX, { sdt: '' })) }))], [false, false, false]);
    var L1 = 'https://gia.be.com.vn/1', KX = { cuoc: L1, tt: 'Tài xế đã giao hàng', viec: 'xong' }, nhac = function (o, t) { return /Hãng báo đã giao/.test(k(Object.assign({ kenh: 'BE', cuoc_ngoai: 'CX-1', tracking_url: L1, tai_xe: JSON.stringify(Object.assign({}, KX, t)) }, o))); };
    la([nhac(), nhac({ trang_thai: 'Đã giao' }), nhac({ kenh: 'GreenSM', cuoc_ngoai: '' }, { cuoc: 'API1' }), nhac({}, { viec: '' }), nhac({ tracking_url: L1 + '2' })], [true, false, false, false, false], 'cuốc dán link: nhắc người bấm');
    la([1, 0].map(function (x) { return /Cuốc này có điểm không giao được/.test(k({ kenh: 'BE', cuoc_ngoai: 'CX-1', tracking_url: L1, tai_xe: JSON.stringify(Object.assign({}, KX, { viec: '', kiem: x })) })); }), [true, false], 'v1421 chưa rõ điểm nào hỏng: nhắc hỏi tài xế');
    la([/Đang hỏi GreenSM/.test(k({ cuoc_ngoai: 'CX-1', tai_xe: '' })), /Tài Xế Giả/.test(k({ cuoc_ngoai: 'CX-1', tracking_url: 'API1' }))], [false, true]);
  });
  console.log('\n' + dat + ' ca đạt, ' + hong + ' ca hỏng.'); process.exit(hong ? 1 : 0);
})();
