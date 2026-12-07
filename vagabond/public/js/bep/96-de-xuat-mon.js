/* ================= v732 Đề xuất món mới (anh Việt duyệt ảnh 07/12/2026) =================

   Thay nhóm Zalo "Tạo code món mới". Mọi tài khoản gửi đề xuất: ảnh món, tên,
   nhóm, quy cách, giá bán (người đề xuất chốt, hệ thống gợi ý), thành phần.
   Kế toán nhận ở Việc cần làm, bấm "Duyệt và tạo mã" là máy cấp mã theo nhóm
   bằng cùng bộ cấp mã của màn Danh mục sản phẩm; hoặc Trả lại kèm lý do.
   Máy chủ: vagabond/de_xuat_mon.py. Bản nháp tự lưu: sdKhai 'de_xuat_mon' ở
   48-ban-soan-do.js, màn ghép lại từ dxmKhoiPhuc lúc dựng. */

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

/* Câu giải thích giá gợi ý, cho người đề xuất biết số từ đâu ra. THUẦN. */
function dxmCauGoiY(g) {
  if (!g || !g.gia) return 'Chưa gợi ý được: nhóm này chưa có món nào đang bán có giá.';
  var ra = g.nguon === 'gan'
    ? 'Theo ' + g.mon_gan.length + ' món gần tên: ' + g.mon_gan.map(function (m) { return m.ten + ' ' + money(m.gia) + ' đ'; }).join('; ') + '.'
    : 'Theo ' + g.so_mon_nhom + ' món cùng nhóm.';
  if (g.thap && g.cao && g.so_mon_nhom > 1) ra += ' Nhóm này thường bán ' + money(g.thap) + ' đến ' + money(g.cao) + ' đ.';
  return ra;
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
    chang: { ds: DXM_TT.map(function (c) { return { k: c[0], ten: c[1] }; }), dem: demTt, chon: DXM.tt || '', tatCa: 'Mọi trạng thái' },
    ho: [{ k: 'nhom', ds: Object.keys(kq.dem_nhom || {}).sort().map(function (n) { return { k: n, ten: dsNhanGon(n) }; }),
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
        '<div class="l2" style="font-size:13px">' + h(x.nhom) + ' · ' + money(x.gia_ban) + ' đ' + (x.ma_mon ? ' · mã ' + h(x.ma_mon) : '') + '</div>' +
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

function dxmTrang() {
  return { name: '', ten_mon: '', nhom: '', quy_cach: '', gia_ban: '', anh: '', thanh_phan: '', mo_ta: '', trang_thai: null,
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
var DXM_O_SUA = ['ten_mon', 'nhom', 'quy_cach', 'gia_ban', 'anh', 'thanh_phan', 'mo_ta'];
function dxmGhepNhap(f, kp) {
  DXM_O_SUA.forEach(function (k) { if (kp && kp[k] !== undefined && kp[k] !== null) f[k] = kp[k]; });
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
  DXM.f = Object.assign({}, r, { gia_ban: r.gia_ban ? money(r.gia_ban) : '' });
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
  DXM.f = Object.assign({}, r, { gia_ban: r.gia_ban ? money(r.gia_ban) : '' });
  DXM.goiY = null;
  go(function () { return scrDxmPhieu(name); });
}

/* Đọc ô đang gõ vào DXM.f trước khi vẽ lại. */
function dxmDoc() {
  var f = DXM.f; if (!f) return;
  [['dxmTen', 'ten_mon'], ['dxmQc', 'quy_cach'], ['dxmGiaO', 'gia_ban'], ['dxmTp', 'thanh_phan'], ['dxmMoTa', 'mo_ta']].forEach(function (c) {
    var o = document.getElementById(c[0]); if (o) f[c[1]] = o.value;
  });
}

/* Giá gợi ý và món trùng tên: hỏi máy chủ khi đổi nhóm hoặc gõ tên. Lượt về
   trễ (đã có lượt mới hơn) thì bỏ, không đè lên phiếu đang gõ. */
var dxmTre = null;
function dxmHoiGoiY() {
  if (dxmTre) clearTimeout(dxmTre);
  dxmTre = setTimeout(async function () {
    var f = DXM.f; if (!f) return;
    var luot = ++DXM.lanGy, gui = { nhom: f.nhom || '', ten: f.ten_mon || '', quy_cach: f.quy_cach || '' };
    if (!gui.nhom && String(gui.ten).trim().length < 3) { DXM.goiY = null; return dxmVeGoiY(); }
    var kq = null;
    try { kq = await api('vagabond.de_xuat_mon.goi_y', gui); } catch (e) { kq = { loi: errMsg(e) }; }
    if (luot !== DXM.lanGy || !DXM.f || DXM.f.nhom !== gui.nhom) return;
    DXM.goiY = kq;
    dxmVeGoiY();
  }, 350);
}

function dxmVeGoiY() {
  var o = document.getElementById('dxmGoiY'), t = document.getElementById('dxmTrung');
  var k = DXM.goiY, f = DXM.f || {};
  if (o) {
    if (!f.nhom) o.innerHTML = '<div class="mut" style="font-size:13px">Chọn nhóm món để hệ thống gợi ý giá.</div>';
    else if (!k) o.innerHTML = '<div class="mut" style="font-size:13px">Đang tính giá gợi ý...</div>';
    else if (k.loi) o.innerHTML = '<div style="font-size:13px;color:#b3261e">Chưa tính được giá gợi ý: ' + h(k.loi) + '</div>';
    else {
      var g = k.gia;
      o.innerHTML = '<div style="padding:10px 12px;border:1.5px solid #c7d2fe;background:#eef2ff;border-radius:11px">' +
        '<div style="display:flex;align-items:center;gap:10px"><div style="flex:1;min-width:0">' +
        '<div style="font-size:13px;color:#4338ca;font-weight:700">Hệ thống gợi ý</div>' +
        '<div style="font-size:18px;font-weight:800">' + (g && g.gia ? money(g.gia) + ' đ' : 'Chưa có') + '</div></div>' +
        (g && g.gia ? '<button class="btn gh" id="dxmDungGia" style="width:auto;margin:0;min-height:44px;padding:0 14px;font-size:14px">Dùng giá gợi ý</button>' : '') +
        '</div><div style="font-size:13px;color:#4b5563;margin-top:6px;line-height:1.5">' + h(dxmCauGoiY(g)) + '</div></div>';
      var nd = document.getElementById('dxmDungGia');
      if (nd) nd.onclick = function () {
        var oi = document.getElementById('dxmGiaO');
        if (oi) oi.value = money(g.gia);
        DXM.f.gia_ban = money(g.gia);
      };
    }
  }
  if (t) {
    var ds = (k && k.trung) || [];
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
}

function dxmChonNhom(laKeToan) {
  var ds = ((DXM.cai && DXM.cai.nhom) || []).map(function (n) { return { value: n, label: n }; });
  sheet('Chọn nhóm món', ds, DXM.f.nhom, function (it) {
    dxmDoc();
    DXM.f.nhom = it.value;
    DXM.goiY = null;
    scrDxmPhieu(DXM.f.name || '');
    if (!laKeToan) dxmHoiGoiY();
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
  if (f.ma_mon) {
    html += '<div class="card" style="padding:12px 14px;background:#f0fdf4;border:1.5px solid #86efac">' +
      '<div style="font-size:13px;color:#15803d;font-weight:800">ĐÃ CÓ MÃ</div>' +
      '<div style="font-size:18px;font-weight:800;margin-top:2px">' + h(f.ma_mon) + '</div>' +
      (DXM.cai.la_duyet ? '<button class="btn gh" id="dxmPan" style="margin-top:10px;' + DXM_NUT + '">Đồng bộ mã này sang Pancake</button>' +
        '<div id="dmBao_' + h(f.ma_mon) + '" style="font-size:13px;margin-top:6px;line-height:1.5"></div>' +
        '<button class="btn gh" id="dxmWeb" style="margin-top:8px;' + DXM_NUT + '">Đưa lên web</button>' +
        '<div id="dxmWebBao" style="font-size:13px;margin-top:6px;line-height:1.5"></div>' : '') + '</div>';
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
    html += nhan('NHÓM MÓN', '(nhóm bán ra)');
    html += chon('dxmNhom', f.nhom, f.nhom ? 'Chạm để đổi nhóm' : 'Mã món theo nhóm, ví dụ nhóm Bánh nướng ra mã BANU');
    html += nhan('QUY CÁCH HOẶC SIZE', '(nếu có, gắn vào tên món)');
    html += '<input id="dxmQc" class="nt" value="' + h(f.quy_cach) + '" placeholder="Ví dụ: size 16cm, hộp 6 cái" style="margin:0;min-height:48px">';
    html += nhan('GIÁ BÁN (đ)', '(người đề xuất chốt)');
    html += '<input id="dxmGiaO" class="nt" inputmode="numeric" value="' + h(f.gia_ban) + '" placeholder="Ví dụ: 85.000" style="margin:0;min-height:48px">';
    html += '<div id="dxmGoiY" style="margin-top:8px"></div>';
    html += nhan('THÀNH PHẦN', '(Kế toán và Sales đọc để tư vấn khách)');
    html += '<textarea id="dxmTp" class="nt" rows="3" placeholder="Ví dụ: vỏ croissant; nhân quế, cream cheese; ganache Earl Grey" style="margin:0">' + h(f.thanh_phan) + '</textarea>';
    html += nhan('MÔ TẢ NGẮN', '(nếu đã có)');
    html += '<textarea id="dxmMoTa" class="nt" rows="2" placeholder="Để trống thì hệ thống lấy tên món" style="margin:0">' + h(f.mo_ta) + '</textarea>';
  } else {
    var dong = function (t, v) {
      return v ? '<div style="display:flex;gap:12px;padding:8px 0;border-top:1px solid #f2f4f7"><div class="mut" style="font-size:13px;flex:0 0 92px">' + t + '</div>' +
        '<div style="font-size:14px;flex:1;min-width:0;white-space:pre-line">' + v + '</div></div>' : '';
    };
    html += '<div style="margin-top:10px">' +
      dong('Giá bán', '<b>' + money(f.gia_ban ? dxmGia(f.gia_ban) : 0) + ' đ</b>' + (f.gia_goi_y ? ' <span class="mut">· gợi ý lúc gửi ' + money(f.gia_goi_y) + ' đ</span>' : '')) +
      dong('Thành phần', h(f.thanh_phan)) + dong('Mô tả', h(f.mo_ta)) + '</div>';
  }
  html += '</div>';
  if (sua) html += '<div id="dxmTrung"></div>';

  /* Phần của Kế toán: đổi nhóm, xem mã dự kiến, duyệt hoặc trả lại. Giá là giá
     người đề xuất chốt (anh Việt 07/12), Kế toán không sửa; sai thì Trả lại. */
  if (q.duyet) {
    html += '<div class="card" style="padding:12px 14px;border:1.5px solid #c7d2fe">' +
      '<div style="font-size:13px;font-weight:800;color:#4338ca">KẾ TOÁN DUYỆT</div>' + nhan('NHÓM MÓN', '(đổi được trước khi duyệt)') +
      chon('dxmNhomKt', f.nhom, '') +
      '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:10px">' +
      '<span class="mut" style="font-size:13px">Mã dự kiến</span><b style="font-size:16px">' + h(f.tien_to === null ? 'đang đọc...' : (f.ma_du_kien || 'chưa đoán được')) + '</b></div>' +
      (f.tien_to || f.tien_to === null ? '' : nhan('TIỀN TỐ MÃ', '(nhóm chưa có, 2 đến 6 chữ in hoa)') +
        '<input id="dxmTt" class="nt" style="margin:0;min-height:48px;text-transform:uppercase" placeholder="Ví dụ: BANU">') +
      '<div class="mut" style="font-size:13px;margin-top:6px;line-height:1.5">Số cuối là dự kiến, hệ thống cấp số thật lúc bấm Duyệt và tạo mã.</div>' +
      '<button class="btn gh" id="dxmTra" style="margin-top:10px;' + DXM_NUT + '">Trả lại người đề xuất</button></div>';
  }
  if (q.huy) html += '<button class="btn dg" id="dxmHuy" style="margin-top:4px;' + DXM_NUT + '">Huỷ đề xuất</button>';

  var nutChinh = q.duyet ? '<button class="btn" id="dxmDuyet" style="margin:0">Duyệt và tạo mã</button>'
    : (q.gui ? '<button class="btn" id="dxmGui" style="margin:0">' + (f.trang_thai === 'Trả lại' ? 'Gửi lại Kế toán' : 'Gửi Kế toán tạo mã') + '</button>' : '');
  var b = frame(tieuDe, html, nutChinh ? { footer: nutChinh } : null);

  var noi = function (id, fn) { var o = document.getElementById(id); if (o) o.onclick = fn; };
  noi('dxmAnh', dxmTaiAnh);
  noi('dxmNhom', function () { dxmDoc(); dxmChonNhom(false); });
  noi('dxmNhomKt', function () { dxmChonNhomKt(); });
  noi('dxmGui', dxmGui);
  noi('dxmDuyet', function () { dxmDuyet(0); });
  noi('dxmTra', dxmTra);
  noi('dxmHuy', dxmHuy);
  noi('dxmPan', function () { dmDayMot(f.ma_mon, document.getElementById('dxmPan'), 0); });
  noi('dxmWeb', function () { dmWebMot(f.ma_mon, document.getElementById('dxmWeb'), 'dxmWebBao'); });
  ['dxmTen', 'dxmQc'].forEach(function (id) {
    var o = document.getElementById(id);
    if (o) o.oninput = function () { dxmDoc(); dxmHoiGoiY(); };
  });
  ['dxmGiaO', 'dxmTp', 'dxmMoTa'].forEach(function (id) {
    var o = document.getElementById(id);
    if (o) o.oninput = dxmDoc;
  });
  if (sua) { dxmVeGoiY(); if (!DXM.goiY) dxmHoiGoiY(); }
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
    f.tien_to = null;
    scrDxmPhieu(f.name || '');
    var dauNhom = dxmDau(false);
    api('vagabond.de_xuat_mon.ma_du_kien', { nhom: nhom }).then(function (r) {
      if (DXM.f !== f || f.nhom !== nhom || !dxmConDung(dauNhom)) return;
      var m = r || {};
      f.tien_to = m.tien_to || '';
      f.ma_du_kien = m.ma_du_kien || '';
      scrDxmPhieu(f.name || '');
    }, function (e) { if (dxmConDung(dauNhom)) toast(errMsg(e)); });
  }, true);
}

async function dxmGui() {
  dxmDoc();
  var f = DXM.f, gia = dxmGia(f.gia_ban);
  if (String(f.ten_mon || '').trim().length < 3) return toast('Gõ đủ tên món.');
  if (!f.nhom) return toast('Chọn nhóm món.');
  if (gia === null) return toast('Ghi giá bán. Bấm Dùng giá gợi ý nếu chưa chắc.');
  if (gia <= 0) return toast('Giá bán phải lớn hơn 0 đ.');
  busy(true);
  var r;
  try {
    r = await api('vagabond.de_xuat_mon.gui', { name: f.name || null, du_lieu: JSON.stringify({ ten_mon: f.ten_mon, nhom: f.nhom,
      quy_cach: f.quy_cach, gia_ban: gia, anh: f.anh, thanh_phan: f.thanh_phan, mo_ta: f.mo_ta }) });
  } catch (e) { busy(false); return baoTin(errMsg(e)); }
  busy(false);
  DXM.f = Object.assign({}, r, { gia_ban: money(r.gia_ban) });
  toast('Đã gửi Kế toán. Có mã là hệ thống báo Zalo.');
  go(scrDxMon, true);
}

async function dxmDuyet(boQuaTrung) {
  var f = DXM.f, ot = document.getElementById('dxmTt');
  busy(true);
  var r;
  try {
    r = await api('vagabond.de_xuat_mon.duyet', { name: f.name, nhom: f.nhom, tien_to: ot ? String(ot.value || '').trim().toUpperCase() : null,
      bo_qua_trung: boQuaTrung ? 1 : 0 });
  } catch (e) {
    busy(false);
    var msg = errMsg(e);
    if (!boQuaTrung && msg.indexOf('Đã có mã') === 0) {
      if (await confirmSheet('Món này đã có mã rồi', msg, 'Vẫn tạo mã mới', true)) return dxmDuyet(1);
      return;
    }
    return baoTin(msg);
  }
  busy(false);
  DXM.f = Object.assign({}, r, { gia_ban: money(r.gia_ban) });
  toast('Đã tạo mã ' + r.ma_mon + '. Đã báo Zalo nhóm Bán hàng, Marketing.');
  scrDxmPhieu(r.name);
}

async function dxmTra() {
  var ly = await hoiChu('Trả lại người đề xuất', 'Ghi rõ cần sửa gì: tên, nhóm, giá hay thành phần.', '', { nhieu_dong: 1, nut: 'Trả lại', goi_y: 'Ví dụ: giá thấp hơn các món cùng size, xem lại' });
  if (ly == null || !String(ly).trim()) return;
  busy(true);
  try { var r = await api('vagabond.de_xuat_mon.tra_lai', { name: DXM.f.name, ly_do: ly }); }
  catch (e) { busy(false); return baoTin(errMsg(e)); }
  busy(false);
  DXM.f = Object.assign({}, r, { gia_ban: money(r.gia_ban) });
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
