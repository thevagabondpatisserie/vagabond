/* ========== DON MUA HANG, CONG NO PHAI TRA, HAI MAN HOA DON ==========
   (anh Viet 12/08/2026)

Bon man dung chung mot khuon: mot hang chip trang thai co dem so, mot o
tim, roi danh sach. Chip nao dang chon thi to mau; bam lai chip "Tất cả"
de bo loc.

Man nao cung doc so lieu song tu may chu, khong nho cache - ke toan mo ra
la thay dung tinh hinh luc do. */

/* Ngay dang ngan gon "11/08/2026", rong thi tra ve dau gach - posNgayVn
   co san tra ve ca thu trong tuan, dai qua cho danh sach, va no vo khi
   chuoi ngay rong. */
function ngayNgan(iso) {
  var p = String(iso || '').split('-');
  return p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : '-';
}

/* Danh sach dai qua thi may chu chi tra ve 300 dong dau. KHONG duoc im
   lang cat bot: nguoi doc se tuong da xem het. Con so dem tren chip va so
   tong van tinh tren toan bo, chi rieng danh sach bi cat. */
function mkNhacCat(soCat, donVi) {
  if (!soCat) return '';
  return '<div style="margin-top:9px;background:#fff7ed;border:1.5px solid #fed7aa;border-radius:9px;padding:9px 11px;font-size:12.5px;color:#9a3412">' +
    'Danh sách bên dưới chỉ hiện 300 ' + donVi + ' mới nhất, còn <b>' + money(soCat) + '</b> ' + donVi +
    ' nữa chưa hiện. Thu hẹp khoảng ngày hoặc bấm một chip trạng thái để xem cho đủ. Các con số tổng ở trên vẫn tính đủ.</div>';
}

var poNhom = '', poNgay = 60, poTim = '', poXem = null;
var ktBanNhom = '', ktBanNgay = 30, ktBanQuay = '', ktBanTim = '';
var ktMuaNhom = '', ktMuaNgay = 60, ktMuaTim = '';

/* Hang chip co dem so, dung chung cho ca bon man. */
function mkChipNhom(ds, dem, dangChon, thuoc) {
  return kmHangChip(ds.map(function (n) {
    var so = (dem || {})[n.k];
    return posChipNut(thuoc + '="' + h(n.k) + '"',
      n.ic + ' ' + h(n.ten) + (so != null ? ' <b>' + so + '</b>' : ''), dangChon === n.k);
  }).join(''));
}

function mkChipNgay(ds, dangChon, thuoc) {
  return kmHangChip(ds.map(function (n) {
    return posChipNut(thuoc + '="' + n[0] + '"', h(n[1]), String(dangChon) === String(n[0]));
  }).join(''));
}

function mkOTim(id, gt, moTa) {
  return '<div class="card" style="padding:10px 12px">' +
    '<input class="tin" id="' + id + '" placeholder="' + h(moTa) + '" value="' + h(gt || '') + '"></div>';
}


/* ==========================================================================
   B3 - KHUON MAN DANH SACH DUNG CHUNG (anh Viet duyet 15/08/2026)

   Man hinh o day khong biet Don mua hang la gi, khong biet Hoa don la gi.
   No chi biet doc HOP DONG DU LIEU ma tang khung A2 tra ve:

       cot      moi cot co k, nhan, kieu (chu/tien/so/phan_tram/ngay/chip)
       dong     cac dong DA duoc may chu loc, xep va cat
       cong     dong TONG cuoi bang, cong dung nhung dong dang hien
       tom_tat  the so lon tren dau man, la TIEN THAT da loai don huy
       chip     ds cac chip, chip dang chon, va so dem tung chip
       loc      khai bao bo loc kem gia tri dang ap
       tong_dong / bi_cat / gioi_han

   Nghia la: them mot man danh sach moi tu nay ve sau KHONG phai viet mot
   dong JavaScript nao. Chi khai bao cot va bo loc ben Python. Dung nhu
   phan he Bao cao da chung minh hom 14/08: them BC13 den BC16 chi mat
   phan may chu, giao dien tu hien.

   Chay SONG SONG voi cac man cu, khong thay the man nao.
   ========================================================================== */

/* Tien to kg (khung), KHONG dung kh: man Khach hang o duoi da co khO() va
   khMa roi. Lan dau dat tien to kh thi ham khO cua man khach hang khai sau
   de len ham cua khuon, the so lon in ra [object Object] va so tien khong
   duoc dinh dang - bat duoc luc chay thu tren may that 15/08/2026.
   Day dung la benh cua mot file 20.000 dong voi 124 bien toan cuc, tuc ly
   do phai lam B1 tach file. */
var kgMa = '', kgXem = {}, kgTS = {};

function kgMo(ma) { kgMa = ma; go(scrKhungDs); }

function kgTs(ma) {
  if (!kgTS[ma]) kgTS[ma] = { so_ngay: 60, chip: '' };
  return kgTS[ma];
}

/* Mot o trong bang. Giong bcO cua bao cao, them kieu chip. */
function kgO(c, v, kq) {
  if (c.kieu === 'tien') return money(Math.round(flt0(v))) + ' đ';
  if (c.kieu === 'so') return money(Math.round(flt0(v) * 100) / 100);
  if (c.kieu === 'phan_tram') return (Math.round(flt0(v) * 10) / 10) + '%';
  if (c.kieu === 'ngay') { var s = String(v == null ? '' : v).slice(0, 10); return s ? ngayNgan(s) : ''; }
  if (c.kieu === 'chip') return kgTenChip(kq, v);
  return h(String(v == null ? '' : v));
}

function kgChipInfo(kq, k) {
  var ra = null;
  ((kq.chip && kq.chip.ds) || []).forEach(function (x) { if (x.k === k) ra = x; });
  return ra;
}

function kgTenChip(kq, k) {
  var c = kgChipInfo(kq, k);
  if (!c) return h(String(k == null ? '' : k));
  var mau = KG_MAU[k] || '#374151';
  return '<span style="color:' + mau + ';font-weight:700;white-space:nowrap">' + c.ic + ' ' + h(c.ten) + '</span>';
}

/* Mau theo viec con phai lam, khong theo ma ky thuat: do la viec gap,
   cam la cho xu ly, xam la khong con phai lam gi. */
var KG_MAU = {
  tre_hen: '#b3261e', qua_han: '#b3261e', cho_hoa_don: '#b45309',
  con_no: '#b45309', nhap: '#6b7280', huy: '#9ca3af',
  xong: '#0f766e', da_tra: '#0f766e', dong: '#6b7280', da_sua: '#7c3aed'
};

/* ---- the so lon tren dau man: TIEN THAT ---- */
function kgTheTomTat(kq) {
  var ds = kq.tom_tat || [];
  if (!ds.length) return '';
  var chinh = ds[1] || ds[0];
  var phu = ds.filter(function (x) { return x !== chinh; });
  return '<div class="card" style="padding:13px 14px">' +
    '<div style="font-size:12px;color:#98a2b3;letter-spacing:.3px">' +
      h((chinh.nhan || '').toUpperCase()) + ' · TIỀN THẬT' + '</div>' +
    '<div style="font-size:26px;font-weight:800;line-height:1.25">' + kgO(chinh, chinh.gt, kq) + '</div>' +
    '<div style="font-size:12.5px;color:#6b7280;margin-top:2px">' +
      phu.map(function (x) { return h(x.nhan) + ' ' + kgO(x, x.gt, kq); }).join(' · ') + '</div>' +
    /* Anh Viet dan 15/08/2026: ke toan phai hieu ngay vi sao con so tren
       dau man khac dong TONG cuoi bang. Noi thang bang chu, khong dua vao
       tooltip - dien thoai khong co chuot de ro chuot len. */
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:7px;line-height:1.6;' +
      'border-top:1px dashed #e5e7eb;padding-top:7px">' +
      'Con số này tính trên <b>toàn bộ ' + money(kq.chip && kq.chip.dem ? kq.chip.dem[''] : kq.tong_dong) +
      '</b> dòng của khoảng đang lọc, đã loại đơn huỷ và đơn chưa ghi sổ, và <b>không đổi</b> khi bấm chip. ' +
      'Dòng TỔNG cuối bảng là phép cộng của đúng những dòng đang hiện.</div>' +
    '</div>';
}

/* ---- thanh bo loc: doc tu khai bao, khong viet tay cho tung man ---- */
function kgThanhLoc(kq) {
  var ts = kgTs(kq.ma), ra = '', ho = [], nut = '', soLoc = 0, c = kq.chip || {}, dem = c.dem || {};
  /* Hàng chip trạng thái kèm số đếm đứng đầu, rồi khoảng ngày; ô bật tắt nằm luôn trên hàng. */
  if ((c.ds || []).length) {
    ho.push({ ten: 'Trạng thái', tap: String(c.chon || ''), html: kmHangChip(c.ds.map(function (x) {
      return posChipNut('data-kgchip="' + h(x.k) + '"', x.ic + ' ' + h(x.ten) + ' <b>' + money(dem[x.k] || 0) + '</b>', String(c.chon || '') === String(x.k));
    }).join('')) });
  }
  (kq.loc || []).forEach(function (f) {
    if (f.kieu === 'ngay') {
      ho.push({ ten: 'Mọi ngày', ngay: 1, chu: locGonKhoang(ts.tu, ts.den), html:
        kmHangChip([[30, '30 ngày'], [60, '60 ngày'], [180, '6 tháng'], [0, 'Tất cả']].map(function (n) {
          var dc = !ts.tu && !ts.den && String(ts.so_ngay) === String(n[0]);
          return posChipNut('data-kgngay="' + n[0] + '"', n[1], dc);
        }).join('')) +
        '<div class="lcg-tu" style="display:flex;gap:8px;margin-top:9px;align-items:center">' +
        '<input class="tin" id="kgTu" type="date" value="' + h(ts.tu || '') + '" style="flex:1">' +
        '<input class="tin" id="kgDen" type="date" value="' + h(ts.den || '') + '" style="flex:1">' +
        (ts.tu || ts.den ? posChipNut('data-kgxoangay="1"', '✕', false, true) : '') +
        '</div>' });
    } else if (f.kieu === 'tim_chu' || f.kieu === 'chon_mot') {
      /* chon_mot chua khai nguon danh sach thi tam thoi go tay dung MA.
         Ghi ro "mã" trong o de khoi go ten roi tuong may hong. Khi nao lam
         A4 co danh muc dung chung thi doi o nay thanh o chon. */
      var moTa = f.kieu === 'chon_mot' ? f.nhan + ' (gõ đúng mã)' : 'Tìm ' + f.nhan.toLowerCase();
      ra += '<div class="card" style="padding:10px 12px">' +
        '<input class="tin" data-otim="1" data-oloc="' + h(f.k) + '" data-kgtxt="' + h(f.k) + '" placeholder="' + h(moTa) + '" value="' +
        h(ts[f.k] || '') + '"></div>';
    } else if (f.kieu === 'khoang_so') {
      if (+ts[f.k + '_tu'] || +ts[f.k + '_den']) soLoc = 1;
      ra += '<div class="card" style="padding:10px 12px;display:flex;flex-direction:row;gap:8px">' +
        '<input class="tin" data-oloc="' + h(f.k) + '_tu" data-kgtxt="' + h(f.k) + '_tu" type="text" data-oso="1" placeholder="' + h(f.nhan) + ' từ" value="' + h(ts[f.k + '_tu'] || '') + '" style="flex:1">' +
        '<input class="tin" data-oloc="' + h(f.k) + '_den" data-kgtxt="' + h(f.k) + '_den" type="text" data-oso="1" placeholder="đến" value="' + h(ts[f.k + '_den'] || '') + '" style="flex:1"></div>';
    } else if (f.kieu === 'co') {
      nut += posChipNut('data-kgco="' + h(f.k) + '"', h(f.nhan), !!ts[f.k]);
    }
  });
  return locGonThe(ho, { nut: nut, boHien: soLoc }) + ra;
}

/* ---- bang cat dong: im lang o cho nay la nguy hiem nhat ---- */
function kgNhacCat(kq) {
  if (!kq.bi_cat) return '';
  return '<div class="card" style="padding:11px 13px;border:1.5px solid #fcd34d;background:#fffbeb">' +
    '<div style="font-size:12.5px;color:#92400e;line-height:1.65">' +
    'Khoảng này có <b>' + money(kq.tong_dong) + '</b> dòng, màn hình đang hiện <b>' + money(kq.gioi_han) +
    '</b> dòng đầu, còn <b>' + money(kq.bi_cat) + '</b> dòng chưa hiện. ' +
    'Thu hẹp khoảng ngày, gõ tìm, hoặc bấm một chip trạng thái để xem cho đủ. ' +
    'Thẻ số ở trên vẫn tính đủ cả ' + money(kq.tong_dong) + ' dòng.</div></div>';
}

