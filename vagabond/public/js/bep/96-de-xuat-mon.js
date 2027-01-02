/* ================= v732 Đề xuất món mới (anh Việt duyệt ảnh 07/12/2026) =================

   Thay nhóm Zalo "Tạo code món mới". Mọi tài khoản gửi đề xuất: ảnh món, tên,
   nhóm, quy cách, giá bán (người đề xuất chốt, hệ thống gợi ý), thành phần.
   Kế toán nhận ở Việc cần làm, bấm "Duyệt và tạo mã" là máy cấp mã theo nhóm
   bằng cùng bộ cấp mã của màn Danh mục sản phẩm; hoặc Trả lại kèm lý do.
   Máy chủ: vagabond/de_xuat_mon.py. Bản nháp tự lưu: sdKhai 'de_xuat_mon' ở
   48-ban-soan-do.js, màn ghép lại từ dxmKhoiPhuc lúc dựng.

   v1307 (anh Việt 31/12/2026): một phiếu nhiều size, mỗi size một giá, duyệt ra mỗi size
   một mã. Size, thành phần chọn chứ không gõ tự do; nhóm, size, giá, thành phần gợi ý từ
   món tương tự đang bán. DXM.f.cac_size là [{k, gia_ban}], k là khoá size của size_mon.py. */

var DXM = { cai: null, ds: null, tt: '', nhom: '', ky: '', tu: '', den: '', tim: '', trang: 1, f: null, goiY: null, lanGy: 0, lanDs: 0 };
var dxmKhoiPhuc = null;
var DXM_TT = [['Chờ Kế toán', 'Chờ Kế toán'], ['Trả lại', 'Trả lại'], ['Đã tạo mã', 'Đã tạo mã'], ['Đã huỷ', 'Đã huỷ']];
/* Chip từng dòng (2b điều 3): vàng chờ, đỏ cần xử, xanh xong, xám huỷ. */
var DXM_MAU = { 'Chờ Kế toán': 'w', 'Trả lại': 'r', 'Đã tạo mã': 'g', 'Đã huỷ': 'n' };
var DXM_NUT = 'min-height:44px;font-size:14px';

/* "2026-12-07 14:05" -> "07/12 14:05". THUẦN. */
function dxmNgay(s) {
  var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}):(\d{2}))?/);
  if (!m) return '';
  return m[3] + '/' + m[2] + (m[4] ? ' ' + m[4] + ':' + m[5] : '');
}

/* Giá người gõ ra số nguyên đồng, ô trống là null (luật 14: 0 không bị nuốt). THUẦN. */
function dxmGia(v) {
  var t = String(v == null ? '' : v).replace(/[^0-9]/g, '');
  return t ? parseInt(t, 10) : null;
}

/* "cm:12" -> "12 cm" theo khuôn size máy chủ gửi (cai_dat). THUẦN. */
function dxmNgan(k) {
  if (!k) return 'Một cỡ';
  var kh = (DXM.cai && DXM.cai.size) || {}, a = String(k).split(':');
  var c = (kh.chu || []).filter(function (x) { return x.k === k; })[0];
  if (c) return c.ngan;
  var l = (kh.loai || []).filter(function (x) { return x.k === a[0]; })[0];
  return l ? l.ngan.replace('%d', a[1]) : k;
}
function dxmThuTu(k) {
  var kh = (DXM.cai && DXM.cai.size) || {}, a = String(k || '').split(':');
  var i = (kh.loai || []).map(function (x) { return x.k; }).indexOf(a[0]), c = (kh.chu || []).map(function (x) { return x.k; }).indexOf(k);
  return !k ? -1 : (c >= 0 ? 9e6 + c : i * 1e6 + (parseInt(a[1], 10) || 0));
}
function dxmTachTp(s) {
  var ra = [];
  String(s || '').split(/[;,\n]/).forEach(function (t) {
    t = t.replace(/\s+/g, ' ').trim();
    if (t && !ra.some(function (x) { return x.toLowerCase() === t.toLowerCase(); })) ra.push(t);
  });
  return ra;
}

/* Phiếu máy chủ trả về -> phiếu trên màn. Dòng không đọc ra size (chữ gõ tay của phiếu cũ)
   thì khi sửa phải chọn lại, chữ cũ giữ ở size_cu để người đề xuất thấy. */
function dxmNhan(r) {
  var f = Object.assign({}, r), ds = r.cac_size || [{ k: '', nhan: r.quy_cach || '', ngan: r.quy_cach || 'Một cỡ', gia_ban: r.gia_ban, gia_goi_y: r.gia_goi_y, ma_mon: r.ma_mon }];
  if (r.quyen && r.quyen.sua) {
    var la = ds.filter(function (x) { return x.k === null; })[0];
    f.size_cu = la ? la.nhan : (r.gop ? r.quy_cach : '');
    ds = ds.filter(function (x) { return x.k !== null; });
  }
  f.cac_size = ds.map(function (x) { return Object.assign({}, x, { gia_ban: x.gia_ban ? money(x.gia_ban) : '' }); });
  return f;
}

/* Codex #672 vòng 2 (loại 8): mọi trả lời chậm chỉ được vẽ khi người dùng còn
   đứng đúng màn lúc gửi. Dấu gồm lượt của màn đề xuất (tăng ở mỗi lần vào màn
   danh sách, lập mới, mở phiếu, mở nháp) và nấc đang ở đỉnh ngăn màn: rời màn,
   lùi, về trang chủ hay lập phiếu khác đều làm dấu cũ hết hiệu lực. */
function dxmDau(moi) {
  if (moi) DXM.luot = (DXM.luot || 0) + 1;
  return { l: DXM.luot || 0, top: S.stack[S.stack.length - 1], n: S.stack.length };
}
function dxmConDung(d) {
  return !!d && d.l === (DXM.luot || 0) && S.stack[S.stack.length - 1] === d.top && S.stack.length === d.n;
}

async function dxmCai() {
  if (!DXM.cai) DXM.cai = await api('vagabond.de_xuat_mon.cai_dat', {});
  return DXM.cai;
}

