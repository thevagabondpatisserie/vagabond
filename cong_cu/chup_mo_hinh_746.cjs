/* v746: chụp và đo màn Cài đặt trợ lý, phần Mô hình AI (thẻ chọn, khung cảnh báo,
 * sheet chọn mô hình) trên Chromium 390x844, chạy ĐÚNG mã 35-tro-ly.js cùng các hàm
 * nền (sheet, posChipNut, kmHangChip) với API giả lập, CSS nền của app. Dữ liệu giả.
 *
 * Đo trong phần Mô hình AI (sheet chung chỉ đo chiều cao dòng chọn): không cuộn ngang; nút, dòng chọn cao từ 44
 * điểm; chữ từ 13 điểm. Thử thêm: chọn một mô hình thì thẻ đổi tên và báo Chưa lưu;
 * Lưu cấu hình gửi đúng mã mô hình; chọn Theo hệ thống gửi theo_he_thong.
 * Chạy: node cong_cu/chup_mo_hinh_746.cjs /thu/muc/anh
 * Mã trả 0: đạt; 1: có số đo hỏng; 2: thiếu Playwright/Chromium.
 */
'use strict';
var fs = require('fs'), path = require('path');
var GOC = path.resolve(__dirname, '..'), BEP = path.join(GOC, 'vagabond', 'public', 'js', 'bep');
var RA = process.argv[2] || '/tmp';
var pw;
try { pw = require('playwright'); } catch (e) { console.log('THIẾU Playwright, chưa đo được'); process.exit(2); }
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
function layHam(src, ten) {
  var dau = src.search(new RegExp('(?:async )?function ' + ten + '\\('));
  if (dau < 0) throw new Error('Khong thay ham ' + ten);
  var i = src.indexOf('{', dau), sau = 0;
  for (var j = i; j < src.length; j++) {
    if (src[j] === '{') sau++;
    else if (src[j] === '}') { sau--; if (!sau) return src.slice(dau, j + 1); }
  }
  throw new Error('Ham ' + ten + ' khong dong ngoac');
}
var NEN = doc('00-nen.js');
var a = NEN.indexOf('var CSS = `') + 'var CSS = `'.length, CSS = NEN.slice(a, NEN.indexOf('`;', a));
var TL = doc('35-tro-ly.js');
var HAM = ['h', 'num', 'sheet', 'vgbChuan', 'vgbKhop'].map(function (t) { return layHam(NEN, t); })
  .concat([layHam(doc('02-trang-chu.js'), 'vgbBoDau'), layHam(doc('09-tinh-tien-quay.js'), 'posChipNut'), layHam(doc('13-khuyen-mai.js'), 'kmHangChip')])
  .concat(['var tlcD = null;', layHam(TL, 'scrTroLyCaiDat'), layHam(TL, 'tlcVe'), layHam(TL, 'tlcGiuO'), layHam(TL, 'tlcChonMh'), layHam(TL, 'tlcLuu')])
  .join('\n');
