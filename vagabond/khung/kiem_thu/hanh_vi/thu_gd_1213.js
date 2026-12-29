/* Ca kiểm HÀNH VI v1213: khối Thư của màn Hôm nay của giám đốc (phần v1213 trong 58-crm.js).
 * Nạp THẬT phần v1213 cùng hopKhung thật vào DOM giả; máy chủ giả trả đúng hình dạng của thu_gd. Tên, thư là dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/thu_gd_1213.js */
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
var HAM = [layHam(NEN, 'h'), layHam(NEN, 'today'), layHam(NEN, 'dmy'), layHam(doc('07-hop-thoai.js'), 'hopKhung'), layHam(CRM, 'hngdTieuDe'), layHam(CRM, 'hzlLuc'), layHam(CRM, 'hzlHop')].join('\n');
var MAN = CRM.slice(CRM.indexOf('/* ===== v1213'), CRM.indexOf('/* ===== v1192'));
function dungMoi(tra) {
  var tai = dg.taiLieuGia(), khoi = new dg.ElementGia('div'), goi = [], toast = [];
  khoi.id = 'hngdThu'; khoi.setAttribute('id', 'hngdThu'); khoi.parentNode = tai.body; tai.body.children.push(khoi);
  var g = { document: tai, console: console, busy: function () {}, vgbVeGiuO: function (o, s) { o.innerHTML = s; }, setTimeout: function () { return 0; }, vgbManNay: function () { return function () { return true; }; }, ccChip: function (c) { return '<span class="chip">' + c + '</span>'; },
    errMsg: function (e) { return e.message; }, toast: function (m) { toast.push(m); }, confirmSheet: function () { return Promise.resolve(true); },
    api: function (d, ts) { var t = d.replace('vagabond.thu_gd.', ''); goi.push([t, ts]); var r = tra[t]; return r instanceof Error ? Promise.reject(r) : new Promise(function (x) { setImmediate(function () { x(JSON.parse(JSON.stringify(r))); }); }); } };
  g.window = g;
  vm.runInNewContext(HAM + '\n' + MAN, g, { filename: '58-crm.js (v1213)' });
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
  var MOT = { tm: 'INBOX', uid: 7, ten: 'A', tieu_de: 'T', luc: '2026-12-29 07:00', spam: 0, muc: 'xu_ly', tom_tat: 'Tóm' };
  function man(ds, them) { return Object.assign({ bat: 1, dia_chi: 'sep@vi-du.test', luc: '2026-12-29 07:05', tu: '2026-12-28 07:05', loi: '', ds: ds, de_biet: 3, bo: 0 }, them || {}); }
  await ca('người khác: khối trống hoàn toàn', async function () { var m = dungMoi({ cho_man: null }); await m.g.hthTai(); bang('trống', chu(m.khoi), ''); });
  await ca('chưa nối: chỉ có lời mời, chưa có ô tìm', async function () {
    for (var d of [{ khai: 1 }, man([], { bat: 0 })]) { var m = dungMoi({ cho_man: d }); await m.g.hthTai(); dung('mời', chu(m.khoi).indexOf('Nối hộp thư') >= 0); bang('ô tìm', q(m, '#hthQ').length, 0); }
  });
  await ca('đang đọc lần đầu, có lỗi, không có thư: mỗi lúc một câu', async function () {
    for (var c of [[{ luc: '' }, 'Đang đọc và tóm tắt lần đầu'], [{ luc: '', loi: 'Hộp thư đang lỗi' }, 'Hộp thư đang lỗi'], [{}, 'Không có thư mới nào']]) { var m = dungMoi({ cho_man: man([], c[0]) }); await m.g.hthTai(); dung(c[1], chu(m.khoi).indexOf(c[1]) >= 0); }
    var x = dungMoi({ cho_man: new Error('Mất mạng') }); await x.g.hthTai(); dung('hỏng', chu(x.khoi).indexOf('Mất mạng') >= 0);
  });
  await ca('4 thư đầu hiện ngay, còn lại thu gọn; chữ trong thư không thành thẻ HTML', async function () {
    var ds = [1, 2, 3, 4, 5, 6].map(function (i) { return Object.assign({}, MOT, { uid: i }); }); ds[0].tom_tat = '<b class="xau">x</b>'; ds[1].ten = '<i class="xau">y</i>';
    var m = dungMoi({ cho_man: man(ds) }); await m.g.hthTai(); bang('dòng', q(m, '[data-hthmo]').length, 4); dung('còn 2', chu(m.khoi).indexOf('Xem 2 thư nữa') >= 0);
    m.g.hthHet = 1; m.g.hthVe(); bang('đủ', q(m, '[data-hthmo]').length, 6); bang('thẻ lạ', q(m, '.xau').length, 0);
  });
  await ca('tìm rồi bấm một dòng: gọi đúng chữ, đúng thư; thân thư là chữ thuần; thư Spam có cảnh báo', async function () {
    var m = dungMoi({ cho_man: man([MOT]), tim: { q: 'tiktok', ds: [Object.assign({}, MOT, { tm: 'INBOX.Spam', uid: 9, spam: 1, tom_tat: undefined, muc_thu: 'Spam' })], tong: 1, het: 1 }, xem: { ten: 'B', dia_chi: 'b@x.test', tieu_de: 'T', chu: '<img class="xau">', tep: ['a.pdf'], luc: '2026-12-29 07:00', muc_thu: 'Spam', spam: 1 } });
    await m.g.hthTai(); m.tai.getElementById('hthQ').value = ' tiktok '; await m.g.hthTim(); bam(m, '[data-hthkq]'); await cho();
    bang('gọi', m.goi.slice(1), [['tim', { q: 'tiktok' }], ['xem', { tm: 'INBOX.Spam', uid: 9 }]]); bang('thẻ lạ', q(m, '.xau').length, 0);
    dung('cảnh báo, tên tệp', chu(m.tai.body).indexOf('Thư nằm ở mục Spam') >= 0 && chu(m.tai.body).indexOf('a.pdf') >= 0);
  });
  await ca('tìm không thấy, chưa tìm hết: nói đúng; dưới hai chữ thì không gọi', async function () {
    var m = dungMoi({ cho_man: man([]), tim: { q: 'xy', ds: [], tong: 0, het: 0 } }); await m.g.hthTai(); m.tai.getElementById('hthQ').value = 'x'; await m.g.hthTim(); bang('không gọi', m.goi.length, 1);
    m.tai.getElementById('hthQ').value = 'xy'; await m.g.hthTim(); dung('chưa hết', chu(m.tai.body).indexOf('Chưa thấy thư nào có chữ này. Hộp thư lớn nên chưa tìm hết') >= 0);
  });
  await ca('cài đặt: ô mật khẩu che chữ, luôn trống; bấm Lưu hai lần đi một lời gọi; sai thì tấm còn mở, chữ còn nguyên', async function () {
    var m = dungMoi({ cho_man: man([]), luu: man([]) }); await m.g.hthTai(); m.g.hthCai(); var o = m.tai.getElementById('hthMk');
    bang('ô', [o.value || '', o.getAttribute('type'), o.getAttribute('autocomplete')], ['', 'password', 'new-password']); o.value = 'gia';
    bam(m, '[data-hthluu]'); bam(m, '[data-hthluu]'); await cho(); bang('gọi', m.goi.slice(1), [['luu', { dia_chi: 'sep@vi-du.test', mat_khau: 'gia' }]]); bang('đóng', q(m, '.shb').length, 0);
    m = dungMoi({ cho_man: man([]), luu: new Error('sai mật khẩu') }); await m.g.hthTai(); m.g.hthCai(); m.tai.getElementById('hthMk').value = 'gia'; bam(m, '[data-hthluu]'); await cho();
    bang('còn mở', [q(m, '.shb').length, m.tai.getElementById('hthMk').value, m.toast], [1, 'gia', ['sai mật khẩu']]);
  });
  await ca('tắt gọi đúng một việc; chưa bật thì không có nút Tắt', async function () {
    var m = dungMoi({ cho_man: man([]), tat: man([], { bat: 0 }) }); await m.g.hthTai(); m.g.hthCai(); bam(m, '[data-hthtat]'); await cho(); bang('gọi', m.goi.slice(1), [['tat', {}]]); m.g.hthCai(); bang('nút', q(m, '[data-hthtat]').length, 0);
  });
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
