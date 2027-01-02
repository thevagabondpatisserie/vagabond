/* v1217: nút lùi của trang /kiem-banh. Nạp thật khối nút lùi của trang/kiem-banh.js với từng nơi mở. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const src = fs.readFileSync(path.resolve(__dirname, '../../../trang/kiem-banh.js'), 'utf8');
const dau = src.indexOf('/* Nút lùi về đúng phân hệ vừa mở');
if (dau < 0) throw new Error('khong thay khoi nut lui');
const khoi = src.slice(dau, src.indexOf('\n})();', dau) + 6);
function mo(tu, kho) {
  const a = { href: '/phan-he-ban-hang', 'aria-label': null, setAttribute(k, v) { this[k] = v; } };
  vm.runInNewContext(khoi, { window: {}, sessionStorage: kho,
    document: { readyState: 'complete', referrer: tu, querySelector: q => (q === '.kb-back' ? a : null) } });
  return [a.href, a['aria-label']];
}
const kho = () => { const m = {}; return { getItem: k => (k in m ? m[k] : null), setItem: (k, v) => { m[k] = v; } }; };
const X = 'https://app.x', k = kho();
const r = { tu_sales: mo(X + '/phan-he-ban-hang', kho()) };
r.tu_quay = mo(X + '/phan-he-thu-ngan-pos', k);
r.quay_roi_the = mo(X + '/kiem-banh-theo-mua', k);
r.quay_roi_sales = mo(X + '/phan-he-ban-hang', k);
r.mo_thang = mo('', kho());
r.khoa_bo_nho = mo(X + '/phan-he-thu-ngan-pos', { getItem() { throw new Error('khoa'); }, setItem() { throw new Error('khoa'); } });
process.stdout.write(JSON.stringify(r));
