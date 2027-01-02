/* ---------- Bill quay: in 80mm, tam tinh, danh sach bill cua quay ----------
   Anh Viet 09/08/2026: build de thay the han Fabi tinh tien. Moi quay tu
   quan bill cua minh - tu xem, tu sua, tu xoa, tu ghi so tai cho, khong di
   vong qua man Doanh thu Sales cua ai het. */
var posBillVua = null;

/* Hoá đơn máy NÀY đã tự in kèm phiếu làm món trước v1272. Từ v1272 món nào đã ra
   phiếu do MÁY CHỦ nhớ theo từng bill (vagabond/phieu_mon.py): quầy khác, máy
   khác, và lượt gọi QR đã in lúc nhận đơn đều thấy. Sổ cũ này chỉ còn đọc để in
   lại bill cũ không ra thêm phiếu; không ghi thêm. */
var POS_PM_KHOA = 'vgb_pos_pm_da_in';

function posPmDaIn(ma) {
  if (!ma) return false;
  try {
    var ds = JSON.parse(localStorage.getItem(POS_PM_KHOA) || '[]');
    return ds.indexOf(ma) >= 0;
  } catch (e) { return false; }
}

/* Hoa don nay co phai tu in kem phieu lam mon khong.

   Anh Viet 01/09/2026, de xuat cua De o TCV va NVH: "in hoa don cho khach
   thi may se tu in luon phieu lam mon de khoi phai bam in tay".

   Bon hang rao, thieu mot cai la in ra giay thua hoac in nham luc:
     1. Cai dat cua DIEM do dang bat.
     2. KHONG phai phieu tam tinh, va KHONG phai bill da huy. Phieu tam
        tinh la giu mon chu khach chua tra tien, in phieu lam mon o buoc do
        la quay bar pha truoc khi chot - sai nhip ban hang cua tiem.
     3. Hoa don CO mon nuoc. Bill chi co banh thi quay bar khong lam gi.
     4. Chua tung tu in cho chinh to nay (sổ cũ của máy, trước v1272). Món đã
        ra phiếu ở lượt gọi trước thì máy chủ trừ ra, xem posPhieuMonMoi.

   Phep nay phai THUAN va chay duoc NGAY, khong await gi ca: nguoi goi can
   biet cau tra loi trong lung cu cham de con mo cua so in. */
function posCanInKemPhieuMon(d) {
  if (!d || d.tam_tinh || d.huy) return false;
  if (!inMau('phieu_mon').tu_in_kem_bill) return false;
  if (!posMonNuoc(d.mon || []).length) return false;
  return !posPmDaIn(d.bill || d.name || '');
}

/* v680: tên chương trình in cho khách. Phần "(tiệm chịu 40.000)" chỉ để thu
   ngân và kế toán hiểu số giảm, khách không cần đọc. THUẦN. */
function posTenKmIn(ten) {
  return String(ten || '').replace(/\s*\(\s*ti[eệ]m\s+ch[iị]u[^)]*\)/gi, '').trim();
}
/* Chương trình voucher Grab Dine-Out (cùng mẫu với la_voucher_grab của bản
   vá v678). THUẦN. */
function posLaKmGrab(ten) {
  return /grab[\s_-]*dine[\s_-]*out/i.test(String(ten || ''));
}
/* Số mi li mét của mẫu in: ngoài khoảng hay không phải số thì về mặc định.
   Đọc bằng Number chứ không "|| mặc định", vì 0 là giá trị hợp lệ. THUẦN. */
function inSoMm(v, nho, lon, md) {
  var x = (v === null || v === undefined || v === '') ? NaN : Number(v);
  return (isFinite(x) && x >= nho && x <= lon) ? x : md;
}

/* ---------- Khuôn tờ in nhiệt (v1394, anh Việt chốt 31/12/2026) ----------
   Hoá đơn, phiếu tạm tính và phiếu làm món dùng chung phông, dòng kẻ và cỡ chữ ở đây. */
var IN_CHU_KY = [
  ' __   __    _______    _______    _______',
  '/_/\\ /_/\\  /______/\\  /______/\\  /______/\\',
  '\\ \\ \\\\ \\ \\ \\   _  \\ \\ \\   ___\\/  \\   _  \\ \\',
  ' \\ \\ \\\\ \\ \\ \\  (_) \\ \\ \\  \\ ____  \\  (_) \\ \\',
  '  \\ \\ \\\\ \\ \\ \\   __ \\ \\ \\  \\/_  /\\ \\   __ \\ \\',
  '   \\ \\_\\/ / / \\  \\\\  \\ \\ \\  \\_\\ \\ \\ \\  \\\\  \\ \\',
  '    \\____/_/   \\__\\/\\__\\/ \\______\\/  \\__\\/\\__\\/',
  ' _______    _______    ___  __    _______',
  '/______/\\  /______/\\  /__/\\/_/\\  /______/\\',
  '\\   _  \\ \\ \\  ___ \\ \\ \\  \\\\\\ \\ \\ \\  ___ \\ \\',
  ' \\  (_) \\/  \\ \\  \\ \\ \\ \\   \\\\ \\ \\ \\ \\  \\ \\ \\',
  '  \\   _  \\ \\ \\ \\  \\ \\ \\ \\ \\    \\ \\ \\ \\  \\ \\ \\',
  '   \\  (_) \\ \\ \\ \\__\\ \\ \\ \\ \\\\   \\ \\ \\ \\_/  / /',
  '    \\______\\/  \\______\\/  \\_\\/\\__\\/  \\_____/_/'
];
/* VT323 bản -hoi: dấu hỏi vẽ lại, bản gốc in 203 điểm ra như dấu huyền (PHÀI THU). */
var IN_PHONG_TEP = [['VT323', 400, 'vt323-latin-400-hoi'], ['VT323', 400, 'vt323-vietnamese-400-hoi'],
  ['IBM Plex Mono', 400, 'ibm-plex-mono-latin-400-normal'], ['IBM Plex Mono', 400, 'ibm-plex-mono-vietnamese-400-normal'],
  ['IBM Plex Mono', 700, 'ibm-plex-mono-latin-700-normal'], ['IBM Plex Mono', 700, 'ibm-plex-mono-vietnamese-700-normal']];
/* Tệp vietnamese chỉ giữ phần latin không có; không chia vùng thì tệp sau đè tệp trước. */
var IN_PHONG_VN = 'U+102-103,U+110-111,U+128-129,U+168-169,U+1A0-1A1,U+1AF-1B0,U+306,U+309,U+31B,U+1EA0-1EF9,U+20AB';
var inPhongCss = '', inPhongDang = null;

/* Phông của tờ in, NHÚNG thẳng vào tờ giấy: tờ in nằm trong khung ẩn hoặc cửa sổ in riêng, chờ phông
   tải ở đó thì có lúc giấy ra trước chữ. Tải một lần, nhớ cả phiên. Mạng chậm quá 3 giây hoặc hỏng
   thì trả rỗng: tờ in vẫn ra bằng phông của máy, lần sau tải lại. Không bao giờ làm hỏng đường in. */
function inPhong() {
  if (inPhongCss) return Promise.resolve(inPhongCss);
  if (!inPhongDang) {
    /* Gọi trong then: máy chặn fetch ngay tại chỗ gọi thì vẫn rơi vào catch, giấy vẫn ra. */
    inPhongDang = Promise.resolve().then(function () { return Promise.all(IN_PHONG_TEP.map(function (t) {
      return fetch('/assets/vagabond/fonts/in/' + t[2] + '.woff2').then(function (r) {
        if (!r.ok) throw new Error('phông ' + r.status);
        return r.blob();
      }).then(function (b) {
        return new Promise(function (ok, hong) { var d = new FileReader(); d.onload = function () { ok(d.result); }; d.onerror = hong; d.readAsDataURL(b); });
      }).then(async function (u) {
        u = String(u).replace(/^data:[^;,]*/, 'data:font/woff2');
        /* html2canvas đo chữ trong khung in nhưng VẼ trên canvas của trang chính: thiếu phông ở trang
           chính thì chữ ra Arial, đè lên nhau. Nên phông phải có ở cả hai nơi. */
        var vung = /vietnamese/.test(t[2]) ? IN_PHONG_VN : 'U+0-10FFFF';
        document.fonts.add(await new FontFace(t[0], 'url(' + u + ')', { weight: String(t[1]), unicodeRange: vung }).load());
        return '@font-face{font-family:"' + t[0] + '";font-weight:' + t[1] + ';src:url(' + u + ') format("woff2");unicode-range:' + vung + '}';
      });
    })); }).then(function (ds) { inPhongCss = ds.join(''); return inPhongCss; })
      .catch(function () { return ''; })
      .then(function (kq) { inPhongDang = null; return kq; });
  }
  return Promise.race([inPhongDang, new Promise(function (ok) { setTimeout(function () { ok(''); }, 3000); })]);
}

/* CSS chung và hai dòng kẻ bằng ký tự, vừa khít bề ngang phần chữ. `ti` là tỉ lệ theo ô Cỡ chữ ở
   màn Mẫu in; cuộn 58mm tự nhỏ lại. Không có phông thì chữ nền là Arial, dòng kẻ là đường gạch.
   Lúc đó KHÔNG được nhắc tên hai phông kia: trang chính có thể đã nạp được một phần hoặc nạp xong sau
   3 giây, khung in đo bằng Arial mà html2canvas vẽ bằng VT323 là chữ lệch. THUẦN. */
function inKhungBill(phong, rongMm, leTrai, lePhai, ti) {
  var k = ti * (rongMm < 60 ? 0.84 : 1);
  function px(x) { return Math.round(x * k * 100) / 100 + 'px'; }
  var rong = (rongMm - leTrai - lePhai) * 96 / 25.4, o = 16.4 * k * 0.4, n = Math.floor(rong / o);
  function ke(c) {
    if (!phong) return '<div style="border-top:1px dashed #000;margin:1.5mm 0"></div>';
    return '<div class="g" style="letter-spacing:' + Math.floor((rong - n * o) / n * 1000) / 1000 + 'px">' + new Array(n + 1).join(c) + '</div>';
  }
  /* Tên xếp ký tự rộng hết khổ in được (47 cột, mỗi cột 0,4 cỡ chữ). Quầy đã tăng lề quá 3mm vì
     giấy lệch thì tên cũng thụt vào đúng phần tăng thêm. */
  var nT = Math.max(0, leTrai - 3), nP = Math.max(0, lePhai - 3), art = (rongMm - nT - nP) * 96 / 25.4 / 47.98 / 0.4;
  /* Cỡ số tiền PHẢI THU: to hết mức mà vẫn nằm một hàng với nhãn 8 chữ, bill chục triệu không rớt chữ đ. */
  function soTo(chu) {
    if (!phong) return px(18);
    return Math.max(16, Math.floor(Math.min(34 * k, (rong - 8 - 8 * 26 * k * 0.4) / chu.length / 0.4) * 10) / 10) + 'px';
  }
  /* Đầu tờ chừa dưới 1mm (anh Việt 02/01/2027: hoá đơn thừa phần trắng ở trên). Hàng đầu của tên
     xếp ký tự là nét gạch sát đáy dòng, nên kéo lên 1,5mm để bỏ khoảng trống phía trên nét. */
  return {
    px: px, soTo: soTo, sao: ke('*'), gach: ke('-'),
    css: '*{margin:0;padding:0;box-sizing:border-box}b{font-weight:' + (phong ? 'inherit' : 'bold') + '}' +
      'body{width:' + rongMm + 'mm;margin:0 auto;background:#fff;color:#000;font-family:' + (phong ? 'VT323,' : '') + 'Arial,sans-serif;font-size:' + px(phong ? 16.4 : 12) + ';line-height:' + (phong ? 1.02 : 1.3) +
      ';padding:.5mm ' + lePhai + 'mm 4mm ' + leTrai + 'mm}' +
      'h1{font-size:' + px(phong ? 40 : 20) + ';font-weight:' + (phong ? 'normal' : 'bold') + ';text-align:center;line-height:1}' +
      '.art{font-family:' + (phong ? 'VT323' : 'Arial') + ';font-size:' + Math.round(art * 100) / 100 + 'px;line-height:.72;white-space:pre;margin:-1.5mm ' + (nP - lePhai) + 'mm 0 ' + (nT - leTrai + 0.6) + 'mm}' +
      '.g{overflow:hidden;white-space:nowrap;margin:.3mm 0}' +
      '.f,.d{display:flex;justify-content:space-between;align-items:baseline}.f>:last-child:not(:first-child){text-align:right;margin-left:2mm}' +
      '.ld{flex:1 1 0;min-width:3mm;overflow:hidden;white-space:nowrap;display:flex;justify-content:flex-end}.dp{flex:none}' +
      '.to{font-size:' + px(phong ? 34 : 18) + ';line-height:1}.tv{font-size:' + px(phong ? 26 : 15) + ';line-height:1;white-space:nowrap}.n{font-size:' + px(phong ? 15 : 11) + ';line-height:1}' +
      '.m2{display:flex;margin-bottom:.8mm;font-family:' + (phong ? '"IBM Plex Mono",' : '') + 'Arial,sans-serif;font-size:' + px(10.6) + ';line-height:1.25}.m2 b{font-weight:700}' +
      '.m2>:first-child{flex:none;min-width:7mm;padding-right:1mm}.m2>div{flex:1;min-width:0;overflow-wrap:anywhere}.m2>:last-child{flex:none;padding-left:2mm}' +
      '.huy{border:2px solid #000;text-align:center;padding:1.5mm;margin:1.2mm 0}.gc{border:1px solid #000;padding:1mm 1.5mm;margin-top:1.2mm}' +
      '.qr{display:flex;align-items:center;margin-top:1.5mm;font-size:' + px(phong ? 14.6 : 11) + ';line-height:' + (phong ? 1.02 : 1.3) + '}.qr>div{flex:1;min-width:0;overflow-wrap:anywhere}.qr img{margin-right:3mm}' +
      '.ft{text-align:center;font-size:' + px(phong ? 15 : 11) + ';line-height:' + (phong ? 1 : 1.3) + '}'
  };
}
/* Dòng "nhãn ....... số". Nhãn và số phải thoát HTML sẵn ở nơi gọi. THUẦN. */
function inDongCham(nhan, so) {
  return '<div class="d"><span>' + nhan + '</span><span class="ld">' + new Array(61).join('.') + '</span><span class="dp">' + so + '</span></div>';
}

/* Mau in kho 80mm, in qua trinh duyet (AirPrint / may in nhiet co driver).
   Logo den tren nen trang de hop in nhiet; thieu anh thi tu an, van in chu. */
async function posInBill(d) {
  /* Quyet dinh duong in TRUOC khi goi mang de giu user gesture (khoi bi
     chan popup). In ngam thi khong mo cua so nao, khong thi mo ngay bay
     gio - xem hai nhip o 27-in-ngam.js.
     Bill that chua co link XHD thi tu xin: truoc day chi duong in lai tu
     chi tiet bill moi co QR, in ngay sau thu tien bi thieu (loi anh Viet
     bao 09/08) - gio moi duong in deu co. */
  var inW = inMoCuaSoNeuCan('hoa_don');
  if (inW === 'chan') return;
  /* Phieu lam mon in kem: quyet dinh VA mo cua so ngay tai day, con trong
     cu cham cua thu ngan. Doi toi sau khi in bill xong moi mo thi trinh
     duyet chan popup - xem ghi chu o posInPhieuMon. Duong in ngam qua QZ
     khong mo cua so nao nen buoc nay khong ton gi. */
  var pmCan = posCanInKemPhieuMon(d);
  var pmW = pmCan ? inMoCuaSoNeuCan('phieu_mon') : null;
  if (pmW === 'chan') { pmCan = false; pmW = null; }
  if (!d.tam_tinh && !d.huy && d.name && !d.xhd_url) {
    try { var lk0 = await api('vagabond.ban_hang.pos_link_xhd', { name: d.name }); d.xhd_url = (lk0 && lk0.url) || ''; d.quaQr = (lk0 && lk0.qua) || null; } catch (e0) { }
  }
  /* Diem thanh vien va ten thu ngan. Duong chot bill da co san trong d,
     duong IN LAI thi phai hoi may chu - va phai hoi that, vi ten thu ngan
     cua ban in lai la nguoi DA BAM BILL chu khong phai nguoi dang dung
     truoc may in (anh Viet 13/08/2026). */
  if (!d.tam_tinh && d.name && d.diem === undefined) {
    try {
      var th0 = await api('vagabond.ban_hang.pos_bill_them', { name: d.name });
      d.diem = (th0 && th0.diem) || null;
      if (th0 && th0.thu_ngan) d.thu_ngan = th0.thu_ngan;
      if (th0 && th0.nguoi_ban) d.nguoi_ban = th0.nguoi_ban;
    } catch (e1) { d.diem = null; }
  }
  var q = (CFGBH || {}).qr_quay || {};
  var M = inMau('hoa_don');
  /* Ba buoc theo dung thu tu: bo mon 0 dong TRUOC roi moi gop, vi gop
     xong thi khong con biet dong nao von la mon tang. */
  var mon = d.mon || [];
  if (M.an_mon_0d) mon = mon.filter(function (m) { return (Number(m.rate) || 0) > 0; });
  if (M.gop_mon) mon = posGopDongMon(mon);
  var gio = new Date();
  var hs = function (n) { return (n < 10 ? '0' : '') + n; };
  var lucIn = hs(gio.getHours()) + ':' + hs(gio.getMinutes()) + ' ' + hs(gio.getDate()) + '/' + hs(gio.getMonth() + 1) + '/' + gio.getFullYear();
  var rows = mon.map(function (m) {
    var tc = (M.hien_tuy_chon && (m.tc || []).length) ? '<br>' + h(m.tc.join(', ')) : '';
    /* Mon nao thuoc combo nao thi ghi ngay duoi ten mon: khach doc bill
       biet minh dang mua bo combo, nguoi di lay mon biet gom du bo (anh
       Viet 11/08/2026). Ma combo KHONG in, chi in ten. */
    var cb = m.combo ? '<br>* ' + h(m.combo) : '';
    /* Đơn giá chỉ in khi số lượng khác 1: số lượng 1 thì thành tiền đã là đơn giá. */
    var dg = Number(m.qty) !== 1 ? '<br>' + money(m.qty) + ' x ' + money(m.rate) : '';
    return '<div class="m2"><b>' + money(m.qty) + '</b><div><b>' + h(m.ten) + '</b>' + cb + tc + dg + '</div><b>' +
      money((m.combo_tien != null ? m.combo_tien : m.qty * m.rate)) + '</b></div>';
  }).join('');
  var qrKhoi = '';
  /* Don Pancake KHONG in QR thanh toan len phieu: no da co tai khoan ao
     rieng ben Pancake, in them ma cua tiem la mo mot duong tra tien thu hai
     vao tai khoan chung, mat duong doi soat theo so don. */
  /* Duong in chi mang `nguon`, khong mang so don Pancake, nen soi bang
     nguon la du: nguon Pancake thi don nao cung co tai khoan ao rieng. */
  var pkIn = String(d.nguon || '') === 'Pancake';
  if (d.tam_tinh && !pkIn) {
    /* Phieu tam tinh in kem QR THANH TOAN: khach xac nhan mon xong quet
       chuyen luon cung duoc, SePay khop theo ma bill. */
    var ndq = posNoiDungCk(d.bill, d.quay, d.nguon || '');
    /* v655 (Dễ báo 13/11/2026, phiếu HDB-26-11-02558 in ra mã chỉ còn một góc):
       đường in chụp phiếu thành ảnh bằng html2canvas, mà ảnh SVG co giãn của
       VgbQr.tao không có cỡ riêng nên bị phóng to rồi cắt. Trên GIẤY dùng ảnh
       điểm như mã xuất hoá đơn (inQrAnh), cùng chuỗi VietQR (posQrChuoiIn). */
    var uq = await posQrAnhIn(ndq, d.thu, d.nguon || '', d.quay);
    if (!uq) qrKhoi = posQrLoi(posTaiKhoan(d.nguon || '', d.quay), ndq, d.thu);
    if (uq) qrKhoi = '<div class="qr"><img src="' + uq + '"><div>Quét để chuyển khoản ' + money(d.thu) + ' đ<br>Nội dung: <b>' + h(ndq) + '</b></div></div>';
  } else if (d.xhd_url && M.qr_xhd) {
    /* Bill that in kem QR XUAT HOA DON: khach can hoa don cong ty thi quet,
       tu dien thong tin, ERP map vao don, cuoi ngay tu day m-invoice. */
    /* May chu tra dia chi TUYET DOI tren mien khach tu 03/09/2026. Con giu
       nhanh ghep location.origin cho ban may chu cu, nhung khong duoc dung
       no lam duong chinh nua: location.origin o quay la mien app noi bo. */
    var ulink = /^https?:\/\//.test(d.xhd_url) ? d.xhd_url : (location.origin + d.xhd_url);
    /* 22/09/2026: ma QR ve TAI MAY (inQrAnh, 27-in-ngam.js), khong tai tu
       api.qrserver.com nua. Bill HDB-26-09-04366 da in cau "quet ma QR" ma
       khong co ma vi anh tu mang ngoai khong ve kip. Khong ve duoc ma thi
       in duong link bang chu va bao thu ngan, KHONG in cau "quet ma". */
    var anhQr = await inQrAnh(ulink);
    if (anhQr) {
      qrKhoi = '<div class="qr"><img src="' + anhQr + '">' +
        '<div>LẤY HOÁ ĐƠN ĐIỆN TỬ<br>Quý khách quét mã QR trong 2 tiếng để điền thông tin. Hoá đơn gửi về email trong ngày.</div></div>';
    } else {
      qrKhoi = '<div class="qr"><div><b>Nhập thông tin xuất hoá đơn (hiệu lực 2 tiếng) tại:</b><br>' + h(ulink) + '</div></div>';
      toast('Không vẽ được mã QR xuất hoá đơn, bill in kèm đường link. Báo quản lý kiểm máy quầy.', 5000);
    }
  } else if (M.qr_xhd && !d.tam_tinh && !d.huy && d.name && !d.xhd_url) {
    /* Xin link that bai (mat mang toi may chu) thi bill ra khong co ma nao.
       Truoc day im lang; nay bao thu ngan de xin link o chi tiet bill. */
    toast('Chưa lấy được link xuất hoá đơn nên bill không có mã QR. Mở chi tiết bill, bấm "Tạo link điền thông tin xuất hoá đơn".', 6000);
  }
  /* v1218 Le Petit Cadeau: bill đủ điều kiện có thêm mã QR quà. Không vẽ được mã thì bỏ khối quà, bill vẫn in. */
  if (d.quaQr && d.quaQr.link && !d.tam_tinh && !d.huy) {
    var anhQua = await inQrAnh(d.quaQr.link);
    if (anhQua) qrKhoi += '<div class="qr"><img src="' + anhQua + '"><div><b>Quà của Quý khách: ' + h(d.quaQr.qua) + '</b><br>Quét mã để nhận quà, đến hết ' + h(d.quaQr.han) + '.<br>Dùng cho lần mua sau.</div></div>';
  }
  /* MOT lenh in ra MOT lien (anh Viet 10/08/2026). Truoc day in lien
     nhau hai lien roi bat nhan vien cam keo cat giua - khong thong minh.
     Can lien thu hai thi bam In lai them mot lan, may tu ra to nua. */
  /* v680: mã Grab Dine-Out (GD-...) thu ngân nhập lúc chốt. Có dòng voucher
     Grab thì in ngay dưới dòng đó; không có thì in dưới dòng Thanh toán. */
  var gdMa = (!d.tam_tinh && /^GD-/i.test(String(d.mtc || '').trim())) ? String(d.mtc).trim().toUpperCase() : '';
  var gdDuoiKm = !!gdMa && (d.kmAp || []).some(function (a) { return posLaKmGrab(a.ten); });
  var inTieuDe = h(d.bill || d.name || 'Hoá đơn');
  var P = await inPhong();
  var K = inKhungBill(P, inKho('hoa_don').rong, inSoMm(M.le_trai, 0, 8, 3), inSoMm(M.le_phai, 0, 8, 3), (Number(M.co_chu) || 11.5) / 11.5);
  var qrMm = inSoMm(M.co_qr, 20, 34, 26);
  /* v1394: điểm bán in địa chỉ thật; bản cấu hình cũ chưa có ô này thì in dòng phụ như trước. */
  var dcQuay = (posQuay && (posQuay.dia_chi || posQuay.phu)) || '';
  var coBan = String(d.so_ban || '').trim();
  var maDon = [coBan ? d.bill : '', d.name].filter(Boolean).map(h);
  maDon.push('Thu ngân: ' + h(d.thu_ngan || S.me.full_name || String(S.user).split('@')[0]));
  /* Nguoi ban in ra to hoa don. Anh Viet chot 02/09/2026. Tai quay thi
     nguoi ban va thu ngan thuong la mot, nen chi in them dong nay khi
     hai ten KHAC nhau, khoi to hoa don lap hai lan mot cai ten. */
  if (d.nguoi_ban && d.nguoi_ban !== d.thu_ngan) maDon.push('Người bán: ' + h(d.nguoi_ban));
  /* Wifi cho khách (anh Việt 31/12/2026): chỉ in chữ, không in mã QR. Ô nhập ở Mẫu in ấn, theo điểm bán. */
  var dongWifi = function (nhan, chu) { return '<div class="f"><span style="flex:none">' + nhan + '</span><span style="min-width:0;white-space:pre-wrap;overflow-wrap:anywhere">' + h(chu) + '</span></div>'; };
  var wifi = M.wifi_ten && !d.huy ? dongWifi('Wifi', M.wifi_ten) + (M.wifi_mk ? dongWifi('Mật khẩu wifi', M.wifi_mk) : '') : '';
  var inToBill = ('<html><head><meta charset="utf-8"><title>' + inTieuDe + '</title><style>' + P +
    '@page{size:' + inKho('hoa_don').css + ';margin:0}' + K.css +
    /* Phiếu tạm tính: mã chuyển khoản dày ô hơn mã xuất hoá đơn nên to thêm 4mm. */
    '.qr img{width:' + qrMm + 'mm;height:' + qrMm + 'mm;flex:none}' +
    (d.tam_tinh ? '.qr img{width:' + (qrMm + 4) + 'mm;height:' + (qrMm + 4) + 'mm}' : '') +
    '</style></head><body>' +
    /* v1394 (anh Việt chốt 31/12/2026): tên Vagabond xếp bằng ký tự thay logo ảnh.
       Tắt ô logo, hoặc phông không về kịp, thì in thẳng tên bằng chữ. */
    (M.logo && P ? '<pre class="art">' + h(IN_CHU_KY.join('\n')) + '</pre>' : '<h1>THE VAGABOND</h1>') +
    '<div class="f" style="margin-top:1.2mm"><span>P&Acirc;TISSERIE</span>' + (M.dia_chi && dcQuay ? '<span>' + h(dcQuay) + '</span>' : '') + '</div>' +
    K.sao +
    '<div class="f"><span>' + (d.huy ? 'BILL ĐÃ HUỶ' : (d.tam_tinh ? 'PHIẾU TẠM TÍNH' : 'HOÁ ĐƠN BÁN HÀNG')) + '</span><span>' + lucIn + '</span></div>' +
    /* Bill da huy in ra phai nhin la biet ngay: khong dong dau thi to giay
       giong het bill that, khach cam nham va thu ngan doi soat cung nham. */
    (d.huy
      ? '<div class="huy"><div class="to">BILL ĐÃ HUỶ</div>KHÔNG CÓ GIÁ TRỊ THANH TOÁN' +
        (d.huy_ly_do ? '<br>Lý do: ' + h(d.huy_ly_do) : '') + '</div>'
      : '') +
    /* Có bàn thì số bàn in to; bill mang đi thì mã bill in to để gọi khách. */
    '<div class="f" style="align-items:center;margin-top:.8mm"><span class="to"' + (coBan.length > 6 ? '' : ' style="white-space:nowrap"') + '>' + (coBan ? 'BÀN ' + h(coBan) : h(d.bill || '')) + '</span><span class="n">' + maDon.join('<br>') + '</span></div>' +
    (d.ten ? '<div>Khách: ' + h(d.ten) + '</div>' : '') +
    K.gach + rows + K.gach +
    inDongCham('Tạm tính', money(d.tong)) +
    /* Tach tung chuong trinh mot dong: khach doc bill la biet duoc giam
       nhung gi, khoi ra quay hoi lai (anh Viet 11/08/2026). Ma combo
       KHONG in - chi in ten combo cho nguoi doc, con mon thi da nam
       thanh tung dong o tren roi. */
    ((d.kmAp || []).map(function (a) {
      /* v680: bỏ phần "(tiệm chịu ...)" của tên chương trình trên tờ khách,
         và in mã GD- thu ngân đã nhập ngay dưới dòng voucher Grab. */
      return inDongCham(h(posTenKmIn(a.ten)), '-' + money(a.giam)) +
        (gdDuoiKm && posLaKmGrab(a.ten) ? '<div class="d"><span>Mã voucher: ' + h(gdMa) + '</span></div>' : '');
    }).join('')) +
    (d.giamTay ? inDongCham('Giảm giá', '-' + money(d.giamTay)) : '') +
    '<div class="d f" style="margin-top:.6mm"><span class="tv">' + (d.tam_tinh ? 'TẠM TÍNH' : 'PHẢI THU') + '</span><span class="to" style="white-space:nowrap;font-size:' + K.soTo(money(d.thu) + ' đ') + '">' + money(d.thu) + ' đ</span></div>' +
    (d.pt && !d.tam_tinh ? inDongCham('Thanh toán', h(d.pt)) : '') +
    (gdMa && !gdDuoiKm ? '<div class="d"><span>Mã voucher: ' + h(gdMa) + '</span></div>' : '') +
    /* Khoi diem thanh vien (anh Viet 13/08/2026): khach cam bill la biet
       ngay don nay duoc bao nhieu diem va tong con bao nhieu, khong phai
       ra quay hoi. Chi in tren bill THAT - phieu tam tinh chua thanh
       toan nen chua co diem, in vao la hua nham voi khach. */
    (d.diem && M.khoi_diem && !d.tam_tinh && !d.huy
      ? K.gach + '<div class="f"><span>THẺ THÀNH VIÊN</span><span>' + h(String(d.diem.hang || '').toUpperCase()) + '</span></div>' +
        (d.diem.ten ? '<div>' + h(d.diem.ten) + '</div>' : '') +
        (d.diem.dung ? inDongCham('Điểm đã dùng cho đơn này', '-' + money(d.diem.dung)) : '') +
        (d.diem.tich
          ? inDongCham('Điểm tích đơn này (' + money(d.diem.ty_le) + '%)', '+' + money(d.diem.tich))
          : '<div class="d"><span>Hạng này không tích điểm</span></div>') +
        inDongCham('Số dư điểm khả dụng', money(d.diem.du_sau))
      : '') +
    (d.ghi_chu ? '<div class="gc">Ghi chú: ' + h(d.ghi_chu) + '</div>' : '') +
    (wifi || qrKhoi ? K.gach + wifi + qrKhoi : '') + K.sao +
    '<div class="ft">' + (d.tam_tinh ? 'Phiếu giữ món, chưa phải<br>hoá đơn thanh toán.' : h(M.chan_trang || '')) +
    (M.web && !d.tam_tinh ? '<br>' + h(M.web) : '') + '</div>' +
    '</body></html>');
  await inTo('hoa_don', inTieuDe, inToBill, inKho('hoa_don').rong, 1100, inW);
  /* Phieu lam mon di SAU to bill: to bill la thu khach dang doi cam, ra
     truoc mot nhip van hon. Loi cua phieu KHONG duoc lam hong duong in
     bill da chay xong. */
  if (pmCan) {
    try {
      await posPhieuMonMoi(d, pmW, 1);
    } catch (e) {
      toast('Hoá đơn đã in. Phiếu làm món chưa ra, bấm nút In phiếu làm món giúp.', 6000);
    }
  }
}