var STUB = [
  'var root = document.getElementById("vgb"); var GUI = null; var CD = null; var BAO = [];',
  'function frame(t, html, o) { o = o || {}; root.innerHTML = "<div class=\\"vh\\"><b>" + h(t) + "</b></div><div class=\\"vb\\" id=\\"vgbBody\\">" + html + "</div>" + (o.footer || ""); return document.getElementById("vgbBody"); }',
  'function busy() {} function toast() {} function baoTin(m) { BAO.push(m); }',
  'var DS = [{id:"claude-sonnet-5-5",ten:"Claude Sonnet 5.5",mo_ta:"Cân bằng giữa chất lượng và chi phí.",dong:"sonnet",mac_dinh:1},',
  ' {id:"claude-sonnet-5",ten:"Claude Sonnet 5",mo_ta:"Cân bằng giữa chất lượng và chi phí.",dong:"sonnet",mac_dinh:0},',
  ' {id:"claude-opus-5-5",ten:"Claude Opus 5.5",mo_ta:"Hiểu sâu, viết kỹ hơn. Chậm hơn và đắt hơn Sonnet.",dong:"opus",mac_dinh:0},',
  ' {id:"claude-opus-4-8",ten:"Claude Opus 4.8",mo_ta:"Hiểu sâu, viết kỹ hơn. Chậm hơn và đắt hơn Sonnet.",dong:"opus",mac_dinh:0},',
  ' {id:"claude-haiku-5-5",ten:"Claude Haiku 5.5",mo_ta:"Nhanh và rẻ nhất. Hợp câu trả lời ngắn, dễ sai ở việc khó.",dong:"haiku",mac_dinh:0},',
  ' {id:"claude-fable-5-2",ten:"Claude Fable 5.2",mo_ta:"Mạnh nhất, đắt nhất. Chỉ dùng khi bộ phận kỹ thuật dặn.",dong:"fable",mac_dinh:0}];',
  'function api(m, a) { if (m === "vagabond.tro_ly.cai_dat") return Promise.resolve(JSON.parse(JSON.stringify(CD)));',
  '  if (m === "vagabond.tro_ly.danh_sach_mo_hinh") return Promise.resolve({ds: DS, loi: ""});',
  '  if (m === "vagabond.tro_ly.luu_cai_dat") { GUI = a; return Promise.resolve(JSON.parse(JSON.stringify(CD))); }',
  '  return Promise.reject(new Error("API giả lập thiếu " + m)); }',
  'function cd(them) { return Object.assign({bat:1,co_khoa:1,mo_hinh:"",mo_hinh_mac_dinh:"claude-sonnet-5-5",mo_hinh_ten:"",mo_hinh_mac_dinh_ten:"Claude Sonnet 5.5",',
  '  mo_hinh_canh_bao:null,luot_ngay:30,luot_thang:1500,da_hoi_hom_nay:3,da_hoi_thang_nay:120,bao_loi_thang_nay:0,vai_duoc_hoi:["Giám đốc"]}, them || {}); }',
].join('\n');

