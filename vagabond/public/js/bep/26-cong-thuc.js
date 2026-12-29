
/* ---------------- Danh muc cong thuc BOM (anh Viet giao 21/08/2026)

   Man danh rieng cho bep truong: xem, tao moi va dieu chinh cong thuc
   ngay tren dien thoai. Ba tab theo khu lam viec, o tim kiem, chip trang
   thai. Dieu chinh mot cong thuc dang chay KHONG cancel ban cu: tao ban
   nhap moi, ghi so xong thi ban cu tu lui ve lam ban luu (van tra cuu
   duoc) - xem ly do ky thuat o dau tep cong_thuc.py.

   Tien to ct = cong thuc. Da kiem va cham ten truoc khi dat (QT-28). */

var ctD = { tab: 'pastry', tt: 'dang_dung', hd: '', cg: '', tim: '', ds: null, tong: 0 };
var ctE = null;

var CT_TAB = [['pastry', '🎂 Pastry'], ['baker', '🥐 Baker'], ['bar', '🍵 Quầy Bar'], ['khac', '❓ Chưa phân']];
/* Ten khu de gan len tung the khi dang tim ca tiem. Go chu vao o tim thi
   may bo loc khu, nen phai noi ro mon tim duoc dang nam o khu nao - khong
   thi bep truong sua xong lai thac mac vi sao no khong nam trong khu minh
   dang xem. */
var CT_TEN_TAB = { pastry: '🎂 Pastry', baker: '🥐 Baker', bar: '🍵 Quầy Bar', khac: '❓ Chưa phân' };
var CT_TT = [['', 'Tất cả'], ['dang_dung', 'Đang dùng'], ['nhap', 'Nháp'], ['ban_cu', 'Bản cũ'], ['da_huy', 'Đã huỷ']];
var CT_TEN_TT = { nhap: 'Nháp', dang_dung: 'Đang dùng', ban_cu: 'Bản cũ', da_huy: 'Đã huỷ' };
var CT_MAU_TT = { nhap: 'w', dang_dung: 'g', ban_cu: 'n', da_huy: 'n' };

/* Chip loc theo TINH TRANG HUONG DAN, them 25/08/2026.

   Anh Viet xin chip loc "hop ly nhat de Khai tien theo doi nhat, han che
   lam sai". Cau hoi that su hay phai tra loi khong phai "mon nay co huong
   dan chua" ma la HAI cau nay:
     - mon nao con thieu huong dan, tuc bep dang lam theo tri nho
     - mon nao co huong dan nhung CONG THUC DA DOI sau do, tuc bep dang lam
       theo to giay khong con dung nua. Cai nay nguy hon cai tren, vi nhin
       vao thi thay du, khong ai nghi la thieu. */
var CT_HD = [['', 'Hướng dẫn: tất cả'], ['chua', '📋 Chưa soạn'], ['nhap', '✏️ Đang nháp'], ['xong', '✅ Đã có'], ['lech', '⚠️ Công thức đã đổi']];
var CT_HD_NHAN = { chua: 'Soạn hướng dẫn', nhap: 'HD nháp', xong: 'Hướng dẫn' };

/* Chip loc theo CHANG, gom lai 28/08/2026.

   Truoc day chang co nam nhan: Nguyen lieu, BTP thanh phan, Ruot banh
   (C1), Banh khuon (C2), Thanh pham. Khai chot gom phan ban thanh pham
   con hai ten:
     BTP thanh phan + Ruot banh (C1)  ->  BTP so cap
     Banh khuon (C2)                  ->  BTP san sang
   Nguyen lieu va Thanh pham giu nguyen vi khong phai ban thanh pham.

   Bam chip "BTP so cap" thi ra CA hai loai cu. Viec gom lam o may chu,
   trong vagabond/ton_chang.py - man hinh chi gui ma chang di. */
var CT_CHANG = [['', 'Chặng: tất cả'], ['nguyen_lieu', '🌾 Nguyên liệu'],
  ['btp_so_cap', '🥣 BTP sơ cấp'], ['btp_san_sang', '🧁 BTP sẵn sàng'],
  ['thanh_pham', '🎂 Thành phẩm']];

/* BA cua, khong phai mot (anh Viet 16/09/2026).

   Truoc ban nay chi co `ctQuanLy`, gop ca xem, soan va ghi so lam mot, nen
   bep pho mo duoc man ma khong bam duoc nut nao, con quay Bar thi khong co
   vai nao mo duoc man.

   Ba ham duoi day phai KHOP TUNG VAI voi `_vai_xem`, `_vai_soan` va
   `_vai_ghi_so` trong vagabond/cong_thuc.py. Lech mot vai la hien nut ra
   roi may chu tu choi, hoac giau nut cua nguoi co quyen. Co ca kiem chot
   chuyen do trong thu_quyen_cong_thuc_498.py.

   `ctQuanLy` giu lai lam bi danh cua `ctGhiSoDuoc` de ban nao con goi ten
   cu khong gay am tham. */
function ctGhiSoDuoc() {
  return hasRole('Manufacturing Manager') || hasRole('System Manager') ||
    hasRole('Giám đốc') || hasRole('AP Giám đốc') ||
    hasRole('VGB - Quản lý công thức');
}
function ctQuanLy() { return ctGhiSoDuoc(); }
function ctSoanDuoc() {
  return ctGhiSoDuoc() || hasRole('Bếp phó') || hasRole('Quầy Bar');
}
function ctXemDuoc() {
  return ctSoanDuoc() || hasRole('Manufacturing User');
}

