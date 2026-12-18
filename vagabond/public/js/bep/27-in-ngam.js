/* ---------------- In ngam qua QZ Tray (anh Viet giao 21/08/2026)

   Thu ngan bam In bill thi giay ra ngay, khong hop thoai trinh duyet,
   khong canh bao "Untrusted website" cua QZ Tray. Ba tang:

     1. Ky chu ky so - may chu giu khoa rieng, xem vagabond/in_ngam.py.
     2. Render anh raster 203 DPI roi day xuong QZ, thay vi day HTML tho.
        May in nhiet dung font cua may, gap chu Viet co dau la rot dau
        hoac lech le; anh bitmap thi in ra dung y nhu tren man.
     3. Luoi an toan: QZ tat, may in rut day, chua dan chung thu - deu roi
        ve window.print() cu, kem mot toast mo. KHONG bao gio de thu ngan
        dung hinh vi mot cai may in.

   NHIP LA THU QUAN TRONG NHAT O DAY
   ---------------------------------
   window.open() phai goi NGAY trong cu cham cua nguoi dung, cham tre mot
   nhip la trinh duyet chan popup. Nen tuyet doi khong duoc "thu QZ truoc,
   hong thi mo cua so": luc biet hong thi cu cham da nguoi, popup bi chan,
   va thu ngan mat ca hai duong in.

   Vi vay trang thai QZ duoc do TRUOC va nho lai (inNgamDo), con luc bam
   in thi quyet dinh bang trang thai da biet, khong cho doi gi ca. Chua do
   xong thi mac dinh di duong trinh duyet.

   Tien to in = in an. Da kiem va cham ten truoc khi dat (QT-28). */

var IN_QZ = {
  do_roi: 0,        // da do xong chua
  co: 0,            // QZ Tray dang chay va da noi duoc
  may: [],          // ten cac may in tim thay
  tuyen: null,      // manh ten may in hoa don / tem, lay tu may chu
  loi: '',          // ly do khong dung duoc, de hien khi can
  diem: '',         // diem ban da do lan gan nhat, doi diem la phai do lai
  dang_do: null     // Promise cua lan do dang chay, tranh do hai lan
};

var IN_VENDOR = {
  qz: '/assets/vagabond/js/vendor/qz-tray.js',
  h2c: '/assets/vagabond/js/vendor/html2canvas.min.js',
  qr: '/assets/vagabond/js/vendor/qrcode.js'
};

/* MA QR VE TAI MAY, KHONG TAI TU MANG (22/09/2026)

   Bill HDB-26-09-04366 in dong "Quy khach vui long quet ma QR ... de nhap
   thong tin xuat hoa don" ma KHONG co ma QR (De bao, anh Viet chuyen). Anh
   ma luc do tai tu api.qrserver.com: mang ra ngoai cham hay chan la anh
   khong ve kip. Duong in ngam cho khung toi da 6 giay roi chup, duong trinh
   duyet goi in sau 0,9 giay; ca hai deu in chu ma khong co anh.

   Nay ve ma ngay tren may quay bang thu vien qrcode-generator (nam trong
   repo, xem vendor/DOC-DAU-TIEN.md) thanh anh nhung data:, nen to in khong
   con phu thuoc mang ngoai. Tra '' khi khong ve duoc; ben goi phai tu xu,
   KHONG duoc in cau "quet ma QR" khi khong co ma. */
async function inQrAnh(noiDung) {
  var nd = String(noiDung || '');
  if (!nd) return '';
  try {
    if (!(typeof qrcode === 'function' && qrcode.stringToBytes)) await inNapJs(IN_VENDOR.qr);
    var q = qrcode(0, 'M');
    q.addData(nd, 'Byte');
    q.make();
    var n = q.getModuleCount();
    /* Anh vuong khoang 190 diem, moi o nguyen diem cho may in nhiet in net. */
    return q.createDataURL(Math.max(2, Math.floor(190 / (n + 8))), 4);
  } catch (e) {
    return '';
  }
}

/* Nap mot thu vien ngoai mot lan duy nhat. Nap tu chinh site chu khong tu
   CDN: trang /bep la mot ban ghi Web Page nam trong co so du lieu, them
   the script vao do la sua du lieu ngoai git. Xem vendor/DOC-DAU-TIEN.md. */