/* In phieu tam tinh: luu bill tam tinh vao so (giu mon, chua thanh toan)
   roi in ngay. Cashier sau nay vao Bill hom nay chot, thu tien, ghi so. */
async function posInTamTinh() {
  posDoc();
  if (!posDon.mon.length) return toast('Hoá đơn chưa có món nào.');
  var thieuGia = posDon.mon.filter(function (m) { return !m.rate; });
  if (thieuGia.length) return toast('Món ' + thieuGia[0].ten + ' chưa có giá trong danh mục.');
  /* Ve tru diem KHONG di theo phieu tam tinh: phieu tam tinh con duoc sua
     (them bot mon) truoc khi chot, ma diem thi tru mot lan la xong. De ve
     lai cho luc bam Thu tien, va noi ro cho thu ngan biet. */
  if (posDon.diemVe) {
    return toast('Đã xác nhận trừ ' + money(posDon.diemVe.so_diem) + ' điểm cho khách. Điểm chỉ trừ ' +
      'khi bấm Thu tiền, phiếu tạm tính chưa trừ. Bấm Bỏ ở khối điểm nếu muốn in tạm tính trước.', 6000);
  }
  var giamTay = posSoTien(posDon.giam);
  await posTinhKm();
  var tong = posDon.mon.reduce(function (t, m) { return t + (m.combo_tien != null ? m.combo_tien : m.qty * m.rate); }, 0);
  var giam = giamTay + ((posDon.kmKq && posDon.kmKq.tong_giam) || 0);
  var thu = Math.max(0, tong - giam);
  var ok = await confirmSheet('In phiếu tạm tính ' + money(thu) + ' đ',
    'Hoá đơn được lưu TẠM TÍNH - giữ món, chưa tính doanh thu.\nKhách thanh toán xong thì vào Hoá đơn hôm nay bấm Chốt.', 'Lưu và in phiếu');
  if (!ok) return;
  busy(true);
  var r;
  try {
    r = await api('vagabond.ban_hang.tao_don_tay', {
      ngay: today(), nguon: posNguonThuc(), ma_don: posDon.bill,
      ten_khach: posDon.ten || '', dien_thoai: posDon.sdt || '',
      items: JSON.stringify(posDon.mon.map(function (m) { return { item_code: m.item_code, qty: m.qty, rate: m.rate, tuy_chon: (m.tc || []).join(', '), ghi_chu: posGcGui(m, posMaAppHienTai()), combo: m.combo || '', combo_ma: m.combo_ma || '' }; })),
      gia_theo_diem: 1,
      giam_gia: giamTay, phi_ship: 0, quay: posQuay.ma || '', so_ban: posDon.so_ban || '',
      khach_no: (posDon.khach_no && posDon.khach_no.ma) || '',
      khach_ma: posDon.khach_ma || '',
      ctkm_ap: JSON.stringify(posDon.ctkm || []),
      combo_ap: JSON.stringify(posDon.combo || []),
      ma_voucher: posDon.maVc || '',
      ghi_chu: (posDon.km ? 'KM: ' + posDon.km.ten + (posDon.ghi_chu ? '. ' : '') : '') + (posDon.ghi_chu || ''), tam_tinh: 1
    });
  } catch (e) {
    busy(false);
    if (await posGiaVuaDoi(e)) return;
    return toast((e && e.message) || 'Lưu lỗi, thử lại.', 4000);
  }
  busy(false);
  posBillVua = { name: (r && r.name) || '', bill: posDon.bill, mon: posDon.mon.slice(), tong: tong, giam: giam, giamTay: giamTay, kmAp: ((posDon.kmKq && posDon.kmKq.ap) || []).slice(), thu: thu, pt: '', quay: (posQuay && posQuay.ma) || '', nguon: posNguonThuc(), ghi_chu: posDon.ghi_chu || '', ten: posDon.ten || '', so_ban: posDon.so_ban || '', tam_tinh: 1 };
  posInBill(posBillVua);
  posDon = posMoi();
  posHomNayTxt = null;
  toast('Đã lưu hoá đơn tạm tính ' + ((r && r.name) || '') + (r && r.khach_sdt ? ', đã gắn hồ sơ khách theo số điện thoại' : ''));
  go(scrPosDs, true);
}

/* ---------- Bill hom nay cua quay: xem - sua - xoa - chot - ghi so ---------- */
function posChipBill(r) {
  /* Chip pastel to ro nhu ben danh sach bill Doanh thu Sales
     (anh Viet 09/08: "lam chip the nay moi dep"). */
  var c = [];
  var the = function (bg, fg, chu) { return '<span style="display:inline-block;background:' + bg + ';color:' + fg + ';font-size:12px;font-weight:700;border-radius:999px;padding:3px 10px;margin:3px 5px 0 0;white-space:nowrap">' + chu + '</span>'; };
  if (r.vgb_huy) c.push(the('#fee2e2', '#991b1b', '🚫 Đã huỷ'));
  if (r.vgb_lan_sua) c.push(the('#fef3c7', '#92400e', '✏️ Đã sửa ' + r.vgb_lan_sua + ' lần'));
  if (r.docstatus === 1) c.push(the('#dcfce7', '#166534', '✅ Đã ghi sổ'));
  else if (r.vgb_tam_tinh) c.push(the('#fef3c7', '#92400e', '🕐 Tạm tính'));
  else c.push(the('#e5e7eb', '#374151', '📄 Chưa ghi sổ'));
  /* v1271: bill ngày cũ ghi sổ bù nằm ở danh sách ngày bán, nói rõ ngày hoá đơn. */
  if (r.vgb_ngay_ban && r.posting_date && r.posting_date !== r.vgb_ngay_ban) {
    c.push(the('#eef2ff', '#3730a3', 'Ngày hoá đơn ' + h(r.posting_date.split('-').reverse().join('/'))));
  }
  /* v550: trang thai kho do may chu tinh (tt_kho), xem 49-tru-kho-bu.js. */
  var mKho = tkChip(r);
  if (mKho) c.push(the(mKho[0], mKho[1], mKho[2]));
  if (r.vgb_pt_thanh_toan) c.push(the('#e0f2fe', '#075985', h(r.vgb_pt_thanh_toan)));
  /* CHIP DOI SOAT CHUYEN KHOAN, sua 31/08/2026.

     Truoc day chip nay chi co hai mau: xanh khi khop duoc theo ma, con lai
     la DO "Cho tien ve". Ma noi dung chuyen khoan cua khach hau nhu khong
     bao gio mang ma bill, nen ca man hinh do ruc ke ca khi bill ghi so
     duoc binh thuong. Sang 31/08 anh Viet tuong ca diem Quan 1 bi ket:
     *"quá trời hoá đơn chuyển khoản ... cứ bị chờ tiền về"*. Thuc te khong
     bill nao bi chan, chuoi 23h ghi so sach tron.

     Nay chip noi dung mot viec: DOI SOAT den dau. Con viec "co ghi so duoc
     khong" da co chip rieng ben duoi, do `ghi_so_dieu_kien` tinh. Chi khi
     may chu that su chan vi chua ve tien thi chip nay moi do. */
  if (posLaCk(r.vgb_pt_thanh_toan)) {
    if (r.sepay_du) c.push(the('#dcfce7', '#166534', 'SePay ✓ đủ tiền'));
    /* v1197: khách ghi hai mã trong một lần chuyển, thu ngân đối soát tay. */
    else if (r.sepay_nhieu_ma) c.push(the('#fef3c7', '#92400e', '⚠ CK ghi hai mã'));
    else if (r.ly_do_treo === 'chua_ve_tien') c.push(the('#fee2e2', '#991b1b', '⏳ Chờ tiền về'));
    else c.push(the('#eef2ff', '#3730a3', '· Chưa đối soát được'));
  }
  if (r.custom_hddt_so || (r.custom_hddt_trang_thai || '').trim()) {
    var mhd = DS_MAU_HD[r.custom_hddt_trang_thai] || ['#ede9fe', '#5b21b6'];
    c.push(the(mhd[0], mhd[1],
      (r.custom_hddt_so ? 'HĐ ' + h(r.custom_hddt_so) : 'HĐĐT') +
      (r.custom_hddt_trang_thai ? ' · ' + h(r.custom_hddt_trang_thai) : '')));
  }
  /* #266 vong 4 (Codex): CAN DOI CHIEU dung truoc chip cho xuat. To gui di
     ma phan hoi khong ro thi giu ca hai truong; xet ngay xuat truoc la giau
     mat viec ke toan phai do tay. Giong y thu tu ben dsChips. */
  else if (r.docstatus === 1 && r.vgb_hddt_cho_doi_chieu) c.push(the('#fee2e2', '#991b1b', '🔎 HĐĐT cần đối chiếu'));
  else if (r.docstatus === 1 && r.vgb_hddt_ngay_xuat) c.push(the('#fef3c7', '#92400e', '⏳ ' + hddtChoXuatChu(r.vgb_hddt_ngay_xuat)));
  else if (xhdCoNguoiMua(r)) c.push(the('#fef9c3', '#854d0e', '🧾 Chờ xuất HĐ công ty'));
  if (r.discount_amount) c.push(the('#ffedd5', '#9a3412', '🎟 Giảm ' + money(r.discount_amount) + ' đ'));
  if (r.trung_ma) c.push(the('#fee2e2', '#991b1b', '⚠ Trùng mã trong ngày'));
  /* Vi sao don nay chua ghi so duoc. May chu tinh san (ghi_so_dieu_kien.py)
     chu khong de man hinh tu doan: doan o day thi moi man doan mot kieu, va
     23h may lai xu theo kieu thu ba (anh Viet 27/08/2026). */
  if (r.ly_do_treo && r.ly_do_treo !== 'tam_tinh') {
    c.push(the('#fef2f2', '#b91c1c', '🚧 ' + h(r.ly_do_treo_chu || 'Chưa ghi sổ được')));
  }
  if (r.vgb_ghi_chu) c.push(the('#e0f7fa', '#0369a1', '📝 ' + h(String(r.vgb_ghi_chu).slice(0, 30))));
  return c.join('');
}
async function scrPosDs() {
  if (!posQuay) return go(scrPosChonQuay, true);
  if (!(await posQuaCua(true, vgbManNay()))) return;
  if (!posDsNgay) posDsNgay = today();
  var laHomNay = posDsNgay === today();
  var tieuDe = (laHomNay ? 'Hoá đơn hôm nay' : 'Hoá đơn ' + posDsNgay.split('-').reverse().join('/')) + ' · ' + (posQuay.ma || '');
  frame(tieuDe, '<div class="emp"><div class="e1">⏳</div><div>Đang tải hoá đơn...</div></div>');
  /* v655 (Dễ báo 13/11/2026): thu ngân mở thẳng Hoá đơn hôm nay vẫn nhận báo
     đơn gọi món tại bàn, khách bấm chuông (dải nổi trên cùng màn). */
  if (typeof gmbBatDau === 'function') gmbBatDau(posCoQuay() ? posQuay.ma : '');
  var kq;
  try { kq = await api('vagabond.ban_hang.pos_ds_bill', { quay: posQuay.ma || '', ngay: posDsNgay }); }
  catch (e) { frame(tieuDe, '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không tải được') + '</div></div>'); return; }
  var ds = (kq && kq.bill) || [];
  /* Bill da huy van nam trong danh sach de xem lai, nhung KHONG duoc cong
     vao tong: man Chot ca ben may chu da loc no ra roi, o day quen loc la
     hai con so lech nhau, thu ngan dem tien thay thieu ma khong hieu vi sao. */
  var dsTien = ds.filter(function (r) { return !r.vgb_huy; });
  var tong = dsTien.reduce(function (t, r) { return t + (r.grand_total || 0); }, 0);
  var soHuy = ds.length - dsTien.length;
  /* Tong theo phuong thuc de cashier doi soat nhanh ma khong can mo chot ca. */
  var ptTong = {};
  dsTien.forEach(function (r) {
    if (r.vgb_tam_tinh) return;
    var p = r.vgb_pt_thanh_toan || r.custom_nguon || 'Khác';
    ptTong[p] = (ptTong[p] || 0) + (r.grand_total || 0);
  });
  var ptTxt = Object.keys(ptTong).map(function (p) { return h(p) + ' ' + money(ptTong[p]) + ' đ'; }).join(' · ');
  /* DON PANCAKE CHUA VE THI PHAI NOI RA, khong de danh sach it di mot cach
     im lang (anh Viet 27/08/2026).

     Ngay 26 va 27/08 Pancake tra 403 suot hai ngay. Do tren du lieu that:
     hoa don sinh tu don Pancake tut tu 45 don ngay 25 xuong 12 don ngay 26
     roi 1 don ngay 27. Khong ban ghi nao bi xoa, khong hoa don nao bi huy -
     don chi don gian la khong ve. Vay ma khong man hinh nao noi mot cau nao,
     nen anh Viet tuong du lieu bi mat.

     Khoi nay dan ngay tren dau bang, mau vang, va noi ro so ben duoi la cua
     lan keo duoc gan nhat luc may gio. */
  var html = '';
  var pk = (kq && kq.pancake) || {};
  if (pk.cau_bao) {
    html += '<div class="card" style="padding:11px 13px;background:#fffbeb;' +
      'border:1px solid #fde68a;color:#92400e;font-size:12.5px;line-height:1.55">' +
      '⚠ ' + h(pk.cau_bao) + '</div>';
  }
  /* v550: bill ghi so luc kho chua co hang. Noi ra ngay dau danh sach va
     dan sang man Hoa don chua tru kho cua dung diem nay. */
  var soChoKho = ds.filter(tkConCho).length;
  if (soChoKho) {
    /* v618 (chị Dễ báo 28/10/2026, ảnh chữ dựng đứng từng ký tự): mọi thẻ
       .card có display:flex ở màn này GHI RÕ hướng. Trước v617 Bootstrap lật
       thẻ thành cột nên ba thẻ này vẫn xem được; v617 trả .card về hàng ngang
       thì nút .btn (width:100%) chiếm trọn chiều ngang, chữ bên cạnh co còn
       0 điểm. Nút trong hàng ngang khai width:auto, xem bài học v618. */
    html += '<div class="card" data-pdkho="1" style="padding:11px 13px;background:#fff7ed;border:1px solid #fed7aa;' +
      'color:#9a3412;font-size:12.5px;line-height:1.55;display:flex;flex-direction:row;align-items:center;gap:10px">' +
      '<div style="flex:1;min-width:0">📦 ' + soChoKho + ' hoá đơn ghi sổ lúc kho chưa có hàng. Máy tự trừ bù khi hàng nhập về kho điểm bán.</div>' +
      '<button class="btn gh" id="posDsTruKho" style="margin:0;padding:8px 12px;font-size:13px;flex:none;width:auto;min-height:44px">Xem</button></div>';
  }
  /* v618: đang xem NGÀY KHÁC thì nói to ngay đầu màn, kèm nút về hôm nay.
     Thu ngân lật xem hôm qua rồi quên, tưởng hoá đơn hôm nay bị mất. */
  if (!laHomNay) {
    html += '<div class="card" data-pdkhac="1" style="padding:11px 13px;background:#fffbeb;border:1.5px solid #fcd34d;' +
      'color:#92400e;font-size:13px;line-height:1.55;display:flex;flex-direction:row;align-items:center;gap:10px">' +
      '<div style="flex:1;min-width:0">📅 Đang xem hoá đơn ngày <b>' + posDsNgay.split('-').reverse().join('/') +
      '</b>, không phải hôm nay. Hoá đơn mới luôn lập cho hôm nay.</div>' +
      posChipNut('data-pdbuoc="0"', 'Về hôm nay', false) + '</div>';
  }
  /* Lich chon ngay: xem lai bill ngay qua khu (anh Viet 09/08). v618: ngày và
     ô lịch một hàng, chip ngày và ô tìm xuống hàng riêng đủ rộng. */
  html += '<div class="card" data-pdngay="1" style="padding:12px 14px;display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;gap:8px 12px">' +
    '<div style="font-weight:600;white-space:nowrap">' + posNgayVn(posDsNgay) + '</div>' +
    '<input type="date" class="hin" id="posDsDate" value="' + posDsNgay + '" max="' + today() + '" style="flex:1 1 140px;min-width:0;margin:0">' +
    '<div style="flex:1 1 100%;min-width:0">' + chipNgay('data-pdbuoc') + '</div></div>';
  /* v618: tổng ở trên, hai nút chia đôi một hàng bên dưới, nút cao 44 điểm. */
  html += '<div class="card" data-pdtong="1" style="padding:12px 14px;display:flex;flex-direction:column;gap:10px">' +
    '<div style="min-width:0"><b style="font-size:15.5px">' + dsTien.length + ' hoá đơn · ' + money(tong) + ' đ</b>' +
    (soHuy ? '<span style="color:#991b1b;font-size:12.5px;font-weight:700;margin-left:8px">+ ' + soHuy + ' đã huỷ</span>' : '') +
    '<div style="font-size:12.5px;color:#5b6472;margin-top:2px">' + (ptTxt || 'Chưa có hoá đơn doanh thu') + '</div>' +
    '<div style="font-size:12px;color:#98a2b3;margin-top:2px">Hoá đơn của quầy ' + h(posQuay.ten) + ', mỗi quầy tự quản hoá đơn của mình.</div></div>' +
    '<div style="display:flex;flex-direction:row;gap:8px">' +
    (laHomNay ? '<button class="btn gh" id="posDsMoi" style="margin:0;padding:11px 12px;font-size:14px;flex:1 1 0;width:auto;min-height:44px">🧾 Hoá đơn mới</button>' : '') +
    '<button class="btn" id="posDsChotCa" style="margin:0;padding:11px 12px;font-size:14px;flex:1 1 0;width:auto;min-height:44px">🧮 Chốt ca</button></div></div>';
  /* Bo loc hai tang giong man Sales: tinh trang x nguon/phuong thuc.
     Quan ly ca soat cuoi ngay chi can bam vai chip la ra dung nhom can xem
     (anh Viet 10/08/2026). */
  var PTT = [
    { k: 'tat_ca', nhan: 'Tất cả', loc: function () { return true; } },
    { k: 'chua_ghi', nhan: '📄 Chưa ghi sổ', loc: function (r) { return r.docstatus === 0 && !r.vgb_tam_tinh && !r.vgb_huy; } },
    { k: 'da_ghi', nhan: '✅ Đã ghi sổ', loc: function (r) { return r.docstatus === 1; } },
    /* Chip nay phai co o MOI man tinh tien cua moi diem ban (anh Viet
       27/08/2026): cac ban dien bo sung truoc 23h, thay vi de may lang le
       bo qua roi hom sau khong ai biet don do di dau. Phep quyet dinh nam
       ben may chu, man hinh chi doc co `ly_do_treo`. Bo `tam_tinh` ra: phieu
       tam tinh la nghiep vu binh thuong, chua den luc ghi so. */
    { k: 'ket', nhan: '🚧 Không ghi sổ được', loc: function (r) { return !!r.ly_do_treo && r.ly_do_treo !== 'tam_tinh'; } },
    { k: 'tam_tinh', nhan: '🕐 Tạm tính', loc: function (r) { return !!r.vgb_tam_tinh && !r.vgb_huy; } },
    { k: 'da_huy', nhan: '🚫 Đã huỷ', loc: function (r) { return !!r.vgb_huy; } },
    { k: 'da_sua', nhan: '✏️ Đã sửa', loc: function (r) { return !!r.vgb_lan_sua; } }
  ].concat(tkLoc(), [
    /* Chip loc nay truoc day nhat MOI bill chuyen khoan chua khop duoc theo
       ma, tuc la gan nhu ca ngay. Nay dung nghia: chi bill may chu that su
       chan vi chua ve tien. Muon nhin cac bill chua doi soat duoc thi dung
       chip ke ben. */
    { k: 'cho_tien', nhan: '⏳ Chờ tiền về', loc: function (r) { return r.ly_do_treo === 'chua_ve_tien'; } },
    { k: 'chua_soat', nhan: '· Chưa đối soát được', loc: function (r) { return posLaCk(r.vgb_pt_thanh_toan) && !r.sepay_du && r.ly_do_treo !== 'chua_ve_tien'; } },
    { k: 'du_tien', nhan: '💰 SePay đã đủ tiền', loc: function (r) { return !!r.sepay_du; } },
    { k: 'xhd_cty', nhan: '🏢 Xuất hoá đơn công ty', loc: function (r) { return xhdCoNguoiMua(r); } },
    { k: 'chua_hddt', nhan: '📌 Chưa có hoá đơn điện tử', loc: function (r) { return r.docstatus === 1 && xhdCoNguoiMua(r) && !r.custom_hddt_so; } },
    { k: 'giam', nhan: '🎟 Có giảm giá', loc: function (r) { return !!r.discount_amount; } },
    { k: 'ban', nhan: '🪑 Có số bàn', loc: function (r) { return !!r.vgb_so_ban; } },
    { k: 'ghi_chu', nhan: '📝 Có ghi chú', loc: function (r) { return !!r.vgb_ghi_chu; } },
    { k: 'trung', nhan: '⚠ Trùng mã trong ngày', loc: function (r) { return !!r.trung_ma; } }
  ]);
  var PNG = locNguonPt(ds);
  var PHD = locHddt();
  var pTt = locTim(PTT, posLocTt), pNg = locTim(PNG, posLocNg), pHd = locTim(PHD, posLocHd);
  posLocTt = pTt.k; posLocNg = pNg.k; posLocHd = pHd.k;
  /* v618: đang lọc thì nói rõ lọc gì và có nút bỏ lọc một chạm. Bộ lọc giữ
     qua các lần mở màn, người sau mở ra thấy thiếu hoá đơn mà không biết vì
     sao. */
  var dangLoc = [posLocTt === 'tat_ca' ? '' : pTt.nhan, pNg.k ? pNg.nhan : '', pHd.k ? pHd.nhan : ''].filter(Boolean);
  /* v1114 (quầy báo 27/12/2026): v952 gập mọi chip vào nút Trạng thái, bill Tạm tính thành phải bấm hai lần
     mới thấy nên dễ sót khách. Chip Tạm tính để ngoài, cùng một hàng với các chip gọn; hết bill thì ẩn. */
  var soTam = dsTien.filter(function (r) { return r.vgb_tam_tinh; }).length;
  var nutTam = soTam && posLocTt !== 'tam_tinh' ? '<button type="button" class="posc" data-ptt="tam_tinh" style="flex:none;min-height:44px">🕐 Tạm tính <b>' + soTam + '</b></button>' : '';
  html += '<div class="card" style="padding:10px 12px;display:flex;flex-direction:column;gap:7px">' +
    (dangLoc.length ? '<div data-pddangloc="1" style="display:flex;flex-direction:row;align-items:center;gap:8px;' +
      'padding:7px 10px;background:#f0fdfa;border-radius:10px;font-size:12.5px;color:#0f766e;line-height:1.5">' +
      '<div style="flex:1;min-width:0">🔎 Đang lọc: <b>' + dangLoc.join(' · ') + '</b>. Hoá đơn khác đang ẩn.</div></div>' : '') +
    locGon([{ ten: 'Trạng thái', tap: posLocTt, html: locHang(PTT, posLocTt, 'data-ptt', ds) },
      { ten: 'Nguồn', tap: posLocNg, html: locHang(PNG, posLocNg, 'data-png', ds.filter(pTt.loc)) },
      { ten: 'Hoá đơn', tap: posLocHd, html: locHang(PHD, posLocHd, 'data-phd', ds.filter(pTt.loc)) }], { nut: nutTam, bo: 'pbo' }) + '</div>';
  var dsL = ds.filter(function (r) { return pTt.loc(r) && pNg.loc(r) && pHd.loc(r); });
  html += locKhoiTong(dsL, [
    posLocTt === 'tat_ca' ? '' : pTt.nhan, pNg.k ? pNg.nhan : '', pHd.k ? pHd.nhan : ''
  ].filter(Boolean).join(' · '));
  html += '<div class="card" style="margin-top:10px">';
  if (!ds.length) html += '<div class="emp" style="padding:24px"><div class="e1">🧾</div><div>' + (laHomNay ? 'Hôm nay chưa có hoá đơn nào.' : 'Ngày này không có hoá đơn nào.') + '</div></div>';
  else if (!dsL.length) html += '<div class="emp" style="padding:24px"><div class="e1">✅</div><div>Không có hoá đơn nào thuộc nhóm <b>' + pTt.nhan + (pNg.k ? ' · ' + pNg.nhan : '') + '</b>.</div></div>';
  dsL.forEach(function (r) {
    var gio = String(r.creation || '').slice(11, 16);
    var phu = [gio, h(r.custom_nguon || '')];
    if (r.total_qty) phu.push(money(r.total_qty) + ' món');
    /* Ten khach ngay tren dong bill. May chu da tra ve tu lau trong o ghi
       chu, chi la man nay khong doc (anh Viet 01/09/2026). Cat ngan de dong
       khong vo tren may quay. */
    var khD = khachTrenDon(r);
    if (khD.ten) phu.push('👤 ' + h(String(khD.ten).slice(0, 22)));
    /* "Ban cho nguoi tieu dung" la gia tri mac dinh, khong phai cong ty
       that - hien len moi dong chi gay nhieu. */
    if (r.vgb_xhd_ten && r.vgb_xhd_ten !== 'Bán cho người tiêu dùng') phu.push('🏢 ' + h(String(r.vgb_xhd_ten).slice(0, 26)));
    html += '<div class="hub" data-bill="' + h(r.name) + '"><div class="hi">🧾</div>' +
      '<div class="ht"><div class="h1">' + h(r.custom_pancake_display_id || r.name) + ' · ' + money(r.grand_total) + ' đ</div>' +
      '<div class="h2">' + phu.join(' · ') + '</div>' +
      '<div>' + posChipBill(r) + '</div></div>' +
      '<span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
  });
  html += '</div>';
  var b = frame(tieuDe, html);
  var oTk = document.getElementById('posDsTruKho');
  if (oTk) oTk.onclick = function () { tkDiem = (posQuay && posQuay.ma) || 'SALES'; tkLocChon = 'cho'; go(scrTruKho); };
  var oD = document.getElementById('posDsDate');
  /* v618: đổi ngày thì bỏ CẢ BA bộ lọc. Trước đây chip trạng thái hoá đơn
     điện tử còn giữ, ngày mới ra ít hoá đơn mà không ai biết vì sao. */
  if (oD) oD.onchange = function () { posDsNgay = oD.value || today(); posLocTt = 'tat_ca'; posLocNg = ''; posLocHd = ''; go(scrPosDs, true); };
  veODate('posDsDate');
  /* O tim don dung chung, khong gioi han ngay (anh Viet 18/08/2026). Hai
     man tinh tien deu dung chung mot o va mot phep tim. */
  timDonGan();
  b.addEventListener('click', function (e) {
    var t = e.target.closest('[data-pdbuoc]'); if (!t) return;
    var bu = +t.getAttribute('data-pdbuoc');
    var moi = bu ? ngayCong(posDsNgay || today(), bu) : today();
    if (moi > today()) return toast('Chưa tới ngày đó.');
    posDsNgay = moi; posLocTt = 'tat_ca'; posLocNg = ''; posLocHd = '';
    go(scrPosDs, true);
  });
  b.onclick = function (e) {
    if (e.target.closest('[data-pbo]')) { posLocTt = 'tat_ca'; posLocNg = ''; posLocHd = ''; return go(scrPosDs, true); }
    var ct = e.target.closest('[data-ptt]');
    if (ct) { posLocTt = ct.getAttribute('data-ptt'); return go(scrPosDs, true); }
    ct = e.target.closest('[data-png]');
    if (ct) { posLocNg = ct.getAttribute('data-png'); return go(scrPosDs, true); }
    ct = e.target.closest('[data-phd]');
    if (ct) { posLocHd = ct.getAttribute('data-phd'); return go(scrPosDs, true); }
    /* v750: giao dien moi boc bieu tuong dau nut vao the con, bam trung
       bieu tuong thi e.target la the con: doc theo closest. */
    if (e.target.closest('#posDsMoi')) return go(scrPosQuay);
    if (e.target.closest('#posDsChotCa')) return go(scrPosChotCa);
    var r = e.target.closest('[data-bill]');
    if (r) go(function () { return scrPosBill(r.dataset.bill); });
  };
}
/* Chi tiet hoa don quay. Anh Viet 09/08/2026: hoa don la tien that da thu
   cua khach nen mac dinh KHOA HET - xem thi duoc, sua thi phai bam nut Sua
   hoa don va co ma OTP cua quan ly. Rieng hoa don con TAM TINH (khach chua
   tra tien) thi cashier van chot binh thuong, do la nghiep vu hang ngay. */
