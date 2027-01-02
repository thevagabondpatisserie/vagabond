/* ================= HOP THOAI DUNG CHUNG =================
   Anh Viet 13/08/2026: "phai bien thanh dang chip het de chon chu khong
   phai dang go 1 hay 2 tho so nhu the nay. Ca header cung xau not
   (app....says)".

   window.prompt / confirm / alert cua trinh duyet deo san cai header
   "app.thevagabondpatisserie.com says", khong doi mau duoc, khong bo chip
   vao duoc, va tren dien thoai thi hien giua man khong theo giao dien app.
   Bo nay dung lai khung overlay sh/shb/shh/shl da co san cua pickDate nen
   khong them mot dong CSS nao.

   Tat ca deu tra Promise: cho gan phai await, va ham bao no phai la async.
   Rieng baoTin chi hien roi thoi nen goi khong can await cung duoc. */

function hopKhung(tuaDe, thanHtml, chanHtml) {
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>' + h(tuaDe || '') + '</b><div class="x" role="button" tabindex="0" aria-label="Đóng" data-phim="1">&times;</div></div>' +
    '<div class="shl" style="padding:14px 16px 16px">' + thanHtml +
    (chanHtml ? '<div style="display:flex;gap:8px;margin-top:14px">' + chanHtml + '</div>' : '') +
    '</div>';
  ov.appendChild(box);
  document.body.appendChild(ov);
  return { ov: ov, box: box, dong: function () { try { ov.remove(); } catch (e) { } } };
}

/* Chon mot trong nhieu lua chon, moi cai mot chip bam duoc.
   luaChon: [{k, nhan, mo_ta}]. Tra ve k, hoac null neu thoi. */
/* boTim: danh sách ngắn quen mặt (cách trả tiền) thì bỏ ô tìm, để máy bảng không bật bàn phím che nút. */
function hoiChon(tuaDe, moTa, luaChon, kDangChon, boTim) {
  return new Promise(function (xong) {
    var than = (moTa ? '<div style="font-size:var(--ui-fs-15,13.5px);line-height:1.6;color:var(--ui-text-2,#4b5563);margin-bottom:12px">' + moTa + '</div>' : '');
    /* Danh sach dai thi them o tim. Hop chon tai khoan, chon nha cung cap,
       chon nhom tai san deu di qua day, nen mot cho nay lo cho nhieu man. */
    if (!boTim) than += vgbOTim('hcTim', (luaChon || []).length, '🔎 Gõ để tìm nhanh');
    (luaChon || []).forEach(function (x) {
      var chon = kDangChon != null && x.k === kDangChon;
      than += '<div data-hc="' + h(String(x.k)) + '" role="button" tabindex="0" data-phim="1" style="display:flex;align-items:flex-start;gap:11px;padding:13px 14px;border-radius:var(--ui-r-18,14px);margin-bottom:9px;cursor:pointer;border:1px solid #d5dae1;'
        + (chon ? 'background:var(--ui-hc-chon,#0f766e);color:#fff' : 'background:var(--ui-hc-nen,#f4f6f9);color:var(--ui-ink,#20242e)') + '">'
        /* v530: chi ve o bieu tuong khi muc CO bieu tuong. Dau cham mac dinh
           khong noi gi voi nguoi dung (anh Viet 25/09/2026: "nhin mat tham mi
           va khong ro rang"). */
        + (x.icon ? '<div class="hcic" style="font-size:20px;line-height:1.2;flex:0 0 auto">' + x.icon + '</div>' : '')
        + '<div style="flex:1;min-width:0">'
        + '<div style="font-size:15px;font-weight:700">' + h(x.nhan) + '</div>'
        + (x.mo_ta ? '<div style="font-size:var(--ui-fs-13,12.5px);line-height:1.5;margin-top:3px;' + (chon ? 'color:var(--ui-hc-mo-chon,#d6f5f0)' : 'color:var(--ui-text-3,#6b7280)') + '">' + h(x.mo_ta) + '</div>' : '')
        + '</div></div>';
    });
    var k = hopKhung(tuaDe, than, '<button class="btn gh" data-hcx style="flex:1;margin:0">Thôi</button>');
    /* Loc theo ca nhan lan mo ta: nho gia von hay so tai khoan nam trong mo
       ta thi go so cung ra. */
    if (!boTim) vgbNoiOTim(k.box, 'hcTim', '[data-hc]');
    try { var _ot = k.box.querySelector('#hcTim'); if (_ot) _ot.focus(); } catch (e) { }
    var tra = function (v) { k.dong(); xong(v); };
    k.box.onclick = function (e) {
      if (e.target.closest('.x') || e.target.closest('[data-hcx]')) return tra(null);
      var el = e.target.closest('[data-hc]');
      if (el) tra(el.getAttribute('data-hc'));
    };
    k.ov.onclick = function (e) { if (e.target === k.ov) tra(null); };
  });
}

/* v582: chon NHIEU muc, bam de bat tat tung muc, bam nut chot moi tra ve.
   Dung cho goi chuc vu: mot nguoi giu duoc nhieu goi, quyen cong don (anh
   Viet 06/10/2026). Tra ve mang k theo thu tu danh sach, hoac null neu thoi.
   Chua chon muc nao thi nut chot mo nhat va bam khong an. */
/* v976: chuRong (chữ nút khi chưa chọn mục nào) có thì được chốt danh sách rỗng, trả []. */
function hoiChonNhieu(tuaDe, moTa, luaChon, dsDangChon, nhanNut, chuRong) {
  return new Promise(function (xong) {
    var dang = {};
    (dsDangChon || []).forEach(function (k) { dang[String(k)] = 1; });
    var than = (moTa ? '<div style="font-size:var(--ui-fs-15,13.5px);line-height:1.6;color:var(--ui-text-2,#4b5563);margin-bottom:12px">' + moTa + '</div>' : '');
    /* Codex #449 P2: hon 8 muc thi phai co o tim (AGENTS.md "Chon la tim"),
       giong hoiChon. Loc theo ten lan mo ta. */
    than += vgbOTim('hcnTim', (luaChon || []).length, '🔎 Gõ để tìm nhanh');
    (luaChon || []).forEach(function (x) {
      than += '<div data-hcn="' + h(String(x.k)) + '" role="button" tabindex="0" data-phim="1" style="display:flex;align-items:flex-start;gap:11px;padding:13px 14px;border-radius:var(--ui-r-18,14px);margin-bottom:9px;cursor:pointer;border:1px solid #d5dae1;min-height:44px;box-sizing:border-box">'
        + '<div data-hcn-o style="flex:0 0 auto;width:22px;height:22px;border-radius:7px;border:2px solid #0f766e;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14px"></div>'
        + (x.icon ? '<div class="hcic" style="font-size:20px;line-height:1.2;flex:0 0 auto">' + x.icon + '</div>' : '')
        + '<div style="flex:1;min-width:0">'
        + '<div style="font-size:15px;font-weight:700">' + h(x.nhan) + '</div>'
        + (x.mo_ta ? '<div data-hcn-m style="font-size:var(--ui-fs-13,12.5px);line-height:1.5;margin-top:3px">' + h(x.mo_ta) + '</div>' : '')
        + '</div></div>';
    });
    var k = hopKhung(tuaDe, than,
      '<button class="btn gh" data-hcx style="flex:1;margin:0">Thôi</button>' +
      '<button class="btn" data-hcn-xong style="flex:2;margin:0">' + h(nhanNut || 'Lưu') + '</button>');
    var ve = function () {
      var so = 0;
      Array.prototype.forEach.call(k.box.querySelectorAll('[data-hcn]'), function (el) {
        var co = !!dang[el.getAttribute('data-hcn')];
        if (co) so++;
        el.style.background = co ? 'var(--ui-hc-chon,#0f766e)' : 'var(--ui-hc-nen,#f4f6f9)';
        el.style.color = co ? '#fff' : 'var(--ui-ink,#20242e)';
        var o = el.querySelector('[data-hcn-o]');
        if (o) { o.textContent = co ? '✓' : ''; o.style.background = co ? '#fff' : 'transparent'; o.style.color = '#0f766e'; }
        var m = el.querySelector('[data-hcn-m]');
        if (m) m.style.color = co ? 'var(--ui-hc-mo-chon,#d6f5f0)' : 'var(--ui-text-3,#6b7280)';
      });
      var nut = k.box.querySelector('[data-hcn-xong]');
      if (nut) { nut.style.opacity = so || chuRong ? '1' : '.45'; nut.textContent = !so && chuRong ? chuRong : (nhanNut || 'Lưu') + (so ? ' (' + so + ')' : ''); }
      return so;
    };
    ve();
    vgbNoiOTim(k.box, 'hcnTim', '[data-hcn]');
    var tra = function (v) { k.dong(); xong(v); };
    k.box.onclick = function (e) {
      if (e.target.closest('.x') || e.target.closest('[data-hcx]')) return tra(null);
      if (e.target.closest('[data-hcn-xong]')) {
        var ra = (luaChon || []).map(function (x) { return String(x.k); }).filter(function (x) { return dang[x]; });
        if (!ra.length && !chuRong) return;
        return tra(ra);
      }
      var el = e.target.closest('[data-hcn]');
      if (!el) return;
      var kk = el.getAttribute('data-hcn');
      if (dang[kk]) delete dang[kk]; else dang[kk] = 1;
      ve();
    };
    k.ov.onclick = function (e) { if (e.target === k.ov) tra(null); };
  });
}