/* ---- dang bang: cho may tinh va cho luc doi chieu so ---- */
function kgVeBang(kq) {
  if (!(kq.dong || []).length) return kgRong();
  var phai = { tien: 1, so: 1, phan_tram: 1 };
  var html = '<div class="card" style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:13px">' +
    '<thead><tr>' + kq.cot.map(function (c) {
      return '<th style="text-align:' + (phai[c.kieu] ? 'right' : 'left') + ';padding:10px 12px;background:#f8fafc;color:#6b7280;font-size:11.5px;font-weight:700;white-space:nowrap;position:sticky;top:0">' + h(c.nhan) + '</th>';
    }).join('') + '</tr></thead><tbody>';
  kq.dong.forEach(function (r, i) {
    html += '<tr data-kgdong="' + h(r[kq.cot[0].k]) + '" style="border-top:1px solid #f2f4f7' + (i % 2 ? ';background:#fcfdfe' : '') + '">' +
      kq.cot.map(function (c, j) {
        return '<td style="text-align:' + (phai[c.kieu] ? 'right' : 'left') + ';padding:9px 12px;white-space:nowrap' + (j === 0 ? ';font-weight:600' : '') + '">' + kgO(c, r[c.k], kq) + '</td>';
      }).join('') + '</tr>';
  });
  if (kq.cong && Object.keys(kq.cong).length) {
    /* Dong TONG de mau XAM, khac han the TIEN THAT mau xanh o tren, va ghi
       ro dang cong bao nhieu dong. Hai con so khac nhau va deu dung; cai
       nguy hiem la de ke toan tuong chung la mot. */
    html += '<tr style="border-top:2px solid #e5e7eb;background:#f3f4f6;font-weight:800">' +
      kq.cot.map(function (c, j) {
        if (j === 0) return '<td style="padding:10px 12px;white-space:nowrap;color:#4b5563">TỔNG ' + money(kq.dong.length) + ' dòng đang hiện</td>';
        var v = kq.cong[c.k] == null ? '' : kgO(c, kq.cong[c.k], kq);
        return '<td style="text-align:' + (phai[c.kieu] ? 'right' : 'left') + ';padding:10px 12px;white-space:nowrap;color:#4b5563">' + v + '</td>';
      }).join('') + '</tr>';
  }
  return html + '</tbody></table></div>';
}

/* ---- dang the: cho dien thoai, dung kieu cu nhan vien da quen ---- */
function kgVeThe(kq) {
  if (!(kq.dong || []).length) return kgRong();
  var cot = kq.cot, dau = cot[0];
  var cTien = null, cChip = null;
  cot.forEach(function (c) {
    if (!cTien && c.kieu === 'tien') cTien = c;
    if (!cChip && c.kieu === 'chip') cChip = c;
  });
  var con = cot.filter(function (c) { return c !== dau && c !== cTien && c !== cChip; });
  return '<div class="lst">' + kq.dong.map(function (r) {
    return '<div class="shi" data-kgdong="' + h(r[dau.k]) + '" style="display:flex;gap:10px;align-items:flex-start;padding:12px 14px;border-bottom:1px solid #f2f4f7">' +
      '<div style="flex:1;min-width:0">' +
      '<b style="font-size:14.5px">' + kgO(dau, r[dau.k], kq) + '</b>' +
      /* Bo o rong va o bang 0: dang the la de liec nhanh tren dien thoai,
         bay "Tre (ngay) 0" tren tung dong chi lam roi mat. Dang bang van
         hien du moi o de doi chieu. */
      '<div style="font-size:12px;color:#98a2b3;margin-top:2px">' +
        con.filter(function (c) {
          var v = r[c.k];
          if (v == null || v === '') return false;
          if (c.kieu === 'so' || c.kieu === 'tien' || c.kieu === 'phan_tram') return flt0(v) !== 0;
          return true;
        }).map(function (c) { return h(c.nhan) + ' ' + kgO(c, r[c.k], kq); }).join(' · ') + '</div>' +
      (cChip ? '<div style="font-size:12px;margin-top:3px">' + kgO(cChip, r[cChip.k], kq) + '</div>' : '') +
      '</div>' +
      (cTien ? '<b style="white-space:nowrap">' + kgO(cTien, r[cTien.k], kq) + '</b>' : '') +
      '</div>';
  }).join('') + '</div>';
}

function kgRong() {
  return '<div class="card"><div class="emp" style="padding:26px"><div class="e1">🫙</div><div>Không có dòng nào khớp bộ lọc này.</div></div></div>';
}

