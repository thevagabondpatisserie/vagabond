/* ---------- 70. Gom yêu cầu mua thành đơn mua (v646) ----------

   Anh Việt 09/11/2026: "Tổng hợp từ mấy cái đơn yêu cầu mua hàng của các bộ
   phận gửi lên ấy. Rồi staff thu mua vào chỉ việc sửa số rồi chốt."

   Máy chủ (vagabond/gom_mua.py) gom mọi dòng yêu cầu mua đã gửi mà chưa ai
   duyệt, chia theo nhà cung cấp mặc định, cộng theo món. Số mua điền sẵn bằng
   tổng số xin (số ĐẶT, điền sẵn được), thu mua sửa rồi bấm Chốt cho từng nhà
   cung cấp. Máy chủ đọc lại các dòng lúc chốt, ghi phần duyệt lên từng phiếu
   xin và lập đơn mua; màn này chỉ gửi mã món và số mua.

   Tiền tố gm = gom mua. */

var GM = { d: null, sua: {}, mo: {}, tim: '', loc: '', hang: {}, dan: {}, dvm: {}, trung: {} };
/* Bản nháp tự lưu (Codex 549): số thu mua đã sửa nằm ở GM.sua và được phần 48
   lưu trên máy. Mở lại từ bản nháp thì 48 đặt vào đây, màn ghép ngay sau khi
   đọc danh sách (phần sau 48 không móc sdGhep). */
var gmKhoiPhuc = null, gmKhoiPhucHang = null, gmKhoiPhucDan = null, gmKhoiPhucDvm = null, gmKhoiPhucTrung = null;

/* THUẦN: giữ số đã sửa của những món còn trên màn. Món vừa chốt, vừa có người
   duyệt hay ô gõ hỏng (null) thì bỏ. */
function gmGiuSua(sua, d) {
  var co = {}, ra = {};
  ((d && d.nhom) || []).forEach(function (g) { (g.mon || []).forEach(function (m) { co[m.ma] = 1; }); });
  Object.keys(sua || {}).forEach(function (k) { if (co[k] && sua[k] != null) ra[k] = sua[k]; });
  return ra;
}

/* THUẦN: sau lần chốt `a` (tham số gửi máy chủ) còn bao nhiêu món đã sửa ở
   nhóm khác. Còn thì bản nháp chưa xong, chốt một nhóm không được xoá nó. */
function gmConSuaKhac(a) {
  var chot = {};
  try { JSON.parse((a && a.dong) || '[]').forEach(function (x) { chot[x.ma] = 1; }); } catch (e) { }
  var sua = gmGiuSua(GM.sua, GM.d), hang = gmGiuSua(GM.hang, GM.d), dan = gmGiuSua(GM.dan, GM.d);
  Object.keys(hang).concat(Object.keys(dan)).forEach(function (k) { sua[k] = 1; });
  return Object.keys(sua).filter(function (k) { return !chot[k]; }).length;
}

/* THUẦN: số mua đang hiện của một món (đã gõ thì theo số gõ, chưa thì số máy). */
function gmSoMua(m) {
  var k = m.ma;
  return GM.sua[k] != null ? GM.sua[k] : m.mua;
}

/* v991 (anh Việt 23/12/2026): một mã, nhiều hãng. m.hang là các tên hàng nhà cung
   cấp máy chủ gửi về (ten_hang_ncc.py), m.hang_chon là tên điền sẵn theo lần mua
   gần nhất. GM.hang[mã] chỉ có khi thu mua đổi: { chinh: {ten, ncc, gia}, them: [{ten, ncc, sl, gia}] };
   chinh.khong là chọn Không ghi tên hàng, gia là giá sửa tay theo một đơn vị kho.
   v1202: một tên có nhiều nhãn hiệu thì máy chủ gửi mỗi nhãn hiệu một lựa chọn kèm `hieu`; hàng chưa có hoá đơn thì
   `ten` trống, `moi` là ba ô Thu mua ghi { nhãn: chữ }. */
function gmTimHang(m, x) {
  if (!x) return null;
  if (x.moi) return gmHangMoi(m, x);
  var ds = (m.hang || []).filter(function (o) { return !o.moi && o.ten === x.ten && o.ncc === x.ncc; });
  return ds.length < 2 ? ds[0] || null : ds.filter(function (o) { return (o.hieu || '') === (x.hieu || ''); })[0] || null;
}
/* THUẦN: hàng chưa có hoá đơn thành một lựa chọn như mọi tên hàng; đã đặt trước đây thì dùng đúng lựa chọn máy chủ gửi về. */
function gmHangMoi(m, x) {
  var dd = sgChuBo(x.moi);
  return (m.hang || []).filter(function (o) { return o.moi && o.ncc === x.ncc && o.dd === dd; })[0] ||
    { ten: '', moi: 1, ncc: x.ncc || '', ten_ncc: x.ten_ncc || '', dd: dd, gia: 0, dvt: '', he_so: 0, ngay: '' };
}
/* THUẦN: phần nhớ của một lựa chọn trong GM.hang, và chữ gọi nó trên màn. */
function gmGhiHang(o) {
  var x = { ten: o.ten, ncc: o.ncc };
  if (o.moi) { x.moi = sgBo(o.dd); x.ten_ncc = o.ten_ncc; } else if (o.hieu != null) x.hieu = o.hieu;
  return x;
}
function gmTenHang(o) { return o.ten || sgBo(o.dd)['Nhãn hiệu'] + ' (chưa có hoá đơn)'; }

/* THUẦN: các phần của một món đang hiện, [{ o: tên hàng hoặc null, sl }]. Phần đầu
   nhận số mua trừ đi các hãng mua thêm, nên thu mua chỉ gõ số của hãng thêm. */
function gmPhan(m) {
  var g = GM.hang[m.ma] || {}, tong = gmSoMua(m);
  var c = g.chinh || {}, thay = gmTimHang(m, g.chinh);
  var chinh = thay || (!c.khong && m.hang_chon >= 0 ? (m.hang || [])[m.hang_chon] : null) || null;
  /* Giá sửa tay chỉ theo đúng tên hàng lúc sửa: tên đó không còn thì bỏ giá. */
  var gia = c.gia != null && (thay || (!c.ten && !chinh)) ? c.gia : null;
  var them = (g.them || []).map(function (x) { return { o: gmTimHang(m, x), sl: x.sl, gia: x.gia == null ? null : x.gia }; }).filter(function (x) { return x.o; });
  var con = them.reduce(function (t, x) { return t - (x.sl == null ? NaN : Number(x.sl)); }, tong == null ? NaN : Number(tong));
  return [{ o: chinh, sl: them.length ? Math.round(con * 1e6) / 1e6 : tong, gia: gia, khong: c.khong && !chinh ? 1 : 0 }].concat(them);
}

/* THUẦN: giá một đơn vị kho của một phần, và đơn vị để hiện, để gõ giá đó. */
function gmGiaPhan(m, p) { return Number(p.gia != null ? p.gia : p.o ? p.o.gia : m.gia) || 0; }
function gmDvGia(m, o) { return o && o.dvt && o.he_so ? o : m.dv_gia && m.dv_gia.he_so > 0 ? m.dv_gia : { dvt: m.dvt, he_so: 1 }; }

/* THUẦN: dòng gửi lên khi chốt một nhóm. Mua hai hãng là hai dòng cùng mã. Lời dặn đang hiện là
   của nhà cung cấp của nhóm: hàng mua của nhà khác mà chưa sửa thì để máy chủ điền theo nhà đó. */
function gmDongChot(nhom) {
  return (nhom.mon || []).reduce(function (ra, m) {
    return ra.concat(gmPhan(m).map(function (p) {
      var x = !p.o ? { ma: m.ma, sl: p.sl } : p.o.moi ? { ma: m.ma, sl: p.sl, ncc: p.o.ncc, moi: sgBo(p.o.dd) } : { ma: m.ma, sl: p.sl, ten: p.o.ten, ncc: p.o.ncc };
      if (p.o && !p.o.moi && p.o.hieu != null) x.hieu = p.o.hieu;
      if (p.gia != null) x.gia = p.gia;
      if (p.khong) x.khong_ten = 1;
      if (GM.dan[m.ma] || (GM.d && GM.d.bao_bi && nhom.ncc && (x.ncc || nhom.ncc) === nhom.ncc)) { var d = gmDan(m); x.dan = d.dan; x.giao = d.giao; }
      /* v1143: đã bấm tính lại đơn vị thì máy chủ chia theo số đúng của từng phiếu. Gửi kèm quy cách
         đang xem: món vừa đổi quy cách thì máy chủ báo tải lại (Codex PR 1145). */
      if ((GM.dvm || {})[m.ma] && m.don_vi_nho) x.theo_dvt = { dvt: m.don_vi_nho.dvt, he_so: m.don_vi_nho.he_so };
      return x;
    }));
  }, []);
}

/* THUẦN: số chờ mua của từng dòng phiếu xin đang hiện. Máy chủ so lại lúc bấm: người khác vừa đặt
   mua thì báo tải lại, không mua chồng (gom_mua.dung_man). */
function gmChoMua(mon, dong) {
  return (mon || []).reduce(function (ra, m) {
    (m.phieu || []).forEach(function (p) { if (p.dong && (!dong || p.dong === dong)) ra[p.dong] = p.xin; });
    return ra;
  }, {});
}

/* THUẦN: các kho được chia hàng theo số mua đang hiện. Mỗi kho máy chủ lập một đơn mua riêng.
   Chia như `chia_so` ở gom_mua.py: phiếu trước lấy đủ số xin, phiếu cuối nhận hết phần còn lại. */
function gmCacKho(nhom) {
  var ra = [];
  (nhom.mon || []).forEach(function (m) {
    var con = Number(gmSoMua(m)) || 0, cac = m.phieu || [], lai = (GM.dvm || {})[m.ma] && m.don_vi_nho;
    cac.forEach(function (p, i) {
      var lay = i === cac.length - 1 ? con : Math.min(Number(lai && p.dung != null ? p.dung : p.xin) || 0, con);
      con = Math.round((con - lay) * 1e6) / 1e6;
      if (lay > 0 && p.kho && ra.indexOf(p.kho) < 0) ra.push(p.kho);
    });
  });
  return ra.sort();
}

/* THUẦN: tiền của một món theo số và hãng đang hiện. */
function gmTienMon(m) {
  return gmPhan(m).reduce(function (t, p) { return t + (Number(p.sl) || 0) * gmGiaPhan(m, p); }, 0);
}

/* THUẦN: tiền tạm tính của nhóm theo số đang hiện (giá lần mua gần nhất). */
function gmTien(nhom) {
  return Math.round((nhom.mon || []).reduce(function (t, m) { return t + gmTienMon(m); }, 0));
}

/* v650 (anh Việt 12/11/2026): màn cũ trơ trụi, tên nhà cung cấp dài đẩy nút
   Chốt tràn ngang, cả trang trượt sang phải. Nay mỗi món có dải chip trạng
   thái (cần ngày nào, Kho tổng còn bao nhiêu, đang chờ về, thuế, đã sửa số),
   đầu màn có dải tiến độ và chip lọc, nút Chốt nằm riêng một hàng. */

/* THUẦN: ngày cách hôm nay bao nhiêu (âm là đã qua). Chuỗi YYYY-MM-DD. */
function gmCachNgay(ngay, homNay) {
  if (!ngay || !homNay) return null;
  var a = Date.UTC(+ngay.slice(0, 4), +ngay.slice(5, 7) - 1, +ngay.slice(8, 10));
  var b = Date.UTC(+homNay.slice(0, 4), +homNay.slice(5, 7) - 1, +homNay.slice(8, 10));
  return Math.round((a - b) / 86400000);
}

/* THUẦN: món cần gấp (cần hôm nay, ngày mai, hay đã quá ngày cần). */
function gmGap(m, homNay) {
  var c = gmCachNgay(m.ngay_can, homNay);
  return c != null && c <= 1;
}

/* THUẦN: Kho tổng đủ cho phần bộ phận xin, không có phần hệ thống soạn để trữ. */
function gmDuTon(m) {
  var ton = Number(m.ton) || 0;
  return ton > 0 && ton + 0.0001 >= (Number(m.xin) || 0) && !(m.phieu || []).some(function (p) { return p.may; });
}

/* THUẦN: các chip của một món, theo thứ tự đọc. c là màu của lớp .st:
   r đỏ có việc gấp, w vàng cần để ý, g xanh ổn, b xanh dương thông tin, n xám. */
function gmChipMon(m, homNay, daSua) {
  var ra = [];
  var c = gmCachNgay(m.ngay_can, homNay);
  if (c != null) {
    ra.push(c < 0 ? { t: 'Quá ngày cần ' + dmy(m.ngay_can).slice(0, 5), c: 'r' }
      : c === 0 ? { t: 'Cần hôm nay', c: 'r' }
        : c === 1 ? { t: 'Cần ngày mai', c: 'w' }
          : { t: 'Cần ' + dmy(m.ngay_can).slice(0, 5), c: 'n' });
  }
  /* v1013: bao bì phải đặt in trước, và nhà cung cấp có số đặt ít nhất. Chỉ nhắc. */
  var han = gmHanDat(m), conHan = han ? gmCachNgay(han, homNay) : null, mua = Number(gmSoMua(m)) || 0;
  if (conHan != null) ra.push({ t: (conHan < 0 ? 'Trễ hạn đặt ' : 'Đặt trước ') + dmy(han).slice(0, 5), c: conHan < 0 ? 'r' : conHan <= 3 ? 'w' : 'n' });
  if (m.it_nhat && mua > 0 && mua < m.it_nhat - 0.0001) ra.push({ t: 'Ít nhất ' + kl(m.it_nhat, m.dvt), c: 'w' });
  /* 30/12/2026: món nào cũng có số nên đặt, chung cho mọi chỗ đặt (nen_dat.py). Chỉ nhắc. */
  if (m.nen_dat && m.nen_dat.chua_biet === 2) ra.push({ t: 'Chưa có dự bán', c: 'w' });
  var ton = Number(m.ton) || 0, xin = Number(m.xin) || 0;
  /* Đã có số nên đặt thì câu dưới tính hàng ở mọi kho rồi, không nhắc riêng Kho tổng. */
  if (!m.nen_dat || m.nen_dat.chua_biet) ra.push(ton <= 0 ? { t: 'Kho tổng hết', c: 'n' }
    : ton + 0.0001 >= xin ? { t: 'Kho tổng đủ ' + kl(ton, m.dvt), c: 'g' }
      : { t: 'Kho tổng còn ' + kl(ton, m.dvt), c: m.nen_dat && m.nen_dat.chua_biet !== 3 ? 'n' : 'w' });
  if ((Number(m.cho_ve) || 0) > 0) ra.push({ t: 'Đang chờ về ' + kl(m.cho_ve, m.dvt), c: 'w' });
  /* v930: còn đơn cũ quá hẹn chưa giao thì chưa chốt được món này (don_mua_cho.py). */
  if ((m.don_qua_hen || []).length) ra.push({ t: 'Đơn cũ quá hẹn', c: 'r' });
  ra.push(m.thue == null ? { t: 'Món chưa khai VAT', c: 'w' } : { t: 'VAT ' + num(m.thue) + '%', c: 'b' });
  if (gmConTrung(m)) ra.push({ t: 'Xin hai lần', c: 'w' });
  if (gmDuTon(m)) ra.push({ t: 'Nên cấp từ kho', c: 'g' });
  /* 26/12/2026: phiếu máy soạn vì kế hoạch hôm nay thiếu mà Kho tổng đã hết (ton_toi_thieu.BO_PHAN_KE_HOACH). */
  if ((m.phieu || []).some(function (p) { return p.may && p.bo_phan === 'Hệ thống, kế hoạch sản xuất'; })) ra.push({ t: 'Kế hoạch thiếu', c: 'r' });
  else if ((m.phieu || []).every(function (p) { return p.may; })) ra.push({ t: 'Dưới tồn tối thiểu', c: 'b' });
  if (daSua) ra.push({ t: 'Đã sửa số mua', c: 'b' });
  return ra;
}

/* THUẦN: món có hợp chip lọc đang chọn không. */
function gmHopLoc(m, g, loc, homNay) {
  if (locLaNhieu(loc)) return locQua(loc, function (k) { return gmHopLoc(m, g, k, homNay); });
  if (loc === 'gap') return gmGap(m, homNay);
  if (loc === 'cu') return (m.don_qua_hen || []).length > 0;
  if (loc === 'kho') return (Number(m.ton) || 0) > 0;
  if (loc === 'ncc') return !g.ncc;
  if (loc === 'trung') return (m.trung || []).length > 0;
  if (loc === 'sua') return GM.sua[m.ma] != null && Math.abs((Number(GM.sua[m.ma]) || 0) - m.xin) > 0.0001;
  return true;
}

/* THUẦN: tiền thuế tạm tính của nhóm theo số đang hiện. */
function gmThue(nhom) {
  return Math.round((nhom.mon || []).reduce(function (t, m) {
    return t + gmTienMon(m) * (Number(m.thue) || 0) / 100;
  }, 0));
}

/* Chip chữ 13 điểm (AGENTS.md mục 13, Codex #553). */
function gmStChip(x) {
  return '<span class="st ' + x.c + '" style="font-size:13px;padding:4px 9px">' + h(x.t) + '</span>';
}

/* Mô tả ngắn của một tên hàng: quy cách, giá, nhà cung cấp, ngày mua. */
function gmMoTaHang(m, o, gia) {
  return [o.dvt && o.he_so ? '1 ' + o.dvt + ' = ' + kl(o.he_so, m.dvt) : '',
    gia != null ? 'giá sửa ' + gmChuGia(m, o, gia) : o.gia ? money(o.he_so && o.dvt ? o.gia * o.he_so : o.gia) + ' đ/' + (o.he_so && o.dvt ? o.dvt : m.dvt) : 'chưa có giá mua',
    o.ngay ? (o.moi ? 'đặt ' : 'mua ') + dmy(o.ngay) : 'chưa mua lần nào'].filter(Boolean).join(' · ');
}

/* THUẦN: giá một đơn vị kho đổi ra đơn vị mua, kèm chữ: "2.000.000 đ/Kg". */
function gmChuGia(m, o, gia) { var u = gmDvGia(m, o); return money(gia * u.he_so) + ' đ/' + u.dvt; }
function gmNutGia(m, i, o) {
  return '<button type="button" data-gmgia="' + h(m.ma) + '" data-gmphan="' + i + '" style="min-height:44px;border:0;background:none;color:#0B7C93;font-size:13.5px;font-weight:700;padding:0 14px 0 0">' + (m.dd_sua ? 'Sửa giá, nhãn hiệu' : m.qc != null ? 'Sửa giá, quy cách' : 'Sửa giá') + '</button>';
}
/* Nhắc khi tên hàng ghi hạng khác hạng của món (ten_hang_ncc.khac_hang), không chặn. */
function gmNhacHang(m, p) {
  var chu = '', ten = (m.hang || []).filter(function (o) { return o.khac_hang; })[0];
  if (p.o) chu = p.o.khac_hang ? 'Tên này ghi hạng khác với món, kiểm lại trước khi đặt' : '';
  else if (ten && !p.khong) chu = 'Lần trước mua ' + ten.ten + ', ghi hạng khác với món này nên máy không điền.' + (gmGiaPhan(m, p) ? '' : ' Bấm Sửa giá để điền giá đúng.');
  return chu && '<div style="font-size:13px;line-height:1.5;color:#b45309;font-weight:400">' + h(chu) + '</div>';
}

/* v1183: Nhãn hiệu, Xuất xứ, Quy cách sẽ in trên đơn. Tên gốc đã hiện ngay trên nên không nhắc lại. */
function gmDacDiem(o) {
  var ds = ddhDoc(o.dd).filter(function (x) { return x[0] !== 'Tên hàng'; });
  return ds.length ? '<div style="font-size:13px;line-height:1.5;color:#1f2937">' + ds.map(function (x) { return (x[0] ? x[0] + ': ' : '') + h(x[1]); }).join('<br>') + '</div>' : '';
}
/* Bao bì: quy cách nằm ở mã hàng, chung cho mọi nhà cung cấp. */
function gmQuyCach(m) { return m.qc ? '<div style="font-size:13px;line-height:1.5;color:#1f2937;word-break:break-word">Quy cách: ' + h(m.qc) + '</div>' : ''; }
/* v991: khối tên hàng dưới mỗi món. Không có tên nào thì chỉ có nút Sửa giá; có tên thì luôn đổi được,
   kể cả đổi về Không ghi tên hàng; từ hai tên mới có nút mua thêm hãng khác. */
function gmKhoiHang(m, nccNhom) {
  var ds = m.hang || [], chot = hdmDong(m) + gmQuyCach(m);
  if (!ds.length && !gmPhan(m)[0].o) return '<div style="padding:0 14px 4px 14px">' + chot + gmNutGia(m, 0) + gmNutDan(m) + '</div>';
  var phan = gmPhan(m), tach = phan.length > 1;
  /* Tách hãng thì số mua xuống hàng dưới, tên hàng được cả bề ngang (máy 390 px). */
  var kieu = 'flex:1 1 100%;min-width:0;text-align:left;font-size:13.5px;line-height:1.45;color:#1f2937;';
  return '<div style="padding:0 14px 10px 14px">' + chot + phan.map(function (p, i) {
    var chu = p.o ? '<b style="word-break:break-word">' + h(gmTenHang(p.o)) + '</b><div style="font-size:13px;color:#5a6070">' + h(gmMoTaHang(m, p.o, p.gia)) +
      (p.o.ncc && p.o.ncc !== nccNhom ? ' · <b>đơn riêng cho ' + h(p.o.ten_ncc) + '</b>' : '') + '</div>' + gmDacDiem(p.o) +
      (p.o.da_chot === false ? '<div style="font-size:13px;color:#b45309">Chưa thấy ghi hãng được mua, kiểm lại trước khi đặt</div>' : '') + gmNhacHang(m, p) :
      '<b>' + (p.khong ? 'Không ghi tên hàng' : 'Chưa chọn tên hàng') + '</b><div style="font-size:13px;color:#5a6070">' +
        (gmGiaPhan(m, p) ? (p.gia != null ? 'giá sửa ' : 'giá lần trước ') + h(gmChuGia(m, null, gmGiaPhan(m, p))) : 'chưa có giá mua') + '</div>' + gmNhacHang(m, p);
    return '<div style="display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center;margin-top:8px">' +
      '<button type="button" data-gmhang="' + h(m.ma) + '" data-gmphan="' + i + '" style="' + kieu +
        'display:flex;gap:8px;min-height:44px;background:#f2f7f8;border:1px solid #d6e6ea;border-radius:10px;padding:7px 10px"><span style="flex:1;min-width:0">' + chu + '</span><span style="color:#0B7C93;font-size:13px;flex:none">Đổi</span></button>' +
      (tach ? gmNutGia(m, i, p.o) + '<div style="flex:1;text-align:right;font-size:13px;color:#5a6070">' + (i ? 'Số mua' : 'Còn lại') + ' (' + h(m.dvt) + ')</div>' : '') +
      (i ? '<input class="tin" data-gmthem="' + h(m.ma) + '" data-gmphan="' + i + '" inputmode="decimal" data-sl="1" value="' + h(slChuoi(p.sl)) +
        '" style="width:120px;margin:0;padding-left:4px;padding-right:4px;text-align:center;flex:none" aria-label="Số mua ' + h(gmTenHang(p.o)) + '">' +
        '<button type="button" data-gmbo="' + h(m.ma) + '" data-gmphan="' + i + '" aria-label="Bỏ hãng này" style="width:44px;height:44px;flex:none;border:0;background:none;font-size:18px;color:#6b7280">✕</button>'
        : tach ? '<div data-gmcon="' + h(m.ma) + '" style="width:120px;flex:none;text-align:center;font-size:14px;font-weight:700">' + (isNaN(p.sl) ? '?' : num(p.sl)) + '</div><div style="width:44px;flex:none"></div>' : '') + '</div>';
  }).join('') +
    (tach ? '' : gmNutGia(m, 0, phan[0].o)) + gmNutDan(m) +
    ((ds.length > phan.length || m.dd_sua) && phan[0].o ? '<button type="button" data-gmthemhang="' + h(m.ma) + '" style="min-height:44px;border:0;background:none;color:#0B7C93;font-size:13.5px;font-weight:700;padding:0">＋ Mua thêm hãng khác</button>' : '') +
    '</div>';
}

/* ---------- v1013: bộ hộp, hạn đặt, lời dặn nhà cung cấp ---------- */

/* THUẦN: lời dặn, bộ phận nhận đang hiện của một món. */
function gmDan(m) { return GM.dan[m.ma] || { dan: m.dan || '', giao: m.giao || '' }; }

/* THUẦN: các bộ có mặt trong yêu cầu mua. mon: phần đang được xin; thieu: phần của bộ chưa ai
   xin; so: số bộ khi mọi phần đang khớp nhau, null khi lệch. Bộ chỉ có một phần thì bỏ. */
function gmCacBo(d) {
  var theo = {}, bo = (d && d.bao_bi && d.bao_bi.bo) || {};
  ((d && d.nhom) || []).forEach(function (g) { (g.mon || []).forEach(function (m) {
    if (m.bb && m.bb.bo) (theo[m.bb.bo] = theo[m.bb.bo] || []).push(m);
  }); });
  return Object.keys(theo).sort().map(function (ten) {
    var mon = theo[ten], co = mon.map(function (m) { return m.ma; });
    var so = mon.map(function (m) { var s = gmSoMua(m); return s == null ? NaN : Number(s) / (m.bb.so || 1); });
    return { ten: ten, mon: mon, thieu: (bo[ten] || []).filter(function (x) { return co.indexOf(x.ma) < 0; }),
      so: so.every(function (x) { return Math.abs(x - so[0]) < 0.0001; }) ? so[0] : null };
  }).filter(function (b) { return b.mon.length + b.thieu.length > 1; });
}

/* Khối chỉ đọc nằm trên nút Chốt: mỗi ý một dòng, bấm mới mở đủ (luật 17). khoa: 'bo:<tên>', 'ncc:<mã>'. */
function gmNutDu(khoa, chu) {
  return '<button type="button" data-gmdu="' + h(khoa) + '" style="min-height:44px;border:0;background:none;color:#0B7C93;font:inherit;font-size:13.5px;font-weight:700;padding:0">' + ((GM.du || {})[khoa] ? 'Thu gọn' : h(chu)) + '</button>';
}
function gmBoTrong(b) {
  var du = !!(GM.du || {})['bo:' + b.ten], motDong = du ? 'word-break:break-word' : 'white-space:nowrap;overflow:hidden;text-overflow:ellipsis';
  var mon = du ? b.mon : b.mon.slice(0, 2), thieu = du ? b.thieu : b.thieu.slice(0, 1), n = b.mon.length + b.thieu.length;
  var lech = b.so == null ? '<div style="font-size:13px;color:#b45309;line-height:1.5;margin-top:6px">Các phần lệch số bộ. Gõ số bộ để chia lại.</div>' : '';
  var phan = '<div style="font-size:13px;color:#5a6070;line-height:1.6;margin-top:6px;' + motDong + '">' + mon.map(function (m) {
    return h(m.bb.phan || m.ten) + ' <b>' + h(kl(gmSoMua(m), m.dvt)) + '</b>' + (du && (m.bb.so || 1) !== 1 ? ' (' + h(slChuoi(m.bb.so)) + ' cái một bộ)' : '');
  }).join(' · ') + (b.mon.length > mon.length ? ' và ' + (b.mon.length - mon.length) + ' phần nữa' : '') + '</div>';
  return lech + (lech && !du ? '' : phan) +
    (b.thieu.length ? '<div style="font-size:13px;color:#b42318;line-height:1.5;margin-top:4px;' + motDong + '">Chưa ai xin ' + b.thieu.length + ' phần: ' + thieu.map(function (x) { return h(x.ten); }).join(', ') + (b.thieu.length > thieu.length ? ' và ' + (b.thieu.length - thieu.length) + ' phần nữa' : '') + '</div>' : '') +
    (n > 1 ? gmNutDu('bo:' + b.ten, 'Xem đủ ' + n + ' phần') : '');
}
function gmKhoiBo(d) {
  var ds = gmCacBo(d);
  return ds.length ? '<div class="card" style="padding:12px 14px;margin-bottom:14px"><div style="font-size:15px;font-weight:700">Đặt theo bộ</div>' +
    '<div style="font-size:13px;color:#667085;line-height:1.5">Gõ số bộ, hệ thống chia số mua cho từng phần bên dưới.</div>' + ds.map(function (b, i) {
      return '<div style="border-top:1px solid #f0f2f6;padding-top:10px;margin-top:10px"><div style="display:flex;align-items:center;gap:10px"><div style="flex:1;min-width:0;font-size:14.5px;font-weight:700;word-break:break-word">' + h(b.ten) + '</div>' +
        '<input class="tin" data-gmbosl="' + i + '" inputmode="numeric" data-sl="nguyen" value="' + h(b.so == null || isNaN(b.so) || b.so % 1 ? '' : slChuoi(b.so)) + '" placeholder="?" style="width:110px;margin:0;flex:none" aria-label="Số bộ ' + h(b.ten) + '"><span style="font-size:14px;color:#5a6070;flex:none">bộ</span></div>' +
        '<div data-gmbotrong="' + i + '">' + gmBoTrong(b) + '</div></div>';
    }).join('') + '</div>' : '';
}

/* THUẦN: ngày muộn nhất phải đặt = ngày cần trừ số ngày nhà cung cấp làm. */
function gmHanDat(m) {
  if (!m.ngay_can || !m.lam_ngay) return '';
  var t = new Date(Date.UTC(+m.ngay_can.slice(0, 4), +m.ngay_can.slice(5, 7) - 1, +m.ngay_can.slice(8, 10) - m.lam_ngay));
  return t.toISOString().slice(0, 10);
}

/* Vướng Kho từng báo với nhà cung cấp này, ngay dưới tên nhà. */
function gmVuong(g) {
  var ds = g.vuong || [], khoa = 'ncc:' + g.ncc, du = !!(GM.du || {})[khoa];
  if (!ds.length) return '';
  return '<div style="font-size:13px;line-height:1.55;background:#fff6e5;color:#8a5b00;border-radius:10px;padding:9px 11px;margin:0 0 10px"><b>Kho từng báo với nhà cung cấp này</b>' +
    (du ? ds : ds.slice(0, 1)).map(function (v) { return '<div style="' + (du ? 'word-break:break-word' : 'white-space:nowrap;overflow:hidden;text-overflow:ellipsis') + '">' + h(v.loai) + ' · ' + v.lan + ' lần, gần nhất ' + h(dmy(v.ngay)) + (v.ghi ? '. ' + h(v.ghi) : '') + '</div>'; }).join('') +
    (ds.length > 1 || ds[0].ghi ? gmNutDu(khoa, ds.length > 1 ? 'Xem đủ ' + ds.length + ' loại' : 'Xem đủ') : '') + '</div>';
}

