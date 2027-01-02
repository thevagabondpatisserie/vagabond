/* ---------------- Huong dan che bien (anh Viet giao 25/08/2026)

   *"Em lam thanh 1 nut nho mang ten 'huong dan che bien' o ke ben moi BOM
   cua cac mon... cho cac ban bep truong nhap tren dien thoai de san xuat
   cho dung."*

   Doctype va ban in A4 da dung o v301. Phan con thieu la MAN HINH, va do
   la tep nay.

   BA QUYET DINH VE CACH DUNG MAN
   ------------------------------
   1. Vao tu THE CONG THUC chu khong phai tu mot muc rieng tren trang chu.
      Bep truong khong nghi "toi di soan huong dan", ho nghi "mon nay lam
      the nao". Nen nut nam ngay canh mon, dung cho anh Viet ve o vuong do.
      Man co dia chi rieng (`huong-dan-che-bien`) de luu dau trang duoc,
      nhung duong vao chinh van la the cong thuc.

   2. SOAN TRUC TIEP, khong sheet long nhau. Bep truong go tren dien thoai
      mot tay, moi lan mo them mot lop la mot lan mat cho dang go. Nen moi
      thu nam tren MOT trang cuon, dong con thi la the co nut xoa.

   3. VE LAI CANG IT CANG TOT. O go ghi thang vao `hdE`, khong ve lai sau
      moi phim. Chi ve lai khi them hay bot dong, tuc luc cau truc doi.
      Ve lai giua chung la mat con tro va mat ca dong dang go do.

   Tien to hd = huong dan. Da kiem va cham ten truoc khi dat (QT-28). */

var hdE = null;      /* ban dang soan */
var hdMa = '';       /* ma mon dang soan */
var hdTen = '';      /* ten mon, chi de hien tieu de */

var HD_TT = ['Nháp', 'Đang dùng', 'Ngừng dùng'];
var HD_MAU_TT = { 'Nháp': 'w', 'Đang dùng': 'g', 'Ngừng dùng': 'n' };
var HD_TOI_HAN = [['', 'Bước thường'], ['OPRP', 'OPRP'], ['CCP', 'CCP']];
/* v928: danh mục lựa chọn an toàn (máy chủ gửi, an_toan_mon.danh_muc) và dị ứng suy từ công thức. */
var hdDm = null;
var hdDu = null;
/* v1403: tên nhóm bánh mà hệ thống đang đề xuất số theo, rỗng khi người đã tự chọn. */
var hdNhomChuan = '';
var hdMo = {};       /* nhóm chip đang xổ ra (v928: gộp mỗi nhóm một dòng, anh Việt 21/12) */
var hdKhacMo = {};   /* ô Khác đang mở của nhóm chọn nhiều, chặng giờ */

function hdSuaDuoc() {
  return hasRole('Manufacturing Manager') || hasRole('System Manager') ||
    hasRole('Giám đốc') || hasRole('AP Giám đốc') || hasRole('Bếp phó');
}

/* Chuoi rong an toan cho thuoc tinh value cua the input. */
function hdV(x) { return h(x == null ? '' : x); }

/* Mot o nhap co nhan, ghi thang vao doi tuong khi go. */
function hdO(nhan, khoa, gt, kieu, goiY, khongNgan) {
  return '<label class="hd-o"><span>' + h(nhan) + '</span>' +
    '<input class="tin hd-in" data-k="' + h(khoa) + '"' + (khongNgan ? ' data-khong-ngan="' + khongNgan + '"' : '') + ' type="' + (kieu || 'text') +
    '" value="' + hdV(gt) + '" placeholder="' + h(goiY || '') + '"></label>';
}

function hdODai(nhan, khoa, gt, goiY, dong) {
  return '<label class="hd-o"><span>' + h(nhan) + '</span>' +
    '<textarea class="nt hd-in" data-k="' + h(khoa) + '" rows="' + (dong || 3) +
    '" placeholder="' + h(goiY || '') + '">' + hdV(gt) + '</textarea></label>';
}

/* ------------------------------------------------------ danh sach */

async function scrHuongDan() {
  frame('Hướng dẫn chế biến', '<div class="emp"><div class="e1">⏳</div></div>');
  var r;
  try { r = await api('vagabond.huong_dan_che_bien.danh_sach', { gioi_han: 200 }); }
  catch (e) {
    frame('Hướng dẫn chế biến',
      '<div class="emp"><div class="e1">🔒</div><div>' + h(errMsg(e)) + '</div></div>');
    return;
  }
  var ds = (r && r.danh_sach) || [];
  var chuaCo = (r && r.so_mon_chua_co) || 0;

  var body = '';
  if (chuaCo) {
    body += '<div class="card" style="padding:12px 14px;font-size:13.5px;line-height:1.5">' +
      '📋 Còn <b>' + chuaCo + '</b> món có công thức mà chưa có hướng dẫn. ' +
      'Mở Danh mục công thức, bấm nút 📖 trên thẻ của món để soạn.</div>';
  }
  body += ds.length
    ? '<div class="sec">Đã soạn</div><div class="lst">' + ds.map(function (x) {
      return '<div class="li" data-m="' + h(x.ma_mon) + '"><div class="lt">' +
        '<div class="l1">' + h(x.ten_mon || x.ma_mon) + '</div>' +
        '<div class="l2">' + h(x.ma_mon) + ' · ' + (x.so_buoc || 0) + ' bước' +
        (x.cong_thuc_da_doi ? ' · ⚠️ công thức đã đổi' : '') + '</div></div>' +
        '<div style="text-align:right"><div class="st ' + (HD_MAU_TT[x.trang_thai] || 'n') + '">' +
        h(x.trang_thai || '') + '</div></div></div>';
    }).join('') + '</div>'
    : '<div class="emp"><div class="e1">📖</div><div class="e2">Chưa có hướng dẫn nào</div></div>';

  var b = frame('Hướng dẫn chế biến', body);
  b.onclick = function (e) {
    var t = e.target.closest('[data-m]');
    if (t) { var m = t.dataset.m; return go(function () { return scrHuongDanSoan(m, ''); }); }
  };
}

/* ------------------------------------------------------ trinh soan */

