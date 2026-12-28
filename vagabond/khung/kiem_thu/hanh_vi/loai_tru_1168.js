/* v1168: dòng để trống ô đang lọc. Loại trừ thì dòng đó phải còn, chọn đích danh thì dòng đó không hiện.
   Nạp thật các phần bep/ rồi gọi thẳng hàm lọc thuần của từng màn. Dữ liệu giả. In JSON. */
var fs = require('fs'), path = require('path'), vm = require('vm');
var tai = require('./dom_gia.js').taiLieuGia(), BEP = path.join(__dirname, '../../../public/js/bep/');
var g = { document: tai, console: console, setTimeout: function () {}, setInterval: function () {}, location: { href: '', pathname: '/', search: '', hash: '' }, navigator: {}, history: {}, localStorage: { getItem: function () { return null; }, setItem: function () {} } };
g.window = g; vm.createContext(g);
/* Phần nào cần trình duyệt thật lúc nạp thì bỏ qua đoạn đó; hàm lọc thuần vẫn được khai. */
fs.readdirSync(BEP).filter(function (t) { return /\.js$/.test(t); }).sort().forEach(function (t) { try { vm.runInContext(fs.readFileSync(BEP + t, 'utf8'), g, { filename: t }); } catch (e) { /* xem câu trên */ } });
var N = '2026-12-28';
/* tên màn: [hàm chạy với giá trị lọc v, trả số dòng còn lại; các mã của bộ lọc] */
var MAN = {
  'Chuyển hồ sơ, thâm niên': [function (v) { return g.chsLoc([{ ho_ten: 'A' }], { nam: v }, N).length; }, ['1', '3', '9']],
  'Chuyển hồ sơ, bộ phận': [function (v) { return g.chsLoc([{ ho_ten: 'A' }], { bp: v }, N).length; }, ['x', 'y']],
  'Thử việc iPOS, năm': [function (v) { return g.tviLoc([{ ho_ten: 'A' }], { nam: v }, '', N).length; }, ['sau', 'nay', 'truoc', 'cu']],
  'Nhân viên, bộ phận': [function (v) { return g.nvLoc([{ ho_ten: 'A', nhom: 'chinh' }], { bp: v }, N).length; }, ['x', 'y']],
  'Nhân viên, chức vụ': [function (v) { return g.nvLoc([{ ho_ten: 'A', nhom: 'chinh' }], { cv: v }, N).length; }, ['x', 'y']],
  'Mời nhân viên, bộ phận': [function (v) { return g.mnvLoc([{ ho_ten: 'A' }], { bp: v }, N).length; }, ['x', 'y']],
  'Duyệt nhân sự, nhóm': [function (v) { return g.dyLoc([{ tt: 'Chờ duyệt' }], { nhom: v }, N).length; }, ['x', 'y']],
  'Tuyển dụng, vị trí': [function (v) { return g.tdLocHs([{ trang_thai: 'Mới nhận' }], { vt: v }, N).length; }, ['x', 'y']],
  'Thiết bị, điểm': [function (v) { return g.tbiKhop({}, { diem: v }, N) ? 1 : 0; }, ['x', 'y']],
  'Đơn tiệc, loại': [function (v) { return g.evKhop({}, { loai: v }, N) ? 1 : 0; }, ['x', 'y']],
  'Gọi khách, chiến dịch': [function (v) { return g.crmGoiLoc([{}], '', v, '').length; }, ['x', 'y']],
  'Lệnh chi, uỷ nhiệm chi': [function (v) { return g.lcLocDong([{}], '', '', v).length; }, ['x', 'y']],
  'Tự động hoá, bộ phận': [function (v) { return g.tdhLoc([{}], v).length; }, ['x', 'y']],
  'Bảng công, trạng thái': [function (v) { return g.bcLocNgay([{}], v).length; }, ['da_vao', 'phat_sinh', 'nghi_phep']],
  'Dự chi, tới hạn': [function (v) { return g.dcnHopLoc({}, v, {}, '', '') ? 1 : 0; }, ['qua', 'giu']]
};
var kq = {};
Object.keys(MAN).forEach(function (t) {
  var f = MAN[t][0], ma = MAN[t][1];
  try { kq[t] = [f(''), f('!' + ma[0]), f('!' + ma.join('|')), f(ma[0]), f(ma.join('|'))]; } catch (e) { kq[t] = String(e); }
});
kq.tham_nien = ['!1', '!1|3|9', '1', '1|9'].map(function (v) {
  return g.chsLoc([{ ho_ten: 'thieu' }, { ho_ten: 'moi', ngay_vao: '2026-08-01' }, { ho_ten: 'lau', ngay_vao: '2020-01-01' }], { nam: v }, N).map(function (r) { return r.ho_ten; });
});
/* Màn thật: đơn event không gán bếp nào ở Phiếu yêu cầu sản xuất; phiếu nộp tiền mới lập khi danh sách đang lọc nhiều điểm. */
(async function () {
  var goiDiem = [];
  /* Hàm nền ở phần không nạp được ngoài trình duyệt. */
  if (!g.h) g.h = function (x) { return String(x == null ? '' : x).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); };
  ['vnSt', 'dmy', 'shortWh', 'money', 'srchBox', 'today', 'busy', 'toast', 'errMsg', 'dsCho'].forEach(function (t) { if (!g[t]) g[t] = String; });
  g.srchBox = function () { return '<input id="mrq"><button id="mrqscan"></button>'; };
  g.frame = function (t, html) { tai.body.innerHTML = '<div id="vgbBody">' + html + '</div>'; return tai.body.querySelector('#vgbBody'); };
  g.getList = async function () { return [{ name: 'PX-GIA-1', docstatus: 1, status: 'Pending', custom_bep_nhan: 'Bếp Pastry' }, { name: 'PX-GIA-2', docstatus: 1, status: 'Pending', custom_bep_nhan: 'Bếp Lab' }, { name: 'PX-GIA-3', docstatus: 0, status: 'Draft' }]; };
  g.api = async function (m, a) {
    if (/don_event/.test(m)) return { rows: [{ name: 'EV-GIA', ma: 'EV-GIA', ten: 'Tiệc giả', tt: 'sap_toi', ngay: '2099-01-01' }], hom_nay: N };
    if (/doanh_thu_diem/.test(m)) { goiDiem.push((a || {}).diem || ''); return { diem: [{ ma: 'D1', ten: 'Điểm Một' }, { ma: 'D2', ten: 'Điểm Hai' }, { ma: 'D3', ten: 'Điểm Ba' }] }; }
    return {};
  };
  await g.scrMRList({ key: 'Manufacture', title: 'Phiếu yêu cầu sản xuất' });
  var xem = function (tt, bep) {
    vm.runInContext('mrFilter.status = ' + JSON.stringify(tt) + '; mrFilter.bep = ' + JSON.stringify(bep) + ';', g);
    var o = tai.body.querySelector('#mrq'); o.oninput({ target: { value: '' } });
    return Array.prototype.map.call(tai.body.querySelectorAll('[data-evxem],[data-n]'), function (n) { return n.getAttribute('data-evxem') || n.getAttribute('data-n'); });
  };
  kq.event = [['Tất cả', 'Tất cả'], ['Tất cả', '!Bếp Pastry'], ['Event', '!Bếp Pastry|Bếp Lab'], ['Tất cả', 'Bếp Pastry|Bếp Lab'], ['Tất cả', ''], ['Draft|Event', 'Tất cả'], ['!Event', '!Bếp Lab']].map(function (x) { return xem(x[0], x[1]); });
  kq.nop_tien = [];
  for (var v of ['', 'D2', 'D2|D3', '!D1']) {
    vm.runInContext('bntDiem = ' + JSON.stringify(v) + ';', g); goiDiem = [];
    try { await g.scrBntTao(); } catch (e) { kq.nop_loi = String(e); }
    await new Promise(function (ok) { setTimeout(ok, 5); });
    kq.nop_tien.push(goiDiem[goiDiem.length - 1]);
  }
  process.stdout.write(JSON.stringify(kq)); process.exit(0);
})().catch(function (e) { console.error(e && e.stack || e); process.exit(1); });
