/* ---------- Tinh tien quay: D1 (TCV) va NVHTN (08/08/2026) ----------
   Buoc 1 chon quay, buoc 2 chon NGUON DON cho tung bill: Tai cho, Mang ve,
   hoac app (Grab, Be, GreenSM, Shopee) - dung nguyen tac "vao nguon nao ra
   nguon do" cua SOP. Bill luu bang tao_don_tay thanh Sales Invoice NHAP,
   ra soat va ghi so cuoi ngay tren man Doanh thu Sales. Chuyen khoan thi
   hien VietQR dien san so tien + so phieu. Chua tru kho, chua in bill. */
var posDon = null, posHomNayTxt = null, posQuay = null, posTamDs = null;
var posDsNgay = null; /* ngay dang xem o danh sach hoá đơn; null = hom nay */
var posLocTt = 'tat_ca', posLocNg = '', posLocHd = ''; /* chip loc: tinh trang x nguon-pt x trang thai HDDT */
/* #266: chu tren chip "Hoa don cho xuat cho ngay ...". Cung cau voi may chu
   (hddt_cho_xuat.nhan_chip) va dung chung cho man Sales lan man quay. */
function hddtChoXuatChu(iso) {
  var p = String(iso || '').slice(0, 10).split('-');
  return 'Hoá đơn chờ xuất cho ngày ' + (p.length === 3 ? p[2] + '/' + p[1] + '/' + p[0] : h(iso));
}
function posNgayVn(iso) {
  var d = new Date(iso + 'T00:00:00');
  var thu = ['Chủ nhật', 'Thứ hai', 'Thứ ba', 'Thứ tư', 'Thứ năm', 'Thứ sáu', 'Thứ bảy'][d.getDay()];
  var p = iso.split('-');
  return thu + ', ' + p[2] + '/' + p[1] + '/' + p[0];
}
/* Ma bill sinh ngay luc mo bill, dung lam NOI DUNG CHUYEN KHOAN in trong
   ma QR. Sinh truoc thi khach quet duoc ngay, khoi doi luu bill xong;
   luu bill thi chinh ma nay di vao o ma tham chieu de ke toan doi soat
   dung cai khach da chuyen (giong ma HD tren bill Fabi). */
/* TIEN TO THEO DIEM BAN, anh Viet 31/08/2026:

     "Don o Tran Cao Van se mang ma TCV thay vi VGB, NVHTN thi la NVH, con o
      307/1 Nguyen Van Troi Sales Online thi tien to la SOL."

   Loi ich that: ke toan nhin sao ke ngan hang la biet ngay giao dich thuoc
   diem nao, khong phai mo tung don ra tra. Va noi dung chuyen khoan gon lai
   con dung mot chuoi tam ky tu, khong con khoang trang de app ngan hang nao
   cat bot lam mat phan duoi.

   Bang tien to lay tu MAY CHU (`ma_bill.py` qua CFGBH), khong chep lai o
   day: chep lai la den luc them diem ban thu ba, may chu doc duoc tien to
   moi ma man hinh van sinh VGB.

   Bill cu mang VGB thi giu nguyen mai mai, chi khong sinh moi nua. */
/* Bang tien to da tu may chu ve chua. Chua ve thi khong duoc sinh lai ma,
   khong thi ma dang dung lai bi doi thanh VGB. */
/* Nhan ngan cho dong giam gia tren man hinh khach. Rong la de nguyen chu
   "Giam gia" nhu cu. THUAN theo nghia khong cham DOM. */
function posLyDoGiam() {
  if (!posDon) return '';
  /* Tru diem, hoac chuong trinh khuyen mai gan voi ho so khach: ca hai deu
     la uu dai cua thanh vien. Voucher go tay thi khong phai. */
  var coDiem = !!(posDon.diemVe && posDon.diemVe.so_tien);
  var coTv = !!(posDon.khach_ma && posDon.kmKq && (posDon.kmKq.ap || []).length);
  if (coDiem || coTv) return 'thành viên';
  if (posDon.maVc || posDon.km) return 'ưu đãi';
  return '';
}
function posCoBangTienTo() {
  var b = (CFGBH || {}).ma_tien_to;
  if (!b) return false;
  for (var k in b) { if (b.hasOwnProperty(k)) return true; }
  return false;
}
function posTienTo(maDiem) {
  var c = CFGBH || {};
  var b = c.ma_tien_to || {};
  var d = posDiemCua(maDiem);
  return b[d] || c.ma_tien_to_cu || 'VGB';
}
function posMaBill(maDiem) {
  var c = CFGBH || {};
  /* Bang chu co tinh thieu B I O Z 0 1 2: khach hay doc nham chung thanh
     8 1 0 2 khi phai go tay noi dung chuyen khoan. */
  var chu = c.ma_chu_sinh || 'ACDEFGHJKLMNPQRSTUVWXY3456789';
  var n = parseInt(c.ma_dai_duoi, 10) || 5;
  var s = '';
  for (var i = 0; i < n; i++) s += chu.charAt(Math.floor(Math.random() * chu.length));
  return posTienTo(maDiem) + s;
}
function posMoi() {
  posSepayNhan = 0; posSepayGoiY = 0; posSepayNhieu = null;
  /* Chế độ mặc định phải là chế độ CÓ THẬT của điểm bán này. Điểm Sales
     Online không bán tại chỗ, để nguyên 'Tại chỗ' là máy chủ từ chối đơn với
     câu "Nguồn đơn (trống) không có trong danh mục". */
  var ds0 = posDsCheDo();
  var mac = (ds0[0] && ds0[0].v) || 'Tại chỗ';
  /* v1307: KHÔNG chọn sẵn Tiền mặt. 19 trong 44 bill phải sửa cách trả là quên bấm nên thành tiền mặt;
     nguồn sàn quên chọn cũng ra bill tiền mặt. Bấm Thu tiền mà chưa chọn thì posHoiPt hỏi. */
  return { che_do: mac, ma: '', bill: posMaBill(), pt: '', mtc: '', ten: '', sdt: '', giam: '', ship: '', dua: '', ghi_chu: '', km: null, so_ban: '', khach_no: null, xhd_mo: false, xh: { mst: '', ten: '', dc: '', email: '' }, mon: [], ctkm: [], combo: [], maVc: '', otpKm: '', kmKq: null, khach_ma: '', khach_hang: '', diemThe: null, diemTt: null, diemNhap: '', diemPhien: null, diemHan: 0, diemVe: null };
}
function posKmGiam(km, tong) {
  if (!km) return 0;
  if (km.loai === 'Phần trăm') return Math.round(tong * flt0(km.gia_tri) / 100);
  return Math.round(flt0(km.gia_tri));
}
/* Tien SePay da nhan cho ma bill dang mo - poll 5 giay mot lan khi dang
   chia QR chuyen khoan, de khach chuyen den noi la cashier thay ngay. */
var posSepayNhan = 0, posPollId = null;
/* So khoan tien DUNG BANG so phai thu vua ve ma chua bill nao nhan.

   Anh Viet 01/09/2026 bo hoan toan phep tu gach theo khung gio: khach A tra
   85.000 luc 14h00 khong ai gach, khach B goi 85.000 luc 14h20 la may xanh
   nham ngay, thu ngan tra banh ma tien chua ve. Nen o day chi DEM, roi moi
   thu ngan bam nut "Do tien chuyen khoan" de tu nhin va tu chon. */
var posSepayGoiY = 0;
/* v1197: khách ghi hai mã trong một lần chuyển. Máy không biết phần nào của
   bill này nên không báo ĐÃ NHẬN ĐỦ, chỉ mời đối soát tay. null: không có;
   còn lại là số tiền của các lần chuyển đó. */
var posSepayNhieu = null;
/* Mã bill mà ba số trên đang nói tới. Mở xem bill khác thì không được mang
   chữ ĐÃ NHẬN ĐỦ của bill này sang. */
var posSepayMa = '';
function posNhieuMaChu(tien) {
  return '⚠ <b>Khách ghi hai mã trong một lần chuyển' + (tien > 0 ? ' ' + money(tien) + '&nbsp;đ' : '') + '.</b> Hệ thống không biết phần nào của hoá đơn này. ' +
    'Đối soát tay: cộng các hoá đơn khách trả, so với số tiền đã nhận, đúng thì lưu từng hoá đơn.';
}
/* v1271 (anh Việt 31/12/2026): khách sau quét mã QR của bill trước nên hai lần tiền cùng một mã.
   Mã đã có tiền mà số phải thu đổi khác thì nhắc lưu bill rồi mở bill mới. Chỉ nhắc, không chặn. */
function posNhacMaCu(nhan, tien) {
  if (!(nhan > 0) || Math.abs(nhan - tien) <= 1) return '';
  return '<div data-macu="1" style="margin-top:10px;padding:10px 12px;border-radius:10px;background:#fffbeb;border:1px solid #fde68a;' +
    'color:#92400e;font-size:13.5px;line-height:1.55;text-align:left">⚠ Mã này đã nhận <b>' + money(nhan) + '&nbsp;đ</b>, hoá đơn đang là <b>' +
    money(tien) + '&nbsp;đ</b>. Nếu đây là khách khác, lưu hoá đơn của khách trước rồi bấm Hoá đơn mới để có mã QR riêng.</div>';
}
function posPollTat() { if (posPollId) { clearInterval(posPollId); posPollId = null; } }
function posPollBat(ma, tien) {
  posPollTat();
  if (ma !== posSepayMa) { posSepayMa = ma; posSepayNhan = 0; posSepayGoiY = 0; posSepayNhieu = null; }
  posPollId = setInterval(async function () {
    /* Roi man tinh tien thi tu tat, khoi goi may chu vo ich. */
    if (!document.getElementById('posNd')) return posPollTat();
    try {
      var kq = await api('vagabond.ban_hang.pos_kiem_sepay', { noi_dung: ma, tien: tien });
      var doi = false;
      if (kq && flt0(kq.nhan) > posSepayNhan) { posSepayNhan = flt0(kq.nhan); doi = true; }
      var gy = kq ? (parseInt(kq.goi_y, 10) || 0) : 0;
      if (gy !== posSepayGoiY) { posSepayGoiY = gy; doi = true; }
      var nm = kq && kq.nhieu_ma ? flt0(kq.nhan_chung) : null;
      if (nm !== posSepayNhieu) { posSepayNhieu = nm; doi = true; }
      if (doi && document.getElementById('posNd')) go(scrPosQuay, true);
      if (kq && kq.du) { posPollTat(); if (typeof tienBao === 'function') tienBao(kq.nhan, 'ck:' + ma); }
    } catch (e) { }
  }, 5000);
}
function flt0(v) { return parseFloat(v) || 0; }
function posSoTien(v) { return parseFloat(String(v == null ? '' : v).replace(/[^0-9]/g, '')) || 0; }
/* Các chế độ bán của ĐÚNG điểm bán đang đứng.

   Anh Việt 24/08/2026: *"cơ bản chỉ là khác điểm bán thôi chứ còn các nghiệp
   vụ bên trong đều phải đầy đủ hết"*. Điểm có quầy tiền mặt thì bán Tại chỗ
   và Mang về; điểm Sales Online thì không có quầy nên chế độ của nó chính là
   các nguồn đơn nó nhận (GrabFood, ShopeeFood, BeFood, GreenSM).

   Pancake bị loại ở cả hai: đơn Pancake tự đồng bộ về màn Doanh số, gõ tay
   lại là tạo đơn trùng. */
function posDsCheDo() {
  var ic = {};
  (((CFGBH || {}).nguon) || []).forEach(function (n) { ic[n.v] = n; });
  function bay(v) { var n = ic[v] || {}; return { v: v, ic: n.ic || '', lg: n.lg || '' }; }
  var d = posQuay || {};
  var nguon = (d.nguon || []).filter(function (v) { return v !== 'Pancake'; });
  /* NGHE THEO CÀI ĐẶT ĐIỂM BÁN, không nối cứng.

     Trước 01/09/2026 điểm có quầy thì màn này bỏ qua cấu hình của điểm và
     tự nối thêm TOÀN BỘ nguồn sàn của cả hệ vào. Nghĩa là màn Cài đặt Điểm
     bán nói một đằng còn màn tính tiền làm một nẻo, đúng cái mà quy tắc
     một nguồn duy nhất hứa sẽ không xảy ra. Nay đọc thẳng danh sách nguồn
     của điểm.

     Điểm có quầy vẫn luôn có Tại chỗ và Mang về đứng đầu, vì đó là hai chế
     độ bán của một cái quầy vật lý, không phải nguồn đơn. Thiếu chúng thì
     không bán tại quầy được. */
  if (posCoQuay()) {
    var dau = ['Tại chỗ', 'Mang về'];
    var them = nguon.filter(function (v) { return dau.indexOf(v) < 0; });
    return [{ v: 'Tại chỗ', ic: '🏬' }, { v: 'Mang về', ic: '🥡' }].concat(them.map(bay));
  }
  /* Điểm không có quầy: chế độ chính là nguồn đơn của nó. */
  return nguon.map(bay);
}
/* Điểm bán đang đứng có quầy tiền mặt không. Không có quầy thì không có ca
   làm việc, không có tiền thối, và bill của nó nằm ở nhóm đơn online. */
function posCoQuay() {
  return !!(posQuay && posQuay.quay);
}
/* Hai nut in tren man bao thanh cong, dung chung cho ca luong tien mat lan
   luong chuyen khoan.

   Vi sao tach ra thanh mot ham: truoc 19/08/2026 hai man tu ve hai lan, va
   ca hai deu khoa NUT IN TEM sau dieu kien "bill co mon nuoc". Trong khi
   chinh ham in tem da doi tu 10/08 theo anh Viet - *"moi mon deu duoc in
   tem chu khong rieng mon nuoc, hop entremet cung can tem"* - ma cai khoa
   thi khong ai doi theo. Ket qua: don GrabFood ban mot hu banh Almond
   Tuile thi khong co nut in tem nao ca (De bao 19/08/2026).

   Nay TEM hien khi bill co bat ky mon nao, con PHIEU LAM MON van chi hien
   khi co mon nuoc - phieu do la phieu cho quay pha che, bill toan banh thi
   in ra khong ai dung. */
function posNutIn(d) {
  var mon = (d && d.mon) || [];
  if (!mon.length) return '';
  var coNuoc = posCoNuoc(mon);
  return '<div style="display:flex;gap:8px;margin-top:8px">' +
    (coNuoc ? '<button class="btn gh" data-pm style="flex:1;margin:0">🧾 In phiếu làm món</button>' : '') +
    '<button class="btn gh" data-tem style="flex:1;margin:0">🏷 In tem món</button></div>';
}

function posNguonThuc() {
  if (!posQuay || !posDon) return '';
  /* Điểm không có quầy: chế độ đã CHÍNH LÀ nguồn đơn, không phải ánh xạ qua
     hai nhãn Tại chỗ / Mang về. */
  if (!posCoQuay()) return posDon.che_do;
  if (posDon.che_do === 'Tại chỗ') return posQuay.tai_cho;
  if (posDon.che_do === 'Mang về') return posQuay.mang_ve;
  return posDon.che_do;
}
/* Các cách trả của bill đang lập. Bill đang mở lại đã mang cách đã tắt ở quầy thì vẫn thấy. */
function posDsPt() { return posCoQuay() ? ptTaiQuay(posNguonThuc(), ptCuaSan(posDon.pt) ? '' : posDon.pt) : ptTheoNguon(posNguonThuc()); }
function posDoc() {
  if (!posDon) return;
  var g = function (id) { var o = document.getElementById(id); return o ? o.value : null; };
  var v;
  v = g('posMa'); if (v !== null) posDon.ma = v;
  v = g('posTen'); if (v !== null) posDon.ten = v;
  v = g('posSdt'); if (v !== null) posDon.sdt = v;
  v = g('posMtc'); if (v !== null) posDon.mtc = v;
  if (!posDon.bill) posDon.bill = posMaBill();
  v = g('posGiam'); if (v !== null) posDon.giam = posSoTien(v) ? String(posSoTien(v)) : '';
  v = g('posShip'); if (v !== null) posDon.ship = posSoTien(v) ? String(posSoTien(v)) : '';
  v = g('posDua'); if (v !== null) posDon.dua = posSoTien(v) ? String(posSoTien(v)) : '';
  v = g('posGhiChu'); if (v !== null) posDon.ghi_chu = v;
  v = g('posXhMst'); if (v !== null) posDon.xh.mst = v;
  v = g('posXhTen'); if (v !== null) posDon.xh.ten = v;
  v = g('posXhDc'); if (v !== null) posDon.xh.dc = v;
  v = g('posXhEmail'); if (v !== null) posDon.xh.email = v;
  v = g('posDiemNhap'); if (v !== null) posDon.diemNhap = v;
}
/* Buoc chon quay: vao card la hoi, khong nho lua chon cu (anh Viet 08/08). */
/* v631 (anh Việt 02/11/2026, duyệt mẫu "Điểm bán tự nhận theo tài khoản"):
   số liệu tháng 10 cho thấy mỗi thu ngân gần như chỉ đứng một quầy, và ca
   TH3 là Gia Bảo bấm nhầm thẻ Sales Online khi đang đứng District 1. Từ nay:
   tài khoản được khai đứng đúng một điểm thì mở Tính tiền là vào thẳng điểm
   đó; khai nhiều điểm (quản lý) thì chỉ chọn trong các điểm đó, điểm vừa
   đứng xếp đầu; chưa khai thì chọn như cũ, kèm dòng nhắc quản lý khai. */
function posDiemCuaToi() { return ((CFGBH || {}).diem_cua_toi) || []; }
/* PHÉP THUẦN: người không phải thu ngân, quản lý chỉ thấy điểm không có quầy (Sales Online).
   Máy chủ chưa gửi cờ (bản cũ) thì giữ nguyên danh sách. */
function posDiemDuocVao(ds, tinhTien) {
  if (tinhTien === undefined || tinhTien === null || tinhTien) return ds;
  return ds.filter(function (q) { return !q.co_quay; });
}
/* PHÉP THUẦN: các điểm được hiện ở màn chọn điểm. */
function posDsDiemChon(dsAll, cua, vua) {
  var ds = (cua && cua.length) ? dsAll.filter(function (q) { return cua.indexOf(q.ma) >= 0; }) : dsAll.slice();
  if (!ds.length) ds = dsAll.slice();
  if (vua) ds.sort(function (a, b) { return (b.ma === vua ? 1 : 0) - (a.ma === vua ? 1 : 0); });
  return ds;
}
/* Giá một món ở một điểm: giá riêng của điểm (NVH) nếu có, không thì giá chung.
   Máy chủ tính lại đúng như vậy khi lưu bill (diem_ban.ap_gia_diem). */
function posGiaMon(x, q) {
  var g = q && q.gia_rieng;
  return (g && Object.prototype.hasOwnProperty.call(g, x.name)) ? (+g[x.name] || 0) : (+x.standard_rate || 0);
}
function posDiemTheoQuay(quay) {
  var r = null;
  (((CFGBH || {}).diem) || []).forEach(function (q) { if (quay && q.quay === quay) r = q; });
  return r;
}
/* v647: khối chip Số bàn, chia theo khu của sơ đồ bàn (màn In QR tại bàn
   khai, dùng chung). Điểm chưa khai sơ đồ thì máy chủ trả Bàn 1 tới 20. */
function posVeSoBan(q, soBan) {
  return '<div class="sec">Số bàn</div><div class="card" style="padding:10px 14px">' +
    '<div id="posBan">' +
    posNhomBan(q, soBan).map(function (g) {
      return (g.khu ? '<div style="font-size:12.5px;font-weight:700;color:#475467;margin:6px 0 6px">Khu ' + h(g.khu) + '</div>' : '') +
        '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:6px">' +
        g.ban.map(function (b) {
          return posChipNut('data-ban="' + h(b) + '"', g.khu ? h(b) : 'Bàn ' + h(b), soBan === b);
        }).join('') + '</div>';
    }).join('') +
    '<div style="display:flex;flex-wrap:wrap;gap:8px">' +
    posChipNut('data-ban="Mang đi"', '🥡 Mang đi', soBan === 'Mang đi') +
    (soBan ? posChipNut('data-ban=""', '✕ Bỏ chọn', false, 1) : '') +
    '</div></div></div>';
}

/* v647: nhóm chip Số bàn của một điểm, THUẦN. Lấy q.nhom_ban (máy chủ dựng
   từ sơ đồ bàn); thiếu thì Bàn 1 tới 20 như trước. Bàn đang chọn mà không có
   trong sơ đồ (đơn quét QR bàn số in trước khi khai khu) vẫn hiện để bỏ chọn. */
function posNhomBan(q, dangChon) {
  var ds = ((q || {}).nhom_ban || []).filter(function (g) { return g && (g.ban || []).length; });
  if (!ds.length) {
    var mac = [];
    for (var i = 1; i <= 20; i++) mac.push(String(i));
    ds = [{ khu: '', ban: mac }];
  }
  var co = false;
  ds.forEach(function (g) { if (g.ban.indexOf(dangChon) >= 0) co = true; });
  if (dangChon && dangChon !== 'Mang đi' && !co) ds = ds.concat([{ khu: '', ban: [dangChon] }]);
  return ds;
}

/* Codex PR #532: posQuay là MỘT đối tượng lấy từ CFGBH lúc chọn điểm. Quản lý
   đổi bảng giá rồi cấu hình đọc lại thì CFGBH là đối tượng mới, còn posQuay
   vẫn giữ giá cũ, nên giỏ và mã QR thu theo giá cũ trong khi máy chủ lưu giá
   mới. Hàm này thay posQuay bằng bản mới của CÙNG điểm và đặt lại giá các món
   trong giỏ (trừ món combo, combo có giá riêng). Món vừa bị bỏ giá riêng thì
   về giá chung trong danh mục. Trả số món đã đổi giá.
   giaChung ({mã: giá chung}, đọc từ máy chủ) có khi máy chủ vừa chặn vì giá
   lệch: khi đó MỌI món không có giá riêng về đúng giá chung đó (Codex PR #532
   vòng 3), không chỉ món vừa bị bỏ giá riêng. */
function posDongBoQuay(giaChung) {
  if (!posQuay) return 0;
  var moi = null;
  (((CFGBH || {}).diem) || []).forEach(function (q) { if (q.ma === posQuay.ma) moi = q; });
  if (!moi) return 0;
  var cu = posQuay, co = Object.prototype.hasOwnProperty;
  posQuay = moi;
  if (!posDon || !posDon.mon) return 0;
  var gMoi = moi.gia_rieng || {}, gCu = cu.gia_rieng || {}, doi = 0;
  posDon.mon.forEach(function (m) {
    if (m.combo || m.combo_ma || m.item_code === POS_MA_PHI_GIAO) return;
    var g = null;
    if (co.call(gMoi, m.item_code)) g = +gMoi[m.item_code] || 0;
    else if (giaChung && co.call(giaChung, m.item_code)) g = +giaChung[m.item_code] || 0;
    else if (co.call(gCu, m.item_code)) {
      var x = (dsItemsCache || []).filter(function (y) { return y.name === m.item_code; })[0];
      if (x) g = +x.standard_rate || 0;
    }
    if (g && g !== +m.rate) { m.rate = g; doi++; }
  });
  if (doi) posDon.kmKq = null;
  return doi;
}
/* Máy chủ chặn lưu khi giá trên máy lệch bảng giá điểm (gia_theo_diem=1). Đọc
   lại cấu hình, đặt lại giá giỏ rồi về màn quầy để thu ngân xem tổng mới. */
async function posGiaVuaDoi(e) {
  var cau = String((e && e.message) || '');
  if (cau.indexOf('Bảng giá của điểm vừa đổi') < 0) return false;
  CFGBH = null;
  try { await cfgBanHang(); } catch (eC) { /* đọc lại lỗi: lần lưu sau máy chủ vẫn chặn */ }
  /* Giá chung của các món trong giỏ, đọc lại từ danh mục: máy chủ đối chiếu cả
     giá chung, nên giỏ phải về đúng số đó dù máy chưa nạp bảng món. */
  posDongBoQuay(await posDocGiaChung(posDon && posDon.mon));
  toast(cau, 6500);
  go(scrPosQuay, true);
  return true;
}
/* Giá chung (Item.standard_rate) của các món không thuộc combo trong một danh
   sách dòng, đọc lại từ danh mục. Lỗi mạng thì trả rỗng. */
async function posDocGiaChung(ds) {
  var giaChung = {};
  try {
    var ma = (ds || []).filter(function (m) { return !m.combo && !m.combo_ma; }).map(function (m) { return m.item_code; });
    if (ma.length) {
      ((await getList('Item', { filters: { name: ['in', ma] }, fields: ['name', 'standard_rate'], limit_page_length: 0 })) || [])
        .forEach(function (x) { if (+x.standard_rate) giaChung[x.name] = +x.standard_rate; });
    }
  } catch (eG) { giaChung = {}; }
  return giaChung;
}
/* Sửa bill (Codex PR #532 vòng 5): dòng đã lưu giữ giá đã chốt; máy chủ chặn
   vì MÓN THÊM MỚI mang giá cũ thì đọc lại cấu hình, đặt lại giá các món thêm
   mới (không dòng gốc, không combo, không phí giao) theo giá điểm của bill, không
   có thì giá chung, rồi để màn vẽ lại cho thu ngân xem tổng mới. */
async function posSuaGiaVuaDoi(e, quay) {
  var cau = String((e && e.message) || '');
  if (cau.indexOf('Bảng giá của điểm vừa đổi') < 0) return false;
  CFGBH = null;
  try { await cfgBanHang(); } catch (eC) { /* lần lưu sau máy chủ vẫn chặn */ }
  var moi = ((posSua && posSua.mon) || []).filter(function (m) { return !m.dong_goc && !m.tach_tu && !m.combo && !m.combo_ma && m.item_code !== POS_MA_PHI_GIAO; });
  var giaChung = await posDocGiaChung(moi), q = posDiemTheoQuay(quay), g = (q && q.gia_rieng) || {}, co = Object.prototype.hasOwnProperty;
  moi.forEach(function (m) {
    var gia = co.call(g, m.item_code) ? +g[m.item_code] || 0 : (co.call(giaChung, m.item_code) ? giaChung[m.item_code] : 0);
    if (gia) m.rate = gia;
  });
  toast(cau, 6500);
  return true;
}
function posDiemVua() { try { return localStorage.getItem('vgb_diem_vua') || ''; } catch (e) { return ''; } }

/* ---------------- Cửa màn Tính tiền (v1372) ----------------
   Anh Việt 01/01/2027: chỉ thu ngân và quản lý được tính tiền; người đã chấm Ra ca thì màn này tự
   đăng xuất, thu ngân ca sau đăng nhập bằng tài khoản của mình. Luật nằm ở vagabond/cua_tinh_tien.py,
   máy chủ cũng chặn; ở đây chỉ để người đứng quầy biết ngay. */
var posCua = null, posCuaNhipId = null, posCuaDinh = null, posCuaDangRa = false;
var POS_GIU_KHOA = 'vgb_pos_giu', POS_GIU_HAN = 12 * 3600 * 1000;

/* THUẦN: giỏ cất lúc đăng xuất có lấy lại được cho quầy này không. */
function posGioLay(o, quay, luc) {
  if (!o || !o.don || o.quay !== quay || !(o.don.mon || []).length) return null;
  return luc - (+o.luc || 0) < POS_GIU_HAN && luc >= (+o.luc || 0) ? o.don : null;
}
function posGioCat() {
  if (!posQuay || !posDon) return;
  try { posDoc(); } catch (e) { /* màn không còn ô nhập: giữ số đang có */ }
  if (!(posDon.mon || []).length) return;
  var d = Object.assign({}, posDon, { anhApp: null, anhThe: null });
  try { localStorage.setItem(POS_GIU_KHOA, JSON.stringify({ quay: posQuay.ma, luc: Date.now(), don: d })); }
  catch (e) { /* máy chặn lưu: không giữ được giỏ */ }
}
function posGioTra() {
  var o = null;
  try { o = JSON.parse(localStorage.getItem(POS_GIU_KHOA) || 'null'); } catch (e) { o = null; }
  if (!o) return null;
  var d = posGioLay(o, posQuay.ma, Date.now());
  /* Quầy khác thì để yên cho quầy của nó, trừ khi đã quá hạn. */
  if (d || o.quay === posQuay.ma || Date.now() - (+o.luc || 0) >= POS_GIU_HAN) {
    try { localStorage.removeItem(POS_GIU_KHOA); } catch (e) { }
  }
  return d ? Object.assign(posMoi(), d) : null;
}
function posDangO() {
  var m = S.stack[S.stack.length - 1];
  return m === scrPosQuay || m === scrPosDs || m === scrChotCa || (!!posCuaDinh && m === posCuaDinh);
}
/* Máy chủ không trả lời được, hay trả câu lạ, thì cho làm tiếp: thao tác thật vẫn bị máy chủ xét. */
async function posCuaHoi(q) {
  try { var kq = await api('vagabond.cua_tinh_tien.hoi', { diem: q.ma }); return kq && kq.duoc !== undefined ? kq : null; }
  catch (e) { return null; }
}
function posCuaNhip() {
  if (posCuaNhipId) return;
  posCuaNhipId = setInterval(async function () {
    if (!posQuay || !posDangO() || posCuaDangRa) return;
    var q = posQuay, kq = await posCuaHoi(q);
    if (!kq || posQuay !== q || !posDangO()) return;
    posCua = { ma: q.ma, user: S.user, kq: kq };
    if (kq.het_ca) posHetCa();
    else if (!kq.duoc && !kq.xem) posCuaVe(kq);
  }, 30000);
}
/* Đã chấm Ra ca: cất giỏ cho người ca sau rồi đăng xuất máy này. */
async function posHetCa() {
  if (posCuaDangRa) return;
  posCuaDangRa = true;
  posGioCat();
  toast('Bạn đã chấm Ra ca. Màn Tính tiền đăng xuất để người ca sau đăng nhập.', 4000);
  await vgbDangXuat();
}
function posCuaVe(kq) {
  var b = frame('Tính tiền', '<div class="emp" data-poscua="1"><div class="e1">🔒</div>' +
    '<div style="font-size:15px;line-height:1.5;max-width:420px;margin:0 auto">' + h(kq.cau || '') + '</div>' +
    (kq.het_ca ? '<button class="btn" id="posCuaRa" style="margin:16px auto 0;min-height:48px;max-width:320px">Đăng xuất để đổi người</button>' : '') + '</div>');
  var n = document.getElementById('posCuaRa');
  if (n) n.onclick = function () { posHetCa(); };
  return b;
}
/* Trả true khi được vào. Hỏi máy chủ một lần cho mỗi quầy, sau đó nhịp nửa phút lo, để bấm món không phải chờ.
   conMan lấy từ đầu màn gọi: đã sang màn khác thì dừng, lời đáp muộn không được vẽ đè (Codex PR 1446). */
async function posQuaCua(chiXem, conMan) {
  var q = posQuay;
  posCuaNhip();
  if (!posCua || posCua.ma !== q.ma || posCua.user !== S.user) {
    var kq = await posCuaHoi(q);
    if (posQuay !== q || !conMan()) return false;
    if (!kq) return true;
    posCua = { ma: q.ma, user: S.user, kq: kq };
  }
  if (posCua.kq.duoc || (chiXem && posCua.kq.xem)) return true;
  posCuaVe(posCua.kq);
  return false;
}

async function scrPosChonQuay() {
  var conMan = vgbManNay(scrPosChonQuay);
  await cfgBanHang();
  if (!conMan()) return;
  /* Thumbnail la anh cua hang that (anh Viet gui 09/08), nhin phat biet
     ngay minh dang chon quay nao. Anh nam trong repo, thieu thi lui ve
     bieu tuong cu. */
  /* MỘT NGUỒN DUY NHẤT cho danh sách điểm bán (anh Việt 24/08/2026).

     Trước đây danh sách này là hai quầy đọc từ cấu hình, cộng thêm một thẻ
     Sales Online GÕ CỨNG ngay trong màn hình. Thẻ gõ cứng đó bấm vào thì
     nhảy thẳng sang màn Doanh số, nên điểm Sales chưa bao giờ có màn tính
     tiền: không mã voucher, không chương trình khuyến mãi, không combo,
     không tích điểm. Trong khi nghiệp vụ bên trong của ba điểm là như nhau,
     chỉ khác chỗ đứng.

     Nay cả ba đọc chung từ `diem`, tức từ đúng bảng Điểm bán mà màn Cài đặt
     sửa. Mở điểm thứ tư là khai trong Cài đặt, không phải sửa mã rồi deploy. */
  var dsGoc = posDiemDuocVao(((CFGBH || {}).diem) || ((CFGBH || {}).quay) || [], (CFGBH || {}).tinh_tien);
  var cua = posDiemCuaToi(), vua = posDiemVua();
  var dsAll = posDsDiemChon(dsGoc, cua, cua.length > 1 ? vua : '');
  if (cua.length === 1 && dsAll.length === 1) {
    posQuay = dsAll[0];
    posHomNayTxt = null;
    return go(scrPosQuay, true);
  }
  var suaAnh = typeof isSales === 'function' ? isSales() : false;
  var html = '<div class="sec">Chọn điểm bán</div>';
  if (!cua.length) {
    html += '<div data-posnhackhai="1" style="font-size:13px;color:#92400e;background:#fffaeb;border-radius:10px;padding:9px 12px;margin:0 0 10px;line-height:1.5">' +
      'Tài khoản này chưa được khai đứng điểm nào. Nhờ quản lý khai ở Cài đặt, Điểm bán, mục Nhân viên đứng điểm này, để lần sau vào thẳng đúng điểm.</div>';
  }
  dsAll.forEach(function (q, i) {
    html += '<div class="card" style="margin-bottom:12px;overflow:hidden;padding:0;position:relative">' +
      '<div data-q="' + i + '" style="cursor:pointer">' +
      (q.anh
        ? '<img src="' + h(q.anh) + '" alt="" style="width:100%;height:150px;object-fit:cover;display:block" onerror="this.style.display=\'none\'">'
        : '<div style="height:96px;display:flex;align-items:center;justify-content:center;background:#f6f7f9;color:#c3c8d4;font-size:34px">🏬</div>') +
      '<div style="display:flex;align-items:center;gap:10px;padding:13px 14px">' +
      '<div style="flex:1"><div class="h1" style="font-size:17px;font-weight:700">' + h(q.ten) +
      (cua.length > 1 && q.ma === vua ? ' <span style="font-size:12px;font-weight:700;color:#0f766e;background:#ccfbf1;border-radius:999px;padding:2px 8px">Vừa đứng</span>' : '') + '</div>' +
      '<div class="h2" style="color:#98a2b3;font-size:13px">' + h(q.phu || '') + '</div></div>' +
      '<span style="color:#c3c8d4;font-size:22px">&#8250;</span></div></div>' +
      (suaAnh
        ? '<button data-anh="' + h(q.ma) + '" style="position:absolute;top:9px;right:9px;border:0;background:rgba(16,24,40,.62);color:#fff;border-radius:999px;padding:6px 12px;font-size:12px;font-weight:700;cursor:pointer;font-family:inherit">✎ Ảnh</button>'
        : '') +
      '</div>';
  });
  html += '<div style="text-align:center;color:#a0a6b4;font-size:12px;padding:4px 10px 10px">Chọn đúng điểm bán mình đang đứng - doanh thu và đối soát tách riêng từng điểm, không gộp chung</div>';
  if (!conMan()) return;
  var b = frame('Tính tiền - hoá đơn bán hàng', html);
  b.onclick = function (e) {
    var a = e.target.closest('[data-anh]');
    if (a) return posDoiAnhQuay(a.getAttribute('data-anh'));
    var r = e.target.closest('[data-q]');
    if (!r) return;
    var q = dsAll[+r.getAttribute('data-q')];
    if (!q) return;
    /* Đổi điểm là đổi bộ máy in và đổi khổ giấy, nên bỏ luôn đơn đang gõ dở
       để không mang giá và nguồn của điểm cũ sang điểm mới. */
    if (posQuay && posQuay.ma !== q.ma) posDon = null;
    posQuay = q;
    posHomNayTxt = null;
    try { localStorage.setItem('vgb_diem_vua', q.ma); } catch (eV) { /* máy chặn lưu: không sao */ }
    go(scrPosQuay);
  };
}