/* ---------------- danh sách ---------------- */
async function scrDxMon() {
  var lan = DXM.lanDs = (DXM.lanDs || 0) + 1, dau = dxmDau(true), kq;
  frame('Đề xuất món mới', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang đọc đề xuất...</div></div>');
  try {
    await dxmCai();
    kq = await api('vagabond.de_xuat_mon.danh_sach', { trang_thai: DXM.tt || null, nhom: DXM.nhom || null, ky: DXM.ky || null,
      tu: DXM.tu || null, den: DXM.den || null, tim: DXM.tim || '', trang: DXM.trang || 1 });
  } catch (e) {
    if (lan !== DXM.lanDs || !dxmConDung(dau)) return;
    var bl = frame('Đề xuất món mới', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div>' +
      '<button class="btn gh" id="dxmLai" style="' + DXM_NUT + ';margin-top:12px">Thử lại</button></div>');
    var nl = bl.querySelector('#dxmLai'); if (nl) nl.onclick = function () { go(scrDxMon, true); };
    return;
  }
  if (lan !== DXM.lanDs || !dxmConDung(dau)) return;
  DXM.ds = kq.ds || [];
  var demTt = Object.assign({}, kq.dem_tt || {}), demNhom = Object.assign({}, kq.dem_nhom || {});
  demTt.tat_ca = Object.keys(kq.dem_tt || {}).reduce(function (a, k) { return a + (kq.dem_tt[k] || 0); }, 0);
  demNhom.tat_ca = Object.keys(kq.dem_nhom || {}).reduce(function (a, k) { return a + (kq.dem_nhom[k] || 0); }, 0);
  var cc = { ma: 'dxm',
    chang: { nhieu: 1, ds: DXM_TT.map(function (c) { return { k: c[0], ten: c[1] }; }), dem: demTt, chon: DXM.tt || '', tatCa: 'Mọi trạng thái' },
    ho: [{ k: 'nhom', nhieu: 1, ds: Object.keys(kq.dem_nhom || {}).sort().map(function (n) { return { k: n, ten: dsNhanGon(n) }; }),
      dem: demNhom, chon: DXM.nhom || '', tatCa: 'Mọi nhóm' }],
    ky: { chon: DXM.ky || '', tu: DXM.tu || '', den: DXM.den || '' },
    tim: { gt: DXM.tim || '', goiY: 'Tìm tên món hoặc mã món' } };
  var coLoc = DXM.tt || DXM.nhom || DXM.ky || DXM.tim;
  var body = '<div class="mut" style="font-size:13px;line-height:1.5;margin-bottom:9px">' +
    (kq.la_duyet ? 'Đề xuất của mọi bộ phận. Mở đề xuất Chờ Kế toán để Duyệt và tạo mã hoặc Trả lại.'
      : 'Đề xuất bạn đã gửi. Kế toán duyệt là hệ thống cấp mã và báo Zalo nhóm Bán hàng, Marketing.') + '</div>' +
    dsCongCu(cc) +
    (DXM.ds.length ? '<div class="lst">' + DXM.ds.map(function (x) {
      return '<div class="li" data-dxmmo="' + h(x.name) + '" style="min-height:44px;cursor:pointer;gap:10px">' + anhMon(x.anh) +
        '<div class="lt" style="flex:1;min-width:0">' +
        '<div class="l1">' + h(x.ten_mon) + (x.quy_cach ? ', ' + h(x.quy_cach) : '') + '</div>' +
        '<div class="l2" style="font-size:13px">' + h(x.nhom) + ' · ' + dxmGiaDs(x) + (x.ma_mon ? ' · ' + ((x.cac_size || []).length > 1 ? x.cac_size.length + ' mã từ ' : 'mã ') + h(x.ma_mon) : '') + '</div>' +
        '<div class="l2" style="font-size:13px">' + h(x.nguoi_de_xuat) + ' · gửi ' + h(dxmNgay(x.ngay_gui)) + '</div></div>' +
        '<div style="text-align:right;flex:none"><div class="st ' + (DXM_MAU[x.trang_thai] || 'n') + '" style="font-size:13px">' + h(x.trang_thai) + '</div></div></div>';
    }).join('') + '</div>'
      : '<div class="emp"><div class="e1">🆕</div><div class="e2">' +
        (coLoc ? 'Không có đề xuất khớp bộ lọc. Bấm Mọi trạng thái, Mọi nhóm, Mọi ngày hoặc xoá ô tìm.'
          : 'Chưa có đề xuất nào. Bấm Đề xuất món mới ở dưới, điền tên, nhóm, giá rồi gửi Kế toán.') + '</div></div>') +
    ((DXM.trang > 1 || kq.con_nua) ? '<div class="row2" style="margin-top:9px"><button class="btn gh" id="dxmTruoc" style="' + DXM_NUT + '"' +
      (DXM.trang > 1 ? '' : ' disabled') + '>Trang trước</button>' +
      '<button class="btn gh" id="dxmSau" style="' + DXM_NUT + '"' + (kq.con_nua ? '' : ' disabled') + '>Trang sau</button></div>' : '');
  var b = frame('Đề xuất món mới', body, { footer: '<button class="btn" id="dxmMoi" style="margin:0">＋ Đề xuất món mới</button>' });
  b.onclick = function (e) {
    var m = e.target.closest('[data-dxmmo]');
    if (m) return dxmMo(m.getAttribute('data-dxmmo'));
  };
  var nm = document.getElementById('dxmMoi'); if (nm) nm.onclick = dxmMoi;
  dsCongCuNoi(b, cc, function (k, v) {
    if (k === 'chang') DXM.tt = v || '';
    if (k === 'nhom') DXM.nhom = v || '';
    if (k === 'ky') DXM.ky = v || '';
    if (k === 'tu') DXM.tu = v || '';
    if (k === 'den') DXM.den = v || '';
    if (k === 'tim') DXM.tim = v || '';
    DXM.trang = 1;
    go(scrDxMon, true);
  });
  var tr = document.getElementById('dxmTruoc'), sa = document.getElementById('dxmSau');
  if (tr) tr.onclick = function () { DXM.trang = Math.max(1, DXM.trang - 1); go(scrDxMon, true); };
  if (sa) sa.onclick = function () { DXM.trang = DXM.trang + 1; go(scrDxMon, true); };
}

/* "95.000 đ", hoặc "350.000 đến 900.000 đ" khi phiếu nhiều size. THUẦN. */
function dxmGiaDs(x) {
  var g = (x.cac_size || []).map(function (s) { return s.gia_ban; }).filter(function (v) { return v; });
  if (!g.length) g = [x.gia_ban];
  var a = Math.min.apply(null, g), b = Math.max.apply(null, g);
  return (a === b ? money(a) : money(a) + ' đến ' + money(b)) + ' đ';
}

function dxmTrang() {
  return { name: '', ten_mon: '', nhom: '', cac_size: [], anh: '', thanh_phan: '', ngay_ban: '', cau_vi: '', di_ung: '', moc_han: '', han_gio: 0, bao_quan: '', kenh_ban: '', anh_web: 0, trang_thai: null,
    quyen: { sua: true, gui: true } };
}

function dxmMoi() {
  dxmDau(true);
  DXM.f = dxmTrang();
  DXM.goiY = null;
  go(function () { return scrDxmPhieu(''); });
}

/* Codex #672 P1: chỉ ghép lại các ô người đề xuất gõ được. Mã phiếu, trạng thái,
   quyền luôn lấy từ máy chủ hoặc phiếu trắng, không lấy từ bản nháp. */
var DXM_O_SUA = ['ten_mon', 'nhom', 'cac_size', 'anh', 'thanh_phan', 'ngay_ban', 'cau_vi', 'di_ung', 'moc_han', 'han_gio', 'bao_quan', 'kenh_ban', 'anh_web'];
function dxmGhepNhap(f, kp) {
  DXM_O_SUA.forEach(function (k) { if (kp && kp[k] !== undefined && kp[k] !== null) f[k] = kp[k]; });
  /* Nháp soạn trước v1307 còn một ô quy cách và một giá. */
  if (kp && !kp.cac_size && (kp.quy_cach || kp.gia_ban)) {
    f.size_cu = kp.quy_cach || '';
    f.cac_size = f.size_cu ? [] : [{ k: '', gia_ban: kp.gia_ban }];
  }
  if (!Array.isArray(f.cac_size)) f.cac_size = [];
  return f;
}

/* Mở lại bản nháp sau khi tải lại app (từ Phiếu đang soạn dở): DXM.f trống hoặc là
   phiếu khác. Phiếu đã gửi thì đọc lại trạng thái và quyền hiện tại; còn sửa được
   mới ghép nháp. Trả lời muộn (người dùng đã sang màn khác) bị bỏ. */
async function dxmNapLaiNhap(name, kp) {
  var lan = DXM.lanNap = (DXM.lanNap || 0) + 1, dau = dxmDau(true), r;
  frame('Đề xuất món mới', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang mở lại đề xuất...</div></div>');
  try { r = await api('vagabond.de_xuat_mon.chi_tiet', { name: name }); }
  catch (e) {
    if (lan !== DXM.lanNap || !dxmConDung(dau)) return;
    toast(errMsg(e), 6000);
    return go(scrDxMon, true);
  }
  if (lan !== DXM.lanNap || !dxmConDung(dau)) return;
  DXM.f = dxmNhan(r);
  DXM.goiY = null;
  dxmKhoiPhuc = kp;
  return scrDxmPhieu(name);
}

async function dxmMo(name) {
  var dau = dxmDau(true);
  busy(1);
  try { var r = await api('vagabond.de_xuat_mon.chi_tiet', { name: name }); busy(0); }
  catch (e) { busy(0); if (dxmConDung(dau)) toast(errMsg(e), 6000); return; }
  if (!dxmConDung(dau)) return;
  DXM.f = dxmNhan(r);
  DXM.goiY = null;
  go(function () { return scrDxmPhieu(name); });
}

/* Đọc ô đang gõ vào DXM.f trước khi vẽ lại. */
function dxmDoc() {
  var f = DXM.f; if (!f) return;
  var o = document.getElementById('dxmTen'); if (o) f.ten_mon = o.value;
  o = document.getElementById('dxmVi'); if (o) f.cau_vi = o.value;
  Array.prototype.forEach.call(document.querySelectorAll('[data-dxmgia]'), function (g) {
    var d = dxmDongSize(g.getAttribute('data-dxmgia')); if (d) d.gia_ban = g.value;
  });
}
function dxmDongSize(k) { return (DXM.f.cac_size || []).filter(function (x) { return x.k === k; })[0]; }

function dxmGuiGoiY(het) {
  var f = DXM.f;
  return { nhom: f.nhom || '', ten: f.ten_mon || '', het: het ? 1 : 0, thanh_phan: f.thanh_phan || '',
    cac_size: JSON.stringify((f.cac_size || []).map(function (x) { return { k: x.k, gia_ban: dxmGia(x.gia_ban) }; })) };
}
/* Mọi gợi ý: hỏi máy chủ khi đổi tên, nhóm, size, giá. Lượt về trễ (đã có lượt mới hơn, hay
   đã sang phiếu khác) thì bỏ, không đè lên phiếu đang gõ. */
var dxmTre = null;
function dxmHoiGoiY() {
  if (dxmTre) clearTimeout(dxmTre);
  var luot = ++DXM.lanGy;
  dxmTre = setTimeout(async function () {
    var f = DXM.f; if (!f || luot !== DXM.lanGy) return;
    if (!f.nhom && String(f.ten_mon || '').trim().length < 3) { DXM.goiY = null; return dxmVeGoiY(); }
    var kq = null;
    try { kq = await api('vagabond.de_xuat_mon.goi_y', dxmGuiGoiY()); } catch (e) { kq = { loi: errMsg(e) }; }
    if (luot !== DXM.lanGy || DXM.f !== f) return;
    DXM.goiY = kq;
    dxmVeGoiY();
  }, 350);
}
function dxmGiaGy(k) { var g = ((DXM.goiY || {}).gia_size || {})[k]; return g && g.gia ? g : null; }

/* ---- các khối vẽ lại một phần, ô đang gõ không bị thay ---- */
var DXM_CHU = 'font-size:13px;line-height:1.5';
function dxmNutNho(attr, chu) {
  return '<button class="btn gh" ' + attr + ' style="width:auto;margin:0;min-height:44px;padding:0 14px;font-size:14px">' + chu + '</button>';
}
function dxmHtmlTen() {
  var k = DXM.goiY || {}, f = DXM.f, ra = '', st = k.theo_set;
  if (st) ra += '<div role="alert" style="' + DXM_CHU + ';color:#991b1b;background:#fef2f2;border:1.5px solid #fecaca;border-radius:10px;padding:10px 12px;margin:8px 0 6px">' + h(st.cau) + '</div>' +
    (st.o_ten && String(st.ten_le || '').length >= 3 && !(st.le || []).length ? dxmNutNho('data-dxmle="1"', 'Đổi tên thành một cái') : '');
  else if (k.size_ten) ra += '<div style="' + DXM_CHU + ';color:#92400e;margin:7px 0 5px">Tên chỉ ghi tên món, còn size chọn ở mục Size và giá.</div>' +
    dxmNutNho('data-dxmtach="1"', 'Chuyển ' + h(k.size_ten.ngan) + ' xuống mục Size');
  else if (k.dau_ten && String(f.ten_mon || '').trim().length >= 3 && vgbChuan(f.ten_mon).indexOf(vgbChuan(k.dau_ten)) !== 0)
    ra += '<div style="' + DXM_CHU + ';color:#4b5563;margin:7px 0 5px">Món nhóm này thường bắt đầu bằng "' + h(k.dau_ten) + '".</div>' +
      dxmNutNho('data-dxmdau="1"', 'Thêm "' + h(k.dau_ten) + '" vào đầu tên');
  if (!f.nhom && (k.nhom_goi_y || []).length) ra += '<div style="' + DXM_CHU + ';color:#4b5563;margin:9px 0 6px">Nhóm hợp với tên này</div><div style="display:flex;flex-wrap:wrap;gap:8px">' +
    k.nhom_goi_y.map(function (n) { return posChipNut('data-dxmnhom="' + h(n) + '"', h(n), false); }).join('') + '</div>';
  return ra;
}
function dxmHtmlGiong() {
  var k = DXM.goiY, f = DXM.f;
  if (!f.nhom) return '';
  if (!k) return '<div class="mut" style="' + DXM_CHU + ';margin-top:12px">Đang tìm món tương tự...</div>';
  if (k.loi) return '<div style="' + DXM_CHU + ';color:#b3261e;margin-top:12px">Chưa tìm được món tương tự: ' + h(k.loi) + '</div>';
  var ds = (k.mon || []).slice(0, 2);
  if (!ds.length) return '';
  return '<div style="font-size:13px;color:#4b5563;margin:14px 0 5px;font-weight:700">MÓN TƯƠNG TỰ ĐANG BÁN</div>' +
    ds.map(function (m, i) {
      return '<div style="padding:10px 0;border-top:1px solid #f2f4f7"><div style="display:flex;align-items:center;gap:10px">' + anhMon(m.anh) +
        '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:700">' + h(m.ten) + '</div><div class="mut" style="' + DXM_CHU + '">' + h(dxmKeSize(m)) + '</div></div>' +
        '</div><button class="btn gh" data-dxmlay="' + i + '" style="margin:8px 0 0;' + DXM_NUT + '">Chép size và giá của món này</button></div>';
    }).join('') + (k.so_mon > ds.length ? '<button class="btn gh" data-dxmthem="1" style="margin:6px 0 0;' + DXM_NUT + '">Chọn món khác trong ' + k.so_mon + ' món cùng nhóm</button>' : '');
}
function dxmKeSize(m) {
  return (m.sizes || []).map(function (s) { return (s.ngan + ' ' + (s.gia ? money(s.gia) + ' đ' : 'chưa có giá')).replace(/ /g, '\u00a0'); }).join(' · ');
}
function dxmHtmlSize() {
  var f = DXM.f, k = DXM.goiY || {}, ds = f.cac_size || [], chon = ds.map(function (x) { return x.k; });
  var chip = (k.size || []).map(function (x) { return x.k; }).concat(['']).concat(chon);
  chip = chip.filter(function (x, i) { return chip.indexOf(x) === i; }).sort(function (a, b) { return dxmThuTu(a) - dxmThuTu(b); });
  var ra = f.size_cu ? '<div style="' + DXM_CHU + ';color:#92400e;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:9px 11px;margin-bottom:9px">Phiếu này trước ghi size là "' + h(f.size_cu) + '". Chọn từng size bên dưới, mỗi size ghi một giá.</div>' : '';
  ra += '<div style="display:flex;flex-wrap:wrap;gap:8px">' + chip.map(function (x) {
    return posChipNut('data-dxmsize="' + h(x) + '"', (chon.indexOf(x) >= 0 ? '✓ ' : '') + h(dxmNgan(x)), chon.indexOf(x) >= 0);
  }).join('') + posChipNut('data-dxmkhac="1"', '＋ Size khác', false) + '</div>';
  if (!ds.length) return ra + '<div class="mut" style="' + DXM_CHU + ';margin-top:9px">Chạm mọi size sẽ bán. Mỗi size có một giá riêng và ra một mã riêng. Món chỉ có một cỡ thì chạm Một cỡ.</div>';
  var luoi = 'display:grid;grid-template-columns:66px minmax(0,1fr) 92px 44px;gap:6px;align-items:center';
  ra += '<div style="' + luoi + ';margin-top:12px;font-size:13px;color:#6b7280"><div>Size</div><div>Giá bán (đ)</div><div style="text-align:center">Gợi ý</div><div></div></div>';
  var trong = 0, nguon = [];
  ds.forEach(function (d) {
    var g = dxmGiaGy(d.k), co = (k.da_co || {})[d.k];
    if (g && dxmGia(d.gia_ban) === null) trong++;
    if (g) (g.mon || []).forEach(function (m) { if (nguon.indexOf(m.ten) < 0) nguon.push(m.ten); });
    ra += '<div style="' + luoi + ';margin-top:7px"><div style="font-size:15px;font-weight:800">' + h(dxmNgan(d.k)) + '</div>' +
      '<input id="dxmGia_' + h(d.k.replace(':', '_')) + '" data-dxmgia="' + h(d.k) + '" class="nt" data-oso="tien" inputmode="numeric" aria-label="Giá bán ' + h(dxmNgan(d.k)) + '" value="' + h(d.gia_ban || '') + '" placeholder="Ghi giá" style="margin:0;min-height:48px;padding:0 10px;width:100%;box-sizing:border-box">' +
      (g ? '<button class="btn gh" data-dxmdung="' + h(d.k) + '" aria-label="Dùng giá gợi ý ' + h(dxmNgan(d.k)) + '" style="margin:0;min-height:44px;padding:0 4px;font-size:14px;width:100%">' + money(g.gia) + '</button>'
        : '<div class="mut" style="font-size:13px;text-align:center">chưa có</div>') +
      '<button class="btn gh" data-dxmbo="' + h(d.k) + '" aria-label="Bỏ ' + h(dxmNgan(d.k)) + '" style="margin:0;min-height:44px;padding:0;width:44px;font-size:18px">×</button></div>' +
      (co ? '<div style="' + DXM_CHU + ';color:#b3261e;margin-top:3px">' + h(dxmNgan(d.k)) + ' của món này đã có mã ' + h(co) + '. Bỏ size này.</div>' : '');
  });
  if (trong > 1) ra += '<button class="btn gh" data-dxmhet="1" style="margin:10px 0 0;' + DXM_NUT + '">Dùng giá gợi ý cho ' + trong + ' size còn trống</button>';
  ra += (k.nhac || []).map(function (c) { return '<div style="' + DXM_CHU + ';color:#92400e;margin-top:8px">⚠️ ' + h(c) + '</div>'; }).join('');
  ra += '<div class="mut" style="' + DXM_CHU + ';margin-top:8px">' + (nguon.length ? 'Giá gợi ý theo ' + h(nguon.slice(0, 3).join(', ')) + '.' : (f.nhom ? 'Giá gợi ý là giá ở giữa của các món cùng nhóm, cùng size.' : 'Chọn nhóm món để có giá gợi ý.')) + '</div>';
  return ra;
}
function dxmHtmlTp() {
  var co = dxmTachTp(DXM.f.thanh_phan), thap = co.map(function (x) { return x.toLowerCase(); });
  var gy = ((DXM.goiY || {}).thanh_phan || []).filter(function (x) { return thap.indexOf(x.toLowerCase()) < 0; });
  return '<div style="display:flex;flex-wrap:wrap;gap:8px">' + co.map(function (x) { return posChipNut('data-dxmtp="' + h(x) + '"', '✓ ' + h(x), true); }).join('') +
    gy.map(function (x) { return posChipNut('data-dxmtp="' + h(x) + '"', h(x), false); }).join('') + '</div>' +
    '<div class="row2" style="margin-top:' + (co.length + gy.length ? 9 : 0) + 'px"><button class="btn gh" data-dxmtpchon="1" style="margin:0;' + DXM_NUT + '">Chọn thành phần</button>' +
    '<button class="btn gh" data-dxmtpmoi="1" style="margin:0;' + DXM_NUT + '">＋ Tên chưa có</button></div>';
}
function dxmVe(id, html) { var o = document.getElementById(id); if (o) vgbVeGiuO(o, html); }
function dxmVeGoiY() {
  if (!DXM.f || !document.getElementById('dxmSize')) return;
  dxmDoc();
  dxmVe('dxmTenNhac', dxmHtmlTen());
  dxmVe('dxmGiong', dxmHtmlGiong());
  dxmVe('dxmSize', dxmHtmlSize());
  dxmVe('dxmTpO', dxmHtmlTp());
  dxmVe('dxmAt', dxmHtmlAt(DXM.f, DXM.cai.an_toan, dxmGyAt()));
  var t = document.getElementById('dxmTrung'), ds = ((DXM.goiY || {}).trung || []).filter(function (x) { return x.muc >= 2; });
  if (!t) return;
  var nang = ds.filter(function (x) { return x.muc >= 3; }).length;
  t.innerHTML = !ds.length ? '' : '<div class="card" style="padding:12px 14px;border:1.5px solid ' + (nang ? '#fecaca' : '#e5e7eb') +
    ';background:' + (nang ? '#fef2f2' : '#fff') + '"><div style="font-size:13px;font-weight:800;color:' + (nang ? '#991b1b' : '#4b5563') + '">' +
    (nang ? '⚠️ Đã có món trùng tên' : 'Món gần giống đã có') + ' · ' + ds.length + '</div>' +
    ds.slice(0, 3).map(function (x) {
      return '<div style="font-size:13px;padding:5px 0;border-top:1px solid #f2f4f7;margin-top:5px"><b>' + h(x.ma) + '</b> ' + h(x.ten) +
        '<div class="mut" style="font-size:13px">' + h(x.nhom) + (x.gia ? ' · ' + money(x.gia) + ' đ' : '') + (x.tat ? ' · đã khoá' : '') + '</div></div>';
    }).join('') + (ds.length > 3 ? '<div class="mut" style="font-size:13px;margin-top:4px">và ' + (ds.length - 3) + ' món nữa</div>' : '') +
    '<div class="mut" style="font-size:13px;margin-top:6px;line-height:1.5">Món đã có mã thì không cần đề xuất lại; đổi giá món cũ thì nhờ Kế toán sửa ở bảng giá.</div></div>';
}
/* ---- dị ứng, hạn dùng, bảo quản: dùng chung cho phiếu đề xuất và ô Xác nhận của Bếp trên thẻ món ----
   f: {di_ung, moc_han, han_gio, bao_quan}; dm: danh mục máy chủ gửi; gy: gợi ý; suy: nhóm công thức đang có, không bỏ được. THUẦN. */
function dxmDsUng(s) { return String(s || '').split(',').filter(function (x) { return x && x !== 'khong'; }); }
function dxmHtmlAt(f, dm, gy, suy) {
  if (!dm) return '';
  var nh = function (t) { return '<div style="font-size:14px;font-weight:700;margin:14px 0 7px">' + t + '</div>'; };
  var hang = function (ds) { return '<div style="display:flex;flex-wrap:wrap;gap:8px">' + ds.join('') + '</div>'; };
  var mot = function (o, ds) { return hang(ds.map(function (x) { var c = String(f[o] || '') === String(x.ma); return posChipNut('data-dxmat="' + o + ':' + x.ma + '" aria-pressed="' + c + '"', h(x.ten), c); })); };
  var ung = dxmDsUng(f.di_ung), ten = function (m) { return (dm.di_ung.filter(function (x) { return x.ma === m; })[0] || {}).ten || m; };
  gy = gy || {}; suy = suy || [];
  var them = (gy.di_ung || []).filter(function (m) { return ung.indexOf(m) < 0; }), ra = nh('Có nhóm dị ứng nào');
  if (them.length) ra += '<div style="' + DXM_CHU + ';color:#92400e;margin-bottom:7px">Theo tên thành phần, món này có thể có: ' + h(them.map(ten).join(', ')) + '.</div><div style="margin-bottom:9px">' + dxmNutNho('data-dxmat="gy_ung:1"', 'Chọn các nhóm này') + '</div>';
  ra += hang(dm.di_ung.map(function (x) { var c = ung.indexOf(x.ma) >= 0; return posChipNut('data-dxmat="di_ung:' + x.ma + '" aria-pressed="' + c + '"', (c ? '✓ ' : '') + h(x.ten), c); })
    .concat([posChipNut('data-dxmat="di_ung:khong" aria-pressed="' + (f.di_ung === 'khong') + '"', 'Không có nhóm nào', f.di_ung === 'khong')]));
  if (suy.length) ra += '<div class="mut" style="' + DXM_CHU + ';margin-top:7px">Công thức đang có: ' + h(suy.map(ten).join(', ')) + '. Các nhóm này luôn được chọn.</div>';
  var gio = dm.gio, g0 = +f.han_gio;
  if (g0 && !gio.some(function (g) { return g.gio === g0; })) gio = gio.concat([{ gio: g0, phu: g0 % 24 ? '' : g0 / 24 + ' ngày' }]);
  if (gy.mon && !(f.moc_han && g0 && f.bao_quan)) {
    var g1 = gy.mon.han_gio, tenO = function (ds, m) { return (ds.filter(function (x) { return x.ma === m; })[0] || {}).ten || ''; };
    if (gy.mon.chuan) ra += '<div style="' + DXM_CHU + ';color:#92400e;margin-top:14px">Hệ thống đề xuất theo nhóm ' + h(gy.mon.ten) + ': ' + h(tenO(dm.bao_quan, gy.mon.bao_quan)) + ', ' + (g1 % 24 ? g1 + ' giờ' : g1 / 24 + ' ngày') + ' từ lúc ' + h(tenO(dm.moc, gy.mon.moc_han).toLowerCase()) + '. Để trống thì dùng số này.</div>';
    ra += '<div style="margin-top:' + (gy.mon.chuan ? 9 : 14) + 'px">' + dxmNutNho('data-dxmat="gy_mon:1"', gy.mon.chuan ? 'Dùng đề xuất này' : 'Dùng hạn và bảo quản của ' + h(gy.mon.ten)) + '</div>';
  }
  return ra + nh('Hạn dùng tính từ lúc') + mot('moc_han', dm.moc) + nh('Dùng trong') + mot('han_gio', gio.map(function (g) { return { ma: g.gio, ten: g.gio + ' giờ' + (g.gio >= 24 && g.phu ? ' (' + g.phu + ')' : '') }; })) +
    nh('Bảo quản') + mot('bao_quan', dm.bao_quan);
}
/* Một lần chạm chip. Chạm lại chip đang chọn thì bỏ chọn. THUẦN, sửa thẳng f. */
function dxmBatAt(f, v, gy, suy) {
  var a = v.split(':'), o = a[0], x = a[1], ds = dxmDsUng(f.di_ung);
  suy = suy || [];
  if (o === 'gy_ung') f.di_ung = ds.concat(gy.di_ung.filter(function (m) { return ds.indexOf(m) < 0; })).join(',');
  else if (o === 'gy_mon') { f.moc_han = gy.mon.moc_han; f.han_gio = gy.mon.han_gio; f.bao_quan = gy.mon.bao_quan; }
  else if (o !== 'di_ung') f[o] = String(f[o] || '') === x ? '' : o === 'han_gio' ? +x : x;
  else if (x === 'khong') f.di_ung = suy.length ? suy.join(',') : f.di_ung === 'khong' ? '' : 'khong';
  else f.di_ung = (ds.indexOf(x) < 0 ? ds.concat([x]) : ds.filter(function (y) { return y !== x || suy.indexOf(y) >= 0; })).join(',');
}
function dxmGyAt() { return (DXM.goiY || {}).an_toan || {}; }
/* Màn con của btbXemMon: Bếp xác nhận dị ứng, hạn dùng, bảo quản một lần cho mọi size của món mới. */
function dxmXacNhanAt(m, xong) {
  var f = Object.assign({}, m.dat), dang = 0, r;
  btbHop('Dị ứng, bảo quản, hạn dùng', function () {
    var thieu = [[f.di_ung, 'nhóm dị ứng'], [f.moc_han, 'mốc tính hạn'], [+f.han_gio, 'số giờ dùng'], [f.bao_quan, 'cách bảo quản']].filter(function (x) { return !x[0]; }).map(function (x) { return x[1]; });
    return { than: '<div style="font-size:18px;font-weight:700;line-height:1.35">' + h(m.ten) + '</div><div style="font-size:14px;line-height:1.5;color:#4b5563">Áp cho mọi size. Khách đọc trên web và trên tem.</div>' + dxmHtmlAt(f, m.dm, null, m.suy),
      chan: thieu.length ? '<div style="font-size:14px;line-height:1.5;color:#4b5563;min-height:44px;display:flex;align-items:center">Còn phải chọn: ' + thieu.join(', ') + '</div>' : '<button type="button" class="btn" data-atluu="1" style="margin:0;min-height:48px">Xác nhận cho món này</button>' };
  }, async function (e, hop) {
    var c = e.target.closest('[data-dxmat]');
    if (c) { dxmBatAt(f, c.getAttribute('data-dxmat'), null, m.suy); return hop.ve(); }
    if (!e.target.closest('[data-atluu]') || dang) return;
    dang = 1; busy(1);
    try { r = await api('vagabond.mon_moi_buoc.luu_an_toan', { ma: m.ma, du_lieu: JSON.stringify(f) }); busy(0); } catch (x) { busy(0); dang = 0; return baoTin(errMsg(x)); }
    toast('Đã xác nhận cho món này.'); hop.dong(); xong(r);
  });
}
function dxmHtmlKenh() {
  var ds = (DXM.cai.kenh || []), co = DXM.f.kenh_ban ? DXM.f.kenh_ban.split(',') : ds.map(function (x) { return x.ma; });
  return '<div style="display:flex;flex-wrap:wrap;gap:8px">' + ds.map(function (x) { var c = co.indexOf(x.ma) >= 0; return posChipNut('data-dxmkenh="' + x.ma + '" aria-pressed="' + c + '"', (c ? '✓ ' : '') + h(x.ten), c); }).join('') + '</div>';
}
function dxmBatKenh(k) {
  var ds = DXM.cai.kenh.map(function (x) { return x.ma; }), co = DXM.f.kenh_ban ? DXM.f.kenh_ban.split(',') : ds.slice();
  co = ds.filter(function (x) { return x === k ? co.indexOf(x) < 0 : co.indexOf(x) >= 0; });
  if (!co.length) return toast('Chọn ít nhất một nơi bán.');
  DXM.f.kenh_ban = co.length === ds.length ? '' : co.join(',');
  dxmVe('dxmKenh', dxmHtmlKenh()); sdHen();
}
function dxmHtmlAnhWeb() {
  return DXM.f.anh ? ccCongTac('data-dxmanhweb="1"', +DXM.f.anh_web, 'Ảnh này đăng lên web được', 'Ảnh chụp đẹp, khách xem được. Tắt thì hệ thống chờ Marketing tải ảnh khác.') : '<div class="mut" style="' + DXM_CHU + '">Chưa có ảnh món. Marketing tải ảnh ở trình biên tập web sau cũng được.</div>';
}
/* Đổi size, tên, thành phần xong: vẽ lại các khối và hỏi lại gợi ý. */
function dxmDoiXong() { dxmVeGoiY(); dxmHoiGoiY(); }

/* ---- thao tác trên các khối ---- */
function dxmCoGia() { return (DXM.f.cac_size || []).some(function (x) { return dxmGia(x.gia_ban) !== null; }); }
function dxmDatSize(ds) {
  DXM.f.cac_size = ds.slice().sort(function (a, b) { return dxmThuTu(a.k) - dxmThuTu(b.k); });
  DXM.f.size_cu = '';
  dxmGhiOGia();
}
/* Giá đổi bằng nút (Chép size và giá, Dùng giá gợi ý) phải chép ra ô đang hiện: dxmDoc đọc ngược ô trước
   mỗi lần vẽ, ô còn giá cũ thì đè mất giá vừa chọn. */
function dxmGhiOGia() {
  Array.prototype.forEach.call(document.querySelectorAll('[data-dxmgia]'), function (o) {
    var d = dxmDongSize(o.getAttribute('data-dxmgia')); if (d) o.value = d.gia_ban || '';
  });
}
async function dxmBatSize(k) {
  dxmDoc();
  var f = DXM.f, ds = f.cac_size || [], co = dxmDongSize(k), toiDa = ((DXM.cai.size || {}).toi_da) || 12;
  if (co) dxmDatSize(ds.filter(function (x) { return x !== co; }));
  else if (!k) {
    if (ds.length && dxmCoGia() && !(await confirmSheet('Đổi sang Một cỡ?', 'Các size đã chọn và giá đã ghi sẽ bỏ hết.', 'Đổi sang Một cỡ', true))) return;
    if (DXM.f !== f) return;
    dxmDatSize([{ k: '', gia_ban: '' }]);
  } else {
    ds = ds.filter(function (x) { return x.k; });
    if (ds.length >= toiDa) return toast('Một phiếu tối đa ' + toiDa + ' size.');
    dxmDatSize(ds.concat([{ k: k, gia_ban: '' }]));
  }
  dxmDoiXong();
}
function dxmSizeKhac() {
  var kh = (DXM.cai && DXM.cai.size) || {}, f = DXM.f;
  /* Hộp nhiều cái chỉ là mã riêng ở nhóm Hộp bánh theo mùa; nhóm khác bán theo hộp thì khai combo. */
  var ds = (kh.loai || []).filter(function (l) { return l.k !== 'cai' || f.nhom === DXM.cai.nhom_hop; }).map(function (l) { return { value: l.k, label: l.ten, phu: 'Đo bằng ' + l.dv + ', từ ' + money(l.tu) + ' đến ' + money(l.den) }; })
    .concat((kh.chu || []).map(function (c) { return { value: c.k, label: c.ngan, phu: 'Không ghi số đo' }; }));
  sheet('Size khác', ds, '', async function (it) {
    var l = (kh.loai || []).filter(function (x) { return x.k === it.value; })[0];
    if (!l) { if (!dxmDongSize(it.value)) await dxmBatSize(it.value); return; }
    var v = await hoiChu(l.ten, 'Chỉ ghi số, đơn vị là ' + h(l.dv) + '. Mỗi lần một size.', '', { kieu: 'number', nut: 'Thêm size', goi_y: 'Ví dụ: ' + (l.k === 'cm' ? 18 : l.k === 'cai' ? 6 : 250),
      kiem: function (t) { var n = dxmGia(t); return n === null || n < l.tu || n > l.den ? 'Số từ ' + money(l.tu) + ' đến ' + money(l.den) + ' ' + l.dv + '.' : ''; } });
    var n = dxmGia(v);
    if (n === null || DXM.f !== f) return;
    if (dxmDongSize(l.k + ':' + n)) return toast(dxmNgan(l.k + ':' + n) + ' đã có trong phiếu.');
    await dxmBatSize(l.k + ':' + n);
  });
}
/* Lấy size và giá của một món đang bán. Size món này đã có mã thì không lấy. */
async function dxmLay(m) {
  dxmDoc();
  var f = DXM.f;
  if (dxmCoGia() && !(await confirmSheet('Chép size và giá của ' + m.ten + '?', 'Size và giá đang ghi sẽ được thay bằng của món này.', 'Chép size và giá'))) return;
  if (DXM.f !== f) return;
  var co = (DXM.goiY || {}).da_co || {}, ds = m.sizes || [], coSize = ds.some(function (s) { return s.k; });
  dxmDatSize(ds.filter(function (s) { return !co[s.k] && (s.k || !coSize); }).map(function (s) { return { k: s.k, gia_ban: s.gia ? money(s.gia) : '' }; }));
  toast('Đã chép size và giá. Sửa giá nếu món mới khác giá.');
  dxmDoiXong();
}
async function dxmChonGiong() {
  dxmDoc();
  var f = DXM.f, r;
  busy(true);
  try { r = await api('vagabond.de_xuat_mon.goi_y', dxmGuiGoiY(1)); } catch (e) { busy(false); return toast(errMsg(e), 6000); }
  busy(false);
  if (DXM.f !== f) return;
  sheet('Chọn món tương tự', (r.mon || []).map(function (m, i) { return { value: i, label: m.ten, phu: dxmKeSize(m), img: m.anh, mon: m }; }), null, function (it) { dxmLay(it.mon); }, 'tim');
}
function dxmDatTp(ds) { DXM.f.thanh_phan = ds.join('; '); dxmDoiXong(); sdHen(); }
async function dxmTpChon() {
  dxmDoc();
  var f = DXM.f;
  if (!DXM.tp) {
    busy(true);
    try { DXM.tp = await api('vagabond.de_xuat_mon.thanh_phan_goi_y', {}); } catch (e) { busy(false); return toast(errMsg(e), 6000); }
    busy(false);
    if (DXM.f !== f) return;
  }
  var ds = dxmTachTp([f.thanh_phan].concat((DXM.goiY || {}).thanh_phan || []).concat(DXM.tp || []).join(';'));
  var v = await hoiChonNhieu('Chọn thành phần', 'Tên từ các đề xuất trước, nguyên liệu và bán thành phẩm đang dùng.', ds.map(function (x) { return { k: x, nhan: x }; }), dxmTachTp(f.thanh_phan), 'Dùng các thành phần này', 'Để trống thành phần');
  if (v && DXM.f === f) dxmDatTp(v);
}
async function dxmTpMoi() {
  dxmDoc();
  var f = DXM.f, v = await hoiChu('Thành phần chưa có trong danh sách', 'Mỗi lần một tên, ví dụ: ganache Earl Grey.', '', { nut: 'Thêm' });
  if (v && String(v).trim() && DXM.f === f) dxmDatTp(dxmTachTp(f.thanh_phan + ';' + v));
}
function dxmBamKhoi(e) {
  var t = e.target.closest('button'); if (!t || !DXM.f) return;
  var co = function (n) { return t.hasAttribute('data-dxm' + n); }, lay = function (n) { return t.getAttribute('data-dxm' + n); };
  var k = DXM.goiY || {}, f = DXM.f, ten = document.getElementById('dxmTen');
  if (co('size')) return dxmBatSize(lay('size'));
  if (co('bo')) return dxmBatSize(lay('bo'));
  if (co('khac')) return dxmSizeKhac();
  if (co('lay')) return dxmLay(k.mon[+lay('lay')]);
  if (co('them')) return dxmChonGiong();
  if (co('tpchon')) return dxmTpChon();
  if (co('tpmoi')) return dxmTpMoi();
  dxmDoc();
  if (co('at')) { dxmBatAt(f, lay('at'), dxmGyAt()); dxmVe('dxmAt', dxmHtmlAt(f, DXM.cai.an_toan, dxmGyAt())); return sdHen(); }
  if (co('kenh')) return dxmBatKenh(lay('kenh'));
  if (co('tp')) {
    var x = lay('tp'), ds = dxmTachTp(f.thanh_phan);
    return dxmDatTp(ds.indexOf(x) >= 0 ? ds.filter(function (y) { return y !== x; }) : ds.concat([x]));
  }
  if (co('nhom')) { f.nhom = lay('nhom'); DXM.goiY = null; return scrDxmPhieu(f.name || ''); }
  if (co('tach')) {
    var s = k.size_ten.k;
    f.ten_mon = ten.value = k.ten_goc;
    k.size_ten = null;
    return dxmDongSize(s) ? dxmDoiXong() : dxmBatSize(s);
  }
  if (co('le')) { f.ten_mon = ten.value = k.theo_set.ten_le; k.theo_set = null; return dxmDoiXong(); }
  if (co('dau')) { f.ten_mon = ten.value = k.dau_ten + ' ' + String(f.ten_mon).trim(); return dxmDoiXong(); }
  if (co('dung') || co('het')) {
    (f.cac_size || []).forEach(function (d) {
      var g = dxmGiaGy(d.k);
      if (g && (co('dung') ? d.k === lay('dung') : dxmGia(d.gia_ban) === null)) d.gia_ban = money(g.gia);
    });
    dxmGhiOGia();
    dxmDoiXong();
  }
}

function dxmChonNhom() {
  var ds = ((DXM.cai && DXM.cai.nhom) || []).map(function (n) { return { value: n, label: n }; });
  sheet('Chọn nhóm món', ds, DXM.f.nhom, function (it) {
    dxmDoc();
    DXM.f.nhom = it.value;
    DXM.goiY = null;
    scrDxmPhieu(DXM.f.name || '');
  }, true);
}

/* Ảnh món: cắt vuông, nén (cùng cách màn Biên tập menu), tải công khai vì ảnh
   món còn lên web và Pancake. */
async function dxmTaiAnh() {
  var tep = await btmChonTep();
  if (!tep) return;
  busy(true);
  try {
    var n = await btmNenVuong(tep);
    var fd = new FormData();
    fd.append('file', n.blob, 'mon-moi-' + Date.now().toString(36) + '.jpg');
    fd.append('is_private', '0');
    fd.append('folder', 'Home');
    var hd = {};
    hd['X-Frappe-' + 'CSRF-' + 'Token'] = frappe.csrf_token;
    var r = await fetch('/api/method/upload_file', { method: 'POST', headers: hd, body: fd });
    var j = await r.json();
    var url = j && j.message ? (j.message.file_url || j.message.url) : '';
    if (!r.ok || !url) throw new Error(typeof vgbLoiTaiAnh === 'function' ? vgbLoiTaiAnh(j) : 'Không tải được ảnh lên.');
    busy(false);
    dxmDoc();
    DXM.f.anh = url;
    scrDxmPhieu(DXM.f.name || '');
  } catch (e) {
    busy(false);
    toast((e && e.message) || 'Không tải được ảnh lên.');
  }
}

/* Phần khách đọc trên phiếu đã gửi, chỉ hiện dòng có dữ liệu. */
function dxmXemKhach(f, dong) {
  var dm = DXM.cai.an_toan || {}, ten = function (ds, m) { return ((ds || []).filter(function (x) { return String(x.ma) === String(m); })[0] || {}).ten || ''; };
  return dong('Vị bánh', h(f.cau_vi || '')) + dong('Dị ứng', f.di_ung === 'khong' ? 'Không có nhóm nào' : h(dxmDsUng(f.di_ung).map(function (m) { return ten(dm.di_ung, m); }).join(', '))) +
    dong('Hạn dùng', +f.han_gio ? f.han_gio + ' giờ' + (f.moc_han ? ' từ lúc ' + h(ten(dm.moc, f.moc_han).toLowerCase()) : '') : '') + dong('Bảo quản', h(ten(dm.bao_quan, f.bao_quan))) +
    dong('Bán ở', f.kenh_ban ? h(f.kenh_ban.split(',').map(function (k) { return ten(DXM.cai.kenh, k); }).join(', ')) : '');
}

/* ---------------- phiếu ---------------- */
function scrDxmPhieu(name) {
  name = name || '';
  var kp = dxmKhoiPhuc;
  dxmKhoiPhuc = null;
  if (kp && (!DXM.f || (DXM.f.name || '') !== name)) {
    if (name) return dxmNapLaiNhap(name, kp);
    DXM.f = dxmTrang();
    DXM.goiY = null;
  }
  if (kp && DXM.f && DXM.f.quyen && DXM.f.quyen.sua) dxmGhepNhap(DXM.f, kp);
  var f = DXM.f;
  if (!f) { go(scrDxMon, true); return; }
  var q = f.quyen || {}, sua = !!q.sua, tieuDe = 'Đề xuất món mới';
  if (!DXM.cai) {
    frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang đọc nhóm món...</div></div>');
    var dauCai = dxmDau(false);
    dxmCai().then(function () { if (dxmConDung(dauCai)) scrDxmPhieu(name); }, function (e) {
      if (!dxmConDung(dauCai)) return;
      frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>');
    });
    return;
  }
  var nhan = function (t, phu) {
    return '<div style="font-size:13px;color:#4b5563;margin:12px 0 5px;font-weight:700">' + t +
      (phu ? ' <span style="font-weight:400;color:#6b7280">' + phu + '</span>' : '') + '</div>';
  };
  var chon = function (id, chu, phu) {
    return '<div id="' + id + '" role="button" tabindex="0" data-phim="1" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:48px;padding:8px 12px;border:1.5px solid #e5e7eb;border-radius:11px;cursor:pointer">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:' + (chu ? '#101828' : '#98a2b3') + '">' + h(chu || 'Chọn nhóm món') + '</div>' +
      (phu ? '<div class="mut" style="font-size:13px">' + h(phu) + '</div>' : '') + '</div><span style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
  };
  var html = '';
  if (f.trang_thai) {
    html += '<div class="card" style="padding:12px 14px;display:flex;flex-direction:row;align-items:center;gap:10px">' +
      '<div style="flex:1;min-width:0;font-size:13px;color:#4b5563;line-height:1.5">' + h(f.nguoi_de_xuat) + ' gửi ' + h(dxmNgay(f.ngay_gui)) +
      (f.nguoi_duyet ? '<br>Kế toán xử lý: ' + h(f.nguoi_duyet) + (f.ngay_duyet ? ' · ' + h(dxmNgay(f.ngay_duyet)) : '') : '') + '</div>' +
      '<div class="st ' + (DXM_MAU[f.trang_thai] || 'n') + '" style="font-size:13px">' + h(f.trang_thai) + '</div></div>';
  }
  if (f.ly_do_tra && f.trang_thai === 'Trả lại') {
    html += '<div class="card" style="padding:12px 14px;background:#fef2f2;border:1.5px solid #fecaca">' +
      '<div style="font-size:13px;font-weight:800;color:#991b1b">Kế toán trả lại</div>' +
      '<div style="font-size:14px;color:#7f1d1d;margin-top:3px;line-height:1.5;white-space:pre-line">' + h(f.ly_do_tra) + '</div>' +
      (sua ? '<div class="mut" style="font-size:13px;margin-top:5px">Sửa theo ý Kế toán rồi bấm Gửi lại Kế toán.</div>' : '') + '</div>';
  }
  var dsSize = f.cac_size || [], coMa = dsSize.filter(function (x) { return x.ma_mon; });
  if (f.ma_mon && !coMa.length) coMa = [{ ma_mon: f.ma_mon, ngan: 'Một cỡ' }];
  if (coMa.length) {
    html += '<div class="card" style="padding:12px 14px;background:#f0fdf4;border:1.5px solid #86efac">' +
      '<div style="font-size:13px;color:#15803d;font-weight:800">ĐÃ CÓ ' + (coMa.length > 1 ? coMa.length + ' MÃ' : 'MÃ') + '</div>' +
      (DXM.cai.la_duyet && coMa.length > 1 ? '<button class="btn gh" id="dxmWebHet" style="margin:9px 0 0;' + DXM_NUT + '">Cả ' + coMa.length + ' size lên web</button>' : '') +
      coMa.map(function (x) {
        return '<div style="margin-top:10px"><div style="font-size:16px;font-weight:800">' + h(x.ma_mon) + (coMa.length > 1 ? ' <span style="font-weight:600">· ' + h(x.ngan) + '</span>' : '') + '</div>' +
          (DXM.cai.la_duyet ? '<button class="btn gh" data-dxmweb="' + h(x.ma_mon) + '" style="margin:6px 0 0;' + DXM_NUT + '">Đưa lên web</button>' +
            '<div id="dxmWebBao_' + h(x.ma_mon) + '" style="font-size:13px;line-height:1.5"></div>' : '') + '</div>';
      }).join('') + '</div>';
    if (f.the_mon !== undefined) html += '<button class="btn' + (f.the_mon ? ' gh' : '') + '" id="dxmThe" style="margin:0 0 12px;' + DXM_NUT + '">' + (f.the_mon ? 'Xem thẻ món và việc mở bán' : 'Báo món này cho cả công ty') + '</button>';
  }

  html += '<div class="card" style="padding:12px 14px">';
  html += '<div style="display:flex;gap:12px;align-items:center">' +
    '<div style="width:72px;height:72px;flex:none;border-radius:12px;overflow:hidden;background:#f3f4f6;display:flex;align-items:center;justify-content:center;font-size:30px">' +
    (f.anh ? '<img src="' + h(f.anh) + '" style="width:100%;height:100%;object-fit:cover" alt="">' : '🍰') + '</div>' +
    '<div style="flex:1;min-width:0">' + (sua
      ? '<button class="btn gh" id="dxmAnh" style="margin:0;' + DXM_NUT + '">' + (f.anh ? 'Đổi ảnh món' : 'Chụp hoặc chọn ảnh món') + '</button>' +
        '<div class="mut" style="font-size:13px;margin-top:4px">Ảnh vuông, máy tự cắt và nén.</div>'
      : '<div style="font-size:16px;font-weight:800">' + h(f.ten_mon) + (f.quy_cach ? ', ' + h(f.quy_cach) : '') + '</div>' +
        '<div class="mut" style="font-size:13px">' + h(f.nhom) + '</div>') + '</div></div>';

  if (sua) {
    html += nhan('TÊN MÓN');
    html += '<input id="dxmTen" class="nt" value="' + h(f.ten_mon) + '" placeholder="Ví dụ: Bánh Red Cinnamon Roll" style="margin:0;min-height:48px">';
    html += '<div id="dxmTenNhac">' + dxmHtmlTen() + '</div>';
    html += nhan('NHÓM MÓN', '(nhóm bán ra)');
    html += chon('dxmNhom', f.nhom, f.nhom ? 'Chạm để đổi nhóm' : 'Nhóm quyết định mã món và size, giá gợi ý');
    html += '<div id="dxmGiong">' + dxmHtmlGiong() + '</div>';
    html += nhan('SIZE VÀ GIÁ', '(mỗi size một giá, một mã)');
    html += '<div id="dxmSize">' + dxmHtmlSize() + '</div>';
    html += nhan('THÀNH PHẦN', '(Sales đọc để tư vấn khách)');
    html += '<div id="dxmTpO">' + dxmHtmlTp() + '</div>';
    html += nhan('NGÀY MỞ BÁN', '(các bộ phận chuẩn bị theo ngày này)');
    html += '<button class="btn gh" id="dxmNgayBan" style="margin:0;' + DXM_NUT + '">' + (f.ngay_ban ? h(dmy(f.ngay_ban)) : 'Chọn ngày') + '</button>' +
      '<div class="mut" style="' + DXM_CHU + ';margin-top:6px">Để trống thì hệ thống lấy một tuần sau khi có mã, dời được sau.</div>';
    html += '<div style="margin-top:20px;padding-top:14px;border-top:1px solid #e4e7ec"><div style="font-size:16px;font-weight:800">Phần khách đọc</div><div class="mut" style="' + DXM_CHU + ';margin-top:3px">Không bắt buộc. Điền đủ thì bánh tự hiện trên web đúng ngày mở bán; còn thiếu thì hệ thống nhắc đúng bộ phận.</div></div>';
    html += nhan('VỊ BÁNH', '(hai ba câu: vị chính, lớp bánh)');
    html += '<textarea id="dxmVi" class="nt" maxlength="300" rows="3" placeholder="Ví dụ: Bông lan vani mềm, kem tươi nhẹ, dâu tươi chua dịu giữa các lớp." style="margin:0;min-height:92px;padding:12px;font-size:15px;line-height:1.5;text-align:left;font-weight:400;resize:vertical">' + h(f.cau_vi || '') + '</textarea>';
    html += '<div id="dxmAt">' + dxmHtmlAt(f, DXM.cai.an_toan, dxmGyAt()) + '</div>';
    html += nhan('BÁN Ở ĐÂU') + '<div id="dxmKenh">' + dxmHtmlKenh() + '</div>';
    html += '<div id="dxmAnhWeb" style="margin-top:10px">' + dxmHtmlAnhWeb() + '</div>';
  } else {
    var dong = function (t, v) {
      return v ? '<div style="display:flex;gap:12px;padding:8px 0;border-top:1px solid #f2f4f7"><div class="mut" style="font-size:13px;flex:0 0 92px">' + t + '</div>' +
        '<div style="font-size:14px;flex:1;min-width:0;white-space:pre-line">' + v + '</div></div>' : '';
    };
    var duKien = q.duyet && !f.gop, cot = 'display:grid;grid-template-columns:' + (duKien ? '76px 1fr 1fr 96px' : '92px 1fr 1fr') + ';gap:8px;align-items:center;padding:8px 0;border-top:1px solid #f2f4f7';
    html += '<div style="margin-top:12px"><div style="' + cot + ';font-size:13px;color:#6b7280"><div>Size</div><div style="text-align:right">Giá bán (đ)</div><div style="text-align:right">Gợi ý</div>' + (duKien ? '<div style="text-align:right">Mã dự kiến</div>' : '') + '</div>' +
      dsSize.map(function (x, i) {
        return '<div style="' + cot + ';font-size:14px"><b>' + h(x.ngan) + '</b><b style="text-align:right">' + (x.gia_ban || 'chưa ghi') + '</b>' +
          '<span class="mut" style="text-align:right">' + (x.gia_goi_y ? money(x.gia_goi_y) : 'chưa có') + '</span>' +
          (duKien ? '<span style="text-align:right;font-size:13px">' + h(f.tien_to === null ? 'đang đọc...' : ((f.ds_ma_du_kien || [f.ma_du_kien])[i] || 'chưa đoán được')) + '</span>' : '') + '</div>';
      }).join('') + '</div>';
    if (q.duyet) html += (f.nhac || []).map(function (c) { return '<div style="' + DXM_CHU + ';color:#92400e;padding:6px 0">⚠️ ' + h(c) + '</div>'; }).join('');
    html += dong('Thành phần', h(f.thanh_phan)) + dong('Ngày mở bán', f.ngay_ban ? h(dmy(f.ngay_ban)) : '') + dong('Mô tả', h(f.mo_ta)) + dxmXemKhach(f, dong);
  }
  html += '</div>';
  if (sua) html += '<div id="dxmTrung"></div>';

  /* Phần của Kế toán: đổi nhóm, xem mã dự kiến, duyệt hoặc trả lại. Giá là giá
     người đề xuất chốt (anh Việt 07/12), Kế toán không sửa; sai thì Trả lại. */
  if (q.duyet) {
    html += '<div class="card" style="padding:12px 14px;border:1.5px solid #c7d2fe">' +
      '<div style="font-size:13px;font-weight:800;color:#4338ca">KẾ TOÁN DUYỆT</div>' + nhan('NHÓM MÓN', '(đổi được trước khi duyệt)') +
      chon('dxmNhomKt', f.nhom, '') +
      (f.tien_to || f.tien_to === null ? '' : nhan('TIỀN TỐ MÃ', '(nhóm chưa có, 2 đến 6 chữ in hoa)') +
        '<input id="dxmTt" class="nt" style="margin:0;min-height:48px;text-transform:uppercase" placeholder="Ví dụ: BANU">') +
      '<div class="mut" style="font-size:13px;margin-top:6px;line-height:1.5">Số cuối là dự kiến, hệ thống cấp số thật lúc bấm Duyệt và tạo mã.</div>' +
      (f.gop ? '<div style="' + DXM_CHU + ';color:#b3261e;margin-top:6px">Phiếu ghi gộp ' + dsSize.length + ' size với một giá nên chưa tạo mã được. Trả lại để người đề xuất ghi giá từng size.</div>' : '') +
      '<button class="btn gh" id="dxmTra" style="margin-top:10px;' + DXM_NUT + '">Trả lại người đề xuất</button></div>';
  }
  if (q.huy) html += '<button class="btn dg" id="dxmHuy" style="margin-top:4px;' + DXM_NUT + '">Huỷ đề xuất</button>';

  var nutChinh = q.duyet ? (f.gop ? '' : '<button class="btn" id="dxmDuyet" style="margin:0">Duyệt và tạo ' + (dsSize.length > 1 ? dsSize.length + ' mã' : 'mã') + '</button>')
    : (q.gui ? '<button class="btn" id="dxmGui" style="margin:0">' + (f.trang_thai === 'Trả lại' ? 'Gửi lại Kế toán' : 'Gửi Kế toán tạo mã') + '</button>' : '');
  var b = frame(tieuDe, html, nutChinh ? { footer: nutChinh } : null);

  var noi = function (id, fn) { var o = document.getElementById(id); if (o) o.onclick = fn; };
  noi('dxmAnh', dxmTaiAnh);
  noi('dxmNhom', function () { dxmDoc(); dxmChonNhom(); });
  noi('dxmNhomKt', function () { dxmChonNhomKt(); });
  noi('dxmNgayBan', function () { dxmDoc(); pickDate(f.ngay_ban || addDays(today(), 7), function (v) { f.ngay_ban = v || ''; scrDxmPhieu(name); sdHen(); }, 'Ngày mở bán'); });
  noi('dxmThe', async function () {
    if (f.the_mon) return btbMoThe(f.the_mon);
    if (!(await confirmSheet('Báo món này cho cả công ty?', 'Thẻ món ghim lên Bảng thông báo của mọi người, mỗi người nhận một thông báo trên điện thoại. Các bộ phận nhận việc chuẩn bị mở bán.', 'Báo cả công ty'))) return;
    busy(true);
    try { f.the_mon = (await api('vagabond.mon_moi.bao_ca_cong_ty', { phieu: f.name })).tin; } catch (e) { busy(false); return baoTin(errMsg(e)); }
    busy(false); toast('Đã ghim thẻ món cho cả công ty.'); btbMoThe(f.the_mon);
  });
  noi('dxmGui', dxmGui);
  noi('dxmDuyet', function () { dxmDuyet(); });
  noi('dxmTra', dxmTra);
  noi('dxmHuy', dxmHuy);
  var nutWeb = function (ma) { return b.querySelector('[data-dxmweb="' + ma + '"]'); };
  var lenWeb = function (ma) { return dmWebMot(ma, nutWeb(ma), 'dxmWebBao_' + ma); };
  coMa.forEach(function (x) { var o = nutWeb(x.ma_mon); if (o) o.onclick = function () { lenWeb(x.ma_mon); }; });
  /* Lần lượt từng mã, không gửi cùng lúc: web gom các size cùng tên vào một bánh. Mã đã xong
     (nút đã khoá) thì bỏ qua, nên bấm lại chỉ làm phần còn thiếu. */
  noi('dxmWebHet', async function () {
    var nut = this; nut.disabled = true;
    for (var i = 0; i < coMa.length; i++) {
      var o = nutWeb(coMa[i].ma_mon);
      if (o && !o.disabled) await lenWeb(coMa[i].ma_mon);
    }
    nut.disabled = false;
  });
  if (sua) {
    var ot = document.getElementById('dxmTen');
    if (ot) ot.oninput = function () { dxmDoc(); dxmHoiGoiY(); };
    ['dxmTenNhac', 'dxmGiong', 'dxmSize', 'dxmTpO', 'dxmAt', 'dxmKenh'].forEach(function (id) { noi(id, dxmBamKhoi); });
    var os = document.getElementById('dxmSize');
    if (os) os.oninput = function () { dxmDoc(); dxmHoiGoiY(); };
    noi('dxmAnhWeb', function (e) { if (!e.target.closest('[data-dxmanhweb]')) return; f.anh_web = +f.anh_web ? 0 : 1; this.innerHTML = dxmHtmlAnhWeb(); sdHen(); });
    dxmVeGoiY();
    if (!DXM.goiY) dxmHoiGoiY();
  }
  return b;
}

/* Kế toán đổi nhóm: hỏi lại máy chủ mã dự kiến của nhóm mới. Phiếu chưa đổi
   nhóm trên máy chủ; nhom gửi kèm lúc Duyệt. Trả lời muộn của nhóm cũ bị bỏ. */
function dxmChonNhomKt() {
  var ds = ((DXM.cai && DXM.cai.nhom) || []).map(function (n) { return { value: n, label: n }; });
  sheet('Đổi nhóm món', ds, DXM.f.nhom, function (it) {
    var f = DXM.f, nhom = it.value;
    f.nhom = nhom;
    f.ma_du_kien = '';
    f.ds_ma_du_kien = null;
    f.tien_to = null;
    scrDxmPhieu(f.name || '');
    var dauNhom = dxmDau(false);
    api('vagabond.de_xuat_mon.ma_du_kien', { nhom: nhom, so_ma: (f.cac_size || []).length || 1 }).then(function (r) {
      if (DXM.f !== f || f.nhom !== nhom || !dxmConDung(dauNhom)) return;
      var m = r || {};
      f.tien_to = m.tien_to || '';
      f.ma_du_kien = m.ma_du_kien || '';
      f.ds_ma_du_kien = m.ds_ma_du_kien || null;
      scrDxmPhieu(f.name || '');
    }, function (e) { if (dxmConDung(dauNhom)) toast(errMsg(e)); });
  }, true);
}

async function dxmGui() {
  dxmDoc();
  var f = DXM.f, ds = f.cac_size || [], r, ky = null;
  if (String(f.ten_mon || '').trim().length < 3) return toast('Gõ đủ tên món.');
  if (!f.nhom) return toast('Chọn nhóm món.');
  if (!ds.length) return toast('Chọn ít nhất một size, hoặc Một cỡ.');
  for (var i = 0; i < ds.length; i++) {
    var g = dxmGia(ds[i].gia_ban), dau = ds.length > 1 ? dxmNgan(ds[i].k) + ': ' : '';
    if (g === null) return toast(dau + 'Ghi giá bán, hoặc bấm giá gợi ý bên cạnh.');
    if (g <= 0) return toast(dau + 'Giá bán phải lớn hơn 0 đ.');
  }
  busy(true);
  /* Soát giá trên đúng số sắp gửi. Đọc hỏng thì vẫn gửi: đây là lời nhắc, máy chủ mới là nơi chặn. */
  try { ky = await api('vagabond.de_xuat_mon.goi_y', dxmGuiGoiY()); } catch (e) { ky = null; }
  busy(false);
  if (DXM.f !== f) return;
  if (ky && ky.theo_set) { DXM.goiY = ky; dxmVeGoiY(); return baoTin(ky.theo_set.cau); }
  if (ky && (ky.nhac || []).length && !(await confirmSheet('Soát lại giá trước khi gửi', ky.nhac.join('\n'), 'Giá đúng, gửi Kế toán'))) return;
  if (DXM.f !== f) return;
  busy(true);
  try {
    r = await api('vagabond.de_xuat_mon.gui', { name: f.name || null, du_lieu: JSON.stringify({ ten_mon: f.ten_mon, nhom: f.nhom, anh: f.anh, thanh_phan: f.thanh_phan, ngay_ban: f.ngay_ban || '',
      cau_vi: f.cau_vi || '', di_ung: f.di_ung || '', moc_han: f.moc_han || '', han_gio: +f.han_gio || 0, bao_quan: f.bao_quan || '', kenh_ban: f.kenh_ban || '', anh_web: +f.anh_web ? 1 : 0,
      cac_size: ds.map(function (x) { return { k: x.k, gia_ban: dxmGia(x.gia_ban) }; }) }) });
  } catch (e) { busy(false); return baoTin(errMsg(e)); }
  busy(false);
  DXM.f = dxmNhan(r);
  toast('Đã gửi Kế toán. Có mã là hệ thống báo Zalo.');
  go(scrDxMon, true);
}

async function dxmDuyet() {
  var f = DXM.f, ot = document.getElementById('dxmTt');
  busy(true);
  var r;
  try {
    r = await api('vagabond.de_xuat_mon.duyet', { name: f.name, nhom: f.nhom, tien_to: ot ? String(ot.value || '').trim().toUpperCase() : null });
  } catch (e) {
    busy(false);
    return baoTin(errMsg(e));
  }
  busy(false);
  DXM.f = dxmNhan(r);
  var soMa = (r.cac_size || []).length;
  toast('Đã tạo ' + (soMa > 1 ? soMa + ' mã, từ ' : 'mã ') + r.ma_mon + (r.the_mon ? '. Đã ghim thẻ món cho cả công ty.' : '. Chưa ghim được thẻ món, bấm Báo món này cho cả công ty.'));
  scrDxmPhieu(r.name);
}

async function dxmTra() {
  var ly = await hoiChu('Trả lại người đề xuất', 'Ghi rõ cần sửa gì: tên, nhóm, giá hay thành phần.', '', { nhieu_dong: 1, nut: 'Trả lại', goi_y: 'Ví dụ: giá thấp hơn các món cùng size, xem lại' });
  if (ly == null || !String(ly).trim()) return;
  busy(true);
  try { var r = await api('vagabond.de_xuat_mon.tra_lai', { name: DXM.f.name, ly_do: ly }); }
  catch (e) { busy(false); return baoTin(errMsg(e)); }
  busy(false);
  DXM.f = dxmNhan(r);
  toast('Đã trả lại người đề xuất.');
  go(scrDxMon, true);
}

async function dxmHuy() {
  if (!(await confirmSheet('Huỷ đề xuất này?', 'Kế toán sẽ không nhận đề xuất này nữa. Muốn gửi lại thì lập đề xuất mới.', 'Huỷ đề xuất', true))) return;
  busy(true);
  try { await api('vagabond.de_xuat_mon.huy', { name: DXM.f.name }); }
  catch (e) { busy(false); return baoTin(errMsg(e)); }
  busy(false);
  toast('Đã huỷ đề xuất.');
  go(scrDxMon, true);
}
