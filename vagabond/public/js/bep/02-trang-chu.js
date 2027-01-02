/* ---------- 5. Home ----------

   PR B (vòng 2 kiểm giao diện, 22/11/2026): bấm Trang chủ từ màn nào cũng
   phải chờ 2,3 tới 3,6 giây mới thấy lưới, vì trang chủ đợi LẦN LƯỢT khoảng
   20 lượt đếm số (phiếu chờ, đơn treo, đặt bàn...) rồi mới vẽ. Nút lùi nhanh
   vì nó về màn phân hệ, màn đó không đếm gì.

   Nay mỗi lượt đếm đi qua tcGoi: nó trả NGAY số của lần đếm trước (lần đầu
   chưa có thì trả rỗng, ô không đeo số) và ghi lại việc phải đếm. Vẽ xong
   trang chủ mới chạy hết các lượt đếm SONG SONG ở nền, rồi chỉ thay con số
   trên ô (vgbCapNhatSo), không vẽ lại cả màn, nên ô tìm đang gõ không mất.

   Bộ nhớ đếm chỉ nằm trong phiên của trang và gắn với tài khoản: đổi người
   đăng nhập là bỏ hết. Con số trên ô chỉ để HIỆN, không dùng quyết định quyền,
   tiền hay ghi sổ; màn nào cũng tự đọc lại máy chủ khi mở. Số còn mới dưới
   TC_GIU_MS thì không đếm lại, bấm Trang chủ liền tay không tốn lượt gọi. */
/* v1113: danh sách máy chủ là nguồn quyết định ô. Bản dự phòng do Python
   sinh lúc ghép app chỉ gồm ô chung, không lưu quyền vào localStorage. */
var TC_QUYEN_GIU_MS = 5 * 60 * 1000;
var TC_QUYEN = { user: null, ma: {}, trang_thai: 'cho', luot: 0 };
function tcCuaQuyen() {
  var u = S.user || '';
  if (TC_QUYEN.user !== u) {
    var doiNguoi = TC_QUYEN.user !== null;
    if (TC_QUYEN.user) {
      S.me = {}; S.roles = []; S.wh = []; S.masterUser = null;
      S.quyenNen = null; S.chamCong = null; S.hoSoNv = null;
      S.coBrief = 0; S.coKeHoach = 0; S.coTimSi = 0;
    }
    TC_QUYEN = { user: u, ma: {}, trang_thai: 'cho', luot: TC_QUYEN.luot + 1 };
    VGB_HUB = {}; VGB_DONG_GOC = null; VGB_KHUNG_CO = null;
    VGB_GHIM = null; VGB_GHIM_NAP = null; VGB_GHIM_DAY = null;
    if (doiNguoi && typeof VGB_ATL !== 'undefined') VGB_ATL = {};
    if (doiNguoi && typeof VGB_ATL_TAO !== 'undefined') VGB_ATL_TAO = false;
  }
  return TC_QUYEN;
}
function tcCo(k) {
  var q = tcCuaQuyen();
  if (!q.user || q.user === 'Guest') return false;
  /* App cá nhân là mã động: danh sách đã được atelier/ghim kiểm ở máy chủ.
     Không suy quyền theo vai; bộ nhớ này cũng được xoá khi đổi tài khoản. */
  if (k && k.indexOf('AT:') === 0) return !!(typeof VGB_ATL !== 'undefined' && VGB_ATL[k]);
  return q.trang_thai === 'xong' ? !!q.ma[k] : TC_DU_PHONG.chung.indexOf(k) >= 0;
}
function tcCoBatKy(ds) { return ds.some(tcCo); }
function tcNhanQuyen(kq, user, luot, giuCu) {
  var q = tcCuaQuyen();
  if (q.user !== user || (luot != null && q.luot !== luot)) return false;
  if (!kq || kq.loi || kq.user !== user || !Array.isArray(kq.ma) || !kq.ma.length) {
    if (!giuCu) tcLoiQuyen(); return false;
  }
  var hieuLucCu = q.hieu_luc || 0;
  q.hieu_luc = kq.hieu_luc || 0;
  var cu = Object.keys(q.ma).sort().join('|');
  var nenCu = JSON.stringify([S.roles, S.quyenNen, S.chamCong, S.hoSoNv, S.coBrief, S.coKeHoach, S.coTimSi, VGB_KHUNG_CO]);
  q.ma = {};
  kq.ma.forEach(function (k) { if (typeof k === 'string') q.ma[k] = true; });
  q.trang_thai = 'xong'; q.luc = Date.now();
  VGB_KHUNG_CO = kq.danh_muc || {};
  if (Array.isArray(kq.vai)) S.roles = kq.vai;
  if (Object.prototype.hasOwnProperty.call(kq, 'cham_cong')) S.chamCong = kq.cham_cong;
  if (Object.prototype.hasOwnProperty.call(kq, 'ho_so_nv')) S.hoSoNv = kq.ho_so_nv;
  if (Object.prototype.hasOwnProperty.call(kq, 'quyen_nen')) S.quyenNen = kq.quyen_nen;
  if (Object.prototype.hasOwnProperty.call(kq, 'brief')) S.coBrief = kq.brief;
  if (Object.prototype.hasOwnProperty.call(kq, 'ke_hoach_mkt')) S.coKeHoach = kq.ke_hoach_mkt;
  if (Object.prototype.hasOwnProperty.call(kq, 'tim_si')) S.coTimSi = kq.tim_si;
  return hieuLucCu !== q.hieu_luc || cu !== Object.keys(q.ma).sort().join('|') ||
    nenCu !== JSON.stringify([S.roles, S.quyenNen, S.chamCong, S.hoSoNv, S.coBrief, S.coKeHoach, S.coTimSi, VGB_KHUNG_CO]);
}
function tcLoiQuyen() {
  var q = tcCuaQuyen(); q.ma = {}; q.trang_thai = 'loi';
}
function tcBaoQuyen() {
  var q = tcCuaQuyen();
  if (q.trang_thai === 'xong') return '';
  return '<div role="status" style="font-size:14px;padding:8px 0">' +
    (q.trang_thai === 'cho' ? 'Đang tải quyền vào các ô. Các ô dùng chung vẫn mở được.' :
      'Chưa tải được quyền vào các ô. Các ô dùng chung vẫn mở được.') +
    (q.trang_thai !== 'loi' ? '' : ' <button type="button" id="tcThuQuyen" style="min-height:44px;font-size:14px">Thử lại</button>') + '</div>';
}
async function tcVeQuyen() {
  if (S.stack[S.stack.length - 1] !== scrHome) return;
  var u = S.user, luot = TC_LUOT;
  var can = {}, html = await tcDungHtml(can);
  if (u === S.user && tcConO(luot)) { tcDoiDanhSach(html); TC_NEN = tcNapNen(can); }
}
function tcDoiDanhSach(html) {
  /* Chạy lại đầy đủ khung và các móc sau vẽ. Đưa cả ô tìm vào frame để
     vgbVeGiuO giữ nguyên nút DOM đang gõ, không focus lại hay ngắt telex. */
  if (!document.getElementById('vgbDuoi')) { scrHomeVe(html); return; }
  var t = document.createElement('div'); t.innerHTML = html;
  VGB_DONG_GOC = {};
  Array.prototype.forEach.call(t.querySelectorAll('[data-go]'), function (el) {
    var badge = el.querySelector('.bdg');
    VGB_DONG_GOC[el.dataset.go] = {html: el.outerHTML, cnt: badge ? (+badge.textContent || 0) : 0};
  });
  var body = document.getElementById('vgbBody'), tim = document.getElementById('vgbTim');
  var chu = tim ? tim.value : '', cuon = body.scrollTop;
  scrHomeVe(body.innerHTML);
  tim = document.getElementById('vgbTim');
  if (tim) {
    tim.value = chu;
    tim.oninput = tim.onsearch = function () { vgbVeTim(this.value); };
    if (chu) vgbVeTim(chu);
  }
  vgbTraCuon(document.getElementById('vgbBody'), cuon);
}
async function tcThuLaiQuyen(nen) {
  var q = tcCuaQuyen();
  if (q.dang) return q.dang;
  var user = q.user, luot = ++q.luot;
  q.dang = (async function () {
    if (!nen) { q.ma = {}; q.trang_thai = 'cho'; await tcVeQuyen(); }
    try {
      var kq = await api('vagabond.nhan_su.o_duoc_vao', {});
      var doi = tcNhanQuyen(kq, user, luot, nen);
      if (S.user === user && TC_QUYEN === q && q.luot === luot && (!nen || doi)) await tcVeQuyen();
    } catch (e) {
      if (!nen && S.user === user && TC_QUYEN === q && q.luot === luot) { tcLoiQuyen(); await tcVeQuyen(); }
    } finally { q.dang = null; }
  })();
  return q.dang;
}

var TC_GIU_MS = 15000;
var TC_DEM = { user: null, kq: {}, luc: 0 };
var TC_LUOT = 0;
var TC_DANG = null;
var TC_NEN = null;

function tcDemCua() {
  var u = (typeof S !== 'undefined' && S && S.user) || '';
  if (TC_DEM.user !== u) { TC_DEM = { user: u, kq: {}, luc: 0 }; TC_DANG = null; }
  return TC_DEM;
}
function tcGoi(can, k, fn, macDinh) {
  var d = tcDemCua();
  can[k] = fn;
  return Promise.resolve(Object.prototype.hasOwnProperty.call(d.kq, k) ? d.kq[k] : macDinh);
}
/* Đếm hết các lượt trong `can` cùng lúc. Lượt nào hỏng thì giữ số cũ chứ
   không xoá về 0, một phép đếm hỏng không được làm mất số của các ô khác. */
function tcDemHet(can) {
  var d = tcDemCua();
  d.luc = Date.now();
  var ks = Object.keys(can);
  return Promise.all(ks.map(function (k) {
    try {
      return Promise.resolve(can[k]()).then(function (v) { return { ok: 1, v: v }; }, function () { return { ok: 0 }; });
    } catch (e) { return Promise.resolve({ ok: 0 }); }
  })).then(function (kq) {
    if (TC_DEM !== d) return;
    for (var i = 0; i < ks.length; i++) if (kq[i].ok) d.kq[ks[i]] = kq[i].v;
  });
}
function tcConO(luot) {
  return luot === TC_LUOT && S.stack[S.stack.length - 1] === scrHome;
}
async function tcNapNen(can) {
  if (TC_DANG) await TC_DANG;
  var d = tcDemCua();
  var thieu = Object.keys(can).some(function (k) { return !Object.prototype.hasOwnProperty.call(d.kq, k); });
  if (!TC_DANG && (thieu || Date.now() - d.luc >= TC_GIU_MS)) {
    var doc = can;
    if (Date.now() - d.luc < TC_GIU_MS) {
      doc = {};
      Object.keys(can).forEach(function (k) { if (!Object.prototype.hasOwnProperty.call(d.kq, k)) doc[k] = can[k]; });
    }
    var p = tcDemHet(doc);
    TC_DANG = p;
    p.then(function () { if (TC_DANG === p) TC_DANG = null; });
  }
  var dang = TC_DANG;
  if (!dang) return;
  await dang;
  /* Không hỏi người dùng còn đứng ở trang chủ: đang ở màn phân hệ hay màn khác
     thì VẪN ghi số vào bảng ô (màn phân hệ mở sau đọc đúng số mới); vgbCapNhatSo
     chỉ sửa ô lớn nào đang hiện, màn khác không có ô đó. Hai lượt mở trang chủ
     chồng nhau cùng đọc một bộ nhớ đếm nên ra cùng một số, không cần chặn. */
  vgbCapNhatSo(await tcDungHtml({}));
}
/* v1053: lời gọi đếm việc của ĐÚNG lần mở trang chủ này. Nạp danh mục chậm hơn lời đáp, hay vẽ lại lần hai sau
   khi đếm nền, vẫn dùng số đó, không đếm thêm (Codex #1025). Lần mở sau mới hỏi số mới. */
var TC_DEM_VIEC = null;
async function scrHome() {
  syncUser();
  var user = S.user;
  var luot = ++TC_LUOT;
  TC_PHU = {};
  TC_DEM_VIEC = window.vgbChuongHoi ? window.vgbChuongHoi(true) : null;
  if (TC_DEM_VIEC) TC_DEM_VIEC.catch(function () { });
  var quyen = tcCuaQuyen();
  var daNap = quyen.trang_thai === 'xong';
  var can = {};
  var dau = await tcDungHtml(can);
  if (!tcConO(luot)) return;
  scrHomeVe(dau);
  if (daNap) {
    if (Date.now() - quyen.luc > TC_QUYEN_GIU_MS) tcThuLaiQuyen(true);
    TC_NEN = tcNapNen(can);
    return;
  }
  try { await loadMasters(); }
  catch (e) { if (S.user === user && tcConO(luot)) tcLoiQuyen(); }
  /* PR B: dựng trang chủ bằng số đếm lần trước (tcGoi trả ngay), vẽ xong mới
     đếm lại ở nền. Bấm đi màn khác trong lúc chờ thì không vẽ đè. */
  can = {};
  var html = await tcDungHtml(can);
  /* Lần mở trang chủ sau đã chạy, hoặc người dùng đã sang màn khác trong lúc
     nạp danh mục lần đầu: không vẽ đè. */
  if (!tcConO(luot)) return;
  tcDoiDanhSach(html);
  TC_NEN = tcNapNen(can);
}

/* Dựng HTML trang chủ. `can` gom các lượt đếm gặp trên đường dựng: chỉ
   những ô tài khoản này thấy mới được đếm, đúng như các điều kiện quyền. */
