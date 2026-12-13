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

/* Gắn nút và đeo số. Hỏi máy chủ tối đa một lần mỗi phút; hỏng thì im lặng. */
async function vgbGanChuong() {
  var nut = document.getElementById('vgbChuong');
  if (!nut) return;
  nut.onclick = function () { vgbGo('CHUONG'); };
  if (CH_SO.kq && Date.now() - CH_SO.luc < 60000) { chVeSo(CH_SO.kq); return; }
  try {
    var kq = await api('vagabond.chuong.dem', {});
    CH_SO = { luc: Date.now(), kq: kq };
    chVeSo(kq);
  } catch (e) { }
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
  } catch (e) { }
}

/* ==================== v802 Việc được nhắc ====================
   Anh Việt 13/12/2026, mục 2 "Nhắc việc đã giao": tin Zalo VIỆC CẦN LÀM có một link mở đúng chỗ làm.
   Một việc thì mở thẳng bước cần làm; nhiều việc thì mở đúng tập việc trong tin:
   /viec-duoc-nhac?loai=cv|dc&ds=MA1,MA2. Máy chủ (nhac_viec.tap) lọc theo quyền người mở và đọc
   trạng thái HIỆN TẠI; mở màn chỉ xem, không tạo, không duyệt, không đánh dấu xong. */
var VDN = { loai: '', ds: '', tt: '', nhom: '', tim: '' }, vdnKq = null;
/* THUẦN: đọc loai, ds từ địa chỉ; chỉ nhận đúng đường của màn này, mã gồm chữ, số, gạch nối. */
function vdnTuDiaChi(tim, duong) {
  if (String(duong || '').replace(/\/+$/, '') !== '/viec-duoc-nhac') return null;
  var q;
  try { q = new URLSearchParams(String(tim || '')); } catch (e) { return null; }
  var loai = (q.get('loai') || '').trim();
  if (loai !== 'cv' && loai !== 'dc') return null;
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
    if (s.tt && r.chu !== s.tt) return false;
    if (s.nhom && r.nhom !== s.nhom) return false;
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
  var c2 = ccNutChip('data-vdnnhom=""', kq.loai === 'dc' ? 'Mọi kho' : 'Mọi điểm', null, !VDN.nhom, '#4338ca') + vdnDem(dong, 'nhom').map(function (x) {
    return ccNutChip('data-vdnnhom="' + h(x.t) + '"', x.t, x.so, VDN.nhom === x.t, '#4338ca');
  }).join('');
  var c3 = ccNutChip('data-vdntap="1"', 'Trong tin nhắc', +kq.tong || 0, true, '#075985') + (mr.khoa ? ccNutChip('data-vdnrong="1"', mr.chu, null, false, '#075985') : '');
  var dau = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' +
    '<div style="font-size:14px;color:var(--ui-ink,#101828);line-height:1.5">' + h(kq.ten || '') + '. Trạng thái đọc lúc mở màn, bấm một dòng để mở đúng chỗ làm.</div>' +
    (dong.length > 4 ? '<input class="nt" id="vdnTim" type="search" placeholder="Tìm tên việc, người, phiếu" value="' + h(VDN.tim) + '" style="height:46px;text-align:left;font-size:15px;font-weight:400;padding:0 14px">' : '') +
    /* Không xem được việc nào: hai hàng lọc không có gì để lọc, chỉ giữ hàng Phạm vi để mở màn của mình. */
    (dong.length ? ccNhanHang('Trạng thái') + ccHang(c1) + ccNhanHang(kq.loai === 'dc' ? 'Kho nhận' : 'Điểm làm') + ccHang(c2) : '') + ccNhanHang('Phạm vi') + ccHang(c3) +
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
