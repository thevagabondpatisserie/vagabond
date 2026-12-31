/* ---------- Chuông thông báo (v619) ----------

Anh Việt 28/10/2026 chọn "một chuông gộp cả hai": chuông ở góc trên trang chủ, số
đỏ là việc đang chờ mình cộng tin chưa đọc. Bấm vào mở màn có hai thẻ: Thông báo
(chính các tin Zalo đã gửi cho bộ phận mình, xem lại không phải lục Zalo, bấm tin
là mở đúng màn) và Việc cần làm (màn đã có). Máy chủ lọc tin theo bộ phận, màn chỉ
vẽ: vagabond/chuong.py. */
var CH_SO = { luc: 0, kq: null };
var CH_MO = {};

/* Nút chuông trên thanh đầu màn gốc. Chỉ người đã đăng nhập mới có. */
function vgbNutChuong() {
  if (!S.user || S.user === 'Guest') return '<span class="ic"></span>';
  return '<button class="ic" id="vgbChuong" aria-label="Thông báo và việc cần làm" style="position:relative">' +
    '&#128276;<span id="vgbChuongSo" style="display:none;position:absolute;top:0;right:-4px;min-width:20px;height:20px;' +
    'padding:0 5px;border-radius:10px;background:#dc2626;color:#fff;font-size:13px;font-weight:800;line-height:20px;' +
    'text-align:center;box-sizing:border-box"></span></button>';
}
window.vgbNutChuong = vgbNutChuong;

function chVeSo(kq) {
  var o = document.getElementById('vgbChuongSo');
  if (!o) return;
  var n = (kq && kq.tong) || 0;
  o.textContent = n > 99 ? '99+' : String(n);
  o.style.display = n ? '' : 'none';
}

/* v1053: MỘT lời gọi cho cả số chuông và số ô Việc cần làm. Trước đây mở trang chủ là máy chủ dựng cả danh
   sách việc hai lần (chuong.dem gọi lại đúng viec_can_lam.dem, đo 25/12/2026 mỗi lượt khoảng nửa giây).
   `moi` = hỏi số mới, bỏ bản nhớ một phút; đang có lời gọi chờ thì dùng chung. */
var CH_CHO = null;
function vgbChuongHoi(moi) {
  if (CH_CHO) return CH_CHO;
  if (!moi && CH_SO.kq && Date.now() - CH_SO.luc < 60000) return Promise.resolve(CH_SO.kq);
  CH_CHO = api('vagabond.chuong.dem', {}).then(function (kq) {
    CH_CHO = null;
    CH_SO = { luc: Date.now(), kq: kq };
    chVeSo(kq);
    pwaSoGoc((kq && kq.tong) || 0);
    return kq;
  }, function (e) { CH_CHO = null; throw e; });
  return CH_CHO;
}
window.vgbChuongHoi = vgbChuongHoi;

/* Quay lại app thì số ở góc biểu tượng phải theo kịp: vừa xử xong việc, hay vừa có tin đẩy tới.
   Chỉ máy có lệnh đặt số mới hỏi, và không hỏi dày hơn một lần mỗi phút. */
if (typeof document !== 'undefined' && document.addEventListener) document.addEventListener('visibilitychange', function () {
  if (document.visibilityState !== 'visible' || !navigator.setAppBadge) return;
  if (!S.user || S.user === 'Guest' || Date.now() - CH_SO.luc < 60000) return;
  vgbChuongHoi(true).catch(function () { });
});

/* Gắn nút và đeo số. Hỏi máy chủ tối đa một lần mỗi phút; hỏng thì im lặng. */
async function vgbGanChuong() {
  var nut = document.getElementById('vgbChuong');
  if (!nut) return;
  nut.onclick = function () { vgbGo('CHUONG'); };
  try { chVeSo(await vgbChuongHoi()); } catch (e) { }
}
window.vgbGanChuong = vgbGanChuong;

function chLuc(s) {
  var t = String(s || '');
  return t.length >= 16 ? t.slice(8, 10) + '/' + t.slice(5, 7) + ' ' + t.slice(11, 16) : t;
}

/* Bấm "Mở" của một tin. Đường của chính app thì mở trong app; có tham số
   (vd ?mo=<mã phiếu>) thì tải lại đúng địa chỉ để màn đọc được tham số. */
function chMo(link) {
  var u;
  try { u = new URL(link, location.href); } catch (e) { return; }
  var cung = u.hostname === location.hostname || /(^|\.)thevagabondpatisserie\.com$/.test(u.hostname);
  if (!cung) { window.open(u.href, '_blank'); return; }
  var d = u.pathname.replace(/^\/+|\/+$/g, '');
  if (!u.search && VGB_DUONG[d]) { vgbGo(VGB_DUONG[d]); return; }
  location.href = u.pathname + u.search;
}

function chVe(kq, viec) {
  var ds = kq.ds || [];
  var moi = ds.filter(function (x) { return x.moi; }).length;
  var body = '<div style="display:flex;gap:8px;padding:12px 12px 4px">' +
    '<button class="chip on" style="flex:1;margin:0">🔔 Thông báo' + (moi ? ' · ' + moi + ' mới' : '') + '</button>' +
    '<button class="chip" id="chViec" style="flex:1;margin:0">📌 Việc cần làm' + (viec ? ' · ' + viec : '') + '</button></div>' +
    '<div style="padding:4px 14px 6px;font-size:13px;color:#8a90a0">Tin Zalo đã gửi cho bộ phận của bạn trong ' +
    (kq.so_ngay || 14) + ' ngày gần nhất. Bấm Mở để vào đúng màn.</div>';
  if (!kq.co_phong_ban) {
    body += '<div class="emp"><div class="e1">🏷️</div><div class="e2">Tài khoản của bạn chưa gắn phòng ban, nên máy chưa biết tin nào là của bạn. ' +
      'Nhờ quản trị gắn phòng ban ở màn Người dùng.</div></div>';
  } else if (!ds.length) {
    body += '<div class="emp"><div class="e1">📭</div><div class="e2">Chưa có tin nào cho bộ phận của bạn.</div></div>';
  } else {
    ds.forEach(function (x, i) {
      var mo = !!CH_MO[x.ten];
      var than = String(x.than || '');
      var dai = than.split('\n').length > 3 || than.length > 240;
      var hien = mo || !dai ? than : than.split('\n').slice(0, 3).join('\n').slice(0, 240) + '…';
      body += '<div class="card" data-chi="' + i + '" style="padding:12px 14px;' + (x.moi ? 'border-left:4px solid #0f766e;' : '') + '">' +
        '<div style="display:flex;justify-content:space-between;gap:8px;align-items:baseline">' +
        '<b style="font-size:14px;line-height:1.35">' + h(x.tieu_de) + '</b>' +
        '<span style="font-size:13px;color:#98a2b3;white-space:nowrap">' + h(chLuc(x.luc)) + '</span></div>' +
        (hien ? '<div style="font-size:13px;color:#475467;white-space:pre-line;margin-top:6px;line-height:1.5">' + h(hien) + '</div>' : '') +
        '<div style="display:flex;gap:8px;margin-top:8px">' +
        (dai ? '<button class="chip" data-chxem="' + i + '" style="margin:0">' + (mo ? 'Thu gọn' : 'Xem hết') + '</button>' : '') +
        (x.link ? '<button class="chip on" data-chmo="' + i + '" style="margin:0">Mở</button>' : '') +
        '</div></div>';
    });
    /* Codex 4404477923: tin cũ hơn không bị cắt mất, bấm là tải thêm. */
    if (kq.con_nua) body += '<div style="padding:4px 12px 16px"><button class="chip" id="chCuHon" style="margin:0;width:100%">Xem tin cũ hơn</button></div>';
  }
  var b = frame('Chuông thông báo', body);
  var nv = document.getElementById('chViec');
  if (nv) nv.onclick = function () { vgbGo('VCL'); };
  var nc = document.getElementById('chCuHon');
  if (nc) nc.onclick = async function () {
    nc.disabled = true;
    try {
      /* Codex 4408086813: mốc trang sau lấy từ máy chủ (dòng cũ nhất đã đọc), không từ tin cuối
         đang hiện, để trang chỉ toàn bản sao vẫn đi tiếp. Mốc không lùi được thì thôi tải. */
      var truoc = kq.tiep || ds[ds.length - 1].luc;
      var r = await api('vagabond.chuong.thong_bao', { truoc: truoc });
      /* Codex 4407978626: máy chủ gộp từng trang riêng, tin gửi nhiều nhóm có thể nằm hai bên
         ranh trang. Gộp lại khi nối, cùng khoá với máy chủ (mã tin, tiêu đề, thân, đường mở). */
      var khoa = function (x) { return [x.ma_tin, x.tieu_de, x.than, x.link].join('\u0001'); };
      var da = {};
      ds.forEach(function (x) { da[khoa(x)] = 1; });
      kq.ds = ds.concat((r.ds || []).filter(function (x) { var k = khoa(x); if (da[k]) return false; da[k] = 1; return true; }));
      kq.tiep = r.tiep || '';
      kq.con_nua = r.con_nua && kq.tiep && kq.tiep < truoc ? 1 : 0;
    } catch (e) { kq.con_nua = 1; }
    chVe(kq, viec);
  };
  b.onclick = function (e) {
    var t = e.target.closest('[data-chmo]');
    if (t) { chMo(ds[+t.getAttribute('data-chmo')].link); return; }
    t = e.target.closest('[data-chxem]');
    if (t) {
      var x = ds[+t.getAttribute('data-chxem')];
      CH_MO[x.ten] = !CH_MO[x.ten];
      chVe(kq, viec);
    }
  };
}