var posSua = null; /* {name, otp, mon[], giam, pt, mtc, ghi_chu, so_ban, xh, doiPt} */

/* v607 Codex #493 vong 6: luu xong o khoi rieng (Ap so du tra truoc, Luu don
   tang) thi phuong thuc tren may chu da doi. Che do sua hoa don con giu
   posSua.pt va posSua.doiPt cua lan bam chip truoc: lan Luu thay doi sau se
   gui lai doi_pt=1 va may chu bo bang tach vua ap. Xoa hai o do de man doc
   phuong thuc moi tu don va khong gui lai lua chon cu. */
function pbXongKhoiRieng(name) {
  posHomNayTxt = null;
  if (posSua && posSua.name === name) { posSua.pt = ''; posSua.doiPt = 0; }
  go(function () { return scrPosBill(name); }, true);
}
/* Khoi "Hang tang khong thu tien" tren man bill.

   Ba viec: noi ro don nay dang o dau trong luong duyet, cho nguoi lap chon
   loai tang va ly do tang, va nhac rang chua duyet thi chua ghi so duoc.

   v607: phan chon la khoi dung chung `tangGan` (54-ly-do-tang.js), ly do
   CHON SAN, va mot nut duy nhat luu ca phuong thuc lan ly do. Truoc v607
   nut "Luu phuong thuc thanh toan" luu Hang tang ma bo ly do, don #95631
   treo o man duyet vi vay. */
function pbKhoiTang(d, hien) {
  var tt = String(d.vgb_tang_duyet || '') || 'Chờ duyệt';
  /* v838: còn ở bậc quản lý (chưa xin, đang chờ, bị từ chối) thì hộp trạng thái quản lý trong
     khối chọn (tangHopQl) nói thay, không hiện thêm hộp giám đốc dễ hiểu lầm. */
  var qlTt = String(d.vgb_tang_ql_tt || '');
  var anGd = d.docstatus === 0 && (qlTt === '' || qlTt === 'Chờ quản lý' || qlTt === 'Quản lý từ chối');
  var mau = tt === 'Đã duyệt' ? ['#ecfdf3', '#a6f4c5', '#05603a']
    : (tt === 'Từ chối' ? ['#fef2f2', '#fecaca', '#b3261e'] : ['#fffbeb', '#fde68a', '#92400e']);
  var s = '<div id="pbTang" style="display:' + (hien ? 'block' : 'none') + '">' +
    '<div class="sec">Hàng tặng không thu tiền</div>' +
    '<div class="card" style="padding:12px 14px;display:grid;gap:9px">' +
    '<div style="padding:8px 11px;background:' + mau[0] + ';border:1px solid ' + mau[1] +
    ';border-radius:9px;font-size:12.5px;color:' + mau[2] + ';line-height:1.55' + (anGd ? ';display:none' : '') + '">' +
    '<b>' + h(tt) + '.</b> ' +
    (tt === 'Đã duyệt'
      ? 'Giám đốc đã duyệt, ghi sổ được rồi. Sửa lại món hay số tiền thì đơn quay về chờ duyệt.'
      : (tt === 'Từ chối'
        ? ('Giám đốc từ chối' + (d.vgb_tang_y_kien ? ': ' + h(d.vgb_tang_y_kien) : '') +
           '. Sửa lại rồi lưu để xin duyệt lần nữa, hoặc đổi phương thức thanh toán.')
        : 'Khách không trả đồng nào, nhưng hoá đơn vẫn xuất nguyên giá và nguyên thuế ' +
          'theo luật hàng biếu tặng. Đơn chỉ ghi sổ được sau khi Giám đốc duyệt.')) +
    '</div>' +
    (d.docstatus === 0
      ? '<div id="pbTgForm"><div style="font-size:12.5px;color:#98a2b3">Đang tải danh sách lý do...</div></div>'
      : '<div style="font-size:12.5px;color:#475467;line-height:1.6">' +
        '📝 ' + h(d.vgb_tang_ly_do || 'Không ghi lý do') + '</div>') +
    '</div></div>';
  return s;
}

/* ---------------- Ai da lam gi tren mot to hoa don ----------------

   Anh Viet chot 02/09/2026: *"Ten nguoi huy, sua, nguoi cap OTP cung can
   hien thi trong hoa don tren app de quy trach nhiem."*

   MOT khoi dung chung cho ca hai man hoa don, doc tu MOT cua may chu. Neu
   moi man tu dung mot khoi rieng thi som muon hai man noi hai chuyen khac
   nhau ve cung mot to hoa don, ma day la thu de quy trach nhiem.

   Doc hong thi tra ve chuoi rong chu KHONG chan man: thieu mot khoi con
   hon khong mo duoc to hoa don. */
/* Ma tai khoan dang nam o o nguoi ban cua to hoa don dang mo, de o chon
   nguoi mo ra la dung san nguoi cu. Mot man chi mo MOT to hoa don mot luc
   nen mot bien la du. */
var hdGanMa = '';
var hdGanTo = '';

async function hdAiLamGi(name) {
  var a;
  try { a = await api('vagabond.ban_hang.ai_lam_gi', { name: name }); }
  catch (e) { return ''; }
  if (!a || !a.ma) return '';

  var d = function (nhan, gt, mau, id) {
    if (!gt && gt !== 0) return '';
    return '<div style="display:flex;gap:8px;font-size:12.5px;padding:5px 0;' +
      'border-bottom:1px solid #f2f4f7;align-items:baseline">' +
      '<span style="color:#98a2b3;flex:0 0 auto;min-width:118px">' + nhan + '</span>' +
      '<span' + (id ? ' id="' + id + '"' : '') +
      ' style="flex:1;min-width:0;word-break:break-word;color:' +
      (mau || '#344054') + '">' + h(String(gt)) + '</span></div>';
  };

  var s = '<div class="sec">Ai đã làm gì trên hoá đơn này</div>' +
    '<div class="card" style="padding:8px 14px">';
  s += d('Người bán', a.chua_gan ? 'chưa gán' : a.nguoi_ban,
    a.chua_gan ? '#b45309' : '#0f766e', 'hdGanTen');
  /* NUT GAN NGUOI BAN. Don do may dong bo ve (Pancake, cac san) khong co
     ai dang dang nhap luc tao, nen o nguoi ban de trong co chu dich va to
     do roi vao ro "chua gan" ben KPI. Truoc day muon go ro do phai vao tan
     Desk sua tay tung to; nut nay dua viec gan ve ngay man hoa don.
     Chi hien cho nguoi CO QUYEN, va chi gan o nguoi ban chu khong dong
     vao mot con so tien nao, nen gan lai luc nao cung an toan. */
  hdGanMa = a.nguoi_ban_ma || '';
  hdGanTo = a.ma;
  if (a.gan_duoc) {
    s += '<div id="hdGanO" style="padding:7px 0 3px">' +
      '<button class="btn gh" id="hdGanNut" style="margin:0;width:auto;' +
      'font-size:12.5px;padding:5px 11px">' +
      (a.chua_gan ? 'Gán người bán' : 'Đổi người bán') + '</button></div>';
  }
  s += d('Bán lúc', a.ban_luc);
  /* Nguoi LAP khac nguoi BAN khi don do may dong bo ve roi quan ly gan tay
     nguoi ban. Chi hien khi hai ten khac nhau, khong thi thua mot dong. */
  if (a.nguoi_lap && a.nguoi_lap !== a.nguoi_ban) s += d('Người lập phiếu', a.nguoi_lap);
  if (a.nguoi_sua) {
    s += d('Người sửa gần nhất', a.nguoi_sua + (a.lan_sua ? ' · đã sửa ' + a.lan_sua + ' lần' : ''), '#b45309');
    s += d('Sửa lúc', a.sua_luc);
  }
  if (a.nguoi_huy) {
    s += d('Người huỷ', a.nguoi_huy, '#b3261e');
    s += d('Huỷ lúc', a.huy_luc);
    s += d('Lý do huỷ', a.huy_ly_do);
  }
  if (a.nguoi_cap_ma_diem) {
    s += d('Người cấp mã dùng điểm',
      a.nguoi_cap_ma_diem + (a.diem_da_dung ? ' · ' + money(a.diem_da_dung) + ' điểm' : ''),
      '#4338ca');
    s += d('Cấp mã lúc', a.cap_ma_luc);
  }
  return s + '</div>';
}

/* Noi nut "Gan nguoi ban" vao viec. Goi SAU khi dung khung xong, vi luc
   `hdAiLamGi` chay thi khoi HTML moi la chuoi, chua co trong trang.
   Gan xong KHONG dung lai ca man: chi sua lai dong chu tai cho, de thu
   ngan dang xem do khong bi nhay mat cho. */
function hdGanBind() {
  var nut = document.getElementById('hdGanNut');
  var o = document.getElementById('hdGanO');
  if (!nut || !o) return;
  nut.onclick = async function () {
    nut.disabled = true;
    var r;
    try { r = await api('vagabond.kpi.nguoi_dung'); }
    catch (e) {
      nut.disabled = false;
      return toast((e && e.message) || 'Không đọc được danh sách tài khoản.', 4500);
    }
    var op = '<option value="">- để trống, chưa gán -</option>';
    ((r && r.ds) || []).forEach(function (n) {
      op += '<option value="' + h(n.ma) + '"' +
        (n.ma === hdGanMa ? ' selected' : '') + '>' + h(n.ten) + '</option>';
    });
    o.innerHTML = '<div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">' +
      '<select id="hdGanChon" style="flex:1 1 150px;min-width:0;font-size:12.5px;' +
      'padding:5px 7px;border:1px solid #d0d5dd;border-radius:7px">' + op + '</select>' +
      '<button class="btn" id="hdGanLuu" style="margin:0;width:auto;font-size:12.5px;padding:5px 11px">Lưu</button>' +
      '<button class="btn gh" id="hdGanThoi" style="margin:0;width:auto;font-size:12.5px;padding:5px 11px">Thôi</button>' +
      '</div>';
    document.getElementById('hdGanThoi').onclick = function () {
      o.innerHTML = '';
    };
    document.getElementById('hdGanLuu').onclick = async function () {
      var chon = document.getElementById('hdGanChon');
      var ma = chon ? chon.value : '';
      busy(true);
      var kq;
      try { kq = await api('vagabond.nguoi_ban.gan', { name: hdGanTo, nguoi: ma }); }
      catch (e) { busy(false); return toast((e && e.message) || 'Không gán được, thử lại.', 5000); }
      busy(false);
      hdGanMa = ma;
      o.innerHTML = '';
      /* Ve lai dong "Nguoi ban" tai cho. Do trong to hoa don thi may van
         hien nguoi lap phieu, dung y het khi o con trong. */
      var dong = document.getElementById('hdGanTen');
      if (dong) {
        dong.textContent = (kq && kq.ten) || 'chưa gán';
        dong.style.color = ma ? '#0f766e' : '#b45309';
      }
      toast(ma ? ('Người bán: ' + ((kq && kq.ten) || ma)) : 'Đã gỡ người bán.');
    };
  };
}

/* v643 ưu đãi khách tự chọn tại bàn (uu_dai_ban.py). THUẦN. */
function pbCoKm(d) { var v = String((d && d.vgb_km) || '').trim(); return !!v && v !== '[]'; }
function posGiamRieng(d) { return (Number(d && d.vgb_giam_diem) || 0) + (Number(d && d.vgb_giam_ud) || 0); }
/* v680: dòng khuyến mãi của một bill đã lưu, cho đường in lại: chương trình
   trong vgb_km cộng ưu đãi áp tại bàn hoặc tại quầy (vgb_ud_ban, chỉ khi đã
   trừ tiền). Hai nguồn không chồng nhau: uu_dai_ban từ chối bill đã có
   vgb_km. THUẦN. */
function posKmTuBill(d) {
  var ra = [];
  var v = d && d.vgb_km;
  try { v = typeof v === 'string' ? JSON.parse(v || '[]') : (v || []); } catch (e) { v = []; }
  (Array.isArray(v) ? v : []).forEach(function (a) {
    if (a && (Number(a.giam) || 0) > 0) ra.push({ ten: a.ten || a.ma || 'Khuyến mãi', giam: Number(a.giam) });
  });
  var u = posUdBan(d);
  if (u && (Number(u.giam) || 0) > 0) ra.push({ ten: u.ten || u.ma, giam: Number(u.giam) });
  return ra;
}
function posUdBan(d) {
  var v = d && d.vgb_ud_ban;
  if (!v) return null;
  try { v = typeof v === 'string' ? JSON.parse(v) : v; } catch (e) { return null; }
  return v && v.ma ? v : null;
}
function posCheSo(so) {
  var s = String(so || '').replace(/\D/g, '');
  if (s.indexOf('84') === 0 && s.length >= 11) s = '0' + s.slice(2);
  return s.length >= 9 ? s.slice(0, 4) + ' *** ' + s.slice(-3) : '';
}
function posKhoiUdBan(u, boDuoc) {
  var giam = Number(u.giam) || 0;
  /* v678: u.cach có giá trị là quầy áp (uu_dai_ban.ap_quay), không phải khách chọn. */
  var quay = !!u.cach;
  return '<div id="pbUdBan" style="margin:4px 0 6px;padding:10px 12px;border:1.5px solid #6ce9a6;background:#ecfdf3;border-radius:12px;font-size:13.5px;line-height:1.5;color:#05603a">' +
    '<b>🎟 ' + (quay ? 'Khuyến mãi áp tại quầy: ' : 'Ưu đãi khách chọn tại bàn: ') + h(u.ten || u.ma) + '</b><br>' +
    h((u.loai === 'ma' ? 'Mã ' + u.ma + ' · ' : '') + (quay ? u.cach : 'số ' + posCheSo(u.sdt) + ' (đã xác minh Zalo)')) + '<br>' +
    (giam > 0 ? 'Hệ thống đã trừ ' + money(giam) + ' đ vào bill' + (quay ? '.' : ', không cần OTP quản lý.') : 'Chưa trừ: ' + h(u.ly_do || 'chưa đủ điều kiện') + '. Đủ điều kiện thì hệ thống tự trừ.') +
    (u.da_ghi ? '<br>Đã ghi lượt dùng lúc chốt bill.' : '<br>Mã được tính là đã dùng khi chốt bill.') +
    (boDuoc ? '<button class="btn gh" id="pbBoUd" style="margin:8px 0 0;width:100%;min-height:44px;font-size:13.5px">Bỏ ưu đãi này</button>' : '') +
    '</div>';
}

/* v678: khối Khuyến mãi của bill Tạm tính (Dễ báo 20/11/2026: bill gọi qua
   QR không có mục Chương trình, Nhập mã nên khách đưa voucher lúc thanh toán
   thì quầy không áp được). THUẦN. Chỉ hiện khi bill chưa có ưu đãi nào. */
function pbKhoiKm(suaMo) {
  var nut = 'flex:1;min-width:0;min-height:44px;margin:0;font-size:14px';
  return '<div id="pbKm" style="margin:4px 0 6px;padding:10px 12px;border:1.5px dashed #7FE5F6;background:#f5fdff;border-radius:12px">' +
    '<div style="font-size:13.5px;font-weight:600;color:#0B7C93;margin-bottom:8px">🎫 Khuyến mãi</div>' +
    (suaMo ? '<div style="font-size:13px;color:#6b7280;line-height:1.5">Lưu thay đổi món trước, rồi áp khuyến mãi.</div>' :
      '<div style="display:flex;gap:8px"><button class="btn gh" id="pbKmCt" style="' + nut + '">Chương trình</button>' +
      '<button class="btn gh" id="pbKmMa" style="' + nut + '">Nhập mã</button></div>' +
      '<div style="font-size:13px;color:#6b7280;margin-top:7px;line-height:1.5">Mỗi hoá đơn một ưu đãi. Voucher Grab: chọn đúng loại 200.000 hay 300.000 như màn hình khách, chốt bằng Grab Dine-Out kèm mã GD-.</div>') +
    '</div>';
}
/* v1114 (quầy báo 27/12/2026): mục Đổi điểm tích lũy ngay dưới khối Khuyến mãi của bill Tạm tính, kể cả
   bill khách gọi món qua QR. Trước đây bill đã lưu chỉ trừ điểm được ở màn Chi tiết đơn bên Sales. Khối
   nhập điểm và mã dùng chung diemDonHtml (01-khung-app.js). THUẦN. st null là bill chưa gắn khách. */
function pbKhoiDiem(st, suaMo) {
  var dau = '<div style="font-size:13.5px;font-weight:600;color:#92400e">⭐ Đổi điểm tích lũy</div>';
  var nho = function (t) { return '<div style="font-size:13px;color:#6b7280;line-height:1.5;margin-top:6px">' + t + '</div>'; };
  var nut = function (id, t) { return '<button type="button" class="btn gh" id="' + id + '" style="margin:8px 0 0;width:100%;min-height:44px;font-size:14px">' + t + '</button>'; };
  var than;
  if (suaMo) than = nho('Lưu thay đổi món trước, rồi đổi điểm.');
  else if (!st) than = nho('Gắn khách thành viên vào bill thì mới đổi điểm được.') + nut('pbDiemGan', 'Gắn khách thành viên');
  else if (st.loi) than = nho('Chưa đọc được điểm của khách.') + nut('pbDiemThu', 'Đọc lại điểm');
  else if (!st.tru) than = nho('Đang đọc điểm của khách...');
  else if (st.tru.dung_duoc && !st.mo) than = nho('Khách có <b>' + money(st.tru.so_du) + '</b> điểm, bill này dùng được tối đa <b>' + money(st.tru.toi_da) + '</b> điểm.') + nut('pbDiemMo', 'Đổi điểm tích lũy');
  else than = diemDonHtml(st);
  return '<div id="pbDiem" style="margin:4px 0 6px;padding:10px 12px;border:1.5px dashed #fcd34d;background:#fffdf5;border-radius:12px">' + dau + than + '</div>';
}
/* Nối khối Đổi điểm: đọc điểm sau khi màn đã vẽ (không giữ màn chờ mạng), vẽ lại tại chỗ. */
function pbNoiDiem(d, veLai) {
  var st = pbLaKhachChung(String(d.vgb_khach_no || '').trim() || d.customer) ? null :
    { id: 'pbd', si: d.name, tuBill: 1, tru: null, phien: null, kenh: 'zalo', mo: false };
  /* khoi là đúng khối của màn này. Mở bill khác thì #pbDiem đã là khối của bill khác:
     câu trả lời về muộn phải bỏ, không vẽ đè, không kéo về bill cũ (Codex #1096). */
  var khoi = document.getElementById('pbDiem');
  function conDay() { return !!khoi && document.getElementById('pbDiem') === khoi; }
  function ve() {
    if (!conDay()) return;
    var tam = document.createElement('div');
    tam.innerHTML = pbKhoiDiem(st);
    var moi = tam.firstChild;
    khoi.parentNode.replaceChild(moi, khoi);
    khoi = moi;
    gan();
  }
  async function doc() {
    st.loi = false; st.tru = null; ve();
    try { st.tru = await api('vagabond.diem_otp.tinh_trang', { si_name: d.name }); } catch (e) { st.loi = true; }
    ve();
  }
  function gan() {
    var n = document.getElementById('pbDiemGan');
    if (n) n.onclick = function () {
      var i = document.getElementById('pbTvTim');
      if (!i) return;
      if (i.scrollIntoView) i.scrollIntoView({ block: 'center' });
      i.focus();
    };
    n = document.getElementById('pbDiemThu');
    if (n) n.onclick = doc;
    n = document.getElementById('pbDiemMo');
    if (n) n.onclick = function () { st.mo = true; ve(); };
    if (st && st.tru) diemDonGan(st);
  }
  if (!khoi) return;
  if (!st) return gan();
  st.ve = ve;
  st.napLai = async function () { if (conDay()) veLai(); };
  return doc();
}
function pbDongKm(x) {
  var duoc = !!x.dung_duoc;
  return '<div data-kmq="' + h(x.ma) + '" style="display:flex;align-items:center;gap:10px;min-height:44px;padding:10px 0;border-bottom:1px solid #f2f4f7;cursor:' + (duoc ? 'pointer' : 'default') + ';opacity:' + (duoc ? '1' : '.6') + '">' +
    '<span style="width:34px;height:34px;flex:none;border-radius:9px;background:#f0fdfa;display:flex;align-items:center;justify-content:center;font-size:17px">🎫</span>' +
    '<div style="flex:1;min-width:0"><div style="font-size:14.5px;font-weight:600">' + h(x.ten) + '</div>' +
    '<div style="font-size:13px;color:' + (duoc ? '#05603a' : '#9a3412') + ';margin-top:2px">' +
    (duoc ? (x.tang ? 'Tặng ' + h(x.tang) + ' (máy thêm vào bill), trừ ' + money(x.giam) + ' đ' : 'Giảm ' + money(x.giam) + ' đ') +
      (x.can_otp ? ' · cần OTP quản lý' : '') : 'Không áp được: ' + h(x.ly_do || 'chưa đủ điều kiện')) +
    '</div></div></div>';
}

/* v677: khối Khách thành viên của bill Tạm tính. Khách thật (không phải khách
   chung của quầy) thì hiện tên kèm Đổi khách, Gỡ; chưa có thì ô tìm như ô
   Khách ở màn Tính tiền. Gõ đủ 10 số mà không ai có số đó thì nút tạo khách
   mới bằng số đó. THUẦN với d. */
