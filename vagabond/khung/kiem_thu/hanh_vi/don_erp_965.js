/* v965 (Codex #951): màn Đơn đặt bánh của sổ đơn ERP, chạy mã THẬT của 01 (khung app), 48 (bản nháp tự lưu)
 * và 63 (màn đơn) trên DOM giả. Kiểm: bản gõ dở sống qua tải lại trang và qua lúc mở đơn khác, không ghi đè
 * người khác, bấm lại không ra hai đơn; khối yêu cầu sản xuất và nút Đã báo bếp; tìm món trả lời muộn. */
'use strict';
var fs = require('fs'), path = require('path'), vm = require('vm'), domGia = require('./dom_gia.js');
var BEP = path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep');
function doc(t) { return fs.readFileSync(path.join(BEP, t), 'utf8'); }
var SOAN = doc('48-ban-soan-do.js');
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
function sao(x) { return JSON.parse(JSON.stringify(x)); }
async function nghi() { for (var i = 0; i < 6; i++) await new Promise(function (r) { setImmediate(r); }); }

function khoMay() {
  var m = new Map();
  return { _m: m, get length() { return m.size; }, key: function (i) { return Array.from(m.keys())[i] || null; }, getItem: function (k) { return m.has(k) ? m.get(k) : null; },
    setItem: function (k, v) { m.set(k, String(v)); }, removeItem: function (k) { m.delete(k); } };
}
function don(ma, them) {
  return Object.assign({ ma: ma, tt: 1, tt_ten: 'Đã xác nhận', khoa: '', phien_ban: 'PB1', nguon: 'Sales lên đơn', huy_ly_do: '', len_luc: '2027-01-02 09:12',
    p: { ten: 'Khách ' + ma, sdt: '0900000001', nhan_rieng: 0, ten_nhan: '', sdt_nhan: '', tu_lay: 0, cua_hang: 'TCV', dia_chi: '1 Đường Giả', ngay: '2027-01-03', khung_gio: '9h - 11h',
      mon: [{ dong: 'a', ma: 'M1', ten: 'Bánh Giả', sl: 2, gia: 100000, giam: 0, anh: '', qua: 0 }], phi_giao: 0, giam: 0, loi_chuc: '', ghi_chu: '', the: [], hd: 0, mst: '', ten_cty: '', dia_chi_cty: '', email_hd: '' },
    tien: { hang: 200000, giam: 0, phi: 0, tong: 200000, da_tra: 0, con: 200000 }, tra: [{ k: 'tien_mat', ten: 'Tiền mặt', so: 0 }], tu_ngan_hang: 0,
    erp: { tt: 'cho_giao', so: '', erp_loi: '', ycsx: '', ycsx_phieu: [] } }, them);
}
/* Một lần mở app. kho: localStorage của máy, còn nguyên khi tải lại trang. may: máy chủ giả. */
function appMoi(kho, may) {
  var tl = domGia.taiLieuGia(), nghe = {}, hen = [], so = 0, gio = 1790000000000, hoi = [], tin = [];
  tl.addEventListener = function (l, f) { (nghe[l] = nghe[l] || []).push(f); };
  var vgb = tl.createElement('div'); vgb.id = 'vgb'; tl.body.appendChild(vgb);
  if (!tl.body.contains) tl.body.contains = function (x) { for (; x; x = x.parentNode) if (x === tl.body) return true; return false; };
  var g = { console: console, document: tl, frappe: { session: { user: 'sales@mau.vn' } }, localStorage: kho,
    Date: (function () { function D(x) { return x === undefined ? new Date(gio) : new Date(x); } D.now = function () { return gio; }; D.UTC = Date.UTC; return D; })(),
    location: { href: 'https://app.x/bep', pathname: '/bep', hostname: 'app.x', search: '', hash: '', replace: function () {} },
    history: { pushState: function () {}, replaceState: function () {}, back: function () {} }, requestAnimationFrame: function (f) { f(); },
    setTimeout: function (f, ms) { hen.push({ id: ++so, f: f, luc: gio + (ms || 0) }); return so; }, clearTimeout: function (id) { hen = hen.filter(function (x) { return x.id !== id; }); },
    __tin: tin, __hoi: hoi, __may: may };
  g.window = g; g.addEventListener = function () {};
  vm.createContext(g);
  vm.runInContext(['var root = document.getElementById("vgb");', 'function h(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/"/g,"&quot;"); }',
    'function toast(s) { __tin.push(String(s)); }', 'function busy() {}', 'function dSkin() {}', 'function vgbCss() {}', 'function money(x) { return String(x); }', 'function anhMon() { return ""; }',
    'function errMsg(e) { return String((e && e.message) || e); }', 'function addDays(d) { return d; }', 'function confirmSheet() { return Promise.resolve(true); }',
    'function hoiChon(t, m, ds) { __hoi.push(t); return Promise.resolve(__may.chon || "tiep"); }', 'function api(m, a) { __may.goi.push([m, a]); return __may.api(m, a); }',
    'function vgbGomNhom() { var b = document.getElementById("vgbBody"); if (b) b.innerHTML = "<div></div>"; }', 'async function scrHome() { frame("Nhà", "<div></div>"); vgbGomNhom(); }'].join('\n'), g);
  vm.runInContext(doc('01-khung-app.js'), g);
  vm.runInContext(doc('63-don-dat-truoc.js'), g);
  (SOAN.match(/^(\w+) = sdBoc(?:Hop)?\(/gm) || []).forEach(function (x) { var t = x.split(' ')[0]; if (typeof g[t] !== 'function') vm.runInContext('function ' + t + '() {}', g); });
  vm.runInContext(SOAN, g);
  function phat(loai, el) { var ev = domGia.suKien(loai, {}, el); (nghe[loai] || []).forEach(function (f) { f(ev); }); el.dispatchEvent(ev); }
  var app = { g: g, tl: tl, hoi: hoi, tin: tin, q: function (s) { return tl.querySelector(s); },
    go: function (k, chu) { var o = tl.querySelector('[data-sddo="' + k + '"]'); o.value = chu; phat('input', o); },
    bam: async function (s) { var o = tl.querySelector(s); if (!o) throw new Error('không thấy ' + s); phat('click', o); await nghi(); },
    tua: async function () { gio += 1000; var toi = hen.filter(function (x) { return x.luc <= gio; }); hen = hen.filter(function (x) { return x.luc > gio; }); toi.forEach(function (x) { x.f(); }); await nghi(); },
    mo: async function (ma) { g.ddeMa = ma; g.go(g.scrDonErp); await nghi(); }, nha: async function () { await g.reset(g.scrHome); await nghi(); } };
  return app;
}
function mayChu(kho) {
  var may = { goi: [], don: kho || {}, chon: 'tiep' };
  may.api = async function (m, a) {
    if (m === 'vagabond.don_erp.mo') { var r = { khung_gio: ['9h - 11h'], cua_hang: [{ ma: 'TCV', ten: '9TCV' }], the: [], hom_nay: '2027-01-02', duoc_ghi: 1, bat: 1 }; if (a.ma) r.don = sao(may.don[a.ma]); return r; }
    if (m === 'vagabond.don_erp.luu') {
      if (may.cham) await new Promise(function (r) { may.tha = r; });
      if (may.hong) { throw new Error('Mất mạng'); }
      var ma = a.ma || 'VGBMOI'; may.don[ma] = don(ma, { p: JSON.parse(a.du_lieu), phien_ban: 'PB9' }); return sao(may.don[ma]);
    }
    if (m === 'vagabond.don_erp.doi_trang_thai') { may.don[a.ma].tt = 6; may.don[a.ma].khoa = 'Đơn đã huỷ.'; return sao(may.don[a.ma]); }
    if (m === 'vagabond.don_ve_erp.da_bao_bep') { Object.keys(may.don).forEach(function (k) { if (may.don[k].erp.so === a.so) may.don[k].erp.ycsx = 'du'; }); return {}; }
    if (m === 'vagabond.don_erp.tim_mon') return new Promise(function (r) { (may.tim = may.tim || {})[a.tim] = r; });
    return {};
  };
  may.luu = function () { return may.goi.filter(function (x) { return x[0] === 'vagabond.don_erp.luu'; }).map(function (x) { return x[1]; }); };
  return may;
}
function nhap(kho) { return Array.from(kho._m.keys()).filter(function (k) { return k.indexOf('vgbSoanDo:') === 0; }).map(function (k) { return k.split(':').slice(2).join(':'); }).sort(); }

var CA = {
  'đơn mới gõ dở, tải lại trang, mở từ thẻ còn đủ; gửi lại vẫn một khoá; lưu xong hết nháp': async function () {
    var kho = khoMay(), may = mayChu(), a = appMoi(kho, may);
    await a.nha(); await a.mo(''); a.go('ten', 'Khách Dở'); a.go('dia_chi', '7 Đường Bịa'); await a.tua();
    may.hong = 1; await a.bam('#ddeXn'); await a.tua(); may.hong = 0;
    bang('một nháp', nhap(kho), ['don_dat_banh:moi']);
    var b = appMoi(kho, may); await b.nha(); await b.bam('[data-sdmo]'); await nghi();
    bang('còn đủ', [b.g.dde.p.ten, b.g.dde.p.dia_chi, b.q('[data-sddo="ten"]').value], ['Khách Dở', '7 Đường Bịa', 'Khách Dở']);
    await b.bam('#ddeXn'); await b.tua();
    var l = may.luu(); bang('cùng khoá', [l.length, l[0].khoa_gui === l[1].khoa_gui], [2, true]);
    bang('hết nháp', [nhap(kho), b.g.ddeMa, !!b.q('#ddeHuy')], [[], 'VGBMOI', true]);
  },
  'sửa dở đơn A, mở đơn B, quay lại A thì hỏi và điền lại; B không lẫn; lưu theo đúng bản lúc bắt đầu sửa': async function () {
    var kho = khoMay(), may = mayChu({ A: don('A'), B: don('B') }), a = appMoi(kho, may);
    await a.nha(); await a.mo('A'); a.go('ghi_chu', 'Ít ngọt'); await a.nha(); await a.mo('B'); await a.tua();
    bang('B sạch', [a.g.dde.p.ghi_chu, a.hoi.length, nhap(kho)], ['', 0, ['don_dat_banh:A']]);
    may.don.A.phien_ban = 'PB2';
    await a.nha(); await a.mo('A'); bang('hỏi, điền lại', [a.hoi.length, a.g.dde.p.ghi_chu], [1, 'Ít ngọt']);
    bang('báo đã đổi ở máy khác', a.q('#ddeW').innerHTML.indexOf('sửa ở máy khác') >= 0, true);
    await a.bam('#ddeLuu'); bang('phiên bản cũ, máy chủ sẽ chặn', may.luu()[0].phien_ban, 'PB1');
  },
  'bỏ bản sửa dở là hết nháp; lưu xong sửa tiếp vẫn tự lưu; vẽ lại màn giữ bản đang gõ': async function () {
    var kho = khoMay(), may = mayChu({ A: don('A') }), a = appMoi(kho, may);
    await a.nha(); await a.mo('A'); a.go('ghi_chu', 'x1'); await a.tua(); a.g.render(); await nghi(); await a.tua();
    bang('vẽ lại còn', [a.g.dde.p.ghi_chu, nhap(kho)], ['x1', ['don_dat_banh:A']]);
    await a.bam('#ddeBo'); await a.tua(); bang('bỏ', [a.g.dde.p.ghi_chu, nhap(kho)], ['', []]);
    a.go('ghi_chu', 'x2'); await a.tua(); await a.bam('#ddeLuu'); await a.tua(); bang('lưu', nhap(kho), []);
    a.go('ghi_chu', 'x3'); await a.tua(); bang('sửa tiếp', nhap(kho), ['don_dat_banh:A']);
    a.go('ghi_chu', 'x2'); await a.tua(); bang('trả về như cũ', nhap(kho), []);
  },
  'chưa gõ gì thì không có nháp dù màn vẽ lại; rời màn lúc đang lưu, huỷ đơn khi còn sửa dở: xong là hết nháp': async function () {
    var kho = khoMay(), may = mayChu({ A: don('A'), B: don('B') }), a = appMoi(kho, may);
    await a.nha(); await a.mo('A'); a.g.render(); await nghi(); await a.tua(); bang('chưa gõ', nhap(kho), []);
    a.go('ghi_chu', 'x1'); await a.tua(); may.cham = 1; await a.bam('#ddeLuu'); await a.nha(); bang('đang gửi còn nháp', nhap(kho), ['don_dat_banh:A']);
    may.tha(); await nghi(); await a.tua(); bang('lưu xong', nhap(kho), []); may.cham = 0;
    await a.mo('B'); a.go('ghi_chu', 'x2'); await a.tua(); await a.bam('#ddeHuy');
    a.q('[data-sddo="ld"]').value = 'Khách đổi ý'; await a.bam('#ddeHuyOk'); await a.tua(); bang('huỷ xong', [a.g.dde.don.tt, nhap(kho)], [6, []]);
  },
  'đơn đã khoá thì không điền bản gõ dở, nói rõ lý do': async function () {
    var kho = khoMay(), may = mayChu({ A: don('A') }), a = appMoi(kho, may);
    await a.nha(); await a.mo('A'); a.go('ghi_chu', 'x1'); await a.tua(); may.don.A.khoa = 'Đơn đang giao.';
    await a.nha(); await a.mo('A'); bang('không điền', [a.g.dde.p.ghi_chu, a.tin.join().indexOf('không sửa được nữa') >= 0], ['', true]);
  },
  'khối yêu cầu sản xuất và nút Đã báo bếp có ở màn đơn, cả đơn đã huỷ; bấm xong giữ ô đang sửa dở': async function () {
    var e = { tt: 'cho_giao', so: 'SO-GIA-1', erp_loi: '', ycsx: 'doi', ycsx_phieu: ['MR-GIA-1'] };
    var may = mayChu({ A: don('A', { erp: e }), H: don('H', { tt: 6, khoa: 'Đơn đã huỷ.', erp: Object.assign({}, e, { tt: 'da_huy', so: 'SO-GIA-2' }) }), L: don('L', { erp: { tt: 'cho_giao', so: '', erp_loi: 'Món chưa có mã', ycsx: '', ycsx_phieu: [] } }) });
    var a = appMoi(khoMay(), may); await a.nha(); await a.mo('A');
    bang('thấy số đơn, phiếu', ['SO-GIA-1', 'MR-GIA-1', 'Đổi sau YCSX'].map(function (x) { return a.q('#ddeW').innerHTML.indexOf(x) >= 0; }), [true, true, true]);
    a.go('ghi_chu', 'Đang gõ'); await a.bam('[data-sddbao]');
    bang('hết nút, giữ chữ', [!!a.q('[data-sddbao]'), a.g.dde.p.ghi_chu, a.q('#ddeW').innerHTML.indexOf('Đã lên YCSX') >= 0], [false, 'Đang gõ', true]);
    await a.nha(); await a.mo('H'); bang('đơn huỷ', [!!a.q('[data-sddbao]'), a.q('#ddeW').innerHTML.indexOf('Huỷ sau YCSX') >= 0], [true, true]);
    await a.nha(); await a.mo('L'); bang('chưa vào ERP', a.q('#ddeW').innerHTML.indexOf('Món chưa có mã') >= 0, true);
  },
  'ghi nhầm đủ tiền vẫn mở lại sửa được, mở đúng cách đã ghi; hết số còn thu chỉ ẩn mã QR; đơn khoá thì ẩn cả hai': async function () {
    var tra = [{ k: 'tien_mat', ten: 'Tiền mặt', so: 0 }, { k: 'the', ten: 'Quẹt thẻ', so: 200000 }], t = { hang: 200000, giam: 0, phi: 0, tong: 200000, da_tra: 200000, con: 0 };
    var may = mayChu({ A: don('A', { tra: tra, tien: t }), B: don('B'), K: don('K', { tra: tra, tien: t, khoa: 'Đơn đang giao.' }), O: don('O', { tien: Object.assign({}, t, { tong: 0, da_tra: 0 }) }) });
    var a = appMoi(khoMay(), may); await a.nha();
    async function nut(ma) { await a.nha(); await a.mo(ma); return [!!a.q('#ddeQr'), !!a.q('#ddeTra')]; }
    bang('còn thu', await nut('B'), [true, true]); bang('đơn khoá', await nut('K'), [false, false]); bang('đơn 0 đồng', await nut('O'), [false, false]);
    bang('đã đủ', await nut('A'), [false, true]);
    await a.bam('#ddeTra'); var o = a.q('[data-sddo="so"]'); bang('số đang ghi', String(o.value).replace(/\D/g, ''), '200000');
    o.value = '100000'; await a.bam('#ddeTraOk');
    bang('gửi', may.goi.filter(function (x) { return x[0] === 'vagabond.don_erp.ghi_da_tra'; }).map(function (x) { return [x[1].ma, x[1].cach, x[1].so]; }), [['A', 'the', 100000]]);
  },
  'tìm món: câu trả lời tới muộn không đổi danh sách đang hiện': async function () {
    var may = mayChu(), a = appMoi(khoMay(), may); await a.nha(); await a.mo('');
    await a.bam('#ddeThem'); var o = a.q('#ddeTim');
    o.value = 'bo'; o.dispatchEvent(domGia.suKien('input', {}, o)); await a.tua(); o.value = 'bông'; o.dispatchEvent(domGia.suKien('input', {}, o)); await a.tua();
    may.tim['bông']([{ ma: 'DUNG', ten: 'Bông lan', gia: 5, anh: '' }]); await nghi(); may.tim.bo([{ ma: 'SAI', ten: 'Bơ', gia: 9, anh: '' }]); await nghi();
    await a.bam('[data-ddechon="0"]'); bang('đúng món đã bấm', a.g.dde.p.mon.map(function (m) { return m.ma; }), ['DUNG']);
  }
};
(async function () {
  var loi = [];
  for (var t in CA) try { await CA[t](); } catch (e) { loi.push(t + ' => ' + (e.stack || e).split('\n').slice(0, 3).join(' | ')); }
  console.log(JSON.stringify({ so: Object.keys(CA).length, loi: loi })); process.exit(loi.length ? 1 : 0);
})();