async function scrChuong() {
  frame('Chuông thông báo', '<div class="emp"><div class="e1">⏳</div><div class="e2">Đang gom tin của bạn...</div></div>');
  var kq, dem = null;
  try {
    var r = await Promise.all([api('vagabond.chuong.thong_bao', {}), api('vagabond.chuong.dem', {}).catch(function () { return null; })]);
    kq = r[0]; dem = r[1];
  } catch (e) {
    frame('Chuông thông báo', '<div class="emp"><div class="e1">⚠️</div><div class="e2">' +
      h((e && e.message) || 'Không gom được tin') + '</div></div>');
    return;
  }
  chVe(kq, (dem && dem.viec) || 0);
  /* Đã mở thẻ Thông báo là đã đọc, nhưng chỉ tới tin mới nhất ĐÃ HIỆN (máy chủ luôn
     trả hết tin chưa đọc); tin tới sau lúc mở màn vẫn là tin mới. */
  try {
    await api('vagabond.chuong.da_xem', { den: kq.moc_moi || '' });
    CH_SO = { luc: Date.now(), kq: { tong: (dem && dem.viec) || 0, viec: (dem && dem.viec) || 0, tin: 0 } };
    if (dem) pwaSoGoc(dem.viec || 0);
  } catch (e) { }
}

/* ==================== v802 Việc được nhắc ====================
   Anh Việt 13/12/2026, mục 2 "Nhắc việc đã giao": tin Zalo VIỆC CẦN LÀM có một link mở đúng chỗ làm.
   Một việc thì mở thẳng bước cần làm; nhiều việc thì mở đúng tập việc trong tin:
   /viec-duoc-nhac?loai=cv|dc|hs&ds=MA1,MA2. Máy chủ (nhac_viec.tap) lọc theo quyền người mở và đọc
   trạng thái HIỆN TẠI; mở màn chỉ xem, không tạo, không duyệt, không đánh dấu xong. */
