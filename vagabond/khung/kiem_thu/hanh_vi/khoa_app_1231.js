/* v1231 điện thoại chưa bật thông báo thì khoá app, chừa Vào ca, Ra ca; đơn chờ duyệt trong phân hệ Nhân sự.
 * Chạy NGUYÊN app_bep.js, máy chủ giả, dữ liệu giả: node vagabond/khung/kiem_thu/hanh_vi/khoa_app_1231.js */
'use strict';
const { moApp, nghi, bang, don, nha } = require('./nhac_duyet_1196.js');
const TH = 'vagabond.thong_bao.tinh_hinh', HOP = 'vagabond.nhac_duyet_ns.cua_toi', DS = 'vagabond.yeu_cau_ns.ds_duyet';
const IOS = v => 'Mozilla/5.0 (iPhone; CPU iPhone OS ' + v + ' like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1';
const CR = 'Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/140.0 Mobile/15E148 Safari/604.1';
const ZALO = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Zalo iOS/600';
const AND = 'Mozilla/5.0 (Linux; Android 15; K) AppleWebKit/537.36 Chrome/140.0 Mobile Safari/537.36', WIN = 'Mozilla/5.0 (Windows NT 10.0) Chrome/140.0';
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; } catch (e) { hong++; console.log('HONG ' + ten + '\n  ' + (e && e.stack || e)); } }
const khoa = m => m.tl.querySelector('#qdKhoa');
const nen = m => m.tl.querySelector('#vgb').getAttribute('inert') != null;
/* o: { ua, daCai, quyen, khoa_app, may_iphone, hong } */
async function mo(o, them) {
  const tra = Object.assign({ [TH]: { hoi_vi_tri: 0, dong_y_tat: [], khoa_app: 'khoa_app' in o ? o.khoa_app : 1, may_iphone: o.may_iphone || 0 } }, them);
  if (o.hong) delete tra[TH];
  const m = await moApp('/bep', '', { ua: o.ua, daCai: o.daCai, quyen: o.quyen, tra });
  if (o.hong) m.chay('var cuApi = rawCall; rawCall = function (a, b) { return a === "' + TH + '" ? Promise.reject(new Error("mất mạng")) : cuApi(a, b); };');
  if (o.khongDay) m.chay('delete window.PushManager');
  nha(m); await m.chay('qdKhoaDo()'); await nghi();
  return m;
}
async function bam(m, q) { const n = khoa(m).querySelector(q); if (!n) throw new Error('không thấy ' + q); const p = khoa(m).onclick({ target: n }); const ngay = (m.g.__hoi || []).length; await p; await nghi(); return ngay; }
/* Hộp hỏi quyền của máy: trả lời tra, đổi quyền thật sự của máy. */
function hoi(m, tra) { m.g.__hoi = []; m.g.Notification.requestPermission = () => { m.g.__hoi.push(1); m.g.Notification.permission = tra; return Promise.resolve(tra); }; }