async function ctXuatExcel(bom) {
  busy(1);
  try {
    var f = await api('vagabond.cong_thuc.xuat_excel', bom ? { bom: bom } : {
      tab: ctD.tab, trang_thai: ctD.tt || null, tim: ctD.tim || null,
      huong_dan: ctD.hd || null, chang: ctD.cg || null
    });
    bcTaiVe(f.ten_file, f.b64);
    toast('Đã tải ' + f.ten_file + ' với ' + f.so_dong + ' dòng nguyên liệu.');
  } catch (e) { toast(errMsg(e) || 'Chưa xuất được Excel, vui lòng thử lại.', 6000); }
  finally { busy(0); }
}

/* Nut mo Huong dan che bien tren mot the cong thuc.

   Anh Viet ve mot o vuong ngay canh ten mon va hoi dat nut o do co hop ly
   khong. Co: bep truong dang nhin mon nao thi mo huong dan cua dung mon
   ay, khong phai tim lai trong mot danh sach thu hai.

   Mau nut noi luon tinh trang, khong phai bam vao moi biet:
     cam   chua soan, bep dang lam theo tri nho
     do    co soan nhung cong thuc da doi sau do, to giay dang sai
     xanh  da co va con dung
   Ban da huy thi khong hien nut: soan huong dan cho mot cong thuc da huy
   la dan nguoi ta lam theo ban sai. */
function ctNutHd(x) {
  if (x.trang_thai === 'da_huy') return '';
  var tt = x.huong_dan || 'chua';
  var lop = tt === 'chua' ? ' chua' : (x.hd_lech ? ' lech' : '');
  var nhan = x.hd_lech ? '⚠️ Soát lại HD' : ('📖 ' + (CT_HD_NHAN[tt] || 'Hướng dẫn'));
  return '<button class="ct-hd' + lop + '" data-hdm="' + h(x.ma) +
    '" data-hdt="' + h(x.ten) + '" style="margin-top:7px">' + nhan + '</button>';
}

async function ctTai() {
  var r = await api('vagabond.cong_thuc.danh_sach',
    {
      tab: ctD.tab, trang_thai: ctD.tt || null, tim: ctD.tim || null,
      huong_dan: ctD.hd || null, chang: ctD.cg || null
    });
  ctD.chiDoc = r && r.chi_doc;
  ctD.ds = (r && r.ds) || [];
  ctD.tong = (r && r.tong) || 0;
  ctD.boLocTab = (r && r.bo_loc_tab) ? 1 : 0;
  ctD.theoTab = (r && r.theo_tab) || {};
}