/* Nhap mot dong chu. tuyChon: {kieu: 'text'|'number'|'email', goi_y, nhieu_dong,
   bat_buoc, don_vi, khong_ngan (o number la day chu so nhu dien thoai, ghi ly do), nut (chu nut dong y, mac dinh Xong), kiem (ham nhan chu da go,
   tra cau loi thi giu hop lai)} */
function hoiChu(tuaDe, nhan, macDinh, tuyChon) {
  var o = tuyChon || {};
  return new Promise(function (xong) {
    var oNhap = o.nhieu_dong
      ? '<textarea id="hqIn" class="tin" rows="3" style="margin:0" placeholder="' + h(o.goi_y || '') + '">' + h(macDinh || '') + '</textarea>'
      : '<input id="hqIn" class="tin" style="margin:0" type="' + (o.kieu === 'number' ? 'tel' : (o.kieu || 'text'))
        + '"' + (o.kieu !== 'number' ? '' : (o.khong_ngan ? ' data-khong-ngan="' + h(o.khong_ngan) + '"' : ' data-oso="tien"'))
        + ' inputmode="' + (o.kieu === 'number' ? 'numeric' : 'text') + '" placeholder="' + h(o.goi_y || '')
        + '" value="' + h(macDinh == null ? '' : String(macDinh)) + '">';
    var than = (nhan ? '<div style="font-size:13.5px;color:#4b5563;margin-bottom:9px;line-height:1.6">' + nhan + '</div>' : '') + oNhap
      + '<div id="hqLoi" style="display:none;font-size:12.5px;color:#b3261e;margin-top:7px"></div>';
    var k = hopKhung(tuaDe, than,
      '<button class="btn gh" data-hqx style="flex:1;margin:0">Thôi</button>'
      + '<button class="btn" data-hqok style="flex:2;margin:0">' + h(o.nut || 'Xong') + '</button>');
    var inp = k.box.querySelector('#hqIn');
    var loi = k.box.querySelector('#hqLoi');
    var tra = function (v) { k.dong(); xong(v); };
    var gui = function () {
      var v = String(inp.value == null ? '' : inp.value).trim();
      if (o.bat_buoc && !v) { loi.textContent = 'Chỗ này bắt buộc điền.'; loi.style.display = 'block'; inp.focus(); return; }
      var sai = o.kiem ? o.kiem(v) : '';
      if (sai) { loi.textContent = sai; loi.style.display = 'block'; inp.focus(); return; }
      tra(v);
    };
    k.box.onclick = function (e) {
      if (e.target.closest('.x') || e.target.closest('[data-hqx]')) return tra(null);
      if (e.target.closest('[data-hqok]')) return gui();
    };
    k.ov.onclick = function (e) { if (e.target === k.ov) tra(null); };
    if (inp) {
      inp.onkeydown = function (e) { if (e.key === 'Enter' && !o.nhieu_dong) { e.preventDefault(); gui(); } };
      setTimeout(function () { try { inp.focus(); if (o.viet_tiep) { var co = inp.value; inp.value = ''; inp.value = co; } else inp.select(); } catch (e) { } }, 60);
    }
  });
}

/* Nhap so tien. Tra ve so, hoac null neu thoi. Bo moi ky tu khong phai so
   ngay luc go nen dan tu Excel co dau cham cung an. */
function hoiSo(tuaDe, nhan, macDinh) {
  return new Promise(function (xong) {
    hoiChu(tuaDe, nhan, macDinh ? String(macDinh) : '', { kieu: 'number', goi_y: '0' }).then(function (v) {
      if (v === null) return xong(null);
      var n = Number(String(v).replace(/[^0-9]/g, '')) || 0;
      xong(n);
    });
  });
}

/* Chon ngay bang lich co san, tra ve dang YYYY-MM-DD hoac null.

   Tham so tuaDe khong bat buoc. Anh Viet 18/08/2026: *"Popup chon ngay doi
   tu 'Chon ngay' thanh 'Chon ngay tao hop dong'"*. Doi thang chu trong
   pickDate thi ba cho goi khac cung bi doi theo, nen truyen tua de vao chu
   khong sua chu co san. */
function hoiNgay(macDinhIso, tuaDe) {
  return new Promise(function (xong) {
    var da = false;
    pickDate(macDinhIso || today(), function (v) { da = true; xong(v || null); }, tuaDe);
    // pickDate dong bang nut x thi khong goi cb, nen doi khung bien mat roi
    // tra null - khong lam vay thi cho await treo mai.
    var canh = setInterval(function () {
      if (da) return clearInterval(canh);
      if (!document.querySelector('.sh')) { clearInterval(canh); xong(null); }
    }, 250);
  });
}

/* Hoi co hay khong. Thay window.confirm. */
function hoiCo(tuaDe, noiDung, nhanOk, nguyHiem) {
  return new Promise(function (xong) {
    var than = '<div style="font-size:14px;line-height:1.7;color:#374151;white-space:pre-wrap">' + h(noiDung || '') + '</div>';
    var k = hopKhung(tuaDe, than,
      '<button class="btn gh" data-hkx style="flex:1;margin:0">Thôi</button>'
      + '<button class="btn" data-hkok style="flex:2;margin:0'
      + (nguyHiem ? ';background:#b3261e;border-color:#b3261e' : '') + '">' + h(nhanOk || 'Đồng ý') + '</button>');
    var tra = function (v) { k.dong(); xong(v); };
    k.box.onclick = function (e) {
      if (e.target.closest('.x') || e.target.closest('[data-hkx]')) return tra(false);
      if (e.target.closest('[data-hkok]')) return tra(true);
    };
    k.ov.onclick = function (e) { if (e.target === k.ov) tra(false); };
  });
}

/* Bao mot tin. Thay window.alert. Goi khong can await. */
function baoTin(noiDung, tuaDe) {
  var than = '<div style="font-size:14px;line-height:1.7;color:#374151;white-space:pre-wrap">' + h(String(noiDung == null ? '' : noiDung)) + '</div>';
  var k = hopKhung(tuaDe || 'Thông báo', than, '<button class="btn" data-hbok style="flex:1;margin:0">Đã hiểu</button>');
  k.box.onclick = function (e) { if (e.target.closest('.x') || e.target.closest('[data-hbok]')) k.dong(); };
  k.ov.onclick = function (e) { if (e.target === k.ov) k.dong(); };
  return k;
}

/* Hai ham boc de thay the co hoc window.prompt va window.confirm. Giu dung
   thu tu tham so cua ban goc nen doi cho goi chi viec them await. */
function hoiNhap(nhan, macDinh, tuaDe) { return hoiChu(tuaDe || 'Nhập thông tin', nhan, macDinh); }
function xacNhan(noiDung, tuaDe, nhanOk) { return hoiCo(tuaDe || 'Xác nhận', noiDung, nhanOk); }