var VDN = { loai: '', ds: '', tt: '', nhom: '', tim: '' }, vdnKq = null;
/* THUẦN: đọc loai, ds từ địa chỉ; chỉ nhận đúng đường của màn này, mã gồm chữ, số, gạch nối. */
function vdnTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/viec-duoc-nhac') return null;
  var q;
  try { q = new URLSearchParams(String(tim || '')); } catch (e) { return null; }
  var loai = (q.get('loai') || '').trim();
  if (['cv', 'dc', 'hs'].indexOf(loai) < 0) return null;
  var ds = (q.get('ds') || '').split(',').map(function (x) { return x.trim(); }).filter(function (x) { return /^[A-Za-z0-9][A-Za-z0-9-]{2,39}$/.test(x); });
  if (!ds.length) return null;
  return { loai: loai, ds: ds.slice(0, 30).join(',') };
}
try {
  var vdnDau = vdnTuDiaChi(location.search, location.pathname);
  if (vdnDau) { VDN.loai = vdnDau.loai; VDN.ds = vdnDau.ds; }
} catch (eVdn) { }
/* Phần hỏi của địa chỉ màn (vgbApDiaChi ghi lại sau khi khung app đổi đường). */
function vdnHoi() {
  return VDN.loai && VDN.ds ? '?loai=' + encodeURIComponent(VDN.loai) + '&ds=' + encodeURIComponent(VDN.ds).replace(/%2C/g, ',') : '';
}
/* THUẦN: đếm theo một khoá của dòng (chu hoặc nhom), giữ thứ tự gặp đầu tiên. */
function vdnDem(dong, khoa) {
  var ra = [], vt = {};
  (dong || []).forEach(function (r) {
    var t = r[khoa] || '';
    if (!(t in vt)) { vt[t] = ra.length; ra.push({ t: t, so: 0, mau: r.mau }); }
    ra[vt[t]].so++;
  });
  return ra;
}
/* THUẦN: lọc theo chip trạng thái, chip nhóm và chữ tìm (bỏ dấu nếu có nsgBoDau). */
function vdnLoc(dong, s) {
  var bd = typeof nsgBoDau === 'function' ? nsgBoDau : function (x) { return String(x || '').toLowerCase(); };
  var tu = bd(s.tim || '').trim().split(/\s+/).filter(Boolean);
  return (dong || []).filter(function (r) {
    if (!locKhop(s.tt, r.chu) || !locKhop(s.nhom, r.nhom)) return false;
    var c = bd([r.ten, r.phu, r.nhom, r.chu, r.ly_do, r.nguoi_xong].join(' '));
    return tu.every(function (t) { return c.indexOf(t) >= 0; });
  });
}
/* THUẦN: dòng tự mở khi tin chỉ nhắc đúng một việc và người mở xem được việc đó. */
function vdnTuMo(kq) {
  var d = (kq && kq.dong) || [];
  return (+kq.tong === 1 && d.length === 1 && d[0].mo) ? d[0] : null;
}
function vdnMo(r, thay) {
  if (r.mo === 'cham_cong') { ccMoSau = r.ma; return go(scrCc, thay); }
  if (r.mo === 'hs') return go(function () { return scrHsns(r.ma); }, thay);
  if (r.mo === 'cv_ct') return go(function () { return scrCvCt(r.ma); }, thay);
  if (r.mo === 'dc_xn') return go(function () { return scrNhanDcXacNhan(r.ma); }, thay);
  if (r.mo === 'dc_xem') { HVK.mo = r.ma; HVK.ngay = 30; return go(scrHangVeKho, thay); }
  toast('Việc này bạn chỉ xem được trạng thái.', 4000);
}
async function scrVdn() {
  var ten = 'Việc được nhắc';
  if (!VDN.loai || !VDN.ds) {
    frame(ten, '<div class="emp"><div class="e1">🔗</div><div class="e2">Link nhắc việc không đủ thông tin</div>' +
      '<div class="e3">Mở lại đúng link trong tin VIỆC CẦN LÀM trên Zalo nhóm bộ phận.</div></div>');
    return;
  }
  frame(ten, ccCho('Đang đọc trạng thái việc...'));
  try { vdnKq = await api('vagabond.nhac_viec.tap', { loai: VDN.loai, ds: VDN.ds }); }
  catch (e) { var k0 = frame(ten, ccLoi(errMsg(e), 'data-vdnthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-vdnthu]')) go(scrVdn, true); }; return; }
  var mot = vdnTuMo(vdnKq);
  if (mot) { vdnMo(mot, true); return; }
  vdnVe();
}
function vdnDsHtml() {
  var kq = vdnKq || {}, ds = vdnLoc(kq.dong, VDN);
  if (!(kq.dong || []).length) {
    return '<div class="emp"><div class="e1">🔒</div><div class="e2">Bạn không xem được việc nào trong tin này.</div>' +
      '<div class="e3">' + (+kq.chua_khai_kho ? 'Tài khoản chưa khai Kho phụ trách. Báo quản trị hệ thống khai ở màn Người dùng rồi mở lại link.'
        : 'Việc đã đổi người, đổi ca, hoặc tin được chuyển tiếp từ người khác. Mở ' + h((kq.mo_rong || {}).chu || 'màn của bộ phận') + ' để xem việc của mình.') + '</div></div>';
  }
  if (!ds.length) return '<div class="emp"><div class="e1">🔎</div><div class="e2">Không thấy việc nào khớp bộ lọc.</div><div class="e3">Bấm "Tất cả" hoặc xoá chữ tìm.</div></div>';
  return '<div class="card" style="padding:4px 16px">' + ds.map(function (r, i) {
    return '<div role="button" tabindex="0" data-phim="1" data-vdnmo="' + h(r.ma) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:64px;padding:8px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r.ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(r.phu || '') + '</div>' +
      (r.nguoi_xong ? '<div style="font-size:13px;color:#067647;font-weight:700">' + h('✓ ' + r.nguoi_xong) + '</div>' : '') +
      (r.ly_do ? '<div style="font-size:13px;color:#b42318">' + h('Lý do: ' + r.ly_do) + '</div>' : '') + '</div>' +
      ccChip(r.chu, r.mau) + '<span aria-hidden="true" style="color:#475467;flex:none">›</span></div>';
  }).join('') + '</div>';
}
function vdnVe() {
  var kq = vdnKq || {}, dong = kq.dong || [], mr = kq.mo_rong || {};
  var c1 = ccNutChip('data-vdntt=""', 'Tất cả', dong.length, !VDN.tt) + vdnDem(dong, 'chu').map(function (x) {
    return ccNutChip('data-vdntt="' + h(x.t) + '"', x.t, x.so, VDN.tt === x.t, x.mau === 'r' ? '#b42318' : '#0d9488');
  }).join('');
  var c2 = ccNutChip('data-vdnnhom=""', { dc: 'Mọi kho', hs: 'Mọi bộ phận' }[kq.loai] || 'Mọi điểm', null, !VDN.nhom, '#4338ca') + vdnDem(dong, 'nhom').map(function (x) {
    return ccNutChip('data-vdnnhom="' + h(x.t) + '"', x.t, x.so, VDN.nhom === x.t, '#4338ca');
  }).join('');
  var c3 = ccNutChip('data-vdntap="1"', 'Trong tin nhắc', +kq.tong || 0, true, '#075985') + (mr.khoa ? ccNutChip('data-vdnrong="1"', mr.chu, null, false, '#075985') : '');
  var dau = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    '<div style="font-size:14px;color:var(--ui-ink,#101828);line-height:1.5">' + h(kq.ten || '') + '. Trạng thái đọc lúc mở màn, bấm một dòng để mở đúng chỗ làm.</div>' +
    (dong.length > 4 ? '<input class="nt" id="vdnTim" type="search" placeholder="Tìm tên việc, người, phiếu" value="' + h(VDN.tim) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">' : '') +
    /* Không xem được việc nào: hai hàng lọc không có gì để lọc, chỉ giữ hàng Phạm vi để mở màn của mình. */
    (dong.length ? locGon([
      { ten: 'Trạng thái', tap: VDN.tt, html: ccHang(c1) },
      { ten: { dc: 'Kho nhận', hs: 'Bộ phận' }[kq.loai] || 'Điểm làm', tap: VDN.nhom, html: ccHang(c2) }]) : '') + ccNhanHang('Phạm vi') + ccHang(c3) +
    (+kq.an ? '<div style="font-size:13px;color:#93370d;line-height:1.5">' + h(kq.an + ' việc trong tin không thuộc phạm vi của bạn nên không hiện.') + '</div>' : '') + '</div>';
  var k = frame('Việc được nhắc', dau + '<div id="vdnDs">' + vdnDsHtml() + '</div><div style="height:20px"></div>');
  var o = k.querySelector('#vdnTim');
  if (o) o.oninput = function () { VDN.tim = o.value; var d = document.getElementById('vdnDs'); if (d) d.innerHTML = vdnDsHtml(); };
  ccGanBam(k, function (e) {
    var t;
    if ((t = e.target.closest('[data-vdntt]'))) { VDN.tt = t.getAttribute('data-vdntt'); vdnVe(); return; }
    if ((t = e.target.closest('[data-vdnnhom]'))) { VDN.nhom = t.getAttribute('data-vdnnhom'); vdnVe(); return; }
    if (e.target.closest('[data-vdnrong]')) { vgbGo(mr.khoa); return; }
    if ((t = e.target.closest('[data-vdnmo]'))) {
      var ma = t.getAttribute('data-vdnmo'), r = dong.filter(function (x) { return x.ma === ma; })[0];
      if (r) vdnMo(r);
    }
  });
}

/* ==================== v870 Nhận tin việc qua Zalo riêng (anh Việt chọn 16/12/2026, hướng A + B) ====================

Anh Việt: "Phần tin nhắc qua zalo anh phải tự thao tác nhiều quá (tạo bot, add bot,...)". Mỗi bot Zalo
chỉ vào được khoảng hai nhóm, nên thay vì nhóm, bot nhắn RIÊNG từng người: một bot đủ cho cả tiệm.
Máy chủ: vagabond/zalo_rieng.py. Hai màn:
- scrZaloRieng: của mỗi người. Lấy mã 4 số, gửi mã cho bot trong Zalo, bot trả lời "Đã nối". Sau đó
  tắt bật từng loại tin, gửi thử, ngừng nhận. Có lối sang Thông báo trên điện thoại (chuông app
  dự phòng khi Zalo từ chối gửi).
- scrZaloRiengDs: của quản lý. Ai đã nối, ai chưa, ai bị Zalo từ chối; nhắc người chưa nối qua chuông
  app. Quản trị dán đường mở chat với bot một lần cho cả tiệm. */

var zrKq = null;
var zrDs = null;
/* v930: người giữ việc theo mảng (nguoi_giu.py). null: chưa đọc hoặc đọc lỗi (phần này ẩn,
   danh sách người nối vẫn hiện); {ds, sua}. */
var zrMang = null, zrMangLoi = '';
var zrLocS = { tt: '', bp: '', ngay: '', tim: '' };
var zrHen = 0;
var ZR_TT = [
  { k: '', t: 'Tất cả', m: 'x' }, { k: 'noi', t: 'Đã nối', m: 'g' }, { k: 'chua', t: 'Chưa nối', m: 'y' }, { k: 'loi', t: 'Zalo từ chối', m: 'r' }
];
/* v903 (anh Việt 17/12/2026: "đừng bắt copy rồi nhắn vào zalo"): Zalo chưa nối nhắn bot một chữ bất kỳ
   thì bot gửi lại link /nhan-tin-viec-qua-zalo?noi=<mã link>. Mở link là màn này hỏi "Nối Zalo này?"
   rồi nối cho người đang đăng nhập. Chỉ nhận đúng đường màn này và mã đúng dạng máy sinh. */
function zrNoiTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/nhan-tin-viec-qua-zalo') return '';
  var v = '';
  try { v = new URLSearchParams(String(tim || '')).get('noi') || ''; } catch (e) { return ''; }
  v = String(v).trim();
  return /^[A-Za-z0-9_-]{16,64}$/.test(v) ? v : '';
}
var ZR_NOI = '';
try { ZR_NOI = zrNoiTuDiaChi(location.search, location.pathname); } catch (eZrNoi) { ZR_NOI = ''; }
var zrLoiLink = '';
function zrBoNoiDiaChi() {
  try { if (/[?&]noi=/.test(location.search)) history.replaceState(history.state, '', location.pathname); } catch (e) { }
}
var ZR_NGAY = [{ k: '', t: 'Mọi lúc' }, { k: '1', t: 'Hôm nay' }, { k: '7', t: '7 ngày' }, { k: '30', t: '30 ngày' }];