async function scrHuongDanSoan(maMon, tenMon) {
  hdMa = maMon;
  hdTen = tenMon || maMon;
  frame('Hướng dẫn chế biến', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.huong_dan_che_bien.chi_tiet', { ma_mon: maMon }); }
  catch (e) {
    frame('Hướng dẫn chế biến',
      '<div class="emp"><div class="e1">🔒</div><div>' + h(errMsg(e)) + '</div></div>');
    return;
  }
  hdDm = (d && d.dm) || null;
  hdDu = (d && d.an_toan && d.an_toan.di_ung) || null;
  hdNhomChuan = (d && d.an_toan && d.an_toan.nhom_chuan) || '';
  if (d && d.chua_co) {
    hdE = {
      name: '', ma_mon: maMon, trang_thai: 'Nháp',
      me_chuan: '', dvt_me: '', nang_suat: '', hao_hut_cho_phep: '',
      tg_chuan_bi: '', tg_lam: '', tg_nghi: '', dung_cu: '',
      dinh_luong: [], buoc: [], tieu_chi: [],
      di_ung: '', han_su_dung: '', bao_quan: '', ghi_chu: '',
      anh_dat_chinh: '', bom_soan_theo: '', moi: 1
    };
  } else {
    hdE = d;
    hdE.moi = 0;
    hdTen = d.ten_mon || hdTen;
    ['dinh_luong', 'buoc', 'tieu_chi'].forEach(function (k) {
      if (!hdE[k]) hdE[k] = [];
    });
  }
  /* Phần an toàn đọc từ hồ sơ Món (nguồn chung), không từ ba ô chữ cũ của hướng dẫn. */
  hdE.an_toan = hdAtMoi((d && d.an_toan && d.an_toan.tt) || {});
  delete hdE.dm;
  hdVe();
}

function hdVe() {
  var d = hdE;
  var sua = hdSuaDuoc();
  var html = '';

  /* --- dau bai --- */
  html += '<div class="card"><div class="kpg">' +
    '<div style="font-size:18px;font-weight:700;line-height:1.3">' + h(hdTen) + '</div>' +
    '<div style="font-size:12.5px;color:#8a8f9c;margin-top:5px">' + h(d.ma_mon) +
    (d.name ? ' · bản ' + (d.phien_ban || 1) : ' · chưa soạn') + '</div></div>';
  if (d.cong_thuc_da_doi) {
    html += '<div style="margin:0 14px 12px;padding:10px 12px;border-radius:9px;' +
      'background:#fff4e5;color:#7a4a00;font-size:13px;line-height:1.5">' +
      '⚠️ Công thức của món này đã đổi sau khi soạn hướng dẫn. Soát lại định lượng ' +
      'rồi lưu để gỡ cảnh báo.</div>';
  }
  html += hdChoSoat(d.cho_soat);
  html += '<div class="chips" style="padding:0 12px 12px">' + HD_TT.map(function (t) {
    return '<div class="chip' + (d.trang_thai === t ? ' on' : '') + '" data-tt="' + h(t) + '">' + h(t) + '</div>';
  }).join('') + '</div>' +
    (sua ? '<div style="padding:0 12px 12px"><button class="btn gh" id="hdChep">📋 Chép từ món khác</button>' +
      '<div class="hd-giai" style="margin-top:6px">Chép bước, hạn dùng, QC từ món gần giống. Không chép dị ứng.</div></div>' : '') +
    '</div>';

  /* --- me va thoi gian --- */
  html += '<div class="sec">Mẻ chuẩn và thời gian</div><div class="card hd-form">' +
    '<div class="row2">' + hdO('Mẻ chuẩn', 'me_chuan', d.me_chuan, 'number') +
    hdO('Đơn vị mẻ', 'dvt_me', d.dvt_me, 'text', 'Gram') + '</div>' +
    hdO('Ra bao nhiêu thành phẩm', 'nang_suat', d.nang_suat, 'text', 'vd: 2 khuôn 18cm') +
    '<div class="row2">' + hdO('Chuẩn bị (phút)', 'tg_chuan_bi', d.tg_chuan_bi, 'number') +
    hdO('Làm (phút)', 'tg_lam', d.tg_lam, 'number') + '</div>' +
    '<div class="row2">' + hdO('Nghỉ, ủ, đông (phút)', 'tg_nghi', d.tg_nghi, 'number') +
    hdO('Hao hụt cho phép (%)', 'hao_hut_cho_phep', d.hao_hut_cho_phep, 'number') + '</div>' +
    hdODai('Dụng cụ và thiết bị cần', 'dung_cu', d.dung_cu, 'vd: máy đánh trứng, khuôn 18cm, lò 170 độ', 2) +
    '</div>';

  /* --- dinh luong --- */
  html += '<div class="sec">Định lượng</div>';
  html += '<div class="card" style="padding:10px 12px">' +
    '<button class="btn gh" id="hdNapBom" style="font-size:13.5px">⬇️ Nạp từ công thức đang dùng</button>' +
    '<div style="font-size:12px;color:#98a2b3;margin-top:7px;line-height:1.5">' +
    'Ghi Mẻ chuẩn trước, máy nhân số lượng theo mẻ đó. Nạp lại thay toàn bộ danh sách bên dưới.</div></div>';
  html += hdLechCt(d.lech_ct);
  html += '<div class="lst hd-bang">' + (d.dinh_luong || []).map(function (x, i) {
    return '<div class="card hd-dong hd-form" data-b="dinh_luong" data-i="' + i + '">' +
      '<div class="hd-so">Nguyên liệu ' + (i + 1) +
      '<button class="hd-xoa" aria-label="Xoá dòng" data-xoa>✕</button></div>' +
      '<div class="row2">' + hdO('Tên nguyên liệu', 'ten', x.ten) +
      hdO('Mã hàng', 'ma_hang', x.ma_hang, 'text', 'không bắt buộc') + '</div>' +
      '<div class="row2">' + hdO('Số lượng', 'so_luong', x.so_luong, 'number') +
      hdO('Đơn vị', 'dvt', x.dvt) + '</div>' +
      '<div class="row2">' + hdO('Tách từ', 'tach_tu', x.tach_tu, 'text', 'vd: từ 3 quả trứng') +
      hdO('Ghi chú', 'ghi_chu', x.ghi_chu, 'text', 'vd: nguyên quả') + '</div></div>';
  }).join('') + '</div>' +
    '<button class="btn gh" data-them="dinh_luong" style="margin:0 0 4px">➕ Thêm nguyên liệu</button>';

  /* --- cac buoc --- */
  html += '<div class="sec">Các bước làm</div>';
  html += '<div class="lst hd-bang">' + (d.buoc || []).map(function (x, i) {
    return '<div class="card hd-dong hd-form" data-b="buoc" data-i="' + i + '">' +
      '<div class="hd-so">Bước ' + (i + 1) +
      '<button class="hd-xoa" aria-label="Xoá dòng" data-xoa>✕</button></div>' +
      hdO('Công đoạn', 'cong_doan', x.cong_doan, 'text', 'vd: Đánh bông lòng trắng') +
      hdODai('Cách làm', 'mo_ta', x.mo_ta, 'Viết như đang cầm tay chỉ việc', 3) +
      '<div class="row2">' + hdO('Thời gian (phút)', 'thoi_gian_phut', x.thoi_gian_phut, 'number') +
      hdO('Nhiệt độ', 'nhiet_do', x.nhiet_do, 'text', 'vd: 170 độ C') + '</div>' +
      hdO('Thông số', 'thong_so', x.thong_so, 'text', 'vd: tốc độ 6, chóp mềm') +
      '<div class="hd-o"><span>Điểm tới hạn</span><div class="chips">' +
      HD_TOI_HAN.map(function (c) {
        return '<div class="chip' + ((x.diem_toi_han || '') === c[0] ? ' on' : '') +
          '" data-th="' + h(c[0]) + '" data-thi="' + i + '">' + h(c[1]) + '</div>';
      }).join('') + '</div></div>' +
      ((x.diem_toi_han || '') ? hdO('Biểu mẫu phải ghi', 'bieu_mau', x.bieu_mau, 'text', 'vd: Sổ theo dõi nhiệt lò') : '') +
      '</div>';
  }).join('') + '</div>' +
    '<button class="btn gh" data-them="buoc" style="margin:0 0 4px">➕ Thêm bước</button>';

  /* --- tieu chi QC --- */
  html += '<div class="sec">Tiêu chí QC</div>';
  html += '<div class="card" style="padding:10px 12px">' +
    (d.anh_dat_chinh
      ? '<img src="' + h(d.anh_dat_chinh) + '" style="width:100%;border-radius:9px;display:block">'
      : '<div style="text-align:center;color:#98a2b3;font-size:13px;padding:14px 0">Chưa có ảnh món đạt</div>') +
    '<button class="btn gh" id="hdAnh" style="margin-top:9px;font-size:13.5px">📷 ' +
    (d.anh_dat_chinh ? 'Chụp lại ảnh món đạt' : 'Chụp ảnh món đạt') + '</button></div>';
  html += '<div class="lst hd-bang">' + (d.tieu_chi || []).map(function (x, i) {
    return hdTieuChi(x, i);
  }).join('') + '</div>' +
    '<button class="btn gh" data-them="tieu_chi" style="margin:0 0 4px">➕ Thêm tiêu chí</button>';

  /* --- an toan (v928): bấm chọn, lưu trên hồ sơ Món --- */
  html += hdVeAnToan(d);
  html += '<div class="sec">Ghi chú</div><div class="card hd-form">' +
    hdODai('Ghi chú', 'ghi_chu', d.ghi_chu, 'Chỉ ghi chuyện chưa có lựa chọn ở trên', 2) + '</div>';

  var nut = '';
  if (sua) {
    nut = '<div class="row2"><button class="btn gh" id="hdIn">🖨️ In A4</button>' +
      '<button class="btn" id="hdLuu">💾 Lưu</button></div>';
  } else if (d.name) {
    nut = '<button class="btn gh" id="hdIn">🖨️ In A4</button>';
  }

  var b = frame('Hướng dẫn chế biến', html, nut ? { footer: nut } : {});
  hdGan(b);
}

/* ------------------------------------------------------ gan su kien */

function hdGan(b) {
  /* O go: ghi thang vao hdE, KHONG ve lai. Ve lai la mat con tro. */
  var os = b.querySelectorAll('.hd-in');
  for (var i = 0; i < os.length; i++) {
    (function (o) {
      o.oninput = function () {
        var khoa = o.dataset.k;
        var dong = o.closest('[data-b]');
        if (dong) {
          var bang = dong.dataset.b, vt = parseInt(dong.dataset.i, 10);
          if (hdE[bang] && hdE[bang][vt]) {
            hdE[bang][vt][khoa] = o.value;
            if (khoa === 'xu_ly_khac') hdGhepXl(hdE[bang][vt]);
          }
        } else {
          hdE[khoa] = o.value;
        }
      };
    })(os[i]);
  }

  /* Ô Khác của phần an toàn: ghi thẳng vào hdE.an_toan, không vẽ lại (giữ con trỏ). */
  var ks = b.querySelectorAll('.hd-khac-at');
  for (var j = 0; j < ks.length; j++) {
    (function (o) {
      o.oninput = function () {
        var at = hdE.an_toan;
        /* Dòng tóm tắt của nhóm đổi theo chữ đang gõ (không vẽ lại cả màn). */
        var tom = o.closest('.hd-gon') && o.closest('.hd-gon').querySelector('.hd-gon-tom');
        var so = parseInt(o.value, 10);
        if (o.dataset.khac) at.khac[o.dataset.khac] = o.value;
        else if (o.dataset.khacgio) at.chang[o.dataset.khacgio] = so > 0 ? so : null;
        else if (o.dataset.khacphut) at.ra_dong_phut = so > 0 ? so : null;
        if (tom) tom.classList.remove('hd-chua', 'hd-trong');
        if (tom && o.dataset.khac && (o.dataset.khac === 'moc' || o.dataset.khac === 'bao_quan')) tom.textContent = o.value.trim() || 'Khác';
        else if (tom && o.dataset.khacgio) tom.textContent = so > 0 ? so + ' giờ' + (hdGioChu(so) ? ' (' + hdGioChu(so) + ')' : '') : 'Chưa chọn';
        else if (tom && o.dataset.khacphut) tom.textContent = so > 0 ? hdPhutChu(so) : 'Không có';
      };
    })(ks[j]);
  }

  b.onclick = function (e) {
    var tt = e.target.closest('[data-tt]');
    if (tt) { hdE.trang_thai = tt.dataset.tt; return hdVe(); }

    var th = e.target.closest('[data-th]');
    if (th) {
      var vt = parseInt(th.dataset.thi, 10);
      if (hdE.buoc && hdE.buoc[vt]) hdE.buoc[vt].diem_toi_han = th.dataset.th;
      return hdVe();
    }

    if (hdBamAnToan(e)) return;

    var xoa = e.target.closest('[data-xoa]');
    if (xoa) {
      var d2 = xoa.closest('[data-b]');
      if (d2) hdE[d2.dataset.b].splice(parseInt(d2.dataset.i, 10), 1);
      return hdVe();
    }

    var them2 = e.target.closest('[data-them]');
    if (them2) {
      var bang = them2.dataset.them;
      if (!hdE[bang]) hdE[bang] = [];
      hdE[bang].push({});
      return hdVe();
    }
  };

  var cp = document.getElementById('hdChep');
  if (cp) cp.onclick = hdMoChep;
  var np = document.getElementById('hdNapBom');
  if (np) np.onclick = hdNapTuBom;
  var lu = document.getElementById('hdLuu');
  if (lu) lu.onclick = hdLuu;
  var inn = document.getElementById('hdIn');
  if (inn) inn.onclick = hdIn;
  var an = document.getElementById('hdAnh');
  if (an) an.onclick = hdChupAnhDat;
}

/* ------------------------------------------------------ hanh dong */

async function hdNapTuBom() {
  busy(1);
  var ct;
  /* Máy chủ nhân theo Mẻ chuẩn (me_lon.py): công thức kế toán và mẻ lớn của bếp khác cỡ, cùng tỷ lệ. */
  try { ct = await api('vagabond.huong_dan_che_bien.nap_cong_thuc', { ma_mon: hdE.ma_mon, me_chuan: hdE.me_chuan, dvt_me: hdE.dvt_me }); }
  catch (e) { busy(0); return toast(errMsg(e), 8000); }
  busy(0);
  if (!await confirmSheet('Nạp từ công thức ' + ct.bom + '?',
    'Sẽ thay toàn bộ phần Định lượng bằng ' + ct.dong.length + ' dòng, tính cho mẻ ' + num(ct.me_chuan) + ' ' + (ct.dvt_me || '') +
    ' (công thức ghi cho ' + num(ct.me_ct) + ' ' + (ct.dvt_ct || '') + '). ' +
    'Phần các bước và tiêu chí QC không bị đụng tới.', 'Nạp')) return;
  hdE.dinh_luong = ct.dong;
  hdE.bom_soan_theo = ct.bom;
  hdE.me_chuan = ct.me_chuan; hdE.dvt_me = ct.dvt_me || '';
  hdE.lech_ct = [];
  hdVe();
  toast('Đã nạp ' + hdE.dinh_luong.length + ' dòng định lượng.', 4000);
}

/* Dòng lệch tỷ lệ công thức (máy chủ tính trên bản đã lưu). Chỉ nhắc, không chặn: có khi bếp đúng, công thức sai. */
function hdLechCt(ds) {
  if (!ds || !ds.length) return '';
  return '<details class="card" style="padding:0 12px;background:#fff4e5;color:#7a4a00;font-size:13px;line-height:1.5">' +
    '<summary style="min-height:44px;line-height:44px;cursor:pointer;font-weight:700">⚠️ ' + ds.length + ' dòng lệch tỷ lệ công thức</summary><div style="padding-bottom:10px">' +
    ds.map(function (x) {
      return '<div>' + h(x.ten) + ': đang ghi ' + num(x.co) + ', theo công thức ' + num(x.dung) + ' ' + h(x.dvt) + ' (' + (x.phan_tram > 0 ? '+' : '') + x.phan_tram + '%)</div>';
    }).join('') + '</div></details>';
}

/* Hạn dùng, bảo quản nhập từ tờ giấy: tem vẫn in số cũ cho tới khi bếp trưởng soát và đồng ý lúc Lưu. */
function hdChoSoat(c) {
  if (!c) return '';
  return '<div style="margin:0 14px 12px;padding:10px 12px;border-radius:9px;background:#fff4e5;color:#7a4a00;font-size:13px;line-height:1.5">' +
    '⚠️ Số từ tờ giấy, chưa lên tem. Tem đang in: ' + h(hdTemCu(c)) + '.</div>';
}
function hdTemCu(c) { return (c.gio ? c.gio + ' giờ' : 'chưa có hạn') + (c.bao_quan ? ', ' + c.bao_quan.toLowerCase().replace(/°c/g, '°C') : ''); }

async function hdLuu() {
  var soat = hdE.cho_soat;
  if (soat) {
    var at = hdE.an_toan, gio = at.chang.chinh;
    var bq = at.bao_quan === (hdDm && hdDm.khac) ? at.khac.bao_quan : hdTenDs((hdDm || {}).bao_quan || [], at.bao_quan);
    if (!await confirmSheet('Đưa hạn dùng, bảo quản lên tem?',
      'Tem sẽ in ' + (gio ? gio + ' giờ' : 'chưa có hạn') + (bq ? ', ' + bq : '') + '. Trước đó: ' + hdTemCu(soat) + '. Chỉ bấm khi đã đối chiếu với tờ giấy.',
      'Đã soát, lưu')) return;
    hdE.da_soat_giay = 1;
  }
  busy(1);
  var r;
  try {
    r = await api('vagabond.huong_dan_che_bien.luu', { du_lieu: JSON.stringify(hdE) });
  } catch (e) { busy(0); return toast(errMsg(e), 8000); }
  busy(0);
  hdE.name = r.name;
  hdE.phien_ban = r.phien_ban;
  hdE.moi = 0;
  hdE.cong_thuc_da_doi = 0;
  hdE.lech_ct = r.lech_ct || [];
  delete hdE.cho_soat; delete hdE.da_soat_giay;
  toast('Đã lưu bản ' + r.phien_ban + '.', 4000);
  hdVe();
}

function hdIn() {
  if (!hdE.name) return toast('Lưu lại một lần rồi mới in được.', 5000);
  var u = '/printview?doctype=' + encodeURIComponent('Vagabond Huong Dan Che Bien') +
    '&name=' + encodeURIComponent(hdE.name) +
    '&format=' + encodeURIComponent('Vagabond - Hướng dẫn chế biến') +
    '&no_letterhead=0&trigger_print=1';
  window.open(u, '_blank');
}

function hdChupAnhDat() {
  if (!hdE.name) return toast('Lưu lại một lần rồi mới đính ảnh được.', 5000);
  vdChupAnh(function (blob) {
    vdUpload(blob, 'Vagabond Huong Dan Che Bien', hdE.name, 'anh_dat_chinh')
      .then(function (url) {
        busy(0);
        hdE.anh_dat_chinh = url;
        hdVe();
        toast('Đã lưu ảnh món đạt.', 4000);
      })
      .catch(function (e) { busy(0); toast(errMsg(e), 6000); });
  });
}

/* ================================================== v928: an toàn thực phẩm bấm chọn

   Anh Việt 21/12/2026: dị ứng, bảo quản, hạn dùng không cho viết tay; hạn dùng
   tính bằng GIỜ, tách theo chặng. Mọi lựa chọn lấy từ danh mục máy chủ gửi
   (an_toan_mon.danh_muc) và lưu lên hồ sơ Món qua an_toan_mon.ghi_mon, nơi tem,
   trang bánh trên web và Báo giá cùng đọc. Dị ứng "có trong món" không bấm: máy
   suy từ nhãn của từng nguyên liệu trong công thức; Bếp chỉ gắn nhãn cho nguyên
   liệu chưa có và chọn mức "có thể lẫn vết". */

function hdAtMoi(tt) {
  var c = tt.chang || {};
  var chang = {};
  ((hdDm && hdDm.chang) || []).forEach(function (x) { chang[x.ma] = c[x.ma] == null ? null : c[x.ma]; });
  return {
    moc: tt.moc || null, chang: chang, ra_dong_o: tt.ra_dong_o || null,
    ra_dong_phut: tt.ra_dong_phut == null ? null : tt.ra_dong_phut,
    cap_dong_lai: tt.cap_dong_lai == null ? null : !!tt.cap_dong_lai,
    bao_quan: tt.bao_quan || null, dung: (tt.dung || []).slice(), khach: (tt.khach || []).slice(),
    vet: (tt.vet || []).slice(), an_kieng: (tt.an_kieng || []).slice(),
    khac: Object.assign({}, tt.khac || {})
  };
}

function hdGioChu(g) {
  g = +g;
  if (g <= 0) return '';
  if (g % 24 === 0) {
    var n = g / 24;
    if (n % 30 === 0) return (n / 30) + ' tháng';
    if (n >= 7 && n % 7 === 0) return (n / 7) + ' tuần';
    return n + ' ngày';
  }
  return g > 24 ? Math.floor(g / 24) + ' ngày ' + (g % 24) + ' giờ' : '';
}

function hdPhutChu(p) { return p < 60 ? p + ' phút' : Math.floor(p / 60) + ' giờ' + (p % 60 ? ' ' + (p % 60) + ' phút' : ''); }

/* Một chip chọn. `on` tô đậm; `phu` là dòng nhỏ dưới chữ (vd "3 ngày"). */
function hdChonChip(chu, attr, on, phu, mau) {
  return '<div class="chip hd-chip' + (on ? ' on' : '') + (mau ? ' hd-' + mau : '') + '" role="button" tabindex="0" data-phim="1" ' + attr +
    ' aria-pressed="' + (on ? 'true' : 'false') + '">' + h(chu) +
    (phu ? '<span class="hd-phu">' + h(phu) + '</span>' : '') + '</div>';
}

function hdNhom(nhan, giai, chips) {
  return '<div class="hd-o"><span>' + h(nhan) + '</span>' +
    (giai ? '<div class="hd-giai">' + h(giai) + '</div>' : '') +
    '<div class="hd-luoi">' + chips + '</div></div>';
}

/* Một nhóm gộp thành một dòng: tên, lựa chọn hiện tại, mũi tên. Bấm mới xổ
   chip ra. `buoc`: nhóm bắt buộc (chưa chọn tô vàng). `them`: phần dưới chip
   (ô Khác). */
function hdGon(khoa, nhan, tom, giai, chips, buoc, them) {
  var mo = !!hdMo[khoa];
  var chua = !tom;
  return '<div class="hd-gon' + (mo ? ' mo' : '') + '">' +
    '<div class="hd-gon-dau" role="button" tabindex="0" data-phim="1" data-hdmo="' + h(khoa) + '" aria-expanded="' + (mo ? 'true' : 'false') + '">' +
    '<span class="hd-gon-ten">' + h(nhan) + '</span>' +
    '<span class="hd-gon-tom' + (chua ? (buoc ? ' hd-chua' : ' hd-trong') : '') + '">' + h(tom || (buoc ? 'Chưa chọn' : 'Không có')) + '</span>' +
    '<span class="hd-gon-mui">' + (mo ? '▴' : '▾') + '</span></div>' +
    (mo ? '<div class="hd-gon-than">' + (giai ? '<div class="hd-giai">' + h(giai) + '</div>' : '') +
      '<div class="hd-luoi">' + chips + '</div>' + (them || '') + '</div>' : '') +
    '</div>';
}

function hdChipKhac(attr, on) { return hdChonChip('Khác', attr, on, 'tự gõ'); }

function hdOKhac(attr, gt, goiY, so) {
  return '<input class="tin hd-khac hd-khac-at" ' + attr + (so ? ' type="text" data-oso="1" inputmode="numeric" min="1"' : ' maxlength="' + ((hdDm && hdDm.khac_toi_da) || 120) + '"') +
    ' value="' + h(gt == null ? '' : gt) + '" placeholder="' + h(goiY) + '">';
}

function hdTenDs(ds, ma) { var r = ''; (ds || []).forEach(function (x) { if (x.ma === ma) r = x.ten; }); return r; }

function hdTomNhieu(ds, chon, khac) {
  var t = (chon || []).map(function (m) { return hdTenDs(ds, m) || m; });
  if (khac) t.push(khac);
  return t.join(', ');
}

function hdChang(x) {
  var at = hdE.an_toan;
  var v = at.chang[x.ma];
  var trong = x.chip.some(function (c) { return c.gio === v; });
  var laKhac = (v > 0 && !trong) || !!hdKhacMo['g_' + x.ma];
  var chips = x.chip.map(function (c) {
    return hdChonChip(c.gio + ' giờ', 'data-atc="' + h(x.ma) + '" data-atv="' + c.gio + '"', v === c.gio, c.phu);
  }).join('');
  if (x.chu_am) chips += hdChonChip(x.chu_am, 'data-atc="' + h(x.ma) + '" data-atv="-1"', v === -1);
  if (x.ma !== 'chinh') chips += hdChonChip('Không áp dụng', 'data-atc="' + h(x.ma) + '" data-atv="0"', v === 0, '', 'xam');
  chips += hdChipKhac('data-atgk="' + h(x.ma) + '"', laKhac);
  var giai = {
    chinh: 'Số này in lên tem (giờ hết hạn tính từ lúc in).',
    trung_bay: 'Quầy biết khi nào phải rút khỏi tủ.',
    dong: '', sau_ra_dong: '', ngoai_tu: 'Câu dặn khách trên web và tin giao.',
    ngon_nhat: 'Vd croissant ngon nhất 6 giờ đầu dù hạn dài hơn.', mo_hop: 'Chỉ dùng cho bán thành phẩm.'
  }[x.ma] || '';
  var tom = v == null ? '' : v === 0 ? 'Không áp dụng' : v === -1 ? x.chu_am : v + ' giờ' + (hdGioChu(v) ? ' (' + hdGioChu(v) + ')' : '');
  return hdGon('c_' + x.ma, x.ten, tom, giai, chips, x.ma === 'chinh',
    laKhac ? hdOKhac('data-khacgio="' + h(x.ma) + '"', v > 0 ? v : '', 'Gõ số giờ, vd 30', 1) : '');
}

/* Nhóm chọn nhiều (cách đựng, cách dùng, lẫn vết, ăn kiêng) có ô Khác. */
function hdNhieu(nhom, nhan, giai, ds, goiY, mau) {
  var at = hdE.an_toan;
  var khacMo = !!(at.khac[nhom] || hdKhacMo[nhom]);
  var chips = ds.map(function (m) {
    return hdChonChip(m.ten, 'data-atds="' + nhom + '" data-atma="' + h(m.ma) + '"', at[nhom].indexOf(m.ma) >= 0, '', mau);
  }).join('') + hdChipKhac('data-atkn="' + nhom + '"', khacMo);
  return hdGon(nhom, nhan, hdTomNhieu(ds, at[nhom], at.khac[nhom]), giai, chips, false,
    khacMo ? hdOKhac('data-khac="' + nhom + '"', at.khac[nhom], goiY) : '');
}

function hdVeAnToan(d) {
  var dm = hdDm;
  if (!dm) return '<div class="sec">Dị ứng, hạn dùng, bảo quản</div><div class="card" style="padding:14px">Chưa tải được danh mục lựa chọn. Tải lại màn để thử lại.</div>';
  var at = hdE.an_toan;
  var html = '';

  /* --- Hạn dùng --- */
  html += '<div class="sec">Hạn dùng (tính bằng giờ)</div><div class="card hd-form">';
  if (hdNhomChuan) html += '<div class="hd-giai" id="hdDeXuat" style="margin:4px 0 9px;font-size:14px;color:#92400e">Hạn dùng, bảo quản, dị ứng do hệ thống đề xuất theo nhóm ' + h(hdNhomChuan) + '. Không ai sửa thì dùng số này. Cần khác thì chọn lại rồi bấm Lưu.</div>';
  var mocKhac = at.moc === dm.khac;
  html += hdGon('moc', 'Bắt đầu tính từ lúc', mocKhac ? (at.khac.moc || 'Khác') : hdTenDs(dm.moc, at.moc), '', dm.moc.map(function (m) {
    return hdChonChip(m.ten, 'data-atmoc="' + h(m.ma) + '"', at.moc === m.ma);
  }).join('') + hdChipKhac('data-atmoc="' + h(dm.khac) + '"', mocKhac), true,
    mocKhac ? hdOKhac('data-khac="moc"', at.khac.moc, 'Gõ mốc, vd Phết kem xong') : '');
  var coDong = (at.chang.dong || 0) > 0;
  dm.chang.forEach(function (x) {
    if ((x.ma === 'sau_ra_dong') && !coDong) return;
    html += hdChang(x);
    if (x.ma === 'dong' && coDong) {
      html += hdGon('ra_dong_o', 'Rã đông ở', hdTenDs(dm.ra_dong_o, at.ra_dong_o), '', dm.ra_dong_o.map(function (m) {
        return hdChonChip(m.ten, 'data-atro="' + h(m.ma) + '"', at.ra_dong_o === m.ma);
      }).join(''), false);
      var rp = at.ra_dong_phut, rpKhac = (rp > 0 && dm.ra_dong_phut.indexOf(rp) < 0) || !!hdKhacMo.rp;
      html += hdGon('ra_dong_phut', 'Rã đông mất', rp > 0 ? hdPhutChu(rp) : '', '', dm.ra_dong_phut.map(function (p) {
        return hdChonChip(hdPhutChu(p), 'data-atrp="' + p + '"', rp === p);
      }).join('') + hdChipKhac('data-atrpk="1"', rpKhac), false,
        rpKhac ? hdOKhac('data-khacphut="1"', rp > 0 ? rp : '', 'Gõ số phút, vd 90', 1) : '');
      html += hdGon('cap_dong_lai', 'Đã rã đông có được cấp đông lại không',
        at.cap_dong_lai == null ? '' : (at.cap_dong_lai ? 'Có' : 'Không'), '',
        hdChonChip('Không', 'data-atcd="0"', at.cap_dong_lai === false) + hdChonChip('Có', 'data-atcd="1"', at.cap_dong_lai === true), false);
    }
  });
  html += '</div>';

  /* --- Bảo quản --- */
  html += '<div class="sec">Bảo quản</div><div class="card hd-form">';
  var bqKhac = at.bao_quan === dm.khac;
  html += hdGon('bao_quan', 'Điều kiện bảo quản', bqKhac ? (at.khac.bao_quan || 'Khác') : hdTenDs(dm.bao_quan, at.bao_quan), 'Chọn một. In lên tem.',
    dm.bao_quan.map(function (m) {
      return hdChonChip(m.ten, 'data-atbq="' + h(m.ma) + '"', at.bao_quan === m.ma);
    }).join('') + hdChipKhac('data-atbq="' + h(dm.khac) + '"', bqKhac), true,
    bqKhac ? hdOKhac('data-khac="bao_quan"', at.khac.bao_quan, 'Gõ điều kiện, vd Tủ mát 10 - 12°C') : '');
  html += hdNhieu('dung', 'Cách đựng', 'Chọn nhiều.', dm.dung, 'Gõ cách đựng khác');
  html += hdNhieu('khach', 'Cách dùng cho khách', 'Hiện trên trang bánh và tin giao.', dm.khach, 'Gõ câu dặn khách');
  html += '</div>';

  /* --- Dị ứng --- */
  var du = hdDu || { co: [], nguon: {}, chua_gan: [], co_cong_thuc: 0 };
  var ten = {};
  dm.di_ung.forEach(function (x) { ten[x.ma] = x.ten; });
  html += '<div class="sec">Dị ứng</div><div class="card hd-form">';
  if ((du.chua_gan || []).length) {
    html += '<div class="hd-canh">⚠️ ' + du.chua_gan.length + ' nguyên liệu chưa gắn nhãn dị ứng: ' +
      h(du.chua_gan.slice(0, 3).map(function (x) { return x.ten; }).join(', ')) +
      (du.chua_gan.length > 3 ? ' và ' + (du.chua_gan.length - 3) + ' nữa' : '') + '.' +
      '<button class="btn" id="hdGanNhan" style="margin-top:9px">🏷️ Gắn nhãn dị ứng (' + du.chua_gan.length + ')</button></div>';
  } else if ((du.la || []).length) {
    /* Nhãn đã gắn vẫn sửa được (Codex #904): gắn nhầm "Không có" mà không mở lại
       được thì tem, web in sai mãi. */
    html += '<button class="btn gh" id="hdGanNhan" style="margin:0 0 10px">🏷️ Xem, sửa nhãn ' + du.la.length + ' nguyên liệu</button>';
  }
  html += hdNhom('Có trong món', 'Máy suy từ nhãn của từng nguyên liệu trong công thức. Sai thì sửa nhãn nguyên liệu.',
    (du.co || []).length ? du.co.map(function (m) {
      return hdChonChip(ten[m] || m, 'data-atnguon="' + h(m) + '"', true, (du.nguon[m] || []).slice(0, 2).join(', '), 'do');
    }).join('') : '<div class="hd-giai">' + ((du.chua_gan || []).length ? 'Chưa đủ nhãn để kết luận.' : 'Không có nhóm nào.') + '</div>');
  html += hdNhieu('vet', 'Có thể lẫn vết', 'Do dùng chung bếp, dụng cụ. Chọn nhiều.', dm.di_ung.filter(function (x) {
    return (du.co || []).indexOf(x.ma) < 0;
  }), 'Gõ nhóm khác, vd Hạt thông', 'vang');
  html += hdNhieu('an_kieng', 'Lưu ý ăn kiêng', 'Khách hay hỏi, không phải dị ứng.', dm.an_kieng, 'Gõ lưu ý khác');
  html += '</div>';

  /* Chữ đã gõ tay trước bản này: hiện mờ để Bếp đối chiếu khi chọn lại, không tự đổi. */
  var cu = [['Dị ứng', d.di_ung], ['Hạn sử dụng', d.han_su_dung], ['Bảo quản', d.bao_quan]].filter(function (x) {
    return String(x[1] || '').trim();
  });
  if (cu.length) {
    html += '<div class="hd-cu">Chữ đã gõ trước đây (chỉ để đối chiếu): ' + cu.map(function (x) {
      return '<b>' + h(x[0]) + ':</b> ' + h(x[1]);
    }).join(' · ') + '</div>';
  }
  return html;
}

function hdTieuChi(x, i) {
  var dm = hdDm || { tieu_chi: [], so_do: [], xu_ly: [] };
  var loai = x.loai_do || '';
  var sd = dm.so_do.filter(function (m) { return m.ma === loai; })[0];
  var xl = String(x.xu_ly || '').split(',').map(function (s) { return s.trim(); }).filter(Boolean);
  var xlChon = xl.filter(function (t) { return dm.xu_ly.indexOf(t) >= 0; });
  /* Chữ ngoài danh mục (gõ trước v928 hoặc ô Khác) là phần Khác. */
  var xlKhac = x.xu_ly_khac != null ? x.xu_ly_khac : xl.filter(function (t) { return dm.xu_ly.indexOf(t) < 0; }).join(', ');
  var tcKhac = (!!x.tieu_chi && dm.tieu_chi.indexOf(x.tieu_chi) < 0) || !!hdKhacMo['tc_' + i];
  var xlMo = !!xlKhac || !!hdKhacMo['xl_' + i];
  var tomSd = sd ? sd.ten + (x.do_tu != null && x.do_den != null && x.do_tu !== '' && x.do_den !== '' ? ' ' + x.do_tu + ' - ' + x.do_den + ' ' + sd.dvt : '') : 'Nhìn, nếm';
  return '<div class="card hd-dong hd-form" data-b="tieu_chi" data-i="' + i + '">' +
    '<div class="hd-so">Tiêu chí ' + (i + 1) +
    '<button class="hd-xoa" aria-label="Xoá dòng" data-xoa>✕</button></div>' +
    hdGon('tc_' + i, 'Tiêu chí', x.tieu_chi || '', '', dm.tieu_chi.map(function (t) {
      return hdChonChip(t, 'data-tc="' + h(t) + '" data-tci="' + i + '"', x.tieu_chi === t);
    }).join('') + hdChipKhac('data-tck="' + i + '"', tcKhac), true,
      tcKhac ? '<input class="tin hd-in hd-khac" data-k="tieu_chi" maxlength="120" value="' + h(dm.tieu_chi.indexOf(x.tieu_chi) < 0 ? (x.tieu_chi || '') : '') + '" placeholder="Gõ tiêu chí khác">' : '') +
    hdGon('sd_' + i, 'Đo bằng', tomSd, 'Có số đo thì Bếp so được, không chỉ nhìn bằng mắt.', hdChonChip('Nhìn, nếm', 'data-sd="" data-sdi="' + i + '"', !loai) +
      dm.so_do.map(function (m) {
        return hdChonChip(m.ten, 'data-sd="' + h(m.ma) + '" data-sdi="' + i + '"', loai === m.ma, m.cho);
      }).join(''), false) +
    (sd ? '<div class="row2">' + hdO('Đạt từ (' + sd.dvt + ')', 'do_tu', x.do_tu == null ? '' : x.do_tu, 'number', '', /°/.test(sd.dvt) ? 'nhiệt độ, có số âm' : '') +
      hdO('Đạt tới (' + sd.dvt + ')', 'do_den', x.do_den == null ? '' : x.do_den, 'number', '', /°/.test(sd.dvt) ? 'nhiệt độ, có số âm' : '') + '</div>' : '') +
    hdODai('Đạt khi trông thế nào', 'dat_khi', x.dat_khi, 'vd: vỏ vàng nâu đều', 2) +
    hdGon('xl_' + i, 'Không đạt thì làm gì', xlChon.concat(xlKhac ? [xlKhac] : []).join(', '), 'Chọn nhiều.', dm.xu_ly.map(function (t) {
      return hdChonChip(t, 'data-xl="' + h(t) + '" data-xli="' + i + '"', xlChon.indexOf(t) >= 0, '', 'xam');
    }).join('') + hdChipKhac('data-xlk="' + i + '"', xlMo), false,
      xlMo ? '<input class="tin hd-in hd-khac" data-k="xu_ly_khac" maxlength="120" value="' + h(xlKhac) + '" placeholder="Gõ cách xử lý khác">' : '') +
    '</div>';
}

function hdXlKhac(r) {
  return String(r.xu_ly || '').split(',').map(function (s) { return s.trim(); }).filter(function (s) {
    return s && (hdDm.xu_ly || []).indexOf(s) < 0;
  }).join(', ');
}

/* xu_ly là chữ ghép từ chip đã chọn và phần Khác; máy chủ kiểm chip ở xu_ly_chon. */
function hdGhepXl(r) {
  var chon = r.xu_ly_chon || String(r.xu_ly || '').split(',').map(function (s) { return s.trim(); }).filter(function (s) {
    return (hdDm.xu_ly || []).indexOf(s) >= 0;
  });
  r.xu_ly_chon = chon;
  r.xu_ly = chon.concat(r.xu_ly_khac ? [r.xu_ly_khac] : []).join(', ');
}

function hdFocusKhac(sel) {
  setTimeout(function () { var o = document.querySelector(sel); if (o) o.focus(); }, 30);
}

function hdDoiDs(ds, ma) {
  var i = ds.indexOf(ma);
  if (i >= 0) ds.splice(i, 1); else ds.push(ma);
}

/* Bấm vào một chip an toàn hay tiêu chí. Trả true khi đã xử lý (đã vẽ lại). */
function hdBamAnToan(e) {
  var at = hdE.an_toan;
  var t;
  if ((t = e.target.closest('[data-hdmo]'))) { hdMo[t.dataset.hdmo] = !hdMo[t.dataset.hdmo]; hdVe(); return true; }
  /* Chọn một: chọn xong tự gộp lại; chọn Khác thì để mở cho gõ. */
  if ((t = e.target.closest('[data-atmoc]'))) {
    at.moc = t.dataset.atmoc;
    if (at.moc !== hdDm.khac) hdMo.moc = false;
    hdVe(); if (at.moc === hdDm.khac) hdFocusKhac('[data-khac="moc"]'); return true;
  }
  if ((t = e.target.closest('[data-atgk]'))) {
    var mk = t.dataset.atgk, dang = !!hdKhacMo['g_' + mk];
    var cv = at.chang[mk], trongChip = (hdDm.chang.filter(function (x) { return x.ma === mk; })[0] || { chip: [] }).chip.some(function (c) { return c.gio === cv; });
    if (dang || (cv > 0 && !trongChip)) { hdKhacMo['g_' + mk] = false; if (cv > 0 && !trongChip) at.chang[mk] = null; }
    else { hdKhacMo['g_' + mk] = true; if (trongChip || cv === 0 || cv === -1) at.chang[mk] = null; }
    hdVe(); hdFocusKhac('[data-khacgio="' + mk + '"]'); return true;
  }
  if ((t = e.target.closest('[data-atc]'))) {
    var v = +t.dataset.atv;
    at.chang[t.dataset.atc] = at.chang[t.dataset.atc] === v ? null : v;
    hdKhacMo['g_' + t.dataset.atc] = false;
    if (at.chang[t.dataset.atc] != null) hdMo['c_' + t.dataset.atc] = false;
    if (t.dataset.atc === 'dong' && !(at.chang.dong > 0)) {
      at.chang.sau_ra_dong = null; at.ra_dong_o = null; at.ra_dong_phut = null; at.cap_dong_lai = null;
    }
    hdVe(); return true;
  }
  if ((t = e.target.closest('[data-atro]'))) { at.ra_dong_o = t.dataset.atro; hdMo.ra_dong_o = false; hdVe(); return true; }
  if ((t = e.target.closest('[data-atrpk]'))) {
    var rp = at.ra_dong_phut, rpNgoai = rp > 0 && hdDm.ra_dong_phut.indexOf(rp) < 0;
    if (hdKhacMo.rp || rpNgoai) { hdKhacMo.rp = false; if (rpNgoai) at.ra_dong_phut = null; } else { hdKhacMo.rp = true; at.ra_dong_phut = null; }
    hdVe(); hdFocusKhac('[data-khacphut]'); return true;
  }
  if ((t = e.target.closest('[data-atrp]'))) { at.ra_dong_phut = +t.dataset.atrp; hdKhacMo.rp = false; hdMo.ra_dong_phut = false; hdVe(); return true; }
  if ((t = e.target.closest('[data-atcd]'))) { at.cap_dong_lai = t.dataset.atcd === '1'; hdMo.cap_dong_lai = false; hdVe(); return true; }
  if ((t = e.target.closest('[data-atbq]'))) {
    at.bao_quan = t.dataset.atbq;
    if (at.bao_quan !== hdDm.khac) hdMo.bao_quan = false;
    hdVe(); if (at.bao_quan === hdDm.khac) hdFocusKhac('[data-khac="bao_quan"]'); return true;
  }
  if ((t = e.target.closest('[data-atkn]'))) {
    var nk = t.dataset.atkn;
    if (at.khac[nk] || hdKhacMo[nk]) { delete at.khac[nk]; hdKhacMo[nk] = false; } else hdKhacMo[nk] = true;
    hdVe(); hdFocusKhac('[data-khac="' + nk + '"]'); return true;
  }
  if ((t = e.target.closest('[data-atds]'))) { hdDoiDs(at[t.dataset.atds], t.dataset.atma); hdVe(); return true; }
  if ((t = e.target.closest('[data-atnguon]'))) {
    var m = t.dataset.atnguon;
    toast('Từ: ' + ((hdDu && hdDu.nguon && hdDu.nguon[m]) || []).join(', '), 6000);
    return true;
  }
  if ((t = e.target.closest('[data-tck]'))) {
    var ri = +t.dataset.tck, rk = hdE.tieu_chi[ri];
    var laKhac = rk && rk.tieu_chi && hdDm.tieu_chi.indexOf(rk.tieu_chi) < 0;
    if (hdKhacMo['tc_' + ri] || laKhac) { hdKhacMo['tc_' + ri] = false; if (laKhac) rk.tieu_chi = ''; }
    else hdKhacMo['tc_' + ri] = true;
    hdVe(); hdFocusKhac('[data-i="' + ri + '"] [data-k="tieu_chi"]'); return true;
  }
  if ((t = e.target.closest('[data-xlk]'))) {
    var xi = +t.dataset.xlk, rx = hdE.tieu_chi[xi];
    if (rx) {
      var cuK = rx.xu_ly_khac != null ? rx.xu_ly_khac : hdXlKhac(rx);
      if (hdKhacMo['xl_' + xi] || cuK) { hdKhacMo['xl_' + xi] = false; rx.xu_ly_khac = ''; hdGhepXl(rx); }
      else hdKhacMo['xl_' + xi] = true;
    }
    hdVe(); hdFocusKhac('[data-i="' + xi + '"] [data-k="xu_ly_khac"]'); return true;
  }
  if ((t = e.target.closest('[data-tc]'))) {
    var r = hdE.tieu_chi[+t.dataset.tci];
    if (r) { r.tieu_chi = t.dataset.tc; hdKhacMo['tc_' + t.dataset.tci] = false; hdMo['tc_' + t.dataset.tci] = false; }
    hdVe(); return true;
  }
  if ((t = e.target.closest('[data-sd]'))) {
    var r2 = hdE.tieu_chi[+t.dataset.sdi];
    if (r2) { r2.loai_do = t.dataset.sd; if (!r2.loai_do) { r2.do_tu = null; r2.do_den = null; } }
    hdVe(); return true;
  }
  if ((t = e.target.closest('[data-xl]'))) {
    var r3 = hdE.tieu_chi[+t.dataset.xli];
    if (r3) {
      /* Chữ ngoài danh mục (gõ trước v928) giữ ở phần Khác, không mất khi bấm chip. */
      if (r3.xu_ly_khac == null) r3.xu_ly_khac = hdXlKhac(r3);
      var ds = String(r3.xu_ly || '').split(',').map(function (s) { return s.trim(); }).filter(function (s) {
        return (hdDm.xu_ly || []).indexOf(s) >= 0;
      });
      hdDoiDs(ds, t.dataset.xl);
      r3.xu_ly_chon = ds;
      hdGhepXl(r3);
    }
    hdVe(); return true;
  }
  if (e.target.closest('#hdGanNhan')) { hdMoGanNhan(); return true; }
  return false;
}

/* Sheet gắn nhãn dị ứng cho các nguyên liệu chưa có nhãn. Máy tô sẵn gợi ý
   theo tên; người gắn bấm lại cho đúng rồi Lưu nhãn. Không chọn gì = Không có
   nhóm nào (đã xác nhận). */
function hdMoGanNhan() {
  /* Mọi nguyên liệu của công thức, chưa gắn lên đầu: chưa gắn thì tô sẵn gợi ý,
     đã gắn thì hiện đúng nhãn đang lưu để sửa lại. */
  var ds = ((hdDu && hdDu.la) || []).slice(0, 80);
  if (!ds.length) return;
  var chon = {};
  ds.forEach(function (x) { chon[x.ma] = (x.nhan == null ? (x.goi_y || []) : x.nhan).slice(); });
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  function ve() {
    box.innerHTML = '<div class="shh"><b>Gắn nhãn dị ứng</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
      '<div style="padding:4px 14px 8px;font-size:13.5px;color:#5a6070;line-height:1.5">Máy đã tô sẵn theo tên nguyên liệu. Bấm lại cho đúng. Không chọn nhóm nào là nguyên liệu đó không có chất dễ gây dị ứng.</div>' +
      '<div class="shl" style="padding:0 14px">' + ds.map(function (x) {
        return '<div class="card" style="padding:10px 12px;margin:0 0 10px"><div style="font-weight:700;font-size:15px;margin-bottom:6px">' + h(x.ten) +
          (x.nhan == null ? ' <span style="font-size:13px;font-weight:600;color:#8a5a00">(chưa gắn)</span>' : '') + '</div>' +
          '<div class="hd-luoi">' + hdDm.di_ung.map(function (g) {
            return hdChonChip(g.ten, 'data-gn="' + h(x.ma) + '" data-gg="' + h(g.ma) + '"', chon[x.ma].indexOf(g.ma) >= 0, '', 'do');
          }).join('') + '</div>' +
          '<div style="font-size:13px;color:#5a6070;margin-top:4px">' + (chon[x.ma].length ? chon[x.ma].length + ' nhóm' : 'Không có nhóm nào') + '</div></div>';
      }).join('') + '</div>' +
      '<div style="padding:8px 14px calc(env(safe-area-inset-bottom,0px) + 12px)"><button class="btn" id="hdLuuNhan">💾 Lưu nhãn ' + ds.length + ' nguyên liệu</button></div>';
  }
  ve();
  ov.appendChild(box); document.body.appendChild(ov);
  function dong() { ov.remove(); }
  ov.onclick = async function (e) {
    if (e.target === ov || e.target.closest('.x')) return dong();
    var c = e.target.closest('[data-gn]');
    if (c) { hdDoiDs(chon[c.dataset.gn], c.dataset.gg); var y = box.querySelector('.shl').scrollTop; ve(); box.querySelector('.shl').scrollTop = y; return; }
    if (e.target.closest('#hdLuuNhan')) {
      busy(1);
      var r;
      try { r = await api('vagabond.huong_dan_che_bien.luu_nhan_nl', { ma_mon: hdE.ma_mon, nhan: JSON.stringify(chon) }); }
      catch (er) { busy(0); return toast(errMsg(er), 8000); }
      busy(0);
      hdDu = r.di_ung;
      dong();
      toast('Đã lưu nhãn ' + r.so_ma + ' nguyên liệu.', 4000);
      hdVe();
    }
  };
}

/* ================================================== v931: chép từ món khác

   Anh Việt 21/12/2026: hướng dẫn nhiều món tương đương nhau, chọn "Chép từ món
   khác". Máy chủ quyết phần nào chép được (huong_dan_che_bien.PHAN_CHEP,
   ban_chep); màn chỉ đặt vào bản đang soạn, KHÔNG lưu. Bếp soát rồi bấm Lưu như
   thường. Dị ứng, lẫn vết, ăn kiêng, định lượng, mẻ chuẩn, ảnh giữ của món này. */
var HD_CHEP_NGAY = [['', 'Mọi lúc'], ['30', '30 ngày qua'], ['90', '90 ngày qua']];

/* THUẦN. Lọc danh sách nguồn theo ba hàng chip và ô tìm (2b.3). Đếm trạng
   thái tính trên các bộ lọc KHÁC trạng thái, để số trên chip là số sẽ ra khi bấm. */
function hdLocNguon(ds, loc, tim, bayGio) {
  var moc = loc.ngay ? (bayGio - (+loc.ngay) * 86400000) : 0;
  var hop = (ds || []).filter(function (x) {
    if (loc.nhom && (x.nhom_mon || '') !== loc.nhom) return false;
    if (moc && new Date(String(x.modified || '').replace(' ', 'T')).getTime() < moc) return false;
    return vgbKhop([x.ten_mon, x.ma_mon], tim);
  });
  var dem = { '': hop.length };
  HD_TT.forEach(function (t) { dem[t] = 0; });
  hop.forEach(function (x) { dem[x.trang_thai] = (dem[x.trang_thai] || 0) + 1; });
  return { ds: hop.filter(function (x) { return !loc.tt || x.trang_thai === loc.tt; }), dem: dem };
}

async function hdMoChep() {
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  ov.appendChild(box); document.body.appendChild(ov);
  var st = { tai: 1, loi: '', ds: [], phan: [], chon: '', bat: {}, tim: '', loc: { tt: '', nhom: '', ngay: '' }, giai: 0 };
  function dong() { ov.remove(); }
  function veDs() {
    if (st.tai) return '<div class="emp"><div class="e1">⏳</div><div>Đang tải các hướng dẫn đã soạn...</div></div>';
    if (st.loi) return '<div class="emp"><div class="e1">⚠️</div><div>' + h(st.loi) + '</div></div>';
    if (!st.ds.length) return '<div class="emp"><div class="e1">📖</div><div>Chưa có hướng dẫn của món nào khác để chép. Soạn một món trước đã.</div></div>';
    var ds = hdLocNguon(st.ds, st.loc, st.tim, Date.now()).ds;
    if (!ds.length) return '<div class="emp"><div class="e1">🔎</div><div>Không thấy món nào khớp chữ và bộ lọc đã chọn.</div></div>';
    return ds.map(function (x) {
      return '<div class="li hd-nguon' + (st.chon === x.name ? ' on' : '') + '" data-cn="' + h(x.name) + '" style="min-height:56px">' +
        anhMon(x.anh) + '<div class="lt"><div class="l1">' + h(x.ten_mon || x.ma_mon) + '</div>' +
        '<div class="l2">' + (x.so_buoc || 0) + ' bước · ' + (x.so_tieu_chi || 0) + ' tiêu chí QC</div></div>' +
        '<div class="st ' + (HD_MAU_TT[x.trang_thai] || 'n') + '">' + h(x.trang_thai || '') + '</div></div>';
    }).join('');
  }
  function veLoc() {
    if (st.tai || st.loi || !st.ds.length) return '';
    var dem = hdLocNguon(st.ds, { tt: '', nhom: st.loc.nhom, ngay: st.loc.ngay }, st.tim, Date.now()).dem;
    var nhom = [];
    st.ds.forEach(function (x) { if (x.nhom_mon && nhom.indexOf(x.nhom_mon) < 0) nhom.push(x.nhom_mon); });
    function hang(chips) { return '<div class="hd-luoi hd-cuon" style="padding:4px 14px 0">' + chips + '</div>'; }
    return hang([['', 'Tất cả']].concat(HD_TT.map(function (t) { return [t, t]; })).map(function (t) {
      return hdChonChip(t[1] + ' ' + (dem[t[0]] || 0), 'data-clt="' + h(t[0]) + '"', st.loc.tt === t[0]);
    }).join('')) +
      (nhom.length ? hang(hdChonChip('Mọi nhóm', 'data-cln=""', !st.loc.nhom) + nhom.map(function (n) {
        return hdChonChip(n, 'data-cln="' + h(n) + '"', st.loc.nhom === n);
      }).join('')) : '') +
      hang(HD_CHEP_NGAY.map(function (d) { return hdChonChip(d[1], 'data-clg="' + d[0] + '"', st.loc.ngay === d[0]); }).join(''));
  }
  function ve() {
    var soPhan = st.phan.filter(function (p) { return st.bat[p.ma]; }).length;
    box.innerHTML = '<div class="shh"><b>Chép từ món khác</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1" data-dongc>&times;</div></div>' +
      '<div style="padding:4px 14px 4px"><input class="tin" id="hdChepTim" placeholder="Tìm món đã soạn hướng dẫn" value="' + h(st.tim) + '" style="min-height:44px;font-size:15px"></div>' +
      '<div id="hdChepLoc">' + veLoc() + '</div>' +
      '<div class="shl lst" id="hdChepDs" style="padding:6px 14px 0;max-height:34vh;overflow-y:auto">' + veDs() + '</div>' +
      (st.phan.length ? '<div class="hd-luoi" style="padding:10px 14px 0">' + st.phan.map(function (p) {
        return hdChonChip(p.ten, 'data-cp="' + h(p.ma) + '"', !!st.bat[p.ma], '', '');
      }).join('') + '</div>' : '') +
      '<div style="padding:10px 14px 0"><button class="btn" id="hdChepGo"' +
      (st.chon && soPhan ? '' : ' disabled') + '>📋 ' + (st.chon ? 'Chép ' + soPhan + ' phần vào món này' : 'Chọn một món ở trên') + '</button></div>' +
      (st.phan.length ? '<div class="hd-giai" role="button" tabindex="0" data-phim="1" data-cgiai style="padding:8px 14px calc(env(safe-area-inset-bottom,0px) + 12px);min-height:44px">' +
        'Không chép dị ứng, định lượng, ảnh. <u>' + (st.giai ? 'Ẩn bớt' : 'Mỗi phần chép gì') + '</u>' +
        (st.giai ? '<br>' + st.phan.map(function (p) { return '<b>' + h(p.ten) + '</b>: ' + h(p.giai) + '.'; }).join('<br>') : '') + '</div>' : '');
    var o = box.querySelector('#hdChepTim');
    if (o) o.oninput = function () {
      st.tim = o.value;
      var l = box.querySelector('#hdChepDs'); if (l) l.innerHTML = veDs();
      var c = box.querySelector('#hdChepLoc'); if (c) c.innerHTML = veLoc();
    };
  }
  ve();
  ov.onclick = async function (e) {
    if (e.target === ov || e.target.closest('[data-dongc]')) return dong();
    var t;
    if ((t = e.target.closest('[data-cn]'))) { st.chon = t.dataset.cn; return ve(); }
    if ((t = e.target.closest('[data-cp]'))) { st.bat[t.dataset.cp] = !st.bat[t.dataset.cp]; return ve(); }
    if ((t = e.target.closest('[data-clt]'))) { st.loc.tt = t.dataset.clt; return ve(); }
    if ((t = e.target.closest('[data-cln]'))) { st.loc.nhom = t.dataset.cln; return ve(); }
    if ((t = e.target.closest('[data-clg]'))) { st.loc.ngay = t.dataset.clg; return ve(); }
    if (e.target.closest('[data-cgiai]')) { st.giai = !st.giai; return ve(); }
    if (e.target.closest('#hdChepGo')) {
      var phan = st.phan.filter(function (p) { return st.bat[p.ma]; });
      if (!st.chon || !phan.length) return;
      var ten = (st.ds.filter(function (x) { return x.name === st.chon; })[0] || {});
      var thay = hdChepSeThay(phan);
      if (thay.length && !await confirmSheet('Chép từ ' + (ten.ten_mon || ten.ma_mon) + '?',
        'Sẽ thay phần ' + thay.join(', ') + ' đang có của món này. Chưa lưu gì cho tới khi bấm Lưu.', 'Chép')) return;
      busy(1);
      var r;
      try { r = await api('vagabond.huong_dan_che_bien.lay_ban_chep', { nguon: st.chon, phan: JSON.stringify(phan.map(function (p) { return p.ma; })) }); }
      catch (e2) { busy(0); return toast(errMsg(e2), 7000); }
      busy(0);
      dong();
      hdApBanChep(r || {});
      toast('Đã chép từ ' + ((r && r.ten_nguon) || '') + '. Soát lại rồi bấm Lưu.', 6000);
    }
  };
  var r;
  try { r = await api('vagabond.huong_dan_che_bien.nguon_chep', { ma_mon: hdE.ma_mon }); }
  catch (e) { st.tai = 0; st.loi = errMsg(e); return ve(); }
  st.tai = 0;
  st.ds = (r && r.ds) || [];
  st.phan = (r && r.phan) || [];
  st.phan.forEach(function (p) { st.bat[p.ma] = true; });
  ve();
}

/* THUẦN. Giá trị có chữ hay số người đã nhập không (rỗng: null, '', mảng
   rỗng, đối tượng mà mọi ô đều rỗng). Số 0 là giá trị đã nhập. */
function hdCoChu(v, bo) {
  if (v == null || v === '' || v === false) return false;
  if (Array.isArray(v)) return v.some(function (x) { return hdCoChu(x); });
  if (typeof v === 'object') return Object.keys(v).some(function (k) { return (bo || []).indexOf(k) < 0 && hdCoChu(v[k], bo); });
  return true;
}

/* Các phần đang có chữ của món này sẽ bị thay (để hỏi lại trước khi chép).
   Xét MỌI ô của phần (máy chủ gửi danh sách ô, huong_dan_che_bien.o_cua_phan),
   trừ lẫn vết, ăn kiêng vì hai thứ đó giữ của món này (Codex #916). */
function hdChepSeThay(phan) {
  return phan.filter(function (p) {
    return (p.o || []).some(function (k) { return hdCoChu(hdE[k], p.bo); });
  }).map(function (p) { return p.ten; });
}

/* Đặt bản chép vào bản đang soạn. Phần an toàn giữ lẫn vết, ăn kiêng của món
   này (máy chủ đã bỏ hai phần đó khỏi bản chép). */
function hdApBanChep(r) {
  if (r.buoc) {
    hdE.buoc = r.buoc;
    ['tg_chuan_bi', 'tg_lam', 'tg_nghi', 'dung_cu'].forEach(function (k) { if (k in r) hdE[k] = r[k]; });
  }
  if (r.tieu_chi) hdE.tieu_chi = r.tieu_chi;
  if (r.an_toan) {
    var cu = hdE.an_toan || {};
    var moi = Object.assign({}, r.an_toan);
    moi.vet = (cu.vet || []).slice();
    moi.an_kieng = (cu.an_kieng || []).slice();
    moi.khac = Object.assign({}, r.an_toan.khac || {});
    ['vet', 'an_kieng'].forEach(function (k) { if ((cu.khac || {})[k]) moi.khac[k] = cu.khac[k]; });
    hdE.an_toan = hdAtMoi(moi);
  }
  hdMo = {}; hdKhacMo = {};
  hdVe();
}