function pickDate(cur, cb, tuaDe) {
  var base = /^\d{4}-\d{2}-\d{2}$/.test(cur || '') ? cur : today();
  var sel = base, pp = base.split('-'), vy = +pp[0], vm = +pp[1] - 1;
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>' + h(tuaDe || 'Chọn ngày') + '</b><div class="x">&times;</div></div>' +
    '<div class="shl" style="padding:6px 12px 16px"></div>';
  var bd = box.querySelector('.shl');
  function close() { try { ov.remove(); } catch (x) { } }
  /* v720 (Codex #658 HRQA03): ô ngày, nút đổi tháng, ngày nhanh là nút với bàn phím: role, tabindex,
     data-phim (bộ phím chung bấm hộ Enter, Space), tên đọc được, ngày đang chọn aria-pressed, hôm nay
     aria-current. Mũi tên trái phải lên xuống đi một ngày, một tuần. Đóng thì bộ hộp chung trả tiêu điểm. */
  var PHIM = ' role="button" tabindex="0" data-phim="1"';
  function nav(t) { return '<div data-p="' + t + '"' + PHIM + ' aria-label="' + (t < 0 ? 'Tháng trước' : 'Tháng sau') + '" style="width:46px;height:46px;border-radius:14px;background:#f2f4f8;display:flex;align-items:center;justify-content:center;font-size:22px;color:#3a4152;cursor:pointer">' + (t < 0 ? '&#8249;' : '&#8250;') + '</div>'; }
  function quick(n, lb) { return '<div data-q="' + n + '"' + PHIM + ' style="flex:1;height:46px;border-radius:14px;background:#f2f4f8;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:600;color:#3a4152;cursor:pointer">' + lb + '</div>'; }
  var THU = ['Chủ nhật', 'Thứ hai', 'Thứ ba', 'Thứ tư', 'Thứ năm', 'Thứ sáu', 'Thứ bảy'];
  function tenNgay(y, m, d) { return THU[new Date(y, m, d).getDay()] + ', ' + d + ' tháng ' + (m + 1) + ' năm ' + y; }
  function oNgay(v) { return bd.querySelector('[data-dd="' + v + '"]'); }
  function dat(o) { if (o) { try { o.focus(); } catch (x) { } } }
  function draw() {
    var st = (new Date(vy, vm, 1).getDay() + 6) % 7, dim = new Date(vy, vm + 1, 0).getDate(), td = today();
    var s = '<div style="display:flex;align-items:center;gap:8px;padding:4px 0 10px">' + nav(-1) +
      '<b style="flex:1;text-align:center;font-size:16.5px">Tháng ' + (vm + 1) + ' / ' + vy + '</b>' + nav(1) + '</div>' +
      '<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:5px;font-size:12px;color:#8a90a0;text-align:center;padding-bottom:5px">' +
      'T2,T3,T4,T5,T6,T7,CN'.split(',').map(function (x) { return '<div>' + x + '</div>'; }).join('') +
      '</div><div style="display:grid;grid-template-columns:repeat(7,1fr);gap:5px">';
    for (var k = 0; k < st; k++) s += '<div></div>';
    for (var d = 1; d <= dim; d++) {
      var v = vy + '-' + pad(vm + 1) + '-' + pad(d);
      var stl = v === sel ? 'background:#111827;color:#fff;font-weight:700' : (v === td ? 'background:#e6efff;color:#1b4dd8;font-weight:700' : 'background:#f7f8fb;color:#20242e');
      s += '<div data-dd="' + v + '"' + PHIM + ' aria-label="' + tenNgay(vy, vm, d) + (v === td ? ', hôm nay' : '') + '" aria-pressed="' + (v === sel) + '"' + (v === td ? ' aria-current="date"' : '') +
        ' style="height:46px;display:flex;align-items:center;justify-content:center;border-radius:14px;font-size:15.5px;cursor:pointer;' + stl + '">' + d + '</div>';
    }
    s += '</div><div style="display:flex;gap:8px;padding-top:14px">' + quick(0, 'Hôm nay') + quick(1, 'Ngày mai') + quick(7, 'Sau 7 ngày') + '</div>';
    bd.innerHTML = s;
  }
  box.onclick = function (e) {
    if (e.target.closest('.x')) return close();
    var p = e.target.closest('[data-p]');
    if (p) { vm += +p.dataset.p; if (vm < 0) { vm = 11; vy--; } if (vm > 11) { vm = 0; vy++; } draw(); return dat(bd.querySelector('[data-p="' + p.dataset.p + '"]')); }
    var q = e.target.closest('[data-q]');
    if (q) { var dt = new Date(); dt.setDate(dt.getDate() + (+q.dataset.q)); close(); return cb(iso(dt)); }
    var dd = e.target.closest('[data-dd]');
    if (dd) { close(); return cb(dd.dataset.dd); }
  };
  box.onkeydown = function (e) {
    var dd = e.target && e.target.closest && e.target.closest('[data-dd]');
    var buoc = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 }[e.key];
    if (!dd || !buoc) return;
    e.preventDefault();
    var a = dd.dataset.dd.split('-'), t = new Date(+a[0], +a[1] - 1, +a[2] + buoc), v = iso(t);
    if (!oNgay(v)) { vy = t.getFullYear(); vm = t.getMonth(); draw(); }
    dat(oNgay(v));
  };
  ov.onclick = function (e) { if (e.target === ov) close(); };
  ov.appendChild(box); document.body.appendChild(ov); draw();
  /* Mở ra thì tiêu điểm ở ngày đang chọn (không có trong tháng đang xem thì ô đầu tháng). */
  dat(oNgay(sel) || bd.querySelector('[data-dd]'));
}
/* ---- anh dinh kem, tien do, quy tam ung cho phieu mua hang test ---- */
/* Anh Viet bo tai khoan OCB ngay 28/08/2026. KHONG go cung tai khoan quy
   nua: go cung thi bo mot ngan hang la phieu van chi tu quy khong con
   dung, ma khong ai thay. Hoi he mot lan roi nho lai. */
var RND_QUY_TK = null;
async function rndQuyTk() {
  if (RND_QUY_TK !== null) return RND_QUY_TK;
  try { var q = await api('vagabond.ho_so_tt.tk_quy_tam_ung', {}); RND_QUY_TK = (q && q.tai_khoan) || ''; }
  catch (e) { RND_QUY_TK = ''; }
  return RND_QUY_TK;
}
/* Phieu lap truoc 28/08/2026 mang chu 'Quy OCB'. Doi nhan tren man hinh ma
   khong doc duoc chu cu la nhung phieu do tut ve o 'Khac' va con so tien do
   cua chung sai ngay. Doc ca hai, ghi ra mot. */
function rndQuyCu(v) {
  var x = String(v || '').trim();
  if (!x || x === 'Quỹ OCB') return 'Quỹ tạm ứng';
  return x;
}
var RND_NCC_LE = 'NCC lẻ - mua hàng test (R&D)';
function rndLaThuMua() { return hasRole('Purchase User') || hasRole('Accounts User') || hasRole('System Manager'); }
function rndAnhDs(v) { return String(v || '').split('\n').map(function (x) { return x.trim(); }).filter(Boolean); }
function rndAnhChuoi(a) { return (a || []).join('\n'); }
/* THUẦN: bề ngang ảnh khi phóng to: cỡ gốc, ít nhất gấp đôi và nhiều nhất gấp bốn lúc vừa màn. */
function rndCoTo(vua, goc) { return Math.round(Math.min(Math.max(goc || 0, vua * 2), vua * 4)); }
/* Xem ảnh to, một chỗ cho cả app. Bấm vào ảnh thì phóng tới đúng chỗ vừa bấm rồi kéo để xem (chữ nhỏ trên ảnh chuyển khoản),
   bấm lần nữa về vừa màn. Bấm nền tối, dấu nhân, phím Esc hay nút quay lại thì đóng.
   Ảnh có mốc lịch sử riêng, mang CÙNG số nấc vgbD với màn bên dưới: nút quay lại chỉ đóng ảnh, vgbXuLyPopstate thấy
   nấc không đổi nên không cắt màn (Codex #1069). Đóng bằng cách khác thì tự lùi bỏ mốc đó. */
