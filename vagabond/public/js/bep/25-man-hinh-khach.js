/* ---------- Man hinh phu cho khach (CFD) - phan PHAT (anh Viet 20/08/2026)

   Quay TCV co mot man hinh nho quay ra phia khach. Truoc nay no khong hien
   gi ca, nen khach chuyen khoan phai chom nguoi qua nhin man hinh cua thu
   ngan de quet ma QR. Vua bat tien vua khong dep, va thu ngan phai xoay
   may tinh moi lan.

   Ba dieu da chot truoc khi viet dong nay
   ---------------------------------------
   1. TRANG /man-hinh-khach KHONG GOI MOT API NAO. Toan bo du lieu di qua
      BroadcastChannel tu tab tinh tien sang. Ly do: neu trang do goi API ma
      phien dang nhap het han thi Frappe da ra form dang nhap, va cai form
      do se nam chan giua man hinh ngay truoc mat khach. Man hinh khach chi
      la cai ti vi, khong phai mot phien lam viec.

   2. RANH GIOI RIENG TU. Man hinh nay quay ra cho dong nguoi qua lai. Chi
      duoc bay: ten mon, so luong, so tien, ma QR, va tinh trang da nhan
      tien. TUYET DOI khong bay so dien thoai, ma khach, hang the, diem tich
      luy, cong no hay ma so thue. Ca kiem thu nhom 50 chot lai dieu nay:
      them mot o cam vao goi tin la cong kiem do ngay.

   3. TRANG THAI PHAI NHIN THAY DUOC. Khoi tren man tinh tien noi that ra
      la man hinh khach dang bat hay chua, dua tren tin bao "song" ma trang
      do gui nguoc lai. Khong bao "da gui" roi thoi. Bai hoc email ba ngay
      16/08: khong bao giao thanh cong khi chua co ai xac nhan.

   Vi sao co bat tay va nhip tim
   -----------------------------
   BroadcastChannel khong luu lai tin cu. Mo man hinh khach sau khi thu ngan
   da bam vai mon thi no khong nhan duoc gi het, man hinh trang tron. Nen no
   phat mot tin "xin", va tab tinh tien gui lai ngay goi cuoi cung.
   Nhip tim ba giay thi de chieu nguoc lai: tab tinh tien tat may, dong tab,
   hay mat dien, man hinh khach khong nhan nhip nua thi tu ve man chao chu
   khong dung im voi so tien cua khach truoc. */

var CFD_KENH = 'vagabond-cfd';
var CFD_GT = 1;               /* so hieu giao thuc, doi la doi ca hai ben */
var CFD_NHIP = 3000;          /* phat lai trang thai moi ba giay */
var CFD_SONG_HAN = 9000;      /* qua ngan nay khong nghe tin song la coi nhu tat */
var CFD_TRANG = '/man-hinh-khach';

var cfdBang = null;      /* BroadcastChannel; null la trinh duyet nay khong co */
var cfdTab = '';         /* ma rieng cua tab tinh tien nay */
var cfdHen = null;       /* id nhip tim */
var cfdGoiCuoi = null;   /* goi tin gui gan nhat, de tra loi khi co ai xin */
var cfdSongLuc = 0;      /* luc cuoi cung man hinh khach bao no con song */
var CFD_QC_NHIP = 300000; /* hỏi máy chủ danh sách quảng cáo năm phút một lần: món hết thì gỡ */
var cfdQcGoi = null, cfdQcLuc = 0, cfdQcDiem = '';

function cfdCo() {
  try { return typeof BroadcastChannel === 'function'; } catch (e) { return false; }
}

/* Ma tab sinh mot lan khi nap app. Hai tab tinh tien cung mo thi man hinh
   khach bam theo mot tab thoi, khong nhay qua nhay lai. */
function cfdMaTab() {
  if (cfdTab) return cfdTab;
  var chu = 'ACDEFGHJKLMNPQRSTUVWXY3456789';
  var s = '';
  for (var i = 0; i < 6; i++) s += chu.charAt(Math.floor(Math.random() * chu.length));
  cfdTab = s;
  return cfdTab;
}

