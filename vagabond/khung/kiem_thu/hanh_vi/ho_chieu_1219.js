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
function hc(co, xong, cho) {
  return { dau: ['Bánh A', 'Bánh B', 'Bánh C'].slice(0, co).map(function (t) { return { ten: t, anh: '', ngay: '01/12/2026' }; }), so_dau: co, cho: cho || 0,
    moc: [{ can: 3, co: Math.min(co, 3), qua: '1 Khăn Giả', xong: xong || 0 }, { can: 6, co: co, qua: '1 Ly Giả', xong: 0 }] };
}
async function trang(h, them) {
  var t = await K.dungTrang(Object.assign({ san_sang: SS, toi: toi(h), cap_vi_tv: { ok: 1, moi: [] } }, them || {}), '');
  t.hc = t.tl.body.querySelectorAll('[data-ho-chieu]')[0];
  return t;
}
(async function () {
  await ca('đang gom dấu: nói còn mấy loại, quà gì, từng mốc tới đâu; chưa đủ thì không gọi xin quà', async function () {
    var t = await trang(hc(2));
    bang('câu', chu(t.hc).indexOf('Còn 1 loại bánh nữa để nhận 1 Khăn Giả.') >= 0, true);
    bang('mốc', t.hc.querySelectorAll('.chip-tt').map(chu), ['2/3', '2/6']);
    bang('dấu', t.hc.querySelectorAll('.co').map(chu), ['1Bánh A', '2Bánh B']);
    bang('không xin quà', t.cac('cap_vi_tv').length, 0);
  });
  await ca('đủ dấu: trang tự xin quà một lần, khách không bấm gì; xong thì mốc ghi Đã nhận', async function () {
    var da = 0, t = await trang(null, { toi: function () { return toi(da ? hc(3, 1) : hc(3, 0, 1)); }, cap_vi_tv: function () { da = 1; return { ok: 1, moi: [{ ma: 'QGIA02' }] }; } });
    bang('gọi một lần', t.cac('cap_vi_tv').length, 1);
    bang('mốc', t.hc.querySelectorAll('.chip-tt').map(chu), ['Đã nhận', '3/6']);
    bang('câu', chu(t.hc).indexOf('Còn 3 loại bánh nữa để nhận 1 Ly Giả.') >= 0, true);
  });
  await ca('tên Le Passeport Vagabond là cụm chữ có tên đọc được, ở khối hộ chiếu và trên vé quà của hộ chiếu', async function () {
    var d = toi(hc(2)); d.vi = [{ ma: 'QGIA03', ten: 'Quà giả', hieu: 'passeport', trang_thai: 'dung_duoc', han: '30/01/2027', uu_dai: '', mon: [{ ten: 'Khăn Giả', sl: 1, anh: '' }], chon: 0 }];
    var t = await trang(null, { toi: d }), n = t.tl.body.querySelectorAll('.ten-ct').map(function (x) { return x.getAttribute('aria-label'); });
    bang('tên', n, ['Le Passeport Vagabond', 'Le Passeport Vagabond']);
  });
  await ca('chưa có chương trình hay khách đối chứng: không có khối hộ chiếu, ví như cũ', async function () {
    var t = await trang(null);
    bang('không khối', [t.hc === undefined, t.cac('cap_vi_tv').length], [true, 0]);
  });
  await ca('phiếu chương trình: tắt thì gọn; mở thì đủ ô, chip nhóm món, ngân sách chung chỉ một ô; hai mục không cùng mở', async function () {
    var g = { console: console, document: domGia.taiLieuGia(), setTimeout: setTimeout, clearTimeout: clearTimeout }; g.window = g; g.h = g.money = String;
    vm.createContext(g); vm.runInContext(fs.readFileSync(path.join(BEP, '13-khuyen-mai.js'), 'utf8'), g);
    g.posChipNut = function (t, n, b) { return '[' + (b ? '*' : '') + n + ']'; }; g.kmDm = { nhom_ban: ['Bánh lát', 'Trà'] };
    bang('tắt', [/\[\*Tắt\]/.test(g.kmHtmlHc({})), /kmHcMoc|kmQrNs/.test(g.kmHtmlHc({}))], [true, false]);
    var x = g.kmHtmlHc({ hc_che_do: 'Mo phong', hc_nhom: 'Trà', hc_moc: 0, qr_doi_chung: 0, name: 'KM1' }) + g.kmHtmlQr({ qr_che_do: 'Tat' });
    bang('đủ ô, mỗi ô một lần', ['kmHcMoc', 'kmHcTu', 'kmQrNs', 'kmQrHan', 'kmQrDc', 'kmQrSo'].map(function (i) { return x.split('id="' + i + '"').length - 1; }), [1, 1, 1, 1, 1, 1]);
    bang('nhóm', [/\[Bánh lát\]/.test(x), /\[\*Trà\]/.test(x)], [true, true]);
    bang('số 0 giữ nguyên', (x.match(/id="(kmHcMoc|kmQrDc)"[^>]*value="0"/g) || []).length, 2);
  });
  process.exit(hong ? 1 : 0);
})();