function rndXemAnh(url) {
  var ov = document.createElement('div'), truoc = document.activeElement, moc = 'a' + Date.now() + Math.random();
  ov.className = 'xanh-to';
  ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Xem ảnh');
  ov.style.cssText = 'position:fixed;inset:0;z-index:9999;background:rgba(0,0,0,.92)';
  ov.innerHTML = '<div data-xcuon style="position:absolute;inset:0;display:flex;overflow:auto;-webkit-overflow-scrolling:touch;padding:16px;box-sizing:border-box">' +
    '<img src="' + h(url) + '" alt="Ảnh phóng to" referrerpolicy="no-referrer" style="margin:auto;flex:none;max-width:100%;max-height:100%;border-radius:8px;cursor:zoom-in"></div>' +
    '<button type="button" data-xdong aria-label="Đóng ảnh" style="position:absolute;top:calc(env(safe-area-inset-top,0px) + 8px);right:10px;width:48px;height:48px;border:0;border-radius:50%;background:rgba(0,0,0,.6);color:#fff;font-size:30px;line-height:1;cursor:pointer">&times;</button>';
  var c = ov.querySelector('[data-xcuon]'), im = ov.querySelector('img'), nut = ov.querySelector('[data-xdong]'), to = false;
  function dong() {
    if (!ov.isConnected) return;
    ov.remove();
    window.removeEventListener('keydown', phim, true); window.removeEventListener('popstate', dong);
    try { if (history.state && history.state.vgbAnh === moc) history.back(); } catch (e) { }
    if (truoc && truoc.isConnected && truoc.focus) try { truoc.focus({ preventScroll: true }); } catch (e) { }
  }
  function phim(e) { if (e.key === 'Escape' || e.key === 'Esc') { e.preventDefault(); e.stopPropagation(); dong(); } }
  im.onclick = function (e) {
    e.stopPropagation();
    var r = im.getBoundingClientRect(), x = (e.clientX - r.left) / (r.width || 1), y = (e.clientY - r.top) / (r.height || 1);
    to = !to;
    im.style.maxWidth = im.style.maxHeight = to ? 'none' : '100%';
    im.style.width = to ? rndCoTo(r.width, im.naturalWidth / (window.devicePixelRatio || 1)) + 'px' : '';
    im.style.cursor = to ? 'zoom-out' : 'zoom-in';
    if (to) { c.scrollLeft = x * im.offsetWidth + 16 - c.clientWidth / 2; c.scrollTop = y * im.offsetHeight + 16 - c.clientHeight / 2; }
  };
  im.onerror = function () { c.innerHTML = '<div style="margin:auto;color:#fff;font-size:16px;line-height:1.5;text-align:center">Không tải được ảnh.<br>Đường dẫn ảnh có thể đã hết hạn, xem lại trên kênh khách nhắn.</div>'; };
  ov.onclick = dong; nut.onclick = function (e) { e.stopPropagation(); dong(); };
  window.addEventListener('keydown', phim, true); window.addEventListener('popstate', dong);
  document.body.appendChild(ov);
  try {
    var nac = S.stack.length - 1;
    history.replaceState({ vgbD: nac }, '', location.href);
    history.pushState({ vgbD: nac, vgbAnh: moc }, '', location.href);
  } catch (e) { }
  nut.focus({ preventScroll: true });
}
/* luoi anh. sua = true thi hien nut them va nut xoa */
function rndAnhLuoi(urls, sua, tag) {
  var o = '<div class="rndAnh" data-tag="' + h(tag || '') + '" style="display:flex;flex-wrap:wrap;gap:8px' + (sua ? ';margin-bottom:11px' : ';margin-top:7px') + '">';
  (urls || []).forEach(function (u, i) {
    o += '<div style="position:relative;width:' + (sua ? 68 : 54) + 'px;height:' + (sua ? 68 : 54) + 'px;border-radius:9px;overflow:hidden;border:1px solid #e3e6ec;background:#f5f6f8">' +
      '<img src="' + h(u) + '" data-anh="' + h(u) + '" loading="lazy" style="width:100%;height:100%;object-fit:cover;display:block">' +
      (sua ? '<span data-xoa="' + i + '" style="position:absolute;top:0;right:0;width:22px;height:22px;line-height:21px;text-align:center;background:rgba(0,0,0,.62);color:#fff;font-size:15px;border-bottom-left-radius:9px">&times;</span>' : '') +
      '</div>';
  });
  if (sua) o += '<button type="button" data-them style="width:68px;height:68px;border-radius:9px;border:1px dashed #b9c0cc;background:#fafbfc;color:#6b7280;font-size:11.5px;line-height:1.3;padding:4px">\uD83D\uDCF7<br>Thêm ảnh</button>';
  o += '</div>';
  return o;
}
/* gan hanh vi cho luoi anh trong pham vi root. layDs() tra ve mang hien tai, cb(dsMoi) goi sau moi thay doi */
function rndGanAnh(root, tag, layDs, cb) {
  if (!root) return;
  var el = root.querySelector('.rndAnh[data-tag="' + tag + '"]');
  if (!el) return;
  el.onclick = function (e) {
    var im = e.target.closest('[data-anh]');
    if (im) return rndXemAnh(im.getAttribute('data-anh'));
    var x = e.target.closest('[data-xoa]');
    if (x) { var ds = layDs().slice(); ds.splice(+x.getAttribute('data-xoa'), 1); return cb(ds); }
    if (!e.target.closest('[data-them]')) return;
    var inp = document.createElement('input');
    inp.type = 'file'; inp.accept = 'image/*'; inp.multiple = true; inp.style.display = 'none';
    inp.onchange = async function () {
      var fs = Array.prototype.slice.call(this.files || []);
      var self = this;
      if (!fs.length) { self.remove(); return; }
      busy(1);
      var ds = layDs().slice(), loi = 0;
      for (var i = 0; i < fs.length; i++) {
        try { ds.push(await vxUpAnh(fs[i])); } catch (err) { loi++; }
      }
      busy(0); self.remove();
      if (loi) toast('Có ' + loi + ' ảnh không tải lên được, vui lòng thử lại', 4200);
      cb(ds);
    };
    document.body.appendChild(inp); inp.click();
  };
}
function rndTienDo(items) {
  var t = { tong: (items || []).length, mua: 0, khong: 0, chua: 0, tien: 0, ocb: 0, anh: 0 };
  (items || []).forEach(function (x) {
    if (x.trang_thai_dong === 'Đã mua') {
      t.mua++; t.tien += Number(x.gia) || 0;
      if (rndQuyCu(x.tra_bang) === 'Quỹ tạm ứng') t.ocb += Number(x.gia) || 0;
      if (rndAnhDs(x.anh_chung_tu).length) t.anh++;
    } else if (x.trang_thai_dong === 'Không mua được') t.khong++;
    else t.chua++;
  });
  return t;
}
function rndThanh(t) {
  if (!t.tong) return '';
  var pc = Math.round((t.mua + t.khong) * 100 / t.tong);
  return '<div style="margin:9px 0 1px"><div style="height:6px;border-radius:99px;background:#e8eaef;overflow:hidden">' +
    '<div style="height:100%;width:' + pc + '%;background:#0B7C93;transition:width .25s"></div></div>' +
    '<div style="font-size:12.5px;color:#6b7280;margin-top:6px">' + t.mua + '/' + t.tong + ' đã mua' +
    (t.khong ? ' · ' + t.khong + ' không mua được' : '') +
    (t.chua ? ' · ' + t.chua + ' chưa mua' : '') + '</div></div>';
}
function rndTre(d) {
  return !!(d && d.ngay_can && String(d.ngay_can).slice(0, 10) < today() &&
    (d.trang_thai === 'Mới tạo' || d.trang_thai === 'Đang xử lý'));
}
function rndBlank() {
  return { ten_hang: '', so_luong: '', link_tham_khao: '', anh_dinh_kem: '', yeu_cau_them: '', can_hoa_don: 0, trang_thai_dong: 'Chưa mua', ncc: '', sdt_ncc: '', gia: 0, tra_bang: 'Quỹ tạm ứng', anh_chung_tu: '', ghi_chu_mua: '' };
}
function rndCopy(x) {
  var o = rndBlank(), k;
  for (k in o) if (x && x[k] !== undefined && x[k] !== null) o[k] = x[k];
  if (x && x.name) o.name = x.name;
  if (x && x.idx) o.idx = x.idx;
  return o;
}
function rndMoney(n) { n = Number(n) || 0; return n.toLocaleString('vi-VN'); }
function rndLbl(t) { return '<div style="font-size:12.5px;font-weight:700;color:#6b7280;margin:2px 0 5px">' + h(t) + '</div>'; }
function rndSeg(nm, opts, cur) {
  return '<div style="display:flex;gap:7px;margin-bottom:11px">' + opts.map(function (o) {
    return '<button type="button" class="btn' + (o === cur ? '' : ' gh') + '" data-seg="' + h(nm) + '" data-v="' + h(o) + '" style="flex:1;height:42px;font-size:13.5px;padding:0 4px">' + h(o) + '</button>';
  }).join('') + '</div>';
}
function rndInp(id, ph, val, num) {
  return '<input class="nt" id="' + id + '" placeholder="' + h(ph) + '" value="' + h(val === 0 ? '' : (val || '')) + '"' +
    (num ? ' type="text" data-oso="1" inputmode="decimal" step="any"' : '') + ' style="height:46px;padding:0 12px;margin-bottom:11px">';
}
function rndTa(id, ph, val, rows) {
  return '<textarea class="nt" id="' + id + '" rows="' + (rows || 2) + '" placeholder="' + h(ph) + '" style="margin-bottom:11px">' + h(val || '') + '</textarea>';
}