function cfdKenh() {
  if (!cfdCo()) return null;
  if (cfdBang) return cfdBang;
  try { cfdBang = new BroadcastChannel(CFD_KENH); } catch (e) { cfdBang = null; return null; }
  cfdMaTab();
  cfdBang.onmessage = function (e) {
    var m = e && e.data;
    if (!m || m.gt !== CFD_GT) return;
    /* Man hinh khach vua mo, chua co gi de ve: gui lai ngay goi cuoi cung. */
    if (m.loai === 'xin') { if (cfdQcGoi) cfdPhat(cfdQcGoi); if (cfdGoiCuoi) cfdPhat(cfdGoiCuoi); return; }
    /* No bao con song: khoi tren man tinh tien doi chu ngay. */
    if (m.loai === 'song') { cfdSongLuc = Date.now(); cfdToan = m.to; cfdVeChip(); return; }
  };
  return cfdBang;
}

function cfdPhat(goi) {
  var k = cfdKenh();
  if (!k || !goi) return false;
  try { k.postMessage(goi); return true; } catch (e) { return false; }
}

/* ---------------------------------------------------------- phan thuan */

/* Dung goi tin trang thai. Ham THUAN: vao la vat the, ra la vat the, khong
   dung DOM, khong dung mang, nen ca kiem thu chay duoc bang node.

   DANH SACH O DUOC PHEP nam gon trong ham nay. Ai muon them o thi phai sua
   dung day, va ca kiem thu nhom 50 se soi lai. */
function cfdDungGoi(don, quay, phaiThu, qr, tab, luc, giamVi) {
  don = don || {};
  quay = quay || {};
  var mon = (don.mon || []).map(function (m) {
    return {
      ten: String(m.ten || ''),
      sl: Number(m.qty) || 0,
      tien: (Number(m.qty) || 0) * (Number(m.rate) || 0),
      /* ANH MON, them 01/09/2026 theo y anh Viet: *"hien thi ten mon anh
         mon, roi hien thi ma QR tren nen xanh robin egg cua branding"*.

         Anh mon KHONG phai du lieu rieng tu: no la anh san pham ai vao
         tiem cung nhin thay tren menu. Ranh gioi rieng tu cua man nay van
         nguyen: khong so dien thoai, khong ma khach, khong hang the,
         khong diem tich luy, khong cong no, khong ma so thue. */
      anh: String(m.anh || '')
    };
  });
  var tong = mon.reduce(function (t, m) { return t + m.tien; }, 0);
  var tra = Number(phaiThu) || 0;
  var g = {
    gt: CFD_GT,
    loai: 'trang_thai',
    tab: String(tab || ''),
    luc: Number(luc) || 0,
    man: mon.length ? 'don' : 'chao',
    quay: String(quay.ten || quay.ma || ''),
    /* Mã điểm bán: trang khách đối chiếu để không giữ món, giá của quầy khác. */
    ma_quay: String(quay.ma || ''),
    mon: mon,
    tong: tong,
    giam: Math.max(0, tong - tra),
    /* LY DO GIAM, do man tinh tien tinh san roi chuyen sang (xem
       posLyDoGiam ben 09-tinh-tien-quay.js). O day CHI chep lai mot nhan
       ngan, khong doc mot o rieng tu nao cua don - do la ly do phep tinh
       nam ben kia chu khong nam day. Nhan la "thanh vien" hay "uu dai",
       khong bao gio mang ten hang the. */
    giam_vi: String(giamVi || '').slice(0, 24),
    tra: tra,
    pt: String(don.pt || ''),
    qr: null
  };
  if (qr) {
    g.qr = {
      /* Tab màn khách mở trước nâng bản vẫn đọc url; chỉ gửi ảnh tại máy. */
      url: /^data:image\//.test(qr.url || '') ? String(qr.url) : '',
      bin: String(qr.bin || ''),
      tien: Number(qr.tien) || 0,
      nd: String(qr.nd || ''),
      ten: String(qr.ten || ''),
      bank: String(qr.bank || ''),
      stk: String(qr.stk || ''),
      nhan: Number(qr.nhan) || 0,
      du: !!qr.du
    };
  }
  return g;
}