/* Doi anh thumbnail diem ban ngay trong app: quan ly chup anh cua hang
   bang dien thoai roi tai len, khong phai nho ky thuat (anh Viet
   10/08/2026). Anh luu thanh File cua Frappe, duong dan cat vao default. */
async function posDoiAnhQuay(ma) {
  var inp = document.createElement('input');
  inp.type = 'file';
  inp.accept = 'image/*';
  inp.onchange = async function () {
    var f = inp.files && inp.files[0];
    if (!f) return;
    if (f.size > 8 * 1024 * 1024) return toast('Ảnh nặng quá 8MB, vui lòng chụp lại hoặc giảm kích thước.', 4000);
    busy(true);
    try {
      var fd = new FormData();
      fd.append('file', f, f.name);
      fd.append('is_private', '0');
      fd.append('folder', 'Home');
      var rs = await fetch('/api/method/upload_file', {
        method: 'POST',
        headers: { 'X-Frappe-CSRF-Token': (window.frappe && frappe.csrf_token) || '' },
        body: fd,
        credentials: 'same-origin'
      });
      var kq = await rs.json();
      var url = ((kq || {}).message || {}).file_url || '';
      if (!url) throw new Error('Tải ảnh lên không thành công');
      await api('vagabond.ban_hang.pos_anh_quay_luu', { ma: ma, url: url });
      CFGBH = null;
      busy(false);
      toast('Đã đổi ảnh điểm bán.');
      go(scrPosChonQuay, true);
    } catch (e) {
      busy(false);
      toast((e && e.message) || 'Không tải được ảnh lên.', 4000);
    }
  };
  inp.click();
}
/* Logo GrabFood, GreenSM, ShopeeFood... moi cai mot ti le khac nhau (co cai
   rong gap 3 lan chieu cao), de chung mot dong voi chu thi chu bi day tran
   ra ngoai nut (anh Viet 09/08). Nay moi logo deu duoc gioi han CUNG MOT
   CHIEU CAO va khong bao gio rong qua nut - nhin ngang hang, chu xuong
   dong ben duoi nen nut nao cung vuong van bang nhau. */
function posONhan(n, cao) {
  cao = cao || 22;
  var k = 'height:' + cao + 'px;max-width:100%;flex:none;display:flex;align-items:center;justify-content:center';
  if (n.lg) return '<span style="' + k + '"><img src="' + n.lg + '" style="max-width:100%;max-height:100%;width:auto;height:auto;object-fit:contain;display:block"></span>';
  if (n.ic) return '<span style="' + k + ';width:' + cao + 'px;font-size:' + Math.round(cao * 0.86) + 'px">' + n.ic + '</span>';
  return '';
}
function posNutNguon(ds, chon) {
  return ds.map(function (n) {
    var on = n.v === chon;
    return '<button class="pnc" data-nd="' + h(n.v) + '"' + (on ? ' aria-pressed="true"' : '') + ' style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:66px;padding:6px 4px;border-radius:10px;overflow:hidden;border:1.5px solid ' + (on ? '#0d9488;background:#ccfbf1;color:#0f766e' : '#e5e7eb;background:#fff;color:#374151') + '">' +
      posONhan(n) +
      '<span style="font-size:12.5px;line-height:1.15;text-align:center;font-weight:' + (on ? '700' : '500') + '">' + h(n.v) + '</span></button>';
  }).join('');
}
function posNutPt(ds, chon) {
  return ds.map(function (p) {
    var on = p.v === chon;
    return '<button class="ptc" data-pt="' + h(p.v) + '"' + (on ? ' aria-pressed="true"' : '') + ' style="display:flex;align-items:center;justify-content:center;gap:8px;min-height:56px;padding:8px 10px;border-radius:10px;overflow:hidden;border:1.5px solid ' + (on ? '#0d9488;background:#ccfbf1;color:#0f766e' : '#e5e7eb;background:#fff;color:#374151') + '">' +
      posONhan({ lg: p.lg, ic: p.lg ? '' : (p.ic || '🏦') }, 24) +
      /* min-width:0 để nhãn dài như "Chuyển khoản ngân hàng" xuống dòng
         gọn thay vì bị cắt cụt bởi overflow:hidden của nút. */
      '<span style="flex:0 1 auto;min-width:0;font-size:14px;line-height:1.3;font-weight:' + (on ? '700' : '500') + '">' + h(p.v) + '</span></button>';
  }).join('');
}
/* ---------------- Ca lam viec tai quay ----------------
   Mo ca khai tien le dau ca. Chot ca DEM MU: thu ngan chi thay o trong de
   go so minh dem, khong thay so may - thay truoc thi go lai dung so do va
   phep doi soat vo nghia. Luat nam o vagabond/ca_quay.py. */
var caPos = null;

async function posCaVe() {
  var tt = document.getElementById('posCaTt'), nut = document.getElementById('posCaNut');
  if (!tt || !nut) return;
  try { caPos = await api('vagabond.ca_quay.tinh_trang', { quay: posQuay.ma }); }
  catch (e) { tt.textContent = 'Không đọc được ca: ' + ((e && e.message) || ''); return; }
  if (caPos.dang_mo) {
    tt.innerHTML = 'Ca <b>' + h(caPos.ma) + '</b> mở lúc ' + h(String(caPos.mo_luc).slice(11, 16)) +
      ' · tiền lẻ đầu ca <b>' + money(caPos.tien_le_dau_ca) + ' đ</b>';
    nut.textContent = 'Chốt ca';
    nut.style.display = '';
    nut.onclick = function () { go(scrChotCa); };
  } else {
    tt.textContent = 'Chưa mở ca. Mở ca để tiền mặt cuối ngày đối soát được.';
    nut.textContent = 'Mở ca';
    nut.style.display = '';
    nut.onclick = posMoCa;
  }
}

async function posMoCa() {
  var tien = await hoiSo('Mở ca ' + posQuay.ten, 'Tiền lẻ đầu ca đếm được trong két (đ)', '');
  if (tien === null) return;
  busy(true);
  try {
    var k = await api('vagabond.ca_quay.mo_ca', { quay: posQuay.ma, tien_le_dau_ca: tien });
    busy(false);
    toast('Đã mở ca ' + k.ma + ' · tiền lẻ ' + money(tien) + ' đ', 4000);
    posCaVe();
  } catch (e) { busy(false); baoTin((e && e.message) || 'Không mở được ca', 'Mở ca'); }
}

/* Man chot ca: MOT o dem la tien mat, go xong bam chot. Co lech thi may
   tra bang doi soat ve va doi ly do roi moi chot that.

   Truoc v487 man nay ve moi phuong thuc mot o (tien mat, chuyen khoan,
   the, vi...). Anh Viet 12/09/2026 (#296 muc 3): thu ngan khong "dem"
   duoc tien chuyen khoan, cac o do chi la go lai so may, go sai la mot
   dong lech gia phai bia ly do. Nay chi con o tien mat; cac phuong thuc
   khac hien so may SAU khi chot de doi chieu bang mat, khong bat go. */
async function scrChotCa() {
  if (!posQuay || !caPos || !caPos.dang_mo) return go(scrPosQuay, true);
  if (!caPos.chi_dem_tien_mat) {
    frame('Chốt ca', '<div class="card">Máy chủ chưa sẵn sàng chốt ca chỉ đếm tiền mặt. Tải lại ứng dụng sau khi cập nhật hoàn tất; chưa chốt ca ở bước này.</div>');
    return;
  }
  var dsPt = (caPos.phuong_thuc || []).filter(function (t) { return t !== 'Tiền mặt'; });
  var html = '<div class="card" style="padding:13px 14px">' +
    '<b style="font-size:15px">Chốt ca ' + h(caPos.ma) + ' · ' + h(posQuay.ten) + '</b>' +
    '<div style="font-size:12.5px;color:#6b7280;margin-top:3px">Mở lúc ' + h(String(caPos.mo_luc).slice(11, 16)) +
    ' · tiền lẻ đầu ca ' + money(caPos.tien_le_dau_ca) + ' đ</div>' +
    '<div style="margin-top:9px;background:#fff6e5;border:1.5px solid #fde3a7;border-radius:9px;padding:9px 12px;font-size:12.5px;color:#8a5b00">' +
    'Đếm tiền mặt trong két TRƯỚC rồi mới gõ. Máy cố ý không hiện số hệ thống ở bước này - gõ đúng số mình đếm được, kể cả bằng 0.</div></div>';
  html += '<div class="sec">Tiền mặt đếm được trong két</div><div class="card" style="padding:12px 14px">' +
    '<div style="display:flex;align-items:center;gap:10px;padding:7px 0">' +
    '<div style="flex:1;font-size:14px;font-weight:600">Tiền mặt</div>' +
    '<input class="tin" id="caDemTienMat" data-oso="tien" inputmode="numeric" placeholder="0" style="width:150px;text-align:right;margin:0">' +
    '</div></div>';
  if (dsPt.length) {
    html += '<div class="card" style="padding:11px 14px;font-size:12.5px;color:#6b7280;line-height:1.6">' +
      'Không cần đếm <b>' + h(dsPt.join(', ')) + '</b>: sau khi chốt, máy hiện số hệ thống của từng phương thức để đối chiếu với app ngân hàng hay máy thẻ.</div>';
  }
  html += '<div class="card" style="padding:12px 14px">' +
    '<div class="h2" style="margin-bottom:6px">Ghi chú ca (không bắt buộc)</div>' +
    '<input class="tin" id="caGhiChu" style="margin:0" placeholder="Bàn giao cho ai, sự cố trong ca...">' +
    '</div>';
  html += '<button class="btn" id="caChotNut" style="width:100%">Chốt ca và xem đối soát</button>';
  var b = frame('Chốt ca', html);
  var oTm = document.getElementById('caDemTienMat');
  document.getElementById('caChotNut').onclick = async function () {
    if (oTm.value === '') return toast('Chưa gõ số tiền mặt đếm được. Két không có tiền thì gõ 0.', 4500);
    /* Chỉ gửi khi máy chủ đã công bố hỗ trợ đếm tiền mặt ở đầu màn. */
    var chuoiTien = oTm.value.trim();
    if (/^[0-9]{1,3}(\.[0-9]{3})+$/.test(chuoiTien) || /^[0-9]{1,3}(,[0-9]{3})+$/.test(chuoiTien))
      chuoiTien = chuoiTien.replace(/[.,]/g, '');
    if (!/^[0-9]+$/.test(chuoiTien) || !Number.isSafeInteger(Number(chuoiTien)))
      return toast('Số tiền mặt không hợp lệ. Gõ lại số tiền nguyên không âm.', 4500);
    var dem = { 'Tiền mặt': Number(chuoiTien) };
    var ghiChu = (document.getElementById('caGhiChu') || {}).value || '';
    busy(true);
    var k;
    try { k = await api('vagabond.ca_quay.chot_ca', { quay: posQuay.ma, dem: JSON.stringify(dem), ghi_chu: ghiChu }); }
    catch (e) { busy(false); return baoTin((e && e.message) || 'Không chốt được ca', 'Chốt ca'); }
    busy(false);
    if (k.can_ly_do) {
      var lyDo = await hoiChu('Ca đang lệch', caLechChu(k.bang) + '\n' + (k.nhac || 'Gõ lý do lệch:'), '', { nhieu_dong: 1 });
      if (lyDo === null || !String(lyDo).trim()) return toast('Chưa chốt: ca lệch thì phải có lý do.', 5000);
      busy(true);
      try { k = await api('vagabond.ca_quay.chot_ca', { quay: posQuay.ma, dem: JSON.stringify(dem), ghi_chu: ghiChu, ly_do_lech: lyDo }); }
      catch (e2) { busy(false); return baoTin((e2 && e2.message) || 'Không chốt được ca', 'Chốt ca'); }
      busy(false);
    }
    caPos = null;
    scrDoiSoatCa(k);
  };
}

function caLechChu(bang) {
  return (bang || []).filter(function (d) { return d.phuong_thuc === 'Tiền mặt' && Math.abs(d.lech) >= 1; })
    .map(function (d) { return d.phuong_thuc + ': ' + (d.lech > 0 ? 'thừa ' : 'thiếu ') + money(Math.abs(d.lech)) + ' đ'; })
    .join('; ');
}

/* Bang doi soat sau khi chot: dong Tien mat xanh la khop, do la lech, kem
   cot phai co (may cong tien le dau ca). Cac phuong thuc khac chi co so
   may de doi chieu, khong co so dem, khong co lech (#296 muc 3). */
function scrDoiSoatCa(k) {
  var html = '<div class="card" style="padding:13px 14px">' +
    '<b style="font-size:15px">Đối soát ca ' + h(k.ma || '') + '</b>' +
    '<div style="font-size:13px;margin-top:4px;color:' + (k.tong_lech >= 1 ? '#b3261e' : '#0f766e') + ';font-weight:700">' +
    (k.tong_lech >= 1 ? 'Tiền mặt lệch ' + money(k.tong_lech) + ' đ' : 'Tiền mặt khớp ✓') + '</div></div>';
  html += '<div class="card" style="padding:6px 14px">' +
    '<table style="width:100%;border-collapse:collapse;font-size:13px">' +
    '<tr style="color:#98a2b3;font-size:11.5px"><td style="padding:7px 0">PHƯƠNG THỨC</td>' +
    '<td style="text-align:right">PHẢI CÓ</td><td style="text-align:right">ĐÃ ĐẾM</td><td style="text-align:right">LỆCH</td></tr>' +
    (k.bang || []).map(function (d) {
      var lech = Math.round(d.lech);
      var tienMat = d.phuong_thuc === 'Tiền mặt';
      return '<tr style="border-top:1px solid #f2f4f7">' +
        '<td style="padding:8px 0">' + h(d.phuong_thuc) + (d.so_bill ? ' <span style="color:#98a2b3;font-size:11px">(' + d.so_bill + ' bill)</span>' : '') + '</td>' +
        '<td style="text-align:right">' + money(d.phai_co) + '</td>' +
        (tienMat
          ? '<td style="text-align:right">' + money(d.dem) + '</td>' +
            '<td style="text-align:right;font-weight:700;color:' + (Math.abs(lech) >= 1 ? '#b3261e' : '#0f766e') + '">' +
            (lech > 0 ? '+' : '') + money(lech) + '</td>'
          : '<td style="text-align:right;color:#98a2b3">không đếm</td>' +
            '<td style="text-align:right;color:#98a2b3">không tính lệch</td>') +
        '</tr>';
    }).join('') + '</table></div>';
  html += '<div class="card" style="padding:11px 14px;font-size:12.5px;color:#6b7280;line-height:1.6">' +
    'Tiền mặt đếm được <b>' + money(k.tien_mat_dem || 0) + ' đ</b> của ca này sẽ thành tiền kỳ vọng ' +
    'khi lập Phiếu nộp quỹ (màn Kế toán · Nộp quỹ tiền mặt).</div>';
  html += '<button class="btn" id="caVeQuay" style="width:100%">Về màn quầy</button>';
  var b = frame('Đối soát ca', html);
  document.getElementById('caVeQuay').onclick = function () { go(scrPosQuay, true); };
}

/* ---------------- Bill chờ chuyển khoản giữ trên máy (v628 TH1) ----------

   Dễ báo 02/11/2026: khách đang quét mã QR ở NVH thì app tải lại, bill chưa
   lưu nên mất sạch giỏ hàng. Thu ngân lập bill mới với MÃ MỚI, tiền khách đã
   chuyển mang mã cũ nên không tự khớp được.

   Nay từ lúc bill hiện mã QR chuyển khoản tới lúc lưu xong, giỏ hàng và mã
   bill được giữ trên máy theo từng mã bill. Mở lại màn tính tiền mà giỏ
   trống là thấy thẻ "Bill đang chờ khách chuyển khoản" với hai nút Mở lại
   bill / Bỏ bill này. Mở lại giữ ĐÚNG mã cũ, nên tiền về là tự khớp.
   Bill lưu xong, hoặc sang ngày khác, thì tự xoá khỏi máy. */
var POS_CHO_CK = 'vgb_pos_cho_ck';
function posChoCkDoc() {
  try {
    var o = JSON.parse(localStorage.getItem(POS_CHO_CK) || '{}');
    return (o && typeof o === 'object' && !Array.isArray(o)) ? o : {};
  } catch (e) { return {}; }
}
function posChoCkLuu(o) {
  try { localStorage.setItem(POS_CHO_CK, JSON.stringify(o || {})); } catch (e) { /* máy chặn bộ nhớ thì thôi */ }
}
function posChoCkGhi(don, quay, tien) {
  if (!don || !don.bill || !quay || !(don.mon || []).length) return;
  var o = posChoCkDoc();
  var cu = o[don.bill] || {};
  o[don.bill] = {
    bill: don.bill, quay: quay.ma, ten_quay: quay.ten || quay.ma, ngay: today(),
    luc: cu.luc || Date.now(), tien: tien,
    so_mon: don.mon.reduce(function (t, m) { return t + (Number(m.qty) || 0); }, 0),
    don: JSON.parse(JSON.stringify(don))
  };
  posChoCkLuu(o);
}
function posChoCkXoa(bill) {
  if (!bill) return;
  var o = posChoCkDoc();
  if (o[bill]) { delete o[bill]; posChoCkLuu(o); }
}
function posChoCkCua(quayMa, boBill) {
  var o = posChoCkDoc(), hn = today(), doi = false;
  Object.keys(o).forEach(function (k) { if (!o[k] || o[k].ngay !== hn) { delete o[k]; doi = true; } });
  if (doi) posChoCkLuu(o);
  return Object.keys(o).map(function (k) { return o[k]; })
    .filter(function (x) { return x.quay === quayMa && x.bill !== boBill; })
    .sort(function (a, b) { return (a.luc || 0) - (b.luc || 0); });
}
function posChoCkKhoi(ds) {
  if (!ds || !ds.length) return '';
  return ds.map(function (x) {
    var t = new Date(x.luc || Date.now());
    var gio = ('0' + t.getHours()).slice(-2) + ':' + ('0' + t.getMinutes()).slice(-2);
    return '<div class="card" style="padding:12px 14px;background:#fffbeb;border:1.5px solid #fde68a">' +
      '<div style="font-weight:800;font-size:14.5px;color:#92400e">Bill đang chờ khách chuyển khoản</div>' +
      '<div style="font-size:14px;margin:4px 0 2px"><b>' + h(x.bill) + '</b> · ' + money(x.so_mon || 0) + ' món · <b>' + money(x.tien || 0) + ' đ</b></div>' +
      '<div style="font-size:12.5px;color:#6b7280">Hiện mã QR lúc ' + gio + ', chưa lưu. Khách đã chuyển thì bấm Mở lại bill để lưu cho khớp tiền.</div>' +
      '<div style="display:flex;gap:8px;margin-top:9px">' +
      '<button class="btn" data-ckmo="' + h(x.bill) + '" style="flex:1;margin:0">Mở lại bill</button>' +
      '<button class="btn gh" data-ckbo="' + h(x.bill) + '" style="flex:1;margin:0">Bỏ bill này</button></div></div>';
  }).join('');
}