/* form them / sua mot dong hang, mode = 'req' (nguoi yeu cau) hoac 'buy' (nguoi mua) */
function rndLineSheet(line, mode) {
  return new Promise(function (res) {
    var L = rndCopy(line), isNew = !line;
    var ov = document.createElement('div'); ov.className = 'sh';
    function draw() {
      var b = '<div class="shb" style="padding:16px 16px calc(env(safe-area-inset-bottom,0px) + 16px);max-height:88vh;overflow:auto">' +
        '<div style="font-size:17.5px;font-weight:700;margin-bottom:13px">' +
        (mode === 'buy' ? 'Kết quả mua hàng' : (isNew ? 'Thêm hàng cần mua' : 'Sửa dòng hàng')) + '</div>';
      if (mode === 'buy') {
        b += '<div style="background:#f5f6f8;border-radius:10px;padding:11px 12px;margin-bottom:13px;font-size:14px;line-height:1.6;color:#4a5060">' +
          '<b>' + h(L.ten_hang) + '</b>' + (L.so_luong ? ' · ' + h(L.so_luong) : '') +
          (L.link_tham_khao ? '<br>' + h(L.link_tham_khao) : '') +
          (L.yeu_cau_them ? '<br>' + h(L.yeu_cau_them) : '') +
          (L.can_hoa_don ? '<br>Cần hoá đơn VAT' : '') +
          (rndAnhDs(L.anh_dinh_kem).length ? rndAnhLuoi(rndAnhDs(L.anh_dinh_kem), false, 'xem') : '') + '</div>' +
          rndLbl('Trạng thái dòng này') + rndSeg('trang_thai_dong', ['Chưa mua', 'Đã mua', 'Không mua được'], L.trang_thai_dong) +
          rndLbl('Nhà cung cấp tìm được') + rndInp('rl_ncc', 'Tên farm, shop, nhà cung cấp', L.ncc) +
          rndLbl('Điện thoại nhà cung cấp') + rndInp('rl_sdt', 'Số để lần sau gọi lại', L.sdt_ncc) +
          rndLbl('Giá mua thực tế (đồng)') + rndInp('rl_gia', '0', L.gia, 1) +
          rndLbl('Trả bằng') + rndSeg('tra_bang', ['Quỹ tạm ứng', 'Tiền công ty', 'Khác'], rndQuyCu(L.tra_bang)) +
          rndLbl('Ảnh chứng từ (biên lai, hoá đơn)') + rndAnhLuoi(rndAnhDs(L.anh_chung_tu), true, 'buy') +
          rndLbl('Ghi chú của người mua') + rndTa('rl_gcm', 'MOQ bao nhiêu, có xuất hoá đơn không, giao mấy ngày...', L.ghi_chu_mua, 3);
      } else {
        b += rndLbl('Tên hàng cần mua') + rndInp('rl_ten', 'vd: Dứa MD2, chất bảo quản...', L.ten_hang) +
          rndLbl('Số lượng cần') + rndInp('rl_sl', 'vd: 20 kg, 2 thùng, 5 hộp', L.so_luong) +
          rndLbl('Link tham khảo (nếu có)') + rndTa('rl_link', 'Dán link Shopee, website, bài đăng...', L.link_tham_khao, 2) +
          rndLbl('Ảnh tham khảo (chụp màn hình, ảnh sản phẩm)') + rndAnhLuoi(rndAnhDs(L.anh_dinh_kem), true, 'req') +
          rndLbl('Yêu cầu thêm') + rndTa('rl_yc', 'Hỏi MOQ, quy cách đóng gói, cần giao trước ngày nào...', L.yeu_cau_them, 3) +
          rndLbl('Có cần hoá đơn VAT không') + rndSeg('can_hoa_don', ['Cần hoá đơn', 'Không cần'], L.can_hoa_don ? 'Cần hoá đơn' : 'Không cần');
      }
      b += '<button class="btn" data-y>Lưu</button>';
      if (!isNew && mode !== 'buy') b += '<button class="btn dg" data-del style="margin-top:9px">Xoá dòng này</button>';
      b += '<button class="btn gh" data-n style="margin-top:9px">Huỷ</button></div>';
      ov.innerHTML = b;
      var tg = (mode === 'buy') ? 'buy' : 'req';
      rndGanAnh(ov, tg, function () { return rndAnhDs(mode === 'buy' ? L.anh_chung_tu : L.anh_dinh_kem); }, function (ds) {
        grab();
        if (mode === 'buy') L.anh_chung_tu = rndAnhChuoi(ds); else L.anh_dinh_kem = rndAnhChuoi(ds);
        draw();
      });
      rndGanAnh(ov, 'xem', function () { return rndAnhDs(L.anh_dinh_kem); }, function () { });
    }
    function grab() {
      function v(id) { var e = ov.querySelector('#' + id); return e ? e.value.trim() : ''; }
      if (mode === 'buy') {
        L.ncc = v('rl_ncc'); L.sdt_ncc = v('rl_sdt'); L.gia = Number(v('rl_gia')) || 0; L.ghi_chu_mua = v('rl_gcm');
      } else {
        L.ten_hang = v('rl_ten'); L.so_luong = v('rl_sl'); L.link_tham_khao = v('rl_link'); L.yeu_cau_them = v('rl_yc');
      }
    }
    draw();
    document.body.appendChild(ov);
    ov.onclick = function (e) {
      var sg = e.target.closest('[data-seg]');
      if (sg) {
        grab();
        var f = sg.dataset.seg, val = sg.dataset.v;
        if (f === 'can_hoa_don') L.can_hoa_don = (val === 'Cần hoá đơn') ? 1 : 0;
        else L[f] = val;
        return draw();
      }
      if (e.target.hasAttribute('data-del')) { ov.remove(); return res({ del: 1 }); }
      if (e.target === ov || e.target.hasAttribute('data-n')) { ov.remove(); return res(null); }
      if (e.target.hasAttribute('data-y')) {
        grab();
        if (mode !== 'buy' && !L.ten_hang) return toast('Chưa ghi tên hàng cần mua');
        ov.remove(); return res(L);
      }
    };
  });
}

/* ---- 15a. Danh sach phieu ---- */
async function scrRndList() {
  frame('Mua hàng phát sinh', '<div class="emp"><div class="e1">⏳</div></div>');
  await loadMasters();
  var docs = [];
  try {
    docs = await getList('RnD Purchase Request', {
      fields: ['name', 'muc_dich', 'ngay_can', 'trang_thai', 'nguoi_yeu_cau', 'nguoi_mua', 'tong_tien', 'modified'],
      limit_page_length: 80, order_by: 'modified desc'
    });
  } catch (e) { toast(errMsg(e)); }
  var dang = docs.filter(function (d) { return d.trang_thai === 'Mới tạo' || d.trang_thai === 'Đang xử lý'; });
  var xong = docs.filter(function (d) { return d.trang_thai === 'Hoàn thành'; });
  var huy = docs.filter(function (d) { return d.trang_thai === 'Huỷ'; });
  function row(d) {
    var s = RNDST[d.trang_thai] || RNDST['Mới tạo'];
    return '<div class="li" data-p="' + h(d.name) + '"><div class="lt">' +
      '<div class="l1">' + h(d.muc_dich || d.name) + '</div>' +
      '<div class="l2">' + h(d.name) + (d.ngay_can ? ' · cần ' + h(dmy(d.ngay_can)) : '') +
      (d.nguoi_yeu_cau ? ' · ' + h(d.nguoi_yeu_cau) : '') +
      (d.tong_tien ? ' · ' + rndMoney(d.tong_tien) + 'đ' : '') + '</div></div>' +
      (rndTre(d) ? '<span class="st r" style="margin-right:5px">Trễ hạn</span>' : '') +
      '<span class="st ' + s.c + '">' + h(s.t) + '</span></div>';
  }
  var body = '<div class="rcvh">Phiếu này dành cho <b>hàng ngoài danh mục hoặc trên 500.000 một hoá đơn</b>: không tạo mã, không theo dõi tồn kho. Ghi rõ tên hàng, số lượng, link tham khảo và ảnh chụp màn hình để bạn thu mua khỏi phải hỏi lại. Mua xong bấm <b>Hoàn thành phiếu</b>.</div>';
  if (dang.length) body += '<div class="sec">Đang chờ mua</div><div class="lst">' + dang.map(row).join('') + '</div>';
  if (xong.length) body += '<div class="sec">Đã hoàn thành</div><div class="lst">' + xong.map(row).join('') + '</div>';
  if (huy.length) body += '<div class="sec">Đã huỷ</div><div class="lst">' + huy.map(row).join('') + '</div>';
  if (!docs.length) body += '<div class="emp"><div class="e1">🧪</div><div class="e2">Chưa có phiếu nào.<br>Bấm dấu + để tạo yêu cầu mua hàng phát sinh.</div></div>';
  var b = frame('Mua hàng phát sinh', body, { fab: true, onFab: function () { rnd.newf = null; go(scrRndNew); } });
  b.onclick = function (e) {
    var r = e.target.closest('[data-p]'); if (!r) return;
    go(function () { return scrRndDoc(r.dataset.p); });
  };
}