/* Goi tin cam on sau khi luu hoa don xong. Khong mang theo mon nao, khong
   mang theo QR: viec cua no la doi man hinh sang loi cam on roi ve man
   chao, khong de so tien cua khach truoc nam lai tren man. */
function cfdGoiCamOn(quay, thu, tab, luc, diem) {
  quay = quay || {};
  return {
    gt: CFD_GT,
    loai: 'trang_thai',
    tab: String(tab || ''),
    luc: Number(luc) || 0,
    man: 'cam_on',
    quay: String(quay.ten || quay.ma || ''),
    /* Mã điểm bán: trang khách đối chiếu để không giữ món, giá của quầy khác. */
    ma_quay: String(quay.ma || ''),
    mon: [],
    tong: Number(thu) || 0,
    giam: 0,
    giam_vi: '',
    tra: Number(thu) || 0,
    pt: '',
    qr: null,
    /* So diem VUA CONG cua hoa don nay. Khong phai so du: so du la thu chi
       chu the moi can biet. Khong co diem thi de 0 va man hinh bo qua. */
    diem: Math.max(0, Math.round(Number(diem) || 0))
  };
}

/* ------------------------------------------------------ phan cham DOM */

function cfdNhipTat() { if (cfdHen) { clearInterval(cfdHen); cfdHen = null; } }

function cfdNhipBat() {
  cfdNhipTat();
  cfdHen = setInterval(function () {
    /* Roi man tinh tien thi thoi phat, khoi ban tin vo ich. Man hinh khach
       het chin muoi giay khong nghe gi se tu ve man chao. */
    if (!document.getElementById('posNd') && !document.getElementById('cfdBill')) {
      cfdNhipTat();
      /* Rời màn bill mà chưa thu (quay ra danh sách): trả màn khách về quảng cáo
         ngay, không để tiền của bàn này nằm lại chín mươi giây. */
      if (cfdLaBill && cfdGoiCuoi && cfdGoiCuoi.man === 'don') cfdXoaBill();
      return;
    }
    cfdQuangCao();
    if (!cfdGoiCuoi) return;
    cfdGoiCuoi.luc = Date.now();
    cfdPhat(cfdGoiCuoi);
  }, CFD_NHIP);
}

/* Day trang thai gio hang sang man hinh khach. Goi o cuoi scrPosQuay nen
   moi lan them mon, doi phuong thuc, hay SePay bao tien ve deu tu day. */
function cfdDay(don, quay, phaiThu, nguon, laApp, giamVi) {
  if (!cfdCo()) return;
  cfdLaBill = false;
  cfdQuangCao((quay && quay.ma) || '');
  var qr = null;
  if (!laApp && don && posLaCk(don.pt) && phaiThu > 0) {
    /* Truyen ma diem vao ca ba cho. De rong la ba ham roi ve tai khoan
       mac dinh, nen man hinh khach bay ma QR vao TAI KHOAN CHUNG trong khi
       man thu ngan bay ma QR vao tai khoan rieng cua diem - hai man mot
       ben mot neo, khach quet cai nao cung duoc va tien ve sai cho. */
    var maDiem = (quay && quay.ma) || '';
    var nd = posNoiDungCk(don.bill, maDiem, nguon, don.pt);
    var tk = posTkCk(don.pt, nguon, maDiem) || {};
    var anhQr = posQrUrl(nd, phaiThu, nguon, maDiem, don.pt);
    // Tab khách cũ chỉ hiểu ảnh; không gửi khối QR nếu dựng ảnh thất bại.
    if (anhQr) qr = {
        url: anhQr,
        bin: tk.bin || '', tien: phaiThu, nd: nd, ten: tk.ten || '', bank: tk.bank || '', stk: tk.stk || '',
        nhan: posSepayNhan || 0, du: (posSepayNhan || 0) >= phaiThu - 1
    };
  }
  cfdGoiCuoi = cfdDungGoi(don, quay, phaiThu, qr, cfdMaTab(), Date.now(), giamVi);
  cfdPhat(cfdGoiCuoi);
  cfdNhipBat();
}