async function scrCongThuc() {
  if (qvChan('CTBOM', 'Danh mục công thức')) return;
  if (ctD.ds === null) {
    frame('Danh mục công thức', '<div class="emp"><div class="e1">⏳</div></div>');
    try { await ctTai(); }
    catch (e) {
      frame('Danh mục công thức', '<div class="emp"><div class="e1">🔒</div><div>' + h(errMsg(e)) + '</div></div>');
      return;
    }
  }

  function draw() {
    var tabs = CT_TAB.map(function (c) {
      return '<div class="chip' + (ctD.tab === c[0] ? ' on' : '') + '" data-tab="' + c[0] + '">' + c[1] + '</div>';
    }).join('');
    var tts = CT_TT.map(function (c) {
      return '<div class="chip' + (ctD.tt === c[0] ? ' on' : '') + '" data-tt="' + c[0] + '">' + c[1] + '</div>';
    }).join('');
    var hds = CT_HD.map(function (c) {
      return '<div class="chip' + (ctD.hd === c[0] ? ' on' : '') + '" data-hd="' + c[0] + '">' + c[1] + '</div>';
    }).join('');
    var cgs = CT_CHANG.map(function (c) {
      return '<div class="chip' + (ctD.cg === c[0] ? ' on' : '') + '" data-cg="' + c[0] + '">' + c[1] + '</div>';
    }).join('');
    var body = '<div class="chips">' + tabs + '</div>' +
      '<input class="tin" id="ctTim" placeholder="Tìm theo tên hoặc mã món" value="' + h(ctD.tim) + '" ' +
      'style="text-align:left;font-size:14.5px;padding:0 13px;margin-bottom:9px;width:100%">' +
      '<div style="margin-bottom:9px">' + locGon([{ ten: 'Trạng thái', tap: ctD.tt, html: '<div class="chips">' + tts + '</div>' },
        { ten: 'Hướng dẫn', tap: ctD.hd, html: '<div class="chips">' + hds + '</div>' },
        { ten: 'Chặng', tap: ctD.cg, html: '<div class="chips">' + cgs + '</div>' }]) + '</div>' +
      (ctD.boLocTab ? '<div style="font-size:12.5px;color:#0f766e;background:#ccfbf1;border-radius:8px;padding:7px 11px;margin-bottom:9px;line-height:1.5">🔎 Đang tìm cả tiệm, tạm bỏ lọc khu. ' +
        (Object.keys(ctD.theoTab || {}).map(function (k) { return (CT_TEN_TAB[k] || k) + ' ' + ctD.theoTab[k]; }).join(' · ') || 'không có kết quả') +
        '</div>' : '') +
      (ctD.ds.length ? '<div class="lst">' + ctD.ds.map(function (x) {
        return '<div class="li"><div class="lt" data-n="' + h(x.bom) + '">' +
          '<div class="l1">' + h(x.ten) + '</div>' +
          '<div class="l2">' + (ctD.boLocTab ? h(CT_TEN_TAB[x.tab] || x.tab) + ' · ' : '') +
          h(x.ma) + ' · mẻ ' + num(x.so_luong) + ' ' + h(x.dvt || '') +
          (x.phien_ban ? ' · bản ' + h(x.phien_ban) : '') +
          (x.ban_truoc ? ' · có bản trước' : '') + '</div>' +
          (ctD.chiDoc ? '' : ctNutHd(x)) + '</div>' +
          '<div style="text-align:right" data-n="' + h(x.bom) + '"><div class="st ' + (CT_MAU_TT[x.trang_thai] || 'n') + '">' +
          h(CT_TEN_TT[x.trang_thai] || x.trang_thai) + '</div>' +
          '<div class="l2" style="margin-top:4px">' + h(x.sua_luc.slice(0, 10)) + '</div></div></div>';
      }).join('') + '</div>' +
      (ctD.tong > ctD.ds.length ? '<div style="text-align:center;font-size:12px;color:#98a2b3;padding:10px">Đang hiện ' + ctD.ds.length + ' trên ' + ctD.tong + ', gõ ô tìm để thu hẹp</div>' : '')
        : '<div class="emp"><div class="e1">📖</div><div class="e2">Không có công thức nào khớp bộ lọc</div></div>');

    /* v656: nut mo Phieu de xuat cong thuc (72-de-xuat-cong-thuc.js). */
    var chan = (ctD.chiDoc ? '' : '<button class="btn gh" id="ctDeXuat" style="margin-bottom:9px">📝 Phiếu đề xuất công thức</button>') +
      '<div class="row2"><button class="btn gh" id="ctNhatKy">Nhật ký sửa</button>' +
      (ctGhiSoDuoc() ? '<button class="btn" id="ctExcel">Xuất Excel</button>' : '') + '</div>';
    var b = frame('Danh mục công thức', body,
      { fab: ctSoanDuoc(), onFab: ctSoanDuoc() ? ctTaoMoi : null, footer: chan });
    b.onclick = function (e) {
      var t = e.target.closest('[data-tab]');
      if (t) { ctD.tab = t.dataset.tab; ctD.ds = null; return scrCongThuc(); }
      var t2 = e.target.closest('[data-tt]');
      if (t2) { ctD.tt = t2.dataset.tt; ctD.ds = null; return scrCongThuc(); }
      var t3 = e.target.closest('[data-hd]');
      if (t3) { ctD.hd = t3.dataset.hd; ctD.ds = null; return scrCongThuc(); }
      var t4 = e.target.closest('[data-cg]');
      if (t4) { ctD.cg = t4.dataset.cg; ctD.ds = null; return scrCongThuc(); }
      /* Nut huong dan phai xet TRUOC the cong thuc: no nam LONG trong the,
         nen bam vao no cung la bam vao the. Xet the truoc thi khong bao gio
         toi luot nut. */
      var g = e.target.closest('[data-hdm]');
      if (g) {
        var mm = g.dataset.hdm, mt = g.dataset.hdt || mm;
        return go(function () { return scrHuongDanSoan(mm, mt); });
      }
      var r = e.target.closest('[data-n]');
      if (r) { var nm = r.dataset.n; return go(function () { return scrCongThucXem(nm); }); }
    };
    var nx = document.getElementById('ctExcel');
    if (nx) nx.onclick = function () { ctXuatExcel(); };
    var dxn = document.getElementById('ctDeXuat');
    if (dxn) dxn.onclick = function () { go(scrDxDs); };
    var nk = document.getElementById('ctNhatKy');
    if (nk) nk.onclick = function () { go(scrCongThucNhatKy); };
    var ti = document.getElementById('ctTim');
    if (ti) {
      var cho = null;
      ti.oninput = function () {
        ctD.tim = ti.value;
        if (cho) clearTimeout(cho);
        cho = setTimeout(async function () {
          try { await ctTai(); } catch (e) { }
          draw();
        }, 420);
      };
    }
  }
  draw();
}

function ctTaoMoi() {
  mfgPickItem('Món cần lập công thức', leavesUnder(['Bán ra', 'Sản xuất']), async function (code) {
    busy(1);
    try {
      var it = await api('frappe.client.get', { doctype: 'Item', name: code });
      ctE = {
        bom: '', ma: code, ten: it.item_name || code,
        so_luong: 1, dvt: it.stock_uom, moi: 1, dong: []
      };
      go(scrCongThucSua);
    } catch (err) { toast(errMsg(err), 5000); } finally { busy(0); }
  });
}

/* v656: giá vốn của công thức, lấy từ máy chủ (cong_thuc.chi_tiet ->
   de_xuat_cong_thuc.gia_von_bom). Không tự tính ở đây: một nguồn. */
