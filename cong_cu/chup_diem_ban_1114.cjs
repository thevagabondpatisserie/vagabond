/* v1114: ô Điểm tích lũy trên trang gọi món tại bàn, bản Vue thật, máy chủ giả, dữ liệu bịa.
 * Đo: 390 px không tràn, nút từ 44 điểm, chữ trong thẻ Club từ 13 điểm.
 * Chạy: node cong_cu/chup_diem_ban_1114.cjs /thu/muc/anh   Mã trả 0 đạt, 1 hỏng, 2 thiếu Playwright. */
'use strict';
var cp = require('child_process'), path = require('path'), pw;
try { pw = require('playwright'); } catch (e) { console.log('THIẾU Playwright'); process.exit(2); }
var RA = process.argv[2] || '/tmp', CONG = 8794, K = 'c14c0648854b57a1', GOC = 'http://127.0.0.1:' + CONG;
var the, bill;
function dat(dung) {
  bill = dung ? { khoa: 'b1', tong: 130000, diem: 130000 } : { khoa: 'b1', tong: 260000 };
  the = dung ? { so_du: 54500, toi_da: 0, da_tru: 130000, tien: 130000, ly_do: '' } : { so_du: 184500, toi_da: 130000, da_tru: 0, tien: 130000, ly_do: '' };
}
function tra(ten) {
  if (ten === 'con_tren_quay_web') return { ngay: '2026-12-27', cap_nhat: '2026-12-27 19:00', quay: [{ ma: 'TCV', ten: 'District 1', ten_ngan: 'District 1', dia_chi: 'Địa chỉ mẫu', mon: [{ ma: 'M1', ten: 'Bánh mẫu', gia: 90000, anh: '', con: 3, nhom: 'Bánh lạnh' }], do_uong: [] }] };
  if (ten === 'mo_ban') return { ok: 1, diem: 'TCV', ten: 'District 1', ban: 8, mo_cua: 1, gio: '7:00 - 22:00' };
  if (ten === 'trang_thai') return { ok: 1, trang_thai: 'Đã nhận', nhan_luc: '18:44', luc: '18:42', tam_tinh: 260000, bill: bill, mon: [{ ten: 'Bánh mẫu', sl: 2, tc: [], gia: 90000, tien: 180000 }, { ten: 'Trà mẫu', sl: 1, tc: [], gia: 80000, tien: 80000 }] };
  if (ten === 'ds') return { ok: 1, dang_nhap: 1, sdt: '0909 *** 412', co_hoa_don: 1, chon: null, ds: [], tv: { trang_thai: 'gan', sdt: '0909 *** 412' }, diem: the };
  if (ten === 'dung_diem' || ten === 'bo_diem') { dat(ten === 'dung_diem'); return { ok: 1, diem: the, tong: bill.tong }; }
}
(async function () {
  var mc = cp.spawn('python3', [path.join(__dirname, 'xem_thu_web_vue.py'), String(CONG)], { stdio: 'ignore' }), b, p, loi = [];
  try {
    for (var i = 0; i < 80; i++) { try { await fetch(GOC + '/web_moi/banh'); break; } catch (e) { await new Promise(function (r) { setTimeout(r, 150); }); } }
    b = await pw.chromium.launch();
    p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    p.setDefaultTimeout(10000);
    await p.route('**/*', async function (r) {
      var u = r.request().url();
      if (!u.startsWith(GOC)) return r.abort();
      var m = /\/api\/method\/vagabond\.(?:kiem_kho|goi_mon_ban|uu_dai_ban|tich_diem_ban)\.(\w+)/.exec(u), kq = m && tra(m[1]);
      return kq ? r.fulfill({ contentType: 'application/json', body: JSON.stringify({ message: kq }) }) : r.continue();
    });
    await p.addInitScript(function () { sessionStorage.setItem('vgb-goi-ban-TCV-8', JSON.stringify([{ ma: 'TQ-1', token: 'a'.repeat(32) }])); });
    dat(false);
    await p.goto(GOC + '/web_moi/banh?diem=TCV&ban=8&k=' + K + '#/in-store', { waitUntil: 'load' });
    await p.click('#gbBarDonChu');
    async function chup(ten) {
      await p.waitForTimeout(700);
      await p.$eval('#gbDiem', function (o) { o.scrollIntoView({ block: 'center' }); });
      await p.waitForTimeout(200);
      await p.screenshot({ path: path.join(RA, ten + '.png') });
      loi = loi.concat(await p.evaluate(function (ten) {
        var ra = [], n = document.querySelector('#gbDiem'), r = n.getBoundingClientRect();
        if (document.documentElement.scrollWidth > innerWidth) ra.push(ten + ': tràn ngang');
        if (r.height < 44) ra.push(ten + ': nút cao ' + r.height);
        document.querySelectorAll('#gbDiem b,#gbDiem small,#gbDiem em,#gbDiemTru span').forEach(function (x) { if (parseFloat(getComputedStyle(x).fontSize) < 13) ra.push(ten + ': chữ nhỏ ' + x.textContent); });
        return ra;
      }, ten));
    }
    await p.waitForSelector('#gbDiem');
    await chup('khach-1-truoc');
    await p.click('#gbDiem');
    await p.waitForSelector('#gbDiemTru');
    await p.waitForTimeout(4500);
    await chup('khach-2-da-dung');
  } catch (e) { loi.push(String(e && e.message).slice(0, 1500)); }
  if (loi.length && p) await p.screenshot({ path: path.join(RA, 'khach-loi.png') }).catch(function () {});
  if (b) await b.close();
  mc.kill();
  console.log(loi.length ? 'HỎNG\n' + loi.join('\n') : 'ĐẠT');
  process.exit(loi.length ? 1 : 0);
})();
