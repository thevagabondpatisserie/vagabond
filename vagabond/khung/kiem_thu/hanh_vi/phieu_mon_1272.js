/* Ca kiểm HÀNH VI v1272: phiếu làm món chỉ in món chưa ra phiếu.
 * Nạp THẬT posInBill, posPhieuMonMoi, posInPhieuMon của 10 và gmbNhan của 66; máy
 * chủ là bộ trả lời giả có sổ đã in; giấy ra ở inTo.
 * Chạy: node vagabond/khung/kiem_thu/hanh_vi/phieu_mon_1272.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var NEN = doc('00-nen.js'), BILL = doc('10-bill-quay.js'), GMB = doc('66-goi-mon-tai-ban.js'), IN = doc('27-in-ngam.js');
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
}
function layBien(src, ten) { return new RegExp('var ' + ten + ' = [\\s\\S]*?;\\n').exec(src)[0]; }
var MA = ['h', 'money'].map(function (t) { return layHam(NEN, t); }).join('\n') + '\n' +
  layBien(BILL, 'POS_NHOM_NUOC') + layBien(BILL, 'IN_MAU_MD') + layBien(BILL, 'POS_PM_KHOA') + layBien(BILL, 'IN_CHU_KY') +
  ['posPmDaIn', 'posCanInKemPhieuMon', 'posTenKmIn', 'posLaKmGrab', 'inSoMm', 'inKhungBill', 'inDongCham', 'posInBill', 'inKho', 'inMau', 'posLaNuoc', 'posMonNuoc',
    'posInPhieuMon', 'posGhiChuGoiThem', 'pbChipPhieuHtml', 'pbOChipPhieu', 'pbMonCoNhom', 'pbChipPhieu', 'posPhieuMonMoi'].map(function (t) { return layHam(BILL, t); }).join('\n') + '\n' +
  layHam(GMB, 'gmbCoNuoc') + '\n' + layHam(GMB, 'gmbNhan');
/* Tầng in THẬT của 27, chỉ giả QZ và trình duyệt. */
var MA_IN = ['inThemLenhIn', 'inQuaTrinhDuyet', 'inSanSang', 'inMoCuaSoNeuCan', 'inTo', 'inGiay'].map(function (t) { return layHam(IN, t); }).join('\n');

var dat = 0, hong = 0;
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function dung(mo, dk) { if (!dk) throw new Error(mo); }
async function ca(ten, ham) {
  try { await ham(); dat++; console.log('  DAT   ' + ten); }
  catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.stack.split('\n').slice(0, 3).join('\n        ')); }
}
var TRA = { item_code: 'NUTR01', ten: 'Trà Lài', qty: 1, rate: 45000, nhom: 'Trà', tc: ['Ít đá'], gc: '', combo: '' };
var CF = { item_code: 'NUCF01', ten: 'Cà Phê Sữa', qty: 1, rate: 40000, nhom: 'Cà phê', tc: [], gc: '', combo: '' };

