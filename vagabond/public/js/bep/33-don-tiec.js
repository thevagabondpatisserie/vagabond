/* ---------------- Don tiec / B2B (anh Viet duyet 25/08/2026)

   Lam theo don, KHONG dinh muc. Goi tiec khong co ma thanh pham co dinh
   va khong co BOM tinh, nen luong nay KHONG di qua Lenh san xuat.

   Doanh thu di truoc, gia von di sau, hai duong doc lap. Cai duy nhat
   noi hai duong lai la mot du an chung, va do la thu man nay dung nen.
   Doc ban thiet ke o project doc thiet-ke-b2b-tiec-lam-theo-don.md.

   BA CHO CAN CAN THAN TREN MAN NAY
   --------------------------------
   1. Nut "Ghi so phieu xuat" GHI THANG vao so kho VA so cai. Khong co
      nut hoan tac. Nen no phai hoi lai, va phai noi ro se ghi bao nhieu
      dong vao kho nao.

   2. DON VI la don vi KHO cua mat hang, hien to canh o nhap. Bep can
      bang gam; mat hang nao khai don vi kho la Kg ma bep go 12000 thi
      thanh 12 tan. Man phai hien don vi ro rang de bep tu thay.

   3. O tim dung lai `xuat_kho.tim_hang` chu khong viet cua tim thu hai.
      Ham do CHI liet ke ma con ton that trong kho do va tra kem gia von.
      Viet cua tim rieng chi de hai cho lech nhau.

   Tien to tc = tiec. Da kiem va cham ten truoc khi dat (QT-28). */

var tcD = { ds: null, tong: 0, loc: 'sap_toi' };
var tcX = null;   /* phieu xuat dang soan */

var TC_LOC = [
  ['sap_toi', 'Sắp tới'],
  ['tuan_nay', 'Tuần này'],
  ['tat_ca', 'Tất cả']
];

var TC_ICON = {
  'Event - Catering': '🎂', 'Teabreak': '🥐',
  'Bánh thiết kế': '🎨', 'B2B sỉ': '📦'
};

/* KHONG co ham tcXuatDuoc() o day, va do la co y.

   Chep danh sach vai vao day la dung mot ban sao thu hai cua
   `xuat_kho.VAI_XUAT`. Hom nao ben Python them hay bot mot vai thi ban
   sao nay lech, va man hinh se hien nut cho nguoi khong bam duoc, hoac
   giau nut khoi nguoi bam duoc. May chu tra thang co `duoc_xuat` trong
   `chi_tiet_tiec`, man hinh chi viec nghe theo. */

function tcNgayISO(d) {
  return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) +
    '-' + ('0' + d.getDate()).slice(-2);
}

/* Khoang ngay cua tung chip loc. Tra ve null nghia la khong gioi han. */
function tcKhoang() {
  if (tcD.loc === 'tat_ca') return { tu: null, den: null };
  if (tcD.loc === 'tuan_nay') {
    var n = new Date();
    /* Tuan bat dau tu THU HAI. getDay() tra 0 cho Chu nhat, nen Chu nhat
       phai lui 6 ngay chu khong phai lui 0. */
    var thu = n.getDay() === 0 ? 7 : n.getDay();
    var dau = new Date(n); dau.setDate(n.getDate() - (thu - 1));
    var cuoi = new Date(dau); cuoi.setDate(dau.getDate() + 6);
    return { tu: tcNgayISO(dau), den: tcNgayISO(cuoi) };
  }
  return { tu: null, den: null };   /* sap toi: may chu tu lay tu hom nay */
}

/* ------------------------------------------------------ danh sach */

async function tcTai() {
  var k = tcKhoang();
  var r = await api('vagabond.tiec.don_tiec',
    { tu_ngay: k.tu, den_ngay: k.den, trang_thai: tcD.loc === 'tat_ca' ? '' : null });
  tcD.ds = (r && r.ds) || [];
  tcD.tong = (r && r.tong) || 0;
}

async function scrDonTiec() {
  if (qvChan('TIEC', 'Đơn tiệc / B2B')) return;
  /* Danh muc kho phai co truoc: man xuat kho ben duoi doc thang tu S.wh,
     ma S.wh chi duoc nap mot lan trong ca phien. Thieu buoc nay thi vao
     thang bang dia chi /don-tiec se ra o chon kho rong tron. */
  await loadMasters();
  if (tcD.ds === null) {
    frame('Đơn tiệc / B2B', '<div class="emp"><div class="e1">⏳</div></div>');
    try { await tcTai(); }
    catch (e) {
      frame('Đơn tiệc / B2B',
        '<div class="emp"><div class="e1">🔒</div><div>' + h(errMsg(e)) + '</div></div>');
      return;
    }
  }
  var chips = TC_LOC.map(function (c) {
    return '<div class="chip' + (tcD.loc === c[0] ? ' on' : '') +
      '" data-l="' + c[0] + '">' + c[1] + '</div>';
  }).join('');

  var body = '<div style="padding-bottom:10px">' + locGon([{ ten: 'Khoảng ngày', ngay: 1, html: '<div class="chips">' + chips + '</div>' }]) + '</div>' +
    (tcD.ds.length ? '<div class="lst">' + tcD.ds.map(function (x) {
      var icon = TC_ICON[x.loai] || '🍽️';
      return '<div class="li" data-t="' + h(x.hop_dong) + '"><div class="lt">' +
        '<div class="l1">' + icon + ' ' + h(x.ten) + '</div>' +
        '<div class="l2">' + h(x.loai || '') +
        (x.khach ? ' · ' + h(x.khach) : '') + '</div>' +
        '<div class="l2">' +
        (x.gio_giao ? 'Giao ' + h(x.gio_giao) + ' · ' : '') +
        h(x.dia_diem || '') + '</div>' +
        '<div class="l2" style="margin-top:3px">' +
        (x.so_lan_xuat
          ? '<b style="color:#0b6bcb">đã xuất NVL ' + x.so_lan_xuat + ' lần</b>'
          : '<b style="color:#8a5a00">chưa xuất NVL</b>') + '</div></div>' +
        '<div style="text-align:right"><div class="amt">' + (x.chi_doc ? 'Đang ẩn' : money(x.gia_tri)) + '</div>' +
        '<div class="l2" style="margin-top:4px">' + h(dmy(x.ngay_su_kien)) + '</div></div></div>';
    }).join('') + '</div>'
      : '<div class="emp"><div class="e1">🍽️</div><div class="e2">' +
        'Không có đơn tiệc nào đang thực hiện trong khoảng này</div></div>');

  var b = frame('Đơn tiệc / B2B', body);
  b.onclick = function (e) {
    var l = e.target.closest('[data-l]');
    if (l) { tcD.loc = l.dataset.l; tcD.ds = null; return scrDonTiec(); }
    var t = e.target.closest('[data-t]');
    if (t) { var hd = t.dataset.t; return go(function () { return scrTiecXem(hd); }); }
  };
}

/* ------------------------------------------------------ chi tiet */

