/* ==================== v703 Chấm công, Lịch làm việc, gửi yêu cầu (nhân sự đợt 2) ====================

Bản vẽ 2 anh Việt duyệt 28/11/2026 (docs/nhan-su màn 1 tới 4). Một nút tự đổi Vào ca, Ra ca;
ba điều kiện Wifi công ty, Đúng vị trí, Thiết bị đúng hiện trước khi bấm; chụp một ảnh là
xong. Lần đầu đọc và bấm đồng ý dữ liệu chấm công (mẫu đã duyệt). Lịch làm việc: mỗi ca một
dòng có chip, chạm ca để gửi một trong sáu yêu cầu. Máy chủ: cham_cong.py, yeu_cau_ns.py. */

var CC_MAU = { g: ['#ecfdf3', '#067647'], y: ['#fffaeb', '#93370d'], r: ['#fef3f2', '#b42318'], x: ['#f2f4f7', '#475467'], b: ['#eff8ff', '#175cd3'] };
var ccKq = null;

/* ---------- phần dùng chung của các màn chấm công ---------- */
function ccChip(chu, mau) {
  var m = CC_MAU[mau] || CC_MAU.x;
  return '<span style="display:inline-flex;align-items:center;min-height:26px;padding:2px 10px;border-radius:999px;font-size:13px;font-weight:700;white-space:nowrap;background:' + m[0] + ';color:' + m[1] + '">' + h(chu) + '</span>';
}
function ccNutChip(attr, chu, so, dang, mau) {
  return posChipNut(attr, chu + (so == null ? '' : ' <span>' + money(so) + '</span>'), dang, false, mau || '#0d9488').replace('style="', 'style="min-height:44px;');
}
/* Công tắc cả dòng: một nút role switch (vùng bấm là cả dòng, máy đọc màn đọc được bật tắt). */
function ccCongTac(attr, on, nhan, phu) {
  return '<button type="button" role="switch" aria-checked="' + (+on ? 'true' : 'false') + '" ' + attr + ' style="display:flex;flex-direction:row;align-items:center;gap:12px;width:100%;min-height:56px;padding:10px 0;border:0;border-top:1px solid #f2f4f7;background:none;text-align:left;cursor:pointer;color:inherit">' +
    '<span style="flex:1;min-width:0"><span style="display:block;font-size:14px;font-weight:700;color:var(--ui-ink,#101828)">' + nhan + '</span>' +
    (phu ? '<span style="display:block;font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + phu + '</span>' : '') + '</span>' +
    '<span aria-hidden="true" style="flex:none;width:46px;height:28px;border-radius:999px;background:' + (+on ? '#0d9488' : '#d0d5dd') + ';position:relative">' +
    '<span style="position:absolute;top:3px;' + (+on ? 'right:3px' : 'left:3px') + ';width:22px;height:22px;border-radius:50%;background:#fff"></span></span></button>';
}
function ccHang(noi) { return '<div class="cuon-ngang" style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:7px;overflow-x:auto;padding:2px 0">' + noi + '</div>'; }
function ccNhanHang(c) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:0 0 -3px">' + c + '</div>'; }
function ccCho(t) { return '<div class="emp"><div class="e1">⏳</div><div>' + h(t) + '</div></div>'; }
function ccLoi(t, attr) {
  return '<div class="emp"><div class="e1">⚠️</div><div>' + h(t) + '</div>' + (attr ? '<button type="button" class="btn gh" ' + attr + ' style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Thử lại</button>' : '') + '</div>';
}
function ccGanBam(k, bam) {
  k.onclick = bam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = bam;
}
/* THUẦN: dd/mm từ YYYY-MM-DD. */
/* THUẦN v823: dòng tên ca to trên nút chấm công. Ca phát sinh không hiện giờ ra tạm 23:59 mà hiện chuẩn
   số tiếng (anh Việt 15/12/2026: ghi nhận ngay, không chờ duyệt). */
function ccTenCaNut(ca, gioChuan) {
  /* v869: Ca phát sinh tính theo giờ tháng (không chuẩn theo ngày). gioChuan giữ tham số cho chỗ gọi cũ. */
  if (!ca) return 'Chấm lúc này là Ca phát sinh, tính theo giờ tháng';
  if (+ca.phat_sinh) return 'Ca phát sinh · tính theo giờ tháng';
  return ca.ten_ca + ' ' + ca.gio;
}
/* THUẦN v869: dòng tiến độ Ca phát sinh tháng trên màn Chấm công. */
function ccPsThang(p) {
  if (!p) return '';
  if (p.cau) return p.cau; /* v1258: câu còn phải làm bao nhiêu tiếng, soạn ở gio_thang.py */
  return 'Ca phát sinh tháng này: ' + ccSoGio(p.gio) + '/' + ccSoGio(p.can) + ' tiếng' + (+p.thieu > 0 ? ', còn thiếu ' + ccSoGio(p.thieu) : ', đã đủ');
}
function ccSoGio(n) { return String(Math.round((+n || 0) * 100) / 100).replace('.', ','); }
function ccDm(s) { var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/); return m ? m[3] + '/' + m[2] : ''; }
/* THUẦN: cộng ngày cho chuỗi YYYY-MM-DD. */
function ccCong(s, n) {
  var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/);
  if (!m) return '';
  var d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3] + n));
  return d.toISOString().slice(0, 10);
}
/* THUẦN: thứ Hai của tuần chứa ngày. */
function ccDauTuan(s) {
  var m = String(s || '').match(/^(\d{4})-(\d{2})-(\d{2})/);
  if (!m) return '';
  var d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3])), t = (d.getUTCDay() + 6) % 7;
  return ccCong(s, -t);
}
/* Mã thiết bị: chuỗi ngẫu nhiên giữ trong máy (máy chủ chỉ lưu bản băm). */
function ccMaTb() {
  var k = 'vgb_tb_cc', v = '';
  try { v = localStorage.getItem(k) || ''; } catch (e) { }
  if (!/^[A-Za-z0-9_-]{16,80}$/.test(v)) {
    var a = '';
    try { var b = new Uint8Array(24); crypto.getRandomValues(b); for (var i = 0; i < b.length; i++) a += ('0' + b[i].toString(16)).slice(-2); }
    catch (e) { for (var j = 0; j < 48; j++) a += Math.floor(Math.random() * 16).toString(16); }
    v = a;
    try { localStorage.setItem(k, v); } catch (e) { }
  }
  return v;
}
/* v720: trần chờ vị trí. Hạn 9 giây của trình duyệt chỉ tính sau khi người dùng trả lời hộp hỏi quyền
   định vị; hộp đó còn treo thì lượt chấm đứng yên mãi. Hết trần thì gửi không vị trí, máy chủ tự xét. */
var CC_TRAN_VI_TRI_MS = 10000;
function ccViTri() {
  return new Promise(function (ok) {
    var xong = 0;
    function tra(v) { if (!xong) { xong = 1; ok(v); } }
    setTimeout(function () { tra(null); }, CC_TRAN_VI_TRI_MS);
    /* v876 (Test chấm công 16/12/2026): trong nhà nhiều tầng, định vị chính xác cao (GPS) hay hết giờ
       mà không ra vị trí. Hỏng lượt đầu thì hỏi lại kiểu thường (theo Wifi, trạm phát), nhanh hơn,
       vẫn đủ cho bán kính 100 m. Cả hai lượt nằm trong trần chung ở trên. */
    function tot(p) { tra({ vi_do: p.coords.latitude, kinh_do: p.coords.longitude }); }
    try {
      if (!navigator.geolocation) return tra(null);
      navigator.geolocation.getCurrentPosition(tot, function () {
        try { navigator.geolocation.getCurrentPosition(tot, function () { tra(null); }, { enableHighAccuracy: false, timeout: 4000, maximumAge: 120000 }); }
        catch (e2) { tra(null); }
      }, { enableHighAccuracy: true, timeout: 5500, maximumAge: 30000 });
    } catch (e) { tra(null); }
  });
}
/* Chụp ảnh bằng camera trước, nén còn cạnh dài 640 điểm ảnh, JPEG.
   v720: phải gọi NGAY trong lượt bấm, trước mọi lần chờ: iPhone bỏ qua lệnh mở máy ảnh khi lượt bấm đã qua.
   Huỷ máy ảnh thì trả chuỗi rỗng (sự kiện cancel; máy cũ không có thì dựa vào lúc trang lấy lại tiêu điểm),
   để nút chấm không đứng yên mãi. */
function ccChupAnh(cam, canh) {
  return new Promise(function (ok0) {
    var xong = 0;
    function ok(v) { if (!xong) { xong = 1; ok0(v); } }
    var i = document.createElement('input');
    /* v752: ảnh bằng chứng Công việc chụp bằng camera sau, cạnh dài 1024 điểm ảnh. */
    i.type = 'file'; i.accept = 'image/*'; i.setAttribute('capture', cam || 'user'); i.style.display = 'none';
    i.onchange = function () {
      var f = i.files && i.files[0];
      if (!f) return ok('');
      var fr = new FileReader();
      fr.onload = function () {
        var im = new Image();
        im.onload = function () {
          var k = Math.min(1, (canh || 640) / Math.max(im.width, im.height)), c = document.createElement('canvas');
          c.width = Math.round(im.width * k); c.height = Math.round(im.height * k);
          c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
          ok(c.toDataURL('image/jpeg', 0.72));
        };
        im.onerror = function () { ok(''); };
        im.src = fr.result;
      };
      fr.onerror = function () { ok(''); };
      fr.readAsDataURL(f);
    };
    try { i.addEventListener('cancel', function () { ok(''); }); } catch (e) { }
    try {
      window.addEventListener('focus', function quay() {
        window.removeEventListener('focus', quay);
        setTimeout(function () { if (!(i.files && i.files[0])) ok(''); }, 2500);
      });
    } catch (e) { }
    document.body.appendChild(i); i.click();
    setTimeout(function () { try { document.body.removeChild(i); } catch (e) { } }, 60000);
  });
}

/* ---------- màn Chấm công ---------- */
async function scrCc() {
  /* v787: mở lại màn thì đổi Pháp ngữ hôm nay; vẽ lại ngay sau lượt chấm (dưới 2 phút) thì giữ câu đang đọc. */
  if (Date.now() - ccCauLuc > 120000) ccCauI = -1;
  frame('Chấm công', ccCho('Đang đọc ca hôm nay...'));
  try { ccKq = await api('vagabond.cham_cong.cua_toi', { tb: ccMaTb() }); }
  catch (e) { var k0 = frame('Chấm công', ccLoi(errMsg(e), 'data-ccthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-ccthu]')) go(scrCc, true); }; return; }
  ccVe();
}

var CC_DONG_Y = [
  { k: 'anh', t: 'Đồng ý chụp và lưu ảnh khuôn mặt', p: 'Ảnh lúc vào ca, ra ca để xác nhận đúng người. Tiệm đang chụp ảnh lúc chấm mà không đồng ý thì chưa Vào ca, Ra ca được.' },
  { k: 'vi_tri', t: 'Đồng ý ghi vị trí và địa chỉ mạng lúc chấm công', p: 'Chỉ đúng lúc bấm, không theo dõi liên tục.' },
  { k: 'thiet_bi', t: 'Đồng ý đăng ký thiết bị chấm công', p: 'Chỉ chấm trên điện thoại đã đăng ký; đổi máy thì quản lý duyệt.' }
];
var ccDy = null;
/* THUẦN. v978 (anh Việt 23/12/2026): lời đồng ý chỉ hỏi một lần, ai lỡ tắt một mục thì mọi lượt chấm sau đó
   đều chờ quản lý mà không có chỗ bật lại. Thẻ nói mục nào đang tắt, kèm nút mở lại đúng màn đồng ý.
   v1101 (anh Việt 27/12/2026): chưa đồng ý đủ thì không Vào ca, không Ra ca được, thôi cho chấm rồi chờ duyệt. */
var CC_DY_TEN = { anh: 'chụp ảnh khuôn mặt', vi_tri: 'ghi vị trí và địa chỉ mạng', thiet_bi: 'đăng ký thiết bị' };
function ccTheDongY(kq) {
  var ds = (kq.dong_y_tat || []).filter(function (x) { return CC_DY_TEN[x]; });
  if (!ds.length) return '';
  return '<div class="card" data-ccdythe="1" style="padding:12px 16px"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Chưa đồng ý đủ nên chưa Vào ca, Ra ca được</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">Bạn đang chọn không đồng ý: ' + h(ds.map(function (x) { return CC_DY_TEN[x]; }).join(', ')) + '. Bật lại là chấm được ngay.</div>' +
    '<button type="button" class="btn gh" data-ccdysua="1" style="margin:10px 0 0;min-height:44px">Xem lại lựa chọn</button></div>';
}

/* THUẦN: dòng Đồng ý dữ liệu chấm công nói đang tắt mục nào. */
function ccCauDongY(dy) {
  var tat = Object.keys(CC_DY_TEN).filter(function (k) { return !+(dy || {})[k]; });
  return tat.length ? 'Đang tắt: ' + tat.map(function (k) { return CC_DY_TEN[k]; }).join(', ') : 'Đã đồng ý đủ. Bấm để xem lại lựa chọn';
}

function ccVeDongY() {
  var kq = ccKq, st = ccDy || (ccDy = { anh: 1, vi_tri: 1, thiet_bi: 1, mo: 0 });
  var muc = [
    ['Dữ liệu thu', 'Ảnh khuôn mặt đăng ký và ảnh mỗi lần chấm; vị trí điện thoại và địa chỉ mạng đúng lúc bấm; thông tin nhận diện điện thoại; giờ vào ca, ra ca.'],
    ['Dùng để', 'Chấm công, tính công, tính lương, thưởng và giải quyết khiếu nại về công. Không dùng cho việc khác.'],
    ['Ai được xem', 'Quản lý trực tiếp, Kế toán phụ trách lương và giám đốc. Phòng Nhân sự chỉ nhận bảng tổng hợp công, không nhận ảnh hay vị trí.'],
    ['Lưu bao lâu', 'Ảnh mỗi lần chấm lưu theo Cài đặt nhân sự rồi xoá. Ảnh đăng ký và thiết bị xoá khi nghỉ việc. Giờ công lưu theo thời hạn pháp luật yêu cầu.'],
    ['Quyền của bạn', 'Xem lại ảnh và giờ của mình; yêu cầu sửa bằng Bổ sung công; rút lại sự đồng ý bất cứ lúc nào bằng cách báo quản lý hoặc Kế toán. Mục đang tắt thì bật lại được ngay trên màn Chấm công. App nhắc mỗi lần mở khi còn mục đang tắt.'],
    ['Nếu không đồng ý', 'Chưa Vào ca, Ra ca trên app được nên ca đó chưa có giờ công. Có vướng mắc thì báo quản lý hoặc Kế toán trước ca.']
  ];
  var html = '<div class="card" style="padding:16px"><div style="font-size:17px;font-weight:700;color:var(--ui-ink,#101828)">Đồng ý dữ liệu chấm công</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">Đọc một lần trước khi chấm công. Chưa đồng ý đủ mục tiệm cần thì chưa Vào ca, Ra ca được. Bản ' + h(kq.phien_ban_dong_y || '') + '.</div>' +
    (st.mo ? muc : muc.slice(0, 2)).map(function (m) {
      return '<div style="margin-top:10px"><div style="font-size:14px;font-weight:700;color:var(--ui-ink,#101828)">' + m[0] + '</div><div style="font-size:14px;color:var(--ui-text-2,#475467);line-height:1.5">' + m[1] + '</div></div>';
    }).join('') +
    (st.mo ? '' : '<button type="button" class="btn gh" data-ccdymo="1" style="margin-top:10px;min-height:44px">Đọc đủ 6 mục</button>') + '</div>' +
    '<div class="card" style="padding:4px 16px">' + CC_DONG_Y.map(function (x) {
      return ccCongTac('data-ccdy="' + x.k + '"', st[x.k], x.t, x.p);
    }).join('') + '</div><div style="height:20px"></div>';
  var ok = '<button type="button" class="btn" data-ccdyok="1" style="min-height:48px' + (st.sua ? ';flex:1;margin:0' : '') + '">' + (st.sua ? 'Lưu lựa chọn' : 'Xác nhận và tiếp tục') + '</button>';
  var k = frame('Chấm công', html, { footer: st.sua ? '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-ccdythoi="1" style="flex:1;margin:0;min-height:48px">Giữ như cũ</button>' + ok + '</div>' : ok });
  ccGanBam(k, async function (e) {
    var t;
    if (e.target.closest('[data-ccdythoi]')) { ccDy = null; ccVe(); return; }
    if (e.target.closest('[data-ccdymo]')) { st.mo = 1; ccVeDongY(); return; }
    if ((t = e.target.closest('[data-ccdy]'))) { var kk = t.getAttribute('data-ccdy'); st[kk] = +st[kk] ? 0 : 1; ccVeDongY(); return; }
    if (e.target.closest('[data-ccdyok]')) {
      try { await api('vagabond.cham_cong.dong_y', { anh: st.anh, vi_tri: st.vi_tri, thiet_bi: st.thiet_bi }); }
      catch (er) { toast(errMsg(er), 5000); return; }
      ccDy = null; go(scrCc, true);
    }
  });
}

/* v942 (anh Việt 22/12/2026): tài khoản chưa chấm công được thì màn tự nói hồ sơ kẹt ở bước nào
   và đưa nút làm tiếp, không bảo nhân viên đi hỏi. Khoá theo trạng thái hồ sơ nhân sự. */
var CC_HS_BUOC = {
  'Chưa gửi': ['Hồ sơ nhân sự chưa gửi', 'Điền hồ sơ rồi bấm Gửi duyệt. Hồ sơ được duyệt là chấm công được ngay.', 'Điền hồ sơ'],
  'Trả lại': ['Hồ sơ nhân sự bị trả lại', 'Mở hồ sơ, sửa phần được đánh dấu rồi gửi lại. Hồ sơ được duyệt là chấm công được ngay.', 'Sửa hồ sơ'],
  'Chờ duyệt': ['Hồ sơ nhân sự đang chờ duyệt', 'Bạn không cần làm gì thêm. Hồ sơ được duyệt là chấm công được ngay.', 'Xem hồ sơ']
};
function ccAiDangDung(kq) {
  if (!kq.tk) return '';
  /* Cùng câu chào với màn đã có hồ sơ (anh Việt 22/12: "sao cái này nó không chào"), kèm tài khoản. */
  return '<div data-ccchao="1" style="font-size:17px;font-weight:700;color:var(--ui-ink,#101828);margin-bottom:6px">' + h(ccLoiChao(kq.bay_gio, kq.ten_tk)) + '</div>' +
    '<div data-ccai="1" style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5;overflow-wrap:anywhere">Đang đăng nhập: ' + h(kq.tk) + '</div>';
}
/* v943 (anh Việt 22/12/2026): thẻ nhắc hoàn thiện hồ sơ ở đầu màn, hiện mỗi lần mở tới khi đủ (máy chủ
   ho_so_nhan_su.nhac_cham_cong tính). Có câu cảnh báo sẽ không được chấm công nếu quá hạn (anh Việt
   22/12/2026: "cho sợ mà bổ sung cho kịp"). Máy chỉ cảnh báo, không khoá nút; không có nút tắt thẻ. */
