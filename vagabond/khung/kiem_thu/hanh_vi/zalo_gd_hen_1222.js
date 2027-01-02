/* Ca kiểm HÀNH VI v1222: Cài đặt Chat nhân viên, Nhóm bếp gửi giấy trên dòng Zalo của giám đốc (phần v1192, v1222 trong 58-crm.js).
 * Nạp THẬT phần v1192 cùng hopKhung thật vào DOM giả; máy chủ giả trả đúng hình dạng của zalo_gd. Tên, tin là dữ liệu giả.
 * Chạy:  node vagabond/khung/kiem_thu/hanh_vi/zalo_gd_hen_1222.js */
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
function man(ds, them) { return Object.assign({ bat: 1, trang: 'pzl_800000000000000009', co_ma: 1, tt: { luc: '2026-12-29 15:01', ok: 1 }, ds: ds, bo: [] }, them || {}); }
function dungMoi(tra) {
  var tai = dg.taiLieuGia(), khoi = new dg.ElementGia('div'), goi = [], toast = [], hoi = [];
  khoi.id = 'hngdZalo'; khoi.setAttribute('id', 'hngdZalo'); khoi.parentNode = tai.body; tai.body.children.push(khoi);
  var g = { document: tai, console: console, setTimeout: function () { return 0; }, vgbManNay: function () { return function () { return true; }; }, ccChip: function (c) { return '<span class="chip">' + c + '</span>'; },
    errMsg: function (e) { return e.message; }, toast: function (m) { toast.push(m); }, confirmSheet: function (a, b) { hoi.push(b); return Promise.resolve(true); },
    hoiChon: function (a, b, ds) { hoi.push(ds.length); return Promise.resolve(g.chonK); },
    api: function (d, ts) { var t = d.replace('vagabond.', ''); goi.push([t, ts]); var r = tra[t]; return r instanceof Error ? Promise.reject(r) : new Promise(function (x) { setImmediate(function () { x(JSON.parse(JSON.stringify(r))); }); }); } };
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
function mh(ds, them) { return man([], Object.assign({ hen: ds }, them || {})); }
(async function () {
  await ca('Cài đặt, Chat nhân viên: lần đầu tích sẵn chat tên VGB; tìm rồi Bỏ chọn tất cả chỉ áp cho dòng thấy, không thay ô đang gõ; Lưu một lời gọi đúng mã', async function () {
    var kh = { du: 1, ds: [{ k: 'a', ten: 'Người Nhà', nhom: 0, nv: 0 }, { k: 'b', ten: 'VGB Mẫu Một', nhom: 0, nv: 0 }, { k: 'c', ten: 'vgb nhóm mẫu <b class="xau">', nhom: 1, nv: 0 }, { k: 'd', ten: 'VGBlala', nhom: 0, nv: 0 }] };
    var m = dungMoi({ 'zalo_gd.cho_man': mh([], { nv: 0 }), 'zalo_gd.luu': mh([]), 'zalo_gd_hen.khung': kh, 'zalo_gd_hen.luu_nhan_vien': mh([], { nv: 1 }) }); await m.g.hzlTai();
    var mo = async function () { m.g.hzlCai(); bam(m, '[data-hznmo]'); await cho(); q(m, '[data-hznk]').forEach(function (c) { c.checked = c.hasAttribute ? c.hasAttribute('checked') : c.getAttribute('checked') != null; }); };
    var tich = function () { return q(m, '[data-hznk]').filter(function (c) { return c.checked; }).map(function (c) { return c.dataset.hznk; }).sort(); };
    await mo(); bang('tích sẵn', tich(), ['b', 'c']); bang('không thành thẻ', q(m, '.xau').length, 0);
    var o = m.tai.getElementById('hznTim'); o.value = 'một'; o.oninput.call(o); bang('ẩn', q(m, '[data-hznd]').filter(function (d) { return d.style.display === 'none'; }).length, 3);
    bam(m, '[data-hznbo]'); bang('chỉ bỏ dòng thấy', tich(), ['c']); dung('ô gõ còn nguyên', m.tai.getElementById('hznTim') === o && o.value === 'một');
    bam(m, '[data-hzlluu="1"]'); bam(m, '[data-hzlluu="1"]'); await cho(); await cho();
    bang('lưu', m.goi.filter(function (x) { return x[0] === 'zalo_gd_hen.luu_nhan_vien'; }).map(function (x) { return x[1].ks; }), ['["c"]']);
    kh.ds[0].nv = 1; await mo(); bang('đã chọn rồi thì theo bản đã lưu', tich(), ['a']);
  });
  await ca('v1251 Cài đặt, Nhóm bếp gửi giấy: mở mới tải, nhóm đang chọn lên đầu, lưu riêng một lời gọi, không đụng Chat nhân viên', async function () {
    var kh = { du: 1, ds: [{ k: 'a', ten: 'Nhóm A', chon: 0 }, { k: 'b', ten: 'Nhóm <b class="xau">', chon: 1 }] };
    var m = dungMoi({ 'zalo_gd.cho_man': mh([], { nv: 1, giay: 1 }), 'giay_bep_zalo.khung': kh, 'giay_bep_zalo.luu_nhom': mh([], { nv: 1, giay: 2 }) }); await m.g.hzlTai(); m.g.hzlCai();
    dung('nút nói đang chọn mấy nhóm', chu(q(m, '[data-hzgmo]')[0]) === 'Đang chọn 1 nhóm, bấm để đổi'); bam(m, '[data-hzgmo]'); await cho();
    var o = q(m, '[data-hzgk]'); bang('đang chọn lên đầu', o.map(function (c) { return c.dataset.hzgk; }), ['b', 'a']); bang('không thành thẻ', q(m, '.xau').length, 0);
    o.forEach(function (c) { c.checked = true; }); bam(m, '[data-hzgluu]'); await cho(); await cho();
    bang('lưu', m.goi.filter(function (x) { return /luu/.test(x[0]); }), [['giay_bep_zalo.luu_nhom', { ks: '["b","a"]' }]]);
  });
  console.log(dat + ' dat, ' + hong + ' hong'); process.exit(hong ? 1 : 0);
})();