var inDaNap = {};
function inNapJs(duong) {
  if (inDaNap[duong]) return inDaNap[duong];
  inDaNap[duong] = new Promise(function (ok, hong) {
    var s = document.createElement('script');
    s.src = duong;
    s.onload = function () { ok(1); };
    s.onerror = function () { inDaNap[duong] = null; hong(new Error('Không nạp được ' + duong)); };
    document.head.appendChild(s);
  });
  return inDaNap[duong];
}

/* ---------- Tang 1: noi va ky ---------- */

async function inNoiQz() {
  await inNapJs(IN_VENDOR.qz);
  if (typeof qz === 'undefined') throw new Error('Thư viện QZ Tray không nạp được');
  if (qz.websocket.isActive()) return 1;

  /* Ba cua nay phai khai TRUOC khi noi. QZ hoi chung thu va chu ky ngay
     trong luc bat tay, khai sau la muon. */
  qz.security.setCertificatePromise(function (ok, hong) {
    api('vagabond.in_ngam.chung_thu', {})
      .then(function (r) {
        if (r && r.chung_thu) ok(r.chung_thu);
        else hong(new Error('Chưa dán chứng thư QZ Tray trong Vagabond Settings'));
      })
      .catch(hong);
  });
  qz.security.setSignatureAlgorithm('SHA512');
  qz.security.setSignaturePromise(function (chuoi) {
    return function (ok, hong) {
      api('vagabond.in_ngam.ky', { chuoi: chuoi, thuat_toan: 'SHA512' })
        .then(function (r) { ok((r && r.chu_ky) || ''); })
        .catch(hong);
    };
  });

  await qz.websocket.connect({ retries: 1, delay: 1 });
  return 1;
}

/* Do mot lan luc vao man quay hoac man bep. Goi lai nhieu lan cung chi do
   mot lan, tru khi ep do lai HOAC khi doi diem ban.

   Vi sao phai mang theo diem ban (anh Viet 24/08/2026): *"phan may in nay em
   phai cho set up theo diem ban, click vao diem ban nao thi se do QZ Tray cua
   may diem ban do va co danh sach may in rieng cua tung diem ban, chu khong
   he dung chung"*.

   May chu von da loc duoc theo diem (may_in.tuyen_qz), nhung man hinh chua
   bao gio noi minh dang dung o diem nao, nen moi may nhan ve HOP CHUNG manh
   ten may in cua ca ba diem. Quay Tran Cao Van co the bat trung manh ten cua
   may ben NVHTN va in nham sang do. */
function inNgamDo(ep, diem) {
  diem = String(diem || IN_QZ.diem || '').trim().toUpperCase();
  /* Doi diem la phai do lai: danh sach may in cua diem cu khong con dung. */
  if (IN_QZ.do_roi && diem !== String(IN_QZ.diem || '')) ep = 1;
  if (IN_QZ.dang_do) return IN_QZ.dang_do;
  if (IN_QZ.do_roi && !ep) return Promise.resolve(IN_QZ.co);
  IN_QZ.diem = diem;
  IN_QZ.dang_do = (async function () {
    try {
      var t = await api('vagabond.in_ngam.dinh_tuyen', { diem: diem });
      IN_QZ.tuyen = t;
      if (!t || !t.da_bat) {
        IN_QZ.co = 0; IN_QZ.loi = 'Chưa bật in ngầm (chưa dán chứng thư QZ Tray)';
        return 0;
      }
      await inNoiQz();
      IN_QZ.may = (await qz.printers.find()) || [];
      if (!IN_QZ.may.length) { IN_QZ.co = 0; IN_QZ.loi = 'QZ Tray không thấy máy in nào'; return 0; }
      IN_QZ.co = 1; IN_QZ.loi = '';
      return 1;
    } catch (e) {
      IN_QZ.co = 0;
      IN_QZ.loi = (e && e.message) || 'Không nối được QZ Tray';
      return 0;
    } finally {
      IN_QZ.do_roi = 1;
      IN_QZ.dang_do = null;
    }
  })();
  return IN_QZ.dang_do;
}