/* ---- man hinh ---- */
async function scrKhungDs() {
  var ma = kgMa, ts = kgTs(ma);
  frame('Danh sách', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc dữ liệu...</div></div>');
  var conMan = vgbManNay(scrKhungDs);
  var goi = { ma: ma };
  Object.keys(ts).forEach(function (k) {
    if (ts[k] !== '' && ts[k] != null) goi[k] = ts[k];
  });
  var kq;
  try { kq = await api('vagabond.khung.ds.chay', goi); }
  catch (e) {
    if (conMan()) frame('Danh sách', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
    return;
  }
  /* PR B: đã sang màn khác trong lúc chờ thì không vẽ đè (vgbManNay, phần 01). */
  if (!conMan()) return;

  var xem = kgXem[ma] || 'the';
  var html = kgTheTomTat(kq) +
    kgThanhLoc(kq) +
    '<div class="card" style="padding:10px 12px">' + kmHangChip(
      posChipNut('data-kgxem="the"', '🗂️ Thẻ', xem === 'the') +
      posChipNut('data-kgxem="bang"', '📋 Bảng', xem === 'bang')
    ) + '</div>' +
    kgNhacCat(kq) +
    (xem === 'bang' ? kgVeBang(kq) : kgVeThe(kq)) +
    '<div style="text-align:center;color:#a0a6b4;font-size:11.5px;padding:9px 14px 60px;line-height:1.6">' +
      h(kq.ten) + ' · ' + (kq.tu ? h(kq.tu) + ' đến ' + h(kq.den) : 'tất cả các kỳ') +
      ' · màn này dựng từ khuôn dùng chung, số liệu do máy chủ cộng.</div>';

  /* Nút + góc phải, dùng đúng cơ chế fab có sẵn của khung app chứ không tự
     nhét một nút vào thân màn: nút trong thân màn sẽ cuộn theo nội dung,
     và mất hút ngay khi danh sách dài hơn một trang.

     Chỉ có nút khi máy chủ trả về khối `tao`, tức là tài khoản này thật sự
     được tạo mới ở danh mục đó. */
  var b = frame(kq.ten, html, kq.tao ? { fab: 1 } : undefined);
  var nTao = document.getElementById('vgbFab');
  if (nTao) {
    nTao.title = kq.tao.nhan;
    nTao.onclick = function () { kgMoTao(kq); };
  }
  b.onclick = function (e) {
    var t = e.target.closest('[data-kgchip]');
    if (t) { ts.chip = t.getAttribute('data-kgchip'); return go(scrKhungDs, true); }
    t = e.target.closest('[data-kgngay]');
    if (t) { ts.so_ngay = parseInt(t.getAttribute('data-kgngay'), 10); ts.tu = ''; ts.den = ''; return go(scrKhungDs, true); }
    t = e.target.closest('[data-kgxoangay]');
    if (t) { ts.tu = ''; ts.den = ''; return go(scrKhungDs, true); }
    t = e.target.closest('[data-kgxem]');
    if (t) { kgXem[ma] = t.getAttribute('data-kgxem'); return go(scrKhungDs, true); }
    t = e.target.closest('[data-kgco]');
    if (t) { var k = t.getAttribute('data-kgco'); ts[k] = ts[k] ? 0 : 1; return go(scrKhungDs, true); }
  };
  ['kgTu', 'kgDen'].forEach(function (id) {
    var o = document.getElementById(id);
    if (o) o.onchange = function () {
      ts.tu = (document.getElementById('kgTu') || {}).value || '';
      ts.den = (document.getElementById('kgDen') || {}).value || '';
      if (ts.tu && ts.den) go(scrKhungDs, true);
    };
  });
  Array.prototype.forEach.call(b.querySelectorAll('[data-kgtxt]'), function (o) {
    o.onchange = function () { ts[o.getAttribute('data-kgtxt')] = o.value; go(scrKhungDs, true); };
  });
}



/* ========== NÚT TẠO MỚI VÀ FORM NHẬP LIỆU DÙNG CHUNG ==========

Anh Việt 21/08/2026: *"Hiện tại App mới chỉ cho phép xem và tra cứu. Em hãy
thiết kế thêm nút Tạo mới (nổi bật, thường là nút + hoặc nút hành động ở góc
phải màn hình) trong tất cả các màn hình danh sách của phân hệ này... Xây
dựng Form nhập liệu (Form View) tương ứng... tối ưu với giao diện Mobile App."*

MỘT form cho cả mười ba danh mục, không phải mười ba màn chép tay. Máy chủ
khai ô nào thì màn dựng ô đó; thêm một danh mục về sau chỉ là thêm khai báo
bên Python, không đụng một dòng JavaScript nào.

Nút chỉ hiện khi MÁY CHỦ trả về khối `tao` - và máy chủ chỉ trả khi tài
khoản này thật sự được tạo. Bày ra một cái nút bấm vào báo lỗi quyền là một
cách nói dối nhẹ. */

var kgForm = null;   /* {ma, nhan, ghi_chu, o:[...], gt:{}} */

function kgMoTao(kq) {
  var t = kq.tao;
  if (!t) return;
  /* Danh mục có màn tạo riêng tốt hơn form chung thì dẫn sang màn đó. */
  if (t.di_toi) return vgbGo(t.di_toi);
  kgForm = { ma: kq.ma, nhan: t.nhan, ghi_chu: t.ghi_chu, o: t.o || [], gt: {} };
  (kgForm.o || []).forEach(function (c) {
    if (c.mac_dinh !== undefined && c.mac_dinh !== null) kgForm.gt[c.k] = c.mac_dinh;
  });
  go(scrKgTao);
}

function kgOVe(c, gt) {
  var v = gt[c.k];
  var id = 'kgo_' + c.k;
  var nhan = '<div class="vxl">' + h(c.nhan) + (c.bat_buoc ? ' <span style="color:#d92d20">*</span>' : '') + '</div>';
  var o = '';
  if (c.kieu === 'co') {
    return '<label style="display:flex;align-items:center;gap:11px;background:#fff;border-radius:12px;' +
      'padding:13px 14px;margin-top:12px"><input type="checkbox" id="' + id + '" data-kgo="' + h(c.k) + '"' +
      (v ? ' checked' : '') + ' style="width:22px;height:22px;flex:none">' +
      '<div style="flex:1;min-width:0"><div style="font-size:14.5px;font-weight:600;color:#101828">' +
      h(c.nhan) + '</div>' +
      (c.mo_ta ? '<div style="font-size:11.5px;color:#98a2b3;margin-top:2px;line-height:1.5">' + h(c.mo_ta) + '</div>' : '') +
      '</div></label>';
  }
  if (c.kieu === 'chon') {
    o = '<select class="vxs" id="' + id + '" data-kgo="' + h(c.k) + '">' +
      (c.bat_buoc ? '' : '<option value="">- chưa chọn -</option>') +
      (c.chon || []).map(function (x) {
        return '<option value="' + h(x[0]) + '"' + (String(v) === String(x[0]) ? ' selected' : '') + '>' +
          h(x[1]) + '</option>';
      }).join('') + '</select>';
  } else if (c.kieu === 'lien_ket') {
    /* Ô liên kết: gõ chữ, máy chủ tra, chọn một dòng. Danh sách KHÔNG kéo
       hết về: doctype Customer của tiệm có 43.220 dòng. */
    o = '<input class="vxi" id="' + id + '" data-kglk="' + h(c.k) + '" autocomplete="off" ' +
      'placeholder="' + h(c.goi_y || 'Gõ vài chữ để tìm') + '" value="' + h(v == null ? '' : v) + '">' +
      '<div id="' + id + '_ds" style="display:none;background:#fff;border:1px solid #e4e7ec;border-radius:10px;' +
      'margin-top:4px;max-height:190px;overflow-y:auto"></div>';
  } else if (c.kieu === 'chu_dai') {
    o = '<textarea class="vxi" id="' + id + '" data-kgo="' + h(c.k) + '" rows="3" ' +
      'placeholder="' + h(c.goi_y || '') + '" style="font-family:inherit">' + h(v == null ? '' : v) + '</textarea>';
  } else {
    var so = (c.kieu === 'so' || c.kieu === 'tien');
    o = '<input class="vxi' + (c.kieu === 'tien' ? ' tien' : '') + '" id="' + id + '" data-kgo="' + h(c.k) + '"' +
      (c.kieu === 'ngay' ? ' type="date"' : '') +
      (c.kieu === 'so' ? ' data-oso="1" inputmode="decimal"' : (so ? ' inputmode="numeric"' : '')) +
      ' placeholder="' + h(c.goi_y || '') + '" value="' +
      h(v == null ? '' : (c.kieu === 'tien' ? tienChuoi(v) : v)) + '">';
  }
  return nhan + o +
    (c.mo_ta ? '<div style="font-size:11.5px;color:#98a2b3;margin-top:5px;line-height:1.5">' + h(c.mo_ta) + '</div>' : '');
}

function scrKgTao() {
  var f = kgForm;
  if (!f) return go(scrKhungDs, true);
  var html = '<div class="vxf">' +
    (f.ghi_chu
      ? '<div style="font-size:12.5px;color:#92400e;background:#fffbeb;border:1px solid #fde68a;' +
        'border-radius:10px;padding:10px 12px;line-height:1.6">' + h(f.ghi_chu) + '</div>'
      : '') +
    f.o.map(function (c) { return kgOVe(c, f.gt); }).join('') +
    '<div style="font-size:11.5px;color:#98a2b3;margin-top:16px;line-height:1.6">' +
    'Ô có dấu <span style="color:#d92d20">*</span> là bắt buộc. Máy chủ kiểm lại ' +
    'một lần nữa trước khi ghi, nên điền thiếu thì nó nói rõ thiếu ô nào.</div>' +
    '</div>';

  var b = frame(f.nhan, html, {
    footer: '<button class="btn" id="kgLuu" style="margin:0">Lưu lại</button>'
  });

  b.querySelectorAll('[data-kgo]').forEach(function (n) {
    var k = n.getAttribute('data-kgo');
    var doc = function () {
      f.gt[k] = (n.type === 'checkbox') ? (n.checked ? 1 : 0)
        : (n.classList.contains('tien') ? soTien(n.value) : n.value);
    };
    n.onchange = doc;
    n.oninput = doc;
  });
  b.querySelectorAll('[data-kglk]').forEach(function (n) { kgGanLienKet(f, n); });

  document.getElementById('kgLuu').onclick = function () { kgGhi(f); };
}

/* Ô liên kết: gõ -> đợi 250ms -> hỏi máy chủ -> hiện danh sách -> bấm chọn.

   Đợi 250ms chứ không hỏi mỗi phím: gõ "Vinamilk" là tám lần hỏi, và tám
   câu trả lời về không đúng thứ tự thì ô hiện kết quả của chữ "Vinami". */
function kgGanLienKet(f, n) {
  var k = n.getAttribute('data-kglk');
  var oDs = document.getElementById('kgo_' + k + '_ds');
  var hen = null;
  function dong() { if (oDs) { oDs.style.display = 'none'; oDs.innerHTML = ''; } }
  n.oninput = function () {
    f.gt[k] = n.value;
    if (hen) clearTimeout(hen);
    hen = setTimeout(async function () {
      var r;
      try { r = await api('vagabond.khung.ds.tim_lien_ket', { ma: f.ma, o: k, tu_khoa: n.value }); }
      catch (e) { return dong(); }
      var ds = (r && r.ds) || [];
      if (!ds.length) {
        oDs.innerHTML = '<div style="padding:11px 13px;font-size:12.5px;color:#98a2b3">' +
          'Không có dòng nào khớp. Gõ ít chữ hơn thử xem.</div>';
        oDs.style.display = 'block';
        return;
      }
      oDs.innerHTML = ds.map(function (x) {
        return '<div data-kgpick="' + h(x.ma) + '" style="padding:11px 13px;font-size:13.5px;' +
          'border-bottom:1px solid #f2f4f7;cursor:pointer">' + h(x.ten) + '</div>';
      }).join('');
      oDs.style.display = 'block';
      oDs.querySelectorAll('[data-kgpick]').forEach(function (d) {
        d.onclick = function () {
          n.value = d.getAttribute('data-kgpick');
          f.gt[k] = n.value;
          dong();
        };
      });
    }, 250);
  };
  n.onblur = function () { setTimeout(dong, 220); };
}

async function kgGhi(f) {
  var thieu = f.o.filter(function (c) {
    return c.bat_buoc && !String(f.gt[c.k] == null ? '' : f.gt[c.k]).trim();
  });
  if (thieu.length) {
    return baoTin('Chưa điền: ' + thieu.map(function (c) { return c.nhan; }).join(', ') +
      '. Vui lòng điền đủ rồi bấm Lưu lại.', 'Thiếu thông tin');
  }
  busy(true);
  try {
    var r = await api('vagabond.khung.ds.tao_moi', { ma: f.ma, gt: JSON.stringify(f.gt) });
    busy(false);
    toast((r && r.loi_nhan) || 'Đã tạo xong.', 5000);
    kgForm = null;
    go(scrKhungDs, true);
  } catch (e) {
    busy(false);
    baoTin((e && e.message) || 'Chưa tạo được. Kiểm lại các ô rồi thử lần nữa.', 'Chưa lưu được');
  }
}
/* Cùng hình thức với phiếu hoàn tiền. Mỗi màn cấp bằng chứng từng bước.
 * Không suy chữ ký còn thiếu từ trạng thái sau cùng. */
function tienTrinhPhieu(buoc) {
  if (!buoc || !buoc.length) return '';
  var mo = buoc.map(function (b) { return b.ten + ': ' + (b.xong ? 'đã xong' : (b.dang ? 'đang chờ' : 'chưa xác nhận')); }).join('; ');
  return '<div role="img" aria-label="' + h(mo) + '" style="display:flex;align-items:center;max-width:240px;margin-top:7px">' + buoc.map(function (b, i) {
    var nen = b.xong ? '#12b76a' : (b.dang ? '#f79009' : '#e4e7ec');
    return (i ? '<span style="flex:1;height:3px;background:' + (b.xong && buoc[i-1].xong ? '#12b76a' : '#e4e7ec') + '"></span>' : '') +
      '<span title="' + h(b.ten) + '" style="width:19px;height:19px;flex:0 0 19px;border-radius:50%;background:' + nen + ';color:#fff;font-size:11px;line-height:19px;text-align:center;font-weight:700">' + (b.xong ? '✓' : String(i+1)) + '</span>';
  }).join('') + '</div><div style="font-size:11.5px;color:#667085;margin-top:4px;overflow-wrap:anywhere">' + h(buoc.map(function (b) { return b.ten; }).join(' · ')) + '</div>';
}

function hsTienTrinh(r) {
  if (r.la_phieu_chi || ['Huy', 'Tu choi'].indexOf(r.trang_thai) >= 0) return '';
  return tienTrinhPhieu([
    {ten:'Lập', xong:!!r.name},
    {ten:'Kế toán', xong:!!r.fin_boi, dang:r.trang_thai === 'Cho ke toan'},
    {ten:'Giám đốc', xong:!!r.gd_boi, dang:r.trang_thai === 'Cho giam doc'},
    {ten:'Thanh toán', xong:r.trang_thai === 'Da thanh toan' && !r.canh_bao_doi_chieu, dang:r.trang_thai === 'Da duyet' && !r.canh_bao_doi_chieu}
  ]);
}

function ttnbTienTrinh(r) {
  var tt = r.trang_thai;
  if (['Bi tra lai', 'Da huy'].indexOf(tt) >= 0) return '';
  /* Thưởng nhân viên chỉ một lần duyệt rồi vào kỳ lương, không có chặng kế toán. */
  if (r.loai_nghiep_vu === 'Thưởng nhân viên') return '';
  // Hai chặng duyệt có thể khác nhau theo loại/giá trị, không vẽ chữ ký GD giả.
  var muc = {Nhap:0, 'Cho duyet':1, 'Cho giam doc':1, 'Cho ke toan':2, 'Hoan tat':3, 'Da chi':3}[tt];
  if (muc === undefined) return '';
  return tienTrinhPhieu([
    {ten:'Lập', xong:muc > 0, dang:muc === 0},
    {ten:'Duyệt', xong:muc > 1, dang:muc === 1},
    {ten:'Kế toán xử lý', xong:muc > 2, dang:muc === 2}
  ]);
}

/* ==========================================================================
   v534 (issue #380) - THANH CÔNG CỤ DANH SÁCH DÙNG CHUNG

   Anh Việt chốt 28/09/2026: chip lọc, xuất Excel, chip trạng thái theo chặng
   là tối cần thiết, áp dụng cho MỌI màn danh sách. Tới v533 mỗi màn tự vẽ
   hàng chip của nó, chín màn có Excel viết riêng, còn lại không có. Đây là
   MỘT chỗ vẽ, màn nào cũng gọi, để chip ngày "Tháng trước" ở màn nào cũng
   nghĩa là cùng một khoảng và nút Excel ở màn nào cũng xuất đúng tập đang
   lọc (máy chủ: vagabond/khung/cong_cu_ds.py).

   Thứ tự khối cố định, theo đặc tả trong docs/van-hanh-agent/cong-viec/
   issue-380.md mục "Giao diện":
     1. hàng chip chặng
     2. các hàng chip lọc riêng của màn, mỗi họ một màu
     3. hàng chip ngày (Tuỳ chọn mới hiện hai ô ngày)
     4. ô tìm và nút viền Xuất Excel trên cùng một hàng

   Cách dùng:
     html += dsCongCu(c);                 vẽ
     dsCongCuNoi(khung, c, doi);          nối sự kiện sau khi frame()
   `doi(ho, k)` được gọi khi bấm chip (ho = 'chang', tên họ lọc, 'ky') hoặc
   khi gõ tìm (ho = 'tim') hay đổi ô ngày (ho = 'tu' / 'den'). Màn tự lưu
   lựa chọn vào biến của nó rồi vẽ lại. Nút Excel gọi c.xuat.man với bộ lọc
   c.xuat.loc(), màn không phải viết gì thêm.
   ========================================================================== */
var DS_KY = [['', 'Mọi ngày'], ['hom_nay', 'Hôm nay'], ['7_ngay', '7 ngày'],
  ['thang_nay', 'Tháng này'], ['thang_truoc', 'Tháng trước'], ['tuy_chon', 'Tuỳ chọn']];

/* v819 (anh Việt 15/12/2026, ảnh màn Quản lý đơn hàng đặt trước): bốn họ chip
   xuống dòng chiếm gần hết màn 390 px. Màn khai c.cuon thì mỗi họ là MỘT hàng
   cuộn ngang (2b.3), kéo chuột được trên máy tính (95-cuon-ngang.js). Màn chưa
   khai giữ hàng xuống dòng như cũ. them: chip riêng của màn nối cuối hàng.
   Viết thẳng trong dsccHang (không tách hàm): các ca hành vi nạp dsccHang riêng lẻ. */
function dsccHang(ho, ds, dem, chon, tatCa, mau, hienDu, them) {
  var so = function (k) { var n = (dem || {})[k || 'tat_ca']; return n ? ' <b>' + money(n) + '</b>' : (hienDu && k ? ' <b>0</b>' : ''); };
  var ra = [];
  if (tatCa) ra.push(posChipNut('data-dscc="' + h(ho) + '|"', h(tatCa) + so(''), !chon, false, mau));
  (ds || []).forEach(function (x) {
    /* Chip không có dòng nào thì ẩn, trừ chip đang chọn: bấm rồi mà chip
       biến mất thì người dùng không biết mình đang lọc theo gì. */
    /* v646: hàng nào cần thấy đủ danh mục (điểm bán ở màn Đối soát chuyển
       khoản) thì truyền hienDu, chip 0 vẫn hiện kèm số 0. */
    if (dem && !dem[x.k] && chon !== x.k && !hienDu) return;
    ra.push(posChipNut('data-dscc="' + h(ho) + '|' + h(x.k) + '"',
      (x.ic ? x.ic + ' ' : '') + h(x.ten) + so(x.k), chon === x.k, false, mau));
  });
  if (them) ra.push(them);
  if (!ra.length) return '';
  return kmHangChip(ra.join(''));
}

/* v617: thanh tiến độ kiểu bước 1-2-3-4 dùng chung (anh Việt 28/10/2026:
   "phần Sales làm việc hay những chỗ có tiến độ thì phải hiển thị thanh tiến
   độ kiểu 1, 2, 3, 4").

   buoc: [{ ten, n (số đếm, tuỳ), loi (bước hỏng, tuỳ) }]. hienTai: chỉ số bước
   đang ở; các bước trước là xong, bước sau là chờ. hienTai >= số bước thì mọi
   bước đã xong. Mỗi màn có một hàm THUẦN tính hienTai (buocChienDich,
   buocVanDon, buocGoi...) để ca kiểm gọi thẳng. */
/* v923 (anh Việt 20/12, màn Nguồn đối soát: bước 2 đang chờ duyệt mà bước 3, 4, 5 máy đã làm xong vẫn
   xám số, trong khi danh sách Tiến độ ngay dưới có dấu xanh): bước có thể xong KHÔNG theo thứ tự. Khai
   xong: true trên bước đó thì bước vẽ dấu xanh dù nằm sau bước đang ở. Đoạn nối giữa hai bước chỉ xanh
   khi bước TRƯỚC nó đã xong (lớp lien), nên không vẽ một đường xanh liền qua bước còn chờ.
   Giữ trọn trong một hàm: nhiều ca kiểm nạp riêng veBuoc. */
function veBuoc(buoc, hienTai, nhan) {
  buoc = buoc || [];
  var i0 = Math.max(0, Math.min(buoc.length, +hienTai || 0));
  var tts = buoc.map(function (b, i) {
    b = b || {};
    return b.loi ? 'loi' : (i < i0 || (i !== i0 && b.xong === true)) ? 'xong' : i === i0 ? 'dang' : 'cho';
  });
  return '<div class="buoc" role="list" data-buoc="' + i0 + '"' + (nhan ? ' aria-label="' + h(nhan) + '"' : '') + '>' +
    buoc.map(function (b, i) {
      var tt = tts[i], lien = i > 0 && tts[i - 1] === 'xong' && (tt === 'xong' || tt === 'dang');
      return '<div class="b ' + tt + (lien ? ' lien' : '') + '" role="listitem" data-buocso="' + (i + 1) + '"' + (i === i0 ? ' aria-current="step"' : '') + '>' +
        '<span class="so">' + (tt === 'xong' ? '✓' : tt === 'loi' ? '!' : (i + 1)) + '</span>' +
        '<span class="t">' + h(b.ten) + '</span>' +
        (b.n != null ? '<span class="n">' + money(b.n) + '</span>' : '') + '</div>';
    }).join('') + '</div>';
}

/* ==========================================================================
   v952 (anh Việt 22/12/2026: "bấm vào thì nó mới sổ ra cho toàn bộ app luôn",
   chọn hướng B) - GOM CHIP LỌC

   Mọi màn danh sách gom các bộ lọc trong MỘT hàng, mỗi bộ lọc một chip. Bấm
   chip nào thì các lựa chọn của bộ lọc đó sổ ra ngay dưới, chọn xong tự thu.
   Chưa lọc: chip nhạt ghi tên bộ lọc. Đang lọc: chip tô đậm ghi giá trị và
   xếp lên đầu hàng. Khoảng ngày luôn ghi khoảng đang xem.

   Cách dùng:
     html += locGonThe([{ ten: 'Trạng thái', html: <hàng chip như cũ> },
                        { ten: 'Khoảng ngày', html: ..., ngay: 1 }], { nut, duoi });
   Chip gốc GIỮ NGUYÊN trong trang (chỉ nằm trong ô ẩn), nên bộ nghe của màn
   (data-*, onclick) không phải đổi gì.
     ngay: khoảng ngày; hàng không có chip "tất cả" đứng đầu thì không tô đậm.
     chu:  chữ ghi trên chip khi không chip nào chọn (khoảng ngày tự điền).
     chon: hàng bật tắt không có chip "tất cả" (bấm lại là bỏ), chip nào bật cũng là đang lọc.
     phai: luôn phải chọn một (điểm bán, bộ phận đang xếp lịch): ghi giá trị, không tô đậm.
     nhieu: bật được nhiều lựa chọn cùng lúc, chip ghi tên và số đang bật.
     nut:  chip bật tắt, chip Bỏ lọc nằm luôn trên hàng.
     duoi: phần luôn hiện dưới hàng chip (ô tìm, hai ô ngày tuỳ chọn, nút).
     tap:  giá trị đang chọn của bộ lọc: hàng có thêm chip Chọn nhiều, loại trừ. Màn phải hiểu 'a|b' và '!a|b' (locKhop,
           locTim), bộ nghe của màn đọc thẳng thuộc tính data- của chip như cũ. Chip chọn nhiều đang bật mang giá trị đó.
     mac:  số thứ tự chip mặc định của khoảng ngày KHÔNG có chip "tất cả" (bỏ lọc thì về chip này; có chip tất cả thì luôn về tất cả).
     ma:   tên riêng của màn để nhớ bộ lọc đã lưu; không khai thì lấy theo địa chỉ màn và thuộc tính của chip đầu.
     bo:   tên thuộc tính data- của nút bỏ lọc do màn tự xử (màn đặt lại mọi biến lọc rồi vẽ một lần).
           Không khai thì nút Bỏ lọc bấm hộ từng chip về mặc định. boHien: hiện nút cả khi chưa chip nào đang lọc.
           bo 'khong': không có nút (màn có hai hàng chip, nút nằm ở hàng kia).
   ========================================================================== */
var LCG_NHIEU = 8;
var LCG_DAU_X = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';

/* Chip nhãn rút gọn khai data-lcgdu="tên đầy đủ": bảng chọn một và bảng Chọn nhiều hiện tên đầy đủ, chip vẫn gọn. */
var LCG_CHIP = '.posc,.chip,[aria-pressed]';
/* THUẦN: chip có đang chọn không. Chip có lớp posc, chip thì theo lớp: màn đổi lớp tại chỗ mà aria-pressed do
   vgbChipPhim gắn lúc vẽ vẫn còn giá trị cũ (Codex #939). Chip không có hai lớp đó mới theo aria-pressed. */
function locGonDang(lop, pressed) {
  if (lop.indexOf('posc') >= 0 || lop.indexOf('chip') >= 0) return lop.indexOf('posc-on') >= 0 || lop.indexOf('on') >= 0;
  return pressed;
}
/* THUẦN: mã của một chip để nhớ trong bộ lọc đã lưu: thuộc tính data- của màn ("ptt=cho"), chip không có thì theo chữ
   bỏ số đếm. Chip mở ô chọn ngày khai data-khong-luu. Chip Chọn nhiều đang bật mang mã như chip thường của cùng bộ lọc. */
function locGonMa(tt, chu) {
  var ra = [], m, mau = /\bdata-([a-z0-9-]+)="([^"]*)"/g;
  if (tt.indexOf('data-khong-luu') >= 0) return '';
  while ((m = mau.exec(tt))) if (!/^(chipchon|phim|lcg.*|uib.*)$/.test(m[1])) ra.push(m);
  if (ra.length) return ra.map(function (x) {
    /* Chip Chọn nhiều của hàng tap: "@ptt|cho|dang" mang mã "ptt=cho|dang", y như chip thường của màn. */
    if (x[1] === 'locnhieu' && x[2].charAt(0) === '@') return x[2].slice(1).replace('|', '=');
    return (x[1] === 'locnhieu' ? 'dscc' : x[1]) + '=' + x[2];
  }).map(locGonGiaiMa).join('&');
  return 'chu=' + locGonGiaiMa(String(chu).replace(/<b>[\s\S]*?<\/b>/g, '').replace(/<[^>]*>/g, ' ')).replace(/[\d(),.]+/g, ' ').replace(/\s+/g, ' ').trim();
}
function locGonGiaiMa(s) { return String(s).replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&'); }
/* THUẦN: đọc một hàng chip (chuỗi HTML) ra danh sách { chu, on, ca }. Chip nhận theo lớp posc, chip hay thuộc tính aria-pressed. ca là chip "tất cả". */
function locGonDoc(html) {
  var ra = [], m, mau = /<(button|div|span)\b([^>]*(?:\bclass="[^"]*\b(?:posc|chip)\b[^"]*"|\baria-pressed=")[^>]*)>([\s\S]*?)<\/\1>/g;
  while ((m = mau.exec(String(html || '')))) {
    var lop = (m[2].match(/\bclass="([^"]*)"/) || ['', ''])[1].split(/\s+/);
    var tron = m[3].replace(/<[^>]*>/g, ' ').replace(/^[^0-9a-zà-ỹđ]+/i, '').trim();
    ra.push({ chu: m[3], du: locGonGiaiMa((m[2].match(/\bdata-lcgdu="([^"]*)"/) || ['', ''])[1]), on: locGonDang(lop, /\baria-pressed="true"/.test(m[2])), ca: /^(tất cả|mọi|cả các|xem hết)(\s|$)/i.test(tron), ma: locGonMa(m[2], m[3]) });
  }
  return ra;
}

/* THUẦN: chip gọn của một bộ lọc. Trả { chu (HTML), dam }. */
function locGonTom(f) {
  var ds = locGonDoc(f.html), chon = ds.filter(function (c) { return c.on; });
  if (f.nhieu) return { chu: h(f.ten) + (chon.length ? ' <b>' + chon.length + '</b>' : ''), dam: chon.length > 0 };
  if (!chon.length) return f.chu ? { chu: h(f.chu), dam: true } : { chu: h(f.ten), dam: false };
  if (chon[0].ca) return { chu: h(f.ten), dam: false };
  return { chu: chon[0].chu, dam: !f.phai && (!!f.chon || (chon[0] !== ds[0] && !(f.ngay && !ds[0].ca))) };
}

/* Các chip gọn, bộ lọc đang dùng lên đầu, rồi tới Trạng thái. i giữ số thứ tự ô sổ tương ứng. */
function locGonHang(ho, bo, boHien, man) {
  var ds = ho.map(function (f, i) { var t = locGonTom(f); return { i: i, ten: f.ten, chu: t.chu, dam: t.dam }; });
  /* Đang áp một bộ đã lưu thì tên nó đứng đầu. Đang lọc lẻ thì nhường chỗ cho bộ lọc đang áp, ra cuối hàng. */
  var luu = locLuuChip(ho, man), dau = luu.indexOf('lcg-l dang') >= 0 || !ds.some(function (x) { return x.dam; });
  /* v1163 (Sales xin, anh Việt 28/12/2026): đang lọc gì thì đầu hàng có nút X tắt hết một lần. */
  return (bo !== 'khong' && (boHien || ds.some(function (x) { return x.dam; })) ? '<button type="button" class="posc lcg-x" data-' + (bo || 'lcgbo') + '="1" aria-label="Bỏ hết bộ lọc" title="Bỏ hết bộ lọc"><span>Bỏ lọc</span>' +
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' : '') + (dau ? luu : '') + ds
    .sort(function (a, b) { return (b.dam ? 1 : 0) - (a.dam ? 1 : 0) || (b.ten === 'Trạng thái' ? 1 : 0) - (a.ten === 'Trạng thái' ? 1 : 0) || a.i - b.i; })
    .map(function (x) {
      var nut = '<button type="button" class="posc lcg-n' + (x.dam ? ' posc-on' : '') + '" data-lcgn="' + x.i + '" aria-expanded="false" title="' + h(x.ten) + '" aria-label="Lọc ' + h(x.ten) + ': ' +
        h(x.chu.replace(/<[^>]*>/g, '').trim()).replace(/&amp;(#?\w+;)/g, '&$1') + '"><span class="lcg-t">' + x.chu + '</span><svg class="lcg-m" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button>';
      /* Kiểu Pancake (anh Việt 28/12/2026): bộ lọc nào đang áp thì có dấu X riêng, bấm là chỉ bỏ bộ lọc đó. */
      return !x.dam ? nut : '<span class="lcg-cap">' + nut + '<button type="button" class="lcg-dx" data-lcgdx="' + h(x.ten) + '" aria-label="Bỏ lọc ' + h(x.ten) + '" title="Bỏ lọc ' + h(x.ten) + '">' + LCG_DAU_X + '</button></span>';
    }).join('') + (dau ? '' : luu);
}

/* Chip đứng riêng trên hàng đang bật là đang lọc (Ẩn giao dịch đã gom, Chỉ món...), trừ chip MỞ RỘNG danh sách
   (Xem cả bản cũ) khai data-mo-rong. */
var LCG_MO_RONG = 'data-mo-rong';
function locGonNutBat(khoi) {
  return Array.prototype.filter.call(khoi.querySelectorAll('.posc-on,.chip.on'), function (c) { return c.closest('.lcg-h') && !c.closest('.lcg-c') && !c.hasAttribute(LCG_MO_RONG); });
}
/* Bộ lọc đứng NGOÀI hàng chip (ô số tiền, khoảng số, ô bước bấm để lọc) khai data-oloc="1", màn khai thêm boHien khi
   nó đang lọc. Trả những cái đang lọc: ô nhập có giá trị khác 0, ô bấm thì màn chỉ khai lúc đang chọn. */
function locGonNgoai(khoi) {
  var goc = khoi.closest('.sh,#vgbBody');
  return !goc ? [] : Array.prototype.filter.call(goc.querySelectorAll('[data-oloc]'), function (o) { return o.tagName !== 'INPUT' || (String(o.value || '').trim() && o.value !== '0'); });
}
function locGon(ho, them) {
  them = them || {};
  var hien = !!them.boHien || String(them.nut || '').split(/(?=<(?:button|div)\b)/).some(function (c) { return c.indexOf(LCG_MO_RONG) < 0 && locGonDoc(c).some(function (x) { return x.on; }); });
  ho = (ho || []).filter(function (f) { return f && f.html && (locGonDoc(f.html).length || f.html.indexOf('<button') >= 0); });
  if (!ho.length && !them.nut && !them.duoi) return '';
  ho = ho.map(locTapThem);
  var man = locLuuMan(ho, them.ma);
  return '<div class="lcg" data-lcg="1"' + (man ? ' data-lcgman="' + h(man) + '"' : '') + (them.bo ? ' data-lcgma="' + h(them.bo) + '"' : '') + (them.boHien ? ' data-lcghien="1"' : '') + '>' +
    (ho.length || them.nut ? '<div class="cuon-ngang lcg-h">' + (them.truoc || '') + '<span class="lcg-c">' + locGonHang(ho, them.bo, hien, man) + '</span>' + (them.nut || '') + '</div>' : '') +
    ho.map(function (f, i) {
      return '<div class="lcg-o" data-lcgo="' + i + '" data-lcgten="' + h(f.ten) + '"' + (f.ngay ? ' data-lcgngay="1"' : '') + (f.nhieu ? ' data-lcgnhieu="1"' : '') + (f.chon ? ' data-lcgchon="1"' : '') + (f.phai ? ' data-lcgphai="1"' : '') + (f.mac ? ' data-lcgmac="' + (+f.mac) + '"' : '') +
        (f.chu ? ' data-lcgchu="' + h(f.chu) + '"' : '') + ' role="group" aria-label="' + h(f.ten) + '" hidden>' + f.html + '</div>';
    }).join('') + (them.duoi || '') + '</div>';
}
function locGonThe(ho, them) {
  var s = locGon(ho, them);
  return s ? '<div class="card" style="padding:10px 12px">' + s + '</div>' : '';
}
/* Chữ khoảng ngày tự điền cho ô chu: "01/12 đến 15/12". Rỗng khi chưa điền ngày nào. */
function locGonKhoang(tu, den) {
  var d = function (s) { s = String(s || '').slice(0, 10).split('-'); return s.length === 3 ? s[2] + '/' + s[1] : ''; };
  tu = d(tu); den = d(den);
  return tu && den ? (tu === den ? tu : tu + ' đến ' + den) : tu ? 'Từ ' + tu : den ? 'Đến ' + den : '';
}

/* Mở ô của bộ lọc i, đóng các ô khác. i null là đóng hết. */
function locGonMo(khoi, i) {
  Array.prototype.forEach.call(khoi.querySelectorAll('[data-lcgo]'), function (o) { o.hidden = o.getAttribute('data-lcgo') !== i; });
  Array.prototype.forEach.call(khoi.querySelectorAll('[data-lcgn]'), function (n) { n.setAttribute('aria-expanded', n.getAttribute('data-lcgn') === i ? 'true' : 'false'); });
}
/* Màn chỉ đổi lớp chip tại chỗ, không vẽ lại cả màn: đọc lại chip gốc để chữ trên chip gọn đúng theo. */
function locGonLamMoi(khoi) {
  var c = khoi.querySelector('.lcg-c');
  if (!c) return;
  Array.prototype.forEach.call(khoi.querySelectorAll('[aria-pressed]'), function (x) {
    x.setAttribute('aria-pressed', locGonDang(String(x.className || '').split(/\s+/), x.getAttribute('aria-pressed') === 'true') ? 'true' : 'false');
  });
  c.innerHTML = locGonHang(Array.prototype.map.call(khoi.querySelectorAll('[data-lcgo]'), locGonKhai), khoi.getAttribute('data-lcgma'), khoi.hasAttribute('data-lcghien') || locGonNutBat(khoi).length > 0, khoi.getAttribute('data-lcgman'));
}
/* Đọc ngược khai báo của một bộ lọc từ ô sổ của nó. */
function locGonKhai(o) {
  return { ten: o.getAttribute('data-lcgten'), ngay: o.hasAttribute('data-lcgngay'), nhieu: o.hasAttribute('data-lcgnhieu'), chon: o.hasAttribute('data-lcgchon'), phai: o.hasAttribute('data-lcgphai'), chu: o.getAttribute('data-lcgchu') || '', html: o.innerHTML };
}

/* ---- v1163: nút Bỏ lọc và dấu X trong mọi ô tìm ---- */

/* Ô tìm của app nhận theo loại ô, chữ gợi ý, mã ô, hoặc khai thẳng data-otim="1". CSS vẽ dấu X (00-nen.js) dùng cùng điều kiện này. */
function oTimPhai(o) {
  if (!o || o.tagName !== 'INPUT' || !o.value || o.readOnly || o.disabled || o.hasAttribute('data-oso') || o.hasAttribute('data-cdtim')) return false;
  var g = o.getAttribute('placeholder') || '';
  return !!g && (o.hasAttribute('data-otim') || o.getAttribute('type') === 'search' || /[Tt]ìm/.test(g) || g.indexOf('Gõ tên') === 0 || /Tim$/.test(o.id || ''));
}
/* Xoá chữ rồi báo cho màn đúng như người dùng tự xoá: input, change, và Enter với ô chỉ nghe Enter (data-tim-enter). */
function oTimXoa(o) {
  var enter = o.hasAttribute('data-tim-enter');
  o.value = '';
  o.dispatchEvent(new Event('input', { bubbles: true }));
  if (o.isConnected) o.dispatchEvent(new Event('change', { bubbles: true }));
  if (enter && o.isConnected) o.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }));
}
/* Dấu X vẽ bằng nền ở 44 điểm cuối ô, nên nhận theo chỗ chạm. */
function oTimBam(e) {
  var o = e.target;
  if (!oTimPhai(o) || !(e.clientX > o.getBoundingClientRect().right - 44)) return;
  oTimXoa(o);
  if (o.isConnected) o.focus({ preventScroll: true });
}

/* Các chip phải bấm để một bộ lọc về mặc định. Rỗng khi bộ lọc không áp gì. */
function locGonVeMac(o) {
  var f = locGonKhai(o);
  if (f.phai || !locGonTom(f).dam) return [];
  var chip = Array.prototype.slice.call(o.querySelectorAll(LCG_CHIP)), doc = locGonDoc(f.html), ca = -1;
  doc.forEach(function (c, i) { if (c.ca && ca < 0) ca = i; });
  if (ca < 0 && f.ngay && o.hasAttribute('data-lcgmac')) ca = +o.getAttribute('data-lcgmac');
  if (ca >= 0) return chip[ca] ? [chip[ca]] : [];
  if (f.chon || f.nhieu) return chip.filter(function (c, i) { return doc[i] && doc[i].on; });
  return chip.slice(0, 1);
}
/* Ô tìm đi cùng hàng chip: ô gần nhất, leo dần từ khối chip lên tới thân màn hoặc hộp. */
function locGonOTim(khoi) {
  for (var p = khoi.parentNode; p && p.querySelectorAll; p = p.parentNode) {
    var ds = p.querySelectorAll('input');
    for (var i = 0; i < ds.length; i++) if (oTimPhai(ds[i])) return ds[i];
    if (p.id === 'vgbBody' || (p.classList && p.classList.contains('sh'))) return null;
  }
  return null;
}
var LCG_BO = 0;
/* Bộ lọc đã lưu đang được áp { tên: [mã] }, rỗng khi không áp. Màn nào đổi bộ lọc này kéo theo bộ lọc kia thì hỏi locDangAp. */
var LOC_DANG_AP = null;
/* Bộ đang áp có ghi rõ giá trị của bộ lọc ho (khoá trong dsCongCu) không. */
function locDangAp(ho) {
  return !!LOC_DANG_AP && Object.keys(LOC_DANG_AP).some(function (t) { return LOC_DANG_AP[t].some(function (m) { return m.indexOf('dscc=' + ho + '|') === 0 && m.length > ho.length + 6; }); });
}
/* Bấm hộ từng bộ lọc về mặc định. Màn vẽ lại bằng go(man, true) thì gom thành một lần vẽ (VGB_GOM_GO, phần 01).
   Màn tự hỏi máy chủ sau mỗi chip thì chờ nó trả lời rồi mới bấm bộ lọc kế, để câu trả lời cũ không đè lên. */
/* y rỗng: bỏ hết. y.chi: chỉ bỏ bộ lọc tên đó. y.loc { tên bộ lọc: [mã chip] }: đặt đúng các bộ lọc đã lưu, bộ nào không có
   trong đó thì về mặc định; khoảng ngày không lưu thì giữ ngày đang xem. Trả tên các bộ lọc không đặt được. */
async function locGonBo(khoi, y) {
  if (LCG_BO) return [];
  y = y || {};
  var da = {}, thieu = [];
  LCG_BO = 1; LOC_DANG_AP = y.loc || null;
  var man = S.stack[S.stack.length - 1], xong = {}, het = Date.now() + 15000;
  var ten = Array.prototype.map.call(khoi.querySelectorAll('[data-lcgo]'), function (o) { return o.getAttribute('data-lcgten'); });
  var trongHop = !!khoi.closest('.sh');
  var tim = function () {
    if (khoi && khoi.isConnected) return khoi;
    khoi = Array.prototype.filter.call(document.querySelectorAll('[data-lcg]'), function (k) {
      return !!k.closest('.sh') === trongHop && Array.prototype.some.call(k.querySelectorAll('[data-lcgo]'), function (o) { return ten.indexOf(o.getAttribute('data-lcgten')) >= 0; });
    })[0] || null;
    return khoi;
  };
  var con = function () { return Date.now() < het && S.stack[S.stack.length - 1] === man; };
  /* Làm một việc rồi chờ các lượt hỏi máy chủ do nó gọi, và chờ màn vẽ lại xong. */
  var lam = async function (viec) {
    var truoc = VGB_DANG_GOI;
    viec();
    for (var trong = 0; con() && (VGB_DANG_GOI > truoc || (!tim() && trong++ < 15));) await new Promise(function (ok) { setTimeout(ok, 40); });
  };
  VGB_GOM_GO = { man: man, fn: null };
  try {
    var o = y.chi ? null : locGonOTim(khoi);
    if (o) await lam(function () { oTimXoa(o); });
    /* Mỗi bộ lọc ngoài hàng chip chỉ xử một lần: đang gom lượt vẽ nên phần tử cũ còn nguyên trên màn. */
    for (var ma = {}, ng = y.chi ? 0 : 1; ng && con() && tim();) {
      ng = locGonNgoai(khoi).filter(function (n) { return !ma[n.id + '|' + n.getAttribute('data-oloc')]; })[0];
      if (!ng) break;
      ma[ng.id + '|' + ng.getAttribute('data-oloc')] = 1;
      await lam(function () { if (ng.tagName === 'INPUT') oTimXoa(ng); else ng.click(); });
    }
    /* Chip bật tắt đứng riêng trên hàng (Ẩn giao dịch đã gom, Chỉ món...). */
    (tim() && !y.chi ? locGonNutBat(khoi) : []).forEach(function (c) { if (c.isConnected) c.click(); });
    for (var lan = 0; lan < 40 && con() && tim(); lan++) {
      var bam = null;
      Array.prototype.some.call(khoi.querySelectorAll('[data-lcgo]'), function (x) {
        var tenHo = x.getAttribute('data-lcgten'), dat = y.loc && y.loc[tenHo];
        if ((y.chi && tenHo !== y.chi) || (y.loc && !dat && x.hasAttribute('data-lcgngay'))) return false;
        return (dat ? locGonDat(x, dat, da) : locGonVeMac(x)).some(function (c) {
          var k = tenHo + '|' + (dat ? locGonMaCua(c) : c.textContent.replace(/[\d\s.]+/g, ' '));
          if (xong[k]) return false;
          xong[k] = 1; bam = c;
          return true;
        });
      });
      if (!bam) break;
      await lam(function () { locTapBam(bam); });
    }
    /* Chip không có trên màn (đang 0 dòng nên ẩn, hay một nhóm Chọn nhiều): màn có hàm đổi bộ lọc thì đặt thẳng. */
    for (var th in (y.loc || {})) for (var im = 0; im < y.loc[th].length && con(); im++) {
      var m1 = y.loc[th][im], d1 = locGonHoMa(m1);
      if (da[th + '|' + m1]) continue;
      /* Mã "dscc=" đi qua hàm đổi của dsCongCu. Hàng màn tự vẽ (hoThem) có bộ nghe riêng nên đi qua chip của nó. */
      var rieng = !/^dscc=/.test(m1), h1 = d1 && rieng && tim() ? locTapHang(khoi, th) : null;
      if (h1) await lam(function () { locTapDat(h1, 'data-' + d1[0], d1[1]); });
      else if (d1 && khoi && khoi._doi && !(rieng && khoi._doiDscc)) await lam(function () { khoi._doi(d1[0], d1[1]); });
      else thieu.push(th);
    }
  } finally {
    var gom = VGB_GOM_GO.fn;
    VGB_GOM_GO = null; LCG_BO = 0; LOC_DANG_AP = null;
    if (gom && S.stack[S.stack.length - 1] === man) go(gom, true);
  }
  return thieu;
}
function locGonMaCua(c) { return (locGonDoc(c.outerHTML)[0] || {}).ma || ''; }
/* THUẦN: "dscc=diem|TCV" ra ['diem', 'TCV'], "kenh=zalo" ra ['kenh', 'zalo']. */
function locGonHoMa(ma) {
  var m = /^dscc=([^|]+)\|([\s\S]*)$/.exec(ma) || /^([a-z0-9-]+)=([\s\S]*)$/.exec(ma);
  return m && m[1] !== 'chu' ? [m[1], m[2]] : null;
}
/* Các chip phải bấm để bộ lọc o đúng như mã đã lưu; ghi vào da những mã đang đúng hoặc sắp bấm. */
function locGonDat(o, dat, da) {
  var chip = Array.prototype.slice.call(o.querySelectorAll(LCG_CHIP)), doc = locGonDoc(o.innerHTML), ten = o.getAttribute('data-lcgten');
  var nhieu = o.hasAttribute('data-lcgnhieu');
  return chip.filter(function (c, i) {
    var x = doc[i], can = x && dat.indexOf(x.ma) >= 0;
    /* Chip Chọn nhiều đang tắt hay đang giữ nhóm khác thì không bấm hộ được: nó mở bảng chọn. */
    if (!x || (c.hasAttribute('data-locnhieu') && !(can && x.on))) return false;
    if (can) da[ten + '|' + x.ma] = 1;
    return can ? !x.on : nhieu && x.on;
  });
}
/* Đang gõ dở trong ô tìm mà bấm Bỏ lọc: ô tìm mất tiêu điểm trước, màn vẽ lại vì chữ vừa gõ, nút bị thay giữa lúc
   nhấn và nhả nên cú bấm rơi mất. Giữ tiêu điểm ở ô tìm tới khi nút được bấm xong. */
function locGonGiuO(e) { if (e.target && e.target.closest && e.target.closest('.lcg-x,.lcg-dx')) e.preventDefault(); }
/* Một bộ nghe chung cho mọi màn, gắn một lần trên trang. */
function locGonBam(e) {
  var dich = e.target && e.target.closest ? e.target : null;
  var bo = dich && dich.closest('[data-lcgbo]');
  if (bo) { locGonBo(bo.closest('[data-lcg]')); return; }
  var dx = dich && dich.closest('[data-lcgdx]');
  if (dx) { locGonBo(dx.closest('[data-lcg]'), { chi: dx.getAttribute('data-lcgdx') }); return; }
  var luu = dich && dich.closest('[data-lcgluu]');
  if (luu) { locLuuMo(luu.closest('[data-lcg]')); return; }
  var tap = dich && dich.closest('[data-locnhieu]');
  if (tap && tap.getAttribute('data-locnhieu').charAt(0) === '@') { locTapMo(tap); return; }
  var nut = dich && dich.closest('[data-lcgn]');
  if (nut) {
    var khoi = nut.closest('[data-lcg]'), i = nut.getAttribute('data-lcgn'), o = khoi.querySelector('[data-lcgo="' + i + '"]');
    var chip = Array.prototype.slice.call(o.querySelectorAll(LCG_CHIP));
    var so = locGonDoc(o.innerHTML).filter(function (c) { return !c.ca; }).length - o.querySelectorAll('[data-locnhieu]').length;
    if (so > LCG_NHIEU && !o.hasAttribute('data-lcgnhieu') && !o.querySelector('input,select')) {
      var dang = -1;
      var muc = chip.map(function (c, j) {
        if (locGonDang(String(c.className || '').split(/\s+/), c.getAttribute('aria-pressed') === 'true')) dang = j;
        return { value: String(j), label: c.getAttribute('data-lcgdu') || c.textContent.replace(/\s+/g, ' ').trim(), tim: c.getAttribute('title') || '' };
      });
      muc.sort(function (a, b) { return (chip[+b.value].hasAttribute('data-locnhieu') ? 1 : 0) - (chip[+a.value].hasAttribute('data-locnhieu') ? 1 : 0); });
      var nho = locGonNho(o);
      sheet(o.getAttribute('data-lcgten'), muc, String(dang), function (m) {
        var c = chip[+m.value], n = nho();
        if (n && !c.isConnected) { var ma = locGonMaCua(c); c = Array.prototype.filter.call(n.querySelectorAll(LCG_CHIP), function (x) { return locGonMaCua(x) === ma; })[0]; }
        if (n && c) c.click();
        else if (n) toast('Mục vừa chọn không còn trên màn. Vui lòng chọn lại.', 5000);
      }, 'tim');
      return;
    }
    locGonMo(khoi, nut.getAttribute('aria-expanded') === 'true' ? null : i);
    return;
  }
  /* Chọn xong thì thu lại. Màn vẽ lại cả trang thì ô mới vốn đã thu; màn chỉ đổi lớp chip thì thu ở đây. */
  var oc = dich && dich.closest('[data-lcgo]');
  if (!oc || !dich.closest(LCG_CHIP)) return;
  setTimeout(function () {
    var k = oc.closest('[data-lcg]');
    if (!k || !k.isConnected) return;
    locGonLamMoi(k);
    locGonMo(k, null);
  }, 0);
}
if (typeof document !== 'undefined' && document.addEventListener) { document.addEventListener('click', locGonBam); document.addEventListener('click', oTimBam, true); document.addEventListener('mousedown', locGonGiuO); }

/* ---- Chọn nhiều, loại trừ và bộ lọc đã lưu (kiểu Pancake, anh Việt chọn "Cả hai đợt" 28/12/2026) ----

   Giá trị một bộ lọc vẫn là một chuỗi: 'TCV' là một, 'TCV|Q7' là một trong các, '!TCV|Q7' là trừ các mục đó ra.
   Màn so bằng locKhop thay cho dấu ===, bộ lọc khai nhieu: 1 trong dsCongCu là có chip Chọn nhiều. Máy chủ đọc cùng
   kiểu chuỗi bằng bo_loc_luu.tri. */
/* THUẦN. */
function locTri(v) {
  v = String(v == null ? '' : v);
  var tru = v.charAt(0) === '!';
  return { tru: tru, ds: (tru ? v.slice(1) : v).split('|').filter(Boolean) };
}
/* THUẦN: ghép lại, không chọn gì là rỗng (mọi dòng). */
function locGhep(ds, tru) { return ds.length ? (tru ? '!' : '') + ds.join('|') : ''; }
/* THUẦN: dòng mang giá trị co (một giá trị hay mảng) có qua bộ lọc v không. */
function locKhop(v, co) {
  var t = locTri(v);
  if (!t.ds.length) return true;
  var trung = [].concat(co).some(function (x) { return t.ds.indexOf(String(x == null ? '' : x)) >= 0; });
  return t.tru ? !trung : trung;
}
/* THUẦN: như locKhop nhưng mỗi mã là một điều kiện (còn nợ, sắp hết hạn...): co(mã) trả đúng hay sai. */
function locQua(v, co) {
  var t = locTri(v);
  return !t.ds.length || t.ds.some(function (k) { return !!co(k); }) !== t.tru;
}
/* THUẦN: giá trị có phải chọn nhiều hay loại trừ không. Hàm lọc cũ chỉ hiểu một mã thì gặp giá trị này gọi locQua với chính nó. */
function locLaNhieu(v) { var t = locTri(v); return t.tru || t.ds.length > 1; }
/* THUẦN: chữ gọn của giá trị. ten(k) trả tên hiện. */
function locChu(v, ten) {
  var t = locTri(v), ds = t.ds.map(ten), c = ds.join(', ');
  if (ds.length > 1 && c.length > 22) c = ds[0] + ' và ' + (ds.length - 1) + ' mục';
  return (t.tru ? 'Trừ ' : '') + c;
}
/* Chip cuối hàng: đang chọn nhiều hay loại trừ thì ghi giá trị, chưa thì là lối mở bảng chọn. */
function locNhieuChip(ho, v, ds, mau) {
  var t = locTri(v), on = t.tru || t.ds.length > 1;
  return posChipNut('data-locnhieu="' + h(ho + '|' + (on ? v : '')) + '"', on ? h(locChu(v, function (k) {
    return ((ds || []).filter(function (x) { return x.k === k; })[0] || { ten: k }).ten;
  })) : '☑ Chọn nhiều, loại trừ', on, false, mau);
}
/* ---- Hàng chip màn tự vẽ (khai tap trong locGon) ---- */
/* THUẦN: tên trên chip, bỏ số đếm và hình. Số đếm nằm trong thẻ <b>, <span>, hoặc ở cuối dạng "· 3", "(3)". Số trần cuối
   chữ thì giữ, vì có thể là tên (Kho 2): màn phải bọc số đếm trong <span>. */
function locTapTen(chu) {
  return locGonGiaiMa(String(chu).replace(/<(b|span)\b[^>]*>\s*\(?[\d.,]+\)?\s*<\/\1>/g, '').replace(/<[^>]*>/g, ' ')).replace(/^[^0-9a-zà-ỹđ]+/i, '').replace(/\s+/g, ' ').trim().replace(/\s*(·\s*[\d.,]+|\([\d.,]+\))$/, '');
}
/* THUẦN: các lựa chọn của hàng { thuoc: 'ptt', ds: [{ k, ten, du }] }, ten là chữ trên chip, du là tên đầy đủ nếu có. Rỗng khi chip không mang đúng một thuộc tính. */
function locTapDs(html) {
  var thuoc = '', ds = [];
  locGonDoc(html).forEach(function (c) {
    var m = /^([a-z0-9-]+)=((?:(?!&[a-z0-9-]+=)[\s\S])*)$/.exec(c.ma);
    if (!m || m[1] === 'chu' || (thuoc && m[1] !== thuoc)) return;
    thuoc = m[1];
    if (!c.ca && m[2] && m[2].charAt(0) !== '!' && m[2].indexOf('|') < 0) ds.push({ k: m[2], ten: locTapTen(c.chu), du: c.du, n: +((/<(b|span)\b[^>]*>\s*\(?([\d.,]+)\)?\s*<\/\1>/.exec(c.chu) || /(· |\()([\d.,]+)\)?\s*$/.exec(c.chu) || [])[2] || '').replace(/[.,]/g, '') || 0 });
  });
  return { thuoc: thuoc, ds: ds };
}
/* THUẦN: gắn chip Chọn nhiều vào cuối hàng. Hàng chỉ có một, hai lựa chọn thì chọn nhiều không để làm gì. */
function locTapThem(f) {
  if (f.tap === undefined || !f.html) return f;
  var x = locTapDs(f.html), t = locTri(f.tap);
  if (!x.thuoc || (x.ds.length < 3 && !t.tru && t.ds.length < 2)) return f;
  var i = f.html.lastIndexOf('</div>'), nut = locNhieuChip('@' + x.thuoc, f.tap || '', x.ds, '#0d9488');
  return Object.assign({}, f, { html: i < 0 ? f.html + nut : f.html.slice(0, i) + nut + f.html.slice(i) });
}
function locTapHang(khoi, ten) {
  return Array.prototype.filter.call(khoi.querySelectorAll('[data-lcgo]'), function (o) { var n = o.querySelector('[data-locnhieu]'); return n && o.getAttribute('data-lcgten') === ten && n.getAttribute('data-locnhieu').charAt(0) === '@'; })[0] || null;
}
/* Đưa giá trị cho màn bằng chính bộ nghe của nó: bấm một chip thật của hàng đang mang giá trị mới, xong trả lại như cũ.
   Nhiều màn bấm lại đúng giá trị đang chọn là bỏ lọc, nên giá trị không đổi thì không bấm. */
function locTapDat(o, thuoc, v) {
  if (v === locTapDang(o, thuoc)) return;
  var c = v ? null : locGonVeMac(o)[0] || Array.prototype.filter.call(o.querySelectorAll(LCG_CHIP), function (x) { return (locGonDoc(x.outerHTML)[0] || {}).ca; })[0];
  if (!v && !c) return;
  if (c && !locTapLa(c)) return c.click();
  c = o.querySelector('[' + thuoc + ']');
  if (!c) return;
  var cu = c.getAttribute(thuoc);
  c.setAttribute(thuoc, v);
  try { c.click(); } finally { c.setAttribute(thuoc, cu); }
}
/* Chip Chọn nhiều của hàng màn tự vẽ: bấm là mở bảng chọn, không phải bỏ lọc. */
function locTapLa(c) { return String(c.getAttribute('data-locnhieu') || '').charAt(0) === '@'; }
/* Giá trị hàng đang giữ, đọc từ chip đang bật. */
function locTapDang(o, thuoc) {
  var c = Array.prototype.filter.call(o.querySelectorAll(LCG_CHIP), function (x) { return locGonDang(String(x.className || '').split(/\s+/), x.getAttribute('aria-pressed') === 'true'); })[0];
  if (!c) return '';
  var n = locTapLa(c) ? c.getAttribute('data-locnhieu') : '';
  return n ? n.slice(n.indexOf('|') + 1) : c.getAttribute(thuoc) || '';
}
/* Bấm một chip để bộ lọc về mặc định. Hàng không có mục Tất cả mà đang chọn nhiều thì chỉ có chip mở bảng chọn là
   đang bật (Codex #1164): đặt giá trị rỗng qua bộ nghe của màn. */
function locTapBam(c) {
  var o = locTapLa(c) ? c.closest('[data-lcgo]') : null;
  if (o) locTapDat(o, 'data-' + locTapDs(o.innerHTML).thuoc, ''); else c.click();
}
/* Bảng chọn đang mở mà màn tự tải lại (Chat 15 giây một lượt) thì hàng chip cũ đã rời trang. Trả hàm tìm lại đúng hàng trên màn hiện tại. */
function locGonNho(o) {
  var ten = o.getAttribute('data-lcgten'), hop = !!o.closest('.sh'), thuoc = locTapDs(o.innerHTML).thuoc;
  return function () {
    if (o.isConnected) return o;
    var n = Array.prototype.filter.call(document.querySelectorAll('[data-lcgo]'), function (x) {
      return x.getAttribute('data-lcgten') === ten && !!x.closest('.sh') === hop && locTapDs(x.innerHTML).thuoc === thuoc;
    })[0];
    if (!n) toast('Màn vừa đổi nên chưa áp được bộ lọc ' + ten + '. Vui lòng chọn lại.', 5000);
    return n || null;
  };
}
function locTapMo(nut) {
  var o = nut.closest('[data-lcgo]'), khoi = nut.closest('[data-lcg]'), ten = o.getAttribute('data-lcgten'), x = locTapDs(o.innerHTML), dem = {};
  var nho = locGonNho(o);
  x.ds.forEach(function (d) { dem[d.k] = d.n; });
  var v = nut.getAttribute('data-locnhieu'), bat = locGonDoc(o.innerHTML).filter(function (c) { return c.on && !c.ca; })[0];
  v = v.slice(v.indexOf('|') + 1) || (bat ? bat.ma.slice(x.thuoc.length + 1) : '');
  locGonMo(khoi, null);
  locNhieuMo({ ten: ten, ds: x.ds.map(function (d) { return { k: d.k, ten: d.du || d.ten }; }), dem: dem, v: v, xong: function (m) { var n = nho(); if (n) locTapDat(n, 'data-' + x.thuoc, m); } });
}
/* Bảng chọn nhiều. o: { ten, ds [{ k, ten, ic }], dem, v, xong(v) }. */
function locNhieuMo(o) {
  var t = locTri(o.v), tru = t.tru, chon = {}, q = '', ds = (o.ds || []).slice();
  t.ds.forEach(function (k) { chon[k] = 1; if (!ds.some(function (x) { return x.k === k; })) ds.push({ k: k, ten: k }); });
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb loc-n"><div class="shh"><b>Lọc ' + h(o.ten) + '</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
    '<div class="loc-kieu" role="group" aria-label="Cách lọc"><button type="button" data-lnk="0">Chỉ xem các mục chọn</button><button type="button" data-lnk="1">Loại trừ các mục chọn</button></div>' +
    (ds.length > LCG_NHIEU ? '<div style="padding:8px 14px 0"><input class="nt" type="search" placeholder="Tìm nhanh..." style="height:46px;padding:0 12px"></div>' : '') +
    '<div class="shl" role="listbox" aria-multiselectable="true" aria-label="' + h(o.ten) + '"></div><div class="loc-chan"><button type="button" class="btn gh" data-lntc></button><button type="button" class="btn" data-lnok></button></div></div>';
  var lst = ov.querySelector('.shl'), inp = ov.querySelector('input');
  var thay = function () { return ds.filter(function (x) { return vgbKhop([x.ten, x.k], q); }); };
  function ve() {
    var co = thay(), so = Object.keys(chon).length, du = co.length && co.every(function (x) { return chon[x.k]; });
    lst.innerHTML = co.map(function (x) {
      var n = (o.dem || {})[x.k];
      return '<div class="shi' + (chon[x.k] ? ' on' : '') + '" role="option" tabindex="0" data-phim="1" aria-selected="' + !!chon[x.k] + '" data-ln="' + h(x.k) + '"><span class="loc-o" aria-hidden="true">' +
        (chon[x.k] ? '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 13l4 4L19 7"/></svg>' : '') +
        '</span><span style="flex:1;min-width:0">' + (x.ic ? x.ic + ' ' : '') + h(x.ten) + '</span>' + (n ? '<b style="color:#667085">' + money(n) + '</b>' : '') + '</div>';
    }).join('') || '<div class="emp"><div class="e2">Không tìm thấy</div></div>';
    Array.prototype.forEach.call(ov.querySelectorAll('[data-lnk]'), function (b) { b.setAttribute('aria-pressed', (b.getAttribute('data-lnk') === '1') === tru ? 'true' : 'false'); });
    ov.querySelector('[data-lntc]').textContent = du ? 'Bỏ chọn tất cả' : 'Chọn tất cả';
    ov.querySelector('[data-lnok]').textContent = !so ? 'Xem tất cả' : tru ? 'Loại trừ ' + so + ' mục' : 'Xem ' + so + ' mục';
  }
  document.body.appendChild(ov); ve();
  if (inp) inp.oninput = function () { q = inp.value; ve(); };
  ov.onclick = function (e) {
    if (e.target === ov || e.target.closest('.x')) return ov.remove();
    var d = e.target.closest('[data-ln]'), k = e.target.closest('[data-lnk]');
    if (d) { var m = d.getAttribute('data-ln'); if (chon[m]) delete chon[m]; else chon[m] = 1; return ve(); }
    if (k) { tru = k.getAttribute('data-lnk') === '1'; return ve(); }
    if (e.target.closest('[data-lntc]')) {
      var co = thay(), du = co.length && co.every(function (x) { return chon[x.k]; });
      co.forEach(function (x) { if (du) delete chon[x.k]; else chon[x.k] = 1; });
      return ve();
    }
    if (e.target.closest('[data-lnok]')) { ov.remove(); o.xong(locGhep(ds.map(function (x) { return x.k; }).filter(function (x) { return chon[x]; }), tru)); }
  };
}

/* Tên màn để nhớ bộ lọc. Hàng chỉ có một bộ lọc thì không cần lưu: trả rỗng, không vẽ chip Đã lưu. */
function locLuuMan(ho, ma) {
  var ds = (ho || []).filter(function (f) { return !f.phai; });
  if (ds.length < 2) return '';
  if (ma) return ma;
  var dau = '';
  ds.some(function (f) { return locGonDoc(f.html).some(function (c) { var m = /^([a-z0-9-]+)=/.exec(c.ma); if (m && m[1] !== 'chu') dau = m[1]; return !!dau; }); });
  if (!dau) return '';
  var duong = typeof S !== 'undefined' && S.duong ? S.duong.filter(Boolean).pop() || '' : '';
  return (duong.replace(/[?#].*$/, '') + ':' + dau).slice(0, 140);
}
/* THUẦN: các bộ lọc đang áp { loc: { tên: [mã] }, ngay: { tên: [mã] } }. Khoảng ngày tự điền không nhớ được (qua ngày là sai). */
function locLuuDoc(ho) {
  var ra = { loc: {}, ngay: {} };
  (ho || []).forEach(function (f) {
    if (f.phai || !locGonTom(f).dam) return;
    var ma = locGonDoc(f.html).filter(function (c) { return c.on && c.ma; }).map(function (c) { return c.ma; });
    if (f.chu || !ma.length || ma.some(function (m) { return /tuy_chon|\d{4}-\d\d-\d\d/.test(m); }) || /\d\d\/\d\d|Tuỳ chọn|Chọn ngày/.test(locGonTom(f).chu)) return;
    ra[f.ngay ? 'ngay' : 'loc'][f.ten] = ma;
  });
  return ra;
}
function locLuuKhoa(loc) { return JSON.stringify(Object.keys(loc).sort().map(function (k) { return [k, loc[k].slice().sort()]; })); }
/* Bộ lọc vừa bấm của từng màn: còn đúng như lúc bấm thì chip Đã lưu ghi tên nó. */
var LOC_LUU_DANG = {};
function locLuuTen(ho, man) {
  var d = LOC_LUU_DANG[man], nay = d && locLuuDoc(ho);
  if (!d) return '';
  /* Bộ lọc có lưu khoảng ngày thì so cả ngày. */
  var co = Object.keys(d.loc).some(function (k) { return nay.ngay[k]; });
  return locLuuKhoa(co ? Object.assign({}, nay.loc, nay.ngay) : nay.loc) === locLuuKhoa(d.loc) ? d.ten : '';
}
function locLuuChip(ho, man) {
  if (!man) return '';
  var ten = locLuuTen(ho, man);
  return '<button type="button" class="posc lcg-l' + (ten ? ' dang' : '') + '" data-lcgluu="1" aria-label="Bộ lọc đã lưu' + (ten ? ': ' + h(ten) : '') + '" title="Bộ lọc đã lưu">' +
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="' + (ten ? 'currentColor' : 'none') + '" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" aria-hidden="true"><path d="M6 4h12v16l-6-4-6 4z"/></svg><span class="lcg-t">' + h(ten || 'Đã lưu') + '</span></button>';
}
/* Bảng bộ lọc đã lưu: bấm tên là áp ngay, dưới là lưu bộ đang chọn. */
async function locLuuMo(khoi) {
  var man = khoi.getAttribute('data-lcgman'), nac = S.stack[S.stack.length - 1], kq;
  var nay = locLuuDoc(Array.prototype.map.call(khoi.querySelectorAll('[data-lcgo]'), locGonKhai));
  busy(true);
  try { kq = await api('vagabond.bo_loc_luu.ds', { man: man }); } catch (e) { busy(false); return toast(errMsg(e), 5000); }
  busy(false);
  if (S.stack[S.stack.length - 1] !== nac) return;
  var co = Object.keys(nay.loc).length || Object.keys(nay.ngay).length;
  var ov = document.createElement('div'); ov.className = 'sh';
  var dong = function (x) {
    return '<div class="loc-d"><button type="button" class="loc-ten" data-lla="' + h(x.name) + '"><b>' + h(x.ten) + '</b><span>' + (x.chung ? 'Dùng chung' : 'Của bạn') + ' · ' + h(x.mo_ta) + '</span></button>' +
      (x.sua ? '<button type="button" class="loc-sua" data-lls="' + h(x.name) + '" aria-label="Sửa ' + h(x.ten) + '">Sửa</button>' : '') + '</div>';
  };
  ov.innerHTML = '<div class="shb"><div class="shh"><b>Bộ lọc đã lưu</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div><div class="shl">' +
    (kq.ds.length ? kq.ds.map(dong).join('') : '<div class="emp" style="padding:22px 18px"><div class="e2">Chưa lưu bộ lọc nào cho màn này. Chọn các bộ lọc hay dùng, rồi mở lại đây bấm Lưu bộ lọc đang chọn.</div></div>') +
    '</div><div class="loc-chan"><button type="button" class="btn" data-llm' + (co ? '' : ' disabled') + '>' + (co ? 'Lưu bộ lọc đang chọn' : 'Chưa chọn bộ lọc nào để lưu') + '</button></div></div>';
  document.body.appendChild(ov);
  var tim = function (t) { return kq.ds.filter(function (x) { return x.name === t; })[0]; };
  ov.onclick = async function (e) {
    if (e.target === ov || e.target.closest('.x')) return ov.remove();
    var a = e.target.closest('[data-lla]'), s = e.target.closest('[data-lls]');
    if (a) { ov.remove(); return locLuuAp(khoi, tim(a.getAttribute('data-lla'))); }
    if (s) { ov.remove(); return locLuuSua(man, tim(s.getAttribute('data-lls')), kq.duoc_chung, nay); }
    if (e.target.closest('[data-llm]') && co) { ov.remove(); locLuuSua(man, null, kq.duoc_chung, nay); }
  };
}
async function locLuuAp(khoi, x) {
  if (!x) return;
  var man = khoi.getAttribute('data-lcgman');
  if (!khoi.isConnected) khoi = document.querySelector('[data-lcgman="' + man + '"]');
  if (!khoi) return;
  LOC_LUU_DANG[man] = { ten: x.ten, loc: x.loc };
  var thieu = await locGonBo(khoi, { loc: x.loc });
  /* Màn đổi lớp chip tại chỗ, không vẽ lại: ghi tên bộ lọc lên chip Đã lưu. */
  if (khoi.isConnected) locGonLamMoi(khoi);
  if (thieu.length) toast('Hiện không có mục đã lưu của bộ lọc ' + thieu.join(', ') + ' nên phần đó chưa áp.', 5000);
}
/* Lưu mới (x rỗng) hoặc sửa một bộ lọc đã lưu: tên, dùng chung, cập nhật theo bộ lọc đang chọn, xoá khỏi danh sách. */
function locLuuSua(man, x, duocChung, nay) {
  var ten = function (loc) { return Object.keys(loc).join(', '); }, coNgay = Object.keys(nay.ngay).length, coLoc = Object.keys(nay.loc).length;
  var o = function (ma, chu, bat, khoa) { return '<label class="loc-tick"><input type="checkbox" data-' + ma + (bat ? ' checked' : '') + (khoa ? ' disabled' : '') + '><span>' + chu + '</span></label>'; };
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)"><div style="font-size:var(--ui-fs-17,17.5px);font-weight:700;margin-bottom:10px">' + (x ? 'Sửa bộ lọc đã lưu' : 'Lưu bộ lọc đang chọn') + '</div>' +
    '<input class="nt" data-lsten maxlength="40" aria-label="Tên bộ lọc" placeholder="Tên bộ lọc, ví dụ: Quận 1 giao sáng" value="' + h(x ? x.ten : '') + '" style="height:48px;padding:0 12px">' +
    (x ? (coLoc || coNgay ? o('lsmoi', 'Thay bằng bộ lọc đang chọn' + (coLoc ? ' (' + h(ten(nay.loc)) + ')' : ''), 0) : '') : '<div style="font-size:14px;color:#475467;margin-top:9px">Đang lọc theo: ' + h(ten(Object.assign({}, nay.loc, nay.ngay))) + '</div>') +
    (coNgay ? o('lsngay', 'Lưu cả khoảng ngày đang chọn. Không tick thì bấm bộ lọc vẫn giữ ngày đang xem', !coLoc, !coLoc) : '') +
    (duocChung ? o('lschung', 'Dùng chung cho mọi người mở màn này', x ? x.chung : 0) : '') +
    '<button type="button" class="btn" data-lsok style="margin-top:14px">Lưu</button>' + (x ? '<button type="button" class="btn gh" data-lsan style="margin-top:9px;color:#b42318">Xoá khỏi danh sách</button>' : '') +
    '<button type="button" class="btn gh" data-lsn style="margin-top:9px">Thôi</button></div>';
  document.body.appendChild(ov);
  var tick = function (m) { var i = ov.querySelector('[data-' + m + ']'); return !!(i && i.checked); }, oTen = ov.querySelector('[data-lsten]');
  var goi = async function (ham, ts, chu) {
    busy(true);
    try { await api('vagabond.bo_loc_luu.' + ham, ts); } catch (e) { busy(false); toast(errMsg(e), 5000); return false; }
    busy(false); ov.remove(); toast(chu);
    return true;
  };
  ov.onclick = async function (e) {
    if (e.target === ov || e.target.closest('[data-lsn]')) return ov.remove();
    if (e.target.closest('[data-lsan]')) {
      if (await confirmSheet('Xoá bộ lọc ' + x.ten + '?', x.chung ? 'Bộ lọc này dùng chung, xoá là mọi người không còn thấy.' : 'Bộ lọc sẽ không còn trong danh sách của bạn.', 'Xoá', true)) goi('an', { name: x.name }, 'Đã xoá bộ lọc');
      return;
    }
    if (!e.target.closest('[data-lsok]')) return;
    var t = oTen.value.trim();
    if (!t) { oTen.focus(); return toast('Đặt tên cho bộ lọc trước.'); }
    var loc = x && !tick('lsmoi') ? Object.assign({}, x.loc, tick('lsngay') ? nay.ngay : {}) : Object.assign({}, nay.loc, tick('lsngay') ? nay.ngay : {});
    if (await goi('luu', { man: man, ten: t, loc: JSON.stringify(loc), chung: tick('lschung') ? 1 : 0, name: x ? x.name : '' }, 'Đã lưu bộ lọc ' + t)) {
      if (!x || tick('lsmoi')) LOC_LUU_DANG[man] = { ten: t, loc: loc };
      Array.prototype.forEach.call(document.querySelectorAll('[data-lcgman="' + man + '"]'), locGonLamMoi);
    }
  };
}

/* Tên bộ lọc suy từ chip "tất cả" của nó: "Mọi điểm" thành "Điểm", "Tất cả" là hàng trạng thái. */
function dsTenHo(tatCa) {
  var t = String(tatCa || '').trim();
  if (!t || t === 'Tất cả' || t === 'Mọi bill' || t === 'Mọi khách') return 'Trạng thái';
  if (t === 'Mọi ngày') return t;
  t = t.replace(/^(Mọi|Cả các|Tất cả) /, '');
  return t.charAt(0).toUpperCase() + t.slice(1);
}

/* Chip Chọn nhiều của một bộ lọc khai nhieu: 1 (chang, ho). Dưới 3 lựa chọn thì chọn nhiều không có nghĩa. */
function dsccNhieu(f) {
  return f.nhieu && ((f.ds || []).length > 2 || /[!|]/.test(f.chon || '')) ? locNhieuChip(f.k, f.chon, f.ds, f.mau || '#4338ca') : '';
}

function dsCongCu(c) {
  c = c || {};
  var ma = c.ma || 'ds';
  var ho = [], hang = [];
  if (c.chang) ho.push({ ten: c.chang.ten || dsTenHo(c.chang.tatCa || 'Mọi chặng'), html: dsccHang('chang', c.chang.ds, c.chang.dem, c.chang.chon || '', c.chang.tatCa || 'Mọi chặng', '#0d9488', false, dsccNhieu(Object.assign({ k: 'chang', mau: '#0d9488' }, c.chang))) });
  (c.ho || []).forEach(function (f) {
    ho.push({ ten: f.ten || dsTenHo(f.tatCa), ngay: /^Mọi ngày/.test(f.tatCa || ''), html: dsccHang(f.k, f.ds, f.dem, f.chon || '', f.tatCa, f.mau || '#4338ca', f.hienDu, (f.them || '') + dsccNhieu(f)) });
  });
  /* hoThem: hàng chip màn tự vẽ với bộ nghe riêng, đứng chung hàng chip gọn: [{ ten, html, ... }] như locGon. */
  ho = ho.concat(c.hoThem || []);
  if (c.ky) {
    var k = c.ky.chon || '';
    ho.push({ ten: 'Mọi ngày', ngay: 1, html: kmHangChip(DS_KY.map(function (n) {
      return posChipNut('data-dscc="ky|' + n[0] + '"', h(n[1]), k === n[0], false, '#b45309');
    }).join('')) });
    if (k === 'tuy_chon') {
      hang.push('<div style="display:flex;gap:8px;align-items:center">' +
        '<input class="tin" id="' + ma + 'DsTu" type="date" value="' + h(c.ky.tu || '') + '" style="flex:1;min-width:0">' +
        '<span style="color:#98a2b3">đến</span>' +
        '<input class="tin" id="' + ma + 'DsDen" type="date" value="' + h(c.ky.den || '') + '" style="flex:1;min-width:0"></div>');
    }
  }
  hang.unshift(locGon(ho, { nut: c.nut || '', bo: c.bo, boHien: c.boHien, ma: ma === 'ds' ? '' : 'cc-' + ma }));
  var coTim = !!c.tim, coXuat = !!c.xuat;
  if (coTim || coXuat) {
    hang.push('<div style="display:flex;gap:8px;align-items:center">' +
      (coTim ? '<input class="tin" id="' + ma + 'DsTim" type="search" enterkeyhint="search" placeholder="' +
        h(c.tim.goiY || 'Tìm') + '" value="' + h(c.tim.gt || '') + '" style="flex:1;min-width:0;height:44px">' : '<span style="flex:1"></span>') +
      /* v610: danh sách có mã thì có nút quét (AGENTS 2b.5). Khai tim.quet. */
      (coTim && c.tim.quet ? '<button class="btn gh" data-dsquet="1" aria-label="Quét mã" title="Quét mã" style="flex:0 0 48px;width:48px;margin:0;min-height:44px;padding:0">📷</button>' : '') +
      (coXuat ? '<button class="btn gh" data-dsxuat="1" style="flex:0 0 auto;width:auto;margin:0;min-height:44px;padding:0 14px;white-space:nowrap">📊 Xuất Excel' +
        (c.xuat.so != null ? ' ' + money(c.xuat.so) : '') + '</button>' : '') +
      '</div>');
  }
  hang = hang.filter(Boolean);
  if (!hang.length) return '';
  return '<div class="card" data-dscongcu="' + h(ma) + '" style="padding:10px 12px;display:flex;flex-direction:column;gap:9px">' +
    hang.join('') + '</div>';
}

/* v631 (Codex #531 vòng 3, AGENTS 2b.3): màn danh sách theo NGÀY GIAO hay
   ngày nhận (Đơn đặt trước, Đơn sỉ web) cần hàng khoảng ngày nhìn về phía
   tới, không phải DS_KY (khoảng đã qua của ngày lập). Chip mở rộng "Mọi
   ngày" là chip tatCa của hàng, luôn có. Ba hàm THUẦN để ca kiểm gọi thẳng. */
function dsKhoangToi() {
  return [{ k: 'hom_nay', ten: 'Hôm nay' }, { k: 'ngay_mai', ten: 'Ngày mai' },
    { k: '7_ngay', ten: '7 ngày tới' }, { k: 'da_qua', ten: 'Đã qua' }];
}
function dsTrongKhoangToi(ngay, k, homNay) {
  if (!k) return true;
  var d = String(ngay || '').slice(0, 10).split('-'), n = String(homNay || '').slice(0, 10).split('-');
  var lech = Math.round((Date.UTC(+d[0], (+d[1] || 1) - 1, +d[2] || 1) - Date.UTC(+n[0], (+n[1] || 1) - 1, +n[2] || 1)) / 86400000);
  if (k === 'hom_nay') return lech === 0;
  if (k === 'ngay_mai') return lech === 1;
  if (k === '7_ngay') return lech >= 0 && lech <= 6;
  if (k === 'da_qua') return lech < 0;
  return true;
}
/* Đếm dòng rơi vào từng chip khoảng ngày tới, cho ô dem của dsccHang. */
function dsDemKhoangToi(rows, homNay) {
  var dem = { tat_ca: (rows || []).length };
  dsKhoangToi().forEach(function (x) {
    dem[x.k] = (rows || []).filter(function (r) { return dsTrongKhoangToi(r.ngay, x.k, homNay); }).length;
  });
  return dem;
}
/* Nhãn chip gọn (AGENTS 2b.18): bỏ tiền tố tên tiệm, quá 16 ký tự thì cắt. */
function dsNhanGon(s) {
  s = String(s || '').replace(/^The Vagabond\s+/i, '').trim();
  return s.length > 16 ? s.slice(0, 15) + '…' : s;
}
/* Đếm dòng theo một hàm lấy khoá, cho ô dem của dsccHang (có tat_ca). */
function dsDemTheo(rows, lay) {
  var dem = { tat_ca: (rows || []).length };
  (rows || []).forEach(function (r) { var k = lay(r); if (k) dem[k] = (dem[k] || 0) + 1; });
  return dem;
}

async function dsXuatExcel(man, loc) {
  busy(true);
  try {
    var f = await api('vagabond.khung.cong_cu_ds.xuat_excel', { man: man, loc: JSON.stringify(loc || {}) });
    busy(false);
    if (!f || !f.b64) return baoTin('Máy chủ chưa trả tệp Excel. Thử lại sau ít phút.');
    bcTaiVe(f.ten_file, f.b64);
  } catch (e) {
    busy(false);
    baoTin(errMsg(e) || 'Chưa xuất được Excel.');
  }
}

function dsCongCuNoi(khung, c, doi) {
  if (!khung || !c) return;
  var ma = c.ma || 'ds';
  /* Áp bộ lọc đã lưu cần đặt một giá trị không có chip trên màn thì gọi thẳng hàm này. */
  Array.prototype.forEach.call(khung.querySelectorAll('[data-dscongcu]'), function (the) {
    var k = the.getAttribute('data-dscongcu') === ma && the.querySelector('[data-lcg]');
    if (k) { k._doi = doi; k._doiDscc = 1; }
  });
  khung.addEventListener('click', function (e) {
    var n = e.target.closest('[data-locnhieu]');
    if (n) {
      var kn = n.getAttribute('data-locnhieu').split('|')[0], fn = kn === 'chang' ? c.chang : (c.ho || []).filter(function (f) { return f.k === kn; })[0];
      if (fn) locNhieuMo({ ten: fn.ten || dsTenHo(fn.tatCa || 'Mọi chặng'), ds: fn.ds, dem: fn.dem, v: fn.chon, xong: function (v) { doi(kn, v); } });
      return;
    }
    var t = e.target.closest('[data-dscc]');
    if (t) {
      var v = t.getAttribute('data-dscc'), i = v.indexOf('|');
      doi(v.slice(0, i), v.slice(i + 1));
      return;
    }
    if (e.target.closest('[data-dsquet]') && c.tim && c.tim.quet) {
      scanBarcode().then(function (ma) { if (ma) doi('tim', String(ma).trim()); });
      return;
    }
    if (e.target.closest('[data-dsxuat]') && c.xuat) {
      dsXuatExcel(c.xuat.man, typeof c.xuat.loc === 'function' ? c.xuat.loc() : (c.xuat.loc || {}));
    }
  });
  var o = document.getElementById(ma + 'DsTim');
  if (o) {
    /* Tìm khi bấm Enter hoặc rời ô, không tìm theo từng phím: mỗi lần tìm
       là một lượt hỏi máy chủ (QT-19), gõ mười chữ là mười lượt. */
    var cu = (c.tim && c.tim.gt) || '';
    var tim = function () { var v = o.value.trim(); if (v === cu) return; cu = v; doi('tim', v); };
    o.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); tim(); } });
    o.addEventListener('change', tim);
  }
  var tu = document.getElementById(ma + 'DsTu'), den = document.getElementById(ma + 'DsDen');
  if (tu) tu.addEventListener('change', function () { doi('tu', tu.value); });
  if (den) den.addEventListener('change', function () { doi('den', den.value); });
}