/* ------------------------------------------ bill đã lưu, mở ra để thu

   Thu ngân Trần Cao Vân báo 01/01/2027: "khách order tại bàn, lúc ra về đến
   quầy thanh toán, màn hình phụ không hiện bill cũng không hiện mã qr". Bill
   của bàn nằm ở màn Hoá đơn (scrPosBill), mà trước nay chỉ giỏ hàng ở màn Tính
   tiền được đẩy sang đây.

   Chỉ bill ĐANG CHỜ THU mới lên màn khách. Mở xem bill cũ thì không: khách
   đang đứng ở quầy không được thấy đơn của người khác. */
var cfdLaBill = false;
function cfdBillCho(d) {
  return !!d && Number(d.docstatus) === 0 && !d.vgb_huy && (!!Number(d.vgb_tam_tinh) || !d.vgb_pt_thanh_toan);
}
/* Món của bill đổi sang dạng giỏ hàng. Combo giữ tiền thật của dòng. THUẦN. */
function cfdMonBill(mon, anhTheoMa) {
  return (mon || []).map(function (m) {
    var sl = Number(m.qty) || 0;
    return { ten: m.ten, qty: sl, anh: (anhTheoMa || {})[m.item_code] || m.anh || '',
      rate: m.combo_tien != null && sl ? Number(m.combo_tien) / sl : m.rate };
  });
}
function cfdAnhMon(items) {
  var ra = {};
  (typeof dsItemsCache !== 'undefined' && dsItemsCache || []).forEach(function (x) { if (x.image) ra[x.name] = x.image; });
  (items || []).forEach(function (x) { if (x.image) ra[x.item_code] = x.image; });
  return ra;
}
function cfdDayBill(b) {
  if (!cfdCo()) return;
  cfdDay({ bill: b.ma, pt: b.pt, mon: cfdMonBill(b.mon, b.anh) }, b.quay, b.phaiThu, b.nguon, b.khongQr, b.giamVi);
  cfdLaBill = true;
}
function cfdXoaBill() {
  cfdLaBill = false;
  cfdGoiCuoi = cfdDungGoi({ mon: [] }, null, 0, null, cfdMaTab(), Date.now(), '');
  cfdPhat(cfdGoiCuoi);
}

/* ------------------------------------------------------ quảng cáo

   Trang khách không gọi API nào, nên tab này hỏi máy chủ hộ (man_khach.quang_cao)
   rồi phát sang. Hỏng thì im: màn khách vẫn chạy danh sách nó đã nhớ. */
function cfdQuangCao(diem) {
  /* Đổi điểm bán thì hỏi lại ngay: mỗi quầy còn một kiểu món. */
  if (diem && diem !== cfdQcDiem) { cfdQcDiem = diem; cfdQcLuc = 0; cfdQcGoi = null; }
  if (!cfdCo() || Date.now() - cfdQcLuc < CFD_QC_NHIP) return;
  var hoi = cfdQcDiem;
  cfdQcLuc = Date.now();
  api('vagabond.man_khach.quang_cao', { diem: hoi }).then(function (r) {
    if (hoi !== cfdQcDiem || !r || !Array.isArray(r.ds)) return;
    cfdQcGoi = { gt: CFD_GT, loai: 'quang_cao', tab: cfdMaTab(), ma_quay: hoi, luc: Date.now(), ds: r.ds };
    cfdPhat(cfdQcGoi);
  }).catch(function () { if (hoi === cfdQcDiem) cfdQcLuc = Date.now() - CFD_QC_NHIP + 60000; });
}

/* ------------------------------------------------ tự mở lại mỗi sáng

   Thu ngân hay quên bấm Mở đầu ca. Máy nào đã bấm Mở một lần, Chrome đã cho
   phép đặt cửa sổ và đang cắm màn phụ thì cú chạm đầu tiên trên màn Tính tiền
   mở lại giúp. Mỗi lần nạp app chỉ thử một lần: ai cố ý đóng thì thôi. */
