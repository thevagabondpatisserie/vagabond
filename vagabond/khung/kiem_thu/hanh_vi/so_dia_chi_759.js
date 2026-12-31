/* v759 (anh Việt 09/12/2026): bấm Điền từ chat, trợ lý điền đúng địa chỉ mới; mở Sổ địa chỉ để sửa thì sổ
 * chỉ hiện địa chỉ cũ, bấm vào là địa chỉ cũ thay luôn địa chỉ trợ lý điền. Nay địa chỉ đơn đang có mà chưa
 * có trong sổ hiện đầu sổ ("Đang chọn cho đơn này"): bấm để giữ, bấm bút để sửa và lưu vào sổ (điền sẵn).
 * Chạy THẬT htkSoDiaChi, htkFormDiaChi, htkDcDangChon, htkDcGon trên DOM giả.
 *
 *   node so_dia_chi_759.js [đường 97-hop-thu.js]     in JSON kết quả
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');
var dg = require('./dom_gia.js');

var TEP = process.argv[2] || path.resolve(__dirname, '..', '..', '..', 'public', 'js', 'bep', '97-hop-thu.js');
var src = fs.readFileSync(TEP, 'utf8');

function cat(ten) {
  var m = new RegExp('\\n(async )?function ' + ten + '\\(').exec(src);
  if (!m) throw new Error('Không thấy hàm ' + ten);
  return src.slice(m.index + 1, src.indexOf('\n}\n', m.index) + 3);
}

var tl = dg.taiLieuGia();
var SO = [{ name: 'DC-1', ten_goi: 'Địa chỉ giao', dia_chi: '38 Đường Cũ, Phường Thử', so_lan: 1, phuong: '', tinh: '' }];
var luu = [], hongLuu = 0;
var ctx = {
  console: console, Promise: Promise, JSON: JSON, Math: Math, Date: Date, String: String, parseInt: parseInt,
  setTimeout: function () { return 1; }, clearTimeout: function () {},
  document: tl, window: { addEventListener: function () {} }, HTK_D: 'd.',
  api: function (ten, a) {
    if (ten === 'd.so_dia_chi') return Promise.resolve(JSON.parse(JSON.stringify(SO)));
    if (ten === 'd.luu_dia_chi') {
      if (hongLuu) { hongLuu--; return Promise.reject(new Error('mất mạng')); }
      var d = JSON.parse(a.du_lieu); luu.push(d);
      return Promise.resolve({ ma: 'DC-2', ds: SO.concat([Object.assign({ name: 'DC-2' }, d)]) });
    }
    return Promise.resolve({});
  },
  toast: function () {}, confirmSheet: function () { return Promise.resolve(true); },
  h: function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
  htkIc: function () { return ''; }, htkTt: function (a, b) { return '<span class="hk-tt ' + a + '">' + b + '</span>'; },
  htkLoi: function (e) { return String(e); },
  htkSheet: function (td, than) {
    var box = tl.createElement('div'); box.setAttribute('class', 'shb');
    box.innerHTML = '<div class="shh"><b>' + td + '</b></div><div class="hk-shb">' + than + '</div>';
    tl.body.appendChild(box); return { box: box, dong: function () { box.remove(); } };
  }
};
vm.createContext(ctx);
vm.runInContext(['htkTenTran', 'htkSoDiaChi', 'htkFormDiaChi', 'htkDcGon', 'htkDcDangChon', 'htkBoAi', 'htkDatDiaChi', 'htkBaoTachNhan'].map(cat).join('\n') +
  '\nthis.htkSoDiaChi = htkSoDiaChi; this.htkDcDangChon = htkDcDangChon; this.htkFormDiaChi = htkFormDiaChi;', ctx);

async function xa() { for (var i = 0; i < 6; i++) await new Promise(function (r) { setImmediate(r); }); }
function chu(e) { return e ? String(e.textContent || '') : ''; }
function bang() { var ds = tl.body.querySelectorAll('.shb'); return ds.length ? ds[ds.length - 1] : null; }
var KHONG = { target: { closest: function () { return null; } } };
var AI_DC = 'Toà Nhà Thử, 32A Đường Mới, Phường Thử Hai';

(async function () {
  var kq = {};
  var xong = 0;
  var p = { ten: 'Anh Thử', dia_chi: AI_DC, ma_dia_chi: '', ai_dien: ['dia_chi', 'ten_nhan'], nguoi_nhan_la_nguoi_dat: 0,
    ten_nhan: 'Người Nhận Thử', sdt_nhan: '0900000009', phi_giao: 0 };
  function sau() { xong++; ctx.htkBoAi(p, 'dia_chi'); }
  /* 1. Mở sổ: địa chỉ trợ lý điền đứng đầu, có chip. */
  await ctx.htkSoDiaChi('KH-1', p, sau); await xa();
  var b = bang();
  var giu = b.querySelector('[data-giu]');
  kq.dau_so = giu ? { co_dia_chi: chu(giu).indexOf(AI_DC) >= 0 ? 1 : 0, chip: giu.querySelectorAll('.hk-tt').map(chu), so_dong_so: b.querySelectorAll('[data-i]').length } : null;
  /* 2. Bấm dòng đang chọn: giữ nguyên địa chỉ, viền AI giữ, sổ đóng. */
  giu.onclick(KHONG); await xa();
  kq.giu = [p.dia_chi === AI_DC ? 1 : 0, p.ai_dien.indexOf('dia_chi') >= 0 ? 1 : 0, xong, bang() ? 1 : 0];
  /* 3. Mở lại, bấm bút: form điền sẵn địa chỉ và người nhận; Lưu vào sổ gửi đúng địa chỉ trợ lý điền. */
  await ctx.htkSoDiaChi('KH-1', p, sau); await xa();
  bang().querySelector('[data-giusua]').onclick(); await xa();
  var f = bang();
  kq.form = { dia_chi: f.querySelector('[data-f="dia_chi"]').value, nguoi_nhan: f.querySelector('[data-f="nguoi_nhan"]').value,
    sdt_nhan: f.querySelector('[data-f="sdt_nhan"]').value };
  await f.querySelector('[data-luu]').onclick(); await xa();
  kq.luu = luu.map(function (d) { return [d.dia_chi, d.nguoi_nhan, d.khach]; });
  kq.sau_luu = [p.ma_dia_chi, p.dia_chi === AI_DC ? 1 : 0, xong];
  /* 4. Địa chỉ đơn trùng một dòng trong sổ (khác hoa thường, dấu cách): không hiện dòng riêng, dòng sổ có chip Đang chọn. */
  tl.body.querySelectorAll('.shb').forEach(function (x) { x.remove(); });
  var q = { dia_chi: '38 đường cũ,  phường thử', ma_dia_chi: '' };
  await ctx.htkSoDiaChi('KH-1', q, function () {}); await xa();
  b = bang();
  kq.trung = { giu: b.querySelector('[data-giu]') ? 1 : 0, chip: b.querySelector('[data-i="0"]').querySelectorAll('.hk-tt').map(chu) };
  b.remove();
  /* 5. Đơn chưa có địa chỉ: sổ như cũ. */
  await ctx.htkSoDiaChi('KH-1', { dia_chi: '' }, function () {}); await xa();
  b = bang();
  kq.rong = { giu: b.querySelector('[data-giu]') ? 1 : 0, chip: b.querySelector('[data-i="0"]').querySelectorAll('.hk-tt').map(chu) };
  b.remove();
  kq.thuan = [ctx.htkDcDangChon({ dia_chi: 'A' }, []), ctx.htkDcDangChon({ dia_chi: ' ' }, SO), ctx.htkDcDangChon({ dia_chi: 'x', ma_dia_chi: 'DC-1' }, SO)];
  /* v1292: địa chỉ dán có người nhận khác. Không có sổ thì vào thẳng đơn; có sổ thì tên, số ghi ở ô riêng của địa chỉ. */
  async function dan(khach, dc, phu, hong, sua) {
    var q = Object.assign({ ten: 'Anh Thử', sdt: '0900000001', dia_chi: '', nguoi_nhan_la_nguoi_dat: 1, ten_nhan: '', sdt_nhan: '' }, phu || {});
    ctx.htkFormDiaChi(khach, q, null, function () {}); await xa();
    var f = bang(); f.querySelector('[data-f="dia_chi"]').value = dc;
    luu.length = 0; hongLuu = hong || 0; await f.querySelector('[data-luu]').onclick(); await xa();
    if (sua) f.querySelector('[data-f="sdt_nhan"]').value = sua;
    if (hong) { await f.querySelector('[data-luu]').onclick(); await xa(); }
    tl.body.querySelectorAll('.shb').forEach(function (x) { x.remove(); });
    return { don: [q.nguoi_nhan_la_nguoi_dat, q.ten_nhan, q.sdt_nhan], dc: q.dia_chi, so: luu.map(function (d) { return [d.dia_chi, d.nguoi_nhan, d.sdt_nhan]; }) };
  }
  var DAN = 'Người nhận: Thử Duyên - 0900000002, Số nhà 9 Đường Mẫu';
  kq.dan = [await dan('', DAN), await dan('KH-1', DAN), await dan('', DAN, { sales_chon: ['nguoi_nhan_la_nguoi_dat'] }),
    await dan('KH-1', DAN, { nguoi_nhan_la_nguoi_dat: 0, ten_nhan: 'Đã Chọn', sdt_nhan: '0900000009' }),
    await dan('KH-1', DAN, { nguoi_nhan_la_nguoi_dat: 0, ten_nhan: 'Đã Chọn', sdt_nhan: '0900000009' }, 1),
    await dan('KH-1', DAN, null, 1),
    await dan('KH-1', DAN, { nguoi_nhan_la_nguoi_dat: 0, ten_nhan: 'Đã Chọn', sdt_nhan: '0900000009' }, 1, '0900000007'),
    await dan('KH-1', DAN, { sales_chon: ['nguoi_nhan_la_nguoi_dat'] })];
  console.log(JSON.stringify(kq));
})().catch(function (e) { console.log(JSON.stringify({ loi: String(e && e.stack || e) })); });