/* Dòng lời dặn dưới món. Bao bì luôn có; món khác chỉ hiện khi đã có lời dặn hoặc đang mở món. */
/* THUẦN: số mua đang gõ có vượt số nên đặt không. Còn cần mà nhà cung cấp đòi đặt ít nhất thì tính theo mức đó. */
function gmVuot(m) {
  var n = m.nen_dat;
  return !!n && !n.chua_biet && (Number(gmSoMua(m)) || 0) > Math.max(n.nen, n.nen > 0 ? Number(n.it_nhat) || 0 : 0, Number(n.muc) || 0) + 0.0001;
}
/* Vì sao ra số nên đặt, và nút lấy số đó. Nên đặt 0 thì không có nút: gõ 0 là từ chối phiếu xin, để người mua tự quyết. */
function gmNenDat(m) {
  var n = m.nen_dat, nut = 'width:auto;flex:none;margin:0;min-height:44px;padding:0 16px;font-size:13.5px', v = gmVuot(m), tua, giai, bam = '';
  if (!n || n.chua_biet === 2) return '';
  if (n.chua_biet === 3) return '<div style="font-size:13px;line-height:1.45;color:#6b7280">Chưa tính được số nên đặt: 90 ngày qua kho xuất món này chưa tới 4 ngày.</div>';
  if (n.chua_biet) {
    tua = 'Chưa khai bánh'; giai = 'Chọn bánh dùng mã này để tính nên đặt bao nhiêu.';
    bam = '<button type="button" class="btn gh" data-gmbb="' + h(m.ma) + '" style="' + nut + '">Chọn bánh</button>';
  } else {
    tua = n.nen > 0 ? 'Nên đặt ' + kl(n.nen, m.dvt) : 'Chưa cần mua thêm'; giai = n.giai;
    if (v && n.nen > 0) bam = '<button type="button" class="btn gh" data-gmnen="' + h(m.ma) + '" style="' + nut + '">Lấy số này</button>';
  }
  var vang = v || n.chua_biet;
  return '<div style="display:flex;align-items:center;gap:10px;border-radius:12px;padding:10px 12px;font-size:13px;line-height:1.45;background:' + (vang ? '#fff6e5' : '#eefaf3') + '"><span style="flex:1;min-width:0;color:#4b5563"><b style="display:block;font-size:14.5px;color:' + (vang ? '#8a5b00' : '#166534') + '">' + tua + '</b>' + h(giai) + '</span>' + bam + '</div>';
}
function gmKhoiNen(m) { return m.nen_dat ? '<div data-gmnenk="' + h(m.ma) + '" style="padding:0 14px 10px 14px">' + gmNenDat(m) + '</div>' : ''; }

/* Nút chữ cùng hàng với Sửa giá: thêm lời dặn khi chưa có, khai thông tin mua khi mã còn thiếu. */
function gmNutDan(m) {
  if (!GM.d || !GM.d.bao_bi) return '';
  var d = gmDan(m), mo = !!GM.mo[m.ma], kieu = 'min-height:44px;border:0;background:none;color:#0B7C93;font-size:13.5px;font-weight:700;padding:0 14px 0 0';
  return (!d.dan && !d.giao && (m.bb || mo) ? '<button type="button" data-gmdan="' + h(m.ma) + '" style="' + kieu + '">Thêm lời dặn</button>' : '') +
    (m.bb && (mo || !m.bb.phan) && !(m.nen_dat && m.nen_dat.chua_biet === 1) ? '<button type="button" data-gmbb="' + h(m.ma) + '" style="' + kieu + '">' + (m.bb.phan ? 'Sửa thông tin mua' : 'Khai thông tin mua') + '</button>' : '');
}
function gmKhoiDan(m) {
  if (!GM.d || !GM.d.bao_bi) return '';
  var d = gmDan(m), co = d.dan || d.giao;
  if (!co) return '';
  return '<div style="padding:0 14px 10px 14px"><button type="button" data-gmdan="' + h(m.ma) + '" style="display:flex;gap:8px;width:100%;min-height:44px;text-align:left;font:inherit;font-size:13.5px;line-height:1.5;color:#5c4400;background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:8px 10px">' +
    '<span style="flex:1;min-width:0;word-break:break-word">' + (d.dan ? '<b>Dặn:</b> ' + h(d.dan) : 'Chưa có lời dặn') + (d.giao ? '<br><b>Giao cho:</b> ' + h(bbTenBoPhan(GM.d.bao_bi.cai, d.giao)) : '') +
    '</span><span style="color:#0B7C93;font-size:13px;flex:none">Sửa</span></button></div>';
}

/* Sửa lời dặn và bộ phận nhận của một món, chỉ cho đơn đang gom. */
function gmSuaDan(ma) {
  var m = gmTimMon(ma);
  if (!m) return;
  var cai = GM.d.bao_bi.cai, c = gmDan(m), v = { dan: c.dan, giao: c.giao };
  var MAU = ['Đóng thùng riêng, ghi tên hàng và số lượng ngoài thùng.', 'Lồng sẵn thành bộ.'];
  var k = hopKhung('Lời dặn nhà cung cấp', '<div data-gmdkhung></div>',
    '<button class="btn gh" data-gmdx style="flex:1;margin:0">Thôi</button><button class="btn" data-gmdok style="flex:2;margin:0">Xong</button>');
  var o = k.box.querySelector('[data-gmdkhung]');
  function ve() {
    o.innerHTML = '<div style="font-size:14.5px;font-weight:700;line-height:1.4">' + h(m.ten) + '</div>' +
      '<div style="font-size:13px;color:#667085;line-height:1.5;margin:4px 0 10px">In trên đơn đặt hàng. Lần sau đặt nhà cung cấp này, hệ thống điền lại câu bạn đã sửa.</div>' +
      '<textarea class="nt" rows="3" maxlength="300" placeholder="Ví dụ: để đế và hộp ở hai thùng khác nhau">' + h(v.dan) + '</textarea>' +
      '<div class="chips" style="flex-wrap:wrap;overflow:visible;padding:8px 0 0">' + MAU.map(function (x, i) { return '<button type="button" class="chip' + (v.dan === x ? ' on' : '') + '" style="min-height:44px" data-gmdmau="' + i + '">' + (i ? 'Lồng sẵn cả bộ' : 'Thùng riêng') + '</button>'; }).join('') + '</div>' +
      '<div style="font-size:14px;color:#344054;margin:14px 0 6px;font-weight:700">Giao cho</div>' +
      '<button type="button" data-gmdgiao style="display:flex;width:100%;min-height:48px;align-items:center;text-align:left;font:inherit;font-size:15px;padding:8px 12px;border:1.5px solid #e5e7eb;border-radius:10px;background:#fff;color:' + (v.giao ? '#16181d' : '#667085') + '"><span style="flex:1">' +
      h(v.giao ? bbTenBoPhan(cai, v.giao) : 'Chưa chọn bộ phận') + '</span><span style="color:#0B7C93;font-size:13px">Chọn</span></button>';
  }
  ve();
  o.oninput = function (e) { if (e.target.tagName === 'TEXTAREA') v.dan = e.target.value; };
  k.box.onclick = async function (e) {
    if (e.target.closest('.x') || e.target.closest('[data-gmdx]')) return k.dong();
    var t = e.target.closest('[data-gmdmau]');
    if (t) { var x = MAU[+t.getAttribute('data-gmdmau')]; v.dan = v.dan === x ? '' : x; return ve(); }
    if (e.target.closest('[data-gmdgiao]')) {
      var g = await hoiChon('Giao cho bộ phận nào?', '', [{ k: '', nhan: 'Chưa chọn bộ phận' }].concat((cai.bo_phan || []).map(function (y) { return { k: y.ma, nhan: y.ten }; })), v.giao || '');
      if (g != null) { v.giao = g; ve(); }
      return;
    }
    if (!e.target.closest('[data-gmdok]')) return;
    v.dan = v.dan.replace(/\s+/g, ' ').trim();
    if (v.dan === (m.dan || '') && v.giao === (m.giao || '')) delete GM.dan[ma]; else GM.dan[ma] = v;
    k.dong();
    scrGomMua(1);
  };
}

var GM_NUT_TC = 'min-height:44px;border:0;background:none;color:#b42318;font:inherit;font-size:13.5px;font-weight:700;padding:0 2px;flex:none';

/* v1035: từ chối ngay trong Gom, thay màn Duyệt yêu cầu mua. Lý do hiện trên phiếu người xin. */
async function gmTuChoi(ma, dong) {
  var m = gmTimMon(ma);
  if (!m) return;
  var p = dong ? m.phieu.filter(function (x) { return x.dong === dong; })[0] : null;
  var sl = kl(p ? p.xin : m.xin, m.dvt);
  var LY = [Number(m.ton) > 0 ? 'Kho tổng còn ' + kl(m.ton, m.dvt) + ', xin chuyển kho' : '', Number(m.cho_ve) > 0 ? 'Đang chờ về ' + kl(m.cho_ve, m.dvt) + ', không mua thêm' : '',
    'Trùng với phiếu khác', 'Sai mã hoặc sai đơn vị, xin lại', 'Không mua món này nữa'].filter(Boolean);
  var k = await hoiChon('Từ chối ' + m.ten + '?', h((p ? (p.bo_phan || 'Phiếu') + ' xin ' : 'Đang xin ') + sl + '. Người xin đọc được lý do này trên phiếu.'),
    LY.map(function (x) { return { k: x, nhan: x }; }).concat([{ k: '__khac', nhan: 'Lý do khác' }]));
  if (k === '__khac') k = await promptSheet('Lý do từ chối', 'Ví dụ: hết mùa, đổi sang loại khác');
  k = String(k || '').trim();
  if (!k) return;
  busy(1);
  try {
    await api('vagabond.gom_mua.tu_choi', { ma: ma, ly_do: k, dong: dong || null, cho: JSON.stringify(gmChoMua([m], dong)) });
    if (!p || m.phieu.length < 2) { delete GM.hang[ma]; delete GM.dan[ma]; }
    delete GM.sua[ma]; delete GM.dvm[ma];
    toast('Đã từ chối ' + m.ten + ', ' + sl, 4000);
    GM.d = null;
    await scrGomMua();
  } catch (e) { toast(errMsg(e), 7000); } finally { busy(0); }
}

/* Món vừa từ chối mấy ngày qua: bấm nhầm thì trả lại danh sách. */
function gmKhoiTuChoi(d) {
  var ds = d.tu_choi || [], mo = !!(GM.du || {}).tuchoi;
  if (!ds.length) return '';
  return '<div class="card" style="padding:8px 14px 10px;margin-bottom:14px">' + gmNutDu('tuchoi', 'Đã từ chối gần đây: ' + ds.length + ' món') +
    (mo ? '<div style="font-size:13.5px;font-weight:700;padding-bottom:6px">Đã từ chối gần đây</div>' + ds.map(function (x) {
      return '<div style="display:flex;align-items:center;gap:8px;border-top:1px solid #f0f2f6;padding:6px 0;font-size:13.5px;line-height:1.5"><span style="flex:1;min-width:0;word-break:break-word"><b>' + h(x.ten) + '</b> ' + kl(x.xin, x.dvt) +
        '<br><span style="color:#5a6070">' + h(x.bo_phan ? x.bo_phan + ' · ' : '') + h(x.ly_do) + '</span></span><button type="button" data-gmlai="' + h(x.dong) + '" data-gmlaip="' + h(x.phieu) + '" style="' + GM_NUT_TC + ';color:#0B7C93">Trả lại</button></div>';
    }).join('') : '') + '</div>';
}

/* Dải trữ hàng: giá trị tồn Kho tổng so với trần, và món đang hoãn vì vượt trần. */
function gmKhoiTru(d) {
  var t = d.du_tru, mo = !!(GM.du || {}).hoan;
  if (!t) return '';
  var vuot = t.tran && t.gia_tri > t.tran;
  return '<div class="card" style="padding:10px 14px;font-size:13.5px;line-height:1.55;color:#374151">Nguyên liệu ở Kho tổng: <b' + (vuot ? ' style="color:#b45309"' : '') + '>' + money(t.gia_tri) + ' đ</b>' +
    (t.tran ? ' / trần ' + money(t.tran) + ' đ' : '') + '.' +
    ((t.hoan || []).length ? '<br>' + gmNutDu('hoan', 'Đang hoãn ' + t.hoan.length + ' món chưa gấp vì vượt trần') +
      (mo ? '<div><b>Đang hoãn vì vượt trần, chưa gấp</b><br>' + t.hoan.map(function (x) { return h(x.ten) + ' · còn đủ ' + num(x.con_ngay) + ' ngày · ' + (x.tien ? money(x.tien) + ' đ' : 'chưa có giá mua'); }).join('<br>') + '</div>' : '') : '') + '</div>';
}

function gmMon(m, i, nccNhom) {
  var mo = !!GM.mo[m.ma];
  var lech = Math.abs((Number(gmSoMua(m)) || 0) - m.xin) > 0.0001;
  return '<div class="khsx-the" data-gmmon="' + h(m.ma) + '" data-gmchu="' + h((m.ten || '') + ' ' + m.ma) + '"><div data-gmmo="' + h(m.ma) + '" style="cursor:pointer;min-height:44px"><div class="li" style="align-items:center;border-bottom:0;padding-bottom:8px">' + anhMon(m.anh) +
    '<div class="lt"><div class="l1" style="white-space:normal;word-break:break-word">' + h(m.ten) + '</div></div>' +
    '<input class="tin" data-gmsl="' + h(m.ma) + '" inputmode="decimal" data-sl="1" value="' + h(slChuoi(gmSoMua(m))) + '" ' +
    'style="width:104px;margin:0;padding-left:4px;padding-right:4px;text-align:center;flex:none' + (lech ? ';border-color:#0B7C93;font-weight:700' : '') + '" aria-label="Số mua ' + h(m.ten) + '"></div>' +
    '<div style="padding:0 14px 10px;font-size:13px;line-height:1.6;color:#5a6070"><div style="display:flex;gap:8px"><span style="flex:1;min-width:0">Xin ' + kl(m.xin, m.dvt) + ((m.hang || []).length ? '' : gmPhan(m)[0].gia != null ? ' · giá sửa ' + h(gmChuGia(m, null, gmPhan(m)[0].gia)) : m.gia ? ' · lần trước ' + h(gmChuGia(m, null, m.gia)) : ' · chưa có giá mua') + '</span><span style="flex:none;color:#0B7C93;font-weight:700">' + m.phieu.length + ' phiếu ' + (mo ? '▴' : '▾') + '</span></div>' +
    '<div data-gmchips="' + h(m.ma) + '">' + gmDaiChip(m) + '</div></div></div>' + gmKhoiNen(m) + gmKhoiTrung(m) + gmDonViNho(m) + gmKhoiHang(m, nccNhom) + gmKhoiDan(m) +
    ((m.don_qua_hen || []).length ? '<div style="padding:0 14px 10px 14px">' + dcKhoi(m.don_qua_hen, !!(GM.dcMo || {})[m.ma], m.ma) + '</div>' : '') +
    (mo ? '<div style="padding:0 14px 10px 14px;font-size:13px;color:#5a6070;line-height:1.7">' +
      m.phieu.map(function (p) {
        return '<div style="display:flex;align-items:center;gap:8px"><span style="flex:1;min-width:0">' + h(p.bo_phan || 'Bộ phận chưa ghi') + ' · ' + kl(p.xin, m.dvt) + (p.ngay ? ' · cần ' + h(dmy(p.ngay)) : '') + (p.kho ? ' · giao ' + h(p.kho) : '') +
          '<br><span style="color:#6b7280">' + h(p.phieu) + (p.da_duyet ? ' · đã duyệt trước, chưa có đơn mua' : '') + '</span></span>' +
          (m.phieu.length > 1 ? '<button type="button" data-gmtc="' + h(m.ma) + '" data-gmtcd="' + h(p.dong) + '" style="' + GM_NUT_TC + '">Từ chối</button>' : '') + '</div>';
      }).join('') + '<button type="button" data-gmtc="' + h(m.ma) + '" style="' + GM_NUT_TC + '">' + (m.phieu.length > 1 ? 'Từ chối cả ' + m.phieu.length + ' phiếu' : 'Từ chối món này') + '</button></div>' : '') +
    '</div>';
}

/* v1148 (anh Việt chọn 28/12/2026): cùng một món, cùng một kho mà hai phiếu cùng xin thì máy nhắc, Thu mua
   bấm chọn. Không chặn chốt, không tự bớt số. GM.trung[mã] giữ dấu các phiếu đã bấm Cần cả hai: có thêm
   phiếu mới thì dấu khác, nhắc lại. */
function gmDauTrung(m) { return JSON.stringify(m.trung || []); }
function gmConTrung(m) { return (m.trung || []).length > 0 && GM.trung[m.ma] !== gmDauTrung(m); }

/* THUẦN: các phiếu của khung nhắc thứ i, phiếu lập trước đứng trước. */
function gmPhieuTrung(m, i) {
  return ((m.trung || [])[i] || []).map(function (dong) { return (m.phieu || []).filter(function (p) { return p.dong === dong; })[0]; }).filter(Boolean);
}

function gmKhoiTrung(m) {
  if (!(m.trung || []).length) return '';
  if (!gmConTrung(m)) return '<div style="padding:0 14px 10px 14px;font-size:13px;color:#5a6070">Đã chọn cần cả hai phiếu. <button type="button" data-gmca="' + h(m.ma) + '" style="min-height:44px;border:0;background:none;color:#0B7C93;font:inherit;font-weight:700;padding:0 4px">Xem lại</button></div>';
  return '<div style="padding:0 14px 10px 14px">' + m.trung.map(function (_x, i) {
    var ds = gmPhieuTrung(m, i), kho = (ds[0] || {}).kho;
    return '<div style="background:#fff6e5;border:1.5px solid #fde3a7;border-radius:10px;padding:10px 12px;font-size:13px;line-height:1.55;color:#8a5b00;margin-bottom:8px">' +
      '<b>Món này được xin ' + ds.length + ' lần' + (kho ? ' về ' + h(kho) : '') + '.</b>' +
      ds.slice(-4).map(function (p) {
        return '<div style="margin-top:4px;word-break:break-word">' + h([p.nguoi, p.bo_phan].filter(Boolean).join(', ') || p.phieu) + ' xin <b>' + kl(p.xin, m.dvt) + '</b>' + (p.tao ? ', lập ' + h(dmy(p.tao.slice(0, 10)) + ' ' + p.tao.slice(11, 16)) : '') + '</div>';
      }).join('') + (ds.length > 4 ? '<div style="margin-top:4px">và ' + (ds.length - 4) + ' phiếu cũ hơn</div>' : '') +
      '<button type="button" class="btn gh" data-gmmoi="' + h(m.ma) + '" data-gmmoii="' + i + '" style="margin:8px 0 0;min-height:44px;font-size:13px">Lấy phiếu mới nhất: ' + kl(gmSoMoi(ds), m.dvt) + '</button></div>';
  }).join('') + '<button type="button" class="btn gh" data-gmca="' + h(m.ma) + '" style="margin:0;min-height:44px;font-size:13px">Cần cả hai</button></div>';
}

/* THUẦN: số của phiếu lập sau cùng (một phiếu có thể ghi món hai dòng). */
function gmSoMoi(ds) {
  var cuoi = ds[ds.length - 1] || {};
  return ds.reduce(function (t, p) { return p.phieu === cuoi.phieu ? t + (Number(p.xin) || 0) : t; }, 0);
}

async function gmLayMoi(ma, i) {
  var m = gmTimMon(ma), ds = m ? gmPhieuTrung(m, i) : [];
  if (ds.length < 2) return;
  var moi = ds[ds.length - 1].phieu, cu = ds.filter(function (p) { return p.phieu !== moi; });
  if (!await confirmSheet('Lấy phiếu mới nhất của ' + m.ten + '?', 'Mua ' + kl(gmSoMoi(ds), m.dvt) + ' theo phiếu ' + moi + '.\nBỏ ' +
    cu.map(function (p) { return kl(p.xin, m.dvt) + ' của ' + (p.nguoi || p.bo_phan || p.phieu); }).join(', ') + '. Người xin đọc được lý do trên phiếu. Bấm nhầm thì Trả lại ở mục Đã từ chối gần đây.', 'Lấy phiếu mới nhất')) return;
  busy(1);
  try {
    var r = await api('vagabond.gom_mua.lay_phieu_moi', { ma: ma, cho: JSON.stringify(gmChoMua([{ phieu: ds }])) });
    delete GM.sua[ma]; delete GM.dvm[ma]; delete GM.trung[ma];
    toast('Đã giữ phiếu ' + r.giu, 4000);
    GM.d = null;
    await scrGomMua();
  } catch (e) { toast(errMsg(e), 7000); } finally { busy(0); }
}

/* THUẦN: v1143 phiếu xin ghi số quá nhỏ so với đơn vị mua. Chỉ nhắc, vẫn chốt được. */
function gmDonViNho(m) {
  var x = m.don_vi_nho;
  if (!x) return '';
  var daSua = !!(GM.dvm || {})[m.ma];
  return '<div style="padding:0 14px 10px 14px"><div style="background:#fff6e5;border:1.5px solid #fde3a7;border-radius:10px;padding:10px 12px;font-size:13px;line-height:1.55;color:#8a5b00">' +
    '<b>Kiểm lại đơn vị trên phiếu xin.</b><div>Món này thường mua theo ' + h(x.dvt) + ', 1 ' + h(x.dvt) + ' = ' + kl(x.he_so, m.dvt) + '.</div>' +
    x.phieu.slice(0, 3).map(function (p) { return '<div>' + h(p.phieu) + ' xin ' + kl(p.so, p.dvt) + (daSua ? ', đang tính là ' + kl(p.so, x.dvt) : '') + '</div>'; }).join('') +
    (x.phieu.length > 3 ? '<div>và ' + (x.phieu.length - 3) + ' phiếu nữa</div>' : '') +
    '<button type="button" class="btn gh" data-gmdonvi="' + h(m.ma) + '" style="margin:8px 0 0;min-height:44px;font-size:13px">' +
    (daSua ? 'Trả về số trên phiếu xin' : 'Tính theo ' + h(x.dvt) + ': mua ' + kl(x.nen, m.dvt)) + '</button>' +
    '</div></div>';
}

/* Bấm lần đầu: tính theo đơn vị mua. Bấm lần nữa: trả về số trên phiếu xin. */
function gmDoiDvm(m) {
  if (GM.dvm[m.ma]) { delete GM.dvm[m.ma]; delete GM.sua[m.ma]; } else { GM.dvm[m.ma] = gmDauDvm(m); GM.sua[m.ma] = m.don_vi_nho.nen; }
}

/* THUẦN: dấu của lần bấm tính lại: đúng những dòng phiếu xin, số xin và quy cách lúc bấm. */
function gmDauDvm(m) {
  var x = m.don_vi_nho;
  return x ? JSON.stringify([x.dvt, x.he_so, (m.phieu || []).map(function (p) { return [p.dong, p.xin, p.dung == null ? null : p.dung]; })]) : '';
}

/* Lần bấm tính lại chỉ có giá trị cho đúng phiếu xin người bấm đã xem. Tải lại hay mở bản nháp mà phiếu
   đã khác (người khác vừa mua, có phiếu mới, đổi quy cách) thì bỏ cả cờ lẫn số, để Thu mua xem lại
   (QA PR 1140: không thì phiếu 3 ML thật của bộ phận khác bị sửa thành 3 Chai). */
function gmSoatDvm() {
  Object.keys(GM.dvm).forEach(function (ma) {
    var m = gmTimMon(ma);
    if (m && GM.dvm[ma] === gmDauDvm(m)) return;
    delete GM.dvm[ma]; delete GM.sua[ma];
    if (m) toast('Phiếu xin ' + m.ten + ' vừa đổi. Xem lại đơn vị và số mua.', 6000);
  });
}

/* Dải chip của một món, vẽ lại được khi gõ số mua. */
/* 30/12/2026 (anh Việt chê thẻ món rối): chỉ việc cần để ý mới là chip màu, thông tin thường gom một dòng chữ.
   Mức VAT đã khai chỉ hiện khi mở món; chưa khai thì vẫn là chip vàng. Đơn vị đã có ở dòng Xin ngay trên. */
function gmDaiChip(m) {
  var ds = gmChipMon(m, today(), Math.abs((Number(gmSoMua(m)) || 0) - m.xin) > 0.0001), mau = ds.filter(function (x) { return 'rwg'.indexOf(x.c) >= 0; });
  return '<div>' + ds.filter(function (x) { return mau.indexOf(x) < 0 && (GM.mo[m.ma] || x.t.indexOf('VAT') !== 0); })
    .map(function (x) { return h(x.t.indexOf('Kho tổng') ? x.t : x.t.replace(' ' + m.dvt, '')); })
    .join(' · ') + '</div>' +
    (mau.length ? '<div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:6px">' + mau.map(gmStChip).join('') + '</div>' : '');
}

/* THUẦN: câu tạm tính dưới nhóm, vẽ lại mỗi lần gõ số. Ô số còn trống hay sai thì
   không ra con số nào, để thu mua không đọc nhầm một tổng thiếu. */
function gmCauTien(g) {
  if (!g.ncc) return 'Bấm Chốt để chọn nhà cung cấp cho nhóm này.';
  var thieu = (g.mon || []).some(function (m) { return gmPhan(m).some(function (p) { return p.sl == null || !(Number(p.sl) >= 0); }); });
  if (thieu) return 'Còn ô số mua để trống hoặc chưa đúng, chưa tính được tiền.';
  var tien = gmTien(g), thue = gmThue(g);
  return 'Tạm tính ' + money(tien) + ' đ' + (thue ? ' + VAT ' + money(thue) + ' đ = <b>' + money(tien + thue) + ' đ</b>' : '') +
    '<div style="font-size:13px;color:#6b7280">Giá lần mua trước, thuế theo mẫu VAT khai trên từng món.</div>';
}

/* THUẦN: chip số kho nhận, vẽ lại khi thu mua đổi số mua. */
function gmChipKho(g) {
  var so = gmCacKho(g).length;
  return so > 1 ? gmStChip({ t: 'Giao ' + so + ' kho', c: 'b' }) : '';
}

function gmNhom(g, i) {
  var chuaThue = (g.mon || []).filter(function (m) { return m.thue == null; }).length;
  return '<div class="card" data-gmnhom="' + i + '" data-gmncc="' + h((g.ten_ncc || '') + ' ' + (g.ncc || '')) + '" style="padding:12px 12px 14px;margin-bottom:14px">' +
    '<div style="font-size:15.5px;font-weight:700;line-height:1.35;word-break:break-word">' + h(g.ten_ncc) + '</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:5px;margin:6px 0 10px">' +
    gmStChip({ t: g.so_mon + ' món · ' + g.so_phieu + ' phiếu', c: 'n' }) +
    (g.ncc ? gmStChip({ t: 'Chờ thu mua chốt', c: 'b' }) : gmStChip({ t: 'Chưa có nhà cung cấp', c: 'w' })) +
    '<span data-gmkho="' + i + '">' + gmChipKho(g) + '</span>' +
    (chuaThue ? gmStChip({ t: chuaThue + ' món chưa khai VAT', c: 'w' }) : '') + '</div>' +
    gmVuong(g) + '<div class="lst">' + g.mon.map(function (m, k) { return gmMon(m, k, g.ncc); }).join('') + '</div>' +
    '<div data-gmtien="' + i + '" style="font-size:13px;color:#374151;margin:10px 2px 8px;line-height:1.5">' + gmCauTien(g) + '</div>' +
    '<button class="btn gr" data-gmchot="' + i + '" style="margin:0">✅ Chốt đơn ' + g.so_mon + ' món</button></div>';
}

/* Dải tiến độ một yêu cầu mua đi qua: thu mua đang ở bước 2. */
function gmTienDo() {
  var b = [['Bộ phận gửi yêu cầu', 'g'], ['Thu mua gom, chốt đơn', 'b'], ['Gửi đơn cho nhà cung cấp', 'n'], ['Kho nhận hàng', 'n']];
  return '<div style="display:flex;flex-wrap:wrap;gap:5px;margin:0 0 10px">' + b.map(function (x, i) {
    return '<span class="st ' + x[1] + '" style="font-size:13px;padding:4px 9px' + (i === 1 ? ';outline:2px solid #0B7C93' : '') + '">' +
      (i === 0 ? '✓ ' : (i + 1) + '. ') + h(x[0]) + (i === 1 ? ' (đang ở đây)' : '') + '</span>';
  }).join('') + '</div>';
}

/* Chip lọc đầu màn, bấm được. Đếm theo món. */
function gmChipLoc(nhom) {
  var hn = today(), dem = { '': 0, gap: 0, cu: 0, kho: 0, trung: 0, ncc: 0, sua: 0 };
  nhom.forEach(function (g) {
    (g.mon || []).forEach(function (m) {
      ['', 'gap', 'cu', 'trung', 'kho', 'ncc', 'sua'].forEach(function (k) { if (gmHopLoc(m, g, k, hn)) dem[k]++; });
    });
  });
  var ds = [['', 'Tất cả'], ['gap', '🔴 Cần gấp'], ['cu', '⏰ Đơn cũ quá hẹn'], ['trung', '👥 Xin hai lần'], ['kho', '📦 Kho tổng còn hàng'], ['ncc', '⚠️ Chưa có nhà cung cấp'], ['sua', '✏️ Đã sửa số']];
  return '<div style="padding-bottom:10px">' + locGon([{ ten: 'Trạng thái', tap: GM.loc, html: '<div class="chips">' + ds.filter(function (x) { return !x[0] || dem[x[0]]; }).map(function (x) {
    return '<button type="button" class="chip' + (GM.loc === x[0] ? ' on' : '') + '" data-gmloc="' + x[0] + '">' + h(x[1]) + ' <span>' + dem[x[0]] + '</span></button>';
  }).join('') + '</div>' }]) + '</div>';
}

/* Ô tìm nhanh (Codex 549, 4204048; AGENTS.md 2b.5): lọc theo tên món, mã món
   và tên nhà cung cấp, bỏ dấu. Chỉ ẩn hiện thẻ trên màn, số đã sửa giữ nguyên;
   nhóm không còn món nào khớp thì ẩn cả nhóm. Chữ đang tìm giữ qua lần vẽ lại. */
function gmLoc(b) {
  var q = vgbChuan(GM.tim || ''), thay = 0;
  Array.prototype.forEach.call(b.querySelectorAll('[data-gmnhom]'), function (g) {
    var ncc = g.getAttribute('data-gmncc') || '', con = 0;
    Array.prototype.forEach.call(g.querySelectorAll('[data-gmmon]'), function (m) {
      var gi = GM.d && GM.d.nhom ? GM.d.nhom[+g.getAttribute('data-gmnhom')] : null;
      var mon = gi ? (gi.mon || []).filter(function (x) { return x.ma === m.getAttribute('data-gmmon'); })[0] : null;
      var hop = (!q || vgbKhop([m.getAttribute('data-gmchu'), m.getAttribute('data-gmmon'), ncc], q)) &&
        (!GM.loc || !mon || gmHopLoc(mon, gi, GM.loc, today()));
      m.style.display = hop ? '' : 'none';
      if (hop) con++;
    });
    g.style.display = con ? '' : 'none';
    thay += con;
  });
  var tr = b.querySelector('#gmTimTrong');
  if (tr) tr.style.display = (q && !thay) ? '' : 'none';
}