var CFD_NHO_MO = 'vgbCfdDaMo', cfdTuMoXong = false;
function cfdNhoMo() { try { return localStorage.getItem(CFD_NHO_MO) === '1'; } catch (e) { return false; } }
function cfdCoManPhu() { try { return !!(window.screen && window.screen.isExtended === true); } catch (e) { return false; } }
function cfdSong() { return !!cfdSongLuc && (Date.now() - cfdSongLuc) < CFD_SONG_HAN; }
function cfdTuMo() {
  if (cfdTuMoXong || !cfdNhoMo() || !cfdCoManPhu() || typeof window.getScreenDetails !== 'function') return;
  cfdTuMoXong = true;
  var moKhiCham = function () {
    document.removeEventListener('click', moKhiCham, true);
    if (!cfdSong()) cfdMo(1);
  };
  try {
    navigator.permissions.query({ name: 'window-management' }).then(function (q) {
      /* Chờ trang khách đang mở sẵn kịp trả lời rồi mới nghe cú chạm. */
      if (q && q.state === 'granted') setTimeout(function () { document.addEventListener('click', moKhiCham, true); }, 1500);
    }).catch(function () { });
  } catch (e) { }
}

/* ------------------------------------------------ tự phủ kín màn phụ

   Felix 02/01/2027: màn phụ máy Gpos không cảm ứng, không ai chạm vào được, nên
   cửa sổ còn lộ thanh địa chỉ và thanh tác vụ. Chrome chỉ cho phủ kín trong một cú
   chạm, nhưng cho cửa sổ này CHUYỂN cú chạm của nó sang cửa sổ kia (delegate).
   Trang khách chưa phủ kín thì nhắn xin qua window.opener; cú chạm kế tiếp của thu
   ngân được chuyển sang. Nhắn qua opener nên tải lại app vẫn còn nối được.

   Mỗi lần chuyển là tiêu mất cú chạm đó, nên: nghe ở lượt nổi bọt (nút thu ngân
   bấm đã chạy xong), và quá ba lần không được thì thôi. */
var CFD_TO_LAN = 3;
var cfdToan = undefined;  /* trang khách báo đã phủ kín chưa; trang bản cũ không báo */
var cfdCua = null, cfdXinToLuc = 0, cfdToLan = 0;
function cfdNhanXinTo(e) {
  var m = e && e.data;
  if (!m || e.origin !== location.origin || m.gt !== CFD_GT || !e.source) return;
  if (m.loai === 'xin_to') { cfdCua = e.source; cfdXinToLuc = Date.now(); cfdToan = false; cfdVeChip(); }
  if (m.loai === 'da_to') {
    cfdCua = e.source; cfdXinToLuc = 0; cfdToLan = 0; cfdToan = true; cfdVeChip();
    /* Cửa sổ vừa phủ kín có thể lấy tiêu điểm: trả về cho thu ngân gõ tiếp. */
    try { window.focus(); } catch (e1) { }
  }
}
function cfdChuyenCham() {
  if (!cfdXinToLuc || Date.now() - cfdXinToLuc > CFD_SONG_HAN || cfdToLan >= CFD_TO_LAN) return false;
  if (!cfdCua || cfdCua.closed) return false;
  /* Nút vừa bấm đã dùng mất cú chạm (mở cửa sổ in): chờ cú sau, không tính lượt. */
  if (navigator.userActivation && !navigator.userActivation.isActive) return false;
  cfdToLan++;
  cfdXinToLuc = 0;
  try {
    cfdCua.postMessage({ gt: CFD_GT, loai: 'phu_kin' }, { targetOrigin: location.origin, delegate: 'fullscreen' });
    return true;
  } catch (e) { return false; }
}
if (typeof window !== 'undefined' && window.addEventListener) {
  window.addEventListener('message', cfdNhanXinTo);
  document.addEventListener('click', cfdChuyenCham);
  /* Tải lại hay đóng app: báo màn khách thôi bám mã tab này, không thì nó bỏ qua
     tab mới tới chín mươi giây. */
  window.addEventListener('pagehide', function () {
    if (cfdBang && cfdGoiCuoi) cfdPhat({ gt: CFD_GT, loai: 'roi', tab: cfdMaTab() });
  });
}