function pbLaKhachChung(ma) {
  var m = String(ma || '').trim();
  return !m || m.indexOf('Khách lẻ') === 0 || m === 'Khách bán lẻ';
}
/* Máy chủ vừa trả điểm (đổi khách, bớt món, thêm khuyến mãi) thì nói ngay cho thu ngân báo khách. THUẦN. */
function pbCauTraDiem(r) {
  return r && Number(r.tra_diem) > 0 ? ' Máy đã trả lại ' + money(r.tra_diem) + ' điểm cho khách, xem lại tổng tiền.' : '';
}
function pbKhoiTv(d) {
  var ma = String(d.customer || '').trim();
  var html = '<div class="sec">Khách thành viên</div><div class="card" id="pbTv" style="padding:12px 14px">';
  var dungDiem = Number(d.vgb_giam_diem) > 0;
  if (!pbLaKhachChung(ma)) {
    html += '<div style="display:flex;align-items:center;gap:10px">' +
      '<span style="width:40px;height:40px;flex:none;border-radius:50%;background:#e0f7fb;color:#0b7c93;display:grid;place-items:center;font-size:18px">👤</span>' +
      '<div style="flex:1;min-width:0"><b style="font-size:15px">' + h(d.customer_name || ma) + '</b>' +
      '<div style="font-size:13px;color:#0b7c93">Chốt bill thì cộng điểm cho khách này</div></div></div>' +
      (dungDiem ? '<div style="font-size:13px;color:#6b7280;line-height:1.5;margin-top:8px">Bill đang giảm bằng điểm của khách này. Đổi hay gỡ khách thì máy trả lại điểm.</div>' : '') +
      '<div style="display:flex;gap:8px;margin-top:10px">' +
      '<button class="btn gh" id="pbTvDoi" style="flex:1;margin:0;min-height:44px">Đổi khách</button>' +
      '<button class="btn gh" id="pbTvGo" style="flex:1;margin:0;min-height:44px;color:#b3261e">Gỡ khách</button></div>';
  } else {
    html += '<div style="font-size:13px;color:#6b7280;line-height:1.5;margin-bottom:8px">Bill đang đứng tên khách chung nên chốt bill không cộng điểm. ' +
      'Hỏi số điện thoại của khách rồi chọn, hoặc nhờ khách bấm Tích điểm trên trang gọi món.</div>';
  }
  html += '<div style="position:relative' + (pbLaKhachChung(ma) ? '' : ';display:none;margin-top:10px') + '" id="pbTvTimO">' +
    '<input class="tin" id="pbTvTim" placeholder="Số điện thoại hoặc tên khách" autocomplete="off" inputmode="search" style="min-height:44px">' +
    '<div id="pbTvGoi" style="margin-top:6px"></div></div></div>';
  return html;
}
/* Số di động Việt Nam đủ 10 số bắt đầu bằng 0 (bỏ dấu cách, +84). Đầu số khớp
   DAU_SO ở lib.py: máy chủ không nhận đầu số nào thì ở đây cũng không. THUẦN. */
function pbSoMoi(q) {
  var s = String(q || '').replace(/[^0-9+]/g, '');
  if (s.indexOf('+84') === 0) s = '0' + s.slice(3);
  else if (s.indexOf('84') === 0 && s.length === 11) s = '0' + s.slice(2);
  return /^0(3[2-9]|5[25689]|7[06-9]|8[1-9]|9[0-46-9])[0-9]{7}$/.test(s) ? s : '';
}
function pbNoiTv(d, veLai) {
  var o = document.getElementById('pbTv');
  if (!o) return;
  var dangGan = false;
  async function gan(than, bao) {
    if (dangGan) return;
    dangGan = true;
    try {
      var r = await api('vagabond.tich_diem_ban.gan_quay', Object.assign({ name: d.name }, than));
      toast((r && r.khach ? 'Đã gắn ' + (r.ten || r.khach) + '. Chốt bill là cộng điểm.' : (bao || 'Đã gỡ khách, bill về khách chung.')) + pbCauTraDiem(r), 4800);
      veLai();
    } catch (e) {
      toast((e && e.message) || 'Chưa gắn được khách. Thử lại.', 4800);
    } finally { dangGan = false; }
  }
  var nDoi = document.getElementById('pbTvDoi');
  if (nDoi) nDoi.onclick = function () {
    var tO = document.getElementById('pbTvTimO');
    if (tO) tO.style.display = '';
    var i = document.getElementById('pbTvTim');
    if (i) i.focus();
  };
  var nGo = document.getElementById('pbTvGo');
  if (nGo) nGo.onclick = async function () {
    if (!await confirmSheet('Gỡ khách khỏi bill này?', 'Bill về khách chung, chốt bill sẽ không cộng điểm cho ai.' + (Number(d.vgb_giam_diem) > 0 ? ' Máy trả lại điểm đang dùng và bill hết giảm từ điểm.' : ''), 'Gỡ khách', true)) return;
    gan({ khach: '' });
  };
  var inp = document.getElementById('pbTvTim'), hop = document.getElementById('pbTvGoi');
  if (!inp || !hop) return;
  var tre = null, lan = 0;
  function ve(ds, q) {
    var moi = pbSoMoi(q);
    var khop = ds.slice(0, 8).map(function (k) {
      return '<div class="shi" data-tvkh="' + h(k.name) + '" style="min-height:44px;font-size:14px;border:1px solid #eef0f4;border-radius:10px;margin-top:6px">' +
        '<span>👤</span><div style="flex:1;min-width:0"><b>' + h(k.customer_name || k.name) + '</b>' +
        '<div style="font-size:12.5px;color:#6b7280">' + h(k.mobile_no || k.name) + '</div></div>' +
        '<span style="color:#0b7c93;font-size:13px;font-weight:600">Gắn</span></div>';
    }).join('');
    var trung = moi && ds.some(function (k) { return pbSoMoi(k.mobile_no) === moi; });
    hop.innerHTML = khop + (moi && !trung
      ? '<button class="btn gh" id="pbTvTao" data-so="' + h(moi) + '" style="width:100%;margin:8px 0 0;min-height:44px">➕ Tạo khách mới với số ' + h(moi) + '</button>'
      : '') + (!khop && !moi && q ? '<div style="font-size:13px;color:#98a2b3;margin-top:6px">Không có khách nào khớp. Gõ đủ 10 số điện thoại để tạo khách mới.</div>' : '');
  }
  async function tim(q) {
    var toi = ++lan;
    var kq = null;
    try { kq = await api('vagabond.cong_no.tim_khach', { tu_khoa: q }); } catch (e) { kq = null; }
    /* Câu trả lời của lần gõ cũ về sau lần gõ mới thì bỏ (loại 8). */
    if (toi !== lan) return;
    ve(((kq && kq.khach) || []).filter(function (k) { return !pbLaKhachChung(k.name); }), q);
  }
  /* Codex #596 vòng 2 (loại 8): gõ là bỏ ngay kết quả của từ khoá cũ, kể cả
     câu trả lời về trong lúc chờ debounce, để không bấm nhầm khách. */
  inp.oninput = function () {
    if (tre) clearTimeout(tre);
    lan++;
    hop.innerHTML = '';
    var q = inp.value.trim();
    if (!q) return;
    tre = setTimeout(function () { tim(q); }, 260);
  };
  hop.onclick = async function (e) {
    var k = e.target.closest('[data-tvkh]');
    if (k) return gan({ khach: k.getAttribute('data-tvkh') });
    var t = e.target.closest('#pbTvTao');
    if (t) {
      var ten = await promptSheet('Tên khách (không bắt buộc)', 'Ví dụ: Chị Lan');
      if (ten === null) return;
      gan({ sdt: t.getAttribute('data-so'), ten: ten || '' });
    }
  };
}

/* Hàng nút dưới mỗi món khi SỬA bill: đá đường, ghi chú, tách ly, cùng hộp với màn tính
   tiền. Trước đây bill đã lưu chỉ đổi được số lượng (quầy bar báo 31/12/2026). */
function pbDongDan(m, i) {
  if (m.combo_tien != null || posLaPhiGiao(m.item_code)) return '';
  function nut(k, chu) { return '<button data-' + k + '="' + i + '" style="min-height:44px;padding:4px 0;margin:0;border:0;background:none;font-family:inherit;cursor:pointer;max-width:100%"><span style="display:inline-block;background:#fff;color:#374151;border:1.5px solid #d7dce5;border-radius:999px;padding:5px 12px;font-size:13px;font-weight:600">' + chu + '</span></button>'; }
  return '<div style="flex-basis:100%;display:flex;flex-wrap:wrap;column-gap:7px">' + (posLaNuoc(m) ? nut('stc', 'Đá, đường') : '') + nut('sgc', m.gc ? 'Ghi chú: ' + h(m.gc) : 'Ghi chú món') + posNutTach(m, i) + '</div>';
}