/* Manh ten can tim cho mot loai phieu, xep theo do uu tien.

   So may in tren app di TRUOC: quan ly cua hang tu gan duoc ngay tai quay,
   phan theo diem ban, du bon loai phieu. Hai o cu khai tren Desk chi con la
   luoi do cho may nao chua kip gan. */
function inManhCho(vaiTro) {
  var ra = [];
  var t = IN_QZ.tuyen || {};
  var tu_so = (t.tuyen && t.tuyen[vaiTro]) || [];
  for (var i = 0; i < tu_so.length; i++) {
    if (tu_so[i] && ra.indexOf(tu_so[i]) < 0) ra.push(tu_so[i]);
  }
  /* Phieu lam mon chua gan may rieng thi RO VE may hoa don (v294).

     Truoc v294 man bill goi in phieu lam mon voi vai 'hoa_don' thang, ly do
     ghi trong chu thich la "no la giay cuon 80mm nhu bill". Nhung kho giay
     von da doc rieng qua inKho('phieu_mon'), nen viec do chi lam mot chuyen:
     o "May in phieu quay bar" tren man Cai dat khong bao gio duoc dung toi.
     Nay phieu lam mon di dung vai cua no, va tiem nao chua khai may rieng
     thi van ra may hoa don y nhu cu. */
  if (vaiTro === 'phieu_mon') {
    var tu_hd = (t.tuyen && t.tuyen.hoa_don) || [];
    for (var j = 0; j < tu_hd.length; j++) {
      if (tu_hd[j] && ra.indexOf(tu_hd[j]) < 0) ra.push(tu_hd[j]);
    }
  }
  var cu = vaiTro === 'tem' ? t.tem : t.hoa_don;
  if (cu && ra.indexOf(cu) < 0) ra.push(cu);
  return ra;
}

/* Chon may in theo vai tro. Khong tim thay manh ten nao thi tra null de roi
   ve trinh duyet, chu KHONG in bua vao may dau tien: in tem ly ra may in
   hoa don la hong ca cuon giay. */
function inChonMay(vaiTro) {
  var manh = inManhCho(vaiTro);
  for (var i = 0; i < manh.length; i++) {
    var m = String(manh[i]).toLowerCase();
    if (!m) continue;
    var hop = (IN_QZ.may || []).filter(function (t) {
      return String(t).toLowerCase().indexOf(m) >= 0;
    });
    if (hop.length) return hop[0];
  }
  return null;
}

/* ---------- Tang 2: bien HTML thanh anh raster ---------- */

/* 1 mm = 203/25.4 diem o may in 203 DPI. Tra ve so diem anh can rong. */
function inSoDiem(rongMm, dpi) {
  return Math.round((rongMm || 72) * ((dpi || 203) / 25.4));
}

/* Chup ca to HTML thanh anh, bang mot IFRAME an chu khong bang mot the div.

   Vi sao phai la iframe: to bill mang theo CSS cua no, trong do co nhung
   luat quet ca trang nhu `*{margin:0}` va `body{width:72mm}`. Nhet the
   <style> do vao mot the div giua app la CSS do de len CA app - menu xo
   lech, chu bay mat - vi the <style> khong biet gioi han theo the cha.
   Trong iframe thi CSS dong khung o do, va quan trong hon: anh chup ra
   giong HET to ma trinh duyet se in, vi hai duong dung chung mot to.

   Ve do phan giai: don vi mm trong CSS la co dinh, 1mm bang 96/25.4 diem
   CSS. Bill 72mm rong 272 diem CSS. May in 203 DPI can 575 diem. Nen giu
   iframe dung be ngang that roi chup o scale 203/96: chu nho ra sac net
   dung nhu may in ve duoc, khong phong to mot anh mo. */