/* o.tra: hàng đợi câu trả lời của phieu_mon.lay (Error là mất mạng). */
function app(o) {
  var ls = o.ls || {}, m = { goi: [], giay: [], cuaSo: [], tin: [], hoi: [], di: [] };
  var g = {
    console: console, Promise: Promise, Date: Date, location: { origin: 'https://x' },
    localStorage: { getItem: function (k) { return ls[k] || null; }, setItem: function (k, v) { ls[k] = v; } },
    document: { querySelectorAll: function () { return o.o || []; } },
    CFGBH: {}, posQuay: { ma: 'TCV', ten: 'District 1' }, S: { me: { full_name: 'Thu ngân' }, user: 'a@b' },
    GMB_DS: o.don || [], GMB_LUC: 0, gmbVeDai: function () {}, gmbHoi: async function () {}, gmbMoDs: function () {},
    busy: function () {}, toast: function (s) { m.tin.push(s); },
    confirmSheet: async function (t, c, n) { m.hoi.push([t, c, n]); return !!o.dongY; },
    inPhong: async function () { return '@font-face{}'; },
    inQrAnh: async function () { return ''; }, posNoiDungCk: function () { return ''; }, posQrAnhIn: async function () { return ''; }, posQrLoi: function () { return ''; }, posTaiKhoan: function () { return {}; },
    inMoCuaSoNeuCan: function (v) { if (o.chan === v) return 'chan'; var w = { vai: v, dong: 0, close: function () { w.dong++; } }; m.cuaSo.push(w); return w; },
    inTo: async function (v, t, html) { if (o.hongIn === v) throw new Error('máy in lỗi'); m.giay.push([v, html]); },
    go: function (f) { f(); }, scrPosBill: function (n) { m.di.push(n); },
    api: async function (d, ts) {
      m.goi.push([d.replace('vagabond.', ''), ts]);
      if (d === 'vagabond.phieu_mon.lay') { var r = o.tra.shift(); if (r instanceof Error) throw r; return r; }
      if (d === 'vagabond.phieu_mon.tinh_trang') return o.chip;
      if (d === 'vagabond.goi_mon_ban.nhan') return JSON.parse(JSON.stringify(o.nhan));
      return {};
    }
  };
  if (o.inThat) {
    delete g.inTo; delete g.inMoCuaSoNeuCan;
    g.window = { open: function () { m.mo = (m.mo || 0) + 1; return o.moDuoc ? { document: { write: function (t) { m.giay.push(['trinh-duyet', t]); }, close: function () {} } } : null; } };
    g.IN_QZ = { do_roi: 1, co: 1 }; g.inNgamDo = function () {}; g.inChonMay = function () { return o.mayIn === 0 ? '' : 'MAY'; };
    g.inChupRaster = async function () { return 'anh'; }; g.inCauHinh = function () { return {}; };
    g.qz = { print: async function () { if (o.qzHong) throw new Error('máy in rút dây'); m.giay.push(['qz', '']); } };
  }
  vm.runInNewContext(MA + (o.inThat ? '\n' + MA_IN : ''), g);
  m.g = g;
  m.phieu = function () { return m.giay.filter(function (x) { return x[0] === 'phieu_mon'; }).map(function (x) { return x[1]; }); };
  m.cua = function (t) { return m.goi.filter(function (x) { return x[0] === t; }).map(function (x) { return x[1]; }); };
  return m;
}
function bill(them) {
  var d = { name: 'HDB-1', bill: 'TCVAAAAA', so_ban: '5', mon: [TRA, CF], tong: 85000, thu: 85000, pt: 'Tiền mặt', diem: null, ghi_chu: 'Bàn 5 gọi qua QR: ít ngọt | khách ngồi ngoài' };
  for (var k in them || {}) d[k] = them[k];
  return d;
}
var HET = { mon: [], da_co: 1, luc: '09:15', huy: 0, lo: '' };