var pbPollId = null, pbLuot = 0;
function pbPollTat() { if (pbPollId) { clearInterval(pbPollId); pbPollId = null; } }
async function scrPosBill(name) {
  pbPollTat();
  posCuaDinh = S.stack[S.stack.length - 1];
  frame('Hoá đơn ' + name, '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('frappe.client.get', { doctype: 'Sales Invoice', name: name }); }
  catch (e) { frame('Hoá đơn', '<div class="emp"><div class="e1">⚠️</div><div>' + h((e && e.message) || 'Không đọc được hoá đơn') + '</div></div>'); return; }
  await cfgBanHang();
  var tamTinh = !!d.vgb_tam_tinh, nhap = d.docstatus === 0;
  var maBill = d.custom_pancake_display_id || '';
  var dsPt = posDiemTheoQuay(d.vgb_quay) ? ptTaiQuay(d.custom_nguon || '', d.vgb_pt_thanh_toan) : ptTheoNguon(d.custom_nguon || '', d.vgb_pt_thanh_toan);
  var daKy = !!d.custom_hddt_so;
  if (posSua && posSua.name !== name) posSua = null;
  var suaMo = !!posSua;
  /* v643: phần giảm RIÊNG (điểm thành viên, ưu đãi khách chọn tại bàn) không
     phải giảm tay. Ô Giảm giá khi sửa chỉ là phần tay; máy chủ tự cộng phần
     riêng (ban_hang._giam_rieng). Trước đây ô nạp cả discount_amount nên lưu
     lại là phần riêng bị cộng hai lần. */
  var giamRieng = posGiamRieng(d);
  var udBan = posUdBan(d);

  function monTuDoc() {
    return (d.items || []).map(function (m) {
      var tc = [];
      var mo = /\[([^\]]+)\]/.exec(String(m.description || ''));
      if (mo) tc = String(mo[1]).split(',').map(function (x) { return x.trim(); }).filter(Boolean);
      /* Dong bat dau bang dau ※ la GHI CHU RIENG cua mon do. */
      var gc = '';
      var mg = /\u203b\s*(.+)/.exec(String(m.description || ''));
      if (mg) gc = String(mg[1]).trim();
      /* Dong bat dau bang dau ◈ la TEN COMBO ma mon do thuoc ve - phai doc
         lai duoc thi in lai bill cu moi con thay combo (anh Viet 11/08). */
      var cb = '';
      var mc = /\u25c8\s*(.+)/.exec(String(m.description || ''));
      if (mc) cb = String(mc[1]).trim();
      return { item_code: m.item_code, ten: m.item_name || m.item_code, qty: m.qty, rate: m.rate, tc: tc, gc: gc, combo: cb, combo_ma_goc: m.vgb_combo_ma, dong_goc: m.name, combo_tien: m.vgb_combo_luong ? m.vgb_combo_tien : null };
    });
  }
  var mon = suaMo ? posSua.mon : monTuDoc();
  var giamTayO = suaMo ? posSoTien(posSua.giam) : 0;
  var giam = suaMo ? giamTayO + giamRieng : (d.discount_amount || 0);
  var tongMon = mon.reduce(function (t, m) { return t + (m.combo_tien != null ? m.combo_tien : m.qty * m.rate); }, 0);
  var phaiThu = suaMo ? Math.max(0, tongMon - giam) : d.grand_total;
  var soBan = suaMo ? posSua.so_ban : (d.vgb_so_ban || '');

  /* ----- the dau: ma, chip trang thai, so ban ----- */
  var html = '<div class="card" style="padding:12px 14px">' +
    '<div style="display:flex;justify-content:space-between"><b style="font-size:16px">' + h(maBill || d.name) + '</b><span style="color:#98a2b3;font-size:12px">' + h(d.name) + '</span></div>' +
    '<div style="font-size:12px;color:#6b7280">' + h(d.custom_nguon || '') + ' · ' + h(String(d.creation || '').slice(0, 16)) +
    (d.vgb_quay ? ' · quầy ' + h(d.vgb_quay) : '') + '</div>' +
    /* KHACH TREN BILL. Truoc 01/09/2026 man nay trang tron phan khach, nen
       cung mot to hoa don mo ben Sales thi thay ten con mo ben quay thi
       khong. Doc bang ham dung chung de hai man khong bao gio lech nhau. */
    (khachMotDong(d) ? '<div style="font-size:13.5px;font-weight:600;margin-top:3px">👤 ' + khachMotDong(d) + '</div>' : '') +
    '<div style="margin-top:4px">' + posChipBill({
      docstatus: d.docstatus, vgb_tam_tinh: d.vgb_tam_tinh, vgb_pt_thanh_toan: d.vgb_pt_thanh_toan,
      sepay_du: 0, custom_hddt_so: d.custom_hddt_so, vgb_xhd_mst: d.vgb_xhd_mst, vgb_xhd_ten: d.vgb_xhd_ten,
      discount_amount: d.discount_amount, vgb_ghi_chu: '',
      vgb_huy: d.vgb_huy, vgb_lan_sua: d.vgb_lan_sua
    }) +
    (soBan ? '<span style="display:inline-block;background:#fef3c7;color:#92400e;font-size:12px;font-weight:700;border-radius:999px;padding:3px 10px;margin:3px 5px 0 0">🪑 Bàn ' + h(soBan) + '</span>' : '') +
    '</div></div>' +
    /* CHO TRONG cho the thanh vien. Ve rong truoc roi nhet sau, vi the
       phai hoi may chu them mot luot; cho luot do xong moi ve ca man thi
       thu ngan phai ngoi nhin man trang. */
    '<div id="pbThe"></div>' +
    /* v808 (#761): khối Cà thẻ tại quầy (POS) cho bill đã ghi sổ còn nợ. Vẽ rỗng
       trước, hỏi máy chủ số còn nợ rồi mới nhét vào (tnqKhoi). */
    (!nhap && !d.vgb_huy ? '<div id="pbThuNo"></div>' : '');

  /* Bill da huy: noi thang o ngay dau man, khong de thu ngan doc het bang
     mon roi moi phat hien minh dang xem mot to da bo. */
  if (d.vgb_huy) {
    html += '<div class="card" style="padding:12px 14px;margin-top:10px;background:#fef2f2;border:1px solid #fecaca">' +
      '<b style="font-size:14.5px;color:#991b1b">🚫 Bill này đã huỷ</b>' +
      '<div style="font-size:13px;color:#7f1d1d;line-height:1.6;margin-top:3px">' +
      'Lý do: ' + h(d.vgb_huy_ly_do || 'không ghi') +
      (d.vgb_huy_boi ? '<br>Người huỷ: ' + h(d.vgb_huy_boi) : '') +
      (d.vgb_huy_luc ? ' · ' + h(String(d.vgb_huy_luc).slice(0, 16)) : '') +
      '<br>Bill vẫn nằm nguyên trong hệ thống để đối chiếu, chỉ không tính vào doanh thu.' +
      '</div></div>';
  }

  /* ----- bang mon ----- */
  var suaMon = suaMo && nhap; /* hoa don da ghi so thi khong doi mon duoc */
  html += '<div class="card" style="padding:6px 14px;margin-top:10px">';
  if (!mon.length) html += '<div style="padding:14px 0;color:#a0a6b4">Hoá đơn không còn món nào.</div>';
  mon.forEach(function (m, i) {
    var NUT = 'height:34px;width:34px;flex:none;border:1px solid #e5e7eb;background:#fff;border-radius:9px;font-size:17px;line-height:1;padding:0;cursor:pointer';
    html += '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:8px 0;border-bottom:1px solid #f0f2f6">' +
      '<div style="flex:1 1 ' + (suaMon ? 190 : 0) + 'px;min-width:0"><div style="font-size:14px">' + h(m.ten) + '</div>' +
      ((m.tc || []).length ? '<div style="color:#0f766e;font-size:12px;margin-top:2px">⚙ ' + h(m.tc.join(', ')) + '</div>' : '') +
      pbOChipPhieu(m, d.name) + '</div>' +
      (suaMon
        ? '<div style="display:flex;flex-wrap:nowrap;align-items:center;gap:8px;margin-left:auto">' +
          '<button data-sbot="' + i + '" style="' + NUT + '">&minus;</button>' +
          '<b style="min-width:20px;text-align:center">' + money(m.qty) + '</b>' +
          '<button data-scong="' + i + '" style="' + NUT + '">+</button>' +
          '<b style="min-width:66px;text-align:right">' + money((m.combo_tien != null ? m.combo_tien : m.qty * m.rate)) + '</b>' +
          '<button aria-label="Xoá dòng" data-sxoa="' + i + '" style="' + NUT + ';color:#b3261e">✕</button></div>'
        : '<b style="white-space:nowrap">x' + money(m.qty) + '</b><b style="min-width:76px;text-align:right">' + money((m.combo_tien != null ? m.combo_tien : m.qty * m.rate)) + '</b>') +
      (suaMon ? pbDongDan(m, i) : '') + '</div>';
  });
  if (suaMon) html += '<div style="padding:9px 0"><button class="btn gh" id="pbThemMon" style="width:100%;margin:0">➕ Thêm món</button></div>';
  if (giam) html += '<div style="display:flex;justify-content:space-between;padding:7px 0;color:#b45309"><span>Giảm giá</span><b>-' + money(giam) + '</b></div>';
  if (udBan) html += posKhoiUdBan(udBan, nhap && tamTinh && !udBan.da_ghi);
  else if (tamTinh && nhap && !d.vgb_huy && !pbCoKm(d)) html += pbKhoiKm(suaMo);
  if (tamTinh && nhap && !d.vgb_huy) html += pbKhoiDiem(pbLaKhachChung(String(d.vgb_khach_no || '').trim() || d.customer) ? null : {}, suaMo);
  html += '<div style="display:flex;justify-content:space-between;padding:9px 0;font-size:16px"><b>' + (tamTinh ? 'TẠM TÍNH' : 'PHẢI THU') + '</b><b>' + money(phaiThu) + ' đ</b></div></div>';

  /* ----- khach thanh vien (v677) -----
     Dễ báo 20/11/2026: bill gọi qua QR đứng tên khách chung nên chốt bill
     không cộng điểm cho ai, màn Sửa hoá đơn lại chỉ có ô xuất hoá đơn. Bill
     Tạm tính chưa chốt nay có khối này ngay trên màn bill (không cần OTP vì
     không đổi tiền): tìm khách, hoặc gõ số mới để tạo khách, gỡ được. Khách
     tự đăng nhập Zalo trên trang gọi món thì khối hiện sẵn tên khách. */
  if (tamTinh && nhap && !d.vgb_huy) html += pbKhoiTv(d);

  /* ----- khoi thong tin xuat hoa don khach da dien ----- */
  var coXhd = xhdCoNguoiMua(d);
  html += '<div class="sec">Thông tin xuất hoá đơn</div>';
  if (suaMo) {
    html += '<div class="card" style="padding:12px 14px;display:grid;gap:9px">' +
      '<input class="tin" id="pbXTen" placeholder="Tên công ty trên hoá đơn" value="' + h(posSua.xh.ten || '') + '">' +
      '<div style="display:flex;gap:8px"><input class="tin" id="pbXMst" data-khong-ngan="mã số thuế" inputmode="numeric" placeholder="Mã số thuế" value="' + h(posSua.xh.mst || '') + '" style="flex:1">' +
      '<button class="btn gh" id="pbXTra" style="margin:0;flex:0 0 34%">🔍 Tra MST</button></div>' +
      '<div style="font-size:13px;color:#475467;line-height:1.5">' + XHD_NHAC_MST + '</div>' +
      '<input class="tin" id="pbXDc" placeholder="Địa chỉ công ty" value="' + h(posSua.xh.dc || '') + '">' +
      '<input class="tin" id="pbXMail" placeholder="Email nhận hoá đơn điện tử" value="' + h(posSua.xh.email || '') + '"></div>';
  } else if (coXhd) {
    var dongX = function (nhan, gt) {
      return '<div style="display:flex;justify-content:space-between;gap:10px;padding:6px 0;border-bottom:1px solid #f0f2f6">' +
        '<span style="color:#6b7280;font-size:13px;flex:none">' + nhan + '</span>' +
        '<b style="font-size:13.5px;text-align:right;word-break:break-word">' + h(gt || '-') + '</b></div>';
    };
    html += '<div class="card" style="padding:6px 14px">' +
      dongX('Tên công ty', d.vgb_xhd_ten) + dongX('Mã số thuế', d.vgb_xhd_mst || 'Không có') +
      dongX('Địa chỉ', d.vgb_xhd_dia_chi) + dongX('Email nhận', d.vgb_xhd_email) +
      '<div style="padding:8px 0;font-size:12.5px;color:' + (daKy ? '#15803d' : '#b45309') + '">' +
      (daKy ? '✅ Đã phát hành hoá đơn điện tử số ' + h(d.custom_hddt_so) : '⏳ Máy tự xuất hoá đơn sau 4 tiếng, muộn nhất 23:00') + '</div></div>';
  } else {
    html += '<div class="card" style="padding:12px 14px;font-size:13.5px;color:#6b7280;line-height:1.6">' +
      'Khách chưa gửi thông tin xuất hoá đơn. Khách quét mã QR cuối hoá đơn giấy để tự điền (mã có hiệu lực 2 tiếng), ' +
      'hoặc nhân viên bấm <b>Sửa hoá đơn</b> để điền hộ.</div>';
  }

  if (!daKy && !d.vgb_huy && Number(d.docstatus) !== 2) {
    html += '<div class="card"><button class="btn gh" id="pbLinkXhd" style="width:100%;min-height:44px">Tạo link điền thông tin xuất hoá đơn</button>' +
      '<div id="pbLinkXhdKetQua" style="font-size:13px;word-break:break-word"></div></div>';
  }

  /* ----- thanh toan ----- */
  /* KHI NAO CHO CHON PHUONG THUC THANH TOAN
     ---------------------------------------
     Chi Loan Anh bao 31/08/2026, anh Việt chuyển lại: bấm vào đơn trong
     danh sách thì KHÔNG có ô chọn phương thức thanh toán, phải đi vòng qua
     ô tìm kiếm mới cập nhật được. Đơn 92243 của Ms.Tâm là ca thật.

     Gốc: điều kiện cũ chỉ mở ô chọn cho bill TẠM TÍNH. Đơn Pancake đồng bộ
     về là bill nháp thường, không phải tạm tính, nên rơi vào nhánh KHOÁ và
     màn bảo "bấm Sửa hoá đơn rồi nhập mã OTP của quản lý ca". Trong khi đó
     màn Chi tiết đơn mở từ ô tìm thì luôn cho chọn. Cùng một tờ hoá đơn,
     hai màn nói hai kiểu, và kiểu chặt hơn lại nằm đúng trên đường mà thu
     ngân đi hàng ngày.

     Nay: đơn CHƯA GHI SỔ mà CHƯA CÓ phương thức thanh toán thì cho chọn tự
     do, không cần OTP. Đây là điền vào chỗ TRỐNG, bắt buộc phải điền trước
     khi ghi sổ, chứ không phải sửa một con số đã thu của khách. Chính máy
     chủ cũng đang nghĩ vậy: `ban_hang.pos_chot` ghi rõ "chọn phương thức
     thanh toán vẫn tự do, đó là nghiệp vụ bình thường, không dính gì đến
     tiền của bill". Hàng rào OTP nằm ở front-end chứ máy chủ chưa bao giờ
     đòi. Nghĩa là suốt thời gian qua nó chỉ chặn người làm thật.

     Đơn đã CÓ phương thức rồi mà muốn ĐỔI thì vẫn phải qua Sửa hoá đơn và
     OTP như cũ: lúc đó là đụng vào tiền đã thu, khác hẳn. */
  var chuaCoPt = nhap && !d.vgb_pt_thanh_toan && !d.vgb_huy;
  var choChon = suaMo || (nhap && tamTinh) || chuaCoPt;
  var PB_PT = suaMo ? (posSua.pt || d.vgb_pt_thanh_toan || '') : (d.vgb_pt_thanh_toan || '');
  /* v607 Codex #493 vong 5: 1 khi nguoi dung VUA BAM chip phuong thuc tren
     man nay. Gui kem doi_pt cho may chu: chi khi do may chu moi coi la chon
     mot phuong thuc cho CA don va bo bang tach so du tra truoc. Cac lan
     luu, chot, sua chi gui kem phuong thuc dang hien thi giu nguyen bang. */
  var PB_DOI_PT = suaMo && posSua.doiPt ? 1 : 0;
  html += '<div class="sec">' + (nhap && !suaMo && (tamTinh || chuaCoPt)
    ? 'Khách thanh toán bằng gì?' : 'Thanh toán') + '</div>';
  /* v628 TH2: chỗ báo khách đã chuyển thừa (vẽ sau khi hỏi máy chủ). */
  html += '<div id="pbThua"></div>';
  /* Bill đang chờ thu thì đẩy sang màn hình khách (25-man-hinh-khach.js). Máy có màn phụ mà chưa mở thì nhắc ngay đây. */
  /* Mỗi lần dựng màn một số lượt: sửa món hay mở lại CÙNG bill thì câu trả lời muộn của lượt trước phải bỏ. */
  var cfdCho = cfdBillCho(d), luotMan = String(++pbLuot);
  if (cfdCho) html += '<div id="cfdBill" data-luot="' + luotMan + '" hidden></div>' + (cfdCo() && cfdCoManPhu() ? '<div id="cfdOBill">' + cfdKhoi() + '</div>' : '');
  /* Noi thang la con thieu gi, dung de thu ngan tu doan. Cau nay chi hien
     dung ca don nhap chua co phuong thuc. */
  if (chuaCoPt && !suaMo) {
    html += '<div style="margin:0 0 8px;padding:8px 11px;background:#fffbeb;' +
      'border:1px solid #fde68a;border-radius:9px;font-size:12.5px;color:#92400e;' +
      'line-height:1.55">Đơn này <b>chưa chọn phương thức thanh toán</b>. Chọn ' +
      'giúp rồi bấm Lưu, hoặc chọn xong ghi sổ luôn. Không cần mã OTP.</div>';
  }
  if (choChon) {
    html += '<div class="card" style="padding:12px 14px;display:grid;gap:10px">' +
      '<div id="pbPt" style="display:grid;grid-template-columns:1fr 1fr;gap:8px">' + posNutPt(dsPt, PB_PT) + '</div>' +
      '<div id="pbQr"></div>' +
      '<input class="tin" id="pbMtc" placeholder="Mã tham chiếu (biên lai thẻ, mã giao dịch...)" value="' + h((suaMo ? posSua.mtc : d.vgb_ma_tham_chieu) || '') + '">' +
      (suaMo ? '<input class="tin" id="pbGiam" data-oso="tien" inputmode="numeric" placeholder="Giảm giá tay cả hoá đơn (đ)" value="' + (giamTayO ? money(giamTayO) : '') + '">' : '') +
      '<input class="tin" id="pbGhiChu" placeholder="Ghi chú hoá đơn" value="' + h((suaMo ? posSua.ghi_chu : d.vgb_ghi_chu) || '') + '">' +
      (suaMo && String(d.custom_nguon || '').indexOf('Tại chỗ') === 0
        ? '<input class="tin" id="pbBan" placeholder="Số bàn" value="' + h(soBan) + '">' : '') +
      '</div>';
  } else {
    /* KHOA: chi doc, muon doi phai bam Sua hoa don + ma OTP quan ly */
    html += '<div class="card" style="padding:12px 14px">' +
      '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">' +
      '<span style="display:inline-block;background:#e0f2fe;color:#075985;font-size:13px;font-weight:700;border-radius:999px;padding:5px 13px">' + h(d.vgb_pt_thanh_toan || 'Chưa chọn') + '</span>' +
      (d.vgb_ma_tham_chieu ? '<span style="display:inline-block;background:#ede9fe;color:#5b21b6;font-size:13px;font-weight:700;border-radius:999px;padding:5px 13px">Mã ' + h(d.vgb_ma_tham_chieu) + '</span>' : '') +
      '</div>' +
      (d.vgb_ghi_chu ? '<div style="font-size:13.5px;margin-top:10px">📝 ' + h(d.vgb_ghi_chu) + '</div>' : '') +
      '<div style="font-size:12.5px;color:#6b7280;margin-top:10px;line-height:1.6">🔒 Hoá đơn đã thu tiền của khách nên khoá lại. ' +
      'Cần sửa thì bấm <b>Sửa hoá đơn</b> rồi nhập mã OTP xin của quản lý ca.</div></div>';
  }

  /* ----- khoi Hang tang khong thu tien (anh Viet 31/08/2026) -----

     Don tra bang "Hang tang" khong thu dong nao cua khach, nhung hoa don van
     xuat NGUYEN GIA va nguyen thue suat theo luat hang bieu tang. Doi lai,
     no khong ghi so duoc cho toi khi Giam doc bam duyet ben man Duyet don
     hang tang trong phan he Ke toan.

     Vi sao khoi nay luon nam san trong trang, chi an di. Thu ngan bam chon
     "Hang tang" trong luoi phuong thuc thi khong co luot ve lai man - luoi
     do chi doi mau o duoc chon. Dung ma nguon dung o day thi phai ve lai ca
     man, ma ve lai thi mat cai vua chon vi no chua duoc luu. Nen dung san
     roi bat len bang mot dong style. */
  var pbLaTang = String(d.vgb_pt_thanh_toan || '') === 'Hàng tặng';
  if (nhap && !d.vgb_huy) {
    html += pbKhoiTang(d, PB_PT === 'Hàng tặng' || pbLaTang);
    /* v607: khoi So du tra truoc (55-so-du-tra-truoc.js). */
    html += '<div id="pbSoDu" style="display:' + (PB_PT === 'Số dư trả trước' ? 'block' : 'none') + '"></div>';
  } else if (pbLaTang) {
    html += pbKhoiTang(d, true);
  }

  /* ----- nut duoi chan man ----- */
  var foot;
  if (d.vgb_huy) {
    foot = '<div style="display:flex;gap:8px">' +
      '<button class="btn gh" id="pbIn" style="flex:1;margin:0">🖨 In</button>' +
      (coQuyenHuy() ? '<button class="btn gh" id="pbGoHuy" style="flex:1;margin:0">↩️ Gỡ dấu huỷ</button>' : '') +
      '</div>';
  } else if (suaMo) {
    foot = '<div style="display:flex;gap:8px">' +
      '<button class="btn gh" id="pbHuySua" style="flex:0 0 34%;margin:0">✕ Thôi sửa</button>' +
      '<button class="btn" id="pbLuuSua" style="flex:1;margin:0">💾 Lưu thay đổi</button></div>';
  } else {
    foot = '<div style="display:flex;gap:8px">' +
      '<button class="btn gh" id="pbIn" style="flex:0 0 30%;margin:0">🖨 In</button>' +
      (nhap
        ? (tamTinh
          ? '<button class="btn" id="pbChot" style="flex:1;margin:0">✅ Chốt hoá đơn - khách đã trả</button>'
          : '<button class="btn" id="pbLuuDon" style="flex:1;margin:0">Lưu đơn</button>')
        : '<div style="flex:1;display:flex;align-items:center;justify-content:center;color:#15803d;font-weight:700">✅ Đã ghi sổ</div>') +
      '</div>' +
      /* Tem hien khi bill co bat ky mon nao; phieu lam mon chi hien khi co
         mon nuoc. Cung mot luat voi hai man bao thanh cong ben man tinh
         tien, xem ghi chu o posNutIn. */
      ((d.items || []).length
        ? '<div style="display:flex;gap:8px;margin-top:8px">' +
          (posCoNuoc(d.items || []) ? '<button class="btn gh" id="pbPhieuMon" style="flex:1;margin:0">🧾 In phiếu làm món</button>' : '') +
          '<button class="btn gh" id="pbTemLy" style="flex:1;margin:0">🏷 In tem món</button></div>'
        : '') +
      /* Dien phuong thuc thanh toan roi de do, chua ghi so ngay: don
         Pancake ve app truoc khi khach chuyen tien la ca hang ngay. Khong
         co nut nay thi thu ngan buoc phai bam Ghi so mot the, ma ghi so la
         chot doanh thu - hai viec khac han. */
      (chuaCoPt && !tamTinh
        ? '<button class="btn" id="pbLuuPt" style="margin-top:8px;width:100%">' +
          '💾 Lưu phương thức thanh toán</button>'
        : '') +
      '<div style="display:flex;gap:8px;margin-top:8px">' +
      '<button class="btn gh" id="pbSua" style="flex:1;margin:0">✏️ Sửa hoá đơn</button>' +
      (nhap ? '<button class="btn gh" id="pbXoa" style="flex:1;margin:0;color:#b3261e;border-color:#fecaca">🚫 Huỷ bill</button>' : '') +
      '</div>' +
      /* CỬA SANG MÀN CHI TIẾT ĐƠN.

         Anh Việt 01/09/2026: mọi tính năng phải có ở mọi màn. Hoàn tiền,
         chuyển lại tiền dư, hoá đơn thay thế và xuất hoá đơn điện tử tay
         đều nằm ở màn Chi tiết đơn, mà đường duy nhất tới đó là gõ vào ô
         tìm kiếm. Bill đã ghi sổ mà khách trả bánh thì thu ngân đứng ở màn
         này không thấy nút hoàn tiền nào.

         Mở một cửa sang đó thay vì chép bộ nút sang đây: hoàn tiền là
         đường tiền RA, chép làm hai bản là hai bản sẽ lệch nhau, và tiền ra
         thì chỉ được có một cửa (QT-19). */
      '<button class="btn gh" id="pbChiTiet" style="margin-top:8px;width:100%">' +
      '↩️ Hoàn tiền, tiền dư, hoá đơn thay thế</button>';
  }
  /* Ai da lam gi tren to hoa don nay, xem `hdAiLamGi`. Chi hien khi to
     hoa don DA LUU: bill dang soan thi chua co gi de quy trach nhiem. */
  if (d.name && !nhap) html += await hdAiLamGi(d.name);
  /* v550: khoi Kho, ve cho truoc, nap sau. */
  html += tkKhoiChiTiet(d);

  var b = frame('Hoá đơn ' + (maBill || d.name), html, { footer: foot });
  tkNapKhoi(b);
  pbNoiTv(d, function () { go(function () { return scrPosBill(d.name); }, true); });
  if (!suaMo) pbNoiDiem(d, function () { posHomNayTxt = null; go(function () { return scrPosBill(d.name); }, true); });
  var nutLinkXhd = document.getElementById('pbLinkXhd');
  if (nutLinkXhd) nutLinkXhd.onclick = async function () {
    nutLinkXhd.disabled = true;
    var ketQuaLink = document.getElementById('pbLinkXhdKetQua');
    ketQuaLink.textContent = 'Đang tạo link cho bill này...';
    try {
      var lk = await api('vagabond.ban_hang.pos_link_xhd', { name: d.name, tao_moi: 1 });
      ketQuaLink.innerHTML = '<div style="margin:10px 0">Gửi riêng link này cho khách của bill ' + h(maBill || d.name) +
        '. Hạn điền: ' + h(lk.han) + '.</div><input class="tin" readonly id="pbLinkXhdUrl" value="' + h(lk.url) +
        '"><button class="btn gh" id="pbChepLinkXhd" style="min-height:44px">Sao chép link</button>';
      document.getElementById('pbChepLinkXhd').onclick = async function () {
        try { await navigator.clipboard.writeText(lk.url); toast('Đã sao chép link để gửi cho khách.'); }
        catch (loiChep) {
          var oLink = document.getElementById('pbLinkXhdUrl'); oLink.focus(); oLink.select();
          toast('Chạm giữ ô link hoặc nhấn Ctrl+C để sao chép.', 5000);
        }
      };
    } catch (loiLink) {
      ketQuaLink.textContent = (loiLink && loiLink.message) || 'Chưa tạo được link. Anh chị thử lại.';
    } finally { nutLinkXhd.disabled = false; }
  }

  hdGanBind();
  var nCt = document.getElementById('pbChiTiet');
  if (nCt) nCt.onclick = function () { go(function () { return scrDsView(d.name, 1); }); };
  if (!nhap && !d.vgb_huy) tnqKhoi(d.name, (typeof posQuay !== 'undefined' && posQuay && posQuay.ma) || d.vgb_quay || '');

  /* --- THE THANH VIEN CUA KHACH TREN BILL ---
     Anh Viet 01/09/2026 chot: moi man xem lai don deu phai thay thong tin
     khach. Man Sales da co khoi nay tu lau, man quay thi khong, nen cung
     mot to hoa don mo hai duong ra hai ket qua khac nhau.
     Chi DOC, khong sua: gan khach hay bo khach van lam ben man Sales, o
     day chi bay ra de thu ngan biet minh dang cam bill cua ai. */
  (async function pbVeThe() {
    var o = document.getElementById('pbThe');
    if (!o) return;
    var kh = khachTrenDon(d);
    if (!kh.ma) return;
    var the = null;
    try {
      the = await api('vagabond.khach_hang.the_tren_don', {
        khach: kh.ma, tien: Number(d.grand_total) || 0, hoa_don: d.name || ''
      });
    } catch (e) { the = null; }
    if (!the || !the.co) return;
    var oo = document.getElementById('pbThe');
    if (!oo) return; /* thu ngan da roi man trong luc cho */
    var anh = the.anh_hang
      ? '<img src="' + h(the.anh_hang) + '" alt="" style="width:44px;height:44px;flex:none;border-radius:10px;object-fit:cover">'
      : '<div style="width:44px;height:44px;flex:none;border-radius:10px;background:#f1f5f9"></div>';
    oo.innerHTML = '<div class="card" style="padding:11px 14px;margin-top:10px">' +
      '<div style="font-size:12px;color:#6b7280;margin-bottom:7px"><b>Khách hàng thân thiết</b></div>' +
      '<div style="display:flex;align-items:center;gap:9px">' + anh +
      '<div style="flex:1;min-width:0"><b style="font-size:14px">' + h(the.ten || kh.ma) + '</b>' +
      '<div style="font-size:11.5px;color:#6b7280">mã ' + h(kh.ma) +
      (the.ten_hang ? ' · hạng ' + h(the.ten_hang) : '') +
      (the.giam_gia ? ' · <b style="color:#b45309">ưu đãi giảm ' + the.giam_gia + '%</b>' : '') +
      '</div></div></div>' +
      '<div style="font-size:12.5px;color:#475467;margin-top:7px;line-height:1.65">' +
      'Điểm hiện có <b>' + money(the.diem_hien_tai) + '</b>' +
      (the.da_tich
        ? ' · đơn này <b style="color:#067a5f">đã cộng ' + money(the.diem_don_nay) + '</b>'
        : (the.diem_don_nay ? ' · đơn này sẽ cộng <b>' + money(the.diem_don_nay) + '</b> khi ghi sổ' : '')) +
      '</div></div>';
  })();

  /* Don Pancake da co tai khoan ao rieng cua no, xem doan mo ta ben
     `dsvVeQr` trong 08-doanh-so-sales.js. Ve them mot ma QR nua o day la
     bay ra mot so tai khoan khac va mot noi dung khac: sales tuong khach
     chua tra, con khach lo quet thi mat duong doi soat tu dong cua don. */
  function pbTuPancake() {
    return String(d.custom_nguon || '') === 'Pancake'
      && String(d.custom_pancake_display_id || '').trim() !== '';
  }
  /* ----- bill đang chờ thu lên màn hình khách, cùng những con số thu ngân đang thấy -----
     Tiền đã về của bill giữ RIÊNG ở đây rồi mượn chỗ của ba biến posSepay* đúng lúc vẽ: ba biến đó
     là của giỏ hàng đang dở ở màn Tính tiền, ghi đè là lúc quay lại giỏ báo nhầm ĐÃ NHẬN ĐỦ. */
  var maCk = maBill || d.name, daVe = { nhan: 0, goi_y: 0, nhieu: null }, anhMonBill = cfdAnhMon(d.items);
  function voiTienBill(viec) {
    var cu = [posSepayMa, posSepayNhan, posSepayGoiY, posSepayNhieu];
    posSepayMa = maCk; posSepayNhan = daVe.nhan; posSepayGoiY = daVe.goi_y; posSepayNhieu = daVe.nhieu;
    try { return viec(); } finally { posSepayMa = cu[0]; posSepayNhan = cu[1]; posSepayGoiY = cu[2]; posSepayNhieu = cu[3]; }
  }
  function conChoThu() { var o = document.getElementById('cfdBill'); return cfdCho && !!o && o.getAttribute('data-luot') === luotMan; }
  function dayManKhach() {
    if (!conChoThu()) return;
    /* Đơn Pancake có mã QR riêng nên không bày mã khác. Mã điểm đưa đúng như khối QR của thu ngân. */
    voiTienBill(function () {
      cfdDayBill({ ma: maCk, pt: PB_PT, mon: mon, anh: anhMonBill, quay: { ma: d.vgb_quay || '', ten: (posDiemTheoQuay(d.vgb_quay) || {}).ten || '' },
        phaiThu: phaiThu, nguon: d.custom_nguon || '', khongQr: pbTuPancake(), giamVi: giamRieng > 0 ? 'ưu đãi' : '' });
    });
  }
  function hoiTienBill() {
    pbPollTat();
    if (!conChoThu() || !posLaCk(PB_PT) || pbTuPancake() || !(phaiThu > 0) || daVe.nhan >= phaiThu - 1) return;
    var dangHoi = false, nhip = pbPollId = setInterval(async function () {
      /* Chỉ tắt nhịp của chính mình: nhịp đang chạy có thể đã là của lần dựng màn sau. */
      if (!conChoThu()) { clearInterval(nhip); if (pbPollId === nhip) pbPollId = null; return; }
      if (dangHoi) return;
      dangHoi = true;
      try {
        var kq = await api('vagabond.ban_hang.pos_kiem_sepay', { noi_dung: maCk, tien: phaiThu });
        if (kq && conChoThu()) {
          var moi = { nhan: Math.max(daVe.nhan, flt0(kq.nhan)), goi_y: parseInt(kq.goi_y, 10) || 0, nhieu: kq.nhieu_ma ? flt0(kq.nhan_chung) : null };
          if (JSON.stringify(moi) !== JSON.stringify(daVe)) { daVe = moi; veQrThuNgan(); dayManKhach(); }
          if (kq.du) { clearInterval(nhip); if (pbPollId === nhip) pbPollId = null; if (typeof tienBao === 'function') tienBao(kq.nhan, 'ck:' + maCk); }
        }
      } catch (e) { }
      dangHoi = false;
    }, 5000);
  }
  function veQr() { veQrThuNgan(); dayManKhach(); hoiTienBill(); }
  function veQrThuNgan() {
    var o = document.getElementById('pbQr');
    if (!o) return;
    if (!posLaCk(PB_PT)) { o.innerHTML = ''; return; }
    if (pbTuPancake()) {
      o.innerHTML = '<div style="border:1.5px solid #bae6fd;background:#f0f9ff;border-radius:10px;' +
        'padding:12px 13px;font-size:13px;color:#075985;line-height:1.6">' +
        '<b>Mã QR của đơn này gửi từ màn Đơn hàng Madeleine</b><br>Nội dung chuyển khoản mang mã đơn ' + h(String(d.custom_pancake_display_id || '')) +
        ', tiền về là tự khớp. Không gửi khách mã QR khác.' +
        '</div>';
      return;
    }
    var veKhoi = function () { return posKhoiQr(posNoiDungCk(maBill || d.name, d.vgb_quay, d.custom_nguon || '', PB_PT), phaiThu, d.custom_nguon || '', d.vgb_quay, PB_PT); };
    o.innerHTML = cfdCho ? voiTienBill(veKhoi) : veKhoi();
    /* Nut "Do tien chuyen khoan" nam san trong khoi QR. O day bill DA LUU
       nen truyen ten hoa don vao: thu ngan chon duoc khoan nao la cua bill
       nay, va may ghi so tham chieu ngan hang vao hoa don. */
    var nDo = o.querySelector('[data-dotien]');
    if (nDo) nDo.onclick = function () {
      posSheetDoTien(phaiThu, d.name, function () { posHomNayTxt = null; go(scrPosDs, true); });
    };
  }
  var ptw = document.getElementById('pbPt');
  if (ptw) ptw.querySelectorAll('.ptc').forEach(function (c) {
    c.onclick = function () {
      PB_PT = c.getAttribute('data-pt');
      PB_DOI_PT = 1;
      if (posSua) { posSua.pt = PB_PT; posSua.doiPt = 1; }
      ptw.querySelectorAll('.ptc').forEach(function (x) {
        var on = x.getAttribute('data-pt') === PB_PT;
        x.style.border = '1.5px solid ' + (on ? '#0d9488' : '#e5e7eb');
        x.style.background = on ? '#ccfbf1' : '#fff';
        x.style.color = on ? '#0f766e' : '#374151';
      });
      var mo = document.getElementById('pbMtc');
      if (mo && posLaCk(PB_PT) && !mo.value.trim()) mo.value = maBill || '';
      var ot = document.getElementById('pbTang');
      if (ot) ot.style.display = (PB_PT === 'Hàng tặng') ? 'block' : 'none';
      pbAnNutTang();
      veQr();
    };
  });
  /* v607: chon Hang tang thi chi con MOT nut luu, nam trong khoi Hang tang.
     Nut "Luu phuong thuc thanh toan" va nut Chot an di, vi chung luu
     phuong thuc ma khong luu ly do (ca #95631). */
  var pbTangDaGan = false;
  function pbAnNutTang() {
    /* So du tra truoc cung vay: khoi rieng co nut ap so du, can chon
       khach va xem so du truoc, nut luu chung khong lam duoc viec do. */
    var la = PB_PT === 'Hàng tặng' || PB_PT === 'Số dư trả trước';
    /* Khoi Hang tang chi nap danh sach ly do khi THUC SU chon Hang tang. */
    if (PB_PT === 'Hàng tặng' && !pbTangDaGan && document.getElementById('pbTgForm')) {
      pbTangDaGan = true;
      tangGan('pb', d, function () { return docO('pbGhiChu'); }, function () { pbXongKhoiRieng(d.name); });
    }
    ['pbLuuPt', 'pbChot'].forEach(function (id) {
      var n = document.getElementById(id);
      if (n) n.style.display = la ? 'none' : '';
    });
    var os = document.getElementById('pbSoDu');
    if (os) {
      os.style.display = PB_PT === 'Số dư trả trước' ? 'block' : 'none';
      if (PB_PT === 'Số dư trả trước') sdtKhoiDon('pb', d, dsPt.map(function (p) { return p.v; }), function () { pbXongKhoiRieng(d.name); });
    }
  }
  pbAnNutTang();
  veQr();
  if (cfdCho) {
    cfdGan();
    /* Dòng bill không phải lúc nào cũng mang ảnh: thiếu thì hỏi một lượt rồi đẩy lại. */
    var thieuAnh = mon.map(function (m) { return m.item_code; }).filter(function (ma) { return ma && !anhMonBill[ma]; });
    if (thieuAnh.length && cfdCo()) getList('Item', { filters: { name: ['in', thieuAnh] }, fields: ['name', 'image'], limit_page_length: 0 })
      .then(function (ds) { var co = 0; (ds || []).forEach(function (x) { if (x.image) { anhMonBill[x.name] = x.image; co = 1; } }); if (co) dayManKhach(); })
      .catch(function () { });
  }
  /* ----- v628 TH2: khách đã chuyển nhiều hơn số phải thu -----
     Dễ báo 02/11/2026: bill NVH 405.000 phải bớt 115.000 sau khi khách đã
     chuyển đủ 405.000. Bill chưa ghi sổ thì Sửa hoá đơn thêm giảm giá, hoá
     đơn điện tử ra đúng số sau giảm; khối này nói ngay khách thừa bao nhiêu.
     Ghi sổ xong thì có nút Chuyển lại tiền dư (phiếu tiền nộp thừa có sẵn,
     nhóm Zalo Kế toán nhận tin ngay). */
  var pbTien = null;
  function pbPhaiThuHien() {
    if (!suaMo) return Number(d.grand_total) || 0;
    var og = document.getElementById('pbGiam');
    return Math.max(0, tongMon - (og ? posSoTien(og.value) + giamRieng : giam));
  }
  function pbVeThua() {
    var o = document.getElementById('pbThua');
    if (!o) return;
    var nhanTien = pbTien && !pbTien.nhieu_ma ? Number(pbTien.nhan) || 0 : 0;
    var phai = pbPhaiThuHien();
    var thua = Math.round(nhanTien - phai);
    if (!(nhanTien > 0) || thua <= 1) { o.innerHTML = ''; return; }
    var ph = pbTien.phieu_hoan;
    var ghiSo = d.docstatus === 1;
    o.innerHTML = '<div style="margin:0 0 10px;padding:10px 12px;border-radius:10px;background:#fffbeb;border:1px solid #fde68a;font-size:13px;color:#92400e;line-height:1.55">' +
      '<b>Khách đã chuyển ' + money(nhanTien) + ' đ, thừa ' + money(thua) + ' đ</b><br>' +
      (ghiSo
        ? (ph ? 'Đã có phiếu ' + h(ph.name) + ' cho bill này, xem ở màn Hoàn tiền.'
          : 'Bấm Chuyển lại tiền dư để kế toán chuyển trả khách phần thừa. Nhóm Zalo Kế toán nhận tin ngay.')
        : 'Hoá đơn điện tử xuất theo số phải thu ' + money(phai) + ' đ. Ghi sổ xong mở lại bill này, bấm Chuyển lại tiền dư để trả khách phần thừa.') +
      (ghiSo && !ph ? '<button class="btn" id="pbTraDu" style="width:100%;margin:8px 0 0">Chuyển lại tiền dư ' + money(thua) + ' đ</button>' : '') +
      '</div>';
    var nb = document.getElementById('pbTraDu');
    if (nb) nb.onclick = function () { hoanMoFormDu(d); };
  }
  if (!tamTinh && !d.vgb_huy && d.name && (posLaCk(d.vgb_pt_thanh_toan) || posLaCk(PB_PT))) {
    api('vagabond.ban_hang.pos_tien_bill', { name: d.name })
      .then(function (t) { pbTien = t || null; pbVeThua(); })
      .catch(function () { pbTien = null; });
  }
  var ogThua = document.getElementById('pbGiam');
  if (ogThua) ogThua.addEventListener('input', pbVeThua);
  function docO(id) { var o = document.getElementById(id); return o ? o.value : ''; }
  function hutSua() {
    if (!posSua) return;
    posSua.pt = PB_PT;
    posSua.mtc = docO('pbMtc');
    posSua.ghi_chu = docO('pbGhiChu');
    posSua.giam = docO('pbGiam');
    var ob = document.getElementById('pbBan');
    if (ob) posSua.so_ban = ob.value;
    posSua.xh = {
      ten: docO('pbXTen'), mst: docO('pbXMst'), dc: docO('pbXDc'), email: docO('pbXMail')
    };
  }

  /* v1307: nhắc chọn nhầm trước mọi cửa lưu phương thức của màn này. Trả true là lưu tiếp. */
  async function pbNham() {
    if (!PB_PT) return true;
    var nut = function (v) { return Array.prototype.filter.call(ptw ? ptw.querySelectorAll('.ptc') : [], function (b) { return b.getAttribute('data-pt') === v; })[0]; };
    var x = await nhamHoi({ pt: PB_PT, ma: docO('pbMtc'), name: d.name }, function (y) { return !y.nguon && !!nut(y.pt); });
    if (x.k === 'doi') {
      var o = document.getElementById('pbMtc');
      if (o && posLaCk(x.doi.pt)) o.value = '';
      nut(x.doi.pt).click();
      toast('Đã đổi sang ' + x.doi.pt + '. Kiểm lại rồi bấm lưu.', 4000);
    }
    return x.k === 'giu';
  }

  /* ----- chot / ghi so (nghiep vu binh thuong, khong can OTP) ----- */
  async function luuVe(chot) {
    if (!PB_PT) return toast('Chọn phương thức thanh toán trước.');
    busy(true);
    try {
      var kqLuu = await api(chot ? 'vagabond.ban_hang.pos_luu_don' : 'vagabond.ban_hang.pos_chot', { name: d.name, pt: PB_PT, ma_tham_chieu: docO('pbMtc'), ghi_chu: docO('pbGhiChu'), doi_pt: PB_DOI_PT ? 1 : 0 });
      busy(false);
      if (!chot && cfdCho) cfdCamOn((kqLuu && kqLuu.grand_total) || phaiThu, 0);
      toast(chot ? 'Đã lưu đơn nháp ' + d.name : 'Đã chốt hoá đơn ' + d.name);
      posHomNayTxt = null;
      go(scrPosDs, true);
    } catch (e) { busy(false); toast((e && e.message) || 'Lỗi, thử lại.', 4500); }
  }
  var nc = document.getElementById('pbChot');
  if (nc) nc.onclick = async function () {
    if (!await pbNham()) return;
    var ok = await confirmSheet('Chốt hoá đơn ' + money(d.grand_total) + ' đ - ' + (PB_PT || 'chưa chọn'),
      'Khách đã thanh toán xong? Chốt xong hoá đơn thành doanh thu, ghi sổ được ngay.', 'Khách đã trả, chốt hoá đơn');
    if (ok) luuVe(false);
  };
  /* Luu phuong thuc thanh toan MA KHONG ghi so. Di qua dung cua cu
     `pos_chot`, khong mo cua moi cho tien. */
  var nlp = document.getElementById('pbLuuPt');
  if (nlp) nlp.onclick = async function () {
    if (!PB_PT) return toast('Chọn phương thức thanh toán trước.');
    if (!await pbNham()) return;
    busy(true);
    try {
      await api('vagabond.ban_hang.pos_chot', {
        name: d.name, pt: PB_PT, ma_tham_chieu: docO('pbMtc'),
        ghi_chu: docO('pbGhiChu'), doi_pt: PB_DOI_PT ? 1 : 0,
      });
      busy(false);
      toast('Đã lưu phương thức thanh toán: ' + PB_PT);
      posHomNayTxt = null;
      go(function () { return scrPosBill(name); }, true);
    } catch (e) { busy(false); toast((e && e.message) || 'Lỗi, thử lại.', 5000); }
  };
  var ng = document.getElementById('pbLuuDon');
  if (ng) ng.onclick = async function () {
    if (!await pbNham()) return;
    var ok = await confirmSheet('Lưu đơn ' + money(d.grand_total) + ' đ',
      'Máy kiểm thông tin thanh toán rồi lưu nháp để xử lý theo lịch. Hàng tặng cần gửi Giám đốc duyệt trước.', 'Lưu đơn');
    if (ok) luuVe(true);
  };

  /* ----- go dau huy: danh dau nham thi lay lai duoc ----- */
  var ngh = document.getElementById('pbGoHuy');
  if (ngh) ngh.onclick = async function () {
    var ok = await confirmSheet('Gỡ dấu huỷ bill ' + (maBill || d.name) + '?',
      'Bill dùng lại bình thường và tính vào doanh thu trở lại.', 'Gỡ dấu huỷ');
    if (!ok) return;
    busy(true);
    try {
      await api('vagabond.chung_tu.bo_danh_dau_huy', { doctype: 'Sales Invoice', name: d.name });
      busy(false); toast('Đã gỡ dấu huỷ.'); posHomNayTxt = null;
      go(function () { return scrPosBill(name); }, true);
    } catch (e) { busy(false); toast((e && e.message) || 'Không gỡ được', 5000); }
  };

  /* ----- huy bill: KHONG con xoa nua (anh Viet 11/08/2026) -----
     Hom 10/08 quan ly cua hang xoa 37 hoa don quay Tran Cao Van, so hoa
     don dien tu van nam ben co quan thue ma chung tu goc bien mat sach.
     Nay bill huy van nam nguyen trong danh sach, chi doi mau va bi loc ra
     khoi doanh thu - xem lai duoc bat cu luc nao. */
  var nx = document.getElementById('pbXoa');
  if (nx) nx.onclick = async function () {
    /* v628 TH3: bill đã nhận tiền chuyển khoản thì không cho huỷ trơn, hỏi
       cách xử lý tiền trước (Dễ báo 02/11/2026, bill SOL3D4A9). */
    var tienBill = null;
    busy(true);
    try { tienBill = await api('vagabond.ban_hang.pos_tien_bill', { name: d.name }); } catch (eT) { tienBill = null; }
    busy(false);
    if (tienBill && Number(tienBill.nhan) > 0) return posHuyCoTien(d, maBill, monTuDoc(), tienBill);
    var ok = await confirmSheet('Huỷ bill ' + (maBill || d.name) + '?',
      'Bill ' + money(d.grand_total) + ' đ sẽ được đánh dấu đã huỷ và không tính vào doanh thu nữa. ' +
      'Bill vẫn nằm nguyên trong hệ thống để đối chiếu - không ai xoá được chứng từ. ' +
      'Thao tác này cần mã OTP của quản lý và ghi lại tên người huỷ.', 'Huỷ bill', true);
    if (!ok) return;
    var ly_do = await promptSheet('Vì sao huỷ bill ' + (maBill || d.name) + '?', 'Khách đổi ý, bấm nhầm món, trùng bill...');
    if (ly_do === null) return;
    if (!ly_do) return toast('Phải ghi lý do thì sau này còn biết vì sao.', 4000);
    var otp = await posXinPhep('Huỷ bill ' + (maBill || d.name));
    if (otp === null) return;
    busy(true);
    try {
      await api('vagabond.ban_hang.pos_xoa', { name: d.name, otp: otp, ly_do: ly_do });
      busy(false); toast('Đã huỷ bill ' + (maBill || d.name) + '. Bill vẫn còn trong danh sách.', 4000);
      posHomNayTxt = null; go(scrPosDs, true);
    }
    catch (e) { busy(false); toast((e && e.message) || 'Huỷ lỗi', 5000); }
  };

  /* ----- mo che do sua -----
     Muc quyen "duyet" thi xin OTP ngay tu dau nhu truoc gio. Hai muc con
     lai thi mo ra sua da, den luc Luu ma may chu doi ma moi hoi: luc bam
     Sua chua ai biet thu ngan sap THEM mon (duoc phep) hay BOT mon
     (khong duoc). Hoi truoc la bat ho go ma cho ca viec ho duoc lam. */
  var ns = document.getElementById('pbSua');
  if (ns) ns.onclick = async function () {
    var otp = '';
    if (posQuyenBoMon() === 'duyet') {
      otp = await posXinPhep('Sửa hoá đơn ' + (maBill || d.name));
      if (otp === null) return;
    }
    posSua = {
      name: d.name, otp: otp, mon: pbMonCoNhom(monTuDoc(), d.items),
      giam: String(Math.max(0, (Number(d.discount_amount) || 0) - posGiamRieng(d)) || ''), pt: d.vgb_pt_thanh_toan || '',
      mtc: d.vgb_ma_tham_chieu || '', ghi_chu: d.vgb_ghi_chu || '', so_ban: d.vgb_so_ban || '',
      /* O TEN co y bo trong khi ten dang la cau mac dinh, de nguoi sua khong
         phai xoa tay. Nhung truoc 05/09/2026 o DIA CHI van duoc giu nguyen,
         nen luu lai la gui len may chu bo ba (ten rong, ma so thue rong, dia
         chi con) - dung to hop lam ra to HDB-26-09-00514: ten "Ban cho nguoi
         tieu dung", ma so thue rong, ma dia chi lai la tru so Thien Long.
         Bo trong o ten thi bo trong luon dia chi va ma so thue, ba o phai di
         cung nhau. May chu con chan them mot lan trong `pos_sua_don`. */
      xh: (function () {
        var tenTh = (d.vgb_xhd_ten && d.vgb_xhd_ten !== 'Bán cho người tiêu dùng') ? d.vgb_xhd_ten : '';
        if (!tenTh && !(d.vgb_xhd_mst || '')) return { ten: '', mst: '', dc: '', email: d.vgb_xhd_email || '' };
        return { ten: tenTh, mst: d.vgb_xhd_mst || '', dc: d.vgb_xhd_dia_chi || '', email: d.vgb_xhd_email || '' };
      })()
    };
    go(function () { return scrPosBill(name); }, true);
  };
  var nhs = document.getElementById('pbHuySua');
  if (nhs) nhs.onclick = function () { posSua = null; go(function () { return scrPosBill(name); }, true); };

  /* ----- sua so luong / xoa mon / them mon ----- */
  b.onclick = async function (e) {
    if (!posSua) return;
    var veSua = function () { go(function () { return scrPosBill(name); }, true); };
    var t = e.target.closest('[data-tach]');
    if (t) { hutSua(); return posTachRoiChon(posSua.mon, +t.getAttribute('data-tach'), veSua, d.vgb_quay); }
    t = e.target.closest('[data-stc]');
    if (t) { hutSua(); if ((await posMoTuyChon(+t.getAttribute('data-stc'), posSua.mon, veSua, d.vgb_quay)) === false) toast('Món này không có tuỳ chọn đá, đường. Dùng Ghi chú món.'); return; }
    t = e.target.closest('[data-sgc]');
    if (t) { hutSua(); return posMoGhiChuMon(+t.getAttribute('data-sgc'), posSua.mon, veSua); }
    t = e.target.closest('[data-scong]');
    if (t) { hutSua(); if (posSua.mon[+t.getAttribute('data-scong')].combo_tien != null) return toast('Xóa bộ này rồi chọn lại combo để đổi số lượng.'); posSua.mon[+t.getAttribute('data-scong')].qty++; return go(function () { return scrPosBill(name); }, true); }
    t = e.target.closest('[data-sbot]');
    if (t) {
      hutSua();
      var i = +t.getAttribute('data-sbot');
      if (posSua.mon[i].combo_tien != null) return toast('Xóa bộ này rồi chọn lại combo để đổi số lượng.');
      if (posSua.mon[i].qty > 1) posSua.mon[i].qty--;
      return go(function () { return scrPosBill(name); }, true);
    }
    t = e.target.closest('[data-sxoa]');
    if (t) {
      hutSua();
      var suaLucBam = posSua, viTri = +t.getAttribute('data-sxoa'), monXoa = posSua.mon[viTri];
      if (monXoa.combo_tien != null) {
        var xacNhan = await confirmSheet('Xóa toàn bộ combo ' + (monXoa.combo_ma_goc || '') + '?',
          'Tất cả món cùng mã combo trên bill sẽ được xóa. Chọn lại combo nếu muốn đổi số bộ.');
        if (!xacNhan || posSua !== suaLucBam) return;
        viTri = posSua.mon.indexOf(monXoa);
        if (viTri < 0) return;
      }
      posSua.mon = posBoMonSua(posSua.mon, viTri);
      return go(function () { return scrPosBill(name); }, true);
    }
  };
  var ntm = document.getElementById('pbThemMon');
  if (ntm) ntm.onclick = async function () {
    hutSua();
    if (!dsItemsCache) {
      busy(true);
      try {
        await posTaiMon();
      } catch (er) { busy(false); return toast('Không tải được danh mục món'); }
      busy(false);
    }
    /* v631: bill ở điểm có giá riêng (NVH) thêm món theo giá điểm đó; máy chủ tính lại y như vậy. */
    var qBill = posDiemTheoQuay(d.vgb_quay);
    posSheetMon(posDonMon(dsItemsCache.map(function (x) {
      var giaQ = posGiaMon(x, qBill);
      return { value: x.name, label: x.item_name, icon: '🎂', img: x.image || '', gia: giaQ, nhom: x.item_group || '', phu: (giaQ ? money(giaQ) + ' đ' : 'chưa có giá') + ' · ' + x.name, tim: x.name + ' ' + (x.ma_vach || '') };
    }), new Date().getMonth() + 1), function (o) {
      /* Phi giao: hoi SO TIEN, mot dong qty 1 (Loan Anh 18/09/2026). Co san
         thi cong them tien vao dong do. May chu gom lai lan nua (phi_giao.gom). */
      if (posLaPhiGiao(o.value)) {
        /* Codex PR #347: hop thoai dien san so hien co va THAY, khong cong don
           (sua 4.000 thanh 5.000 ma ra 9.000 la sai). */
        hoiSo('Phí giao thu của khách', 'Số tiền phí giao (đ), không phải số lượng', posPhiGiaoHienCo(posSua.mon)).then(function (n) {
          if (n === null) return;
          var c = -1;
          posSua.mon.forEach(function (m, k) { if (posLaPhiGiao(m.item_code)) c = k; });
          if (c >= 0) { if (n) { posSua.mon[c].rate = n; posSua.mon[c].qty = 1; } else posSua.mon.splice(c, 1); }
          else if (n) posSua.mon.push({ item_code: POS_MA_PHI_GIAO, ten: o.label, qty: 1, rate: n, nhom: o.nhom, tc: [], gc: '' });
          go(function () { return scrPosBill(name); }, true);
        });
        return 0;
      }
      if (!o.gia) { toast('Món ' + o.label + ' chưa có giá bán trong danh mục.', 4000); return 0; }
      var vt = posDongCong(posSua.mon, o.value);
      if (vt >= 0) { posSua.mon[vt].qty += 1; return posSlMon(posSua.mon, o.value); }
      posSua.mon.push({ item_code: o.value, ten: o.label, qty: 1, rate: o.gia, nhom: o.nhom, tc: [], gc: '' });
      return posSlMon(posSua.mon, o.value);
    }, function () { go(function () { return scrPosBill(name); }, true); }, function (ma) {
      return posSlMon(posSua ? posSua.mon : [], ma);
    });
  };

  /* ----- tra MST khi sua ----- */
  var nxt = document.getElementById('pbXTra');
  if (nxt) nxt.onclick = async function () {
    var mst = (docO('pbXMst') || '').replace(/\D/g, '');
    if (mst.length !== 10 && mst.length !== 12 && mst.length !== 13) return toast('Nhập đủ mã số thuế: 10 số công ty, 12 số hộ kinh doanh, 13 số chi nhánh.');
    busy(true);
    try {
      var kq = await api('vagabond.api.tra_mst', { mst: mst });
      busy(false);
      if (kq && kq.ok) {
        if (kq.ten) document.getElementById('pbXTen').value = kq.ten;
        if (kq.dia_chi) document.getElementById('pbXDc').value = kq.dia_chi;
        /* Xem ghi chú cùng đợt ở màn Doanh số: cổng tra cứu có lúc trả về
           tên chỉ có loại hình pháp lý, và máy chủ chặn lúc lưu. Báo ngay
           tại đây để người gõ sửa liền chứ không đợi tới lúc bấm Lưu. */
        if (kq.nghi_thieu) {
          var oT = document.getElementById('pbXTen');
          if (oT) { oT.style.borderColor = '#f59e0b'; oT.focus(); }
          baoTin((kq.canh_bao || 'Hệ thống nghi ngờ tên công ty bị thiếu. Vui lòng kiểm tra lại thông tin!')
            + '\n\nCổng tra cứu chỉ trả về "' + (kq.ten || '')
            + '". Vui lòng xem giấy phép kinh doanh của khách rồi gõ đủ tên.', 'Tên công ty bị thiếu');
        } else toast('Tra được: ' + (kq.ten || ''));
      } else toast('Không tra được mã này, vui lòng điền tay.', 4000);
    } catch (er) { busy(false); toast((er && er.message) || 'Không tra được mã số thuế', 4000); }
  };

  /* ----- luu thay doi ----- */
  var nls = document.getElementById('pbLuuSua');
  if (nls) nls.onclick = async function () {
    hutSua();
    if (nhap && !posSua.mon.length) return toast('Hoá đơn phải còn ít nhất một món.');
    if (nhap && posSua.pt && !await pbNham()) return;
    var goi = {
      name: d.name, otp: posSua.otp,
      ghi_chu: posSua.ghi_chu || '', so_ban: posSua.so_ban || '',
      xhd_ten: posSua.xh.ten || '', xhd_mst: posSua.xh.mst || '',
      xhd_dia_chi: posSua.xh.dc || '', xhd_email: posSua.xh.email || ''
    };
    if (nhap) {
      goi.items = JSON.stringify(posSua.mon.map(function (m) {
        return { item_code: m.item_code, qty: m.qty, rate: m.rate, tuy_chon: (m.tc || []).join(', '), ghi_chu: m.gc || '', combo: m.combo || '', dong_goc: m.dong_goc || '', tach_tu: m.tach_tu || '' };
      }));
      goi.giam_gia = posSoTien(posSua.giam);
      goi.gia_theo_diem = 1;
      if (posSua.pt) { goi.pt = posSua.pt; goi.ma_tham_chieu = posSua.mtc || ''; goi.doi_pt = posSua.doiPt ? 1 : 0; }
    }
    var ok = await confirmSheet('Lưu thay đổi hoá đơn ' + (maBill || d.name) + '?',
      (nhap ? 'Tổng mới: ' + money(Math.max(0, posSua.mon.reduce(function (t, m) { return t + (m.combo_tien != null ? m.combo_tien : m.qty * m.rate); }, 0) - posSoTien(posSua.giam) - giamRieng)) + ' đ.\n' : '') +
      'Máy ghi lại tên người sửa vào lịch sử hoá đơn.', 'Lưu thay đổi');
    if (!ok) return;
    busy(true);
    var kqSua = null;
    try {
      kqSua = await api('vagabond.ban_hang.pos_sua_don', goi);
    } catch (e) {
      busy(false);
      var loi = (e && e.message) || 'Lưu thay đổi lỗi';
      if (await posSuaGiaVuaDoi(e, d.vgb_quay)) return go(function () { return scrPosBill(name); }, true);
      // May chu moi la noi quyet dinh co can OTP hay khong. App khong tu
      // doan: cu gui len, may chu doi ma thi luc do moi hoi quan ly.
      if (loi.indexOf('OTP') < 0) return toast(loi, 5000);
      var otp2 = await posSheetOtp('Sửa hoá đơn ' + (maBill || d.name) + ' - ' + loi);
      if (otp2 === null) return;
      goi.otp = otp2;
      busy(true);
      try { kqSua = await api('vagabond.ban_hang.pos_sua_don', goi); }
      catch (e2) { busy(false); return toast((e2 && e2.message) || 'Lưu thay đổi lỗi', 5000); }
    }
    busy(false);
    posSua = null; posHomNayTxt = null;
    toast('Đã lưu thay đổi hoá đơn ' + (maBill || d.name) + '.' + pbCauTraDiem(kqSua), pbCauTraDiem(kqSua) ? 5500 : undefined);
    go(function () { return scrPosBill(name); }, true);
  };

  var nbu = document.getElementById('pbBoUd');
  if (nbu) nbu.onclick = async function () {
    var ly = await promptSheet('Bỏ ưu đãi khách chọn tại bàn?', 'Lý do (khách đổi ý, nhầm bàn...)');
    if (ly === null) return;
    busy(true);
    try { await api('vagabond.uu_dai_ban.bo_quay', { name: d.name, ly_do: ly }); }
    catch (e) { busy(false); return toast((e && e.message) || 'Chưa bỏ được, thử lại.', 5000); }
    busy(false);
    toast('Đã bỏ ưu đãi, bill về số trước ưu đãi.');
    go(function () { return scrPosBill(name); }, true);
  };

  /* v678: quầy áp khuyến mãi trên bill tạm tính (uu_dai_ban.ap_quay). */
  async function pbApKm(loai, ma) {
    var otp = '';
    for (var lan = 0; lan < 2; lan++) {
      busy(true);
      var r;
      try { r = await api('vagabond.uu_dai_ban.ap_quay', { name: d.name, loai: loai, ma: ma, otp: otp }); }
      catch (e) { busy(false); return toast((e && e.message) || 'Chưa áp được, thử lại.', 5000); }
      busy(false);
      if (r && r.ok) {
        toast('Đã áp ' + (r.ten || ma) + (r.tang ? ', thêm món tặng ' + r.tang : '') + ', giảm ' + money(r.giam) + ' đ.' + pbCauTraDiem(r), pbCauTraDiem(r) ? 5500 : undefined);
        return go(function () { return scrPosBill(name); }, true);
      }
      if (r && r.can_otp && !otp) {
        otp = await promptSheet('Mã OTP của quản lý', ((r.cau || 'Cần quản lý duyệt.') + ' Nhập mã OTP 6 số').trim(), 'ma');
        if (!otp) return;
        continue;
      }
      return toast((r && r.cau) || 'Chưa áp được ưu đãi này.', 5000);
    }
  }
  var nkc = document.getElementById('pbKmCt');
  if (nkc) nkc.onclick = async function () {
    busy(true);
    var r;
    try { r = await api('vagabond.uu_dai_ban.ds_quay', { name: d.name }); }
    catch (e) { busy(false); return toast((e && e.message) || 'Không tải được chương trình.', 5000); }
    busy(false);
    if (!r || !r.ok) return toast((r && r.cau) || 'Không tải được chương trình.', 5000);
    var ds = r.ds || [];
    if (!ds.length) return toast('Chưa có chương trình khuyến mãi nào đang bật cho quầy này.', 4500);
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = '<div class="shb"><div class="shh"><b>Chương trình khuyến mãi</b><div class="x">&times;</div></div>' +
      '<div style="padding:4px 14px calc(env(safe-area-inset-bottom,0px) + 14px);max-height:74vh;overflow:auto">' +
      '<div style="font-size:13px;color:#6b7280;padding:6px 0 4px">Bấm một chương trình để áp lên bill này. Số giảm tính theo món đang có.</div>' +
      ds.map(pbDongKm).join('') + '</div></div>';
    document.body.appendChild(ov);
    ov.onclick = function (e) { if (e.target === ov || e.target.classList.contains('x')) ov.remove(); };
    ov.querySelectorAll('[data-kmq]').forEach(function (o) {
      o.onclick = function () {
        var x = ds.filter(function (y) { return y.ma === o.getAttribute('data-kmq'); })[0] || {};
        if (!x.dung_duoc) return toast(x.ly_do || 'Chương trình không áp được lúc này.', 4500);
        ov.remove();
        pbApKm('ctkm', x.ma);
      };
    });
  };
  var nkm = document.getElementById('pbKmMa');
  if (nkm) nkm.onclick = async function () {
    var ma = await promptSheet('Mã ưu đãi của khách', 'Khách đọc mã, gõ vào đây. Ví dụ K7M2QP');
    if (!ma) return;
    pbApKm('ma', ma.trim().toUpperCase());
  };

  /* ----- in ----- */
  function pbBillObj() {
    return {
      name: d.name, bill: maBill, tam_tinh: tamTinh ? 1 : 0, so_ban: soBan, quay: d.vgb_quay || '', nguon: d.custom_nguon || '',
      huy: d.vgb_huy ? 1 : 0, huy_ly_do: d.vgb_huy_ly_do || '',
      mon: pbMonCoNhom(monTuDoc(), d.items),
      tong: (d.items || []).reduce(function (t, m) { return t + (m.amount || 0); }, 0),
      giam: d.discount_amount || 0, thu: d.grand_total,
      /* v680: in lại cũng có dòng khuyến mãi và mã GD- như lúc in lúc chốt. */
      kmAp: posKmTuBill(d), mtc: d.vgb_ma_tham_chieu || '',
      pt: d.vgb_pt_thanh_toan || '', ghi_chu: d.vgb_ghi_chu || '', ten: ''
    };
  }
  var ni = document.getElementById('pbIn');
  if (ni) ni.onclick = function () {
    posInBill(pbBillObj());
    go(scrPosDs, true);
  };
  pbChipPhieu(d.name);
  var nPm = document.getElementById('pbPhieuMon');
  if (nPm) nPm.onclick = function () { posPhieuMonMoi(pbBillObj()); };
  var nTem = document.getElementById('pbTemLy');
  /* Tem giữ món không kèm nhóm như trước: có nhóm thì tem kem in thêm đường, đá. */
  if (nTem) nTem.onclick = function () { var o = pbBillObj(); o.mon = monTuDoc(); posInTemLy(o); };
}