async function tcDungHtml(can) {
  var apRoles = tcCo('PAY');
  var q = [
    tcGoi(can, 'mr_mua', function () { return nenDemDanhSach('Material Request', { fields: ['name'], filters: { material_request_type: 'Purchase', docstatus: ['<', 2], status: ['in', ['Draft', 'Pending', 'Partially Ordered']] }, limit_page_length: 0 }); }, []),
    tcGoi(can, 'mr_chuyen', function () { return nenDemDanhSach('Material Request', { fields: ['name'], filters: { material_request_type: 'Material Transfer', docstatus: ['<', 2], status: ['in', ['Draft', 'Pending', 'Partially Ordered', 'Partially Received']] }, limit_page_length: 0 }); }, []),
    tcGoi(can, 'mr_sx', function () { return nenDemDanhSach('Material Request', { fields: ['name'], filters: { material_request_type: 'Manufacture', docstatus: ['<', 2], status: ['in', ['Draft', 'Pending', 'Partially Ordered']] }, limit_page_length: 0 }); }, [])
  ];
  /* Con so tren the phai dem DUNG cai man hinh se bay ra.
     Workflow "Duyet phieu chi APP" dat tren CA doctype Payment Entry, nen
     Frappe dong dau "Nháp" len moi phieu tien moi - ke ca phieu THU tien
     khach do may tu tao luc doi soat sao ke, va phieu hoan tien cho khach.
     Man Duyet phieu chi da loc ca hai loai do ra tu lau; the o trang chu thi
     chua, nen the bao 12 ma vao thay 7. */
  if (apRoles) q.push(tcGoi(can, 'pe_chi', function () {
    return nenDemDanhSach('Payment Entry', { fields: ['name', 'party_type'], filters: { payment_type: 'Pay', workflow_state: ['in', myPayStates()] }, limit_page_length: 0 })
      .then(function (ds) { return ds.filter(function (d) { return (d.party_type || '') !== 'Customer'; }); });
  }, []));
  var c = await Promise.all(q.map(function (p) { return (p && p.catch) ? p.catch(function () { return []; }) : p; }));
  var n = c.map(function (x) { return x.length; });

  function card(icon, t1, t2, cnt, fn, green) {
    if (!tcCo(fn)) return '';
    t1 = TC_DU_PHONG.ten[fn] || t1;
    return '<div class="hub" data-go="' + fn + '"><div class="hi">' + icon + '</div>' +
      '<div class="ht"><div class="h1">' + h(t1) + '</div><div class="h2">' + h(t2) + '</div></div>' +
      (cnt ? '<span class="bdg' + (green ? ' g' : '') + '">' + cnt + '</span>' : '') +
      '<span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
  }
  var html = '<div class="sec">Đặt hàng</div><div class="card">' +
    card(TYPES.Purchase.icon, TYPES.Purchase.title, TYPES.Purchase.sub, n[0], 'Purchase') +
    card(TYPES.Transfer.icon, TYPES.Transfer.title, TYPES.Transfer.sub, n[1], 'Transfer') +
    card(TYPES.Manufacture.icon, TYPES.Manufacture.title, TYPES.Manufacture.sub, n[2], 'Manufacture') +
    /* Đề nghị chi: MỌI nhân viên đều thấy, không khoá theo quyền mua hàng
       (anh Việt 19/08/2026). Bạn bếp mua chai nước mắm, bạn quầy mua bình
       gas thì đều lập được ngay trên điện thoại, Uyên nhận và chạy tiếp
       chuỗi duyệt. Trước đó phiếu này chỉ lập được trên Desk. */
    card('🧾', 'Thanh toán nội bộ', 'Ứng tiền mua đồ cho tiệm, hoặc xin trả thẳng cho người bán. Lập phiếu và xem lại phiếu cũ', 0, 'DNC') +
    /* Uyen theo doi don mua hang va cong no nha cung cap ngay tren app,
       khoi mo Desk (anh Viet 12/08/2026). Hai o nay chi hien voi ke toan,
       thu mua va giam doc - gia mua la thong tin nhay cam. */
    (tcCoBatKy(["KHMUA","GOMMUA","PO","CNPT","DUCHI","NCC","BGIA"])
      ? card('🗓️', 'Kế hoạch mua hàng', 'Bánh theo mùa: dự bán nhân công thức ra nguyên liệu phải mua, bấm một nút là có yêu cầu mua', 0, 'KHMUA') +
        card('🧺', 'Gom yêu cầu mua', 'Yêu cầu các bộ phận và hàng dưới tồn tối thiểu, chia theo nhà cung cấp: sửa số, từ chối, bấm Chốt là có đơn mua', 0, 'GOMMUA') +
        card('🧾', 'Đơn mua hàng', 'Đơn đã gửi nhà cung cấp, hàng về tới đâu', 0, 'PO') +
        card('💸', 'Công nợ phải trả', 'Còn nợ nhà cung cấp nào, khoản nào quá hạn', 0, 'CNPT') +
        card('📅', 'Dự chi công nợ', 'Đợt trả nhà cung cấp ngày 10 và 20: chọn trả hết hay một phần, duyệt một lần là có APP', 0, 'DUCHI') +
        card('🏭', 'Danh mục nhà cung cấp', 'Hồ sơ nhà cung cấp và gán nhà cung cấp cho mặt hàng', 0, 'NCC') +
        card('💰', 'Bảng giá mua', 'Giá mua theo đơn vị mua, máy tự quy ra giá mỗi đơn vị kho', 0, 'BGIA')
        /* v565, anh Viet 03/10/2026: *"dong y an luon ban khung di"*.
           Hai o KHPO va KHHDM la ban dung tu khuon danh sach dung chung,
           dat canh o cu de doi chieu tung con so. So da khop tu lau, giu
           lai chi lam nhan vien thu mua bam nham vao ban doi chieu. Hai
           MAN van con trong vgbGo, ai co dia chi van mo duoc de soi; chi
           bo cai NUT tren man Thu mua. */
      : '') +
    '</div>';
  if (tcCoBatKy(["PAY"])) {
    html += '<div class="sec">Duyệt chi</div><div class="card">' +
      card('✍️', 'Duyệt phiếu chi', myPayRoleLabel(), n[3], 'PAY', false) + '</div>';
  }
  if (tcCo("KIT")) {
    var kcn = 0;
    try {
      var kdd = await tcGoi(can, 'mr_bep_hom_nay', function () { return nenDemDanhSach('Material Request', { fields: ['name', 'trang_thai_bep'], filters: { material_request_type: 'Manufacture', docstatus: 1, schedule_date: ['<=', today()] }, limit_page_length: 0 }); }, []);
      kcn = kdd.filter(function (x) { return x.trang_thai_bep !== 'Đã xong'; }).length;
    } catch (e) { }
    var wcn = 0;
    try {
      var wdd = await tcGoi(can, 'ds_Work_Order', function () { return nenDemDanhSach('Work Order', { fields: ['name', 'status'], filters: { docstatus: 1 }, limit_page_length: 0 }); }, []);
      wcn = wdd.filter(function (x) { return WODONE.indexOf(x.status) < 0; }).length;
    } catch (e) { }
    html += '<div class="sec">Bếp</div><div class="card">' +
      card('🧑‍🍳', 'Bảng bếp hôm nay', 'Tổng số bánh cần làm, gộp theo món', kcn, 'KIT') +
      card('🏭', 'Lệnh sản xuất', 'Tạo lệnh, trừ nguyên liệu, in tem', wcn, 'MFG') +
      /* Ke hoach san xuat (anh Viet 28/08/2026). Dat ngay tren Lenh san
         xuat vi thu tu lam viec la doc ke hoach truoc, ra lenh sau. */
      card('📋', 'Lập kế hoạch sản xuất', 'Tính toán nguyên vật liệu, bán thành phẩm, thành phẩm sản xuất trong ngày', 0, 'KHSX') +
      /* Don tiec lam theo don, khong co BOM nen khong di qua Lenh san
         xuat. Van dat trong nhom San xuat vi day la viec cua bep. */
      card('🍽️', 'Đơn tiệc / B2B', 'Tiệc và đơn sỉ: xem thực đơn, xuất nguyên liệu theo hợp đồng', 0, 'TIEC') +
      /* v930 (anh Việt chọn A 21/12/2026): bếp xem món từng event, khách đổi gì, đồng ý đổi sát giờ. */
      card('📅', 'Event sắp tới', 'Đơn event, tea break theo ngày giao: món, số lượng, khách đổi gì', 0, 'EVSAP') +
      /* Danh muc cong thuc cho bep truong (anh Viet 21/08/2026): xem, tao
         moi va dieu chinh BOM ngay tren dien thoai, khoi mo Desk. */
      card('📖', 'Danh mục công thức', 'Công thức ba khu: Pastry, Baker, Quầy Bar - tạo mới và điều chỉnh có phiên bản', 0, 'CTBOM') +
      /* v880: ô riêng cho phiếu đề xuất công thức (trước chỉ là nút ở đáy Danh mục công thức). */
      card('📝', 'Đề xuất công thức', 'Chụp trang sổ công thức, máy đọc thành phiếu, gửi Kế toán duyệt', 0, 'DXCT') +
      /* v929 (anh Việt 21/12/2026): bếp ghi giấy, chụp gửi quản lý, máy nhập. Tự in mẫu giấy tại đây. */
      card('🖨️', 'In giấy cho bếp', 'Sổ lệnh sản xuất, sổ kho bếp, danh mục bán thành phẩm, phiếu cân mẻ in sẵn công thức', 0, 'INGIAY') +
      card('🧾', 'Bill bếp', 'Yêu cầu sản xuất tự in ra giấy ở bếp: xem bill đã ra, in lại, cài máy in', 0, 'BILLBEP') + '</div>';
  } else if (tcCoBatKy(["CTBOM","DXCT","INGIAY"])) {
    /* Quay Bar va ke toan gia thanh KHONG phai bep: ho khong co viec gi voi
       Bang bep hay Lenh san xuat, chi can dung mot the Cong thuc. Nguoi bep
       van thay the do nam trong nhom Bep nhu cu, khong doi cho (anh Viet
       16/09/2026). */
    html += '<div class="sec">Công thức</div><div class="card">' +
      card('📖', 'Danh mục công thức', 'Công thức ba khu: Pastry, Baker, Quầy Bar - tạo mới và điều chỉnh có phiên bản', 0, 'CTBOM') +
      /* v880: ô riêng cho phiếu đề xuất công thức (trước chỉ là nút ở đáy Danh mục công thức). */
      card('📝', 'Đề xuất công thức', 'Chụp trang sổ công thức, máy đọc thành phiếu, gửi Kế toán duyệt', 0, 'DXCT') +
      /* v929: ai xem được công thức (Quầy Bar, Quản lý công thức) cũng tự in giấy (Codex #909). */
      card('🖨️', 'In giấy cho bếp', 'Sổ lệnh sản xuất, sổ kho bếp, danh mục, phiếu cân mẻ in sẵn công thức', 0, 'INGIAY') + '</div>';
  }
  html += '<div class="sec">Bán hàng</div><div class="card">' +
    card('\uD83C\uDF82', 'Kiểm bánh hôm nay', 'Tồn - bếp làm - đã đặt - bán được, tự đếm từ đơn đặt; thẻ Bánh mùa cho bánh trung thu, Tết', 0, 'KBD') +
    /* Kiem banh theo MUA dat ngay duoi kiem banh theo ngay (anh Viet
       17/08/2026). Hai bang tra loi hai cau hoi khac han: bang ngay hoi
       "hom nay con bao nhieu", bang mua hoi "ca mua con bao nhieu". */
    card('🌕', 'Kiểm bánh theo mùa', 'Bánh trung thu, Tết... hàng sản xuất một lô có số lượng giới hạn', 0, 'KBM') + '</div>';
  /* Cho san de chen chip canh bao han muc mua vu. Ve SAU khi man da dung
     xong (mvChipCanhBao), y het cach the Bao cao tong hop dien doanh thu
     hom nay: hong thi trang chu van nguyen ven. */
  html += '<div id="mvCanhBao"></div>';
  if (tcCoBatKy(["RCV"])) {
    var rcn = 0;
    try { rcn = (await tcGoi(can, 'ds_Purchase_Receipt', function () { return api('vagabond.nhan_hang.phieu_cho_nhan'); }, [])).length; } catch (e) { }
    html += '<div class="sec">Kho</div><div class="card">' +
      card('\ud83d\udce5', 'Nhập kho', 'Quét mã phiếu, đếm hàng rồi nhập máy', rcn, 'RCV') + '</div>';
  }
  /* So nhan banh (anh Viet 23/08/2026): thay cai bang Excel ma cua hang phai
     go tay roi chup gui vao nhom Zalo moi sang. Khong khoa theo quyen kho:
     ban quay nhan banh chu khong phai thu kho. */
  html += '<div class="sec">Cửa hàng</div><div class="card">' +
    card('🥐', 'Nhận bánh đầu ngày', 'Bếp giao bao nhiêu, quầy còn bao nhiêu. Thay bảng Excel gửi Zalo', 0, 'NBANH') + '</div>';
  if (tcCoBatKy(["RND"])) {
    var rdn = 0;
    try { rdn = (await tcGoi(can, 'ds_RnD_Purchase_Request', function () { return nenDemDanhSach('RnD Purchase Request', { fields: ['name'], filters: { trang_thai: ['in', ['Mới tạo', 'Đang xử lý']] }, limit_page_length: 0 }); }, [])).length; } catch (e) { }
    html += '<div class="sec">Mua hàng phát sinh (R&amp;D)</div><div class="card">' +
      card('🧪', 'Yêu cầu mua hàng phát sinh', 'Hàng ngoài danh mục hoặc trên 500.000 một hoá đơn', rdn, 'RND') + '</div>';
  }
  var kkn = 0;
  try { kkn = (await tcGoi(can, 'ds_Phieu_Kiem_Ke', function () { return nenDemDanhSach('Phieu Kiem Ke', { fields: ['name'], filters: { trang_thai: 'Đang kiểm' }, limit_page_length: 0 }); }, [])).length; } catch (e) { }
  html += '<div class="sec">Kiểm kê</div><div class="card">' +
    card('\ud83d\udccb', 'Kiểm kê kho', 'Quét mã, đếm hàng thực tế trong kho', kkn, 'KK') + '</div>';
  if (tcCo("POS")) {
    var dsn = 0, dtn = 0, phCho = 0, phTreo = 0, dbn = 0;
    /* v611: số đặt bàn còn chờ xác nhận, máy chủ đếm (dat_ban.dem_cho_xac_nhan). */
    /* v729: số hội thoại khách chưa trả lời trên ô Chat tư vấn khách (máy chủ đếm, hộp thư tắt thì 0). */
    var htk = 0;
    try { htk = (await tcGoi(can, 'hop_thu_khach.dem', function () { return api('vagabond.hop_thu_khach.dem', {}); }, {})).so || 0; } catch (e) { }
    if (tcCo('DATBAN')) { try { dbn = (await tcGoi(can, 'dat_ban.dem_cho_xac_nhan', function () { return api('vagabond.dat_ban.dem_cho_xac_nhan', {}); }, {})).so || 0; } catch (e) { } }
    /* So badge lay tu MAY CHU, khong dem o day: man hinh chi duoc HIEN so,
       khong duoc tu tinh so. Cung nguyen tac voi badge o Ke toan. */
    try {
      var pc = await tcGoi(can, 'don_huy.dem_phieu_cho', function () { return api('vagabond.don_huy.dem_phieu_cho', {}); }, {});
      phCho = pc.cho_chi || 0; phTreo = pc.treo || 0;
    } catch (e) { }
    try { dsn = (await tcGoi(can, 'si_hom_nay', function () { return nenDemDanhSach('Sales Invoice', { fields: ['name'], filters: { posting_date: today(), docstatus: 0, custom_pancake_id: ['!=', ''] }, limit_page_length: 0 }); }, [])).length; } catch (e) { }
    try {
      /* Ba cho lech voi man Don con treo, sua cho khop het:
         1. Man hinh mac dinh nhin 14 ngay gan day, the thi khong co moc duoi
            nao ca - moi to nhap nam lai tu thang nao cung dem, nen the bao mot
            so ma vao man khong tim ra to nao ung voi no.
         2. Man hinh chi lay don CHUA vao quay (`vgb_quay` trong), the thi dem
            ca don da co quay. Nhung don do the dem ma man khong bao gio bay
            ra o bat ky chip nao.
         3. Man hinh co ca don HOM NAY, the thi cat hom nay di.
         Loi ghi chu ngay tren day tu truoc van noi "lay theo 14 ngay gan day",
         tuc y dinh ban dau la vay, chi la code khong lam. */
      /* Codex kiểm v685 (UI15): ô từng đếm từ ngày 14 ngày trước theo giờ UTC
         của trình duyệt tới hết hôm nay, còn màn lấy theo ngày của site từ 14
         ngày trước tới hôm qua, nên ô hiện 11 mà màn chỉ có 3. Nay máy chủ
         đếm bằng đúng bộ lọc của màn (ban_hang._loc_don_treo). */
      dtn = Number((await tcGoi(can, 'si_treo', function () {
        return api('vagabond.ban_hang.dem_don_treo', { so_ngay: 14 });
      }, {})).so) || 0;
    } catch (e) { }
    html += '<div class="sec">Bán hàng</div><div class="card">' +
      /* Ba diem ban gio nam chung mot cua: bam vao la chon D1, NVHTN hay
         Sales Online (anh Viet 10/08/2026). Truoc day Sales dung rieng mot
         nut o ngoai nen nhan vien hay vao nham. */
      card('🧾', 'Tính tiền - hoá đơn bán hàng', 'Chọn điểm bán: District 1, NVHTN, Sales Online', dsn, 'POS') +
      /* v614: ô Danh sách khách hàng chuyển sang phân hệ Khách hàng (CRM),
         anh Việt duyệt mẫu 27/10/2026.
         v709 (#644, anh Việt 02/12/2026): ô Tặng quà khách VIP trở về phân hệ
         Bán hàng, "vì bên đó cần hơn": Sales là người liên hệ khách và lên đơn tặng. */
      /* v729 Chat tư vấn khách đa kênh (97-hop-thu.js), anh Việt duyệt bản vẽ 07/12/2026.
         v1143 (anh Việt chốt 28/12/2026): ô tên Madeleine, dòng nhỏ giữ chữ Chat tư vấn khách. */
      card('💬', 'Madeleine', 'Chat tư vấn khách: Facebook, Instagram, Zalo, WhatsApp, lên đơn', htk, 'HTK') +
      /* v745 (anh Việt 08/12/2026): mọi đơn theo ngày nhận và điểm bán, ngay dưới Chat tư vấn khách. */
      (tcCoBatKy(["QLDT"]) ? card('📒', 'Đơn hàng Madeleine', 'Mọi đơn của mọi nguồn: phân công giao, gọi xe, thu tiền, sửa đơn', 0, 'QLDT') : '') +
      /* v930 (anh Việt chọn A 21/12/2026): đơn event, tea break lên trên app có chi tiết gói, thôi Pancake. */
      ((tcCoBatKy(["EVT"])) ? card('🎉', 'Đơn event, bánh công ty', 'Tea break, event, bánh công ty, bánh sỉ làm riêng (cắt nhỏ, đổi cỡ, in logo): món trong gói, khách đổi lưu bản mới', 0, 'EVT') : '') +
      (tcCoBatKy(["TQV"]) ? card('🎁', 'Tặng quà khách VIP', 'Danh sách tặng theo đợt, liên hệ khách, lên đơn tặng', 0, 'TQV') : '') +
        card('🔐', 'Mã OTP quản lý', 'Cấp mã cho nhân viên sửa hoặc xoá hoá đơn', 0, 'OTP') +
      /* v638: mã QR dán bàn để khách tự gọi món (66-goi-mon-tai-ban.js). */
      (tcCoBatKy(["GMBQR"]) ? card('🔳', 'In QR tại bàn', 'Mỗi bàn một mã QR, khách quét để gọi món; in khổ A6', 0, 'GMBQR') : '') +
      /* v640: menu theo điểm bán cho trang bàn và màn Tính tiền (68-bien-tap-menu.js). */
      (tcCoBatKy(["BTM"]) ? card('📋', 'Biên tập menu', 'Thứ tự nhóm và món, đá đường, topping, ẩn hiện trên web; thẻ QR tại bàn in mã cho khách gọi món', 0, 'BTM') : '') +
      /* v662: đơn khách đặt qua tab Tại quầy trên trang chủ, quầy giao (69-don-giao-quay.js). */
      card('🛵', 'Đơn giao của quầy', 'Đơn web đã trả trước: xác nhận, gọi xe GreenSM; thẻ Thu tại quầy cho đơn web, đơn Sales khách trả tiền mặt, quẹt thẻ', 0, 'DGQ') +
      /* v801: khách đặt bánh web mà trả tại quầy: quầy thu hộ cho Sales (76-don-giao-quay.js). */
      card('🧾', 'Thu tại quầy', 'Khách đặt trên web hoặc với Sales, trả tiền mặt hay quẹt thẻ tại quầy: tiền vào ca quầy, đơn vẫn của Sales', 0, 'TDW') +
      card('🎫', 'Chương trình khuyến mãi - combo', 'Bảy cách thức khuyến mãi, combo rã món, mã voucher, báo cáo tiền đã giảm', 0, 'KM') +
      /* v582: chi Sales that, QLCH, ke toan, giam doc (coQuyenCongNo). */
      (tcCoBatKy(["CN"]) ? card('📒', 'Công nợ phải thu', 'Khách sỉ gom hoá đơn trả sau: gom phiếu, sinh QR, đối soát', 0, 'CN') : '') +
      /* Sổ hàng tặng cho Sales và quản lý cửa hàng (anh Việt 28/09/2026,
         issue #380): cùng màn Duyệt đơn hàng tặng bên Kế toán, mở sẵn chip
         Hoàn tất để tra lại bill đã tặng. Nút Duyệt vẫn chỉ hiện với giám
         đốc, chặn thật ở máy chủ (hang_tang.duoc_duyet). */
      card('🎁', 'Sổ hàng tặng', 'Đơn tặng đã xong và đang chờ duyệt, xem lại bill, xuất Excel', 0, 'SOTANG') +
      /* v607: khách nạp tiền trước rồi trừ dần qua nhiều đơn (55-so-du-tra-truoc.js). */
      card('💳', 'Số dư trả trước của khách', 'Khách nạp tiền trước, các đơn sau trừ dần: nạp tiền, xem sổ, số dư còn lại', 0, 'SODU') +
      /* v611: đặt bàn khách gửi từ web, xác nhận hoặc huỷ kèm email khách và tin Zalo (57-dat-ban.js). */
      (tcCoBatKy(["DATBAN"]) ? card('🪑', 'Thông tin đặt bàn', 'Khách đặt bàn trên web: xác nhận, huỷ kèm lý do, ghi khách đã đến', dbn, 'DATBAN') : '') +
      /* v630: bánh thiết kế riêng khách đặt và cọc trên web (63-don-dat-truoc.js). */
      (tcCoBatKy(["DDT"]) ? card('🎂', 'Đơn bánh thiết kế riêng', 'Khách đặt và cọc trên web: theo dõi cọc, thu phần còn lại, giao bánh và xuất hoá đơn', 0, 'DDT') : '') +
      /* v658: vé sự kiện khách đăng ký trên web (74-khach-su-kien.js). */
      (tcCoBatKy(["KSK"]) ? card('🎟️', 'Khách sự kiện', 'Danh sách khách từng sự kiện, tìm mã vé, đánh dấu đã vào cửa', 0, 'KSK') : '') +
      /* v630: bánh sỉ trên web (64-banh-si.js): đơn theo ngày giao, duyệt quán đăng ký và giá riêng từng khách. */
      (tcCoBatKy(["BSI"]) ? card('🏢', 'Đơn sỉ web', 'Quán, khách sạn đặt sỉ trên web: xem theo ngày giao, giao hàng và xuất hoá đơn', 0, 'BSI') : '') +
      (tcCoBatKy(["BSIKH"]) ? card('🤝', 'Khách sỉ web', 'Duyệt quán đăng ký, bật trả cuối kỳ 15 ngày, gán bảng giá, gửi giá hợp đồng; thẻ Bảng giá sửa giá từng món', 0, 'BSIKH') : '') +
      /* v890: bảng giá sỉ có tên (Sỉ chung, Sỉ thường, Sỉ lớn), giám đốc sửa, Sales và Kế toán xem. */
      (tcCoBatKy(["BGSI"]) ? card('📋', 'Bảng giá sỉ', 'Bảng giá cho quán mới và bảng của từng nhóm quán, giá từng món, tải và nạp Excel', 0, 'BGSI') : '') +
      /* Don treo phai co mot cua rieng, khong nap trong man Doanh thu Sales:
         don treo cua NGAY CU khong ai mo lai ngay do de xem (anh Viet
         13/08/2026). So dem lay theo 14 ngay gan day. */
      card('⏳', 'Đơn còn treo', 'Hoá đơn chưa ghi sổ được và lý do vì sao', dtn, 'DTREO') +
      /* v610: bill quay chuyen khoan chua khop tien, ke ca khoan khach chuyen
         thang vao tai khoan chinh (56-doi-soat-ck.js). Chi QLCH, ke toan. */
      (tcCoBatKy(["DSCK"]) ? card('🏦', 'Đối soát chuyển khoản', 'Bill quầy chuyển khoản chưa khớp tiền, gắn cả khoản khách chuyển thẳng vào tài khoản công ty', 0, 'DSCK') : '') +
      /* Phieu hoan don huy (anh Viet 31/08/2026). Sales lap phieu xong la
         mat dau, vi phan con lai nam ben Ke toan ma v355 da khoa phan he do
         lai. O nay la cua so CHI DOC mo ve phia Sales, kem nut tai uy nhiem
         chi de gui cho khach. */
      card('💸', 'Danh sách phiếu hoàn tiền',
        'Cập nhật danh sách phiếu hoàn đơn huỷ, phiếu hoàn tiền cho đơn hàng đã ghi sổ, tiền khách nộp thừa. Kế toán chi tới đâu hiện tới đó, uỷ nhiệm chi tải về gửi khách' +
        (phTreo ? ' ⚠️ ' + phTreo + ' phiếu treo quá lâu, tiền khách vẫn ở tiệm.' : ''),
        phCho, 'PHHUY') +
      /* Bien nhan nop tien mat (anh Viet 30/08/2026, theo mau ben Lark).
         Thu ngan ba diem ban dem so to, doi chieu doanh thu tien mat cua
         ngay, ky tay roi mang tien ve. O nay bay phieu CUA CHINH MINH;
         ke toan co o rieng ben phan he Ke toan bay tat ca. */
      card('💵', 'Biên nhận nộp tiền mặt', 'Đếm số tờ, đối chiếu doanh thu của ngày, ký giao nhận', 0, 'BNTM') + '</div>';
  }
  /* v614 phân hệ Khách hàng (CRM, 58-crm.js). Anh Việt duyệt 8 màn mẫu ngày
     27/10/2026. Số đỏ trên Danh sách gọi do MÁY CHỦ đếm (crm.tong_quan): số
     khách mình còn phải gọi trong các chiến dịch đang chạy. Tra cứu khách và
     Tặng quà VIP chỉ hiện với Sales như trước, vì máy chủ hai màn đó vẫn chặn
     theo quyền bán hàng. */
  if (tcCoBatKy(["HOMNAY","CRMGOI","DGGOOG","KH"])) {
    var crmn = 0, dggn = 0;
    if (tcCo('CRMGOI')) try { crmn = (await tcGoi(can, 'crm.tong_quan', function () { return api('vagabond.crm.tong_quan', {}); }, {})).viec_toi || 0; } catch (e) { }
    if (tcCo('DGGOOG')) { try { dggn = (await tcGoi(can, 'danh_gia_google.dem', function () { return api('vagabond.danh_gia_google.dem', {}); }, {})).so || 0; } catch (e) { } }
    html += '<div class="sec">Khách hàng</div><div class="card">' +
      /* v818 (#760 M01, M02): cơ hội bán hàng máy tự tìm, chỉ mô phỏng (co_hoi.py). */
      card('🎯', 'Hôm nay', 'Khách đã muốn mua mà chưa xong: chat im, form bỏ dở, đơn web bị từ chối', 0, 'HOMNAY') +
      card('📞', 'Danh sách gọi của tôi', 'Khách được chia cho bạn: gọi, chép tin Zalo, ghi kết quả', crmn, 'CRMGOI') +
      /* v1127: đánh giá Google, máy chủ đếm số chờ trả lời (danh_gia_google.dem). */
      card('⭐', 'Đánh giá Google', 'Khách viết gì trên Google, câu trả lời soạn sẵn, gửi ngay tại đây', dggn, 'DGGOOG') +
      (tcCoBatKy(["KH"]) ? card('👤', 'Tra cứu khách hàng', 'Hồ sơ đầy đủ: món hay mua, dịp đã mua, nhật ký liên hệ, đồng ý nhận tin', 0, 'KH') : '') +
      '</div>';
  }
  /* v1095 (anh Việt 27/12/2026: "Màn hình của nhân viên sales sao lại hiển thị phân hệ marketing",
     anh chọn tách): ô Marketing ra phân hệ riêng, chỉ Marketing, quản lý cửa hàng, giám đốc thấy (coQuyenMkt,
     58-crm.js). Máy chủ từng màn vẫn kiểm vai như cũ. */
  {
    /* Kế toán vẫn thấy Quảng cáo Meta, Lãi Food App theo điều kiện riêng của ô (đối soát). */
    var mkH = (tcCoBatKy(["CRMNHOM","CRMDY","CRMCD","CRMHQ","CRMZL","MAUZL"]) ? card('🧩', 'Nhóm khách', '6 nhóm máy tự chia mỗi đêm và các bộ lọc đã lưu', 0, 'CRMNHOM') +
      card('✅', 'Sổ đồng ý nhận tin', 'Ai đồng ý, ai từ chối, qua kênh nào, ngày nào, ở đâu', 0, 'CRMDY') +
      card('📣', 'Chiến dịch', 'Chọn nhóm khách, món giới thiệu, mã ưu đãi riêng, chia cho Sales', 0, 'CRMCD') +
      card('📊', 'Hiệu quả chiến dịch', 'Doanh thu nhóm được liên hệ so với nhóm đối chứng', 0, 'CRMHQ') +
      card('🤖', 'Tin Zalo tự động', 'Máy tự gửi khách: cảm ơn sau mua hàng, sinh nhật, mời quay lại', 0, 'CRMZL') +
      /* v964 Mẫu tin Zalo (mau_zalo.py, cuối 58-crm.js): xem duyệt, gửi thử, tạo mẫu, khỏi đăng nhập trang Zalo. */
      card('💬', 'Mẫu tin Zalo', 'Mẫu nào đã được Zalo duyệt, gửi thử tới số của bạn, soạn mẫu mới', 0, 'MAUZL') : '') +
      /* v662 Bài đăng mạng xã hội (75-bai-dang.js): Marketing tải ảnh, AI soạn chữ, duyệt, đăng tay. */
      (tcCoBatKy(["BAIDANG"]) ? card('🗓️', 'Bài đăng mạng xã hội', 'Lịch đăng Facebook, Instagram, Threads, Zalo OA: tải ảnh, AI soạn chữ, duyệt', 0, 'BAIDANG') : '') +
      /* v668 Gợi ý mua thêm (78-mon-di-kem.js): duyệt cặp Món đi kèm, mức giữ tại bếp, kết quả. */
      /* v674 Chi phí quảng cáo Meta theo ngày (80-chi-phi-meta.js): số tham khảo cho Marketing. */
      (tcCoBatKy(["QCMETA"]) ? card('📈', 'Quảng cáo Meta', 'Tiền tiêu theo ngày, chiến dịch, khung giờ và gợi ý ngân sách', 0, 'QCMETA') : '') +
      /* v829 #760 M06a, v834 gộp ShopeeFood (80-chi-phi-meta.js): máy tự tính từ báo cáo của sàn, chỉ xem. */
      (tcCoBatKy(["GRABLAI"]) ? card('🛵', 'Lãi và quảng cáo Food App', 'Lãi theo ngày GrabFood, ShopeeFood từ báo cáo sàn và giá vốn thực tế', 0, 'GRABLAI') : '') +
      /* v958 phần 5 app Marketing (giam_gia_app.py): đợt nào cũng chờ giám đốc duyệt. */
      (tcCoBatKy(["GIAMGIA"]) ? card('🏷️', 'Giảm giá Food App', 'Món nên giảm trên GrabFood, ShopeeFood, giảm bao nhiêu thì còn lãi, giám đốc duyệt', 0, 'GIAMGIA') : '') +
      (tcCoBatKy(["MONDK"]) ? card('🥐', 'Món đi kèm', 'Duyệt món gợi ý mua thêm trên web, mức giữ bánh khô tại bếp, kết quả', 0, 'MONDK') : '');
    if (mkH) html += '<div class="sec">Marketing</div><div class="card">' + mkH + '</div>';
  }
  /* v949 Brief thiết kế (75-bai-dang.js): đứng ngoài khối CRM vì designer không có vai CRM vẫn phải thấy việc của mình. */
  if (tcCoBatKy(["KHMKT","BRIEF","TIMSI"])) {
    html += '<div class="sec">Kế hoạch, thiết kế</div><div class="card">' +
      (tcCoBatKy(["KHMKT"]) ? card('🗓️', 'Kế hoạch marketing', 'Lịch các dịp, việc lùi ngày từ Ngày chính, ai làm, hạn nào, ngân sách', 0, 'KHMKT') : '') +
      (tcCoBatKy(["BRIEF"]) ? card('🎨', 'Brief thiết kế', 'Giao việc cho designer, người quay video, xem đang tới đâu, góp ý và duyệt', 0, 'BRIEF') : '') +
      (tcCoBatKy(["TIMSI"]) ? card('📞', 'Tìm khách sỉ', 'Quán đang chào bánh: ai phụ trách, đã nói gì, hôm nay gọi lại quán nào', 0, 'TIMSI') : '') + '</div>';
  }
  /* Anh Viet 14/08/2026: doi ten nut 'Hop dong event, catering' thanh
     'Quan ly hop dong mua ban' va mo cho Loan Anh (Sales), thu mua va ke
     toan. Nen tach han ra mot muc rieng, khong con nam trong khoi Sales. */
  if (tcCoBatKy(["HDG"])) {
    html += '<div class="sec">Hợp đồng - báo giá</div><div class="card">' +
      card('📑', 'Quản lý hợp đồng mua bán', 'Báo giá khách doanh nghiệp xuất PDF theo branding, hợp đồng event - catering - B2B sỉ', 0, 'HDG') + '</div>';
  }
  if (tcCoBatKy(["VD","QLDT","CPX","DSCOD","PHIAPP","CBTT"])) {
    html += '<div class="sec">Giao hàng</div><div class="card">'
      /* v1097: Vận đơn gộp vào màn Đơn hàng. Sales đã có ô đó ở Bán hàng nên không lặp ở đây; kế toán, quản lý thấy
         ô Đơn hàng; nhân viên giao hàng và Thu mua giữ ô Vận đơn. */
      + (tcCoBatKy(["VD"]) ? card('🛵', 'Vận đơn', 'Đơn cần giao, nhận đơn, ảnh giao, ký nhận', 0, 'VD')
        : tcCo('POS') ? '' : card('📒', 'Đơn hàng Madeleine', 'Mọi đơn của mọi nguồn: phân công giao, gọi xe, thu tiền, sửa đơn', 0, 'QLDT'))
      /* Chi phi xe truoc day lap trong chan man Van don. Chi Dung theo doi
         chi phi xe hang thang nen dua han ra ngoai (anh Viet 13/08/2026). */
      + card('⛽', 'Chi phí xăng xe - sửa xe', 'Khai chi phí, duyệt, hoàn ứng và xuất Excel theo dõi', 0, 'CPX')
      + card('💵', 'Đối soát COD', 'Tiền shipper thu hộ và nộp về cuối ngày, theo từng người', 0, 'DSCOD')
      /* Anh Viet 03/10/2026: tien tra cho app giao ngoai truoc day chi nam
         roi tren tung van don, khong ai cong duoc theo thang. */
      + card('🧾', 'Phí giao hàng book app', 'Tiền trả cho Ahamove, GreenSM, BE, Grab, Lalamove theo tháng', 0, 'PHIAPP')
      + card('⚠️', 'Cảnh báo thanh toán', 'Hoá đơn thiếu hoặc sai phương thức, vận đơn treo COD nhầm', 0, 'CBTT')
      + '</div>';
  }
  var xemBaoCao = tcCo('BCHUB');
  /* Viec hom nay (#351): quyen do may chu tra ve (phan_tich.QUYEN_BANG_SANG).
     Marketing hay quan ly bep co the co quyen nay ma khong co quyen xem bao
     cao doanh thu, nen o nay dung duoc ca khi khong co khoi Bao cao. */
  var xemBangSang = tcCo('BCSANG');
  var oBangSang = tcCoBatKy(["BCSANG"]) ? card('🧭', 'Việc hôm nay', 'Máy đọc số hôm qua, nháp sẵn việc để giao', 0, 'BCSANG') : '';
  if (!xemBaoCao && oBangSang) html += '<div class="sec">Việc hôm nay</div><div class="card">' + oBangSang + '</div>';
  if (tcCoBatKy(["BCHUB","BC:BC03","BC:BC04","BC:BC05","BC:BC08","BC:BC07"])) {
    html += '<div class="sec">Báo cáo</div><div class="card">' + oBangSang +
      card('📈', 'Báo cáo tổng hợp', 'Đang cộng sổ doanh thu hôm nay...', 0, 'BCHUB') +
      card('🛵', 'Doanh thu theo nguồn đơn', 'Tại chỗ, Sales Online, GrabFood, ShopeeFood...', 0, 'BC:BC03') +
      card('💳', 'Phương thức thanh toán', 'Tiền mặt, chuyển khoản, thẻ, ví, công nợ', 0, 'BC:BC04') +
      card('🧾', 'Đối soát hoá đơn điện tử', 'Chờ ký, đã ký, CQT chấp nhận, chưa xuất', 0, 'BC:BC05') +
      card('🍰', 'Món bán chạy', 'Xếp hạng theo số lượng bán ra', 0, 'BC:BC08') +
      card('✂️', 'Sửa và huỷ hoá đơn', 'Ai sửa, ai huỷ, làm gì trên hoá đơn nào', 0, 'BC:BC07') + '</div>';
  }
  /* v626 phân hệ Tài chính (anh Việt 31/10/2026): chỉ Giám đốc và người Giám
     đốc chọn đích danh (tai_chinh.VAI_LUON_XEM + Cài đặt Tài chính). Ô Khách
     nợ mình, Mình nợ NCC, Chờ chi, Tiền khách gửi trước dùng khoá RIÊNG mở
     sang màn đã có: dùng chung khoá CN, SODU thì Sales cũng thấy phân hệ này. */
  if (tcCoBatKy(["TCTQ","TCTIEN","TCDONG","TCDB","TCLL","TCTL","TCPT","TCPTR","TCCHO","TCTT","TCCD"])) {
    html += '<div class="sec">Tài chính</div><div class="card">' + card('📊', 'Tổng quan tài chính', 'Tiền, lãi lỗ, công nợ trên một màn', 0, 'TCTQ') +
      card('💵', 'Tiền hiện có', 'Tiền mặt từng két và ngân hàng, đối chiếu SePay', 0, 'TCTIEN') +
      card('🔁', 'Dòng tiền', 'Tiền vào, tiền ra từng ngày, bỏ chuyển nội bộ', 0, 'TCDONG') +
      card('🔮', 'Dự báo 30 ngày', 'Số dư sau khi thu nợ, trả nhà cung cấp, chi đã duyệt', 0, 'TCDB') +
      card('📈', 'Lãi lỗ tháng', 'Doanh thu, giá vốn, chi phí, lãi theo sổ cái', 0, 'TCLL') +
      card('🥐', 'Tỉ lệ giá vốn và hao hụt', 'Food cost, prime cost, hao hụt kiểm kê và xuất huỷ', 0, 'TCTL') +
      card('📥', 'Khách nợ mình', 'Công nợ phải thu', 0, 'TCPT') +
      card('📤', 'Mình nợ nhà cung cấp', 'Công nợ phải trả, quá hạn lên đầu', 0, 'TCPTR') +
      card('⏳', 'Chờ chi', 'Hồ sơ thanh toán đã duyệt, chưa chuyển tiền', 0, 'TCCHO') +
      card('🎟️', 'Tiền khách gửi trước', 'Số dư trả trước của khách', 0, 'TCTT') +
      card('⚙️', 'Cài đặt tài chính', 'Chốt số dư đầu, chọn người được xem', 0, 'TCCD') + '</div>';
  }
  /* KHOI KE TOAN: chi ke toan, thu mua, giam doc. Anh Viet 30/08/2026 bat
     duoc lo hong nay - dieu kien cu la `isSales()` nen ca thu ngan cung
     nhin thay Cong no phai tra, Tai san va But toan tay. Xem
     `coQuyenKeToan` o 01-khung-app.js. */
  if (tcCoBatKy(["HDBAN","DSCK","TRUKHO","HDMUA","DCM","DSVN","CN","GHDSI","CNPT","HT","APPTT","BC:BC05","TS","CP242","DSMETA","NQ","TCQUY","BT","SKCHO","GVT","DUYETTANG"])) {
    /* Badge do so phieu hoan tien dang CHO CHI (anh Viet 18/08/2026): "chi
       Dung Ke toan truong de nhan biet".

       Hong thi bang 0 chu khong chan trang chu: mot phep dem hong khong
       duoc lam ca man hinh trang. Cung mot nep voi bcSoHomNay. */
    var htChoChi = 0;
    try { if (tcCo('TRUKHO') && nenCoQuyen('ban_hang')) htChoChi = (await tcGoi(can, 'hoan_tien.dem_cho_chi', function () { return api('vagabond.hoan_tien.dem_cho_chi', {}); }, {})).cho_chi || 0; } catch (e) { }
    /* Don hang tang cho giam doc duyet. So lay tu MAY CHU, cung nguyen tac
       voi badge phieu hoan: man hinh chi duoc HIEN so, khong tu dem. */
    var tgCho = 0, tgQuaHan = 0;
    try {
      var tg = tcCo('TRUKHO') && nenCoQuyen('ban_hang') ? await tcGoi(can, 'hang_tang.dem_cho_duyet', function () { return api('vagabond.hang_tang.dem_cho_duyet', {}); }, {}) : {};
      tgCho = tg.cho || 0; tgQuaHan = tg.qua_han || 0;
    } catch (e) { }
    /* v550: so hoa don ghi so luc kho chua co hang, lay tu may chu. */
    var tkCho = 0;
    try { if (tcCo('TRUKHO')) tkCho = (await tcGoi(can, 'tru_kho_bu.dem_chua_tru_kho', function () { return api('vagabond.tru_kho_bu.dem_chua_tru_kho', {}); }, {})).so || 0; } catch (e) { }
    html += '<div class="sec">Kế toán</div><div class="card">' +
      card('🧾', 'Hoá đơn bán ra', 'Lọc theo điểm bán và trạng thái hoá đơn điện tử', 0, 'HDBAN') +
      (tcCoBatKy(["DSCK"]) ? card('🏦', 'Đối soát chuyển khoản', 'Bill quầy chuyển khoản chưa khớp tiền, gắn cả khoản khách chuyển thẳng vào tài khoản công ty', 0, 'DSCK') : '') +
      card('📦', 'Hoá đơn chưa trừ kho', 'Bán lúc kho điểm bán chưa có hàng, trừ bù khi hàng về', tkCho, 'TRUKHO') +
      card('🛒', 'Hoá đơn mua vào', 'Lọc theo nhà cung cấp, hạn trả, còn nợ', 0, 'HDMUA') +
      card('🔗', 'Đối chiếu hoá đơn mua', 'Nối hoá đơn nhà cung cấp với phiếu nhập kho rồi ghi sổ một nút', 0, 'DCM') +
      /* v579 (#420): đối soát báo cáo vendor, tách khỏi ô Đối soát hoá đơn
         điện tử (trạng thái phát hành HĐĐT) theo maquette anh duyệt 03/10. */
      card('⇄', 'Đối soát nhà cung cấp', 'Tiền bán qua sàn và cổng thẻ · Chuyến đi · Thẻ tín dụng', 0, 'DSVN') +
      card('📒', 'Công nợ phải thu', 'Khách nào còn nợ mình', 0, 'CN') +
      /* v890: giá hợp đồng quán sỉ thấp hơn bảng mức sàn chờ Kế toán duyệt (anh Việt 17/12). */
      (tcCoBatKy(["GHDSI"]) ? card('🤝', 'Giá hợp đồng sỉ', 'Giá Sales gửi cho quán sỉ thấp hơn bảng mức sàn: duyệt hoặc trả lại', 0, 'GHDSI') : '') +
      card('💸', 'Công nợ phải trả', 'Mình còn nợ nhà cung cấp nào', 0, 'CNPT') +
      /* Hoan tien doi han tu khoi Ban hang sang day (anh Viet 18/08/2026).
         Ly do dung: nguoi QUYET CHI la ke toan chu khong phai Sales. Sales
         chi lap phieu, va van lap duoc tu nut Hoan tien tren man Chi tiet
         don nhu cu - duong do khong doi.

         So badge lay tu MAY CHU (dem_cho_chi), khong dem o day: man hinh
         chi duoc hien so, khong duoc tu tinh so. */
      card('↩️', 'Danh sách Phiếu hoàn tiền (Cash-back)', 'Phiếu chờ chi, ảnh bằng chứng, tài khoản khách, đối soát lệnh chi', htChoChi, 'HT') +
      /* Ho so thanh toan (APP): thu mua lap, ke toan duyet, giam doc duyet,
         chuyen tien roi may do SePay xoa cong no, xong gui thu bao nha cung
         cap. Anh Viet 13/08/2026: lam tren app cho do roi so voi desktop. */
      card('📁', 'Tạo APP - Hồ sơ thanh toán', 'Lập đề nghị trả tiền, duyệt hai cấp, khớp SePay và báo nhà cung cấp', 0, 'APPTT') +
      (tcCoBatKy(["BC:BC05"]) ? card('🏛️', 'Đối soát hoá đơn điện tử', 'Chờ ký, đã ký, CQT chấp nhận, chưa xuất', 0, 'BC:BC05') : '') +
      /* Hai man cho chi Dung, anh Viet dat 14/08/2026. Truoc do so co 174
         tai khoan tieng Viet ma chi hai but toan go tay, va khong mot tai
         san nao duoc khai. */
      card('🏗️', 'Tài sản và công cụ dụng cụ', 'Khai tài sản, chạy khấu hao và phân bổ 242 hàng tháng', 0, 'TS') +
      /* v674 (anh Việt 18/11/2026): Bảng kê 242 và đối soát chi phí Meta (79, 80). */
      card('📅', 'Bảng kê chi phí trả trước 242', 'Khoản đã vào 242, khai số tháng, bút toán phân bổ hằng tháng', 0, 'CP242') +
      card('📣', 'Đối soát chi phí Meta', 'Sao kê thẻ, ba con số, bút toán nháp Nợ 6417 Có 3411', 0, 'DSMETA') +
      /* Bien nhan nop tien mat, ban cua KE TOAN: bay phieu cua MOI nguoi,
         loc theo diem ban, xuat Excel. Nhan vien lap phieu o o cung ten
         ben phan he Ban hang. Cung mot bang du lieu, khac moi bo loc. */
      card('💵', 'Biên nhận nộp tiền mặt', 'Theo dõi phiếu của mọi điểm bán, ký nhận tiền, xuất Excel', 0, 'NQ') +
      /* v628 Quỹ tiền mặt công ty (anh Việt duyệt 02/11/2026): chị Dung kiểm quỹ, ghi nộp ngân hàng.
         Người xem Tài chính mà không thuộc khối này mở từ dòng Quỹ công ty ở màn Tiền hiện có. */
      card('🪙', 'Quỹ tiền mặt công ty', 'Tiền trong quỹ, kiểm quỹ, nộp tiền mặt vào ngân hàng', 0, 'TCQUY') +
      card('📒', 'Bút toán tay', 'Trích lương, bảo hiểm, phân bổ, kết chuyển thuế theo định khoản mẫu', 0, 'BT') +
      /* v718 (anh Việt 04/12/2026): đúng các khoản tin 08:00 nhắc; lập bút toán hoặc gắn bút toán có sẵn từ từng dòng. */
      card('🧾', 'Sao kê chưa có chứng từ', 'Tiền vào, tiền ra tài khoản công ty chưa gắn chứng từ; lập bút toán hoặc gắn bút toán có sẵn', 0, 'SKCHO') +
      /* #482: giá vốn nguyên liệu theo công thức và giá bán đề xuất, cho Khải. */
      (tcCoBatKy(["GVT"]) ? card('🧮', 'Giá vốn tạm tính', 'Giá vốn nguyên liệu, hệ số giá bán, giá đề xuất, tính giá món thử R&D', 0, 'GVT') : '') +
      /* Duyet don hang tang (anh Viet 31/08/2026). Don tra bang phuong thuc
         Hang tang KHONG ghi so duoc cho toi khi giam doc bam duyet o day.
         Dat trong phan he Ke toan theo dung yeu cau cua anh Viet. */
      card('🎁', 'Duyệt đơn hàng tặng',
        'Đơn tặng không thu tiền đang chờ duyệt' +
        (tgQuaHan ? ' · ' + tgQuaHan + ' đơn chờ quá lâu' : '') +
        '. Duyệt rồi đơn mới ghi sổ được.', tgCho, 'DUYETTANG') + '</div>';
  }

  /* Nhan su. Anh Viet chot 01/09/2026: nut KPI chi cho quan ly, ke toan,
     giam doc thay. Chan that nam o may chu (kpi._kiem_quyen), day chi an o.

     O "KPI cua toi" nam NGOAI dieu kien do: ai cung phai xem duoc diem cua
     chinh minh. Cuoi ky moi cho biet thi KPI chi la bang cham diem, khong
     phai cong cu dieu hanh. */
  /* v622 (anh Việt 30/10/2026): ô Tuyển dụng cho mọi quản lý bộ phận; số trên
     ô là hồ sơ mới chưa ai liên hệ, máy chủ đếm (tuyen_dung.dem_cho_goi). */
  var tdn = 0;
  if (tcCo('TD')) { try { tdn = (await tcGoi(can, 'tuyen_dung.dem_cho_goi', function () { return api('vagabond.tuyen_dung.dem_cho_goi', {}); }, {})).so || 0; } catch (e) { } }
  /* v702: ô Nhân viên cho Kế toán, giám đốc và Phòng Nhân sự; v706 thêm người được gán ở Quyền nhân sự
     (coQuyenXemNv, cùng điều kiện với màn). Máy chủ chặn ở thu_viec.nhan_vien. */
  var ccTt = S.chamCong || {};
  if (tcCoBatKy(["TD","KPI","NSDY","NSXL","NSCV","NSBC","NSBAO","NSNV","NSBD","NSMOI","NSCD"])) {
    html += '<div class="sec">Nhân sự</div><div class="card">' +
      (tcCoBatKy(["TD"]) ? card('🧑‍💼', 'Tuyển dụng',
        'Hồ sơ ứng viên từ web và mã QR, hẹn phỏng vấn, chấm phiếu, bật tắt vị trí trên web', tdn, 'TD') : '') +
      (tcCoBatKy(["KPI"]) ? card('📊', 'Duyệt KPI và hoa hồng',
        'Chấm điểm theo kỳ tháng, tính hoa hồng bậc thang, duyệt ba cấp rồi cộng vào bảng lương',
        0, 'KPI') +
      '' : '') +
      (tcCoBatKy(["NSDY"]) ? card('✅', 'Cấp quản lý duyệt đơn', 'Mọi yêu cầu chờ duyệt ở một danh sách: nghỉ, đi muộn, đổi ca, bổ sung công, ca phát sinh', +ccTt.cho_duyet || 0, 'NSDY') : '') +
      (tcCoBatKy(["NSXL"]) ? card('🗓️', 'Xếp lịch', 'Xếp ca theo tuần, nhận ca nhân viên đăng ký, chép tuần trước, gửi lịch', +ccTt.dang_ky || 0, 'NSXL') : '') +
      /* v752 (anh Việt 08/12): Công việc của ca, chấm điểm, điểm tháng; mọi người quản lý trong phạm vi. */
      (tcCoBatKy(["NSCV"]) ? card('☑', 'Công việc', 'Việc của từng ca: ai đã làm, ảnh và video bằng chứng, chấm điểm, việc không làm được', 0, 'NSCV') : '') +
      (tcCoBatKy(["NSBC"]) ? card('📋', 'Bảng chấm công', 'Hôm nay ai vào, ai trễ; bảng công tháng, khoá kỳ, xuất Excel', 0, 'NSBC') : '') +
      /* v712 (anh Việt 03/12): báo cáo tổng quan cho Kế toán và giám đốc. */
      (tcCoBatKy(["NSBAO"]) ? card('📈', 'Báo cáo nhân sự', 'Quân số, người mới, nghỉ việc, giờ công, đi muộn, phép, thử việc sắp hết; xuất Excel', 0, 'NSBAO') : '') +
      (tcCoBatKy(["NSNV"]) ? card('🗂️', 'Nhân viên', 'Danh sách nhân viên, chuyển hồ sơ từ iPOS HRM, thử việc, đánh giá thử việc và hồ sơ nhân sự', 0, 'NSNV') : '') +
      /* v794 (anh Việt chốt 11/12): báo nghỉ việc, đổi lương, chức vụ có Kế toán duyệt; cùng quyền với ô Nhân viên. */
      (tcCoBatKy(["NSBD"]) ? card('🔁', 'Biến động nhân sự', 'Phiếu thưởng, phiếu phạt, báo nghỉ việc, đổi lương, phụ cấp, bộ phận; Kế toán duyệt', 0, 'NSBD') : '') +
      /* v741 (anh Việt 08/12): mời nhân viên mới và tài khoản Phòng Nhân sự bằng email, như iPOS HRM. */
      (tcCoBatKy(["NSMOI"]) ? card('✉️', 'Mời nhân viên', 'Gửi email mời người mới đặt mật khẩu, hoàn thiện hồ sơ rồi chấm công; mời tài khoản Phòng Nhân sự', 0, 'NSMOI') : '') +
      /* v699: Cài đặt nhân sự, chỉ Kế toán và giám đốc (máy chủ chặn ở onboard._kiem_cai_dat). */
      /* v712 (anh Việt 03/12): bốn ô cài đặt gom về một ô, bên trong chia nhóm và có ô tìm. */
      /* v799: thêm người có vai VGB - Cài đặt nhân sự (coMoCaiDatNs). */
      (tcCoBatKy(["NSCD"]) ? card('⚙️', 'Cài đặt nhân sự', 'Một chỗ cho mọi cài đặt: hồ sơ, điểm làm, ca, chấm công, nghỉ, bộ phận, quyền, hoa hồng', 0, 'NSCD') : '') + '</div>';
  }
  /* v701: người có hồ sơ nhân sự (người mới sau onboard) thấy ô của mình; số trên ô là
     1 khi hồ sơ còn chờ chính người đó điền hoặc sửa. */
  /* v706 (anh Việt 01/12/2026: "chưa thấy nút chấm công"): mục Của tôi luôn có Chấm công, Lịch
     làm việc, Đăng ký ca; tài khoản chưa nối hồ sơ nhân viên thì màn tự nói cách gỡ. */
  if (tcCoBatKy(["NSCC","NSLV","NSDK","HSNS"])) {
    var hsCan = S.hoSoNv && (S.hoSoNv.tt === 'Chưa gửi' || S.hoSoNv.tt === 'Trả lại') ? 1 : 0;
    html += '<div class="sec">Của tôi</div><div class="card">' +
      card('🕘', 'Chấm công', 'Vào ca, ra ca bằng một nút', 0, 'NSCC') +
      card('📅', 'Lịch làm việc', 'Ca tuần này, xin nghỉ, đi muộn, về sớm, đổi ca, bổ sung công', 0, 'NSLV') +
      card('📝', 'Đăng ký ca', 'Chọn ca muốn làm tuần sau, người phụ trách nhận vào lịch', 0, 'NSDK') +
      (tcCoBatKy(["HSNS"]) ? card('🪪', 'Hồ sơ nhân sự của tôi', 'Thông tin cơ bản, căn cước, tài khoản nhận lương, học vấn và giấy tờ · ' + (S.hoSoNv && S.hoSoNv.nhan || [''])[0], hsCan, 'HSNS') : '') + '</div>';
  }
  html += '<div class="sec">KPI của tôi</div><div class="card">' +
    card('🙋', 'Điểm KPI của tôi',
      'Xem điểm từng tiêu chí của chính mình và nói lại nếu thấy chưa đúng', 0, 'KPITOI') +
    /* v638: ai cũng xem được hoa hồng giới thiệu của mình; quản lý thấy thêm
       bảng toàn tiệm ngay trong màn đó (máy chủ chặn bằng gioi_thieu.VAI_XEM). */
    card('🤝', 'Hoa hồng giới thiệu',
      'Đơn khách gõ số của bạn vào ô Mã giới thiệu: tiền hàng, hoa hồng đã ghi sổ và đang chờ', 0, 'HHGT') + '</div>';

  html += '<div class="sec">Cài đặt</div><div class="card">' +
    (tcCoBatKy(["CDDB","BGDB","CDKS","CDPT","CDTK","CDSP","CDMI","CDMU","CDQQ","CDHT","CDCN","CDKHO","CDTL","CDSE","NHAPSK"])
      ? card('🏪', 'Điểm bán', 'Chi nhánh, mã quầy, nguồn đơn - khai một nơi dùng cho cả hệ', 0, 'CDDB') +
        card('💲', 'Bảng giá theo điểm bán', 'Giá riêng của từng điểm như NVH, sửa một lượt hoặc qua Excel', 0, 'BGDB') +
        card('🔒', 'Khoá sổ', 'Chốt số liệu kỳ cũ, không ai sửa hay huỷ được nữa', 0, 'CDKS') +
        card('💳', 'Phương thức thanh toán', 'Máy cà thẻ, ví, công nợ - và mã gửi cơ quan thuế', 0, 'CDPT') +
        card('🏦', 'Tài khoản nhận tiền', 'Số tài khoản sinh mã QR, khai riêng được cho từng nguồn đơn', 0, 'CDTK') +
        card('🎂', 'Danh mục sản phẩm', 'Mở mã hàng mới trong bảy ô, máy tự đặt mã và cảnh báo trùng tên', 0, 'CDSP') +
        card('🖨', 'Máy in', 'Sổ máy in từng điểm bán và khổ giấy cho mỗi loại phiếu', 0, 'CDMI') +
        /* Mau in nam ngay duoi May in vi hai man hay bi lan: May in la
           "in o dau, to bao nhieu", Mau in la "tren to do in nhung gi". */
        card('🧾', 'Mẫu in ấn', 'Trên tờ hoá đơn và tem in những gì, chữ to hay nhỏ, in thử ngay tại quầy', 0, 'CDMU') +
        card('🙅', 'Quyền tại quầy', 'Thu ngân được bỏ món tới đâu, khi nào phải xin quản lý', 0, 'CDQQ') +
        card('🎖️', 'Hạng thành viên', 'Ngưỡng lên hạng, giảm giá, tích điểm và xét lại hàng loạt', 0, 'CDHT') +
        card('🌙', 'Cuối ngày: ghi sổ và xuất hoá đơn', 'Bật tắt từng điểm bán, chọn giờ chạy', 0, 'CDCN') +
        card('📦', 'Ngưỡng kho', 'Dung sai giao thừa giao thiếu, hạn dùng tối thiểu khi nhận', 0, 'CDKHO') +
        card('💬', 'Trợ lý hướng dẫn dùng app', 'Khoá API, hạn mức lượt hỏi và ai được dùng', 0, 'CDTL') +
        card('🏦', 'SePay: nhận giao dịch ngân hàng', 'Đường dẫn webhook, bản đồ tài khoản, nạp bù sao kê cũ', 0, 'CDSE') +
        /* Nhập tệp sao kê: bù những khoản SePay không đẩy về. OCB không có
           một khoản nào dưới 100k trong khi MB có sáu - chỗ mất nằm giữa
           NGÂN HÀNG và SePay, ngoài tầm sửa của tiệm. Đây là phần trong tầm. */
        card('📑', 'Nhập tệp sao kê ngân hàng', 'Thả sổ phụ, máy so số dư, từng giao dịch và sổ cái, chỉ đúng khoản thiếu', 0, 'NHAPSK')
      : '') +
    /* Trang dat banh web: Minh Vu doi anh ben Pancake xong bam mot nut la web
       doi theo, khong phai cho hay nho ai deploy (anh Viet 03/09/2026). Mo
       cho ca sales vi chinh sales la nguoi cam danh muc Pancake. */
    /* Cai dat loi va API (v570): trang Vagabond Settings tren app. Chi quan
       tri; may chu kiem lai quyen o tung cua vagabond.cai_dat_loi. */
    (tcCoBatKy(["CDLOI"])
      ? card('🔑', 'Cài đặt lõi và API', 'Khoá kết nối, hoá đơn điện tử, ngân hàng, giao hàng, Zalo: điền ngay trên app', 0, 'CDLOI')
      : '') +
    /* v646: Cài đặt tự động hoá (69-tu-dong-hoa.js). Giám đốc, quản trị sửa;
       quản lý bộ phận xem tình hình việc máy soạn sẵn của bộ phận mình. */
    (tcCoBatKy(["CDTDH"])
      ? card('⚡', 'Cài đặt tự động hoá', 'Việc máy soạn sẵn cho từng bộ phận: bật tắt, giờ chạy, quá hạn báo ai', 0, 'CDTDH')
      : '') +
    /* Quan ly nguoi dung: anh Viet, chi Dung va De. Bay theo goi chuc vu chu
       khong bay ma tran 40 vai tro cua Frappe ra man hinh dien thoai. */
    /* Bo chuyen BTP cap 1 sang Phantom. Chi giam doc va quan ly he thong,
       vi day la thao tac doi cau hinh kho cua ca tram ma hang. */
    (tcCoBatKy(["PTDON","PTCH"])
      ? card('🧹', 'Dọn chứng từ thử', 'Đóng nốt lệnh sản xuất treo trên bán thành phẩm trước khi chuyển Phantom', 0, 'PTDON') +
        card('👻', 'Chuyển bán thành phẩm sang Phantom', 'Bỏ ghi sổ kho cấp BTP, chạy thử xem trước rồi mới ghi thật', 0, 'PTCH')
      : '') +
    (tcCoBatKy(["QLND","QLQ"])
      ? card('👥', 'Quản lý người dùng', 'Mời tài khoản mới, xếp gói chức vụ, bật tắt nhân viên nghỉ', 0, 'QLND') +
        card('🗝', 'Quản lý quyền', 'Mười một gói chức vụ, gói nào làm được gì và ai đang giữ', 0, 'QLQ')
      : '') +
    /* Thông báo đẩy: MỌI vai đều thấy ô này, vì phiếu chờ ai thì báo người
       đó. Để trong Cài đặt chứ không hỏi ngay lúc mở app: trình duyệt chỉ
       cho hỏi một lần, bấm Chặn là chặn vĩnh viễn. */
    card('🔔', 'Thông báo trên điện thoại', 'Bật rung khi có phiếu chờ bạn duyệt, và kiểm thử một tin', 0, 'CDTB') +
    /* v870: mọi người nối Zalo riêng để nhận việc của bộ phận mình (zalo_rieng.py). */
    card('💬', 'Nhận tin việc qua Zalo', 'Nối Zalo một lần, máy gửi riêng việc của bộ phận bạn', 0, 'CDZR') +
    (tcCoBatKy(["CDZRDS"]) ? card('👥', 'Ai đã nhận tin Zalo', 'Ai đã nối Zalo, ai chưa, nhắc người chưa nối', 0, 'CDZRDS') : '') +
    card('📦', 'Tra tồn kho', 'Xem tồn hiện tại theo kho', 0, 'STOCK') +
    card('🧭', 'Tồn kho theo chặng', 'Hàng của bếp đang đứng ở chặng nào: nguyên liệu, BTP sơ cấp, BTP sẵn sàng hay thành phẩm', 0, 'TONCHANG') +
    card('👤', 'Tài khoản', 'Thông tin tài khoản và đăng xuất', 0, 'ACC') +
    '</div>' +
    '<div style="text-align:center;color:#a0a6b4;font-size:12px;padding:14px 10px 4px;line-height:1.6">' +
    h(S.me.full_name || S.user) + ' &middot; ' + h(shortDep(S.me.bo_phan) || 'Chưa gắn bộ phận') +
    '<br>' + h(S.user) +
    '<br>Bấm chia sẻ trên trình duyệt rồi chọn "Thêm vào MH chính" để dùng như app</div>';

  return html;
}