/* ---- 15b. Tao phieu moi ---- */
async function scrRndNew() {
  await loadMasters();
  if (!rnd.newf) rnd.newf = { muc_dich: '', ngay_can: '', ghi_chu: '', anh_dinh_kem: '', items: [] };
  var f = rnd.newf;
  function draw() {
    var body = '<div class="rcvh">Ghi hàng cần mua phát sinh vào <b>một phiếu</b> theo từng đợt, khỏi nhắn lẻ tẻ qua Lark. Hàng này không nhập kho và không tạo mã.</div>' +
      '<div class="card">' +
      '<div class="fld" data-m><div class="fi">🧪</div><div class="ft"><div class="fl">Mục đích / dự án</div><div class="fv' + (f.muc_dich ? '' : ' ph') + '">' + h(f.muc_dich || 'Bắt buộc - vd: Test bánh dứa MD2') + '</div></div><div class="fc">&#8250;</div></div>' +
      '<div class="fld" data-d><div class="fi">📅</div><div class="ft"><div class="fl">Ngày cần hàng</div><div class="fv' + (f.ngay_can ? '' : ' ph') + '">' + h(f.ngay_can ? dmy(f.ngay_can) : 'Chưa chọn') + '</div></div><div class="fc">&#8250;</div></div>' +
      '<div class="fld" data-g><div class="fi">📝</div><div class="ft"><div class="fl">Ghi chú chung</div><div class="fv' + (f.ghi_chu ? '' : ' ph') + '">' + h(f.ghi_chu || 'Không bắt buộc') + '</div></div><div class="fc">&#8250;</div></div>' +
      '</div>';
    body += '<div class="sec">Ảnh / tài liệu đính kèm cả phiếu</div>' +
      '<div style="padding:0 14px 2px">' + rndAnhLuoi(rndAnhDs(f.anh_dinh_kem), true, 'ph') +
      '<div style="font-size:12.5px;color:#8a90a0;margin:-4px 0 8px">Ảnh chụp màn hình, báo giá, danh sách cần mua... Ảnh riêng của từng món thì đính ngay trong dòng hàng.</div></div>';
    body += '<div class="sec">Hàng cần mua (' + f.items.length + ')</div>';
    if (f.items.length) {
      body += '<div class="lst">' + f.items.map(function (it, i) {
        return '<div class="li" data-i="' + i + '"><div class="lt">' +
          '<div class="l1">' + h(it.ten_hang) + '</div>' +
          '<div class="l2">' + h(it.so_luong || 'chưa ghi số lượng') +
          (it.can_hoa_don ? ' · cần hoá đơn VAT' : '') +
          (it.link_tham_khao ? ' · có link' : '') +
          (rndAnhDs(it.anh_dinh_kem).length ? ' · ' + rndAnhDs(it.anh_dinh_kem).length + ' ảnh' : '') + '</div></div>' +
          '<span class="fc" style="color:#c3c8d4;font-size:22px">&#8250;</span></div>';
      }).join('') + '</div>';
    } else {
      body += '<div class="emp"><div class="e1">🛒</div><div class="e2">Chưa có dòng nào.<br>Bấm nút bên dưới để thêm hàng.<br><span style="font-size:13px;color:#8a90a0">Mỗi dòng có ô dán link tham khảo và ô tải ảnh lên.</span></div></div>';
    }
    body += '<div style="padding:4px 14px 10px"><button class="btn gh" id="rndAdd">+ Thêm hàng cần mua</button></div>';
    var b = frame('Yêu cầu mua hàng phát sinh', body, { footer: '<button class="btn" id="rndSave">Gửi yêu cầu</button>' });
    rndGanAnh(b, 'ph', function () { return rndAnhDs(f.anh_dinh_kem); }, function (ds) { f.anh_dinh_kem = rndAnhChuoi(ds); draw(); });
    b.onclick = function (e) {
      if (e.target.closest('[data-m]')) {
        return promptSheet('Mục đích / dự án', 'vd: Test nhân bánh dứa MD2').then(function (v) { if (v !== null) { f.muc_dich = v; draw(); } });
      }
      if (e.target.closest('[data-g]')) {
        return promptSheet('Ghi chú chung cho cả phiếu', 'Không bắt buộc').then(function (v) { if (v !== null) { f.ghi_chu = v; draw(); } });
      }
      if (e.target.closest('[data-d]')) return pickDate(f.ngay_can || today(), function (v) { f.ngay_can = v; draw(); });
      var r = e.target.closest('[data-i]');
      if (r) {
        var i = +r.dataset.i;
        return rndLineSheet(f.items[i], 'req').then(function (v) {
          if (!v) return;
          if (v.del) f.items.splice(i, 1); else f.items[i] = v;
          draw();
        });
      }
    };
    document.getElementById('rndAdd').onclick = function () {
      rndLineSheet(null, 'req').then(function (v) { if (v && !v.del) { f.items.push(v); draw(); } });
    };
    document.getElementById('rndSave').onclick = rndCreate;
  }
  draw();
}

async function rndCreate() {
  var f = rnd.newf;
  if (!f.muc_dich) return toast('Chưa ghi mục đích của phiếu');
  if (!f.items.length) return toast('Chưa có dòng hàng nào');
  busy(1);
  try {
    var d = await api('frappe.client.insert', {
      doc: {
        doctype: 'RnD Purchase Request',
        muc_dich: f.muc_dich,
        ngay_can: f.ngay_can || undefined,
        ghi_chu: f.ghi_chu || undefined,
        anh_dinh_kem: f.anh_dinh_kem || undefined,
        trang_thai: 'Mới tạo',
        nguoi_yeu_cau: S.user,
        items: f.items.map(function (x) { return rndCopy(x); })
      }
    });
    busy(0);
    if (!d || !d.name) return toast('Không tạo được phiếu, thử lại giúp');
    rnd.newf = null;
    toast('Đã gửi yêu cầu ' + d.name);
    go(function () { return scrRndDoc(d.name); }, true);
  } catch (e) { busy(0); toast(errMsg(e), 5000); }
}