async function inChupRaster(tepHtml, rongMm, dpi, duongDan, catTheo) {
  await inNapJs(IN_VENDOR.h2c);
  if (typeof html2canvas === 'undefined') throw new Error('html2canvas không nạp được');
  var rongCss = Math.ceil((rongMm || 72) * (96 / 25.4));
  var khung = document.createElement('iframe');
  khung.setAttribute('aria-hidden', 'true');
  khung.setAttribute('style',
    'position:fixed;left:-10000px;top:0;border:0;background:#fff;' +
    'width:' + rongCss + 'px;height:2400px;z-index:-1');
  document.body.appendChild(khung);
  try {
    await new Promise(function (ok, hong) {
      var xong = 0;
      khung.onload = function () { if (!xong) { xong = 1; ok(1); } };
      /* srcdoc giu nguyen goc same-origin nen html2canvas doc duoc ben
         trong. Ban do may chu dung thi tro thang iframe sang dia chi,
         cung same-origin nen doc duoc y het. Kem mot han 6 giay: to bill
         co ma QR tai tu mang, ket mang thi cho mai khong xong ma thu ngan
         thi dang doi giay. */
      if (duongDan) khung.src = duongDan; else khung.srcdoc = tepHtml;
      setTimeout(function () { if (!xong) { xong = 1; ok(0); } }, 6000);
    });
    var tl = khung.contentDocument;
    if (!tl || !tl.body) throw new Error('Không dựng được khung in');
    /* Cho font va anh trong khung ve xong roi hay chup. Thieu nhip nay
       thi bill ra thieu logo hoac thieu ma QR. */
    if (tl.fonts && tl.fonts.ready) { try { await tl.fonts.ready; } catch (e) { /* bo qua */ } }
    await new Promise(function (ok) { setTimeout(ok, 120); });
    var canvas = await html2canvas(tl.body, {
      backgroundColor: '#ffffff',
      scale: (dpi || 203) / 96,
      width: rongCss,
      windowWidth: rongCss,
      height: Math.max(tl.body.scrollHeight, 1),
      logging: false,
      useCORS: true
    });
    if (!catTheo) return canvas.toDataURL('image/png').split(',')[1];
    return inCatTrang(canvas, tl, catTheo, (dpi || 203) / 96);
  } finally {
    document.body.removeChild(khung);
  }
}

/* Cat mot anh dai thanh nhieu trang, moi the khop `catTheo` mot trang.

   VI SAO PHAI CAT (anh Viet 26/08/2026, hai tam anh tem trang)
   ------------------------------------------------------------
   Mot lenh in pixel cua QZ la MOT trang. Truoc day ca xap tem duoc chup
   thanh mot anh cao 40 x 180mm roi day xuong mot lan, va may in tem tu ke
   theo khe cat cua giay die-cut - nghia la anh chay lech dan qua tung khe,
   tem thu ba tro di in de len mep. Nay moi tem la mot anh rieng, may in
   nhan sau lenh cho sau tem, moi lenh vua dung mot con tem.

   Do bang offsetTop / offsetHeight chu khong bang getBoundingClientRect:
   hai o do la HOP BO CUC, khong doi khi the bi xoay. Nhung neu the that su
   co xoay thi cho ve va cho bo cuc lech nhau, nen ben goi phai tu tranh
   truong hop do - xem cho goi trong inGiay. */
function inCatTrang(canvas, tailieu, catTheo, ti_le) {
  var the = tailieu.querySelectorAll(catTheo);
  if (!the || the.length < 2) return [canvas.toDataURL('image/png').split(',')[1]];
  var ra = [];
  for (var i = 0; i < the.length; i++) {
    var tren = Math.round(the[i].offsetTop * ti_le);
    var cao = Math.round(the[i].offsetHeight * ti_le);
    if (cao < 1) continue;
    if (tren + cao > canvas.height) cao = canvas.height - tren;
    if (cao < 1) continue;
    var o = document.createElement('canvas');
    o.width = canvas.width;
    o.height = cao;
    var v = o.getContext('2d');
    v.fillStyle = '#ffffff';
    v.fillRect(0, 0, o.width, o.height);
    v.drawImage(canvas, 0, tren, canvas.width, cao, 0, 0, canvas.width, cao);
    ra.push(o.toDataURL('image/png').split(',')[1]);
  }
  return ra.length ? ra : [canvas.toDataURL('image/png').split(',')[1]];
}

