/* v1008 hộp hỏi quyền thông báo, vị trí trên điện thoại. Nạp thật phần mã trong bep/00-nen.js và hopKhung.
   Chạy: node vagabond/khung/kiem_thu/hanh_vi/quyen_dien_thoai_1008.js */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm');
var dg = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', '..', 'vagabond', 'public', 'js', 'bep');
var nen = fs.readFileSync(path.join(BEP, '00-nen.js'), 'utf8'), hop = fs.readFileSync(path.join(BEP, '07-hop-thoai.js'), 'utf8');
function cat(s, a, b) { var i = s.indexOf(a), j = s.indexOf(b, i); if (i < 0 || j < 0) throw new Error('khong thay ' + a); return s.slice(i, j); }
var MA = cat(nen, 'function pwaDaCaiRaManHinh', '/* Khoá VAPID') + cat(hop, 'function hopKhung', '/* Chon mot trong');
var dat = 0, hong = 0;
async function ca(ten, ham) { try { await ham(); dat++; console.log('  DAT  ' + ten); } catch (e) { hong++; console.log('  HONG ' + ten + '\n       ' + (e && e.stack || e)); } }
function bang(t, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(t + ': ' + JSON.stringify(a) + ' khac ' + JSON.stringify(b)); }
function tick() { return new Promise(function (r) { setTimeout(r, 5); }); }
var UA = { ios: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)', and: 'Mozilla/5.0 (Linux; Android 15)', may: 'Mozilla/5.0 (Windows NT 10.0)' };

