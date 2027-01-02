/* v1361: bấm từng dòng việc Kế toán trên màn Việc cần làm, ghi lại hàm máy chủ mà màn mở ra gọi CUỐI CÙNG.
 * Dùng chung máy chạy app của mo_ho_so_714.js (đọc phần dựng, không chạy phần ca của tệp đó). */
'use strict';
const fs = require('fs'), path = require('path');
const nguon = fs.readFileSync(path.join(__dirname, 'mo_ho_so_714.js'), 'utf8');
const phan = nguon.split('/* Mở màn Việc cần làm, bấm dòng')[0].replace("'use strict';", '');
const { appMoi, nghi } = new Function('require', '__dirname', 'process', phan + '\nreturn { appMoi: appMoi, nghi: nghi };')(
  m => require(m[0] === '.' ? path.join(__dirname, m) : m), __dirname, process);
process.on('unhandledRejection', function () {});

const V = (loai, them) => Object.assign({ loai: loai, ma: 'x', nhom: 'Nhóm', tieu: 'Việc', phu: '', tt: 'cho_lam', nhan_tt: 'chờ làm', mau: '#999' }, them);
const CA = {
  sao_ke: V('kt_sao_ke', { chieu: 'ra', nhom_sk: 'khac' }), may_soan: V('kt_sao_ke', { chieu: '', nhom_sk: '' }),
  hoa_don: V('kt_hoa_don', { nhom_hd: 'lech' }), don_treo: V('kt_don_treo', {}), don_sot: V('kt_don_treo', { mo: 'don_sot' }), soat_tien: V('kt_soat_tien', { don: '900001' }), meta: V('kt_but_toan', { mo: 'meta', ky: '2026-12' }),
  khai_242: V('kt_but_toan', { mo: 'khai_242' }), thang_242: V('kt_but_toan', { mo: 'thang_242', ky: '2026-12' })
};
(async function () {
  const kq = {};
  for (const ten of Object.keys(CA)) {
    const a = appMoi([CA[ten]]), cu = a.g.__api;
    let cuoi = null;
    a.g.__api = function (m, t) { if (/^vagabond\.(sao_ke_cho|doi_chieu_mua|ban_hang|chi_phi_|soat_tu_don)/.test(m)) cuoi = [m, t || {}];
      if (m === 'vagabond.chi_phi_242.danh_sach') return Promise.resolve({ rows: [], dem: { trang_thai: {}, nguon: {} }, tong: {}, co_chua_gan: [] });
      return cu(m, t); };
    /* Bộ lọc người dùng để lại từ lần trước. */
    a.chay('skcLoc.chieu = "vao"; skcLoc.nhom = "noi_bo"; skcLoc.so_ngay = 7; skcLoc.tim = "cu"; dcmNhom = "xong"; dcmNgay = 30; dcmTim = "cu"; dtNgay = 90; dtPhan = "soat"; dtHomNay = 1; sdd.tim = "cu"; sdd.tu = sdd.den = "2026-12-01"; CP2.tt = "x"; CP2.tim = "cu"; CP2.khoang = "thang";');
    a.chay('go')(a.chay('scrVclList'));
    await nghi();
    const dong = a.tl.querySelectorAll('[data-v]')[0];
    if (!dong) throw new Error('không thấy dòng ' + ten);
    dong.click();
    await nghi(); await nghi();
    kq[ten] = ten === 'soat_tien' ? ['SDD', a.chay('sdd.tim'), a.chay('sdd.tu')] : cuoi;
  }
  process.stdout.write(JSON.stringify(kq));
})().catch(function (e) { process.stderr.write(String(e && e.stack || e)); process.exit(1); });