/* ---------- Kho giay va mat do diem, khai dung don vi ----------

   LOI DA LAM RA "MAU GIAY MINI" VA "TEM TRANG" (anh Viet 26/08/2026)
   ------------------------------------------------------------------
   Ban cu khai don vi trang bang MI LI MET kem `density: 203`. Doc mot minh
   thi hai o do
   deu dung, ghep lai thi sai: trong QZ, mat do diem tinh THEO CHINH DON VI
   dang khai. Xem chu thich trong thu vien da nap san,
   vagabond/public/js/vendor/qz-tray.js:

       @param {number} [options.density=0] Pixel density (DPI, DPMM, or
              DPCM depending on [options.units]).
       @param {string} [options.units='in'] Page units, applies to paper
              size, margins, and density.

   Nen `units:'mm'` + `density:203` nghia la 203 diem MOI MI LI MET, gap
   25,4 lan y dinh. Ca to bill 80mm bi nen con hon 3mm - dung cai mau giay
   con con anh Viet chup - va con tem 40 x 30mm bi nen con 1,6 x 1,2mm,
   nhin bang mat thuong la tem trang.

   Nay khai het bang INCH: `density` la DPI dung nghia, con kho giay thi
   doi tu mi li met sang inch ngay tai day. Kho giay ben app van khai bang
   mi li met nhu cu, khong man hinh nao phai doi. */
function inMmSangInch(mm) {
  return (Number(mm) || 0) / 25.4;
}

function inCauHinh(may, rongMm, caoMm, dpi) {
  var d = Number(dpi) || 203;
  return qz.configs.create(may, {
    colorType: 'blackwhite',
    units: 'in',
    density: d,
    margins: 0,
    size: {
      width: inMmSangInch(rongMm),
      /* Giay cuon khong co chieu cao co dinh: de trong cho may tu cat theo
         chieu dai that cua anh. Tem thi phai khai, khong khai thi mot con
         tem cung bi keo dai ra het ca cuon. */
      height: (Number(caoMm) > 0) ? inMmSangInch(caoMm) : null
    },
    scaleContent: false,
    rasterize: true,
    /* Anh da duoc dung o dung so diem cua may in nen khong co phep phong
       to thu nho nao xay ra. Chon nearest-neighbor de neu co lech mot diem
       thi chu van den tuyen, khong bi vien xam. */
    interpolation: 'nearest-neighbor'
  });
}

/* ---------- Tang 3: cua chinh, va luoi an toan ---------- */

/* Chen the script tu in vao to HTML, dung nhu cac man van lam tu truoc.
   Chi duong TRINH DUYET dung the nay; to dem di chup raster thi khong,
   neu khong may quay se mo them mot hop thoai in giua luc in ngam. */
function inThemLenhIn(tepHtml, chamMs) {
  var s = '<' + 'script>window.onload=function(){setTimeout(function(){window.print()},' +
    (chamMs || 900) + ')}<' + '/script>';
  var i = tepHtml.lastIndexOf('</body>');
  return i < 0 ? (tepHtml + s) : (tepHtml.slice(0, i) + s + tepHtml.slice(i));
}

/* Mo cua so in cua trinh duyet nhu tu truoc toi nay. Tach ra thanh ham
   rieng de duong roi ve chi con mot cho, va de goi duoc NGAY trong cu
   cham (xem ghi chu ve nhip o dau tep). */
function inQuaTrinhDuyet(tieuDe, tepHtml, chamMs) {
  var w = window.open('', '_blank');
  if (!w) { toast('Trình duyệt chặn cửa sổ in. Cho phép popup rồi bấm lại.', 4000); return null; }
  w.document.write(inThemLenhIn(tepHtml, chamMs));
  w.document.close();
  return w;
}

/* HAI NHIP CHO MAN GOI VAO - dung nhip nay chu dung tu mo cua so.

   Nhip 1, goi NGAY dau ham in, truoc moi await: `inMoCuaSoNeuCan`. Neu
   in ngam dung duoc thi tra null va khong mo gi ca; neu khong thi mo cua
   so trinh duyet ngay trong cu cham, luc popup con duoc phep.

   Nhip 2, goi cuoi ham sau khi da dung xong to HTML: `inTo`, truyen lai
   cai cua so vua mo o nhip 1.

   Tach hai nhip vi cac man in deu co await o giua (hoi ma QR, hoi ten
   thu ngan). Doi xong moi mo cua so la trinh duyet chan popup - loi nay
   da co that tu truoc, xem ghi chu goc trong posInBill. */
function inSanSang(vaiTro) {
  return (IN_QZ.do_roi && IN_QZ.co && inChonMay(vaiTro)) ? 1 : 0;
}