/* o: { ua, rong, caiDat, push, tb, vt, traTb, traVt, hoiVt, trangChu } */
function may(o) {
  o = Object.assign({ ua: UA.ios, rong: 390, caiDat: 1, push: 1, tb: 'default', vt: 'prompt', traTb: 'granted', traVt: 'granted', hoiVt: 1, trangChu: 1, dangKy: 1 }, o);
  var nk = [], kho = o.kho || {}, doc = dg.taiLieuGia();
  var g = { console: console, setTimeout: setTimeout, clearTimeout: clearTimeout, Promise: Promise, document: doc, screen: { width: o.rong, height: 844 }, TC_LUOT: 1,
    tcConO: function () { return !!o.trangChu; }, h: function (s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;'); }, toast: function (t) { nk.push('toast ' + t); }, pwaB64: function () { return 1; }, errMsg: function (e) { return e.message; }, scrCc: 'Chấm công', go: function (m) { nk.push('mo ' + m); },
    localStorage: { getItem: function (k) { return kho[k] || null; }, setItem: function (k, v) { kho[k] = v; } },
    matchMedia: function () { return { matches: !!o.caiDat }; },
    navigator: { userAgent: o.ua, serviceWorker: { ready: Promise.resolve({ pushManager: { getSubscription: function () { return Promise.resolve(null); }, subscribe: function () { return Promise.resolve({ endpoint: 'x' }); } } }) },
      permissions: { query: function () { return Promise.resolve({ state: o.vt }); } },
      geolocation: { getCurrentPosition: function (ok, loi) { nk.push('hoi vi tri'); if (o.traVt === 'granted') { if (!o.vtLai) o.vt = 'granted'; ok({}); } else { o.vt = 'denied'; loi({ code: 1 }); } } } },
    api: function (d, ts) { nk.push(d.split('.').pop());
      if (d === 'vagabond.cham_cong.dong_y_them') {
        nk.push(ts.muc); if (o.luuHong) return Promise.reject(new Error('mất mạng'));
        var them = JSON.parse(ts.muc); o.dy = (o.dy || []).filter(function (x) { return them.indexOf(x) < 0; }); if (them.indexOf('vi_tri') >= 0) o.hoiVt = 1;
        return Promise.resolve({ hoi_vi_tri: o.hoiVt, dong_y_tat: o.dy });
      }
      if (o.docHong) return Promise.reject(new Error('x'));
      if (d.indexOf('dang_ky') > 0 && !o.dangKy) return Promise.reject(new Error('x')); return Promise.resolve(d.indexOf('khoa_cong') > 0 ? { khoa: 'k' } : { hoi_vi_tri: o.hoiVt, dong_y_tat: o.dy || [] }); } };
  if (o.push) { g.PushManager = function () { }; g.Notification = { get permission() { return o.tb; }, requestPermission: function () { nk.push('hoi thong bao'); o.tb = o.traTb; return Promise.resolve(o.traTb); } }; }
  g.window = g; vm.createContext(g); vm.runInContext(MA, g);
  g.nk = nk; g.kho = kho; g.o = o;
  g.hop = function () { return doc.querySelector('.sh'); };
  g.dong = function () { var s = g.hop(); return s ? s.querySelectorAll('[data-qd]').map(function (x) { return x.getAttribute('data-qd'); }) : null; };
  g.bam = async function (sel) { var s = g.hop(), n = s.querySelector(sel); var p = s.querySelector('.shb').onclick({ target: n }); var ngay = nk.slice(); await p; await tick(); return ngay; };
  return g;
}

(async function () {
  await ca('thiếu quyền nào thì ra đúng dòng đó', async function () {
    var g = may({}), t = function (o) { return g.qdThieu(Object.assign({ dien_thoai: 1, ios: 1, da_cai: 1, co_day: 1, tb: 'granted', vt: 'granted', hoi_vt: 1 }, o)).map(function (x) { return x.k + ':' + x.tt; }); };
    bang('đủ', t({}), []); bang('v1059 máy tính chỉ hỏi thông báo', [t({ dien_thoai: 0, tb: 'default', vt: 'prompt' }), t({ dien_thoai: 0, tb: 'denied' }), t({ dien_thoai: 0 }), t({ dien_thoai: 0, tb: '', co_day: 0 })], [['tb:can'], ['tb:chan'], [], []]);
    bang('iPhone chưa thêm app', t({ da_cai: 0, tb: '', co_day: 0 }), ['cai:lam']); bang('Android chưa cài vẫn hỏi được', t({ ios: 0, da_cai: 0, tb: 'default' }), ['tb:can']);
    bang('chưa hỏi', t({ tb: 'default', vt: 'prompt' }), ['tb:can', 'vt:can']); bang('đã chặn', t({ tb: 'denied', vt: 'denied' }), ['tb:chan', 'vt:chan']);
    bang('đã từ chối cho ghi vị trí thì không hỏi vị trí', t({ vt: 'prompt', hoi_vt: 0 }), []); bang('trình duyệt không có thông báo', t({ ios: 0, co_day: 0 }), ['doi_trinh_duyet:lam']);
  });
  await ca('mở trang chủ: tự nó không hỏi quyền, chỉ hiện hộp; bấm Cho phép thì hỏi thông báo NGAY trong lượt bấm rồi tới vị trí, đăng ký máy, đóng hộp', async function () {
    var g = may({}); await g.qdNhac(); await tick();
    bang('hộp', g.dong(), ['tb', 'vt']); bang('chưa hỏi gì', g.nk, ['tinh_hinh']);
    var ngay = await g.bam('[data-qdcho]');
    bang('thông báo hỏi ngay trong lượt bấm', ngay, ['tinh_hinh', 'hoi thong bao']);
    bang('thứ tự', g.nk, ['tinh_hinh', 'hoi thong bao', 'khoa_cong_khai', 'dang_ky', 'hoi vi tri', 'toast Đã bật đủ quyền cho điện thoại này.']); bang('đóng', g.hop(), null);
  });
  await ca('v1059 nhắc liên tục: bấm Để sau thì 15 phút sau nhắc lại, mở lại app là nhắc ngay dù cùng ngày, ở mọi màn; đang gõ hay đang mở hộp khác thì không chen và không gọi máy chủ', async function () {
    var kho = {}, g = may({ kho: kho }); await g.qdNhac(); await g.bam('[data-qdsau]'); bang('Để sau', g.hop(), null);
    await g.qdNhac(); bang('chưa tới 15 phút', g.hop(), null);
    g.QD_LAN = Date.now() - 15 * 60000 - 1; await g.qdNhac(); bang('sau 15 phút', g.dong(), ['tb', 'vt']);
    var m = may({ kho: kho }); await m.qdNhac(); bang('mở lại app cùng ngày', m.dong(), ['tb', 'vt']);
    var b = may({ trangChu: 0 }); await b.qdNhac(); bang('màn khác, vừa bấm xong: chưa chen', [b.hop(), b.nk], [null, []]);
    b.QD_CHAM = Date.now() - 30001; await b.qdNhac(); bang('màn khác, ngừng tay nửa phút thì nhắc', b.dong(), ['tb', 'vt']);
    var c = may({}); c.hopKhung('Hộp khác', '', ''); await c.qdNhac(); bang('hộp khác còn đó', [c.dong(), c.nk], [[], []]);
    var d = may({}); var go = { tagName: 'TEXTAREA' }; Object.defineProperty(d.document, 'activeElement', { configurable: true, get: function () { return go; } }); await d.qdNhac(); bang('đang gõ', [d.hop(), d.nk], [null, []]);
    go = null; await d.qdNhac(); bang('gõ xong thì nhắc', d.dong(), ['tb', 'vt']);
  });
  await ca('bấm Không cho phép: hộp vẽ lại, chỉ chỗ mở trong Cài đặt, không còn nút Cho phép', async function () {
    var g = may({ traTb: 'denied', traVt: 'denied' }); await g.qdNhac(); await g.bam('[data-qdcho]');
    bang('còn hai dòng', g.dong(), ['tb', 'vt']); bang('hết nút Cho phép', !!g.hop().querySelector('[data-qdcho]'), false);
    var c = g.hop().innerHTML; bang('chỉ đường', c.indexOf('Mở Cài đặt của iPhone, chọn Thông báo') >= 0 && c.indexOf('Dịch vụ định vị') >= 0, true);
  });
  await ca('iPhone vẫn báo prompt sau khi đã cho vị trí: không nhắc lại; đủ quyền thì chỉ đọc máy chủ xem còn mục đồng ý nào không', async function () {
    var kho = {}, g = may({ kho: kho, vtLai: 1 }); await g.qdNhac(); await g.bam('[data-qdcho]'); bang('đóng', g.hop(), null);
    g.QD_LAN = 0; g.nk.length = 0; await g.qdNhac(); bang('không nhắc', [g.hop(), g.nk], [null, ['tinh_hinh']]);
    var m = may({ ua: UA.may, rong: 1080, tb: 'granted' }); await m.qdNhac(); bang('máy tính đã bật', [m.hop(), m.nk], [null, ['tinh_hinh']]);
  });
  await ca('v1059 máy tính: hộp chỉ có dòng thông báo, bấm Cho phép chỉ hỏi thông báo', async function () {
    var m = may({ ua: UA.may, rong: 1080 }); await m.qdNhac(); bang('hộp', m.dong(), ['tb']);
    await m.bam('[data-qdcho]'); bang('không hỏi vị trí', [m.nk.indexOf('hoi vi tri'), m.hop()], [-1, null]);
  });
  await ca('v1059 máy đã chặn vị trí mà cài đặt không ghi vị trí: hỏi máy chủ một lần rồi thôi, không hỏi mỗi phút', async function () {
    var m = may({ tb: 'granted', vt: 'denied', hoiVt: 0 }); await m.qdNhac(); await m.qdNhac(); bang('một lần', [m.hop(), m.nk], [null, ['tinh_hinh']]);
  });
  await ca('cho phép rồi mà đăng ký máy hỏng thì nói thật, không báo đã đủ', async function () {
    var g = may({ dangKy: 0 }); await g.qdNhac(); await g.bam('[data-qdcho]');
    bang('câu báo', g.nk[g.nk.length - 1].indexOf('chưa đăng ký được') >= 0, true);
  });
  await ca('v1101 tắt mục đồng ý chấm công: máy đã đủ quyền vẫn hiện hộp mỗi lần vào app, trên điện thoại lẫn máy tính; mở hộp hay Để sau không tự lưu gì', async function () {
    var g = may({ tb: 'granted', vt: 'granted', hoiVt: 0, dy: ['vi_tri', 'thiet_bi'] }); await g.qdNhac(); bang('hai dòng', g.dong(), ['dy_vi_tri', 'dy_thiet_bi']);
    bang('nút', [g.hop().innerHTML.indexOf('>Đồng ý</button>') > 0, g.hop().innerHTML.indexOf('mỗi lần vào app') > 0], [true, true]);
    await g.bam('[data-qdsau]'); bang('Để sau không lưu', [g.hop(), g.nk], [null, ['tinh_hinh']]);
    var m = may({ ua: UA.may, rong: 1080, tb: 'granted', dy: ['anh'] }); await m.qdNhac(); bang('máy tính', m.dong(), ['dy_anh']);
    var i = may({ caiDat: 0, push: 0, dy: ['vi_tri'] }); await i.qdNhac(); bang('iPhone chưa thêm app', i.dong(), ['dy_vi_tri', 'cai']);
    var l = may({ tb: 'granted', vt: 'granted', dy: ['muc_la'] }); await l.qdNhac(); bang('mục lạ thì bỏ qua', l.hop(), null);
  });
  await ca('v1101 bấm Đồng ý và cho phép: hỏi thông báo ngay trong lượt bấm, lưu đúng mục trong hộp, đồng ý ghi vị trí xong mới hỏi quyền vị trí, đủ thì đóng và không nhắc nữa', async function () {
    var g = may({ hoiVt: 0, dy: ['vi_tri', 'thiet_bi'] }); await g.qdNhac(); bang('dòng', g.dong(), ['dy_vi_tri', 'dy_thiet_bi', 'tb']);
    var ngay = await g.bam('[data-qdcho]'); bang('trong lượt bấm', ngay, ['tinh_hinh', 'hoi thong bao']);
    bang('thứ tự', g.nk.slice(2), ['khoa_cong_khai', 'dang_ky', 'dong_y_them', '["vi_tri","thiet_bi"]', 'hoi vi tri', 'toast Đã lưu đồng ý và bật đủ quyền. Giờ Vào ca, Ra ca được.']); bang('đóng', g.hop(), null);
    g.QD_LAN = 0; await g.qdNhac(); bang('hết nhắc', g.hop(), null);
  });
  await ca('v1101 đồng ý rồi mà chặn quyền vị trí: hộp còn đúng dòng chỉ cách mở; lưu hỏng thì hộp còn nguyên, bấm lại được', async function () {
    var g = may({ tb: 'granted', traVt: 'denied', hoiVt: 0, dy: ['vi_tri'] }); await g.qdNhac(); await g.bam('[data-qdcho]'); bang('còn vị trí', g.dong(), ['vt']);
    var l = may({ tb: 'granted', vt: 'granted', hoiVt: 0, dy: ['thiet_bi'], luuHong: 1 }); await l.qdNhac(); await l.bam('[data-qdcho]');
    bang('còn nguyên', [l.dong(), l.nk[l.nk.length - 1]], [['dy_thiet_bi'], 'toast mất mạng']); l.o.luuHong = 0; await l.bam('[data-qdcho]'); bang('bấm lại được', l.hop(), null);
  });
  await ca('v1101 Đọc đủ nội dung mở màn Chấm công, không lưu gì; đang đọc lời đồng ý thì hộp không chen', async function () {
    var g = may({ tb: 'granted', vt: 'granted', dy: ['anh'] }); await g.qdNhac(); await g.bam('[data-qddoc]'); bang('mở màn', [g.hop(), g.nk], [null, ['tinh_hinh', 'mo Chấm công']]);
    var d = may({ dy: ['anh'] }), b = d.document.createElement('button'); b.setAttribute('data-ccdyok', '1'); d.document.body.appendChild(b); await d.qdNhac(); bang('đang đọc', [d.hop(), d.nk], [null, []]);
  });
  await ca('v1101 rời app quá một phút rồi quay lại là nhắc ngay; rời vài giây hay máy tính chuyển tab thì giữ nhịp 15 phút; máy chủ hỏng không gọi dồn', async function () {
    var g = may({ tb: 'granted', vt: 'granted', dy: ['anh'] }); await g.qdNhac(); await g.bam('[data-qdsau]');
    g.qdRaVao(true, 1000); g.qdRaVao(false, 20000); await g.qdNhac(); bang('vài giây', g.hop(), null);
    g.qdRaVao(true, 1000); g.qdRaVao(false, 61000); await g.qdNhac(); bang('một phút', g.dong(), ['dy_anh']);
    var m = may({ ua: UA.may, rong: 1080, tb: 'granted', dy: ['anh'] }); await m.qdNhac(); await m.bam('[data-qdsau]'); m.qdRaVao(true, 1000); m.qdRaVao(false, 900000); await m.qdNhac(); bang('máy tính', m.hop(), null);
    var h = may({ docHong: 1 }); await h.qdNhac().catch(function () { }); await h.qdNhac().catch(function () { }); bang('một lần', h.nk, ['tinh_hinh']);
  });
  console.log('Tong: ' + dat + ' dat, ' + hong + ' hong');
  process.exit(hong ? 1 : 0);
})();
