/* Ca kiểm HÀNH VI v1191: khối Tin Zalo của màn Hôm nay của giám đốc (phần v1191 trong 58-crm.js).
 * Nạp THẬT phần v1191 cùng hopKhung thật vào DOM giả; máy chủ giả trả đúng hình dạng của zalo_gd. Tên, tin là dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/zalo_gd_1191.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  for (var j = src.indexOf('{', dau), sau = 0; j < src.length; j++) {
    if (src[j] === '{') sau++; else if (src[j] === '}' && !--sau) return src.slice(dau, j + 1);
  }
}
var NEN = doc('00-nen.js'), CRM = doc('58-crm.js');
var HAM = [layHam(NEN, 'h'), layHam(NEN, 'today'), layHam(NEN, 'dmy'), layHam(doc('07-hop-thoai.js'), 'hopKhung'), layHam(CRM, 'hngdTieuDe')].join('\n');
var MAN = CRM.slice(CRM.indexOf('/* ===== v1191'), CRM.indexOf('/* ==================== v964 Mẫu tin Zalo'));
function cuoc(i, them) { return Object.assign({ ma: 'M' + i, dau: 'd' + i, ten: 'Người ' + i, nhom: 0, muc: 'quyet', tt: 'Chờ duyệt', luc: '2026-12-29 15:00', tom_tat: 'Tóm ' + i, soan: 'Soạn ' + i, loi: '', tin: [{ ra: 0, ai: 'A', chu: 'Hỏi ' + i }] }, them || {}); }
function man(ds, them) { return Object.assign({ bat: 1, trang: 'pzl_800000000000000009', co_ma: 1, tt: { luc: '2026-12-29 15:01', ok: 1 }, ds: ds, bo: [] }, them || {}); }
function dungMoi(tra) {
  var tai = dg.taiLieuGia(), khoi = new dg.ElementGia('div'), goi = [], toast = [];
  khoi.id = 'hngdZalo'; khoi.setAttribute('id', 'hngdZalo'); khoi.parentNode = tai.body; tai.body.children.push(khoi);
  var g = { document: tai, console: console, setTimeout: function () { return 0; }, vgbManNay: function () { return function () { return true; }; }, ccChip: function (c) { return '<span class="chip">' + c + '</span>'; },
    errMsg: function (e) { return e.message; }, toast: function (m) { toast.push(m); }, confirmSheet: function () { return Promise.resolve(true); },
    api: function (d, ts) { var t = d.replace('vagabond.zalo_gd.', ''); goi.push([t, ts]); var r = tra[t]; return r instanceof Error ? Promise.reject(r) : new Promise(function (x) { setImmediate(function () { x(JSON.parse(JSON.stringify(r))); }); }); } };
  g.window = g;
  vm.runInNewContext(HAM + '\n' + MAN, g, { filename: '58-crm.js (v1191)' });
  return { g: g, tai: tai, khoi: khoi, goi: goi, toast: toast };
}
var dat = 0, hong = 0;
function bang(mo, a, b) { var x = JSON.stringify(a), y = JSON.stringify(b); if (x !== y) throw new Error(mo + ': duoc ' + x + ', mong ' + y); }
function dung(mo, dk) { if (!dk) throw new Error(mo); }
async function ca(ten, ham) { try { await ham(); dat++; console.log('  DAT   ' + ten); } catch (e) { hong++; console.log('  HONG  ' + ten + '\n        ' + e.stack); } }
function cho() { return new Promise(function (r) { setTimeout(r, 15); }); }
function chu(el) { var s = el._chu || ''; (el.children || []).forEach(function (c) { s += chu(c); }); return s; }
function q(m, c) { return m.tai.body.querySelectorAll(c); }
function bam(m, c) { var el = q(m, c)[0]; if (!el) throw new Error('khong co nut ' + c); el.dispatchEvent(dg.suKien('click', {}, el)); }
(async function () {
  await ca('người khác (máy chủ trả rỗng): khối trống hoàn toàn', async function () {
    var m = dungMoi({ cho_man: null }); await m.g.hzlTai(); bang('trống', chu(m.khoi), '');
  });
  await ca('chưa ai khai: chỉ có lời mời Nối Zalo', async function () {
    var m = dungMoi({ cho_man: { khai: 1 } }); await m.g.hzlTai(); dung('nút', chu(m.khoi).indexOf('Nối Zalo') >= 0 && q(m, '[data-hzlmo]').length === 0);
  });
  await ca('đủ 5 cuộc, 3 cuộc đầu hiện ngay, còn lại thu gọn; chữ trong tin không thành thẻ HTML', async function () {
    var ds = [0, 1, 2, 3, 4].map(function (i) { return cuoc(i); }); ds[0].tom_tat = '<b class="xau">x</b>';
    var m = dungMoi({ cho_man: man(ds) }); await m.g.hzlTai();
    bang('số dòng', q(m, '[data-hzlmo]').length, 3); dung('còn 2', chu(m.khoi).indexOf('Xem 2 cuộc nữa') >= 0); m.g.hzlHet = 1; m.g.hzlVe(); bang('đủ', q(m, '[data-hzlmo]').length, 5); bang('thẻ lạ', q(m, '.xau').length, 0);
  });
  await ca('bấm Gửi hai lần liền: một lời gọi, đúng mã, đúng dấu, đúng câu đã sửa; xong thì đóng và vẽ lại', async function () {
    var m = dungMoi({ cho_man: man([cuoc(1)]), gui: { ok: 1, bao: '', man: man([]) } }); await m.g.hzlTai(); m.g.hzlMo(0);
    var o = m.tai.getElementById('hzlSoan'); o.value = 'Câu sửa'; if (o.oninput) o.oninput();
    bam(m, '[data-hzlgui]'); bam(m, '[data-hzlgui]'); await cho();
    bang('gọi', m.goi.filter(function (x) { return x[0] === 'gui'; }), [['gui', { ma: 'M1', dau: 'd1', chu: 'Câu sửa' }]]);
    bang('đóng', q(m, '.shb').length, 0); dung('hết việc', chu(m.khoi).indexOf('Không có tin nào đang chờ') >= 0); bang('báo', m.toast, ['Đã gửi']);
  });
  await ca('đóng tấm rồi mở lại: câu đang sửa còn nguyên; gửi lỗi thì tấm không đóng', async function () {
    var m = dungMoi({ cho_man: man([cuoc(1)]), gui: new Error('Vừa có tin mới') }); await m.g.hzlTai(); m.g.hzlMo(0);
    var o = m.tai.getElementById('hzlSoan'); o.value = 'Đang gõ dở'; o.oninput(); bam(m, '.x'); m.g.hzlVe(); m.g.hzlMo(0);
    bang('còn chữ', m.g.hngdZl.ds[0].soan, 'Đang gõ dở'); bam(m, '[data-hzlgui]'); await cho();
    bang('còn mở', q(m, '.shb').length, 1); bang('báo', m.toast, ['Vừa có tin mới']);
  });
  await ca('Đang gửi, Chưa rõ: không có ô gõ, không có nút Gửi', async function () {
    for (var t of ['Đang gửi', 'Chưa rõ']) { var m = dungMoi({ cho_man: man([cuoc(1, { tt: t })]) }); await m.g.hzlTai(); m.g.hzlMo(0); bang(t, [q(m, '[data-hzlgui]').length, q(m, 'textarea').length], [0, 0]); }
  });
  await ca('Không đọc cuộc này nữa gửi đúng cờ; Không trả lời gửi cờ 0', async function () {
    for (var c of [['[data-hzltat]', 1], ['[data-hzlbo]', 0]]) { var m = dungMoi({ cho_man: man([cuoc(1)]), bo_qua: man([]) }); await m.g.hzlTai(); m.g.hzlMo(0); bam(m, c[0]); await cho(); bang(c[0], m.goi[1], ['bo_qua', { ma: 'M1', dau: 'd1', khong_doc: c[1] }]); }
  });
  await ca('Cài đặt: Lưu gửi mã một lần rồi tự thử; Tắt không gửi kèm mã; mã cũ không hiện', async function () {
    var m = dungMoi({ cho_man: man([]), luu: man([]), thu: { so: 4, du: 0 } }); await m.g.hzlTai(); m.g.hzlCai();
    bang('ô mã trống, che chữ', [m.tai.getElementById('hzlMa').value || '', m.tai.getElementById('hzlMa').getAttribute('type')], ['', 'password']);
    m.tai.getElementById('hzlMa').value = 'gia'; bam(m, '[data-hzlluu="1"]'); await cho(); await cho();
    bang('gọi', m.goi.slice(1), [['luu', { trang: 'pzl_800000000000000009', ma: 'gia', bat: 1 }], ['thu', {}]]);
    m.g.hzlCai(); bam(m, '[data-hzlluu="0"]'); await cho(); bang('tắt', m.goi[3], ['luu', { bat: 0 }]);
  });
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