// Chỉ các lượt đọc phụ của Trang chủ, dùng chung trong một lần mở và các lần
// vẽ lại vì quyền về. Không nhớ thao tác ghi hoặc API của màn khác.
var TC_PHU = {};
function tcDocPhu(m, a) {
  var k = JSON.stringify([S.user, m, a]);
  if (!TC_PHU[k]) TC_PHU[k] = api(m, a);
  return TC_PHU[k];
}
function scrHomeVe(html) {
  var b = frame(APPNAME, html);
  b.onclick = function (e) {
    var r = e.target.closest('[data-go]'); if (!r) return;
    /* Goi thang vgbGo - MOT cho dinh tuyen duy nhat.

       Truoc 16/08/2026 cho nay chep lai gan nguyen si than cua vgbGo. Hai
       ban song song thi lech nhau luc nao khong hay: den hom nay ban o day
       co 'HT' ma thieu 'XKH','XKD'; con vgbGo co 'XKH','XKD' ma thieu 'HT'.
       Anh Viet bam the Hoan tien tu man phan he Ban hang - duong di qua
       vgbGo - nen khong co phan ung gi. Nay xoa han ban chep, con mot cho.
    */
    return vgbGo(r.dataset.go);
  };
  vgbGomNhom();
  bcSoHomNay();
  bsSoTrangChu();
  mvChipCanhBao();
  vgbNapKhungCo();
  try { qdHenNhac(); } catch (e) { }
}

/* Danh bạ các màn danh sách mà TÀI KHOẢN NÀY được xem, do máy chủ trả về.

   Vì sao hỏi máy chủ chứ không tự đoán theo vai ở màn: danh sách quyền chỉ
   được khai MỘT nơi, ở Python. Đoán lại ở đây là đẻ ra bản sao thứ hai, và
   hai bản sẽ lệch nhau vào một ngày không ai đoán trước.

   Chạy SAU khi trang chủ đã dựng xong, và hỏng thì im lặng bỏ qua: một lỗi
   đọc danh bạ không được làm vỡ trang chủ của cả quán. Lần đầu vào chưa có
   danh bạ thì nhóm Danh mục chưa hiện, xong lượt hỏi thì tự hiện ra. */
var VGB_KHUNG_CO = null;

async function vgbNapKhungCo() {
  /* v1113: nhận cùng lời đáp quyền trang chủ, không hỏi danh bạ lần hai. */
}

/* Chip do canh bao han muc mua vu (anh Viet chot 18/08/2026).

   Chay SAU khi ve xong trang chu, va hong thi im lang bo qua - mot loi doc
   bang mua vu khong duoc lam vo trang chu cua ca quan.

   Ban lo hien rieng va hien truoc: con so am nghia la da co don khong giao
   duoc, va do la viec phai goi khach ngay hom nay. */
async function mvChipCanhBao() {
  var o = document.getElementById('mvCanhBao');
  if (!o) return;
  var kq;
  try { kq = await tcDocPhu('vagabond.mua_vu.canh_bao', {}); } catch (e) { return; }
  if (!kq || !kq.so) return;
  var lo = (kq.ds || []).filter(function (x) { return x.ban_lo; });
  var it = (kq.ds || []).filter(function (x) { return !x.ban_lo; });
  var chip = function (x) {
    var mau = x.ban_lo ? '#b3261e' : '#b45309';
    var nen = x.ban_lo ? '#fef2f2' : '#fffbeb';
    return '<div style="display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid ' +
      (x.ban_lo ? '#fee2e2' : '#fef3c7') + '">' +
      '<div style="flex:1;min-width:0;font-size:12.5px;color:#374151">' + h(String(x.ten).slice(0, 40)) + '</div>' +
      '<b style="font-size:12.5px;color:' + mau + ';white-space:nowrap">' +
      (x.ban_lo ? 'BÁN LỐ ' + money(-x.con) : 'còn ' + money(x.con) + '/' + money(x.san_xuat)) + '</b></div>';
  };
  o.innerHTML = '<div class="sec">Cảnh báo hàng mùa vụ</div>' +
    '<div class="card" data-go="KBM" style="cursor:pointer;background:' +
    (lo.length ? '#fef2f2' : '#fffbeb') + ';border:1.5px solid ' + (lo.length ? '#fecaca' : '#fde68a') + '">' +
    (lo.length ? '<div style="padding:9px 12px;font-size:12px;font-weight:800;color:#b3261e">' +
      money(lo.length) + ' mã đã bán lố, phải gọi khách ngay</div>' : '') +
    lo.slice(0, 5).map(chip).join('') +
    (it.length ? '<div style="padding:9px 12px;font-size:12px;font-weight:700;color:#b45309">' +
      money(it.length) + ' mã còn dưới ' + money(kq.nguong) + '% hạn mức</div>' : '') +
    it.slice(0, 5).map(chip).join('') +
    '<div style="padding:8px 12px;font-size:11px;color:#98a2b3">Bấm để mở bảng Kiểm bánh theo mùa</div></div>';
}

/* Doanh thu hom nay hien thang tren the "Bao cao tong hop" o trang chu, de
   mo app phat la thay so - anh Viet 12/08/2026. Chay SAU khi ve xong man,
   hong thi de nguyen dong chu cu chu khong lam vo trang chu. */
async function bcSoHomNay() {
  if (!nenCoQuyen('bao_cao')) return;
  var el = document.querySelector('[data-go="BCHUB"] .h2');
  var el2 = document.querySelector('[data-nhom="BC"] .gs');
  if (!el && !el2) return;
  try {
    var kq = await tcDocPhu('vagabond.bao_cao.danh_sach', { ky: 'ngay' });
    var chu = 'Hôm nay ' + money(kq.tong_doanh_thu) + ' đ · ' + money(kq.so_hoa_don) + ' hoá đơn';
    if (el) el.textContent = chu;
    if (el2) el2.textContent = money(kq.tong_doanh_thu) + ' đ hôm nay';
  } catch (e) {
    if (el) el.textContent = 'Doanh thu, nguồn đơn, thanh toán, hoá đơn điện tử';
  }
}

/* ---------- 5b. Nhom nghiep vu: o lon o trang chu, bam vao moi hien o nho ----------

Anh Viet dat ngay 03/08/2026: nghiep vu nhieu qua roi, trang chu cuon dai
khong nhin het. Gom thanh 8 o lon kieu iPOS, bam o lon moi ra danh sach o nho.

Cach lam co y: KHONG dung lai phan dem so cua scrHome. scrHome van dung so
lieu va van dung ham card() cu de dung tung dong; xong roi vgbGomNhom() moi
doc lai cac dong da dung duoc, xep vao nhom rong. Them nghiep vu moi chi can
khai vị trí ô trong danh_ba_o.py; máy ghép sinh VGB_NHOM.
*/
/* ---------- Phân hệ DANH MỤC (anh Việt 18/08/2026) ----------

Anh nói: "để đảm bảo mọi phân hệ hoạt động trơn tru mà không bị rác dữ liệu,
anh muốn quy hoạch lại toàn bộ dữ liệu nền tảng".

Không màn hình nào ở đây được viết tay. Cả 16 danh mục đi qua tầng khung
danh sách: khai báo cột và bộ lọc bên Python, giao diện tự hiện, và bộ lọc
chạy ở MÁY CHỦ. Điều cuối là bắt buộc chứ không phải cho đẹp - doctype
Customer của tiệm đang có 43.220 dòng, kéo hết về điện thoại là treo máy.

Ô nào người dùng không đủ quyền thì máy chủ không trả về trong danh bạ, nên
ô đó không hiện. Chặn thật nằm ở vagabond/danh_muc_nen.py. */
var VGB_DM = [
  { m: 'DMSP', ic: '🎂', ten: 'Danh mục sản phẩm', mo: 'Toàn bộ mặt hàng, lọc theo nhóm và đơn vị tính' },
  { m: 'DMNSP', ic: '🗂️', ten: 'Nhóm sản phẩm', mo: 'Cây nhóm hàng của tiệm' },
  { m: 'DMDVT', ic: '📏', ten: 'Đơn vị tính', mo: 'Kg, gram, cái, hộp...' },
  { m: 'DMQD', ic: '🔄', ten: 'Quy đổi đơn vị tính', mo: 'Một kg bằng bao nhiêu gram' },
  { m: 'DMKHO', ic: '🏬', ten: 'Kho hàng', mo: 'Cây kho, kho cha và kho chứa hàng' },
  { m: 'DMBOM', ic: '🧪', ten: 'Công thức định mức', mo: 'Một món ăn hết bao nhiêu nguyên liệu' },
  { m: 'DMNCC', ic: '🏭', ten: 'Nhà cung cấp', mo: 'Hồ sơ nhà cung cấp' },
  { m: 'DMNNCC', ic: '📁', ten: 'Nhóm nhà cung cấp', mo: 'Cây nhóm nhà cung cấp' },
  { m: 'DMGIA', ic: '💰', ten: 'Bảng giá mua vào', mo: 'Giá mua theo món và nhà cung cấp' },
  { m: 'DMKH', ic: '👥', ten: 'Danh mục khách hàng', mo: 'Lọc khách sỉ B2B và khách lẻ B2C' },
  { m: 'DMNKH', ic: '📁', ten: 'Nhóm khách hàng', mo: 'Cây nhóm khách hàng' },
  { m: 'DMPT', ic: '💳', ten: 'Phương thức thanh toán', mo: 'Tiền mặt, chuyển khoản, thẻ, ví' },
  { m: 'DMNH', ic: '🏦', ten: 'Danh mục ngân hàng', mo: '581 ngân hàng NAPAS, dùng chung với tệp MB Biz' },
  { m: 'DMTK', ic: '🧮', ten: 'Tài khoản kế toán', mo: 'Lọc sẵn nhóm hay dùng: tiền, công nợ, doanh thu' },
  { m: 'DMTHUE', ic: '🧾', ten: 'Thuế bán ra', mo: 'Mẫu thuế áp cho hoá đơn bán' },
  { m: 'DMTHUEM', ic: '🧾', ten: 'Thuế mua vào', mo: 'Mẫu thuế áp cho hoá đơn mua' }
];

/* ---------- Gom nhom trong tung phan he (anh Viet 03/10/2026) ----------

   Anh noi: *"ben trong tat ca cac nut phan he em cho nhom lai dum anh cac
   nut tinh nang sao cho phu hop"*. Man Ke toan co 15 o xep thanh mot cot
   dai, Cai dat co 23 o, nen tim mot viec phai cuon va doc het tu dau.

   `nhom` chi la cach XEP CHO, KHONG phai cach chan quyen. Quyen van nam o
   `keys` va o may chu: o nao nguoi nay khong duoc xem thi khong co trong
   VGB_HUB, nhom chua no tu rong va khong hien. Them o moi ma quen xep vao
   nhom thi o do roi xuong nhom "Khac" o cuoi man chu KHONG bien mat - ca
   kiem thu_gom_nhom_565.py chot dung cho nay.

   Thu tu nhom theo tan suat dung: viec hang ngay len tren.

   Doi chieu SAP S/4HANA: ho gom theo LOAI CHUNG TU chu khong gom theo ten
   man, nen Xuat kho o day tach "Xuat noi bo" (Stock Transfer, hang van
   trong nha) khoi "Xuat ra ngoai" (Goods Issue, hang roi tiem) dung nhu ho
   chia Goods Movement. */
var VGB_NHOM = TC_DU_PHONG.nhom;

var VGB_HUB = {};

/* ---------- O tim nghiep vu, o ghim, va phep chia nhom (v565) ----------

   Anh Viet 03/10/2026: *"them o 'Tim kiem nghiep vu' de go la ra nut de truy
   cap luon"* va *"them tinh nang duoc pin 5 o hay truy cap nhat cho tung user
   duoc dung (ke toan pin gi cua ke toan hay xai)"*.

   Bon ham duoi day la PHEP THUAN: khong doc DOM, khong goi mang, khong doc
   bien toan cuc nao ngoai tham so. Lam vay de kiem thu chay that duoc trong
   node ma khong can trinh duyet - bai hoc dieu 16 cua CLAUDE.md: do chuoi
   trong ma nguon khong phai la kiem thu. */

/* Bo dau tieng Viet de go "cong no" van ra "Cong no", "kiem ke" ra "Kiem ke".

   Phai bo ca chu d gach: normalize('NFD') khong tach duoc d thanh d + dau,
   nen "don" se khong khop "don" neu thieu dong replace cuoi. */
function vgbBoDau(s) {
  return String(s == null ? '' : s).toLowerCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\u0111/g, 'd');
}

/* Tim nghiep vu theo tu khoa. PHEP THUAN.

   Luat: MOI tu go vao deu phai khop o dau do (ten, ten phan he, hoac mo ta),
   nen go them tu la loc hep lai chu khong no ra. Khop trong TEN duoc diem cao
   hon khop trong mo ta, va khop tu dau ten duoc cao nhat - go "cong no" thi
   "Cong no phai thu" phai dung tren "Hoa don mua vao" (mo ta co chu "con no").

   Khi diem bang nhau thi giu DUNG thu tu danh ba dua vao, khong xep lai theo
   bang chu cai: thu tu danh ba la thu tu phan he tren trang chu, nguoi dung
   quen cai do. */
function vgbTimNghiepVu(tu, ds) {
  var t = vgbBoDau(tu).trim().replace(/\s+/g, ' ');
  if (t.length < 2) return [];
  var tus = t.split(' ');
  var ra = [];
  for (var i = 0; i < (ds || []).length; i++) {
    var x = ds[i];
    var ten = vgbBoDau(x.ten), mo = vgbBoDau(x.mo), ph = vgbBoDau(x.phanHe);
    var du = 1, diem = 0;
    for (var j = 0; j < tus.length; j++) {
      var w = tus[j];
      if (ten.indexOf(w) >= 0) diem += 10;
      else if (ph.indexOf(w) >= 0) diem += 4;
      else if (mo.indexOf(w) >= 0) diem += 2;
      else { du = 0; break; }
    }
    if (!du) continue;
    if (ten.indexOf(t) === 0) diem += 20;
    else if (ten.indexOf(t) > 0) diem += 8;
    ra.push({ k: x.k, ten: x.ten, mo: x.mo, phanHe: x.phanHe, diem: diem, tt: i });
  }
  ra.sort(function (a, b) { return b.diem - a.diem || a.tt - b.tt; });
  return ra;
}

/* Tran so o ghim. Dat MOT cho, ca ben Python (vagabond/ghim.py) cung dat
   mot cho, va ca kiem doi chieu hai con so phai bang nhau. */
var VGB_GHIM_TOI_DA = 5;

/* Hai o KHONG thuoc phan he nao: Viec can lam va So tay. Chung ve rieng tren
   trang chu, bam mot lan la vao thang.

   Vi sao phai khai thanh BANG (Codex bat R2-F4 tren PR #426): truoc day hai o
   nay viet tay thang vao chuoi HTML cua luoi, nen chung khong co trong VGB_HUB
   va o tim khong thay. Go "so tay" ra 0 ket qua, do la mot trong hai loi vao
   nguoi ta bam nhieu nhat. Khai mot cho roi ca luoi, o tim va o ghim cung doc
   tu day (CLAUDE.md dieu 18).

   `rieng: 1` de vong gom "o chua xep nhom nao" KHONG keo chung vao Cai dat,
   khong thi trang chu moc them mot o So tay thu hai. */
var VGB_O_RIENG = [
  { k: 'VCL', ic: '\ud83d\udccc', ten: 'Vi\u1ec7c c\u1ea7n l\u00e0m',
    mo: 'Danh s\u00e1ch phi\u1ebfu \u0111ang ch\u1edd b\u1ea1n x\u1eed l\u00fd' },
  { k: 'SOTAY', ic: '\ud83d\udcd8', ten: 'S\u1ed5 tay',
    mo: 'H\u01b0\u1edbng d\u1eabn d\u00f9ng app theo t\u1eebng vi\u1ec7c' }
];

/* Chuan hoa danh sach ghim: bo rong, bo trung, bo o khong con quyen xem,
   cat con toi da nam. PHEP THUAN, `co` la mot ham hoi "o nay co dung duoc
   khong" chu khong doc VGB_HUB thang, de kiem thu truyen vao gi cung duoc.

   Giu DUNG thu tu nguoi dung xep, khong xep lai: thu tu ghim la thu tu ho
   muon thay tren trang chu. */
function vgbChuanGhim(ds, co) {
  var ra = [], da = {};
  for (var i = 0; i < (ds || []).length; i++) {
    var k = ds[i];
    if (!k || typeof k !== 'string' || da[k]) continue;
    if (co && !co(k)) continue;
    da[k] = 1;
    ra.push(k);
    if (ra.length >= VGB_GHIM_TOI_DA) break;
  }
  return ra;
}

/* Chia cac o cua mot phan he thanh nhom de ve. PHEP THUAN.

   Hai viec quan trong hon ve ngoai cua no:

   1. O khai trong `nhom` ma khong co trong `keys` thi KHONG ve - khong duoc
      lam cho mot o lot vao man nay chi vi ai danh may sai mot khoa.
   2. O co trong `keys` ma chua xep vao nhom nao thi roi xuong nhom "Khac" o
      cuoi, KHONG bien mat. Day la cho de mat nut nhat: them nghiep vu moi
      la viec xay ra hang tuan, con nho sua bang nhom thi khong. */
function vgbChiaNhom(nh, co) {
  var coKey = {}, i, k;
  for (i = 0; i < nh.keys.length; i++) coKey[nh.keys[i]] = 1;
  var da = {}, ra = [], dsn = nh.nhom || [];
  for (i = 0; i < dsn.length; i++) {
    var g = dsn[i], ks = [];
    for (var j = 0; j < g.keys.length; j++) {
      k = g.keys[j];
      if (da[k] || !coKey[k]) continue;
      da[k] = 1;
      if (co(k)) ks.push(k);
    }
    if (ks.length) ra.push({ t: g.t, p: g.p || '', keys: ks });
  }
  var le = [];
  for (i = 0; i < nh.keys.length; i++) {
    k = nh.keys[i];
    if (da[k]) continue;
    da[k] = 1;
    if (co(k)) le.push(k);
  }
  if (le.length) ra.push({ t: ra.length ? 'Kh\u00e1c' : '', p: '', keys: le });
  return ra;
}

/* Danh ba phang moi nghiep vu dang dung duoc, de o tim doc mot cho.

   Ten phan he lay tu VGB_NHOM, cung mot nguon voi luoi o lon, nen khong co
   chuyen o tim noi "Cong no phai tra" thuoc Thu mua ma luoi lai xep cho khac.
   O nao thuoc hai phan he (Cong no phai tra o ca Thu mua va Ke toan) thi lay
   phan he DAU TIEN tim thay, va chi hien mot dong trong ket qua. */
function vgbDanhBaNghiepVu() {
  tcCuaQuyen();
  var ra = [], da = {};
  /* Hai o rieng dung dau danh ba: chung la loi vao dung nhieu nhat tren trang
     chu nen go ra phai thay ngay (Codex R2-F4). */
  for (var r = 0; r < VGB_O_RIENG.length; r++) {
    var rk = VGB_O_RIENG[r].k, ro = VGB_HUB[rk];
    if (!ro || da[rk]) continue;
    da[rk] = 1;
    ra.push({ k: rk, ten: ro.ten, mo: ro.mo || '', phanHe: 'Trang ch\u1ee7' });
  }
  for (var i = 0; i < VGB_NHOM.length; i++) {
    var nh = VGB_NHOM[i];
    for (var j = 0; j < nh.keys.length; j++) {
      var k = nh.keys[j];
      if (da[k]) continue;
      var o = VGB_HUB[k];
      if (!o || !o.ten) continue;
      da[k] = 1;
      ra.push({ k: k, ten: o.ten, mo: o.mo || '', phanHe: nh.ten });
    }
  }
  /* v914: ô đã gộp thành thẻ của ô bạn (VGB_CAP) không còn trong bảng nhóm
     nhưng vẫn tìm được, ghim được, ghi cùng phân hệ với ô bạn. */
  for (var c = 0; c < VGB_CAP.length; c++) {
    var ck = VGB_CAP[c][2], co = VGB_HUB[ck];
    if (da[ck] || !co || !co.ten) continue;
    var ban = ra.filter(function (x) { return x.k === VGB_CAP[c][0]; })[0];
    da[ck] = 1;
    ra.push({ k: ck, ten: co.ten, mo: co.mo || '', phanHe: ban ? ban.phanHe : 'B\u00e1n h\u00e0ng' });
  }
  return ra;
}

/* Doc ten, mo ta va bieu tuong tu doan HTML da dung san cua tung o.

   Vi sao doc lai tu HTML chu khong bat moi cho dung o phai khai them ten:
   cac o duoc dung o BON cho khac nhau (card() trong scrHome, vgbODong(),
   vong lap VGB_DM, va o Thanh toan noi bo gan co dieu kien). Bat bon cho khai
   them la bon cho se lech nhau. Doc lai tu ban da dung thi o tim thay dung
   cai chu nguoi dung dang nhin. */
function vgbDocNhanHub() {
  var tam = document.createElement('div');
  for (var k in VGB_HUB) {
    var o = VGB_HUB[k];
    /* v1143: từ v1113 tên ô lấy sẵn ở danh bạ quyền, nên chỉ có tên chưa phải là đã đọc: thiếu mô tả
       thì ô tìm không ra ô nào theo chữ mô tả (gõ "chat tư vấn" phải ra Madeleine). */
    if (!o || (o.ten !== undefined && o.mo !== undefined)) continue;
    tam.innerHTML = o.html;
    var e1 = tam.querySelector('.h1'), e2 = tam.querySelector('.h2'), ei = tam.querySelector('.hi');
    if (o.ten === undefined) o.ten = e1 ? (e1.textContent || '').trim() : '';
    o.mo = e2 ? (e2.textContent || '').trim() : '';
    o.ic = ei ? (ei.textContent || '').trim() : '';
  }
}

