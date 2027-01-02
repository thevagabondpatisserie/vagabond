/* v1083: chạy THẬT htkGiaTuMay, htkGiaMon của 97-hop-thu.js. Máy chủ trả giá sỉ của quán: dòng món
 * đổi giá và ghi Giá sỉ của quán, quà tặng không đổi, món máy chủ không trả giữ nguyên.
 *   node gia_si_tao_don_1083.js     in JSON kết quả */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var src = fs.readFileSync(process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js'), 'utf8');
function cat(ten) {
  var m = new RegExp('\\n(async )?function ' + ten + '\\(').exec(src);
  if (!m) throw new Error('Không thấy hàm ' + ten);
  return src.slice(m.index + 1, src.indexOf('\n}\n', m.index) + 3);
}
var giaMon = /\nfunction htkGiaMon\([^\n]*\n/.exec(src)[0];
var span = {};
var kb = { querySelector: function (c) { var m = /data-giamon="(\d+)"/.exec(c); if (!m) return null; return span[m[1]] || (span[m[1]] = { textContent: '' }); } };
var ctx = { money: function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); } };
vm.createContext(ctx);
vm.runInContext(giaMon + cat('htkGiaTuMay'), ctx);
var p = { mon: [{ ma: 'A', sl: 60, gia: 45000 }, { ma: 'B', sl: 1, gia: 60000 }, { ma: 'C', sl: 1, gia: 0, qua: 1 }, { ma: 'D', sl: 1, gia: 10000, giam: 1000 }] };
ctx.htkGiaTuMay(kb, p, { mon: [{ ma: 'A', gia: 27000, gia_si: 1 }, { ma: 'C', gia: 5000, gia_si: 1 }, { ma: 'D', gia: 10000, gia_si: 0 }] });
console.log(JSON.stringify({ gia: p.mon.map(function (m) { return [m.ma, m.gia, m.gia_si || 0]; }),
  chu: [0, 1, 2, 3].map(function (i) { return span[i] ? span[i].textContent : null; }),
  erp: (function () {
    /* Codex #1067: sổ đơn ERP trả món không kèm giá: giữ giá và chữ đang hiện. */
    var q = { mon: [{ ma: 'E', sl: 2, gia: 30000, gia_si: 1 }] };
    span = {};
    ctx.htkGiaTuMay(kb, q, { mon: [{ ma: 'E', sl: 3 }] });
    return [q.mon[0].gia, q.mon[0].gia_si, span[0] ? span[0].textContent : null];
  })(),
  rong: (function () { try { ctx.htkGiaTuMay(kb, p, null); return 1; } catch (e) { return 0; } })() }));