async function chay() {
  var b = await pw.chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  var trang = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  var loi = [], hong = [];
  trang.on('pageerror', function (e) { loi.push(e.message); });
  await trang.setContent('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + CSS + '</style></head><body><div id="vgb"></div></body></html>');
  await trang.addScriptTag({ content: STUB + '\n' + HAM });
  async function doDo(ten, chon, chiCao) {
    var kq = await trang.evaluate(function (chon) {
      var r = { tran: document.scrollingElement.scrollWidth > window.innerWidth + 1, nhoNut: [], nhoChu: [], thieu: 0 };
      var goc = Array.prototype.slice.call(document.querySelectorAll(chon));
      if (!goc.length) r.thieu = 1;
      goc.forEach(function (g) {
        Array.prototype.slice.call(g.querySelectorAll('button, [role=button], [role=option], input')).forEach(function (n) {
          var rc = n.getBoundingClientRect();
          if (rc.width && rc.height < 43.5) r.nhoNut.push((n.textContent || n.id || '').trim().slice(0, 30) + ' ' + Math.round(rc.height));
        });
        var tw = document.createTreeWalker(g, NodeFilter.SHOW_TEXT);
        while (tw.nextNode()) {
          var t = tw.currentNode, s = (t.nodeValue || '').trim();
          if (!s || !t.parentElement) continue;
          var px = parseFloat(getComputedStyle(t.parentElement).fontSize);
          if (px < 12.95 && t.parentElement.getBoundingClientRect().width) r.nhoChu.push(s.slice(0, 24) + ' ' + px);
        }
      });
      return r;
    }, chon);
    if (kq.thieu) hong.push(ten + ': không thấy ' + chon);
    if (kq.tran) hong.push(ten + ': cuộn ngang');
    if (kq.nhoNut.length) hong.push(ten + ': nút thấp hơn 44: ' + kq.nhoNut.join(' | '));
    if (kq.nhoChu.length && !chiCao) hong.push(ten + ': chữ dưới 13: ' + kq.nhoChu.join(' | '));
  }
  async function chup(ten) { await trang.screenshot({ path: path.join(RA, ten + '.png'), fullPage: false }); }
  function dung(ten, dk) { if (!dk) hong.push(ten); }

  // 1. Theo hệ thống, cuộn tới phần Mô hình AI.
  await trang.evaluate('CD = cd(); scrTroLyCaiDat();');
  await trang.waitForTimeout(200);
  await trang.evaluate('document.getElementById("tlcMhThe").scrollIntoView({block:"center"})');
  await doDo('746-1-theo-he-thong', '#tlcMhThe');
  dung('thẻ ghi Theo hệ thống', (await trang.textContent('#tlcMhThe')).indexOf('Theo hệ thống') >= 0);
  await chup('746-1-theo-he-thong');

  // 2. Mở sheet chọn.
  await trang.click('[data-tlcmh]');
  await trang.waitForTimeout(200);
  /* Sheet là thành phần chung của app (nút đóng 26 điểm, dòng phụ 12 điểm), PR này không đổi:
     chỉ đo chiều cao dòng chọn và cuộn ngang. */
  await doDo('746-2-sheet', '.shl', 1);
  var dong = await trang.$$eval('.shi', function (ds) { return ds.map(function (d) { return d.textContent; }); });
  dung('sheet có 7 dòng (Theo hệ thống + 6 mô hình), thấy ' + dong.length, dong.length === 7);
  dung('dòng đầu là Theo hệ thống', (dong[0] || '').indexOf('Theo hệ thống') === 0);
  dung('không hiện mã nội bộ claude-', dong.join(' ').indexOf('claude-') < 0);
  await chup('746-2-sheet');

  // 3. Chọn Opus 5.5: thẻ đổi tên, báo Chưa lưu; Lưu gửi đúng mã.
  await trang.click('.shi:has-text("Claude Opus 5.5")');
  await trang.waitForTimeout(150);
  var the = await trang.textContent('#tlcMhThe');
  dung('thẻ đổi sang Claude Opus 5.5', the.indexOf('Claude Opus 5.5') >= 0 && the.indexOf('Chưa lưu') >= 0);
  await trang.evaluate('document.getElementById("tlcMhThe").scrollIntoView({block:"center"})');
  await chup('746-3-da-chon');
  await trang.click('#tlcLuu');
  await trang.waitForTimeout(150);
  dung('Lưu gửi mo_hinh claude-opus-5-5', (await trang.evaluate('GUI && GUI.mo_hinh')) === 'claude-opus-5-5');

  // 4. Đang chọn riêng, chọn lại Theo hệ thống: Lưu gửi theo_he_thong.
  await trang.evaluate('CD = cd({mo_hinh:"claude-opus-5-5", mo_hinh_ten:"Claude Opus 5.5"}); GUI = null; scrTroLyCaiDat();');
  await trang.waitForTimeout(150);
  await trang.click('[data-tlcmh]');
  await trang.waitForTimeout(150);
  await trang.click('.shi >> nth=0');
  await trang.waitForTimeout(150);
  await trang.click('#tlcLuu');
  await trang.waitForTimeout(150);
  dung('Lưu gửi theo_he_thong', (await trang.evaluate('GUI && GUI.mo_hinh')) === 'theo_he_thong');

  // 5. Không đổi mô hình: Lưu gửi rỗng (giữ nguyên).
  await trang.evaluate('CD = cd({mo_hinh:"claude-opus-5-5", mo_hinh_ten:"Claude Opus 5.5"}); GUI = null; scrTroLyCaiDat();');
  await trang.waitForTimeout(150);
  await trang.click('#tlcLuu');
  await trang.waitForTimeout(150);
  dung('không đổi thì gửi rỗng', (await trang.evaluate('GUI && GUI.mo_hinh')) === '');

  // 6. Cảnh báo tự thay mô hình bị ngừng.
  await trang.evaluate('CD = cd({mo_hinh_canh_bao:{cu:"Claude Sonnet 5.5", moi:"Claude Sonnet 6"}}); scrTroLyCaiDat();');
  await trang.waitForTimeout(150);
  await trang.evaluate('document.getElementById("tlcMhThe").scrollIntoView({block:"center"})');
  await doDo('746-4-canh-bao', '#tlcMhThe');
  dung('khung cảnh báo nói bản đang tự dùng', (await trang.textContent('#tlcMhCanh')).indexOf('Claude Sonnet 6') >= 0);
  dung('cảnh báo nằm trong thẻ bấm, một dòng (luật 2b.17)', await trang.evaluate('!!document.querySelector("[data-tlcmh] #tlcMhCanh") && document.getElementById("tlcMhCanh").getBoundingClientRect().height < 44'));
  dung('giải thích dài thu vào Xem thêm', await trang.evaluate('(function(){var x=document.querySelector("#tlcMhThe details"); return !!x && !x.open && x.textContent.indexOf("tắt cảnh báo") >= 0;})()'));

  await trang.evaluate('document.getElementById("tlcMhThe").scrollIntoView({block:"center"})');
  await chup('746-4-canh-bao');

  // 7. Codex #684: gõ khoá mới, sửa hạn mức, bật tắt rồi chọn mô hình: các ô đang gõ không bị trả về cũ, Lưu gửi đủ.
  await trang.evaluate('CD = cd(); GUI = null; scrTroLyCaiDat();');
  await trang.waitForTimeout(150);
  await trang.fill('#tlcKhoa', 'khoa-moi-gia');
  await trang.fill('#tlcNgay', '45');
  await trang.fill('#tlcThang', '2000');
  await trang.click('[data-tlcmh]');
  await trang.waitForTimeout(150);
  await trang.click('.shi:has-text("Claude Haiku 5.5")');
  await trang.waitForTimeout(150);
  dung('khoá đang gõ còn sau khi vẽ lại', (await trang.inputValue('#tlcKhoa')) === 'khoa-moi-gia');
  dung('hạn mức ngày còn', (await trang.inputValue('#tlcNgay')) === '45');
  dung('hạn mức tháng còn', (await trang.inputValue('#tlcThang')) === '2000');
  await trang.click('#tlcLuu');
  await trang.waitForTimeout(150);
  var g = await trang.evaluate('GUI');
  dung('Lưu gửi đủ: ' + JSON.stringify(g), g && g.khoa === 'khoa-moi-gia' && String(g.luot_ngay) === '45' && String(g.luot_thang) === '2000' && g.mo_hinh === 'claude-haiku-5-5' && g.bat === 1);

  // 8. Cùng loại: bấm Đang bật/Đang tắt cũng vẽ lại màn, các ô đang gõ phải còn.
  await trang.evaluate('CD = cd(); GUI = null; scrTroLyCaiDat();');
  await trang.waitForTimeout(150);
  await trang.fill('#tlcKhoa', 'khoa-hai-gia');
  await trang.fill('#tlcNgay', '12');
  await trang.click('[data-tlcbat]');
  await trang.waitForTimeout(100);
  dung('bật tắt giữ khoá đang gõ', (await trang.inputValue('#tlcKhoa')) === 'khoa-hai-gia');
  dung('bật tắt giữ hạn mức', (await trang.inputValue('#tlcNgay')) === '12');

  await b.close();
  if (loi.length) hong.push('lỗi trang: ' + loi.slice(0, 3).join(' | '));
  console.log(hong.length ? 'HỎNG:\n- ' + hong.join('\n- ') : 'Đạt: không cuộn ngang, nút và dòng chọn từ 44 điểm, chữ từ 13 điểm, gửi đúng mã khi lưu.');
  process.exit(hong.length ? 1 : 0);
}
chay().catch(function (e) { console.log('Lỗi chạy: ' + e.message); process.exit(2); });