function zrGan(than, bam) {
  than.onclick = bam;
  var vf = than.parentNode && than.parentNode.querySelector('.vf');
  if (vf) vf.onclick = bam;
}
function zrChipTt(k) {
  var x = ZR_TT.filter(function (y) { return y.k === k; })[0];
  return x ? dgChip(x.t, x.m) : '';
}
function zrDong(trai, chu, phai, attr) {
  return '<div ' + (attr || '') + ' style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:56px;padding:10px 0;border-top:1px solid #f2f4f7">' +
    trai + '<div style="flex:1;min-width:0;font-size:15px;line-height:1.45;color:var(--ui-ink,#101828)">' + chu + '</div>' + (phai || '') + '</div>';
}
function zrSo(n) {
  return '<span aria-hidden="true" style="flex:none;width:30px;height:30px;border-radius:50%;background:#16181d;color:#fff;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center">' + n + '</span>';
}
function zrPhu(s) { return '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px">' + s + '</div>'; }

/* THUẦN: dd/mm HH:MM từ "YYYY-MM-DD HH:MM". */
function zrLuc(s) {
  var m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})/.exec(String(s || ''));
  return m ? m[3] + '/' + m[2] + ' ' + m[4] + ':' + m[5] : '';
}

async function scrZaloRieng() {
  var td = 'Nhận tin việc qua Zalo', conMan = vgbManNay(scrZaloRieng);
  frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc cài đặt Zalo của bạn...</div></div>');
  var kq;
  try { kq = await api('vagabond.zalo_rieng.cua_toi', {}); }
  catch (e) {
    if (!conMan()) return;
    var k0 = frame(td, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div>' +
      '<button type="button" class="btn gh" data-zrthu="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Thử lại</button></div>');
    k0.onclick = function (ev) { if (ev.target.closest('[data-zrthu]')) go(scrZaloRieng, true); };
    return;
  }
  /* Người đã rời màn (lùi, Trang chủ) trước khi máy chủ trả lời thì không vẽ đè màn mới (#793). */
  if (!conMan()) return;
  zrKq = kq;
  /* v903: mở từ link bot gửi. Link dùng một lần nên bỏ khỏi địa chỉ ngay (tải lại không hỏi lần hai). */
  if (ZR_NOI && kq.san_sang && kq.bo_phan.length) {
    var noi = ZR_NOI, xl;
    ZR_NOI = ''; zrBoNoiDiaChi();
    try { xl = await api('vagabond.zalo_rieng.xem_link', { noi: noi }); }
    catch (e) { xl = { hop_le: 0, loi: errMsg(e) }; }
    if (!conMan()) return;
    if (xl.hop_le) { zrHoiNoi(noi, xl); return; }
    zrLoiLink = xl.loi || 'Link này đã dùng hoặc đã quá 30 phút. Nhắn bot một chữ bất kỳ để nhận link mới.';
  }
  if (!zrKq.da_noi && zrKq.san_sang && zrKq.bo_phan.length && !zrKq.ma) {
    try { var m = await api('vagabond.zalo_rieng.lay_ma', {}); zrKq.ma = m.ma; zrKq.link_bot = m.link_bot || zrKq.link_bot; }
    catch (e) { zrKq.loi_ma = errMsg(e); }
    if (!conMan()) return;
  }
  zrVe();
}

/* v903: hỏi lại trước khi nối Zalo mở từ link (link chuyển tiếp nhầm người thì người nhận thấy tên Zalo lạ). */
function zrHoiNoi(noi, xl) {
  var kq = zrKq || {}, td = 'Nhận tin việc qua Zalo', bp = (kq.bo_phan || []).join(', ');
  clearTimeout(zrHen);
  var tenZ = xl.ten_zalo ? '<b>' + h(xl.ten_zalo) + '</b>' : 'vừa nhắn bot';
  var html = '<div class="card" style="padding:16px 18px;color:#fff;background:linear-gradient(135deg,#2a2c6b 0%,#33508c 60%,#3c7fa8 100%)">' +
    '<div style="font-size:21px;font-weight:700">Nối Zalo này?</div><div style="font-size:14px;line-height:1.45;margin-top:4px;opacity:.92">Còn một bước. Bấm Nối Zalo này ở dưới.</div></div>' +
    '<div class="card" style="padding:4px 14px">' +
    zrDong('<span aria-hidden="true" style="font-size:22px">💬</span>', 'Zalo ' + tenZ + zrPhu('Zalo vừa nhắn bot của tiệm')).replace('border-top:1px solid #f2f4f7', 'border-top:0') +
    zrDong('<span aria-hidden="true" style="font-size:22px">👤</span>', 'Tài khoản <b>' + h(xl.ten_ban || '') + '</b>' + zrPhu('Bộ phận ' + h(bp) + ', máy gửi việc của bộ phận này')) +
    (kq.da_noi ? zrDong('<span aria-hidden="true" style="font-size:22px">🔁</span>', 'Bạn đang nhận ở một Zalo khác' + zrPhu('Nối Zalo này thì tin chuyển sang Zalo này')) : '') +
    '</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5;padding:4px 4px 16px">Không phải Zalo của bạn thì bấm <b>Không nối</b>. Link dùng một lần trong 30 phút.</div>';
  var ft = '<div style="display:flex;gap:8px"><button type="button" class="btn gh" data-zrkhongnoi="1" style="margin:0;flex:0 0 40%;min-height:48px">Không nối</button>' +
    '<button type="button" class="btn" data-zrnoilink="1" style="margin:0;flex:1;min-height:48px">Nối Zalo này</button></div>';
  var k = frame(td, html, { footer: ft });
  zrGan(k, async function (e) {
    var conMan = vgbManNay();
    if (e.target.closest('[data-zrkhongnoi]')) { go(scrZaloRieng, true); return; }
    if (!e.target.closest('[data-zrnoilink]')) return;
    busy(true);
    try {
      var r = await api('vagabond.zalo_rieng.noi_bang_link', { noi: noi });
      busy(false);
      if (!conMan()) return;
      zrKq = r; toast('Đã nối Zalo. Bot sẽ nhắn xác nhận.', 3000); zrVe();
    } catch (er) {
      busy(false);
      zrLoiLink = errMsg(er);
      if (conMan()) go(scrZaloRieng, true);
    }
  });
}

