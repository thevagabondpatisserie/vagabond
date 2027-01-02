/* v789 (kiểm thử Sales qua Zalo 11/12/2026): hàm của thẻ Tạo đơn, Gửi món, Hứa nhắn lại và Gợi ý cho Sales
 * chạy THẬT từ 97-hop-thu.js.
 *
 *   BL-01 khách đổi cỡ (Full sang Mini): một dòng "Đổi món", Áp dụng thay món cũ, không cộng thêm.
 *   BL-08 tin mới không gợi ý món nào thì gợi ý món của tin cũ biến mất.
 *   BL-04 Chọn lại đổi số món: câu máy soạn theo số mới, câu Sales đã sửa giữ.
 *   BL-06 "Sau 2 giờ" đủ hai giờ, làm tròn lên 5 phút.
 *   BL-07 trợ lý đang đọc tin mới: nút việc theo tin cũ bị khoá.
 *
 *   node goi_y_dung_y_789.js [đường 97-hop-thu.js]     in JSON {kq: {tên: [được, mong]}}
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

function cat(ten) {
  var m = new RegExp('\\n(async )?function ' + ten + '\\(').exec(src);
  if (!m) return '';
  return src.slice(m.index + 1, src.indexOf('\n}\n', m.index) + 3);
}
function dongVar(ten) {
  var m = new RegExp('\\nvar ' + ten + ' = [^\\n]*\\n').exec(src);
  return m ? m[0] : '';
}
var ctx = {
  h: function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); },
  htkIc: function () { return ''; }
};
vm.createContext(ctx);
var ten = ['htkTenTran', 'htkDoiAi', 'htkApDoi', 'htkThemMonGoiY', 'htkDatDiaChi', 'htkApTuDien', 'htkGhepAi', 'htkBoSua', 'htkLocGoiY', 'htkGoiYHtml',
  'htkCauKemTheoSo', 'htkSau2Gio'];
vm.runInContext(dongVar('HTK_O_DOI') + dongVar('HTK_IC_VIEC') + ten.map(cat).join('\n') + '\n' +
  ten.map(function (t) { return 'this.' + t + ' = typeof ' + t + ' === "function" ? ' + t + ' : null;'; }).join('\n'), ctx);

var KQ = {};
function la(t, duoc, mong) { KQ[t] = [duoc, mong]; }
function co(t) { return typeof ctx[t] === 'function'; }

function bl01() {
  var FULL = { ma: 'BAWC00901', ten: 'Croissant Giả Full', sl: 1, gia: 60000 }, MINI = { ma: 'BAWC00902', ten: 'Croissant Giả Mini', sl: 1, gia: 30000 };
  var p = { mon: [Object.assign({}, FULL)] };
  var d = ctx.htkDoiAi(p, { mon: [Object.assign({}, MINI)] });
  la('BL-01 đổi cỡ: một dòng Đổi món', d.map(function (x) { return x.nhan + ': ' + x.cu + ' > ' + x.moi; }), ['Đổi món: Croissant Giả Full x1 > Croissant Giả Mini x1']);
  if (d.length) ctx.htkApDoi(p, d[0]);
  la('BL-01 áp dụng: chỉ còn món mới, tổng 30.000', [p.mon.map(function (z) { return z.ma + ' x' + z.sl; }),
    p.mon.reduce(function (a, z) { return a + z.gia * z.sl; }, 0)], [['BAWC00902 x1'], 30000]);
  /* Khách thêm món (trợ lý nêu đủ hai món): vẫn là Thêm món. */
  var q = { mon: [Object.assign({}, FULL)] };
  var e = ctx.htkDoiAi(q, { mon: [Object.assign({}, FULL), Object.assign({}, MINI)] });
  la('BL-01 khách thêm món: vẫn Thêm món', e.map(function (x) { return x.nhan; }), ['Thêm món']);
  /* Trợ lý chưa rõ mã một món: không đoán là đổi, giữ Thêm món như trước. */
  var r = { mon: [Object.assign({}, FULL)] };
  var f = ctx.htkDoiAi(r, { mon: [Object.assign({}, MINI), { ma: '', ten: 'bánh gì đó', sl: 1 }] });
  la('BL-01 món chưa rõ mã: không thành Đổi món', f.map(function (x) { return x.nhan; }).indexOf('Đổi món'), -1);
  /* Sales đã bỏ dòng đổi: không hiện lại. */
  var g = { mon: [Object.assign({}, FULL)], ai_bo: [] };
  var x0 = ctx.htkDoiAi(g, { mon: [Object.assign({}, MINI)] })[0];
  g.ai_bo.push(x0.k + '=' + x0.moi);
  la('BL-01 dòng đã Bỏ không hiện lại', ctx.htkDoiAi(g, { mon: [Object.assign({}, MINI)] }), []);
}

function bl08() {
  var S2 = { p: { mon: [], ai_tin: 'T1' }, goi_y_mon: [{ ma: 'BAWC00777', ten: 'Panettone Giả' }] };
  ctx.htkApTuDien(S2, { tin: 'T2', dien: {}, goi_y_mon: [] });
  la('BL-08 tin mới không gợi ý món: gợi ý cũ mất', S2.goi_y_mon, []);
}

function bl04() {
  if (!co('htkCauKemTheoSo')) { la('BL-04 có hàm', false, true); return; }
  var st = { chu: null };
  ctx.htkCauKemTheoSo(st, 'gửi 2 món');
  ctx.htkCauKemTheoSo(st, 'gửi 3 món');
  la('BL-04 chọn lại 3 món: câu máy theo số mới', st.chu, 'gửi 3 món');
  st.chu = 'Câu Sales tự viết';
  ctx.htkCauKemTheoSo(st, 'gửi 4 món');
  la('BL-04 câu Sales sửa giữ nguyên', st.chu, 'Câu Sales tự viết');
}

function bl06() {
  if (!co('htkSau2Gio')) { la('BL-06 có hàm', false, true); return; }
  function hm(d) { return d.getHours() + ':' + ('0' + d.getMinutes()).slice(-2); }
  la('BL-06 13:42 thành 15:45', hm(ctx.htkSau2Gio(new Date(2026, 11, 11, 13, 42, 10))), '15:45');
  la('BL-06 13:40 thành 15:40', hm(ctx.htkSau2Gio(new Date(2026, 11, 11, 13, 40, 0))), '15:40');
  la('BL-06 22:58 sang 1:00 hôm sau', hm(ctx.htkSau2Gio(new Date(2026, 11, 11, 22, 58, 0))), '1:00');
  var a = ctx.htkSau2Gio(new Date(2026, 11, 11, 9, 1, 0));
  la('BL-06 không ít hơn 2 giờ', (a - new Date(2026, 11, 11, 9, 1, 0)) >= 2 * 3600000, true);
}

function bl07() {
  var g = { bat: 1, tom_tat: 'Khách hỏi giá', viec: [{ ma: 'lap_lai', chu: 'Dùng lại đơn trước' }], dang_doc: 1 };
  var html = ctx.htkGoiYHtml(g);
  la('BL-07 đang đọc tin mới: nút việc khoá', /data-gyv="0" disabled/.test(html), true);
  g.dang_doc = 0;
  la('BL-07 đọc xong: nút việc mở', /data-gyv="0" disabled/.test(ctx.htkGoiYHtml(g)), false);
}

try { bl01(); bl08(); bl04(); bl06(); bl07(); console.log(JSON.stringify({ kq: KQ })); }
catch (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e), kq: KQ })); }