function ctHopGiaVon(g) {
  if (!g) return '';
  return '<div style="padding:10px 14px 12px;border-top:1px solid #eef0f3;font-size:14px;line-height:1.5">' +
    'Giá vốn một ' + h(g.dvt || 'cái') + ': <b>' + money(g.mot || 0) + ' đ</b>' +
    (g.ban ? ' · giá bán ' + money(g.ban) + ' đ · <b>' + g.ty_le + '%</b>' : '') +
    /* Một dòng: đếm số, ba tên đầu, "và N nữa" (AGENTS 2b.17, Codex #564). */
    ((g.thieu || []).length ? '<div style="color:#b3261e;font-size:13px;margin-top:4px">⚠️ Thiếu giá ' + g.thieu.length + ' nguyên liệu: ' +
      h(g.thieu.slice(0, 3).join(', ')) + (g.thieu.length > 3 ? ' và ' + (g.thieu.length - 3) + ' nữa' : '') + '. Giá vốn đang thiếu phần này.</div>' +
      /* Codex #564: hơn ba tên thì bấm mới mở đủ, không ẩn hẳn. */
      (g.thieu.length > 3 ? '<details style="margin-top:4px"><summary style="min-height:44px;display:flex;align-items:center;font-size:13px;cursor:pointer;color:#b3261e">' +
        'Xem đủ ' + g.thieu.length + ' nguyên liệu thiếu giá</summary><div style="font-size:13px;line-height:1.5;color:#b3261e">' +
        h(g.thieu.join(', ')) + '</div></details>' : '') : '') +
    '</div>';
}

/* v1086: nguyên liệu đã ngừng dùng phải thấy ngay ở đúng dòng, không đợi tới lúc lưu mới báo. */
function ctDongNgung(m, dangSua) {
  return m.ngung ? '<div style="font-size:13px;color:#b3261e;margin-top:3px">Đã ngừng dùng' +
    (dangSua ? '. Xoá dòng này rồi thêm món thay.' : '') + '</div>' : '';
}

