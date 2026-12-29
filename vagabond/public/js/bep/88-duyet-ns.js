/* ==================== v703 Duyệt yêu cầu nhân sự (bản vẽ 2, màn 5) ====================

Mọi yêu cầu chờ duyệt ở một danh sách: ba hàng chip (trạng thái có đếm, loại, khoảng ngày),
thẻ đủ thông tin để quyết ngay (phép còn, số lần trong tháng, lý do, cảnh báo ca thiếu người).
Từ chối bắt ghi lý do. Quản lý chỉ thấy bộ phận, điểm mình phụ trách; Kế toán, giám đốc thấy
mọi nơi (máy chủ lọc ở yeu_cau_ns.ds_duyet). Không có ô gõ ngoài hộp lý do nên không cần nháp. */

var dyS = { tt: 'cho', nhom: '', khoang: 'tuan' };
var dyKq = null;
var DY_NHOM = [['', 'Tất cả'], ['nghi', 'Nghỉ'], ['muon_som', 'Đi muộn, về sớm'], ['doi_ca', 'Đổi ca, làm thay'], ['cham_cong', 'Chấm công'], ['thiet_bi', 'Thiết bị, khuôn mặt']];

/* THUẦN: lọc thẻ duyệt theo chip. */
function dyLoc(dong, s, homNay, bo) {
  var tuan = ccDauTuan(homNay);
  return (dong || []).filter(function (r) {
    if (bo !== 'tt') {
      if (s.tt === 'cho' && !/^Chờ/.test(r.tt)) return false;
      if (s.tt === 'da_duyet' && r.tt !== 'Đã duyệt') return false;
      if (s.tt === 'tu_choi' && r.tt !== 'Từ chối') return false;
    }
    if (bo !== 'nhom' && s.nhom && r.nhom !== s.nhom) return false;
    if (bo !== 'khoang' && s.khoang) {
      if (s.khoang === 'hom_nay' && r.ngay !== homNay) return false;
      if (s.khoang === 'tuan' && (r.ngay < tuan || r.ngay > ccCong(tuan, 6))) return false;
      if (s.khoang === 'thang' && String(r.ngay).slice(0, 7) !== String(homNay).slice(0, 7)) return false;
    }
    return true;
  });
}

async function scrNsDuyet() {
  if (qvChan('NSDY', 'Cấp quản lý duyệt đơn')) return;
  frame('Cấp quản lý duyệt đơn', ccCho('Đang đọc yêu cầu...'));
  try { dyKq = await api('vagabond.yeu_cau_ns.ds_duyet', {}); }
  catch (e) { var k0 = frame('Cấp quản lý duyệt đơn', ccLoi(errMsg(e), 'data-dythu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-dythu]')) go(scrNsDuyet, true); }; return; }
  dyVe();
}

/* THUẦN: v978 bằng chứng của lượt chấm (đúng Wifi tiệm, vị trí, điện thoại, ảnh) để quyết ngay trên thẻ,
   và câu hệ thống tự duyệt vì sao ở đơn Đã duyệt. */