(async function () {
  await ca('LỖI ANH BÁO: hai lượt QR đã ra phiếu, thu tiền in hoá đơn: chỉ có tờ hoá đơn, không tờ phiếu nào, cửa sổ in thừa được đóng', async function () {
    var m = app({ tra: [HET] });
    await m.g.posInBill(bill());
    bang('giấy ra', m.giay.map(function (x) { return x[0]; }), ['hoa_don']);
    bang('đóng cửa sổ phiếu', m.cuaSo.map(function (w) { return [w.vai, w.dong]; }), [['hoa_don', 0], ['phieu_mon', 1]]);
    bang('không hỏi, không báo gì', [m.hoi.length, m.tin.filter(function (t) { return /[Pp]hiếu/.test(t); }).length], [0, 0]);
  });
  await ca('Bill quầy bán thẳng, chưa in lần nào: hoá đơn rồi phiếu đủ món nước, không ghi GỌI THÊM', async function () {
    var m = app({ tra: [{ mon: [TRA, CF], da_co: 0, lo: 'L1' }] });
    await m.g.posInBill(bill({ mon: [TRA, CF] }));
    bang('giấy ra', m.giay.map(function (x) { return x[0]; }), ['hoa_don', 'phieu_mon']);
    var p = m.phieu()[0];
    dung('đủ hai món', p.indexOf('Trà Lài') > 0 && p.indexOf('Cà Phê Sữa') > 0 && p.indexOf('GỌI THÊM') < 0);
  });
  await ca('Bấm In phiếu làm món sau khi thêm món: chỉ món mới, ghi GỌI THÊM, bỏ ghi chú của lượt QR trước, giữ ghi chú khác', async function () {
    var m = app({ tra: [{ mon: [CF], da_co: 1, lo: 'L2' }] });
    await m.g.posPhieuMonMoi(bill());
    var p = m.phieu();
    bang('một tờ', p.length, 1);
    dung('chỉ cà phê', p[0].indexOf('Cà Phê Sữa') > 0 && p[0].indexOf('Trà Lài') < 0 && p[0].indexOf('GỌI THÊM') > 0);
    dung('ghi chú', p[0].indexOf('ít ngọt') < 0 && p[0].indexOf('khách ngồi ngoài') > 0);
  });
  await ca('Bấm tay khi mọi món đã ra phiếu: hỏi trước; Huỷ thì không in; đồng ý thì ra cả bill có chữ IN LẠI', async function () {
    var m = app({ tra: [HET] });
    await m.g.posPhieuMonMoi(bill());
    bang('hỏi một lần, không giấy', [m.hoi.length, m.giay.length], [1, 0]);
    dung('câu hỏi có giờ in', m.hoi[0][1].indexOf('09:15') > 0);
    m = app({ tra: [HET], dongY: 1 });
    await m.g.posPhieuMonMoi(bill());
    var p = m.phieu();
    dung('cả bill, IN LẠI', p.length === 1 && p[0].indexOf('Trà Lài') > 0 && p[0].indexOf('Cà Phê Sữa') > 0 && p[0].indexOf('IN LẠI') > 0);
  });
  await ca('Mất mạng: in kèm hoá đơn thì báo thu ngân, không tự in cả bill; bấm tay thì hỏi, tờ in nhắc kiểm món đã ra', async function () {
    var m = app({ tra: [new Error('mất mạng')] });
    await m.g.posInBill(bill());
    bang('chỉ hoá đơn', m.giay.map(function (x) { return x[0]; }), ['hoa_don']);
    dung('có báo', m.tin.some(function (t) { return t.indexOf('Phiếu làm món chưa ra') >= 0; }));
    m = app({ tra: [new Error('mất mạng')], dongY: 1 });
    await m.g.posPhieuMonMoi(bill());
    dung('tờ nhắc kiểm', m.hoi.length === 1 && m.phieu()[0].indexOf('KIỂM MÓN ĐÃ RA') > 0);
  });
  await ca('Máy in lỗi giữa chừng: trả phần món về chưa in, hoá đơn vẫn xong, thu ngân được báo; trình duyệt chặn cửa sổ thì không lấy phần món', async function () {
    var m = app({ tra: [{ mon: [CF], da_co: 0, lo: 'L9' }], hongIn: 'phieu_mon' });
    await m.g.posInBill(bill());
    bang('trả lại', m.cua('phieu_mon.khong_ra'), [{ lo: 'L9' }]);
    dung('có báo', m.tin.some(function (t) { return t.indexOf('Phiếu làm món chưa ra') >= 0; }));
    m = app({ tra: [], chan: 'phieu_mon' });
    await m.g.posPhieuMonMoi(bill());
    bang('không gọi máy chủ', m.goi.length, 0);
  });
  await ca('Quầy nhận lượt QR gọi thêm: phiếu chỉ có món lượt đó, ghi GỌI THÊM; giấy không ra thì báo máy chủ và vẫn mở bill', async function () {
    var don = [{ ma: 'O2O-1', ban: '5', mon: [{ ma: 'NUCF01', nhom: 'Cà phê', loai: 'nuoc' }] }];
    var nhan = { hoa_don: 'HDB-1', bill: 'TCVAAAAA', them_vao: 1, ban: '5', phieu: { name: 'HDB-1', bill: 'TCVAAAAA', so_ban: '5', mon: [CF] } };
    var m = app({ don: don, nhan: nhan });
    await m.g.gmbNhan('O2O-1', null);
    var p = m.phieu();
    dung('một tờ, một món', p.length === 1 && p[0].indexOf('Cà Phê Sữa') > 0 && p[0].indexOf('Trà Lài') < 0 && p[0].indexOf('GỌI THÊM') > 0);
    bang('không báo hỏng', m.cua('phieu_mon.khong_ra'), []);
    for (var hong_ of [{ chan: 'phieu_mon' }, { hongIn: 'phieu_mon' }]) {
      m = app(Object.assign({ don: don, nhan: nhan }, hong_));
      await m.g.gmbNhan('O2O-1', null);
      bang('báo lượt không ra giấy', m.cua('phieu_mon.khong_ra'), [{ luot: 'O2O-1' }]);
      bang('vẫn mở bill', m.di, ['HDB-1']);
      dung('báo thu ngân', m.tin.some(function (t) { return /[Pp]hiếu pha chế/.test(t); }));
    }
  });
  await ca('Codex PR #1322, tầng in thật: QZ in lỗi mà trình duyệt chặn cửa sổ dự phòng thì trả phần món về chưa in, cả bấm tay, in kèm hoá đơn, nhận QR; cửa sổ dự phòng mở được thì tính là đã ra', async function () {
    var lay = function () { return [{ mon: [CF], da_co: 0, lo: 'L9' }]; };
    var m = app({ inThat: 1, qzHong: 1, tra: lay() });
    await m.g.posPhieuMonMoi(bill());
    bang('bấm tay', [m.cua('phieu_mon.khong_ra'), m.giay.length], [[{ lo: 'L9' }], 0]);
    dung('báo thu ngân', m.tin.some(function (t) { return t.indexOf('Phiếu làm món chưa ra') >= 0; }));
    m = app({ inThat: 1, qzHong: 1, tra: lay() });
    await m.g.posPhieuMonMoi(bill(), null, 1).then(function () { throw new Error('phải ném lỗi cho posInBill'); }, function () {});
    bang('in kèm', m.cua('phieu_mon.khong_ra'), [{ lo: 'L9' }]);
    m = app({ inThat: 1, qzHong: 1, tra: [], don: [{ ma: 'O2O-1', ban: '5', mon: [{ ma: 'NUCF01', nhom: 'Cà phê' }] }], nhan: { hoa_don: 'HDB-1', bill: 'T', them_vao: 0, ban: '5', phieu: { name: 'HDB-1', bill: 'T', so_ban: '5', mon: [CF] } } });
    await m.g.gmbNhan('O2O-1', null);
    bang('nhận QR', m.cua('phieu_mon.khong_ra'), [{ luot: 'O2O-1' }]);
    m = app({ inThat: 1, qzHong: 1, moDuoc: 1, tra: lay() });
    await m.g.posPhieuMonMoi(bill());
    bang('cửa sổ dự phòng ra giấy', [m.cua('phieu_mon.khong_ra').length, m.giay.length], [0, 1]);
    m = app({ inThat: 1, tra: lay() });
    await m.g.posPhieuMonMoi(bill());
    bang('QZ in được', [m.cua('phieu_mon.khong_ra').length, m.giay[0][0]], [0, 'qz']);
  });
  await ca('Codex PR #1322 vòng 2: khách chỉ gọi combo có ly nước: quầy nhận thì phiếu ra; máy chủ quên báo có nước thì không tính là đã ra phiếu và báo thu ngân; đơn chỉ có bánh thì im lặng', async function () {
    var nhan = { hoa_don: 'HDB-1', bill: 'T', them_vao: 0, ban: '5', phieu: { name: 'HDB-1', bill: 'T', so_ban: '5', mon: [TRA] } };
    var m = app({ don: [{ ma: 'O2O-1', ban: '5', pha: 1, mon: [{ ma: 'KMCB01', nhom: '' }] }], nhan: nhan });
    await m.g.gmbNhan('O2O-1', null);
    bang('ra phiếu', [m.phieu().length, m.cua('phieu_mon.khong_ra').length], [1, 0]);
    m = app({ don: [{ ma: 'O2O-1', ban: '5', mon: [{ ma: 'KMCB01', nhom: '' }] }], nhan: nhan });
    await m.g.gmbNhan('O2O-1', null);
    bang('trả về chưa in', m.cua('phieu_mon.khong_ra'), [{ luot: 'O2O-1' }]);
    dung('báo', m.tin.some(function (t) { return t.indexOf('Phiếu pha chế chưa ra') >= 0; }));
    nhan = JSON.parse(JSON.stringify(nhan)); nhan.phieu.mon = [{ item_code: 'BAWC01', ten: 'Bánh', qty: 1, nhom: 'Bánh lạnh', tc: [] }];
    m = app({ don: [{ ma: 'O2O-1', ban: '5', pha: 0, mon: [{ ma: 'BAWC01', nhom: 'Bánh lạnh' }] }], nhan: nhan });
    await m.g.gmbNhan('O2O-1', null);
    bang('chỉ bánh', [m.phieu().length, m.cua('phieu_mon.khong_ra').length], [0, 0]);
  });
  await ca('Chip dưới tên món (anh Việt 31/12): in xong thì hiện Đã in phiếu làm món x2, in một phần thì ghi còn mấy ly, chưa in thì không có chip; ô của bill khác không bị đụng', async function () {
    function o(dong, sl, b) { var t = { 'data-pmdong': dong, 'data-pmsl': String(sl), 'data-pmbill': b }; return { innerHTML: '', getAttribute: function (k) { return t[k]; } }; }
    var ds = [o('a', 2, 'HDB-1'), o('b', 3, 'HDB-1'), o('c', 1, 'HDB-1'), o('a', 1, 'HDB-2')];
    var m = app({ tra: [{ mon: [CF], da_co: 0, lo: 'L1' }], o: ds, chip: { a: 2, b: 1 } });
    await m.g.posPhieuMonMoi(bill());
    await new Promise(function (r) { setTimeout(r, 5); });
    bang('chữ', ds.map(function (x) { return x.innerHTML.replace(/<[^>]+>/g, ''); }), ['Đã in phiếu làm món x2', 'Đã in phiếu làm món x1, còn x2', '', '']);
  });
  await ca('Codex PR #1322 vòng 3: kem ra phiếu mà mã không phải NU: có chỗ đặt chip; món thêm chưa lưu thì không; bill chỉ có kem in lại vẫn ra tờ có kem', async function () {
    var m = app({ tra: [HET], dongY: 1 });
    dung('chỗ đặt chip', /data-pmdong="k1" data-pmbill="HDB-1" data-pmsl="2"/.test(m.g.pbOChipPhieu({ item_code: 'KEM01', dong_goc: 'k1', qty: 2 }, 'HDB-1')));
    bang('món chưa lưu', m.g.pbOChipPhieu({ item_code: 'KEM01', qty: 1 }, 'HDB-1'), '');
    var mon = m.g.pbMonCoNhom([{ item_code: 'KEM01', ten: 'Kem mẫu', qty: 1, tc: [], gc: '' }], [{ item_group: 'Ice Cream - Kem' }]);
    await m.g.posPhieuMonMoi(Object.assign(bill(), { mon: mon }));
    dung('tờ in lại có kem', /Kem mẫu/.test(m.phieu()[0] || ''));
  });
  await ca('In thử mẫu (bill không mã) in thẳng, không gọi máy chủ; bill cũ máy này đã in trước v1272 thì in lại hoá đơn không ra phiếu', async function () {
    var m = app({ tra: [] });
    await m.g.posInBill(bill({ name: '', bill: 'IN-THU' }));
    bang('hai tờ, không gọi', [m.giay.length, m.goi.length], [2, 0]);
    m = app({ tra: [], ls: { vgb_pos_pm_da_in: '["TCVAAAAA"]' } });
    await m.g.posInBill(bill());
    bang('chỉ hoá đơn', [m.giay.length, m.cua('phieu_mon.lay').length], [1, 0]);
  });
  console.log(dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
