/* ---------- 5d. Ba man con lai cua phan he Xuat kho ----------

Anh Viet chot 02/09/2026. Truoc hom nay phan he chi co Xuat huy va Dieu
chuyen, nen:

- Banh cho Marketing chup anh phai lap phieu XUAT HUY. Gia tri to banh do
  vao cung tai khoan voi hang hong, va cuoi thang bao cao hao hut do oan
  cho Bep.
- Hang loi tra ve nha cung cap khong co duong nao ca. Lam phieu xuat thuong
  thi hang di ma cong no van nguyen, ke toan phai go but toan tay.
- Don si giao cho khach doanh nghiep khong co phieu giao hang, nen khong co
  chung tu nao ghi gia von cho no.

Ba man nay de moi viec that di dung mot duong, thay vi muon tam cai nut gan
giong nhat. Dat trong tep RIENG chu khong nhet vao 03-kho-chung-tu.js: tep
do dang la 1.184 dong va cac phien khac hay sua no, tach ra la bot mot cho
de dung nhau.

31/12/2026 (v1290) anh Viet bo man Xuat ban si: chua lap phieu nao, don si di
qua Don si web (banh_si.py). Phieu giao hang cua don si do banh_si lap.

DUNG LAI 03/09/2026 (v396), anh Viet chup hai man nay va noi: *"giao dien
phan xuat kho dang khong dong bo voi giao dien dep cua app thi ca, lai bi rat
tho so"*. Ban dau tien dung bay o `<select>` xo danh sach, dong hang khong co
anh mon, man danh sach khong co chip loc va the tom tat. Nay ba man di theo
bo nguyen tac thiet ke o AGENTS.md muc 2b:

- Chon la tim: nha cung cap, phieu nhap goc, bo phan, khach hang mo bottom
  sheet co o tim (`sheet(..., true)`); muc dich, ly do, kho la hang chip.
- Chip trang thai, chip nhom, chip ngay tren man danh sach, kem the tom tat.
- Cho nao co ten mon la co anh mon (`anhMon`). Dong hang co nut tru cong,
  vuot ton thi vien do tai cho.
- Nut chinh dinh day man, noi ro viec.

Van dung lai khung san co cua 03: `frame`, `vxTheRow`, `scrXkChonHang`,
`vxUpAnh`, cac lop `.vf .vfh .vxr`. Bo cai ban chep `xktDongHtml` cu.
*/

var XKT = {
  /* Trang thai man Xuat dung noi bo */
  nb: { gio: [], kho: '', mucDich: '', boPhan: '', ghiChu: '', anh: '', cachPb: null, soKy: null, tab: 'cho', nhom: '', ngay: 30, tim: '' },
  /* Trang thai man Tra nha cung cap */
  tra: { ncc: '', tenNcc: '', phieu: '', tenPhieu: '', lyDo: '', ghiChu: '', anh: '', dong: [], tab: '', nhom: '', ngay: 30, tim: '' },
  bootNb: null,
  bootTra: null
};

/* ==================================================================
   0. BO DUNG CHUNG cua ba man: chip, o chon dang the, dong hang co anh,
      the tom tat, hang chip cuon ngang. Tat ca deu la ham thuan tra HTML.
   ================================================================== */

/* Hang chip CUON NGANG. kmHangChip cua 13 thi xuong dong (wrap), hop voi
   it chip; man danh sach co ba hang chip ma de wrap thi man cao gap doi
   truoc khi thay dong dau tien. */
function xktHangChip(noiDung) {
  return '<div style="display:flex;gap:7px;overflow-x:auto;padding:2px 2px 8px;' +
    '-webkit-overflow-scrolling:touch;scrollbar-width:none">' + noiDung + '</div>';
}

function xktChip(attr, chu, dangChon, mau) {
  return posChipNut(attr, chu, dangChon, false, mau);
}

/* Hang chip tu mot danh sach {k, ten, ic}, co dem so, mot cai dang chon. */
function xktChipNhom(ds, dangChon, thuoc, dem) {
  return xktHangChip(ds.map(function (n) {
    var so = dem ? dem[n.k] : null;
    return xktChip(thuoc + '="' + h(n.k) + '"',
      (n.ic ? n.ic + ' ' : '') + h(n.ten) + (so != null ? ' <b>' + so + '</b>' : ''), dangChon === n.k);
  }).join(''));
}

/* Chip trang thai tren tung dong: xanh xong, vang cho, do can xu, xam huy.
   MOT bang mau cho ca ba man, khong man nao tu chon mau rieng. */
var XKT_MAU_TT = {
  cho: ['#fef0c7', '#b54708'],
  xong: ['#d1fadf', '#027a48'],
  loi: ['#fee4e2', '#912018'],
  huy: ['#eceff2', '#5c6670']
};
function xktChipTT(loai, chu) {
  var m = XKT_MAU_TT[loai] || XKT_MAU_TT.cho;
  return '<span style="display:inline-block;font-size:12px;font-weight:700;border-radius:999px;' +
    'padding:3px 10px;background:' + m[0] + ';color:' + m[1] + ';white-space:nowrap">' + h(chu) + '</span>';
}
function xktLoaiTT(x) {
  if (x.vgb_huy || x.docstatus === 2) return 'huy';
  return x.docstatus === 1 ? 'xong' : 'cho';
}

/* O CHON DANG THE. Thay cho <select>: hien gia tri dang chon (anh hoac
   bieu tuong, ten dam, dong phu xam) va mui ten; cham vao la nguoi goi mo
   sheet tim hay hang chip. Chua chon thi hien loi nhac cham. */
function xktOChon(id, ic, nhan, gt, opt) {
  opt = opt || {};
  var coGt = !!(gt && gt.ten);
  var trai = coGt && gt.anh ? anhMon(gt.anh) :
    '<div class="imm immp" style="font-size:20px">' + (coGt ? (gt.ic || ic) : ic) + '</div>';
  return '<div class="vf" id="' + id + 'O">' +
    '<div class="vfh"><span class="ic">' + ic + '</span><b>' + h(nhan) + '</b>' +
    (opt.batBuoc ? '<span class="bat">Bắt buộc</span>' : '') + '</div>' +
    /* v693 (test live #614 UI102, cùng loại): Enter, Space mở qua bộ phím chung; tên "nhãn: giá trị". */
    '<div class="xktthe" id="' + id + '" role="button" tabindex="0" data-phim="1" aria-haspopup="dialog" aria-label="' +
    h(nhan + ': ' + (coGt ? gt.ten : 'chưa chọn')) + '">' + trai +
    '<div style="flex:1;min-width:0">' +
    (coGt
      ? '<div style="font-size:15px;font-weight:700;color:#101828;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + h(gt.ten) + '</div>' +
        (gt.phu ? '<div style="font-size:12px;color:#98a2b3;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' + h(gt.phu) + '</div>' : '')
      : '<div style="font-size:15px;color:#98a2b3">' + h(opt.nhac || 'Chạm để chọn') + '</div>') +
    '</div><span style="color:#98a2b3;font-size:20px;flex:none">›</span></div>' +
    (opt.mo ? '<div class="vfm" id="' + id + 'Mo" style="margin-top:8px">' + h(opt.mo) + '</div>' : '') +
    '</div>';
}

/* Khoi chip trong mot the bieu mau: nhan + hang chip, cho o chon duoi 8 lua
   chon (muc dich, ly do, kho). */
function xktOChip(id, ic, nhan, ds, dangChon, opt) {
  opt = opt || {};
  return '<div class="vf" id="' + id + 'O">' +
    '<div class="vfh"><span class="ic">' + ic + '</span><b>' + h(nhan) + '</b>' +
    (opt.batBuoc ? '<span class="bat">Bắt buộc</span>' : '') + '</div>' +
    '<div id="' + id + '">' + xktChipNhom(ds, dangChon, 'data-' + id) + '</div>' +
    (opt.mo !== undefined ? '<div class="vfm" id="' + id + 'Mo">' + h(opt.mo || '') + '</div>' : '') +
    '</div>';
}

/* v674: khối chip lựa chọn theo chuẩn chạm mới (AGENTS.md 2b.13): chip cao 44, chữ từ
   13, dòng giải thích 13. Dùng cho phần chọn phân bổ CCDC; khối xktOChip cũ giữ nguyên để
   không đổi giao diện các màn xuất kho khác trong PR này. */
function xktOChipLon(id, ic, nhan, ds, dangChon, mo) {
  return '<div class="vf" id="' + id + 'O">' +
    '<div style="display:flex;align-items:center;gap:8px;font-size:15px;font-weight:700;margin-bottom:6px"><span>' + ic + '</span><b>' + h(nhan) + '</b></div>' +
    /* Ít lựa chọn nên xuống dòng thay vì cuộn ngang: chip đang chọn luôn nằm trong tầm nhìn. */
    '<div style="display:flex;flex-wrap:wrap;gap:8px;padding:2px 0 8px">' + ds.map(function (n) {
      var on = dangChon === n.k;
      return '<button type="button" data-' + id + '="' + h(n.k) + '" aria-pressed="' + (on ? 'true' : 'false') + '" style="flex:0 0 auto;width:auto;min-height:44px;padding:0 14px;border-radius:22px;' +
        'border:1px solid ' + (on ? '#0B7C93' : '#d0d5dd') + ';background:' + (on ? '#e6f8fb' : '#fff') + ';font:inherit;font-size:14px;font-weight:' + (on ? 800 : 600) +
        ';color:' + (on ? '#05323C' : '#344054') + '">' + h(n.ten) + '</button>';
    }).join('') + '</div>' +
    (mo ? '<div style="font-size:13px;color:#667085;line-height:1.5;margin:0 0 8px">' + h(mo) + '</div>' : '') + '</div>';
}

function xktCss() {
  vgbCss();
  if (document.getElementById('xktCss')) return;
  var st = document.createElement('style');
  st.id = 'xktCss';
  st.textContent =
    '.xktthe{display:flex;align-items:center;gap:11px;border:1.5px solid #d0d5dd;border-radius:12px;' +
    'padding:10px 12px;min-height:56px;background:#fff;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
    '.xktthe:active{background:#f8fafc}' +
    '.thieu>.xktthe,.xktthe.thieu{border-color:#fda29b;background:#fffbfa}' +
    '.thieu.vf{box-shadow:0 0 0 2px #fecdca}' +
    /* v838: máy 390 px ở giao diện mới nút số to 44 điểm, tên món bị ép còn "Cr...".
       Cho ô số xuống dòng dưới khi tên không còn đủ 150 px; nút bỏ món ở dòng trên. */
    '.xktd{display:flex;flex-wrap:wrap;align-items:center;gap:10px;background:#fff;border-radius:12px;' +
    'padding:10px 12px;margin-bottom:8px;box-shadow:0 1px 2px rgba(16,24,40,.06)}' +
    '.xktd .t{flex:1 1 150px;min-width:0}.xktd .xktx{order:2}.xktd .xktsl{order:3;margin-left:auto}' +
    '.xktd .t b{display:block;font-size:14.5px;color:#101828;font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '.xktd .t i{font-style:normal;font-size:13px;color:#98a2b3;display:block;margin-top:2px}' +
    '.xktd .t i.r{color:#b42318;font-weight:600}' +
    '.xktsl{display:flex;align-items:center;gap:0;flex:none}' +
    '.xktsl button{width:36px;height:40px;border:1px solid #d0d5dd;background:#fff;font-size:20px;color:#101828;cursor:pointer}' +
    '.xktsl button:first-child{border-radius:10px 0 0 10px}.xktsl button:last-child{border-radius:0 10px 10px 0}' +
    '.xktsl input{width:60px;height:40px;text-align:center;border:1px solid #d0d5dd;border-left:0;border-right:0;font-size:15px;font-weight:700;color:#101828}' +
    '.xktsl input.r{border-color:#fda29b;background:#fffbfa;color:#b42318}' +
    '.xktx{border:0;background:transparent;color:#d92d20;font-size:22px;padding:0 2px 0 6px;flex:none}' +
    '.xkttt{background:#fff;border-radius:14px;padding:14px;margin-bottom:12px;box-shadow:0 1px 2px rgba(16,24,40,.06)}' +
    '.xkttt .n{font-size:22px;font-weight:800;color:#101828}' +
    '.xkttt .m{font-size:12.5px;color:#667085;margin-top:3px;line-height:1.6}' +
    /* v707 (#631 UI112): hai con số bấm được để lọc phải đủ vùng chạm 44 điểm. */
    '.xkttt .xktso{display:inline-flex;align-items:center;column-gap:.3em;min-height:44px;padding:0 4px;cursor:pointer}' +
    '.xktnut{position:sticky;bottom:0;padding:10px 0 calc(env(safe-area-inset-bottom,0px) + 8px);' +
    'background:linear-gradient(180deg,rgba(243,244,246,0),#f3f4f6 35%);margin-top:6px}' +
    '.xktnut .vxb{margin-top:0}' +
    '.xktvet{font-size:12px;color:#98a2b3;line-height:1.7;padding:6px 2px}';
  document.head.appendChild(st);
}

/* DONG HANG trong phieu: anh, ten, dong phu, nut tru cong, o so, nut bo.
   Vuot ton thi vien do va cau ngan ngay tai dong, khong doi bam Luu. */
function xktDongHtml(gio, opt) {
  opt = opt || {};
  if (!gio.length) {
    return '<div style="text-align:center;color:#98a2b3;padding:22px 0;font-size:14px">' +
      h(opt.rong || 'Chưa có món nào. Bấm Thêm hàng ở dưới.') + '</div>';
  }
  var s = '';
  for (var i = 0; i < gio.length; i++) {
    var d = gio[i];
    var toiDa = (opt.khoaTon && d.ton != null) ? Number(d.ton) : (d.con != null ? Number(d.con) : null);
    var qua = toiDa != null && Number(d.sl) > toiDa + 1e-9;
    var phu = h(d.ma) + (d.dvt ? ' · ' + h(d.dvt) : '');
    if (d.ton != null) phu += ' · tồn ' + vxSo(d.ton);
    if (d.da_nhan != null) phu += ' · đã nhận ' + vxSo(d.da_nhan) + (d.da_tra ? ', đã trả ' + vxSo(d.da_tra) : '') + ' · còn trả được ' + vxSo(d.con);
    s += '<div class="xktd">' + anhMon(d.anh) +
      '<div class="t"><b>' + h(d.ten || d.ma) + '</b><i>' + phu + '</i>' +
      (d.can != null ? '<i>Bếp còn thiếu ' + vxSo(d.can) + ' ' + h(d.dvt || '') + '</i>' : '') +
      (qua ? '<i class="r">Vượt ' + (d.ton != null && opt.khoaTon ? 'tồn' : 'số còn trả được') + ' ' + vxSo(toiDa) + '</i>' : '') +
      '</div>' +
      '<div class="xktsl"><button type="button" data-xkm="' + i + '">−</button>' +
      '<input type="text" data-oso="1" inputmode="decimal" min="0" step="any" value="' + (d.sl == null ? 0 : d.sl) +
      '" data-xsl="' + i + '" class="' + (qua ? 'r' : '') + '">' +
      '<button type="button" data-xkp="' + i + '">+</button></div>' +
      (opt.khongBo ? '' : '<button type="button" class="xktx" data-xbo="' + i + '" aria-label="Bỏ món">&times;</button>') +
      '</div>';
  }
  return s;
}

function xktNoiDong(body, gio, opt, sauDoi) {
  var o = body.querySelector('#vxDong');
  if (o) o.innerHTML = xktDongHtml(gio, opt);
  xktNoiSuKien(body, gio, opt, sauDoi);
}

function xktNoiSuKien(body, gio, opt, sauDoi) {
  function doi(i, v) {
    v = Number(v || 0);
    if (v < 0) v = 0;
    /* Lam tron ba so le: kg va lit co phan le, con bam +/- thi buoc 1 */
    gio[i].sl = Math.round(v * 1000) / 1000;
    xktNoiDong(body, gio, opt, sauDoi);
    if (sauDoi) sauDoi();
  }
  var qs = body.querySelectorAll('[data-xsl]');
  for (var i = 0; i < qs.length; i++) {
    qs[i].onchange = function () { doi(+this.dataset.xsl, this.value); };
  }
  var ms = body.querySelectorAll('[data-xkm]');
  for (var j = 0; j < ms.length; j++) {
    ms[j].onclick = function () { var k = +this.dataset.xkm; doi(k, Number(gio[k].sl || 0) - 1); };
  }
  var ps = body.querySelectorAll('[data-xkp]');
  for (var k2 = 0; k2 < ps.length; k2++) {
    ps[k2].onclick = function () { var k = +this.dataset.xkp; doi(k, Number(gio[k].sl || 0) + 1); };
  }
  var bs = body.querySelectorAll('[data-xbo]');
  for (var l = 0; l < bs.length; l++) {
    bs[l].onclick = function () {
      gio.splice(+this.dataset.xbo, 1);
      xktNoiDong(body, gio, opt, sauDoi);
      if (sauDoi) sauDoi();
    };
  }
}

/* Tong gia tri dong hang khi biet don gia (phieu tra). */
function xktTongDong(gio) {
  var t = 0;
  for (var i = 0; i < gio.length; i++) t += Number(gio[i].sl || 0) * Number(gio[i].don_gia || 0);
  return t;
}

/* THE TOM TAT dau man danh sach: so phieu, tong tien, chia theo trang thai.
   Bam vao con so la loc theo trang thai do. */
function xktTomTat(ds, tienCua, ten) {
  var n = ds.length, tien = 0, cho = 0, xong = 0;
  for (var i = 0; i < n; i++) {
    tien += Number(tienCua(ds[i]) || 0);
    if (xktLoaiTT(ds[i]) === 'xong') xong++; else if (xktLoaiTT(ds[i]) === 'cho') cho++;
  }
  return '<div class="xkttt"><div class="n">' + n + ' ' + h(ten) + ' · ' + vxSo(tien) + ' đ</div>' +
    '<div class="m">' +
    '<span data-tt="cho" role="button" tabindex="0" data-phim="1" class="xktso">🟡 Chờ ghi sổ <b>' + cho + '</b></span> · ' +
    '<span data-tt="xong" role="button" tabindex="0" data-phim="1" class="xktso">🟢 Đã ghi sổ <b>' + xong + '</b></span>' +
    '</div></div>';
}

/* Dong danh sach: tieu de, meta, chip trang thai, tien ben phai. */
function xktTheRow(x, tieuDe, meta, tien) {
  return '<div class="vxr" data-xem="' + h(x.name) + '" style="align-items:flex-start">' +
    '<div class="t"><b>' + h(tieuDe) + '</b><i>' + h(meta) + '</i>' +
    '<div style="margin-top:6px">' + xktChipTT(xktLoaiTT(x), x.trang_thai || '') + '</div></div>' +
    '<div style="text-align:right;flex:none"><div style="font-weight:700;font-size:14px;color:#101828">' +
    (tien ? vxSo(tien) + ' đ' : '') + '</div></div></div>';
}

var XKT_NGAY = [[7, '7 ngày'], [30, '30 ngày'], [90, '90 ngày'], [365, 'Một năm']];

/* Loc danh sach theo bo loc cua man: trang thai, nhom, so ngay, o tim. */
function xktLoc(ds, st, khoa, nhomCua, timCua) {
  var moc = new Date(Date.now() - Number(st.ngay || 30) * 864e5).toISOString().slice(0, 10);
  var q = (st.tim || '').toLowerCase().trim();
  return ds.filter(function (x) {
    if (st.tab && xktLoaiTT(x) !== st.tab) return false;
    if (!locKhop(st.nhom, nhomCua(x))) return false;
    if (x.posting_date && String(x.posting_date) < moc) return false;
    if (q && !vgbKhop(timCua(x) || '', q)) return false; /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
    return true;
  });
}

function xktDemNhom(ds, nhomCua) {
  var d = {};
  for (var i = 0; i < ds.length; i++) { var k = nhomCua(ds[i]); if (k) d[k] = (d[k] || 0) + 1; }
  return d;
}

function xktDemTT(ds) {
  /* v707 (#631 UI112): trạng thái chưa có phiếu nào vẫn đếm 0, chip hiện "Chờ ghi sổ 0" chứ không mất số. */
  var d = { '': ds.length, cho: 0, xong: 0 };
  for (var i = 0; i < ds.length; i++) { var k = xktLoaiTT(ds[i]); d[k] = (d[k] || 0) + 1; }
  return d;
}

var XKT_TT = [{ k: '', ten: 'Tất cả' }, { k: 'cho', ten: 'Chờ ghi sổ', ic: '🟡' }, { k: 'xong', ten: 'Đã ghi sổ', ic: '🟢' }];

/* KHOI BAO LOI DO khi may chu khong tra duoc danh sach.

   Ban v387 nuot loi im lang (catch rong), nen khi man Xuat ban si (da bo o v1290) do vi doc
   cot `remarks` khong co tren Delivery Note, man chi hien "Chua co phieu nao"
   nhu binh thuong. Loi nam do ba ngay khong ai biet (03/09/2026). Tu nay may
   chu do thi noi ro, va bao chup man gui anh Viet. */
function xktLoiHtml(loi) {
  return '<div style="background:#fef2f2;border:1px solid #fecaca;border-radius:10px;' +
    'padding:14px;margin:8px 0;font-size:13px;color:#991b1b;line-height:1.6">' +
    '<b>Không đọc được danh sách phiếu.</b><br>' + h(loi) +
    '<br><span style="color:#7f1d1d;font-size:12px">Chụp màn này gửi quản trị hệ thống giúp.</span></div>';
}

/* Man danh sach dung chung: tim, ba hang chip, the tom tat, cac dong. */
function xktManDanhSach(cfg) {
  var st = cfg.st;
  function ve() {
    var loc = xktLoc(cfg.ds, st, cfg.khoa, cfg.nhomCua, cfg.timCua);
    var demTT = xktDemTT(cfg.ds);
    var demNhom = xktDemNhom(cfg.ds, cfg.nhomCua);
    var nhoms = [{ k: '', ten: cfg.nhomTatCa || 'Mọi nhóm' }].concat(cfg.nhoms.filter(function (n) { return demNhom[n.k]; }));
    var rows = '';
    for (var i = 0; i < loc.length; i++) rows += cfg.row(loc[i]);
    if (cfg.loi && !cfg.ds.length) {
      rows = xktLoiHtml(cfg.loi);
    } else if (!loc.length) {
      rows = '<div class="emp"><div class="e1">' + (cfg.ds.length ? '🔎' : '📭') + '</div><div class="e2">' +
        h(cfg.ds.length ? 'Không có phiếu nào khớp bộ lọc. Chạm chip để bỏ bớt điều kiện.' : (cfg.rong || 'Chưa có phiếu nào. Bấm nút + để lập phiếu.')) + '</div></div>';
    }
    return (cfg.moTa ? '<div style="font-size:11.5px;color:#98a2b3;padding:0 2px 8px;line-height:1.6">' + cfg.moTa + '</div>' : '') +
      srchBox('xktTim', cfg.timNhac || 'Tìm số phiếu, tên, người lập...', st.tim) +
      xktTomTat(cfg.ds, cfg.tienCua, cfg.tenPhieu || 'phiếu') +
      '<div style="padding-bottom:9px">' + locGon([{ ten: 'Trạng thái', html: xktChipNhom(XKT_TT, st.tab, 'data-tb', demTT) },
        { ten: 'Nhóm', tap: st.nhom || '', html: xktChipNhom(nhoms, st.nhom, 'data-nh', demNhom) },
        { ten: 'Khoảng ngày', ngay: 1, html: xktHangChip(XKT_NGAY.map(function (n) {
        return xktChip('data-ng="' + n[0] + '"', h(n[1]), Number(st.ngay) === n[0]);
      }).join('')) }]) + '</div>' +
      /* Hien dong doi chieu bat cu khi nao hai con so LECH nhau, chu khong
         chi khi bam chip tab/nhom/tim. Chip NGAY cung la mot bo loc, va no
         co san gia tri mac dinh - man Xuat ban si keo ve 365 ngay roi bay
         mac dinh 90, nen o chua cham gi con so tren the tom tat da khac so
         dong ben duoi, ma khong co dong nao giai thich vi sao. */
      (loc.length !== cfg.ds.length || st.tab || st.nhom || st.tim
        ? '<div style="font-size:12px;color:#0b7c93;font-weight:700;padding:4px 2px 8px">Tổng theo bộ lọc · ' + loc.length + ' phiếu · ' +
          vxSo(loc.reduce(function (t, x) { return t + Number(cfg.tienCua(x) || 0); }, 0)) + ' đ</div>'
        : '') +
      '<div id="xktLst">' + rows + '</div>';
  }
  var body = frame(cfg.tieuDe, '<div class="vxf">' + ve() + '</div>', { fab: 1, onFab: cfg.onFab });
  function veLai() {
    var el = body.querySelector('.vxf'); if (el) el.innerHTML = ve();
    var inp = body.querySelector('#xktTim');
    if (inp) inp.oninput = function () { st.tim = this.value; var lst = body.querySelector('#xktLst'); if (lst) { var loc2 = xktLoc(cfg.ds, st, cfg.khoa, cfg.nhomCua, cfg.timCua); lst.innerHTML = loc2.map(cfg.row).join('') || '<div class="emp"><div class="e1">🔎</div><div class="e2">Không có phiếu nào khớp.</div></div>'; } };
  }
  veLai();
  body.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-tb]'))) { st.tab = t.dataset.tb; return veLai(); }
    if ((t = e.target.closest('[data-tt]'))) { st.tab = st.tab === t.dataset.tt ? '' : t.dataset.tt; return veLai(); }
    if ((t = e.target.closest('[data-nh]'))) { st.nhom = t.dataset.nh; return veLai(); }
    if ((t = e.target.closest('[data-ng]'))) { st.ngay = Number(t.dataset.ng); return veLai(); }
    if ((t = e.target.closest('[data-xem]'))) { var n = t.dataset.xem; go(function () { cfg.xem(n); }); }
  };
  return body;
}

/* Mo sheet tim tu mot danh sach {value,label,phu,img,icon}. */
function xktSheetTim(tieuDe, items, cur, onPick) {
  return sheet(tieuDe, items, cur, onPick, true);
}

/* Danh dau o thieu va cuon toi o dau tien. */
function xktBaoThieu(body, ds) {
  var dau = null;
  for (var i = 0; i < ds.length; i++) {
    var el = body.querySelector('#' + ds[i][0] + 'O');
    if (!el) continue;
    el.classList.toggle('thieu', !!ds[i][1]);
    if (ds[i][1] && !dau) dau = el;
  }
  if (dau) { try { dau.scrollIntoView({ block: 'center', behavior: 'smooth' }); } catch (e) { } }
  return !!dau;
}

/* Khoi anh dinh kem, dung chung. */
function xktOAnh(id, nhan, nhac, phu, anhCu) {
  return '<div class="vf">' +
    '<div class="vfh"><span class="ic">📷</span><b>' + h(nhan) + '</b></div>' +
    '<label class="vfa' + (anhCu ? ' xong' : '') + '" id="' + id + 'O">' +
    '<input type="file" accept="image/*" id="' + id + '">' +
    '<div class="i">📷</div>' +
    '<div class="t" id="' + id + 'T">' + h(anhCu ? 'Đã có ảnh' : nhac) + '</div>' +
    '<div class="p" id="' + id + 'P">' + h(anhCu ? 'Chạm để đổi ảnh khác' : phu) + '</div>' +
    '</label><div id="' + id + 'Ok">' + (anhCu ? '<img class="vfanh" alt="" src="' + h(anhCu) + '">' : '') + '</div>' +
    '</div>';
}
function xktNoiAnh(body, id, luu) {
  var inp = body.querySelector('#' + id);
  if (!inp) return;
  inp.onchange = async function () {
    var f = this.files && this.files[0];
    if (!f) return;
    var t = body.querySelector('#' + id + 'T');
    var pp = body.querySelector('#' + id + 'P');
    var ok = body.querySelector('#' + id + 'Ok');
    t.textContent = 'Đang tải ảnh lên...';
    pp.textContent = f.name || '';
    ok.textContent = '';
    try {
      var url = await vxUpAnh(f);
      luu(url);
      body.querySelector('#' + id + 'O').classList.add('xong');
      t.textContent = 'Đã có ảnh';
      pp.textContent = 'Chạm để đổi ảnh khác';
      ok.innerHTML = '<img class="vfanh" alt="" src="' + h(url) + '">';
    } catch (e) {
      t.textContent = 'Không tải được ảnh';
      pp.textContent = (e && e.message) || String(e);
    }
  };
}

/* Chon kho xuat: duoi 8 kho thi chip, nhieu hon thi sheet tim. Tra ve HTML
   va ham noi su kien. Kho da chon duoc nho lai cho lan sau. */
function xktKhoHtml(id, dsKho, chon) {
  var g0 = khoGiuCuaToi();
  var ds = dsKho || [];
  if (g0.length) {
    var loc = ds.filter(function (x) { return g0.indexOf(x.name) >= 0; });
    if (loc.length) ds = loc;
  }
  var items = ds.map(function (k) { return { k: k.name, ten: k.warehouse_name || k.name }; });
  if (items.length <= 8) return { html: xktOChip(id, '🏬', 'Kho xuất', items, chon, { batBuoc: 1 }), items: items, chip: 1 };
  var gt = null;
  for (var i = 0; i < items.length; i++) if (items[i].k === chon) gt = { ten: items[i].ten, phu: items[i].k, ic: '🏬' };
  return { html: xktOChon(id, '🏬', 'Kho xuất', gt, { batBuoc: 1, nhac: 'Chạm để chọn kho' }), items: items, chip: 0 };
}

function xktVet(d) {
  var s = 'Lập bởi ' + h(d.nguoi_tao || '') + (d.ngay ? ' · ' + h(d.ngay) : '');
  if (d.nguoi_ghi_so) s += '<br>Ghi sổ bởi ' + h(d.nguoi_ghi_so) + (d.luc_ghi_so ? ' · ' + h(d.luc_ghi_so) : '');
  if (d.so_lan_sua) s += '<br>' + xktChipTT('cho', 'Đã sửa ' + d.so_lan_sua + ' lần');
  return '<div class="xktvet">' + s + '</div>';
}

/* Dong hang tren man XEM: anh, ten, ma, so luong, tien. */
function xktDongXem(rows) {
  var s = '';
  for (var i = 0; i < rows.length; i++) {
    var x = rows[i];
    s += '<div class="xktd">' + anhMon(x.anh) + '<div class="t"><b>' + h(x.ten || x.ma) + '</b>' +
      '<i>' + h(x.ma) + (x.tien ? ' · ' + vxSo(x.tien) + ' đ' : '') + '</i></div>' +
      '<span style="font-weight:800;font-size:15px;flex:none">' + vxSo(x.sl) + ' ' + h(x.dvt || '') + '</span></div>';
  }
  return s;
}

function xktDauPhieu(d, dongPhu) {
  return '<div class="xkttt" style="display:flex;align-items:center;gap:10px">' +
    '<div style="flex:1;min-width:0"><div class="n" style="font-size:17px">' + h(d.name) + '</div>' +
    '<div class="m">' + h(dongPhu || '') + '</div></div>' +
    xktChipTT(xktLoaiTT(d), d.trang_thai || '') + '</div>';
}

function xktNutChinh(id, chu, phu) {
  return '<div class="xktnut"><button class="vxb" id="' + id + '">' + h(chu) + '</button>' +
    (phu ? '<div style="font-size:12px;color:#98a2b3;text-align:center;margin-top:8px">' + h(phu) + '</div>' : '') + '</div>';
}

function xktBoPhanItems(khoi) {
  var ra = [];
  for (var i = 0; i < (khoi || []).length; i++) {
    var k = khoi[i];
    for (var j = 0; j < k.bo_phan.length; j++) {
      ra.push({ value: k.bo_phan[j].ten, label: k.bo_phan[j].ten, phu: k.nhom, icon: '🏛️', tim: k.nhom });
    }
  }
  return ra;
}

/* ==================================================================
   1. XUAT DUNG NOI BO
   ================================================================== */

async function xktBootNb() {
  if (!XKT.bootNb) XKT.bootNb = await api('vagabond.xuat_noi_bo.khoi_dong');
  return XKT.bootNb;
}

/* Màn mới: đã so với scrXkNbList, anh Việt chọn 01/01/2027 cùng nút R&D. Vẫn là danh sách đó, chỉ phiếu mẫu thử. */
function scrHangThu() { return scrXkNbList('rnd'); }

