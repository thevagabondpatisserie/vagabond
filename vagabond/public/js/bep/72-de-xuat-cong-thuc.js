/* ---------- 72. Phiếu Đề xuất công thức (v656, anh Việt 13/11/2026) ----------

   Bếp (Hân, Linh, Lab) ghi công thức bánh mới trên điện thoại: tên bánh, các
   size, từng thành phần chọn mã có sẵn hoặc gõ tên mới, gram từng size, và
   bấm chip thành phần đó VÀO ĐÂU (ruột cấp 1, khuôn cấp 2, thành phẩm). Bấm
   Gửi Kế toán. Khải chọn mã thành phẩm từng size, bấm Tạo mã và công thức (máy
   tạo mã BTP, mã cấp 1, cấp 2, công thức nháp), xem lại rồi Ghi sổ tất cả.

   Bốn ý thêm anh duyệt: gõ tên mới thì máy báo mã gần giống; giá vốn dự kiến
   và % giá bán (tính ở máy chủ, một nguồn, hiện sau mỗi lần Lưu); nhập một
   size, bấm Gợi ý size khác; sửa công thức đang dùng cũng qua phiếu (Đề xuất
   điều chỉnh) có bảng trước và sau. Máy chủ: vagabond/de_xuat_cong_thuc.py. */

var DX = { ds: null, tt: '', f: null, goiY: {} };
/* LUẬT LÕI (anh Việt 19/12/2026): công thức chỉ gồm nguyên liệu và bán thành phẩm, không bao
   giờ công cụ dụng cụ, tài sản, văn phòng phẩm, dịch vụ. Bao bì chỉ ở thành phần của bánh
   thành phẩm, không trong công thức con. Cùng danh sách với de_xuat_cong_thuc.NHOM_NL_CONG_THUC
   và NHOM_BAO_BI (ca thu_goi_y_nguyen_lieu_916 chốt khớp). */
var DX_NHOM_NL = ['Nguyên vật liệu Thô', 'Nguyên vật liệu Sonneto', 'Bán thành phẩm Bánh', 'Bán thành phẩm Nước', 'Nhân bán thành phẩm'];
var DX_NHOM_BAO_BI = ['Bao bì'];
function dxNhomChon(baoBi) { return leavesUnder(DX_NHOM_NL.concat(baoBi ? DX_NHOM_BAO_BI : [])); }
var dxKhoiPhuc = null;
var DX_SIZE = ['12', '16', '18', '20', 'Slice'];
var DX_DICH = [
  ['cap1', 'Ruột (cấp 1)', 'Ghép vào ruột bánh'],
  ['cap2', 'Khuôn (cấp 2)', 'Bọc vào khuôn, chờ trang trí'],
  ['thanh_pham', 'Thành phẩm', 'Trang trí lúc hoàn thiện']
];
var DX_TT = [['', 'Tất cả'], ['Nháp', 'Nháp'], ['Chờ Kế toán', 'Chờ Kế toán'], ['Trả lại bếp', 'Trả lại bếp'],
  ['Đã tạo nháp', 'Đã tạo nháp'], ['Đã ghi sổ', 'Đã ghi sổ'], ['Đã huỷ', 'Đã huỷ']];
var DX_MAU_TT = { 'Nháp': 'n', 'Chờ Kế toán': 'w', 'Trả lại bếp': 'r', 'Đã tạo nháp': 'w', 'Đã ghi sổ': 'g', 'Đã huỷ': 'n' };
var DX_NUT = 'min-height:44px;font-size:14px';
/* 21/12: nhóm mã cấp 1, cấp 2 Kế toán chọn tay (cùng de_xuat_cong_thuc.NHOM_THANH_PHAN, NHOM_CAP_CU). */
var DX_NHOM_CAP = ['Bán thành phẩm Bánh', 'Nhân bán thành phẩm'];
/* Size tròn đo bằng cm (cùng luật so_size của máy chủ): máy tính được theo diện tích khuôn. */
function dxSizeTron(s) { return /^\s*(size\s*)?\d{1,2}([.,]\d)?\s*(cm)?\s*$/i.test(String(s || '')) && parseFloat(String(s).replace(/[^\d.,]/g, '').replace(',', '.')) > 0; }
/* 21/12 (anh Việt chọn): Bếp chỉ ghi gram một size. Màn Bếp hiện các size tròn Bếp đã tự ghi
   (không phải ô máy tính), các size không tròn (Slice), và size tròn đầu tiên nếu Bếp chưa ghi size tròn nào. */
function dxSizeBep(x, sizes) {
  var may = x.gram_may || [], g = x.gram || {};
  var tu = sizes.filter(function (s) { return dxSizeTron(s) && may.indexOf(s) < 0 && !dxTrong(g[s]); });
  if (!tu.length) tu = sizes.filter(dxSizeTron).slice(0, 1);
  return sizes.filter(function (s) { return tu.indexOf(s) >= 0 || !dxSizeTron(s); });
}

/* Ô gram người chưa ghi gì (cùng luật o_trong của máy chủ): số 0 người ghi KHÔNG trống (Codex #900). */
function dxTrong(v) { return v == null || String(v).trim() === ''; }
function dxSo(v) { var n = parseFloat(String(v == null ? '' : v).replace(',', '.')); return isFinite(n) ? n : 0; }
function dxId() { return 'd' + Date.now().toString(36) + Math.floor(Math.random() * 1000); }

/* Danh sách phiếu: thanh công cụ chung (chip trạng thái có đếm, ô tìm mã phiếu
   hoặc tên bánh lọc ở máy chủ), 50 phiếu một trang, Trang trước, Trang sau. */