/* ---------- Ma OTP quan ly (anh Viet 09/08/2026) ----------
   Hoa don quay la tien that da thu cua khach. Nhan vien muon sua hay xoa
   thi phai xin ma 6 so cua quan ly ca - vua chan gian lan, vua khong phai
   dua tai khoan sep cho nhan vien muon. Ma tu doi 10 phut mot lan. */
var otpDem = null;
async function scrOtp() {
  frame('Mã OTP quản lý', '<div class="emp"><div class="e1">⏳</div><div>Đang lấy mã...</div></div>');
  var conMan = vgbManNay(scrOtp);
  var k;
  try { k = await api('vagabond.ban_hang.otp_hien_tai'); }
  catch (e) {
    if (!conMan()) return;
    frame('Mã OTP quản lý', '<div class="card" style="padding:22px 18px;text-align:center">' +
      '<div style="font-size:40px">🔒</div>' +
      '<div style="font-size:15px;font-weight:700;margin-top:8px">Chỉ quản lý được cấp mã</div>' +
      '<div style="font-size:13.5px;color:#6b7280;margin-top:8px;line-height:1.6">' + h((e && e.message) || '') + '</div></div>');
    return;
  }
  if (!conMan()) return;
  var html = '<div class="card" style="padding:20px 18px;text-align:center">' +
    '<div style="font-size:12.5px;color:#6b7280;font-weight:600;letter-spacing:.06em">MÃ ĐANG CÓ HIỆU LỰC</div>' +
    '<div id="otpMa" style="font-size:46px;font-weight:800;letter-spacing:.16em;color:#0f766e;margin:8px 0 2px;font-variant-numeric:tabular-nums">' + h(k.ma) + '</div>' +
    '<div id="otpDem" style="font-size:13px;color:#b45309;font-weight:600"></div>' +
    '<div style="font-size:13px;color:#6b7280;margin-top:14px;line-height:1.7">Đọc mã này cho nhân viên khi họ cần sửa hoặc xoá hoá đơn. ' +
    'Mã tự đổi ' + (k.phut || 10) + ' phút một lần, mã cũ hết hiệu lực ngay.</div></div>';
  html += '<div class="card" style="padding:14px;font-size:13px;color:#5b6472;line-height:1.7">' +
    '<b>Trước khi đọc mã, hỏi nhân viên ba câu:</b><br>' +
    '1. Sửa hoá đơn nào, mã bao nhiêu?<br>' +
    '2. Sửa cái gì, vì sao phải sửa?<br>' +
    '3. Khách đã trả tiền chưa, tiền chênh xử lý thế nào?<br>' +
    '<span style="color:#98a2b3">Mỗi lần sửa hoặc xoá máy đều ghi lại tên người thao tác vào hoá đơn.</span></div>';
  if (!conMan()) return;
  frame('Mã OTP quản lý', html, { footer: '<button class="btn" id="otpMoi">🔄 Lấy mã mới nhất</button>' });
  document.getElementById('otpMoi').onclick = function () { go(scrOtp, true); };
  if (otpDem) clearInterval(otpDem);
  var con = k.con_lai || 0;
  var ve = function () {
    var o = document.getElementById('otpDem');
    if (!o) { clearInterval(otpDem); return; }
    if (con <= 0) { o.textContent = 'Mã đã đổi - bấm Lấy mã mới nhất'; o.style.color = '#b3261e'; clearInterval(otpDem); return; }
    o.textContent = 'Còn hiệu lực ' + Math.floor(con / 60) + ' phút ' + (con % 60) + ' giây';
    con--;
  };
  ve();
  otpDem = setInterval(ve, 1000);
}

/* Sheet nhap ma: tra ve chuoi ma, hoac null neu bo qua. */
function posSheetOtp(viec) {
  return new Promise(function (xong) {
    var ov = document.createElement('div'); ov.className = 'sh';
    ov.innerHTML = '<div class="shb" style="padding:20px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:18px;font-weight:800">🔐 Cần mã OTP quản lý</div>' +
      '<div style="font-size:13.5px;color:#6b7280;margin-top:6px;line-height:1.6">' + h(viec || 'Thao tác này') +
      ' phải được quản lý duyệt. Gọi quản lý ca xin mã 6 số rồi nhập vào đây.</div>' +
      '<input class="tin" id="otpNhap" data-khong-ngan="mã xác nhận" inputmode="numeric" maxlength="6" placeholder="- - - - - -" ' +
      'style="margin-top:14px;text-align:center;font-size:30px;letter-spacing:.22em;height:60px;font-weight:800">' +
      '<div style="display:flex;gap:8px;margin-top:14px">' +
      '<button class="btn gh" data-huy style="flex:1;margin:0">Thôi</button>' +
      '<button class="btn" data-ok style="flex:1;margin:0">Xác nhận</button></div></div>';
    document.body.appendChild(ov);
    var o = ov.querySelector('#otpNhap');
    setTimeout(function () { try { o.focus(); } catch (e) { } }, 120);
    ov.onclick = function (e) {
      if (e.target.hasAttribute('data-ok')) {
        var ma = (o.value || '').replace(/\D/g, '');
        if (ma.length !== 6) return toast('Mã OTP gồm 6 số.');
        ov.remove(); return xong(ma);
      }
      if (e.target === ov || e.target.hasAttribute('data-huy')) { ov.remove(); xong(null); }
    };
  });
}

/* Sep thao tac thi may tu biet, khoi nhap ma. Nhan vien thi hien o nhap. */
/* Muc quyen bo mon cua thu ngan, khai o man Cai dat > Quyen tai quay.
   Mac dinh doc la "duyet" (chat nhat) khi chua tai duoc cau hinh - thieu
   mang thi phai nghieng ve phia chat, khong phai phia de. */
function posQuyenBoMon() { return ((CFGBH || {}).quyen_bo_mon) || 'duyet'; }

async function posXinPhep(viec) {
  try { await api('vagabond.ban_hang.otp_hien_tai'); return ''; }
  catch (e) { }
  return await posSheetOtp(viec);
}

/* ---------- Bao quay bar: phieu lam mon + tem ly (anh Viet 09/08/2026) ----------
   Mon nuoc nhan theo ma NU... (NUCF, NUTP, NUIC...) hoac nhom pha che.
   Phieu 80mm (xprinter quay bar) di theo ly thuy tinh ngoi tai quan;
   tem 4cm x 3cm (may in tem) dan ly mang di / giao hang. */
var POS_NHOM_NUOC = ['Trà', 'Cà phê', 'Matcha', 'Cacao', 'Ice Cream - Kem'];
/* Kho giay cua mot loai phieu, khai o Cai dat - May in (anh Viet 12/08/2026).

   Truoc day bon loai phieu deu go cung kho trong ma nguon. Doi mot may in
   khac kho la phai sua ma roi deploy, ma moi lan deploy la mot lan co the
   sai. Nay doc tu cau hinh; chua khai thi roi ve dung kho cu, khong doi
   hanh vi cua ai. */
function inKho(vaiTro) {
  /* Khổ giấy của ĐÚNG điểm bán đang đứng. Bảng chung chỉ còn là lưới đỡ cho
     màn nào chưa biết mình ở điểm nào (anh Việt 24/08/2026). */
  var ma = (typeof posQuay !== 'undefined' && posQuay && posQuay.ma) ? posQuay.ma : '';
  var theoDiem = ((CFGBH || {}).kho_in_diem || {})[ma];
  var b = theoDiem || (CFGBH || {}).kho_in || {};
  var k = b[vaiTro];
  if (k && k.css) return k;
  return vaiTro === 'tem'
    ? { k: 'tem_40x30', css: '40mm 30mm', rong: 40, cao: 30, cuon: 0 }
    : { k: '80mm', css: '80mm auto', rong: 72, cuon: 1 };
}

/* Mau in cua DUNG diem ban dang dung, giong het cach inKho lam.

   Hai ham nay tra loi hai cau khac nhau: inKho la "to giay to bao nhieu",
   inMau la "tren to giay do in nhung gi". Chua khai gi thi ve mac dinh
   BANG DUNG hanh vi cu, khong man hinh nao doi kieu sau khi len ban moi.
   Ban goc cua tung o nam trong vagabond/mau_in_quay.py. */
