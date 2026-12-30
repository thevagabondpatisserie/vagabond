/* v1234 thẻ hỏi khi quên Ra ca. Chạy NGUYÊN app_bep.js, máy chủ giả, dữ liệu giả.
 *   node vagabond/khung/kiem_thu/hanh_vi/quen_ra_1234.js */
'use strict';
const { moApp, nghi, bang } = require('./nhac_duyet_1196.js');
const CHON = 'vagabond.quen_ra.chon';
const the = o => ({ ma: 'L1', dau: 'ra', ten_ngay: 'Hôm qua', ten_ca: 'Sáng Mẫu', co: '05:58', chon: Object.assign({ phep: 1, khong_luong: 1, chu_phep: 'Bạn đang có 4 ngày phép.' }, o) });
const nut = c => (c.match(/data-ccqr="(\w+)"/g) || []).map(x => x.slice(11, -1));
let dat = 0, hong = 0;
async function ca(ten, f) { try { await f(); dat++; } catch (e) { hong++; console.log('HONG ' + ten + '\n  ' + (e && e.stack || e)); } }
async function mo(o) {
  const m = await moApp('/cham-cong', '', { tra: { [CHON]: { da_co: 0, cau: 'Đã trừ 1 ngày phép cho Hôm qua.' } } });
  m.g.__x = the(o); m.g.__hoi = []; m.g.__dong = true; m.g.__ve = 0;
  m.chay('ccKq = { thieu: window.__x }; confirmSheet = function (a, b, c) { window.__hoi.push([a, b, c]); return Promise.resolve(window.__dong); }; go = function () { window.__ve++; }; S.stack = [scrCc];');
  return m;
}
const goi = m => m.goi.filter(x => x.m === CHON).map(x => x.a);
(async function () {
  await ca('thẻ có đúng nút theo máy chủ cho', async function () {
    const m = await mo(), ve = o => { m.g.__x = the(o); return m.chay('ccTheThieu(window.__x)'); };
    const c = ve();
    bang('hai nút', nut(c), ['phep', 'khong_luong']);
    bang('câu chữ', ['Hôm qua chưa bấm Ra ca', '05:58', 'Bạn đang có 4 ngày phép.', 'Trừ 1 ngày phép', 'Nghỉ không lương'].map(x => c.indexOf(x) >= 0), [true, true, true, true, true]);
    bang('hết phép', nut(ve({ phep: 0, chu_phep: 'Tháng này không còn ngày phép để trừ.' })), ['khong_luong']);
    m.g.__x = { ma: 'L1', dau: 'ra', ten_ngay: 'Hôm qua', ten_ca: 'Sáng Mẫu', co: '05:58' };
    bang('không hỏi thì thẻ cũ, không nút', nut(m.chay('ccTheThieu(window.__x)')), []);
  });
  await ca('hỏi lại rồi mới ghi; bấm Thôi thì không gửi', async function () {
    const m = await mo();
    m.g.__dong = false; m.chay('ccChonQuenRa("phep")'); await nghi();
    bang('thôi', [m.g.__hoi.length, goi(m).length], [1, 0]);
    m.g.__dong = true; m.chay('ccChonQuenRa("khong_luong")'); await nghi();
    bang('gửi đúng', goi(m), [{ ma: 'L1', cach: 'khong_luong' }]);
    bang('báo và vẽ lại', [m.toast.length, m.g.__ve], [1, 1]);
  });
  await ca('bấm hai lần liền chỉ gửi một lượt; rời màn rồi thì không kéo về', async function () {
    const m = await mo();
    m.chay('ccChonQuenRa("phep"); ccChonQuenRa("khong_luong"); S.stack = [scrHome];'); await nghi();
    bang('một lượt', goi(m), [{ ma: 'L1', cach: 'phep' }]);
    bang('không vẽ lại', m.g.__ve, 0);
  });
  await ca('điện thoại cũ hỏi đổi máy: Đúng thì hỏi lại rồi gửi 1, Không phải tôi gửi 0; không có đơn chờ thì không có thẻ', async function () {
    const m = await mo(), DM = 'vagabond.doi_may.tra_loi', g = () => m.goi.filter(x => x.m === DM).map(x => [x.a.ma, x.a.dung]);
    bang('không có đơn', m.chay('ccTheDoiMay(null)'), '');
    bang('đủ hai nút', (m.chay('ccTheDoiMay({ ma: "D1", luc: "09:12" })').match(/data-ccdm="\d"/g) || []), ['data-ccdm="1"', 'data-ccdm="0"']);
    m.chay('ccKq = { doi_may: { ma: "D1", luc: "09:12" } }');
    m.g.__dong = false; m.chay('ccDoiMay(1)'); await nghi(); bang('thôi', g(), []);
    m.g.__dong = true; m.chay('ccDoiMay(1)'); await nghi(); m.chay('ccDoiMay(0)'); await nghi();
    bang('gửi', g(), [['D1', 1], ['D1', 0]]); bang('chỉ hỏi lại khi đổi thật', m.g.__hoi.length, 2);
  });
  await ca('màn duyệt: đơn hệ thống tự duyệt có nút từ chối lại, đơn thường đã duyệt thì không', async function () {
    const m = await mo(), d = o => m.chay('dyThe(' + JSON.stringify(Object.assign({ ma: 'T1', ho_ten: 'Mẫu Một', ten_loai: 'Tăng ca', ten_ngay: 'Hôm qua', tt: 'Đã duyệt', mau: 'g' }, o)) + ')');
    const c = d({ bo_duyet: 1, tu_duyet: 'Hệ thống tự duyệt: cả ngày làm thật 9 giờ, tăng ca 1 giờ.' });
    bang('có nút và lý do', [/data-dytc="T1"/.test(c), /data-dyok/.test(c), c.indexOf('làm thật 9 giờ') > 0], [true, false, true]);
    bang('đơn người duyệt', /data-dytc|data-dyok/.test(d({})), false);
  });
  console.log(dat + ' ca dat, ' + hong + ' ca hong');
  process.exit(hong ? 1 : 0);
})();
