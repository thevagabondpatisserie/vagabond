/* Ca kiểm HÀNH VI v1020: thẻ "Thuế GTGT và ký hiệu hoá đơn" ở Cài đặt, Cuối ngày.
 *
 * Chạy THẬT phần màn Cuối ngày của 17-cai-dat.js trên DOM giả, máy chủ giả. Dữ liệu bịa.
 *   node vagabond/khung/kiem_thu/hanh_vi/thue_ky_hieu_1020.js
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');
var TEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '17-cai-dat.js');
var GOC = require('./quyen_vao_that.cjs') + '\n' + fs.readFileSync(TEP, 'utf8');
var HET = GOC.indexOf('async function scrDiemBan()');
if (HET < 0) throw new Error('khong thay cho het man Cuoi ngay');

function man(o) {
  var tai = dg.taiLieuGia(), khung = new dg.ElementGia('div');
  tai.body.appendChild(khung);
  var m = { goi: [], hoi: [], bao: [], khung: khung, doc: tai };
  var may = { bat: 1, gio: '23:00', diem: [], bat_hddt_chung: 1, bat_ky_chung: 1,
    thue: { den: '2026-12-31', tu_10: '2027-01-01', ky_nay: '1C26THU', nam_sau: 2027, ky_sau: '1C27THU' } };
  Object.assign(may, o.may || {});
  var g = {S:{user:"thu@example.invalid"},
    document: tai, console: console, Date: Date, String: String, Object: Object, JSON: JSON, Promise: Promise,
    h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
    today: function () { return '2026-12-24'; }, busy: function () {}, toast: function () {},
    kmHangChip: function (s) { return s; }, posChipNut: function (a, t) { return '<button ' + a + '>' + t + '</button>'; },
    go: function (f) { return f(); },
    baoTin: function (s) { m.bao.push(s); },
    xacNhan: function (s) { m.hoi.push(s); return Promise.resolve(o.dongY !== false); },
    frame: function (t, html, them) { khung.innerHTML = html + ((them || {}).footer || ''); return khung; },
    api: function (duong, ts) {
      m.goi.push([duong.split('.').pop(), ts]);
      if (/kiem_ky_hieu/.test(duong)) return o.loi ? Promise.reject(new Error('m-invoice không trả lời')) :
        Promise.resolve({ ky_nay: '1C26THU', co_nay: 1, ky_sau: '1C27THU', co_sau: o.coSau || 0 });
      if (/luu_cai_dat/.test(duong)) may.thue = Object.assign({}, may.thue, { den: ts.thue_8_den });
      return Promise.resolve(JSON.parse(JSON.stringify(may)));
    }
  };
  g.window = g;
  vm.createContext(g);
  vm.runInContext(GOC.slice(0, HET), g, { filename: '17-cai-dat.js' });
  m.g = g;
  return m;
}
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
/* Dòng kết quả của một ký hiệu, sau khi bấm Kiểm dải mới. */
function dongKq(m, ky) {
  return m.doc.getElementById('cdKyHieuKq').children.map(chu).filter(function (t) { return t.indexOf(ky) >= 0; }).join('|');
}
function cho() { return new Promise(function (r) { setTimeout(r, 5); }); }
function dung(mo, dk) { if (!dk) throw new Error(mo); }
function bang(mo, a, b) { a = JSON.stringify(a); b = JSON.stringify(b); if (a !== b) throw new Error(mo + ': được ' + a + ', mong ' + b); }
var hong = 0;
async function ca(ten, ham) {
  try { await ham(); console.log('  DAT   ' + ten); }
  catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.message); }
}
function doiNgay(m, v) { var o = m.doc.getElementById('cdThueDen'); o.value = v; o.onchange(); }
function luu(m) { return m.g.document.getElementById('cdLuu').onclick(); }
function thueGui(m) { return m.goi.filter(function (x) { return x[0] === 'luu_cai_dat_cuoi_ngay'; }).map(function (x) { return x[1].thue_8_den; }); }

(async function () {
  await ca('mở màn: thấy ngày đổi 10%, ký hiệu nay và sau', async function () {
    var m = man({}); await m.g.scrCaiDatCuoiNgay(); var t = chu(m.khung);
    ['01/01/2027', '10%', '1C26THU', '1C27THU'].forEach(function (c) { dung('thiếu ' + c, t.indexOf(c) >= 0); });
    bang('ô ngày', m.doc.getElementById('cdThueDen').getAttribute('value'), '2026-12-31');
  });
  await ca('lưu việc khác: không hỏi về thuế, gửi đúng hạn đang có', async function () {
    var m = man({}); await m.g.scrCaiDatCuoiNgay(); await luu(m); await cho();
    bang('không hỏi', m.hoi.length, 0); bang('gửi', thueGui(m), ['2026-12-31']);
  });
  await ca('gia hạn: chữ đổi theo ngày mới, hỏi lại rồi mới lưu', async function () {
    var m = man({}); await m.g.scrCaiDatCuoiNgay(); doiNgay(m, '2027-06-30');
    dung('chữ theo ngày mới', chu(m.khung).indexOf('01/07/2027') >= 0);
    await luu(m); await cho();
    dung('câu hỏi có hai ngày', m.hoi.length === 1 && /31\/12\/2026[^]*30\/06\/2027/.test(m.hoi[0]));
    bang('gửi', thueGui(m), ['2027-06-30']);
  });
  await ca('không đồng ý thì không lưu gì', async function () {
    var m = man({ dongY: false }); await m.g.scrCaiDatCuoiNgay(); doiNgay(m, '2027-06-30'); await luu(m); await cho();
    bang('không gửi', thueGui(m), []);
  });
  await ca('kiểm dải mới: chưa mở thì chỉ việc cho kế toán; đã mở thì nói đã mở', async function () {
    var m = man({}); await m.g.scrCaiDatCuoiNgay(); await m.doc.getElementById('cdKyHieuKiem').onclick();
    dung('chưa mở', dongKq(m, '1C27THU').indexOf('chưa mở') >= 0 && dongKq(m, '1C26THU').indexOf('đã mở') >= 0);
    m = man({ coSau: 1 }); await m.g.scrCaiDatCuoiNgay(); await m.doc.getElementById('cdKyHieuKiem').onclick();
    dung('đã mở', dongKq(m, '1C27THU').indexOf('đã mở') >= 0);
  });
  await ca('m-invoice không trả lời: báo lỗi, không nói là chưa mở', async function () {
    var m = man({ loi: 1 }); await m.g.scrCaiDatCuoiNgay(); await m.doc.getElementById('cdKyHieuKiem').onclick();
    bang('báo', m.bao, ['m-invoice không trả lời']);
    dung('không kết luận', chu(m.khung).indexOf('chưa mở') < 0);
  });
  await ca('chưa khai ký hiệu trong cấu hình m-invoice: không hiện nút kiểm, phần thuế vẫn hiện', async function () {
    var m = man({ may: { thue: { den: '2026-12-31', ky_nay: '', nam_sau: 2027, ky_sau: '' } } }); await m.g.scrCaiDatCuoiNgay();
    dung('không nút', !m.doc.getElementById('cdKyHieuKiem')); dung('còn thuế', chu(m.khung).indexOf('10%') >= 0);
  });
  process.exit(hong ? 1 : 0);
})();