function zrVe() {
  var kq = zrKq || {}, td = 'Nhận tin việc qua Zalo';
  clearTimeout(zrHen);
  var hero = function (t, m) {
    return '<div class="card" style="padding:16px 18px;color:#fff;background:linear-gradient(135deg,#2a2c6b 0%,#33508c 60%,#3c7fa8 100%)">' +
      '<div style="font-size:21px;font-weight:700">' + t + '</div><div style="font-size:14px;line-height:1.45;margin-top:4px;opacity:.92">' + m + '</div></div>';
  };
  if (!kq.san_sang) {
    frame(td, hero('Chưa dùng được', 'Hệ thống đang cập nhật phần nhận tin Zalo riêng. Mở lại sau ít phút.'));
    return;
  }
  if (!kq.bo_phan.length) {
    frame(td, (kq.phong_ban ? hero('Bộ phận chưa có tin Zalo', 'Máy chỉ gửi qua Zalo việc của các bộ phận đã có loại tin.')
      : hero('Tài khoản chưa gắn bộ phận', 'Máy gửi việc theo bộ phận, nên cần biết bạn ở bộ phận nào.')) +
      '<div class="card" style="padding:14px;font-size:15px;line-height:1.55">' + (kq.phong_ban
        ? 'Bộ phận của bạn: <b>' + h(kq.phong_ban) + '</b>. Bộ phận này chưa có tin việc gửi qua Zalo, nên bạn chưa cần nối.'
        : 'Nhờ Kế toán hoặc quản lý mở <b>Nhân sự</b>, <b>Cài đặt nhân sự</b>, <b>Bộ phận và người phụ trách</b>, thêm bạn vào đúng bộ phận (Phòng ban), rồi mở lại màn này.') + '</div>');
    return;
  }
  var bp = kq.bo_phan.join(', ');
  var loai = '<div class="sec">' + (kq.da_noi ? 'Bạn đang nhận' : 'Bạn sẽ nhận') + '</div><div class="card" style="padding:0 14px">' +
    kq.loai.map(function (x, i) {
      var nut = kq.da_noi ? '<button type="button" role="switch" aria-checked="' + (x.nhan ? 'true' : 'false') + '" data-zrloai="' + i + '" style="flex:none;min-height:44px;min-width:72px;border-radius:999px;border:1.5px solid ' +
        (x.nhan ? '#047857;background:#ecfdf5;color:#047857' : '#e2e6ee;background:#fff;color:#475467') + ';font:inherit;font-size:13px;font-weight:700;padding:0 12px">' + (x.nhan ? 'Đang nhận' : 'Đã tắt') + '</button>' : '';
      return zrDong('', h(x.ten) + zrPhu(h(x.nhom)), nut).replace('border-top:1px solid #f2f4f7', i ? 'border-top:1px solid #f2f4f7' : 'border-top:0');
    }).join('') + '</div>';
  var chuong = '<div class="sec">Chuông app dự phòng</div><div class="card" style="padding:0 14px">' +
    zrDong('<span aria-hidden="true" style="font-size:20px">🔔</span>', 'Bật thông báo trên máy này' +
      zrPhu('Zalo không gửi được cho bạn thì máy rung báo bằng chuông app.'), '<span style="color:#98a2b3;font-size:20px">›</span>', 'role="button" tabindex="0" data-phim="1" data-zrchuong="1"').replace('border-top:1px solid #f2f4f7', 'border-top:0') +
    '</div>';
  var html, ft;
  if (kq.da_noi) {
    var loiHtml = kq.loi_cuoi ? '<div class="card" style="padding:12px 14px;border:1.5px solid #fecaca;background:#fef2f2;font-size:14px;line-height:1.5;color:#b3261e">' +
      '<b>Lần gửi gần nhất Zalo từ chối.</b> Có thể bạn đã chặn hoặc xoá chat với bot. Mở Zalo, bỏ chặn bot, rồi bấm Gửi thử cho tôi.</div>' : '';
    html = hero('Đã nối Zalo', 'Bộ phận ' + h(bp) + '. Nối lúc ' + h(zrLuc(kq.luc_noi)) + '.') + loiHtml + loai +
      '<div class="sec">Giờ im</div><div class="card" style="padding:0 14px">' +
      zrDong('<span aria-hidden="true" style="font-size:20px">🌙</span>', h(kq.gio_im[0]) + ' tới ' + h(kq.gio_im[1]) +
        zrPhu('Tin trong giờ im gộp lại gửi khi hết giờ im. Cảnh báo khẩn vẫn gửi ngay.'), dgChip('Đang bật', 'g')).replace('border-top:1px solid #f2f4f7', 'border-top:0') + '</div>' +
      chuong + '<div style="height:16px"></div>';
    ft = '<div style="display:flex;gap:8px"><button type="button" class="btn gh" data-zrngung="1" style="margin:0;flex:0 0 40%;min-height:48px">Ngừng nhận</button>' +
      '<button type="button" class="btn" data-zrthugui="1" style="margin:0;flex:1;min-height:48px">Gửi thử cho tôi</button></div>';
  } else {
    var ma = kq.ma ? '<div style="margin:4px 0 0;border:2px dashed #33508c;border-radius:16px;padding:10px;text-align:center;font-size:28px;font-weight:800;letter-spacing:.12em;color:#2a2c6b;background:#f3f6fc">VGB ' + h(kq.ma) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.45">Mã dùng được 30 phút, chỉ nối đúng tài khoản của bạn.</div>'
      : '<div style="font-size:14px;color:#b3261e;line-height:1.5">' + h(kq.loi_ma || 'Chưa lấy được mã.') + '</div>';
    var buoc1 = kq.link_bot ? 'Bấm <b>Mở Zalo</b> ở dưới' : /* v882: anh Việt thử 16/12, link zalo.me theo tên bot không mở được; đường chắc chắn là qua danh sách thành viên nhóm. */
      'Trong Zalo, mở một nhóm nội bộ có bot của tiệm, vào <b>Quản lý thành viên</b>, bấm vào bot (dòng ghi Tài khoản Bot), bấm nút <b>nhắn tin</b>';
    /* v903: lối chính là nhắn bot một chữ rồi bấm link bot gửi lại; mã 4 số là cách dự phòng. */
    var loiLink = zrLoiLink ? '<div class="card" style="padding:12px 14px;border:1.5px solid #fecaca;background:#fef2f2;font-size:14px;line-height:1.5;color:#b3261e">' +
      '<b>Chưa nối được.</b> ' + h(zrLoiLink) + '</div>' : '';
    zrLoiLink = '';
    html = hero('Nhận tin việc qua Zalo', 'Nối một lần. Máy tự gửi việc của bộ phận ' + h(bp) + ' vào Zalo riêng của bạn.') + loiLink +
      '<div class="sec">3 bước, không cần chép mã</div><div class="card" style="padding:0 14px">' +
      zrDong(zrSo(1), buoc1).replace('border-top:1px solid #f2f4f7', 'border-top:0') +
      zrDong(zrSo(2), 'Nhắn bot một chữ bất kỳ, ví dụ <b>Hi</b>. Bot gửi lại một link') +
      zrDong(zrSo(3), 'Bấm link đó, rồi bấm <b>Nối Zalo này</b>. Xong') + '</div>' +
      '<div class="sec">Hoặc gửi mã cho bot</div><div class="card" style="padding:12px 14px">' +
      '<div style="font-size:14px;color:var(--ui-text-2,#475467);line-height:1.5;margin-bottom:6px">Không bấm được link thì gõ mã này vào khung chat với bot rồi bấm <b>Gửi</b>. Bot trả lời "Đã nối" là xong.</div>' + ma + '</div>' +
      loai + chuong + '<div style="height:16px"></div>';
    ft = kq.link_bot ? '<div style="display:flex;gap:8px"><button type="button" class="btn gh" data-zrmalai="1" style="margin:0;flex:0 0 40%;min-height:48px">Lấy mã mới</button>' +
      '<a class="btn" data-zrmozalo="1" href="' + h(kq.link_bot) + '" target="_blank" rel="noopener" style="margin:0;flex:1;min-height:48px;display:flex;align-items:center;justify-content:center;background:#0068ff;text-decoration:none">Mở Zalo</a></div>'
      : '<button type="button" class="btn gh" data-zrmalai="1" style="margin:0;min-height:48px">Lấy mã mới</button>';
  }
  var k = frame(td, html, { footer: ft });
  zrGan(k, zrBam);
  if (!kq.da_noi && kq.ma) zrHen = setTimeout(zrXemDaNoi, 5000);
}