function inMoCuaSoNeuCan(vaiTro) {
  if (inSanSang(vaiTro)) return null;
  var w = window.open('', '_blank');
  if (!w) toast('Trình duyệt chặn cửa sổ in. Cho phép popup rồi bấm lại.', 4000);
  /* Chua do QZ lan nao thi do ngay bay gio, de lan in sau di duong ngam. */
  if (!IN_QZ.do_roi) inNgamDo();
  return w || 'chan';
}

/* caoEp (v889, tem tài sản): tem có chiều cao riêng khác khổ tem đã khai (cùng cuộn 62mm, cắt
   45, 29 hay 20mm). Để trống thì như cũ: theo khổ tem của điểm bán. */
async function inTo(vaiTro, tieuDe, tepHtml, rongMm, chamMs, w, caoEp) {
  if (w === 'chan') return 'chan';
  if (w) {
    w.document.write(inThemLenhIn(tepHtml, chamMs));
    w.document.close();
    return 'trinh-duyet';
  }
  return await inGiay(vaiTro, tieuDe, tepHtml, rongMm, chamMs, caoEp);
}

/* IN: duong duy nhat moi man goi vao.

     vaiTro   'hoa_don' hoac 'tem' - quyet dinh day sang may in nao
     tieuDe   ten cua so in, chi thay khi in bang trinh duyet
     tepHtml  ca to HTML, KHONG kem the script tu in (ham nay tu chen khi
              di duong trinh duyet)
     rongMm   be ngang giay
     chamMs   cham bao lau roi hay goi window.print, giu dung so cu cua
              tung man vi moi to co luong anh khac nhau

   Tra ve 'qz' neu in ngam duoc, 'trinh-duyet' neu roi ve duong cu.

   Ca hai duong dung CHUNG mot to HTML: in ngam la chup chinh to do thanh
   anh. Nen sua mot dong trong mau bill la ca hai duong doi theo, khong
   bao gio lech nhau. */
async function inGiay(vaiTro, tieuDe, tepHtml, rongMm, chamMs, caoEp) {
  /* Chua do xong QZ thi KHONG cho doi: mo cua so trinh duyet ngay trong
     cu cham nay, roi do QZ trong nen cho lan in sau. */
  if (!IN_QZ.do_roi || !IN_QZ.co) {
    inQuaTrinhDuyet(tieuDe, tepHtml, chamMs);
    if (!IN_QZ.do_roi) inNgamDo();
    return 'trinh-duyet';
  }
  var may = inChonMay(vaiTro);
  if (!may) {
    inQuaTrinhDuyet(tieuDe, tepHtml, chamMs);
    toast('Không tìm thấy máy in ' +
      (vaiTro === 'tem' ? 'tem' : 'hoá đơn') + ', in bằng trình duyệt.', 3500);
    return 'trinh-duyet';
  }
  try {
    var dpi = (IN_QZ.tuyen && IN_QZ.tuyen.dpi) || 203;
    /* Kho giay that cua vai tro nay. Tem co chieu cao co dinh nen moi con
       tem la mot trang; giay cuon thi khong. Xem inCatTrang o tren.

       Tem da XOAY 90 do thi khong cat: luc do cho VE va cho BO CUC cua the
       khong con trung nhau, cat theo bo cuc se cat trung vao giua chu. Kho
       xoay la truong hop hiem, cu in mot dai nhu cu, khong lam hong them. */
    var k = (typeof inKho === 'function') ? inKho(vaiTro) : null;
    var caoMm = Number(caoEp) > 0 ? Number(caoEp) : ((k && !k.cuon && Number(k.cao) > 0) ? Number(k.cao) : 0);
    var xoay = !(Number(caoEp) > 0) && !!(k && Number(k.xoay) === 90);
    var catTheo = (vaiTro === 'tem' && caoMm > 0 && !xoay) ? '.tem' : '';
    var anh = await inChupRaster(tepHtml, rongMm, dpi, null, catTheo);
    var cfg = inCauHinh(may, rongMm, catTheo ? caoMm : 0, dpi);
    var xap = (catTheo ? anh : [anh]).map(function (a) {
      return { type: 'pixel', format: 'image', flavor: 'base64', data: a };
    });
    await qz.print(cfg, xap);
    return 'qz';
  } catch (e) {
    /* Hong giua chung: may in rut day, QZ vua tat, chung thu het han.
       Danh dau phai do lai roi in bang trinh duyet ngay lap tuc. */
    IN_QZ.do_roi = 0;
    IN_QZ.co = 0;
    IN_QZ.loi = (e && e.message) || String(e);
    inQuaTrinhDuyet(tieuDe, tepHtml, chamMs);
    toast('Không tìm thấy QZ Tray, in bằng trình duyệt', 3500);
    return 'trinh-duyet';
  }
}