async function scrPosQuay() {
  var conMan = vgbManNay();
  await cfgBanHang();
  if (!conMan()) return;
  posPollTat();
  /* Do QZ Tray NGAY luc mo man quay, khong doi toi luc bam In. Do luc bam
     la mat nhip user gesture va bi chan popup - xem ghi chu hai nhip o
     27-in-ngam.js. Khong await: do xong hay chua thi man van ve. */
  if (!posQuay) return go(scrPosChonQuay, true);
  if (!(await posQuaCua(false, conMan))) return;
  if (!posDon && (posDon = posGioTra())) toast('Đã giữ lại giỏ đang làm dở của ca trước.', 4000);
  var nGiaDoi = posDongBoQuay();
  if (nGiaDoi) toast('Bảng giá ' + (posQuay.ten_ngan || posQuay.ma) + ' vừa đổi: ' + nGiaDoi + ' món trong giỏ đã sang giá mới.', 5000);
  /* Dò máy in SAU khi đã biết đứng ở điểm bán nào, và dò lại khi đổi điểm.
     Trước đây dò ngay dòng đầu, tức là trước cả bước chọn quầy, nên mọi máy
     đều nhận về hộp chung mảnh tên máy in của cả ba điểm. */
  inNgamDo(0, posQuay.ma);
  if (!posDon) posDon = posMoi();
  /* TU CHUA MA BILL KHI TIEN TO LECH (anh Viet 01/09/2026).

     Ma bill sinh mot lan luc mo bill. Neu luc do bang tien to chua ve tu
     may chu, hay may quay dang mo tu truoc lan deploy, thi ma sinh ra van
     mang tien to cu VGB du dang dung o Tran Cao Van - dung cai anh Viet
     nhin thay sang 01/09: *"ma chuyen khoan thi lai co chu TCV VGB... ma
     trong don thi lai khong co chu TCV"*.

     Nen moi lan ve man, neu bang tien to DA ve va gio hang con TRONG thi
     sinh lai ma cho dung diem. Chi lam khi gio hang trong: co mon roi la
     khach co the da quet ma QR, doi ma luc do la doi noi dung khach vua
     chuyen. */
  if (posCoBangTienTo() && !posDon.mon.length
      && posTienTo('') !== String(posDon.bill || '').slice(0, 3)) {
    posDon.bill = posMaBill();
  }
  var laApp = posDon.che_do !== 'Tại chỗ' && posDon.che_do !== 'Mang về';
  var nguonThuc = posNguonThuc();
  var dsPt = posDsPt();
  /* Nguon cua san giu lai lua chon cua thu ngan neu no van hop le. Truoc
     day dong nay dat lai o phuong thuc moi lan ve man, nen nguon nao di
     duoc hai phuong thuc thi bam chon xong ve man la mat lua chon. */
  if (laApp) {
    if (dsPt.length === 1) posDon.pt = dsPt[0].v;
    else if (!dsPt.some(function (p) { return p.v === posDon.pt; })) posDon.pt = '';
  }
  /* v1307: cách trả đang giữ mà nguồn này không có thì để TRỐNG cho thu ngân chọn, không tự rơi về
     Tiền mặt. Còn đúng một cách thì chọn luôn. */
  else if (!dsPt.some(function (p) { return p.v === posDon.pt; })) {
    posDon.pt = dsPt.length === 1 ? dsPt[0].v : '';
  }
  /* Khuyen mai moi: so tien giam do MAY CHU tinh, may khach chi hien lai.
     Gio hang doi mot chut la tinh lai ngay, khong de so cu tren man hinh
     roi luc chot ra so khac (anh Viet 11/08/2026). */
  await posTinhKm();
  /* Cong tien SAU khi tinh khuyen mai: qua trong vi cua khach co the vua vao gio (v1218). */
  var tong = posDon.mon.reduce(function (t, m) { return t + m.qty * m.rate; }, 0);
  /* Voucher phan tram bam theo tong bill: them bot mon la so giam tu tinh lai. */
  if (posDon.km) posDon.giam = String(posKmGiam(posDon.km, tong) || '');
  var giamTay = posSoTien(posDon.giam), dua = posSoTien(posDon.dua);
  /* PHÍ GIAO thu của khách. Màn nhập đơn tay bên Sales thu được từ lâu, màn
     quầy thì gửi cứng số 0, nên đơn tại quầy có ship là hoá đơn thiếu đúng
     khoản đó (anh Việt 01/09/2026: mọi tính năng phải có ở mọi màn). */
  var ship = posSoTien(posDon.ship);
  var giamKm = (posDon.kmKq && posDon.kmKq.tong_giam) || 0;
  var giam = giamTay + giamKm;
  /* The hang va tran diem phai tinh tren so tien TRUOC khi tru diem, dung
     nhu may chu lam - xem diem_otp.tran_dung_duoc.
     Phi giao KHONG tinh vao day: no la tien cong van chuyen, khong phai
     gia tri hang, nen khong duoc dung de day khach len hang cao hon. */
  await posTaiThe(tong - giam);
  var giamDiem = (posDon.diemVe && posDon.diemVe.so_tien) || 0;
  var phaiThu = Math.max(0, tong - giam - giamDiem) + ship;
  /* v628 TH1: bill đang hiện mã QR chuyển khoản được giữ trên máy, app tải
     lại thì vẫn mở lại được đúng giỏ và đúng mã bill. Giỏ trống là bỏ dấu
     của mã bill đang mở (thu ngân đã xoá hết món). */
  if (!laApp && posLaCk(posDon.pt) && phaiThu > 0 && posDon.mon.length) posChoCkGhi(posDon, posQuay, phaiThu);
  else if (!posDon.mon.length) posChoCkXoa(posDon.bill);
  var qApp = laApp ? (quyPt(posDon.pt) || {}) : {};
  /* Cùng một bộ khúc html cho hai bố cục: máy tính, iPad ngang xếp hai cột (posxGhep), còn lại
     nối dọc như trước. Nội dung và mã nút chỉ viết một nơi. */
  var rong = posxRong(), kh = {}, html = '';
  function cat(ten) { kh[ten] = html; html = ''; }
  html = '<div class="card" style="padding:8px 14px">' +
    '<div class="hub" data-t="posDoiQuay" style="padding:6px 0;border:none"><div class="ht"><div class="h2">' + (posDiemCuaToi().length === 1 ? 'Điểm bán của bạn' : 'Quầy đang bán · bấm để đổi') + '</div><div class="h1">' + h(posQuay.ten) + '</div></div>' +
    '<div style="text-align:right;flex:none"><div class="h2" style="color:#6b7280">Ngày bán</div><div style="font-weight:700;font-size:14px">' + posNgayVn(today()) + '</div></div>' +
    '<span style="color:#c3c8d4;margin-left:4px">&#8250;</span></div>' +
    (posQuay.gia_rieng && Object.keys(posQuay.gia_rieng).length ? '<div data-posgiarieng="1" style="font-size:13px;color:#166534;padding:0 0 6px">' +
      '<span style="background:#dcfce7;border-radius:999px;padding:2px 9px;font-weight:700">Giá ' + h(posQuay.ten_ngan || posQuay.ma) + '</span> Món có giá riêng tính theo giá điểm này.</div>' : '') +
    '</div>';
  cat('quay');
  if (!posDon.mon.length) html += posChoCkKhoi(posChoCkCua(posQuay.ma, posDon.bill));
  if (posDon.chuyen_tu) {
    html += '<div class="card" style="padding:11px 14px;background:#f0fdf4;border:1.5px solid #bbf7d0;font-size:13px;color:#166534;line-height:1.55">' +
      '<b>Bill lập lại từ ' + h(posDon.chuyen_tu.ma || posDon.chuyen_tu.name) + ' (đã huỷ)</b><br>' +
      'Lưu xong, máy tự chuyển khoản ' + money(posDon.chuyen_tu.tien || 0) + ' đ khách đã trả sang bill này.</div>';
  }
  /* v638: dải "N đơn gọi món tại bàn đang chờ nhận" (66-goi-mon-tai-ban.js),
     vẽ rỗng rồi tự đổ sau mỗi lượt hỏi 15 giây, không bắt màn chờ mạng. */
  html += gmbKhoi();
  cat('bao');
  /* O TO mo danh sach hoa don trong ngay (anh Viet 09/08) - cashier va
     quan ly bam phat vao ngay, khoi phai mo dong chu nho. */
  html += '<div class="card" data-t="posDsBill" style="padding:13px 14px;cursor:pointer;border:1.5px solid #7fe5f6;background:#f4feff">' +
    '<div style="display:flex;align-items:center;gap:10px;pointer-events:none">' +
    '<span style="font-size:24px">📋</span>' +
    '<div style="flex:1;min-width:0"><div style="font-weight:800;font-size:15.5px;color:#0b7c93">Danh sách hoá đơn bán hàng trong ngày</div>' +
    '<div id="posHomNay" style="font-size:12.5px;color:#0b7c93;margin-top:2px">' + h(posHomNayTxt || 'Đang đếm hoá đơn hôm nay...') + '</div></div>' +
    '<span style="color:#0b7c93;font-size:22px">&#8250;</span></div></div>';
  cat('dsBill');
  html += '<div id="posTamKhung">' + posTamKhoi(posTamDs && posTamDs.quay === posQuay.ma ? posTamDs.ds : [], posTamMo) + '</div>';
  cat('tam');
  /* Ca lam viec: mo ca khai tien le, chot ca dem mu. Trang thai doc SAU
     khi man da ve (posCaVe) de khong bat khach cho mot vong API nua.

     MỌI ĐIỂM BÁN ĐỀU CÓ CA, kể cả điểm không có quầy. Anh Việt 01/09/2026:
     *"Bên chỗ màn Sales online em dựng luôn cái mở ca đóng ca đi để đếm
     tiền. Tiền mặt kênh này có tiền shipper thu về, khách vãng lai cũng có
     thể ghé mua chỗ sales online mua mang đi rồi trả tiền mặt."*

     Trước đó khối này chỉ vẽ cho điểm có quầy, vì máy chủ đọc doanh thu ca
     bằng ô quầy trên hoá đơn, mà hoá đơn Sales Online để trống ô đó, nên
     bảng đối soát sẽ báo toàn bộ doanh thu là tiền thừa. Nay máy chủ đọc
     theo ĐIỂM BÁN nên hàng rào này không còn lý do tồn tại. */
  html += '<div class="card" id="posCaKhoi" style="padding:11px 14px">' +
    '<div style="display:flex;align-items:center;gap:10px">' +
    '<span style="font-size:20px">🕐</span>' +
    '<div style="flex:1;min-width:0"><div style="font-weight:800;font-size:14px">Ca làm việc</div>' +
    '<div id="posCaTt" style="font-size:12.5px;color:#98a2b3">Đang xem ca của điểm bán...</div></div>' +
    /* flex:none BAT BUOC. Lop .btn mang width:100%, de nguyen trong mot hang
       flex thi nut nuot tron be ngang va cot chu ben trai bi bop con mot ky
       tu moi dong. Thay tan mat tren site that ngay 21/08/2026. */
    '<button class="btn gh" id="posCaNut" style="margin:0;padding:8px 14px;flex:none;width:auto;display:none"></button>' +
    '</div></div>';
  /* Man hinh phu quay ra phia khach. HTML nam trong 25-man-hinh-khach.js
     de phan nay chi co mot dong, do dung do cua phien khac. */
  html += cfdKhoi();
  cat('ca');
  html += '<div class="sec">Nguồn đơn</div><div class="card" style="padding:12px 14px">' +
    '<div id="posNd" style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px">' + (rong ? posxNguon2(posDsCheDo(), posDon.che_do) : posNutNguon(posDsCheDo(), posDon.che_do)) + '</div>' +
    (laApp ? '<input class="tin" id="posMa" style="margin-top:10px" placeholder="' + h((qApp.nhan || 'Mã đơn bên app') + (qApp.vd ? ' - vd ' + qApp.vd : '')) + '" value="' + h(posDon.ma || '') + '"><div id="posNham"></div>' : '') +
    (posCoSan() ? posNutChup('app', 'Chụp đơn app, tự điền món') : '') +
    '</div>';
  /* So ban: don ngoi tai quan thi waiter nhin so ban tren phieu ma bung
     mon cho dung khach (anh Viet 09/08/2026). Chon xong in len hoa don. */
  cat('nguon');
  /* v647: chip chia theo khu của sơ đồ bàn (posVeSoBan). Bố cục hai cột: ô Khách và ô Bàn cạnh nhau. */
  if (rong) html += posxKhachBan(posDon);
  else if (posDon.che_do === 'Tại chỗ') html += posVeSoBan(posQuay, posDon.so_ban);
  cat('ban');
  html += '<div class="sec">Món trong hoá đơn</div><div class="card" style="padding:6px 14px">' + posAnhKhoiApp(posDon);
  if (!posDon.mon.length) html += '<div class="posx-gio0" style="padding:14px 0;color:#a0a6b4">' + (rong ? 'Chưa có món nào. Chạm món ở bên trái để thêm.' : 'Chưa có món nào. Bấm Thêm món: tìm theo tên, mã hoặc quét mã vạch.') + '</div>';
  /* Anh mon de nhin mat banh la biet dung mon chua; gia don vi nam ngay
     duoi ten, KHONG con duong bam sua gia (gia o quay khong duoc sua tay -
     anh Viet 09/08). Ba nut tru, cong, xoa cung mot kieu vuong 38px. */
  var NUT = 'height:38px;width:38px;flex:none;display:flex;align-items:center;justify-content:center;' +
    'border:1px solid #e5e7eb;background:#fff;border-radius:9px;font-size:19px;line-height:1;padding:0;cursor:pointer';
  posDon.mon.forEach(function (m, i) {
    html += '<div class="posmon" data-mon="' + h(m.item_code) + '" style="display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:9px 0;border-bottom:1px solid #f0f2f6">' +
      (m.anh
        ? '<img src="' + h(rong ? anhNho(m.anh) : m.anh) + '" loading="lazy" style="width:44px;height:44px;flex:none;object-fit:cover;border-radius:9px;border:1px solid #eef0f4" onerror="this.style.display=\'none\'">'
        : '<span style="width:44px;height:44px;flex:none;display:flex;align-items:center;justify-content:center;border-radius:9px;background:#f6f7f9;font-size:22px">🎂</span>') +
      '<div style="flex:1 1 200px;min-width:0"><div class="pm-ten" data-tc-mo="' + i + '" style="font-size:14.5px;line-height:1.25;cursor:pointer">' + h(m.ten) +
      /* Tên ghi trên đơn app nằm ngay dưới tên món đã khớp, để thu ngân so bằng mắt. */
      (m.viet ? '<div style="font-size:13px;font-weight:400;color:#166534;margin-top:2px">Trên đơn: ' + h(m.viet) + '</div>' : '') + '</div>' +
      (posLaPhiGiao(m.item_code)
        ? '<div class="pm-gia" style="color:#b45309;font-size:12px;margin-top:1px">Phí giao: sửa SỐ TIỀN ở ô Phí giao thu của khách bên dưới, không bấm cộng số lượng</div>'
        : '<div class="pm-gia" style="color:#a0a6b4;font-size:12px;margin-top:1px">' + money(m.rate) + (rong ? ' đ x ' + money(m.qty) : ' đ/cái') + (m.qua ? ' · Quà trong ví của khách' : '') + '</div>') +
      /* Tuy chon pha che la CHIP cho to ro (anh Viet 09/08): da chon thi
         chip xanh liet ke, chua chon mon nuoc thi chip nhac bam vao. */
      ((m.tc || []).length
        ? '<div class="pm-tc" style="display:flex;flex-wrap:wrap;gap:5px;margin-top:5px">' +
          m.tc.map(function (x) {
            return '<span data-tc-mo="' + i + '" style="display:inline-block;background:#ccfbf1;color:#0f766e;border:1.5px solid #5eead4;border-radius:999px;padding:3px 11px;font-size:12.5px;font-weight:700;cursor:pointer">' + h(x) + '</span>';
          }).join('') +
          '<span data-tc-mo="' + i + '" style="display:inline-block;background:#fff;color:#6b7280;border:1.5px dashed #cbd5e1;border-radius:999px;padding:3px 10px;font-size:12.5px;cursor:pointer">✎ sửa</span></div>'
        : (m.nhom && ['Trà', 'Cà phê', 'Matcha', 'Cacao', 'Ice Cream - Kem'].indexOf(m.nhom) >= 0
          ? '<div class="pm-tc" style="margin-top:5px"><span data-tc-mo="' + i + '" style="display:inline-block;background:#ecfeff;color:#0b7c93;border:1.5px solid #7fe5f6;border-radius:999px;padding:4px 12px;font-size:12.5px;font-weight:700;cursor:pointer">🧊 Chọn đá / đường</span></div>'
          : '')) +
      /* Ghi chu RIENG cua tung mon (anh Viet 10/08/2026): o ghi chu chung
         ca hoa don khong du - bep khong biet loi dan la cho mon nao. */
      /* Moi ghi chu MOT chip rieng cho de nhin, khong don het vao mot
         chip dai (anh Viet 11/08/2026). */
      '<div class="pm-gc" style="display:flex;flex-wrap:wrap;gap:5px;margin-top:5px">' +
      /* Chip TEN COMBO: mon ra tu combo nao thi mang chip cua combo do, de
         nguoi di lay mon biet gom du bo, va de cuoi ngay dem duoc ban bao
         nhieu bo combo (anh Viet 11/08/2026). */
      (m.combo
        ? '<span style="display:inline-block;background:#ede9fe;color:#5b21b6;border:1.5px solid #c4b5fd;border-radius:999px;padding:4px 12px;font-size:12.5px;font-weight:700">🧺 ' + h(m.combo) + '</span>'
        : '') +
      /* Chip MA DON cua san food app: dong bo tu ma don nhap ben tren, de
         in bill va in tem ra la biet mon nay cua don nao (anh Viet
         11/08/2026). Chip nay may tu dien, khong bam sua duoc. */
      (posMaAppHienTai()
        ? '<span style="display:inline-block;background:#111827;color:#fff;border-radius:999px;padding:4px 12px;font-size:12.5px;font-weight:700">🛵 ' + h(posMaAppHienTai()) + '</span>'
        : '') +
      (m.gc
        ? String(m.gc).split(',').map(function (x) { return x.trim(); }).filter(Boolean).map(function (x) {
          return '<span data-gc-mo="' + i + '" style="display:inline-block;background:#fef3c7;color:#92400e;border:1.5px solid #fcd34d;border-radius:999px;padding:4px 12px;font-size:12.5px;font-weight:700;cursor:pointer">📝 ' + h(x) + '</span>';
        }).join('') +
        '<span data-gc-mo="' + i + '" style="display:inline-block;background:#fff;color:#6b7280;border:1.5px dashed #cbd5e1;border-radius:999px;padding:4px 10px;font-size:12.5px;cursor:pointer">✎ sửa</span>'
        : '<span data-gc-mo="' + i + '" style="display:inline-block;background:#fff;color:#98a2b3;border:1.5px dashed #d7dce5;border-radius:999px;padding:4px 12px;font-size:12.5px;cursor:pointer">📝 Ghi chú món</span>') +
      '</div>' + posNutTach(m, i) + '</div>' +
      /* Cụm số lượng đi chung một hàng: màn hẹp thì cả cụm xuống dòng, không vỡ từng nút. */
      '<div class="pm-dem" style="display:flex;flex-wrap:nowrap;align-items:center;gap:8px;margin-left:auto">' +
      '<button data-bot="' + i + '" style="' + NUT + '">&minus;</button>' +
      '<b style="min-width:22px;text-align:center;font-size:15px">' + money(m.qty) + '</b>' +
      '<button data-cong="' + i + '" style="' + NUT + '">+</button>' +
      '<b class="pm-tien" style="min-width:70px;text-align:right;font-size:15px">' + money(m.qty * m.rate) + '</b>' +
      '<button aria-label="Xoá dòng" data-x="' + i + '" style="' + NUT + ';color:#b3261e;font-size:16px">✕</button></div></div>';
  });
  if (rong) html += '</div>';
  else html += '<div style="padding:10px 0"><button class="btn gh" id="posThem" style="width:100%">➕ Thêm món</button></div></div>';
  cat('gio');
  var ttNo = posDon.pt === 'Công nợ' && !laApp ? posKhoiKhachNo() : '';
    /* BEN DE 01/09/2026: *"cac food app no khong co nut chon phuong thuc,
       khi luu hoa don no de la thanh toan chuyen khoan, cho tien ve"*.

       Truoc day nguon cua san chi hien MOT DONG CHU, khong co nut nao, nen
       khi o phuong thuc bi lech thi khong ai nhin ra va cung khong ai sua
       duoc tai cho. Nay van hien nut y het cac nguon khac. Nguon chi di mot
       phuong thuc thi ra dung mot nut, bam vao khong doi duoc gi - nhung
       cai thu ngan NHIN THAY chinh la cai se ghi so, do moi la diem quan
       trong. May chu van la noi chot (`_kiem_pt`), man hinh khong tu quyet. */
  var ttPt = '<div id="posPt" style="display:grid;grid-template-columns:1fr 1fr;gap:8px">' + posNutPt(dsPt, posDon.pt) + '</div>';
  var ttThem = (laApp
      ? (dsPt.length > 1
          ? '<div style="font-size:12px;color:#6b7280">Đơn ' + h(posDon.che_do) + ' đi được ' + dsPt.length + ' phương thức, chọn đúng cách khách đã trả.</div>'
          : '<div style="font-size:12px;color:#6b7280">Đơn ' + h(posDon.che_do) + ' chỉ đi một phương thức này.</div>')
      : (posLaCk(posDon.pt)
          ? posKhoiQr(posNoiDungCk(posDon.bill, '', posNguonThuc(), posDon.pt), phaiThu, posNguonThuc(), '', posDon.pt)
          : !posDon.pt ? '<div style="font-size:13px;color:#92400e">Chưa chọn cách khách trả.</div>'
          : '<div><div id="posMtcNhan" style="font-size:12px;color:#6b7280;margin-bottom:6px"></div>' +
            '<input class="tin" id="posMtc" placeholder="Mã tham chiếu" value="' + h(posDon.mtc || '') + '">' +
            (posLaThe(posDon.pt) ? posNutChup('the', 'Chụp bill thẻ, tự điền mã') + posAnhKhoiThe(posDon, phaiThu) : '') + '</div>') + '<div id="posNham"></div>');
  var ttGiam = posKhoiKm() +
    '<div><div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:6px">' +
    '<span style="font-size:12.5px;color:#6b7280;font-weight:600">GIẢM GIÁ TAY THÊM (đ)</span></div>' +
    '<input class="tin" id="posGiam" placeholder="0" data-oso="tien" inputmode="numeric" value="' + (giamTay ? money(giamTay) : '') + '"></div>' +
    '<div><div style="font-size:12.5px;color:#6b7280;font-weight:600;margin-bottom:6px">PHÍ GIAO THU CỦA KHÁCH (đ)</div>' +
    '<input class="tin" id="posShip" placeholder="0" data-oso="tien" inputmode="numeric" value="' + (ship ? money(ship) : '') + '"></div>';
    /* HÀNG TẶNG LÀ NGÕ CỤT NẾU KHÔNG NÓI TRƯỚC.

       Nút Hàng tặng vẫn hiện ở đây vì nó là một phương thức thanh toán
       thật, nhưng chỗ khai loại tặng và lý do lại nằm ở màn bill. Lưu xong
       mà không khai thì bill treo Chờ duyệt và không ghi sổ được, thu ngân
       không hiểu vì sao (anh Việt 01/09/2026).

       Nói trước ngay tại đây, và sau khi lưu thì đưa thẳng sang màn bill
       chứ không bắt tự mò. Không chép khối khai sang đây: đơn tặng phải
       qua giám đốc duyệt, để hai cửa khai là hai bản khai lệch nhau. */
  var ttCuoi = (posDon.pt === 'Hàng tặng'
      ? '<div style="padding:9px 11px;background:#fffbeb;border:1px solid #fde68a;' +
        'border-radius:9px;font-size:12.5px;color:#92400e;line-height:1.55">' +
        'Đơn <b>hàng tặng</b> cần khai loại tặng và lý do thì giám đốc mới duyệt ' +
        'được. Bấm Thu tiền xong máy đưa thẳng sang màn khai, khai luôn rồi mới ' +
        'ghi sổ được.</div>'
      : '') +
    (!laApp && posDon.pt === 'Tiền mặt'
      ? '<div><div style="font-size:12.5px;color:#6b7280;font-weight:600;margin-bottom:6px">KHÁCH ĐƯA (đ) - máy tính tiền thối</div>' +
        '<input class="tin" id="posDua" placeholder="0" data-oso="tien" inputmode="numeric" value="' + (dua ? money(dua) : '') + '"></div>'
      : '');
  html += '<div class="sec">Thanh toán</div><div class="card" style="padding:12px 14px;display:grid;gap:10px">' +
    ttNo + ttPt + ttThem + ttGiam + ttCuoi + '</div>';
  cat('tt');
  html += '<div class="sec">Khách (không bắt buộc)</div><div class="card" style="padding:12px 14px;display:grid;gap:10px">' +
    /* O ten khach co GOI Y: go ten, ma, ma so thue hay so dien thoai la
       xo ra danh sach de bam chon (anh Viet 11/08/2026). Chon xong may
       dien luon so dien thoai va gan ho so khach vao hoa don, nho vay
       chuong trinh khuyen mai theo hang khach moi ap duoc. */
    '<div style="position:relative">' +
    (posDon.khach_ma
      ? '<div style="display:flex;align-items:center;gap:8px;background:#f0fdfa;border:1.5px solid #7fe5f6;border-radius:10px;padding:9px 11px;margin-bottom:8px">' +
        '<span style="font-size:17px">👤</span>' +
        '<div style="flex:1;min-width:0"><b style="font-size:14px">' + h(posDon.ten || posDon.khach_ma) + '</b>' +
        '<div style="font-size:11.5px;color:#0b7c93">mã ' + h(posDon.khach_ma) + (posDon.khach_hang ? ' · hạng ' + h(posDon.khach_hang) : '') + '</div></div>' +
        '<button id="posBoKhach" aria-label="Bỏ khách đã chọn" style="border:0;background:transparent;color:#b3261e;font-size:17px;cursor:pointer">✕</button></div>'
      : '') +
    '<input class="tin" id="posTen" placeholder="Tên khách, mã khách, MST hoặc số điện thoại" autocomplete="off" value="' + h(posDon.ten || '') + '">' +
    '<div id="posTenGoi"></div></div>' +
    /* Ba ô này trước đây dính sát nhau không có một khoảng nào, ngón tay to
       là bấm nhầm ô. Đặt khoảng ngay tại đây chứ KHÔNG sửa .tin toàn hệ:
       lớp .tin đang dùng ở 109 chỗ khắp các màn, đổi nó là đổi cả những màn
       không ai yêu cầu và không ai kiểm lại. */
    '<input class="tin" id="posSdt" placeholder="Số điện thoại" inputmode="tel" style="margin-top:12px" value="' + h(posDon.sdt || '') + '">' +
    '<div id="posSdtBao" aria-live="polite">' + posSdtBaoHtml() + '</div>' +
    '<input class="tin" id="posGhiChu" placeholder="Ghi chú bill: gói quà, để lạnh, giao lầu 2..." style="margin-top:12px" value="' + h(posDon.ghi_chu || '') + '">' +
    '</div>';
  /* Hang, so diem hien co, so diem se tich, va o tru tien bang diem.
     Toan bo khoi nay dung o 13-khuyen-mai.js (anh Viet 19/08/2026). */
  html += posVeThe();
  /* Khach can hoa don cong ty thi dien ngay tai quay - nhap MST la may tu
     tra ten va dia chi (giong man Doanh thu Sales). Khong dien o day thi
     khach van quet duoc QR cuoi bill giay de tu dien sau. */
  var xin2 = 'width:100%;box-sizing:border-box;padding:10px 11px;border:1.5px solid #e5e7eb;border-radius:9px;font-size:14px;font-family:inherit';
  html += '<div class="card" style="padding:12px 14px;margin-top:10px">' +
    '<div id="posXhMo" style="display:flex;align-items:center;gap:8px;cursor:pointer"><span style="font-size:17px">🧾</span>' +
    '<div style="flex:1"><b style="font-size:14px">Khách cần hoá đơn công ty?</b><div style="font-size:12px;color:#98a2b3">Sau khi lưu bill, mở Thông tin xuất hoá đơn để tạo link gửi khách hoặc dùng QR cuối bill</div></div>' +
    '<span style="color:#c3c8d4;font-size:18px">' + (posDon.xhd_mo ? '▾' : '▸') + '</span></div>' +
    (posDon.xhd_mo
      ? '<div style="display:grid;gap:8px;margin-top:10px">' +
        '<input id="posXhMst" placeholder="Mã số thuế: 10 số công ty, 12 số hộ kinh doanh, chi nhánh gõ cả dấu gạch" value="' + h(posDon.xh.mst) + '" style="' + xin2 + '">' +
        '<div style="font-size:13px;color:#475467;line-height:1.5">' + XHD_NHAC_MST + '</div>' +
        '<input id="posXhTen" placeholder="Tên công ty hoặc cơ quan trên hoá đơn" value="' + h(posDon.xh.ten) + '" style="' + xin2 + '">' +
        '<textarea id="posXhDc" rows="2" placeholder="Địa chỉ trên hoá đơn" style="' + xin2 + '">' + h(posDon.xh.dc) + '</textarea>' +
        '<input id="posXhEmail" placeholder="Email nhận hoá đơn" value="' + h(posDon.xh.email) + '" style="' + xin2 + '">' +
        '<div id="posXhBao" style="font-size:12px;color:#6b7280"></div></div>'
      : '') +
    '</div>';
  cat('khach');
  html += '<div class="card" style="padding:12px 14px;display:grid;gap:6px;margin-top:10px">' +
    '<div style="display:flex;justify-content:space-between;color:#5a6070"><span>Tạm tính</span><span>' + money(tong) + ' đ</span></div>' +
    (((posDon.kmKq && posDon.kmKq.ap) || []).map(function (a) {
      return '<div style="display:flex;justify-content:space-between;color:#0f766e"><span>' + h(a.ten) + '</span><span>&minus;' + money(a.giam) + ' đ</span></div>';
    }).join('')) +
    (giamTay ? '<div style="display:flex;justify-content:space-between;color:#b45309"><span>Giảm giá tay</span><span>&minus;' + money(giamTay) + ' đ</span></div>' : '') +
    (giamDiem ? '<div style="display:flex;justify-content:space-between;color:#0369a1"><span>Trừ ' + money(posDon.diemVe.so_diem) + ' điểm thành viên</span><span>&minus;' + money(giamDiem) + ' đ</span></div>' : '') +
    (ship ? '<div style="display:flex;justify-content:space-between;color:#5a6070"><span>Phí giao</span><span>+' + money(ship) + ' đ</span></div>' : '') +
    '<div style="display:flex;justify-content:space-between;font-size:19px"><b>PHẢI THU</b><b>' + money(phaiThu) + ' đ</b></div>' +
    (!laApp && posDon.pt === 'Tiền mặt' && dua ? '<div style="display:flex;justify-content:space-between;color:' + (dua >= phaiThu ? '#0f766e' : '#b3261e') + '"><span>Khách đưa ' + money(dua) + ' đ</span><b>' + (dua >= phaiThu ? 'Thối ' + money(dua - phaiThu) : 'Còn thiếu ' + money(phaiThu - dua)) + ' đ</b></div>' : '') +
    '</div>';
  /* In bill tam tinh (y Felix): khach dat qua sale hoac ban thanh toan
     chung cuoi buoi - in phieu giu mon kem QR, cashier chot sau. Don app
     thi khong co khai niem tam tinh. */
  var footer = (laApp ? '' : '<button class="btn gh" id="posTam" style="flex:0 0 34%;margin:0">🖨 Tạm tính</button>') +
    /* Don food app: khach da tra tien cho app roi, app dang giu, quay
       khong thu dong nao ca. Dung chu "Thu tien" o day la de nhan vien
       hieu nham va de khach dung tai quay hieu nham (Felix 19/08/2026). */
    '<button class="btn" id="posLuu" style="flex:1;margin:0">' +
    (laApp ? '🧾 Lưu hoá đơn ' : '💰 Thu tiền ') + money(phaiThu) + ' đ</button>';
  cat('tong');
  footer = '<div style="display:flex;gap:8px">' + footer + '</div>';
  if (rong) {
    kh.chan = footer; kh.pt = ttPt; kh.giam = ttGiam;
    kh.tt = ttNo + ttThem + ttCuoi;
    kh.nhanGiam = giam ? 'Đang giảm ' + money(giam) + ' đ' + (ship ? ' · phí giao ' + money(ship) + ' đ' : '') : (ship ? 'Phí giao ' + money(ship) + ' đ' : '');
    kh.nhanKhach = [posDon.ten || posDon.sdt || '', posDon.ghi_chu || '', posDon.xhd_mo ? 'hoá đơn công ty' : ''].filter(Boolean).join(' · ');
    html = posxGhep(kh, dsPt, posDon.pt);
  } else {
    html = kh.quay + kh.bao + kh.dsBill + kh.tam + kh.ca + kh.nguon + kh.ban + kh.gio + kh.tt + kh.khach + kh.tong;
  }
  var giuPosx = posxTruocVe();
  var b = frame('Tính tiền · ' + (posQuay.ma || ''), html, { footer: rong ? '' : footer,
    /* Cất số đang gõ, đọc lại cấu hình bán hàng và bảng giá. Đọc xong mới thay bản đang
       dùng: mất mạng thì quầy vẫn bán tiếp bằng bản cũ. Giỏ hàng giữ nguyên. */
    taiLai: async function () {
      var man = S.stack[S.stack.length - 1];
      var c = await api('vagabond.ban_hang.cau_hinh_ban_hang', {});
      if (S.stack[S.stack.length - 1] !== man) return;
      CFGBH = c; CFGBH_LUC = Date.now();
      posDoc(); return render();
    } });
  posxSauVe(rong, giuPosx);
  if (!laApp && !posLaCk(posDon.pt)) veOMtc(posDon.pt, 'posMtc', 'posMtcNhan');
  posNhamVe();
  posDemHomNay();
  posCaVe();
  cfdGan();
  gmbBatDau(posCoQuay() ? posQuay.ma : '');
  /* Noi cac nut cua khoi diem. Truyen ham ve lai man de moi nhanh khoi
     phai tu goi go(scrPosQuay, true) - de quen mot cho la man hinh dung im
     sau khi bam. */
  posGanTruDiem(function () { posDoc(); go(scrPosQuay, true); });
  b.addEventListener('click', function (e) {
    if (posAnhBam(e)) return;
    if (e.target.closest('[data-t="posDoiQuay"]')) {
      /* v631: tài khoản chỉ đứng một điểm thì không có điểm nào khác để đổi. */
      if (posDiemCuaToi().length === 1) return toast('Tài khoản của bạn đứng điểm ' + posQuay.ten + '. Cần đứng điểm khác thì nhờ quản lý khai ở Cài đặt, Điểm bán.', 4200);
      posDoc(); posQuay = null; posHomNayTxt = null; return go(scrPosChonQuay, true);
    }
    if (e.target.closest('[data-t="posDsBill"]')) { posDoc(); posDsNgay = null; return go(scrPosDs); }
    var t;
    t = e.target.closest('[data-tam]');
    if (t) { posDoc(); var tenTam = t.getAttribute('data-tam'); return go(function () { return scrPosBill(tenTam); }); }
    if (e.target.closest('[data-tammo]')) { posTamMo = !posTamMo; return posTamVe(); }
    t = e.target.closest('[data-ckmo]');
    if (t) {
      var x = posChoCkDoc()[t.getAttribute('data-ckmo')];
      if (!x || !x.don) return toast('Bill này không còn trên máy.');
      posDon = x.don;
      return go(scrPosQuay, true);
    }
    t = e.target.closest('[data-ckbo]');
    if (t) {
      var maBo = t.getAttribute('data-ckbo');
      return confirmSheet('Bỏ bill ' + maBo + '?',
        'Khách đã chuyển khoản rồi thì đừng bỏ: bấm Mở lại bill để lưu cho khớp tiền. Bỏ rồi thì khoản tiền này chỉ còn gắn được bằng nút Dò tiền.',
        'Bỏ bill này', true).then(function (ok) { if (ok) { posChoCkXoa(maBo); go(scrPosQuay, true); } });
    }
    t = e.target.closest('[data-nd]');
    if (t) { posDoc(); posDon.che_do = t.getAttribute('data-nd'); return go(scrPosQuay, true); }
    t = e.target.closest('[data-cong]');
    if (t) { posDoc(); posDon.mon[+t.getAttribute('data-cong')].qty += 1; return go(scrPosQuay, true); }
    t = e.target.closest('[data-bot]');
    if (t) {
      posDoc();
      var i = +t.getAttribute('data-bot');
      posDon.mon[i].qty -= 1;
      if (posDon.mon[i].qty <= 0) posDon.mon.splice(i, 1);
      return go(scrPosQuay, true);
    }
    t = e.target.closest('[data-x]');
    if (t) { posDoc(); posDon.mon.splice(+t.getAttribute('data-x'), 1); return go(scrPosQuay, true); }
    t = e.target.closest('[data-ban]');
    if (t) { posDoc(); posDon.so_ban = t.getAttribute('data-ban') || ''; return go(scrPosQuay, true); }
    t = e.target.closest('[data-tc-mo]');
    if (t) { posDoc(); return posMoTuyChon(+t.getAttribute('data-tc-mo')); }
    t = e.target.closest('[data-tach]');
    if (t) { posDoc(); return posTachRoiChon(posDon.mon, +t.getAttribute('data-tach')); }
    t = e.target.closest('[data-gc-mo]');
    if (t) { posDoc(); return posMoGhiChuMon(+t.getAttribute('data-gc-mo')); }
  });
  var nDo = document.querySelector('[data-dotien]');
  if (nDo) nDo.onclick = function () { posDoc(); posSheetDoTien(phaiThu, ''); };
  var ptw = document.getElementById('posPt');
  if (ptw) ptw.querySelectorAll('.ptc').forEach(function (c) {
    c.onclick = function () { posDoc(); posDon.pt = c.getAttribute('data-pt'); posxPtMo = false; posxToiTt = true; go(scrPosQuay, true); };
  });
  ['posGiam', 'posDua'].forEach(function (id) {
    var o = document.getElementById(id);
    if (o) o.onblur = function () { posDoc(); go(scrPosQuay, true); };
  });
  var nThem = document.getElementById('posThem');
  if (nThem) nThem.onclick = posThemMon;
  posTaiSan();
  document.getElementById('posLuu').onclick = posLuuDon;
  var nTam = document.getElementById('posTam');
  if (nTam) nTam.onclick = posInTamTinh;
  var nCn = document.getElementById('posChonKhachNo');
  if (nCn) nCn.onclick = posSheetKhachNo;
  var nCnBo = document.getElementById('posBoKhachNo');
  if (nCnBo) nCnBo.onclick = function () { posDoc(); posDon.khach_no = null; go(scrPosQuay, true); };
  posNoiKm();
  posNoiTimKhach();
  /* Go xong ma don san food app thi ve lai man de chip ma don hien ngay
     tren tung mon (anh Viet 11/08/2026). */
  var nMtc = document.getElementById('posMtc');
  if (nMtc) nMtc.onchange = function () { posDoc(); posNhamVe(); };
  var nMa = document.getElementById('posMa');
  if (nMa) nMa.onchange = function () { posDoc(); go(scrPosQuay, true); };
  var xhMo = document.getElementById('posXhMo');
  if (xhMo) xhMo.onclick = function () { posDoc(); posDon.xhd_mo = !posDon.xhd_mo; go(scrPosQuay, true); };
  var xhMst = document.getElementById('posXhMst');
  if (xhMst) xhMst.onblur = async function () {
    var so = (xhMst.value || '').replace(/[^0-9]/g, '');
    var bao = document.getElementById('posXhBao');
    /* 12 so la so dinh danh ca nhan cua chu ho kinh doanh, hop le tu
       01/07/2025 theo dieu 5 Thong tu 86/2024/TT-BTC. */
    if (so.length !== 10 && so.length !== 12 && so.length !== 13) {
      if (bao) bao.textContent = so ? 'Mã số thuế phải 10 số (công ty), 12 số (hộ kinh doanh) hoặc 13 số (chi nhánh).' : '';
      return;
    }
    if (bao) bao.textContent = 'Đang tra mã số thuế...';
    try {
      var kq = await api('vagabond.api.tra_mst', { mst: so });
      var t = document.getElementById('posXhTen'), dc = document.getElementById('posXhDc');
      if (kq && kq.ok) {
        if (t && !t.value.trim()) t.value = kq.ten || '';
        if (dc && !dc.value.trim()) dc.value = kq.dia_chi || '';
        /* Cổng tra cứu trả về tên chỉ có loại hình pháp lý. Đã xảy ra thật
           ngày 22/08/2026, tờ hoá đơn 10901 mang tên "CÔNG TY CỔ PHẦN". */
        if (kq.nghi_thieu) {
          if (bao) { bao.textContent = '⚠️ ' + (kq.canh_bao || 'Hệ thống nghi ngờ tên công ty bị thiếu. Vui lòng kiểm tra lại thông tin!'); bao.style.color = '#b45309'; bao.style.fontWeight = '700'; }
          if (t) { t.style.borderColor = '#f59e0b'; t.focus(); }
          toast('Tên công ty tra về bị thiếu, vui lòng kiểm tra lại!', 6000);
        } else {
          if (t) t.style.borderColor = '';
          if (bao) { bao.textContent = 'Tra được: ' + (kq.ten || ''); bao.style.color = ''; bao.style.fontWeight = ''; }
        }
      } else if (bao) bao.textContent = 'Không tra được mã này, vui lòng điền tay.';
    } catch (e) { if (bao) bao.textContent = 'Không tra được mã này, vui lòng điền tay.'; }
  };
  ['posGhiChu'].forEach(function (id) {
    var o = document.getElementById(id);
    if (o) o.onblur = function () { posDoc(); };
  });
  /* Chuyen khoan dang cho tien: poll SePay de bao ngay khi tien ve. */
  if (!laApp && posLaCk(posDon.pt) && phaiThu > 0 && posSepayNhan < phaiThu - 1) posPollBat(posDon.bill, phaiThu);
  /* Man hinh khach bam theo man nay: moi lan ve lai la mot lan day. */
  /* LY DO GIAM GIA, tinh O DAY chu khong ben man hinh khach.

     Anh Viet 01/09/2026 chon: man hinh khach KHONG bay ten, so dien thoai,
     hang the hay so diem cua khach, vi no quay thang ra hang nguoi dang xep
     hang. Thay vao do chi noi cho khach biet phan giam nay den TU DAU.

     Vi sao tinh o day: tep 25-man-hinh-khach.js bi ca kiem soi tung chu,
     no khong duoc phep nhac den mot o rieng tu nao cua don. Nen ben nay doc
     cac o do roi chi chuyen sang mot NHAN NGAN, khong chuyen du lieu goc.
     Nhan cung khong duoc mang ten hang the: noi "thanh vien" thi khong ai
     doan duoc khach nay hang gi. */
  cfdDay(posDon, posQuay, phaiThu, nguonThuc, laApp, posLyDoGiam());
}
/* v1114 (quầy báo 27/12/2026, tránh bỏ sót khách): bill đang Tạm tính nằm ngay trên màn Tính tiền, bấm là mở
   bill để thu. Bàn lâu nhất đứng đầu vì khách đó dễ bị quên nhất; bill các ngày trước còn treo đứng trên cùng,
   kèm ngày. Quá 5 bill thì gập, còn nút mở hết. Dữ liệu lấy chung lượt đếm hoá đơn, không gọi thêm. THUẦN. */