/* Chờ người gửi mã trong Zalo: đọc lại mỗi 5 giây khi màn còn mở, tối đa 30 phút (mã hết hạn). */
async function zrXemDaNoi() {
  if (!document.querySelector('[data-zrmalai]')) return;
  try {
    var kq = await api('vagabond.zalo_rieng.cua_toi', {});
    if (!document.querySelector('[data-zrmalai]')) return;
    if (kq.da_noi) { zrKq = kq; toast('Đã nối Zalo.', 3000); zrVe(); return; }
  } catch (e) { }
  zrHen = setTimeout(zrXemDaNoi, 5000);
}

async function zrBam(e) {
  var t, conMan = vgbManNay();
  if (e.target.closest('[data-zrchuong]')) { go(scrThongBao); return; }
  if (e.target.closest('[data-zrmalai]')) {
    busy(true);
    try { zrKq.ma = ''; var m = await api('vagabond.zalo_rieng.lay_ma', {}); zrKq.ma = m.ma; zrKq.link_bot = m.link_bot || zrKq.link_bot; }
    catch (er) { zrKq.loi_ma = errMsg(er); }
    busy(false); if (conMan()) zrVe(); return;
  }
  if ((t = e.target.closest('[data-zrloai]'))) {
    var x = zrKq.loai[+t.getAttribute('data-zrloai')]; if (!x) return;
    x.nhan = x.nhan ? 0 : 1;
    var tat = zrKq.loai.filter(function (y) { return !y.nhan; }).map(function (y) { return y.ma; }).join(', ');
    try { await api('vagabond.zalo_rieng.luu', { tat_ma: tat }); toast(x.nhan ? 'Đã bật lại: ' + x.ten : 'Đã tắt: ' + x.ten, 2500); }
    catch (er) { x.nhan = x.nhan ? 0 : 1; baoTin(h(errMsg(er)), 'Chưa lưu được'); }
    if (conMan()) zrVe(); return;
  }
  if (e.target.closest('[data-zrthugui]')) {
    busy(true);
    try {
      var r = await api('vagabond.zalo_rieng.gui_thu', {}); busy(false);
      baoTin(r.ok ? 'Mở Zalo xem tin thử từ bot.' : h(r.loi || 'Zalo chưa nhận.'), r.ok ? 'Đã gửi tin thử' : 'Chưa gửi được');
      if (!r.ok) go(scrZaloRieng, true);
    } catch (er) { busy(false); baoTin(h(errMsg(er)), 'Chưa gửi được'); }
    return;
  }
  if (e.target.closest('[data-zrngung]')) {
    var ok = await confirmSheet('Ngừng nhận tin Zalo?', 'Bot không gửi việc cho bạn nữa. Việc vẫn hiện trong app và chuông app. Muốn nhận lại thì nhắn bot để nối lại.', 'Ngừng nhận', true);
    if (!ok) return;
    busy(true);
    try { await api('vagabond.zalo_rieng.ngung', {}); busy(false); toast('Đã ngừng nhận tin Zalo.', 3000); go(scrZaloRieng, true); }
    catch (er) { busy(false); baoTin(h(errMsg(er)), 'Chưa ngừng được'); }
  }
}

/* ---------- Màn quản lý: Ai đã nhận tin Zalo ---------- */

function coQuyenZrDs() {
  return hasRole('System Manager') || hasRole('Giám đốc') || hasRole('AP Giám đốc') || hasRole('Quản lý cửa hàng') || hasRole('Quản lý người dùng');
}

/* THUẦN: số ngày từ "YYYY-MM-DD..." tới hôm nay (hn "YYYY-MM-DD"); null nếu thiếu. */
function zrCachNgay(s, hn) {
  var a = /^(\d{4}-\d{2}-\d{2})/.exec(String(s || '')), b = /^(\d{4}-\d{2}-\d{2})/.exec(String(hn || ''));
  if (!a || !b) return null;
  return Math.round((Date.parse(b[1] + 'T00:00:00Z') - Date.parse(a[1] + 'T00:00:00Z')) / 86400000);
}
/* THUẦN: lọc danh sách. bo: bỏ một hàng khi đếm số trên chip của chính hàng đó. */
function zrLoc(rows, loc, hn, bo) {
  loc = loc || {};
  return (rows || []).filter(function (r) {
    if (loc.tim && !vgbKhop([r.ten, r.phong_ban], loc.tim)) return false;
    if (bo !== 'tt' && !locKhop(loc.tt, r.tt)) return false;
    if (bo !== 'bp' && !locQua(loc.bp, function (k) { return (r.bo_phan || []).indexOf(k) >= 0; })) return false;
    if (bo !== 'ngay' && loc.ngay) {
      var c = zrCachNgay(r.luc_noi, hn);
      if (c == null || c >= +loc.ngay || c < 0) return false;
    }
    return true;
  });
}
/* THUẦN: số trên chip từng hàng. */
function zrDem(rows, loc, hn) {
  var dT = zrLoc(rows, loc, hn, 'tt'), dB = zrLoc(rows, loc, hn, 'bp'), dN = zrLoc(rows, loc, hn, 'ngay');
  var tt = {}, bp = { '': dB.length }, ngay = {};
  ZR_TT.forEach(function (x) { tt[x.k] = x.k ? dT.filter(function (r) { return r.tt === x.k; }).length : dT.length; });
  dB.forEach(function (r) { (r.bo_phan || []).forEach(function (b) { bp[b] = (bp[b] || 0) + 1; }); });
  ZR_NGAY.forEach(function (x) { ngay[x.k] = zrLoc(dN, { ngay: x.k }, hn).length; });
  return { tt: tt, bp: bp, ngay: ngay };
}