async function scrCongThucXem(name) {
  if (qvChan('CTBOM', 'Danh mục công thức')) return;
  frame('Công thức', '<div class="emp"><div class="e1">⏳</div></div>');
  var d;
  try { d = await api('vagabond.cong_thuc.chi_tiet', { name: name }); }
  catch (e) {
    frame('Công thức', '<div class="emp"><div class="e1">🔒</div><div>' + h(errMsg(e)) + '</div></div>');
    return;
  }
  var html = '<div class="card"><div class="kpg">' +
    '<div style="font-size:18px;font-weight:700;line-height:1.3">' + h(d.ten) + '</div>' +
    '<div style="font-size:12.5px;color:#8a8f9c;margin-top:5px">' + h(d.ma) + ' · ' + h(d.bom) +
    (d.chang ? ' · ' + h(d.chang) : '') + '</div></div>' +
    '<div class="stk">' +
    '<div><div class="s1">Trạng thái</div><div class="s2">' + h(CT_TEN_TT[d.trang_thai] || d.trang_thai) + '</div></div>' +
    '<div><div class="s1">Mẻ ra</div><div class="s2">' + num(d.so_luong) + ' ' + h(d.dvt || '') + '</div></div>' +
    '<div><div class="s1">Nguyên liệu</div><div class="s2">' + d.dong.length + ' dòng</div></div></div>' +
    (d.chi_doc ? '<div style="padding:12px 14px">Đang ẩn giá vốn. Bạn chưa được cấp quyền xem giá vốn.</div>' : ctHopGiaVon(d.gia_von)) + '</div>';

  html += '<div class="sec">Nguyên liệu</div><div class="lst">' + d.dong.map(function (m) {
    return '<div class="li"><div class="lt"><div class="l1">' + h(m.ten || m.ma) + '</div>' +
      '<div class="l2">' + h(m.ma) +
      (m.note ? ' · <b style="color:#0b6bcb">' + h(m.note) + '</b>' : '') + '</div>' + ctDongNgung(m, false) + '</div>' +
      '<div style="text-align:right"><div class="amt">' + num(m.sl) + '</div>' +
      '<div class="l2">' + h(m.dvt || '') + '</div></div></div>';
  }).join('') + '</div>';

  if (d.ban_truoc.length || d.ban_sau.length) {
    html += '<div class="sec">Chuỗi phiên bản</div><div class="card" style="padding:12px 14px;font-size:13px;line-height:1.9">' +
      d.ban_sau.map(function (x) { return '⬆️ Bản sau: <a data-v="' + h(x) + '" style="color:#0b6bcb;font-weight:600">' + h(x) + '</a><br>'; }).join('') +
      '▪️ Bản này: <b>' + h(d.bom) + '</b><br>' +
      d.ban_truoc.map(function (x) { return '⬇️ Bản trước: <a data-v="' + h(x) + '" style="color:#0b6bcb;font-weight:600">' + h(x) + '</a><br>'; }).join('') +
      '</div>';
  }

  html += '<div class="sec">Lịch sử chỉnh sửa</div>' +
    ((d.lich_su || []).length ? '<div class="lst">' + d.lich_su.map(function (x) {
      return '<div class="li"><div class="lt"><div class="l1">' + h(x.nguoi) + '</div>' +
        '<div class="l2">' + h((x.luc || '').slice(0, 16)) + '</div>' +
        '<div style="font-size:13px;line-height:1.55;margin-top:5px">' +
        x.cau.slice(0, 3).map(h).join('<br>') + (x.cau.length > 3 ? '<br>và ' + (x.cau.length - 3) + ' thay đổi nữa' : '') +
        '</div></div></div>'; }).join('') + '</div>' :
      '<div class="emp" style="padding:24px"><div class="e2">Chưa có lần sửa nào được ghi nhận.</div></div>');

  var nut = '';
  if (d.trang_thai !== 'da_huy' && !d.chi_doc) {
    nut = '<button class="btn gh" id="ctHd" style="margin-bottom:9px">📖 Hướng dẫn chế biến</button>';
  }
  if (ctGhiSoDuoc()) nut += '<button class="btn gh" id="ctExcelMot" style="margin-bottom:9px">Xuất Excel</button>';
  if (ctSoanDuoc()) {
    if (d.trang_thai === 'nhap') {
      /* Nguoi soan thay Sua nhap va Bo nhap. Nut Ghi so CHI hien cho nguoi
         thuc su ghi so duoc; hien ra roi de may chu tu choi la lua nguoi
         dung. Ai khong ghi so duoc thi doc mot dong nhac ngay duoi nut. */
      nut += (ctGhiSoDuoc()
        ? '<div class="row2"><button class="btn gh" id="ctSua">✏️ Sửa nháp</button>' +
          '<button class="btn gr" id="ctGhiSo">✅ Ghi sổ</button></div>'
        : '<button class="btn gh" id="ctSua">✏️ Sửa nháp</button>' +
          '<div class="mut" style="margin:7px 0 0;font-size:13px">Lưu nháp xong nhờ bếp trưởng bấm Ghi sổ.</div>') +
        '<button class="btn gh" id="ctBo" style="margin-top:9px;color:#b3261e">Bỏ bản nháp này</button>';
    } else if (d.trang_thai !== 'da_huy') {
      /* v656 (anh Viet 13/11): bep sua cong thuc dang dung qua Phieu de xuat
         dieu chinh, Khai duyet moi ra phien ban moi. Nguoi ghi so van giu nut
         Dieu chinh thang. */
      nut += '<button class="btn' + (ctGhiSoDuoc() ? ' gh' : '') + '" id="ctDxDc"' + (ctGhiSoDuoc() ? ' style="margin-bottom:9px"' : '') +
        '>📝 Đề xuất điều chỉnh</button>';
      if (ctGhiSoDuoc()) nut += '<button class="btn" id="ctDc">🔁 Điều chỉnh (ra phiên bản mới)</button>';
    }
  }
  var b = frame('Công thức', html, nut ? { footer: nut } : {});
  b.onclick = function (e) {
    var v = e.target.closest('[data-v]');
    if (v) return go(function () { return scrCongThucXem(v.dataset.v); });
  };
  var nhd = document.getElementById('ctHd');
  if (nhd) nhd.onclick = function () { go(function () { return scrHuongDanSoan(d.ma, d.ten); }); };
  var nxm = document.getElementById('ctExcelMot');
  if (nxm) nxm.onclick = function () { ctXuatExcel(d.bom); };
  var sua = document.getElementById('ctSua');
  if (sua) sua.onclick = function () { ctNapSua(d); };
  var gs = document.getElementById('ctGhiSo');
  if (gs) gs.onclick = async function () {
    if (!await confirmSheet('Ghi sổ công thức?',
      'Bản ' + d.bom + ' thành bản đang dùng. Lệnh sản xuất từ giờ nổ theo bản này.' +
      '\n\nGhi sổ xong muốn đổi thì phải Điều chỉnh ra phiên bản mới.', 'Ghi sổ')) return;
    busy(1);
    try { var r = await api('vagabond.cong_thuc.ghi_so', { bom_nhap: d.bom }); busy(0); toast(r.ghi_chu, 6000); }
    catch (err) { busy(0); return toast(errMsg(err), 7000); }
    ctD.ds = null;
    go(scrCongThuc, true);
  };
  var bo = document.getElementById('ctBo');
  if (bo) bo.onclick = async function () {
    if (!await confirmSheet('Bỏ bản nháp?', 'Bản nháp ' + d.bom + ' sẽ bị bỏ. Các bản đã ghi sổ không bị đụng tới.', 'Bỏ nháp')) return;
    busy(1);
    try { var r = await api('vagabond.cong_thuc.bo_nhap', { bom_nhap: d.bom }); busy(0); toast(r.ghi_chu, 5000); }
    catch (err) { busy(0); return toast(errMsg(err), 7000); }
    ctD.ds = null;
    go(scrCongThuc, true);
  };
  var dxdc = document.getElementById('ctDxDc');
  if (dxdc) dxdc.onclick = function () { dxDieuChinh(d.bom); };
  var dc = document.getElementById('ctDc');
  if (dc) dc.onclick = async function () {
    busy(1);
    var r;
    try { r = await api('vagabond.cong_thuc.dieu_chinh', { bom_cu: d.bom }); }
    catch (err) { busy(0); return toast(errMsg(err), 7000); }
    busy(0);
    toast(r.ghi_chu, 7000);
    var d2;
    try { busy(1); d2 = await api('vagabond.cong_thuc.chi_tiet', { name: r.bom_nhap }); }
    catch (e2) { busy(0); return go(function () { return scrCongThucXem(r.bom_nhap); }, true); }
    busy(0);
    ctNapSua(d2);
  };
}

