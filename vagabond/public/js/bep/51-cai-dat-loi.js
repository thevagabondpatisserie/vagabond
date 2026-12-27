/* ---------- 51. Cài đặt lõi và API (v570) ----------
 *
 * Anh Việt 04/10/2026: đưa trang Vagabond Settings thành một ô trong phân hệ Cài
 * đặt của app, *"sau này anh chỉ việc điền trên app. Mỗi lần em thêm gì trong
 * trang này thì phải thêm cả trên bản desk và bản app."* Tên ô anh đặt: "Cài đặt
 * lõi và API".
 *
 * Màn này KHÔNG giữ danh sách ô riêng. Tab, mục, ô, nhãn, mô tả, kiểu ô đều do
 * máy chủ đọc từ doctype rồi gửi xuống (vagabond.cai_dat_loi.lay), nên thêm ô vào
 * trang Desk là màn này tự có. Chip tình trạng, ô tìm, thẻ tóm tắt, nhãn loại tin
 * Zalo, tìm ngân hàng dùng chung tệp /assets/vagabond/js/cai_dat_loi_chung.js với
 * Desk.
 *
 * Chỉ quản trị mở được (máy chủ kiểm lại). Khoá bí mật không bao giờ xuống máy:
 * chỉ biết đã khai hay chưa, muốn đổi thì gõ khoá mới. Lưu đi qua doc.save() trên
 * máy chủ, nên mọi kiểm tra của Cài đặt chạy y như bấm Lưu trên Desk.
 */
var CDL = { d: null, thay: {}, xoaKhoa: {}, bang: {}, bangDoi: {}, nganHang: null };

var CDL_IC = {
  tab_ban_hang: '🛒', tab_ke_toan: '🧾', tab_giao_hang: '🛵', tab_khach_hang: '⭐',
  tab_tin_nhan: '💬', tab_web: '🌐', tab_thiet_bi: '🖨️', tab_du_lieu_app: '📋'
};
/* v596 (anh Việt duyệt mockup 15/10/2026): mỗi nhóm có một dòng nói nhóm chứa gì,
   bằng lời của người dùng, thay cho "3 mục · 18 ô". Nhóm máy chủ gửi mà chưa có
   dòng ở đây thì ghép tên các mục, không bao giờ để trống. */
var CDL_MO = {
  tab_ban_hang: 'Pancake, mã QR chuyển khoản, tự xuất hoá đơn',
  tab_ke_toan: 'Hoá đơn điện tử, SePay, hoàn tiền, tài khoản tồn kho',
  tab_giao_hang: 'Ahamove, bản đồ Goong, GreenSM, xếp tuyến',
  tab_khach_hang: 'Quy đổi điểm, trừ điểm tại quầy, hạn điểm',
  tab_tin_nhan: 'Zalo nhóm, tin Zalo cho khách, WhatsApp, thư cảnh báo',
  tab_web: 'Trang đặt bánh, Meta Pixel',
  tab_thiet_bi: 'Máy in ở quầy, trợ lý trong app, dịch tự động',
  tab_du_lieu_app: 'Chỉ xem: tài khoản nhận tiền, điểm bán, phương thức, máy in'
};

/* Thẻ tóm tắt dữ liệu app tự ghi -> màn sửa riêng trên app (vgbGo). Đường Desk
   trong tệp chung là đường web; trên app thì mở thẳng màn bằng mã. */
var CDL_MAN = {
  '/tai-khoan-ke-toan': 'CDTK', '/diem-ban': 'CDDB', '/phuong-thuc-thanh-toan': 'CDPT',
  '/may-in': 'CDMI', '/mau-in': 'CDMU', '/quyen-quay': 'CDQQ', '/kpi-bang-chi-tieu': 'KPICD',
  '/phan-he-cai-dat': 'PH:KHAC'
};

function cdlNapChung() {
  /* v648: bản chung có ô tìm tin (locTin); v817: Tin nhận theo danh mục gom (maGom).
     Bản cũ trong bộ nhớ thì nạp lại. */
  if (typeof VGB_CD !== 'undefined' && VGB_CD && VGB_CD.tachTinNhan) return Promise.resolve();
  return inNapJs('/assets/vagabond/js/cai_dat_loi_chung.js?v=' + APPVER);
}

function cdlSoThay() {
  return Object.keys(CDL.thay).length + Object.keys(CDL.xoaKhoa).length + Object.keys(CDL.bangDoi).length;
}

/* Giá trị hiện tại để vẽ: giá trị máy chủ đè bằng các ô đang sửa dở. Khoá bí
   mật đổi thành '*' khi đã khai để phép chip tình trạng dùng chung với Desk. */
function cdlDoc() {
  var g = (CDL.d && CDL.d.gia_tri) || {}, ra = {};
  Object.keys(g).forEach(function (k) {
    var v = g[k];
    ra[k] = (v && typeof v === 'object' && 'da_khai' in v) ? (v.da_khai ? '*' : '') : v;
  });
  Object.keys(CDL.thay).forEach(function (k) {
    ra[k] = cdlLaKhoa(k) ? (CDL.thay[k] ? '*' : ra[k]) : CDL.thay[k];
  });
  Object.keys(CDL.xoaKhoa).forEach(function (k) { ra[k] = ''; });
  // v597: gộp cả các bảng (nhóm Zalo...). Thiếu bảng thì app báo "Zalo bắn tin nhóm"
  // chưa khai trong khi Desk báo ổn (lệch 11 ổn và 12 ổn trên site 15/10).
  Object.keys(CDL.bang || {}).forEach(function (k) { ra[k] = CDL.bang[k]; });
  return ra;
}

function cdlO(fn) {
  var ra = null;
  ((CDL.d && CDL.d.bo_cuc) || []).forEach(function (t) {
    t.muc.forEach(function (m) { m.o.forEach(function (o) { if (o.fn === fn) ra = { o: o, muc: m, tab: t }; }); });
  });
  return ra;
}
function cdlLaKhoa(fn) { var x = cdlO(fn); return !!(x && x.o.kieu === 'Password'); }

function cdlDatThay(fn, v) {
  var goc = ((CDL.d && CDL.d.gia_tri) || {})[fn];
  if (cdlLaKhoa(fn)) {
    if (String(v || '').trim()) CDL.thay[fn] = v; else delete CDL.thay[fn];
    delete CDL.xoaKhoa[fn];
    return;
  }
  var a = goc == null ? '' : String(goc), b = v == null ? '' : String(v);
  if (a === b) delete CDL.thay[fn]; else CDL.thay[fn] = v;
}

/* Dòng giá trị + thao tác: giao diện cũ giữ nguyên markup; giao diện mới dùng
   cùng khuôn co giãn, không cho giá trị dài ép nút thành cột từng ký tự (#613).
   Hai tham số là HTML đã escape tại nơi gọi, không nhận chữ thô từ máy chủ. */
function cdlGiaTri(noiDung, thaoTac) {
  if (typeof uiB === 'function' && uiB()) {
    return '<div class="cdl-val ui-dong-chon"><div class="ui-dong-chon-noi-dung">' + noiDung +
      '</div><div class="ui-dong-chon-thao-tac">' + thaoTac + '</div></div>';
  }
  return '<div class="cdl-val">' + noiDung +
    '<span style="margin-left:auto"></span>' + thaoTac + '</div>';
}