var IN_MAU_MD = {
  hoa_don: {
    logo: 1, dia_chi: 1, co_chu: 11.5, gop_mon: 0, an_mon_0d: 0,
    le_trai: 3, le_phai: 3, co_qr: 26,
    hien_tuy_chon: 1, qr_xhd: 1, khoi_diem: 1,
    chan_trang: 'Trân trọng cảm ơn Quý khách', web: 'thevagabondpatisserie.com',
    wifi_ten: '', wifi_mk: ''
  },
  phieu_mon: {
    tu_in_kem_bill: 1, co_chu: 14, hien_ban: 1, hien_tuy_chon: 1, hien_gio: 1
  },
  tem: { co_chu: 11, hien_dau: 1, hien_tuy_chon: 1, hien_ghi_chu: 1, hien_chan: 1 }
};

function inMau(vaiTro) {
  var md = IN_MAU_MD[vaiTro] || {};
  var ma = (typeof posQuay !== 'undefined' && posQuay && posQuay.ma) ? posQuay.ma : '';
  var theoDiem = ((CFGBH || {}).mau_in_diem || {})[ma];
  var b = (theoDiem || (CFGBH || {}).mau_in || {})[vaiTro] || {};
  var ra = {};
  for (var k in md) {
    if (!Object.prototype.hasOwnProperty.call(md, k)) continue;
    ra[k] = (b[k] === undefined || b[k] === null) ? md[k] : b[k];
  }
  return ra;
}

/* Gop cac dong cung mot mon lai lam mot.

   Chi gop khi MOI THU deu giong nhau: ten mon, don gia, combo, tuy chon
   pha che va ghi chu rieng. Hai ly tra cung ten ma mot ly it da mot ly
   binh thuong la HAI dong khac nhau - gop lai thi quay bar lam sai.

   Ham THUAN: vao la mang, ra la mang moi, khong cham DOM. */
function posBoMonSua(mon, viTri) {
  var xoa = mon[viTri];
  return mon.filter(function (m, i) {
    return xoa.combo_tien != null
      ? !(m.combo_tien != null && m.combo_ma_goc === xoa.combo_ma_goc)
      : i !== viTri;
  });
}

function posGopDongMon(mon) {
  var ra = [], bang = {};
  (mon || []).forEach(function (m) {
    var khoa = [
      String(m.ten || ''), String(m.rate || 0), String(m.combo || ''), String(m.combo_tien != null),
      ((m.tc || []).join('|')), String(m.gc || '')
    ].join('\u0001');
    if (bang[khoa] === undefined) {
      var c = {};
      for (var k in m) if (Object.prototype.hasOwnProperty.call(m, k)) c[k] = m[k];
      bang[khoa] = ra.length;
      ra.push(c);
      return;
    }
    if (m.combo_tien != null) ra[bang[khoa]].combo_tien += m.combo_tien;
    ra[bang[khoa]].qty = (Number(ra[bang[khoa]].qty) || 0) + (Number(m.qty) || 0);
  });
  return ra;
}

function posLaNuoc(m) {
  if (String((m && m.item_code) || '').toUpperCase().indexOf('NU') === 0) return true;
  /* v638: danh sách nhóm nước MỘT nguồn ở máy chủ (goi_mon_ban.NHOM_NUOC),
     đọc qua cấu hình bán hàng; mảng trên chỉ là lưới đỡ khi chưa tải cấu hình. */
  var ds = ((CFGBH || {}).nhom_nuoc && CFGBH.nhom_nuoc.length) ? CFGBH.nhom_nuoc : POS_NHOM_NUOC;
  return ds.indexOf((m && m.nhom) || '') >= 0;
}
function posCoNuoc(mon) { return (mon || []).some(posLaNuoc); }
function posMonNuoc(mon) { return (mon || []).filter(posLaNuoc); }

/* `wSan` la cua so in da mo san, va `imLang` la dang chay TU DONG kem bill.

   Vi sao phai nhan cua so tu ben ngoai: trinh duyet chi cho mo cua so moi
   NGAY TRONG cu cham cua nguoi dung. In bill xong roi moi mo cua so thu
   hai cho phieu mon la da roi khoi cu cham do, trinh duyet chan popup va
   phieu khong bao gio ra. Nen `posInBill` mo san ca hai cua so tu dau roi
   chuyen xuong day. Duong bam nut tay van khong truyen gi, tu mo nhu cu. */
async function posInPhieuMon(d, wSan, imLang) {
  var nuoc = posMonNuoc(d.mon || []);
  if (!nuoc.length) return imLang ? undefined : toast('Hoá đơn không có món nước nào.');
  /* Phieu lam mon di dung vai CUA NO (v294).

     Ban cu goi thang 'hoa_don' voi ly do "no la giay cuon 80mm nhu bill".
     Ly do do noi ve KHO GIAY, ma kho giay von da doc rieng qua
     inKho('phieu_mon') o duoi. Hau qua: o "May in phieu quay bar" tren man
     Cai dat chua bao gio duoc dung toi, quay bar khong nhan duoc phieu nao.
     Tiem nao chua khai may rieng thi inManhCho tu ro ve may hoa don. */
  var inW = (wSan === undefined || wSan === null)
    ? inMoCuaSoNeuCan('phieu_mon') : wSan;
  if (inW === 'chan') return;
  var M = inMau('phieu_mon');
  var gio = new Date();
  var hs = function (n) { return (n < 10 ? '0' : '') + n; };
  /* v1394: mỗi yêu cầu pha chế một dòng riêng, đọc từ xa được. */
  var rows = nuoc.map(function (m) {
    var tc = !M.hien_tuy_chon ? [] : ((m.tc || []).length ? m.tc : ['100% đường · 100% đá']);
    return '<div class="m"><span class="q">' + money(m.qty) + 'x</span><div class="tm"><div class="t">' + h(m.ten) + '</div>' +
      (m.combo ? '<div class="tc">* ' + h(m.combo) + '</div>' : '') +
      tc.map(function (x) { return '<div class="tc">&gt; ' + h(x) + '</div>'; }).join('') +
      /* Ghi chu rieng cua mon: quay pha che doc ngay tren phieu, khong
         phai hoi lai thu ngan (anh Viet 10/08/2026). */
      (m.gc ? '<div class="tc gm">' + h(m.gc) + '</div>' : '') + '</div></div>';
  });
  var P = await inPhong();
  var K = inKhungBill(P, inKho('phieu_mon').rong, 3, 3, (Number(M.co_chu) || 14) / 14);
  var inToPhieu = ('<html><head><meta charset="utf-8"><title>Phiếu làm món ' + h(d.bill || d.name || '') + '</title><style>' + P +
    '@page{size:' + inKho('phieu_mon').css + ';margin:0}' + K.css +
    /* In thử giấy thật 02/01/2027: 4mm thì dòng ghi chú nằm sát mép cắt, giữ 6mm như phiếu cũ. */
    'body{padding-bottom:6mm}' +
    '.m{display:flex;margin:.6mm 0}.q{flex:none;font-size:' + K.px(51) + ';line-height:.9;margin-right:3mm}.tm{flex:1;min-width:0}' +
    '.t{font-size:' + K.px(26) + ';line-height:1}.tc{font-size:' + K.px(24) + ';line-height:1.05;margin-top:.6mm}' +
    '.gm{border:1px solid #000;padding:.6mm 1mm}' +
    '.np{border:2px solid #000;text-align:center;font-size:' + K.px(28) + ';line-height:1;padding:1mm;margin:1mm 0}' +
    '</style></head><body>' + K.sao +
    '<div class="f"><span class="to">LÀM MÓN</span><span>' + (M.hien_gio ? hs(gio.getHours()) + ':' + hs(gio.getMinutes()) + '<br>' : '') + h(d.bill || d.name || '') + '</span></div>' + K.sao +
    (d.nhan_phieu ? '<div class="np">' + h(d.nhan_phieu).replace(' - ', '<br>') + '</div>' : '') +
    ((d.so_ban && M.hien_ban) ? '<div style="text-align:center;font-size:' + K.px(String(d.so_ban).length > 5 ? 42 : 68) + ';line-height:.95">BÀN ' + h(d.so_ban) + '</div>' + K.gach : '') +
    rows.join(K.gach) + K.gach +
    (d.ghi_chu ? '<div style="font-size:' + K.px(21) + ';line-height:1.05">GHI CHÚ: ' + h(d.ghi_chu) + '</div>' : '') +
    '</body></html>');
  var inKq = await inTo('phieu_mon', 'Phiếu làm món', inToPhieu, inKho('phieu_mon').rong, 900, inW);
  /* Không ra giấy thì báo lỗi lên, để phần món này trở về chưa in. */
  if (inKq === 'chan') throw new Error('Trình duyệt chặn cửa sổ in.');
}

/* Ghi chú của bill trên phiếu GỌI THÊM: bỏ ghi chú của các lượt QR trước, vì đã
   in trên phiếu của chính lượt đó (goi_mon_ban._vao_phieu_tam nối bằng " | "). THUẦN. */
function posGhiChuGoiThem(gc) {
  return String(gc || '').split(' | ').filter(function (x) { return !/^Bàn \S+ gọi qua QR/.test(x.trim()); }).join(' | ');
}

/* Chip dưới tên món trên màn bill (anh Việt 31/12/2026: "đã in phiếu làm món x1, x2 ở
   ngay dưới tên món để dễ nhận biết"). x là số ly đã ra phiếu. THUẦN. */
function pbChipPhieuHtml(daIn, sl) {
  if (!(daIn > 0)) return '';
  daIn = Math.min(daIn, sl);
  var con = sl - daIn;
  return '<span style="display:inline-block;margin-top:3px;border-radius:999px;padding:2px 9px;font-size:13px;font-weight:600;' +
    (con > 0 ? 'background:#fef3c7;color:#92400e' : 'background:#dcfce7;color:#166534') + '">' +
    'Đã in phiếu làm món x' + money(daIn) + (con > 0 ? ', còn x' + money(con) : '') + '</span>';
}

/* Chỗ đặt chip của một dòng đã lưu. Dòng nào có chip do MÁY CHỦ quyết (kem cũng ra
   phiếu mà mã không bắt đầu bằng NU), màn không tự lọc lại. THUẦN. */
function pbOChipPhieu(m, bill) {
  return m.dong_goc ? '<div data-pmdong="' + h(m.dong_goc) + '" data-pmbill="' + h(bill) + '" data-pmsl="' + Number(m.qty || 0) + '"></div>' : '';
}

/* Món đọc từ bill đã lưu, thêm nhóm món để kem cũng được coi là món của quầy bar. THUẦN. */
function pbMonCoNhom(mon, items) {
  mon.forEach(function (m, i) { m.nhom = ((items || [])[i] || {}).item_group || ''; });
  return mon;
}

/* Hỏi máy chủ rồi điền chip vào các dòng món đang hiện. Màn đã sang bill khác thì bỏ
   qua. Hỏi không được thì để trống, không báo: chip chỉ để xem. */
async function pbChipPhieu(name) {
  function o() { return Array.prototype.filter.call(document.querySelectorAll('[data-pmdong]'), function (x) { return x.getAttribute('data-pmbill') === name; }); }
  if (!name || !o().length) return;
  var r;
  try { r = await api('vagabond.phieu_mon.tinh_trang', { name: name }); } catch (e) { return; }
  o().forEach(function (x) {
    x.innerHTML = pbChipPhieuHtml(Number((r || {})[x.getAttribute('data-pmdong')] || 0), Number(x.getAttribute('data-pmsl')));
  });
}

/* v1272 (anh Việt 31/12/2026: "đáng lẽ chỉ in cho mỗi lượt gọi"): MỌI chỗ in phiếu
   làm món của một bill đã lưu đi qua đây. Máy chủ trả phần chưa ra phiếu và ghi là
   đã in; không còn phần nào thì chỗ tự in im lặng, nút bấm tay hỏi rồi mới in lại
   cả bill, tờ giấy ghi rõ IN LẠI. Bill chưa có mã (in thử mẫu) in thẳng. */
async function posPhieuMonMoi(d, wSan, tuDong) {
  if (!d.name) return posInPhieuMon(d, wSan, tuDong);
  /* Mở cửa sổ in ngay trong cú chạm, trước khi hỏi máy chủ. */
  var w = (wSan === undefined || wSan === null) ? inMoCuaSoNeuCan('phieu_mon') : wSan;
  if (w === 'chan') return;
  function dongCuaSo() { if (w && w.close) w.close(); }
  function ban(them) { var o = {}; for (var k in d) o[k] = d[k]; for (var j in them) o[j] = them[j]; return o; }
  var r = null, loi = null;
  try { r = await api('vagabond.phieu_mon.lay', { name: d.name }); } catch (e) { loi = e; }
  if (r && (r.mon || []).length) {
    try {
      await posInPhieuMon(ban(r.da_co
        ? { mon: r.mon, nhan_phieu: 'GỌI THÊM', ghi_chu: posGhiChuGoiThem(d.ghi_chu) } : { mon: r.mon }), w, tuDong);
      pbChipPhieu(d.name);
      return;
    } catch (e2) {
      try { await api('vagabond.phieu_mon.khong_ra', { lo: r.lo }); } catch (e3) { }
      if (tuDong) throw e2;
      return toast('Phiếu làm món chưa ra. ' + ((e2 && e2.message) || '') + ' Bấm In phiếu làm món lần nữa.', 6000);
    }
  }
  dongCuaSo();
  if (tuDong) { if (loi) throw loi; return; }
  if (!loi && !r.huy && !r.da_co) return toast('Hoá đơn không có món nước nào.');
  var ok = loi
    ? await confirmSheet('Chưa kiểm được món nào đã ra phiếu', ((loi && loi.message) || 'Mất kết nối máy chủ.') +
      '\nIn cả bill thì quầy bar phải dò lại món đã ra trước khi pha.', 'In cả bill')
    : await confirmSheet(r.huy ? 'Bill này đã huỷ' : 'Món nước của bill này đã ra phiếu rồi',
      (r.huy ? '' : 'Lần gần nhất lúc ' + r.luc + '. ') + 'Chỉ in lại khi mất giấy hoặc kẹt giấy. Tờ in ra ghi chữ IN LẠI để quầy bar không pha thêm.', 'In lại cả bill');
  if (!ok) return;
  try { await posInPhieuMon(ban({ nhan_phieu: loi ? 'KIỂM MÓN ĐÃ RA TRƯỚC KHI PHA' : 'IN LẠI - KHÔNG PHA THÊM' })); }
  catch (e4) { toast('Phiếu làm món chưa ra. ' + ((e4 && e4.message) || ''), 5000); }
}

/* Ma don cua san food app doc ra tu mot hoa don da luu: uu tien ma tham
   chieu, khong co thi lay nguon don. In DAM tren dau tem de shipper
   GrabFood, ShopeeFood den doc phat la nhan dung tui (anh Viet 10/08/2026). */
function posMaAppCuaBill(d) {
  var dsApp = ((CFGBH || {}).nguon_app) || ['GrabFood', 'ShopeeFood', 'BeFood', 'GreenSM Food'];
  var ng = (d.nguon || d.pt || '').trim();
  if (dsApp.indexOf(ng) < 0) return '';
  var ma = (d.mtc || d.ma || '').trim();
  return ma ? (ng + ' · ' + ma) : ng;
}

/* Tem dan mon: MOI mon deu duoc in tem chu khong rieng mon nuoc (anh Viet
   10/08/2026) - hop entremet cung can tem de khach nhin la biet banh gi.
   Moi don vi mot tem: 3 ly tra ra 3 tem, 2 hop banh ra 2 tem. */
async function posInTemLy(d) {
  var mon = (d.mon || []).filter(function (m) { return (m.ten || '').trim(); });
  if (!mon.length) return toast('Hoá đơn không có món nào để in tem.');
  var ly = [];
  mon.forEach(function (m) {
    var n = Math.max(1, Math.round(m.qty || 1));
    for (var i = 0; i < n; i++) ly.push(m);
  });
  var inW = inMoCuaSoNeuCan('tem');
  if (inW === 'chan') return;
  var M = inMau('tem');
  var maApp = posMaAppCuaBill(d);
  var tem = ly.map(function (m, i) {
    /* Dong giua: tuy chon pha che voi mon nuoc, ghi chu rieng voi moi mon,
       VA ghi chu cua ca bill. Mon banh khong co tuy chon thi de trong chu
       khong in "100% da".

       Ghi chu bill duoc them 19/08/2026 theo De: *"khi in tem thi moi ghi
       chu phai duoc in theo"*. Truoc day o "Ghi chu bill" - goi qua, de
       lanh, giao lau 2 - chi song tren man hinh va tren phieu lam mon,
       khong co cho nao tren tem, nen ban dong goi khong bao gio thay. */
    var giua = [];
    if (m.combo) giua.push('★ ' + m.combo);
    if (M.hien_tuy_chon) {
      if ((m.tc || []).length) giua.push(m.tc.join(', '));
      else if (posLaNuoc(m)) giua.push('100% đường · 100% đá');
    }
    if (M.hien_ghi_chu) {
      if (m.gc) giua.push(m.gc);
      if (d.ghi_chu) giua.push(d.ghi_chu);
    }
    /* MA DON SAN GIAO HANG KHONG BAO GIO BI TAT.

       O "In dong dau tem" chi doi giua tem cua don tai quay va tem tran.
       Con don GrabFood, ShopeeFood thi dong do la thu duy nhat de shipper
       nhan dung tui - tat no di la ban dong goi giao nham hang. Nen o day
       maApp di truoc phep tat, khong di sau. */
    return '<div class="tem">' +
      (maApp
        ? '<div class="app">' + h(maApp) + '</div>'
        : (M.hien_dau ? '<div class="h">THE VAGABOND P&Acirc;TISSERIE</div>' : '')) +
      '<div class="t">' + h(m.ten) + '</div>' +
      '<div class="c">' + h(giua.join(' · ')) + '</div>' +
      (M.hien_chan
        ? '<div class="f"><span>' + h(d.bill || d.name || '') + (d.so_ban ? ' · Bàn ' + h(d.so_ban) : '') + '</span><span>' + (i + 1) + '/' + ly.length + '</span></div>'
        : '') +
      '</div>';
  }).join('');
  /* Tem di ra may in TEM, khong duoc lan sang may in bill. Moi tem la mot
     trang rieng nen day ca cuon xuong QZ mot lan, QZ cat trang theo
     page-break-after cua tung the .tem. */
  await inTo('tem', 'Tem món ' + (d.bill || d.name || ''),
    temKhung('Tem món ' + (d.bill || d.name || ''), tem),
    inKho('tem').rong, 900, inW);
}


/* Khung trang in cua tem, dung chung cho ban in that va ban in thu can tem.

   Hai ban PHAI dung chung mot khung. Neu ban in thu ve mot khung rieng thi
   no chi chung minh duoc rang ban in thu can dung, con ban that thi khong. */
function temKhung(tieuDe, than, vien) {
  var k = inKho('tem');
  var rong = k.rong || 40, cao = k.cao || 30;
  var ngang = Number(k.ngang) || 0, doc = Number(k.doc) || 0;
  var xoay = Number(k.xoay) === 90;
  /* Xoay 90 do thi kho trang doi chieu, con o tem van ve theo chieu cu roi
     quay lai - de mat chu tren tem khong doi. */
  var trang = xoay ? (cao + 'mm ' + rong + 'mm') : (rong + 'mm ' + cao + 'mm');
  return '<html><head><meta charset="utf-8"><title>' + h(tieuDe) + '</title><style>' +
    '@page{size:' + trang + ';margin:0}*{margin:0;padding:0;box-sizing:border-box}' +
    'body{font-family:Arial,sans-serif;color:#000}' +
    /* Dich ngang va dich doc: chinh mot lan tren man Cai dat cho vua giay
       that, khong sua ma nguon. Dung padding chu khong dung transform vi
       transform hay bi driver may in bo qua luc in. */
    '.tem{width:' + rong + 'mm;height:' + cao + 'mm;' +
    'padding:' + (1.5 + doc) + 'mm ' + (2 - ngang) + 'mm ' + (1.5 - doc) + 'mm ' + (2 + ngang) + 'mm;' +
    'page-break-after:always;overflow:hidden;display:flex;flex-direction:column' +
    (vien ? ';outline:.2mm solid #000;outline-offset:-.2mm' : '') +
    (xoay ? ';transform:rotate(90deg);transform-origin:' + (cao / 2) + 'mm ' + (cao / 2) + 'mm' : '') + '}' +
    '.h{font-size:6.5px;text-align:center;letter-spacing:.06em}' +
    '.app{font-size:10px;font-weight:bold;text-align:center;background:#000;color:#fff;padding:.6mm 0;line-height:1.1}' +
    '.t{font-size:' + (Number(inMau('tem').co_chu) || 11) + 'px;font-weight:bold;text-align:center;line-height:1.15;margin-top:.5mm;flex:1;display:flex;align-items:center;justify-content:center}' +
    '.c{font-size:8px;text-align:center;line-height:1.2}' +
    '.f{display:flex;justify-content:space-between;font-size:7.5px;margin-top:.5mm;font-weight:bold}' +
    '</style></head><body>' + than +
    '</body></html>';
}


/* In thu can tem: hai tem co vien bao quanh dung mep giay.

   Nhin mot cai la biet lech bao nhieu: vien in ra khong trung mep giay thi
   do dung khoang ho roi go vao hai o dich ngang va dich doc. Khong phai
   doan, khong phai deploy lai. */
async function posInTemThu() {
  var k = inKho('tem');
  var inW = inMoCuaSoNeuCan('tem');
  if (inW === 'chan') return;
  var mot = '<div class="tem">' +
    '<div class="h">CĂN TEM &middot; ' + (k.rong || 40) + ' x ' + (k.cao || 30) + 'mm</div>' +
    '<div class="t">VIỀN PHẢI TRÙNG MÉP GIẤY</div>' +
    '<div class="c">lệch bao nhiêu mm thì gõ vào ô dịch ngang / dịch dọc</div>' +
    '<div class="f"><span>ngang ' + (Number(k.ngang) || 0) + '</span><span>dọc ' + (Number(k.doc) || 0) + '</span></div>' +
    '</div>';
  await inTo('tem', 'In thử căn tem', temKhung('In thử căn tem', mot + mot, 1),
    inKho('tem').rong, 900, inW);
}


/* ---------------- Huỷ bill đã nhận tiền chuyển khoản (v628 TH3) ----------

   Dễ báo 02/11/2026: Gia Bảo đứng District 1 nhưng bấm nhầm điểm Sales
   Online, khách chuyển 1.130.000 vào bill SOL3D4A9. Bill bị huỷ trơn rồi
   lập lại TCVURLV8 ở D1, tiền vẫn dính bill cũ nên bill mới không đối soát
   được.

   Nay huỷ bill đã nhận tiền phải chọn MỘT trong ba việc:
     lai   chọn nhầm điểm: chép giỏ sang điểm đúng, lưu xong máy tự chuyển
           tiền từ bill cũ sang bill mới
     hoan  khách không mua nữa: mở đúng phiếu Huỷ đơn và hoàn tiền có sẵn
     sau   huỷ, lập lại bill sau: tiền được nhả, bill mới bấm Dò tiền thấy
           khoản này đầu tiên kèm câu giải thích
   Cả ba vẫn cần mã OTP quản lý ca như huỷ bill thường. */
async function posHuyCoTien(d, maBill, mon, tien) {
  var ma = maBill || d.name;
  var diemCu = String(d.vgb_quay || 'SALES').toUpperCase();
  var dsDiem = (((CFGBH || {}).diem) || []).filter(function (q) { return String(q.ma || '').toUpperCase() !== diemCu; });
  var tt = { cach: 'lai', diem: dsDiem.length === 1 ? dsDiem[0].ma : '', ghi: '' };
  var ov = document.createElement('div'); ov.className = 'sh';
  function op(k, tieuDe, giai, them) {
    var on = tt.cach === k;
    return '<div data-cach="' + k + '" style="cursor:pointer;border:1.5px solid ' + (on ? '#0d9488' : '#e5e7eb') + ';background:' + (on ? '#f0fdfa' : '#fff') +
      ';border-radius:12px;padding:11px 13px;margin-bottom:9px;text-align:left">' +
      '<div style="font-weight:700;font-size:15px">' + tieuDe + '</div>' +
      '<div style="font-size:12.5px;color:#6b7280;line-height:1.45;margin-top:2px">' + giai + '</div>' + (on && them ? them : '') + '</div>';
  }
  function ve() {
    var chip = dsDiem.map(function (q) {
      return posChipNut('data-hdiem="' + h(q.ma) + '"', h(q.ten_ngan || q.ten || q.ma), tt.diem === q.ma, false, '#0f766e');
    }).join('');
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:18px;font-weight:800;margin-bottom:8px">Huỷ bill ' + h(ma) + '</div>' +
      '<div style="background:#fef2f2;border:1px solid #fecaca;border-radius:12px;padding:10px 12px;margin-bottom:12px;color:#991b1b;font-size:13.5px;line-height:1.5">' +
      '<b>Bill này đã nhận ' + money(tien.nhan) + ' đ chuyển khoản.</b> Chọn cách xử lý tiền trước khi huỷ.' +
      (tien.nhieu_ma ? ' <b>Khách ghi hai mã trong một lần chuyển, có thể có tiền của hoá đơn khác: đối soát tay trước.</b>' : '') + '</div>' +
      op('lai', 'Chọn nhầm điểm bán: lập lại ở điểm khác',
        'Chọn điểm đúng. Máy chép món sang bill mới ở điểm đó; lưu xong máy tự chuyển ' + money(tien.nhan) + ' đ sang bill mới.',
        '<div style="display:flex;flex-wrap:wrap;gap:7px;margin-top:8px">' + chip + '</div>') +
      op('hoan', 'Khách không mua nữa: huỷ và hoàn tiền', 'Mở phiếu Huỷ đơn và hoàn tiền như hiện nay, kế toán chuyển trả khách.') +
      op('sau', 'Huỷ, lập lại bill sau', 'Khoản tiền được nhả ra. Lập bill mới xong bấm Dò tiền chuyển khoản, khoản này hiện đầu tiên.') +
      (tt.cach !== 'hoan' ? '<textarea class="nt" id="hctGhi" rows="2" placeholder="Ghi thêm (không bắt buộc), ví dụ: khách mua tại D1" style="margin-top:4px">' + h(tt.ghi) + '</textarea>' : '') +
      '<button class="btn dg" data-hct style="margin-top:12px">' + (tt.cach === 'hoan' ? 'Mở phiếu huỷ và hoàn tiền' : 'Tiếp tục (cần mã OTP quản lý ca)') + '</button>' +
      '<button class="btn gh" data-hdong style="margin-top:9px">Đóng</button></div>';
  }
  ve();
  document.body.appendChild(ov);
  ov.onclick = async function (e) {
    var og = ov.querySelector('#hctGhi'); if (og) tt.ghi = og.value;
    if (e.target === ov || e.target.hasAttribute('data-hdong')) return ov.remove();
    var c = e.target.closest('[data-hdiem]');
    if (c) { tt.diem = c.getAttribute('data-hdiem'); tt.cach = 'lai'; return ve(); }
    var k = e.target.closest('[data-cach]');
    if (k && !e.target.closest('[data-hct]')) { tt.cach = k.getAttribute('data-cach'); return ve(); }
    if (!e.target.hasAttribute('data-hct')) return;
    if (tt.cach === 'hoan') { ov.remove(); return hoanMoFormHuy(d); }
    var diem = null;
    if (tt.cach === 'lai') {
      diem = dsDiem.find(function (q) { return q.ma === tt.diem; });
      if (!diem) return toast('Chọn điểm bán đúng trước đã.');
    }
    var ghi = String(tt.ghi || '').trim();
    var lyDo = (tt.cach === 'lai' ? 'Chọn nhầm điểm bán, lập lại ở ' + (diem.ten_ngan || diem.ten || diem.ma)
      : 'Huỷ, lập lại bill sau') + (ghi ? '. ' + ghi : '');
    var otp = await posXinPhep('Huỷ bill ' + ma);
    if (otp === null) return;
    busy(true);
    try { await api('vagabond.ban_hang.pos_xoa', { name: d.name, otp: otp, ly_do: lyDo }); }
    catch (er) { busy(false); return toast((er && er.message) || 'Huỷ lỗi', 5000); }
    busy(false);
    ov.remove();
    posHomNayTxt = null;
    if (tt.cach === 'sau') {
      toast('Đã huỷ bill ' + ma + '. Lập bill mới xong bấm Dò tiền, khoản ' + money(tien.nhan) + ' đ hiện đầu tiên.', 6000);
      return go(scrPosDs, true);
    }
    /* Lập lại ở điểm đúng: đổi điểm, mở bill mới, chép món. Giá theo món
       của bill cũ; khuyến mãi tự áp thì máy tính lại ở điểm mới. */
    posQuay = diem;
    posDon = posMoi();
    /* v678: giữ đúng phương thức chuyển khoản của bill cũ (MB hay Shinhan). */
    posDon.pt = posLaCk(d.vgb_pt_thanh_toan) ? d.vgb_pt_thanh_toan : 'Chuyển khoản';
    posDon.mon = (mon || []).map(function (m) {
      return { item_code: m.item_code, ten: m.ten, qty: m.qty, rate: m.rate, anh: '', nhom: '', tc: m.tc || [], gc: m.gc || '' };
    });
    posDon.giam = d.discount_amount ? String(d.discount_amount) : '';
    posDon.chuyen_tu = { name: d.name, ma: ma, tien: tien.nhan };
    if ((mon || []).some(function (m) { return m.combo; })) toast('Bill cũ có món combo: kiểm lại giỏ và tổng tiền trước khi lưu.', 5000);
    go(scrPosQuay, true);
  };
}