async function scrXkNbList(che) {
  var thu = che === 'rnd' ? 1 : 0;
  if ((XKT.nb.thu || 0) !== thu) { XKT.nb.thu = thu; XKT.nb.nhom = ''; XKT.nb.tab = ''; XKT.nb.tim = ''; }
  xktCss();
  frame(XKT.nb.thu ? 'Hàng dùng thử' : 'Xuất dùng nội bộ', '<div class="emp"><div class="e1">⏳</div></div>');
  var b = await xktBootNb();
  var loiDs = '';
  var ds = [];
  try { ds = (await api('vagabond.xuat_noi_bo.ds_phieu', XKT.nb.thu ? { gioi_han: 200, muc_dich: 'rnd' } : { gioi_han: 200 })) || []; } catch (e) { loiDs = errMsg(e) || 'Không đọc được danh sách phiếu.'; }
  var nhoms = XKT.nb.thu ? [] : (b.muc_dich || []).map(function (m) { return { k: m.ma, ten: m.ten }; });
  xktManDanhSach({
    tieuDe: XKT.nb.thu ? 'Hàng dùng thử' : 'Xuất dùng nội bộ',
    st: XKT.nb,
    ds: ds,
    loi: loiDs,
    moTa: XKT.nb.thu ? 'Hệ thống soạn từ tờ thử món bếp chụp gửi nhóm Zalo. Kho so với hàng đã lấy rồi bấm <b>Ghi sổ</b>.' + (ds.length >= 200 ? ' Màn này hiện 200 phiếu, phiếu chờ ghi sổ luôn được lấy trước.' : '') : 'Hàng ra khỏi kho mà <b>tiệm vẫn dùng</b>: chụp ảnh, mẫu thử, mời khách, ăn ca. Hàng hỏng thật thì vẫn đi đường Xuất huỷ.',
    tenPhieu: 'phiếu',
    nhoms: nhoms,
    nhomTatCa: XKT.nb.thu ? 'Mẫu thử' : 'Mọi mục đích',
    nhomCua: function (x) { return x.vgb_muc_dich_xuat || ''; },
    tienCua: function (x) { return x.total_outgoing_value; },
    timCua: function (x) { return [x.name, x.ten_muc_dich, x.nguoi_tao, x.remarks].join(' '); },
    timNhac: 'Tìm số phiếu, mục đích, người lập...',
    rong: XKT.nb.thu ? 'Chưa có phiếu nào. Bếp chụp tờ thử món gửi nhóm Zalo thì phiếu hiện ở đây.' : 'Chưa có phiếu xuất dùng nào. Bấm nút + để lập phiếu.',
    row: function (x) {
      /* Phiếu máy soạn từ giấy thử: tên món và lần thử đáng đọc hơn tên mục đích. */
      var mon = /Món thử (.+, lần \d+)/.exec(x.remarks || '');
      return xktTheRow(x, mon ? mon[1] : x.ten_muc_dich || x.name,
        [x.name, x.posting_date, x.so_dong ? x.so_dong + ' món' : '', x.nguoi_tao].filter(Boolean).join(' · '),
        x.total_outgoing_value);
    },
    xem: scrXkNbView,
    onFab: function () {
      var san = null;
      if (XKT.nb.thu) (b.muc_dich || []).forEach(function (m) { if (m.ma === 'rnd') san = { mucDich: 'rnd', boPhan: m.bo_phan || '' }; });
      xktNbMoi(san);
    }
  });
}

/* Keo gio tu man chon hang (03) ve trang thai cua man lap phieu. Man chon
   hang ghi vao XK.gio roi back(); man lap phieu ve lai tu dau ham nen phai
   doc XK.gio o day, va chi doc khi chinh minh vua mo man chon (co dangChon),
   keo lan mo sau tu danh sach lai keo nham gio cu cua man khac. */
function xktKeoGioVe(st) {
  if (!st.dangChon) return;
  st.dangChon = false;
  st.gio = (XK.gio || []).slice();
}

/* Mọi lối lập phiếu MỚI đi qua đây: phiếu trống, hàng và ghi chú của phiếu soạn dở trước đó không dính sang. san: ô điền sẵn. */
function xktNbMoi(san) {
  Object.assign(XKT.nb, { gio: [], mucDich: '', boPhan: '', ghiChu: '', anh: '', cachPb: null, soKy: null, dangChon: false }, san || {});
  go(scrXkNbNew);
}
async function scrXkNbNew() {
  xktCss();
  if (!XKT.nb.kho) { try { XKT.nb.kho = localStorage.getItem('vgbKhoXuat') || ''; } catch (e) { } }
  frame('Lập phiếu xuất dùng nội bộ', '<div class="emp"><div class="e1">⏳</div></div>');
  var b = await xktBootNb();
  var st = XKT.nb;
  xktKeoGioVe(st);
  var mucDichs = (b.muc_dich || []).map(function (m) { return { k: m.ma, ten: m.ten }; });
  var bpItems = xktBoPhanItems(b.bo_phan);

  function moPhanBo() {
    for (var i = 0; i < (b.cach_phan_bo || []).length; i++) if (b.cach_phan_bo[i].ma === st.cachPb) return b.cach_phan_bo[i].mo;
    return 'Đồ dùng lâu (khuôn, thiết bị) nên phân bổ nhiều tháng; đồ rẻ dùng nhanh hỏng thì phân bổ một lần.';
  }

  function moMucDich() {
    for (var i = 0; i < b.muc_dich.length; i++) if (b.muc_dich[i].ma === st.mucDich) return b.muc_dich[i].mo;
    return 'Chọn mục đích để máy ghi chi phí vào đúng chỗ.';
  }

  function ve() {
    var kho = xktKhoHtml('nbkho', b.kho, st.kho);
    return '<div class="vxf">' +
      kho.html +
      xktOChip('nbmd', '🎯', 'Mục đích xuất dùng', mucDichs, st.mucDich, { batBuoc: 1, mo: moMucDich() }) +
      /* v674 (Khải báo 18/11/2026): đưa công cụ dụng cụ vào dùng thì chọn phân
         bổ một lần hay nhiều tháng. Máy chủ kiểm lại (thieu_phan_bo). */
      (st.mucDich === 'ccdc' ? xktOChipLon('nbpb', '🧮', 'Cách phân bổ', (b.cach_phan_bo || []).map(function (c) { return { k: c.ma, ten: c.ten }; }),
        st.cachPb, moPhanBo()) +
        (st.cachPb === 'nhieu_ky' ? xktOChipLon('nbsk', '📅', 'Số tháng phân bổ', (b.chon_so_ky || []).map(function (n) { return { k: String(n), ten: n + ' tháng' }; }),
          st.soKy ? String(st.soKy) : '', st.soKy ? 'Mỗi tháng Kế toán phân bổ khoảng 1/' + st.soKy + ' giá trị hàng xuất vào chi phí của bộ phận.' : 'Chọn số tháng công cụ dùng được.') : '') : '') +
      /* O bo phan la ly do ton tai cua ca man nay. Chon xong thi gia tri hang
         xuat vao dung so cua bo phan do, khong con lan vao hao hut cua Bep. */
      xktOChon('nbbp', '🏛️', 'Bộ phận chịu chi phí',
        st.boPhan ? { ten: st.boPhan, phu: (bpItems.filter(function (x) { return x.value === st.boPhan; })[0] || {}).phu, ic: '🏛️' } : null,
        { batBuoc: 1, nhac: 'Chạm để tìm bộ phận', mo: 'Cuối tháng đọc báo cáo là biết bộ phận nào dùng bao nhiêu.' }) +
      '<div class="vf" id="nbgioO">' +
      '<div class="vfh"><span class="ic">📦</span><b>Danh sách hàng</b><span class="bat">Bắt buộc</span></div>' +
      '<div id="vxDong">' + xktDongHtml(st.gio, { khoaTon: 1 }) + '</div>' +
      '<button class="vxb o" id="nbthem" style="margin-top:8px">+ Thêm hàng</button>' +
      '</div>' +
      /* Anh KHONG bat buoc o day, khac han Xuat huy. Banh mang di chup thi
         chinh tam anh san pham la bang chung. */
      xktOAnh('nbanh', 'Ảnh (không bắt buộc)', 'Chụp hoặc chọn ảnh', 'Chạm vào đây để mở máy ảnh', st.anh) +
      '<div class="vf"><div class="vfh"><span class="ic">📝</span><b>Ghi chú</b></div>' +
      '<input class="vfi" id="nbgc" placeholder="Ví dụ: chụp bộ ảnh Trung thu" value="' + h(st.ghiChu) + '"></div>' +
      xktNutChinh('nbluu', 'Lưu phiếu, chờ quản lý ghi sổ', 'Tồn kho chỉ trừ sau khi quản lý kho bấm Ghi sổ.') +
      '</div>';
  }

  var body = frame('Lập phiếu xuất dùng nội bộ', ve());

  function noi() {
    xktNoiSuKien(body, st.gio, { khoaTon: 1 });
    xktNoiAnh(body, 'nbanh', function (u) { st.anh = u; });
    var gc = body.querySelector('#nbgc');
    gc.oninput = function () { st.ghiChu = this.value; };

    var kho = xktKhoHtml('nbkho', b.kho, st.kho);
    if (!kho.chip) {
      body.querySelector('#nbkho').onclick = function () {
        xktSheetTim('Chọn kho xuất', kho.items.map(function (k) { return { value: k.k, label: k.ten, phu: k.k, icon: '🏬' }; }), st.kho, function (it) { doiKho(it.value); });
      };
    }
    body.querySelector('#nbbp').onclick = function () {
      xktSheetTim('Chọn bộ phận chịu chi phí', bpItems, st.boPhan, function (it) { st.boPhan = it.value; veLai(); });
    };
    body.querySelector('#nbthem').onclick = function () {
      if (!st.kho) { toast('Chọn kho xuất trước đã.'); xktBaoThieu(body, [['nbkho', 1]]); return; }
      var kho2 = st.kho;
      /* Man chon hang cua 03 ghi thang vao XK.gio roi goi back(), KHONG goi
         ham quay ve. Nen muon tam XK.gio, cam co "dang chon", va luc man
         nay ve lai (dau ham) thi keo XK.gio ve gio cua minh. Loi v397 tren
         site that: chon mon xong ve man van "Chua co mon nao". */
      XK.gio = st.gio.slice();
      st.dangChon = true;
      go(function () { return scrXkChonHang(kho2, null); });
    };
    body.querySelector('#nbluu').onclick = luu;
  }

  function doiKho(k) {
    if (st.kho && k !== st.kho && st.gio.length) { st.gio = []; toast('Đổi kho nên phải chọn lại hàng.'); }
    st.kho = k;
    try { localStorage.setItem('vgbKhoXuat', st.kho); } catch (e) { }
    veLai();
  }

  function veLai() {
    var vb = body.querySelector('.vxf'); if (vb) vb.outerHTML = ve();
    noi();
  }

  body.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-nbkho]'))) return doiKho(t.getAttribute('data-nbkho'));
    if ((t = e.target.closest('[data-nbpb]'))) { st.cachPb = t.getAttribute('data-nbpb'); if (st.cachPb !== 'nhieu_ky') st.soKy = null; return veLai(); }
    if ((t = e.target.closest('[data-nbsk]'))) { st.soKy = parseInt(t.getAttribute('data-nbsk'), 10) || null; return veLai(); }
    if ((t = e.target.closest('[data-nbmd]'))) {
      st.mucDich = t.getAttribute('data-nbmd');
      /* Dien san bo phan hay gap cua muc dich do, nguoi lap doi duoc. Chi
         dien khi o dang TRONG: da chon roi ma bi ghi de la mat cong go lai. */
      for (var i = 0; i < b.muc_dich.length; i++) {
        if (b.muc_dich[i].ma === st.mucDich && b.muc_dich[i].bo_phan && !st.boPhan) st.boPhan = b.muc_dich[i].bo_phan;
      }
      return veLai();
    }
  };

  async function luu() {
    var laCc = st.mucDich === 'ccdc';
    if (xktBaoThieu(body, [['nbkho', !st.kho], ['nbmd', !st.mucDich], ['nbpb', laCc && !st.cachPb], ['nbsk', laCc && st.cachPb === 'nhieu_ky' && !st.soKy],
      ['nbbp', !st.boPhan], ['nbgio', !st.gio.length]])) {
      if (!st.kho) toast('Chưa chọn kho xuất.');
      else if (!st.mucDich) toast('Chưa chọn mục đích xuất dùng.');
      else if (laCc && !st.cachPb) toast('Chưa chọn cách phân bổ công cụ dụng cụ.');
      else if (laCc && st.cachPb === 'nhieu_ky' && !st.soKy) toast('Chưa chọn số tháng phân bổ.');
      else if (!st.boPhan) toast('Chưa chọn bộ phận chịu chi phí.');
      else toast('Chưa có món nào.');
      return;
    }
    var qua = st.gio.filter(function (d) { return d.ton != null && Number(d.sl) > Number(d.ton) + 1e-9; });
    if (qua.length) { toast('Có ' + qua.length + ' món vượt tồn, sửa số lượng trước.'); return; }
    if (st.gio.some(function (d) { return !(Number(d.sl) > 0); })) { toast('Có món số lượng 0, bỏ món đó hoặc gõ số.'); return; }
    this.disabled = true;
    try {
      var r = await api('vagabond.xuat_noi_bo.luu', {
        kho: st.kho, muc_dich: st.mucDich, bo_phan_chiu: st.boPhan,
        ghi_chu: st.ghiChu, anh: st.anh,
        cach_phan_bo: laCc ? st.cachPb : null, so_ky: laCc && st.cachPb === 'nhieu_ky' ? st.soKy : null,
        dong: JSON.stringify(st.gio.map(function (d) { return { ma: d.ma, sl: d.sl }; }))
      });
      st.gio = []; st.anh = ''; st.ghiChu = ''; st.tab = 'cho'; st.cachPb = null; st.soKy = null;
      toast('Đã lưu ' + r.name + ', phiếu chờ quản lý ghi sổ.');
      go(function () { return scrXkNbView(r.name); }, true);
    } catch (e) {
      this.disabled = false;
      toast(errMsg(e) || 'Không lưu được phiếu.');
    }
  }

  noi();
}

async function scrXkNbView(name) {
  xktCss();
  frame('Phiếu xuất dùng nội bộ', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.xuat_noi_bo.chi_tiet', { name: name }); }
  catch (e) { return frame('Phiếu xuất dùng nội bộ', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e) || 'Không mở được phiếu này. Lùi lại rồi thử lại.') + '</div></div>'); }
  var nut = '';
  if (d.docstatus === 0 && !d.vgb_huy) {
    if (d.duoc_duyet) nut += '<button class="vxb" id="nbghi">Ghi sổ phiếu này</button>';
    if (d.la_cua_toi || d.duoc_duyet) nut += '<button class="vxb o" id="nbbo" style="color:#b42318;border-color:#fda29b">Bỏ phiếu này</button>';
    if (!d.duoc_duyet) {
      nut += '<div style="font-size:12px;color:#98a2b3;text-align:center;margin-top:10px">Phiếu đang chờ quản lý kho ghi sổ.</div>';
    }
  }
  var body = frame('Phiếu xuất dùng nội bộ',
    '<div class="vxf">' +
    xktDauPhieu(d, (d.ten_muc_dich || d.muc_dich) + (d.tong_tien ? ' · ' + vxSo(d.tong_tien) + ' đ' : '')) +
    '<div class="vf"><div class="vfh"><span class="ic">🏬</span><b>Kho xuất</b></div><div style="font-size:15px;font-weight:600;padding:2px 0 8px">' + h(d.kho_xuat || '') + '</div>' +
    '<div class="vfh"><span class="ic">🏛️</span><b>Bộ phận chịu chi phí</b></div><div style="font-size:15px;font-weight:600;padding:2px 0 8px">' + h(d.bo_phan || 'chưa ghi') + '</div>' +
    (d.muc_dich === 'ccdc' ? '<div class="vfh"><span class="ic">🧮</span><b>Cách phân bổ</b></div><div style="font-size:15px;font-weight:600;padding:2px 0 8px">' +
      (d.so_ky_phan_bo ? 'Phân bổ ' + d.so_ky_phan_bo + ' tháng qua 242' : 'Phân bổ một lần vào chi phí') + '</div>' +
      (d.khoan_242 ? '<button type="button" class="vxb o" id="nbk242" style="margin:0 0 8px">Mở khoản ' + h(d.khoan_242) + ' trong Bảng kê 242</button>' : '') : '') +
    (d.ghi_chu ? '<div class="vfh"><span class="ic">📝</span><b>Ghi chú</b></div><div style="font-size:14px;padding:2px 0 8px">' + h(d.ghi_chu) + '</div>' : '') +
    '</div>' +
    (d.anh ? '<div class="vf"><div class="vfh"><span class="ic">📷</span><b>Ảnh</b></div><img src="' + h(d.anh) + '" style="width:100%;border-radius:12px;display:block;margin:4px 0 8px"></div>' : '') +
    '<div class="vxl">Hàng trong phiếu (' + d.dong.length + ' món)</div>' + xktDongXem(d.dong) +
    (d.tong_tien ? '<div style="text-align:right;font-weight:800;margin-top:4px">Giá trị: ' + vxSo(d.tong_tien) + ' đ</div>' : '') +
    xktVet(d) +
    (nut ? '<div class="xktnut">' + nut + '</div>' : '') + '</div>');

  var k242 = body.querySelector('#nbk242');
  if (k242) k242.onclick = function () { go(function () { return scrCp242(d.khoan_242); }); };
  var g = body.querySelector('#nbghi');
  if (g) g.onclick = async function () {
    if (!await xacNhan('Ghi sổ phiếu ' + d.name + '?\n\nTồn kho sẽ trừ thật và không hoàn lại được từ app.', 'Ghi sổ', 'Ghi sổ')) return;
    busy(true);
    try {
      await api('vagabond.xuat_noi_bo.ghi_so', { name: d.name });
      busy(false); toast('Đã ghi sổ ' + d.name);
      go(function () { return scrXkNbView(d.name); }, true);
    } catch (e) { busy(false); baoTin(errMsg(e) || 'Không ghi sổ được'); }
  };
  var bo = body.querySelector('#nbbo');
  if (bo) bo.onclick = async function () {
    if (!await xacNhan('Bỏ phiếu ' + d.name + '?\n\nPhiếu vẫn nằm nguyên trong hệ thống, chỉ không ghi sổ được nữa.', 'Bỏ phiếu', 'Bỏ')) return;
    busy(true);
    try {
      await api('vagabond.xuat_noi_bo.bo_phieu', { name: d.name, ly_do: 'Bỏ phiếu nháp sai' });
      busy(false); toast('Đã bỏ phiếu ' + d.name);
      go(scrXkNbList, true);
    } catch (e) { busy(false); baoTin(errMsg(e) || 'Không bỏ được phiếu'); }
  };
}

/* ==================================================================
   2. XUAT TRA LAI NHA CUNG CAP
   ================================================================== */

async function xktBootTra() {
  if (!XKT.bootTra) XKT.bootTra = await api('vagabond.tra_ncc.khoi_dong');
  return XKT.bootTra;
}

async function scrXkTraList() {
  xktCss();
  frame('Xuất trả nhà cung cấp', '<div class="emp"><div class="e1">⏳</div></div>');
  await xktBootTra();
  var loiDs = '';
  var ds = [];
  try { ds = (await api('vagabond.tra_ncc.ds_phieu', { gioi_han: 200 })) || []; } catch (e) { loiDs = errMsg(e) || 'Không đọc được danh sách phiếu.'; }
  var nccs = {};
  ds.forEach(function (x) { if (x.supplier) nccs[x.supplier] = x.supplier_name || x.supplier; });
  xktManDanhSach({
    tieuDe: 'Xuất trả nhà cung cấp',
    st: XKT.tra,
    ds: ds,
    loi: loiDs,
    moTa: 'Phiếu này vừa <b>giảm tồn kho</b> vừa <b>giảm công nợ phải trả</b>, nên kế toán không phải gõ bút toán tay để nắn lại.',
    tenPhieu: 'phiếu trả',
    nhoms: Object.keys(nccs).map(function (k) { return { k: k, ten: nccs[k], ic: '🏭' }; }),
    nhomTatCa: 'Mọi nhà cung cấp',
    nhomCua: function (x) { return x.supplier || ''; },
    tienCua: function (x) { return Math.abs(Number(x.grand_total || 0)); },
    timCua: function (x) { return [x.name, x.supplier_name, x.return_against, x.vgb_ly_do_tra, x.nguoi_tao].join(' '); },
    timNhac: 'Tìm số phiếu, nhà cung cấp, lý do...',
    rong: 'Chưa có phiếu trả hàng nào. Bấm nút + để lập phiếu.',
    row: function (x) {
      return xktTheRow(x, x.supplier_name || x.supplier || x.name,
        [x.name, x.posting_date, x.vgb_ly_do_tra, x.so_dong ? x.so_dong + ' món' : '', x.nguoi_tao].filter(Boolean).join(' · '),
        Math.abs(Number(x.grand_total || 0)));
    },
    xem: scrXkTraView,
    onFab: function () {
      XKT.tra.ncc = ''; XKT.tra.tenNcc = ''; XKT.tra.phieu = ''; XKT.tra.tenPhieu = ''; XKT.tra.lyDo = '';
      XKT.tra.ghiChu = ''; XKT.tra.anh = ''; XKT.tra.dong = [];
      go(scrXkTraNew);
    }
  });
}

/* Phiếu nhập đã có hoá đơn ghi sổ thì phiếu trả chưa giảm công nợ (v1172). */
function xktCauTraNo(hd) {
  return hd && hd.length
    ? 'Phiếu ghi sổ ngay, tồn kho giảm. Phiếu nhập này đã có hoá đơn ' + hd.join(', ') +
      ' nên công nợ chỉ giảm khi kế toán ghi sổ hoá đơn điều chỉnh của nhà cung cấp ở màn Đối chiếu hoá đơn mua.'
    : 'Phiếu ghi sổ ngay: tồn giảm, hoá đơn về sau chỉ tính phần hàng giữ lại.';
}

async function scrXkTraNew() {
  xktCss();
  frame('Lập phiếu trả hàng', '<div class="emp"><div class="e1">⏳</div></div>');
  var b = await xktBootTra();
  var st = XKT.tra;
  if (!b.ncc.length) {
    return frame('Lập phiếu trả hàng',
      '<div class="emp"><div class="e1">🏭</div><div class="e2">Không có nhà cung cấp nào có phiếu nhập trong 90 ngày qua, nên chưa trả hàng theo phiếu nào được.</div></div>');
  }
  var nccItems = b.ncc.map(function (n) { return { value: n.ma, label: n.ten, phu: n.ma, icon: '🏭' }; });
  var lyDos = (b.ly_do || []).map(function (l) { return { k: l, ten: l }; });
  var dsPhieu = [];

  function ve() {
    var co = st.dong.filter(function (d) { return Number(d.sl) > 0; });
    return '<div class="vxf">' +
      xktOChon('trncc', '🏭', 'Nhà cung cấp', st.ncc ? { ten: st.tenNcc || st.ncc, phu: st.ncc, ic: '🏭' } : null,
        { batBuoc: 1, nhac: 'Chạm để tìm nhà cung cấp' }) +
      /* Phai chon phieu nhap goc, khong phai de cho kho. Tra hang ma khong
         neo vao phieu nao thi ERPNext khong biet hoan gia nao: mot ma bot
         mua thang truoc 80 nghin mot ky, thang nay 95 nghin. */
      xktOChon('trphieu', '📄', 'Phiếu nhập gốc', st.phieu ? { ten: st.phieu, phu: st.tenPhieu, ic: '📄' } : null,
        { batBuoc: 1, nhac: st.ncc ? 'Chạm để chọn phiếu nhập' : 'Chọn nhà cung cấp trước', mo: 'Neo vào phiếu gốc thì máy hoàn đúng giá đã nhập của lô đó.' }) +
      xktOChip('trly', '❓', 'Lý do trả', lyDos, st.lyDo, { batBuoc: 1 }) +
      '<div class="vf" id="trdongO">' +
      '<div class="vfh"><span class="ic">📦</span><b>Hàng trả lại</b><span class="bat">Bắt buộc</span></div>' +
      '<div id="vxDong">' + (st.phieu
        ? xktDongHtml(st.dong, { khongBo: 1, rong: 'Phiếu này không còn món nào trả được.' })
        : '<div style="text-align:center;color:#98a2b3;padding:22px 0;font-size:14px">Chọn phiếu nhập gốc để máy hiện các món trả được.</div>') +
      '</div>' +
      (co.length ? '<div style="text-align:right;font-weight:800;margin-top:4px">Trả ' + co.length + ' món · ' + vxSo(xktTongDong(st.dong)) + ' đ</div>' : '') +
      '</div>' +
      xktOAnh('tranh', 'Ảnh hàng lỗi (không bắt buộc)', 'Chụp hoặc chọn ảnh hàng lỗi', 'Ảnh này để đối chiếu với nhà cung cấp', st.anh) +
      '<div class="vf"><div class="vfh"><span class="ic">📝</span><b>Ghi chú</b></div>' +
      '<input class="vfi" id="trgc" placeholder="Ví dụ: 2 bịch bột bị mốc góc" value="' + h(st.ghiChu) + '"></div>' +
      xktNutChinh('trluu', 'Lưu và ghi sổ phiếu trả', xktCauTraNo(st.hoaDon)) +
      '</div>';
  }

  var body = frame('Lập phiếu trả hàng', ve());

  async function napPhieu() {
    if (!st.ncc) return [];
    busy(true);
    try { dsPhieu = (await api('vagabond.tra_ncc.phieu_cua_ncc', { ncc: st.ncc })) || []; }
    catch (e) { dsPhieu = []; }
    busy(false);
    return dsPhieu;
  }

  async function chonPhieu(ten) {
    st.phieu = ten;
    var p = dsPhieu.filter(function (x) { return x.name === ten; })[0] || {};
    st.tenPhieu = [p.posting_date, p.so_dong ? p.so_dong + ' món' : '', p.grand_total ? vxSo(p.grand_total) + ' đ' : ''].filter(Boolean).join(' · ');
    st.dong = [];
    busy(true);
    try {
      var kq = await api('vagabond.tra_ncc.dong_cua_phieu', { phieu: st.phieu });
      /* Chi giu dong CON tra duoc. Bay ca dong con 0 chi lam nguoi ta go
         vao roi bi may tu chuyen ve 0. */
      st.hoaDon = kq.hoa_don || [];
      st.dong = (kq.dong || []).filter(function (d) { return d.con > 0; }).map(function (d) { d.sl = 0; return d; });
      busy(false);
    } catch (e) { busy(false); toast(errMsg(e) || 'Không đọc được phiếu nhập.'); }
    veLai();
  }

  function moSheetPhieu() {
    if (!st.ncc) { toast('Chọn nhà cung cấp trước.'); xktBaoThieu(body, [['trncc', 1]]); return; }
    var items = dsPhieu.map(function (p) {
      return { value: p.name, label: p.name, icon: '📄',
        phu: [p.posting_date, p.so_dong ? p.so_dong + ' món' : '', p.grand_total ? vxSo(p.grand_total) + ' đ' : '', p.set_warehouse].filter(Boolean).join(' · '),
        tim: p.posting_date };
    });
    if (!items.length) { toast('Nhà cung cấp này không có phiếu nhập nào trong 90 ngày.'); return; }
    xktSheetTim('Chọn phiếu nhập gốc', items, st.phieu, function (it) { chonPhieu(it.value); });
  }

  function noi() {
    xktNoiSuKien(body, st.dong, { khongBo: 1 }, function () {
      /* Cap nhat tong ngay khi go, khong ve lai ca man. */
      var el = body.querySelector('#trdongO');
      if (el) veLai();
    });
    xktNoiAnh(body, 'tranh', function (u) { st.anh = u; });
    body.querySelector('#trgc').oninput = function () { st.ghiChu = this.value; };
    body.querySelector('#trncc').onclick = function () {
      xktSheetTim('Chọn nhà cung cấp', nccItems, st.ncc, async function (it) {
        if (it.value !== st.ncc) { st.phieu = ''; st.tenPhieu = ''; st.dong = []; }
        st.ncc = it.value; st.tenNcc = it.label;
        await napPhieu();
        veLai();
        if (!st.phieu) moSheetPhieu();
      });
    };
    body.querySelector('#trphieu').onclick = moSheetPhieu;
    body.querySelector('#trluu').onclick = luu;
  }

  function veLai() {
    var vb = body.querySelector('.vxf'); if (vb) vb.outerHTML = ve();
    noi();
  }

  body.onclick = function (e) {
    var t = e.target.closest('[data-trly]');
    if (t) { st.lyDo = t.getAttribute('data-trly'); veLai(); }
  };

  async function luu() {
    var co = st.dong.filter(function (d) { return Number(d.sl) > 0; });
    if (xktBaoThieu(body, [['trncc', !st.ncc], ['trphieu', !st.phieu], ['trly', !st.lyDo], ['trdong', !co.length]])) {
      toast(!st.ncc ? 'Chưa chọn nhà cung cấp.' : (!st.phieu ? 'Chưa chọn phiếu nhập gốc.' : (!st.lyDo ? 'Chưa chọn lý do trả.' : 'Chưa nhập số lượng trả cho món nào.')));
      return;
    }
    var qua = st.dong.filter(function (d) { return Number(d.sl) > Number(d.con) + 1e-9; });
    if (qua.length) { toast('Có ' + qua.length + ' món trả nhiều hơn số còn trả được.'); return; }
    if (!await xacNhan('Trả ' + co.length + ' món về ' + (st.tenNcc || st.ncc) + '?\n\n' + xktCauTraNo(st.hoaDon), 'Ghi sổ phiếu trả', 'Ghi sổ')) return;
    this.disabled = true;
    try {
      var r = await api('vagabond.tra_ncc.luu', {
        phieu: st.phieu, ly_do: st.lyDo, ghi_chu: st.ghiChu, anh: st.anh,
        dong: JSON.stringify(co.map(function (d) { return { dong: d.dong, ma: d.ma, sl: Number(d.sl) }; }))
      });
      st.dong = []; st.anh = ''; st.ghiChu = '';
      toast('Đã ghi sổ phiếu trả ' + r.name);
      go(function () { return scrXkTraView(r.name); }, true);
    } catch (e) {
      this.disabled = false;
      baoTin(errMsg(e) || 'Không ghi sổ được phiếu trả.');
    }
  }

  noi();
  if (st.ncc && !dsPhieu.length) napPhieu();
}

async function scrXkTraView(name) {
  xktCss();
  frame('Phiếu trả hàng', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.tra_ncc.chi_tiet', { name: name }); }
  catch (e) { return frame('Phiếu trả hàng', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e) || 'Không mở được phiếu này. Lùi lại rồi thử lại.') + '</div></div>'); }
  frame('Phiếu trả hàng',
    '<div class="vxf">' +
    xktDauPhieu(d, (d.ten_ncc || d.ncc) + (d.tong_tien ? ' · ' + vxSo(d.tong_tien) + ' đ' : '')) +
    '<div class="vf">' +
    '<div class="vfh"><span class="ic">📄</span><b>Trả theo phiếu nhập</b></div><div style="font-size:15px;font-weight:600;padding:2px 0 8px">' + h(d.phieu_goc || 'chưa neo') + '</div>' +
    ((d.hoa_don || []).length ? '<div style="font-size:14px;color:#b45309;padding:0 0 8px;line-height:1.45">' + h(xktCauTraNo(d.hoa_don).replace('Phiếu ghi sổ ngay, tồn kho giảm. ', '')) + '</div>' : '') +
    '<div class="vfh"><span class="ic">❓</span><b>Lý do trả</b></div><div style="font-size:15px;font-weight:600;padding:2px 0 8px">' + h(d.ly_do || 'chưa ghi') + '</div>' +
    (d.ghi_chu ? '<div class="vfh"><span class="ic">📝</span><b>Ghi chú</b></div><div style="font-size:14px;padding:2px 0 8px">' + h(d.ghi_chu) + '</div>' : '') +
    '</div>' +
    (d.anh ? '<div class="vf"><div class="vfh"><span class="ic">📷</span><b>Ảnh hàng lỗi</b></div><img src="' + h(d.anh) + '" style="width:100%;border-radius:12px;display:block;margin:4px 0 8px"></div>' : '') +
    '<div class="vxl">Hàng trả lại (' + d.dong.length + ' món)</div>' + xktDongXem(d.dong) +
    (d.tong_tien ? '<div style="text-align:right;font-weight:800;margin-top:4px">Giá trị: ' + vxSo(d.tong_tien) + ' đ</div>' : '') +
    xktVet(d) +
    '<div style="font-size:12px;color:#98a2b3;text-align:center;margin-top:8px">Công nợ phải trả nhà cung cấp đã giảm đúng số này.</div></div>');
}

/* ==================================================================
   3. XAC NHAN NHAN HANG DIEU CHUYEN (anh Viet chot phuong an A 02/09/2026)
   ==================================================================

   MAN NAY KHONG DUNG TOI SO KHO. Day la cho de hieu nham nhat, nen noi ro
   ngay tren man hinh chu khong chi trong ma nguon.

   Bam "nhan 8 tren 10" KHONG lam ton kho bep giam di 2. So kho van ghi day
   du 10 nhu phieu dieu chuyen da ghi. Man nay ghi lai MOT LOI KHAI: nguoi
   nhan noi rang ho chi thay 8. Lech do co the do kho xuat soan thieu, mat
   tren duong di, hoac nguoi nhan dem sot - ba nguyen nhan ghi vao ba cho
   khac nhau trong so ke toan, ma may khong biet la cai nao.

   Nen may chi ghi lai roi treo thanh viec cho thu kho doi chieu. Xem doan
   dai o dau vagabond/nhan_dieu_chuyen.py. */

var NDC = { phieu: '', dong: [], ghiChu: '' };