var POS_TAM_DAU = 5, posTamMo = false;
function posTamGom(kq) {
  var theoGio = function (a, b) { return String(a.creation || '') < String(b.creation || '') ? -1 : 1; };
  var nay = ((kq && kq.bill) || []).filter(function (r) { return r.vgb_tam_tinh && !r.vgb_huy && Number(r.docstatus) === 0; }).sort(theoGio);
  return ((kq && kq.tam_cu) || []).map(function (r) { return Object.assign({ cu: 1 }, r); }).sort(theoGio).concat(nay);
}
function posTamKhoi(ds, moHet) {
  if (!ds || !ds.length) return '';
  var tong = ds.reduce(function (t, r) { return t + (Number(r.grand_total) || 0); }, 0);
  var hien = moHet ? ds : ds.slice(0, POS_TAM_DAU);
  return '<div class="card" style="display:flex;flex-direction:column;padding:12px 14px;background:#fffbeb;border:1.5px solid #fde68a">' +
    '<div style="font-size:14.5px;font-weight:700;color:#92400e">🕐 ' + ds.length + ' bill tạm tính chưa thu · ' + money(tong) + ' đ</div>' +
    hien.map(function (r, i) {
      var k = khachTrenDon(r), ban = String(r.vgb_so_ban || '').trim();
      /* Bill gọi QR chưa có khách thật mang tên "Khách bàn 8": đã có số bàn thì không lặp. */
      var ten = k.ten && !/^Khách (lẻ|bán lẻ|bàn )/.test(k.ten) ? k.ten : '';
      var gio = String(r.creation || '').slice(11, 16), ng = String(r.posting_date || r.creation || '').slice(0, 10).split('-');
      return '<div data-tam="' + h(r.name) + '" role="button" tabindex="0" data-phim="1" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:44px;padding:8px 0;cursor:pointer;' + (i ? 'border-top:1px solid #fdecc0' : '') + '">' +
        '<div style="flex:1;min-width:0"><div style="font-size:14.5px;font-weight:600;color:#101828;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' +
        h([ban ? 'Bàn ' + ban : '', ten].filter(Boolean).join(' · ') || k.ten || 'Khách lẻ') + '</div>' +
        '<div style="font-size:13px;color:#667085;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">' +
        (r.cu ? '<b style="color:#b42318">Từ ngày ' + h(ng[2] + '/' + ng[1]) + '</b> · ' : '') + h(gio) + ' · ' + h(r.custom_nguon || r.custom_pancake_display_id || r.name) + '</div></div>' +
        '<b style="flex:none;font-size:14.5px;color:#101828">' + money(r.grand_total || 0) + ' đ</b><span style="flex:none;color:#92400e;font-size:20px">&#8250;</span></div>';
    }).join('') +
    (ds.length > POS_TAM_DAU ? '<button type="button" class="btn gh" data-tammo="1" style="margin:6px 0 0;width:100%;min-height:44px;font-size:14px">' +
      (moHet ? 'Thu gọn' : 'Xem cả ' + ds.length + ' bill tạm tính') + '</button>' : '') + '</div>';
}
function posTamVe() {
  var o = document.getElementById('posTamKhung');
  if (o) o.innerHTML = posTamKhoi(posTamDs && posQuay && posTamDs.quay === posQuay.ma ? posTamDs.ds : [], posTamMo);
}
async function posDemHomNay() {
  if (!posQuay) return;
  var maQ = posQuay.ma;
  try {
    var kq = await api('vagabond.ban_hang.pos_ds_bill', { quay: posQuay.ma || '' });
    /* Đổi quầy trong lúc chờ: câu trả lời của quầy cũ không được đè lên quầy đang đứng. */
    if (!posQuay || posQuay.ma !== maQ) return;
    posTamDs = { quay: maQ, ds: posTamGom(kq) };
    posTamVe();
    /* Bill da huy khong phai tien: dong nay la cho thu ngan nhin nhieu nhat
       trong ngay, lech voi Chot ca la sinh chuyen cai nhau luc giao ca. */
    var ds = ((kq && kq.bill) || []).filter(function (r) { return !r.vgb_huy; });
    var tong = 0, tam = 0, chua = 0, xong = 0;
    ds.forEach(function (r) {
      tong += r.grand_total || 0;
      if (r.docstatus === 1) xong++;
      else if (r.vgb_tam_tinh) tam++;
      else chua++;
    });
    posHomNayTxt = 'Hôm nay ' + ds.length + ' hoá đơn · ' + money(tong) + ' đ · ' +
      (tam ? '🕐 ' + tam + ' tạm tính · ' : '') +
      (chua ? '📄 ' + chua + ' chưa ghi sổ · ' : '') +
      '✅ ' + xong + ' đã ghi sổ.';
  } catch (e) { if (!posQuay || posQuay.ma !== maQ) return; posHomNayTxt = ''; }
  var o = document.getElementById('posHomNay');
  if (o) o.textContent = posHomNayTxt;
}
/* v1047 (hai chi nhánh báo "chọn món vẫn chậm" 25/12/2026): trước đây bấm Thêm món thì app hỏi
   máy chủ số còn, xong mới hỏi combo, xong mới mở bảng, và trong lúc chờ màn không báo gì. Mạng
   hay máy chủ khựng vài giây là nút Thêm món như bị đơ. Nay danh mục, số còn, combo được tải sẵn
   khi mở màn Tính tiền; bấm là bảng mở ngay bằng số đang có, số mới về thì cập nhật tại chỗ. */
var posKhoCho = {}, posKhoSo = {}, POS_KHO_TUOI = 20000, posMonCho = null;

/* Tải một nguồn số của bảng Chọn món. Hai lượt cùng khoá đang chờ thì dùng chung một lời gọi. */
function posKhoTai(khoa, ham, thamSo, doc) {
  if (posKhoCho[khoa]) return posKhoCho[khoa];
  posKhoCho[khoa] = api(ham, thamSo).then(function (r) {
    posKhoSo[khoa] = { luc: Date.now(), gt: doc(r) };
  }, function () {
    /* Không đọc được thì bỏ số cũ: im lặng đúng hơn là bày số có thể đã sai. */
    delete posKhoSo[khoa];
  }).then(function () { delete posKhoCho[khoa]; });
  return posKhoCho[khoa];
}
function posKhoaCon(q) { return 'con|' + q; }
function posKhoaCombo(q, nguon) { return 'combo|' + q + '|' + nguon; }
function posTaiCon(q) {
  return q ? posKhoTai(posKhoaCon(q), 'vagabond.kiem_kho.con_lai', { diem: q }, function (r) { return r || {}; }) : Promise.resolve();
}
function posTaiCombo(q, nguon) {
  return posKhoTai(posKhoaCombo(q, nguon), 'vagabond.khuyen_mai.ds_combo', { quay: q, nguon: nguon }, function (r) { return (r && r.combo) || []; });
}
function posTaiMon() {
  if (dsItemsCache) return Promise.resolve();
  if (posMonCho) return posMonCho;
  posMonCho = (async function () {
    var ds = await getList('Item', { filters: { is_sales_item: 1, disabled: 0, item_group: ['not in', ['Nguyên vật liệu Thô', 'Bán thành phẩm Bánh', 'Bán thành phẩm Nước', 'Nhân bán thành phẩm', 'Công cụ Dụng cụ', 'Bao bì', 'Văn phòng phẩm', 'Tài sản Cố định']] }, fields: ['name', 'item_name', 'image', 'standard_rate', 'item_group'], limit_page_length: 0, order_by: 'item_name' });
    try {
      var bc = await getList('Item Barcode', { parent: 'Item', fields: ['parent', 'barcode'], limit_page_length: 0 });
      var bcm = {};
      (bc || []).forEach(function (r) { bcm[r.parent] = (bcm[r.parent] ? bcm[r.parent] + ' ' : '') + r.barcode; });
      ds.forEach(function (x) { x.ma_vach = bcm[x.name] || ''; });
    } catch (e2) { /* khong doc duoc barcode thi van tim theo ma */ }
    dsItemsCache = ds;
  })();
  var xong = function () { posMonCho = null; };
  posMonCho.then(xong, xong);
  return posMonCho;
}
/* Gọi khi vẽ màn Tính tiền, không chờ: màn vẽ lại sau mỗi thao tác nên nguồn còn tươi thì thôi. */
function posTaiSan() {
  var q = (posQuay && posQuay.ma) || '', nguon = posNguonThuc();
  function cu(k) { return !posKhoSo[k] || Date.now() - posKhoSo[k].luc > POS_KHO_TUOI; }
  if (cu(posKhoaCon(q))) posTaiCon(q);
  if (cu(posKhoaCombo(q, nguon))) posTaiCombo(q, nguon);
  anhNhoTai();
  posTaiMon().catch(function () { });
}

async function posThemMon() {
  posDoc();
  await cfgBanHang();
  posDongBoQuay();
  if (!dsItemsCache) {
    busy(true);
    try { await posTaiMon(); }
    catch (e) { busy(false); return toast('Không tải được danh mục món'); }
    busy(false);
  }
  var nguonMon = posNguonMon();
  var bang = posSheetMon(nguonMon.ds(), nguonMon.chon, function () { go(scrPosQuay, true); }, nguonMon.dem);
  nguonMon.tai(bang.capNhat);
}

/* THUẦN. Món có lên bảng chọn món ở quầy không (anh Việt 01/01/2027: bánh mã sỉ Oshima, Ravie "lung tung
   hết cả vẫn còn hiển thị", "phải làm gọn lại hết cái màn hiển thị đấy đi").
   2: bánh sỉ (BAWS), không bán ở quầy. 1: không bày sẵn, gõ tên hoặc mã vẫn ra: chưa có giá, việc không bán
   tại quầy, dòng chọn màu bánh, phụ thu, bánh trung thu ngoài mùa (tháng 7 tới tháng 10). 0: bày. */
var POS_NHOM_AN = ['Dịch vụ', 'Event - Catering', 'Khoá học Sonneto', 'Uncategory', 'Chưa phân loại'];
function posMonAn(ma, ten, nhom, gia, thang) {
  if (/^BAWS/i.test(ma || '') || nhom === 'Bánh Wholesale') return 2;
  if (!gia || POS_NHOM_AN.indexOf(nhom) >= 0 || /^(bánh test|chọn bánh màu)/i.test(ten || '')) return 1;
  if (nhom === 'Dịch vụ Bán hàng' && !posLaPhiGiao(ma)) return 1;
  return /^(bánh )?trung thu/i.test(ten || '') && (thang < 7 || thang > 10) ? 1 : 0;
}
/* THUẦN. Bỏ bánh sỉ, đánh dấu món không bày sẵn, xếp theo thứ tự nhóm bán ở quầy (trong nhóm giữ thứ tự tên). */
function posDonMon(ds, thang) {
  var ra = [], nhoms = [];
  ds.forEach(function (it) {
    var a = it.combo ? 0 : posMonAn(it.value, it.label, it.nhom, it.gia, thang);
    if (a === 2) return;
    if (a) it.an = 1;
    if (nhoms.indexOf(it.nhom) < 0) nhoms.push(it.nhom);
    ra.push(it);
  });
  nhoms = posXepNhom(nhoms);
  return ra.map(function (it, i) { return { it: it, i: i, n: nhoms.indexOf(it.nhom) }; })
    .sort(function (a, b) { return a.n - b.n || a.i - b.i; }).map(function (x) { return x.it; });
}
/* Chip nhóm: nhóm chỉ toàn món không bày sẵn thì không có chip. */
function posNhomBay(ds) {
  var n = [];
  ds.forEach(function (it) { if (it.nhom && !it.an && n.indexOf(it.nhom) < 0) n.push(it.nhom); });
  return posXepNhom(n);
}

/* MỘT nguồn món cho cả hai chỗ chọn món: bảng Chọn món (điện thoại) và lưới ô ảnh (máy tính).
   ds(): danh sách kèm giá, số còn, combo; chon(món): thêm vào giỏ, trả số lượng mới; dem(mã): số đang
   có trong giỏ; tai(hàm): đọc lại số còn và combo, về lúc nào gọi hàm lúc đó. */
function posNguonMon() {
  var nghe = null;
  var quay = (posQuay && posQuay.ma) || '', nguon = posNguonThuc();
  /* So con lai tren quay, doc tu bang Kiem kho cua chinh diem nay (anh Viet
     02/09/2026: "so co the ban nay se hien thi sang man tinh tien luon ke ben
     moi mon khi ma thu ngan tim mon de bam cho khach de biet mon do con hay
     khong"). Mon khong nam trong bang kiem kho thi KHONG co chip - im lang
     dung hon la ghi "het" cho mot mon khong ai theo doi ton. */
  var kCon = posKhoaCon(quay), kCombo = posKhoaCombo(quay, nguon), dsCombo = [];
  /* Combo nam ngay trong bang chon mon, nhom "Combo" xep dau tien (anh
     Viet 11/08/2026). Bam mot combo la may RA no thanh cac mon thanh phan
     do vao gio, moi mon mang chip ten combo de nguoi di lay mon biet no
     thuoc combo nao. */
  function dsMon() {
    var posConLai = (posKhoSo[kCon] || {}).gt || {};
    dsCombo = (posKhoSo[kCombo] || {}).gt || [];
    var anh = {}, mon = dsItemsCache || []; mon.forEach(function (x) { if (x.image) anh[x.name] = x.image; });
    var oCombo = dsCombo.map(function (c) {
      /* Combo chưa có ảnh riêng thì mượn ảnh món đầu tiên có ảnh trong combo. */
      var muon = (c.dong || []).filter(function (d) { return anh[d.item_code]; })[0];
      return {
        value: '@CB@' + c.name, label: '🧺 ' + c.ten, icon: '🧺', img: c.anh || (muon ? anh[muon.item_code] : ''),
        gia: c.gia_combo, nhom: NHOM_COMBO, combo: c, khong_dung: !c.dung_duoc,
        phu: !c.dung_duoc ? (c.ly_do || 'Combo hiện chưa áp dụng') : comboMoTa(c) + ' · ' + money(c.gia_combo) + ' đ, tiết kiệm ' + (c.co_nhom ? 'từ ' : '') + money(c.tiet_kiem) + ' đ',
        tim: c.name + ' combo'
      };
    });
    return posDonMon(oCombo.concat(mon.map(function (x) {
      var giaQ = posGiaMon(x, posQuay), rieng = giaQ !== (+x.standard_rate || 0);
      return { value: x.name, label: x.item_name, icon: '🎂', img: x.image || '', gia: giaQ, nhom: x.item_group || '', phu: (giaQ ? money(giaQ) + ' đ' + (rieng ? ' (giá ' + (posQuay.ten_ngan || posQuay.ma) + ')' : '') : 'chưa có giá') + ' · ' + x.name, tim: x.name + ' ' + (x.ma_vach || ''), con: (Object.prototype.hasOwnProperty.call(posConLai, x.name) ? posConLai[x.name] : null) };
    })), new Date().getMonth() + 1);
  }
  function chon(o) {
    if (o.combo) { return posBamCombo(o.combo); }
    if (/^KMCB/i.test(o.value || '')) {
      var cbHang = dsCombo.find(function (c) { return c.ma_hang === o.value; });
      if (cbHang) return posBamCombo(cbHang);
      if (posKhoCho[kCombo]) { toast('Đang tải combo, bấm lại sau giây lát.'); return 0; }
      if (!posKhoSo[kCombo]) { posTaiCombo(quay, nguon).then(capNhat); toast('Chưa tải được combo, máy đang tải lại. Bấm lại sau giây lát.'); return 0; }
      toast('Combo chưa có cấu hình đang bật cho điểm bán này. Nhờ quản lý khai món trong Khuyến mãi - combo.');
      return 0;
    }
    /* PHI GIAO khong phai mon dem cai (Loan Anh 18/09/2026): chon "Phi Dich
       Vu Van Chuyen" tu danh muc thi may hoi SO TIEN va ghi vao o Phi giao
       thu cua khach, khong them dong 1.000 d roi bam cong so luong. Vao so
       la mot dong qty 1 dung so tien, hoa don dien tu moi dung. May chu cung
       tu gom lai (phi_giao.gom) neu man nao gui kieu cu. */
    if (posLaPhiGiao(o.value)) { posHoiPhiGiao(); return 0; }
    var i = posDongCong(posDon.mon, o.value);
    if (i >= 0) { posDon.mon[i].qty += 1; return posSlMon(posDon.mon, o.value); }
    /* Gia o quay khong duoc sua tay: mon chua co gia ban thi bao Sales dat
       gia trong danh muc, chu khong go tay tai quay (anh Viet 09/08). */
    if (!o.gia) { toast('Món ' + o.label + ' chưa có giá bán trong danh mục. Nhờ Sales đặt giá rồi bấm lại.', 4500); return 0; }
    posDon.mon.push({ item_code: o.value, ten: o.label, qty: 1, rate: o.gia, anh: o.img || '', nhom: o.nhom, tc: [], gc: '' });
    return posSlMon(posDon.mon, o.value);
  }
  function dem(ma) {
    var q = 0;
    if (String(ma).indexOf('@CB@') === 0) {
      var mc = String(ma).slice(4);
      (posDon.combo || []).forEach(function (c) { if (c.ma === mc) q = c.so_bo; });
      return q;
    }
    return posSlMon(posDon.mon, ma);
  }
  /* Mỗi nguồn về lúc nào cập nhật lúc đó, nguồn chậm không giữ nguồn nhanh. */
  function capNhat() { if (nghe) nghe(dsMon()); }
  return {
    ds: dsMon, chon: chon, dem: dem,
    tai: function (ham) { nghe = ham; posTaiCon(quay).then(capNhat); posTaiCombo(quay, nguon).then(capNhat); }
  };
}


/* Chip "con N" hoac "het" canh ten mon o o tim mon.

   null nghia la mon nay khong nam trong bang Kiem kho cua quay, tuc khong ai
   dang dem ton cho no - khong ve chip. So 0 va so am thi CO ve, vi do la
   thong tin thu ngan can nhat: so am la da ban lo hon so nhap, phai bao quan
   ly chu khong phai giau di. */
function posChipCon(n) {
  if (n === null || n === undefined) return '';
  var het = n <= 0;
  return '<span style="display:inline-block;margin-left:6px;padding:1px 7px;border-radius:999px;'
    + 'font-size:11px;font-weight:700;vertical-align:1px;'
    + (het ? 'background:#fef2f2;color:#b91c1c;border:1px solid #fecaca' : 'background:#f0fdfa;color:#0f766e;border:1px solid #99d5cf')
    + '">' + (het ? (n < 0 ? 'hết (' + n + ')' : 'hết') : 'còn ' + n) + '</span>';
}

var NHOM_COMBO = 'Combo';

/* Mot dong chu ta noi dung combo: mon co san cong voi cac nhom cho chon. */
function comboMoTa(c) {
  var ph = (c.bat_buoc || c.dong || []).map(function (d) { return num(d.so_luong) + '× ' + h(d.ten_mon || d.item_code); });
  (c.nhom_ds || []).forEach(function (g) {
    var tt = parseInt(g.toi_thieu, 10); if (isNaN(tt)) tt = g.chon || 1;
    var td = parseInt(g.toi_da, 10); if (isNaN(td) || td < 1) td = g.chon || 1;
    ph.push((tt === td ? 'chọn ' + td : 'chọn ' + tt + ' đến ' + td) + ' trong ' + (g.mon || []).length + ' ' + h(g.ten));
  });
  return ph.join(' + ');
}

/* Them mot bo combo vao gio: ra thanh tung mon thanh phan, moi mon mang
   ten combo de bep va nguoi di lay mon biet mon do thuoc combo nao, va de
   cuoi ngay dem duoc ban bao nhieu bo (anh Viet 11/08/2026). */
function posThemCombo(c, chon) {
  chon = chon || [];
  /* Mon vao bill = mon bat buoc + mon khach vua chon trong tung nhom.
     Combo cu khong co nhom nao thi bat_buoc chinh la ca danh sach dong. */
  var dong = (c.bat_buoc || c.dong || []).slice();
  chon.forEach(function (x) {
    (c.nhom_ds || []).forEach(function (g) {
      if (g.ten !== x.nhom) return;
      (g.mon || []).forEach(function (m) { if (m.item_code === x.item_code) dong.push(m); });
    });
  });
  dong.forEach(function (d) {
    var i = -1;
    posDon.mon.forEach(function (m, k) {
      if (m.item_code === d.item_code && m.combo_ma === c.name) i = k;
    });
    if (i >= 0) posDon.mon[i].qty += flt0(d.so_luong);
    else posDon.mon.push({
      item_code: d.item_code, ten: d.ten_mon || d.item_code,
      qty: flt0(d.so_luong), rate: flt0(d.gia_goc),
      anh: '', nhom: '', tc: [], gc: '', combo: (c.ma_hang || c.name) + ' - ' + c.ten, combo_ma: c.name
    });
  });
  posDon.combo = posDon.combo || [];
  /* Cung mot combo ma khach chon hai bo mon khac nhau thi phai la HAI dong
     rieng: gop chung lai la may chu khong biet bo thu hai gom nhung mon gi,
     tinh sai tien giam. */
  var khoa = comboKhoa(c.name, chon);
  var cu = null;
  posDon.combo.forEach(function (x) { if (comboKhoa(x.ma, x.chon) === khoa) cu = x; });
  if (cu) cu.so_bo += 1;
  else posDon.combo.push({ ma: c.name, so_bo: 1, ten: c.ten, chon: chon });
  posDon.kmKq = null;
  toast('Đã thêm combo ' + c.ten);
}

/* Bam combo o bang chon mon: co nhom thi hoi truoc, khong co thi do luon. */
function posBamCombo(c) {
  if (!c.dung_duoc) { toast(c.ly_do || 'Combo hiện chưa áp dụng'); return 0; }
  if (c.co_nhom) {
    posSheetChonCombo(c, function (chon) {
      posThemCombo(c, chon);
      /* Bang chon mon van dang mo o duoi, dong no lai roi hay ve man tinh
         tien - khong thi thu ngan bam OK xong van thay bang chon mon. */
      Array.prototype.forEach.call(document.querySelectorAll('.sh'), function (o) { o.remove(); });
      go(scrPosQuay, true);
    });
    return 0;
  }
  posThemCombo(c);
  return 1;
}

/* Hang chip LOC dung chung cho ba man danh sach hoa don (anh Viet
   10/08/2026). Moi chip kem so dem; chip khong co hoa don nao thi an di
   cho do roi mat, rieng chip "Tat ca" luon hien. */
/* Nhom trang thai hoa don dien tu, dung chung cho ca ba man danh sach hoa
   don: Doanh thu Sales, hoa don quay D1 va quay NVHTN (anh Viet 12/08/2026).
   Ke toan can loc nhanh "don nao chua ky", "don nao bi thay the" ma khong
   phai mo tung don ra xem. */
var HD_NHOM = {
  cho_ky: ['Chờ ký', 'Chờ duyệt', 'Đang ký'],
  da_ky: ['Đã ký', 'Đã gửi CQT', 'CQT chấp nhận'],
  loi: ['CQT báo lỗi', 'Lỗi'],
  huy: ['Đã hủy', 'Đã huỷ'],
  thay_the: ['HĐ thay thế', 'Bị thay thế'],
  dieu_chinh: ['HĐ điều chỉnh', 'Bị điều chỉnh']
};
function hdThuoc(r, nhom) {
  var tt = (r.custom_hddt_trang_thai || '').trim();
  return tt ? (HD_NHOM[nhom] || []).indexOf(tt) >= 0 : false;
}
function locHddt() {
  return [
    { k: '', nhan: 'Mọi trạng thái HĐ', loc: function () { return true; } },
    { k: 'chua', nhan: '📌 Chưa xuất HĐĐT', loc: function (r) { return r.docstatus === 1 && !r.custom_hddt_so && !(r.custom_hddt_trang_thai || '').trim(); } },
    { k: 'cho_xuat', nhan: '⏳ Chờ xuất cho ngày khác', loc: function (r) { return r.docstatus === 1 && !r.custom_hddt_so && !!r.vgb_hddt_ngay_xuat; } },
    { k: 'doi_chieu', nhan: '🔎 Cần đối chiếu', loc: function (r) { return r.docstatus === 1 && !r.custom_hddt_so && !!r.vgb_hddt_cho_doi_chieu; } },
    { k: 'cho_ky', nhan: '✍️ Chờ ký', loc: function (r) { return hdThuoc(r, 'cho_ky'); } },
    { k: 'da_ky', nhan: '✅ Đã ký', loc: function (r) { return hdThuoc(r, 'da_ky'); } },
    { k: 'thay_the', nhan: '🔁 Thay thế', loc: function (r) { return hdThuoc(r, 'thay_the'); } },
    { k: 'dieu_chinh', nhan: '✏️ Điều chỉnh', loc: function (r) { return hdThuoc(r, 'dieu_chinh'); } },
    { k: 'huy', nhan: '🚫 Đã huỷ', loc: function (r) { return hdThuoc(r, 'huy'); } },
    { k: 'loi', nhan: '⚠ Cơ quan thuế báo lỗi', loc: function (r) { return hdThuoc(r, 'loi'); } }
  ];
}

/* Loc cai gi thi phai biet loc ra BAO NHIEU TIEN. Cuoi ngay bam chip
   GrabFood la de doi soat voi Grab: khong co dong tong thi phai lay may
   tinh cong tay tung dong tren man (anh Viet 12/08/2026).

   Tinh tren TOAN BO tap da loc, khong tinh tren phan dang hien: man nao
   cat bot dong de ve nhanh thi con so o day van la con so that. */
function locKhoiTong(rows, nhan) {
  var so = 0, tien = 0, chot = 0, tienChot = 0, nhap = 0, tienNhap = 0, huy = 0, tienHuy = 0;
  (rows || []).forEach(function (r) {
    var v = Number(r.grand_total || 0);
    if (r.vgb_huy) { huy++; tienHuy += v; return; }
    so++; tien += v;
    if (r.docstatus === 1) { chot++; tienChot += v; }
    else { nhap++; tienNhap += v; }
  });
  var dong = function (chu, n, t, mau) {
    return '<div style="display:flex;justify-content:space-between;font-size:12.5px;color:' + (mau || '#6b7280') + ';margin-top:3px">' +
      '<span>' + chu + ' ' + n + ' đơn</span><b>' + money(t) + ' đ</b></div>';
  };
  return '<div class="card" style="padding:12px 14px;background:#f0fdfa;border:1.5px solid #99f6e4">' +
    '<div style="font-size:11.5px;color:#0f766e;font-weight:800;letter-spacing:.3px">TỔNG THEO BỘ LỌC' +
    (nhan ? ' · ' + h(nhan) : '') + '</div>' +
    '<div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px">' +
    '<span style="font-size:13.5px;color:#374151">' + so + ' hoá đơn</span>' +
    '<b style="font-size:20px;color:#0f766e">' + money(tien) + ' đ</b></div>' +
    (chot && nhap ? dong('Đã ghi sổ', chot, tienChot) + dong('Chưa ghi sổ', nhap, tienNhap) : '') +
    (huy ? dong('Đã huỷ, không tính vào tổng', huy, tienHuy, '#991b1b') : '') +
    '</div>';
}

function locHang(ds, dangChon, attr, rows) {
  var ra = ds.map(function (c) {
    var n = rows.filter(c.loc).length;
    if (!n && c.k !== '' && locTri(dangChon).ds.indexOf(c.k) < 0) return '';
    var on = c.k === dangChon;
    /* v691: lớp posc chung với posChipNut để giao diện mới tô theo ui-b, cao 44. */
    return '<button class="posc' + (on ? ' posc-on' : '') + '" ' + attr + '="' + h(c.k) + '"' + (on ? ' aria-pressed="true"' : '') + ' style="flex:0 0 auto;border:1.5px solid ' +
      (on ? '#0d9488' : '#d7dce5') + ';background:' + (on ? '#0d9488' : '#fff') +
      ';color:' + (on ? '#fff' : '#374151') + ';border-radius:999px;padding:7px 13px;font-size:12.5px;' +
      'font-weight:' + (on ? '800' : '600') + ';cursor:pointer;white-space:nowrap;font-family:inherit">' +
      c.nhan + ' <span style="opacity:.75">' + n + '</span></button>';
  }).join('');
  /* v618: lớp cuon-ngang (00-nen.js) giấu thanh cuộn xám dưới hàng chip. */
  return '<div class="cuon-ngang lochang" style="flex:0 0 auto;display:flex;gap:7px;padding:2px 0;overflow-x:auto;-webkit-overflow-scrolling:touch">' + ra + '</div>';
}

/* Chip nguon don + phuong thuc thanh toan sinh theo du lieu that cua ngay,
   khong bay ra chip rong. */
function locNguonPt(rows) {
  var ds = [{ k: '', nhan: 'Mọi nguồn', loc: function () { return true; } }];
  var ng = [], pt = [];
  rows.forEach(function (r) {
    var a = r.custom_nguon || '';
    if (a && ng.indexOf(a) < 0) ng.push(a);
    var b = r.vgb_pt_thanh_toan || '';
    if (b && pt.indexOf(b) < 0) pt.push(b);
  });
  ng.sort(function (a, b) { return a.localeCompare(b, 'vi'); });
  pt.sort(function (a, b) { return a.localeCompare(b, 'vi'); });
  ng.forEach(function (a) {
    ds.push({ k: 'ng:' + a, nhan: h(a), loc: function (r) { return (r.custom_nguon || '') === a; } });
  });
  pt.forEach(function (b) {
    /* Don san co phuong thuc trung ten nguon (GrabFood tra qua GrabFood):
       bay hai chip giong het nhau chi lam roi mat, bo bot mot. */
    if (ng.indexOf(b) >= 0) return;
    ds.push({ k: 'pt:' + b, nhan: 'Trả: ' + h(b), loc: function (r) { return (r.vgb_pt_thanh_toan || '') === b; } });
  });
  return ds;
}
function locTim(ds, k) {
  for (var i = 0; i < ds.length; i++) if (ds[i].k === k) return ds[i];
  /* v1168: chọn nhiều 'a|b' hay loại trừ '!a|b' (locTri, phần 15) gộp thành một bộ lọc cùng khuôn { k, nhan, loc }. */
  var t = /[!|]/.test(k || '') ? locTri(k) : { ds: [] };
  var co = t.ds.map(function (x) { return ds.slice(1).filter(function (d) { return d.k === x; })[0]; }).filter(Boolean);
  if (!co.length) return ds[0];
  return { k: locGhep(co.map(function (d) { return d.k; }), t.tru), nhan: (t.tru ? 'Trừ ' : '') + co.map(function (d) { return d.nhan; }).join(', '),
    loc: function (r) { return co.some(function (d) { return d.loc(r); }) !== t.tru; } };
}

/* Chip chung cho moi nut chon nhanh cua app (anh Viet 09/08/2026: nut
   bam thi lam dang CHIP cho de nhin, de phan biet). */
/* Mot con chip loc.

   `mau` la mau cua trang thai DANG CHON, mac dinh xanh mong két. Them
   31/08/2026 vi anh Viet bao man Danh sach phieu hoan tien co ba hang chip
   xep chong nhau ma hang nao cung xanh y het nhau, nhin khong biet minh
   dang o hang nao. Moi HO chip mot mau thi liec mot cai la ro. */
function posChipNut(attr, chu, dangChon, laXoa, mau) {
  var m = mau || '#0d9488';
  var vien = dangChon ? m : (laXoa ? '#fecaca' : '#d7dce5');
  var nen = dangChon ? m : '#fff';
  var chuMau = dangChon ? '#fff' : (laXoa ? '#b3261e' : '#374151');
  /* v617: chip đang chọn mang data-chipchon để màn cuộn nó vào tầm nhìn
     (hàng chip cuộn ngang không còn cắt mất chip đang chọn ở mép). */
  /* v691: lớp posc để giao diện mới đặt vùng bấm 44 cho cả 259 chỗ gọi (giao diện cũ không đổi). */
  /* v691: posc-on, posc-xoa để giao diện mới tô chip theo bộ màu ui-b (giao diện cũ giữ style viết thẳng). */
  return '<button class="posc' + (dangChon ? ' posc-on' : '') + (laXoa ? ' posc-xoa' : '') + '" ' + attr + (dangChon ? ' data-chipchon="1" aria-pressed="true"' : '') + ' style="border:1.5px solid ' + vien + ';background:' + nen +
    ';color:' + chuMau + ';border-radius:999px;padding:9px 15px;font-size:14px;font-weight:' +
    /* v700 (Codex #631 UI105): không co (giữ đúng bề rộng chữ như nowrap cũ), nhưng không rộng quá hàng; nhãn dài hơn hàng
       (tên vị trí tuyển dụng) xuống dòng trong chip thay vì bị thẻ cha cắt. Chip vừa hàng vẫn một dòng như trước. */
    (dangChon ? '800' : '600') + ';cursor:pointer;flex-shrink:0;max-width:100%;white-space:normal;overflow-wrap:anywhere;line-height:1.2">' + chu + '</button>';
}

/* Sheet chon mon rieng cho quay: co hang chip NHOM MON nhu cot trai Fabi
   (anh Viet 09/08/2026) - bam nhom la loc, do phai go tim tung mon. */
var posNhomChon = '';
/* Thu tu nhom mon o hang chip: xep theo tan suat ban that tai quay chu
   khong theo bang chu cai (anh Viet 10/08/2026). Danh sach thu tu do
   backend giu, nhom la de cuoi. */