async function scrZaloRiengDs() {
  var td = 'Ai đã nhận tin Zalo', conMan = vgbManNay(scrZaloRiengDs);
  if (!coQuyenZrDs()) { frame(td, '<div class="emp"><div class="e1">🔒</div><div>Màn này chỉ mở cho quản lý và quản trị hệ thống.</div></div>'); return; }
  frame(td, '<div class="emp"><div class="e1">⏳</div><div>Đang đọc danh sách nhân viên...</div></div>');
  var ds;
  try { ds = await api('vagabond.zalo_rieng.danh_sach', {}); }
  catch (e) {
    if (!conMan()) return;
    var k0 = frame(td, '<div class="emp"><div class="e1">⚠️</div><div>' + h(errMsg(e)) + '</div>' +
      '<button type="button" class="btn gh" data-zrthu="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Thử lại</button></div>');
    k0.onclick = function (ev) { if (ev.target.closest('[data-zrthu]')) go(scrZaloRiengDs, true); };
    return;
  }
  if (!conMan()) return;
  zrDs = ds;
  zrMang = null; zrMangLoi = '';
  try { zrMang = await api('vagabond.nguoi_giu.danh_sach_mang', {}); }
  catch (e2) { zrMangLoi = errMsg(e2); }
  if (!conMan()) return;
  zrDsVe();
}

/* THUẦN: khối "Người giữ việc theo mảng". m: {ds:[{mang, bo_phan, ten, giai_thich, nguoi:[{user, ten}]}], sua}. */
function zrMangHtml(m, loi) {
  if (loi) return '<div class="sec" style="font-size:13px">Người giữ việc theo mảng</div><div class="card"><div class="emp" style="padding:16px"><div class="e1">⚠️</div><div>' + h(loi) + '</div>' +
    '<button type="button" class="btn gh" data-zrthu="1" style="margin:12px auto 0;width:auto;padding:0 16px;min-height:44px">Thử lại</button></div></div>';
  if (!m) return '<div class="sec" style="font-size:13px">Người giữ việc theo mảng</div><div class="card"><div class="emp" style="padding:16px"><div class="e1">⏳</div><div>Đang đọc người giữ việc...</div></div></div>';
  var ds = m.ds || [];
  if (!ds.length) return '<div class="sec" style="font-size:13px">Người giữ việc theo mảng</div><div class="card"><div class="emp" style="padding:16px"><div class="e1">📭</div><div>Chưa có mảng việc nào.</div></div></div>';
  return '<div class="sec" style="font-size:13px">Người giữ việc theo mảng</div>' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px;line-height:1.5">Hồ sơ mới chưa ai nhận thì máy gửi Zalo riêng cho người giữ mảng. Chưa chọn ai thì gửi cả phòng như trước. Người đã đụng hồ sơ (người lập, người đã kiểm) vẫn nhận đúng phần của mình.</div>' +
    '<div class="card" style="padding:0 12px">' + ds.map(function (x, i) {
      var co = (x.nguoi || []).length;
      var ten = co ? x.nguoi.map(function (n) { return h(n.ten); }).join(', ') : 'Chưa chọn: gửi cả phòng ' + h(x.phong || String(x.bo_phan || '').split(',')[0]);
      var nut = m.sua ? '<div style="display:flex;flex-direction:row;gap:8px;margin-top:8px;flex-wrap:wrap">' +
        '<button type="button" class="btn" data-zrmang="' + h(x.mang) + '" style="margin:0;width:auto;padding:0 16px;min-height:44px;font-size:14px">' + (co ? 'Đổi người' : 'Chọn người') + '</button>' +
        (co ? '<button type="button" class="btn gh" data-zrmangbo="' + h(x.mang) + '" style="margin:0;width:auto;padding:0 16px;min-height:44px;font-size:14px">Gửi cả phòng</button>' : '') + '</div>' : '';
      return '<div style="padding:12px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<div style="display:flex;flex-direction:row;align-items:center;gap:8px"><div style="flex:1;min-width:0;font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(x.ten) + '</div>' +
        '<span style="flex:none;font-size:13px;font-weight:700;padding:4px 10px;border-radius:999px;' + (co ? 'background:#dcfae6;color:#067647">Đã chọn ' + co : 'background:#fef0c7;color:#93370d">Cả phòng') + '</span></div>' +
        '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;line-height:1.45">' + h(x.giai_thich) + '</div>' +
        '<div style="font-size:14px;color:var(--ui-ink,#101828);margin-top:6px;overflow-wrap:anywhere">' + ten + '</div>' + nut + '</div>';
    }).join('') + '</div>';
}

async function zrMangChon(ma) {
  var x = ((zrMang || {}).ds || []).filter(function (y) { return y.mang === ma; })[0];
  if (!x) return;
  var dang = (x.nguoi || []).map(function (n) { return n.user; });
  /* Chọn trong mọi tài khoản đang bật (danh sách màn này), người cùng bộ phận của mảng xếp trước. */
  var nguoi = ((zrDs || {}).ds || []).slice().sort(function (a, b) {
    var ca = (a.bo_phan || []).indexOf(x.bo_phan) >= 0 ? 0 : 1, cb = (b.bo_phan || []).indexOf(x.bo_phan) >= 0 ? 0 : 1;
    return ca - cb || String(a.ten).localeCompare(String(b.ten), 'vi');
  });
  var lc = nguoi.map(function (n) {
    return { k: n.user, nhan: n.ten, mo_ta: (n.phong_ban || 'Chưa gắn bộ phận') + (n.tt === 'noi' ? ' · đã nối Zalo' : ' · chưa nối Zalo, nhận chuông app') };
  });
  var chon = await hoiChonNhieu('Người giữ: ' + x.ten, h(x.giai_thich) + ' Chọn một hoặc vài người.', lc, dang, 'Lưu người giữ');
  if (!chon) return;
  await zrMangLuu(ma, chon);
}

async function zrMangLuu(ma, ds) {
  var conMan = vgbManNay();
  busy(true);
  try { var r = await api('vagabond.nguoi_giu.luu_mang', { mang: ma, nguoi: JSON.stringify(ds) }); busy(false); zrMang = r; toast(ds.length ? 'Đã lưu người giữ việc.' : 'Đã chuyển về gửi cả phòng.', 2500); if (conMan()) zrDsVe(); }
  catch (er) { busy(false); baoTin(h(errMsg(er)), 'Chưa lưu được'); }
}