async function scrNhanDcXacNhan(phieu) {
  vgbCss();
  frame('Xác nhận nhận hàng', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.nhan_dieu_chuyen.dong_de_nhan', { phieu: phieu }); }
  catch (e) {
    return frame('Xác nhận nhận hàng',
      '<div class="emp"><div class="e1">⚠️</div><div>' +
      h(errMsg(e) || 'Không mở được phiếu') + '</div></div>');
  }
  if (d.da_xac_nhan) {
    return frame('Xác nhận nhận hàng',
      '<div class="vxf"><div class="vxr"><div class="t"><b>' + h(d.phieu) + '</b>' +
      '<i>' + h(d.kho_xuat) + ' → ' + h(d.kho_nhan) + '</i></div>' +
      '<span class="vxtag d">' + h(d.da_xac_nhan) + '</span></div>' +
      '<div style="font-size:12.5px;color:#98a2b3;line-height:1.7;margin-top:12px">' +
      'Phiếu này đã được ' + h(d.nhan_boi || 'người khác') + ' xác nhận' +
      (d.nhan_luc ? ' lúc ' + h(d.nhan_luc) : '') + '. Khai sai thì báo thủ kho, ' +
      'đừng xác nhận đè lên.' +
      (d.nhan_ghi_chu ? '<br><br>Ghi chú: ' + h(d.nhan_ghi_chu) : '') + '</div></div>');
  }

  NDC.phieu = d.phieu;
  NDC.dong = (d.dong || []).map(function (x) { return { ma: x.ma, ten: x.ten, dvt: x.dvt, giao: x.giao, nhan: x.giao }; });
  NDC.ghiChu = '';

  function rowsHtml() {
    var s = '';
    for (var i = 0; i < NDC.dong.length; i++) {
      var x = NDC.dong[i];
      var lech = Number(x.giao) - Number(x.nhan);
      s += '<div class="vxr"><div class="t"><b>' + h(x.ten || x.ma) + '</b>' +
        '<i>' + h(x.ma) + ' · kho giao ' + vxSo(x.giao) + ' ' + h(x.dvt || '') +
        (Math.abs(lech) > 0.0001
          ? ' · <b style="color:' + (lech > 0 ? '#b91c1c' : '#b45309') + '">' +
            (lech > 0 ? 'thiếu ' : 'thừa ') + vxSo(Math.abs(lech)) + '</b>'
          : '') + '</i></div>' +
        '<input class="vxq" type="text" data-oso="1" inputmode="decimal" min="0" step="any" ' +
        'value="' + x.nhan + '" data-nsl="' + i + '"></div>';
    }
    return s;
  }

  var body = frame('Xác nhận nhận hàng',
    '<div class="vxf">' +
    '<div class="vxr"><div class="t"><b>' + h(d.phieu) + '</b>' +
    '<i>' + h(d.ngay) + ' · ' + h(d.kho_xuat) + ' → ' + h(d.kho_nhan) + '</i></div></div>' +

    /* Cau nay la phan quan trong nhat cua ca man. Bo di la nguoi nhan tuong
       bam vao day thi ton kho tu nan lai, va se khong bao ai nua. */
    '<div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:10px;' +
    'padding:11px 13px;margin:12px 0;font-size:12.5px;color:#1e40af;line-height:1.6">' +
    'ℹ️ Số kho giao đã vào sổ kho của bạn. Gõ số bạn đếm được thật: nếu <b>thiếu</b>, máy ' +
    'tự lập phiếu trả phần thiếu về lại kho đi và báo nhóm Zalo bên đó kiểm lại; bạn không phải ' +
    'làm gì thêm. Thừa thì chỉ ghi lại để thủ kho đối chiếu.</div>' +

    '<div class="vxl">Số bạn đếm được (máy điền sẵn theo số kho giao)</div>' +
    '<div id="ndcDong">' + rowsHtml() + '</div>' +

    '<div class="vf" style="margin-top:12px">' +
    '<div class="vfh"><span class="ic">📝</span><b>Ghi chú</b></div>' +
    '<input class="vfi" id="ndcGc" placeholder="Ví dụ: thùng bị rách một góc khi nhận">' +
    '</div>' +

    '<button class="vxb" id="ndcGui">Xác nhận đã nhận</button>' +
    '<div style="font-size:12px;color:#98a2b3;text-align:center;margin-top:10px">' +
    'Đúng đủ thì bấm luôn, không phải sửa gì. Chỉ sửa dòng nào thực sự lệch.</div></div>');

  function noi() {
    var qs = body.querySelectorAll('[data-nsl]');
    for (var i = 0; i < qs.length; i++) {
      qs[i].onchange = function () {
        var k = +this.dataset.nsl;
        var v = Number(this.value || 0);
        if (v < 0) { v = 0; this.value = 0; }
        NDC.dong[k].nhan = v;
        var o = body.querySelector('#ndcDong');
        if (o) { o.innerHTML = rowsHtml(); noi(); }
      };
    }
  }
  noi();

  body.querySelector('#ndcGc').onchange = function () { NDC.ghiChu = this.value; };

  body.querySelector('#ndcGui').onclick = async function () {
    var lech = NDC.dong.filter(function (x) {
      return Math.abs(Number(x.giao) - Number(x.nhan)) > 0.0001;
    });
    var cau = lech.length
      ? 'Bạn khai NHẬN THIẾU ở ' + lech.length + ' món.\n\nMáy sẽ lập phiếu trả phần thiếu ' +
        'về lại kho đi và báo bên đó kiểm lại. Phần thừa (nếu có) chỉ ghi lại cho thủ kho.'
      : 'Bạn khai ĐÃ NHẬN ĐỦ toàn bộ phiếu này.';
    if (!await xacNhan(cau, 'Xác nhận nhận hàng', 'Xác nhận')) return;
    this.disabled = true;
    try {
      var r = await api('vagabond.nhan_dieu_chuyen.xac_nhan', {
        phieu: NDC.phieu, ghi_chu: NDC.ghiChu,
        dong: JSON.stringify(NDC.dong.map(function (x) { return { ma: x.ma, nhan: x.nhan }; }))
      });
      /* v639: phan thieu da tu tra ve kho di; tra hong thi noi ro la treo viec cho thu kho. */
      var cau = r.trang_thai + (r.cau_lech ? ': ' + r.cau_lech : '');
      if (r.phieu_tra) cau += '. ' + r.cau_tra + ', đã báo bên đó kiểm lại.';
      if (r.phieu_tra && r.con_thua) cau += ' Phần thừa (' + r.con_thua + ') vẫn chờ thủ kho đối chiếu.';
      else if (r.loi_tra) cau += '. Chưa lập được phiếu trả phần thiếu (' + r.loi_tra + '), đã treo việc cho thủ kho đối chiếu.';
      toast(cau, r.phieu_tra || r.loi_tra ? 9000 : 5000);
      go(scrHangVeKho, true);
    } catch (e) {
      this.disabled = false;
      baoTin(errMsg(e) || 'Không xác nhận được.');
    }
  };
}

/* ================= v838 Thiết bị và bảo trì (anh Việt chọn hướng B 16/12/2026) =================

   Sổ tủ đông, tủ mát, máy lạnh của Kho: mỗi máy một dòng, nhật ký Vệ sinh (ảnh trước, ảnh
   sau), Báo hỏng (mọi nhân viên, quét tem QR trên máy), Đã sửa (chi phí, đề nghị chi trả thợ).
   Hạn vệ sinh và trạng thái máy do máy chủ tính từ nhật ký (bao_tri.trang_thai_may), màn chỉ
   vẽ. Máy chủ: vagabond/bao_tri.py. Bản nháp khai máy, ghi nhật ký: sdKhai ở 48-ban-soan-do.js.
   Mở thẳng một máy từ tem QR hay tin Zalo: /thiet-bi-va-bao-tri?mo=<mã máy>. */

var TBI = { cai: null, ds: null, tt: 'can_lam', diem: '', loai: '', nhom: '', han: '', tim: '', d: null, f: null, g: null, luot: 0 };
var tbiKhoiPhuc = null, tbiGhiKhoiPhuc = null;
var TBI_NUT = 'min-height:48px;font-size:15px;margin:0';
var TBI_IC = { 'Tủ đông': '🧊', 'Tủ mát': '🧊', 'Máy lạnh': '❄️', 'Dàn nóng': '☀️', 'Khác': '🔧' };
/* (17/12/2026) Nhóm máy để lọc: tủ lạnh, lò nướng, máy bếp, pha chế, dụng cụ làm bánh. Danh sách nhóm và loại
   trong từng nhóm do máy chủ trả (cai_dat.nhom), Kho thêm loại ở Cài đặt bảo trì. */
var TBI_IC_NHOM = { 'Tủ lạnh, tủ đông': '🧊', 'Máy lạnh': '❄️', 'Lò nướng': '🔥', 'Máy bếp': '⚙️', 'Pha chế': '☕', 'Dụng cụ làm bánh': '🥣', 'Thiết bị văn phòng': '📷', 'Xe giao hàng': '🛵', 'Khác': '🔧' };
var TBI_NHOM_XE = 'Xe giao hàng';
function tbiNhomCua(loai, cai) {
  var ra = '';
  ((cai && cai.nhom) || []).forEach(function (n) { if (!ra && (n.loai || []).indexOf(loai) >= 0) ra = n.ten; });
  return ra || 'Khác';
}
/* Nhóm của MỘT máy: nhóm máy chủ đã lưu trên máy là nguồn; chỉ suy từ loại khi bản ghi cũ thiếu nhóm.
   Cài đặt giữ trong ngày nên loại mới vừa thêm chưa có trong cai.nhom (Codex #846). THUẦN. */
function tbiNhomMay(x, cai) { return (x && x.nhom) || tbiNhomCua(x && x.loai, cai); }
/* Chip trạng thái trên từng dòng (2b điều 3): đỏ cần xử, vàng sắp tới, xanh đúng hạn, xám. */
var TBI_TT = [['can_lam', 'Cần làm'], ['Đang hỏng', 'Đang hỏng'], ['Chờ chụp tem', 'Chờ chụp tem'], ['Quá hạn', 'Quá hạn'], ['Sắp tới hạn', 'Sắp tới hạn'],
  ['Đúng hạn', 'Đúng hạn'], ['Không nhắc lịch', 'Không nhắc'], ['Ngưng dùng', 'Ngưng dùng']];
var TBI_CAN = ['Đang hỏng', 'Chờ chụp tem', 'Quá hạn', 'Sắp tới hạn'];

/* Mã máy mở thẳng từ tem QR, tin Zalo. Chỉ nhận đúng đường của màn này (cùng cách tdMoTuDiaChi). */
function tbiMoTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/thiet-bi-va-bao-tri') return '';
  var mo = '';
  try { mo = new URLSearchParams(String(tim || '')).get('mo') || ''; } catch (e) { return ''; }
  mo = String(mo).trim();
  return /^[A-Za-z0-9-]{3,40}$/.test(mo) ? mo : '';
}
var TBI_MO = '';
try { TBI_MO = tbiMoTuDiaChi(location.search, location.pathname); } catch (eTbiMo) { TBI_MO = ''; }

/* Lọc theo các hàng chip. THUẦN (ca kiểm gọi thẳng). */
function tbiKhop(x, loc, homNay) {
  if (!locQua(loc.tt, function (k) { return k === 'can_lam' ? TBI_CAN.indexOf(x.tt) >= 0 : x.tt === k; })) return false;
  if (!locKhop(loc.diem, x.diem)) return false;
  if (loc.loai && x.loai !== loc.loai) return false;
  if (!locKhop(loc.nhom, x.nhom || 'Khác')) return false;
  if (loc.han && !(x.han && dsTrongKhoangToi(x.han, loc.han, homNay))) return false;
  if (loc.tim && !vgbKhop([x.ten_may, x.ten_diem, x.cho_dat, x.name, x.hang, x.model, x.ma_hang, x.don_mua], String(loc.tim).toLowerCase())) return false;
  return true;
}
/* Đếm chip trạng thái trên cả sổ theo các bộ lọc khác (không đếm trên dòng đang hiện). THUẦN. */
function tbiDem(ds, loc, homNay) {
  var dem = { tat_ca: 0, can_lam: 0 };
  (ds || []).forEach(function (x) {
    if (!tbiKhop(x, Object.assign({}, loc, { tt: '' }), homNay)) return;
    dem.tat_ca++;
    dem[x.tt] = (dem[x.tt] || 0) + 1;
    if (TBI_CAN.indexOf(x.tt) >= 0) dem.can_lam++;
  });
  return dem;
}
/* Thứ tự dòng: hỏng, trễ nhiều, sắp tới gần, rồi đúng hạn, không nhắc, ngưng. THUẦN. */
function tbiXep(a, b) {
  var hang = { 'Đang hỏng': 0, 'Chờ chụp tem': 0.5, 'Quá hạn': 1, 'Sắp tới hạn': 2, 'Đúng hạn': 3, 'Không nhắc lịch': 4, 'Ngưng dùng': 5 };
  var d = (hang[a.tt] == null ? 9 : hang[a.tt]) - (hang[b.tt] == null ? 9 : hang[b.tt]);
  if (d) return d;
  var ca = a.con_ngay == null ? 99999 : a.con_ngay, cb = b.con_ngay == null ? 99999 : b.con_ngay;
  return ca - cb || String(a.ten_may).localeCompare(String(b.ten_may));
}

function tbiDau(moi) {
  if (moi) TBI.luot = (TBI.luot || 0) + 1;
  return { l: TBI.luot || 0, top: S.stack[S.stack.length - 1], n: S.stack.length };
}
function tbiConDung(d) {
  return !!d && d.l === (TBI.luot || 0) && S.stack[S.stack.length - 1] === d.top && S.stack.length === d.n;
}
function tbiAnh(x, co) {
  co = co || 52;
  return x && x.anh ? '<img src="' + h(x.anh) + '" loading="lazy" alt="" style="flex:none;width:' + co + 'px;height:' + co + 'px;object-fit:cover;border-radius:12px;border:1px solid #e5e7eb">'
    : '<div style="flex:none;width:' + co + 'px;height:' + co + 'px;border-radius:12px;background:#eef6fb;display:flex;align-items:center;justify-content:center;font-size:' + Math.round(co / 2) + 'px">' + (TBI_IC[x && x.loai] || TBI_IC_NHOM[x && x.nhom] || '🔧') + '</div>';
}
/* Chữ chip đậm hơn màu .st chung để đủ tương phản 4.5 trên nền nhạt (đo bằng chup.cjs). */
var TBI_CHU = { r: '#a1201a', w: '#7a3306', g: '#05603a', n: '#344054' };
function tbiChipChu(mau, chu) { return '<div class="st ' + h(mau || 'n') + '" style="font-size:13px;flex:none;color:' + (TBI_CHU[mau] || TBI_CHU.n) + '">' + h(chu) + '</div>'; }
function tbiChip(x) { return tbiChipChu(x.mau || 'n', x.tt); }
function tbiTrang(e) {
  return '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div>' +
    '<button class="btn gh" id="tbiLai" style="' + TBI_NUT + ';margin-top:12px">Thử lại</button></div>';
}

async function tbiCai() {
  /* Giữ cài đặt trong ngày; app để mở qua đêm thì đọc lại (Codex #804: ngày mặc định cũ). */
  if (!TBI.cai || TBI.caiNgay !== today()) { TBI.cai = await api('vagabond.bao_tri.cai_dat', {}); TBI.caiNgay = today(); }
  return TBI.cai;
}
/* Đọc lại cài đặt ngay (bỏ bản giữ trong ngày): bộ phận khai thêm ở Nhân sự, loại máy mới vừa lưu
   phải hiện ngay mà không tải lại app (Codex #846). Lỗi mạng thì giữ bản cũ. */
async function tbiCaiMoi() {
  try { TBI.cai = await api('vagabond.bao_tri.cai_dat', {}); TBI.caiNgay = today(); } catch (e) { if (!TBI.cai) throw e; }
  return TBI.cai;
}
/* Hôm nay cho ô ngày và lần ghi mới: ngày muộn hơn giữa máy và lần đọc cài đặt, nên app để mở
   qua đêm không giữ ngày hôm trước (Codex #804). Máy chủ vẫn chặn ngày tương lai, quá 30 ngày. */
function tbiHomNay() {
  var t = today(), c = (TBI.cai && TBI.cai.hom_nay) || '';
  return c > t ? c : t;
}