function vgbCss() {
  if (document.getElementById('vgbHubCss')) return;
  var st = document.createElement('style');
  st.id = 'vgbHubCss';
  st.textContent =
    '.gwrap{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:12px}' +
    '.gt{position:relative;background:#fff;border-radius:16px;padding:16px 14px 14px;' +
    'box-shadow:0 1px 3px rgba(16,24,40,.08);min-height:104px;display:flex;' +
    'flex-direction:column;justify-content:space-between;cursor:pointer;' +
    '-webkit-tap-highlight-color:transparent}' +
    '.gt:active{transform:scale(.98)}' +
    '.gt .gi{font-size:30px;line-height:1}' +
    '.gt .gn{font-size:17px;font-weight:700;color:#101828}' +
    '.gt .gs{font-size:12px;color:#98a2b3;margin-top:2px}' +
    '.gt .gb{position:absolute;top:12px;right:12px;background:#fee4e2;color:#d92d20;' +
    'font-size:13px;font-weight:700;border-radius:999px;padding:2px 9px}' +
    '.vxf{padding:12px}' +
    '.vxl{font-size:13px;color:#667085;margin:14px 2px 6px;font-weight:600}' +
    '.vxi,.vxs{width:100%;box-sizing:border-box;border:1px solid #d0d5dd;border-radius:10px;' +
    'padding:11px 12px;font-size:16px;background:#fff;color:#101828}' +
    '.vxb{width:100%;box-sizing:border-box;border:0;border-radius:12px;padding:14px;' +
    'font-size:16px;font-weight:700;background:#101828;color:#fff;margin-top:16px}' +
    '.vxb.o{background:#fff;color:#101828;border:1px solid #d0d5dd;margin-top:8px}' +
    '.vxb.r{background:#d92d20;color:#fff}' +
    '.vxb[disabled]{opacity:.45}' +
    /* KHUNG NHAP KIEU THE (anh Viet 27/08/2026: *"visual dang bi xau...
       nhin no bi tho so"*).

       Man Lap phieu xuat huy truoc day la mot cot nhan xam va o nhap tran,
       khong co the, khong co vien, khong co biểu tuong - nhin nhu mot to
       khai chua lam xong, trong khi moi man khac trong app deu la the trang
       bo goc co do do. Chenh lech do lam nguoi dung tuong man nay chua
       xong, va hoi lai.

       Cac lop duoi day dung chung cho MOI man co bieu mau, khong rieng
       xuat huy - dat ten `vf` (vagabond form) chu khong dat ten theo mot
       man cu the. */
    '.vf{background:#fff;border-radius:14px;padding:2px 14px 14px;margin-bottom:12px;' +
    'box-shadow:0 1px 2px rgba(16,24,40,.06)}' +
    '.vf .vfh{display:flex;align-items:center;gap:9px;padding:13px 0 3px}' +
    '.vf .vfh .ic{font-size:17px;line-height:1;flex:none}' +
    '.vf .vfh b{font-size:14px;color:#101828;font-weight:700;flex:1}' +
    '.vf .vfh .bat{font-size:11px;font-weight:700;color:#b42318;background:#fef3f2;' +
    'border-radius:999px;padding:2px 8px;flex:none}' +
    '.vf .vfm{font-size:12px;color:#667085;line-height:1.5;margin:0 0 8px}' +
    /* O chon: bo mui ten mac dinh cua trinh duyet roi tu ve mot cai, de ba
       he dieu hanh nhin giong nhau. */
    '.vfs{width:100%;box-sizing:border-box;border:1.5px solid #d0d5dd;border-radius:11px;' +
    'padding:13px 40px 13px 13px;font-size:16px;background:#fff;color:#101828;' +
    'appearance:none;-webkit-appearance:none;cursor:pointer;' +
    "background-image:url(\"data:image/svg+xml;charset=utf-8,%3Csvg xmlns='http://www.w3.org/2000/svg' width='20' height='20' fill='none' stroke='%23667085' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 8l4 4 4-4'/%3E%3C/svg%3E\");" +
    'background-repeat:no-repeat;background-position:right 12px center}' +
    '.vfi{width:100%;box-sizing:border-box;border:1.5px solid #d0d5dd;border-radius:11px;' +
    'padding:13px;font-size:16px;background:#fff;color:#101828}' +
    '.vfs:focus,.vfi:focus{outline:0;border-color:#50DBF2;box-shadow:0 0 0 3px rgba(80,219,242,.25)}' +
    '.vfs.thieu,.vfi.thieu{border-color:#fda29b;background:#fffbfa}' +
    /* O tai anh: giau input that di, ve mot vung bam de nhin ra la cho tai
       anh. Input that van nam do va van bam duoc, chi la trong suot. */
    '.vfa{display:block;position:relative;border:1.5px dashed #d0d5dd;border-radius:11px;background:#fcfcfd;' +
    'padding:16px 13px;text-align:center;cursor:pointer}' +
    '.vfa.thieu{border-color:#fda29b;background:#fffbfa}' +
    '.vfa.xong{border-style:solid;border-color:#a6f4c5;background:#f6fef9}' +
    '.vfa input[type=file]{position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer}' +
    '.vfa .i{font-size:24px;line-height:1}' +
    '.vfa .t{font-size:14px;font-weight:600;color:#344054;margin-top:5px}' +
    '.vfa .p{font-size:12px;color:#667085;margin-top:2px}' +
    '.vfa.xong .t{color:#027a48}' +
    '.vfanh{max-width:100%;border-radius:9px;margin-top:9px;display:block}' +
    '.vxr{display:flex;align-items:center;gap:10px;background:#fff;border-radius:12px;' +
    'padding:10px 12px;margin-bottom:8px;box-shadow:0 1px 2px rgba(16,24,40,.06)}' +
    '.vxr .t{flex:1;min-width:0}' +
    '.vxr .t b{display:block;font-size:15px;color:#101828;font-weight:600;' +
    'white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '.vxr .t i{font-style:normal;font-size:12px;color:#98a2b3}' +
    '.vxq{width:78px;text-align:right;border:1px solid #d0d5dd;border-radius:8px;' +
    'padding:8px;font-size:15px}' +
    '.vxx{border:0;background:transparent;color:#d92d20;font-size:20px;padding:0 4px}' +
    '.vxtag{display:inline-block;font-size:12px;font-weight:600;border-radius:999px;' +
    'padding:2px 9px}' +
    '.vxtag.c{background:#fef0c7;color:#b54708}' +
    '.vxtag.d{background:#d1fadf;color:#027a48}' +
    '.vxtag.x{background:#fee4e2;color:#912018}' +
    '.vxtag.c2{background:#eceff2;color:#5c6670}' +
    '.vtb{display:flex;gap:8px;padding:12px 12px 2px;overflow-x:auto}' +
    '.vt{flex:0 0 auto;padding:8px 14px;border-radius:20px;background:#fff;border:1px solid #dfe4ea;font-size:14px;font-weight:600;color:#5c6670;cursor:pointer;-webkit-tap-highlight-color:transparent}' +
    '.vt.on{background:#101828;color:#fff;border-color:#101828}' +
    '.vt b{font-weight:700;margin-left:4px}' +
    '.vxg{display:grid;grid-template-columns:1fr 1fr;gap:10px}' +
    '.vxgi{background:#fff;border-radius:12px;padding:10px;box-shadow:0 1px 2px rgba(16,24,40,.06);cursor:pointer}' +
    '.vxgi:active{transform:scale(.97)}' +
    '.vxga{width:100%;height:84px;object-fit:cover;border-radius:8px;display:block}' +
    '.vxga.t{display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:700;color:#475467}' +
    '.vxgn{font-size:13.5px;font-weight:600;color:#101828;margin-top:6px;line-height:1.3;max-height:36px;overflow:hidden}' +
    '.vxgm{font-size:11px;color:#98a2b3;margin-top:2px}' +
    '.vxgt{font-size:12px;font-weight:700;color:#027a48;margin-top:3px}' +
    '.vxgt.r{color:#d92d20}' +
    /* O tim nghiep vu va o ghim (v565). */
    '.vgbtimw{padding:12px 12px 0}' +
    '.vgbtim{width:100%;box-sizing:border-box;border:1.5px solid #bfe9f6;border-radius:14px;' +
    'padding:13px 14px;font-size:16px;background:#fff;color:#101828;' +
    '-webkit-appearance:none;appearance:none}' +
    '.vgbtim:focus{outline:0;border-color:#50DBF2;box-shadow:0 0 0 3px rgba(80,219,242,.25)}' +
    '.vgbkq{padding:10px 12px 0}' +
    '.vgbkq .hub{background:#fff;border-radius:12px;margin-bottom:8px}' +
    '.vgbtrong{padding:18px 4px;font-size:14px;color:#98a2b3;text-align:center}' +
    /* Nut ghim trong ket qua tim: vung bam rong 40px de ngon tay khong
       cham vao dong ben canh roi mo nham man. */
    /* Vung bam 44 diem, dung AGENTS.md dieu 13 ("nut, chip, dong cao it nhat
       44 diem"). Ban dau dat 40 va Codex bat tren PR #426.

       `display:inline-flex` o day la lop PHONG THU, khong phai lop duy nhat.

       DINH CHINH mot con so em bao sai o vong truoc: em tung bao nut nay do
       that chi 21x19. So do lay tren trang thu CHUA nap CSS nen cua app, nen
       luc do `.hub` khong co `display:flex` va cai span bi tinh la inline
       that. Tren app that, `.hub{display:flex}` lam no thanh flex item va
       trinh duyet tu blockify, nen no van du 44x44 ngay ca khi bo dong nay -
       da do lai de chung minh. Giu dong nay de o nay khong phai dua vao viec
       cha no tinh co la mot flex container.

       Bai hoc that nam o cho khac va van dung: phep do nao chay tren mot
       trang thieu CSS thi no do mot thu khong co that. */
    '.vgbgb{flex:none;display:inline-flex;align-items:center;justify-content:center;' +
    'width:44px;height:44px;text-align:center;' +
    'border-radius:999px;background:#f2f4f7;font-size:17px;opacity:.45;cursor:pointer}' +
    '.vgbgb.on{background:#e4f6fc;opacity:1}' +
    '.vgbghim{background:#fff;border-radius:16px;margin:12px 12px 0;padding:12px 12px 14px;' +
    'box-shadow:0 1px 3px rgba(16,24,40,.08)}' +
    '.vgbgh{display:flex;align-items:center;gap:8px;margin-bottom:10px}' +
    '.vgbgh b{flex:1;font-size:15px;color:#101828}' +
    /* Nut "Sua ghim" / "Xong" cung phai du 44 diem (AGENTS.md dieu 13).
       Codex bat R3-F2 tren PR #429: do that ra 82x28 va 56x28. Lan truoc em
       chi do nut ghim va dau X nen khong thay no - phep do nao bo sot mot nut
       thi no khong chung minh duoc gi ve nut do. Da them ca hai vao
       do_vung_bam_566.js. */
    '.vgbgs{flex:none;display:inline-flex;align-items:center;justify-content:center;' +
    'min-height:44px;font-size:13px;font-weight:700;color:#667085;background:#f2f4f7;' +
    'border-radius:9px;padding:6px 13px;cursor:pointer}' +
    '.vgbgl{display:flex;gap:8px;overflow-x:auto;-webkit-overflow-scrolling:touch}' +
    '.vgbgo{position:relative;flex:0 0 auto;width:88px;background:#f9fafb;border:1px solid #eef0f4;' +
    'border-radius:13px;padding:11px 6px 9px;text-align:center;cursor:pointer}' +
    '.vgbgo:active{transform:scale(.97)}' +
    '.vgbgi{font-size:24px;line-height:1}' +
    /* O "+ Them" cuoi dai ghim va dai moi ghim khi chua ghim gi (v571). */
    '.vgbgthem{flex:0 0 auto;width:88px;min-height:72px;border:1.5px dashed #c7d0dd;' +
    'border-radius:13px;padding:11px 6px 9px;text-align:center;cursor:pointer;color:#667085}' +
    '.vgbgtrong{cursor:pointer}.vgbgtrong .vgbgh{margin-bottom:4px}' +
    '.vgbgthemn{color:#0f766e;background:#e6f6f4}' +
    '.vgbgm{font-size:13px;line-height:1.5;color:#667085}' +
    /* 13 diem la san AGENTS.md dieu 13 ("chu toi thieu 13 diem"); ban dau
       dat 11.5 cho gon o. Hai dong van vua trong o rong 88. */
    '.vgbgn{font-size:13px;font-weight:600;color:#344054;margin-top:6px;line-height:1.25;' +
    'max-height:34px;overflow:hidden}' +
    /* Dau X ve nho cho khoi che mat o, nhung VUNG BAM phai du 44 diem
       (AGENTS.md dieu 13). Noi rong bang mot lop phu trong suot: bam vao lop
       do la trinh duyet tinh nhu bam vao chinh dau X, nen closest() van tim
       ra data-ghim.

       Dau X nam HAN TRONG o chu khong treo ra ngoai mep. Ly do do duoc tren
       Chromium: dai o ghim cuon ngang (`overflow-x:auto`), ma trinh duyet
       bien luon truc doc thanh `overflow-y:auto`, nen phan tran ra ngoai mep
       o bi CAT. Khai 44x44 nhung vung bam do duoc chi 44 ngang va 29 doc.
       Dat top/right 10px thi lop phu trai tu 0 toi 44 trong long o (o rong
       102, cao 86), khong cham mep nao nen khong bi cat. */
    '.vgbgx{position:absolute;top:10px;right:10px;width:24px;height:24px;line-height:24px;' +
    'text-align:center;' +
    'border-radius:999px;background:#d92d20;color:#fff;font-size:13px;font-weight:700;z-index:2}' +
    '.vgbgx::after{content:"";position:absolute;top:-10px;left:-10px;width:44px;height:44px}' +
    /* Ghi chu nho canh ten nhom trong man phan he, kieu "lam hang ngay". */
    '.sec i{font-style:normal;font-weight:600;color:#c3c8d4;text-transform:none;' +
    'letter-spacing:0;margin-left:7px}' +
    '.gt.vcl{grid-column:1/-1;min-height:0;flex-direction:row;align-items:center;justify-content:flex-start;gap:12px;padding-right:56px}' +
    '.gt.vcl .gi{font-size:26px}' +
    '.rcvths{display:flex;gap:10px;padding:0 12px 8px;flex-wrap:wrap}' +
    '.rcvth{width:110px;text-decoration:none;color:#475467;font-size:12px;text-align:center}' +
    '.rcvthi{width:110px;height:110px;object-fit:cover;border-radius:10px;border:1px solid #e4e7ec;display:block;background:#fff}' +
    '.rcvthf{width:110px;height:110px;display:flex;align-items:center;justify-content:center;font-size:40px;background:#fff;border:1px solid #e4e7ec;border-radius:10px}' +
    '.rcvth span{display:block;margin-top:4px}';
  document.head.appendChild(st);
}

/* Số ô người này có trong phân hệ. Phân hệ khai `an_khi_chi_co` mà người này
   chỉ có đúng các ô đó thì trả 0: ô ấy đã nằm ở phân hệ khác (danh_ba_o.py). */
function vgbSoO(nh) {
  var co = nh.keys.filter(function (k) { return !!VGB_HUB[k]; });
  var chung = nh.an_khi_chi_co || [];
  return co.some(function (k) { return chung.indexOf(k) < 0; }) ? co.length : 0;
}

function vgbSoNhom(nh) {
  var t = 0;
  for (var i = 0; i < nh.keys.length; i++) {
    var o = VGB_HUB[nh.keys[i]];
    if (o && o.cnt) t += o.cnt;
  }
  return t;
}

/* Bản chụp các dòng đọc được từ scrHome ở lượt gom ĐẦU TIÊN.

   Vì sao phải giữ: hàm này đọc các dòng [data-go] rồi GHI ĐÈ body bằng lưới
   ô lớn. Nên từ lượt gom thứ hai trở đi, [data-go] không còn dòng nào và
   lưới sẽ trống trơn. Bắt được lúc dựng phân hệ Danh mục 18/08/2026, khi
   danh bạ máy chủ về muộn và cần gom lại lượt hai. */
var VGB_DONG_GOC = null;

/* PR B: số đếm ở nền về sau khi trang chủ đã vẽ. Chỉ thay con số: cập nhật
   bản chụp dòng gốc và VGB_HUB (màn phân hệ mở sau sẽ đọc), rồi sửa huy hiệu
   trên từng ô lớn đang hiện. Không vẽ lại lưới, nên ô tìm, ô ghim và các dòng
   chữ máy đã điền sau (doanh thu hôm nay) giữ nguyên. */
function vgbCapNhatSo(html) {
  var body = document.getElementById('vgbBody');
  if (!body || !VGB_DONG_GOC) return;
  var tam = document.createElement('div');
  tam.innerHTML = html;
  var rows = tam.querySelectorAll('[data-go]');
  for (var i = 0; i < rows.length; i++) {
    var el = rows[i], go = el.dataset.go;
    var b = el.querySelector('.bdg');
    var n = b ? parseInt((b.textContent || '').replace(/\D/g, ''), 10) || 0 : 0;
    var cu = VGB_DONG_GOC[go];
    /* So cả dòng chứ không chỉ con số: tổng giữ nguyên mà dòng cảnh báo trong ô
       đổi (phiếu treo quá lâu, đơn tặng quá hạn) vẫn phải tới màn phân hệ
       (Codex #608). */
    if (cu && cu.cnt === n && cu.html === el.outerHTML) continue;
    VGB_DONG_GOC[go] = { html: el.outerHTML, cnt: n };
    if (VGB_HUB[go]) { VGB_HUB[go].cnt = n; VGB_HUB[go].html = el.outerHTML; }
  }
  var oLon = {};
  var dsO = body.querySelectorAll('[data-nhom]');
  for (var q = 0; q < dsO.length; q++) {
    if (dsO[q].classList.contains('gt')) oLon[dsO[q].getAttribute('data-nhom')] = dsO[q];
  }
  for (var j = 0; j < VGB_NHOM.length; j++) {
    var nh = VGB_NHOM[j];
    var o = oLon[nh.k];
    if (!o) continue;
    var so = vgbSoNhom(nh);
    var gb = o.querySelector('.gb');
    if (so) {
      if (!gb) { gb = document.createElement('span'); gb.className = 'gb'; o.insertBefore(gb, o.firstChild); }
      if (gb.textContent !== String(so)) gb.textContent = String(so);
    } else if (gb) gb.parentNode.removeChild(gb);
  }
}

/* Logo theo dịp: máy chủ chèn meta vgb-dip khi đang trong dịp (vagabond/logo_dip.py). */
function pwaHinhDip() {
  try {
    var m = document.querySelector('meta[name="vgb-dip"]');
    var ma = (m && m.getAttribute('content')) || '';
    if (!/^[a-z0-9-]+$/.test(ma)) return '';
    return '<img src="/assets/vagabond/pwa/dip/' + ma + '/dau.png" alt="' + h(m.getAttribute('data-ten') || '') +
      '" width="48" height="48" style="flex:none;width:48px;height:48px;object-fit:contain" onerror="this.remove()">';
  } catch (e) { return ''; }
}

function vgbGomNhom() {
  tcCuaQuyen();
  vgbCss();
  VGB_HUB = {};
  var body = document.getElementById('vgbBody');
  if (!body) return;
  /* Trang chu chia hai tang: o tim nam ngoai, phan thay doi nam trong #vgbDuoi.

     Vi sao phai tach (Codex bat R2-F3 tren PR #426): danh ba quyen ve muon thi
     ham nay chay lan hai va ghi de ca body, keo theo o nhap. Do duoc: dang go
     "cong no" ra 3 ket qua, danh ba ve xong thi o trong va 0 ket qua - mat
     nguyen thao tac dang lam. Tach ra thi luot sau khong dung toi o nhap, nen
     khong mat chu, khong mat con tro, khong tat ban phim.

     CHI doc dong nguon khi trang chu CHUA duoc gom lan nao.
     Codex bat tren PR #426: tu v565 trang chu con co o ghim va ket qua tim,
     ca hai deu mang [data-go]. Luot gom thu hai (vgbNapKhungCo ve muon) doc
     phai chung va nhan nham lam dong goc, VGB_DONG_GOC tu 23 o con 1 o va
     gan het phan he bien mat. Do duoc tren DOM gia dung mot o ghim: 23 -> 1.
     Co .gwrap nghia la lan gom truoc da ghi de body bang luoi, nen moi
     [data-go] dang co deu la do minh sinh ra, khong phai nguon. */
  var daGom = !!document.getElementById('vgbDuoi');
  var rows = daGom ? [] : body.querySelectorAll('[data-go]');
  if (rows.length) {
    VGB_DONG_GOC = {};
    for (var i = 0; i < rows.length; i++) {
      var el = rows[i];
      var b = el.querySelector('.bdg');
      var n = b ? parseInt((b.textContent || '').replace(/\D/g, ''), 10) : 0;
      VGB_DONG_GOC[el.dataset.go] = { html: el.outerHTML, cnt: n || 0 };
    }
  } else if (!VGB_DONG_GOC) {
    /* Chưa gom lần nào mà cũng không đọc được dòng nào: không có gì để vẽ,
       và vẽ đè một lưới trống lên màn đang có là làm hỏng màn. */
    return;
  }
  for (var gk in VGB_DONG_GOC) if (tcCo(gk)) VGB_HUB[gk] = VGB_DONG_GOC[gk];

  /* Hai o nho cua Xuat kho - dung o day de khong phai dong vao scrHome. */
  VGB_HUB.XKH = {
    cnt: 0,
    html: vgbODong('XKH', '🗑️', 'Xuất huỷ', 'Hàng hỏng, hết hạn, không đạt')
  };
  VGB_HUB.XKD = {
    cnt: 0,
    html: vgbODong('XKD', '🔁', 'Xuất điều chuyển nội bộ', 'Chuyển hàng sang kho khác')
  };
  /* Ba ô còn lại của phân hệ Xuất kho (anh Việt chốt 02/09/2026).

     Trước hôm nay phân hệ chỉ có Xuất huỷ và Điều chuyển, nên bánh cho
     Marketing chụp ảnh phải đi đường Xuất huỷ, và hàng trả nhà cung cấp
     thì không có đường nào cả. Ba ô này để mỗi việc thật đi đúng một
     đường, thay vì mượn tạm cái nút gần giống nhất. */
  VGB_HUB.XKNB = {
    cnt: 0,
    html: vgbODong('XKNB', '🏷️', 'Xuất dùng nội bộ', 'Chụp ảnh, mẫu thử, mời khách, ăn ca')
  };
  /* Chot kho diem ban (anh Viet 16/09/2026). Do tren site that hom do:
     trong mot thang, hang ra khoi hai kho diem ban chi co 18 dong va ca 18
     deu la dieu chuyen. Bao bi, cong cu dung cu, nguyen lieu deu khong co
     duong ra, nen khoang 320 trieu treo lai trong ton kho. */
  VGB_HUB.XKPV = {
    cnt: 0,
    html: vgbODong('XKPV', '🧾', 'Xuất kho phục vụ bán hàng', 'Chốt bao bì, dụng cụ, nguyên liệu đã dùng')
  };
  VGB_HUB.XKTRA = {
    cnt: 0,
    html: vgbODong('XKTRA', '↩️', 'Xuất trả nhà cung cấp', 'Hàng lỗi trả về, giảm luôn công nợ')
  };
  /* Loi tat sang danh sach Thanh toan noi bo ngay trong phan he Ke toan
     (anh Viet 17/09/2026). O 'Thanh toan noi bo' van nam o Dat hang cho
     nguoi lap phieu; ke toan duyet va chi thi mo tu day cho gan tay, khong
     phai vong sang phan he khac. Cung mot man scrTTNB, chi them cua vao.
     Codex bat tren PR #345: gan o nay vo dieu kien la nhom Ke toan hien
     ca voi thu ngan (scrHome co y giau nhom do bang coQuyenKeToan), nen
     chi gan khi dung nguoi. */
  if (tcCo('DSTTNB')) {
    VGB_HUB.DSTTNB = {
      cnt: 0,
      html: vgbODong('DSTTNB', '🧾', 'Danh sách thanh toán nội bộ', 'Mọi phiếu ứng tiền và đề nghị chi, lọc theo trạng thái')
    };
  }
  /* Phân hệ Danh mục. VGB_KHUNG_CO là danh bạ máy chủ trả về, chỉ gồm các
     màn tài khoản này đủ quyền xem. Ô nào không có trong đó thì không dựng,
     nên người không đủ quyền không nhìn thấy ô. */
  for (var dmi = 0; dmi < VGB_DM.length; dmi++) {
    var dmx = VGB_DM[dmi];
    if (!tcCo('DM:' + dmx.m)) continue;
    VGB_HUB['DM:' + dmx.m] = {
      cnt: 0,
      html: vgbODong('DM:' + dmx.m, dmx.ic, dmx.ten, dmx.mo)
    };
  }

  /* Ô cho bộ phận Bếp (anh Việt 18/08/2026: "các bạn nhân sự Bếp đang bị
     nghẽn ở khâu nhận hàng"). Không khoá theo vai: ai có khai Kho phụ trách
     thì thấy hàng về kho mình, ai chưa khai thì màn tự nói phải làm gì. */
  /* v732 (anh Việt 07/12/2026): mọi tài khoản gửi đề xuất món mới, không khoá
     theo vai. Ô nằm ở Sản xuất mục Công thức (v1095 bỏ khỏi phân hệ Marketing vì ô
     này ai cũng thấy): người ra món ở bộ phận nào cũng thấy. v914 bỏ khỏi Bán hàng
     vì Sản xuất ai cũng vào được. */
  /* v1343 (anh Việt 01/01/2027): hai ô riêng của phân hệ R&D, các ô còn lại dùng chung với Đặt hàng, Sản xuất. */
  VGB_HUB.MTHU = { cnt: 0, html: vgbODong('MTHU', '🧪', 'Món đang thử', 'Các lần thử đọc từ giấy, in tờ thử lần sau, tờ chờ xem lại') };
  VGB_HUB.HTHU = { cnt: 0, html: vgbODong('HTHU', '🥣', 'Hàng dùng thử', 'Phiếu xuất kho cho món thử, chờ quản lý kho ghi sổ') };
  VGB_HUB.DXMON = {
    cnt: 0,
    html: vgbODong('DXMON', '🆕', 'Đề xuất món mới', 'Gửi Kế toán tên món, nhóm, giá, ảnh; Kế toán duyệt là hệ thống cấp mã')
  };
  /* v838 (anh Việt chọn hướng B 16/12/2026): sổ tủ đông, tủ mát, máy lạnh của Kho. Không khoá
     theo vai: ai cũng mở được để Báo hỏng; khai máy, ghi vệ sinh máy chủ kiểm vai (bao_tri.py). */
  VGB_HUB.TBI = {
    cnt: 0,
    html: vgbODong('TBI', '🧊', 'Thiết bị và bảo trì', 'Tủ, lò, máy bếp, dụng cụ: hạn vệ sinh, báo hỏng, chi phí sửa')
  };
  /* (anh Việt 17/12/2026) Báo máy hỏng ngay trong Kiểm kê: ai cũng thấy, chọn máy rồi báo, không cần tem QR. */
  VGB_HUB.BMH = {
    cnt: 0,
    html: vgbODong('BMH', '🚨', 'Báo máy hỏng', 'Chọn máy bị hỏng, Kho và bộ phận dùng máy nhận tin ngay')
  };
  VGB_HUB.NHANDC = {
    cnt: 0,
    html: vgbODong('NHANDC', '📦', 'Hàng chuyển về kho tôi', 'Kho khác vừa chuyển gì sang bộ phận mình')
  };

  /* Hai o rieng vao VGB_HUB de o tim va o ghim thay chung. Danh dau `rieng`
     de vong gom ben duoi khong keo chung vao phan he Cai dat. */
  for (var ri = 0; ri < VGB_O_RIENG.length; ri++) {
    var rx = VGB_O_RIENG[ri];
    VGB_HUB[rx.k] = {
      cnt: 0, rieng: 1, ten: rx.ten, mo: rx.mo, ic: rx.ic,
      html: vgbODong(rx.k, rx.ic, rx.ten, rx.mo)
    };
  }
  /* v890 Vagabond Atelier (#825): app cá nhân đã biết cũng vào VGB_HUB để ô ghim "AT:..." vẽ được. */
  if (typeof vgbAtlHub === 'function') vgbAtlHub();

  Object.keys(VGB_HUB).forEach(function (k) {
    if (!tcCo(k)) delete VGB_HUB[k];
    else if (TC_DU_PHONG.ten[k]) VGB_HUB[k].ten = TC_DU_PHONG.ten[k];
  });
  vgbGomKhac(VGB_HUB, VGB_NHOM);

  /* O "Viec can lam" PHAI deo con so, y het moi o khac.

     Anh Viet 27/08/2026: ke toan gui ba ho so thanh toan len cho giam doc
     duyet, tren app cua anh "chang co gi de duyet ca". Ba ho so nam dung
     buoc, quyen dung, may chu tra ve du. Nhung o nay la o DUY NHAT tren
     trang chu khong co con so, nen nhin vao tuong la khong co viec, va
     nguoi ta di sang man "Duyet phieu chi" - man do doc mot loai chung tu
     khac han nen no rong that.

     Con so lay tu may chu, GOM SAU khi ve xong luoi, de trang chu khong
     phai cho. Chua ve xong thi o van bam duoc nhu cu. */
  /* Doc ten tung o NGAY TRUOC khi ve: o tim doc danh ba tu day, va danh ba
     phai co du moi o ma nguoi nay dung duoc, ke ca cac o may chu vua tra
     quyen o luot gom thu hai. */
  vgbDocNhanHub();

  var g = tcBaoQuyen() + '<div id="vgbKQ" class="vgbkq" style="display:none"></div>' +
    '<div id="vgbGhimW"></div>' +
    '<div class="gwrap">' +
    /* v822: ô Hôm nay của giám đốc đứng trên Việc cần làm, chỉ Giám đốc và AP Giám đốc thấy. */
    (tcCo('HNGD') ? '<div class="gt vcl" data-nhom="HNGD">' +
      '<div class="gi">\ud83e\udded</div>' +
      '<div><div class="gn">H\u00f4m nay c\u1ee7a gi\u00e1m \u0111\u1ed1c</div>' +
      '<div class="gs">Vi\u1ec7c ch\u1edd anh quy\u1ebft, b\u1ed9 ph\u1eadn n\u00e0o \u0111ang v\u01b0\u1edbng, chi ph\u00ed AI</div></div></div>' : '') +
    '<div class="gt vcl" data-nhom="VCL">' +
    '<span class="gb" id="vgbSoVCL" style="display:none"></span>' +
    '<div class="gi">' + VGB_O_RIENG[0].ic + '</div>' +
    '<div><div class="gn">' + h(VGB_O_RIENG[0].ten) + '</div>' +
    '<div class="gs">' + h(VGB_O_RIENG[0].mo) + '</div></div></div>' +
    /* v900 ô App (anh Việt chọn 18/12): một ô cho mọi app Vagabond Atelier, đứng dưới Việc cần làm. */
    (typeof atlOAppHtml === 'function' ? atlOAppHtml() : '');
  for (var j = 0; j < VGB_NHOM.length; j++) {
    var nh = VGB_NHOM[j];
    var co = vgbSoO(nh);
    if (!co) continue;
    var so = vgbSoNhom(nh);
    g +=
      '<div class="gt" data-nhom="' + nh.k + '">' +
      (so ? '<span class="gb">' + so + '</span>' : '') +
      '<div class="gi">' + nh.icon + '</div>' +
      '<div><div class="gn">' + h(nh.ten) + '</div>' +
      '<div class="gs">' + co + ' nghiệp vụ</div></div></div>';
  }
  /* O So tay (v554, anh Viet 02/10/2026: "lam nut so tay trong app"). Dung
     rieng nhu o Viec can lam, KHONG thuoc phan he nao, de ai mo app cung
     thay va bam mot lan la vao thang, khong qua man phan he trung gian. */
  g += '<div class="gt" data-nhom="SOTAY">' +
    '<div class="gi">' + VGB_O_RIENG[1].ic + '</div>' +
    '<div><div class="gn">' + h(VGB_O_RIENG[1].ten) + '</div>' +
    '<div class="gs">' + h(VGB_O_RIENG[1].mo) + '</div></div></div>';
  g += '</div>';
  if (daGom) {
    /* Chi thay phan duoi. O nhap va moi thu dinh toi no giu nguyen. */
    document.getElementById('vgbDuoi').innerHTML = g;
  } else {
    var dip = pwaHinhDip();
    body.innerHTML = '<div class="vgbtimw"' + (dip ? ' style="display:flex;align-items:center;gap:10px"' : '') + '>' + dip +
      '<input id="vgbTim" class="vgbtim" type="search" autocomplete="off" ' +
      'placeholder="T\u00ecm nghi\u1ec7p v\u1ee5: c\u00f4ng n\u1ee3, ki\u1ec3m k\u00ea, ph\u00ed app...">' +
      '</div><div id="vgbDuoi">' + g + '</div>';
    var oTim = document.getElementById('vgbTim');
    if (oTim) {
      oTim.oninput = function () { vgbVeTim(oTim.value); };
      /* Ban su kien 'search' la luc nguoi dung bam dau X trong o type=search.
         Khong nghe cai nay thi bam X xoa chu ma ket qua cu van dinh tren man. */
      oTim.onsearch = function () { vgbVeTim(oTim.value); };
    }
  }
  vgbVeGhim();
  /* Dang go do thi ve lai ket qua theo danh ba MOI, chu khong de ket qua cu
     nam do. Khong dung toi o nhap.

     CO MOT LOP THU HAI lam cung viec nay: vgbNapGhim goi vgbVeLaiGhim, ma ham
     do cung ve lai ket qua tim. Dot bien chi go mot trong hai thi bo kiem van
     xanh (CLAUDE.md dieu 17c), go het ca hai thi do. Giu ca hai la co y:
     duong trong vgbNapGhim chay sau mot nhip (bat dong bo), nen co mot
     khoanh khac ket qua trong neu chi dua vao no. */
  var oDangGo = document.getElementById('vgbTim');
  if (oDangGo && oDangGo.value) vgbVeTim(oDangGo.value);
  body.onclick = function (e) {
    /* Nut ghim va bo ghim phai doc TRUOC data-go: o ghim nam trong mot the
       co data-go, bam vao dau X ma doc data-go truoc thi no mo man thay vi
       bo ghim. */
    var gh = e.target.closest('[data-ghim]');
    if (gh) return vgbBatGhim(gh.dataset.ghim);
    var sg = e.target.closest('[data-suaghim]');
    if (sg) { VGB_SUA_GHIM = !VGB_SUA_GHIM; return vgbVeGhim(); }
    if (e.target.closest('[data-themghim]')) return vgbChonGhim();
    var r = e.target.closest('[data-go]');
    if (r) return vgbGo(r.dataset.go);
    var t = e.target.closest('[data-nhom]');
    if (!t) return;
    var nh = null;
    for (var i = 0; i < VGB_NHOM.length; i++) if (VGB_NHOM[i].k === t.dataset.nhom) nh = VGB_NHOM[i];
    /* Di qua vgbGo chu khong go() thang: vgbGo la CUA DUY NHAT dat dia
       chi. Bo qua cua nay dung mot lan la o lon mat dia chi, va do dung la
       loi anh Viet bao ngay 24/08 voi phan he Ke toan. */
    if (t.dataset.nhom === 'VCL') return vgbGo('VCL');
    if (t.dataset.nhom === 'HNGD') return vgbGo('HNGD');
    if (t.dataset.nhom === 'SOTAY') return vgbGo('SOTAY');
    if (t.dataset.nhom === 'ATAPP') return vgbGo('ATAPP');
    if (nh) vgbGo('PH:' + nh.k);
  };
  vgbDemVCL();
  /* Don ghim NGAY SAU khi doc xong: danh ba quyen vua ve co the da bo mot vai
     o ma nguoi ta tung ghim. */
  var thuQuyen = document.getElementById('tcThuQuyen');
  if (thuQuyen) thuQuyen.onclick = function () { return tcThuLaiQuyen(false); };
  vgbNapGhim().then(vgbDonGhim);
}

/* ---------- Ve o tim va o ghim (v565) ----------

   Ba ham duoi day chi lo viec VE. Phan quyet dinh (tim gi, ghim duoc khong)
   nam o bon ham thuan phia tren, de kiem thu chot luat o day ma khong phai
   dung ca man hinh. */

/* Danh sach ghim cua nguoi dang dang nhap. null nghia la CHUA hoi may chu
   lan nao; mang rong nghia la da hoi va nguoi nay chua ghim gi. Phan biet hai
   cai de khong hoi lai may chu moi lan ve lai trang chu. */
var VGB_GHIM = null;
var VGB_SUA_GHIM = false;
/* Loi hua doc ghim, dung chung cho moi luot gom: hai luot gom chong nhau cung
   chi hoi may chu MOT lan. */
var VGB_GHIM_NAP = null;
/* Loc ghim theo quyen, nhung CHI khi danh ba quyen da biet.

   Codex bat R2-F2 tren PR #426: danh ba chua ve thi cac o Danh muc tam co
   trong VGB_HUB. Loc luc do la dung; nhung neu danh ba HONG (mang loi) ma van
   loc thi la xoa ghim cua nguoi ta chi vi mang cham. VGB_KHUNG_CO con null
   nghia la CHUA BIET, khac han voi biet va tra ve rong. */
function vgbLocGhim(ds) {
  /* v1097: ô Vận đơn đã gộp vào Đơn hàng, ghim cũ của Sales, kế toán theo sang ô mới. */
  if (tcCo('QLDT')) ds = (ds || []).map(function (k) { return k === 'VD' ? 'QLDT' : k; });
  return vgbChuanGhim(ds, TC_QUYEN.trang_thai === 'xong' ? function (k) { return tcCo(k) && !!VGB_HUB[k]; } : null);
}

/* Bo khoi danh sach ghim nhung o nguoi nay THAT SU khong con quyen xem.

   Do duoc tren DOM gia: ghim 5 o Danh muc roi danh ba tra ve rong thi 5 o do
   bien mat khoi man nhung van chiem du 5 cho, bam ghim o moi chi nhan duoc
   cau "Chi ghim duoc 5 nghiep vu, bo mot o cu roi ghim lai" trong khi khong
   con o cu nao de bo. */
function vgbDonGhim() {
  if (!VGB_GHIM || !VGB_KHUNG_CO) return;
  var con = vgbLocGhim(VGB_GHIM);
  if (con.length === VGB_GHIM.length) return;
  VGB_GHIM = con;
  vgbVeLaiGhim();
  vgbCatGhim(VGB_GHIM);
}

function vgbVeTim(tu) {
  var kq = document.getElementById('vgbKQ');
  if (!kq) return;
  var luoi = document.querySelector('.gwrap');
  var gw = document.getElementById('vgbGhimW');
  var co = vgbBoDau(tu).trim().length >= 2;
  /* Dang go thi an luoi o lon va khoi ghim di, de ket qua nam ngay duoi o
     go chu khong phai cuon qua het trang chu moi thay. */
  kq.style.display = co ? '' : 'none';
  if (luoi) luoi.style.display = co ? 'none' : '';
  if (gw) gw.style.display = co ? 'none' : '';
  if (!co) { kq.innerHTML = ''; return; }
  var ds = vgbTimNghiepVu(tu, vgbDanhBaNghiepVu());
  if (!ds.length) {
    kq.innerHTML = '<div class="vgbtrong">Kh\u00f4ng c\u00f3 nghi\u1ec7p v\u1ee5 n\u00e0o kh\u1edbp v\u1edbi t\u1eeb n\u00e0y.</div>';
    return;
  }
  var r = '', gh = VGB_GHIM || [];
  for (var i = 0; i < ds.length && i < 30; i++) {
    var x = ds[i];
    var da = gh.indexOf(x.k) >= 0;
    /* data-go dat o CA DONG chu khong rieng khoi chu: bam vao bieu tuong
       cung phai mo man, khong thi nguoi dung bam trung vao bieu tuong roi
       tuong nut chet. Nut ghim nam ngoai, va duoc doc truoc trong onclick. */
    r += '<div class="hub vgbkqd" data-go="' + h(x.k) + '">' +
      '<div class="hi">' + ((VGB_HUB[x.k] && VGB_HUB[x.k].ic) || '\u25b8') + '</div>' +
      '<div class="ht">' +
      '<div class="h1">' + h(x.ten) + '</div>' +
      '<div class="h2">' + h(x.phanHe) + (x.mo ? ' \u00b7 ' + h(x.mo) : '') + '</div></div>' +
      '<span class="vgbgb' + (da ? ' on' : '') + '" data-ghim="' + h(x.k) + '">\ud83d\udccc</span>' +
      '</div>';
  }
  kq.innerHTML = r;
}

/* Ve lai MOI cho co nut ghim: khoi ghim va ca ket qua tim dang mo.

   Mot ham duy nhat chu khong di goi tung cho (CLAUDE.md dieu 18). Codex bat
   tren PR #426: vgbNapGhim truoc day chi ve lai khoi ghim, nen ai go o tim
   TRUOC khi may chu tra ve se thay nut ghim o trang thai tat du da ghim, bam
   vao la BO ghim. Do duoc tren DOM gia: ghim ['CNPT'], go "cong no", bam nut
   -> VGB_GHIM thanh []. */
function vgbVeLaiGhim() {
  vgbVeGhim();
  var oTim = document.getElementById('vgbTim');
  if (oTim && oTim.value) vgbVeTim(oTim.value);
}

/* ui-b (PR 1): hai cua hoi lop ve moi. Viet kieu "co thi dung" de phan nay van
   chay mot minh trong cac bo kiem hanh vi khong nap 81-ui-b.js. */
function vgbUiB() { return typeof uiB === 'function' && uiB(); }
function vgbUiKy(chu, co) { return typeof uiBKy === 'function' ? uiBKy(chu, co) : chu; }

function vgbVeGhim() {
  var w = document.getElementById('vgbGhimW');
  if (!w) return;
  /* CHUA doc duoc danh sach (null: dang hoi hoac may chu hong) thi khong ve
     gi: khong biet nguoi nay ghim gi thi khong moi ho ghim them. */
  if (!VGB_GHIM) { w.innerHTML = ''; return; }
  var ds = VGB_GHIM;
  /* Da doc va CHUA ghim gi: hien mot dai mong moi ghim, KHONG an han.

     Ban v565 an han khoi nay cho gon (mockup 03/10/2026). Do tren site that
     04/10/2026: khong mot tai khoan nao ghim duoc o nao, vi loi ghim duy
     nhat nam trong ket qua o tim, ma o tim thi khong ai biet la co nut ghim.
     Anh Viet hoi lai "sao khong thay bang ghim app hay dung?". Nen giu mot
     dai mot dong, bam vao la mo hop chon nghiep vu de ghim. */
  if (!ds.length) {
    VGB_SUA_GHIM = false;
    w.innerHTML = '<div class="vgbghim vgbgtrong" data-themghim="1">' +
      '<div class="vgbgh"><b>' + vgbUiKy('\ud83d\udccc', 16) + ' Ghim nghi\u1ec7p v\u1ee5 hay d\u00f9ng</b>' +
      '<span class="vgbgs vgbgthemn" role="button" tabindex="0" data-phim="1">+ Ch\u1ecdn \u00f4 \u0111\u1ec3 ghim</span></div>' +
      '<div class="vgbgm">Ghim t\u1ed1i \u0111a ' + VGB_GHIM_TOI_DA +
      ' \u00f4 b\u1ea1n hay m\u1edf l\u00ean \u0111\u1ea7u trang ch\u1ee7. ' +
      'C\u0169ng ghim \u0111\u01b0\u1ee3c b\u1eb1ng n\u00fat ' + vgbUiKy('\ud83d\udccc', 14) + ' trong k\u1ebft qu\u1ea3 \u00f4 t\u00ecm.</div></div>';
    return;
  }
  var o = '';
  for (var i = 0; i < ds.length; i++) {
    var x = tcCo(ds[i]) && VGB_HUB[ds[i]];
    if (!x) continue;
    o += '<div class="vgbgo"' + (VGB_SUA_GHIM ? '' : ' data-go="' + h(ds[i]) + '"') + '>' +
      (VGB_SUA_GHIM ? '<span class="vgbgx" data-ghim="' + h(ds[i]) + '">\u2715</span>' : '') +
      '<div class="vgbgi">' + (x.ic || '\ud83d\udccc') + '</div>' +
      '<div class="vgbgn">' + h(x.ten) + '</div></div>';
  }
  /* Con cho trong thi de mot o "+ Them" cuoi dai, de ghim them khong phai
     di vong qua o tim. Dang sua ghim thi an di cho khoi bam nham. */
  /* Codex #437 vong 10: dem theo o CON QUYEN khi danh ba da biet, de mot o
     mat quyen chua kip go khong an mat o "+ Them". */
  if (!VGB_SUA_GHIM && (VGB_KHUNG_CO ? vgbLocGhim(ds).length : ds.length) < VGB_GHIM_TOI_DA) {
    o += '<div class="vgbgthem" data-themghim="1"><div class="vgbgi">' + (vgbUiB() ? uiBSvg('plus', 24) : '\uff0b') + '</div>' +
      '<div class="vgbgn">Th\u00eam</div></div>';
  }
  w.innerHTML = '<div class="vgbghim"><div class="vgbgh">' +
    '<b>' + vgbUiKy('\ud83d\udccc', 16) + ' Ghim nghi\u1ec7p v\u1ee5 hay d\u00f9ng</b>' +
    '<span class="vgbgs" data-suaghim="1" role="button" tabindex="0" data-phim="1">' +
    (VGB_SUA_GHIM ? 'Xong' : 'S\u1eeda ghim') + '</span></div>' +
    '<div class="vgbgl">' + o + '</div></div>';
}

/* Hoi may chu danh sach ghim. Hong thi IM LANG: mot loi doc o ghim khong
   duoc lam vo trang chu cua ca quan, va trang chu khong co o ghim van dung
   duoc het. */
function vgbNapGhim() {
  var quyenGhim = tcCuaQuyen(), userGhim = S.user;
  if (VGB_GHIM) { vgbVeLaiGhim(); return Promise.resolve(VGB_GHIM); }
  if (!VGB_GHIM_NAP) {
    VGB_GHIM_NAP = api('vagabond.ghim.lay', {}).then(function (kq) {
      if (S.user !== userGhim || TC_QUYEN !== quyenGhim) return null;
      /* v890: máy chủ trả kèm app Vagabond Atelier còn dùng được của chính người này. */
      if (kq && kq.atelier && typeof VGB_ATL === 'object') {
        for (var ak in kq.atelier) VGB_ATL[ak] = kq.atelier[ak];
        vgbAtlHub();
      }
      /* v900: người tạo được app Atelier thì có ô App trên trang chủ và nút trợ lý ở mọi màn. */
      if (kq && kq.atelier_tao && typeof tlBatChoApp === 'function') {
        tlBatChoApp(true);
        if (typeof atlChenOApp === 'function') atlChenOApp();
      }
      VGB_GHIM = vgbLocGhim((kq && kq.ghim) || []);
      return VGB_GHIM;
    }, function () {
      if (S.user !== userGhim || TC_QUYEN !== quyenGhim) return null;
      /* Doc hong thi BO loi hua di, khong giu lai.
         Codex bat R3-F1 tren PR #429: ban cu giu lai loi hua da hong, nen moi
         lan mo lai trang chu va moi lan bam ghim deu dung lai dung ket qua
         hong do ma khong he hoi may chu nua. Do duoc: lan doc dau reject,
         sau do mang da tot tro lai nhung van readCalls=1, pins=null,
         saves=[]. Nghia la cau "Mo lai trang chu roi thu lai" ma chinh minh
         hien ra cho nguoi dung LA LOI NOI SUONG - khong co duong nao hoi lai
         tru khi tai lai ca app.
         Bo di thi lan sau hoi lai; con trong LUC dang hoi, loi hua van nam
         day nen nhieu luot gom chong nhau van chi hoi mot lan. */
      VGB_GHIM_NAP = null;
      return null;
    });
  }
  return VGB_GHIM_NAP.then(function (ds) {
    if (ds && S.stack[S.stack.length - 1] === scrHome) vgbVeLaiGhim();
    return ds;
  });
}

/* Cat ghim len may chu, NOI TIEP nhau chu khong song song.

   Codex bat tren PR #426: moi lan bam truoc day goi api ngay, nen bam hai o
   lien tiep la hai loi goi chay song song va co the ve nguoc thu tu. Do duoc
   tren DOM gia voi lan dau cham 60ms, lan sau 10ms: may chu giu lai ["POS"]
   trong khi man hien ["POS","CNPT"], mo app lan sau la mat o vua ghim.

   Cach gom: moi lan cat lay mot so thu tu. Lan nao da bi lan sau vuot mat thi
   KHONG gui nua - trang thai sau cung la cai duy nhat dang gui, va no luon
   duoc gui sau cung vi ca day noi tiep nhau. */
var VGB_GHIM_LUOT = 0;
var VGB_GHIM_DAY = null;

function vgbCatGhim(ds) {
  var quyenGhim = tcCuaQuyen(), userGhim = S.user;
  var luot = ++VGB_GHIM_LUOT;
  var chuoi = (VGB_GHIM_DAY || Promise.resolve()).then(function () {
    if (luot !== VGB_GHIM_LUOT || S.user !== userGhim || TC_QUYEN !== quyenGhim) return;
    return api('vagabond.ghim.luu', { ghim: JSON.stringify(ds) }).catch(function () {
      toast('Ch\u01b0a c\u1ea5t \u0111\u01b0\u1ee3c ghim l\u00ean m\u00e1y ch\u1ee7. ' +
        'L\u1ea7n sau m\u1edf app s\u1ebd v\u1ec1 nh\u01b0 c\u0169.', 3800);
    });
  });
  VGB_GHIM_DAY = chuoi;
  return chuoi;
}

/* Bat tat ghim mot nghiep vu.

   Ve TRUOC roi cat sau: nguoi dung bam phai thay ngay, khong doi mang. Cat
   hong thi noi ro la lan sau mo app se ve nhu cu, chu khong im lang de ho
   tuong da ghim xong. */
async function vgbBatGhim(k) {
  /* CHUA doc xong danh sach cu thi CHO doc xong da.

     Codex bat R2-F1 tren PR #426: truoc day `(VGB_GHIM || [])` coi "chua doc"
     la "chua ghim gi", nen bam mot o luc dang cho se cat len may chu dung mot
     o do va XOA sach ghim cu. Do duoc: ghim san ["CNPT"], bam POS truoc khi
     doc ve -> may chu giu ["POS"] con man hien ["CNPT"].

     Doc hong thi KHONG ghi gi ca. Ghi de bang mot danh sach minh khong biet
     la cach mat du lieu nhanh nhat.

     Buoc cho nay la lop DUY NHAT giu viec do, khong co lop thu hai do phia
     sau. Ban dau con mot co "nguoi dung da sua" trong vgbNapGhim, nhung do
     dot bien thay no khong lam do ca nao va truy ra thi khong con duong nao
     chay vao no: ai bam ghim cung phai qua buoc cho nay truoc. Da go di cho
     khoi de lai mot nhanh chet (CLAUDE.md dieu 17c). */
  if (!VGB_GHIM) {
    await vgbNapGhim();
    if (!VGB_GHIM) {
      return toast('Ch\u01b0a \u0111\u1ecdc \u0111\u01b0\u1ee3c danh s\u00e1ch ghim ' +
        't\u1eeb m\u00e1y ch\u1ee7. M\u1edf l\u1ea1i trang ch\u1ee7 r\u1ed3i th\u1eed l\u1ea1i.', 3600);
    }
  }
  /* Don truoc khi tinh tran: o da mat quyen khong duoc chiem cho vo hinh. */
  vgbDonGhim();
  var ds = (VGB_GHIM || []).slice();
  var i = ds.indexOf(k);
  if (i >= 0) ds.splice(i, 1);
  else if (ds.length >= VGB_GHIM_TOI_DA) {
    return toast('Ch\u1ec9 ghim \u0111\u01b0\u1ee3c ' + VGB_GHIM_TOI_DA +
      ' nghi\u1ec7p v\u1ee5. B\u1ecf m\u1ed9t \u00f4 c\u0169 r\u1ed3i ghim l\u1ea1i.', 3400);
  } else ds.push(k);
  VGB_GHIM = vgbLocGhim(ds);
  vgbVeLaiGhim();
  await vgbCatGhim(VGB_GHIM);
}

/* Mo hop chon de ghim them mot nghiep vu (v571).

   Lay DUNG danh ba ma o tim dang dung (vgbDanhBaNghiepVu), nen o nao nguoi
   nay khong co quyen thi cung khong hien de ghim. Bo nhung o da ghim roi.
   Chon xong di qua vgbBatGhim, cua duy nhat doi danh sach ghim, de moi luat
   (cho doc xong, tran 5 o, cat noi tiep) chi nam o mot cho. */
async function vgbChonGhim() {
  if (!VGB_GHIM) {
    await vgbNapGhim();
    if (!VGB_GHIM) {
      return toast('Ch\u01b0a \u0111\u1ecdc \u0111\u01b0\u1ee3c danh s\u00e1ch ghim ' +
        't\u1eeb m\u00e1y ch\u1ee7. M\u1edf l\u1ea1i trang ch\u1ee7 r\u1ed3i th\u1eed l\u1ea1i.', 3600);
    }
  }
  /* Go o mat quyen TRUOC khi tinh cho trong (Codex #437 vong 10), cung mot
     phep voi vgbBatGhim. */
  vgbDonGhim();
  var con = VGB_GHIM_TOI_DA - VGB_GHIM.length;
  if (con <= 0) {
    return toast('Ch\u1ec9 ghim \u0111\u01b0\u1ee3c ' + VGB_GHIM_TOI_DA +
      ' nghi\u1ec7p v\u1ee5. B\u1ecf m\u1ed9t \u00f4 c\u0169 r\u1ed3i ghim l\u1ea1i.', 3400);
  }
  var ds = vgbDanhBaNghiepVu().filter(function (x) { return VGB_GHIM.indexOf(x.k) < 0; });
  var k = await hoiChon('Ghim nghi\u1ec7p v\u1ee5 hay d\u00f9ng',
    'Ch\u1ecdn m\u1ed9t \u00f4 \u0111\u1ec3 ghim l\u00ean \u0111\u1ea7u trang ch\u1ee7. C\u00f2n ghim \u0111\u01b0\u1ee3c ' + con + ' \u00f4.',
    ds.map(function (x) {
      return { k: x.k, nhan: x.ten, mo_ta: x.phanHe + (x.mo ? ' \u00b7 ' + x.mo : ''),
        icon: (VGB_HUB[x.k] && VGB_HUB[x.k].ic) || '' };
    }), null);
  if (!k) return;
  return vgbBatGhim(k);
}

/* Hoi may chu xem nguoi nay con bao nhieu viec, roi deo len o.

   Hong thi IM LANG. O khong deo so van dung nhu truoc, con hien mot loi do
   giua trang chu vi mot con so phu thi lam ca man xau di. */
async function vgbDemVCL() {
  /* #398 vong 4: Viec can lam di cong chung (bep, kho, thu mua cung co), nen
     hoi co cong_chung, khong hoi co ban_hang da thu hep. */
  /* v1008: người có hồ sơ nhân sự cũng có việc (lịch tuần mới) dù không mang vai của cổng chung. */
  if (!nenCoQuyen('cong_chung') && !S.hoSoNv) return;
  var o = document.getElementById('vgbSoVCL');
  if (!o) return;
  try {
    /* v1053: `viec` của chuông chính là số của vagabond.viec_can_lam.dem, dùng chung một lời gọi. */
    var kq = await (TC_DEM_VIEC || vgbChuongHoi(true));
    var n = (kq && kq.viec) || 0;
    if (!n) return;
    o.textContent = n > 99 ? '99+' : String(n);
    o.style.display = '';
  } catch (e) { }
}

/* ---------- Việc cần làm ----------

Anh Việt 20/08/2026: *"Hiện tại màn hình này đang hiển thị sai đối tượng (Kế
toán đang phải nhìn thấy cả Phiếu nhập kho của Bếp/Kho)."*

Bản cũ gom việc ngay tại đây bằng một loạt lời gọi getList, và dòng lấy Phiếu
nhập kho không có một điều kiện vai nào cả. Nay toàn bộ việc gom và lọc nằm ở
máy chủ trong `vagabond/viec_can_lam.py`, màn này chỉ vẽ lại: lọc theo vai mà
đặt ở máy khách thì sửa vài dòng trong trình duyệt là xem được việc người
khác. */
var vclLoc = { loai: '', trang_thai: '' };

async function scrVclList() {
  vgbCss();
  frame('Việc cần làm', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang gom việc của bạn...</div></div>');
  var kq;
  try { kq = await api('vagabond.viec_can_lam.danh_sach', vclLoc); }
  catch (e) {
    frame('Việc cần làm', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' +
      h((e && e.message) || 'Không gom được việc') + '</div></div>');
    return;
  }
  vclVe(kq);
}

function vclVe(kq) {
  var ds = kq.ds || [], dl = kq.dem_loai || {}, dt = kq.dem_trang_thai || {};
  var body = '';

  body += '<div style="padding:13px 14px 4px;font-size:13px;color:#8a90a0">' +
    (kq.tong ? 'Đang chờ bạn xử lý <b>' + kq.tong + '</b> việc' : 'Không có việc nào đang chờ bạn') +
    (kq.so_dich_danh ? ', trong đó <b>' + kq.so_dich_danh + '</b> giao đích danh cho bạn' : '') +
    ' · vai <b>' + h(kq.vai_chinh || '') + '</b></div>';
  body += vclFinancier(kq);

  /* Chip loại phiếu. Chỉ bày loại người này ĐƯỢC THẤY và ĐANG CÓ việc: bày
     ra chip rồi bấm vào không có gì là một cách nói dối nhẹ nhàng. */
  var cl = kq.chip_loai || [], hLoai = '', hTt = '';
  if (cl.length) {
    hLoai = '<div style="display:flex;gap:7px">' +
      '<button class="posc vclL' + (!vclLoc.loai ? ' posc-on' : '') + '" data-l="" style="flex:none;border:1.5px solid ' +
      (!vclLoc.loai ? '#0f766e' : '#e5e7eb') + ';background:' + (!vclLoc.loai ? '#ccfbf1' : '#fff') +
      ';color:' + (!vclLoc.loai ? '#0f766e' : '#374151') + ';border-radius:999px;padding:6px 13px;' +
      'font-size:12.5px;font-weight:' + (!vclLoc.loai ? '800' : '600') + ';white-space:nowrap">Tất cả · ' +
      (kq.tong || 0) + '</button>' +
      cl.map(function (c) {
        var on = vclLoc.loai === c.k;
        return '<button class="posc vclL' + (on ? ' posc-on' : '') + '" data-l="' + h(c.k) + '" style="flex:none;border:1.5px solid ' +
          (on ? '#0f766e' : '#e5e7eb') + ';background:' + (on ? '#ccfbf1' : '#fff') + ';color:' +
          (on ? '#0f766e' : '#374151') + ';border-radius:999px;padding:6px 13px;font-size:12.5px;' +
          'font-weight:' + (on ? '800' : '600') + ';white-space:nowrap">' + c.ic + ' ' + h(c.ten) +
          ' · ' + (dl[c.k] || 0) + '</button>';
      }).join('') + '</div>';
  }

  /* Chip trạng thái, đúng theo loại đang chọn. */
  var ct = kq.chip_trang_thai || [];
  if (ct.length > 1) {
    hTt = '<div style="display:flex;gap:7px">' +
      '<button class="posc vclT' + (!vclLoc.trang_thai ? ' posc-on' : '') + '" data-t="" style="flex:none;border:1px solid ' +
      (!vclLoc.trang_thai ? '#0f766e' : '#e5e7eb') + ';background:' +
      (!vclLoc.trang_thai ? '#f0fdfa' : '#fff') + ';color:' +
      (!vclLoc.trang_thai ? '#0f766e' : '#6b7280') + ';border-radius:999px;padding:5px 12px;' +
      'font-size:12px;font-weight:' + (!vclLoc.trang_thai ? '800' : '600') + ';white-space:nowrap">Mọi trạng thái</button>' +
      ct.map(function (c) {
        var on = vclLoc.trang_thai === c.k;
        return '<button class="posc vclT' + (on ? ' posc-on' : '') + '" data-t="' + h(c.k) + '" style="flex:none;border:1px solid ' +
          (on ? '#0f766e' : '#e5e7eb') + ';background:' + (on ? '#f0fdfa' : '#fff') + ';color:' +
          (on ? '#0f766e' : '#6b7280') + ';border-radius:999px;padding:5px 12px;font-size:12px;' +
          'font-weight:' + (on ? '800' : '600') + ';white-space:nowrap">' + h(c.ten) +
          ' · ' + (dt[c.k] || 0) + '</button>';
      }).join('') + '</div>';
  }
  body += locGonThe([{ ten: 'Trạng thái', tap: vclLoc.trang_thai, html: hTt }, { ten: 'Loại phiếu', tap: vclLoc.loai, html: hLoai }]);

  if (!ds.length) {
    body += '<div class="emp"><div class="e1">🎉</div><div class="e2">' +
      (vclLoc.loai || vclLoc.trang_thai ? 'Không có việc nào trong nhóm đang lọc' : 'Không có việc nào đang chờ bạn') +
      '</div></div>';
  } else {
    var nhoms = [];
    ds.forEach(function (x) { if (nhoms.indexOf(x.nhom) < 0) nhoms.push(x.nhom); });
    nhoms.forEach(function (n) {
      body += '<div class="sec">' + h(n) + '</div>';
      ds.forEach(function (x, i) {
        if (x.nhom !== n) return;
        body += '<div data-v="' + i + '" style="background:#fff;border-radius:16px;margin:8px 12px;padding:13px 15px;' +
          'display:flex;align-items:center;gap:12px;box-shadow:0 1px 3px rgba(16,24,40,.07)">' +
          '<div style="font-size:22px">' + (vclIcon(x.loai) || '📄') + '</div>' +
          '<div style="flex:1;min-width:0"><div style="font-weight:700;font-size:15px">' + h(vclTieuDe(x)) +
          /* Dấu này chỉ hiện khi máy đã GIAO đích danh phiếu cho người đang
             xem. Việc của bộ phận và việc giao cho mình là hai chuyện, và
             lẫn hai chuyện đó là cách một phiếu nằm ba ngày không ai nhận. */
          (x.cua_toi ? ' <span style="background:#0f766e;color:#fff;font-size:10.5px;font-weight:800;' +
            'border-radius:6px;padding:2px 6px;vertical-align:2px">GIAO BẠN</span>' : '') + '</div>' +
          '<div style="font-size:12.5px;color:#8a90a0;margin-top:2px">' + h(x.phu || '') +
          (x.ngay ? ' · ' + dmy(x.ngay) : '') +
          (x.tien ? ' · ' + money(x.tien) + ' đ' : '') + '</div></div>' +
          '<span style="padding:3px 10px;border-radius:11px;font-size:11.5px;font-weight:700;color:#fff;' +
          'white-space:nowrap;background:' + x.mau + '">' + h(x.nhan_tt) + '</span></div>';
      });
    });
  }

  var b = frame('Việc cần làm', body);
  b.querySelectorAll('.vclL').forEach(function (n) {
    n.onclick = function () {
      vclLoc.loai = n.getAttribute('data-l');
      vclLoc.trang_thai = '';
      go(scrVclList, true);
    };
  });
  b.querySelectorAll('.vclT').forEach(function (n) {
    n.onclick = function () { vclLoc.trang_thai = n.getAttribute('data-t'); go(scrVclList, true); };
  });
  b.onclick = function (e) {
    var el = e.target.closest('[data-v]');
    if (!el) return;
    vclMo(ds[+el.dataset.v]);
  };
  /* v976: thẻ kết quả rà đầu nhóm hồ sơ chờ giám đốc duyệt (19-ho-so-tt.js). */
  raGanThe(b, ds);
}

/* THUẦN: thẻ kế toán AI ở đầu màn (v1398, anh Việt chọn tên và hình 02/01/2027). Chỉ hiện với người có việc Kế toán,
   không theo chip đang lọc. */
function vclFinancier(kq) {
  if (!((kq && kq.chip_loai) || []).some(function (c) { return /^kt_/.test(c.k); })) return '';
  return '<div id="vclFin" class="card" style="display:flex;flex-direction:row;align-items:center;gap:12px;margin:8px 12px;padding:10px 14px">' +
    '<img src="/assets/vagabond/images/nhan_vien_ao/financier.webp?v=' + APPVER + '" alt="" width="56" height="54" style="flex:none">' +
    '<div style="min-width:0"><div style="font-weight:700;font-size:15px">Financier Kiểm Kế</div>' +
    '<div style="font-size:13px;line-height:1.45;color:var(--ui-text-2,#475467)">Mỗi sáng máy tự ghi sổ khoản giám đốc đã duyệt chi và đủ chứng từ. Dưới đây là phần cần Kế toán xem.</div></div></div>';
}

/* THUẦN: tên dòng việc. Mã phiếu thì hiện mã; mã nội bộ kiểu bo_sung, xac_nhan thì không bao giờ hiện ra màn (anh Việt
   29/12/2026 "tiêu đề nó lại là những cái chữ không dấu"): máy chủ quên gửi tên thì lấy tên nhóm. */
function vclTieuDe(x) {
  return x.tieu || x.tieu_de || (/^[a-z]+(_[a-z0-9]+)*$/.test(x.ma || '') ? x.nhom : x.ma) || 'Việc cần làm';
}
function vclIcon(l) {
  return {
    chuyen_kho: '📦', san_xuat: '🎂', nhap_kho: '📥', xuat_kho: '📤', giay_huy: '🗑',
    kiem_ke: '🧮', sai_kho: '⚠️', ycmh: '🛒', de_nghi_chi: '🧾', hoan_tien: '💸',
    ho_so_tt: '🏦', don_mua: '⚠️', tang_qua: '🎁',
    nop_quy: '💵', hang_tang: '🎁', doi_soat_duyet: '📨', goi_y: '📌',
    ke_hoach_sx: '📋', ghi_nhan_sx: '✅', ycsx_thieu: '🎂', gom_mua: '🧺', du_chi: '📅', hoa_don_thu: '📧', de_xuat_ct: '📝', de_xuat_mon: '🆕', gia_hd_si: '🤝', don_event: '🎉', bai_dang: '📣', brief: '🎨', ke_hoach_mkt: '🗓️', tim_khach_si: '📞', giam_gia_app: '🏷️', onboard: '🧑‍💼', ho_so_nv: '🪪', thu_viec: '⭐', yeu_cau_ns: '🗓️',
    chu_ky: '✍️', lich_tuan: '📅', bao_tri: '🧊', tai_san: '📷', xe_giao: '🛵', meta_tru_the: '🧾', danh_gia_google: '⭐',
    kt_sao_ke: '🏧', kt_hoa_don: '🔗', kt_don_treo: '⏳', kt_soat_tien: '💰', kt_but_toan: '📒'
  }[l] || '';
}

/* Dòng việc này là phiếu chi (Payment Entry) hay hồ sơ thanh toán? THUẦN.

   Đọc ô `phieu_chi` máy chủ gửi trước (1 phiếu chi, 0 hồ sơ). v714: từ 01/12/2026 hai loại dùng
   CHUNG dãy mã APP-yymmdd-nnnnnn (ma_chung_tu), nên dạng mã mới không còn nói được gì; lần đoán cũ
   "có gạch mà không có chấm là phiếu chi" mở nhầm mọi hồ sơ mới bằng màn phiếu chi (màn đứng ở
   đồng hồ cát, 04/12/2026). Thiếu ô thì chỉ nhận dạng mã CŨ: APP-26-08-534 là phiếu chi,
   APP.26.08.027 là hồ sơ; mã mới hoặc lạ thì coi là hồ sơ (dòng phiếu chi luôn có ô), và màn
   phiếu chi vẫn tự lùi sang màn hồ sơ nếu không tìm thấy phiếu. */
function vclLaPhieuChi(x) {
  if (!x) return false;
  if (x.phieu_chi != null && x.phieu_chi !== '') return !!+x.phieu_chi;
  return /^APP-\d{2}-\d{2}-\d+$/.test(String(x.ma || ''));
}

/* Bấm vào một việc thì mở đúng màn của loại đó. */
function vclMo(x) {
  if (!x) return;
  var l = x.loai;
  if (l === 'chuyen_kho' && x.nhan) return go(function () { return scrNhanDcXacNhan(x.ma); });
  if (l === 'chuyen_kho') return go(function () { return scrMRView(x.ma, typeOf('Material Transfer')); });
  if (l === 'san_xuat') return go(function () { return scrMRView(x.ma, typeOf('Manufacture')); });
  if (l === 'nhap_kho') return go(function () { return scrRecvDoc(x.ma); });
  if (l === 'xuat_kho') return go(function () { return scrXkView(x.ma); });
  if (l === 'giay_huy') return xkMoGiay(x.ma);
  if (l === 'kiem_ke') return go(scrKkList);
  /* v512 y 4: hang nam sai kho mo thang man Ton kho theo chang, loc chip Sai kho. */
  if (l === 'sai_kho') return go(function () { tch.chang = 'sai_kho'; tch.tim = x.ma || ''; tch.d = null; return scrTonChang(); });
  /* v706 rà đường lùi: mở phiếu từ Việc cần làm là một nấc mới, Back về lại Việc cần làm. */
  if (l === 'de_nghi_chi') return go(function () { return ttnbCt(x.ma); });
  if (l === 'hoan_tien') return go(function () { return htChiTiet(x.ma); });
  /* Hai nhanh them 25/08/2026, deu la viec DA CO man tren app ma man Viec
     can lam van day nguoi ta sang may tinh:
       tang_qua   may chu da sinh viec tu v305 nhung chua co duong mo
       ho_so_tt   da co scrHoSoTTView tu lau
     Mo phieu tang qua theo dung cach man CRM tu mo: dat tq.form roi go. */
  /* v839: dòng "Đợt tặng quà hết hạn, chưa đóng" (la_dot) mở màn đợt để đóng, không mở phiếu. */
  if (l === 'tang_qua' && +x.la_dot) return go(scrTqDot);
  if (l === 'tang_qua') return go(function () { tq.form = { ma: x.ma }; return scrTqSua(); });
  /* Hai duong khac nhau duoi cung mot nhan.
     Dong co co phieu_chi la mot PAYMENT ENTRY tra truoc NCC (ten dang
     APP-26-08-534, dau gach), khong phai mot Ho so TT (APP.26.08.027, dau
     cham). Mo bang man Ho so TT thi may chu bao "Khong tim thay Vagabond Ho
     So TT ...". Man Ho so thanh toan da chia dung tu v408 bang o data-hspc,
     man nay tra no not. */
  /* v1181: lô chi MB thiếu UNC, `ma` là mã lô. */
  if (l === 'ho_so_tt' && +x.lo_chi) return go(function () { return scrLoChiXem(x.ma); });
  if (l === 'ho_so_tt') return go(function () { vclLaPhieuChi(x) ? scrPayView(x.ma) : scrHoSoTTView(x.ma); });
  /* Hai nhanh them 31/08/2026 cho che do giam doc: hai anh chi con thay ba
     loai viec he trong, nen ba loai do bat buoc phai bam mo duoc ngay tren
     app. Man Viec can lam ma day nguoi ta sang may tinh thi coi nhu khong
     co man. */
  if (l === 'nop_quy') return go(function () { BNT_TOI = 0; nqXem = x.ma; return scrNopQuyXem(); });
  /* v1185: lọc đúng đơn đó và bày sẵn chi tiết (dtgMoSan); màn tự đọc chi tiết khi có danh sách. */
  if (l === 'hang_tang') return go(function () {
    dtgChang = ''; dtgKy = ''; dtgDiem = ''; dtgLoai = ''; dtgTim = x.ma; dtgMoSan = x.ma; dtgCua = 'DUYETTANG'; return scrDuyetTang();
  });
  /* v641: tệp đối soát tải tay (hay thư không chữ ký) chờ giám đốc duyệt: mở
     thẳng màn chi tiết nguồn, có nút Duyệt và Từ chối. */
  if (l === 'doi_soat_duyet') return go(function () { DSVN.cur = x.ma; DSVN.loc = ''; return scrDsvnCt(); });
  /* Viec giao tu man Viec hom nay (#351): mo man chi tiet, co nut bao xong. */
  if (l === 'goi_y') return go(function () { return scrViecGoiY(x.ma); });
  /* v646 Cài đặt tự động hoá: ba việc máy soạn sẵn mở thẳng màn làm việc có
     sẵn. Chốt kế hoạch mở Kế hoạch sản xuất hôm nay; ghi nhận sản lượng mở
     Lệnh sản xuất lọc lệnh cần hôm nay; bánh thiếu mở phiếu yêu cầu sản xuất
     mới cho ngày mai, nút Gợi ý từ hệ thống nằm ở bước chọn món. */
  if (l === 'ke_hoach_sx') return go(function () { khsx.ngay = x.ngay || today(); khsx.d = null; khsx.tab = 'tp'; return scrKeHoachSX(); });
  if (l === 'ghi_nhan_sx') return go(function () { mfg.tab = 'open'; mfg.han = 'nay'; mfg.mon = ''; return scrMfgList(); });
  if (l === 'gom_mua') return go(function () { GM.d = null; return scrGomMua(); });
  /* v1053: đơn mua quá hẹn, phần giao dư chờ duyệt: mở thẳng đơn trên app. */
  if (l === 'don_mua') return go(function () { poXem = x.ma; return scrDonMuaXem(); });
  /* v653: hoá đơn trong hộp thư hoadon@ chưa tự đính được: mở bản ghi trên Desk (có PDF, XML, đường dẫn). */
  /* v839: màn thư trong app thay form Desk (vai Thu mua không đọc được doctype trên Desk). */
  if (l === 'hoa_don_thu') return go(function () { return scrHdThu(x.ma); });
  if (l === 'du_chi') return go(function () { DCN.d = null; DCN.sua = {}; DCN.mo = {}; if (x.ma) { DCN.ma = x.ma; return scrDuChiXem(); } return scrDuChi(); });
  /* v656: phiếu đề xuất công thức chờ Khải, hoặc bị trả về bếp: mở thẳng phiếu. */
  if (l === 'de_xuat_ct') return dxMo(x.ma);
  /* Việc mở bán món mới: mở đúng thẻ món trên Bảng thông báo. */
  if (l === 'de_xuat_mon' && x.the_mon) return btbMoThe(x.the_mon);
  if (l === 'de_xuat_mon') return dxmMo(x.ma);
  if (l === 'gia_hd_si') return go(scrGiaHdCho);
  /* v1019: phần việc Thu mua, Kế toán, Marketing trên đơn event: mở thẳng đơn, khối Việc các bộ phận. */
  if (l === 'don_event') return go(function () { return scrEvXem(x.ma); });
  /* v838: máy đang hỏng, quá hạn, sắp tới hạn vệ sinh: mở thẳng chi tiết máy. */
  if (l === 'bao_tri') return tbiMo(x.ma);
  /* v889: tài sản bàn giao: người được giao mở màn Nhận tài sản; Kế toán, giám đốc mở máy trả thiếu. */
  if (l === 'lich_tuan') return llvMoTuan(x.tuan, x.tu);
  if (l === 'tai_san') return tsMoViec(x);
  if (l === 'chu_ky') return go(scrAccount);
  /* v1344: hạn nhớt, giấy tờ, số km của xe mình giữ, khoản khai cần nhìn lại: mở màn khai chi phí, khối xe của mình ở đầu. */
  if (l === 'xe_giao') return cpMoViec(x);
  /* v1171: đánh giá Google cần trả lời: mở thẳng đúng đánh giá đó. */
  if (l === 'danh_gia_google') return go(function () { return scrDggMo(x.ma); });
  /* v1361: bước chờ Kế toán: mở đúng màn, lọc sẵn đúng nhóm việc, xoá bộ lọc cũ để không che mất việc. */
  if (l === 'kt_sao_ke') return go(function () { skcLoc.chieu = x.chieu || ''; skcLoc.nhom = x.nhom_sk || ''; skcLoc.so_ngay = 0; skcLoc.tim = ''; return scrSaoKeCho(); });
  if (l === 'kt_hoa_don') return go(function () { dcmNhom = x.nhom_hd || ''; dcmNgay = 60; dcmTim = ''; return scrDoiChieuMua(); });
  if (l === 'kt_don_treo') return go(function () { dtPhan = x.mo === 'don_sot' ? 'sot' : ''; dtNgay = 14; dtHomNay = 0; dtLoc = 'san_sang'; return scrDonTreo(); });
  /* v1389: mở thẳng đơn cần soát tiền, tìm ở mọi ngày. */
  if (l === 'kt_soat_tien') return go(function () { SDD_MO = { ma: x.don, ngay: '' }; return scrSoDonDatTruoc(); });
  if (l === 'kt_but_toan' && x.mo === 'meta') return go(function () { return scrDsMetaThang(x.ky); });
  if (l === 'kt_but_toan') return go(async function () {
    CP2.tt = x.mo === 'khai_242' ? 'Chờ khai số tháng' : ''; CP2.nguon = ''; CP2.khoang = ''; CP2.tim = '';
    await scrCp242();
    if (x.mo === 'thang_242') cp2SheetThang(x.ky);
  });
  /* v890: lần Meta trừ tiền thẻ chưa lập hồ sơ, bị trả lại, hay chờ kế toán duyệt: mở thẳng hồ sơ. */
  if (l === 'meta_tru_the') return go(function () { return qmtHoSo(x.ma); });
  /* v666: bài đăng chờ giám đốc duyệt, hoặc bị giám đốc trả lại: mở thẳng bài. */
  if (l === 'brief') return go(function () { return scrBrfXem(x.ma); });
  if (l === 'ke_hoach_mkt') return go(function () { return scrKmkXem(x.ma); });
  if (l === 'giam_gia_app') return go(function () { return scrGgaXem(x.ma); });
  if (l === 'tim_khach_si') return go(function () { return scrTksXem(x.ma); });
  if (l === 'bai_dang') return go(function () { return scrBaiDangSoan(x.ma); });
  /* v699: phiếu onboard chờ duyệt, chờ gửi, chờ Phòng Nhân sự hoặc bị trả lại. */
  if (l === 'onboard') return go(function () { return scrObPhieu(x.ung_vien, x.ma); });
  /* v701: hồ sơ nhân sự: người mới mở hồ sơ của mình, người duyệt mở hồ sơ chờ duyệt;
     quản lý tuyển dụng (nhắc người mới chưa gửi) mở phiếu onboard, không mở giấy tờ. */
  if (l === 'ho_so_nv') return go(function () { return x.mo === 'onboard' ? scrObPhieu(x.ung_vien) : scrHsns(x.ma); });
  /* v702: phiếu đánh giá thử việc đúng bước của người xem (thu_viec.viec). */
  /* v703: dòng Theo dõi thử việc trên iPOS mở ô Nhân viên ở nhóm thử việc. */
  if (l === 'thu_viec' && x.mo === 'nv') { nvLocS.nhom = 'thu_viec'; return go(scrNv); }
  /* v828: người thử việc từ iPOS: mở màn Ghi chính thức hàng loạt. */
  if (l === 'thu_viec' && x.mo === 'ghi_ct') return go(scrTvCt);
  if (l === 'thu_viec') return go(function () { return scrDgtv(x.ma); });
  /* v703: yêu cầu nhân sự: người duyệt mở ô Duyệt; người nhận đổi ca, làm thay mở Lịch làm việc. */
  if (l === 'yeu_cau_ns' && x.mo === 'bien_dong') return go(scrBienDong);
  if (l === 'yeu_cau_ns' && x.mo === 'phieu_phat') { bdS = { tt: 'Chờ duyệt', loai: 'Phiếu phạt', ky: '', tim: '' }; return go(scrBienDong); }
  if (l === 'yeu_cau_ns' && x.mo === 'phieu_cua_toi') return go(function () { return scrHsns(); });
  /* v944: tài khoản nhận lương mới chờ Kế toán xác nhận. */
  if (l === 'yeu_cau_ns' && x.mo === 'trang_ns') { tnsS.muc = 'cho'; return go(scrTrangNs); }
  if (l === 'yeu_cau_ns') { if (x.mo === 'lich') { llvS.nguon = 'cho_toi'; llvS.tt = ''; return go(scrLlv); } dyS = { tt: 'cho', nhom: x.nhom_don || '', khoang: '' }; dyMo = ''; return go(scrNsDuyet); }
  if (l === 'ycsx_thieu') {
    toast('Ở bước chọn món, bấm Gợi ý từ hệ thống để lấy đúng số còn thiếu.', 5000);
    return startDraft(typeOf('Manufacture'));
  }
  toast('Phiếu ' + x.ma + ' cần xử lý trên máy tính.', 4200);
}

function vgbODong(k, icon, t1, t2) {
  if (typeof TC_DU_PHONG !== 'undefined') t1 = TC_DU_PHONG.ten[k] || t1;
  return '<div class="hub" data-go="' + k + '"><div class="hi">' + icon + '</div>' +
    '<div class="ht"><div class="h1">' + h(t1) + '</div><div class="h2">' + h(t2) + '</div></div>' +
    '<span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
}

/* Tra ve mo ta phan he theo khoa. Mot cho duy nhat do bang VGB_NHOM, de
   khong cho nao chep lai vong lap tim nhom roi lech nhau. */
function vgbNhomTheoKhoa(k) {
  for (var i = 0; i < VGB_NHOM.length; i++) if (VGB_NHOM[i].k === k) return VGB_NHOM[i];
  return null;
}

/* ---------- O tim trong man phan he (v721) ----------

   Anh Viet 05/12/2026: *"Muc cai dat thi khong co o search, em lam o search
   cho man cai dat nhe."* Man Cai dat co gan 30 o chia sau nhom, phai cuon
   moi thay. Phan he nao khai trong bang duoi thi man phan he co o tim rieng,
   chi tim trong cac o cua chinh phan he do (o tim trang chu van tim ca app).

   Danh ba lay tu vgbChiaNhom, nen chi gom o tai khoan nay dung duoc, dung thu
   tu nhom tren man; diem va luat khop dung chung vgbTimNghiepVu. */
var VGB_NHOM_CO_TIM = {
  KHAC: 'Tìm trong Cài đặt: máy in, Zalo...'
};

/* Danh ba phang cua MOT phan he, phanHe la ten nhom con (Loi he thong, In an...).
   PHEP THUAN: `hub` la bang o (VGB_HUB), `co` hoi o co dung duoc khong. */
function vgbDanhBaNhom(nh, hub, co) {
  var ra = [], nhom = vgbChiaNhom(nh, co);
  for (var i = 0; i < nhom.length; i++) {
    for (var j = 0; j < nhom[i].keys.length; j++) {
      var k = nhom[i].keys[j], o = hub[k];
      if (!o || !o.ten) continue;
      ra.push({ k: k, ten: o.ten, mo: o.mo || '', phanHe: nhom[i].t || nh.ten });
    }
  }
  return ra;
}

function vgbVeTimNhom(nh, tu) {
  var kq = document.getElementById('vgbNhomKQ');
  var ds = document.getElementById('vgbNhomDs');
  if (!kq || !ds) return;
  var co = vgbBoDau(tu).trim().length >= 2;
  kq.style.display = co ? '' : 'none';
  ds.style.display = co ? 'none' : '';
  if (!co) { kq.innerHTML = ''; return; }
  /* Mo thang duong /cai-dat (F5) thi ten o chua duoc doc tu HTML. Ham nay bo qua o da doc. */
  vgbDocNhanHub();
  var tim = vgbTimNghiepVu(tu, vgbDanhBaNhom(nh, VGB_HUB, function (k) { return !!VGB_HUB[k]; }));
  if (!tim.length) {
    /* Nam trong the trang, chu dam hon: tren nen gradient cua giao dien moi chu xam nhat khong doc duoc. */
    kq.innerHTML = '<div class="card"><div class="vgbtrong" style="color:#475467">Không có mục nào khớp. ' +
      'Thử từ khác, hoặc tìm ở ô tìm trên trang chủ.</div></div>';
    return;
  }
  var r = '';
  for (var i = 0; i < tim.length; i++) r += VGB_HUB[tim[i].k].html;
  kq.innerHTML = '<div class="sec">' + tim.length + ' mục khớp</div><div class="card">' + r + '</div>';
}

/* Nút Chấm công lớn đầu phân hệ Nhân sự: cao 112 điểm, chữ 28 điểm, tương phản cao.
   v786 (anh Việt 11/12/2026: "nút chấm công to thì lệch cái đồng hồ", "màu tươi sáng như cái app,
   không muốn màu tối"):
   - đồng hồ vẽ thẳng bằng SVG. Trước đây là emoji, máy quét của giao diện mới thay emoji bằng hình
     và thêm lề phải 0,4em (lớp uichu-dau) nên hình lệch khỏi tâm vòng tròn;
   - nền xanh ngọc tươi (robin sang bạc hà), chữ màu mực. Không dùng các mã xanh ngọc cũ
     (#0d9488, #0f766e, #115e59, #14b8a6...) vì giao diện mới tự đổi chữ trên các mã đó. */
function vgbNutChamCong() {
  var dongHo = '<svg viewBox="0 0 24 24" width="40" height="40" fill="none" stroke="#121619" stroke-width="1.8" ' +
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false" style="display:block">' +
    '<circle cx="12" cy="12" r="10"/><path d="M12 6v6H8"/></svg>';
  return '<button type="button" data-go="NSCC" aria-label="Chấm công" style="display:flex;flex-direction:row;align-items:center;gap:16px;width:100%;' +
    'min-height:112px;margin:0 0 14px;padding:18px 20px;border:0;border-radius:22px;cursor:pointer;text-align:left;' +
    'background:linear-gradient(135deg,#4FDBF2,#9af0cf);color:#121619;box-shadow:0 8px 22px rgba(79,219,242,.40)">' +
    '<span aria-hidden="true" style="flex:none;width:72px;height:72px;border-radius:50%;background:rgba(255,255,255,.6);display:flex;align-items:center;justify-content:center">' + dongHo + '</span>' +
    '<span style="flex:1;min-width:0"><span style="display:block;font-size:28px;font-weight:800;line-height:1.15;color:#121619">Chấm công</span>' +
    '<span style="display:block;font-size:17px;font-weight:600;margin-top:6px;color:#3b434a">Bấm để vào ca, ra ca</span></span>' +
    '<span aria-hidden="true" style="flex:none;font-size:34px;font-weight:700;color:#121619">›</span></button>';
}

/* ---------- Bảng thông báo ở phân hệ Nhân sự (anh Việt 30/12/2026) ----------
   Không phải màn riêng: một khối trong scrNhom, nạp sau khi màn đã vẽ nên không làm chậm màn. Máy chủ (bang_tin.py) đã lọc tờ nào ai thấy. */
var BTB_MAU = { vang: '#FFE98A', hong: '#FFCFC7', bacha: '#C4F0D3', xanh: '#C5ECF8', trang: '#FFFDF6' };
/* THUẦN: đinh ghim vẽ tay. */
function btbDinh(mau, s) {
  return '<svg viewBox="0 0 30 34" width="30" height="34" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:block;overflow:visible">' +
    CC_CUA.hinh([[16, 19], [12, 31]], s, { ho: 1, w: 2 }) + CC_CUA.hinh([[5, 9], [9, 3], [17, 1], [25, 5], [26, 12], [21, 19], [12, 20], [6, 16]], s + 3, { to: mau, tron: 1, w: 2.1, bien: .5 }) + '</svg>';
}
/* THUẦN: nền và bốn cạnh vẽ tay của một khung. Mỗi cạnh một hình riêng: khung cao mấy thì nét ngang vẫn nằm sát mép, không đè lên chữ. lui: cách mép ngoài mấy px. */
function btbKhung(mau, s, w, lui) {
  var canh = function (dat, vb, diem, k) { return '<svg viewBox="0 0 ' + vb + '" preserveAspectRatio="none" fill="none" stroke-linecap="round" stroke-linejoin="round" style="position:absolute;overflow:visible;' + dat + '">' + CC_CUA.hinh(diem, s + k, { ho: 1, w: w, bien: 1 }).replace(/<path /g, '<path vector-effect="non-scaling-stroke" ') + '</svg>'; };
  return '<div aria-hidden="true" style="position:absolute;left:' + lui + 'px;top:' + lui + 'px;right:' + lui + 'px;bottom:' + lui + 'px;background:' + mau + '">' +
    canh('left:0;top:-6px;width:100%;height:12px', '400 12', [[-1, 6], [200, 5], [401, 6]], 1) + canh('left:0;bottom:-6px;width:100%;height:12px', '400 12', [[-1, 6], [200, 7], [401, 6]], 2) +
    canh('left:-6px;top:0;width:12px;height:100%', '12 1000', [[6, -1], [5, 500], [6, 1001]], 3) + canh('right:-6px;top:0;width:12px;height:100%', '12 1000', [[6, -1], [7, 500], [6, 1001]], 4) + '</div>';
}
/* THUẦN: một tờ giấy ghim. o: mau, dinh, s (hạt nét), nghieng, noi, khoa, rong */
function btbTo(o) {
  return '<div ' + (o.lac ? 'data-btblac="' + o.lac + '" ' : '') + (o.khoa ? 'role="button" tabindex="0" data-phim="1" ' + o.khoa : '') + ' style="position:relative;min-width:0;' + (o.rong ? 'grid-column:1/-1;' : '') + 'padding:22px 12px 12px;' + (o.lac ? '--ng:' + o.nghieng + 'deg;transform-origin:50% 0;animation:btblac' + o.lac + (o.lac > 1 ? ' 2.6s' : ' 5s') + ' ease-in-out infinite;' : '') + 'transform:rotate(' + o.nghieng + 'deg);cursor:pointer;color:#121619">' +
    btbKhung(BTB_MAU[o.mau], o.s, 1.9, 2) +
    '<span aria-hidden="true" style="position:absolute;left:50%;top:-13px;margin-left:-15px">' + btbDinh(o.dinh, o.s) + '</span><div style="position:relative">' + o.noi + '</div></div>';
}
/* Tờ còn nợ việc thì đung đưa quanh đinh ghim: 1 là chưa đọc (nhẹ, thưa), 2 là việc tới hạn mà chưa xong (mạnh, dày). Máy đặt giảm chuyển động thì đứng yên, vẫn còn chip chữ. */
var BTB_LAC = '<style>@keyframes btblac1{0%,16%,100%{transform:rotate(var(--ng))}4%{transform:rotate(calc(var(--ng) - 2deg))}8%{transform:rotate(calc(var(--ng) + 1.6deg))}12%{transform:rotate(calc(var(--ng) - .8deg))}}@keyframes btblac2{0%,40%,100%{transform:rotate(var(--ng))}6%,20%{transform:rotate(calc(var(--ng) - 3.6deg))}13%,27%{transform:rotate(calc(var(--ng) + 3.6deg))}34%{transform:rotate(calc(var(--ng) - 1.2deg))}}@media (prefers-reduced-motion:reduce){[data-btblac]{animation:none!important}}</style>';
var BTB_CHIP = { do: ['#C0341D', '#fff'], vang: ['#FFD23F', '#121619'], xanh: ['#14683A', '#fff'] };
/* THUẦN: chip trạng thái của một thông báo. */
function btbTt(chu, mau) { var m = BTB_CHIP[mau] || BTB_CHIP.vang; return chu ? '<span style="display:inline-block;padding:3px 10px;border-radius:12px;font-size:13px;font-weight:700;line-height:1.4;background:' + m[0] + ';color:' + m[1] + '">' + h(chu) + '</span>' : ''; }
/* THUẦN: mã tờ được lắc: mỗi lúc một tờ, việc tới hạn trước, rồi tới tin chưa đọc đứng đầu. */
function btbToLac(ds) { var c = ds.filter(function (x) { return +x.lac; }).sort(function (a, b) { return b.lac - a.lac; })[0]; return c ? c.ma : ''; }
function btbDau(chu) { return '<div style="font-size:13px;font-weight:700;color:#3b434a;margin-bottom:4px">' + h(chu) + '</div>'; }
/* THUẦN: hàng dấu, mỗi tờ giấy một ô: tô rồi là đã nộp. */
function btbO(xong, tong) {
  var r = '';
  /* Nhiều tờ quá thì ô nhỏ không đếm nổi: thanh ngang. */
  if (tong > 21) return '<div style="height:16px;margin:10px 0 8px;border:2px solid #121619;border-radius:9px;background:#fff;overflow:hidden"><div style="height:100%;width:' + Math.round(xong / tong * 100) + '%;background:#5CCB7A"></div></div>';
  for (var i = 0; i < tong; i++) r += '<svg viewBox="0 0 26 30" width="24" height="28" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="overflow:visible">' +
    CC_CUA.hinh([[3, 2], [17, 2], [23, 8], [23, 28], [3, 28]], 40 + i * 7, { to: i < xong ? '#5CCB7A' : '#fff', w: 1.8, bien: .5 }) + (i < xong ? CC_CUA.hinh([[7, 16], [11, 21], [19, 11]], 90 + i, { ho: 1, w: 2.4 }) : '') + '</svg>';
  return '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;margin:10px 0 8px">' + r + '</div>';
}
var BTB_NUT = 'flex:none;width:auto;min-height:44px;margin:0;padding:0 12px;border:0;border-radius:22px;background:#1F3FA8;color:#fff;font-size:14px;font-weight:700;white-space:nowrap;font-family:inherit;cursor:pointer';
var BTB_NHE = 'flex:none;width:auto;min-width:44px;min-height:44px;margin:0;padding:0 10px;border:1.5px solid #121619;border-radius:22px;background:#fffdf6;color:#121619;font-size:14px;font-weight:700;white-space:nowrap;font-family:inherit;cursor:pointer';
var BTB_GON = 5;
var BTB_XT = 'display:block;width:auto;min-height:44px;margin:2px 0 0;padding:0;border:0;background:none;color:#1F3FA8;font-size:15px;font-weight:700;text-decoration:underline;text-underline-offset:3px;font-family:inherit;cursor:pointer';
/* THUẦN: một món phải ghi giấy hôm nay. Đã ghi thì có dấu, chưa thì có nút xung phong. Tên dài thì nút xuống dòng dưới, sát phải. */
function btbMon(t, sua) {
  return '<div style="display:flex;flex-direction:row;flex-wrap:wrap;align-items:center;gap:4px 8px;min-height:48px;padding:4px 0;border-top:1.5px solid rgba(18,22,25,.18)"><span style="flex:1 1 ' + (!+t.xong && String(t.ten).length > (+sua ? 34 : 60) ? '100%' : '110px') + ';min-width:0;font-size:15px;line-height:1.3;overflow-wrap:anywhere">' + h(t.ten) +
    (+t.xong ? '' : t.nhan ? '<span style="display:block;font-size:13px;color:#3b434a">' + (+t.cua_toi ? 'Bạn đang nhận' : h(t.nhan) + ' đang nhận') + '</span>' : '') + '</span>' +
    (+t.xong ? '<span style="flex:none;font-size:14px;font-weight:700;color:#14683A">✓ Đã ghi</span>' :
      '<span style="flex:none;display:flex;flex-direction:row;gap:8px;margin-left:auto">' + (!t.nhan ? '<button type="button" data-btblam="' + h(t.ma) + '" aria-label="Xung phong ghi ' + h(t.ten) + '" style="' + BTB_NUT + '">Xung phong</button>' : +t.cua_toi ? '<button type="button" data-btbthoi="' + h(t.ma) + '" style="' + BTB_NHE + '">Thôi nhận</button>' : '') +
      (+sua ? '<button type="button" data-btbsua="' + h(t.ma) + '" aria-label="Xử lý món ' + h(t.ten) + '" style="' + BTB_NHE + '">⋯</button>' : '') + '</span>') + '</div>';
}
/* THUẦN: nút Xem thêm, Thu gọn của một danh sách trên tờ giấy bếp. */
function btbXemThem(khoa, con, mo) {
  return con > 0 ? '<button type="button" data-btbhet="' + h(khoa) + '" aria-expanded="' + (mo ? 'true' : 'false') + '" style="' + BTB_XT + '">' + (mo ? 'Thu gọn' : 'Xem thêm ' + con + ' món') + '</button>' : '';
}
/* THUẦN: danh sách chỉ để đọc: vài tên đầu trên một dòng chữ, bấm Xem thêm thì mỗi món một dòng. */
function btbDoc(khoa, tua, phu, ds, mo) {
  if (!ds.length) return '';
  return '<div style="margin-top:14px;font-size:16px;font-weight:700">' + h(tua) + ' · ' + ds.length + ' món</div><div style="font-size:14px;line-height:1.45;color:#3b434a">' + h(phu) + '</div>' +
    (mo ? '<div style="margin-top:4px">' + ds.map(function (t) { return '<div style="font-size:15px;line-height:1.35;padding:7px 0;border-top:1.5px solid rgba(18,22,25,.18);overflow-wrap:anywhere">' + h(t) + '</div>'; }).join('') + '</div>'
      : '<div style="font-size:15px;line-height:1.4;margin-top:4px;overflow-wrap:anywhere">' + h(ds.slice(0, 3).join('; ')) + '</div>') + btbXemThem(khoa, ds.length - 3, mo);
}
/* THUẦN: tờ giấy của một bếp: món phải ghi, bánh đếm số làm được, món không cần ghi. Danh sách tính từ Yêu cầu sản xuất, không chờ in giấy. tre: món hôm qua còn nộp được tới trưa nay.
   mo: {khoá: 1} các danh sách đang bày hết. */
function btbGiayBep(g, mo) {
  var tuan = g.tuan.map(function (x, i) {
    return '<span style="display:flex;flex-direction:column;align-items:center;gap:2px;flex:1;font-size:13px;font-weight:600"><svg viewBox="0 0 30 30" width="28" height="28" fill="none" stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="' + (x.du === 1 ? 'đủ giấy' : x.du === 0 ? (x.in ? 'chưa đủ giấy' : 'không tính') : 'chưa tới hạn') + '" style="overflow:visible">' +
      CC_CUA.hinh([[15, 3], [24, 7], [27, 15], [24, 24], [15, 27], [6, 24], [3, 15], [6, 7]], 130 + i * 9, { to: x.du === 1 ? '#FFD23F' : '#fff', tron: 1, w: 1.9, bien: .5 }) + (x.du === 1 ? CC_CUA.hinh([[9, 16], [13, 21], [21, 10]], 200 + i, { ho: 1, w: 2.4 }) : x.du === 0 && !x.in ? CC_CUA.hinh([[11, 15], [19, 15]], 230 + i, { ho: 1, w: 2 }) : x.du === 0 ? CC_CUA.hinh([[11, 11], [19, 19]], 210 + i, { ho: 1, w: 2 }) + CC_CUA.hinh([[19, 11], [11, 19]], 220 + i, { ho: 1, w: 2 }) : '') + '</svg>' + h(x.t) + '</span>';
  }).join('');
  var ph = g.phai || [], xong = ph.filter(function (t) { return +t.xong; }).length, can = +g.can, con = +g.con, kp = 'p|' + g.bep, kt = 't|' + g.bep, het = mo[kp], ds = het ? ph : ph.slice(0, BTB_GON);
  return btbDau(g.bep + ' · Giấy hôm nay') +
    (ph.length ? '<div style="font-size:24px;font-weight:700;line-height:1.2">Phải ghi ' + can + ' món</div>' + btbO(Math.min(xong, can), can) +
      '<div style="font-size:15px;font-weight:600;margin-bottom:6px">' + (!con ? 'Đủ rồi, cảm ơn cả bếp' : 'Đã ghi ' + xong + ', còn ' + con) + '</div>' +
      '<div style="font-size:14px;line-height:1.45;margin-bottom:8px;color:#3b434a">Ghi vào phiếu, sổ tay hay giấy trắng đều được, không cần chờ in. Ghi tên món, số cân từng thứ và mẻ ra bao nhiêu, rồi chụp gửi nhóm Zalo bếp. Hôm nay làm món khác thì ghi món đó, vẫn tính.</div>' +
      ds.map(function (t) { return btbMon(t, g.sua); }).join('') + btbXemThem(kp, ph.length - BTB_GON, het)
      : '<div style="font-size:18px;font-weight:700;line-height:1.3">' + (+g.chua ? 'Đang soạn danh sách món hôm nay. Mở lại sau vài phút.' : 'Hôm nay không có món nào phải ghi') + '</div>') +
    ((g.tre || []).length ? '<div style="margin-top:14px;font-size:16px;font-weight:700">Hôm qua còn thiếu · ' + (+g.tre_con) + ' món</div><div style="font-size:14px;line-height:1.45;color:#3b434a">Nộp trước 12 giờ trưa nay vẫn tính là đủ.</div>' + (mo[kt] ? g.tre : g.tre.slice(0, 3)).map(function (t) { return btbMon(t, g.sua); }).join('') + btbXemThem(kt, g.tre.length - 3, mo[kt]) : '') +
    btbDoc('b|' + g.bep, 'Bánh làm xong', 'Chỉ ghi số làm được và số hỏng.', g.banh || [], mo['b|' + g.bep]) +
    btbDoc('k|' + g.bep, 'Không cần ghi', 'Tuần này đã ghi, tới lượt vào ngày khác, hoặc đồ có sẵn trong tủ.', g.khong || [], mo['k|' + g.bep]) +
    '<div style="display:flex;flex-direction:row;gap:2px;margin:16px 0 6px">' + tuan + '</div><div style="font-size:15px;font-weight:600;line-height:1.45">' + h(g.cau) + '</div>';
}
var BTB_TOI_DA = 5;
/* THUẦN: cả bảng từ câu trả lời của bang_tin.lay. m: {het: bày mọi tờ, giay: {khoá: 1} danh sách đang bày hết} */
function btbBang(b, m) {
  var gb = (b.giay || []), ds = b.to || [], con = Math.max(1, BTB_TOI_DA - gb.length), an = m.het ? 0 : Math.max(0, ds.length - con), hien, lac;
  var to = gb.map(function (g, i) {
    return btbTo({ mau: 'vang', dinh: '#FF7F50', s: 7 + i * 13, nghieng: -.4, rong: 1, khoa: '', noi: btbGiayBep(g, m.giay) });
  }).concat((hien = an ? ds.slice(0, con) : ds, lac = btbToLac(hien), hien).map(function (x, i, het) {
    var le = het.length % 2 && i === het.length - 1;
    return btbTo({ mau: x.mau, dinh: x.dinh, s: 11 + i * 17, nghieng: le ? -.4 : [-.8, 1, -1.1, .7][i % 4], rong: le, lac: x.ma === lac ? +x.lac : 0, khoa: 'data-btbto="' + h(x.ma) + '"',
      noi: btbDau(x.nhan + (x.ai ? ' · ' + x.ai : '')) + (x.anh ? '<img src="' + h(x.anh) + '" alt="" loading="lazy" style="display:block;width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px;margin:4px 0 8px">' : '') + '<div style="font-size:16px;font-weight:700;line-height:1.35;overflow-wrap:anywhere">' + h(x.ten) + '</div>' +
        (x.chip ? '<div style="margin-top:8px">' + btbTt(x.chip, x.chip_mau) + '</div>' : '') + (x.tin ? (x.phu || x.html || x.viec ? '<div style="font-size:14px;font-weight:700;margin-top:8px;color:#1F3FA8;text-decoration:underline;text-underline-offset:3px">' + (+x.mon ? 'Bấm để xem món' : 'Bấm để đọc') + '</div>' : '')
          : x.phu ? '<div style="font-size:14px;line-height:1.45;margin-top:4px;color:#3b434a;overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden">' + h(x.phu) + '</div>' : '') });
  })).join('');
  var nut = (+b.thuong ? '<button type="button" data-btbthuong="1" style="' + BTB_NHE + '">Thưởng nộp giấy</button>' : '') + (+b.ghim ? '<button type="button" data-btbghim="1" style="' + BTB_NUT + '">Ghim tin</button>' : '');
  return BTB_LAC + '<div role="region" aria-label="Bảng thông báo" style="position:relative;margin:4px 0 18px;padding:0!important">' +
    btbKhung('#C98A5B', 5, 2.6, 2) + btbKhung('#F6DDB4', 8, 2, 13) +
    '<div style="position:relative;padding:26px 26px 20px"><h2 style="margin:0;font-size:20px;font-weight:700;color:#121619">Bảng thông báo</h2>' +
    (nut ? '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px;margin-top:10px">' + nut + '</div>' : '') + '</div>' +
    '<div style="position:relative;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:26px 12px;padding:0 24px 30px">' +
    (to || '<div style="grid-column:1/-1;font-size:15px;line-height:1.5;color:#121619">Hôm nay chưa có tin nào cho bạn.</div>') +
    (an ? '<button type="button" data-btbhet="" style="' + BTB_NHE + ';grid-column:1/-1;justify-self:center">Xem tất cả, còn ' + an + ' tờ</button>' : '') + '</div></div>';
}
/* Bấm thông báo trên điện thoại: /phan-he-nhan-su?mo=<tin> thì bảng tải xong mở luôn tin đó. */
var BTB_MO = null;
try { BTB_MO = vgbMoTuDiaChi(location.search, location.pathname, '/phan-he-nhan-su'); } catch (eBtbMo) { BTB_MO = null; }
var btbS = { kq: null, het: 0, giay: {}, lan: 0 };
function btbVe() {
  var o = document.getElementById('btbCho');
  if (o && btbS.kq) o.innerHTML = btbBang(btbS.kq, btbS);
}
async function btbTai() {
  var lan = ++btbS.lan, u = S.user;
  try {
    var kq = await api('vagabond.bang_tin.lay', {});
    if (lan !== btbS.lan || u !== S.user) return;
    btbS.kq = kq; btbS.u = u; btbVe();
    if (BTB_MO) { var mo = btbTo1('tin:' + BTB_MO); BTB_MO = null; if (mo) btbXemTin(mo); else toast('Thông báo này đã gỡ khỏi bảng.', 3000); }
  } catch (e) {
    var o = document.getElementById('btbCho');
    if (lan === btbS.lan && o && !btbS.kq) o.innerHTML = '<button type="button" class="btn gh" data-btbtai="1" style="min-height:48px;margin:4px 0 14px">Chưa tải được Bảng thông báo. Bấm để tải lại</button>';
  }
}
/* Khối giữ chỗ trong scrNhom. Đã có bảng của lần trước thì vẽ ngay, tải bản mới phía sau; đổi tài khoản thì bỏ bảng cũ. */
function btbKhoi() {
  if (btbS.u !== S.user) btbS = { kq: null, het: 0, giay: {}, lan: btbS.lan };
  return '<div id="btbCho" data-btb="1">' + (btbS.kq ? btbBang(btbS.kq, btbS) : '<div style="padding:14px 4px 18px;font-size:14px;color:#4b5563">Đang mở Bảng thông báo...</div>') + '</div>';
}
async function btbGoi(ham, tham, xong) {
  if (btbS.dang) return false;
  btbS.dang = 1; btbS.lan++;
  try {
    var kq = await api(ham, tham);
    if (btbS.kq) { if (kq.to) btbS.kq = kq; else if (kq.giay) btbS.kq.giay = kq.giay; }
    btbVe(); if (xong) toast(xong, 3000);
    return true;
  } catch (e) { toast(errMsg(e), 4000); btbTai(); return false; } finally { btbS.dang = 0; }
}
function btbTo1(ma) { return ((btbS.kq || {}).to || []).filter(function (x) { return x.ma === ma; })[0]; }
/* Một cú bấm trong bảng. Trả true khi đã xử lý. */
function btbBam(e) {
  var o = e.target.closest('#btbCho'), n;
  if (!o) return false;
  var DD = 'vagabond.giay_nop.danh_dau';
  if ((n = e.target.closest('[data-btbtai]'))) { btbTai(); return true; }
  if ((n = e.target.closest('[data-btblam]'))) { btbGoi(DD, { ma: n.getAttribute('data-btblam'), viec: 'nhan' }, 'Bạn đã nhận món này. Ghi xong thì chụp gửi nhóm Zalo bếp.'); return true; }
  if ((n = e.target.closest('[data-btbthoi]'))) { btbGoi(DD, { ma: n.getAttribute('data-btbthoi'), viec: 'thoi' }); return true; }
  if ((n = e.target.closest('[data-btbsua]'))) { btbSua(n.getAttribute('data-btbsua')); return true; }
  if ((n = e.target.closest('[data-btbhet]'))) { var b = n.getAttribute('data-btbhet'); if (b) btbS.giay[b] = btbS.giay[b] ? 0 : 1; else btbS.het = 1; btbVe(); return true; }
  if (e.target.closest('[data-btbghim]')) { btbGhim(null); return true; }
  if (e.target.closest('[data-btbthuong]')) { btbThuong(); return true; }
  if ((n = e.target.closest('[data-btbto]'))) {
    var x = btbTo1(n.getAttribute('data-btbto'));
    if (!x) return true;
    if (x.tin) btbXemTin(x); else if (x.mo && x.mo.go) vgbGo(x.mo.go); else vclMo(x.mo);
    return true;
  }
  return false;
}
function btbSua(ma) {
  sheet('Món này', [{ value: 'nop', label: 'Đã ghi rồi', phu: 'Dùng khi hệ thống không đọc được ảnh. App ghi lại tên bạn.' }, { value: 'bo', label: 'Hôm nay không làm món này', phu: 'Món được bỏ khỏi số phải ghi, cần ghi lý do.' }], '', async function (it) {
    var ly = '';
    if (it.value === 'bo') {
      ly = await promptSheet('Vì sao hôm nay không làm?', 'Ví dụ: còn đủ trong tủ');
      if (ly === null) return;
      if (!ly) return toast('Ghi lý do bỏ món này.', 3000);
    }
    btbGoi('vagabond.giay_nop.danh_dau', { ma: ma, viec: it.value, ly_do: ly }, it.value === 'bo' ? 'Đã bỏ món này.' : 'Đã đánh dấu là ghi rồi.');
  });
}
/* Hộp chung của bảng: tiêu đề, thân cuộn, nút chân. ve() trả {than, chan}; bam(e, hop) xử lý bấm. */
function btbHop(tua, ve, bam) {
  var ov = document.createElement('div'); ov.className = 'sh';
  ov.innerHTML = '<div class="shb" style="max-height:94%"><div class="shh"><b>' + h(tua) + '</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
    '<div data-than style="overflow:auto;flex:1 1 auto;min-height:0;padding:4px 16px 14px"></div><div data-chan style="padding:10px 16px calc(env(safe-area-inset-bottom,0px) + 12px);border-top:1px solid #f2f4f7"></div></div>';
  var hop = { dong: function () { ov.remove(); }, tim: function (q) { return ov.querySelector(q); }, song: function () { return ov.isConnected; },
    ve: function () { var v = ve(); ov.querySelector('[data-than]').innerHTML = v.than; ov.querySelector('[data-chan]').innerHTML = v.chan; } };
  document.body.appendChild(ov); hop.ve();
  ov.onclick = function (e) { if (e.target === ov || e.target.closest('.x')) return hop.hoiDong ? hop.hoiDong() : hop.dong(); bam(e, hop); };
  return hop;
}
/* Nội dung tin có định dạng: chỉ giữ các thẻ thanh soạn thảo tạo ra, bỏ mọi thứ khác (kể cả chữ dán từ Word, Zalo). Máy chủ lọc lại lần nữa. */
var BTB_THE = { P: 1, DIV: 1, BR: 1, B: 1, STRONG: 1, I: 1, EM: 1, U: 1, UL: 1, OL: 1, LI: 1, H3: 1, A: 1, IMG: 1, SPAN: 1 };
var BTB_MAUCHU = [['#121619', 'Đen'], ['#C0341D', 'Đỏ'], ['#1F3FA8', 'Xanh'], ['#14683A', 'Lục'], ['#8A4B00', 'Nâu']];
function btbSach(html) {
  var d = new DOMParser().parseFromString('<div>' + (html || '') + '</div>', 'text/html').body.firstChild;
  (function di(n) {
    Array.from(n.childNodes).forEach(function (c) {
      if (c.nodeType === 3) return;
      if (c.nodeType !== 1 || /^(SCRIPT|STYLE)$/.test(c.tagName)) return c.remove();
      di(c);
      var mau = (c.getAttribute('color') || c.style.color || ''), giua = c.style.textAlign === 'center', href = c.getAttribute('href') || '', src = c.getAttribute('src') || '';
      if (c.tagName === 'FONT' || c.tagName === 'EM') { var sp = document.createElement(c.tagName === 'EM' ? 'i' : 'span'); while (c.firstChild) sp.appendChild(c.firstChild); c.replaceWith(sp); c = sp; }
      if (!BTB_THE[c.tagName]) return c.replaceWith.apply(c, Array.from(c.childNodes));
      Array.from(c.attributes).forEach(function (a) { c.removeAttribute(a.name); });
      if (mau) { c.style.color = mau; if (!BTB_MAUCHU.some(function (m) { var t = document.createElement('i'); t.style.color = m[0]; return t.style.color === c.style.color; })) c.style.color = ''; }
      if (giua) c.style.textAlign = 'center';
      if (c.tagName === 'A' && /^(https?:\/\/|\/(?![\/\\]))/.test(href)) { c.setAttribute('href', href); c.setAttribute('target', '_blank'); c.setAttribute('rel', 'noopener'); }
      if (c.tagName === 'IMG') { if (/^\/files\//.test(src)) c.setAttribute('src', src); else c.remove(); }
    });
  })(d);
  return d.innerHTML;
}
/* Kiểu chữ dùng chung cho ô soạn và màn đọc, để soạn thế nào người đọc thấy y vậy. */
var BTB_CSS = '<style>.btbnd{font-size:16px;line-height:1.6;color:#121619;overflow-wrap:anywhere}.btbnd p,.btbnd div{margin:0 0 10px}.btbnd h3{font-size:20px;line-height:1.35;font-weight:700;margin:14px 0 6px}.btbnd ul,.btbnd ol{margin:0 0 10px;padding-left:24px}.btbnd ul{list-style:disc}.btbnd ol{list-style:decimal}.btbnd li{margin:0 0 4px;display:list-item}.btbnd a{color:#1F3FA8;text-decoration:underline}.btbnd img{display:block;max-width:100%;height:auto;border-radius:12px;margin:8px 0}.btbnd b,.btbnd strong{font-weight:700}.btbnd i{font-style:italic}.btbsoan:empty:before{content:attr(data-goi);color:#6b7280}.btbsoan:focus{outline:none}</style>';
/* THUẦN: thân màn đọc đủ một tin. Việc phải làm đứng trên cùng, trước cả nội dung. x: ten, html hoặc phu, boi, ai, den, viec, han */
function btbDocTin(x) {
  return BTB_CSS + '<div style="font-size:24px;font-weight:700;line-height:1.3;overflow-wrap:anywhere">' + h(x.ten) + '</div>' +
    '<div style="font-size:14px;line-height:1.5;margin:6px 0 14px;color:#4b5563">' + h(x.boi) + (x.luc ? ' · ' + h(x.luc) : '') + ' · ' + h(x.ai) + '</div>' +
    (x.viec ? '<div style="background:#FFF3BF;border-radius:14px;padding:12px 14px;margin-bottom:14px"><div style="font-size:14px;font-weight:700;color:#3b434a">Việc cần làm' + (x.han ? ' · Xong trước hết ngày ' + dmy(x.han) : '') + '</div><div style="font-size:18px;font-weight:700;line-height:1.4;margin-top:3px;overflow-wrap:anywhere">' + h(x.viec) + '</div>' + (x.chip ? '<div style="margin-top:8px">' + btbTt(x.chip, x.chip_mau) + '</div>' : '') + '</div>' : '') +
    (x.man && x.ten_man ? '<button type="button" class="btn" data-moman="1" style="margin:0 0 14px;min-height:48px">Mở ' + h(x.ten_man) + '</button>' : '') +
    (x.html ? '<div class="btbnd">' + btbSach(x.html) + '</div>' : x.phu ? '<div class="btbnd" style="white-space:pre-line">' + h(x.phu) + '</div>' : '') +
    (x.hoi ? '<div style="border-top:1.5px solid #e4e7ec;margin-top:14px;padding-top:12px;font-size:15px;line-height:1.5"><b>Bạn hỏi:</b> ' + h(x.hoi) + '<br>' + (x.dap ? '<b>Trả lời:</b> ' + h(x.dap) : '<span style="color:#4b5563">Đang chờ người đăng trả lời.</span>') + '</div>' : '') +
    '<div style="font-size:14px;line-height:1.5;margin-top:16px;color:#4b5563">Tự gỡ khỏi bảng sau ngày ' + dmy(x.den) + '</div>';
}
function btbXemTin(x) {
  if (+x.mon) return btbXemMon(x);
  var xin = !+x.cua_minh, moi = x;
  btbHop(x.nhan, function () {
    x = moi;
    var hoi = '<button type="button" class="btn gh" data-hoi1="1" style="margin:0;min-height:48px;flex:1;padding:0 8px">Chưa rõ, hỏi lại</button>';
    return { than: btbDocTin(x) + (+x.go ? '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px;margin-top:14px"><button type="button" data-ai1="1" style="' + BTB_NHE + '">Ai đã đọc, đã làm</button><button type="button" data-sua1="1" style="' + BTB_NHE + '">Sửa</button><button type="button" data-go1="1" style="' + BTB_NHE + '">Gỡ khỏi bảng</button></div>' : ''),
      chan: '<div style="display:flex;flex-direction:row;gap:8px">' + (!xin ? '<button type="button" class="btn" data-dong="1" style="margin:0;min-height:48px;flex:1">Đóng</button>'
        : !x.viec ? hoi + '<button type="button" class="btn" data-dong="1" style="margin:0;min-height:48px;flex:1">Đã hiểu</button>'
        : +x.xong ? '<button type="button" class="btn gh" data-chua1="1" style="margin:0;min-height:48px;flex:1;padding:0 8px">Bấm nhầm, chưa xong</button><button type="button" class="btn" data-dong="1" style="margin:0;min-height:48px;flex:1">Đóng</button>'
        : hoi + '<button type="button" class="btn" data-xong1="1" style="margin:0;min-height:48px;flex:1;padding:0 8px">Đã làm xong</button>') + '</div>' };
  }, async function (e, hop) {
    var t = function (q) { return e.target.closest('[data-' + q + ']'); };
    if (t('dong')) return hop.dong();
    if (t('ai1')) return btbTheoDoi(x);
    if (t('moman')) { hop.dong(); return vgbGo(x.man); }
    if (t('sua1')) { hop.dong(); return btbGhim(x); }
    if (t('go1')) { if (await confirmSheet('Gỡ thông báo này?', 'Mọi người không còn thấy trên bảng. Muốn hiện lại thì phải soạn tin mới.', 'Gỡ khỏi bảng', true) && await btbGoi('vagabond.bang_tin.go', { ma: x.tin }, 'Đã gỡ tin.')) hop.dong(); return; }
    if (t('xong1') || t('chua1')) {
      var xong = !!t('xong1');
      if (await btbGoi('vagabond.bang_tin.tra', { ma: x.tin, viec: xong ? 'xong' : 'chua' }, xong ? 'Đã ghi là làm xong.' : 'Đã đổi lại là chưa xong.')) { if (xong) hop.dong(); else { moi = btbTo1(x.ma) || x; hop.ve(); } }
      return;
    }
    if (t('hoi1')) {
      var c = await promptSheet('Bạn chưa rõ chỗ nào?', 'Ví dụ: Bếp Baker có phải dự không');
      if (c && await btbGoi('vagabond.bang_tin.tra', { ma: x.tin, viec: 'hoi', chu: c }, 'Đã gửi câu hỏi tới người đăng.') && hop.song()) { moi = btbTo1(x.ma) || x; hop.ve(); }
    }
  });
  if (xin && !+x.xem) api('vagabond.bang_tin.xem', { ma: x.tin }).then(function () {
    var c = btbTo1(x.ma);
    if (!c) return;
    c.xem = 1; if (+c.lac === 1) c.lac = 0; if (!c.viec) c.chip = '';
    btbVe();
  }, function () { /* Chưa ghi được là đã đọc thì tờ còn lắc, lần mở sau ghi lại. */ });
}
/* Mở thẳng một thẻ từ màn khác: sang Nhân sự, bảng tải xong thì mở thẻ. */
function btbMoThe(tin) { BTB_MO = tin; return vgbGo('NS'); }
/* THUẦN: thẻ món: hình, mã và giá từng size, thành phần. d: kết quả vagabond.mon_moi.the. */
function btbTheMon(d) {
  var m = d.mon, hang = function (t, v) { return '<div style="display:flex;flex-direction:row;gap:12px;padding:10px 0;border-top:1px solid #e4e7ec"><div style="flex:0 0 92px;font-size:14px;color:#4b5563">' + t + '</div><div style="flex:1;min-width:0;font-size:16px;line-height:1.45;overflow-wrap:anywhere">' + v + '</div></div>'; };
  return (m.anh ? '<img src="' + h(m.anh) + '" alt="' + h(m.ten) + '" style="display:block;width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:14px;margin:4px 0 12px">' : '') +
    '<div style="font-size:24px;font-weight:700;line-height:1.3;overflow-wrap:anywhere">' + h(m.ten) + '</div><div style="font-size:14px;color:#4b5563;margin:4px 0 12px">' + h(m.nhom) + '</div>' +
    hang('Mở bán', '<b>' + dmy(d.ngay_ban) + '</b>' + (+d.doi_ngay ? ' <button type="button" data-mngay="1" style="' + BTB_NHE + ';margin-left:8px">Dời ngày</button>' : '')) +
    hang('Mã và giá', m.sizes.map(function (s) { return '<div style="margin-bottom:6px"><b style="white-space:nowrap">' + h(s.ma) + '</b><br><span>' + (m.sizes.length > 1 ? h(s.ngan) + ' · ' : '') + (+s.gia ? money(s.gia) + ' đ' : 'chưa có giá') + '</span></div>'; }).join('') || 'Chưa có mã') +
    hang('Thành phần', m.thanh_phan ? h(m.thanh_phan.split('; ').join(', ')) : 'Phiếu đề xuất chưa ghi thành phần.');
}
/* THUẦN: các bước của một việc mở bán. Việc của người đang xem thì bày đủ bước và nút; việc của người khác cùng bộ phận thì gập lại. */
var BTB_DAU = { xong: ['#14683A', '#e7f6ec', '&#10003;', 'Xong'], thieu: ['#C0341D', '#fdecea', '!', 'Còn phải làm'], xem: ['#4b5563', '#eef1f5', '&#8226;', 'Cần xem'] };
function btbBuoc(v) {
  var ds = v.buoc || [], con = ds.filter(function (b) { return b.tt === 'thieu'; }).length, chinh = -1;
  if (!ds.length) return '';
  ds.forEach(function (b, i) { if (chinh < 0 && b.tt === 'thieu' && b.nut) chinh = i; });
  var than = ds.map(function (b, i) {
    var d = BTB_DAU[b.tt] || BTB_DAU.xem;
    return '<div style="display:flex;flex-direction:row;gap:10px;padding:10px 0;border-top:1px solid #e4e7ec"><span role="img" aria-label="' + d[3] + '" style="flex:0 0 24px;height:24px;border-radius:12px;background:' + d[1] + ';color:' + d[0] + ';font-size:14px;font-weight:800;line-height:24px;text-align:center">' + d[2] + '</span>' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:600;line-height:1.4;overflow-wrap:anywhere">' + h(b.chu) + '</div>' + (b.phu && b.tt !== 'xong' ? '<div style="font-size:14px;line-height:1.5;color:#3b434a;overflow-wrap:anywhere;white-space:pre-line">' + h(b.phu) + '</div>' : '') +
      (b.nut && b.mo ? '<button type="button" data-mb="' + i + '" data-mm="' + h(v.ma) + '" style="' + (i === chinh ? BTB_NUT : BTB_NHE) + ';margin-top:8px">' + h(b.nut) + '</button>' : '') + '</div></div>';
  }).join('');
  return +v.cua_toi ? '<div style="margin-top:8px">' + than + '</div>' : '<details style="margin-top:4px"><summary style="min-height:44px;display:flex;align-items:center;font-size:14px;font-weight:700;color:#1F3FA8;cursor:pointer">' + (con ? 'Xem ' + con + ' bước còn phải làm' : 'Xem các bước') + '</summary>' + than + '</details>';
}
/* Nút của một bước: đóng thẻ rồi mở đúng phiếu, hoặc phiếu mới điền sẵn món. Quyền do màn đó tự kiểm. */
async function btbMoBuoc(m, hop, moi) {
  if (m.k === 'chep') { try { await navigator.clipboard.writeText(m.chu); toast('Đã chép. Mở app giao hàng rồi dán vào.', 3000); } catch (e) { toast('Máy không cho chép. Chọn chữ trên thẻ món rồi chép tay.', 4000); } return; }
  if (m.k === 'anh') return rndXemAnh(m.url);
  if (m.k === 'web') return window.open('/bien-tap-web?banh=' + encodeURIComponent(m.khoa || ''), '_blank', 'noopener');
  if (m.k === 'bai_moi') {
    busy(1);
    try { m = { k: 'bai', ma: (await api('vagabond.mon_moi_buoc.soan_bai', { ma: m.ma })).ma }; busy(0); } catch (e) { busy(0); return toast(errMsg(e), 5000); }
  }
  if (m.k === 'an_toan') return dxmXacNhanAt(m, moi);
  hop.dong();
  if (m.k === 'dxct') return dxMo(m.ma);
  if (m.k === 'dxct_moi') return dxMoi({ ten_banh: m.ten, sizes: m.sizes });
  if (m.k === 'san_xuat') return go(function () { return scrMRView(m.ma, typeOf('Manufacture')); });
  if (m.k === 'xin_banh') return moPhieuSan('Manufacture', m.mon.map(function (x) { return { item_code: x }; }), { schedule_date: m.ngay, note: +m.chup ? '' : 'Bánh cho cả ca nếm thử món mới' }, +m.chup);
  if (m.k === 'mua') return moPhieuSan('Purchase', m.mon.map(function (x) { return { item_code: x.ma, qty: +x.sl, uom: x.dvt, trong: +x.sl > 0 ? 0 : 1 }; }), { schedule_date: m.ngay });
  if (m.k === 'bai') return go(function () { return scrBaiDangSoan(m.ma); });
  if (m.k === 'brief') return go(function () { return scrBrfXem(m.ma); });
  if (m.k === 'brief_moi') return brfMoi(m.san);
  if (m.k === 'xuat_nem') return xktNbMoi({ mucDich: 'dao_tao', ghiChu: 'Nếm thử món mới ' + m.ten });
  if (m.k === 'pu') return go(scrPU);
  if (m.k === 'man') return vgbGo(m.man);
}
/* THUẦN: việc mở bán của các bộ phận. Việc của người đang xem lên đầu. */
function btbViecMon(d) {
  return '<div style="display:flex;flex-direction:row;align-items:baseline;gap:8px;margin:20px 0 2px"><div style="flex:1;font-size:18px;font-weight:700">Việc để mở bán</div><div style="font-size:14px;color:#4b5563">Xong ' + d.xong + ' / ' + d.viec.length + '</div></div>' +
    d.viec.slice().sort(function (a, b) { return (+b.cua_toi || 0) - (+a.cua_toi || 0); }).map(function (v) {
      var nut = (+v.hen ? ['<button type="button" data-mv="bo" data-mm="' + h(v.ma) + '" style="' + BTB_NHE + '">Không cần</button>'] : +v.lam && !+v.xong && !v.bo ? (!+v.may ? ['<button type="button" data-mv="xong" data-mm="' + h(v.ma) + '" style="' + BTB_NUT + '">Đã xong</button>'] : []).concat(+v.nhan ? ['<button type="button" data-mv="nhan" data-mm="' + h(v.ma) + '" style="' + BTB_NHE + '">Nhận việc này</button>'] : [])
        .concat(+v.giao ? ['<button type="button" data-mv="giao" data-mm="' + h(v.ma) + '" style="' + BTB_NHE + '">Giao cho</button>'] : []).concat(['<button type="button" data-mv="bo" data-mm="' + h(v.ma) + '" style="' + BTB_NHE + '">Không cần</button>'])
        : +v.lam && (+v.xong || v.bo) ? ['<button type="button" data-mv="lai" data-mm="' + h(v.ma) + '" style="' + BTB_NHE + '">Bấm nhầm</button>'] : []).join('');
      return '<div style="padding:12px 0;border-bottom:1px solid #e4e7ec' + (+v.cua_toi ? ';background:#FFF3BF;margin:0 -8px;padding:12px 8px;border-radius:12px' : '') + '"><div style="display:flex;flex-direction:row;align-items:flex-start;gap:8px"><div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:600;line-height:1.35">' + h(v.ten) + '</div>' +
        '<div style="font-size:14px;line-height:1.45;color:#4b5563">' + h(v.bo_phan) + (v.ai ? ' · ' + h(v.ai) : '') + (v.bo ? ' · ' + h(v.bo) : '') + '</div></div>' + (BTB_CHIP[v.chip_mau] ? btbTt(v.chip, v.chip_mau) : '<span style="font-size:13px;font-weight:700;color:#4b5563;padding:3px 0">' + h(v.chip) + '</span>') + '</div>' +
        (+v.cua_toi || +v.hen || (+v.lam && !+v.xong && !v.bo) ? btbBuoc(v) + '<div style="font-size:14px;line-height:1.45;margin-top:8px;color:#3b434a">' + h(v.cach) + '</div>' : '') + (nut ? '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px;margin-top:8px">' + nut + '</div>' : '') + '</div>';
    }).join('');
}
/* Màn con của scrNhom: thẻ một món mới trên Bảng thông báo, kèm việc mở bán của các bộ phận. */
async function btbXemMon(x) {
  var d, ham = 'vagabond.mon_moi.', xin = !+x.cua_minh;
  busy(1);
  try { d = await api(ham + 'the', { ma: x.tin }); } catch (e) { busy(0); return toast(errMsg(e), 4000); }
  busy(0);
  btbHop('Món mới', function () {
    x = btbTo1(x.ma) || x;
    return { than: btbTheMon(d) + (x.hoi ? '<div style="border-top:1px solid #e4e7ec;padding:12px 0;font-size:15px;line-height:1.5"><b>Bạn hỏi:</b> ' + h(x.hoi) + '<br>' + (x.dap ? '<b>Trả lời:</b> ' + h(x.dap) : '<span style="color:#4b5563">Đang chờ người đề xuất trả lời.</span>') + '</div>' : '') + btbViecMon(d) +
      (+x.go ? '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px;margin-top:16px"><button type="button" data-ai1="1" style="' + BTB_NHE + '">Ai đã thuộc món</button><button type="button" data-go1="1" style="' + BTB_NHE + '">Gỡ khỏi bảng</button></div>' : ''),
      chan: '<div style="display:flex;flex-direction:row;gap:8px">' + (!xin ? '<button type="button" class="btn" data-dong="1" style="margin:0;min-height:48px;flex:1">Đóng</button>'
        : '<button type="button" class="btn gh" data-hoi1="1" style="margin:0;min-height:48px;flex:1;padding:0 8px">Chưa rõ, hỏi lại</button>' + (+x.xong ? '<button type="button" class="btn" data-dong="1" style="margin:0;min-height:48px;flex:1">Đã thuộc món</button>'
          : +d.sai_nay ? '<button type="button" class="btn" data-dong="1" style="margin:0;min-height:48px;flex:1;padding:0 8px">Mai trả lời lại</button>' : '<button type="button" class="btn" data-ba="1" style="margin:0;min-height:48px;flex:1;padding:0 8px">Trả lời 3 câu hỏi</button>')) + '</div>' };
  }, async function (e, hop) {
    var t = function (q) { return e.target.closest('[data-' + q + ']'); }, n = t('mv');
    if (t('dong')) return hop.dong();
    if (t('ai1')) return btbTheoDoi(x);
    if (t('go1')) { if (await confirmSheet('Gỡ thẻ món này?', 'Mọi người không còn thấy thẻ, và hệ thống thôi nhắc các việc mở bán của món.', 'Gỡ khỏi bảng', true) && await btbGoi('vagabond.bang_tin.go', { ma: x.tin }, 'Đã gỡ thẻ.')) hop.dong(); return; }
    if (t('ba')) { hop.dong(); return puMoMon(x.tin); }
    if (t('hoi1')) { var c = await promptSheet('Bạn chưa rõ chỗ nào?', 'Ví dụ: bánh này để ngoài được bao lâu'); if (c && await btbGoi('vagabond.bang_tin.tra', { ma: x.tin, viec: 'hoi', chu: c }, 'Đã gửi câu hỏi tới người đề xuất.') && hop.song()) hop.ve(); return; }
    var goi = async function (f, tham, xong, noi) { busy(1); try { d = await api((noi || ham) + f, tham); busy(0); if (hop.song()) hop.ve(); toast(xong, 3000); } catch (er) { busy(0); toast(errMsg(er), 4000); } };
    if (t('mngay')) return pickDate(d.ngay_ban, function (v) { if (v && v !== d.ngay_ban) goi('doi_ngay', { ma: x.tin, ngay: v }, 'Đã dời ngày mở bán. Hạn các việc chưa xong tính lại theo ngày mới.'); }, 'Ngày mở bán');
    if ((n = t('mb') || n) && n.hasAttribute('data-mb')) {
      var b = d.viec.filter(function (v) { return v.ma === n.getAttribute('data-mm'); })[0].buoc[+n.getAttribute('data-mb')].mo;
      return b.k === 'dua_web' ? goi('dua_web', { ma: b.ma }, 'Đã đưa vào trình biên tập web. Giờ tải ảnh, viết mô tả.', 'vagabond.mon_moi_buoc.') : btbMoBuoc(b, hop, function (k) { d = k; hop.ve(); });
    }
    if (!n) return;
    var viec = n.getAttribute('data-mv'), ma = n.getAttribute('data-mm');
    if (viec === 'giao') {
      var ds;
      try { ds = await api(ham + 'nguoi_giao', { ma: ma }); } catch (er) { return toast(errMsg(er), 4000); }
      if (!ds.length) return toast('Bộ phận này chưa có ai có tài khoản app.', 3000);
      return sheet('Giao cho ai', ds.map(function (r) { return { value: r.ma, label: r.ten }; }), '', function (it) { goi('giao', { ma: ma, nguoi: it.value }, 'Đã giao và báo cho ' + it.label + '.'); }, ds.length > 7);
    }
    var ly = '';
    if (viec === 'bo') { ly = await promptSheet('Vì sao món này không cần việc này?', 'Ví dụ: món chỉ bán tại quầy'); if (ly === null) return; if (!ly) return toast('Ghi lý do.', 3000); }
    goi('lam', { ma: ma, viec: viec, ly_do: ly }, { xong: 'Đã ghi là xong.', nhan: 'Bạn đã nhận việc này.', bo: 'Đã bỏ việc này.', lai: 'Đã đổi lại là chưa xong.' }[viec]);
  });
  if (xin && !+x.xem) api('vagabond.bang_tin.xem', { ma: x.tin }).then(function () { var c = btbTo1(x.ma); if (c) c.xem = 1; }, function () { /* Lần mở sau ghi lại. */ });
}
/* Màn con của scrNhom: người đăng xem ai chưa đọc, chưa làm, đang hỏi; nhắc đúng những người đó. */
async function btbTheoDoi(x) {
  var d, loc = 'no', ham = 'vagabond.bang_tin.';
  try { d = await api(ham + 'theo_doi', { ma: x.tin }); } catch (e) { return toast(errMsg(e), 4000); }
  var no = function (r) { return !+r.xem || (d.viec && !+r.xong); }, hoi = function (r) { return !!r.hoi; }, roi = function (r) { return !no(r); };
  btbHop('Ai đã đọc, đã làm', function () {
    var LOC = { no: no, hoi: hoi, xong: roi }, ds = d.dong.filter(LOC[loc]), n = function (k) { return d.dong.filter(LOC[k]).length; };
    var so = function (a, chu) { return '<div style="flex:1;background:#f4f6fb;border-radius:14px;padding:10px 12px"><div style="font-size:24px;font-weight:700">' + a + '<span style="font-size:15px;font-weight:600;color:#4b5563"> / ' + d.tong + '</span></div><div style="font-size:14px;color:#4b5563">' + chu + '</div></div>'; };
    return { than: '<div style="font-size:17px;font-weight:700;line-height:1.35;margin-bottom:10px">' + h(x.ten) + '</div><div style="display:flex;flex-direction:row;gap:8px;margin-bottom:12px">' + so(d.xem, 'đã đọc') + (d.viec ? so(d.xong, 'đã làm xong') : '') + '</div>' +
      btbHang([['no', d.viec ? 'Chưa xong' : 'Chưa đọc'], ['hoi', 'Có hỏi'], ['xong', d.viec ? 'Đã xong' : 'Đã đọc']].map(function (k) { return btbChip('data-tl="' + k[0] + '"', k[1] + ' ' + n(k[0]), loc === k[0]); }).join('')) +
      '<div style="margin-top:6px">' + (ds.map(function (r) {
        var tt = !+r.xem ? ['Chưa đọc', 'do'] : d.viec && !+r.xong ? ['Đã đọc, chưa làm', 'vang'] : [d.viec ? 'Đã làm xong' : 'Đã đọc', 'xanh'];
        return '<div style="padding:10px 0;border-bottom:1px solid #e4e7ec"><div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0"><div style="font-size:16px;font-weight:600;overflow-wrap:anywhere">' + h(r.ten) + '</div><div style="font-size:13px;color:#4b5563">' + h(r.bo_phan) + '</div></div>' + btbTt(tt[0], tt[1]) + '</div>' +
          (r.hoi ? '<div style="font-size:15px;line-height:1.45;margin-top:6px"><b>Hỏi:</b> ' + h(r.hoi) + (r.dap ? '<br><b>Trả lời:</b> ' + h(r.dap) : '') + '</div>' + (r.dap ? '' : '<button type="button" data-dap="' + h(r.u) + '" style="' + BTB_NHE + ';margin-top:8px">Trả lời</button>') : '') + '</div>';
      }).join('') || '<div style="font-size:15px;padding:16px 0;color:#4b5563">Không có ai trong mục này.</div>') + '</div>' +
      (+d.khong_tk ? '<div style="font-size:14px;line-height:1.5;margin-top:12px;color:#4b5563">Còn ' + d.khong_tk + ' nhân viên chưa có tài khoản app nên không nhận được, cần báo trực tiếp.</div>' : ''),
      chan: n('no') ? '<button type="button" class="btn" data-nhac1="1" style="margin:0;min-height:48px">Nhắc ' + n('no') + ' người ' + (d.viec ? 'chưa xong' : 'chưa đọc') + '</button>' : '<button type="button" class="btn" data-dong="1" style="margin:0;min-height:48px">Đóng</button>' };
  }, async function (e, hop) {
    var n;
    if (e.target.closest('[data-dong]')) return hop.dong();
    if ((n = e.target.closest('[data-tl]'))) { loc = n.getAttribute('data-tl'); return hop.ve(); }
    try {
      if ((n = e.target.closest('[data-dap]'))) {
        var c = await promptSheet('Trả lời câu hỏi', 'Người hỏi nhận trên điện thoại');
        if (!c) return;
        d = await api(ham + 'dap', { ma: x.tin, nguoi: n.getAttribute('data-dap'), chu: c });
        if (hop.song()) hop.ve();
        return toast('Đã gửi câu trả lời.', 3000);
      }
      if (!(n = e.target.closest('[data-nhac1]')) || n.disabled) return;
      n.disabled = true;
      var kq = await api(ham + 'nhac', { ma: x.tin });
      toast(+kq.gui ? 'Đã nhắc ' + kq.gui + ' người.' + (+kq.vua ? ' ' + kq.vua + ' người vừa được nhắc trong 3 giờ qua.' : '') : 'Mọi người chưa xong đều vừa được nhắc trong 3 giờ qua.', 4000);
    } catch (er) { toast(errMsg(er), 4000); }
    if (n) n.disabled = false;
  });
}
function btbChip(attr, chu, dang) {
  return '<button type="button" ' + attr + ' aria-pressed="' + !!dang + '" style="min-height:44px;width:auto;margin:0;padding:0 14px;border-radius:99px;border:' + (dang ? '2px solid #1F3FA8;background:#eaf0ff' : '1.5px solid #d0d5dd;background:#fff') + ';color:#121619;font:inherit;font-size:14px;font-weight:600;cursor:pointer">' + h(chu) + '</button>';
}
function btbNhom(tua, noi) { return '<div style="font-size:14px;font-weight:700;margin:14px 0 6px">' + h(tua) + '</div>' + noi; }
function btbHang(noi) { return '<div style="display:flex;flex-direction:row;flex-wrap:wrap;gap:8px">' + noi + '</div>'; }
var BTB_THU = ['Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy', 'Chủ Nhật'];
/* THUẦN: thanh định dạng của ô soạn. */
function btbThanh() {
  var v = function (d) { return '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#121619" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>'; };
  var ds = [['bold', 'Chữ đậm', '<b style="font-weight:800">B</b>'], ['italic', 'Chữ nghiêng', '<i style="font-style:italic">I</i>'], ['underline', 'Gạch chân', '<u style="text-decoration:underline;text-underline-offset:3px">U</u>'],
    ['to', 'Dòng chữ to', '<span style="font-size:15px">T</span><span style="font-size:22px">T</span>'], ['mau', 'Màu chữ', '<span style="border-bottom:4px solid #C0341D;line-height:1.05">A</span>'], ['giua', 'Căn giữa', v('<path d="M4 6h16M7 12h10M4 18h16"/>')],
    ['insertUnorderedList', 'Danh sách chấm', v('<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>')],
    ['insertOrderedList', 'Danh sách số', v('<path d="M10 6h10M10 12h10M10 18h10M4 4.5l1.5-1V9M3.5 14.2c.6-1.6 3-1.2 2.6.4-.3 1-1.6 1.7-2.6 3.4h2.9"/>')],
    ['link', 'Gắn liên kết', v('<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>')],
    ['anh', 'Thêm hình', v('<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="8.5" cy="9.5" r="1.5"/><path d="M4 18l5.5-5 4 3.5L16 14l4 4"/>')], ['undo', 'Hoàn tác', v('<path d="M8 5L4 9l4 4M4 9h10a6 6 0 0 1 0 12h-3"/>')], ['redo', 'Làm lại', v('<path d="M16 5l4 4-4 4M20 9H10a6 6 0 0 0 0 12h3"/>')]];
  return '<div role="toolbar" aria-label="Định dạng chữ" data-thanh="1" style="display:grid;grid-template-columns:repeat(' + (window.innerWidth >= 700 ? 12 : 6) + ',minmax(0,1fr));background:#f4f6fb;border-bottom:1.5px solid #d0d5dd;border-radius:12px 12px 0 0;padding:4px">' + ds.map(function (x) {
    return '<button type="button" data-dd="' + x[0] + '" aria-label="' + x[1] + '" title="' + x[1] + '" aria-pressed="false" style="display:flex;flex-direction:row;align-items:center;justify-content:center;min-height:44px;width:100%;margin:0;padding:0;border:0;border-radius:8px;background:none;color:#121619;font-family:inherit;font-size:19px;font-weight:600;cursor:pointer">' + x[2] + '</button>';
  }).join('') + '</div><div data-hangmau hidden style="background:#f4f6fb;border-bottom:1.5px solid #d0d5dd;padding:4px 8px"><div style="display:flex;flex-direction:row;gap:4px">' + BTB_MAUCHU.map(function (m) {
    return '<button type="button" data-dm="' + m[0] + '" aria-label="Chữ ' + m[1].toLowerCase() + '" style="flex:1;min-height:44px;margin:0;padding:0;border:0;background:none;font-family:inherit;font-size:15px;font-weight:700;color:' + m[0] + ';cursor:pointer">' + m[1] + '</button>';
  }).join('') + '</div></div>';
}
/* Màn con của scrNhom: soạn một thông báo rồi ghim lên Bảng thông báo. cu: tin đang có thì mở ra để sửa. */
async function btbGhim(cu) {
  var k;
  try { k = await api('vagabond.bang_tin.khung_ghim', {}); } catch (e) { return toast(errMsg(e), 4000); }
  var f = Object.assign({ loai: 'chung', pham_vi: +k.cong_ty ? 'cong_ty' : 'bo_phan', bo_phan: k.bo_phan.length === 1 ? k.bo_phan[0].ma : '', nguoi: '', bao: 1, han: '', den_ngay: addDays(today(), 7), thu: {}, man: '' }, cu && cu.sua);
  /* Màn cần mở: các ô người soạn đang có trên app, tên đúng như trên màn. */
  vgbDocNhanHub();
  var man = Object.keys(VGB_HUB).filter(function (x) { return VGB_HUB[x].ten && Object.keys(VGB_DUONG).some(function (s) { return VGB_DUONG[s] === x; }); }).map(function (x) { return { value: x, label: VGB_HUB[x].ten, phu: VGB_HUB[x].mo }; });
  function tenMan() { return (man.filter(function (x) { return x.value === f.man; })[0] || {}).label || (f.man && cu ? cu.ten_man : '') || ''; }
  function ten(ds, ma) { return (ds.filter(function (x) { return x.ma === ma; })[0] || {}).ten || ''; }
  /* Phần chọn vẽ lại mỗi lần bấm; tiêu đề và ô soạn đứng yên để không mất con trỏ, không đứt bộ gõ tiếng Việt. */
  function tuy() {
    var bp = ten(k.bo_phan, f.bo_phan), ng = ten(k.nguoi, f.nguoi);
    return btbNhom('Nút mở thẳng màn cần làm', '<button type="button" class="btn gh" data-gman="1" style="margin:0;min-height:48px">' + h(tenMan() || 'Chọn màn') + '</button>') + btbNhom('Ai nhận', btbHang((+k.cong_ty ? btbChip('data-gp="cong_ty"', 'Cả công ty', f.pham_vi === 'cong_ty') : '') + btbChip('data-gp="bo_phan"', 'Một bộ phận', f.pham_vi === 'bo_phan') + btbChip('data-gp="nguoi"', 'Một nhân viên', f.pham_vi === 'nguoi'))) +
      (f.pham_vi === 'bo_phan' ? '<button type="button" class="btn gh" data-gbp="1" style="margin:8px 0 0;min-height:48px">' + h(bp || 'Chọn bộ phận') + '</button>' : '') +
      (f.pham_vi === 'nguoi' ? '<button type="button" class="btn gh" data-gng="1" style="margin:8px 0 0;min-height:48px">' + h(ng || 'Chọn nhân viên') + '</button>' : '') +
      '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;margin-top:14px"><div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">Báo lên điện thoại</div><div style="font-size:13px;line-height:1.45;color:#4b5563">' + (f.bao ? 'Người nhận thấy tiêu đề trên màn hình khoá, bấm vào là mở thông báo.' : 'Chỉ hiện trên Bảng thông báo ở Nhân sự.') + '</div></div>' + kmCongTac('data-gbao="1"', f.bao, 'Báo lên điện thoại') + '</div>' +
      btbNhom('Hiện lúc nào', btbHang(btbChip('data-gl="chung"', 'Mỗi ngày', f.loai === 'chung') + btbChip('data-gl="nhac"', 'Theo thứ trong tuần', f.loai === 'nhac'))) +
      (f.loai === 'nhac' ? '<div style="height:8px"></div>' + btbHang(BTB_THU.map(function (t, i) { return btbChip('data-gt="' + i + '"', t, f.thu[i]); }).join('')) : '') +
      btbNhom('Ngày cuối còn hiện', '<button type="button" class="btn gh" data-gden="1" style="margin:0;min-height:48px">' + dmy(f.den_ngay) + '</button>');
  }
  var vung = null, hop = btbHop(cu ? 'Sửa thông báo' : 'Soạn thông báo', function () {
    return { than: BTB_CSS + btbNhom('Tiêu đề', '<input class="nt" data-gtua maxlength="80" value="' + h(cu ? cu.ten : '') + '" placeholder="Ví dụ: Lịch nghỉ Tết" style="margin:0;min-height:48px;padding:0 12px;font-size:17px;font-weight:700">') +
      btbNhom('Nội dung', '<div style="border:1.5px solid #d0d5dd;border-radius:13px;background:#fff">' + btbThanh() + '<div class="btbnd btbsoan" data-gnd contenteditable="true" role="textbox" aria-multiline="true" aria-label="Nội dung thông báo" data-goi="Viết nội dung thông báo" style="min-height:190px;padding:12px 14px">' + (cu ? btbSach(cu.html || h(cu.phu || '').replace(/\n/g, '<br>')) : '') + '</div></div>') +
      '<div style="background:#FFF3BF;border-radius:14px;padding:12px 14px;margin-top:14px"><div style="font-size:15px;font-weight:700">Việc cần làm</div><div style="font-size:13px;line-height:1.45;margin:2px 0 8px;color:#3b434a">Ghi một việc, bắt đầu bằng động từ. Tin chỉ để biết thì bỏ trống.</div>' +
        '<input class="nt" data-gviec maxlength="140" value="' + h(f.viec || '') + '" placeholder="Ví dụ: Bấm nhận ca họp thứ Bảy" aria-label="Việc cần làm" style="margin:0;min-height:48px;padding:0 12px;font-size:16px"><div style="display:flex;flex-direction:row;gap:8px;margin-top:8px"><button type="button" class="btn gh" data-ghan="1" style="margin:0;min-height:48px;flex:1;padding:0 8px"></button><button type="button" class="btn gh" data-ggon="1" style="margin:0;min-height:48px;flex:1;padding:0 8px">Viết gọn giúp</button></div></div>' +
      '<div data-tuy>' + tuy() + '</div>',
      chan: '<div style="display:flex;flex-direction:row;gap:8px"><button type="button" class="btn gh" data-gxem="1" style="margin:0;min-height:48px;flex:1">Xem trước</button><button type="button" class="btn" data-gok="1" style="margin:0;min-height:48px;flex:1.4">' + (cu ? 'Lưu thay đổi' : 'Ghim lên bảng') + '</button></div>' };
  }, async function (e, hop) {
    var n, ve = function () { hop.tim('[data-tuy]').innerHTML = tuy(); nutHan(); };
    if (e.target.closest('[data-ghan]')) return pickDate(f.han || addDays(today(), 1), function (v) { f.han = v || ''; if (v && f.den_ngay < v) f.den_ngay = addDays(v, 2); ve(); }, 'Hạn làm xong');
    if ((n = e.target.closest('[data-ggon]'))) {
      if (n.disabled) return;
      n.disabled = true; n.textContent = 'Đang đọc...';
      try {
        var gon = await api('vagabond.bang_tin.viet_gon', { tieu_de: tin().tieu_de, noi_dung: tin().noi_dung });
        if (!hop.song()) return;
        if (!tin().tieu_de) hop.tim('[data-gtua]').value = gon.tieu_de;
        if (gon.viec) { hop.tim('[data-gviec]').value = gon.viec; if (gon.han) { f.han = gon.han; if (f.den_ngay < f.han) f.den_ngay = addDays(f.han, 2); } }
        toast(gon.viec ? 'Đã điền việc và hạn. Đọc lại trước khi ghim.' : 'Thông báo này chỉ để biết, chưa thấy việc nào phải làm.', 4000); ve();
      } catch (er) { toast(errMsg(er), 4000); }
      n.disabled = false; n.textContent = 'Viết gọn giúp';
      return;
    }
    if ((n = e.target.closest('[data-dd]'))) return dinhDang(n.getAttribute('data-dd'));
    if ((n = e.target.closest('[data-dm]'))) { hop.tim('[data-hangmau]').hidden = true; return lenh('foreColor', n.getAttribute('data-dm')); }
    if ((n = e.target.closest('[data-gl]'))) { f.loai = n.getAttribute('data-gl'); return ve(); }
    if ((n = e.target.closest('[data-gp]'))) { f.pham_vi = n.getAttribute('data-gp'); return ve(); }
    if ((n = e.target.closest('[data-gt]'))) { n = n.getAttribute('data-gt'); f.thu[n] = !f.thu[n]; return ve(); }
    if (e.target.closest('[data-gbao]')) { f.bao = f.bao ? 0 : 1; return ve(); }
    if (e.target.closest('[data-gman]')) return sheet('Nút mở màn nào', [{ value: '', label: 'Không gắn nút', phu: 'Người nhận chỉ đọc thông báo' }].concat(man), f.man, function (it) { f.man = it.value; ve(); }, 'tim');
    if (e.target.closest('[data-gbp]')) return sheet('Chọn bộ phận', k.bo_phan.map(function (x) { return { value: x.ma, label: x.ten }; }), f.bo_phan, function (it) { f.bo_phan = it.value; ve(); }, 'tim');
    if (e.target.closest('[data-gng]')) return sheet('Chọn nhân viên', k.nguoi.map(function (x) { return { value: x.ma, label: x.ten, phu: x.bo_phan }; }), f.nguoi, function (it) { f.nguoi = it.value; ve(); }, 'tim');
    if (e.target.closest('[data-gden]')) return pickDate(f.den_ngay, function (v) { if (v) { f.den_ngay = v; ve(); } }, 'Ngày cuối còn hiện');
    if (e.target.closest('[data-gxem]')) { var t = tin(); return t.tieu_de ? btbHop('Xem trước', function () { return { than: btbDocTin({ ten: t.tieu_de, html: t.noi_dung, boi: 'Bạn', ai: f.pham_vi === 'cong_ty' ? 'Cả công ty' : ten(k.bo_phan, f.bo_phan) || ten(k.nguoi, f.nguoi), den: f.den_ngay, viec: t.viec, han: t.han, man: f.man, ten_man: tenMan() }), chan: '<button type="button" class="btn" data-dong="1" style="margin:0;min-height:48px">Quay lại sửa</button>' }; }, function (e2, h2) { if (e2.target.closest('[data-dong]')) h2.dong(); }) : toast('Ghi tiêu đề thông báo.', 3000); }
    if (!(n = e.target.closest('[data-gok]')) || n.disabled) return;
    var g = tin();
    if (!g.tieu_de) return toast('Ghi tiêu đề thông báo.', 3000);
    if (f.pham_vi === 'bo_phan' && !f.bo_phan) return toast('Chọn bộ phận nhận thông báo.', 3000);
    if (f.pham_vi === 'nguoi' && !f.nguoi) return toast('Chọn nhân viên nhận thông báo.', 3000);
    n.disabled = true;
    var ok = await btbGoi('vagabond.bang_tin.ghim', { loai: f.loai, pham_vi: f.pham_vi, bo_phan: f.bo_phan, nguoi: f.nguoi, tieu_de: g.tieu_de, noi_dung: g.noi_dung, den_ngay: f.den_ngay, viec: g.viec, han: g.han, man: f.man, bao: f.bao ? 1 : 0, dinh_dang: 1, ma: cu ? cu.tin : '',
      thu: Object.keys(f.thu).filter(function (i) { return f.thu[i]; }).join(',') }, cu ? 'Đã lưu thay đổi.' : 'Đã ghim lên bảng.');
    if (ok) hop.dong(); else n.disabled = false;
  });
  var o = hop.tim('[data-gnd]'), th = hop.tim('[data-thanh]');
  function tin() { var v = hop.tim('[data-gviec]').value.trim(); return { tieu_de: hop.tim('[data-gtua]').value.trim(), noi_dung: btbSach(o.innerHTML), viec: v, han: v ? f.han : '' }; }
  function nutHan() { hop.tim('[data-ghan]').textContent = f.han ? 'Hạn ' + dmy(f.han) : 'Chọn hạn'; }
  nutHan();
  var dau = JSON.stringify(tin());
  /* Chạm nhầm ra ngoài thì không mất bài đang soạn. */
  hop.hoiDong = async function () { if (JSON.stringify(tin()) === dau || await confirmSheet('Bỏ bản đang soạn?', 'Phần vừa viết chưa ghim lên bảng sẽ mất.', 'Bỏ bản này', true)) hop.dong(); };
  function giuVung() { var s = getSelection(); if (s.rangeCount && o.contains(s.anchorNode)) vung = s.getRangeAt(0).cloneRange(); }
  function lenh(ten, gt) {
    o.focus({ preventScroll: true });
    if (vung) { var s = getSelection(); s.removeAllRanges(); s.addRange(vung); }
    document.execCommand('styleWithCSS', false, ten === 'foreColor');
    document.execCommand(ten, false, gt || null); giuVung(); sang();
  }
  function sang() { ['bold', 'italic', 'underline', 'insertUnorderedList', 'insertOrderedList'].forEach(function (x) { var n = th.querySelector('[data-dd="' + x + '"]'), b = document.queryCommandState(x); n.setAttribute('aria-pressed', b ? 'true' : 'false'); n.style.background = b ? '#d6e0ff' : 'none'; }); }
  async function dinhDang(v) {
    if (v === 'mau') { var m = hop.tim('[data-hangmau]'); m.hidden = !m.hidden; return; }
    if (v === 'to') return lenh('formatBlock', String(document.queryCommandValue('formatBlock')).toLowerCase() === 'h3' ? 'p' : 'h3');
    if (v === 'giua') return lenh(document.queryCommandState('justifyCenter') ? 'justifyLeft' : 'justifyCenter');
    if (v === 'link') { if (!vung || vung.collapsed) return toast('Bôi đen chữ cần gắn liên kết rồi bấm lại.', 3000); var u = await promptSheet('Dán địa chỉ liên kết', 'https://'); return u ? lenh('createLink', u) : 0; }
    if (v === 'anh') return kmChonAnhWeb(function (url) { if (hop.song()) lenh('insertImage', url); }, { ten: 'thong-bao', bao: 'Đã thêm hình.' });
    lenh(v);
  }
  /* Giữ vùng đang bôi đen khi chạm thanh định dạng. */
  hop.tim('[data-than]').addEventListener('mousedown', function (e) { if (e.target.closest('[data-dd],[data-dm]')) e.preventDefault(); });
  ['keyup', 'mouseup', 'input', 'focusout'].forEach(function (x) { o.addEventListener(x, function () { giuVung(); sang(); }); });
  return hop;
}
/* Màn con của scrNhom: giám đốc xem dự trù, từng tuần, và soạn phiếu thưởng nháp. */
async function btbThuong() {
  var d, sua = 0, f;
  try { d = await api('vagabond.giay_nop.thuong', {}); } catch (e) { return toast(errMsg(e), 4000); }
  function nap() { f = { tu_tuan: d.tu_tuan || d.tuan_sau, so_tuan: d.so_tuan, muc: d.muc, tran: d.tran, so_ngay_dat: d.so_ngay_dat }; }
  nap(); sua = +d.bat ? 0 : 1;
  function o(k, tua, phu) { return btbNhom(tua, '<input class="nt" data-to="' + k + '" data-oso="tien" inputmode="numeric" value="' + h(f[k]) + '" style="margin:0;min-height:48px;padding:0 12px">' + (phu ? '<div style="font-size:13px;line-height:1.5;margin-top:4px;color:#4b5563">' + h(phu) + '</div>' : '')); }
  function giu(hop) { ['so_tuan', 'muc', 'tran', 'so_ngay_dat'].forEach(function (k) { var x = hop.tim('[data-to="' + k + '"]'); if (x) f[k] = +x.value || 0; }); }
  function the(t) {
    return '<div style="border:1.5px solid #e4e7ec;border-radius:14px;padding:12px;margin-top:10px"><div style="font-size:16px;font-weight:700">Tuần ' + dmy(t.tuan).slice(0, 5) + ' tới ' + dmy(addDays(t.tuan, 5)).slice(0, 5) + '</div>' +
      t.bep.map(function (b) { return '<div style="font-size:15px;line-height:1.6">' + h(b.bep) + ': đủ giấy ' + b.so + ' ngày' + (+b.dat ? ', đạt' : +t.chot ? ', không đạt' : '') + '</div>'; }).join('') +
      (t.tay || t.bo ? '<div style="font-size:14px;line-height:1.5;color:#4b5563">Quản lý bếp ghi tay ' + t.tay + ' món đã ghi, bỏ ' + t.bo + ' món</div>' : '') +
      '<div style="font-size:15px;line-height:1.6">' + t.so_nguoi + ' người được thưởng, ' + money(t.tien) + ' đ</div>' +
      (t.phieu ? '<button type="button" class="btn gh" data-tphieu="' + h(t.phieu) + '" style="margin:8px 0 0;min-height:48px">Mở phiếu thưởng đã soạn, ' + money(t.da_chi) + ' đ</button>'
        : +t.chot && t.so_nguoi ? '<button type="button" class="btn" data-tsoan="' + h(t.tuan) + '" style="margin:8px 0 0;min-height:48px">Soạn phiếu thưởng</button>'
          : '<div style="font-size:14px;line-height:1.5;color:#4b5563">' + (+t.chot ? 'Không có thưởng tuần này.' : 'Soạn được từ trưa Chủ Nhật.') + '</div>') + '</div>';
  }
  btbHop('Thưởng nộp giấy', function () {
    if (sua) return { than: '<div style="font-size:15px;line-height:1.55">Bếp nào nộp đủ giấy trong tuần thì mỗi người có đi làm tuần đó được thưởng. Hiện hai bếp có ' + d.so_nguoi + ' người, không tính giám đốc.</div>' +
      btbNhom('Bắt đầu từ thứ Hai', '<button type="button" class="btn gh" data-ttu="1" style="margin:0;min-height:48px">' + dmy(f.tu_tuan) + '</button>') + o('so_tuan', 'Số tuần') + o('muc', 'Mỗi người mỗi tuần (đồng)') + o('so_ngay_dat', 'Số ngày đủ giấy để đạt', 'Tính sáu ngày, từ thứ Hai tới thứ Bảy.') +
      o('tran', 'Tổng tiền tối đa (đồng)', 'Hệ thống không soạn phiếu vượt số này.'),
      chan: '<button type="button" class="btn" data-tluu="1" style="margin:0;min-height:48px">Bật thưởng</button>' + (+d.bat ? '<button type="button" class="btn gh" data-ttat="1" style="margin:8px 0 0;min-height:48px">Tắt chương trình</button>' : '') };
    return { than: '<div style="font-size:15px;line-height:1.6">Tối đa ' + money(d.du_tru) + ' đ cho ' + d.so_nguoi + ' người trong ' + d.so_tuan + ' tuần. Mức trần đã đặt: ' + money(d.tran) + ' đ. Đã soạn phiếu: ' + money(d.da_chi) + ' đ.</div>' +
      '<div style="font-size:14px;line-height:1.5;color:#4b5563">Đạt là đủ giấy từ ' + d.so_ngay_dat + ' ngày một tuần. Phiếu soạn ra là bản nháp, giám đốc xem rồi gửi thì mới cộng vào lương.</div>' + d.tuan.map(the).join(''),
      chan: '<button type="button" class="btn gh" data-tsua="1" style="margin:0;min-height:48px">Sửa chương trình</button>' };
  }, async function (e, hop) {
    var n; giu(hop);
    if (e.target.closest('[data-tsua]')) { sua = 1; return hop.ve(); }
    if (e.target.closest('[data-ttu]')) return pickDate(f.tu_tuan, function (v) { if (v) { giu(hop); f.tu_tuan = v; hop.ve(); } }, 'Bắt đầu từ thứ Hai');
    if ((n = e.target.closest('[data-tphieu]'))) { n = n.getAttribute('data-tphieu'); hop.dong(); return go(function () { return ttnbCt(n); }); }
    var luu = e.target.closest('[data-tluu]'), tat = e.target.closest('[data-ttat]');
    n = luu || tat || e.target.closest('[data-tsoan]');
    if (!n || n.disabled) return;
    n.disabled = true;
    try {
      if (luu || tat) {
        d = await api('vagabond.giay_nop.luu_thuong', Object.assign({ bat: luu ? 1 : 0 }, f)); nap(); sua = +d.bat ? 0 : 1;
        if (hop.song()) hop.ve(); toast(luu ? 'Đã bật thưởng.' : 'Đã tắt thưởng.', 3000); btbTai(); return;
      }
      var p = await api('vagabond.giay_nop.soan_phieu', { tuan: n.getAttribute('data-tsoan') });
      hop.dong(); toast(+p.cu ? 'Tuần này đã có phiếu.' : 'Đã soạn phiếu nháp. Xem lại rồi gửi.', 3500); go(function () { return ttnbCt(p.phieu); });
    } catch (er) { n.disabled = false; toast(errMsg(er), 4500); }
  });
}

function scrNhom(nh) {
  vgbCss();
  /* v565: ve theo nhom. vgbChiaNhom lo phan quyet dinh, cho nay chi ve.
     Phan he khong khai nhom (Nhap kho, Kiem ke, Nhan su - ba o mot man) thi
     tra ve dung mot nhom khong ten, va ve ra y het ban truoc v565. */
  /* v750 (anh Việt 08/12/2026: "chuyển nút Chấm công lên đầu, thật to, có người lớn tuổi"): phân hệ
     Nhân sự đặt Chấm công thành nút lớn trên cùng, không lặp lại trong danh sách. */
  var nutLon = nh.k === 'NS' && VGB_HUB.NSCC;
  var nhom = vgbChiaNhom(nh, function (k) { return !!VGB_HUB[k] && !(nutLon && k === 'NSCC'); });
  var html = nutLon ? vgbNutChamCong() + btbKhoi() : '';
  for (var i = 0; i < nhom.length; i++) {
    var g = nhom[i], rows = '';
    for (var j = 0; j < g.keys.length; j++) rows += VGB_HUB[g.keys[j]].html;
    if (g.t) {
      html += '<div class="sec">' + h(g.t) +
        (g.p ? '<i>' + h(g.p) + '</i>' : '') + '</div>';
    }
    html += '<div class="card">' + rows + '</div>';
  }
  /* v890 (#825): nhóm Vagabond Atelier cuối phân hệ Thu mua, nút + Tạo app ở đầu nhóm. */
  var coAtl = nh.k === 'TM' && typeof atlKhoiNhom === 'function';
  if (coAtl) html += atlKhoiNhom();
  /* ui-b: boc mot lop de to mau dong nghiep vu theo NHOM (ban 4 muc 3) va de
     may tinh quay xep hai cot. Chi boc khi bat giao dien moi. */
  if (vgbUiB()) html = '<div class="uicot" data-uinhom="' + h(nh.k) + '">' + html + '</div>';
  var goiY = VGB_NHOM_CO_TIM[nh.k];
  if (goiY) {
    html = '<div class="vgbtimw"><input id="vgbTimNhom" class="vgbtim" type="search" autocomplete="off" ' +
      'aria-label="' + h(goiY) + '" placeholder="' + h(goiY) + '"></div>' +
      '<div id="vgbNhomKQ" style="display:none"></div><div id="vgbNhomDs">' + html + '</div>';
  }
  var body = frame(nh.ten, html);
  root.onclick = null;
  body.onclick = function (e) {
    if (coAtl && atlBamNhom(e)) return;
    if (nutLon && btbBam(e)) return;
    var r = e.target.closest('[data-go]');
    if (r) vgbGo(r.dataset.go);
  };
  if (coAtl) atlVeDsNhom();
  if (nutLon) btbTai();
  var oTim = document.getElementById('vgbTimNhom');
  if (oTim) {
    oTim.oninput = function () { vgbVeTimNhom(nh, oTim.value); };
    /* Bam dau X trong o type=search ban su kien 'search': phai ve lai, khong thi ket qua cu con dinh. */
    oTim.onsearch = function () { vgbVeTimNhom(nh, oTim.value); };
  }
}

/* ---------- Dia chi that cho tung man (23/08/2026) ----------

   Anh Viet: *"click vao bat ky menu nao URL cung dung im, F5 la bi vang ve
   trang chu"*.

   App nay KHONG dung Vue nen khong co Vue Router de bat sang History Mode.
   Cach lam o day la tu tay: doi dia chi khi mo man, va doc dia chi luc khoi
   dong.

   TU v288 BANG DUOI DO MAY VIET. Nguon that la bang MAN trong
   vagabond/duong_app.py, va slug do slugify() sinh ra tu chinh TEN man hinh.
   Sua o day la vo ich: chay lai sinh_duong.py la mat, ma khong chay lai thi
   ca kiem thu_duong_app.py do.

   Vi sao phai may sinh: ban cu co hai bang go tay va mot ca kiem doi chieu
   chung. Ca kiem do chi bat duoc luc hai bang LECH, khong bat duoc luc ca
   hai cung SAI - va ngay 23/08 ca hai cung gan `don-da-huy` cho khoa DTREO
   la man "Don con treo". Ca kiem xanh, nguoi dung bam ra nham man. */
/* === BANG DUONG DAN: MAY SINH RA, DUNG SUA TAY === */
/* Nguon that: vagabond/duong_app.py, bang MAN va DANH_MUC.
   Sua ben do roi chay: python3 sinh_duong.py
   Sua tay o day thi ca kiem thu_duong_app.py do ngay. */
var VGB_DUONG = {
  'ai-da-nhan-tin-zalo': 'CDZRDS',
  'app-atelier': 'ATAPP',
  'atelier-tao-app': 'ATTAO',
  'bai-dang-mang-xa-hoi': 'BAIDANG',
  'ban-tai-quay': 'POS',
  'bang-bep-hom-nay': 'KIT',
  'bang-cham-cong': 'NSBC',
  'bang-gia': 'BGIA',
  'bang-gia-theo-diem-ban': 'BGDB',
  'bang-ke-chi-phi-tra-truoc': 'CP242',
  'bao-cao': 'BCHUB',
  'bao-cao-nhan-su': 'NSBAO',
  'bien-dong-nhan-su': 'NSBD',
  'bien-nhan-nop-tien-mat': 'BNTM',
  'bien-tap-menu': 'BTM',
  'bill-bep': 'BILLBEP',
  'brief-thiet-ke': 'BRIEF',
  'but-toan': 'BT',
  'cai-dat-cham-cong': 'NSCDC',
  'cai-dat-cuoi-ngay': 'CDCN',
  'cai-dat-loi-va-api': 'CDLOI',
  'cai-dat-nhan-su': 'NSCD',
  'cai-dat-tai-chinh': 'TCCD',
  'cai-dat-tu-dong-hoa': 'CDTDH',
  'canh-bao-thanh-toan': 'CBTT',
  'cham-cong': 'NSCC',
  'chat-tu-van-khach': 'HTK',
  'chi-phi-van-don': 'CPX',
  'chien-dich': 'CRMCD',
  'chuong-thong-bao': 'CHUONG',
  'chuyen-phantom': 'PTCH',
  'co-hoi-hom-nay': 'HOMNAY',
  'cong-no': 'CN',
  'cong-no-phai-tra': 'CNPT',
  'cong-thuc': 'CTBOM',
  'cong-viec': 'NSCV',
  'dang-ky-ca': 'NSDK',
  'danh-gia-google': 'DGGOOG',
  'danh-muc-san-pham': 'CDSP',
  'danh-sach-goi-cua-toi': 'CRMGOI',
  'danh-sach-thanh-toan-noi-bo': 'DSTTNB',
  'de-xuat-cong-thuc': 'DXCT',
  'de-xuat-mon-moi': 'DXMON',
  'diem-ban': 'CDDB',
  'diem-viec': 'NSCVD',
  'doanh-so': 'DS',
  'doi-chieu-mua': 'DCM',
  'doi-soat-chi-phi-meta': 'DSMETA',
  'doi-soat-chuyen-khoan': 'DSCK',
  'doi-soat-cod': 'DSCOD',
  'doi-soat-nha-cung-cap': 'DSVN',
  'don-chung-tu-thu': 'PTDON',
  'don-con-treo': 'DTREO',
  'don-da-huy': 'DHUY',
  'don-dat-truoc': 'DDT',
  'don-event': 'EVT',
  'don-mua-hang': 'PO',
  'don-si-web': 'BSI',
  'don-tiec': 'TIEC',
  'dong-tien': 'TCDONG',
  'du-bao-30-ngay': 'TCDB',
  'du-chi-cong-no': 'DUCHI',
  'du-lieu-hao-hut': 'BCHH',
  'duyet-don-hang-tang': 'DUYETTANG',
  'duyet-nhan-su': 'NSDY',
  'duyet-tang-tai-quay': 'DTQ',
  'duyet-yeu-cau': 'GOMMUA',
  'event-sap-toi': 'EVSAP',
  'gia-hop-dong-si': 'GHDSI',
  'gia-von-tam-tinh': 'GVT',
  'giam-gia-food-app': 'GIAMGIA',
  'gom-yeu-cau-mua': 'GOMMUA',
  'hang-chuyen-ve-kho-toi': 'NHANDC',
  'hang-dung-thu': 'HTHU',
  'hang-khach': 'CDHT',
  'hieu-qua-chien-dich': 'CRMHQ',
  'ho-so-nhan-su': 'HSNS',
  'ho-so-thanh-toan': 'APPTT',
  'hoa-don-ban': 'HDBAN',
  'hoa-don-chua-tru-kho': 'TRUKHO',
  'hoa-don-mua': 'HDMUA',
  'hoa-hong-gioi-thieu': 'HHGT',
  'hoan-tien': 'HT',
  'hom-nay-giam-doc': 'HNGD',
  'hop-dong': 'HDG',
  'huong-dan-che-bien': 'HDCB',
  'in-giay-cho-bep': 'INGIAY',
  'in-qr-tai-ban': 'GMBQR',
  'ke-hoach-marketing': 'KHMKT',
  'ke-hoach-mua-hang': 'KHMUA',
  'khach-hang': 'KH',
  'khach-si-web': 'BSIKH',
  'khoa-so': 'CDKS',
  'khuyen-mai': 'KM',
  'kiem-banh-theo-mua': 'KBM',
  'kiem-ke': 'KK',
  'kpi': 'KPI',
  'kpi-bang-chi-tieu': 'KPICD',
  'kpi-cua-toi': 'KPITOI',
  'lai-food-app': 'GRABLAI',
  'lai-lo-thang': 'TCLL',
  'lap-ke-hoach-san-xuat': 'KHSX',
  'lich-lam-viec': 'NSLV',
  'ma-otp': 'OTP',
  'mau-in': 'CDMU',
  'mau-tin-zalo': 'MAUZL',
  'may-in': 'CDMI',
  'moi-nhan-vien': 'NSMOI',
  'mon-dang-thu': 'MTHU',
  'mon-di-kem': 'MONDK',
  'nghien-cuu-phat-trien': 'RND',
  'nguoi-dung': 'QLND',
  'nha-cung-cap': 'NCC',
  'nhan-tin-viec-qua-zalo': 'CDZR',
  'nhan-vien': 'NSNV',
  'nhap-kho': 'RCV',
  'nhap-sao-ke': 'NHAPSK',
  'nhat-ky-sua-cong-thuc': 'CTNHATKY',
  'nhom-khach': 'CRMNHOM',
  'nop-quy': 'NQ',
  'phan-he-ban-hang': 'PH:BH',
  'phan-he-bao-cao': 'PH:BC',
  'phan-he-cai-dat': 'PH:KHAC',
  'phan-he-danh-muc': 'PH:DM',
  'phan-he-dat-hang': 'PH:DH',
  'phan-he-giao-hang': 'PH:GH',
  'phan-he-ke-toan': 'PH:KT',
  'phan-he-khach-hang': 'PH:KHG',
  'phan-he-kiem-ke': 'PH:KK',
  'phan-he-marketing': 'PH:MKT',
  'phan-he-nhan-su': 'PH:NS',
  'phan-he-nhap-kho': 'PH:NK',
  'phan-he-rd': 'PH:RD',
  'phan-he-san-xuat': 'PH:SX',
  'phan-he-tai-chinh': 'PH:TC',
  'phan-he-thu-mua': 'PH:TM',
  'phan-he-thu-ngan-pos': 'PH:TN',
  'phan-he-xuat-kho': 'PH:XK',
  'phan-quyen': 'QLQ',
  'phi-book-app': 'PHIAPP',
  'phieu-hoan-tien': 'PHHUY',
  'phieu-yeu-cau-san-xuat': 'Manufacture',
  'phuong-thuc-thanh-toan': 'CDPT',
  'quan-ly-bang-gia-si': 'BGSI',
  'quan-ly-don-hang-dat-truoc': 'QLDT',
  'quang-cao-meta': 'QCMETA',
  'quy-tien-mat-cong-ty': 'TCQUY',
  'quyen-nhan-su': 'NSQ',
  'quyen-quay': 'CDQQ',
  'san-xuat': 'MFG',
  'sao-ke-chua-co-chung-tu': 'SKCHO',
  'sepay': 'CDSE',
  'so-dong-y-nhan-tin': 'CRMDY',
  'so-du-tra-truoc': 'SODU',
  'so-tay': 'SOTAY',
  'tai-khoan-cua-toi': 'ACC',
  'tai-khoan-ke-toan': 'CDTK',
  'tai-san': 'TS',
  'tang-qua-khach-vip': 'TQV',
  'tao-nha-cung-cap': 'NCCTAO',
  'thanh-toan': 'PAY',
  'thanh-toan-noi-bo': 'DNC',
  'thiet-bi-va-bao-tri': 'TBI',
  'thong-bao': 'CDTB',
  'thong-tin-dat-ban': 'DATBAN',
  'ti-le-gia-von-va-hao-hut': 'TCTL',
  'tien-hien-co': 'TCTIEN',
  'tim-khach-si': 'TIMSI',
  'tin-zalo-tu-dong': 'CRMZL',
  'ton-kho': 'STOCK',
  'ton-kho-theo-chang': 'TONCHANG',
  'tong-quan-tai-chinh': 'TCTQ',
  'tra-cuu-bang-gia-mua-vao': 'DM:DMGIA',
  'tra-cuu-cong-thuc-dinh-muc': 'DM:DMBOM',
  'tra-cuu-danh-muc-khach-hang': 'DM:DMKH',
  'tra-cuu-danh-muc-ngan-hang': 'DM:DMNH',
  'tra-cuu-danh-muc-san-pham': 'DM:DMSP',
  'tra-cuu-don-vi-tinh': 'DM:DMDVT',
  'tra-cuu-kho-hang': 'DM:DMKHO',
  'tra-cuu-nha-cung-cap': 'DM:DMNCC',
  'tra-cuu-nhom-khach-hang': 'DM:DMNKH',
  'tra-cuu-nhom-nha-cung-cap': 'DM:DMNNCC',
  'tra-cuu-nhom-san-pham': 'DM:DMNSP',
  'tra-cuu-phuong-thuc-thanh-toan': 'DM:DMPT',
  'tra-cuu-quy-doi-don-vi-tinh': 'DM:DMQD',
  'tra-cuu-tai-khoan-ke-toan': 'DM:DMTK',
  'tra-cuu-thue-ban-ra': 'DM:DMTHUE',
  'tra-cuu-thue-mua-vao': 'DM:DMTHUEM',
  'tro-ly': 'CDTL',
  'tuyen-dung': 'TD',
  'van-don': 'VD',
  'viec-can-lam': 'VCL',
  'viec-duoc-nhac': 'VDN',
  'viec-hom-nay': 'BCSANG',
  'xep-lich': 'NSXL',
  'xuat-ban-si': 'BSI',
  'xuat-dieu-chuyen': 'XKD',
  'xuat-dung-noi-bo': 'XKNB',
  'xuat-huy': 'XKH',
  'xuat-kho-phuc-vu-ban-hang': 'XKPV',
  'xuat-tra-nha-cung-cap': 'XKTRA'
};
/* === HET BANG DUONG DAN === */

function vgbSlugTheoKhoa(k) {
  for (var s in VGB_DUONG) { if (VGB_DUONG[s] === k) return s; }
  return '';
}

/* DIA CHI LUC NAP TRANG, chup ngay khi tep duoc doc chu khong doi den luc
   goi. Tu v292 `reset()` co doi dia chi, va __boot goi reset(scrHome) TRUOC
   khi goi vgbMoTheoDiaChi - nen neu doc location.pathname luc do thi no da
   bi ghi de mat roi, va F5 tai /hoa-don-mua se ra trang chu. */
/* v1057: link /bep/<màn> (tin Zalo, thông báo) là cùng màn với /<màn>. */
function vgbBoBep(p) { return String(p || '').replace(/^\/bep\/(?=[^\/])/, '/'); }
var VGB_DIA_NAP = vgbBoBep(location.pathname);

/* Dia chi cua man chu. Thuong la /bep, tru khi app duoc nap tu mot duong
   dan la nao do thi giu nguyen duong dan do de khong nem nguoi dung di. */
var VGB_GOC = '';
function vgbGocApp() {
  if (VGB_GOC) return VGB_GOC;
  var p = String(VGB_DIA_NAP || '').replace(/\/+$/, '');
  var d = p.replace(/^\/+/, '');
  VGB_GOC = (!d || VGB_DUONG[d]) ? '/bep' : p;
  return VGB_GOC;
}

/* Ap dia chi cua nac dang dung len thanh dia chi. Khung app goi ham nay o
   MOI cho lam chong doi: go, back, reset, va popstate.

   replaceState chu khong pushState: moc lich su do go() day, o day chi dan
   dung dia chi vao moc vua day. Day them mot moc nua thi nut Back phai bam
   hai lan moi lui duoc mot man. */
function vgbApDiaChi(slug) {
  var dia = slug ? '/' + slug : vgbGocApp();
  /* v802 (Codex #755): màn Việc được nhắc giữ tập việc trên địa chỉ để tải lại, sao chép link vẫn đúng tập. */
  var hoi = slug === 'viec-duoc-nhac' && typeof vdnHoi === 'function' ? vdnHoi() : '';
  /* v807: màn Dữ liệu hao hụt (BC18) giữ kỳ tu, den trên địa chỉ: F5, đăng nhập, quay lại vẫn đúng kỳ. */
  if (slug === 'du-lieu-hao-hut' && typeof bchhHoi === 'function') hoi = bchhHoi();
  try {
    if (hoi ? location.pathname + location.search !== dia + hoi : location.pathname !== dia) history.replaceState(history.state, '', dia + hoi);
  } catch (e) { }
}
window.vgbApDiaChi = vgbApDiaChi;

/* v619 (Codex 4402066952): ĐÍCH SAU ĐĂNG NHẬP.

   Link trong tin Zalo (vd /hang-chuyen-ve-kho-toi?mo=PDC-2026-00602) mà máy
   chưa đăng nhập thì __boot hiện màn đăng nhập; reset() đặt lại địa chỉ về
   /bep, và đăng nhập xong app tải lại /bep nên nhân viên mất phiếu. Phiên hết
   giữa chừng (sessionGone) cũng vậy: đăng nhập lại là về trang chủ.

   Cách giữ: ngay TRƯỚC khi khung app đổi địa chỉ để vẽ màn đăng nhập, ghi
   địa chỉ đang mở vào kho phiên của thẻ; đăng nhập xong đọc ra, xoá, rồi tải
   lại đúng chỗ đó. Chỉ nhận đường của chính app (một màn trong VGB_DUONG trên
   cùng máy), nên giá trị lạ trong kho phiên không dẫn được đi đâu. */
function vgbDichHopLe(dia) {
  var s = String(dia || '');
  if (s.charAt(0) !== '/' || s.charAt(1) === '/' || s.charAt(1) === '\\') return '';
  var q = s.indexOf('?');
  var p = vgbBoBep(q >= 0 ? s.slice(0, q) : s), tim = q >= 0 ? s.slice(q + 1) : '';
  var d = p.replace(/^\/+|\/+$/g, '');
  if (!d || !Object.prototype.hasOwnProperty.call(VGB_DUONG, d)) return '';
  var con = '';
  try {
    var ts = new URLSearchParams(tim);
    ts.delete('v'); ts.delete('t');
    con = ts.toString();
  } catch (e) { con = ''; }
  return '/' + d + (con ? '?' + con : '');
}
function vgbGhiDich() {
  try {
    var d = vgbDichHopLe(String(location.pathname || '') + String(location.search || ''));
    if (d) sessionStorage.setItem('vgb_dich', d);
    else sessionStorage.removeItem('vgb_dich');
  } catch (e) { }
}
function vgbLayDich() {
  var d = '';
  try {
    d = vgbDichHopLe(sessionStorage.getItem('vgb_dich') || '');
    sessionStorage.removeItem('vgb_dich');
  } catch (e) { d = ''; }
  return d;
}
window.vgbGhiDich = vgbGhiDich;
window.vgbLayDich = vgbLayDich;

/* Khoa man sap mo. vgbGo dat truoc khi goi go(), go() doc mot lan roi xoa.

   Vi sao khong truyen thang khoa vao go(): go() duoc goi tu hang tram cho
   trong app, phan lon la man chi tiet khong co khoa rieng. Them mot doi so
   la sua hang tram cho goi, va cho nao quen sua thi lang le mat dia chi. */
var VGB_KHOA_MO = '';

/* v914 (anh Việt chọn 19/12/2026, gộp 4 cặp ô Bán hàng): hai màn làm cùng một
   việc cho cùng người thôi là hai ô trên phân hệ, mà là MỘT ô có thanh hai thẻ ở
   đầu màn. Màn và quyền giữ nguyên: thẻ kia chỉ hiện khi người này có ô đó trong
   VGB_HUB (máy chủ vẫn chặn thật). Ô thứ hai vẫn tìm được và ghim được
   (vgbDanhBaNghiepVu thêm vào sau bảng nhóm). Kiểm bánh hôm nay là trang riêng
   /kiem-banh nên thẻ của nó đi bằng địa chỉ. */
var VGB_CAP = [
  ['KBD', 'Hôm nay', 'KBM', 'Bánh mùa'],
  ['DGQ', 'Đơn đã trả', 'TDW', 'Thu tại quầy'],
  ['BSIKH', 'Khách sỉ', 'BGSI', 'Bảng giá'],
  ['BTM', 'Menu', 'GMBQR', 'QR tại bàn']
];
function vgbCapCua(k) {
  for (var i = 0; i < VGB_CAP.length; i++) if (VGB_CAP[i][0] === k || VGB_CAP[i][2] === k) return VGB_CAP[i];
  return null;
}
/* Thanh hai thẻ đặt đầu thân màn. Rỗng khi khoá không có cặp hoặc người này
   không vào được màn kia (một thẻ thì không cần thanh). */
function vgbCapMan(k) {
  var p = vgbCapCua(k);
  if (!p) return '';
  var kia = p[0] === k ? p[2] : p[0];
  if (!tcCo(kia) || !VGB_HUB[kia]) return '';
  var nut = function (kk, chu) {
    var on = kk === k;
    return '<button type="button" ' + (on ? 'aria-current="page" data-vgbcapon="1"' : 'data-vgbcap="' + kk + '"') +
      ' style="flex:1;min-height:44px;border:0;border-radius:10px;font-size:14px;font-weight:700;cursor:pointer;background:' +
      (on ? '#E4F9FD' : 'transparent') + ';color:' + (on ? '#075E70' : '#4a5061') + '">' + h(chu) + '</button>';
  };
  return '<div class="vgbcap" style="display:flex;gap:6px;background:#fff;padding:6px;border-radius:14px;margin-bottom:12px">' +
    nut(p[0], p[1]) + nut(p[2], p[3]) + '</div>';
}
/* Ô chưa xếp vào phân hệ nào thì rơi xuống phân hệ cuối (Cài đặt) chứ không
   biến mất. Codex #876 vòng 2: ô thứ hai của cặp VGB_CAP đã có chỗ là thẻ
   trong màn ô bạn, không được rơi xuống Cài đặt thành ô riêng. */
function vgbGomKhac(hub, nhom) {
  var daXep = {};
  for (var a = 0; a < nhom.length; a++) {
    for (var c = 0; c < nhom[a].keys.length; c++) daXep[nhom[a].keys[c]] = 1;
  }
  for (var p = 0; p < VGB_CAP.length; p++) daXep[VGB_CAP[p][2]] = 1;
  var khac = nhom[nhom.length - 1];
  for (var kk in hub) {
    if (hub[kk] && hub[kk].rieng) continue;
    if (!daXep[kk] && khac.keys.indexOf(kk) < 0) khac.keys.push(kk);
  }
}
function vgbCapDoi(k) {
  if (k === 'KBD') { location.href = '/kiem-banh'; return; }
  var lam = function () { VGB_THAY_NAC = true; vgbGo(k); };
  var cau = vgbCauRoi(S.stack.length - 2);
  if (cau) {
    confirmSheet('Chưa lưu', cau, 'Rời đi, bỏ thay đổi', true).then(function (ok) { if (ok) { vgbBoChuaLuu(); lam(); } });
    return;
  }
  lam();
}
/* Bắt ở pha capture: các màn tự gắn bộ bấm lên thân màn (dqBam, tdwBam...) không
   thấy cú bấm vào thẻ. */
document.addEventListener('click', function (e) {
  var t = e.target && e.target.closest ? e.target.closest('[data-vgbcap]') : null;
  if (!t) return;
  e.preventDefault();
  e.stopPropagation();
  vgbCapDoi(t.getAttribute('data-vgbcap'));
}, true);
function vgbSlugSapMo() {
  var k = VGB_KHOA_MO;
  VGB_KHOA_MO = '';
  return k ? vgbSlugTheoKhoa(k) : '';
}
window.vgbSlugSapMo = vgbSlugSapMo;

/* Luc khoi dong: dia chi dang la mot slug thi mo thang man do.
   Van de scrHome o duoi cung chong, de nut Back tu man do ve duoc trang chu
   thay vi thoat han khoi app. */
function vgbMoTheoDiaChi() {
  var d = String(VGB_DIA_NAP || '').replace(/^\/+|\/+$/g, '');
  var k = VGB_DUONG[d];
  if (!k) return false;
  try { vgbGo(k); return true; } catch (e) { return false; }
}

/* v1057: bấm thông báo khi app đang mở. www/sw.js đưa app lên rồi gửi đường dẫn qua đây. Đang mở hộp nào thì chờ đóng hộp đó.
   Mở màn khác là vẽ lại, lùi về thì ô đang nhập trở về như cũ (Codex #1034), nên màn có ô nhập thì hỏi trước. */
function vgbDangNhap() {
  return !!(roiChuaLuu() || roiPhieuDo(null) || root.querySelector('input') || root.querySelector('textarea') || root.querySelector('[contenteditable="true"]'));
}
function vgbMoTuThongBao(url, lan, chac) {
  var d = vgbDichHopLe(url), q = d.indexOf('?'), k = VGB_DUONG[(q >= 0 ? d.slice(0, q) : d).slice(1)];
  if (!k || !S.user || S.user === 'Guest') return false;
  /* v1197: báo tiền quầy khi đang bán: ở yên trên bill đang làm, không hỏi, không mở lại màn. */
  if (k === 'POS' && S.duong[S.duong.length - 1] === 'ban-tai-quay') return true;
  if (document.querySelector('.sh')) {
    if ((+lan || 0) < 120) setTimeout(function () { vgbMoTuThongBao(url, (+lan || 0) + 1); }, 500);
    return false;
  }
  var taiCc = k === 'NSCC' && S.stack[S.stack.length - 1] === scrCc;
  if (k === 'NSCC' && ccDang) return false;
  if (!taiCc && !+chac && !(k === 'NSBC' && bcChiXem()) && vgbDangNhap()) {
    confirmSheet(k === 'NSCC' ? 'Mở Chấm công?' : 'Mở thông báo?', 'Màn này có ô nhập. Mở bây giờ thì phần chưa lưu mất. Đang làm dở thì làm xong rồi mở sau.', 'Mở bây giờ', false)
      .then(function (ok) { if (ok) { vgbBoChuaLuu(); vgbMoTuThongBao(url, 0, 1); } });
    return false;
  }
  if (k === 'NSCC') {
    ccNhacCa = ccCaTuDiaChi(d.slice(q), '/cham-cong');
    if (taiCc) go(scrCc, true); else vgbGo(k);
    return true;
  }
  if (k === 'NSBC') { bcMoTuThongBao(ccCaTuDiaChi(q >= 0 ? d.slice(q) : '', '/bang-cham-cong', '/bang-cham-cong')); return true; }
  if (q >= 0) location.href = d; else vgbGo(k);
  return true;
}

/* Mot cho duy nhat dinh tuyen tu o nho sang man hinh.

   Boc quanh vgbDinhTuyen de KHOA LUON DUOC XOA. Nhanh nao khong goi go(),
   vi du nhanh toast bao man chua dung, thi khoa con dinh lai se nhay sang
   lan go() ke tiep va dat sai dia chi cho mot man khac han. */
function vgbGo(k) {
  VGB_KHOA_MO = k;
  try {
  /* O LON tren trang chu, tuc phan he. Mot nhanh tien to cho ca muoi hai,
     y het cach ho DM: di chung mot nhanh. */
  if (k && k.indexOf('PH:') === 0) {
    var nhx = vgbNhomTheoKhoa(k.slice(3));
    if (!nhx) return;
    return go(function () { return scrNhom(nhx); });
  }
  /* v890 Vagabond Atelier (#825): ô ghim của app cá nhân. Máy chủ kiểm lại chủ app và quyền khi mở. */
  if (k && k.indexOf('AT:') === 0) return go(function () { return scrAtelierMo(k.slice(3)); });
  if (k === 'ATTAO') return go(scrAtelierTao);
  /* v900 ô App trên trang chủ (70-gom-mua.js). */
  if (k === 'ATAPP') return go(scrAtelierApps);
  if (k === 'VCL') return go(scrVclList);
  /* v822 Hôm nay của giám đốc (58-crm.js, anh Việt chọn phương án B 15/12/2026). */
  if (k === 'HNGD') return go(scrHomNayGd);
  /* v619: chuông thông báo (59-chuong.js) và đủ danh sách của tin Dữ liệu hao hụt
     (báo cáo BC18, mở sẵn tuần trước vì tin gửi sáng thứ Hai cho tuần đó). */
  if (k === 'CHUONG') return go(scrChuong);
  /* v807: link trong tin mang ?tu=&den= thì mở đúng kỳ đó (bchhMo, 14-bao-cao.js). */
  if (k === 'BCHH') {
    if (typeof bchhMo === 'function') bchhMo(); else { bcMa = 'BC18'; bcKy = 'tuan'; bcMoc = addDays(today(), -7); }
    return go(scrBaoCaoXem);
  }
  if (k === 'SOTAY') return go(scrSoTay);
  if (k === 'KBD') { location.href = '/kiem-banh'; return; }
  if (k === 'KBM') return go(scrMuaVuDs);
  if (k === 'BTPO') { location.href = '/btp'; return; }
  if (k === 'PAY') return go(scrPayList);
  if (k === 'BGIA') return go(scrBangGia);
  if (k === 'NCC') return go(scrNcc);
  if (k === 'NCCTAO') return go(scrNccTao);
  if (k === 'STOCK') return go(scrStock);
  if (k === 'TONCHANG') return go(scrTonChang);
  if (k === 'KIT') return go(scrKitchen);
  if (k === 'MFG') return go(scrMfgList);
  if (k === 'CTBOM') return go(scrCongThuc);
  if (k === 'DXCT') return go(scrDxDs);
  if (k === 'CTNHATKY') return go(scrCongThucNhatKy);
  if (k === 'KHSX') return go(scrKeHoachSX);
  if (k === 'INGIAY') return go(scrInGiay);
  if (k === 'BILLBEP') return go(scrBillBep);
  if (k === 'TIEC') return go(scrDonTiec);
  if (k === 'EVT') return go(scrDonEvent);
  if (k === 'EVSAP') return go(scrEventSapToi);
  if (k === 'HDCB') return go(scrHuongDan);
  if (k === 'RCV') return go(scrRecvList);
  if (k === 'NBANH') return go(scrNhanBanh);
  if (k === 'KK') return go(scrKkList);
  if (k === 'DS') return go(scrDoanhSo);
  if (k === 'DTREO') { dtHomNay = 0; dtPhan = ''; return go(scrDonTreo); }
  if (k === 'DSCK') return go(scrDoiSoatCk);
  if (k === 'TCTQ') return go(scrTcTongQuan);
  if (k === 'TCTIEN') return go(scrTcTien);
  if (k === 'TCDONG') return go(scrTcDong);
  if (k === 'TCDB') return go(scrTcDuBao);
  if (k === 'TCLL') return go(scrTcLaiLo);
  if (k === 'TCTL') return go(scrTcTiLe);
  if (k === 'TCCD') return go(scrTcCaiDat);
  if (k === 'TCQUY') return go(scrQuyTm);
  if (k === 'TCPT') return go(scrCongNo);
  if (k === 'TCPTR') return go(scrNoPhaiTra);
  if (k === 'TCCHO') return go(function () { return scrHoSoTT(''); });
  if (k === 'TCTT') return go(scrSoDuTraTruoc);
  if (k === 'HTK') return go(scrHopThu);
  if (k === 'QLDT') return go(scrSoDonDatTruoc);
  if (k === 'DATBAN') return go(scrDatBan);
  if (k === 'DDT') return go(scrDonDatTruoc);
  if (k === 'KSK') return go(scrKhachSuKien);
  if (k === 'BSI') return sddMoDonSi();
  if (k === 'BSIKH') return go(scrKhachSiWeb);
  if (k === 'BGSI') return go(function () { return scrBangGiaSi(''); });
  if (k === 'GHDSI') return go(scrGiaHdCho);
  /* Man "Don da huy cho hoan" truoc gio chi mo duoc tu man khac, khong co
     khoa rieng. Them khoa o day de no co DIA CHI that, con o nho tren trang
     chu thi giu nguyen nhu cu, khong them the moi. */
  if (k === 'DHUY') return go(scrDonHuy);
  if (k === 'PHHUY') return go(scrPhieuHoanHuy);
  if (k === 'POS') return go(scrPosChonQuay);
  if (k === 'GMBQR') return go(scrGmbInQr);
  if (k === 'BTM') return go(scrBienTapMenu);
  if (k === 'DXMON') return go(scrDxMon);
  if (k === 'TBI') return go(scrTbi);
  if (k === 'BMH') return tbiBaoHongNhanh();
  if (k === 'DGQ') return go(function () { return scrDonGiaoQuay(); });
  if (k === 'TDW') return go(function () { return scrThuDonWeb(); });
  if (k === 'TQV') return go(scrTqDot);
  /* v614 phân hệ Khách hàng (58-crm.js). */
  if (k === 'CRMGOI') return go(scrCrmGoi);
  if (k === 'HOMNAY') return go(scrHomNay);
  if (k === 'DGGOOG') return go(scrDanhGiaGoogle);
  if (k === 'GRABLAI') return go(scrGrabLai);
  if (k === 'CRMNHOM') return go(scrCrmNhom);
  if (k === 'CRMDY') return go(scrCrmDongY);
  if (k === 'CRMCD') return go(scrCrmCdDs);
  if (k === 'CRMHQ') return go(scrCrmHqDs);
  if (k === 'CRMZL') return go(scrCrmZalo);
  if (k === 'KHMKT') return go(function () { return scrKmk(); });
  if (k === 'GIAMGIA') return go(function () { return scrGga(); });
  if (k === 'TIMSI') return go(function () { return scrTks(); });
  if (k === 'BRIEF') return go(function () { return scrBrief(); });
  if (k === 'MAUZL') return go(scrMauZalo);
  if (k === 'BAIDANG') return go(function () { return scrBaiDang(); });
  if (k === 'MONDK') return go(function () { return scrMonDiKem(); });
  if (k === 'HDG') return go(scrHopDongHub);
  if (k === 'BC3') return go(function () { kmThe = 'bc'; scrKhuyenMai(); });
  if (k === 'KT1') return go(scrDoanhSo);
  if (k === 'BCHUB') return go(scrBaoCao);
  if (k === 'BCSANG') return go(scrBangSang);
  /* v1035: màn Duyệt yêu cầu mua đã gộp vào Gom yêu cầu mua; đường dẫn cũ mở thẳng màn này. */
  if (k === 'GOMMUA' || k === 'DUYETYC') return go(function () { GM.d = null; return scrGomMua(); });
  if (k === 'DUCHI') return go(scrDuChi);
  if (k === 'KHMUA') return go(function () { KHM.d = null; return scrKeHoachMua(); });
  if (k === 'PO') return go(scrDonMua);
  if (k === 'KHPO') return kgMo('PO');
  if (k === 'KHHDM') return kgMo('HDM');
  if (k === 'CNPT') return go(scrNoPhaiTra);
  if (k === 'HDBAN') return go(scrHdBan);
  if (k === 'TRUKHO') { tkDiem = ''; tkLocChon = 'cho'; return go(scrTruKho); }
  if (k === 'APPTT') return go(function () { return scrHoSoTT('apptt'); });
  if (k === 'DSTTNB') return go(scrTTNB);
  if (k === 'DUYETTANG') { dtgCua = 'DUYETTANG'; dtgChang = ''; return go(scrDuyetTang); }
  if (k === 'SOTANG') { dtgCua = 'SOTANG'; dtgChang = 'hoan_tat'; return go(scrDuyetTang); }
  /* v838: quản lý mở từ tin Zalo, chip Chờ quản lý bật sẵn. */
  if (k === 'DTQ') { dtgCua = 'DTQ'; dtgChang = 'cho_quan_ly'; dtgDiem = ''; dtgLoai = ''; dtgTim = ''; dtgKy = ''; return go(scrDuyetTang); }
  if (k === 'SODU') return go(scrSoDuTraTruoc);
  if (k === 'HDMUA') return go(scrHdMua);
  if (k === 'DCM') return go(scrDoiChieuMua);
  if (k && k.indexOf('BC:') === 0) { bcMa = k.slice(3); return go(scrBaoCaoXem); }
  if (k && k.indexOf('BC') === 0) return toast('Báo cáo này chưa dựng. Anh Việt chốt nội dung rồi hệ thống điền vào.', 4200);
  if (k && k.indexOf('KT') === 0) return toast('Mục kế toán này chưa dựng. Anh Việt chốt nội dung rồi hệ thống điền vào.', 4200);
  if (k === 'OTP') return go(scrOtp);
  if (k === 'KM') return go(scrKhuyenMai);
  if (k === 'CN') return go(scrCongNo);
  if (k === 'HT') return go(scrHoanTien);
  /* Hai o, mot man. Khac nhau dung mot bien: o ben Ban hang chi bay
     phieu cua chinh minh, o ben Ke toan bay tat ca. */
  if (k === 'BNTM') { BNT_TOI = 1; return go(scrBntDs); }
  if (k === 'NQ') { BNT_TOI = 0; return go(scrBntDs); }
  if (k === 'KH') return go(scrKhachHang);
  if (k === 'VD') return go(scrVanDon);
  if (k === 'CPX') return go(scrVdChiPhi);
  if (k === 'PHIAPP') return go(scrVdPhiApp);
  if (k === 'DSCOD') return go(scrVdCod);
  if (k === 'CBTT') return go(scrCanhBaoTT);
  if (k === 'RND') return go(scrRndList);
  if (k === 'NHANDC') return go(scrHangVeKho);
  /* Một nhánh tiền tố cho cả 16 danh mục. Chép 16 nhánh tay là 16 cơ hội
     gõ nhầm một mã, và đó đúng là lỗi dead link ngày 16/08. */
  if (k.indexOf('DM:') === 0) return kgMo(k.slice(3));
  if (k === 'DNC') return go(scrTTNB);
  if (k === 'TD') return go(scrTuyenDung);
  if (k === 'NSCD') return go(scrNsCdGom);
  if (k === 'NSBAO') return go(scrNsBaoCao);
  if (k === 'NSBD') return go(scrBienDong);

  if (k === 'HSNS') return go(function () { return scrHsns(); });
  if (k === 'NSNV') return go(scrNv);
  if (k === 'NSMOI') return go(scrMoiNv);
  if (k === 'NSCC') return go(scrCc);
  if (k === 'VDN') return go(scrVdn);
  if (k === 'NSCV') return go(scrCv);
  if (k === 'NSCVD') return go(scrCvDiem);
  if (k === 'NSLV') return go(scrLlv);
  if (k === 'NSDY') return go(scrNsDuyet);
  if (k === 'NSXL') return go(scrXepLich);
  if (k === 'NSBC') return go(scrBangCong);
  if (k === 'NSCDC') return go(scrCdCc);
  if (k === 'NSDK') { dkS.tuan = ''; return go(scrDkCa); }
  if (k === 'NSQ') return go(scrQuyenNs);
  if (k === 'KPI') return go(scrKPI);
  if (k === 'KPICD') return go(scrKPICau);
  if (k === 'KPITOI') return go(scrKPIToi);
  if (k === 'HHGT') return go(scrHhgt);
  if (k === 'CDDB') return go(scrDiemBan);
  if (k === 'BGDB') return go(function () { return scrBangGiaDiem(''); });
  if (k === 'CDKS') return go(scrKhoaSo);
  if (k === 'CDPT') return go(scrPtThanhToan);
  if (k === 'CDTK') return go(scrTaiKhoan);
  if (k === 'CDSP') return go(scrDanhMuc);
  if (k === 'CDMI') return go(scrMayIn);
  if (k === 'CDMU') return go(scrMauIn);
  if (k === 'CDQQ') return go(scrQuyenQuay);
  if (k === 'CDHT') return go(scrHangKhach);
  if (k === 'CDCN') return go(scrCaiDatCuoiNgay);
  if (k === 'CDKHO') return go(scrCaiDatKho);
  if (k === 'CDSE') return go(scrSePay);
  if (k === 'CDTL') return go(scrTroLyCaiDat);
  if (k === 'CDTB') return go(scrThongBao);
  if (k === 'CDZR') return go(scrZaloRieng);
  if (k === 'CDZRDS') return go(scrZaloRiengDs);
  if (k === 'CDLOI') return go(scrCaiDatLoi);
  if (k === 'CDTDH') return go(function () { TDH.d = null; return scrTuDongHoa(); });
  if (k === 'DSVN') return go(scrDsvn);
  if (k === 'PTDON') return go(scrDonChungTuThu);
  if (k === 'PTCH') return go(scrChuyenPhantom);
  if (k === 'NHAPSK') return go(scrNhapSaoKe);
  if (k === 'TS') return go(scrTaiSan);
  if (k === 'CP242') return go(function () { return scrCp242(); });
  if (k === 'DSMETA') return go(function () { return scrDsMeta(); });
  if (k === 'QCMETA') return go(function () { return scrQcMeta(); });
  if (k === 'GVT') return go(scrGiaVonTam);
  if (k === 'MTHU') return go(scrMonThu);
  if (k === 'HTHU') return go(scrHangThu);
  if (k === 'BT') return go(scrButToan);
  if (k === 'SKCHO') return go(scrSaoKeCho);
  if (k === 'QLND') return go(scrNguoiDung);
  if (k === 'QLQ') return go(scrQuyen);
  if (k === 'ACC') return go(scrAccount);
  if (k === 'XKH') return go(scrXkHuyList);
  if (k === 'XKNB') return go(scrXkNbList);
  if (k === 'XKPV') return go(scrXkPvList);
  if (k === 'XKD') return go(scrXkCkList);
  if (k === 'XKTRA') return go(scrXkTraList);
  if (k === 'Manufacture') return go(function () { return scrMRList(TYPES.Manufacture); }); /* v1073: có địa chỉ riêng cho link tin. */
  go(function () { return scrMRList(TYPES[k]); });
  } finally {
    /* XOA KHOA DU NHANH NAO CHAY. Nhanh nao khong goi go() - vi du nhanh
       toast bao man chua dung - thi khoa con nguyen, va lan go() ke tiep,
       du la cua man nao, cung nhan dung khoa do va dat sai dia chi. */
    VGB_KHOA_MO = '';
  }
}

/* B2a chỉ đổi cửa vào khi máy chủ báo đang hiệu lực. */
function qvHieuLuc() { return TC_QUYEN.user === S.user && !!TC_QUYEN.hieu_luc; }
function qvCo(ma, cu) { return qvHieuLuc() ? tcCo(ma) : cu; }
function qvBaoChan(ten) {
  var b = frame(ten, '<div class="card"><p>Bạn chưa được vào mục này.</p><button class="btn" data-qvhome="1" style="min-height:44px">Về trang chủ</button></div>');
  b.querySelector('[data-qvhome]').onclick = function () { go(scrHome); };
}
function qvChan(ma, ten) {
  if (!qvHieuLuc() || tcCo(ma)) return false;
  qvBaoChan(ten); return true;
}
function qvLoi(e, ten) {
  if (!qvHieuLuc() || !e || e.exc_type !== 'PermissionError') return false;
  busy(false); qvBaoChan(ten); return true;
}
/* Chỉ áp điều kiện mới ở chế độ hiệu lực, giữ nguyên HTML cũ trước đó. */
function qvGhi(cu) { return !qvHieuLuc() || !!cu; }