async function scrTiecXem(hopDong) {
  if (qvChan('TIEC', 'Đơn tiệc / B2B')) return;
  frame('Đơn tiệc', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.tiec.chi_tiet_tiec', { hop_dong: hopDong }); }
  catch (e) {
    frame('Đơn tiệc',
      '<div class="emp"><div class="e1">🔒</div><div>' + h(errMsg(e)) + '</div></div>');
    return;
  }

  var html = '<div class="card"><div class="kpg">' +
    '<div style="font-size:18px;font-weight:700;line-height:1.3">' + h(d.ten) + '</div>' +
    '<div style="font-size:12.5px;color:#8a8f9c;margin-top:5px">' +
    h(d.loai || '') + (d.so_hop_dong ? ' · ' + h(d.so_hop_dong) : '') +
    ' · ' + h(d.hop_dong) + '</div></div>' +
    '<div class="stk">' +
    '<div><div class="s1">Ngày sự kiện</div><div class="s2">' + h(dmy(d.ngay_su_kien)) + '</div></div>' +
    '<div><div class="s1">Giao lúc</div><div class="s2">' + h(d.gio_giao || '-') + '</div></div>' +
    '<div><div class="s1">Giá trị</div><div class="s2">' + (d.chi_doc ? 'Đang ẩn' : money(d.gia_tri)) + '</div></div></div>';
  if (d.khach || d.dia_diem) {
    html += '<div style="padding:0 14px 12px;font-size:13px;color:#5a6070;line-height:1.6">' +
      (d.khach ? '👤 ' + h(d.khach) + '<br>' : '') +
      (d.dia_diem ? '📍 ' + h(d.dia_diem) : '') + '</div>';
  }
  html += '</div>';

  if (d.mo_ta) {
    html += '<div class="sec">Thực đơn</div>' +
      '<div class="card" style="padding:12px 14px;font-size:14px;line-height:1.8;white-space:pre-line">' +
      h(d.mo_ta) + '</div>';
  }

  html += '<div class="sec">Đã xuất nguyên liệu' +
    (d.tong_da_xuat ? ' · tổng ' + money(d.tong_da_xuat) : '') + '</div>';
  html += d.phieu.length
    ? d.phieu.map(function (p) {
      return '<div class="card" style="padding:12px 14px;margin-bottom:9px">' +
        '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px">' +
        '<div><div style="font-weight:600;font-size:13.5px">' + h(p.phieu) + '</div>' +
        '<div class="l2">' + h(dmy(p.ngay)) + (p.gio ? ' · ' + h(p.gio) : '') +
        (p.da_ghi_so ? '' : ' · <b style="color:#b3261e">đã huỷ</b>') + '</div></div>' +
        '<div style="text-align:right;white-space:nowrap">' +
        '<div class="amt">' + (d.chi_doc ? 'Đang ẩn' : money(p.gia_tri)) + '</div>' +
        (p.da_ghi_so && d.duoc_xuat
          ? '<button class="tc-huy" data-huy="' + h(p.phieu) + '">✕ Huỷ</button>'
          : '') + '</div></div>' +
        '<div style="margin-top:8px;font-size:13px;line-height:1.7;color:#5a6070">' +
        p.dong.map(function (m) {
          return h(m.ten) + ' &middot; <b>' + num(m.sl) + ' ' + h(m.dvt) + '</b>' +
            (m.ghi_chu ? ' <i style="color:#8a8f9c">(' + h(m.ghi_chu) + ')</i>' : '');
        }).join('<br>') + '</div></div>';
    }).join('')
    : '<div class="card" style="padding:16px 14px;text-align:center;color:#98a2b3;font-size:13.5px">' +
      'Chưa xuất nguyên liệu lần nào cho tiệc này</div>';

  var nut = d.duoc_xuat
    ? '<button class="btn" id="tcXuat">➕ Xuất kho nguyên liệu</button>'
    : '';
  var b = frame('Đơn tiệc', html, nut ? { footer: nut } : {});

  b.onclick = function (e) {
    var hy = e.target.closest('[data-huy]');
    if (hy) return tcHuyPhieu(hy.dataset.huy, d.hop_dong);
  };
  var x = document.getElementById('tcXuat');
  if (x) x.onclick = function () { tcMoXuat(d); };
}

async function tcHuyPhieu(phieu, hopDong) {
  /* Phieu nay da vao so kho va so cai. Huy la dao nguoc but toan, nen
     bat go LY DO chu khong chi hoi co hay khong. */
  var ly = await promptSheet('Huỷ phiếu ' + phieu + '?',
    'Gõ lý do huỷ. Phiếu đã ghi vào sổ kho và sổ cái, huỷ sẽ đảo ngược bút toán.');
  if (ly === null) return;
  if (!ly) return toast('Phải ghi lý do huỷ.', 5000);
  busy(1);
  try {
    var r = await api('vagabond.tiec.huy_xuat_nvl', { phieu: phieu, ly_do: ly });
    busy(0);
    toast(r.ghi_chu, 6000);
  } catch (e) { busy(0); return toast(errMsg(e), 8000); }
  tcD.ds = null;
  go(function () { return scrTiecXem(hopDong); }, true);
}

/* ------------------------------------------------------ form xuat kho */

function tcMoXuat(d) {
  tcX = { hop_dong: d.hop_dong, ten: d.ten, kho: '', dong: [], tim: '', ket: [], goi_y: d.goi_y || [] };
  try { tcX.kho = localStorage.getItem('vgb_tiec_kho') || ''; } catch (e) { }
  if (S.wh.indexOf(tcX.kho) < 0) tcX.kho = '';
  tcDienGoiY(tcX);
  go(scrTiecXuat);
}
/* v1019: đơn event có món làm từ món có sẵn, có hộp: máy điền sẵn dòng xuất (công thức bánh gốc nhân
   cỡ, mỗi cái một hộp) với tồn của kho đang chọn. Bếp sửa số, bỏ dòng như dòng tự thêm. THUẦN. */
function tcDienGoiY(x) {
  if (!x.kho || !(x.goi_y || []).length) return;
  x.dong = x.goi_y.map(function (g) {
    return { ma: g.ma, ten: g.ten, dvt: g.dvt, ton: Number((g.ton_kho || {})[x.kho]) || 0, sl: Math.round(Number(g.sl) * 1000) / 1000, ghi_chu: 'Máy tính theo đơn' };
  });
}

function scrTiecXuat() {
  var d = tcX;

  function draw() {
    var html = '<div class="card" style="padding:12px 14px">' +
      '<div class="l2" style="margin-bottom:6px">Xuất cho tiệc</div>' +
      '<div style="font-weight:700;font-size:15px;margin-bottom:10px">' + h(d.ten) + '</div>' +
      '<div class="hd-o"><span>Kho xuất</span>' +
      '<select class="tin" id="tcKho" style="width:100%;text-align:left;font-size:15px;padding:0 12px">' +
      '<option value="">Chọn kho</option>' +
      S.wh.map(function (w) {
        return '<option value="' + h(w) + '"' + (d.kho === w ? ' selected' : '') + '>' + h(w) + '</option>';
      }).join('') + '</select></div></div>';

    if (!d.kho) {
      html += '<div class="emp"><div class="e1">🏬</div>' +
        '<div class="e2">Chọn kho xuất trước, rồi mới tìm được nguyên liệu</div></div>';
    } else {
      html += '<div class="card" style="padding:12px 14px">' +
        '<input class="tin" id="tcTim" placeholder="Tìm tên hoặc mã nguyên liệu" ' +
        'value="' + h(d.tim) + '" style="text-align:left;font-size:14.5px;padding:0 13px;width:100%">' +
        '<div style="font-size:12px;color:#98a2b3;margin-top:7px;line-height:1.5">' +
        'Chỉ hiện mã còn tồn thật trong kho này.</div></div>';
      if (d.ket.length) {
        html += '<div class="lst">' + d.ket.map(function (k) {
          return '<div class="li" data-add="' + h(k.ma) + '"><div class="lt">' +
            '<div class="l1">' + h(k.ten || k.ma) + '</div>' +
            '<div class="l2">' + h(k.ma) + ' · tồn ' + num(k.ton) + ' ' + h(k.dvt) + '</div></div>' +
            '<div style="text-align:right"><div class="ct-hd">➕ Thêm</div></div></div>';
        }).join('') + '</div>';
      }
    }

    html += '<div class="sec">Dòng sẽ xuất</div>';
    html += d.dong.length
      ? '<div class="lst hd-bang">' + d.dong.map(function (m, i) {
        return '<div class="card hd-dong hd-form" data-i="' + i + '">' +
          '<div class="hd-so">' + h(m.ten || m.ma) +
          '<button class="hd-xoa" aria-label="Xoá dòng" data-xoa>✕</button></div>' +
          '<div class="l2" style="margin-bottom:8px">' + h(m.ma) +
          ' · tồn ' + num(m.ton) + ' ' + h(m.dvt) + '</div>' +
          '<div class="row2">' +
          '<label class="hd-o"><span>Số lượng (' + h(m.dvt) + ')</span>' +
          '<input class="tin tc-sl" type="text" data-oso="1" inputmode="decimal" ' +
          'value="' + (m.sl === '' ? '' : h(m.sl)) + '"></label>' +
          '<label class="hd-o"><span>Ghi chú</span>' +
          '<input class="tin tc-gc" value="' + h(m.ghi_chu || '') + '" ' +
          'placeholder="vd: đợt 1"></label></div>' +
          (m.sl > m.ton
            ? '<div style="color:#b3261e;font-size:12.5px;line-height:1.5">' +
              '⚠️ Gõ nhiều hơn tồn kho. Kiểm lại đơn vị: mặt hàng này tính bằng ' +
              h(m.dvt) + '.</div>'
            : '') + '</div>';
      }).join('') + '</div>'
      : '<div class="card" style="padding:16px 14px;text-align:center;color:#98a2b3;font-size:13.5px">' +
        'Chưa thêm nguyên liệu nào</div>';

    var nut = '<button class="btn" id="tcGhi">✅ Ghi sổ phiếu xuất</button>';
    var b = frame('Xuất NVL cho tiệc', html, { footer: nut });
    gan(b);
  }

  function gan(b) {
    var kho = document.getElementById('tcKho');
    if (kho) kho.onchange = function () {
      d.kho = kho.value;
      try { localStorage.setItem('vgb_tiec_kho', d.kho); } catch (e) { }
      /* Doi kho thi ton cua cac dong da them khong con dung nua. Bo het
         di con an toan hon la de lai con so cu ma bep tuong la that. */
      d.dong = []; d.ket = []; d.tim = '';
      tcDienGoiY(d);
      draw();
    };

    /* O go so luong va ghi chu: ghi THANG vao tcX, khong ve lai. Ve lai
       giua chung la mat con tro va mat ca dong dang go do. */
    var sls = b.querySelectorAll('.tc-sl');
    for (var i = 0; i < sls.length; i++) {
      (function (o) {
        o.oninput = function () {
          var r = o.closest('[data-i]');
          if (r) d.dong[parseInt(r.dataset.i, 10)].sl = o.value === '' ? '' : parseFloat(o.value);
        };
      })(sls[i]);
    }
    var gcs = b.querySelectorAll('.tc-gc');
    for (var j = 0; j < gcs.length; j++) {
      (function (o) {
        o.oninput = function () {
          var r = o.closest('[data-i]');
          if (r) d.dong[parseInt(r.dataset.i, 10)].ghi_chu = o.value;
        };
      })(gcs[j]);
    }

    b.onclick = function (e) {
      var ad = e.target.closest('[data-add]');
      if (ad) {
        var ma = ad.dataset.add;
        var k = d.ket.filter(function (x) { return x.ma === ma; })[0];
        if (!k) return;
        /* Them cung mot ma hai lan la chuyen thuong (bo dot 1, dot 2).
           Cu them dong moi; may chu se cong don lai khi dung phieu. */
        d.dong.push({ ma: k.ma, ten: k.ten, dvt: k.dvt, ton: k.ton, sl: '', ghi_chu: '' });
        return draw();
      }
      var xo = e.target.closest('[data-xoa]');
      if (xo) {
        var r = xo.closest('[data-i]');
        if (r) d.dong.splice(parseInt(r.dataset.i, 10), 1);
        return draw();
      }
    };

    var ti = document.getElementById('tcTim');
    if (ti) {
      var cho = null;
      ti.oninput = function () {
        d.tim = ti.value;
        if (cho) clearTimeout(cho);
        cho = setTimeout(async function () {
          try {
            d.ket = await api('vagabond.xuat_kho.tim_hang',
              { kho: d.kho, tu_khoa: d.tim, gioi_han: 30 }) || [];
          } catch (e) { d.ket = []; }
          draw();
        }, 420);
      };
    }

    var gh = document.getElementById('tcGhi');
    if (gh) gh.onclick = tcGhiSo;
  }

  draw();
}

async function tcGhiSo() {
  var d = tcX;
  var sach = d.dong.filter(function (m) { return (parseFloat(m.sl) || 0) > 0; });
  if (!d.kho) return toast('Chưa chọn kho xuất.', 5000);
  if (!sach.length) return toast('Chưa có dòng nào có số lượng lớn hơn 0.', 5000);

  var qua = sach.filter(function (m) { return m.sl > m.ton; });
  if (qua.length) {
    var ok = await confirmSheet('Có dòng gõ nhiều hơn tồn kho',
      qua.map(function (m) {
        return m.ten + ': gõ ' + num(m.sl) + ' ' + m.dvt + ', tồn ' + num(m.ton) + ' ' + m.dvt;
      }).join('\n') +
      '\n\nKiểm lại đơn vị trước khi ghi sổ. Bếp cân bằng gam mà mặt hàng khai ' +
      'đơn vị kho là Kg thì con số lệch một nghìn lần.', 'Vẫn ghi sổ', true);
    if (!ok) return;
  }

  if (!await confirmSheet('Ghi sổ phiếu xuất?',
    'Sẽ xuất ' + sach.length + ' dòng nguyên liệu khỏi kho ' + d.kho +
    ' cho tiệc ' + d.ten + '.\n\nPhiếu ghi thẳng vào sổ kho và sổ cái. ' +
    'Ghi nhầm thì phải huỷ phiếu chứ không sửa được.', 'Ghi sổ')) return;

  busy(1);
  var r;
  try {
    r = await api('vagabond.tiec.xuat_nvl', {
      hop_dong: d.hop_dong, kho: d.kho,
      dong: JSON.stringify(sach.map(function (m) {
        return { ma: m.ma, sl: m.sl, ghi_chu: m.ghi_chu || '' };
      }))
    });
  } catch (e) { busy(0); return toast(errMsg(e), 9000); }
  busy(0);
  toast(r.ghi_chu, 7000);
  tcD.ds = null;
  var hd = d.hop_dong;
  tcX = null;
  go(function () { return scrTiecXem(hd); }, true);
}

/* ---------------- Đơn event, tea break có chi tiết gói (v930)

   Anh Việt chọn hướng A ngày 21/12/2026: Sales lên đơn event trên app, thôi
   Pancake một mã gói. Một đơn event là một Hop Dong Ban Hang có mã EV2612-015,
   trạng thái Đang thực hiện ngay khi lưu, nên màn Đơn tiệc / B2B ở trên (xuất
   nguyên liệu, lãi lỗ) nhận luôn.

   Ba màn, tiền tố ev:
     scrDonEvent     danh sách của Sales (Bán hàng)
     scrEvSua        form lên đơn, lưu bản mới khi khách đổi (bọc nháp ở 48)
     scrEvXem        chi tiết, lịch sử đổi, bếp đã xem, bếp trưởng đồng ý đổi
     scrEventSapToi  thẻ cho bếp (Sản xuất), tin Zalo mở ?mo=<đơn>

   Máy chủ chặn quyền thật (don_event.py); màn chỉ ẩn nút. Khoá sửa 24 giờ
   trước giờ giao: lưu trong khoảng đó là bản xin đổi chờ bếp trưởng. */

var EV = { kq: null, tt: '', loai: '', ngay: 'tu_nay', tim: '' };
var EVB = { kq: null, tt: '', loai: '', ngay: 'tu_nay', tim: '' };
var evF = null;   /* form đang soạn */

var EV_MAU = {
  do: { nen: '#fef2f2', chu: '#b3261e', ic: '⚠️' },
  vang: { nen: '#fffbeb', chu: '#92400e', ic: '🕒' },
  xanh: { nen: '#ecfdf5', chu: '#047857', ic: '✅' },
  xam: { nen: '#f3f4f6', chu: '#374151', ic: '⏸️' }
};
var EV_ICON = { 'Teabreak': '☕', 'Event - Catering': '🎉', 'Bánh thiết kế': '🎂', 'Khác': '🍽️' };
var EV_THU = ['Chủ Nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy'];

/* Địa chỉ /event-sap-toi?mo=<đơn> từ tin Zalo bếp: mở thẳng đúng đơn. THUẦN. */
function evMoTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/event-sap-toi') return '';
  var mo = '';
  try { mo = new URLSearchParams(String(tim || '')).get('mo') || ''; } catch (e) { return ''; }
  mo = String(mo).trim();
  return /^[A-Za-z0-9-]{3,40}$/.test(mo) ? mo : '';
}
var EV_MO = '';
try { EV_MO = evMoTuDiaChi(location.search, location.pathname); } catch (eEvMo) { EV_MO = ''; }

/* 'Thứ Ba 23/12'. THUẦN. */
function evThuNgay(iso) {
  var p = String(iso || '').slice(0, 10).split('-');
  if (p.length < 3) return '';
  var d = new Date(Date.UTC(+p[0], (+p[1] || 1) - 1, +p[2] || 1));
  return EV_THU[d.getUTCDay()] + ' ' + p[2] + '/' + p[1];
}
/* v930 (anh Việt 21/12 "thứ, ngày, giờ phải chia ra làm 3 chip khác nhau, không gộp; số lượng khách cũng là
   1 chip riêng"): thứ, ngày, giờ giao, số khách mỗi thứ một chip thông tin (không bấm). THUẦN. */
function evChipTg(r) {
  var p = String(r.ngay || '').slice(0, 10).split('-'), ra = [];
  var chip = function (ic, chu) {
    return '<span style="display:inline-flex;align-items:center;gap:5px;padding:4px 10px;border-radius:999px;background:#f1f5f9;color:#111827;font-size:13px;font-weight:600;line-height:1.4;white-space:nowrap">' + ic + ' ' + h(chu) + '</span>';
  };
  if (p.length === 3) {
    var d = new Date(Date.UTC(+p[0], (+p[1] || 1) - 1, +p[2] || 1));
    ra.push(chip('🗓', EV_THU[d.getUTCDay()]));
    ra.push(chip('📅', p[2] + '/' + p[1]));
  }
  ra.push(chip('🕒', r.gio ? 'Giao ' + r.gio : 'Chưa có giờ giao'));
  if (r.so_khach) ra.push(chip('👥', r.so_khach + ' khách'));
  return '<div class="ev-tg" style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px">' + ra.join('') + '</div>';
}
/* Màn đang đứng (đỉnh chồng). Trả lời máy chủ về muộn mà người dùng đã sang màn khác thì không vẽ đè (sổ mẫu lỗi 8). */
function evDinh() { return S.stack[S.stack.length - 1]; }
/* '2026-12-21 10:05' -> '21/12 10:05'. THUẦN. */
function evLuc(x) {
  var m = String(x || '').match(/^(\d{4})-(\d{2})-(\d{2})[ T]?(\d{2}:\d{2})?/);
  return m ? m[3] + '/' + m[2] + (m[4] ? ' ' + m[4] : '') : String(x || '');
}
function evTien(x) { return money(x) + ' đ'; }
function evSo(x) { var n = Number(x) || 0; return Math.round(n) === n ? String(n) : String(Math.round(n * 100) / 100).replace('.', ','); }