var ctNk = { nguoi: '', mon: '', ngay: 7 };
async function scrCongThucNhatKy() {
  frame('Nhật ký sửa công thức', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang tải lịch sử</div></div>');
  // Đổi sang ngày Sài Gòn trước khi lùi ngày; không phụ thuộc múi giờ máy khách.
  var den = new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Ho_Chi_Minh', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  var tu = new Date(den + 'T00:00:00Z'); tu.setUTCDate(tu.getUTCDate() - ctNk.ngay + 1);
  tu = [tu.getUTCFullYear(), String(tu.getUTCMonth() + 1).padStart(2, '0'), String(tu.getUTCDate()).padStart(2, '0')].join('-');
  var kq;
  try { kq = await api('vagabond.cong_thuc.nhat_ky', { nguoi: ctNk.nguoi || null, mon: ctNk.mon || null, tu_ngay: tu, den_ngay: den }); }
  catch (e) { frame('Nhật ký sửa công thức', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' + h(errMsg(e)) + '<br>Vui lòng tải lại màn hình.</div></div>'); return; }
  var ngay = [[7, '7 ngày'], [30, '30 ngày'], [90, '90 ngày']].map(function (x) {
    return '<div class="chip' + (ctNk.ngay === x[0] ? ' on' : '') + '" data-ctngay="' + x[0] + '">' + x[1] + '</div>'; }).join('');
  var tenNguoi = ctNk.nguoi, tenMon = ctNk.mon;
  (kq.nguoi || []).forEach(function (x) { if (x[0] === ctNk.nguoi) tenNguoi = x[1]; });
  (kq.mon || []).forEach(function (x) { if (x[0] === ctNk.mon) tenMon = x[1]; });
  var html = '<div style="padding-bottom:10px">' + locGon([{ ten: 'Khoảng ngày', ngay: 1, html: '<div class="chips">' + ngay + '</div>' }]) + '</div><div class="card">' +
    '<div class="fld" id="ctNkNguoi"><div class="fi">👤</div><div class="ft"><div class="fl">Người sửa</div><div class="fv">' + h(tenNguoi || 'Tất cả') + '</div></div><div class="fc">›</div></div>' +
    '<div class="fld" id="ctNkMon"><div class="fi">🍰</div><div class="ft"><div class="fl">Món</div><div class="fv">' + h(tenMon || 'Tất cả') + '</div></div><div class="fc">›</div></div></div>' +
    '<div class="sec">' + kq.tong + ' lần sửa</div>' +
    ((kq.ds || []).length ? '<div class="lst">' + kq.ds.map(function (x) { return '<div class="li" data-ctxoa="' + h(x.da_xoa || '') + '" data-ctnkbom="' + h(x.bom) + '"><div class="lt"><div class="l1">' + h(x.bom) + '</div><div class="l2">' + h(x.nguoi) + ' · ' + h((x.luc || '').slice(0, 16)) + '</div><div style="font-size:13px;margin-top:5px;line-height:1.5">' + x.cau.slice(0, 2).map(h).join('<br>') + (x.cau.length > 2 ? '<br>và ' + (x.cau.length - 2) + ' thay đổi nữa' : '') + '</div></div><div class="fc">›</div></div>'; }).join('') + '</div>' : '<div class="emp"><div class="e1">📖</div><div class="e2">Không có lần sửa nào trong bộ lọc này. Chọn khoảng ngày dài hơn để xem lại.</div></div>');
  var b = frame('Nhật ký sửa công thức', html);
  b.onclick = function (e) { var n = e.target.closest('[data-ctngay]'), d = e.target.closest('[data-ctnkbom]'); if (n) { ctNk.ngay = +n.dataset.ctngay; return scrCongThucNhatKy(); } if (d) return go(function () { return d.dataset.ctxoa ? scrCongThucDaXoa(d.dataset.ctxoa) : scrCongThucXem(d.dataset.ctnkbom); }); };
  document.getElementById('ctNkNguoi').onclick = function () { sheet('Chọn người sửa', [{ value: '', label: 'Tất cả' }].concat((kq.nguoi || []).map(function (x) { return { value: x[0], label: x[1] }; })), ctNk.nguoi, function (x) { ctNk.nguoi = x.value; scrCongThucNhatKy(); }, true); };
  document.getElementById('ctNkMon').onclick = function () { sheet('Chọn món', [{ value: '', label: 'Tất cả' }].concat((kq.mon || []).map(function (x) { return { value: x[0], label: x[1] }; })), ctNk.mon, function (x) { ctNk.mon = x.value; scrCongThucNhatKy(); }, true); };
}

async function scrCongThucDaXoa(name) {
  frame('Công thức đã xoá', '<div class="emp">Đang tải bản lưu</div>');
  try {
    var d = await api('vagabond.cong_thuc.ban_da_xoa', { name: name });
    frame('Công thức đã xoá', '<div class="card" style="padding:16px"><b>' + h(d.ten || d.ma) +
      '</b><div>' + h(d.bom) + '</div><div class="chip">Chỉ đọc</div><p>Mẻ ra: ' + num(d.so_luong) + ' ' + h(d.dvt || '') +
      '</p></div><div class="lst">' + d.dong.map(function (x) { return '<div class="li"><div class="lt"><div class="l1">' +
        h(x.ten || x.ma) + '</div><div class="l2">' + h(x.ma) + '</div></div><div>' + num(x.sl) + ' ' + h(x.dvt || '') + '</div></div>'; }).join('') + '</div>');
  } catch (e) { frame('Công thức đã xoá', '<div class="emp">' + h(errMsg(e)) + '</div>'); }
}

function ctNapSua(d) {
  ctE = {
    bom: d.bom, ma: d.ma, ten: d.ten, so_luong: d.so_luong, dvt: d.dvt, moi: 0,
    dong: d.dong.map(function (m) { return { ma: m.ma, ten: m.ten || m.ma, sl: m.sl, dvt: m.dvt, ngung: m.ngung }; })
  };
  go(scrCongThucSua, true);
}

/* v1073 bánh trong hộp theo mùa, số cho MỘT hộp, đọc từ Định mức mỗi lần mở màn sửa.
   Giữ ngoài ctE để Bản soạn dở không cất lại số Định mức cũ. */
var ctHop = { ma: '', ds: [] };
/* Bánh trong hộp chưa có dòng trong công thức đang sửa. THUẦN. */
function ctHopThieu(st) {
  if (ctHop.ma !== st.ma) return [];
  return ctHop.ds.filter(function (x) { return !st.dong.some(function (d) { return d.ma === x.ma; }); });
}

function scrCongThucSua() {
  var st = ctE;
  if (!st) return go(scrCongThuc, true);

  /* Vẽ riêng khối nút, không vẽ lại cả màn: ô đang gõ giữ nguyên, bàn phím không giật. */
  function veHop() {
    var cho = document.getElementById('ctHopCho');
    if (!cho || ctE !== st) return;
    var thieu = ctHopThieu(st);
    cho.innerHTML = thieu.length ? '<button class="btn gh" id="ctHop" style="margin-top:9px">+ Thêm bánh trong hộp</button>' +
      '<div style="font-size:13px;color:#5f6673;margin:7px 4px 0">Điền sẵn ' + thieu.length +
      ' loại bánh, số theo Định mức ở màn Kiểm bánh theo mùa. Bánh trừ ở kho nhập hộp.</div>' : '';
    var nut = document.getElementById('ctHop');
    if (nut) nut.onclick = function () {
      if (!(st.so_luong > 0)) return toast('Chưa nhập mẻ ra được bao nhiêu.');
      ctHopThieu(st).forEach(function (x) { st.dong.push({ ma: x.ma, ten: x.ten, sl: r3(x.sl * st.so_luong), dvt: x.dvt }); });
      draw();
    };
  }

  function draw() {
    var body = '<div class="card" style="padding:13px 14px">' +
      '<div style="font-size:16px;font-weight:700">' + h(st.ten) + '</div>' +
      '<div style="font-size:12px;color:#8a8f9c;margin-top:3px">' + h(st.ma) +
      (st.bom ? ' · sửa bản nháp ' + h(st.bom) : ' · công thức mới') + '</div>' +
      '<div class="qw" style="margin-top:11px"><div style="flex:1;min-width:0"><div class="lb">Một mẻ ra được</div>' +
      '<div class="qr"><div class="stp"><button data-fm>&minus;</button>' +
      '<input type="text" data-oso="1" inputmode="decimal" id="ctQ" value="' + st.so_luong + '"><button data-fp>+</button></div>' +
      '<div class="uml">' + h(st.dvt || '') + '</div></div></div></div></div>' +
      '<div class="sec">Nguyên liệu</div>' +
      (st.dong.length ? st.dong.map(function (m, i) {
        return '<div class="ic1"><div class="ih"><div class="n">' + (i + 1) + '</div>' +
          '<div class="in">' + h(m.ten) + '<div class="ig">' + h(m.ma) + '</div>' + ctDongNgung(m, true) + '</div>' +
          '<div class="del" data-x="' + i + '">&times;</div></div>' +
          '<div class="qw"><div style="flex:1;min-width:0"><div class="lb">Số lượng cho một mẻ</div>' +
          '<div class="qr"><div class="stp"><button data-m="' + i + '">&minus;</button>' +
          '<input type="text" data-oso="1" inputmode="decimal" data-q="' + i + '" value="' + m.sl + '">' +
          '<button data-p="' + i + '">+</button></div><div class="uml">' + h(m.dvt || '') + '</div></div></div></div></div>';
      }).join('') : '<div class="emp" style="padding:24px"><div class="e2">Chưa có dòng nguyên liệu nào</div></div>') +
      '<button class="btn gh" id="ctThem">+ Thêm nguyên liệu</button>' +
      '<div id="ctHopCho"></div>';

    var b = frame(st.bom ? 'Sửa công thức' : 'Công thức mới', body, {
      footer: '<div class="row2"><button class="btn gh" id="ctLuu">💾 Lưu nháp</button>' +
        '<button class="btn gr" id="ctLuuGhi">✅ Lưu và ghi sổ</button></div>'
    });
    b.addEventListener('input', function (e) {
      var t = e.target;
      if (t.id === 'ctQ') st.so_luong = parseFloat(t.value) || 0;
      if (t.dataset.q != null) st.dong[+t.dataset.q].sl = parseFloat(t.value) || 0;
    });
    b.onclick = function (e) {
      var t = e.target;
      if (t.hasAttribute && t.hasAttribute('data-fm')) { st.so_luong = Math.max(0, r3(st.so_luong - 1)); return draw(); }
      if (t.hasAttribute && t.hasAttribute('data-fp')) { st.so_luong = r3(st.so_luong + 1); return draw(); }
      if (t.dataset && t.dataset.x != null) { st.dong.splice(+t.dataset.x, 1); return draw(); }
      if (t.dataset && t.dataset.m != null) { var i = +t.dataset.m; st.dong[i].sl = Math.max(0, r3(st.dong[i].sl - 1)); return draw(); }
      if (t.dataset && t.dataset.p != null) { var j = +t.dataset.p; st.dong[j].sl = r3(st.dong[j].sl + 1); return draw(); }
    };
    veHop();
    document.getElementById('ctThem').onclick = async function () {
      /* Luật lõi QT-32 (Codex #877): bao bì chỉ vào công thức bánh thành phẩm. Món đầu ra
         nằm trong nhóm nguyên liệu, bán thành phẩm (nhân, kem, cốt) thì không mở Bao bì. */
      var nhomRa = null;
      try { nhomRa = ((await api('frappe.client.get_value', { doctype: 'Item', filters: { name: st.ma }, fieldname: 'item_group' })) || {}).item_group; } catch (e) { }
      if (!nhomRa) return toast('Chưa đọc được nhóm của món này, thử lại.');
      var baoBi = dxNhomChon(false).indexOf(nhomRa) < 0;
      mfgPickItem('Thêm nguyên liệu', dxNhomChon(baoBi), async function (code) {
        if (st.dong.some(function (x) { return x.ma === code; })) return toast('Nguyên liệu này đã có trong công thức');
        busy(1);
        try {
          var it = await api('frappe.client.get', { doctype: 'Item', name: code });
          st.dong.push({ ma: code, ten: it.item_name || code, sl: 0, dvt: it.stock_uom });
          draw();
        } catch (err) { toast(errMsg(err), 5000); } finally { busy(0); }
      });
    };
    async function luu(ghiSo) {
      if (!st.dong.length) return toast('Công thức phải có ít nhất một dòng nguyên liệu.');
      var ngung = st.dong.filter(function (x) { return x.ngung; });
      if (ngung.length) return toast('Đã ngừng dùng: ' + ngung.map(function (x) { return x.ten; }).join(', ') + '. Xoá dòng đó rồi thêm món thay.', 7000);
      if (st.dong.some(function (x) { return !(x.sl > 0); })) return toast('Có nguyên liệu chưa nhập số lượng.');
      if (!(st.so_luong > 0)) return toast('Chưa nhập mẻ ra được bao nhiêu.');
      if (ghiSo && !await confirmSheet('Lưu và ghi sổ?',
        'Công thức thành bản đang dùng ngay, lệnh sản xuất nổ theo bản này.' +
        (st.bom ? '' : ' Món chưa có công thức nào thì đây là bản đầu tiên.'), 'Ghi sổ')) return;
      busy(1);
      var dong = st.dong.map(function (x) { return { ma: x.ma, sl: x.sl, dvt: x.dvt }; });
      var ten_nhap = st.bom;
      try {
        if (!ten_nhap) {
          var r1 = await api('vagabond.cong_thuc.tao_moi',
            { ma_item: st.ma, so_luong: st.so_luong, dvt: st.dvt, dong: JSON.stringify(dong) });
          ten_nhap = r1.bom_nhap;
          st.bom = ten_nhap;
        } else {
          await api('vagabond.cong_thuc.sua_nhap',
            { bom_nhap: ten_nhap, so_luong: st.so_luong, dong: JSON.stringify(dong) });
        }
        if (ghiSo) {
          var r2 = await api('vagabond.cong_thuc.ghi_so', { bom_nhap: ten_nhap });
          busy(0);
          toast(r2.ghi_chu, 6000);
        } else {
          busy(0);
          toast('Đã lưu bản nháp ' + ten_nhap + '. Ghi sổ lúc nào cũng được.', 5000);
        }
      } catch (err) { busy(0); return toast(errMsg(err), 7000); }
      ctE = null;
      ctD.ds = null;
      go(scrCongThuc, true);
    }
    document.getElementById('ctLuu').onclick = function () { luu(false); };
    document.getElementById('ctLuuGhi').onclick = function () { luu(true); };
  }
  /* Mỗi lần mở là một lượt đọc mới, chưa đọc xong thì chưa có nút: không điền theo số cũ (Codex PR 1053). */
  var luot = ctHop = { ma: st.ma, ds: [] };
  draw();
  api('vagabond.cong_thuc.banh_trong_hop', { ma_item: st.ma }).then(function (r) {
    if (ctHop !== luot) return;
    ctHop.ds = r || [];
    veHop();
  }).catch(function () { /* đọc hỏng thì không hiện nút, phần còn lại của màn vẫn dùng được */ });
}
