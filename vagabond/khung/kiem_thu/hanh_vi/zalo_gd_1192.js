/* Ca kiểm HÀNH VI v1192: dòng Zalo của giám đốc cuối màn Hôm nay của giám đốc (phần v1192 trong 58-crm.js).
 * Nạp THẬT phần v1192 cùng hopKhung thật vào DOM giả; máy chủ giả trả đúng hình dạng của zalo_gd. Tên, tin là dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/zalo_gd_1192.js */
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
var MAN = CRM.slice(CRM.indexOf('/* ===== v1192'), CRM.indexOf('/* ==================== v964 Mẫu tin Zalo'));
function cuoc(i, them) { return Object.assign({ ma: 'M' + i, dau: 'd' + i, ten: 'Người ' + i, nhom: 0, muc: 'quyet', tt: 'Chờ duyệt', luc: '2026-12-29 15:00', tom_tat: 'Tóm ' + i, soan: 'Soạn ' + i, loi: '', tin: [{ ra: 0, ai: 'A', chu: 'Hỏi ' + i }] }, them || {}); }
function man(ds, them) { return Object.assign({ bat: 1, trang: 'pzl_800000000000000009', co_ma: 1, tt: { luc: '2026-12-29 15:01', ok: 1 }, ds: ds, bo: [] }, them || {}); }
function dungMoi(tra) {
  var tai = dg.taiLieuGia(), khoi = new dg.ElementGia('div'), goi = [], toast = [], hoi = [];
  khoi.id = 'hngdZalo'; khoi.setAttribute('id', 'hngdZalo'); khoi.parentNode = tai.body; tai.body.children.push(khoi);
  var g = { document: tai, console: console, setTimeout: function () { return 0; }, vgbManNay: function () { return function () { return true; }; }, ccChip: function (c) { return '<span class="chip">' + c + '</span>'; },
    errMsg: function (e) { return e.message; }, toast: function (m) { toast.push(m); }, confirmSheet: function () { return Promise.resolve(true); }, hoiChon: function (a, b, ds) { hoi.push(ds.map(function (x) { return x.k; })); return Promise.resolve(g.chonK); },
    api: function (d, ts) { var t = d.replace('vagabond.zalo_gd.', ''); goi.push([t, ts]); var r = tra[t]; return r instanceof Error ? Promise.reject(r) : new Promise(function (x) { setImmediate(function () { x(JSON.parse(JSON.stringify(r))); }); }); } };
  g.window = g;
  vm.runInNewContext(HAM + '\n' + MAN, g, { filename: '58-crm.js (v1192)' });
  return { g: g, tai: tai, khoi: khoi, goi: goi, toast: toast, hoi: hoi };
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
  await ca('chưa ai khai: chỉ có lời mời Nối Zalo, bấm vào Cài đặt', async function () {
    var m = dungMoi({ cho_man: { khai: 1 } }); await m.g.hzlTai(); dung('nút', chu(m.khoi).indexOf('Nối Zalo') >= 0 && q(m, '[data-hzlcai]').length === 1);
  });
  await ca('v1310: có tin chờ, tin soạn sẵn, tin máy đã gửi thì màn cũng không đòi duyệt: một dòng, một nút Cài đặt, không lộ chữ trong tin', async function () {
    var m = dungMoi({ cho_man: man([cuoc(1), cuoc(2)], { nv: 9, hen: [{ ma: 'H1', tt: 'Chờ duyệt', chu: 'Tin hẹn', nguoi: 'X', k: '', hen: '2026-12-30 08:00' }], da_gui: [{ luc: '2026-12-30 08:00', ten: 'Y', chu: 'Đã đáp' }] }) }); await m.g.hzlTai();
    var c = chu(m.khoi); bang('nút', [q(m, 'button').length, q(m, '[data-hzlcai]').length], [1, 1]);
    ['Tóm 1', 'Soạn 1', 'Người 1', 'Tin hẹn', 'Đã đáp', 'Duyệt', 'chờ trả lời'].forEach(function (x) { dung('không có ' + x, c.indexOf(x) < 0); });
    dung('nói máy đang làm gì', c.indexOf('Máy tự trả lời 9 chat nhân viên. Đọc tin lần cuối 15:01') >= 0); bang('chỉ gọi một lần', m.goi.length, 1);
  });
  await ca('v1310: đọc tin hỏng, đang tắt, chưa chọn chat, tải lỗi đều nói rõ', async function () {
    for (var x of [[man([], { tt: { luc: '2026-12-29 15:01', ok: 0, chu: 'Mã hết hạn' } }), 'Mã hết hạn'], [man([], { bat: 0 }), 'Đang tắt'], [man([], { nv: 0 }), 'Chưa chọn chat nhân viên']]) { var m = dungMoi({ cho_man: x[0] }); await m.g.hzlTai(); dung(x[1], chu(m.khoi).indexOf(x[1]) >= 0); }
    m = dungMoi({ cho_man: new Error('Mất mạng') }); await m.g.hzlTai(); dung('lỗi', chu(m.khoi).indexOf('Mất mạng') >= 0 && q(m, '[data-hzltai]').length === 1);
  });
  await ca('v1310 Cài đặt, Thêm cuộc không đọc: chọn trong các cuộc đang chờ, một lời gọi, đúng mã, đúng dấu; bỏ chọn thì không gọi', async function () {
    var m = dungMoi({ cho_man: man([cuoc(1), cuoc(2)]), bo_qua: man([cuoc(1)]) }); await m.g.hzlTai(); m.g.hzlCai();
    bam(m, '[data-hzlche]'); await cho(); bang('chưa chọn', m.goi.length, 1);
    m.g.chonK = 'M2'; bam(m, '[data-hzlche]'); await cho(); await cho(); bang('danh sách', m.hoi[1], ['M1', 'M2']); bang('gọi', m.goi.slice(1), [['bo_qua', { ma: 'M2', dau: 'd2', khong_doc: 1 }]]);
    bang('đóng', q(m, '.shb').length, 0);
  });
  await ca('Cài đặt: Lưu gửi mã một lần rồi tự thử; Tắt không gửi kèm mã; mã cũ không hiện', async function () {
    var m = dungMoi({ cho_man: man([]), luu: man([]), thu: { so: 4, du: 0 } }); await m.g.hzlTai(); m.g.hzlCai();
    bang('ô mã trống, che chữ', [m.tai.getElementById('hzlMa').value || '', m.tai.getElementById('hzlMa').getAttribute('type')], ['', 'password']);
    m.tai.getElementById('hzlMa').value = 'gia'; bam(m, '[data-hzlluu="1"]'); await cho(); await cho();
    bang('gọi', m.goi.slice(1), [['luu', { trang: 'pzl_800000000000000009', ma: 'gia', bat: 1 }], ['thu', {}]]);
    m.g.hzlCai(); bam(m, '[data-hzlluu="0"]'); await cho(); bang('tắt', m.goi[3], ['luu', { bat: 0 }]);
  });
  await ca('v1405 Gọi Claude: ô mã che chữ, không hiện mã cũ; chỉ gửi khi có sửa; lỗi hiện rõ; Ngừng gọi gửi đúng một lệnh; chưa nối Zalo thì chưa có phần này', async function () {
    var DC = 'https://api.anthropic.com/v1/claude_code/routines/trig_gia123/fire', m = dungMoi({ cho_man: { khai: 1 } });
    await m.g.hzlTai(); m.g.hzlCai(); dung('chưa nối', !m.tai.getElementById('hzlGoiMa'));
    m = dungMoi({ cho_man: man([], { goi: { co: 0, dia_chi: '', luc: '', loi: '' } }), luu: man([], { goi: { co: 1, dia_chi: DC, luc: '', loi: '' } }), thu: { so: 1, du: 0 } });
    await m.g.hzlTai(); m.g.hzlCai();
    bang('che chữ', m.tai.getElementById('hzlGoiMa').getAttribute('type'), 'password'); bang('chưa khai thì không có nút ngừng', q(m, '[data-hzlgoibo]').length, 0);
    m.tai.getElementById('hzlGoiDc').value = DC; m.tai.getElementById('hzlGoiMa').value = 'ma-gia'; bam(m, '[data-hzlluu="1"]'); await cho(); await cho();
    bang('gửi', m.goi[1], ['luu', { trang: 'pzl_800000000000000009', ma: '', bat: 1, goi_dia_chi: DC, goi_ma: 'ma-gia' }]);
    m.g.hzlCai(); dung('đang bật', chu(m.tai.body).indexOf('Đang bật, chưa có tin nào phải gọi') >= 0); bang('mã cũ không hiện', m.tai.getElementById('hzlGoiMa').value || '', '');
    bam(m, '[data-hzlluu="1"]'); await cho(); await cho(); bang('không sửa thì không gửi', m.goi[3][1], { trang: 'pzl_800000000000000009', ma: '', bat: 1 });
    m.g.hzlCai(); bam(m, '[data-hzlgoibo]'); await cho(); bang('ngừng', m.goi[5], ['luu', { goi_bo: 1 }]);
    m = dungMoi({ cho_man: man([], { goi: { co: 1, dia_chi: DC, luc: '2026-12-29 15:02', loi: 'Mã hỏng giả' } }) }); await m.g.hzlTai(); m.g.hzlCai(); dung('lỗi', chu(m.tai.body).indexOf('Mã hỏng giả') >= 0);
  });
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
