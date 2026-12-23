/* v992: khối "Vẫn cần mã riêng? Chọn vì sao" trên màn Danh mục sản phẩm. Nạp THẬT các hàm dm* của
 * 17-cai-dat.js, chỉ thay api và phần tử trang. Chạy: node vagabond/khung/kiem_thu/hanh_vi/ma_trung_992.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
var SRC = fs.readFileSync(path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '17-cai-dat.js'), 'utf8');

function ham(ten) {
  var dau = SRC.search(new RegExp('(async )?function ' + ten + '\\('));
  assert(dau >= 0, 'không thấy ' + ten);
  var i = SRC.indexOf('{', dau), sau = 0;
  for (var j = i; j < SRC.length; j++) {
    if (SRC[j] === '{') sau++;
    else if (SRC[j] === '}' && !--sau) return SRC.slice(dau, j + 1);
  }
}

function man(ve, kq) {
  var goi = [], bao = [], o = { dmTen: { value: ve.ten } };
  o.dmLyDo = { scrollIntoView: function () { bao.push('cuộn'); }, set outerHTML(v) { this.ve = v; } };
  var g = { console: console, goi: goi, bao: bao, o: o, dmVe: ve, dmKq: kq, dmCai: { ly_do: [{ k: 'Khác dị ứng', mo: 'Nhãn khác' }, { k: 'Khác bảo quản', mo: 'Nhiệt độ khác' }] },
    h: function (s) { return String(s); }, busy: function () {}, toast: function (s) { bao.push(s); }, baoTin: function (s) { bao.push('HỘP ' + s); },
    dmLoai: function () { return { ban: 0 }; }, dmDraw: function () {}, dmVuaTao: null,
    document: { getElementById: function (id) { return o[id] || null; }, querySelectorAll: function () { return []; } },
    api: function (m, a) { goi.push(a); return g.loi ? Promise.reject(new Error(g.loi)) : Promise.resolve({ ma: 'NVLT00999' }); } };
  vm.createContext(g);
  ['dmLyDoHtml', 'dmLyDoNoi', 'dmDoc', 'dmTao'].forEach(function (t) { vm.runInContext(ham(t), g); });
  g.cham = function (v) { o.dmLyDo.onclick({ target: { closest: function () { return { getAttribute: function () { return v; } }; } } }); };
  return g;
}

(async function () {
  var ve = { nhom: 'N', loai: 'nvl', ten: 'Kem sữa béo, Hãng Z' }, g = man(ve, { can_ly_do: 1 });
  assert.strictEqual(g.dmLyDoHtml({ can_ly_do: 0 }), '');
  assert((g.dmLyDoHtml({ can_ly_do: 1 }).match(/data-dmlydo/g) || []).length === 2);
  assert((g.dmLyDoHtml({ can_ly_do: 1 }).match(/min-height:44px/g) || []).length === 2);
  await g.dmTao();
  assert.strictEqual(g.goi.length, 0, 'thiếu lý do mà vẫn gửi');
  assert(g.bao[0] === 'cuộn' && /cùng loại/.test(g.bao[1]));

  g.dmLyDoNoi({ can_ly_do: 1 });
  g.cham('Khác dị ứng');
  assert.strictEqual(ve.ly_do, 'Khác dị ứng');
  assert(/aria-pressed="true"/.test(g.o.dmLyDo.ve) && /Nhãn khác/.test(g.o.dmLyDo.ve));
  g.cham('Khác dị ứng'); assert.strictEqual(ve.ly_do, '', 'chạm lần hai phải bỏ chọn');
  g.cham('Khác bảo quản');
  g.o.dmTen.value = 'Kem sữa béo, Hãng Q'; g.dmDoc();
  assert.strictEqual(ve.ly_do, '', 'đổi tên mà còn giữ lý do của tên cũ');
  g.cham('Khác bảo quản'); g.dmDoc();
  assert.strictEqual(ve.ly_do, 'Khác bảo quản', 'tên không đổi thì giữ lý do');
  await g.dmTao();
  assert.strictEqual(g.goi[0].ly_do, 'Khác bảo quản');
  assert(!('bo_qua_trung' in g.goi[0]));
  assert.strictEqual(ve.ly_do, '', 'tạo xong phải xoá lý do');

  var g2 = man({ nhom: 'N', loai: 'nvl', ten: 'Kem' }, null);
  g2.loi = 'Đã có mã NVLT00903 đang dùng đúng tên này.';
  await g2.dmTao();
  assert.deepStrictEqual([g2.goi.length, g2.bao], [1, ['HỘP ' + g2.loi]], 'trùng tên thì báo, không mời tạo tiếp');
  console.log('đạt');
})().catch(function (e) { console.error(e.message); process.exit(1); });