function posXepNhom(nhoms) {
  var uu = ((CFGBH || {}).thu_tu_nhom) || [];
  return nhoms.slice().sort(function (a, b) {
    /* Combo luon dau hang chip: cashier bam vao la thay ngay, khong phai
       cuon di tim (anh Viet 11/08/2026). */
    if (a === NHOM_COMBO) return -1;
    if (b === NHOM_COMBO) return 1;
    var ia = uu.indexOf(a), ib = uu.indexOf(b);
    if (ia < 0) ia = 9999;
    if (ib < 0) ib = 9999;
    if (ia !== ib) return ia - ib;
    return a.localeCompare(b, 'vi');
  });
}
function posSheetMon(items, onPick, onDong, demSo) {
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  var nhoms = posNhomBay(items);
  var daDong = false;
  var hd = '<div class="shh"><b>Chọn món</b><div class="x">&times;</div></div>' +
    '<div style="flex:0 0 auto;padding:10px 14px 4px;display:flex;gap:8px"><input class="nt" placeholder="Tìm nhanh..." style="height:46px;padding:0 12px;flex:1"><button class="nt" id="shQuet" title="Quét mã vạch" style="height:46px;width:54px;flex:none;font-size:20px;cursor:pointer">&#128247;</button></div>' +
    /* flex:0 0 auto: .shb la flex column nen hang chip tung bi danh sach mon
       dai nen bep con 12px, mat chu (loi anh Viet bao 09/08). */
    '<div id="shNhom" style="flex:0 0 auto;min-height:40px;display:flex;gap:6px;padding:8px 14px 6px;overflow-x:auto;-webkit-overflow-scrolling:touch"></div>';
  /* Thanh duoi: dem so mon da chon va nut Xong. Truoc day bam mot mon la
     sheet dong luon, muon them mon thu hai phai mo lai tu dau - Dễ bao
     10/08/2026. Nay bam bao nhieu mon cung duoc, xong moi dong. */
  box.innerHTML = hd + '<div class="shl"></div>' +
    '<div id="shDay" style="flex:0 0 auto;display:flex;align-items:center;gap:10px;' +
    'padding:10px 14px calc(env(safe-area-inset-bottom,0px) + 10px);border-top:1px solid #eef0f4;background:#fff">' +
    '<div id="shDem" style="flex:1;min-width:0;font-size:13px;color:#6b7280"></div>' +
    '<button id="shXong" style="flex:none;border:0;background:#0d9488;color:#fff;border-radius:999px;' +
    'padding:11px 22px;font-size:15px;font-weight:800;cursor:pointer;font-family:inherit">Xong</button></div>';
  var lst = box.querySelector('.shl'), oNhom = box.querySelector('#shNhom');
  var soLanChon = 0;
  function veDem() {
    var o = box.querySelector('#shDem');
    if (!o) return;
    o.innerHTML = soLanChon
      ? '<b style="color:#0f766e">Đã thêm ' + soLanChon + ' lượt món</b> · bấm tiếp để thêm nữa'
      : 'Bấm liên tiếp để thêm nhiều món, xong thì bấm Xong';
  }
  function veNhom() {
    var ds = ['Tất cả'].concat(nhoms);
    oNhom.innerHTML = ds.map(function (n) {
      var v = n === 'Tất cả' ? '' : n;
      var on = v === posNhomChon;
      return '<button data-nh="' + h(v) + '" style="flex:0 0 auto;padding:7px 13px;border-radius:18px;font-size:13px;white-space:nowrap;cursor:pointer;border:1.5px solid ' + (on ? '#0d9488;background:#0d9488;color:#fff;font-weight:700' : '#e5e7eb;background:#fff;color:#374151') + '">' + h(n) + '</button>';
    }).join('');
  }
  /* v1077 (quầy 26/12 "mất 5 tới 6 giây mới sổ menu"): chỉ dựng LO dòng đầu, cuộn gần hết thì dựng
     tiếp. Tìm và lọc vẫn chạy trên đủ danh mục. toiThieu: số dòng phải có mặt khi vẽ lại giữa chừng. */
  var LO = 60, soVe = 0;
  function draw(q, toiThieu) {
    q = (q || '').toLowerCase();
    var f = items.filter(function (it) {
      if (posNhomChon && it.nhom !== posNhomChon || it.an && !q) return false;
      return vgbKhop([it.label, it.tim, it.value], q); /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
    });
    dangHien = f;
    soVe = Math.min(f.length, Math.max(LO, toiThieu || 0));
    lst.innerHTML = f.length ? f.slice(0, soVe).map(dongHtml).join('') : '<div class="emp"><div class="e2">Không tìm thấy trong nhóm này</div></div>';
  }
  function veTiep() {
    if (soVe >= dangHien.length || lst.scrollHeight - lst.scrollTop - lst.clientHeight > 900) return;
    var them = dangHien.slice(soVe, soVe + LO);
    soVe += them.length;
    lst.insertAdjacentHTML('beforeend', them.map(dongHtml).join(''));
  }
  lst.onscroll = veTiep;
  /* v912 (Codex #872): số đang hiện của mọi dòng trên bảng, để biết lần chọn vừa rồi đổi số ở dòng nào. */
  var dangHien = [];
  function soCacDong() { return dangHien.map(function (it) { return demSo ? (demSo(it.value) || 0) : 0; }); }
  function dongHtml(it) {
      var dc = demSo ? (demSo(it.value) || 0) : 0;
      return '<div class="shi" data-i="' + items.indexOf(it) + '"' + (it.khong_dung ? ' style="background:#f3f4f6;color:#6b7280"' : (dc ? ' style="background:#f0fdfa"' : '')) + '>' +
        (it.img ? anhNhoThe(it.img) : '<span>' + (it.icon || '🎂') + '</span>') +
        '<span style="flex:1;min-width:0">' + h(it.label) + posChipCon(it.con) + (it.phu ? '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(it.phu) + '</div>' : '') + '</span>' +
        (dc ? '<b style="flex:none;background:#0d9488;color:#fff;border-radius:999px;min-width:26px;height:26px;' +
          'display:flex;align-items:center;justify-content:center;font-size:13px;padding:0 8px">' + money(dc) + '</b>' : '') +
        '</div>';
  }
  veNhom(); draw(''); 
  ov.appendChild(box); document.body.appendChild(ov);
  var inp = box.querySelector('input');
  inp.oninput = function () { draw(inp.value); lst.scrollTop = 0; };
  oNhom.onclick = function (e) {
    var t = e.target.closest('[data-nh]'); if (!t) return;
    posNhomChon = t.getAttribute('data-nh');
    veNhom(); draw(inp.value); lst.scrollTop = 0;
  };
  var shQ = box.querySelector('#shQuet');
  if (shQ) shQ.onclick = async function () {
    var code = null;
    try { code = await scanBarcode(); } catch (e) { code = null; }
    if (code) { inp.value = code; draw(code); lst.scrollTop = 0; }
  };
  function close() { daDong = true; ov.remove(); if (onDong) onDong(); }
  ov.onclick = function (e) { if (e.target === ov) close(); };
  box.querySelector('.x').onclick = close;
  box.querySelector('#shXong').onclick = close;
  lst.onclick = function (e) {
    var r = e.target.closest('.shi'); if (!r) return;
    var soTruoc = soCacDong();
    var kq = onPick(items[+r.dataset.i]);
    /* Ham chon tra ve so luong moi cua mon do (0 = khong them duoc, vi du
       mon chua co gia). Sheet van mo, chi ve lai dong cho thay so. */
    if (kq) {
      soLanChon += 1;
      r.style.background = '#ccfbf1';
      /* v912 (nhân viên 18/12 "thêm món 15-20 giây"): chỉ vẽ lại DÒNG vừa bấm để hiện số mới, không vẽ lại
         cả danh sách hàng trăm món mỗi lần bấm (mỗi lần vẽ lại cả bảng, giao diện mới quét lại mọi dòng).
         Lần chọn đổi số ở dòng khác (combo cộng vào món thành phần, kể cả chọn combo qua mã hàng KMCB,
         Codex #872) thì vẽ lại cả bảng: so số của MỌI dòng trước và sau, không đoán theo loại dòng. */
      var it = items[+r.dataset.i], viTri = dangHien.indexOf(it);
      setTimeout(function () {
        var soSau = soCacDong(), khacDong = soSau.length !== soTruoc.length ||
          soSau.some(function (n, k) { return k !== viTri && n !== soTruoc[k]; });
        if (khacDong || viTri < 0 || !r.isConnected) { draw(inp.value, soVe); return; }
        var tam = document.createElement('div');
        tam.innerHTML = dongHtml(it);
        var moi = tam.firstElementChild || tam.firstChild;
        if (moi && r.parentNode) { r.parentNode.insertBefore(moi, r); r.remove(); }
      }, 130);
    }
    veDem();
  };
  veDem();
  /* v1047: danh sách mới về sau khi bảng đã mở (số còn, combo). Không có gì đổi thì để yên. Có đổi
     thì giữ nguyên dòng đang nằm trên cùng khung nhìn, để món không chạy khỏi ngón tay đang bấm. */
  function capNhat(moi) {
    if (daDong || !ov.isConnected || JSON.stringify(moi) === JSON.stringify(items)) return;
    var neo = null, mep = lst.getBoundingClientRect().top;
    Array.prototype.some.call(lst.querySelectorAll('.shi'), function (r) {
      var rc = r.getBoundingClientRect();
      if (rc.bottom <= mep) return false;
      neo = { ma: items[+r.getAttribute('data-i')].value, cach: rc.top - mep };
      return true;
    });
    items = moi;
    nhoms = posNhomBay(items);
    veNhom(); draw(inp.value, soVe);
    if (!neo) return;
    var vt = -1;
    dangHien.forEach(function (it, k) { if (it.value === neo.ma) vt = k; });
    if (vt >= soVe) draw(inp.value, vt + LO);
    var d = vt >= 0 && lst.querySelectorAll('.shi')[vt];
    if (d) lst.scrollTop += d.getBoundingClientRect().top - lst.getBoundingClientRect().top - neo.cach;
  }
  return { capNhat: capNhat };
}

/* Ban cho khach cong no thi PHAI biet la no cua ai, khong thi cuoi
   thang khong doi duoc (anh Viet 11/08/2026). Chon khach xong, thong tin
   xuat hoa don da luu cua khach do tu dien luon xuong duoi. */
function posKhoiKhachNo() {
  var k = posDon.khach_no;
  if (k) {
    return '<div style="border:1.5px solid #fcd34d;background:#fffbeb;border-radius:10px;padding:11px 12px">' +
      '<div style="display:flex;align-items:center;gap:8px">' +
      '<span style="font-size:18px">📒</span>' +
      '<div style="flex:1;min-width:0"><b style="font-size:14.5px">' + h(k.ten) + '</b>' +
      '<div style="font-size:12px;color:#92400e">Ghi nợ cho khách này · mã ' + h(k.ma) + (k.mst ? ' · MST ' + h(k.mst) : '') + '</div></div>' +
      '<button id="posBoKhachNo" aria-label="Bỏ khách ghi nợ" style="border:0;background:transparent;color:#b3261e;font-size:18px;cursor:pointer">✕</button></div></div>';
  }
  return '<button id="posChonKhachNo" class="btn gh" style="margin:0;border-color:#fcd34d;color:#92400e">📒 Chọn khách công nợ (bắt buộc)</button>';
}

/* Sheet tim khach hang: go ten hay ma deu ra, giong bang tim mon. */
/* Sheet chon khach dung chung cho ca man tinh tien quay va man Chi tiet
   don ben Doanh thu Sales. Go la hoi thang MAY CHU chu khong loc tren
   danh sach da tai ve - danh muc hang nghin khach, loc tai cho thi go
   "Oshima" khong bao gio ra (anh Viet 12/08/2026). */
async function sheetTimKhach(tieuDe, onChon) {
  busy(true);
  var kq;
  try { kq = await api('vagabond.cong_no.tim_khach', { tu_khoa: '' }); }
  catch (e) { busy(false); return toast((e && e.message) || 'Không tải được danh sách khách'); }
  busy(false);
  var ds = (kq && kq.khach) || [];
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>' + h(tieuDe) + '</b><div class="x">&times;</div></div>' +
    '<div style="flex:0 0 auto;padding:10px 14px 4px"><input class="nt" id="tkTim" placeholder="Gõ tên, mã khách, MST hoặc số điện thoại..." style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div>' +
    '<div class="shl"></div>';
  var lst = box.querySelector('.shl');
  function ve() {
    lst.innerHTML = ds.length ? ds.map(function (x) {
      return '<div class="shi" data-kh="' + h(x.name) + '"><span>🏢</span>' +
        '<span style="flex:1;min-width:0">' + h(x.customer_name || x.name) +
        '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(x.name) +
        (x.tax_id ? ' · MST ' + h(x.tax_id) : '') +
        (x.mobile_no ? ' · ' + h(x.mobile_no) : '') +
        (x.customer_group ? ' · ' + h(x.customer_group) : '') + '</div></span></div>';
    }).join('') : '<div class="emp"><div class="e2">Không tìm thấy khách nào. Kế toán tạo khách bên Next trước nhé.</div></div>';
  }
  ve();
  ov.appendChild(box); document.body.appendChild(ov);
  var inp = box.querySelector('#tkTim');
  var tre = null;
  inp.oninput = function () {
    if (tre) clearTimeout(tre);
    tre = setTimeout(async function () {
      try {
        var k2 = await api('vagabond.cong_no.tim_khach', { tu_khoa: inp.value });
        ds = (k2 && k2.khach) || [];
        ve();
      } catch (e) { }
    }, 260);
  };
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  lst.onclick = function (e) {
    var r = e.target.closest('[data-kh]'); if (!r) return;
    var ma = r.getAttribute('data-kh');
    var x = ds.filter(function (y) { return y.name === ma; })[0] || {};
    dong();
    onChon(x.name ? x : { name: ma, customer_name: ma });
  };
  setTimeout(function () { try { inp.focus(); } catch (e) { } }, 120);
}

async function posSheetKhachNo() {
  busy(true);
  var kq;
  try { kq = await api('vagabond.cong_no.tim_khach', { tu_khoa: '' }); }
  catch (e) { busy(false); return toast((e && e.message) || 'Không tải được danh sách khách'); }
  busy(false);
  var ds = (kq && kq.khach) || [];
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Chọn khách công nợ</b><div class="x">&times;</div></div>' +
    '<div style="flex:0 0 auto;padding:10px 14px 4px"><input class="nt" id="cnTim" placeholder="Gõ tên hoặc mã khách..." style="height:46px;padding:0 12px;width:100%;box-sizing:border-box"></div>' +
    '<div class="shl"></div>';
  var lst = box.querySelector('.shl');
  function ve(q) {
    q = (q || '').toLowerCase();
    var f = ds.filter(function (x) {
      return vgbKhop([x.customer_name, x.name, x.tax_id, x.mobile_no], q); /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
    });
    lst.innerHTML = f.length ? f.map(function (x) {
      return '<div class="shi" data-kh="' + h(x.name) + '"><span>🏢</span>' +
        '<span style="flex:1;min-width:0">' + h(x.customer_name || x.name) +
        '<div style="color:#a0a6b4;font-size:12px;margin-top:2px">' + h(x.name) +
        (x.tax_id ? ' · MST ' + h(x.tax_id) : '') + (x.customer_group ? ' · ' + h(x.customer_group) : '') + '</div></span></div>';
    }).join('') : '<div class="emp"><div class="e2">Không tìm thấy khách nào. Kế toán tạo khách bên Next trước nhé.</div></div>';
  }
  ve('');
  ov.appendChild(box); document.body.appendChild(ov);
  var inp = box.querySelector('#cnTim');
  /* Danh sach khach hang dai (hang tram khach si va khach cong ty) nen
     lan dau chi lay 60 cai dau. Go tim thi phai hoi lai MAY CHU chu khong
     duoc loc tren 60 cai da tai ve - go "ravie" ma khong ra vi Ravie
     khong nam trong 60 khach dau bang chu cai (bat duoc 11/08/2026). */
  var tre = null;
  inp.oninput = function () {
    var q = inp.value;
    ve(q);
    if (tre) clearTimeout(tre);
    tre = setTimeout(async function () {
      try {
        var k2 = await api('vagabond.cong_no.tim_khach', { tu_khoa: q });
        ds = (k2 && k2.khach) || [];
        ve(inp.value);
      } catch (e) { }
    }, 280);
  };
  function dong() { ov.remove(); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  lst.onclick = async function (e) {
    var r = e.target.closest('[data-kh]'); if (!r) return;
    var ma = r.getAttribute('data-kh');
    var x = ds.filter(function (y) { return y.name === ma; })[0] || {};
    dong();
    posDoc();
    posDon.khach_no = { ma: ma, ten: x.customer_name || ma, mst: x.tax_id || '' };
    if (!posDon.ten) posDon.ten = x.customer_name || '';
    if (!posDon.sdt) posDon.sdt = x.mobile_no || '';
    /* Khach si nao da luu thong tin xuat hoa don thi dien san luon, thu
       ngan khoi go lai tung chu. */
    try {
      var tt = await api('vagabond.cong_no.thong_tin_xhd', { khach: ma });
      if (tt && (tt.mst || tt.ten)) {
        posDon.xhd_mo = true;
        posDon.xh = {
          mst: tt.mst || '', ten: tt.ten || '',
          dc: tt.dia_chi || '', email: tt.email || ''
        };
        toast('Đã điền sẵn thông tin xuất hoá đơn của ' + (tt.ten || ma));
      }
    } catch (e2) { }
    go(scrPosQuay, true);
  };
}

/* Quầy bar báo 31/12/2026: hai ly cùng món, một ly ít ngọt một ly bình thường, máy gộp
   thành một dòng số lượng 2 nên không ghi riêng được từng ly.
   Chọn lại một món: chỉ cộng vào dòng CHƯA dặn gì. Dòng đã có tuỳ chọn hay ghi chú thì
   ly mới là dòng riêng, không tự mang lời dặn của ly trước. Dòng quà trong ví cũng để riêng. THUẦN, trả -1 là dòng mới. */
function posDongCong(mon, ma) {
  var i = -1;
  mon.forEach(function (m, k) { if (m.item_code === ma && !m.combo && m.combo_tien == null && !(m.tc || []).length && !m.gc && !m.qua) i = k; });
  return i;
}
function posSlMon(mon, ma) { return mon.reduce(function (t, m) { return t + (m.item_code === ma ? m.qty : 0); }, 0); }
/* Tách một ly khỏi dòng nhiều ly, ra dòng riêng ngay bên dưới, giữ lời dặn đang có để
   sửa tiếp. Món trong combo và phí giao không tách. THUẦN. */
function posTachDuoc(m) { return m.qty >= 2 && !m.combo && m.combo_tien == null && !posLaPhiGiao(m.item_code); }
function posTachLy(mon, i) {
  var m = mon[i], n = {};
  if (!m || !posTachDuoc(m)) return -1;
  for (var k in m) n[k] = m[k];
  m.qty -= 1; n.qty = 1; n.tc = (m.tc || []).slice(); n.dong_goc = ''; n.tach_tu = m.dong_goc || m.tach_tu || '';
  /* Tách dòng quà trong ví: phần quà đi theo đúng số ly, không nhân đôi. */
  n.qua = (m.qua || 0) > m.qty ? 1 : 0; m.qua = (m.qua || 0) - n.qua;
  mon.splice(i + 1, 0, n);
  return i + 1;
}
function posNutTach(m, i) {
  return posTachDuoc(m) ? '<button data-tach="' + i + '" style="display:block;min-height:44px;padding:4px 0;margin:0;border:0;background:none;font-family:inherit;cursor:pointer">' +
    '<span style="display:inline-block;background:#fff;color:#0b7c93;border:1.5px solid #7fe5f6;border-radius:999px;padding:5px 12px;font-size:13px;font-weight:700">Tách riêng 1 ' + (posLaNuoc(m) ? 'ly' : 'cái') + '</span></button>' : '';
}
async function posTachRoiChon(mon, i, veLai, quay) {
  var j = posTachLy(mon, i);
  if (j < 0) return;
  (veLai || function () { go(scrPosQuay, true); })();
  if (!posLaNuoc(mon[j]) || (await posMoTuyChon(j, mon, veLai, quay)) === false) posMoGhiChuMon(j, mon, veLai);
}

/* Ghi chu cho MOT mon: bep va quay pha che doc tren phieu lam mon va
   tem dan, nen phai go duoc loi dan rieng tung mon chu khong dung chung
   mot o ghi chu ca hoa don (anh Viet 10/08/2026). */
var POS_GC_NHANH = [
  'Không đá', 'Ít đá', 'Đá riêng', 'Ít ngọt', 'Không đường',
  'Nóng', 'Mang đi', 'Gói riêng', 'Để lạnh', 'Không hộp',
  'Cắt sẵn', 'Không nến', 'Viết lời chúc'
];
/* mon, veLai: màn sửa bill đã lưu dùng chung hai hộp này với màn tính tiền. */
function posMoGhiChuMon(i, mon, veLai) {
  var m = (mon || posDon.mon)[i];
  if (!m) return;
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Ghi chú · ' + h(m.ten) + '</b><div class="x">&times;</div></div>' +
    '<div style="padding:6px 14px calc(env(safe-area-inset-bottom,0px) + 14px)">' +
    '<div style="font-size:12px;color:#98a2b3;margin-bottom:8px">Ghi chú này in lên phiếu làm món và tem dán món, chỉ áp cho món này.</div>' +
    '<textarea id="gcO" rows="2" placeholder="Ví dụ: ít ngọt, gói riêng, viết chữ Happy Birthday..." style="width:100%;box-sizing:border-box;padding:11px 12px;border:1.5px solid #d7dce5;border-radius:10px;font-size:15px;font-family:inherit">' + h(m.gc || '') + '</textarea>' +
    '<div style="display:flex;flex-wrap:wrap;gap:7px;margin-top:10px">' +
    POS_GC_NHANH.map(function (x) {
      return '<button data-gcn="' + h(x) + '" style="border:1.5px solid #d7dce5;background:#fff;color:#374151;border-radius:999px;padding:8px 13px;font-size:13px;font-weight:600;cursor:pointer;font-family:inherit">' + h(x) + '</button>';
    }).join('') + '</div>' +
    '<button class="btn" id="gcXong" style="margin-top:16px">Xong</button>' +
    (m.gc ? '<button class="btn gh" id="gcXoa" style="margin-top:8px;color:#b3261e">Xoá ghi chú món này</button>' : '') +
    '</div>';
  ov.appendChild(box); document.body.appendChild(ov);
  var o = box.querySelector('#gcO');
  function dong(luu) {
    if (luu) m.gc = (o.value || '').trim().slice(0, 200);
    ov.remove();
    if (veLai) veLai(); else go(scrPosQuay, true);
  }
  ov.onclick = function (e) { if (e.target === ov) dong(1); };
  box.querySelector('.x').onclick = function () { dong(1); };
  box.querySelector('#gcXong').onclick = function () { dong(1); };
  var nx = box.querySelector('#gcXoa');
  if (nx) nx.onclick = function () { o.value = ''; dong(1); };
  box.addEventListener('click', function (e) {
    var t = e.target.closest('[data-gcn]'); if (!t) return;
    var v = t.getAttribute('data-gcn');
    var cu = (o.value || '').trim();
    o.value = cu ? (cu.indexOf(v) >= 0 ? cu : cu + ', ' + v) : v;
  });
  setTimeout(function () { try { o.focus(); } catch (e) { } }, 60);
}

/* Ma don cua san food app, de mapping vao ghi chu tung mon va in dam len
   tem: shipper GrabFood den doc dung ma la nhan dung tui (anh Viet
   10/08/2026). Don tai cho / mang ve thi khong co ma nay. */
function posMaAppHienTai() {
  if (!posDon) return '';
  var laApp = posDon.che_do !== 'Tại chỗ' && posDon.che_do !== 'Mang về';
  if (!laApp) return '';
  var ma = (posDon.ma || '').trim();
  return ma ? (posDon.che_do + ' ' + ma) : '';
}
function posGcGui(m, maApp) {
  var v = [];
  if (maApp) v.push(maApp);
  if (m.gc) v.push(m.gc);
  return v.join(' · ');
}

/* Tuy chon pha che kieu customization Fabi: it duong, it da, da rieng...
   Khong chon gi = mac dinh 100% duong 100% da, khong ghi gi len bill.
   Cac lua chon deu 0 dong - chi la loi dan cho quay pha che. */
var POS_TC = null, POS_TC_MON = {}, POS_TC_QUAY = null, POS_TC_LUC = 0;
/* Bảng tuỳ chọn của quầy chỉ giữ 60 giây: quản lý xuất bản menu ở máy khác thì quầy
   thấy menu mới trong vòng một phút; xuất bản ngay trên máy này thì xoá luôn
   (posQuenTc). Trước đây giữ vô thời hạn tới khi đổi quầy (Codex PR #543 vòng 3). */
var POS_TC_HAN = 60000;
function posBayGio() { return Date.now(); }
function posCanTaiTc(quay, bay) { return POS_TC === null || POS_TC_QUAY !== quay || bay - POS_TC_LUC > POS_TC_HAN; }
function posQuenTc() { POS_TC = null; POS_TC_MON = {}; POS_TC_LUC = 0; }
/* v640: tuy chon lay theo menu dang chay cua DIEM (Ban hang > Bien tap menu),
   moi quay mot menu. Moi nhom chon MOT muc; muc mac dinh ("Binh thuong")
   khong ghi len bill. THUAN: nhom tuy chon cua mot mon. */
function posNhomTc(m, theoMon, chung) {
  /* Có trong bảng theo món (kể cả danh sách rỗng: món chai, món tắt hết tuỳ chọn) thì
     dùng đúng nó; chỉ món lạ mới rơi về theo nhóm gốc (Codex PR #543). */
  if (theoMon && Object.prototype.hasOwnProperty.call(theoMon, m.item_code)) return theoMon[m.item_code] || [];
  return (chung || []).filter(function (n) { return !(n.nhom_mon || []).length || n.nhom_mon.indexOf(m.nhom || '') >= 0; });
}
/* THUAN: bam muc lc cua nhom n tren danh sach m.tc -> danh sach moi. Moi nhom
   mot muc: bam muc khac thi thay, bam lai muc dang chon hoac muc mac dinh thi
   bo (ve pha chuan). */
function posChonTc(ds, n, lc) {
  var co = ds.indexOf(lc) >= 0;
  var ra = ds.filter(function (x) { return n.lua_chon.indexOf(x) < 0; });
  if (!co && lc !== (n.mac_dinh || '')) ra.push(lc);
  return ra;
}
async function posMoTuyChon(i, mon, veLai, maQuay) {
  var m = (mon || posDon.mon)[i];
  if (!m) return;
  var quay = maQuay || (typeof posQuay !== 'undefined' && posQuay && posQuay.ma) || '';
  if (posCanTaiTc(quay, posBayGio())) {
    try {
      var kq = await api('vagabond.ban_hang.pos_ds_tuy_chon', { quay: quay });
      POS_TC = (kq && kq.tc) || []; POS_TC_MON = (kq && kq.mon) || {}; POS_TC_LUC = posBayGio();
    }
    /* Lỗi mạng: lần này không hỏi gì, lần mở sau tải lại (không giữ bảng rỗng 60 giây). */
    catch (e) { POS_TC = []; POS_TC_MON = {}; POS_TC_LUC = 0; }
    POS_TC_QUAY = quay;
  }
  var ds = posNhomTc(m, POS_TC_MON, POS_TC);
  if (!ds.length) return false;
  m.tc = m.tc || [];
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  var html = '<div class="shh"><b>' + h(m.ten) + '</b><div class="x">&times;</div></div>' +
    '<div style="padding:4px 14px calc(env(safe-area-inset-bottom,0px) + 14px)">' +
    '<div style="font-size:12px;color:#98a2b3;margin-bottom:6px">Mỗi nhóm chọn một. Không chọn gì là pha chuẩn, không ghi lên bill.</div>';
  ds.forEach(function (n, k) {
    var coChon = n.lua_chon.some(function (x) { return m.tc.indexOf(x) >= 0; });
    html += '<div style="font-size:12.5px;color:#6b7280;font-weight:700;margin:10px 0 6px;text-transform:uppercase">' + h(n.nhom) + '</div>' +
      '<div style="display:flex;gap:7px;flex-wrap:wrap">' +
      n.lua_chon.map(function (lc) {
        var on = m.tc.indexOf(lc) >= 0 || (!coChon && lc === (n.mac_dinh || ''));
        return '<button data-tc="' + h(lc) + '" data-tcn="' + k + '" style="padding:9px 13px;border-radius:10px;font-size:14px;cursor:pointer;border:1.5px solid ' + (on ? '#0d9488;background:#ccfbf1;color:#0f766e;font-weight:700' : '#e5e7eb;background:#fff;color:#374151') + '">' + h(lc) + '</button>';
      }).join('') + '</div>';
  });
  html += '<button class="btn" id="tcXong" style="margin-top:16px">Xong</button></div>';
  box.innerHTML = html;
  ov.appendChild(box); document.body.appendChild(ov);
  function dong() { ov.remove(); if (veLai) veLai(); else go(scrPosQuay, true); }
  ov.onclick = function (e) { if (e.target === ov) dong(); };
  box.querySelector('.x').onclick = dong;
  box.querySelector('#tcXong').onclick = dong;
  box.addEventListener('click', function (e) {
    var t = e.target.closest('[data-tc]'); if (!t) return;
    var n = ds[+t.getAttribute('data-tcn')]; if (!n) return;
    m.tc = posChonTc(m.tc, n, t.getAttribute('data-tc'));
    var coChon = n.lua_chon.some(function (x) { return m.tc.indexOf(x) >= 0; });
    box.querySelectorAll('[data-tcn="' + t.getAttribute('data-tcn') + '"]').forEach(function (b) {
      var lc = b.getAttribute('data-tc');
      var on = m.tc.indexOf(lc) >= 0 || (!coChon && lc === (n.mac_dinh || ''));
      b.style.border = '1.5px solid ' + (on ? '#0d9488' : '#e5e7eb');
      b.style.background = on ? '#ccfbf1' : '#fff';
      b.style.color = on ? '#0f766e' : '#374151';
      b.style.fontWeight = on ? '700' : 'normal';
    });
  });
}
/* Ma QR dong kieu bill Fabi: khach quet bang app ngan hang la so tien va
   noi dung chuyen khoan dien san, khoi go tay, khoi go nham (anh Viet
   09/08/2026). Dung anh VietQR nen may nao co mang la hien duoc. */
/* Noi dung chuyen khoan mang MA DIEM BAN o dau: "TCV VGBAB123".

   Ke toan nhin sao ke ngan hang la biet ngay giao dich thuoc diem nao ma
   khong phai mo tung don ra tra. Ma bill van nam nguyen trong chuoi nen bo
   do SePay khong he doi: no tim VGBxxxxx BEN TRONG noi dung chu khong so
   ca cum.

   Day chi la lop mem - khach sua duoc noi dung, app ngan hang co loai cat
   bot ky tu. Lop cung la moi diem mot tai khoan nhan rieng; luc nao mo
   duoc tai khoan ao rieng thi khai o man Diem ban. */
/* Noi dung chuyen khoan in trong ma QR.

   Nguon da co tai khoan ao rieng thi chi ghi ma bill: sao ke ngan hang da
   tach san theo tai khoan roi, gan them ma diem ban vao nua vua thua vua
   xau (anh Viet 12/08/2026).

   Nguon CHUA khai tai khoan ao thi van giu ma diem ban o dau, khong thi
   tien ba noi do chung mot tai khoan ma noi dung khong con dau vet nao de
   ke toan lan ra. Khai du tai khoan ao la moi noi tu dong gon lai. */
function posNoiDungCk(maBill, maDiem, nguon, pt) {
  var b = String(maBill || '').trim();
  var d = posDiemCua(maDiem);
  var tk = posTkCk(pt, nguon, d);
  if (tk && tk.rieng) return b;
  /* Tu 31/08/2026 chinh MA BILL da mang tien to cua diem (TCVQ4PFX), nen
     dan them ma diem o dau nua la thua va con lam noi dung dai ra. Chi bill
     cu mang tien to chung VGB moi con can ma diem di kem. */
  if (b && posMaCoTienTo(b)) return b;
  return d ? (d + ' ' + b) : b;
}
/* Ma bill nay da tu mang tien to cua mot diem ban chua. */
function posMaCoTienTo(ma) {
  var b = (CFGBH || {}).ma_tien_to || {};
  var m = String(ma || '').trim().toUpperCase();
  for (var k in b) { if (b.hasOwnProperty(k) && m.indexOf(b[k]) === 0) return true; }
  return false;
}

/* Ma diem ban dang lam viec. Man tinh tien quay thi tu biet, cac man khac
   phai truyen vao (hoa don co vgb_quay, man Nhap don tay co o chon). */
function posDiemCua(maDiem) {
  var d = String(maDiem || '').trim();
  if (d) return d.toUpperCase();
  if (typeof posQuay !== 'undefined' && posQuay && posQuay.ma) return String(posQuay.ma).toUpperCase();
  return '';
}

/* Tai khoan nhan tien cua mot don. Anh Viet da xin duoc MB Bank cap tai
   khoan ao rieng cho tung diem ban de ke toan doc sao ke la biet ngay tien
   cua noi nao.

   Tu 12/08/2026 hai quay dung chung nguon "Tại chỗ" va "Mang về" nen ten
   nguon khong con noi duoc don cua diem nao: phai tra khoa co ma diem
   truoc ("TCV|Tại chỗ"), roi moi den khoa chi co nguon, roi tai khoan cua
   rieng diem do, cuoi cung la tai khoan mac dinh. */
function posTaiKhoan(nguon, maDiem) {
  var c = CFGBH || {};
  var n = String(nguon || '').trim();
  var d = posDiemCua(maDiem);
  var b = c.qr_nguon || {};
  var thu = [];
  if (n && d) thu.push(d + '|' + n);
  if (n) thu.push(n);
  if (d) thu.push(d + '|');
  for (var i = 0; i < thu.length; i++) {
    var t = b[thu[i]];
    if (t && t.stk && t.rieng) return t;
  }
  for (var j = 0; j < thu.length; j++) {
    var u = b[thu[j]];
    if (u && u.stk) return u;
  }
  return c.qr_quay || {};
}
/* v678 (anh Việt 20/11/2026): có hai phương thức chuyển khoản đối soát SePay,
   "Chuyển khoản" (tài khoản ảo MB của điểm) và "Chuyển khoản - Shinhan".
   Máy chủ gửi danh sách (CFGBH.pt_ck, một nguồn pt_ck.DS_CK) nên màn hình không
   so chữ "Chuyển khoản" nữa. Ca kiểm thu_shinhan_o2o_678 dò không còn chỗ so. */
function posCfgCk() { return (typeof CFGBH !== 'undefined' && CFGBH) || {}; }
function posLaCk(pt) {
  var ds = posCfgCk().pt_ck || ['Chuyển khoản'];
  return ds.indexOf(String(pt || '').trim()) >= 0;
}
/* Tài khoản nhận của mã QR theo phương thức. Phương thức chuyển khoản đầu danh
   sách theo tài khoản của điểm bán như trước; phương thức có tài khoản riêng
   (Shinhan) lấy từ CFGBH.qr_pt. Chưa khai thì trả rỗng để màn báo chuyển tay,
   KHÔNG rơi về tài khoản MB: bill ghi Shinhan mà tiền về MB là sổ sai ngân hàng. */
function posTkCk(pt, nguon, maDiem) {
  var p = String(pt || '').trim();
  var ds = posCfgCk().pt_ck || ['Chuyển khoản'];
  if (p && ds.indexOf(p) > 0) return (posCfgCk().qr_pt || {})[p] || {};
  return posTaiKhoan(nguon, maDiem);
}
function posQrTao(q, noiDung, tien) {
  q = q || {};
  if (typeof VgbQr === 'undefined') return {anh:'',loi:'Chưa tải được thư viện mã QR. Vui lòng tải lại trang hoặc chuyển tay.'};
  return VgbQr.tao({bin:q.bin || q.bank,stk:q.stk,tien:tien,noi_dung:noiDung,qr_text:q.qr_text});
}
function posQrUrl(noiDung, tien, nguon, maDiem, pt) {
  return posQrTao(posTkCk(pt, nguon, maDiem),noiDung,tien).anh;
}
/* v655: mã QR chuyển khoản để IN lên giấy. Ảnh SVG co giãn (posQrUrl) chỉ hợp
   màn hình; đường in chụp bằng html2canvas phóng to rồi cắt nó (phiếu
   HDB-26-11-02558). In thì vẽ ảnh điểm từ CÙNG chuỗi VietQR. Rỗng khi không vẽ
   được, bên gọi tự in dòng chuyển tay. */
async function posQrAnhIn(noiDung, tien, nguon, maDiem, pt) {
  var r = posQrTao(posTkCk(pt, nguon, maDiem), noiDung, tien);
  if (!r.chuoi) return '';
  try { return (await inQrAnh(r.chuoi)) || ''; } catch (e) { return ''; }
}
function posQrLoi(q, noiDung, tien) {
  var r=posQrTao(q,noiDung,tien);
  return '<div role="alert" style="color:#b3261e;font-size:13px">'+h(r.loi || 'Không vẽ được mã QR. Vui lòng chuyển tay.')+
    '<br>Ngân hàng: '+h(q.bank || 'chưa khai')+' · Số tài khoản: '+h(q.stk || 'chưa khai')+
    '<br>Số tiền: '+money(tien)+' đ · Nội dung: '+h(noiDung || '')+'</div>';
}
function posKhoiQr(noiDung, tien, nguon, maDiem, pt) {
  var q = posTkCk(pt, nguon, maDiem);
  var url = posQrUrl(noiDung, tien, nguon, maDiem, pt);
  if (!url) return posQrLoi(q,noiDung,tien);
  if (!tien) return '<div style="font-size:13px;color:#6b7280">Thêm món vào hoá đơn rồi mã QR chuyển khoản sẽ hiện ra đây.</div>';
  /* Tien ve du la khoi nay tu doi mau xanh - poll SePay 5 giay mot lan. */
  var cuaBill = !!posSepayMa && String(noiDung || '').slice(-posSepayMa.length) === posSepayMa;
  var nhieuMa = cuaBill && posSepayNhieu !== null, goiY = cuaBill ? posSepayGoiY : 0;
  if (cuaBill && posSepayNhan >= tien - 1) {
    return '<div style="border:2px solid #16a34a;border-radius:12px;padding:16px;text-align:center;background:#f0fdf4">' +
      '<div style="font-size:34px">✅</div>' +
      '<div style="font-size:18px;font-weight:800;color:#15803d">ĐÃ NHẬN ĐỦ ' + money(posSepayNhan) + ' đ</div>' +
      '<div style="font-size:13px;color:#374151;margin-top:4px">SePay khớp nội dung <b>' + h(noiDung) + '</b>. Bấm nút cuối màn để lưu hoá đơn rồi ghi sổ.</div>' +
      posNhacMaCu(posSepayNhan, tien) +
      '</div>';
  }
  return '<div style="border:1px solid #e5e7eb;border-radius:12px;padding:12px;text-align:center;background:#fff">' +
    '<div style="font-size:12.5px;color:#6b7280">Khách quét mã này, máy tự điền số tiền và nội dung</div>' +
    '<img src="' + url + '" alt="Mã QR chuyển khoản" style="width:min(240px,62vw);aspect-ratio:1;margin:10px auto 6px;display:block;border-radius:10px;background:#fff">' +
    '<div style="font-size:18px;font-weight:800;color:#0f766e">' + money(tien) + ' đ</div>' +
    '<div style="font-size:13px;color:#374151;margin-top:2px">Nội dung: <b>' + h(noiDung) + '</b></div>' +
    '<div style="font-size:12px;color:#98a2b3;margin-top:2px">' + h(q.ten || '') + ' · ' + h((q.bank || '') + ' ' + (q.stk || '')) + '</div>' +
    '<div id="posChoTien" style="font-size:' + (nhieuMa ? 14 : 12) + 'px;line-height:1.5;color:#b45309;margin-top:8px">' +
    (nhieuMa ? posNhieuMaChu(posSepayNhieu) : goiY
      ? '💡 Có ' + goiY + ' khoản đúng ' + money(tien) + ' đ vừa về mà chưa hoá đơn nào nhận. Bấm nút bên dưới để xem.'
      : '⏳ Đang chờ tiền về... màn hình tự báo khi ngân hàng nhận đủ.') + '</div>' +
    (cuaBill ? posNhacMaCu(posSepayNhan, tien) : '') +
    /* NUT DO TAY, anh Viet 01/09/2026: may de xuat, nguoi quyet dinh. */
    '<button class="btn gh" data-dotien style="width:100%;margin:10px 0 0">🔎 Dò tiền chuyển khoản</button>' +
    '</div>';
}
/* ---------------- Do tien chuyen khoan tay (anh Viet 01/09/2026) ----------

   *"Em cho them giup anh nut 'Do tien chuyen khoan' o man bam bill de thu
    ngan co the nhan roi do thu cong."*

   Ban thay cho phep tu doan theo khung gio da bo. Khac nhau o dung mot
   chuyen: MAY DE XUAT, NGUOI QUYET DINH.

   May liet ke moi khoan tien DUNG BANG so phai thu trong ngay ma chua hoa
   don nao nhan. Khong loc theo gio: nguoi dang dung day biet ro khach vua
   tra luc nao, chinh xac hon moi khung gio may tu dat.

   `siName` rong nghia la bill CHUA LUU: luc do chi xem cho biet tien da ve
   chua, khong gan duoc vao dau. Luu bill xong bam lai o man danh sach thi
   moi gan. */
/* v610 (anh Viet 24/10/2026, bill TCVEHQHG cua diem TCV): khach xin so tai
   khoan roi chuyen THANG vao tai khoan chinh cong ty. Tien ve SePay that,
   nhung bang nay chi soi tai khoan ao cua diem nen khong bao gio thay. Nay
   co hai hang chip:
     - tai khoan: cua diem / vao thang tai khoan chinh / tat ca
     - ngay: ngay cua bill, hom truoc, hom sau (khach chuyen truoc mot hom)
   Khoan khong nam trong tai khoan ao cua diem thi chi Quan ly cua hang va
   Ke toan gan duoc (may chu tra `duoc_gan`, chan that o pos_gan_tien).
   `tuyChon.quay`: man Doi soat chuyen khoan truyen diem cua bill vao, vi o
   do khong co posQuay. */
function posDtCong(iso, n) {
  var d = new Date(String(iso || today()).slice(0, 10) + 'T12:00:00');
  d.setDate(d.getDate() + n);
  return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
}
async function posSheetDoTien(tien, siName, sauKhiGan, tuyChon) {
  tuyChon = tuyChon || {};
  var trang = { nguon: '', ngay: tuyChon.ngay || '', goc: '' };
  var quayGui = tuyChon.quay || (siName ? '' : ((posQuay && posQuay.ma) || ''));
  var kq = null, gd = [];
  var ov = document.createElement('div'); ov.className = 'sh';

  async function doc() {
    busy(true);
    try {
      kq = await api('vagabond.ban_hang.pos_do_tien', {
        tien: tien || 0, name: siName || '', quay: quayGui,
        nguon: trang.nguon || '', ngay: trang.ngay || ''
      });
    } catch (e) { busy(false); toast((e && e.message) || 'Không đọc được sao kê.'); return false; }
    busy(false);
    gd = (kq && kq.gd) || [];
    trang.nguon = kq.nguon || 'diem';
    if (!trang.goc) trang.goc = kq.ngay || today();
    trang.ngay = kq.ngay || trang.ngay;
    return true;
  }

  var dong = function (g, i) {
    var khoa = !g.cua_bill && !g.duoc_gan;
    var vien = g.khop ? '#0d9488' : (g.cua_bill ? '#e5e7eb' : '#cbd5e1');
    var nen = g.khop ? '#f0fdfa' : '#fff';
    var mo = g.cua_bill ? 'opacity:.62;' : '';
    return '<div data-gan="' + i + '" style="' + mo + 'display:flex;align-items:center;gap:10px;padding:11px 12px;' +
      'border:1.5px solid ' + vien + ';border-radius:10px;margin-bottom:8px;background:' + nen + ';text-align:left">' +
      '<div style="flex:1;min-width:0">' +
      '<div style="font-size:15px;font-weight:800;color:' + (g.khop ? '#0f766e' : '#374151') + '">' +
      money(g.tien) + ' đ<span style="font-weight:600;color:#6b7280"> · ' + h(g.gio || '') + '</span>' +
      (g.khop ? '<span style="margin-left:8px;font-size:11.5px;background:#ccfbf1;color:#0f766e;border-radius:999px;padding:2px 8px">đúng số tiền</span>' : '') +
      '</div>' +
      (trang.nguon !== 'diem' && g.tk_nhan ? '<div style="font-size:12px;color:#475467;margin-top:2px">🏦 ' + h(g.tk_nhan) + '</div>' : '') +
      '<div style="font-size:11.5px;color:#98a2b3;margin-top:2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' +
      (g.cua_bill ? '⛔ Đã thuộc về ' + h(g.cua_bill) : h(g.mo_ta || '')) + '</div>' +
      /* v628: khoản của bill đã huỷ, hoặc của bill mất trước khi lưu, nói rõ
         vì sao gắn được ngay trên dòng. */
      (g.ghi_chu && !g.cua_bill ? '<div style="font-size:12px;color:#067a5f;margin-top:3px;line-height:1.45">ℹ ' + h(g.ghi_chu) + '</div>' : '') +
      '</div>' +
      (siName && !g.cua_bill ? (khoa
        ? '<span style="flex:none;font-size:12px;font-weight:700;color:#92400e">🔒 Quản lý gắn</span>'
        : '<span style="flex:none;font-size:12.5px;font-weight:700;color:#0d9488">Chọn &#8250;</span>') : '') +
      '</div>';
  };

  function ve() {
    var dem = kq.so_dong_nguon || {}, khop = kq.so_khop_nguon || {};
    var nhanDiem = kq.tk_rieng ? '🏪 Tài khoản điểm' : '🏪 Sao kê chung';
    var chipNguon = [['diem', nhanDiem], ['cty', '🏦 Vào thẳng TK công ty'], ['tat_ca', 'Tất cả']].map(function (c) {
      return posChipNut('data-dtnguon="' + c[0] + '"', h(c[1]) + ' · ' + (dem[c[0]] || 0), trang.nguon === c[0], false, '#0f766e');
    }).join('');
    var chipNgay = [[0, 'Ngày bill ' + posNgayVn(trang.goc)], [-1, 'Hôm trước'], [1, 'Hôm sau']].map(function (c) {
      var ng = posDtCong(trang.goc, c[0]);
      return posChipNut('data-dtngay="' + ng + '"', h(c[1]), trang.ngay === ng, false, '#b45309');
    }).join('');
    var goiY = '';
    if (trang.nguon === 'diem' && khop.cty) {
      goiY = '<div data-dtnguon="cty" style="cursor:pointer;margin:0 0 10px;padding:9px 11px;border-radius:10px;background:#fffbeb;border:1px solid #fde68a;' +
        'font-size:12.5px;color:#92400e;text-align:left;line-height:1.5">💡 Có ' + khop.cty + ' khoản đúng ' + money(kq.tien) +
        ' đ vào thẳng tài khoản chính công ty. Bấm vào đây để xem.</div>';
    }
    var than;
    if (!gd.length) {
      than = '<div style="padding:20px 4px;text-align:center;color:#6b7280;font-size:13.5px;line-height:1.7">' +
        (trang.nguon === 'cty' ? 'Ngày này không có khoản nào vào thẳng tài khoản chính công ty.' :
          trang.nguon === 'tat_ca' ? 'Ngày này chưa có khoản chuyển khoản nào về.' :
            'Ngày này chưa có khoản chuyển khoản nào về tài khoản của điểm bán này.') +
        '<br>Khách vừa chuyển thì chờ vài giây rồi dò lại, hoặc đổi chip tài khoản, chip ngày ở trên.</div>';
    } else {
      than = gd.map(dong).join('');
    }
    /* Noi ro dang soi tai khoan nao. */
    var dauMuc = trang.nguon === 'cty'
      ? 'Tiền khách chuyển tay vào tài khoản chính, không qua mã QR. Tài khoản này còn nhận tiền khách sỉ trả nợ, nên đối chiếu giờ và số tiền thật kỹ.' +
        (kq.gan_ngoai ? '' : '<br><b>Chỉ Quản lý cửa hàng hoặc Kế toán gắn được khoản ở đây.</b>')
      : trang.nguon === 'tat_ca' ? 'Mọi khoản tiền về trong ngày, ghi rõ vào tài khoản nào.'
        : (kq.tk_rieng
          ? 'Tiền về tài khoản <b>' + h(kq.tk_stk || '') + '</b> của điểm này.'
          : '<span style="color:#b45309">⚠ Điểm này chưa khai tài khoản riêng nên đây là sao kê chung của mọi điểm bán. Vào Cài đặt · Tài khoản nhận tiền để khai.</span>');
    ov.innerHTML = '<div class="shb" style="padding:18px 16px calc(env(safe-area-inset-bottom,0px) + 16px);text-align:center">' +
      '<div style="font-size:19px;font-weight:800">Dò tiền chuyển khoản</div>' +
      '<div style="font-size:12.5px;color:#6b7280;margin:2px 0 8px">Cần thu ' + money(tien || kq.tien || 0) + ' đ' +
      (kq.so_khop ? ' · máy thấy ' + kq.so_khop + ' khoản đúng số tiền' : '') + '</div>' +
      '<div style="margin-bottom:10px">' + locGon([{ ten: 'Tài khoản', html: kmHangChip(chipNguon) }, { ten: 'Ngày', ngay: 1, html: kmHangChip(chipNgay) }]) + '</div>' +
      '<div style="font-size:12px;color:#6b7280;margin-bottom:10px;line-height:1.6;text-align:left">' + dauMuc + '</div>' +
      goiY +
      '<div style="max-height:46vh;overflow:auto;text-align:left">' + than + '</div>' +
      (siName
        ? '<div style="font-size:11.5px;color:#98a2b3;margin-top:8px;line-height:1.6;text-align:left">Đối chiếu giờ với điện thoại khách rồi chọn đúng khoản. Máy ghi số tham chiếu ngân hàng và tên người gắn vào hoá đơn, không tự chọn hộ.</div>'
        : '<div style="font-size:11.5px;color:#98a2b3;margin-top:8px;line-height:1.6;text-align:left">Hoá đơn chưa lưu nên chỉ xem cho biết tiền đã về chưa. Lưu xong vào danh sách hoá đơn bấm dò lại thì mới gắn được.</div>') +
      '<button class="btn gh" data-dong style="width:100%;margin:12px 0 0">Đóng</button></div>';
  }

  if (!(await doc())) return;
  ve();
  document.body.appendChild(ov);

  ov.onclick = async function (e) {
    if (e.target === ov || e.target.hasAttribute('data-dong')) return ov.remove();
    var cn = e.target.closest('[data-dtnguon]');
    if (cn) { trang.nguon = cn.getAttribute('data-dtnguon'); if (await doc()) ve(); return; }
    var cg = e.target.closest('[data-dtngay]');
    if (cg) { trang.ngay = cg.getAttribute('data-dtngay'); if (await doc()) ve(); return; }
    var t = e.target.closest('[data-gan]');
    if (!t || !siName) return;
    var g = gd[+t.getAttribute('data-gan')];
    if (!g) return;
    if (g.cua_bill) return toast('Khoản này đã thuộc về ' + g.cua_bill + '.', 4000);
    if (!g.duoc_gan) return toast('Khoản này không vào tài khoản của điểm. Chỉ Quản lý cửa hàng hoặc Kế toán gắn được, nhờ quản lý mở màn Đối soát chuyển khoản.', 6000);
    var lech = Math.round(g.tien - (tien || 0));
    var dong_y = await confirmSheet(
      'Gắn khoản này vào hoá đơn?',
      money(g.tien) + ' đ về lúc ' + (g.gio || '') + (g.tk_nhan ? ' (' + g.tk_nhan + ')' : '') + '.\nHoá đơn ' + siName + ', cần thu ' + money(tien || 0) + ' đ.' +
      (Math.abs(lech) > 1 ? '\n\n⚠ LỆCH ' + money(Math.abs(lech)) + ' đ ' + (lech > 0 ? 'THỪA' : 'THIẾU') + '. Máy vẫn gắn và ghi rõ số lệch vào ghi chú đối soát.' : '') +
      (g.ghi_chu ? '\n\n' + g.ghi_chu : '') +
      '\n\nMáy ghi số tham chiếu ngân hàng vào hoá đơn.',
      'Gắn vào hoá đơn', Math.abs(lech) > 1);
    if (!dong_y) return;
    busy(true);
    try {
      await api('vagabond.ban_hang.pos_gan_tien', { name: siName, gd: g.ten });
      busy(false); ov.remove();
      toast('Đã gắn khoản ' + money(g.tien) + ' đ vào ' + siName + '.');
      if (sauKhiGan) sauKhiGan();
    } catch (err) { busy(false); toast((err && err.message) || 'Không gắn được.'); }
  };
}

function posQrSheet(soPhieu, tien, siName, nguon, maDiem, pt) {
  var q = posTkCk(pt, nguon, maDiem);
  var url = posQrUrl(soPhieu, tien, nguon, maDiem, pt);
  var ov = document.createElement('div'); ov.className = 'sh';
  /* Codex #575: bảng QR cao hơn màn điện thoại nằm ngang; tự cuộn dọc để
     với tới Đổi âm báo, In hoá đơn, Hoá đơn mới. */
  ov.innerHTML = '<div class="shb" style="padding:20px 16px calc(env(safe-area-inset-bottom,0px) + 16px);text-align:center;overflow-y:auto;-webkit-overflow-scrolling:touch">' +
    '<div style="font-size:21px;font-weight:800">Chuyển khoản ' + money(tien) + ' đ</div>' +
    '<div style="font-size:12.5px;color:#6b7280;margin-top:2px">' + h(q.ten || '') + ' · ' + h((q.bank || '') + ' ' + (q.stk || '')) + '</div>' +
    (url ? '<img id="qrsAnh" src="' + url + '" alt="VietQR" style="width:min(300px,72vw);aspect-ratio:1;margin:12px auto 4px;display:block;border:1px solid #e5e7eb;border-radius:14px;background:#fff">' : posQrLoi(q,soPhieu,tien)) +
    '<div style="font-size:13px;color:#374151">Nội dung chuyển khoản: <b>' + h(soPhieu) + '</b></div>' +
    '<div id="qrsBao" style="font-size:12.5px;color:#b45309;margin-top:8px">⏳ Đang chờ tiền về... màn hình tự báo khi SePay nhận đủ.</div>' +
    (typeof gmbMoChonChuong === 'function' ? '<button data-amchon="1" style="min-height:44px;margin-top:6px;padding:0 12px;border:0;background:none;color:#52525b;font-size:13px;text-decoration:underline;cursor:pointer">🎵 Đổi âm báo tiền về</button>' : '') +
    '<div style="display:flex;gap:8px;margin-top:14px">' +
    (posBillVua ? '<button class="btn gh" data-in style="flex:0 0 34%;margin:0">🖨 In hoá đơn</button>' : '') +
    '<button class="btn" data-y style="flex:1;margin:0">Hoá đơn mới</button></div>' +
    (posBillVua ? posNutIn(posBillVua) : '') +
    '</div>';
  document.body.appendChild(ov);
  /* Tien ve la doi ngay thanh nut ghi so - cashier chot bill tai cho. */
  var pid = setInterval(async function () {
    if (!document.body.contains(ov)) return clearInterval(pid);
    try {
      var kq = await api('vagabond.ban_hang.pos_kiem_sepay', { noi_dung: soPhieu, tien: tien });
      var baoCho = ov.querySelector('#qrsBao');
      if (kq && !kq.du && kq.nhieu_ma && baoCho) { baoCho.style.fontSize = '14px'; baoCho.innerHTML = posNhieuMaChu(flt0(kq.nhan_chung)); }
      if (kq && kq.du) {
        clearInterval(pid);
        if (typeof tienBao === 'function') tienBao(kq.nhan, 'ck:' + soPhieu);
        var bao = ov.querySelector('#qrsBao');
        /* v1271: tiền đủ thì cất mã QR, khách sau khỏi quét nhầm mã của bill này. */
        var anhQr = ov.querySelector('#qrsAnh');
        if (anhQr) anhQr.style.display = 'none';
        if (bao) { bao.style.color = '#15803d'; bao.innerHTML = '✅ <b>ĐÃ NHẬN ĐỦ ' + money(kq.nhan) + ' đ</b> - SePay khớp nội dung ' + h(soPhieu) + '.'; }
        var ny = ov.querySelector('[data-y]');
        if (ny && siName) { ny.textContent = 'Lưu đơn - Hoá đơn mới'; ny.setAttribute('data-gs', '1'); }
      }
    } catch (e) { }
  }, 5000);
  ov.onclick = async function (e) {
    if (e.target.hasAttribute('data-amchon')) return gmbMoChonChuong();
    /* In bill / ghi so xong la ve DANH SACH BILL de quan ly thay chip
       trang thai ca (anh Viet 09/08); Bill moi thi ve man bam bill. */
    if (e.target.hasAttribute('data-in')) {
      if (posBillVua) posInBill(posBillVua);
      clearInterval(pid); ov.remove(); posHomNayTxt = null; go(scrPosDs, true);
      return;
    }
    if (e.target.hasAttribute('data-pm')) { if (posBillVua) posPhieuMonMoi(posBillVua); return; }
    if (e.target.hasAttribute('data-tem')) { if (posBillVua) posInTemLy(posBillVua); return; }
    if (!e.target.hasAttribute('data-y')) return;
    var ghiSo = !!(e.target.hasAttribute('data-gs') && siName);
    if (ghiSo) {
      busy(true);
      try { await api('vagabond.ban_hang.pos_luu_don', { name: siName }); busy(false); toast('Đã lưu đơn nháp ' + siName); }
      catch (er) { busy(false); toast((er && er.message) || 'Chưa lưu được đơn', 4000); return; }
    }
    clearInterval(pid); ov.remove(); posHomNayTxt = null; go(ghiSo ? scrPosDs : scrPosQuay, true);
  };
}
var posDangLuu = false;

/* Ma item phi giao (DVBH00001 - ban_hang.MA_PHI_GIAO). */
var POS_MA_PHI_GIAO = 'DVBH00001';
function posLaPhiGiao(ma) { return String(ma || '').trim().toUpperCase() === POS_MA_PHI_GIAO; }
/* Tong tien phi giao dang co trong gio (qty x rate), de hop thoai dien san. */
function posPhiGiaoHienCo(mon) {
  var t = 0;
  (mon || []).forEach(function (m) { if (posLaPhiGiao(m.item_code)) t += flt0(m.qty) * flt0(m.rate); });
  return t || '';
}
async function posHoiPhiGiao() {
  /* Dong sheet chon mon truoc, hop thoai so tien moi len tren cung. */
  document.querySelectorAll('.sh').forEach(function (x) { x.remove(); });
  var hien = posSoTien(posDon.ship);
  var n = await hoiSo('Phí giao thu của khách', 'Số tiền phí giao (đ), không phải số lượng', hien || '');
  if (n === null) return;
  posDon.ship = n ? String(n) : '';
  toast(n ? 'Đã ghi phí giao ' + money(n) + ' đ vào ô Phí giao thu của khách' : 'Đã bỏ phí giao', 3500);
  go(scrPosQuay, true);
}

/* ------- v1307: nhắc chọn nhầm phương thức, nguồn (phép soi: ban_hang.soi_nham) ------- */
var posDangSoi = false, posNhamNho = {};
/* Ô mã của cách trả này không bắt buộc mang mã thẻ, sàn: mã còn sót là gõ cho cách trả trước. */
function posNhamAnMa() { return posLaCk(posDon.pt) || posDon.pt === 'Tiền mặt'; }
function posNhamHoi(laApp) {
  return { pt: posDon.pt || '', ma: laApp ? (posDon.ma || '') : (posDon.mtc || ''), nguon: posNguonThuc(), bill: posDon.bill || '', an_ma: !laApp && posNhamAnMa() ? 1 : 0 };
}
/* Chưa chọn cách trả mà bấm Thu tiền: hỏi ngay tại chỗ. Trả cách đã chọn, hoặc '' nếu đóng hộp. */
async function posHoiPt(phaiThu) {
  var ds = posDsPt();
  /* Bill 0 đồng không có gì để trả: ghi Tiền mặt như trước nay. */
  if (phaiThu <= 0 && ds.some(function (p) { return p.v === 'Tiền mặt'; })) return 'Tiền mặt';
  return (await hoiChon('Khách trả bằng gì?', 'Phải thu <b>' + money(phaiThu) + ' đ</b>. Đơn của app giao hàng thì đóng hộp này, chọn lại Nguồn đơn.',
    ds.map(function (p) { return { k: p.v, nhan: p.v }; }), null, true)) || '';
}
/* Nguồn máy đoán phải có ở điểm bán đang đứng. */
function posNhamDuoc(d) { return !d.nguon || posDsCheDo().some(function (x) { return x.v === d.nguon; }); }
function posNhamDoi(d) {
  var laApp = posDon.che_do !== 'Tại chỗ' && posDon.che_do !== 'Mang về';
  var ma = laApp ? (posDon.ma || '') : (posDon.mtc || '');
  if (d.nguon) {
    posDon.che_do = d.nguon;
    var sangApp = d.nguon !== 'Tại chỗ' && d.nguon !== 'Mang về';
    posDon.ma = sangApp ? ma : ''; posDon.mtc = sangApp ? '' : ma;
  }
  posDon.pt = d.pt;
  if (posLaCk(d.pt)) posDon.mtc = '';
  toast('Đã ' + nhamNhan(d).replace('Đổi', 'đổi') + '. Kiểm lại rồi bấm lưu.', 4000);
  return go(scrPosQuay, true);
}
/* Dòng nhắc ngay dưới ô mã, hiện lúc vừa gõ xong, không bật hộp chắn màn. */
function posNhamKhoa() {
  if (!posDon) return null;
  var t = posNhamHoi(posDon.che_do !== 'Tại chỗ' && posDon.che_do !== 'Mang về');
  return { t: t, khoa: [t.pt, t.ma, t.nguon, t.bill, t.an_ma].join('|') };
}
async function posNhamVe() {
  var o = document.getElementById('posNham'), k = posNhamKhoa();
  if (!o || !k) return;
  if (!String(k.t.ma).trim()) { o.innerHTML = ''; return; }
  if (!posNhamNho[k.khoa]) {
    k.t.chi_ma = 1;
    var ds = await nhamSoi(k.t);
    /* Trong lúc chờ có thể đã đổi cách trả hoặc sang bill khác. */
    o = document.getElementById('posNham');
    var k2 = posNhamKhoa();
    if (!o || !k2 || k2.khoa !== k.khoa) return;
    posNhamNho[k.khoa] = { ds: ds };
  }
  var x = posNhamNho[k.khoa].ds[0];
  if (!x) { o.innerHTML = ''; return; }
  var doi = (x.doi || []).filter(posNhamDuoc);
  o.innerHTML = '<div role="status" style="margin-top:8px;padding:11px 12px;background:#fffbeb;border:1.5px solid #fcd34d;border-radius:12px;color:#92400e;font-size:14px;line-height:1.5">' +
    '<b>' + (nhamTrung(x) ? 'Có lưu trùng không?' : 'Có chọn nhầm không?') + '</b> ' + h(x.cau) +
    doi.map(function (d, i) { return '<button type="button" class="btn gh" data-nhamdoi="' + i + '" style="margin:8px 0 0;min-height:44px">' + h(nhamNhan(d)) + '</button>'; }).join('') + '</div>';
  o.onclick = function (e) {
    var b = e.target.closest('[data-nhamdoi]');
    if (b) { posDoc(); posNhamDoi(doi[+b.getAttribute('data-nhamdoi')]); }
  };
}

/* ------- v1323: nút Chụp, hệ thống đọc ảnh đơn app và bill cà thẻ (anh Việt chọn 31/12/2026) -------
   Chỉ điền sẵn vào bill đang mở cho thu ngân xem lại: không tự lưu, không chặn. Đọc ảnh: doc_anh_quay.doc. */
function posLaApp(d) { return d.che_do !== 'Tại chỗ' && d.che_do !== 'Mang về'; }
function posCoSan() { return posDsCheDo().some(function (n) { var p = ptTheoNguon(n.v); return p.length === 1 && p[0].v === n.v; }); }
function posLaThe(pt) { return /^Thẻ/.test(pt || ''); }
function posNutChup(loai, chu) {
  return '<button type="button" class="btn gh" data-chup="' + loai + '" style="margin:10px 0 0;width:100%;min-height:44px;font-size:14px">📷 ' + chu + '</button>';
}
function posAnhChuoi(b) {
  return new Promise(function (ok, hong) {
    var f = new FileReader();
    f.onload = function () { ok(f.result); };
    f.onerror = function () { hong(new Error('Không đọc được ảnh, vui lòng chụp lại.')); };
    f.readAsDataURL(b);
  });
}
function posChup(loai) {
  posDoc();
  var d = posDon;
  vdChupAnh(async function (b) {
    var r;
    try {
      if (!b) throw new Error('Không đọc được ảnh, vui lòng chụp lại.');
      if (loai === 'app') await posTaiMon();
      r = await api('vagabond.doc_anh_quay.doc', { anh: await posAnhChuoi(b), loai: loai }) || {};
    } catch (e) { busy(false); return baoTin(errMsg(e), 'Chưa đọc được ảnh'); }
    busy(false);
    /* Trong lúc chờ đã sang bill khác hoặc rời màn thì bỏ kết quả, không điền nhầm bill. */
    if (posDon !== d || S.stack[S.stack.length - 1] !== scrPosQuay) return toast('Đã rời bill lúc chụp nên không điền kết quả. Chụp lại nếu cần.', 5000);
    if (r.loai !== (loai === 'app' ? 'don_app' : 'bill_the')) {
      return baoTin(r.loai === 'don_app' ? 'Đây là đơn của app giao hàng. Bấm Chụp đơn app ở khối Nguồn đơn.'
        : r.loai === 'bill_the' ? 'Đây là bill cà thẻ. Chọn cách trả bằng thẻ rồi bấm Chụp bill thẻ.'
        : 'Trong ảnh không thấy ' + (loai === 'app' ? 'đơn của app giao hàng' : 'bill cà thẻ') + '. Chụp lại gần hơn, đủ sáng, hoặc nhập tay.', 'Ảnh chưa đúng');
    }
    posDoc();
    return loai === 'app' ? posDienApp(d, r) : posDienThe(d, r);
  });
}
/* Giá không lấy từ ảnh: luôn theo bảng giá của điểm bán. Trả false khi món không bán được ở đây. */
function posThemTuAnh(d, m) {
  var x = (dsItemsCache || []).filter(function (y) { return y.name === m.item_code; })[0], gia = x ? posGiaMon(x, posQuay) : 0;
  if (!x || !gia) return false;
  var i = m.gc ? -1 : posDongCong(d.mon, m.item_code);
  if (i >= 0) d.mon[i].qty += m.qty;
  else d.mon.push({ item_code: x.name, ten: x.item_name, qty: m.qty, rate: gia, anh: x.image || '', nhom: x.item_group || '', tc: [], gc: m.gc || '', viet: m.viet || '' });
  return true;
}
/* Mã bỏ đầu GF-, XSM-: thu ngân gõ tắt 689 vẫn là GF-689. */
function posMaTran(ma) { return String(ma || '').trim().toUpperCase().replace(/^#|^(GF|XSM)-/, ''); }
async function posDienApp(d, r) {
  var ds = r.mon || [], la = r.la || [], them = false, a = d.anhApp, coMon = d.mon.length > 0, khac = '';
  if (!ds.length && !la.length) return baoTin('Thấy đơn nhưng chưa đọc được món nào. Chụp lại gần hơn, thấy đủ tên món và số lượng.', 'Chưa đọc được món');
  if (d.mon.length) {
    var c = await hoiChon('Bill đang có món rồi', 'Ảnh có ' + (ds.length + la.length) + ' dòng món.', [
      { k: 'them', nhan: 'Thêm vào bill', mo_ta: 'Đơn dài phải chụp hai ảnh thì chọn mục này. Món có ở cả hai ảnh sẽ bị cộng hai lần.' },
      { k: 'thay', nhan: 'Thay hết món đang có', mo_ta: 'Bỏ các món đang có, lấy theo ảnh vừa chụp.' }], null, true);
    if (!c || posDon !== d) return;
    them = c === 'them';
  }
  if (!them) { d.mon = []; d.combo = []; }
  la = la.slice();
  ds.forEach(function (m) { if (!posThemTuAnh(d, m)) la.push({ ten: m.viet, qty: m.qty, gc: m.gc, gan: [], ko_gia: 1 }); });
  var co = r.san && posDsCheDo().some(function (n) { return n.v === r.san; });
  if (them && posLaApp(d) && ((r.san && r.san !== d.che_do) || (r.ma && d.ma && posMaTran(r.ma) !== posMaTran(d.ma)))) {
    /* Hai ảnh của hai đơn khác nhau: giữ nguồn, mã đang có và nhắc, không ghi đè âm thầm. */
    khac = [r.san, r.ma].filter(Boolean).join(' ');
  } else {
    /* Đổi app, hoặc thay đơn mới mà ảnh không đọc được mã: mã đang có là của đơn trước (Codex PR 1375). */
    if ((co && d.che_do !== r.san) || (!them && (coMon || (a && a.ma && d.ma === a.ma)))) { d.ma = ''; d.mtc = ''; }
    if (co) {
      d.che_do = r.san;
      if (r.ma) d.ma = r.ma;
    }
  }
  d.anhApp = { khac: khac || (them && a && a.khac) || '', ma: d.ma, san: r.san || '', co_san: co ? 1 : 0, tong: Math.max(r.tong || 0, (them && a && a.tong) || 0), la: (them && a ? a.la : []).concat(la) };
  toast('Đã điền từ ảnh. Xem lại món, mã đơn rồi bấm lưu.', 4000);
  return go(scrPosQuay, true);
}
function posDienThe(d, r) {
  /* Chụp lại mà không dùng được thì mã của ảnh trước cũng bỏ, không để bill mang mã cũ. */
  if ((r.hong || !r.ma) && d.anhThe && d.mtc === d.anhThe.ma) { d.mtc = ''; d.anhThe = null; go(scrPosQuay, true); }
  if (r.hong) return baoTin('Bill này ghi huỷ hoặc không thành công, có thể khách chưa trả tiền. Kiểm lại trên máy cà thẻ.', 'Kiểm lại bill thẻ');
  if (!r.ma) return baoTin('Chưa đọc rõ mã trên bill. Chụp lại gần hơn, đủ sáng, hoặc nhập tay.', 'Chưa đọc được mã');
  if (r.pt && r.pt !== d.pt && posDsPt().some(function (p) { return p.v === r.pt; })) d.pt = r.pt;
  d.mtc = r.ma;
  d.anhThe = { ma: r.ma, tien: r.tien || 0, pt: r.pt || '' };
  posxToiTt = true;
  toast('Đã điền mã ' + r.ma + '. So lại với bill rồi bấm Thu tiền.', 4000);
  return go(scrPosQuay, true);
}
/* THUẦN: các câu cần nhìn lại của phần điền từ ảnh, dùng cho cả màn lẫn hộp xác nhận lưu. */
function posAnhNhac(d, phaiThu) {
  var ra = [], a = d.anhApp, t = d.anhThe;
  if (a && a.la.length && d.mon.length) ra.push('Còn ' + a.la.length + ' món trên ảnh chưa chọn.');
  if (a && posLaApp(d) && d.mon.length) {
    var gio = d.mon.reduce(function (s, m) { return s + (posLaPhiGiao(m.item_code) ? 0 : m.qty); }, 0);
    if (a.khac) ra.push('Ảnh vừa thêm là đơn ' + a.khac + ', khác đơn đang nhập ' + [d.che_do, d.ma].filter(Boolean).join(' ') + '. Kiểm lại có gộp nhầm hai đơn không.');
    if (!a.la.length && a.tong && a.tong !== gio) ra.push('Đơn trên ảnh ghi ' + money(a.tong) + ' món, bill đang có ' + money(gio) + '.');
  }
  if (t && posLaThe(d.pt) && d.mtc === t.ma && t.pt && t.pt !== d.pt) ra.push('Bill này của máy ' + t.pt.replace('Thẻ - ', '') + ', đang chọn ' + d.pt + '.');
  if (t && posLaThe(d.pt) && d.mtc === t.ma && t.tien && Math.abs(t.tien - phaiThu) >= 1) ra.push('Bill cà thẻ ghi ' + money(t.tien) + ' đ, phải thu ' + money(phaiThu) + ' đ.');
  return ra;
}
function posAnhKhung(vang, than) {
  return '<div role="status" style="margin:10px 0 4px;padding:11px 12px;border-radius:12px;font-size:14px;line-height:1.5;' +
    (vang ? 'background:#fffbeb;border:1.5px solid #fcd34d;color:#92400e' : 'background:#f0fdf4;border:1.5px solid #bbf7d0;color:#166534') + '">' + than + '</div>';
}
function posAnhKhoiApp(d) {
  var a = d.anhApp;
  if (!a || !(posLaApp(d) || a.la.length || !a.co_san)) return '';
  var nhac = posAnhNhac(d, 0), than = '<b>Đã điền từ ảnh.</b> Xem lại từng món với đơn trên app.';
  if (!a.co_san && !posLaApp(d)) nhac.push(a.san ? 'Điểm bán này không có nguồn ' + a.san + ', chọn lại Nguồn đơn.' : 'Chưa rõ đơn của app nào, chọn Nguồn đơn.');
  else if (posLaApp(d) && !String(d.ma || '').trim()) nhac.push('Chưa đọc được mã đơn, nhập ở ô mã.');
  if (nhac.length) than += '<br>' + nhac.map(h).join('<br>');
  a.la.forEach(function (x, i) {
    than += '<div style="margin-top:10px;padding-top:9px;border-top:1px solid #fcd34d"><b>' + h(x.ten) + '</b> x' + (x.qty || '?') + (x.gc ? ' · ' + h(x.gc) : '') +
      (x.ko_gia ? '<br>Món này chưa có giá bán ở đây.' : !x.qty ? '<br>Chưa đọc được số lượng, chọn món rồi nhập số.' : '') +
      '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:8px">' +
      x.gan.map(function (g, k) { return '<button type="button" class="btn gh" data-anhgan="' + i + '-' + k + '" style="margin:0;width:auto;min-height:44px;font-size:14px;padding:8px 12px">' + h(g.ten) + '</button>'; }).join('') +
      '<button type="button" class="btn gh" data-anhtim="' + i + '" style="margin:0;width:auto;min-height:44px;font-size:14px;padding:8px 12px">Tìm món khác</button>' +
      '<button type="button" class="btn gh" data-anhbo="' + i + '" style="margin:0;width:auto;min-height:44px;font-size:14px;padding:8px 12px">Bỏ dòng này</button></div></div>';
  });
  return posAnhKhung(nhac.length, than);
}
function posAnhKhoiThe(d, phaiThu) {
  var t = d.anhThe;
  if (!t || !posLaThe(d.pt) || d.mtc !== t.ma) return '';
  var nhac = posAnhNhac(Object.assign({}, d, { anhApp: null }), phaiThu);
  return posAnhKhung(nhac.length, '<b>Đã điền mã ' + h(t.ma) + ' từ ảnh.</b> ' + (nhac.length ? nhac.map(h).join('<br>') : 'So lại với bill' + (t.tien ? ', số tiền đã khớp.' : '.')));
}
/* Chọn món cho một dòng máy chưa chắc. Ảnh không đọc được số lượng thì hỏi, không tự để 1 (Codex PR 1375). */
async function posAnhChon(i, ma) {
  var d = posDon, a = d.anhApp, x = a && a.la[i], sl = x && x.qty;
  if (!x) return;
  if (!sl) {
    sl = posSoTien(await hoiSo('Số lượng trên đơn', h(x.ten), ''));
    i = d.anhApp === a ? a.la.indexOf(x) : -1;
    if (posDon !== d || i < 0) return;
    if (!sl) return toast('Chưa có số lượng nên chưa thêm "' + x.ten + '".', 4500);
  }
  if (!posThemTuAnh(d, { item_code: ma, qty: sl, gc: x.gc, viet: x.ten })) return toast('Món này chưa có giá bán ở đây. Nhờ Sales đặt giá rồi bấm lại.', 4500);
  a.la.splice(i, 1);
  return go(scrPosQuay, true);
}
function posAnhBam(e) {
  var t = e.target.closest('[data-chup]');
  if (t) { posChup(t.getAttribute('data-chup')); return true; }
  t = e.target.closest('[data-anhgan]');
  if (t) { var v = t.getAttribute('data-anhgan').split('-'); posDoc(); posAnhChon(+v[0], posDon.anhApp.la[+v[0]].gan[+v[1]].item_code); return true; }
  t = e.target.closest('[data-anhtim]');
  if (t) {
    var i = +t.getAttribute('data-anhtim'), x = posDon.anhApp.la[i], d = posDon;
    posDoc();
    /* Dùng lại bảng Chọn món có ảnh, ô tìm; chọn một món là đóng bảng. */
    posTaiMon().then(function () {
      var bang = posNguonMon();
      posSheetMon(bang.ds().filter(function (o) { return !o.combo && !/^KMCB/i.test(o.value) && !posLaPhiGiao(o.value); }), function (o) {
        if (posDon !== d || d.anhApp.la.indexOf(x) < 0) return 0;
        if (o.gia) Array.prototype.forEach.call(document.querySelectorAll('.sh'), function (z) { z.remove(); });
        posAnhChon(d.anhApp.la.indexOf(x), o.value);
        return 0;
      }, function () { go(scrPosQuay, true); }, bang.dem);
      toast('Chọn món cho "' + x.ten + '".', 4000);
    }, function () { toast('Không tải được danh mục món'); });
    return true;
  }
  t = e.target.closest('[data-anhbo]');
  if (t) { posDoc(); posDon.anhApp.la.splice(+t.getAttribute('data-anhbo'), 1); go(scrPosQuay, true); return true; }
  return false;
}

/* Những gì bill sẽ ghi xuống: đổi một thứ trong lúc đang kiểm là phải kiểm lại từ đầu. */
function posDauBill(d) {
  return JSON.stringify([d.bill, d.che_do, d.pt, d.ma, d.mtc, d.mon, d.giam, d.ship, d.km, d.ctkm, d.combo, d.maVc, d.diemVe, d.khach_no, d.khach_ma, d.ten, d.sdt, d.so_ban, d.ghi_chu, d.xhd_mo, d.xh]);
}
async function posLuuDon() {
  /* Bam hai lan lien la ra hai bill cung so tien - khoa lai cho chac. */
  if (posDangLuu) return;
  posDoc();
  if (!posDon.mon.length) return toast('Hoá đơn chưa có món nào.');
  var thieuGia = posDon.mon.filter(function (m) { return !m.rate; });
  if (thieuGia.length) return toast('Món ' + thieuGia[0].ten + ' chưa có giá, bấm vào tên món để nhập.');
  /* Tinh lai khuyen mai ngay truoc khi chot: gio hang co the vua doi ma
     man hinh chua kip ve lai. Tính xong mới đọc nguồn, số giảm: trong lúc chờ thu ngân còn bấm được. */
  var billDau = posDon;
  await posTinhKm();
  if (posDon !== billDau) return;
  posDoc();
  if (!posDon.mon.length) return toast('Hoá đơn chưa có món nào.');
  var laApp = posDon.che_do !== 'Tại chỗ' && posDon.che_do !== 'Mang về';
  var nguon = posNguonThuc();
  var giamTay = posSoTien(posDon.giam), dua = posSoTien(posDon.dua);
  var tong = posDon.mon.reduce(function (t, m) { return t + m.qty * m.rate; }, 0);
  var giamKm = (posDon.kmKq && posDon.kmKq.tong_giam) || 0;
  var giam = giamTay + giamKm;
  var giamDiem = (posDon.diemVe && posDon.diemVe.so_tien) || 0;
  var ship = posSoTien(posDon.ship);
  var phaiThu = Math.max(0, tong - giam - giamDiem) + ship;
  if (laApp && !(posDon.ma || '').trim()) return toast('Đơn ' + posDon.che_do + ' phải nhập mã đơn bên app để đối soát.');
  if (!laApp && !posDon.pt) {
    if (posDangSoi) return;
    posDangSoi = true;
    var ptMoi;
    try { ptMoi = await posHoiPt(phaiThu); } finally { posDangSoi = false; }
    if (!ptMoi) return;
    posDon.pt = ptMoi;
    /* Cách trả cần thêm bước (mã QR, mã trên bill thẻ, chọn khách nợ) thì về màn cho làm bước đó. */
    if (ptMoi !== 'Tiền mặt') { posxToiTt = true; return go(scrPosQuay, true); }
  }
  if (!laApp) {
    /* Cong no ma khong biet no cua ai thi cuoi thang khong doi duoc. */
    if (posDon.pt === 'Công nợ' && !(posDon.khach_no && posDon.khach_no.ma)) {
      return toast('Bán công nợ phải chọn khách hàng để còn theo dõi và thu sau.', 4000);
    }
    var qp = quyPt(posDon.pt) || {};
    if (qp.bat && !(posDon.mtc || '').trim()) return toast('Phương thức ' + posDon.pt + ' bắt buộc nhập ' + (qp.nhan || 'mã tham chiếu') + '.');
    /* Chuyen khoan: noi dung khach chuyen chinh la ma bill in trong QR. */
    if (posLaCk(posDon.pt) && !(posDon.mtc || '').trim()) posDon.mtc = posDon.bill || '';
  }
  /* v1307: hỏi trước hộp xác nhận thu tiền, để hộp đó luôn ghi đúng cách trả cuối cùng. */
  if (posDangSoi) return;
  posDangSoi = true;
  var nham;
  var tNham = posNhamHoi(laApp);
  tNham.tien = phaiThu; tNham.quay = posQuay.ma || '';
  if (!laApp) tNham.mon = JSON.stringify(posDon.mon.map(function (m) { return { item_code: m.item_code, qty: m.qty }; }));
  /* v1323: từ đây tới lúc thu ngân xác nhận, bill không được đổi bên dưới. Trước đây giữa hai câu hỏi có một nhịp
     chờ mạng bấm được: đổi nguồn lúc đó thì hộp ghi một đằng, hoá đơn lưu một nẻo. */
  var dau = posDauBill(posDon);
  var conNguyen = function () {
    if (posDon === billDau && posDauBill(posDon) === dau) return true;
    toast('Hoá đơn vừa thay đổi. Kiểm lại rồi bấm lưu lần nữa.', 4500);
    if (posDon === billDau && S.stack[S.stack.length - 1] === scrPosQuay) go(scrPosQuay, true);
    return false;
  };
  try { nham = await nhamHoi(tNham, posNhamDuoc); } finally { posDangSoi = false; }
  if (nham.k === 'sua') return;
  if (!conNguyen()) return;
  if (nham.k === 'doi') return posNhamDoi(nham.doi);
  /* Giữ Tiền mặt, Chuyển khoản thì bỏ mã thẻ gõ dở: để lại là bill chuyển khoản mang mã thẻ, SePay không khớp được. */
  if (!laApp && posNhamAnMa()) posDon.mtc = posLaCk(posDon.pt) ? (posDon.bill || '') : '';
  dau = posDauBill(posDon);
  var canhBao = (!laApp && posDon.pt === 'Tiền mặt' && dua && dua < phaiThu) ? '\n⚠ Khách mới đưa ' + money(dua) + ' đ, còn thiếu ' + money(phaiThu - dua) + ' đ.' : '';
  posAnhNhac(posDon, phaiThu).forEach(function (c) { canhBao += '\n⚠ ' + c; });
  /* Hai bill giong het nhau trong vong hai phut thuong la bam trung. */
  busy(true);
  try {
    /* Khách đang chờ: danh sách về trễ quá 3 giây thì bỏ qua câu nhắc bấm trùng. */
    var kqT = await Promise.race([api('vagabond.ban_hang.pos_ds_bill', { quay: posQuay.ma || '' }), new Promise(function (r) { setTimeout(r, NHAM_CHO); })]);
    var gio = Date.now();
    var trung = ((kqT && kqT.bill) || []).filter(function (r) {
      var t = new Date(String(r.creation || '').replace(' ', 'T')).getTime();
      return Math.abs((r.grand_total || 0) - phaiThu) < 1 && (gio - t) < 2 * 60 * 1000;
    });
    if (trung.length) canhBao += '\n⚠ CÓ ' + trung.length + ' HOÁ ĐƠN CÙNG SỐ TIỀN ' + money(phaiThu) + ' đ vừa lưu chưa đầy 2 phút. Có phải bấm trùng không? Kiểm trong danh sách hoá đơn trước khi thu tiếp.';
  } catch (e) { }
  busy(false);
  /* Câu trả lời về trễ hơn 3 giây chờ: chưa hỏi được thì ghi ngay trong hộp xác nhận. */
  if (!nham.hoi) (NHAM_NHO[nhamKhoa(tNham)] || []).forEach(function (x) { canhBao += '\n⚠ ' + x.cau; });
  var ok = await confirmSheet(
    (laApp ? 'Lưu hoá đơn ' : 'Thu ') + money(phaiThu) + ' đ - ' + (laApp ? posDon.che_do : posDon.pt),
    posQuay.ten + ' · ' + posDon.che_do + '\n' + posDon.mon.map(function (m) { return m.ten + ' x' + money(m.qty); }).join(', ') +
    (giamKm ? '\n' + ((posDon.kmKq.ap || []).map(function (a) { return a.ten + ' −' + money(a.giam) + ' đ'; }).join('\n')) : '') +
    (giamTay ? '\nGiảm tay ' + money(giamTay) + ' đ' : '') +
    (ship ? '\nPhí giao ' + money(ship) + ' đ' : '') +
    (giamDiem ? '\nTrừ ' + money(posDon.diemVe.so_diem) + ' điểm thành viên −' + money(giamDiem) + ' đ' : '') + canhBao,
    laApp ? 'Lưu hoá đơn' : 'Thu tiền, lưu hoá đơn');
  if (!ok || !conNguyen()) return;
  var otpKm = await posXinOtpKm();
  if (!conNguyen()) return;
  if (posDon.kmKq && posDon.kmKq.can_otp && !otpKm) return toast('Chưa có mã OTP nên chưa lưu được hoá đơn.', 4000);
  if (posDangLuu) return;
  posDangLuu = true;
  busy(true);
  var r;
  try {
    r = await api('vagabond.ban_hang.tao_don_tay', {
      ngay: today(), nguon: nguon, ma_don: laApp ? (posDon.ma || '') : posDon.bill, ten_khach: posDon.ten || '', dien_thoai: posDon.sdt || '',
      /* Gui ca phuong thuc cua don cua san. May chu van la noi chot: nguon
         chi di mot phuong thuc thi `_kiem_pt` nan ve dung phuong thuc do,
         gui sai cung khong vao duoc. Nhung nguon di duoc hai phuong thuc
         thi phai gui, khong thi lua chon cua thu ngan roi mat. */
      pt: posDon.pt || '', ma_tham_chieu: laApp ? (posDon.ma || '') : (posDon.mtc || ''),
      items: JSON.stringify(posDon.mon.map(function (m) { return { item_code: m.item_code, qty: m.qty, rate: m.rate, tuy_chon: (m.tc || []).join(', '), ghi_chu: posGcGui(m, posMaAppHienTai()), combo: m.combo || '', combo_ma: m.combo_ma || '' }; })),
      gia_theo_diem: 1,
      giam_gia: giamTay, phi_ship: ship, quay: posQuay.ma || '', so_ban: posDon.so_ban || '',
      khach_no: (posDon.khach_no && posDon.khach_no.ma) || '',
      khach_ma: posDon.khach_ma || '',
      /* CHI gui ma chuong trinh, KHONG gui so tien giam - may chu tu tinh
         lai tu gio hang (anh Viet 11/08/2026). */
      ctkm_ap: JSON.stringify(posDon.ctkm || []),
      combo_ap: JSON.stringify(posDon.combo || []),
      ma_voucher: posDon.maVc || '',
      otp_km: otpKm || '',
      /* Ve tru diem: may chu kiem lai tran tren grand_total THAT roi moi
         tru. May khach khong gui so tien giam. */
      ve_diem: (posDon.diemVe && posDon.diemVe.ve) || '',
      ghi_chu: (posDon.km ? 'KM: ' + posDon.km.ten + (posDon.ghi_chu ? '. ' : '') : '') + (posDon.ghi_chu || ''),
      xhd_mst: posDon.xhd_mo ? (posDon.xh.mst || '') : '',
      xhd_ten: posDon.xhd_mo ? (posDon.xh.ten || '') : '',
      xhd_dia_chi: posDon.xhd_mo ? (posDon.xh.dc || '') : '',
      xhd_email: posDon.xhd_mo ? (posDon.xh.email || '') : ''
    });
  } catch (e) {
    posDangLuu = false; busy(false);
    if (await posGiaVuaDoi(e)) return;
    posDon.kmKq = null; /* tính lại ở lượt vẽ sau: quà ví có thể vừa được dùng ở đơn web */
    return toast((e && e.message) || 'Lưu hoá đơn lỗi, thử lại.', 4000);
  }
  posDangLuu = false;
  busy(false);
  posChoCkXoa(posDon.bill);
  var chuyenTu = posDon.chuyen_tu || null;
  var thu = (r && r.grand_total) || phaiThu;
  /* So diem VUA CONG cua chinh hoa don nay. Khong bay so du con lai: so du
     la thu chi chu the moi can biet, con so vua cong thi ai nhin cung chi
     suy ra duoc tu tong tien tren man, khong lo them gi. */
  cfdCamOn(thu, (r && r.diem && r.diem.tich) || 0);
  var laCK = !laApp && posLaCk(posDon.pt);
  var ptCk = posDon.pt;
  var thoi = !laApp && posDon.pt === 'Tiền mặt' && dua >= thu ? dua - thu : 0;
  var maCk = posDon.mtc || posDon.bill || '';
  /* Nguon phai doc TRUOC khi mo bill moi: posMoi() dat lai che_do ve
     "Tai cho", doc sau la don Mang ve lai ra ma QR cua nguon Tai cho. */
  var nguonCk = posNguonThuc();
  /* Giu ban sao de in bill ngay, truoc khi mo bill moi. */
  posBillVua = {
    name: (r && r.name) || '', bill: posDon.bill, mon: posDon.mon.slice(),
    tong: tong, giam: giam + ((r && r.tru_diem && r.tru_diem.so_tien) || 0), giamTay: giamTay,
    truDiem: (r && r.tru_diem) || null,
    kmAp: ((posDon.kmKq && posDon.kmKq.ap) || []).slice(),
    thu: thu, pt: laApp ? posDon.che_do : posDon.pt,
    /* mtc PHAI co mat. Tem in ra ghep "GrabFood 678" tu nguon cong ma tham
       chieu; thieu o nay thi ham in tem khong tim thay ma nao, va con so
       De go vao chip 678 chi song tren man hinh chu khong bao gio di toi
       may in (De bao 19/08/2026). Voi don san thi ma nam o posDon.ma, voi
       don thuong thi nam o posDon.mtc - dung dung cach may chu nhan. */
    mtc: laApp ? (posDon.ma || '') : (posDon.mtc || ''),
    quay: (posQuay && posQuay.ma) || '', nguon: nguonCk,
    ghi_chu: posDon.ghi_chu || '', ten: posDon.ten || '', so_ban: posDon.so_ban || '', tam_tinh: 0,
    diem: (r && r.diem) || null
  };
  posDon = posMoi();
  posHomNayTxt = null;
  /* v628 TH3: bill lập lại sau khi huỷ bill chọn nhầm điểm. Máy chuyển ngay
     khoản tiền của bill cũ sang bill này, không bắt thu ngân dò tay. */
  if (chuyenTu && r && r.name) {
    busy(true);
    var kqChuyen = null;
    try { kqChuyen = await api('vagabond.ban_hang.pos_chuyen_tien', { tu: chuyenTu.name, den: r.name }); }
    catch (eC) { kqChuyen = { chuyen: 0, ly_do: (eC && eC.message) || 'Chưa chuyển được tiền.' }; }
    busy(false);
    if (kqChuyen && kqChuyen.chuyen) {
      toast('Đã chuyển ' + money(kqChuyen.nhan || 0) + ' đ từ bill ' + (chuyenTu.ma || chuyenTu.name) + ' sang ' + r.name + '.', 5000);
      return go(scrPosDs, true);
    }
    baoTin(((kqChuyen && kqChuyen.ly_do) || 'Chưa chuyển được tiền.') + '\n\nMở bill ' + r.name + ' trong danh sách, bấm Dò tiền chuyển khoản để gắn khoản của bill cũ.', 'Bill đã lưu, tiền chưa chuyển');
    return go(scrPosDs, true);
  }
  /* Van la ma QR khach da quet luc nay, khong doi sang so phieu - de neu
     khach chua chuyen kip thi quet lai van ra dung noi dung. */
  if (laCK) return posQrSheet(maCk, thu, (r && r.name) || '', nguonCk, '', ptCk);
  /* Đơn hàng tặng: đưa thẳng sang màn bill để khai loại tặng và lý do. Bỏ
     qua bảng "đã thu" vì đơn tặng không thu đồng nào, và việc còn dở là
     khai chứ không phải in. */
  if (posBillVua.pt === 'Hàng tặng' && posBillVua.name) {
    toast('Đơn hàng tặng: khai loại tặng và lý do để giám đốc duyệt.', 4500);
    var tenTang = posBillVua.name;
    return go(function () { return scrPosBill(tenTang); }, true);
  }
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb" style="padding:22px 16px calc(env(safe-area-inset-bottom,0px) + 16px);text-align:center">' +
    '<div style="font-size:44px">✅</div>' +
    '<div style="font-size:19px;font-weight:700;margin:6px 0 2px">Đã thu ' + money(thu) + ' đ</div>' +
    (thoi ? '<div style="font-size:17px;color:#0f766e;font-weight:700">Thối khách ' + money(thoi) + ' đ</div>' : '') +
    '<div style="font-size:12.5px;color:#a0a6b4;margin-top:6px">' + h((r && r.name) || '') + ' · ghi sổ ngay tại quầy trong Hoá đơn hôm nay</div>' +
    (r && r.khach_sdt ? '<div style="font-size:13px;color:#0b7c93;margin-top:6px">Hoá đơn đã gắn hồ sơ khách ' + h(posBillVua.ten || r.khach_sdt) + '. Lần sau nhập số là ra.</div>' : '') +
    '<div style="display:flex;gap:8px;margin-top:16px">' +
    '<button class="btn gh" data-in style="flex:1;margin:0">🖨 In hoá đơn</button>' +
    '<button class="btn" data-y style="flex:1;margin:0">🧾 Hoá đơn mới</button></div>' +
    posNutIn(posBillVua) +
    '<button class="btn gh" data-ds style="margin-top:8px">📋 Về danh sách hoá đơn</button></div>';
  document.body.appendChild(ov);
  ov.onclick = function (e) {
    if (e.target.hasAttribute('data-in')) { posInBill(posBillVua); ov.remove(); go(scrPosDs, true); return; }
    if (e.target.hasAttribute('data-pm')) { posPhieuMonMoi(posBillVua); return; }
    if (e.target.hasAttribute('data-tem')) { posInTemLy(posBillVua); return; }
    if (e.target.hasAttribute('data-ds')) { ov.remove(); go(scrPosDs, true); return; }
    if (e.target === ov || e.target.hasAttribute('data-y')) { ov.remove(); go(scrPosQuay, true); }
  };
}

/* ---------------- Màn Tính tiền bố cục hai cột ----------------
   Anh Việt 31/12/2026 gửi mẫu máy tính tiền quán cà phê: lưới món ảnh to bên trái, giỏ hàng và nút thu
   tiền đứng yên bên phải. Đây là bố cục rộng của CHÍNH scrPosQuay (máy tính, iPad để ngang), không phải
   màn thứ hai: điện thoại và iPad để dọc giữ bố cục dọc. Mọi ô, nút giữ nguyên mã nên phần xử lý dùng
   chung. Lưới món là một phần tử giữ lại qua các lần vẽ (posxEl) để không mất chỗ cuộn, chữ đang tìm. */
var posxEl = null, posxDs = [], posxO = [], posxHien = [], posxSo = 0, posxKhoa = '', posxNguon = null;
var posxPtMo = false, posxToiTt = false, posxMo = { giam: false, khach: false }, posxMoi = '', posxNghe = false, posxTaiLuc = 0, posxTaiKhoa = '';
var POSX_RONG = 1000, POSX_LO = 48, POSX_PT = 3;

function posxRong() { return typeof uiB === 'function' && uiB() && window.innerWidth >= POSX_RONG; }

/* THUẦN. Tách kiểu đá, nóng ở đuôi tên món: "Cà Phê Latte Đá, Đá/Iced" ra gốc "Cà Phê Latte", kiểu "da".
   Chỉ đọc đuôi đúng khuôn đặt tên (Đá/Iced, Nóng/Hot); tên khác để nguyên, không đoán. */
function posTachNhiet(ten) {
  var s = String(ten == null ? '' : ten).trim();
  var m = /,\s*(đá\s*\/\s*iced|nóng\s*\/\s*hot)\s*$/i.exec(s);
  if (!m) return { goc: s, nhiet: '' };
  var nhiet = /iced/i.test(m[1]) ? 'da' : 'nong';
  var goc = s.slice(0, m.index).trim(), chu = nhiet === 'da' ? ' đá' : ' nóng';
  if (goc.length > chu.length && goc.toLowerCase().slice(-chu.length) === chu) goc = goc.slice(0, -chu.length).trim();
  return { goc: goc, nhiet: nhiet };
}
/* THUẦN. Gom món thành ô: hai mã cùng nhóm, cùng gốc, một đá một nóng thì chung một ô hai nút. Trùng
   kiểu (hai mã cùng là đá) thì mỗi mã một ô, không mã nào bị giấu. Món chưa có giá xếp cuối. */
function posGomNhiet(items) {
  var o = [], theo = {};
  (items || []).forEach(function (it) {
    var t = it.combo ? { goc: it.label, nhiet: '' } : posTachNhiet(it.label);
    if (t.nhiet) {
      var k = (it.nhom || '') + '|' + t.goc.toLowerCase(), x = theo[k];
      if (x && !x[t.nhiet]) { x[t.nhiet] = it; x.mon.push(it); return; }
      x = { goc: t.goc, nhom: it.nhom, mon: [it] }; x[t.nhiet] = it;
      if (!theo[k]) theo[k] = x;
      o.push(x); return;
    }
    o.push({ goc: t.goc, nhom: it.nhom, mon: [it] });
  });
  function kem(x) { return x.mon.some(function (m) { return m.combo ? !m.khong_dung : m.gia; }) ? 0 : 1; }
  return o.map(function (x, i) { return { x: x, i: i, k: kem(x) }; })
    .sort(function (a, b) { return a.k - b.k || a.i - b.i; }).map(function (y) { return y.x; });
}

function posxChipCon(it) {
  if (it.con === null || it.con === undefined) return '';
  return '<span class="posx-con' + (it.con <= 0 ? ' het' : '') + '">' + (it.con <= 0 ? 'hết' : 'còn ' + it.con) + '</span>';
}
function posxHinhNhiet(k) { return uiBSvg(k === 'da' ? 'snowflake' : 'coffee', 18); }
function posxOHtml(x, i) {
  var hai = x.da && x.nong, it = x.mon[0];
  var anh = (x.mon.filter(function (m) { return m.img; })[0] || {}).img || '', nho = anhNho(anh);
  var so = x.mon.reduce(function (t, m) { return t + (posxNguon.dem(m.value) || 0); }, 0);
  var gia = function (m) { return m.gia ? money(m.gia) + ' đ' : 'chưa có giá'; };
  var lech = hai && x.da.gia !== x.nong.gia;
  function nut(k) {
    var m = x[k];
    return '<button type="button" class="posx-nh ' + k + '" data-ox="' + i + '" data-k="' + k + '" aria-label="' + h('Thêm ' + m.label) + '">' + posxHinhNhiet(k) +
      '<span>' + (k === 'da' ? 'Đá' : 'Nóng') + (m.con !== null && m.con !== undefined && m.con <= 0 ? ' · hết' : '') + (lech ? '<small>' + money(m.gia) + '</small>' : '') + '</span></button>';
  }
  return '<div class="posx-o' + (so ? ' co' : '') + (it.khong_dung ? ' mo' : '') + '" data-o="' + i + '">' +
    '<div class="posx-chu"><div class="posx-ten">' + h(x.goc) + '</div>' +
    '<div class="posx-gia">' + (lech ? '' : '<b>' + gia(it) + '</b>') + (hai ? '' : posxChipCon(it)) + '</div>' +
    (hai ? '<div class="posx-hai">' + nut('da') + nut('nong') + '</div>'
      : '<div class="posx-hai"><button type="button" class="posx-cong" data-ox="' + i + '" data-k="" aria-label="' + h('Thêm ' + it.label) + '">' + uiBSvg('plus', 20) + '</button>' +
        (x.da || x.nong ? '<span class="posx-kieu ' + (x.da ? 'da' : 'nong') + '">' + posxHinhNhiet(x.da ? 'da' : 'nong') + (x.da ? 'Đá' : 'Nóng') + '</span>' : '') + '</div>') +
    '</div><div class="posx-anh">' +
    (anh ? '<img src="' + h(nho) + '"' + (nho !== anh ? ' data-goc="' + h(anh) + '" onerror="this.onerror=null;this.src=this.getAttribute(\'data-goc\')"' : '') + ' loading="lazy" alt="">'
      : '<span class="posx-ko">' + uiBSvg(it.combo ? 'gift' : (['Cà phê', 'Trà', 'Matcha', 'Cacao'].indexOf(x.nhom) >= 0 ? 'coffee' : 'cake'), 30) + '</span>') +
    (so ? '<b class="posx-so">' + money(so) + '</b>' : '') + '</div></div>';
}
function posxLuoi() { return posxEl.querySelector('.posx-luoi'); }
function posxVeNhom() {
  posxEl.querySelector('.posx-nhom').innerHTML = [''].concat(posNhomBay(posxDs)).map(function (n) {
    return '<button type="button" class="posx-n' + (n === posNhomChon ? ' on' : '') + '" data-nh="' + h(n) + '"' + (n === posNhomChon ? ' aria-pressed="true"' : '') + '>' + h(n || 'Tất cả') + '</button>';
  }).join('');
}
function posxVeLuoi(toiThieu) {
  var q = (posxEl.querySelector('#posxTim').value || '').toLowerCase(), l = posxLuoi();
  posxHien = [];
  posxO.forEach(function (x, i) {
    if (posNhomChon && x.nhom !== posNhomChon || !q && x.mon.every(function (it) { return it.an; })) return;
    if (x.mon.some(function (it) { return vgbKhop([it.label, it.tim, it.value], q); })) posxHien.push(i);
  });
  posxSo = Math.min(posxHien.length, Math.max(POSX_LO, toiThieu || 0));
  l.innerHTML = posxHien.length ? posxHien.slice(0, posxSo).map(function (i) { return posxOHtml(posxO[i], i); }).join('')
    : '<div class="posx-rong">' + (posxDs.length ? 'Không có món nào khớp trong nhóm này. Chọn Tất cả hoặc xoá chữ đang tìm.' : 'Đang tải danh mục món...') + '</div>';
}
function posxVeTiep() {
  var l = posxLuoi();
  if (posxSo >= posxHien.length || l.scrollHeight - l.scrollTop - l.clientHeight > 900) return;
  var them = posxHien.slice(posxSo, posxSo + POSX_LO); posxSo += them.length;
  l.insertAdjacentHTML('beforeend', them.map(function (i) { return posxOHtml(posxO[i], i); }).join(''));
}
/* Danh sách có đổi (giá, số còn, combo, đổi điểm bán) thì dựng lại lưới, giữ chỗ cuộn. Không đổi thì chỉ
   vẽ lại ô nào có số trong giỏ khác lúc trước. */
function posxCapNhat() {
  if (!posxEl || !posQuay || !posDon) return;
  posxNguon = posNguonMon();
  var ds = dsItemsCache ? posxNguon.ds() : [], khoa = JSON.stringify([ds, ANH_NHO_LUC]), l = posxLuoi();
  if (khoa !== posxKhoa) {
    var cuon = l.scrollTop;
    posxKhoa = khoa; posxDs = ds; posxO = posGomNhiet(ds);
    if (posNhomChon && posNhomBay(ds).indexOf(posNhomChon) < 0 && ds.length) posNhomChon = '';
    posxVeNhom(); posxVeLuoi(posxSo); l.scrollTop = cuon;
    return;
  }
  Array.prototype.forEach.call(l.querySelectorAll('.posx-o'), function (o) {
    var i = +o.getAttribute('data-o'), so = posxO[i].mon.reduce(function (t, m) { return t + (posxNguon.dem(m.value) || 0); }, 0), cu = o.querySelector('.posx-so');
    if ((cu ? cu.textContent : '') !== (so ? money(so) : '')) o.outerHTML = posxOHtml(posxO[i], i);
  });
}
function posxChon(it) {
  posDoc();
  var kq = posxNguon.chon(it);
  if (!kq) return;
  posxMoi = it.value; posxToiTt = false;
  go(scrPosQuay, true);
}
/* Khung cột trái. Bản vẽ của màn cũng mang đúng khung này để frame() nhận ra ô tìm đang gõ và để yên. */
function posxKhungTrai() {
  return '<div class="posx-tim">' + uiBSvg('search', 20) + '<input id="posxTim" placeholder="Tìm món theo tên, mã" autocomplete="off" aria-label="Tìm món">' +
    '<button type="button" id="posxXoa" aria-label="Xoá chữ đang tìm" hidden>' + uiBSvg('x', 20) + '</button>' +
    '<button type="button" id="posxQuet" aria-label="Quét mã vạch">' + uiBSvg('scan', 22) + '</button></div>' +
    '<div class="posx-nhom cuon-ngang"></div><div class="posx-luoi"></div>';
}
var POSX_PHAN = ['#posxXoa', '#posxQuet', '.posx-nhom', '.posx-luoi'];
function posxDung() {
  posxEl = document.createElement('div'); posxEl.className = 'posx-trai';
  posxEl.innerHTML = posxKhungTrai();
  var o = posxEl.querySelector('#posxTim'), xoa = posxEl.querySelector('#posxXoa'), nh = posxEl.querySelector('.posx-nhom'), l = posxLuoi();
  function tim() { xoa.hidden = !o.value; posxVeLuoi(); l.scrollTop = 0; }
  posxEl.posxTim = o.oninput = tim;
  xoa.onclick = function () { o.value = ''; tim(); o.focus(); };
  posxEl.querySelector('#posxQuet').onclick = async function () {
    var ma = null;
    try { ma = await scanBarcode(); } catch (e) { ma = null; }
    if (ma) { o.value = ma; tim(); }
  };
  nh.onclick = function (e) {
    var t = e.target.closest('[data-nh]'); if (!t) return;
    var x = nh.scrollLeft; posNhomChon = t.getAttribute('data-nh'); posxVeNhom(); nh.scrollLeft = x; posxVeLuoi(); l.scrollTop = 0;
  };
  /* Chuột thường chỉ lăn dọc: lăn trên hàng nhóm thì hàng chạy ngang. */
  nh.addEventListener('wheel', function (e) { if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) { nh.scrollLeft += e.deltaY; e.preventDefault(); } }, { passive: false });
  l.onscroll = posxVeTiep;
  l.onclick = function (e) {
    var c = e.target.closest('.posx-o'); if (!c) return;
    var x = posxO[+c.getAttribute('data-o')], n = e.target.closest('[data-k]'), k = n ? n.getAttribute('data-k') : '';
    if (x.da && x.nong && !k) {
      /* Chạm vào ảnh món có hai kiểu: không tự đoán đá hay nóng, chỉ chỗ bấm. */
      c.classList.remove('nhac'); void c.offsetWidth; c.classList.add('nhac');
      return toast('Bấm Đá hoặc Nóng ở ' + x.goc + '.');
    }
    posxChon(k ? x[k] : x.mon[0]);
  };
}

/* Mở rộng cột hoá đơn (anh Việt 01/01/2027: "làm thêm một nút nữa kiểu nút mở rộng để mở cái phần đó rộng ra";
   cùng ngày: "phải là một cái nút mũi tên 2 đầu theo hướng chéo", "ghi rõ ra là mở rộng màn").
   Cỡ mặc định giữ nguyên; máy nào đang mở rộng thì nhớ riêng trên máy đó. */
var posxTo = (function () { try { return localStorage.getItem('vgb_posx_to') === '1'; } catch (e) { return false; } })();
function posxChuTo() { return uiBSvg(posxTo ? 'minimize-2' : 'maximize-2', 20) + '<span>' + (posxTo ? 'Thu nhỏ màn' : 'Mở rộng màn') + '</span>'; }
function posxNutTo() {
  return '<button type="button" id="posxTo" aria-pressed="' + posxTo + '">' + posxChuTo() + '</button>';
}
function posxDoiTo() {
  posxTo = !posxTo;
  try { localStorage.setItem('vgb_posx_to', posxTo ? '1' : '0'); } catch (e) { /* máy không cho lưu thì chỉ đổi lần này */ }
  document.querySelector('.posx-than').classList.toggle('to', posxTo);
  var n = document.getElementById('posxTo');
  n.setAttribute('aria-pressed', String(posxTo)); n.innerHTML = posxChuTo();
  posxVeTiep();
}

/* Hai chế độ bán tại quầy thành một thanh gạt, các app giao đồ ăn là hàng logo bên dưới. */
function posxNguon2(ds, chon) {
  function tai(n) { return n.v === 'Tại chỗ' || n.v === 'Mang về'; }
  var a = ds.filter(tai), b = ds.filter(function (n) { return !tai(n); });
  return (a.length ? '<div class="posx-seg">' + posNutNguon(a, chon) + '</div>' : '') + (b.length ? '<div class="posx-app">' + posNutNguon(b, chon) + '</div>' : '');
}
function posxKhachBan(d) {
  function o(id, nhan, chu, co) {
    return '<div class="posx-otr"><span>' + nhan + '</span><button type="button" id="' + id + '"' + (co ? ' class="co"' : '') + '>' + h(chu) + '</button></div>';
  }
  return '<div class="posx-hai2">' + o('posxKhach', 'Tên khách', d.ten || d.sdt || 'Khách lẻ', d.ten || d.sdt) +
    (d.che_do === 'Tại chỗ' ? o('posxBan', 'Bàn', d.so_ban || 'Chọn bàn', d.so_ban) : '') + '</div>';
}
/* Màn con của scrPosQuay: bảng chọn số bàn ở bố cục hai cột, dùng lại chip của posVeSoBan. */
function posxSheetBan() {
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb"><div class="shh"><b>Chọn bàn</b><div class="x">&times;</div></div><div class="shl posx-shban">' + posVeSoBan(posQuay, posDon.so_ban) + '</div></div>';
  ov.onclick = function (e) {
    var t = e.target.closest('[data-ban]');
    if (t) { posDoc(); posDon.so_ban = t.getAttribute('data-ban') || ''; ov.remove(); return go(scrPosQuay, true); }
    if (e.target === ov || e.target.closest('.x')) ov.remove();
  };
  document.body.appendChild(ov);
  try { dSkin(ov); } catch (e) { }
}
function posxGap(ma, ten, tom, than) {
  return '<div class="posx-gap' + (posxMo[ma] ? ' mo' : '') + '"><button type="button" class="posx-gapn" data-gap="' + ma + '" aria-expanded="' + !!posxMo[ma] + '"><b>' + ten + '</b><span>' + h(tom || 'Không có') + '</span>' + uiBSvg('chevron-down', 18) + '</button><div class="posx-gapt">' + than + '</div></div>';
}
/* THUẦN. Ghép các khúc html của scrPosQuay thành hai cột. Phương thức đang chọn luôn thấy, dù nằm ngoài
   ba cách đầu. */
function posxGhep(kh, dsPt, pt) {
  var vt = -1; dsPt.forEach(function (p, i) { if (p.v === pt) vt = i; });
  var nhieu = dsPt.length > POSX_PT + 1;
  return '<div class="posx"><div class="posx-tren">' + kh.quay + kh.dsBill + kh.ca + '</div>' + kh.bao + kh.tam +
    '<div class="posx-than' + (posxTo ? ' to' : '') + '"><div class="posx-trai">' + posxKhungTrai() + '</div><div class="posx-phai"><div class="posx-dau"><span>Hoá đơn <b>' + h(posDon.bill) + '</b></span>' + posxNutTo() + '</div><div class="posx-cuon">' +
    kh.nguon + kh.ban +
    '<div class="posx-nhan">Món đã chọn' + (posDon.mon.length ? ' (' + money(posDon.mon.reduce(function (t, m) { return t + m.qty; }, 0)) + ')' : '') + '</div><div class="posx-gio">' + kh.gio + '</div>' +
    (kh.tt ? '<div class="posx-tt">' + kh.tt + '</div>' : '') +
    posxGap('giam', 'Giảm giá, phí giao', kh.nhanGiam, kh.giam) +
    posxGap('khach', 'Khách, ghi chú, hoá đơn', kh.nhanKhach, kh.khach) + '</div>' +
    '<div class="posx-day"><div class="posx-nhan">Chi tiết thanh toán</div>' + kh.tong + '<div class="posx-pt' + (nhieu && !posxPtMo ? ' gon' : '') + (vt >= POSX_PT ? ' ngoai' : '') + '">' + kh.pt +
    (nhieu ? '<button type="button" id="posxPtMo">' + (posxPtMo ? 'Thu gọn' : 'Cách khác') + '</button>' : '') + '</div>' +
    '<div class="posx-chan">' + kh.chan + '</div></div></div></div></div>';
}
/* Gọi NGAY TRƯỚC khi vẽ lại: nhớ chỗ cuộn hai bên. Đang gõ ở ô tìm (màn tự vẽ lại vì tiền về, đơn mới) thì
   cột trái ở yên trên trang cho frame() giữ ô, chỉ nhớ các phần quanh ô; còn lại thì rút cả cột ra. */
function posxTruocVe() {
  var c = document.querySelector('.posx-cuon'), g = { phai: c ? c.scrollTop : 0, luoi: 0, nhom: 0, phan: null };
  if (posxEl && posxEl.isConnected) {
    g.luoi = posxLuoi().scrollTop; g.nhom = posxEl.querySelector('.posx-nhom').scrollLeft;
    posxEl.posxGiu = g;
    if (vgbODangGo(posxEl)) g.phan = POSX_PHAN.map(function (k) { return posxEl.querySelector(k); });
    else posxEl.parentNode.removeChild(posxEl);
  } else if (posxEl && posxEl.posxGiu) { g.luoi = posxEl.posxGiu.luoi; g.nhom = posxEl.posxGiu.nhom; }
  return g;
}
/* Trả cột trái đang dùng về bản vẽ mới. */
function posxTraTrai(g) {
  var cho = document.querySelector('.posx-trai');
  if (g.phan) POSX_PHAN.forEach(function (k, i) { var moi = posxEl.querySelector(k); if (moi !== g.phan[i]) moi.parentNode.replaceChild(g.phan[i], moi); });
  if (cho !== posxEl) cho.parentNode.replaceChild(posxEl, cho);
  posxEl.querySelector('#posxTim').oninput = posxEl.posxTim;
}
function posxSauVe(rong, g) {
  if (!posxNghe && window.addEventListener) {
    posxNghe = true;
    var cu = posxRong();
    window.addEventListener('resize', function () {
      if (posxRong() === cu) return;
      cu = posxRong();
      if (S.stack[S.stack.length - 1] === scrPosQuay && posDon) { posDoc(); go(scrPosQuay, true); }
    });
  }
  if (!rong) return;
  posxCss();
  if (!posxEl) posxDung();
  posxTraTrai(g);
  posxCapNhat();
  posxLuoi().scrollTop = g.luoi; posxEl.querySelector('.posx-nhom').scrollLeft = g.nhom;
  var phai = document.querySelector('.posx-cuon'); phai.scrollTop = g.phai;
  /* Vừa thêm món thì đưa dòng đó vào tầm nhìn; vừa đổi cách trả thì đưa mã QR, ô khách đưa ra. */
  var dich = posxToiTt ? phai.querySelector('.posx-tt') : (posxMoi ? phai.querySelectorAll('[data-mon]')[posDongCong(posDon.mon, posxMoi)] : null);
  posxToiTt = false; posxMoi = '';
  if (dich) {
    var a = dich.getBoundingClientRect(), b = phai.getBoundingClientRect();
    if (dich.classList.contains('posx-tt')) phai.scrollTop += a.top - b.top - 8;
    else if (a.bottom > b.bottom) phai.scrollTop += Math.min(a.bottom - b.bottom + 8, a.top - b.top - 8);
    else if (a.top < b.top) phai.scrollTop -= b.top - a.top + 8;
  }
  var to = document.getElementById('posxTo'); if (to) to.onclick = posxDoiTo;
  var ban = document.getElementById('posxBan'); if (ban) ban.onclick = function () { posDoc(); posxSheetBan(); };
  var kc = document.getElementById('posxKhach'); if (kc) kc.onclick = function () {
    var n = phai.querySelector('[data-gap="khach"]'), t = document.getElementById('posTen');
    if (!posxMo.khach) n.onclick();
    phai.scrollTop += n.getBoundingClientRect().top - phai.getBoundingClientRect().top - 8;
    if (t) t.focus({ preventScroll: true });
  };
  var mo = document.getElementById('posxPtMo'); if (mo) mo.onclick = function () { posDoc(); posxPtMo = !posxPtMo; go(scrPosQuay, true); };
  Array.prototype.forEach.call(phai.querySelectorAll('[data-gap]'), function (n) {
    n.onclick = function () {
      var k = n.getAttribute('data-gap'); posxMo[k] = !posxMo[k];
      n.parentNode.classList.toggle('mo', posxMo[k]); n.setAttribute('aria-expanded', String(posxMo[k]));
      if (posxMo[k]) n.scrollIntoView({ block: 'nearest' });
    };
  });
  /* Màn vẽ lại sau mỗi lần chạm: số còn, combo còn tươi thì không hỏi lại máy chủ. */
  var k = posQuay.ma + '|' + posNguonThuc();
  if (k !== posxTaiKhoa || Date.now() - posxTaiLuc > POS_KHO_TUOI) {
    posxTaiKhoa = k; posxTaiLuc = Date.now();
    posNguonMon().tai(posxCapNhat);
    posTaiMon().then(posxCapNhat, function () { posxLuoi().innerHTML = '<div class="posx-rong">Chưa tải được danh mục món. Bấm nút tải lại ở đầu màn.</div>'; });
    anhNhoTai().then(posxCapNhat);
  }
}
function posxCss() {
  if (document.getElementById('posxCss')) return;
  var s = document.createElement('style'); s.id = 'posxCss';
  s.textContent = [
    '#vgb:has(.posx){--ui-le-may:16px}',
    '#vgbBody:has(>.posx){overflow:hidden;padding-top:4px;padding-bottom:12px;display:flex;flex-direction:column}',
    '.posx{flex:1 1 0;min-height:0;display:flex;flex-direction:column;gap:10px}.posx>*{flex:none}',
    '.posx-tren{display:grid;grid-template-columns:minmax(0,.95fr) minmax(0,1.2fr) minmax(0,1.2fr) minmax(0,1.3fr);gap:10px}',
    '.posx-tren>.card{margin:0!important;padding:6px 12px!important;min-height:56px;display:flex;flex-direction:column;justify-content:center;min-width:0;border:1px solid var(--ui-line,rgba(18,22,25,.10))!important;background:var(--ui-glass,rgba(255,255,255,.72))!important}',
    '.posx-tren .hub{padding:0!important}.posx-tren [data-posgiarieng]{display:none}',
    '.posx-tren .hub .h2,.posx-tren .hub>span{display:none}.posx-tren .hub{min-height:0!important;flex-direction:column!important;justify-content:center;align-items:flex-start!important;gap:1px!important}.posx-tren .hub>div{flex:none!important;text-align:left!important}.posx-tren .hub>div:nth-child(2) div{font-weight:500!important;font-size:13px!important;color:var(--ui-text-2,#4B5359)}.posx-tren #posHomNay,.posx-tren #posCaTt,.posx-tren #cfdChip{color:var(--ui-text-2,#4B5359)!important}.posx-tren>.card>div{gap:8px!important}.posx-tren .btn{min-height:44px;padding:0 14px!important}',
    '.posx-tren #posCaTt,.posx-tren #cfdChip{font-size:13px!important;line-height:1.25;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}.posx-tren #posHomNay,.posx-tren [data-t="posDsBill"] div div div{font-size:13px!important;line-height:1.25;margin:0!important}.posx-tren .h1{font-size:14.5px!important}',
    '#gmbDai:empty,#posTamKhung:empty{display:none}.posx>#gmbDai,.posx>.card,.posx>#posTamKhung>.card{margin:0!important}',
    '#posTamKhung>.card{flex-direction:row!important;align-items:center;gap:10px;overflow-x:auto;padding:4px 12px!important}#posTamKhung>.card>*{flex:none}',
    '.posx #posTamKhung [data-tam]{border:1px solid #fde68a!important;border-radius:12px;padding:4px 10px!important;background:#fff;max-width:270px}',
    '.posx>.posx-than{flex:1 1 0;min-height:0;display:grid;grid-template-columns:minmax(0,1fr) clamp(388px,31vw,440px);gap:14px}',
    '.posx-trai{min-height:0;min-width:0;display:flex;flex-direction:column;gap:8px}.posx-trai>*{flex:none}',
    '.posx-tim{display:flex;align-items:center;gap:8px;height:48px;padding:0 4px 0 14px;border-radius:14px;background:#fff;border:1px solid var(--ui-line,rgba(18,22,25,.10));color:var(--ui-text-3,#656D73)}',
    '.posx-tim input{flex:1;min-width:0;height:44px;border:0!important;background:transparent!important;box-shadow:none!important;outline:0!important;font:500 16px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-ink,#121619);padding:0}.posx-tim:focus-within{border-color:var(--ui-robin-text,#0A7186);box-shadow:0 0 0 2px rgba(10,113,134,.18)}',
    '.posx-tim button{width:44px;height:44px;border:0;background:transparent;color:var(--ui-ink,#121619);display:flex;align-items:center;justify-content:center;cursor:pointer}.posx-tim button[hidden]{display:none}',
    '.posx-nhom{display:flex;gap:6px;overflow-x:auto}',
    '.posx-n{flex:none;min-height:44px;padding:0 16px;border-radius:12px;border:0;background:transparent;font:600 14.5px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-text-2,#4B5359);white-space:nowrap;cursor:pointer}.posx-n.on{background:var(--ui-ink,#121619);color:#fff}',
    '.posx-trai>.posx-luoi{flex:1 1 0;min-height:0;overflow-y:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(232px,1fr));grid-auto-rows:150px;gap:10px;align-content:start;padding:2px 2px 12px;overscroll-behavior:contain}',
    '.posx-o{display:flex;min-width:0;background:#fff;border-radius:18px;padding:8px;cursor:pointer;border:2px solid transparent;-webkit-tap-highlight-color:transparent}.posx-o.co{border-color:var(--ui-ink,#121619)}.posx-o.mo{opacity:.55}.posx-o:active{background:#F7F5F0}',
    '.posx-chu{flex:1;min-width:0;display:flex;flex-direction:column;padding:4px 8px 0 4px}',
    '.posx-ten{font:600 14.5px/1.28 var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-ink,#121619);display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden}',
    '.posx-gia{display:flex;flex-wrap:wrap;align-items:center;gap:2px 6px;margin-top:4px;font:500 14px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-text-2,#4B5359)}.posx-gia b{font-weight:600}',
    '.posx-con{font-size:13px;font-weight:600;color:var(--ui-xong,#116B4A)}.posx-con.het{color:var(--ui-loi,#C2361F)}',
    '.posx-hai{margin-top:auto;display:flex;align-items:center;gap:6px}',
    '.posx-cong{width:44px;height:44px;flex:none;border:0;border-radius:13px;background:var(--ui-ink,#121619);color:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer}',
    '.posx-kieu{display:inline-flex;align-items:center;gap:4px;font:600 13px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif)}.posx-kieu.da{color:#0A6C99}.posx-kieu.nong{color:#B0431A}',
    '.posx-nh{flex:1 1 0;min-width:0;height:44px;padding:0 2px;border:0;border-radius:13px;display:flex;align-items:center;justify-content:center;gap:4px;font:700 13px/1.15 var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);cursor:pointer}.posx-nh .uii{flex:none}.posx-nh small{display:block;font-size:13px;font-weight:500}.posx-nh:has(small) .uii{display:none}',
    '.posx-nh.da{background:#DCF1FB;color:#0A5C85}.posx-nh.nong{background:#FCE5D8;color:#9A3412}',
    '.posx-o.nhac .posx-nh{animation:posxNhac .5s 2}@keyframes posxNhac{50%{transform:scale(1.08)}}',
    '.posx-anh{position:relative;flex:0 0 40%;border-radius:12px;overflow:hidden;background:#EFEBE3}.posx-anh img{width:100%;height:100%;object-fit:cover;display:block}.posx-ko{height:100%;display:flex;align-items:center;justify-content:center;color:#A79F90}',
    '.posx-so{position:absolute;right:6px;top:6px;min-width:28px;height:28px;padding:0 8px;border-radius:14px;background:var(--ui-ink,#121619);color:#fff;font:700 15px/28px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);text-align:center;box-shadow:0 0 0 2px #fff}',
    '.posx-rong{grid-column:1/-1;padding:40px 16px;text-align:center;color:var(--ui-text-2,#4B5359);font-size:15px}',
    '.posx-phai{min-height:0;display:flex;flex-direction:column;background:#fff;border-radius:22px;overflow:hidden;border:1px solid var(--ui-line,rgba(18,22,25,.10))}',
    '.posx-cuon{flex:1 1 0;min-height:0;overflow-y:auto;padding:12px 14px;overscroll-behavior:contain}',
    '.posx-cuon .sec{display:none}.posx-cuon .card{overflow:visible!important;margin:0!important;padding:0!important;background:transparent!important;border:0!important;box-shadow:none!important;-webkit-backdrop-filter:none;backdrop-filter:none;border-radius:0}',
    '.posx-dau{flex:none;display:flex;align-items:center;justify-content:space-between;gap:8px;font:500 14px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-text-2,#4B5359);padding:6px 8px 6px 16px;border-bottom:1px solid var(--ui-line,rgba(18,22,25,.10))}.posx-dau>span{min-width:0;overflow-wrap:anywhere}.posx-dau b{color:var(--ui-ink,#121619);font-weight:700}',
    '.posx #posNd{display:grid!important;grid-template-columns:minmax(0,1fr)!important;gap:8px!important}',
    '.posx-seg{display:flex;padding:3px;border:1px solid var(--ui-ink,#121619);border-radius:999px;background:#fff}.posx-seg .pnc{flex:1;flex-direction:row!important;gap:8px!important;min-height:44px!important;padding:0 8px!important;border:0!important;border-radius:999px!important;background:transparent!important;color:var(--ui-text-2,#4B5359)!important}html.ui-b #vgb .posx-seg .pnc[aria-pressed="true"]{background:var(--ui-ink,#121619)!important;color:#fff!important}html.ui-b #vgb .posx-seg .pnc[aria-pressed="true"] *{color:#fff!important}.posx-seg .pnc span{font-size:15px!important}',
    '.posx-app{display:flex;gap:6px}.posx-app .pnc{flex:1 1 0;min-width:0;min-height:44px!important;padding:4px 6px!important;border-radius:999px!important}.posx-app .pnc span{font-size:13px!important}.posx-app .pnc:has(img) span+span{display:none}',
    '.posx-hai2{display:flex;gap:10px;margin-top:12px}.posx-otr{flex:1.5;min-width:0}.posx-otr+.posx-otr{flex:1}.posx-otr span,.posx-nhan{display:block;font:500 13px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-text-2,#4B5359);margin-bottom:5px}.posx-otr button{width:100%;min-height:46px;padding:0 16px;border:1px solid var(--ui-ink,#121619);border-radius:999px;background:#fff;font:500 15px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-text-2,#4B5359);text-align:left;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;cursor:pointer}.posx-otr button.co{color:var(--ui-ink,#121619);font-weight:600}',
    '.posx-cuon>.posx-nhan{margin-top:14px}.posx-gio{border:1px solid var(--ui-ink,#121619);border-radius:20px;padding:0 12px}.posx-gio .posx-gio0{text-align:center;padding:22px 0!important}',
    '.posx-shban .sec{display:none}.posx-shban .card{border:0;box-shadow:none}',
    '.posx .posmon{display:grid!important;grid-template-columns:72px minmax(0,1fr) 44px 28px 44px;gap:0!important;padding:12px 0!important;align-items:center}.posx .posmon:last-of-type{border-bottom:0!important}',
    '.posx .posmon>div:nth-child(2),.posx .pm-dem{display:contents!important}.posx .posmon>:first-child{width:72px!important;height:72px!important;grid-column:1;grid-row:1/6;align-self:start;border-radius:16px!important;border:0!important;background:#F8F1E7!important}',
    '.posx .pm-ten{grid-column:2/5;grid-row:1;padding-left:12px;font-size:15px!important;font-weight:600;color:var(--ui-ink,#121619)}.posx .pm-gia{grid-column:2;grid-row:2;padding-left:12px;font-size:13.5px!important;color:var(--ui-text-2,#4B5359)!important;margin-top:3px!important}.posx .pm-tien{grid-column:3/6;grid-row:2;font-size:15px!important}',
    /* Máy quầy 15 inch gần vuông (1024x768, trừ thanh trình duyệt còn khoảng 650): hàng thẻ phía trên thu thấp, nhường chỗ cho món và hoá đơn. */
    '@media (max-height:820px){.posx-tren>.card{padding:1px 12px!important;min-height:48px}.posx-tren>.card>.hub{gap:0!important}.posx-tren .hub .h1{font-size:14px!important;margin:0!important}.posx-tren .hub div{line-height:1.25!important}.posx-tren .hub{min-height:44px!important}.posx-tren #posCaTt,.posx-tren #cfdChip{-webkit-line-clamp:1}.posx-tren [data-t="posDsBill"] div>div:has(+#posHomNay){display:none}.posx-tren #posHomNay{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}.posx-trai>.posx-luoi{grid-auto-rows:128px}.posx-o .posx-ten{-webkit-line-clamp:2}}',
    '@media (max-width:1300px){.posx .posmon{grid-template-columns:58px minmax(0,1fr) 44px 26px 44px}.posx .posmon>:first-child{width:58px!important;height:58px!important}}',
    '.posx .pm-tc>span,.posx .pm-gc>span:only-child{white-space:nowrap}html.ui-b #vgb .posx-gapt .tin{font-size:15px!important;font-weight:500!important;text-align:left!important;padding:0 14px!important;letter-spacing:0!important}.posx #posTenGoi>*{box-sizing:border-box;max-width:100%}',
    '.posx .pm-tc{grid-column:2;grid-row:3;padding-left:12px}.posx .pm-gc{grid-column:2;grid-row:4;padding-left:12px}.posx .pm-tc span,.posx .pm-gc span{font-size:13px!important}.posx .pm-tc>span:only-child,.posx .pm-gc>span:only-child{border:0!important;background:transparent!important;padding:5px 0!important}.posx .pm-gc>span:only-child{color:var(--ui-text-2,#4B5359)!important}',
    '.posx .pm-dem>button{width:44px!important;height:44px!important;border:1px solid var(--ui-ink,#121619)!important;border-radius:999px!important;background:#fff!important;color:var(--ui-ink,#121619)!important}.posx .pm-dem>[data-cong]{background:var(--ui-ink,#121619)!important;color:#fff!important}.posx .pm-dem>[data-x]{grid-column:5;grid-row:1;width:44px!important;height:44px!important;margin:-12px 0 -8px;border:0!important;background:transparent!important;color:var(--ui-text-2,#4B5359)!important;justify-self:end}',
    '.posx .posmon [data-tach]{grid-column:2/6;grid-row:5;justify-self:start;padding-left:12px!important}.posx .pm-dem>[data-bot]{grid-column:3;grid-row:3/5}.posx .pm-dem>[data-bot]+b{grid-column:4;grid-row:3/5;min-width:0!important}.posx .pm-dem>[data-cong]{grid-column:5;grid-row:3/5}.posx .pm-dem>button:not([data-x]){margin-top:6px}.posx .pm-dem>[data-bot]+b{margin-top:6px}',
    '.posx-gio0{color:var(--ui-text-2,#4B5359)!important}.posx-tt{display:grid;gap:10px;padding:12px 0}',
    '.posx-gap{border-top:1px solid var(--ui-line,rgba(18,22,25,.10))}.posx-gapn{width:100%;min-height:48px;padding:0;border:0;background:transparent;display:flex;align-items:center;gap:10px;font:500 14px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-ink,#121619);cursor:pointer;text-align:left}.posx-gapn b{flex:none;font-weight:600}.posx-gapn span{flex:1;min-width:0;text-align:right;color:var(--ui-text-2,#4B5359);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.posx-gapt{display:none;padding:4px 0 14px}.posx-gap.mo .posx-gapt{display:grid;gap:12px}.posx-gap.mo .posx-gapn .uii{transform:rotate(180deg)}',
    '.posx-day{flex:none;padding:10px 14px 12px;border-top:1px solid var(--ui-line,rgba(18,22,25,.10));background:#FBFAF7;box-shadow:0 -8px 20px rgba(18,22,25,.05)}',
    '.posx-day>.card{margin:0 0 8px!important;padding:0!important;background:transparent!important;border:0!important;box-shadow:none!important;border-radius:0!important;overflow:visible!important;gap:3px!important;font-size:14px;-webkit-backdrop-filter:none;backdrop-filter:none}',
    '.posx-pt{margin-bottom:10px;display:grid;gap:6px}.posx-pt #posPt{display:grid!important;grid-template-columns:repeat(4,minmax(0,1fr))!important;gap:6px!important;max-height:38vh;overflow-y:auto}',
    '.posx-pt .ptc{flex-direction:column!important;min-height:58px!important;padding:5px 4px!important;gap:3px!important}.posx-pt .ptc span{font-size:13px!important;line-height:1.15!important;text-align:center}.posx-pt .ptc>span:first-child:not(:last-child){height:20px!important}',
    '.posx-pt #posxPtMo{min-height:44px;border:1.5px solid #e5e7eb;border-radius:10px;background:#fff;font:600 13px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-ink,#121619);cursor:pointer}',
    '.posx-pt.gon{grid-template-columns:3fr 1fr}.posx-pt.gon #posPt{grid-template-columns:repeat(3,minmax(0,1fr))!important}',
    '.posx-pt.gon .ptc:nth-child(n+4){display:none!important}.posx-pt.gon.ngoai .ptc:nth-child(3){display:none!important}.posx-pt.gon .ptc[aria-pressed="true"]{display:flex!important}',
    '.posx-chan .btn{min-height:54px;font-size:16px!important;padding:0 12px!important;white-space:nowrap}.posx-chan .btn::after{display:none!important}',
    '#posxTo{flex:none;min-height:44px;padding:0 14px 0 10px;border:1px solid var(--ui-ink,#121619);border-radius:999px;background:#fff;display:flex;align-items:center;gap:8px;white-space:nowrap;font:600 14px var(--ui-font,"Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif);color:var(--ui-ink,#121619);cursor:pointer}#posxTo[aria-pressed="true"]{background:var(--ui-ink,#121619);color:#fff}',
    '.posx>.posx-than.to{grid-template-columns:minmax(0,1fr) minmax(0,54%)}',
    '.to .posx-cuon{padding:12px 20px}.to .posx-day{padding:12px 20px 14px}.to .posx .posmon,.to .posmon{grid-template-columns:84px minmax(0,1fr) 54px 44px 54px!important}.to .posx-gio{padding:0 16px}',
    '.posx .to .posmon>:first-child{width:84px!important;height:84px!important}.posx .to .pm-ten{font-size:18px!important;padding-left:16px}.posx .to .pm-gia{font-size:15.5px!important;padding-left:16px}.posx .to .pm-tien{font-size:18px!important}.posx .to .pm-tc,.posx .to .pm-gc{padding-left:16px}.posx .to .pm-tc span,.posx .to .pm-gc span{font-size:15px!important}.posx .to .posmon [data-tach]{padding-left:16px!important}',
    '.posx .to .pm-dem>button:not([data-x]){width:54px!important;height:54px!important}.posx .to .pm-dem>[data-bot]+b{font-size:19px!important}.posx .to .pm-dem>[data-x]{width:54px!important}',
    '.to .posx-day>.card{font-size:16px}.to .posx-pt .ptc{min-height:66px!important}.to .posx-pt .ptc span{font-size:14.5px!important}.to .posx-pt #posPt{grid-template-columns:repeat(4,minmax(0,1fr))!important}.to .posx-pt.gon #posPt{grid-template-columns:repeat(3,minmax(0,1fr))!important}.to .posx-chan .btn{min-height:62px;font-size:18px!important}.to .posx-otr button,.to .posx-gapn{font-size:16px;min-height:52px}'
  ].join('');
  document.head.appendChild(s);
}