async function scrGomMua(giu) {
  if (!coQuyenMua()) {
    frame('Gom yêu cầu mua', '<div class="emp"><div class="e1">🔒</div><div class="e2">Màn này chỉ mở cho Thu mua, Kế toán và Giám đốc.</div></div>');
    return;
  }
  if (!giu || !GM.d) {
    frame('Gom yêu cầu mua', '<div class="emp"><div class="e1">⏳</div></div>');
    /* Tải lại không xoá số đã sửa: chỉ bỏ số của món không còn trên màn. */
    var conMan = vgbManNay();
    try { GM.d = await api('vagabond.gom_mua.ds', {}); GM.sua = gmGiuSua(GM.sua, GM.d); GM.hang = gmGiuSua(GM.hang, GM.d); GM.dan = gmGiuSua(GM.dan, GM.d); GM.dvm = gmGiuSua(GM.dvm, GM.d); GM.trung = gmGiuSua(GM.trung, GM.d); }
    catch (e) {
      if (!conMan()) return;
      frame('Gom yêu cầu mua', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>');
      return;
    }
    if (!conMan()) return;
  }
  if (gmKhoiPhucHang) { GM.hang = gmGiuSua(gmKhoiPhucHang, GM.d); gmKhoiPhucHang = null; }
  if (gmKhoiPhucDan) { GM.dan = gmGiuSua(gmKhoiPhucDan, GM.d); gmKhoiPhucDan = null; }
  if (gmKhoiPhucDvm) { GM.dvm = gmGiuSua(gmKhoiPhucDvm, GM.d); gmKhoiPhucDvm = null; }
  if (gmKhoiPhuc) { GM.sua = gmGiuSua(gmKhoiPhuc, GM.d); gmKhoiPhuc = null; }
  if (gmKhoiPhucTrung) { GM.trung = gmGiuSua(gmKhoiPhucTrung, GM.d); gmKhoiPhucTrung = null; }
  gmSoatDvm();
  var d = GM.d, nhom = d.nhom || [];
  var html = gmTienDo() + '<div class="card" style="padding:12px 14px;font-size:13.5px;line-height:1.55;color:#374151">' +
    '<b>' + d.so_phieu + ' phiếu</b> yêu cầu mua chưa lên đơn, <b>' + nhom.length + ' nhà cung cấp</b>. ' +
    'Số mua điền sẵn bằng tổng số xin: sửa nếu cần (gõ 0 là chưa mua đợt này), rồi bấm Chốt đơn. Không mua thì bấm vào món, chọn Từ chối.</div>' + gmKhoiTru(d) +
    (nhom.length ? gmChipLoc(nhom) + vgbOTim('gmTim', nhom.reduce(function (t, g) { return t + (g.mon || []).length; }, 0),
      '🔎 Gõ tên món, mã món hoặc nhà cung cấp') + gmKhoiBo(d) + nhom.map(gmNhom).join('')
      : '<div class="emp"><div class="e1">🎉</div><div class="e2">Không còn yêu cầu mua nào chờ gom</div></div>') + gmKhoiTuChoi(d);
  var b = frame('Gom yêu cầu mua', html, { taiLai: function () { GM.d = null; return scrGomMua(); } });
  var oTim = b.querySelector('#gmTim');
  if (oTim) {
    oTim.value = GM.tim || '';
    oTim.oninput = function () { GM.tim = oTim.value; gmLoc(b); };
    gmLoc(b);
  }
  Array.prototype.forEach.call(b.querySelectorAll('[data-gmsl]'), function (o) {
    o.onclick = function (ev) { ev.stopPropagation(); };
    o.oninput = function () {
      var v = slDoc(o.value);
      GM.sua[o.dataset.gmsl] = v == null || isNaN(v) ? null : v;
      gmVeCon(b, o.dataset.gmsl);
    };
  });
  Array.prototype.forEach.call(b.querySelectorAll('[data-gmthem]'), function (o) {
    o.oninput = function () {
      var v = slDoc(o.value), g = GM.hang[o.dataset.gmthem];
      if (g && g.them && g.them[+o.dataset.gmphan - 1]) g.them[+o.dataset.gmphan - 1].sl = isNaN(v) ? null : v;
      gmVeCon(b, o.dataset.gmthem);
    };
  });
  var cacBo = gmCacBo(d);
  Array.prototype.forEach.call(b.querySelectorAll('[data-gmbosl]'), function (o) {
    o.oninput = function () {
      var v = slDoc(o.value);
      if (v == null || isNaN(v)) return;
      cacBo[+o.dataset.gmbosl].mon.forEach(function (m) {
        GM.sua[m.ma] = Math.round(v * (m.bb.so || 1) * 1e6) / 1e6;
        Array.prototype.forEach.call(b.querySelectorAll('[data-gmsl]'), function (x) { if (x.dataset.gmsl === m.ma) x.value = slChuoi(GM.sua[m.ma]); });
        gmVeCon(b, m.ma);
      });
    };
  });
  b.onclick = async function (e) {
    /* v930: hai nút của khối đơn cũ quá hẹn; xong thì đọc lại danh sách (số chờ về đổi). */
    var xong = await dcBam(e);
    if (xong !== null) { if (xong) { GM.d = null; await scrGomMua(); } return; }
    var dt = e.target.closest('[data-dcthem]');
    if (dt) { GM.dcMo = GM.dcMo || {}; GM.dcMo[dt.getAttribute('data-dcthem')] = 1; return scrGomMua(1); }
    var xd = e.target.closest('[data-gmdu]');
    if (xd) { var kd = xd.getAttribute('data-gmdu'); GM.du = GM.du || {}; GM.du[kd] = GM.du[kd] ? 0 : 1; return scrGomMua(1); }
    var lc = e.target.closest('[data-gmloc]');
    if (lc) { GM.loc = lc.getAttribute('data-gmloc') || ''; return scrGomMua(1); }
    var c = e.target.closest('[data-gmchot]');
    if (c) return gmChot(nhom[+c.dataset.gmchot]);
    var dv = e.target.closest('[data-gmdonvi]');
    if (dv) { var mv = gmTimMon(dv.dataset.gmdonvi); if (mv) gmDoiDvm(mv); return scrGomMua(1); }
    var nd = e.target.closest('[data-gmnen]');
    if (nd) { var mn = gmTimMon(nd.dataset.gmnen); if (mn) GM.sua[mn.ma] = mn.nen_dat.nen; return scrGomMua(1); }
    var ca = e.target.closest('[data-gmca]');
    if (ca) { var mc = gmTimMon(ca.dataset.gmca); if (mc) { if (gmConTrung(mc)) GM.trung[mc.ma] = gmDauTrung(mc); else delete GM.trung[mc.ma]; } return scrGomMua(1); }
    var lm = e.target.closest('[data-gmmoi]');
    if (lm) return gmLayMoi(lm.dataset.gmmoi, +lm.dataset.gmmoii);
    var hg = e.target.closest('[data-gmhang],[data-gmthemhang]');
    if (hg) return gmDoiHang(hg.dataset.gmhang || hg.dataset.gmthemhang, hg.dataset.gmhang ? +hg.dataset.gmphan : -1);
    var sg = e.target.closest('[data-gmgia]');
    if (sg) return gmSuaGia(sg.dataset.gmgia, +sg.dataset.gmphan);
    var dn = e.target.closest('[data-gmdan]');
    if (dn) return gmSuaDan(dn.dataset.gmdan);
    var tm = e.target.closest('[data-gmbb]');
    if (tm) { if (await bbSua(tm.dataset.gmbb)) { GM.d = null; await scrGomMua(); } return; }
    var tc = e.target.closest('[data-gmtc]');
    if (tc) return gmTuChoi(tc.dataset.gmtc, tc.dataset.gmtcd || '');
    var lai = e.target.closest('[data-gmlai]');
    if (lai) {
      busy(1);
      try { await api('vagabond.duyet_ycmh.bo_duyet', { name: lai.dataset.gmlaip, dong_ten: lai.dataset.gmlai, ly_do: 'Trả lại từ Gom yêu cầu mua' }); toast('Đã trả lại danh sách'); GM.d = null; await scrGomMua(); }
      catch (e3) { toast(errMsg(e3), 6000); } finally { busy(0); }
      return;
    }
    var bo = e.target.closest('[data-gmbo]');
    if (bo) { GM.hang[bo.dataset.gmbo].them.splice(+bo.dataset.gmphan - 1, 1); return scrGomMua(1); }
    /* Codex #553: cả dòng món là vùng bấm mở phiếu xin (cao ít nhất 44 điểm);
       bấm vào ô số mua thì chỉ gõ số, không mở. */
    if (e.target.closest('input')) return;
    var m = e.target.closest('[data-gmmo]');
    if (m) { GM.mo[m.dataset.gmmo] = GM.mo[m.dataset.gmmo] ? 0 : 1; return scrGomMua(1); }
  };
}

/* Món đang hiện theo mã. */
function gmTimMon(ma) {
  var ra = null;
  ((GM.d && GM.d.nhom) || []).forEach(function (g) { (g.mon || []).forEach(function (m) { if (m.ma === ma) ra = m; }); });
  return ra;
}

/* Gõ số thì chỉ vẽ lại số còn của hãng đầu và câu tạm tính, không vẽ lại cả màn (mất con trỏ gõ). */
function gmVeCon(b, ma) {
  var m = gmTimMon(ma);
  if (!m) return;
  var sl = gmPhan(m)[0].sl;
  Array.prototype.forEach.call(b.querySelectorAll('[data-gmchips]'), function (o) { if (o.dataset.gmchips === ma) o.innerHTML = gmDaiChip(m); });
  Array.prototype.forEach.call(b.querySelectorAll('[data-gmnenk]'), function (o) { if (o.dataset.gmnenk === ma) o.innerHTML = gmNenDat(m); });
  if (m.bb && m.bb.bo) gmCacBo(GM.d).forEach(function (x, i) {
    var o = b.querySelector('[data-gmbotrong="' + i + '"]');
    if (o && x.ten === m.bb.bo) o.innerHTML = gmBoTrong(x);
  });
  Array.prototype.forEach.call(b.querySelectorAll('[data-gmcon]'), function (o) {
    if (o.dataset.gmcon === ma) { o.textContent = sl == null || isNaN(sl) ? '?' : num(sl); o.style.color = sl < 0 ? '#b42318' : ''; }
  });
  Array.prototype.forEach.call(b.querySelectorAll('[data-gmtien]'), function (o) {
    var g = ((GM.d && GM.d.nhom) || [])[+o.dataset.gmtien];
    if (!g || (g.mon || []).indexOf(m) < 0) return;
    o.innerHTML = gmCauTien(g);
    var kho = b.querySelector('[data-gmkho="' + o.dataset.gmtien + '"]');
    if (kho) kho.innerHTML = gmChipKho(g);
  });
}

/* v991: đổi tên hàng của phần thứ `i`, hay thêm một hãng (i = -1). */
async function gmDoiHang(ma, i) {
  var m = gmTimMon(ma);
  if (!m) return;
  var phan = gmPhan(m), dung = phan.map(function (p, k) { return k === i ? null : p.o; });
  var ds = (m.hang || []).filter(function (o) { return dung.indexOf(o) < 0; });
  var chonDs = sgLuaChon(ds, function (o) { return (o.da_chot === false ? 'Chưa thấy hãng được mua · ' : o.da_chot ? 'Hãng được mua · ' : '') + o.ten_ncc + ' · ' + gmMoTaHang(m, o); }, m.dd_sua);
  /* Mua thêm hãng, hay một trong hai hãng, thì phải gọi đúng tên; chỉ phần duy nhất mới được để trống tên. */
  if (i !== 0 || phan.length > 1) chonDs.pop();
  var k = await hoiChon(i < 0 ? 'Mua thêm hãng nào?' : 'Mua hàng nào?', h(m.ten) + '. Tên đúng như nhà cung cấp ghi trên hoá đơn; lần mua gần nhất đứng đầu.', chonDs);
  if (k === 'khong') {
    GM.hang[ma] = { chinh: { khong: 1 }, them: [] };
    return scrGomMua(1);
  }
  if (k === 'moi') return gmHopMoi(m, i);
  if (k == null || k === '' || !ds[+k]) return;
  gmDatHang(m, i, gmGhiHang(ds[+k]));
  await scrGomMua(1);
}

/* Đặt hàng `x` vào phần thứ `i`; i = -1 là thêm một phần, giữ số mua đã gõ của phần đang đổi. */
function gmDatHang(m, i, x) {
  var g = GM.hang[m.ma] = GM.hang[m.ma] || {};
  g.them = g.them || [];
  if (i === 0) { g.chinh = x; return; }
  var cu = i > 0 ? g.them.filter(function (y) { return gmTimHang(m, y); })[i - 1] : null;
  x.sl = cu ? cu.sl : null;
  if (cu) g.them[g.them.indexOf(cu)] = x; else g.them.push(x);
}
/* Hàng chưa có trong danh sách: ghi ba ô và giá trong đúng hộp sửa giá, mua của nhà cung cấp của nhóm. */
function gmHopMoi(m, i) {
  var u = gmDvGia(m, null), g = GM.d.nhom.filter(function (x) { return x.mon.indexOf(m) >= 0; })[0] || {};
  sgHop({ ten: m.ten, dvt: u.dvt, gia: 0, hang: null, dd: '', moi: 1, luu: async function (gia, ten, dd, st) {
    gmDatHang(m, i, { ten: '', ncc: g.ncc || '', ten_ncc: g.ten_ncc || '', moi: st.bo, gia: gia / u.he_so });
    await scrGomMua(1);
  } });
}

/* Sửa giá của phần thứ `i`, chỉ cho đơn đang gom. Gõ theo đơn vị mua, giữ theo đơn vị kho. */
function gmSuaGia(ma, i) {
  var m = gmTimMon(ma), p = m && gmPhan(m)[i];
  if (!p) return;
  var u = gmDvGia(m, p.o), chuaTen = !p.o || p.o.moi;
  sgHop({ ten: m.ten + (p.o ? ' (' + gmTenHang(p.o) + ')' : ''), dvt: u.dvt, gia: gmGiaPhan(m, p) * u.he_so, hang: null, dd: m.dd_sua ? (p.o && p.o.dd) || '' : null, qc: m.qc,
    moi: p.o && p.o.moi ? 1 : 0, themDuoc: !chuaTen, luu: async function (gia, ten, dd, st) {
    if (st.qc) {
      busy(1);
      try { m.qc = (await api('vagabond.dac_diem_hang.luu_quy_cach', { ma: ma, cu: st.qc[0], moi: st.qc[1] })).qc; }
      finally { busy(0); }
      if (Math.abs(gia - gmGiaPhan(m, p) * u.he_so) < 1e-6) return scrGomMua(1);
    }
    /* Chưa có tên hàng: ba ô đi theo đơn, đơn sau chọn lại được từ đơn này. */
    if (chuaTen && st.bo && st.bo['Nhãn hiệu']) {
      var nhom = GM.d.nhom.filter(function (x) { return x.mon.indexOf(m) >= 0; })[0] || {};
      gmDatHang(m, i, { ten: '', ncc: p.o ? p.o.ncc : nhom.ncc || '', ten_ncc: p.o ? p.o.ten_ncc : nhom.ten_ncc || '', moi: st.bo, gia: gia / u.he_so });
      return scrGomMua(1);
    }
    if (dd) {
      var gui = { ma: ma, ncc: p.o.ncc, ten: p.o.ten, dac_diem: JSON.stringify(dd) }, kq;
      if (p.o.hieu != null) gui.hieu = p.o.hieu;
      if (st.them) gui.them = 1;
      busy(1);
      try { kq = await api('vagabond.dac_diem_hang.luu', gui); }
      finally { busy(0); }
      p = Object.assign({}, p, { o: gmNhanHieuMoi(m, p.o, kq, st.them) });
      if (st.them) gmDatHang(m, i, gmGhiHang(p.o));
      /* Chỉ sửa ba ô thì không biến giá lần trước thành giá sửa tay. */
      if (Math.abs(gia - gmGiaPhan(m, p) * u.he_so) < 1e-6) return scrGomMua(1);
    }
    gmDatHang(m, i, Object.assign(p.o ? gmGhiHang(p.o) : { khong: p.khong }, { gia: gia / u.he_so }));
    await scrGomMua(1);
  } });
}
/* Sau khi lưu ba ô: thêm nhãn hiệu cùng tên thì tách thành hai lựa chọn, đổi nhãn hiệu thì các phần đang chọn đi theo. */
function gmNhanHieuMoi(m, o, kq, them) {
  if (!them) o.dd = kq.dd;
  if (kq.hieu == null) return o;
  var g = GM.hang[m.ma] || {}, cu = o.hieu, moi = them ? kq.hieu_cu : kq.hieu;
  [g.chinh].concat(g.them || []).forEach(function (x) { if (x && !x.moi && x.ten === o.ten && x.ncc === o.ncc && (x.hieu || '') === (cu || '')) x.hieu = moi; });
  o.hieu = moi;
  if (!them) return o;
  var n = Object.assign({}, o, { hieu: kq.hieu, dd: kq.dd, gia: 0, ngay: '' });
  m.hang.push(n);
  return n;
}

/* Nhóm chưa có nhà cung cấp: CHỌN từ danh mục có ô tìm nhanh (Codex 549,
   AGENTS.md QT-31), không bắt thu mua gõ đúng mã. Trả { ncc, ten } hoặc null. */
async function gmChonNcc() {
  var r;
  busy(1);
  try { r = await api('vagabond.gom_mua.tim_ncc', {}); }
  catch (e) { toast(errMsg(e), 6000); return null; }
  finally { busy(0); }
  var ds = (r && r.ds) || [];
  if (!ds.length) { toast('Danh mục chưa có nhà cung cấp nào đang dùng. Thêm ở màn Nhà cung cấp rồi chốt lại.', 6000); return null; }
  var k = await hoiChon('Chọn nhà cung cấp cho nhóm này',
    'Đơn mua lập cho nhà được chọn. Gõ vài chữ tên hoặc mã số thuế để tìm nhanh.',
    ds.map(function (x) { return { k: x.ncc, nhan: x.ten, mo_ta: x.mst ? 'MST ' + x.mst : '' }; }));
  if (!k) return null;
  var t = ds.filter(function (x) { return x.ncc === k; })[0];
  return { ncc: k, ten: (t && t.ten) || k };
}

async function gmChot(g) {
  if (!g) return;
  var dong = gmDongChot(g);
  var hong = dong.filter(function (x) { return x.sl == null || isNaN(Number(x.sl)) || Number(x.sl) < 0; });
  var tach = (g.mon || []).filter(function (m) { var p = gmPhan(m); return p.length > 1 && !(Number(p[0].sl) >= 0); })[0];
  if (tach) return toast(tach.ten + ': số mua của hãng thêm đang trống hoặc lớn hơn số mua của món', 6000);
  if (hong.length) return toast('Còn ô số mua để trống hoặc gõ sai, gõ 0 nếu chưa mua đợt này', 5000);
  /* v930: món còn đơn cũ quá hẹn chỉ được NHẮC trong hộp xác nhận, vẫn chốt được (anh Việt 21/12 tối). */
  var cu = (g.mon || []).filter(function (m) { return (m.don_qua_hen || []).length && Number(gmSoMua(m)) > 0; });
  /* v1148: món xin hai lần mà chưa ai bấm chọn, chỉ nhắc. */
  var trung = (g.mon || []).filter(function (m) { return gmConTrung(m) && Number(gmSoMua(m)) > 0; });
  var ncc = '', tenNcc = g.ten_ncc;
  var ten = {};
  (g.mon || []).forEach(function (m) { gmPhan(m).forEach(function (p) { if (Number(p.sl) > 0 && p.o) ten[p.o.ncc] = p.o.ten_ncc; }); });
  var thieuNcc = dong.filter(function (x) { return Number(x.sl) > 0 && !x.ncc; }).length;
  if (!g.ncc && !thieuNcc) tenNcc = Object.keys(ten).map(function (k) { return ten[k]; }).join(', ') || tenNcc;
  if (!g.ncc && thieuNcc) {
    var c = await gmChonNcc();
    if (!c) return;
    ncc = c.ncc; tenNcc = c.ten;
  }
  if (thieuNcc) ten[g.ncc || ncc] = tenNcc;
  var soMon = (g.mon || []).length, cacTen = Object.keys(ten).map(function (k) { return ten[k]; });
  /* v1021: hãng ngoài danh sách chỉ nhắc, vẫn chốt được (anh Việt 24/12/2026). */
  var ngoai = (g.mon || []).filter(function (m) { return gmPhan(m).some(function (p) { return p.o && p.o.da_chot === false && Number(p.sl) > 0; }); });
  /* Tên khác hạng với món, hoặc chưa có giá: chỉ nhắc. */
  var khacHang = (g.mon || []).filter(function (m) { return gmPhan(m).some(function (p) { return p.o && p.o.khac_hang && Number(p.sl) > 0; }); });
  var chuaGia = (g.mon || []).filter(function (m) { return gmPhan(m).some(function (p) { return Number(p.sl) > 0 && !gmGiaPhan(m, p); }); });
  var tenMon = function (ds) { return pvRutGon(ds.map(function (m) { return m.ten; }), 3, 'món'); };
  var so0 = (g.mon || []).filter(function (m) { return Number(gmSoMua(m)) === 0; }).length;
  var cacKho = gmCacKho(g);
  if (!await confirmSheet('Chốt đơn ' + tenNcc + '?',
    'Máy duyệt ' + g.so_phieu + ' phiếu xin theo số đang hiện và lập đơn mua ' + (soMon - so0) + ' món.' +
    (cacTen.length > 1 ? '\n' + (cacKho.length > 1 ? 'Mua của ' + cacTen.length + ' nhà cung cấp: ' : 'Lập ' + cacTen.length + ' đơn riêng: ') + cacTen.join(', ') + '.' : '') +
    (cacKho.length > 1 ? '\nHàng về ' + cacKho.length + ' kho: ' + pvRutGon(cacKho, 4, 'kho') + '. Mỗi kho một đơn mua riêng, ghi đúng địa chỉ giao.' : '') +
    (gmTien(g) ? '\nTạm tính ' + money(gmTien(g)) + ' đ' + (gmThue(g) ? ' + VAT ' + money(gmThue(g)) + ' đ = ' + money(gmTien(g) + gmThue(g)) + ' đ' : '') +
      '. VAT theo mẫu thuế khai trên từng món; sai thì sửa mẫu thuế của món trước khi chốt.' : '') +
    (so0 ? '\n\n' + so0 + ' món gõ 0: các dòng xin đó bị từ chối, ghi lý do "chưa mua đợt này".' : '') +
    (trung.length ? '\n\nXin hai lần, chưa chọn: ' + pvRutGon(trung.map(function (m) { return m.ten; }), 3, 'món') + '. Đang mua đủ các phiếu; cần bớt thì bấm Lấy phiếu mới nhất dưới tên món.' : '') +
    (cu.length ? '\n\nLưu ý: ' + (cu.length === 1 ? cu[0].ten : cu.length + ' món') + ' còn đơn cũ quá hẹn chưa giao, nhà cung cấp dễ giao gộp. Vẫn chốt được; nên hỏi nhà cung cấp rồi bấm Huỷ phần chưa giao hoặc Hẹn lại ngày giao dưới tên món.' : '') +
    (ngoai.length ? '\n\nKiểm lại hãng: ' + ngoai.slice(0, 4).map(function (m) { return m.ten; }).join(', ') + (ngoai.length > 4 ? ' và ' + (ngoai.length - 4) + ' món nữa' : '') + '. Tên hàng đang chọn chưa thấy ghi hãng được mua. Vẫn chốt được.' : '') +
    (khacHang.length ? '\n\nKiểm lại hạng: ' + tenMon(khacHang) + '. Tên hàng đang chọn ghi hạng khác với món.' : '') +
    (chuaGia.length ? '\n\nChưa có giá: ' + tenMon(chuaGia) + '. Bấm Sửa giá dưới tên món, không thì đơn ghi 0 đ.' : '') +
    '\n\nĐơn mua chưa gửi nhà cung cấp; gửi ở màn Đơn mua hàng.', 'Chốt đơn')) return;
  var vuot = (g.mon || []).some(function (m) { return m.nen_dat && !m.nen_dat.chua_biet && Number(gmSoMua(m)) > 0; }) ?
    await ndtHoi({ mon: JSON.stringify(dong.map(function (x) { return { ma: x.ma, sl: x.sl }; })) }) : '';
  if (vuot === null) return;
  busy(1);
  try {
    var r = await api('vagabond.gom_mua.chot', { ncc: g.ncc, dong: JSON.stringify(dong), ncc_chon: ncc || null, cho: JSON.stringify(gmChoMua(g.mon)), ly_do_vuot: vuot });
    /* Codex 549 (1eefda8): món vừa chốt bỏ khỏi số đã sửa. Phiếu xin mới của
       cùng món về sau phải hiện số máy mới, không mang số cũ (hay số 0) đi chốt lại. */
    dong.forEach(function (x) { delete GM.sua[x.ma]; delete GM.hang[x.ma]; delete GM.dan[x.ma]; delete GM.dvm[x.ma]; delete GM.trung[x.ma]; });
    /* Ghi lại bản nháp ngay (phần 48), không để bản cũ còn số món vừa chốt. */
    if (typeof sdLuuNgay === 'function') { try { sdLuuNgay(); } catch (e2) { } }
    toast(r.ghi_chu, 8000);
    GM.d = null;
    /* v1142: lập nhiều đơn thì mở danh sách, để không quên gửi đơn thứ hai. */
    if ((r.cac_don || []).length > 1) { poNhom = ''; poTim = ''; return go(scrDonMua); }
    if (r.don) { poXem = r.don; return go(scrDonMuaXem); }
    await scrGomMua();
  } catch (e) { toast(errMsg(e), 7000); } finally { busy(0); }
}


/* ---------- 70b. Kế hoạch mua hàng cho bánh theo mùa (v859) ----------
   Nằm chung tệp với Gom yêu cầu mua vì số phần 00 tới 98 đã dùng hết.

   Thu mua đề xuất 16/12/2026: dự bán của Sales nhân công thức của bếp ra bán
   thành phẩm phải làm thêm và nguyên liệu phải mua, trước giờ tự tính trên
   bảng tính. Máy chủ (vagabond/ke_hoach_mua.py) tính hết; màn này chỉ hiện,
   cho sửa số mua, nhập dự bán và bấm Tạo yêu cầu mua.

   Ba tab đặt tên theo thứ người dùng tìm: Nguyên liệu (mở đầu, việc của Thu
   mua), Bán thành phẩm (bếp xem phải làm thêm gì), Dự bán (Sales nhập).
   Điện thoại: mỗi món một thẻ. Màn rộng từ 900 điểm (máy tính): một bảng, bấm
   Tab đi qua các ô số. Xuất Excel ra ba sheet; sửa cột tô vàng rồi Nhập từ
   Excel là xong, khỏi gõ từng ô.

   Ngoại lệ chuẩn ba hàng chip (AGENTS.md 2b): không có hàng chip khoảng ngày,
   vì kế hoạch tính cho CẢ mùa; hàng chip thứ ba là chọn mùa.

   Tiền tố khm = kế hoạch mua. */

var KHM = { d: null, mua: null, tab: 'nvl', loc: { nvl: '', btp: '', db: '' }, tim: '', sua: {}, ngay: '', dangGhi: 0, soGhi: 0, daTai: 0, hangLuu: null, choDb: {}, soCho: 0, dangTaiBu: 0, sangNvl: null, luotTai: 0, choSua: null };
var KHM_RONG = 900;
/* Bản nháp tự lưu (phần 48): số mua đã sửa mà chưa bấm Tạo yêu cầu mua. */
var khmKhoiPhuc = null;

/* THUẦN: giữ số mua đã sửa của những món còn thiếu trên màn. */
function khmGiuSua(sua, d) {
  var co = {}, ra = {};
  ((d && d.nvl) || []).forEach(function (x) { if (x.trang_thai === 'thieu') co[x.ma] = 1; });
  Object.keys(sua || {}).forEach(function (k) { if (co[k] && sua[k] != null) ra[k] = sua[k]; });
  return ra;
}

/* THUẦN: số mua đang hiện của một món, theo đơn vị mua. */
function khmSoMua(x, sua) {
  var s = (sua || {})[x.ma];
  return s != null ? s : x.so_mua;
}

/* THUẦN: tiền một món theo số đang hiện; chưa có giá thì null. */
function khmTien(x, sua) {
  if (x.gia_mua == null) return null;
  return Math.round((Number(khmSoMua(x, sua)) || 0) * x.gia_mua);
}

/* THUẦN: các món sẽ vào yêu cầu mua (còn thiếu, số mua lớn hơn 0) và tổng tiền. */
function khmSeMua(d, sua) {
  var ds = [], tien = 0, chuaGia = 0;
  ((d && d.nvl) || []).forEach(function (x) {
    var so = Number(khmSoMua(x, sua)) || 0;
    if (x.trang_thai !== 'thieu' || so <= 0) return;
    ds.push({ ma: x.ma, sl: so, thieu: x.thieu });
    var t = khmTien(x, sua);
    if (t == null) chuaGia++; else tien += t;
  });
  return { ds: ds, tien: tien, chuaGia: chuaGia };
}

/* THUẦN: chữ đơn vị mua. Đơn vị mua khác đơn vị kho thì nói rõ một đơn vị mua
   bằng bao nhiêu, để không ai tưởng 3 là 3 kg. */
function khmDonViMua(x) {
  if (!x.dvt_mua || x.dvt_mua === x.dvt || !(x.he_so > 0) || x.he_so === 1) return x.dvt_mua || x.dvt || '';
  return x.dvt_mua + ' ' + kl(x.he_so, x.dvt);
}

/* THUẦN: chip trạng thái của một dòng. c là màu lớp .st. */
function khmChip(tab, x) {
  var ra = [];
  if (tab === 'nvl') {
    ra.push(x.trang_thai === 'thieu' ? { t: 'Thiếu ' + kl(x.thieu, x.dvt), c: 'r' }
      : x.trang_thai === 'cho' ? { t: 'Đủ khi hàng về', c: 'w' } : { t: 'Đủ', c: 'g' });
    if (x.trang_thai === 'thieu' && x.gia_mua == null) ra.push({ t: 'Chưa có giá mua', c: 'w' });
  } else if (tab === 'btp') {
    ra.push(x.trang_thai === 'lam' ? { t: 'Làm thêm ' + kl(x.lam, x.dvt), c: 'w' } : { t: 'Đủ tồn', c: 'g' });
    if (x.nhap) ra.push({ t: 'Công thức còn nháp', c: 'w' });
  } else {
    ra.push(x.co_du_ban ? { t: 'Đã nhập', c: 'g' } : { t: 'Chưa nhập dự bán', c: 'w' });
    if (x.cong_thuc === 'thieu') ra.push({ t: 'Chưa có công thức', c: 'r' });
    else if (x.cong_thuc === 'nhap') ra.push({ t: 'Công thức còn nháp', c: 'w' });
  }
  return ra;
}

/* THUẦN: khoá lọc của một dòng theo tab. */
function khmKhoaLoc(tab, x) {
  if (tab === 'db') return x.co_du_ban ? 'co' : 'chua';
  return x.trang_thai;
}

/* THUẦN: danh sách chip lọc trạng thái của tab, có đếm. */
function khmDsLoc(tab, ds) {
  var nhan = tab === 'nvl' ? [['', 'Tất cả'], ['thieu', 'Còn thiếu'], ['cho', 'Đủ khi hàng về'], ['du', 'Đủ']]
    : tab === 'btp' ? [['', 'Tất cả'], ['lam', 'Làm thêm'], ['du', 'Đủ tồn']]
      : [['', 'Tất cả'], ['chua', 'Chưa nhập'], ['co', 'Đã nhập']];
  return nhan.map(function (n) {
    return { k: n[0], t: n[1], n: (ds || []).filter(function (x) { return !n[0] || khmKhoaLoc(tab, x) === n[0]; }).length };
  });
}

/* THUẦN: các dòng của tab sau khi lọc chip và ô tìm (tên, mã, bánh dùng). */
function khmLoc(tab, ds, loc, tim) {
  var q = vgbChuan(tim || '');
  return (ds || []).filter(function (x) {
    if (!locKhop(loc, khmKhoaLoc(tab, x))) return false;
    return !q || vgbKhop([x.ten, x.ma].concat(x.dung_cho || []), q);
  });
}

/* THUẦN: đọc ô số người gõ. Trả số, null khi ô trống, NaN khi gõ sai. */
function khmDocSo(v, nguyen) {
  return slDoc(nguyen ? String(v == null ? '' : v).replace(/[.,]/g, '') : v);
}

function khmSt(x) { return '<span class="khm-st ' + x.c + '">' + h(x.t) + '</span>'; }
function khmChips(tab, x) { return khmChip(tab, x).map(khmSt).join(''); }
function khmLaRong() { return (window.innerWidth || 390) >= KHM_RONG; }

function khmCss() {
  if (document.getElementById('khmCss')) return;
  var st = document.createElement('style'); st.id = 'khmCss';
  st.textContent = [
    '.khm-tom{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 10px}',
    '.khm-tom>div{background:#fff;border:1px solid #e4e7ec;border-radius:14px;padding:8px 4px;text-align:center;min-width:0}',
    '.khm-tom b{display:block;font-size:15px;line-height:1.25;white-space:nowrap}',
    '.khm-tom span{display:block;font-size:13px;color:#344054;line-height:1.3;margin-top:2px}',
    '.khm-nhac{display:block;width:100%;text-align:left;background:#fff7e6;border:1px solid #f5d48a;border-radius:12px;padding:10px 12px;margin:0 0 10px;min-height:44px;font-size:13.5px;line-height:1.5;color:#6b4200}',
    '.khm-phu{font-size:13px;color:#344054;line-height:1.45;white-space:normal}',
    '.khm-st{display:inline-block;font-size:13px;font-weight:600;line-height:1.3;padding:4px 9px;border-radius:999px}',
    '.khm-st.r{background:#fde7e4;color:#8f1d14}.khm-st.w{background:#fdf0cf;color:#6b4200}.khm-st.g{background:#dff3e6;color:#0b5c33}',
    '.khm-cuon{display:flex;gap:8px;overflow-x:auto;min-width:0;padding:2px 2px;scrollbar-width:none}.khm-cuon::-webkit-scrollbar{display:none}',
    '.khm-dau{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-bottom:8px}',
    '.khm-cot{flex:0 0 96px;width:96px}',
    '.khm-o{width:100%;margin:0;text-align:center;min-height:44px;font-size:16px;padding-left:4px;padding-right:4px}',
    '.khm-dv{font-size:13px;color:#344054;text-align:center;margin-top:3px;max-width:92px;line-height:1.25;word-break:break-word}',
    '.khm-bang{width:100%;border-collapse:collapse;background:#fff;border:1px solid #e4e7ec;border-radius:12px;overflow:hidden;font-size:14px}',
    '.khm-bang th{position:sticky;top:0;background:#f2f4f7;text-align:right;font-size:13px;font-weight:700;color:#344054;padding:10px 10px;white-space:nowrap}',
    '.khm-bang th:first-child,.khm-bang td:first-child,.khm-bang th.tr,.khm-bang td.tr{text-align:left}',
    '.khm-bang td{padding:6px 10px;border-top:1px solid #eef0f3;text-align:right;vertical-align:middle;height:48px}',
    '.khm-bang td.ten{font-weight:600;max-width:340px}',
    '.khm-oten{display:flex;align-items:center;gap:10px}.khm-oten .imm{flex:none}',
    '.khm-bang td.ten small{display:block;font-weight:400;font-size:13px;color:#667085}',
    '.khm-bang input{width:96px;min-height:44px;margin:0;text-align:right;font-size:15px}',
    '.khm-bang tr:hover td{background:#fafbfc}',
    '.khm-rong{max-width:1180px;margin:0 auto}',
    '.khm-hao{min-height:44px;padding:0 12px;border:1px solid #cfd8dc;border-radius:22px;background:#fff;color:#0B7C93;font-size:13px;font-weight:600;white-space:nowrap}',
    '.khm-nho{display:block;font-size:13px;color:#6b7780;font-weight:400}',
    '.khm-nut{display:flex;gap:8px;margin:10px 0}',
    '.khm-nut .btn{margin:0;flex:1 1 0;width:auto;min-width:0;min-height:44px}',
    '.khm-rong .khm-nut{margin:0 0 0 auto}.khm-rong .khm-nut .btn{flex:0 0 auto;padding:0 18px}'
  ].join('');
  document.head.appendChild(st);
}

/* THUẦN: đọc phần trăm hao người dùng gõ. Rỗng là 0; nhận 8, 2,5, 2.5, 8%; còn lại
   (số âm, chữ, quá 100, quá hai số lẻ, 1e2) là NaN. Không sửa giúp, không bỏ ký tự. */
function khmDocHao(chu) {
  var s = String(chu == null ? '' : chu).trim().replace(/\s*%$/, '');
  if (s === '') return 0;
  if (!/^\d{1,3}([.,]\d{1,2})?$/.test(s)) return NaN;
  var n = Number(s.replace(',', '.'));
  return n >= 0 && n <= 100 ? n : NaN;
}
/* THUẦN: chữ trên nút Hao sơ chế của một nguyên liệu. */
function khmChuHao(x) { return x.hao > 0 ? 'Hao sơ chế ' + num(x.hao) + '%' : 'Thêm hao sơ chế'; }
/* THUẦN: câu "cần" của một nguyên liệu, có hao thì nói rõ phép cộng. */
function khmChuCan(x) {
  return x.hao > 0 ? 'Cần ' + kl(x.can, x.dvt) + ' + hao ' + num(x.hao) + '% = ' + kl(x.can_hao, x.dvt) : 'Cần ' + kl(x.can, x.dvt);
}
function khmNutHao(x) {
  if (!KHM.d.quyen.mua) return x.hao > 0 ? num(x.hao) + '%' : '';
  return '<button type="button" class="khm-hao" data-khmhao="' + h(x.ma) + '" aria-label="Sửa hao sơ chế ' + h(x.ten) + '">' + h(khmChuHao(x)) + '</button>';
}

/* ---------- Thẻ trên điện thoại ---------- */
function khmTheNvl(x) {
  var thieu = x.trang_thai === 'thieu';
  var so = khmSoMua(x, KHM.sua), sua = KHM.sua[x.ma] != null && Number(KHM.sua[x.ma]) !== x.so_mua;
  var tien = khmTien(x, KHM.sua);
  return '<div class="khsx-the"><div class="li" style="align-items:flex-start;min-height:44px">' + anhMon(x.anh) +
    '<div class="lt"><div class="l1" style="white-space:normal;word-break:break-word">' + h(x.ten) + '</div>' +
    '<div class="khm-phu">' + khmChuCan(x) + (x.moi_kho ? ' · các kho có ' : ' · Kho tổng có ') + kl(x.ton, x.dvt) +
    (x.cho_ve > 0 ? ' · chờ về ' + kl(x.cho_ve, x.dvt) : '') + (x.cho_duyet > 0 ? ' · đã xin mua ' + kl(x.cho_duyet, x.dvt) : '') + '</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:6px">' + khmChips('nvl', x) + '</div>' +
    (thieu && tien != null ? '<div class="khm-phu" style="margin-top:5px">Tạm tính <b data-khmtien="' + h(x.ma) + '">' + money(tien) + ' đ</b></div>' : '') +
    (KHM.d.quyen.mua ? '<div style="margin-top:6px">' + khmNutHao(x) + '</div>' : '') +
    '</div>' +
    (thieu && KHM.d.quyen.mua ? '<div class="khm-cot"><input class="tin khm-o" data-khmsl="' + h(x.ma) + '" inputmode="decimal" data-sl="1" value="' + h(slChuoi(so)) + '"' +
      ' style="' + (sua ? 'border-color:#0B7C93;font-weight:700' : '') + '" aria-label="Số mua ' + h(x.ten) + '">' +
      '<div class="khm-dv">' + h(khmDonViMua(x)) + '</div></div>' : '') +
    '</div></div>';
}

function khmTheBtp(x) {
  return '<div class="khsx-the"><div class="li" style="align-items:flex-start;min-height:44px">' + anhMon(x.anh) +
    '<div class="lt"><div class="l1" style="white-space:normal;word-break:break-word">' + h(x.ten) + '</div>' +
    '<div class="khm-phu">Cần ' + kl(x.can, x.dvt) + ' · tồn ' + kl(x.ton, x.dvt) + '</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:6px">' + khmChips('btp', x) + '</div>' +
    (x.trang_thai === 'lam' ? '<div class="khm-phu" style="margin-top:5px">Khoảng ' + num(Math.round(x.so_me * 10) / 10) +
      ' lần công thức, mỗi lần ra ' + kl(x.me, x.dvt) + '</div>' : '') +
    ((x.dung_cho || []).length ? '<div class="khm-phu" style="margin-top:3px">Dùng cho ' + h(x.dung_cho.join(', ')) + '</div>' : '') +
    '</div></div></div>';
}

function khmDuocNhapDb() { var d = KHM.d; return !!(d && d.quyen.du_ban && d.mua && !d.mua.da_dong); }

function khmTheDb(x) {
  return '<div class="khsx-the"><div class="li" style="align-items:flex-start;min-height:44px">' + anhMon(x.anh) +
    '<div class="lt"><div class="l1" style="white-space:normal;word-break:break-word">' + h(x.ten) + '</div>' +
    '<div class="khm-phu">' + (x.la_hop ? 'Hộp, bánh bên trong tính theo định mức'
      : 'Bếp đã làm ' + num(x.da_lam) + (x.tu_hop ? ' · nằm trong hộp ' + num(x.tu_hop) : '') + ' · còn phải làm ' + num(x.can_lam)) + '</div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:5px;margin-top:6px">' + khmChips('db', x) + '</div>' +
    (x.co_du_ban && x.du_ban_boi ? '<div class="khm-phu" style="margin-top:5px">' + h(x.du_ban_boi) + ' nhập ' + h(dmy(x.du_ban_luc).slice(0, 5)) + '</div>' : '') +
    '</div>' +
    '<div class="khm-cot"><input class="tin khm-o" data-khmdb="' + h(x.ma) + '" inputmode="numeric" data-sl="nguyen" value="' + (x.co_du_ban ? h(slChuoi(x.du_ban)) : '') + '"' +
    (khmDuocNhapDb() ? '' : ' disabled') + ' placeholder="Số" aria-label="Dự bán ' + h(x.ten) + '"><div class="khm-dv">dự bán</div></div>' +
    '</div></div>';
}

/* ---------- Bảng trên màn rộng ---------- */
/* Ô tên của bảng: ảnh món (hoặc ô giữ chỗ) đứng trước tên như thẻ trên điện thoại. */
function khmOTen(x, phu) {
  return '<td class="ten"><div class="khm-oten">' + anhMon(x.anh) + '<div>' + h(x.ten) + (phu ? '<small>' + h(phu) + '</small>' : '') + '</div></div></td>';
}
function khmBang(tab, ds) {
  var dau, dong;
  if (tab === 'nvl') {
    dau = ['Nguyên liệu', 'Trạng thái', 'Cần cả mùa', 'Hao sơ chế', 'Tồn Kho tổng', 'Chờ về', 'Đã xin mua', 'Còn thiếu', 'Số mua', 'Đơn vị mua', 'Tạm tính'];
    dong = function (x) {
      var thieu = x.trang_thai === 'thieu', tien = khmTien(x, KHM.sua);
      return khmOTen(x, (x.dung_cho || []).length ? 'Dùng cho ' + x.dung_cho.join(', ') : '') +
        '<td class="tr">' + khmChips('nvl', x) + '</td><td>' + kl(x.hao > 0 ? x.can_hao : x.can, x.dvt) + (x.hao > 0 ? '<small class="khm-nho">công thức ' + kl(x.can, x.dvt) + '</small>' : '') +
        '</td><td class="tr">' + khmNutHao(x) + '</td><td>' + kl(x.ton, x.dvt) + '</td><td>' +
        (x.cho_ve > 0 ? kl(x.cho_ve, x.dvt) : '') + '</td><td>' + (x.cho_duyet > 0 ? kl(x.cho_duyet, x.dvt) : '') + '</td><td>' + (thieu ? kl(x.thieu, x.dvt) : '') + '</td><td>' +
        (thieu && KHM.d.quyen.mua ? '<input class="tin" data-khmsl="' + h(x.ma) + '" inputmode="decimal" data-sl="1" value="' + h(slChuoi(khmSoMua(x, KHM.sua))) +
          '" aria-label="Số mua ' + h(x.ten) + '">' : '') + '</td><td class="tr">' + (thieu ? h(khmDonViMua(x)) : '') + '</td>' +
        '<td>' + (thieu && tien != null ? '<span data-khmtien="' + h(x.ma) + '">' + money(tien) + ' đ</span>' : '') + '</td>';
    };
  } else if (tab === 'btp') {
    dau = ['Bán thành phẩm', 'Trạng thái', 'Cần cả mùa', 'Tồn mọi kho', 'Làm thêm', 'Số lần công thức', 'Một lần ra'];
    dong = function (x) {
      return khmOTen(x, (x.dung_cho || []).length ? 'Dùng cho ' + x.dung_cho.join(', ') : '') +
        '<td class="tr">' + khmChips('btp', x) + '</td><td>' + kl(x.can, x.dvt) + '</td><td>' + kl(x.ton, x.dvt) + '</td><td>' +
        (x.trang_thai === 'lam' ? kl(x.lam, x.dvt) : '') + '</td><td>' + (x.trang_thai === 'lam' ? num(Math.round(x.so_me * 10) / 10) : '') + '</td><td>' + kl(x.me, x.dvt) + '</td>';
    };
  } else {
    dau = ['Bánh', 'Trạng thái', 'Dự bán cả mùa', 'Bếp đã làm', 'Nằm trong hộp', 'Còn phải làm', 'Người nhập'];
    dong = function (x) {
      return khmOTen(x, x.la_hop ? 'Hộp, bánh bên trong tính theo định mức' : '') +
        '<td class="tr">' + khmChips('db', x) + '</td><td><input class="tin" data-khmdb="' + h(x.ma) + '" inputmode="numeric" data-sl="nguyen" value="' +
        (x.co_du_ban ? h(slChuoi(x.du_ban)) : '') + '"' + (khmDuocNhapDb() ? '' : ' disabled') + ' placeholder="Số" aria-label="Dự bán ' + h(x.ten) + '"></td>' +
        '<td>' + num(x.da_lam) + '</td><td>' + (x.tu_hop ? num(x.tu_hop) : '') + '</td><td>' + num(x.can_lam) + '</td>' +
        '<td class="tr">' + (x.co_du_ban ? h((x.du_ban_boi || '') + ' ' + dmy(x.du_ban_luc).slice(0, 5)) : '') + '</td>';
    };
  }
  return '<table class="khm-bang"><thead><tr>' + dau.map(function (t, i) { return '<th' + (i === 1 || (tab === 'nvl' && (i === 3 || i === 9)) || (tab === 'db' && i === 6) ? ' class="tr"' : '') + '>' + h(t) + '</th>'; }).join('') +
    '</tr></thead><tbody>' + ds.map(function (x) { return '<tr>' + dong(x) + '</tr>'; }).join('') + '</tbody></table>';
}

function khmDsTab(tab) { var d = KHM.d || {}; return tab === 'nvl' ? (d.nvl || []) : tab === 'btp' ? (d.btp || []) : (d.banh || []); }

function khmRong(tab) {
  if (tab === 'nvl') return 'Chưa có nguyên liệu nào. Nhập Dự bán cho ít nhất một bánh có công thức thì máy tính ra ngay.';
  if (tab === 'btp') return 'Chưa có bán thành phẩm nào. Nhập Dự bán cho ít nhất một bánh có công thức thì máy tính ra ngay.';
  return 'Mùa này chưa có sản phẩm. Thêm sản phẩm ở màn Kiểm bánh theo mùa trước.';
}

function khmThan(tab) {
  var tat = khmDsTab(tab), ds = khmLoc(tab, tat, KHM.loc[tab], KHM.tim);
  if (!tat.length) return '<div class="emp"><div class="e1">📋</div><div class="e2">' + h(khmRong(tab)) + '</div></div>';
  if (!ds.length) return '<div class="emp" style="padding:20px"><div class="e2">Không có dòng nào khớp. Bỏ bớt chữ tìm hoặc chọn chip Tất cả.</div></div>';
  if (khmLaRong()) return khmBang(tab, ds);
  return '<div class="lst">' + ds.map(tab === 'nvl' ? khmTheNvl : tab === 'btp' ? khmTheBtp : khmTheDb).join('') + '</div>';
}

/* THUẦN: các ý cần nhắc, mỗi ý vài chữ (AGENTS 2b.17: khối đọc không lấn khối bấm). */
function khmDsNhac(t) {
  var ra = [];
  t = t || {};
  if ((t.chua_du_ban || []).length) ra.push(t.chua_du_ban.length + ' bánh chưa có dự bán');
  if ((t.thieu_cong_thuc || []).length) ra.push(t.thieu_cong_thuc.length + ' bánh chưa có công thức');
  if ((t.cong_thuc_nhap || []).length) ra.push(t.cong_thuc_nhap.length + ' bánh tính theo công thức nháp');
  if ((t.thieu_vo || []).length) ra.push(t.thieu_vo.length + ' bánh chưa có hộp, túi trong công thức');
  return ra;
}

/* Một dòng nhắc ở trên danh sách; ở tab Dự bán thì nói rõ việc cần làm. */
function khmNhac(d) {
  var ds = khmDsNhac(d.tong);
  if (!ds.length) return '';
  if (KHM.tab !== 'db') return '<button type="button" class="khm-nhac" data-khmtab="db">⚠️ ' + h(ds.join(', ')) + '. Bấm để xem.</button>';
  return '<div class="khm-nhac">Bánh chưa nhập dự bán thì chưa tính vào kế hoạch. Bánh chưa có công thức thì Bếp lập ở màn Đề xuất công thức.</div>';
}

function khmNutTao() {
  var m = khmSeMua(KHM.d, KHM.sua);
  return '🧾 Tạo yêu cầu mua ' + m.ds.length + ' món' + (khmLaRong() && m.tien ? ' · ' + money(m.tien) + ' đ' : '');
}

function khmTieuDe() { return (KHM.d && !KHM.d.quyen.mua) ? 'Dự bán cả mùa' : 'Kế hoạch mua hàng'; }

/* Trả false khi lượt tải này đã bị một lượt tải mới hơn (hoặc mùa khác) vượt:
   câu trả lời về muộn không được ghi đè dữ liệu mới hơn đang trên màn. */
async function khmTai() {
  /* KHM.soGhi tăng mỗi lần ghi xong lên máy chủ (lưu Dự bán, Nhập Excel). Lượt tải ghi
     lại số đó LÚC BẮT ĐẦU; về tới nơi thì KHM.daTai nhận số ấy. Kế hoạch trên màn là số
     cuối khi và chỉ khi KHM.daTai === KHM.soGhi (xem khmChuaTinh). Lượt tải lỗi hay bị
     vượt không đổi KHM.daTai, nên màn vẫn biết mình chưa tính lại (Codex #816 vòng 7). */
  var luot = ++KHM.luotTai, mua = KHM.mua || '', soGhi = KHM.soGhi;
  var d = await api('vagabond.ke_hoach_mua.xem', { mua: mua });
  if (luot !== KHM.luotTai || mua !== (KHM.mua || '')) return false;
  KHM.daTai = soGhi;
  KHM.d = d;
  KHM.mua = KHM.d.mua ? KHM.d.mua.name : null;
  if (!KHM.d.quyen.mua) KHM.tab = 'db';
  /* Số mua vừa nhập từ Excel chờ ở KHM.choSua: lượt tải NÀO của đúng mùa về trước thì
     lượt đó áp, kể cả khi lượt tải của chính Nhập Excel bị lượt khác vượt (Codex #816 vòng 3).
     Đang đứng ở mùa khác thì giữ nguyên, chờ lượt tải của đúng mùa đó. */
  if (KHM.choSua && KHM.choSua.mua === KHM.mua) {
    Object.keys(KHM.choSua.sua).forEach(function (k) { KHM.sua[k] = KHM.choSua.sua[k]; });
    KHM.choSua = null;
  }
  KHM.sua = khmGiuSua(KHM.sua, KHM.d);
  if (khmKhoiPhuc) { if (khmKhoiPhuc.mua === KHM.mua) KHM.sua = khmGiuSua(khmKhoiPhuc.sua, KHM.d); khmKhoiPhuc = null; }
  return true;
}

/* Chữ đang có trong mô hình của một ô Dự bán (để biết ô nào người dùng đang gõ dở). */
function khmChuDb(ma) {
  var x = ((KHM.d || {}).banh || []).filter(function (y) { return y.ma === ma; })[0];
  return x && x.co_du_ban ? slChuoi(x.du_ban) : '';
}

/* Vẽ lại màn sau một lượt tải nền mà KHÔNG làm mất gì người dùng đang gõ:
   các ô Dự bán gõ dở (khác số trên máy, chưa kịp lưu) được điền lại nguyên chữ,
   ô đang đứng (Dự bán, Số mua, ô tìm) được trả lại con trỏ. Ô Dự bán gõ dở vẫn
   còn "dở" nên lúc rời ô máy lưu như thường. */
/* KHM.nenDb: chữ của từng ô Dự bán ĐÚNG NHƯ ĐANG VẼ trên màn (ghi lúc vẽ, cập nhật khi
   lưu xong một ô). Ô "đang gõ dở" là ô có chữ khác số đang vẽ, không so với mô hình:
   lượt tải lại (sau lưu, sau Nhập Excel) đổi mô hình trước khi màn kịp vẽ lại. */
function khmNenDb() {
  var nen = {};
  ((KHM.d && KHM.d.banh) || []).forEach(function (y) { nen[y.ma] = khmChuDb(y.ma); });
  return nen;
}
function khmODo(o) {
  var ma = o.getAttribute('data-khmdb'), nen = KHM.nenDb || {};
  return String(o.value == null ? '' : o.value).trim() !== (ma in nen ? nen[ma] : khmChuDb(ma));
}
function khmCoODo() { return Array.prototype.some.call(document.querySelectorAll('[data-khmdb]'), khmODo); }
async function khmVeLaiGiuO() {
  var dang = document.activeElement, lay = function (o, k) { return o && o.getAttribute ? o.getAttribute(k) : null; };
  var giu = lay(dang, 'data-khmdb') ? '[data-khmdb="' + lay(dang, 'data-khmdb') + '"]'
    : lay(dang, 'data-khmsl') ? '[data-khmsl="' + lay(dang, 'data-khmsl') + '"]' : (dang && dang.id === 'khmTim' ? '#khmTim' : '');
  var dau = null, cuoi = null;
  try { if (giu) { dau = dang.selectionStart; cuoi = dang.selectionEnd; } } catch (e) { }
  var doDang = [];
  Array.prototype.forEach.call(document.querySelectorAll('[data-khmdb]'), function (o) {
    var ma = o.getAttribute('data-khmdb'), chu = String(o.value == null ? '' : o.value);
    if (khmODo(o)) doDang.push({ ma: ma, chu: chu, vien: o.style ? o.style.borderColor : '' });
  });
  await scrKeHoachMua(null, 1);
  doDang.forEach(function (x) {
    var o = document.querySelector('[data-khmdb="' + x.ma + '"]');
    if (o) { o.value = x.chu; if (x.vien) o.style.borderColor = x.vien; }
  });
  if (giu) {
    var moi = document.querySelector(giu);
    if (moi && moi !== document.activeElement) { moi.focus(); try { if (dau != null) moi.setSelectionRange(dau, cuoi); } catch (e2) { } }
  }
}

/* cho: { mua, tab } khi mở từ màn khác; giu: vẽ lại không tải. */
async function scrKeHoachMua(cho, giu) {
  khmCss();
  /* Rời màn trong lúc chờ máy chủ thì lượt vẽ về muộn không được vẽ đè màn đang đứng
     (vgbManNay, phần 01). Hai lượt tải của chính màn này thì KHM.luotTai phân xử. */
  var conMan = vgbManNay();
  if (cho && cho.mua && cho.mua !== KHM.mua) { KHM.mua = cho.mua; KHM.d = null; KHM.sua = {}; }
  if (cho && cho.tab) KHM.tab = cho.tab;
  if (!giu || !KHM.d) {
    frame('Kế hoạch mua hàng', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang tính kế hoạch cả mùa...</div></div>');
    var moiNhat;
    try { moiNhat = await khmTai(); }
    catch (e) {
      if (!conMan()) return;
      frame('Kế hoạch mua hàng', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div></div>');
      return;
    }
    /* Lượt tải này đã bị lượt mới hơn vượt: để lượt mới hơn vẽ. */
    if (!moiNhat || !conMan()) return;
  }
  var d = KHM.d, t = d.tong || {};
  KHM.nenDb = khmNenDb();
  if (!d.mua) {
    frame(khmTieuDe(), '<div class="emp"><div class="e1">🗓️</div><div class="e2">Chưa có mùa vụ nào. Sales lập mùa ở màn Kiểm bánh theo mùa, thêm sản phẩm rồi quay lại đây.</div></div>');
    return;
  }
  if (!KHM.ngay || KHM.ngay < today()) KHM.ngay = addDays(today(), 3);
  var tabs = d.quyen.mua ? [['nvl', 'Nguyên liệu'], ['btp', 'Bán thành phẩm'], ['db', 'Dự bán']] : [['db', 'Dự bán']];
  var tab = KHM.tab, tat = khmDsTab(tab);
  var rong = khmLaRong();
  var nutExcel = '<div class="khm-nut"><button class="btn gh" id="khmXuat">⬇️ Xuất Excel</button>' +
    (khmDuocNhapDb() || d.quyen.mua ? '<button class="btn gh" id="khmNhap">⬆️ Nhập từ Excel</button>' : '') + '</div>';
  var html = '<div class="' + (rong ? 'khm-rong' : '') + '">' +
    ((d.cac_mua || []).length > 1 ? '<div style="margin-bottom:8px">' + locGon([{ ten: 'Mùa', phai: 1, html: '<div class="chips">' + d.cac_mua.map(function (m) {
      return '<button type="button" class="chip' + (m.name === d.mua.name ? ' on' : '') + '" data-khmmua="' + h(m.name) + '" style="min-height:44px">' + h(m.ten_mua || m.name) + '</button>';
    }).join('') + '</div>' }]) + '</div>' : '<div style="font-size:15px;font-weight:700;margin:0 2px 8px">' + h(d.mua.ten_mua || d.mua.name) + '</div>') +
    '<div class="khm-dau">' + (tabs.length > 1 ? '<div class="khm-cuon" style="flex:1 1 auto">' + tabs.map(function (x) {
      return '<button type="button" class="chip' + (tab === x[0] ? ' on' : '') + '" data-khmtab="' + x[0] + '" style="min-height:44px;font-weight:700;flex:none">' + h(x[1]) + ' ' + khmDsTab(x[0]).length + '</button>';
    }).join('') + '</div>' : '') + (rong ? nutExcel : '') + '</div>' +
    (d.quyen.mua && tab !== 'db' ? '<div class="khm-tom"><div><b style="color:' + (t.so_thieu ? '#b3261e' : '#0b5c33') + '">' + num(t.so_thieu || 0) + ' món</b><span>còn thiếu</span></div>' +
      '<div><b>' + money(t.tien || 0) + ' đ</b><span>tạm tính phải mua</span></div>' +
      '<div><b>' + num(t.so_btp_lam || 0) + ' món</b><span>phải làm thêm</span></div></div>' : '') +
    khmNhac(d) +
    '<div style="margin-bottom:9px">' + locGon([{ ten: 'Trạng thái', tap: KHM.loc[tab] || '', html: '<div class="chips">' + khmDsLoc(tab, tat).filter(function (c) { return !c.k || c.n; }).map(function (c) {
      return '<button type="button" class="chip' + (KHM.loc[tab] === c.k ? ' on' : '') + '" data-khmloc="' + c.k + '" style="min-height:44px;flex:none">' + h(c.t) + ' ' + c.n + '</button>';
    }).join('') + '</div>' }]) + '</div>' +
    vgbOTim('khmTim', tat.length, '🔎 Gõ tên ' + (tab === 'db' ? 'bánh' : tab === 'btp' ? 'bán thành phẩm hoặc bánh dùng nó' : 'nguyên liệu hoặc bánh dùng nó')) +
    (tab === 'db' && d.mua.da_dong ? '<div class="khm-nhac">Mùa này đã đóng nên không sửa dự bán nữa.</div>' : '') +
    '<div id="khmThan">' + khmThan(tab) + '</div>' +
    (tab === 'nvl' ? '<div class="khm-phu" style="margin:10px 2px 0">Còn thiếu = cần cả mùa (đã cộng hao sơ chế) trừ tồn Kho tổng (bao bì trừ tồn mọi kho), trừ hàng đang chờ về, trừ yêu cầu mua đang chờ. ' +
      'Tồn tính chung với bánh bán hằng ngày. Số mua đã làm tròn lên theo đơn vị mua, sửa được.' +
      (t.so_chua_gia ? ' Tạm tính chưa gồm ' + t.so_chua_gia + ' món chưa có giá mua.' : '') + '</div>' : '') +
    (rong ? '' : nutExcel) + '</div>';
  var coNut = tab === 'nvl' && d.quyen.mua && (t.so_thieu || 0) > 0;
  var b = frame(khmTieuDe(), html, {
    taiLai: function () { KHM.d = null; return scrKeHoachMua(); },
    footer: coNut ? '<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><label style="display:flex;align-items:center;gap:8px;flex:' + (rong ? '0 0 auto' : '1 1 100%') + ';font-size:13px;color:#344054">Cần hàng ngày' +
      '<input class="tin" type="date" id="khmNgay" min="' + today() + '" value="' + h(KHM.ngay) + '" style="margin:0;min-height:44px;flex:1;min-width:150px"></label>' +
      '<button class="btn gr" id="khmTao" style="margin:0;flex:1 1 200px;min-height:44px">' + h(khmNutTao()) + '</button></div>' : ''
  });
  khmNoi(b);
}

function khmVeThan(b) {
  var k = b.querySelector('#khmThan');
  if (k) k.innerHTML = khmThan(KHM.tab);
}

function khmNoi(b) {
  /* Chip đang chọn nằm khuất bên phải hàng cuộn thì kéo vào tầm nhìn. */
  Array.prototype.forEach.call(b.querySelectorAll('.khm-cuon .chip.on'), function (c) {
    try { c.parentNode.scrollLeft = Math.max(0, c.offsetLeft - c.parentNode.offsetLeft - 8); } catch (e) { }
  });
  var oTim = b.querySelector('#khmTim');
  if (oTim) {
    oTim.value = KHM.tim || '';
    /* Gõ tìm chỉ vẽ lại khối danh sách, ô tìm giữ con trỏ. */
    oTim.oninput = function () { KHM.tim = oTim.value; khmVeThan(b); };
  }
  b.oninput = function (e) {
    var o = e.target, ma = o.getAttribute && o.getAttribute('data-khmsl');
    if (!ma) return;
    var v = khmDocSo(o.value);
    KHM.sua[ma] = (v == null || isNaN(v)) ? null : v;
    /* Gõ tay SAU khi nhập Excel thì số gõ tay thắng số của tệp còn đang chờ áp. */
    if (KHM.choSua && KHM.choSua.sua) delete KHM.choSua.sua[ma];
    o.style.borderColor = (v != null && isNaN(v)) ? '#b3261e' : '';
    var x = (KHM.d.nvl || []).filter(function (y) { return y.ma === ma; })[0];
    var ot = b.querySelector('[data-khmtien="' + ma + '"]');
    if (x && ot) { var tn = khmTien(x, KHM.sua); ot.textContent = tn == null ? '' : money(tn) + ' đ'; }
    var nut = document.getElementById('khmTao');
    if (nut) nut.textContent = khmNutTao();
  };
  /* Dự bán lưu ngay khi rời ô (sự kiện change), không cần nút Lưu riêng. */
  b.onchange = function (e) {
    var o = e.target, ma = o.getAttribute && o.getAttribute('data-khmdb');
    if (ma) khmLuuDb(o, ma);
  };
  b.onclick = function (e) {
    var t;
    if ((t = e.target.closest('[data-khmtab]'))) { KHM.tab = t.getAttribute('data-khmtab'); KHM.tim = ''; return scrKeHoachMua(null, 1); }
    if ((t = e.target.closest('[data-khmloc]'))) { KHM.loc[KHM.tab] = t.getAttribute('data-khmloc') || ''; return scrKeHoachMua(null, 1); }
    if ((t = e.target.closest('[data-khmmua]'))) { KHM.mua = t.getAttribute('data-khmmua'); KHM.d = null; KHM.sua = {}; return scrKeHoachMua(); }
    if ((t = e.target.closest('[data-khmhao]'))) return khmSuaHao(t.getAttribute('data-khmhao'));
    if (e.target.closest('#khmXuat')) return khmXuat();
    if (e.target.closest('#khmNhap')) return khmNhapExcel();
  };
  /* Nút ở thanh đáy nằm ngoài thân màn: gắn thẳng vào nút. */
  var tao = document.getElementById('khmTao');
  if (tao) tao.onclick = khmTao;
  var ng = document.getElementById('khmNgay');
  if (ng) ng.onchange = function () { KHM.ngay = ng.value || ''; };
}

async function khmLuuDb(o, ma) {
  var x = ((KHM.d && KHM.d.banh) || []).filter(function (y) { return y.ma === ma; })[0];
  if (!x) return;
  var v = khmDocSo(o.value, true);
  if (v != null && isNaN(v)) { o.style.borderColor = '#b3261e'; return toast('Dự bán là số nguyên từ 0 trở lên.', 4000); }
  /* So với số CUỐI CÙNG đang chờ lưu của chính ô này nếu có (sửa 5 thành 12 rồi về 5 khi
     lượt lưu 12 chưa xong thì 5 vẫn phải được lưu), không thì so với mô hình
     (Codex #816 vòng 5). */
  var khoa = (KHM.mua || '') + '|' + ma, cho = KHM.choDb[khoa];
  var dang = cho ? cho.v : (x.co_du_ban ? x.du_ban : null);
  if (v === dang) return;
  var soCho = ++KHM.soCho;
  KHM.choDb[khoa] = { v: v, n: soCho };
  o.style.borderColor = '';
  /* KHM.dangGhi đếm các lượt lưu CÒN CHỜ máy chủ. Nhiều ô lưu nối nhau có thể về ngược
     thứ tự, nên máy tải lại kế hoạch khi lượt lưu CUỐI CÙNG HOÀN TẤT (đếm về 0), không
     phải khi lượt khởi động sau cùng về (Codex #816 vòng 4). */
  var mua = KHM.mua, hong = null;
  KHM.dangGhi++;
  /* Các lượt lưu xếp hàng, lượt sau chỉ gửi khi lượt trước đã xong: máy chủ nhận đúng
     thứ tự người dùng gõ, kể cả khi sửa cùng một ô hai lần liền nhau. */
  var gui = function () { return api('vagabond.ke_hoach_mua.luu_du_ban', { mua: mua, dong: JSON.stringify([{ ma: ma, du_ban: v == null ? '' : v }]) }); };
  var luot = (KHM.hangLuu || Promise.resolve()).then(gui, gui);
  KHM.hangLuu = luot.then(function () { }, function () { });
  try { await luot; } catch (er) { hong = er; }
  KHM.dangGhi--;
  if (KHM.choDb[khoa] && KHM.choDb[khoa].n === soCho) delete KHM.choDb[khoa];
  if (hong) { o.style.borderColor = '#b3261e'; toast(errMsg(hong), 6000); }
  else {
    KHM.soGhi++;
    toast('Đã lưu dự bán ' + (x.ten || ''), 2500);
    /* Số vừa lưu vào mô hình ĐANG DÙNG (mô hình có thể đã được một lượt tải khác thay),
       để ô này không còn bị coi là đang gõ dở. */
    if (mua === KHM.mua) {
      var y = ((KHM.d && KHM.d.banh) || []).filter(function (z) { return z.ma === ma; })[0];
      if (y) { y.co_du_ban = v == null ? 0 : 1; y.du_ban = v == null ? null : v; }
      if (KHM.nenDb) KHM.nenDb[ma] = v == null ? '' : String(v);
    }
  }
  return khmTaiBu();
}

/* v881 Sửa phần trăm hao sơ chế của một nguyên liệu. Hỏi bằng hộp (không phải ô gõ ngay
   trên dòng) nên không có chữ gõ dở phải giữ khi màn vẽ lại. Lượt ghi đi chung hàng đợi
   và bộ đếm với Dự bán: còn ghi hay chưa tính lại thì các nút Tạo yêu cầu mua, Xuất,
   Nhập Excel bị chặn (khmConGhi), ghi xong thì khmTaiBu tính lại kế hoạch. */
async function khmSuaHao(ma) {
  if (khmConGhi()) return;
  var x = ((KHM.d && KHM.d.nvl) || []).filter(function (y) { return y.ma === ma; })[0];
  if (!x || !KHM.d.quyen.mua) return;
  var cu = Number(x.hao) || 0;
  /* Đọc NGUYÊN chữ người dùng gõ (hoiChu), không dùng hoiSo: hoiSo là bộ đọc số tiền,
     xoá mọi ký tự không phải chữ số nên -5 thành 5 và 2,5 thành 25 (Codex #836). Chữ
     sai thì hộp giữ lại và báo ngay dưới ô. */
  var chu = await hoiChu('Hao sơ chế: ' + (x.ten || ''), 'Phần trăm mất khi sơ chế (gọt vỏ, bỏ hạt, lọc), số từ 0 tới 100. Gõ 0 là không cộng hao.',
    cu ? String(cu).replace('.', ',') : '', { goi_y: '0', kiem: function (c) { return isNaN(khmDocHao(c)) ? 'Hao sơ chế là số từ 0 tới 100, ví dụ 8 hoặc 2,5.' : ''; } });
  if (chu === null) return;
  var v = khmDocHao(chu);
  if (isNaN(v) || v === cu) return;
  var hong = null;
  KHM.dangGhi++;
  var gui = function () { return api('vagabond.ke_hoach_mua.luu_hao', { ma: ma, hao: v }); };
  var luot = (KHM.hangLuu || Promise.resolve()).then(gui, gui);
  KHM.hangLuu = luot.then(function () { }, function () { });
  try { await luot; } catch (er) { hong = er; }
  KHM.dangGhi--;
  if (hong) toast(errMsg(hong), 6000);
  else { KHM.soGhi++; toast('Đã lưu hao sơ chế ' + (x.ten || '') + ': ' + num(v) + '%', 2500); }
  return khmTaiBu();
}

/* MỘT chỗ duy nhất tính lại kế hoạch sau khi lưu Dự bán (Codex #816 vòng 6).
   Gọi sau MỖI lượt lưu xong. Chỉ một vòng chạy tại một thời điểm (KHM.dangTaiBu); lượt
   lưu xong trong lúc vòng đang chờ chỉ tăng KHM.soGhi, vòng thấy lệch sẽ tải thêm. Vòng
   luôn tải mùa ĐANG ĐỨNG (khmTai đọc KHM.mua lúc gọi), nên đổi mùa giữa chừng thì lượt
   tải bù là của mùa mới; lời đáp của mùa cũ khmTai tự bỏ. Còn lượt lưu đang chờ thì
   vòng nghỉ, lượt lưu cuối cùng xong sẽ gọi lại. */
async function khmTaiBu() {
  if (KHM.dangTaiBu) return;
  KHM.dangTaiBu = 1;
  var moiNhat = false;
  try {
    while (khmChuaTinh() && KHM.dangGhi === 0) {
      var ve;
      try { ve = await khmTai(); }
      catch (e) { toast('Chưa tính lại được kế hoạch: ' + errMsg(e) + ' Bấm nút tải lại ở đầu màn để thử lại.', 7000); break; }
      /* Bị lượt tải khác vượt (bấm làm mới, đổi mùa): xét lại điều kiện của vòng. Lượt
         kia mà đã gồm mọi lần ghi thì vòng dừng; chưa thì vòng tải tiếp cho mùa đang đứng. */
      if (ve) moiNhat = true;
    }
  } finally { KHM.dangTaiBu = 0; }
  if (!moiNhat) return;
  /* Vừa nhập Số mua từ Excel thì sang tab Nguyên liệu; còn ô Dự bán đang gõ dở thì ở lại
     tab đang đứng để không mất số đang gõ. */
  if (KHM.sangNvl) { if (KHM.sangNvl === KHM.mua && !khmCoODo()) KHM.tab = 'nvl'; KHM.sangNvl = null; }
  /* Vẽ lại bằng hàm giữ nguyên chữ đang gõ; rời màn rồi thì không vẽ. */
  if (document.getElementById('khmThan')) return khmVeLaiGiuO();
  /* Người dùng vừa bấm làm mới: lượt tải của nút đó bị lượt này vượt nên không
     vẽ, màn còn đứng ở khung "Đang tính". Vẽ bằng dữ liệu mới nhất vừa về. */
  if (VGB_TD === 'Kế hoạch mua hàng') return scrKeHoachMua(null, 1);
}

/* Đã có lần ghi lên máy chủ mà kế hoạch trên màn chưa được tải lại sau lần ghi đó. */
function khmChuaTinh() { return KHM.daTai !== KHM.soGhi; }

/* Còn lượt lưu Dự bán chưa xong thì kế hoạch trên màn chưa phải số cuối: chưa cho tạo
   yêu cầu mua, xuất hay nhập Excel. */
function khmConGhi() {
  if (KHM.dangGhi > 0 || KHM.dangTaiBu) { toast('Máy đang lưu dự bán và tính lại kế hoạch. Chờ một chút rồi bấm lại.', 4000); return true; }
  /* Đã ghi xong nhưng lượt tính lại bị lỗi: số trên màn là số cũ, chưa cho dùng. */
  if (khmChuaTinh()) { toast('Kế hoạch chưa tính lại được sau lần lưu vừa rồi. Bấm nút tải lại ở đầu màn rồi thử lại.', 6000); return true; }
  return false;
}

async function khmTao() {
  if (khmConGhi()) return;
  var m = khmSeMua(KHM.d, KHM.sua);
  var sai = Object.keys(KHM.sua).filter(function (k) { return KHM.sua[k] == null; });
  if (document.querySelector('[data-khmsl][style*="b3261e"]') || sai.length) return toast('Có ô Số mua gõ chưa đúng (viền đỏ). Sửa thành số rồi bấm lại.', 5000);
  if (!m.ds.length) return toast('Chưa có món nào có số mua lớn hơn 0.', 4000);
  if (!KHM.ngay || KHM.ngay < today()) return toast('Chọn ngày cần hàng từ hôm nay trở đi.', 4000);
  if (!await hoiCo('Tạo yêu cầu mua?', m.ds.length + ' nguyên liệu, tạm tính ' + money(m.tien) + ' đ' + (m.chuaGia ? ' (chưa gồm ' + m.chuaGia + ' món chưa có giá)' : '') +
    ', cần hàng ngày ' + dmy(KHM.ngay) + '.\n\nMáy lập một phiếu yêu cầu mua đã gửi. Phiếu chờ ở màn Gom yêu cầu mua, Thu mua chốt đơn như thường.', 'Tạo yêu cầu mua')) return;
  busy(1);
  var r, conMan = vgbManNay();
  try { r = await api('vagabond.ke_hoach_mua.tao_yeu_cau_mua', { mua: KHM.mua, dong: JSON.stringify(m.ds), ngay_can: KHM.ngay }); }
  catch (e) {
    busy(0);
    baoTin(errMsg(e), 'Chưa tạo được yêu cầu mua');
    KHM.d = null;
    return conMan() ? scrKeHoachMua() : null;
  }
  busy(0);
  KHM.sua = {}; KHM.d = null;
  toast('Đã tạo yêu cầu mua ' + r.phieu + ' gồm ' + r.so_mon + ' món. Mở Gom yêu cầu mua để chốt đơn.', 7000);
  return conMan() ? scrKeHoachMua() : null;
}

async function khmXuat() {
  if (khmConGhi()) return;
  busy(1);
  try { var r = await api('vagabond.ke_hoach_mua.xuat_excel', { mua: KHM.mua }); bcTaiVe(r.ten_file, r.b64, r.kieu); }
  catch (e) { toast(errMsg(e), 6000); }
  finally { busy(0); }
}

/* THUẦN: lời tóm tắt lượt soát tệp Excel, để người dùng đọc trước khi đồng ý. */
function khmTomTatNhap(thu) {
  var ra = [];
  if ((thu.du_ban || []).length) {
    ra.push('Dự bán đổi ' + thu.du_ban.length + ' bánh:\n' + thu.du_ban.slice(0, 8).map(function (x) {
      return '• ' + x.ten + ': ' + (x.cu == null ? 'chưa nhập' : num(x.cu)) + ' thành ' + num(x.moi);
    }).join('\n') + (thu.du_ban.length > 8 ? '\n• và ' + (thu.du_ban.length - 8) + ' bánh nữa' : ''));
  }
  var n = Object.keys(thu.sua || {}).length;
  if (n) ra.push('Số mua đổi ' + n + ' nguyên liệu. Máy điền vào ô, chưa tạo yêu cầu mua.');
  (thu.bo_qua || []).forEach(function (s) { ra.push(s); });
  if (thu.so_loi) ra.push(thu.so_loi + ' dòng lỗi:\n' + (thu.loi || []).slice(0, 8).join('\n'));
  return ra.join('\n\n');
}

function khmNhapExcel() {
  if (khmConGhi()) return;
  var inp = document.createElement('input');
  inp.type = 'file';
  inp.accept = '.xlsx';
  inp.onchange = async function () {
    var f = inp.files && inp.files[0];
    if (!f) return;
    var b64 = await new Promise(function (ok) {
      var fr = new FileReader();
      fr.onload = function () { ok(String(fr.result).split(',')[1] || ''); };
      fr.readAsDataURL(f);
    });
    var mua = KHM.mua, thu;
    busy(1);
    try { thu = await api('vagabond.ke_hoach_mua.nhap_excel', { mua: mua, b64: b64, that_su: 0 }); }
    catch (e) { busy(0); return baoTin(errMsg(e), 'Chưa đọc được tệp'); }
    busy(0);
    var soSua = Object.keys(thu.sua || {}).length, tom = khmTomTatNhap(thu);
    if (thu.so_loi) return baoTin(tom + '\n\nMáy chưa ghi gì. Sửa các dòng lỗi trong tệp rồi nhập lại.', 'Tệp còn lỗi');
    if (!(thu.du_ban || []).length && !soSua) return baoTin('Tệp không có số nào khác với số đang có trên màn.' + (tom ? '\n\n' + tom : ''), 'Không có gì để nhập');
    if (!await hoiCo('Nhập từ Excel', tom, 'Nhập')) return;
    if ((thu.du_ban || []).length) {
      busy(1);
      try { thu = await api('vagabond.ke_hoach_mua.nhap_excel', { mua: mua, b64: b64, that_su: 1 }); }
      catch (e2) { busy(0); return baoTin(errMsg(e2), 'Chưa nhập được'); }
      busy(0);
    }
    if (mua !== KHM.mua) return;
    /* Giữ mô hình đang hiện trong lúc chờ tải lại: màn đã mở lại thao tác, người dùng
       có thể gõ và rời một ô Dự bán khác ngay lúc này (Codex #816 vòng 2). */
    /* Số mua trong tệp chỉ điền vào ô của món còn thiếu SAU khi dự bán mới đã tính lại:
       gửi cho khmTai áp, để lượt tải nào về cũng không làm rơi. */
    if (soSua) KHM.choSua = { mua: mua, sua: thu.sua };
    toast('Đã nhập xong từ Excel.', 4000);
    /* Tính lại bằng cùng một vòng với lưu Dự bán (khmTaiBu): trong lúc chờ các nút đọc
       kế hoạch báo chờ, và mọi lượt lưu chen vào đều được tính đủ. */
    if (soSua) KHM.sangNvl = mua;
    KHM.soGhi++;
    return khmTaiBu();
  };
  inp.click();
}

/* ---------- Vagabond Atelier: app cá nhân của Thu mua (v890, #825) ----------

   Anh Việt duyệt giao diện 17/12/2026 (Vagabond-Atelier-Thu-mua-v884.jpg): phân hệ Thu mua có
   nhóm Vagabond Atelier dưới Nhà cung cấp, nút đen "+ Tạo app" bên phải tiêu đề nhóm. Màn Atelier:
   Thu mua > Tạo app (gõ câu) > Xem trước > sửa bằng lời > Lưu và ghim. App đã ghim mở từ khối
   "Ghim nghiệp vụ hay dùng" sẵn có trên trang chủ, tối đa 5 ô chung, đủ 5 thì cho lưu riêng hoặc
   chọn ô bỏ ghim, không tự thay ô.

   Màn chỉ VẼ. Đọc câu, kiểm cấu hình, tính tiền, kiểm quyền chủ app đều ở máy chủ
   (vagabond/atelier.py). Tệp phần 00-99 đã kín số nên màn nằm cuối phần Thu mua này. */
var ATL = { nhap: null, name: null, cau: [], luot: 0, kq: null, mo: null, dangLuu: false };

/* Ô ghim "AT:<app>" của người đang dùng: {khoá: {ten, loai, canh_bao}}. Máy chủ trả trong
   ghim.lay (chỉ app còn quyền) và trong danh sách của nhóm Atelier. */
var VGB_ATL = {};

function atlIc(loai) { return loai === 'app_ai' ? '✨' : loai === 'theo_doi_gia' ? '📉' : '📈'; }

/* Ghi các ô Atelier vào VGB_HUB để khối ghim vẽ được và vgbLocGhim không coi là ô mất quyền.
   `rieng` để vòng gom không kéo các ô này sang phân hệ Cài đặt. */
function vgbAtlHub() {
  for (var k in VGB_ATL) {
    var a = VGB_ATL[k];
    if (!a) continue;
    VGB_HUB[k] = { cnt: a.canh_bao ? 1 : 0, rieng: 1, ten: a.ten, mo: 'Vagabond Atelier', ic: atlIc(a.loai),
      html: vgbODong(k, atlIc(a.loai), a.ten, a.canh_bao || (a.chung ? 'App bộ phận chia sẻ, Vagabond Atelier' : 'App cá nhân, Vagabond Atelier')) };
  }
}

function atlNapO(ds) {
  (ds || []).forEach(function (a) {
    VGB_ATL['AT:' + a.name] = { ten: a.ten, loai: a.loai, canh_bao: a.canh_bao_chu || '' };
  });
  vgbAtlHub();
}

function atlDaGhim(k) { return !!(VGB_GHIM && VGB_GHIM.indexOf(k) >= 0); }

/* Ghim hoặc bỏ ghim một app. Đủ 5 ô thì hỏi: lưu riêng, hoặc chọn ô bỏ ghim. Không tự thay ô.
   Trả true nếu sau cùng trạng thái ghim đúng như muốn. */
async function atlGhim(k, bat) {
  if (!VGB_GHIM) {
    await vgbNapGhim();
    if (!VGB_GHIM) { toast('Chưa đọc được danh sách ghim từ máy chủ. Mở lại rồi thử lại.', 3600); return false; }
  }
  vgbAtlHub();
  vgbDonGhim();
  if (atlDaGhim(k) === !!bat) return true;
  if (bat && VGB_GHIM.length >= VGB_GHIM_TOI_DA) {
    var lc = [{ k: '__rieng', nhan: 'Lưu riêng, không ghim', mo_ta: 'App vẫn nằm trong nhóm Vagabond Atelier của Thu mua.' }];
    VGB_GHIM.forEach(function (g) {
      var o = VGB_HUB[g];
      lc.push({ k: g, nhan: 'Bỏ ghim ' + ((o && o.ten) || g), mo_ta: 'Bỏ ô này khỏi trang chủ, ghim app vừa lưu vào.', icon: (o && o.ic) || '' });
    });
    var bo = await hoiChon('Đã đủ ' + VGB_GHIM_TOI_DA + ' ô ghim', 'Trang chủ ghim tối đa ' + VGB_GHIM_TOI_DA +
      ' ô. Chọn một ô để bỏ ghim, hoặc lưu riêng không ghim.', lc, null);
    if (!bo || bo === '__rieng') return false;
    var ds = VGB_GHIM.filter(function (x) { return x !== bo; });
    ds.push(k);
    VGB_GHIM = vgbLocGhim(ds);
    vgbVeLaiGhim();
    await vgbCatGhim(VGB_GHIM);
    return atlDaGhim(k);
  }
  await vgbBatGhim(k);
  return atlDaGhim(k) === !!bat;
}

/* Nhóm Vagabond Atelier trong phân hệ Thu mua: tiêu đề, nút + Tạo app, danh sách app cá nhân. */
function atlKhoiNhom() {
  atlCss();
  return '<div class="sec atlsec"><span>Vagabond Atelier</span>' +
    '<button type="button" class="atlnut atlnut-nho" data-attao="1">+ Tạo app</button></div>' +
    '<div class="card" id="atlDs"><div class="atlmo">Đang tải app của bạn...</div></div>';
}

async function atlVeDsNhom() {
  var o = document.getElementById('atlDs');
  if (!o) return;
  var kq;
  try { kq = await api('vagabond.atelier.cua_toi', { phan_he: 'thu_mua' }); }
  catch (e) {
    if (document.getElementById('atlDs') !== o) return;
    o.innerHTML = '<div class="atlmo">Chưa tải được app: ' + h(errMsg(e)) + ' <span class="atllink" data-atltai="1" role="button" tabindex="0" data-phim="1">Thử lại</span></div>';
    return;
  }
  if (document.getElementById('atlDs') !== o) return;
  var nutTao = document.querySelector('[data-attao]');
  if (nutTao) nutTao.style.display = kq.duoc_tao ? '' : 'none';
  if (kq.tat) { o.innerHTML = '<div class="atlmo">Vagabond Atelier đang tắt. Quản trị hệ thống bật lại ở Cài đặt Vagabond Atelier.</div>'; return; }
  if (!kq.duoc_tao) { o.innerHTML = '<div class="atlmo">Vagabond Atelier dành cho người làm Thu mua. Tài khoản này chưa có vai Thu mua.</div>'; return; }
  atlNapO(kq.ds || []);
  if (!vgbUiB() || !VGB_GHIM) { try { await vgbNapGhim(); } catch (e) { } }
  if (document.getElementById('atlDs') !== o) return;
  if (!(kq.ds || []).length) {
    o.innerHTML = '<div class="atlmo">Chưa có app nào. Bấm + Tạo app, gõ một câu, ví dụ: So giá bơ cho 48 kg, tính cả phí giao.</div>';
    return;
  }
  o.innerHTML = kq.ds.map(function (a) {
    var k = 'AT:' + a.name, da = atlDaGhim(k);
    return '<div class="hub" data-go="' + h(k) + '"><div class="hi">' + atlIc(a.loai) + '</div>' +
      '<div class="ht"><div class="h1">' + h(a.ten) + '</div>' +
      (a.canh_bao_chu ? '<div class="h2"><span class="atlchip do">Vượt ngưỡng</span> ' + h(a.canh_bao_chu) + '</div>' : '') + '</div>' +
      '<span class="vgbgb atlghim' + (da ? ' on' : '') + '" data-atlghim="' + h(k) + '" role="button" tabindex="0" data-phim="1" aria-label="' +
      (da ? 'Bỏ ghim' : 'Ghim lên trang chủ') + '">' + vgbUiKy('📌', 20) + '</span>' +
      '<span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
  }).join('');
  try { if (typeof dSkin === 'function') dSkin(o); } catch (e) { }
}

/* Bấm trong màn phân hệ Thu mua (scrNhom gọi trước data-go). Trả true nếu đã xử lý. */
function atlBamNhom(e) {
  if (e.target.closest('[data-attao]')) { atlMoi(); vgbGo('ATTAO'); return true; }
  if (e.target.closest('[data-atltai]')) { atlVeDsNhom(); return true; }
  var g = e.target.closest('[data-atlghim]');
  if (g) {
    var k = g.getAttribute('data-atlghim');
    atlGhim(k, !atlDaGhim(k)).then(function () { atlVeDsNhom(); });
    return true;
  }
  return false;
}

/* Bắt đầu bản nháp mới: tăng ATL.luot để lời đáp xem trước của bản cũ còn đang chờ bị bỏ (Codex #849). */
function atlMoi() { ATL.nhap = null; ATL.name = null; ATL.cau = []; ATL.kq = null; ATL.luot++; ATL.dangLuu = false; }

function atlCss() {
  if (document.getElementById('atlCss')) return;
  var s = document.createElement('style');
  s.id = 'atlCss';
  s.textContent =
    '.atlsec{display:flex;align-items:center;justify-content:space-between;gap:10px}' +
    '.atlnut{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 20px;border:0;border-radius:999px;' +
    'background:#121619;color:#fff;font-size:15px;font-weight:700;cursor:pointer;font-family:inherit}' +
    '.atlnut[disabled]{opacity:.55;cursor:default}' +
    '.atlnut-nho{min-height:44px;padding:0 16px;font-size:14px;text-transform:none;letter-spacing:0}' +
    '.atlnut-vien{background:#fff;color:#121619;border:1.5px solid #121619}' +
    '.atlhang{display:flex;justify-content:flex-end;gap:10px;flex-wrap:wrap;margin-top:12px}' +
    '.atlthe{background:#fff;border-radius:20px;padding:16px;margin:0 12px 14px;box-shadow:0 1px 3px rgba(16,24,40,.06)}' +
    '.atlthe h3{margin:0 0 10px;font-size:20px;font-weight:700}' +
    '.atlo{width:100%;box-sizing:border-box;min-height:96px;padding:12px 14px;border:1.5px solid #d0d5dd;border-radius:14px;' +
    'font-size:16px;line-height:1.45;font-family:inherit;resize:vertical;background:#fff;color:#121619}' +
    '.atlmo{padding:14px 16px;font-size:14px;line-height:1.5;color:#475467}' +
    '.atllink{color:#0f766e;font-weight:700;cursor:pointer;display:inline-block;min-height:44px;line-height:44px}' +
    '.atlten{display:flex;align-items:center;gap:12px;padding-bottom:12px;border-bottom:1px solid #eaecf0}' +
    '.atlten .hi{flex:none}.atlten b{font-size:20px}' +
    '.atldong{padding:12px 0;border-bottom:1px solid #f2f4f7}' +
    '.atldong:last-child{border-bottom:0}' +
    '.atld1{display:flex;justify-content:space-between;gap:10px;font-size:16px;align-items:baseline}' +
    '.atld1 b{font-variant-numeric:tabular-nums;white-space:nowrap}' +
    '.atld2{font-size:13px;color:#667085;margin-top:4px;line-height:1.45}' +
    '.atlthanh{height:8px;border-radius:4px;background:#f2f4f7;margin-top:8px;overflow:hidden}' +
    '.atlthanh i{display:block;height:100%;border-radius:4px;background:#9af0cf}' +
    '.atlthanh i.tot{background:#12b76a}' +
    '.atlchip{display:inline-block;font-size:13px;font-weight:700;padding:2px 9px;border-radius:999px;line-height:20px;margin-right:4px}' +
    '.atlchip.xanh{background:#d1fadf;color:#05603a}.atlchip.vang{background:#fef0c7;color:#93370d}' +
    '.atlchip.do{background:#fee4e2;color:#b42318}.atlchip.xam{background:#f2f4f7;color:#475467}' +
    '.atlnhan{font-size:13px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:#475467;margin:6px 16px 8px}' +
    '.atlcfg{display:grid;grid-template-columns:minmax(96px,34%) 1fr;gap:6px 12px;font-size:14px;line-height:1.45;margin-top:10px}' +
    '.atlcfg dt{color:#667085}.atlcfg dd{margin:0;color:#121619}' +
    '.atlhoi{background:#fffaeb;border-radius:14px;padding:12px 14px;margin:10px 0;font-size:14px;line-height:1.5;color:#7a2e0e}' +
    '.atlhoi div+div{margin-top:6px}' +
    '.atltd{background:#ecfdf3;border-radius:14px;padding:12px 14px;margin:10px 0;font-size:14px;line-height:1.5;color:#05603a}' +
    '.atlchon{display:flex;align-items:center;gap:10px;min-height:52px;padding:8px 12px;margin-top:8px;border-radius:14px;' +
    'background:#f4f6f9;cursor:pointer;font-size:15px}' +
    '.atlchon .imm{width:36px;height:36px}' +
    '.atltom{font-size:14px;line-height:1.5;color:#344054;margin:10px 0 2px}' +
    '.atlghim,.atlghim.on{background:transparent!important;border:0!important;box-shadow:none!important;color:#98a2b3;min-width:44px;min-height:44px;display:inline-flex;align-items:center;justify-content:center;cursor:pointer}' +
    '.atlghim.on{color:#121619!important}.atlghim.on *{color:#121619!important;stroke:#121619!important}' +
    '.atlov{position:relative}.atlov .atlo{padding-right:60px}' +
    '.atlmic{position:absolute;right:8px;bottom:10px;width:44px;height:44px;border-radius:50%;border:0;background:#f2f4f7;color:#121619;' +
    'display:inline-flex;align-items:center;justify-content:center;cursor:pointer;padding:0}' +
    '.atlmic svg{width:22px;height:22px}' +
    '.atlmic.on{background:#d92d20;color:#fff;animation:atlNghe 1.2s ease-in-out infinite}' +
    '@keyframes atlNghe{0%,100%{box-shadow:0 0 0 0 rgba(217,45,32,.35)}50%{box-shadow:0 0 0 8px rgba(217,45,32,0)}}' +
    '.atlnghe{font-size:13px;color:#b42318;margin-top:6px;min-height:18px}' +
    '.atlbo{font-size:14px;color:#475467;min-height:44px;display:flex;align-items:center;cursor:pointer}' +
    '.atllks{display:flex;flex-wrap:wrap;gap:0 16px;margin-top:2px}' +
    '.atlchia{display:flex;align-items:center;gap:12px;padding:12px 0;border-bottom:1px solid #eaecf0}' +
    '.atlanh .imm{width:40px;height:40px;border-radius:10px}' +
        '.atllk{display:inline-flex;align-items:center;min-height:44px;font-size:14px;font-weight:600;color:#0f766e;text-decoration:none;overflow-wrap:anywhere}';
  document.head.appendChild(s);
}

/* Ô chữ của Atelier kèm nút micro: bấm một lần để nói, chữ nói được ghi nối vào ô. */
var ATL_MIC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
  '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0"/><path d="M12 18v3"/></svg>';
function atlO(id, nhan, goiY, giaTri, kieu) {
  return '<div class="atlov"' + (kieu ? ' style="' + kieu + '"' : '') + '>' +
    '<textarea id="' + id + '" class="atlo" maxlength="400" aria-label="' + h(nhan) + '" placeholder="' + h(goiY) + '"' +
    (id === 'atlSua' ? ' style="min-height:72px"' : '') + '>' + h(giaTri || '') + '</textarea>' +
    '<button type="button" class="atlmic" data-atlmic="' + id + '" aria-label="Nói thay vì gõ">' + ATL_MIC + '</button></div>' +
    '<div class="atlnghe" id="' + id + 'Nghe" aria-live="polite"></div>';
}

var ATL_NGHE = null;

/* Nối chữ vừa nói vào chữ đã có trong ô (phép thuần, có ca kiểm). */
function atlNoiTho(cu, moi) {
  cu = String(cu || '').replace(/\s+$/, '');
  moi = String(moi || '').trim();
  if (!moi) return cu;
  return cu ? cu + ' ' + moi : moi;
}
function atlNoiChu(cu, moi) {
  var r = atlNoiTho(cu, moi);
  return String(cu || '').trim() ? r : r.charAt(0).toUpperCase() + r.slice(1);
}

function atlDungNghe() {
  var n = ATL_NGHE;
  ATL_NGHE = null;
  if (!n) return;
  try { n.rec.abort(); } catch (e) { }
  if (n.nut) { n.nut.classList.remove('on'); n.nut.setAttribute('aria-label', 'Nói thay vì gõ'); }
  var dong = document.getElementById(n.id + 'Nghe');
  if (dong) dong.textContent = '';
}

function atlHuongDanBanPhim(o) {
  baoTin('Máy này chưa cho app nghe giọng nói trực tiếp. Cách nói thay gõ: bấm vào ô chữ, rồi bấm nút micro trên bàn phím iPhone ' +
    '(góc dưới bên phải) và nói. Chưa thấy nút micro thì vào Cài đặt, Cài đặt chung, Bàn phím, bật Đọc chính tả.', 'Nói thay vì gõ');
  if (o) { try { o.focus(); } catch (e) { } }
}

function atlNghe(nut) {
  var id = nut.getAttribute('data-atlmic'), o = document.getElementById(id);
  if (!o) return;
  if (ATL_NGHE && ATL_NGHE.nut === nut) { try { ATL_NGHE.rec.stop(); } catch (e) { atlDungNghe(); } return; }
  atlDungNghe();
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) return atlHuongDanBanPhim(o);
  var rec;
  try { rec = new SR(); } catch (e) { return atlHuongDanBanPhim(o); }
  rec.lang = 'vi-VN';
  rec.interimResults = true;
  rec.continuous = false;
  rec.maxAlternatives = 1;
  var goc = o.value, chot = '', n = { rec: rec, nut: nut, id: id, coChu: false };
  ATL_NGHE = n;
  var dong = document.getElementById(id + 'Nghe');
  rec.onresult = function (ev) {
    if (ATL_NGHE !== n || !document.body.contains(o)) return;
    var tam = '';
    for (var i = ev.resultIndex; i < ev.results.length; i++) {
      var r = ev.results[i], chu = (r[0] && r[0].transcript) || '';
      if (r.isFinal) chot = atlNoiTho(chot, chu); else tam += chu;
    }
    if (chot) n.coChu = true;
    o.value = atlNoiChu(goc, atlNoiTho(chot, tam)).slice(0, 400);
    if (dong) dong.textContent = 'Đang nghe... bấm micro lần nữa để dừng.';
  };
  rec.onerror = function (ev) {
    if (ATL_NGHE !== n) return;
    var loi = ev && ev.error;
    atlDungNghe();
    if (loi === 'not-allowed' || loi === 'service-not-allowed') {
      return baoTin('App chưa được dùng micro. Trên iPhone: vào Cài đặt, Safari, Micro, chọn Cho phép (hoặc bấm aA trên thanh địa chỉ, Cài đặt trang web, Micro). ' +
        'Hoặc bấm vào ô chữ và dùng nút micro trên bàn phím.', 'Chưa dùng được micro');
    }
    if (loi === 'no-speech') return toast('Chưa nghe thấy gì. Bấm micro rồi nói gần máy hơn.', 3000);
    if (loi === 'aborted') return;
    atlHuongDanBanPhim(o);
  };
  rec.onend = function () {
    if (ATL_NGHE !== n) return;
    var co = n.coChu;
    o.value = atlNoiChu(goc, chot).slice(0, 400);
    atlDungNghe();
    if (co) toast('Đã ghi lời nói vào ô. Xem lại chữ rồi bấm nút bên dưới.', 2600);
  };
  try { rec.start(); } catch (e) { atlDungNghe(); return atlHuongDanBanPhim(o); }
  nut.classList.add('on');
  nut.setAttribute('aria-label', 'Dừng nghe');
  if (dong) dong.textContent = 'Đang nghe... bấm micro lần nữa để dừng.';
}

/* Một dòng nhà cung cấp: tên, tổng tới kho, thanh dài đúng tỷ lệ, dòng phụ quy cách, nguồn, hạn. */
function atlDong(d, tot, loai, dv) {
  var so = loai === 'theo_doi_gia' ? money(d.gia_don_vi) + ' đ/' + (dv || '') : money(d.tong) + ' đ';
  var phu = [];
  if (loai !== 'theo_doi_gia' || d.bao_gia) {
    if (d.so_goi) phu.push(d.so_goi + ' ' + (d.uom || 'gói'));
    if (d.phi_giao != null && d.phi_giao !== '') phu.push('phí giao ' + money(d.phi_giao) + ' đ');
  }
  phu.push(d.nguon || '');
  if (d.han) phu.push((d.het_han ? 'hết hạn ' : 'hạn ') + dmy(d.han).slice(0, 5));
  return '<div class="atldong" data-atlnhom="' + (d.het_han ? 'het' : 'con') + '"><div class="atld1"><span>' +
    (tot ? '<span class="atlchip xanh">Rẻ nhất</span>' : '') + (d.het_han ? '<span class="atlchip do">Hết hạn</span>' : '') +
    h(d.ten_ncc || '') + '</span><b>' + so + '</b></div>' +
    '<div class="atlthanh"><i class="' + (tot ? 'tot' : '') + '" style="width:' + Math.max(2, Math.round((d.ty_le || 0) * 100)) + '%"></i></div>' +
    '<div class="atld2">' + h(phu.filter(Boolean).join(' · ')) + '</div></div>';
}

function atlVeKq(kq, ch) {
  if (!kq) return '';
  if (kq.loi) return '<div class="atlhoi">' + h(kq.loi) + '</div>';
  var loai = ch.loai, r = '';
  var tot = kq.tot_nhat;
  if (tot) {
    var tom = loai === 'theo_doi_gia'
      ? 'Giá tốt nhất ' + money(tot.gia_don_vi) + ' đ/' + (kq.don_vi || '') + ' (' + (tot.ten_ncc || '') + ').'
      : 'Rẻ nhất ' + (tot.ten_ncc || '') + ': ' + money(tot.tong) + ' đ ' + (ch.phi_giao === false || ch.phi_giao === 0 ? 'tiền hàng, chưa gồm phí giao.' : 'tới kho.');
    if (kq.moc != null && kq.phan_tram != null) {
      var pt = Math.abs(Math.round(kq.phan_tram * 100) / 100).toLocaleString('vi-VN');
      tom += ' ' + (kq.phan_tram >= 0 ? 'Rẻ hơn' : 'Đắt hơn') + ' ' + money(Math.abs(kq.chenh || 0)) + ' đ (' + pt + '%) so với ' +
        String(kq.moc_chu || 'mốc').toLowerCase() + ' ' + money(kq.moc) + ' đ' + (loai === 'theo_doi_gia' ? '/' + (kq.don_vi || '') : '') + '.';
    } else if (kq.moc_ghi_chu) tom += ' ' + kq.moc_ghi_chu + '.';
    if (kq.moc_ghi_chu && kq.moc != null) tom += ' Mốc ' + String(kq.moc_ghi_chu).toLowerCase() + '.';
    r += '<div class="atltom">' + (kq.vuot ? '<span class="atlchip do">Vượt ngưỡng</span>' : '') + h(tom) + '</div>';
  }
  var bo = kq.loai || [], dong = kq.dong || [];
  /* v898: hàng chip trạng thái có đếm ở đầu danh sách (luật màn danh sách), bấm để lọc. */
  if (dong.length > 1 || bo.length) {
    var nHet = dong.filter(function (d) { return d.het_han; }).length;
    var chip = function (k, ten, n) {
      return '<div class="chip' + (k === 'tat' ? ' on' : '') + '" data-atlloc="' + k + '" role="button" tabindex="0" data-phim="1">' + ten + ' <span style="font-weight:700">' + n + '</span></div>';
    };
    r += '<div style="margin:10px 0">' + locGon([{ ten: 'Trạng thái', html: '<div class="chips">' + chip('tat', 'Xếp hạng', dong.length) +
      chip('con', 'Còn hạn', dong.length - nHet) + (nHet ? chip('het', 'Hết hạn', nHet) : '') +
      (bo.length ? chip('khong', 'Không xếp hạng', bo.length) : '') + '</div>' }]) + '</div>';
  }
  if (dong.length) {
    r += kq.dong.map(function (d, i) { return atlDong(d, i === 0 && kq.dong.length > 1, loai, kq.don_vi); }).join('');
  } else {
    r += '<div class="atlmo" style="padding:12px 0">Chưa có báo giá nào dùng được cho mặt hàng này. Thu mua nhập Báo giá nhà cung cấp ' +
      'trên Desk (Mua hàng, Báo giá nhà cung cấp): bản nháp là giá tham khảo, bản đã gửi là báo giá xác nhận. Có báo giá là app có số.</div>';
  }
  if (bo.length) {
    r += '<div class="atlbo" data-atlbo="1" role="button" tabindex="0" data-phim="1">' + bo.length + ' báo giá không xếp hạng, bấm để xem lý do</div>' +
      '<div id="atlBoDs" style="display:none">' + bo.map(function (d) {
        return '<div class="atldong" data-atlnhom="khong"><div class="atld1"><span><span class="atlchip xam">Không xếp</span>' + h(d.ten_ncc || '') + '</span></div>' +
          '<div class="atld2">' + h((d.ly_do || '') + ' · ' + (d.nguon || '') + (d.han ? ' · hạn ' + dmy(d.han).slice(0, 5) : '')) + '</div></div>';
      }).join('') + '</div>';
  }
  return r;
}

function atlLoc(nut) {
  var k = nut.getAttribute('data-atlloc'), b = document.getElementById('vgbBody') || document;
  Array.prototype.forEach.call(b.querySelectorAll('[data-atlloc]'), function (c) { c.classList.toggle('on', c === nut); });
  Array.prototype.forEach.call(b.querySelectorAll('[data-atlnhom]'), function (d) {
    var g = d.getAttribute('data-atlnhom');
    d.style.display = g === 'khong' || k === 'tat' || g === k ? '' : 'none';
  });
  var ds = document.getElementById('atlBoDs');
  if (ds) ds.style.display = k === 'khong' || (k === 'tat' && ds.getAttribute('data-mo') === '1') ? '' : 'none';
}

function atlVeCfg(mt) {
  return '<dl class="atlcfg">' + (mt || []).map(function (x) { return '<dt>' + h(x[0]) + '</dt><dd>' + h(x[1]) + '</dd>'; }).join('') + '</dl>';
}

/* v899: nhà cung cấp sỉ tìm trên mạng. Máy tìm, Thu mua duyệt từng dòng (anh Việt chọn 18/12/2026).
   Ra ngoài chỉ có tên mặt hàng và khu vực; giá trên mạng chỉ thành báo giá tham khảo khi bấm Nhận;
   email xin báo giá máy chỉ soạn, Thu mua bấm Gửi mới đi. */
var ATL_NG = { luot: 0, hen: null };
function atlGio(s) { s = String(s || ''); return s.length >= 16 ? s.slice(11, 16) + ' ' + dmy(s).slice(0, 5) : dmy(s); }
function atlMien(u) { var m = /^https?:\/\/(?:www\.)?([^\/:?#]+)/i.exec(String(u || '')); return m ? m[1] : ''; }
function atlLk(href, chu, moi) {
  return '<a class="atllk" href="' + h(href) + '"' + (moi ? ' target="_blank" rel="noopener noreferrer"' : '') + '>' + h(chu) + '</a>';
}

function atlNguonDong(d) {
  var tt = d.trang_thai || 'cho';
  var chip = tt === 'nhan' ? '<span class="atlchip xanh">Đã nhận</span>' : tt === 'bo' ? '<span class="atlchip xam">Bỏ qua</span>' :
    '<span class="atlchip vang">Chờ duyệt</span>';
  var gia = d.gia ? money(d.gia) + ' đ' : '';
  var r = '<div class="atldong" data-atlntt="' + tt + '"><div class="atld1"><span>' + chip + h(d.ten || '') + '</span>' +
    (gia ? '<b>' + gia + '</b>' : '') + '</div>';
  var phu = [d.loai_chu, d.thuong_hieu, d.gia ? 'giá công khai mỗi ' + (d.don_vi_gia || '') : 'trang chưa công bố giá'];
  r += '<div class="atld2">' + h(phu.filter(Boolean).join(' · ')) + '</div>';
  if (d.dia_chi) r += '<div class="atld2">' + h(d.dia_chi) + '</div>';
  if (d.ghi_chu) r += '<div class="atld2">' + h(d.ghi_chu) + '</div>';
  var lk = [];
  if (d.dien_thoai) lk.push(atlLk('tel:' + String(d.dien_thoai).replace(/[^\d+]/g, ''), d.dien_thoai));
  if (d.email) lk.push(atlLk('mailto:' + d.email, d.email));
  if (d.website) lk.push(atlLk(d.website, atlMien(d.website), 1));
  if (d.nguon_url) lk.push(atlLk(d.nguon_url, 'Nguồn: ' + atlMien(d.nguon_url), 1));
  if (lk.length) r += '<div class="atllks">' + lk.join('') + '</div>';
  if (tt === 'nhan') {
    var da = ['Nhà cung cấp: ' + (d.ncc_ten || d.ncc || '')];
    if (d.bao_gia) da.push('báo giá tham khảo ' + d.bao_gia);
    if (d.email_luc) da.push('đã gửi email xin báo giá ' + atlGio(d.email_luc));
    r += '<div class="atltd" style="margin:8px 0 0">' + h(da.join(', ') + '.') + '</div>' +
      '<div class="atlhang"><button type="button" class="atlnut atlnut-nho" data-atlemail="' + h(d.k) + '">' +
      (d.email_luc ? 'Soạn email lần nữa' : 'Soạn email xin báo giá') + '</button></div>';
  } else if (tt === 'bo') {
    r += '<div class="atlhang"><button type="button" class="atlnut atlnut-vien atlnut-nho" data-atlkp="' + h(d.k) + '">Khôi phục</button></div>';
  } else {
    r += '<div class="atlhang"><button type="button" class="atlnut atlnut-vien atlnut-nho" data-atlbq="' + h(d.k) + '">Bỏ qua</button>' +
      '<button type="button" class="atlnut atlnut-nho" data-atlnhan="' + h(d.k) + '">' + (d.trung ? 'Nối với nhà cung cấp sẵn có' : 'Nhận làm nhà cung cấp') + '</button></div>';
  }
  return r + '</div>';
}

function atlVeNguon(ng) {
  if (!ng) return '';
  var ds = ng.dong || [], dem = ng.dem || {}, dang = ng.trang_thai === 'dang_tim';
  var r = '<div class="atlnhan">Nhà cung cấp sỉ trên mạng</div><div class="atlthe">' +
    '<div class="atltom" style="margin-top:0">Tìm: ' + h(ng.tieu_chi || '') + '.</div>';
  if (dang) r += '<div class="atltd" id="atlDangTim">Đang tìm trên mạng, thường mất 1 tới 2 phút. Rời màn này cũng được, quay lại sẽ thấy kết quả.</div>';
  else if (ng.loi) r += '<div class="atlhoi">' + h(ng.loi) + '</div>';
  if (ds.length) {
    var chip = function (k, ten, n) {
      return '<div class="chip' + (k === 'tat' ? ' on' : '') + '" data-atlnloc="' + k + '" role="button" tabindex="0" data-phim="1">' + ten +
        ' <span style="font-weight:700">' + n + '</span></div>';
    };
    r += '<div style="margin:10px 0">' + locGon([{ ten: 'Trạng thái', html: '<div class="chips">' + chip('tat', 'Tất cả', ds.length) + chip('cho', 'Chờ duyệt', dem.cho || 0) +
      chip('nhan', 'Đã nhận', dem.nhan || 0) + (dem.bo ? chip('bo', 'Bỏ qua', dem.bo) : '') + '</div>' }]) + '</div>';
    r += ds.map(atlNguonDong).join('');
  } else if (!dang) {
    r += '<div class="atlmo" style="padding:8px 0">Chưa tìm lần nào. Bấm Tìm trên mạng: máy tìm nhà nhập khẩu, nhà phân phối sỉ ' +
      'đang bán mặt hàng này, kèm trang nguồn để bạn kiểm.</div>';
  }
  r += '<div class="atlhang"><button type="button" class="atlnut" id="atlTimWeb"' + (dang ? ' disabled' : '') + '>' +
    (dang ? 'Đang tìm...' : ds.length ? 'Tìm lại' : 'Tìm trên mạng') + '</button></div>' +
    '<div class="atld2" style="margin-top:8px">Máy chỉ gửi tên mặt hàng và khu vực ra ngoài để tìm. Giá trên mạng chưa phải báo giá: ' +
    'bấm Nhận thì mới thành nhà cung cấp và báo giá tham khảo. Muốn đổi cách tìm, gõ ở ô Mô tả điều muốn sửa, ví dụ: chỉ tìm nhà nhập khẩu. ' +
    'Còn ' + (ng.luot_con == null ? 0 : ng.luot_con) + ' lần tìm hôm nay.</div></div>';
  return r;
}

function atlNLoc(nut) {
  var k = nut.getAttribute('data-atlnloc'), b = document.getElementById('atlNguonVo') || document;
  Array.prototype.forEach.call(b.querySelectorAll('[data-atlnloc]'), function (c) { c.classList.toggle('on', c === nut); });
  Array.prototype.forEach.call(b.querySelectorAll('[data-atlntt]'), function (d) {
    d.style.display = k === 'tat' || d.getAttribute('data-atlntt') === k ? '' : 'none';
  });
}

/* Vẽ lại riêng phần tìm trên mạng (không đụng ô Mô tả điều muốn sửa đang gõ dở). Đang tìm thì hỏi lại
   máy chủ mỗi 5 giây, tối đa 4 phút; màn đã đổi hay lượt mới thì thôi. */
function atlDatNguon(ng, name) {
  ATL.ng = ng;
  var vo = document.getElementById('atlNguonVo');
  if (vo) vo.innerHTML = atlVeNguon(ng);
  if (ATL_NG.hen) { clearTimeout(ATL_NG.hen); ATL_NG.hen = null; }
  if (ng && ng.trang_thai === 'dang_tim') atlHoiNguon(name, ++ATL_NG.luot, 0);
}
function atlHoiNguon(name, luot, lan) {
  if (lan >= 48) return;
  ATL_NG.hen = setTimeout(async function () {
    if (luot !== ATL_NG.luot || !document.getElementById('atlNguonVo')) return;
    var ng;
    try { ng = await api('vagabond.atelier.nguon', { name: name }); } catch (e) { return atlHoiNguon(name, luot, lan + 1); }
    if (luot !== ATL_NG.luot || !document.getElementById('atlNguonVo')) return;
    if (ng.trang_thai === 'dang_tim') return atlHoiNguon(name, luot, lan + 1);
    atlDatNguon(ng, name);
    toast(ng.trang_thai === 'loi' ? 'Tìm trên mạng chưa được.' : 'Đã tìm xong: ' + (ng.dong || []).length + ' bên bán sỉ.', 3000);
  }, 5000);
}

function atlNguonCua(k) { return ((ATL.ng && ATL.ng.dong) || []).filter(function (d) { return d.k === k; })[0]; }

/* Giá trên trang tính cho đơn vị nào trong hệ thống. Thu mua chọn; không chọn được thì chỉ lưu nhà cung cấp. */
function atlChonDonVi(d, uom) {
  return new Promise(function (xong) {
    var ov = document.createElement('div'); ov.className = 'sh';
    var box = document.createElement('div'); box.className = 'shb';
    box.innerHTML = '<div class="shh"><b style="flex:1">Giá ' + money(d.gia) + ' đ tính cho đơn vị nào?</b>' +
      '<div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
      '<div class="atlmo">Trên trang ghi: ' + h(d.don_vi_gia || 'không ghi') + '. Chọn đúng đơn vị đó trong hệ thống để máy lập báo giá tham khảo (nháp).</div>' +
      '<div class="shl" role="listbox" aria-label="Đơn vị">' + (uom || []).map(function (u, i) {
        return '<div class="shi" role="option" tabindex="0" data-phim="1" data-i="' + i + '"><span style="flex:1">1 ' + h(u.uom) +
          (u.he_so !== 1 ? '<div style="color:#5a6070;font-size:13px;margin-top:2px">bằng ' + money(u.he_so) + ' ' + h(uom[0].uom) + '</div>' : '') + '</span></div>';
      }).join('') + '<div class="shi" role="option" tabindex="0" data-phim="1" data-i="-1"><span style="flex:1">Không lập báo giá, chỉ lưu nhà cung cấp</span></div></div>';
    ov.appendChild(box); document.body.appendChild(ov);
    function dong(v) { ov.remove(); xong(v); }
    ov.onclick = function (e) { if (e.target === ov) dong(null); };
    box.querySelector('.x').onclick = function () { dong(null); };
    box.querySelector('.shl').onclick = function (e) {
      var r = e.target.closest('.shi'); if (!r) return;
      var i = +r.getAttribute('data-i');
      dong(i < 0 ? '' : (uom[i] || {}).uom || '');
    };
  });
}

async function atlNhanNguon(name, d, ncc) {
  var uom = '';
  if (d.gia && (ATL.ng.uom || []).length) {
    uom = await atlChonDonVi(d, ATL.ng.uom);
    if (uom === null) return false;
  }
  busy(1);
  var ng;
  try { ng = await api('vagabond.atelier.nhan_nguon', { name: name, k: d.k, ncc: ncc, uom: uom }); }
  catch (e) { busy(0); baoTin(errMsg(e), 'Chưa nhận được'); return false; }
  busy(0);
  ATL.ng = ng;
  toast(uom ? 'Đã nhận và lập báo giá tham khảo (nháp).' : 'Đã nhận làm nhà cung cấp.', 3000);
  return true;
}

async function atlBamNhan(name, k) {
  var d = atlNguonCua(k); if (!d) return;
  if (d.trung) {
    if (!await confirmSheet('Nối với ' + d.trung.ten + '?', 'Đã có nhà cung cấp cùng tên trong hệ thống. Dòng này sẽ nối vào hồ sơ đó, không lập hồ sơ mới.', 'Nối')) return;
    if (await atlNhanNguon(name, d, d.trung.ma)) atlDatNguon(ATL.ng, name);
    return;
  }
  /* Mở màn Tạo nhà cung cấp sẵn có, điền sẵn từ trang nguồn; Thu mua xem lại, chọn nhóm, bấm Lưu. */
  nccF = nccOMoi();
  nccF.ten = d.ten || ''; nccF.email = d.email || ''; nccF.dien_thoai = d.dien_thoai || ''; nccF.dia_chi = d.dia_chi || '';
  nccXongThi = async function (ma) {
    if (ma) await atlNhanNguon(name, d, ma);
    back();
  };
  go(scrNccTao);
}

function atlSoanEmail(name, ban, d) {
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b style="flex:1">Email xin báo giá</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
    '<div style="padding:12px 16px;overflow:auto">' +
    (ban.da_gui ? '<div class="atlhoi" style="margin-top:0">Đã gửi email cho bên này lúc ' + h(atlGio(ban.da_gui)) + '.</div>' : '') +
    '<div class="atld2">Gửi tới</div><input class="nt" id="atlEmToi" type="email" value="' + h(ban.toi || '') + '" placeholder="email nhà cung cấp" ' +
    'style="height:46px;padding:0 12px;width:100%;box-sizing:border-box;margin:4px 0 10px">' +
    '<div class="atld2">Tiêu đề</div><input class="nt" id="atlEmTd" value="' + h(ban.tieu_de || '') + '" ' +
    'style="height:46px;padding:0 12px;width:100%;box-sizing:border-box;margin:4px 0 10px">' +
    '<div class="atld2" style="margin-bottom:4px">Nội dung (sửa thoải mái trước khi gửi)</div>' +
    atlO('atlEmNd', 'Nội dung email', '', ban.noi_dung || '') +
    '<div class="atld2">Máy chỉ soạn. Bấm Gửi thì email mới đi, bản sao về email của bạn, thư lưu ở hồ sơ nhà cung cấp.</div>' +
    '<div class="atlhang"><button type="button" class="atlnut atlnut-vien" id="atlEmHuy">Huỷ</button>' +
    '<button type="button" class="atlnut" id="atlEmGui">Gửi</button></div></div>';
  ov.appendChild(box); document.body.appendChild(ov);
  var nd = box.querySelector('#atlEmNd');
  nd.setAttribute('maxlength', '5000'); nd.style.minHeight = '260px';
  function dong() { atlDungNghe(); ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  box.querySelector('#atlEmHuy').onclick = dong;
  box.onclick = function (e) { var m = e.target.closest('[data-atlmic]'); if (m) atlNghe(m); };
  var guiNut = box.querySelector('#atlEmGui');
  guiNut.onclick = async function () {
    var toi = box.querySelector('#atlEmToi').value.trim(), td = box.querySelector('#atlEmTd').value.trim(), noi = nd.value;
    if (!toi) return toast('Chưa có email người nhận.', 2600);
    if (!await confirmSheet('Gửi email xin báo giá?', 'Gửi tới ' + toi + '. Bản sao về email của bạn.', 'Gửi')) return;
    var tham = { name: name, k: d.k, toi: toi, tieu_de: td, noi_dung: noi }, r;
    guiNut.disabled = true;
    try {
      r = await api('vagabond.atelier.gui_email', tham);
      if (r && r.hoi_gui_lai) {
        if (!await confirmSheet('Gửi lại?', 'Đã gửi email cho bên này lúc ' + atlGio(r.da_gui) + '. Gửi thêm lần nữa?', 'Gửi lại')) { guiNut.disabled = false; return; }
        r = await api('vagabond.atelier.gui_email', Object.assign({}, tham, { gui_lai: 1 }));
      }
    } catch (e) { guiNut.disabled = false; return baoTin(errMsg(e), 'Chưa gửi được'); }
    dong();
    toast('Đã xếp gửi. Thư đi trong vài phút, bản sao về email của bạn.', 4000);
    atlDatNguon(r, name);
  };
}

async function atlBamNguon(e, name) {
  var t = e.target, x;
  if ((x = t.closest('[data-atlnloc]'))) { atlNLoc(x); return true; }
  if (t.closest('#atlTimWeb')) {
    var nut = t.closest('#atlTimWeb');
    if (nut.disabled) return true;
    nut.disabled = true;
    try { atlDatNguon(await api('vagabond.atelier.tim_nguon', { name: name }), name); }
    catch (e2) { nut.disabled = false; baoTin(errMsg(e2), 'Chưa tìm được'); }
    return true;
  }
  if ((x = t.closest('[data-atlnhan]'))) { await atlBamNhan(name, x.getAttribute('data-atlnhan')); return true; }
  if ((x = t.closest('[data-atlbq]')) || (x = t.closest('[data-atlkp]'))) {
    var kp = x.hasAttribute('data-atlkp');
    x.disabled = true;
    try { atlDatNguon(await api('vagabond.atelier.bo_nguon', { name: name, k: x.getAttribute(kp ? 'data-atlkp' : 'data-atlbq'), khoi_phuc: kp ? 1 : 0 }), name); }
    catch (e3) { x.disabled = false; baoTin(errMsg(e3), 'Chưa lưu được'); }
    return true;
  }
  if ((x = t.closest('[data-atlemail]'))) {
    var k = x.getAttribute('data-atlemail'), d = atlNguonCua(k), ban;
    try { ban = await api('vagabond.atelier.soan_email', { name: name, k: k }); }
    catch (e4) { return baoTin(errMsg(e4), 'Chưa soạn được'), true; }
    atlSoanEmail(name, ban, d);
    return true;
  }
  return false;
}

/* Màn Tạo app và sửa app bằng lời. ATL.name có giá trị là đang sửa app đã lưu. */
function scrAtelierTao() {
  atlDungNghe();
  vgbCss(); atlCss();
  var x = ATL.kq, ch = (x && x.cau_hinh) || ATL.nhap || {};
  /* v941 (anh Việt 22/12/2026): tạo app mở cho mọi bộ phận, màn không còn ghi Thu mua. */
  var html = '<div class="atlnhan">Vagabond Atelier</div>';
  if (!ATL.name) {
    html += '<div class="atlthe"><h3>Tạo app</h3>' +
      atlO('atlCau', 'Mô tả app muốn tạo', 'Ví dụ: Mỗi thứ Hai viết 3 caption Instagram cho món bán chạy tuần qua. Hoặc: Mỗi sáng báo nguyên liệu sắp hết.', x ? '' : (ATL.cau[0] || '')) +
      '<div class="atlhang"><button type="button" class="atlnut" id="atlXem">Xem trước</button></div>' +
      '<div class="atld2" style="margin-top:8px">Gõ hoặc bấm micro để nói. Máy đọc câu ngay trong hệ thống, chưa gửi gì ra ngoài; ' +
      'lời nói do điện thoại đổi thành chữ. App chỉ đọc dữ liệu (món, giọng văn, sổ tay, tồn kho, doanh số, Thu mua), ' +
      'không đặt hàng, không ghi sổ, không gửi tin.</div></div>';
  }
  if (x) {
    html += '<div class="atlnhan">Bản xem trước</div><div class="atlthe">';
    if (x.tu_choi) html += '<div class="atlhoi">' + h(x.tu_choi) + '</div>';
    if (ch.loai) {
      html += '<div class="atlten"><div class="hi">' + vgbUiKy(atlIc(ch.loai), 24) + '</div><b>' + h(ch.ten || '') + '</b></div>';
    }
    if ((x.thay_doi || []).length) html += '<div class="atltd"><b>Thay đổi so với bản trước</b>' + x.thay_doi.map(function (t) { return '<div>' + h(t) + '</div>'; }).join('') + '</div>';
    if ((x.hoi_lai || []).length) html += '<div class="atlhoi">' + x.hoi_lai.map(function (t) { return '<div>' + h(t) + '</div>'; }).join('') + '</div>';
    /* v898: máy hỏi loại app thì có sẵn hai nút trả lời, không bắt gõ lại. */
    if (!ch.loai && !x.tu_choi) {
      html += '<div class="atlhang" style="justify-content:flex-start;margin-top:4px">' +
        '<button type="button" class="atlnut atlnut-vien" data-atlloai="so_gia">So giá nhà cung cấp</button>' +
        '<button type="button" class="atlnut atlnut-vien" data-atlloai="theo_doi_gia">Theo dõi giá</button></div>';
    }
    var canChonMon = (x.lua_chon || []).length || (ch.loai && !ch.mat_hang) || (!ch.loai && !x.tu_choi);
    if (canChonMon) {
      html += (x.lua_chon || []).map(function (m) {
        return '<div class="atlchon" data-atlmon="' + h(m.ma) + '" role="button" tabindex="0" data-phim="1">' + anhMon(m.anh) +
          '<span style="flex:1"><b>' + h(m.ten) + '</b><div class="atld2">Tính kho theo ' + h(m.dvt_kho || '') + '</div></span>' +
          '<span style="color:#667085;font-size:22px">&#8250;</span></div>';
      }).join('');
      html += '<div class="atlchon" data-atltim="1" role="button" tabindex="0" data-phim="1"><span style="flex:1">Tìm trong danh mục mặt hàng</span><span style="color:#667085;font-size:22px">&#8250;</span></div>';
    }
    if (x.ket_qua) html += atlVeKq(x.ket_qua, ch);
    if ((x.mo_ta || []).length) html += atlVeCfg(x.mo_ta);
    html += atlO('atlSua', 'Mô tả điều muốn sửa', 'Mô tả điều muốn sửa...', '', 'margin-top:14px') +
      '<div class="atlhang"><button type="button" class="atlnut atlnut-vien" id="atlSuaNut">Sửa bằng lời</button>';
    var duoc = ch.loai && !(x.hoi_lai || []).length && !x.tu_choi && x.ket_qua;
    if (ATL.name) html += '<button type="button" class="atlnut" id="atlLuu"' + (duoc ? '' : ' disabled') + '>Lưu thay đổi</button>';
    else html += '<button type="button" class="atlnut atlnut-vien" id="atlLuuRieng"' + (duoc ? '' : ' disabled') + '>Lưu riêng</button>' +
      '<button type="button" class="atlnut" id="atlLuu"' + (duoc ? '' : ' disabled') + '>Lưu và ghim</button>';
    html += '</div>' + (x.luot_con != null ? '<div class="atld2" style="margin-top:8px">Còn ' + x.luot_con + ' lượt xem trước hôm nay.</div>' : '') + '</div>';
  }
  var b = frame('Vagabond Atelier', html);
  b.onclick = atlBamTao;
}

async function atlBamTao(e) {
  var t = e.target;
  var mic = t.closest('[data-atlmic]');
  if (mic) return atlNghe(mic);
  if (t.closest('[data-atlbo]')) { var d = document.getElementById('atlBoDs'); if (d) { d.style.display = d.style.display === 'none' ? '' : 'none'; d.setAttribute('data-mo', d.style.display ? '0' : '1'); } return; }
  var loc = t.closest('[data-atlloc]');
  if (loc) return atlLoc(loc);
  if (t.closest('#atlXem')) {
    var c = (document.getElementById('atlCau') || {}).value || '';
    if (!c.trim()) return toast('Gõ một câu mô tả app trước đã.', 2600);
    ATL.cau = [c.trim()];
    return atlGoi({ cau: c.trim() }, t.closest('#atlXem'));
  }
  if (t.closest('#atlSuaNut')) {
    var s = (document.getElementById('atlSua') || {}).value || '';
    if (!s.trim()) return toast('Gõ điều muốn sửa, ví dụ: Đổi thành 60 kg.', 2600);
    ATL.cau.push(s.trim());
    return atlGoi({ cau: s.trim(), cau_hinh: JSON.stringify(atlNhap()) }, t.closest('#atlSuaNut'));
  }
  var lo = t.closest('[data-atlloai]');
  if (lo) return atlGoi({ cau: '', cau_hinh: JSON.stringify(atlNhap()), loai: lo.getAttribute('data-atlloai') }, null);
  var m = t.closest('[data-atlmon]');
  if (m) return atlGoi({ cau: '', cau_hinh: JSON.stringify(atlNhap()), mat_hang: m.getAttribute('data-atlmon') }, null);
  if (t.closest('[data-atltim]')) return atlTimMon();
  if (t.closest('#atlLuu')) return atlLuu(!ATL.name, t.closest('#atlLuu'));
  if (t.closest('#atlLuuRieng')) return atlLuu(false, t.closest('#atlLuuRieng'));
}

function atlNhap() { return (ATL.kq && ATL.kq.cau_hinh) || ATL.nhap || {}; }

/* Gọi máy chủ xem trước. Màn cũ trả lời muộn thì không vẽ đè (số lượt). */
async function atlGoi(tham, nut) {
  var luot = ++ATL.luot;
  if (nut) { nut.disabled = true; nut.textContent = 'Đang đọc...'; }
  if (ATL.name) tham.name = ATL.name;
  var kq;
  try { kq = await api('vagabond.atelier.xem_truoc', tham); }
  catch (e) {
    if (luot !== ATL.luot) return;
    if (nut) { nut.disabled = false; nut.textContent = nut.id === 'atlXem' ? 'Xem trước' : 'Sửa bằng lời'; }
    return baoTin(errMsg(e), 'Chưa xem trước được');
  }
  if (luot !== ATL.luot || S.stack[S.stack.length - 1] !== scrAtelierTao) return;
  /* v917: câu tự do (không so giá, theo dõi giá một mặt hàng có trong danh mục) chuyển sang App AI, không đòi mặt hàng. */
  if (kq && kq.app_ai) return atlAiMoi(kq.app_ai.cau || tham.cau || '', true);
  ATL.kq = kq;
  if (kq.cau_hinh && kq.cau_hinh.loai) ATL.nhap = kq.cau_hinh;
  scrAtelierTao();
}

/* v898 (anh Việt thử 18/12, gõ "Whipping" không ra): trước đây tải sẵn 500 mặt hàng đầu rồi lọc trên máy,
   mặt hàng nằm ngoài 500 dòng đó không bao giờ tìm ra. Nay mỗi lần gõ hỏi máy chủ tìm trên toàn danh mục. */
var ATL_TIM = { luot: 0 };
async function atlTimMonHoi(q, lst) {
  var luot = ++ATL_TIM.luot;
  lst.innerHTML = '<div class="emp"><div class="e2">Đang tìm...</div></div>';
  var ds;
  try {
    ds = await api('vagabond.tim_kiem.tim', { doctype: 'Item', tu_khoa: q || '', cot: JSON.stringify(['name', 'item_name']),
      fields: JSON.stringify(['name', 'item_name', 'stock_uom', 'image']),
      filters: JSON.stringify({ disabled: 0, is_purchase_item: 1, has_variants: 0 }), gioi_han: 50, order_by: 'item_name asc' });
  } catch (e) {
    if (luot !== ATL_TIM.luot) return;
    lst.innerHTML = '<div class="emp"><div class="e2">Chưa tìm được: ' + h(errMsg(e)) + '. Gõ lại để thử lần nữa.</div></div>';
    return;
  }
  if (luot !== ATL_TIM.luot) return;
  ds = ds || [];
  lst._ds = ds;
  lst.innerHTML = ds.length ? ds.map(function (m, i) {
    return '<div class="shi" role="option" tabindex="0" data-phim="1" data-i="' + i + '">' + anhMon(m.image || '') +
      '<span style="flex:1;min-width:0">' + h(m.item_name || m.name) + '<div style="color:#5a6070;font-size:13px;margin-top:2px">Tính kho theo ' +
      h(m.stock_uom || '') + '</div></span></div>';
  }).join('') + (ds.length >= 50 ? '<div class="emp"><div class="e2">Còn nhiều mặt hàng khác, gõ thêm chữ để thu hẹp.</div></div>' : '') :
    '<div class="emp"><div class="e2">' + (q ? 'Không có mặt hàng mua vào nào khớp "' + h(q) + '". Thử gõ một chữ trong tên, có dấu hay không dấu đều được.' :
      'Danh mục chưa có mặt hàng mua vào nào.') + '</div></div>';
}

function atlTimMon() {
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Chọn mặt hàng</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
    '<div style="padding:10px 14px 4px"><input class="nt" id="atlTimO" placeholder="Gõ tên mặt hàng, ví dụ: whipping" ' +
    'style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div><div class="shl" role="listbox" aria-label="Mặt hàng"></div>';
  var lst = box.querySelector('.shl'), inp = box.querySelector('#atlTimO'), tre = null;
  ov.appendChild(box); document.body.appendChild(ov);
  /* Codex #859: đóng ô thì huỷ cả bộ hẹn 250 ms, để lượt tìm của ô đã đóng không chạy sau và làm hỏng lượt của ô mới. */
  var daDong = false;
  function dong() { daDong = true; if (tre) { clearTimeout(tre); tre = null; } ATL_TIM.luot++; ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  inp.oninput = function () {
    if (tre) clearTimeout(tre);
    tre = setTimeout(function () { tre = null; if (!daDong) atlTimMonHoi(inp.value.trim(), lst); }, 250);
  };
  lst.onclick = function (e) {
    var r = e.target.closest('.shi'); if (!r) return;
    var m = (lst._ds || [])[+r.getAttribute('data-i')]; if (!m) return;
    dong();
    atlGoi({ cau: '', cau_hinh: JSON.stringify(atlNhap()), mat_hang: m.name }, null);
  };
  atlTimMonHoi('', lst);
  try { inp.focus(); } catch (e) { }
}

async function atlLuu(ghim, nut) {
  var ch = atlNhap();
  if (!ch.loai || ATL.dangLuu) return;
  /* Codex #849: một cờ lưu chung, khoá cả Lưu riêng lẫn Lưu và ghim (và các nút gửi khác) tới khi máy chủ trả lời,
     không thì bấm hai nút liền tay ra hai app. */
  ATL.dangLuu = true;
  var luot = ATL.luot;
  var cacNut = Array.prototype.slice.call(document.querySelectorAll('#atlLuu,#atlLuuRieng,#atlSuaNut,#atlXem'));
  cacNut.forEach(function (b) { b.disabled = true; });
  if (nut) nut.textContent = 'Đang lưu...';
  var a;
  try { a = await api('vagabond.atelier.luu', { cau_hinh: JSON.stringify(ch), cau_goc: ATL.cau.join('\n'), name: ATL.name || '' }); }
  catch (e) {
    ATL.dangLuu = false;
    if (luot !== ATL.luot) return baoTin(errMsg(e), 'Chưa lưu được');
    cacNut.forEach(function (b) { b.disabled = false; });
    if (nut) nut.textContent = ATL.name ? 'Lưu thay đổi' : (ghim ? 'Lưu và ghim' : 'Lưu riêng');
    return baoTin(errMsg(e), 'Chưa lưu được');
  }
  ATL.dangLuu = false;
  var k = 'AT:' + a.name;
  VGB_ATL[k] = { ten: a.ten, loai: a.loai, canh_bao: a.canh_bao_chu || '' };
  vgbAtlHub();
  var daGhim = false;
  if (ghim) daGhim = await atlGhim(k, true);
  toast(ATL.name ? 'Đã lưu thay đổi.' : (daGhim ? 'Đã lưu và ghim lên trang chủ.' : 'Đã lưu riêng, app nằm trong nhóm Vagabond Atelier.'), 3200);
  /* Đã rời màn Tạo app hoặc đã bắt đầu bản nháp khác trong lúc chờ: app vẫn lưu, không kéo người dùng về. */
  if (luot !== ATL.luot || S.stack[S.stack.length - 1] !== scrAtelierTao) return;
  atlMoi();
  ATL.mo = null;
  go(function () { return scrAtelierMo(a.name); }, true);
}

/* Mở lại một app đã lưu: chạy trên dữ liệu hiện tại, sửa bằng lời, ghim hoặc bỏ ghim, tắt. */
async function scrAtelierMo(name) {
  /* v941: giữ chữ đang gõ ở ô Lần này làm gì của App AI qua lần vẽ lại (màn chờ thay thân màn trước khi máy chủ trả lời). */
  var lnO = document.getElementById('aiLanNay');
  if (lnO) ATLAI.lanNay = { app: lnO.getAttribute('data-app'), chu: lnO.value };
  atlDungNghe();
  ATL_NG.luot++;
  vgbCss(); atlCss();
  frame('Vagabond Atelier', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang chạy app trên dữ liệu mới nhất...</div></div>');
  var luot = ++ATL.luot, conMan = vgbManNay();
  var m;
  try { m = await api('vagabond.atelier.mo', { name: name }); }
  catch (e) {
    if (luot !== ATL.luot || !conMan()) return;
    var b0 = frame('Vagabond Atelier', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '</div>' +
      '<button class="btn gh" id="atlThuLai" style="margin-top:12px">Thử lại</button></div>');
    var tl = b0.querySelector('#atlThuLai'); if (tl) tl.onclick = function () { scrAtelierMo(name); };
    return;
  }
  if (luot !== ATL.luot || !conMan()) return;
  if (m.loai === 'app_ai') return atlAiVe(m, name);
  ATL.mo = m;
  /* v900: app bộ phận chia sẻ thì người khác chỉ xem, ghim; chủ app mới sửa, tắt, chia sẻ, tìm nguồn. */
  var chu = m.cua_toi !== false;
  VGB_ATL['AT:' + m.name] = { ten: m.ten, loai: m.loai, canh_bao: chu ? (m.canh_bao_chu || '') : '', chung: chu ? 0 : 1 };
  vgbAtlHub();
  if (!VGB_GHIM) { try { await vgbNapGhim(); } catch (e) { } }
  if (luot !== ATL.luot || !conMan()) return;
  var k = 'AT:' + m.name, da = atlDaGhim(k);
  var html = '<div class="atlnhan">Thu mua</div><div class="atlthe">' +
    '<div class="atlten"><div class="hi">' + vgbUiKy(atlIc(m.loai), 24) + '</div><b style="flex:1">' + h(m.ten) + '</b>' +
    '<span class="vgbgb atlghim' + (da ? ' on' : '') + '" id="atlGhimNut" role="button" tabindex="0" data-phim="1" aria-label="' + (da ? 'Bỏ ghim' : 'Ghim lên trang chủ') + '">' +
    vgbUiKy('📌', 20) + '</span></div>';
  /* v898: kết quả mới đã ghi Vượt ngưỡng kèm số thì không lặp dòng cảnh báo đã lưu. */
  if (m.canh_bao_chu && !(m.ket_qua && m.ket_qua.vuot)) html += '<div class="atltom"><span class="atlchip do">Vượt ngưỡng</span>' + h(m.canh_bao_chu) + '</div>';
  html += atlVeChiaSe(m, chu);
  if ((m.loi || []).length) html += '<div class="atlhoi">' + m.loi.map(function (t) { return '<div>' + h(t) + '</div>'; }).join('') + '</div>';
  html += atlVeKq(m.ket_qua, m.cau_hinh) + atlVeCfg(m.mo_ta);
  if (chu) {
    html += atlO('atlSua', 'Mô tả điều muốn sửa', 'Mô tả điều muốn sửa...', '', 'margin-top:14px') +
      '<div class="atlhang"><button type="button" class="atlnut atlnut-vien" id="atlTat" style="border-color:#d92d20;color:#b42318">Tắt app</button>' +
      '<button type="button" class="atlnut" id="atlSuaNut">Sửa bằng lời</button></div>';
  }
  html += '</div>';
  /* v899: nhà cung cấp sỉ tìm trên mạng, thẻ riêng dưới thẻ app. */
  if (m.nguon) html += '<div id="atlNguonVo">' + atlVeNguon(m.nguon) + '</div>';
  var b = frame('Vagabond Atelier', html);
  ATL.ng = m.nguon || null;
  if (m.nguon && m.nguon.trang_thai === 'dang_tim') atlDatNguon(m.nguon, m.name);
  b.onclick = async function (e) {
    var t = e.target;
    var mic = t.closest('[data-atlmic]');
    if (mic) return atlNghe(mic);
    if (await atlBamNguon(e, m.name)) return;
    if (t.closest('[data-atlbo]')) { var d = document.getElementById('atlBoDs'); if (d) { d.style.display = d.style.display === 'none' ? '' : 'none'; d.setAttribute('data-mo', d.style.display ? '0' : '1'); } return; }
    var loc = t.closest('[data-atlloc]');
    if (loc) return atlLoc(loc);
    if (t.closest('#atlGhimNut')) { await atlGhim(k, !atlDaGhim(k)); return scrAtelierMo(name); }
    var cs = t.closest('#atlChiaSe');
    if (cs) return atlDoiChiaSe(m, cs);
    if (t.closest('#atlTat')) {
      if (!await confirmSheet('Tắt app ' + m.ten, 'App ngừng mở và ngừng cảnh báo, bỏ khỏi ô ghim. Cấu hình và nhật ký vẫn giữ.', 'Tắt app', true)) return;
      try { await api('vagabond.atelier.tat', { name: m.name }); } catch (e2) { return baoTin(errMsg(e2), 'Chưa tắt được'); }
      if (atlDaGhim(k)) await atlGhim(k, false);
      delete VGB_ATL[k]; delete VGB_HUB[k];
      toast('Đã tắt app.', 2600);
      return back();
    }
    if (t.closest('#atlSuaNut')) {
      var s = (document.getElementById('atlSua') || {}).value || '';
      if (!s.trim()) return toast('Gõ điều muốn sửa, ví dụ: Đổi thành 60 kg.', 2600);
      atlMoi();
      ATL.name = m.name; ATL.nhap = m.cau_hinh; ATL.cau = [s.trim()];
      go(scrAtelierTao);
      return atlGoi({ cau: s.trim(), cau_hinh: JSON.stringify(m.cau_hinh) }, null);
    }
  };
}

/* ===== v900: chia sẻ cho bộ phận, ô App trên trang chủ =====
   Anh Việt chọn 18/12/2026 ("A và A"): mọi nhân viên tạo app bằng lời; chủ app bấm Chia sẻ là cả bộ phận
   dùng ngay, người khác chỉ dùng, không sửa. Máy chủ kiểm lại bộ phận và quyền mỗi lần mở (atelier.mo). */

function atlVeChiaSe(m, chu) {
  var bp = m.bo_phan || '';
  if (!chu) {
    return '<div class="atltd">App của ' + h(m.chu_ten || '') + ' chia sẻ cho bộ phận ' + h(bp) +
      '. Bạn xem và ghim được; chỉ chủ app sửa hoặc tắt.</div>';
  }
  return '<div class="atlchia"><div style="flex:1;min-width:0">' +
    (m.chia_se ? '<span class="atlchip xanh">Đang chia sẻ</span>' : '<span class="atlchip xam">Chỉ mình tôi</span>') +
    '<div class="atld2">' + (m.chia_se ? 'Người cùng bộ phận ' + h(bp) + ' mở và ghim được app này. Chỉ bạn sửa, tắt.'
      : 'Bấm Chia sẻ thì người cùng bộ phận' + (bp ? ' ' + h(bp) : '') + ' dùng được ngay, không sửa được.') + '</div></div>' +
    '<button type="button" class="atlnut atlnut-vien atlnut-nho" id="atlChiaSe">' + (m.chia_se ? 'Thôi chia sẻ' : 'Chia sẻ') + '</button></div>';
}

async function atlDoiChiaSe(m, nut) {
  if (nut.disabled) return;
  nut.disabled = true;
  nut.textContent = 'Đang lưu...';
  var conMan = vgbManNay(), r;
  try { r = await api('vagabond.atelier.chia_se', { name: m.name, bat: m.chia_se ? 0 : 1 }); }
  catch (e) {
    nut.disabled = false;
    nut.textContent = m.chia_se ? 'Thôi chia sẻ' : 'Chia sẻ';
    return baoTin(errMsg(e), 'Chưa chia sẻ được');
  }
  toast(r.chia_se ? 'Đã chia sẻ cho bộ phận ' + (r.bo_phan || '') + '.' : 'Đã thôi chia sẻ. App chỉ còn mình bạn dùng.', 3000);
  if (conMan()) scrAtelierMo(m.name);
}

var ATL_APP = { kq: null, nguon: 'toi', tt: 'tat', tim: '', luot: 0, ngay: 0 };

/* Ngày ISO của máy cách hôm nay n ngày (hàng chip khoảng ngày ô App). */
function atlNgayLui(n, goc) {
  var d = goc ? new Date(goc + 'T00:00:00') : new Date();
  d.setDate(d.getDate() - n);
  return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
}

/* Ô App trên trang chủ: chỉ người tạo được app (cờ VGB_ATL_TAO từ ghim.lay). */
function atlOAppHtml() {
  if (!tcCo('ATAPP')) return '';
  return '<div class="gt" data-nhom="ATAPP"><div class="gi">\ud83e\udde9</div>' +
    '<div><div class="gn">App</div><div class="gs">App của bạn, app bộ phận chia sẻ, gợi ý tạo app</div></div></div>';
}

/* Cờ về sau khi trang chủ đã vẽ: chèn ô App ngay dưới ô Việc cần làm. */
function atlChenOApp() {
  var w = document.querySelector('.gwrap');
  if (!w || w.querySelector('[data-nhom="ATAPP"]')) return;
  var t = document.createElement('div');
  t.innerHTML = atlOAppHtml();
  var o = t.firstChild;
  if (!o) return;
  var vcl = w.querySelector('[data-nhom="VCL"]');
  w.insertBefore(o, vcl ? vcl.nextSibling : w.firstChild);
}

/* Lọc danh sách ô App. THUẦN: nguồn (toi, bo_phan, goi_y), trạng thái (tat, vuot, chia), chữ tìm,
 * khoảng ngày tuNgay (ISO, rỗng là mọi ngày; app của tôi theo lần sửa cuối, app bộ phận theo lúc chia sẻ). */
function atlLocApp(kq, nguon, tt, tim, tuNgay) {
  var ds = nguon === 'goi_y' ? (kq.goi_y || []) : nguon === 'bo_phan' ? (kq.bo_phan_ds || []) : (kq.cua_toi || []);
  var q = vgbBoDau(String(tim || '')).trim();
  return ds.filter(function (a) {
    if (nguon !== 'goi_y' && tt === 'vuot' && !a.canh_bao_chu) return false;
    if (nguon !== 'goi_y' && tt === 'chia' && !a.chia_se) return false;
    if (nguon !== 'goi_y' && tuNgay && !(a.ngay && a.ngay >= tuNgay)) return false;
    if (!q) return true;
    return vgbBoDau(String(a.ten || '') + ' ' + String(a.cau || '') + ' ' + String(a.chu_ten || '')).indexOf(q) >= 0;
  });
}

function atlDongApp(a, nguon) {
  var chip, phu;
  if (nguon === 'goi_y') {
    chip = '<span class="atlchip vang">Gợi ý</span>';
    phu = a.mo_ta || '';
    return '<div class="hub" data-atlgoiy="' + h(a.cau) + '" data-atlloai="' + h(a.loai || '') + '" role="button" tabindex="0" data-phim="1"><div class="hi">' + vgbUiKy(atlIc(a.loai), 24) + '</div>' +
      '<div class="ht"><div class="h1">' + h(a.ten) + '</div><div class="h2">' + chip + h(phu) + '</div></div>' +
      '<span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
  }
  if (a.loai === 'app_ai' && a.moi) { chip = '<span class="atlchip vang">Có kết quả mới</span>'; phu = atlTenLoai(a.loai, a.lich); }
  else if (a.canh_bao_chu && a.cua_toi) { chip = '<span class="atlchip do">Vượt ngưỡng</span>'; phu = a.canh_bao_chu; }
  else if (!a.cua_toi) { chip = '<span class="atlchip xanh">Dùng chung</span>'; phu = 'Của ' + (a.chu_ten || ''); }
  else if (a.chia_se) { chip = '<span class="atlchip xanh">Đang chia sẻ</span>'; phu = atlTenLoai(a.loai, a.lich); }
  else { chip = '<span class="atlchip xam">Chỉ mình tôi</span>'; phu = atlTenLoai(a.loai, a.lich); }
  return '<div class="hub" data-go="AT:' + h(a.name) + '"><div class="hi atlanh">' + (a.loai === 'app_ai' ? vgbUiKy(atlIc(a.loai), 24) : anhMon(a.anh)) + '</div>' +
    '<div class="ht"><div class="h1">' + h(a.ten) + '</div><div class="h2">' + chip + h(phu) + '</div></div>' +
    '<span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
}

function atlTenLoai(loai, lich) {
  if (loai === 'app_ai') return 'App AI' + (lich ? ', ' + String(lich).toLowerCase() : '');
  return loai === 'theo_doi_gia' ? 'Theo dõi giá' : 'So giá nhà cung cấp';
}

function atlVeDsApp() {
  var kq = ATL_APP.kq, o = document.getElementById('atlAppDs');
  if (!kq || !o) return;
  var ds = atlLocApp(kq, ATL_APP.nguon, ATL_APP.tt, ATL_APP.tim, ATL_APP.ngay ? atlNgayLui(ATL_APP.ngay) : '');
  if (ds.length) { o.innerHTML = ds.map(function (a) { return atlDongApp(a, ATL_APP.nguon); }).join(''); }
  else if (ATL_APP.tim.trim()) o.innerHTML = '<div class="atlmo">Không có app nào khớp chữ "' + h(ATL_APP.tim.trim()) + '".</div>';
  /* Phân biệt nguồn thật sự chưa có app với nguồn có app nhưng bộ lọc loại hết (Codex #865 vòng 2). */
  else if (ATL_APP.nguon === 'bo_phan' && !(kq.bo_phan_ds || []).length) {
    o.innerHTML = '<div class="atlmo">' + (kq.bo_phan ? 'Chưa ai trong bộ phận ' + h(kq.bo_phan) + ' chia sẻ app. Mở app của bạn, bấm Chia sẻ để cả bộ phận dùng.'
      : 'Tài khoản của bạn chưa ghi bộ phận nên chưa thấy app bộ phận. Nhờ quản trị hệ thống ghi bộ phận trong màn Quản lý người dùng.') + '</div>';
  } else if (ATL_APP.nguon === 'toi' && !(kq.cua_toi || []).length) o.innerHTML = '<div class="atlmo">Bạn chưa có app nào. Bấm + Tạo app, hoặc chọn một câu ở Gợi ý.</div>';
  else if (ATL_APP.nguon !== 'goi_y' && (ATL_APP.tt !== 'tat' || ATL_APP.ngay)) {
    var bo = [];
    if (ATL_APP.tt !== 'tat') bo.push('Tất cả');
    if (ATL_APP.ngay) bo.push('Mọi ngày');
    o.innerHTML = '<div class="atlmo">Không có app nào khớp bộ lọc đang chọn' + (ATL_APP.ngay ? ' (sửa hay chia sẻ trong ' + ATL_APP.ngay + ' ngày qua)' : '') +
      '. Bấm chip ' + bo.join(' và ') + ' để xem hết.</div>';
  } else o.innerHTML = '<div class="atlmo">Chưa có gợi ý nào cho phân hệ của bạn.</div>';
  try { if (typeof dSkin === 'function') dSkin(o); } catch (e) { }
}

function atlVeChipApp() {
  var kq = ATL_APP.kq, o = document.getElementById('atlAppChip');
  if (!kq || !o) return;
  var chip = function (attr, k, ten, n, on) {
    return '<div class="chip' + (on ? ' on' : '') + '" ' + attr + '="' + k + '" role="button" tabindex="0" data-phim="1">' + ten + ' <span style="font-weight:700">' + n + '</span></div>';
  };
  var ho = [{ ten: 'Nguồn', html: '<div class="chips">' + chip('data-atlnguon', 'toi', 'Của tôi', (kq.cua_toi || []).length, ATL_APP.nguon === 'toi') +
    chip('data-atlnguon', 'bo_phan', 'Của bộ phận', (kq.bo_phan_ds || []).length, ATL_APP.nguon === 'bo_phan') +
    chip('data-atlnguon', 'goi_y', 'Gợi ý', (kq.goi_y || []).length, ATL_APP.nguon === 'goi_y') + '</div>' }];
  if (ATL_APP.nguon !== 'goi_y') {
    var goc = ATL_APP.nguon === 'bo_phan' ? (kq.bo_phan_ds || []) : (kq.cua_toi || []);
    var nV = goc.filter(function (a) { return a.canh_bao_chu; }).length, nC = goc.filter(function (a) { return a.chia_se; }).length;
    ho.push({ ten: 'Trạng thái', html: '<div class="chips">' + chip('data-atltt', 'tat', 'Tất cả', goc.length, ATL_APP.tt === 'tat') +
      (ATL_APP.nguon === 'toi' ? chip('data-atltt', 'vuot', 'Vượt ngưỡng', nV, ATL_APP.tt === 'vuot') +
        chip('data-atltt', 'chia', 'Chia sẻ', nC, ATL_APP.tt === 'chia') : '') + '</div>' });
    /* Bộ lọc khoảng ngày (luật 2b.3). Gợi ý là 4 mẫu cố định không có ngày, dưới 8 lựa chọn nên được miễn. */
    ho.push({ ten: 'Mọi ngày', ngay: 1, html: '<div class="chips">' + [[0, 'Mọi ngày'], [7, '7 ngày'], [30, '30 ngày']].map(function (x) {
      var tu = x[0] ? atlNgayLui(x[0]) : '';
      var n = goc.filter(function (a) { return !tu || (a.ngay && a.ngay >= tu); }).length;
      return chip('data-atlngay', String(x[0]), x[1], n, ATL_APP.ngay === x[0]);
    }).join('') + '</div>' });
  }
  o.innerHTML = '<div style="padding-bottom:10px">' + locGon(ho) + '</div>';
}

async function scrAtelierApps() {
  atlDungNghe();
  vgbCss(); atlCss();
  var luot = ++ATL_APP.luot, conMan = vgbManNay();
  frame('App', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang tải app...</div></div>');
  var kq;
  try { kq = await api('vagabond.atelier.ds_app', {}); }
  catch (e) {
    if (luot !== ATL_APP.luot || !conMan()) return;
    var b0 = frame('App', '<div class="emp"><div class="e1">⚠️</div><div class="e2">Chưa tải được app: ' + h(errMsg(e)) + '</div>' +
      '<button class="btn gh" id="atlAppLai" style="margin-top:12px;min-height:44px">Thử lại</button></div>');
    var tl = b0.querySelector('#atlAppLai'); if (tl) tl.onclick = scrAtelierApps;
    return;
  }
  if (luot !== ATL_APP.luot || !conMan()) return;
  ATL_APP.kq = kq;
  if (kq.tat || !kq.duoc_tao) {
    frame('App', '<div class="emp"><div class="e1">🧩</div><div class="e2">' + (kq.tat ? 'Vagabond Atelier đang tắt. Quản trị hệ thống bật lại ở Cài đặt Vagabond Atelier.'
      : 'Tạo app mở cho tài khoản nhân viên của tiệm. Tài khoản này chưa có chức vụ, báo quản trị hệ thống xếp chức vụ.') + '</div></div>');
    return;
  }
  if (ATL_APP.nguon === 'toi' && !(kq.cua_toi || []).length && (kq.bo_phan_ds || []).length) ATL_APP.nguon = 'bo_phan';
  atlNapO((kq.cua_toi || []).concat(kq.bo_phan_ds || []).map(function (a) {
    return { name: a.name, ten: a.ten, loai: a.loai, canh_bao_chu: a.cua_toi ? a.canh_bao_chu : '' };
  }));
  (kq.bo_phan_ds || []).forEach(function (a) { var x = VGB_ATL['AT:' + a.name]; if (x) x.chung = 1; });
  vgbAtlHub();
  var html = '<div class="atlthe"><div class="atlsec"><b style="font-size:17px">App làm việc</b>' +
    '<button type="button" class="atlnut atlnut-nho" id="atlAppTao">+ Tạo app</button></div>' +
    '<div class="atld2" style="margin-top:6px">Hoặc bấm nút trợ lý ở đầu mọi màn, nói việc muốn app làm. App bộ phận chia sẻ thì bạn dùng được ngay.</div></div>' +
    '<div style="margin:0 12px 10px"><input id="atlAppTim" class="vgbtim" type="search" autocomplete="off" placeholder="Tìm app theo tên, mặt hàng, người tạo" value="' + h(ATL_APP.tim) + '"></div>' +
    '<div id="atlAppChip" style="margin:0 4px"></div><div class="card" id="atlAppDs"></div>';
  var b = frame('App', html);
  atlVeChipApp();
  atlVeDsApp();
  var oTim = document.getElementById('atlAppTim');
  if (oTim) oTim.oninput = function () { ATL_APP.tim = oTim.value; atlVeDsApp(); };
  b.onclick = function (e) {
    var t = e.target;
    if (t.closest('#atlAppTao')) { atlMoi(); return vgbGo('ATTAO'); }
    var n = t.closest('[data-atlnguon]');
    if (n) { ATL_APP.nguon = n.getAttribute('data-atlnguon'); ATL_APP.tt = 'tat'; atlVeChipApp(); return atlVeDsApp(); }
    var tt = t.closest('[data-atltt]');
    if (tt) { ATL_APP.tt = tt.getAttribute('data-atltt'); atlVeChipApp(); return atlVeDsApp(); }
    var ng = t.closest('[data-atlngay]');
    if (ng) { ATL_APP.ngay = Number(ng.getAttribute('data-atlngay')) || 0; atlVeChipApp(); return atlVeDsApp(); }
    var gy = t.closest('[data-atlgoiy]');
    if (gy) return gy.getAttribute('data-atlloai') === 'app_ai' ? atlAiMoi(gy.getAttribute('data-atlgoiy')) : tlMoTaoApp(gy.getAttribute('data-atlgoiy'));
    var r = t.closest('[data-go]');
    if (r) return vgbGo(r.getAttribute('data-go'));
  };
}

/* ===== v917: App AI tự do của Vagabond Atelier (#825 đợt 2) =====
   Anh Việt chọn 19/12/2026 ("Làm, AI đọc được số nội bộ"): câu tạo app không nói so giá hay theo dõi giá của
   một mặt hàng có trong danh mục thì thành App AI: lời dặn + thứ AI được đọc (chỉ đọc) + lúc chạy.
   Kết quả là BẢN NHÁP trên trang kết quả, chỉ người chạy xem; chia sẻ app chỉ chia sẻ cách làm.
   Tiền AI có trần mỗi app và cả tiệm mỗi tháng, máy chủ giữ tiền trước mỗi lần gọi (atelier_ai.py). */

var ATLAI = { luot: 0, kq: null, ch: null, name: null, cau: [], dangLuu: false, hen: null, bai: [], hoiChay: null, lanNay: null };

function atlAiCss() {
  atlCss();
  if (document.getElementById('atlAiCss')) return;
  var s = document.createElement('style');
  s.id = 'atlAiCss';
  s.textContent =
    '.aink{font-size:13px;font-weight:700;color:#475467;text-transform:uppercase;letter-spacing:.04em;margin:16px 0 8px}' +
    '.aidan{background:#f9fafb;border-radius:14px;padding:12px 14px;font-size:16px;line-height:1.5;color:#121619;white-space:pre-wrap}' +
    '.aichips{display:flex;flex-wrap:wrap;gap:8px}' +
    '.aic{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border-radius:999px;border:1.5px solid #d0d5dd;' +
    'font-size:14px;font-weight:600;background:#fff;color:#121619;cursor:pointer;font-family:inherit}' +
    '.aic.on{background:#121619;color:#fff;border-color:#121619}' +
    '.aic.khoa{background:#f2f4f7;color:#667085;border-style:dashed;cursor:default}' +
    '.aigiai{font-size:13px;color:#667085;line-height:1.45;margin-top:8px}' +
    '.aiphi{display:flex;justify-content:space-between;align-items:baseline;gap:10px;font-size:15px;padding:6px 0}' +
    '.aiphi b{font-variant-numeric:tabular-nums;white-space:nowrap}' +
    '.aiten{width:100%;box-sizing:border-box;min-height:46px;padding:0 14px;border:1.5px solid #d0d5dd;border-radius:14px;font-size:16px;font-family:inherit}' +
    '.aikq{padding:12px 0;border-bottom:1px solid #f2f4f7}.aikq:last-child{border-bottom:0}' +
    '.aikq b{font-size:16px}.aikq .atld2{font-size:14px}' +
    '.aiviec{font-size:15px;line-height:1.5;padding:6px 0}' +
    '.ailan{display:flex;align-items:center;gap:10px;min-height:48px;padding:6px 0;border-bottom:1px solid #f2f4f7;font-size:14px}' +
    '.ailan:last-child{border-bottom:0}.ailan span.t{flex:1;min-width:0}' +
    '.ainhom{font-size:13px;color:#667085;margin:10px 0 6px}.ainhom:first-child{margin-top:0}' +
    '.aican{background:#fffaeb;border:1.5px solid #fedf89;border-radius:14px;padding:12px 14px;margin:12px 0;font-size:14px;line-height:1.5;color:#7a2e0e}' +
    '.aican b{display:block;margin-bottom:4px;font-size:15px}' +
    '.aibai{border:1.5px solid #eaecf0;border-radius:14px;padding:12px 14px;margin:10px 0}' +
    '.aibai img{width:100%;max-height:220px;object-fit:cover;border-radius:10px;margin:8px 0;display:block}' +
    '.aibai .nd{font-size:15px;line-height:1.55;white-space:pre-wrap;color:#121619}' +
    '.aibai .dau{display:flex;align-items:center;gap:10px}.aibai .dau b{flex:1;min-width:0;font-size:16px}' +
    '.aichep{min-height:44px;padding:0 16px;border-radius:999px;border:1.5px solid #121619;background:#fff;font-size:14px;font-weight:600;font-family:inherit;cursor:pointer}' +
    '.ailn{width:100%;box-sizing:border-box;min-height:46px;padding:10px 14px;border:1.5px solid #d0d5dd;border-radius:14px;font-size:16px;font-family:inherit}';
  document.head.appendChild(s);
}

function atlAiTien(n) { return money(n) + ' đ'; }

/* Chip trạng thái lần chạy, màu kèm chữ (luật 2b). */
function atlAiChipLan(r) {
  if (!r) return '';
  if (r.trang_thai === 'Đang chạy') return '<span class="atlchip vang">Đang chạy</span>';
  if (r.trang_thai === 'Lỗi') return '<span class="atlchip do">Lỗi</span>';
  if (r.trang_thai === 'Tạm dừng') return '<span class="atlchip xam">Tạm dừng</span>';
  return '<span class="atlchip xanh">Xong</span>';
}

/* Mở màn tạo App AI từ một câu. thay: thay màn đang đứng (màn Tạo app vừa nhận ra câu là việc tự do). */
function atlAiMoi(cau, thay) {
  ATLAI.luot++;
  ATLAI.kq = null; ATLAI.ch = null; ATLAI.name = null; ATLAI.cau = cau ? [cau] : []; ATLAI.dangLuu = false;
  go(scrAtlAiTao, !!thay);
  return atlAiXem({ cau: cau || '' });
}

/* Sửa một App AI đã lưu: mở màn tạo với cấu hình hiện có. */
function atlAiSua(m) {
  ATLAI.luot++;
  ATLAI.kq = m; ATLAI.ch = m.cau_hinh; ATLAI.name = m.name; ATLAI.cau = []; ATLAI.dangLuu = false;
  go(scrAtlAiTao);
}

/* Đọc lại ô tên, ô lời dặn trên màn vào cấu hình trước mỗi thao tác, để vẽ lại không mất chữ đang gõ. */
function atlAiDocO() {
  var ch = ATLAI.ch;
  if (!ch) return null;
  var t = document.getElementById('aiTen'), d = document.getElementById('aiDan');
  if (t) ch.ten = t.value;
  if (d) ch.loi_dan = d.value;
  return ch;
}

/* Chữ trong ô tên, ô lời dặn đang có trên màn (null khi màn chưa có ô). */
function atlAiChuO() {
  var t = document.getElementById('aiTen'), d = document.getElementById('aiDan');
  return (t && d) ? { ten: t.value, dan: d.value } : null;
}

/* Hỏi máy chủ bản xem trước (không gọi AI, không lưu). Màn cũ trả lời muộn thì không vẽ đè (số lượt). */
async function atlAiXem(tham) {
  var luot = ++ATLAI.luot, conMan = vgbManNay(), chu0 = atlAiChuO();
  var kq;
  try { kq = await api('vagabond.atelier_ai.xem_truoc', tham); }
  catch (e) {
    if (luot !== ATLAI.luot || !conMan()) return;
    if (!ATLAI.kq) {
      var b0 = frame('App AI mới', '<div class="emp"><div class="e1">⚠️</div><div class="e2">Chưa đọc được câu: ' + h(errMsg(e)) + '</div>' +
        '<button class="btn gh" id="aiLai" style="margin-top:12px;min-height:44px">Thử lại</button></div>');
      var tl = b0.querySelector('#aiLai'); if (tl) tl.onclick = function () { atlAiXem(tham); };
      return;
    }
    return baoTin(errMsg(e), 'Chưa kiểm được cấu hình');
  }
  if (luot !== ATLAI.luot || !conMan() || S.stack[S.stack.length - 1] !== scrAtlAiTao) return;
  /* Giữ tên, giờ chạy kế, chủ app của app đang sửa: bản xem trước chỉ trả phần cấu hình. */
  if (ATLAI.kq && ATLAI.name) { kq.name = ATLAI.name; kq.ten = ATLAI.kq.ten; }
  /* Người dùng gõ (hay nói) thêm vào tên, lời dặn trong lúc chờ: giữ chữ đang có trên màn, không vẽ lại chữ lúc bấm. */
  var chu1 = atlAiChuO();
  if (chu0 && chu1 && kq.cau_hinh) {
    if (chu1.ten !== chu0.ten) kq.cau_hinh.ten = chu1.ten;
    if (chu1.dan !== chu0.dan) kq.cau_hinh.loi_dan = chu1.dan;
  }
  ATLAI.kq = kq; ATLAI.ch = kq.cau_hinh;
  scrAtlAiTao();
}

/* v941: chip nguồn chia theo nhóm (Thương hiệu và món, Vận hành, Thu mua, Mạng) để 9 nguồn vẫn dễ chọn. */
function atlAiChipCc(kq, ch) {
  var bat = ch.cong_cu || [], nhom = [], theo = {};
  (kq.cong_cu || []).forEach(function (c) {
    var n = c.nhom || '';
    if (!theo[n]) { theo[n] = []; nhom.push(n); }
    theo[n].push(c);
  });
  return nhom.map(function (n) {
    return (n ? '<div class="ainhom">' + h(n) + '</div>' : '') + '<div class="aichips">' + theo[n].map(function (c) {
      var on = bat.indexOf(c.k) >= 0;
      return '<button type="button" class="aic' + (on ? ' on' : '') + (c.duoc ? '' : ' khoa') + '" data-aicc="' + h(c.k) + '"' +
        (c.duoc ? '' : ' aria-disabled="true"') + ' aria-pressed="' + (on ? 'true' : 'false') + '">' + h(c.ten) + '</button>';
    }).join('') + '</div>';
  }).join('') + '<div class="aigiai">' + (kq.cong_cu || []).filter(function (c) { return bat.indexOf(c.k) >= 0; }).map(function (c) {
    return '<div><b>' + h(c.ten) + ':</b> ' + h(c.giai) + '</div>';
  }).join('') + ((kq.cong_cu || []).some(function (c) { return !c.duoc; }) ?
    '<div>Ô gạch nét đứt: tài khoản của bạn không được xem phần đó nên AI cũng không đọc.</div>' : '') +
    '<div>AI không tự ghi sổ, không tự đặt hàng, không gửi tin ra ngoài.</div></div>';
}

function atlAiChipLich(kq, ch) {
  var ds = kq.lich || [], dang = ch.lich || 'tay';
  var giai = (ds.filter(function (l) { return l.k === dang; })[0] || {}).giai || '';
  return '<div class="aichips">' + ds.map(function (l) {
    return '<button type="button" class="aic' + (l.k === dang ? ' on' : '') + '" data-ailich="' + h(l.k) + '" aria-pressed="' +
      (l.k === dang ? 'true' : 'false') + '">' + h(l.ten) + '</button>';
  }).join('') + '</div><div class="aigiai">' + h(giai) + '</div>';
}

/* v941: khung "Máy cần biết thêm": lời dặn còn thiếu điều cần biết, máy hỏi TRƯỚC khi chạy nên chưa tốn tiền.
   chay: đang trên trang app, có nút chạy luôn để AI tự chọn. */
function atlAiCan(hoi, chay) {
  if (!(hoi || []).length) return '';
  return '<div class="aican" id="aiCan" role="status"><b>Máy cần biết thêm</b>' + hoi.map(function (t) { return '<div>' + h(t) + '</div>'; }).join('') +
    '<div style="margin-top:6px">' + (chay ? 'Ghi vào ô Lần này làm gì rồi bấm Chạy ngay, hoặc để AI tự chọn.' :
      'Thêm vào lời dặn, hoặc để mỗi lần chạy ghi ở ô Lần này làm gì. Chưa tốn tiền AI.') + '</div>' +
    (chay ? '<div class="atlhang" style="justify-content:flex-start;margin-top:8px"><button type="button" class="atlnut atlnut-vien" id="aiChayLuon">Chạy luôn, để AI tự chọn</button></div>' : '') +
    '</div>';
}

function scrAtlAiTao() {
  atlDungNghe();
  atlAiCss();
  var kq = ATLAI.kq, ch = ATLAI.ch, tieu = ATLAI.name ? 'Sửa App AI' : 'App AI mới';
  if (!kq || !ch) {
    frame(tieu, '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang đọc câu của bạn...</div></div>');
    return;
  }
  var html = '<div class="atlnhan">Vagabond Atelier</div><div class="atlthe">' +
    '<div class="atlten"><div class="hi">' + vgbUiKy(atlIc('app_ai'), 24) + '</div><b style="flex:1">App AI</b></div>' +
    '<div class="aink">Tên app</div><input id="aiTen" class="aiten" maxlength="60" aria-label="Tên app" placeholder="Ví dụ: Nguồn trái cây theo mùa" value="' + h(ch.ten || '') + '">' +
    '<div class="aink">Lời dặn</div>' +
    '<div class="atlov"><textarea id="aiDan" class="atlo" maxlength="600" style="min-height:140px" aria-label="Lời dặn" placeholder="Viết hoặc nói việc app cần làm, ví dụ: Đầu mỗi tháng tìm nguồn trái cây theo mùa ở TP HCM và Đà Lạt cho tiệm bánh.">' +
    h(ch.loi_dan || '') + '</textarea><button type="button" class="atlmic" data-atlmic="aiDan" aria-label="Nói thay vì gõ">' + ATL_MIC + '</button></div>' +
    '<div class="atlnghe" id="aiDanNghe" aria-live="polite"></div>' + atlAiCan(kq.hoi, false) +
    '<div class="aink">AI được đọc (chỉ đọc)</div>' + atlAiChipCc(kq, ch) +
    '<div class="aink">Chạy khi nào</div>' + atlAiChipLich(kq, ch) +
    '<div class="aink">Kết quả</div><div class="aigiai" style="margin-top:0">Về trang kết quả của app dưới dạng bản nháp. Chỉ người chạy xem được kết quả của mình.</div>' +
    '<div class="aink">Tiền AI</div>' +
    '<div class="aiphi"><span>Mỗi lần chạy (ước)</span><b>khoảng ' + atlAiTien(kq.uoc || 0) + '</b></div>' +
    '<div class="aiphi"><span>Trần mỗi app một tháng</span><b>' + atlAiTien(kq.tran_app || 0) + '</b></div>' +
    '<div class="aigiai">Cả tiệm tối đa ' + atlAiTien(kq.tran_tiem || 0) + ' một tháng. Hết trần thì app nghỉ tới tháng sau.</div>';
  if ((kq.hoi_lai || []).length) html += '<div class="atlhoi">' + kq.hoi_lai.map(function (t) { return '<div>' + h(t) + '</div>'; }).join('') + '</div>';
  html += '<div class="atlhang"><button type="button" class="atlnut atlnut-vien" id="aiLuu">' + (ATLAI.name ? 'Lưu thay đổi' : 'Lưu app') + '</button>' +
    '<button type="button" class="atlnut" id="aiLuuChay">Lưu và chạy thử</button></div></div>';
  var b = frame(tieu, html);
  b.onclick = function (e) {
    var t = e.target;
    var mic = t.closest('[data-atlmic]');
    if (mic) return atlNghe(mic);
    var cc = t.closest('[data-aicc]');
    if (cc) {
      if (cc.classList.contains('khoa')) return toast('Tài khoản của bạn không được xem phần này. Cần thì báo quản trị hệ thống.', 3200);
      var c = atlAiDocO(), k = cc.getAttribute('data-aicc'), ds = (c.cong_cu || []).slice(), i = ds.indexOf(k);
      if (i >= 0) ds.splice(i, 1); else ds.push(k);
      c.cong_cu = ds;
      return atlAiXem({ cau_hinh: JSON.stringify(c) });
    }
    var li = t.closest('[data-ailich]');
    if (li) { var c2 = atlAiDocO(); c2.lich = li.getAttribute('data-ailich'); return atlAiXem({ cau_hinh: JSON.stringify(c2) }); }
    if (t.closest('#aiLuu')) return atlAiLuu(false, t.closest('#aiLuu'));
    if (t.closest('#aiLuuChay')) return atlAiLuu(true, t.closest('#aiLuuChay'));
  };
}

/* Lưu (và chạy thử). Một cờ lưu chung khoá cả hai nút tới khi máy chủ trả lời (bấm hai lần không ra hai app). */
async function atlAiLuu(chayLuon, nut) {
  var ch = atlAiDocO();
  if (!ch || ATLAI.dangLuu) return;
  ATLAI.dangLuu = true;
  var luot = ATLAI.luot, conMan = vgbManNay();
  var cacNut = Array.prototype.slice.call(document.querySelectorAll('#aiLuu,#aiLuuChay'));
  cacNut.forEach(function (x) { x.disabled = true; });
  var chuCu = nut ? nut.textContent : '';
  if (nut) nut.textContent = 'Đang lưu...';
  var m;
  try { m = await api('vagabond.atelier_ai.luu', { cau_hinh: JSON.stringify(ch), cau_goc: ATLAI.cau.join('\n'), name: ATLAI.name || '' }); }
  catch (e) {
    ATLAI.dangLuu = false;
    if (luot === ATLAI.luot && conMan()) { cacNut.forEach(function (x) { x.disabled = false; }); if (nut) nut.textContent = chuCu; }
    return baoTin(errMsg(e), 'Chưa lưu được');
  }
  ATLAI.dangLuu = false;
  VGB_ATL['AT:' + m.name] = { ten: m.ten, loai: 'app_ai', canh_bao: '' };
  vgbAtlHub();
  var lan = null;
  if (chayLuon) {
    try { lan = await api('vagabond.atelier_ai.chay', { name: m.name }); }
    catch (e2) { baoTin(errMsg(e2), 'Đã lưu app nhưng chưa chạy được'); }
  }
  /* Codex #924: máy chủ hỏi lại (lời dặn thiếu) thì CHƯA có lần chạy: mang câu hỏi sang trang app, có nút Chạy luôn. */
  var hoi = lan && (lan.hoi || []).length ? lan.hoi : null;
  if (hoi) { ATLAI.hoiChay = { app: m.name, hoi: hoi }; lan = null; }
  toast(hoi ? 'Đã lưu. Máy cần biết thêm trước khi chạy, xem khung vàng.' : lan && lan.lan ? 'Đã lưu. AI đang làm, kết quả hiện ở trang này.' :
    (ATLAI.name ? 'Đã lưu thay đổi.' : 'Đã lưu app.'), 3200);
  /* Đã rời màn hoặc đã mở bản nháp khác trong lúc chờ: app vẫn lưu, không kéo người dùng về. */
  if (luot !== ATLAI.luot || !conMan()) return;
  ATLAI.luot++;
  go(function () { return scrAtelierMo(m.name); }, true);
}

/* Màn một App AI (scrAtelierMo gọi khi máy chủ trả loai app_ai). */
function atlAiVe(m, name) {
  atlAiCss();
  if (ATLAI.hen) { clearTimeout(ATLAI.hen); ATLAI.hen = null; }
  var chu = m.cua_toi !== false;
  VGB_ATL['AT:' + m.name] = { ten: m.ten, loai: 'app_ai', canh_bao: '', chung: chu ? 0 : 1 };
  vgbAtlHub();
  var k = 'AT:' + m.name, da = atlDaGhim(k), moi = m.moi, ch = m.cau_hinh || {};
  var html = '<div class="atlnhan">App AI</div><div class="atlthe">' +
    '<div class="atlten"><div class="hi">' + vgbUiKy(atlIc('app_ai'), 24) + '</div><b style="flex:1">' + h(m.ten) + '</b>' +
    '<span class="vgbgb atlghim' + (da ? ' on' : '') + '" id="atlGhimNut" role="button" tabindex="0" data-phim="1" aria-label="' + (da ? 'Bỏ ghim' : 'Ghim lên trang chủ') + '">' +
    vgbUiKy('📌', 20) + '</span></div>';
  html += atlVeChiaSe(m, chu);
  if ((m.loi || []).length) html += '<div class="atlhoi">' + m.loi.map(function (t) { return '<div>' + h(t) + '</div>'; }).join('') + '</div>';
  html += '<div class="aink">Lời dặn</div><div class="aidan">' + h(ch.loi_dan || '') + '</div>' +
    '<dl class="atlcfg">' + (m.mo_ta || []).map(function (d) {
      var i = d.indexOf(': ');
      return i > 0 ? '<dt>' + h(d.slice(0, i)) + '</dt><dd>' + h(d.slice(i + 2)) + '</dd>' : '<dt></dt><dd>' + h(d) + '</dd>';
    }).join('') + (m.chay_tiep ? '<dt>Lần chạy kế</dt><dd>' + h(atlGio(m.chay_tiep)) + '</dd>' : '') +
    (chu ? '<dt>Tiền AI tháng này</dt><dd>' + atlAiTien(m.da_dung_thang || 0) + ' / ' + atlAiTien(m.tran_app || 0) + '</dd>' : '') + '</dl>';
  var dangChay = moi && moi.trang_thai === 'Đang chạy';
  /* v941: ô Lần này làm gì, dặn riêng lần chạy này (món nào, đăng ở đâu). Giữ chữ đã gõ khi màn vẽ lại. */
  var lnCu = document.getElementById('aiLanNay'), lnGiu = ATLAI.lanNay;
  var lnChu = lnCu && lnCu.getAttribute('data-app') === m.name ? lnCu.value : (lnGiu && lnGiu.app === m.name ? lnGiu.chu : '');
  html += '<div class="aink">Lần này làm gì</div><div class="atlov"><textarea id="aiLanNay" data-app="' + h(m.name) + '" class="ailn atlo" maxlength="300" style="min-height:88px" ' +
    'aria-label="Lần này làm gì" placeholder="Không bắt buộc. Ví dụ: bài cho bánh Noel, đăng Facebook.">' + h(lnChu || '') +
    '</textarea><button type="button" class="atlmic" data-atlmic="aiLanNay" aria-label="Nói thay vì gõ">' + ATL_MIC + '</button></div>' +
    '<div class="atlnghe" id="aiLanNayNghe" aria-live="polite"></div><div id="aiCanVo">' + (ATLAI.hoiChay && ATLAI.hoiChay.app === m.name ? atlAiCan(ATLAI.hoiChay.hoi, true) : '') + '</div>';
  html += '<div class="atlhang">' + (chu ? '<button type="button" class="atlnut atlnut-vien" id="aiTat" style="border-color:#d92d20;color:#b42318">Tắt app</button>' +
    '<button type="button" class="atlnut atlnut-vien" id="aiSua">Sửa</button>' : '') +
    '<button type="button" class="atlnut" id="aiChay"' + (dangChay || !(m.luot_con > 0) || (m.loi || []).length ? ' disabled' : '') + '>' +
    (dangChay ? 'AI đang làm...' : 'Chạy ngay') + '</button></div>' +
    (m.luot_con > 0 ? '' : '<div class="aigiai" style="text-align:right">Hôm nay bạn đã chạy đủ lượt, mai chạy tiếp.</div>') + '</div>';
  html += '<div id="aiKqVo">' + atlAiVeLan(moi) + '</div>';
  if ((m.lan || []).length > 1) {
    html += '<div class="atlthe"><h3>Các lần chạy của bạn</h3>' + m.lan.map(function (r) {
      return '<div class="ailan">' + atlAiChipLan(r) + '<span class="t">' + h(atlGio(r.bat_dau)) + (r.theo_lich ? ' (theo lịch)' : '') + '</span>' +
        '<b>' + atlAiTien(r.tien || 0) + '</b></div>';
    }).join('') + '</div>';
  }
  var b = frame(m.ten || 'App AI', html, { taiLai: function () { return scrAtelierMo(name); } });
  if (dangChay) atlAiHoi(m, moi.name);
  b.onclick = async function (e) {
    var t = e.target;
    var mic = t.closest('[data-atlmic]');
    if (mic) return atlNghe(mic);
    var chep = t.closest('[data-aichep]');
    if (chep) return atlAiChep(chep);
    if (t.closest('#aiChayLuon')) return atlAiChay(m, document.getElementById('aiChay'), true);
    if (t.closest('#atlGhimNut')) { await atlGhim(k, !atlDaGhim(k)); return scrAtelierMo(name); }
    var cs = t.closest('#atlChiaSe');
    if (cs) return atlDoiChiaSe(m, cs);
    if (t.closest('#aiSua')) return atlAiSua(m);
    if (t.closest('#aiChay')) return atlAiChay(m, t.closest('#aiChay'));
    if (t.closest('#aiTat')) {
      if (!await confirmSheet('Tắt app ' + m.ten, 'App ngừng chạy theo lịch, bỏ khỏi ô ghim. Các lần chạy cũ vẫn giữ.', 'Tắt app', true)) return;
      try { await api('vagabond.atelier.tat', { name: m.name }); } catch (e2) { return baoTin(errMsg(e2), 'Chưa tắt được'); }
      if (atlDaGhim(k)) await atlGhim(k, false);
      delete VGB_ATL[k]; delete VGB_HUB[k];
      toast('Đã tắt app.', 2600);
      return back();
    }
  };
}

/* Thẻ kết quả một lần chạy. Kết quả là bản nháp: AI có thể sai, link chỉ từ trang AI đã tìm. */
function atlAiVeLan(r) {
  if (!r) return '<div class="atlthe"><div class="atlmo" style="padding:4px 0">Bạn chưa chạy app này. Bấm Chạy ngay, AI làm xong thì kết quả hiện ở đây.</div></div>';
  var dau = '<div class="atlsec"><b style="font-size:17px">Lần chạy ' + h(atlGio(r.bat_dau)) + '</b>' + atlAiChipLan(r) + '</div>';
  if (r.trang_thai === 'Đang chạy') {
    return '<div class="atlthe">' + dau + '<div class="atld2" style="margin-top:8px;font-size:14px">AI đang tìm và đọc, thường mất 1 tới 3 phút. ' +
      'Bạn rời màn này cũng được, kết quả vẫn lưu lại.</div></div>';
  }
  if (r.trang_thai !== 'Xong') {
    return '<div class="atlthe">' + dau + '<div class="atlhoi">' + h(r.loi || 'Lần chạy chưa xong.') + '</div></div>';
  }
  var kq = r.ket_qua || {};
  var html = '<div class="atlthe">' + dau + '<div class="atld2" style="margin-top:6px;font-size:14px">' +
    (r.theo_lich ? 'Chạy theo lịch. ' : '') + 'Tốn ' + atlAiTien(r.tien || 0) + '. Đây là bản nháp, bạn kiểm lại trước khi dùng.</div>' +
    (r.lan_nay ? '<div class="atld2" style="margin-top:6px;font-size:14px"><b>Lần này:</b> ' + h(r.lan_nay) + '</div>' : '') +
    (kq.tom_tat ? '<div class="atltom" style="font-size:15px">' + h(kq.tom_tat) + '</div>' : '') + '</div>';
  ATLAI.bai = kq.bai_viet || [];
  if (ATLAI.bai.length) {
    html += '<div class="atlthe"><h3>Bài viết</h3>' + ATLAI.bai.map(function (bv, i) {
      return '<div class="aibai"><div class="dau"><b>' + h(bv.tieu_de || ('Bài ' + (i + 1))) + '</b>' +
        '<button type="button" class="aichep" data-aichep="' + i + '">Chép</button></div>' +
        (bv.anh ? '<img src="' + h(bv.anh) + '" alt="">' : '') + '<div class="nd">' + h(bv.noi_dung || '') + '</div></div>';
    }).join('') + '<div class="aigiai">Bấm Chép rồi dán vào Facebook, Instagram, Zalo. Đọc lại trước khi đăng.</div></div>';
  }
  (kq.muc || []).forEach(function (mc) {
    html += '<div class="atlthe">' + (mc.tieu_de ? '<h3>' + h(mc.tieu_de) + '</h3>' : '') + (mc.dong || []).map(function (d) {
      return '<div class="aikq"><div><b>' + h(d.ten || '') + '</b> ' + (d.nhan ? '<span class="atlchip xam">' + h(d.nhan) + '</span>' : '') + '</div>' +
        (d.chu ? '<div class="atld2">' + h(d.chu) + '</div>' : '') +
        (d.nguon ? '<div>' + atlLk(d.nguon, 'Nguồn: ' + atlMien(d.nguon), true) + '</div>' : '') + '</div>';
    }).join('') + '</div>';
  });
  if ((kq.viec_de_xuat || []).length) {
    html += '<div class="atlthe"><h3>Việc đề xuất</h3>' + kq.viec_de_xuat.map(function (v, i) {
      return '<div class="aiviec">' + (i + 1) + '. ' + h(v) + '</div>';
    }).join('') + '</div>';
  }
  return html;
}

/* Bấm Chạy ngay: máy chủ xếp việc nền (đang có lần chạy thì trả lần đó), màn hỏi lại tới khi xong. */
/* v941: gửi kèm ô Lần này làm gì. Máy chủ trả "hoi" (lời dặn còn thiếu, ô trống) thì CHƯA chạy, chưa tốn tiền:
   hiện câu hỏi ngay trên màn, người dùng ghi vào ô hoặc bấm Chạy luôn (boHoi). */
async function atlAiChay(m, nut, boHoi) {
  if (!nut || nut.disabled) return;
  var o = document.getElementById('aiLanNay'), lanNay = o ? o.value.trim() : '';
  nut.disabled = true; nut.textContent = 'Đang gửi...';
  var conMan = vgbManNay(), r;
  try { r = await api('vagabond.atelier_ai.chay', { name: m.name, lan_nay: lanNay, bo_hoi: boHoi ? 1 : 0 }); }
  catch (e) {
    if (conMan()) { nut.disabled = false; nut.textContent = 'Chạy ngay'; }
    return baoTin(errMsg(e), 'Chưa chạy được');
  }
  if (!conMan()) return;
  if (r.hoi) {
    ATLAI.hoiChay = { app: m.name, hoi: r.hoi };
    nut.disabled = false; nut.textContent = 'Chạy ngay';
    var vo = document.getElementById('aiCanVo');
    if (vo) vo.innerHTML = atlAiCan(r.hoi, true);
    if (o) { try { o.focus(); } catch (e2) { } }
    return;
  }
  ATLAI.hoiChay = null; ATLAI.lanNay = null;
  if (o) o.value = '';
  if (r.da_co) toast('App đang chạy rồi, chờ kết quả lần này.', 2600);
  scrAtelierMo(m.name);
}

/* Chép một bài viết vào bộ nhớ tạm. Trình duyệt không cho chép thì chọn sẵn chữ để người dùng tự chép. */
async function atlAiChep(nut) {
  var bv = (ATLAI.bai || [])[+nut.getAttribute('data-aichep')];
  if (!bv) return;
  var chu = bv.noi_dung || '';
  try {
    await navigator.clipboard.writeText(chu);
    nut.textContent = 'Đã chép';
    toast('Đã chép bài. Dán vào nơi đăng.', 2200);
    return;
  } catch (e) { }
  var t = document.createElement('textarea');
  t.value = chu; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0';
  document.body.appendChild(t); t.select();
  var ok = false;
  try { ok = document.execCommand('copy'); } catch (e2) { }
  document.body.removeChild(t);
  if (ok) { nut.textContent = 'Đã chép'; toast('Đã chép bài. Dán vào nơi đăng.', 2200); }
  else toast('Máy này chưa cho chép tự động. Giữ ngón tay trên bài để chọn rồi chép.', 3200);
}

/* Hỏi lại lần chạy mỗi 4 giây, tối đa 15 phút. Rời màn hoặc vẽ lại thì thôi hỏi (vgbManNay + số lượt). */
function atlAiHoi(m, lan) {
  var luot = ++ATLAI.luot, conMan = vgbManNay(), bd = Date.now();
  var buoc = async function () {
    ATLAI.hen = null;
    if (luot !== ATLAI.luot || !conMan()) return;
    var r;
    try { r = await api('vagabond.atelier_ai.lan_chay', { name: lan }); } catch (e) { r = null; }
    if (luot !== ATLAI.luot || !conMan()) return;
    if (r && r.trang_thai !== 'Đang chạy') return scrAtelierMo(m.name);
    if (Date.now() - bd > 15 * 60 * 1000) return;
    ATLAI.hen = setTimeout(buoc, 4000);
  };
  ATLAI.hen = setTimeout(buoc, 4000);
}