function ccNhacHs(n) {
  if (!n || !+n.so) return '';
  var qua = n.tt === 'qua_han' && !+n.cho_duyet;
  return '<div role="button" tabindex="0" data-phim="1" data-ccnhachs="' + h(n.ma) + '" class="card" style="padding:12px 16px;display:block;min-height:56px;cursor:pointer' + (qua ? ';background:#fef3f2;border:1.5px solid #f04438' : '') + '">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">Hồ sơ còn thiếu ' + (+n.so) + ' mục</div>' +
    ccChip(n.chu, n.tt === 'qua_han' ? 'r' : 'y') + '<div aria-hidden="true" style="font-size:20px;color:#475467;flex:none">›</div></div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.45;overflow-wrap:anywhere">' +
    h(+n.cho_duyet ? 'Hồ sơ đang chờ duyệt, duyệt xong là bổ sung tiếp được.' : n.cau + '. Bấm để bổ sung.') + '</div>' +
    (n.canh_bao ? '<div data-ccnhaccb="1" style="font-size:14px;font-weight:700;color:var(--ui-loi,#b42318);margin-top:8px;line-height:1.45">⚠️ ' + h(n.canh_bao) + '</div>' : '') + '</div>';
}
function ccVe() {
  var kq = ccKq || {};
  if (!+kq.co_ho_so) {
    /* v706 (anh Việt 01/12/2026: "chưa thấy nút chấm công"): luôn có nút Vào ca, Ra ca ở đúng chỗ;
       tài khoản chưa nối hồ sơ nhân viên thì nút mờ và nói cách gỡ ngay dưới nút. */
    var buoc = CC_HS_BUOC[kq.hs_tt] || null;
    var k1 = frame('Chấm công', '<div class="card" style="padding:16px;text-align:center">' +
      (ccAiDangDung(kq) || '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Chưa có hồ sơ nhân viên</div>') +
      ccNutCua({ khoa: 'data-ccchuahs', nhan: 'Vào ca, chưa dùng được', mau: 'xam', chu: 'Vào ca', phu: 'Ra ca ở cùng nút này', ten: kq.tk, luc: kq.bay_gio }) +
      (buoc ? '<div data-ccbuoc="1" style="font-size:15px;font-weight:700;color:#b42318;line-height:1.5">' + h(buoc[0]) + '</div>' +
      '<div style="font-size:14px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">' + h(buoc[1]) + '</div></div>' +
      '<button type="button" class="btn" data-ccdienhs="1" style="margin:0 12px;width:calc(100% - 24px);min-height:48px">' + h(buoc[2]) + '</button>'
      : '<div style="font-size:14px;color:#b42318;line-height:1.5">Tài khoản này chưa nối với hồ sơ nhân viên nên chưa chấm công được.</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.5">Phòng Nhân sự chuyển hồ sơ từ iPOS HRM hoặc mời tạo tài khoản ở ô Nhân viên. Nối xong, mở lại màn này là chấm được.</div></div>') +
      (kq.tk ? '<button type="button" class="btn gh" data-ccdoitk="1" style="margin:10px 12px 0;width:calc(100% - 24px);min-height:48px">Không phải bạn? Đổi tài khoản</button>' : '') +
      (coQuyenCaiDatNs() || hasRole('VGB - Phòng Nhân sự') ? '<button type="button" class="btn gh" data-ccmonv="1" style="margin:0 12px;width:calc(100% - 24px);min-height:48px">Mở ô Nhân viên</button>' : '') +
      /* #763: tài khoản cửa hàng (phụ trách quầy, chưa có hồ sơ) vẫn có lối xem việc Đã hoàn thành của điểm mình. */
      (typeof S !== 'undefined' && S.chamCong && +S.chamCong.ql ? '<button type="button" class="btn gh" data-ccvdx="1" style="margin:10px 12px 0;width:calc(100% - 24px);min-height:48px">☑ Việc đã hoàn thành</button>' : ''));
    ccGanBam(k1, function (ev) {
      if (ev.target.closest('[data-ccmonv]')) { go(scrNv); return; }
      if (ev.target.closest('[data-ccdienhs]')) { go(function () { return scrHsns(); }); return; }
      if (ev.target.closest('[data-ccdoitk]')) { go(scrAccount); return; }
      if (ev.target.closest('[data-ccvdx]')) { cvMoDaXong(); return; }
      if (ev.target.closest('[data-ccchuahs]')) toast(buoc ? buoc[0] + '. ' + buoc[1] : 'Tài khoản này chưa nối với hồ sơ nhân viên. Báo Phòng Nhân sự.', 4000);
    });
    return;
  }
  if (!kq.dong_y) { ccVeDongY(); return; }
  var ca = kq.ca, nut = kq.nut || {}, ra = nut.viec === 'ra';
  /* v752: còn việc của ca chặn Ra ca thì nút xám, ghi số việc còn lại; thẻ việc ngay dưới. */
  var conViec = ccConViec(kq);
  var dk = (kq.dk || []).map(function (x) {
    return ccChip((x.ok === 1 ? '✓ ' : (x.ok === 0 ? '✕ ' : '')) + x.chu, x.ok === 1 ? 'g' : (x.ok === 0 ? 'r' : 'x'));
  }).join('');
  if (kq.viec && ra && +kq.viec.chan_bat) dk += conViec ? ccChip('✕ Còn ' + conViec + ' việc của ca', 'r') : ccChip('✓ Xong ' + kq.viec.xong + '/' + kq.viec.tong + ' việc', 'g');
  var cach = (kq.dk || []).filter(function (x) { return x.ok === 0 && x.cach; }).map(function (x) { return x.cach; });
  var dau = '<div class="card" style="padding:16px;text-align:center">' + bdhKhoi(kq, ra) +
    '<div data-ccchao="1" style="font-size:17px;font-weight:700;color:var(--ui-ink,#101828);margin-bottom:6px">' + h(ccLoiChao(kq.bay_gio, kq.ho_ten)) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(ca ? (ca.ten_ngay + (ca.diem ? ' · ' + ca.diem : '')) : 'Chưa có ca trong lịch lúc này') + '</div>' +
    '<div style="font-size:18px;font-weight:700;color:var(--ui-ink,#101828);margin-top:2px">' + h(ccTenCaNut(ca, kq.gio_chuan_ps)) + '</div>' +
    (ra && ca && ca.vao ? '<div style="margin-top:8px">' + ccChip('Đã vào ca ' + ca.vao, 'g') + ccDangThem(kq) + '</div>' : '') + ccLoiNut(kq) +
    (kq.ps_thang ? '<div data-ccps="1" style="' + (kq.ps_thang.cau ? 'font-size:15px;font-weight:600;line-height:1.45;color:var(--ui-ink,#101828)' : 'font-size:13px;color:var(--ui-text-2,#475467)') + ';margin-top:8px">' + h(ccPsThang(kq.ps_thang)) + '</div>' : '') +
    ccNutCua({ khoa: 'data-cccham', nhan: nut.chu + (conViec ? ', còn ' + conViec + ' việc của ca' : ''), mau: conViec ? 'xam' : ra ? 'cam' : 'xanh', chu: nut.chu || 'Vào ca',
      phu: conViec ? ccChuConViec(kq.viec, conViec) : String(kq.bay_gio || '').slice(11, 16), ten: kq.ho_ten, luc: kq.bay_gio }) +
    '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;justify-content:center">' + dk + '</div>' +
    (kq.chan ? '<div style="font-size:14px;color:#b42318;margin-top:10px;line-height:1.5">' + h(kq.chan) + '</div>' :
      conViec ? '<div style="font-size:14px;color:#b42318;margin-top:10px;line-height:1.5">' + h(ccCauConViec(kq.viec, conViec)) + '</div>' :
      (cach.length ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:10px;line-height:1.5">' + h(cach[0]) + '</div>' :
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:10px">' + (+kq.chup_anh ? (ra ? 'Chụp ảnh để chấm công ra ca.' : 'Chụp ảnh để chấm công vào ca.') : 'Bấm nút là xong.') + '</div>')) + '</div>';
  /* v1101: thẻ đứng trên nút chấm. Trước nằm dưới nút, phải kéo xuống mới thấy. */
  dau = ccTheDongY(kq) + ccNhacHs(kq.nhac_hs) + dau;
  var anhDk = '';
  if (+kq.chup_anh && kq.anh_dang_ky !== 'Đã duyệt' && kq.anh_dang_ky !== 'Chờ duyệt') {
    anhDk = '<div class="card" style="padding:12px 16px;display:flex;flex-direction:row;align-items:center;gap:12px"><div style="flex:1;min-width:0">' +
      '<div style="font-size:15px;font-weight:700">' + (kq.anh_dang_ky === 'Từ chối' ? 'Chụp lại ảnh đăng ký khuôn mặt' : 'Chụp ảnh đăng ký khuôn mặt') + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Một lần, quản lý duyệt. Chưa có vẫn chấm công được.</div></div>' +
      '<button type="button" class="btn gh" data-ccanhdk="1" style="margin:0;width:auto;min-height:44px;padding:0 14px">Chụp</button></div>';
  } else if (kq.anh_dang_ky === 'Chờ duyệt') {
    anhDk = '<div class="card" style="padding:12px 16px;font-size:13px;color:var(--ui-text-2,#475467)">Ảnh đăng ký khuôn mặt đang chờ quản lý duyệt.</div>';
  }
  /* v706: lối vào Đăng ký ca ngay dưới nút chấm (chân màn giữ hai nút cũ cho gọn). */
  anhDk += '<div role="button" tabindex="0" data-phim="1" data-ccdk="1" class="card" style="padding:12px 16px;display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;cursor:pointer">' +
    '<div aria-hidden="true" style="font-size:22px;flex:none">📝</div><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">Đăng ký ca tuần sau</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Chọn ca muốn làm, người phụ trách nhận vào lịch</div></div><div aria-hidden="true" style="font-size:20px;color:#475467;flex:none">›</div></div>';
  /* #763 (anh Việt 14/12/2026): xem lại việc Đã hoàn thành sau Ra ca và sang ngày (màn Công việc, máy chủ lọc theo quyền). */
  anhDk += '<div role="button" tabindex="0" data-phim="1" data-ccvdx="1" class="card" style="padding:12px 16px;display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;cursor:pointer">' +
    '<div aria-hidden="true" style="font-size:22px;flex:none">☑</div><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">Việc đã hoàn thành</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Xem lại việc của các ca: ai bấm Đã xong, lúc nào</div></div><div aria-hidden="true" style="font-size:20px;color:#475467;flex:none">›</div></div>';
  /* v1101 (anh Việt 27/12/2026 "không có cái chỗ nào xem lại lựa chọn?"): ai cũng có lối xem lại, kể cả người đã đồng ý đủ. */
  anhDk += '<div role="button" tabindex="0" data-phim="1" data-ccdysua="1" class="card" style="padding:12px 16px;display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;cursor:pointer">' +
    '<div aria-hidden="true" style="font-size:22px;flex:none">🔒</div><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">Đồng ý dữ liệu chấm công</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(ccCauDongY(kq.dong_y)) + '</div></div><div aria-hidden="true" style="font-size:20px;color:#475467;flex:none">›</div></div>';
  var gan = (kq.gan_day || []);
  var ds = '<div class="card" style="padding:4px 16px"><div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:10px 0 2px">GẦN ĐÂY</div>' +
    (gan.length ? gan.map(function (r, i) {
      return '<div style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:56px;padding:8px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r.ten_ngay + ' · ' + r.ten_ca) + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h((r.vao ? 'Vào ' + r.vao : 'Chưa chấm vào') + ' · ' + (r.ra ? 'Ra ' + r.ra : 'Chưa chấm ra')) + '</div>' + otcDongGan(kq.tang_ca, r.ma) + '</div>' + ccChip(r.chu, r.mau) + '</div>';
    }).join('') : '<div style="font-size:14px;color:var(--ui-text-2,#475467);padding:10px 0 14px">Chưa có ca nào trong 7 ngày qua.</div>') + '</div>';
  /* v787: Pháp ngữ hôm nay ngay dưới nút chấm; khi nút là Ra ca thì thẻ việc của ca đứng trước (việc chặn Ra ca). */
  /* Ra ca: bộ câu nghỉ ngơi, thiền (CC_CAU_RA). */
  var cau = ccTheCau(ccCauI >= 0 && ccCauBo === (ra ? 'ra' : 'vao') ? ccCauI : ccCauMoi(ra), !ra, ra);
  ccCauLuc = Date.now();
  var k = frame('Chấm công', ccTheDoiMay(kq.doi_may) + ccTheThieu(kq.thieu) + dau + otcThe(kq.tang_ca) + (ra ? ccTheViec(kq.viec) + bdhTheDau(kq, ra) + cau + ccTheKhen(kq) + bdhGocTinh(kq) : cau + ccTheKhen(kq) + bdhGocTinh(kq) + ccTheViec(kq.viec) + bdhTheDau(kq, ra)) + anhDk + ds + '<div style="height:20px"></div>', {
    footer: '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-cclich="1" style="flex:1;min-height:48px">Lịch làm việc</button>' +
      '<button type="button" class="btn gh" data-ccbs="1" style="flex:1;min-height:48px">Bổ sung công</button></div>'
  });
  ccMoLuc = Date.now();
  ccGanBam(k, function (e) { ccBam(e); });
  if (ccNhacCa) { var mnc = ccNhacCa; ccNhacCa = ''; ccMoNhac(mnc, k); }
  if (ccMoSau) {
    var mmo = ccMoSau; ccMoSau = '';
    /* Việc không thuộc ca đang hiện (ca đã đổi): nói rõ, không im lặng. */
    if ((((ccKq || {}).viec || {}).ds || []).some(function (x) { return x.ma === mmo; })) ccMoViec(mmo);
    else toast('Việc trong tin không thuộc ca đang hiện trên Chấm công. Hỏi quản lý ca nếu vẫn phải làm.', 5000);
  }
}

/* ---------- v957 Tăng ca: ra ca trễ từ 30 phút thì app hỏi; người ở lại tự gửi (tang_ca.py) ---------- */
var OTC_LY_DO = ['Khách đông', 'Chờ người thay ca', 'Đơn gấp', 'Kiểm kho'];
/* THUẦN: 90 thành "1 giờ 30 phút". */
function otcPhut(p) { p = +p || 0; var g = Math.floor(p / 60), d = p % 60; return [g ? g + ' giờ' : '', d ? d + ' phút' : ''].filter(Boolean).join(' ') || '0 phút'; }
/* THUẦN: thẻ hỏi, chỉ ca gần nhất chưa trả lời. Ca khác vẫn gửi được ở mục Gần đây. */
function otcThe(tc) {
  var ds = ((tc || {}).ds || []).filter(function (x) { return !+x.khong; }), x = ds[ds.length - 1];
  if (!x) return '';
  var het = +x.con < 15;
  return '<div class="card" data-tcthe="1" style="padding:14px 16px;background:#fffaeb"><div style="font-size:15px;font-weight:700">' + h(x.ten_ngay + ' ra ca trễ ' + otcPhut(x.phut) + ', có làm thêm không?') + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h(het ? 'Đã hết mức tăng ca của tháng nên không gửi thêm được. Hỏi Kế toán.' : x.ten_ca + ' hết ca ' + x.het + ', chấm ra ' + x.ra) + '</div>' +
    '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px"><button type="button" class="btn gh" data-tckhong="' + h(x.ma) + '" style="flex:1;margin:0;min-height:48px">' + (het ? 'Đã hiểu' : 'Không làm thêm') + '</button>' +
    (het ? '' : '<button type="button" class="btn" data-tcgui="' + h(x.ma) + '" style="flex:1;margin:0;min-height:48px">Gửi tăng ca</button>') + '</div></div>';
}
/* THUẦN: dòng tăng ca của một ca trong Gần đây: tình trạng đã gửi, hoặc nút gửi khi đổi ý. */
function otcDongGan(tc, ma) {
  if (!tc) return '';
  var da = (tc.gui || {})[ma] ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(tc.gui[ma]) + '</div>' : '';
  var x = (tc.ds || []).filter(function (y) { return y.ma === ma && +y.con >= 15; })[0];
  return da + (x ? '<button type="button" data-tcgui="' + h(ma) + '" style="min-height:44px;padding:0 12px 0 0;border:0;background:none;color:#175cd3;font-size:13px;font-weight:700;cursor:pointer">Gửi tăng ca ' + otcPhut(x.phut) + '</button>' : '');
}
function otcBam(e, tc) {
  var t = e.target.closest('[data-tcgui]'), m = e.target.closest('[data-tckhong]'), ma = (t || m) && (t || m).getAttribute(t ? 'data-tcgui' : 'data-tckhong');
  var x = ma && ((tc || {}).ds || []).filter(function (y) { return y.ma === ma; })[0];
  if (!x) return false;
  if (t) otcMo(x); else otcGoi(m, 'khong', { lich_ca: ma }, function () { return 'Đã ghi. Đổi ý thì gửi lại ở mục Gần đây.'; });
  return true;
}
async function otcGoi(nut, cua, ts, chu) {
  if (nut.disabled) return false;
  nut.disabled = true;
  try {
    var r = await api('vagabond.tang_ca.' + cua, ts);
    toast(chu(r), 4000);
    if (document.querySelector('[data-cccham]')) go(scrCc, true);
    return true;
  } catch (er) { nut.disabled = false; toast(errMsg(er), 6000); return false; }
}
/* Hộp gửi: số phút đã điền sẵn đúng giờ ở lại, chỉ giảm được; chạm một lý do rồi Gửi. */
function otcMo(x) {
  var toiDa = Math.min(+x.phut, +x.con), so = toiDa;
  var tron = 'flex:none;width:52px;height:52px;margin:0;padding:0;border-radius:50%;font-size:24px';
  var hk = hopKhung('Gửi tăng ca', '<div style="font-size:14px;color:var(--ui-text-2,#475467)">' + h(x.ten_ngay + ' · ' + x.ten_ca + ' hết ca ' + x.het + ', chấm ra ' + x.ra) + '</div>' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;margin:14px 0"><button type="button" class="btn gh" data-tcbot aria-label="Bớt 15 phút" style="' + tron + '">−</button>' +
    '<div data-tcso aria-live="polite" style="flex:1;text-align:center;font-size:20px;font-weight:700">' + otcPhut(so) + '</div><button type="button" class="btn gh" data-tcthem aria-label="Thêm 15 phút" style="' + tron + '">+</button></div>' +
    (toiDa < +x.phut ? '<div style="font-size:13px;color:#93370d;margin-bottom:10px">Tháng này chỉ còn gửi được ' + otcPhut(toiDa) + '.</div>' : '') +
    '<div style="font-size:14px;font-weight:700;margin-bottom:6px">Lý do</div><div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:7px;margin-bottom:8px">' +
    OTC_LY_DO.map(function (l) { return ccNutChip('data-tcld="' + l + '"', l, null, false, '#0f2b46'); }).join('') + '</div><input class="nt" data-tcly placeholder="Hoặc ghi lý do khác" maxlength="200" style="height:46px;font-size:16px">',
    '<button type="button" class="btn" data-tcok style="flex:1;margin:0;min-height:48px">Gửi</button>');
  var o = hk.box.querySelector('[data-tcly]');
  hk.ov.onclick = function (ev) { if (ev.target === hk.ov) hk.dong(); };
  hk.box.onclick = async function (ev) {
    var t;
    if (ev.target.closest('.x')) { hk.dong(); return; }
    if (ev.target.closest('[data-tcbot]')) so = Math.max(15, so - 15);
    if (ev.target.closest('[data-tcthem]')) so = Math.min(toiDa, so + 15);
    hk.box.querySelector('[data-tcso]').textContent = otcPhut(so);
    if ((t = ev.target.closest('[data-tcld]'))) o.value = t.getAttribute('data-tcld');
    if (!(t = ev.target.closest('[data-tcok]'))) return;
    if (!String(o.value || '').trim()) { toast('Chọn hoặc ghi lý do.', 3000); return; }
    if (await otcGoi(t, 'gui', { lich_ca: x.ma, so_phut: so, ly_do: o.value.trim() }, function (r) { return r.cau; })) hk.dong();
  };
}

/* THUẦN. v720 (Codex #658 HRQA04): câu báo sau khi bấm chấm. r.lap: máy chủ không ghi lượt này vì vừa có lượt
   trong 60 giây; nói rõ lượt vừa ghi là gì và lượt này chưa ghi, đợi bao lâu. viec: việc của nút lúc bấm. */
function ccBienNhan(r, viec) {
  r = r || {};
  /* v913: máy mới vừa gửi quản lý duyệt, lượt chấm CHƯA ghi. */
  if (+r.cho_tb) return r.chu || 'Đã gửi quản lý duyệt điện thoại này. Quản lý duyệt xong, bấm chấm công lại.';
  /* v1183: nhiều người trong tiệm cùng gặp mạng lạ thì không phải lỗi của người chấm. */
  var cxn = +r.mang_doi ? ' Wifi tiệm có thể vừa đổi, không cần chấm lại. Chờ quản lý xác nhận.' : +r.cho_xac_nhan ? ' Chờ quản lý xác nhận' + (r.ly_do ? ': ' + r.ly_do : '') + '.' : '';
  if (+r.lap) {
    var vuaRa = r.loai === 'Ra ca', muonRa = viec === 'ra';
    var lucCu = r.luc ? ' lúc ' + r.luc : '';
    if (vuaRa === muonRa) return 'Đã chấm ' + r.loai + lucCu + ' rồi, lượt bấm này không ghi thêm.' + cxn;
    return 'Vừa chấm ' + r.loai + lucCu + '. Chưa chấm ' + (muonRa ? 'Ra ca' : 'Vào ca') + ': đợi ' + (+r.cho_giay || 60) + ' giây rồi bấm lại.';
  }
  return (r.loai || 'Đã chấm') + (r.luc ? ' lúc ' + r.luc : '') + '.' + cxn + (+r.noi_tiep ? ' Tự vào ca nối tiếp.' : '') + (r.them ? ' ' + r.them : '') + (r.gio_thang ? ' ' + r.gio_thang : '');
}
/* ---------- v1022 Bấm lệch thì hỏi một câu, không để mất công (cham_hoi.py). Anh Việt chọn cả 4 màn 24/12/2026 ---------- */
var ccMoLuc = 0;
/* v1057: mở từ thông báo Ra ca (/cham-cong?ca=<mã>): hỏi ngay câu Về bây giờ hay còn làm tiếp của đúng ca đó. */
function ccCaTuDiaChi(tim, duong, man) {
  if (vgbBoBep(duong).replace(/\/+$/, '') !== (man || '/cham-cong')) return '';
  var ma = '';
  try { ma = new URLSearchParams(String(tim || '')).get('ca') || ''; } catch (e) { }
  return /^[A-Za-z0-9-]{3,40}$/.test(ma) ? ma : '';
}
var ccNhacCa = '';
try { ccNhacCa = ccCaTuDiaChi(location.search, location.pathname); } catch (eCcCa) { }
function ccMoNhac(ma, k) {
  var kq = ccKq || {}, x = kq.hoi, ra = (kq.nut || {}).viec === 'ra';
  if (!ra || !kq.ca || (kq.ca.ma !== ma && !(x && x.ma === ma))) { toast('Ca trong thông báo không còn chờ Ra ca, bạn không phải bấm gì thêm.', 5000); return; }
  if (kq.chan || !x || x.k !== 'ra' || +x.con > 0) return;
  ccHoiCa({ target: k.querySelector('[data-cccham]') }, ccCanHoi(x, 0) || 'het', x);
}
var CC_TRE_HOI = 30, CC_SOM_HOI = 5;
/* THUẦN: lượt bấm lúc này phải hỏi câu nào. x: số liệu máy chủ lúc mở màn; troi: số phút màn đã mở. */
function ccCanHoi(x, troi) {
  if (!x) return '';
  if (x.k === 'vao') return +x.sau - troi <= 0 ? 'quen_vao' : '';
  var con = +x.con - troi;
  if (con > CC_SOM_HOI) return +x.noi ? '' : 'som';
  if (con >= 0) return '';
  /* Công tắc Tăng ca chỉ quyết định câu xin làm thêm, không bỏ câu Còn làm tiếp (Codex #1034). */
  return con <= -CC_TRE_HOI && +x.tc ? 'tre' : 'het';
}
function ccDangThem(kq) {
  var x = kq.hoi;
  return x && x.k === 'ra' && +x.con <= -15 && +x.tc ? ' ' + ccChip('Đang làm thêm ' + otcPhut(-x.con), 'y') : '';
}
/* Câu ngay trên nút: ở lại làm thêm thì không phải bấm gì, đang nghỉ thì bấm Vào lại. */
function ccLoiNut(kq) {
  var x = kq.hoi, viec = (kq.nut || {}).viec, c = '';
  if (x && x.k === 'ra' && +x.con < 0 && +x.tc) c = 'Ca đã hết lúc ' + x.het + '. Cứ làm tiếp, khi nào về thì bấm Ra ca một lần.';
  if (viec === 'vao_lai') c = 'Quay lại làm thì bấm Vào lại, vẫn tính tiếp ca này.';
  return c ? '<div data-ccloinut="1" style="font-size:14px;color:var(--ui-ink,#102228);margin-top:8px;line-height:1.5">' + h(c) + '</div>' : '';
}
function ccNutChon(attr, ten, phu, chinh) {
  return '<button type="button" ' + attr + ' class="btn' + (chinh ? '' : ' gh') + '" style="display:block;width:100%;margin:0 0 8px;min-height:64px;padding:10px 16px;text-align:left;white-space:normal;line-height:1.4">' +
    '<span style="display:block;font-size:16px;font-weight:700">' + h(ten) + '</span><span style="display:block;font-size:13px;font-weight:400">' + h(phu) + '</span></button>';
}
/* THUẦN: tiêu đề, câu và các lựa chọn của từng câu hỏi. */
function ccCauHoi(hoi, x, troi, gio) {
  var phut = Math.floor(troi - x.con);
  /* v1057: từ lúc hết ca là hỏi, để không ai Ra ca rồi lại Vào ca mới để làm thêm. */
  var het = { tua: 'Bạn về bây giờ hay còn làm tiếp?', cau: x.ten + ' hết lúc ' + x.het + ', bây giờ là ' + gio + '.' };
  var tiep = ['lam_tiep', 'Còn làm tiếp', 'Không ghi gì, lúc về bấm Ra ca một lần'];
  if (hoi === 'het') return Object.assign(het, { chon: [['thuong', 'Về bây giờ', 'Ghi Ra ca lúc ' + gio], tiep] });
  if (hoi === 'tre') return Object.assign(het, { chon: [
    ['lam_them', 'Về bây giờ, có làm thêm ' + otcPhut(Math.floor(phut / 15) * 15), 'Ghi đủ công ca chính và gửi tăng ca luôn'],
    ['ve_tre', 'Về bây giờ, không làm thêm', 'Ghi đủ công ca chính, không tính làm thêm'],
    tiep] });
  if (hoi === 'som') return { tua: 'Chưa hết ca, bạn đi đâu?', cau: x.ten + ' còn tới ' + x.het + '.', chon: [
    ['nghi', 'Nghỉ giữa ca, lát vào lại', 'Vẫn là một ca, quay lại thì bấm Vào lại'],
    ['ve_som', 'Về sớm hôm nay', 'Ghi Ra ca lúc ' + gio],
    ['nham', 'Bấm nhầm', 'Không ghi gì, bạn vẫn đang trong ca']] };
  return { tua: 'Bạn đang đến hay đang về?', cau: x.ten + ' bắt đầu lúc ' + x.bd + ' mà chưa có giờ vào.', chon: [
    ['quen_vao', 'Đang về, lúc đến quên bấm', 'Ghi Ra ca lúc ' + gio + '. Ca này thiếu giờ đến'],
    ['thuong', 'Mới đến làm', 'Ghi Vào ca lúc ' + gio]] };
}
/* THUẦN: giờ máy chủ lúc mở màn cộng số phút đã mở, vì đồng hồ điện thoại có thể sai. */
function ccGioNay(bayGio, troi) {
  var m = String(bayGio || '').match(/(\d{2}):(\d{2})/);
  if (!m) return '';
  var p = (+m[1] * 60 + +m[2] + Math.floor(troi)) % 1440;
  return ('0' + Math.floor(p / 60)).slice(-2) + ':' + ('0' + p % 60).slice(-2);
}
function ccHoiCa(e, hoi, x) {
  var troi = (Date.now() - ccMoLuc) / 60000, c = ccCauHoi(hoi, x, troi, ccGioNay((ccKq || {}).bay_gio, troi));
  var hk = hopKhung(c.tua, '<div style="font-size:15px;line-height:1.5;color:var(--ui-ink,#102228);margin-bottom:12px">' + h(c.cau) + '</div>' +
    c.chon.map(function (o, i) { return ccNutChon('data-ccy="' + o[0] + '"', o[1], o[2], !i); }).join(''), '');
  hk.box.onclick = function (ev) {
    if (ev.target.closest('.x')) { hk.dong(); return; }
    var t = ev.target.closest('[data-ccy]'), y = t && t.getAttribute('data-ccy');
    if (!y) return;
    hk.dong();
    if (y === 'nham') { toast('Không ghi gì. Bạn vẫn đang trong ca.', 3000); return; }
    if (y === 'lam_tiep') { toast('Không ghi gì, bạn vẫn đang trong ca. Lúc về bấm Ra ca một lần.', 4000); return; }
    ccBam(e, 0, y);
  };
  hk.ov.onclick = function (ev) { if (ev.target === hk.ov) hk.dong(); };
}
/* Thẻ báo ca thiếu một đầu, đứng đầu màn. v1057 (anh Việt 25/12/2026): không cho chọn lại giờ đến, giờ về. */
/* THUẦN: v1234 thẻ hỏi khi quên Ra ca (anh Việt 30/12/2026: "Trừ ngày phép hay nghỉ không lương?"). */
function ccTheQuenRa(x) {
  var c = x.chon, nut = function (k, chu, gh) { return '<button type="button" class="btn' + (gh ? ' gh' : '') + '" data-ccqr="' + k + '" style="width:100%;margin:0;min-height:48px">' + chu + '</button>'; };
  return '<div class="card" data-ccthieu="1" data-ccquenra="1" style="padding:14px 16px;background:#fffaeb"><div style="font-size:16px;font-weight:700;color:var(--ui-ink,#102228)">' + h(x.ten_ngay + ' chưa bấm Ra ca') + '</div>' +
    '<div style="font-size:14px;color:var(--ui-text-2,#475467);margin:4px 0 12px;line-height:1.5">' + h(x.ten_ca + ' vào lúc ' + x.co + ', không có giờ về nên ca này không có công. Chọn cách tính cho ngày này.' + (c.chu_phep ? ' ' + c.chu_phep : '')) + '</div>' +
    '<div style="display:flex;flex-direction:column;gap:8px">' + (+c.phep ? nut('phep', 'Trừ 1 ngày phép') : '') + (+c.khong_luong ? nut('khong_luong', 'Nghỉ không lương', +c.phep) : '') + '</div></div>';
}
var ccQrDang = 0;
/* THUẦN: v1234 thẻ trên điện thoại CŨ khi chính người đó vừa mở app ở điện thoại mới. */
function ccTheDoiMay(x) {
  if (!x) return '';
  return '<div class="card" data-ccdoimay="1" style="padding:14px 16px;background:#eff8ff"><div style="font-size:16px;font-weight:700;color:var(--ui-ink,#102228)">Bạn đang đổi sang điện thoại mới?</div>' +
    '<div style="font-size:14px;color:var(--ui-text-2,#475467);margin:4px 0 12px;line-height:1.5">' + h('Lúc ' + x.luc + ' có một điện thoại khác xin chấm công bằng tài khoản của bạn. Xác nhận thì máy kia dùng được ngay, máy này ngưng chấm công.') + '</div>' +
    '<div style="display:flex;flex-direction:column;gap:8px"><button type="button" class="btn" data-ccdm="1" style="width:100%;margin:0;min-height:48px">Đúng, tôi đổi máy</button>' +
    '<button type="button" class="btn gh" data-ccdm="0" style="width:100%;margin:0;min-height:48px">Không phải tôi</button></div></div>';
}
async function ccDoiMay(dung) {
  var x = (ccKq || {}).doi_may;
  if (!x || ccQrDang) return;
  ccQrDang = 1;
  try {
    if (dung && !await confirmSheet('Chuyển sang điện thoại mới?', 'Máy này sẽ ngưng chấm công. Muốn dùng lại phải gửi duyệt.', 'Đúng, tôi đổi máy')) return;
    busy(1);
    var r = await api('vagabond.doi_may.tra_loi', { ma: x.ma, dung: dung, tb: ccMaTb() });
    toast(r.cau, 5000);
    if (S.stack[S.stack.length - 1] === scrCc) go(scrCc, true);
  } catch (er) { toast(errMsg(er), 5000); }
  finally { ccQrDang = 0; busy(0); }
}
async function ccChonQuenRa(cach) {
  var x = (ccKq || {}).thieu;
  if (!x || ccQrDang) return;
  ccQrDang = 1;
  try {
    if (!await confirmSheet(cach === 'phep' ? 'Trừ 1 ngày phép?' : 'Ghi nghỉ không lương?', x.ten_ngay + ', ' + x.ten_ca + '. Chọn xong không đổi lại được.', cach === 'phep' ? 'Trừ 1 ngày phép' : 'Nghỉ không lương')) return;
    busy(1);
    var r = await api('vagabond.quen_ra.chon', { ma: x.ma, cach: cach });
    toast(r.cau, 4000);
    if (S.stack[S.stack.length - 1] === scrCc) go(scrCc, true);
  } catch (er) { toast(errMsg(er), 5000); }
  finally { ccQrDang = 0; busy(0); }
}
function ccTheThieu(x) {
  if (!x) return '';
  if (x.chon) return ccTheQuenRa(x);
  var ve = x.dau === 'ra';
  return '<div class="card" data-ccthieu="1" style="padding:14px 16px;background:#fffaeb"><div style="font-size:16px;font-weight:700;color:var(--ui-ink,#102228)">' + h(x.ten_ngay + ' chưa bấm ' + (ve ? 'Ra ca' : 'Vào ca')) + '</div>' +
    '<div style="font-size:14px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">' + h(x.ten_ca + ': ' + (ve ? 'vào ca ' : 'ra ca ') + x.co + ', không có giờ ' + (ve ? 'về' : 'đến') + ' nên ca này chưa có công. Không chọn lại giờ được, nhớ bấm ngay khi ' + (ve ? 'về' : 'đến') + '.') + '</div></div>';
}

/* ccDang: lúc bắt đầu lượt chấm đang chạy. Quá 2 phút coi như lượt cũ đã treo, cho bấm lại. */
var ccDang = 0;
/* THUẦN: v978 tiệm bắt buộc Wifi công ty mà điện thoại đang ở mạng khác: bấm là lượt chờ duyệt. */
function ccThieuWifi(kq) {
  return kq.kiem === 'wifi' && !!(kq.dong_y && +kq.dong_y.vi_tri) && (kq.dk || []).some(function (x) { return x.k === 'wifi' && x.ok === 0; });
}
/* Hỏi trước khi ghi: nối Wifi thì khỏi chờ ai duyệt. Bấm Vẫn chấm thì chạy tiếp NGAY trong lượt bấm đó
   (iPhone chỉ mở máy ảnh trong lượt bấm, v720). */
function ccHoiWifi(e, y) {
  var hk = hopKhung('Chưa vào Wifi công ty', '<div style="font-size:15px;line-height:1.5;color:var(--ui-ink,#101828)">Nối Wifi của tiệm rồi bấm Kiểm lại thì chấm công xong ngay. Nếu vẫn chấm bằng mạng này, lượt chấm phải chờ quản lý duyệt.</div>',
    '<button type="button" class="btn gh" data-ccvancham="1" style="flex:1;margin:0;min-height:48px">Vẫn chấm</button>' +
    '<button type="button" class="btn" data-cckiemlai="1" style="flex:1;margin:0;min-height:48px">Kiểm lại</button>');
  hk.box.onclick = function (ev) {
    if (ev.target.closest('.x')) { hk.dong(); return; }
    if (ev.target.closest('[data-cckiemlai]')) { hk.dong(); go(scrCc, true); return; }
    if (ev.target.closest('[data-ccvancham]')) { hk.dong(); ccBam(e, 1, y); }
  };
  hk.ov.onclick = function (ev) { if (ev.target === hk.ov) hk.dong(); };
}
async function ccBam(e, boHoiWifi, y) {
  var kq = ccKq || {};
  /* Bản dựng thử PR 808: Bạn đồng hành, Đậu tích phước (87-ban-dong-hanh.js). */
  if (e.target.closest('[data-bdhchon]')) { bdhChon(); return; }
  if (e.target.closest('[data-bdhgui]')) { bdhGuiDau(); return; }
  if (e.target.closest('[data-bdhhu]')) { go(scrHuDau); return; }
  if (e.target.closest('[data-pumo]')) { go(scrPU); return; }
  if (otcBam(e, kq.tang_ca)) return;
  if (e.target.closest('[data-cclich]')) { go(scrLlv); return; }
  var dm = e.target.closest('[data-ccdm]');
  if (dm) { ccDoiMay(+dm.getAttribute('data-ccdm')); return; }
  var qr = e.target.closest('[data-ccqr]');
  if (qr) { ccChonQuenRa(qr.getAttribute('data-ccqr')); return; }
  var nhacHs = e.target.closest('[data-ccnhachs]');
  if (nhacHs) { var maHs = nhacHs.getAttribute('data-ccnhachs'); go(function () { return scrHsns(maHs); }); return; }
  if (e.target.closest('[data-ccdysua]')) {
    var dyc = kq.dong_y || {};
    ccDy = { anh: +dyc.anh || 0, vi_tri: +dyc.vi_tri || 0, thiet_bi: +dyc.thiet_bi || 0, mo: 0, sua: 1 };
    ccVeDongY(); return;
  }
  if (e.target.closest('[data-ccdk]')) { dkS.tuan = ''; go(scrDkCa); return; }
  if (e.target.closest('[data-ccvdx]')) { cvMoDaXong(); return; }
  if (e.target.closest('[data-ccbs]')) { go(function () { return scrYc('bo_sung', null); }); return; }
  if (e.target.closest('[data-cctho]')) { ccTho(); return; }
  var gt = e.target.closest('[data-bdhtinh]');
  if (gt) { bdhTinhTam(gt.getAttribute('data-bdhtinh')); return; }
  if (e.target.closest('[data-cccaukhac]')) {
    var cuTheCau = document.querySelector('[data-ccthecau]');
    if (!cuTheCau) return;
    var boRa = cuTheCau.getAttribute('data-ccbo') === 'ra';
    ccCauI = ccChonCau(ccBoCau(boRa).length, ccCauBo === (boRa ? 'ra' : 'vao') ? ccCauI : -1, Math.random());
    ccCauBo = boRa ? 'ra' : 'vao';
    try { localStorage.setItem(ccKhoaCau(boRa), String(ccCauI)); } catch (e2) { }
    var tam = document.createElement('div');
    tam.innerHTML = ccTheCau(ccCauI, !!cuTheCau.querySelector('[data-cctho]'), boRa);
    var theMoi = tam.firstChild;
    cuTheCau.parentNode.insertBefore(theMoi, cuTheCau);
    cuTheCau.remove();
    var nutKhac = document.querySelector('[data-cccaukhac]');
    if (nutKhac) try { nutKhac.focus(); } catch (e3) { }
    return;
  }
  if (e.target.closest('[data-ccanhdk]')) {
    var a = await ccChupAnh();
    if (!a) return;
    try { await api('vagabond.cham_cong.anh_dang_ky', { anh: a }); toast('Đã gửi ảnh đăng ký, chờ quản lý duyệt.', 3500); go(scrCc, true); }
    catch (er) { toast(errMsg(er), 5000); }
    return;
  }
  var tv = e.target.closest('[data-ccviec]');
  if (tv) { ccMoViec(tv.getAttribute('data-ccviec')); return; }
  if (!e.target.closest('[data-cccham]')) return;
  if (ccDang && Date.now() - ccDang < 120000) return;
  /* v1101: chưa đồng ý đủ thì hỏi ngay tại chỗ. Lưu xong phải bấm chấm lại: iPhone chỉ mở máy ảnh trong một lượt bấm mới. */
  if ((kq.dong_y_tat || []).length) {
    var mdy = await qdDocMay({ hoi_vi_tri: 0, dong_y_tat: kq.dong_y_tat });
    if (!document.querySelector('.sh')) qdVe(mdy, qdThieu(mdy).filter(qdLaDongY));
    return;
  }
  if (kq.chan) { toast(kq.chan, 5000); return; }
  /* v1022: lượt bấm khó đoán thì hỏi một câu trước, chọn xong chạy tiếp ngay trong lượt bấm đó (máy ảnh iPhone). */
  var hoi = y ? '' : ccCanHoi(kq.hoi, (Date.now() - ccMoLuc) / 60000);
  if (hoi) { ccHoiCa(e, hoi, kq.hoi); return; }
  var conViec = y === 'nghi' ? 0 : ccConViec(kq);
  if (!boHoiWifi && !conViec && ccThieuWifi(kq)) { ccHoiWifi(e, y); return; }
  ccDang = Date.now();
  if (conViec) {
    /* Codex #690: việc chung có thể vừa được người khác bấm Đã xong ở máy khác: đọc lại trước khi chặn. */
    try { kq = ccKq = await api('vagabond.cham_cong.cua_toi', { tb: ccMaTb() }); ccVe(); }
    catch (er0) { ccDang = 0; toast(errMsg(er0), 5000); return; }
    if (ccConViec(kq)) {
      ccDang = 0;
      toast(kq.viec.cau_chan || 'Còn việc của ca chưa xong.', 6000);
      var the = document.querySelector('[data-ccthe-viec]');
      if (the) try { the.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (x) { }
      return;
    }
    if (kq.chan) { ccDang = 0; toast(kq.chan, 5000); return; }
    /* Codex #690: sau một lượt chờ máy chủ, iPhone không cho mở máy ảnh nữa (v720 mở máy ảnh ngay trong
       lượt bấm). Cần chụp ảnh thì xin bấm lại để máy ảnh mở trong lượt bấm mới. */
    if (+kq.chup_anh) { ccDang = 0; toast('Việc của ca đã xong hết. Bấm Ra ca lại để chụp ảnh và chấm.', 5000); return; }
  }
  try {
    var ts = { y: y && y !== 'thuong' ? y : '', tb: ccMaTb(), ten_tb: String(navigator.userAgent || '').slice(0, 130) + (typeof pwaDaCaiRaManHinh === 'function' && pwaDaCaiRaManHinh() ? ' [ghim]' : '') };
    /* v720: mở máy ảnh trước, ngay trong lượt bấm; lấy vị trí sau khi đã có ảnh. */
    if (+kq.chup_anh) {
      ts.anh = await ccChupAnh();
      if (!ts.anh) { toast('Chưa chụp ảnh nên chưa chấm công. Bấm lại để chụp.', 3500); return; }
    }
    /* v978: kiểu Chỉ Wifi vẫn lấy vị trí làm bằng chứng cho người duyệt và để hệ thống biết khi Wifi tiệm đổi địa chỉ. */
    if (kq.dong_y && +kq.dong_y.vi_tri) {
      toast('Đang lấy vị trí...', 2500);
      var vt = await ccViTri();
      if (vt) { ts.vi_do = vt.vi_do; ts.kinh_do = vt.kinh_do; }
    }
    /* v1057: nút lúc bấm là Ra ca của ca nào thì máy chủ chỉ ghi Ra ca của đúng ca đó. */
    if ((kq.nut || {}).viec === 'ra' && kq.ca) ts.ca = kq.ca.ma;
    var r = await api('vagabond.cham_cong.cham', ts);
    toast(ccBienNhan(r, (kq.nut || {}).viec), +r.lap || r.them || r.gio_thang ? 6000 : 4000);
    if (r.loai === 'Vào ca' && !+r.lap && !+r.cho_tb && typeof qdMoiSauVao === 'function') setTimeout(function () { qdMoiSauVao().catch(function () { }); }, 2500);
    /* Máy chủ đã ghi lượt chấm thì cửa mới chạy (thiết bị chờ duyệt, bấm lặp thì không). Chạy hết rồi mới vẽ lại màn;
       người dùng đã sang màn khác trong lúc đó thì không kéo về. */
    if (+r.ok && !+r.lap && !+r.noi_tiep && (r.loai === 'Vào ca' || r.loai === 'Ra ca') &&
      await ccCuaChay(r.loai === 'Ra ca', kq.ho_ten, kq.bay_gio) && !document.querySelector('[data-cccham]')) return;
    go(scrCc, true);
  } catch (er) { toast(errMsg(er), 6000); go(scrCc, true); }
  finally { ccDang = 0; }
}

/* ---------- v752 Công việc của ca trên màn Chấm công ----------
   Anh Việt duyệt 08/12/2026 (ảnh duyệt 1 tới 5, chốt 1A 2A): việc của ca hiện ngay dưới nút chấm;
   còn việc chặn Ra ca thì nút Ra ca xám "Còn N việc". Việc không làm được thì bấm Không làm được và
   ghi lý do, vẫn Ra ca được, quản lý xét sau. Máy chủ: cong_viec.py (chặn lại lúc ghi Ra ca). */
var CC_VIDEO_GIAY = 30, CC_VIDEO_TOI_DA = 8 * 1024 * 1024;
/* THUẦN: số việc còn chặn Ra ca (0 khi nút đang là Vào ca, công tắc chung tắt hay không có việc). */
function ccConViec(kq) {
  var v = (kq || {}).viec;
  if (!v || !+v.chan_bat || ((kq.nut || {}).viec !== 'ra')) return 0;
  return +v.con_chan || 0;
}
/* v1210 THUẦN: nút Ra ca nói rõ việc nào đang giữ. Trước chỉ ghi "Còn 1 việc" nên thu ngân tưởng việc chỉ nhắc cũng giữ ca. */
function ccChuConViec(v, n) {
  var ten = (v || {}).con_ten || [];
  return n === 1 && ten.length === 1 ? 'Còn: ' + ten[0] : 'Còn ' + n + ' việc';
}
function ccCauConViec(v, n) {
  var ten = (v || {}).con_ten || [];
  if (!ten.length) return 'Xong hết việc của ca mới Ra ca được. Còn ' + n + ' việc ở ngay dưới.';
  return 'Đang giữ Ra ca: ' + ten.slice(0, 3).join(', ') + (ten.length > 3 ? ' và ' + (ten.length - 3) + ' việc nữa' : '') + '. Việc khác chưa xong vẫn Ra ca được.';
}
/* THUẦN: lời dặn cuối thẻ. v1146: việc đếm 10 món mở phiếu, không có lối Không làm được. */
function ccCauTheViec(ds) {
  var dem = ds.some(function (v) { return +v.dem && v.k !== 'xong'; }), khac = ds.some(function (v) { return !+v.dem && !+v.ht; });
  /* v1163: việc trên hệ thống máy tự biết xong, không có nút Đã xong. */
  if (ds.some(function (v) { return +v.ht; })) {
    var giu = ds.some(function (v) { return +v.ht && +v.chan_ra && v.k === 'chua'; });
    return ccCauTheViec0(dem, khac, 1) + 'Việc trên hệ thống: bấm vào để mở đúng màn, làm xong phiếu thì máy tự ghi Đã xong.' +
      (giu ? ' Việc có chữ đỏ phải xong mới Ra ca được.' : '');
  }
  return ccCauTheViec0(dem, khac, 0);
}
function ccCauTheViec0(dem, khac, ht) {
  return (dem ? 'Bấm vào việc đếm để mở phiếu, nhập đủ số rồi bấm Chốt phiếu. Chưa đếm xong thì chưa Ra ca được. ' : '') +
    (khac ? 'Bấm vào việc để đánh dấu Đã xong. Việc không làm được thì chọn Không làm được và ghi lý do, quản lý sẽ xem.' + (ht ? ' ' : '') : (dem || ht ? '' : 'Hôm nay đã đếm xong.'));
}
/* THUẦN: thẻ "Việc của ca trước khi Ra ca". */
function ccTheViec(cv) {
  if (!cv || !(cv.ds || []).length) return '';
  var tong = +cv.tong || cv.ds.length, xong = +cv.xong || 0;
  var dong = cv.ds.map(function (v, i) {
    var o = (v.k === 'xong' || v.k === 'xong_muon') ? '<span aria-hidden="true" style="flex:none;width:30px;height:30px;border-radius:50%;background:#15803d;color:#fff;display:flex;align-items:center;justify-content:center;font-size:17px;font-weight:700">✓</span>'
      : (v.tt === 'Không làm được') ? '<span aria-hidden="true" style="flex:none;width:30px;height:30px;border-radius:50%;background:#fef3f2;color:#b42318;border:2px solid #fda29b;display:flex;align-items:center;justify-content:center;font-size:15px;font-weight:700">!</span>'
        : '<span aria-hidden="true" style="flex:none;width:30px;height:30px;border-radius:50%;border:2px solid ' + (v.k === 'qua_han' ? '#f04438' : '#98a2b3') + ';background:#fff"></span>';
    var phu = +v.dem || +v.ht ? v.phu : 'Hạn ' + v.han + (v.bang_chung === 'anh' ? ' · cần chụp ảnh' : (v.bang_chung === 'video' ? ' · cần video hoặc ảnh' : '')) +
      (v.ai_xong ? ' · ' + v.ai_xong : '') + (v.ly_do ? ' · ' + v.ly_do : '');
    var gach = (v.k === 'xong' || v.k === 'xong_muon');
    return '<div role="button" tabindex="0" data-phim="1" data-ccviec="' + h(v.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:60px;padding:8px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' + o +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:' + (gach ? '#667085;text-decoration:line-through' : 'var(--ui-ink,#101828)') + '">' + h(v.ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(phu) + '</div></div>' + ccChip(v.chu, v.mau) + '</div>';
  }).join('');
  return '<div class="card" data-ccthe-viec="1" style="padding:4px 16px 8px"><div style="display:flex;flex-direction:row;align-items:center;gap:8px;margin:10px 0 2px">' +
    '<div style="flex:1;font-size:13px;font-weight:700;color:var(--ui-text-2,#667085)">VIỆC CỦA CA TRƯỚC KHI RA CA</div>' + ccChip(xong + '/' + tong + ' xong', xong >= tong ? 'g' : 'y') + '</div>' +
    '<div aria-hidden="true" style="height:8px;border-radius:99px;background:#f2f4f7;margin:6px 0"><div style="height:8px;border-radius:99px;background:#15803d;width:' + Math.round(100 * xong / Math.max(1, tong)) + '%"></div></div>' + dong +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5;padding:6px 0 4px">' + h(ccCauTheViec(cv.ds)) + '</div></div>';
}
/* THUẦN: vì sao chưa bấm Đã xong được: chưa tới đầu khung giờ (Codex #690) hay đã quá hạn. */
function ccCauKhongXong(v) {
  if (v.chua_toi) return 'Chưa tới giờ làm việc này (từ ' + v.chua_toi + '). Tới giờ đó mới bấm Đã xong được.';
  return 'Việc này đã quá hạn và không cho xong muộn. Chọn Không làm được và ghi lý do.';
}
/* THUẦN: các lựa chọn trong hộp của một việc. Trả [{k, ic, t, p, mau}]. */
function ccLuaChonViec(v) {
  var ra = [];
  if (+v.duoc_xong) {
    if (v.bang_chung === 'anh') ra.push({ k: 'anh', ic: '📷', t: 'Chụp ảnh và Đã xong', p: 'Một ảnh là đủ' });
    else if (v.bang_chung === 'video') {
      ra.push({ k: 'video', ic: '▶', t: 'Quay video và Đã xong', p: 'Tối đa ' + CC_VIDEO_GIAY + ' giây, app tự nén trước khi gửi' });
      ra.push({ k: 'anh', ic: '📷', t: 'Chụp ảnh và Đã xong', p: 'Khi không quay được video' });
    } else {
      ra.push({ k: 'xong', ic: '✅', t: 'Đã xong', p: 'Không cần ảnh' });
      ra.push({ k: 'anh', ic: '📷', t: 'Chụp ảnh và Đã xong', p: 'Gửi kèm ảnh cho quản lý xem' });
      ra.push({ k: 'video', ic: '▶', t: 'Quay video và Đã xong', p: 'Tối đa ' + CC_VIDEO_GIAY + ' giây' });
    }
  }
  ra.push({ k: 'khong', ic: '⚠️', t: 'Không làm được', p: 'Ghi lý do, quản lý xem sau. Vẫn Ra ca được.', mau: '#b42318' });
  return ra;
}
var ccViecDang = 0;
/* v802: màn Việc được nhắc mở đúng một việc của tôi thì vẽ Chấm công xong mở luôn hộp việc đó. */
var ccMoSau = '';
function ccMoViec(ma) {
  var v = (((ccKq || {}).viec || {}).ds || []).filter(function (x) { return x.ma === ma; })[0];
  if (!v) return;
  if (+v.dem) return kkMoHomNay(v.kho); /* v1146: mở thẳng phiếu Đếm hôm nay */
  if (+v.ht) return ccMoViecHt(v);
  var dau = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:-4px 0 10px">Hạn ' + h(v.han) + (+v.chung ? ' · một người trong ca làm là xong' : '') + '</div>';
  if (v.tt !== 'Chưa làm') {
    var k0 = hopKhung(v.ten, dau + '<div style="display:flex;flex-direction:row;align-items:center;gap:8px">' + ccChip(v.chu, v.mau) + '</div>' +
      '<div style="font-size:14px;color:var(--ui-ink,#101828);margin-top:10px;line-height:1.5">' + h((v.tt === 'Không làm được' ? 'Người báo: ' : 'Người làm: ') + (v.ai_xong || '')) + '</div>' +
      (v.ly_do ? '<div style="font-size:14px;color:#b42318;margin-top:6px;line-height:1.5">Lý do: ' + h(v.ly_do) + '</div>' : ''),
      '<button class="btn gh" data-ccvx="1" style="flex:1;margin:0;min-height:48px">Đóng</button>');
    k0.box.onclick = function (e) { if (e.target.closest('.x') || e.target.closest('[data-ccvx]')) k0.dong(); };
    k0.ov.onclick = function (e) { if (e.target === k0.ov) k0.dong(); };
    return;
  }
  var lc = ccLuaChonViec(v);
  var than = dau + (+v.duoc_xong ? '' : '<div style="font-size:14px;color:#b42318;margin-bottom:8px;line-height:1.5">' + h(ccCauKhongXong(v)) + '</div>') +
    lc.map(function (o) {
      return '<div role="button" tabindex="0" data-phim="1" data-ccvc="' + o.k + '" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:8px 4px;border-top:1px solid #f2f4f7;cursor:pointer">' +
        '<span aria-hidden="true" style="font-size:24px;width:34px;text-align:center">' + o.ic + '</span><div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:700;color:' + (o.mau || 'var(--ui-ink,#101828)') + '">' + h(o.t) + '</div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(o.p) + '</div></div><span aria-hidden="true" style="color:#475467">›</span></div>';
    }).join('');
  var k = hopKhung(v.ten, than, '');
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  k.box.onclick = function (e) {
    if (e.target.closest('.x')) { k.dong(); return; }
    var c = e.target.closest('[data-ccvc]');
    if (!c) return;
    var loai = c.getAttribute('data-ccvc');
    k.dong();
    /* Máy ảnh, máy quay phải mở NGAY trong lượt bấm (iPhone bỏ lệnh mở khi lượt bấm đã qua). */
    if (loai === 'anh') { ccGuiViec(v, 'xong', ccChupAnh('environment', 1024).then(function (a) { return a ? { anh: a } : null; })); return; }
    if (loai === 'video') { ccGuiViec(v, 'xong', ccQuayVideo().then(function (a) { return a ? { video: a } : null; })); return; }
    if (loai === 'xong') { ccGuiViec(v, 'xong', Promise.resolve({})); return; }
    ccGuiViec(v, 'khong', hoiChu('Không làm được', h(v.ten) + '. Ghi lý do để quản lý xem, ví dụ: hết khăn lau, đã báo quản lý.', '',
      { nhieu_dong: 1, bat_buoc: 1, nut: 'Gửi', kiem: function (x) { return x.length < 3 ? 'Ghi rõ lý do (ít nhất vài chữ).' : ''; } })
      .then(function (ly) { return ly ? { ly_do: ly } : null; }));
  };
}
/* v1163: việc trên hệ thống. Bấm là mở đúng màn làm việc đó; việc đang giữ Ra ca thì có thêm lối Không làm được. */
function ccMoManHt(mo) {
  mo = mo || {};
  if ((mo.ds || []).length) return ccChonPhieuHt(mo);
  if (mo.loai === 'chot_ket') return go(scrPosChonQuay);
  if (mo.loai === 'khach_cho') return go(scrHopThu);
  if (mo.loai === 'dem_mua') { location.href = '/kiem-banh?diem=SALES&dem=1'; return; }
  if (mo.loai === 'don_hang') return vgbGo('QLDT');
  if (mo.loai === 'giao_hang') return go(mo.ma ? function () { return scrVdView(mo.ma); } : scrVanDon);
  if (mo.loai === 'nhan_hang') return go(mo.ma ? function () { return scrNhanDcXacNhan(mo.ma); } : scrHangVeKho);
  return vclMo(mo);
}
/* Còn nhiều phiếu: chọn trong đúng các phiếu máy đang đếm. Màn danh sách chung lọc theo ngày, theo loại phiếu nên có thể
   thiếu phiếu (Codex #1161). */
async function ccChonPhieuHt(mo) {
  var k = await hoiChon('Còn ' + mo.ds.length + ' việc', 'Mở từng dòng để xử lý.', mo.ds.map(function (x, i) {
    return { k: String(i), nhan: x.ten, mo_ta: [x.ngay ? dmy(x.ngay) : '', shortWh(x.phu)].filter(Boolean).join(' · ') };
  }));
  if (k == null || k === '') return;
  var x = mo.ds[+k];
  ccMoManHt({ loai: x.loai || mo.loai, ma: x.ma });
}
/* v1210: có phiếu nhập mà hàng chưa tới thì bấm Hàng chưa về, hôm nay thôi nhắc và không trừ điểm. */
async function ccMoDemNhap(v) {
  var ds = (v.mo || {}).ds || [], ma = (v.mo || {}).ma;
  if (ds.length) {
    var k = await hoiChon('Còn ' + ds.length + ' phiếu nhập', 'Chọn phiếu để đếm hàng hoặc báo hàng chưa về.', ds.map(function (x, i) {
      return { k: String(i), nhan: x.ten, mo_ta: [x.ngay ? dmy(x.ngay) : '', x.phu].filter(Boolean).join(' · ') };
    }));
    if (k == null || k === '') return;
    ma = ds[+k].ma;
  }
  var c = await hoiChon('Hàng của phiếu ' + ma, 'Hàng đã tới kho chưa?', [
    { k: 'dem', nhan: 'Hàng đã về, đếm hàng', mo_ta: 'Mở phiếu, đếm rồi ghi nhận' },
    { k: 'chua', nhan: 'Hàng chưa về', mo_ta: 'Không trừ điểm. Thu mua được báo, mai máy hỏi lại' }]);
  if (c === 'dem') return ccMoManHt({ loai: 'nhap_kho', ma: ma });
  if (c !== 'chua' || ccViecDang) return;
  ccViecDang = 1;
  try {
    var r = await api('vagabond.viec_he_thong.hang_chua_ve', { phieu: ma });
    toast(+r.da_co ? 'Hôm nay đã có người báo phiếu này chưa về.' : 'Đã ghi hàng chưa về và báo Thu mua.', 4000);
  } catch (e) { toast(errMsg(e) || 'Chưa gửi được. Kiểm mạng rồi bấm lại.', 6000); }
  finally { ccViecDang = 0; go(scrCc, true); }
}
function ccMoViecHt(v) {
  if (v.k === 'xong') return toast('Máy đã kiểm: việc này xong rồi.', 3000);
  if (+v.chua_ve) return ccMoDemNhap(v);
  if (!+v.chan_ra) return ccMoManHt(v.mo);
  var ds = [{ k: 'mo', ic: '📱', t: 'Mở màn làm việc này', p: 'Làm xong thì máy tự ghi Đã xong' }];
  if (v.k === 'chua') ds.push({ k: 'khong', ic: '⚠️', t: 'Không làm được', p: 'Ghi lý do rồi Ra ca. Quản lý chưa chấp nhận thì việc vẫn tính 0 điểm.', mau: '#b42318' });
  var k = hopKhung(v.ten, '<div style="font-size:14px;color:var(--ui-text-2,#475467);margin:-4px 0 10px;line-height:1.5">' + h(v.phu) + '</div>' + ds.map(function (o) {
    return '<div role="button" tabindex="0" data-phim="1" data-ccht="' + o.k + '" style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:8px 4px;border-top:1px solid #f2f4f7;cursor:pointer">' +
      '<span aria-hidden="true" style="font-size:24px;width:34px;text-align:center">' + o.ic + '</span><div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:700;color:' + (o.mau || 'var(--ui-ink,#101828)') + '">' + h(o.t) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(o.p) + '</div></div><span aria-hidden="true" style="color:#475467">›</span></div>';
  }).join(''), '');
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  k.box.onclick = function (e) {
    if (e.target.closest('.x')) { k.dong(); return; }
    var c = e.target.closest('[data-ccht]');
    if (!c) return;
    k.dong();
    if (c.getAttribute('data-ccht') === 'mo') { ccMoManHt(v.mo); return; }
    ccGuiViec(v, 'khong', hoiChu('Không làm được', h(v.ten) + '. Ghi lý do để quản lý xem, ví dụ: máy bán hàng treo, đã báo quản lý.', '',
      { nhieu_dong: 1, bat_buoc: 1, nut: 'Gửi', kiem: function (x) { return x.length < 3 ? 'Ghi rõ lý do (ít nhất vài chữ).' : ''; } })
      .then(function (ly) { return ly ? { ly_do: ly } : null; }));
  };
}
async function ccGuiViec(v, viec, cho) {
  var them = await cho;
  if (!them) { toast(viec === 'khong' ? 'Chưa gửi, việc vẫn là Chưa làm.' : 'Chưa có ảnh hay video nên việc vẫn là Chưa làm.', 3500); return; }
  if (ccViecDang) return;
  ccViecDang = 1;
  toast(them.video ? 'Đang gửi video...' : 'Đang gửi...', 3000);
  try {
    var r = await api('vagabond.cong_viec.danh_dau', Object.assign({ ma: v.ma, viec: viec }, them));
    toast(+r.da_co ? 'Việc này đã có người đánh dấu trước: ' + ((r.viec || {}).chu || '') + '.' : (viec === 'khong' ? 'Đã báo Không làm được. Quản lý sẽ xem.' : 'Đã đánh dấu ' + ((r.viec || {}).chu || 'Đã xong') + '.'), 4000);
  } catch (e) { toast(errMsg(e) || 'Chưa gửi được. Kiểm mạng rồi bấm lại.', 6000); }
  finally { ccViecDang = 0; go(scrCc, true); }
}
/* Video bằng chứng: quay ngay trong app bằng camera sau, 640x480, khoảng 700 kbps, tự dừng ở 30 giây
   (30 giây chừng 2,6 MB). Máy không quay được trong app thì chọn video có sẵn (tối đa 8 MB).
   Hộp quay gắn vào body (thẻ .card có backdrop-filter cắt phần tử position:fixed). */
function ccQuayVideo() {
  return new Promise(function (ok0) {
    var xong = 0, luong = null, ghi = null, phan = [], hen = null, dem = null;
    function ok(v) {
      if (xong) return; xong = 1;
      try { if (hen) clearTimeout(hen); if (dem) clearInterval(dem); } catch (e) { }
      try { if (luong) luong.getTracks().forEach(function (t) { t.stop(); }); } catch (e) { }
      try { ov.remove(); } catch (e) { }
      ok0(v);
    }
    var ov = document.createElement('div');
    ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-label', 'Quay video bằng chứng');
    ov.style.cssText = 'position:fixed;inset:0;z-index:9999;background:#101828;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-end';
    ov.innerHTML = '<video data-ccvid="1" autoplay muted playsinline style="flex:1;min-height:0;width:100%;object-fit:cover;background:#000"></video>' +
      '<div style="padding:12px 16px calc(env(safe-area-inset-bottom,0px) + 14px);background:#101828;color:#fff">' +
      '<div data-ccvtt="1" style="font-size:15px;text-align:center;min-height:22px;margin-bottom:10px">Đang mở máy quay...</div>' +
      '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-ccvthoi="1" style="flex:1;margin:0;min-height:48px">Thôi</button>' +
      '<button type="button" class="btn" data-ccvquay="1" style="flex:2;margin:0;min-height:48px;opacity:.45">Bắt đầu quay</button></div>' +
      '<button type="button" data-ccvchon="1" style="display:block;width:100%;min-height:44px;margin-top:8px;border:0;background:none;color:#84caff;font-size:14px;font-weight:700">Chọn video có sẵn trong máy</button></div>';
    document.body.appendChild(ov);
    var vid = ov.querySelector('[data-ccvid]'), tt = ov.querySelector('[data-ccvtt]'), nut = ov.querySelector('[data-ccvquay]');
    function docBlob(b) {
      if (!b || !b.size) return ok('');
      if (b.size > CC_VIDEO_TOI_DA) { toast('Video quá 8 MB. Quay ngắn hơn hoặc quay trong app.', 5000); return ok(''); }
      var fr = new FileReader();
      fr.onload = function () { ok(String(fr.result || '')); };
      fr.onerror = function () { ok(''); };
      fr.readAsDataURL(b);
    }
    function kieu() {
      var ds = ['video/mp4', 'video/webm;codecs=vp8', 'video/webm'];
      for (var i = 0; i < ds.length; i++) { try { if (MediaRecorder.isTypeSupported(ds[i])) return ds[i]; } catch (e) { } }
      return '';
    }
    ov.onclick = function (e) {
      if (e.target.closest('[data-ccvthoi]')) { try { if (ghi && ghi.state !== 'inactive') { ghi.onstop = null; ghi.stop(); } } catch (x) { } ok(''); return; }
      if (e.target.closest('[data-ccvchon]')) {
        var i = document.createElement('input');
        i.type = 'file'; i.accept = 'video/*'; i.style.display = 'none';
        i.onchange = function () { docBlob(i.files && i.files[0]); };
        document.body.appendChild(i); i.click();
        setTimeout(function () { try { i.remove(); } catch (x) { } }, 60000);
        return;
      }
      if (!e.target.closest('[data-ccvquay]') || !luong) return;
      if (ghi && ghi.state === 'recording') { ghi.stop(); return; }
      var k = kieu();
      try { ghi = new MediaRecorder(luong, k ? { mimeType: k, videoBitsPerSecond: 700000 } : { videoBitsPerSecond: 700000 }); }
      catch (x) { tt.textContent = 'Máy này không quay trong app được. Chọn video có sẵn.'; return; }
      ghi.ondataavailable = function (ev) { if (ev.data && ev.data.size) phan.push(ev.data); };
      ghi.onstop = function () { tt.textContent = 'Đang nén và gửi...'; docBlob(new Blob(phan, { type: (ghi.mimeType || k || 'video/mp4').split(';')[0] })); };
      ghi.start(1000);
      var con = CC_VIDEO_GIAY;
      nut.textContent = 'Dừng và gửi'; tt.textContent = 'Đang quay · còn ' + con + ' giây';
      dem = setInterval(function () { con--; if (con >= 0) tt.textContent = 'Đang quay · còn ' + con + ' giây'; }, 1000);
      hen = setTimeout(function () { try { if (ghi.state === 'recording') ghi.stop(); } catch (x) { } }, CC_VIDEO_GIAY * 1000);
    };
    if (!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia) || typeof MediaRecorder === 'undefined') {
      tt.textContent = 'Máy này không quay trong app được. Chọn video có sẵn.';
      return;
    }
    navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment', width: { ideal: 640 }, height: { ideal: 480 } }, audio: false })
      .then(function (s) {
        if (xong) { s.getTracks().forEach(function (t) { t.stop(); }); return; }
        luong = s; vid.srcObject = s;
        nut.style.opacity = '1'; tt.textContent = 'Bấm Bắt đầu quay, tối đa ' + CC_VIDEO_GIAY + ' giây';
      })
      .catch(function () { tt.textContent = 'Chưa mở được máy quay (chưa cho phép camera). Chọn video có sẵn.'; });
  });
}

/* ---------- màn Lịch làm việc ---------- */
var llvS = { khoang: 'tuan', tt: '', nguon: 'ca' };
var llvKq = null;

/* v1008: mở từ dòng Đã có lịch tuần ở Việc cần làm: đúng tuần đó, bỏ bộ lọc cũ. */
function llvMoTuan(k, tu) {
  /* Luôn đọc theo ngày đầu tuần máy chủ trả: app mở qua đầu tuần thì hom_nay giữ ở máy đã cũ (Codex #980).
     Tuần xa hơn tuần sau không có chip riêng nên không chip nào sáng. */
  llvS = { khoang: { nay: 'tuan', sau: 'sau' }[k] || '', tt: '', nguon: 'ca', tu: String(tu || '') };
  return go(scrLlv);
}
/* THUẦN: khoảng ngày của chip. */
function llvKhoang(k, homNay) {
  var dt = ccDauTuan(homNay);
  if (k === 'sau') return [ccCong(dt, 7), ccCong(dt, 13)];
  if (k === 'thang') { var d0 = String(homNay).slice(0, 8) + '01'; var d1 = ccCong(ccCong(d0, 32).slice(0, 8) + '01', -1); return [d0, d1]; }
  return [dt, ccCong(dt, 6)];
}
/* THUẦN: lọc dòng ca theo chip trạng thái. can: cần xử lý (đỏ); cho: chờ duyệt, vàng. */
function llvLoc(dong, tt) {
  if (locLaNhieu(tt)) return (dong || []).filter(function (r) { return locQua(tt, function (k) { return llvLoc([r], k).length > 0; }); });
  return (dong || []).filter(function (r) {
    if (tt === 'can') return r.mau === 'r';
    if (tt === 'cho') return r.mau === 'y';
    if (tt === 'xong') return r.mau === 'g' || r.mau === 'x';
    return true;
  });
}

/* v720 (Codex #658 HRQA05): hàng Trạng thái đếm và lọc theo đúng nguồn đang xem. Ca dùng llvLoc;
   yêu cầu (của tôi, chờ tôi đồng ý) có ba chip riêng theo màu trạng thái của yêu cầu. */
var LLV_TT_YC = [['', 'Tất cả'], ['cho', 'Đang chờ'], ['duyet', 'Đã duyệt'], ['khong', 'Từ chối, đã huỷ']];
/* THUẦN: lọc yêu cầu theo chip. */
function llvLocYc(ds, tt) {
  if (locLaNhieu(tt)) return (ds || []).filter(function (r) { return locQua(tt, function (k) { return llvLocYc([r], k).length > 0; }); });
  return (ds || []).filter(function (r) {
    if (tt === 'cho') return r.mau === 'y';
    if (tt === 'duyet') return r.mau === 'g';
    if (tt === 'khong') return r.mau === 'r' || r.mau === 'x';
    return true;
  });
}
/* THUẦN: các chip trạng thái [khoá, chữ, số] của nguồn đang xem. */
function llvChipTt(nguon, dong, yc) {
  if (nguon === 'yc' || nguon === 'cho_toi') {
    var ds = nguon === 'yc' ? (yc || {}).cua_toi : (yc || {}).cho_toi;
    return LLV_TT_YC.map(function (x) { return [x[0], x[1], llvLocYc(ds, x[0]).length]; });
  }
  return [['', 'Tất cả', (dong || []).length], ['can', 'Cần xử lý', llvLoc(dong, 'can').length], ['cho', 'Chờ, đi muộn', llvLoc(dong, 'cho').length], ['xong', 'Đúng giờ, nghỉ', llvLoc(dong, 'xong').length]];
}

async function scrLlv() {
  var hn = (llvKq && llvKq.hom_nay) || new Date().toISOString().slice(0, 10);
  var kh = llvS.tu ? [llvS.tu, ccCong(llvS.tu, 6)] : llvKhoang(llvS.khoang, hn);
  frame('Lịch làm việc', ccCho('Đang đọc lịch...'));
  try { llvKq = await api('vagabond.cham_cong.lich_toi', { tu: kh[0], den: kh[1] }); }
  catch (e) { var k0 = frame('Lịch làm việc', ccLoi(errMsg(e), 'data-llvthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-llvthu]')) go(scrLlv, true); }; return; }
  if (llvKq.hom_nay && llvKq.hom_nay !== hn && llvS.khoang !== 'tuan') return scrLlv();
  llvVe();
}

function llvVe() {
  var kq = llvKq || {};
  if (!+kq.co_ho_so) { frame('Lịch làm việc', '<div class="emp"><div class="e1">🪪</div><div>Tài khoản này chưa nối với hồ sơ nhân viên. Báo Phòng Nhân sự.</div></div>'); return; }
  var s = llvS, phep = (kq.phep || []).filter(function (p) { return p.ngay_nam != null; })[0];
  var dau = '<div class="card" style="padding:14px 16px;display:flex;flex-direction:row;align-items:center;gap:12px"><div style="flex:1;min-width:0">' +
    (phep ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(phep.ten) + ' còn</div><div style="font-size:22px;font-weight:700;color:var(--ui-ink,#101828)">' + (+phep.dan ? String(phep.con_nam).replace('.', ',') : money(phep.con_nam)) + ' ngày</div>' +
      (phep.toi_da_thang != null ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Tháng này đã nghỉ ' + phep.da_thang + '/' + phep.toi_da_thang + ' ngày</div>' : '') :
      '<div style="font-size:14px;color:var(--ui-text-2,#475467)">Chạm một ca để xin nghỉ, đi muộn, về sớm, đổi ca.</div>') + '</div>' +
    '<button type="button" class="btn" data-llvnghi="1" style="margin:0;width:auto;min-height:48px;padding:0 16px">Xin nghỉ ngày</button></div>';
  var yc = kq.yeu_cau || { cua_toi: [], cho_toi: [] };
  var dong = kq.dong || [];
  var choYc = yc.cua_toi.filter(function (x) { return /^Chờ/.test(x.tt); }).length;
  var hK = [['tuan', 'Tuần này'], ['sau', 'Tuần sau'], ['thang', 'Cả tháng']].map(function (x) { return ccNutChip('data-llvkh="' + x[0] + '"', x[1], null, s.khoang === x[0], '#075985'); }).join('');
  var hT = llvChipTt(s.nguon, dong, yc)
    .map(function (x) { return ccNutChip('data-llvtt="' + x[0] + '"', x[1], x[2], s.tt === x[0], x[0] === 'can' ? '#b42318' : '#0d9488'); }).join('');
  var hN = [['ca', 'Ca của tôi', dong.length], ['yc', 'Yêu cầu của tôi', choYc], ['cho_toi', 'Chờ tôi đồng ý', yc.cho_toi.length]]
    .map(function (x) { return ccNutChip('data-llvng="' + x[0] + '"', x[1], x[2], s.nguon === x[0], '#4338ca'); }).join('');
  /* Yêu cầu là các yêu cầu gần nhất, không theo khoảng ngày của lịch: ẩn hàng Khoảng ngày cho khỏi hiểu nhầm. */
  var laYc = s.nguon === 'yc' || s.nguon === 'cho_toi';
  var loc = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + ccNhanHang('Xem') + ccHang(hN) +
    locGon([{ ten: 'Trạng thái', tap: s.tt || '', html: ccHang(hT) }, { ten: 'Khoảng ngày', ngay: 1, html: laYc ? '' : ccHang(hK) }]) +
    (laYc ? '<div style="font-size:13px;color:var(--ui-text-2,#475467)">Các yêu cầu gần đây nhất, mới nhất ở trên.</div>' : '') + '</div>';
  var than;
  if (s.nguon === 'yc' || s.nguon === 'cho_toi') {
    var ds0 = s.nguon === 'yc' ? yc.cua_toi : yc.cho_toi, ds = llvLocYc(ds0, s.tt);
    than = !ds0.length ? '<div class="emp"><div class="e1">📭</div><div>' + (s.nguon === 'yc' ? 'Chưa gửi yêu cầu nào.' : 'Không có yêu cầu nào chờ bạn đồng ý.') + '</div></div>' :
      !ds.length ? '<div class="emp"><div class="e1">🔎</div><div>Không có yêu cầu nào khớp bộ lọc. Bấm Tất cả để xem hết.</div></div>' :
      '<div class="card" style="padding:0 16px">' + ds.map(function (r, i) {
        var nut = s.nguon === 'cho_toi' ? '<div style="display:flex;flex-direction:row;gap:8px;margin-top:8px"><button type="button" class="btn gh" data-llvkdy="' + h(r.ma) + '" style="flex:1;min-height:44px;color:#b42318">Không đồng ý</button>' +
          '<button type="button" class="btn" data-llvdy="' + h(r.ma) + '" style="flex:1;min-height:44px">Đồng ý</button></div>' :
          (/^Chờ/.test(r.tt) ? '<button type="button" class="btn gh" data-llvhuy="' + h(r.ma) + '" style="margin-top:8px;min-height:44px">Huỷ yêu cầu</button>' : '');
        return '<div style="padding:12px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '"><div style="display:flex;flex-direction:row;gap:10px;align-items:flex-start">' +
          '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(r.ten_loai + ' · ' + r.ten_ngay) + '</div>' +
          '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + h([s.nguon === 'cho_toi' ? r.ho_ten : '', r.tom_tat, r.ly_do ? 'Lý do: ' + r.ly_do : ''].filter(Boolean).join(' · ')) + '</div>' +
          (r.ly_do_tu_choi ? '<div style="font-size:13px;color:#b42318;margin-top:2px">' + h('Từ chối: ' + r.ly_do_tu_choi) + '</div>' : '') + '</div>' + ccChip(r.tt, r.mau) + '</div>' + nut + '</div>';
      }).join('') + '</div>';
  } else {
    var dl = llvLoc(dong, s.tt);
    than = !dong.length ? '<div class="emp"><div class="e1">🗓️</div><div>Chưa có ca nào trong khoảng này. Quản lý gửi lịch thì ca hiện ở đây.</div></div>' :
      (!dl.length ? '<div class="emp"><div class="e1">🔎</div><div>Không có ca nào khớp bộ lọc.</div></div>' :
        '<div class="card" style="padding:0 16px">' + dl.map(function (r, i) {
          var hn = r.ten_ngay.indexOf('Hôm nay') === 0;
          return '<div role="button" tabindex="0" data-phim="1" data-llvca="' + h(r.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + (hn ? 'background:#f5faff;margin:0 -16px;padding-left:16px;padding-right:16px;' : '') + '">' +
            '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r.ten_ngay + ' · ' + r.ten_ca) + '</div>' +
            '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h([r.gio, r.diem, r.vao ? 'vào ' + r.vao : '', r.ra ? 'ra ' + r.ra : ''].filter(Boolean).join(' · ')) + '</div></div>' + (+r.nhuong ? ccChip('Đang nhường', 'y') : ccChip(r.chu, r.mau)) + '</div>';
        }).join('') + '</div>');
  }
  var k = frame('Lịch làm việc', dau + (laYc ? '' : tlhTheLich(kq)) + loc + than + (laYc ? '' : tlhDaNhuong(kq)) + '<div style="height:20px"></div>', {
    footer: '<button type="button" class="btn gh" data-llvdk="1" style="min-height:48px">' + (+kq.tu_lo ? 'Nhận ca tuần sau' : 'Đăng ký ca tuần sau') + '</button>'
  });
  ccGanBam(k, llvBam);
}

async function llvBam(e) {
  var t, kq = llvKq || {};
  if ((t = e.target.closest('[data-llvkh]'))) { llvS.khoang = t.getAttribute('data-llvkh'); llvS.tu = ''; go(scrLlv, true); return; }
  if ((t = e.target.closest('[data-llvtt]'))) { llvS.tt = t.getAttribute('data-llvtt'); llvVe(); return; }
  /* Đổi nguồn thì về Tất cả: khoá trạng thái của ca và của yêu cầu khác nhau. */
  if ((t = e.target.closest('[data-llvng]'))) { var ng = t.getAttribute('data-llvng'); if (ng !== llvS.nguon) llvS.tt = ''; llvS.nguon = ng; llvVe(); return; }
  if (e.target.closest('[data-llvnghi]')) { go(function () { return scrYc('nghi', null); }); return; }
  if (e.target.closest('[data-llvdk]')) { dkS.tuan = ''; go(scrDkCa); return; }
  if (await tlhBam(e, scrLlv)) return;
  var viec = null, ma = '';
  if ((t = e.target.closest('[data-llvdy]'))) { viec = 'dong_y_nhan'; ma = t.getAttribute('data-llvdy'); }
  else if ((t = e.target.closest('[data-llvkdy]'))) { viec = 'tu_choi_nhan'; ma = t.getAttribute('data-llvkdy'); }
  else if ((t = e.target.closest('[data-llvhuy]'))) {
    ma = t.getAttribute('data-llvhuy');
    if (!await hoiCo('Huỷ yêu cầu này?', 'Yêu cầu chưa được duyệt sẽ huỷ, quản lý không còn thấy.', 'Huỷ yêu cầu', true)) return;
    viec = 'huy';
  }
  if (viec) {
    try { await api('vagabond.yeu_cau_ns.xu_ly', { ma: ma, viec: viec }); toast(viec === 'dong_y_nhan' ? 'Đã đồng ý, chờ quản lý duyệt.' : 'Đã ghi.', 3000); go(scrLlv, true); }
    catch (er) { toast(errMsg(er), 5000); }
    return;
  }
  if ((t = e.target.closest('[data-llvca]'))) {
    var r = (kq.dong || []).filter(function (x) { return x.ma === t.getAttribute('data-llvca'); })[0];
    if (!r) return;
    var muc = [
      { value: 'nghi', label: 'Xin nghỉ ca', phu: 'Nghỉ ca này, chọn loại nghỉ', icon: '🌙' },
      { value: 'di_muon', label: 'Xin đi muộn', phu: 'Vào ca sau giờ quy định', icon: '⏰' },
      { value: 've_som', label: 'Xin về sớm', phu: 'Ra ca trước giờ quy định', icon: '🕒' },
      { value: 'doi_ca', label: 'Đổi ca', phu: 'Hai người đổi ca cho nhau', icon: '🔁' },
      { value: 'lam_thay', label: 'Nhờ làm thay', phu: 'Người khác làm ca này thay bạn', icon: '🤝' },
      { value: 'bo_sung', label: 'Bổ sung công', phu: 'Quên chấm vào hoặc quên chấm ra', icon: '✍️' }
    ].filter(function (m) { return (kq.loai_yc || []).some(function (l) { return l.k === m.value && +l.bat; }); });
    /* v953: bộ phận bật tự lo lịch thì Nhường ca thay cho Nhờ làm thay (không chờ duyệt). */
    if (+kq.tu_lo) muc = muc.filter(function (m) { return m.value !== 'lam_thay'; });
    if (+r.nhuong) muc.unshift({ value: 'thoi', label: 'Thôi nhường ca', phu: 'Giữ lại ca này, không chờ người nhận nữa', icon: '↩️' });
    else if (+kq.tu_lo && r.k === 'sap_toi') muc.unshift({ value: 'nhuong', label: 'Nhường ca', phu: 'Đồng nghiệp hôm đó không có ca bấm nhận là xong', icon: '🤝' });
    sheet(r.ten_ngay + ' · ' + r.ten_ca, muc, '', function (it) {
      if (it.value === 'nhuong') { tlhNhuong(r.ma, scrLlv); return; }
      if (it.value === 'thoi') { tlhGoi('thoi_nhuong', { ma: r.ma }, function () { return 'Đã giữ lại ca của bạn.'; }, scrLlv); return; }
      go(function () { return scrYc(it.value, r); });
    });
  }
}

/* ---------- màn gửi yêu cầu (có bản nháp tự lưu, 48-ban-soan-do.js) ---------- */
var ycTay = null, ycKhoiPhuc = null, ycDong = null;
var YC_TEN = { nghi: 'Xin nghỉ', di_muon: 'Xin đi muộn', ve_som: 'Xin về sớm', doi_ca: 'Đổi ca', lam_thay: 'Nhờ làm thay', bo_sung: 'Bổ sung công' };
var YC_PHUT = [15, 30, 45, 60, 90, 120];

/* THUẦN: dữ liệu gửi lên máy chủ từ trạng thái màn. */
function ycGoi(st) {
  var d = { ly_do: String(st.ly_do || '').trim() };
  if (st.lich) d.lich_ca = st.lich.ma;
  if (st.loai === 'nghi') { d.loai_nghi = st.loai_nghi || ''; if (!st.lich) { d.tu_ngay = st.tu_ngay || ''; d.den_ngay = st.den_ngay || st.tu_ngay || ''; } }
  if (st.loai === 'di_muon' || st.loai === 've_som') d.so_phut = st.so_phut || '';
  if (st.loai === 'doi_ca' || st.loai === 'lam_thay') { d.nguoi_nhan = st.nguoi_nhan || ''; if (st.loai === 'doi_ca') d.lich_ca_doi = st.lich_ca_doi || ''; }
  if (st.loai === 'bo_sung') { d.gio_vao = st.gio_vao || ''; d.gio_ra = st.gio_ra || ''; if (!st.lich) d.tu_ngay = st.tu_ngay || ''; }
  return d;
}
/* v720 (Codex #658 HRQA01): xin nghỉ mà không có loại nghỉ nào dùng được thì người gửi không tự gỡ được:
   khoá nút Gửi và nói ai làm gì. Máy chủ vẫn kiểm lại loại nghỉ. */
var YC_KHONG_LOAI_NGHI = 'Chưa có loại nghỉ nào dùng được cho bạn nên chưa gửi được. Kế toán khai ở Cài đặt chấm công, mục Loại nghỉ. Đã khai mà vẫn thấy dòng này thì Phòng Nhân sự kiểm Loại nhân viên trong hồ sơ của bạn.';
/* THUẦN: lý do khoá nút Gửi (chuỗi rỗng là không khoá). */
function ycKhoaGui(st, kq) {
  if (st.loai === 'nghi' && !((kq || {}).phep || []).length) return YC_KHONG_LOAI_NGHI;
  return '';
}
/* THUẦN: còn thiếu gì trước khi gửi (máy chủ kiểm lại). */
function ycThieu(st) {
  if (st.loai === 'nghi' && !st.loai_nghi) return 'Chọn loại nghỉ.';
  if (st.loai === 'nghi' && !st.lich && !st.tu_ngay) return 'Chọn ngày nghỉ.';
  if ((st.loai === 'di_muon' || st.loai === 've_som') && !st.so_phut) return 'Chọn số phút.';
  if ((st.loai === 'doi_ca' || st.loai === 'lam_thay') && !st.nguoi_nhan) return 'Chọn người.';
  if (st.loai === 'doi_ca' && !st.lich_ca_doi) return 'Chọn ca của người đổi cùng.';
  if (st.loai === 'bo_sung' && !st.gio_vao && !st.gio_ra) return 'Ghi giờ vào hoặc giờ ra.';
  if (st.loai === 'bo_sung' && !st.lich && !st.tu_ngay) return 'Chọn ngày cần bổ sung.';
  if (!String(st.ly_do || '').trim()) return 'Ghi lý do.';
  return '';
}

async function scrYc(loai, lich) {
  var nhap = ycKhoiPhuc; ycKhoiPhuc = null;
  if (nhap && nhap.loai === loai) ycTay = nhap;
  else if (!ycTay || ycTay.loai !== loai || ((ycTay.lich || {}).ma || '') !== ((lich || {}).ma || '')) {
    ycTay = { loai: loai, lich: lich ? { ma: lich.ma, ten_ngay: lich.ten_ngay, ten_ca: lich.ten_ca, gio: lich.gio, ngay: lich.ngay } : null, ly_do: '' };
    ycDong = null;
  }
  if (!ycDong && (loai === 'doi_ca' || loai === 'lam_thay') && ycTay.lich) {
    frame(YC_TEN[loai], ccCho('Đang đọc người cùng bộ phận...'));
    try { ycDong = await api('vagabond.cham_cong.dong_nghiep', { lich_ca: ycTay.lich.ma }); }
    catch (e) { frame(YC_TEN[loai], ccLoi(errMsg(e))); return; }
  }
  ycVe();
}

function ycVe() {
  var st = ycTay, kq = llvKq || {};
  var lab = function (t) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#344054);margin:14px 0 6px;text-transform:uppercase">' + t + '</div>'; };
  var html = '<div class="card" style="padding:12px 16px"><div style="font-size:15px;font-weight:700">' + h(st.lich ? st.lich.ten_ngay + ' · ' + st.lich.ten_ca : YC_TEN[st.loai]) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(st.lich ? 'Giờ ca ' + st.lich.gio : (st.loai === 'nghi' ? 'Chọn ngày và loại nghỉ' : 'Chọn ngày cần bổ sung')) + '</div></div><div class="card" style="padding:4px 16px 16px">';
  if (st.loai === 'nghi') {
    var ln = (kq.phep || []);
    /* v720 (Codex #658 HRQA01): loại đã chọn mà nay không còn dùng được (ngừng dùng, đổi loại nhân viên) thì bỏ chọn. */
    if (st.loai_nghi && !ln.some(function (p) { return p.ma === st.loai_nghi; })) st.loai_nghi = '';
    html += lab('Loại nghỉ') + (ln.length ? ccHang(ln.map(function (p) { return ccNutChip('data-ycln="' + h(p.ma) + '"', p.ten, null, st.loai_nghi === p.ma, '#0d9488'); }).join('')) :
      '<div style="font-size:14px;color:#b42318;line-height:1.5">' + YC_KHONG_LOAI_NGHI + '</div>');
    var p0 = ln.filter(function (p) { return p.ma === st.loai_nghi; })[0];
    /* v712 (anh Việt 03/12): số phép còn hiện rõ thành ba ô ngay dưới loại nghỉ. Yêu cầu đang chờ duyệt hiện riêng, không trừ trước. */
    if (p0 && p0.con_nam != null) {
      var oP = function (so, nhan, mau) { return '<div style="flex:1;min-width:0;border-radius:12px;padding:8px 10px;background:' + mau + '"><div style="font-size:20px;font-weight:700;line-height:1.2">' + h(so) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.3">' + nhan + '</div></div>'; };
      html += '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' + oP(+p0.dan ? String(p0.con_nam).replace('.', ',') : p0.con_nam + '/' + p0.ngay_nam, +p0.dan ? 'ngày phép đang có' : 'ngày còn trong năm', +p0.con_nam > 0 ? '#ecfdf3' : '#fef3f2') +
        (p0.con_thang != null ? oP(p0.con_thang, 'ngày còn tháng này', +p0.con_thang > 0 ? '#f8fafc' : '#fef3f2') : '') + oP(p0.cho_duyet || 0, 'ngày chờ duyệt', +p0.cho_duyet ? '#fffaeb' : '#f8fafc') + '</div>';
      var het = +p0.con_nam <= 0 ? 'nam' : (p0.con_thang != null && +p0.con_thang <= 0 ? 'thang' : '');
      if (het) html += '<div style="font-size:13px;color:#b42318;margin-top:6px">' + (het === 'nam' ? (+p0.thu_viec ? 'Đang thử việc nên chưa dùng được loại nghỉ này. ' : +p0.dan ? 'Đã dùng hết số ngày phép đang có. ' : 'Đã hết phép năm của loại nghỉ này. ') : 'Đã dùng hết mức tối đa tháng này của loại nghỉ này. ') +
        (+p0[het === 'nam' ? 'chan_nam' : 'chan_thang'] ? (+p0.dan && !+p0.thu_viec ? 'Nghỉ trong tháng này thì chọn loại nghỉ khác.' : 'Chọn loại nghỉ khác.') : 'Vẫn gửi được; người phụ trách xem số còn rồi quyết khi duyệt.') + '</div>';
    }
    if (!st.lich) {
      html += lab('Ngày nghỉ') + '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-ycngay="tu_ngay" style="flex:1;min-height:48px">' + h(st.tu_ngay ? 'Từ ' + ccDm(st.tu_ngay) : 'Từ ngày') + '</button>' +
        '<button type="button" class="btn gh" data-ycngay="den_ngay" style="flex:1;min-height:48px">' + h(st.den_ngay ? 'Đến ' + ccDm(st.den_ngay) : 'Đến ngày') + '</button></div>';
    }
  }
  if (st.loai === 'di_muon' || st.loai === 've_som') {
    html += lab(st.loai === 'di_muon' ? 'Muộn bao lâu' : 'Về sớm bao lâu') + ccHang(YC_PHUT.map(function (p) { return ccNutChip('data-ycphut="' + p + '"', p < 60 ? p + ' phút' : (p / 60) + ' giờ', null, +st.so_phut === p, '#0d9488'); }).join(''));
  }
  if (st.loai === 'doi_ca' || st.loai === 'lam_thay') {
    var nv = (ycDong && ycDong.nguoi) || [], chon = nv.filter(function (n) { return n.nhan_vien === st.nguoi_nhan; })[0];
    html += lab(st.loai === 'doi_ca' ? 'Đổi với ai' : 'Ai làm thay') +
      '<button type="button" class="btn gh" data-ycnguoi="1" style="min-height:48px;justify-content:space-between;display:flex;flex-direction:row;align-items:center;padding:0 14px"><span>' + h(chon ? chon.ho_ten : 'Chọn người') + '</span><span>›</span></button>';
    if (st.loai === 'doi_ca' && chon) {
      var ca = chon.ca || [];
      html += lab('Ca của ' + chon.ho_ten) + (ca.length ? ca.map(function (c) {
        var d = st.lich_ca_doi === c.ma;
        return '<button type="button" class="btn gh" data-yccadoi="' + h(c.ma) + '" style="margin:0 0 6px;min-height:48px;text-align:left;padding:0 14px;' + (d ? 'border:2px solid #0d9488;' : '') + '">' + h(c.ten_ngay + ' · ' + c.ten_ca + ' ' + c.gio) + '</button>';
      }).join('') : '<div style="font-size:14px;color:var(--ui-text-2,#475467)">Người này chưa có ca nào trong 14 ngày tới để đổi.</div>');
    }
    html += '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">Người kia bấm Đồng ý trước, rồi yêu cầu mới tới quản lý.</div>';
  }
  if (st.loai === 'bo_sung') {
    if (!st.lich) html += lab('Ngày') + '<button type="button" class="btn gh" data-ycngay="tu_ngay" style="min-height:48px">' + h(st.tu_ngay ? ccDm(st.tu_ngay) : 'Chọn ngày') + '</button>';
    html += lab('Giờ đề nghị ghi') + '<div style="display:flex;flex-direction:row;gap:8px">' +
      '<label style="flex:1"><span style="font-size:13px;color:var(--ui-text-2,#475467)">Giờ vào</span><input class="nt" type="time" data-ycgio="gio_vao" value="' + h(st.gio_vao || '') + '" style="height:48px"></label>' +
      '<label style="flex:1"><span style="font-size:13px;color:var(--ui-text-2,#475467)">Giờ ra</span><input class="nt" type="time" data-ycgio="gio_ra" value="' + h(st.gio_ra || '') + '" style="height:48px"></label></div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px">Chỉ ghi giờ bị quên. Quản lý duyệt thì giờ này dùng để tính công.</div>';
  }
  html += lab('Lý do') + '<textarea class="nt" id="yc_ly_do" rows="3" placeholder="Ví dụ: đưa con đi khám">' + h(st.ly_do || '') + '</textarea></div><div style="height:20px"></div>';
  var khoa = ycKhoaGui(st, kq);
  var k = frame(YC_TEN[st.loai], html, { footer: '<button type="button" class="btn" data-ycgui="1" style="min-height:48px"' + (khoa ? ' disabled aria-disabled="true" title="' + h(khoa) + '"' : '') + '>Gửi quản lý duyệt</button>' });
  var o = k.querySelector('#yc_ly_do');
  if (o) o.oninput = function () { ycTay.ly_do = o.value; };
  Array.prototype.forEach.call(k.querySelectorAll('[data-ycgio]'), function (g) { g.oninput = g.onchange = function () { ycTay[g.getAttribute('data-ycgio')] = g.value; }; });
  ccGanBam(k, ycBam);
}

async function ycBam(e) {
  var t, st = ycTay;
  var o = document.querySelector('#yc_ly_do'); if (o) st.ly_do = o.value;
  if ((t = e.target.closest('[data-ycln]'))) { st.loai_nghi = t.getAttribute('data-ycln'); ycVe(); return; }
  if ((t = e.target.closest('[data-ycphut]'))) { st.so_phut = +t.getAttribute('data-ycphut'); ycVe(); return; }
  if ((t = e.target.closest('[data-yccadoi]'))) { st.lich_ca_doi = t.getAttribute('data-yccadoi'); ycVe(); return; }
  if ((t = e.target.closest('[data-ycngay]'))) {
    var o2 = t.getAttribute('data-ycngay'), v = await hoiNgay(st[o2] || (llvKq || {}).hom_nay || '', o2 === 'den_ngay' ? 'Đến ngày' : 'Từ ngày');
    if (v) { st[o2] = v; if (o2 === 'tu_ngay' && (!st.den_ngay || st.den_ngay < v)) st.den_ngay = v; }
    ycVe(); return;
  }
  if (e.target.closest('[data-ycnguoi]')) {
    var nv = (ycDong && ycDong.nguoi) || [];
    if (!nv.length) { toast('Bộ phận chưa có người nào khác trên app.', 3500); return; }
    sheet(st.loai === 'doi_ca' ? 'Đổi ca với' : 'Người làm thay', nv.map(function (n) {
      return { value: n.nhan_vien, label: n.ho_ten, phu: n.ban ? n.ban : (n.ca && n.ca.length ? n.ca.length + ' ca trong 14 ngày tới' : 'Chưa có ca trong 14 ngày tới') };
    }), st.nguoi_nhan || '', function (it) { st.nguoi_nhan = it.value; st.lich_ca_doi = ''; ycVe(); }, nv.length > 7);
    return;
  }
  if (e.target.closest('[data-ycgui]')) {
    var khoa = ycKhoaGui(st, llvKq);
    if (khoa) { toast(khoa, 6000); return; }
    var thieu = ycThieu(st);
    if (thieu) { toast(thieu, 3500); return; }
    try {
      var gui = await api('vagabond.yeu_cau_ns.gui', { loai: st.loai, du_lieu: JSON.stringify(ycGoi(st)) });
      toast((gui || {}).tt === 'Đã duyệt' ? 'Đã duyệt ngay, không cần chờ quản lý.' : 'Đã gửi, chờ ' + (st.loai === 'doi_ca' || st.loai === 'lam_thay' ? 'người kia đồng ý.' : 'quản lý duyệt.'), 3500);
      ycTay = null; ycDong = null; llvS.nguon = 'yc'; llvS.tt = '';
      go(scrLlv, true);
    } catch (er) { toast(errMsg(er), 6000); }
  }
}

/* ==================== v787 Pháp ngữ hôm nay (lúc đầu tên Câu cho hôm nay), lời chào, Thở 3 nhịp (anh Việt 11/12/2026) ====================

Anh Việt: "dưới ô Vào ca có thêm shuffle những ngạn ngữ về giá trị của lao động, giá trị của chánh
niệm trong đời sống, ý nghĩa của cuộc sống thông qua các tác phẩm kinh điển của phương Đông lẫn
phương Tây". Anh chọn làm thêm lời chào theo tên và Thở 3 nhịp. Câu chỉ lấy khi tra được tác phẩm
và chương; lời Việt là bản dịch ý của app từ nguyên tác đã hết bản quyền. Mỗi câu kèm một dòng
"Ý cho ca hôm nay" nói gọn câu đó áp vào việc ở tiệm. Không ghi gì lên máy chủ. */
var CC_CAU = [
  { c: 'Ta trở nên công chính nhờ làm việc công chính, điều độ nhờ làm việc điều độ, can đảm nhờ làm việc can đảm.', tg: 'Aristotle', tp: 'Đạo đức học Nicomachus, quyển II, chương 1', y: 'Tay nghề là điều mình lặp lại mỗi ca, không phải điều mình định làm.' },
  { c: 'Niềm vui trong công việc làm cho công việc thêm hoàn hảo.', tg: 'Aristotle', tp: 'Đạo đức học Nicomachus, quyển X, chương 5', y: 'Tìm một việc trong ca mà mình thích làm, rồi làm nó thật đẹp.' },
  { c: 'Việc được làm nhiều hơn, tốt hơn và dễ hơn khi mỗi người làm một việc hợp với mình, vào đúng lúc.', tg: 'Plato', tp: 'Cộng hoà, quyển II (370c)', y: 'Mỗi người giữ chắc phần việc của mình thì cả ca chạy trơn tru.' },
  { c: 'Khởi đầu là phần quan trọng nhất của mọi công việc.', tg: 'Plato', tp: 'Cộng hoà, quyển II (377a)', y: 'Mười phút đầu ca chuẩn bị kỹ thì cả ca nhẹ nhàng.' },
  { c: 'Người đầu bếp giỏi mỗi năm thay dao một lần vì cắt; người thường mỗi tháng thay dao một lần vì chặt. Dao của tôi dùng mười chín năm mà lưỡi vẫn như mới mài.', tg: 'Trang Tử', tp: 'Nam Hoa Kinh, thiên Dưỡng sinh chủ (chuyện Bào Đinh)', y: 'Làm thuận theo thớ của việc thì sức bỏ ra ít mà việc lại khéo.' },
  { c: 'Người thợ muốn làm tốt việc, trước hết phải mài sắc đồ nghề.', tg: 'Khổng Tử', tp: 'Luận ngữ, thiên Vệ Linh Công', y: 'Đầu ca kiểm cân, lò, dao, máy in trước khi khách tới.' },
  { c: 'Học mà thường đem ra tập, chẳng vui lắm sao?', tg: 'Khổng Tử', tp: 'Luận ngữ, thiên Học nhi', y: 'Điều mới học hôm qua, hôm nay làm lại một lần cho nhớ tay.' },
  { c: 'Biết thì nói là biết, không biết thì nói là không biết, thế mới là biết.', tg: 'Khổng Tử', tp: 'Luận ngữ, thiên Vi chính', y: 'Chưa chắc thì hỏi lại, đừng đoán, nhất là với đơn của khách.' },
  { c: 'Cây ôm không xuể mọc từ mầm nhỏ; đài chín tầng dựng từ sọt đất; đi nghìn dặm bắt đầu từ một bước chân.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 64', y: 'Ca dài cũng chỉ là từng việc nhỏ nối nhau. Bắt đầu việc đầu tiên.' },
  { c: 'Thận trọng lúc cuối như lúc đầu thì không hỏng việc.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 64', y: 'Dọn dẹp cuối ca kỹ như chuẩn bị đầu ca.' },
  { c: 'Việc khó trong thiên hạ ắt khởi từ chỗ dễ; việc lớn trong thiên hạ ắt khởi từ chỗ nhỏ.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 63', y: 'Làm thật kỹ từng việc nhỏ, việc lớn tự thành.' },
  { c: 'Biết người là trí, biết mình là sáng. Thắng người là có sức, thắng mình mới là mạnh.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 33', y: 'Biết lúc mình mệt để nghỉ một nhịp, rồi quay lại làm cho đúng.' },
  { c: 'Thiện cao nhất giống như nước. Nước làm lợi cho muôn vật mà không tranh.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 8', y: 'Đỡ đồng đội một tay mà không cần ai ghi công.' },
  { c: 'Trị nước lớn như nấu cá nhỏ.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 60', y: 'Việc tinh tế cần tay nhẹ: đừng lật đi lật lại, đừng vội.' },
  { c: 'Nhón gót thì không đứng vững; dạng chân thì không đi xa.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 24', y: 'Giờ cao điểm cũng giữ nhịp đều, vội quá dễ đổ bánh.' },
  { c: 'Ý dẫn đầu mọi việc, ý làm chủ, ý tạo nên tất cả.', tg: 'Kinh Pháp Cú', tp: 'phẩm Song yếu, câu 1', y: 'Tâm thế lúc bấm Vào ca quyết định chất lượng cả ca.' },
  { c: 'Thắng nghìn quân nơi chiến trường không bằng tự thắng mình; tự thắng mình mới là chiến thắng cao nhất.', tg: 'Kinh Pháp Cú', tp: 'phẩm Nghìn, câu 103', y: 'Giữ bình tĩnh trước một vị khách khó là một chiến thắng thật.' },
  { c: 'Đừng nhìn lỗi người, việc người làm hay chưa làm; hãy nhìn lại mình, việc mình làm hay chưa làm.', tg: 'Kinh Pháp Cú', tp: 'phẩm Hoa, câu 50', y: 'Trước khi nhắc ai, kiểm lại phần việc của mình đã xong chưa.' },
  { c: 'Buổi sáng, khi còn uể oải chưa muốn dậy, hãy nhớ: ta dậy để làm công việc của một con người.', tg: 'Marcus Aurelius', tp: 'Suy tưởng, quyển V, mục 1', y: 'Mình tới đây để làm ra thứ khiến người khác vui. Đó là việc đáng dậy sớm.' },
  { c: 'Điều làm con người phiền muộn không phải là sự việc, mà là cách họ nghĩ về sự việc.', tg: 'Epictetus', tp: 'Cẩm nang, mục 5', y: 'Ca đông không phải ca khổ. Đổi cách nhìn, sức sẽ khác.' },
  { c: 'Có những điều tuỳ thuộc ta, có những điều không tuỳ thuộc ta.', tg: 'Epictetus', tp: 'Cẩm nang, mục 1', y: 'Khách đông hay vắng không tuỳ mình; nụ cười và chiếc bánh đẹp thì tuỳ mình.' },
  { c: 'Hãy giữ chặt từng giờ. Nắm lấy việc hôm nay, bạn sẽ bớt phải trông vào ngày mai.', tg: 'Seneca', tp: 'Thư gửi Lucilius, thư 1', y: 'Việc làm được trong ca này thì đừng để dành cho ca sau.' },
  { c: 'Vận may làm chủ một nửa việc ta làm, nhưng nửa kia, hoặc gần như thế, vận may để lại cho ta tự lo.', tg: 'Machiavelli', tp: 'Quân vương, chương 25', y: 'Mưa, kẹt xe, đơn gấp là vận; chuẩn bị sẵn là phần của mình.' },
  { c: 'Phải vun trồng khu vườn của chúng ta.', tg: 'Voltaire', tp: 'Candide, chương 30', y: 'Chăm kỹ góc việc của mình hôm nay, tiệm sẽ đẹp lên từ đó.' },
  { c: 'Không ai tắm hai lần trên cùng một dòng sông.', tg: 'Heraclitus', tp: 'theo Plato, Cratylus (402a)', y: 'Bột hôm nay khác bột hôm qua. Nhìn kỹ rồi hãy làm, đừng làm theo quán tính.' },
  { c: 'Nếu một ngày mới, thì ngày ngày mới, lại thêm ngày mới.', tg: 'Đại học', tp: 'lời khắc trên chậu tắm vua Thang, truyện chương 2', y: 'Hôm nay làm tốt hơn hôm qua một điều nhỏ là đủ.' },
  { c: 'Việc gì tay ngươi làm được, hãy làm hết sức mình.', tg: 'Kinh Thánh', tp: 'sách Giảng viên, chương 9, câu 10', y: 'Hết sức với việc đang trong tay, việc sau tính sau.' },
  { c: 'Có công mài sắt, có ngày nên kim.', tg: 'Tục ngữ Việt Nam', tp: '', y: 'Đường kem chưa đẹp hôm nay sẽ đẹp sau trăm lần làm.' },
  { c: 'Một cây làm chẳng nên non, ba cây chụm lại nên hòn núi cao.', tg: 'Ca dao Việt Nam', tp: '', y: 'Bếp, quầy, giao hàng là một đội. Hỏi nhau một câu trước khi tự xoay.' },
  { c: 'Ăn quả nhớ kẻ trồng cây.', tg: 'Tục ngữ Việt Nam', tp: '', y: 'Cảm ơn người ca trước đã chuẩn bị sẵn, rồi để lại chỗ gọn cho ca sau.' },
  { c: 'Thở vào, tôi biết tôi đang thở vào. Thở ra, tôi biết tôi đang thở ra.', tg: 'Kinh Quán niệm hơi thở', tp: 'Trung Bộ kinh 118, bài thở đầu tiên ở Làng Mai', y: 'Trước khi bấm Vào ca, thở ba hơi như vậy rồi hãy bắt đầu.' },
  { c: 'Thở vào tâm tĩnh lặng, thở ra miệng mỉm cười. An trú trong hiện tại, giây phút đẹp tuyệt vời.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'bài kệ thở Làng Mai', y: 'Mỉm cười với vị khách đầu tiên của ca.' },
  { c: 'Rửa bát để mà rửa bát.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'Phép lạ của sự tỉnh thức', y: 'Lúc rửa khay chỉ rửa khay, lúc bắt kem chỉ bắt kem. Việc nhẹ hơn mà đẹp hơn.' },
  { c: 'An lạc từng bước chân.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'tên sách', y: 'Đi từ bếp ra quầy cũng có thể đi thong thả, không cần chạy.' },
  { c: 'Mình đang có mặt đây cho bạn.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'phỏng theo câu thương yêu thứ nhất', y: 'Khi khách hay đồng đội cần, cất điện thoại, nhìn và nghe cho trọn.' },
  { c: 'Hiểu là nền tảng của thương.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'Hiểu và thương', y: 'Trước khi trách một đồng đội, hỏi xem hôm nay bạn ấy thế nào.' },
  { c: 'Lấy không giận thắng giận, lấy thiện thắng không thiện.', tg: 'Kinh Pháp Cú', tp: 'phẩm Phẫn nộ, câu 223', y: 'Gặp vị khách khó, giữ giọng nhẹ. Nhẹ nhàng thường thắng.' },
  { c: 'Như ong đến với hoa, không hại màu và hương, chỉ lấy mật rồi đi.', tg: 'Kinh Pháp Cú', tp: 'phẩm Hoa, câu 49', y: 'Dùng nguyên liệu vừa đủ, làm xong thì để chỗ mình gọn như lúc tới.' },
  { c: 'Từng giọt nước rơi, bình đầy dần; người trí gom điều lành từng chút một.', tg: 'Kinh Pháp Cú', tp: 'phẩm Ác, câu 122', y: 'Mỗi ca thêm một điều tốt nhỏ, lâu dần thành tay nghề.' },
  { c: 'Hương hoa không bay ngược gió, nhưng hương người hiền bay khắp mọi phương.', tg: 'Kinh Pháp Cú', tp: 'phẩm Hoa, câu 54', y: 'Sự tử tế của mình đi xa hơn mình nghĩ.' },
  { c: 'Người dẫn nước dẫn nước, thợ làm tên uốn tên, thợ mộc uốn gỗ, người trí điều phục chính mình.', tg: 'Kinh Pháp Cú', tp: 'phẩm Hiền trí, câu 80', y: 'Uốn bột, uốn kem, và uốn cả tính nóng vội của mình.' },
  { c: 'Nguyện cho mọi loài được an vui.', tg: 'Kinh Từ bi', tp: 'Kinh Tập 1.8, Làng Mai tụng hằng ngày', y: 'Mỗi chiếc bánh làm ra là một lời chúc an vui gửi người nhận.' },
  { c: 'Chớ bảo xuân tàn hoa rụng hết, đêm qua sân trước một cành mai.', tg: 'Thiền sư Mãn Giác', tp: 'bài Cáo tật thị chúng (thời Lý)', y: 'Hôm qua có chưa ổn thì sáng nay vẫn có điều mới nở.' },
  { c: 'Ngày ngày là ngày tốt.', tg: 'Thiền sư Vân Môn', tp: 'Bích Nham Lục, tắc 6', y: 'Hôm nay là một ngày tốt để làm bánh.' },
  { c: 'Thần thông và diệu dụng: gánh nước và bổ củi.', tg: 'Cư sĩ Bàng Uẩn', tp: 'Cảnh Đức Truyền Đăng Lục, quyển 8', y: 'Điều kỳ diệu nằm trong việc thường ngày: cân bột, lau bàn.' },
  { c: 'Trước khi ngộ: bổ củi, gánh nước. Sau khi ngộ: bổ củi, gánh nước.', tg: 'Lời thiền', tp: 'truyền khẩu nhà Thiền', y: 'Việc vẫn vậy, chỉ cách mình có mặt trong việc là khác.' },
  { c: 'Biết không bằng thích, thích không bằng vui với nó.', tg: 'Khổng Tử', tp: 'Luận ngữ, thiên Ung dã', y: 'Tìm niềm vui trong việc, việc sẽ giỏi lên.' },
  { c: 'Ba người cùng đi, ắt có người là thầy ta.', tg: 'Khổng Tử', tp: 'Luận ngữ, thiên Thuật nhi', y: 'Hôm nay học một điều từ người làm cùng ca.' },
  { c: 'Điều mình không muốn, đừng làm cho người.', tg: 'Khổng Tử', tp: 'Luận ngữ, thiên 12', y: 'Mình thích được đón thế nào thì đón khách như thế.' },
  { c: 'Bậc thánh không tích trữ; càng vì người, mình càng có.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 81', y: 'Chỉ việc cho bạn mới, mình cũng giỏi thêm.' },
  { c: 'Xanh lấy từ chàm mà xanh hơn chàm.', tg: 'Tuân Tử', tp: 'thiên Khuyến học', y: 'Học kỹ từ người đi trước, rồi làm tốt hơn nữa.' },
  { c: 'Không góp từng bước nhỏ thì không tới nghìn dặm; không gom dòng suối nhỏ thì không thành sông biển.', tg: 'Tuân Tử', tp: 'thiên Khuyến học', y: 'Một ca làm kỹ là một bước nhỏ của nghề.' },
  { c: 'Điều không có ích cho tổ ong thì cũng không có ích cho con ong.', tg: 'Marcus Aurelius', tp: 'Suy tưởng, quyển VI, mục 54', y: 'Việc giúp cả tiệm chạy tốt cũng là việc tốt cho chính mình.' },
  { c: 'Hãy nhìn vào bên trong. Bên trong là mạch nguồn của điều tốt, luôn vọt lên nếu ta chịu đào.', tg: 'Marcus Aurelius', tp: 'Suy tưởng, quyển VII, mục 59', y: 'Ca nào cũng có thể bắt đầu bằng một điều tốt từ chính mình.' },
  { c: 'Đừng bàn thêm người tốt phải thế nào. Hãy là người như thế.', tg: 'Marcus Aurelius', tp: 'Suy tưởng, quyển X, mục 16', y: 'Làm ngay một việc tử tế, không cần nói trước.' },
  { c: 'Ở mỗi việc, hãy tự hỏi: điều này có cần không?', tg: 'Marcus Aurelius', tp: 'Suy tưởng, quyển IV, mục 24', y: 'Bớt một thao tác thừa, ca sẽ nhẹ hơn.' },
  { c: 'Hãy giữ mình giản dị, tốt lành, trong sạch, nghiêm trang mà không màu mè.', tg: 'Marcus Aurelius', tp: 'Suy tưởng, quyển VI, mục 30', y: 'Đồng phục gọn, quầy sạch, lời nói giản dị.' },
  { c: 'Trước hết hãy nói với mình bạn muốn là người thế nào, rồi làm điều cần làm.', tg: 'Epictetus', tp: 'Đàm luận, quyển III, chương 23', y: 'Chọn một chữ cho ca hôm nay: chu đáo, nhanh nhẹn, hay vui vẻ.' },
  { c: 'Không điều gì lớn lao thành tựu tức thì, ngay cả chùm nho hay trái sung.', tg: 'Epictetus', tp: 'Đàm luận, quyển I, chương 15', y: 'Tay nghề chín dần như trái cây, đừng sốt ruột.' },
  { c: 'Muốn tiến bộ thì bằng lòng để người ta thấy mình còn chưa biết.', tg: 'Epictetus', tp: 'Cẩm nang, mục 13', y: 'Hỏi lại khi chưa rõ không có gì phải ngại.' },
  { c: 'Ở đâu có một con người, ở đó có dịp làm điều tử tế.', tg: 'Seneca', tp: 'Về đời sống hạnh phúc, chương 24', y: 'Mỗi vị khách là một dịp làm điều tử tế.' },
  { c: 'Khi dạy, chúng ta học.', tg: 'Seneca', tp: 'Thư gửi Lucilius, thư 7', y: 'Chỉ cho bạn mới một việc, mình cũng hiểu việc đó sâu hơn.' },
  { c: 'Hãy bắt đầu sống ngay, và coi mỗi ngày là một đời trọn vẹn.', tg: 'Seneca', tp: 'Thư gửi Lucilius, thư 101', y: 'Hôm nay trọn vẹn với hôm nay.' },
  { c: 'Thực hành quý hơn lý thuyết.', tg: 'Musonius Rufus', tp: 'Bài giảng 5', y: 'Làm thử một lần hơn nghe giảng mười lần.' },
  { c: 'Hạnh phúc là dòng chảy êm của đời sống.', tg: 'Zeno xứ Citium', tp: 'theo Diogenes Laertius, quyển VII', y: 'Giữ nhịp đều, ca sẽ trôi êm.' },
  { c: 'Trí óc không phải cái bình để rót đầy, mà là ngọn lửa cần được thắp.', tg: 'Plutarch', tp: 'Về cách lắng nghe', y: 'Mỗi ca học một điều mới cho ngọn lửa nghề.' },
  { c: 'Tính cách là số phận của mỗi người.', tg: 'Heraclitus', tp: 'mảnh B119', y: 'Thói quen tốt mỗi ca làm nên con người mình.' },
  { c: 'Dấu hiệu rõ nhất của sự khôn ngoan là luôn vui vẻ.', tg: 'Montaigne', tp: 'Tiểu luận, quyển I, chương 26', y: 'Vui vẻ cũng là một phần tay nghề.' },
  { c: 'Phải mang hỗn mang trong mình mới sinh ra được một ngôi sao biết nhảy múa.', tg: 'Nietzsche', tp: 'Zarathustra đã nói như thế, Lời tựa, mục 5', y: 'Giờ cao điểm bận rộn vẫn làm ra được chiếc bánh đẹp.' },
  { c: 'Hãy trở thành con người mà bạn vốn là.', tg: 'Nietzsche', tp: 'Khoa học vui vẻ, mục 270', y: 'Mang nét riêng của mình vào từng chiếc bánh.' },
  { c: 'Yêu lấy định mệnh của mình.', tg: 'Nietzsche', tp: 'Khoa học vui vẻ, mục 276', y: 'Ca được xếp hôm nay, hãy làm cho nó thành một ca hay.' },
  { c: 'Ai có một lý do để sống thì chịu được gần như mọi cách sống.', tg: 'Nietzsche', tp: 'Hoàng hôn của những thần tượng, châm ngôn 12', y: 'Biết vì sao mình làm thì ca dài cũng nhẹ.' },
  { c: 'Chỉ có trái tim mới nhìn thấy rõ. Điều cốt yếu thì mắt thường không thấy.', tg: 'Antoine de Saint-Exupéry', tp: 'Hoàng tử bé, chương 21', y: 'Khách nhớ sự chu đáo hơn là món đắt tiền.' },
  { c: 'Chính thời gian bạn dành cho bông hồng làm bông hồng của bạn quan trọng.', tg: 'Antoine de Saint-Exupéry', tp: 'Hoàng tử bé, chương 21', y: 'Chăm kỹ một việc nhỏ thì việc đó thành của mình.' },
  { c: 'Hoàn hảo không phải khi chẳng còn gì để thêm, mà khi chẳng còn gì để bớt.', tg: 'Antoine de Saint-Exupéry', tp: 'Cõi người ta, chương 3', y: 'Trang trí bánh vừa đủ là đẹp nhất.' },
  { c: 'Làm người là cảm thấy mình góp một viên đá vào việc dựng nên thế giới.', tg: 'Antoine de Saint-Exupéry', tp: 'Cõi người ta, chương 2', y: 'Mỗi việc nhỏ ở tiệm là một viên đá như thế.' },
  { c: 'Phải chịu được vài con sâu nếu muốn làm quen với những cánh bướm.', tg: 'Antoine de Saint-Exupéry', tp: 'Hoàng tử bé, chương 9', y: 'Nghe góp ý xong, tay nghề sẽ đẹp như cánh bướm.' },
  { c: 'Không phải nhát búa, mà là điệu múa của nước làm viên sỏi tròn đẹp.', tg: 'Rabindranath Tagore', tp: 'Những con chim bay lạc, bài 126', y: 'Nhẹ nhàng mà đều đặn thì việc thành.' },
  { c: 'Niềm tin là con chim cảm thấy ánh sáng và cất tiếng hót khi bình minh còn tối.', tg: 'Rabindranath Tagore', tp: 'Đom đóm', y: 'Mở ca bằng một nụ cười, kể cả khi trời còn chưa sáng.' },
  { c: 'Công việc là tình yêu hiện ra thành hình.', tg: 'Kahlil Gibran', tp: 'Nhà tiên tri, Về công việc', y: 'Chiếc bánh là tình yêu mà khách nhìn thấy được.' },
  { c: 'Hãy dệt tấm vải bằng những sợi chỉ rút ra từ trái tim mình.', tg: 'Kahlil Gibran', tp: 'Nhà tiên tri, Về công việc', y: 'Làm bánh bằng cả tấm lòng.' },
  { c: 'Khi cho của cải, bạn cho chẳng bao nhiêu. Khi cho chính mình, đó mới thật là cho.', tg: 'Kahlil Gibran', tp: 'Nhà tiên tri, Về cho đi', y: 'Một lời hỏi han chân thành là món quà.' },
  { c: 'Hãy là cầu vồng trong đám mây của ai đó.', tg: 'Maya Angelou', tp: 'Thư gửi con gái tôi', y: 'Một câu cảm ơn có thể làm sáng ca của đồng đội.' },
  { c: 'Làm hết sức mình cho tới khi biết hơn. Khi biết hơn, hãy làm tốt hơn.', tg: 'Maya Angelou', tp: 'lời bà nói trong các buổi trò chuyện', y: 'Hôm qua làm vậy là hết sức rồi; hôm nay biết thêm thì làm tốt hơn.' },
  { c: 'Chú ý là khởi đầu của lòng thành kính.', tg: 'Mary Oliver', tp: 'tập tiểu luận Upstream', y: 'Chăm chú vào chiếc bánh là cách mình trân trọng người nhận.' },
  { c: 'Tôi vào rừng vì muốn sống có chủ ý.', tg: 'Henry David Thoreau', tp: 'Walden, chương 2', y: 'Vào ca có chủ ý: biết mình sẽ làm gì trước.' },
  { c: 'Hãy theo nhịp của tự nhiên: bí quyết của nó là kiên nhẫn.', tg: 'Ralph Waldo Emerson', tp: 'tiểu luận Giáo dục', y: 'Bột nở theo nhịp của nó, đừng giục.' },
  { c: 'Hãy khắc vào tim rằng mỗi ngày là ngày đẹp nhất trong năm.', tg: 'Ralph Waldo Emerson', tp: 'tiểu luận Công việc và ngày', y: 'Hôm nay là ngày đẹp nhất để làm bánh.' },
  { c: 'Tôi biết suy nghĩ. Tôi biết chờ đợi. Tôi biết nhịn ăn.', tg: 'Hermann Hesse', tp: 'Siddhartha, phần một', y: 'Kiên nhẫn chờ bột nở cũng là một tài.' },
  { c: 'Hãy để vẻ đẹp của điều ta yêu là điều ta làm.', tg: 'Rumi', tp: 'theo bản dịch Coleman Barks', y: 'Yêu bánh thì làm bánh cho đẹp.' },
  { c: 'Lời nói chẳng mất tiền mua, lựa lời mà nói cho vừa lòng nhau.', tg: 'Ca dao Việt Nam', tp: '', y: 'Chọn lời nhẹ nhàng với khách và với nhau.' },
  { c: 'Đi một ngày đàng, học một sàng khôn.', tg: 'Tục ngữ Việt Nam', tp: '', y: 'Mỗi ca là một ngày đàng: học thêm một điều.' },
  { c: 'Học thầy không tày học bạn.', tg: 'Tục ngữ Việt Nam', tp: '', y: 'Hỏi bạn cùng ca một mẹo hay của bạn ấy.' },
  { c: 'Thương người như thể thương thân.', tg: 'Tục ngữ Việt Nam', tp: '', y: 'Đỡ một tay cho người đang bận nhất ca.' },
  { c: 'Bột cần thời gian để nở. Tay nghề cũng vậy.', tg: 'Vagabond tự viết', tp: '', y: 'Chưa làm được thì kiên nhẫn với mình thêm vài ca.' },
  { c: 'Lò đã nóng, tay đã sạch, lòng đã sẵn sàng.', tg: 'Vagabond tự viết', tp: '', y: 'Kiểm ba thứ đó rồi hãy bắt đầu.' },
  { c: 'Một chiếc bánh đẹp bắt đầu từ một chiếc bàn sạch.', tg: 'Vagabond tự viết', tp: '', y: 'Lau bàn trước, rồi mới bày nguyên liệu.' },
  { c: 'Chậm một nhịp, đẹp thêm một phần.', tg: 'Vagabond tự viết', tp: '', y: 'Giờ cao điểm càng cần một hơi thở trước khi làm.' },
  { c: 'Hỏi một câu, đỡ mười lần sửa.', tg: 'Vagabond tự viết', tp: '', y: 'Đơn nào chưa rõ thì hỏi lại trước khi làm.' },
  { c: 'Người nhận bánh không thấy bếp, nhưng cảm được lòng người làm.', tg: 'Vagabond tự viết', tp: '', y: 'Làm như khách đang đứng nhìn mình làm.' }
]

/* v787 (anh Việt 11/12 20:58): màn Ra ca cũng có Pháp ngữ, nhưng là bộ riêng về nghỉ ngơi, thiền, tĩnh lặng
   (có Quy Sơn Cảnh Sách). Dòng ý đổi thành "Ý cho lúc nghỉ". Cùng nguyên tắc nguồn như CC_CAU.
   v873 (anh Việt 16/12): nhân viên mới sợ câu "sáng còn chiều mất". Bỏ mọi câu tiêu cực (chết, vô thường kiểu doạ,
   khổ nặng, trách móc, trận mạc), nâng mỗi bộ lên 100 câu suy ngẫm, chữa lành (Làng Mai, Khắc kỷ, Montaigne,
   Tagore, Gibran, Saint-Exupéry...). Danh sách anh duyệt: tệp phap-ngu-duyet-16-12.md trong project. */
var CC_CAU_RA = [
  { c: 'Gần người hiền như đi trong sương mù: tuy không ướt áo mà lúc nào cũng thấm.', tg: 'Thiền sư Quy Sơn', tp: 'Quy Sơn Cảnh Sách', y: 'Cảm ơn một đồng đội đã làm cùng mình hôm nay.' },
  { c: 'Ở giữa đời vui đạo, hãy cứ tuỳ duyên. Đói thì ăn, mệt thì ngủ.', tg: 'Trần Nhân Tông', tp: 'Cư trần lạc đạo phú, bài kệ cuối', y: 'Về nhà ăn một bữa ngon, ngủ một giấc đủ. Mai làm tiếp.' },
  { c: 'Đói đến thì ăn, mệt đến thì ngủ.', tg: 'Thiền sư Đại Châu Huệ Hải', tp: 'Cảnh Đức Truyền Đăng Lục, quyển 6', y: 'Nghỉ cho thật là nghỉ: cất điện thoại việc, ăn chậm, ngủ sớm.' },
  { c: 'Tuỳ chỗ làm chủ, đứng đâu cũng là chân thật.', tg: 'Thiền sư Lâm Tế', tp: 'Lâm Tế Lục', y: 'Đang ở nhà thì ở trọn với nhà, đừng mang ca làm về theo.' },
  { c: 'Người ta không soi mình ở nước chảy mà soi ở nước lặng.', tg: 'Trang Tử', tp: 'Nam Hoa Kinh, thiên Đức sung phù', y: 'Lặng một chút sau ca mới thấy rõ hôm nay mình làm thế nào.' },
  { c: 'Đạt tới chỗ hư không tột cùng, giữ sự tĩnh lặng cho vững. Trở về cội gọi là tĩnh.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 16', y: 'Ngồi yên một phút trước khi lên xe về.' },
  { c: 'Ai làm được nước đục, để yên lặng mà dần dần trong?', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 15', y: 'Ca hôm nay có rối cũng để đó cho lắng, mai nhìn lại sẽ rõ.' },
  { c: 'Biết đủ thì không nhục, biết dừng thì không nguy, nên được lâu dài.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 44', y: 'Biết dừng đúng giờ để mai còn sức làm tiếp, làm lâu.' },
  { c: 'Biết chỗ dừng rồi mới định, định rồi mới tĩnh, tĩnh rồi mới an, an rồi mới lo được việc, lo được việc rồi mới đạt.', tg: 'Đại học', tp: 'kinh, chương 1', y: 'Dừng việc, lắng lại, rồi mới tính tiếp chuyện ngày mai.' },
  { c: 'Ăn cơm thô, uống nước lã, co tay mà gối đầu, niềm vui cũng ở trong đó.', tg: 'Khổng Tử', tp: 'Luận ngữ, thiên Thuật nhi', y: 'Niềm vui sau ca không cần gì to tát: một bữa cơm, một giấc ngủ.' },
  { c: 'Tu thiền thì trí tuệ sinh, bỏ thiền thì trí tuệ mất.', tg: 'Kinh Pháp Cú', tp: 'phẩm Đạo, câu 282', y: 'Mỗi ngày dành vài phút ngồi yên, đầu óc sẽ sáng hơn cho ca sau.' },
  { c: 'Vui thay ta sống không vướng bận gì.', tg: 'Kinh Pháp Cú', tp: 'phẩm An lạc, câu 200', y: 'Việc chưa xong đã bàn giao rồi, giờ nhẹ lòng mà về.' },
  { c: 'Phải cho tâm trí được thư giãn; nghỉ ngơi rồi, nó sẽ trỗi dậy tốt hơn và sắc bén hơn.', tg: 'Seneca', tp: 'Về sự an tĩnh của tâm hồn, chương 17', y: 'Nghỉ không phải lười. Nghỉ là chuẩn bị cho tay nghề ngày mai.' },
  { c: 'Không đâu con người tìm được chốn ẩn cư yên tĩnh hơn trong chính tâm hồn mình.', tg: 'Marcus Aurelius', tp: 'Suy tưởng, quyển IV, mục 3', y: 'Không cần đi xa để nghỉ. Thở chậm vài nhịp là đã về tới chốn yên.' },
  { c: 'Một nắm tay mà yên tĩnh còn hơn hai nắm tay đầy mà nhọc nhằn, theo đuổi luồng gió.', tg: 'Kinh Thánh', tp: 'sách Giảng viên, chương 4, câu 6', y: 'Làm đủ, nghỉ đủ. Ca sau sẽ đến đúng giờ của nó.' },
  { c: 'Hãy đến nơi thanh vắng mà nghỉ ngơi một chút.', tg: 'Kinh Thánh', tp: 'Phúc âm Mác, chương 6, câu 31', y: 'Tìm một góc yên trên đường về, dù chỉ năm phút.' },
  { c: 'Ăn được ngủ được là tiên, không ăn không ngủ mất tiền thêm lo.', tg: 'Tục ngữ Việt Nam', tp: '', y: 'Giữ sức khoẻ là giữ tay nghề.' },
  { c: 'Phép lạ là được bước đi trên mặt đất.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'Phép lạ của sự tỉnh thức', y: 'Đôi chân đã đứng cả ca, giờ bước đi thong thả về nhà.' },
  { c: 'Có khi niềm vui làm ta mỉm cười, có khi nụ cười mang lại niềm vui.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'Being Peace (An lạc từng bước chân)', y: 'Mệt cũng mỉm cười một cái, thấy nhẹ hơn liền.' },
  { c: 'Sự sống chỉ có mặt trong giây phút hiện tại.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'Giây phút hiện tại, giây phút tuyệt vời', y: 'Ca đã xong. Giờ người bên cạnh là quan trọng nhất.' },
  { c: 'Việc lớn và vẻ vang nhất của ta là sống cho phải lẽ.', tg: 'Montaigne', tp: 'Tiểu luận, quyển III, chương 13', y: 'Sống tử tế một ngày đã là việc lớn. Hôm nay mình đã làm được.' },
  { c: 'Ta sống trên đời khi ta yêu đời.', tg: 'Rabindranath Tagore', tp: 'Những con chim bay lạc, bài 279', y: 'Tối nay làm một điều nhỏ mình yêu.' },
  { c: 'Chú ý. Ngạc nhiên. Kể lại.', tg: 'Mary Oliver', tp: 'bài Chỉ dẫn để sống một đời, tập Red Bird', y: 'Kể người thân nghe một điều đẹp mình thấy hôm nay.' },
  { c: 'Ít nhất mỗi ngày nên nghe một bài hát, đọc một bài thơ hay, ngắm một bức tranh đẹp.', tg: 'Goethe', tp: 'Những năm học nghề của Wilhelm Meister, quyển V, chương 1', y: 'Tối nay chọn một trong ba: một bài hát, một bài thơ, một bức tranh.' },
  { c: 'Giản dị, giản dị, giản dị!', tg: 'Henry David Thoreau', tp: 'Walden, chương 2', y: 'Buổi tối giản dị: cơm, trà, ngủ.' },
  { c: 'Quá khứ đã không còn, tương lai thì chưa tới. Hãy nhìn kỹ sự sống ngay trong hiện tại.', tg: 'Kinh Người biết sống một mình', tp: 'Nhất dạ hiền giả, Trung Bộ kinh 131, Làng Mai tụng', y: 'Ca đã xong, ca mai chưa tới. Bây giờ là thời gian của mình.' },
  { c: 'Đã về, đã tới.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'câu thực tập ở Làng Mai', y: 'Về tới nhà, đứng yên một nhịp, nói thầm "đã về, đã tới".' },
  { c: 'Có bùn mới có sen.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'sách Không bùn không sen', y: 'Ca hôm nay có mệt, có vấp, đó là bùn để mai nở sen.' },
  { c: 'Thở vào, tôi thấy mình là hoa. Thở ra, tôi thấy mình tươi mát.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'bài kệ thở Làng Mai', y: 'Tưới cho mình một chút, như tưới chậu hoa sau ngày nắng.' },
  { c: 'Hãy uống trà chậm rãi, như thể trái đất đang xoay quanh chén trà.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'Phép lạ của sự tỉnh thức', y: 'Tối nay pha một chén trà, uống thật chậm.' },
  { c: 'Hãy bước đi như thể bàn chân đang hôn mặt đất.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'An lạc từng bước chân', y: 'Đi bộ ra xe thật thong thả.' },
  { c: 'Cảm xúc đến rồi đi như mây trên trời lộng gió. Hơi thở có ý thức là chiếc neo.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'Hơi thở nuôi dưỡng, hơi thở trị liệu', y: 'Ca có chuyện bực, thở vài hơi, nó sẽ trôi như mây.' },
  { c: 'Hạnh phúc có mặt khi ta thật sự có mặt.', tg: 'Thiền sư Thích Nhất Hạnh', tp: 'phỏng theo An lạc từng bước chân', y: 'Ăn tối với người thân, có mặt trọn vẹn với họ.' },
  { c: 'Ăn chậm, nhai kỹ, biết ơn người làm ra bữa cơm.', tg: 'Vagabond tự viết', tp: 'phỏng theo Năm lời quán nguyện trước bữa ăn ở Làng Mai', y: 'Bữa tối nay ăn không màn hình.' },
  { c: 'Nghe chuông, buông việc, thở ba hơi, mỉm cười.', tg: 'Vagabond tự viết', tp: 'theo cách nghe chuông ở Làng Mai', y: 'Tháo tạp dề như nghe một tiếng chuông: ca đã xong.' },
  { c: 'Biết đủ là tài sản lớn nhất, tin cậy là người thân tốt nhất.', tg: 'Kinh Pháp Cú', tp: 'phẩm An lạc, câu 204', y: 'Hôm nay mình đã làm đủ. Cảm ơn người đã tin mình.' },
  { c: 'Người an tịnh sống vui, buông cả thắng lẫn thua.', tg: 'Kinh Pháp Cú', tp: 'phẩm An lạc, câu 201', y: 'Ca hôm nay hay hay dở cũng buông xuống, về nghỉ.' },
  { c: 'Như mẹ hiền thương con, hãy mở lòng thương đến muôn loài.', tg: 'Kinh Từ bi', tp: 'Kinh Tập 1.8', y: 'Về nhà, ôm người thân một cái.' },
  { c: 'Uống trà đi.', tg: 'Thiền sư Triệu Châu', tp: 'Triệu Châu Lục', y: 'Không cần nghĩ nhiều. Pha một chén trà.' },
  { c: 'Ao xưa, con ếch nhảy vào, tiếng nước.', tg: 'Matsuo Bashō', tp: 'bài haiku Ao xưa', y: 'Lắng nghe một tiếng động nhỏ trên đường về.' },
  { c: 'Hái cúc dưới giậu đông, thong thả ngắm núi nam.', tg: 'Đào Tiềm', tp: 'Ẩm tửu, bài 5', y: 'Tối nay làm một việc chậm: tưới cây, ngắm trời.' },
  { c: 'Đi tới chỗ nước cùng, ngồi xem mây trời lên.', tg: 'Vương Duy', tp: 'Chung Nam biệt nghiệp', y: 'Việc khó hôm nay để đó, ngồi ngắm mây một chút.' },
  { c: 'Ngẩng đầu nhìn trăng sáng, cúi đầu nhớ quê nhà.', tg: 'Lý Bạch', tp: 'Tĩnh dạ tư', y: 'Gọi điện về nhà một chút tối nay.' },
  { c: 'Trước xóm sau thôn khói chiều lồng, bóng chiều dường có lại dường không.', tg: 'Trần Nhân Tông', tp: 'Thiên Trường vãn vọng', y: 'Nhìn hoàng hôn trên đường về.' },
  { c: 'Côn Sơn suối chảy rì rầm, ta nghe như tiếng đàn cầm bên tai.', tg: 'Nguyễn Trãi', tp: 'Côn Sơn ca', y: 'Nghe tiếng nước, tiếng gió, mở một bài nhạc nhẹ.' },
  { c: 'Không ra khỏi cửa mà biết thiên hạ.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 47', y: 'Ngồi yên ở nhà cũng là một chuyến đi.' },
  { c: 'Bậc chí nhân dùng tâm như tấm gương: không đuổi theo, không đón trước, ứng mà không giữ.', tg: 'Trang Tử', tp: 'Nam Hoa Kinh, thiên Ứng đế vương', y: 'Chuyện ở ca, xong rồi thì để nó đi.' },
  { c: 'Hãy ngắm vẻ đẹp của đời sống. Ngắm các vì sao và thấy mình chạy cùng chúng.', tg: 'Marcus Aurelius', tp: 'Suy tưởng, quyển VII, mục 47', y: 'Tối nay nhìn lên trời một lúc.' },
  { c: 'Rất ít thứ cần cho một đời hạnh phúc; tất cả ở trong bạn, trong cách bạn nghĩ.', tg: 'Marcus Aurelius', tp: 'Suy tưởng, quyển VII, mục 67', y: 'Hạnh phúc tối nay có thể chỉ là một bữa cơm nóng.' },
  { c: 'Người khôn không buồn vì điều mình không có, mà vui với điều mình đang có.', tg: 'Epictetus', tp: 'mảnh trích, theo Stobaeus', y: 'Kể ra ba điều tốt của hôm nay.' },
  { c: 'Chỉ có thời gian là thật sự của ta.', tg: 'Seneca', tp: 'Thư gửi Lucilius, thư 1', y: 'Dành thời gian tối nay cho điều mình thích.' },
  { c: 'Bánh mì và nước mang lại niềm vui lớn nhất cho người đang đói khát.', tg: 'Epicurus', tp: 'Thư gửi Menoeceus', y: 'Niềm vui giản dị: một ổ bánh, một cốc nước, sau ca dài.' },
  { c: 'Trong mọi điều trí tuệ mang lại cho hạnh phúc, lớn nhất là tình bạn.', tg: 'Epicurus', tp: 'Châm ngôn chính, 27', y: 'Rủ đồng đội đi ăn một bữa cuối tuần.' },
  { c: 'Khi nhảy, tôi nhảy; khi ngủ, tôi ngủ.', tg: 'Montaigne', tp: 'Tiểu luận, quyển III, chương 13', y: 'Giờ là giờ nghỉ, nghỉ cho trọn.' },
  { c: 'Hãy giữ cho mình một căn phòng sau cửa hàng, hoàn toàn của riêng mình.', tg: 'Montaigne', tp: 'Tiểu luận, quyển I, chương 39', y: 'Ai cũng cần một góc riêng sau giờ làm.' },
  { c: 'Điều lớn nhất trên đời là biết thuộc về chính mình.', tg: 'Montaigne', tp: 'Tiểu luận, quyển I, chương 39', y: 'Tối nay là thời gian của mình.' },
  { c: 'Những ý tưởng lớn đều nảy ra khi đi bộ.', tg: 'Nietzsche', tp: 'Hoàng hôn của những thần tượng, châm ngôn 34', y: 'Đi bộ một vòng sau ca, đầu óc sẽ nhẹ.' },
  { c: 'Hãy coi mỗi ngày đều xứng đáng có ít nhất một lần nhảy múa.', tg: 'Nietzsche', tp: 'Zarathustra đã nói như thế, phần III', y: 'Về nhà bật một bài nhạc mình thích.' },
  { c: 'Sa mạc đẹp vì nó giấu một cái giếng ở đâu đó.', tg: 'Antoine de Saint-Exupéry', tp: 'Hoàng tử bé, chương 24', y: 'Ngày dài cũng giấu những điều đẹp, nghĩ lại xem.' },
  { c: 'Những vì sao đẹp vì có một bông hoa mà ta không nhìn thấy.', tg: 'Antoine de Saint-Exupéry', tp: 'Hoàng tử bé, chương 26', y: 'Nghĩ tới người mình thương trên đường về.' },
  { c: 'Mây trôi vào đời tôi, không còn mang mưa bão, mà để tô màu cho trời hoàng hôn.', tg: 'Rabindranath Tagore', tp: 'Những con chim bay lạc, bài 292', y: 'Chuyện khó hôm nay rồi sẽ thành màu đẹp của một ngày.' },
  { c: 'Những con chim lạc mùa hè đến bên cửa sổ tôi, hót rồi bay đi.', tg: 'Rabindranath Tagore', tp: 'Những con chim bay lạc, bài 1', y: 'Chuyện trong ca đến rồi đi như tiếng chim bên cửa sổ.' },
  { c: 'Ai thay ta làm việc này? mặt trời lặn hỏi. Ngọn đèn đất đáp: con sẽ làm hết sức.', tg: 'Rabindranath Tagore', tp: 'Những con chim bay lạc, bài 71', y: 'Ca sau đã có người lo. Mình yên tâm về.' },
  { c: 'Đất vui khi được chạm bàn chân trần, gió mong được đùa trên tóc bạn.', tg: 'Kahlil Gibran', tp: 'Nhà tiên tri, Về y phục', y: 'Tháo giày, để chân nghỉ.' },
  { c: 'Tâm hồn bước đi trên mọi nẻo đường.', tg: 'Kahlil Gibran', tp: 'Nhà tiên tri, Về tự biết mình', y: 'Con đường về nhà cũng là một con đường đẹp.' },
  { c: 'Trong vị ngọt của tình bạn, hãy có tiếng cười và niềm vui sẻ chia.', tg: 'Kahlil Gibran', tp: 'Nhà tiên tri, Về tình bạn', y: 'Nhắn cho một người bạn lâu chưa gặp.' },
  { c: 'Hãy nói tôi nghe, bạn định làm gì với một đời hoang dã và quý giá này?', tg: 'Mary Oliver', tp: 'bài Ngày hè', y: 'Tối nay làm một việc khiến mình thấy sống.' },
  { c: 'Bạn không cần phải tốt hoàn hảo.', tg: 'Mary Oliver', tp: 'bài Ngỗng trời', y: 'Hôm nay có chỗ chưa ổn cũng không sao. Mình vẫn đáng được nghỉ.' },
  { c: 'Tôi biết cách chú ý, cách nằm xuống trên cỏ, cách nhàn tản.', tg: 'Mary Oliver', tp: 'bài Ngày hè', y: 'Nằm dài mười phút, không làm gì cả.' },
  { c: 'Hãy kiên nhẫn với những gì chưa có lời giải trong lòng.', tg: 'Rainer Maria Rilke', tp: 'Thư gửi nhà thơ trẻ, thư 4', y: 'Chuyện chưa nghĩ ra thì để mai.' },
  { c: 'Giữa mùa đông, tôi thấy trong mình một mùa hè không gì thắng nổi.', tg: 'Albert Camus', tp: 'Trở về Tipasa', y: 'Mệt mấy cũng còn chỗ ấm trong lòng mình.' },
  { c: 'Đôi khi tôi ngồi nơi ngưỡng cửa từ sáng tới trưa, mơ màng giữa nắng.', tg: 'Henry David Thoreau', tp: 'Walden, chương 4', y: 'Ngày nghỉ, cho phép mình ngồi không.' },
  { c: 'Hãy yên lặng và biết.', tg: 'Kinh Thánh', tp: 'Thi thiên 46, câu 10', y: 'Ngồi yên một phút trước khi ngủ.' },
  { c: 'Đừng lo cho ngày mai; ngày mai sẽ lo cho ngày mai.', tg: 'Kinh Thánh', tp: 'Phúc âm Mátthêu, chương 6, câu 34', y: 'Đơn ngày mai để ca mai lo.' },
  { c: 'Khi cho đi vui vẻ và nhận về biết ơn, ai cũng được phúc.', tg: 'Maya Angelou', tp: 'lời bà thường nói', y: 'Cảm ơn người đã giúp mình hôm nay.' },
  { c: 'Trăng lên, bếp nghỉ, người cũng nghỉ.', tg: 'Vagabond tự viết', tp: '', y: 'Tối nay cho mình nghỉ thật.' },
  { c: 'Một điều nhịn, chín điều lành.', tg: 'Tục ngữ Việt Nam', tp: '', y: 'Chuyện nhỏ trong ca, bỏ qua cho nhẹ lòng.' },
  { c: 'Vui như Tết.', tg: 'Thành ngữ Việt Nam', tp: '', y: 'Tìm một chuyện vui nhỏ để kể ở nhà.' },
  { c: 'Bánh ngon nhờ có lúc để bột nghỉ. Người cũng vậy.', tg: 'Vagabond tự viết', tp: '', y: 'Nghỉ là một công đoạn của nghề, không phải bỏ việc.' },
  { c: 'Mỗi hơi thở là một lần trở về.', tg: 'Vagabond tự viết', tp: 'theo tinh thần thiền ca Làng Mai', y: 'Trên đường về, mỗi lần dừng đèn đỏ là một lần thở.' },
  { c: 'Lò đã tắt, bàn đã sạch, lòng cũng nhẹ.', tg: 'Vagabond tự viết', tp: '', y: 'Ra về với lòng nhẹ như căn bếp vừa dọn.' },
  { c: 'Hôm nay đã có người vui vì chiếc bánh mình làm.', tg: 'Vagabond tự viết', tp: '', y: 'Nghĩ tới một vị khách mỉm cười hôm nay.' },
  { c: 'Tạp dề treo lên, việc cũng treo lên.', tg: 'Vagabond tự viết', tp: '', y: 'Để việc lại tiệm, mang niềm vui về nhà.' },
  { c: 'Bột cũng cần đêm để lên men. Người cũng cần đêm để hồi sức.', tg: 'Vagabond tự viết', tp: '', y: 'Ngủ đủ giấc tối nay.' },
  { c: 'Cảm ơn đôi tay đã làm việc cả ngày.', tg: 'Vagabond tự viết', tp: '', y: 'Xoa tay, duỗi vai vài lần trước khi về.' },
  { c: 'Ca này khép lại, ca sau mở ra. Ở giữa là bình yên.', tg: 'Vagabond tự viết', tp: '', y: 'Giữ khoảng bình yên đó cho mình.' },
  { c: 'Ngày đã cho mình đủ. Mình cũng đã cho ngày đủ.', tg: 'Vagabond tự viết', tp: '', y: 'Về thôi.' },
  { c: 'Một chén trà, một cuốn sách, một giấc ngủ: đủ cho một buổi tối đẹp.', tg: 'Vagabond tự viết', tp: '', y: 'Chọn một trong ba cho tối nay.' },
  { c: 'Đường về nhà là đường đẹp nhất trong ngày.', tg: 'Vagabond tự viết', tp: '', y: 'Đi chậm, ngắm phố.' },
  { c: 'Hơi thở chậm lại, vai buông xuống, mặt giãn ra.', tg: 'Vagabond tự viết', tp: 'theo bài thư giãn toàn thân ở Làng Mai', y: 'Làm ba điều đó ngay bây giờ.' },
  { c: 'Người thân đang chờ mình, không phải chờ công việc của mình.', tg: 'Vagabond tự viết', tp: '', y: 'Về nhà với trọn vẹn con người mình.' },
  { c: 'Mỗi ngày làm việc tử tế là một ngày đáng nhớ.', tg: 'Vagabond tự viết', tp: '', y: 'Nhớ lại một việc tử tế hôm nay.' },
  { c: 'Ngày mai bột lại nở, lò lại nóng. Tối nay cứ nghỉ.', tg: 'Vagabond tự viết', tp: '', y: 'Không cần nghĩ về ca mai bây giờ.' },
  { c: 'Kẻ trộm đi rồi, còn bỏ quên vầng trăng nơi cửa sổ.', tg: 'Thiền sư Ryōkan', tp: 'bài haiku', y: 'Mất gì trong ngày cũng vẫn còn trăng.' },
  { c: 'Gió mát trên sông, trăng sáng trên núi: lấy không ai cấm, dùng không bao giờ hết.', tg: 'Tô Đông Pha', tp: 'Tiền Xích Bích phú', y: 'Những thứ đẹp nhất buổi tối đều miễn phí.' },
  { c: 'Việc thành thì lui, đó là đạo của trời.', tg: 'Lão Tử', tp: 'Đạo Đức Kinh, chương 9', y: 'Xong ca thì về, không ở lại vướng víu.' },
  { c: 'Bốn mùa vẫn đi, muôn vật vẫn sinh, trời có nói gì đâu.', tg: 'Khổng Tử', tp: 'Luận ngữ, thiên Dương Hoá', y: 'Không cần nói nhiều về ca hôm nay. Nghỉ thôi.' },
  { c: 'Hãy khép lại mỗi ngày và để nó ở lại phía sau. Bạn đã làm những gì mình làm được.', tg: 'Ralph Waldo Emerson', tp: 'thư gửi con gái', y: 'Có sơ suất gì, mai sửa. Tối nay khép lại.' },
  { c: 'Cảm ơn ca hôm nay, cảm ơn những người cùng ca.', tg: 'Vagabond tự viết', tp: '', y: 'Nói lời cảm ơn trước khi ra về.' },
  { c: 'Về nhà là về với chính mình.', tg: 'Vagabond tự viết', tp: 'theo tinh thần Đã về, đã tới', y: 'Thay đồ, rửa mặt, thở một hơi dài.' }
]

/* THUẦN: lời chào theo giờ (bay_gio "YYYY-MM-DD HH:MM" giờ tiệm) và ĐỦ họ tên, để ảnh chụp màn nhìn là biết của ai (anh Việt 22/12). */
function ccLoiChao(bayGio, hoTen) {
  var m = String(bayGio || '').match(/\s(\d{1,2}):/);
  var g = m ? +m[1] : -1;
  var buoi = g < 0 ? '' : g < 11 ? 'buổi sáng' : g < 13 ? 'buổi trưa' : g < 18 ? 'buổi chiều' : 'buổi tối';
  var ten = String(hoTen || '').trim().replace(/\s+/g, ' ');
  return 'Chào' + (buoi ? ' ' + buoi : '') + (ten ? ', ' + ten : '');
}
/* THUẦN: chọn câu kế tiếp, không trùng câu vừa hiện. r trong [0, 1). */
function ccChonCau(n, truoc, r) {
  if (!(n > 1)) return 0;
  truoc = +truoc;
  var coTruoc = truoc >= 0 && truoc < n && truoc === Math.floor(truoc);
  var i = Math.floor((+r || 0) * (coTruoc ? n - 1 : n));
  if (i >= (coTruoc ? n - 1 : n)) i = (coTruoc ? n - 2 : n - 1);
  return coTruoc && i >= truoc ? i + 1 : i;
}
/* ccCauBo: bộ câu đang hiện ('vao' hoặc 'ra'); đổi bộ thì chọn câu mới trong bộ kia. */
var ccCauI = -1, ccCauLuc = 0, ccCauBo = 'vao';
function ccBoCau(ra) { return ra ? CC_CAU_RA : CC_CAU; }
function ccKhoaCau(ra) { return ra ? 'vgb_cau_cc_ra' : 'vgb_cau_cc'; }
function ccCauMoi(ra) {
  var truoc = ccCauBo === (ra ? 'ra' : 'vao') ? ccCauI : -1;
  if (truoc < 0) { try { var l = localStorage.getItem(ccKhoaCau(ra)); if (l != null && l !== '') truoc = +l; } catch (e) { } }
  ccCauI = ccChonCau(ccBoCau(ra).length, truoc, Math.random());
  ccCauBo = ra ? 'ra' : 'vao';
  ccCauLuc = Date.now();
  try { localStorage.setItem(ccKhoaCau(ra), String(ccCauI)); } catch (e) { }
  return ccCauI;
}
function ccTheCau(i, coTho, ra) {
  var bo = ccBoCau(ra), q = bo[i] || bo[0];
  return '<div class="card" data-ccthecau="1" data-ccbo="' + (ra ? 'ra' : 'vao') + '" style="padding:16px 18px;background:linear-gradient(135deg,#f0fcff,#eafbf4)">' +
    '<div style="display:flex;flex-direction:row;align-items:center;justify-content:space-between;gap:8px">' +
    '<div style="font-size:13px;font-weight:700;letter-spacing:.04em;color:#0A7186">PHÁP NGỮ HÔM NAY</div>' +
    '<button type="button" class="btn gh" data-cccaukhac="1" style="margin:0;width:auto;min-height:44px;padding:0 14px;font-size:14px">Câu khác</button></div>' +
    '<div data-cccau="' + i + '" style="font-size:19px;line-height:1.45;font-weight:600;color:#121619;margin-top:6px">“' + h(q.c) + '”</div>' +
    '<div style="font-size:14px;color:#3b434a;margin-top:10px">' + h(q.tg + (q.tp ? ', ' + q.tp : '')) + '</div>' +
    '<div style="font-size:13px;color:#4a535b;margin-top:8px;line-height:1.5;border-top:1px solid rgba(18,22,25,.08);padding-top:8px">' + (ra ? 'Ý cho lúc nghỉ: ' : 'Ý cho ca hôm nay: ') + h(q.y) + '</div>' +
    (coTho ? '<button type="button" data-cctho="1" style="display:flex;flex-direction:row;align-items:center;gap:12px;width:100%;min-height:56px;margin:10px 0 0;padding:8px 0 0;border:0;border-top:1px solid rgba(18,22,25,.08);background:none;text-align:left;cursor:pointer;color:inherit">' +
      '<span aria-hidden="true" style="flex:none;width:40px;height:40px;border-radius:50%;background:radial-gradient(circle,#fff 0,#bdf1fa 70%);box-shadow:0 0 0 5px rgba(79,219,242,.18)"></span>' +
      '<span style="flex:1;min-width:0"><span style="display:block;font-size:15px;font-weight:700;color:#121619">Thở 3 nhịp trước khi vào ca</span>' +
      '<span style="display:block;font-size:13px;color:#4a535b">30 giây, không bắt buộc</span></span>' +
      '<span aria-hidden="true" style="flex:none;font-size:20px;color:#475467">›</span></button>' : '') +
    '</div>';
}
/* THUẦN. v1171 (anh Việt 28/12/2026): "bên dưới pháp ngữ hôm nay đó là Khách gửi lời khen kèm hình 5 ngôi sao kiểu
   handdraw". Một ngôi sao nét tay: mười đỉnh lệch nhẹ theo i nên năm ngôi không ngôi nào giống ngôi nào, tô màu
   lem khỏi nét như bút sáp, viền đi hai lượt. */
function ccSaoTay(i) {
  function lech(k, bien) { var v = Math.sin((i + 1) * 91.7 + k * 47.3) * 10000; return (v - Math.floor(v) - .5) * 2 * bien; }
  function net(luot, bien) {
    var d = [], xoay = lech(luot + 60, .13);
    for (var k = 0; k <= 10; k++) {
      var g = -Math.PI / 2 + xoay + (k % 10) * Math.PI / 5, r = k % 2 ? 6.9 : 15.2;
      var x = 20 + Math.cos(g) * r + lech(k + luot * 20, bien), y = 21 + Math.sin(g) * r + lech(k + 10 + luot * 20, bien);
      if (!k) d.push('M' + x.toFixed(1) + ' ' + y.toFixed(1));
      else {
        var gc = g - Math.PI / 10, rc = 11 + lech(k + 30 + luot * 20, .8);
        d.push('Q' + (20 + Math.cos(gc) * rc).toFixed(1) + ' ' + (21 + Math.sin(gc) * rc).toFixed(1) + ' ' + x.toFixed(1) + ' ' + y.toFixed(1));
      }
    }
    return d.join('');
  }
  return '<svg viewBox="0 0 40 40" width="42" height="42" style="display:block;flex:none">' +
    '<path d="' + net(0, 1) + 'Z" fill="#FFD23F" transform="translate(1.3 .9)"/>' +
    '<path d="' + net(0, 1) + '" fill="none" stroke="#1F3FA8" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>' +
    '<path d="' + net(1, 1.1) + '" fill="none" stroke="#1F3FA8" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" opacity=".55"/></svg>';
}
/* THUẦN: thẻ Khách gửi lời khen. Máy chủ chọn câu (danh_gia_google.loi_khen), mỗi ngày một câu; không có câu thì không có thẻ. */
function ccTheKhen(kq) {
  var k = (kq || {}).loi_khen;
  if (!k || !k.cau) return '';
  return '<div class="card" data-cckhen="1" style="padding:16px 18px;background:linear-gradient(135deg,#fffbeb,#fff4e0)">' +
    '<div style="font-size:13px;font-weight:700;letter-spacing:.04em;color:#8a4b00">KHÁCH GỬI LỜI KHEN</div>' +
    '<div role="img" aria-label="Khách chấm 5 sao" style="display:flex;flex-direction:row;gap:4px;margin:8px 0 2px -4px">' + [0, 1, 2, 3, 4].map(ccSaoTay).join('') + '</div>' +
    '<div style="font-size:18px;line-height:1.45;font-weight:600;color:#121619;margin-top:6px;overflow-wrap:anywhere">“' + h(k.cau) + '”</div>' +
    '<div style="font-size:13px;color:#4a535b;margin-top:8px">' + h('Khách đánh giá trên Google' + (k.cua_hang ? ', ' + k.cua_hang : '') + (k.thang ? ', tháng ' + k.thang : '')) + '</div></div>';
}
/* THUẦN: trạng thái Thở 3 nhịp ở giây thứ t (hít 4 giây, thở ra 6 giây, 3 nhịp = 30 giây). */
var CC_THO = { hit: 4, tha: 6, nhip: 3 };
function ccThoLuc(t) {
  var mot = CC_THO.hit + CC_THO.tha, tong = mot * CC_THO.nhip;
  t = Math.max(0, Math.floor(+t || 0));
  if (t >= tong) return { xong: 1, nhip: CC_THO.nhip, chu: 'Sẵn sàng vào ca', con: 0, to: 0 };
  var nhip = Math.floor(t / mot) + 1, trong = t % mot, hit = trong < CC_THO.hit;
  return { xong: 0, nhip: nhip, chu: hit ? 'Hít vào' : 'Thở ra', con: hit ? CC_THO.hit - trong : mot - trong, to: hit ? 1 : 0 };
}
/* Hộp Thở 3 nhịp gắn vào body (thẻ .card có backdrop-filter cắt phần tử position:fixed). */
function ccTho() {
  var cu = document.getElementById('ccThoHop');
  if (cu) cu.remove();
  var yen = false;
  try { yen = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { }
  var hop = document.createElement('div');
  hop.id = 'ccThoHop';
  /* Codex #738: lớp .sh để khung hộp thoại chung (00-nen.js hopTren, hopPhim, hopDanhDau) giữ Tab trong hộp,
     Escape bấm nút data-hcx (Xong), đóng thì trả tiêu điểm về dòng Thở 3 nhịp. Kiểu dáng đặt thẳng trên hộp. */
  hop.className = 'sh';
  hop.setAttribute('role', 'dialog');
  hop.setAttribute('aria-modal', 'true');
  hop.setAttribute('aria-label', 'Thở 3 nhịp');
  hop.style.cssText = 'position:fixed;inset:0;z-index:9999;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;padding:24px;' +
    'background:linear-gradient(160deg,#f0fcff,#eafbf4);color:#121619;font-family:inherit';
  hop.innerHTML = '<div style="font-size:15px;font-weight:600;color:#3b434a" data-ccthonhip="1"></div>' +
    '<div aria-hidden="true" data-ccthovong="1" style="width:200px;height:200px;border-radius:50%;background:radial-gradient(circle,#fff 0,#9af0cf 55%,#4FDBF2 100%);' +
    'box-shadow:0 12px 40px rgba(79,219,242,.35);transform:scale(.6)"></div>' +
    '<div aria-live="polite" style="text-align:center"><div data-ccthochu="1" style="font-size:28px;font-weight:700"></div>' +
    '<div data-ccthoso="1" style="font-size:17px;font-weight:600;color:#3b434a;margin-top:4px"></div></div>' +
    '<button type="button" class="btn gh" data-ccthoxong="1" data-hcx="1" style="margin:0;width:auto;min-width:160px;min-height:48px;padding:0 22px">Xong</button>';
  document.body.appendChild(hop);
  var t = 0, vong = hop.querySelector('[data-ccthovong]'), chuCu = '';
  function ve() {
    if (!document.body.contains(hop)) { clearInterval(dh); return; }
    var s = ccThoLuc(t);
    hop.querySelector('[data-ccthonhip]').textContent = s.xong ? 'Đã xong 3 nhịp' : 'Nhịp ' + s.nhip + ' trên ' + CC_THO.nhip;
    hop.querySelector('[data-ccthochu]').textContent = s.chu;
    hop.querySelector('[data-ccthoso]').textContent = s.xong ? 'Chúc ca làm việc nhẹ nhàng' : String(s.con);
    if (s.chu !== chuCu) {
      /* Máy đặt Giảm chuyển động: vòng đổi cỡ ngay, không trượt. */
      vong.style.transition = yen ? 'none' : 'transform ' + (s.to ? CC_THO.hit : CC_THO.tha) + 's ease-in-out';
      vong.style.transform = 'scale(' + (s.to ? 1 : .6) + ')';
    }
    chuCu = s.chu;
    if (s.xong) clearInterval(dh);
    t++;
  }
  var dh = setInterval(ve, 1000);
  ve();
  hop.onclick = function (ev) { if (ev.target.closest('[data-ccthoxong]')) { clearInterval(dh); hop.remove(); } };
  var nut = hop.querySelector('[data-ccthoxong]');
  try { nut.focus(); } catch (e) { }
}

/* ---------- Bạn đồng hành và Đậu tích phước (anh Việt duyệt 16/12/2026, PR 808) ----------
 * Bạn đồng hành: thú cưng lớn theo số ca đã làm (vagabond/ban_dong_hanh.py), không phạt.
 * Đậu tích phước: lời cảm ơn riêng cho đồng nghiệp, tặng kèm là lời hứa, app không trừ tiền.
 * Máy chủ không trả ban_dong_hanh trong cham_cong.cua_toi thì màn Chấm công giữ nguyên như cũ.
 * Hình: vagabond/public/images/ban_dong_hanh/, chụp từ bản 3D khối pixel Codex vẽ (docs/nhan-su/ban-dong-hanh/). */
var BDH_DS = [
  { ma: 'chu-tieu', ten: 'Chú tiểu', gioi: 'Một lời chào, một khoảng bình yên.' },
  { ma: 'be-sen', ten: 'Bé Sen', gioi: 'Nở một nụ cười giữa ngày thường.' },
  { ma: 'meo-muop', ten: 'Mèo mướp', gioi: 'Cuộn tròn bên bạn, ấm như nắng sớm.' },
  { ma: 'banh-sung-bo', ten: 'Bánh Sừng Bò', gioi: 'Thơm mỗi chút lò, vui cả một ngày.' },
  { ma: 'rua-cham-rai', ten: 'Rùa Chậm Rãi', gioi: 'Cứ thong thả, mình cùng tới nơi.' },
  { ma: 'gau-truc', ten: 'Gấu Trúc', gioi: 'Chậm một chút, thở một chút.' },
  { ma: 'than-den', ten: 'Thần Đèn', gioi: 'Mỗi ngày một điều ước nhỏ.' },
  { ma: 'canh-cut-dau-bep', ten: 'Cánh Cụt Đầu Bếp', gioi: 'Lò ấm rồi, mình cùng làm bánh nhé.' }
];
var BDH_CAP = [{ ten: 'Mới gặp', tu: 0 }, { ten: 'Thân quen', tu: 20 }, { ten: 'Tri kỷ', tu: 60 }];
/* Hạt đậu 3D do Codex vẽ (docs/nhan-su/ban-dong-hanh/hat-dau/), mỗi kiểu tặng kèm một hạt. */
var BDH_KEM = [
  { k: '', ten: 'Chỉ lời cảm ơn', mon: 'Lời cảm ơn', anh: 'cam-on' },
  { k: 'tra_sua', ten: 'Tặng kèm trà sữa', mon: 'Trà sữa', anh: 'tra-sua' },
  { k: 'ca_phe', ten: 'Tặng kèm cà phê', mon: 'Cà phê', anh: 'ca-phe' },
  { k: 'bua_trua', ten: 'Tặng kèm bữa trưa mai', mon: 'Bữa trưa mai', anh: 'bua-trua' },
  { k: 'banh_trang_tron', ten: 'Tặng kèm bánh tráng trộn', mon: 'Bánh tráng trộn', anh: 'banh-trang-tron' },
  { k: 'do_ca', ten: 'Tặng kèm một lần đỡ ca bận', mon: 'Một lần đỡ ca', anh: 'do-tay' },
  { k: 'mon_khac', ten: 'Tặng kèm món khác', mon: 'Món khác', anh: 'mon-khac' }
];
function bdhAnhDau(k) { var x = BDH_KEM.filter(function (y) { return y.k === (k || ''); })[0] || BDH_KEM[0]; return '/assets/vagabond/images/ban_dong_hanh/dau-' + x.anh + '.png'; }
function bdhTenKem(x) { var k = BDH_KEM.filter(function (y) { return y.k === (x.kem || ''); })[0] || BDH_KEM[0]; return x.kem === 'mon_khac' && x.mon ? 'Tặng kèm ' + x.mon : k.ten; }
var BDH_GOI_Y = ['Cảm ơn bạn đã đỡ quầy lúc đông.', 'Cảm ơn đã dọn bếp giúp mình.', 'Hôm nay làm cùng vui lắm.'];
function bdhAnh(ma, dang, cap) { return '/assets/vagabond/images/ban_dong_hanh/' + ma + '-' + (dang || 'chao') + '-' + (cap || 2) + '.png'; }
function bdhTim(ma) { return BDH_DS.filter(function (x) { return x.ma === ma; })[0] || null; }
/* THUẦN: cấp theo số ca đã làm; không bao giờ lùi (nghỉ, ốm, đi muộn không trừ). */
function bdhCap(soCa) {
  soCa = +soCa || 0; var i = 0;
  BDH_CAP.forEach(function (c, j) { if (soCa >= c.tu) i = j; });
  var sau = BDH_CAP[i + 1];
  return { i: i, ten: BDH_CAP[i].ten, con: sau ? sau.tu - soCa : 0, ten_sau: sau ? sau.ten : '', phan: sau ? (soCa - BDH_CAP[i].tu) / (sau.tu - BDH_CAP[i].tu) : 1 };
}
function bdhKhoi(kq, ra) {
  var b = kq && kq.ban_dong_hanh;
  if (!b) return '';
  var nv = bdhTim(b.ma);
  if (!nv) {
    return '<div role="button" tabindex="0" data-phim="1" data-bdhchon="1" style="display:flex;flex-direction:row;align-items:center;gap:12px;padding:10px 12px;margin:-4px 0 12px;border:1.5px dashed #c9d7cf;border-radius:16px;min-height:64px;cursor:pointer;text-align:left">' +
      '<img src="' + bdhAnh('gau-truc') + '" alt="" style="width:56px;height:56px;image-rendering:pixelated;opacity:.55;flex:none">' +
      '<div style="flex:1"><div style="font-size:15px;font-weight:700">Chọn một bạn đồng hành</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">Bạn nhỏ lớn dần theo những ca bạn đi làm</div></div><div aria-hidden="true" style="font-size:20px;color:#475467">›</div></div>';
  }
  var c = bdhCap(b.so_ca);
  var dang = ra ? 'vuon-vai' : 'chao';
  return '<div style="position:relative;margin:-6px -6px 6px">' +
    '<div style="position:relative;width:200px;height:200px;margin:0 auto;background:radial-gradient(ellipse at 50% 60%,#e3f3ea,rgba(227,243,234,0) 70%)">' +
    '<img src="' + bdhAnh(nv.ma, dang, c.i + 1) + '" alt="' + h(nv.ten) + '" style="width:200px;height:200px;image-rendering:pixelated;display:block">' +
    '<div aria-hidden="true" style="position:absolute;left:30%;right:30%;bottom:16px;height:10px;border-radius:50%;background:rgba(120,100,70,.12);filter:blur(3px);z-index:-1"></div></div>' +
    '<div style="display:flex;flex-direction:row;align-items:center;justify-content:center;gap:8px;margin-top:-4px">' +
    '<span style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(nv.ten) + '</span>' + ccChip(c.ten + ' · ' + (+b.so_ca || 0) + ' ca', 'g') + '</div>' +
    (c.con ? '<div style="max-width:220px;margin:8px auto 0"><div style="height:8px;border-radius:99px;background:#eef2ef;overflow:hidden"><div style="height:100%;width:' + Math.round(c.phan * 100) + '%;background:#7cc49a;border-radius:99px"></div></div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">Thêm ' + c.con + ' ca nữa là thành ' + h(c.ten_sau) + '</div></div>' : '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">Đã là tri kỷ của bạn</div>') +
    '<div style="height:1px;background:#eef0ee;margin:14px 8px 12px"></div>' +
    '<button type="button" class="btn gh" data-bdhchon="1" style="position:absolute;top:0;right:0;width:auto;min-height:44px;padding:0 12px;margin:0;font-size:13px">Đổi bạn</button></div>';
}
function bdhChon() {
  var kq = ccKq || {}, b = kq.ban_dong_hanh || {};
  var dang = b.ma || '';
  var ov = document.createElement('div'); ov.className = 'sh';
  function ve() {
    ov.innerHTML = '<div class="shb" style="max-height:92%"><div class="shh"><b>Chọn bạn đồng hành</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
      '<div style="padding:4px 16px 8px;font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5">Bạn nhỏ lớn dần qua 3 cỡ Mới gặp, Thân quen, Tri kỷ theo số ca bạn đi làm. Nghỉ phép, ốm hay đi muộn không làm bạn buồn hay tụt cỡ. Đổi bạn lúc nào cũng được, số ca vẫn giữ.</div>' +
      '<div style="overflow:auto;flex:1 1 auto;min-height:0"><div style="padding:4px 12px 12px;display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:max-content;gap:10px">' +
      BDH_DS.map(function (x) {
        var on = x.ma === dang;
        return '<div role="button" tabindex="0" data-phim="1" data-bdhma="' + x.ma + '" aria-pressed="' + on + '" style="border:' + (on ? '2.5px solid #3f9a6b' : '1.5px solid #e4e7ec') + ';background:' + (on ? '#eef8f1' : '#fff') + ';border-radius:16px;padding:8px 8px 10px;text-align:center;cursor:pointer;min-height:44px">' +
          '<img src="' + bdhAnh(x.ma) + '" alt="" style="width:112px;height:112px;image-rendering:pixelated;display:block;margin:0 auto">' +
          '<div style="font-size:15px;font-weight:700;margin-top:2px">' + h(x.ten) + (on ? ' ✓' : '') + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.35;margin-top:2px">' + h(x.gioi) + '</div></div>';
      }).join('') + '</div></div>' +
      '<div style="padding:10px 16px calc(env(safe-area-inset-bottom,0px) + 12px);border-top:1px solid #f2f4f7"><button type="button" class="btn" data-bdhok="1"' + (dang ? '' : ' disabled') + ' style="margin:0;min-height:48px">' + (dang ? 'Chọn ' + h(bdhTim(dang).ten) : 'Chạm một bạn để chọn') + '</button></div></div>';
  }
  ve(); document.body.appendChild(ov);
  ov.onclick = async function (e) {
    if (e.target === ov || e.target.closest('.x')) { ov.remove(); return; }
    var o = e.target.closest('[data-bdhma]');
    if (o) { dang = o.getAttribute('data-bdhma'); ve(); return; }
    if (e.target.closest('[data-bdhok]') && dang) {
      try { await api('vagabond.ban_dong_hanh.chon', { ma: dang }); } catch (er) { toast(errMsg(er), 4000); return; }
      kq.ban_dong_hanh = Object.assign({}, b, { ma: dang }); ov.remove(); ccVe(); toast('Đã chọn ' + bdhTim(dang).ten + '.', 2500);
    }
  };
}
/* Thẻ Đậu tích phước dưới nút chấm: gửi lời cảm ơn riêng, xem hũ đậu. Không điểm, không bảng xếp hạng. */
function bdhTheDau(kq, ra) {
  var d = kq && kq.dau;
  if (!d) return '';
  return '<div class="card" style="padding:14px 16px">' +
    '<div style="display:flex;flex-direction:row;align-items:center;gap:12px">' +
    '<img src="' + bdhAnhDau('') + '" alt="" style="width:72px;height:72px;image-rendering:pixelated;flex:none;margin:-8px -6px -8px -10px">' +
    '<div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:700">' + (ra ? 'Cuối ca rồi, tặng một hạt đậu?' : 'Đậu tích phước') + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.45">Một lời cảm ơn riêng cho đồng nghiệp. Chỉ người nhận đọc được.</div></div></div>' +
    '<div style="display:flex;flex-direction:row;gap:8px;margin-top:12px">' +
    '<button type="button" class="btn" data-bdhgui="1" style="flex:1;margin:0;min-height:48px">Tặng đậu tích phước</button>' +
    '<button type="button" class="btn gh" data-bdhhu="1" style="flex:1;margin:0;min-height:48px">Hũ đậu của bạn' + (+d.moi ? ' · ' + d.moi + ' mới' : '') + '</button></div></div>';
}
function bdhGuiDau(_, xong) {
  var kq = ccKq || {}, ds = ((kq.dau || {}).cung_ca) || [];
  var st = { nguoi: '', ten: '', cau: '', kem: '', mon: '', khoa: Date.now().toString(36) + Math.random().toString(36).slice(2, 8) };
  var ov = document.createElement('div'); ov.className = 'sh';
  function chipNguoi(x) {
    var on = st.nguoi === x.ma;
    return '<button type="button" data-bdhng="' + h(x.ma) + '" aria-pressed="' + on + '" style="flex:none;display:flex;flex-direction:row;align-items:center;gap:8px;min-height:48px;padding:4px 12px 4px 4px;border-radius:99px;border:' + (on ? '2px solid #3f9a6b' : '1.5px solid #e4e7ec') + ';background:' + (on ? '#eef8f1' : '#fff') + ';font:inherit;font-size:14px;font-weight:600;cursor:pointer">' +
      '<span style="width:38px;height:38px;border-radius:50%;background:' + (x.mau || '#f2e3cf') + ';display:flex;align-items:center;justify-content:center;font-weight:700;color:#3b2f2a">' + h(String(x.ten).split(' ').pop().charAt(0)) + '</span>' + h(x.ten) + '</button>';
  }
  function ve() {
    var cauVe = st.cau;
    ov.innerHTML = '<div class="shb" style="max-height:94%"><div class="shh"><b>Tặng đậu tích phước</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
      '<div style="overflow:auto;flex:1 1 auto;min-height:0;padding:2px 16px 12px">' +
      '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;background:#f3faf1;border-radius:16px;padding:10px 12px;margin-bottom:12px">' +
      '<img src="' + bdhAnhDau('') + '" alt="" style="width:60px;height:60px;image-rendering:pixelated;flex:none;margin:-6px -4px">' +
      '<div style="font-size:13px;line-height:1.5;color:#35563f">Gieo một hạt đậu cho người đã giúp bạn hôm nay. Không tính điểm, không xếp hạng, chỉ người nhận đọc được.</div></div>' +
      ccNhanHang('Gửi cho (cùng ca hôm nay)') + '<div style="height:8px"></div>' +
      ccHang(ds.map(chipNguoi).join('') + '<button type="button" data-bdhkhac="1" style="flex:none;min-height:48px;padding:0 14px;border-radius:99px;border:1.5px dashed #c9d7cf;background:#fff;font:inherit;font-size:14px;cursor:pointer">' + (st.nguoi && !ds.some(function (x) { return x.ma === st.nguoi; }) ? h(st.ten) + ' ✓' : 'Người khác…') + '</button>') +
      '<div style="height:14px"></div>' + ccNhanHang('Lời cảm ơn') + '<div style="height:8px"></div>' +
      '<textarea data-bdhcau="1" rows="3" maxlength="200" placeholder="Ví dụ: Cảm ơn bạn đã đỡ quầy lúc đông." style="width:100%;box-sizing:border-box;border:1.5px solid #e4e7ec;border-radius:14px;padding:10px 12px;font:inherit;font-size:15px;line-height:1.45;resize:none">' + h(cauVe) + '</textarea>' +
      '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;margin-top:8px">' + BDH_GOI_Y.map(function (c, i) {
        return '<button type="button" data-bdhgy="' + i + '" style="min-height:44px;padding:0 12px;border-radius:99px;border:1.5px solid #e4e7ec;background:#fff;font:inherit;font-size:13px;cursor:pointer">' + h(c) + '</button>';
      }).join('') + '</div>' +
      '<div style="height:14px"></div>' + ccNhanHang('Chọn hạt đậu (tặng kèm không bắt buộc)') +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:4px 0 8px">Bạn tự mời khi gặp nhau. App không trừ tiền, chỉ ghi lại để người nhận biết.</div>' +
      '<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px">' + BDH_KEM.map(function (x) {
        var on = st.kem === x.k;
        return '<button type="button" data-bdhkem="' + x.k + '" aria-pressed="' + on + '" style="display:flex;flex-direction:column;align-items:center;gap:2px;min-height:118px;padding:8px 4px;border-radius:16px;border:' + (on ? '2px solid #3f9a6b' : '1.5px solid #e4e7ec') + ';background:' + (on ? '#eef8f1' : '#fff') + ';font:inherit;cursor:pointer">' +
          '<img src="' + bdhAnhDau(x.k) + '" alt="" style="width:80px;height:80px;margin:-8px 0 -6px;image-rendering:pixelated">' +
          (x.k ? '<span style="font-size:13px;color:var(--ui-text-2,#475467)">Tặng kèm</span>' : '') +
          '<span style="font-size:13px;line-height:1.3;font-weight:' + (on ? 700 : 600) + ';text-align:center">' + h(x.k ? x.mon : x.ten) + '</span></button>';
      }).join('') + '</div>' +
      (st.kem === 'mon_khac' ? '<div style="height:10px"></div>' + ccNhanHang('Món gì?') + '<div style="height:6px"></div>' +
        '<input data-bdhmon="1" maxlength="40" value="' + h(st.mon || '') + '" placeholder="Ví dụ: Một ly nước mía" style="width:100%;box-sizing:border-box;min-height:48px;border:1.5px solid #e4e7ec;border-radius:14px;padding:0 12px;font:inherit;font-size:15px">' : '') +
      '</div>' +
      '<div style="padding:10px 16px calc(env(safe-area-inset-bottom,0px) + 12px);border-top:1px solid #f2f4f7"><button type="button" class="btn" data-bdhok="1" style="margin:0;min-height:48px">' +
      (st.nguoi ? 'Tặng một hạt đậu cho ' + h(st.ten) : 'Chọn người nhận trước') + '</button></div></div>';
  }
  ve(); document.body.appendChild(ov);
  ov.oninput = function (e) { if (e.target.matches('[data-bdhcau]')) st.cau = e.target.value; if (e.target.matches('[data-bdhmon]')) st.mon = e.target.value; };
  ov.onclick = async function (e) {
    if (e.target === ov || e.target.closest('.x')) { ov.remove(); return; }
    var t;
    if ((t = e.target.closest('[data-bdhng]'))) { var x = ds.filter(function (y) { return y.ma === t.getAttribute('data-bdhng'); })[0]; st.nguoi = x.ma; st.ten = x.ten; ve(); return; }
    if ((t = e.target.closest('[data-bdhgy]'))) { st.cau = BDH_GOI_Y[+t.getAttribute('data-bdhgy')]; ve(); return; }
    if ((t = e.target.closest('[data-bdhkem]'))) { st.kem = t.getAttribute('data-bdhkem'); ve(); return; }
    if (e.target.closest('[data-bdhkhac]')) {
      var tat = ((kq.dau || {}).tat_ca) || ds;
      sheet('Gửi cho đồng nghiệp', tat.map(function (y) { return { value: y.ma, label: y.ten, phu: y.bo_phan || '' }; }), st.nguoi, function (it) { st.nguoi = it.value; st.ten = it.label; ve(); }, true);
      return;
    }
    if (e.target.closest('[data-bdhok]')) {
      if (!st.nguoi) { toast('Chọn người nhận hạt đậu.', 3000); return; }
      if (!String(st.cau || '').trim()) { toast('Viết một câu cảm ơn ngắn.', 3000); return; }
      if (st.kem === 'mon_khac' && !String(st.mon || '').trim()) { toast('Ghi tên món bạn muốn tặng kèm.', 3000); return; }
      if (st.dang) return;
      st.dang = 1; t = e.target.closest('[data-bdhok]'); t.disabled = true;
      try { await api('vagabond.dau_tich_phuoc.gui', { nguoi_nhan: st.nguoi, cau: st.cau, kem: st.kem, mon: st.kem === 'mon_khac' ? st.mon : '', khoa: st.khoa }); } catch (er) { st.dang = 0; t.disabled = false; toast(errMsg(er), 4000); return; }
      ov.remove(); toast('Đã tặng một hạt đậu cho ' + st.ten + '.', 3000);
      if (xong) xong();
    }
  };
  return { ov: ov, st: st, ve: ve };
}
var bdhHuS = { xem: 'nhan', kem: '', khoang: 'thang' };
/* THUẦN: chữ tiêu đề hũ theo khoảng ngày đang xem. */
function bdhTieuDeHu(so, khoang) { return (+so || 0) + ' hạt đậu ' + ({ tuan: 'tuần này', thang: 'tháng này' }[khoang] || 'đã nhận'); }
async function scrHuDau() {
  /* Bấm chip liên tiếp: lời đáp cũ về sau không vẽ đè màn mới (vgbManNay, 01-khung-app.js). */
  var conMan = vgbManNay(scrHuDau);
  frame('Hũ đậu của bạn', ccCho('Đang mở hũ đậu...'));
  var r;
  try { r = await api('vagabond.dau_tich_phuoc.hu_dau', { xem: bdhHuS.xem, kem: bdhHuS.kem, khoang: bdhHuS.khoang }); } catch (e) {
    /* Codex #808: khung lỗi tự gắn nút Thử lại, vì frame() thay cả màn và phần gắn bấm bên dưới chỉ chạy khi tải được. */
    if (conMan()) ccGanBam(frame('Hũ đậu của bạn', ccLoi(errMsg(e), 'data-bdhlai')), function (ev) { if (ev.target.closest('[data-bdhlai]')) scrHuDau(); });
    return;
  }
  if (!conMan()) return;
  r = r || {};
  var dem = r.dem || {}, ds = r.dong || [], nhan = bdhHuS.xem === 'nhan';
  var dau = '<div class="card" style="padding:16px;text-align:center">' +
    '<img src="/assets/vagabond/images/ban_dong_hanh/hu-dau.png" alt="" style="width:144px;height:128px;image-rendering:pixelated">' +
    '<div style="font-size:20px;font-weight:700;margin-top:6px">' + bdhTieuDeHu(dem.nhan, bdhHuS.khoang) + '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px;line-height:1.5">Những lời cảm ơn đồng nghiệp gửi riêng cho bạn. Không ai khác thấy, không có bảng xếp hạng.</div></div>';
  var loc = '<div class="card" style="padding:12px 16px;display:flex;flex-direction:column;gap:10px">' +
    ccNhanHang('Xem') + ccHang(ccNutChip('data-bdhxem="nhan"', 'Nhận được', dem.nhan, nhan) + ccNutChip('data-bdhxem="gui"', 'Đã tặng', dem.gui, !nhan)) +
    locGon([
      { ten: 'Tặng kèm', html: ccHang(ccNutChip('data-bdhkem2=""', 'Tất cả', null, !bdhHuS.kem) + ccNutChip('data-bdhkem2="cho_moi"', 'Chờ mời', dem.cho_moi, bdhHuS.kem === 'cho_moi', 'y') + ccNutChip('data-bdhkem2="da_moi"', 'Đã mời', dem.da_moi, bdhHuS.kem === 'da_moi', 'g')) },
      { ten: 'Khoảng ngày', ngay: 1, html: ccHang(ccNutChip('data-bdhkh="tuan"', 'Tuần này', null, bdhHuS.khoang === 'tuan') + ccNutChip('data-bdhkh="thang"', 'Tháng này', null, bdhHuS.khoang === 'thang') + ccNutChip('data-bdhkh="tat"', 'Tất cả', null, bdhHuS.khoang === 'tat')) }]) + '</div>';
  var list = '<div class="card" style="padding:4px 16px">' + (ds.length ? ds.map(function (x, i) {
    return '<div style="display:flex;flex-direction:row;gap:12px;padding:12px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<img src="' + bdhAnhDau(x.kem) + '" alt="" style="width:56px;height:56px;margin:-6px -6px 0 -8px;image-rendering:pixelated;flex:none">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + (nhan ? '' : 'Tặng ') + h(x.ten) + '</div>' +
      '<div style="font-size:15px;line-height:1.45;margin-top:4px;color:var(--ui-ink,#101828)">"' + h(x.cau) + '"</div>' +
      (x.kem ? '<div style="margin-top:6px">' + ccChip(bdhTenKem(x) + (x.da_moi ? ' · Đã mời' : ' · Chờ mời'), x.da_moi ? 'g' : 'y') + '</div>' : '') +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:4px">' + h(x.luc) + '</div>' +
      (nhan && x.kem && !x.da_moi ? '<button type="button" class="btn sec" data-bdhmoi="' + h(x.ma) + '" style="margin:8px 0 0;min-height:44px;width:auto;padding:0 16px">Đã được mời</button>' : '') +
      '</div></div>';
  }).join('') : '<div class="emp"><img src="' + bdhAnhDau('') + '" alt="" style="width:72px;height:72px;image-rendering:pixelated"><div>' +
    (nhan ? 'Hũ còn trống. Khi đồng nghiệp gửi lời cảm ơn, hạt đậu sẽ nằm ở đây.' : 'Bạn chưa tặng hạt đậu nào trong khoảng này.') + '</div></div>') +
    (+r.con_nua ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);padding:4px 0 12px">Đang hiện ' + ds.length + ' hạt gần nhất. Chọn Tuần này hoặc Tháng này để xem gọn hơn.</div>' : '') + '</div>';
  var k = frame('Hũ đậu của bạn', dau + loc + list + '<div style="height:16px"></div>', {
    footer: '<button type="button" class="btn" data-bdhgui="1" style="margin:0;min-height:48px">Tặng đậu tích phước</button>'
  });
  ccGanBam(k, async function (e) {
    var t;
    if ((t = e.target.closest('[data-bdhxem]'))) { bdhHuS.xem = t.getAttribute('data-bdhxem'); scrHuDau(); return; }
    if ((t = e.target.closest('[data-bdhkem2]'))) { bdhHuS.kem = t.getAttribute('data-bdhkem2'); scrHuDau(); return; }
    if ((t = e.target.closest('[data-bdhkh]'))) { bdhHuS.khoang = t.getAttribute('data-bdhkh'); scrHuDau(); return; }
    if ((t = e.target.closest('[data-bdhmoi]'))) {
      if (t.disabled) return;
      t.disabled = true;
      try { await api('vagabond.dau_tich_phuoc.da_moi', { ma: t.getAttribute('data-bdhmoi') }); } catch (er) { t.disabled = false; toast(errMsg(er), 4000); return; }
      toast('Đã ghi: bạn đã được mời.', 2500); scrHuDau(); return;
    }
    if (e.target.closest('[data-bdhgui]')) { bdhGuiDau(null, scrHuDau); return; }
    if (e.target.closest('[data-bdhlai]')) scrHuDau();
  });
}

/* ---------- Góc tĩnh: Lần chuỗi tịnh tâm, Gõ mõ tịnh khẩu (anh Việt 16/12/2026, PR 808) ----------
 * Toàn màn hình, vẽ canvas 2D trong js/tinh_tam_toan_man.js (nạp khi bấm), hình webp ở images/ban_dong_hanh/toan-man/.
 * Tranh sáp xanh nâu (anh Việt duyệt 17/12). Chuỗi có 3 kiểu (Dây dọc, Vòng tròn, Vắt tay) và 4 nền (suối, thác, chùa, ao sen)
 * nhân viên tự đổi, mõ là bạn cá, cứ 5 tiếng mõ kèm 1 tiếng chuông.
 * Đếm hạt, tiếng chỉ cho lượt đang mở: không lưu, không điểm, không cần đủ số. */
var BDH_TINH = {
  chuoi: { ten: 'Lần chuỗi tịnh tâm', anh: 'cai-mo' },
  mo: { ten: 'Gõ mõ tịnh khẩu', anh: 'ca-nghi' }
};
function bdhAnhTinh(t) { return '/assets/vagabond/images/ban_dong_hanh/toan-man/' + t + '.webp?v=' + APPVER; }
function bdhGocTinh(kq) {
  if (!kq || !kq.ban_dong_hanh) return '';
  function o(k) {
    return '<button type="button" data-bdhtinh="' + k + '" style="flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;gap:2px;min-height:120px;padding:6px 4px 10px;border:1.5px solid #e4e7ec;border-radius:16px;background:#fff;font:inherit;cursor:pointer;color:inherit">' +
      '<img src="' + bdhAnhTinh(BDH_TINH[k].anh) + '" alt="" style="width:84px;height:84px;object-fit:contain">' +
      '<span style="font-size:14px;font-weight:700;text-align:center">' + BDH_TINH[k].ten + '</span></button>';
  }
  return '<div class="card" style="padding:12px 16px 14px">' + ccNhanHang('Góc tĩnh') +
    '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' + o('chuoi') + o('mo') + '</div>' + (typeof puThe === 'function' ? puThe() : '') + '</div>';
}
/* Mở màn toàn màn hình. Mã vẽ nạp một lần rồi nhớ; mất mạng thì báo, bấm lại là nạp lại. */
function bdhTinhTam(loai) {
  if (!BDH_TINH[loai]) return;
  var conMan = vgbManNay(); /* nạp chậm mà nhân viên đã chuyển màn thì không mở lớp toàn màn hình che màn mới */
  window.VGB_TT_PHIEN = APPVER; /* hình đổi mà tên tệp giữ nguyên: số phiên bản trong địa chỉ để máy không giữ hình cũ */
  inNapJs('/assets/vagabond/js/tinh_tam_toan_man.js?v=' + APPVER).then(function () {
    if (conMan() && window.VGB_TINH_TAM) window.VGB_TINH_TAM.mo(loai);
  }).catch(function () { if (conMan()) toast('Chưa mở được Góc tĩnh, kiểm tra mạng rồi bấm lại'); });
}

/* ---------- v1235 Nút chấm công hình cánh cửa ----------
   Anh Việt 30/12/2026: "Vẽ cánh cửa đi. Bấm vào thì cửa đóng. Ra ca cửa mở. Vẽ như style mấy ngôi sao khách chấm",
   rồi "máy tự phân chia shuffle", đủ 10 mẫu. Chờ Vào ca thì cửa mở, trong ca thì cửa đóng. Cùng bút với ccSaoTay:
   mực xanh đi hai lượt, màu tô lệch khỏi nét. Mỗi hàm trong MAU nhận mo (0 đóng, 1 mở hết) và s (hạt nét tay). */
var CC_CUA = (function () {
  var MUC = '#1F3FA8', VANG = '#FFD23F';
  function ngau(s) { var v = Math.sin(s * 91.7 + 13.1) * 10000; return (v - Math.floor(v) - .5) * 2; }
  function net(p, s, bien, tron, kin) {
    var q = p.map(function (a, i) { return [a[0] + ngau(s + i * 2.3) * bien, a[1] + ngau(s + i * 3.7 + 50) * bien]; }), n = q.length, d, i;
    function f(a) { return a[0].toFixed(1) + ' ' + a[1].toFixed(1); }
    function g(a, b) { return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; }
    if (tron) {
      if (kin) { d = 'M' + f(g(q[n - 1], q[0])); for (i = 0; i < n; i++) d += 'Q' + f(q[i]) + ' ' + f(g(q[i], q[(i + 1) % n])); return d; }
      d = 'M' + f(q[0]); for (i = 1; i < n - 1; i++) d += 'Q' + f(q[i]) + ' ' + f(i === n - 2 ? q[n - 1] : g(q[i], q[i + 1])); return d;
    }
    d = 'M' + f(q[0]);
    for (i = 1; i < n + (kin ? 1 : 0); i++) {
      var a = q[i - 1], b = q[i % n], m = g(a, b), L = Math.hypot(b[0] - a[0], b[1] - a[1]), c = Math.min(2.2, L * .03);
      d += 'Q' + (m[0] + ngau(s + i * 5.1) * c).toFixed(1) + ' ' + (m[1] + ngau(s + i * 7.9) * c).toFixed(1) + ' ' + f(b);
    }
    return d;
  }
  /* o: to (màu tô), w (nét), tron, ho (nét hở), muc */
  function hinh(p, s, o) {
    o = o || {}; var kin = !o.ho, w = o.w || 2.6, b = o.bien == null ? .8 : o.bien, m = o.muc || MUC;
    return (o.to ? '<path d="' + net(p, s, b, o.tron, true) + 'Z" fill="' + o.to + '" transform="translate(1.8 1.3)"/>' : '') +
      (o.khongVien ? '' : '<path d="' + net(p, s, b, o.tron, kin) + '" fill="none" stroke="' + m + '" stroke-width="' + w + '"/>' +
      '<path d="' + net(p, s + 33, b * 1.7, o.tron, kin) + '" fill="none" stroke="' + m + '" stroke-width="' + (w * .5).toFixed(1) + '" opacity=".55"/>');
  }
  function hcn(x, y, w, h) { return [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]; }
  function elip(cx, cy, rx, ry, n) { var r = []; n = n || 14; for (var i = 0; i < n; i++) r.push([cx + Math.cos(i / n * 6.2832) * rx, cy + Math.sin(i / n * 6.2832) * ry]); return r; }
  function sao(cx, cy, R, s) { var r = []; for (var i = 0; i < 10; i++) { var g = -1.5708 + ngau(s) * .2 + i * .62832, k = i % 2 ? R * .45 : R; r.push([cx + Math.cos(g) * k, cy + Math.sin(g) * k]); } return r; }
  /* Cánh cửa quay quanh bản lề trái ra phía người xem, quá 90 độ nên mở hết thì thấy trọn bên trong. */
  function quay(hx, cy, W, mo) {
    var t = mo * 2.06, c = Math.cos(t), s = Math.sin(t);
    return function (p) { return p.map(function (a) { var u = (a[0] - hx) / W; return [hx + (a[0] - hx) * c * (1 + .1 * s * u), cy + (a[1] - cy) * (1 + .15 * u * s)]; }); };
  }
  function co(x, y, s) { return hinh([[x - 9, y], [x - 5, y - 9], [x - 3, y - 1], [x + 1, y - 13], [x + 3, y - 1], [x + 8, y - 8], [x + 9, y]], s, { ho: 1, w: 2 }); }

  var MAU = {
    /* 1. Cửa tiệm: mái hiên sọc, cửa kính, bên trong có bánh trên kệ */
    tiem: function (mo, s) {
      var x = 82, y = 62, W = 86, H = 132, q = quay(x, y + H / 2, W, mo), o = '';
      o += hinh([[26, 196], [226, 195]], s + 1, { ho: 1, w: 2.8 });
      o += hinh(hcn(x - 9, y - 6, W + 18, H + 7), s + 2, { to: '#fff' });
      o += hinh(hcn(x, y, W, H), s + 3, { to: VANG });
      o += hinh([[x + 8, y + 92], [x + W - 6, y + 91]], s + 4, { ho: 1, w: 2.4 });
      o += hinh([[x + 24, y + 90], [x + 26, y + 66], [x + 64, y + 65], [x + 66, y + 90]], s + 5, { to: '#fff', w: 2.2 });
      o += hinh([[x + 25, y + 74], [x + 32, y + 80], [x + 38, y + 73], [x + 45, y + 81], [x + 52, y + 73], [x + 58, y + 80], [x + 65, y + 73]], s + 6, { ho: 1, tron: 1, w: 1.9 });
      o += hinh(elip(x + 45, y + 58, 6, 6, 8), s + 7, { to: '#FF6B5E', tron: 1, w: 2 });
      o += hinh([[x + 46, y + 52], [x + 50, y + 44]], s + 8, { ho: 1, w: 1.8 });
      o += hinh([[x + 14, y + 104], [x + 30, y + 103]], s + 9, { ho: 1, w: 1.8 }) + hinh([[x + 44, y + 110], [x + 70, y + 109]], s + 10, { ho: 1, w: 1.8 });
      var canh = hinh(q(hcn(x, y, W, H)), s + 11, { to: '#FF8A5C' }) +
        hinh(q(hcn(x + 14, y + 14, W - 28, 66)), s + 12, { to: '#D6F6FC', w: 2.2 }) +
        hinh(q([[x + 24, y + 54], [x + 44, y + 28]]), s + 13, { ho: 1, w: 1.8 }) + hinh(q([[x + 34, y + 60], [x + 56, y + 32]]), s + 14, { ho: 1, w: 1.8 }) +
        hinh(q(hcn(x + 14, y + 94, W - 28, 26)), s + 15, { w: 2 }) +
        hinh(q(elip(x + W - 7, y + 87, 4, 4, 7)), s + 16, { to: VANG, tron: 1, w: 2 });
      o += canh;
      var soc = '', n = 7, rx = 60, rw = 130 / n;
      for (var i = 0; i < n; i++) {
        var a = rx + i * rw, b = a + rw, ta = 72 + i * 106 / n, tb = 72 + (i + 1) * 106 / n;
        soc += hinh([[ta, 26], [tb, 26], [b, 50], [b - 2, 58], [(a + b) / 2, 63], [a + 2, 58], [a, 50]], s + 20 + i, { to: i % 2 ? '#fff' : '#52D8F0', w: 2.2, bien: .6 });
      }
      o += soc;
      o += hinh([[196, 194], [198, 174], [218, 174], [220, 194]], s + 30, { to: '#FF6B5E', w: 2.2 }) + hinh(elip(208, 160, 15, 15, 9), s + 31, { to: '#5CCB7A', tron: 1, w: 2.2, bien: 1.8 }) + hinh([[208, 173], [207, 160], [212, 155]], s + 32, { ho: 1, w: 1.8 });
      return o;
    },
    /* 2. Cửa vòm: đèn trong nhà hắt ra sân, có con mèo ngồi chờ */
    vom: function (mo, s) {
      var x = 86, y = 28, W = 84, H = 166, r = W / 2, q = quay(x, y + H / 2, W, mo), o = '', i;
      function vom(d) { var p = [[x + d, y + H]]; for (var i = 0; i <= 18; i++) { var g = Math.PI + i / 18 * Math.PI; p.push([x + r + Math.cos(g) * (r - d), y + r + Math.sin(g) * (r - d)]); } p.push([x + W - d, y + H]); return p; }
      if (mo > .05) o += '<path d="M' + x + ' 194L' + (x + W) + ' 194L' + (x + W + 34 * mo) + ' 218L' + (x - 6 * mo) + ' 218Z" fill="' + VANG + '" opacity="' + (.55 * mo).toFixed(2) + '"/>';
      o += hinh([[24, 195], [230, 194]], s + 1, { ho: 1, w: 2.8 });
      o += hinh(vom(-10), s + 2, { to: '#fff', bien: .45 });
      for (i = 0; i < 5; i++) { var g = Math.PI * (1.17 + i * .166); o += hinh([[x + r + Math.cos(g) * (r + 1), y + r + Math.sin(g) * (r + 1)], [x + r + Math.cos(g) * (r + 10), y + r + Math.sin(g) * (r + 10)]], s + 40 + i, { ho: 1, w: 1.8, bien: .4 }); }
      o += hinh(vom(0), s + 3, { to: VANG, bien: .45 }) + co(50, 194, s + 26) + co(66, 195, s + 27);
      o += hinh([[x + r, y + 2], [x + r + 1, y + 34]], s + 4, { ho: 1, w: 2 }) + hinh([[x + r - 15, y + 50], [x + r - 7, y + 34], [x + r + 8, y + 34], [x + r + 16, y + 50]], s + 5, { to: '#FF6B5E', w: 2.2 }) + hinh(elip(x + r + 1, y + 54, 5, 5, 7), s + 6, { to: '#fff', tron: 1, w: 1.8 });
      o += hinh([[x + 20, y + H - 2], [x + 22, y + H - 38], [x + W - 18, y + H - 39], [x + W - 16, y + H - 2]], s + 7, { ho: 1, w: 2.2 }) + hinh([[x + 14, y + H - 39], [x + W - 11, y + H - 40]], s + 8, { ho: 1, w: 2.6 });
      o += hinh([[x + 34, y + H - 42], [x + 33, y + H - 54], [x + 52, y + H - 54], [x + 51, y + H - 42]], s + 9, { to: '#fff', w: 2 }) + hinh([[x + 38, y + H - 60], [x + 41, y + H - 66], [x + 38, y + H - 72]], s + 10, { ho: 1, tron: 1, w: 1.7 }) + hinh([[x + 47, y + H - 60], [x + 50, y + H - 66], [x + 47, y + H - 72]], s + 11, { ho: 1, tron: 1, w: 1.7 });
      o += hinh(q(vom(0)), s + 12, { to: '#52D8F0', bien: .45 });
      for (i = 1; i < 4; i++) { var vx = x + i * W / 4, vy = y + r - Math.sqrt(Math.max(0, r * r - (vx - x - r) * (vx - x - r))) + 3; o += hinh(q([[vx, i === 2 ? y + 66 : vy], [vx, y + H - 4]]), s + 13 + i, { ho: 1, w: 1.8 }); }
      o += hinh(q(elip(x + r, y + 46, 15, 15, 10)), s + 18, { to: '#FFF3C4', tron: 1, w: 2.2 }) + hinh(q([[x + r, y + 31], [x + r, y + 61]]), s + 19, { ho: 1, w: 1.7 }) + hinh(q([[x + r - 15, y + 46], [x + r + 15, y + 46]]), s + 20, { ho: 1, w: 1.7 });
      o += hinh(q(elip(x + W - 11, y + 98, 4.4, 4.4, 7)), s + 21, { to: VANG, tron: 1, w: 2 });
      /* mèo */
      o += hinh([[213, 190], [226, 186], [228, 170], [221, 164]], s + 22, { ho: 1, tron: 1, w: 3 });
      o += hinh([[186, 196], [185, 182], [189, 164], [200, 158], [210, 164], [216, 182], [216, 196], [201, 195]], s + 23, { to: '#FF8A5C', w: 2.3, tron: 1 });
      o += hinh([[183, 153], [184, 136], [192, 143], [202, 142], [210, 135], [212, 152], [209, 160], [203, 165], [192, 165], [186, 161]], s + 24, { to: '#FF8A5C', w: 2.3 });
      o += '<g fill="' + MUC + '"><circle cx="193" cy="152.5" r="1.9"/><circle cx="203.5" cy="152" r="1.9"/></g>' + hinh([[196, 157], [198.5, 158.5], [201, 157]], s + 25, { ho: 1, w: 1.5, bien: .3 });
      return o;
    },
    /* 3. Cửa tròn mở ra vũ trụ: giữ dáng tròn đang quen, trong là hành tinh và sao */
    vutru: function (mo, s) {
      var cx = 138, cy = 112, R = 76, q = quay(cx - R, cy, R * 2, mo * .93), o = '', i;
      o += hinh(elip(cx, cy, R + 13, R + 13, 18), s + 1, { to: '#fff', tron: 1, w: 2.8 });
      for (i = 0; i < 12; i++) { var g = i / 12 * 6.2832 + .26; o += hinh(elip(cx + Math.cos(g) * (R + 7), cy + Math.sin(g) * (R + 7), 1.9, 1.9, 6), s + 60 + i, { to: VANG, tron: 1, w: 1.4, bien: .3 }); }
      o += hinh(elip(cx, cy, R, R, 18), s + 2, { to: '#2B4FC7', tron: 1 });
      [[-30, -40, 8], [34, -48, 6], [48, 22, 7], [-46, 14, 5], [-14, 52, 7], [22, 54, 4]].forEach(function (a, k) { o += hinh(sao(cx + a[0], cy + a[1], a[2], s + k), s + 80 + k, { to: VANG, khongVien: 1, bien: .5 }); });
      o += hinh(elip(cx + 4, cy, 25, 25, 12), s + 3, { to: '#FF8A5C', tron: 1, muc: '#fff', w: 2.3 });
      o += hinh([[cx - 14, cy - 9], [cx + 2, cy - 5], [cx + 20, cy - 12]], s + 4, { ho: 1, tron: 1, muc: '#fff', w: 1.8 });
      o += hinh([[cx - 20, cy + 3], [cx - 38, cy + 15], [cx - 28, cy + 21], [cx + 6, cy + 10], [cx + 40, cy - 9], [cx + 43, cy - 17], [cx + 28, cy - 13]], s + 5, { ho: 1, tron: 1, muc: VANG, w: 3.4 });
      o += hinh(q(elip(cx, cy, R, R, 20)), s + 12, { to: '#52D8F0', tron: 1 });
      o += hinh(q(elip(cx, cy, R - 12, R - 12, 18)), s + 13, { tron: 1, w: 1.8 });
      o += hinh(q(elip(cx, cy - 14, 30, 30, 14)), s + 14, { to: '#2B4FC7', tron: 1, w: 2.4 });
      o += hinh(q(sao(cx - 2, cy - 14, 17, 2)), s + 15, { to: VANG, w: 1.8, muc: '#fff', bien: .6 });
      o += hinh(q([[cx - 26, cy + 38], [cx + 26, cy + 37]]), s + 16, { ho: 1, w: 5 });
      o += hinh(q(elip(cx + R - 6, cy + 2, 4, 9, 9)), s + 17, { to: VANG, tron: 1, w: 2 });
      return o;
    },
    /* 4. Cửa chớp Sài Gòn: hai cánh, giàn hoa giấy, trong nhà có quạt trần */
    chop: function (mo, s) {
      var x = 80, y = 44, W = 92, H = 150, q1 = quay(x, y + H / 2, W / 2, mo), q2 = quay(x + W, y + H / 2, -W / 2, mo), o = '', i;
      o += hinh([[24, 195], [230, 194]], s + 1, { ho: 1, w: 2.8 }) + hinh(hcn(x - 9, y - 8, W + 18, H + 9), s + 2, { to: '#fff' }) + hinh(hcn(x, y, W, H), s + 3, { to: VANG });
      o += hinh([[x + 46, y + 2], [x + 46, y + 20]], s + 4, { ho: 1, w: 2 }) + hinh([[x + 14, y + 25], [x + 44, y + 19], [x + 78, y + 26], [x + 48, y + 28]], s + 5, { to: '#FF8A5C', w: 2, tron: 1 });
      o += hinh([[x + 22, y + H - 3], [x + 23, y + H - 34], [x + 70, y + H - 34], [x + 71, y + H - 3]], s + 6, { ho: 1, w: 2.2 }) + hinh([[x + 14, y + H - 35], [x + 78, y + H - 36]], s + 7, { ho: 1, w: 2.8 });
      o += hinh([[x + 38, y + H - 38], [x + 36, y + H - 60], [x + 56, y + H - 60], [x + 54, y + H - 38]], s + 8, { to: '#fff', w: 2 }) + hinh([[x + 37, y + H - 49], [x + 55, y + H - 49]], s + 9, { ho: 1, w: 1.7 }) + hinh([[x + 47, y + H - 60], [x + 52, y + H - 72]], s + 10, { ho: 1, w: 1.8 });
      [[q1, x], [q2, x + W / 2]].forEach(function (c, k) {
        o += hinh(c[0](hcn(c[1], y, W / 2, H)), s + 11 + k, { to: '#5CCB7A' }) + hinh(c[0](hcn(c[1] + 8, y + 12, W / 2 - 16, 74)), s + 13 + k, { w: 2 }) + hinh(c[0](hcn(c[1] + 8, y + 98, W / 2 - 16, 40)), s + 15 + k, { w: 2 });
        for (i = 0; i < 6; i++) o += hinh(c[0]([[c[1] + 9, y + 22 + i * 10.5], [c[1] + W / 2 - 9, y + 21 + i * 10.5]]), s + 17 + k * 8 + i, { ho: 1, w: 1.6, bien: .5 });
        o += hinh(c[0](elip(c[1] + (k ? 5 : W / 2 - 5), y + 92, 2.8, 2.8, 6)), s + 34 + k, { to: VANG, tron: 1, w: 1.7, bien: .3 });
      });
      o += hinh([[56, 34], [92, 24], [128, 30], [166, 22], [196, 36], [204, 62]], s + 36, { ho: 1, tron: 1, w: 2, muc: '#2F9E55' });
      [[58, 36, 9], [74, 27, 8], [94, 25, 10], [113, 30, 7], [133, 28, 9], [153, 25, 8], [174, 26, 10], [193, 37, 9], [203, 55, 8], [200, 72, 6], [54, 52, 6]].forEach(function (a, k) { o += hinh(elip(a[0], a[1], a[2], a[2] * .85, 7), s + 40 + k, { to: k % 3 === 1 ? '#FF9EB5' : '#FF5C8A', tron: 1, w: 1.9, bien: 1.6 }); });
      return o;
    },
    /* 5. Cửa lùa giấy: kéo sang bên thấy trăng và cành hoa */
    lua: function (mo, s) {
      var x = 54, y = 34, W = 142, H = 152, n = W / 2, k = x + n - (n - 10) * mo, o = '', i;
      function canh(a, sd, m) {
        var r = hinh(hcn(a, y, n, H), s + sd, { to: m }), j;
        for (j = 1; j < 3; j++) r += hinh([[a + j * n / 3, y + 3], [a + j * n / 3, y + 112]], s + sd + j, { ho: 1, w: 1.7, bien: .5 });
        for (j = 1; j < 5; j++) r += hinh([[a + 3, y + j * 28], [a + n - 3, y + j * 28]], s + sd + 3 + j, { ho: 1, w: 1.7, bien: .5 });
        return r + hinh(hcn(a + 6, y + 120, n - 12, 25), s + sd + 9, { to: '#FF8A5C', w: 1.9 });
      }
      o += hinh([[24, 195], [230, 194]], s + 1, { ho: 1, w: 2.8 }) + hinh(hcn(x - 10, y - 10, W + 20, H + 20), s + 2, { to: '#B5744A' });
      o += hinh(hcn(x, y, W, H), s + 3, { to: '#2B4FC7' });
      o += hinh(elip(x + 106, y + 40, 21, 21, 12), s + 4, { to: '#FFF3C4', tron: 1, muc: '#fff', w: 2 });
      o += hinh([[x + W, y + 92], [x + 122, y + 84], [x + 104, y + 92], [x + 84, y + 84]], s + 5, { ho: 1, tron: 1, muc: '#fff', w: 3 }) + hinh([[x + 112, y + 88], [x + 104, y + 74]], s + 6, { ho: 1, muc: '#fff', w: 2.2 });
      [[86, 82], [103, 72], [106, 94], [122, 82], [134, 92], [95, 90]].forEach(function (a, j) { o += hinh(elip(x + a[0], y + a[1], 5.4, 5.4, 6), s + 60 + j, { to: '#FF9EB5', tron: 1, muc: '#fff', w: 1.4, bien: 1 }); });
      [[88, 24, 5], [130, 66, 4], [82, 56, 4]].forEach(function (a, j) { o += hinh(sao(x + a[0], y + a[1], a[2], s + j), s + 66 + j, { to: VANG, khongVien: 1, bien: .4 }); });
      o += hinh([[x + 72, y + H - 14], [x + 96, y + H - 26], [x + 120, y + H - 16], [x + W - 2, y + H - 24], [x + W - 1, y + H - 2], [x + 72, y + H - 2]], s + 7, { to: '#52D8F0', w: 2 });
      o += canh(x, 20, '#FFF8E1') + canh(k, 32, '#FFFDF6') + hinh(elip(k + n - 9, y + 80, 3, 7, 8), s + 44, { to: VANG, tron: 1, w: 1.8, bien: .4 });
      return o;
    },
    /* 6. Thang máy lên tầng mây */
    thangmay: function (mo, s) {
      var x = 76, y = 46, W = 98, H = 146, n = W / 2, d = (n - 5) * mo, o = '';
      o += hinh([[24, 195], [230, 194]], s + 1, { ho: 1, w: 2.8 }) + hinh(hcn(x - 16, y - 34, W + 32, H + 36), s + 2, { to: '#FFF3C4' }) + hinh(hcn(x, y, W, H), s + 3, { to: '#52D8F0' });
      o += '<g clip-path="url(#cuacat)">';
      [0, 1, 2, 3, 4].forEach(function (i) { o += hinh([[x + 49, y + 66], [x + 12 + i * 19, y - 4]], s + 70 + i, { ho: 1, muc: '#fff', w: 2 }); });
      o += hinh(elip(x + 50, y + 62, 19, 19, 11), s + 4, { to: VANG, tron: 1, w: 2.3 });
      o += hinh([[x + 6, y + 92], [x + 14, y + 74], [x + 30, y + 78], [x + 40, y + 66], [x + 56, y + 74], [x + 70, y + 66], [x + 82, y + 78], [x + 94, y + 84], [x + 92, y + 100], [x + 50, y + 104], [x + 10, y + 102]], s + 5, { to: '#fff', tron: 1, w: 2.2 });
      o += hinh([[x + 28, y + H], [x + 40, y + 104], [x + 60, y + 104], [x + 74, y + H]], s + 6, { to: '#FFF3C4', w: 2 });
      [114, 124, 135].forEach(function (a, i) { o += hinh([[x + 38 - i * 4, y + a], [x + 62 + i * 4, y + a - 1]], s + 80 + i, { ho: 1, w: 1.7 }); });
      [[x - d, 0], [x + n + d, 1]].forEach(function (c) {
        o += hinh(hcn(c[0], y, n, H), s + 7 + c[1], { to: '#FF8A5C' }) + hinh(hcn(c[0] + 9, y + 12, n - 18, H - 24), s + 9 + c[1], { w: 1.9 }) + hinh([[c[0] + n / 2, y + 40], [c[0] + n / 2 + 9, y + 73], [c[0] + n / 2, y + 106], [c[0] + n / 2 - 9, y + 73]], s + 11 + c[1], { to: VANG, w: 1.8 });
      });
      o += '</g>' + hinh(hcn(x, y, W, H), s + 13, {}) + '<defs><clipPath id="cuacat"><rect x="' + x + '" y="' + y + '" width="' + W + '" height="' + H + '"/></clipPath></defs>';
      o += hinh([[x + 16, y - 7], [x + 20, y - 22], [x + 49, y - 30], [x + 78, y - 22], [x + 82, y - 7]], s + 14, { to: '#fff', w: 2.2 });
      var g = Math.PI * (1.18 + .64 * mo); o += hinh([[x + 49, y - 8], [x + 49 + Math.cos(g) * 21, y - 8 + Math.sin(g) * 17]], s + 15, { ho: 1, w: 2.6, muc: '#E5484D', bien: .4 });
      o += hinh(hcn(204, 104, 17, 34), s + 16, { to: '#fff', w: 2 }) + hinh(elip(212.5, 113, 4, 4, 7), s + 17, { to: mo > .5 ? VANG : '#fff', tron: 1, w: 1.7, bien: .3 }) + hinh(elip(212.5, 128, 4, 4, 7), s + 18, { to: mo > .5 ? '#fff' : VANG, tron: 1, w: 1.7, bien: .3 });
      return o;
    },
    /* 7. Lều của người lang thang: vén rèm thấy đèn và ba lô */
    leu: function (mo, s) {
      var o = '', T = [125, 44], L = 88, R = 162, D = 194, a = L + (125 - L) * (1 - mo), b = R - (R - 125) * (1 - mo);
      o += hinh(elip(204, 46, 15, 15, 10), s + 1, { to: '#FFF3C4', tron: 1, w: 2.2 }) + hinh(sao(44, 52, 9, 1), s + 2, { to: VANG, w: 1.8, bien: .5 }) + hinh(sao(70, 26, 6, 3), s + 3, { to: VANG, w: 1.6, bien: .4 }) + hinh(sao(172, 24, 6, 4), s + 4, { to: VANG, w: 1.6, bien: .4 });
      o += hinh([[14, 195], [236, 194]], s + 5, { ho: 1, w: 2.8 });
      o += hinh([[125, 36], [212, 194], [38, 194]], s + 6, { to: '#FF8A5C' }) + hinh([[117, 24], [125, 38], [134, 23]], s + 7, { ho: 1, w: 2.6 });
      o += hinh([[84, 111], [62, 194]], s + 8, { ho: 1, w: 1.8 }) + hinh([[166, 111], [188, 194]], s + 9, { ho: 1, w: 1.8 });
      o += hinh([T, [R, D], [L, D]], s + 10, { to: VANG });
      o += hinh([[125, 74], [125, 96]], s + 11, { ho: 1, w: 1.8 }) + hinh([[118, 97], [132, 97], [135, 114], [115, 114]], s + 12, { to: '#fff', w: 2 }) + hinh(elip(125, 106, 3, 4, 6), s + 13, { to: '#FF6B5E', tron: 1, w: 1.5, bien: .3 });
      o += hinh([[111, 192], [109, 164], [116, 150], [134, 150], [141, 164], [139, 192]], s + 14, { to: '#5CCB7A', w: 2.2 }) + hinh(hcn(115, 170, 20, 15), s + 15, { to: '#fff', w: 1.8 }) + hinh([[119, 150], [121, 142], [130, 142], [131, 150]], s + 16, { ho: 1, w: 2 });
      o += hinh([T, [(T[0] + a) / 2 - 7 * mo, 126], [a, D], [L, D]], s + 17, { to: '#52D8F0' }) + hinh([T, [R, D], [b, D], [(T[0] + b) / 2 + 7 * mo, 126]], s + 18, { to: '#52D8F0' });
      if (mo < .3) [92, 122, 152, 178].forEach(function (v, i) { o += hinh([[121, v], [129, v - 1]], s + 20 + i, { ho: 1, w: 2.2, bien: .4 }); });
      o += hinh([[214, 193], [212, 176], [220, 160], [226, 174], [232, 168], [234, 193]], s + 25, { to: '#FF6B5E', w: 2 }) + hinh([[219, 193], [220, 180], [224, 174], [228, 182], [227, 193]], s + 26, { to: VANG, khongVien: 1 }) + hinh([[206, 196], [240, 191]], s + 27, { ho: 1, w: 3.4 }) + hinh([[207, 191], [239, 197]], s + 28, { ho: 1, w: 3.4 });
      return o;
    },
    /* 8. Lâu đài cầu kéo: cầu hạ xuống là mở */
    laudai: function (mo, s) {
      var o = '', x = 96, W = 58, D = 172, H = 74, c = Math.cos(mo * 1.95), ty = D - H * c, no = 1 + .3 * Math.sin(mo * 1.95), i;
      function thap(a, w, t, sd) { return hinh([[a, D], [a, t + 12], [a - 4, t + 12], [a - 4, t], [a + w * .22, t], [a + w * .22, t + 6], [a + w * .39, t + 6], [a + w * .39, t], [a + w * .61, t], [a + w * .61, t + 6], [a + w * .78, t + 6], [a + w * .78, t], [a + w + 4, t], [a + w + 4, t + 12], [a + w, t + 12], [a + w, D]], s + sd, { to: '#fff', bien: .6 }); }
      o += hinh([[74, 172], [74, 66], [88, 66], [88, 74], [102, 74], [102, 66], [117, 66], [117, 74], [133, 74], [133, 66], [148, 66], [148, 74], [162, 74], [162, 66], [176, 66], [176, 172]], s + 1, { to: '#FFF3C4', bien: .6 });
      o += thap(38, 38, 48, 2) + thap(174, 38, 48, 3);
      [[57, 48, '#FF6B5E'], [193, 48, '#52D8F0']].forEach(function (a, k) { o += hinh([[a[0], a[1]], [a[0], 18]], s + 4 + k, { ho: 1, w: 2.2 }) + hinh([[a[0], 18], [a[0] + 24, 25], [a[0], 33]], s + 6 + k, { to: a[2], w: 2 }) + hinh([[a[0] - 6, 100], [a[0] - 6, 86], [a[0], 80], [a[0] + 6, 86], [a[0] + 6, 100]], s + 8 + k, { to: MUC, w: 1.8 }); });
      function cong(d) { var p = [[x + d, D]]; for (var j = 0; j <= 10; j++) { var g = Math.PI * (1 + j / 10); p.push([x + W / 2 + Math.cos(g) * (W / 2 - d), D - H + W / 2 + Math.sin(g) * (W / 2 - d)]); } p.push([x + W - d, D]); return p; }
      o += hinh(cong(-6), s + 10, { to: '#fff', bien: .5 }) + hinh(cong(0), s + 11, { to: VANG, bien: .5 });
      o += hinh([[116, 170], [118, 146], [132, 146], [134, 170]], s + 12, { to: '#FF8A5C', w: 2 }) + hinh([[113, 146], [115, 132], [121, 139], [125, 129], [130, 139], [136, 132], [137, 146]], s + 13, { to: '#FF6B5E', w: 2 });
      o += hinh([[14, 176], [36, 170], [60, 177], [88, 171], [125, 177], [162, 171], [190, 177], [214, 170], [238, 176], [238, 208], [14, 208]], s + 14, { to: '#52D8F0', khongVien: 1 });
      o += hinh([[14, 176], [36, 170], [60, 177], [88, 171], [125, 177], [162, 171], [190, 177], [214, 170], [238, 176]], s + 14, { ho: 1, tron: 1, w: 2.4 }) + hinh([[24, 194], [38, 190], [52, 195]], s + 15, { ho: 1, tron: 1, w: 1.9 }) + hinh([[192, 196], [207, 191], [222, 196]], s + 16, { ho: 1, tron: 1, w: 1.9 });
      function van(u, v) { var kk = 1 + (no - 1) * v; return [125 + (u - .5) * W * kk, D + (ty - D) * v]; }
      o += hinh([[x + 2, 112], van(.04, 1)], s + 17, { ho: 1, w: 1.8 }) + hinh([[x + W - 2, 112], van(.96, 1)], s + 18, { ho: 1, w: 1.8 });
      o += hinh([van(0, 0), van(0, 1), van(1, 1), van(1, 0)], s + 19, { to: '#C98A5B' });
      for (i = 1; i < 5; i++) o += hinh([van(i / 5, .03), van(i / 5, .97)], s + 20 + i, { ho: 1, w: 1.7, bien: .4 });
      o += hinh([van(.02, .8), van(.98, .8)], s + 26, { ho: 1, w: 2.6, bien: .5 });
      return o;
    },
    /* 9. Nhà nấm trong rừng, có ốc sên */
    nam: function (mo, s) {
      var x = 100, y = 112, W = 50, H = 82, q = quay(x, y + H / 2, W, mo), o = '';
      function vom(d) { var p = [[x + d, y + H]]; for (var i = 0; i <= 12; i++) { var g = Math.PI * (1 + i / 12); p.push([x + W / 2 + Math.cos(g) * (W / 2 - d), y + W / 2 + Math.sin(g) * (W / 2 - d)]); } p.push([x + W - d, y + H]); return p; }
      o += hinh([[24, 195], [230, 194]], s + 1, { ho: 1, w: 2.8 });
      o += hinh([[172, 46], [173, 22], [186, 22], [186, 58]], s + 2, { to: '#fff', w: 2.2 }) + hinh([[180, 16], [186, 9], [180, 3], [187, -4]], s + 3, { ho: 1, tron: 1, w: 2 });
      o += hinh([[72, 194], [80, 150], [76, 98], [174, 98], [170, 150], [180, 194]], s + 4, { to: '#FFF3C4' });
      o += hinh([[36, 104], [34, 84], [52, 50], [88, 24], [126, 16], [164, 24], [198, 52], [216, 86], [213, 104], [170, 110], [125, 107], [80, 111]], s + 5, { to: '#FF6B5E', tron: 1, w: 2.8 });
      [[82, 54, 13, 10], [126, 40, 11, 9], [166, 60, 14, 11], [118, 78, 12, 9], [62, 86, 9, 8], [194, 88, 8, 8]].forEach(function (a, k) { o += hinh(elip(a[0], a[1], a[2], a[3], 9), s + 10 + k, { to: '#fff', tron: 1, w: 2, bien: 1.2 }); });
      o += hinh(vom(-5), s + 17, { to: '#fff', bien: .4 }) + hinh(vom(0), s + 18, { to: VANG, bien: .4 });
      o += hinh([[x + 12, y + H - 1], [x + 13, y + 50], [x + 38, y + 50], [x + 39, y + H - 1]], s + 19, { to: '#FF8A5C', w: 2 }) + hinh([[x + 13, y + 62], [x + 38, y + 61]], s + 20, { ho: 1, w: 1.8 }) + hinh(elip(x + 25, y + 42, 7, 7, 8), s + 21, { to: '#fff', tron: 1, w: 1.9 }) + hinh([[x + 25, y + 38], [x + 25, y + 42], [x + 28, y + 43]], s + 22, { ho: 1, w: 1.5, bien: .3 });
      o += hinh(q(vom(0)), s + 23, { to: '#5CCB7A', bien: .4 }) + hinh(q([[x + W / 2, y + 2], [x + W / 2, y + H - 2]]), s + 24, { ho: 1, w: 1.8 }) + hinh(q([[x + 25, y + 34], [x + 19, y + 27], [x + 21, y + 20], [x + 25, y + 23], [x + 29, y + 20], [x + 31, y + 27]]), s + 25, { to: '#FF6B5E', w: 1.9, tron: 1, bien: .4 }) + hinh(q(elip(x + W - 8, y + 48, 3.2, 3.2, 7)), s + 26, { to: VANG, tron: 1, w: 1.8, bien: .4 });
      o += hinh([[194, 193], [196, 189], [216, 189], [220, 176], [226, 175], [227, 186], [222, 193]], s + 30, { to: '#FFF3C4', w: 2.1 }) + hinh(elip(206, 179, 11, 11, 9), s + 31, { to: '#52D8F0', tron: 1, w: 2.1 }) + hinh([[206, 186], [200, 180], [205, 174], [211, 178], [207, 181]], s + 32, { ho: 1, tron: 1, w: 1.7, bien: .3 }) + hinh([[221, 176], [219, 168]], s + 33, { ho: 1, w: 1.7 }) + hinh([[225, 175], [228, 167]], s + 34, { ho: 1, w: 1.7 });
      return o + co(48, 194, s + 35) + co(62, 195, s + 36);
    },
    /* 10. Tủ áo mở ra rừng tuyết */
    tuao: function (mo, s) {
      var x = 74, y = 40, W = 102, H = 140, q1 = quay(x, y + H / 2, W / 2, mo), q2 = quay(x + W, y + H / 2, -W / 2, mo), o = '';
      o += hinh([[24, 195], [230, 194]], s + 1, { ho: 1, w: 2.8 }) + hinh([[70, 184], [72, 195], [82, 195], [84, 184]], s + 2, { to: '#C98A5B', w: 2.2 }) + hinh([[166, 184], [168, 195], [178, 195], [180, 184]], s + 3, { to: '#C98A5B', w: 2.2 });
      o += hinh(hcn(x - 9, y - 6, W + 18, H + 13), s + 4, { to: '#C98A5B' }) + hinh([[58, 34], [62, 24], [92, 22], [125, 9], [158, 22], [188, 24], [192, 34]], s + 5, { to: '#C98A5B' }) + hinh(sao(125, 23, 7, 2), s + 6, { to: VANG, w: 1.6, bien: .4 });
      o += hinh(hcn(x, y, W, H), s + 7, { to: '#2B4FC7' });
      o += hinh([[x + 2, y + 112], [x + 28, y + 102], [x + 56, y + 110], [x + 82, y + 100], [x + W - 2, y + 108], [x + W - 1, y + H - 2], [x + 1, y + H - 2]], s + 8, { to: '#fff', w: 1.8, muc: '#fff' });
      [[26, 104, 1], [76, 102, .82]].forEach(function (a, k) { for (var j = 0; j < 3; j++) { var t = a[1] - 16 * j * a[2], r = (17 - j * 3.6) * a[2]; o += hinh([[x + a[0] - r, t], [x + a[0], t - 26 * a[2]], [x + a[0] + r, t]], s + 10 + k * 4 + j, { to: '#5CCB7A', muc: '#fff', w: 1.8, bien: .5 }); } });
      o += hinh([[x + 52, y + 124], [x + 52, y + 74]], s + 18, { ho: 1, w: 2.6, muc: '#fff' }) + hinh([[x + 47, y + 74], [x + 46, y + 61], [x + 52, y + 55], [x + 58, y + 61], [x + 57, y + 74]], s + 19, { to: VANG, muc: '#fff', w: 1.9 });
      [[12, 18], [30, 34], [46, 14], [62, 38], [82, 20], [92, 46], [14, 52], [70, 60]].forEach(function (a, k) { o += '<circle cx="' + (x + a[0] + ngau(s + k) * 1.5).toFixed(1) + '" cy="' + (y + a[1] + ngau(s + k + 9) * 1.5).toFixed(1) + '" r="2.1" fill="#fff"/>'; });
      [[q1, x], [q2, x + W / 2]].forEach(function (c, k) {
        o += hinh(c[0](hcn(c[1], y, W / 2, H)), s + 21 + k, { to: '#FF8A5C' }) + hinh(c[0](hcn(c[1] + 9, y + 11, W / 2 - 18, 56)), s + 23 + k, { to: '#FFB08F', w: 1.9 }) + hinh(c[0](hcn(c[1] + 9, y + 84, W / 2 - 18, 44)), s + 25 + k, { to: '#FFB08F', w: 1.9 }) + hinh(c[0](elip(c[1] + (k ? 6 : W / 2 - 6), y + 75, 3, 3, 7)), s + 27 + k, { to: VANG, tron: 1, w: 1.8, bien: .3 });
      });
      return o;
    }
  };
  return { ds: Object.keys(MAU), hinh: hinh,
    ve: function (mau, mo, s) { return '<svg viewBox="0 0 250 222" width="250" height="222" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:block;overflow:visible">' + MAU[mau](mo, s) + '</svg>'; } };
})();
/* THUẦN: thứ tự 10 mẫu của một người trong một vòng 10 ngày. */
function ccCuaXao(ten, vong) {
  var ds = CC_CUA.ds.slice(), so = 7, i, chu = ten + '|' + vong;
  for (i = 0; i < chu.length; i++) so = (so * 31 + chu.charCodeAt(i)) % 2147483647;
  for (i = ds.length - 1; i > 0; i--) { so = so * 48271 % 2147483647; var j = so % (i + 1), t = ds[i]; ds[i] = ds[j]; ds[j] = t; }
  return ds;
}
/* THUẦN: mẫu cửa hôm nay. Mỗi người một thứ tự riêng, đủ 10 mẫu mới lặp, hai ngày liền không trùng. Vào ca và Ra ca
   trong ngày cùng một cửa. Tính từ tên và ngày nên không phải lưu gì. */
function ccCuaMau(ten, luc) {
  var n = CC_CUA.ds.length, ngay = Math.floor(Date.parse(String(luc || '').slice(0, 10) + 'T00:00:00Z') / 864e5) || 0, vong = Math.floor(ngay / n);
  var ds = ccCuaXao(String(ten || ''), vong);
  if (ds[0] === ccCuaXao(String(ten || ''), vong - 1)[n - 1]) { var t = ds[0]; ds[0] = ds[1]; ds[1] = t; }
  return ds[ngay - vong * n];
}
/* THUẦN: nút chấm công. o: khoa (thuộc tính bấm), nhan (cho máy đọc màn), mau (xanh Vào ca, cam Ra ca, xam khoá), chu, phu, ten, luc. */
var CC_CUA_MAU = { xanh: ['#15803d', '#fff'], cam: ['#c2410c', '#fff'], xam: ['#d0d5dd', '#344054'] };
function ccNutCua(o) {
  var m = CC_CUA_MAU[o.mau], xam = o.mau === 'xam', mau = ccCuaMau(o.ten, o.luc);
  return '<button type="button" ' + o.khoa + '="1" data-ccmau="' + o.mau + '" aria-label="' + h(o.nhan) + '"' + (xam ? ' aria-disabled="true"' : '') +
    ' style="margin:8px auto 14px;width:250px;padding:0;border:0;border-radius:24px;background:none;box-shadow:none;color:' + m[1] + ';display:flex;flex-direction:column;align-items:center;cursor:' + (o.khoa === 'data-ccchuahs' ? 'not-allowed' : 'pointer') + '">' +
    '<span data-cccua="' + mau + '" style="display:block;width:250px;height:222px' + (xam ? ';filter:grayscale(1);opacity:.55' : '') + '">' + CC_CUA.ve(mau, o.mau === 'xanh' ? 1 : 0, 7) + '</span>' +
    '<span style="position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;width:236px;min-height:64px;box-sizing:border-box;padding:9px 18px 7px;margin-top:2px;background:' + m[0] + ' content-box">' +
    '<svg viewBox="0 0 230 62" preserveAspectRatio="none" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible">' +
    CC_CUA.hinh([[8, 4], [222, 3], [227, 30], [221, 58], [9, 59], [3, 31]], 97, { to: m[0], w: 2.4, bien: 1.2 }) + '</svg>' +
    '<span style="position:relative;font-size:' + (String(o.chu).length > 12 ? 18 : 22) + 'px;line-height:1.2;font-weight:700;letter-spacing:.06em;text-transform:uppercase">' + h(o.chu) + '</span>' +
    '<span style="position:relative;font-size:15px;line-height:1.3;font-weight:600;overflow-wrap:anywhere">' + h(o.phu) + '</span></span></button>';
}
/* Chấm xong mới chạy: Vào ca cửa đóng, Ra ca cửa mở, khoảng một giây. Trả 1 khi đã chạy, 0 khi bỏ qua (điện thoại đặt
   Giảm chuyển động, hoặc nút không còn trên màn). Chấm hỏng thì cửa đứng yên, để cửa đóng luôn có nghĩa là đã ghi. */
var CC_CUA_NHIP = [.96, .82, .6, .36, .16, .04, 0, .05, 0];
function ccCuaChay(ra, ten, luc) {
  var o = document.querySelector('[data-cccua]'), yen = true;
  try { yen = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { }
  if (!o || yen) return Promise.resolve(0);
  var mau = ccCuaMau(ten, luc);
  return new Promise(function (xong) {
    var i = 0;
    (function buoc() {
      if (i >= CC_CUA_NHIP.length || !document.body.contains(o)) { setTimeout(function () { xong(1); }, 350); return; }
      var dong = CC_CUA_NHIP[i];
      o.innerHTML = CC_CUA.ve(mau, ra ? 1 - dong : dong, i === CC_CUA_NHIP.length - 1 ? 7 : 7 + i % 3 * 11);
      i++; setTimeout(buoc, 70);
    })();
  });
}