function zrDsVe() {
  var kq = zrDs || { ds: [] }, rows = kq.ds || [], loc = zrLocS, hn = kq.hom_nay || '';
  var dem = zrDem(rows, loc, hn), ds = zrLoc(rows, loc, hn);
  var chip = function (attr, chu, so, dang, mau) { return posChipNut(attr, chu + ' ' + money(so || 0), dang, false, mau || '#0d9488').replace('style="', 'style="min-height:44px;'); };
  var hang = function (nd) { return '<div class="cuon-ngang" style="display:flex;flex-direction:row;flex-wrap:nowrap;gap:7px;overflow-x:auto;padding:2px 0">' + nd + '</div>'; };
  var nhan = function (c) { return '<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:0 0 -3px">' + c + '</div>'; };
  var bpDs = Object.keys(dem.bp).filter(function (b) { return b; }).sort(function (a, b) { return a.localeCompare(b, 'vi'); });
  var hTt = ZR_TT.map(function (x) { return chip('data-zrtt="' + x.k + '"', x.t, dem.tt[x.k], (loc.tt || '') === x.k, x.m === 'r' ? '#b42318' : '#0d9488'); }).join('');
  var hBp = [chip('data-zrbp=""', 'Mọi bộ phận', dem.bp[''], !loc.bp, '#4338ca')].concat(bpDs.map(function (b) {
    /* Chip tối đa khoảng 16 ký tự (E2): bỏ phần sau dấu phẩy ("Bán hàng, cửa hàng" thành "Bán hàng"). */
    return chip('data-zrbp="' + h(b) + '"', h(b.split(',')[0]), dem.bp[b], loc.bp === b, '#4338ca');
  })).join('');
  var hNg = ZR_NGAY.map(function (x) { return chip('data-zrngay="' + x.k + '"', x.t, dem.ngay[x.k], (loc.ngay || '') === x.k, '#075985'); }).join('');
  var chua = rows.filter(function (r) { return r.tt === 'chua' && (r.bo_phan || []).length; }).length;
  var tim = '<div style="margin:0 12px 8px"><input class="nt" id="zr_tim" type="search" style="height:46px" placeholder="Tìm theo tên, phòng ban" value="' + h(loc.tim || '') + '" aria-label="Tìm nhân viên"></div>';
  var loc3 = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + locGon([
      { ten: 'Trạng thái', tap: loc.tt || '', html: hang(hTt) },
      { ten: 'Bộ phận', tap: loc.bp || '', html: hang(hBp) },
      { ten: 'Nối trong', ngay: 1, html: hang(hNg) }]) + '</div>';
  var dong;
  if (!rows.length) dong = '<div class="emp"><div class="e1">👥</div><div>Chưa có tài khoản nhân viên nào đang bật.</div></div>';
  else if (!ds.length) dong = '<div class="emp"><div class="e1">🔎</div><div>Không có ai khớp bộ lọc.</div><button type="button" class="btn gh" data-zrbo="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Bỏ lọc</button></div>';
  else dong = '<div class="card" style="padding:0 12px">' + ds.map(function (r, i) {
    var phu = [r.phong_ban || 'Chưa gắn bộ phận', r.tt === 'noi' || r.tt === 'loi' ? 'nối ' + zrLuc(r.luc_noi) : ''].filter(Boolean).join(' · ');
    return '<div style="display:flex;flex-direction:row;align-items:center;gap:12px;min-height:64px;padding:10px 0;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
      '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#e0e7ff;color:#3730a3;font-weight:700;font-size:15px">' + h(tdChuCai(r.ten)) + '</span>' +
      '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828);overflow-wrap:anywhere">' + h(r.ten) + '</div>' +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;overflow-wrap:anywhere">' + h(phu) + '</div></div>' + zrChipTt(r.tt) + '</div>';
  }).join('') + '</div>';
  var link = kq.sua_link ? '<div class="sec">Đường mở chat với bot</div><div class="card" style="padding:12px 14px">' +
    '<div style="font-size:13px;color:var(--ui-text-2,#475467);line-height:1.5;margin-bottom:8px">Dán một lần cho cả tiệm: đường chia sẻ của bot (https://zalo.me/...) lấy ở trang quản lý bot Zalo. Có đường này thì nút Mở Zalo của nhân viên mở thẳng chat với bot.</div>' +
    '<input class="nt" id="zr_link" style="height:46px" placeholder="https://zalo.me/..." value="' + h(kq.link_bot || '') + '" aria-label="Đường mở chat với bot">' +
    '<button type="button" class="btn gh" data-zrlink="1" style="margin:8px 0 0;min-height:44px">Lưu đường mở bot</button></div>' : '';
  var html = '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin:0 16px 8px;line-height:1.5">Mỗi người nối Zalo một lần ở Cài đặt > Nhận tin việc qua Zalo, máy gửi riêng việc của bộ phận người đó. ' +
    'Không cần tạo bot hay thêm bot vào nhóm. Người chưa nối vẫn thấy việc trong app.</div>' + tim + loc3 + dong + zrMangHtml(zrMang, zrMangLoi) + link + '<div style="height:16px"></div>';
  var k = frame('Ai đã nhận tin Zalo', html, chua ? { footer: '<button type="button" class="btn" data-zrnhac="1" style="margin:0;min-height:48px">Nhắc ' + chua + ' người chưa nối</button>' } : null);
  var o = k.querySelector('#zr_tim');
  if (o) o.oninput = function () {
    zrLocS.tim = o.value; zrDsVe();
  };
  zrGan(k, zrDsBam);
}

async function zrDsBam(e) {
  var t, conMan = vgbManNay();
  if ((t = e.target.closest('[data-zrtt]'))) { zrLocS.tt = t.getAttribute('data-zrtt'); zrDsVe(); return; }
  if ((t = e.target.closest('[data-zrbp]'))) { zrLocS.bp = t.getAttribute('data-zrbp'); zrDsVe(); return; }
  if ((t = e.target.closest('[data-zrngay]'))) { zrLocS.ngay = t.getAttribute('data-zrngay'); zrDsVe(); return; }
  if (e.target.closest('[data-zrbo]')) { zrLocS = { tt: '', bp: '', ngay: '', tim: '' }; zrDsVe(); return; }
  if (e.target.closest('[data-zrthu]')) { go(scrZaloRiengDs, true); return; }
  if ((t = e.target.closest('[data-zrmang]'))) { await zrMangChon(t.getAttribute('data-zrmang')); return; }
  if ((t = e.target.closest('[data-zrmangbo]'))) {
    var ma = t.getAttribute('data-zrmangbo');
    var ok = await confirmSheet('Gửi cả phòng?', 'Bỏ người giữ mảng này. Hồ sơ mới chưa ai nhận sẽ gửi Zalo cho mọi người trong phòng như trước.', 'Gửi cả phòng');
    if (ok) await zrMangLuu(ma, []);
    return;
  }
  if (e.target.closest('[data-zrlink]')) {
    var v = (document.getElementById('zr_link') || {}).value || '';
    busy(true);
    try { var r = await api('vagabond.zalo_rieng.luu_link', { link: v }); busy(false); zrDs.link_bot = r.link_bot; toast('Đã lưu đường mở bot.', 2500); if (conMan()) zrDsVe(); }
    catch (er) { busy(false); baoTin(h(errMsg(er)), 'Chưa lưu được'); }
    return;
  }
  if (e.target.closest('[data-zrnhac]')) {
    var ok = await confirmSheet('Nhắc người chưa nối?', 'Máy bắn thông báo trong app cho người chưa nối Zalo, bấm vào mở thẳng màn Nhận tin việc qua Zalo. Ai chưa bật thông báo trên máy thì không nhận được nhắc này.', 'Nhắc');
    if (!ok) return;
    busy(true);
    try { var n = await api('vagabond.zalo_rieng.nhac_chua_noi', {}); busy(false); baoTin('Đã nhắc tới ' + (n.gui || 0) + ' máy.', 'Đã nhắc'); }
    catch (er) { busy(false); baoTin(h(errMsg(er)), 'Chưa nhắc được'); }
  }
}