/* Ban in do MAY CHU dung (printview cua ERPNext), vi du tem HACCP theo lo.

   Khac hai ham tren o cho: to giay khong nam trong tay app, no la mot dia
   chi. Cung same-origin nen van do vao iframe roi chup duoc. Duong roi ve
   la dieu huong chinh cua so da mo sang dia chi do, y het cach cu.

   `w` la cua so da mo o nhip 1, hoac null neu in ngam dung duoc. */
async function inToTuDuongDan(vaiTro, tieuDe, duongDan, rongMm, w) {
  if (w === 'chan') return 'chan';
  if (w) { w.location.href = duongDan; return 'trinh-duyet'; }
  var may = inChonMay(vaiTro);
  if (!may) { window.open(duongDan, '_blank'); return 'trinh-duyet'; }
  try {
    var dpi = (IN_QZ.tuyen && IN_QZ.tuyen.dpi) || 203;
    /* Bo trigger_print di: to nay chi de chup, khong duoc tu bung hop
       thoai in cua trinh duyet ngay giua luc in ngam. */
    var u = duongDan.replace(/[?&]trigger_print=1/, '');
    /* Tem do may chu dung (v561, Codex #421): moi con tem phai la mot trang
       QZ rieng, cat theo the .tem y het inGiay o tren. Truoc day ca xap tem
       duoc chup thanh mot anh dai roi day xuong mot lan, chay lech dan qua
       khe cat cua giay die-cut. Giay cuon va tem xoay thi giu mot dai. */
    var k = (typeof inKho === 'function') ? inKho(vaiTro) : null;
    var caoMm = (k && !k.cuon && Number(k.cao) > 0) ? Number(k.cao) : 0;
    var xoay = !!(k && Number(k.xoay) === 90);
    var catTheo = (vaiTro === 'tem' && caoMm > 0 && !xoay) ? '.tem' : '';
    var anh = await inChupRaster(null, rongMm, dpi, u, catTheo);
    var cfg = inCauHinh(may, rongMm, catTheo ? caoMm : 0, dpi);
    var xap = (catTheo ? anh : [anh]).map(function (a) {
      return { type: 'pixel', format: 'image', flavor: 'base64', data: a };
    });
    await qz.print(cfg, xap);
    return 'qz';
  } catch (e) {
    IN_QZ.do_roi = 0; IN_QZ.co = 0;
    IN_QZ.loi = (e && e.message) || String(e);
    window.open(duongDan, '_blank');
    toast('Không tìm thấy QZ Tray, in bằng trình duyệt', 3500);
    return 'trinh-duyet';
  }
}

/* Man Cai dat co nut nay: bao ro dang in bang duong nao va thay may in
   nao, de khoi phai doan khi quay keu "may khong ra giay". */
async function inNgamTinhTrang(diem) {
  await inNgamDo(1, diem);
  /* Bay ca BON loai phieu chu khong chi hai: tu khi so may in gan duoc ten
     rieng cho tung loai, "phieu mon" va "chot ca" cung co duong di rieng,
     ma neu khong hien ra thi khong ai biet no dang di dau. */
  var theo_vai = {};
  ['hoa_don', 'phieu_mon', 'tem', 'chot_ca'].forEach(function (k) {
    theo_vai[k] = { may: inChonMay(k), manh: inManhCho(k) };
  });
  return {
    co: IN_QZ.co,
    loi: IN_QZ.loi,
    may: IN_QZ.may,
    may_hoa_don: inChonMay('hoa_don'),
    may_tem: inChonMay('tem'),
    theo_vai: theo_vai,
    tuyen: IN_QZ.tuyen
  };
}
