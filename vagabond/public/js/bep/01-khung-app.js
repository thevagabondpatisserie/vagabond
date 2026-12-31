/* ---------- 3. State + router ---------- */
var APPNAME = 'The Vagabond Pâtisserie';
var S = {
  user: frappe.session.user, roles: [], wh: [], groups: [], suppliers: null,
  gtree: {}, gis: {}, gbep: {}, me: { user: frappe.session.user, full_name: '', bo_phan: '' },
  draft: null, stack: [], counts: {}
};
var DEPT_ORDER = ['Pha chế', 'Thu ngân', 'Phục vụ', 'Sales', 'Marketing', 'Bếp Pastry', 'Bếp Baker', 'Tạp vụ', 'Bảo vệ', 'Kế toán', 'Thu mua', 'Kho', 'Vận hành', 'Quản lý cửa hàng', 'Giám đốc', 'Sonneto Lab'];
var DEPTS = DEPT_ORDER.map(function (x) { return x + ' - TV'; });
function shortDep(x) { return shortWh(x); }
function deptRank(x) { var i = DEPT_ORDER.indexOf(shortDep(x)); return i < 0 ? 99 : i; }
var TYPES = {
  Purchase:  { key: 'Purchase',          icon: '🛒', title: 'Yêu cầu mua hàng',  sub: 'Mua từ nhà cung cấp, nhận về kho', timeLabel: 'Giờ cần hàng',  needFrom: false, needSup: true,  hasTime: false, roots: ['Mua vào'] },
  Transfer:  { key: 'Material Transfer', icon: '🚚', title: 'Yêu cầu điều chuyển nội bộ', sub: 'Xin kho khác soạn hàng chuyển sang', timeLabel: 'Giờ cần hàng',  needFrom: true,  needSup: false, hasTime: false, roots: null },
  Manufacture: { key: 'Manufacture',     icon: '🎂', title: 'Phiếu yêu cầu sản xuất', sub: 'Đặt bếp làm bánh, ghi rõ giờ cần', timeLabel: 'Giờ cần bánh', needFrom: false, needSup: false, hasTime: true, roots: ['Bán ra', 'Sản xuất'] }
};
function typeOf(k) { for (var x in TYPES) if (TYPES[x].key === k) return TYPES[x]; return TYPES.Purchase; }
function curUser() {
  var u = '';
  try { u = (window.frappe && frappe.session && frappe.session.user) || ''; } catch (e) { }
  if (!u || u === 'Guest') { try { u = (window.frappe && frappe.boot && frappe.boot.user && frappe.boot.user.name) || u; } catch (e) { } }
  if (!u || u === 'Guest') u = S.user || '';
  return u;
}
function syncUser() { var u = curUser(); if (u) { S.user = u; S.me.user = u; } return S.user; }

/* Moi man hinh trong app la MOT moc lich su that (vgbD = do sau trong S.stack).
   Nho vay nut Back / vuot lui cua trinh duyet lui dung tung man trong app,
   het canh dang o Chi tiet don ma Back lai vang sang trang /kiem-banh. */
var VGB_LUI_TAY = 0;

/* ---------- DIA CHI DI THEO TUNG NAC CUA CHONG MAN HINH (v292) ----------

Anh Viet 24/08/2026: *"bam vao 'hoa don mua' thi co duoi url hoa-don-mua,
nhung back ve thi trang van mang duoi hoa-don-mua"*.

VI SAO BAN CU HONG. Truoc v292, `vgbGo` doi dia chi TRUOC roi moi goi `go`:

    vgbDatDuong(k);        // replaceState: doi dia chi cua NAC DANG DUNG
    go(scrHdMua);          // pushState(location.href): nac moi cung dia chi do

replaceState ghi de dia chi cua chinh moc lich su dang dung, tuc moc cua man
CHA. Nen sau mot lan bam, ca hai moc cha va con deu mang `/hoa-don-mua`. Nut
Back lui dung mot man nhung dia chi thi khong co gi de lui ve.

CACH SUA. Dia chi thoi khong con la mot hieu ung phu bam vao luc bam nut nua,
no thanh MOT THUOC TINH cua tung nac trong chong: `S.duong[i]` la slug cua
`S.stack[i]`. Moi cho lam chong doi - go, back, reset, va ca popstate - deu
ap lai dia chi cua nac dang o tren cung. Nac nao khong co slug rieng, vi du
man chi tiet mo tu mot danh sach, thi thua slug cua nac cha, nen dia chi
dung im trong suot mot mach xem chi tiet roi tro ve dung cho khi lui.

Nac 0 mang chuoi rong, va chuoi rong nghia la dia chi goc cua app. */
S.duong = [];

/* VI TRI CUON CUA TUNG NAC, song song voi S.stack va S.duong.

   Anh Viet bao 28/08/2026: *"nhan nut back tren trinh duyet thi cac trang
   danh sach van bi cuon len dau chu khong tra lai o vi tri dang xem den
   truoc do, cu phai keo xuong kha la mat thoi gian"*.

   VI SAO BAN CU KHONG DU. `VGB_CUON` la MOT bien duy nhat cho ca app, va
   `frame()` xoa no ve 0 moi khi tieu de doi. Mo mot dong trong danh sach ra
   xem chi tiet la tieu de doi, vi tri mat ngay tai do; luc lui ve tieu de
   lai doi lan nua nen danh sach ve dau trang. Bien mot cai thi khong the
   nho duoc hai man cung luc.

   NAY MOI NAC GIU RIENG MOT SO. Day xuong mot nac thi cat vi tri cua nac
   duoi lai; lui len thi lay ra tra ve. Lui may nac mot lan bang nut Back
   cua trinh duyet cung dung, vi lay theo chi so nac chu khong theo tieu de. */
S.cuon = [0];

/* Cau hoi phai hoi truoc khi roi man dang giu thay doi chua luu. Rong la
   khong co gi de mat. Xem chu thich o `roiChuaLuu` ben duoi. */
S.chuaLuu = '';
/* Nac giu thay doi do (v596). Rong la nac tren cung tai luc hoi. Man nao giu thay
   doi qua nhieu nac con (vi du Cai dat loi: tong quan va cac nhom) thi dat bang
   chi so nac cha, de lui giua cac nac con khong hoi, chi hoi khi nac cha bi cat. */
S.chuaLuuNac = null;

/* Slug cua nac dang dung. */
function vgbNacDuong() { return S.duong[S.duong.length - 1] || ''; }

/* Ap dia chi cua nac dang dung len thanh dia chi.

   Ham that nam ben 02-trang-chu.js vi o do moi co bang VGB_DUONG. Goi qua
   window va boc try: tep nay ghep TRUOC tep kia, va mot loi o day thi ca
   app khong di lai duoc nua - dat hon nhieu so voi mot dia chi sai. */
function vgbApNac() {
  try { if (window.vgbApDiaChi) window.vgbApDiaChi(vgbNacDuong()); } catch (e) { }
}
function manSoan(f) {
  try { return f === scrStep1 || f === scrStep2 || f === scrStep3 || f === scrStep4; } catch (e) { return false; }
}
/* ---------- Thay doi chua luu (v294) ----------

   Man nao dang giu thay doi chi nam trong bo nho trinh duyet thi dat
   `S.chuaLuu` bang mot cau hoi, va xoa no ngay khi luu xong.

   Vi sao can: man Cai dat may in cho cham chon tung chip roi moi bam Luu.
   Cham xong ma roi man la mat sach, khong mot loi canh bao - ban De o quay
   dinh dung ca nay ngay 24/08/2026. Dat o tang khung chu khong o rieng man
   do, vi con vai man nua cung nep "sua roi moi luu". */
function roiChuaLuu() {
  return String(S.chuaLuu || '');
}

/* v596 Codex #480: MOT cua hoi "roi khi chua luu" cho MOI loi ra: nut ‹ (back),
   nut nha, va nut Back cua trinh duyet hay Android (vgbXuLyPopstate). Truoc v596
   chi back() doc roiChuaLuu(), nut nha goi thang reset(scrHome) va popstate cat
   chong ma khong hoi, nen thay doi dang sua mat im lang.
   conLai: chi so nac tren cung CON LAI sau khi roi (-1 la thay ca chong). */
function vgbCauRoi(conLai) {
  var cau = roiChuaLuu();
  if (!cau) return '';
  var chu = (typeof S.chuaLuuNac === 'number') ? S.chuaLuuNac : S.stack.length - 1;
  return chu > conLai ? cau : '';
}
function vgbBoChuaLuu() { S.chuaLuu = ''; S.chuaLuuNac = null; }
/* Goi SAU khi cat chong: nac giu thay doi da bi cat thi xoa cau hoi theo. */
function vgbSauCat() {
  if (!(typeof S.chuaLuuNac === 'number' && S.chuaLuuNac < S.stack.length)) vgbBoChuaLuu();
}

function roiPhieuDo(dich) {
  /* Dang dung o man soan phieu, co it nhat mot mon, va dich den KHONG con
     trong luong soan -> roi di la mat ban nhap, phai hoi mot cau. */
  return !!(S.draft && (S.draft.items || []).length) && manSoan(S.stack[S.stack.length - 1]) && !manSoan(dich);
}
/* v914: thanh chuyển giữa hai màn cùng việc (vgbCapDoi, 02-trang-chu.js) đặt cờ
   này để lượt mở kế tiếp THAY nấc đang đứng thay vì chồng thêm: bấm qua lại
   hai thẻ rồi bấm lùi là về phân hệ, không phải lùi qua từng lần bấm. */