function cdlCss() {
  if (document.getElementById('cdl-css')) return;
  var s = document.createElement('style'); s.id = 'cdl-css';
  s.textContent =
    '.cdl-chip{display:inline-flex;align-items:center;gap:6px;min-height:36px;padding:4px 11px;border-radius:999px;font-size:13px;font-weight:500;border:1px solid;cursor:pointer;background:#fff}' +
    '.cdl-chip i{width:7px;height:7px;border-radius:50%;flex:none}' +
    '.cdl-ok{background:#e9f7ef;color:#1e6b3c;border-color:#c6ead4}.cdl-ok i{background:#22a05a}' +
    '.cdl-no{background:#f3f4f6;color:#5b636b;border-color:#e2e5e8}.cdl-no i{background:#a3abb2}' +
    '.cdl-off{background:#fff6e5;color:#8a5a00;border-color:#f6dfaa}.cdl-off i{background:#e0a100}' +
    '.cdl-err{background:#fdecec;color:#a42424;border-color:#f6caca}.cdl-err i{background:#d93636}' +
    '.cdl-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}' +
    '.cdl-row{display:flex;align-items:center;gap:12px;min-height:56px;padding:8px 0;border-top:1px dashed #eceef0}' +
    '.cdl-row:first-child{border-top:0}' +
    '.cdl-x{flex:1;min-width:0}.cdl-x b{display:block;font-size:14px;font-weight:500}' +
    '.cdl-x small{display:block;font-size:13px;color:#6b737b;line-height:1.4}' +
    '.cdl-ma summary{cursor:pointer;min-height:44px;display:flex;align-items:center}' +
    '.cdl-tg{width:48px;height:30px;border-radius:15px;background:#cfd6db;position:relative;flex:none;border:0;cursor:pointer}' +
    '.cdl-tg:after{content:"";position:absolute;width:24px;height:24px;border-radius:50%;background:#fff;top:3px;left:3px;box-shadow:0 1px 2px rgba(0,0,0,.2)}' +
    '.cdl-tg.on{background:#22a05a}.cdl-tg.on:after{left:21px}' +
    '.cdl-f{padding:8px 0;border-top:1px dashed #eceef0}.cdl-f:first-child{border-top:0}' +
    '.cdl-f label{display:block;font-size:13px;color:#4b545c;margin-bottom:5px}' +
    '.cdl-f .tin,.cdl-f textarea{width:100%;min-height:44px;font-size:15px}' +
    '.cdl-f textarea{border:1px solid #dfe3ea;border-radius:10px;padding:10px 12px;font-family:inherit;resize:vertical}' +
    '.cdl-f .mono{font-family:ui-monospace,Menlo,monospace;font-size:13px}' +
    '.cdl-mo{font-size:13px;color:#6b737b;line-height:1.4;margin-top:4px}' +
    '.cdl-val{min-height:44px;display:flex;align-items:center;gap:8px;background:#f4f5f6;border-radius:10px;padding:6px 12px;font-size:14px;word-break:break-all}' +
    '.cdl-lnk{color:#0a7ea4;font-size:14px;font-weight:600;min-height:44px;display:inline-flex;align-items:center;padding:0 6px;background:none;border:0;cursor:pointer}' +
    '.cdl-seg{display:flex;flex-wrap:wrap;gap:6px}' +
    '.cdl-seg button{min-height:44px;padding:0 13px;border-radius:10px;border:1px solid #d8dde1;background:#fff;font-size:14px;color:#1f272e}' +
    '.cdl-seg button.on{background:#171717;color:#fff;border-color:#171717}' +
    '.cdl-muc{font-weight:600;font-size:14px;display:flex;align-items:center;gap:8px;min-height:44px}' +
    '.cdl-grp{border:1px solid #e2e6e9;border-radius:12px;padding:10px 12px;margin-top:8px;cursor:pointer;min-height:56px}' +
    '.cdl-kq{display:flex;flex-direction:column;align-items:flex-start;min-height:52px;padding:8px 4px;border-top:1px solid #eef0f2;cursor:pointer}' +
    '.cdl-kq b{font-size:14px}.cdl-kq small{font-size:13px;color:#6b737b}' +
    '.cdl-sang{box-shadow:0 0 0 2px #0FB5CE;border-radius:10px}' +
    /* v596: KHÔNG dùng lớp .card cho dòng nhóm và khối mục. 00-nen.js ép .card về
       display:block (chống Bootstrap của Frappe), nên dòng flex .cdl-tab cũ trên .card
       vỡ thành ô to căn giữa: đúng ảnh anh Việt chụp 15/10/2026. Khối riêng dưới đây. */
    '.cdl-khoi{background:#fff;border-radius:14px;margin-bottom:12px;overflow:hidden;box-shadow:0 1px 3px rgba(20,25,40,.07)}' +
    '.cdl-tom{padding:12px 14px}.cdl-tom b{display:block;font-size:15px}' +
    '.cdl-thanh{display:flex;height:8px;border-radius:4px;overflow:hidden;background:#eceef0;margin:10px 0 8px}' +
    '.cdl-thanh i{display:block;height:100%}' +
    '.cdl-chu{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:13px;color:#4b545c}' +
    '.cdl-chu span{display:inline-flex;align-items:center;gap:5px}.cdl-chu i{width:8px;height:8px;border-radius:50%}' +
    '.cdl-tieu{font-size:12px;font-weight:700;color:#6b737b;letter-spacing:.04em;margin:4px 2px 6px}' +
    '.cdl-viec{display:flex;align-items:center;gap:10px;background:#fff;border-radius:12px;padding:10px 12px;margin-bottom:6px;border-left:4px solid #a3abb2;min-height:56px;cursor:pointer;box-shadow:0 1px 3px rgba(20,25,40,.07)}' +
    '.cdl-viec.err{border-left-color:#d93636}.cdl-viec.off{border-left-color:#e0a100}' +
    '.cdl-viec .cdl-x b{font-weight:600}' +
    '.cdl-di{font-size:14px;font-weight:600;color:#0a7ea4;white-space:nowrap}' +
    /* Chip bấm được trong thẻ "chưa khai" đủ 44px cho ngón tay (AGENTS.md điều 13). */
    '.cdl-viec .cdl-chip{min-height:44px}' +
    '.cdl-nhom{display:flex;align-items:center;gap:12px;min-height:64px;padding:10px 14px;border-top:1px solid #eef0f2;cursor:pointer}' +
    '.cdl-nhom:first-child{border-top:0}' +
    '.cdl-nhom .cdl-x b{font-size:15px;font-weight:600}' +
    '.cdl-nhom .cdl-x small{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '.cdl-ic{width:36px;height:36px;border-radius:10px;background:#f1f3f5;display:flex;align-items:center;justify-content:center;font-size:19px;flex:none}' +
    '.cdl-nhan{font-size:12px;font-weight:600;padding:3px 9px;border-radius:999px;white-space:nowrap;flex:none}' +
    '.cdl-nhan.ok{background:#e9f7ef;color:#1e6b3c}.cdl-nhan.no{background:#f1f3f5;color:#5b636b}' +
    '.cdl-nhan.off{background:#fff6e5;color:#8a5a00}.cdl-nhan.err{background:#fdecec;color:#a42424}' +
    '.cdl-mui{color:#a3abb2;font-size:20px;flex:none}' +
    '.cdl-mhd{display:flex;align-items:center;gap:10px;min-height:52px;padding:8px 14px;font-size:15px;font-weight:600}' +
    '.cdl-mhd .cdl-x{font-weight:600}' +
    '.cdl-mth{padding:0 14px 6px}' +
    '.cdl-f[data-cdlloi] .tin,.cdl-f[data-cdlloi] textarea{border-color:#e06b6b;background:#fff7f7}' +
    '.cdl-loi{font-size:13px;color:#a42424;line-height:1.4;margin-top:5px}' +
    '.cdl-chua{background:#fff7e6;border-radius:12px;padding:10px 12px;margin-bottom:12px;font-size:13px;color:#8a5a00}';
  document.head.appendChild(s);
}

function cdlChip(tr, chu, attr) {
  return '<span class="cdl-chip cdl-' + tr + '"' + (attr || '') + '><i></i>' + h(chu) + '</span>';
}

/* Mở từ phân hệ Cài đặt. Còn thay đổi chưa lưu thì GIỮ, không đọc lại đè mất. */
async function scrCaiDatLoi() {
  cdlCss();
  if (!CDL.d || !cdlSoThay()) {
    frame('Cài đặt lõi và API', '<div class="emp"><div class="e1">⏳</div><div>Đang đọc cài đặt...</div></div>');
    try {
      var kq = await Promise.all([api('vagabond.cai_dat_loi.lay', {}), cdlNapChung()]);
      cdlNhan(kq[0]);
    } catch (e) {
      frame('Cài đặt lõi và API', '<div class="emp"><div class="e1">🔒</div><div>' + h((e && e.message) || 'Không mở được') + '</div></div>');
      return;
    }
  }
  cdlVeTong();
}

function cdlNhan(d) {
  CDL.d = d; CDL.thay = {}; CDL.xoaKhoa = {}; CDL.bangDoi = {}; CDL.bang = {};
  Object.keys(d.bang || {}).forEach(function (k) {
    CDL.bang[k] = (d.bang[k].dong || []).map(function (r) { return Object.assign({}, r); });
  });
}

function cdlChiMuc() {
  var ds = [];
  (CDL.d.bo_cuc || []).forEach(function (t) {
    t.muc.forEach(function (m) {
      m.o.forEach(function (o) { ds.push({ fn: o.fn, nhan: o.nhan, mo: o.mo || '', tab: t.nhan, muc: m.nhan, tabFn: t.fn }); });
    });
  });
  return ds;
}

/* v596: chưa sửa gì thì KHÔNG hiện thanh Lưu (trước đây là nút xám "Chưa có thay
   đổi" chiếm đáy màn). Thanh vẫn có trong DOM để hiện ngay khi gõ, không vẽ lại. */
function cdlFooter() {
  var n = cdlSoThay();
  return '<div id="cdlChan"' + (n ? '' : ' style="display:none"') + '>' +
    '<button class="btn" id="cdlLuu" style="margin:0;width:100%"' + (n ? '' : ' disabled') + '>' +
    (n ? 'Lưu ' + n + ' thay đổi' : 'Chưa có thay đổi') + '</button></div>';
}
/* v596 Codex 3d0b446: MỘT chỗ đặt câu hỏi rời màn, gọi mỗi khi số thay đổi đổi.
   Câu hỏi gắn với NẤC tổng quan (S.chuaLuuNac): lùi từ nhóm về tổng quan không mất
   gì nên không hỏi; mọi lối cắt mất nấc tổng quan (nút ‹, nút nhà, Back của trình
   duyệt hay Android) thì khung app hỏi lại, xem vgbCauRoi trong 01-khung-app.js. */
function cdlDatHoi(n) {
  if (typeof S === 'undefined' || !S) return;
  if (n) {
    S.chuaLuu = 'Còn ' + n + ' thay đổi Cài đặt lõi chưa lưu. Rời đi thì không ghi lên máy chủ.';
    S.chuaLuuNac = typeof CDL.nacTong === 'number' ? CDL.nacTong : (S.stack ? S.stack.length - 1 : 0);
  } else {
    S.chuaLuu = '';
    S.chuaLuuNac = null;
  }
}
function cdlAnThanh(n) {
  cdlDatHoi(n);
  var c = document.getElementById('cdlChan');
  if (!c) return;
  c.style.display = n ? '' : 'none';
  var vf = c.closest ? c.closest('.vf') : null;
  if (vf) vf.style.display = n ? '' : 'none';
}

function cdlGanLuu() {
  var b = document.getElementById('cdlLuu');
  if (b) b.onclick = cdlLuu;
}

/* Trạng thái gộp của một nhóm: đếm kết nối thuộc các mục trong nhóm. Nhóm không
   có kết nối nào thì không gắn nhãn, không tự nhận là "Ổn". */
function cdlNhanNhom(t, ds) {
  var mucs = {};
  t.muc.forEach(function (m) { mucs[m.fn] = 1; });
  var cua = ds.filter(function (x) { return mucs[x.muc]; });
  if (!cua.length) return null;
  var dem = function (tr) { return cua.filter(function (x) { return x.trang === tr; }).length; };
  if (dem('err')) return { trang: 'err', chu: dem('err') + ' lỗi' };
  if (dem('off')) return { trang: 'off', chu: dem('off') + ' đang tắt' };
  if (dem('no')) return { trang: 'no', chu: dem('no') + ' chưa khai' };
  return { trang: 'ok', chu: 'Ổn' };
}

function cdlVeTong() {
  var doc = cdlDoc();
  var ds = VGB_CD.tinhTrang(doc);
  var th = VGB_CD.tongHop(ds);
  var n = cdlSoThay();
  /* Nấc của màn tổng quan: thay đổi thuộc về nấc này (xem cdlDatHoi). */
  if (typeof S !== 'undefined' && S && S.stack) CDL.nacTong = S.stack.length - 1;
  var mau = { ok: '#22a05a', no: '#c3c9cf', off: '#e0a100', err: '#d93636' };
  var html = '<input class="tin" id="cdlTim" placeholder="Tìm: mã QR, Ahamove, Zalo..." style="width:100%;min-height:46px;margin-bottom:6px;font-size:15px">' +
    '<div id="cdlKq"></div>' +
    (n ? '<div class="cdl-chua">Còn ' + n + ' thay đổi chưa lưu. Bấm Lưu ở cuối màn để ghi.</div>' : '') +
    '<div class="cdl-khoi cdl-tom" id="cdlTomTat"><b>' + h(th.cau) + '</b>' +
    '<div class="cdl-thanh">' + ['ok', 'no', 'off', 'err'].filter(function (k) { return th.dem[k]; }).map(function (k) {
      return '<i data-mau="' + k + '" style="width:' + (100 * th.dem[k] / th.tong).toFixed(2) + '%;background:' + mau[k] + '"></i>';
    }).join('') + '</div>' +
    '<div class="cdl-chu">' + [['ok', 'Ổn'], ['no', 'Chưa khai'], ['off', 'Đang tắt'], ['err', 'Lỗi']].map(function (p) {
      return '<span><i style="background:' + mau[p[0]] + '"></i>' + p[1] + '</span>';
    }).join('') + '</div></div>';
  /* Cần xử lý: lỗi và đang tắt mỗi việc một thẻ (nói hậu quả và nút sửa); chưa
     khai gom một thẻ, mỗi kết nối một chip bấm được, vì tiệm không dùng hết mọi
     kết nối và không nên để chúng lấn việc đỏ. */
  var nang = th.can.filter(function (t) { return t.trang !== 'no'; });
  var chua = th.can.filter(function (t) { return t.trang === 'no'; });
  if (th.can.length) {
    html += '<div class="cdl-tieu">CẦN XỬ LÝ</div>' + nang.map(function (t) {
      return '<div class="cdl-viec ' + t.trang + '" data-cdltoi="' + h(t.toi) + '" role="button" tabindex="0" data-phim="1"><div class="cdl-x"><b>' + h(t.ten) + ': ' + h(t.ghi) + '</b>' +
        (t.hau ? '<small>' + h(t.hau) + '</small>' : '') + '</div><span class="cdl-di">Sửa ›</span></div>';
    }).join('') +
    (chua.length ? '<div class="cdl-viec"><div class="cdl-x"><b>' + chua.length + ' kết nối chưa khai</b>' +
      '<small>Chỉ cần khai cái tiệm có dùng. Bấm một tên để tới đúng ô.</small>' +
      '<div class="cdl-chips">' + chua.map(function (t) {
        return cdlChip('no', t.ten, ' data-cdltoi="' + h(t.toi) + '" role="button" tabindex="0" data-phim="1" title="' + h(t.hau) + '"');
      }).join('') + '</div></div></div>' : '');
  }
  html += '<div class="cdl-khoi" id="cdlNhom">' + (CDL.d.bo_cuc || []).map(function (t) {
    var nh = cdlNhanNhom(t, ds);
    var mo = CDL_MO[t.fn] || t.muc.map(function (m) { return m.nhan; }).filter(Boolean).join(', ');
    return '<div class="cdl-nhom" data-cdltab="' + h(t.fn) + '" role="button" tabindex="0" data-phim="1"><span class="cdl-ic">' + (CDL_IC[t.fn] || '⚙️') +
      '</span><span class="cdl-x"><b>' + h(t.nhan) + '</b><small>' + h(mo) + '</small></span>' +
      (nh ? '<span class="cdl-nhan ' + nh.trang + '">' + h(nh.chu) + '</span>' : '') + '<span class="cdl-mui">&#8250;</span></div>';
  }).join('') + '</div>';
  var b = frame('Cài đặt lõi và API', html, { footer: cdlFooter() });
  cdlAnThanh(n);
  cdlGanLuu();
  var index = cdlChiMuc();
  b.onclick = function (e) {
    var t = e.target.closest('[data-cdltab]');
    if (t) return cdlMoTab(t.getAttribute('data-cdltab'));
    var c = e.target.closest('[data-cdltoi]');
    if (c) return cdlToiO(c.getAttribute('data-cdltoi'));
    var k = e.target.closest('[data-cdlkq]');
    if (k) return cdlToiO(k.getAttribute('data-cdlkq'));
  };
  b.oninput = function (e) {
    if (!e.target || e.target.id !== 'cdlTim') return;
    var q = e.target.value || '';
    var kq = VGB_CD.timTruong(q, index);
    document.getElementById('cdlKq').innerHTML = kq.length
      ? '<div class="cdl-khoi" style="padding:4px 12px">' + kq.map(function (x) {
          return '<div class="cdl-kq" data-cdlkq="' + h(x.fn) + '"><b>' + h(x.nhan) + '</b><small>' + h(x.tab) + ' › ' + h(x.muc) + '</small></div>';
        }).join('') + '</div>'
      : (q.trim() ? '<div class="cdl-mo" style="padding:4px 4px 10px">Không thấy cài đặt nào khớp.</div>' : '');
  };
}

function cdlToiO(fn) {
  var x = cdlO(fn);
  if (!x) {
    /* Ô thuộc một bảng con (ví dụ nhóm Zalo) hoặc mục ẩn: mở tab có bảng đó. */
    var tab = null;
    (CDL.d.bo_cuc || []).forEach(function (t) { t.muc.forEach(function (m) { if (m.fn === fn) tab = t.fn; }); });
    if (tab) return cdlMoTab(tab);
    return;
  }
  cdlMoTab(x.tab.fn, fn);
}

function cdlMoTab(fnTab, oToi) {
  go(function () { cdlVeTab(fnTab, oToi); });
}

function cdlVeTab(fnTab, oToi) {
  var t = null;
  (CDL.d.bo_cuc || []).forEach(function (x) { if (x.fn === fnTab) t = x; });
  if (!t) return cdlVeTong();
  var doc = cdlDoc();
  var ttMuc = VGB_CD.tinhTrangMuc(doc);
  var loi = VGB_CD.loiTruong(doc);
  var html = t.muc.map(function (m) {
    var tt = ttMuc[m.fn];
    var coLoi = m.o.some(function (o) { return loi[o.fn]; });
    /* Mục có ô lỗi luôn mở sẵn: người mở nhóm này thường là để sửa đúng lỗi đó. */
    var mo = coLoi || (oToi && m.o.some(function (o) { return o.fn === oToi; })) || !m.gon || CDL['mo_' + m.fn];
    var dau = '<div class="cdl-mhd"' + (m.gon ? ' data-cdlgon="' + h(m.fn) + '" role="button" tabindex="0" data-phim="1" style="cursor:pointer"' : '') + '>' +
      '<span class="cdl-x">' + h(m.nhan || '') + '</span>' +
      (tt ? '<span class="cdl-nhan ' + tt.trang + '">' + h(cdlChuTT(tt)) + '</span>' : '') +
      (m.gon ? '<span class="cdl-mui">' + (mo ? '▾' : '▸') + '</span>' : '') + '</div>';
    return '<div class="cdl-khoi" data-cdlmuc="' + h(m.fn) + '">' + dau +
      (mo ? '<div class="cdl-mth">' + (m.mo ? '<div class="cdl-mo" style="margin-bottom:6px">' + h(m.mo) + '</div>' : '') +
        m.o.map(function (o) { return cdlVeO(o, doc, loi[o.fn]); }).join('') +
        (m.fn === 'sec_gsm' ? cdlVeThuGsm() : '') + (m.fn === 'sec_wa' ? cdlVeWa() : '') + '</div>' : '') + '</div>';
  }).join('');
  var b = frame(t.nhan, html, { footer: cdlFooter() });
  cdlAnThanh(cdlSoThay());
  cdlGanLuu();
  if (oToi) {
    var el = document.getElementById('cdl-o-' + oToi);
    if (el) { el.className = (el.className || '') + ' cdl-sang'; if (el.scrollIntoView) el.scrollIntoView({ block: 'center' }); }
  }
  b.onclick = function (e) { cdlBam(e, fnTab); };
  b.oninput = function (e) {
    var el = e.target, fn = el && el.getAttribute && el.getAttribute('data-cdlo');
    if (!fn) return;
    cdlDatThay(fn, el.value);
    cdlCapNhatNut();
    cdlCapNhatLoi(fn);
  };
}

/* Gõ sửa đúng ô đang lỗi thì câu đỏ dưới ô đổi theo ngay, không chờ vẽ lại màn. */
function cdlCapNhatLoi(fn) {
  var el = document.getElementById('cdl-o-' + fn);
  if (!el) return;
  var loi = VGB_CD.loiTruong(cdlDoc())[fn];
  var d = el.querySelectorAll('.cdl-loi')[0];
  if (loi) {
    el.setAttribute('data-cdlloi', '1');
    if (d) d.innerHTML = h(loi);
    else { var x = document.createElement('div'); x.className = 'cdl-loi'; x.innerHTML = h(loi); el.appendChild(x); }
  } else {
    el.removeAttribute('data-cdlloi');
    if (d) d.remove();
  }
}

/* Chữ trên nhãn mục: viết hoa đầu câu, "đã khai" thành "Ổn" cho gọn. */
function cdlChuTT(tt) {
  if (tt.trang === 'ok' && tt.ghi === 'đã khai') return 'Ổn';
  if (tt.trang === 'err') return 'Lỗi';
  var g = String(tt.ghi || '');
  return g.charAt(0).toUpperCase() + g.slice(1);
}

function cdlCapNhatNut() {
  var b = document.getElementById('cdlLuu');
  if (!b) return;
  var n = cdlSoThay();
  b.disabled = !n;
  b.textContent = n ? 'Lưu ' + n + ' thay đổi' : 'Chưa có thay đổi';
  cdlAnThanh(n);
}

function cdlVeO(o, doc, loi) {
  var v = doc[o.fn];
  /* v596: ô đang lỗi tô đỏ và nói cách sửa ngay dưới ô (nguồn VGB_CD.loiTruong). */
  var mo = (o.mo ? '<div class="cdl-mo">' + h(o.mo) + '</div>' : '') + (loi ? '<div class="cdl-loi">' + h(loi) + '</div>' : '');
  var id = ' id="cdl-o-' + h(o.fn) + '"' + (loi ? ' data-cdlloi="1"' : '');
  if (o.fn === 'html_du_lieu_app') return cdlVeTomTat(doc);
  if (o.kieu === 'HTML') return '';
  if (o.kieu === 'Table') return '<div class="cdl-f"' + id + '>' + cdlVeBang(o) + '</div>';
  if (o.kieu === 'Check') {
    var bat = parseInt(v, 10) === 1;
    return '<div class="cdl-row"' + id + '><div class="cdl-x"><b>' + h(o.nhan) + '</b>' + (o.mo ? '<small>' + h(o.mo) + '</small>' : '') + '</div>' +
      (o.chi_doc ? cdlChip(bat ? 'ok' : 'no', bat ? 'Bật' : 'Tắt')
        : '<button class="cdl-tg' + (bat ? ' on' : '') + '" data-cdlbat="' + h(o.fn) + '" aria-label="' + h(o.nhan) + '"></button>') + '</div>';
  }
  var nhan = '<label>' + h(o.nhan) + (o.bat_buoc ? ' *' : '') + '</label>';
  if (o.kieu === 'Password') {
    var co = v && String(v).trim() !== '';
    var dangGo = Object.prototype.hasOwnProperty.call(CDL.thay, o.fn) || CDL['go_' + o.fn];
    return '<div class="cdl-f"' + id + '>' + nhan +
      (o.chi_doc ? '<div class="cdl-val">' + cdlChip(co ? 'ok' : 'no', co ? 'Đã khai' : 'Chưa khai') + '</div>' :
        cdlGiaTri(cdlChip(co ? 'ok' : 'no', co ? 'Đã khai' : 'Chưa khai'),
          '<button class="cdl-lnk" data-cdldoikhoa="' + h(o.fn) + '">' + (co ? 'Đổi khoá' : 'Khai khoá') + '</button>' +
          (co ? '<button class="cdl-lnk" data-cdlgokhoa="' + h(o.fn) + '" style="color:#a42424">Gỡ</button>' : ''))) +
      (dangGo ? '<input class="tin" type="password" autocomplete="new-password" data-cdlo="' + h(o.fn) + '" placeholder="Dán khoá mới vào đây" value="' + h(CDL.thay[o.fn] || '') + '" style="margin-top:6px">' : '') +
      '<div class="cdl-mo">Khoá bí mật không hiện lên máy. Muốn đổi thì gõ khoá mới.' + (o.mo ? ' ' + h(o.mo) : '') + '</div></div>';
  }
  if (o.chi_doc) {
    var dai = String(v == null ? '' : v);
    var ma = o.kieu === 'Code' || o.kieu === 'Long Text';
    return '<div class="cdl-f"' + id + '>' + nhan + '<div class="cdl-val' + (ma ? ' mono' : '') + '" style="white-space:pre-wrap">' +
      (dai ? h(dai.length > 1200 ? dai.slice(0, 1200) + '…' : dai) : '<span style="color:#9aa1a8">Trống</span>') + '</div>' + mo + '</div>';
  }
  if (o.fn === 'ngan_hang_bin') {
    var nh = CDL.nganHang ? VGB_CD.nganHangTheoBin(CDL.nganHang, v) : null;
    return '<div class="cdl-f"' + id + '>' + nhan + cdlGiaTri(
      (nh ? cdlChip('ok', nh.ten) : (v ? cdlChip('err', 'Mã BIN ' + v + ' chưa có trong danh mục') : cdlChip('no', 'Chưa chọn'))),
      '<button class="cdl-lnk" data-cdlnganhang="1">Đổi</button>') + mo + '</div>';
  }
  if (o.kieu === 'Select') {
    var nhanChon = VGB_CD.NHAN_CHON[o.fn];
    var cac = nhanChon || String(o.tuy_chon || '').split('\n').map(function (x) { return [x, x || 'Không chọn']; });
    return '<div class="cdl-f"' + id + '>' + nhan + '<div class="cdl-seg">' + cac.map(function (p) {
      return '<button class="' + (String(v == null ? '' : v) === p[0] ? 'on' : '') + '" data-cdlchon="' + h(o.fn) + '" data-v="' + h(p[0]) + '">' + h(p[1]) + '</button>';
    }).join('') + '</div>' + mo + '</div>';
  }
  if (o.kieu === 'Link') {
    return '<div class="cdl-f"' + id + '>' + nhan + cdlGiaTri(
      (v ? h(v) : '<span style="color:#9aa1a8">Chưa chọn</span>'),
      '<button class="cdl-lnk" data-cdllk="' + h(o.fn) + '">Chọn</button>' +
      /* Codex #439 (V2): ô không bắt buộc thì bỏ chọn được, về lối mặc định an toàn
         (ví dụ Tài khoản chi hoàn tiền trống thì máy tự tìm tài khoản công ty). */
      (v && !o.bat_buoc ? '<button class="cdl-lnk" data-cdlbo="' + h(o.fn) + '" style="color:#a42424">Bỏ chọn</button>' : '')) + mo + '</div>';
  }
  var giaTri = v == null ? '' : String(v);
  if (o.kieu === 'Small Text' || o.kieu === 'Text' || o.kieu === 'Long Text' || o.kieu === 'Code') {
    return '<div class="cdl-f"' + id + '>' + nhan + '<textarea rows="3" data-cdlo="' + h(o.fn) + '"' +
      (o.kieu === 'Code' ? ' class="mono"' : '') + '>' + h(giaTri) + '</textarea>' + mo + '</div>';
  }
  var kieuNhap = { Int: 'number', Float: 'number', Currency: 'number', Percent: 'number', Date: 'date', Datetime: 'datetime-local', Time: 'time' }[o.kieu] || 'text';
  if (kieuNhap === 'datetime-local') giaTri = giaTri.replace(' ', 'T').slice(0, 16);
  return '<div class="cdl-f"' + id + '>' + nhan + '<input class="tin" type="' + kieuNhap + '"' +
    (kieuNhap === 'number' ? ' inputmode="decimal" step="any"' + (/_(lat|lng|ma_cuoi)$/.test(o.fn) ? ' data-khong-ngan="toạ độ, mã"' : '') : '') + ' data-cdlo="' + h(o.fn) + '" value="' + h(giaTri) + '">' + mo + '</div>';
}

/* Thẻ tóm tắt dữ liệu app tự ghi: cùng hàm VGB_CD.tomTat với Desk, chỉ khác
   nút: Desk mở đường web, app mở thẳng màn sửa bằng mã (CDL_MAN). */
function cdlVeTomTat(doc) {
  var t = VGB_CD.tomTat(doc);
  var nut = function (d) {
    return CDL_MAN[d] ? '<button class="cdl-lnk" data-cdlman="' + h(CDL_MAN[d]) + '">Sửa ở màn riêng ›</button>' : '';
  };
  return t.the.map(function (c) {
    return '<div class="cdl-grp"><b style="font-size:14px">' + h(c.ten) + '</b><div class="cdl-mo">' +
      (c.loi ? cdlChip('err', c.phu) : h(c.phu || '')) + '</div>' +
      (c.dong || []).map(function (r) {
        return '<div class="cdl-row" style="min-height:40px"><div class="cdl-x"><b>' + h(r.trai || '') + '</b><small>' + h(r.giua || '') + '</small></div>' + cdlChip(r.trang, r.nhan) + '</div>';
      }).join('') +
      (c.con ? '<div class="cdl-mo">và ' + c.con + ' tài khoản, điểm bán nữa. Xem đủ ở màn riêng.</div>' : '') +
      (c.chip && c.chip.length ? '<div class="cdl-chips">' + c.chip.map(function (x) { return cdlChip('no', x); }).join('') + '</div>' : '') +
      nut(c.duong) + '</div>';
  }).join('') + t.dong.map(function (r) {
    return '<div class="cdl-row"><div class="cdl-x"><b>' + h(r.ten) + '</b><small>' + (r.loi ? '' : h(r.ghi || '')) + '</small></div>' +
      (r.loi ? cdlChip('err', r.ghi) : '') + nut(r.duong) + '</div>';
  }).join('');
}

/* v596 Codex 91e8e8b: màn riêng (Máy in, Mẫu in, Điểm bán...) dùng chung ô S.chuaLuu
   và tự xoá nó khi nạp, nên mở màn riêng khi còn thay đổi Cài đặt lõi thì nút nhà hay
   Back sau đó bỏ thay đổi im lặng. Còn thay đổi thì hỏi: ở lại (để bấm Lưu), hoặc bỏ
   hết thay đổi rồi mới mở màn riêng. */
function cdlMoManRieng(k) {
  var n = cdlSoThay();
  if (!n) return vgbGo(k);
  return confirmSheet('Còn thay đổi chưa lưu',
    'Còn ' + n + ' thay đổi Cài đặt lõi chưa lưu. Màn riêng không giữ được các thay đổi này. Bấm Lưu trước, hoặc bỏ thay đổi rồi mở.',
    'Bỏ thay đổi và mở', true).then(function (ok) {
    if (!ok) return;
    cdlNhan(CDL.d);
    cdlDatHoi(0);
    vgbGo(k);
  });
}

function cdlBam(e, fnTab) {
  var el;
  if ((el = e.target.closest('[data-cdlman]'))) return cdlMoManRieng(el.getAttribute('data-cdlman'));
  if ((el = e.target.closest('[data-cdlgon]'))) {
    var k = 'mo_' + el.getAttribute('data-cdlgon'); CDL[k] = !CDL[k]; return cdlVeTab(fnTab);
  }
  if ((el = e.target.closest('[data-cdlbat]'))) {
    var fn = el.getAttribute('data-cdlbat');
    var doc = cdlDoc();
    cdlDatThay(fn, parseInt(doc[fn], 10) === 1 ? 0 : 1);
    return cdlVeTab(fnTab);
  }
  if ((el = e.target.closest('[data-cdlchon]'))) {
    cdlDatThay(el.getAttribute('data-cdlchon'), el.getAttribute('data-v'));
    return cdlVeTab(fnTab);
  }
  if ((el = e.target.closest('[data-cdldoikhoa]'))) {
    CDL['go_' + el.getAttribute('data-cdldoikhoa')] = 1; delete CDL.xoaKhoa[el.getAttribute('data-cdldoikhoa')];
    return cdlVeTab(fnTab, el.getAttribute('data-cdldoikhoa'));
  }
  if ((el = e.target.closest('[data-cdlgokhoa]'))) {
    var f2 = el.getAttribute('data-cdlgokhoa');
    return confirmSheet('Gỡ khoá này?', 'Sau khi lưu, kết nối dùng khoá này sẽ ngừng chạy cho tới khi khai khoá mới.', 'Gỡ khoá', true)
      .then(function (ok) { if (!ok) return; delete CDL.thay[f2]; CDL.xoaKhoa[f2] = 1; cdlVeTab(fnTab); });
  }
  if ((el = e.target.closest('[data-cdlnganhang]'))) return cdlChonNganHang(fnTab);
  if ((el = e.target.closest('[data-cdllk]'))) return cdlChonLienKet(el.getAttribute('data-cdllk'), fnTab);
  if ((el = e.target.closest('[data-cdlbo]'))) { cdlDatThay(el.getAttribute('data-cdlbo'), ''); return cdlVeTab(fnTab); }
  if ((el = e.target.closest('[data-cdlbangthem]'))) return cdlMoDong(el.getAttribute('data-cdlbangthem'), -1);
  if ((el = e.target.closest('[data-cdlbotthem]'))) return cdlHopBot('');
  if ((el = e.target.closest('[data-cdlbottoken]'))) return cdlHopBot(el.getAttribute('data-cdlbottoken'));
  if ((el = e.target.closest('[data-cdlbotnoi]'))) return cdlNoiBot(el.getAttribute('data-cdlbotnoi'));
  if ((el = e.target.closest('[data-cdlthugsm]'))) return cdlThuGsm(fnTab);
  if ((el = e.target.closest('[data-cdlwa]'))) return cdlWa(el.getAttribute('data-cdlwa'), fnTab);
  if ((el = e.target.closest('[data-cdlguithu]'))) return cdlGuiThuZalo((CDL.bang.zalo_nhom || [])[parseInt(el.getAttribute('data-cdlguithu'), 10)]);
  if ((el = e.target.closest('[data-cdldong]'))) {
    return cdlMoDong(el.getAttribute('data-cdlbang'), parseInt(el.getAttribute('data-cdldong'), 10));
  }
}

async function cdlChonNganHang(fnTab) {
  if (!CDL.nganHang) {
    try { CDL.nganHang = ((await api('vagabond.tai_khoan.danh_sach', {})) || {}).ngan_hang || []; }
    catch (e) { return toast((e && e.message) || 'Không đọc được danh mục ngân hàng'); }
  }
  var cur = cdlDoc().ngan_hang_bin;
  sheet('Chọn ngân hàng nhận tiền', CDL.nganHang.map(function (n) {
    return { label: n.ten, value: n.bin, phu: n.ma + ' · BIN ' + n.bin, tim: VGB_CD.boDau(n.ten + ' ' + n.ma) };
  }), cur, function (it) {
    var n = VGB_CD.nganHangTheoBin(CDL.nganHang, it.value);
    if (!n) return;
    cdlDatThay('ngan_hang_bin', n.bin);
    cdlDatThay('ngan_hang_hien_thi', n.ten);
    cdlVeTab(fnTab);
  }, true);
}

async function cdlChonLienKet(fn, fnTab) {
  var ds;
  try { ds = await api('vagabond.cai_dat_loi.tim_lien_ket', { o: fn, tu: '' }); }
  catch (e) { return toast((e && e.message) || 'Không đọc được danh mục'); }
  sheet((cdlO(fn) || { o: { nhan: 'Chọn' } }).o.nhan, (ds || []).map(function (x) { return { label: x, value: x }; }),
    cdlDoc()[fn], function (it) { cdlDatThay(fn, it.value); cdlVeTab(fnTab); }, true);
}

/* ---------- Bảng con, ví dụ Nhóm nhận tin Zalo ---------- */
function cdlTomDongZalo(r) {
  var N = VGB_CD.ZALO_NHAN;
  var tach = function (s) { return String(s || '').split(/[,;]/).map(function (x) { return x.trim(); }).filter(Boolean); };
  var lt = tach(r.loai_tin).map(function (x) { return (N.loai_tin[x] || ['', x])[1]; });
  var cd = tach(r.chu_de).map(function (x) { return (N.chu_de[x] || ['', x])[1]; });
  // v604: nhóm đã tích Tin nhận thì tóm tắt nói số tin và vài tên, không nói loại, chủ đề.
  var tin = VGB_CD['tomTatTin'](r.tin_nhan);
  return [tin || (lt.length ? lt.join(' · ') : 'Mọi loại tin'), (!tin && cd.length) ? 'chủ đề ' + cd.join(', ') : '',
    (r.im_tu && r.im_den) ? 'im ' + r.im_tu + ' đến ' + r.im_den : '', parseInt(r.bat, 10) === 1 ? '' : 'Đang tắt',
    // v606: nhóm gửi bằng bot thêm thì nói rõ bot nào, như thẻ nhóm trên Desk.
    (r.bot && String(r.bot) !== '1') ? 'gửi bằng ' + cdlTenBot(r.bot) : '',
    r.chat_id ? cdlNhanNhomZalo({ chat_id: r.chat_id }) : 'Chưa chọn nhóm Zalo'].filter(Boolean).join(' · ');
}

/* v616 (Codex #499 4373739957): nút Thử kết nối GreenSM có cả trên app, không
   chỉ trên Desk (AGENTS.md: Desk và app luôn đủ cả hai). Kết quả từng bước
   hiện ngay dưới nút trong mục GreenSM để người nghiệm thu chép gửi GreenSM. */
function cdlVeThuGsm() {
  var k = CDL.gsmKq;
  var kq = '';
  if (k && k.dang) kq = '<div class="cdl-mo" style="margin-top:6px">Đang thử kết nối GreenSM, chờ khoảng nửa phút...</div>';
  else if (k) {
    kq = '<div style="margin-top:6px">' + cdlChip(k.ok ? 'ok' : (k.loi ? 'err' : 'off'),
      k.ok ? 'GreenSM kết nối được' : (k.loi ? 'Chưa thử được' : 'GreenSM chưa chạy hết chuỗi')) +
      (k.loi ? '<div class="cdl-mo" style="margin-top:4px">' + h(k.loi) + '</div>' : '') +
      ((k.buoc || []).length ? '<ul style="padding-left:18px;margin:6px 0 0">' + k.buoc.map(function (x) { return '<li class="cdl-mo">' + h(x) + '</li>'; }).join('') + '</ul>' : '') + '</div>';
  }
  return '<div class="cdl-f" id="cdl-thu-gsm"><button class="cdl-lnk" data-cdlthugsm="1"' + (k && k.dang ? ' disabled' : '') +
    '>Thử kết nối GreenSM</button><div class="cdl-mo">Chạy đủ chuỗi xem loại xe, báo giá, tạo đơn thử và xem lại đơn trên môi trường thử, để GreenSM nghiệm thu trước khi cấp khoá thật. Chỉ chạy khi đang bật Dùng môi trường thử nên không bao giờ gọi xe thật.</div>' + kq + '</div>';
}

/* v653 WhatsApp đường phụ (anh Việt chọn A 12/11/2026): trạng thái số, chip đã
   khai cho token, PIN, App Secret, Verify token, và hai nút. Máy chủ đọc PIN và
   token trong máy chủ, không bao giờ trả ra trình duyệt (whatsapp.trang_thai). */
function cdlVeWa() {
  var k = CDL.waKq;
  var dong = '';
  if (k && k.dang) dong = cdlChip('off', 'Đang hỏi Meta...');
  else if (k && k.loi_goi) dong = cdlChip('err', 'Chưa hỏi được Meta') + '<div class="cdl-mo" style="margin-top:4px">' + h(k.loi_goi) + '</div>';
  else if (k) {
    var kh = k.khai || {};
    dong = '<div class="cdl-chips">' + cdlChip(k.chip || 'off', 'Số WhatsApp: ' + (k.nhan || '')) +
      [['token', 'Token'], ['pin', 'PIN'], ['app_secret', 'App Secret'], ['verify_token', 'Verify token']].map(function (x) {
        return cdlChip(kh[x[0]] ? 'ok' : 'no', x[1] + (kh[x[0]] ? ': Đã khai' : ': Chưa khai'));
      }).join('') + '</div>' +
      (k.token_loi ? '<div class="cdl-mo" style="margin-top:4px;color:#a42424">' + h(k.token_loi) + '</div>' : '') +
      (k.so_la_sdt ? '<div class="cdl-mo" style="margin-top:4px;color:#a42424">Ô mã số điện thoại đang là số điện thoại. Điền mã Meta cấp (15 tới 17 chữ số), ví dụ 1504016899452995.</div>' : '') +
      (k.loi ? '<div class="cdl-mo" style="margin-top:4px">' + h(k.loi) + '</div>' : '');
  }
  /* v661 (anh Việt 15/11/2026): Gửi thử WhatsApp. Mã xác thực thật luôn đi Zalo
     trước, nên số có Zalo không bao giờ nhận qua WhatsApp; nút này gửi thẳng. */
  var t = CDL.waThu;
  var thu = t && t.dang ? cdlChip('off', 'Đang gửi thử...') :
    t && t.loi ? cdlChip('err', 'Chưa gửi được') + '<div class="cdl-mo" style="margin-top:4px">' + h(t.loi) + '</div>' :
    t && t.ok ? cdlChip('ok', 'Đã gửi tới ' + (t.so || '')) + '<div class="cdl-mo" style="margin-top:4px">Mã thử trong tin là ' + h(t.ma || '') + '. Máy kia nhận được tin là đường WhatsApp chạy.</div>' : '';
  return '<div class="cdl-f" id="cdl-wa">' + dong +
    '<div><button class="cdl-lnk" data-cdlwa="xem">Xem trạng thái số WhatsApp</button></div>' +
    '<div class="cdl-mo">Hỏi Meta số gửi đã kích hoạt chưa. Không gửi tin nào.</div>' +
    '<div><button class="cdl-lnk" data-cdlwa="kich_hoat">Kích hoạt số WhatsApp</button></div>' +
    '<div class="cdl-mo">Điền PIN 6 số, bấm Lưu, rồi bấm nút này một lần. Số chuyển sang Đã kích hoạt là gửi được.</div>' +
    '<div><button class="cdl-lnk" data-cdlwa="su_kien">Đăng ký nhận sự kiện</button></div>' +
    '<div class="cdl-mo">Để khách bấm Ngừng nhận ưu đãi trên WhatsApp là máy tự gỡ đồng ý. Bấm sau khi đã dán App Secret, Verify token và đường nhận sự kiện trên Meta.</div>' +
    '<div class="cdl-f"><label for="cdl-wa-so">Số nhận tin thử</label>' +
    '<input class="tin" id="cdl-wa-so" type="tel" inputmode="tel" autocomplete="off" placeholder="0901 486 556" value="' + h(CDL.waSo || '') + '">' +
    '<div><button class="cdl-lnk" data-cdlwa="gui_thu">Gửi thử WhatsApp</button></div>' +
    '<div class="cdl-mo">Gửi thẳng qua WhatsApp (không đi Zalo trước) một mã thử 6 số tới số trên. Mã thử không đăng nhập được gì. Số nước ngoài gõ có dấu + ở đầu.</div>' + thu + '</div></div>';
}

async function cdlWa(viec, fnTab) {
  if (viec === 'gui_thu') return cdlWaGuiThu(fnTab);
  if (CDL.waKq && CDL.waKq.dang) return;
  if (viec !== 'xem' && cdlSoThay()) return toast('Bấm Lưu trước rồi mới bấm nút này.');
  if (viec === 'kich_hoat' && !await confirmSheet('Kích hoạt số WhatsApp?', 'Máy gửi PIN hai bước đã lưu lên Meta để đăng ký số gửi tin. Làm một lần.', 'Kích hoạt')) return;
  CDL.waKq = { dang: 1 };
  cdlVeTab(fnTab);
  try {
    var m = await api(viec === 'kich_hoat' ? 'vagabond.whatsapp.kich_hoat' : 'vagabond.whatsapp.trang_thai', {});
    if (viec === 'su_kien') { await api('vagabond.whatsapp.dang_ky_su_kien', {}); toast('Meta đã nhận đăng ký nhận sự kiện.', 5000); }
    CDL.waKq = m || {};
  } catch (e) {
    CDL.waKq = { loi_goi: (e && e.message) || 'Không gọi được máy chủ, thử lại sau.' };
  }
  if (document.getElementById('cdl-wa')) cdlVeTab(fnTab);
}

async function cdlWaGuiThu(fnTab) {
  if (CDL.waThu && CDL.waThu.dang) return;
  /* Codex #568: ô có trên màn thì đọc đúng ô, kể cả khi quản trị đã xoá trống;
     chỉ khi ô không còn (màn đã vẽ lại) mới dùng số đã nhớ. */
  var o = document.getElementById('cdl-wa-so');
  CDL.waSo = String(o ? o.value : (CDL.waSo || '')).trim();
  if (!CDL.waSo) return toast('Gõ số nhận tin thử trước.');
  if (cdlSoThay()) return toast('Bấm Lưu trước rồi mới bấm nút này.');
  CDL.waThu = { dang: 1 };
  cdlVeTab(fnTab);
  try {
    var m = (await api('vagabond.whatsapp.gui_thu', { so: CDL.waSo })) || {};
    CDL.waThu = { ok: 1, so: m.so || '', ma: m.ma || '' };
  } catch (e) {
    CDL.waThu = { loi: (e && e.message) || 'Không gọi được máy chủ, thử lại sau.' };
  }
  if (document.getElementById('cdl-wa')) cdlVeTab(fnTab);
  else toast(CDL.waThu.ok ? 'Đã gửi tin thử WhatsApp.' : 'Gửi thử WhatsApp chưa được: ' + CDL.waThu.loi, 6000);
}

async function cdlThuGsm(fnTab) {
  if (CDL.gsmKq && CDL.gsmKq.dang) return;
  if (cdlSoThay()) return toast('Bấm Lưu trước rồi mới thử kết nối GreenSM.');
  CDL.gsmKq = { dang: 1 };
  cdlVeTab(fnTab);
  try {
    var m = (await api('vagabond.greensm.thu_ket_noi', {})) || {};
    CDL.gsmKq = { ok: !!m.ok, buoc: m.buoc || [] };
  } catch (e) {
    CDL.gsmKq = { loi: (e && e.message) || 'Không gọi được máy chủ, thử lại sau.' };
  }
  /* Người dùng đã rời màn trong lúc chờ thì không kéo họ quay lại, chỉ báo ngắn. */
  if (document.getElementById('cdl-thu-gsm')) cdlVeTab(fnTab);
  else toast(CDL.gsmKq.ok ? 'GreenSM kết nối được.' : 'Thử kết nối GreenSM chưa xong, mở lại mục GreenSM để xem từng bước.', 6000);
}

async function cdlGuiThuZalo(r) {
  if (!r || !r.chat_id) return toast('Nhóm này chưa chọn nhóm Zalo.');
  try {
    var m = await api('vagabond.kenh_zalo.gui_thu', { chat_id: r.chat_id });
    toast((m && m.loi_nhan) || 'Đã gửi tin thử.');
  } catch (e) { toast((e && e.message) || 'Gửi thử chưa được'); }
}

function cdlVeBang(o) {
  if (o.fn === 'zalo_bot_phu') return cdlVeBotZalo(o);
  var rows = CDL.bang[o.fn] || [];
  return '<label style="display:block;font-size:13px;color:#4b545c">' + h(o.nhan) + '</label>' +
    (rows.length ? rows.map(function (r, i) {
      return '<div class="cdl-grp" data-cdlbang="' + h(o.fn) + '" data-cdldong="' + i + '"><b style="font-size:14px">' + h(r.ten_nhom || ('Dòng ' + (i + 1))) +
        '</b><div class="cdl-mo">' + h(o.fn === 'zalo_nhom' ? cdlTomDongZalo(r) : '') + '</div>' +
        // v579: anh Việt hỏi có nút gửi thử vào nhóm không; Desk và app cùng có.
        (o.fn === 'zalo_nhom' && r.chat_id ? '<button class="cdl-lnk" data-cdlguithu="' + i + '">Gửi thử vào nhóm này</button>' : '') + '</div>';
    }).join('') : '<div class="cdl-mo">Chưa có dòng nào.</div>') +
    '<button class="cdl-lnk" data-cdlbangthem="' + h(o.fn) + '">+ Thêm ' + (o.fn === 'zalo_nhom' ? 'nhóm nhận tin' : 'dòng') + '</button>';
}

/* ---------- v606 (Codex #492 P2 4325875324): bot Zalo thêm ----------
   Không đi lưới chung: token phải qua luu_bot (máy chủ kiểm với Zalo, cất mã
   hoá) rồi nối ngay, giống hộp Thêm bot trên Desk. Lưới chung chỉ tạo được
   dòng không token, không bao giờ gửi được (máy chủ cũng chặn đường đó). */
function cdlTenBot(ma) {
  var r = (CDL.bang.zalo_bot_phu || []).filter(function (x) { return String(x.ma_bot) === String(ma); })[0];
  return r ? ((r.ten_bot || ('bot số ' + ma)) + ' (số ' + ma + ')') : ('bot số ' + ma + ' đã xoá, đang gửi bằng bot chính');
}

function cdlChipBot(r) {
  var k = String(r.trang_thai || '');
  if (parseInt(r.co_token, 10) !== 1) return cdlChip('no', 'Chưa khai token');
  if (!k) return cdlChip('no', 'Chưa nối');
  if (k.indexOf('Đã xác minh') === 0) return cdlChip('ok', 'Đã nối');
  return cdlChip(k.indexOf('THẤT BẠI') >= 0 ? 'err' : 'off', k.split('. ')[0]);
}

function cdlVeBotZalo(o) {
  var rows = (CDL.bang[o.fn] || []).filter(function (r) { return r.ma_bot; });
  return '<label style="display:block;font-size:13px;color:#4b545c">' + h(o.nhan) + '</label>' +
    '<div class="cdl-mo">Dùng khi bot chính đã đầy nhóm. Mỗi nhóm tự gửi bằng bot đang ở trong nhóm đó.</div>' +
    rows.map(function (r) {
      return '<div class="cdl-grp"><b style="font-size:14px">' + h(cdlTenBot(r.ma_bot)) + '</b> ' + cdlChipBot(r) +
        '<div><button class="cdl-lnk" data-cdlbotnoi="' + h(r.ma_bot) + '">Nối lại</button> ' +
        '<button class="cdl-lnk" data-cdlbottoken="' + h(r.ma_bot) + '">Đổi token, tên</button></div></div>';
    }).join('') +
    '<button class="cdl-lnk" data-cdlbotthem="1">+ Thêm bot (bot chính đầy nhóm)</button>';
}

/* Nối và thêm bot ghi thẳng lên máy chủ rồi đọc lại cài đặt, nên phải chặn khi
   còn thay đổi chưa lưu (đọc lại sẽ đè mất, máy chủ cũng báo mốc modified lệch). */
function cdlChanBot() {
  if (!cdlSoThay()) return false;
  toast('Bấm Lưu các thay đổi đang sửa trước, rồi mới thêm hoặc nối bot.');
  return true;
}

/* Trả câu nhắc khi đọc lại hỏng (Codex #492 P2 4326242179): việc trên máy chủ đã
   xong nhưng bảng bot trên màn còn cũ, phải nói thẳng để quản trị không bấm lại. */
async function cdlTaiLaiBot() {
  try { cdlNhan(await api('vagabond.cai_dat_loi.lay', {})); return ''; }
  catch (e) { return ' Nhưng màn này chưa tải lại được cài đặt (' + ((e && e.message) || 'lỗi mạng') + '), danh sách bot bên dưới có thể còn cũ. Mở lại màn Cài đặt lõi để xem bản mới, đừng bấm lại.'; }
}

async function cdlNoiBot(ma) {
  if (cdlChanBot()) return;
  var tin;
  try {
    var n = await api('vagabond.kenh_zalo.dang_ky_webhook', { bot: ma });
    tin = (n && n.loi_nhan) || 'Đã nối bot.';
  } catch (e) { tin = (e && e.message) || 'Chưa nối được bot'; }
  tin += await cdlTaiLaiBot();
  toast(tin, 7000);
  var top = S.stack[S.stack.length - 1];
  if (top) top(); else cdlVeTong();
}

function cdlHopBot(ma) {
  if (cdlChanBot()) return;
  var r = (CDL.bang.zalo_bot_phu || []).filter(function (x) { return String(x.ma_bot) === String(ma); })[0];
  var nhap = { ten: (r && r.ten_bot) || '', token: '' };
  go(function () { cdlVeHopBot(ma, nhap); });
}

function cdlVeHopBot(ma, nhap) {
  var html = '<div class="cdl-khoi" style="padding:10px 14px">' +
    '<div class="cdl-mo">' + h(ma ? 'Dán token mới nếu bot đổi token; máy kiểm với Zalo rồi nối lại. Chỉ đổi tên thì để trống ô token.'
      : 'Tạo bot mới trên Zalo Bot Manager, bật quyền vào nhóm, chép token dán vào đây. Máy kiểm token với Zalo, cất mã hoá và nối bot luôn. Sau đó thêm bot vào nhóm Zalo và @nhắc nó một lần.') + '</div>' +
    '<div class="cdl-f"><label>Tên gợi nhớ</label><input class="tin" data-cdlbot="ten" value="' + h(nhap.ten) + '">' +
    '<div class="cdl-mo">Ví dụ: Bot nhóm Bếp. Để trống thì lấy tên bot trên Zalo.</div></div>' +
    '<div class="cdl-f"><label>Token của bot' + (ma ? '' : ' *') + '</label><input class="tin" type="password" autocomplete="off" data-cdlbot="token" value="">' +
    '<div class="cdl-mo">Zalo Bot Manager, chọn bot, mục Token. Token không hiện lại sau khi lưu.</div></div></div>' +
    '<button class="btn" id="cdlBotXong" style="width:100%">' + (ma ? 'Lưu' : 'Thêm và nối bot') + '</button>';
  var b = frame(ma ? 'Đổi token, tên ' + cdlTenBot(ma) : 'Thêm bot Zalo', html);
  b.oninput = function (e) {
    var k = e.target && e.target.getAttribute && e.target.getAttribute('data-cdlbot');
    if (k) nhap[k] = e.target.value;
  };
  b.onclick = function (e) { if (e.target.closest('#cdlBotXong')) return cdlGuiBot(ma, nhap); };
}

async function cdlGuiBot(ma, nhap) {
  var token = String(nhap.token || '').trim();
  if (!ma && !token) return toast('Dán token của bot mới trước (Zalo Bot Manager, chọn bot, mục Token).');
  if (CDL.dangBot) return;
  CDL.dangBot = 1;
  var m;
  try {
    m = await api('vagabond.kenh_zalo.luu_bot', { ma: ma || '', ten: String(nhap.ten || '').trim(), token: token });
  } catch (e) {
    CDL.dangBot = 0;
    return toast((e && e.message) || 'Chưa lưu được bot', 6000);
  }
  nhap.token = '';
  var tin = ma ? 'Đã lưu ' + cdlTenBot(ma) + '.' : 'Đã thêm bot số ' + ((m && m.ma_bot) || '') + '.';
  if (token && m && m.ma_bot) {
    try {
      var n = await api('vagabond.kenh_zalo.dang_ky_webhook', { bot: m.ma_bot });
      tin = (n && n.loi_nhan) || tin;
    } catch (e) { tin += ' Chưa nối được: ' + ((e && e.message) || 'lỗi') + '. Bấm Nối lại sau.'; }
  }
  CDL.dangBot = 0;
  tin += await cdlTaiLaiBot();
  toast(tin, 7000);
  back();
}

function cdlMoDong(fnBang, i) {
  var nhap = i < 0 ? {} : Object.assign({}, (CDL.bang[fnBang] || [])[i]);
  if (i < 0) ((CDL.d.bang[fnBang] || {}).cot || []).forEach(function (c) { if (c.kieu === 'Check' && c.fn === 'bat') nhap.bat = 1; });
  go(function () { cdlVeDong(fnBang, i, nhap); });
}

function cdlVeDong(fnBang, i, nhap) {
  var meta = CDL.d.bang[fnBang] || { cot: [] };
  var choGhi = meta.ghi_qua_hop_chon || [];
  // v604: Tin nhận là ô chính của nhóm Zalo, đặt ngay sau nhóm Zalo, trước Loại tin.
  var cot = meta.cot.slice();
  if (fnBang === 'zalo_nhom') {
    var iTin = cot.map(function (c) { return c.fn; }).indexOf('tin_nhan');
    var iChat = cot.map(function (c) { return c.fn; }).indexOf('chat_id');
    if (iTin > iChat && iChat >= 0) cot.splice(iChat + 1, 0, cot.splice(iTin, 1)[0]);
  }
  var coTin = String(nhap.tin_nhan || '').trim() !== '';
  var html = '<div class="cdl-khoi" style="padding:10px 14px">' + cot.map(function (c) {
    var v = nhap[c.fn];
    var mo = c.mo ? '<div class="cdl-mo">' + h(c.mo) + '</div>' : '';
    var nhan = '<label>' + h(c.nhan) + (c.bat_buoc ? ' *' : '') + '</label>';
    if (c.kieu === 'Check') {
      var b = parseInt(v, 10) === 1;
      return '<div class="cdl-row"><div class="cdl-x"><b>' + h(c.nhan) + '</b></div><button class="cdl-tg' + (b ? ' on' : '') + '" data-cdldbat="' + h(c.fn) + '"></button></div>';
    }
    if (fnBang === 'zalo_nhom' && c.fn === 'tin_nhan') {
      return '<div class="cdl-f">' + nhan + cdlGiaTri('<span>' + h(VGB_CD['tomTatTin'](v) || 'Chưa tích tin nào') + '</span>',
        '<button class="cdl-lnk" data-cdldtin="1">Chọn tin nhận</button>') +
        '<div class="cdl-mo">' + h(VGB_CD.GHI_CHU_TIN) + '</div></div>';
    }
    if (fnBang === 'zalo_nhom' && (c.fn === 'loai_tin' || c.fn === 'chu_de')) {
      var tach = String(v || '').split(/[,;]/).map(function (x) { return x.trim(); }).filter(Boolean);
      var N = VGB_CD.ZALO_NHAN[c.fn];
      return '<div class="cdl-f">' + nhan + cdlGiaTri(h(tach.length ? tach.map(function (x) { return (N[x] || ['', x])[1]; }).join(', ') : 'Tất cả'),
        '<button class="cdl-lnk" data-cdldchon="' + h(c.fn) + '">Chọn</button>') +
        (coTin ? '<div class="cdl-mo">Không dùng: nhóm đã chọn Tin nhận.</div>' : '') + '</div>';
    }
    if (fnBang === 'zalo_nhom' && c.fn === 'chat_id') {
      /* v691 (rà độc lập UI83): tên nhóm đã có mã ngắn của tệp chung; giao diện mới gập mã đầy đủ, bấm mới mở. */
      var maHien = uiB() && v ?
        '<details class="cdl-ma"><summary class="cdl-mo">Xem mã đầy đủ</summary><div class="cdl-mo" style="word-break:break-all">' + h(v) + '</div></details>' :
        '<div class="cdl-mo">' + h(v) + '</div>';
      return '<div class="cdl-f">' + nhan + cdlGiaTri((v ? '<span><b>' + h(cdlNhanNhomZalo({ chat_id: v })) + '</b>' + maHien + '</span>' : '<span style="color:#9aa1a8">Chưa chọn</span>'),
        '<button class="cdl-lnk" data-cdldnhom="1">Chọn nhóm đã nhắn bot</button>') + mo + '</div>';
    }
    if (fnBang === 'zalo_nhom' && c.fn === 'bot' && uiB()) {
      /* v691 (rà độc lập UI84): máy tự điền số bot khi lưu; giao diện mới hiện TÊN bot thay số trơn. */
      return '<div class="cdl-f">' + nhan + '<div class="cdl-val">' + h(cdlBotNhom(v)) + '</div>' + mo + '</div>';
    }
    if (c.chi_doc && choGhi.indexOf(c.fn) < 0) {
      return '<div class="cdl-f">' + nhan + '<div class="cdl-val">' + h(v == null ? '' : v) + '</div>' + mo + '</div>';
    }
    return '<div class="cdl-f">' + nhan + '<input class="tin" data-cdld="' + h(c.fn) + '" value="' + h(v == null ? '' : v) + '">' + mo + '</div>';
  }).join('') + '</div>' +
    '<button class="btn" id="cdlDongXong" style="width:100%">Xong</button>' +
    (i >= 0 ? '<button class="cdl-lnk" id="cdlDongXoa" style="color:#a42424;width:100%;justify-content:center">Xoá dòng này</button>' : '') +
    '<div class="cdl-mo" style="text-align:center">Bấm Xong rồi bấm Lưu ở cuối màn Cài đặt để ghi lên máy chủ.</div>';
  var b = frame(fnBang === 'zalo_nhom' ? (i < 0 ? 'Thêm nhóm nhận tin' : 'Sửa nhóm nhận tin') : 'Sửa dòng', html);
  b.oninput = function (e) {
    var fn = e.target && e.target.getAttribute && e.target.getAttribute('data-cdld');
    if (fn) nhap[fn] = e.target.value;
  };
  b.onclick = function (e) {
    var el;
    if ((el = e.target.closest('[data-cdldbat]'))) {
      var f = el.getAttribute('data-cdldbat'); nhap[f] = parseInt(nhap[f], 10) === 1 ? 0 : 1; return cdlVeDong(fnBang, i, nhap);
    }
    if ((el = e.target.closest('[data-cdldchon]'))) return cdlChonZalo(el.getAttribute('data-cdldchon'), nhap, function () { cdlVeDong(fnBang, i, nhap); });
    if (e.target.closest('[data-cdldtin]')) return cdlChonTinZalo(nhap, function () { cdlVeDong(fnBang, i, nhap); });
    if ((el = e.target.closest('[data-cdldnhom]'))) return cdlChonNhomZalo(nhap, function () { cdlVeDong(fnBang, i, nhap); }, i);
    if (e.target.closest('#cdlDongXong')) {
      if (!String(nhap.ten_nhom || '').trim() && fnBang === 'zalo_nhom') return toast('Đặt tên nhóm trước, ví dụ Kế toán.');
      var rows = CDL.bang[fnBang] = (CDL.bang[fnBang] || []).slice();
      if (i < 0) rows.push(nhap); else rows[i] = nhap;
      CDL.bangDoi[fnBang] = 1;
      return back();
    }
    if (e.target.closest('#cdlDongXoa')) {
      return confirmSheet('Xoá dòng này?', 'Nhóm này sẽ thôi nhận tin sau khi lưu.', 'Xoá', true).then(function (ok) {
        if (!ok) return;
        var rows = CDL.bang[fnBang] = (CDL.bang[fnBang] || []).slice();
        rows.splice(i, 1);
        CDL.bangDoi[fnBang] = 1;
        back();
      });
    }
  };
}

/* v691 (Codex #614): bảng vẽ lại sau mỗi lần tích, dòng cũ mất đi. Đưa focus về đúng dòng vừa
   đổi để người dùng bàn phím, trình đọc màn hình không bị ném về đầu trang. */
function cdlGiuFocus(box, thuoc, ma) {
  var ds = box.querySelectorAll('[' + thuoc + ']');
  for (var i = 0; i < ds.length; i++) if (ds[i].getAttribute(thuoc) === ma) { try { ds[i].focus(); } catch (e) { } return; }
}

/* Hộp chọn loại tin, chủ đề: mỗi lựa chọn có tên, biểu tượng và một dòng giải
   thích (cùng nguồn với Desk). Không tích gì là nhận tất cả. */
function cdlChonZalo(cot, nhap, xong) {
  var N = VGB_CD.ZALO_NHAN[cot], DM = VGB_CD.ZALO_DANH_MUC[cot];
  var dang = String(nhap[cot] || '').split(/[,;]/).map(function (x) { return x.trim(); }).filter(Boolean);
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  function ve() {
    box.innerHTML = '<div class="shh"><b>' + (cot === 'loai_tin' ? 'Nhóm này nhận loại tin nào?' : 'Nhóm này nhận chủ đề nào?') + '</b><div class="x">&times;</div></div>' +
      '<div class="cdl-mo" style="padding:6px 14px">Không tích ô nào là nhóm nhận <b>tất cả</b> ' + (cot === 'loai_tin' ? 'loại tin.' : 'chủ đề.') + '</div>' +
      '<div class="shl">' + DM.map(function (m) {
        var n = N[m] || ['', m, ''];
        /* v691 (Codex #614): trạng thái chọn đọc được bằng trình đọc màn hình, không chỉ bằng ký tự;
           data-phim để bộ phím chung (hopPhim, 00-nen.js) đổi Space, Enter thành bấm. */
        return '<div class="shi" data-cdlz="' + h(m) + '" role="checkbox" tabindex="0" data-phim="1" aria-checked="' + (dang.indexOf(m) >= 0) + '" style="align-items:flex-start;min-height:60px"><span style="font-size:18px">' + (dang.indexOf(m) >= 0 ? '☑' : '☐') +
          '</span><span style="font-size:18px">' + h(n[0]) + '</span><span style="flex:1"><b>' + h(n[1]) + '</b><div class="cdl-mo">' + h(n[2]) + '</div></span></div>';
      }).join('') + '</div><div style="padding:10px 14px"><button class="btn" data-cdlzxong="1" style="width:100%;margin:0">Xong</button></div>';
  }
  ve();
  ov.appendChild(box); document.body.appendChild(ov);
  box.onclick = function (e) {
    var r = e.target.closest('[data-cdlz]');
    if (r) {
      var m = r.getAttribute('data-cdlz'), k = dang.indexOf(m);
      if (k >= 0) dang.splice(k, 1); else dang.push(m);
      ve();
      return cdlGiuFocus(box, 'data-cdlz', m);
    }
    if (e.target.closest('[data-cdlzxong]') || e.target.closest('.x')) {
      if (e.target.closest('[data-cdlzxong]')) nhap[cot] = DM.filter(function (m) { return dang.indexOf(m) >= 0; }).join(', ');
      ov.remove();
      xong();
    }
  };
  return { ov: ov, box: box };
}

/* v604: anh Việt 18/10/2026 bỏ thư cảnh báo nội bộ, mọi tin đi nhóm Zalo; mỗi
   nhóm tích đúng tin cần nhận. Hộp chọn gom tin theo bộ phận, mỗi dòng là ô tích,
   tên và một dòng giải thích (cùng nguồn VGB_CD với Desk), mỗi bộ phận có nút
   Chọn cả mục. Không tích tin nào thì nhóm nhận theo Loại tin, Chủ đề như cũ. */
function cdlChonTinZalo(nhap, xong) {
  var BP = VGB_CD['tinTheoBoPhan']();
  var TONG = BP.reduce(function (n, bp) { return n + bp.tin.length; }, 0);
  /* v817: nhóm còn tích mã nguồn cũ: tích đủ cả loại thì hiện ở mã gom; tích một phần
     (rà #779) thì hiện ô tô nửa (màu nâu) kèm tên tin đang nhận, lưu lại đúng mã cũ cho tới khi
     người quản trị tự bấm nhận cả loại hoặc bỏ. */
  var tach0 = VGB_CD.tachTinNhan(VGB_CD.tachMa(nhap.tin_nhan));
  var dang = tach0.dang, motPhan = tach0.motPhan;
  function daTich() { return dang.concat(Object.keys(motPhan)); }
  /* v648 (anh Việt 11/11/2026: "ma trận tin báo làm anh nhức đầu mỗi lần tìm rồi
     cài"): ô tìm và chip Đã tích ở đầu hộp. Phần đầu dựng MỘT lần để ô tìm giữ
     chữ và con trỏ khi gõ; mỗi lần gõ, tích, bỏ tích chỉ vẽ lại danh sách. */
  var tu = '', chiDaTich = false;
  var ov = document.createElement('div'); ov.className = 'sh';
  var box = document.createElement('div'); box.className = 'shb';
  box.innerHTML = '<div class="shh"><b>Nhóm này nhận những tin nào?</b><div class="x">&times;</div></div>' +
    '<div class="cdl-mo" style="padding:6px 14px">' + h(VGB_CD.GHI_CHU_TIN) + '</div>' +
    '<div style="padding:4px 14px 6px"><input class="tin" data-cdlttim="1" placeholder="Tìm tin, ví dụ: đối soát, lệch tiền, bill, kho" autocomplete="off" style="width:100%"></div>' +
    '<div data-cdltloc="1" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:0 14px 6px"></div>' +
    '<div class="shl" data-cdltds="1"></div>' +
    '<div style="padding:10px 14px"><button class="btn" data-cdltxong="1" style="width:100%;margin:0">Xong</button></div>';
  function hien() { return VGB_CD.locTin(BP, tu, chiDaTich, daTich()); }
  function ve() {
    /* Anh Việt 02/11/2026: tích một tin là cả bảng cuộn về đầu, khó thao tác.
       Chỉ vẽ lại danh sách nên giữ được vị trí cuộn cũ. */
    var ds = box.querySelector('[data-cdltds]'), cuon = ds.scrollTop || 0;
    var cac = hien();
    var soHien = cac.reduce(function (n, bp) { return n + bp.tin.length; }, 0);
    box.querySelector('[data-cdltloc]').innerHTML =
      '<button class="chip' + (chiDaTich ? '' : ' on') + '" data-cdltchi="0">Tất cả (' + TONG + ')</button>' +
      '<button class="chip' + (chiDaTich ? ' on' : '') + '" data-cdltchi="1">Đã tích (' + daTich().length + ')</button>' +
      '<span class="cdl-mo" style="margin:0">' + ((tu || chiDaTich) ? 'Đang hiện ' + soHien + ' trên ' + TONG + ' tin' : '') + '</span>';
    ds.innerHTML = cac.length ? cac.map(function (bp) {
      var k = BP.map(function (x) { return x.bo_phan; }).indexOf(bp.bo_phan);
      return '<div' + (typeof uiB === 'function' && uiB() ? ' class="ui-dong-chon"' : '') + ' style="display:flex;align-items:center;gap:8px;padding:10px 14px 2px;font-size:14px"><b style="flex:1">' + h(bp.bo_phan) + '</b>' +
        '<button class="cdl-lnk" data-cdltca="' + k + '">' + ((tu || chiDaTich) ? 'Chọn cả ' + bp.tin.length + ' tin đang hiện' : 'Chọn cả mục') + '</button></div>' +
        bp.tin.map(function (t) {
          var tich = dang.indexOf(t.ma) >= 0, nua = !tich && motPhan[t.ma];
          return '<div class="shi" data-cdlt="' + h(t.ma) + '" role="checkbox" tabindex="0" data-phim="1" aria-checked="' + (tich ? 'true' : (nua ? 'mixed' : 'false')) + '" style="align-items:flex-start;min-height:60px"><span style="font-size:18px">' + (tich ? '☑' : (nua ? '<i aria-hidden="true" style="display:inline-block;width:13px;height:13px;margin:3px 2px 0;border:2px solid #92400e;border-radius:3px;background:linear-gradient(90deg,#92400e 50%,transparent 50%)"></i>' : '☐')) +
            '</span><span style="flex:1"><b>' + h(t.ten) + '</b><div class="cdl-mo">' + h(t.giai_thich) + '</div>' +
            (nua ? '<div class="cdl-mo" data-cdltmp="1" style="color:#92400e">' + h(VGB_CD.chuMotPhan(t.ma, motPhan[t.ma])) + '</div>' : '') + '</span></div>';
        }).join('');
    }).join('') : '<div class="cdl-mo" data-cdltrong="1" style="padding:16px 14px">' +
      (chiDaTich && !tu ? 'Nhóm này chưa tích tin nào. Bấm Tất cả để xem danh mục.' : 'Không có tin nào khớp "' + h(tu) + '". Thử chữ khác, gõ không dấu cũng được.') + '</div>';
    if (cuon) ds.scrollTop = cuon;
  }
  ve();
  ov.appendChild(box); document.body.appendChild(ov);
  box.oninput = function (e) {
    if (!(e.target && e.target.getAttribute && e.target.getAttribute('data-cdlttim'))) return;
    tu = e.target.value || '';
    box.querySelector('[data-cdltds]').scrollTop = 0;
    ve();
  };
  box.onclick = function (e) {
    var r = e.target.closest('[data-cdlt]');
    if (r) {
      /* Nửa -> cả loại -> bỏ. Bấm vào loại đang nhận một phần là chọn mở rộng rõ ràng. */
      var m = r.getAttribute('data-cdlt'), k = dang.indexOf(m);
      if (k >= 0) dang.splice(k, 1); else dang.push(m);
      delete motPhan[m];
      ve();
      return cdlGiuFocus(box, 'data-cdlt', m);
    }
    var chi = e.target.closest('[data-cdltchi]');
    if (chi) {
      chiDaTich = chi.getAttribute('data-cdltchi') === '1';
      box.querySelector('[data-cdltds]').scrollTop = 0;
      return ve();
    }
    var ca = e.target.closest('[data-cdltca]');
    if (ca) {
      /* Đang tìm thì Chọn cả chỉ tác động lên các tin ĐANG HIỆN của mục đó. */
      var ten = (BP[parseInt(ca.getAttribute('data-cdltca'), 10)] || {}).bo_phan;
      var ds = (hien().filter(function (bp) { return bp.bo_phan === ten; })[0] || { tin: [] }).tin.map(function (t) { return t.ma; });
      var het = ds.every(function (m) { return dang.indexOf(m) >= 0; });
      ds.forEach(function (m) { var j = dang.indexOf(m); if (het && j >= 0) dang.splice(j, 1); if (!het && j < 0) dang.push(m); delete motPhan[m]; });
      return ve();
    }
    if (e.target.closest('[data-cdltxong]') || e.target.closest('.x')) {
      // Lưu theo thứ tự danh mục, mã đã bỏ khỏi danh mục rơi ra (máy chủ cũng chặn mã lạ).
      if (e.target.closest('[data-cdltxong]')) nhap.tin_nhan = VGB_CD.ghepTinNhan(dang, motPhan).join(', ');
      ov.remove();
      xong();
    }
  };
  return { ov: ov, box: box };
}

/* v591: anh Việt 12/10/2026 nối nhóm thứ hai không được. Zalo không gửi tên nhóm,
 * nên hai nhóm cùng hiện tên người nhắc bot ("Viet Nguyen"), và danh sách lấy từ
 * bản tải lúc mở màn nên nhóm vừa nhắc bot không hiện. Từ nay: đọc danh sách mới
 * từ máy chủ mỗi lần bấm, gọi nhóm bằng MÃ NHÓM (bot cũng trả lời mã này trong
 * nhóm), báo nhóm nào đang gán cho dòng nào, và không tự lấy tên người làm tên nhóm. */
function cdlBotNhom(ma) {
  /* v691 (UI84): ô bot của nhóm Zalo. Trống là máy chọn khi lưu, 1 là bot chính, số khác đọc tên ở cdlTenBot. */
  var m = String(ma == null ? '' : ma).trim();
  if (!m) return 'Máy tự chọn khi lưu';
  return m === '1' ? 'Bot chính (số 1)' : cdlTenBot(m);
}
function cdlNhanNhomZalo(x) {
  // Dùng ngoặc vuông để bộ tách hàm của ca DOM không hiểu nhầm phương thức
  // module chung là một hàm toàn cục nằm trong app_bep.js.
  return VGB_CD['nhanNhomZalo'](x);
}
function cdlGioZalo(luc) {
  var m = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}:\d{2})/.exec(String(luc || ''));
  return m ? m[4] + ' ngày ' + m[3] + '/' + m[2] : String(luc || '');
}
async function cdlChonNhomZalo(nhap, xong, iDong) {
  var ds;
  try { ds = await api('vagabond.kenh_zalo.nhom_da_nhan_bot', {}); } catch (e) { ds = null; }
  if (!Array.isArray(ds)) return toast('Chưa tải được danh sách nhóm Zalo. Thử lại sau ít giây.');
  if (!ds.length) return toast('Chưa có nhóm Zalo nào nhắc bot. Thêm bot vào nhóm, gõ @ chọn bot rồi gửi; bot sẽ trả lời mã nhóm, sau đó bấm lại nút này.');
  sheet('Chọn nhóm Zalo theo mã nhóm', ds.map(function (x) {
    // Danh sách này vừa đọc từ máy chủ, nên không dùng CDL.bang đã tải lúc mở
    // màn. Khi sửa, chỉ bỏ chính dòng hiện tại khỏi các tên máy chủ trả về.
    var tenDangSua = iDong >= 0 && CDL.bang.zalo_nhom[iDong] ? String(CDL.bang.zalo_nhom[iDong].ten_nhom || '').trim() : '';
    var dung = (x.dang_gan || []).filter(function (ten) { return !tenDangSua || ten !== tenDangSua; });
    return {
      label: cdlNhanNhomZalo({ chat_id: x.chat_id, dang_gan: dung }), value: x.chat_id,
      phu: 'Nhắc bot lúc ' + cdlGioZalo(x.luc) + (x.nguoi ? ', người nhắc: ' + x.nguoi : '') +
        (dung.length ? '. Đang gán cho: ' + dung.join(', ') : ''),
      tim: x.ma + ' ' + (x.nguoi || ''), dung: dung,
    };
  }), nhap.chat_id, function (it) {
    if (it.dung.length) return toast(cdlNhanNhomZalo({ chat_id: it.value }) + ' đang gán cho ' + it.dung.join(', ') + '. Mỗi nhóm Zalo chỉ gán cho một dòng.');
    nhap.chat_id = it.value;
    xong();
  }, true);
}

/* ---------- Lưu ---------- */
async function cdlLuu() {
  var n = cdlSoThay();
  if (!n) return;
  var ts = { thay: JSON.stringify(CDL.thay), xoa_khoa: JSON.stringify(Object.keys(CDL.xoaKhoa)), modified: CDL.d.modified };
  var bang = {};
  Object.keys(CDL.bangDoi).forEach(function (k) { bang[k] = CDL.bang[k]; });
  if (Object.keys(bang).length) ts.bang = JSON.stringify(bang);
  var nut = document.getElementById('cdlLuu');
  if (nut) { nut.disabled = true; nut.textContent = 'Đang lưu...'; }
  try {
    var d = await api('vagabond.cai_dat_loi.luu', ts);
    cdlNhan(d);
    toast('Đã lưu ' + n + ' thay đổi');
  } catch (e) {
    toast(String((e && e.message) || 'Không lưu được').replace(/<br\s*\/?>/g, ' '), 6000);
    cdlCapNhatNut();
    return;
  }
  var top = S.stack[S.stack.length - 1];
  if (top) top(); else cdlVeTong();
}
