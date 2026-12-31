/* ============ HO SO THANH TOAN NHA CUNG CAP (APP) ============================
   Anh Viet 13/08/2026: "anh thay thao tac tren desktop bi roi qua nen minh
   lam tren app". Ba man: danh sach co chip, lap ho so bang cach tick hoa don,
   va man chi tiet mang ca chuoi duyet.

   Luong: thu mua lap -> ke toan (FIN) duyet -> giam doc duyet -> ke toan
   chuyen tien, may do SePay khop giao dich roi sinh but toan clear cong no
   -> bam mot nut gui thu bao nha cung cap. */
var hsTT = '', hsNcc = '', hsTu = null, hsDen = null, hsKhoang = 90, hsTim = '', hsLoai = '', hsCpThue = '';
/* Chi Dung, qua issue #196: *"sau 1 thoi gian can tim lai so app hay nha
   cung cap do thanh toan khi nao chi can loc la ra"*. Ba manh cua cau do:
   o tim (`hsTim`), ngay da chi hien ngay tren danh sach, va chip loc theo
   tai khoan da chi (`hsTkChi`).
   `hsTim` von da co tu truoc va da duoc gui len may chu, nhung KHONG CO O
   NHAP nao dat gia tri cho no - mot tham so chet.

   HAI BIEN CHO O TIM, khong phai mot:
     `hsTimGo` - chu DANG NAM TRONG O, giu ngoai DOM.
     `hsTim`   - chu DA AP, tuc la cai dang duoc gui len may chu.
   Codex neu tren PR #207: ban dau chi co `hsTim`, va no chi duoc ghi luc bam
   Enter. Ai go xong roi bam mot chip thay vi bam Enter thi man ve lai, dong
   `oTim.value = hsTim` tra ve chu CU, chu vua go bien mat khong dau vet. Tach
   lam hai thi go toi dau con nguyen toi do, ma van chi hoi may chu khi bam
   Enter. */
var hsTkChi = '', hsTimGo = '';
var hsViec = '';
var hsCuaDoc = 'apptt';
/* v930: hồ sơ mở thẳng từ tin Zalo: /ho-so-thanh-toan?mo=<mã>&buoc=<bước lúc gửi tin>
   (tin_ho_so_tt.py). Chỉ nhận khi đúng đường của màn này, mã chỉ gồm chữ, số, gạch nối
   (cùng cách 60 tdMoTuDiaChi). buoc là trạng thái lúc máy gửi tin: hồ sơ đã sang bước
   khác thì màn ghi rõ ai đã xử lý, nút cũ không còn (luật 4, bo-tin-theo-vi-tri). */
function hsMoTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/ho-so-thanh-toan') return null;
  var q;
  try { q = new URLSearchParams(String(tim || '')); } catch (e) { return null; }
  var mo = String(q.get('mo') || '').trim(), buoc = String(q.get('buoc') || '').trim();
  if (!/^[A-Za-z0-9-]{3,40}$/.test(mo)) return null;
  if (HS_TT_TEN.indexOf(buoc) < 0) buoc = '';
  return { mo: mo, buoc: buoc };
}
var HS_TT_TEN = ['Nhap', 'Cho ke toan', 'Cho giam doc', 'Da duyet', 'Da thanh toan', 'Tu choi', 'Huy'];
var HS_MO = null, hsBuocTin = {};
try { HS_MO = hsMoTuDiaChi(location.search, location.pathname); } catch (eHsMo) { HS_MO = null; }
/* v1035: tin gộp 17:00 của giám đốc mở thẳng màn Rà hồ sơ: /ho-so-thanh-toan?ra=1. THUẦN. */
function hsMoRa(tim, duong) {
  return String(duong || '').replace(/\/+$/, '') === '/ho-so-thanh-toan' && /[?&]ra=1(&|$)/.test(String(tim || ''));
}
var HS_MO_RA = false;
try { HS_MO_RA = hsMoRa(location.search, location.pathname); } catch (eHsRa) { HS_MO_RA = false; }
/* THUẦN: câu báo hồ sơ đã sang bước khác so với lúc gửi tin; '' nếu vẫn đúng bước. */
function hsDaQuaBuoc(hs, buoc) {
  if (!buoc || !hs || hs.trang_thai === buoc) return '';
  var ai = '', luc = '';
  if (hs.trang_thai === 'Cho giam doc') { ai = hs.fin_ten || hs.fin_boi; luc = hs.fin_luc; }
  else if (hs.trang_thai === 'Da duyet' || hs.trang_thai === 'Da thanh toan') { ai = hs.gd_ten || hs.gd_boi; luc = hs.gd_luc; }
  var gio = /\d{2}:\d{2}/.exec(String(luc || ''));
  return 'Hồ sơ này đã sang bước ' + (hs.nhan || hs.trang_thai) +
    (ai ? ', do ' + ai + ' xử lý' + (gio ? ' lúc ' + gio[0] : '') : '') + '. Không cần làm lại bước cũ.';
}
/* THUẦN: câu báo sau khi hệ thống thử tự ghi nhận (giám đốc duyệt, hoặc đính uỷ nhiệm chi). '' là không có gì để báo. */
function hsCauTuGhi(viec, tu, laPhieu) {
  if (!tu) return '';
  if (laPhieu) return tu.ok
    ? viec + '. Uỷ nhiệm chi và sao kê ngân hàng đã khớp nên máy đã ghi sổ phiếu.' + (tu.thu && !tu.thu.gui
      ? '\n\nThư báo nhà cung cấp chưa gửi: ' + (tu.thu.vi_sao || 'không rõ lý do') + ' Mở phiếu bấm Gửi thư báo.' : (tu.thu ? ' Thư báo nhà cung cấp đã xếp hàng gửi.' : ''))
    : (tu.vi_sao ? viec + ', phiếu chờ kế toán xác nhận đã chuyển tiền: ' + tu.vi_sao : '');
  if (tu.ok) return viec + '. Uỷ nhiệm chi và sao kê ngân hàng đã khớp nên hồ sơ đã chuyển sang Đã thanh toán' + (tu.but_toan ? ' (bút toán ' + tu.but_toan + ')' : '') + '.' +
    (tu.thu && !tu.thu.gui ? '\n\nThư báo nhà cung cấp chưa gửi: ' + (tu.thu.vi_sao || 'không rõ lý do') + ' Kế toán mở hồ sơ bấm Gửi thư báo.' : '');
  return tu.vi_sao ? viec + ', hồ sơ chờ kế toán ghi nhận thanh toán: ' + tu.vi_sao : '';
}
function hsCoChip(r, ma) {
  return (r.chip_nghiep_vu || []).indexOf(ma) >= 0;
}
function hsChipNghiepVu(r, nhan) {
  return (r.chip_nghiep_vu || []).map(function (ma) {
    var xanh = ma === 'da_chi', doCan = ma === 'kiem_lai' || ma === 'qua_han';
    var mau = xanh ? '#0f766e' : (doCan ? '#b3261e' : '#92400e');
    return '<span style="display:inline-block;margin:4px 6px 0 0;padding:3px 9px;border:1px solid currentColor;border-radius:999px;font-size:13px;color:' + mau + '">' + h(nhan[ma] || ma) + '</span>';
  }).join('');
}
var hsMau = {
  'Nhap': ['#f8fafc', '#e2e8f0', '#475569', '📝'],
  'Cho ke toan': ['#fff7ed', '#fed7aa', '#9a3412', '⏳'],
  'Cho giam doc': ['#eff6ff', '#bfdbfe', '#1e40af', '🕐'],
  'Da duyet': ['#f0fdf4', '#bbf7d0', '#166534', '✅'],
  'Da thanh toan': ['#ecfeff', '#a5f3fc', '#0e7490', '💸'],
  'Tu choi': ['#fef2f2', '#fecaca', '#991b1b', '⛔'],
  'Huy': ['#f3f4f6', '#e5e7eb', '#6b7280', '🚫']
};
function hsKhoangNgay() {
  if (hsTu && hsDen) return { tu: hsTu, den: hsDen };
  return { so_ngay: hsKhoang };
}
function hsNgayVn(s) {
  var p = String(s || '').split('-');
  return p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : String(s || '');
}

/* Dong nhac duoi o tim. Tach ra thanh ham rieng vi no duoc dap lai HAI cho:
   luc ve man, va moi lan go mot phim. Dat chu mot lan luc ve man la dong nhac
   dung yen trong khi chu trong o da doi - dung cai loi Codex neu tren #207. */
function hsVeNhacTim() {
  var o = document.getElementById('hsTimNhac');
  if (!o) return;
  var go = String(hsTimGo == null ? '' : hsTimGo).trim();
  if (go !== hsTim) {
    o.style.color = '#b45309';
    o.innerHTML = go
      ? 'Đã gõ nhưng chưa tìm. Bấm <b>Enter</b> để lọc theo "<b>' + h(go) + '</b>".'
      : 'Đang lọc theo "<b>' + h(hsTim) + '</b>". Bấm <b>Enter</b> để bỏ lọc.';
    return;
  }
  o.style.color = '#0f766e';
  o.innerHTML = hsTim
    ? 'Đang lọc theo "<b>' + h(hsTim) + '</b>". Xoá hết chữ rồi bấm Enter để bỏ lọc.'
    : '';
}

async function scrHoSoTT(cuaDoc) {
  if (typeof cuaDoc === 'string') hsCuaDoc = cuaDoc;
  if (hsCuaDoc === 'apptt' && qvChan('APPTT')) return;
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrHoSoTT);
  /* v930: mở từ tin Zalo thì vào thẳng hồ sơ, một lần; lùi về là danh sách. */
  if (HS_MO) {
    var moNgay = HS_MO; HS_MO = null;
    hsBuocTin[moNgay.mo] = moNgay.buoc;
    return go(function () { return scrHoSoTTView(moNgay.mo, hsCuaDoc); });
  }
  if (HS_MO_RA) { HS_MO_RA = false; return go(scrRaHoSo); }
  frame('Hồ sơ thanh toán', '<div class="emp"><div class="e1">⏳</div><div>Đang tải hồ sơ...</div></div>');
  var kq;
  var ts = hsKhoangNgay();
  if (hsNcc) ts.ncc = hsNcc;
  if (hsTim) ts.tu_khoa = hsTim;
  if (hsLoai) ts.loai = hsLoai;
  if (hsCpThue) ts.loai_cp_thue = hsCpThue;
  if (hsTkChi) ts.tk_chi = hsTkChi;
  try { kq = await api(hsCuaDoc === 'apptt' ? 'vagabond.ho_so_tt.danh_sach_apptt' : 'vagabond.ho_so_tt.danh_sach', ts); }
  catch (e) { if (!conMan()) return; frame('Hồ sơ thanh toán', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  return hsVeDanhSach(kq);
}

// Chỉ chip trạng thái dùng lại tập đang hiển thị. Stack vẫn giữ scrHoSoTT,
// nên quay lại sau xử lý chứng từ luôn tải mới, không giữ closure dữ liệu cũ.
function hsVeDanhSach(kq) {
  var rows = kq.rows || [], NH = kq.nhan || {}, Q = kq.quyen || {};

  var html = '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
    'Gom hoá đơn mua đến hạn của một nhà cung cấp thành một hồ sơ, kế toán duyệt rồi giám đốc duyệt, chuyển tiền xong máy dò SePay và tự xoá công nợ. Xong bấm một nút là gửi thư báo nhà cung cấp.</div>';

  if (Q.fin) html += '<button class="btn gh" id="hsCapQuy">🏦 Ghi nhận tiền mặt đã cấp quỹ</button>';
  /* v780: Lô chi MB, máy kiểm và xuất tệp chuyển tiền theo lô. */
  /* v784: Thu mua vào lô để Chia sẻ UNC cho nhà cung cấp không có email (anh Việt chọn A 11/12/2026). */
  if (Q.fin || Q.gd || Q.lap) html += '<button class="btn gh" id="hsLoChi" style="min-height:44px">🧺 Lô chi MB: kiểm, xuất tệp, gửi UNC</button>';

  var hNgay = kmHangChip(
    [[30, '30 ngày'], [90, '90 ngày'], [180, '6 tháng'], [365, '1 năm']].map(function (x) {
      return posChipNut('data-hsng="' + x[0] + '"', x[1], !hsTu && hsKhoang === x[0]);
    }).join(''));

  /* O TIM. Bam Enter moi di hoi may chu chu khong hoi theo tung phim: bo loc
     nay chay o may chu (`danh_sach` doi chieu voi ma ho so, ten nha cung cap
     va ghi chu), go moi chu mot lan goi la lam nang may vo ich. */
  /* Dong nhac duoi o tim de RONG o day, `hsVeNhacTim()` dap chu vao. Cung
     mot ham do duoc goi lai trong su kien nhap, nen go toi dau dong nhac doi
     toi do. Codex neu tren PR #207: dung chu dat san mot lan luc ve man thi
     dang loc A ma go B, dong nhac van noi dang loc A; doi chip cho hien loi
     cho B roi go tiep C thi no van ghi B. */
  html += '<div class="card" style="padding:10px 12px">' +
    '<input class="tin" id="hsTimO" data-tim-enter="1" type="search" autocomplete="off" style="margin:0" ' +
    'placeholder="🔎 Gõ mã hồ sơ, tên nhà cung cấp hoặc ghi chú rồi bấm Enter">' +
    '<div id="hsTimNhac" style="font-size:11.5px;margin-top:7px;line-height:1.5"></div>' +
    '</div>';

  /* Chip loai: hai luong khac han nhau nen phai tach nhin duoc ngay. Ho so
     NCC gom hoa don mua da co trong he; ho so hoan ung la tien anh chi ung
     ra mua le, luc lap chua co hoa don nao ca. */
  var hLoai = kmHangChip(
    /* Uyen 03/09/2026: *"cho nay khong co muc Tao phieu thanh toan truoc cho
       NCC, nen khi em tao TT thi ben app se khong hien len a, tren desktop
       thi co hien a"*. Dung: bang chon luc lap co NAM luong, ma bang chip loc
       chi co BON. Luong tra truoc lap duoc ma khong loc ra duoc, va no cung
       khong nam trong bang ho so nen "Tat ca" cung khong bay ra.
       Chip thu nam va nguon du lieu di kem nam o `tra_truoc.gom_phieu`. */
    [['', '📚 Tất cả'], ['NCC', '🏭 Công nợ NCC'], ['Tra truoc', '⏩ Trả trước NCC'], ['Hoan ung HD', '🧾 Hoàn ứng có HĐ'], ['Hoan ung', '🧮 Hoàn ứng không HĐ'], ['TK cong ty', '🏦 Chi từ TK công ty']].map(function (x) {
      return posChipNut('data-hsloai="' + x[0] + '"', x[1], hsLoai === x[0]);
    }).join(''));
    /* Loc theo loai chi phi thue: cuoi nam quyet toan TNDN chi can bam mot
       chip la ra het cac khoan khong duoc tru, khoi mo lai tung chung tu. */
    /* HE CON BAT BO LOC THI PHAI CON DUONG GO RA. Codex neu tren PR #207,
       va neu dung ca cho hang chip nay - cai da co tu truoc, khong phai cai
       dot nay them.

       `tk_chi` va `loai_cp_thue` chi duoc ghi tren ho so luong Chi tu TK cong
       ty (ho_so_tt.py dong 646-647 va 977), nen doi chip loai sang Cong no
       NCC la danh sach rong. Truoc day hang chip bi giau luon theo, tuc la
       bo loc van con bat, van duoc gui len may chu, ma khong con nut nao de
       tat. Man hinh trong tron va nguoi ta khong hieu vi sao.

       Nay: he bo loc dang bat thi hang chip LUON hien, du dang o loai nao.
       Chu dong tu xoa bo loc thi khong lam: xoa lang le mot lua chon nguoi
       ta vua bam la kieu hong nguoc lai. */
  var hCpt = ((hsLoai && locKhop(hsLoai, 'TK cong ty')) || hsCpThue ? kmHangChip(
      [['', '🧾 Mọi loại chi phí'], ['Chi phi hop le', '✅ Hợp lệ tính thuế'], ['Chi phi khong hop le', '🚫 Không hợp lệ']].map(function (x) {
        return posChipNut('data-hscpt="' + x[0] + '"', x[1], hsCpThue === x[0]);
      }).join('')) : '');
    /* Chip loc theo TAI KHOAN DA CHI. Chi bay nhung tai khoan co that trong
       ky dang xem (`tk_chi_co` do may chu dem tren bo CHUA loc), khong bay ca
       danh muc ngan hang: chip bam vao ra rong la chip lam phien.
       Cong them cai dang chon, de no luon co mat ma bam tat. */
  var nhacTk = '', hTkc = (function () {
      var tkCo = (kq.tk_chi_co || []).slice();
      locTri(hsTkChi).ds.forEach(function (t) { if (tkCo.indexOf(t) < 0) tkCo.push(t); });
      if (tkCo.length <= 1 && !hsTkChi) return '';
      var hang = kmHangChip(
        [['', '🏦 Mọi tài khoản chi']].concat(tkCo.map(function (t) {
          return [t, '💳 ' + t];
        })).map(function (x) {
          return posChipNut('data-hstkc="' + h(x[0]) + '"', x[1], hsTkChi === x[0]);
        }).join(''));
        /* Do CAI DANG CHON co con trong ky khong, chu khong do danh sach
           co rong khong. Codex neu tren PR #207: dang loc theo A ma ky moi
           chi con B thi `tk_chi_co` van khac rong, cau cu im lang trong khi
           danh sach van trong tron. */
        nhacTk = (hsTkChi && !locTri(hsTkChi).ds.some(function (t) { return (kq.tk_chi_co || []).indexOf(t) >= 0; })
          ? '<div style="font-size:11.5px;color:#b45309;margin-top:7px;line-height:1.5">Đang lọc theo tài khoản <b>' +
            h(locChu(hsTkChi, String)) + '</b> nhưng nhóm đang xem không có hồ sơ nào chi từ tài khoản đó. ' +
            'Bấm <b>Mọi tài khoản chi</b> để bỏ lọc.</div>'
          : '');
        return hang;
    })();

  /* Chip trang thai: bay dung cac trang thai CO THAT trong ky, kem so ho so
     va so tien - nhin la biet dang ket o khau nao. */
  var TT = [{ k: '', nhan: '📚 Tất cả', loc: function () { return true; } }];
  (kq.trang_thai_co || []).forEach(function (t) {
    var m = hsMau[t] || ['', '', '', '•'];
    TT.push({ k: t, nhan: m[3] + ' ' + h(NH[t] || t), loc: function (r) { return r.trang_thai === t; } });
  });
  if (!locTim(TT, hsTT) || locTim(TT, hsTT).k !== hsTT) hsTT = '';
  var f = locTim(TT, hsTT);
  var hTt = locHang(TT, hsTT, 'data-hstt', rows);

  var theoTT = rows.filter(f.loc), nhanChip = kq.nhan_chip || {};
  var viec = [{ k: '', nhan: 'Mọi tình trạng hồ sơ', loc: function () { return true; } }];
  Object.keys(nhanChip).forEach(function (ma) {
    viec.push({ k: ma, nhan: nhanChip[ma], loc: function (r) { return hsCoChip(r, ma); } });
  });
  if (!locTri(hsViec).ds.every(function (k) { return nhanChip[k]; })) hsViec = '';
  var hViec = kmHangChip(viec.map(function (x) {
    var n = theoTT.filter(x.loc).length;
    return !n && x.k && x.k !== hsViec ? '' : posChipNut('data-hsviec="' + h(x.k) + '"', h(x.nhan) + ' (' + n + ')', x.k === hsViec);
  }).join(''));
  /* Một hàng chip gọn (luật 2b.3); hai câu giải thích bộ lọc đang bật luôn hiện ngay dưới. */
  html += locGonThe([{ ten: 'Trạng thái', tap: hsTT, html: hTt }, { ten: 'Loại hồ sơ', tap: hsLoai, html: hLoai }, { ten: 'Tình trạng hồ sơ', tap: hsViec, html: hViec },
    { ten: 'Khoảng ngày', ngay: 1, chu: hsTu ? locGonKhoang(hsTu, hsDen) : '', html: hNgay },
    { ten: 'Loại chi phí', html: hCpt }, { ten: 'Tài khoản chi', tap: hsTkChi, html: hTkc }], { duoi: nhacTk +
    (hsViec && (kq.mo_ta_chip || {})[hsViec]
      ? '<div id="hsViecMoTa" style="font-size:13px;color:#92400e;background:#fffbeb;border-radius:9px;padding:8px 10px;margin-top:8px;line-height:1.55"><b>' + h(nhanChip[hsViec]) + ':</b> ' + h(kq.mo_ta_chip[hsViec]) + '</div>'
      : '') +
    '<div style="font-size:13px;color:#6b7280;margin-top:8px">Một hồ sơ có thể thuộc nhiều nhóm. Đã chi không có nghĩa là đã đủ chứng từ; nối hóa đơn bổ sung chưa xác nhận đã cấn nợ. Bấm một nhóm để xem giải thích và lọc danh sách.</div>' });
  var loc = theoTT.filter(function (r) { return locQua(hsViec, function (k) { return hsCoChip(r, k); }); });
  var tong = loc.reduce(function (a, r) { return a + Number(r.tong_tien || 0); }, 0);
  var treN = loc.filter(function (r) { return r.tre_ngay > 0; });
  html += '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
    '<div style="font-size:11.5px;color:#0f766e;font-weight:800;letter-spacing:.3px">TỔNG THEO BỘ LỌC' +
    (hsTT ? ' · ' + h(f.nhan) : '') + (hsViec ? ' · ' + h(locChu(hsViec, function (k) { return nhanChip[k]; })) : '') + '</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px">' +
    '<span style="font-size:13.5px;color:#374151">' + loc.length + ' hồ sơ</span>' +
    '<b style="font-size:20px;color:#0f766e">' + money(tong) + ' đ</b></div>' +
    (treN.length ? '<div style="display:flex;justify-content:space-between;font-size:12.5px;color:#b3261e;margin-top:3px"><span>Đã quá hạn trả ' + treN.length + ' hồ sơ</span><b style="white-space:nowrap">' + money(treN.reduce(function (a, r) { return a + Number(r.tong_tien || 0); }, 0)) + ' đ</b></div>' : '') +
    '</div>';

  /* Xuat Excel chay tren bang ho so that. Dang loc chip tra truoc thi bang
     do khong co dong nao, bam ra tep rong - bay mot nut chi de tra ve tep
     rong la mot cach noi doi nhe nhang, nen giau nut di. */
  html += '<div style="display:flex;gap:8px;margin-bottom:10px">' +
    (hsLoai === 'Tra truoc' ? '' : '<button class="btn gh" id="hsXuat" style="flex:1;margin:0">📊 Xuất Excel</button>') +
    (Q.fin ? '<button class="btn gh" id="hsSepay" style="flex:1;margin:0">🏦 Dò SePay</button>' : '') +
    '</div>';

  html += '<div class="sec">Danh sách hồ sơ · bấm để xem và duyệt</div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">📁</div><div>Chưa có hồ sơ nào trong khoảng này. Bấm dấu ➕ để lập hồ sơ đầu tiên.</div></div>';
  else if (!loc.length) html += '<div class="emp" style="padding:24px"><div class="e1">📁</div><div>Không có hồ sơ theo bộ lọc này. Bấm Mọi tình trạng hồ sơ hoặc Tất cả để xem lại.</div></div>';
  loc.forEach(function (r) {
    var m = hsMau[r.trang_thai] || ['#f3f4f6', '#e5e7eb', '#374151', '•'];
    html += '<div class="hub" data-hs="' + h(r.name) + '"' + (r.la_phieu_chi ? ' data-hspc="1"' : '') + '>' +
      '<div class="hi" style="background:' + m[0] + '">' + m[3] + '</div>' +
      '<div class="ht"><div class="h1">' + h(r.ten_ncc || r.nha_cung_cap) + '</div>' +
      '<div class="h2">' + h(r.ma) + ' · ' + hsNgayVn(r.ngay) + ' · ' + r.so_hd + (r.la_phieu_chi ? ' đơn mua' : (r.loai === 'Hoan ung' ? ' khoản' : ' hoá đơn')) + '</div>' +
      hsTienTrinh(r) +
      '<div style="margin-top:4px"><span style="display:inline-block;background:' + m[0] +
      ';border:1px solid ' + m[1] + ';color:' + m[2] + ';border-radius:999px;padding:2px 9px;font-size:11.5px;font-weight:700">' +
      h(r.nhan) + '</span>' + hsCanhBaoDoiChieu(r) + hsChipNghiepVu(r, nhanChip) +
      (r.loai === 'Hoan ung' || r.loai === 'Hoan ung HD' ? '<span style="margin-left:6px;display:inline-block;background:#fffbeb;border:1px solid #fde68a;color:#92400e;border-radius:999px;padding:2px 9px;font-size:11.5px;font-weight:700">' + (r.loai === 'Hoan ung HD' ? '🧾 hoàn ứng có HĐ' : '🧮 hoàn ứng không HĐ') + '</span>' : '') +
      (r.la_phieu_chi ? '<span style="margin-left:6px;display:inline-block;background:#eff6ff;border:1px solid #bfdbfe;color:#1e40af;border-radius:999px;padding:2px 9px;font-size:11.5px;font-weight:700">⏩ trả trước</span>' : '') +
      /* Phieu tra truoc khong co han tra - no la tien di TRUOC - nen cai
         dang lo la no nam cho bao lau chu khong phai tre han bao nhieu. */
      (r.cho_ngay > 7 ? '<span style="margin-left:7px;font-size:11.5px;color:#b3261e;font-weight:700">nằm chờ ' + r.cho_ngay + ' ngày</span>' : '') +
      (r.tre_ngay > 0 ? '<span style="margin-left:7px;font-size:11.5px;color:#b3261e;font-weight:700">quá hạn ' + r.tre_ngay + ' ngày</span>' : '') +
      /* NGAY DA CHI. Day la nua sau cau cua chi Dung: loc ra roi con phai
         nhin thay ngay tra ngay tren danh sach, khong phai mo tung ho so.
         Chi hien khi that su co ngay, dung suy tu trang thai: ho so cu ghi
         nhan truoc khi co o nay van o trang thai Da thanh toan ma o ngay
         trong. */
      (r.ngay_thanh_toan
        ? '<span style="margin-left:6px;display:inline-block;background:#ecfeff;border:1px solid #a5f3fc;color:#0e7490;border-radius:999px;padding:2px 9px;font-size:11.5px;font-weight:700">💸 trả ' + hsNgayVn(r.ngay_thanh_toan) + '</span>'
        : '') +
      (r.tk_chi ? '<span style="margin-left:6px;font-size:11.5px;color:#6b7280">từ ' + h(r.tk_chi) + '</span>' : '') +
      (r.email_da_gui ? '<span style="margin-left:7px;font-size:11.5px;color:#0e7490">✉️ đã báo NCC</span>' : '') +
      /* Ho so da duyet ma chua co uy nhiem chi thi khong ghi nhan thanh toan
         duoc. Bay ngay tren danh sach de chi Dung tai UNC ve mot lot, khoi
         mo tung to ra moi biet to nao con thieu. */
      '</div></div>' +
      '<b style="white-space:nowrap">' + money(r.tong_tien) + ' đ</b></div>';
  });
  html += '</div>';

  var b = frame('Hồ sơ thanh toán', html, Q.lap ? { action: '➕', onAction: hsChonLoaiMoi } : {});
  Array.prototype.forEach.call(document.querySelectorAll('[data-hsng]'), function (el) {
    el.onclick = function () { hsKhoang = +el.getAttribute('data-hsng'); hsTu = null; hsDen = null; go(scrHoSoTT, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-hstt]'), function (el) {
    el.onclick = function () { hsTT = el.getAttribute('data-hstt'); hsVeDanhSach(kq); };
  });
  var capQuy = document.getElementById('hsCapQuy');
  if (capQuy) capQuy.onclick = hsCapQuyTienMat;
  var loChi = document.getElementById('hsLoChi');
  if (loChi) loChi.onclick = function () { go(scrLoChi); };
  Array.prototype.forEach.call(document.querySelectorAll('[data-hsviec]'), function (el) {
    el.onclick = function () { hsViec = el.getAttribute('data-hsviec'); go(scrHoSoTT, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-hsloai]'), function (el) {
    el.onclick = function () { hsLoai = el.getAttribute('data-hsloai'); go(scrHoSoTT, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-hscpt]'), function (el) {
    el.onclick = function () { hsCpThue = el.getAttribute('data-hscpt'); go(scrHoSoTT, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-hstkc]'), function (el) {
    el.onclick = function () { hsTkChi = el.getAttribute('data-hstkc'); go(scrHoSoTT, true); };
  });
  /* Tra chu ve o TRUOC khi noi phim: man nay ve lai sau moi lan bam chip, gan
     sau thi nguoi ta go xong bam mot chip la mat chu vua go. Cung mot cai bay
     da vap o o tim hoa don ky truoc. */
  var oTim = document.getElementById('hsTimO');
  if (oTim) {
    oTim.value = hsTimGo;
    hsVeNhacTim();
    /* Go toi dau ghi lai toi do, de bam chip giua chung khong lam mat chu.
       Dap lai dong nhac ngay tai day: KHONG goi may chu, KHONG ve lai ca man
       (ve lai la mat con tro dang go). */
    oTim.addEventListener('input', function () { hsTimGo = oTim.value; hsVeNhacTim(); });
    oTim.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter') return;
      e.preventDefault(); e.stopPropagation();
      hsTimGo = String(oTim.value || '').trim();
      if (hsTimGo === hsTim) return;
      hsTim = hsTimGo;
      go(scrHoSoTT, true);
    }, true);
  }
  b.addEventListener('click', function (e) {
    var r = e.target.closest('[data-hs]'); if (!r) return;
    var nm = r.getAttribute('data-hs');
    /* Dong tra truoc la mot phieu chi, khong phai mot ho so. Man chi tiet
       ho so doc bang khac nen mo ra se bao khong tim thay. Duong duyet cua
       no van la man Duyet phieu chi nhu cu - day chi la cua so nhin. */
    if (r.getAttribute('data-hspc') === '1') return go(function () { return scrPayView(nm, hsCuaDoc); });
    go(function () { return scrHoSoTTView(nm, hsCuaDoc); });
  });
  var bx = document.getElementById('hsXuat');
  if (bx) bx.onclick = async function () {
    busy(true);
    try {
      /* Gui DU moi o loc dang bay tren man. Truoc day thieu `tu_khoa`,
         `loai_cp_thue` va `tk_chi`, nen tep tai ve rong hon cai dang nhin ma
         khong bao gi - dua nham so lieu mot cach lang le. */
      var t2 = hsKhoangNgay();
      if (hsTT) t2.trang_thai = hsTT;
      if (hsNcc) t2.ncc = hsNcc;
      if (hsLoai) t2.loai = hsLoai;
      if (hsTim) t2.tu_khoa = hsTim;
      if (hsCpThue) t2.loai_cp_thue = hsCpThue;
      if (hsTkChi) t2.tk_chi = hsTkChi;
      if (hsViec) t2.chip = hsViec;
      var fl = await api(hsCuaDoc === 'apptt' ? 'vagabond.ho_so_tt.xuat_excel_apptt' : 'vagabond.ho_so_tt.xuat_excel', t2);
      busy(false); bcTaiVe(fl.ten_file, fl.b64); toast('Đã tải ' + fl.ten_file);
    } catch (er) { busy(false); baoTin((er && er.message) || 'Xuất Excel lỗi'); }
  };
  var bs = document.getElementById('hsSepay');
  if (bs) bs.onclick = async function () {
    busy(true);
    var kq2;
    try { kq2 = await api('vagabond.ho_so_tt.kiem_sepay', {}); } catch (er) { busy(false); return baoTin((er && er.message) || 'Dò lỗi'); }
    busy(false);
    if (!(kq2.rows || []).length) return toast('Không có hồ sơ nào đang chờ chuyển tiền.');
    var mo = kq2.rows.map(function (x) {
      return (x.du ? '✅ ' : '⏳ ') + x.ma + ': ngân hàng đã chi ' + money(x.da_chi) + ' / ' + money(x.tong_tien) + ' đ';
    }).join('\n');
    baoTin('Dò SePay ' + kq2.rows.length + ' hồ sơ, ' + kq2.so_du + ' hồ sơ đã đủ tiền:\n\n' + mo +
      '\n\nMở từng hồ sơ đủ tiền rồi bấm Ghi nhận đã thanh toán để xoá công nợ.');
  };
}

/* ---------- Lap ho so: chon nha cung cap roi tick hoa don ---------- */
var hsTaoNcc = '', hsTaoChon = {}, hsTaoGhiChu = '', hsTaoLoai = 'NCC';
/* Tu khoa dang go o o tim hoa don. PHAI giu ngoai DOM: moi lan tick mot to
   la `go(scrHoSoTTTao, true)` dung lai ca man, o tim ve rong va bang hoa don
   bay lai day du. Codex neu tren PR #198: luc do nut "Chon het dang hien"
   khong con hien cai gi ca ma vo tron danh sach - dung nguoc voi cai ten no
   mang. */
var hsHdTu = '';
/* Nguoi da ung tien mua ho, tuc nguoi NHAN lai tien. Chi dung cho luong
   hoan ung co hoa don. */
/* `hsUngTim` da bo o v333: o go tim khong con giu tu khoa trong bien va
   khong con lam ve lai man, no loc thang tren DOM. */
var hsTaoNguoiUng = '', hsTaoDsUng = null;
var hsUngLoi = '';   /* câu báo khi mã người được hoàn ứng không tra ra ai; có câu là chặn gửi */
/* Tai khoan nhan tien cua man hoan ung CO hoa don. Anh Viet 28/08/2026:
   man nay truoc khong co o chon nen may lay dai tai khoan mac dinh cua
   nguoi ung; anh Viet co ca ACB lan OCB nen doan sai la chuyen nham
   ngan hang. `hsTkDs` cache theo tung nguoi, doi nguoi thi nap lai. */
var hsTkHoan = '', hsTkDs = null, hsTkCua = '';

/* Danh so cac khoi tren form nhap lieu.

   Anh Viet 21/08/2026: "UX cac form nhap lieu hien tai con hoi can". Form
   da chia khoi bang the .sec va .card bo goc tu truoc, nhung khong danh so
   nen nhin vao khong biet con may buoc nua moi xong.

   Dem TANG DAN theo thu tu khoi thuc su duoc dung, chu khong danh so cung.
   Man Chi tu TK cong ty co khoi an hien theo loai chi phi thue; danh so
   cung thi co hom ra "1, 2, 3, 5" va nguoi dung tuong minh bo sot mot buoc.
*/
var hsoBuoc = 0;

function hsoKhoi(ten) {
  hsoBuoc += 1;
  return '<div class="sec">' + hsoBuoc + ' · ' + ten + '</div>';
}

/* ---------- Nối phiếu thanh toán nội bộ vào một dòng hoá đơn ----------

   Anh Việt chốt 04/09/2026: ở màn hoàn ứng CÓ hoá đơn, phiếu nội bộ chỉ
   đóng vai CHỨNG TỪ, không đụng tới số tiền. Số tiền luôn lấy theo hoá đơn.
   Máy kéo ảnh chứng từ của phiếu sang dòng và khoá phiếu lại, để không ai
   nối nó lần nữa bên màn hoàn ứng không hoá đơn rồi đề nghị hoàn tiếp. */
var hsPhieuCua = {}; hsGdCua = {};

function hsODongPhieu(maHd) {
  var co = (hsPhieuCua[maHd] || '').trim();
  /* Codex PR #545 vòng 8 (AGENTS.md 2b.13): nút trên dòng cao 44, chữ 13. */
  return '<div data-hsphieu="' + h(maHd) + '" style="cursor:pointer;margin-top:6px;' +
    'display:inline-flex;align-items:center;min-height:44px;max-width:100%;vertical-align:top;border:1.5px solid ' + (co ? '#c7d2fe' : '#e5e7eb') +
    ';background:' + (co ? '#eef2ff' : '#fff') + ';border-radius:10px;padding:0 12px;' +
    'font-size:13px;font-weight:' + (co ? '700' : '500') + ';color:' +
    (co ? '#4338ca' : '#6b7280') + '">' +
    (co ? '🔗 ' + h(co) : '🔗 Nối phiếu nội bộ') + '</div>';
}

async function hsNoiPhieuVaoHd(maHd) {
  busy(true);
  var kq;
  try { kq = await api('vagabond.ho_so_tt.ds_phieu_noi_bo', { so_tien: (hsTaoChon[maHd] || {}).so_tien || 0 }); }
  catch (e) { busy(false); return baoTin(errMsg(e) || 'Chưa đọc được danh sách phiếu.', 'Lỗi'); }
  busy(false);
  if (kq && kq.loi) {
    return baoTin(kq.loi + '\n\nĐây là lỗi đọc dữ liệu, KHÔNG phải là không có phiếu.',
      'Chưa đọc được danh sách');
  }
  var ds = (kq && kq.ds) || [];
  if (!ds.length) {
    return baoTin('Không có phiếu thanh toán nội bộ nào đã duyệt mà chưa nối hồ sơ.',
      'Chưa có phiếu nào');
  }
  var daDung = {};
  Object.keys(hsPhieuCua).forEach(function (k) {
    var m = (hsPhieuCua[k] || '').trim();
    if (m && k !== maHd) daDung[m] = k;
  });
  var muc = ds.map(function (r) {
    var oHd = daDung[r.ma];
    return {
      value: r.ma,
      label: (oHd ? '⚠️ ' : '') + r.ten + ' · ' + money(r.so_tien) + ' đ',
      phu: (r.goi_y ? r.goi_y + ' · ' : '') + (oHd ? 'ĐÃ NỐI Ở HOÁ ĐƠN ' + oHd + ' · ' : '') +
           r.ma + ' · ' + (r.nguoi_ten || r.nguoi_tao) + ' · ' + hsNgayVn(r.ngay) +
           ' · ' + r.trang_thai + (r.so_tep ? ' · ' + r.so_tep + ' tệp' : ' · chưa có tệp'),
      tim: r.ma + ' ' + r.ten + ' ' + (r.nguoi_ten || '') + ' ' + (r.dien_giai || '')
    };
  });
  muc.unshift({ value: '', label: '✖ Bỏ nối phiếu khỏi hoá đơn này', phu: 'Gỡ liên kết, không xoá phiếu', tim: 'bo go' });
  sheet('Chứng từ cho hoá đơn ' + maHd, muc, hsPhieuCua[maHd] || '', function (it) {
    var m = (it.value || '').trim();
    if (m && daDung[m]) {
      return baoTin('Phiếu ' + m + ' đã nối vào hoá đơn ' + daDung[m] + ' trong hồ sơ này rồi.\n\n' +
        'Mỗi phiếu chỉ nối được một lần.', 'Phiếu đã dùng rồi');
    }
    if (m) hsPhieuCua[maHd] = m; else delete hsPhieuCua[maHd];
    go(scrHoSoTTTao, true);
  }, true);
}

/* ---------- Nối giao dịch sao kê vào một dòng hoá đơn hoàn ứng ----------

   v642, chị Dung 06/11/2026: "Hoàn ứng có hóa đơn cũng có thêm nút kết nối
   với sao kê MB NHV giống hoàn ứng không hóa đơn thì rõ ràng hơn". Như phiếu
   nội bộ ở trên, giao dịch chỉ là CHỨNG TỪ tiền đã chi ra từ tài khoản của
   người ứng; số tiền vẫn theo hoá đơn. Một giao dịch chỉ nối một hoá đơn
   (cửa lưu hồ sơ chặn trùng như màn không hoá đơn). */
var hsGdCua = {};

function hsODongGd(maHd) {
  var g = hsGdCua[maHd];
  return '<div data-hsgd="' + h(maHd) + '" style="cursor:pointer;margin-top:6px;margin-left:6px;' +
    'display:inline-flex;align-items:center;min-height:44px;max-width:100%;vertical-align:top;border:1.5px solid ' + (g ? '#99f6e4' : '#e5e7eb') +
    ';background:' + (g ? '#f0fdfa' : '#fff') + ';border-radius:10px;padding:0 12px;' +
    'font-size:13px;font-weight:' + (g ? '700' : '500') + ';color:' +
    (g ? '#0f766e' : '#6b7280') + '">' +
    (g ? '🏦 ' + h(hsNgayVn(g.ngay)) + ' · ' + money(g.so_tien) + ' đ' + (g.ngan_hang ? ' · ' + h(g.ngan_hang) : '')
       : '🏦 Nối sao kê') + '</div>';
}

/* Gợi ý giao dịch cho một hoá đơn: đúng số tiền lên đầu, rồi mới nhất. THUẦN. */
function hsXepGd(rows, soTien) {
  var t = Number(soTien) || 0;
  return rows.slice().sort(function (a, b) {
    var da = Math.abs(Number(a.so_tien) - t) <= 1 ? 0 : 1, db = Math.abs(Number(b.so_tien) - t) <= 1 ? 0 : 1;
    if (da !== db) return da - db;
    return String(b.ngay || '').localeCompare(String(a.ngay || ''));
  });
}

async function hsNoiGdVaoHd(maHd) {
  if (!hsTaoNguoiUng) return baoTin('Chọn người được hoàn ứng trước, máy mới biết đọc sao kê tài khoản nào.', 'Nối sao kê');
  /* Codex #545 vòng 1: danh sách tài khoản ĐOÁN (người này chưa gắn tài khoản
     vào quỹ tạm ứng) là tài khoản của người khác, không làm chứng từ được. */
  if (hsTkDs && hsTkDs.doan) {
    return baoTin('Người này chưa gắn tài khoản ngân hàng nào vào quỹ tạm ứng nên chưa nối được sao kê. ' +
      'Nhờ Kế toán gắn tài khoản của người này vào 1411 trên Desk rồi quay lại.', 'Nối sao kê');
  }
  var dsTk = ((hsTkDs && hsTkDs.tk) || []).filter(function (x) { return !x.nguoi || x.nguoi === hsTaoNguoiUng; });
  if (!dsTk.length) return baoTin('Người này chưa khai tài khoản ngân hàng nào. Nhờ Kế toán tạo tài khoản ngân hàng cho họ trên Desk.', 'Nối sao kê');
  busy(true);
  var rows = [], loi = [];
  for (var i = 0; i < dsTk.length; i++) {
    try {
      var kq = await api('vagabond.ho_so_tt.sepay_ocb', { so_ngay: 90, tai_khoan: dsTk[i].ma });
      if (kq && kq.loi) loi.push(kq.loi);
      ((kq && kq.rows) || []).forEach(function (r) { rows.push(Object.assign({ ngan_hang: kq.ngan_hang || dsTk[i].ngan_hang || '' }, r)); });
    } catch (e) { loi.push(errMsg(e) || 'Chưa đọc được sao kê ' + (dsTk[i].nhan || dsTk[i].ma)); }
  }
  busy(false);
  if (!rows.length) {
    return baoTin(loi.length ? loi.join('\n') + '\n\nĐây là lỗi đọc dữ liệu, KHÔNG phải là không có giao dịch.'
      : 'Không còn giao dịch chi nào trong 90 ngày từ tài khoản của người này mà chưa nằm trong hồ sơ nào.', 'Sao kê ngân hàng');
  }
  var daDung = {};
  Object.keys(hsGdCua).forEach(function (k) { if (k !== maHd && hsGdCua[k]) daDung[hsGdCua[k].ma_giao_dich] = k; });
  var soTien = (hsTaoChon[maHd] || {}).so_tien || 0;
  var muc = hsXepGd(rows, soTien).map(function (r) {
    var oHd = daDung[r.ma_giao_dich];
    var dung = Math.abs(Number(r.so_tien) - Number(soTien)) <= 1;
    return {
      value: r.ma_giao_dich,
      label: (oHd ? '⚠️ ' : '') + money(r.so_tien) + ' đ · ' + hsNgayVn(r.ngay) + (r.ngan_hang ? ' · ' + r.ngan_hang : ''),
      phu: (dung ? 'Đúng số tiền · ' : '') + (oHd ? 'ĐÃ NỐI Ở HOÁ ĐƠN ' + oHd + ' · ' : '') + (r.noi_dung || '(không có nội dung)') + ' · ' + r.ma_giao_dich,
      tim: r.ma_giao_dich + ' ' + (r.noi_dung || '') + ' ' + r.so_tien,
      _r: r
    };
  });
  muc.unshift({ value: '', label: '✖ Bỏ nối giao dịch khỏi hoá đơn này', phu: 'Gỡ liên kết, không đụng tới sao kê', tim: 'bo go' });
  sheet('Giao dịch đã chi cho hoá đơn ' + maHd, muc, (hsGdCua[maHd] || {}).ma_giao_dich || '', function (it) {
    var m = (it.value || '').trim();
    if (m && daDung[m]) {
      return baoTin('Giao dịch ' + m + ' đã nối vào hoá đơn ' + daDung[m] + ' trong hồ sơ này rồi.\n\n' +
        'Mỗi giao dịch chỉ nối được một hoá đơn.', 'Giao dịch đã dùng rồi');
    }
    if (m) {
      var r = (muc.filter(function (x) { return x.value === m; })[0] || {})._r || {};
      hsGdCua[maHd] = { ma_giao_dich: m, ngay: r.ngay, so_tien: r.so_tien, ngan_hang: r.ngan_hang || '' };
    } else delete hsGdCua[maHd];
    go(scrHoSoTTTao, true);
  }, true);
}

/* ==================== Ô CHỌN NHÀ CUNG CẤP (Issue #196) ====================

Anh Việt 05/09/2026: *"danh sách NCC về mặt hiển thị đang hiển thị hết ra nên
rất dài, em gom lại thành dropdown dùm anh, có ô tìm kiếm, kế bên các NCC khi
tìm ra thì có thêm các chip nợ bao nhiêu, còn bao nhiêu hoá đơn chưa ghi sổ"*.

Chữ "dropdown" ở đây KHÔNG được làm bằng thẻ <select>: AGENTS.md mục 2b cấm
thẻ đó trên các màn này. Dùng `sheet()` của 00-nen.js, vốn đã có sẵn ô tìm và
đã chạy ổn ở nhiều màn khác.

Chữ nghĩa của chip nằm ở đây, còn QUYẾT ĐỊNH chip nào hiện và mang con số nào
thì nằm ở phép thuần `vagabond/chon_ncc.py`, để kiểm thử được mà không cần
site. */

var HS_CHIP_NCC = {
  lap_duoc: function (c) { return c.so + ' hoá đơn lập được · ' + money(c.tien) + ' đ'; },
  qua_han: function (c) { return '⚠️ quá hạn ' + money(c.tien) + ' đ'; },
  khong_lap_duoc: function (c) { return money(c.tien) + ' đ không lập được ở đây'; },
  nhap: function (c) { return c.so + ' hoá đơn còn nháp'; }
};

function hsChipNcc(o) {
  var ds = (o && o.chip) || [];
  if (!ds.length) return 'Không còn nợ, không có hoá đơn nháp';
  return ds.map(function (c) {
    var f = HS_CHIP_NCC[c.ma];
    return h(f ? f(c) : c.ma);
  }).join(' · ');
}

/* ==================== MỘT CỬA CHỌN BÊN NHẬN TIỀN ====================

Anh Việt mở #196: *"danh sách NCC về mặt hiển thị đang hiển thị hết ra nên
rất dài, em gom lại thành dropdown dùm anh, có ô tìm kiếm"*. Vòng #198 đã
làm cho luồng công nợ nhà cung cấp, nhưng BA chỗ khác vẫn bày nguyên bảng
chip ngay trên form: hai nhánh thuế của màn Chi từ TK công ty, và ô Người
được hoàn ứng của màn hoàn ứng có hoá đơn. Ảnh anh Việt gửi 06/09/2026 chụp
đúng một trong ba chỗ đó.

Lần này KHÔNG đi vá từng màn nữa. Mọi chỗ chọn bên nhận tiền đều đi qua
`hsMoChonBenNhan`, mọi chỗ hiện bên đã chọn đều đi qua `hsTheBenNhan`. Thêm
màn mới mà quên gọi thì thấy ngay vì không có đường nào khác để bày danh
sách, chứ không lặng lẽ mọc lại bảng chip như lần này. AGENTS.md điều 18.

VÌ SAO KHÔNG DÙNG `sheet()` CỦA 00-nen.js Ở ĐÂY. Hàm đó lọc tại chỗ trên
danh sách đã tải, không có đường hỏi máy chủ, không có trạng thái đang tải
hay lỗi, và không nhét được nút "tạo nhà cung cấp mới": nhét vào danh sách
thì chính ô tìm lọc mất nó, mà nút đó cần nhất đúng lúc gõ mãi không ra.
Màn tìm khách của quầy (`sheetTimKhach`, `posSheetKhachNo` trong
09-tinh-tien-quay.js) đã tự dựng tấm trượt vì y hệt lý do, nên đây là đi
theo lối sẵn có của repo chứ không đẻ ra lối mới. AGENTS.md mục 2b cấm thẻ
<select> nên dropdown của trình duyệt không phải là lựa chọn.

HAI TẦNG TÌM, giống mọi ô tìm khác của app: gõ là lọc ngay trên danh sách
đang có nên tay không phải chờ; bấm Enter là hỏi máy chủ để với tới phần
nằm ngoài danh sách đã tải về. Bỏ dấu cả hai phía bằng `mvKhongDau`, vì gõ
"dien luc" phải ra "ĐIỆN LỰC".

DÙNG ĐÚNG TÊN LỚP CSS. Thẻ thu gọn ở đây dùng `hi/ht/h1/h2` - đó mới là các
lớp có thật trong 00-nen.js. Nhiều màn cũ viết `hub-i/hub-t/t1/t2`, không
lớp nào trong số đó có CSS, nên dòng phụ mất màu xám và cỡ chữ. Chỉ sửa cho
các thẻ đụng tới trong lần này, không đi sửa hết các màn khác để giữ phạm
vi đúng bằng yêu cầu. */

var HS_BN_MO = 0;   /* 1 khi tấm trượt đang mở, để ca kiểm đọc được trạng thái */

function hsTheBenNhan(id, icon, ten, phu, daChon) {
  /* v693 (test live #614 UI102, cùng loại): thẻ chọn bên nhận vào được bằng Tab, Enter, Space. */
  return '<div class="card"><div class="hub" id="' + h(id) + '" data-hsbn-mo="' + h(id) + '" role="button" tabindex="0" data-phim="1" aria-haspopup="dialog" aria-label="' +
    h((daChon ? 'Đổi: ' : 'Chọn: ') + ten) + '">' +
    '<div class="hi">' + icon + '</div>' +
    '<div class="ht"><div class="h1">' + h(ten) + '</div>' +
    '<div class="h2">' + h(phu || '') + '</div></div>' +
    '<b style="color:#2563eb;white-space:nowrap">' + (daChon ? 'Đổi' : 'Chọn') + '</b></div></div>';
}

/* Dòng phụ của một bên nhận tiền: MÃ đứng trước, rồi tới phần mô tả. Hai
   người trùng tên (hai "NGUYỄN VĂN A" ở hai quận) trước đây nhìn y hệt nhau
   trong tấm trượt lẫn trên thẻ đã chọn, chỉ khác ở data-hsbn mà mắt không
   thấy; bấm nhầm người là tiền đi nhầm tài khoản. Codex P2 trên #221 vòng 3.
   Mã là thứ ổn định duy nhất, nên mọi chỗ bày bên nhận đều đi qua hàm này:
   dòng trong tấm trượt (`hsBenNhanDong`) và ba thẻ đã chọn của Chi từ TK
   công ty, Hoàn ứng, Nhà cung cấp. Tên trùng mã (danh mục đặt tên theo tên)
   thì không lặp lại mã cho khỏi rác. Trả về chữ THƯỜNG, nơi bày tự thoát. */
function hsPhuMa(ma, ten, phu) {
  var dm = ma && ma !== ten ? String(ma) : '';
  var dp = phu || '';
  return dm && dp ? dm + ' · ' + dp : (dm || dp);
}

function hsBenNhanDong(x, dangChon) {
  var ten = x.ten || x.ncc;
  var la = x.ncc === dangChon;
  var phu = hsPhuMa(x.ncc, ten, x.phu);
  return '<div class="shi' + (la ? ' on' : '') + '" data-hsbn="' + h(x.ncc) + '">' +
    '<span>' + (x.hay_dung ? '⭐' : '🏭') + '</span>' +
    '<span style="flex:1;min-width:0">' + h(ten) +
    (phu ? '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(phu) + '</div>' : '') +
    '</span>' + (la ? '<span>&#10003;</span>' : '') + '</div>';
}

function hsMoChonBenNhan(o) {
  o = o || {};
  /* HAI danh sách, không gộp làm một (Codex P2 trên #221, 06/09/2026):
     `dsGoc` là gợi ý tải sẵn lúc mở tấm, `dsMay` là kết quả máy chủ của
     đúng từ khoá `qMay`. Bản trước ghi đè thẳng kết quả máy chủ lên danh
     sách duy nhất, nên xoá từ khoá xong tấm chỉ còn vài dòng vừa tìm, hay
     trống trơn sau một lần tìm không ra, phải đóng mở lại mới thấy gợi ý.
     Kết quả máy chủ chỉ dùng khi từ khoá đang gõ vẫn NỐI TIẾP từ khoá đã
     hỏi; gõ khác đi hay xoá trắng là về lại gợi ý ban đầu. */
  var dsGoc = (o.ds || []).slice();
  var dsMay = null, qMay = '';
  var q = '';
  var trangThai = '';        /* '' bày danh sách, 'tai' đang hỏi, 'loi' hỏng */
  var loi = '';

  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML =
    '<div class="shh"><b>' + h(o.tieu_de || 'Chọn bên nhận tiền') + '</b>' +
    '<div class="x" data-hsbn-dong="1">&times;</div></div>' +
    '<div style="flex:0 0 auto;padding:10px 14px 4px">' +
    '<input class="nt" id="hsbnTim" data-tim-enter="1" type="search" autocomplete="off" placeholder="' +
    h(o.goi_y || '🔎 Gõ tên để tìm') + '" style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div>' +
    '<div class="shl" id="hsbnDs"></div>' +
    (o.tao_moi
      ? '<div style="flex:0 0 auto;padding:11px 14px;border-top:1px solid #eef2f5">' +
        '<button class="btn gh" id="hsbnTao" style="margin:0;min-height:46px">➕ Không thấy tên? Tạo nhà cung cấp mới</button>' +
        '<div style="font-size:11.5px;color:#98a2b3;margin-top:6px;line-height:1.5">' +
        h(o.mo_ta_tao || '') + (o.mo_ta_tao ? ' ' : '') +
        'Máy điền sẵn cái tên đang gõ trong ô tìm sang màn tạo.</div></div>'
      : '');
  var lst = box.querySelector('#hsbnDs');

  /* Nguồn đang bày: kết quả máy chủ khi từ khoá còn nối tiếp từ khoá đã
     hỏi, còn lại là gợi ý ban đầu. Một hàm cho cả vẽ lẫn chọn, để dòng
     người bấm và hồ sơ trả về luôn là cùng một nguồn. */
  function nguon() {
    if (dsMay && qMay && mvKhongDau(q).trim().indexOf(mvKhongDau(qMay).trim()) === 0) return dsMay;
    return dsGoc;
  }

  function loc() {
    var k = mvKhongDau(q).trim();
    var ds = nguon();
    if (!k) return ds;
    return ds.filter(function (x) {
      return vgbKhop([x.ten, x.ncc], k); /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
    });
  }

  function ve() {
    if (trangThai === 'tai') {
      lst.innerHTML = '<div class="emp"><div class="e1">⏳</div><div>Đang hỏi máy chủ...</div></div>';
      return;
    }
    if (trangThai === 'loi') {
      lst.innerHTML = '<div class="emp"><div class="e1">⚠️</div><div>' + h(loi) + '</div></div>';
      return;
    }
    /* Luồng hoàn ứng gom được nhiều nhà một lúc nên phải có đường quay về
       "tất cả". Luồng công nợ NCC thì một hồ sơ chỉ mang một nhà. */
    var dau = o.tat_ca
      ? '<div class="shi' + (o.dang_chon ? '' : ' on') + '" data-hsbn="">' +
        '<span>📚</span><span style="flex:1;min-width:0">' + h(o.tat_ca) +
        (o.tat_ca_phu ? '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(o.tat_ca_phu) + '</div>' : '') +
        '</span>' + (o.dang_chon ? '' : '<span>&#10003;</span>') + '</div>'
      : '';
    var f = loc();
    lst.innerHTML = dau + (f.length
      ? f.map(function (x) { return hsBenNhanDong(x, o.dang_chon); }).join('')
      : '<div class="emp"><div class="e2">' +
        h(q ? ('Không có tên nào khớp "' + q + '" trong danh sách đang bày.' +
               (o.tim ? ' Bấm Enter để hỏi cả danh mục.' : ''))
            : (o.trong || 'Danh mục đang trống.')) + '</div></div>');
  }

  ov.appendChild(box);
  document.body.appendChild(ov);

  /* Lượt hỏi máy chủ của tấm này, xem `vgbLuot`. Không cần số phiên tấm:
     mỗi lần mở là một bao đóng riêng với `ds`, `lst` riêng, nên phản hồi
     của tấm cũ về muộn chỉ vẽ vào phần tử đã bị gỡ khỏi trang. Ca E14 giữ
     điều đó; đột biến ngày 06/09 cho thấy thêm một chốt phiên ở đây là lớp
     dư, không ca nào phân biệt được (điều 17c), nên không giữ. */
  var luot = vgbLuot();

  function dong() { HS_BN_MO = 0; ov.remove(); }
  /* Bấm ra ngoài hoặc bấm dấu nhân là THÔI: đóng và không đụng gì tới bên
     đang chọn, khoản chi, số tiền hay hoá đơn đang tick. */
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  var nutX = box.querySelector('[data-hsbn-dong]');
  if (nutX) nutX.onclick = dong;

  var inp = box.querySelector('#hsbnTim');
  inp.addEventListener('input', function () { q = inp.value; trangThai = ''; ve(); });
  inp.addEventListener('keydown', async function (e) {
    if (e.key !== 'Enter') return;
    e.preventDefault(); e.stopPropagation();
    q = inp.value;
    if (!o.tim) { ve(); return; }
    var l = luot.bat();
    var q0 = q;
    trangThai = 'tai'; ve();
    var moi = null, er = null;
    try { moi = (await o.tim(q0)) || []; }
    catch (e2) { er = e2; }
    /* Hai cửa, thiếu một là phản hồi này không được đụng vào màn:
       - vẫn là lượt mới nhất (hai lần Enter về ngược thứ tự),
       - từ khoá trong ô vẫn là từ khoá đã hỏi (gõ tiếp trong lúc chờ). */
    if (!luot.con(l) || inp.value !== q0) return;
    if (er) {
      loi = ((er && er.message) || 'Không hỏi được máy chủ') +
        '. Kiểm tra mạng rồi bấm Enter tìm lại.';
      trangThai = 'loi';
    } else if (!mvKhongDau(q0).trim()) {
      /* Enter với ô trống là hỏi CẢ danh mục: kết quả đó chính là gợi ý
         ban đầu bản đầy đủ, nên thay cho gợi ý cũ chứ không treo theo một
         từ khoá rỗng. */
      dsGoc = moi; dsMay = null; qMay = ''; trangThai = '';
    } else {
      dsMay = moi; qMay = q0; trangThai = '';
    }
    ve();
  });

  lst.onclick = function (e) {
    var r = e.target.closest('[data-hsbn]');
    if (!r) return;
    var ma = r.getAttribute('data-hsbn');
    /* Trả về CẢ hồ sơ đã chọn, không chỉ mã: màn hình vẽ lại phải hiện
       đúng tên người vừa chọn dù người đó nằm ngoài danh sách gợi ý đầu.
       Xem `vgbGiuChon` ở 07-hop-thoai.js. */
    var hoSo = null;
    var ds = nguon();
    for (var i = 0; i < ds.length; i++) if (ds[i].ncc === ma) hoSo = ds[i];
    dong();
    o.chon(ma, hoSo);
  };

  var nutTao = box.querySelector('#hsbnTao');
  if (nutTao) nutTao.onclick = function () {
    /* Lấy cái ĐANG gõ trong ô chứ không lấy biến đã lưu: người ta gõ xong
       bấm thẳng nút Tạo mới, chưa hề rời ô nên biến vẫn còn rỗng. */
    var t = inp.value.trim();
    dong();
    nccTaoNhanh(t, o.tao_xong || o.chon);
  };

  HS_BN_MO = 1;
  ve();
  setTimeout(function () { try { inp.focus(); } catch (e2) { } }, 120);
  return dong;
}

/* Bên nhận là NHÀ CUNG CẤP TRÊN HOÁ ĐƠN. */
function hsMoChonNcc(ncc, laHU, chon) {
  return hsMoChonBenNhan({
    tieu_de: 'Chọn nhà cung cấp',
    goi_y: '🔎 Gõ tên nhà cung cấp',
    dang_chon: hsTaoNcc,
    ds: (ncc || []).map(function (x) {
      return { ncc: x.ncc, ten: x.ten, hay_dung: 0, phu: hsChipNcc(x) };
    }),
    tat_ca: laHU ? 'Tất cả nhà cung cấp' : '',
    tat_ca_phu: 'Gộp hoá đơn của mọi nhà vào một hồ sơ',
    tao_moi: coQuyenMua(),
    mo_ta_tao: 'Bảo hiểm xã hội, điện, nước, bên cho thuê nhà đều phải có hồ sơ nhà cung cấp mới lập được phiếu chi.',
    trong: 'Hệ thống chưa đọc được nhà cung cấp nào. Thoát ra rồi mở lại màn này một lần; vẫn trống thì nhờ Kế toán kiểm xem danh mục Nhà cung cấp trên Desk có bị tắt hết không.',
    chon: chon,
    tao_xong: function (ma) { if (ma) chon(ma, null); }
  });
}

/* Bên nhận là NGƯỜI NHẬN TIỀN: người bỏ tiền túi mua hộ rồi được hoàn lại,
   hoặc bên được chi thẳng từ tài khoản công ty. KHÔNG phải nhà cung cấp
   trên hoá đơn, dù danh mục gốc cùng là Supplier. Giữ hai khái niệm tách
   nhau bằng nhãn, biểu tượng và câu nhắc riêng; dùng chung đúng cái cửa,
   không gộp thành một ý nghĩa. */
function hsMoChonNguoiNhan(ds, dangChon, chon) {
  var ve = function (x) {
    return { ncc: x.ncc, ten: x.ten, hay_dung: x.hay_dung ? 1 : 0,
      phu: x.hay_dung ? 'Đã từng đứng tên hồ sơ hoàn ứng' : '' };
  };
  return hsMoChonBenNhan({
    tieu_de: 'Chọn người nhận tiền',
    goi_y: '🔎 Gõ tên rồi bấm Enter để tìm cả danh mục',
    dang_chon: dangChon || '',
    ds: (ds || []).map(ve),
    tim: async function (q) {
      var k = await api('vagabond.ho_so_tt.ds_nguoi_ung', { tu_khoa: q });
      return ((k && k.ncc) || []).map(ve);
    },
    tao_moi: coQuyenMua(),
    mo_ta_tao: 'Người mới ứng tiền lần đầu thì chưa có hồ sơ. Tạo ở đây rồi chọn luôn.',
    trong: 'Máy chưa đọc được ai. Bấm Enter để hỏi lại máy chủ.',
    chon: chon,
    tao_xong: chon
  });
}

/* ==================== XEM VÌ SAO THIẾU HOÁ ĐƠN ====================

Chị Dung nói *"Nếu list ra mà thiếu có nghĩa là chưa hạch toán"*. Câu đó
KHÔNG đúng với cách hệ đang chạy, và tin theo nó thì hỏng thật:
`hoa_don_cho_tra()` còn lọc theo 365 ngày và còn giấu những tờ đang nằm trong
hồ sơ khác. Gõ tay lại một khoản mà hệ đã có tờ hoá đơn nháp thì tới bước
giám đốc duyệt máy sinh thêm một hoá đơn mua nữa, thành hoá đơn trùng trên sổ.

Nên màn này nói thẳng ra bốn lý do có thật, kèm mã hồ sơ đang giữ tờ đó, và
dặn rõ tờ còn nháp thì nhờ kế toán ghi sổ chứ đừng gõ lại. Anh Việt chốt
hướng này 05/09/2026. */

var HS_NHAN_LY_DO = {
  nhap: 'Còn nháp, chưa ghi sổ',
  ho_so_khac: 'Đang nằm trong hồ sơ khác',
  ngoai_ky: 'Ngoài khoảng ngày đang lọc',
  da_tra: 'Đã trả xong, không còn nợ',
  huy: 'Đã huỷ'
};

var hsVsNcc = '', hsVsDl = null, hsVsTu = '';

/* Ô TÌM LUÔN HIỆN cho màn "Vì sao thiếu".
   ------------------------------------------------------------------
   `vgbOTim` có ngưỡng: danh sách dưới `VGB_NGUONG_TIM` (7) mục thì nó trả
   về chuỗi RỖNG, vì nói chung bày ô tìm cho ba dòng là làm phiền. Màn này
   khác hẳn: ô tìm ở đây không chỉ lọc trên DOM mà còn là CỬA DUY NHẤT để
   hỏi máy chủ, tức là đường duy nhất tra ra tờ nằm ngoài 500 tờ máy chủ
   vừa gửi về. Giấu nó đi là khoá luôn đường đó.

   Vòng trước truyền `vgbOTim('hsVsTim', 2, ...)` vì tưởng tham số thứ hai
   là cờ bật; nó là SỐ MỤC, nên ô tìm không bao giờ được vẽ và cả cơ chế
   Enter chết theo. Codex bắt đúng lỗi này trên PR #200 bằng cách CHẠY thật
   hàm đó chứ không đọc chuỗi nguồn. Giữ nguyên hình dạng thẻ như `vgbOTim`
   để `vgbNoiOTim` nối vào được. */
function hsOTimLuon(idO, goiY) {
  return '<input class="tin" id="' + h(idO) + '" data-tim-enter="1" type="search" autocomplete="off" ' +
    'placeholder="' + h(goiY) + '" style="margin:0 0 9px">' +
    '<div id="' + h(idO) + 'Trong" style="display:none;font-size:12.5px;color:#b45309;' +
    'padding:6px 2px 9px;line-height:1.55">Không có tờ nào khớp trong danh sách đang bày. ' +
    'Bấm Enter để tìm cả kho, hoặc xoá bớt chữ.</div>';
}

/* Nối ô tìm của màn tra cứu: gõ là lọc DOM cho nhanh tay, Enter là hỏi
   thẳng máy chủ. Dùng chung cho cả hai nhánh của màn để chúng không lệch. */
function hsVsNoiOTim(b) {
  var oV = document.getElementById('hsVsTim');
  if (!oV) return;
  oV.value = hsVsTu;
  oV.addEventListener('input', function () { hsVsTu = oV.value; });
  oV.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter') return;
    e.preventDefault(); e.stopPropagation();
    hsVsTu = oV.value; hsVsDl = null;
    go(scrViSaoThieu, true);
  }, true);
  vgbNoiOTim(b, 'hsVsTim', '[data-vshd]');
}

function hsViSaoThieu(ncc) {
  if (!ncc) return baoTin('Chọn một nhà cung cấp ở ô phía trên rồi bấm lại nút này.',
    'Chưa chọn nhà');
  hsVsNcc = ncc; hsVsDl = null; hsVsTu = '';
  go(scrViSaoThieu);
}

async function scrViSaoThieu() {
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrViSaoThieu);
  var ten = hsVsNcc;
  frame('Vì sao thiếu hoá đơn', '<div class="emp"><div class="e1">⏳</div><div>Đang dò từng tờ hoá đơn...</div></div>');
  if (!hsVsDl) {
    var vsDl;
    try { vsDl = await api('vagabond.ho_so_tt.ly_do_thieu_hd',
      { ncc: hsVsNcc, so_ngay: 365, tu_khoa: hsVsTu }); }
    catch (e) {
      if (!conMan()) return;
      /* QT-24: cau bao loi phai noi viec lam tiep. */
      hsVsDl = null;
      frame('Vì sao thiếu hoá đơn',
        '<div class="emp"><div class="e1">⚠️</div><div>' +
        h(errMsg(e) || 'Máy chủ không trả lời') +
        '<br><br>Kiểm lại mạng rồi bấm nút ⬅ quay ra, vào lại màn lập hồ sơ và ' +
        'bấm nút này một lần nữa. Vẫn hỏng thì chụp màn hình gửi quản trị hệ thống, ' +
        'trong lúc chờ thì bảng hoá đơn ở màn trước vẫn tick và lập bình thường.</div></div>');
      return;
    }
    if (!conMan()) return;
    hsVsDl = vsDl;
  }
  var kq = hsVsDl;
  ten = kq.ten || hsVsNcc;

  /* Go het cac nhom thanh MOT bang phang, moi dong mang san nhan ly do cua
     no. Neu de thanh tung khoi co tieu de thi o tim loc mat cac dong con
     tieu de o lai lo lung, ma dung mot o tim cho ca bang moi la cai chi
     Dung can: go so hoa don vao la ra ngay to do nam o nhom nao. */
  var dong = [];
  (kq.nhom || []).forEach(function (g) {
    (g.hoa_don || []).forEach(function (x) { dong.push({ g: g, x: x }); });
  });

  var html = '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
    '<b>' + h(ten) + '</b><br>Đang chọn được <b>' + (kq.chon_duoc || 0) + '</b> hoá đơn ở bảng tick. ' +
    'Những tờ dưới đây KHÔNG hiện ra ở đó, kèm lý do thật của từng tờ.</div>';

  if (!(kq.nhom || []).length) {
    /* BA CANH KHAC NHAU, ba lai khac nhau. Codex neu tren PR #200: to tim
       ra ma DANG CHON DUOC thi may chu tra `chon_duoc > 0` va khong co
       nhom ly do nao, nen man cu vua bao "dang chon duoc 1 hoa don" vua
       bao "khong co to nao khop" - hai cau chan nhau. Dung o man sinh ra
       de chong nhap trung, cau do de day nguoi ta di go tay lai. */
    var daCo = hsVsTu && Number(kq.chon_duoc || 0) > 0;
    html += '<div class="emp" style="padding:24px"><div class="e1">' +
      (daCo ? '✅' : (hsVsTu ? '🔎' : '✅')) + '</div><div>' +
      (daCo
        ? 'Tờ khớp "' + h(hsVsTu) + '" <b>đã có trong hệ và đang chọn được</b>. ' +
          'Nó không nằm ở đây vì đây chỉ là nơi liệt kê tờ bị giấu đi. ' +
          'Quay ra bảng tick ở màn lập hồ sơ, gõ đúng số đó vào ô tìm rồi tick. ' +
          '<b>Đừng gõ tay lại</b> khoản này.'
        : (hsVsTu
          ? 'Không có tờ nào của nhà này khớp "' + h(hsVsTu) + '". Xoá bớt chữ rồi bấm Enter tìm lại.'
          : 'Không có tờ nào bị giấu đi. Mọi hoá đơn của nhà này đều đang hiện ở bảng tick.')) +
      '</div></div>';
    /* Vẫn bày ô tìm ra khi gõ hụt, không thì người dùng kẹt trong màn này
       và phải quay ra vào lại mới tìm được lần hai. */
    if (hsVsTu) {
      html += '<div class="card" style="padding:10px 12px">' +
        hsOTimLuon('hsVsTim', '🔎 Gõ số hoá đơn rồi bấm Enter để tìm cả kho') + '</div>';
    }
    var b0 = frame('Vì sao thiếu hoá đơn', html);
    hsVsNoiOTim(b0);
    return;
  }

  html += '<div class="card" style="padding:10px 12px">' + kmHangChip(
    (kq.nhom || []).map(function (g) {
      return posChipNut('', (HS_NHAN_LY_DO[g.ly_do] || g.ly_do) + ': ' + g.so + ' tờ · ' + money(g.tien) + ' đ', false);
    }).join('')) + '</div>';

  var coNhap = (kq.nhom || []).filter(function (g) { return g.ly_do === 'nhap'; })[0];
  if (coNhap) {
    html += '<div class="card" style="padding:12px 14px;background:#fffbeb;border:1.5px solid #fde68a;' +
      'font-size:13px;line-height:1.6;color:#92400e">' +
      'Tờ còn nháp thì nhờ kế toán ghi sổ rồi quay lại đây tick. ' +
      '<b>ĐỪNG gõ tay lại</b> khoản đó ở luồng hoàn ứng: gõ lại là máy sinh thêm ' +
      'một hoá đơn mua nữa, thành hoá đơn trùng trên sổ.</div>';
  }

  html += hsoKhoi('Từng tờ · ' + dong.length + ' tờ' +
      (hsVsTu ? ' · đang tìm "' + h(hsVsTu) + '"' : '')) + '<div class="card">' +
    /* O tim nay co HAI tang. Go la loc ngay tren DOM cho nhanh tay, con
       Enter thi hoi thang may chu. Phai co tang thu hai vi may chu cat 500
       to moi nhom: to thu 501 khong nam trong DOM nen loc kieu gi cung
       khong ra. Codex neu dung diem nay vong hai tren PR #198. */
    hsOTimLuon('hsVsTim', '🔎 Gõ số hoá đơn rồi bấm Enter để tìm cả kho');
  dong.forEach(function (d) {
    html += '<div class="hub" data-vshd="' + h(d.x.name) + '">' +
      '<div class="hi">📄</div><div class="ht">' +
      '<div class="h1">' + h(d.x.so_hd_ncc || d.x.name) + '</div>' +
      '<div class="h2">' + h(d.x.name) + (d.x.posting_date ? ' · ' + hsNgayVn(d.x.posting_date) : '') + '</div>' +
      '<div class="h2" style="color:#b45309;font-weight:700">' +
      h(HS_NHAN_LY_DO[d.g.ly_do] || d.g.ly_do) +
      (d.x.ho_so_giu ? ' · hồ sơ ' + h(d.x.ho_so_giu) : '') + '</div>' +
      '</div><b style="white-space:nowrap">' + money(d.x.tong) + ' đ</b></div>';
  });
  html += '</div>';

  var biCat = (kq.nhom || []).filter(function (g) { return g.bi_cat; }).length;
  if (biCat) {
    html += '<div style="font-size:12px;color:#b45309;padding:0 2px 10px;line-height:1.6">' +
      'Nhà này có nhóm quá 500 tờ nên máy chỉ bày 500 tờ đầu <b>của nhóm đó</b>. ' +
      'Cần tra một tờ nằm ngoài khoảng này thì gõ số hoá đơn vào ô trên rồi ' +
      '<b>bấm Enter</b>: máy chủ lọc trước khi cắt nên tờ nào cũng ra.</div>';
  }

  var b = frame('Vì sao thiếu hoá đơn', html);
  hsVsNoiOTim(b);
}


async function scrHoSoTTTao() {
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrHoSoTTTao);
  hsoBuoc = 0;
  var laHU = hsTaoLoai === 'Hoan ung HD';
  frame(laHU ? 'Lập hồ sơ hoàn ứng có hoá đơn' : 'Lập hồ sơ thanh toán', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc công nợ phải trả...</div></div>');
  var dsn;
  /* Doi tu `ds_ncc_con_no` sang `ds_ncc_chon` (Issue #196). Ham cu chi
     biet hoa don DA GHI SO, nen nha nao chi con hoa don nhap la khong tim
     ra. Ham moi gom theo lo va tach bach bon con so: no da ghi so, phan
     THAT SU lap duoc, phan qua han, va so to con nhap. */
  try { dsn = await api('vagabond.ho_so_tt.ds_ncc_chon', { so_ngay: 365 }); }
  catch (e) { if (!conMan()) return; frame('Lập hồ sơ thanh toán', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  var ncc = dsn.ncc || [];
  /* Luong hoan ung mo san o che do TAT CA nha cung cap: Uyen mua le te nen
     mot ho so cua chi thuong tro toi chuc nha khac nhau. Luong cong no NCC
     van chon dung mot nha nhu cu. */
  /* Mac dinh chon nha DAU TIEN CON TICK DUOC. Danh sach moi co ca nha chi
     con hoa don nhap, ma nha do mo ra thi bang trong - mo man hinh len da
     thay trong la cai lam nguoi ta tuong he hong. */
  if (!laHU && !hsTaoNcc && ncc.length) {
    var dau = ncc.filter(function (x) { return (x.lap_duoc_so || 0) > 0; })[0] || ncc[0];
    hsTaoNcc = dau.ncc;
  }
  if (laHU && !hsTaoDsUng) {
    var dsUng;
    try { dsUng = await api('vagabond.ho_so_tt.ds_nguoi_ung', {}); } catch (e3) { dsUng = { ncc: [] }; }
    if (!conMan()) return;
    hsTaoDsUng = dsUng;
  }
  /* Danh sach tai khoan nhan tien phai di THEO nguoi ung dang chon. Doi
     nguoi ma van bay tai khoan cua nguoi cu chinh la duong chuyen nham
     tien, nen cache neo vao `hsTkCua` va doi nguoi la nap lai. */
  /* Codex #545 vòng 3: mở lại bản nháp thì người ứng và hsTkCua được đặt lại
     nhưng danh sách tài khoản (bộ nhớ tạm, không nằm trong bản nháp) thì chưa:
     nạp lại, GIỮ tài khoản đã chọn và giao dịch đã nối. Chỉ khi ĐỔI người ứng
     mới bỏ chọn và gỡ giao dịch. */
  var hsDoiNguoi = laHU && hsTaoNguoiUng && hsTkCua !== hsTaoNguoiUng;
  if (laHU && hsTaoNguoiUng && (hsDoiNguoi || !hsTkDs)) {
    if (hsDoiNguoi) {
      hsTkHoan = '';
      /* Đổi người ứng: giao dịch đã nối là của tài khoản người cũ, gỡ hết. */
      hsGdCua = {};
    }
    var nguoiNap = hsTaoNguoiUng, tkDs;
    try { tkDs = await api('vagabond.ho_so_tt.ds_tk_hoan_ung', { nguoi: nguoiNap }); }
    catch (e4) { tkDs = { tk: [], doan: 0 }; }
    /* #793: lời đáp muộn của người ứng CŨ không được ghi đè danh sách tài khoản nhận tiền
       của người đang chọn (chọn nhầm tài khoản là chuyển nhầm tiền). Chủ bộ nhớ đệm
       (hsTkCua) và danh sách (hsTkDs) đổi CÙNG lúc, sau khi kiểm: rời màn giữa lúc tải thì
       cả hai giữ nguyên người cũ, mở lại thấy lệch người nên tải lại (Codex #797). */
    if (!conMan()) return;
    hsTkCua = nguoiNap; hsTkDs = tkDs;
    /* Chi co dung MOT tai khoan thi chon san cho do mot nhip bam. Co tu HAI
       tro len thi de trong va bat chon tay: ACB voi OCB nhin luot rat giong
       nhau, may chon ho la may chon sai ma khong ai hay. */
    var dtk = (hsTkDs && hsTkDs.tk) || [];
    /* Tài khoản bản nháp đã chọn mà nay không còn trong danh sách thì bỏ chọn. */
    if (hsTkHoan && !dtk.some(function (x) { return x.ma === hsTkHoan; })) hsTkHoan = '';
    if (dtk.length === 1 && !hsTkHoan) hsTkHoan = dtk[0].ma;
  }
  if (laHU && !hsTaoNguoiUng) { hsTkDs = null; hsTkCua = ''; hsTkHoan = ''; }

  var hd = { rows: [], tong: 0, qua_han: 0 };
  if (hsTaoNcc || laHU) {
    try { hd = await api('vagabond.ho_so_tt.hoa_don_cho_tra', { ncc: hsTaoNcc, so_ngay: 365 }); } catch (e2) { }
    if (!conMan()) return;
  }

  var tenMan = laHU ? 'Lập hồ sơ hoàn ứng có hoá đơn' : 'Lập hồ sơ thanh toán';
  var html = '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
    (laHU
      ? 'Người đã ứng tiền mua hàng có hoá đơn, hàng đã nhập kho. Chọn các hoá đơn <b>còn nợ</b> để gom chung một hồ sơ, <b>gom được nhiều nhà cung cấp cùng lúc</b>. Công ty trả một lần cho người ứng, công nợ từng nhà cung cấp sạch luôn.'
      : 'Một hồ sơ gom hoá đơn của <b>một</b> nhà cung cấp, vì chuyển tiền là chuyển cho một người.') +
    ' Hoá đơn đang nằm trong hồ sơ khác thì máy giấu đi sẵn.</div>';

  /* Nguoi duoc hoan ung: bat buoc, va phai chon TRUOC khi tick hoa don.
     Do la ben NHAN tien; de may tu dien so tai khoan cua nha cung cap vao
     day nhu truoc la mo duong chuyen nham tien cho ho. */
  if (laHU) {
    /* Ve HET danh sach roi loc tren DOM, thay vi cat con 8 cai roi ve lai
       man moi lan go mot chu. Ban cu goi go(scrHoSoTTTao, true) o su kien
       change nen tren dien thoai ban phim tut xuong sau moi lan go, va
       nguoi hay dung nam ngoai top 8 thi go mai khong ra. */
    var dsu = (hsTaoDsUng && hsTaoDsUng.ncc) || [];
    var hsTk = (hsTkDs && hsTkDs.tk) || [];
    /* Nguoi hay dung xep len truoc cho de cham, phan con lai giu nguyen thu tu. */
    var hay = dsu.filter(function (x) { return x.hay_dung; })
      .concat(dsu.filter(function (x) { return !x.hay_dung; }));
    /* MỘT thẻ thu gọn, không bày danh mục thường trực. Danh sách và ô tìm
       nằm trong tấm trượt, chạm mới mở. Xem khối "MỘT CỬA CHỌN BÊN NHẬN
       TIỀN" ở đầu tệp. */
    var nguoiUng = vgbBenDaChon('hs_ung', hsTaoNguoiUng, hay);
    hsUngLoi = '';
    if (hsTaoNguoiUng && !nguoiUng) {
      try { nguoiUng = await vgbTraBenTheoMa('hs_ung', hsTaoNguoiUng); }
      catch (e5) { nguoiUng = null; hsUngLoi = 'Chưa tra được tên của mã ' + hsTaoNguoiUng + '. Chạm để chọn lại.'; }
      if (!conMan()) return;
      if (!nguoiUng && !hsUngLoi) hsUngLoi = 'Mã ' + hsTaoNguoiUng + ' không còn trong danh mục. Chạm để chọn lại.';
    }
    if (nguoiUng && nguoiUng.disabled) hsUngLoi = (nguoiUng.ten || hsTaoNguoiUng) + ' đang bị vô hiệu hoá. Chạm để chọn người khác.';
    html += hsoKhoi('Người được hoàn ứng · bắt buộc') +
      hsTheBenNhan('hsMoUng', '🧑',
        nguoiUng ? (nguoiUng.ten || nguoiUng.ncc) : (hsTaoNguoiUng ? 'Mã ' + hsTaoNguoiUng : 'Chạm để chọn người được hoàn ứng'),
        hsUngLoi ? hsUngLoi : (nguoiUng ? hsPhuMa(nguoiUng.ncc, nguoiUng.ten, 'Người này sẽ nhận lại tiền') : 'Chưa chọn ai'), !!nguoiUng) +
      (hsTaoNguoiUng ? '' :
        '<div style="font-size:12px;color:#b3261e;margin:-4px 0 10px;line-height:1.6">' +
        'Chưa chọn ai. Đây là người đã bỏ tiền túi mua hộ và sẽ nhận lại tiền, ' +
        'không phải nhà cung cấp trên hoá đơn.</div>');

    /* HOAN UNG VAO TAI KHOAN NAO
       ----------------------------------------------------------------
       Anh Viet 28/08/2026: "2 cai nay deu la gop hoa don cua cac NCC roi
       can chuyen la chuyen den tai khoan cua Nguyen Hoang Viet ngan hang
       ACB". Man hoan ung KHONG hoa don da co khoi nay tu 22/08, con man CO
       hoa don thi chua - no lang le lay tai khoan mac dinh cua nguoi ung.
       Hai man cung mot viec ma cu xu khac nhau la cho de sinh loi.

       Chi hien sau khi da chon nguoi ung, vi danh sach tai khoan la cua
       CHINH nguoi do. Chua chon nguoi thi chua biet bay tai khoan cua ai. */
    html += hsoKhoi('Hoàn ứng vào tài khoản nào · bắt buộc') +
      '<div class="card" style="padding:10px 12px">' +
      (!hsTaoNguoiUng
        ? '<div style="font-size:12.5px;color:#98a2b3;line-height:1.6">Chọn người được hoàn ứng ở trên trước, máy sẽ bày đúng các tài khoản của người đó.</div>'
        : (hsTk.length
            ? kmHangChip(hsTk.map(function (x) {
                return posChipNut('data-hstk="' + h(x.ma) + '"', h(x.nhan), hsTkHoan === x.ma);
              }).join('')) +
              '<div style="font-size:11.5px;color:' + (hsTkHoan ? '#98a2b3' : '#b3261e') + ';margin-top:8px;line-height:1.6">' +
              (hsTkHoan
                ? ((hsTkDs && hsTkDs.doan)
                    ? '⚠️ Người này chưa gắn tài khoản nào vào quỹ tạm ứng 1411, nên hệ thống bày tạm mọi tài khoản. Nhờ Kế toán gắn đúng tài khoản ứng vào 1411 trên Desk.'
                    : 'Tiền hoàn ứng trả về đúng tài khoản đã ứng ra. Số tài khoản hiện cạnh tên vì các tài khoản nhìn lướt rất giống nhau.')
                : 'Chưa chọn tài khoản nhận tiền. Người này có nhiều hơn một tài khoản nên máy không tự chọn thay, phải bấm đúng cái cần chuyển.') +
              '</div>'
            : '<div style="font-size:13px;color:#b45309;line-height:1.6">Người này chưa khai tài khoản ngân hàng nào. ' +
              'Nhờ Kế toán tạo tài khoản ngân hàng cho họ trên Desk rồi quay lại chọn.</div>')) +
      '</div>';
  }

  /* O CHON NHA CUNG CAP (Issue #196, anh Viet 05/09/2026).
     ------------------------------------------------------------------
     Truoc day cho nay ve HET nha cung cap thanh mot bang chip, dai muot
     man hinh dien thoai. Gio thu gon thanh MOT dong, cham vao moi mo tam
     truot len co o tim - dung y anh Viet "gom lai thanh dropdown dum anh,
     co o tim kiem". AGENTS.md muc 2b cam the <select> nen dung `sheet()`
     cua 00-nen.js chu khong dung dropdown cua trinh duyet. */
  var nccDangChon = null;
  for (var iN = 0; iN < ncc.length; iN++) if (ncc[iN].ncc === hsTaoNcc) nccDangChon = ncc[iN];
  html += hsoKhoi('Nhà cung cấp' + (ncc.length ? ' · ' + ncc.length + ' nhà' : '')) +
    hsTheBenNhan('hsMoNcc', '🏭',
      nccDangChon ? (nccDangChon.ten || nccDangChon.ncc)
        : (laHU && !hsTaoNcc ? 'Tất cả nhà cung cấp' : 'Chạm để chọn nhà cung cấp'),
      nccDangChon ? hsPhuMa(nccDangChon.ncc, nccDangChon.ten, hsChipNcc(nccDangChon))
        : (laHU ? 'Đang gộp hoá đơn của mọi nhà' : 'Chưa chọn nhà nào'),
      !!nccDangChon || (laHU && !hsTaoNcc)) +
    (laHU ? '<div style="font-size:11.5px;color:#98a2b3;margin:-4px 0 10px;line-height:1.6">' +
      'Ô này chỉ để <b>lọc cho dễ nhìn</b>. Đổi nhà không làm mất hoá đơn đã tick, ' +
      'nên anh chị tick bên nhà này rồi đổi sang nhà khác tick tiếp thoải mái.</div>' : '');

  var rows = hd.rows || [];
  /* Tick nam ngoai danh sach dang loc van phai duoc dem. Neu chi dem tren
     rows thi doi chip mot cai la o "dang chon" tut ve 0 trong khi hoa don
     van dang duoc chon - dung cai lam nguoi dung tuong minh mat du lieu. */
  var maChon = Object.keys(hsTaoChon);
  var tongChon = maChon.reduce(function (a, m) { return a + Number((hsTaoChon[m] && hsTaoChon[m].so_tien) || 0); }, 0);
  var nhaChon = {};
  maChon.forEach(function (m) { var t = hsTaoChon[m] && hsTaoChon[m].ten_ncc; if (t) nhaChon[t] = 1; });
  var soNha = Object.keys(nhaChon).length;

  html += '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
    '<div style="font-size:11.5px;color:#0f766e;font-weight:800">ĐANG CHỌN</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px">' +
    '<span style="font-size:13.5px;color:#374151">' + maChon.length + ' hoá đơn' +
    (laHU && soNha ? ' · ' + soNha + ' nhà cung cấp' : '') + '</span>' +
    '<b id="hsTongChon" style="font-size:20px;color:#0f766e">' + money(tongChon) + ' đ</b></div>' +
    (laHU && soNha > 1
      ? '<div style="font-size:11.5px;color:#0f766e;margin-top:6px;line-height:1.6">' +
        h(Object.keys(nhaChon).sort().join(' · ')) + '</div>' : '') + '</div>';

  html += '<div style="display:flex;gap:8px;margin-bottom:10px">' +
    '<button class="btn gh" id="hsChonHet" style="flex:1;margin:0">☑️ Chọn hết đang hiện</button>' +
    '<button class="btn gh" id="hsChonQH" style="flex:1;margin:0">⚠️ Chỉ quá hạn</button>' +
    '<button class="btn gh" id="hsBoChon" style="flex:1;margin:0">✖ Bỏ chọn</button></div>';

  html += hsoKhoi('Chứng từ tham chiếu · hoá đơn còn nợ · ' + rows.length + ' tờ') + '<div class="card">' +
    /* TIM NGAY LUC LAP (Issue #196). Ho so hoan ung gom hang chuc to cua
       nhieu nha, do bang mat het bang la cach de sot. Loc tren DOM nen tick
       da dat KHONG mat khi go, va ban phim khong tut xuong. */
    vgbOTim('hsHdTim', rows.length, '🔎 Gõ số hoá đơn, mã hoá đơn hoặc tên nhà cung cấp');
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">🎉</div><div>Không còn hoá đơn nào chờ trả ở đây.</div></div>';
  rows.forEach(function (r) {
    var da = !!hsTaoChon[r.hoa_don];
    var soChi = da ? Number(hsTaoChon[r.hoa_don].so_tien) : 0;
    var gioiHan = Number(r.co_the_chi == null ? r.con_no : r.co_the_chi);
    var lech = da && soChi !== gioiHan;
    html += '<div class="hub' + (da ? ' chon' : '') + '" data-hsh="' + h(r.hoa_don) + '">' +
      '<input type="checkbox" class="tik" data-hstick="' + h(r.hoa_don) + '"' + (da ? ' checked' : '') + '>' +
      '<div class="ht"><div class="h1">' + h(r.so_hd_ncc || r.hoa_don) + '</div>' +
      /* Hien ten nha cung cap ngay tren dong khi dang gom nhieu nha, neu
         khong thi ba muoi dong hoa don trong nhu nhau. */
      (laHU ? '<div class="h2" style="color:#0f766e;font-weight:700">' + h(r.ten_ncc || r.ncc || '') + '</div>' : '') +
      '<div class="h2">' + h(r.hoa_don) + ' · HĐ ' + hsNgayVn(r.ngay_hd) + (r.han_tra ? ' · hạn ' + hsNgayVn(r.han_tra) : '') + '</div>' +
      (r.tre_ngay > 0 ? '<div class="h2" style="color:#b3261e;font-weight:700">⚠️ Quá hạn ' + r.tre_ngay + ' ngày</div>' : '') +
      '<div class="h2" style="margin-top:4px">Còn nợ <b style="color:#16181d">' + money(r.con_no) + ' đ</b></div>' +
      (gioiHan !== Number(r.con_no) ? '<div class="h2" style="color:#0B7C93;font-weight:700">Có thể chi đợt này ' + money(gioiHan) + ' đ</div>' : '') +
      (r.dang_giu ? '<div class="h2" style="color:#b3261e">APP khác giữ ' + money(r.dang_giu) + ' đ</div>' : '') +
      /* Chi hien o luong HOAN UNG va chi khi dong da duoc tick. Luong cong
         no NCC thi tien di thang toi nha cung cap, khong co ai ung tien nen
         khong co phieu noi bo nao de noi. */
      (laHU && da ? hsODongPhieu(r.hoa_don) + hsODongGd(r.hoa_don) : '') +
      (da ? '<div class="otd' + (lech ? ' lech' : '') + '">' +
        '<label class="lb" for="hstien-' + h(r.hoa_don) + '">Chi đợt này</label>' +
        '<div class="ow"><input class="tien" id="hstien-' + h(r.hoa_don) + '" type="text" inputmode="numeric" data-hstien="' + h(r.hoa_don) + '" value="' + money(soChi) + '"><span class="dv">đ</span></div>' +
        '<div class="gy"><span data-hshet="' + h(r.hoa_don) + '">Chi hết ' + money(gioiHan) + ' đ</span>' +
        '<span data-hslech="' + h(r.hoa_don) + '" style="border:0;color:#b45309;padding-left:2px' + (lech ? '' : ';display:none') + '">' +
        (lech ? 'Lệch ' + money(Math.abs(gioiHan - soChi)) + ' đ' : '') + '</span></div></div>' : '') +
      '</div>' +
      hsONutBanTheHien(r.hoa_don) + '</div>';
  });
  html += '</div>';

  /* XEM VI SAO THIEU (Issue #196, anh Viet chot 05/09/2026).
     ------------------------------------------------------------------
     Chi Dung noi "list ra ma thieu co nghia la chua hach toan". Cau do
     KHONG dung: bang tren con loc theo 365 ngay va con giau nhung to dang
     nam trong ho so khac. Neu tin theo cau do ma go tay lai mot khoan da
     co to hoa don nhap, thi buoc giam doc duyet se sinh them mot hoa don
     mua nua - hoa don trung tren so. Nen bay ra cai nut noi that thay vi
     de nguoi dung tu suy. */
  if (hsTaoNcc) {
    html += '<button class="btn gh" id="hsViSao" style="margin:0 0 10px">' +
      '🔍 Thiếu hoá đơn? Xem vì sao</button>';
  }

  if (!laHU && hsTaoNcc && hsCoQuyenCanCoc()) html += '<button class="btn gh" id="hsCanCoc">' + (hsCocLan ? 'Kiểm kết quả lần cấn trước' : 'Cấn cọc đã chi vào hóa đơn đã chọn') + '</button>';
  if (!laHU && hsTaoNcc && !hsCoQuyenCanCoc()) html += '<p id="hsCanCocNhac" style="font-size:13px;color:#64748b">Cấn cọc do kế toán thực hiện</p>';
  html += '<div class="card" style="padding:12px 14px"><input class="tin" id="hsGc" placeholder="Ghi chú cho hồ sơ (không bắt buộc)" value="' + h(hsTaoGhiChu) + '"></div>';

  var foot = '<div style="display:flex;gap:8px">' +
    '<button class="btn" id="hsLuu" style="flex:2">📤 Lập và gửi kế toán</button>' +
    '<button class="btn gh" id="hsLuuNhap" style="flex:1">💾 Lưu nháp</button></div>';
  var b = frame(tenMan, html, { footer: foot });

  b.addEventListener('click', function (e) {
    var n = e.target.closest('[data-hsgd]');
    if (!n) return;
    e.stopPropagation(); e.preventDefault();
    hsNoiGdVaoHd(n.getAttribute('data-hsgd'));
  }, true);
  b.addEventListener('click', function (e) {
    var n = e.target.closest('[data-hsphieu]');
    if (!n) return;
    /* Chan noi len, khong thi bam nut nay lai bo tick chinh hoa don do. */
    e.stopPropagation(); e.preventDefault();
    hsNoiPhieuVaoHd(n.getAttribute('data-hsphieu'));
  }, true);

  var hsCapNhatTongChon = function () {
    var tong = Object.keys(hsTaoChon).reduce(function (a, ma) {
      return a + Number((hsTaoChon[ma] && hsTaoChon[ma].so_tien) || 0);
    }, 0);
    var el = document.getElementById('hsTongChon');
    if (el) el.textContent = money(tong) + ' đ';
  };
  var hsBayLech = function (n, tien, gioiHan) {
    var o = n.closest('.otd'), lech = tien !== gioiHan;
    if (o) o.className = 'otd' + (lech ? ' lech' : '');
    var r = n.closest('[data-hsh]');
    var canh = r && r.querySelector('[data-hslech]');
    if (canh) {
      canh.textContent = lech ? 'Lệch ' + money(Math.abs(gioiHan - tien)) + ' đ' : '';
      canh.style.display = lech ? 'flex' : 'none';
    }
  };
  var hsSuaTienDot = function (n, ketThuc) {
    var ma = n.getAttribute('data-hstien'), d = hsTaoChon[ma];
    if (!d) return;
    tienGo(n);
    var tien = soTien(n.value);
    if (!tien) {
      /* O RONG CHUA CO NGHIA LA BO CHON. Chi bo tick luc RỜI Ô (ketThuc),
         khong phai moi phim go: nguoi dung cham o, bam Xoa, chua kip go lai
         thi o rong o giua chung mot khoanh, va truoc ban nay man ve lai
         ngay tai do lam mat con tro lan phieu noi bo da noi. QT-09. */
      if (!ketThuc) return;
      delete hsTaoChon[ma]; delete hsPhieuCua[ma]; delete hsGdCua[ma];
      var gc0 = document.getElementById('hsGc'); if (gc0) hsTaoGhiChu = gc0.value;
      return go(scrHoSoTTTao, true);
    }
    /* soTien() giu lai dau tru (o so luong con dung no), nen phai tu chan
       so <= 0 o day - may chu co chan nhung the la mat lop chan tai man
       hinh, bao loi muon sau khi da bam Lap. */
    if (!Number.isFinite(tien) || tien <= 0 || tien > d.con_no) {
      hsBayLech(n, tien, d.con_no);
      if (!ketThuc) return;
      n.value = money(d.so_tien); hsBayLech(n, d.so_tien, d.con_no);
      return baoTin('Nhập số tiền lớn hơn 0 và không vượt phần còn được đề nghị.');
    }
    d.so_tien = tien;
    hsBayLech(n, tien, d.con_no);
    hsCapNhatTongChon();
  };
  b.addEventListener('input', function (e) {
    var n = e.target.closest('[data-hstien]'); if (n) hsSuaTienDot(n, false);
  });
  b.addEventListener('change', function (e) {
    var n = e.target.closest('[data-hstien]'); if (n) hsSuaTienDot(n, true);
  });
  Array.prototype.forEach.call(b.querySelectorAll('[data-hstien]'), function (el) {
    el.onfocus = function () { el.select(); };
  });

  var coc = document.getElementById('hsCanCoc');
  if (coc) coc.onclick = function () {
    if (hsCocLan) return hsThuLaiCanCoc(function () { hsTaoChon = {}; hsPhieuCua = {}; hsGdCua = {}; go(scrHoSoTTTao, true); });
    hsMoCanCoc(hsTaoNcc, Object.keys(hsTaoChon).map(function (m) {
      return { hoa_don: m, so_tien: hsTaoChon[m].so_tien };
    }), function () { hsTaoChon = {}; hsPhieuCua = {}; hsGdCua = {}; go(scrHoSoTTTao, true); });
  };
  var ghiChon = function (r) { hsTaoChon[r.hoa_don] = { con_no: Number(r.co_the_chi == null ? r.con_no : r.co_the_chi), so_tien: Number(r.co_the_chi == null ? r.con_no : r.co_the_chi), ten_ncc: r.ten_ncc || r.ncc || '' }; };

  b.addEventListener('click', function (e) {
    var n = e.target.closest('[data-hstick]');
    if (!n) return;
    e.stopPropagation(); e.preventDefault();
    var ma = n.getAttribute('data-hstick');
    if (hsTaoChon[ma]) { delete hsTaoChon[ma]; delete hsPhieuCua[ma]; delete hsGdCua[ma]; }
    else {
      var d = rows.filter(function (x) { return x.hoa_don === ma; })[0];
      if (d) ghiChon(d);
    }
    var gc = document.getElementById('hsGc'); if (gc) hsTaoGhiChu = gc.value;
    go(scrHoSoTTTao, true);
  }, true);

  b.addEventListener('click', function (e) {
    var n = e.target.closest('[data-hshet]');
    if (!n) return;
    e.stopPropagation(); e.preventDefault();
    var ma = n.getAttribute('data-hshet'), d = hsTaoChon[ma];
    if (!d) return;
    d.so_tien = d.con_no;
    var hang = n.closest('[data-hsh]'), o = hang && hang.querySelector('[data-hstien]');
    if (o) { o.value = money(d.so_tien); hsBayLech(o, d.so_tien, d.con_no); }
    hsCapNhatTongChon();
  }, true);

  /* Nut tai ban the hien nam NGAY canh tung hoa don. Bam vao khong duoc lam
     tick chon hoa don do nhay theo, nen phai chan noi len. */
  b.addEventListener('click', function (e) {
    var n = e.target.closest('[data-hsbth]');
    if (!n) return;
    e.stopPropagation();
    hsTaiBanTheHien(n.getAttribute('data-hsbth'));
  }, true);
  hsDemBanTheHien(hd.rows || []);

  var doiNcc = function (ma) {
    /* Doi sang nha khac thi tu khoa hoa don cua nha cu KHONG duoc mang
       theo: bang cua nha moi se trong tron trong khi chip van bao con no,
       nguoi dung tuong he hong. Codex neu tren PR #200.
       Van GIU tu khoa khi ve lai man vi tick mot to, va tuyet doi khong
       dong vao `hsTaoChon` cua luong hoan ung nhieu nha. */
    if ((ma || '') !== hsTaoNcc) hsHdTu = '';
    hsTaoNcc = ma || '';
    /* Luong hoan ung: doi nha la DOI BO LOC, khong phai bo lam lai. Xoa
       tick o day chinh la thu bat Uyen phai lam mot ho so cho moi nha cung
       cap. Luong cong no NCC thi van xoa, vi ho so do chi duoc phep mang
       mot nha. */
    /* Xoa tick toi dau thi xoa phieu noi bo toi do. Hom nay dong
       `hsPhieuCua = {}` nay la thua, vi phieu chi duoc noi o luong hoan ung
       (`laHU && da` cho `hsODongPhieu`) ma nhanh nay lai la `!laHU`. Giu
       lai de bat bien "xoa hsTaoChon la xoa ca hsPhieuCua" dung o MOI cho,
       phong ngay nao do luong cong no NCC cung noi duoc phieu. */
    if (!laHU) { hsTaoChon = {}; hsPhieuCua = {}; hsGdCua = {}; }
    go(scrHoSoTTTao, true);
  };
  var moNcc = document.getElementById('hsMoNcc');
  if (moNcc) moNcc.onclick = function () { hsMoChonNcc(ncc, laHU, doiNcc); };
  /* Người được hoàn ứng: cùng một cửa với nhà cung cấp nhưng là KHÁI NIỆM
     KHÁC, nên gọi `hsMoChonNguoiNhan` chứ không dùng chung cấu hình. Tạo
     người mới xong thì bỏ cache danh sách, không thì người vừa tạo không
     có trong `hsTaoDsUng` và thẻ vẫn hiện tên cũ. */
  var moUng = document.getElementById('hsMoUng');
  if (moUng) moUng.onclick = function () {
    hsMoChonNguoiNhan(hay, hsTaoNguoiUng, function (ma, hoSo) {
      if (!ma) return;
      if (ma === hsTaoNguoiUng) {
        /* Cùng luật với màn Chi từ TK công ty: chọn lại đúng người đang
           cầm chỉ có tác dụng khi thẻ đang báo lỗi tra mã. */
        if (vgbChonLaiGoLoi('hs_ung', ma, hoSo, hsUngLoi)) go(scrHoSoTTTao, true);
        return;
      }
      hsTaoDsUng = null;
      hsTaoNguoiUng = ma;
      vgbGiuChon('hs_ung', ma, hoSo);
      go(scrHoSoTTTao, true);
    });
  };
  Array.prototype.forEach.call(document.querySelectorAll('[data-hstk]'), function (el) {
    el.onclick = function () { hsTkHoan = el.getAttribute('data-hstk'); go(scrHoSoTTTao, true); };
  });
  /* O tim hoa don: loc tren DOM nen tick da dat KHONG mat khi go. Khop ca
     so hoa don cua nha cung cap, ma hoa don trong he va ten nha.
     Dat lai gia tri TRUOC khi goi `vgbNoiOTim`, vi ham do chay `chay()` mot
     lan ngay luc noi - nho vay bo loc song lai dung nhu truoc khi tick. */
  var oHd = document.getElementById('hsHdTim');
  if (oHd) {
    oHd.value = hsHdTu;
    oHd.addEventListener('input', function () { hsHdTu = oHd.value; });
  }
  vgbNoiOTim(b, 'hsHdTim', '[data-hsh]');
  b.addEventListener('click', function (e) {
    if (e.target.closest('[data-hstick]') || e.target.closest('[data-hshet]') ||
        e.target.closest('[data-hsbth]') || e.target.closest('.otd') ||
        /* Nút nối phiếu, nối sao kê nằm trong dòng: bấm nó không phải bấm bỏ tick dòng. */
        e.target.closest('[data-hsphieu]') || e.target.closest('[data-hsgd]')) return;
    var r = e.target.closest('[data-hsh]'); if (!r) return;
    var ma = r.getAttribute('data-hsh');
    if (hsTaoChon[ma]) { delete hsTaoChon[ma]; delete hsPhieuCua[ma]; delete hsGdCua[ma]; }
    /* Bo tick hoa don ma van giu phieu da noi thi phieu di theo mot dong
       khong con ton tai, va may chu se khoa nham mot phieu chang cua ai. */
    else {
      var d = rows.filter(function (x) { return x.hoa_don === ma; })[0];
      if (d) ghiChon(d);
    }
    go(scrHoSoTTTao, true);
  });
  /* Codex neu tren #196: "chon het" khi dang loc phai noi ro no ap dung
     cho TAP DANG HIEN. Bam mot nut roi om ca tram hoa don ngoai man hinh
     la cach tao ra mot ho so khong ai co y dinh lap. */
  var dangHien = function () {
    var el = [].slice.call(b.querySelectorAll('[data-hsh]'));
    var ma = {};
    el.forEach(function (x) { if (x.style.display !== 'none') ma[x.getAttribute('data-hsh')] = 1; });
    return rows.filter(function (r) { return ma[r.hoa_don]; });
  };
  var g1 = document.getElementById('hsChonHet');
  if (g1) g1.onclick = function () {
    /* Chọn hết chỉ thêm dòng CHƯA chọn. Dòng đã chọn có thể vừa được sửa
       số tiền đợt này; ghiChon lại sẽ âm thầm đưa nó về mức tối đa. */
    dangHien().forEach(function (r) { if (!hsTaoChon[r.hoa_don]) ghiChon(r); });
    go(scrHoSoTTTao, true);
  };
  var g2 = document.getElementById('hsChonQH');
  if (g2) g2.onclick = function () { hsTaoChon = {}; hsPhieuCua = {}; hsGdCua = {}; dangHien().forEach(function (r) { if (r.tre_ngay > 0) ghiChon(r); }); go(scrHoSoTTTao, true); };
  var gV = document.getElementById('hsViSao');
  if (gV) gV.onclick = function () { hsViSaoThieu(hsTaoNcc); };
  var g3 = document.getElementById('hsBoChon');
  if (g3) g3.onclick = function () { hsTaoChon = {}; hsPhieuCua = {}; hsGdCua = {}; go(scrHoSoTTTao, true); };

  var luu = async function (guiLuon) {
    var gc = document.getElementById('hsGc');
    hsTaoGhiChu = gc ? gc.value : '';
    /* Gui len dang doi tuong de mang theo `de_nghi_chi`. May chu van nhan
       ca chuoi tran lan doi tuong, nen luong cong no NCC khong doi gi. */
    var ds = Object.keys(hsTaoChon).map(function (m) {
      var o = { hoa_don: m, so_tien: hsTaoChon[m].so_tien };
      if ((hsPhieuCua[m] || '').trim()) o.de_nghi_chi = hsPhieuCua[m].trim();
      if (laHU && hsGdCua[m]) o.ma_giao_dich = hsGdCua[m].ma_giao_dich;
      return o;
    });
    if (!ds.length) return baoTin('Chưa chọn hoá đơn nào.');
    if (laHU && !hsTaoNguoiUng) return baoTin('Chưa chọn người được hoàn ứng. Đây là người sẽ nhận lại tiền.');
    if (laHU && hsUngLoi) return baoTin(hsUngLoi, 'Người được hoàn ứng chưa rõ');
    /* Chan CA hai nut, ke ca luu nhap. Ho so nhap thieu tai khoan roi de
       do vai ngay thi den luc chuyen tien khong ai nho phai chuyen di dau,
       ma o "hoan thanh ho so" thi khong ai mo lai. */
    if (laHU && !hsTkHoan) return baoTin('Chưa chọn tài khoản nhận tiền hoàn ứng. Chọn đúng ngân hàng thì uỷ nhiệm chi mới đi được.');
    busy(true);
    try {
      var kq = await api('vagabond.ho_so_tt.tao', {
        /* Ho so hoan ung khong gui ncc len: nha cung cap cua tung dong do
           may tu doc ra tu hoa don, con o nay chi la bo loc cua man hinh. */
        ncc: laHU ? '' : hsTaoNcc,
        nguoi_ung: laHU ? hsTaoNguoiUng : '',
        tk_hoan: laHU ? hsTkHoan : '',
        hoa_don: JSON.stringify(ds), ghi_chu: hsTaoGhiChu,
        gui_luon: guiLuon ? 1 : 0, loai: hsTaoLoai
      });
      busy(false);
      hsTaoChon = {}; hsTaoGhiChu = ''; hsTaoNguoiUng = ''; hsPhieuCua = {}; hsGdCua = {};
      hsTkHoan = ''; hsTkDs = null; hsTkCua = '';
      toast('Đã lập hồ sơ ' + kq.ma + ' · ' + money(kq.tong_tien) + ' đ', 3500);
      go(function () { return scrHoSoTTView(kq.ma); }, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Lập hồ sơ lỗi'); }
  };
  document.getElementById('hsLuu').onclick = function () { luu(true); };
  document.getElementById('hsLuuNhap').onclick = function () { luu(false); };
}

/* ---------- Lap ho so HOAN UNG: go tay tung khoan da chi ho ----------
   Anh Viet 13/08/2026: "APP nay co kha nang dinh kem cac hoa don tu nhieu
   NCC nho le khac nhau, bao gom ca hang test khong nhap kho, hang phat
   sinh, chi phi (bao tri,...)".

   Khac han man lap ho so NCC: o kia tick hoa don da co san trong he, o day
   CHUA co hoa don nao ca - Uyen go tay dung nhung gi trong xap chung tu.
   May sinh hoa don mua sau, luc giam doc duyet. */
var huNguoi = '', huDong = [], huGhiChu = '', huTamUng = 0;
var huBenLoi = '';   /* câu báo khi mã đang cầm không tra ra bên hợp lệ; có câu là chặn gửi */
/* Tai khoan nhan tien hoan ung (ACB hay OCB). Thay cho viec chon nha cung
   cap o man hoan ung khong hoa don - anh Viet 22/08/2026. */
var huTkHoan = '';
/* Luong 4: chi thang tu TK cong ty. Dung chung man go khoan chi voi hoan
   ung, khac o cho co them tai khoan chi, loai chi phi thue va TK No. */
var huMode = 'hu', huTkChi = '', huCpThue = '';
/* v526 (anh Viet chot 23/09/2026): "Hoa don den sau". Chi truoc tu TK cong
   ty, ghi thang chi phi, moi khoan danh dau cho hoa don. Hoa don ve thi ke
   toan noi vao, noi du thi ho so tu chuyen sang Hop le tinh thue. Truoc day
   nhanh Hop le chi bay nha cung cap DANG CON NO, nen hoa don chua ve la
   khong co duong nao di. */
var huVeSau = 0;

function huChonCp(v) {
  if (v === 'vesau') {
    huCpThue = 'Chi phi khong hop le';
    huVeSau = 1;
    huDong.forEach(function (d) { d.cho_hoa_don = 1; });
  } else {
    /* Codex #368 vong 5: roi che do Hoa don den sau thi go co tren MOI khoan.
       Luc vao che do da dat moi khoan = 1 nen danh dau tay truoc do da mat;
       giu lai co la de khoan mien dinh kem va sau nay noi hoa don doi ho so
       sang hop le trai voi lua chon cuoi cung cua nguoi lap. */
    if (huVeSau) huDong.forEach(function (d) { d.cho_hoa_don = 0; });
    huCpThue = v;
    huVeSau = 0;
  }
  go(scrChiCongTyTao, true);
}
var huChonHd = {};
/* Goi y noi dung chi hay gap, lay tu thong ke chi phi that cua tiem. Van go
   tay duoc: danh sach chi de bam cho nhanh, khong phai de ep. */
var HU_GOI_ND = ['Tiền nước', 'Tiền điện', 'Tiền thuê nhà', 'Tiền hoàn ứng', 'Đóng BHXH', 'Đóng KPCĐ (Liên đoàn lao động)'];
/* HU_CHUNG_TU (danh sach go cung) da bo 24/08/2026: loai chung tu nay lay
   tu danh muc that qua huLayDmCt, va chon rieng cho tung dong. */
function huManHienTai() { return huMode === 'tkct' ? scrChiCongTyTao : scrHoanUngTao; }

/* KHONG THAY TEN THI PHAI TAO DUOC NGAY TAI CHO
   -------------------------------------------------
   Anh Viet 21/08/2026: chi Dung lap phieu dong BHXH, go "BHXH CO SO TAN
   DINH" roi "bao hiem xa hoi" deu khong ra gi, va man hinh khong co duong
   nao tao moi. Ca tiem co 520 nha cung cap ma khong co ben bao hiem nao.
   Bi ket o do thi chi khong lam duoc viec, ma cung khong biet phai di dau.

   Nen moi cho chon nha cung cap deu phai co ba thu: o go tim, cau noi ro
   la khong tim thay, va nut tao moi mang san chu vua go sang man tao. */
/* Ba thứ đó nay nằm gọn TRONG tấm trượt của `hsMoChonBenNhan`: ô gõ tìm ở
   trên cùng, câu nói rõ không tìm thấy ngay giữa danh sách, và nút tạo mới
   ghim ở đáy nên ô tìm không lọc mất nó. Ba hàm cũ `hsOTimNcc`,
   `hsKhungTimNcc`, `hsNoiNutTaoNcc` đã gỡ đi cùng bảng chip mà chúng phục
   vụ; giữ lại thì lần sau có người vô tình gọi và bảng chip mọc lại. */

/* ---------- Lap ho so moi: HOI THEO NHIP thay cho nam nut ----------

   Anh Viet mo issue #196: *"Chi Dung va anh deu cam thay 5 nut cua cho tao
   APP la qua roi. Anh muon lam gon lai"*.

   Nam nut cu bat nguoi ta doc nam doan van roi tu doi chieu nhieu tieu chi
   mot luc. Nay hoi theo nhip, moi nhip mot tieu chi, va KHONG bo luong nao,
   khong doi ma luong nao.

     Cau 1 - khoan chi nay di theo DUONG nao:
       tra nha cung cap qua cong no  -> hoi tiep: ncc | tt
       chi thang tu mot TK cong ty   -> tkct, vao thang, khong hoi them
       hoan lai cho nguoi da ung ra  -> hoi tiep: hu_hd | hu_khd

     Cau 2 - hoa don mua DA NAM TRONG HE chua. Hoi Y HET NHAU o ca hai
     nhanh con lai, nen khai chung mot cho de khong bao gio lech loi.

   VI SAO tkct DUNG O CAU 1 CHU KHONG PHAI CAU 2. Ban dau phien nay xep tkct
   thanh mot the trong cau 2 voi nhan "khong co hoa don mua nao". Codex bat
   duoc tren PR #203 va bat DUNG: `scrChiCongTyTao` co HAI che do theo o
   "Loai chi phi thue" - chi phi hop le thi no goi `hoa_don_cho_tra` roi cho
   TICK hoa don dang no, khong hoa don thi go tay. Nghia la tkct xu ly duoc
   ca to da nam trong he. Dan nhan "khong co hoa don mua nao" cho no la cat
   mat mot nua duong: ai co hoa don trong he ma phai chi tu tai khoan khac
   MB, tra loi that thi bi day sang `ncc` (MB), muon toi dung cho thi phai
   tra loi doi. Bat nguoi ta noi doi voi may de di dung duong la hong nang
   hon cai roi ma minh dinh chua.

   Chuyen that: cai tach `ncc` voi `tkct` KHONG phai la hoa don da vao he
   hay chua, ma la TIEN DI DUONG NAO. `ncc` la dot tra cong no, tien ra tu
   MB (xem ho_so_tt.py dong 62). `tkct` la chi thang tu mot tai khoan cong
   ty tu chon, khong qua cong no Purchasing. Nen no thuoc ve cau 1.

   CAU 2 LA CHO PHAI VIET CAN THAN NHAT. Loi hieu nham da ghi lai tu truoc:
   "co hoa don" o day nghia la hoa don DA NAM TRONG HE ERPNext thanh mot hoa
   don mua con no, chu khong phai la co to hoa don giay trong tay. Uyen cam
   to hoa don VAT that nhung ke toan chua nhap vao he thi van phai di duong
   "chua vao he", vi chinh duong do moi sinh hoa don mua ra. Cau hoi va mo ta
   ben duoi phai noi thang dieu do, dung de nguoi ta suy ra.

   Thoi o cau 2 thi QUAY VE cau 1 chu khong van ra ngoai. Bat nguoi ta bam
   dau cong lai tu dau chi vi lo chon nham nhanh la buoc lui vo ly. */

var HS_LUONG_CONG_NO = [
  { k: 'ncc', icon: '🧾', nhan: 'Đã có, đang nợ trên sổ',
    mo_ta: 'Kế toán đã nhập hoá đơn vào hệ, hàng đã nhập kho, hoá đơn đang nằm ở công nợ nhà cung cấp. Tick các tờ còn nợ rồi chuyển tiền từ tài khoản MB.' },
  /* Luong thu nam, anh Viet giao 21/08/2026. Dat ngay duoi Cong no NCC vi
     hai cai cung la tra tien cho nha cung cap, khac o cho da co hoa don
     hay chua. Than luong nam trong 30-tra-truoc.js. */
  { k: 'tt', icon: '⏩', nhan: 'Chưa có, đây là khoản trả trước',
    mo_ta: 'Trả trước khi chưa có hoá đơn: đơn in ấn, đơn đặt sản xuất có điều khoản cọc. Neo vào đơn mua hàng, hoá đơn về thì tự cấn trừ.' }
];

/* Hai the nay hay bi chon nham, va ten cua chung la nguyen nhan. Tu 04/09/2026
   CA HAI duong deu noi duoc phieu thanh toan noi bo (o duong hoan ung CO hoa
   don thi phieu chi dong vai chung tu, khong dung toi so tien - xem chu thich
   o `hsODongPhieu`). Nen bo hai cau cu "KHONG noi duoc phieu thanh toan noi
   bo o duong nay" va "day la duong DUY NHAT noi duoc phieu thanh toan noi bo
   cua quan ly": ca hai deu da sai su that, ma sai theo huong day nguoi ta
   sang nham duong. */
var HS_LUONG_HOAN_UNG = [
  { k: 'hu_hd', icon: '🧾', nhan: 'Đã có, đang nợ trên sổ',
    mo_ta: 'Kế toán đã nhập hoá đơn vào hệ, hàng đã nhập kho, hoá đơn đang nằm ở công nợ nhà cung cấp. Tick các hoá đơn còn nợ để hoàn lại tiền cho người ứng. Gom được nhiều nhà cung cấp trong một hồ sơ.' },
  { k: 'hu_khd', icon: '🧮', nhan: 'Chưa có',
    mo_ta: 'Gõ tay từng khoản rồi máy tự sinh hoá đơn mua khi giám đốc duyệt. Dùng cho khoản lẻ không hoá đơn, VÀ cho khoản có tờ hoá đơn thật mà kế toán chưa nhập vào hệ.' }
];

/* Cau hoi thu hai hoi y het nhau o ca hai nhanh, nen dung chung mot cho de
   khong bao gio lech loi. `hoiChon` chen `moTa` vao thang HTML (khong qua
   `h()`) nen the <b> o day chay duoc; ba chuoi nay deu la chu cua minh,
   khong phai chu nguoi dung go vao. */
var HS_CAU_HOA_DON = 'Hoá đơn mua đã nằm trong hệ chưa?';
var HS_MO_TA_HOA_DON = 'Hỏi về tờ hoá đơn ĐÃ ĐƯỢC KẾ TOÁN NHẬP VÀO HỆ thành một hoá đơn mua còn nợ. ' +
  'Cầm tờ hoá đơn giấy trong tay mà kế toán chưa nhập thì vẫn chọn "chưa có".';
var HS_CAU_DUONG_TIEN = 'Khoản chi này đi theo đường nào?';

function hsHoiHoaDon(dsMuc) {
  return hoiChon('Lập hồ sơ thanh toán · bước 2',
    '<b>' + HS_CAU_HOA_DON + '</b><br>' + HS_MO_TA_HOA_DON, dsMuc);
}

async function hsChonLoaiMoi() {
  for (;;) {
    var duong = await hoiChon('Lập hồ sơ thanh toán',
      '<b>' + HS_CAU_DUONG_TIEN + '</b><br>Chọn đúng đường thì các bước sau tự bày ra cho hợp.', [
      /* Ma cua cau 1 co y dat khac han nam ma luong (`ncc`, `tt`, `hu_hd`,
         `hu_khd`, `tkct`), tru `tkct` la vao thang nen dung chinh ma luong.
         Dung trung chu `ncc` cho ca nhanh lan luong thi doc code khong biet
         dang noi toi cai nao. */
      { k: 'cong_no', icon: '🏭', nhan: 'Trả cho nhà cung cấp qua công nợ',
        mo_ta: 'Tiền đi từ tài khoản MB tới thẳng bên bán, theo đợt trả công nợ.' },
      { k: 'tkct', icon: '🏦', nhan: 'Chi thẳng từ một tài khoản công ty',
        mo_ta: 'Không qua công nợ Purchasing. Chọn tài khoản chi, rồi tuỳ loại chi phí thuế mà tick hoá đơn đang nợ hoặc gõ tay từng khoản.' },
      { k: 'nguoi_ung', icon: '🙋', nhan: 'Hoàn lại cho người đã ứng tiền ra',
        mo_ta: 'Người trong tiệm đã bỏ tiền túi hoặc tiền tạm ứng mua hộ, giờ công ty trả lại cho họ.' }
    ]);
    if (!duong) return;

    /* Chi tu TK cong ty vao thang, khong hoi cau 2: man cua no da hoi bang
       o "Loai chi phi thue", va chinh o do moi la thu quyet dinh bay bang
       tick hoa don hay bang go tay. Hoi truoc mot lan nua la hoi hai lan
       cung mot chuyen roi con mau thuan duoc voi nhau. */
    if (duong === 'tkct') {
      huDong = []; huGhiChu = ''; huTkChi = ''; huCpThue = ''; huVeSau = 0; huChonHd = {}; huSuaO = -1;
      return go(scrChiCongTyTao);
    }

    var c = await hsHoiHoaDon(
      duong === 'nguoi_ung' ? HS_LUONG_HOAN_UNG : HS_LUONG_CONG_NO);
    /* Thoi o cau 2 la quay lai cau 1, khong van ra ngoai. */
    if (!c) continue;

    if (c === 'tt') { ttReset(); return go(scrTraTruocTao); }
    if (c === 'hu_khd') { huDong = []; huGhiChu = ''; huTamUng = 0; huSuaO = -1; return go(scrHoanUngTao); }
    hsHdTu = '';
    /* `hsPhieuCua` phai xoa cung luc voi `hsTaoChon`, y het ba cho kia trong
       tep nay. Truoc v433 chi cho nay quen xoa: lap ho so hoan ung, noi phieu
       vao mot hoa don, bo giua chung khong luu, lap lai roi tick trung dung
       hoa don do thi phieu cu lang le dinh lai vao. */
    if (c === 'hu_hd') { hsTaoNcc = ''; hsTaoChon = {}; hsPhieuCua = {}; hsGdCua = {}; hsTaoNguoiUng = ''; hsTaoDsUng = null; hsTkHoan = ''; hsTkDs = null; hsTkCua = ''; hsTaoLoai = 'Hoan ung HD'; return go(scrHoSoTTTao); }
    hsTaoNcc = ''; hsTaoChon = {}; hsPhieuCua = {}; hsGdCua = {}; hsTaoLoai = 'NCC';
    return go(scrHoSoTTTao);
  }
}

function huTong() { return huDong.reduce(function (a, x) { return a + Number(x.so_tien || 0); }, 0); }

async function scrHoanUngTao() {
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrHoanUngTao);
  hsoBuoc = 0;
  huMode = 'hu';
  frame('Lập hồ sơ hoàn ứng', '<div class="emp"><div class="e1">⏳</div><div>Đang tải danh sách...</div></div>');
  var dstk;
  try { dstk = await api('vagabond.ho_so_tt.ds_tk_hoan_ung', {}); }
  catch (e) { if (!conMan()) return; frame('Lập hồ sơ hoàn ứng', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  var tkHu = (dstk && dstk.tk) || [];
  /* Chi tu chon khi CHI CO MOT tai khoan. Truoc 28/08/2026 dong nay lay
     `tkHu[0]` tuc la cai dau bang chu cai, ma ACB dung truoc OCB - nghia la
     ho so nao nguoi lap khong de y la mac dinh chay vao ACB. Co hai tai
     khoan tro len thi de trong va bat chon tay. */
  if (!huTkHoan && tkHu.length === 1) huTkHoan = tkHu[0].ma;

  var html = '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
    'Gõ từng khoản đã chi hộ bằng tiền tạm ứng: hàng test không nhập kho, hàng phát sinh, chi phí bảo trì... ' +
    'Nhiều nhà cung cấp nhỏ lẻ gộp chung một hồ sơ được, vì tiền là hoàn lại cho <b>một</b> người.<br>' +
    'Máy chỉ giữ những gì mình gõ. Đến bước <b>giám đốc duyệt</b> mới sinh hoá đơn mua thật, nên hồ sơ bị từ chối giữa chừng không để lại rác trên sổ.</div>';

  /* Anh Viet 22/08/2026: bo han danh sach nha cung cap o day. Khoan hoan
     ung khong hoa don khong thuoc ve nha cung cap nao ca - do la tien nguoi
     ung da bo ra ho o hang chuc cho, gio tra lai vao dung MOT trong hai tai
     khoan ung. Bat chon nha cung cap trong danh sach vai tram dong vua vo
     nghia vua la cho de chon nham nhat man hinh.
     So tai khoan hien ngay canh ten vi hai tai khoan de lan khi chi nhin
     ten ngan hang. */
  html += hsoKhoi('Hoàn ứng về tài khoản nào') + '<div class="card" style="padding:10px 12px">' +
    (tkHu.length
      ? kmHangChip(tkHu.map(function (x) {
          return posChipNut('data-hutk="' + h(x.ma) + '"', h(x.nhan), huTkHoan === x.ma);
        }).join('')) +
        '<div style="font-size:11.5px;color:' + (huTkHoan ? '#98a2b3' : '#b3261e') + ';margin-top:8px;line-height:1.6">' +
        (!huTkHoan
          ? 'Chưa chọn tài khoản nhận tiền. Có nhiều hơn một tài khoản nên máy không tự chọn thay, phải bấm đúng cái cần chuyển.'
          : dstk.doan
          ? '⚠️ Chưa có tài khoản nào gắn vào quỹ tạm ứng ' + '1411' + ', nên hệ thống bày tạm mọi tài khoản công ty. ' +
            'Nhờ Kế toán gắn đúng tài khoản ứng vào 1411 thì danh sách này gọn lại còn đúng tài khoản đang dùng.'
          : 'Tiền hoàn ứng luôn trả về tài khoản đã ứng ra. Chọn đúng tài khoản thì số dư quỹ tạm ứng mới khớp.') +
        '</div>'
      : '<div style="font-size:13px;color:#b45309;line-height:1.6">Chưa khai tài khoản ngân hàng nào. ' +
        'Nhờ Kế toán tạo tài khoản ngân hàng cho quỹ tạm ứng trên Desk trước đã.</div>') +
    '</div>';

  html += '<div class="card" style="padding:12px 14px;background:#fffbeb;border:1.5px solid #fde68a">' +
    '<div style="font-size:11.5px;color:#92400e;font-weight:800">ĐANG LẬP</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px">' +
    '<span id="huSoKhoan" style="font-size:13.5px;color:#374151">' + huDong.length + ' khoản</span>' +
    '<b id="huTongTien" style="font-size:20px;color:#92400e">' + money(huTong()) + ' đ</b></div>' +
    (Number(huTamUng) > 0
      ? '<div style="display:flex;justify-content:space-between;font-size:12.5px;color:#6b7280;margin-top:3px"><span>Trừ đã tạm ứng</span><b style="white-space:nowrap">' + money(huTamUng) + ' đ</b></div>' +
        '<div style="display:flex;justify-content:space-between;font-size:13px;color:#92400e;margin-top:2px"><span><b>Còn lại phải chuyển</b></span><b id="huConLai" style="white-space:nowrap">' + money(huTong() - Number(huTamUng)) + ' đ</b></div>'
      : '') +
    '</div>';

  html += huVeBang();

  /* Mot nut cho moi tai khoan that su co giao dich chi ra. Anh Viet
     22/08/2026 bao thieu cua ACB - truoc day ma nguon chi biet moi OCB. */
  var nutSk = tkHu.map(function (x) {
    return '<button class="btn gh" data-husk="' + h(x.ma) + '" style="flex:2;margin:0">🏦 Lấy từ sao kê ' +
      h(x.ngan_hang || x.ten) + '</button>';
  }).join('');
  html += '<div style="display:flex;gap:8px;margin-bottom:10px;flex-wrap:wrap">' +
    (nutSk || '<button class="btn gh" id="huSepay" style="flex:2;margin:0">🏦 Lấy từ sao kê</button>') +
    '<button class="btn gh" id="huThem" style="flex:1;margin:0">➕ Gõ tay</button>' +
    '</div><div class="card" style="padding:12px;font-size:13px">Đã nhận tiền cấp trước? Sau khi hồ sơ được duyệt, kế toán bấm <b>Cấn tạm ứng</b> để chọn khoản cấp còn dư. Không cần gõ số trừ ở đây.</div>';

  html += '<div class="card" style="padding:12px 14px"><input class="tin" id="huGc" placeholder="Ghi chú cho hồ sơ (không bắt buộc)" value="' + h(huGhiChu) + '"></div>';

  var foot = '<div style="display:flex;gap:8px">' +
    '<button class="btn" id="huLuu" style="flex:2">📤 Lập và gửi kế toán</button>' +
    '<button class="btn gh" id="huNhap" style="flex:1">💾 Lưu nháp</button></div>';
  var b = frame('Lập hồ sơ hoàn ứng', html, { footer: foot });

  Array.prototype.forEach.call(document.querySelectorAll('[data-hutk]'), function (el) {
    el.onclick = function () { huTkHoan = el.getAttribute('data-hutk'); go(scrHoanUngTao, true); };
  });
  huNoiBang(b);
  document.getElementById('huThem').onclick = function () { huThemDongTrong(); };
  var sk0 = document.getElementById('huSepay');
  if (sk0) sk0.onclick = function () { huLaySepay(); };
  Array.prototype.forEach.call(document.querySelectorAll('[data-husk]'), function (el) {
    el.onclick = function () { huLaySepay(el.getAttribute('data-husk')); };
  });


  var luu = async function (guiLuon) {
    var gc = document.getElementById('huGc');
    huGhiChu = gc ? gc.value : '';
    if (!huTkHoan) return baoTin('Chưa chọn tài khoản nhận tiền hoàn ứng.');
    if (!huDong.length) return baoTin('Chưa nhập khoản chi nào.');
    if (Number(huTamUng) > huTong()) return baoTin('Số đã tạm ứng lớn hơn tổng hồ sơ, vui lòng xem lại.');
    busy(true);
    try {
      var kq = await api('vagabond.ho_so_tt.tao_hoan_ung', {
        tk_hoan: huTkHoan, dong: JSON.stringify(huDongGuiDi()), ghi_chu: huGhiChu,
        da_tam_ung: huTamUng || 0, gui_luon: guiLuon ? 1 : 0
      });
      busy(false);
      huDong = []; huGhiChu = ''; huTamUng = 0; huSuaO = -1;
      toast('Đã lập hồ sơ ' + kq.ma + ' · ' + money(kq.tong_tien) + ' đ', 3500);
      go(function () { return scrHoSoTTView(kq.ma); }, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Lập hồ sơ lỗi'); }
  };
  document.getElementById('huLuu').onclick = function () { luu(true); };
  document.getElementById('huNhap').onclick = function () { luu(false); };
}

/* ---------- Lay khoan chi tu sao ke OCB ----------
   Anh Viet 13/08/2026 hoi: "co cach nao goi y nhung hoa don hay NCC can
   hoan ung - co doi chieu voi giao dich SePay cua nguon tien di tu ngan
   hang OCB duoc khong? Boi vi thuc ra tat ca cac loai hoan ung thi deu la
   tra lai tien da ung cho tai khoan OCB cua Uyen?"

   Dung vay, nen nguon dang tin nhat khong phai tri nho ma la sao ke: moi
   khoan da chi deu co mot giao dich mang san ngay, so tien va noi dung.
   Tick tu day thi so tien va ngay khong the go sai, va moi khoan gan dung
   mot giao dich nen so du quy 1411 tu khop. */
var huGdChon = {};

async function huLaySepay(taiKhoan) {
  busy(true);
  var kq;
  var g = { so_ngay: 60 };
  if (taiKhoan) g.tai_khoan = taiKhoan;
  try { kq = await api('vagabond.ho_so_tt.sepay_ocb', g); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không đọc được sao kê', 'Sao kê ngân hàng'); }
  busy(false);
  var tenNh = (kq && kq.ngan_hang) ? ('Sao kê ' + kq.ngan_hang) : 'Sao kê ngân hàng';
  if (kq.loi) return baoTin(kq.loi, tenNh);
  if (!(kq.rows || []).length) {
    return baoTin('Không còn giao dịch chi nào từ tài khoản này trong 60 ngày mà chưa nằm trong hồ sơ nào.', tenNh);
  }
  huGdChon = {};
  go(function () { return scrHuSepay(kq); });
}

/* v1023: phiếu hoàn cọc chưa nối thì lệnh trả khách còn lẫn trong danh sách hoàn ứng. */
function huMoHoanCoc(kq) {
  var ds = kq.hoan_coc_cho.phieu;
  function mo(ma) { kq.doc_lai = 1; hcMo = ma; go(scrPhieuHoanCoc); }
  if (ds.length === 1) return mo(ds[0].name);
  sheet('Phiếu hoàn cọc chưa nối sao kê', ds.map(function (x) {
    return { value: x.name, label: x.ten_khach + ' · ' + money(x.so_tien) + ' đ', phu: x.name + ' · ' + x.nhan_tt };
  }), '', function (it) { mo(it.value); }, 'tim');
}

async function scrHuSepay(kq) {
  if (kq.doc_lai) {
    /* Vừa mở phiếu hoàn cọc rồi quay lại: đọc lại, lệnh đã nối phải biến mất. */
    frame('Sao kê quỹ tạm ứng', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc lại sao kê...</div></div>');
    var conMan = vgbManNay(scrHuSepay), moi;
    try { moi = await api('vagabond.ho_so_tt.sepay_ocb', { so_ngay: 60, tai_khoan: kq.tai_khoan }); }
    catch (e) {
      if (conMan()) frame('Sao kê quỹ tạm ứng', '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div></div>');
      return;
    }
    if (!conMan()) return;
    delete kq.doc_lai;
    Object.assign(kq, moi);
  }
  var rows = kq.rows || [];
  var chon = rows.filter(function (r) { return huGdChon[r.ma_giao_dich]; });
  var tong = chon.reduce(function (a, r) { return a + Number(r.so_tien || 0); }, 0);

  var html = '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">'
    + 'Đây là các khoản <b>đã chi ra</b> từ tài khoản ' + h((kq.ngan_hang || 'tạm ứng') + (kq.so_tk ? ' · ' + kq.so_tk : '')) + ' mà chưa nằm trong hồ sơ nào. '
    + 'Tick khoản nào thì máy lấy sẵn ngày, số tiền và mã giao dịch, mình chỉ cần bổ sung nội dung và số hoá đơn nếu có.</div>';

  var hcCho = kq.hoan_coc_cho || { so: 0, phieu: [] };
  if (hcCho.so) {
    html += '<div class="card" style="padding:12px 14px;background:#fef2f2;border:1px solid #fecaca">'
      + '<div style="font-size:13.5px;color:#991b1b;line-height:1.5"><b>' + hcCho.so + ' phiếu hoàn cọc chưa nối sao kê.</b> '
      + (hcCho.phieu.length ? 'Nối trước để không hoàn ứng nhầm.' : 'Đừng chọn khoản trả lại khách, nhờ kế toán nối trước.') + '</div>'
      + (hcCho.phieu.length ? '<button class="btn gh" id="huHoanCoc" style="margin:9px 0 0;min-height:48px">Mở phiếu hoàn cọc</button>' : '') + '</div>';
  }

  html += '<div class="card" style="padding:12px 14px;background:#fffbeb;border:1.5px solid #fde68a">'
    + '<div style="font-size:11.5px;color:#92400e;font-weight:800">ĐANG CHỌN</div>'
    + '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px">'
    + '<span style="font-size:13.5px;color:#374151">' + chon.length + ' / ' + rows.length + ' giao dịch</span>'
    + '<b style="font-size:20px;color:#92400e">' + money(tong) + ' đ</b></div></div>';

  html += '<div class="sec">Giao dịch chi ra từ quỹ tạm ứng · bấm để chọn</div><div class="card">';
  rows.forEach(function (r) {
    var da = !!huGdChon[r.ma_giao_dich];
    html += '<div class="hub' + (da ? ' chon' : '') + '" data-hugd="' + h(r.ma_giao_dich) + '">'
      + '<input type="checkbox" class="tik" data-hugdtick="' + h(r.ma_giao_dich) + '"' + (da ? ' checked' : '') + '>'
      + '<div class="ht"><div class="h1">' + h(r.noi_dung || '(không có nội dung)') + '</div>'
      + '<div class="h2">' + hsNgayVn(r.ngay) + ' · ' + h(r.ma_giao_dich) + '</div></div>'
      + '<b style="white-space:nowrap">' + money(r.so_tien) + ' đ</b></div>';
  });
  html += '</div>';

  var foot = '<div style="display:flex;gap:8px">'
    + '<button class="btn" id="huGdXong" style="flex:2">➕ Đưa ' + chon.length + ' khoản vào hồ sơ</button>'
    + '<button class="btn gh" id="huGdVe" style="flex:1">← Quay lại</button></div>';
  var b = frame('Sao kê quỹ tạm ứng', html, { footer: foot });

  b.addEventListener('click', function (e) {
    var r = e.target.closest('[data-hugd]'); if (!r) return;
    if (e.target.closest('[data-hugdtick]')) e.preventDefault();
    var ma = r.getAttribute('data-hugd');
    if (huGdChon[ma]) delete huGdChon[ma]; else huGdChon[ma] = 1;
    go(function () { return scrHuSepay(kq); }, true);
  });
  var nutHc = document.getElementById('huHoanCoc');
  if (nutHc) nutHc.onclick = function () { huMoHoanCoc(kq); };
  document.getElementById('huGdVe').onclick = function () { go(scrHoanUngTao); };
  document.getElementById('huGdXong').onclick = function () {
    var them = rows.filter(function (r) { return huGdChon[r.ma_giao_dich]; });
    if (!them.length) return baoTin('Chưa tick giao dịch nào.', 'Sao kê quỹ tạm ứng');
    them.forEach(function (r) {
      // Da co khoan nao mang dung ma giao dich nay thi khong them lan hai.
      if (huDong.some(function (x) { return x.ma_giao_dich === r.ma_giao_dich; })) return;
      huDong.push({
        ngay_hd: r.ngay, so_hd_ncc: '', noi_dung: r.noi_dung || '',
        ben_ban: '', loai_chi: '', co_vat: 0,
        so_tien: r.so_tien, ma_giao_dich: r.ma_giao_dich, ghi_chu: ''
      });
    });
    toast('Đã thêm ' + them.length + ' khoản, bấm từng dòng để bổ sung nội dung', 4000);
    go(scrHoanUngTao);
  };
}

/* Sua mot khoan chi. Dung prompt noi tiep nhau chu khong dung bieu mau:
   tren dien thoai ban phim tu bat len tung o mot, go nhanh hon la cuon
   qua lai giua sau o input. i = -1 nghia la them moi. */
/* huSuaDong (chuoi bay tam hop thoai noi duoi nhau) da bo ngay 24/08/2026.

   Thay bang sua thang tren dong - xem huODong va huNoiBang. Ly do anh Viet
   dua ra: *"Cach nhap lieu bang form roi ben duoi dang lam Ke toan mat thoi
   gian"*. Con mot ly do nua thay tu ban cu: bam Huy o hop thoai thu bay la
   mat sach sau buoc truoc do, khong luu lai duoc gi. */


/* ---------- Luong 4: chi thang tu tai khoan cong ty ----------
   Anh Viet 17/08/2026: "thieu luong chi tien truc tiep tu tai khoan cong ty
   cho cac chi phi khong qua bo phan Mua hang. User dang phai dung tam luong
   Hoan ung khong hoa don de ghi nhan" - sai ban chat dong tien.

   Khac ba luong kia o ba cho: tien di tu tai khoan ngan hang cua CONG TY chu
   khong phai quy tam ung; khong sinh hoa don mua nao ca ma ghi thang Journal
   Entry theo dinh khoan ke toan tu chon; va bat buoc phan loai chi phi thue
   ngay luc lap de cuoi nam loc ra khoan khong duoc tru khi quyet toan TNDN. */

/* ---------- Chon tai khoan so cai: BAY CA DANH MUC, khong bat go truoc ----

   Anh Viet 06/09/2026: *"cho chon tk no tai sao lai bat go tay? Phai chon
   duoc tu danh muc tai khoan da cau hinh chu nhi?"*. Dung.

   Ban cu bat go mot tu khoa TRUOC roi moi tra ve toi da 40 dong khop. Ba cai
   sai o do: nguoi ta phai doan chu de go trong khi chua duoc nhin thay gi;
   go sai mot chu la man bao "khong thay tai khoan nao khop" roi tra ve tay
   khong; va cai chot 40 dong thi lang le, go tu chung chung la mat nhung
   dong phia sau ma khong bao gi.

   Nay tai HET danh muc mot lan roi bay vao o chon co san bo loc. He thong
   tai khoan la bang co han (hom nay 158 dong), tai het la an toan. Giu lai
   trong `huTkDs` vi man nay hoi tai khoan cho TUNG dong, tai lai moi dong
   la phi.

   Dung `hoiChon` chu khong dung `sheet`: `hoiChon` tu ve o tim khi danh sach
   dai (nguong VGB_NGUONG_TIM), bo loc cua no di qua `mvKhongDau` ca hai phia
   nen go khong dau van ra, va no tra ve null khi nguoi ta bam Thoi - `sheet`
   khong goi lai gi ca khi dong, de treo loi hua mai mai. */
var huTkDs = null;

async function huTaiDanhMucTk() {
  if (huTkDs) return huTkDs;
  /* gioi_han: 0 la LAY HET, xem chu thich o `ds_tai_khoan`. */
  var kq = await api('vagabond.ho_so_tt.ds_tai_khoan', { tu_khoa: '', gioi_han: 0 });
  huTkDs = (kq && kq.tk) || [];
  return huTkDs;
}

async function huChonTaiKhoan(tieu_de, dang_chon) {
  var ds;
  busy(true);
  try { ds = await huTaiDanhMucTk(); }
  catch (e) { busy(false); baoTin((e && e.message) || 'Không tra được hệ thống tài khoản'); return null; }
  busy(false);
  if (!ds.length) {
    baoTin('Chưa có tài khoản sổ cái nào đang dùng. Nhờ Kế toán mở Hệ thống tài khoản trên Desk kiểm lại, ' +
      'hoặc bỏ đánh dấu Ngưng dùng cho các tài khoản cần khai.');
    return null;
  }
  var c = await hoiChon(tieu_de,
    ds.length + ' tài khoản đang dùng. Gõ số hiệu hoặc tên để lọc nhanh, ví dụ 6277 hoặc chi phi dich vu.',
    ds.map(function (a) {
      return { k: a.ma, icon: '🔢', nhan: a.ma, mo_ta: a.ten + (a.loai ? ' · ' + a.loai : '') };
    }), dang_chon || '');
  if (c === null) return null;
  return c || '';
}

async function huChonTep() {
  return new Promise(function (res) {
    var inp = document.createElement('input');
    inp.type = 'file';
    inp.accept = 'image/*,application/pdf';
    inp.onchange = function () { res(inp.files && inp.files[0] ? inp.files[0] : null); };
    inp.click();
  });
}

async function huUpTep(f) {
  /* Rieng tep chung tu thi de PRIVATE: ho so thanh toan la giay to tien bac,
     khong de link ai co cung mo duoc nhu anh mon. Gan vao ho so xong thi ai
     doc duoc ho so moi xem duoc tep. */
  function ban() {
    var fd = new FormData();
    fd.append('file', f, f.name);
    fd.append('is_private', '1');
    fd.append('folder', 'Home');
    return fetch('/api/method/upload_file', {
      method: 'POST', credentials: 'same-origin', cache: 'no-store',
      headers: { 'X-Frappe-CSRF-Token': csrfTok() }, body: fd
    });
  }
  var r = await ban();
  if (r.status === 400 || r.status === 403) { if (await refreshCsrf()) r = await ban(); }
  var j = {};
  try { j = await r.json(); } catch (e) { }
  if (!r.ok || !j.message || !j.message.file_url) throw new Error('máy chủ không nhận tệp (mã ' + r.status + ')');
  if (/\.pdf$/i.test(f.name)) return await api('vagabond.ho_so_bo_sung.nen_tep', { tep: j.message.name });
  return { ma: j.message.name, ten: j.message.file_name || f.name, url: j.message.file_url };
}

async function scrChiCongTyTao() {
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrChiCongTyTao);
  hsoBuoc = 0;
  huMode = 'tkct';
  frame('Chi từ TK công ty', '<div class="emp"><div class="e1">⏳</div><div>Đang tải danh sách...</div></div>');
  var hopLe = huCpThue === 'Chi phi hop le';
  var dsn, dstk, hd = { rows: [], tong: 0 };
  try {
    /* Không truyền `tu_khoa` nữa. Trước đây gõ vào ô tìm là vẽ lại cả màn
       hình để lọc, nên trên điện thoại bàn phím tụt xuống sau mỗi lần gõ.
       Nay việc tìm nằm gọn trong tấm trượt và tự hỏi máy chủ khi bấm
       Enter, màn hình đứng yên. */
    dsn = await api(hopLe ? 'vagabond.ho_so_tt.ds_ncc_con_no' : 'vagabond.ho_so_tt.ds_nguoi_ung', {});
    if (!conMan()) return;
    dstk = await api('vagabond.ho_so_tt.ds_tk_cong_ty', {});
    if (!conMan()) return;
    if (hopLe && huNguoi) {
      try { hd = await api('vagabond.ho_so_tt.hoa_don_cho_tra', { ncc: huNguoi, so_ngay: 365 }); } catch (e2) { }
    }
  } catch (e) {
    if (!conMan()) return;
    frame('Chi từ TK công ty', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>');
    return;
  }
  if (!conMan()) return;
  var ncc = dsn.ncc || [];
  var tk = (dstk && dstk.tk) || [];
  if (!huTkChi && tk.length) huTkChi = tk[0].ma;
  /* Bên đang chọn: tra danh sách, rồi hồ sơ đã giữ lúc chọn, rồi mới hỏi
     máy chủ theo đúng mã (mở lại bản nháp, hay người vừa tạo mới). Không
     ra thì bày trạng thái rõ và chặn gửi, chứ không nói "chưa chọn" trong
     khi vẫn cầm mã. Codex P1 trên #217. */
  huBenLoi = '';
  var benDangChon = vgbBenDaChon('hu_ben', huNguoi, ncc);
  if (huNguoi && !benDangChon) {
    try { benDangChon = await vgbTraBenTheoMa('hu_ben', huNguoi); }
    catch (e4) { benDangChon = null; huBenLoi = 'Chưa tra được tên của mã ' + huNguoi + ' (' + h((e4 && e4.message) || 'mất mạng') + '). Chạm để chọn lại.'; }
    if (!conMan()) return;
    if (!benDangChon && !huBenLoi) huBenLoi = 'Mã ' + huNguoi + ' không còn trong danh mục. Chạm để chọn lại.';
  }
  if (benDangChon && benDangChon.disabled) huBenLoi = (benDangChon.ten || huNguoi) + ' đang bị vô hiệu hoá trong danh mục. Chạm để chọn bên khác.';
  var rows = hd.rows || [];
  var tongChon = rows.reduce(function (a, r) { return a + (huChonHd[r.hoa_don] ? Number(huChonHd[r.hoa_don]) : 0); }, 0);

  var html = '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
    'Chi trả trực tiếp từ tài khoản công ty cho chi phí phát sinh, <b>không qua Purchasing</b>.<br>' +
    'Chọn <b>Loại chi phí thuế</b> trước, màn hình bên dưới tự đổi theo: có hoá đơn GTGT thì tick hoá đơn đang nợ, không hoá đơn thì gõ tay và đính kèm chứng từ.</div>';

  if (!tk.length) {
    html += '<div class="card" style="padding:12px 14px;background:#fef2f2;border:1.5px solid #fecaca;font-size:13px;color:#991b1b">' +
      '⚠️ Chưa có tài khoản ngân hàng nào của công ty gắn tài khoản sổ cái. Vui lòng mở Bank Account bên Next điền ô Account.</div>';
  }

  html += hsoKhoi('Tiền đi ra từ tài khoản nào') + '<div class="card" style="padding:10px 12px">' +
    kmHangChip(tk.map(function (x) {
      return posChipNut('data-hutk="' + h(x.ma) + '"', h(x.ten) + (x.so_tk ? ' · ' + h(x.so_tk) : ''), huTkChi === x.ma);
    }).join('')) + '</div>';

  html += hsoKhoi('Loại chi phí thuế · bắt buộc') + '<div class="card" style="padding:10px 12px">' +
    kmHangChip(
      posChipNut('data-hucp="Chi phi hop le"', '✅ Hợp lệ (có hoá đơn GTGT tên Vagabond)', huCpThue === 'Chi phi hop le') +
      posChipNut('data-hucp="vesau"', '🧾 Hoá đơn đến sau (chi trước)', !!huVeSau) +
      posChipNut('data-hucp="Chi phi khong hop le"', '🚫 Không hợp lệ tính thuế', huCpThue === 'Chi phi khong hop le' && !huVeSau)
    ) +
    '<div style="font-size:12px;color:#6b7280;margin-top:7px;line-height:1.5">Chọn sai chỗ này thì cuối năm quyết toán thuế TNDN phải mở lại từng chứng từ.</div>' +
    '</div>';

  if (!huCpThue) {
    html += '<div class="emp" style="padding:26px 14px"><div class="e1">👆</div><div>Chọn loại chi phí thuế để hệ thống bày tiếp phần nhập liệu.</div></div>';
    var b0 = frame('Chi từ TK công ty', html);
    Array.prototype.forEach.call(document.querySelectorAll('[data-hutk]'), function (el) {
      el.onclick = function () { huTkChi = el.getAttribute('data-hutk'); go(scrChiCongTyTao, true); };
    });
    Array.prototype.forEach.call(document.querySelectorAll('[data-hucp]'), function (el) {
      el.onclick = function () { huChonCp(el.getAttribute('data-hucp')); };
    });
    return;
  }

  /* MỘT thẻ thu gọn cho cả hai nhánh thuế. Trước 06/09/2026 chỗ này bày
     nguyên `ncc.slice(0, 40)` thành bảng chip dài hết màn hình - đúng cái
     ảnh anh Việt gửi kèm #196 - và nhà thứ 41 trở đi thì nhánh hợp lệ
     không có đường nào chạm tới. Nay danh sách nằm trong tấm trượt, mở ra
     mới thấy, và tìm được cả phần ngoài danh sách đã tải. */
  var nhanNguoi = hopLe ? 'Trả cho nhà cung cấp nào' : 'Trả cho ai';
  html += hsoKhoi(nhanNguoi) +
    hsTheBenNhan('huMoBen', hopLe ? '🏭' : '🧑',
      benDangChon ? (benDangChon.ten || benDangChon.ncc)
        : (huNguoi ? ('Mã ' + huNguoi) : (hopLe ? 'Chạm để chọn nhà cung cấp' : 'Chạm để chọn người nhận tiền')),
      huBenLoi ? huBenLoi
        : benDangChon
        ? hsPhuMa(benDangChon.ncc, benDangChon.ten, hopLe
            ? (benDangChon.so_hd ? benDangChon.so_hd + ' hoá đơn còn nợ · ' + money(benDangChon.tien) + ' đ' : 'Không còn hoá đơn nào đang nợ')
            : (benDangChon.hay_dung ? 'Đã từng đứng tên hồ sơ hoàn ứng' : 'Bên nhận tiền của khoản chi này'))
        : (hopLe ? 'Chưa chọn nhà nào' : 'Chưa chọn ai'),
      !!benDangChon) +
    (huNguoi ? '' :
      '<div style="font-size:12px;color:#b3261e;margin:-4px 0 10px;line-height:1.6">' +
      (hopLe
        ? 'Chưa chọn nhà cung cấp nên chưa bày được hoá đơn đang nợ.'
        : 'Chưa chọn ai. Đây là bên sẽ nhận tiền, không phải người lập hồ sơ.') +
      '</div>');

  html += '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
    '<div style="font-size:11.5px;color:#0f766e;font-weight:800">ĐANG LẬP</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px">' +
    '<span style="font-size:13.5px;color:#374151">' + (hopLe ? (Object.keys(huChonHd).length + ' hoá đơn') : (huDong.length + ' khoản')) + '</span>' +
    '<b id="huTongChon" style="font-size:20px;color:#0f766e">' + money(hopLe ? tongChon : huTong()) + ' đ</b></div></div>';

  if (hopLe) {
    /* Tick hoa don GTGT dang no - dung API va cach bay giong het luong cong
       no NCC, ke toan khong phai hoc lai man moi. Khong can dinh kem file vi
       chung tu goc da nam san trong he thong theo hoa don. */
    html += hsoKhoi('Chứng từ tham chiếu · hoá đơn đang nợ') + '<div class="card" style="padding:0;overflow-x:auto">'
      + '<table style="width:100%;border-collapse:collapse;font-size:12.5px;min-width:520px">'
      + '<tr style="background:#f8fafc;color:#6b7280;font-size:11.5px;text-align:left">'
      + '<th style="padding:8px 10px;font-weight:700"></th>'
      + '<th style="padding:8px 10px;font-weight:700">Hoá đơn</th>'
      + '<th style="padding:8px 10px;font-weight:700">Hạn trả</th>'
      + '<th style="padding:8px 10px;font-weight:700;text-align:right">Còn nợ</th></tr>';
    if (!rows.length) {
      html += '<tr><td colspan="4" style="padding:24px;text-align:center;color:#6b7280">'
        + (huNguoi ? 'Nhà cung cấp này không còn hoá đơn nào đang nợ.' : 'Chọn nhà cung cấp ở trên.') + '</td></tr>';
    }
    rows.forEach(function (r) {
      var on = !!huChonHd[r.hoa_don];
      var max = Number(r.co_the_chi == null ? r.con_no : r.co_the_chi);
      var soChi = on ? Number(huChonHd[r.hoa_don]) : 0;
      var lech = on && soChi !== max;
      html += '<tr data-huhd="' + h(r.hoa_don) + '" style="border-top:1px solid #eef2f5;cursor:pointer;background:' + (on ? '#E4F9FD' : '#fff') + '">'
        + '<td style="padding:9px 10px"><input type="checkbox" class="tik" data-huhdtick="' + h(r.hoa_don) + '"' + (on ? ' checked' : '') + '></td>'
        + '<td style="padding:9px 10px">' + h(r.so_hd_ncc || r.hoa_don)
        + '<br><span style="color:#6b7280;font-size:11.5px">' + h(r.hoa_don) + '</span>' + hsONutBanTheHien(r.hoa_don) + '</td>'
        + '<td style="padding:9px 10px;white-space:nowrap;color:' + (r.tre_ngay > 0 ? '#b91c1c' : '#6b7280') + '">'
        + (hsNgayVn(r.han_tra) || '-') + (r.tre_ngay > 0 ? '<br>trễ ' + r.tre_ngay + ' ngày' : '') + '</td>'
        + '<td style="padding:9px 10px;text-align:right;white-space:nowrap;font-weight:700">' + money(r.con_no) +
        (max !== Number(r.con_no) ? '<div style="color:#0B7C93">Có thể chi ' + money(max) + '</div>' : '') +
        (r.dang_giu ? '<div>APP khác giữ ' + money(r.dang_giu) + '</div>' : '') +
        (on ? '<div class="otd' + (lech ? ' lech' : '') + '"><span class="lb">Chi đợt này</span><div class="ow"><input class="tien" type="text" inputmode="numeric" data-hucttien="' + h(r.hoa_don) + '" value="' + money(soChi) + '"><span class="dv">đ</span></div>' +
          '<div class="gy"><span data-huhet="' + h(r.hoa_don) + '">Chi hết ' + money(max) + ' đ</span>' +
          '<span data-hulech="' + h(r.hoa_don) + '" style="border:0;color:#b45309;padding-left:2px' + (lech ? '' : ';display:none') + '">' +
          (lech ? 'Lệch ' + money(Math.abs(max - soChi)) + ' đ' : '') + '</span></div></div>' : '') + '</td></tr>';
    });
    html += '</table></div>';
  } else {
    html += huVeBang();
    html += '<div style="display:flex;gap:8px;margin-bottom:10px">' +
      '<button class="btn gh" id="huThem" style="flex:1;margin:0">➕ Gõ tay khoản chi</button></div>';
    /* Anh Viet 24/08/2026: *"Khong dung mot o dinh kem tong o cuoi phieu
       nua. Di chuyen chuc nang dinh kem vao TUNG DONG HANG (tung khoan
       chi)."* O tong cu nam o day: mot ho so ba khoan dien nuoc bao tri
       chi khai duoc mot loai chung tu, ba tep nam chung mot ro khong biet
       to nao cua khoan nao. Nay moi dong tu mang loai chung tu va tep cua
       no, hien bang hinh thu nho ngay tren dong nhu man Hoan ung. */
    html += huVeSau
      ? '<div class="card" style="padding:11px 13px;background:#fffbeb;border:1.5px solid #fcd34d;' +
        'font-size:12.5px;color:#92400e;line-height:1.6"><b>Hoá đơn đến sau.</b> Khoản chi ghi thẳng vào chi phí ngay khi chuyển tiền. ' +
        'Hoá đơn về thì kế toán bấm <b>Nối hóa đơn đến sau</b> trên hồ sơ, hoặc trên tờ hoá đơn mua bên Next. ' +
        'Nối đủ hoá đơn cho mọi khoản thì hồ sơ tự chuyển sang <b>Hợp lệ tính thuế</b>. ' +
        'Tờ hoá đơn đã nối chỉ là chứng từ, không ghi sổ lần nữa.</div>'
      : '<div class="card" style="padding:11px 13px;background:#f0fdfa;border:1.5px solid #99f6e4;' +
        'font-size:12.5px;color:#0f766e;line-height:1.6">Chi không hoá đơn thì <b>mỗi khoản phải tự mang chứng từ của nó</b>. ' +
        'Bấm ô <b>Loại chứng từ</b> rồi ô <b>Chứng từ</b> ngay trên dòng để đính kèm.</div>';
  }

  if (hopLe && huNguoi && hsCoQuyenCanCoc()) html += '<button class="btn gh" id="huCanCoc">' + (hsCocLan ? 'Kiểm kết quả lần cấn trước' : 'Cấn cọc đã chi vào hóa đơn đã chọn') + '</button>';
  if (hopLe && huNguoi && !hsCoQuyenCanCoc()) html += '<p id="huCanCocNhac" style="font-size:13px;color:#64748b">Cấn cọc do kế toán thực hiện</p>';
  html += '<div class="card" style="padding:12px 14px"><input class="tin" id="huGc" placeholder="Ghi chú cho hồ sơ (không bắt buộc)" value="' + h(huGhiChu) + '"></div>';

  var foot = '<div style="display:flex;gap:8px">' +
    '<button class="btn" id="huLuu" style="flex:2">📤 Lập và gửi kế toán</button>' +
    '<button class="btn gh" id="huNhap" style="flex:1">💾 Lưu nháp</button></div>';
  var b = frame('Chi từ TK công ty', html, { footer: foot });

  /* Chạm thẻ mới mở tấm trượt. Bấm Thôi thì không gọi `chon` nên khoản
     chi, số tiền, hoá đơn đang tick và ghi chú còn nguyên - màn hình không
     hề vẽ lại. Chỉ khi ĐỔI sang bên khác mới xoá tick hoá đơn, vì hoá đơn
     là của nhà cũ, để nguyên là ghép nhầm nợ sang bên mới. Chọn lại đúng
     bên đang chọn thì không xoá gì cả. */
  var moBen = document.getElementById('huMoBen');
  if (moBen) moBen.onclick = function () {
    var doi = function (ma, hoSo) {
      if (!ma) return;
      if (ma === huNguoi) {
        /* Chọn lại đúng bên đang chọn: bình thường thì thôi, giữ nguyên
           tick hoá đơn. Nhưng thẻ đang báo "chưa tra được tên" (mạng rớt
           lúc mở lại bản nháp) thì đây chính là cách người ta gỡ lỗi, phải
           nhận hồ sơ vừa chọn và vẽ lại. Codex P2 trên #221. */
        if (vgbChonLaiGoLoi('hu_ben', ma, hoSo, huBenLoi)) go(scrChiCongTyTao, true);
        return;
      }
      huNguoi = ma;
      vgbGiuChon('hu_ben', ma, hoSo);
      huChonHd = {};
      go(scrChiCongTyTao, true);
    };
    if (hopLe) {
      hsMoChonBenNhan({
        tieu_de: 'Chọn nhà cung cấp',
        goi_y: '🔎 Gõ tên nhà cung cấp',
        dang_chon: huNguoi,
        ds: ncc.map(function (x) {
          return { ncc: x.ncc, ten: x.ten, hay_dung: 0,
            phu: x.so_hd ? (x.so_hd + ' hoá đơn còn nợ · ' + money(x.tien) + ' đ' +
              (x.qua_han ? ' · ⚠️ quá hạn ' + money(x.qua_han) + ' đ' : '')) : '' };
        }),
        tao_moi: coQuyenMua(),
        mo_ta_tao: 'Bảo hiểm xã hội, điện, nước, bên cho thuê nhà đều phải có hồ sơ nhà cung cấp mới lập được phiếu chi.',
        trong: 'Không nhà cung cấp nào đang còn nợ. Nhánh này chỉ bày nhà còn hoá đơn chưa trả.',
        chon: doi,
        tao_xong: doi
      });
    } else {
      hsMoChonNguoiNhan(ncc, huNguoi, doi);
    }
  };
  Array.prototype.forEach.call(document.querySelectorAll('[data-hutk]'), function (el) {
    el.onclick = function () { huTkChi = el.getAttribute('data-hutk'); go(scrChiCongTyTao, true); };
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-hucp]'), function (el) {
    el.onclick = function () { huChonCp(el.getAttribute('data-hucp')); };
  });
  var coc = document.getElementById('huCanCoc');
  if (coc) coc.onclick = function () {
    var xong = function () { huChonHd = {}; go(scrChiCongTyTao, true); };
    if (hsCocLan) return hsThuLaiCanCoc(xong);
    hsMoCanCoc(huNguoi, Object.keys(huChonHd).map(function (ma) {
      return { hoa_don: ma, so_tien: huChonHd[ma] };
    }), xong);
  };
  var huCapNhatTongChon = function () {
    var tong = Object.keys(huChonHd).reduce(function (a, ma) { return a + Number(huChonHd[ma] || 0); }, 0);
    var el = document.getElementById('huTongChon'); if (el) el.textContent = money(tong) + ' đ';
  };
  var huBayLech = function (n, tien, max) {
    var o = n.closest('.otd'), lech = tien !== max;
    if (o) o.className = 'otd' + (lech ? ' lech' : '');
    var r = n.closest('[data-huhd]'), canh = r && r.querySelector('[data-hulech]');
    if (canh) {
      canh.textContent = lech ? 'Lệch ' + money(Math.abs(max - tien)) + ' đ' : '';
      canh.style.display = lech ? 'flex' : 'none';
    }
  };
  var huSuaTienDot = function (n, ketThuc) {
    var ma = n.getAttribute('data-hucttien');
    var hd = rows.filter(function (r) { return r.hoa_don === ma; })[0]; if (!hd || !huChonHd[ma]) return;
    var cu = Number(huChonHd[ma]), max = Number(hd.co_the_chi == null ? hd.con_no : hd.co_the_chi);
    tienGo(n);
    var tien = soTien(n.value);
    if (!tien) {
      if (!ketThuc) return;
      delete huChonHd[ma];
      var gc0 = document.getElementById('huGc'); if (gc0) huGhiChu = gc0.value;
      return go(scrChiCongTyTao, true);
    }
    if (!Number.isFinite(tien) || tien <= 0 || tien > max) {
      huBayLech(n, tien, max);
      if (!ketThuc) return;
      n.value = money(cu); huBayLech(n, cu, max);
      return baoTin('Số tiền phải lớn hơn 0 và không vượt phần còn được đề nghị.');
    }
    huChonHd[ma] = tien;
    huBayLech(n, tien, max); huCapNhatTongChon();
  };
  b.addEventListener('input', function (e) {
    var n = e.target.closest('[data-hucttien]'); if (n) huSuaTienDot(n, false);
  });
  b.addEventListener('change', function (e) {
    var n = e.target.closest('[data-hucttien]'); if (n) huSuaTienDot(n, true);
  });
  Array.prototype.forEach.call(b.querySelectorAll('[data-hucttien]'), function (el) {
    el.onfocus = function () { el.select(); };
  });
  huNoiBang(b);
  b.addEventListener('click', function (e) {
    var tepHd = e.target.closest('[data-hsbth]');
    if (tepHd) { e.stopPropagation(); return hsTaiBanTheHien(tepHd.getAttribute('data-hsbth')); }
    var het = e.target.closest('[data-huhet]');
    if (het) {
      e.stopPropagation(); e.preventDefault();
      var maHet = het.getAttribute('data-huhet');
      var hdHet = rows.filter(function (x) { return x.hoa_don === maHet; })[0];
      if (!hdHet || !huChonHd[maHet]) return;
      var maxHet = Number(hdHet.co_the_chi == null ? hdHet.con_no : hdHet.co_the_chi);
      huChonHd[maHet] = maxHet;
      var hangHet = het.closest('[data-huhd]'), oHet = hangHet && hangHet.querySelector('[data-hucttien]');
      if (oHet) { oHet.value = money(maxHet); huBayLech(oHet, maxHet, maxHet); }
      return huCapNhatTongChon();
    }
    var r2 = e.target.closest('[data-huhd]');
    if (r2) {
      var ma = r2.getAttribute('data-huhd');
      /* .otd bọc nhãn, viền ô, đơn vị và cảnh báo lệch. Chạm bất kỳ vùng
         nào trong khối nhập tiền đều không phải ý định bỏ chọn hoá đơn. */
      if (e.target.closest('.otd')) return;
      if (e.target.closest('[data-huhdtick]')) e.preventDefault();
      if (huChonHd[ma]) delete huChonHd[ma]; else {
        var hdChon = rows.filter(function (x) { return x.hoa_don === ma; })[0];
        huChonHd[ma] = Number(hdChon.co_the_chi == null ? hdChon.con_no : hdChon.co_the_chi);
      }
      return go(scrChiCongTyTao, true);
    }
  });
  var nt = document.getElementById('huThem');
  if (nt) nt.onclick = function () { huThemDongTrong(); };

  var luu = async function (guiLuon) {
    var gc = document.getElementById('huGc');
    huGhiChu = gc ? gc.value : '';
    if (!huTkChi) return baoTin('Chưa chọn tài khoản ngân hàng của công ty để chi.');
    if (!huCpThue) return baoTin('Chưa chọn loại chi phí thuế.');
    if (!huNguoi) return baoTin('Chưa chọn bên nhận tiền.');
    if (huBenLoi) return baoTin(huBenLoi, 'Bên nhận tiền chưa rõ');
    busy(true);
    try {
      var kq;
      if (hopLe) {
        var ds = Object.keys(huChonHd).map(function (ma) { return { hoa_don: ma, so_tien: huChonHd[ma] }; });
        if (!ds.length) { busy(false); return baoTin('Chưa tick hoá đơn nào.'); }
        kq = await api('vagabond.ho_so_tt.tao', {
          ncc: huNguoi, hoa_don: JSON.stringify(ds), ghi_chu: huGhiChu,
          gui_luon: guiLuon ? 1 : 0, loai: 'TK cong ty',
          tk_chi: huTkChi, loai_cp_thue: huCpThue
        });
      } else {
        if (!huDong.length) { busy(false); return baoTin('Chưa nhập khoản chi nào.'); }
        /* v551 (chi Dung 01/10/2026): khoan hoa don den sau ghi phieu chi
           tra truoc NCC (No 331), tai khoan chi phi di theo to hoa don khi
           ve. Khong bat chon tai khoan No cho khoan do. */
        var thieu = huDong.filter(function (x) { return !x.tk_no && !(huLaTkct() && x.cho_hoa_don && huNguoi); });
        if (thieu.length) { busy(false); return baoTin('Còn ' + thieu.length + ' khoản chưa chọn tài khoản Nợ.'); }
        /* Chung tu nam o TUNG DONG tu 24/08/2026, khong con o tong nua.
           Chan ngay tren man cho no noi ro khoan nao thieu, thay vi de may
           chu tra ve mot cuc loi sau khi da bam Luu. */
        /* v526: khoan "Hoa don den sau" thi chung tu la to hoa don noi vao
           sau, luc lap chua co gi de dinh (may chu cung cho qua). */
        var chuaCt = huDong.filter(function (x) {
          if (huLaTkct() && x.cho_hoa_don && !(x.tep || []).length) return false;
          return !(x.tep || []).length || !(x.loai_chung_tu || '').trim();
        });
        if (chuaCt.length) {
          busy(false);
          return baoTin('Còn ' + chuaCt.length + ' khoản chưa đủ chứng từ:\n\n' +
            chuaCt.map(function (x) {
              return '· ' + (x.noi_dung || 'chưa đặt tên') + ': ' +
                (!(x.loai_chung_tu || '').trim() ? 'chưa chọn loại chứng từ' : 'chưa đính kèm tệp');
            }).join('\n') +
            '\n\nBấm vào ô Loại chứng từ rồi ô Chứng từ ngay trên dòng đó.');
        }
        kq = await api('vagabond.ho_so_tt.tao_chi_cong_ty', {
          ncc: huNguoi, tk_chi: huTkChi, loai_cp_thue: huCpThue,
          dong: JSON.stringify(huDongGuiDi()), ghi_chu: huGhiChu, gui_luon: guiLuon ? 1 : 0
        });
      }
      busy(false);
      huDong = []; huGhiChu = ''; huChonHd = {}; huSuaO = -1; huVeSau = 0;
      toast('Đã lập hồ sơ ' + kq.ma, 3500);
      go(function () { return scrHoSoTTView(kq.ma); }, true);
    } catch (e) { busy(false); baoTin((e && e.message) || 'Lập hồ sơ lỗi'); }
  };
  document.getElementById('huLuu').onclick = function () { luu(true); };
  document.getElementById('huNhap').onclick = function () { luu(false); };
}


/* ---------- Chi tiet ho so: chuoi duyet, chung tu, SePay, thu bao NCC ---------- */
var hsMoDong = {};

async function hsCopy(chu, nhan) {
  var xong = function () { toast('Đã copy ' + (nhan || '')); };
  /* Trinh duyet chan clipboard (thuong gap khi mo qua khung nhung hay khi
     trang chua duoc bam vao) thi bay chuoi ra cho nguoi copy tay. Khong
     await o day: ham nay khong async va cung khong can doi ket qua. */
  var chepTay = function () { hoiChu('Vui lòng copy tay', 'Chạm giữ rồi chọn Copy:', chu, { nhieu_dong: true }); };
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(chu).then(xong, chepTay);
  } catch (e) { }
  chepTay();
}

/* #476: hồ sơ ghi nhận kèm lý do phải nói rõ ngay trên đầu màn là còn chờ
   đối chiếu, lý do là gì và bước tiếp theo, không để chip ở danh sách là
   nơi duy nhất biết chuyện này. */
function hsKhoiChoDoiChieu(hs) {
  if (!hs.ly_do_som) return '';
  if (hs.cho_doi_chieu_sau) {
    return '<div id="hsChoDoiChieu" style="margin-top:10px;font-size:13px;line-height:1.6;color:#92400e;background:#fffbeb;border:1px solid #fde68a;border-radius:9px;padding:9px 11px">' +
      '<b>⏳ Chờ đối chiếu sau.</b> Đã ghi nhận thanh toán khi sao kê chưa đủ.<br>Lý do: ' + h(hs.ly_do_som) +
      '<br>Bước tiếp: kế toán bấm <b>Đối chiếu tay</b> để chọn các dòng sao kê, hoặc đối chiếu trong ERPNext. Không chuyển tiền thêm.</div>';
  }
  /* Chỉ hồ sơ đã thanh toán mới được nói là đã đối chiếu đủ; hồ sơ hủy hay
     bị từ chối thì chỉ giữ lý do làm lịch sử. */
  if (hs.trang_thai !== 'Da thanh toan') return '<div id="hsChoDoiChieu" style="margin-top:8px;font-size:12.5px;color:#4b5563">Lý do ghi nhận trước đây: ' + h(hs.ly_do_som) + '.</div>';
  return '<div id="hsChoDoiChieu" style="margin-top:8px;font-size:12.5px;color:#4b5563">Đã ghi nhận kèm lý do: ' + h(hs.ly_do_som) + '. Sao kê nay đã đối chiếu đủ.</div>';
}

/* `san`: dữ liệu scrPayView vừa đọc cho phiếu trả trước, khỏi hỏi máy chủ lần hai.
   v1187 (chị Dung báo lần hai 29/12/2026): màn này vẽ CẢ hồ sơ thanh toán và phiếu
   trả trước. Thêm việc gì vào đây thì phiếu trả trước có luôn; đừng vẽ màn riêng. */
async function scrHoSoTTView(name, cuaDoc, san) {
  cuaDoc = cuaDoc == null ? '' : cuaDoc;
  if (cuaDoc === 'apptt' && qvChan('APPTT')) return;
  if (cuaDoc === 'duchi' && qvChan('DUCHI')) return;
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrHoSoTTView);
  frame('Hồ sơ ' + name, '<div class="emp"><div class="e1">⏳</div><div>Đang mở hồ sơ...</div></div>');
  var d = san;
  try { if (!d) d = await api(cuaDoc === 'duchi' ? 'vagabond.ho_so_tt.chi_tiet_duchi' : cuaDoc === 'apptt' ? 'vagabond.ho_so_tt.chi_tiet_apptt' : 'vagabond.ho_so_tt.chi_tiet', { name: name }); }
  catch (e) { if (!conMan()) return; frame('Hồ sơ ' + name, '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>'); return; }
  if (!conMan()) return;
  if (d.khong_phai) return scrPayView(name, cuaDoc);
  var laPC = !!d.ho_so.la_phieu_chi, P = null;
  if (laPC) { P = await pvNapPhieu(d); if (!conMan()) return; }
  var hs = d.ho_so, Q = d.quyen || {}, m = hsMau[hs.trang_thai] || ['#f3f4f6', '#e5e7eb', '#374151', '•'];
  hs._cuaDoc = cuaDoc;
  var laHU = hs.loai === 'Hoan ung' || hs.loai === 'Hoan ung HD';
  var laTKCT = hs.loai === 'TK cong ty';
  var canDu = !!hs.vgb_can_ung && Number(hs.con_lai) === 0;
  /* Con go duoc giay to ra hay khong. Ho so da thanh toan thi bo ho so la
     giai trinh cua mot lan chuyen tien that, go mot to ra la lam thung bo
     do; may chu chan lan nua chu khong tin mot minh man hinh. */
  var goDuocTep = !!(Q.lap || Q.fin || Q.gd) && ['Nhap', 'Tu choi', 'Cho ke toan', 'Cho giam doc'].indexOf(hs.trang_thai) >= 0;
  var nhanLoai = hs.loai === 'Hoan ung' ? '🧮 Hoàn ứng không hoá đơn · '
    : (hs.loai === 'Hoan ung HD' ? '🧾 Hoàn ứng có hoá đơn · '
      : (laPC ? '💰 Trả trước · ' : (laTKCT ? '🏦 Chi từ TK công ty · ' : '🏭 ')));

  var canRa = !laPC && !!Q.gd && hs.trang_thai === 'Cho giam doc';
  var quaBuoc = hsDaQuaBuoc(hs, hsBuocTin[name] || hsBuocTin[hs.ma]);
  /* Chỉ báo lần mở từ tin; người xem tự bấm duyệt rồi màn vẽ lại thì không báo nữa. */
  delete hsBuocTin[name]; delete hsBuocTin[hs.ma];
  var html = (quaBuoc ? '<div class="card" role="status" style="padding:12px 14px;background:#ecfdf3;border:1.5px solid #abefc6;font-size:14px;line-height:1.5;color:#067647">✅ ' + h(quaBuoc) + '</div>' : '') +
    '<div class="card" style="padding:14px;background:' + m[0] + ';border:1.5px solid ' + m[1] + '">' +
    '<div style="font-size:22px">' + m[3] + '</div>' +
    '<div style="font-size:17px;font-weight:800;color:' + m[2] + ';margin-top:4px">' + h(canDu ? (hs.trang_thai === 'Da thanh toan' ? 'Đã quyết toán bằng tiền cấp trước' : 'Đã cấn đủ, chờ hoàn tất quyết toán') : hs.nhan) + '</div>' + hsCanhBaoDoiChieu(hs) +
    '<div style="font-size:13.5px;color:#374151;margin-top:6px">' +
    nhanLoai + h(hs.ten_ncc || hs.ncc) +
    /* Ho so hoan ung gom nhieu nha cung cap thi dau ho so mang ten NGUOI
       DUOC HOAN UNG. Phai noi ro so nha ngay day, khong thi doc dau ho so
       lai tuong ca xap hoa don la cua mot minh nguoi do. */
    (hs.loai === 'Hoan ung HD' && Number(hs.so_ncc) > 1
      ? '<div style="font-size:12.5px;color:#0f766e;margin-top:3px">Hoàn lại cho người ứng · gom <b>' +
        Number(hs.so_ncc) + ' nhà cung cấp</b></div>' : '') + '</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;gap:10px;margin-top:8px">' +
    '<span style="font-size:13px;color:#4b5563;min-width:0">' + h(hs.ma) + ' · lập ' + hsNgayVn(hs.ngay) + '</span>' +
    '<b style="font-size:22px;white-space:nowrap;color:' + m[2] + '">' + money(hs.tong_tien) + ' đ</b></div>' +
    (Number(hs.da_tam_ung) > 0
      ? '<div style="display:flex;justify-content:space-between;font-size:12.5px;color:#6b7280;margin-top:4px"><span>Trừ đã tạm ứng</span><b style="white-space:nowrap">' + money(hs.da_tam_ung) + ' đ</b></div>' +
        '<div style="display:flex;justify-content:space-between;font-size:14px;color:' + m[2] + ';margin-top:2px"><span><b>Còn lại phải chuyển</b></span><b style="white-space:nowrap">' + money(hs.con_lai) + ' đ</b></div>'
      : '') +
    (laTKCT ? '<div style="margin-top:8px;font-size:12.5px;color:#0f766e">' +
      (hs.tk_chi ? 'Chi từ ' + h(hs.tk_chi) + ' · ' : '') +
      (hs.loai_cp_thue === 'Chi phi hop le' ? '✅ ' : '🚫 ') + h(hs.nhan_cp_thue || 'chưa phân loại chi phí thuế') +
      (hs.loai_chung_tu ? '<br>📎 ' + h(hs.loai_chung_tu) +
        ((hs.tep_dinh_kem || []).length ? ' · ' + hs.tep_dinh_kem.length + ' tệp' : ' · <b style="color:#b91c1c">chưa có tệp</b>') : '') +
      '</div>' : '') +
    (laPC ? pvDongDon(hs) : '') +
    (hs.ly_do_tu_choi ? '<div style="margin-top:8px;font-size:13px;color:#991b1b">Lý do: ' + h(hs.ly_do_tu_choi) + '</div>' : '') +
    hsKhoiChoDoiChieu(hs) +
    (hs.ghi_chu ? '<div style="margin-top:6px;font-size:12.5px;color:#4b5563">Ghi chú: ' + h(hs.ghi_chu) + '</div>' : '') +
    '</div>' +
    /* v1133: kết quả rà đứng ngay dưới thẻ đầu, cùng khung nhìn với nút Giám đốc duyệt. */
    (canRa ? '<div class="card" id="raMot" aria-live="polite" style="padding:13px 14px">' + raMotThan(RA.mot[hs.ma], 1) + '</div>' : '') +
    (laPC ? pvTheLo(hs.lo) + pvKhoiViec(P) : '');

  /* Chuoi duyet: hien TEN THAT chu khong hien email (anh Viet 13/08/2026). */
  var buoc = [
    ['Lập hồ sơ', hs.nguoi_tao_ten || hs.nguoi_tao, hs.ngay, 1],
    ['Kế toán duyệt (FIN)', hs.fin_ten || hs.fin_boi, hs.fin_luc, hs.fin_boi ? 1 : 0],
    ['Giám đốc duyệt', hs.gd_ten || hs.gd_boi, hs.gd_luc, hs.gd_boi ? 1 : 0],
    [canDu ? 'Quyết toán' : 'Chuyển tiền', hs.ma_giao_dich || (hs.trang_thai === 'Da thanh toan' ? (canDu ? 'đã cấn đủ' : 'đã chuyển') : ''), hs.ngay_thanh_toan, hs.trang_thai === 'Da thanh toan' ? 1 : 0]
  ];
  if (laPC) buoc = (hs.chuoi || []).map(function (x) { return [x.nhan, x.ai, x.luc, x.xong]; });
  html += '<div class="sec">Chuỗi duyệt</div><div class="card">';
  buoc.forEach(function (x) {
    html += '<div class="hub" style="cursor:default">' +
      '<div class="hi" style="background:' + (x[3] ? '#f0fdf4' : '#f8fafc') + '">' + (x[3] ? '✅' : '⬜') + '</div>' +
      '<div class="ht"><div class="h1">' + x[0] + '</div>' +
      '<div class="h2">' + (x[3] ? (h(String(x[1] || '-')) + (x[2] ? ' · ' + hsNgayVn(String(x[2]).split(' ')[0]) : '')) : 'chưa') + '</div></div></div>';
  });
  html += '</div>';

  html += hsKhoiNguonChi(hs);

  /* Tai khoan nhan tien va noi dung chuyen khoan cho file lo cua MB. */
  html += '<div class="sec">Chuyển tiền tới</div><div class="card" style="padding:12px 14px;font-size:13px;line-height:1.75;color:#374151">' +
    '<div>Người thụ hưởng: <b>' + h(hs.ten_nhan || hs.ten_ncc || hs.ncc) + '</b></div>' +
    '<div>Số tài khoản: <b>' + h(hs.stk_nhan || '(chưa khai)') + '</b></div>' +
    '<div>Ngân hàng: <b>' + h(hs.ngan_hang_nhan || '(chưa khai)') + '</b></div>' +
    (hs.noi_dung_ck ? '<div style="margin-top:4px">Nội dung: <b>' + h(hs.noi_dung_ck) + '</b></div>' : '') +
    '<div style="display:flex;gap:8px;margin-top:10px">' +
    (canDu ? '<div>Đã cấn đủ từ tiền cấp trước. Không chuyển tiền thêm.</div>' : !(Q.lap || Q.fin || Q.gd) ? '' : '<button class="btn gh" data-hsv="noidungck" style="flex:2;margin:0">🏦 Tạo nội dung chuyển khoản</button>') +
    ((Q.lap || Q.fin) && ['Da thanh toan', laPC ? 'Huy' : ''].indexOf(hs.trang_thai) < 0 && !hs.lo ? '<button class="btn gh" data-hsv="chontk" style="flex:1;margin:0">🏦 Chọn TK nhận</button>' : '') +
    (!laPC && (Q.lap || Q.fin) && hs.trang_thai !== 'Da thanh toan' ? '<button class="btn gh" data-hsv="suatk" style="flex:1;margin:0">✏️ Gõ tay</button>' : '') +
    '</div>' +
    (laPC && hs.lo && (Q.lap || Q.fin) ? '<div style="font-size:13px;color:#4b5563;margin-top:8px">Phiếu đang nằm trong lô. Muốn đổi tài khoản nhận thì bỏ phiếu khỏi lô trước.</div>' : '') +
    (laPC && !hs.stk_nhan && !hs.chi_doc ? '<div style="font-size:13px;color:#92400e;margin-top:8px">Nhà cung cấp chưa có tài khoản nhận. Kế toán hoặc Thu mua khai ở màn Nhà cung cấp, mục Tài khoản nhận tiền, rồi mở lại phiếu.</div>' : '') +
    '</div>';

  if (Q.fin && laHU && (hs.trang_thai === 'Da duyet' || (hs.trang_thai === 'Da thanh toan' && hs.vgb_can_ung))) {
    html += '<div class="card" style="padding:12px"><button class="btn gh" data-hsv="canung">' +
      (hs.vgb_can_ung ? '↩ Bỏ cấn tạm ứng' : '➖ Cấn tiền đã cấp trước') + '</button>' +
      '<div style="font-size:13px">Chỉ trừ khoản cấp quỹ đã ghi nhận. Phần còn lại mới cần chuyển hoàn.</div></div>';
  }
  html += '<div class="sec">' + d.dong.length + (laPC ? ' đơn mua, hoá đơn trong phiếu' : (laHU ? ' khoản chi' : ' hoá đơn') + ' trong hồ sơ') + ' · bấm để xem chứng từ</div><div class="card">';
  d.dong.forEach(function (x, i) {
    var xong = x.hoa_don && Number(x.con_no_hien_tai || 0) <= 0;
    var mo = !!hsMoDong[i];
    var soCT = (x.po.length + x.pnk.length + x.scan.length);
    html += '<div class="hub" data-hsd="' + i + '"><div class="hi">' + (xong ? '✅' : (x.hoa_don ? '🧾' : '📄')) + '</div>' +
      '<div class="ht"><div class="h1">' + h(x.noi_dung || x.so_hd_ncc || x.hoa_don || '(chưa đặt tên)') + '</div>' +
      /* Ten nha cung cap cua RIENG dong nay, tren mot hang rieng khi ho so
         gom nhieu nha. Nhet chung vao hang so hoa don thi ke toan phai doc
         het ca hang moi biet dong nay cua ai. */
      (Number(hs.so_ncc) > 1
        ? '<div class="h2" style="color:#0f766e;font-weight:700">' + h(x.ben_ban || x.ncc_hd || '') + '</div>' : '') +
      (x.don_mua ? pvDongPO(x, hs) : '<div class="h2">' +
      (x.so_hd_ncc ? 'HĐ số <b>' + h(x.so_hd_ncc) + '</b>' : 'chưa có số hoá đơn') +
      (x.ngay_hd ? ' · ' + hsNgayVn(x.ngay_hd) : '') +
      (Number(hs.so_ncc) > 1 ? '' : ((x.ben_ban || x.ncc_hd) ? ' · ' + h(x.ben_ban || x.ncc_hd) : '')) + '</div>' +
      (x.hoa_don
        ? '<div class="h2">' + h(x.hoa_don) + (x.trang_thai_hd ? ' · ' + h(x.trang_thai_hd) : '') +
          ' · còn nợ ' + money(x.con_no_hien_tai) + ' đ</div>'
        : hsDongChuaHd(x, hs, Q, d.phu_hd_sau))) +
      /* v642: hoá đơn hoàn ứng đã nối giao dịch sao kê thì kế toán thấy ngay khoản chi nào. */
      (x.hoa_don && x.ma_giao_dich ? '<div class="h2" style="color:#0f766e">🏦 Đã chi theo sao kê: <b>' + h(x.ma_giao_dich) + '</b></div>' : '') +
      (soCT ? '<div class="h2" style="color:#0e7490">' + (mo ? '▾' : '▸') + ' ' + soCT + ' chứng từ kèm theo</div>' : '') +
      '</div><b style="white-space:nowrap">' + money(x.so_tien) + ' đ</b></div>' +
      (x.hoa_don || laPC ? '' : hsNutGanHd(x, hs, Q, d.phu_hd_sau));

    if (mo) {
      var ct = '';
      if (x.hddt.length) ct += '<div style="margin-bottom:6px"><b>Hoá đơn điện tử</b><br>' +
        x.hddt.map(function (t) { return h(t.nhan) + ': <b>' + h(t.gia_tri) + '</b>'; }).join('<br>') + '</div>';
      if (x.so_hd_ncc || x.ngay_hd) ct += '<div style="margin-bottom:6px"><b>Hoá đơn nhà cung cấp</b><br>Số ' +
        h(x.so_hd_ncc || '-') + ' · ngày ' + (hsNgayVn(x.ngay_hd) || '-') +
        (x.tong_hd ? ' · tổng ' + money(x.tong_hd) + ' đ' : '') + '</div>';
      if (x.po.length) ct += '<div style="margin-bottom:6px"><b>Đơn mua hàng</b><br>' + x.po.map(h).join('<br>') + '</div>';
      if (x.pnk.length) ct += '<div style="margin-bottom:6px"><b>Phiếu nhập kho</b><br>' + x.pnk.map(h).join('<br>') + '</div>';
      if (x.scan.length) {
        /* Anh chup chung tu thi bay anh nho ra luon, bam vao mo to. Doc mot
           danh sach ten tep kieu "dia giay1676af.jpg" thi khong ai biet to
           nao vao to nao (anh Viet 13/08/2026). */
        /* Nut X o goc tung o (anh Viet 24/08/2026). Chi bay ra voi to dinh
           THANG vao to hoa don nay va khi ho so con sua duoc: to dinh vao
           don mua hay phieu nhap thi go tu day la go trong tay nguoi khac,
           con ho so da thanh toan thi bo giay to la giai trinh cua mot lan
           chuyen tien that. */
        ct += '<div><b>Bản scan · ' + x.scan.length + ' tệp</b>'
          + '<div style="display:flex;flex-wrap:wrap;gap:13px 10px;margin-top:9px">'
          + x.scan.map(function (f) {
            var laAnh = /\.(jpe?g|png|gif|bmp|webp)$/i.test(f.ten || '');
            var cuaHd = x.hoa_don && f.tu === 'Purchase Invoice ' + x.hoa_don;
            return oTep({
              url: f.url, ten: f.ten, anh: laAnh ? 1 : 0, co: 66,
              mo: laAnh ? 'data-scan="' + h(f.url) + '"' : 'data-motep="' + h(f.url) + '"',
              go: (goDuocTep && cuaHd && f.file)
                ? 'data-hsgohd="' + h(x.hoa_don) + '|' + h(f.file) + '" data-ten="' + h(f.ten || '') + '"'
                : ''
            });
          }).join('')
          + '</div></div>';
      }
      if (!ct) ct = '<span style="color:#6b7280">Chưa có chứng từ nào đính kèm ' + (x.don_mua ? 'đơn mua' : 'hoá đơn') + ' này.</span>';
      html += '<div style="padding:10px 14px 12px 56px;font-size:12.5px;line-height:1.7;color:#374151;background:#f8fafc;border-top:1px solid #eef2f5">' + ct + '</div>';
    }
  });
  html += '</div>';
  html += hsKhoiHdSau(d, hs, Q);
  if (laPC && Q.lap) html += pvKhoiThemCT(!!Q.fin);

  /* Khối "Tệp đính kèm thẳng vào hồ sơ" ĐÃ BỎ ô tải lên (anh Việt 23/08/2026:
     *"do đã có nút đính kèm Bản thể hiện hoá đơn ở từng hoá đơn rồi nên bỏ ô
     này đi"*). Mỗi dòng hoá đơn đã có nút đính kèm riêng, mà đính theo dòng
     thì tệp bám đúng khoản chi và bản in ghi được nhãn "Khoản 3"; đính chung
     cả hồ sơ thì không ai biết tờ đó của khoản nào.

     Nhưng KHÔNG xoá hẳn khối: hồ sơ cũ đã đính tệp theo đường này thì tệp đó
     vẫn phải nhìn thấy và gỡ được, không thì nó nằm trong bộ hồ sơ xuất ra mà
     trên màn hình không còn dấu vết nào. Hết tệp thì khối tự biến mất. */
  /* UY NHIEM CHI
     ------------------------------------------------------------------
     Anh Viet chot 28/08/2026: dinh UNC len ho so ROI moi ghi nhan thanh
     toan duoc, ap cho MOI loai ho so. May chu chan that, khoi nay chi la
     cho de bam va de nhin.

     Vi sao tach thanh khoi rieng chu khong tron vao "Tep dinh kem": UNC la
     to giay quyet dinh duoc bam nut hay khong, tron vao mot dong tep chung
     thi khong ai thay no thieu. */
  var uncDs = d.unc || [];
  var uncGo = Number(d.unc_go_duoc || 0) && (Q.fin || Q.gd);
  if ((!canDu && (Q.fin || Q.gd)) || uncDs.length) {
    html += '<div class="sec">Uỷ nhiệm chi</div><div class="card" style="padding:12px 14px">';
    if (uncDs.length) {
      html += '<div style="display:flex;flex-wrap:wrap;gap:14px 11px;padding:2px 0 4px">' +
        uncDs.map(function (f) {
          var laAnh = /\.(jpe?g|png|gif|bmp|webp)$/i.test(f.ten || '');
          return oTep({
            url: f.url, ten: f.ten, anh: laAnh ? 1 : 0, co: 72, nhan: 1,
            mo: laAnh ? 'data-scan="' + h(f.url) + '"' : 'data-motep="' + h(f.url) + '"',
            go: uncGo ? 'data-hsgounc="' + h(f.file) + '"' : ''
          });
        }).join('') + '</div>';
    } else {
      html += '<div style="font-size:13px;line-height:1.6;color:#92400e;background:#fffbeb;' +
        'border:1px solid #fde68a;border-radius:9px;padding:10px 12px">' +
        'Chưa có uỷ nhiệm chi. Tải UNC từ e-banking về máy rồi bấm nút dưới đây. ' +
        'Chưa có tờ này thì máy chưa cho ghi ' + (laPC ? 'sổ phiếu.' : 'nhận thanh toán.') + '</div>';
    }
    if ((Q.fin || Q.gd) && !(laPC && hs.trang_thai === 'Huy')) {
      html += '<button class="btn gh" data-hsv="dinhunc" style="width:100%;margin:10px 0 0">' +
        '📎 Đính kèm uỷ nhiệm chi</button>';
    }
    html += '<div style="font-size:13px;color:#4b5563;margin-top:8px;line-height:1.5">' +
      (laPC ? (hs.da_ghi_so ? 'Phiếu đã ghi sổ: đính thêm được, không gỡ ra.' : hs.trang_thai === 'Da duyet' ? 'Có tờ này, kế toán mới xác nhận đã chuyển tiền được.' : 'Đính được ngay từ bây giờ, không cần chờ giám đốc duyệt.') : 'Tờ này đi theo bút toán chi và đính vào thư báo gửi nhà cung cấp.') + '</div></div>';
  }

  /* Tep dinh kem chung cua ho so. Loc bo cac to UNC da bay o khoi tren,
     khong thi mot to hien hai lan. */
  var uncMa = {};
  uncDs.forEach(function (f) { uncMa[f.file] = 1; });
  var tepChung = (d.ho_so_dinh_kem || []).filter(function (f) { return !uncMa[f.file]; });
  if (tepChung.length) {
    html += '<div class="sec">' + (laPC ? 'Chứng từ đính kèm phiếu' : 'Tệp đính kèm thẳng vào hồ sơ') + '</div><div class="card" style="padding:12px 14px">';
    html += '<div style="display:flex;flex-wrap:wrap;gap:14px 11px;padding-top:4px">' +
      tepChung.map(function (f) {
        var laAnh = /\.(jpe?g|png|gif|bmp|webp)$/i.test(f.ten || '');
        return oTep({
          url: f.url, ten: f.ten, anh: laAnh ? 1 : 0, co: 72, nhan: 1,
          mo: laAnh ? 'data-scan="' + h(f.url) + '"' : 'data-motep="' + h(f.url) + '"',
          go: f.file && !laPC ? 'data-hsgotep="' + h(f.file) + '"' : ''
        });
      }).join('') + '</div>';
    html += laPC ? '</div>' : '<div style="font-size:11.5px;color:#98a2b3;margin-top:8px;line-height:1.5">' +
      'Tệp cũ đính chung cả hồ sơ. Từ nay đính bản thể hiện vào <b>từng dòng hoá đơn</b> ở trên.</div></div>';
  }

  if (laPC && hs.dien_giai) html += pvGon('📝 Diễn giải', '<div style="font-size:14px;line-height:1.55;color:#3a404e">' + h(hs.dien_giai) + '</div>');
  if (laPC) html += hs.chi_doc ? '' : '<button class="btn gh" id="pvPrint" data-hsv="xemto" style="margin-bottom:10px">👁 Xem bản in đầy đủ</button>';
  else html += '<div style="display:flex;gap:8px;margin-bottom:10px">' +
    '<button class="btn gh" data-hsv="xuatbo" style="flex:1;margin:0">📦 Xuất bộ hồ sơ</button>' +
    '<button class="btn gh" data-hsv="xemto" style="flex:1;margin:0">👁 Xem tờ đề nghị</button></div>';

  /* Thu bao chi danh cho ho so cong no nha cung cap. Ho so hoan ung thi
     nha cung cap da duoc tra tien tu luc mua, gui thu "chung toi da thanh
     toan" cho ho la bao mot viec khong xay ra. May chu cung chan. */
  /* Khoi thu bao hien o MOI trang thai cua ho so nha cung cap, khong chi
     khi da tra. Ly do: nut Gui thu de xem mat la thu phai dung duoc TRUOC
     khi tra tien, khong thi khong ai kiem lai duoc noi dung truoc luc no
     den tay nha cung cap. Rieng nut gui that thi van doi da thanh toan. */
  if (!laHU && !hs.chi_doc) {
    var daTra = hs.trang_thai === 'Da thanh toan';
    /* Phiếu trả trước ai lập cũng mở được: nút gửi thư chỉ cho người lập và kế toán. */
    var thuBam = !laPC || Q.lap || Q.fin;
    html += '<div class="sec">Thư báo nhà cung cấp</div><div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
      (hs.email_da_gui
        ? '✉️ Đã ghi nhận yêu cầu gửi tới <b>' + h(hs.email_gui_toi) + '</b>' + (hs.email_gui_luc ? ' lúc ' + h(hs.email_gui_luc) : '') + '.<br>Xem trạng thái từng người nhận bên dưới; không tự gửi lại thư cũ.'
        : (daTra ? 'Chưa gửi thư báo. ' : 'Thư tự gửi ngay khi ' + (laPC ? 'phiếu ghi sổ' : 'ghi nhận thanh toán') + '. ') +
          'Email đang lưu trên hồ sơ nhà cung cấp: <b>' + h(hs.email_ncc || '(chưa có)') + '</b>') +
      (hs.thu_bang_chung || []).map(function (q) {
        return '<div style="margin-top:8px"><b>' + (q.loai === 'ncc' ? 'Thư NCC' : 'Bản sao kế toán') + '</b>: ' + h(q.trang_thai) +
          '<br>' + (q.nguoi_nhan || []).map(function (r) { return h(r.recipient) + ': ' + h(r.status); }).join('<br>') +
          (q.cc ? '<br>CC: ' + h(q.cc) : '') + '<br>Tệp UNC: ' + (q.tep || []).map(h).join(', ') +
          (q.trang_thai === 'Error' ? (hs.thu_mo_hang_doi ? '<br>Thư đang lỗi. Mở <a href="/app/email-queue/' + encodeURIComponent(q.ma) + '">hàng đợi thư này</a> để kiểm lỗi và thử lại, không tạo thư mới.' : '<br>Thư đang lỗi. Nhờ quản trị viên kiểm hàng đợi ' + h(q.ma) + ' và thử lại trên thư cũ.') : '') + '</div>';
      }).join('') + (!thuBam ? '</div>' :
      '<div style="display:flex;gap:8px;margin-top:10px">' +
      '<button class="btn gh" data-hsv="xemthu" style="flex:1;margin:0">👁 Xem trước</button>' +
      '<button class="btn gh" data-hsv="guithuthu" style="flex:1;margin:0">🧪 Gửi thử</button>' +
      (daTra ? '<button class="btn" data-hsv="guithu" style="flex:1;margin:0">✉️ ' + (hs.email_da_gui ? 'Kiểm thư đã tạo' : 'Gửi thư báo') + '</button>' : '') +
      '</div>' +
      '<div style="font-size:13px;color:#4b5563;margin-top:8px;line-height:1.5">' +
      'Gửi thử đi đúng một địa chỉ người gửi gõ vào, tiêu đề có chữ GỬI THỬ, không gửi bản sao cho ai.</div></div>');
  }

  var nut = [];
  if (laPC) nut = pvNutBuoc(hs);
  else {
  if (Q.lap && (hs.trang_thai === 'Nhap' || hs.trang_thai === 'Tu choi')) nut.push('<button class="btn" data-hsv="gui_fin" style="flex:2">📤 Gửi kế toán duyệt</button>');
  if (Q.fin && hs.trang_thai === 'Cho ke toan') nut.push('<button class="btn" data-hsv="fin" style="flex:2">✅ Kế toán duyệt</button>');
  if (Q.gd && hs.trang_thai === 'Cho giam doc') nut.push('<button class="btn" data-hsv="gd" style="flex:2">👔 Giám đốc duyệt</button>');
  if (Q.fin && hs.trang_thai === 'Da duyet') {
    if (!canDu) nut.push('<button class="btn gh" data-hsv="sepay" style="flex:1">🏦 Dò SePay</button>');
    nut.push('<button class="btn" data-hsv="datra" style="flex:2">' + (canDu ? '✅ Hoàn tất quyết toán' : '💸 Ghi nhận đã thanh toán') + '</button>');
  }
  if (!canDu && Q.fin && Q.ngoai_le_sepay && hs.trang_thai === 'Da duyet') nut.push('<button class="btn gh" data-hsv="datra_lydo" style="flex:2">📝 Ghi nhận kèm lý do</button>');
  if (!canDu && Q.fin && ['Da duyet', 'Da thanh toan'].indexOf(hs.trang_thai) >= 0) nut.push('<button class="btn gh" data-hsv="khoptay" style="flex:2">🔎 Đối chiếu tay</button>');
  if (!canDu && Q.fin && (hs.ma_giao_dich || hs.trang_thai === 'Da thanh toan') && ['Da duyet', 'Da thanh toan'].indexOf(hs.trang_thai) >= 0) nut.push('<button class="btn gh" data-hsv="bodoichieu" style="flex:2">Bỏ đối chiếu</button>');
  if ((Q.fin || Q.gd) && ['Cho ke toan', 'Cho giam doc', 'Da duyet'].indexOf(hs.trang_thai) >= 0) nut.push('<button class="btn gh" data-hsv="tu_choi" style="flex:1">⛔ Từ chối</button>');
  if (Q.lap && ['Nhap', 'Tu choi'].indexOf(hs.trang_thai) >= 0) nut.push('<button class="btn gh" data-hsv="huy" style="flex:1">🗑 Huỷ</button>');
  }
  var foot = nut.length ? '<div style="display:flex;gap:8px">' + nut.join('') + '</div>' : '';

  var b = frame('Hồ sơ ' + hs.ma, html, foot ? { footer: foot } : {});
  if (canRa) raMotTai(b.querySelector('#raMot'), hs);
  if (laPC) pvNoiPhieu(P, hs, Q);
  b.addEventListener('click', function (e) {
    var el = e.target.closest('[data-hsv]');
    if (el) return hsHanh(el.getAttribute('data-hsv'), hs);
    var moRa = e.target.closest('[data-ra="mo"]');
    if (moRa) return raMoThem(moRa);
    if (e.target.closest('[data-ralai]')) return raMotTai(b.querySelector('#raMot'), hs);
    if (e.target.closest('a')) return;
    var sc = e.target.closest('[data-scan]');
    if (sc) return rndXemAnh(sc.getAttribute('data-scan'));
    var mt = e.target.closest('[data-motep]');
    if (mt) { window.open(mt.getAttribute('data-motep'), '_blank'); return; }
    var gh = e.target.closest('[data-hsgohd]');
    if (gh) {
      e.stopPropagation();
      var pp = gh.getAttribute('data-hsgohd').split('|');
      return hsGoBanTheHien(hs, pp[0], pp[1], gh.getAttribute('data-ten'));
    }
    var r = e.target.closest('[data-hsd]');
    if (r) {
      var i = r.getAttribute('data-hsd');
      if (hsMoDong[i]) delete hsMoDong[i]; else hsMoDong[i] = 1;
      go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
    }
  });
  Array.prototype.forEach.call(document.querySelectorAll('[data-hsv]'), function (el) {
    el.onclick = function (ev) { ev.stopPropagation(); hsHanh(el.getAttribute('data-hsv'), hs); };
  });

  Array.prototype.forEach.call(document.querySelectorAll('[data-hsgounc]'), function (el) {
    el.onclick = async function (ev) {
      ev.stopPropagation();
      var ma = el.getAttribute('data-hsgounc');
      if (!ma) return;
      if (!await hoiCo('Gỡ uỷ nhiệm chi',
        'Tệp không bị xoá, chỉ thôi không nằm trên hồ sơ này nữa. Hồ sơ đã thanh toán thì không gỡ được.',
        'Gỡ')) return;
      busy(true);
      try { await api('vagabond.tra_tien_app.go_unc', { name: hs.ma, tep: ma }); busy(false); toast('Đã gỡ uỷ nhiệm chi'); }
      catch (e) { busy(false); return baoTin(errMsg(e) || 'Không gỡ được'); }
      go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
    };
  });

  Array.prototype.forEach.call(document.querySelectorAll('[data-hsgotep]'), function (el) {
    el.onclick = async function (ev) {
      ev.stopPropagation();
      var ma = el.getAttribute('data-hsgotep');
      if (!ma) return toast('Tệp này không gỡ được từ app, nhờ Kế toán gỡ trên Desk giúp.', 5000);
      if (!await hoiCo('Gỡ tệp khỏi hồ sơ', 'Tệp không bị xoá, chỉ thôi không nằm trên hồ sơ này nữa.', 'Gỡ')) return;
      busy(true);
      try { await api('vagabond.ho_so_tt.go_tep', { name: hs.ma, tep: ma }); }
      catch (e2) { busy(false); return toast((e2 && e2.message) || 'Không gỡ được tệp', 6000); }
      busy(false);
      toast('Đã gỡ tệp khỏi hồ sơ.', 3500);
      go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
    };
  });
}

/* Go mot ban the hien dinh nham khoi to hoa don. Hoi lai truoc khi go: to
   nay se di theo ca bo ho so PDF gui di duyet chi tien. */
async function hsGoBanTheHien(hs, hoaDon, tep, ten) {
  if (!tep) return toast('Tệp này không gỡ được từ app, nhờ Kế toán gỡ trên Desk giúp.', 5000);
  if (!await hoiCo('Gỡ bản thể hiện',
    'Gỡ "' + (ten || tep) + '" khỏi hoá đơn ' + hoaDon + '?\n\n' +
    'Tệp vẫn còn trên máy chủ, chỉ thôi không nằm trên hoá đơn này nữa.', 'Gỡ')) return;
  busy(true);
  try { await api('vagabond.ho_so_tt.go_tep_hoa_don', { name: hs.ma, hoa_don: hoaDon, tep: tep }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Không gỡ được tệp'); }
  busy(false);
  toast('Đã gỡ ' + (ten || tep), 3000);
  go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
}

/* Tai ban the hien hoa don len ho so.

   Duong nay thay cho viec keo PDF tu API M-Invoice: da do ba bien the ten
   tep ngay 20-21/08/2026, ca ba deu tra 400, ma tai lieu API cong khai cua
   ho khong noi dinh dang dung. Nguoi lap ho so mo M-Invoice bam tai ve roi
   dinh len day - mot thao tac chac chan, hon la mot nhip tu dong khong bao
   gio chay. */
function hsCanhBaoDoiChieu(hs) {
  return hs.canh_bao_doi_chieu ? '<div style="margin-top:6px;padding:8px;background:#fffbeb;color:#92400e;font-size:13px;line-height:1.5;border-radius:8px">' + h(hs.canh_bao_doi_chieu) + '</div>' : '';
}

/* v1154: tiền của hồ sơ đi ra từ tài khoản nào. Kế toán đổi được, ví dụ sang
   tài khoản thấu chi. Hồ sơ Chi từ TK công ty đã có dòng riêng ở thẻ đầu. */
function hsTenTk(t) {
  return [t.ngan_hang, t.ten].filter(Boolean).join(' · ') + (t.so_tk ? ' · ' + String(t.so_tk).slice(-4) : '');
}
function hsKhoiNguonChi(hs) {
  var n = hs.nguon_chi;
  if (!n) return '';
  return '<div class="sec">Tiền đi từ</div><div class="card" style="padding:12px 14px;font-size:14px;line-height:1.6;color:#374151">' +
    '<div><b>' + h(n.ma || n.ten ? hsTenTk(n) : 'Chưa xác định tài khoản chi') + '</b></div>' +
    (n.mac_dinh ? '<div style="font-size:13px;color:#4b5563">Tài khoản mặc định của hình thức chuyển khoản.</div>' : '') +
    (n.doi_duoc ? '<button class="btn gh" data-hsv="chontkchi" style="width:100%;min-height:44px;margin:10px 0 0">🏦 Chọn tài khoản chi</button>' : '') +
    '</div>';
}

async function hsHanh(k, hs) {
  if (hs.la_phieu_chi && k.indexOf('pv|') === 0) return pvBamBuoc(k.slice(3), hs);
  if (k === 'canung') {
    try {
      if (hs.vgb_can_ung) {
        if (!await xacNhan('Bỏ cấn sẽ trả khoản này về nguồn tạm ứng còn dư. Không chuyển tiền thêm. Tiếp tục?')) return;
        await api('vagabond.tam_ung_app.bo_can', {name:hs.ma});
      } else {
        if (!hs.tk_nhan) return baoTin('Chọn tài khoản nhận của người giữ quỹ trước.');
        var quy = await api('vagabond.tam_ung_app.danh_sach', {tai_khoan:hs.tk_nhan});
        if (!(quy.con_lai > 0)) return baoTin('Chưa có khoản cấp quỹ còn dư. Dùng Ghi nhận tiền mặt đã cấp quỹ ở danh sách hồ sơ nếu tiền đã được nộp vào tài khoản.');
        var so = await hoiNhap('Quỹ còn ' + money(quy.con_lai) + ' đ. Số tiền cấn vào hồ sơ này:', String(Math.min(quy.con_lai, hs.tong_tien)));
        if (so === null) return;
        so = soTien(so);
        if (!(so > 0)) return baoTin('Nhập số tiền cấn lớn hơn 0.');
        if (!await xacNhan('Cấn ' + money(so) + ' đ từ tiền đã cấp. Còn phải chuyển ' + money(hs.tong_tien-so) + ' đ. Ghi sổ quyết toán?')) return;
        await api('vagabond.tam_ung_app.can', {name:hs.ma, so_tien:so});
      }
      return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
    } catch (e) { return baoTin(e.message || 'Chưa cấn được, tải lại hồ sơ để kiểm.'); }
  }

  /* v530: noi hoa don den sau o muc ho so, mot nut cho moi khoan. */
  if (k === 'noihds') return hsNoiHdSau(hs);
  if (k.indexOf('gohds|') === 0) {
    var maGo = k.slice(6);
    if (!(await hoiCo('Gỡ hoá đơn ' + maGo + '?',
      'Tờ này thôi làm chứng từ cho hồ sơ. Nếu máy đã lập bút toán bù trừ cho tờ thì bút toán đó bị huỷ, công nợ tờ trở lại như trước khi nối. '
      + 'Các tờ nối cùng lần, chung một bút toán, cũng được gỡ theo.', 'Gỡ', true))) return;
    busy(true);
    try { var rGo = await api('vagabond.ho_so_bo_sung.go_noi', { name: hs.ma, hoa_don: maGo }); busy(false);
      toast('Đã gỡ ' + ((rGo && rGo.go) || [maGo]).join(', ') + (rGo && rGo.huy_but_toan ? ', huỷ bút toán ' + rGo.huy_but_toan : '') + '.', 4000); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa gỡ được. Tải lại hồ sơ rồi thử lại.'); }
    return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  }
  if (k.indexOf('bthbo|') === 0) {
    await hsTaiBanTheHien(k.slice(6));
    return go(function() { scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  }
  if (k.indexOf('ddhd') === 0) {
    var soK = Number(k.slice(4));
    if (!(await hoiCo('Đánh dấu hoá đơn đến sau',
      'Khoản ' + soK + ' sẽ được ghi là chi trước, hoá đơn về sau. Tiền đã ghi qua bút toán của hồ sơ, không đổi gì. ' +
      'Hoá đơn về thì bấm Nối hóa đơn đến sau để chọn tờ hoá đơn.', 'Đánh dấu'))) return;
    busy(true);
    try { await api('vagabond.ho_so_bo_sung.danh_dau_cho_hoa_don', { name: hs.ma, dong: soK }); busy(false); toast('Đã đánh dấu khoản ' + soK + ' là hoá đơn đến sau.', 3500); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa đánh dấu được. Tải lại hồ sơ rồi thử lại.'); }
    return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  }
  if (k.indexOf('bohd') === 0) {
    try {
    var dsBo = await api('vagabond.ho_so_bo_sung.danh_sach_hoa_don', {name: hs.ma});
    /* v526: ho so Chi tu TK cong ty chi bay to CON NHAP (chi phi da ghi qua
       ho so, noi to da ghi so la chi phi hai lan). Ho so tra NCC giu nhu cu:
       to da ghi so la chung tu cong no dung luong. */
    var boTkct = hs.loai === 'TK cong ty';
    if (!dsBo.length) return baoTin(boTkct
      ? 'Chưa có hóa đơn nháp nào của nhà cung cấp này. Hoá đơn về từ m-invoice sẽ tự hiện ở đây; tờ đã ghi sổ thì không nối được.'
      : 'Chưa có hóa đơn của nhà cung cấp này. Đồng bộ hóa đơn rồi mở lại hồ sơ.');
    var maBo = await hoiChon('Nối hóa đơn đến sau', boTkct
      ? 'Chọn hóa đơn đúng khoản chi. Liên kết này không tạo thanh toán mới, và tờ đã nối sẽ không ghi sổ nữa vì chi phí đã ghi qua hồ sơ.'
      : 'Chọn hóa đơn đúng khoản chi; liên kết này không tạo thanh toán mới.', dsBo.map(function(x) { return {k:x.name, nhan:(x.bill_no || x.name), mo_ta:x.name + ' · ' + money(x.grand_total)}; }));
    if (!maBo) return;
    var rBo = await api('vagabond.ho_so_bo_sung.noi_hoa_don', {name:hs.ma, dong:Number(k.slice(4)), hoa_don:maBo});
    if (rBo && rBo.hop_le) toast('Đã nối đủ hoá đơn, hồ sơ chuyển sang Hợp lệ tính thuế.', 5000);
    else if (rBo && (rBo.lech || []).length) baoTin('Đã nối hoá đơn. Hồ sơ CHƯA chuyển Hợp lệ tính thuế vì tiền lệch:\n\n' + rBo.lech.join('\n') + '\n\nKiểm lại tờ hoá đơn đã chọn.');
    return go(function() { scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
    } catch (e) { return baoTin((e && e.message) || 'Chưa nối được hóa đơn. Tải lại hồ sơ rồi kiểm tra.'); }
  }
  if (k === 'bodoichieu') {
    if (!(await hoiCo('Bỏ đối chiếu?', 'Chỉ bỏ được khi sao kê hết liên kết và hồ sơ không còn bút toán đã ghi sổ. Hồ sơ đã huỷ bút toán sẽ về Đã duyệt, Đã trả về 0 và bỏ ngày thanh toán. Lịch sử duyệt, UNC và thư đã gửi vẫn giữ. Kiểm tra sao kê trước khi ghi nhận lại; không chuyển tiền thêm chỉ vì bút toán đã huỷ.', 'Bỏ đối chiếu'))) return;
    busy(true);
    try {
      var bo = await api('vagabond.doi_chieu_app.bo', {name: hs.ma});
      toast(bo.loi_nhan, 5000);
    } catch (e) { return baoTin((e && e.message) || 'Chưa bỏ được đối chiếu. Tải lại hồ sơ và thử lại.'); }
    finally { busy(false); }
    return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  }
  if (k === 'khoptay') return go(function () { return scrTimGiaoDich(hs.ma, hs.con_lai == null ? hs.tong_tien : hs.con_lai); });
  if (k === 'noidungck') {
    busy(true);
    var ck;
    try { ck = await api('vagabond.ho_so_tt.noi_dung_chuyen_khoan', { name: hs.ma }); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Không dựng được nội dung'); }
    busy(false);
    return go(function () { return scrNoiDungCK(hs, ck); });
  }
  /* CHON TAI KHOAN TREN HO SO DA LAP
     ------------------------------------------------------------------
     QT-31: o ngan hang phai la o CHON. Duong go tay ba o van con o duoi,
     nhung chi dung khi that su chua co Bank Account nao - go tay sai mot
     chu trong ten ngan hang la uy nhiem chi bi tra ve. */
  if (k === 'chontk') {
    busy(true);
    var dtk;
    try {
      dtk = hs.la_phieu_chi ? await api('vagabond.phieu_tra_truoc_app.ds_tk_nhan', { name: hs.ma })
        : await api('vagabond.ho_so_tt.ds_tk_hoan_ung', { nguoi: hs.nguoi_ung || hs.nha_cung_cap || '' });
    }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Không tải được danh sách tài khoản'); }
    busy(false);
    var ds = (dtk && dtk.tk) || [];
    if (hs.la_phieu_chi) return pvChonTkNhan(hs, ds);
    if (!ds.length) return baoTin('Chưa khai tài khoản ngân hàng nào cho người này. Nhờ Kế toán tạo tài khoản ngân hàng trên Desk, hoặc dùng nút Gõ tay.');
    var c = await hoiChon('Hoàn ứng vào tài khoản nào', 'Chọn tài khoản thì tên, số tài khoản và ngân hàng lấy nguyên từ hồ sơ ngân hàng, không lệch một chữ.',
      ds.map(function (x) { return { k: x.ma, icon: '🏦', nhan: x.nhan, mo_ta: x.ten || '' }; }));
    if (!c) return;
    busy(true);
    try { await api('vagabond.ho_so_tt.doi_tk_nhan', { name: hs.ma, tk_hoan: c }); busy(false); toast('Đã chọn tài khoản nhận'); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Lưu lỗi'); }
    return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  }
  if (k === 'chontkchi') {
    busy(true);
    var dsc;
    try { dsc = (await api('vagabond.ho_so_tt.ds_tk_chi', { name: hs.ma })).tk || []; }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Không tải được danh sách tài khoản'); }
    busy(false);
    if (!dsc.length) return baoTin('Chưa có tài khoản ngân hàng nào của công ty gắn với tài khoản sổ cái. Kế toán khai ở mục Tài khoản ngân hàng trên ERPNext rồi mở lại hồ sơ.');
    var cc = await hoiChon('Tiền đi từ tài khoản nào', 'Phiếu chi sẽ ghi Có đúng tài khoản này, và máy dò sao kê ở tài khoản này.',
      dsc.map(function (x) { return { k: x.ma, icon: '🏦', nhan: hsTenTk(x), mo_ta: 'Sổ cái ' + x.tk_so_cai }; }), (hs.nguon_chi || {}).ma);
    if (!cc) return;
    busy(true);
    try { await api('vagabond.ho_so_tt.chon_tk_chi', { name: hs.ma, tk_chi: cc }); busy(false); toast('Đã chọn tài khoản chi'); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa lưu được tài khoản chi'); }
    return go(function () { return scrHoSoTTView(hs.ma); }, true);
  }
  if (k === 'suatk') {
    var t1 = await hoiNhap('Tên người thụ hưởng (đúng như trên tài khoản ngân hàng):', hs.ten_nhan || hs.ten_ncc || '');
    if (t1 === null) return;
    var t2 = await hoiNhap('Số tài khoản:', hs.stk_nhan || '');
    if (t2 === null) return;
    var t3 = await hoiNhap('Ngân hàng (viết tắt cũng được, ví dụ ACB, MB, VCB):', hs.ngan_hang_nhan || '');
    if (t3 === null) return;
    busy(true);
    try { await api('vagabond.ho_so_tt.sua_tk_nhan', { name: hs.ma, ten_nhan: t1, stk_nhan: t2, ngan_hang_nhan: t3 }); busy(false); toast('Đã lưu tài khoản nhận'); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Lưu lỗi'); }
    return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  }
  if (k === 'xuatbo') {
    busy(true);
    var bo;
    try { bo = await api(hs._cuaDoc === 'duchi' ? 'vagabond.ho_so_tt.xuat_ho_so_duchi' : hs._cuaDoc === 'apptt' ? 'vagabond.ho_so_tt.xuat_ho_so_apptt' : 'vagabond.ho_so_tt.xuat_ho_so', { name: hs.ma }); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Xuất bộ hồ sơ lỗi'); }
    busy(false);
    bcTaiVe(bo.ten_file, bo.b64, 'application/pdf');
    return baoTin('Đã tải ' + bo.ten_file + '\n\nMột tệp PDF khổ A4 dọc gồm ' + bo.so_tep + ' phần, trang cuối là mục lục.' +
      ((bo.hong || []).length ? '\n\n⚠️ Còn ' + bo.hong.length + ' tệp chưa gộp được, xem trang mục lục:\n' + bo.hong.slice(0, 8).join('\n') : ''),
      'Xuất bộ hồ sơ');
  }
  if (k === 'xemto' && hs.la_phieu_chi) {
    window.open('/printview?doctype=Payment%20Entry&name=' + encodeURIComponent(hs.ma) + '&format=' + encodeURIComponent('Vagabond - Chứng từ thanh toán') + '&no_letterhead=0&_lang=vi', '_blank');
    return;
  }
  if (k === 'xemto') {
    busy(true);
    var t0;
    try { t0 = await api(hs._cuaDoc === 'duchi' ? 'vagabond.ho_so_tt.xem_to_app_duchi' : hs._cuaDoc === 'apptt' ? 'vagabond.ho_so_tt.xem_to_app_apptt' : 'vagabond.ho_so_tt.xem_to_app', { name: hs.ma }); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Không dựng được tờ'); }
    busy(false);
    var w0 = window.open('', '_blank');
    if (w0) { w0.document.write(t0.html); w0.document.close(); }
    else baoTin('Trình duyệt chặn cửa sổ mới. Vui lòng cho phép rồi bấm lại.');
    return;
  }
  if (k === 'sepay') {
    busy(true);
    var kq;
    try { kq = await api('vagabond.ho_so_tt.kiem_sepay', { name: hs.ma }); } catch (e) { busy(false); return baoTin((e && e.message) || 'Dò lỗi'); }
    busy(false);
    var x = (kq.rows || [])[0] || {};
    var gy = x.so_gd ? [] : (x.goi_y || []);
    if (gy.length) return hsGoiYKhongMa(hs, x, gy);
    return baoTin('Ngân hàng đã chi ' + money(x.da_chi) + ' / ' + money(x.tong_tien) + ' đ' +
      (x.so_gd ? '\n' + x.so_gd + ' giao dịch' + (x.ma_gd ? ', mã ' + x.ma_gd : '') + (x.ngay ? ', ngày ' + hsNgayVn(x.ngay) : '') +
        (x.theo_mau ? '\nKhớp theo mẫu sao kê đã nhớ của nhà cung cấp.' : '') : '\nChưa thấy giao dịch nào mang mã ' + hs.ma) +
      (x.du ? '\n\n✅ Đã đủ tiền, bấm Ghi nhận đã thanh toán được rồi.' : '\n\n⏳ Chưa đủ. Khi chuyển khoản nhớ ghi mã ' + hs.ma + ' vào nội dung để máy tự khớp.' +
        ' Trả qua tính năng thanh toán hoá đơn (điện, nước, internet) của app ngân hàng thì không ghi được mã: bấm Đối chiếu tay, tìm theo số tiền.'));
  }
  if (k === 'datra' || k === 'datra_lydo') {
    var lyDoSom = '';
    if (k === 'datra_lydo') {
      lyDoSom = await hoiNhap('Vì sao ghi nhận khi sao kê chưa khớp đủ? Ví dụ: ngân hàng trừ phí, lệnh chưa về sao kê. Hồ sơ vẫn cần UNC và sẽ nằm ở nhóm Chờ đối chiếu sau tới khi đối chiếu đủ.', '');
      if (lyDoSom === null) return;
      lyDoSom = String(lyDoSom || '').trim();
      if (!lyDoSom) return baoTin('Cần ghi lý do để kế toán theo dõi đối chiếu sau.');
    }
    if (!await xacNhan('Hoàn tất hồ sơ ' + money(hs.tong_tien) + ' đ cho ' + (hs.ten_ncc || hs.ncc) + '?\n\n' +
      'Máy kiểm các bút toán đã cấn và ghi phần tiền chuyển thêm nếu có. Không chuyển tiền thêm khi đã cấn đủ.')) return;
    if (Number(hs.da_tam_ung) > 0 && !await xacNhan(
      'Đã cấn ' + money(hs.da_tam_ung) + ' đ. Phần chuyển thêm là ' + money(hs.con_lai) + ' đ. Máy kiểm lại cả bút toán cấn và khoản chuyển thêm trước khi hoàn tất.')) return;
    var mgd = hs.ma_giao_dich || ''; /* Mã lấy từ danh mục sao kê, không gõ tự do. */
    busy(true);
    try {
      var kq2 = await api('vagabond.ho_so_tt.danh_dau_da_tra', { name: hs.ma, ma_giao_dich: mgd, ly_do_som: lyDoSom });
      busy(false);
      toast('Đã ghi nhận thanh toán' + (kq2.but_toan ? ' · bút toán ' + kq2.but_toan : ''), 4000);
      /* Thu bao di tu dong. Gui duoc thi bao mot dong, gui khong duoc thi
         noi ro vi sao de nguoi bam con gui tay, dung de im lang. */
      var th = kq2.thu || {};
      if (th.gui) toast('✉️ Đã gửi thư báo và uỷ nhiệm chi tới ' + th.toi, 5200);
      else if (th.vi_sao) baoTin(th.vi_sao, 'Chưa gửi được thư báo');
    } catch (e) { busy(false); return baoTin((e && e.message) || 'Ghi nhận lỗi'); }
    return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  }
  if (k === 'dinhunc') {
    var fu = await huChonTep();
    if (!fu) return;
    if (fu.size > 12 * 1024 * 1024) {
      return baoTin('Tệp nặng quá 12 MB nên máy không nhận. Vui lòng xuất lại bản PDF nhỏ hơn.', 'Tệp quá nặng');
    }
    busy(true);
    var tu;
    try { tu = await huUpTep(fu); }
    catch (e) { busy(false); return baoTin('Không tải tệp lên được: ' + ((e && e.message) || '')); }
    try {
      var kqUnc = await api('vagabond.tra_tien_app.dinh_unc', { name: hs.ma, tep: JSON.stringify([tu]) });
      busy(false);
      var cauUnc = hsCauTuGhi('Đã đính uỷ nhiệm chi', kqUnc && kqUnc.tu_ghi_nhan, hs.la_phieu_chi);
      if (cauUnc) baoTin(cauUnc);
      else toast('Đã đính uỷ nhiệm chi vào hồ sơ ' + hs.ma, 3800);
    } catch (e2) {
      busy(false);
      return baoTin(errMsg(e2) || 'Không đính được uỷ nhiệm chi.', 'Chưa đính được');
    }
    return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  }
  if (k === 'xemthu') {
    busy(true);
    var t;
    try { t = await api('vagabond.ho_so_tt.gui_email_ncc', { name: hs.ma, gui_that: 0 }); } catch (e) { busy(false); return baoTin((e && e.message) || 'Không dựng được thư'); }
    busy(false);
    var w = window.open('', '_blank');
    if (w) { w.document.write(t.html); w.document.close(); }
    else baoTin('Trình duyệt chặn cửa sổ mới. Vui lòng cho phép rồi bấm lại.');
    return;
  }
  if (k === 'guithuthu') {
    var toiThu = await hoiNhap('Gửi thử lá thư này tới email nào?', ((S && S.me && S.me.user) || ''));
    if (!toiThu) return;
    busy(true);
    try {
      await api('vagabond.ho_so_tt.gui_email_ncc', { name: hs.ma, email: toiThu, gui_that: 1, thu_nghiem: 1 });
      busy(false);
      toast('Đã xếp hàng gửi thử tới ' + toiThu + '. Thư có chữ GỬI THỬ ở tiêu đề.', 5200);
    } catch (e) { busy(false); return baoTin(errMsg(e) || 'Không gửi thử được'); }
    return;
  }
  if (k === 'guithu') {
    if (hs.email_da_gui || (hs.thu_bang_chung || []).length) return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
    var toi = await hoiNhap('Email nhận chính (các email NCC đã khai khác sẽ được CC)?', hs.email_ncc || '');
    if (!toi) return;
    busy(true);
    try { await api('vagabond.ho_so_tt.gui_email_ncc', { name: hs.ma, email: toi, gui_that: 1 }); busy(false); toast('Đã tiếp nhận. Xem hàng đợi để biết từng địa chỉ đã gửi hay chưa.', 3500); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Gửi thư lỗi'); }
    return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  }
  var ly = '';
  if (k === 'tu_choi') {
    ly = await hoiNhap('Từ chối vì sao? (bắt buộc, để người lập còn biết sửa gì)', '') || '';
    if (!ly.trim()) return;
  }
  if (k === 'huy' && !await xacNhan('Huỷ hồ sơ ' + hs.ma + '?')) return;
  if (k === 'gd' && !await xacNhan('Giám đốc duyệt chi ' + money(hs.tong_tien) + ' đ cho ' + (hs.ten_ncc || hs.ncc) + '?' + raMotCau(hs.ra) +
    (hs.loai === 'Hoan ung' ? '\n\nDuyệt xong máy sẽ lập hoá đơn mua cho từng khoản trong hồ sơ. Đây là lúc số liệu vào sổ.' : '') +
    '\n\nNếu kế toán đã chuyển tiền, đã đính uỷ nhiệm chi và sao kê ngân hàng mang mã hồ sơ đúng số tiền, máy ghi nhận Đã thanh toán luôn.')) return;
  busy(true);
  var kqDuyet = null;
  try { kqDuyet = await api('vagabond.ho_so_tt.duyet', { name: hs.ma, buoc: k, ly_do: ly }); busy(false); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Lỗi'); }
  /* v727: giám đốc duyệt hồ sơ mà kế toán đã chuyển tiền thì máy tự ghi nhận. */
  var tuGhi = (kqDuyet && kqDuyet.tu_ghi_nhan) || null;
  var cauTuGhi = hsCauTuGhi('Đã duyệt', tuGhi);
  if (cauTuGhi) baoTin(cauTuGhi);
  else toast('Đã cập nhật');
  hsMoDong = {};
  go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
}

/* ---------- Noi dung chuyen khoan cho file lo cua MB ----------
   Anh Viet 13/08/2026: "generate ra stk, ten nguoi thu huong, noi dung
   chuyen khoan (kem ma) de chi Dung chi viec copy paste vao file chuyen
   khoan theo lo cua MB". Moi o mot nut copy rieng, cong mot nut copy ca
   dong da ngan cach bang Tab - dan thang vao Excel la moi cot mot o. */
async function scrNoiDungCK(hs, ck) {
  var o = function (nhan, gt, khoa) {
    return '<div style="padding:10px 0;border-bottom:1px solid #eef2f5">' +
      '<div style="font-size:11.5px;color:#6b7280;font-weight:700;letter-spacing:.3px">' + nhan + '</div>' +
      '<div style="display:flex;gap:8px;align-items:center;margin-top:3px">' +
      '<b style="flex:1 1 auto;min-width:0;font-size:14.5px;word-break:break-word;overflow-wrap:anywhere">' + h(gt || '(chưa có)') + '</b>' +
      (gt ? '<button class="btn gh" aria-label="Chép" data-ckc="' + khoa + '" style="flex:0 0 auto;width:auto;margin:0;padding:5px 11px;font-size:12px;white-space:nowrap">📋</button>' : '') +
      '</div></div>';
  };
  var html = '<div class="card" style="padding:12px 14px;font-size:13px;line-height:1.6;color:#374151">' +
    'Copy từng ô, hoặc bấm <b>Copy cả dòng</b> rồi dán thẳng vào file chuyển khoản theo lô của MB.<br>' +
    'Nội dung có sẵn mã <b>' + h(hs.ma) + '</b>: chuyển xong máy dò SePay là tự khớp, khỏi đối chiếu tay.</div>';

  if ((ck.thieu || []).length) {
    html += '<div class="card" style="padding:12px 14px;background:#fef2f2;border:1.5px solid #fecaca;font-size:13px;color:#991b1b">' +
      '⚠️ Còn thiếu ' + ck.thieu.join(' và ') + '. ' + (hs.la_phieu_chi ? 'Khai ở màn Nhà cung cấp, mục Tài khoản nhận tiền, rồi bấm <b>🏦 Chọn TK nhận</b> trên phiếu.'
        : 'Bấm <b>✏️ Sửa TK</b> ở màn hồ sơ để điền, hoặc khai vào Tài khoản ngân hàng của nhà cung cấp bên Next.') + '</div>';
  }

  html += '<div class="card" style="padding:2px 14px 10px">' +
    o('SỐ TÀI KHOẢN', ck.stk, 'stk') +
    o('TÊN NGƯỜI THỤ HƯỞNG', ck.ten_nhan_ck, 'ten') +
    o('NGÂN HÀNG', ck.ngan_hang, 'nh') +
    o('SỐ TIỀN', String(Math.round(ck.so_tien)), 'tien') +
    o('NỘI DUNG CHUYỂN KHOẢN', ck.noi_dung, 'nd') +
    '</div>';

  html += '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
    '<div style="font-size:11.5px;color:#0f766e;font-weight:800">SỐ TIỀN CHUYỂN</div>' +
    '<div style="font-size:24px;font-weight:800;color:#0f766e;margin-top:2px">' + money(ck.so_tien) + ' đ</div>' +
    (Number(ck.da_tam_ung) > 0 ? '<div style="font-size:12.5px;color:#0f766e;margin-top:3px">Tổng hồ sơ ' + money(ck.tong_tien) + ' đ, đã trừ tạm ứng ' + money(ck.da_tam_ung) + ' đ</div>' : '') +
    '</div>';

  var foot = '<div style="display:flex;gap:8px">' +
    '<button class="btn" id="ckDong" style="flex:2">📋 Copy cả dòng cho file MB</button>' +
    '<button class="btn gh" id="ckVe" style="flex:1">← Về hồ sơ</button></div>';
  var b = frame('Nội dung chuyển khoản', html, { footer: foot });

  var BANG = { stk: [ck.stk, 'số tài khoản'], ten: [ck.ten_nhan_ck, 'tên thụ hưởng'], nh: [ck.ngan_hang, 'ngân hàng'], tien: [String(Math.round(ck.so_tien)), 'số tiền'], nd: [ck.noi_dung, 'nội dung'] };
  b.addEventListener('click', function (e) {
    var el = e.target.closest('[data-ckc]'); if (!el) return;
    var x = BANG[el.getAttribute('data-ckc')];
    if (x) hsCopy(x[0], x[1]);
  });
  document.getElementById('ckDong').onclick = function () { hsCopy(ck.dong_mb, 'cả dòng (' + ck.cot.join(', ') + ')'); };
  document.getElementById('ckVe').onclick = function () { go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }); };
}



/* ============================================================================
   SIẾT HỒ SƠ HOÀN ỨNG: loại chứng từ, tệp chứng từ, nối phiếu nội bộ
   ============================================================================

   Anh Việt 22/08/2026: *"Luồng 'Hoàn ứng không hóa đơn' hiện tại đang có rủi
   ro gian lận cao. Kế toán trưởng yêu cầu siết chặt hồ sơ, bắt buộc phải có
   chứng từ đính kèm"*.

   Lỗ hổng thật: một dòng hoàn ứng chỉ cần nội dung, số tiền và mã giao dịch.
   Mã giao dịch chứng minh TIỀN ĐÃ ĐI, không chứng minh tiền đi mua cái gì.

   Ba thứ thêm vào, tất cả gắn theo TỪNG DÒNG chứ không phải cả hồ sơ, vì một
   hồ sơ hoàn ứng gom hàng chục khoản của nhiều người bán. Đính một xấp ảnh
   vào hồ sơ thì kế toán vẫn phải ngồi đoán ảnh nào của khoản nào.

   Tệp tải lên NGAY lúc bấm, không đợi tới lúc lưu hồ sơ: máy chủ trả về mã
   tệp, dòng giữ mã đó. Làm vậy để ảnh chụp xong là thấy ngay hình thu nhỏ,
   và để lỗi mạng lộ ra tại chỗ chứ không đợi tới lúc bấm Lập rồi mới đổ. */

var HU_DM_CT = null;   /* danh mục loại chứng từ, tải một lần rồi giữ */

async function huLayDmCt() {
  if (!HU_DM_CT) {
    var kq = await api('vagabond.ho_so_tt.ds_loai_chung_tu', {});
    HU_DM_CT = (kq && kq.ds) || [];
  }
  return HU_DM_CT;
}

/* ---------- Cột 1: loại chứng từ ---------- */

function huOLoaiCt(x, i) {
  var co = (x.loai_chung_tu || '').trim();
  return '<td style="padding:7px 8px">' +
    '<div data-hulct="' + i + '" style="cursor:pointer;border:1.5px solid ' +
    (co ? '#99f6e4' : '#e5e7eb') + ';background:' + (co ? '#f0fdfa' : '#fff') +
    ';border-radius:8px;padding:5px 8px;font-size:11.5px;color:' +
    (co ? '#0f766e' : '#9ca3af') + ';font-weight:' + (co ? '700' : '500') +
    ';white-space:nowrap;display:flex;align-items:center;gap:5px">' +
    '<span style="flex:1;overflow:hidden;text-overflow:ellipsis;max-width:120px">' +
    h(co || 'Chọn loại') + '</span><span style="font-size:9px">▾</span></div></td>';
}

async function huChonLoaiCt(i) {
  var ds;
  busy(true);
  try { ds = await huLayDmCt(); } catch (e) {
    busy(false); return baoTin(errMsg(e) || 'Chưa đọc được danh mục chứng từ.', 'Lỗi');
  }
  busy(false);
  if (!ds.length) return baoTin('Danh mục loại chứng từ đang trống. Báo bộ phận kỹ thuật để nạp lại.', 'Chưa có dữ liệu');
  sheet('Loại chứng từ · ' + ds.length + ' loại',
    ds.map(function (r) {
      return {
        value: r.ma, label: r.ten,
        phu: (r.bat_buoc_tep ? 'bắt buộc có tệp' : 'không bắt buộc tệp') +
             (r.vat ? ' · hoá đơn VAT' : '') + (r.mo_ta ? ' · ' + r.mo_ta : ''),
        tim: r.ten
      };
    }),
    huDong[i] ? (huDong[i].loai_chung_tu || '') : '',
    function (it) {
      if (!huDong[i]) return;
      huDong[i].loai_chung_tu = it.value;
      go(huManHienTai(), true);
    }, true);
}

/* ---------- Cột 2: tệp chứng từ, hiện hình thu nhỏ ----------

   Kế toán nhìn lướt bảng là biết dòng nào đã có giấy tờ, dòng nào chưa. Chữ
   "đã có 2 tệp" không làm được việc đó bằng hai cái hình nhỏ. */

function huOTep(x, i) {
  var ds = x.tep || [];
  var o = '<td style="padding:7px 8px;white-space:nowrap">';
  if (ds.length) {
    /* Chua nut X vao goc tung o (anh Viet 24/08/2026). Truoc do phai cham
       vao chinh o anh moi go duoc, khong ai doan ra: ke toan dinh nham mot
       to roi ngoi tim nut go. Nay cham vao anh la MO ra xem, cham vao X moi
       go - hai viec khac nhau thi hai cho bam khac nhau. */
    o += '<div style="display:flex;gap:9px 7px;align-items:center;flex-wrap:wrap;max-width:150px;padding-top:5px">';
    ds.slice(0, 3).forEach(function (t) {
      o += oTep({
        url: t.url, ten: t.ten, anh: t.la_anh, co: 38,
        mo: 'data-huxemtep="' + h(t.url) + '"',
        go: 'data-hugotep="' + i + '|' + h(t.ma) + '"'
      });
    });
    if (ds.length > 3) {
      o += '<span style="font-size:11px;color:#6b7280">+' + (ds.length - 3) + '</span>';
    }
    o += '<span data-hutep="' + i + '" style="cursor:pointer;font-size:16px;color:#0f766e;padding:0 3px">＋</span>';
    o += '</div>';
  } else {
    o += '<div data-hutep="' + i + '" style="cursor:pointer;border:1.5px dashed #fca5a5;background:#fef2f2;' +
      'border-radius:8px;padding:6px 8px;font-size:11.5px;color:#b91c1c;font-weight:700;text-align:center">' +
      '📎 Tải bản thể hiện / chứng từ</div>';
  }
  return o + '</td>';
}

async function huThemTepDong(i) {
  if (!huDong[i]) return;
  var f = await huChonTep();
  if (!f) return;
  if (f.size > 12 * 1024 * 1024) {
    return toast('Tệp nặng quá 12 MB nên máy không nhận. Vui lòng chụp lại nhỏ hơn.', 5500);
  }
  busy(true);
  var t;
  try { t = await huUpTep(f); }
  catch (e) { busy(false); return toast('Không tải tệp lên được: ' + ((e && e.message) || ''), 6500); }
  busy(false);
  var ten = t.ten || '';
  var duoi = ten.indexOf('.') >= 0 ? ten.split('.').pop().toLowerCase() : '';
  huDong[i].tep = (huDong[i].tep || []).concat([{
    ma: t.ma, ten: ten, url: t.url,
    la_anh: ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'].indexOf(duoi) >= 0 ? 1 : 0
  }]);
  toast('Đã đính ' + ten + ' vào khoản số ' + (i + 1), 3000);
  go(huManHienTai(), true);
}

async function huGoTepDong(i, ma) {
  if (!huDong[i]) return;
  var ds = huDong[i].tep || [];
  var t = ds.filter(function (x) { return x.ma === ma; })[0];
  var ok = await xacNhan('Gỡ "' + ((t && t.ten) || ma) + '" khỏi khoản số ' + (i + 1) + '?',
    'Gỡ chứng từ', 'Gỡ');
  if (!ok) return;
  huDong[i].tep = ds.filter(function (x) { return x.ma !== ma; });
  go(huManHienTai(), true);
}

/* ---------- Cột 3: nối phiếu thanh toán nội bộ ----------

   Khoản nào quản lý đã lập phiếu và đã được duyệt thì không việc gì phải
   khai lại từ đầu. Bấm một nút, máy kéo số tiền, nội dung và TẤT CẢ tệp của
   phiếu đó sang dòng này.

   Chỉ hiện phiếu đã duyệt và CHƯA nối hồ sơ nào. Một phiếu nối hai lần là
   công ty trả tiền hai lần cho cùng một khoản, nên backend chặn thêm lần
   nữa lúc ghi chứ không tin mỗi màn hình. */

function huOPhieu(x, i) {
  var co = (x.de_nghi_chi || '').trim();
  return '<td style="padding:7px 8px;white-space:nowrap">' +
    '<div data-huphieu="' + i + '" style="cursor:pointer;border:1.5px solid ' +
    (co ? '#c7d2fe' : '#e5e7eb') + ';background:' + (co ? '#eef2ff' : '#fff') +
    ';border-radius:8px;padding:5px 8px;font-size:11.5px;color:' +
    (co ? '#4338ca' : '#6b7280') + ';font-weight:' + (co ? '700' : '500') + '">' +
    (co ? '🔗 ' + h(co) : '🔗 Nối phiếu') + '</div></td>';
}

async function huNoiPhieuNoiBo(i) {
  if (!huDong[i]) return;
  busy(true);
  var kq;
  try { kq = await api('vagabond.ho_so_tt.ds_phieu_noi_bo', { so_tien: huDong[i].so_tien || 0, noi_dung: huDong[i].noi_dung || '', ma_giao_dich: huDong[i].ma_giao_dich || '' }); }
  catch (e) { busy(false); return baoTin(errMsg(e) || 'Chưa đọc được danh sách phiếu.', 'Lỗi'); }
  busy(false);
  /* Doc kq.loi TRUOC. May chu tra {ds: [], loi: "..."} khi doc bang hong,
     ma cau "khong co phieu nao" thi Uyen tin la quan ly chua lap phieu roi
     go tay lai toan bo khoan chi - dung duong sinh ra chi hai lan. */
  if (kq && kq.loi) {
    return baoTin(kq.loi + '\n\nĐây là lỗi đọc dữ liệu, KHÔNG phải là không có phiếu. ' +
      'Thử lại sau một phút, còn nếu vẫn vậy thì báo quản trị hệ thống, đừng gõ tay lại khoản đã có phiếu.',
      'Chưa đọc được danh sách');
  }
  var ds = (kq && kq.ds) || [];
  if (!ds.length) {
    return baoTin('Không có phiếu thanh toán nội bộ nào đã duyệt mà chưa nối hồ sơ.\n\n' +
      'Phiếu còn nháp hoặc đang chờ duyệt thì chưa nối được, và phiếu đã nối vào hồ sơ ' +
      'khác cũng không hiện ra ở đây để tránh trả tiền hai lần.', 'Chưa có phiếu nào');
  }
  /* Phieu da noi o mot dong KHAC cua chinh to nay thi phai noi ro ra.
     Bang chon truoc day khong danh dau gi, nen chon nham cung mot phieu cho
     hai dong la chuyen thuong, va moi lan nhan lai de so tien phieu len
     dong - tong ho so doi len dung mot lan so tien do. May chu nay da chan
     (`_soi_phieu_noi_bo`), nhung chan o day thi nguoi ta khong mat cong go
     xong 12 dong roi moi bi tra ve. */
  var daDung = {};
  huDong.forEach(function (d, j) {
    var m = (d && d.de_nghi_chi || '').trim();
    if (m && j !== i) daDung[m] = j + 1;
  });
  sheet('Phiếu thanh toán nội bộ · ' + ds.length + ' phiếu',
    ds.map(function (r) {
      var oDong = daDung[r.ma];
      return {
        value: r.ma,
        label: (oDong ? '⚠️ ' : '') + r.ten + ' · ' + money(r.so_tien) + ' đ',
        phu: (r.goi_y ? r.goi_y + ' · ' : '') + (oDong ? 'ĐÃ NỐI Ở KHOẢN SỐ ' + oDong + ' · ' : '') +
             r.ma + ' · ' + (r.nguoi_ten || r.nguoi_tao) + ' · ' + hsNgayVn(r.ngay) +
             ' · ' + r.trang_thai + (r.so_tep ? ' · ' + r.so_tep + ' tệp' : ' · chưa có tệp'),
        tim: r.ma + ' ' + r.ten + ' ' + (r.nguoi_ten || '') + ' ' + (r.dien_giai || '')
      };
    }), huDong[i].de_nghi_chi || '',
    function (it) { huXemVaNoiPhieu(i, it.value); }, true);
}

async function huXemVaNoiPhieu(i, ma) {
  var oDong = -1;
  huDong.forEach(function (d, j) {
    if (j !== i && (d && d.de_nghi_chi || '').trim() === ma) oDong = j + 1;
  });
  if (oDong > 0) {
    return baoTin('Phiếu ' + ma + ' đã nối vào khoản số ' + oDong + ' của hồ sơ này rồi.\n\n' +
      'Mỗi phiếu chỉ nối được một lần. Nối hai lần là tổng hồ sơ dôi lên đúng một lần ' +
      'số tiền của phiếu, mà người duyệt không nhìn ra vì màn hồ sơ không hiện mã phiếu.',
      'Phiếu đã dùng rồi');
  }
  busy(true);
  var p;
  try { p = await api('vagabond.ho_so_tt.xem_phieu_noi_bo', { phieu: ma }); }
  catch (e) { busy(false); return baoTin(errMsg(e) || 'Không đọc được phiếu này.', 'Không nối được'); }
  busy(false);
  var cu = huDong[i] || {};
  var doiTien = Number(cu.so_tien || 0) > 0 && Math.abs(Number(cu.so_tien) - Number(p.so_tien)) > 1;
  var noi = '<div class="card" style="padding:0"><div class="kv"><span>Phiếu</span><b>' + h(p.ma) + '</b></div>' +
    '<div class="kv"><span>Nội dung</span><b style="text-align:right">' + h(p.noi_dung) + '</b></div>' +
    '<div class="kv"><span>Số tiền</span><b>' + money(p.so_tien) + ' đ</b></div>' +
    '<div class="kv"><span>Người lập</span><b>' + h(p.nguoi_ten || p.nguoi_tao) + '</b></div>' +
    '<div class="kv"><span>Trạng thái</span><b>' + h(p.trang_thai) + '</b></div>' +
    '<div class="kv"><span>Tệp đính kèm</span><b>' + ((p.tep || []).length || 'chưa có') + '</b></div></div>';
  if ((p.tep || []).length) {
    noi += '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:10px">' +
      p.tep.map(function (t) {
        return '<img src="' + h(t.url) + '" style="width:54px;height:54px;object-fit:cover;border-radius:8px;border:1px solid #d1d5db">';
      }).join('') + '</div>';
  }
  noi += '<div style="font-size:12.5px;color:#5a6070;line-height:1.55;margin-top:12px">' +
    'Nhận thì máy đắp <b>số tiền, nội dung và toàn bộ tệp</b> của phiếu này vào khoản số ' +
    (i + 1) + '.' +
    (doiTien
      ? '<div style="color:#b45309;margin-top:6px"><b>Khoản này đang ghi ' + money(cu.so_tien) +
        ' đ, phiếu ghi ' + money(p.so_tien) + ' đ.</b> Nhận thì số của phiếu đè lên số đang có.</div>'
      : '') +
    '</div>';
  var hop = hopKhung('Nối phiếu ' + p.ma, noi,
    '<button class="btn gh" data-hpdong style="flex:1">Thôi</button>' +
    '<button class="btn" data-hpok style="flex:2">Nhận vào khoản ' + (i + 1) + '</button>');
  hop.box.querySelector('.x').onclick = hop.dong;
  hop.ov.onclick = function (e) {
    if (e.target === hop.ov || e.target.closest('[data-hpdong]')) return hop.dong();
    if (!e.target.closest('[data-hpok]')) return;
    hop.dong();
    var d = huDong[i];
    d.de_nghi_chi = p.ma;
    d.so_tien = Number(p.so_tien) || d.so_tien;
    if (p.noi_dung) d.noi_dung = p.noi_dung;
    if (p.ben_ban && !d.ben_ban) d.ben_ban = p.ben_ban;
    if (p.so_hoa_don && !d.so_hd_ncc) d.so_hd_ncc = p.so_hoa_don;
    if (p.loai_chung_tu && !d.loai_chung_tu) d.loai_chung_tu = p.loai_chung_tu;
    if (p.co_vat) d.co_vat = 1;
    var daCo = (d.tep || []).map(function (t) { return t.ma; });
    (p.tep || []).forEach(function (t) {
      if (daCo.indexOf(t.ma) >= 0) return;
      var ten = t.ten || '';
      var duoi = ten.indexOf('.') >= 0 ? ten.split('.').pop().toLowerCase() : '';
      d.tep = (d.tep || []).concat([{
        ma: t.ma, ten: ten, url: t.url,
        la_anh: ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'].indexOf(duoi) >= 0 ? 1 : 0
      }]);
    });
    toast('Đã nối phiếu ' + p.ma + ' vào khoản số ' + (i + 1), 3600);
    go(scrHoanUngTao, true);
  };
}

/* Gửi lên máy chủ thì chỉ cần MÃ tệp, phần tên và đường dẫn là để vẽ màn
   hình. Gửi cả cục cũng không sai nhưng nặng vô ích khi hồ sơ ba chục dòng. */
/* ---------- Bảng khoản chi: gõ thẳng trên dòng, kiểu Excel ----------

Anh Việt 24/08/2026: *"Cách nhập liệu bằng form rời bên dưới đang làm Kế
toán mất thời gian. Sửa lại logic nút 'Gõ tay': Khi bấm vào nút này, hệ
thống sẽ sinh ra một dòng trắng trực tiếp ngay trên bảng (Grid/Table) phía
trên. Cho phép user nhập liệu (Inline Editing) số tiền, nội dung, chọn
chứng từ... trực tiếp ngay trên dòng hàng đó, giống hệt thao tác trên
Excel."*

Cách cũ là một chuỗi bảy tám hộp thoại nối đuôi nhau: nội dung, số tiền,
ngày, số hoá đơn, bên bán, loại chi, hoá đơn VAT, tài khoản Nợ. Bấm Huỷ ở
bước thứ bảy là mất sạch sáu bước trước. Một xấp hai mươi tờ hoá đơn là một
trăm sáu mươi lần chạm.

BA ĐIỀU PHẢI GIỮ, không thì mất chữ đang gõ:

  1. Ô nhập ghi thẳng vào `huDong[i]` ngay lúc gõ (`oninput`), không đợi.
  2. Gõ chữ TUYỆT ĐỐI không vẽ lại màn. Vẽ lại là ô mất tiêu điểm, bàn phím
     điện thoại tụt xuống, và con trỏ nhảy về đầu ô. Uyên gặp đúng cảnh đó
     ở màn duyệt mua hàng ngày 21/08/2026.
  3. Những thứ phải mở hộp thoại (loại chứng từ, tệp, phiếu nội bộ, tài
     khoản Nợ) thì được vẽ lại, vì lúc đó ô nhập đã ghi xong vào mảng rồi.

Tổng tiền ở đầu màn không nằm trong bảng nên không được vẽ lại: cập nhật
riêng bằng `huCapNhatTong`, không thì gõ số xong nhìn lên vẫn thấy số cũ. */

var huSuaO = -1;

function huLaTkct() { return huMode === 'tkct'; }

/* Một ô nhập trong dòng đang sửa. `khoa` là tên trường trong huDong[i]. */
function huONhap(i, khoa, gt, opt) {
  opt = opt || {};
  return '<input data-hug="' + i + '|' + h(khoa) + '"' +
    ' type="' + (opt.kieu || 'text') + '"' +
    (opt.kieu === 'number' ? ' inputmode="numeric" step="any"' : '') +
    ' value="' + h(gt == null ? '' : gt) + '"' +
    ' placeholder="' + h(opt.ph || '') + '"' +
    ' style="width:100%;box-sizing:border-box;border:1.5px solid #99f6e4;border-radius:7px;' +
    'padding:6px 7px;font-size:' + (opt.co || '12.5') + 'px;font-weight:' + (opt.dam ? '700' : '400') +
    ';background:#f0fdfa;color:#0f172a' + (opt.phai ? ';text-align:right' : '') + '">';
}

function huChipNho(thuoc_tinh, nhan, dang_bat) {
  return '<span ' + thuoc_tinh + ' style="cursor:pointer;display:inline-block;padding:3px 8px;' +
    'border-radius:11px;font-size:11px;font-weight:700;border:1.5px solid ' +
    (dang_bat ? '#0e7490;background:#cffafe;color:#0e7490' : '#e5e7eb;background:#fff;color:#9ca3af') +
    '">' + h(nhan) + '</span>';
}

/* Cột Tài khoản Nợ, chỉ có ở màn Chi từ TK công ty. */
function huOTkNo(x, i) {
  var co = (x.tk_no || '').trim();
  return '<td style="padding:7px 8px">' +
    '<div data-hutkno="' + i + '" style="cursor:pointer;border:1.5px solid ' +
    (co ? '#99f6e4' : '#fca5a5') + ';background:' + (co ? '#f0fdfa' : '#fef2f2') +
    ';border-radius:8px;padding:5px 8px;font-size:11.5px;color:' + (co ? '#0f766e' : '#b91c1c') +
    ';font-weight:700;white-space:nowrap">' + h(co || '⚠️ chọn TK Nợ') + '</div></td>';
}

function huODong(x, i) {
  var sua = i === huSuaO;
  var o = '<tr data-hux="' + i + '" style="border-top:1px solid #eef2f5;cursor:pointer' +
    (sua ? ';background:#f0fdfa' : '') + '">';
  o += '<td style="padding:9px 10px;color:#6b7280">' + (i + 1) + '</td>';

  if (!sua) {
    o += '<td style="padding:9px 10px;white-space:nowrap">' + (hsNgayVn(x.ngay_hd) || '-') + '</td>'
      + '<td style="padding:9px 10px">' + h(x.noi_dung || '(chưa ghi)')
      + (x.so_hd_ncc ? '<br><span style="color:#6b7280;font-size:11.5px">HĐ ' + h(x.so_hd_ncc) + '</span>' : '')
      + (x.ben_ban ? '<br><span style="color:#6b7280;font-size:11.5px">' + h(x.ben_ban) + '</span>' : '')
      + '<br><span style="font-size:11.5px;color:' + (x.co_vat ? '#0e7490' : '#92400e') + '">'
      + (x.co_vat ? '🧾 có hoá đơn VAT' : '📄 không hoá đơn') + (x.loai_chi ? ' · ' + h(x.loai_chi) : '') + '</span></td>';
  } else {
    o += '<td style="padding:7px 8px;min-width:118px">' + huONhap(i, 'ngay_hd', x.ngay_hd, { kieu: 'date' }) + '</td>'
      + '<td style="padding:7px 8px;min-width:230px">'
      + huONhap(i, 'noi_dung', x.noi_dung, { ph: 'Nội dung chi (mua gì, sửa gì)', dam: 1, co: '13.5' })
      + '<div style="display:flex;gap:5px;margin-top:5px">'
      + '<div style="flex:1">' + huONhap(i, 'so_hd_ncc', x.so_hd_ncc, { ph: 'Số hoá đơn' }) + '</div>'
      + '<div style="flex:1">' + huONhap(i, 'ben_ban', x.ben_ban, { ph: 'Bên bán' }) + '</div></div>'
      + '<div style="display:flex;gap:5px;margin-top:6px;flex-wrap:wrap;align-items:center">'
      + (huLaTkct() ? huChipNho('data-huchohd="' + i + '"', 'Hóa đơn đến sau thanh toán', !!x.cho_hoa_don) : '')
      + huChipNho('data-huvat="' + i + '"', x.co_vat ? '🧾 có hoá đơn VAT' : '📄 không hoá đơn', !!x.co_vat)
      + huChipNho('data-hulc="' + i + '"', x.loai_chi ? '📦 ' + x.loai_chi : '📦 Loại chi', !!x.loai_chi)
      + huChipNho('data-hugy="' + i + '"', '💡 Khoản hay gặp', false)
      + '</div></td>';
  }

  o += huOLoaiCt(x, i) + huOTep(x, i);
  if (huLaTkct()) o += huOTkNo(x, i); else o += huOPhieu(x, i);

  if (!sua) {
    o += '<td style="padding:9px 10px;text-align:right;white-space:nowrap;font-weight:700">' + money(x.so_tien) + '</td>';
  } else {
    o += '<td style="padding:7px 8px;min-width:120px">' +
      huONhap(i, 'so_tien', x.so_tien || '', { kieu: 'number', ph: '0', dam: 1, phai: 1, co: '14' }) + '</td>';
  }

  if (!huLaTkct()) {
    o += sua
      ? '<td style="padding:7px 8px;min-width:130px">' + huONhap(i, 'ma_giao_dich', x.ma_giao_dich, { ph: 'Mã giao dịch' }) + '</td>'
      : '<td style="padding:9px 10px;white-space:nowrap;font-size:11.5px;color:' + (x.ma_giao_dich ? '#0e7490' : '#b45309') + '">'
        + (x.ma_giao_dich ? h(x.ma_giao_dich) : '⚠️ chưa gắn') + '</td>';
  }

  o += huOXoa(i, sua);
  return o + '</tr>';
}

/* Cả bảng. Dùng chung cho màn Hoàn ứng và màn Chi từ TK công ty: hai màn
   khác nhau ở hai cột (bên kia có Phiếu nội bộ và Mã giao dịch, bên này có
   Tài khoản Nợ), còn lại giống hệt. Trước đây mỗi màn tự vẽ một bảng riêng,
   nên cột Chứng từ chỉ có ở màn Hoàn ứng - đúng cái anh Việt yêu cầu sửa. */
function huVeBang() {
  var tkct = huLaTkct();
  var cot = ['STT', 'Ngày mua', 'Nội dung', 'Loại chứng từ', 'Chứng từ',
    tkct ? 'Tài khoản Nợ' : 'Phiếu nội bộ', 'Số tiền'];
  if (!tkct) cot.push('Mã giao dịch');
  cot.push('Xoá');
  var html = hsoKhoi('Các khoản đã chi · bấm một dòng để sửa ngay trên dòng đó')
    + '<div class="card" style="padding:0;overflow-x:auto">'
    + '<table style="width:100%;border-collapse:collapse;font-size:12.5px;min-width:' + (tkct ? '820' : '900') + 'px">'
    + '<tr style="background:#f8fafc;color:#6b7280;font-size:11.5px;text-align:left">'
    + cot.map(function (c) {
      return '<th style="padding:8px 10px;font-weight:700' +
        (c === 'Số tiền' ? ';text-align:right' : (c === 'Xoá' ? ';text-align:center' : '')) + '">' + h(c) + '</th>';
    }).join('') + '</tr>';
  if (!huDong.length) {
    html += '<tr><td colspan="' + cot.length + '" style="padding:24px;text-align:center;color:#6b7280">' +
      'Chưa có khoản nào. Bấm <b>➕ Gõ tay</b> ở dưới để thêm một dòng trắng.</td></tr>';
  }
  huDong.forEach(function (x, i) { html += huODong(x, i); });
  return html + '</table></div>';
}

/* Thêm một dòng trắng rồi mở luôn nó ra cho gõ. */
function huThemDongTrong() {
  huDong.push({
    ngay_hd: today(), so_hd_ncc: '', noi_dung: '', ben_ban: '',
    loai_chi: 'Hang hoa', co_vat: 0, so_tien: 0, tk_no: '',
    ma_giao_dich: '', ghi_chu: '', tep: [],
    /* v526: dang lap "Hoa don den sau" thi khoan moi cung cho hoa don. */
    cho_hoa_don: (huLaTkct() && huVeSau) ? 1 : 0
  });
  huSuaO = huDong.length - 1;
  go(huManHienTai(), true);
  /* Đưa con trỏ vào ô Nội dung của dòng vừa thêm, để gõ được ngay mà không
     phải chạm thêm một lần nữa. Đợi một nhịp cho màn vẽ xong. */
  setTimeout(function () {
    var o = document.querySelector('[data-hug="' + huSuaO + '|noi_dung"]');
    if (o) o.focus();
  }, 60);
}

function huCapNhatTong() {
  var a = document.getElementById('huTongTien');
  if (a) a.textContent = money(huTong()) + ' đ';
  var b2 = document.getElementById('huConLai');
  if (b2) b2.textContent = money(huTong() - Number(huTamUng)) + ' đ';
  var c = document.getElementById('huSoKhoan');
  if (c) c.textContent = huDong.length + ' khoản';
}

/* Nối sự kiện cho bảng. Gọi một lần sau khi frame() đã dựng xong màn. */
function huNoiBang(b) {
  /* Gõ chữ: ghi thẳng vào mảng, KHÔNG vẽ lại. Xem ghi chú đầu mục. */
  b.addEventListener('input', function (e) {
    var el = e.target.closest ? e.target.closest('[data-hug]') : null;
    if (!el) return;
    var p = String(el.getAttribute('data-hug')).split('|');
    var i = +p[0], k = p[1];
    if (!huDong[i]) return;
    huDong[i][k] = k === 'so_tien'
      ? Math.max(0, Number(String(el.value).replace(/[^0-9.]/g, '')) || 0)
      : el.value;
    if (k === 'so_tien') huCapNhatTong();
  });

  b.addEventListener('click', function (e) {
    /* Ô nhập nằm trong dòng, mà cả dòng lại là nút mở dòng khác. Chạm vào ô
       nhập không được coi là chạm vào dòng, không thì bấm vào ô là đóng
       dòng đang gõ lại. */
    if (e.target.closest('[data-hug]')) return;

    var n = e.target.closest('[data-huchohd],[data-hulct],[data-hutep],[data-huphieu],[data-hugotep],' +
      '[data-huxoa],[data-huxong],[data-huvat],[data-hulc],[data-hugy],[data-hutkno],[data-huxemtep]');
    if (n) {
      e.stopPropagation();
      if (n.hasAttribute('data-huxemtep')) {
        var u = n.getAttribute('data-huxemtep');
        if (u) window.open(u, '_blank');
        return;
      }
      if (n.hasAttribute('data-huxoa')) return huXoaDong(+n.getAttribute('data-huxoa'));
      if (n.hasAttribute('data-huxong')) { huSuaO = -1; return go(huManHienTai(), true); }
      if (n.hasAttribute('data-huchohd')) {
        var ihd = +n.getAttribute('data-huchohd');
        huDong[ihd].cho_hoa_don = huDong[ihd].cho_hoa_don ? 0 : 1;
        return go(huManHienTai(), true);
      }
      if (n.hasAttribute('data-huvat')) {
        var iv = +n.getAttribute('data-huvat');
        if (huDong[iv]) huDong[iv].co_vat = huDong[iv].co_vat ? 0 : 1;
        return go(huManHienTai(), true);
      }
      if (n.hasAttribute('data-hulc')) return huChonLoaiChi(+n.getAttribute('data-hulc'));
      if (n.hasAttribute('data-hugy')) return huChonGoiY(+n.getAttribute('data-hugy'));
      if (n.hasAttribute('data-hutkno')) return huChonTkNoDong(+n.getAttribute('data-hutkno'));
      if (n.hasAttribute('data-hulct')) return huChonLoaiCt(+n.getAttribute('data-hulct'));
      if (n.hasAttribute('data-hutep')) return huThemTepDong(+n.getAttribute('data-hutep'));
      if (n.hasAttribute('data-hugotep')) {
        var p2 = n.getAttribute('data-hugotep').split('|');
        return huGoTepDong(+p2[0], p2[1]);
      }
      return huNoiPhieuNoiBo(+n.getAttribute('data-huphieu'));
    }
    var r = e.target.closest('[data-hux]');
    if (!r) return;
    var i2 = +r.getAttribute('data-hux');
    if (i2 === huSuaO) return;
    huSuaO = i2;
    go(huManHienTai(), true);
  });
}

/* Danh sách khoản hay gặp. Trước đây chỉ màn Chi từ TK công ty có, và nằm
   trong chuỗi hộp thoại. Nay cả hai màn đều bấm được, ngay trên dòng. */
async function huChonGoiY(i) {
  if (!huDong[i]) return;
  var gy = await hoiChon('Khoản hay gặp', 'Chọn cho nhanh, hoặc bấm Huỷ rồi gõ tay.',
    HU_GOI_ND.map(function (t) { return { k: t, icon: '•', nhan: t }; }),
    huDong[i].noi_dung || '');
  if (gy === null || !gy) return;
  huDong[i].noi_dung = gy;
  go(huManHienTai(), true);
}

async function huChonLoaiChi(i) {
  if (!huDong[i]) return;
  var lc = await hoiChon('Loại chi', 'Khoản này thuộc nhóm nào?', [
    { k: 'Hang hoa', icon: '📦', nhan: 'Hàng hoá' },
    { k: 'Hang test', icon: '🧪', nhan: 'Hàng test', mo_ta: 'Mua thử, không nhập kho' },
    { k: 'Hang phat sinh', icon: '➕', nhan: 'Hàng phát sinh' },
    { k: 'Chi phi', icon: '🔧', nhan: 'Chi phí', mo_ta: 'Bảo trì, sửa chữa, dịch vụ' },
    { k: 'Khac', icon: '❓', nhan: 'Khác' }
  ], huDong[i].loai_chi || 'Hang hoa');
  if (lc === null) return;
  huDong[i].loai_chi = lc || '';
  go(huManHienTai(), true);
}

async function huChonTkNoDong(i) {
  if (!huDong[i]) return;
  var tk = await huChonTaiKhoan('Tài khoản Nợ cho khoản "' +
    (huDong[i].noi_dung || 'chưa đặt tên') + '"', huDong[i].tk_no || '');
  if (tk === null) return;
  huDong[i].tk_no = tk || '';
  go(huManHienTai(), true);
}

function huDongGuiDi() {
  return huDong.map(function (x) {
    var d = {};
    Object.keys(x).forEach(function (k) { if (k !== 'tep') d[k] = x[k]; });
    d.tep = (x.tep || []).map(function (t) { return t.ma; });
    return d;
  });
}

/* ---------- Xoá một khoản chi ----------

Anh Việt 22/08/2026: *"Em cho anh thêm nút xoá cái dòng nữa để có thể xoá
dòng nếu add nhầm."*

Thêm nhầm một dòng là chuyện xảy ra hàng ngày, mà trước đây muốn bỏ thì phải
mở bảng sửa dòng rồi tìm nút xoá trong đó - không ai biết là có. Nay có dấu
nhân ngay cuối dòng, nhìn là thấy.

Hỏi lại trước khi xoá vì thao tác này không lùi được, và trên điện thoại thì
ngón tay chạm nhầm rất dễ. */

function huOXoa(i, dang_sua) {
  /* Dong dang mo thi co them dau tich de dong lai. Khong bat buoc bam: go
     xong bam sang dong khac hay bam Luu deu duoc, vi chu da ghi vao mang
     ngay luc go. Dau tich chi de nguoi dung yen tam la da xong dong nay. */
  return '<td style="padding:7px 8px;text-align:center;white-space:nowrap">' +
    (dang_sua
      ? '<span data-huxong="' + i + '" title="Xong dòng này" ' +
        'style="display:inline-flex;width:30px;height:30px;align-items:center;justify-content:center;' +
        'border:1.5px solid #99f6e4;background:#f0fdfa;color:#0f766e;border-radius:8px;' +
        'cursor:pointer;font-size:15px;line-height:1;margin-right:5px">&check;</span>'
      : '') +
    '<span data-huxoa="' + i + '" title="Xoá khoản này" ' +
    'style="display:inline-flex;width:30px;height:30px;align-items:center;justify-content:center;' +
    'border:1.5px solid #fecaca;background:#fef2f2;color:#b91c1c;border-radius:8px;' +
    'cursor:pointer;font-size:16px;line-height:1">&times;</span></td>';
}

async function huXoaDong(i) {
  var x = huDong[i];
  if (!x) return;
  var ten = (x.noi_dung || '').trim() || 'khoản số ' + (i + 1);
  var ok = await xacNhan(
    'Xoá "' + ten + '" (' + money(x.so_tien) + ' đ) khỏi hồ sơ đang lập?' +
    ((x.tep || []).length ? '\n\nKhoản này đang có ' + x.tep.length + ' tệp chứng từ, xoá dòng là bỏ luôn.' : '') +
    ((x.de_nghi_chi || '') ? '\n\nPhiếu nội bộ ' + x.de_nghi_chi + ' sẽ được trả lại để nối vào hồ sơ khác.' : ''),
    'Xoá khoản chi', 'Xoá');
  if (!ok) return;
  huDong.splice(i, 1);
  /* Xoa mot dong lam moi chi so phia sau tut xuong mot bac. Khong doi
     huSuaO theo thi con tro sua nhay sang dong khac, hoac tro ra ngoai
     mang va man hinh hien mot dong trang khong co that. */
  if (huSuaO === i) huSuaO = -1;
  else if (huSuaO > i) huSuaO = huSuaO - 1;
  toast('Đã xoá ' + ten, 2800);
  go(huManHienTai(), true);
}

/* ---------- Xoá một khoản khỏi hồ sơ ĐÃ LẬP ----------

Khác hẳn ở trên: hồ sơ đã lập thì mảng nằm trong cơ sở dữ liệu, phải qua
backend. Backend giữ ba điều mà màn hình không được tự quyết: chỉ xoá khi hồ
sơ chưa qua cửa duyệt nào, không cho xoá dòng cuối cùng, và trả lại phiếu
nội bộ đã nối. */

async function hsXoaDongHoSo(hs, stt, ten) {
  var ok = await xacNhan(
    'Xoá "' + (ten || ('khoản số ' + stt)) + '" khỏi hồ sơ ' + hs.ma + '?\n\n' +
    'Tệp chứng từ vẫn giữ trên máy chủ, chỉ dòng này bị bỏ.',
    'Xoá khoản chi', 'Xoá');
  if (!ok) return;
  busy(true);
  try {
    var r = await api('vagabond.ho_so_tt.xoa_dong', { name: hs.ma, dong: stt });
    busy(false);
    toast((r && r.ghi_chu) || 'Đã xoá khoản chi.', 4000);
    go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
  } catch (e) {
    busy(false);
    baoTin(errMsg(e) || 'Không xoá được khoản chi.', 'Chưa xoá được');
  }
}

/* ---------- Bản thể hiện của hoá đơn, tải ngay lúc chọn hoá đơn ----------

Anh Việt 22/08/2026: *"khi chọn hoá đơn để hoàn ứng cho đơn vị đó thì em cho
luôn nút tải lên tệp thể hiện hoá đơn ở kế bên, bỏ cái nút đó ở bước sau cho
nó chặt chẽ, rồi combine luôn vào file để in ra trong bộ hồ sơ pdf."*

Vì sao chặt hơn hẳn cách cũ: trước đây nút tải nằm ở màn xem hồ sơ, tức là
SAU khi đã lập xong. Thiếu bản thể hiện thì phải quay lại tìm từng hoá đơn
một, mà lúc đó không ai còn nhớ tờ nào đã có tờ nào chưa. Nay nút nằm ngay
cạnh hoá đơn lúc đang chọn, và số tệp hiện luôn trên nút.

Tệp đính vào chính HOÁ ĐƠN chứ không vào hồ sơ: bản thể hiện là giấy tờ của
tờ hoá đơn, không phải của hồ sơ. Đính vào hoá đơn thì lần sau hoá đơn ấy
nằm trong hồ sơ khác vẫn có sẵn, và bộ hồ sơ PDF tự gộp vào qua đường `scan`
mà không phải nối thêm dây nào. */

var HS_DEM_BTH = {};   /* mã hoá đơn -> số bản thể hiện đang có */

function hsONutBanTheHien(maHd) {
  var n = HS_DEM_BTH[maHd];
  var co = n > 0;
  return '<span data-hsbth="' + h(maHd) + '" title="Tải bản thể hiện của hoá đơn" ' +
    'style="flex:none;margin-left:8px;display:inline-flex;align-items:center;gap:4px;' +
    'padding:6px 9px;border-radius:8px;cursor:pointer;font-size:11.5px;font-weight:700;' +
    'border:1.5px ' + (co ? 'solid #99f6e4' : 'dashed #fca5a5') + ';' +
    'background:' + (co ? '#f0fdfa' : '#fef2f2') + ';color:' + (co ? '#0f766e' : '#b91c1c') + '">' +
    (co ? '📄 ' + n + ' bản' : '📎 Bản thể hiện') + '</span>';
}

/* Dem mot luot cho ca danh sach roi ve lai, chu khong hoi tung dong: man
   chon hoa don bay vai chuc dong, hoi tung dong la vai chuc luot goi mang. */
async function hsDemBanTheHien(rows) {
  var ma = (rows || []).map(function (r) { return r.hoa_don; }).filter(Boolean);
  if (!ma.length) return;
  var chuaBiet = ma.filter(function (m) { return HS_DEM_BTH[m] === undefined; });
  if (!chuaBiet.length) return;
  try {
    var kq = await api('vagabond.ho_so_tt.dem_tep_hoa_don', { hoa_don: JSON.stringify(chuaBiet) });
    var d = (kq && kq.dem) || {};
    var doi = false;
    Object.keys(d).forEach(function (m) {
      if (HS_DEM_BTH[m] !== d[m]) { HS_DEM_BTH[m] = d[m]; doi = true; }
    });
    /* Chi ve lai khi that su co so moi. Ve lai vo co la cuop mat cai o
       nguoi ta dang go do. */
    if (doi) veLaiNutBanTheHien();
  } catch (e) { /* dem hong thi nut van bam duoc, khong chan luong */ }
}

function veLaiNutBanTheHien() {
  Array.prototype.forEach.call(document.querySelectorAll('[data-hsbth]'), function (el) {
    var ma = el.getAttribute('data-hsbth');
    var moi = document.createElement('div');
    moi.innerHTML = hsONutBanTheHien(ma);
    if (moi.firstChild) el.parentNode.replaceChild(moi.firstChild, el);
  });
}

async function hsTaiBanTheHien(maHd) {
  var f = await huChonTep();
  if (!f) return;
  if (f.size > 12 * 1024 * 1024) {
    return toast('Tệp nặng quá 12 MB nên máy không nhận. Vui lòng xuất lại bản PDF nhỏ hơn.', 5500);
  }
  busy(true);
  var t;
  try { t = await huUpTep(f); }
  catch (e) { busy(false); return toast('Không tải tệp lên được: ' + ((e && e.message) || ''), 6500); }
  try {
    await api('vagabond.ho_so_tt.dinh_tep_hoa_don', { hoa_don: maHd, tep: JSON.stringify([t]) });
    busy(false);
    HS_DEM_BTH[maHd] = (HS_DEM_BTH[maHd] || 0) + 1;
    veLaiNutBanTheHien();
    toast('Đã đính bản thể hiện vào hoá đơn ' + maHd, 3600);
  } catch (e2) {
    busy(false);
    baoTin(errMsg(e2) || 'Không đính được bản thể hiện.', 'Chưa đính được');
  }
}

/* Cấn khoản đã chi trước khi lập APP cho phần còn phải chuyển. */
var hsCocLan = null;
try { hsCocLan = JSON.parse(sessionStorage.getItem('vgb_coc_app_pending') || 'null'); } catch (e) { }
function hsCoQuyenCanCoc() {
  return hasRole('Accounts User') || hasRole('Accounts Manager') ||
    hasRole('AP Kiểm soát (FIN)') || hasRole('System Manager');
}
function hsMaLanCanCoc() {
  /* Dung cung bo sinh ma da chiu duoc WebView cu cua luong nhan hang.
     Khong dua vao crypto.randomUUID vi mot so may Android cua nhan vien
     khong co ham nay va se dung truoc ca khoi try/catch gui yeu cau. */
  return sinhMaLanNhan().replace(/^LN-/, 'CC-');
}
async function hsMoCanCoc(ncc, dong, xong) {
  if (!dong.length) return baoTin('Chọn hóa đơn cần cấn cọc trước.');
  var ds;
  try { ds = await api('vagabond.coc_app.danh_sach', { ncc: ncc }); }
  catch (e) { return baoTin(e.message || 'Chưa đọc được cọc.'); }
  if ((ds.rows || []).length > 8) {
    /* Callback của sheet có thể bị gọi hai lần trước khi tấm trượt kịp
       đóng. Dùng chung một khoá cho cả vòng đời sheet, thay vì để mỗi lần
       gọi hsChonCanCoc tự tạo một object khoá mới. */
    var khoaChon = { disabled: false, style: {} };
    return sheet('Chọn khoản cọc', ds.rows.map(function (r) {
      return { value: r.name, label: r.name + ' · còn ' + money(r.con_coc) + ' đ',
        phu: r.ngay + (r.can_noi_sao_ke ? ' · cần nối sao kê' : ' · đã nối sao kê'),
        tim: r.name + ' ' + r.ngay };
    }), '', function (it) { return hsChonCanCoc(ncc, dong, xong, ds, it.value, khoaChon); }, true);
  }
  var tongChon = dong.reduce(function (a, d) { return a + Number(d.so_tien); }, 0);
  var tongCoc = (ds.rows || []).reduce(function (a, r) { return a + Number(r.con_coc || 0); }, 0);
  var html = '<div class="card"><div class="stk">' +
    '<div><div class="s1">Hoá đơn đã chọn</div><div class="s2">' + dong.length + ' tờ</div></div>' +
    '<div><div class="s1">Cần cấn</div><div class="s2">' + money(tongChon) + ' đ</div></div>' +
    '<div><div class="s1">Cọc còn</div><div class="s2" style="color:' + (tongCoc >= tongChon ? '#12a150' : '#b3261e') + '">' + money(tongCoc) + ' đ</div></div>' +
    '</div><div style="padding:11px 14px;font-size:13px;color:#8a8f9c;line-height:1.45">' +
    'Chọn khoản cọc đã ghi sổ và đã đối chiếu sao kê. Cấn xong, công nợ giảm ngay và danh sách cập nhật số còn nợ để lập đợt chi mới. Thao tác này không chuyển thêm tiền.</div></div>';
  if (!(ds.rows || []).length) {
    html += '<div class="emp"><div class="e1">🏦</div><div class="e2">Chưa có khoản cọc nào đủ điều kiện cấn.<br>Kế toán ghi nhận khoản cọc bằng Phiếu thanh toán và đối chiếu sao kê trước.</div></div>';
  } else {
    html += '<div class="sec">Khoản cọc có thể cấn · ' + ds.rows.length + '</div><div class="lst">';
    (ds.rows || []).forEach(function (r) {
      var san = !r.can_noi_sao_ke;
      html += '<div class="li" data-hscoc="' + h(r.name) + '">' +
        '<div class="hi" style="background:' + (san ? '#E4F9FD' : '#fff7ed') + ';color:' + (san ? '#0B7C93' : '#b45309') + '">' + (san ? '💰' : '🔗') + '</div>' +
        '<div class="lt"><div class="l1">' + money(r.con_coc) + ' đ</div>' +
        '<div class="l2">' + h(r.name) + ' · ' + h(r.ngay) + '</div>' +
        /* .st.g / .st.w, KHONG phai .chip: .chip la nut BAM DUOC cao 38px
           trong hang .chips cuon ngang (00-nen.js dong 128-131), day chi la
           mot nhan trang thai khong bam duoc. .st la lop dung nghia va cua
           san co cho viec do (00-nen.js dong 215-217). */
        '<div style="margin-top:5px"><span class="st ' + (san ? 'g' : 'w') + '">' +
        (san ? '✓ Đã nối sao kê' : '⚠ Cần nối sao kê') + '</span></div></div><div class="fc">›</div></div>';
    });
    html += '</div>';
  }
  var b = frame('Cấn cọc nhà cung cấp', html);
  b.addEventListener('click', async function (e) {
    var nut = e.target.closest('[data-hscoc]'); if (!nut) return;
    return hsChonCanCoc(ncc, dong, xong, ds, nut.getAttribute('data-hscoc'), nut);
  });
}

function hsKhoaDongCoc(nut, khoa) {
  if (!nut) return false;
  if (khoa) {
    if (nut._hsDangCoc || (nut.getAttribute && nut.getAttribute('data-hsdang') === '1')) return false;
    nut._hsDangCoc = true;
    if (nut.setAttribute) nut.setAttribute('data-hsdang', '1');
    nut.disabled = true;
    /* KHONG gan nut.style = ...: element.style la CSSStyleDeclaration, gan
       mot object vao no la gan cssText thanh "[object CSSStyleDeclaration]",
       chuoi khong hop le, trinh duyet xoa sach style noi tuyen dang co. */
    if (nut.style) { nut.style.pointerEvents = 'none'; nut.style.opacity = '.5'; }
    return true;
  }
  nut._hsDangCoc = false;
  if (nut.removeAttribute) nut.removeAttribute('data-hsdang');
  nut.disabled = false;
  if (nut.style) { nut.style.pointerEvents = ''; nut.style.opacity = ''; }
  return true;
}

async function hsChonCanCoc(ncc, dong, xong, ds, pe, nut) {
  nut = nut || { disabled: false, style: {} };
  if (!hsKhoaDongCoc(nut, true)) return;
  var tong = dong.reduce(function (a, d) { return a + Number(d.so_tien); }, 0);
  var co = ds.rows.filter(function (r) { return r.name === pe; })[0];
  if (!co) { hsKhoaDongCoc(nut, false); return baoTin('Khoản cọc vừa thay đổi. Mở lại danh sách để chọn.'); }
  if (co.can_noi_sao_ke) {
    var mo = await hsNoiSaoKeCoc(ncc, pe, function () { hsMoCanCoc(ncc, dong, xong); });
    if (!mo) hsKhoaDongCoc(nut, false);
    return;
  }
  var dongCan = hsChiaCoc(dong, Number(co.con_coc));
  tong = dongCan.reduce(function (a, d) { return a + d.so_tien; }, 0);
  if (!(tong > 0)) { hsKhoaDongCoc(nut, false); return baoTin('Chưa có số tiền cấn hợp lệ.'); }
  var chiTiet = dongCan.map(function (d) { return d.hoa_don + ': ' + money(d.so_tien) + ' đ'; }).join('; ');
  var payload = JSON.stringify({ ncc: ncc, payment_entry: pe, hoa_don: JSON.stringify(dongCan) });
  if (hsCocLan && hsCocLan.payload !== payload) { hsKhoaDongCoc(nut, false); return baoTin('Lần cấn trước chưa nhận đủ phản hồi. Chọn lại đúng khoản cọc và số tiền cũ để kiểm kết quả trước khi cấn khoản khác.'); }
  if (!(await xacNhan('Cấn ' + money(tong) + ' đ từ ' + pe + ' vào: ' + chiTiet + '? Công nợ sẽ giảm ngay; thao tác này không chuyển thêm tiền.', 'Cấn cọc đã chi', 'Cấn cọc'))) { hsKhoaDongCoc(nut, false); return; }
  if (!hsCocLan) hsCocLan = { payload: payload, ma: hsMaLanCanCoc() };
  try {
    sessionStorage.setItem('vgb_coc_app_pending', JSON.stringify(hsCocLan));
    var args = JSON.parse(hsCocLan.payload); args.ma_lan = hsCocLan.ma;
    var kq = await api('vagabond.coc_app.can_coc', args);
    hsCocLan = null;
    sessionStorage.removeItem('vgb_coc_app_pending');
    if (!kq.ok) { baoTin(kq.loi || 'Chưa cấn được.'); xong(); return; }
    toast('Đã cấn ' + money(kq.da_can) + ' đ. Kiểm số còn nợ trước khi lập APP.', 5000);
    xong();
  } catch (err) { hsKhoaDongCoc(nut, false); baoTin((err && err.message) || 'Chưa nhận được kết quả. Bấm lại giữ đúng mã lần cấn để kiểm.'); }
}

async function hsThuLaiCanCoc(xong) {
  if (!hsCocLan) return;
  busy(true);
  try {
    var args = JSON.parse(hsCocLan.payload); args.ma_lan = hsCocLan.ma;
    var kq = await api('vagabond.coc_app.can_coc', args);
    sessionStorage.removeItem('vgb_coc_app_pending'); hsCocLan = null;
    busy(false);
    if (!kq.ok) { baoTin(kq.loi || 'Lần cấn đã bị từ chối. Chọn lại số tiền phù hợp.'); xong(); return; }
    toast('Đã xác nhận lần cấn ' + money(kq.da_can) + ' đ.'); xong();
  } catch (e) { busy(false); baoTin(e.message || 'Chưa kiểm được kết quả, giữ nguyên lần cấn để kiểm lại.'); }
}

async function hsNoiSaoKeCoc(ncc, pe, xong) {
  var ds;
  try { ds = await api('vagabond.coc_app.sao_ke_coc', { ncc: ncc, payment_entry: pe }); }
  catch (e) { baoTin(e.message || 'Chưa đọc được sao kê.'); return false; }
  if ((ds.rows || []).length > 8) {
    sheet('Chọn giao dịch sao kê', ds.rows.map(function (r) {
      return { value: r.name, label: r.date + ' · ' + money(r.withdrawal) + ' đ',
        phu: r.description + ' · ' + r.name, tim: r.name + ' ' + r.date + ' ' + r.description };
    }), '', function (it) { hsChonSaoKeCoc(ncc, pe, xong, it.value); }, true);
    /* Tam truot nay PHU LEN man cấn cọc, khong thay the no. Tra ve false
       de nut ngoai duoc mo khoa ngay: tam truot da che het man nen bam
       trung nut cu khong the xay ra, con dong bang X hay cham ra ngoai thi
       nguoi dung tro ve dung man voi nut da san sang bam lai. */
    return false;
  }
  var html = '<div class="card" style="padding:12px 14px;font-size:13px;color:#8a8f9c;line-height:1.45">Chọn giao dịch đã chi cho khoản cọc <b style="color:#16181d">' + h(pe) + '</b>. Chỉ bày đúng tài khoản và số tiền; kiểm thêm nội dung và ngày trước khi nối.</div>';
  if (!(ds.rows || []).length) {
    html += '<div class="emp"><div class="e1">🔍</div><div class="e2">Chưa có giao dịch khớp còn trống.<br>Kế toán kiểm đồng bộ hoặc Đối chiếu ngân hàng.</div></div>';
  } else {
    html += '<div class="sec">Giao dịch sao kê có thể nối · ' + ds.rows.length + '</div><div class="lst">';
    (ds.rows || []).forEach(function (r) {
      html += '<div class="li" data-cocgd="' + h(r.name) + '"><div class="hi" style="background:#E4F9FD;color:#0B7C93">🏦</div>' +
        '<div class="lt"><div class="l1">' + money(r.withdrawal) + ' đ</div><div class="l2">' + h(r.date) + ' · ' + h(r.name) + '</div>' +
        '<div style="font-size:12.5px;color:#4a5061;margin-top:5px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;line-height:1.4">' + h(r.description || '') + '</div></div><div class="fc">›</div></div>';
    });
    html += '</div>';
  }
  var b = frame('Nối sao kê cọc đã chi', html);
  b.addEventListener('click', async function (e) {
    var n = e.target.closest('[data-cocgd]'); if (!n) return;
    return hsChonSaoKeCoc(ncc, pe, xong, n.getAttribute('data-cocgd'), n);
  });
  return true;
}

async function hsChonSaoKeCoc(ncc, pe, xong, ma, nut) {
  nut = nut || { disabled: false, style: {} };
  if (!hsKhoaDongCoc(nut, true)) return;
  if (!(await xacNhan('Nối giao dịch ' + ma + ' với cọc ' + pe + '?', 'Đối chiếu cọc', 'Nối sao kê'))) { hsKhoaDongCoc(nut, false); return; }
  try { await api('vagabond.coc_app.noi_sao_ke_coc', { ncc: ncc, payment_entry: pe, giao_dich: ma }); xong(); }
  catch (err) { hsKhoaDongCoc(nut, false); baoTin(err.message || 'Chưa xác nhận kết quả. Bấm lại kiểm đúng giao dịch đã chọn.'); }
}

function hsChiaCoc(dong, con) {
  var ra = [];
  for (var i = 0; i < dong.length && con > 0; i++) {
    var tien = Math.min(Number(dong[i].so_tien), con);
    if (!Number.isFinite(tien) || tien <= 0) return [];
    ra.push({ hoa_don: dong[i].hoa_don, so_tien: tien }); con -= tien;
  }
  return ra;
}

async function hsCapQuyTienMat() {
  try {
    var ds = await api('vagabond.ho_so_tt.ds_tk_hoan_ung', {});
    var tk = await hoiChon('Tài khoản đã nhận tiền mặt', 'Chỉ ghi nhận tiền đã nộp, không yêu cầu nộp thêm.',
      (ds.tk || ds.rows || []).map(function (x) { return {k:x.ma, nhan:x.nhan}; }));
    if (!tk) return;
    var kq = await api('vagabond.tam_ung_app.ung_vien_cap', {tai_khoan:tk});
    var nguon = await hoiChon('Tiền mặt lấy từ quỹ nào?', 'Kế toán chọn sổ quỹ thực tế đã xuất tiền.',
      kq.tai_khoan_nguon.map(function (x) { return {k:x.name, nhan:x.name}; }));
    if (!nguon) return;
    var nq = await hoiChon('Phiếu NQ tham chiếu', 'Không bắt buộc. Số đã nộp ngân hàng có thể ít hơn số trên phiếu NQ.',
      [{k:'-', nhan:'Không gắn NQ'}].concat(kq.nop_quy.map(function (x) { return {k:x.name, nhan:x.name}; })));
    if (!nq) return;
    var nhap = await hoiNhap('Số tiền mặt thực tế đã cấp vào tài khoản này (đồng):', '');
    if (nhap == null) return;
    var chuTien = String(nhap).trim();
    if (!/^(?:\d+|\d{1,3}(?:\.\d{3})+|\d{1,3}(?:,\d{3})+)$/.test(chuTien)) return baoTin('Nhập số tiền nguyên đồng, ví dụ 100000 hoặc 100.000.');
    var tien = Number(chuTien.replace(/[.,]/g, ''));
    if (!Number.isSafeInteger(tien) || tien <= 0) return baoTin('Nhập số tiền nguyên đồng lớn hơn 0.');
    var lan = Date.now().toString(36) + Math.random().toString(36).slice(2);
    return go(function () { return scrKhopSepay({loai:'tam_ung', ma:'Cấp quỹ tạm ứng',
      api_doc:'vagabond.bo_sao_ke_cap.ung_vien', tham_so_doc:{quy:tk,so_tien:tien},
      chon:async function (dong) {
        if (!await xacNhan('Ghi nhận tiền đã nộp thành khoản cấp quỹ để cấn APP? Không chuyển tiền thêm.')) return;
        var ra = await api('vagabond.tam_ung_app.ghi_nhan_cap', {giao_dich:dong,so_tien:tien,ma_lan:lan,tai_khoan_nguon:nguon,nop_quy:nq==='-'?'':nq});
        await baoTin('Đã ghi nhận khoản cấp quỹ: '+ra.name+'. Mở APP đã duyệt và bấm Cấn tiền đã cấp trước.');
      }}); });
  } catch(e) { baoTin(e.message || 'Chưa ghi nhận được. Tải lại để kiểm trước khi bấm lại.'); }
}


/* v528, anh Việt 25/09/2026: tiền điện, nước, internet trả bằng tính năng
   thanh toán hoá đơn của app ngân hàng thì sao kê không mang mã APP (ví dụ
   "WATER BT WATER 1032865688 ..."). Máy đưa dòng đúng số tiền, đúng tài
   khoản, chưa ai dùng để NGƯỜI bấm chọn; không tự gán theo số tiền. */
async function hsGoiYKhongMa(hs, x, gy) {
  var r = gy[0];
  var dau = 'Chưa thấy giao dịch nào mang mã ' + hs.ma + '. Khoản trả qua tính năng thanh toán hoá đơn của app ngân hàng không ghi được mã.\n\n';
  if (gy.length > 1) {
    if (!await hoiCo('Có ' + gy.length + ' giao dịch đúng số tiền', dau +
      'Có ' + gy.length + ' giao dịch đúng ' + money(r.tien) + ' đ, đúng tài khoản chi, chưa hồ sơ nào dùng. Mở danh sách để chọn đúng dòng.', 'Xem ' + gy.length + ' dòng')) return;
    return go(function () { return scrTimGiaoDich(hs.ma, hs.con_lai == null ? hs.tong_tien : hs.con_lai); });
  }
  if (!await hoiCo('Khớp giao dịch này?', dau +
    'Có 1 giao dịch đúng ' + money(r.tien) + ' đ, đúng tài khoản chi, chưa hồ sơ nào dùng:\n' +
    hsNgayVn(String(r.date || '').slice(0, 10)) + ' · ' + (r.mo_ta || '(không có nội dung)') + (r.tham_chieu ? '\nTham chiếu ' + r.tham_chieu : '') +
    '\n\nĐúng khoản này thì bấm Khớp.', 'Khớp')) return;
  busy(true);
  var kq;
  try { kq = await api('vagabond.doi_chieu_app.gan', { name: hs.ma, ma_giao_dich: r.name }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa khớp được giao dịch.'); }
  busy(false);
  await hsSauGan(hs.ma, kq);
  return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
}

/* Sau mọi lần gán tay: báo kết quả, rồi nếu dòng không mang mã APP thì hỏi
   nhớ mẫu đầu dòng sao kê cho nhà cung cấp, để tháng sau máy tự khớp. */
async function hsSauGan(maApp, kq) {
  toast((kq && kq.loi_nhan) || 'Đã chọn giao dịch.', 5000);
  var m = kq && kq.nho_mau;
  if (!m || !m.mau) return;
  if (!await hoiCo('Nhớ mẫu sao kê?', 'Giao dịch vừa khớp không mang mã hồ sơ, thường là khoản trả qua tính năng thanh toán hoá đơn của ngân hàng.\n\n' +
    'Nhớ mẫu "' + m.mau + '" cho ' + (m.ten_ncc || m.ncc) + '? Lần sau sao kê bắt đầu bằng mẫu này, đúng số tiền, đúng tài khoản và chỉ có một dòng thì máy tự khớp.', 'Nhớ mẫu')) return;
  busy(true);
  try { var k2 = await api('vagabond.doi_chieu_app.nho_mau', { name: maApp, mau: m.mau }); busy(false); toast(k2.loi_nhan, 5000); }
  catch (e) { busy(false); baoTin((e && e.message) || 'Chưa nhớ được mẫu.'); }
}

/* ================= HOÁ ĐƠN ĐẾN SAU, NỐI Ở MỨC HỒ SƠ (v530) =================

   Chị Dung 25/09/2026, ba hồ sơ thật không nối được: Adecco tách một hoá đơn
   thành ba khoản theo bộ phận, Mobifone sáu tờ theo từng số thuê bao gom một
   lần trả, Văn An tờ đã ghi sổ trước khi nối. Anh Việt chốt: có đường máy lẫn
   đường tay cho mọi thao tác, và không chặn.

   Một nút cho cả hồ sơ thay hai nút "Đánh dấu" rồi "Nối" trên từng khoản.
   Máy chủ tự đánh dấu khoản đủ điều kiện, tự lập bút toán bù trừ cho tờ đã
   ghi sổ. Luật và lý do nằm ở vagabond/hoa_don_sau.py. */

/* Dòng chưa có hoá đơn mua. v858 (chị Dung 16/12/2026, APP-261214-000316):
   hồ sơ Chi từ TK công ty không bao giờ sinh hoá đơn mua (chi bằng phiếu chi
   trả trước hoặc bút toán), nên câu "máy lập khi giám đốc duyệt" ở đó là sai,
   kể cả khi giám đốc đã duyệt. Khoản chờ hoá đơn đến sau có nút gắn ngay trên
   dòng, cả sau khi đã thanh toán, cho kế toán và giám đốc. */
function hsDongChuaHd(x, hs, Q, phu) {
  Q = Q || {};
  phu = phu || {};
  var cho = Number(x.cho_hoa_don || 0) || Number(x.tra_truoc || 0);
  if (hs.loai !== 'TK cong ty') {
    return '<div class="h2" style="color:#92400e">Chưa sinh hoá đơn mua · máy lập khi giám đốc duyệt</div>';
  }
  if (!cho) return '<div class="h2">Chi thẳng từ tài khoản công ty · không lập hoá đơn mua</div>';
  if (phu.du && Number(phu.da_noi || 0) > 0) {
    return '<div class="h2" style="color:#047857">Đã gắn đủ hoá đơn đến sau · xem khối bên dưới</div>';
  }
  var nhan = Number(x.tra_truoc || 0)
    ? 'Đã trả trước nhà cung cấp · chờ hoá đơn đến sau'
    : 'Chờ hoá đơn đến sau · gắn khi nhà cung cấp gửi';
  return '<div class="h2" style="color:#92400e">' + nhan + '</div>';
}

/* Nút gắn hoá đơn đến sau đặt NGAY DƯỚI dòng khoản, rộng hết thẻ (đặt trong
   cột chữ của dòng thì 390 px bẻ nhãn thành ba hàng). */
function hsNutGanHd(x, hs, Q, phu) {
  Q = Q || {};
  phu = phu || {};
  if (hs.loai !== 'TK cong ty' || x.hoa_don || x.hoa_don_bo_sung) return '';
  if (!(Number(x.cho_hoa_don || 0) || Number(x.tra_truoc || 0))) return '';
  if (phu.du && Number(phu.da_noi || 0) > 0) return '';
  if (!((Q.fin || Q.gd) && hs.trang_thai !== 'Huy' && hs.trang_thai !== 'Tu choi')) return '';
  return '<div style="padding:0 14px 12px"><button class="btn gh" data-hsv="noihds" style="width:100%;margin:0;min-height:44px;font-size:14px">🧾 Gắn hoá đơn đến sau</button></div>';
}

function hsKhoiHdSau(d, hs, Q) {
  Q = Q || {};
  var phu = d.phu_hd_sau || { can: 0, da_noi: 0, con_thieu: 0, thua: 0, du: true };
  var ds = d.hd_sau || [];
  var cu = (d.dong || []).map(function (x, i) { return { i: i + 1, x: x }; }).filter(function (o) { return o.x.hoa_don_bo_sung; });
  if (!ds.length && !cu.length && !(phu.can > 0)) return '';
  var duoc = (Q.fin || Q.gd) && hs.trang_thai !== 'Huy' && hs.trang_thai !== 'Tu choi';
  var o = '<div class="sec">Hóa đơn đến sau thanh toán</div><div class="card" style="padding:12px 14px">';
  if (phu.can > 0) {
    o += '<div data-hdsphu style="font-size:14px;line-height:1.6;color:#374151;margin-bottom:6px">Cần <b>' + money(phu.can) + ' đ</b> · đã nối ' + money(phu.da_noi) + ' đ · '
      + (phu.du ? '<b style="color:#047857">đủ hoá đơn</b>'
        : (phu.thua > 0 ? '<b style="color:#b45309">thừa ' + money(phu.thua) + ' đ</b>' : '<b style="color:#b45309">còn thiếu ' + money(phu.con_thieu) + ' đ</b>'))
      + '</div>';
  }
  cu.forEach(function (c) {
    o += '<div style="padding:8px 0;border-top:1px solid #eef2f5">Khoản ' + c.i + ': <b>' + h(c.x.hoa_don_bo_sung) + '</b>'
      + '<button class="btn gh" style="margin-top:6px" data-hsv="bthbo|' + h(c.x.hoa_don_bo_sung) + '">Tải bản thể hiện hóa đơn</button></div>';
  });
  ds.forEach(function (x) {
    o += '<div data-hdsdong="' + h(x.hoa_don) + '" style="padding:10px 0;border-top:1px solid #eef2f5">'
      + '<div style="display:flex;justify-content:space-between;gap:10px;align-items:baseline">'
      + '<b style="font-size:15px">' + h(x.so_hd_ncc ? 'Số ' + x.so_hd_ncc : x.hoa_don) + '</b>'
      + '<b style="font-size:15px;white-space:nowrap">' + money(x.tien_khop) + ' đ</b></div>'
      + '<div style="font-size:12.5px;line-height:1.55;color:#6b7280;margin-top:2px">' + h(x.hoa_don) + ' · ' + h(x.ncc_ten)
      + (x.ngay_hd ? ' · ' + h(String(x.ngay_hd).split('-').reverse().join('/')) : '') + '</div>'
      + '<div style="font-size:12.5px;line-height:1.55;color:#374151;margin-top:2px">' + h(x.nhan)
      + (x.bu_tru > 0 ? (x.phieu_chi ? ' · đã trừ ' + money(x.bu_tru) + ' đ từ phiếu chi trả trước ' + h(x.phieu_chi)
        : ' · đã bù trừ ' + money(x.bu_tru) + ' đ (bút toán ' + h(x.but_toan) + ')') : '')
      + (x.ngoai_ncc ? ' · <b style="color:#b45309">ngoài nhà cung cấp</b>' : '') + '</div>'
      + '<div style="display:flex;gap:8px;margin-top:8px">'
      + '<button class="btn gh" style="margin:0;flex:1;padding:11px;font-size:14px" data-hsv="bthbo|' + h(x.hoa_don) + '">Bản thể hiện</button>'
      + (duoc ? '<button class="btn gh" style="margin:0;flex:0 0 auto;width:auto;padding:11px 16px;font-size:14px;color:#b42318" data-hsv="gohds|' + h(x.hoa_don) + '">Gỡ</button>' : '')
      + '</div></div>';
  });
  /* v858: dòng khoản chờ hoá đơn đã có nút gắn riêng thì không lặp nút ở đây. */
  var nutDong = hs.loai === 'TK cong ty' && (d.dong || []).some(function (x) {
    return !x.hoa_don && !x.hoa_don_bo_sung && (Number(x.cho_hoa_don || 0) || Number(x.tra_truoc || 0));
  });
  if (duoc && phu.can > 0 && !phu.du && !nutDong) {
    o += '<button class="btn" style="margin-top:10px" data-hsv="noihds">🧾 Nối hoá đơn đến sau</button>';
  }
  o += '<div style="font-size:12.5px;line-height:1.6;color:#667085;margin-top:8px">' + (nutDong
    ? 'Chọn được nhiều tờ cho một hồ sơ. Tờ đã ghi sổ thì máy phân bổ phiếu chi trả trước vào tờ, công nợ tờ về 0, không ghi lại sổ cũ.'
    : 'Chọn được nhiều tờ cho một hồ sơ. Tờ đã ghi sổ thì máy lập bút toán bù trừ, chi phí không tính hai lần và công nợ tờ về 0.') + '</div>';
  return o + '</div>';
}

async function hsNoiHdSau(hs) {
  busy(true);
  var uv;
  try { uv = await api('vagabond.ho_so_bo_sung.ung_vien_hoa_don', { name: hs.ma }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa tải được danh sách hoá đơn. Thử lại.'); }
  busy(false);
  var chon = await hsChonHdSau(hs, uv);
  if (!chon || !chon.ds.length) return;
  busy(true);
  var r;
  try { r = await api('vagabond.ho_so_bo_sung.noi_nhieu', { name: hs.ma, hoa_don: JSON.stringify(chon.ds), ngoai_ncc: chon.ngoai ? 1 : 0 }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa nối được. Tải lại hồ sơ rồi thử lại.'); }
  busy(false);
  var tin = 'Đã nối ' + chon.ds.length + ' hoá đơn.';
  if (r && (r.but_toan || []).length) tin += ' Chứng từ máy lập hoặc phân bổ: ' + r.but_toan.join(', ') + '.';
  if (r && r.hop_le) tin += ' Đủ hoá đơn, hồ sơ chuyển sang Hợp lệ tính thuế.';
  else if (r && r.phu && !r.phu.du) tin += ' Còn thiếu ' + money(r.phu.con_thieu) + ' đ.';
  toast(tin, 6000);
  return go(function () { return scrHoSoTTView(hs.ma, hs._cuaDoc); }, true);
}

/* Hộp chọn nhiều tờ. Trả {ds: [mã tờ], ngoai: có tờ ngoài NCC} hoặc null. */
function hsChonHdSau(hs, uv) {
  return new Promise(function (xong) {
    var DS = (uv && uv.ds) || [];
    var PHU = (uv && uv.phu) || { con_thieu: 0 };
    var GY = uv && uv.goi_y;
    var chon = {};
    var theoMa = {};
    function nap(ds) { ds.forEach(function (x) { theoMa[x.name] = x; }); }
    nap(DS);
    function the(x) {
      var co = !!chon[x.name];
      return '<div data-hdsmuc="' + h(x.name) + '" role="checkbox" aria-checked="' + (co ? 'true' : 'false') + '" tabindex="0" '
        + 'style="display:flex;align-items:flex-start;gap:12px;padding:12px 13px;border-radius:14px;margin-bottom:8px;cursor:pointer;'
        + (co ? 'background:#e6f7f4;outline:2px solid #0f766e' : 'background:#f4f6f9') + '">'
        + '<div style="flex:0 0 22px;height:22px;border-radius:6px;margin-top:1px;border:2px solid ' + (co ? '#0f766e;background:#0f766e;color:#fff' : '#9aa3b2;background:#fff') + ';display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:800">' + (co ? '✓' : '') + '</div>'
        + '<div style="flex:1;min-width:0">'
        + '<div style="display:flex;justify-content:space-between;gap:10px;align-items:baseline">'
        + '<b style="font-size:15px">' + h(x.so_hd ? 'Số ' + x.so_hd : x.name) + '</b>'
        + '<b style="font-size:15px;white-space:nowrap">' + money(x.tien) + ' đ</b></div>'
        + '<div style="font-size:12.5px;line-height:1.5;color:#6b7280;margin-top:2px">' + h(x.name) + (x.ngay ? ' · ' + h(x.ngay.split('-').reverse().join('/')) : '') + '</div>'
        + '<div style="font-size:12.5px;line-height:1.5;margin-top:2px;color:' + (x.da_ghi_so ? '#b45309' : '#374151') + '">' + h(x.nhan)
        + (x.cung_nhom ? '' : ' · <b>' + h(x.ncc_ten) + '</b> (khác nhà cung cấp)') + '</div>'
        + '</div></div>';
    }
    function tongChon() {
      var n = 0, t = 0, ghi = 0, ngoai = 0;
      Object.keys(chon).forEach(function (m) { var x = theoMa[m]; if (!x) return; n++; t += x.tien; if (x.da_ghi_so) ghi++; if (!x.cung_nhom) ngoai++; });
      return { n: n, t: t, ghi: ghi, ngoai: ngoai };
    }
    var than = '<div style="font-size:13.5px;line-height:1.6;color:#4b5563;margin-bottom:10px">Còn thiếu <b>' + money(PHU.con_thieu) + ' đ</b>. Tích các tờ đúng khoản chi, chọn được nhiều tờ.</div>';
    if (GY && (GY.hoa_don || []).length) {
      than += '<div data-hdsgy style="background:#ecfdf5;border:1px solid #a7f3d0;border-radius:14px;padding:12px 13px;margin-bottom:12px">'
        + '<div style="font-size:14px;font-weight:700;color:#065f46">Máy gợi ý: ' + h(GY.ly_do) + '</div>'
        + '<div style="font-size:13px;line-height:1.6;color:#065f46;margin-top:3px">' + GY.hoa_don.map(function (m) { var x = theoMa[m] || {}; return h(x.so_hd ? 'Số ' + x.so_hd : m) + ' (' + money(x.tien) + ' đ)'; }).join(', ') + '</div>'
        + (GY.con_cach_khac ? '<div style="font-size:12.5px;color:#b45309;margin-top:4px">Còn cách chọn khác cùng số tiền. Kiểm số hoá đơn trước khi nối.</div>' : '')
        + '<button class="btn" data-hdsgyb style="margin-top:10px;padding:12px;font-size:15px">Chọn theo gợi ý</button></div>';
    }
    than += '<div style="display:flex;gap:8px;margin-bottom:9px"><input class="tin" id="hdsTim" type="search" autocomplete="off" placeholder="🔎 Số HĐ hoặc số tiền" style="margin:0;flex:1;font-size:15px;min-width:0">'
      + '<button class="btn gh" data-hdsmoi style="margin:0;width:auto;flex:0 0 auto;padding:10px 12px;font-size:13px">Tìm mọi NCC</button></div>';
    than += '<div data-hdsds></div>';
    /* Thanh tong va hai nut DINH o day hop: danh sach dai (Mobifone 8 to)
       thi nut Noi van nam trong tam tay, khong phai cuon xuong cuoi. */
    than += '<div style="position:sticky;bottom:-16px;margin:0 -16px -16px;padding:8px 16px 14px;background:#fff;box-shadow:0 -6px 14px rgba(15,18,28,.08)">'
      + '<div data-hdstong></div>'
      + '<div style="display:flex;gap:8px;margin-top:8px"><button class="btn gh" data-hdsx style="flex:1;margin:0">Thôi</button><button class="btn" data-hdsok style="flex:2;margin:0">Nối</button></div></div>';
    var k = hopKhung('Nối hoá đơn đến sau', than, '');
    var oDs = k.box.querySelector('[data-hdsds]');
    var oTong = k.box.querySelector('[data-hdstong]');
    var oTim = k.box.querySelector('#hdsTim');
    var ok = k.box.querySelector('[data-hdsok]');
    var dangHien = DS;
    function veDs() {
      var q = mvKhongDau(oTim.value || '').replace(/[.\s]/g, '');
      var ds = dangHien.filter(function (x) {
        if (!q) return true;
        /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
        return vgbKhop([x.so_hd, x.name, Math.round(x.tien), x.ncc_ten], oTim.value)
          || mvKhongDau((x.so_hd || '') + ' ' + x.name + ' ' + Math.round(x.tien) + ' ' + (x.ncc_ten || '')).replace(/[.\s]/g, '').indexOf(q) >= 0;
      });
      oDs.innerHTML = ds.length ? ds.map(the).join('')
        : '<div style="font-size:13px;line-height:1.6;color:#b45309;padding:6px 2px 10px">Chưa thấy hoá đơn nào còn mở' + (q ? ' khớp chữ đã gõ' : ' của nhà cung cấp này') + '. Gõ số hoá đơn rồi bấm Tìm mọi NCC.</div>';
      veTong();
    }
    function veTong() {
      var t = tongChon();
      var lech = t.t - PHU.con_thieu;
      oTong.innerHTML = '<div style="font-size:13.5px;line-height:1.6;color:#374151">Đã chọn <b>' + t.n + ' tờ</b> · ' + money(t.t) + ' đ · '
        + (Math.abs(lech) <= 1000 ? '<b style="color:#047857">khớp số còn thiếu</b>' : (lech < 0 ? 'còn thiếu ' + money(-lech) + ' đ' : '<b style="color:#b45309">thừa ' + money(lech) + ' đ</b>')) + '</div>'
        + (t.ghi && uv.tkct ? '<div style="font-size:12.5px;line-height:1.55;color:#b45309;margin-top:3px">Có ' + t.ghi + ' tờ đã ghi sổ: máy sẽ lập bút toán bù trừ để chi phí không tính hai lần.</div>' : '');
      ok.textContent = t.n ? 'Nối ' + t.n + ' tờ' : 'Nối';
      ok.disabled = !t.n;
      ok.style.opacity = t.n ? '1' : '.5';
    }
    veDs();
    var tra = function (v) { k.dong(); xong(v); };
    async function guiDi() {
      var t = tongChon();
      if (!t.n) return;
      if (t.ngoai && !(await hoiCo('Có tờ khác nhà cung cấp',
        'Có ' + t.ngoai + ' tờ không cùng mã số thuế với nhà cung cấp của hồ sơ. Chỉ nối khi chắc tờ đó đúng là chứng từ của khoản chi này.', 'Vẫn nối'))) return;
      tra({ ds: Object.keys(chon).filter(function (m) { return theoMa[m]; }), ngoai: t.ngoai > 0 });
    }
    oTim.addEventListener('input', veDs);
    k.box.onclick = async function (e) {
      if (e.target.closest('.x') || e.target.closest('[data-hdsx]')) return tra(null);
      if (e.target.closest('[data-hdsok]')) return guiDi();
      if (e.target.closest('[data-hdsgyb]')) {
        chon = {};
        (GY.hoa_don || []).forEach(function (m) { if (theoMa[m]) chon[m] = 1; });
        return veDs();
      }
      if (e.target.closest('[data-hdsmoi]')) {
        var q = (oTim.value || '').trim();
        if (q.length < 2) return baoTin('Gõ ít nhất 2 ký tự của số hoá đơn rồi bấm Tìm mọi NCC.');
        try { var r = await api('vagabond.ho_so_bo_sung.ung_vien_hoa_don', { name: hs.ma, tu_khoa: q, moi_ncc: 1 }); }
        catch (er) { return baoTin((er && er.message) || 'Chưa tìm được. Thử lại.'); }
        nap(r.ds || []);
        dangHien = (r.ds || []).concat(DS.filter(function (x) { return !(r.ds || []).some(function (y) { return y.name === x.name; }); }));
        oTim.value = '';
        return veDs();
      }
      var el = e.target.closest('[data-hdsmuc]');
      if (el) {
        var m = el.getAttribute('data-hdsmuc');
        if (chon[m]) delete chon[m]; else chon[m] = 1;
        return veDs();
      }
    };
    k.ov.onclick = function (e) { if (e.target === k.ov) tra(null); };
  });
}

/* ---------- Lô chi MB (v780): máy kiểm hồ sơ APP, xuất tệp lô, đối chiếu sau chi ----------

   Anh Việt 10/12/2026: máy làm phần lớn việc kế toán mỗi đợt chi. Kế toán chọn
   các hồ sơ NCC đã duyệt cấp một (chờ giám đốc hay đã duyệt đều được, thứ tự
   linh hoạt), máy soát từng khoản theo năm mức, kế toán duyệt ĐÚNG BẢN lô rồi
   xuất tệp lô MB. Sửa dữ liệu chi là sang bản mới, phải duyệt lại. Sau khi
   chuyển, máy dò sao kê; kế toán bấm Ghi nhận các dòng đã khớp. Máy chủ:
   vagabond/lo_chi.py. Tiền tố lc = lô chi. */

var LC = { ngay: 30, tt: '', nhom: '', kq: '', sau: '', unc: '', chon: {}, uvTt: '', uvTim: '', uvLoai: '' };
var LC_MAU = {
  'Dat': ['#ecfdf5', '#a7f3d0', '#047857', '✓'],
  'Can xem': ['#fffbeb', '#fde68a', '#92400e', '!'],
  'Bi chan': ['#fef2f2', '#fecaca', '#b3261e', '✕'],
  'Chua kiem': ['#f3f4f6', '#e5e7eb', '#4b5563', '?']
};
var LC_MAU_SAU = {
  chua: ['#f3f4f6', '#e5e7eb', '#4b5563'], khop: ['#ecfdf5', '#a7f3d0', '#047857'],
  cho_gd: ['#fffbeb', '#fde68a', '#92400e'], lech: ['#fef2f2', '#fecaca', '#b3261e'], ghi: ['#ecfdf5', '#a7f3d0', '#047857']
};
/* v784: tình trạng gửi UNC từng lệnh (khoá do lo_chi.trang_thai_unc trả). */
var LC_UNC = {
  gui: ['Đã gửi email', ['#ecfdf5', '#a7f3d0', '#047857']], cho: ['Chờ gửi email', ['#fffbeb', '#fde68a', '#92400e']],
  loi: ['Chưa gửi được email', ['#fef2f2', '#fecaca', '#b3261e']], dang: ['Thư đang chờ gửi', ['#fffbeb', '#fde68a', '#92400e']], chia_se: ['Đã mở chia sẻ', ['#ecfdf5', '#a7f3d0', '#047857']],
  khong_email: ['Không có email', ['#f3f4f6', '#e5e7eb', '#374151']], chua_unc: ['Chưa có UNC', ['#fef2f2', '#fecaca', '#b3261e']]
};
var LC_MAU_TT = {
  'Nhap': ['#fffbeb', '#fde68a', '#92400e'], 'Ke toan duyet': ['#eff6ff', '#bfdbfe', '#1e40af'],
  'Da xuat': ['#ecfdf5', '#a7f3d0', '#047857'], 'Xong': ['#ecfdf5', '#a7f3d0', '#047857'], 'Huy': ['#f3f4f6', '#e5e7eb', '#6b7280']
};

/* THUẦN: một con chip trạng thái có chữ. */
function lcChip(chu, m) {
  m = m || ['#f3f4f6', '#e5e7eb', '#374151'];
  return '<span style="display:inline-block;background:' + m[0] + ';border:1px solid ' + m[1] + ';color:' + m[2] +
    ';border-radius:999px;padding:3px 10px;font-size:13px;font-weight:700;white-space:nowrap">' + h(chu) + '</span>';
}

/* THUẦN: đếm dòng theo kết quả kiểm. */
function lcDem(dong, k) { return (dong || []).filter(function (d) { return d.ket_qua === k; }).length; }

/* THUẦN: các dòng đang hiện theo hai hàng chip của màn lô. */
function lcLocDong(dong, kq, sau, unc) {
  return (dong || []).filter(function (d) { return locKhop(kq, d.ket_qua) && locKhop(sau, d.sau_chi) && locKhop(unc, d.unc); });
}

/* THUẦN: lô đã xuất tệp hay đã xong thì hiện phần gửi UNC. */
function lcSauChi(lo) { return lo.trang_thai === 'Da xuat' || lo.trang_thai === 'Xong'; }

/* THUẦN: dòng này có được bấm Chia sẻ UNC không (có UNC, nhà không có email). */
function lcChiaSeDuoc(d, Q) { return !!(d.co_unc && !d.la_hoan_tien && (d.unc === 'khong_email' || d.unc === 'chia_se' || d.unc === 'loi') && Q && (Q.lap || Q.fin)); }

async function scrLoChi() {
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrLoChi);
  frame('Lô chi MB', '<div class="emp"><div class="e1">⏳</div><div>Đang tải các lô chi...</div></div>');
  var kq;
  try { kq = await api('vagabond.lo_chi.ds', { so_ngay: LC.ngay }); }
  catch (e) { if (!conMan()) return; frame('Lô chi MB', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  var rows = kq.rows || [], Q = kq.quyen || {};
  var html = '<div class="card" style="padding:12px 14px;font-size:13.5px;line-height:1.6;color:#374151">' +
    'Máy soát từng hồ sơ chuyển khoản (nhà cung cấp, trả trước, TK công ty, hoàn ứng, hoàn tiền khách) rồi xuất tệp lô MB. Sửa dữ liệu chi là phải duyệt lại.</div>';
  if (Q.fin) html += '<button class="btn" id="lcMoi" style="min-height:44px">➕ Lập lô chi mới</button>' +
    '<button class="btn gh" id="lcTha" style="min-height:44px">📥 Tải kết quả từ MB</button>' +
    '<div style="font-size:13px;color:#4b5563;line-height:1.5;margin:0 4px 10px">Chọn tệp zip UNC tải từ BIZ MBBank, của lô nào cũng được: máy tự xếp về đúng lô.</div>';
  var TT = [{ k: '', nhan: 'Tất cả', loc: function () { return true; } }];
  ['Nhap', 'Ke toan duyet', 'Da xuat', 'Xong', 'Huy'].forEach(function (t) {
    TT.push({ k: t, nhan: h((kq.nhan || {})[t] || t), loc: function (r) { return r.trang_thai === t; } });
  });
  var NH = [{ k: '', nhan: 'Mọi lô', loc: function () { return true; } },
    { k: 'chan', nhan: 'Có dòng bị chặn', loc: function (r) { return r.so_chan > 0; } },
    { k: 'xem', nhan: 'Có dòng cần xem', loc: function (r) { return r.so_xem > 0; } },
    { k: 'cho_gd', nhan: 'Giám đốc chưa duyệt bản này', loc: function (r) { return !r.gd_dung_ban && r.trang_thai !== 'Huy'; } }];
  LC.tt = locTim(TT, LC.tt).k;
  LC.nhom = locTim(NH, LC.nhom).k;
  var theoTT = rows.filter(locTim(TT, LC.tt).loc);
  html += locGonThe([{ ten: 'Trạng thái', tap: LC.tt, html: locHang(TT, LC.tt, 'data-lctt', rows) },
    { ten: 'Tình trạng lô', tap: LC.nhom, html: locHang(NH, LC.nhom, 'data-lcnh', theoTT) },
    { ten: 'Khoảng ngày', ngay: 1, html: kmHangChip([[7, '7 ngày'], [30, '30 ngày'], [90, '90 ngày']].map(function (x) {
      return posChipNut('data-lcng="' + x[0] + '"', x[1], LC.ngay === x[0]);
    }).join('')) }]);
  var loc = theoTT.filter(locTim(NH, LC.nhom).loc);
  html += '<div class="sec">Các lô · bấm để xem</div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">🧺</div><div>Chưa có lô chi nào trong khoảng này.' + (Q.fin ? ' Bấm Lập lô chi mới để gom hồ sơ.' : '') + '</div></div>';
  else if (!loc.length) html += '<div class="emp" style="padding:24px"><div class="e1">🧺</div><div>Không có lô theo bộ lọc này. Bấm Tất cả để xem lại.</div></div>';
  loc.forEach(function (r) {
    html += '<div class="hub" data-lc="' + h(r.name) + '" style="min-height:44px">' +
      '<div class="hi" style="background:' + (LC_MAU_TT[r.trang_thai] || ['#f3f4f6'])[0] + '">🧺</div>' +
      '<div class="ht"><div class="h1">' + h(r.name) + ' · bản ' + r.ban + '</div>' +
      '<div class="h2">' + h(r.ngay) + ' · ' + r.so_dong + ' lệnh · ' + money(r.tong) + ' đ</div>' +
      '<div style="margin-top:5px;display:flex;flex-wrap:wrap;gap:5px">' + lcChip(r.nhan_tt, LC_MAU_TT[r.trang_thai]) +
      (r.so_chan ? lcChip(r.so_chan + ' bị chặn', LC_MAU['Bi chan']) : '') +
      (r.so_xem ? lcChip(r.so_xem + ' cần xem', LC_MAU['Can xem']) : '') +
      (r.trang_thai !== 'Huy' ? lcChip(r.gd_dung_ban ? 'Giám đốc đã duyệt' : 'Giám đốc chưa duyệt', r.gd_dung_ban ? LC_MAU['Dat'] : LC_MAU['Can xem']) : '') +
      '</div></div><div class="ha">›</div></div>';
  });
  html += '</div>';
  frame('Lô chi MB', html);
  var b = document.getElementById('vgbBody');
  b.addEventListener('click', function (e) {
    var t = e.target.closest('[data-lctt]'); if (t) { LC.tt = t.getAttribute('data-lctt'); return scrLoChi(); }
    t = e.target.closest('[data-lcnh]'); if (t) { LC.nhom = t.getAttribute('data-lcnh'); return scrLoChi(); }
    t = e.target.closest('[data-lcng]'); if (t) { LC.ngay = Number(t.getAttribute('data-lcng')); return scrLoChi(); }
    t = e.target.closest('[data-lc]'); if (t) { var ma = t.getAttribute('data-lc'); return go(function () { return scrLoChiXem(ma); }); }
  });
  var m = document.getElementById('lcMoi');
  if (m) m.onclick = function () { LC.chon = {}; go(scrLoChiTao); };
  m = document.getElementById('lcTha');
  if (m) m.onclick = lcThaTep;
}

async function scrLoChiTao() {
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrLoChiTao);
  frame('Lập lô chi', '<div class="emp"><div class="e1">⏳</div><div>Đang tìm hồ sơ chờ chuyển tiền...</div></div>');
  var kq;
  try { kq = await api('vagabond.lo_chi.ung_vien', {}); }
  catch (e) { if (!conMan()) return; frame('Lập lô chi', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  lcVeTao(kq.rows || []);
}

function lcVeTao(rows) {
  var TT = [{ k: '', nhan: 'Tất cả', loc: function () { return true; } },
    { k: 'Cho giam doc', nhan: 'Chờ giám đốc', loc: function (r) { return r.trang_thai === 'Cho giam doc'; } },
    { k: 'Da duyet', nhan: 'Đã duyệt', loc: function (r) { return r.trang_thai === 'Da duyet'; } }];
  /* v816: lô nhận thêm hồ sơ chi từ TK công ty và hoàn ứng (anh Việt 14/12/2026). */
  var LOAI = [{ k: '', nhan: 'Mọi loại', loc: function () { return true; } },
    { k: 'lo_ncc', nhan: 'Nhà cung cấp', loc: function (r) { return (r.nhom || 'ncc') === 'ncc'; } },
    { k: 'lo_tt', nhan: 'Trả trước', loc: function (r) { return r.nhom === 'tt'; } },
    { k: 'lo_tkct', nhan: 'TK công ty', loc: function (r) { return r.nhom === 'tkct'; } },
    { k: 'lo_hu', nhan: 'Hoàn ứng', loc: function (r) { return r.nhom === 'hu'; } },
    /* v1303: phiếu hoàn tiền khách (anh Việt 31/12/2026: "Lô cũng được"). */
    { k: 'lo_ht', nhan: 'Hoàn tiền', loc: function (r) { return r.nhom === 'ht'; } }];
  var loc = rows.filter(locTim(TT, LC.uvTt).loc).filter(locTim(LOAI, LC.uvLoai).loc).filter(function (r) {
    return vgbKhop([r.ten_ncc, r.ho_so], LC.uvTim || '');
  });
  var chon = rows.filter(function (r) { return LC.chon[r.ho_so]; });
  var tong = chon.reduce(function (a, r) { return a + Number(r.so_tien || 0); }, 0);
  var html = '<div class="card" style="padding:12px 14px;font-size:13.5px;line-height:1.6;color:#374151">Các khoản kế toán đã duyệt, chưa nằm lô nào. Mỗi lô chi từ một tài khoản MB: chọn lẫn hồ sơ của hai tài khoản thì máy tự tách thành hai lô.</div>' +
    '<div class="card" style="padding:10px 12px">' + locGon([{ ten: 'Trạng thái', tap: LC.uvTt, html: locHang(TT, LC.uvTt, 'data-uvtt', rows) }, { ten: 'Loại hồ sơ', tap: LC.uvLoai, html: locHang(LOAI, LC.uvLoai, 'data-uvloai', rows) }]) +
    '<input id="lcTim" class="tin" style="margin:8px 0 0;min-height:44px;font-size:14px" placeholder="Tìm người nhận hoặc mã hồ sơ" value="' + h(LC.uvTim) + '">' +
    '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px">' + posChipNut('data-uvall="1"', 'Chọn cả ' + loc.length + ' hồ sơ đang hiện', false) +
    posChipNut('data-uvbo="1"', 'Bỏ chọn hết', false, true) + '</div></div>';
  html += '<div class="sec">Hồ sơ chờ chuyển tiền (' + loc.length + ')</div><div class="card">';
  if (!rows.length) html += '<div class="emp" style="padding:24px"><div class="e1">📁</div><div>Không có hồ sơ chuyển khoản nào đang chờ chuyển tiền.</div></div>';
  else if (!loc.length) html += '<div class="emp" style="padding:24px"><div class="e1">📁</div><div>Không có hồ sơ theo bộ lọc này.</div></div>';
  loc.forEach(function (r) {
    var on = !!LC.chon[r.ho_so];
    html += '<div class="hub" data-uv="' + h(r.ho_so) + '" style="min-height:44px' + (on ? ';background:#f0fdfa' : '') + '">' +
      '<div class="hi" style="background:' + (on ? '#0d9488;color:#fff' : '#f3f4f6') + '">' + (on ? '✓' : '') + '</div>' +
      '<div class="ht"><div class="h1">' + h(r.ten_ncc) + '</div><div class="h2">' + h(r.ho_so) + ' · ' + money(r.so_tien) + ' đ' + (r.tk_chi ? ' · từ ' + h(r.tk_chi) : '') + '</div>' +
      '<div style="margin-top:5px;display:flex;flex-wrap:wrap;gap:5px">' + lcChip(r.nhan, r.trang_thai === 'Da duyet' ? LC_MAU['Dat'] : LC_MAU['Can xem']) +
      (r.nhom && r.nhom !== 'ncc' ? lcChip(r.loai_nhan || r.loai, ['#eff6ff', '#bfdbfe', '#1d4ed8']) : '') +
      (r.co_tk ? '' : lcChip('Chưa có tài khoản', LC_MAU['Bi chan'])) + '</div></div></div>';
  });
  html += '</div>';
  frame('Lập lô chi', html, { footer: '<button class="btn" id="lcLap" style="margin:0;min-height:44px"' + (chon.length ? '' : ' disabled') + '>Lập lô ' + chon.length + ' hồ sơ · ' + money(tong) + ' đ</button>' });
  var b = document.getElementById('vgbBody');
  b.addEventListener('click', function (e) {
    var t = e.target.closest('[data-uvtt]'); if (t) { LC.uvTt = t.getAttribute('data-uvtt'); return lcVeTao(rows); }
    t = e.target.closest('[data-uvloai]'); if (t) { LC.uvLoai = t.getAttribute('data-uvloai'); return lcVeTao(rows); }
    if (e.target.closest('[data-uvall]')) { loc.forEach(function (r) { LC.chon[r.ho_so] = 1; }); return lcVeTao(rows); }
    if (e.target.closest('[data-uvbo]')) { LC.chon = {}; return lcVeTao(rows); }
    t = e.target.closest('[data-uv]'); if (t) {
      var k = t.getAttribute('data-uv');
      if (LC.chon[k]) delete LC.chon[k]; else LC.chon[k] = 1;
      return lcVeTao(rows);
    }
  });
  var ti = document.getElementById('lcTim');
  if (ti) ti.onchange = function () { LC.uvTim = ti.value || ''; lcVeTao(rows); };
  var nut = document.getElementById('lcLap');
  if (nut) nut.onclick = async function () {
    var ds = chon.map(function (r) { return r.ho_so; });
    if (!ds.length) return;
    busy(true);
    try {
      var lo = await api('vagabond.lo_chi.tao', { ds_ho_so: JSON.stringify(ds) });
      busy(false); LC.chon = {};
      /* v1181: hồ sơ chi từ hai tài khoản thì máy tách sẵn, mỗi tài khoản một lô. */
      if (lo.tach) {
        go(scrLoChi, true);
        return baoTin(lo.tach.map(function (x) { return x.ma + ': ' + x.so_dong + ' hồ sơ, ' + money(x.tong) + ' đ, chi từ ' + x.tk; }).join('\n') +
          '\nMỗi lô xuất một tệp, chuyển đúng tài khoản ghi trên lô.', 'Đã tách thành ' + lo.tach.length + ' lô');
      }
      go(function () { lcVeLo(lo); }, true);
    } catch (er) { busy(false); baoTin((er && er.message) || 'Chưa lập được lô'); }
  };
}

async function scrLoChiXem(ma) {
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrLoChiXem);
  frame('Lô chi', '<div class="emp"><div class="e1">⏳</div><div>Đang tải lô...</div></div>');
  var lo;
  try { lo = await api('vagabond.lo_chi.chi_tiet', { ma: ma }); }
  catch (e) { if (!conMan()) return; frame('Lô chi', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  if (!conMan()) return;
  lcVeLo(lo);
}

function lcBaoKetQua(kq, tuaDe, dau) {
  var hong = kq.filter(function (x) { return !x.ok; });
  /* Dòng chưa xong đứng trước, để không bị gập mất. */
  lcBaoDs((dau || []).concat(hong.concat(kq.filter(function (x) { return x.ok; })).map(function (x) { return (x.ok ? '✓ ' : '✕ ') + x.ho_so + ': ' + x.cau; })),
    tuaDe || (hong.length ? 'Còn ' + hong.length + ' dòng chưa xong' : 'Đã xong cả lô'));
}

/* v1244 (anh Việt 30/12/2026): ghi TỪNG hồ sơ đã khớp, mỗi hồ sơ một lượt gọi, để kế toán thấy
   tiến độ và lỡ đứt giữa chừng thì phần đã ghi vẫn còn nguyên. Hồ sơ chưa khớp đi chung một lượt
   cuối: máy chủ soát lại và nói lý do như trước. Máy chủ không ghi một hồ sơ hai lần. */
var LC_DANG_GHI = false;
async function lcGhiTung(ma, dong, doi) {
  if (LC_DANG_GHI) return;
  LC_DANG_GHI = true;
  var conMan = vgbManNay(), kq = [], loi = null;
  var luot = dong.filter(function (d) { return d.sau_chi === 'khop'; }).map(function (d) { return [d.ho_so]; });
  var tong = luot.length, con = dong.filter(function (d) { return d.sau_chi !== 'khop'; }).map(function (d) { return d.ho_so; });
  if (con.length) luot.push(con);
  try {
    for (var i = 0; i < luot.length; i++) {
      busyTienDo(i < tong ? 'Đang ghi nhận hồ sơ ' + (i + 1) + '/' + tong : 'Đang soát ' + con.length + ' hồ sơ còn lại', i, luot.length,
        'Lỡ đóng màn thì mở lại lô, bấm Ghi nhận để làm tiếp.');
      kq = kq.concat((await api('vagabond.lo_chi.ghi_nhan_khop', { ma: ma, doi_tk: JSON.stringify(doi), ho_so: JSON.stringify(luot[i]) })).ket_qua);
    }
  } catch (e) { loi = e; }
  busy(false);
  LC_DANG_GHI = false;
  if (loi) {
    lcBaoKetQua(kq, 'Dừng giữa chừng', [((loi && loi.message) || 'Mất kết nối máy chủ') + '. Dừng ở ' + luot[i].join(', ') + '.',
      'Đã ghi nhận ' + kq.filter(function (x) { return x.ok; }).length + '/' + tong + ' hồ sơ. Bấm Ghi nhận các dòng đã khớp để làm tiếp, hồ sơ đã ghi không bị ghi lần hai.']);
  } else lcBaoKetQua(kq);
  if (conMan()) scrLoChiXem(ma);
}

/* Gọi một nút trên lô; máy chủ trả lô mới (hoặc {lo: ...}). */
async function lcGoi(phuong, ts, cauXong) {
  busy(true);
  try {
    var r = await api('vagabond.lo_chi.' + phuong, ts);
    busy(false);
    if (r && r.b64) bcTaiVe(r.ten_file, r.b64);
    if (r && r.ket_qua) {
      lcBaoKetQua(r.ket_qua);
    } else if (r && r.nap) {
      var n = r.nap, dongs = [], nham = n.bo_tep || [];
      /* v1180 (anh Việt 29/12/2026): tải nhầm tệp thì cảnh báo ngay dòng đầu. */
      nham.forEach(function (x) { dongs.push('✕ ' + x + (/lô khác/.test(x) ? ' Máy đã bỏ tệp này.' : '')); });
      (n.xep || []).forEach(function (x) { dongs.push('✓ Đã xếp về lô khác. ' + x); });
      if (n.co_bang) dongs.push(n.thanh_cong + '/' + n.so_dong + ' lệnh MB báo thành công, đã trừ tiền.');
      if (n.chua_ref) dongs.push('Đã lưu tệp zip (' + n.so_to + ' tờ UNC). Tiền ra chưa lên sao kê nên máy chưa đính tờ nào vào hồ sơ: đợi sao kê về rồi bấm "Tải kết quả từ MB" chọn lại tệp zip.');
      else dongs.push('Đính mới ' + n.unc_moi + ' tờ UNC vào hồ sơ.' + (n.thieu_unc ? ' Còn thiếu ' + n.thieu_unc + ' tờ.' : ''));
      (n.loi || []).concat(n.unc_bo || []).forEach(function (x) { dongs.push('✕ ' + x); });
      if (n.khong_doc) dongs.push(n.khong_doc + ' tệp không đọc được, máy bỏ qua.');
      lcBaoDs(dongs, nham.length ? (/lô khác/.test(nham.join()) ? 'Có tệp tải nhầm' : 'Có tệp chưa dùng được') : (n.co_bang && !n.thanh_cong ? 'Chưa lệnh nào thành công, xem lại tệp' : (cauXong || 'Đã đọc kết quả MB')));
    } else if (cauXong) toast(cauXong);
    lcVeLo(r && r.lo ? r.lo : r);
  } catch (er) {
    busy(false); baoTin((er && er.message) || 'Chưa làm được');
    if (ts && ts.ma) scrLoChiXem(ts.ma);
  }
}

function lcVeLo(lo) {
  var dong = lo.dong || [], Q = lo.quyen || {}, song = ['Nhap', 'Ke toan duyet', 'Da xuat'].indexOf(lo.trang_thai) >= 0;
  var ktDung = lo.ke_toan_ban === lo.ban, gdDung = lo.gd_ban === lo.ban, xuatDung = lo.xuat_ban === lo.ban;
  var html = '<div class="card" style="padding:12px 14px">' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-size:16px">' + h(lo.ma) + '</b>' +
    '<span style="font-size:13px;color:#6b7280">bản ' + lo.ban + '</span></div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:4px"><span style="font-size:13.5px;color:#374151">' + lo.so_dong + ' lệnh' + (lo.chi_tu ? ' · chi từ ' + h(lo.chi_tu) : '') + '</span>' +
    '<b style="font-size:20px;color:#0f766e">' + money(lo.tong) + ' đ</b></div>' +
    '<div style="margin-top:8px;display:flex;flex-wrap:wrap;gap:5px">' + lcChip(lo.nhan_tt, LC_MAU_TT[lo.trang_thai]) +
    lcChip(ktDung ? 'Kế toán đã duyệt bản ' + lo.ban : 'Kế toán chưa duyệt', ktDung ? LC_MAU['Dat'] : LC_MAU['Can xem']) +
    lcChip(gdDung ? 'Giám đốc đã duyệt bản ' + lo.ban : 'Giám đốc chưa duyệt', gdDung ? LC_MAU['Dat'] : LC_MAU['Can xem']) +
    (xuatDung ? lcChip('Đã xuất tệp bản ' + lo.ban, LC_MAU['Dat']) : '') +
    (ktDung && song ? lcChip(lo.bgd_ban === lo.ban ? 'Đã gửi BGĐ bản ' + lo.ban : 'Chưa gửi BGĐ', lo.bgd_ban === lo.ban ? LC_MAU['Dat'] : LC_MAU['Can xem']) : '') + '</div></div>';
  /* Quy tắc 17 (Codex #721): khối chỉ đọc tối đa hai dòng; danh sách lý do thu
     về một dòng đếm, bấm mới mở, đặt dưới danh sách lệnh. */
  if (lo.tep_cu) html += '<button type="button" class="card" data-lctepcu="1" style="display:block;width:100%;text-align:left;font:inherit;padding:10px 13px;background:#fef2f2;border:1.5px solid #fecaca;font-size:13.5px;color:#991b1b;line-height:1.5;min-height:44px;cursor:pointer"><b>Tệp bản ' + lo.xuat_ban + ' đã xuất không còn đúng.</b> Bấm xem cách xử lý.</button>';
  var KQ = [{ k: '', nhan: 'Mọi kết quả', loc: function () { return true; } }];
  ['Bi chan', 'Chua kiem', 'Can xem', 'Dat'].forEach(function (k) {
    KQ.push({ k: k, nhan: ({ 'Bi chan': 'Bị chặn', 'Chua kiem': 'Chưa kiểm', 'Can xem': 'Cần xem', 'Dat': 'Đạt' })[k], loc: function (d) { return d.ket_qua === k; } });
  });
  var SAU = [{ k: '', nhan: 'Mọi tình trạng tiền', loc: function () { return true; } }];
  ['chua', 'cho_gd', 'khop', 'lech', 'ghi'].forEach(function (k) {
    SAU.push({ k: k, nhan: ({ chua: 'Chưa thấy tiền ra', cho_gd: 'Chờ giám đốc', khop: 'Đã khớp sao kê', lech: 'Cần đối chiếu', ghi: 'Đã ghi nhận' })[k], loc: function (d) { return d.sau_chi === k; } });
  });
  LC.kq = locTim(KQ, LC.kq).k;
  LC.sau = locTim(SAU, LC.sau).k;
  var sauChi = lcSauChi(lo);
  var UNC = [{ k: '', nhan: 'Mọi UNC', loc: function () { return true; } }];
  ['gui', 'dang', 'cho', 'loi', 'khong_email', 'chia_se', 'chua_unc'].forEach(function (k) {
    UNC.push({ k: k, nhan: LC_UNC[k][0], loc: function (d) { return d.unc === k; } });
  });
  LC.unc = sauChi ? locTim(UNC, LC.unc).k : '';
  html += locGonThe([{ ten: 'Kết quả kiểm', tap: LC.kq, html: locHang(KQ, LC.kq, 'data-lckq', dong) },
    { ten: 'Sau chi', tap: LC.sau, html: locHang(SAU, LC.sau, 'data-lcsau', lcLocDong(dong, LC.kq, '')) },
    { ten: 'Gửi UNC', tap: LC.unc, html: sauChi ? locHang(UNC, LC.unc, 'data-lcunc', lcLocDong(dong, LC.kq, LC.sau)) : '' }]);
  var loc = lcLocDong(dong, LC.kq, LC.sau, LC.unc);
  html += '<div class="sec">Từng lệnh · bấm để xem lý do</div><div class="card">';
  if (!loc.length) html += '<div class="emp" style="padding:24px"><div class="e1">🧺</div><div>Không có lệnh theo bộ lọc này. Bấm Mọi kết quả để xem lại.</div></div>';
  loc.forEach(function (d) {
    var m = LC_MAU[d.ket_qua] || LC_MAU['Chua kiem'];
    html += '<div class="hub" data-lcd="' + h(d.ho_so) + '" style="min-height:44px">' +
      '<div class="hi" style="background:' + m[0] + ';color:' + m[2] + ';font-weight:800">' + m[3] + '</div>' +
      '<div class="ht"><div class="h1">' + h(d.ten_ncc || d.ten_nhan) + '</div>' +
      '<div class="h2">' + h(d.ho_so) + ' · ' + money(d.so_tien) + ' đ · TK ···' + h(d.stk4) + '</div>' +
      '<div style="margin-top:5px;display:flex;flex-wrap:wrap;gap:5px">' + lcChip(d.chap_nhan ? 'Cần xem, đã chấp nhận' : d.nhan_kq, d.nhan_kq === 'Tiền đã đi' ? LC_MAU['Dat'] : m) +
      lcChip(d.nhan_sau_chi, LC_MAU_SAU[d.sau_chi]) +
      (d.la_hoan_tien ? lcChip('Hoàn tiền', ['#eff6ff', '#bfdbfe', '#1d4ed8']) : '') +
      (sauChi && d.unc ? lcChip(d.nhan_unc || LC_UNC[d.unc][0], LC_UNC[d.unc][1]) : '') + '</div></div><div class="ha">›</div></div>';
  });
  html += '</div>';
  var lyN = (lo.chua_duyet || []).length;
  if (song && lyN) html += '<button type="button" class="card" data-lcly="1" style="display:block;width:100%;text-align:left;font:inherit;padding:10px 13px;font-size:13.5px;color:#92400e;background:#fffbeb;min-height:44px;cursor:pointer;line-height:1.5"><b>Chưa duyệt được bản ' + lo.ban + ':</b> ' + lyN + ' lệnh cần xử lý. Bấm xem.</button>';
  /* v861: MB trừ cả lô một dòng sao kê (anh Việt 16/12/2026). */
  if (lo.gop) html += '<div class="card" data-lcgop="1" style="padding:10px 13px;font-size:13.5px;line-height:1.5;' + (lo.gop.du ? 'background:#ecfdf5;color:#065f46' : 'background:#fffbeb;color:#92400e') + '">' +
    lcChip(lo.gop.du ? 'Dòng gộp đúng tổng' : 'Dòng gộp lệch', lo.gop.du ? LC_MAU['Dat'] : LC_MAU['Can xem']) + ' ' + h(lo.gop.cau) + '</div>';
  html += '<div class="card" style="padding:10px 13px;background:#f9fafb;font-size:13px;color:#4b5563;line-height:1.5">' + lcChip('Chưa kiểm', LC_MAU['Chua kiem']) + ' Số dư khả dụng: xem trên MB Biz trước khi duyệt OTP.</div>';
  if (lo.mot_lenh) html += '<div class="card" style="padding:10px 13px;background:#fffbeb;font-size:13px;color:#92400e;line-height:1.5">' + h(lo.mot_lenh) + '</div>';
  /* v861: kết quả chuyển tiền theo lô tải tay từ BIZ MBBank (anh Việt 16/12/2026). */
  if (sauChi && (Q.fin || Q.gd)) html += lcTheMb(lo.mb, Q, lo.dot);
  /* v784: UNC cả lô chỉ lưu nội bộ (quyết định 3): có số tiền của mọi nhà khác. */
  if (sauChi && (Q.fin || Q.gd)) {
    var ul = lo.unc_lo || {};
    html += '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
      '<div style="font-size:13px;color:#0f766e;font-weight:800">UNC CẢ LÔ · LƯU NỘI BỘ</div>' +
      (ul.ten ? '<a href="' + h(ul.url) + '" target="_blank" rel="noopener" style="display:flex;align-items:center;gap:10px;margin-top:8px;min-height:44px;color:inherit;text-decoration:none">' +
        '<span style="font-size:24px">📄</span><span style="font-size:14px;line-height:1.45"><b>' + h(ul.ten) + '</b><br><span style="color:#4b5563">Đính ' + h(String(ul.luc).slice(11, 16)) + ' · bấm để mở</span></span></a>'
        : '<div style="font-size:13.5px;color:#4b5563;margin-top:6px;line-height:1.5">Chưa đính. Tải tệp zip UNC của lô từ BIZ MBBank rồi đính ở đây (không cần giải nén); máy đính luôn từng tờ vào hồ sơ.</div>') +
      '<div style="font-size:13px;color:#92400e;margin-top:6px">Không gửi tệp này cho nhà cung cấp.</div>' +
      (Q.fin ? '<button class="btn gh" id="lcUncLo" style="min-height:44px;margin:8px 0 0">' + (ul.ten ? 'Đính thêm UNC cả lô' : 'Đính UNC cả lô') + '</button>' : '') + lcTepCu(ul.cu) + '</div>';
  }
  var nut = [];
  if (song && Q.fin) {
    nut.push('<button class="btn gh" id="lcKiem" style="flex:1;margin:0;min-height:44px">Kiểm lại</button>');
    if (!ktDung) nut.push('<button class="btn" id="lcKt" style="flex:2;margin:0;min-height:44px"' + (lo.chua_duyet.length ? ' disabled' : '') + '>Kế toán duyệt bản ' + lo.ban + '</button>');
    else if (!xuatDung) nut.push('<button class="btn" id="lcXuat" style="flex:2;margin:0;min-height:44px"' + (dong.length < 2 ? ' disabled' : '') + '>Xuất tệp MB bản ' + lo.ban + '</button>');
    else nut.push('<button class="btn gh" id="lcXuat" style="flex:2;margin:0;min-height:44px">Tải lại tệp bản ' + lo.ban + '</button>');
  }
  var phu = '';
  if (song && Q.fin && ktDung) phu += '<button class="btn" id="lcBgd" style="min-height:44px"' + (lo.bgd_ban === lo.ban ? ' disabled' : '') + '>' +
    (lo.bgd_ban === lo.ban ? 'Đã gửi BGĐ bản ' + lo.ban : 'Gửi BGĐ bản ' + lo.ban) + '</button>';
  if (song && Q.gd && !gdDung) phu += '<button class="btn" id="lcGd" style="min-height:44px">Giám đốc duyệt bản ' + lo.ban + '</button>';
  if (Q.fin && dong.some(function (d) { return d.sau_chi === 'khop'; })) phu += '<button class="btn" id="lcGhi" style="min-height:44px;background:#047857;border-color:#047857">Ghi nhận các dòng đã khớp (' + dong.filter(function (d) { return d.sau_chi === 'khop'; }).length + ')</button>';
  if (song && Q.fin) phu += '<button class="btn gh" id="lcHuy" style="min-height:44px;color:#b3261e">Huỷ lô</button>';
  html += phu;
  frame('Lô ' + lo.ma, html, nut.length ? { footer: '<div style="display:flex;gap:8px">' + nut.join('') + '</div>' } : {});
  var b = document.getElementById('vgbBody');
  b.addEventListener('click', function (e) {
    var t = e.target.closest('[data-lckq]'); if (t) { LC.kq = t.getAttribute('data-lckq'); return lcVeLo(lo); }
    t = e.target.closest('[data-lcsau]'); if (t) { LC.sau = t.getAttribute('data-lcsau'); return lcVeLo(lo); }
    t = e.target.closest('[data-lcunc]'); if (t) { LC.unc = t.getAttribute('data-lcunc'); return lcVeLo(lo); }
    if (e.target.closest('[data-lcly]')) {
      var ds = lo.chua_duyet || [];
      return baoTin(ds.slice(0, 8).join('\n') + (ds.length > 8 ? '\nvà ' + (ds.length - 8) + ' lệnh nữa' : ''), 'Chưa duyệt được bản ' + lo.ban);
    }
    if (e.target.closest('[data-lctepcu]')) return baoTin('Dữ liệu chi đã đổi sang bản ' + lo.ban + '. Mở MB Biz kiểm lô đã tải lên: lệnh nào chưa duyệt OTP thì huỷ trên MB, rồi xuất lại tệp bản mới.', 'Tệp bản ' + lo.xuat_ban + ' không còn đúng');
    t = e.target.closest('[data-lcd]'); if (t) {
      var d = dong.filter(function (x) { return x.ho_so === t.getAttribute('data-lcd'); })[0];
      if (d) lcXemDong(lo, d, song && Q.fin);
    }
  });
  var g = function (id, fn) { var x = document.getElementById(id); if (x) x.onclick = fn; };
  g('lcKiem', function () { lcGoi('kiem_lai', { ma: lo.ma }, 'Đã kiểm lại'); });
  g('lcBgd', function () { go(function () { return scrLoChiBgd(lo.ma); }); });
  g('lcUncLo', async function () {
    var fu = await lcChonTepUncLo();
    if (!fu) return;
    var loiTep = lcKiemTepUncLo(fu.name, fu.size);
    if (loiTep) return baoTin(loiTep, 'Tệp quá nặng');
    busy(true);
    var tu;
    try {
      /* v889: máy chủ chặn tệp tải lên quá trần Cài đặt hệ thống (mã 413, zip 12 MB
         của anh Việt 17/12/2026). Zip thì giải nén ngay trên máy, gửi từng tờ PDF;
         máy chủ gộp lại thành UNC cả lô. */
      if (/\.zip$/i.test(String(fu.name || '').trim())) {
        var to = await lcGiaiZip(fu);
        if (!to.length) { busy(false); return baoTin('Tệp zip không có tờ PDF nào. Chọn đúng tệp zip UNC tải từ BIZ MBBank.', 'Tệp zip trống'); }
        tu = [];
        for (var i = 0; i < to.length; i++) tu.push(await lcUpTho(to[i]));
        busy(false);
        return lcGoi('dinh_unc_lo', { ma: lo.ma, tep: JSON.stringify(tu), zip_ten: fu.name }, 'Đã đính UNC cả lô');
      }
      tu = await huUpTep(fu);
    } catch (e) { busy(false); return baoTin('Không tải tệp lên được: ' + ((e && e.message) || '')); }
    busy(false);
    lcGoi('dinh_unc_lo', { ma: lo.ma, tep: JSON.stringify([tu]) }, 'Đã đính UNC cả lô');
  });
  g('lcMb', async function () {
    var tep = await lcTepMb();
    if (tep) lcGoi('nap_ket_qua_mb', { ma: lo.ma, tep: tep }, 'Đã đọc kết quả MB');
  });
  g('lcKt', function () {
    hoiCo('Duyệt bản ' + lo.ban, 'Duyệt bản ' + lo.ban + ': ' + lo.so_dong + ' lệnh, ' + money(lo.tong) + ' đ. Sửa dữ liệu chi sau lúc này là sang bản mới, phải duyệt lại.', 'Duyệt bản ' + lo.ban)
      .then(function (ok) { if (ok) lcGoi('ke_toan_duyet', { ma: lo.ma, ban: lo.ban }, 'Đã duyệt bản ' + lo.ban); });
  });
  g('lcXuat', function () { lcGoi('xuat_tep', { ma: lo.ma, ban: lo.ban }, 'Đã tải tệp'); });
  g('lcGd', function () {
    hoiCo('Giám đốc duyệt lô', 'Duyệt bản ' + lo.ban + ' (' + lo.so_dong + ' lệnh, ' + money(lo.tong) + ' đ). Mỗi hồ sơ đang chờ giám đốc được duyệt như bấm trên từng hồ sơ; dòng bị chặn không duyệt.', 'Duyệt bản ' + lo.ban)
      .then(function (ok) { if (ok) lcGoi('gd_duyet', { ma: lo.ma, ban: lo.ban }); });
  });
  g('lcGhi', function () {
    /* v1181: tiền đi từ tài khoản khác tài khoản khai trên hồ sơ thì nói rõ trước, kế toán đồng ý mới đổi. */
    var doi = {}, cauDoi = lcCauDoiTk(dong, doi);
    hoiCo('Ghi nhận các dòng đã khớp', cauDoi + 'Máy ghi nhận Đã thanh toán cho hồ sơ đã duyệt, có UNC và đúng một dòng sao kê mang mã hồ sơ đúng số tiền, hoặc phần đúng số của hồ sơ trên dòng gộp cả lô. Dòng nào thiếu thì giữ nguyên và báo lý do.', 'Ghi nhận')
      .then(function (ok) { if (ok) lcGhiTung(lo.ma, dong, doi); });
  });
  g('lcHuy', function () {
    hoiChu('Huỷ lô ' + lo.ma, 'Ghi lý do huỷ.' + (lo.xuat_ban ? ' Tệp đã xuất: kiểm trên MB Biz, lệnh nào chưa duyệt OTP thì huỷ trên MB.' : ''), '', { nhieu_dong: 1 })
      .then(function (ly) { if (ly) lcGoi('huy', { ma: lo.ma, ly_do: ly }, 'Đã huỷ lô'); });
  });
}

/* v1181: câu báo máy sẽ đổi tài khoản chi theo sao kê, gom theo từng cặp tài khoản; điền sẵn
   `doi` {hồ sơ: tài khoản} để gửi đúng cái kế toán vừa xem. */
function lcCauDoiTk(dong, doi) {
  var nhom = {};
  dong.forEach(function (d) {
    if (!d.tk_doi || d.sau_chi !== 'khop') return;
    doi[d.ho_so] = d.tk_doi.sang;
    var k = 'từ ' + d.tk_doi.sang_nhan + ', hồ sơ đang khai ' + d.tk_doi.tu_nhan;
    (nhom[k] = nhom[k] || []).push(d);
  });
  return Object.keys(nhom).map(function (k) {
    var ds = nhom[k], tong = ds.reduce(function (a, d) { return a + Number(d.so_tien || 0); }, 0);
    return 'Sao kê cho thấy ' + ds.length + ' hồ sơ (' + money(tong) + ' đ) đi ' + k + ': ' + ds.slice(0, 5).map(function (d) { return d.ho_so; }).join(', ') + (ds.length > 5 ? ' và ' + (ds.length - 5) + ' hồ sơ nữa' : '') + '. Bấm Ghi nhận là máy đổi tài khoản chi của các hồ sơ này theo sao kê.\n\n';
  }).join('');
}

/* Codex #1176: đính bao nhiêu lần cũng chỉ một dòng đếm dưới nút, bấm mới mở (quy tắc 17). */
function lcTepCu(cu) {
  if (!(cu || []).length) return '';
  return '<details data-lctepcu2="1" style="margin-top:8px"><summary style="min-height:44px;display:flex;align-items:center;font-size:13.5px;font-weight:700;color:#0f766e;cursor:pointer">Xem ' + cu.length + ' tệp đính trước</summary>' +
    cu.map(function (x) { return '<a href="' + h(x.url) + '" target="_blank" rel="noopener" style="display:flex;align-items:center;min-height:44px;font-size:13.5px;color:#0f766e;overflow-wrap:anywhere">' + h(x.ten) + '</a>'; }).join('') + '</details>';
}

/* v861: thẻ Kết quả chuyển từ MB của lô (anh Việt 16/12/2026). Tách riêng để ca hành vi vẽ thật. */
function lcTheMb(mb, Q, dot) {
  /* v1181: mỗi lần chuyển một dòng, thấy ngay lần nào còn thiếu UNC. */
  var cacLan = (dot || []).map(function (x) {
    var du = x.ro && x.unc >= x.so_lenh;
    return '<div data-lcdot="1" style="padding:8px 0;border-top:1px solid #dbeafe;font-size:13.5px;line-height:1.5;color:#374151">' +
      '<div style="display:flex;justify-content:space-between;gap:8px;align-items:center"><b>' + money(x.tien) + ' đ</b>' +
      lcChip(x.ro ? 'UNC ' + x.unc + '/' + x.so_lenh : 'Chưa có UNC', du ? LC_MAU['Dat'] : LC_MAU['Can xem']) + '</div>' +
      h([String(x.ngay).split('-').reverse().join('/'), x.tk, x.ref4 ? 'tham chiếu ···' + x.ref4 : ''].filter(Boolean).join(' · ')) + '</div>';
  });
  /* Quy tắc 17: ba lần chuyển mới nhất hiện sẵn, các lần trước gập lại dưới nút. */
  var lan = cacLan.slice(-3).join(''), lanCu = cacLan.slice(0, -3);
  return '<div class="card" data-lcmb="1" style="padding:12px 14px;background:#eff6ff;border:1.5px solid #bfdbfe">' +
      '<div style="font-size:13px;color:#1d4ed8;font-weight:800">KẾT QUẢ CHUYỂN TỪ MB</div>' +
      (mb ? '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px">' +
          lcChip(mb.thanh_cong + '/' + mb.so_dong + ' lệnh thành công', mb.thanh_cong === mb.so_dong ? LC_MAU['Dat'] : LC_MAU['Can xem']) +
          (mb.loi.length ? lcChip(mb.loi.length + ' việc cần xem', LC_MAU['Bi chan']) : '') + '</div>' +
          (mb.loi.length ? '<div style="font-size:13px;color:#b3261e;line-height:1.55;margin-top:6px">' + mb.loi.slice(0, 2).map(h).join('<br>') + (mb.loi.length > 2 ? '<br>và ' + (mb.loi.length - 2) + ' việc nữa, bấm "Xem đủ" bên dưới' : '') + '</div>' : '') +
          '<div style="font-size:13px;color:#4b5563;margin-top:6px">Tải lúc ' + h(String(mb.luc).slice(11, 16)) + (mb.ref4 ? ' · tham chiếu lô ···' + h(mb.ref4) : '') + (mb.ngay_tao ? ' · ngày tạo lệnh ' + h(mb.ngay_tao.split('-').reverse().join('/')) : '') + '</div>'
        : '<div style="font-size:13.5px;color:#4b5563;margin-top:6px;line-height:1.5">Chưa tải. Trên BIZ MBBank tải tệp zip UNC của lô rồi bấm nút dưới. Không cần bảng kết quả.</div>') +
      (lan ? '<div style="margin-top:8px">' + lan + '</div>' : '') +
      (Q.fin ? '<button class="btn gh" id="lcMb" style="min-height:44px;margin:8px 0 0">' + (mb ? 'Tải thêm kết quả từ MB' : 'Tải kết quả từ MB') + '</button>' : '') +
      (lanCu.length ? '<details data-lclancu="1" style="margin-top:8px"><summary style="min-height:44px;display:flex;align-items:center;font-size:13.5px;font-weight:700;color:#1d4ed8;cursor:pointer">Xem ' + lanCu.length + ' lần chuyển trước</summary>' + lanCu.join('') + '</details>' : '') +
      /* Codex #815: danh sách việc cần xem dài thì bấm mới mở, đặt dưới nút (quy tắc 17). */
      (mb && mb.loi.length > 2 ? '<details data-lcmbdu="1" style="margin-top:8px"><summary style="min-height:44px;display:flex;align-items:center;font-size:13.5px;font-weight:700;color:#1d4ed8;cursor:pointer">Xem đủ ' + mb.loi.length + ' việc cần xem</summary>' +
        '<div style="font-size:13px;color:#b3261e;line-height:1.55">' + mb.loi.map(h).join('<br>') + '</div></details>' : '') + '</div>';
}

/* v886 (anh Việt 17/12/2026): BIZ MBBank tải UNC cả lô thành một tệp zip, thường
   quá 12 MB. Ô UNC cả lô nhận zip tới 30 MB (máy chủ đọc từng tờ, đính vào từng
   hồ sơ); PDF, ảnh vẫn 12 MB như UNC từng hồ sơ. Cùng số với lo_chi.kiem_zip_unc_lo. */
var LC_ZIP_UNC_LO_MB = 30;
function lcKiemTepUncLo(ten, size) {
  if (/\.zip$/i.test(String(ten || '').trim())) {
    return size > LC_ZIP_UNC_LO_MB * 1024 * 1024 ? 'Tệp zip nặng quá ' + LC_ZIP_UNC_LO_MB + ' MB nên máy không nhận. Tải UNC của lô thành nhiều phần từ BIZ MBBank.' : '';
  }
  return size > 12 * 1024 * 1024 ? 'Tệp nặng quá 12 MB nên máy không nhận. Chọn tệp zip UNC tải từ BIZ MBBank (nhận tới ' + LC_ZIP_UNC_LO_MB + ' MB) hoặc xuất lại bản PDF nhỏ hơn.' : '';
}
/* v889: giải nén tệp zip ngay trên máy (đọc mục lục cuối tệp zip, nén deflate thì
   giải bằng DecompressionStream). Trả mảng File PDF, bỏ thư mục và tệp khác PDF.
   Không chạy mã trong tệp, chỉ đọc byte. */
var LC_ZIP_TOI_DA_TO = 200;
/* Cùng giới hạn với máy chủ (lo_chi.PDF_TOI_DA_BYTE, ZIP_TOI_DA_BYTE): mỗi tờ
   tới 8 MB, các tờ giải nén cộng lại (qua mọi zip của một lượt) tới 80 MB.
   Kiểm theo kích thước khai trong mục lục TRƯỚC khi giải, và dừng luồng giải
   ngay khi dữ liệu thật vượt số khai (Codex #847: zip nhỏ bung ra rất lớn). */
var LC_PDF_TOI_DA_MB = 8;
var LC_ZIP_GIAI_TOI_DA_MB = 80;
async function lcGiaiDeflate(du, toiDa, ngan) {
  var doc = new Blob([du]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(), phan = [], co = 0;
  for (;;) {
    var x = await doc.read();
    if (x.done) break;
    co += x.value.length;
    if (co > toiDa) { try { await doc.cancel(); } catch (e) { } throw new Error('tờ ' + ngan + ' trong zip bị hỏng. Tải lại tệp zip từ MB.'); }
    phan.push(x.value);
  }
  var b = new Uint8Array(co), o = 0;
  for (var i = 0; i < phan.length; i++) { b.set(phan[i], o); o += phan[i].length; }
  return b;
}
var LC_CRC = null;
function lcCrc32(b) {
  if (!LC_CRC) {
    LC_CRC = [];
    for (var n = 0; n < 256; n++) { var c = n; for (var k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; LC_CRC[n] = c >>> 0; }
  }
  var x = 0xFFFFFFFF;
  for (var i = 0; i < b.length; i++) x = LC_CRC[(x ^ b[i]) & 0xFF] ^ (x >>> 8);
  return (x ^ 0xFFFFFFFF) >>> 0;
}
async function lcGiaiZip(f, dem) {
  dem = dem || { tong: 0 };
  var buf = new Uint8Array(await f.arrayBuffer()), dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
  var cuoi = -1;
  for (var i = buf.length - 22; i >= Math.max(0, buf.length - 65557); i--) {
    if (dv.getUint32(i, true) === 0x06054b50) { cuoi = i; break; }
  }
  if (cuoi < 0) throw new Error('tệp ' + f.name + ' không phải tệp zip hay đã hỏng.');
  var n = dv.getUint16(cuoi + 10, true), p = dv.getUint32(cuoi + 16, true), ra = [], td = new TextDecoder(), soTep = 0;
  for (var k = 0; k < n; k++) {
    if (p + 46 > buf.length || dv.getUint32(p, true) !== 0x02014b50) throw new Error('tệp zip hỏng, tải lại từ MB.');
    var cach = dv.getUint16(p + 10, true), co = dv.getUint16(p + 8, true), nen = dv.getUint32(p + 20, true);
    var crc = dv.getUint32(p + 16, true), goc = dv.getUint32(p + 24, true);
    var lt = dv.getUint16(p + 28, true), lx = dv.getUint16(p + 30, true), lg = dv.getUint16(p + 32, true), dau = dv.getUint32(p + 42, true);
    var ten = td.decode(buf.subarray(p + 46, p + 46 + lt)).replace(/\\/g, '/');
    p += 46 + lt + lx + lg;
    /* Như máy chủ (_pdf_trong bỏ i.is_dir() trước khi đếm): mục thư mục không tính
       vào trần số tệp (Codex #847). */
    if (/\/$/.test(ten)) continue;
    if (++soTep > LC_ZIP_TOI_DA_TO) throw new Error('tệp zip có hơn ' + LC_ZIP_TOI_DA_TO + ' tệp. Tải từng phần từ MB.');
    var ngan = ten.split('/').pop();
    if (!ngan || !/\.pdf$/i.test(ngan)) continue;
    if (co & 1) throw new Error('tệp zip có mật khẩu, máy chưa mở được.');
    if (goc > LC_PDF_TOI_DA_MB * 1024 * 1024) throw new Error('tờ ' + ngan + ' trong zip nặng quá ' + LC_PDF_TOI_DA_MB + ' MB. Tải lại tệp zip từ MB.');
    if (dem.tong + goc > LC_ZIP_GIAI_TOI_DA_MB * 1024 * 1024) throw new Error('các tờ trong zip giải nén ra quá ' + LC_ZIP_GIAI_TOI_DA_MB + ' MB. Tải UNC của lô thành nhiều phần từ BIZ MBBank.');
    if (dau + 30 > buf.length || dv.getUint32(dau, true) !== 0x04034b50) throw new Error('tệp zip hỏng, tải lại từ MB.');
    var tu = dau + 30 + dv.getUint16(dau + 26, true) + dv.getUint16(dau + 28, true), du = buf.subarray(tu, tu + nen), b;
    if (cach === 0) b = du;
    else if (cach === 8) {
      if (typeof DecompressionStream === 'undefined') throw new Error('trình duyệt này chưa giải nén được zip. Cập nhật trình duyệt rồi thử lại.');
      b = await lcGiaiDeflate(du, goc, ngan);
    } else throw new Error('tệp zip nén theo kiểu máy chưa đọc được.');
    /* Codex #847: tờ hỏng mà vẫn giải được thì phải chặn ở đây, máy chủ gộp lại
       zip mới nên không còn thấy lỗi gốc. Đối chiếu kích thước và CRC mục lục. */
    if (b.length !== goc || lcCrc32(b) !== crc) throw new Error('tờ ' + ngan + ' trong zip bị hỏng. Tải lại tệp zip từ MB.');
    dem.tong += b.length;
    ra.push(new File([b], ngan, { type: 'application/pdf' }));
  }
  return ra;
}
/* v889: tải nguyên một tờ lên (không nén lại PDF như huUpTep: giữ đúng tờ MB). */
async function lcUpTho(f) {
  function ban() {
    var fd = new FormData();
    fd.append('file', f, f.name);
    fd.append('is_private', '1');
    fd.append('folder', 'Home');
    return fetch('/api/method/upload_file', {
      method: 'POST', credentials: 'same-origin', cache: 'no-store',
      headers: { 'X-Frappe-CSRF-Token': csrfTok() }, body: fd
    });
  }
  var r = await ban();
  if (r.status === 400 || r.status === 403) { if (await refreshCsrf()) r = await ban(); }
  if (r.status === 413) throw new Error('tờ ' + f.name + ' nặng quá mức máy chủ nhận.');
  var j = {};
  try { j = await r.json(); } catch (e) { }
  if (!r.ok || !j.message || !j.message.file_url) throw new Error('máy chủ không nhận tờ ' + f.name + ' (mã ' + r.status + ')');
  return { ma: j.message.name, ten: j.message.file_name || f.name, url: j.message.file_url };
}
function lcChonTepUncLo() {
  return new Promise(function (res) {
    var inp = document.createElement('input');
    inp.type = 'file';
    inp.accept = 'application/zip,.zip,application/pdf,.pdf,image/*';
    inp.onchange = function () { res(inp.files && inp.files[0] ? inp.files[0] : null); };
    inp.click();
  });
}

/* Chọn tệp MB, giải nén zip trên máy, gửi từng tờ. Trả chuỗi danh sách tệp đã lên máy chủ, '' khi thôi
   hay lỗi (đã báo). Dùng chung cho nút trong lô và nút ở danh sách lô. */
async function lcTepMb() {
  var ds = await lcChonTepMb();
  if (!ds.length) return '';
  if (ds.length > 5) { baoTin('Chọn tối đa 5 tệp: tệp zip UNC, bảng kết quả lô (PDF).', 'Nhiều tệp quá'); return ''; }
  var nang = ds.filter(function (f) { return f.size > 30 * 1024 * 1024; })[0];
  if (nang) { baoTin('Tệp ' + nang.name + ' nặng quá 30 MB nên máy không nhận. Tải từng phần từ MB.', 'Tệp quá nặng'); return ''; }
  busy(true);
  var tu = [], dem = { tong: 0 };
  try {
    for (var i = 0; i < ds.length; i++) {
      /* v889: zip UNC giải nén trên máy, gửi từng tờ (tránh trần tải lên mã 413). */
      if (/\.zip$/i.test(String(ds[i].name || '').trim())) {
        var to = await lcGiaiZip(ds[i], dem);
        for (var j = 0; j < to.length; j++) tu.push(await lcUpTho(to[j]));
      } else tu.push(await huUpTep(ds[i]));
    }
  } catch (e) { busy(false); baoTin('Không tải tệp lên được: ' + ((e && e.message) || '')); return ''; }
  busy(false);
  return JSON.stringify(tu);
}

/* v1181: thả tệp MB ở danh sách lô, máy tự xếp về đúng lô (anh Việt 29/12/2026). */
/* Codex #1182 (quy tắc 17): mọi hộp báo kết quả của Lô chi đi qua đây. Mười dòng đầu hiện sẵn,
   phần còn lại ghi rõ số dòng và bấm mới mở, không dòng nào bị cắt im. */
function lcBaoDs(ds, tuaDe) {
  if (ds.length <= 10) return baoTin(ds.join('\n'), tuaDe);
  var kieu = 'font-size:14px;line-height:1.7;color:#374151;white-space:pre-wrap';
  var k = hopKhung(tuaDe, '<div style="' + kieu + '">' + h(ds.slice(0, 10).join('\n')) + '</div>' +
    '<details data-lcbaodu="1"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:700;color:#0f766e;cursor:pointer">Xem ' + (ds.length - 10) + ' dòng còn lại</summary>' +
    '<div style="' + kieu + '">' + h(ds.slice(10).join('\n')) + '</div></details>', '<button class="btn" data-hbok style="flex:1;margin:0">Đã hiểu</button>');
  k.box.onclick = function (e) { if (e.target.closest('.x') || e.target.closest('[data-hbok]')) k.dong(); };
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  return k;
}

async function lcThaTep() {
  var tep = await lcTepMb();
  if (!tep) return;
  busy(true);
  try {
    var r = await api('vagabond.lo_chi.nap_tep_mb', { tep: tep });
    busy(false);
    var ds = [], loi = [];
    (r.lo || []).forEach(function (x) {
      ds.push((x.ok ? '✓ ' : '✕ ') + x.cau);
      (x.loi || []).forEach(function (c) { loi.push('✕ ' + x.ma + ': ' + c); });
    });
    (r.bo || []).forEach(function (c) { ds.push('✕ ' + c); });
    if (r.khong_doc) ds.push(r.khong_doc + ' tệp không đọc được, máy bỏ qua.');
    lcBaoDs(ds.concat(loi), (r.bo || []).length || (r.lo || []).some(function (x) { return !x.ok; }) ? 'Có tệp cần xem lại' : 'Đã xếp tệp về đúng lô');
    scrLoChi();
  } catch (er) { busy(false); baoTin((er && er.message) || 'Chưa làm được'); }
}

/* v861: chọn nhiều tệp kết quả MB (PDF, zip UNC). Trả mảng File. */
function lcChonTepMb() {
  return new Promise(function (res) {
    var inp = document.createElement('input');
    inp.type = 'file';
    inp.multiple = true;
    inp.accept = 'application/pdf,application/zip,.zip,.pdf';
    inp.onchange = function () { res(Array.prototype.slice.call(inp.files || [])); };
    inp.click();
  });
}

function lcXemDong(lo, d, sua) {
  var than = '<div style="font-size:13.5px;color:#374151;line-height:1.6"><b>' + h(d.ten_nhan) + '</b><br>TK ···' + h(d.stk4) + ' · ' + h(d.ngan_hang) +
    '<br>' + money(d.so_tien) + ' đ<br><span style="font-size:13px;color:#6b7280">' + h(d.noi_dung) + '</span><br>Hồ sơ: ' + h(d.nhan_hs) + '<br>Sau chi: ' + h(d.nhan_sau_chi) + (lcSauChi(lo) && d.unc ? '<br>UNC: ' + h(d.nhan_unc || LC_UNC[d.unc][0]) : '') + '</div>' +
    '<div style="margin-top:10px">' + (d.ly_do.length ? d.ly_do.map(function (x) {
      return '<div style="display:flex;gap:7px;align-items:flex-start;margin-bottom:7px">' + lcChip(x.nhan, LC_MAU[x.muc]) + '<span style="font-size:13px;line-height:1.55;color:#374151">' + h(x.cau) + '</span></div>';
    }).join('') : '<div style="font-size:13px;color:#047857">Máy kiểm đạt mọi luật.</div>') +
    d.nhac.map(function (c) { return '<div style="font-size:13px;color:#6b7280;line-height:1.55">Lưu ý: ' + h(c) + '</div>'; }).join('') +
    (d.chap_nhan ? '<div style="font-size:13px;color:#047857;margin-top:6px">Đã chấp nhận ở bản ' + lo.ban + ': ' + h(d.chap_nhan_ly_do) + '</div>' : '') + '</div>';
  var nut = '<button class="btn gh" data-hkx style="flex:1 1 40%;white-space:nowrap;margin:0;min-height:44px">Đóng</button>' +
    '<button class="btn gh" data-lcmo style="flex:1 1 40%;white-space:nowrap;margin:0;min-height:44px">' + (d.la_hoan_tien ? 'Mở phiếu hoàn' : d.la_phieu_chi ? 'Mở phiếu chi' : 'Mở hồ sơ') + '</button>';
  /* v861: tài khoản trên hồ sơ chưa khai cho người nhận thì khai ngay trên lô, một bấm. */
  if (sua && d.khai_tk) nut += '<button class="btn" data-lckt style="flex:1 1 100%;margin:0;min-height:44px">+ Khai tài khoản này</button>';
  if (sua && d.ket_qua === 'Can xem' && !d.chap_nhan) nut += '<button class="btn" data-lccn style="flex:1 1 40%;white-space:nowrap;margin:0;min-height:44px">Chấp nhận</button>';
  if (sua) nut += '<button class="btn gh" data-lcbo style="flex:1 1 40%;white-space:nowrap;margin:0;min-height:44px;color:#b3261e">Bỏ khỏi lô</button>';
  if (lcSauChi(lo) && lcChiaSeDuoc(d, lo.quyen)) nut += '<button class="btn" data-lccs style="flex:1 1 40%;white-space:nowrap;margin:0;min-height:44px">↗ Chia sẻ UNC</button>';
  var k = hopKhung(d.ho_so, than, '<div style="display:flex;flex-wrap:wrap;gap:8px;width:100%">' + nut + '</div>');
  k.box.style.maxWidth = '100%';
  var q = function (s) { return k.box.querySelector(s); };
  var xx = q('.x'); if (xx) xx.onclick = function () { k.dong(); };
  var x = q('[data-hkx]'); if (x) x.onclick = function () { k.dong(); };
  x = q('[data-lcmo]'); if (x) x.onclick = function () { k.dong(); go(function () { return d.la_hoan_tien ? htChiTiet(d.ho_so) : d.la_phieu_chi ? scrPayView(d.ho_so) : scrHoSoTTView(d.ho_so); }); };
  x = q('[data-lccs]'); if (x) x.onclick = function () { k.dong(); lcChiaSe(lo, d); };
  x = q('[data-lckt]'); if (x) x.onclick = function () {
    k.dong();
    hoiCo('Khai tài khoản', 'Thêm tài khoản ···' + d.stk4 + ' · ' + d.ngan_hang + ' · ' + d.ten_nhan + ' vào danh sách tài khoản của ' + (d.ten_ncc || d.ncc) +
      '. Ngân hàng ghi theo danh mục MB. Tài khoản mới khai vẫn cần gọi xác nhận trước khi chuyển.', 'Khai tài khoản')
      .then(function (ok) { if (ok) lcGoi('khai_tk_ncc', { ma: lo.ma, ho_so: d.ho_so, ban: lo.ban, stk4: d.stk4, ngan_hang: d.ngan_hang, ten_nhan: d.ten_nhan }, 'Đã khai tài khoản, lô đã kiểm lại'); });
  };
  x = q('[data-lccn]'); if (x) x.onclick = function () {
    k.dong();
    hoiChu('Chấp nhận ' + d.ho_so, 'Chấp nhận chỉ đúng cho bản ' + lo.ban + '. Ghi lý do (ví dụ: ' + (d.la_hoan_tien ? 'đã hỏi Sales, khách xin hoàn qua điện thoại' : 'đã gọi nhà cung cấp xác nhận tài khoản') + ').', '', { nhieu_dong: 1 })
      .then(function (ly) { if (ly) lcGoi('chap_nhan', { ma: lo.ma, ho_so: d.ho_so, ban: lo.ban, ly_do: ly }, 'Đã chấp nhận'); });
  };
  x = q('[data-lcbo]'); if (x) x.onclick = function () {
    k.dong();
    hoiCo('Bỏ ' + d.ho_so, 'Bỏ hồ sơ này khỏi lô. Lô sang bản mới, phải duyệt lại.', 'Bỏ khỏi lô', true)
      .then(function (ok) { if (ok) lcGoi('bo_dong', { ma: lo.ma, ho_so: d.ho_so }, 'Đã bỏ khỏi lô'); });
  };
}

/* v784 Gửi BGĐ: máy soạn tin tổng chi theo nhóm nhà cung cấp của bản kế toán
   đã duyệt, gửi thẳng nhóm Zalo Ban giám đốc (anh Việt chọn A 11/12/2026).
   Mỗi bản một lần; Chép tin để dán tay khi cần. */
async function scrLoChiBgd(ma) {
  /* #793: lần mở này còn là màn đang đứng không. Bấm Trang chủ, lùi, đổi lọc trong lúc chờ
     thì lời đáp cũ về sau không được vẽ đè màn mới; lần gọi mới nhất của cùng màn thắng (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrLoChiBgd);
  frame('Gửi BGĐ', '<div class="emp"><div class="e1">⏳</div><div>Máy đang soạn tin...</div></div>');
  var kq;
  try { kq = await api('vagabond.lo_chi.xem_bgd', { ma: ma }); }
  catch (e) { if (!conMan()) return; frame('Gửi BGĐ', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không soạn được tin') + '</div></div>'); return; }
  if (!conMan()) return;
  var html = '<div class="card" style="padding:12px 14px;font-size:14px;line-height:1.55;color:#374151"><b style="font-size:16px">Lô ' + h(ma) + ' · bản ' + kq.ban + '</b><div style="margin-top:6px">' +
    lcChip(kq.bgd_ban === kq.ban ? 'Đã gửi BGĐ bản ' + kq.ban : 'Chưa gửi BGĐ', kq.bgd_ban === kq.ban ? LC_MAU['Dat'] : LC_MAU['Can xem']) + '</div></div>';
  html += '<div class="sec">Tin máy soạn · gửi nhóm Zalo Ban giám đốc</div>';
  html += '<div class="card" style="padding:13px 14px;font-size:14.5px;line-height:1.55;white-space:pre-wrap;background:#f8fafc;border:1.5px solid #cbd5e1">' + h(kq.tin) + '</div>';
  html += '<div class="card" style="padding:10px 13px;font-size:13.5px;color:' + (kq.ly_do ? '#92400e' : '#4b5563') + ';line-height:1.5">' +
    h(kq.ly_do || 'Mỗi bản gửi một lần. Sửa dữ liệu chi là lô lên bản mới, khi đó mới gửi lại.') + '</div>';
  var f = '<div style="display:flex;gap:8px;width:100%"><button class="btn gh" id="lcChep" style="flex:1;margin:0;min-height:48px">Chép tin</button>' +
    '<button class="btn" id="lcGuiBgd" style="flex:1.5;margin:0;min-height:48px"' + (kq.ly_do ? ' disabled' : '') + '>Gửi BGĐ bản ' + kq.ban + '</button></div>';
  frame('Gửi BGĐ', html, { footer: f });
  var c = document.getElementById('lcChep');
  if (c) c.onclick = function () {
    var xong = function () { toast('Đã chép tin, dán vào Zalo được rồi'); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(kq.tin).then(xong, function () { baoTin(kq.tin, 'Chép tay tin này'); });
    else baoTin(kq.tin, 'Chép tay tin này');
  };
  var g = document.getElementById('lcGuiBgd');
  if (g) g.onclick = function () {
    hoiCo('Gửi BGĐ bản ' + kq.ban, 'Gửi tin này vào nhóm Zalo Ban giám đốc. Mỗi bản chỉ gửi một lần.', 'Gửi')
      .then(async function (ok) {
        if (!ok) return;
        busy(true);
        try { var lo = await api('vagabond.lo_chi.gui_bgd', { ma: ma, ban: kq.ban }); busy(false); toast('Đã gửi tin vào nhóm Ban giám đốc'); go(function () { lcVeLo(lo); }, true); }
        catch (e) { busy(false); baoTin(errMsg(e) || 'Chưa gửi được', 'Chưa gửi được'); }
      });
  };
}

/* v784 Chia sẻ UNC: mở bảng chia sẻ của điện thoại (iPhone, Android) với
   đúng UNC từng lệnh của nhà cung cấp này, để Thu mua chọn Zalo của nhà đó.
   Tải tệp TRƯỚC, nút bấm mới gọi navigator.share (Safari đòi gọi ngay trong
   cú bấm). Máy chỉ ghi "đã mở chia sẻ", không biết tin tới nơi chưa. */
async function lcChiaSe(lo, d) {
  var k = hopKhung('Chia sẻ UNC', '<div style="font-size:14px;line-height:1.55;color:#374151"><b>' + h(d.ten_ncc || d.ten_nhan) + '</b> · ' + money(d.so_tien) + ' đ<br>' +
    '<span data-lccstt>Đang tải UNC...</span></div><div data-lccstep style="margin-top:8px"></div>',
    '<button class="btn gh" data-hkx style="flex:1;margin:0;min-height:44px">Đóng</button><button class="btn" data-lccsmo style="flex:1.5;margin:0;min-height:44px" disabled>↗ Mở bảng chia sẻ</button>');
  k.box.style.maxWidth = '100%';
  var q = function (s) { return k.box.querySelector(s); };
  q('.x').onclick = function () { k.dong(); };
  q('[data-hkx]').onclick = function () { k.dong(); };
  var tt = q('[data-lccstt]'), tepEl = q('[data-lccstep]'), mo = q('[data-lccsmo]');
  var ds, tep = [];
  try { ds = (await api('vagabond.tra_tien_app.ds_unc', { name: d.ho_so })).tep || []; }
  catch (e) { tt.textContent = errMsg(e) || 'Không tải được UNC.'; return; }
  if (!ds.length) { tt.textContent = 'Hồ sơ chưa có UNC. Kế toán đính UNC trước.'; mo.style.display = 'none'; return; }
  tepEl.innerHTML = ds.map(function (f) {
    return '<a href="' + h(f.url) + '" target="_blank" rel="noopener" download data-lccstai style="display:flex;align-items:center;gap:8px;min-height:44px;font-size:14px;color:#0f766e">📄 ' + h(f.ten) + ' · tải tệp</a>';
  }).join('');
  var ghi = function () { return api('vagabond.lo_chi.da_chia_se', { ma: lo.ma, ho_so: d.ho_so }).catch(function () { }); };
  tepEl.querySelectorAll('[data-lccstai]').forEach(function (a) { a.addEventListener('click', ghi); });
  try {
    for (var i = 0; i < ds.length; i++) {
      var r = await fetch(ds[i].url, { credentials: 'same-origin' });
      if (!r.ok) throw new Error('mã ' + r.status);
      var b = await r.blob();
      tep.push(new File([b], ds[i].ten, { type: b.type || 'application/pdf' }));
    }
  } catch (e2) { tep = []; }
  var duoc = tep.length && navigator.canShare && navigator.canShare({ files: tep });
  if (!duoc) { tt.textContent = 'Máy này không mở được bảng chia sẻ tệp. Bấm tải tệp rồi gửi qua Zalo.'; mo.style.display = 'none'; return; }
  tt.textContent = 'Bấm Mở bảng chia sẻ rồi chọn Zalo của đúng nhà cung cấp này.';
  mo.disabled = false;
  mo.onclick = function () {
    navigator.share({ files: tep, title: 'UNC ' + d.ho_so, text: 'The Vagabond gửi uỷ nhiệm chi ' + d.ho_so + ', số tiền ' + money(d.so_tien) + ' đ.' })
      .then(function () { k.dong(); toast('Đã mở chia sẻ UNC'); return ghi().then(function () { scrLoChiXem(lo.ma); }); })
      .catch(function (e) { if (!(e && e.name === 'AbortError')) baoTin('Không mở được bảng chia sẻ. Bấm tải tệp rồi gửi qua Zalo.'); });
  };
}

/* ---------- Rà hồ sơ chờ duyệt (v976) ----------

   Anh Việt 22/12/2026: giám đốc duyệt từng hồ sơ thanh toán mà không có thời
   gian soát cái nào đúng cái nào sai. Hệ thống rà trước, xếp ba nhóm; anh chọn
   MỘT nút duyệt cả nhóm Nên duyệt, hai nhóm kia xử từng hồ sơ. Máy không tự
   duyệt: mọi lượt duyệt là cú bấm của giám đốc, máy chủ rà lại từng hồ sơ ngay
   trước khi duyệt. Máy chủ: vagabond/ra_app.py. Tiền tố ra = rà. */

var RA = { kq: null, luc: 0, muc: '', tien: '', tim: '', mot: {} };
var RA_NHOM = [
  { k: 'Bi chan', ten: 'Chưa nên duyệt' }, { k: 'Can xem', ten: 'Cần xem' }, { k: 'Dat', ten: 'Nên duyệt' }
];
/* Khoá tiền ra do ra_app.tien_ra trả. */
var RA_TIEN = {
  roi: ['Đã chuyển tiền', 'Dat'], co_the: ['Có thể đã chuyển', 'Can xem'], mot_phan: ['Chuyển một phần', 'Can xem'],
  lech: ['Tiền ra chưa khớp', 'Can xem'], chua: ['Chưa chuyển tiền', 'Chua kiem']
};

/* THUẦN */
function raLay(rows, k) { return (rows || []).filter(function (r) { return r.muc === k; }); }
function raTong(rows) { return (rows || []).reduce(function (a, r) { return a + Number(r.tien || 0); }, 0); }
/* THUẦN: nhóm được duyệt bằng một nút: đúng mức Nên duyệt và người đang xem ký được. */
function raNen(rows) { return raLay(rows, 'Dat').filter(function (r) { return +r.ky_duoc; }); }
function raChips(rows) {
  return '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:10px">' + RA_NHOM.slice().reverse().map(function (n) {
    var so = raLay(rows, n.k).length;
    return so ? lcChip(so + ' ' + n.ten.toLowerCase(), LC_MAU[n.k]) : '';
  }).join('') + '</div>';
}

async function raTai() {
  RA.kq = await api('vagabond.ra_app.ds', {});
  RA.luc = Date.now();
  return RA.kq;
}

/* Thẻ đầu nhóm "Chờ giám đốc duyệt" trên màn Việc cần làm. Máy chủ chỉ trả nhóm
   này cho giám đốc. Kết quả rà giữ hai phút để mở lại màn không phải rà lại. */
function raGanThe(b, ds) {
  var cho = (ds || []).filter(function (x) { return x.loai === 'ho_so_tt' && !vclLaPhieuChi(x) && /giám đốc duyệt/i.test(x.nhom || ''); });
  if (!cho.length || !b) return null;
  var sec = Array.prototype.filter.call(b.querySelectorAll('.sec'), function (e) { return e.textContent === cho[0].nhom; })[0];
  if (!sec) return null;
  var d = document.createElement('div');
  d.className = 'card'; d.id = 'raMo'; d.style.cssText = 'margin:8px 12px;padding:14px;cursor:pointer';
  var ve = function (than) {
    d.innerHTML = than + '<button class="btn" style="margin:12px 0 0;min-height:44px">Xem kết quả và duyệt</button>';
  };
  var xong = function (kq) {
    var rows = kq.rows || [];
    ve('<div style="font-weight:700;font-size:16px">Hệ thống đã rà ' + rows.length + ' hồ sơ</div>' + raChips(rows));
  };
  d.onclick = function (e) { if (e && e.stopPropagation) e.stopPropagation(); go(scrRaHoSo); };
  sec.parentNode.insertBefore(d, sec.nextSibling);
  if (RA.kq && Date.now() - RA.luc < 120000) { xong(RA.kq); return d; }
  ve('<div style="font-weight:700;font-size:16px">Hệ thống đang rà hồ sơ...</div>');
  raTai().then(xong, function () { ve('<div style="font-weight:700;font-size:16px">Rà hồ sơ trước khi duyệt</div>'); });
  return d;
}

async function scrRaHoSo() {
  var conMan = vgbManNay(scrRaHoSo);
  frame('Rà hồ sơ chờ duyệt', '<div class="emp"><div class="e1">⏳</div><div>Đang rà từng hồ sơ...</div></div>');
  try { await raTai(); }
  catch (e) {
    if (!conMan()) return;
    var b = frame('Rà hồ sơ chờ duyệt', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không rà được') +
      '</div><button class="btn gh" data-ralai="1" style="min-height:44px;margin-top:14px">Rà lại</button></div>');
    b.onclick = function (ev) { if (ev.target.closest('[data-ralai]')) go(scrRaHoSo, true); };
    return;
  }
  if (!conMan()) return;
  raVe();
}

var RA_HAI_DONG = 'display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden';
function raTheTien(r) { var t = RA_TIEN[r.tien_ra] || RA_TIEN.chua; return lcChip(t[0], LC_MAU[t[1]]); }

/* THUẦN: vài mục đầu rồi "và N nữa", không in thẳng danh sách không rõ độ dài. */
function raVai(ds, n, noi, dv) { return ds.slice(0, n).join(noi) + (ds.length > n ? noi + 'và ' + (ds.length - n) + ' ' + dv + ' nữa' : ''); }

/* THUẦN: một câu lý do lên màn; số tiền và chữ đ không rời nhau khi xuống dòng. */
function raCauHien(c) { return h(c).replace(/(\d) đ(?![a-zà-ỹ])/g, '$1\u00a0đ'); }

/* THUẦN: khối chỉ để đọc nằm DƯỚI nút, đóng sẵn, chạm mới mở (luật 17). */
function raThem(ma, chu, cau) {
  return '<button data-ra="mo" data-ma="' + h(ma) + '" aria-expanded="false" style="display:block;width:100%;min-height:44px;margin-top:6px;padding:0;border:0;background:none;text-align:left;font-size:14px;font-weight:600;color:#0e7490">' +
    chu + ' ›</button><div data-rathem="' + h(ma) + '" style="display:none;font-size:14px;line-height:1.5;color:#374151">' +
    cau.map(function (c) { return '<div style="padding:4px 0">- ' + raCauHien(c) + '</div>'; }).join('') + '</div>';
}

/* THUẦN: điểm nặng nhất, gọn hai dòng (luật 17). */
function raKhungLy(cau, m) {
  return '<div style="margin-top:8px;padding:9px 11px;border-radius:10px;background:' + m[0] + ';color:' + m[2] + '"><div style="font-size:14px;line-height:1.5;' + RA_HAI_DONG + '">' + raCauHien(cau) + '</div></div>';
}
/* THUẦN: nút mở đủ mọi điểm; một câu ngắn đã hiện hết ở khung trên thì không cần nút. */
function raDuDiem(r) {
  var du = (r.ly || []).map(function (x) { return x.cau; }).concat(r.nhac || []);
  return du.length > 1 || (du[0] || '').length > 70 ? raThem(r.ma, 'Xem đủ ' + du.length + ' điểm', du) : '';
}

function raMoThem(n) {
  var o = n.parentNode.querySelector('[data-rathem]'), mo = o.style.display === 'none';
  o.style.display = mo ? '' : 'none'; n.setAttribute('aria-expanded', String(mo));
}

/* ---------- v1133: kết quả rà ngay trong từng hồ sơ ----------
   Anh Việt 28/12/2026: mở từng hồ sơ thì không thấy có nên duyệt hay không. Cùng
   một phép rà với màn Rà hồ sơ chờ duyệt (ra_app.mot), chỉ nhắc, không chặn nút. */
var RA_NEU = 3;
/* THUẦN: thân thẻ kết quả rà. dang: đang rà lại, kết quả đang hiện là của lần trước. */
function raMotThan(r, dang) {
  var dau = '<div style="font-size:13px;color:#6b7280">Hệ thống rà trước khi duyệt</div>';
  if (!r) return dau + '<div style="font-size:15px;font-weight:700;margin-top:6px">Đang rà hồ sơ...</div>';
  var m = LC_MAU[r.muc] || LC_MAU['Can xem'], coLy = (r.ly || []).length > 0;
  return dau + '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-top:6px"><b style="font-size:18px;color:' + m[2] + '">' + h(r.nhan) + '</b>' + raTheTien(r) + '</div>' +
    raKhungLy(coLy ? r.ly[0].cau : 'Không thấy điểm bất thường.', m) +
    (dang ? '<div style="font-size:13px;color:#6b7280;margin-top:8px">Đang rà lại...</div>' : '') +
    (coLy ? raDuDiem(r) : (r.nhac || []).length ? raThem(r.ma, r.nhac.length + ' lưu ý', r.nhac) : '');
}

/* THUẦN: phần kết quả rà trong câu hỏi lại trước khi giám đốc duyệt. */
function raMotCau(r) {
  if (!r) return '\n\nHệ thống chưa rà xong hồ sơ này.';
  return '\n\nKết quả rà: ' + r.nhan + '.' + ((r.ly || []).length ? '\n' + raVai(r.ly.map(function (x) { return '- ' + x.cau; }), RA_NEU, '\n', 'điểm') : '');
}

/* o là đúng thẻ của lượt vẽ này: màn vẽ lại thì thẻ cũ rời trang, lời đáp muộn không đè màn mới. */
async function raMotTai(o, hs) {
  if (!o) return;
  hs.ra = null;
  o.innerHTML = raMotThan(RA.mot[hs.ma], 1);
  try {
    var r = (await api('vagabond.ra_app.mot', { name: hs.ma })).row;
    if (!r) { delete RA.mot[hs.ma]; o.innerHTML = '<div style="font-size:14px;line-height:1.5">Hồ sơ không còn chờ giám đốc duyệt. Mở lại hồ sơ để xem trạng thái mới.</div>'; return; }
    hs.ra = RA.mot[hs.ma] = r;
    o.innerHTML = raMotThan(r);
  } catch (e) {
    delete RA.mot[hs.ma];
    o.innerHTML = '<div style="font-size:14px;line-height:1.5">Chưa rà được hồ sơ này. ' + h((e && e.message) || '') + '</div>' +
      '<button class="btn gh" data-ralai="1" style="min-height:44px;margin:10px 0 0">Rà lại</button>';
  }
}

/* THUẦN: thẻ một hồ sơ phải xem: lý do nặng nhất gọn hai dòng, nút, rồi đủ các điểm. */
function raThe(r) {
  var nut = function (viec, chu, chinh) {
    return '<button class="btn' + (chinh ? '' : ' gh') + '" data-ra="' + viec + '" data-ma="' + h(r.ma) + '" style="flex:1;margin:0;min-height:44px">' + chu + '</button>';
  };
  var ly = r.ly || [], m = LC_MAU[(ly[0] || {}).muc] || LC_MAU['Can xem'];
  return '<div class="card" data-rathe="' + h(r.ma) + '" style="padding:13px 14px;margin-bottom:10px"><div style="display:flex;gap:10px;align-items:flex-start"><div style="flex:1;min-width:0">' +
    '<div style="font-weight:700;font-size:15px;line-height:1.35">' + h(r.ten) + '</div>' +
    '<div style="font-size:13px;color:#6b7280;margin-top:3px">' + h(r.ma) + ' · ' + h(r.loai_nhan) + '</div></div>' +
    '<b style="font-size:16px;white-space:nowrap">' + money(r.tien) + ' đ</b></div>' +
    '<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px">' + lcChip(r.nhan, LC_MAU[r.muc]) + raTheTien(r) + '</div>' +
    (ly.length ? raKhungLy(ly[0].cau, m) : '') +
    '<div style="display:flex;gap:8px;margin-top:11px">' +
    (r.muc !== 'Bi chan' && +r.ky_duoc ? nut('duyet', 'Duyệt', true) : '') + nut('tra', 'Trả lại', r.muc === 'Bi chan') + nut('xem', 'Xem') + '</div>' +
    raDuDiem(r) + '</div>';
}

/* THUẦN: dòng gọn của nhóm Nên duyệt, chạm vào mở hồ sơ. */
function raDong(r) {
  return '<div class="hub" data-ra="xem" data-rathe="' + h(r.ma) + '" data-ma="' + h(r.ma) + '" style="min-height:44px;align-items:flex-start">' +
    '<div class="hi" style="background:#ecfdf5;color:#047857;font-weight:800">✓</div>' +
    '<div class="ht"><div class="h1">' + h(r.ten) + '</div><div class="h2">' + r.so_khoan + ' khoản · ' + h(r.loai_nhan) + '</div>' +
    '<div style="margin-top:5px;display:flex;flex-wrap:wrap;gap:5px">' + raTheTien(r) + '</div>' +
    ((r.nhac || []).length ? raThem(r.ma, r.nhac.length + ' lưu ý', r.nhac) : '') +
    '</div><b style="white-space:nowrap;font-size:14px">' + money(r.tien) + ' đ</b></div>';
}

/* Ô tìm chung với hai hàng chip: đổi chip vẫn giữ chữ đang tìm, nhóm hết dòng khớp thì ẩn cả tiêu đề. */
function raNoiTim(b, rows) {
  var o = b.querySelector('#raTim');
  if (!o) { RA.tim = ''; return; }
  o.value = RA.tim;
  vgbNoiOTim(b, 'raTim', '[data-rathe]', function (el) {
    var r = rows.filter(function (x) { return x.ma === el.getAttribute('data-rathe'); })[0] || {};
    return [r.ma, r.ten, r.loai_nhan, money(r.tien), Math.round(Number(r.tien || 0))].join(' ');
  });
  var nhom = function () {
    RA.tim = o.value;
    Array.prototype.forEach.call(b.querySelectorAll('[data-ranhom]'), function (g) {
      g.style.display = Array.prototype.some.call(g.querySelectorAll('[data-rathe]'), function (e) { return e.style.display !== 'none'; }) ? '' : 'none';
    });
  };
  o.addEventListener('input', nhom); nhom();
}

function raVe() {
  var rows = (RA.kq && RA.kq.rows) || [], nen = raNen(rows);
  var MUC = [{ k: '', nhan: 'Tất cả', loc: function () { return true; } }].concat(RA_NHOM.map(function (n) {
    return { k: n.k, nhan: n.ten, loc: function (r) { return r.muc === n.k; } };
  }));
  var TIEN = [{ k: '', nhan: 'Mọi hồ sơ', loc: function () { return true; } },
    { k: 'roi', nhan: 'Đã chuyển tiền', loc: function (r) { return r.tien_ra === 'roi'; } },
    { k: 'khac', nhan: 'Chưa rõ, chưa đủ', loc: function (r) { return r.tien_ra !== 'roi' && r.tien_ra !== 'chua'; } },
    { k: 'chua', nhan: 'Chưa chuyển', loc: function (r) { return r.tien_ra === 'chua'; } }];
  var hien = rows.filter(locTim(MUC, RA.muc).loc).filter(locTim(TIEN, RA.tien).loc);
  var t;
  if (!rows.length) t = '<div class="emp"><div class="e1">✓</div><div>Không có hồ sơ nào chờ giám đốc duyệt.</div></div>';
  else {
    t = '<div class="card" style="padding:14px"><div style="display:flex;justify-content:space-between;align-items:baseline"><span style="font-size:14px;color:#374151">' +
      rows.length + ' hồ sơ chờ duyệt</span><b style="font-size:21px">' + money(raTong(rows)) + ' đ</b></div>' + raChips(rows) + '</div>' +
      '<div class="card" style="padding:10px 12px">' + locHang(MUC, RA.muc, 'data-ramuc', rows) + locHang(TIEN, RA.tien, 'data-ratien', rows) + vgbOTim('raTim', rows.length, '🔎 Gõ mã, tên hoặc số tiền') + '</div>';
    RA_NHOM.forEach(function (n) {
      var d = raLay(hien, n.k);
      if (!d.length) return;
      t += '<div data-ranhom="1"><div class="sec">' + n.ten + ' (' + d.length + ')</div>';
      t += n.k === 'Dat' ? '<div class="card">' + d.map(raDong).join('') + '</div>' : d.map(raThe).join('');
      t += '</div>';
    });
    if (!hien.length) t += '<div class="emp"><div>Không có hồ sơ theo bộ lọc này. Bấm Tất cả để bỏ lọc.</div></div>';
  }
  var b = frame('Rà hồ sơ chờ duyệt', t, nen.length ? { footer: '<button class="btn" id="raCaNhom" style="margin:0;min-height:48px">Duyệt ' + nen.length +
    ' hồ sơ nên duyệt<br>' + money(raTong(nen)) + ' đ</button>' } : undefined);
  raNoiTim(b, rows);
  b.onclick = function (e) {
    var n = e.target.closest('[data-ramuc]'); if (n) { RA.muc = n.getAttribute('data-ramuc'); return raVe(); }
    n = e.target.closest('[data-ratien]'); if (n) { RA.tien = n.getAttribute('data-ratien'); return raVe(); }
    n = e.target.closest('[data-ra]'); if (!n) return;
    var r = rows.filter(function (x) { return x.ma === n.getAttribute('data-ma'); })[0];
    if (!r) return;
    var viec = n.getAttribute('data-ra');
    if (viec === 'mo') return raMoThem(n);
    if (viec === 'xem') return go(function () { return scrHoSoTTView(r.ma, hsCuaDoc); });
    return viec === 'duyet' ? raDuyet([r], 0) : raTraLai(r);
  };
  var nut = document.getElementById('raCaNhom');
  if (nut) nut.onclick = function () { raDuyet(nen, 1); };
}

/* THUẦN: câu hỏi lại trước khi duyệt, nói rõ việc sẽ vào sổ. */
function raCauHoi(ds) {
  var sinh = ds.filter(function (r) { return +r.sinh_hd; }).length, chua = ds.filter(function (r) { return r.tien_ra === 'chua'; }).length;
  return (ds.length === 1 ? 'Duyệt chi ' + money(ds[0].tien) + ' đ cho ' + ds[0].ten + '.' : 'Duyệt ' + ds.length + ' hồ sơ, tổng ' + money(raTong(ds)) + ' đ.') +
    (ds.length === 1 && ds[0].muc !== 'Dat' ? '\n\nĐiểm cần xem:\n' + raVai((ds[0].ly || []).map(function (x) { return '- ' + x.cau; }), 3, '\n', 'điểm') : '') +
    (sinh ? '\n\n' + (ds.length === 1 ? 'Hồ sơ' : sinh + ' hồ sơ') + ' hoàn ứng không hoá đơn: duyệt xong hệ thống lập hoá đơn mua cho từng khoản, số liệu vào sổ.' : '') +
    (chua ? '\n\n' + (ds.length === 1 ? 'Hồ sơ này' : chua + ' hồ sơ') + ' chưa chuyển tiền: duyệt xong Kế toán mới chuyển.' : '') +
    '\n\nHồ sơ đã có uỷ nhiệm chi và sao kê đúng mã, đúng số tiền thì được ghi nhận Đã thanh toán luôn.';
}

async function raDuyet(ds, caNhom) {
  if (!ds.length) return;
  var nhan = ds.length === 1 && !caNhom ? 'Duyệt' : 'Duyệt ' + ds.length + ' hồ sơ';
  if (!await hoiCo(nhan, raCauHoi(ds), nhan)) return;
  var moi = Number((RA.kq && RA.kq.moi_luot) || 5), ra = [], loi = '';
  busy(true);
  for (var i = 0; i < ds.length && !loi; i += moi) {
    try {
      var kq = await api('vagabond.ra_app.duyet', { ca_nhom: caNhom ? 1 : 0,
        ds: JSON.stringify(ds.slice(i, i + moi).map(function (r) { return { ma: r.ma, dau: r.dau }; })) });
      ra = ra.concat(kq.ket_qua || []);
    } catch (e) { loi = (e && e.message) || 'Mất kết nối'; }
  }
  busy(false);
  var xong = ra.filter(function (x) { return +x.ok; }), hong = ra.filter(function (x) { return !+x.ok; });
  var tra = xong.filter(function (x) { return +x.da_tra; }).length, cau = [];
  if (xong.length) cau.push('Đã duyệt ' + xong.length + ' hồ sơ.' + (tra ? ' ' + tra + ' hồ sơ đã ghi nhận Đã thanh toán.' : '') +
    (xong.length > tra ? ' ' + (xong.length - tra) + ' hồ sơ chờ Kế toán chuyển tiền hoặc ghi nhận.' : ''));
  if (hong.length) cau.push(raVai(hong.map(function (x) { return x.ma + ': ' + x.cau; }), 3, '\n\n', 'hồ sơ'));
  /* Lượt cuối đứt mạng: không biết máy chủ đã duyệt tới đâu, màn tải lại để thấy đúng. */
  if (loi) cau.push('Dừng giữa chừng: ' + loi + '. Danh sách vừa được tải lại, hồ sơ nào còn hiện là chưa duyệt.');
  RA.luc = 0;
  if (xong.length === 1 && ds.length === 1 && !loi) toast(ra[0].cau);
  else baoTin(cau.join('\n\n'), hong.length || loi ? 'Còn hồ sơ chưa duyệt' : 'Đã duyệt xong');
  go(scrRaHoSo, true);
}

async function raTraLai(r) {
  var ly = await hoiChu('Trả lại hồ sơ', 'Ghi lý do để người lập biết sửa gì.', '', { nhieu_dong: 1 });
  if (!ly || !String(ly).trim()) return;
  busy(true);
  try { await api('vagabond.ho_so_tt.duyet', { name: r.ma, buoc: 'tu_choi', ly_do: String(ly).trim() }); }
  catch (e) { busy(false); return baoTin((e && e.message) || 'Chưa trả lại được'); }
  busy(false);
  RA.luc = 0;
  toast('Đã trả lại ' + r.ma);
  go(scrRaHoSo, true);
}