var VGB_THAY_NAC = false;
/* v940: THUẦN. Mã phiếu trong link tin Zalo `<đường màn>?mo=<mã>`; null nếu link không phải của màn đó
   hoặc mã lạ. Đường có /bep ở đầu (link chuông điện thoại) là cùng màn. Mỗi màn đọc một lần lúc nạp trang (TTNB_MO, HT_MO), mở thẳng phiếu rồi bỏ. */
function vgbMoTuDiaChi(tim, duong, duongMan) {
  if (vgbBoBep(duong).replace(/\/+$/, '') !== duongMan) return null;
  var q;
  try { q = new URLSearchParams(String(tim || '')); } catch (e) { return null; }
  var mo = String(q.get('mo') || '').trim();
  return /^[A-Za-z0-9-]{3,40}$/.test(mo) ? mo : null;
}
/* v1163: nút Bỏ lọc bấm liền nhiều chip, mỗi chip gọi go(man, true). Đang gom { man, fn } thì chỉ giữ lại lần cuối, xong vẽ một lần. */
var VGB_GOM_GO = null;
function go(fn, replace) {
  if (replace && VGB_GOM_GO && S.stack[S.stack.length - 1] === VGB_GOM_GO.man) { VGB_GOM_GO.fn = fn; return; }
  if (VGB_THAY_NAC) { replace = true; VGB_THAY_NAC = false; }
  /* Khoa man sap mo do vgbGo dat, doc mot lan roi xoa. Man nao khong di qua
     vgbGo, vi du man chi tiet mo tu mot danh sach, thi khong co khoa va se
     thua dia chi cua nac cha. */
  var slug = '';
  try { if (window.vgbSlugSapMo) slug = window.vgbSlugSapMo(); } catch (e) { }
  if (!replace) {
    /* Cat vi tri cuon cua nac dang dung TRUOC khi day xuong. Thieu dong nay
       thi lui ve khong con gi de tra. */
    S.cuon[S.stack.length - 1] = VGB_CUON;
    S.stack.push(fn);
    S.duong.push(slug || vgbNacDuong());
    S.cuon.push(0);
    /* pushState TRUOC khi doi dia chi: moc moi phai chup lai dia chi CU thi
       moc cua man cha moi con nguyen dia chi cua no. Doi thu tu hai dong
       nay chinh la loi anh Viet bao ngay 24/08. */
    try { history.pushState({ vgbD: S.stack.length - 1 }, '', location.href); } catch (e) { }
  } else {
    S.stack[S.stack.length - 1] = fn;
    if (slug) S.duong[S.duong.length - 1] = slug;
  }
  vgbApNac();
  render();
}
function back() {
  if (S.stack.length <= 1) return;
  var buoc = function () {
    S.stack.pop(); S.duong.pop(); S.cuon.pop();
    vgbSauCat();
    vgbHenTraCuon();
    vgbApNac(); render();
    VGB_LUI_TAY++;
    try { history.back(); } catch (e) { VGB_LUI_TAY--; }
  };
  var cau = vgbCauRoi(S.stack.length - 2);
  if (cau) {
    confirmSheet('Chưa lưu', cau, 'Rời đi, bỏ thay đổi', true)
      .then(function (ok) { if (ok) buoc(); });
    return;
  }
  if (roiPhieuDo(S.stack[S.stack.length - 2])) {
    confirmSheet('Phiếu đang soạn dở', 'Máy đã tự lưu nháp phiếu này. Rời đi thì mở lại ở mục Phiếu đang soạn dở trên trang chủ.', 'Rời đi', true)
      .then(function (ok) { if (ok) { S.draft = null; buoc(); } });
    return;
  }
  buoc();
}
/* Nut Back / vuot lui cua trinh duyet hay Android (dang ky o 12-van-don.js).
   v596 Codex #480: dời từ 12-van-don.js sang đây và hỏi "Chưa lưu" qua vgbCauRoi
   như nút ‹ và nút nhà; chọn ở lại thì đẩy lại mốc của nấc đang đứng. */
function vgbXuLyPopstate(ev) {
  /* Nut ‹ trong app da tu lui va goi history.back(), popstate nay chi la dong bo, bo qua */
  if (VGB_LUI_TAY > 0) { VGB_LUI_TAY--; return; }
  var st = ev && ev.state;
  var d = (st && typeof st.vgbD === 'number') ? st.vgbD : 0;
  if (d + 1 < S.stack.length) {
    var giu = S.stack.length - 1;
    /* Chon o lai: trinh duyet DA nhay sang moc dich (location.href la dia chi dich),
       nen day lai moc cua nac dang dung roi ap lai dia chi cua nac do. Thieu
       buoc ap lai dia chi thi man Cai dat nam duoi dia chi trang chu, F5 mo nham man va mat
       thay doi (Codex fbf05ff). */
    var oLai = function () { try { history.pushState({ vgbD: giu }, '', location.href); } catch (e) { } vgbApNac(); };
    /* Lui bang nut Back cua trinh duyet: cat chong man hinh VA cat luon
       chong dia chi, roi ap lai dia chi cua nac con lai. Thieu hai viec sau
       thi man da lui ma thanh dia chi van mang duoi cua man vua roi.
       Cat luon chong vi tri cuon roi hen tra lai vi tri cua nac con lai.
       Day chinh la duong anh Viet di khi bam nut Back cua trinh duyet
       (28/08/2026): thieu hai lenh nay thi danh sach ve dau trang. */
    var cat = function () {
      S.stack.length = d + 1; S.duong.length = d + 1; S.cuon.length = d + 1;
      vgbSauCat();
      vgbHenTraCuon();
      vgbApNac(); render();
    };
    var cau = vgbCauRoi(d);
    if (cau) {
      confirmSheet('Chưa lưu', cau, 'Rời đi, bỏ thay đổi', true)
        .then(function (ok) { if (ok) cat(); else oLai(); });
      return;
    }
    if (roiPhieuDo(S.stack[d])) {
      confirmSheet('Phiếu đang soạn dở', 'Rời màn này thì danh sách món đang chọn sẽ mất.', 'Rời đi, bỏ phiếu nháp', true)
        .then(function (ok) { if (ok) { S.draft = null; cat(); } else oLai(); });
      return;
    }
    cat(); return;
  }
  if (d + 1 > S.stack.length) {
    /* Nut Tien hoac moc cu con sot lai: khong dung lai man hinh nao duoc, chi dong bo lai moc */
    try { history.replaceState({ vgbD: S.stack.length - 1 }, '', location.href); } catch (e) { }
  }
}
function reset(fn) {
  var slug = '';
  try { if (window.vgbSlugSapMo) slug = window.vgbSlugSapMo(); } catch (e) { }
  /* v619: sắp vẽ màn đăng nhập thì ghi địa chỉ đang mở TRƯỚC khi vgbApNac
     đổi nó về /bep, để đăng nhập xong quay lại đúng chỗ (Codex 4402066952). */
  try { if (typeof scrLogin === 'function' && fn === scrLogin && window.vgbGhiDich) window.vgbGhiDich(); } catch (e) { }
  vgbBoChuaLuu();
  S.stack = [fn];
  S.duong = [slug];
  S.cuon = [0];
  VGB_CHO_TRA = 0;
  try { history.replaceState({ vgbD: 0 }, '', location.href); } catch (e) { }
  vgbApNac();
  return render();
}
/* TRA VE ket qua cua ham man hinh, dung nuot di.

   Phan lon man hinh la `async`: no ve tam mot cai dong ho cat roi `await`
   du lieu, xong moi ve that. Nuot promise di thi ai goi render() cung khong
   biet luc nao man ve xong.

   Ngay 23/08/2026 dinh dung loi do: __boot goi reset(scrHome) roi mo ngay
   man theo dia chi, nhung scrHome ve THAT muon hon va de len man vua mo,
   nen F5 tai /don-da-huy van ra trang chu. */
/* Mở ô chung/chuông trong lúc khởi động: màn con đọc vai sau cùng lời đáp,
   không tự khởi động lần hai hay vẽ với vai rỗng. Bỏ lượt đã chuyển đi. */
function vgbSauKhoiDong(f, lan) {
  return function () {
    return MASTER_NAP.p.then(function () { if (lan === VGB_SO_VE && S.stack[S.stack.length - 1] === f) return f(); });
  };
}
function render() {
  var f = S.stack[S.stack.length - 1]; VGB_SO_VE++; VGB_DA_GO = [];
  if (!f) return;
  var lan = VGB_SO_VE, p;
  if (MASTER_NAP && MASTER_NAP.user === S.user && f !== scrHome) f = vgbSauKhoiDong(f, lan);
  try { p = f(); } catch (e) { vgbManHong(e, lan); return; }
  /* v913: van tra NGUYEN promise cho nguoi goi (__boot con await), chi gan them
     mot lop bat loi de man khong dung mai o dong ho cat. */
  if (p && typeof p.then === 'function') p.then(null, function (e) { vgbManHong(e, lan); });
  if (typeof qdKhoaVe === 'function') qdKhoaVe();
  return p;
}