/* ====================================================================
   v808 (#761): CÀ THẺ TẠI QUẦY (POS) CHO BILL CÒN NỢ.
   Máy chủ: vagabond/thu_no_quay.py (đi đúng lõi thu tiền thu_tien.ghi_thu_tien).

   App KHÔNG điều khiển máy thẻ. Thu ngân cà trên máy thẻ rời, CHỈ khi máy in
   bill thành công mới tích ô xác nhận và gõ mã chuẩn chi. Máy báo lỗi, huỷ,
   chưa rõ thì không ghi gì.

   MỘT LƯỢT CÀ MỖI TỜ: "Bắt đầu cà" hỏi máy chủ giữ lượt (bat_dau) TRƯỚC khi màn
   hiện "Cà X trên máy". Tờ đã có lượt đang xử lý (quầy khác, máy khác, tải lại
   trang) thì chỉ thấy lượt đó: ghi tiếp khi máy đã báo thành công, hoặc bỏ khi
   máy báo không thành công, đã huỷ. Không bao giờ có hướng dẫn cà thêm.

   Mất phản hồi khi bấm ghi: mã đã gõ nằm lại trong máy (localStorage, theo
   TỪNG tờ), mở lại bill thì hỏi máy chủ lần đó đã ghi chưa rồi gửi lại với
   CÙNG mã. KHÔNG bao giờ bảo cà lại.
   ==================================================================== */
var TNQ_KHOA = 'vgbThuNoCho:';
function tnqMaCho(si) {
  try { var x = JSON.parse(localStorage.getItem(TNQ_KHOA + si) || 'null'); return x && x.si === si ? x : null; }
  catch (e) { return null; }
}
function tnqDatMa(si, x) {
  try { if (x) localStorage.setItem(TNQ_KHOA + si, JSON.stringify(x)); else localStorage.removeItem(TNQ_KHOA + si); }
  catch (e) { /* máy chặn lưu: vẫn thu được, chỉ mất nhắc kiểm lại */ }
}
function tnqTien(n) { return money(n) + ' đ'; }
function tnqMay(pt) { return String(pt || '').replace(/^Thẻ - /, ''); }
/* Máy chủ từ chối rõ ràng (frappe.throw) thì chắc chắn CHƯA ghi; lỗi mạng, hết
   giờ, máy chủ sập thì CHƯA RÕ. */
function tnqTuChoi(e) { return !!(e && e.exc_type && String(e.exc_type).indexOf('ValidationError') >= 0); }
function tnqChip(attr, chu, chon) { return posChipNut(attr, chu, chon, false, '#0B7C93').replace('line-height:1.2"', 'line-height:1.2;min-height:44px"'); }
var TNQ_SO_DONG = 2;

function tnqDongPos(p) {
  return '<div style="display:flex;justify-content:space-between;gap:8px;font-size:14px;padding:4px 0">' +
    '<span><span style="display:inline-block;background:#dcfce7;color:#166534;border-radius:999px;padding:2px 9px;font-size:13px;font-weight:700">Đã cà thẻ</span> ' +
    h(tnqMay(p.pt)) + ' · mã ' + h(p.ma) + ' · ' + h(String(p.luc || '').slice(11, 16)) + '</span><b style="white-space:nowrap">' + tnqTien(p.so) + '</b></div>';
}
/* Lịch sử cà thẻ: nằm DƯỚI nút, chỉ hiện vài lần gần nhất, phần còn lại mở khi bấm. */
/* v818 (anh Việt 14/12): tờ trong phiếu đòi nợ vẫn cà được. Một dòng ĐẶT DƯỚI nút
   (luật 2b.17), bấm mới mở phần giải thích. */
function tnqPhieuDoi(x) {
  if (!x.phieu_doi || !(x.con_no >= 1000)) return '';
  return '<details id="tnqPhieuDoi" style="margin-top:8px;font-size:14px;color:#1e3a8a">' +
    '<summary style="min-height:44px;display:flex;align-items:center;cursor:pointer">Trong phiếu đòi nợ ' + h(x.phieu_doi) +
    ', còn phải thu ' + tnqTien(x.phieu_con || 0) + ' <u style="margin-left:6px">Xem</u></summary>' +
    '<div style="padding:0 0 6px">Cà xong, máy tự trừ số đã cà vào phiếu và báo kế toán, khách không bị đòi lại. ' +
    'Không cà quá số phiếu còn phải thu: khách có thể đã chuyển khoản một phần theo phiếu.</div></details>';
}
/* Số được cà tối đa: máy chủ tính (nợ của tờ, trừ phần phiếu đã nhận chuyển khoản). */
function tnqToiDa(x) { return (x.toi_da === undefined || x.toi_da === null) ? x.con_no : x.toi_da; }

function tnqLichSu(ds, moHet) {
  if (!ds.length) return '';
  var moi = ds.slice().reverse();
  var hien = moHet ? moi : moi.slice(0, TNQ_SO_DONG);
  return '<div style="border-top:1px solid #eef0f3;margin-top:10px;padding-top:6px">' +
    '<div style="font-size:13px;font-weight:700;color:#4a5061">ĐÃ CÀ THẺ TẠI QUẦY (' + ds.length + ' lần)</div>' +
    hien.map(tnqDongPos).join('') +
    (!moHet && moi.length > TNQ_SO_DONG ? '<button class="btn gh" id="tnqHet" style="margin-top:6px;width:100%;min-height:44px">Xem cả ' + moi.length + ' lần</button>' : '') +
    '</div>';
}

async function tnqKhoi(si, quay, moHet) {
  var o = document.getElementById('pbThuNo');
  if (!o) return;
  var x;
  try { x = await api('vagabond.thu_no_quay.xem_truoc', { si: si, quay: quay || '' }); }
  catch (e) {
    o.innerHTML = '<div class="card" style="padding:12px 14px;margin-top:10px;font-size:14px;color:#991b1b">Chưa đọc được số còn nợ của tờ này: ' +
      h((e && e.message) || 'lỗi mạng') + '. Tải lại màn để thử lại.</div>';
    return;
  }
  var cho = x.cho, maCho = tnqMaCho(si);
  if (!cho && !maCho && !(x.con_no >= 1000) && !(x.da_thu_pos || []).length) { o.innerHTML = ''; return; }
  var khoiCho = '';
  if (cho) {
    khoiCho = '<div style="background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:10px;margin-top:8px;font-size:14px;color:#9a3412">' +
      '<b>Đang cà thẻ: ' + tnqTien(cho.so) + ' trên máy ' + h(tnqMay(cho.pt)) + '</b><br>Quầy ' + h(cho.quay) +
      (cho.nguoi ? ', ' + h(cho.nguoi) : '') + ', lúc ' + h(String(cho.luc || '').slice(11, 16)) + '. ' +
      'KHÔNG cà thêm lần nào cho tờ này. Xem bill máy thẻ rồi chọn đúng kết quả.</div>' +
      (maCho && maCho.phien === cho.phien ? '<button class="btn" id="tnqKiem" style="margin-top:8px;width:100%">🔎 Kiểm tra lại lần ghi mã ' + h(maCho.ma) + '</button>' : '') +
      '<button class="btn" id="tnqGhi" style="margin-top:8px;width:100%">✅ Máy đã báo THÀNH CÔNG: ghi mã</button>' +
      '<button class="btn gh" id="tnqBo" style="margin-top:8px;width:100%">Máy báo KHÔNG thành công hoặc đã huỷ</button>';
  } else if (maCho) {
    /* Lượt đã hết trên máy chủ mà máy này còn mã chưa rõ: hỏi máy chủ cho chắc. */
    khoiCho = '<div style="background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:10px;margin-top:8px;font-size:14px;color:#9a3412">' +
      '<b>Lần ghi mã ' + h(maCho.ma) + ' chưa rõ kết quả.</b> KHÔNG cà thẻ lại. Bấm Kiểm tra lại.</div>' +
      '<button class="btn" id="tnqKiem" style="margin-top:8px;width:100%">🔎 Kiểm tra lại lần ghi mã ' + h(maCho.ma) + '</button>';
  }
  o.innerHTML = '<div class="card" style="padding:12px 14px;margin-top:10px">' +
    '<div style="font-size:14px;font-weight:700;color:#4a5061;margin-bottom:6px">TIỀN CỦA TỜ NÀY</div>' +
    '<div style="display:flex;justify-content:space-between;font-size:14px;padding:3px 0"><span>Tổng hoá đơn</span><b>' + tnqTien(x.tong) + '</b></div>' +
    '<div style="display:flex;justify-content:space-between;font-size:14px;padding:3px 0"><span>Đã thu</span><b>' + tnqTien(x.da_thu) + '</b></div>' +
    '<div style="display:flex;justify-content:space-between;font-size:15px;padding:3px 0"><span>Còn nợ</span><b style="color:' + (x.con_no >= 1000 ? '#b45309' : '#15803d') + '">' + tnqTien(x.con_no) + '</b></div>' +
    khoiCho +
    (!cho && !maCho && x.duoc_thu ? '<button class="btn" id="tnqMo" style="margin-top:8px;width:100%">💳 Cà thẻ tại quầy (POS)</button>' : '') +
    tnqPhieuDoi(x) +
    (!cho && !x.duoc_thu && x.con_no >= 1000 && x.chan ? '<div style="font-size:14px;color:#57534e;margin-top:6px">' + h(x.chan) + '</div>' : '') +
    tnqLichSu(x.da_thu_pos || [], moHet) +
    '</div>';
  var m = document.getElementById('tnqMo');
  if (m) m.onclick = function () { tnqMo(x); };
  var k = document.getElementById('tnqKiem');
  if (k) k.onclick = function () { tnqKiemLai(si, maCho, k); };
  var gh = document.getElementById('tnqGhi');
  if (gh) gh.onclick = function () { tnqMo(x, cho); };
  var bo = document.getElementById('tnqBo');
  if (bo) bo.onclick = function () { tnqBo(x, cho); };
  var het = document.getElementById('tnqHet');
  if (het) het.onclick = function () { tnqKhoi(si, quay, true); };
}

async function tnqKiemLai(si, maCho, nut) {
  if (nut) nut.disabled = true;
  busy(true);
  try {
    var r = await api('vagabond.thu_no_quay.kiem_lan_thu', { si: si, ma: maCho.ma, phien: maCho.phien });
    if (r && r.ma_khac) {
      /* Mã này thuộc phiếu của lần cà KHÁC: lượt này chưa ghi. Không gửi lại mã đó. */
      busy(false); tnqDatMa(si, null);
      toast('Mã ' + maCho.ma + ' đã ghi cho lần cà khác (' + r.ma_khac + '). Lượt này CHƯA ghi; mở lại bill, gõ đúng mã của lần cà này. KHÔNG cà lại.', 9000);
      return scrPosBill(si);
    }
    if (r && r.co) {
      busy(false); tnqDatMa(si, null);
      toast('Lần cà thẻ đã được ghi: ' + tnqTien(r.so) + ' (' + r.pe + ').', 5000);
      return scrPosBill(si);
    }
    if (!r || !r.cho || r.cho.phien !== maCho.phien) {
      /* Chưa có phiếu mà lượt cũng không còn: máy chủ không ghi lần đó. */
      busy(false); tnqDatMa(si, null);
      toast('Lần ghi mã ' + maCho.ma + ' chưa được ghi và lượt cà đó đã kết thúc. Xem lại bill; KHÔNG tự cà lại, hỏi quản lý.', 9000);
      return scrPosBill(si);
    }
    /* Chưa có phiếu, lượt còn giữ: gửi lại xác nhận với CÙNG mã (không cà lại). */
    var kq = await api('vagabond.thu_no_quay.thu', { si: si, phien: maCho.phien, ma: maCho.ma, may_ok: 1 });
    busy(false); tnqDatMa(si, null);
    toast((kq.da_co ? 'Lần cà thẻ đã có sẵn: ' : 'Đã ghi khoản cà thẻ ') + tnqTien(kq.so) + '.', 5000);
    scrPosBill(si);
  } catch (e) {
    busy(false); if (nut) nut.disabled = false;
    if (tnqTuChoi(e)) {
      /* Máy chủ chắc chắn chưa ghi; lượt vẫn giữ trên máy chủ, sửa mã rồi ghi lại. */
      tnqDatMa(si, null);
      toast('Máy chủ không ghi mã ' + maCho.ma + ': ' + ((e && e.message) || '') + ' KHÔNG cà lại; xem lượt cà trên bill.', 9000);
      return scrPosBill(si);
    }
    toast('Vẫn chưa hỏi được máy chủ (mạng). KHÔNG cà lại, thử Kiểm tra lại sau ít phút.', 6000);
  }
}

/* Thu ngân xác nhận máy thẻ báo KHÔNG thành công hoặc đã huỷ: bỏ lượt, không ghi. */
function tnqBo(x, cho) {
  var ly = '', loi = '';
  var hop = document.createElement('div'); hop.className = 'sh';
  function ve() {
    hop.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' +
      '<div style="font-size:17.5px;font-weight:700;margin-bottom:6px">Bỏ lượt cà ' + tnqTien(cho.so) + '</div>' +
      '<div style="font-size:14px;color:#4a5061;margin-bottom:10px">Chỉ bỏ khi bill máy thẻ ghi KHÔNG thành công, hoặc giao dịch đã được huỷ trên máy. ' +
      'Máy đã in THÀNH CÔNG thì quay lại và ghi mã.</div>' +
      '<div style="display:flex;flex-direction:column;gap:8px;margin-bottom:6px">' +
      tnqChip('data-tnqly="khong_thanh_cong"', 'Máy báo KHÔNG thành công', ly === 'khong_thanh_cong') +
      tnqChip('data-tnqly="da_huy"', 'Đã huỷ giao dịch trên máy', ly === 'da_huy') + '</div>' +
      (ly ? '<button class="btn" data-tnqbo="1" style="margin-top:8px">Bỏ lượt, không ghi tiền</button>'
        : '<div style="font-size:14px;color:#57534e;text-align:center;padding:12px 0">Chọn kết quả trên bill máy thẻ</div>') +
      (loi ? '<div style="font-size:14px;color:#991b1b;margin-top:8px">' + h(loi) + '</div>' : '') +
      '<button class="btn gh" data-tnqhuy="1" style="margin-top:9px">Quay lại</button></div>';
  }
  ve();
  document.body.appendChild(hop);
  hop.onclick = async function (e) {
    if (e.target === hop || e.target.closest('[data-tnqhuy]')) return hop.remove();
    var c = e.target.closest('[data-tnqly]');
    if (c) { ly = c.getAttribute('data-tnqly'); loi = ''; return ve(); }
    if (!e.target.closest('[data-tnqbo]')) return;
    busy(true);
    try {
      await api('vagabond.thu_no_quay.bo_cho', { si: x.si, phien: cho.phien, ly_do: ly });
      busy(false); tnqDatMa(x.si, null); hop.remove();
      toast('Đã bỏ lượt cà ' + tnqTien(cho.so) + '. Không ghi tiền.', 5000);
      scrPosBill(x.si);
    } catch (er) { busy(false); loi = (er && er.message) || 'Chưa bỏ được lượt. Thử lại.'; ve(); }
  };
}

/* Sheet hai bước. Bước 1: chọn máy thẻ, số thu; máy chủ GIỮ lượt rồi mới bảo cà.
   Bước 2: chỉ khi máy in bill thành công mới tích và gõ mã. Mở thẳng bước 2 khi
   tờ đã có lượt đang xử lý (`cho`): khi đó KHÔNG bảo cà (lượt có thể đã cà ở
   màn khác hoặc trước lúc mất phản hồi), chỉ bảo xem giao dịch trên máy thẻ.
   Câu "Cà ..." chỉ hiện ngay sau khi máy chủ CẤP lượt mới cho chính màn này. */
function tnqMo(x, cho) {
  var pts = (x.pt || []).filter(function (p) { return !p.chua_khai_tk; });
  var chon = cho ? cho.pt : (pts.length === 1 ? pts[0].ten : ''), so = cho ? cho.so : tnqToiDa(x);
  var buoc = cho ? 2 : 1, moi = false, ok = false, ma = '', loi = '';
  var hop = document.createElement('div'); hop.className = 'sh';
  function ve() {
    var p = (x.pt || []).filter(function (d) { return d.ten === chon; })[0];
    var dau = '<div style="font-size:17.5px;font-weight:700;margin-bottom:4px">Cà thẻ tại quầy (POS)</div>' +
      '<div style="font-size:14px;color:#4a5061;margin-bottom:8px">Bill ' + h(x.si) + (x.ten_khach ? ' · ' + h(x.ten_khach) : '') + '</div>' +
      '<div style="display:flex;justify-content:space-between;font-size:14px"><span>Tổng</span><b>' + tnqTien(x.tong) + '</b></div>' +
      '<div style="display:flex;justify-content:space-between;font-size:14px"><span>Đã thu</span><b>' + tnqTien(x.da_thu) + '</b></div>' +
      '<div style="display:flex;justify-content:space-between;font-size:15px;margin-bottom:8px"><span>Còn nợ</span><b style="color:#b45309">' + tnqTien(x.con_no) + '</b></div>';
    var than;
    if (buoc === 1) {
      than = '<div style="font-size:14px;font-weight:700;margin-bottom:6px">Máy thẻ</div>' +
        '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:6px">' + pts.map(function (d) {
          return tnqChip('data-tnqpt="' + h(d.ten) + '"', h('Máy ' + tnqMay(d.ten)), chon === d.ten);
        }).join('') + '</div>' +
        ((x.pt || []).filter(function (d) { return d.chua_khai_tk; }).map(function (d) {
          return '<div style="font-size:13px;color:#991b1b">' + h(d.ten) + ': chưa khai tài khoản tiền, báo kế toán.</div>';
        }).join('')) +
        '<div style="font-size:14px;font-weight:700;margin:10px 0 6px">Số thu (cà đúng số này)</div>' +
        '<input class="tin" id="tnqSo" data-oso="tien" inputmode="numeric" style="min-height:44px;font-size:18px" value="' + h(String(Math.round(so))) + '">' +
        '<div style="font-size:13px;color:#57534e;margin:4px 0 10px">Thu đủ ' + tnqTien(tnqToiDa(x)) + ' hoặc ít hơn; không cà quá số ' +
        (tnqToiDa(x) < x.con_no - 0.5 ? 'phiếu còn phải thu' : 'còn nợ') + '. Bấm Bắt đầu cà, đợi màn báo rồi mới cà trên máy.</div>' +
        (chon ? '<button class="btn" data-tnqbd="1">Bắt đầu cà ' + tnqTien(so) + '</button>'
          : '<div style="font-size:14px;color:#57534e;text-align:center;padding:12px 0">Chọn máy thẻ ở trên</div>') +
        tnqPhieuDoi(x);
    } else {
      than = (moi
        ? '<div id="tnqHuongDan" style="background:#ecfeff;border:1px solid #a5f3fc;border-radius:10px;padding:10px;font-size:14px;margin-bottom:10px">' +
          'Cà <b>' + tnqTien(so) + '</b> trên <b>máy ' + h(tnqMay(chon)) + '</b>.<br>' +
          'Máy báo lỗi hoặc khách huỷ: bấm "Máy báo KHÔNG thành công", KHÔNG ghi tiền. ' +
          'Không in bill hoặc chưa rõ kết quả: chưa bấm gì, xem lịch sử giao dịch trên máy thẻ.</div>'
        : '<div id="tnqHuongDan" style="background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;padding:10px;font-size:14px;margin-bottom:10px;color:#9a3412">' +
          '<b>Lượt ' + tnqTien(so) + ' trên máy ' + h(tnqMay(chon)) + ' đã mở. KHÔNG cà thêm.</b><br>' +
          'Xem lịch sử giao dịch trên máy thẻ. Có giao dịch THÀNH CÔNG đúng số này thì tích ô và gõ mã. ' +
          'Chưa rõ kết quả thì đóng lại, giữ lượt và hỏi quản lý.</div>') +
        '<label style="display:flex;align-items:center;gap:10px;min-height:44px;font-size:15px;font-weight:700;cursor:pointer">' +
        '<input type="checkbox" id="tnqOk" style="width:24px;height:24px"' + (ok ? ' checked' : '') + '> Máy thẻ báo GIAO DỊCH THÀNH CÔNG</label>' +
        '<div style="font-size:14px;margin:8px 0 6px">' + h((p && p.nhan) || 'Mã chuẩn chi trên bill cà thẻ') + '</div>' +
        '<input class="tin" id="tnqMa" autocomplete="off" style="min-height:44px;font-size:16px;text-transform:uppercase" placeholder="' +
        h(p && p.vd ? 'Ví dụ ' + p.vd : 'Gõ mã in trên bill') + '" value="' + h(ma) + '">' +
        '<div style="height:10px"></div>' +
        '<button class="btn" data-tnqok="1">Ghi đã thu ' + tnqTien(so) + ' bằng thẻ</button>' +
        '<button class="btn gh" data-tnqkhong="1" style="margin-top:9px">Máy báo KHÔNG thành công hoặc đã huỷ</button>';
    }
    hop.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px)">' + dau + than +
      (loi ? '<div style="font-size:14px;color:#991b1b;margin-top:8px">' + h(loi) + '</div>' : '') +
      '<button class="btn gh" data-tnqhuy="1" style="margin-top:9px">' + (buoc === 2 ? 'Đóng, lượt cà vẫn giữ trên bill' : 'Quay lại') + '</button></div>';
    var oSo = hop.querySelector('#tnqSo');
    if (oSo) oSo.oninput = function () { so = +String(oSo.value || '').replace(/[^\d]/g, '') || 0; };
    var oMa = hop.querySelector('#tnqMa');
    if (oMa) oMa.oninput = function () { ma = oMa.value; };
    var oOk = hop.querySelector('#tnqOk');
    if (oOk) oOk.onchange = function () { ok = !!oOk.checked; };
  }
  ve();
  document.body.appendChild(hop);
  hop.onclick = async function (e) {
    if (e.target === hop || e.target.closest('[data-tnqhuy]')) { hop.remove(); return buoc === 2 ? scrPosBill(x.si) : null; }
    var c = e.target.closest('[data-tnqpt]');
    if (c) { chon = c.getAttribute('data-tnqpt'); loi = ''; return ve(); }
    if (e.target.closest('[data-tnqkhong]')) { hop.remove(); return tnqBo(x, cho); }
    if (e.target.closest('[data-tnqbd]')) {
      if (!(so >= 1000) || so > tnqToiDa(x) + 0.5) { loi = 'Số thu phải từ 1.000 đ tới ' + tnqTien(tnqToiDa(x)) + '.'; return ve(); }
      /* Máy chủ GIỮ lượt (khoá tờ, đọc số còn nợ mới nhất) rồi mới bảo cà. Tờ đã
         có lượt khác thì chỉ báo, không có hướng dẫn cà. */
      busy(true);
      var r;
      try { r = await api('vagabond.thu_no_quay.bat_dau', { si: x.si, quay: x.quay, pt: chon, so: so, con_bao: x.con_no }); }
      catch (er) {
        busy(false);
        if (tnqTuChoi(er)) { loi = ((er && er.message) || 'Máy chủ không cho bắt đầu.') + ' CHƯA cà thẻ.'; return ve(); }
        hop.remove();
        toast('Chưa rõ máy chủ đã giữ lượt chưa (mạng). CHƯA cà thẻ; mở lại bill để xem.', 7000);
        return scrPosBill(x.si);
      }
      busy(false);
      if (!r || !r.ok) {
        hop.remove();
        toast('Tờ này đang có lượt cà khác' + (r && r.cho ? ' (' + tnqTien(r.cho.so) + ', quầy ' + r.cho.quay + ')' : '') + '. KHÔNG cà thẻ.', 7000);
        return scrPosBill(x.si);
      }
      cho = r.cho; so = cho.so; chon = cho.pt;
      buoc = 2; moi = true; loi = ''; return ve();
    }
    var nut = e.target.closest('[data-tnqok]');
    if (!nut) return;
    if (!ok) { loi = 'Chỉ ghi khi máy thẻ đã báo giao dịch thành công: tích ô xác nhận.'; return ve(); }
    var maChuan = String(ma || '').replace(/\s+/g, '').toUpperCase();
    if (!maChuan) { loi = 'Gõ mã chuẩn chi in trên bill cà thẻ.'; return ve(); }
    /* Giữ mã TRƯỚC khi gọi: mất phản hồi thì mở lại vẫn biết mà kiểm. */
    tnqDatMa(x.si, { si: x.si, phien: cho.phien, ma: maChuan });
    nut.disabled = true;
    busy(true);
    try {
      var kq = await api('vagabond.thu_no_quay.thu', { si: x.si, phien: cho.phien, ma: maChuan, may_ok: 1 });
      busy(false); tnqDatMa(x.si, null); hop.remove();
      toast((kq.da_co ? 'Lần cà thẻ này đã ghi từ trước: ' : 'Đã ghi khoản cà thẻ ') + tnqTien(kq.so) + '. Còn nợ ' + tnqTien(kq.con_no || 0) + '.' +
        (kq.bao_phieu ? ' ' + kq.bao_phieu : ''), kq.bao_phieu ? 8000 : 5000);
      scrPosBill(x.si);
    } catch (er) {
      busy(false); nut.disabled = false;
      if (tnqTuChoi(er)) {
        /* Chắc chắn chưa ghi; lượt vẫn giữ trên máy chủ: sửa mã rồi ghi lại. */
        tnqDatMa(x.si, null);
        loi = ((er && er.message) || 'Máy chủ không ghi.') + ' KHÔNG cà thẻ lại; xem lượt cà trên bill.';
        return ve();
      }
      hop.remove();
      toast('Chưa rõ kết quả (mạng). KHÔNG cà thẻ lại. Bấm Kiểm tra lại trên bill.', 7000);
      scrPosBill(x.si);
    }
  };
}
