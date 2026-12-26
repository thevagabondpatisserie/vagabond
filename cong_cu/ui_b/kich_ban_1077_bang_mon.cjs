/* v1077: bảng Chọn món ở Tính tiền dựng dần khi cuộn (quầy 26/12 "mất 5 tới 6 giây mới sổ menu").
 * posSheetMon nằm trong closure: chạy với --app là bản app_bep.js có thêm dòng
 * window.posSheetMon = posSheetMon; ngay trước hàm đó.
 *   CHAM=6 node cong_cu/ui_b/chup.cjs --che-do bat --khung 390x844 --app <bản> --kich-ban cong_cu/ui_b/kich_ban_1077_bang_mon.cjs
 * In dòng BANG_MON: thời gian mở, vẽ lại (ms) và kết quả cuộn, giữ chỗ, tìm, lọc nhóm, bấm món ở cuối bảng. */
'use strict';
async function mo(t) {
  await t.waitForTimeout(300);
  var cdp = await t.context().newCDPSession(t);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: +(process.env.CHAM || 1) });
  var kq = await t.evaluate(async function (N) {
    var NH = ['Bánh mì', 'Viennoiserie', 'Entremet', 'Đồ uống', 'Cookie', 'Tart'], dem = {};
    function lay(con) {
      var ds = [];
      for (var i = 0; i < N; i++) ds.push({ value: 'MON-' + i, label: 'Bánh mẫu số ' + i, icon: '🎂', img: '', gia: 45000, nhom: NH[i % 6], phu: '45.000 đ · MON-' + i, tim: 'MON-' + i, con: con && i % 3 ? con : null });
      return ds;
    }
    function khung() { return new Promise(function (r) { requestAnimationFrame(function () { setTimeout(r, 0); }); }); }
    function l() { return document.querySelector('.sh .shl'); }
    function dong() { return l().querySelectorAll('.shi').length; }
    function dau() { var m = l().getBoundingClientRect().top; return Array.from(l().querySelectorAll('.shi')).find(function (r) { return r.getBoundingClientRect().bottom > m + 1; }).textContent.match(/MON-\d+/)[0]; }
    var ra = {}, t0 = performance.now();
    var b = window.posSheetMon(lay(0), function (o) { dem[o.value] = (dem[o.value] || 0) + 1; return dem[o.value]; }, null, function (m) { return dem[m] || 0; });
    await khung(); ra.mo = Math.round(performance.now() - t0); ra.dong_dau = dong();
    t0 = performance.now(); b.capNhat(lay(5)); await khung(); ra.ve_lai = Math.round(performance.now() - t0);
    for (var k = 0; k < 40 && dong() < 200; k++) { l().scrollTop = l().scrollHeight; await khung(); await khung(); }
    ra.cuon = dong(); l().scrollTop = 6000; await khung(); await khung();
    var truoc = dau(), so = dong(); b.capNhat(lay(7)); await khung(); ra.giu_cho = [truoc, dau()]; ra.giu_dong = [so, dong()];
    for (k = 0; k < 60 && dong() < N; k++) { l().scrollTop = l().scrollHeight; await khung(); await khung(); }
    ra.het = dong();
    var cuoi = l().querySelectorAll('.shi')[N - 1]; cuoi.click(); await new Promise(function (r) { setTimeout(r, 400); });
    ra.bam_cuoi = [dem['MON-' + (N - 1)], l().querySelectorAll('.shi')[N - 1].querySelector('b').textContent];
    var o = document.querySelector('.sh input'); o.value = 'MON-' + (N - 2); o.dispatchEvent(new Event('input')); await khung();
    ra.tim_mon_cuoi = [dong(), l().scrollTop];
    o.value = ''; o.dispatchEvent(new Event('input')); await khung(); ra.xoa_tim = dong();
    document.querySelector('.sh [data-nh="Tart"]').click(); await khung(); ra.nhom = dong();
    for (k = 0; k < 10; k++) { l().scrollTop = l().scrollHeight; await khung(); await khung(); }
    ra.nhom_het = [dong(), Math.floor(N / 6)];
    document.querySelector('.sh [data-nh=""]').click(); await khung();
    return ra;
  }, 540);
  console.log('BANG_MON ' + JSON.stringify(kq));
}
module.exports = [{ ten: 'bang-mon', cho: '.gwrap', mo: mo, du_lieu: {} }];