/* ---------------- danh sách ---------------- */
async function scrTbi() {
  /* Chốt chung của app (#793) cùng chốt riêng của màn: lời đáp muộn không vẽ đè màn mới. */
  var dau = tbiDau(true), con = vgbManNay(scrTbi), kq;
  if (TBI_MO) { var mo = TBI_MO; TBI_MO = ''; tbiMo(mo); }
  frame('Thiết bị và bảo trì', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang đọc sổ thiết bị...</div></div>');
  try {
    await tbiCai();
    kq = await api('vagabond.bao_tri.danh_sach', {});
  } catch (e) {
    if (!tbiConDung(dau) || !con()) return;
    var bl = frame('Thiết bị và bảo trì', tbiTrang(e));
    var nl = bl.querySelector('#tbiLai'); if (nl) nl.onclick = function () { go(scrTbi, true); };
    return;
  }
  if (!tbiConDung(dau) || !con()) return;
  TBI.ds = kq.ds || [];
  var hn = kq.hom_nay || today(), loc = { tt: TBI.tt, diem: TBI.diem, nhom: TBI.nhom, han: TBI.han, tim: TBI.tim };
  var demTt = tbiDem(TBI.ds, loc, hn);
  var nen = TBI.ds.filter(function (x) { return tbiKhop(x, Object.assign({}, loc, { diem: '' }), hn); });
  var nenNhom = TBI.ds.filter(function (x) { return tbiKhop(x, Object.assign({}, loc, { nhom: '' }), hn); });
  var nenHan = TBI.ds.filter(function (x) { return tbiKhop(x, Object.assign({}, loc, { han: '' }), hn); });
  var demDiem = dsDemTheo(nen, function (x) { return x.diem; });
  var demNhom = dsDemTheo(nenNhom, function (x) { return x.nhom || 'Khác'; });
  var demHan = dsDemKhoangToi(nenHan.map(function (x) { return { ngay: x.han }; }), hn);
  var cc = { ma: 'tbi',
    chang: { nhieu: 1, ds: TBI_TT.map(function (c) { return { k: c[0], ten: c[1] }; }), dem: demTt, chon: TBI.tt || '', tatCa: 'Tất cả' },
    ho: [{ k: 'diem', nhieu: 1, ds: (TBI.cai.diem || []).map(function (d) { return { k: d.ma, ten: dsNhanGon(d.ten) }; }), dem: demDiem, chon: TBI.diem, tatCa: 'Mọi điểm' },
      { k: 'nhom', nhieu: 1, ds: (TBI.cai.nhom || []).map(function (n) { return { k: n.ten, ten: n.ten }; }), dem: demNhom, chon: TBI.nhom, tatCa: 'Mọi nhóm máy', mau: '#0f766e' },
      { k: 'han', ds: dsKhoangToi().map(function (x) { return { k: x.k, ten: x.k === 'da_qua' ? 'Hạn đã qua' : 'Hạn ' + x.ten.toLowerCase() }; }), dem: demHan, chon: TBI.han, tatCa: 'Mọi hạn', mau: '#b45309' }],
    tim: { gt: TBI.tim, goiY: 'Tìm mã TB, tên máy, hãng, model' } };
  var hien = TBI.ds.filter(function (x) { return tbiKhop(x, loc, hn); }).sort(tbiXep);
  var coLoc = (TBI.tt && TBI.tt !== 'can_lam') || TBI.diem || TBI.nhom || TBI.han || TBI.tim;
  var body = '';
  if (!TBI.cai.nhac_bat) {
    body += '<div class="card" style="padding:10px 13px;font-size:13px;line-height:1.5;color:#92400e;background:#fffbeb;border:1px solid #fde68a">' +
      'Nhắc Zalo và Việc cần làm đang tắt. Khai đủ máy rồi nhờ giám đốc bật việc Vệ sinh, sửa tủ đông, tủ mát, máy lạnh ở Cài đặt tự động hoá.</div>';
  }
  body += dsCongCu(cc);
  if (hien.length) {
    body += '<div class="lst">' + hien.map(function (x) {
      var phu = x.tt === 'Đang hỏng' ? 'báo hỏng ' + dxmNgay(x.hong_luc) : x.cau_han + (x.han && x.tt !== 'Chờ chụp tem' ? ' (hạn ' + dxmNgay(x.han) + ')' : '');
      return '<div class="li" data-tbimo="' + h(x.name) + '" role="button" tabindex="0" data-phim="1" style="min-height:56px;cursor:pointer;gap:12px">' + tbiAnh(x) +
        '<div class="lt" style="flex:1;min-width:0"><div class="l1">' + h(x.ten_may) + '</div>' +
        '<div class="l2" style="font-size:13px;color:#4b5563"><b style="color:#1f2937">' + h(x.name) + '</b>' + (x.ten_diem ? ' · ' + h(x.ten_diem) : '') + (x.cho_dat ? ' · ' + h(x.cho_dat) : '') + '</div>' +
        '<div class="l2" style="font-size:13px;color:#4b5563">' + h(phu) + '</div>' +
        (x.hay_hong ? '<div class="l2" style="font-size:13px;color:#a1201a;font-weight:700">Hỏng ' + x.lan_hong_90 + ' lần trong 90 ngày</div>' : '') + '</div>' +
        '<div style="display:flex;flex-direction:column;gap:5px;align-items:flex-end">' + tbiChip(x) + (x.hay_hong ? tbiChipChu('r', 'Hay hỏng') : '') + '</div></div>';
    }).join('') + '</div>';
  } else if (!TBI.ds.length) {
    body += '<div class="emp"><div class="e1">🧊</div><div class="e2">' + (TBI.cai.sua
      ? 'Chưa khai máy nào. Bấm Thêm máy ở dưới, khai từng tủ đông, tủ mát, máy lạnh một lần.'
      : 'Chưa khai máy nào. Kho hoặc quản lý cửa hàng khai máy ở màn này.') + '</div></div>';
  } else {
    body += '<div class="emp"><div class="e1">✅</div><div class="e2">' + (coLoc
      ? 'Không có máy khớp bộ lọc. Bấm Tất cả, Mọi điểm, Mọi nhóm máy, Mọi hạn hoặc xoá ô tìm.'
      : 'Không máy nào cần làm. Bấm Tất cả để xem cả sổ.') + '</div></div>';
  }
  var b = frame('Thiết bị và bảo trì', body, TBI.cai.sua ? { footer: '<button class="btn" id="tbiThem" style="margin:0">＋ Thêm máy</button>' } : {});
  b.onclick = function (e) { var m = e.target.closest('[data-tbimo]'); if (m) tbiMo(m.getAttribute('data-tbimo')); };
  var nt = document.getElementById('tbiThem'); if (nt) nt.onclick = function () { tbiMoForm(null); };
  dsCongCuNoi(b, cc, function (k, v) {
    if (k === 'chang') TBI.tt = v || '';
    if (k === 'diem') TBI.diem = v || '';
    if (k === 'nhom') TBI.nhom = v || '';
    if (k === 'han') TBI.han = v || '';
    if (k === 'tim') TBI.tim = v || '';
    go(scrTbi, true);
  });
}

/* ---------------- chi tiết một máy ---------------- */
async function tbiMo(name) {
  var dau = tbiDau(true);
  busy(1);
  try { await tbiCai(); var r = await api('vagabond.bao_tri.chi_tiet', { name: name }); busy(0); }
  catch (e) { return tsCuaToi(name, e, dau); }
  if (!tbiConDung(dau)) return;
  TBI.d = r;
  go(scrTbiCt);
}
/* Codex #1379: tài khoản web không mở được sổ máy. Bấm máy của chính mình ở hồ sơ, hay quét tem QR, thì mở phần của
   mình: máy chờ nhận vào màn Nhận tài sản, máy đã nhận thì xem lại biên bản. Không phải máy của mình thì báo lỗi gốc. */
async function tsCuaToi(name, loi, dau) {
  var kq = null;
  try { kq = await api('vagabond.tai_san_ban_giao.cua_toi', {}); } catch (e) { }
  busy(0);
  if (!tbiConDung(dau)) return;
  var tim = function (ds) { return ((kq && kq.xem_may === 0 && ds) || []).filter(function (x) { return x.may === name; })[0]; };
  var cho = tim(kq && kq.cho_nhan), cu = tim(kq && kq.dang_giu) || tim(kq && kq.da_tra);
  if (cho) return tsMoNhan({ ma: cho.ma }, null);
  if (!cu || !cu.nhan_luc) return toast(errMsg(loi), 6000);
  sheet(cu.ten_may, [{ value: 'bb', label: 'Xem biên bản bàn giao', phu: 'Nhận ' + tsNgay(cu.nhan_luc), icon: '📄' }].concat((cu.huong_dan || []).map(function (x, i) {
    return { value: i, label: x.ten, phu: [x.khi, (x.buoc || []).length + ' bước'].filter(Boolean).join(' · '), icon: '📘' };
  })), '', function (it) { if (it.value === 'bb') return tsBienBan(cu.ma); hdmMo({ hd: cu.huong_dan, i: it.value }); });
}

/* Lưu xong mà người dùng đã rời form (Back trên mạng chậm, Codex #804): không vẽ đè, không xoá
   form khác. Chỉ báo đã lưu; đang đứng ở chi tiết đúng máy đó thì vẽ lại chi tiết với số mới. */
function tbiLuuKhiDaRoi(r, cau) {
  toast(cau, 5000);
  if (r && S.stack[S.stack.length - 1] === scrTbiCt && TBI.d && TBI.d.name === r.name) { TBI.d = r; go(scrTbiCt, true); }
}

function tbiCauHan(d) {
  if (d.tt === 'Đang hỏng') return '<b>Đang hỏng từ ' + h(dxmNgay(d.hong_luc)) + '.</b> Kho gọi thợ, sửa xong bấm Đã sửa.';
  if (d.tt === 'Chờ chụp tem') return '<b>Máy mới về từ phiếu nhập.</b> Chụp tem, chọn điểm đặt và bộ phận dùng là đủ hồ sơ. Máy không có tem thì chụp mặt sau máy.';
  if (d.tt === 'Ngưng dùng' && d.ngung_theo) return 'Hệ thống tự ngưng vì phiếu ' + h(d.ngung_theo) + ' huỷ hoặc trả nhà cung cấp.';
  if (d.tt === 'Ngưng dùng') return 'Máy đã ngưng dùng, không nhắc vệ sinh.';
  if (d.xe) return (d.tt === 'Quá hạn' ? '<b>' + h(d.cau_han) + '.</b> ' : h(d.cau_han || 'Chưa có mục nào tới hạn') + '. ') + (d.xe.cua_toi ? 'Làm xong khai ở Chi phí xăng xe - sửa xe.' : 'Máy nhắc riêng người đang giữ xe.');
  if (!d.han) return 'Máy không nhắc lịch vệ sinh (chu kỳ 0 ngày). Mở Sửa máy để đặt chu kỳ.';
  var tu = d.moc ? ' (mốc ' + dxmNgay(d.moc) + ' + ' + d.chu_ky_ngay + ' ngày)' : '';
  if (d.tt === 'Quá hạn') return '<b>Quá hạn vệ sinh ' + (-d.con_ngay) + ' ngày.</b> Hạn là ' + h(dmy(d.han)) + tu + '.';
  return 'Hạn vệ sinh ' + h(dmy(d.han)) + tu + ', ' + h(d.cau_han) + '.';
}

/* Các bước vệ sinh: máy chủ gửi kèm chi tiết máy (d.buoc); máy cũ chưa có thì theo loại, rồi theo nhóm. THUẦN. */
function tbiBuoc(d) {
  var c = TBI.cai || {};
  var ra = (d.buoc && d.buoc.length) ? d.buoc : ((c.buoc || {})[d.loai] || (c.buoc_nhom || {})[tbiNhomMay(d, c)]);
  return (ra && ra.length) ? ra : ['Lau sạch bề mặt, kiểm dây điện, ổ cắm, ghi chỗ cần sửa.'];
}

/* Bảo hành: còn hay hết so với hôm nay. THUẦN theo ngày truyền vào. */
function tbiBaoHanh(d, homNay) {
  if (!d || !d.bao_hanh_toi) return null;
  var hn = homNay || tbiHomNay(), con = String(d.bao_hanh_toi) >= hn;
  return { con: con, cau: (con ? 'Còn bảo hành tới ' : 'Hết bảo hành từ ') + dmy(d.bao_hanh_toi) };
}

/* (anh Việt 17/12/2026) Ô Báo máy hỏng trong Kiểm kê: chọn máy bằng hộp có tìm, có ảnh, rồi vào đúng form
   Báo hỏng. Máy ở điểm đang chấm công xếp lên đầu. Không có đường ghi mới. */
async function tbiBaoHongNhanh() {
  var dau = tbiDau(true), kq;
  busy(1);
  try { await tbiCai(); kq = await api('vagabond.bao_tri.danh_sach', {}); busy(0); }
  catch (e) { busy(0); if (tbiConDung(dau)) toast(errMsg(e), 6000); return; }
  if (!tbiConDung(dau)) return;
  var ds = (kq.ds || []).filter(function (x) { return !x.ngung; });
  if (!ds.length) return toast('Chưa khai máy nào. Kho khai máy ở Kiểm kê > Thiết bị và bảo trì.', 5000);
  ds.sort(function (a, b) { return String(a.ten_diem || '').localeCompare(String(b.ten_diem || '')) || String(a.ten_may).localeCompare(String(b.ten_may)); });
  sheet('Máy nào bị hỏng?', ds.map(function (x) {
    return { value: x.name, label: x.ten_may, phu: x.ten_diem + (x.cho_dat ? ' · ' + x.cho_dat : '') + (x.tt === 'Đang hỏng' ? ' · đang báo hỏng' : ''),
      img: x.anh || '', icon: x.anh ? '' : (TBI_IC[x.loai] || TBI_IC_NHOM[x.nhom] || '🔧'), tim: [x.hang, x.model, x.loai, x.nhom].join(' ') };
  }), '', async function (it) {
    var d2 = tbiDau(true);
    busy(1);
    try { var r = await api('vagabond.bao_tri.chi_tiet', { name: it.value }); busy(0); }
    catch (e) { busy(0); if (tbiConDung(d2)) toast(errMsg(e), 6000); return; }
    if (!tbiConDung(d2)) return;
    TBI.d = r;
    tbiMoGhi('Báo hỏng');
  }, 'tim');
}

/* v926 (anh Việt 21/12/2026: "bấm vào máy không xem được số seri"): khung Thông tin máy luôn hiện đủ dòng,
   dòng chưa có ghi "chưa có" thay vì giấu, nên người xem biết là sổ còn thiếu chứ không phải màn hỏng.
   THUẦN: trả danh sách dòng { nhan, gt, mau, thieu } từ dữ liệu chi_tiet. */
function tbiDongThongTin(d, homNay) {
  d = d || {};
  var bh = tbiBaoHanh(d, homNay), xe = tbiNhomMay(d) === TBI_NHOM_XE;
  var gt = +d.gia_tri ? money(d.gia_tri) + ' đ' : '';
  return [
    { k: 'hang', nhan: 'Hãng', gt: d.hang || '' },
    { k: 'model', nhan: 'Model', gt: d.model || '' },
    { k: 'so_seri', nhan: xe ? 'Số khung' : 'Số seri', gt: d.so_seri || '' },
    xe ? { k: 'bien_so', nhan: 'Biển số', gt: d.bien_so || '' } : { k: 'cong_suat', nhan: 'Công suất', gt: d.cong_suat || '' },
    { k: 'bao_hanh_toi', nhan: 'Bảo hành', gt: bh ? bh.cau : '', mau: bh ? (bh.con ? '#05603a' : '#4b5563') : '' },
    { k: 'gia_tri', nhan: 'Giá trị', gt: gt && d.mua && d.mua.thue && !d.mua.gan_nhat ? gt + (d.mua.thue === 'KCT' ? ', không chịu thuế' : ', chưa gồm VAT ' + d.mua.thue) : gt }
  ].map(function (x) { x.thieu = !x.gt; return x; });
}
function tbiKhoiThongTin(d) {
  var dong = tbiDongThongTin(d), thieu = dong.filter(function (x) { return x.thieu; }).length;
  var b = '<div class="sec">Thông tin máy' + (thieu ? ' · thiếu ' + thieu + ' dòng' : '') + '</div>' +
    '<div class="card" style="padding:4px 13px 12px">' + dong.map(function (x, i) {
      return '<div style="display:flex;gap:10px;align-items:baseline;padding:9px 0;min-height:24px' + (i ? ';border-top:1px solid #f1f5f9' : '') + '">' +
        '<div style="flex:none;width:86px;font-size:13.5px;color:#4b5563">' + h(x.nhan) + '</div>' +
        '<div style="flex:1;min-width:0;font-size:14.5px;overflow-wrap:anywhere;' + (x.thieu ? 'color:#6b7280">chưa có' :
          'font-weight:700;color:' + (x.mau || '#111827') + '">' + h(x.gt)) + '</div></div>';
    }).join('');
  if (d.anh_tem) {
    b += '<a href="' + h(d.anh_tem) + '" target="_blank" rel="noopener" style="display:flex;gap:10px;align-items:center;min-height:48px;margin-top:4px;padding-top:8px;border-top:1px solid #f1f5f9;text-decoration:none;color:#1f2937">' +
      '<img src="' + h(d.anh_tem) + '" loading="lazy" alt="" style="width:48px;height:48px;object-fit:cover;border-radius:8px;border:1px solid #e5e7eb">' +
      '<div style="font-size:14px"><b>Ảnh tem</b><div style="font-size:13px;color:#4b5563">bấm để xem to, đọc lại số seri</div></div></a>';
  }
  if (thieu) {
    b += d.sua
      ? '<button class="btn gh" id="tbiBoSung" style="width:100%;margin-top:10px;' + TBI_NUT + '">' + (d.anh_tem ? 'Bổ sung thông tin' : 'Chụp tem để bổ sung') + '</button>' +
        '<div style="font-size:13px;color:#4b5563;margin-top:6px;line-height:1.45">' + (d.anh_tem ? 'Gõ thêm ô còn trống, hoặc chụp lại tem rõ hơn.' : 'Chụp tem nhãn sau máy, app tự điền hãng, model, số seri, công suất.') + '</div>'
      : '<div style="font-size:13px;color:#4b5563;margin-top:8px;line-height:1.45">Kho hoặc quản lý bổ sung ở nút Sửa máy (chụp tem nhãn sau máy).</div>';
  }
  return b + '</div>';
}

/* v1294 (anh Việt 23/12/2026: "lúc mà muốn mua lại đúng cái món đó thì làm sao"): mã hàng, nhà cung cấp, đơn mua của
   chính chiếc này; máy khai tay đã nối mã thì là lần mua gần nhất của mã, ghi rõ chữ gần nhất. THUẦN. */
function tbiKhoiMua(d) {
  var m = d.mua || {}, o = function (nhan, gt) { return gt ? '<div style="display:flex;gap:10px;padding:8px 0;border-top:1px solid #f1f5f9"><div style="flex:none;width:100px;font-size:13.5px;color:#4b5563">' + nhan + '</div><div style="flex:1;min-width:0;font-size:14.5px;font-weight:700;overflow-wrap:anywhere">' + gt + '</div></div>' : ''; };
  if (!m.ma_hang) {
    return d.sua ? '<div class="sec">Mua lại</div><div class="card" style="padding:12px 13px;font-size:14px;line-height:1.5;color:#4b5563"><div style="padding-bottom:10px">Chưa nối mã hàng nên chưa biết mua lại món nào.</div>' +
      '<button class="btn gh" id="tbiNoiMa" style="width:100%;margin-top:10px;' + TBI_NUT + '">Chọn mã hàng</button></div>' : '';
  }
  return '<div class="sec">Mua lại</div><div class="card" style="padding:4px 13px 12px"><div style="padding:9px 0"><b style="font-size:15px;overflow-wrap:anywhere">' + h(m.ten_hang) + '</b><div style="font-size:13px;color:#4b5563">Mã hàng ' + h(m.ma_hang) + '</div></div>' +
    o('Nhà cung cấp', h(m.ten_ncc || m.ncc)) + o(m.gan_nhat ? 'Mua gần nhất' : 'Đơn mua', h([m.don_mua, m.ngay ? dmy(m.ngay) : ''].filter(Boolean).join(' · '))) + o('Phiếu nhập', h(m.phieu_nhap)) +
    (m.don_mua && rndLaThuMua() ? '<button class="btn gh" id="tbiMoDon" style="width:100%;margin-top:8px;' + TBI_NUT + '">Mở đơn mua</button>' : '') +
    (d.sua && !m.phieu_nhap ? '<button class="btn gh" id="tbiNoiMa" style="width:100%;margin-top:8px;' + TBI_NUT + '">Đổi mã hàng</button>' : '') + '</div>';
}
async function tbiNoiMa(d) {
  var dau = tbiDau(false), ds;
  busy(1);
  try { ds = await api('vagabond.thiet_bi_mua.ds_ma_hang', {}); } catch (e) { return tbiConDung(dau) ? toast(errMsg(e), 6000) : null; } finally { busy(0); }
  if (!tbiConDung(dau)) return;
  if (!ds.length) return toast('Chưa có mã hàng nào thuộc loại thiết bị, máy móc.', 5000);
  sheet('Máy này là mã hàng nào?', ds.map(function (x) { return { value: x.ma, label: x.ten, phu: x.phu, tim: x.phu }; }), d.mua && d.mua.ma_hang, async function (it) {
    var d2 = tbiDau(false), r;
    busy(1);
    try { r = await api('vagabond.thiet_bi_mua.noi_ma', { name: d.name, ma_hang: it.value }); } catch (e) { return toast(errMsg(e), 6000); } finally { busy(0); }
    if (!tbiConDung(d2)) return tbiLuuKhiDaRoi(r, 'Đã nối mã hàng.');
    TBI.d = r; toast('Đã nối mã hàng ' + it.value + '.', 3500); scrTbiCt();
  }, 'tim');
}

/* v1344 (anh Việt 01/01/2027): ba khối của một xe trong chi tiết máy: hạn từng mục, xăng và chi phí, lịch sử gộp.
   Số liệu do máy chủ tính (so_xe.chi_tiet_xe), màn chỉ vẽ. */
function tbiDong2(nhan, gt, phu) {
  return '<div style="display:flex;gap:10px;align-items:baseline;padding:9px 0;border-top:1px solid #f1f5f9"><div style="flex:1;min-width:0;font-size:14px;color:#374151">' + h(nhan) +
    (phu ? '<div style="font-size:13px;color:#4b5563">' + h(phu) + '</div>' : '') + '</div><div style="flex:none;font-size:15px;font-weight:700">' + h(gt) + '</div></div>';
}
function tbiKhoiXe(x, may) {
  if (!x) return '';
  var TT = { qua: ['r', 'Trễ hạn'], sap: ['w', 'Sắp tới hạn'], dung: ['g', 'Còn hạn'] }, le = function (n) { return String(n).replace('.', ','); };
  var b = '<div class="sec">Hạn bảo dưỡng, bảo hiểm</div><div class="card" style="padding:4px 13px 8px">' + (x.muc || []).map(function (m, i) {
    var c = TT[m.tt] || TT.dung;
    return '<div style="display:flex;gap:10px;align-items:center;padding:9px 0;min-height:44px' + (i ? ';border-top:1px solid #f1f5f9' : '') + '"><div style="flex:1;min-width:0"><div style="font-size:14.5px;font-weight:700">' + h(m.cau) + '</div>' +
      '<div style="font-size:13px;color:#4b5563">' + h((m.lan_cuoi ? 'Lần trước ' + dmy(m.lan_cuoi.ngay) + (m.lan_cuoi.km != null ? ', ' + money(m.lan_cuoi.km) + ' km' : '') : m.k === 'bao_hiem' || m.k === 'kiem_dinh' ? 'Hạn ' + dmy(m.han) : 'Chưa ghi lần nào, tính từ ngày khai xe')) + '</div></div>' +
      tbiChipChu(c[0], c[1]) + '</div>';
  }).join('') + '</div>';
  if (x.giay) {
    var g = x.giay, AN = [['anh_ca_vet', 'Cà vẹt trước'], ['anh_ca_vet_sau', 'Cà vẹt sau'], ['anh_bao_hiem', 'Bảo hiểm'], ['anh_kiem_dinh', 'Kiểm định']].filter(function (c) { return g[c[0]]; });
    b += '<div class="sec">Giấy tờ xe</div><div class="card" style="padding:4px 13px 10px">' + tbiDong2('Biển số', x.bien_so || 'chưa có') + tbiDong2('Xe đứng tên', g.chu_xe || 'chưa có') + tbiDong2('Cà vẹt gốc cất ở', g.noi_giu_ca_vet || 'chưa ghi') +
      (AN.length ? '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px;padding-top:8px;border-top:1px solid #f1f5f9">' + AN.map(function (c) {
        var u = tbiLinkGiay(may, c[0]);
        return '<a href="' + h(u) + '" target="_blank" rel="noopener" style="text-decoration:none;color:#374151;font-size:13px;text-align:center;line-height:1.3"><img src="' + h(u) + '" loading="lazy" alt="" style="width:100%;height:60px;object-fit:cover;border-radius:8px;border:1px solid #e5e7eb;display:block;margin-bottom:4px">' + h(c[1]) + '</a>';
      }).join('') + '</div>' : '<div style="font-size:13.5px;color:#7a3306;padding-top:8px;border-top:1px solid #f1f5f9">Chưa có ảnh cà vẹt. Kho chụp ở Sửa thông tin xe.</div>') + '</div>';
  }
  var t = x.tong;
  if (!t) return b;
  b += '<div class="sec">Xăng và chi phí</div><div class="card" style="padding:4px 13px 10px">' +
    (t.khuyen || []).map(function (c) { return '<div style="margin:8px 0;padding:9px 11px;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;font-size:14px;line-height:1.5;color:#7a3306">⚠️ ' + h(c) + '</div>'; }).join('') +
    tbiDong2('Số km hiện nay', x.km != null ? 'khoảng ' + money(x.km) : 'chưa có', x.km_cuoi != null ? 'Ghi lần cuối ' + money(x.km_cuoi) + ' km ngày ' + dmy(x.km_ngay) : 'Chụp đồng hồ khi đổ xăng hoặc bấm Ghi số km') +
    tbiDong2('Xăng 30 ngày', money(t.xang_tien) + ' đ', t.xang_lan + ' lần đổ') +
    tbiDong2('Mức xăng', t.l100 ? le(t.l100) + ' lít/100 km' : 'chưa đủ số', t.l100 ? (t.l100_quen ? 'Mức quen của xe ' + le(t.l100_quen) + ' lít' : 'Chưa đủ 7 lần đổ để biết mức quen') : 'Cần 4 lần đổ xăng có ghi số km') +
    (t.km30 || t.km_giao ? tbiDong2('Km chạy 30 ngày', t.km30 ? money(t.km30) + ' km' : 'chưa có', t.km_giao ? 'Các chặng giao máy xếp: ' + money(t.km_giao) + ' km, chỉ tính lượt đi' : '') : '') +
    tbiDong2('Sửa, bảo dưỡng 12 tháng', money(t.sua_tien) + ' đ', t.sua_lan + ' lần') +
    tbiDong2('Tổng chi 12 tháng', money(t.nam_tien) + ' đ', t.dong_km ? money(t.dong_km) + ' đ mỗi km' : '') + '</div>';
  return b;
}
function tbiLichSuXe(ds, may) {
  var b = '<div class="sec">Lịch sử xe' + (ds.length ? ' · ' + ds.length : '') + '</div>';
  if (!ds.length) return b + '<div class="emp"><div class="e2">Chưa có lần đổ xăng, sửa xe nào ghi cho xe này. Khai chi phí thì chọn đúng xe là hiện ở đây.</div></div>';
  return b + '<div class="card" style="padding:0;overflow:hidden">' + ds.slice(0, 60).map(function (g) {
    var phu = [g.km != null ? money(g.km) + ' km' : '', g.lit ? String(g.lit).replace('.', ',') + ' lít' : '', g.noi, g.ghi_chu, g.ten].filter(Boolean).join(' · ');
    return '<div style="display:flex;gap:10px;align-items:center;padding:11px 13px;border-top:1px solid #f1f5f9;min-height:48px"><div style="font-size:20px">' + (g.loai === 'Đổ xăng' ? '⛽' : g.loai === 'Báo hỏng' ? '⚠️' : g.loai === 'Ghi km' ? '🧭' : '🔧') + '</div>' +
      '<div style="flex:1;min-width:0"><div style="font-size:14.5px;font-weight:700">' + h(dmy(g.ngay)) + ' · ' + h((g.hang_muc || []).join(', ') || g.loai) + '</div>' +
      '<div style="font-size:13px;color:#4b5563;line-height:1.4">' + h(phu) + '</div>' + (g.km_sai ? '<div style="font-size:13px;color:#7a3306">Số km không khớp lần trước, máy không dùng để tính.</div>' : '') +
      (g.tt === 'Chờ duyệt' ? '<div style="font-size:13px;color:#7a3306">Chờ duyệt</div>' : '') + '</div>' +
      (g.tien ? '<div style="flex:none;font-size:14px;font-weight:700">' + money(g.tien) + ' đ</div>' : '') +
      (g.anh ? '<a href="' + h(g.nguon === 'khai' ? tbiLinkGiay(may, 'anh_hoa_don') + '&khoan=' + encodeURIComponent(g.ma) : g.anh) + '" target="_blank" rel="noopener" aria-label="Xem ảnh" style="flex:none;min-width:44px;min-height:44px;display:flex;align-items:center;justify-content:center;text-decoration:none;font-size:18px">📷</a>' : '') + '</div>';
  }).join('') + (ds.length > 60 ? '<div class="mut" style="font-size:13px;padding:8px 13px">và ' + (ds.length - 60) + ' lần cũ hơn</div>' : '') + '</div>';
}
function scrTbiCt() {
  var d = TBI.d;
  if (!d) return go(scrTbi, true);
  var mau = { r: ['#fef2f2', '#fecaca', '#b3261e'], w: ['#fffbeb', '#fde68a', '#92400e'], g: ['#ecfdf5', '#a7f3d0', '#047857'], n: ['#f3f4f6', '#e5e7eb', '#374151'] }[d.mau] || ['#f3f4f6', '#e5e7eb', '#374151'];
  var b = '<div class="card" style="padding:12px 13px"><div style="display:flex;gap:12px;align-items:center">' + tbiAnh(d, 56) +
    '<div style="flex:1;min-width:0"><div style="font-size:17px;font-weight:700">' + h(d.ten_may) + '</div>' +
    '<div style="font-size:13px;color:#4b5563"><b style="color:#1f2937">' + h(d.name) + '</b> · ' + h(d.loai) + (d.ten_diem ? ' · ' + h(d.ten_diem) : '') + (d.cho_dat ? ' · ' + h(d.cho_dat) : '') + '</div></div>' + tbiChip(d) + '</div>' +
    '<div style="margin-top:10px;padding:9px 11px;background:' + mau[0] + ';border:1px solid ' + mau[1] + ';border-radius:10px;font-size:14px;color:' + mau[2] + ';line-height:1.5">' + tbiCauHan(d) + '</div>';
  if (d.tt === 'Chờ chụp tem' && d.sua) b += '<button class="btn" id="tbiHoSo" style="' + TBI_NUT + ';margin-top:10px;width:100%">Chụp tem, chọn chỗ đặt</button>';
  else if (!d.ngung) {
    b += '<div style="display:flex;gap:8px;margin-top:10px">' +
      (d.sua ? (d.tt === 'Đang hỏng' ? '<button class="btn" id="tbiSua" style="flex:1.3;' + TBI_NUT + '">Đã sửa</button>'
        : d.xe ? '<button class="btn" id="tbiBd" style="flex:1.3;' + TBI_NUT + '">Ghi bảo dưỡng</button>'
        : '<button class="btn" id="tbiVs" style="flex:1.3;' + TBI_NUT + '">Đã vệ sinh</button>') : '') +
      '<button class="btn gh" id="tbiHong" style="flex:1;' + TBI_NUT + '">Báo hỏng</button></div>';
    if (d.xe && (d.sua || d.xe.cua_toi)) b += '<div class="row2" style="margin-top:8px"><button class="btn gh" id="tbiKhai" style="' + TBI_NUT + '">Khai xăng, sửa xe</button>' +
      '<button class="btn gh" id="tbiKm" style="' + TBI_NUT + '">Ghi số km</button></div>';
  }
  b += '</div>';
  b += tbiKhoiXe(d.xe, d.name) + tsKhoi(d);
  if (d.lan_hong_90) {
    b += '<div class="card" style="padding:11px 13px;font-size:14px;line-height:1.6;color:' + (d.hay_hong ? '#a1201a' : '#374151') + ';background:' + (d.hay_hong ? '#fef2f2' : '#fff') + '">' +
      (d.hay_hong ? '<b>Hay hỏng.</b> ' : '') + 'Hỏng ' + d.lan_hong_90 + ' lần trong 90 ngày, máy đứng tổng ' + d.gio_dung_90 + ' giờ' +
      (d.gio_dung_gan ? ', lần gần nhất ' + d.gio_dung_gan + ' giờ' : '') + '.</div>';
  }
  var hdm = hdmDanhSach(d.huong_dan);
  if (hdm || d.sua) b += '<div class="sec">Hướng dẫn máy</div><div class="card" style="padding:6px 13px 12px">' + (hdm || '<div style="font-size:14px;color:#4b5563;line-height:1.5">Chưa có hướng dẫn cho máy này.</div>') +
    (d.sua ? '<button class="btn gh" id="tbiSuaHd" style="width:100%;margin-top:6px;' + TBI_NUT + '">Sửa hướng dẫn</button>' : '') + '</div>';
  b += tbiKhoiMua(d) + tbiKhoiThongTin(d);
  b += '<div class="card" style="padding:11px 13px;font-size:14px;line-height:1.7;color:#374151">' +
    'Bộ phận dùng: <b>' + h(d.ten_bo_phan || d.bo_phan_dung) + '</b>' + (d.xe ? '' : ' · vệ sinh ' + (d.chu_ky_ngay ? d.chu_ky_ngay + ' ngày một lần' : 'không nhắc lịch')) +
    (d.ten_tho ? '<br>Thợ quen: <b>' + h(d.ten_tho) + '</b>' : '') +
    (d.xe ? '' : '<br>Chi phí sửa năm ' + d.nam + ': <b>' + money(d.chi_phi_nam) + ' đ</b> · ' + d.lan_sua_nam + ' lần') +
    (d.tai_san ? '<br>Tài sản kế toán: ' + h(d.tai_san) : '') +
    (d.ghi_chu ? '<br><span style="white-space:pre-line">' + h(d.ghi_chu) + '</span>' : '') + '</div>';
  var ghi = d.ghi || [];
  if (d.xe && d.xe.lich_su) b += tbiLichSuXe(d.xe.lich_su, d.name);
  else b += '<div class="sec">Nhật ký' + (ghi.length ? ' · ' + ghi.length : '') + '</div>';
  if (d.xe && d.xe.lich_su) { /* đã có lịch sử gộp của xe ở trên */ }
  else if (!ghi.length) b += '<div class="emp"><div class="e2">Chưa có lần vệ sinh, báo hỏng nào. Vệ sinh xong bấm Đã vệ sinh để máy tính hạn kế tiếp.</div></div>';
  else {
    b += '<div class="card" style="padding:0;overflow:hidden">' + ghi.slice(0, 30).map(function (g) {
      var anh = [g.anh_truoc, g.anh_sau, g.anh].filter(Boolean);
      var phu = [g.loi, g.ghi_chu, g.so_tien ? money(g.so_tien) + ' đ' : '', g.de_nghi_chi ? 'đề nghị chi ' + g.de_nghi_chi : '', g.ho_ten].filter(Boolean).join(' · ');
      var chip = g.loai_ghi === 'Vệ sinh' ? ['g', 'Vệ sinh'] : (g.loai_ghi === 'Báo hỏng' ? ['r', 'Báo hỏng'] : ['g', g.loai_ghi]);
      return '<div style="display:flex;gap:10px;align-items:center;padding:11px 13px;border-top:1px solid #f1f5f9;min-height:48px">' +
        '<div style="flex:1;min-width:0"><div style="font-size:14.5px;font-weight:700">' + h(dxmNgay(g.ngay)) + ' · ' + h(g.loai_ghi) + '</div>' +
        '<div style="font-size:13px;color:#4b5563;line-height:1.4">' + h(phu) + '</div>' +
        (anh.length ? '<div style="display:flex;gap:6px;margin-top:6px">' + anh.map(function (u) {
          return '<a href="' + h(u) + '" target="_blank" rel="noopener"><img src="' + h(u) + '" loading="lazy" alt="" style="width:44px;height:44px;object-fit:cover;border-radius:8px;border:1px solid #e5e7eb"></a>';
        }).join('') + '</div>' : '') + '</div>' +
        tbiChipChu(chip[0], chip[1]) + '</div>';
    }).join('') + (ghi.length > 30 ? '<div class="mut" style="font-size:13px;padding:8px 13px">và ' + (ghi.length - 30) + ' lần cũ hơn</div>' : '') + '</div>';
  }
  if (d.sua) b += '<div class="row2" style="margin:8px 12px 14px"><button class="btn gh" id="tbiSuaMay" style="' + TBI_NUT + '">' + (d.xe ? 'Sửa thông tin xe' : 'Sửa máy') + '</button>' +
    '<button class="btn gh" id="tbiQr" style="' + TBI_NUT + '">In tem QR</button></div>';
  var bx = frame(d.ten_may, b, { taiLai: async function () {
    var r = await api('vagabond.bao_tri.chi_tiet', { name: d.name });
    if (S.stack[S.stack.length - 1] !== scrTbiCt || TBI.d !== d) return;
    TBI.d = r; return render();
  } });
  var nut = function (id, fn) { var o = bx.querySelector('#' + id); if (o) o.onclick = fn; };
  nut('tbiVs', function () { tbiMoGhi('Vệ sinh'); });
  nut('tbiBd', function () { tbiMoGhi('Bảo dưỡng'); });
  nut('tbiKm', function () { tbiMoGhi('Ghi km'); });
  nut('tbiKhai', function () { if (!cpTay) cpTay = cpMoi(); cpTay.xe = d.name; go(scrVdChiPhi); });
  nut('tbiHong', function () { tbiMoGhi('Báo hỏng'); });
  nut('tbiSua', function () { tbiMoGhi('Đã sửa'); });
  nut('tbiSuaMay', function () { tbiMoForm(d); });
  nut('tbiBoSung', function () { tbiMoForm(d); });
  nut('tbiHoSo', function () { tbiMoForm(d); });
  nut('tbiNoiMa', function () { tbiNoiMa(d); });
  nut('tbiMoDon', function () { poXem = d.mua.don_mua; go(scrDonMuaXem); });
  nut('tbiQr', function () { tbiInTem(d); });
  nut('tbiSuaHd', function () { tbiMoHd(d); });
  hdmGan(bx, d.huong_dan, null, d.ngung ? null : function () { tbiMoGhi('Báo hỏng'); }, d.sua ? tbiHdChup : null);
  tsGan(bx, d);
}

/* Tem QR dán lên máy: quét là mở đúng máy để Báo hỏng, ghi Vệ sinh hoặc xem người giữ.
   v889 (anh Việt chốt 17/12/2026): in bằng máy in tem nhiệt của bếp (cuộn 62mm như tem HACCP),
   ba cỡ cùng khổ 62mm chỉ đổi chiều dài nên không phải cài lại máy in: to 45mm (tủ, lò),
   vừa 29mm (máy pha chế, dụng cụ), nhỏ 20mm (máy ảnh, laptop). Đi đường in ngầm như tem món;
   chưa có in ngầm thì mở cửa sổ in của trình duyệt. */
var TBI_CO_TEM = [{ k: 'to', ten: 'Lớn 62 x 45mm', rong: 62, cao: 45, phu: 'Tủ, lò, máy lạnh, máy bếp' },
  { k: 'vua', ten: 'Vừa 62 x 29mm', rong: 62, cao: 29, phu: 'Máy pha chế, cân, máy nhỏ' },
  { k: 'nho', ten: 'Nhỏ 62 x 20mm', rong: 62, cao: 20, phu: 'Máy ảnh, laptop, micro: dán dưới đáy' }];
/* Một con tem. THUẦN (chỉ dựng chữ): svg là mã QR đã vẽ. */
function tbiTemHtml(d, co, svg) {
  var qr = co.k === 'to' ? 32 : (co.k === 'vua' ? 25 : 17);
  var ten = '<div class="tn" style="font-size:' + (co.k === 'to' ? 12 : (co.k === 'vua' ? 11 : 9)) + 'pt">' + h(d.ten_may) + '</div>';
  var phu = co.k === 'nho' ? '<div class="p">' + h(d.name) + '</div>'
    : '<div class="p">' + h(d.name) + (d.so_seri ? ' · ' + h(d.so_seri) : '') + '</div>' +
      '<div class="p">' + h([d.ten_diem, d.cho_dat].filter(Boolean).join(' · ')) + '</div>' +
      (co.k === 'to' ? '<div class="p b">Quét mã: báo hỏng, vệ sinh</div><div class="p">Tài sản The Vagabond</div>'
        : '<div class="p b">Quét mã báo hỏng</div>');
  return '<div class="tem" style="width:' + co.rong + 'mm;height:' + co.cao + 'mm"><div class="q" style="width:' + qr + 'mm;height:' + qr + 'mm">' + svg + '</div>' +
    '<div class="x">' + ten + phu + '</div></div>';
}
function tbiTemTo(d, co, svg) {
  return '<html><head><meta charset="utf-8"><title>Tem ' + h(d.ten_may) + '</title><style>' +
    '@page{size:' + co.rong + 'mm ' + co.cao + 'mm;margin:0}*{margin:0;padding:0;box-sizing:border-box}body{font-family:Arial,sans-serif;color:#000}' +
    '.tem{display:flex;align-items:center;gap:2mm;padding:1.5mm 2mm;overflow:hidden;page-break-after:always}' +
    '.q{flex:none}.q svg{width:100%;height:100%}.x{flex:1;min-width:0;overflow:hidden}' +
    '.x{max-height:100%}.tn{font-weight:bold;line-height:1.15;max-height:2.4em;overflow:hidden}.p{font-size:7pt;line-height:1.25;margin-top:.4mm}.b{font-weight:bold}' +
    '</style></head><body>' + tbiTemHtml(d, co, svg) + '</body></html>';
}
function tbiInTem(d) {
  var ds = (TBI.cai && TBI.cai.co_tem) || TBI_CO_TEM;
  var cu = d.co_tem || 'vua';
  sheet('In tem cỡ nào?', ds.map(function (c) { return { value: c.k, label: c.ten, phu: c.phu + (c.k === cu ? ' · hợp với ' + (d.nhom || 'máy này') : '') }; }), cu, function (it) {
    var co = ds.filter(function (c) { return c.k === it.value; })[0] || TBI_CO_TEM[1];
    var w = inMoCuaSoNeuCan('tem');
    var link = location.origin + '/thiet-bi-va-bao-tri?mo=' + encodeURIComponent(d.name);
    var q = qrcode(0, 'M'); q.addData(link, 'Byte'); q.make();
    var svg = q.createSvgTag({ cellSize: 4, margin: 1, scalable: true });
    inTo('tem', 'Tem ' + d.ten_may, tbiTemTo(d, co, svg), co.rong, 600, w, co.cao).then(function (kq) {
      if (kq === 'chan') return;
      toast(kq === 'qz' ? 'Đã gửi tem ' + co.ten + ' xuống máy in tem.' : 'Đã mở cửa sổ in tem ' + co.ten + '. Chọn máy in tem của bếp.', 4500);
    });
  });
}

/* ---------------- Bàn giao tài sản cho nhân viên (v889, anh Việt 17/12/2026) ----------------
   Kho bấm Bàn giao, người nhận tự bấm Nhận tài sản (đồng ý cam kết là ký điện tử), máy tự lập biên
   bản. Người đang giữ tính ở máy chủ từ các lần bàn giao (tai_san_ban_giao). Hồ sơ nhân sự hiện tài
   sản đang giữ; bấm qua lại máy và người. */
var TS = { f: null, nhan: null };
/* Codex #846: bản nháp tự lưu (48-ban-soan-do.js) ghép lại vào đây khi mở lại app. */
var tsKhoiPhuc = null, tsThuKhoiPhuc = null, tbiHdKhoiPhuc = null;
/* Mở lại màn của máy khác máy đang xem (mở từ bản nháp sau khi tải lại app): đọc chi tiết máy rồi vẽ. */
function tsCanMay(may, td, ve) {
  if (TBI.d && TBI.d.name === may) return false;
  frame(td, '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang mở máy...</div></div>');
  var dc = tbiDau(false);
  Promise.resolve(tbiCai()).then(function () { return api('vagabond.bao_tri.chi_tiet', { name: may }); }).then(function (r) {
    if (!tbiConDung(dc)) return; TBI.d = r; ve();
  }, function (e) { if (tbiConDung(dc)) frame(td, tbiTrang(e)); });
  return true;
}
function tsNgay(s) { return s ? dmy(String(s).slice(0, 10)) + (String(s).length >= 16 ? ' ' + String(s).slice(11, 16) : '') : ''; }
function tsMon(ds) { return (ds || []).length ? (ds || []).join(', ') : 'không có món kèm'; }
/* Khối Người giữ trên chi tiết máy. THUẦN (chỉ dựng chữ). */
function tsKhoi(d) {
  var bg = d.ban_giao || {};
  var dang = bg.dang, cho = bg.cho;
  var b = '<div class="sec">Người giữ</div><div class="card" style="padding:12px 13px">';
  if (dang) {
    b += '<div id="tsNguoi" role="button" tabindex="0" data-phim="1" style="display:flex;gap:12px;align-items:center;min-height:48px;cursor:pointer">' +
      '<div style="flex:none;width:44px;height:44px;border-radius:50%;background:#e0f2fe;color:#075985;display:flex;align-items:center;justify-content:center;font-weight:700">' +
      h(String(dang.ho_ten || '?').trim().split(/\s+/).slice(-2).map(function (x) { return x.charAt(0); }).join('').toUpperCase()) + '</div>' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(dang.ho_ten) + '</div>' +
      '<div style="font-size:13px;color:#4b5563;line-height:1.45">Nhận ' + h(tsNgay(dang.nhan_luc)) + (dang.han_tra ? ' · hạn trả ' + h(dmy(dang.han_tra)) : '') +
      '<br>Kèm: ' + h(tsMon(dang.mon_kem)) + '</div></div>' + tbiChipChu('g', 'Đang giữ') +
      (dang.ho_so ? '<span style="color:#475467;font-size:22px">&#8250;</span>' : '') + '</div>';
  } else {
    b += '<div style="font-size:14px;color:#4b5563;line-height:1.5">Máy đang ở Kho, chưa giao cho ai.</div>';
  }
  if (cho) {
    b += '<div style="margin-top:10px;padding:9px 11px;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;font-size:14px;color:#7a3306;line-height:1.5">' +
      'Chờ <b>' + h(cho.ho_ten) + '</b> bấm Nhận tài sản (giao ' + h(tsNgay(cho.giao_luc)) + ' bởi ' + h(cho.ten_nguoi_giao) + ').' +
      (dang ? ' Tới lúc đó ' + h(dang.ho_ten) + ' vẫn chịu trách nhiệm.' : ' Chưa nhận thì máy vẫn tính ở Kho.') + '</div>';
  }
  var nut = [];
  if (bg.nhan_duoc) nut.push('<button class="btn" id="tsNhan" style="flex:1 1 140px;' + TBI_NUT + '">Nhận tài sản</button>');
  if (bg.giao_duoc) nut.push('<button class="btn' + (dang ? ' gh' : '') + '" id="tsGiao" style="flex:1 1 140px;' + TBI_NUT + '">' + (dang ? 'Chuyển người khác' : 'Bàn giao') + '</button>');
  if (bg.thu_duoc) nut.push('<button class="btn gh" id="tsThu" style="flex:1 1 140px;' + TBI_NUT + '">Thu về Kho</button>');
  if (bg.huy_duoc) nut.push('<button class="btn gh" id="tsHuy" style="flex:1 1 140px;' + TBI_NUT + '">Huỷ lần giao</button>');
  if (nut.length) b += '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:10px">' + nut.join('') + '</div>';
  if (dang && bg.xem_bien_ban) b += '<button class="btn gh" id="tsBb" style="' + TBI_NUT + ';margin-top:8px">Xem biên bản bàn giao</button>';
  var ls = bg.lich_su || [];
  if (ls.length) {
    b += '<div style="margin-top:10px;border-top:1px solid #f1f5f9">' + ls.map(function (r) {
      var them = r.tt === 'Trả thiếu' ? 'thiếu ' + (r.mon_thieu || []).join(', ') + (r.thieu_da_xu_ly ? ' · đã xử lý: ' + r.xu_ly_thieu : '') : '';
      return '<div ' + (r.tt === 'Trả thiếu' && !r.thieu_da_xu_ly && bg.xu_ly_duoc ? 'data-tsthieu="' + h(r.ma) + '" role="button" tabindex="0" data-phim="1" ' : '') +
        'style="display:flex;gap:10px;align-items:center;min-height:48px;padding:8px 0;border-bottom:1px solid #f1f5f9">' +
        '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:700">' + h(r.ho_ten) + '</div>' +
        '<div style="font-size:13px;color:#4b5563">' + h([r.nhan_luc ? 'nhận ' + tsNgay(r.nhan_luc) : 'giao ' + tsNgay(r.giao_luc), r.tra_luc ? 'xong ' + tsNgay(r.tra_luc) : '', them].filter(Boolean).join(' · ')) + '</div></div>' +
        tbiChipChu(r.mau, r.tt) + '</div>';
    }).join('') + '</div>';
  }
  return b + '</div>';
}
function tsGan(bx, d) {
  var bg = d.ban_giao || {};
  var nut = function (id, fn) { var o = bx.querySelector('#' + id); if (o) o.onclick = fn; };
  nut('tsNguoi', function () { if (bg.dang && bg.dang.ho_so) go(function () { return scrHsns(bg.dang.ho_so); }); });
  nut('tsGiao', function () { tsMoGiao(d); });
  nut('tsThu', function () { tsMoThu(d); });
  nut('tsHuy', async function () {
    if (!(await confirmSheet('Huỷ lần giao cho ' + bg.cho.ho_ten + '?', 'Người nhận chưa bấm nhận nên huỷ được. Máy giữ nguyên như trước.', 'Huỷ lần giao'))) return;
    tsGoi('vagabond.tai_san_ban_giao.huy', { ma: bg.cho.ma }, 'Đã huỷ lần giao.');
  });
  nut('tsNhan', function () { tsMoNhan(bg.cho, d); });
  nut('tsBb', function () { tsBienBan(bg.dang.ma); });
  bx.querySelectorAll('[data-tsthieu]').forEach(function (o) {
    o.onclick = async function () {
      var ghi = await promptSheet('Ghi cách xử lý món thiếu', 'Ví dụ: đã tìm thấy sạc, Kho nhận lại; hoặc bồi thường theo biên bản');
      if (!ghi) return;
      busy(1);
      try { await api('vagabond.tai_san_ban_giao.xu_ly_thieu', { ma: o.getAttribute('data-tsthieu'), ghi_chu: ghi }); busy(0); toast('Đã ghi cách xử lý.', 3500); tbiMo(d.name); }
      catch (e) { busy(0); toast(errMsg(e), 6000); }
    };
  });
}
/* Gọi máy chủ rồi vẽ lại chi tiết máy (máy chủ trả khối Người giữ mới). */
async function tsGoi(m, a, cau) {
  var d = TBI.d, dau = tbiDau(false);
  busy(1);
  try { var r = await api(m, a); busy(0); }
  catch (e) { busy(0); return tbiConDung(dau) ? toast(errMsg(e), 6000) : null; }
  toast(cau, 4000);
  if (!tbiConDung(dau) || !TBI.d || TBI.d.name !== d.name) return;
  TBI.d.ban_giao = r;
  scrTbiCt();
}
async function tsBienBan(ma) {
  var w = window.open('', '_blank');
  if (!w) return toast('Trình duyệt chặn cửa sổ. Cho phép mở cửa sổ rồi bấm lại.', 5000);
  try { var r = await api('vagabond.tai_san_ban_giao.bien_ban', { ma: ma }); w.document.write(r.html); w.document.close(); }
  catch (e) { w.close(); toast(errMsg(e), 6000); }
}

/* Màn Bàn giao: người nhận (ô chọn có tìm, nhân viên có tài khoản app), món kèm, 2 ảnh, hạn trả. */
function tsMoGiao(d) {
  tbiDau(true);
  var dang = (d.ban_giao || {}).dang;
  TS.f = { may: d.name, tu: dang ? dang.ma : '', nhan_vien: '', ten_nv: '', mon_kem: d.xe ? 'Chìa khoá\nGiấy đăng ký xe bản sao\nMũ bảo hiểm\nThùng giao hàng' : '', anh_giao_1: '', anh_giao_2: '', han_tra: '' };
  go(function () { return scrTsGiao(d.name); });
}
function tsDocGiao() {
  var f = TS.f; if (!f) return;
  var o = document.getElementById('tsMon'); if (o) f.mon_kem = o.value;
  o = document.getElementById('tsHan'); if (o) f.han_tra = o.value;
}
function scrTsGiao(may) {
  var kp = tsKhoiPhuc; tsKhoiPhuc = null;
  if (kp && kp.may) TS.f = kp;
  var f = TS.f;
  if (!f || (may && f.may !== may)) return go(scrTbi, true);
  if (tsCanMay(f.may, 'Bàn giao', function () { scrTsGiao(f.may); })) return;
  var d = TBI.d;
  var dang = (d.ban_giao || {}).dang;
  var b = '<div class="card" style="padding:12px 13px"><div style="display:flex;gap:12px;align-items:center">' + tbiAnh(d, 48) +
    '<div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:700">' + h(d.ten_may) + '</div>' +
    '<div style="font-size:13px;color:#4b5563">' + h([d.name, d.so_seri, +d.gia_tri ? money(d.gia_tri) + ' đ' : ''].filter(Boolean).join(' · ')) + '</div></div></div>' +
    (dang ? '<div style="margin-top:8px;font-size:13.5px;color:#7a3306;line-height:1.5">Đang ở ' + h(dang.ho_ten) + '. Người mới bấm nhận thì đổi người giữ, không cần về Kho.</div>' : '') +
    tbiNhan('Người nhận', 'nhân viên có tài khoản app') + tbiThe('tsNv', f.ten_nv, f.phu_nv || '', 'Chọn nhân viên') +
    tbiNhan('Món kèm theo', 'mỗi dòng một món, người nhận kiểm đủ khi bấm nhận') +
    '<textarea class="nt" id="tsMon" rows="3" maxlength="1200" placeholder="Ví dụ:&#10;2 pin&#10;Sạc&#10;Thẻ nhớ 128 GB">' + h(f.mon_kem) + '</textarea>' +
    tbiNhan('Ảnh tình trạng lúc giao', 'ít nhất 1 ảnh') + '<div style="display:flex;gap:10px">' +
    tbiOAnh('tsA1', f.anh_giao_1, 'Ảnh 1', 'cả máy') + tbiOAnh('tsA2', f.anh_giao_2, 'Ảnh 2', 'chỗ trầy, phụ kiện') + '</div>' +
    tbiNhan('Hạn trả', 'mượn theo việc thì ghi; dùng thường xuyên để trống') +
    '<input class="nt" id="tsHan" type="date" min="' + h(tbiHomNay()) + '" value="' + h(f.han_tra) + '" style="height:46px">' +
    (+d.gia_tri ? '' : '<div style="margin-top:8px;font-size:13.5px;color:#7a3306">Máy chưa ghi Giá trị: biên bản sẽ ghi 0 đ. Bấm Sửa máy để ghi giá trước khi giao.</div>') +
    '<div class="mut" style="font-size:13px;margin-top:10px;line-height:1.5">Người nhận mở Việc cần làm hoặc hồ sơ nhân sự của mình, đọc cam kết, bấm Nhận tài sản. Máy tự lập biên bản, gửi email người nhận và Kế toán.</div></div>';
  var bx = frame(dang ? 'Chuyển người khác' : 'Bàn giao', b, { footer: '<button class="btn" id="tsGui" style="margin:0">Giao, chờ người nhận bấm nhận</button>' });
  var o = bx.querySelector('#tsNv');
  if (o) o.onclick = async function () {
    tsDocGiao();
    var dau = tbiDau(false), ds;
    busy(1);
    try { ds = await api('vagabond.tai_san_ban_giao.ds_nhan_vien', {}); busy(0); }
    catch (e) { busy(0); return tbiConDung(dau) ? toast(errMsg(e), 5000) : null; }
    if (!tbiConDung(dau)) return;
    if (!ds.length) return toast('Chưa có nhân viên nào có tài khoản app.', 5000);
    sheet('Giao cho ai?', ds.map(function (x) { return { value: x.ma, label: x.ten, phu: x.phu, tim: x.phu }; }), f.nhan_vien, function (it) {
      tsDocGiao(); f.nhan_vien = it.value; f.ten_nv = it.label; f.phu_nv = it.phu || ''; scrTsGiao(f.may);
    }, 'tim');
  };
  [['tsA1', 'anh_giao_1'], ['tsA2', 'anh_giao_2']].forEach(function (c) {
    var a = bx.querySelector('#' + c[0]);
    if (a) a.onclick = async function () { tsDocGiao(); var u = await tbiChupAnh(); if (u && TS.f === f) { f[c[1]] = u; scrTsGiao(f.may); } };
  });
  var g = document.getElementById('tsGui');
  if (g) g.onclick = async function () {
    tsDocGiao();
    if (!f.nhan_vien) return toast('Chọn người nhận.', 4000);
    if (!f.anh_giao_1 && !f.anh_giao_2) return toast('Chụp ít nhất một ảnh tình trạng máy.', 4000);
    var dau = tbiDau(false);
    g.disabled = true; busy(1);
    try {
      var r = await api('vagabond.tai_san_ban_giao.ban_giao', { may: f.may, du_lieu: JSON.stringify({ nhan_vien: f.nhan_vien,
        mon_kem: f.mon_kem, anh_giao_1: f.anh_giao_1, anh_giao_2: f.anh_giao_2, han_tra: f.han_tra, tu: f.tu || '' }) });
      busy(0);
    } catch (e) { busy(0); g.disabled = false; return tbiConDung(dau) ? toast(errMsg(e), 6000) : null; }
    if (TS.f === f) TS.f = null;
    toast('Đã giao. Chờ ' + f.ten_nv + ' bấm Nhận tài sản.', 5000);
    if (!tbiConDung(dau)) return;
    if (TBI.d && TBI.d.name === f.may) TBI.d.ban_giao = r;
    go(scrTbiCt, true);
  };
}

/* Màn Nhận tài sản: chỉ người được giao thấy nút. Kiểm món, đọc 5 điều cam kết, tích đồng ý. */
async function tsMoNhan(r, d) {
  var dau = tbiDau(true), kq;
  busy(1);
  try { kq = await api('vagabond.tai_san_ban_giao.cua_toi', {}); busy(0); }
  catch (e) { busy(0); return tbiConDung(dau) ? toast(errMsg(e), 6000) : null; }
  if (!tbiConDung(dau)) return;
  var cho = (kq.cho_nhan || []).filter(function (x) { return x.ma === (r && r.ma); })[0];
  if (!cho) return toast('Lần giao này không còn chờ bạn nhận.', 5000);
  TS.nhan = { r: cho, cam_ket: kq.cam_ket || [], dong_y: 0, may: d || null };
  go(scrTsNhan);
}
/* ===================== HƯỚNG DẪN MÁY CÓ HÌNH (v1319, anh Việt 31/12/2026) =====================
   Bản đầu ba chip chữ bị chê "không có tính thiết kế gì cả và cũng không khoa học". Làm theo cách iFixit, Dozuki,
   SwipeGuide: chia bài theo VIỆC, mỗi bước một hình, số trên hình khớp với dòng chữ, cuối bài có Đạt khi và Nếu gặp.
   Thiết kế: docs/nghiep-vu/huong-dan-may-sop-31-12-2026.md. Màn con của scrTbiCt và scrTsNhan: xem bài, sửa bài. */

/* Hình nét máy vẽ sẵn: dựng khối theo phép chiếu xiên một góc nên mọi hình cùng một kiểu. THUẦN. */
var HDM_NET = '#1F2A30', HD_NHAN = '#4FDBF2', HD_NEN = '#E9F1F1';
function hdmP(x, y, z) { return [+(158 + (x - y) * 0.866).toFixed(1), +(112 + (x + y) * 0.5 - z).toFixed(1)]; }
function hdmDa(ds, to, net, day) { return '<polygon points="' + ds.map(function (d) { return hdmP(d[0], d[1], d[2]).join(','); }).join(' ') + '" fill="' + (to || '#fff') + '" stroke="' + (net || HDM_NET) + '" stroke-width="' + (day || 1.6) + '" stroke-linejoin="round"/>'; }
function hdmHop(x, y, z, w, d, c, to) {
  var X = x + w, Y = y + d, Z = z + c; to = to || ['#fff', '#F4F7F7', '#E3EAEB'];
  return hdmDa([[x, Y, z], [X, Y, z], [X, Y, Z], [x, Y, Z]], to[1]) + hdmDa([[X, y, z], [X, Y, z], [X, Y, Z], [X, y, Z]], to[2]) + hdmDa([[x, y, Z], [X, y, Z], [X, Y, Z], [x, Y, Z]], to[0]);
}
/* Chữ nằm trên mặt trước (mặt y lớn). */
function hdmChuTruoc(x, y, z, chu, co, mau) { var p = hdmP(x, y, z); return '<text transform="matrix(.866 .5 0 1 ' + p[0] + ' ' + p[1] + ')" font-family="inherit" font-weight="700" font-size="' + co + '" fill="' + (mau || HDM_NET) + '" text-anchor="middle">' + h(chu) + '</text>'; }
/* Cân: thân, mặt cân, mặt trước có màn hình và phím. o = { so, man (tô màn hình), phim (tô phím), khe (tô khe quanh mặt cân) }. */
function hdmCan(o) {
  o = o || {};
  var b = hdmDa([[-50, -44, 0], [68, -44, 0], [68, 98, 0], [-50, 98, 0]], 'rgba(31,42,48,.10)', 'none') + hdmHop(-54, -54, 0, 108, 108, 26, ['#F4F7F7', '#fff', '#E3EAEB']);
  b += hdmDa([[-54, 54, 26], [54, 54, 26], [54, 84, 6], [-54, 84, 6]], '#fff') + hdmDa([[-54, 84, 0], [54, 84, 0], [54, 84, 6], [-54, 84, 6]], '#F4F7F7') + hdmDa([[54, 54, 0], [54, 84, 0], [54, 84, 6], [54, 54, 26]], '#E3EAEB');
  var m = function (x, y) { return [x, y, 26 - (y - 54) * 20 / 30]; };
  b += hdmDa([m(-46, 59), m(8, 59), m(8, 78), m(-46, 78)], o.man ? HD_NHAN : '#D9EFE6');
  var pm = hdmP.apply(null, m(-19, 72));
  b += '<text transform="matrix(.866 .5 -.62 .79 ' + pm[0] + ' ' + pm[1] + ')" font-family="inherit" font-weight="700" font-size="13" fill="' + HDM_NET + '" text-anchor="middle">' + h(o.so == null ? '0' : o.so) + '</text>';
  for (var i = 0; i < 4; i++) for (var j = 0; j < 3; j++) { var x = 15 + i * 9, y = 59 + j * 7; b += hdmDa([m(x, y), m(x + 6.5, y), m(x + 6.5, y + 4.6), m(x, y + 4.6)], o.phim ? HD_NHAN : '#fff', HDM_NET, 0.9); }
  if (o.khe) b += hdmDa([[-52, -52, 28], [52, -52, 28], [52, 52, 28], [-52, 52, 28]], HD_NHAN);
  return b + hdmHop(-46, -46, 30, 92, 92, 5, ['#fff', '#EEF3F3', '#DDE6E7']);
}
function hdmPhim(x, y, chu, noi) {
  var r = chu.length * 8.6 + 20;
  return (noi ? '<path d="M' + noi.join(' L') + '" fill="none" stroke="' + HDM_NET + '" stroke-width="1.3" stroke-dasharray="3 3"/>' : '') +
    '<rect x="' + (x - r / 2) + '" y="' + (y - 15) + '" width="' + r + '" height="30" rx="8" fill="#fff" stroke="' + HDM_NET + '" stroke-width="1.8"/>' +
    '<rect x="' + (x - r / 2) + '" y="' + (y + 10) + '" width="' + r + '" height="5" rx="2.5" fill="' + HD_NHAN + '"/>' +
    '<text x="' + x + '" y="' + (y + 5) + '" text-anchor="middle" font-family="inherit" font-weight="700" font-size="14" fill="' + HDM_NET + '">' + h(chu) + '</text>';
}
function hdmKhay(cao) { /* khay hở: mặt trong phía sau, hàng vẽ chen giữa, rồi hai mặt trước */
  var z = 35, Z = z + (cao || 16), v = 36;
  return { sau: hdmDa([[-v, -v, z], [v, -v, z], [v, v, z], [-v, v, z]], '#F4F7F7') + hdmDa([[-v, -v, z], [v, -v, z], [v, -v, Z], [-v, -v, Z]], '#EEF3F3') + hdmDa([[-v, -v, z], [-v, v, z], [-v, v, Z], [-v, -v, Z]], '#fff'),
    truoc: hdmDa([[-v, v, z], [v, v, z], [v, v, Z], [-v, v, Z]], '#fff') + hdmDa([[v, -v, z], [v, v, z], [v, v, Z], [v, -v, Z]], '#E3EAEB') };
}
function hdmMon(n, z, to) { var b = '', c = [HD_NHAN, '#23A9C2', '#0A7186']; for (var i = 0; i < n; i++) { var t = Math.floor(i / 9), k = i % 9; b += hdmHop(-30 + Math.floor(k / 3) * 21, -30 + (k % 3) * 21, (z || 35) + t * 13, 16, 16, 11, to || c); } return b; }
function hdmKhan(x, y, z) { var p = hdmP(x, y, z); return '<g transform="translate(' + p[0] + ' ' + p[1] + ')"><path d="M-40 4c10-14 26-10 36-20 12 8 30 4 42 14-8 10-4 16-14 24-14-6-26 6-40 0-10 2-22-6-24-18z" fill="' + HD_NHAN + '" stroke="' + HDM_NET + '" stroke-width="1.6" stroke-linejoin="round"/><path d="M-22 4c10-4 16 2 26-6M-8 14c10-2 18 0 26-8" fill="none" stroke="' + HDM_NET + '" stroke-width="1.2"/></g>'; }
function hdmMui(d) { return '<path d="' + d + '" fill="none" stroke="' + HDM_NET + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" marker-end="url(#hdm)"/>'; }
function hdmTron(x, y, r) { return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="none" stroke="' + HDM_NET + '" stroke-width="2" stroke-dasharray="5 4"/>'; }
/* Tủ đứng: thân, khoang máy trên đỉnh có khe gió và màn hình, một cánh. o = { mo (cửa mở), man, khoang (tô khe gió), gio (tô gioăng),
   long (tô lòng tủ), hang (có hàng), da (đá bám), so (số trên màn hình), dx }. */
function hdmNet(ds, day, mau) { return '<path d="M' + ds.map(function (d) { return hdmP(d[0], d[1], d[2]).join(' '); }).join('L') + '" fill="none" stroke="' + (mau || HDM_NET) + '" stroke-width="' + (day || 1.2) + '" stroke-linecap="round" stroke-linejoin="round"/>'; }
function hdmMatY(x, X, y, z, Z, to, net, day) { return hdmDa([[x, y, z], [X, y, z], [X, y, Z], [x, y, Z]], to, net, day); }
function hdmMatX(x, y, Y, z, Z, to, net, day) { return hdmDa([[x, y, z], [x, Y, z], [x, Y, Z], [x, y, Z]], to, net, day); }
function hdmTu(o) {
  o = o || {};
  var i, b = hdmDa([[-40, -30, -58], [56, -30, -58], [56, 34, -58], [-40, 34, -58]], 'rgba(31,42,48,.10)', 'none') + hdmHop(-45, -35, -58, 90, 60, 120);
  b += hdmMatY(-38, 12, 25, 40, 58, o.khoang ? HD_NHAN : '#fff', HDM_NET, 1.2);
  for (i = 0; i < 4; i++) b += hdmNet([[-35, 25, 43.5 + i * 4], [9, 25, 43.5 + i * 4]], 1);
  b += hdmMatY(18, 40, 25, 42, 56, o.man ? HD_NHAN : '#D9EFE6', HDM_NET, 1.2) + hdmChuTruoc(29, 25, 45, o.so == null ? '°C' : o.so, 13);
  if (!o.mo) b += hdmMatY(-41, 41, 25, -52, 35, '#fff') + hdmNet([[33, 25, -18], [33, 25, 12]], 4);
  else {
    b += '<clipPath id="hdmTu"><polygon points="' + [[-41, -52], [41, -52], [41, 35], [-41, 35]].map(function (d) { return hdmP(d[0], 25, d[1]).join(','); }).join(' ') + '"/></clipPath>' + hdmMatY(-41, 41, 25, -52, 35, '#DDE6E7') + '<g clip-path="url(#hdmTu)">' +
      hdmMatX(-39, -28, 25, -52, 35, o.long ? HD_NHAN : '#EEF3F3') + hdmDa([[-39, -28, -50], [41, -28, -50], [41, 25, -50], [-39, 25, -50]], o.long ? '#A9ECF7' : '#F8FAFA');
    [-22, 6].forEach(function (z) {
      b += hdmDa([[-39, -28, z], [41, -28, z], [41, 20, z], [-39, 20, z]], '#fff', HDM_NET, 1.2);
      for (i = 0; i < 6; i++) b += hdmNet([[-30 + i * 12, -28, z], [-30 + i * 12, 20, z]], 0.7);
    });
    if (o.da) [-50, -22, 6].forEach(function (z) { b += hdmHop(-38, -26, z, 44, 24, 9, ['#fff', '#DFF6FB', '#BFE6EF']) + hdmHop(8, -26, z, 30, 34, 6, ['#fff', '#DFF6FB', '#BFE6EF']); });
    if (o.hang) [-50, -22, 6].forEach(function (z) { b += hdmHop(-32, -6, z, 24, 20, 13, ['#FFE2B8', '#F6C98A', '#E0A95C']) + hdmHop(4, -6, z, 24, 20, 13, [HD_NHAN, '#23A9C2', '#0A7186']); });
    b += '</g>' + hdmMatY(-41, 41, 25, -52, 35, 'none', o.gio ? HD_NHAN : HDM_NET, o.gio ? 5 : 1.6);
    b += hdmDa([[-45, 25, 35], [-41, 25, 35], [-41, 103, 35], [-45, 103, 35]], '#fff') + hdmDa([[-45, 103, -52], [-41, 103, -52], [-41, 103, 35], [-45, 103, 35]], '#F4F7F7') + hdmMatX(-41, 25, 103, -52, 35, '#fff') +
      hdmMatX(-41, 31, 97, -46, 29, '#F4F7F7', o.gio ? HD_NHAN : '#9DB0B3', o.gio ? 6 : 2.5) + (o.gio ? hdmMatX(-41, 28, 100, -49, 32, 'none', HDM_NET, 1) : '');
  }
  return '<g transform="translate(' + (o.dx || 0) + ' 0)">' + b + '</g>';
}
function hdmNhan(x, y, chu) { var r = chu.length * 7.4 + 22; return '<rect x="' + (x - r / 2) + '" y="' + (y - 14) + '" width="' + r + '" height="28" rx="14" fill="' + HDM_NET + '"/><text x="' + x + '" y="' + (y + 5) + '" text-anchor="middle" font-family="inherit" font-weight="700" font-size="13.5" fill="#fff">' + h(chu) + '</text>'; }
function hdmPhich(x, y, cam) { return (cam ? '<g transform="translate(' + (x + 34) + ' ' + (y + 12) + ') rotate(20)"><rect x="-6" y="-20" width="34" height="40" rx="7" fill="#fff" stroke="' + HDM_NET + '" stroke-width="1.6"/></g>' : '') +
  '<g transform="translate(' + x + ' ' + y + ') rotate(20)"><path d="M-8 0C-26 0-34-10-36-26" fill="none" stroke="' + HDM_NET + '" stroke-width="3"/>' + (cam ? '' : '<path d="M20-5h11M20 5h11" stroke="' + HDM_NET + '" stroke-width="2.6"/>') + '<rect x="-8" y="-12" width="28" height="24" rx="5" fill="' + HD_NHAN + '" stroke="' + HDM_NET + '" stroke-width="1.6"/></g>'; }
/* Lưới lọc: khung mỏng, mắt lưới. */
function hdmLuoi(x, y, z, w, c, to) {
  var i, b = hdmHop(x, y, z, w, 5, c, [HD_NHAN, to || HD_NHAN, '#23A9C2']);
  for (i = 1; i * 7 < w; i++) b += hdmNet([[x + i * 7, y + 5, z], [x + i * 7, y + 5, z + c]], 0.8);
  for (i = 1; i * 7 < c; i++) b += hdmNet([[x, y + 5, z + i * 7], [x + w, y + 5, z + i * 7]], 0.8);
  return b;
}
/* Dàn nóng nhìn gần: lá nhôm đứng, ống đồng uốn bên hông. */
function hdmDan(ban) {
  var i, b = hdmDa([[-62, -26, -44], [82, -26, -44], [82, 26, -44], [-62, 26, -44]], 'rgba(31,42,48,.10)', 'none') + hdmHop(-66, -26, -44, 132, 36, 84);
  for (i = 0; i < 21; i++) b += hdmNet([[-60 + i * 6, 10, -40], [-60 + i * 6, 10, 36]], 1.1, '#6E8488');
  for (i = 0; i < 4; i++) b += hdmNet([[66, 4, -34 + i * 20], [74, 4, -31 + i * 20], [74, -20, -31 + i * 20], [66, -20, -34 + i * 20]], 3.4, '#C98A4B');
  if (ban) b += hdmMatY(-60, -18, 10, -40, 36, '#B9B0A2', 'none') + [[-54, 20], [-40, 4], [-30, 26], [-46, -18], [-28, -28], [-36, -8]].map(function (d) { var p = hdmP(d[0], 10, d[1]); return '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="5" fill="#978C7B"/>'; }).join('');
  return b;
}
/* Chậu nước: thành sau, đồ ngâm chen giữa, thành trước. */
function hdmChau(giua) {
  var n = -4;
  return hdmDa([[-70, -44, -46], [86, -44, -46], [86, 50, -46], [-70, 50, -46]], 'rgba(31,42,48,.10)', 'none') + hdmDa([[-74, -44, 8], [74, -44, 8], [74, 44, 8], [-74, 44, 8]], '#EEF3F3') + hdmMatY(-68, 68, -38, n, 8, '#DDE6E7') + hdmMatX(-68, -38, 38, n, 8, '#EEF3F3') +
    hdmDa([[-68, -38, n], [68, -38, n], [68, 38, n], [-68, 38, n]], '#C9F3FA') + giua + hdmDa([[-74, 38, 8], [74, 38, 8], [74, 44, 8], [-74, 44, 8]], '#fff') + hdmDa([[68, -44, 8], [74, -44, 8], [74, 44, 8], [68, 44, 8]], '#fff') + hdmMatY(-74, 74, 44, -46, 8, '#fff') + hdmMatX(74, -44, 44, -46, 8, '#E3EAEB');
}
function hdmGiot(ds) { return ds.map(function (d) { return '<path d="M' + d[0] + ' ' + d[1] + 'c5 7 7 10 7 13a7 7 0 0 1-14 0c0-3 2-6 7-13z" fill="' + HD_NHAN + '" stroke="' + HDM_NET + '" stroke-width="1.3"/>'; }).join(''); }
/* Bếp (v1319): lò đối lưu, lò sàn, máy trộn bột, máy cán bột. Cùng phép chiếu với tủ. */
var HDM_BONG = 'rgba(31,42,48,.10)', HDM_BANH = ['#FFE2B8', '#F6C98A', '#E0A95C'];
function hdmDich(x, y, b) { return '<g transform="translate(' + x + ' ' + y + ')">' + b + '</g>'; }
function hdmKhanO(p, x, y, z) { return hdmDich(p, 0, hdmKhan(x, y, z)); }
/* Biển cấm: 'nuoc' giọt nước, 'tay' bàn tay. */
function hdmCam(x, y, chu) {
  return hdmDich(x, y, '<circle r="25" fill="#fff" stroke="#C2361F" stroke-width="4"/>' + (chu === 'tay' ? '<path d="M-9 13V-2c0-4 5-4 5 0v-9c0-4 5-4 5 0v8-10c0-4 5-4 5 0v11-6c0-4 5-4 5 0v13c0 6-4 9-9 9h-3c-5 0-6-3-8-5z" fill="#E3EAEB" stroke="' + HDM_NET + '" stroke-width="1.5" stroke-linejoin="round"/>'
    : '<path d="M0-15c8 10 11 15 11 20a11 11 0 0 1-22 0c0-5 3-10 11-20z" fill="' + HD_NHAN + '" stroke="' + HDM_NET + '" stroke-width="1.6"/>') + '<path d="M-17-17L17 17" stroke="#C2361F" stroke-width="4"/>');
}
/* Lò đối lưu: thân trên chân, cột nút bên phải, một cửa kính. o = { mo, khay, long, kinh, gio, quat, man, so, dx }. */
function hdmLo(o) {
  var i, b = hdmDa([[-44, -30, -58], [60, -30, -58], [60, 34, -58], [-44, 34, -58]], HDM_BONG, 'none') + hdmHop(-44, -32, -58, 88, 54, 8, ['#DDE6E7', '#C9D5D7', '#B9C6C8']) + hdmHop(-50, -36, -50, 100, 60, 100);
  b += hdmMatY(27, 45, 24, 26, 42, o.man ? HD_NHAN : '#D9EFE6', HDM_NET, 1.2) + (o.so === '' ? '' : hdmChuTruoc(36, 24, 29, '°C', 13));
  [10, -8].forEach(function (z) { var p = hdmP(36, 24, z); b += '<ellipse cx="' + p[0] + '" cy="' + p[1] + '" rx="6" ry="7" fill="#fff" stroke="' + HDM_NET + '" stroke-width="1.4"/>' + hdmNet([[36, 24, z], [36, 24, z + 6]], 1.6); });
  if (!o.mo) return hdmDich(o.dx || 0, 0, b + hdmMatY(-46, 22, 24, -46, 46, '#fff') + hdmMatY(-37, 11, 24, -34, 34, o.kinh ? HD_NHAN : o.man ? '#FFE2B8' : '#DDE6E7', HDM_NET, 1.3) + (o.kinh ? '' : hdmNet([[-28, 24, 8], [-14, 24, 24]], 2, '#fff')) + hdmNet([[17, 24, -18], [17, 24, 18]], 4));
  b += '<clipPath id="hdmLo"><polygon points="' + [[-46, -46], [22, -46], [22, 46], [-46, 46]].map(function (d) { return hdmP(d[0], 24, d[1]).join(','); }).join(' ') + '"/></clipPath>' + hdmMatY(-46, 22, 24, -46, 46, '#DDE6E7') + '<g clip-path="url(#hdmLo)">' +
    hdmMatY(-46, 22, -30, -46, 46, o.long ? '#7FE6F6' : '#DDE6E7', HDM_NET, 1) + hdmMatX(-46, -30, 24, -46, 46, o.long ? HD_NHAN : '#EEF3F3') + hdmDa([[-46, -30, -46], [22, -30, -46], [22, 24, -46], [-46, 24, -46]], o.long ? '#A9ECF7' : '#F8FAFA');
  if (o.quat) {
    var q = hdmP(-40, 6, 6), r = 19;
    b += '<g transform="translate(' + q[0] + ' ' + (q[1] - 4) + ')"><ellipse rx="' + (r + 5) + '" ry="' + (r + 9) + '" fill="#fff" stroke="' + HDM_NET + '" stroke-width="1.6"/>';
    for (i = 0; i < 6; i++) b += '<ellipse cx="0" cy="-15" rx="6" ry="11" transform="rotate(' + i * 60 + ')" fill="' + HD_NHAN + '" stroke="' + HDM_NET + '" stroke-width="1.3"/>';
    b += '<circle r="5" fill="#fff" stroke="' + HDM_NET + '" stroke-width="1.5"/></g>';
  }
  if (o.khay) [-32, -8, 16].forEach(function (z) { b += hdmHop(-43, -28, z, 62, 50, 3, ['#EEF3F3', '#fff', '#DDE6E7']); [-36, -14].forEach(function (x) { b += hdmHop(x, -4, z + 3, 15, 18, 9, HDM_BANH); }); });
  b += '</g>' + hdmMatY(-46, 22, 24, -46, 46, 'none', o.gio ? HD_NHAN : HDM_NET, o.gio ? 5 : 1.6) + hdmMatX(-46, 24, 92, -46, 46, '#fff') + hdmMatX(-46, 33, 83, -34, 34, o.kinh ? HD_NHAN : '#DDE6E7', HDM_NET, 1.4) + hdmNet([[-46, 88, -14], [-46, 88, 14]], 4);
  return hdmDich(o.dx || 0, 0, b);
}
/* Lò sàn hai tầng: mỗi tầng một cửa lật xuống. o = { mo (mở tầng trên), da (tô sàn đá), kinh, man, khay, dx }. */
function hdmLoSan(o) {
  var b = hdmDa([[-60, -34, -58], [78, -34, -58], [78, 40, -58], [-60, 40, -58]], HDM_BONG, 'none') + hdmHop(-64, -40, -56, 128, 70, 100);
  [-52, -4].forEach(function (z, tren) {
    var Z = z + 42, mo = o.mo && tren;
    b += hdmMatY(38, 60, 30, z + 22, z + 38, o.man ? HD_NHAN : '#D9EFE6', HDM_NET, 1.2) + hdmChuTruoc(49, 30, z + 25, '°C', 13);
    [43, 54].forEach(function (x) { var p = hdmP(x, 30, z + 10); b += '<ellipse cx="' + p[0] + '" cy="' + p[1] + '" rx="4" ry="5" fill="#fff" stroke="' + HDM_NET + '" stroke-width="1.3"/>'; });
    if (!mo) { b += hdmMatY(-60, 32, 30, z + 4, Z - 2, '#fff') + hdmMatY(-48, 20, 30, z + 11, Z - 13, o.kinh ? HD_NHAN : o.man ? '#FFE2B8' : '#DDE6E7', HDM_NET, 1.3) + hdmNet([[-40, 30, Z - 7], [12, 30, Z - 7]], 3.6); return; }
    b += '<clipPath id="hdmLs"><polygon points="' + [[-60, z + 4], [32, z + 4], [32, Z - 2], [-60, Z - 2]].map(function (d) { return hdmP(d[0], 30, d[1]).join(','); }).join(' ') + '"/></clipPath>' + hdmMatY(-60, 32, 30, z + 4, Z - 2, '#C9D5D7') + '<g clip-path="url(#hdmLs)">' +
      hdmMatX(-60, -40, 30, z + 4, Z, '#DDE6E7') + hdmDa([[-60, -40, z + 6], [32, -40, z + 6], [32, 30, z + 6], [-60, 30, z + 6]], o.da ? HD_NHAN : '#EFE3D2') + (o.khay ? hdmHop(-46, -22, z + 7, 62, 44, 3, ['#EEF3F3', '#fff', '#DDE6E7']) + [-40, -20, 0].map(function (x) { return hdmHop(x, 0, z + 10, 13, 16, 8, HDM_BANH); }).join('') : '') + '</g>' +
      hdmMatY(-60, 32, 30, z + 4, Z - 2, 'none') + hdmDa([[-60, 30, z + 4], [32, 30, z + 4], [32, 58, z - 4], [-60, 58, z - 4]], '#fff') + hdmDa([[-48, 36, z + 2.3], [20, 36, z + 2.3], [20, 51, z - 2], [-48, 51, z - 2]], '#DDE6E7', HDM_NET, 1.2);
  });
  return hdmDich(o.dx || 0, 0, b);
}
/* Chổi cán dài thò vào tầng trên của lò sàn. */
function hdmChoi(khan) {
  var a = hdmP(-14, 14, 6), c = hdmP(-14, 128, 26);
  return '<path d="M' + a.join(' ') + 'L' + c.join(' ') + '" stroke="' + HDM_NET + '" stroke-width="7" stroke-linecap="round"/><path d="M' + a.join(' ') + 'L' + c.join(' ') + '" stroke="#F6C98A" stroke-width="4" stroke-linecap="round"/>' +
    (khan ? hdmDich(a[0], a[1], '<path d="M-26-6c12-10 30-8 46 8 8 8 2 16-8 14-16-2-30-8-38-12-6-4-4-8 0-10z" fill="' + HD_NHAN + '" stroke="' + HDM_NET + '" stroke-width="1.6"/>') : hdmHop(-34, 8, 2, 40, 7, 8, [HD_NHAN, HD_NHAN, '#23A9C2']));
}
/* Hình trụ đứng, tâm (0, y), bán kính r, từ z tới Z; nap: vẽ miệng. */
function hdmTru(y, r, z, Z, to, trong) {
  var p = hdmP(0, y, Z), q = hdmP(0, y, z), a = (r * 1.225).toFixed(1), c = (r * 0.707).toFixed(1);
  return '<path d="M' + (p[0] - a) + ' ' + p[1] + 'V' + q[1] + 'A' + a + ' ' + c + ' 0 0 0 ' + (p[0] + +a) + ' ' + q[1] + 'V' + p[1] + 'z" fill="' + to + '" stroke="' + HDM_NET + '" stroke-width="1.6"/><ellipse cx="' + p[0] + '" cy="' + p[1] + '" rx="' + a + '" ry="' + c + '" fill="' + trong + '" stroke="' + HDM_NET + '" stroke-width="1.6"/>';
}
function hdmMoc(x, y, to) { var d = 'M0-46V-26C22-24 24-10 2-8C-20-6-20 8 2 10C20 12 18 24 0 26'; return hdmDich(x, y, '<path d="' + d + '" fill="none" stroke="' + HDM_NET + '" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><path d="' + d + '" fill="none" stroke="' + (to || '#fff') + '" stroke-width="5.8" stroke-linecap="round" stroke-linejoin="round"/>'); }
/* Máy trộn bột: cột sau, đầu máy vươn ra trên cối, móc xoắn, chụp che. o = { chup (tô), bot, coi (tô lòng cối), than (tô thân), man, dx }. */
function hdmMayTron(o) {
  var t = o.than ? [HD_NHAN, '#8FEAF8', '#23A9C2'] : null, m = hdmP(0, 22, 14), v = hdmP(0, 22, 4), i, g, c = '',
    b = hdmDa([[-34, -50, -52], [54, -50, -52], [54, 70, -52], [-34, 70, -52]], HDM_BONG, 'none') + hdmHop(-40, -56, -52, 80, 118, 10, t || ['#EEF3F3', '#DDE6E7', '#C9D5D7']) + hdmHop(-30, -56, -42, 60, 32, 92, t);
  b += hdmTru(22, 37, -38, 2, '#F4F7F7', o.coi ? HD_NHAN : '#DDE6E7');
  if (o.bot) b += '<ellipse cx="' + v[0] + '" cy="' + (v[1] + 7) + '" rx="37" ry="17" fill="#FFE2B8" stroke="' + HDM_NET + '" stroke-width="1.3"/>';
  b += '<g transform="translate(' + m[0] + ' ' + (m[1] - 4) + ') scale(.72)">' + hdmMoc(0, 6) + '</g>';
  if (o.chup) {
    for (i = 0; i < 10; i++) { g = Math.PI * i / 9; c += 'M' + (v[0] - 45 * Math.cos(g)).toFixed(1) + ' ' + (v[1] + 26 * Math.sin(g)).toFixed(1) + 'L' + (v[0] - 32 * Math.cos(g)).toFixed(1) + ' ' + (v[1] - 24 + 17 * Math.sin(g)).toFixed(1); }
    b += '<path d="' + c + '" stroke="' + HDM_NET + '" stroke-width="5" stroke-linecap="round"/><path d="' + c + '" stroke="' + HD_NHAN + '" stroke-width="2.6" stroke-linecap="round"/><ellipse cx="' + v[0] + '" cy="' + v[1] + '" rx="45" ry="26" fill="none" stroke="' + HDM_NET + '" stroke-width="2.4"/>';
  }
  b += hdmHop(-24, -56, 42, 48, 98, 18, t) + hdmMatX(24, -34, -4, 45, 57, o.man ? HD_NHAN : '#D9EFE6', HDM_NET, 1.2);
  return hdmDich(o.dx || 0, 0, b);
}
/* Máy cán bột: đế, đầu cán ở giữa, hai bàn băng tải. o = { gap (gập bàn), bot, ap (bột áo), truc (tô trục), bang (tô băng), num (tô núm khe), than, dx }. */
function hdmMayCan(o) {
  var i, t = o.than ? [HD_NHAN, '#8FEAF8', '#23A9C2'] : null, bg = o.bang ? [HD_NHAN, '#fff', '#E3EAEB'] : ['#EEF3F3', '#fff', '#DDE6E7'], b = hdmDa([[-18, -28, -52], [36, -28, -52], [36, 34, -52], [-18, 34, -52]], HDM_BONG, 'none');
  b += o.gap ? hdmHop(-32, -24, 2, 7, 48, 74, bg) : hdmHop(-98, -24, -2, 82, 48, 6, bg);
  if (o.ap && !o.gap) b += hdmDich(0, 0, [[-84, -8], [-70, 10], [-58, -12], [-46, 6], [-34, -8], [-76, 0], [-50, 14]].map(function (d) { var p = hdmP(d[0], d[1], 5); return '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="2.2" fill="#E0A95C"/>'; }).join(''));
  b += hdmHop(-18, -30, -52, 36, 62, 50, t) + hdmHop(-18, -30, -2, 36, 62, 46, t) + hdmMatX(18, -24, 26, 2, 30, '#DDE6E7', HDM_NET, 1.4);
  [18, 5].forEach(function (z) { b += hdmMatX(18, -24, 26, z, z + 8, o.truc ? HD_NHAN : '#fff', HDM_NET, 1.3); });
  var p = hdmP(0, 32, 24); b += '<ellipse cx="' + p[0] + '" cy="' + p[1] + '" rx="11" ry="13" fill="' + (o.num ? HD_NHAN : '#fff') + '" stroke="' + HDM_NET + '" stroke-width="1.6"/>' + hdmNet([[0, 32, 24], [5, 32, 34]], 2.6);
  b += hdmMatY(-9, 9, 32, -24, -12, '#D9EFE6', HDM_NET, 1.2);
  if (o.gap) b += hdmHop(24, -24, 2, 7, 48, 74, bg);
  else {
    b += hdmHop(18, -24, -2, 82, 48, 6, bg);
    if (o.bot) b += hdmHop(18, -15, 4, 62, 30, 5, HDM_BANH);
    if (o.bang) for (i = 0; i < 5; i++) b += hdmNet([[28 + i * 15, -24, 4], [28 + i * 15, 24, 4]], 0.8);
  }
  return hdmDich(o.dx || 0, o.dy || 0, b);
}
function hdmCo(x, y) { return hdmDich(x, y, '<path d="M6 6L58-34" stroke="' + HDM_NET + '" stroke-width="11" stroke-linecap="round"/><path d="M6 6L58-34" stroke="#F6C98A" stroke-width="7.6" stroke-linecap="round"/><path d="M-14-10L18 20" stroke="' + HDM_NET + '" stroke-width="13" stroke-linecap="round"/><path d="M-14-10L18 20" stroke="' + HD_NHAN + '" stroke-width="9.6" stroke-linecap="round"/><path d="M-20-4l-6 8M-12 3l-6 8M-4 11l-6 8M4 19l-6 8" stroke="' + HDM_NET + '" stroke-width="2.4" stroke-linecap="round"/>'); }
var HDM_HINH = {
  tu_xem: function () { return hdmTu({ man: 1, dx: -30 }) + hdmPhim(262, 60, '°C', [[142, 88], [176, 60], [236, 60]]); },
  tu_xep: function () { return hdmTu({ mo: 1, hang: 1, dx: 20 }); },
  tu_dong: function () { return hdmTu({ dx: -10 }) + hdmMui('M40 172C48 150 62 138 84 134'); },
  tu_chuyen: function () { return hdmTu({ mo: 1, hang: 1, dx: -8 }) + '<g transform="translate(94 28)">' + hdmHop(-18, -14, -6, 36, 30, 22, ['#FFE2B8', '#F6C98A', '#E0A95C']) + '</g>' + hdmMui('M182 92C206 72 232 76 246 102'); },
  tu_rut: function () { return hdmTu({ so: '', dx: -30 }) + hdmPhich(244, 176); },
  tu_cam: function () { return hdmTu({ man: 1, dx: -30 }) + hdmPhich(234, 166, 1); },
  luoi_rut: function () { return hdmTu({ so: '', khoang: 0, dx: 34 }) + '<g transform="translate(-28 12)">' + hdmLuoi(-38, 50, 34, 50, 26) + '</g>' + hdmMui('M150 74C136 62 116 62 104 74'); },
  luoi_rua: function () { return hdmChau('<g transform="translate(0 0)">' + hdmLuoi(-44, 2, -4, 84, 46) + '</g>') + hdmGiot([[70, 34], [92, 20], [250, 60]]) + hdmNhan(238, 26, 'Dưới 40°C'); },
  luoi_kho: function () { return hdmDa([[-64, -20, -30], [76, -20, -30], [76, 40, -30], [-64, 40, -30]], 'rgba(31,42,48,.10)', 'none') + hdmLuoi(-60, 4, -30, 112, 62) + hdmMui('M214 40C232 34 236 52 254 44') + hdmMui('M222 64C240 58 244 76 262 68') + hdmMui('M214 88C232 82 236 100 254 92'); },
  luoi_lap: function () { return hdmTu({ so: '', dx: 34 }) + '<g transform="translate(-28 12)">' + hdmLuoi(-38, 50, 34, 50, 26) + '</g>' + hdmMui('M104 72C116 58 138 58 152 72'); },
  dan_nong: function () { return hdmDan(1) + '<g transform="translate(152 96)"><path d="M10 6L74-44" stroke="' + HDM_NET + '" stroke-width="12" stroke-linecap="round"/><path d="M10 6L74-44" stroke="' + HD_NHAN + '" stroke-width="8.6" stroke-linecap="round"/><path d="M-12-14L18 24" stroke="' + HDM_NET + '" stroke-width="13" stroke-linecap="round"/><path d="M-12-14L18 24" stroke="#fff" stroke-width="9.6" stroke-linecap="round"/><path d="M-20-8l-8 6M-13 1l-8 6M-6 10l-8 6M1 19l-8 6M8 28l-8 6" stroke="' + HDM_NET + '" stroke-width="2.2" stroke-linecap="round"/></g>' + hdmMui('M44 84v56') + hdmMui('M58 148V92'); },
  gioang: function () { return hdmTu({ mo: 1, gio: 1, dx: 24 }) + hdmKhan(-41, 66, 32).replace('translate(', 'translate(24 0) translate('); },
  tu_long: function () { return hdmTu({ mo: 1, long: 1, dx: 24 }); },
  ke_rua: function () { var b = ''; for (var i = 0; i < 9; i++) b += hdmNet([[-52 + i * 13, -26, 12], [-52 + i * 13, 26, 12]], 2); return hdmChau('') + '<g transform="translate(0 -26)">' + hdmDa([[-56, -28, 12], [56, -28, 12], [56, 28, 12], [-56, 28, 12]], 'rgba(79,219,242,.35)', HDM_NET, 3) + b + '</g>' + hdmGiot([[84, 104], [160, 134], [222, 108]]); },
  khay_xa: function () { return hdmDa([[-60, -40, -30], [80, -40, -30], [80, 50, -30], [-60, 50, -30]], 'rgba(31,42,48,.10)', 'none') + hdmDa([[-66, -44, -30], [66, -44, -30], [66, 44, -30], [-66, 44, -30]], '#C9F3FA') + hdmMatY(-66, 66, -44, -30, -8, '#EEF3F3') + hdmMatX(-66, -44, 44, -30, -8, '#fff') + hdmKhan(0, 0, -18) + hdmMatY(-66, 66, 44, -30, -8, 'rgba(255,255,255,.86)') + hdmMatX(66, -44, 44, -30, -8, 'rgba(227,234,235,.9)') + hdmMui('M112 78C140 60 178 60 206 80'); },
  tu_ngoai: function () { return hdmTu({ dx: -10 }) + hdmKhan(0, 25, -8).replace('translate(', 'translate(-10 0) translate(') + hdmMui('M92 176C104 190 122 200 142 204'); },
  da_bam: function () { return hdmTu({ mo: 1, da: 1, so: '', dx: 0 }) + hdmGiot([[150, 118], [172, 138], [194, 146]]) + '<g transform="translate(264 66)"><circle r="26" fill="#fff" stroke="#C2361F" stroke-width="4"/><path d="M-10 12L6-12l5 4L-5 16z" fill="#E3EAEB" stroke="' + HDM_NET + '" stroke-width="1.6"/><path d="M-18-18L18 18" stroke="#C2361F" stroke-width="4"/></g>'; },
  lo_nguoi: function () { return hdmLo({ mo: 1, so: '', dx: 0 }) + hdmPhich(252, 184) + hdmNhan(236, 24, 'Dưới 40°C'); },
  lo_dang: function () { return hdmLo({ man: 1, dx: -28 }) + hdmPhim(262, 66, '°C', [[164, 94], [196, 66], [236, 66]]); },
  lo_khay: function () { return hdmLo({ mo: 1, khay: 1, dx: 18 }); },
  lo_mo: function () { return hdmLo({ mo: 1, khay: 1, dx: 26 }) + hdmMui('M58 92C48 80 62 70 52 56') + hdmMui('M78 78C68 66 82 56 72 42'); },
  lo_long: function () { return hdmLo({ mo: 1, long: 1, dx: 18 }) + hdmKhanO(18, -14, 10, -30); },
  lo_kinh: function () { return hdmLo({ mo: 1, kinh: 1, dx: 26 }) + hdmKhanO(26, -46, 58, 0).replace(HD_NHAN, '#fff'); },
  lo_gioang: function () { return hdmLo({ mo: 1, gio: 1, dx: 18 }) + hdmKhanO(18, 22, 24, 6); },
  lo_quat: function () { return hdmLo({ mo: 1, quat: 1, so: '', dx: 10 }) + hdmCam(270, 48, 'nuoc'); },
  ls_nguoi: function () { return hdmLoSan({ mo: 1, dx: -4 }) + hdmPhich(258, 192) + hdmNhan(236, 24, 'Dưới 40°C'); },
  ls_dang: function () { return hdmLoSan({ man: 1, dx: -6 }); },
  ls_mo: function () { return hdmLoSan({ mo: 1, khay: 1, man: 1, dx: 14 }) + hdmMui('M52 132L84 114'); },
  ls_quet: function () { return hdmDich(20, 0, hdmLoSan({ mo: 1, da: 1 }) + hdmChoi().split('#4FDBF2').join('#fff')); },
  ls_lau: function () { return hdmDich(20, 0, hdmLoSan({ mo: 1 }) + hdmChoi(1)) + hdmCam(274, 34, 'nuoc'); },
  ls_kinh: function () { return hdmLoSan({ kinh: 1, dx: 4 }) + hdmKhanO(4, -14, 30, 18).replace(HD_NHAN, '#fff'); },
  tr_rut: function () { return hdmMayTron({ dx: -16 }) + hdmPhich(244, 184); },
  tr_do: function () { return hdmMayTron({ coi: 1, dx: 22 }) + '<g transform="translate(66 64) rotate(28)"><path d="M-24-26h48l-6 52h-36z" fill="#C9F3FA" stroke="' + HDM_NET + '" stroke-width="1.8" stroke-linejoin="round"/><ellipse cy="-26" rx="24" ry="8" fill="#fff" stroke="' + HDM_NET + '" stroke-width="1.8"/></g>' + hdmMui('M90 62C108 62 116 72 122 92') + hdmNhan(72, 128, 'Nước trước'); },
  tr_chup: function () { return hdmMayTron({ chup: 1, bot: 1, dx: 0 }) + hdmMui('M62 62V108'); },
  tr_vet: function () { return hdmMayTron({ bot: 1, dx: 22 }) + '<g transform="translate(134 122) rotate(-38)"><path d="M-8-4H-66" stroke="' + HDM_NET + '" stroke-width="8" stroke-linecap="round"/><path d="M-8-4H-66" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M-10-16h22c8 0 8 24 0 24h-22z" fill="' + HD_NHAN + '" stroke="' + HDM_NET + '" stroke-width="1.6"/></g>'; },
  tr_lau: function () { return hdmMayTron({ dx: 0 }) + hdmKhanO(-6, 0, 30, 4) + hdmMui('M78 150C92 172 140 182 176 162'); },
  tr_moc: function () { return hdmChau('') + hdmMoc(130, 78, HD_NHAN) + hdmDich(196, 90, '<ellipse rx="34" ry="19" fill="#DDE6E7" stroke="' + HDM_NET + '" stroke-width="1.6"/><path d="M-34 0c2 22 12 32 34 32s32-10 34-32c-6 25-62 25-68 0z" fill="#fff" stroke="' + HDM_NET + '" stroke-width="1.6"/>') + hdmGiot([[92, 40], [232, 44], [158, 26]]); },
  tr_than: function () { return hdmMayTron({ than: 1, dx: -6 }) + hdmCam(264, 44, 'nuoc'); },
  cb_rut: function () { return hdmMayCan({ dx: -2, dy: -8 }) + hdmPhich(250, 192); },
  cb_phu: function () { return hdmMayCan({ ap: 1, bot: 1 }) + hdmMui('M52 44C70 34 88 46 92 66'); },
  cb_khe: function () { return hdmMayCan({ num: 1, dy: 4 }) + hdmPhim(56, 190, 'Độ dày', [[127, 112], [98, 150], [72, 174]]); },
  cb_dua: function () { return hdmMayCan({ bot: 1 }) + hdmMui('M196 182L240 206') + hdmMui('M226 192L182 168') + hdmCam(262, 60, 'tay'); },
  cb_gap: function () { return hdmMayCan({ gap: 1, dy: 6 }) + hdmMui('M258 128C258 92 240 70 214 58') + hdmMui('M46 120C48 84 72 54 100 44'); },
  cb_choi: function () { return hdmMayCan({ bang: 1 }) + hdmCo(212, 148) + hdmCam(56, 180, 'nuoc'); },
  cb_dao: function () { return hdmMayCan({ dx: -30, dy: 8 }) + hdmDich(66, -48, hdmHop(-6, -40, 0, 5, 78, 16, [HD_NHAN, '#23A9C2', HD_NHAN])) + hdmMui('M168 88C172 68 180 60 192 56') + hdmNhan(248, 100, 'Lưỡi bén'); },
  cb_truc: function () { return hdmMayCan({ truc: 1, dy: 4 }) + hdmKhanO(0, 40, 6, 22).replace(HD_NHAN, '#fff'); },
  cb_than: function () { return hdmMayCan({ than: 1, gap: 1 }) + hdmCam(264, 180, 'nuoc'); },
  tr_thu: function () { return hdmMayTron({ chup: 1, dx: 0 }) + hdmMui('M62 62V108'); },
  cb_thu: function () { return hdmMayCan({ bang: 1 }) + hdmMui('M196 182L240 206') + hdmMui('M226 192L182 168') + hdmCam(262, 60, 'tay'); },
  dat_ban: function () { return hdmHop(-86, -80, -12, 172, 190, 10, ['#fff', '#EEF3F3', '#DDE6E7']) + hdmCan(); },
  bat_can: function () { return hdmCan({ man: 1 }) + hdmPhim(262, 182, 'ZERO', [[150, 158], [186, 182], [232, 182]]); },
  tru_bi: function () { var k = hdmKhay(); return hdmCan({ man: 1 }) + k.sau + k.truoc + hdmPhim(262, 182, 'TARE', [[150, 158], [186, 182], [232, 182]]); },
  lay_mau: function () { var k = hdmKhay(); return hdmCan({ so: '10', phim: 1 }) + k.sau + hdmMon(10) + k.truoc + hdmPhim(200, 192, '10', [[150, 158], [180, 184]]) + hdmPhim(268, 192, 'SMPL', [[219, 192], [238, 192]]); },
  dem: function () { var k = hdmKhay(20); return hdmCan({ so: '128', man: 1 }) + k.sau + hdmMon(18) + k.truoc; },
  doi_mon: function () { return hdmCan({ so: '0' }) + hdmMon(4) + '<g transform="translate(96 -34)">' + hdmHop(-10, -10, 0, 20, 20, 20, ['#FFE2B8', '#F6C98A', '#E0A95C']) + '</g>' + hdmMui('M236 66C222 44 196 40 178 52'); },
  rut_dien: function () { return hdmCan({ so: '' }) + '<path d="M76 146C46 150 34 176 58 190" fill="none" stroke="' + HDM_NET + '" stroke-width="3"/><g transform="translate(66 194) rotate(20)"><rect x="-8" y="-9" width="24" height="18" rx="4" fill="' + HD_NHAN + '" stroke="' + HDM_NET + '" stroke-width="1.6"/><path d="M16-4h9M16 4h9" stroke="' + HDM_NET + '" stroke-width="2.4"/></g>'; },
  lau_mat: function () { return hdmCan({ so: '' }) + hdmKhan(0, 0, 40) + hdmMui('M108 50C138 28 178 28 208 50'); },
  lau_phim: function () { return hdmCan({ so: '' }) + hdmKhan(20, 78, 14) + hdmMui('M70 186C92 202 122 208 150 202'); },
  khe: function () { return hdmCan({ so: '', khe: 1 }) + hdmTron(244, 106, 26) + '<path d="M262 125l16 18" stroke="' + HDM_NET + '" stroke-width="5" stroke-linecap="round"/>'; },
  can_thu: function () { return hdmCan({ so: '1.000', man: 1 }) + hdmHop(-14, -14, 35, 28, 28, 34, ['#fff', HD_NHAN, '#23A9C2']) + hdmChuTruoc(0, 14, 46, '1 kg', 13); },
  don_can: function () { return hdmCan({ so: '0', man: 1 }) + '<g transform="translate(88 -20)">' + hdmHop(-20, -20, 0, 40, 40, 34) + '</g>' + hdmMui('M176 78C188 52 206 48 222 58'); },
  bao_hong: function () { return hdmCan({ so: '---', man: 1 }) + '<g transform="translate(262 92)"><rect x="-30" y="-52" width="60" height="112" rx="11" fill="#fff" stroke="' + HDM_NET + '" stroke-width="1.8"/><path d="M-9-44h18" stroke="' + HDM_NET + '" stroke-width="2" stroke-linecap="round"/><path d="M-20-24h40M-20-12h28M-20 0h34" stroke="#B9C6C8" stroke-width="3" stroke-linecap="round"/><rect x="-22" y="22" width="44" height="20" rx="10" fill="' + HDM_NET + '"/><text y="36" text-anchor="middle" font-size="9" font-weight="700" fill="#fff" font-family="inherit">Báo hỏng</text></g>'; }
};
/* Hình của một bước: ảnh Kho chụp thật thắng hình nét; không có gì thì ô nhắc chụp. Dấu số đặt theo phần trăm. THUẦN. */
/* Khung luôn 4:3 ở mọi cỡ, để dấu số (tính theo phần trăm) rơi đúng một chỗ dù hình to hay nhỏ. */
function hdmHinh(b, nho) {
  b = b || {};
  var v = HDM_HINH[b.hinh], dau = nho ? [] : (b.dau || []);
  /* Ảnh nằm đè lên hình nét: ảnh bị xoá thì tự lộ hình nét ra. */
  var trong = (v ? '<svg viewBox="18 2 288 216" role="img" aria-label="' + h(b.ten || '') + '" preserveAspectRatio="xMidYMid meet" style="width:100%;height:100%;display:block"><defs><marker id="hdm" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M1 1l7 4-7 4" fill="none" stroke="' + HDM_NET + '" stroke-width="1.8" stroke-linecap="round"/></marker></defs>' + v() + '</svg>'
    : '<div style="height:100%;display:flex;align-items:center;justify-content:center;font-size:13px;color:#4B5359;text-align:center;padding:4px">' + (nho ? 'Chưa ảnh' : 'Chưa có hình cho bước này') + '</div>') +
    (b.anh ? '<img src="' + h(b.anh) + '" alt="' + h(b.ten || '') + '" onerror="this.remove()"' + (nho ? '' : ' data-hdmto="' + h(b.anh) + '"') + ' style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block">' : '');
  return '<div style="position:relative;width:100%;aspect-ratio:4/3;background:' + HD_NEN + ';overflow:hidden">' + trong + dau.map(function (d, i) {
    return '<span style="position:absolute;left:' + (+d.x) + '%;top:' + (+d.y) + '%;transform:translate(-50%,-50%);width:26px;height:26px;border-radius:50%;background:#121619;color:#fff;border:2px solid #fff;box-sizing:border-box;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center">' + (i + 1) + '</span>';
  }).join('') + '</div>';
}
/* Danh sách bài của một máy: mỗi việc một thẻ có hình. THUẦN. xem: { mã bài: 1 }. */
/* Bài máy soạn, chưa đối chiếu máy thật: nói rõ ở cả danh sách lẫn trong bài. THUẦN. */
function hdmNhap(co) {
  return co ? '<div style="padding:10px 12px;margin:8px 0;border-radius:14px;background:#FFF1DC;color:#7A3306;font-size:14px;line-height:1.45"><b>Chưa đối chiếu với máy thật.</b> Khác sách kèm máy hoặc nhãn chất tẩy thì làm theo sách, nhãn.</div>' : '';
}
function hdmDanhSach(hd, xem) {
  return hdmNhap((hd || []).some(function (x) { return x.nhap; })) + (hd || []).map(function (x, i) {
    var da = xem && xem[x.k], b0 = (x.buoc || []).filter(function (b) { return b.anh || b.hinh; })[0] || (x.buoc || [])[0];
    return '<div role="button" tabindex="0" data-phim="1" data-hdbai="' + i + '" style="display:flex;gap:12px;align-items:center;min-height:76px;padding:9px 0;cursor:pointer' + (i ? ';border-top:1px solid rgba(18,22,25,.10)' : '') + '">' +
      '<div style="flex:none;width:88px;border-radius:12px;overflow:hidden">' + hdmHinh(b0, 1) + '</div>' +
      '<div style="flex:1;min-width:0"><div style="font-size:15.5px;font-weight:700;line-height:1.3">' + h(x.ten) + '</div>' +
      '<div style="font-size:13px;color:#4B5359;margin-top:3px;line-height:1.4">' + h([x.khi, (x.buoc || []).length + ' bước'].filter(Boolean).join(' · ')) + '</div></div>' +
      (da ? tbiChipChu('g', 'Đã xem') : '<span style="flex:none;color:#4B5359;font-size:22px">&#8250;</span>') + '</div>';
  }).join('');
}
var HDMX = null, HDM_KIEU = 0; /* 0: từng bước, vuốt ngang (mặc định, anh Việt chọn 31/12/2026 19:19 "Làm theo mẫu 3 ấy. Xem kiểu ngang"); 1: cả bài cuộn dọc. Nhớ lựa chọn trong phiên. */
/* n: { hd, i, xem, may, bao } bao = gọi khi bấm Báo hỏng (không có thì không hiện nút). */
function hdmMo(n) { HDMX = { hd: n.hd, i: n.i, b: 0, ca: HDM_KIEU, xem: n.xem || {}, bao: n.bao || null, sua: n.sua || null }; go(scrHdmXem); }
function hdmGan(bx, hd, xem, bao, sua) {
  bx.querySelectorAll('[data-hdbai]').forEach(function (o) { o.onclick = function () { hdmMo({ hd: hd, i: +o.getAttribute('data-hdbai'), xem: xem, bao: bao, sua: sua }); }; });
}
function hdmSo(n, dam) { return '<span style="flex:none;width:26px;height:26px;border-radius:50%;background:' + (dam ? '#121619' : '#fff') + ';color:' + (dam ? '#fff' : '#121619') + ';border:1.5px solid #121619;box-sizing:border-box;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center">' + n + '</span>'; }
/* Phần chữ dưới hình của một bước: dấu số khớp hình, một ô Cẩn thận. THUẦN. */
function hdmChu(b) {
  return (b.mo_ta ? '<div style="font-size:16px;line-height:1.5;color:#1F2A30;margin-top:6px">' + h(b.mo_ta) + '</div>' : '') +
    (b.dau || []).map(function (d, i) { return d.chu ? '<div style="display:flex;gap:10px;align-items:flex-start;margin-top:9px">' + hdmSo(i + 1, 1) + '<div style="font-size:15px;line-height:1.45;padding-top:2px">' + h(d.chu) + '</div></div>' : ''; }).join('') +
    (b.can_than ? '<div style="display:flex;gap:10px;align-items:flex-start;margin-top:12px;padding:10px 12px;border-radius:14px;background:#FFF1DC;color:#7A3306;font-size:14.5px;line-height:1.45"><b aria-hidden="true" style="flex:none;font-size:17px;line-height:1.2">!</b><div><b>Cẩn thận: </b>' + h(b.can_than) + '</div></div>' : '');
}
/* Dưới hình: ảnh Lúc bẩn để so, nút chụp ảnh thật (chỉ người sửa được mới thấy). THUẦN. */
function hdmDuoiHinh(b, i, sua) {
  return (b.anh_ban ? '<div style="display:flex;gap:10px;align-items:center;margin-top:10px"><img src="' + h(b.anh_ban) + '" alt="Lúc bẩn" data-hdmto="' + h(b.anh_ban) + '" onerror="this.parentNode.remove()" style="flex:none;width:96px;aspect-ratio:4/3;object-fit:cover;border-radius:12px"><div style="font-size:14px;line-height:1.45;color:#4B5359"><b style="color:#C2361F">Lúc bẩn</b> trông thế này. Lau tới khi giống hình trên.</div></div>' : '') +
    (sua ? '<button type="button" data-hdmchup="' + i + '" style="min-height:44px;border:0;background:transparent;font:inherit;font-size:14px;font-weight:700;color:#0A7186;padding:4px 0">' + (b.anh ? 'Chụp lại ảnh thật' : 'Chụp ảnh thật thay hình vẽ') + '</button>' : '');
}
function hdmCuoi(x, bao) {
  var b = '';
  if ((x.dat || []).length) b += '<div class="sec">Đạt khi</div><div class="card" style="padding:6px 16px">' + x.dat.map(function (d) {
    return '<div style="display:flex;gap:10px;align-items:flex-start;padding:8px 0"><span aria-hidden="true" style="flex:none;width:24px;height:24px;border-radius:50%;background:#116B4A;color:#fff;font-size:14px;font-weight:700;display:flex;align-items:center;justify-content:center">&#10003;</span><div style="font-size:15px;line-height:1.5">' + h(d) + '</div></div>'; }).join('') + '</div>';
  if ((x.loi || []).length) b += '<div class="sec">Nếu gặp</div><div class="card" style="padding:4px 16px">' + x.loi.map(function (d, i) {
    return '<div style="padding:10px 0' + (i ? ';border-top:1px solid rgba(18,22,25,.10)' : '') + '"><div style="font-size:15px;font-weight:700">' + h(d.gap) + '</div><div style="font-size:14.5px;line-height:1.5;color:#4B5359;margin-top:2px">' + h(d.lam) + '</div></div>'; }).join('') +
    (bao ? '<button class="btn gh" id="hdBao" style="width:100%;margin:6px 0 10px;' + TBI_NUT + '">Báo hỏng máy này</button>' : '') + '</div>';
  return b;
}
/* Kiểu ngang: đang ở bước b thì đổi chữ, vạch, nút ở chân, không vẽ lại màn nên vuốt không giật. */
function hdmO(id) { return document.getElementById(id); }
function hdmThanh(s) {
  var n = s.hd[s.i].buoc.length, o = hdmO('hdDem'), v = hdmO('hdVach'), l = hdmO('hdLui'), t = hdmO('hdTiep');
  if (s.b >= n) s.xem[s.hd[s.i].k] = 1;
  if (o) o.textContent = s.b >= n ? 'Kiểm lại' : 'Bước ' + (s.b + 1) + ' trên ' + n;
  if (v) Array.from(v.children).forEach(function (x, i) { x.style.background = i <= s.b ? '#121619' : 'rgba(18,22,25,.14)'; });
  if (l) l.disabled = !s.b;
  if (t) t.textContent = s.b >= n ? 'Xong' : (s.b === n - 1 ? 'Kiểm lại' : 'Bước tiếp');
}
function hdmToi(s, b, ngay) {
  s.b = Math.max(0, Math.min(b, s.hd[s.i].buoc.length));
  hdmThanh(s);
  var r = hdmO('hdRay'), o = r && r.children[s.b];
  if (o && r.scrollTo) r.scrollTo({ left: o.offsetLeft - r.children[0].offsetLeft, behavior: ngay ? 'auto' : 'smooth' });
}
/* Màn con của scrTbiCt: xem một bài hướng dẫn, từng bước vuốt ngang hoặc cả bài theo trục dọc. scrTsNhan cũng mở màn này. */
function scrHdmXem() {
  var s = HDMX; if (!s) return back();
  var x = s.hd[s.i], ds = x.buoc || [], n = ds.length, b = '';
  var dong = function (nhan, v) { return v ? '<div style="font-size:14px;line-height:1.5;color:#4B5359;padding-top:6px"><b style="color:#121619">' + nhan + ':</b> ' + h(v) + '</div>' : ''; };
  var can = hdmNhap(x.nhap) + dong('Khi nào', x.khi) + dong('Cần có', (x.can || []).join(', '));
  var doi = '<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin:0 16px 8px;min-height:44px"><div id="hdDem" style="font-size:14px;font-weight:700;color:#4B5359">' + n +
    ' bước</div><button type="button" id="hdCa" style="min-height:44px;border:0;background:transparent;font:inherit;font-size:14px;font-weight:700;color:#0A7186;padding:0 4px">' + (s.ca ? 'Xem từng bước' : 'Xem cả bài') + '</button></div>';
  if (s.ca) {
    s.xem[x.k] = 1;
    b = doi + '<div class="card" style="padding:8px 16px 14px">' + can + ds.map(function (d, i) {
      return '<div style="display:flex;gap:12px;margin-top:14px"><div style="flex:none;display:flex;flex-direction:column;align-items:center">' + hdmSo(i + 1, 1) + (i < n - 1 ? '<div style="flex:1;width:2px;background:rgba(18,22,25,.16);margin-top:6px"></div>' : '') + '</div>' +
        '<div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:700;line-height:1.35;padding-top:2px">' + h(d.ten) + '</div><div style="border-radius:14px;overflow:hidden;margin-top:8px">' + hdmHinh(d) + '</div>' + hdmChu(d) + hdmDuoiHinh(d, i, s.sua) + '</div></div>';
    }).join('') + '</div>' + hdmCuoi(x, s.bao);
  } else {
    /* Tấm kế ló mép phải để người xem biết là vuốt được. */
    var tam = function (v) { return '<div style="flex:0 0 calc(100% - 20px);min-width:0;scroll-snap-align:start;scroll-snap-stop:always">' + v + '</div>'; };
    b = doi + '<div id="hdVach" style="display:flex;gap:5px;margin:0 16px 10px" aria-hidden="true">' + ds.concat(0).map(function () { return '<div style="flex:1;height:5px;border-radius:3px"></div>'; }).join('') + '</div>' +
      '<div id="hdRay" style="display:flex;gap:10px;align-items:flex-start;overflow-x:auto;scroll-snap-type:x mandatory;scroll-padding:0 24px;margin:0 -12px;padding:0 24px 14px;scrollbar-width:none;-webkit-overflow-scrolling:touch">' + ds.map(function (d, i) {
        return tam('<div class="card" style="padding:0;margin:0;overflow:hidden">' + hdmHinh(d) + '<div style="padding:14px 16px 16px"><div style="font-size:20px;font-weight:700;line-height:1.28">' + h(d.ten) + '</div>' + hdmChu(d) + (i ? '' : can) + hdmDuoiHinh(d, i, s.sua) + '</div></div>');
      }).join('') + tam(hdmCuoi(x, s.bao) || '<div class="card" style="padding:16px;margin:0;font-size:15px">Hết bài.</div>') + '</div>';
  }
  var tiep = s.i < s.hd.length - 1;
  var bx = frame(x.ten, b, { footer: '<div style="display:flex;gap:10px"><button class="btn gh" id="hdLui" style="flex:1;margin:0">' + (s.ca ? 'Về danh sách' : 'Trước') + '</button><button class="btn" id="hdTiep" style="flex:1.6;margin:0">' + (s.ca && tiep ? 'Bài tiếp theo' : 'Xong') + '</button></div>' });
  var nut = function (id, fn) { var o = hdmO(id); if (o) o.onclick = fn; };
  nut('hdCa', function () { s.ca = HDM_KIEU = s.ca ? 0 : 1; s.b = 0; scrHdmXem(); });
  nut('hdLui', function () { if (s.ca) return back(); hdmToi(s, s.b - 1); });
  nut('hdTiep', function () {
    if (s.ca && tiep) { s.i++; s.b = 0; return scrHdmXem(); }
    if (s.ca || s.b >= n) return back();
    hdmToi(s, s.b + 1);
  });
  nut('hdBao', function () { s.bao(); });
  bx.querySelectorAll('[data-hdmto]').forEach(function (o) { o.onclick = function () { rndXemAnh(o.getAttribute('data-hdmto')); }; });
  bx.querySelectorAll('[data-hdmchup]').forEach(function (o) { o.onclick = function () { s.sua(s, +o.getAttribute('data-hdmchup')); }; });
  if (s.ca) return;
  hdmToi(s, s.b, 1);
  var ray = hdmO('hdRay'), cho = null;
  if (ray) ray.onscroll = function () { /* vuốt tay: chờ dừng hẳn rồi mới đổi số bước, bấm nút liền tay không bị kéo lùi */
    clearTimeout(cho);
    cho = setTimeout(function () {
      if (HDMX !== s || hdmO('hdRay') !== ray || !ray.children[1]) return;
      var rong = ray.children[1].offsetLeft - ray.children[0].offsetLeft;
      if (rong > 0) { s.b = ray.scrollLeft + ray.clientWidth >= ray.scrollWidth - 2 ? n : Math.min(n, Math.round(ray.scrollLeft / rong)); hdmThanh(s); }
    }, 90);
  };
}
/* Lưu cả bộ bài của máy (máy chủ áp cho mọi máy cùng hãng, model). Trả dữ liệu máy mới, hỏng thì null. */
async function tbiHdLuu(may, bai, ban, dau) {
  busy(1);
  try { var r = await api('vagabond.bao_tri.luu_huong_dan', { name: may, du_lieu: JSON.stringify(bai), ban: ban }); busy(0); return r; }
  catch (e) { busy(0); if (tbiConDung(dau)) baoTin(errMsg(e)); else toast(errMsg(e), 6000); return null; }
}
/* THUẦN: gắn ảnh thật vào bước. Dấu số của hình vẽ không khớp ảnh nên bỏ, chữ của dấu dồn vào cách làm. */
function tbiHdGanAnh(b, u) {
  /* Ảnh mới thì vị trí số không còn đúng: chữ của số dồn vào cách làm. Dồn không vừa thì giữ nguyên số để Kho đặt lại. */
  var chu = [b.mo_ta].concat((b.dau || []).map(function (x) { return x.chu; })).filter(Boolean).join(' ');
  if (chu.length <= 300) { b.mo_ta = chu; b.dau = []; }
  b.anh = u;
  return b;
}
/* Đang xem bài mà bấm Chụp ảnh thật: chụp xong lưu luôn, khỏi mở màn sửa. */
async function tbiHdChup(s, i) {
  var d = TBI.d, dau = tbiDau(false), u = await tbiChupAnh();
  if (!u || !tbiConDung(dau) || HDMX !== s) return;
  var bai = JSON.parse(JSON.stringify(s.hd));
  tbiHdGanAnh(bai[s.i].buoc[i], u);
  var r = await tbiHdLuu(d.name, bai, d.huong_dan_ban, dau);
  if (!r) return;
  if (TBI.d === d) TBI.d = r;
  if (!tbiConDung(dau) || HDMX !== s) return toast('Đã lưu ảnh.', 3500);
  s.hd = r.huong_dan;
  toast('Đã lưu ảnh cho bước ' + (i + 1) + '.', 3500);
  scrHdmXem();
}
function tbiMoHd(d) {
  tbiDau(true);
  var hd = d.huong_dan || [];
  sheet('Sửa bài nào?', hd.map(function (x, i) { return { value: i, label: x.ten, phu: (x.buoc || []).length + ' bước', icon: '📘' }; })
    .concat([{ value: -1, label: 'Thêm bài mới', phu: 'Ví dụ: Vệ sinh cối đánh, Thay lưới lọc', icon: '➕' }]), '', function (it) {
    var bai = JSON.parse(JSON.stringify(hd)), i = it.value;
    if (i < 0) { bai.push({ k: '', ten: '', khi: '', can: [], buoc: [{}], dat: [], loi: [] }); i = bai.length - 1; }
    TBI.hd = { may: d.name, ten: d.ten_may, model: d.hang && d.model ? d.hang + ' ' + d.model : '', ban: d.huong_dan_ban || '', bai: bai, i: i };
    go(function () { return scrTbiHd(d.name); });
  });
}
function tbiHdTach(v) { return String(v || '').split('\n').map(function (x) { return x.trim(); }).filter(Boolean); }
function tbiDocHd() {
  var f = TBI.hd; if (!f || !document.getElementById('tbiHdTen')) return;
  var x = f.bai[f.i], v = function (id) { var o = document.getElementById(id); return o ? o.value : ''; };
  x.ten = v('tbiHdTen'); x.khi = v('tbiHdKhi'); x.can = v('tbiHdCan').split(',').map(function (c) { return c.trim(); }).filter(Boolean);
  var doi = document.getElementById('tbiHdDoi'); if (doi) x.nhap = doi.checked ? 0 : 1;
  x.dat = tbiHdTach(v('tbiHdDat'));
  x.loi = tbiHdTach(v('tbiHdLoi')).map(function (c) { var k = c.indexOf(':'); return k < 0 ? { gap: c, lam: '' } : { gap: c.slice(0, k).trim(), lam: c.slice(k + 1).trim() }; });
  x.buoc.forEach(function (b, i) {
    if (!document.getElementById('tbiHdB' + i)) return;
    b.ten = v('tbiHdB' + i); b.mo_ta = v('tbiHdM' + i); b.can_than = v('tbiHdT' + i);
    (b.dau || []).forEach(function (d, j) { d.chu = v('tbiHdD' + i + '_' + j); });
  });
}
/* Màn con của scrTbiCt: sửa một bài hướng dẫn. Kho chụp ảnh từng bước, chạm lên ảnh để đánh số. */
function scrTbiHd(may) {
  var kp = tbiHdKhoiPhuc; tbiHdKhoiPhuc = null;
  if (kp && kp.may && kp.bai) TBI.hd = kp;
  var f = TBI.hd;
  if (!f || (may && f.may !== may)) return go(scrTbi, true);
  var x = f.bai[f.i], n = x.buoc.length;
  var o = function (id, v, goi, dai) { return '<input class="nt" id="' + id + '" maxlength="' + dai + '" placeholder="' + h(goi) + '" value="' + h(v || '') + '" style="height:46px">'; };
  var ta = function (id, v, goi, dai, hang) { return '<textarea class="nt" id="' + id + '" rows="' + hang + '" maxlength="' + dai + '" placeholder="' + h(goi) + '" style="line-height:1.5">' + h(v || '') + '</textarea>'; };
  var nho = function (k, chu, tat) { return '<button type="button" class="btn gh" data-hdsua="' + k + '"' + (tat ? ' disabled' : '') + ' style="flex:1 1 0;margin:0;font-size:14px;padding:0 6px;min-height:44px">' + chu + '</button>'; };
  var b = '<div class="card" style="padding:12px 14px">' + (f.model ? '<div style="font-size:13.5px;color:#4B5359;line-height:1.5">Áp cho mọi máy ' + h(f.model) + '.</div>' : '') +
    tbiNhan('Tên bài', 'một việc, bắt đầu bằng động từ') + o('tbiHdTen', x.ten, 'Ví dụ: Lau cân cuối ca', 60) +
    tbiNhan('Khi nào làm') + o('tbiHdKhi', x.khi, 'Ví dụ: Cuối ca, hoặc khi dính bột', 80) +
    tbiNhan('Cần có', 'ngăn bằng dấu phẩy') + o('tbiHdCan', (x.can || []).join(', '), 'Ví dụ: khăn mềm, cọ nhỏ', 400) +
    (x.nhap == null ? '' : '<label style="display:flex;gap:10px;align-items:center;min-height:44px;margin-top:10px;font-size:15px;line-height:1.4"><input type="checkbox" id="tbiHdDoi" style="width:24px;height:24px;flex:none"' + (x.nhap ? '' : ' checked') + '> Đã đối chiếu bài này với máy thật, sách kèm máy</label>') + '</div>';
  b += x.buoc.map(function (d, i) {
    return '<div class="sec">Bước ' + (i + 1) + '</div><div class="card" style="padding:12px 14px">' +
      '<div data-hddau="' + i + '" style="border-radius:14px;overflow:hidden' + (d.anh ? ';cursor:crosshair' : '') + '">' + hdmHinh(d) + '</div>' +
      (d.anh ? '<div style="font-size:13px;color:#4B5359;margin-top:6px;line-height:1.45">Chạm lên ảnh để đánh số chỗ cần chú ý, tối đa 4 số.</div>' : '') +
      '<div style="display:flex;gap:8px;margin-top:8px">' + nho('anh:' + i, d.anh ? 'Đổi ảnh' : 'Chụp ảnh thật') + (d.anh ? nho('boanh:' + i, d.hinh ? 'Dùng hình vẽ' : 'Bỏ ảnh') : '') + nho('ban:' + i, d.anh_ban ? 'Bỏ ảnh bẩn' : 'Ảnh lúc bẩn') + '</div>' +
      (d.anh_ban ? '<img src="' + h(d.anh_ban) + '" alt="Lúc bẩn" style="width:96px;aspect-ratio:4/3;object-fit:cover;border-radius:12px;margin-top:8px">' : '') +
      (d.dau || []).map(function (c, j) { return '<div style="display:flex;gap:8px;align-items:center;margin-top:8px">' + hdmSo(j + 1, 1) + '<div style="flex:1;min-width:0">' + o('tbiHdD' + i + '_' + j, c.chu, 'Chỗ này làm gì', 120) + '</div>' +
        '<button type="button" data-hdsua="bodau:' + i + ':' + j + '" aria-label="Bỏ số ' + (j + 1) + '" style="flex:none;width:44px;height:44px;border:0;background:transparent;font-size:20px;color:#4B5359">&times;</button></div>'; }).join('') +
      tbiNhan('Tên bước') + o('tbiHdB' + i, d.ten, 'Ví dụ: Lau khe quanh mặt cân', 80) +
      tbiNhan('Cách làm') + ta('tbiHdM' + i, d.mo_ta, 'Một hai câu ngắn', 300, 3) +
      tbiNhan('Cẩn thận', 'chỉ ghi khi dễ hỏng máy, dễ bị thương') + o('tbiHdT' + i, d.can_than, 'Ví dụ: Không xịt nước', 200) +
      '<div style="display:flex;gap:8px;margin-top:10px">' + nho('len:' + i, 'Lên', !i) + nho('xuong:' + i, 'Xuống', i === n - 1) + nho('bo:' + i, 'Bỏ bước', n < 2) + '</div></div>';
  }).join('');
  b += '<div style="margin:0 12px 12px"><button type="button" class="btn gh" data-hdsua="them" style="width:100%;margin:0">Thêm bước</button></div>' +
    '<div class="card" style="padding:12px 14px">' + tbiNhan('Đạt khi', 'mỗi dòng một dấu hiệu nhìn thấy được') + ta('tbiHdDat', (x.dat || []).join('\n'), 'Ví dụ: Bật lại, màn hình về 0', 1300, 3) +
    tbiNhan('Nếu gặp', 'mỗi dòng một lỗi, dấu hai chấm, cách làm') + ta('tbiHdLoi', (x.loi || []).map(function (c) { return c.gap + (c.lam ? ': ' + c.lam : ''); }).join('\n'), 'Ví dụ: Số nhảy liên tục: tắt quạt gần đó', 3000, 4) +
    (f.bai.length > 1 ? '<button type="button" class="btn gh" data-hdsua="bobai" style="width:100%;margin-top:12px">Bỏ cả bài này</button>' : '') + '</div>';
  var bx = frame('Sửa hướng dẫn', b, { footer: '<button class="btn" id="tbiHdOk" style="margin:0">Lưu hướng dẫn</button>' });
  var ve = function () { if (TBI.hd === f) scrTbiHd(f.may); };
  var luu = async function (bai) {
    var ok = document.getElementById('tbiHdOk'), dau = tbiDau(false);
    if (ok) ok.disabled = true;
    var r = await tbiHdLuu(f.may, bai, f.ban, dau);
    if (!r) { if (ok) ok.disabled = false; return; }
    if (TBI.hd === f) TBI.hd = null;
    if (!tbiConDung(dau)) return tbiLuuKhiDaRoi(r, 'Đã lưu hướng dẫn ' + f.ten + '.');
    TBI.d = r;
    toast('Đã lưu hướng dẫn.', 3500);
    go(scrTbiCt, true);
  };
  bx.querySelectorAll('[data-hddau]').forEach(function (q) {
    q.onclick = function (e) {
      tbiDocHd();
      var d = x.buoc[+q.getAttribute('data-hddau')], k = q.getBoundingClientRect();
      if (!d.anh || (d.dau || []).length >= 4 || !k.width || !k.height) return;
      d.dau = (d.dau || []).concat({ x: Math.round((e.clientX - k.left) / k.width * 1000) / 10, y: Math.round((e.clientY - k.top) / k.height * 1000) / 10, chu: '' });
      ve();
    };
  });
  bx.querySelectorAll('[data-hdsua]').forEach(function (q) {
    q.onclick = async function () {
      tbiDocHd();
      var p = q.getAttribute('data-hdsua').split(':'), viec = p[0], i = +p[1], d = x.buoc[i];
      var doi = function (c) { x.buoc[i] = x.buoc[c]; x.buoc[c] = d; };
      if (viec === 'them') { if (n >= 15) return toast('Bài dài quá 15 bước thì tách thành hai bài.', 5000); x.buoc.push({}); }
      if (viec === 'len') doi(i - 1);
      if (viec === 'xuong') doi(i + 1);
      if (viec === 'bo') x.buoc.splice(i, 1);
      if (viec === 'boanh') { d.anh = ''; d.dau = []; }
      if (viec === 'bodau') d.dau.splice(+p[2], 1);
      if (viec === 'ban' && d.anh_ban) { d.anh_ban = ''; return ve(); }
      if (viec === 'anh' || viec === 'ban') {
        var dau = tbiDau(false), u = await tbiChupAnh();
        if (!u || !tbiConDung(dau) || TBI.hd !== f) return;
        tbiDocHd();
        if (viec === 'ban') d.anh_ban = u; else tbiHdGanAnh(d, u);
      }
      if (viec === 'bobai') {
        if (!(await confirmSheet('Bỏ bài ' + (x.ten || 'này') + '?', 'Bài này sẽ mất ở mọi máy cùng model.', 'Bỏ bài'))) return;
        if (TBI.hd === f) luu(f.bai.filter(function (y) { return y !== x; }));
        return;
      }
      ve();
    };
  });
  var ok = document.getElementById('tbiHdOk');
  if (ok) ok.onclick = function () { tbiDocHd(); luu(f.bai); };
}
function scrTsNhan() {
  var n = TS.nhan;
  if (!n) return go(scrTbi, true);
  var r = n.r;
  var anh = [r.anh_giao_1, r.anh_giao_2].filter(Boolean);
  n.xem = n.xem || {};
  var hds = r.huong_dan || [], daXem = hds.filter(function (x) { return n.xem[x.k]; }).length, hd = hdmDanhSach(hds, n.xem), so = 0, buoc = function () { so++; return 'Bước ' + so + ' · '; };
  var b = '<div class="card" style="padding:12px 13px"><div style="font-size:17px;font-weight:700">' + h(r.ten_may) + '</div>' +
    '<div style="font-size:13.5px;color:#4b5563;line-height:1.5">' + h(r.ten_nguoi_giao) + ' giao lúc ' + h(tsNgay(r.giao_luc)) +
    (+r.gia_tri ? ' · giá trị ' + money(r.gia_tri) + ' đ' : '') + (r.han_tra ? ' · hạn trả ' + h(dmy(r.han_tra)) : ' · dùng thường xuyên') + '</div>' +
    (anh.length ? '<div style="display:flex;gap:8px;margin-top:8px">' + anh.map(function (u) {
      return '<a href="' + h(u) + '" target="_blank" rel="noopener"><img src="' + h(u) + '" alt="" style="width:88px;height:88px;object-fit:cover;border-radius:10px;border:1px solid #e5e7eb"></a>';
    }).join('') + '</div>' : '') +
    '</div><div class="sec">' + buoc() + 'Kiểm đủ món · ' + (1 + (r.mon_kem || []).length) + ' món</div><div class="card" style="padding:12px 13px">' +
    '<div style="font-size:14.5px;line-height:1.7">• ' + h(r.ten_may) + (r.mon_kem || []).map(function (m) { return '<br>• ' + h(m); }).join('') + '</div></div>' +
    (hd ? '<div class="sec">' + buoc() + 'Xem cách dùng, vệ sinh · ' + daXem + '/' + hds.length + '</div><div class="card" style="padding:4px 13px">' + hd + '</div>' : '') +
    '<div class="sec">' + buoc() + 'Cam kết khi nhận</div><div class="card" style="padding:12px 13px"><ol style="margin:0 0 0 18px;padding:0;font-size:14px;line-height:1.6;color:#1f2937">' +
    n.cam_ket.map(function (c) { return '<li style="margin-bottom:6px">' + h(c) + '</li>'; }).join('') + '</ol>' +
    '<label style="display:flex;gap:10px;align-items:flex-start;min-height:44px;margin-top:8px;font-size:15px;font-weight:700;line-height:1.45">' +
    '<input type="checkbox" id="tsDy" style="width:24px;height:24px;flex:none;margin-top:1px"' + (n.dong_y ? ' checked' : '') + '> Tôi đã kiểm đủ món và đồng ý các cam kết trên</label>' +
    '<div class="mut" style="font-size:13px;margin-top:6px;line-height:1.5">Bấm Nhận tài sản có giá trị như ký tên (Luật Giao dịch điện tử 2023). Máy ghi giờ, tài khoản, lập biên bản gửi email của bạn và Kế toán.</div></div>';
  var bx = frame('Nhận tài sản', b, { footer: '<button class="btn" id="tsNhanOk" style="margin:0' + (n.dong_y ? '' : ';opacity:.55') + '">Nhận tài sản</button>' });
  var c = bx.querySelector('#tsDy');
  if (c) c.onchange = function () { n.dong_y = c.checked ? 1 : 0; scrTsNhan(); };
  hdmGan(bx, hds, n.xem);
  var ok = document.getElementById('tsNhanOk');
  if (ok) ok.onclick = async function () {
    if (!n.dong_y) return toast('Tích ô Tôi đã kiểm đủ món và đồng ý trước.', 4000);
    var dau = tbiDau(false);
    ok.disabled = true; busy(1);
    try { var kq = await api('vagabond.tai_san_ban_giao.nhan', { ma: r.ma, dong_y: 1 }); busy(0); }
    catch (e) { busy(0); ok.disabled = false; return tbiConDung(dau) ? toast(errMsg(e), 6000) : null; }
    if (TS.nhan === n) TS.nhan = null;
    toast('Đã nhận ' + r.ten_may + '. Biên bản đã gửi email của bạn.', 6000);
    if (!tbiConDung(dau)) return;
    if (kq && kq.xem_may === 0) return go(function () { return scrHsns(); }, true);
    tbiMo(r.may);
  };
}

/* Thu về Kho: tích món còn đủ (mặc định đủ hết), chụp ảnh. Bỏ tích món nào là ghi Trả thiếu. */
function tsMoThu(d) {
  var dang = (d.ban_giao || {}).dang;
  if (!dang) return;
  tbiDau(true);
  TS.thu = { may: d.name, ma: dang.ma, r: dang, co: (dang.mon_kem || []).slice(), anh_tra: '', ghi_chu: '' };
  go(function () { return scrTsThu(d.name); });
}
function scrTsThu(may) {
  var kp = tsThuKhoiPhuc; tsThuKhoiPhuc = null;
  if (kp && kp.may && kp.r) TS.thu = kp;
  var t = TS.thu;
  if (!t || (may && t.may !== may)) return go(scrTbi, true);
  if (tsCanMay(t.may, 'Thu về Kho', function () { scrTsThu(t.may); })) return;
  var d = TBI.d;
  var o0 = document.getElementById('tsGcThu'); if (o0) t.ghi_chu = o0.value;
  var mon = t.r.mon_kem || [];
  var b = '<div class="card" style="padding:12px 13px"><div style="font-size:16px;font-weight:700">' + h(d.ten_may) + '</div>' +
    '<div style="font-size:13.5px;color:#4b5563">Thu từ ' + h(t.r.ho_ten) + ' · nhận ' + h(tsNgay(t.r.nhan_luc)) + '</div>' +
    tbiNhan('Món kèm còn đủ', mon.length ? 'bỏ tích món không có' : 'lúc giao không có món kèm') +
    mon.map(function (m, i) {
      var co = t.co.indexOf(m) >= 0;
      return '<label style="display:flex;gap:10px;align-items:center;min-height:44px;font-size:15px"><input type="checkbox" data-tsmon="' + i + '" style="width:22px;height:22px"' + (co ? ' checked' : '') + '> ' + h(m) + '</label>';
    }).join('') +
    tbiNhan('Ảnh máy lúc thu về') + '<div style="display:flex">' + tbiOAnh('tsAnhTra', t.anh_tra, 'Chụp máy', 'tình trạng lúc trả') + '</div>' +
    tbiNhan('Ghi chú', 'không bắt buộc') + '<textarea class="nt" id="tsGcThu" rows="2" maxlength="500" placeholder="Ví dụ: trầy thêm ở nắp pin">' + h(t.ghi_chu) + '</textarea>' +
    (mon.length && t.co.length < mon.length ? '<div style="margin-top:8px;padding:9px 11px;background:#fef2f2;border:1px solid #fecaca;border-radius:10px;font-size:13.5px;color:#a1201a;line-height:1.5">' +
      'Thiếu ' + (mon.length - t.co.length) + ' món: ghi Trả thiếu, Kế toán hoặc giám đốc xử lý theo biên bản. Không giữ lương, giấy tờ để ép trả.</div>' : '') + '</div>';
  var bx = frame('Thu về Kho', b, { footer: '<button class="btn" id="tsThuOk" style="margin:0">Thu về Kho</button>' });
  bx.querySelectorAll('[data-tsmon]').forEach(function (c) {
    c.onchange = function () {
      var m = mon[+c.getAttribute('data-tsmon')];
      t.co = t.co.filter(function (x) { return x !== m; });
      if (c.checked) t.co.push(m);
      scrTsThu(t.may);
    };
  });
  var a = bx.querySelector('#tsAnhTra');
  if (a) a.onclick = async function () { var u = await tbiChupAnh(); if (u && TS.thu === t) { t.anh_tra = u; scrTsThu(t.may); } };
  var ok = document.getElementById('tsThuOk');
  if (ok) ok.onclick = async function () {
    var o = document.getElementById('tsGcThu'); if (o) t.ghi_chu = o.value;
    if (!t.anh_tra) return toast('Chụp ảnh máy lúc thu về.', 4000);
    var dau = tbiDau(false);
    ok.disabled = true; busy(1);
    try { var r = await api('vagabond.tai_san_ban_giao.thu_ve', { may: t.may, du_lieu: JSON.stringify({ ma: t.ma || t.r.ma, mon_co: t.co, anh_tra: t.anh_tra, ghi_chu: t.ghi_chu }) }); busy(0); }
    catch (e) { busy(0); ok.disabled = false; return tbiConDung(dau) ? toast(errMsg(e), 6000) : null; }
    if (TS.thu === t) TS.thu = null;
    toast(t.co.length < mon.length ? 'Đã thu về, ghi Trả thiếu. Kế toán, giám đốc nhận việc xử lý.' : 'Đã thu về Kho, đủ món.', 5000);
    if (!tbiConDung(dau)) return;
    if (TBI.d && TBI.d.name === t.may) TBI.d.ban_giao = r;
    go(scrTbiCt, true);
  };
}
/* Việc cần làm loại tai_san: người được giao mở màn Nhận; Kế toán, giám đốc mở máy để xử lý món thiếu. */
async function tsMoViec(x) {
  if (x.nhom === 'Nhận tài sản') return tsMoNhan({ ma: x.ma }, null);
  if (x.may) return tbiMo(x.may);
}

/* Chụp ảnh, nén và tải lên (vxUpAnh), trả đường /files/... */
async function tbiChupAnh() {
  var tep = await btmChonTep();
  if (!tep) return '';
  busy(true);
  try { var u = await vxUpAnh(tep); busy(false); return u; }
  catch (e) { busy(false); toast('Không tải được ảnh: ' + errMsg(e), 5000); return ''; }
}
function tbiOAnh(id, url, nhan, phu) {
  return '<div id="' + id + '" role="button" tabindex="0" data-phim="1" style="flex:1;min-width:0;border:2px dashed ' + (url ? '#0f766e' : '#cbd5e1') +
    ';border-radius:14px;min-height:120px;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#f8fafc;padding:8px;text-align:center;cursor:pointer">' +
    (url ? '<img src="' + h(url) + '" alt="" style="width:100%;max-height:120px;object-fit:cover;border-radius:10px">' : '<div style="font-size:28px">📷</div>') +
    '<div style="font-size:14px;font-weight:700;color:#1f2937;margin-top:4px">' + h(nhan) + '</div>' +
    '<div style="font-size:13px;color:#4b5563">' + h(url ? 'bấm để chụp lại' : phu) + '</div></div>';
}
function tbiNhan(t, phu) {
  return '<div style="font-size:13px;color:#4b5563;margin:12px 0 5px;font-weight:700">' + t +
    (phu ? ' <span style="font-weight:400;color:#4b5563">' + phu + '</span>' : '') + '</div>';
}
function tbiChipChon(ten, ds, chon) {
  return '<div style="display:flex;flex-wrap:wrap;gap:7px">' + ds.map(function (x) {
    var on = Array.isArray(chon) ? chon.indexOf(x) >= 0 : chon === x;
    return posChipNut('data-tbichip="' + h(ten) + '|' + h(x) + '"', h(x), on, false, '#0f766e');
  }).join('') + '</div>';
}
function tbiThe(id, chu, phu, trong) {
  return '<div id="' + id + '" role="button" tabindex="0" data-phim="1" style="display:flex;align-items:center;gap:10px;min-height:48px;padding:8px 12px;border:1.5px solid #e5e7eb;border-radius:11px;cursor:pointer">' +
    '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:' + (chu ? '#101828' : '#4b5563') + '">' + h(chu || trong) + '</div>' +
    (phu ? '<div class="mut" style="font-size:13px">' + h(phu) + '</div>' : '') + '</div><span style="color:#475467;font-size:22px">&#8250;</span></div>';
}

/* ---------------- khai, sửa máy ---------------- */
/* Điền kết quả đọc giấy tờ xe: cà vẹt chỉ điền ô trống; giấy bảo hiểm, kiểm định mới chụp thì thay ngày cũ. THUẦN trên f. */
function tbiDienGiay(f, kq, truong) {
  var ra = [];
  [['bien_so', 'biển số'], ['hang', 'hãng'], ['so_seri', 'số khung'], ['chu_xe', 'tên chủ xe']].forEach(function (c) {
    if (truong === 'anh_ca_vet' && kq[c[0]] && !String(f[c[0]] || '').trim()) { f[c[0]] = kq[c[0]]; ra.push(c[1]); }
  });
  var k = { anh_bao_hiem: 'han_bao_hiem', anh_kiem_dinh: 'han_kiem_dinh' }[truong];
  if (k && kq[k]) { f[k] = kq[k]; ra.push('ngày hết hạn ' + dmy(kq[k])); }
  return ra.length ? 'App đã điền ' + ra.join(', ') + '. Xem lại rồi lưu.' : '';
}
/* Các ô chỉ có ở nhóm Xe giao hàng (v1344). */
function tbiOXe(f) {
  var o = function (id, k, nhan, phu, goiY, them) {
    return '<div style="flex:1;min-width:0">' + tbiNhan(nhan, phu) + '<input class="nt" id="' + id + '" ' + them + ' placeholder="' + h(goiY) + '" value="' + h(f[k] && (k === 'km_dau' || (f[k] !== '0' && f[k] !== '0.0')) ? f[k] : '') + '" style="height:46px"></div>';
  };
  var so = 'data-oso="tien" inputmode="numeric"';
  return '<div style="display:flex;gap:10px">' + o('tbiKmDau', 'km_dau', 'Số km lúc khai', '', 'Ví dụ: 12.500', so) + o('tbiKmNhot', 'km_nhot', 'Thay nhớt mỗi', 'km', String(vxSo((TBI.cai || {}).km_nhot || 2000)), so) + '</div>' +
    o('tbiBinh', 'dung_tich_binh', 'Bình xăng mấy lít', 'để máy thấy lần đổ quá bình', 'Ví dụ: 5,2', 'data-oso="1" inputmode="decimal"') +
    '<div style="display:flex;gap:10px">' + o('tbiHanBh', 'han_bao_hiem', 'Hạn bảo hiểm', '', '', 'type="date"') + o('tbiHanKd', 'han_kiem_dinh', 'Hạn kiểm định', '', '', 'type="date"') + '</div>' +
    tbiNhan('Giấy tờ xe', 'chỉ Kho, kế toán và người giữ xe xem được') +
    '<div style="display:flex;gap:10px">' + tbiOAnh('tbiCv1', tbiUrlGiay(f, 'anh_ca_vet'), 'Cà vẹt mặt trước', 'app đọc biển số, số khung') + tbiOAnh('tbiCv2', tbiUrlGiay(f, 'anh_ca_vet_sau'), 'Cà vẹt mặt sau', 'chụp rõ chữ') + '</div>' +
    '<div style="display:flex;gap:10px;margin-top:10px">' + tbiOAnh('tbiGBh', tbiUrlGiay(f, 'anh_bao_hiem'), 'Giấy bảo hiểm', 'app điền ngày hết hạn') + tbiOAnh('tbiGKd', tbiUrlGiay(f, 'anh_kiem_dinh'), 'Giấy kiểm định', 'app điền ngày hết hạn') + '</div>' +
    (f.doc_giay ? '<div style="font-size:13.5px;color:#05603a;margin-top:6px;line-height:1.45">' + h(f.doc_giay) + '</div>' : '') +
    '<div style="display:flex;gap:10px">' + o('tbiChuXe', 'chu_xe', 'Xe đứng tên', '', 'trên cà vẹt', 'maxlength="140"') + o('tbiNoiCv', 'noi_giu_ca_vet', 'Cà vẹt gốc cất ở', '', 'Ví dụ: tủ hồ sơ', 'maxlength="140"') + '</div>';
}
/* Ảnh giấy tờ là ảnh riêng tư: ảnh đã lưu thì mở qua máy chủ (kiểm quyền), ảnh vừa chụp thì mở thẳng. */
function tbiLinkGiay(may, k) { return '/api/method/vagabond.so_xe.xem_anh?xe=' + encodeURIComponent(may) + '&truong=' + k; }
function tbiUrlGiay(f, k) {
  var g = TBI.d && TBI.d.name === f.name && TBI.d.xe && TBI.d.xe.giay;
  return f[k] && g && g[k] === f[k] ? tbiLinkGiay(f.name, k) : f[k];
}
var TBI_O_MAY = ['ten_may', 'loai', 'diem', 'bo_phan_dung', 'ten_bo_phan', 'cho_dat', 'chu_ky_ngay', 'lan_ve_sinh_truoc', 'tho', 'ten_tho', 'tai_san', 'anh', 'anh_tem',
  'hang', 'model', 'cong_suat', 'so_seri', 'bao_hanh_toi', 'ngung', 'ghi_chu', 'nhom', 'gia_tri', 'bien_so', 'dung_tich_binh', 'km_dau', 'km_nhot', 'han_bao_hiem', 'han_kiem_dinh',
  'anh_ca_vet', 'anh_ca_vet_sau', 'anh_bao_hiem', 'anh_kiem_dinh', 'chu_xe', 'noi_giu_ca_vet'];
/* Ô máy đọc từ tem điền được. Không ghi đè ô người đã gõ; ô máy điền có viền xanh tới khi người sửa tay. */
var TBI_O_TEM = ['ten_may', 'hang', 'model', 'cong_suat', 'so_seri', 'bao_hanh_toi', 'bien_so'];
var TBI_ID_O = [['tbiTen', 'ten_may'], ['tbiHang', 'hang'], ['tbiModel', 'model'], ['tbiCs', 'cong_suat'], ['tbiSeri', 'so_seri'], ['tbiBh', 'bao_hanh_toi'],
  ['tbiLoaiMoi', 'loai'], ['tbiCho', 'cho_dat'], ['tbiCk', 'chu_ky_ngay'], ['tbiTruoc', 'lan_ve_sinh_truoc'], ['tbiGc', 'ghi_chu'], ['tbiGt', 'gia_tri'],
  ['tbiBien', 'bien_so'], ['tbiBinh', 'dung_tich_binh'], ['tbiKmDau', 'km_dau'], ['tbiKmNhot', 'km_nhot'], ['tbiHanBh', 'han_bao_hiem'], ['tbiHanKd', 'han_kiem_dinh'], ['tbiChuXe', 'chu_xe'], ['tbiNoiCv', 'noi_giu_ca_vet']];
/* Điền kết quả đọc tem vào form: chỉ ô đang trống. THUẦN trên đối tượng f. Trả số ô đã điền. */
function tbiDienTem(f, kq) {
  var n = 0;
  f.ai = f.ai || {};
  TBI_O_TEM.forEach(function (k) {
    var v = kq && kq[k] != null ? String(kq[k]).trim() : '';
    if (!v || String(f[k] || '').trim()) return;
    f[k] = v; f.ai[k] = v; n++;
  });
  return n;
}
function tbiMoForm(d) {
  tbiDau(true);
  var f = { name: '', ten_may: '', loai: '', diem: '', bo_phan_dung: '', ten_bo_phan: '', cho_dat: '', chu_ky_ngay: '', lan_ve_sinh_truoc: '', tho: '', ten_tho: '', tai_san: '',
    anh: '', anh_tem: '', hang: '', model: '', cong_suat: '', so_seri: '', bao_hanh_toi: '', ngung: 0, ghi_chu: '', nhom: '', gia_tri: '',
    bien_so: '', dung_tich_binh: '', km_dau: '', km_nhot: '', han_bao_hiem: '', han_kiem_dinh: '', ai: {} };
  if (d) TBI_O_MAY.concat(['name']).forEach(function (k) { if (d[k] != null) f[k] = d[k]; });
  if (d && d.xe && d.xe.giay) Object.keys(d.xe.giay).forEach(function (k) { f[k] = d.xe.giay[k]; });
  if (d) f.chu_ky_ngay = String(d.chu_ky_ngay);
  if (d) f.gia_tri = +d.gia_tri ? vxSo(d.gia_tri) : '';
  if (d) f.bo_phan_cu = d.bo_phan_cu || '';
  TBI.f = f;
  go(function () { return scrTbiSua(f.name); });
}
function tbiDocMay() {
  var f = TBI.f; if (!f) return;
  TBI_ID_O.forEach(function (c) {
    var o = document.getElementById(c[0]); if (!o) return;
    f[c[1]] = o.value;
    if (f.ai && f.ai[c[1]] != null && f.ai[c[1]] !== o.value) delete f.ai[c[1]];
  });
}
function scrTbiSua(name) {
  name = name || '';
  var kp = tbiKhoiPhuc; tbiKhoiPhuc = null;
  if (kp && (!TBI.f || (TBI.f.name || '') !== name)) { TBI.f = { name: name }; }
  if (kp) TBI_O_MAY.forEach(function (k) { if (kp[k] !== undefined && kp[k] !== null) TBI.f[k] = kp[k]; });
  var f = TBI.f;
  if (!f) return go(scrTbi, true);
  var laXe = !!f.loai && f.nhom === TBI_NHOM_XE, td = laXe ? (name ? 'Sửa thông tin xe' : 'Thêm xe') : name ? 'Sửa máy' : 'Thêm máy';
  if (!TBI.cai) {
    frame(td, '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang đọc danh mục điểm...</div></div>');
    var dc = tbiDau(false);
    tbiCai().then(function () { if (tbiConDung(dc)) scrTbiSua(name); }, function (e) { if (tbiConDung(dc)) frame(td, tbiTrang(e)); });
    return;
  }
  var cai = TBI.cai, tenDiem = '';
  (cai.diem || []).forEach(function (x) { if (x.ma === f.diem) tenDiem = x.ten; });
  f.ai = f.ai || {};
  var oChu = function (id, k, nhan, goiY, kieu) {
    var ai = f.ai[k] != null;
    return tbiNhan(nhan, ai ? '<span style="color:#05603a;font-weight:700">từ tem</span>' : '') +
      '<input class="nt" id="' + id + '"' + (kieu ? ' type="' + kieu + '"' : '') + ' maxlength="80" placeholder="' + h(goiY) + '" value="' + h(f[k]) + '" style="height:46px' +
      (ai ? ';border:2px solid #12b76a;background:#f0fdf4' : '') + '">';
  };
  var dem = TBI_O_TEM.filter(function (k) { return f.ai[k] != null; }).length;
  var b = '<div class="card" style="padding:12px 14px">' +
    '<div style="display:flex;gap:10px">' + tbiOAnh('tbiAnhMay', f.anh, laXe ? 'Ảnh xe' : 'Ảnh máy', laXe ? 'chụp cả xe' : 'chụp cả máy') +
    (laXe ? tbiOAnh('tbiAnhTem', f.anh_tem, 'Ảnh biển số', 'app tự đọc hãng, biển số') : tbiOAnh('tbiAnhTem', f.anh_tem, 'Ảnh tem', 'tem nhãn sau máy, app tự đọc')) + '</div>' +
    (f.dang_doc ? '<div style="margin-top:8px;font-size:13.5px;color:#475467">Đang đọc tem...</div>'
      : (dem ? '<div style="margin-top:8px;padding:8px 11px;background:#f0fdf4;border:1px solid #a6f4c5;border-radius:10px;font-size:13.5px;color:#05603a;line-height:1.45">' +
        'Đã đọc tem, điền sẵn ' + dem + ' ô viền xanh. Xem lại, sai thì sửa.</div>'
        : (f.loi_tem ? '<div style="margin-top:8px;font-size:13.5px;color:#a1201a">' + h(f.loi_tem) + '</div>' : ''))) +
    oChu('tbiTen', 'ten_may', laXe ? 'Tên xe' : 'Tên máy', laXe ? 'Ví dụ: Xe giao hàng số 1' : 'Ví dụ: Tủ đông đứng 2 cánh') +
    '<div style="display:flex;gap:10px"><div style="flex:1;min-width:0">' + oChu('tbiHang', 'hang', 'Hãng', 'Ví dụ: Hãng A') + '</div>' +
    '<div style="flex:1;min-width:0">' + oChu('tbiModel', 'model', 'Model', 'Ví dụ: TD-1200') + '</div></div>' +
    '<div style="display:flex;gap:10px"><div style="flex:1;min-width:0">' + (laXe ? oChu('tbiBien', 'bien_so', 'Biển số', 'Ví dụ: 59A1 000.00') : oChu('tbiCs', 'cong_suat', 'Công suất', 'Ví dụ: 350 W')) + '</div>' +
    '<div style="flex:1;min-width:0">' + oChu('tbiSeri', 'so_seri', laXe ? 'Số khung' : 'Số seri', laXe ? 'không bắt buộc' : 'trên tem') + '</div></div>' +
    (laXe ? tbiOXe(f) : '') +
    oChu('tbiBh', 'bao_hanh_toi', 'Bảo hành tới', '', 'date') +
    tbiNhan('Giá trị', 'giá mua, ghi vào biên bản khi giao cho nhân viên') +
    '<input class="nt" id="tbiGt" data-oso="tien" inputmode="numeric" maxlength="16" placeholder="Ví dụ: 38.000.000" value="' + h(f.gia_tri) + '" style="height:46px">' +
    tbiNhan(laXe ? 'Loại xe' : 'Loại máy', 'chọn theo nhóm') + (f.loai_moi
      ? tbiThe('tbiLoai', 'Loại mới thuộc nhóm ' + f.nhom, 'bấm để chọn lại', '') +
        '<input class="nt" id="tbiLoaiMoi" maxlength="40" placeholder="Gõ tên loại, ví dụ Máy đánh trứng" value="' + h(f.loai) + '" style="height:46px;margin-top:8px">'
      : tbiThe('tbiLoai', f.loai, f.loai ? tbiNhomMay(f, cai) : '', 'Chọn loại máy')) +
    tbiNhan(laXe ? 'Điểm để xe' : 'Điểm đặt máy') + tbiThe('tbiDiem', tenDiem, '', 'Chọn điểm') +
    tbiNhan(laXe ? 'Bộ phận dùng xe' : 'Bộ phận dùng máy', 'nhận tin khi máy hỏng, quá hạn') + tbiThe('tbiBp', f.ten_bo_phan || f.bo_phan_dung,
      (!f.bo_phan_dung && f.bo_phan_cu) ? 'Khai trước đây: ' + f.bo_phan_cu + '. Chọn lại theo Nhân sự' : '', 'Chọn bộ phận (theo Nhân sự)') +
    tbiNhan(laXe ? 'Chỗ để xe' : 'Chỗ đặt', laXe ? 'khi không đi giao' : 'để Kho tìm nhanh') + '<input class="nt" id="tbiCho" maxlength="140" placeholder="' + (laXe ? 'Ví dụ: bãi xe sau bếp' : 'Ví dụ: góc trái cạnh bồn rửa') + '" value="' + h(f.cho_dat) + '" style="height:46px">' +
    (laXe ? '' :
    tbiNhan('Vệ sinh bao nhiêu ngày một lần', '0 là không nhắc') +
    '<input class="nt" id="tbiCk" data-oso="tien" inputmode="numeric" placeholder="' + h(f.loai && cai.chu_ky[f.loai] != null ? cai.chu_ky[f.loai] + ' (mặc định của ' + f.loai.toLowerCase() + ')' : 'Ví dụ: 30') + '" value="' + h(f.chu_ky_ngay) + '" style="height:46px">' +
    '<div class="mut" style="font-size:13px;margin-top:4px">Để trống thì dùng mặc định của loại máy (tủ đông, tủ mát 30 ngày, máy lạnh 60 ngày, lò nướng 30 ngày).</div>') +
    (name || laXe ? '' : tbiNhan('Lần vệ sinh gần nhất trước khi có sổ', 'không nhớ thì để trống') +
      '<input class="nt" id="tbiTruoc" type="date" value="' + h(f.lan_ve_sinh_truoc) + '" max="' + h(tbiHomNay()) + '" style="height:46px">') +
    tbiNhan('Thợ quen', 'không bắt buộc') + tbiThe('tbiTho', f.ten_tho || f.tho, '', 'Chọn nhà cung cấp sửa máy') +
    tbiNhan('Ghi chú') + '<textarea class="nt" id="tbiGc" rows="2" maxlength="500" placeholder="Ví dụ: số tổng đài bảo hành, mua ở đâu">' + h(f.ghi_chu) + '</textarea>' +
    (name ? '<label style="display:flex;gap:10px;align-items:center;min-height:44px;margin-top:10px;font-size:15px"><input type="checkbox" id="tbiNgung" style="width:22px;height:22px"' + (f.ngung ? ' checked' : '') + '> Ngưng dùng (không nhắc nữa)</label>' : '') +
    '</div>';
  var bx = frame(td, b, { footer: '<button class="btn" id="tbiLuu" style="margin:0">' + (laXe ? 'Lưu xe' : name ? 'Lưu máy' : 'Lưu máy mới') + '</button>' });
  bx.onclick = function (e) {
    var c = e.target.closest('[data-tbichip]');
    if (!c) return;
    var v = c.getAttribute('data-tbichip'), i = v.indexOf('|');
    tbiDocMay();
    f[v.slice(0, i)] = v.slice(i + 1);
    scrTbiSua(name);
  };
  var o = bx.querySelector('#tbiAnhMay');
  if (o) o.onclick = async function () { tbiDocMay(); var dau = tbiDau(false); var u = await tbiChupAnh(); if (u && tbiConDung(dau) && TBI.f === f) { f.anh = u; scrTbiSua(name); } };
  o = bx.querySelector('#tbiAnhTem');
  if (o) o.onclick = async function () {
    tbiDocMay(); var dau = tbiDau(false); var u = await tbiChupAnh();
    if (!u || !tbiConDung(dau) || TBI.f !== f) return;
    f.anh_tem = u; f.dang_doc = 1; f.loi_tem = ''; scrTbiSua(name);
    var kq = null;
    try { kq = await api('vagabond.bao_tri.doc_tem', { anh: u }); } catch (e) { f.loi_tem = 'Không đọc được tem, gõ tay các ô. (' + errMsg(e) + ')'; }
    f.dang_doc = 0;
    if (!tbiConDung(dau) || TBI.f !== f) return;
    tbiDocMay();
    if (kq && !tbiDienTem(f, kq) && !f.loi_tem) f.loi_tem = 'Tem mờ hoặc không có chữ đọc được, gõ tay các ô.';
    scrTbiSua(name);
  };
  [['tbiCv1', 'anh_ca_vet', 'ca_vet'], ['tbiCv2', 'anh_ca_vet_sau', ''], ['tbiGBh', 'anh_bao_hiem', 'giay_to'], ['tbiGKd', 'anh_kiem_dinh', 'giay_to']].forEach(function (c) {
    var og = bx.querySelector('#' + c[0]);
    if (og) og.onclick = function () {
      tbiDocMay(); var dau = tbiDau(false);
      cpChupDoc(c[2], function (u, kq, loi) {
        if (!tbiConDung(dau) || TBI.f !== f) return;
        tbiDocMay(); f[c[1]] = u;
        f.doc_giay = !c[2] ? '' : !kq ? 'Đang đọc giấy...' : tbiDienGiay(f, kq, c[1]) || ('Không đọc được chữ trên giấy, gõ tay.' + (loi ? ' (' + loi + ')' : ''));
        scrTbiSua(name);
      });
    };
  });
  o = bx.querySelector('#tbiLoai');
  if (o) o.onclick = function () {
    var ds = [];
    (cai.nhom || []).forEach(function (n) { (n.loai || []).forEach(function (l) { ds.push({ value: l + '|' + n.ten, label: l, phu: n.ten, icon: TBI_IC[l] || TBI_IC_NHOM[n.ten] || '🔧', tim: n.ten }); }); });
    ds.push({ value: '|', label: 'Loại khác, gõ tên', phu: 'Loại chưa có trong danh sách: chọn nhóm rồi gõ tên', icon: '✏️', tim: 'khac moi' });
    sheet('Chọn loại máy', ds, f.loai ? f.loai + '|' + tbiNhomMay(f, cai) : '', function (it) {
      tbiDocMay();
      var i = it.value.indexOf('|');
      if (i > 0) { f.loai = it.value.slice(0, i); f.nhom = it.value.slice(i + 1); f.loai_moi = 0; return scrTbiSua(name); }
      sheet('Loại mới thuộc nhóm nào?', (cai.nhom || []).map(function (n) { return { value: n.ten, label: n.ten, phu: (n.loai || []).slice(0, 3).join(', '), icon: TBI_IC_NHOM[n.ten] || '🔧' }; }), f.nhom,
        function (n) { f.nhom = n.value; f.loai = ''; f.loai_moi = 1; scrTbiSua(name); });
    }, 'tim');
  };
  o = bx.querySelector('#tbiBp');
  if (o) o.onclick = async function () {
    tbiDocMay();
    var dau = tbiDau(false);
    busy(1);
    try { cai = await tbiCaiMoi(); busy(0); } catch (e) { busy(0); return tbiConDung(dau) ? toast(errMsg(e), 5000) : null; }
    if (!tbiConDung(dau)) return;
    if (!(cai.bo_phan || []).length) return toast('Chưa có bộ phận nào. Khai ở Cài đặt chấm công > Bộ phận rồi quay lại.', 6000);
    sheet('Bộ phận dùng máy', (cai.bo_phan || []).map(function (x) { return { value: x.ma, label: x.ten, phu: x.mo_ta || '' }; }), f.bo_phan_dung,
      function (it) { tbiDocMay(); f.bo_phan_dung = it.value; f.ten_bo_phan = it.label; scrTbiSua(name); }, 'tim');
  };
  o = bx.querySelector('#tbiDiem');
  if (o) o.onclick = function () {
    sheet('Chọn điểm đặt máy', (cai.diem || []).map(function (x) { return { value: x.ma, label: x.ten }; }), f.diem, function (it) { tbiDocMay(); f.diem = it.value; scrTbiSua(name); }, true);
  };
  o = bx.querySelector('#tbiTho');
  if (o) o.onclick = function () { tbiDocMay(); tbiChonTho(function (x) { f.tho = x.name; f.ten_tho = x.ten; scrTbiSua(name); }); };
  var ng = bx.querySelector('#tbiNgung'); if (ng) ng.onchange = function () { f.ngung = ng.checked ? 1 : 0; };
  var nl = document.getElementById('tbiLuu');
  if (nl) nl.onclick = async function () {
    tbiDocMay();
    var gui = {}; TBI_O_MAY.forEach(function (k) { gui[k] = f[k]; });
    nl.disabled = true; busy(1);
    var dau = tbiDau(false);
    try {
      var r = await api('vagabond.bao_tri.luu_may', { du_lieu: JSON.stringify(gui), name: f.name || null });
      busy(0);
      if (TBI.f === f) TBI.f = null;
      if (f.loai_moi) TBI.caiNgay = '';
      if (!tbiConDung(dau)) return tbiLuuKhiDaRoi(r, f.name ? 'Đã lưu máy ' + r.ten_may + '.' : 'Đã thêm máy ' + r.ten_may + '.');
      TBI.d = r;
      toast(f.name ? 'Đã lưu máy.' : (r.loai === 'Máy lạnh' ? 'Đã thêm máy. In tem QR, rồi bấm Thêm máy để khai dàn nóng của máy này.' : 'Đã thêm máy. Bấm In tem QR để dán lên máy.'), 5000);
      go(scrTbiCt, true);
    } catch (e) { busy(0); nl.disabled = false; if (tbiConDung(dau)) baoTin(errMsg(e)); else toast(errMsg(e), 6000); }
  };
}

async function tbiChonTho(cb) {
  busy(1);
  var ds = [], dau = tbiDau(false);
  try { ds = await api('vagabond.bao_tri.ds_tho', {}); busy(0); }
  catch (e) { busy(0); return tbiConDung(dau) ? toast(errMsg(e), 5000) : null; }
  if (!tbiConDung(dau)) return;
  if (!ds.length) return toast('Chưa có nhà cung cấp nào. Thu mua khai nhà cung cấp sửa máy trước.', 5000);
  sheet('Chọn thợ quen', ds.map(function (x) { return { value: x.name, label: x.ten, x: x }; }), '', function (it) { cb(it.x); }, true);
}

/* ---------------- ghi Vệ sinh, Báo hỏng, Đã sửa ---------------- */
function tbiMoGhi(loai) {
  tbiDau(true);
  TBI.g = { loai: loai, may: TBI.d.name, ngay: tbiHomNay(), anh_truoc: '', anh_sau: '', anh: '', loi: [], ghi_chu: '', so_tien: '', tho: TBI.d.tho || '', ten_tho: TBI.d.ten_tho || '', de_nghi_chi: '', ten_dnc: '', so_km: '', hang_muc: [] };
  go(function () { return scrTbiGhi(TBI.d.name, loai); });
}
function tbiDocGhi() {
  var g = TBI.g; if (!g) return;
  [['tbiGNgay', 'ngay'], ['tbiGGc', 'ghi_chu'], ['tbiGTien', 'so_tien'], ['tbiGKm', 'so_km']].forEach(function (c) {
    var o = document.getElementById(c[0]); if (o) g[c[1]] = o.value;
  });
}
var TBI_O_GHI = ['ngay', 'anh_truoc', 'anh_sau', 'anh', 'loi', 'con_hang', 'ghi_chu', 'so_tien', 'tho', 'ten_tho', 'de_nghi_chi', 'ten_dnc', 'so_km', 'hang_muc'];
function scrTbiGhi(may, loai) {
  var kp = tbiGhiKhoiPhuc; tbiGhiKhoiPhuc = null;
  if (kp && (!TBI.g || TBI.g.may !== may || TBI.g.loai !== loai)) TBI.g = { may: may, loai: loai, loi: [] };
  if (kp) TBI_O_GHI.forEach(function (k) { if (kp[k] !== undefined && kp[k] !== null) TBI.g[k] = kp[k]; });
  var g = TBI.g, d = TBI.d;
  if (!g || !d || d.name !== may) {
    if (!may) return go(scrTbi, true);
    var dau = tbiDau(true);
    frame(loai, '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang mở máy...</div></div>');
    Promise.all([tbiCai(), api('vagabond.bao_tri.chi_tiet', { name: may })]).then(function (r) {
      if (!tbiConDung(dau)) return;
      TBI.d = r[1];
      if (!TBI.g) TBI.g = { loai: loai, may: may, ngay: tbiHomNay(), loi: [], tho: r[1].tho || '', ten_tho: r[1].ten_tho || '' };
      scrTbiGhi(may, loai);
    }, function (e) { if (tbiConDung(dau)) frame(loai, tbiTrang(e)); });
    return;
  }
  var td = loai === 'Vệ sinh' ? 'Ghi vệ sinh' : loai === 'Ghi km' ? 'Ghi số km' : loai === 'Bảo dưỡng' ? 'Ghi bảo dưỡng' : loai;
  var b = '<div class="card" style="padding:12px 13px;display:flex;flex-direction:row;gap:12px;align-items:center">' + tbiAnh(d, 48) +
    '<div style="flex:1;min-width:0;font-size:14px;color:#374151;line-height:1.5"><b style="font-size:16px">' + h(d.ten_may) + '</b><br>' + h(d.ten_diem) + (d.cho_dat ? ' · ' + h(d.cho_dat) : '') + '</div></div>';
  var bhg = loai === 'Báo hỏng' ? tbiBaoHanh(d) : null;
  if (bhg && bhg.con) {
    b += '<div class="card" style="padding:11px 13px;background:#fef2f2;border:1px solid #fecaca;font-size:14px;line-height:1.55;color:#a1201a">' +
      '<b>' + h(bhg.cau) + '.</b> Gọi hãng trước khi gọi thợ, đọc cho tổng đài:' +
      '<div style="margin-top:4px;color:#374151">' + h([d.hang, d.model].filter(Boolean).join(' ')) + (d.so_seri ? ' · số seri <b>' + h(d.so_seri) + '</b>' : '') + '</div></div>';
  }
  b += '<div class="card" style="padding:12px 14px">';
  if (loai === 'Vệ sinh') {
    var buoc = tbiBuoc(d);
    b += '<div style="font-size:14px;font-weight:700;color:#1f2937">Các bước vệ sinh ' + h(String(d.loai).toLowerCase()) + '</div>' +
      '<ol style="margin:6px 0 4px;padding-left:22px;font-size:14px;line-height:1.55;color:#374151">' + buoc.map(function (x) { return '<li style="margin:4px 0">' + h(x).replace('Cẩn thận: ', '<br><b style="color:#7A3306">Cẩn thận: </b>') + '</li>'; }).join('') + '</ol>' +
      hdmNhap((d.huong_dan || []).some(function (x) { return x.k === 've_sinh' && x.nhap; })) +
      '<div class="mut" style="font-size:13px">Chụp cùng một góc trước và sau khi làm.</div>' +
      tbiNhan('Ảnh bắt buộc') + '<div style="display:flex;gap:10px">' + tbiOAnh('tbiATruoc', g.anh_truoc, 'Ảnh trước', 'trước khi làm') + tbiOAnh('tbiASau', g.anh_sau, 'Ảnh sau', 'cùng góc, sau khi làm') + '</div>' +
      tbiNhan('Ngày làm', 'ghi bù tối đa 30 ngày') + '<input class="nt" id="tbiGNgay" type="date" value="' + h(g.ngay) + '" max="' + h(tbiHomNay()) + '" style="height:46px">';
  }
  if (loai === 'Báo hỏng') {
    b += tbiNhan('Máy bị gì', 'chọn được nhiều') + tbiChipChon('loi', (d.xe && TBI.cai.loi_hong_xe) || TBI.cai.loi_hong, g.loi || []) +
      tbiNhan('Ảnh', 'không bắt buộc') + '<div style="display:flex">' + tbiOAnh('tbiAnhG', g.anh, 'Chụp chỗ bị hỏng', d.xe ? 'vết chảy dầu, lốp xẹp' : 'nhiệt kế, chỗ đọng nước') + '</div>';
  }
  if (loai === 'Bảo dưỡng' || loai === 'Ghi km') {
    var oKm = tbiNhan('Số km trên đồng hồ', loai === 'Ghi km' ? '' : 'để máy tính lần sau') +
      '<input class="nt" id="tbiGKm" data-oso="tien" inputmode="numeric" placeholder="' + (d.xe && d.xe.km_cuoi != null ? 'Lần trước ' + money(d.xe.km_cuoi) : 'Ví dụ: 12.500') + '" value="' + h(g.so_km) + '" style="height:46px">' +
      (g.cau_doc ? '<div style="font-size:13px;color:#4b5563;margin-top:5px">' + h(g.cau_doc) + '</div>' : '');
    b += (loai === 'Bảo dưỡng' ? tbiNhan('Đã làm gì', 'chọn được nhiều') + tbiChipChon('hang_muc', TBI.cai.hang_muc_xe || [], g.hang_muc || []) +
      tbiNhan('Ngày làm', 'ghi bù tối đa 30 ngày') + '<input class="nt" id="tbiGNgay" type="date" value="' + h(g.ngay) + '" max="' + h(tbiHomNay()) + '" style="height:46px">' : '') +
      tbiNhan('Ảnh đồng hồ km') + '<div style="display:flex">' + tbiOAnh('tbiAnhKm', g.anh, 'Chụp đồng hồ', 'app tự điền số km') + '</div>' + oKm +
      (loai === 'Bảo dưỡng' ? tbiNhan('Tiền tiệm trả', 'nhân viên ứng tiền thì khai ở Chi phí xăng xe, đừng ghi lại ở đây') +
        '<input class="nt" id="tbiGTien" data-oso="tien" inputmode="numeric" placeholder="Ví dụ: 150.000" value="' + h(g.so_tien) + '" style="height:46px">' +
        tbiNhan('Tiệm sửa xe', 'không bắt buộc') + tbiThe('tbiGTho', g.ten_tho || g.tho, '', 'Chọn nhà cung cấp') : '');
  }
  if (loai === 'Đã sửa') {
    b += tbiNhan('Chi phí sửa', 'để trống nếu bảo hành, không tốn tiền') + '<input class="nt" id="tbiGTien" data-oso="tien" inputmode="numeric" placeholder="Ví dụ: 1.200.000" value="' + h(g.so_tien) + '" style="height:46px">' +
      tbiNhan('Thợ sửa') + tbiThe('tbiGTho', g.ten_tho || g.tho, '', 'Chọn nhà cung cấp sửa máy') +
      tbiNhan('Đề nghị chi trả thợ', 'phiếu bạn đã lập, không bắt buộc') + tbiThe('tbiGDnc', g.ten_dnc || g.de_nghi_chi, g.de_nghi_chi && g.ten_dnc ? g.de_nghi_chi : '', 'Chọn đề nghị chi') +
      '<div class="mut" style="font-size:13px;margin-top:4px">Tiền trả thợ vẫn lập Đề nghị chi như cũ, Kế toán duyệt chi. Ô này chỉ nối để xem chi phí của máy.</div>' +
      tbiNhan('Ảnh', 'không bắt buộc') + '<div style="display:flex">' + tbiOAnh('tbiAnhG', g.anh, 'Ảnh máy sau khi sửa', 'hoặc phiếu của thợ') + '</div>';
  }
  if (loai === 'Báo hỏng') {
    if (tbiNhomMay(d, TBI.cai) === 'Tủ lạnh, tủ đông') {
      b += tbiNhan('Trong tủ còn hàng không?') + tbiChipChon('con_hang', ['Còn hàng, cần chuyển', 'Không còn hàng'], g.con_hang || '');
      if (g.con_hang === 'Còn hàng, cần chuyển') {
        b += '<div style="margin-top:6px;padding:9px 11px;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;font-size:13.5px;line-height:1.5;color:#7a3306">' +
          'Bộ phận ' + h(d.ten_bo_phan || d.bo_phan_dung) + ' nhận tin Zalo <b>chuyển hàng sang tủ khác ngay</b> cùng tin báo hỏng. Hàng đã hư thì lập phiếu xuất huỷ như cũ, lý do Tủ hỏng.</div>';
      }
    }
  }
  b += tbiNhan(loai === 'Báo hỏng' ? 'Ghi thêm' : 'Ghi chú', 'nếu có') + '<textarea class="nt" id="tbiGGc" rows="2" maxlength="500" placeholder="' +
    (loai === 'Báo hỏng' && !d.xe ? 'Ví dụ: nhiệt kế 12 độ, bánh đã chuyển sang tủ bếp' : loai === 'Đã sửa' && !d.xe ? 'Ví dụ: thay block máy nén, bảo hành 6 tháng' : d.xe ? 'Ví dụ: má phanh sau còn mỏng, lần sau thay' : 'Ví dụ: gioăng cửa dưới bị rách, cần thay') + '">' + h(g.ghi_chu) + '</textarea></div>';
  var nutChu = loai === 'Vệ sinh' ? (d.chu_ky_ngay ? 'Lưu, hạn kế tiếp sau ' + d.chu_ky_ngay + ' ngày' : 'Lưu lần vệ sinh') : (loai === 'Báo hỏng' ? 'Gửi báo hỏng' : loai === 'Đã sửa' ? 'Lưu đã sửa' : loai === 'Ghi km' ? 'Lưu số km' : 'Lưu bảo dưỡng');
  var ghiChu = loai === 'Báo hỏng' ? 'Kho và nhóm ' + h(d.bo_phan_dung.toLowerCase()) + ' nhận tin Zalo ngay. Máy ở trạng thái Đang hỏng tới khi Kho ghi Đã sửa.' : '';
  var bx = frame(td, b + (ghiChu ? '<div style="font-size:13px;color:#374151;margin:0 14px 12px;line-height:1.45">' + ghiChu + '</div>' : ''),
    { footer: '<button class="btn" id="tbiGLuu" style="margin:0">' + h(nutChu) + '</button>' });
  bx.onclick = function (e) {
    var c = e.target.closest('[data-tbichip]');
    if (!c) return;
    var v = c.getAttribute('data-tbichip'), i = v.indexOf('|'), x = v.slice(i + 1);
    tbiDocGhi();
    if (v.slice(0, i) === 'con_hang') { g.con_hang = x; return scrTbiGhi(may, loai); }
    var oc = v.slice(0, i) === 'hang_muc' ? 'hang_muc' : 'loi';
    g[oc] = g[oc] || [];
    if (g[oc].indexOf(x) >= 0) g[oc].splice(g[oc].indexOf(x), 1); else g[oc].push(x);
    scrTbiGhi(may, loai);
  };
  [['tbiATruoc', 'anh_truoc'], ['tbiASau', 'anh_sau'], ['tbiAnhG', 'anh']].forEach(function (c) {
    var o = bx.querySelector('#' + c[0]);
    if (o) o.onclick = async function () { tbiDocGhi(); var dau = tbiDau(false); var u = await tbiChupAnh(); if (u && tbiConDung(dau) && TBI.g === g) { g[c[1]] = u; scrTbiGhi(may, loai); } };
  });
  var o = bx.querySelector('#tbiAnhKm');
  if (o) o.onclick = async function () {
    tbiDocGhi(); var dau = tbiDau(false); var u = await tbiChupAnh();
    if (!u || !tbiConDung(dau) || TBI.g !== g) return;
    g.anh = u; g.cau_doc = 'Đang đọc đồng hồ...'; scrTbiGhi(may, loai);
    var kq = null, loi = '';
    try { kq = await api('vagabond.so_xe.doc_anh', { anh: u, kieu: 'dong_ho' }); } catch (e) { loi = errMsg(e); }
    if (!tbiConDung(dau) || TBI.g !== g) return;
    tbiDocGhi();
    if (kq && kq.so_km != null && !String(g.so_km || '').trim()) { g.so_km = String(kq.so_km); g.cau_doc = 'App đọc được ' + money(kq.so_km) + ' km. Xem lại, sai thì sửa.'; }
    else g.cau_doc = kq && kq.so_km != null ? 'App đọc được ' + money(kq.so_km) + ' km, giữ số bạn đã gõ.' : 'Không đọc được số, gõ tay.' + (loi ? ' (' + loi + ')' : '');
    scrTbiGhi(may, loai);
  };
  o = bx.querySelector('#tbiGTho');
  if (o) o.onclick = function () { tbiDocGhi(); tbiChonTho(function (x) { g.tho = x.name; g.ten_tho = x.ten; scrTbiGhi(may, loai); }); };
  o = bx.querySelector('#tbiGDnc');
  if (o) o.onclick = async function () {
    tbiDocGhi(); busy(1);
    var ds = [], dau = tbiDau(false);
    try { ds = await api('vagabond.bao_tri.ds_de_nghi_chi', {}); busy(0); } catch (e) { busy(0); return tbiConDung(dau) ? toast(errMsg(e), 5000) : null; }
    if (!tbiConDung(dau) || TBI.g !== g) return;
    if (!ds.length) return toast('Bạn chưa lập đề nghị chi nào trong 90 ngày. Lập ở Đề nghị chi rồi quay lại, hoặc để trống.', 6000);
    sheet('Chọn đề nghị chi', ds.map(function (x) { return { value: x.name, label: x.ten, phu: x.name + ' · ' + money(x.tien) + ' đ · ' + x.tt, x: x }; }), g.de_nghi_chi,
      function (it) { g.de_nghi_chi = it.value; g.ten_dnc = it.x.ten; if (!g.so_tien && it.x.tien) g.so_tien = money(it.x.tien); scrTbiGhi(may, loai); }, true);
  };
  var nl = document.getElementById('tbiGLuu');
  if (nl) nl.onclick = async function () {
    tbiDocGhi();
    var gui = {}; TBI_O_GHI.forEach(function (k) { gui[k] = g[k]; });
    nl.disabled = true; busy(1);
    var dau = tbiDau(false);
    try {
      var r = await api('vagabond.bao_tri.ghi', { name: may, loai: loai, du_lieu: JSON.stringify(gui) });
      busy(0);
      if (TBI.g === g) TBI.g = null;
      if (!tbiConDung(dau)) return tbiLuuKhiDaRoi(r, (loai === 'Báo hỏng' ? 'Đã gửi báo hỏng ' : 'Đã ghi ' + loai.toLowerCase() + ' ') + r.ten_may + '.');
      TBI.d = r;
      toast(loai === 'Báo hỏng' ? 'Đã gửi báo hỏng cho Kho.' : 'Đã lưu.', 4000);
      back();
    } catch (e) { busy(0); nl.disabled = false; if (tbiConDung(dau)) baoTin(errMsg(e)); else toast(errMsg(e), 6000); }
  };
}