function dyBangChung(r) {
  var chip = (r.bang_chung || []).map(function (x) { return ccChip(x.chu, x.mau); }).join('');
  var cau = r.tu_duyet || r.goi_y || '';
  return (chip ? '<div data-dybc="1" style="display:flex;flex-direction:row;flex-wrap:wrap;gap:6px;margin-top:8px">' + chip + '</div>' : '') +
    (cau ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px;line-height:1.5">' + h(cau) + '</div>' : '');
}

function dyVe() {
  var kq = dyKq || { dong: [] }, s = dyS, hn = kq.hom_nay, dong = kq.dong || [];
  var dT = dyLoc(dong, s, hn, 'tt'), dN = dyLoc(dong, s, hn, 'nhom'), dK = dyLoc(dong, s, hn, 'khoang');
  var hT = [['cho', 'Chờ duyệt'], ['da_duyet', 'Đã duyệt'], ['tu_choi', 'Từ chối']].map(function (x) {
    return ccNutChip('data-dytt="' + x[0] + '"', x[1], dyLoc(dT, { tt: x[0] }, hn).length, s.tt === x[0], x[0] === 'tu_choi' ? '#b42318' : '#0d9488');
  }).join('');
  var hN = DY_NHOM.map(function (x) { return ccNutChip('data-dynhom="' + x[0] + '"', x[1], dyLoc(dN, { nhom: x[0] }, hn).length, s.nhom === x[0], '#4338ca'); }).join('');
  var hK = [['hom_nay', 'Hôm nay'], ['tuan', 'Tuần này'], ['thang', 'Tháng này'], ['', 'Mọi lúc']].map(function (x) {
    return ccNutChip('data-dykh="' + x[0] + '"', x[1], dyLoc(dK, { khoang: x[0] }, hn).length, s.khoang === x[0], '#075985');
  }).join('');
  var loc = '<div class="card" style="padding:12px;display:flex;flex-direction:column;gap:9px">' + locGon([
      { ten: 'Trạng thái', html: ccHang(hT) },
      { ten: 'Loại yêu cầu', html: ccHang(hN) },
      { ten: 'Khoảng ngày', ngay: 1, html: ccHang(hK) }]) + '</div>';
  var ds = dyLoc(dong, s, hn);
  var than = !dong.length ? '<div class="emp"><div class="e1">✅</div><div>Chưa có yêu cầu nào trong phạm vi bạn phụ trách.</div></div>' :
    (!ds.length ? '<div class="emp"><div class="e1">🔎</div><div>Không có yêu cầu nào khớp bộ lọc.</div><button type="button" class="btn gh" data-dybo="1" style="margin:16px auto 0;width:auto;padding:0 16px;min-height:44px">Bỏ lọc</button></div>' :
      ds.map(function (r) {
        var nut = +r.duyet ? '<div style="display:flex;flex-direction:row;gap:8px;margin-top:10px">' +
          '<button type="button" class="btn gh" data-dytc="' + h(r.ma) + '" style="flex:1;min-height:48px;color:#b42318">Từ chối</button>' +
          '<button type="button" class="btn" data-dyok="' + h(r.ma) + '" style="flex:1;min-height:48px">Duyệt</button></div>' :
          /* v876: đơn của chính mình không có nút Duyệt, nói rõ để khỏi tưởng màn lỗi. */
          (+r.cua_minh ? '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:8px">Yêu cầu của chính bạn: người phụ trách khác hoặc Kế toán duyệt.</div>' : '');
        return '<div class="card" style="padding:14px 16px"><div style="display:flex;flex-direction:row;gap:12px;align-items:flex-start">' +
          '<span aria-hidden="true" style="flex:none;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#e0f2fe;color:#075985;font-weight:700">' + h(tdChuCai(r.ho_ten)) + '</span>' +
          '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700;color:var(--ui-ink,#101828)">' + h(r.ho_ten) + '</div>' +
          '<div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h([r.bo_phan, r.diem].filter(Boolean).join(' · ')) + '</div></div>' + ccChip(r.tt, r.mau) + '</div>' +
          '<div style="font-size:15px;font-weight:700;margin-top:10px">' + h(r.ten_loai + ' · ' + r.ten_ngay) + '</div>' +
          '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:2px;line-height:1.5">' + h([r.tom_tat, r.phu, r.ly_do ? 'Lý do: ' + r.ly_do : ''].filter(Boolean).join(' · ')) + '</div>' +
          dyBangChung(r) +
          (r.canh_bao ? '<div style="font-size:13px;color:#b42318;margin-top:4px">' + h(r.canh_bao) + '</div>' : '') +
          (r.ly_do_tu_choi ? '<div style="font-size:13px;color:#b42318;margin-top:4px">' + h('Từ chối: ' + r.ly_do_tu_choi) + '</div>' : '') +
          (+r.co_anh ? '<button type="button" class="btn gh" data-dyanh="' + h(r.luot_cham) + '" style="margin-top:8px;min-height:44px">Xem ảnh lượt chấm</button>' : '') + nut + '</div>';
      }).join(''));
  /* v712: ở chip Đã duyệt có nút xuất Excel các đơn đã duyệt, theo khoảng ngày đang chọn. */
  var xuat = s.tt === 'da_duyet' ? nsNutXuat('data-dyxuat="1"', 'Xuất Excel đơn đã duyệt') : '';
  var k = frame('Cấp quản lý duyệt đơn', loc + xuat + than + '<div style="height:20px"></div>');
  k.onclick = dyBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = dyBam;
}

var dyDang = 0;
async function dyBam(e) {
  var t;
  if ((t = e.target.closest('[data-dytt]'))) { dyS.tt = t.getAttribute('data-dytt'); dyVe(); return; }
  if ((t = e.target.closest('[data-dynhom]'))) { dyS.nhom = t.getAttribute('data-dynhom'); dyVe(); return; }
  if ((t = e.target.closest('[data-dykh]'))) { dyS.khoang = t.getAttribute('data-dykh'); dyVe(); return; }
  /* Tệp gồm đúng các đơn đang hiện ở chip Đã duyệt (cùng hàm lọc dyLoc với danh sách). */
  if (e.target.closest('[data-dyxuat]')) {
    nsXuat('don_da_duyet', { chi: dyLoc((dyKq || {}).dong || [], dyS, (dyKq || {}).hom_nay).map(function (r) { return r.ma; }) });
    return;
  }
  if (e.target.closest('[data-dybo]')) { dyS = { tt: 'cho', nhom: '', khoang: '' }; dyVe(); return; }
  if ((t = e.target.closest('[data-dyanh]'))) {
    try {
      var a = await api('vagabond.cham_cong.xem_anh_nsdy', { luot: t.getAttribute('data-dyanh') });
      var hk = hopKhung('Ảnh lượt chấm', '<img src="' + a.anh + '" alt="Ảnh lượt chấm" style="width:100%;border-radius:12px">',
        '<button class="btn gh" data-hcx style="flex:1;margin:0;min-height:48px">Đóng</button>');
      hk.box.onclick = function (ev) { if (ev.target.closest('[data-hcx]') || ev.target.closest('.x')) hk.dong(); };
      hk.ov.onclick = function (ev) { if (ev.target === hk.ov) hk.dong(); };
    } catch (er) { toast(errMsg(er), 4000); }
    return;
  }
  var viec = '', ma = '', ly = '';
  if ((t = e.target.closest('[data-dyok]'))) { viec = 'duyet'; ma = t.getAttribute('data-dyok'); }
  if ((t = e.target.closest('[data-dytc]'))) {
    ma = t.getAttribute('data-dytc');
    ly = await hoiChu('Từ chối yêu cầu', 'Lý do từ chối (nhân viên xem được)', '', {});
    if (ly == null) return;
    if (!String(ly).trim()) { toast('Ghi lý do từ chối.', 3000); return; }
    viec = 'tu_choi';
  }
  if (!viec || dyDang) return;
  dyDang = 1;
  try {
    var r = await api('vagabond.yeu_cau_ns.xu_ly', { ma: ma, viec: viec, ly_do: ly });
    toast(+r.da_xu_ly ? 'Yêu cầu đã được người khác xử lý: ' + r.tt + '.' : (viec === 'duyet' ? (r.tt === 'Đã duyệt' ? 'Đã duyệt.' : (r.loai === 'tang_ca' ? 'Tháng này đã quá 20 giờ tăng ca, chuyển Kế toán duyệt.' : 'Đã duyệt cấp 1, chờ Kế toán hoặc giám đốc.')) : 'Đã từ chối.'), 3500);
    go(scrNsDuyet, true);
  } catch (er) { toast(errMsg(er), 5000); }
  finally { dyDang = 0; }
}