/* Hàng chip ngày: thêm "Từ hôm nay" (mặc định) vào khuôn dsKhoangToi. THUẦN. */
function evCacNgay() {
  return [{ k: 'tu_nay', ten: 'Từ hôm nay' }].concat(dsKhoangToi());
}
function evTrongNgay(ngay, k, homNay) {
  if (k === 'tu_nay') return String(ngay || '').slice(0, 10) >= String(homNay || '').slice(0, 10);
  return dsTrongKhoangToi(ngay, k, homNay);
}
/* Lọc một dòng theo các hàng chip; bo: bỏ qua một hàng (để đếm chip của hàng đó). THUẦN. */
function evKhop(r, loc, homNay, bo) {
  if (bo !== 'tt' && !locKhop(loc.tt, r.tt)) return false;
  if (bo !== 'loai' && !locKhop(loc.loai, r.loai)) return false;
  if (bo !== 'ngay' && loc.ngay && !evTrongNgay(r.ngay, loc.ngay, homNay)) return false;
  if (loc.tim && !vgbKhop([r.ma, r.ten, r.ten_khach, r.sdt_khach, r.dia_diem, r.mon_tom_tat], String(loc.tim).toLowerCase())) return false;
  return true;
}
/* Đếm chip của một hàng trên các dòng khớp những hàng còn lại. THUẦN. */
function evDem(rows, loc, homNay, ho) {
  var dem = { tat_ca: 0 };
  (rows || []).forEach(function (r) {
    if (!evKhop(r, loc, homNay, ho)) return;
    dem.tat_ca++;
    var k = ho === 'ngay' ? null : r[ho];
    if (k) dem[k] = (dem[k] || 0) + 1;
    if (ho === 'ngay') evCacNgay().forEach(function (x) { if (evTrongNgay(r.ngay, x.k, homNay)) dem[x.k] = (dem[x.k] || 0) + 1; });
  });
  return dem;
}
/* Sắp tới trước (gần nhất lên đầu), đã qua sau (mới nhất lên đầu). THUẦN. */
function evXep(rows, homNay) {
  var moc = function (r) { return String(r.ngay || '') + ' ' + String(r.gio || '99:99'); };
  var toi = [], qua = [];
  (rows || []).forEach(function (r) { (String(r.ngay || '') >= String(homNay || '') ? toi : qua).push(r); });
  toi.sort(function (a, b) { return moc(a) < moc(b) ? -1 : moc(a) > moc(b) ? 1 : 0; });
  qua.sort(function (a, b) { return moc(a) > moc(b) ? -1 : moc(a) < moc(b) ? 1 : 0; });
  return toi.concat(qua);
}
function evTtTen(kq, k) {
  var x = ((kq && kq.tt) || []).filter(function (y) { return y.k === k; })[0];
  return x || { k: k, ten: k, mau: 'xam' };
}
function evChipTt(kq, k, chu) {
  var t = evTtTen(kq, k), m = EV_MAU[t.mau] || EV_MAU.xam;
  return '<span class="ev-tt" style="display:inline-block;background:' + m.nen + ';color:' + m.chu + ';border-radius:999px;padding:4px 10px;font-size:13px;font-weight:700;white-space:nowrap">' +
    m.ic + ' ' + h(chu || t.ten) + '</span>';
}
function evCongCu(st, ma, homNay) {
  var kq = st.kq || {}, rows = kq.rows || [];
  var loc = { tt: st.tt, loai: st.loai, ngay: st.ngay, tim: st.tim };
  return {
    ma: ma,
    ho: [
      { k: 'tt', nhieu: 1, tatCa: 'Mọi trạng thái', chon: st.tt, ds: (kq.tt || []).map(function (x) { return { k: x.k, ten: x.ten }; }), dem: evDem(rows, loc, homNay, 'tt'), mau: '#0f766e' },
      { k: 'loai', nhieu: 1, tatCa: 'Mọi loại', chon: st.loai, ds: (kq.loai || []).map(function (x) { return { k: x.k, ten: x.ten, ic: EV_ICON[x.k] || '' }; }), dem: evDem(rows, loc, homNay, 'loai') },
      { k: 'ngay', tatCa: 'Mọi ngày', chon: st.ngay, ds: evCacNgay(), dem: evDem(rows, loc, homNay, 'ngay'), mau: '#7c3aed' }
    ],
    tim: { goiY: 'Tìm tên event, mã EV, khách, số điện thoại', gt: st.tim }
  };
}
function evDoiLoc(st, ve) {
  return function (ho, gt) {
    if (ho === 'tim') st.tim = gt; else st[ho] = gt;
    ve();
  };
}
function evTaiLoi(tieuDe, e, thuLai) {
  var b = frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e) || 'Chưa tải được đơn event.') +
    '</div><button class="btn gh" id="evThuLai" style="margin-top:12px">Thử lại</button></div>');
  var t = document.getElementById('evThuLai');
  if (t) t.onclick = thuLai;
  return b;
}

/* ------------------------------------------------------ danh sách của Sales */

