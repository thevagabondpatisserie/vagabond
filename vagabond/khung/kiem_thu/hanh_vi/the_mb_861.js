/* v861: thẻ "Kết quả chuyển từ MB" của lô chi, vẽ THẬT lcTheMb (19-ho-so-tt.js).
 *
 * Codex #815 vòng 3: danh sách việc cần xem dài bị cắt ở 6 dòng, không có cách
 * mở phần còn lại, cả câu "đọc thiếu bảng" nối cuối cũng mất. Quy tắc 17: tóm
 * tắt tối đa hai dòng, phần đủ bấm mới mở, đặt dưới nút hành động. Dữ liệu giả.
 *
 *   node vagabond/khung/kiem_thu/hanh_vi/the_mb_861.js
 */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');

const BEP = path.resolve(__dirname, '../../../public/js/bep');
const HS = fs.readFileSync(path.join(BEP, '19-ho-so-tt.js'), 'utf8');
const NEN = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8');
function layHam(src, ten) {
  let dau = src.indexOf('\nfunction ' + ten + '(');
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  dau += 1;
  const i = src.indexOf('{', dau); let sau = 0;
  for (let j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
function layBien(src, ten) {
  const a = src.indexOf('\nvar ' + ten + ' = ');
  return src.slice(a + 1, src.indexOf('\n};', a) + 3);
}
const ctx = vm.createContext({});
vm.runInContext([layHam(NEN, 'h'), layBien(HS, 'LC_MAU'), layHam(HS, 'lcChip'), layHam(HS, 'lcTheMb')].join('\n;\n'), ctx);

let dat = 0, hong = 0;
function ca(ten, f) {
  try { f(); dat++; console.log('  DAT   ' + ten); }
  catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + String(e && e.message || e)); }
}
function mbGia(n) {
  const loi = [];
  for (let i = 1; i <= n; i++) loi.push('APP-GIA-' + i + ': MB báo lệnh không thành công.');
  loi.push('Máy đọc được 1 đ trên các dòng, đầu bảng MB ghi 2 đ: tệp đọc thiếu, kế toán xem lại tệp.');
  return { thanh_cong: 1, so_dong: n + 1, loi: loi, luc: '2026-12-17 09:00:00', ref4: '0001', ngay_tao: '2026-12-16' };
}
function tomTat(html) {
  const m = html.match(/color:#b3261e;line-height:1.55;margin-top:6px">(.*?)<\/div>/);
  return m ? m[1].split('<br>') : [];
}

ca('9 việc: tóm tắt đúng hai dòng và một dòng đếm, phần đủ bấm mới mở, có cả câu đọc thiếu bảng', () => {
  const html = ctx.lcTheMb(mbGia(9), { fin: true });
  const tt = tomTat(html);
  assert.strictEqual(tt.length, 3, 'tóm tắt ' + tt.length + ' dòng');
  assert.ok(/và 8 việc nữa/.test(tt[2]), tt[2]);
  const du = html.match(/<details data-lcmbdu="1"[^>]*><summary[^>]*>(.*?)<\/summary><div[^>]*>(.*?)<\/div><\/details>/);
  assert.ok(du, 'không có phần Xem đủ');
  assert.strictEqual(du[1], 'Xem đủ 10 việc cần xem');
  assert.strictEqual(du[2].split('<br>').length, 10);
  assert.ok(du[2].indexOf('tệp đọc thiếu') >= 0, 'mất câu đọc thiếu bảng');
  assert.ok(html.indexOf('id="lcMb"') < html.indexOf('data-lcmbdu'), 'phần đủ phải nằm dưới nút');
  assert.ok(/<summary style="min-height:44px/.test(html), 'chỗ bấm thấp hơn 44');
});

ca('2 việc: hiện đủ, không có phần Xem đủ', () => {
  const m = mbGia(1);
  const html = ctx.lcTheMb(m, { fin: true });
  assert.strictEqual(tomTat(html).length, 2);
  assert.ok(html.indexOf('data-lcmbdu') < 0);
});

ca('chưa tải: câu hướng dẫn và nút Tải kết quả từ MB cho kế toán; giám đốc không có nút', () => {
  assert.ok(ctx.lcTheMb(null, { fin: true }).indexOf('>Tải kết quả từ MB<') >= 0);
  assert.ok(ctx.lcTheMb(null, { gd: true }).indexOf('id="lcMb"') < 0);
});

console.log('\n' + dat + ' ca đạt, ' + hong + ' ca hỏng.');
process.exit(hong ? 1 : 0);