async function scrDxDs() {
  if (qvChan('DXCT', 'Đề xuất công thức')) return;
  var lan = DX.lanDs = (DX.lanDs || 0) + 1, kq;
  frame('Phiếu đề xuất công thức', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang đọc phiếu...</div></div>');
  try { kq = await api('vagabond.de_xuat_cong_thuc.danh_sach', { trang_thai: DX.tt || null, tim: DX.tim || '', trang: DX.trang || 0 }); }
  catch (e) {
    if (lan !== DX.lanDs) return;
    frame('Phiếu đề xuất công thức', '<div class="emp"><div class="e1">🔒</div><div>' + h(errMsg(e)) + '</div></div>'); return;
  }
  if (lan !== DX.lanDs) return;
  DX.ds = kq.ds || [];
  var cc = { ma: 'dx', tim: { gt: DX.tim || '', goiY: 'Tìm mã phiếu hoặc tên bánh' },
    chang: { nhieu: 1, ds: DX_TT.slice(1).map(function (c) { return { k: c[0], ten: c[1] }; }),
      dem: Object.assign({ '': (kq.dem || {}).tat_ca || 0 }, kq.dem || {}), chon: DX.tt || '', tatCa: 'Tất cả' } };
  /* v880 (Khải 16/12, anh Việt chọn A): Bếp viết sổ như cũ, chụp trang sổ, máy đọc thành phiếu. */
  var body = (kq.chi_doc ? '<div class="card" style="padding:12px 14px">Chỉ xem. Giá vốn đang ẩn; người có quyền lập công thức mới được sửa hoặc chụp sổ.</div>' : '<button id="dxChup" style="display:flex;gap:14px;align-items:center;width:100%;min-height:84px;padding:14px 16px;border:0;border-radius:22px;' +
    'background:linear-gradient(135deg,#2a2c6b,#3c7fa8);color:#fff;text-align:left;font:inherit;margin-bottom:12px;cursor:pointer">' +
    '<span style="flex:none;width:52px;height:52px;border-radius:16px;background:rgba(255,255,255,.18);display:flex;align-items:center;justify-content:center;font-size:26px">📷</span>' +
    '<span style="flex:1;min-width:0"><b style="font-size:17px;display:block">Chụp trang sổ công thức</b>' +
    '<span style="font-size:13.5px;line-height:1.4;opacity:.92">Chụp 1 đến 5 trang. Máy đọc thành phiếu nháp, bạn chọn dòng máy chưa chắc rồi gửi Kế toán.</span></span></button>' +
    '<div class="mut" style="font-size:13px;line-height:1.5;margin-bottom:9px">Bếp ghi công thức bánh mới hoặc đề xuất sửa công thức đang dùng; Kế toán lên mã và ghi sổ.</div>' +
    /* v916 (anh Việt 19/12): danh sách chữ viết tắt của Bếp, thêm được, máy tự ghi nhớ. */
    '<button id="dxKyHieu" style="display:flex;gap:12px;align-items:center;width:100%;min-height:60px;padding:10px 14px;border:1.5px solid #d7dce5;border-radius:18px;' +
    'background:#fff;color:#20242e;text-align:left;font:inherit;margin:0 0 12px;cursor:pointer">' +
    '<span style="flex:none;font-size:22px">📝</span><span style="flex:1;min-width:0"><b style="font-size:15px;display:block">Ký hiệu viết tắt của Bếp</b>' +
    '<span style="font-size:13px;line-height:1.4;color:#4b5563">Whip, Gel, White C... máy đọc sổ hiểu là nguyên liệu nào</span></span>' +
    '<span style="flex:none;color:#6b7280;font-size:18px">›</span></button>') +
    dsCongCu(cc) +
    (DX.ds.length ? '<div class="lst">' + DX.ds.map(function (x) {
      return '<div class="li" data-dxmo="' + h(x.name) + '" style="min-height:44px;cursor:pointer"><div class="lt">' +
        '<div class="l1">' + h(x.ten_banh || '(chưa đặt tên)') + '</div>' +
        '<div class="l2">' + h(x.name) + ' · ' + h(x.loai) + ' · ' + h(x.ten_nguoi_de_xuat) + ' · ' + h(x.modified) + '</div></div>' +
        '<div style="text-align:right"><div class="st ' + (DX_MAU_TT[x.trang_thai] || 'n') + '">' + h(x.trang_thai) + '</div></div></div>';
    }).join('') + '</div>' : '<div class="emp"><div class="e1">📝</div><div class="e2">' +
      (DX.tim || DX.tt ? 'Không có phiếu khớp bộ lọc. Bấm Tất cả hoặc xoá ô tìm.' : (kq.chi_doc ? 'Chưa có phiếu nào trong công ty đang xem.' : 'Chưa có phiếu nào. Bấm nút tròn dấu cộng để lập phiếu.')) + '</div></div>') +
    ((DX.trang || kq.con_nua) ? '<div class="row2" style="margin-top:9px"><button class="btn gh" id="dxTruoc" style="' + DX_NUT + '"' + (DX.trang ? '' : ' disabled') + '>Trang trước</button>' +
      '<button class="btn gh" id="dxSau" style="' + DX_NUT + '"' + (kq.con_nua ? '' : ' disabled') + '>Trang sau</button></div>' : '');
  var b = frame('Phiếu đề xuất công thức', body, { fab: !kq.chi_doc, onFab: kq.chi_doc ? null : dxMoi });
  b.onclick = function (e) {
    var m = e.target.closest('[data-dxmo]');
    if (m) return dxMo(m.getAttribute('data-dxmo'));
  };
  dsCongCuNoi(b, cc, function (k, v) {
    if (k === 'chang') DX.tt = v || '';
    if (k === 'tim') DX.tim = v || '';
    DX.trang = 0;
    go(scrDxDs, true);
  });
  var ch = document.getElementById('dxChup');
  if (ch) ch.onclick = function () { dxChupSo(); };
  var kyh = document.getElementById('dxKyHieu');
  if (kyh) kyh.onclick = function () { go(scrDxKyHieu); };
  var tr = document.getElementById('dxTruoc'), sa = document.getElementById('dxSau');
  if (tr) tr.onclick = function () { DX.trang = Math.max(0, (DX.trang || 0) - 1); go(scrDxDs, true); };
  if (sa) sa.onclick = function () { DX.trang = (DX.trang || 0) + 1; go(scrDxDs, true); };
}

/* v916 Ký hiệu viết tắt của Bếp (anh Việt 19/12/2026): chữ Bếp viết trên sổ (Whip, Gel) và
   nguyên liệu nó chỉ. Bếp thêm được; gửi phiếu thì máy tự ghi mã Bếp đã chọn (Máy nhớ); dòng
   sai thì Tắt. Máy đọc sổ và ô gợi ý mã dùng chính danh sách này (vagabond/ky_hieu_bep.py). */
var DX_KH_NGUON = [['', 'Tất cả'], ['Bếp thêm', 'Bếp thêm'], ['Máy nhớ', 'Máy nhớ'], ['Có sẵn', 'Có sẵn'], ['tat', 'Đã tắt']];
var DX_KH_MO_TA = { 'Bếp thêm': 'Bếp thêm', 'Máy nhớ': 'Máy nhớ', 'Có sẵn': 'Có sẵn trong máy' };
function dxKhTinhTrang(x) {
  if (x.tat) return ['n', 'Đã tắt'];
  if (!x.ma) return ['g', 'Tìm theo tên'];
  if (x.nguon === 'Bếp thêm' || x.so_phieu >= 2) return ['g', 'Tự điền'];
  return ['w', 'Gợi ý đầu'];
}
async function scrDxKyHieu() {
  var conMan = vgbManNay(scrDxKyHieu), lan = DX.lanKh = (DX.lanKh || 0) + 1, kq;
  var TUA = 'Ký hiệu viết tắt';
  frame(TUA, '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang đọc danh sách ký hiệu...</div></div>');
  try { kq = await api('vagabond.ky_hieu_bep.danh_sach', { nguon: DX.khNguon || '', tim: DX.khTim || '' }); }
  catch (e) {
    if (lan !== DX.lanKh || !conMan()) return;
    frame(TUA, '<div class="emp"><div class="e1">🔒</div><div class="e2">Chưa đọc được danh sách: ' + h(errMsg(e)) + '</div></div>'); return;
  }
  if (lan !== DX.lanKh || !conMan()) return;
  var ds = kq.ds || [], dem = kq.dem || {};
  var cc = { ma: 'dxkh', tim: { gt: DX.khTim || '', goiY: 'Tìm chữ viết, tên nguyên liệu' },
    chang: { nhieu: 1, ds: DX_KH_NGUON.slice(1).map(function (c) { return { k: c[0], ten: c[1] }; }),
      dem: Object.assign({ '': dem.tat_ca || 0 }, dem), chon: DX.khNguon || '', tatCa: 'Tất cả' } };
  var body = '<div class="mut" style="font-size:13px;line-height:1.5;margin-bottom:9px">Chữ Bếp viết tắt trên sổ và nguyên liệu nó chỉ. ' +
    'Máy đọc sổ dùng danh sách này. Bếp chọn mã cho một dòng sổ rồi gửi phiếu thì máy tự ghi vào đây; cùng một mã ở 2 phiếu thì lần sau máy tự điền.</div>' +
    dsCongCu(cc) +
    (ds.length ? '<div class="lst">' + ds.map(function (x, i) {
      var tt = dxKhTinhTrang(x), chi = x.ma ? (x.ten_ma || x.ma) : x.ten_day;
      var phu = (DX_KH_MO_TA[x.nguon] || x.nguon) + (x.nguon === 'Máy nhớ' ? ' từ ' + x.so_phieu + ' phiếu đã gửi' : '') + (x.ma ? '' : ' · máy tìm mã có chữ này');
      return '<div class="li" data-dxkh="' + i + '" role="button" tabindex="0" data-phim="1" style="min-height:44px;cursor:pointer"><div class="lt">' +
        '<div class="l1">' + h(x.viet) + ' → ' + h(chi || '') + '</div>' +
        '<div class="l2">' + h(phu) + '</div></div>' +
        '<div style="text-align:right"><div class="st ' + tt[0] + '">' + h(tt[1]) + '</div></div></div>';
    }).join('') + '</div>' : '<div class="emp"><div class="e1">📝</div><div class="e2">' +
      (DX.khTim || DX.khNguon ? 'Không có ký hiệu khớp bộ lọc. Bấm Tất cả hoặc xoá ô tìm.' : 'Chưa có ký hiệu nào. Bấm nút tròn dấu cộng để thêm chữ Bếp hay viết.') + '</div></div>');
  var b = frame(TUA, body, { fab: true, onFab: dxKhThem });
  b.addEventListener('click', function (e) {
    var r = e.target.closest('[data-dxkh]');
    if (r) dxKhBam(ds[+r.getAttribute('data-dxkh')]);
  });
  dsCongCuNoi(b, cc, function (k, v) {
    if (k === 'chang') DX.khNguon = v || '';
    if (k === 'tim') DX.khTim = v || '';
    go(scrDxKyHieu, true);
  });
}
async function dxKhBam(x) {
  if (!x) return;
  var chon = await hoiChon(x.viet, h(x.ma ? (x.ten_ma || x.ma) : x.ten_day), [x.tat
    ? { k: 'bat', nhan: 'Bật lại', mo_ta: 'Máy đọc sổ dùng lại ký hiệu này.' }
    : { k: 'tat', nhan: 'Tắt ký hiệu này', mo_ta: 'Máy thôi dùng ký hiệu này khi đọc sổ và gợi ý mã. Không xoá, bật lại được.' }]);
  if (!chon) return;
  try {
    await api('vagabond.ky_hieu_bep.doi_tat', x.name ? { tat: chon === 'tat' ? 1 : 0, name: x.name } : { tat: chon === 'tat' ? 1 : 0, khoa_san: x.khoa });
    toast(chon === 'tat' ? 'Đã tắt ký hiệu ' + x.viet : 'Đã bật lại ký hiệu ' + x.viet);
  } catch (e) { return toast(errMsg(e), 5000); }
  go(scrDxKyHieu, true);
}
async function dxKhThem() {
  var viet = await hoiChu('Thêm ký hiệu', 'Chữ Bếp viết trên sổ, ví dụ Whip, Gel, White C.', '', { bat_buoc: true, goi_y: 'Whip', nut: 'Tiếp' });
  if (!viet) return;
  var kieu = await hoiChon('"' + viet + '" là gì?', '', [
    { k: 'ma', nhan: 'Chọn mã nguyên liệu', mo_ta: 'Máy điền luôn mã này mỗi khi sổ ghi "' + viet + '".' },
    { k: 'ten', nhan: 'Gõ tên đầy đủ để máy tìm', mo_ta: 'Ví dụ whipping cream. Máy gợi ý các mã có chữ này, Bếp chọn.' }]);
  if (!kieu) return;
  var luu = async function (tham) {
    try { await api('vagabond.ky_hieu_bep.them', Object.assign({ viet: viet }, tham)); toast('Đã thêm ký hiệu ' + viet); }
    catch (e) { return toast(errMsg(e), 5000); }
    go(scrDxKyHieu, true);
  };
  if (kieu === 'ma') return mfgPickItem('Mã cho "' + viet + '"', dxNhomChon(false), function (code) { luu({ ma: code }); });
  var ten = await hoiChu('Tên đầy đủ của "' + viet + '"', 'Gõ như tên nguyên liệu trên hệ thống, không cần dấu.', '', { bat_buoc: true, goi_y: 'whipping cream' });
  if (ten) luu({ ten_day: ten });
}

/* v887 (anh Việt 17/12: mở phiếu trống không thấy chỗ chụp): phiếu mới chưa có thành phần cũng có nút chụp sổ. */
function dxNutChupPhieu() {
  return '<button id="dxChupPhieu" style="display:flex;gap:12px;align-items:center;width:100%;min-height:64px;padding:12px 14px;border:0;border-radius:18px;' +
    'background:linear-gradient(135deg,#2a2c6b,#3c7fa8);color:#fff;text-align:left;font:inherit;margin:4px 0 10px;cursor:pointer">' +
    '<span style="flex:none;font-size:24px">📷</span><span style="flex:1;min-width:0"><b style="font-size:15.5px;display:block">Chụp trang sổ công thức</b>' +
    '<span style="font-size:13px;line-height:1.4;opacity:.92">Máy đọc sổ thành phiếu nháp. Hoặc thêm thành phần bằng các nút dưới.</span></span></button>';
}

/* v880: thu nhỏ ảnh ở điện thoại (cạnh dài tối đa DX_ANH_CANH, JPEG) cho rẻ tiền AI và nhanh tải lên. */
var DX_ANH_CANH = 1600;
var DX_ANH_TOI_DA = 5;
function dxThuNho(tep) {
  return new Promise(function (ok, hong) {
    var url = URL.createObjectURL(tep), im = new Image();
    im.onload = function () {
      var k = Math.min(1, DX_ANH_CANH / Math.max(im.naturalWidth, im.naturalHeight));
      var cv = document.createElement('canvas');
      cv.width = Math.round(im.naturalWidth * k); cv.height = Math.round(im.naturalHeight * k);
      cv.getContext('2d').drawImage(im, 0, 0, cv.width, cv.height);
      URL.revokeObjectURL(url);
      ok(cv.toDataURL('image/jpeg', 0.82));
    };
    im.onerror = function () { URL.revokeObjectURL(url); hong(new Error('Không mở được ảnh ' + (tep.name || ''))); };
    im.src = url;
  });
}

function dxChupSo(dau) {
  /* v887 (Codex #845): chụp từ phiếu mới còn trống thì mang theo tên bánh và size đã nhập. */
  var inp = document.createElement('input');
  inp.type = 'file';
  inp.accept = 'image/*';
  inp.multiple = true;
  inp.onchange = async function () {
    var ds = Array.prototype.slice.call(inp.files || []);
    if (!ds.length) return;
    if (ds.length > DX_ANH_TOI_DA) return toast('Mỗi lần tối đa ' + DX_ANH_TOI_DA + ' trang sổ. Chọn bớt rồi chụp lại.', 6000);
    var r;
    busy(1);
    try {
      var anh = [];
      for (var i = 0; i < ds.length; i++) anh.push(await dxThuNho(ds[i]));
      var tham = { anh: JSON.stringify(anh) };
      if (dau) { tham.ten_banh = dau.ten_banh || ''; tham.sizes = JSON.stringify(dau.sizes || []); }
      r = await api('vagabond.doc_so_cong_thuc.doc_anh', tham);
    } catch (e) { busy(0); return toast(errMsg(e), 8000); }
    busy(0);
    dxNap(r);
    DX.goiY = {}; DX.ds = null;
    go(function () { return scrDxSua(r.name); });
  };
  inp.click();
}

/* THUẦN: số dòng con đã có mã và số dòng còn chờ Bếp chọn (cùng phép với doc_so_cong_thuc.dem). */
function dxDem(dl) {
  var khop = 0, cho = 0;
  (dl.dong || []).forEach(function (x) {
    ((x.con || {}).dong || []).forEach(function (y) { if ((y.can_chon && !y.ma) || y.xem_so) cho++; else khop++; });
  });
  return { khop: khop, cho: cho };
}

function dxMoi() {
  DX.f = { name: '', loai: 'Mới', ten_banh: '', trang_thai: 'Nháp', du_lieu: { sizes: [], dong: [] }, ma_tp: {}, gia: {}, thieu_gia: [],
    quyen: { sua: 1, duyet: ctGhiSoDuoc() ? 1 : 0 } };
  DX.goiY = {};
  go(function () { return scrDxSua(''); });
}

async function dxMo(name) {
  busy(1);
  try { var r = await api('vagabond.de_xuat_cong_thuc.chi_tiet', { name: name }); busy(0); dxNap(r); }
  catch (e) { busy(0); return toast(errMsg(e), 6000); }
  DX.goiY = {};
  go(function () { return scrDxSua(name); });
}

/* Từ màn công thức: bếp đề xuất sửa công thức đang dùng. */
async function dxDieuChinh(bom) {
  busy(1);
  try { var r = await api('vagabond.de_xuat_cong_thuc.tu_cong_thuc', { bom: bom }); busy(0); }
  catch (e) { busy(0); return toast(errMsg(e), 6000); }
  if (r.ghi_chu) toast(r.ghi_chu, 7000);
  DX.f = { name: '', loai: 'Điều chỉnh', bom_goc: bom, ten_banh: r.ten_banh, trang_thai: 'Nháp', du_lieu: r.du_lieu, me: r.me, dvt_me: r.dvt,
    ly_do: '', ma_tp: {}, gia: {}, thieu_gia: [], quyen: { sua: 1, duyet: ctGhiSoDuoc() ? 1 : 0 } };
  DX.goiY = {};
  go(function () { return scrDxSua(''); });
}

function dxNap(r) {
  var mtp = {}, mc = {};
  Object.keys(r.gia || {}).forEach(function (s) { if (r.gia[s].ma_tp) mtp[s] = { ma: r.gia[s].ma_tp, ten: r.gia[s].ten_tp }; });
  /* 21/12: mã cấp Kế toán đã chọn tay (máy chủ trả trong ma_cap từng size). */
  Object.keys(r.ma_cap || {}).forEach(function (s) {
    Object.keys(r.ma_cap[s] || {}).forEach(function (c) { var v = r.ma_cap[s][c] || {}; if (v.chon) { mc[s] = mc[s] || {}; mc[s][c] = { ma: v.chon, ten: v.ten_chon || v.chon }; } });
  });
  DX.f = Object.assign({}, r, { ma_tp: mtp, ma_cap_chon: mc });
}

function dxSuaDuoc() { var f = DX.f; return !!(f && f.quyen && f.quyen.sua); }

function scrDxSua(name) {
  if (dxKhoiPhuc && (dxKhoiPhuc.name || '') === (name || '')) DX.f = dxKhoiPhuc;
  dxKhoiPhuc = null;
  var f = DX.f;
  if (!f) return go(scrDxDs, true);
  /* Lượt dựng màn này. Lời gọi máy chủ trả về muộn (tìm mã gần giống, gợi ý
     size) sau khi người dùng đã sang màn khác thì bỏ, không vẽ đè. */
  var luot = DX.luot = (DX.luot || 0) + 1;
  var thanNay = null;
  function conMan() { return DX.luot === luot && DX.f === f && !!thanNay && document.getElementById('vgbBody') === thanNay; }
  var dc = f.loai === 'Điều chỉnh';
  /* v880: máy đang đọc ảnh sổ thì chưa sửa được (máy chủ cũng chặn). */
  var dangDoc = f.ai_trang_thai === 'Đang đọc';
  var sua = dxSuaDuoc() && !dangDoc;
  var dl = f.du_lieu;
  /* v880 (Khải 16/12: Bếp khai, Kế toán duyệt): Bếp không chọn cấp; Kế toán xếp cấp lúc lên mã. */
  var xepCap = !dc && !!(f.quyen || {}).duyet && f.trang_thai === 'Chờ Kế toán';

  function oGram(x, s) {
    var v = (x.gram || {})[s];
    var may = !dc && (x.gram_may || []).indexOf(s) >= 0;
    return '<label style="display:block;flex:1;min-width:84px"><div class="lb" style="font-size:13px">' + (dc ? 'Số lượng' : 'Size ' + h(s)) +
      ' (' + h(x.dvt || 'Gram') + ')</div><input class="nt" type="text" data-oso="1" inputmode="decimal" data-dxg="' + h(x.id) + '|' + h(s) + '" value="' +
      (v == null ? '' : h(String(v))) + '"' + (sua ? '' : ' disabled') + ' style="height:44px;font-size:15px;width:100%">' +
      (may ? '<div data-dxmay="1" style="font-size:13px;color:#5f6b6d;margin-top:2px">máy tính theo khuôn</div>' : '') + '</label>';
  }

  /* v898: dòng chú thích máy gợi ý cấp. Chưa chắc: nền vàng, bấm một chip (kể cả chip
     đang sáng) mới Tạo mã được. Người đã chọn khác máy thì không hiện nữa. */
  function dxCapMay(x) {
    var m = x.dich_may;
    if (!m || (!x.xem_cap && m.dich !== x.dich)) return '';
    return '<div style="font-size:13px;line-height:1.45;margin-top:6px;color:' + (x.xem_cap ? '#8a5a00' : '#5f6b6d') + '">' +
      (x.xem_cap ? (m.dich ? '⚠️ Máy đoán, chưa chắc: bấm chọn lại cho đúng. ' : '⚠️ ') : '✓ Máy chọn sẵn. ') + h(m.ly_do || '') + '</div>';
  }

  /* v898: một dòng tóm tắt đầu mục Thành phần cho người duyệt. */
  function dxTomCap() {
    var may = 0, vang = 0;
    dl.dong.forEach(function (x) { if (x.dich_may) may++; if (x.xem_cap || !x.dich) vang++; });
    if (!may && !vang) return '';
    return '<div class="card" style="padding:10px 13px;margin-bottom:10px;font-size:13px;line-height:1.45;background:' + (vang ? '#fff7e6' : '#eef8f1') + '">' +
      (may ? 'Máy đã xếp cấp sẵn ' + may + ' thành phần theo công thức cũ. ' : '') +
      (vang ? '<b>Còn ' + vang + ' dòng nền vàng cần chọn cấp.</b>' : 'Xem lại rồi bấm Tạo mã và công thức.') + '</div>';
  }

  function theDong(x, i) {
    var gy = DX.goiY[x.id] || [];
    var dau = x.ma
      ? '<div class="l1">' + h(x.ten || x.ma) + '</div><div class="l2">' + h(x.ma) + ' · mã có sẵn' +
        (x.ct_cho_ma && !dc ? ', chưa có công thức: ghi công thức bên dưới' : '') + '</div>'
      : '<input class="nt" data-dxten="' + h(x.id) + '" placeholder="Tên thành phần mới" value="' + h(x.ten || '') + '"' + (sua ? '' : ' disabled') +
        ' style="height:44px;font-size:15px;width:100%"><div class="l2" style="margin-top:4px">Thành phần mới · Kế toán sẽ tạo mã</div>';
    var goiY = (!x.ma && sua && gy.length && !x.bo_goi_y)
      ? '<div style="background:#fff7e6;border-radius:8px;padding:8px 10px;margin-top:8px;font-size:13px;line-height:1.45">' +
        '<b>Đã có mã gần giống, dùng luôn cho khỏi tạo trùng?</b>' +
        gy.map(function (g) {
          return '<div class="chip" data-dxdung="' + h(x.id) + '|' + h(g.ma) + '" style="' + DX_NUT + ';display:flex;align-items:center;margin-top:6px">' +
            h(g.ten) + ' · ' + h(g.ma) + '</div>';
        }).join('') +
        '<button class="btn gh" data-dxboqua="' + h(x.id) + '" style="' + DX_NUT + ';margin-top:6px">Không phải, vẫn tạo mới</button></div>'
      : '';
    var chip = !xepCap ? '' : '<div' + (x.xem_cap ? ' data-dxxemcap="1" style="background:#fff7e6;border-radius:8px;padding:2px 8px 8px;margin:9px -8px 0"' : '') + '>' +
      '<div class="lb" style="font-size:13px;margin-top:9px">Vào đâu</div><div class="chips" style="margin-top:4px">' + DX_DICH.map(function (c) {
      return '<div class="chip' + (x.dich === c[0] ? ' on' : '') + '" data-dxdich="' + h(x.id) + '|' + c[0] + '" style="' + DX_NUT + '">' +
        '<div>' + h(c[1]) + '<div style="font-size:13px;font-weight:400;opacity:.8">' + h(c[2]) + '</div></div></div>';
    }).join('') + '</div>' + dxCapMay(x) + '</div>';
    /* 21/12: Bếp chỉ ghi một size, máy tính các size tròn còn lại lúc lưu; Kế toán thấy đủ size để chỉnh. */
    var sizes = dc ? [''] : (xepCap ? dl.sizes : dxSizeBep(x, dl.sizes));
    var conLai = dc || xepCap ? [] : dl.sizes.filter(function (s) { return sizes.indexOf(s) < 0; });
    var gram = '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px">' + sizes.map(function (s) { return oGram(x, s); }).join('') + '</div>' +
      (conLai.length ? '<div class="l2" style="margin-top:6px;line-height:1.45">Chỉ cần ghi một size. Size ' + h(conLai.join(', ')) +
        ' máy tính theo diện tích khuôn lúc lưu, Kế toán chỉnh nếu lệch.</div>' : '') +
      (xepCap && sua && dl.sizes.length > 1 ? '<button class="btn gh" data-dxgy="' + h(x.id) + '" style="' + DX_NUT + ';margin-top:8px">Gợi ý các size còn trống</button>' : '');
    var con = (!dc && (!x.ma || x.ct_cho_ma)) ? dxCon(x, sua) : '';
    if (con && x.ma && sua) con += '<button class="btn gh" data-dxboct="' + h(x.id) + '" style="' + DX_NUT + ';margin-top:8px">Mã này đã có cách làm, không ghi công thức ở đây</button>';
    if (x.cot && x.cot.length) con = '<div class="l2" style="margin-top:6px">Sổ có thêm cột ' + h(x.cot.join(', ')) + ': số từng cột ghi dưới mỗi dòng.</div>' + con;
    return '<div class="card" style="padding:12px 13px;margin-bottom:10px"><div style="display:flex;gap:8px;align-items:flex-start">' +
      '<div style="flex:1;min-width:0">' + dau + '</div>' +
      (sua ? '<button class="btn gh" data-dxbo="' + h(x.id) + '" style="width:44px;min-height:44px;flex:0 0 44px;color:#b3261e">&times;</button>' : '') +
      '</div>' + goiY + chip + gram + con + '</div>';
  }

  /* Chữ đỏ Thiếu giá dùng chung cho phiếu mới và phiếu điều chỉnh (Codex #563).
     AGENTS 2b.17 (Codex #564): khối chỉ để đọc tối đa hai dòng, đếm số, ba tên
     đầu, "và N nữa", bấm mới mở hết; đặt DƯỚI khối hành động. */
  function thieuGia() {
    var t = f.thieu_gia || [];
    if (!t.length) return '';
    var mo = DX.moThieu === (f.name || '');
    var hien = mo ? t : t.slice(0, 3);
    return '<div style="color:#b3261e;font-size:13px;margin-top:9px;line-height:1.45">⚠️ Thiếu giá ' + t.length + ' nguyên liệu: ' + h(hien.join(', ')) +
      (t.length > hien.length ? ' và ' + (t.length - hien.length) + ' nữa' : '') + '. Giá vốn dự kiến đang thiếu phần này.</div>' +
      (t.length > 3 ? '<button class="btn gh" data-dxmothieu="1" style="' + DX_NUT + ';margin-top:6px">' +
        (mo ? 'Thu gọn' : 'Xem đủ ' + t.length + ' nguyên liệu thiếu giá') + '</button>' : '');
  }

  /* v927: phiếu điều chỉnh sửa được Một mẻ ra được (Bếp cân lại phần dùng được sau
     cắt rìa, bỏ phần). Phiếu lập trước bản này chưa có ô: hiện mẻ ra đang dùng. */
  function dxMeDc() {
    var dcj = f.doi_chieu || {};
    var me = dl.me != null ? dl.me : (f.me != null ? f.me : dcj.me);
    var dvt = f.dvt_me || dcj.dvt || 'Gram';
    return '<label style="display:block;margin-top:9px"><div class="lb" style="font-size:13px">Một mẻ ra được (' + h(dvt) + ')</div>' +
      '<div class="l2" style="font-size:13px;line-height:1.45">Phần dùng được sau khi làm, đã trừ rìa cắt, phần bỏ, bay hơi. Sai thì cân lại và sửa.</div>' +
      '<input class="nt" type="text" data-oso="1" inputmode="decimal" id="dxMeDc" value="' + (me > 0 ? h(String(me)) : '') + '"' + (sua ? '' : ' disabled') +
      ' style="height:44px;font-size:15px;width:100%"></label>';
  }

  function hopGia() {
    if (dc) {
      var d = f.doi_chieu;
      if (!d) return '<div class="mut" style="font-size:13px">Bấm Lưu nháp để máy tính bảng trước và sau, kèm giá vốn.</div>';
      var cl = d.von_moi - d.von_cu;
      /* Bảng chỉ để đọc: hiện dòng đổi (tối đa 5), dòng giữ nguyên gom lại,
         bấm mới mở hết (AGENTS 2b.17, Codex #564). */
      var moBang = DX.moBang === (f.name || '');
      var doi = d.bang.filter(function (r) { return r.kieu !== 'giu'; });
      var hienBang = moBang ? d.bang : doi.slice(0, 5);
      var an = d.bang.length - hienBang.length;
      return '<table style="width:100%;border-collapse:collapse;font-size:13.5px">' +
        '<tr><th style="text-align:left;padding:5px">Dòng</th><th style="text-align:right;padding:5px">Trước</th><th style="text-align:right;padding:5px">Sau</th></tr>' +
        hienBang.map(function (r) {
          var mau = r.kieu === 'them' ? '#178a4c' : r.kieu === 'bot' ? '#b3261e' : r.kieu === 'doi' ? '#b45309' : '#475467';
          return '<tr style="color:' + mau + '"><td style="padding:5px;border-top:1px solid #eef0f3">' + h(r.ten || r.ma) +
            (r.kieu === 'them' ? ' (thêm)' : r.kieu === 'bot' ? ' (bỏ)' : r.kieu === 'doi' ? ' (đổi)' : '') + '</td>' +
            '<td style="text-align:right;padding:5px;border-top:1px solid #eef0f3">' + (r.cu == null ? '' : num(r.cu)) + '</td>' +
            '<td style="text-align:right;padding:5px;border-top:1px solid #eef0f3">' + (r.moi == null ? '' : num(r.moi)) + '</td></tr>';
        }).join('') + '</table>' +
        (an > 0 || moBang ? '<button class="btn gh" data-dxmobang="1" style="' + DX_NUT + ';margin-top:6px">' +
          (moBang ? 'Chỉ xem dòng đổi' : 'Xem cả ' + d.bang.length + ' dòng (' + an + ' dòng đang ẩn)') + '</button>' : '') +
        (d.me_moi != null && Math.abs(d.me_moi - d.me) > 1e-9 ? '<div style="font-size:14px;margin-top:8px;color:#b45309">Một mẻ ra được: ' +
          num(d.me) + ' → <b>' + num(d.me_moi) + '</b> ' + h(d.dvt || '') +
          '</div>' + (d.me > 0 && d.me_moi > 0 ? '<div style="font-size:14px;margin-top:4px;color:#b45309">Giá vốn mỗi ' + h(d.dvt || 'đơn vị') + ': ' +
          money(d.von_cu / d.me) + ' đ → <b>' + money(d.von_moi / d.me_moi) + ' đ</b></div>' : '') : '') +
        '<div style="font-size:14px;margin-top:8px">Giá vốn: <b>' + money(d.von_cu) + ' đ</b> → <b>' + money(d.von_moi) + ' đ</b> (' +
        (cl >= 0 ? '+' : '') + money(cl) + ' đ)</div>';
    }
    var g = f.gia || {};
    if (!dl.sizes.length) return '';
    return dl.sizes.map(function (s) {
      var x = g[s] || {};
      return '<div style="display:flex;justify-content:space-between;font-size:14px;padding:5px 0;border-top:1px solid #eef0f3">' +
        '<span>Size ' + h(s) + '</span><span><b>' + money(x.von || 0) + ' đ</b>' +
        (x.ban ? ' · bán ' + money(x.ban) + ' đ · <b>' + x.ty_le + '%</b>' : '') + '</span></div>';
    }).join('') +
      '<div class="mut" style="font-size:13px;margin-top:6px">Giá vốn dự kiến, tính lại mỗi lần Lưu nháp. % giá bán hiện khi Kế toán đã chọn mã thành phẩm.</div>';
  }

  /* 21/12: dòng mã cấp 1, cấp 2 của một size trong phần Kế toán lên mã. Máy chủ báo
     trước mã sẽ dùng (ma_cap: chọn tay, tìm theo tên), Kế toán chọn được mã có sẵn. */
  function dxDongCap(s) {
    var xem = (f.ma_cap || {})[s] || {};
    return [['cap1', 'Ruột (cấp 1)'], ['cap2', 'Khuôn (cấp 2)']].filter(function (c) {
      return dl.dong.some(function (x) { return x.dich === c[0]; });
    }).map(function (c) {
      var chon = ((f.ma_cap_chon || {})[s] || {})[c[0]], v = xem[c[0]] || {}, may = v.may || [], ta, mau = '#5f6b6d';
      var so = v.so_may || may.length;
      if (chon) ta = '<b>' + h(chon.ten || chon.ma) + '</b> · ' + h(chon.ma) + ' · Kế toán chọn';
      else if (so === 1) ta = '<b>' + h(may[0].ten) + '</b> · ' + h(may[0].ma) + ' · máy dùng mã có sẵn cùng tên';
      /* Codex #900 (2b.17): đếm số, tối đa 2 mã đầu, "và N nữa"; danh sách đủ ở nút Chọn mã có sẵn. */
      else if (so > 1) { ta = 'Có ' + so + ' mã cùng tên (' + h(may.slice(0, 2).map(function (m) { return m.ma; }).join(', ')) + (so > 2 ? ' và ' + (so - 2) + ' mã nữa' : '') + '): chọn một'; mau = '#b3261e'; }
      else ta = 'Máy sẽ tạo mã mới';
      var luuY = (chon ? (chon.ma === v.chon && v.co_ct) : (!chon && so === 1 && v.co_ct)) ? '<div style="color:#92400e">Mã này đã có công thức: Ghi sổ tất cả sẽ thay bản cũ.</div>' : '';
      return '<div style="display:flex;gap:8px;align-items:center;margin:0 0 8px 10px"><div style="flex:1;min-width:0;font-size:13.5px;line-height:1.45;color:' + mau + '">' +
        h(c[1]) + ': ' + ta + luuY + '</div>' +
        (chon ? '<button class="btn gh" data-dxcapbo="' + h(s) + '|' + c[0] + '" style="' + DX_NUT + ';width:auto;padding:0 10px">Bỏ chọn</button>' : '') +
        '<button class="btn gh" data-dxcap="' + h(s) + '|' + c[0] + '" style="' + DX_NUT + ';width:auto;padding:0 10px">' + (chon || so === 1 ? 'Đổi mã' : 'Chọn mã có sẵn') + '</button></div>';
    }).join('');
  }

  function phanKhai() {
    if (!f.name || !(f.quyen || {}).duyet) return '';
    if (f.trang_thai === 'Chờ Kế toán' && !dc) {
      return '<div class="sec">Kế toán lên mã</div><div class="card" style="padding:12px 13px">' +
        dl.sizes.map(function (s) {
          var m = (f.ma_tp || {})[s];
          return '<div style="display:flex;gap:8px;align-items:center;margin-bottom:8px"><div style="flex:1;font-size:14px">Size ' + h(s) + ': ' +
            (m ? '<b>' + h(m.ten || m.ma) + '</b> · ' + h(m.ma) : '<span style="color:#b3261e">chưa chọn mã thành phẩm</span>') + '</div>' +
            '<button class="btn gh" data-dxtp="' + h(s) + '" style="' + DX_NUT + ';width:auto;padding:0 12px">Chọn mã</button></div>' + dxDongCap(s);
        }).join('') +
        '<div class="mut" style="font-size:13px;line-height:1.45">Mã thành phẩm là mã bán ra của từng size. Mã cấp 1, cấp 2: máy dùng mã đã chọn hoặc mã có sẵn cùng tên, không có thì tạo mới. Rồi máy tạo công thức nháp; chưa ghi sổ.</div>' +
        '<div class="row2" style="margin-top:9px"><button class="btn gh" id="dxTra" style="' + DX_NUT + '">Hỏi lại bếp</button>' +
        '<button class="btn gr" id="dxTao" style="' + DX_NUT + '">Tạo mã và công thức</button></div></div>';
    }
    if (f.trang_thai === 'Chờ Kế toán' && dc) {
      return '<div class="row2" style="margin-top:9px"><button class="btn gh" id="dxTra" style="' + DX_NUT + '">Hỏi lại bếp</button>' +
        '<button class="btn gr" id="dxDuyet" style="' + DX_NUT + '">Duyệt và ghi sổ</button></div>';
    }
    if (f.trang_thai === 'Đã tạo nháp') {
      return '<button class="btn gr" id="dxGhiSo" style="' + DX_NUT + ';margin-top:9px">✅ Ghi sổ tất cả</button>';
    }
    return '';
  }

  function ketQua() {
    var kq = f.ket_qua || {};
    if (!(kq.bom || []).length) return '';
    return '<div class="sec">Đã tạo</div><div class="lst">' + kq.bom.map(function (b) {
      return '<div class="li" data-dxbom="' + h(b.bom) + '" style="min-height:44px;cursor:pointer"><div class="lt"><div class="l1">' + h(b.ma) + '</div>' +
        '<div class="l2">' + h(b.bom) + ((kq.dung_lai || []).indexOf(b.ma) >= 0 ? ' · dùng mã có sẵn' : '') + '</div></div></div>';
    }).join('') + '</div>';
  }

  function draw() {
    var tt = '<div class="st ' + (DX_MAU_TT[f.trang_thai] || 'n') + '" style="display:inline-block">' + h(f.trang_thai) + '</div>';
    var body = '<div class="card" style="padding:12px 13px">' +
      (dc ? '<div style="font-size:16px;font-weight:700">' + h(f.ten_banh) + '</div><div class="l2">Đề xuất sửa công thức ' + h(f.bom_goc) + '</div>'
        : '<div class="lb" style="font-size:13px">Tên bánh</div><input class="nt" id="dxTen" value="' + h(f.ten_banh || '') + '" placeholder="Ví dụ: Bánh Pinkpom bưởi"' +
          (sua ? '' : ' disabled') + ' style="height:44px;font-size:15px;width:100%">') +
      '<div style="margin-top:8px">' + tt + (f.ten_nguoi_de_xuat ? ' <span class="l2">· ' + h(f.ten_nguoi_de_xuat) + '</span>' : '') + '</div>' +
      (f.ghi_chu_khai && f.trang_thai === 'Trả lại bếp' ? '<div style="background:#fff7e6;border-radius:8px;padding:8px 10px;margin-top:8px;font-size:14px;line-height:1.45"><b>Kế toán hỏi lại:</b> ' + h(f.ghi_chu_khai) + '</div>' : '') +
      (dc ? dxMeDc() : '') +
      (dc ? '<div class="lb" style="font-size:13px;margin-top:9px">Lý do sửa</div><textarea class="nt" id="dxLyDo" rows="2"' + (sua ? '' : ' disabled') +
        ' style="width:100%;min-height:64px;font-size:14.5px">' + h(f.ly_do || '') + '</textarea>' : '') + '</div>';
    body += dxKhoiSo(f, dl, sua);
    if (dangDoc) {
      var bf = frame('Đề xuất công thức', body);
      thanNay = bf;
      bf.onclick = dxBam;
      dxHoiLai();
      return;
    }
    /* Khải đến để bấm: khối hành động nằm ngay dưới đầu phiếu, trong màn đầu ở
       390x844 (AGENTS 2b.17, Codex #564). */
    var khai = phanKhai();
    body += khai;
    if (!dc) {
      body += '<div class="sec">' + (xepCap ? 'Size' : 'Size, không bắt buộc') + '</div><div class="chips">' + DX_SIZE.concat(dl.sizes.filter(function (s) { return DX_SIZE.indexOf(s) < 0; })).map(function (s) {
        return '<div class="chip' + (dl.sizes.indexOf(s) >= 0 ? ' on' : '') + '" data-dxsize="' + h(s) + '" style="' + DX_NUT + '">' + h(/^\d/.test(s) ? s + 'cm' : s) + '</div>';
      }).join('') + (sua ? '<div class="chip" id="dxSizeKhac" style="' + DX_NUT + '">+ Size khác</div>' : '') + '</div>';
    }
    body += '<div class="sec">Thành phần</div>' + (xepCap ? dxTomCap() : '') + (dl.dong.length ? dl.dong.map(theDong).join('')
      : (!dc && !f.name && sua ? dxNutChupPhieu()
        : '<div class="emp" style="padding:20px"><div class="e2">Chưa có thành phần nào</div></div>')) +
      (sua ? '<div class="row2"><button class="btn gh" id="dxThemCo" style="' + DX_NUT + '">+ Mã có sẵn</button>' +
        (dc ? '' : '<button class="btn gh" id="dxThemMoi" style="' + DX_NUT + '">+ Thành phần mới</button>') + '</div>' +
        /* v859: người làm công thức tính thử trên bảng tính rồi nhập cả tệp, khỏi gõ từng dòng. */
        (dc ? '' : '<div class="row2" style="margin-top:8px"><button class="btn gh" id="dxExcel" style="' + DX_NUT + '">⬆️ Nhập từ Excel</button>' +
          '<button class="btn gh" id="dxMau" style="' + DX_NUT + '">⬇️ Tải tệp mẫu</button></div>') : '');
    body += '<div class="sec">Giá vốn dự kiến</div><div class="card" style="padding:12px 13px">' + (f.chi_doc ? 'Đang ẩn giá vốn. Chỉ người lập công thức xem được.' : hopGia()) + '</div>' + (f.chi_doc ? '' : thieuGia()) + ketQua();
    var demSo = dxDem(dl);
    /* v880: còn dòng vàng thì nút Gửi mờ đi; bấm thì đưa tới dòng vàng đầu tiên (máy chủ cũng chặn). */
    var nut = sua ? '<div class="row2"><button class="btn gh" id="dxLuu" style="' + DX_NUT + '">💾 Lưu nháp</button>' +
      '<button class="btn gr" id="dxGui" style="' + DX_NUT + (demSo.cho ? ';opacity:.45' : '') + '">📤 Gửi Kế toán</button></div>' +
      (f.name ? '<button class="btn gh" id="dxHuy" style="' + DX_NUT + ';margin-top:8px;color:#b3261e">Huỷ phiếu</button>' : '') : '';
    if (sua && demSo.cho) body += '<div style="color:#92400e;font-size:13.5px;margin-top:9px">⚠️ Còn ' + demSo.cho + ' dòng cần bạn chọn đúng nguyên liệu (nền vàng) mới gửi được.</div>';
    var b = frame(dc ? 'Đề xuất điều chỉnh' : 'Đề xuất công thức', body, nut ? { footer: nut } : {});
    thanNay = b;
    b.oninput = dxGo;
    b.onclick = dxBam;
    dxNoi();
  }

  /* Máy đang đọc ảnh sổ: hỏi lại mỗi 3 giây tới khi xong. Đã sang màn khác thì thôi. */
  function dxHoiLai() {
    setTimeout(async function () {
      if (!conMan()) return;
      var r;
      try { r = await api('vagabond.de_xuat_cong_thuc.chi_tiet', { name: f.name }); }
      catch (e) { if (conMan()) dxHoiLai(); return; }
      if (!conMan()) return;
      if (r.ai_trang_thai === 'Đang đọc') return dxHoiLai();
      dxNap(r);
      veLai();
    }, 3000);
  }

  function timDong(id) { return dl.dong.filter(function (x) { return x.id === id; })[0]; }

  /* v927 Codex #899: câu nhắc mẻ ra tính lại mỗi khi sửa ô mẻ ra HOẶC số lượng một dòng con. */
  function dxMeCanhLai(id) {
    var z = timDong(id), mc = document.querySelector('[data-dxmecanh="' + id + '"]');
    if (z && mc) mc.innerHTML = dxMeCanh(z.con);
  }

  var tmr = {};
  function dxGo(e) {
    var t = e.target;
    if (t.id === 'dxTen') { f.ten_banh = t.value; return; }
    if (t.id === 'dxLyDo') { f.ly_do = t.value; return; }
    var g = t.getAttribute('data-dxg');
    if (g) {
      var p = g.split('|'), x = timDong(p[0]);
      if (x) {
        x.gram = x.gram || {}; x.gram[p[1]] = t.value === '' ? null : dxSo(t.value);
        /* 21/12: người gõ vào ô máy tính thì ô đó thôi là của máy. */
        if (x.gram_may) { x.gram_may = x.gram_may.filter(function (s) { return s !== p[1]; }); if (!x.gram_may.length) delete x.gram_may; }
      }
      return;
    }
    var tn = t.getAttribute('data-dxten');
    if (tn) {
      var y = timDong(tn); if (!y) return;
      y.ten = t.value; y.bo_goi_y = 0;
      clearTimeout(tmr[tn]);
      tmr[tn] = setTimeout(async function () {
        if ((y.ten || '').trim().length < 3) { DX.goiY[tn] = []; return; }
        try { DX.goiY[tn] = await api('vagabond.de_xuat_cong_thuc.goi_y_ma', { ten: y.ten, bao_bi: 1 }); } catch (er) { DX.goiY[tn] = []; }
        if (!(DX.goiY[tn] || []).length || !conMan()) return;
        draw();
      }, 700);
      return;
    }
    var cm = t.getAttribute('data-dxme');
    if (cm) {
      var z = timDong(cm);
      if (z) {
        z.con = z.con || { me: 0, dong: [] }; z.con.me = dxSo(t.value); delete z.con.me_tu;
        dxMeCanhLai(cm);
      }
      return;
    }
    if (t.id === 'dxMeDc') { dl.me = dxSo(t.value); return; }
    var cs = t.getAttribute('data-dxcsl');
    if (cs) { var q = cs.split('|'), w = timDong(q[0]); var yy = w && w.con && w.con.dong[+q[1]];
      /* v880: Bếp nhập lại số thì bỏ dấu "cần nhập lại số" (Codex #839). */
      if (yy) { yy.sl = dxSo(t.value); if (yy.xem_so && yy.sl > 0) delete yy.xem_so; dxMeCanhLai(q[0]); } }
  }

  function dxBam(e) {
    var t;
    if (e.target.closest('#dxChupPhieu') && sua) return dxChupSo({ ten_banh: f.ten_banh || '', sizes: dl.sizes.slice() });
    if ((t = e.target.closest('[data-dxsize]')) && sua) {
      var s = t.getAttribute('data-dxsize'), k = dl.sizes.indexOf(s);
      if (k >= 0) dl.sizes.splice(k, 1); else dl.sizes.push(s);
      return draw();
    }
    if ((t = e.target.closest('[data-dxdich]')) && sua) {
      var p = t.getAttribute('data-dxdich').split('|'), x = timDong(p[0]); if (x) { x.dich = p[1]; delete x.xem_cap; }
      return draw();
    }
    if ((t = e.target.closest('[data-dxbo]'))) {
      var id = t.getAttribute('data-dxbo');
      dl.dong = dl.dong.filter(function (y) { return y.id !== id; });
      return draw();
    }
    if ((t = e.target.closest('[data-dxgy]'))) return dxGoiYSize(timDong(t.getAttribute('data-dxgy')));
    if ((t = e.target.closest('[data-dxboqua]'))) { var bq = timDong(t.getAttribute('data-dxboqua')); if (bq) bq.bo_goi_y = 1; return draw(); }
    if ((t = e.target.closest('[data-dxdung]'))) {
      var q = t.getAttribute('data-dxdung').split('|'), d = timDong(q[0]), gy = (DX.goiY[q[0]] || []).filter(function (g) { return g.ma === q[1]; })[0];
      if (d && gy) {
        d.ma = gy.ma; d.ten = gy.ten; d.dvt = gy.dvt === 'Gram' ? 'Gram' : (gy.dvt || 'Gram');
        /* 21/12: mã bán thành phẩm chưa có công thức (Kế toán tạo mã trước): giữ công thức con
           Bếp đang ghi, lúc Tạo mã máy gắn công thức vào đúng mã này, không tạo mã mới. */
        if (gy.chua_ct) { d.ct_cho_ma = 1; d.con = d.con || { me: 0, dong: [] }; }
        else { delete d.con; delete d.ct_cho_ma; }
      }
      return draw();
    }
    if ((t = e.target.closest('[data-dxboct]')) && sua) {
      var bc = timDong(t.getAttribute('data-dxboct'));
      if (bc) { delete bc.ct_cho_ma; delete bc.con; }
      return draw();
    }
    if ((t = e.target.closest('[data-dxcap]'))) {
      var kc = t.getAttribute('data-dxcap').split('|');
      return mfgPickItem('Mã ' + (kc[1] === 'cap1' ? 'cấp 1' : 'cấp 2') + ' size ' + kc[0], leavesUnder(DX_NHOM_CAP), function (code) {
        f.ma_cap_chon = f.ma_cap_chon || {}; f.ma_cap_chon[kc[0]] = f.ma_cap_chon[kc[0]] || {};
        f.ma_cap_chon[kc[0]][kc[1]] = { ma: code, ten: code };
        api('frappe.client.get_value', { doctype: 'Item', filters: { name: code }, fieldname: 'item_name' })
          .then(function (r) { if (r && r.item_name && conMan()) { f.ma_cap_chon[kc[0]][kc[1]].ten = r.item_name; draw(); } }, function () { if (conMan()) draw(); });
      });
    }
    if ((t = e.target.closest('[data-dxcapbo]'))) {
      var kb = t.getAttribute('data-dxcapbo').split('|');
      if (f.ma_cap_chon && f.ma_cap_chon[kb[0]]) delete f.ma_cap_chon[kb[0]][kb[1]];
      return draw();
    }
    if ((t = e.target.closest('[data-dxcbo]'))) {
      var c = t.getAttribute('data-dxcbo').split('|'), w = timDong(c[0]); if (w && w.con) w.con.dong.splice(+c[1], 1);
      return draw();
    }
    if ((t = e.target.closest('[data-dxcchon]')) && sua) {
      var k = t.getAttribute('data-dxcchon').split('|'), xk = timDong(k[0]), yk = xk && xk.con && xk.con.dong[+k[1]];
      var ck = yk && (yk.chon || []).filter(function (g) { return g.ma === k[2]; })[0];
      if (yk && ck) dxDatMa(yk, ck.ma, ck.ten, ck.dvt);
      return draw();
    }
    if ((t = e.target.closest('[data-dxcnoi]')) && sua) {
      /* v880 Codex #839 vòng 3: dòng sổ trùng tên nhiều thành phần trong phiếu thì Bếp chọn đúng thành phần. */
      var kn = t.getAttribute('data-dxcnoi').split('|'), xn = timDong(kn[0]), yn = xn && xn.con && xn.con.dong[+kn[1]], zn = timDong(kn[2]);
      if (yn && zn && (yn.chon_trong || []).some(function (g) { return g.id === zn.id; })) dxNoiTrong(yn, zn);
      return draw();
    }
    if ((t = e.target.closest('[data-dxctim]')) && sua) {
      var q2 = t.getAttribute('data-dxctim').split('|'), xq = timDong(q2[0]), yq = xq && xq.con && xq.con.dong[+q2[1]];
      if (!yq) return;
      return mfgPickItem('Sổ ghi "' + (yq.viet || yq.ten || '') + '"', dxNhomChon(false), async function (code) {
        try { var it = await api('frappe.client.get', { doctype: 'Item', name: code }); dxDatMa(yq, code, it.item_name || code, it.stock_uom); }
        catch (er) { return toast(errMsg(er), 5000); }
        if (conMan()) draw();
      });
    }
    if ((t = e.target.closest('#dxDocLai'))) return dxGoi('doc_lai', { name: f.name }, 'Máy đang đọc lại ảnh sổ.', false, 'vagabond.doc_so_cong_thuc.');
    if ((t = e.target.closest('[data-dxanh]'))) return window.open(t.getAttribute('data-dxanh'), '_blank');
    if ((t = e.target.closest('[data-dxcco]'))) return dxThemCon(timDong(t.getAttribute('data-dxcco')), 'co');
    if ((t = e.target.closest('[data-dxcmoi]'))) return dxThemCon(timDong(t.getAttribute('data-dxcmoi')), 'moi');
    if ((t = e.target.closest('[data-dxtp]'))) {
      var sz = t.getAttribute('data-dxtp');
      return mfgPickItem('Mã thành phẩm size ' + sz, leavesUnder(['Bán ra']), function (code) {
        f.ma_tp = f.ma_tp || {}; f.ma_tp[sz] = { ma: code, ten: code };
        api('frappe.client.get_value', { doctype: 'Item', filters: { name: code }, fieldname: 'item_name' })
          .then(function (r) { if (r && r.item_name) f.ma_tp[sz].ten = r.item_name; draw(); }, function () { draw(); });
      });
    }
    if ((t = e.target.closest('[data-dxmothieu]'))) { DX.moThieu = DX.moThieu === (f.name || '') ? null : (f.name || ''); return draw(); }
    if ((t = e.target.closest('[data-dxmobang]'))) { DX.moBang = DX.moBang === (f.name || '') ? null : (f.name || ''); return draw(); }
    if ((t = e.target.closest('[data-dxbom]'))) { var bn = t.getAttribute('data-dxbom'); return go(function () { return scrCongThucXem(bn); }); }
  }

  function dxThemCon(x, kieu) {
    if (!x) return;
    x.con = x.con || { me: 0, dong: [] };
    if (kieu === 'co') {
      return mfgPickItem('Nguyên liệu của ' + (x.ten || 'thành phần'), dxNhomChon(false), async function (code) {
        try { var it = await api('frappe.client.get', { doctype: 'Item', name: code }); x.con.dong.push({ ma: code, ten: it.item_name || code, sl: 0, dvt: it.stock_uom }); }
        catch (er) { return toast(errMsg(er), 5000); }
        draw();
      });
    }
    var moi = dl.dong.filter(function (y) { return !y.ma && y.id !== x.id; });
    if (!moi.length) return toast('Chưa có thành phần mới nào khác trong phiếu.', 4000);
    sheet('Thành phần mới trong phiếu', moi.map(function (y) { return { label: y.ten || '(chưa đặt tên)', value: y.id }; }), null, function (it) {
      var y = timDong(it.value); x.con.dong.push({ dong_id: y.id, ten: y.ten, sl: 0, dvt: 'Gram' }); draw();
    });
  }

  function dxNoi() {
    var tc = document.getElementById('dxThemCo');
    if (tc) tc.onclick = function () {
      mfgPickItem('Thành phần có sẵn', dxNhomChon(true), async function (code) {
        if (dl.dong.some(function (y) { return y.ma === code; })) return toast('Thành phần này đã có trong phiếu');
        try {
          var it = await api('vagabond.de_xuat_cong_thuc.gia_ma', { ma: code });
          var dm = { id: dxId(), ma: code, ten: it.ten || code, dvt: it.dvt_kho, dich: '', gram: {} };
          /* 21/12: bán thành phẩm chưa có công thức: mở sẵn phần công thức con để Bếp ghi. */
          if (!dc && it.chua_ct) { dm.ct_cho_ma = 1; dm.con = { me: 0, dong: [] }; toast('Mã này chưa có công thức: ghi nguyên liệu làm ra nó ngay dưới dòng.', 5000); }
          dl.dong.push(dm);
        }
        catch (er) { return toast(errMsg(er), 5000); }
        if (!conMan()) return;
        draw();
      });
    };
    var tm = document.getElementById('dxThemMoi');
    if (tm) tm.onclick = function () { dl.dong.push({ id: dxId(), ten: '', dvt: 'Gram', dich: '', gram: {}, con: { me: 0, dong: [] } }); draw(); };
    var sk = document.getElementById('dxSizeKhac');
    if (sk) sk.onclick = async function () {
      var v = await promptSheet('Thêm size', 'Ví dụ: 14 hoặc Khuôn vuông 20');
      v = (v || '').trim().replace(/cm$/i, '').trim();
      if (v && dl.sizes.indexOf(v) < 0) { dl.sizes.push(v); draw(); }
    };
    var mau = document.getElementById('dxMau');
    if (mau) mau.onclick = async function () {
      busy(1);
      try { var r = await api('vagabond.de_xuat_cong_thuc_excel.mau_excel', {}); bcTaiVe(r.ten_file, r.b64, r.kieu); }
      catch (er) { toast(errMsg(er), 6000); }
      finally { busy(0); }
    };
    var ex = document.getElementById('dxExcel');
    if (ex) ex.onclick = function () {
      dxChonTep(async function (b64) {
        var r;
        busy(1);
        try { r = await api('vagabond.de_xuat_cong_thuc_excel.doc_excel', { b64: b64 }); }
        catch (er) { busy(0); return baoTin(errMsg(er), 'Chưa đọc được tệp'); }
        busy(0);
        if (!conMan()) return;
        if (r.so_loi) return baoTin(r.so_loi + ' chỗ cần sửa trong tệp:\n' + (r.loi || []).slice(0, 10).join('\n') + '\n\nPhiếu chưa đổi gì. Sửa tệp rồi nhập lại.', 'Tệp còn lỗi');
        var tom = dxTomTatExcel(r);
        if (dl.dong.length && !await confirmSheet('Thay thành phần đang có?', 'Phiếu đang có ' + dl.dong.length + ' thành phần. Nhập tệp sẽ thay hết bằng ' + tom + '.', 'Thay bằng tệp')) return;
        if (!conMan()) return;
        dl.sizes = r.du_lieu.sizes; dl.dong = r.du_lieu.dong;
        draw();
        toast('Đã nạp ' + tom + '. Xem lại rồi bấm Lưu nháp.', 6000);
      });
    };
    var lu = document.getElementById('dxLuu');
    if (lu) lu.onclick = function () { dxLuu(false); };
    var gu = document.getElementById('dxGui');
    if (gu) gu.onclick = function () {
      var con = dxDem(DX.f.du_lieu || {}).cho;
      if (con) {
        var v = document.querySelector('[data-dxcchon],[data-dxctim]');
        if (v && v.scrollIntoView) v.scrollIntoView({ block: 'center', behavior: 'smooth' });
        toast('Còn ' + con + ' dòng nền vàng: chọn đúng nguyên liệu rồi mới gửi được.', 5000);
        return;
      }
      dxLuu(true);
    };
    var hu = document.getElementById('dxHuy');
    if (hu) hu.onclick = async function () {
      if (!await confirmSheet('Huỷ phiếu?', 'Phiếu ' + f.name + ' sẽ chuyển sang Đã huỷ, không gửi Kế toán nữa.', 'Huỷ phiếu')) return;
      dxGoi('huy', { name: f.name }, 'Đã huỷ phiếu.');
    };
    var tr = document.getElementById('dxTra');
    if (tr) tr.onclick = async function () {
      var v = await promptSheet('Hỏi lại bếp', 'Cần bếp sửa hay trả lời gì');
      if (v && v.trim()) dxGoi('tra_lai', { name: f.name, ghi_chu: v.trim() }, 'Đã trả phiếu về bếp kèm câu hỏi.', true);
    };
    var ta = document.getElementById('dxTao');
    if (ta) ta.onclick = async function () {
      var vang = dl.dong.filter(function (x) { return x.xem_cap || !x.dich; }).length;
      if (vang) {
        var v = document.querySelector('[data-dxxemcap]');
        if (v && v.scrollIntoView) v.scrollIntoView({ block: 'center', behavior: 'smooth' });
        toast('Còn ' + vang + ' thành phần chưa chắc cấp: bấm chọn ở ô Vào đâu rồi mới tạo được.', 5000);
        return;
      }
      if (!await confirmSheet('Tạo mã và công thức?', 'Máy tạo mã thành phần mới, mã cấp 1, cấp 2 từng size và công thức nháp. Chưa ghi sổ: xem lại rồi bấm Ghi sổ tất cả.', 'Tạo')) return;
      var m = {}; Object.keys(f.ma_tp || {}).forEach(function (s) { m[s] = f.ma_tp[s].ma; });
      dxGoi('tao_nhap', { name: f.name, ma_thanh_pham: JSON.stringify(m), ma_cap: dxMaCapGui() }, 'Đã tạo mã và công thức nháp.', true);
    };
    var gs = document.getElementById('dxGhiSo');
    if (gs) gs.onclick = async function () {
      if (!await confirmSheet('Ghi sổ tất cả?', 'Các công thức nháp của phiếu thành bản đang dùng, ghi từ thành phần lên thành phẩm.', 'Ghi sổ')) return;
      dxGoi('ghi_so_tat_ca', { name: f.name }, 'Đã ghi sổ các công thức của phiếu.');
    };
    var du = document.getElementById('dxDuyet');
    if (du) du.onclick = async function () {
      if (!await confirmSheet('Duyệt và ghi sổ?', 'Máy ra phiên bản mới của ' + f.ten_banh + ' theo phiếu, bản cũ lui về làm bản lưu.', 'Duyệt')) return;
      dxGoi('duyet_dieu_chinh', { name: f.name }, 'Đã ghi sổ phiên bản mới.', true);
    };
  }

  function dxMaCapGui() {
    var m = {};
    Object.keys(f.ma_cap_chon || {}).forEach(function (s) {
      Object.keys(f.ma_cap_chon[s] || {}).forEach(function (c) { var v = f.ma_cap_chon[s][c]; if (v && v.ma) { m[s] = m[s] || {}; m[s][c] = v.ma; } });
    });
    return JSON.stringify(m);
  }
  function thamLuu() {
    var m = {}; Object.keys(f.ma_tp || {}).forEach(function (s) { m[s] = f.ma_tp[s].ma; });
    var r = { name: f.name || null, ten_banh: f.ten_banh || '', du_lieu: JSON.stringify(dl),
      loai: f.loai, bom_goc: f.bom_goc || null, ly_do: f.ly_do || '', ma_thanh_pham: JSON.stringify(m) };
    /* 21/12: chỉ người duyệt gửi mã cấp chọn tay (máy chủ cũng chỉ nhận của người duyệt). */
    if (xepCap) r.ma_cap = dxMaCapGui();
    return r;
  }
  function veLai() { DX.ds = null; go(function () { return scrDxSua(DX.f.name); }, true); }

  /* luuTruoc: Khải sửa số trên phiếu Chờ Kế toán rồi bấm Tạo, Duyệt, Hỏi lại thì
     lưu phần sửa TRƯỚC, máy chủ mới làm theo đúng số đang hiện (Codex #563). */
  async function dxGoi(ham, args, xong, luuTruoc, goc) {
    busy(1);
    try {
      if (luuTruoc && dxSuaDuoc()) {
        var s0 = await api('vagabond.de_xuat_cong_thuc.luu', thamLuu());
        dxNap(s0);
        args.name = s0.name;
      }
      var r = await api((goc || 'vagabond.de_xuat_cong_thuc.') + ham, args);
      busy(0); dxNap(r); toast(xong, 5000);
    } catch (er) {
      busy(0); toast(errMsg(er), 8000);
      /* Đã lưu được phần sửa mà bước sau hỏng: vẽ lại theo bản đã lưu. */
      if (DX.f !== f) veLai();
      return;
    }
    veLai();
  }

  async function dxLuu(guiLuon) {
    busy(1);
    var r;
    try { r = await api('vagabond.de_xuat_cong_thuc.luu', thamLuu()); }
    catch (er) { busy(0); return toast(errMsg(er), 9000); }
    /* Nhận mã phiếu NGAY sau khi lưu: Gửi Kế toán hỏng (thiếu thông tin, rớt
       mạng) thì bấm lại vẫn là phiếu này, không đẻ thêm phiếu (Codex #563). */
    dxNap(r);
    if (guiLuon) {
      try { r = await api('vagabond.de_xuat_cong_thuc.gui', { name: r.name }); dxNap(r); }
      catch (er) { busy(0); toast(errMsg(er), 9000); return veLai(); }
    }
    busy(0);
    toast(guiLuon ? 'Đã gửi Kế toán.' : 'Đã lưu nháp ' + r.name + '.', 5000);
    veLai();
  }

  /* Gợi ý size: máy chủ tính (de_xuat_cong_thuc.goi_y_cac_size), một nguồn. */
  async function dxGoiYSize(x) {
    if (!x) return;
    var r;
    try { r = await api('vagabond.de_xuat_cong_thuc.goi_y_size_dong', { dong: JSON.stringify({ dich: x.dich, gram: x.gram || {} }), sizes: JSON.stringify(dl.sizes) }); }
    catch (er) { return toast(errMsg(er), 5000); }
    if (!conMan()) return;
    if (!r || !r.goc) return toast('Nhập gram cho một size tròn (ví dụ 16) trước.', 4000);
    x.gram = r.gram;
    toast('Đã gợi ý theo diện tích khuôn từ size ' + r.goc + '. Sửa lại ô nào lệch.', 5000);
    draw();
  }

  draw();
}

/* THUẦN: lời tóm tắt tệp Excel vừa đọc. */
function dxTomTatExcel(r) {
  var d = (r && r.du_lieu) || { sizes: [], dong: [] };
  return d.dong.length + ' thành phần (' + (r.so_co_san || 0) + ' mã có sẵn, ' + (r.so_moi || 0) + ' thành phần mới), ' + d.sizes.length + ' size';
}

/* Mở hộp chọn tệp .xlsx, đọc thành base64 rồi gọi xong(b64). */
function dxChonTep(xong) {
  var inp = document.createElement('input');
  inp.type = 'file';
  inp.accept = '.xlsx';
  inp.onchange = function () {
    var f = inp.files && inp.files[0];
    if (!f) return;
    var fr = new FileReader();
    fr.onload = function () { xong(String(fr.result).split(',')[1] || ''); };
    fr.readAsDataURL(f);
  };
  inp.click();
}

/* v927: câu dưới ô Một mẻ ra được. Trống: nhắc bắt buộc. Bằng đúng tổng các dòng gram:
   món không hao gram nào, nhắc cân lại (một nguồn với me_bang_tong ở máy chủ). */
function dxMeCanh(c) {
  c = c || {};
  var dong = (c.dong || []).filter(function (y) { return y && typeof y === 'object'; });
  var me = c.me_tu ? 0 : (+c.me || 0);
  if (!(me > 0)) return '<span style="color:#b3261e">Chưa ghi: phải cân và ghi số này mới gửi được.</span>';
  var gram = dong.length && dong.every(function (y) { return (y.dvt || 'Gram') === 'Gram'; });
  if (!gram) return '';
  var tong = dong.reduce(function (t, y) { return t + (+y.sl || 0); }, 0);
  if (Math.abs(me - tong) < 0.5) {
    return '<span style="color:#92400e">⚠️ Bằng đúng tổng nguyên liệu (' + num(Math.round(tong * 1000) / 1000) + ' g), tức không hao gram nào. ' +
      'Có cắt rìa, bỏ phần, bay hơi thì cân lại phần dùng được.</span>';
  }
  return '';
}

function dxCon(x, sua) {
  var c = x.con || { me: 0, dong: [] };
  return '<div style="background:#f6f8fa;border-radius:8px;padding:9px 10px;margin-top:9px">' +
    '<div style="font-size:13.5px;font-weight:700">Công thức con của ' + (x.ma ? 'mã này' : 'thành phần mới') + '</div>' +
    '<label style="display:block;margin-top:6px"><div class="lb" style="font-size:13px">Một mẻ ra được (gram), bắt buộc</div>' +
    '<div class="l2" style="font-size:13px;line-height:1.45">Cân phần dùng được sau khi làm: đã trừ rìa cắt, phần bỏ, phần bay hơi khi nướng nấu.</div>' +
    /* v927 (anh Việt 21/12): mẻ máy cộng ở bản cũ (me_tu) hiện trống để Bếp cân lại. */
    '<input class="nt" type="text" data-oso="1" inputmode="decimal" data-dxme="' + h(x.id) + '" value="' + (c.me && !c.me_tu ? h(String(c.me)) : '') + '"' + (sua ? '' : ' disabled') +
    ' placeholder="Gram cân được" style="height:44px;font-size:15px;width:100%"></label>' +
    '<div data-dxmecanh="' + h(x.id) + '" style="font-size:13px;line-height:1.45;margin-top:4px">' + dxMeCanh(c) + '</div>' +
    (c.dong || []).map(function (y, i) {
      if (y.can_chon && !y.ma) return dxDongCho(x, y, i, sua);
      var soGhi = (y.viet && y.viet !== y.ten) ? ' · sổ ghi "' + h(y.viet) + '"' : '';
      var cot = (y.sl_cot && y.sl_cot.length) ? ' · cột sau: ' + h(y.sl_cot.join(' · ')) : '';
      var xem = y.xem_so ? '<div style="font-size:13px;color:#92400e">⚠️ ' + h(y.xem_so) + '</div>' : '';
      return (y.xem_so ? '<div style="background:#fff7e0;border-radius:10px;padding:2px 10px 8px;margin-top:7px">' : '') +
        '<div style="display:flex;gap:8px;align-items:flex-end;margin-top:7px"><div style="flex:1;min-width:0;font-size:14px">' + h(y.ten || y.ma || '') +
        '<div class="l2">' + (y.ma ? h(y.ma) : 'thành phần mới trong phiếu') + soGhi + cot + '</div>' + xem + '</div>' +
        '<input class="nt" type="text" data-oso="1" inputmode="decimal" data-dxcsl="' + h(x.id) + '|' + i + '" value="' + (y.sl ? h(String(y.sl)) : '') + '" placeholder="' + h(y.dvt || 'Gram') + '"' +
        (sua ? '' : ' disabled') + ' style="height:44px;width:96px;font-size:15px">' +
        (sua ? '<button class="btn gh" data-dxcbo="' + h(x.id) + '|' + i + '" style="width:44px;min-height:44px;flex:0 0 44px;color:#b3261e">&times;</button>' : '') + '</div>' + (y.xem_so ? '</div>' : '');
    }).join('') +
    (sua ? '<div class="row2" style="margin-top:8px"><button class="btn gh" data-dxcco="' + h(x.id) + '" style="' + DX_NUT + '">+ Nguyên liệu</button>' +
      '<button class="btn gh" data-dxcmoi="' + h(x.id) + '" style="' + DX_NUT + '">+ Thành phần mới</button></div>' : '') + '</div>';
}

/* v880: dòng máy đọc sổ chưa chắc là nguyên liệu nào. Nền vàng, chip gợi ý, Tìm mã khác. */
function dxDongCho(x, y, i, sua) {
  var k = h(x.id) + '|' + i;
  return '<div style="background:#fff7e0;border-radius:10px;padding:8px 10px;margin-top:7px">' +
    '<div style="display:flex;gap:8px;align-items:flex-start"><div style="flex:1;min-width:0;font-size:14px;line-height:1.4">' +
    '<b>Sổ ghi "' + h(y.viet || y.ten || '') + '"</b> · ' + h(num(y.sl || 0)) + ' ' + h(y.dvt || 'Gram') +
    '<div style="font-size:13px;color:#92400e">' + ((y.chon_trong || []).length ? 'Trùng tên nhiều thành phần trong phiếu: chọn đúng thành phần' : 'Chọn đúng nguyên liệu') + '</div></div>' +
    (sua ? '<button class="btn gh" data-dxcbo="' + k + '" style="width:44px;min-height:44px;flex:0 0 44px;color:#b3261e">&times;</button>' : '') + '</div>' +
    (sua ? '<div class="chips" style="margin-top:6px;flex-wrap:wrap;overflow:visible">' + (y.chon_trong || []).map(function (g) {
      /* Hai thành phần có thể cùng tên: ghi thứ tự trong phiếu để Bếp phân biệt. */
      var tt = ((DX.f && DX.f.du_lieu && DX.f.du_lieu.dong) || []).map(function (z) { return z.id; }).indexOf(g.id) + 1;
      return '<div class="chip" data-dxcnoi="' + k + '|' + h(g.id) + '" style="' + DX_NUT + '">' + h(g.ten || '') + (tt ? ' (thứ ' + tt + ')' : '') + '</div>';
    }).join('') + (y.chon || []).map(function (g) {
      return '<div class="chip" data-dxcchon="' + k + '|' + h(g.ma) + '" style="' + DX_NUT + '">' + h(g.ten || g.ma) + '</div>';
    }).join('') + '<div class="chip" data-dxctim="' + k + '" style="' + DX_NUT + '">🔍 Tìm mã khác</div></div>' : '') + '</div>';
}

/* v880 (Codex #839): đổi đơn vị theo mã thì đổi cả số (1 Kg thành 1000 Gram); không đổi
   được (Ml sang Gram) thì giữ số nhưng bắt Bếp nhập lại, không coi là đã khớp. */
var DX_HE_SO = { 'Kg|Gram': 1000, 'Lít|Ml': 1000 };
function dxQuyDoi(sl, tu, den) {
  if (!tu || tu === den) return sl;
  if (DX_HE_SO[tu + '|' + den]) return Math.round(sl * DX_HE_SO[tu + '|' + den] * 10000) / 10000;
  if (DX_HE_SO[den + '|' + tu]) return Math.round(sl / DX_HE_SO[den + '|' + tu] * 1000000) / 1000000;
  return null;
}
function dxNoiTrong(y, z) {
  var tu = y.dvt_so === undefined ? y.dvt : y.dvt_so, q = y.sl ? dxQuyDoi(y.sl, tu || 'Gram', 'Gram') : y.sl;
  y.dong_id = z.id; y.ten = z.ten; y.dvt = 'Gram'; y.dvt_so = 'Gram';
  if (q === null) y.xem_so = 'Sổ ghi ' + y.sl + ' ' + tu + ', thành phần trong phiếu tính bằng gram: nhập lại số.';
  else y.sl = q;
  delete y.can_chon; delete y.chon; delete y.chon_trong;
}
function dxDatMa(y, ma, ten, dvt) {
  var den = dvt || y.dvt || 'Gram', tu = y.dvt_so === undefined ? (y.can_chon ? y.dvt : den) : y.dvt_so;
  var q = y.sl ? dxQuyDoi(y.sl, tu, den) : y.sl;
  if (q === null) y.xem_so = 'Sổ ghi ' + y.sl + ' ' + tu + ', mã tính bằng ' + den + ': nhập lại số.';
  else y.sl = q;
  y.ma = ma; y.ten = ten || ma; y.dvt = den; y.dvt_so = den;
  delete y.can_chon; delete y.chon; delete y.dong_id; delete y.chon_trong;
}

/* v880: khối ảnh sổ đầu phiếu: ảnh thu nhỏ (chạm mở to), trạng thái máy đọc, đếm dòng. */
function dxKhoiSo(f, dl, sua) {
  var anh = f.anh_so || [];
  if (!anh.length) return '';
  var dem = dxDem(dl);
  var tt = '';
  if (f.ai_trang_thai === 'Đang đọc') {
    tt = '<div style="display:flex;gap:10px;align-items:center;margin-top:10px;font-size:14.5px"><span style="flex:none;width:22px;height:22px;border:3px solid #cdd5e6;border-top-color:#0FB5CE;border-radius:50%;animation:sp .8s linear infinite;display:inline-block"></span>' +
      '<span>Máy đang đọc ' + anh.length + ' trang sổ, thường dưới một phút. Cứ để màn này mở.</span></div>';
  } else if (f.ai_trang_thai === 'Lỗi') {
    tt = '<div style="color:#b3261e;font-size:14px;line-height:1.45;margin-top:10px">⚠️ ' + h(f.ai_loi || 'Máy chưa đọc được.') + '</div>' +
      (sua && !dl.dong.length ? '<button class="btn gh" id="dxDocLai" style="' + DX_NUT + ';margin-top:8px">Đọc lại ảnh này</button>' : '');
  } else if (dl.dong.length) {
    tt = '<div class="chips" style="margin-top:10px">' +
      '<span class="st g">' + dem.khop + ' dòng đã có mã</span>' +
      (dem.cho ? '<span class="st w">' + dem.cho + ' dòng cần chọn</span>' : '') + '</div>';
  }
  return '<div class="card" style="padding:12px 13px;margin-top:10px"><div class="lb" style="font-size:13px">Ảnh sổ (chạm để xem to)</div>' +
    '<div style="display:flex;gap:8px;overflow-x:auto;margin-top:6px">' + anh.map(function (u) {
      return '<img data-dxanh="' + h(u) + '" src="' + h(u) + '" alt="Trang sổ" style="height:120px;min-width:80px;border-radius:10px;object-fit:cover;cursor:pointer">';
    }).join('') + '</div>' + tt + '</div>';
}
