/* v1389: chụp và đo thẻ Gợi ý có Đề xuất tháng, chạy đúng 80-chi-phi-meta.js với API giả lập.
 * Bằng chứng loại "tệp trong repo, API giả lập, CSS nền của app". Không thay ảnh trên site thật.
 * Chạy: node cong_cu/chup_de_xuat_thang_1389.cjs /thu/muc/anh
 */
'use strict';
var fs = require('fs'), path = require('path'), pw = require('playwright');
var BEP = path.join(__dirname, '..', 'vagabond', 'public', 'js', 'bep'), RA = process.argv[2] || '/tmp';
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(ten) {
  for (var t of fs.readdirSync(BEP).sort()) {
    var s = doc(t), dau = s.search(new RegExp('^(?:async )?function ' + ten + '\\(', 'm'));
    if (dau < 0) continue;
    for (var j = s.indexOf('{', dau), sau = 0; j < s.length; j++) {
      if (s[j] === '{') sau++; else if (s[j] === '}' && !--sau) return s.slice(dau, j + 1);
    }
  }
  throw new Error('Khong thay ham ' + ten);
}
var n = doc('00-nen.js'), a = n.indexOf('var CSS = `') + 11, CSS = n.slice(a, n.indexOf('`;', a));
var FX = {
  tong_hop: { tu: '2026-12-19', den: '2027-01-01', luc: '2027-01-02 09:05', chi_so: 'don', tong: { tien: 12000000, tin: 320, don: 84, doanh_thu: 52000000 }, tai_khoan: [{ ma: 'act_1', ten: 'Tài khoản mẫu' }],
    goi_y: [{ ma: 'tang:1', loai: 'tot', tieu_de: 'Tăng ngân sách Bánh mẫu A', ly_do: '14 ngày qua có 20 đơn, giá mỗi đơn thấp hơn mức chung.', hanh_dong: null }], duoc_danh_dau: 1, co_ma_sua: 1 },
  de_xuat_thang: { thang: '2027-01', thang_nay: '2027-01', cac_thang: ['2026-12', '2027-01', '2027-02'], duoc_sua: 1, luc: 'L', noi_dung: 'Giảm ngân sách Bánh mẫu B từ 200k còn 100k | Giá mỗi đơn cao gấp đôi mức chung.\nThay hình cho nhóm Bánh mẫu C | Khách xem nhiều, ít người nhắn.',
    viec: [{ ma: 'x', tieu_de: 'Giảm ngân sách Bánh mẫu B từ 200k còn 100k', ly_do: 'Giá mỗi đơn cao gấp đôi mức chung.', trang_thai: null }, { ma: 'y', tieu_de: 'Thay hình cho nhóm Bánh mẫu C', ly_do: 'Khách xem nhiều, ít người nhắn.', trang_thai: { loai: 'Đã chỉnh', luc: '2027-01-02 09:30' } }] }
};
var STUB = 'var S={stack:[1],roles:["Marketing"]};var root=document.getElementById("vgb");function frame(t,x){root.innerHTML="<div class=\\"vh\\"><button class=\\"ic\\">&#8249;</button><b>"+h(t)+"</b><span class=\\"ic\\"></span></div><div class=\\"vb\\" id=\\"vgbBody\\">"+x+"</div>";return document.getElementById("vgbBody");}' +
  'function api(m){return Promise.resolve(JSON.parse(JSON.stringify(FX[m.split(".").pop()])));}function toast(){}function errMsg(e){return e.message;}function qvChan(){return false;}function qvLoi(){return false;}function vgbODangGo(){return null;}function vgbVeGiuO(g,x){g.innerHTML=x;}';
(async function () {
  var b = await pw.chromium.launch(), hong = [];
  for (var [w, cao] of [[390, 844], [1280, 800]]) {
    var t = await b.newPage({ viewport: { width: w, height: cao }, deviceScaleFactor: 2 });
    t.on('pageerror', function (e) { hong.push(e.message); });
    await t.setContent('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><style>' + CSS + '</style><div id="vgb"></div>');
    await t.addScriptTag({ content: 'var FX=' + JSON.stringify(FX) + ';' + STUB + ['h', 'ngayNgan', 'cp2Chip', 'cp2HangChip'].map(layHam).join('\n') + doc('15-khuon-danh-sach.js') + doc('80-chi-phi-meta.js') });
    for (var che of ['xem', 'sua']) {
      await t.evaluate(function (c) { QCM.tab = 'gy'; QCM.n = '14'; return qcmScrMoi().then(function () { return new Promise(function (r) { setTimeout(r, 100); }); }).then(function () { if (c === 'sua') document.querySelector('[data-qcgdx=sua]').click(); }); }, che);
      var d = await t.evaluate(function () {
        var o = document.getElementById('qcgThang'), r = [];
        if (document.scrollingElement.scrollWidth > innerWidth + 1) r.push('cuộn ngang');
        o.querySelectorAll('button,textarea').forEach(function (x) { if (x.getBoundingClientRect().height < 43.5) r.push('thấp: ' + x.textContent); });
        o.querySelectorAll('*').forEach(function (x) { if (x.textContent.trim() && parseFloat(getComputedStyle(x).fontSize) < 13) r.push('chữ nhỏ: ' + x.textContent.slice(0, 20)); });
        return r;
      });
      d.forEach(function (x) { hong.push(w + ' ' + che + ' ' + x); });
      await t.screenshot({ path: path.join(RA, '1389-' + w + '-' + che + '.png'), fullPage: true });
    }
  }
  await b.close();
  console.log(hong.length ? 'HỎNG ' + hong.join(' | ') : 'ĐẠT'); process.exit(hong.length ? 1 : 0);
})().catch(function (e) { console.log(e); process.exit(1); });