/* chiVe: chỉ vẽ lại theo chip, ô tìm (không hỏi lại máy chủ). */
async function scrDonEvent(chiVe) {
  if (qvChan('EVT')) return;
  /* Chốt chung của app (#793): lời đáp muộn không vẽ đè màn mới. */
  var con = vgbManNay(scrDonEvent);
  if (!chiVe || !EV.kq) {
    frame('Đơn event', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang tải đơn event...</div></div>');
    var kq0;
    try { kq0 = await api('vagabond.don_event.danh_sach', {}); }
    catch (e) { if (con()) evTaiLoi('Đơn event', e, function () { render(); }); return; }
    if (!con()) return;
    EV.kq = kq0;
  }
  var kq = EV.kq || {}, homNay = kq.hom_nay || today();
  var rows = evXep((kq.rows || []).filter(function (r) { return evKhop(r, EV, homNay); }), homNay);
  var cc = evCongCu(EV, 'ev', homNay);
  var body = dsCongCu(cc);
  if (!(kq.rows || []).length) {
    body += '<div class="emp"><div class="e1">🎉</div><div class="e2">Chưa có đơn event nào. ' +
      (kq.sua ? 'Bấm nút + ở góc dưới để lên đơn tea break, event hay bánh thiết kế riêng đầu tiên.' : 'Sales lên đơn ở ô Đơn event trong Bán hàng.') + '</div></div>';
  } else if (!rows.length) {
    body += '<div class="emp"><div class="e1">🔎</div><div class="e2">Không có đơn nào khớp bộ lọc. Bấm "Mọi trạng thái", "Mọi loại", "Mọi ngày" để bỏ lọc.</div></div>';
  } else {
    body += '<div style="margin-top:10px">' + rows.map(function (r) { return evDongHtml(r, kq); }).join('') + '</div>';
  }
  var b = frame('Đơn event', body, kq.sua ? { fab: true, onFab: function () { evMoSua(null); } } : {});
  dsCongCuNoi(b, cc, evDoiLoc(EV, function () { scrDonEvent(1); }));
  b.addEventListener('click', function (e) {
    var d = e.target.closest('[data-ev]');
    if (d) { var n = d.getAttribute('data-ev'); go(function () { return scrEvXem(n); }); }
  });
}

function evDongHtml(r, kq) {
  var phu2 = [r.ten_khach, 'bản ' + r.ban_so].filter(Boolean).map(h).join(' · ');
  return '<div class="card ev-dong" data-ev="' + h(r.name) + '" role="button" tabindex="0" data-phim="1" style="display:flex;flex-direction:row;gap:12px;align-items:flex-start;padding:12px 13px;margin-bottom:9px;min-height:56px;cursor:pointer">' +
    anhMon(r.anh) +
    '<div style="flex:1;min-width:0">' +
    '<div style="font-size:15px;font-weight:700;line-height:1.35">' + (EV_ICON[r.loai] || '') + ' ' + h(r.ten) + '</div>' +
    evChipTg(r) +
    '<div style="font-size:13px;color:#6b7280;line-height:1.5">' + h(r.ma) + ' · ' + phu2 + '</div>' +
    (r.mon_tom_tat ? '<div style="font-size:13px;color:#6b7280;line-height:1.5;overflow-wrap:anywhere">' + h(r.mon_tom_tat) + '</div>' : '') +
    '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:6px;flex-wrap:wrap">' +
    '<span class="amt">' + evTien(r.gia_tri) + '</span>' + evChipTt(kq, r.tt) + '</div>' +
    '</div></div>';
}

/* ------------------------------------------------------ form lên đơn, lưu bản mới */

function evFormRong() {
  return { name: '', ban_so: 0, ma: '', ten: '', loai: 'Teabreak', ngay: '', gio: '', so_khach: '', dia_diem: '',
    gia_tri: '', ghi_chu_bep: '', khach_hang: '', ten_hs: '', ten_khach: '', sdt_khach: '', mst: '', ten_cty: '', mon: [], khoa_sua: 0, bep_truong: 0, cho: null, co_in: 0, noi_dung_in: '' };
}

async function evMoSua(ten, cua) {
  if (!ten) { evF = evFormRong(); return go(scrEvSua); }
  var toi = evDinh();
  busy(true);
  var d;
  try { d = await api(cua === 'EVSAP' ? 'vagabond.don_event.chi_tiet_evsap' : cua === 'viec' ? 'vagabond.don_event.chi_tiet_viec' : 'vagabond.don_event.chi_tiet', { ten: ten }); }
  catch (e) { busy(false); return toast(errMsg(e), 7000); }
  busy(false);
  if (evDinh() !== toi) return;
  evF = {
    cua: cua, name: d.name, ban_so: d.ban_so, ma: d.ma, ten: d.ten, loai: d.loai, ngay: d.ngay, gio: d.gio,
    so_khach: d.so_khach || '', dia_diem: d.dia_diem, gia_tri: d.gia_tri || '', ghi_chu_bep: d.ghi_chu_bep,
    khach_hang: d.khach_hang, ten_hs: d.khach_hang ? (d.ten_khach || d.khach_hang) : '', ten_khach: d.ten_khach, sdt_khach: d.sdt_khach,
    mon: (d.mon || []).map(function (m) {
      return { ma: m.ma, ten: m.ten, sl: m.sl, dvt: m.dvt, ghi_chu: m.ghi_chu, lam_rieng: m.lam_rieng, anh: m.anh || '',
        mon_goc: m.mon_goc || '', ten_goc: m.ten_goc || '', ty_le: m.ty_le || '', hop: m.hop || '', ten_hop: m.ten_hop || '' };
    }),
    khoa_sua: d.khoa_sua, bep_truong: d.bep_truong, cho: d.cho ? 1 : 0, co_in: d.co_in ? 1 : 0, noi_dung_in: d.noi_dung_in || ''
  };
  go(scrEvSua);
}

function evONhap(id, nhan, gt, kieu, phu, them) {
  return '<label class="hd-o" style="display:block;margin-bottom:10px"><span>' + h(nhan) + '</span>' +
    '<input class="tin" id="' + id + '"' + (kieu ? ' type="' + kieu + '"' : '') + (them || '') +
    ' value="' + h(gt == null ? '' : gt) + '" style="width:100%;text-align:left;font-size:15px;padding:0 12px;min-height:44px;box-sizing:border-box"></label>' +
    (phu ? '<div style="font-size:13px;color:#6b7280;margin:-6px 0 10px;line-height:1.5">' + phu + '</div>' : '');
}

function evDongMon(m, i) {
  var sl = '<div style="display:flex;align-items:center;gap:6px;flex:0 0 auto">' +
    '<button class="btn gh" data-evtru="' + i + '" aria-label="Bớt" style="width:44px;min-height:44px;margin:0;padding:0;font-size:20px">−</button>' +
    '<input class="tin ev-sl" data-i="' + i + '" type="text" data-oso="1" inputmode="decimal" value="' + h(m.sl === '' ? '' : m.sl) + '" style="width:64px;min-height:44px;text-align:center;font-size:15px;padding:0 4px">' +
    '<button class="btn gh" data-evcong="' + i + '" aria-label="Thêm" style="width:44px;min-height:44px;margin:0;padding:0;font-size:20px">+</button></div>';
  var ten = m.lam_rieng
    ? '<input class="tin ev-ten" data-i="' + i + '" placeholder="Tên món làm riêng" value="' + h(m.ten || '') + '" style="width:100%;text-align:left;font-size:15px;font-weight:700;padding:0 10px;min-height:44px;box-sizing:border-box">'
    : '<div style="font-size:15px;font-weight:700;line-height:1.35">' + h(m.ten) + '</div><div style="font-size:13px;color:#6b7280">' + h(m.dvt || '') + '</div>';
  return '<div class="ev-mon" data-i="' + i + '" style="padding:11px 13px;border-top:1px solid #f1f5f9">' +
    '<div style="display:flex;gap:10px;align-items:center">' + anhMon(m.anh) +
    '<div style="flex:1;min-width:0">' + ten + '</div>' +
    '<button class="btn gh" data-evxoa="' + i + '" aria-label="Bỏ món" style="width:44px;min-height:44px;margin:0;padding:0;color:#b3261e;flex:0 0 auto">✕</button></div>' +
    '<div style="display:flex;gap:8px;align-items:center;margin-top:8px;flex-wrap:wrap">' + sl +
    (m.lam_rieng ? '<input class="tin ev-dvt" data-i="' + i + '" placeholder="Đơn vị: phần, bình" value="' + h(m.dvt || '') + '" style="flex:1;min-width:110px;text-align:left;font-size:14px;padding:0 10px;min-height:44px">' : '') +
    '</div>' +
    (m.lam_rieng ? evLamTuHtml(m, i) : '') +
    '<input class="tin ev-gc" data-i="' + i + '" placeholder="Ghi chú cho bếp (tuỳ): cắt 4 cm, ít ngọt" value="' + h(m.ghi_chu || '') + '" style="width:100%;margin-top:8px;text-align:left;font-size:14px;padding:0 10px;min-height:44px;box-sizing:border-box"></div>';
}

/* v1019 (anh Việt 24/12: Bûche cắt nhỏ theo ngân sách khách là công thức khác bánh bán lẻ).
   Món làm riêng chọn "Làm từ món có sẵn": bánh gốc, cỡ, hộp. Máy tính nguyên liệu theo công thức
   bánh gốc nhân cỡ, giá vốn một cái và giá gợi ý; bếp, thu mua, xuất cho event đọc đúng số này. */
var EV_CO = [['1/2', 0.5], ['1/3', 0.3333], ['1/4', 0.25]];
function evCoTen(tl) {
  tl = Number(tl) || 0;
  if (tl >= 0.9999) return 'nguyên cỡ';
  for (var i = 0; i < EV_CO.length; i++) if (Math.abs(EV_CO[i][1] - tl) < 0.0005) return EV_CO[i][0];
  return evSo(Math.round(tl * 1000) / 10) + '%';
}
function evLamTuHtml(m, i) {
  if (!m.mon_goc) {
    return '<button class="btn gh" data-evlamtu="' + i + '" style="margin:8px 0 0;min-height:44px;width:100%;border-style:dashed">🎂 Làm từ món có sẵn (đổi cỡ, cắt nhỏ)</button>';
  }
  var tl = Number(m.ty_le) || 0, khac = tl && !EV_CO.some(function (c) { return Math.abs(c[1] - tl) < 0.0005; });
  var t = m.tinh || {};
  return '<div style="margin-top:8px;background:#f0fdfa;border-radius:12px;padding:10px 11px">' +
    /* Chữ và nút tách hai dòng: chung một hàng thì máy 390 px ép tên bánh gốc thành cột hẹp. */
    '<div style="font-size:14px;line-height:1.45">Làm từ <b>' + h(m.ten_goc || '') + '</b></div>' +
    '<div style="display:flex;gap:8px;margin-top:8px">' +
    '<button class="btn gh" data-evlamtu="' + i + '" style="margin:0;min-height:44px;flex:1">Đổi bánh gốc</button>' +
    '<button class="btn gh" data-evbolamtu="' + i + '" style="margin:0;min-height:44px;flex:1;color:#b3261e">Bỏ làm từ món có sẵn</button></div>' +
    '<div style="font-size:13px;color:#6b7280;margin:8px 0 6px">Cỡ so với bánh gốc</div>' +
    '<div style="display:flex;gap:7px;flex-wrap:wrap;align-items:center">' +
    EV_CO.map(function (c) { return posChipNut('data-evco="' + i + '|' + c[1] + '"', c[0], Math.abs(c[1] - tl) < 0.0005, false, '#0f766e'); }).join('') +
    '<input class="tin ev-co" data-i="' + i + '" type="text" data-oso="1" inputmode="decimal" placeholder="%" value="' + (khac ? h(Math.round(tl * 1000) / 10) : '') + '" aria-label="Cỡ khác, phần trăm" style="width:76px;min-height:44px;text-align:center;font-size:15px;padding:0 4px"> <span style="font-size:13px;color:#6b7280">%</span></div>' +
    '<div data-evhop="' + i + '" role="button" tabindex="0" data-phim="1" style="display:flex;align-items:center;gap:10px;min-height:48px;border:1.5px solid #d7dce5;border-radius:12px;padding:6px 10px;margin-top:8px;cursor:pointer;background:#fff">' +
    '<span style="font-size:20px">📦</span><div style="flex:1;min-width:0;font-size:14px"><b>' + h(m.ten_hop || 'Chưa chọn hộp') + '</b>' +
    '<div style="font-size:13px;color:#6b7280">' + (m.hop ? 'Mỗi cái một hộp · bấm để đổi' : 'Bấm để tìm hộp trong nhóm Bao bì') + '</div></div><span style="color:#98a2b3">›</span></div>' +
    '<div class="ev-tinh" data-i="' + i + '" style="font-size:13px;line-height:1.55;color:#0f766e;margin-top:8px">' + evTinhChu(t) + '</div></div>';
}
/* Đổi cỡ: tên máy đặt ("Bûche cỡ 1/2") đổi theo; tên Sales tự gõ thì giữ. */
function evDoiCo(m, tl) {
  var tenMay = !String(m.ten || '').trim() || m.ten === m.ten_tu_may || m.ten === (m.ten_goc + ' cỡ ' + evCoTen(m.ty_le));
  m.ty_le = tl;
  if (tenMay && m.ten_goc) { m.ten = m.ten_goc + ' cỡ ' + evCoTen(tl); m.ten_tu_may = m.ten; }
}
function evTinhChu(t) {
  if (!t || t.dang) return t && t.dang ? 'Máy đang tính nguyên liệu...' : '';
  if (t.loi) return '<span style="color:#b3261e">' + h(t.loi) + '</span>';
  if (!t.co) return 'Chọn cỡ để máy tính nguyên liệu.';
  return 'Máy tính: ' + t.so_nvl + ' nguyên liệu theo công thức bánh gốc nhân cỡ ' + h(t.co) +
    '. Giá vốn khoảng <b>' + evTien(t.von_cai) + '</b> một cái' + (t.von_hop ? ' (gồm hộp ' + evTien(t.von_hop) + ')' : '') +
    (t.goi_y_cai ? ', giá bán lẻ cùng cỡ khoảng <b>' + evTien(t.goi_y_cai) + '</b>' : '') + '.';
}
async function evTinh(m, i) {
  if (!m.mon_goc || !(Number(m.ty_le) > 0)) { m.tinh = null; return; }
  var khoa = m.mon_goc + '|' + m.ty_le + '|' + (m.hop || '');
  m.tinh = { dang: 1 }; m.tinhKhoa = khoa;
  var o = document.querySelector('.ev-tinh[data-i="' + i + '"]');
  if (o) o.innerHTML = evTinhChu(m.tinh);
  var t;
  try { t = await api('vagabond.don_event.tinh_mon', { mon_goc: m.mon_goc, ty_le: m.ty_le, hop: m.hop || '', sl: m.sl }); }
  catch (e) { t = { loi: errMsg(e) }; }
  if (m.tinhKhoa !== khoa) return;
  m.tinh = t || {};
  o = document.querySelector('.ev-tinh[data-i="' + i + '"]');
  if (o) o.innerHTML = evTinhChu(m.tinh);
}
/* Chọn bánh gốc: cùng ô tìm món đang bán (tim_mon), chọn một món rồi đóng. */
function evChonGoc(f, i, ve) {
  var m = f.mon[i]; if (!m) return;
  evChonMon(f, ve, function (x) {
    var tenCu = String(m.ten || '').trim(), tenMay = !tenCu || tenCu === m.ten_tu_may;
    m.mon_goc = x.ma; m.ten_goc = x.ten; m.anh = x.anh || m.anh;
    if (!(Number(m.ty_le) > 0)) m.ty_le = 0.3333;
    if (tenMay) { m.ten = x.ten + ' cỡ ' + evCoTen(m.ty_le); m.ten_tu_may = m.ten; }
    if (!m.dvt || m.dvt === 'phần') m.dvt = 'cái';
    ve(); evTinh(m, i);
  });
}
function evChonHop(f, i, ve) {
  var m = f.mon[i]; if (!m) return;
  var ds = [], tre = null;
  var k = hopKhung('Chọn hộp',
    '<input class="tin" id="evHopTim" type="search" placeholder="Gõ tên hộp: hộp bûche, hộp 4 bánh" style="width:100%;text-align:left;font-size:15px;padding:0 12px;min-height:44px;box-sizing:border-box;margin-bottom:10px">' +
    '<div id="evHopDs"></div>', '<button class="btn gh" data-evhopbo style="flex:1;margin:0">Không cần hộp</button>');
  var lst = k.box.querySelector('#evHopDs'), inp = k.box.querySelector('#evHopTim');
  var veDs = function (tt) {
    if (tt === 'tai') { lst.innerHTML = '<div class="emp" style="padding:14px"><div class="e2">Đang tìm hộp...</div></div>'; return; }
    if (tt === 'loi') { lst.innerHTML = '<div class="emp" style="padding:14px"><div class="e2">Chưa tìm được hộp. Gõ lại để thử lần nữa.</div></div>'; return; }
    lst.innerHTML = ds.length ? ds.map(function (x) {
      return '<div data-evhopma="' + h(x.ma) + '" role="button" tabindex="0" data-phim="1" style="display:flex;gap:10px;align-items:center;min-height:56px;padding:8px 10px;border-radius:12px;background:#f4f6f9;margin-bottom:8px;cursor:pointer">' +
        anhMon(x.anh) + '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ten) + '</div>' +
        '<div style="font-size:13px;color:#6b7280">Tồn ' + evSo(x.ton) + ' ' + h(x.dvt || '') + '</div></div>' +
        '<span style="font-size:13px;font-weight:700;color:#0f766e;white-space:nowrap">' + (m.hop === x.ma ? '✓ Đang chọn' : 'Chọn') + '</span></div>';
    }).join('') : '<div class="emp" style="padding:14px"><div class="e2">Không có hộp nào khớp trong nhóm Bao bì.</div></div>';
  };
  var tim = async function (q) {
    veDs('tai');
    try { ds = (await api('vagabond.don_event.tim_hop', { tim: q })) || []; veDs(); }
    catch (e) { ds = []; veDs('loi'); }
  };
  inp.oninput = function () { if (tre) clearTimeout(tre); var q = inp.value; tre = setTimeout(function () { tim(q); }, 350); };
  tim('');
  k.box.onclick = function (e) {
    if (e.target.closest('.x')) return k.dong();
    if (e.target.closest('[data-evhopbo]')) { m.hop = ''; m.ten_hop = ''; k.dong(); ve(); return evTinh(m, i); }
    var r = e.target.closest('[data-evhopma]'); if (!r) return;
    var x = ds.filter(function (y) { return y.ma === r.getAttribute('data-evhopma'); })[0]; if (!x) return;
    m.hop = x.ma; m.ten_hop = x.ten; k.dong(); ve(); evTinh(m, i);
  };
}

function scrEvSua() {
  var f = evF;
  if (!f) { f = evF = evFormRong(); }

  function ve() {
    var cu = document.getElementById('vgbBody'), cuon = cu ? cu.scrollTop : 0;
    var html = '';
    if (f.cho) {
      html += '<div class="card" style="padding:12px 14px;background:#fffbeb;color:#92400e;font-size:14px;line-height:1.55">🕒 Đơn này đang có một bản xin đổi chờ bếp trưởng. Lưu bây giờ là thay bản xin đổi đó bằng bản này.</div>';
    }
    if (f.khoa_sua && !f.bep_truong) {
      html += '<div class="card" style="padding:12px 14px;background:#fffbeb;color:#92400e;font-size:14px;line-height:1.55">⏰ Còn dưới 24 giờ tới giờ giao. Đổi món, số lượng, ngày giờ lúc này là gửi bếp trưởng đồng ý; đơn giữ nguyên tới khi bếp trưởng bấm Đồng ý.</div>';
    }
    html += '<div class="sec">Thông tin event</div><div class="card" style="padding:12px 14px">' +
      evONhap('evTen', 'Tên event', f.ten, '', '', ' placeholder="vd: Tea break hội thảo 80 khách"') +
      '<div class="hd-o" style="margin-bottom:6px"><span>Loại</span></div>' +
      '<div style="display:flex;gap:7px;flex-wrap:wrap;margin-bottom:12px">' +
      [['Teabreak', 'Tea break'], ['Event - Catering', 'Event'], ['Bánh thiết kế', 'Bánh thiết kế riêng'], ['Khác', 'Khác']].map(function (x) {
        return posChipNut('data-evloai="' + h(x[0]) + '"', (EV_ICON[x[0]] || '') + ' ' + h(x[1]), f.loai === x[0], false, '#0f766e');
      }).join('') + '</div>' +
      '<div style="display:flex;gap:8px"><div style="flex:1;min-width:0">' + evONhap('evNgay', 'Ngày giao', f.ngay, 'date') + '</div>' +
      '<div style="flex:1;min-width:0">' + evONhap('evGio', 'Giờ giao', f.gio, 'time') + '</div></div>' +
      '<div style="display:flex;gap:8px"><div style="flex:1;min-width:0">' + evONhap('evSoKhach', 'Số khách', f.so_khach, 'number', '', ' inputmode="numeric" min="0"') + '</div>' +
      '<div style="flex:1.4;min-width:0">' + evONhap('evGia', 'Giá gói (đ)', f.gia_tri, 'number', '', ' inputmode="numeric" min="0"') + '</div></div>' +
      evONhap('evDiaDiem', 'Địa điểm giao', f.dia_diem, '', '', ' placeholder="Địa chỉ, sảnh, tầng"') +
      '</div>';

    html += '<div class="sec">Khách</div><div class="card" style="padding:12px 14px">' +
      '<div class="hd-o" style="margin-bottom:6px"><span>Hồ sơ khách</span></div>' +
      '<div id="evChonKh" role="button" tabindex="0" data-phim="1" style="display:flex;align-items:center;gap:10px;min-height:48px;border:1.5px solid #d7dce5;border-radius:12px;padding:8px 12px;cursor:pointer;margin-bottom:10px">' +
      '<span style="font-size:22px">🏢</span><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(f.ten_hs || 'Chưa chọn hồ sơ khách') + '</div>' +
      '<div style="font-size:13px;color:#6b7280">' + (f.khach_hang ? 'Bấm để đổi' : 'Bấm để tìm theo tên, số điện thoại, mã số thuế. Khách mới thì ghi số điện thoại bên dưới, máy tự nối hoặc tạo hồ sơ khi lưu.') + '</div></div><span style="color:#98a2b3">›</span></div>' +
      /* v930 (anh Việt 21/12 trên canvas): khách công ty mới ghi mã số thuế, máy tra tên như ở xuất hoá đơn. */
      (f.khach_hang ? '' : evONhap('evMst', 'Mã số thuế (khách công ty)', f.mst, '', '<span id="evMstBao">Gõ đủ mã số thuế, máy tự tra tên công ty.</span>', ' data-khong-ngan="mã số thuế" inputmode="numeric" placeholder="10 số, hoặc 13 số với chi nhánh"') +
        evONhap('evTenCty', 'Tên công ty', f.ten_cty, '', '', ' placeholder="Máy điền khi tra được mã số thuế"')) +
      evONhap('evTenKh', 'Tên người liên hệ', f.ten_khach, '', '', ' placeholder="vd: chị Lan, phòng hành chính"') +
      evONhap('evSdt', 'Số điện thoại', f.sdt_khach, 'tel', '', ' inputmode="tel"') + '</div>';

    var coMa = [], rieng = [];
    f.mon.forEach(function (m, i) { (m.lam_rieng ? rieng : coMa).push(evDongMon(m, i)); });
    html += '<div class="sec">Chi tiết gói · bếp và kho thấy đúng như này</div><div class="card" style="padding:0;overflow:hidden">' +
      '<div style="padding:10px 13px 4px;font-size:13px;font-weight:700;color:#0f766e">Món có sẵn mã</div>' +
      (coMa.length ? coMa.join('') : '<div style="padding:4px 13px 8px;font-size:13px;color:#6b7280">Chưa có món nào. Bấm nút dưới để tìm theo tên.</div>') +
      '<div style="padding:8px 13px 12px"><button class="btn gh" id="evThemMa" style="margin:0;min-height:44px;border-style:dashed">+ Thêm món có mã (tìm tên, có ảnh)</button></div>' +
      '<div style="padding:10px 13px 4px;font-size:13px;font-weight:700;color:#92400e;border-top:1px solid #f1f5f9">Món làm riêng cho event (chưa có mã)</div>' +
      (rieng.length ? rieng.join('') : '<div style="padding:4px 13px 8px;font-size:13px;color:#6b7280">Món khách đặt riêng, bếp chưa có mã bán thì gõ tên ở đây.</div>') +
      '<div style="padding:8px 13px 12px"><button class="btn gh" id="evThemRieng" style="margin:0;min-height:44px;border-style:dashed">+ Thêm món làm riêng (gõ tên)</button></div></div>';

    /* v1019: in logo, thiệp là việc của Marketing: tích ở đây thì đơn mở việc Giao brief thiết kế. */
    html += '<div class="sec">In logo, thiệp</div><div class="card" style="padding:12px 14px">' +
      '<div style="display:flex;gap:7px;flex-wrap:wrap">' +
      posChipNut('data-evin="0"', 'Không in', !f.co_in, false, '#0f766e') + posChipNut('data-evin="1"', '🎨 Có in logo, thiệp', !!f.co_in, false, '#0f766e') + '</div>' +
      (f.co_in ? '<textarea class="nt" id="evNdIn" rows="3" placeholder="Chữ trên thiệp, logo công ty nào, in lên hộp hay thẻ cắm" style="width:100%;box-sizing:border-box;font-size:15px;margin-top:10px">' + h(f.noi_dung_in || '') + '</textarea>' +
        '<div style="font-size:13px;color:#6b7280;margin-top:6px;line-height:1.5">Marketing thấy việc Giao brief thiết kế ngay khi lưu đơn.</div>' : '') + '</div>';

    html += '<div class="sec">Ghi chú cho bếp</div><div class="card" style="padding:12px 14px">' +
      '<textarea class="nt" id="evGcBep" rows="3" placeholder="Dị ứng, giờ dùng, cách bày, dụng cụ đi kèm" style="width:100%;box-sizing:border-box;font-size:15px">' + h(f.ghi_chu_bep || '') + '</textarea></div>';

    var nhan = f.name ? ('Lưu bản ' + (Number(f.ban_so || 0) + 1)) : 'Lên đơn event';
    var b = frame(f.name ? (f.ma || 'Sửa đơn event') : 'Lên đơn event', html, { footer: '<button class="btn" id="evLuu">' + h(nhan) + '</button>' });
    var nb = document.getElementById('vgbBody');
    if (nb && cuon) nb.scrollTop = cuon;
    gan(b);
  }

  function gan(b) {
    var noi = function (id, k) {
      var o = document.getElementById(id);
      if (o) o.addEventListener('input', function () { f[k] = o.value; });
    };
    noi('evTen', 'ten'); noi('evNgay', 'ngay'); noi('evGio', 'gio'); noi('evSoKhach', 'so_khach'); noi('evGia', 'gia_tri');
    noi('evDiaDiem', 'dia_diem'); noi('evMst', 'mst'); noi('evTenCty', 'ten_cty'); noi('evTenKh', 'ten_khach'); noi('evSdt', 'sdt_khach'); noi('evGcBep', 'ghi_chu_bep'); noi('evNdIn', 'noi_dung_in');
    var oMst = document.getElementById('evMst');
    if (oMst) oMst.addEventListener('blur', function () { evTraMst(f); });
    var dong = function (cls, k, so) {
      Array.prototype.forEach.call(b.querySelectorAll(cls), function (o) {
        o.addEventListener('input', function () {
          var m = f.mon[+o.getAttribute('data-i')]; if (!m) return;
          m[k] = so ? (o.value === '' ? '' : parseFloat(o.value)) : o.value;
        });
      });
    };
    dong('.ev-sl', 'sl', 1); dong('.ev-ten', 'ten'); dong('.ev-dvt', 'dvt'); dong('.ev-gc', 'ghi_chu');
    Array.prototype.forEach.call(b.querySelectorAll('.ev-co'), function (o) {
      o.addEventListener('change', function () {
        var i = +o.getAttribute('data-i'), m = f.mon[i], v = parseFloat(String(o.value).replace(',', '.'));
        if (!m || !(v > 0 && v <= 100)) return toast('Cỡ khác ghi phần trăm từ 1 tới 100.', 4000);
        evDoiCo(m, Math.round(v * 10) / 1000); ve(); evTinh(m, i);
      });
    });

    b.onclick = function (e) {
      var l = e.target.closest('[data-evloai]');
      if (l) { f.loai = l.getAttribute('data-evloai'); return ve(); }
      var tru = e.target.closest('[data-evtru]'), cong = e.target.closest('[data-evcong]');
      if (tru || cong) {
        var i = +(tru || cong).getAttribute(tru ? 'data-evtru' : 'data-evcong'), m = f.mon[i];
        if (!m) return;
        var n = (Number(m.sl) || 0) + (tru ? -1 : 1);
        m.sl = Math.max(0, n);
        var o = b.querySelector('.ev-sl[data-i="' + i + '"]');
        if (o) o.value = m.sl;
        return;
      }
      var x = e.target.closest('[data-evxoa]');
      if (x) { f.mon.splice(+x.getAttribute('data-evxoa'), 1); return ve(); }
      var vi = e.target.closest('[data-evin]');
      if (vi) { f.co_in = vi.getAttribute('data-evin') === '1' ? 1 : 0; return ve(); }
      var lt = e.target.closest('[data-evlamtu]');
      if (lt) return evChonGoc(f, +lt.getAttribute('data-evlamtu'), ve);
      var bl = e.target.closest('[data-evbolamtu]');
      if (bl) { var mb = f.mon[+bl.getAttribute('data-evbolamtu')]; if (mb) { mb.mon_goc = ''; mb.ten_goc = ''; mb.ty_le = ''; mb.tinh = null; } return ve(); }
      var co = e.target.closest('[data-evco]');
      if (co) {
        var p = co.getAttribute('data-evco').split('|'), mc = f.mon[+p[0]];
        if (mc) { evDoiCo(mc, parseFloat(p[1])); ve(); evTinh(mc, +p[0]); }
        return;
      }
      var hp = e.target.closest('[data-evhop]');
      if (hp) return evChonHop(f, +hp.getAttribute('data-evhop'), ve);
      if (e.target.closest('#evChonKh')) return evChonKhach(f, ve);
      if (e.target.closest('#evThemMa')) return evChonMon(f, ve);
      if (e.target.closest('#evThemRieng')) {
        f.mon.push({ ma: '', ten: '', sl: Number(f.so_khach) || 1, dvt: 'phần', ghi_chu: '', lam_rieng: 1, anh: '' });
        ve();
        var ds = document.querySelectorAll('.ev-ten');
        if (ds.length) { try { ds[ds.length - 1].focus(); } catch (e2) { } }
      }
    };
    var lu = document.getElementById('evLuu');
    if (lu) lu.onclick = function () { evLuu(f); };
  }

  ve();
  f.mon.forEach(function (m, i) { if (m.mon_goc && !m.tinh) evTinh(m, i); });
}

/* Tra mã số thuế ra tên công ty (cùng nguồn với xuất hoá đơn). Chỉ điền ô Tên công ty khi còn trống. */
async function evTraMst(f) {
  var so = String(f.mst || '').replace(/[^0-9]/g, '');
  var bao = document.getElementById('evMstBao');
  if (!so) { if (bao) bao.textContent = 'Gõ đủ mã số thuế, máy tự tra tên công ty.'; return; }
  if (so.length !== 10 && so.length !== 12 && so.length !== 13) { if (bao) bao.textContent = 'Mã số thuế phải 10 số (công ty), 12 số (hộ kinh doanh) hoặc 13 số (chi nhánh).'; return; }
  if (bao) bao.textContent = 'Đang tra mã số thuế...';
  var kq = null;
  try { kq = await api('vagabond.api.tra_mst', { mst: so }); } catch (e) { kq = null; }
  if (String(f.mst || '').replace(/[^0-9]/g, '') !== so) return;
  var o = document.getElementById('evTenCty');
  /* Tên máy điền theo mã cũ (Sales chưa sửa tay) thì thay theo mã mới; tên Sales tự gõ thì giữ (Codex #918). */
  var tenCu = String(f.ten_cty || '').trim();
  var tenMay = !tenCu || (f.ten_tu_tra && tenCu === f.ten_tu_tra);
  if (kq && kq.ok) {
    if (tenMay) { f.ten_cty = kq.ten || ''; f.ten_tu_tra = f.ten_cty; if (o) o.value = f.ten_cty; }
    if (bao) bao.textContent = kq.nghi_thieu ? 'Tên tra về có thể thiếu, kiểm tra lại ô Tên công ty.' : 'Tra được: ' + (kq.ten || '');
  } else {
    if (tenMay && tenCu) { f.ten_cty = ''; f.ten_tu_tra = ''; if (o) o.value = ''; }
    if (bao) bao.textContent = 'Không tra được mã này, ghi tay tên công ty.';
  }
}

/* Bản gửi máy chủ, cùng dạng don_event._chuan đọc. THUẦN. */
function evBanGui(f) {
  return {
    ten: f.ten, loai: f.loai, ngay: f.ngay, gio: f.gio, so_khach: f.so_khach, dia_diem: f.dia_diem,
    gia_tri: f.gia_tri, ghi_chu_bep: f.ghi_chu_bep, khach_hang: f.khach_hang, ten_khach: f.ten_khach, sdt_khach: f.sdt_khach,
    mst: f.khach_hang ? '' : (f.mst || ''), ten_cty: f.khach_hang ? '' : (f.ten_cty || ''),
    co_in: f.co_in ? 1 : 0, noi_dung_in: f.co_in ? (f.noi_dung_in || '') : '',
    mon: (f.mon || []).map(function (m) {
      var r = { ma: m.lam_rieng ? '' : m.ma, ten: m.ten, sl: m.sl, dvt: m.dvt, ghi_chu: m.ghi_chu, lam_rieng: m.lam_rieng ? 1 : 0 };
      if (m.lam_rieng) { r.mon_goc = m.mon_goc || ''; r.ty_le = m.mon_goc ? m.ty_le : ''; r.hop = m.hop || ''; }
      return r;
    })
  };
}
/* Thiếu gì thì nói trước khi gửi (máy chủ vẫn kiểm lại). THUẦN. */
function evThieu(f) {
  var loi = [];
  if (!String(f.ten || '').trim()) loi.push('Tên event');
  if (!f.ngay) loi.push('Ngày giao');
  /* v930 (anh Việt 21/12 "phải map với thông tin khách trong hệ thống"): mọi đơn event gắn hồ sơ khách.
     Chưa chọn hồ sơ thì phải có số điện thoại để máy chủ nối khách có sẵn hoặc tạo mới. */
  if (!f.khach_hang && !String(f.sdt_khach || '').trim() && !String(f.mst || '').trim()) loi.push('Hồ sơ khách, mã số thuế hoặc số điện thoại');
  if (!(f.mon || []).length) loi.push('Ít nhất một món trong gói');
  if (f.co_in && !String(f.noi_dung_in || '').trim()) loi.push('Nội dung in logo, thiệp');
  (f.mon || []).forEach(function (m, i) {
    if (m.lam_rieng && !String(m.ten || '').trim() && !m.mon_goc) loi.push('Tên món làm riêng thứ ' + (i + 1));
    if (!(Number(m.sl) > 0)) loi.push('Số lượng ' + (m.ten || 'món thứ ' + (i + 1)));
  });
  return loi;
}

async function evLuu(f) {
  var thieu = evThieu(f);
  if (thieu.length) return toast('Còn thiếu: ' + thieu.join(', ') + '.', 7000);
  if (f.name && f.khoa_sua && !f.bep_truong) {
    var ok = await confirmSheet('Gửi bếp trưởng đồng ý?',
      'Còn dưới 24 giờ tới giờ giao. Bản đổi này chờ bếp trưởng bấm Đồng ý; bếp vẫn làm theo bản ' + f.ban_so + ' tới lúc đó.', 'Gửi bếp trưởng');
    if (!ok) return;
  }
  var toi = evDinh();
  busy(true);
  var r;
  try {
    r = await api('vagabond.don_event.luu', { du_lieu: JSON.stringify(evBanGui(f)), ten: f.name || null, ban_so: f.name ? f.ban_so : null });
  } catch (e) { busy(false); return toast(errMsg(e), 9000); }
  busy(false);
  EV.kq = null; EVB.kq = null;
  var conForm = evDinh() === toi;
  /* Form đang mở là form khác (người dùng rời đi rồi mở đơn khác trong lúc chờ): giữ nguyên form đó. */
  if (conForm || evF === f) evF = null;
  if (r.moi) toast('Đã lên đơn ' + r.ma + '. Bếp nhận tin Zalo.', 6000);
  else if (r.khong_doi) toast('Không có gì đổi so với bản ' + r.ban_so + '.', 5000);
  else if (r.cho_bep) toast('Đã gửi bếp trưởng bản xin đổi. Đơn giữ bản ' + r.ban_so + ' tới khi bếp trưởng đồng ý.', 7000);
  else toast('Đã lưu bản ' + r.ban_so + '. Bếp nhận tin phần đổi.', 6000);
  if (!conForm) return;
  if (r.moi) return go(function () { return scrEvXem(r.ten, f.cua); }, true);
  back();
}

function evChonKhach(f, ve) {
  var ds = [], tre = null;
  var k = hopKhung('Chọn hồ sơ khách',
    '<input class="tin" id="evKhTim" type="search" placeholder="Gõ tên công ty, mã khách, số điện thoại" style="width:100%;text-align:left;font-size:15px;padding:0 12px;min-height:44px;box-sizing:border-box;margin-bottom:10px">' +
    '<div id="evKhDs"></div>',
    '<button class="btn gh" data-evkhx style="flex:1;margin:0">Thôi</button>');
  var lst = k.box.querySelector('#evKhDs'), inp = k.box.querySelector('#evKhTim');
  var dong = function (ma, ten, phu, ic) {
    return '<div data-evkh="' + h(ma) + '" data-ten="' + h(ten) + '" role="button" tabindex="0" data-phim="1" style="display:flex;gap:10px;align-items:center;min-height:48px;padding:9px 12px;border-radius:12px;background:#f4f6f9;margin-bottom:8px;cursor:pointer">' +
      '<span style="font-size:20px">' + ic + '</span><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(ten) + '</div>' +
      (phu ? '<div style="font-size:13px;color:#6b7280">' + h(phu) + '</div>' : '') + '</div></div>';
  };
  var veDs = function (trangThai) {
    var dau = dong('', 'Khách mới, chưa có hồ sơ', 'Ghi tên, số điện thoại trên đơn; máy tự tạo hồ sơ khách khi lưu', '👤');
    if (trangThai === 'tai') { lst.innerHTML = dau + '<div class="emp" style="padding:14px"><div class="e2">Đang tìm...</div></div>'; return; }
    if (trangThai === 'loi') { lst.innerHTML = dau + '<div class="emp" style="padding:14px"><div class="e2">Chưa tìm được. Gõ lại để thử lần nữa.</div></div>'; return; }
    lst.innerHTML = dau + (ds.length ? ds.map(function (x) {
      return dong(x.name, x.customer_name || x.name, [x.name !== x.customer_name ? x.name : '', x.mobile_no].filter(Boolean).join(' · '), '🏢');
    }).join('') : '<div class="emp" style="padding:14px"><div class="e2">Không có khách nào khớp. Gõ ít chữ hơn, hoặc chọn Khách mới.</div></div>');
  };
  var tim = async function (q) {
    veDs('tai');
    try { ds = (await api('vagabond.don_event.tim_khach', { tim: q })) || []; veDs(); }
    catch (e) { ds = []; veDs('loi'); }
  };
  inp.oninput = function () { if (tre) clearTimeout(tre); var q = inp.value; tre = setTimeout(function () { tim(q); }, 350); };
  tim('');
  try { inp.focus(); } catch (e) { }
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  k.box.onclick = function (e) {
    if (e.target.closest('.x') || e.target.closest('[data-evkhx]')) return k.dong();
    var r = e.target.closest('[data-evkh]');
    if (!r) return;
    var ma = r.getAttribute('data-evkh'), ten = r.getAttribute('data-ten');
    var x = ds.filter(function (y) { return y.name === ma; })[0] || {};
    f.khach_hang = ma; f.ten_hs = ma ? ten : '';
    if (ma && !String(f.ten_khach || '').trim()) f.ten_khach = ten;
    if (ma && !String(f.sdt_khach || '').trim() && x.mobile_no) f.sdt_khach = x.mobile_no;
    k.dong(); ve();
  };
}

function evChonMon(f, ve, chon) {
  var ds = [], tre = null, them = 0;
  var k = hopKhung(chon ? 'Chọn bánh gốc' : 'Thêm món có mã',
    '<input class="tin" id="evMonTim" type="search" placeholder="Gõ tên món: croissant, su kem, tart" style="width:100%;text-align:left;font-size:15px;padding:0 12px;min-height:44px;box-sizing:border-box;margin-bottom:10px">' +
    '<div id="evMonDs"></div>',
    '<button class="btn" data-evmonx style="flex:1;margin:0">Xong</button>');
  var lst = k.box.querySelector('#evMonDs'), inp = k.box.querySelector('#evMonTim');
  var veDs = function (trangThai) {
    if (trangThai === 'tai') { lst.innerHTML = '<div class="emp" style="padding:14px"><div class="e2">Đang tìm món...</div></div>'; return; }
    if (trangThai === 'loi') { lst.innerHTML = '<div class="emp" style="padding:14px"><div class="e2">Chưa tìm được món. Gõ lại để thử lần nữa.</div></div>'; return; }
    lst.innerHTML = ds.length ? ds.map(function (x) {
      var da = f.mon.filter(function (m) { return !m.lam_rieng && m.ma === x.ma; }).length;
      return '<div data-evmon="' + h(x.ma) + '" role="button" tabindex="0" data-phim="1" style="display:flex;gap:10px;align-items:center;min-height:56px;padding:8px 10px;border-radius:12px;background:#f4f6f9;margin-bottom:8px;cursor:pointer">' +
        anhMon(x.anh) + '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ten) + '</div>' +
        '<div style="font-size:13px;color:#6b7280">' + h(x.nhom || '') + (x.gia ? ' · ' + evTien(x.gia) : '') + '</div></div>' +
        '<span style="font-size:13px;font-weight:700;color:#0f766e;white-space:nowrap">' + (chon ? 'Chọn' : da ? '✓ Đã có' : '+ Thêm') + '</span></div>';
    }).join('') : '<div class="emp" style="padding:14px"><div class="e2">Không có món đang bán nào khớp. Món bếp chưa có mã thì thêm ở mục Món làm riêng.</div></div>';
  };
  var tim = async function (q) {
    veDs('tai');
    try { ds = (await api('vagabond.don_event.tim_mon', { tim: q })) || []; veDs(); }
    catch (e) { ds = []; veDs('loi'); }
  };
  inp.oninput = function () { if (tre) clearTimeout(tre); var q = inp.value; tre = setTimeout(function () { tim(q); }, 350); };
  tim('');
  try { inp.focus(); } catch (e) { }
  var xong = function () { k.dong(); if (them) ve(); };
  k.ov.onclick = function (e) { if (e.target === k.ov) xong(); };
  k.box.onclick = function (e) {
    if (e.target.closest('.x') || e.target.closest('[data-evmonx]')) return xong();
    var r = e.target.closest('[data-evmon]');
    if (!r) return;
    var x = ds.filter(function (y) { return y.ma === r.getAttribute('data-evmon'); })[0];
    if (!x) return;
    if (chon) { k.dong(); return chon(x); }
    if (f.mon.some(function (m) { return !m.lam_rieng && m.ma === x.ma; })) return toast(x.ten + ' đã có trong gói: sửa số lượng ở dòng đó.', 4000);
    f.mon.push({ ma: x.ma, ten: x.ten, sl: Number(f.so_khach) || 1, dvt: '', ghi_chu: '', lam_rieng: 0, anh: x.anh || '' });
    them++;
    toast('Đã thêm ' + x.ten + '.', 2500);
    veDs();
  };
}

/* ------------------------------------------------------ chi tiết, lịch sử, bếp */

function evMonHtml(mon, doiTen) {
  doiTen = doiTen || {};
  if (!(mon || []).length) return '<div style="padding:12px 14px;font-size:13px;color:#6b7280">Chưa có món nào.</div>';
  return mon.map(function (m) {
    var vang = doiTen[m.ten];
    return '<div style="display:flex;gap:11px;align-items:center;padding:9px 13px;border-top:1px solid #f1f5f9;min-height:56px' + (vang ? ';background:#fffbeb' : '') + '">' +
      anhMon(m.anh) + '<div style="flex:1;min-width:0"><div style="font-size:14.5px;font-weight:700">' + h(m.ten) + '</div>' +
      '<div style="font-size:13px;color:#6b7280">' + evLamTuChu(m) + (m.ghi_chu ? ' · ' + h(m.ghi_chu) : '') + '</div></div>' +
      '<div style="font-size:16px;font-weight:700;white-space:nowrap">' + evSo(m.sl) + (m.dvt ? ' <span style="font-size:13px;font-weight:600;color:#6b7280">' + h(m.dvt) + '</span>' : '') + '</div></div>';
  }).join('');
}
/* v1019 (anh Việt 24/12: các bộ phận đồng bộ TRÊN APP, nhóm Zalo chỉ để báo). Khối Việc các bộ phận:
   mỗi bộ phận một dòng, chip trạng thái, nút của bộ phận đó chỉ hiện với người thuộc bộ phận. Khách
   đổi đúng phần bộ phận cần (hộp, cỡ, nội dung in, giá) thì máy mở lại việc của bộ phận đó. */
var EV_NUT_BP = { du_hang: 'Đủ hàng', da_dat: 'Đã đặt mua phần thiếu', da_kiem: 'Đã kiểm', da_sua_brief: 'Đã cập nhật brief',
  giao_brief: 'Giao brief thiết kế', mo_brief: 'Mở brief' };
var EV_ICON_BP = { bep: '🍳', thu_mua: '🛒', mkt: '🎨', ke_toan: '🧾' };
function evViecHtml(d) {
  var co = d.bo_phan || [];
  var dong = (d.viec || []).map(function (x) {
    var chip = x.xong ? ['Xong', 'xanh'] : x.mo_lai ? ['Mở lại', 'do'] : x.dang ? ['Đang làm', 'vang'] : ['Chờ làm', 'vang'];
    var phu = x.bp === 'ke_toan' && (d.hd_ten || d.hd_mst) ? 'Xuất hoá đơn: ' + h(d.hd_ten || '') + (d.hd_mst ? ' · MST ' + h(d.hd_mst) : ' · chưa có mã số thuế') : '';
    var nut = co.indexOf(x.bp) >= 0 ? (x.nut || []).map(function (k) {
      return '<button class="btn' + (k === 'mo_brief' ? ' gh' : '') + '" data-evbp="' + k + '"' + (k === 'mo_brief' ? ' data-ma="' + h(d.brief_in || '') + '"' : '') +
        ' style="flex:1;margin:0;min-height:44px;font-size:14px">' + h(EV_NUT_BP[k] || k) + '</button>';
    }).join('') : '';
    return '<div style="padding:11px 14px;border-top:1px solid #f1f5f9">' +
      '<div style="display:flex;gap:10px;align-items:center;justify-content:space-between">' +
      '<div style="display:flex;gap:10px;align-items:center;min-width:0"><span style="font-size:22px">' + (EV_ICON_BP[x.bp] || '') + '</span>' +
      '<div style="min-width:0"><div style="font-size:15px;font-weight:700">' + h(x.ten) + '</div>' +
      '<div style="font-size:13px;color:#6b7280;line-height:1.45">' + h(x.tt || '') + (x.nguoi && x.xong ? ' · ' + h(x.nguoi) + (x.luc ? ', ' + h(evLuc(x.luc)) : '') : '') + '</div>' +
      (phu ? '<div style="font-size:13px;color:#6b7280;line-height:1.45">' + phu + '</div>' : '') + '</div></div>' +
      evChipTt({ tt: [{ k: 'b', ten: chip[0], mau: chip[1] }] }, 'b') + '</div>' +
      (nut ? '<div style="display:flex;gap:8px;margin-top:9px">' + nut + '</div>' : '') + '</div>';
  }).join('');
  var html = '<div class="sec">Việc các bộ phận</div><div class="card" style="padding:0;overflow:hidden">' + dong +
    '<div style="padding:9px 14px;border-top:1px solid #f1f5f9;font-size:13px;color:#6b7280;line-height:1.5">Mỗi bộ phận thấy việc này trong Việc cần làm. Khách đổi phần nào thì máy mở lại việc của bộ phận đó.</div></div>';
  var nc = d.nhu_cau || [];
  if (nc.length) {
    /* 2b.17 (Codex #1012): khối chỉ để đọc. Món thiếu lên trước, ba dòng đầu, còn lại bấm mới mở. */
    var thieu = nc.filter(function (x) { return x.thieu; }), xep = thieu.concat(nc.filter(function (x) { return !x.thieu; }));
    var dongNc = function (x) {
      return '<div style="display:flex;gap:10px;align-items:center;padding:8px 13px;border-top:1px solid #f1f5f9;min-height:52px' + (x.thieu ? ';background:#fef2f2' : '') + '">' +
        anhMon(x.anh) + '<div style="flex:1;min-width:0"><div style="font-size:14px;font-weight:700">' + h(x.ten) + '</div>' +
        '<div style="font-size:13px;color:' + (x.thieu ? '#b3261e' : '#4b5563') + '">' + (x.loai === 'hop' ? 'Hộp · ' : '') + 'tồn ' + evSo(x.ton) + ' ' + h(x.dvt) + (x.thieu ? ' · thiếu ' + evSo(Math.round((x.can - x.ton) * 1000) / 1000) : '') + '</div></div>' +
        '<div style="font-size:15px;font-weight:700;white-space:nowrap">' + evSo(x.can) + ' <span style="font-size:13px;color:#4b5563">' + h(x.dvt) + '</span></div></div>';
    };
    var sau = xep.slice(3), thieuSau = sau.filter(function (x) { return x.thieu; }).length;
    html += '<div class="sec">Hộp và nguyên liệu đơn cần · ' + nc.length + ' món' + (thieu.length ? ', thiếu ' + thieu.length : ', đủ hàng') + '</div><div class="card" style="padding:0;overflow:hidden">' +
      xep.slice(0, 3).map(dongNc).join('') +
      (sau.length ? '<details data-evnc><summary style="min-height:44px;display:flex;align-items:center;padding:0 13px;border-top:1px solid #f1f5f9;font-size:14px;font-weight:600;color:#0B7C93;cursor:pointer;list-style:none">Xem thêm ' + sau.length + ' món' + (thieuSau ? ', ' + thieuSau + ' món thiếu' : '') + ' ▾</summary>' + sau.map(dongNc).join('') + '</details>' : '') +
      '<div style="padding:9px 13px;border-top:1px solid #f1f5f9;font-size:13px;color:#6b7280">Máy tính theo công thức bánh gốc.</div></div>';
  }
  return html;
}
/* v1019 (anh Việt 24/12: "làm luôn cả tiền", mọi cách trả). Khối Thanh toán nối ba đường có sẵn:
   Đề nghị thanh toán (phiếu thanh toán hợp đồng: QR mã đơn, tờ PDF gửi khách), Ghi khách đã trả
   (màn Nạp tiền trả trước: chuyển khoản, tiền mặt, quẹt thẻ; kế toán ghi sổ), và trả sau hoá đơn. */
function evTienHtml(d) {
  var t = d.tien || {};
  if (!t.gia_tri) return '';
  var chip = t.con <= 0 && !t.cho_ghi_so ? ['Đủ tiền', 'xanh'] : t.da_ghi_so || t.cho_ghi_so ? ['Còn phải thu', 'vang'] : t.tra_sau ? ['Trả sau hoá đơn', 'xam'] : ['Chưa thu', 'vang'];
  var o = function (nhan, so, mau) { return '<div><div class="s1" style="color:#4b5563">' + nhan + '</div><div class="s2"' + (mau ? ' style="color:' + mau + '"' : '') + '>' + money(so) + '</div></div>'; };
  var nut = function (k, chu, gh, ma) { return '<button class="btn' + (gh ? ' gh' : '') + '" data-evbp="' + k + '"' + (ma ? ' data-ma="' + h(ma) + '"' : '') + ' style="flex:1;margin:0;min-height:44px;font-size:14px">' + h(chu) + '</button>'; };
  var html = '<div class="sec">Thanh toán</div><div class="card" style="padding:0;overflow:hidden">' +
    '<div style="display:flex;justify-content:space-between;align-items:center;padding:11px 14px 0"><b style="font-size:15px">Giá gói ' + evTien(t.gia_tri) + '</b>' +
    evChipTt({ tt: [{ k: 't', ten: chip[0], mau: chip[1] }] }, 't') + '</div>' +
    '<div class="stk">' + o('Đã ghi sổ', t.da_ghi_so, '#0f766e') + o('Chờ kế toán', t.cho_ghi_so, '#92400e') + o('Còn phải thu', t.con, t.con ? '#b3261e' : '') + '</div>';
  (t.phieu || []).forEach(function (p) {
    html += '<div data-evbp="xem_phieu" data-ma="' + h(p.ma) + '" role="button" tabindex="0" data-phim="1" style="display:flex;gap:10px;align-items:center;justify-content:space-between;min-height:52px;padding:8px 14px;border-top:1px solid #f1f5f9;cursor:pointer">' +
      '<div><div style="font-size:14px;font-weight:700">Đề nghị thanh toán ' + evTien(p.so_tien) + '</div><div style="font-size:13px;color:#6b7280">' + h(p.ma) + ' · ' + h(dmy(p.ngay)) + ' · đã thu ' + evTien(p.da_thu) + ' · mở QR, PDF</div></div>' +
      evChipTt({ tt: [{ k: 'p', ten: p.tt, mau: p.xong ? 'xanh' : p.huy ? 'xam' : 'vang' }] }, 'p') + '</div>';
  });
  (t.nap || []).forEach(function (x) {
    html += '<div style="display:flex;gap:10px;align-items:center;justify-content:space-between;min-height:52px;padding:8px 14px;border-top:1px solid #f1f5f9">' +
      '<div style="min-width:0"><div style="font-size:14px;font-weight:700">' + h(x.cach || 'Khách trả') + ' ' + evTien(x.so_tien) + '</div><div style="font-size:13px;color:#6b7280">' + h(x.ma) + ' · ' + h(dmy(x.ngay)) + '</div></div>' +
      evChipTt({ tt: [{ k: 'n', ten: x.da_ghi ? 'Đã ghi sổ' : 'Chờ kế toán', mau: x.da_ghi ? 'xanh' : 'vang' }] }, 'n') + '</div>' +
      /* Nút Ghi sổ nằm dòng riêng dưới phiếu: chung hàng với chữ thì máy 390 px ép chữ thành cột hẹp. */
      (!x.da_ghi && d.ke_toan ? '<div style="padding:0 14px 10px"><button class="btn" data-evbp="ghi_so" data-ma="' + h(x.ma) + '" style="margin:0;min-height:44px;font-size:14px">Ghi sổ phiếu ' + evTien(x.so_tien) + '</button></div>' : '');
  });
  if (d.sua) {
    html += '<div style="display:flex;gap:8px;padding:10px 14px;border-top:1px solid #f1f5f9">' +
      nut('de_nghi', 'Đề nghị thanh toán (QR)', true) + (t.con > 0 ? nut('ghi_tra', 'Ghi khách đã trả') : '') + '</div>' +
      '<div style="padding:0 14px 10px">' + nut(t.tra_sau ? 'bo_tra_sau' : 'tra_sau', t.tra_sau ? 'Bỏ trả sau hoá đơn' : 'Khách công ty trả sau khi nhận hoá đơn', true) + '</div>';
  }
  html += '<div style="padding:9px 14px;border-top:1px solid #f1f5f9;font-size:13px;color:#6b7280;line-height:1.5">' +
    'Chuyển khoản theo QR: kế toán ghi ở Sao kê chưa có chứng từ, máy gợi ý đúng đơn theo mã ' + h(d.ma) + '. Tiền mặt, quẹt thẻ: bấm Ghi khách đã trả, kế toán ghi sổ.</div></div>';
  return html;
}

/* Brief in logo, thiệp điền sẵn từ đơn: Marketing chỉ chọn người làm. */
function evBriefSan(d) {
  var han = '';
  if (d.ngay) { var x = new Date(d.ngay + 'T00:00:00'); x.setDate(x.getDate() - 2); han = tcNgayISO(x); if (han < today()) han = today(); }
  var sl = (d.mon || []).reduce(function (a, m) { return a + (Number(m.sl) || 0); }, 0);
  return { loai: 'In ấn', ten: 'In logo, thiệp: ' + (d.ten || d.ma), muc_dich: 'Đơn event ' + d.ma + ' giao ' + dmy(d.ngay) + ', khách ' + (d.ten_khach || ''),
    chu_bat_buoc: d.noi_dung_in || '', chat_lieu: evSo(sl) + ' cái theo đơn', dung_cho: 'In cho đơn khách', don_khach: d.ma, han: han, tu_viec: 'ev:' + d.name + '@' + d.ban_so };
}

/* "Từ Bûche Noel, cỡ 1/3, hộp bûche nhỏ" cho chi tiết gói và thẻ bếp. THUẦN. */
function evLamTuChu(m) {
  if (!m.lam_rieng) return 'Có mã';
  if (!m.mon_goc) return 'Làm riêng, chưa có mã' + (m.ten_hop ? ' · hộp ' + h(m.ten_hop) : '');
  return 'Từ ' + h(m.ten_goc || '') + ', cỡ ' + h(m.co || evCoTen(m.ty_le)) + (m.ten_hop ? ', hộp ' + h(m.ten_hop) : '');
}

/* Tên món có nhắc trong các dòng đổi bếp chưa xem, để tô vàng. THUẦN. */
function evTenDoi(mon, doi) {
  var chu = (doi || []).map(function (x) { return (x.thay_doi || []).join('\n'); }).join('\n');
  var ra = {};
  /* Khớp trọn tên ('Món 1' không khớp nhầm 'Món 12'): dòng đổi luôn có tên rồi ' (' hoặc ':'. */
  (mon || []).forEach(function (m) {
    if (m.ten && (chu.indexOf(' ' + m.ten + ' (') >= 0 || chu.indexOf(' ' + m.ten + ':') >= 0)) ra[m.ten] = 1;
  });
  return ra;
}
/* 'Bản 3', 'Bản 3 (bếp trưởng đồng ý đổi sát giờ)', 'Bản 1 · Lên đơn'. THUẦN. */
function evNhanLs(x) {
  var v = String(x.viec || ''), dau = 'Lưu bản ' + x.ban;
  if (v.indexOf(dau) === 0) return ('Bản ' + x.ban + ' ' + v.slice(dau.length).trim()).trim();
  return 'Bản ' + x.ban + (v ? ' · ' + v : '');
}
function evDoiHtml(doi) {
  if (!(doi || []).length) return '';
  return '<div style="background:#fffbeb;border:1px solid #fde68a;border-radius:12px;padding:10px 12px;margin-top:8px;font-size:14px;line-height:1.6;color:#92400e">' +
    doi.map(function (x) { return '<b>Bản ' + x.ban + ' đổi:</b><br>' + x.thay_doi.map(h).join('<br>'); }).join('<br>') + '</div>';
}

async function scrEvXem(ten, cua) {
  if (cua !== 'viec' && qvChan(cua === 'EVSAP' ? 'EVSAP' : 'EVT')) return;
  var con = vgbManNay(scrEvXem);
  frame('Đơn event', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang mở đơn...</div></div>');
  var d;
  try { d = await api(cua === 'EVSAP' ? 'vagabond.don_event.chi_tiet_evsap' : cua === 'viec' ? 'vagabond.don_event.chi_tiet_viec' : 'vagabond.don_event.chi_tiet', { ten: ten }); }
  catch (e) { if (con()) evTaiLoi('Đơn event', e, function () { render(); }); return; }
  if (!con()) return;
  /* Trạng thái do máy chủ tính (don_event_thuan.tt_dong), màn không tự tính lại. */
  var kq = { tt: d.tt_ds || [] }, tt = d.tt;

  var html = '<div class="card" style="padding:13px 14px">' +
    '<div style="display:flex;justify-content:space-between;gap:8px;align-items:flex-start"><div style="min-width:0">' +
    '<div style="font-size:18px;font-weight:700;line-height:1.3">' + (EV_ICON[d.loai] || '') + ' ' + h(d.ten) + '</div>' +
    '<div style="font-size:13px;color:#6b7280;margin-top:3px">' + h(d.ma) + ' · ' + h(d.ten_loai || '') + ' · bản ' + d.ban_so + (d.sales ? ' · ' + h(d.sales) : '') + '</div></div>' +
    evChipTt(kq, tt) + '</div>' +
    '<div style="font-size:14px;line-height:1.75;margin-top:8px">' +
    (d.ten_khach ? '👤 ' + h(d.ten_khach) + (d.sdt_khach ? ' · ' + h(d.sdt_khach) : '') + '<br>' : '') +

    (d.dia_diem ? '📍 ' + h(d.dia_diem) + '<br>' : '') +
    '💰 Giá gói ' + evTien(d.gia_tri) + '</div>' + evChipTg(d) + '</div>';

  if (d.cho) {
    html += '<div class="sec">Xin đổi sát giờ, chờ bếp trưởng</div><div class="card" style="padding:12px 14px;background:#fef2f2">' +
      '<div style="font-size:14px;color:#991b1b;font-weight:600;line-height:1.5">Còn dưới 24 giờ tới giờ giao nên phần đổi dưới đây chưa vào đơn. Bếp trưởng đồng ý thì đơn mới đổi.</div>' +
      '<div style="font-size:13px;color:#6b7280;margin-top:4px">' + h(d.cho.ten_nguoi || '') + ' gửi lúc ' + h(evLuc(d.cho.luc)) + '</div>' +
      '<div style="font-size:14px;line-height:1.6;margin-top:6px">' + (d.cho.thay_doi || []).map(h).join('<br>') + '</div>' +
      (d.bep_truong ? '<div style="display:flex;gap:8px;margin-top:10px"><button class="btn gh" id="evKhongDY" style="flex:1;margin:0">Không đồng ý</button><button class="btn" id="evDongY" style="flex:1;margin:0">Đồng ý đổi</button></div>'
        : '<div style="font-size:13px;color:#92400e;margin-top:8px">Bếp trưởng bấm Đồng ý thì đơn mới đổi; tới lúc đó bếp làm theo bản ' + d.ban_so + '.</div>') + '</div>';
  }

  html += '<div class="sec">Chi tiết gói</div><div class="card" style="padding:0;overflow:hidden">' + evMonHtml(d.mon, evTenDoi(d.mon, d.doi_chua_xem)) + '</div>';
  if ((d.doi_chua_xem || []).length) html += evDoiHtml(d.doi_chua_xem);
  if (d.ghi_chu_bep) html += '<div class="sec">Ghi chú cho bếp</div><div class="card" style="padding:12px 14px;font-size:14px;line-height:1.6;white-space:pre-line">' + h(d.ghi_chu_bep) + '</div>';
  if (d.co_in) html += '<div class="sec">In logo, thiệp</div><div class="card" style="padding:12px 14px;font-size:14px;line-height:1.6;white-space:pre-line">' + h(d.noi_dung_in || '') + '</div>';
  if (!d.chi_doc && tt !== 'huy') html += evTienHtml(d) + evViecHtml(d);

  html += '<div class="sec">Khách đổi gì, khi nào</div><div class="card" style="padding:0;overflow:hidden">' +
    (d.lich_su || []).map(function (x) {
      var daXem = x.ban <= d.bep_xem_ban;
      /* Chip bếp xem chỉ cho dòng là một bản mới (don_event_thuan.VIEC_BAN_MOI) và dòng lên đơn. */
      var chip = x.viec === 'Lên đơn' ? evChipTt({ tt: [{ k: 'g', ten: daXem ? 'Bếp đã xem' : 'Bếp chưa xem', mau: daXem ? 'xanh' : 'vang' }] }, 'g')
        : String(x.viec || '').indexOf('Lưu bản') === 0 ? evChipTt({ tt: [{ k: 'x', ten: daXem ? 'Bếp đã xem' : 'Bếp chưa xem', mau: daXem ? 'xanh' : 'vang' }] }, 'x') : '';
      return '<div style="padding:10px 14px;border-top:1px solid #f1f5f9"><div style="display:flex;justify-content:space-between;gap:8px;align-items:center">' +
        '<b style="font-size:14px">' + h(evNhanLs(x)) + '</b>' + chip + '</div>' +
        '<div style="font-size:13px;color:#6b7280">' + h(evLuc(x.luc)) + (x.ten_nguoi ? ' · ' + h(x.ten_nguoi) : '') + '</div>' +
        ((x.thay_doi || []).length ? '<div style="font-size:14px;line-height:1.55;margin-top:3px">' + x.thay_doi.map(h).join('<br>') + '</div>' : '') + '</div>';
    }).join('') + '</div>';

  if (d.sua) html += '<button class="btn gh" id="evHuy" style="margin-top:14px;color:#b3261e;border-color:#fecaca">Huỷ đơn event</button>';

  var nut = [];
  if (d.bep && tt !== 'huy' && d.ban_so > d.bep_xem_ban) nut.push('<button class="btn' + (d.sua ? ' gh' : '') + '" id="evDaXem" style="flex:1;margin:0">Bếp đã xem bản ' + d.ban_so + '</button>');
  if (d.sua) nut.push('<button class="btn" id="evSua" style="flex:1;margin:0">Sửa, lưu bản ' + (d.ban_so + 1) + '</button>');
  else if (!d.chi_doc && tt !== 'huy') nut.push('<button class="btn gh" id="evXuat" style="flex:1;margin:0">Xuất cho event</button>');
  var b = frame(d.ma || 'Đơn event', html, nut.length ? { footer: '<div style="display:flex;gap:8px;width:100%">' + nut.join('') + '</div>' } : {});

  var gan = function (id, fn) { var o = document.getElementById(id); if (o) o.onclick = fn; };
  gan('evSua', function () { evMoSua(d.name, cua); });
  gan('evXuat', function () { go(function () { return scrTiecXem(d.name); }); });
  b.addEventListener('click', async function (e) {
    var n = e.target.closest('[data-evbp]');
    if (!n) return;
    var nut = n.getAttribute('data-evbp');
    if (nut === 'giao_brief') return brfMoi(evBriefSan(d));
    if (nut === 'de_nghi') { hdMuc = null; hdMucKhac = 0; return go(function () { return scrHdThuTien(d.name); }); }
    if (nut === 'xem_phieu') return go(function () { return scrHdPhieu(n.getAttribute('data-ma')); });
    if (nut === 'ghi_tra') {
      sdtNap = { khach: { ma: d.khach_hang, ten: d.ten_khach || d.khach_hang }, so_tien: (d.tien || {}).con || 0,
        don_ev: { ten: d.name, ma: d.ma }, ghi_chu: 'Đơn event ' + d.ma };
      return go(scrSoDuNap);
    }
    if (nut === 'tra_sau' || nut === 'bo_tra_sau') {
      busy(true);
      try { await api('vagabond.don_event.tra_sau', { ten: d.name, bat: nut === 'tra_sau' ? 1 : 0, ban_so: d.ban_so }); }
      catch (er) { busy(false); return toast(errMsg(er), 8000); }
      busy(false); return render();
    }
    if (nut === 'ghi_so') {
      if (!await xacNhan('Ghi sổ phiếu thu ' + n.getAttribute('data-ma') + '? Chỉ ghi khi đã thấy tiền về (sao kê, két, bill thẻ).')) return;
      busy(true);
      try { await api('vagabond.tra_truoc_khach.ghi_so_phieu_nap', { doctype: 'Payment Entry', name: n.getAttribute('data-ma') }); }
      catch (er) { busy(false); return toast(errMsg(er), 8000); }
      busy(false); toast('Đã ghi sổ, tiền cộng vào đơn.', 4000); return render();
    }
    if (nut === 'mo_brief') return go(function () { return scrBrfXem(n.getAttribute('data-ma')); });
    busy(true);
    try { await api('vagabond.don_event.bo_phan_bam', { ten: d.name, nut: nut, ban_so: d.ban_so }); }
    catch (er) { busy(false); return toast(errMsg(er), 8000); }
    busy(false);
    toast('Đã ghi: ' + n.textContent + '.', 4000);
    render();
  });
  gan('evDaXem', async function () {
    busy(true);
    try { await api('vagabond.don_event.bep_da_xem', { ten: d.name, ban: d.ban_so }); }
    catch (e) { busy(false); return toast(errMsg(e), 7000); }
    busy(false); EVB.kq = null; EV.kq = null;
    toast('Đã ghi bếp xem bản ' + d.ban_so + '.', 4000);
    render();
  });
  var duyet = async function (dongY) {
    if (!dongY && !await confirmSheet('Không đồng ý đổi?', 'Đơn giữ bản ' + d.ban_so + '. Báo Sales để Sales nói lại với khách.', 'Không đồng ý', true)) return;
    busy(true);
    try { await api('vagabond.don_event.bep_duyet_doi', { ten: d.name, dong_y: dongY ? 1 : 0, ban_cho: d.cho.ma_yc }); }
    catch (e) { busy(false); return toast(errMsg(e), 8000); }
    busy(false); EVB.kq = null; EV.kq = null;
    toast(dongY ? 'Đã đồng ý, đơn lên bản ' + (d.ban_so + 1) + '.' : 'Đã giữ bản ' + d.ban_so + '.', 5000);
    render();
  };
  gan('evDongY', function () { duyet(true); });
  gan('evKhongDY', function () { duyet(false); });
  gan('evHuy', async function () {
    var ly = await promptSheet('Huỷ đơn ' + d.ma + '?', 'Gõ lý do: khách huỷ, đổi ngày không làm được...');
    if (ly === null) return;
    if (!ly) return toast('Phải ghi lý do huỷ.', 5000);
    busy(true);
    try { await api('vagabond.don_event.huy', { ten: d.name, ly_do: ly }); }
    catch (e) { busy(false); return toast(errMsg(e), 8000); }
    busy(false); EV.kq = null; EVB.kq = null;
    toast('Đã huỷ đơn ' + d.ma + '. Bếp nhận tin.', 5000);
    render();
  });
}

/* ------------------------------------------------------ Event sắp tới (bếp) */

async function scrEventSapToi(chiVe) {
  if (qvChan('EVSAP')) return;
  if (EV_MO) {
    var mo = EV_MO; EV_MO = '';
    return go(function () { return scrEvXem(mo, 'EVSAP'); });
  }
  var con = vgbManNay(scrEventSapToi);
  if (!chiVe || !EVB.kq) {
    frame('Event sắp tới', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang tải event...</div></div>');
    var kq0;
    try { kq0 = await api('vagabond.don_event.danh_sach_evsap', {}); }
    catch (e) { if (con()) evTaiLoi('Event sắp tới', e, function () { render(); }); return; }
    if (!con()) return;
    EVB.kq = kq0;
  }
  var kq = EVB.kq || {}, homNay = kq.hom_nay || today();
  var rows = evXep((kq.rows || []).filter(function (r) { return evKhop(r, EVB, homNay); }), homNay);
  var cc = evCongCu(EVB, 'evb', homNay);
  var body = dsCongCu(cc);
  if (!(kq.rows || []).length) {
    body += '<div class="emp"><div class="e1">📅</div><div class="e2">Chưa có event nào. Sales lên đơn ở ô Đơn event trong Bán hàng thì event hiện ở đây, bếp nhận tin Zalo.</div></div>';
  } else if (!rows.length) {
    body += '<div class="emp"><div class="e1">🔎</div><div class="e2">Không có event nào khớp bộ lọc. Bấm "Mọi trạng thái", "Mọi loại", "Mọi ngày" để bỏ lọc.</div></div>';
  } else {
    body += '<div style="margin-top:10px">' + rows.map(function (r) { return evTheBep(r, kq); }).join('') + '</div>';
  }
  var b = frame('Event sắp tới', body);
  dsCongCuNoi(b, cc, evDoiLoc(EVB, function () { scrEventSapToi(1); }));
  b.addEventListener('click', function (e) {
    var x = e.target.closest('[data-evxem]');
    if (x) { var n = x.getAttribute('data-evxem'); return go(function () { return scrEvXem(n, 'EVSAP'); }); }
    var u = e.target.closest('[data-evxuat]');
    if (u) { var m = u.getAttribute('data-evxuat'); return go(function () { return scrTiecXem(m); }); }
  });
}

/* Thẻ trên danh sách chỉ tóm tắt (Codex #913, luật màn: không bung khối chỉ đọc dài):
   tối đa EV_THE_MON món và EV_THE_DOI dòng đổi, phần còn lại ghi số và mở ở Xem chi tiết. */
var EV_THE_MON = 4, EV_THE_DOI = 3;
function evTheMon(mon, doi) {
  mon = mon || [];
  var vang = evTenDoi(mon, doi);
  /* Món khách vừa đổi lên trước để không bị cắt mất. */
  var xep = mon.filter(function (m) { return vang[m.ten]; }).concat(mon.filter(function (m) { return !vang[m.ten]; }));
  var hien = xep.slice(0, EV_THE_MON), con = xep.length - hien.length;
  return '<div style="font-size:14px;line-height:1.75;margin-top:8px">' + hien.map(function (m) {
    return h(m.ten) + ' <b' + (vang[m.ten] ? ' style="background:#fde68a;padding:0 4px;border-radius:4px"' : '') + '>' + evSo(m.sl) + '</b>' +
      (m.mon_goc ? ' <span style="color:#6b7280;font-size:13px">(từ ' + h(m.ten_goc || '') + (m.ten_hop ? ', hộp' : '') + ')</span>' : '');
  }).join(' · ') + (con > 0 ? ' <span style="color:#6b7280">và ' + con + ' món nữa</span>' : '') + '</div>';
}
function evDoiGon(doi) {
  if (!(doi || []).length) return '';
  var dong = [];
  doi.forEach(function (x) { (x.thay_doi || []).forEach(function (c) { dong.push(c); }); });
  var hien = dong.slice(0, EV_THE_DOI), con = dong.length - hien.length;
  return '<div style="background:#fffbeb;border:1px solid #fde68a;border-radius:12px;padding:10px 12px;margin-top:8px;font-size:14px;line-height:1.6;color:#92400e">' +
    '<b>' + (doi.length > 1 ? doi.length + ' bản chưa xem, mới nhất bản ' + doi[0].ban : 'Bản ' + doi[0].ban + ' đổi') + ':</b><br>' +
    hien.map(h).join('<br>') + (con > 0 ? '<br>và ' + con + ' thay đổi nữa, bấm Xem chi tiết' : '') + '</div>';
}

function evTheBep(r, kq) {
  var doi = r.doi_chua_xem || [];
  var chip = r.tt === 'bep_chua_xem' && doi.length ? evChipTt(kq, r.tt, 'Đổi bản ' + r.ban_so) : evChipTt(kq, r.tt);
  return '<div class="card" style="padding:12px 14px;margin-bottom:10px">' +
    '<div style="display:flex;justify-content:space-between;gap:8px;align-items:flex-start"><div style="display:flex;gap:10px;min-width:0">' + anhMon(r.anh) +
    '<div style="min-width:0"><div style="font-size:15px;font-weight:700;line-height:1.35">' + (EV_ICON[r.loai] || '') + ' ' + h(r.ten) + '</div>' +
    '<div style="font-size:13px;color:#6b7280;line-height:1.45">' + h(r.ma) + '</div></div></div>' + chip + '</div>' + evChipTg(r) +
    evTheMon(r.mon, doi) + evDoiGon(doi) +
    '<div style="display:flex;gap:8px;margin-top:10px"><button class="btn gh" data-evxem="' + h(r.name) + '" style="flex:1;margin:0">Xem chi tiết</button>' +
    (!r.chi_doc && r.tt !== 'huy' ? '<button class="btn" data-evxuat="' + h(r.name) + '" style="flex:1;margin:0">Xuất cho event</button>' : '') + '</div></div>';
}
