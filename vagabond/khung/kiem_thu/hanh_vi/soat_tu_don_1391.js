/* v1401: màn Đơn còn treo, phần Sót hoá đơn. Nạp nguyên app như viec_ke_toan_1348.js, máy chủ giả, bấm thật. */
'use strict';
const fs = require('fs'), path = require('path');
const nguon = fs.readFileSync(path.join(__dirname, 'mo_ho_so_714.js'), 'utf8');
const phan = nguon.split('/* Mở màn Việc cần làm, bấm dòng')[0].replace("'use strict';", '');
const { appMoi, nghi } = new Function('require', '__dirname', 'process', phan + '\nreturn { appMoi: appMoi, nghi: nghi };')(
  m => require(m[0] === '.' ? path.join(__dirname, m) : m), __dirname, process);
process.on('unhandledRejection', function () {});

const D = (o) => Object.assign({ ten: '', hien: '', goi_y: '' }, o);
const kho = (quyen) => ({
  rows: [D({ khoa: 'hd:CU1', nhom: 'hd', ma: 'CU1', mo: 'CU1', loai: 'nhap', ngay: '2026-10-01', tien: 50000, nguon: 'Quầy TCV', may: 'ghi', may_cho: '' }),
    D({ khoa: 'don:VGBTEST1', nhom: 'don', ma: 'VGBTEST1', mo: 'VGBTEST1', loai: 'giao_chua_hd', ngay: '2026-10-05', tien: 500000, nguon: 'Đơn đặt trước', ten: '<img src=x>', goi_y: 'HDB-GIA-1' }),
    D({ khoa: 'tien:GD1', nhom: 'tien', ma: 'GD1', mo: '', hien: 'TCVAAAAA', loai: 'tien_mat_bill', ngay: '2026-12-31', tien: 96000, nguon: 'Tiền về', may_cho: 'Vì sao để lại' })],
  da_soat: [D({ khoa: 'don:XONG', nhom: 'don', ma: 'XONG', mo: 'XONG', loai: 'qua_ngay', ngay: '2026-11-01', tien: 1, nguon: 'Đơn đặt trước', ly_do_soat: 'khách huỷ', nguoi_soat: 'Kế toán Giả' })],
  ly_do: { giao_chua_hd: 'Đã giao, chưa có hoá đơn', nhap: 'Hoá đơn còn nháp, máy không tự ghi sổ', tien_mat_bill: 'Tiền đã về, không thấy bill', qua_ngay: 'Qua ngày giao' },
  viec: { giao_chua_hd: 'Việc A', nhap: 'Việc B', tien_mat_bill: 'Việc C' }, duoc_soat: quyen ? 1 : 0, moc: '2026-08-01'
});
(async function () {
  const kq = {};
  const mo = async (quyen) => {
    const a = appMoi([]), cu = a.g.__api; a.goi2 = [];
    a.g.__api = function (m, t) {
      if (/^vagabond\.soat_tu_don/.test(m)) { a.goi2.push([m, t || {}]); return Promise.resolve(/danh_sach/.test(m) ? kho(quyen) : { ok: 1 }); }
      return cu(m, t);
    };
    a.chay('today = function () { return "2027-01-02"; }; hoiNhap = function (n, d) { return Promise.resolve(d); }; xacNhan = function () { return Promise.resolve(true); }; DT_MO = "don-sot"; window.__mo = null; scrSoDonDatTruoc = function () { window.__mo = SDD_MO; };');
    a.chay('go')(a.chay('scrDonTreo')); await nghi();
    return a;
  };
  const o = (a, s) => Array.from(a.tl.querySelectorAll(s));
  const ten = (a) => o(a, '[data-dsmo]').map(x => (x.querySelectorAll('.t1')[0].textContent || '').split(' · ')[0]);
  let a = await mo(1);
  kq.goi = a.goi2[0][0]; kq.dong = ten(a);
  kq.chu = a.tl.getElementById('vgb').textContent; kq.the_la = o(a, 'img').filter(x => x.getAttribute('src') === 'x').length;
  o(a, '[data-dsdau]')[1].onclick(); await nghi(); await nghi();
  kq.dau = a.goi2.filter(x => /danh_dau/.test(x[0])).pop()[1];
  o(a, '[data-dsly]').filter(x => x.getAttribute('data-dsly') === 'tien_mat_bill')[0].onclick(); await nghi();
  kq.loc = ten(a);
  const nguonLa = async (v) => { a.chay('dsS.ly = ""; dsS.nguon = ' + JSON.stringify(v)); a.chay('go')(a.chay('scrDonTreo'), true); await nghi(); return ten(a); };
  kq.nhieu = await nguonLa('Quầy TCV|Tiền về'); kq.tru = await nguonLa('!Quầy TCV'); kq.la = await nguonLa('Nguồn đã hết'); await nguonLa('');
  o(a, '[data-dtphan]').filter(x => x.getAttribute('data-dtphan') === 'soat')[0].onclick(); await nghi();
  o(a, '[data-dsdau]')[0].onclick(); await nghi(); await nghi();
  kq.go = a.goi2.filter(x => /danh_dau/.test(x[0])).pop()[1];
  a = await mo(0);
  kq.khong_quyen = o(a, '[data-dsdau]').length;
  o(a, '[data-dsmo]')[1].onclick(); await nghi();
  kq.mo_don = (a.chay('window.__mo') || {}).ma;
  /* v1415 (Codex #1510): dòng đơn sỉ, thiết kế riêng, đơn chat cũ bấm là mở đúng phiếu, không hiện thông báo. */
  kq.dat = ['si', 'tkr', 'cht'].map(function (k) {
    a.chay('bsiMo = ddtMo = ""; SDD_MO = null; window.__den = ""; go = function (f) { window.__den = f.name; }; baoTin = function () { window.__den = "bao tin"; };');
    a.chay('dsMoDong')({ nhom: 'dat', kieu: k, ma: 'MA-GIA', mo: 'SO-GIA', tien: 1, ngay: '2026-12-01' });
    return [k, a.chay('window.__den'), a.chay('bsiMo || ddtMo || (SDD_MO || {}).ma')].join(' ');
  });
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