/* v913 MAN KHONG DUOC DUNG MAI O DONG HO CAT (Test cham cong 20/12/2026: Phieu
   yeu cau san xuat hien dong ho cat, khong xem duoc don).

   Man async ve khung cho roi `await` may chu. Loi chuyen thanh Error co cau
   (het gio, mat mang, thieu quyen) nhung truoc day khong ai bat: render()
   tra promise ra ngoai, go() bo di, va man dung o dong ho cat mai mai, nguoi
   dung khong biet vi sao. Nay render() bat loi cua MOI man:
   - man da sang man khac (bam lui, mo man moi) thi bo qua;
   - than man con la khung cho thi thay bang the loi co cau va nut Thu lai;
   - man da ve noi dung that thi chi ghi console, khong che noi dung. */
function vgbDangCho(html) {
  /* THUAN: than man chi con khung cho (dong ho cat, co the kem mot dong "Dang ..."). */
  var s = String(html == null ? '' : html);
  if (s.indexOf('⏳') < 0) return false;
  if (/<(button|input|select|textarea|a)\b/i.test(s)) return false;
  var chu = s.replace(/<[^>]*>/g, ' ').replace(/&[a-z#0-9]+;/gi, ' ').replace(/⏳/g, ' ').replace(/\s+/g, ' ').trim();
  return chu === '' || (chu.length <= 80 && /^(Đang|Dang)\b/.test(chu));
}
function vgbCauManHong(e) {
  /* THUAN: cau bao cho nguoi dung. Thieu quyen thi noi ro can lam gi. */
  var goc = errMsg(e);
  var ex = String((e && e.exc_type) || '');
  if ((e && e.status === 403) || ex.indexOf('PermissionError') >= 0) {
    return 'Tài khoản của bạn chưa có quyền xem mục này. Báo quản lý bộ phận để cấp quyền.' + (goc ? '\nMáy chủ báo: ' + goc : '');
  }
  return goc || 'Chưa mở được màn này.';
}
function vgbTheManHong(cau) {
  /* THUAN: the loi thay cho khung cho. */
  return '<div class="emp" data-vgbmanhong="1"><div class="e1">⚠️</div>' +
    '<div class="e2">Chưa mở được màn này</div>' +
    '<div style="font-size:14px;line-height:1.5;color:var(--ui-text-2,#475467);white-space:pre-line;margin:6px 0 0">' + h(cau) + '</div>' +
    '<button type="button" class="btn" data-vgbthulai="1" style="min-height:44px;margin:14px auto 0;padding:0 24px">Thử lại</button></div>';
}
function vgbManHong(e, lan) {
  try { console.error('[vgb] man loi', e); } catch (x) { }
  if (lan !== VGB_SO_VE) return;
  var ob = document.getElementById('vgbBody');
  /* Đang gõ tìm mà máy chủ lỗi: màn cũ còn nguyên (khung chờ không vẽ), nên báo bằng một dòng nổi. */
  if (ob && ob.getAttribute && ob.getAttribute('aria-busy')) { ob.removeAttribute('aria-busy'); toast(vgbCauManHong(e), 5000); return; }
  if (!ob || !vgbDangCho(ob.innerHTML)) return;
  ob.innerHTML = vgbTheManHong(vgbCauManHong(e));
  var nut = ob.querySelector('[data-vgbthulai]');
  if (nut) nut.onclick = function () { render(); };
}

/* PR B (vòng 2 kiểm giao diện, 22/11/2026): MÀN CŨ KHÔNG ĐƯỢC VẼ ĐÈ MÀN MỚI.

   Màn async vẽ khung chờ, `await` máy chủ rồi mới vẽ thật. Người dùng bấm
   sang màn khác (hoặc lùi, hoặc đổi ngày làm màn vẽ lại) trong lúc chờ thì
   lượt vẽ thật của lần mở cũ về SAU và ghi đè màn đang đứng: Codex thấy đang
   ở Đối soát COD thì màn Vận đơn quay lại.

   Gọi vgbManNay() ngay đầu màn (phần chạy đồng bộ trong render), sau mỗi
   `await` hỏi lại hàm nó trả về: false là đã có lần điều hướng khác, bỏ lượt
   vẽ. Đếm theo số lần render() chứ không theo tiêu đề: một màn có thể gọi
   thẳng màn khác để hiện kết quả (chốt ca xong hiện Đối soát ca), những lần
   đó không qua render nên không bị chặn nhầm. */
var VGB_SO_VE = 0;
/* Truyền chính hàm màn (vgbManNay(scrDonTreo)) khi màn còn được gọi thẳng để
   vẽ lại tại chỗ (bấm chip đổi kỳ, gõ tìm, đổi điểm bán) mà không qua
   render(): lần gọi mới nhất của cùng màn thắng, lời đáp của lần trước về sau
   cũng bị bỏ (Codex kiểm v685, UI16). */
function vgbManNay(man) {
  var n = VGB_SO_VE, m = 0;
  if (man) m = man.vgbLuot = (man.vgbLuot || 0) + 1;
  return function () { return n === VGB_SO_VE && (!man || man.vgbLuot === m); };
}

/* GIU VI TRI CUON, dung chung cho MOI man hinh.

   Man nao cung ve lai bang cach ghi de root.innerHTML, nen moi lan bam mot
   nut la khung cuon moi tinh va nguoi dung bi nem len dau trang. Anh Viet
   bao lan dau 09/08/2026 o man tinh tien quay, va lan hai 22/08/2026 o man
   thanh toan truoc cho NCC: *"cu bam nut nao trong phieu la lai bi cuon ve
   dau trang"*.

   BAN VA DAU TIEN CHUA DU, VA DAY LA LY DO
   ----------------------------------------
   Ban truoc doc vi tri cuon ngay dau `frame()` roi tra lai o cuoi. Nghe thi
   dung, nhung hau het man hinh goi `frame()` HAI LAN cho mot lan bam:

       frame(tieu_de, '<div class="emp">⏳ Dang tai...</div>');   // lan 1
       ... await may chu ...
       frame(tieu_de, noi_dung_that);                            // lan 2

   Lan 1 ve ra mot khung ngan tun, scrollTop tut ve 0. Lan 2 doc scrollTop
   thay 0, tuong nguoi dung dang o dau trang, va ghi de mat vi tri that.
   Cang nhieu man dung khung cho thi cang dinh, nen nhin vao thi giong nhu
   "bam nut nao cung nhay len dau".

   CACH CHUA
   ---------
   Ghi vi tri NGAY LUC NGUOI DUNG CUON chu khong doi den luc ve lai man. Cai
   bay duy nhat: chinh minh dat `scrollTop` cung sinh ra su kien `scroll`, va
   luc khung con ngan thi trinh duyet ket qua ve 0 - neu ghi lai gia tri do
   thi vi tri lai mat lan nua. Nen co co `VGB_DANG_TRA` de bo qua dung nhung
   su kien do minh gay ra.

   Doi sang man khac thi tieu de khac, xoa vi tri de bat dau tu dau trang. */
var VGB_TD = '', VGB_CUON = 0, VGB_DANG_TRA = 0;

/* v1006 NÚT TẢI LẠI TRÊN MỌI MÀN (anh Việt 24/12/2026), cạnh nút Trang chủ.

   Bấm là chạy lại đúng hàm của màn đang đứng (render), nên màn hỏi lại máy chủ
   mà vẫn ở chỗ cũ: không về trang chủ, không mất bộ lọc giữ trong bộ nhớ, không
   nhảy lên đầu trang. KHÔNG tải lại cả app: việc đó là của nút Bản mới (73).

   Màn cần cách riêng thì khai trong tuỳ chọn của frame:
     taiLai:  hàm tải lại của riêng màn (màn giữ số liệu trong bộ nhớ, hoặc phải
              cất số đang gõ trước khi vẽ lại). Hàm này tự lo phần đang nhập.
     dangDo:  hàm trả true khi còn thay đổi chưa lưu trong bộ nhớ của màn.

   Không được làm mất số đang nhập:
   - biết chắc còn phần chưa lưu (S.chuaLuu, bản nháp phần 48, dangDo): không tải, báo lưu trước;
   - có ô vừa gõ mà không biết đã lưu chưa: hỏi lại một câu.
   Màn không hỏi máy chủ câu nào (số liệu do màn trước đưa sang): nói thật, không giả vờ đã mới. */
var VGB_KHUNG_OPT = {};      /* tuỳ chọn của lần frame() gần nhất */
var VGB_TAI = null;          /* {man: hàm màn đang tải lại}; null là rảnh */
var VGB_DA_GO = [];          /* các ô người dùng đã gõ từ lần render() gần nhất: [ô, giá trị lúc đầu] */
var VGB_TAI_TOI_THIEU = 500; /* mũi tên quay ít nhất chừng này để thấy là đã bấm */

/* THUẦN: ô tìm và ô lọc thì gõ không phải là nhập liệu. */
function vgbLaOTim(el) {
  var g = function (k) { return String((el.getAttribute && el.getAttribute(k)) || ''); };
  if (g('type').toLowerCase() === 'search' || (el.closest && el.closest('.srch'))) return true;
  return /tim(?![a-z])|tim[A-Z]|Tim/.test(String(el.id || '')) || /🔎|^\s*(gõ để )?(tìm|lọc)/i.test(g('placeholder'));
}
function vgbGiaTriO(el) {
  var ty = String(el.type || '').toLowerCase();
  return (ty === 'checkbox' || ty === 'radio') ? (el.checked ? '1' : '') : String(el.value == null ? '' : el.value);
}
function vgbGiaTriDau(el) {
  var ty = String(el.type || '').toLowerCase();
  if (ty === 'checkbox' || ty === 'radio') return el.defaultChecked ? '1' : '';
  return el.defaultValue == null ? null : String(el.defaultValue);
}
function vgbGhiGo(e) {
  var el = e && e.target;
  if (!el || e.isTrusted === false || !/^(INPUT|TEXTAREA|SELECT)$/.test(String(el.tagName || '').toUpperCase())) return;
  if (!root || !root.contains || !root.contains(el) || vgbLaOTim(el)) return;
  if (VGB_DA_GO.some(function (x) { return x[0] === el; })) return;
  VGB_DA_GO.push([el, vgbGiaTriDau(el)]);
}
/* Còn ô nào đang khác lúc mở không. Màn tự vẽ lại làm ô rời trang thì không biết
   chữ đã đi đâu nên coi là còn (chỉ dẫn tới một câu hỏi); trừ ô ngày, ô chọn, ô
   tích: các ô đó trên màn danh sách là bộ lọc, chọn xong màn vẽ lại ngay. */
function vgbConGo() {
  return VGB_DA_GO.some(function (x) {
    var el = x[0], ty = String(el.type || '').toLowerCase();
    if (el.isConnected === false) return !/^(date|month|week|time|checkbox|radio|select-one)$/.test(ty);
    return x[1] === null || vgbGiaTriO(el) !== x[1];
  });
}
/* Biết chắc màn còn thay đổi chưa lưu. */
function vgbConDo(opt) {
  if (opt.dangDo && opt.dangDo()) return true;
  if (typeof opt.taiLai === 'function') return false;
  if (roiChuaLuu() || roiPhieuDo(null)) return true;
  return typeof sdDangDo === 'function' && sdDangDo();
}
function vgbQuayNut(bat) {
  var n = document.getElementById('vgbTai');
  if (!n) return;
  if (n.classList) n.classList.toggle('quay', !!bat);
  n.setAttribute('aria-busy', bat ? 'true' : 'false');
}
async function vgbTaiLaiMan() {
  var man = S.stack[S.stack.length - 1], opt = VGB_KHUNG_OPT || {};
  if (!man || (VGB_TAI && VGB_TAI.man === man)) return;
  if (vgbConDo(opt)) return toast('Màn này còn phần chưa lưu. Lưu xong rồi bấm tải lại, để khỏi mất phần đang nhập.', 5000);
  if (typeof opt.taiLai !== 'function' && !(typeof sdDangGiu === 'function' && sdDangGiu()) && vgbConGo()) {
    if (!await confirmSheet('Tải lại màn này?', 'Bạn vừa nhập trên màn này. Phần nào chưa lưu sẽ mất.', 'Tải lại', true)) return;
    if (S.stack[S.stack.length - 1] !== man) return;
  }
  var tai = VGB_TAI = { man: man }, goi = VGB_SO_GOI, loi = null, cuon = VGB_CUON;
  vgbQuayNut(1);
  var cho = new Promise(function (r) { setTimeout(r, VGB_TAI_TOI_THIEU); });
  try { await (typeof opt.taiLai === 'function' ? opt.taiLai() : render()); } catch (e) { loi = e; }
  var conDay = VGB_TAI === tai && S.stack[S.stack.length - 1] === man;
  if (loi) {
    /* Khung chờ thì vgbManHong đã thay bằng thẻ lỗi; màn còn nội dung cũ thì phải nói, không để tưởng là số mới. */
    if (conDay && !document.querySelector('[data-vgbmanhong]')) toast('Chưa tải lại được: ' + vgbCauManHong(loi), 6000);
  } else if (conDay && typeof opt.taiLai !== 'function' && VGB_SO_GOI === goi) {
    toast('Màn này dùng số liệu của màn trước. Bấm quay lại rồi mở lại để có số mới nhất.', 5000);
  }
  /* Màn vẽ khung trước, đổ danh sách sau thì lúc dựng khung chưa đủ dài để giữ chỗ (đo trên
     Chat tư vấn khách): xong rồi trả lại lần nữa, chỉ khi màn đang bị kéo về đầu. */
  var traCho = function () {
    var ob = document.getElementById('vgbBody');
    if (cuon > 0 && ob && !ob.scrollTop && VGB_TAI === tai && S.stack[S.stack.length - 1] === man) vgbTraCuon(ob, VGB_CUON = cuon);
  };
  traCho();
  await cho;
  traCho();
  if (VGB_TAI === tai) { VGB_TAI = null; vgbQuayNut(0); }
}

/* Vi tri dang cho duoc tra lai sau mot lan lui. 0 la khong co hen nao.

   Phai la mot bien rieng chu khong gan thang vao VGB_CUON, vi `frame()` xoa
   VGB_CUON moi khi tieu de doi - ma lui ve thi tieu de LUON doi. */
var VGB_CHO_TRA = 0;

/* Goi sau khi da cat bot chong: hen tra lai vi tri cuon cua nac con lai.

   Dung cho ca nut ‹ trong app lan nut Back cua trinh duyet. Nut Back co the
   nhay lui may nac mot lan, nhung ham nay chi doc nac tren cung sau khi cat
   nen bao nhieu nac cung dung. */
function vgbHenTraCuon() {
  VGB_CHO_TRA = Number(S.cuon[S.cuon.length - 1]) || 0;
}

function vgbTheoDoiCuon(ob) {
  if (!ob || ob.vgbDaNghe) return;
  ob.vgbDaNghe = 1;
  ob.addEventListener('scroll', function () {
    if (VGB_DANG_TRA) return;
    VGB_CUON = ob.scrollTop || 0;
  }, { passive: true });
}

function vgbTraCuon(ob, dat) {
  if (!ob || !dat) return;
  VGB_DANG_TRA = 1;
  ob.scrollTop = dat;
  var thoi = function () { VGB_DANG_TRA = 0; };
  try {
    requestAnimationFrame(function () {
      /* Anh mon, ma QR... tai xong moi day chieu cao len, dat lai mot nhip
         nua cho chac. Chi dat khi khung dang o 0, tuc lan truoc bi ket. */
      if (ob.isConnected && ob.scrollTop !== dat && ob.scrollTop === 0) ob.scrollTop = dat;
      requestAnimationFrame(thoi);
    });
  } catch (e) { setTimeout(thoi, 80); }
}

/* Ô ĐANG GÕ KHÔNG ĐƯỢC BỊ THAY (v1048, anh Việt 25/12/2026: gõ telex ở ô tìm, chữ w thành ư rồi gõ
   tiếp không được, bàn phím giật).

   Trước đây gõ một nhịp là cả màn dựng lại, ô đang gõ bị bỏ đi, ô MỚI được đặt con trỏ vào. Bàn phím
   điện thoại coi đó là ô khác nên quên chữ đang ghép (telex), đóng rồi mở lại, và chữ gõ trong lúc chờ
   máy chủ bị chép đè. Nay frame() (và vgbVeGiuO cho khối con) thay mọi thứ QUANH ô đang gõ, chính ô đó
   thì để yên trên trang. Màn KHÔNG tự focus lại ô tìm sau khi vẽ: ca thu_o_go_giu_1048 canh.

   Chỉ giữ khi việc cuối cùng người dùng làm là GÕ. Vừa bấm chip, nút, dòng thì vẽ mới như thường. */
var VGB_GO = null;   /* {o: ô đang gõ, enter: 1 khi vừa bấm Enter} */
function vgbLaOChu(o) {
  var t = String(o && o.tagName || '').toUpperCase();
  return t === 'TEXTAREA' || (t === 'INPUT' && !/^(date|time|month|week|datetime-local|checkbox|radio|file|range|color|button|submit)$/.test(o.type || 'text'));
}
document.addEventListener('input', function (e) { VGB_GO = vgbLaOChu(e.target) ? { o: e.target } : null; }, true);
document.addEventListener('click', function (e) { if (VGB_GO && e.target !== VGB_GO.o) VGB_GO = null; }, true);
document.addEventListener('keydown', function (e) {
  if (e.key === 'Enter' && !e.isComposing && VGB_GO && e.target === VGB_GO.o) VGB_GO.enter = 1;
}, true);
/* Ô đang gõ nằm trong `goc`, không có thì null. */
function vgbODangGo(goc) {
  var o = VGB_GO && VGB_GO.o;
  return o && goc && document.activeElement === o && goc.contains(o) ? o : null;
}
/* Tìm đúng ô đó trong bản vẽ mới: theo id, không có id thì theo một thuộc tính data- chỉ ô đó mang. */
/* Ô số đã qua osoGan (00-nen.js) thành type="text", bản vẽ mới còn type="number": vẫn là một ô. */
function vgbKieuO(o) { return o.__oso || o.type === 'number' || (o.getAttribute && o.getAttribute('data-oso') != null) ? 'so' : o.type; }
function vgbTimLaiO(o, goc, moi) {
  var dau = function (v) { return '"' + String(v).replace(/["\\]/g, '\\$&') + '"'; };
  var thu = o.id ? ['[id=' + dau(o.id) + ']'] : Array.prototype.filter.call(o.attributes, function (a) { return a.name.indexOf('data-') === 0; })
    .map(function (a) { return '[' + a.name + '=' + dau(a.value) + ']'; });
  for (var i = 0; i < thu.length; i++) {
    var m = moi.querySelectorAll(thu[i]);
    if (m.length === 1 && goc.querySelectorAll(thu[i]).length === 1 && m[0].tagName === o.tagName && vgbKieuO(m[0]) === vgbKieuO(o)) return m[0];
  }
  return null;
}
/* Nút được giữ lại thì các lượt nghe của bản vẽ trước phải gỡ, không thì mỗi nhịp gõ gắn chồng một lượt. */
var VGB_NGHE = ['onclick', 'oninput', 'onchange', 'onkeydown', 'onkeyup', 'onfocus', 'onblur', 'onsearch', 'onpaste'];
function vgbGhiNghe(goc) {
  Array.prototype.forEach.call(goc.querySelectorAll('input,textarea'), function (o) {
    if (!vgbLaOChu(o)) return;
    for (var n = o; n && n !== goc && !n.__vgbNghe; n = n.parentNode) (function (n) {
      var ds = n.__vgbNghe = [], that = n.addEventListener;
      n.addEventListener = function (k, f, c) { ds.push([k, f, c]); return that.call(n, k, f, c); };
    })(n);
  });
}
function vgbGoNghe(n) {
  (n.__vgbNghe || []).splice(0).forEach(function (x) { n.removeEventListener(x[0], x[1], x[2]); });
  VGB_NGHE.forEach(function (k) { if (n[k]) n[k] = null; });
  n.vgbDaNghe = 0; /* lượt nghe cuộn vừa gỡ, để vgbTheoDoiCuon gắn lại (Codex #1020) */
}
function vgbChepThuocTinh(cu, moi, laO) {
  /* Lớp uib- do giao diện mới gắn sau khi vẽ, bản vẽ mới không có: giữ lại. */
  var lop = Array.prototype.filter.call(cu.classList, function (c) { return /^ui(b-|k|dau)/.test(c); });
  if (!laO) Array.prototype.slice.call(cu.attributes).forEach(function (a) { if (a.name !== 'class' && !moi.hasAttribute(a.name)) cu.removeAttribute(a.name); });
  Array.prototype.forEach.call(moi.attributes, function (a) {
    if (a.name === 'class' || (laO && /^(id|type|value)$/.test(a.name))) return;
    if (cu.getAttribute(a.name) !== a.value) cu.setAttribute(a.name, a.value);
  });
  var c = Array.prototype.slice.call(moi.classList).concat(lop.filter(function (x) { return !moi.classList.contains(x); })).join(' ');
  if ((cu.getAttribute('class') || '') !== c) cu.setAttribute('class', c);
}
/* Vẽ `html` vào `goc`. Trả true khi ô đang gõ được giữ nguyên trên trang. */
function vgbVeGiuO(goc, html) {
  var o = vgbODangGo(goc), enter = o && VGB_GO.enter, giu = false;
  if (o) {
    var khuon = document.createElement('template'); khuon.innerHTML = html;
    var m = vgbTimLaiO(o, goc, khuon.content), cu = [], moi = [], n;
    if (m) {
      for (n = o; n !== goc; n = n.parentNode) cu.push(n);
      for (n = m; n !== khuon.content; n = n.parentNode) moi.push(n);
      giu = cu.length === moi.length && cu.every(function (x, i) { return x.tagName === moi[i].tagName; });
    }
    if (giu) {
      cu.forEach(function (x, i) {
        var cha = x.parentNode, y = moi[i], c;
        vgbGoNghe(x);
        vgbChepThuocTinh(x, y, x === o);
        while (x.previousSibling) cha.removeChild(x.previousSibling);
        while (x.nextSibling) cha.removeChild(x.nextSibling);
        while ((c = y.parentNode.firstChild) !== y) cha.insertBefore(c, x);
        while ((c = y.nextSibling)) cha.appendChild(c);
      });
      /* Chữ người dùng đang gõ là đúng nhất. Riêng vừa bấm Enter thì màn có thể đã nhận chữ và xoá ô. */
      if (enter && m.value !== o.value && m.value !== o.value.trim()) o.value = m.value;
      if (o.defaultValue !== m.defaultValue) o.defaultValue = m.defaultValue;
      if (enter) VGB_GO.enter = 0;
    } else if (m) {
      /* Khung quanh ô đã đổi hẳn: đành thay ô, nhưng trả đủ chữ và con trỏ. */
      var chu = enter && m.value !== o.value.trim() ? m.value : o.value, a = o.selectionStart, b = o.selectionEnd;
      goc.innerHTML = ''; goc.appendChild(khuon.content);
      m.value = chu;
      try { m.focus({ preventScroll: true }); if (a != null) m.setSelectionRange(a, b); } catch (e) { }
      VGB_GO = { o: m };
    } else goc.innerHTML = html;
  } else goc.innerHTML = html;
  try { vgbGhiNghe(goc); } catch (e) { }
  return giu;
}
/* Khung chờ ("Đang tải...") của chính màn đang gõ thì không vẽ: vẽ là mất ô, bàn phím tụt. */
function vgbKhungCho(html) {
  if (vgbDangCho(html)) return true;
  var s = String(html == null ? '' : html);
  return !/<(button|input|select|textarea|a)\b/i.test(s) && /^\s*Đang\b.{0,80}$/.test(s.replace(/<[^>]*>/g, ' '));
}

/* v1143: dòng nhỏ dưới tên màn (opt.phu), cho màn có tên riêng như Madeleine. */
function vgbDongPhu(opt) {
  return opt.phu ? ' <small style="display:block;font-size:13px;font-weight:500;opacity:.75">' + h(opt.phu) + '</small>' : '';
}

function frame(title, bodyHtml, opt) {
  opt = opt || {};
  if (VGB_TD === title && vgbKhungCho(bodyHtml) && vgbODangGo(document.getElementById('vgbBody'))) {
    var dangCho = document.getElementById('vgbBody');
    dangCho.setAttribute('aria-busy', 'true');
    return dangCho;
  }
  /* Tieu de tab trinh duyet theo man hinh, liec tab biet ngay dang o dau */
  try { document.title = (title && title !== APPNAME) ? title + ' · Vagabond' : APPNAME; } catch (e) { }
  var doiMan = (VGB_TD !== title);
  /* Vua lui ve mot nac cu thi tra lai dung cho nguoi ta dang doc, DU tieu de
     co khac. Doc mot lan roi xoa hen: man do co ve lai lan hai cho du lieu
     that thi da co VGB_CUON giu cho. */
  if (VGB_CHO_TRA > 0) { VGB_CUON = VGB_CHO_TRA; VGB_CHO_TRA = 0; doiMan = false; }
  /* Đang tải lại đúng màn này: tiêu đề khung chờ có thể khác tiêu đề thật, vẫn giữ chỗ đang đọc. */
  else if (doiMan && VGB_TAI && VGB_TAI.man === S.stack[S.stack.length - 1]) doiMan = false;
  else if (doiMan) VGB_CUON = 0;
  VGB_TD = title;
  VGB_KHUNG_OPT = opt;
  var giuCuon = (!doiMan && VGB_CUON > 0);
  var showBack = S.stack.length > 1;
  /* UI Nghe si cong nghe (PR 1): giao dien moi co dau trang rieng (bieu tuong
     net, nhan doc cho nut chi co hinh, nut Tro ly len dau trang). Nhanh cu ben
     duoi giu nguyen tung ky tu: tat cong tac la ve dung khung cu. */
  var uiDau = (typeof uiB === 'function' && uiB()) ? uiBKhungDau(title, showBack, opt) : '';
  var giuO = vgbVeGiuO(root, uiDau ? uiDau +
    '<div class="vb" id="vgbBody">' + bodyHtml + '</div>' +
    (opt.footer ? '<div class="vf">' + opt.footer + '</div>' : '') +
    (opt.fab ? '<button class="fab" id="vgbFab" aria-label="Thêm mới">+</button>' : '') :
    '<div class="vh">' +
      (showBack ? '<button class="ic" id="vgbBack">&#8249;</button>' :
        /* v619: màn gốc đeo chuông thông báo ở góc trái (59-chuong.js). */
        (window.vgbNutChuong ? window.vgbNutChuong() : '<span class="ic"></span>')) +
      (showBack ? '<button class="ic" id="vgbHome" aria-label="Ve trang chu">&#127968;</button>' : '') +
      '<button class="ic" id="vgbTai" aria-label="Tải lại màn này"><span class="uii">&#8635;</span></button>' +
      '<b>' + h(title) + vgbDongPhu(opt) + '</b>' +
      (opt.action ? '<button class="ic" id="vgbAct">' + opt.action + '</button>' : '') +
      (showBack ? (opt.action ? '' : '<span class="ic"></span>') : '<button class="ic" id="vgbAcc" aria-label="Tai khoan">&#128100;</button>') +
    '</div>' +
    '<div class="vb" id="vgbBody">' + bodyHtml + '</div>' +
    (opt.footer ? '<div class="vf">' + opt.footer + '</div>' : '') +
    (opt.fab ? '<button class="fab" id="vgbFab">+</button>' : ''));
  /* v617: màn có thanh nút dưới đáy thì nhấc nút Trợ lý lên trên thanh đó.
     Trước đây nút tròn nằm đè lên nút Lưu nháp của màn Chiến dịch và nút
     Gộp tuyến của Vận đơn (ảnh chụp 28/10/2026). Nút đã kéo đi chỗ khác thì
     giữ chỗ người dùng chọn (kiểu inline thắng lớp). */
  try {
    var vgbVf = root.querySelector('.vf');
    document.body.classList.toggle('vgb-co-vf', !!vgbVf);
    document.documentElement.style.setProperty('--vgb-vf', vgbVf ? vgbVf.offsetHeight + 'px' : '0px');
  } catch (e) { }
  var b = document.getElementById('vgbBack'); if (b) b.onclick = back;
  try { if (!showBack && window.vgbGanChuong) window.vgbGanChuong(); } catch (e) { }
  var hb = document.getElementById('vgbHome'); if (hb) hb.onclick = function () {
    /* v596 Codex #480: nut nha cat ca chong, nen cung qua cua hoi chung. */
    var cau = vgbCauRoi(-1);
    if (cau) {
      confirmSheet('Chưa lưu', cau, 'Rời đi, bỏ thay đổi', true)
        .then(function (ok) { if (ok) reset(scrHome); });
      return;
    }
    if (roiPhieuDo(scrHome)) {
      confirmSheet('Phiếu đang soạn dở', 'Máy đã tự lưu nháp phiếu này, mở lại ở mục Phiếu đang soạn dở trên trang chủ.', 'Về trang chủ', true)
        .then(function (ok) { if (ok) { S.draft = null; reset(scrHome); } });
      return;
    }
    reset(scrHome);
  };
  var tb = document.getElementById('vgbTai'); if (tb) tb.onclick = function () { vgbTaiLaiMan(); };
  if (VGB_TAI && VGB_TAI.man === S.stack[S.stack.length - 1]) vgbQuayNut(1);
  var ab = document.getElementById('vgbAcc'); if (ab) ab.onclick = function () { go(scrAccount); };
  var a = document.getElementById('vgbAct'); if (a && opt.onAction) a.onclick = opt.onAction;
  var f = document.getElementById('vgbFab'); if (f && opt.onFab) f.onclick = opt.onFab;
  dSkin(root);
  /* v854: nút tải lại tròn khi máy chủ có bản mới (73-ban-moi.js). Gắn TRƯỚC khi đo tiêu đề. */
  try { banMoiSauKhung(root.querySelector('.vh')); } catch (e) { }
  if (uiDau) uiBDauTrang(root.querySelector('.vh'));
  var moiOb = document.getElementById('vgbBody');
  vgbTheoDoiCuon(moiOb);
  if (giuCuon && !giuO) vgbTraCuon(moiOb, VGB_CUON);
  return moiOb;
}

document.addEventListener('input', vgbGhiGo, true);
document.addEventListener('change', vgbGhiGo, true);

/* ---------- 4. Master data ---------- */
var MASTER_NAP = null;
function loadMasters() {
  syncUser();
  if (MASTER_NAP && MASTER_NAP.user === S.user) return MASTER_NAP.p;
  var nap = {user:S.user};
  nap.p = loadMastersDoc().finally(function () { if (MASTER_NAP === nap) MASTER_NAP = null; });
  MASTER_NAP = nap;
  return nap.p;
}
async function loadMastersDoc() {
  syncUser();
  var quyen = tcCuaQuyen();
  if (S.wh.length && S.masterUser === S.user) return;
  var masterUser = S.user, quyenLuot = ++quyen.luot;
  var _kd = null;
  try { _kd = await api('vagabond.nhan_su.khoi_dong', {}); } catch (e) { _kd = null; }
  if (S.user !== masterUser || TC_QUYEN.luot !== quyenLuot) return;
  tcNhanQuyen(_kd && _kd.o_trang_chu, masterUser, quyenLuot);
  S.quyenNen = _kd && _kd.quyen_nen || null;
  /* v701: hồ sơ nhân sự của chính người này (ô Hồ sơ nhân sự của tôi trên trang chủ). */
  S.hoSoNv = _kd && _kd.ho_so_nv || null;
  S.chamCong = _kd && _kd.cham_cong || null;
  /* v949: ô Brief thiết kế: người soạn, hoặc designer đang được giao brief (máy chủ quyết). */
  S.coBrief = _kd && _kd.brief || 0;
  /* v954: ô Kế hoạch marketing: người lập, hoặc người có việc được giao trong kế hoạch. */
  S.coKeHoach = _kd && _kd.ke_hoach_mkt || 0;
  /* v956: ô Tìm khách sỉ: Marketing, Sales, quản lý, giám đốc. */
  S.coTimSi = _kd && _kd.tim_si || 0;
  var r = (_kd && _kd.kho) ? [
    _kd.kho.map(function (n) { return { name: n }; }),
    _kd.nhom || [],
    (_kd.vai || []).map(function (v) { return { role: v }; })
  ] : await Promise.all([
    getList('Warehouse', { fields: ['name'], filters: { is_group: 0, disabled: 0, company: COMPANY }, limit_page_length: 200, order_by: 'name' }),
    getList('Item Group', { fields: ['name', 'parent_item_group', 'is_group', 'custom_bep_phu_trach'], limit_page_length: 0, order_by: 'name' }),
    getList('Has Role', { parent: 'User', fields: ['role'], filters: { parent: S.user || '__khong_co__', parenttype: 'User' }, limit_page_length: 100 })
  ]);
  if (S.user !== masterUser) return;
  S.masterUser = masterUser;
  S.wh = r[0].map(function (x) { return x.name; });
  S.roles = r[2].map(function (x) { return x.role; });
  S.gtree = {}; S.gis = {}; S.groups = []; S.gbep = {};
  r[1].forEach(function (g) {
    S.gis[g.name] = g.is_group ? 1 : 0;
    if (!g.is_group) S.groups.push(g.name);
    if (g.custom_bep_phu_trach) S.gbep[g.name] = g.custom_bep_phu_trach;
    var p = g.parent_item_group || '';
    if (!S.gtree[p]) S.gtree[p] = [];
    S.gtree[p].push(g.name);
  });
  r[1].forEach(function (g) {
    if (S.gbep[g.name]) return;
    var p = g.parent_item_group, n = 0;
    while (p && n < 8) { if (S.gbep[p]) { S.gbep[g.name] = S.gbep[p]; break; } var f = r[1].filter(function (x) { return x.name === p; })[0]; p = f ? f.parent_item_group : ''; n++; }
  });
  if (S.user) {
    try {
      var u = await api('frappe.client.get_value', { doctype: 'User', filters: { name: S.user }, fieldname: ['name', 'full_name', 'custom_phong_ban', 'custom_bo_phan', 'custom_kho_phu_trach'] });
      if (u && u.name === S.user) { S.me.full_name = u.full_name || ''; S.me.bo_phan = u.custom_phong_ban || u.custom_bo_phan || ''; S.me.khoGiu = String(u.custom_kho_phu_trach || '').split(',').map(function (s2) { return s2.trim(); }).filter(function (s2) { return !!s2; }); }
    } catch (e) { }
  }
  if (!S.me.full_name) { try { S.me.full_name = frappe.session.user_fullname || ''; } catch (e) { } }
  if (!S.me.bo_phan) { try { S.me.bo_phan = localStorage.getItem('vgb_bp_' + S.user) || ''; } catch (e) { } }
  try {
    var dp = await nenDemDanhSach('Department', { fields: ['name'], filters: { is_group: 0, disabled: 0 }, limit_page_length: 0 });
    if (dp && dp.length) DEPTS = dp.map(function (x) { return x.name; }).sort(function (a, b2) { return (deptRank(a) - deptRank(b2)) || (a < b2 ? -1 : 1); });
  } catch (e) { }
  /* Nut noi cua tro ly: gan SAU khi da biet vai cua nguoi dang dung, vi
     giai doan dau chi cap quan ly duoc thay nut. Boc try de mot loi o day
     khong lam chet ca buoc khoi dong. */
  try { tlGan(); } catch (e) { }
}

/* tat ca nhom la nam duoi cac nhom goc */
function leavesUnder(roots) {
  if (!roots || !roots.length) return null;
  var out = [];
  function walk(nm) {
    if (S.gis[nm]) { (S.gtree[nm] || []).forEach(walk); }
    else if (out.indexOf(nm) < 0) out.push(nm);
  }
  roots.forEach(walk);
  return out;
}
function hasRole(r) { return S.roles.indexOf(r) >= 0; }

/* Ai duoc vao phan he Thu mua: thu mua, ke toan, giam doc.

   Khop voi QUYEN_THU_MUA ben vagabond/quyen_phan_he.py - o day chi de an
   nut cho gon mat, con chan that su thi nam o may chu.

   Anh Viet 18/08/2026 bao cac nut mua hang "de chung chung khien toan bo
   nhan vien deu nhin thay". Thu pham la vai 'Bo phan dat hang' truoc day
   nam trong danh sach nay: vai do sinh ra de LAP YEU CAU MUA nen gan nhu ai
   cung co, ke ca bep va sales. Da go ra khoi day. */
function coQuyenMua() {
  return hasRole('System Manager') || hasRole('Thu mua') || hasRole('Giám đốc')
    || hasRole('Purchase Manager') || hasRole('Purchase User')
    || hasRole('Accounts Manager') || hasRole('Accounts User');
}

/* Ai duoc vao PHAN HE KE TOAN.

   Anh Viet 30/08/2026: *"sao lai de cho nhan vien vao trong phan he ke
   toan duoc co chu, phan he do em phai tat het cho nhan vien, chi ke
   toan/thu mua/giam doc duoc truy cap"*.

   Thu pham la dieu kien cu cua khoi Ke toan trong scrHome: no mo cho
   `isSales()`, ma isSales() thi ca thu ngan cung co. Nen thu ngan nhin
   thay Cong no phai tra, Tai san, But toan tay va Ho so thanh toan.

   Day chi de AN O. Chan that nam o may chu: moi mo dun ke toan deu co
   hang rao vai rieng (tai_san.QUYEN_XEM, but_toan.QUYEN_XEM,
   cong_no._kiem_quyen, hoan_tien._kiem_quyen). An o ma khong co hang rao
   thi goi thang API van lot. */
function coQuyenKeToan() {
  return hasRole('System Manager') || hasRole('Giám đốc')
    || hasRole('Accounts Manager') || hasRole('Accounts User')
    || hasRole('AP Kiểm soát (FIN)') || hasRole('AP Giám đốc')
    || hasRole('Thu mua') || hasRole('Purchase Manager') || hasRole('Purchase User');
}

/* v582 (Codex #449 vong 4): ai thay o Cong no phai thu trong khoi Ban hang.
   Cung tap voi cong_no.QUYEN_CONG_NO_THU (ca kiem chot hai ben khop). Thu
   ngan goi Quay chi co Sales User nen khong thay, dung bang quyen anh Viet
   chot 06/10/2026. Day chi de AN O, chan that o may chu. */
var QUYEN_CONG_NO_THU = ['System Manager', 'Giám đốc', 'Sales Manager', 'VGB - Quản lý cửa hàng',
  'Accounts User', 'Accounts Manager'];
function coQuyenCongNo() {
  return QUYEN_CONG_NO_THU.some(function (v) { return hasRole(v); });
}

/* #482 (Codex #483 vong 3): ai thay o Gia von tam tinh. Cung tap voi
   gia_von_tam.QUYEN_XEM (ca kiem chot hai ben khop), de Thu mua hay AP Kiem
   soat khong thay mot o bam vao chi ra loi quyen. Chi de AN O, chan that o
   may chu. */
var QUYEN_GVT = ['Accounts Manager', 'Accounts User', 'VGB - Quản lý công thức', 'System Manager',
  'Giám đốc', 'AP Giám đốc'];
function coQuyenGvt() {
  return QUYEN_GVT.some(function (v) { return hasRole(v); });
}

/* Ai duoc vao PHAN HE HRM (KPI va hoa hong).

   Anh Viet chot 01/09/2026: nut KPI "chi cho quan ly, ke toan, giam doc
   thay". Nhan vien thuong KHONG thay nut nay tren trang chu, nhung van xem
   duoc diem CUA CHINH MINH qua man rieng - do la thu lam KPI co tac dung,
   cuoi ky moi cho biet thi no chi la bang cham diem.

   Day chi de AN O. Chan that nam o may chu: kpi._kiem_quyen. */
function coQuyenHRM() {
  return hasRole('System Manager') || hasRole('Giám đốc') || hasRole('AP Giám đốc')
    || hasRole('Accounts Manager') || hasRole('Accounts User') || hasRole('Kế toán')
    || hasRole('Sales Manager') || hasRole('Quản lý cửa hàng') || hasRole('Bếp trưởng');
}

/* Ai duoc go dau huy mot phieu nhap. Khop voi QUYEN_HUY ben
   vagabond/chung_tu.py - o day chi de an nut, chan that nam o may chu. */
function coQuyenHuy() {
  return hasRole('System Manager') || hasRole('Accounts Manager') || hasRole('Accounts User');
}

/* ---------- Bep: dinh tuyen phieu yeu cau san xuat ---------- */
var BEPS = ['Bếp Pastry', 'Bếp Baker', 'Bếp Lab'];
function myKitchen() {
  var d = shortDep(S.me.bo_phan || '');
  for (var i = 0; i < BEPS.length; i++) if (d.indexOf(BEPS[i]) === 0) return BEPS[i];
  if (d.indexOf('Sonneto Lab') === 0 || d.indexOf('Lab') === 0) return 'Bếp Lab';
  return '';
}
function bepOfItem(it) { return it.bep || S.gbep[it.item_group] || ''; }
function autoKitchen(items) {
  var seen = {}, ks = [];
  (items || []).forEach(function (it) { var k = bepOfItem(it); if (k && !seen[k]) { seen[k] = 1; ks.push(k); } });
  if (!ks.length) return '';
  if (ks.length === 1) return ks[0];
  return 'Cả hai bếp';
}
function bepSeesRow(v) {
  var me = myKitchen();
  if (!me) return true;
  if (!v) return true;
  return v === me || v === 'Cả hai bếp';
}
function whOpts() { return S.wh.map(function (w) { return { value: w, label: shortWh(w) }; }); }


// Chỉ bỏ yêu cầu phụ khi máy chủ xác nhận không được đọc; không nuốt lỗi khác.
function nenCoQuyen(k) {
  return !(S.quyenNen && S.quyenNen[k] === false);
}
function nenDemDanhSach(dt, args) {
  if (S.quyenNen && S.quyenNen.doc && S.quyenNen.doc[dt] === false) return Promise.resolve([]);
  return getList(dt, args);
}

/* v767 (anh Việt 09/12/2026): khách CHỌN nhận mã qua Zalo hay WhatsApp; máy
   gửi đúng kênh đã chọn, không tự rơi sang kênh kia. Hai chip cạnh nhau, dùng
   chung cho Tính tiền (pos) và Hoá đơn hôm nay (dsv). */
function kenhMaChuan(k) { return k === 'whatsapp' ? 'whatsapp' : 'zalo'; }
function kenhMaTen(k) { return kenhMaChuan(k) === 'whatsapp' ? 'WhatsApp' : 'Zalo'; }
function kenhMaKieu(on) {
  return 'flex:1;min-height:44px;border-radius:22px;padding:0 12px;font-size:13.5px;font-weight:700;' +
    (on ? 'border:1.5px solid #0b7c93;background:#e0f2f7;color:#0b5566' : 'border:1.5px solid #cbd5e1;background:#fff;color:#475569');
}
function kenhMaChu(v, on) { return (on ? '✓ ' : '') + kenhMaTen(v); }
function kenhMaHtml(nhom, chon) {
  var k = kenhMaChuan(chon);
  function chip(v) {
    var on = k === v;
    return '<button type="button" class="kenh-ma-chip" data-kenhma="' + nhom + '" data-kenh="' + v + '" aria-pressed="' + on + '" ' +
      'style="' + kenhMaKieu(on) + '">' + kenhMaChu(v, on) + '</button>';
  }
  return '<div style="font-size:13px;color:#475569;margin:0 0 6px">Khách muốn nhận mã qua đâu?</div>' +
    '<div style="display:flex;gap:8px;margin-bottom:8px">' + chip('zalo') + chip('whatsapp') + '</div>';
}
/* Đổi chip tại chỗ, không vẽ lại cả khối: số điểm thu ngân vừa gõ giữ nguyên. */
function kenhMaGan(nhom, dat) {
  var ds = document.querySelectorAll('[data-kenhma="' + nhom + '"]');
  ds.forEach(function (b) {
    b.onclick = function () {
      var k = kenhMaChuan(b.getAttribute('data-kenh'));
      ds.forEach(function (x) {
        var on = x.getAttribute('data-kenh') === k;
        x.setAttribute('aria-pressed', on ? 'true' : 'false');
        x.setAttribute('style', kenhMaKieu(on));
        x.textContent = kenhMaChu(x.getAttribute('data-kenh'), on);
      });
      dat(k);
    };
  });
}
function kenhMaLoi(kq) {
  var k = kenhMaTen(kq && kq.kenh);
  var khac = k === 'Zalo' ? 'WhatsApp' : 'Zalo';
  return 'Chưa gửi được mã qua ' + k + '. ' + ((kq && kq.chi_tiet) ? kq.chi_tiet + '. ' : '') +
    'Hỏi khách có dùng ' + k + ' không, hoặc chạm chip ' + khac + ' rồi bấm lại.';
}
/* v1114: khối đổi điểm của MỘT hoá đơn đã lưu, dùng chung cho màn Chi tiết đơn (Sales) và màn bill Tạm tính
   của quầy (kể cả bill khách gọi món qua QR). Hai pha như diem_otp.py: xin mã thì máy chủ gửi tin tới số TRONG
   HỒ SƠ khách và ghi số điểm vào bản ghi mã; xác nhận chỉ gửi sáu số, KHÔNG gửi lại số điểm, không thì xin mã
   cho 100 điểm rồi xác nhận 100.000 điểm là ăn.
   st: { id: tiền tố id trên trang, si: tên hoá đơn, tru: kết quả diem_otp.tinh_trang, phien: lượt mã đang chờ,
         kenh, tuBill: 1 khi mở từ bill Tạm tính, ve(): vẽ lại khối, napLai(): nạp lại cả tờ sau khi tiền đổi }
   diemDonHtml THUẦN với st. */
function diemDonHtml(st) {
  var t = st.tru, id = st.id, ten = st.tuBill ? 'Bill này' : 'Đơn này';
  if (!t) return '';
  var nut = 'flex:none;width:auto;min-height:44px;margin:0;border-radius:10px;padding:0 14px;font-size:14px;font-weight:700;cursor:pointer;';
  var o = 'flex:1;min-width:0;min-height:44px;border-radius:10px;padding:8px 10px;';
  if (t.da_tru > 0) {
    return '<div style="margin-top:9px;padding:10px 12px;border-radius:10px;background:#ecfdf5;border:1.5px solid #a7f3d0;font-size:13.5px;line-height:1.5;color:#065f46">' +
      '<b>Đã dùng ' + money(t.da_tru) + ' điểm</b>, giảm ' + money(t.giam_diem) + ' đ.' +
      '<button type="button" id="' + id + 'GoDiem" style="' + nut + 'display:block;width:100%;margin-top:8px;border:1.5px solid #6ee7b7;background:#fff;color:#047857">Bỏ dùng điểm</button></div>';
  }
  if (!t.dung_duoc) return t.vi_sao ? '<div style="margin-top:8px;font-size:13px;line-height:1.5;color:#667085">' + h(t.vi_sao) + '</div>' : '';
  /* Mỗi lúc một việc: chưa xin mã thì ô số điểm, xin rồi thì ô mã. */
  if (!st.phien) {
    return '<div style="margin-top:9px;padding:10px 12px;border-radius:10px;background:#f8fafc;border:1.5px solid #e2e8f0">' +
      '<div style="font-size:13.5px;line-height:1.5;color:#475569;margin-bottom:8px">Khách có <b>' + money(t.so_du) + '</b> điểm. ' + ten + ' dùng được tối đa <b>' + money(t.toi_da) + '</b> điểm.</div>' +
      kenhMaHtml(id, st.kenh) +
      '<div style="display:flex;flex-direction:row;gap:8px">' +
      '<input id="' + id + 'DiemNhap" type="text" data-oso="tien" inputmode="numeric" min="1" max="' + t.toi_da + '" placeholder="Số điểm" aria-label="Số điểm muốn dùng" style="' + o + 'border:1.5px solid #cbd5e1;font-size:16px">' +
      '<button type="button" id="' + id + 'HetMuc" style="' + nut + 'border:1.5px solid #cbd5e1;background:#fff;color:#0b5566">Dùng tối đa</button></div>' +
      '<div id="' + id + 'DiemQuy" style="font-size:13px;color:#475569;margin-top:6px;min-height:19px"></div>' +
      '<button type="button" id="' + id + 'XinMa" style="' + nut + 'display:block;width:100%;margin-top:6px;border:0;background:#0f766e;color:#fff">Gửi mã xác nhận cho khách</button></div>';
  }
  var p = st.phien;
  return '<div style="margin-top:9px;padding:10px 12px;border-radius:10px;background:#fffbeb;border:1.5px solid #fde68a">' +
    '<div style="font-size:13.5px;line-height:1.5;color:#78350f;margin-bottom:8px">Đã gửi mã qua ' + kenhMaTen(p.kenh) + ' tới số đuôi <b>' + h(p.duoi_so) + '</b> của khách. Dùng <b>' +
    money(p.so_diem) + '</b> điểm, giảm <b>' + money(p.so_tien) + ' đ</b>.' + (p.gia_lap ? ' <span style="color:#b45309">(chạy thử, chưa gửi tin thật)</span>' : '') + '</div>' +
    '<div style="display:flex;flex-direction:row;gap:8px;align-items:center">' +
    '<input id="' + id + 'MaNhap" type="tel" data-khong-ngan="mã xác nhận" inputmode="numeric" maxlength="6" placeholder="Mã 6 số" aria-label="Mã xác nhận khách đọc" style="' + o + 'border:1.5px solid #fcd34d;font-size:18px;letter-spacing:4px;text-align:center;font-weight:700">' +
    '<button type="button" id="' + id + 'XacNhan" style="' + nut + 'border:0;background:#b45309;color:#fff">Trừ điểm</button></div>' +
    '<div style="display:flex;flex-direction:row;justify-content:space-between;align-items:center;margin-top:4px">' +
    '<span id="' + id + 'Dem" style="font-size:13px;color:#92400e;font-weight:700"></span>' +
    '<button type="button" id="' + id + 'HuyMa" style="' + nut + 'padding:0 4px;border:0;background:none;color:#92400e;text-decoration:underline">Đổi số điểm</button></div></div>';
}
function diemDonGan(st) {
  var o = function (x) { return document.getElementById(st.id + x); };
  var than = function (them) { them.si_name = st.si; if (st.tuBill) them.tu_bill = 1; return them; };
  /* Lỗi máy chủ phải nói ra: mã sai, điểm vừa hết, bill vừa chốt đều là việc thu ngân cần báo khách ngay. */
  async function goi(ham, them) {
    busy(true);
    try { return await api('vagabond.diem_otp.' + ham, than(them)); }
    catch (e) { toast((e && e.message) || 'Chưa làm được, thử lại.', 6000); return null; }
    finally { busy(false); }
  }
  kenhMaGan(st.id, function (k) { st.kenh = k; });
  var oN = o('DiemNhap');
  if (oN) {
    /* Quy ra tiền ngay khi gõ: thu ngân đọc cho khách số tiền chứ không đọc số điểm. */
    var quy = function () {
      var q = o('DiemQuy'), n = Number(oN.value) || 0;
      if (!q) return;
      q.style.color = n > st.tru.toi_da ? '#b3261e' : '#475569';
      q.textContent = n <= 0 ? '' : n > st.tru.toi_da ? 'Vượt mức tối đa ' + money(st.tru.toi_da) + ' điểm.' : 'Giảm ' + money(Math.floor(n * (st.tru.quy_doi || 1))) + ' đ.';
    };
    oN.oninput = quy;
    if (o('HetMuc')) o('HetMuc').onclick = function () { oN.value = st.tru.toi_da; quy(); };
    if (o('XinMa')) o('XinMa').onclick = async function () {
      var n = Number(oN.value) || 0;
      if (n <= 0) { toast('Nhập số điểm muốn dùng trước.'); oN.focus(); return; }
      if (n > st.tru.toi_da) { quy(); toast((st.tuBill ? 'Bill này' : 'Đơn này') + ' dùng được tối đa ' + money(st.tru.toi_da) + ' điểm.'); return; }
      var kq = await goi('xin_ma', { so_diem: n, kenh: kenhMaChuan(st.kenh) });
      if (!kq) return;
      if (!kq.ok) { toast(kenhMaLoi(kq), 6000); return; }
      st.phien = { duoi_so: kq.duoi_so, so_diem: kq.so_diem, so_tien: kq.so_tien, kenh: kq.kenh, gia_lap: kq.gia_lap, het_luc: Date.now() + kq.song_giay * 1000 };
      st.ve();
    };
  }
  var oM = o('MaNhap');
  if (oM) {
    oM.oninput = function () { oM.value = oM.value.replace(/\D/g, ''); };
    if (o('XacNhan')) o('XacNhan').onclick = async function () {
      var ma = (oM.value || '').replace(/\D/g, '');
      if (ma.length !== 6) { toast('Mã gồm 6 chữ số.'); oM.focus(); return; }
      var kq = await goi('xac_nhan', { ma: ma });
      if (!kq) { oM.value = ''; oM.focus(); return; }
      st.phien = null;
      toast('Đã trừ ' + money(kq.so_diem) + ' điểm, giảm ' + money(kq.so_tien) + ' đ', 3000);
      /* Nạp lại CẢ tờ: tổng tiền do máy chủ tính lại, app không tự suy (QT-19). */
      await st.napLai();
    };
    if (o('HuyMa')) o('HuyMa').onclick = function () { st.phien = null; st.ve(); };
    diemDonDem(st);
  }
  if (o('GoDiem')) o('GoDiem').onclick = async function () {
    if (!await confirmSheet('Bỏ dùng điểm?', 'Điểm trả lại cho khách, tổng tiền trở về trước khi dùng điểm.', 'Bỏ dùng điểm', true)) return;
    var kq = await goi('go_luot_tru', {});
    if (!kq) return;
    toast('Đã trả lại ' + money(kq.da_hoan) + ' điểm cho khách');
    await st.napLai();
  };
}
/* Đếm ngược hạn của mã. Ô biến mất (màn đã vẽ lại, đã rời đi) thì dừng hẳn, không để đồng hồ chạy ngầm. */
function diemDonDem(st) {
  if (st.dongHo) clearInterval(st.dongHo);
  var o = document.getElementById(st.id + 'Dem');
  var nhip = function () {
    /* So đúng ô của mình: bill khác cũng có ô cùng id. */
    if (!o || document.getElementById(st.id + 'Dem') !== o || !st.phien) { clearInterval(st.dongHo); st.dongHo = null; return; }
    var con = Math.max(0, Math.round((st.phien.het_luc - Date.now()) / 1000));
    if (con <= 0) {
      clearInterval(st.dongHo); st.dongHo = null; st.phien = null;
      toast('Mã đã hết hạn, bấm gửi lại để lấy mã mới', 3500);
      return st.ve();
    }
    o.textContent = 'Mã còn ' + Math.floor(con / 60) + ':' + ('0' + (con % 60)).slice(-2);
  };
  st.dongHo = setInterval(nhip, 250);
}