function cfdCamOn(thu, diem) {
  if (!cfdCo()) return;
  cfdGoiCuoi = cfdGoiCamOn(posQuay, thu, cfdMaTab(), Date.now(), diem);
  cfdPhat(cfdGoiCuoi);
}

/* Khoi nho tren man tinh tien. Noi that ra man hinh khach dang bat hay
   chua, khong bao bua. */
function cfdKhoi() {
  if (!cfdCo()) {
    return '<div class="card" style="padding:11px 14px;font-size:12.5px;color:#98a2b3">' +
      '🖥 Trình duyệt này không có BroadcastChannel nên chưa bật được màn hình khách. ' +
      'Dùng Chrome hoặc Safari bản mới trên máy quầy.</div>';
  }
  return '<div class="card" id="cfdKhoiO" style="padding:11px 14px">' +
    '<div style="display:flex;align-items:center;gap:10px">' +
    '<span style="font-size:20px">🖥</span>' +
    '<div style="flex:1;min-width:0"><div style="font-weight:800;font-size:14px">Màn hình khách</div>' +
    '<div id="cfdChip" style="font-size:13px;color:#667085">Chưa mở màn hình khách.</div></div>' +
    /* flex:none BAT BUOC, xem chu thich cung kieu o khoi Ca lam viec. */
    '<button class="btn gh" id="cfdMoNut" style="margin:0;padding:8px 14px;flex:none;width:auto">Mở</button>' +
    '</div></div>';
}

function cfdVeChip() {
  var o = document.getElementById('cfdChip');
  if (!o) return;
  var song = cfdSong();
  /* Ở màn bill khối này chỉ là lời nhắc: màn khách đang bật rồi thì cất đi. */
  var hop = document.getElementById('cfdOBill');
  if (hop) hop.style.display = song ? 'none' : '';
  /* Chua mo thi noi luon PHAI LAM GI. Man hinh phu o quay Tran Cao Van
     dang duoc dat che do Duplicate nen no chi soi lai man cua thu ngan;
     ba cau nay la ba viec can lam de no thanh man hinh rieng. */
  o.textContent = song
    ? (cfdToan === false
      ? (cfdCua && cfdToLan < CFD_TO_LAN ? 'Đang bật. Bấm tiếp một lần ở màn này là màn khách phủ kín.'
        : 'Đang bật, chưa phủ kín. Đưa chuột sang màn khách bấm một lần.')
      : 'Đang bật, khách nhìn thấy giỏ hàng và mã QR.')
    : 'Chưa mở. Bấm Mở, máy tự đặt sang màn hình phụ rồi phủ kín ở lần bấm kế tiếp. '
    + 'Windows phải để màn hình phụ ở chế độ Extend (Win+P), không phải Duplicate.';
  o.style.color = song ? '#0f766e' : '#667085';
}

/* ---------------------------------------------- mo dung man hinh phu

   HAI TRIEU CHUNG anh Viet bao 03/09/2026, va vi sao cung mot goc:

   1. "Mat cam ung man hinh chinh cua thu ngan." Cua so man hinh khach mo
      bang window.open thi Windows dat no LEN TREN cua so dang co, tren
      CUNG man hinh voi thu ngan. Bam Toan man hinh o do la no phu kin man
      thu ngan. Thu ngan cham vao dau cung la cham vao man hinh khach, nen
      tuong may hong cam ung. Man phu de Duplicate thi con te hon: hai man
      la mot, keo di dau cung the.

   2. "Man hinh khach toi den." Man phu khong ai cham vao, Windows tat no
      di de tiet kiem dien sau muoi lam phut. Phan nay sua ben trang
      man-hinh-khach.html bang Wake Lock, khong o day.

   Cach sua o day: khong bat thu ngan keo cua so nua. Hoi trinh duyet may
   nay co bao nhieu man hinh (Window Management API, Chrome tu ban 100),
   co man phu thi DAT THANG cua so len man phu voi dung kich thuoc man do.
   Chi thay MOT man hinh thi noi thang la dang Duplicate va KHONG mo, vi
   mo ra chi de no de len man thu ngan.

   Trinh duyet cu khong co API nay thi ve duong cu va noi ro phai keo tay.

   THUAN: hai ham dau khong cham DOM, ca kiem chay bang node duoc. */