/* ---- 15c. Xem va xu ly phieu ---- */
async function scrRndDoc(name) {
  frame('Phiếu mua phát sinh', '<div class="emp"><div class="e1">⏳</div></div>');
  await loadMasters();
  var doc = null;
  try { doc = await api('frappe.client.get', { doctype: 'RnD Purchase Request', name: name }); }
  catch (e) { toast(errMsg(e)); return back(); }

  function tong() {
    return (doc.items || []).reduce(function (a, x) { return a + (x.trang_thai_dong === 'Đã mua' ? (Number(x.gia) || 0) : 0); }, 0);
  }
  async function save(msg) {
    busy(1);
    try {
      doc.tong_tien = tong();
      doc = await api('frappe.client.save', { doc: doc });
      busy(0);
      if (msg) toast(msg);
      draw();
    } catch (e) { busy(0); toast(errMsg(e), 5000); }
  }

  function draw() {
    var live = doc.trang_thai === 'Mới tạo' || doc.trang_thai === 'Đang xử lý';
    var mine = doc.nguoi_yeu_cau === S.user || doc.owner === S.user;
    var s = RNDST[doc.trang_thai] || RNDST['Mới tạo'];
    var td = rndTienDo(doc.items);
    var chua = td.chua;
    var body = '<div class="card" style="padding:13px 14px">' +
      '<div style="display:flex;align-items:center;gap:9px;margin-bottom:7px">' +
      '<b style="font-size:16.5px;flex:1">' + h(doc.muc_dich || doc.name) + '</b>' +
      (rndTre(doc) ? '<span class="st r">Trễ hạn</span>' : '') +
      '<span class="st ' + s.c + '">' + h(s.t) + '</span></div>' +
      '<div style="font-size:13.5px;color:#6b7280;line-height:1.7">' + h(doc.name) +
      (doc.ngay_can ? '<br>Cần hàng ngày ' + h(dmy(doc.ngay_can)) : '') +
      (doc.nguoi_yeu_cau ? '<br>Người yêu cầu: ' + h(doc.nguoi_yeu_cau) : '') +
      (doc.nguoi_mua ? '<br>Người mua: ' + h(doc.nguoi_mua) : '') +
      (doc.ghi_chu ? '<br>Ghi chú: ' + h(doc.ghi_chu) : '') +
      '<br>Tổng tiền đã mua: <b>' + rndMoney(tong()) + 'đ</b>' +
      '</div>' + rndThanh(td) + '</div>';

    var suaAnh = live && mine;
    body += '<div class="sec">Ảnh / tài liệu đính kèm cả phiếu</div><div style="padding:0 14px 6px">';
    if (rndAnhDs(doc.anh_dinh_kem).length || suaAnh) body += rndAnhLuoi(rndAnhDs(doc.anh_dinh_kem), suaAnh, 'ph');
    else body += '<div style="font-size:13.5px;color:#8a90a0;padding-bottom:6px">Chưa có ảnh nào.</div>';
    body += '</div>';

    body += '<div class="sec">Hàng cần mua (' + (doc.items || []).length + ')</div><div class="lst">' +
      (doc.items || []).map(function (it, i) {
        var ls = RNDLS[it.trang_thai_dong] || RNDLS['Chưa mua'];
        var sub = h(it.so_luong || 'chưa ghi số lượng');
        if (it.can_hoa_don) sub += ' · cần hoá đơn VAT';
        if (it.ncc) sub += '<br>NCC: ' + h(it.ncc) + (it.sdt_ncc ? ' · ' + h(it.sdt_ncc) : '');
        if (it.gia) sub += '<br>Giá: ' + rndMoney(it.gia) + 'đ';
        if (it.yeu_cau_them) sub += '<br>' + h(it.yeu_cau_them);
        if (it.trang_thai_dong === 'Đã mua' && it.tra_bang) sub += '<br>Trả bằng: ' + h(it.tra_bang);
        if (it.link_tham_khao) sub += '<br><span style="color:#0B7C93;word-break:break-all">' + h(it.link_tham_khao) + '</span>';
        if (it.ghi_chu_mua) sub += '<br>Người mua: ' + h(it.ghi_chu_mua);
        var anhL = rndAnhDs(it.anh_dinh_kem).concat(rndAnhDs(it.anh_chung_tu));
        if (anhL.length) sub += rndAnhLuoi(anhL, false, '');
        return '<div class="li" data-i="' + i + '"><div class="lt">' +
          '<div class="l1">' + h(it.ten_hang) + '</div>' +
          '<div class="l2">' + sub + '</div></div>' +
          '<span class="st ' + ls.c + '">' + h(ls.t) + '</span></div>';
      }).join('') + '</div>';

    if (live) {
      body += '<div class="kwn">Bấm vào một dòng để ghi kết quả mua: nhà cung cấp, giá, ghi chú. ' +
        (mine ? 'Là người tạo phiếu nên anh chị vẫn sửa hoặc thêm dòng được khi phiếu chưa hoàn thành.' : '') + '</div>';
      if (mine) body += '<div style="padding:4px 14px 10px"><button class="btn gh" id="rndAdd2">+ Thêm hàng cần mua</button></div>';
    }

    if (doc.trang_thai === 'Hoàn thành' && td.tien > 0) {
      body += '<div class="sec">Quỹ tạm ứng</div><div class="card" style="padding:13px 14px;font-size:14px;line-height:1.75;color:#4a5060">' +
        'Chi từ quỹ tạm ứng: <b>' + rndMoney(td.ocb) + 'đ</b><br>' +
        'Tổng tiền cả phiếu: <b>' + rndMoney(td.tien) + 'đ</b><br>' +
        'Khoản đã có ảnh chứng từ: <b>' + td.anh + '/' + td.mua + '</b>' +
        (doc.phieu_chi_phi ? '<br>Đã lập phiếu ghi chi phí: <b>' + h(doc.phieu_chi_phi) + '</b>' : '') +
        '</div>';
      if (!doc.phieu_chi_phi && td.ocb > 0 && rndLaThuMua()) {
        body += '<div class="kwn">Bấm nút dưới để hệ thống dựng sẵn một hoá đơn mua hàng ở dạng nháp, ghi là đã trả từ quỹ tạm ứng. Kế toán xem lại rồi mới ghi sổ.</div>' +
          '<div style="padding:4px 14px 10px"><button class="btn gh" id="rndChiPhi">Lập phiếu ghi chi phí (nháp)</button></div>';
      }
    }

    var ft = '';
    if (live) {
      ft = '<button class="btn" id="rndDone">Hoàn thành phiếu' + (chua ? ' (' + chua + ' dòng chưa mua)' : '') + '</button>';
      if (mine) ft += '<button class="btn gh" id="rndCancel" style="margin-top:9px">Huỷ phiếu</button>';
    }
    var b = frame('Phiếu mua phát sinh', body, ft ? { footer: ft } : {});
    rndGanAnh(b, 'ph', function () { return rndAnhDs(doc.anh_dinh_kem); }, function (ds) {
      doc.anh_dinh_kem = rndAnhChuoi(ds); save('Đã cập nhật ảnh');
    });
    b.onclick = function (e) {
      var im0 = e.target.closest('[data-anh]');
      if (im0 && !e.target.closest('.rndAnh[data-tag="ph"]')) return rndXemAnh(im0.getAttribute('data-anh'));
      var r = e.target.closest('[data-i]'); if (!r) return;
      var i = +r.dataset.i;
      if (!live) return;
      var canEdit = mine && doc.items[i].trang_thai_dong === 'Chưa mua';
      var opts = [{ value: 'buy', label: 'Ghi kết quả mua hàng', icon: '💰' }];
      if (canEdit) opts.push({ value: 'req', label: 'Sửa nội dung yêu cầu', icon: '✏️' });
      function open(mode) {
        rndLineSheet(doc.items[i], mode).then(function (v) {
          if (!v) return;
          if (v.del) { doc.items.splice(i, 1); return save('Đã xoá dòng'); }
          var row = doc.items[i], k;
          for (k in v) if (k !== 'name' && k !== 'idx') row[k] = v[k];
          if (mode === 'buy' && !doc.nguoi_mua) doc.nguoi_mua = S.user;
          if (mode === 'buy' && doc.trang_thai === 'Mới tạo') doc.trang_thai = 'Đang xử lý';
          save('Đã lưu');
        });
      }
      if (opts.length === 1) return open('buy');
      sheet(doc.items[i].ten_hang, opts, '', function (o) { open(o.value); });
    };
    var ad = document.getElementById('rndAdd2');
    if (ad) ad.onclick = function () {
      rndLineSheet(null, 'req').then(function (v) {
        if (!v || v.del) return;
        doc.items.push(v); save('Đã thêm dòng');
      });
    };
    var cpn = document.getElementById('rndChiPhi');
    if (cpn) cpn.onclick = async function () {
      var ds = (doc.items || []).filter(function (x) {
        return x.trang_thai_dong === 'Đã mua' && rndQuyCu(x.tra_bang) === 'Quỹ tạm ứng' && (Number(x.gia) || 0) > 0;
      });
      if (!ds.length) return toast('Không có khoản nào chi từ quỹ tạm ứng');
      var tongDs = ds.reduce(function (a, x) { return a + (Number(x.gia) || 0); }, 0);
      var coVat = ds.filter(function (x) { return x.can_hoa_don; }).length;
      var ok = await confirmSheet('Lập phiếu ghi chi phí?',
        'Hệ thống tạo một hoá đơn mua hàng ở dạng NHÁP gồm ' + ds.length + ' khoản, tổng ' + rndMoney(tongDs) + 'đ, ghi là đã trả từ quỹ tạm ứng.\n\n' +
        (coVat ? 'Trong đó ' + coVat + ' khoản có hoá đơn VAT, kế toán sẽ nhập phần thuế và đổi sang đúng nhà cung cấp.\n\n' : '') +
        'Phiếu chỉ ở dạng nháp, kế toán xem lại rồi mới ghi sổ.', 'Lập phiếu nháp');
      if (!ok) return;
      /* Chua khai quy tam ung nao thi lap phieu KHONG danh dau da tra, hon la
         lap mot phieu chi tu mot quy khong con ton tai. */
      var quyTk = await rndQuyTk();
      function than(coTra) {
        var d2 = {
          doctype: 'Purchase Invoice', company: COMPANY, supplier: RND_NCC_LE,
          posting_date: today(), set_posting_time: 1, bill_no: doc.name,
          remarks: 'Mua hàng phát sinh theo phiếu ' + doc.name + (doc.muc_dich ? ' - ' + doc.muc_dich : ''),
          items: ds.map(function (x) {
            return {
              item_code: x.can_hoa_don ? 'CP-MUANHO-HD' : 'CP-MUANHO-KHD',
              item_name: String(x.ten_hang || 'Hàng test').slice(0, 140),
              description: String(x.ten_hang || '') + (x.so_luong ? ' - ' + x.so_luong : '') + (x.ncc ? ' - NCC: ' + x.ncc : ''),
              qty: 1, uom: 'Lần', rate: Number(x.gia) || 0
            };
          })
        };
        if (coTra && quyTk) { d2.is_paid = 1; d2.mode_of_payment = 'Chuyển khoản'; d2.cash_bank_account = quyTk; d2.paid_amount = tongDs; }
        return d2;
      }
      busy(1);
      var pi = null;
      try { pi = await api('frappe.client.insert', { doc: than(true) }); }
      catch (e1) {
        try { pi = await api('frappe.client.insert', { doc: than(false) }); }
        catch (e2) { busy(0); return toast(errMsg(e2), 6000); }
      }
      busy(0);
      if (!pi || !pi.name) return toast('Không lập được phiếu, vui lòng thử lại');
      doc.phieu_chi_phi = pi.name;
      await save('Đã lập phiếu nháp ' + pi.name);
    };
    var dn = document.getElementById('rndDone');
    if (dn) dn.onclick = async function () {
      var ok = await confirmSheet('Hoàn thành phiếu này?',
        chua ? ('Còn ' + chua + ' dòng đang ở trạng thái Chưa mua. Nếu không mua được thì nên đánh dấu "Không mua được" cho từng dòng rồi hãy hoàn thành, để sau này còn tra lại.\n\nVẫn hoàn thành phiếu?')
          : 'Sau khi hoàn thành, phiếu sẽ chuyển sang mục Đã hoàn thành và không sửa được nữa.',
        'Hoàn thành phiếu');
      if (!ok) return;
      doc.trang_thai = 'Hoàn thành';
      if (!doc.nguoi_mua) doc.nguoi_mua = S.user;
      var _n = new Date(); doc.ngay_hoan_thanh = ymdOf(_n) + ' ' + hmOf(_n);
      await save('Đã hoàn thành phiếu');
    };
    var cn = document.getElementById('rndCancel');
    if (cn) cn.onclick = async function () {
      var ok = await confirmSheet('Huỷ phiếu này?', 'Phiếu sẽ chuyển sang mục Đã huỷ. Nội dung vẫn giữ lại để tra cứu.', 'Huỷ phiếu', true);
      if (!ok) return;
      doc.trang_thai = 'Huỷ';
      await save('Đã huỷ phiếu');
    };
  }
  draw();
}