(async function () {
  await ca('khoá đúng máy tự bật được, không khoá máy không có cách nào bật', async function () {
    const L = [
      ['iPhone app ghim chưa hỏi', { ua: IOS('18_7'), daCai: 1 }, true], ['iPhone app ghim đã chặn', { ua: IOS('18_7'), daCai: 1, quyen: 'denied' }, true],
      ['iPhone app ghim đã bật', { ua: IOS('18_7'), daCai: 1, quyen: 'granted' }, false], ['Safari chưa ghim', { ua: IOS('18_7') }, true],
      ['Safari mà người này đã bật ở app ghim', { ua: IOS('18_7'), may_iphone: 1 }, false], ['iPhone iOS 16.3', { ua: IOS('16_3') }, false], ['iPhone iOS 15', { ua: IOS('15_8') }, false],
      ['iPhone iOS 16.4', { ua: IOS('16_4') }, true], ['app ghim trên iOS cũ, không có thông báo', { ua: IOS('16_3'), daCai: 1, khongDay: 1 }, false],
      ['Android chưa hỏi', { ua: AND }, true], ['Android đã chặn', { ua: AND, quyen: 'denied' }, true], ['Android đã bật', { ua: AND, quyen: 'granted' }, false],
      ['Android trình duyệt không có thông báo', { ua: AND, khongDay: 1 }, false], ['máy tính chưa bật', { ua: WIN }, false],
      ['tắt công tắc, chưa có hồ sơ, hệ chưa gửi được', { ua: AND, khoa_app: 0 }, false], ['máy chủ hỏng', { ua: AND, hong: 1 }, false]];
    const ra = [];
    for (const [ten, o, mong] of L) { const m = await mo(o); if (!!khoa(m) !== mong || nen(m) !== mong) ra.push(ten); }
    bang('sai ở', ra, []);
    const m = await mo({ ua: WIN });
    bang('phép quyết định tự chặn máy tính', [0, 1].map(d => m.g.__k.chay('qdPhaiKhoa')({ bat_khoa: 1, dien_thoai: d, co_day: 1, tb: 'default' })), [false, true]);
  });
  await ca('đang khoá: đi màn nào cũng khoá, Chấm công và màn mở ra từ đó thì dùng được, rời Chấm công thì khoá lại', async function () {
    const m = await mo({ ua: AND });
    const den = async c => { m.chay(c + '; render()'); await nghi(); return [!!khoa(m), nen(m)]; };
    bang('Cài đặt', await den('S.stack = [scrHome, scrAccount]; S.duong = ["", ""]; S.cuon = [0, 0]'), [true, true]);
    bang('một lớp thôi', m.tl.querySelectorAll('#qdKhoa').length, 1);
    await bam(m, '[data-qdkcc]');
    bang('bấm Vào ca, Ra ca', [m.chay('S.stack[S.stack.length - 1] === scrCc'), !!khoa(m), nen(m)], [true, false, false]);
    bang('màn con của Chấm công', await den('S.stack.push(scrAccount); S.duong.push(""); S.cuon.push(0)'), [false, false]);
    bang('về trang chủ', await den('S.stack = [scrHome]; S.duong = [""]; S.cuon = [0]'), [true, true]);
    bang('không có nút bỏ qua', ['[data-qdsau]', '[data-x]'].map(q => !!khoa(m).querySelector(q)), [false, false]);
  });
  await ca('bấm Bật thông báo: hỏi quyền ngay trong lượt bấm, cho phép thì mở app, từ chối thì vẫn khoá và chỉ cách gỡ', async function () {
    let m = await mo({ ua: AND }); hoi(m, 'granted');
    bang('hỏi ngay', await bam(m, '[data-qdkbat]'), 1); bang('mở', [khoa(m), nen(m)], [null, false]);
    m = await mo({ ua: IOS('18_7'), daCai: 1 }); hoi(m, 'denied');
    await bam(m, '[data-qdkbat]');
    bang('chặn', [!!khoa(m), !!khoa(m).querySelector('[data-qdkbat]'), !!khoa(m).querySelector('[data-qdkxem]')], [true, false, true]);
    if (khoa(m).innerHTML.indexOf('Mở Cài đặt của iPhone') < 0) throw new Error('thiếu bước gỡ chặn');
    await bam(m, '[data-qdkxem]'); bang('kiểm lại khi còn chặn', !!khoa(m), true);
    m.g.Notification.permission = 'granted'; await bam(m, '[data-qdkxem]'); bang('gỡ chặn xong', khoa(m), null);
  });
  await ca('các bước chỉ đường đúng trình duyệt đang mở', async function () {
    const b = async ua => { const m = await mo({ ua }); return [khoa(m).querySelectorAll('[data-qdbuoc]').length, khoa(m).innerHTML.indexOf('bằng Safari') >= 0, khoa(m).innerHTML.indexOf('cạnh địa chỉ') >= 0, !!khoa(m).querySelector('[data-qdkcc]')]; };
    bang('Safari', await b(IOS('18_7')), [3, false, false, true]); bang('Chrome', await b(CR), [3, false, true, true]); bang('Zalo', await b(ZALO), [4, true, false, true]);
  });
  await ca('đang khoá thì hộp nhắc duyệt, hộp nhắc quyền không chen vào', async function () {
    const m = await mo({ ua: AND }, { [HOP]: { nhan: 1, dong: [don('Y1')] } });
    m.chay('DY_LAN = 0; dyNhac(); qdNhac()'); await nghi();
    bang('hộp', m.tl.querySelectorAll('.sh').length, 0);
  });
  const NS = 'S.stack = [function () { scrNhom({ k: "NS", ten: "Nhân sự", mau: "#000" }); }]; S.duong = [""]; S.cuon = [0]; VGB_HUB.NSCC = VGB_HUB.NSCC || {}; vgbChiaNhom = function () { return []; }; render()';
  await ca('phân hệ Nhân sự: đơn chờ mình duyệt nằm ở Việc cần làm, tối đa ba dòng, bấm là mở đúng đơn; hết đơn thì không có khối; đọc hỏng vẫn có đường vào', async function () {
    const D = ['Y1', 'Y2', 'Y3', 'Y4'].map(x => don(x));
    const m = await mo({ ua: WIN }, { [HOP]: { nhan: 1, dong: D }, [DS]: { hom_nay: '2026-12-29', dong: D } });
    m.chay(NS); await nghi();
    const o = () => m.tl.querySelector('#dyKhoi');
    bang('dòng', o().querySelectorAll('[data-dymo]').map(x => x.getAttribute('data-dymo')), ['Y1', 'Y2', 'Y3']);
    if (o().innerHTML.indexOf('Duyệt cả 4 đơn') < 0 || o().innerHTML.indexOf('4 đơn quá 24 giờ') < 0) throw new Error('thiếu số đơn');
    m.chay('window.__di = []; vgbGo = function (k) { window.__di.push(k); }');
    const bamK = q => m.g.__k.chay('dyKhoiBam')({ target: o().querySelector(q) });
    bang('không phải ô của khối', m.g.__k.chay('dyKhoiBam')({ target: m.tl.querySelector('#vgb') }), 0);
    bamK('[data-dymo="Y2"]'); bang('mở đúng đơn', [m.g.__di, m.chay('dyMo'), m.chay('dyS.tt')], [['NSDY'], 'Y2', 'cho']);
    bamK('[data-dykhoi]'); bang('xem hết', [m.g.__di.length, m.chay('dyMo')], [2, '']);
    const m2 = await mo({ ua: WIN }, { [HOP]: { nhan: 0, dong: [] } }); m2.chay(NS); await nghi();
    bang('không có đơn', m2.tl.querySelector('#dyKhoi').innerHTML, '');
    const m3 = await mo({ ua: WIN }); m3.chay('S.chamCong = { cho_duyet: 2 }; var c3 = rawCall; rawCall = function (a, b) { return a === "' + HOP + '" ? Promise.reject(new Error("x")) : c3(a, b); }; ' + NS); await nghi();
    bang('đọc hỏng', !!m3.tl.querySelector('#dyKhoi').querySelector('[data-dykhoi]'), true);
  });
  console.log(dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