/* Chon man hinh phu trong danh sach trinh duyet tra ve. Uu tien man KHONG
   phai man chinh; khong co thi lay man thu hai; chi co mot man thi null. */
function cfdChonManPhu(cacMan) {
  cacMan = cacMan || [];
  for (var i = 0; i < cacMan.length; i++) {
    if (cacMan[i] && cacMan[i].isPrimary === false) return cacMan[i];
  }
  return cacMan.length > 1 ? cacMan[1] : null;
}

/* Chuoi dac tinh cua window.open de cua so nam TRON trong man phu do.
   Dung avail* chu khong dung width/height: avail da tru thanh tac vu. */
function cfdDacTinhCuaSo(man) {
  if (!man) return '';
  return 'popup=1,left=' + Math.round(Number(man.availLeft) || 0) +
    ',top=' + Math.round(Number(man.availTop) || 0) +
    ',width=' + Math.round(Number(man.availWidth) || 1280) +
    ',height=' + Math.round(Number(man.availHeight) || 720);
}

/* tuDong: máy tự mở lại đầu ca, không mở được thì im chứ không hiện lời nhắc. */
async function cfdMo(tuDong) {
  var w = null;
  /* Màn khách đang mở mà chưa phủ kín: dùng luôn cú bấm này, khỏi mở lại. */
  cfdToLan = 0;
  if (!tuDong && cfdSong() && cfdChuyenCham()) return;
  /* screen.isExtended khong can xin quyen: false chac chan la may chi co
     mot man hinh (hoac Duplicate). Noi ngay, dung mo. */
  try {
    if (window.screen && window.screen.isExtended === false) {
      toast('Máy chỉ thấy MỘT màn hình. Windows đang để Duplicate: bấm Win+P chọn Extend, rồi bấm Mở lại.', 9000);
      return;
    }
  } catch (e0) { }
  if (typeof window.getScreenDetails === 'function') {
    try {
      /* Lan dau Chrome hoi quyen "quan ly cua so tren cac man hinh". Bam
         Cho phep mot lan la nho. Tu choi thi roi xuong duong cu ben duoi. */
      var sd = await window.getScreenDetails();
      var phu = cfdChonManPhu(sd && sd.screens);
      if (!phu && tuDong) return;
      if (!phu) {
        toast('Máy chỉ thấy MỘT màn hình. Windows đang để Duplicate: bấm Win+P chọn Extend, rồi bấm Mở lại.', 9000);
        return;
      }
      w = window.open(CFD_TRANG + '?phu=1', 'vgbManKhach', cfdDacTinhCuaSo(phu));
    } catch (e1) { w = null; }
  }
  if (!w && tuDong) return;
  if (!w) {
    /* Duong cu: trinh duyet cu, hoac bi tu choi quyen. */
    try { w = window.open(CFD_TRANG, 'vgbManKhach'); } catch (e2) { w = null; }
    if (w) toast('Đã mở. Kéo cửa sổ đó sang màn hình phụ rồi bấm tiếp một lần ở màn này để phủ kín.', 7000);
  }
  if (!w) {
    toast('Trình duyệt chặn mở cửa sổ. Mở tay địa chỉ ' + CFD_TRANG + ' rồi kéo sang màn hình phụ.', 6000);
    return;
  }
  try { localStorage.setItem(CFD_NHO_MO, '1'); } catch (e4) { }
  /* Tra tieu diem ve man thu ngan: cua so vua mo cuop tieu diem, va cai
     cham dau tien cua thu ngan sau do chi de lay lai tieu diem chu khong
     bam duoc nut nao. */
  try { window.focus(); } catch (e3) { }
}

function cfdGan() {
  if (!cfdCo()) return;
  cfdKenh();
  cfdVeChip();
  cfdTuMo();
  var n = document.getElementById('cfdMoNut');
  if (n) n.onclick = function () { cfdMo(); };
}