/* ---------- 16. Boot ---------- */
document.title = APPNAME;

/* ---------- O TIM DUNG CHUNG CHO MOI CHO CHON (v333, 28/08/2026) ----------

   Anh Viet chot: *"moi noi can thao tac chon (select) thi phai co o tim
   kiem, co danh muc cung phai co o tim kiem"*. Uyen bao truoc do: man Lap
   ho so thanh toan bay 17 nha cung cap thanh mot bang chip, muon them mot
   nha la phai do bang mat, khong co duong nao go tim.

   HAI LUAT CUA CACH LAM NAY
   -------------------------
   1. LOC NGAY TREN DOM, KHONG VE LAI MAN. Ve lai man thi mat vi tri cuon,
      mat cai dang go, va tren dien thoai la ban phim tut xuong sau MOI chu.
      Man "Nguoi duoc hoan ung" truoc day loc bang cach goi go(..., true),
      go mot chu la ban phim nhay mot cai - dung cai lam nguoi ta bo cuoc.
   2. GO KHONG DAU VAN RA. Go "dien luc" phai thay "ĐIỆN LỰC". Dung lai
      `mvKhongDau` da co san chu khong viet them mot ban nua.

   O tim chi hien khi danh sach du dai de dang tim. Bay ba cai chip ma con
   doi go tim thi la lam phien. */

/* Nguong: it hon bay muc thi liec mat la thay, khong can o tim. */
var VGB_NGUONG_TIM = 7;

function vgbCanOTim(soMuc) { return Number(soMuc || 0) >= VGB_NGUONG_TIM; }

/* HTML cua o tim. Tra ve chuoi rong khi danh sach con ngan. */
function vgbOTim(idO, soMuc, goiY) {
  if (!vgbCanOTim(soMuc)) return '';
  return '<input class="tin" id="' + h(idO) + '" type="search" autocomplete="off" ' +
    'placeholder="' + h(goiY || ('🔎 Gõ để tìm nhanh trong ' + soMuc + ' mục')) + '" ' +
    'style="margin:0 0 9px">' +
    '<div id="' + h(idO) + 'Trong" style="display:none;font-size:13px;color:#b45309;' +
    'padding:6px 2px 9px;line-height:1.55">Không có mục nào khớp. Xoá bớt chữ rồi tìm lại.</div>';
}

/* Noi o tim vao cac muc da ve san.

   goc      : phan tu chua ca o tim lan cac muc, thuong la than man hinh.
   idO      : id da dat o `vgbOTim`.
   mucSel   : chuoi CSS chon TUNG muc can loc.
   layChu   : ham lay chu de so khop tu mot muc. Bo trong thi lay textContent.

   Khong tim thay o tim thi im lang di ra, vi danh sach ngan khong ve o tim. */
function vgbNoiOTim(goc, idO, mucSel, layChu) {
  if (!goc) return;
  var o = goc.querySelector('#' + idO);
  if (!o) return;
  var oTrong = goc.querySelector('#' + idO + 'Trong');
  var muc = [].slice.call(goc.querySelectorAll(mucSel));
  if (!muc.length) return;
  var chu = muc.map(function (el) {
    return layChu ? layChu(el) : (el.textContent || '');
  });
  /* v530 (anh Viet 25/09/2026, anh o chon hoa don den sau): hien lai muc bang
     display '' la XOA LUON display:flex ghi thang tren the, muc thanh khoi
     thuong, dau cham nhay len mot dong rieng tren ten. chay() chay ngay luc
     noi nen moi hop chon co o tim deu hong tu lan mo dau. Giu display goc cua
     tung muc, hien lai dung gia tri do. */
  var goc = muc.map(function (el) { return el.style.display === 'none' ? '' : el.style.display; });
  var chay = function () {
    var q = vgbChuan(o.value);
    var thay = 0;
    for (var i = 0; i < muc.length; i++) {
      /* v583: tim theo tung tu, bo dau, bo dau cau (vgbKhop). */
      var hop = !q || vgbKhop(chu[i], q);
      muc[i].style.display = hop ? goc[i] : 'none';
      if (hop) thay++;
    }
    if (oTrong) oTrong.style.display = (q && !thay) ? '' : 'none';
  };
  o.addEventListener('input', chay);
  /* Enter tren dien thoai: con dung mot muc thi chon luon cho do phai cham. */
  o.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter') return;
    var con = muc.filter(function (el) { return el.style.display !== 'none'; });
    if (con.length === 1) { e.preventDefault(); con[0].click(); }
  });
  chay();
}

/* ================= GIỮ BÊN ĐÃ CHỌN, MỘT NGUỒN CHO MÃ LẪN TÊN =================

   Vì sao có (Codex P1 trên #217, 06/09/2026): tấm chọn bên nhận tiền chỉ trả
   về MÃ, còn màn hình khi vẽ lại thì đi tra mã đó trong danh sách gợi ý vừa
   tải (300 người đầu). Người tìm được bằng Enter nằm ngoài danh sách đó nên
   thẻ báo "Chưa chọn ai" trong khi mã vẫn được mang đi lưu. Người bấm gửi
   nhìn một đằng, sổ ghi một nẻo.

   Sửa bằng cách gom về MỘT nguồn: lúc chọn thì giữ luôn hồ sơ đã chọn; lúc
   vẽ thẻ thì hỏi `vgbBenDaChon`, nó tra danh sách trước, không có thì lấy
   hồ sơ đã giữ, không có nữa (ví dụ mở lại bản nháp) thì màn hình phải tự
   tra theo mã bằng `vgbTraBenTheoMa` và bày trạng thái rõ ràng, KHÔNG được
   nói "chưa chọn" khi đang cầm một mã. Dùng cho mọi màn chọn bên: chi từ
   TK công ty, hoàn ứng, sau này là NCC trên hoá đơn. Mỗi màn một khoá. */
var VGB_CHON = {};

function vgbGiuChon(khoa, ma, hoSo) {
  if (!ma) { delete VGB_CHON[khoa]; return; }
  VGB_CHON[khoa] = { ma: ma, ho_so: (hoSo && hoSo.ncc === ma) ? hoSo : null };
}

function vgbBenDaChon(khoa, ma, ds) {
  if (!ma) return null;
  for (var i = 0; i < (ds || []).length; i++) if (ds[i] && ds[i].ncc === ma) return ds[i];
  var g = VGB_CHON[khoa];
  if (g && g.ma === ma && g.ho_so) return g.ho_so;
  return null;
}

/* Tra một bên theo đúng MÃ, không phụ thuộc danh sách gợi ý. Trả về null khi
   không có hồ sơ; hồ sơ bị vô hiệu hoá thì mang cờ `disabled` để màn hình
   bày trạng thái và chặn gửi. Kết quả được giữ lại để lần vẽ sau khỏi hỏi. */
async function vgbTraBenTheoMa(khoa, ma) {
  if (!ma) return null;
  var r = await api('frappe.client.get_value', {
    doctype: 'Supplier', filters: { name: ma },
    fieldname: ['name', 'supplier_name', 'disabled']
  });
  if (!r || !r.name) return null;
  var hoSo = { ncc: r.name, ten: r.supplier_name || r.name, hay_dung: 0, disabled: r.disabled ? 1 : 0 };
  vgbGiuChon(khoa, ma, hoSo);
  return hoSo;
}

/* Chọn lại ĐÚNG mã đang cầm. Bình thường là không làm gì: giữ tick hoá
   đơn, không vẽ lại (ca E5). Nhưng khi thẻ đang báo lỗi tra mã (mở lại bản
   nháp lúc mạng rớt, xem `huBenLoi`, `hsUngLoi`) thì chọn lại chính nó là
   cách người ta gỡ lỗi: phải giữ hồ sơ vừa chọn và vẽ lại. Một hàm cho mọi
   màn chọn bên, khỏi mỗi màn tự viết một cửa kiểm (điều 18). Trả về true
   khi màn cần vẽ lại. Codex P2 trên #221, 06/09/2026. */
function vgbChonLaiGoLoi(khoa, ma, hoSo, dangLoi) {
  if (!ma || !dangLoi) return false;
  vgbGiuChon(khoa, ma, hoSo);
  return true;
}

/* ================= LƯỢT HỎI MÁY CHỦ =================
   Hai lần hỏi về ngược thứ tự thì lượt cũ không được đè lượt mới. Mỗi chỗ
   hỏi máy chủ tạo một `vgbLuot()`, trước khi hỏi gọi `bat()` lấy số lượt,
   nhận phản hồi thì hỏi `con(so)`: không còn là lượt mới nhất thì bỏ. */
function vgbLuot() {
  var so = 0;
  return {
    bat: function () { return ++so; },
    con: function (l) { return l === so; }
  };
}
