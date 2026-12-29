/* ==================== v706 Quyền nhân sự (anh Việt 01/12/2026) ====================

"Làm thêm nút cài đặt quyền nhân sự để gán cho ai là người được truy cập nút duyệt và các nút
khác." Kế toán và giám đốc gán cho từng tài khoản: Duyệt yêu cầu, Xếp lịch, Bảng chấm công,
Nhân viên, kèm phạm vi (toàn tiệm hoặc vài bộ phận). Lưu trong Cài đặt chấm công (khoá quyen),
máy chủ áp ở cham_cong.quan_ly_cua theo đúng nút và thu_viec.nhan_vien. Kế toán, giám đốc, Phòng
Nhân sự luôn có mọi nút; người phụ trách bộ phận, quầy vẫn có Duyệt, Xếp lịch, Bảng chấm công
của nơi mình như trước. */

var qnsKq = null, qnsNguoi = null, qnsS = null, qnsTim = '';

/* Ô tìm nhanh (Codex #640, mục 2b.5): gõ là lọc tại chỗ, không dựng lại màn nên không mất chữ đang gõ.
   Tìm bằng vgbKhop (luật tìm chung), không dấu, theo tên, email, tên nút và bộ phận. */
function qnsLoc(k) {
  var con = 0;
  Array.prototype.forEach.call(k.querySelectorAll('[data-qnsmo]'), function (n) {
    var on = vgbKhop(n.getAttribute('data-qnschu') || '', qnsTim);
    n.style.display = on ? 'flex' : 'none';
    if (on) con++;
  });
  var r = k.querySelector('[data-qnsrong]');
  if (r) r.style.display = con ? 'none' : 'block';
}

/* THUẦN: một dòng tóm tắt quyền của một người. */
function qnsTom(v, chuc, tenBp) {
  var co = (chuc || []).filter(function (c) { return +(v || {})[c.k]; }).map(function (c) { return c.t; });
  var bp = (v && v.bo_phan) || [];
  return (co.length ? co.join(', ') : 'Chưa có nút nào') + ' · ' + (bp.length ? bp.map(function (b) { return tenBp[b] || b; }).join(', ') : 'Toàn tiệm');
}

async function scrQuyenNs() {
  if (qvChanMot(['NSQ', 'NSCD'], 'Quyền nhân sự')) return;
  var td = 'Quyền nhân sự';
  if (!qvCo(['NSQ', 'NSCD'], coMoCaiDatNs())) { frame(td, '<div class="emp"><div class="e1">🔒</div><div>Quyền nhân sự chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.</div></div>'); return; }
  frame(td, ccCho('Đang đọc quyền...'));
  try {
    qnsKq = await api('vagabond.cham_cong.cai_dat_xem_nsq', {});
    if (!qnsKq.chi_doc && !qnsNguoi) qnsNguoi = await api('vagabond.cham_cong.ds_nguoi_nsq', {});
  } catch (e) { var k0 = frame(td, ccLoi(errMsg(e), 'data-qnsthu="1"')); k0.onclick = function (ev) { if (ev.target.closest('[data-qnsthu]')) go(scrQuyenNs, true); }; return; }
  if (qnsKq.chi_doc) { frame('Quyền nhân sự', nsCauHinhChiDoc(qnsKq)); return; }
  qnsS = null;
  qnsVe();
}

function qnsTen(u) { var x = (qnsNguoi || []).filter(function (n) { return n.ma === u; })[0]; return x ? x.ten : u; }
function qnsTenBp() { var t = {}; ((qnsKq || {}).ds_bo_phan || []).forEach(function (b) { t[b.ma] = b.ten; }); return t; }

function qnsVe() {
  var kq = qnsKq || {}, q = (kq.cd || {}).quyen || {}, chuc = kq.chuc_ns || [], tenBp = qnsTenBp();
  var ds = Object.keys(q).sort(function (a, b) { return qnsTen(a).localeCompare(qnsTen(b), 'vi'); });
  var html = '<div class="card" style="padding:12px 16px;font-size:13px;color:var(--ui-text-2,#475467);line-height:1.55">' +
    '<b style="color:var(--ui-ink,#101828)">Luôn có mọi nút:</b> Kế toán, giám đốc, Phòng Nhân sự.<br>' +
    '<b style="color:var(--ui-ink,#101828)">Người phụ trách bộ phận, quầy:</b> có Duyệt yêu cầu, Xếp lịch, Bảng chấm công của nơi mình (chọn ở Cài đặt chấm công, nhóm Bộ phận và Điểm làm).<br>' +
    'Gán thêm cho người khác ở dưới đây.</div>' +
    (ds.length ? '<div style="margin:0 12px 8px"><input type="search" data-qnstim="1" aria-label="Tìm người đã gán quyền" placeholder="Tìm theo tên, email, nút, bộ phận" value="' + h(qnsTim) + '"' +
      ' style="width:100%;box-sizing:border-box;min-height:44px;padding:0 14px;font-size:15px;border:1px solid #d0d5dd;border-radius:12px;background:#fff"></div>' : '') +
    '<div class="card" style="padding:0 16px">' + (ds.length ? ds.map(function (u, i) {
      var n = chuc.filter(function (c) { return +q[u][c.k]; }).length;
      return '<div role="button" tabindex="0" data-phim="1" data-qnsmo="' + h(u) + '" data-qnschu="' + h(qnsTen(u) + ' ' + u + ' ' + qnsTom(q[u], chuc, tenBp)) + '" style="display:flex;flex-direction:row;align-items:center;gap:10px;min-height:60px;padding:10px 0;cursor:pointer;' + (i ? 'border-top:1px solid #f2f4f7;' : '') + '">' +
        '<div style="flex:1;min-width:0"><div style="font-size:15px;font-weight:700">' + h(qnsTen(u)) + '</div><div style="font-size:13px;color:var(--ui-text-2,#475467)">' + h(qnsTom(q[u], chuc, tenBp)) + '</div></div>' +
        ccChip(n + ' nút', n ? 'g' : 'x') + '</div>';
    }).join('') + '<div data-qnsrong="1" style="display:none;font-size:14px;color:var(--ui-text-2,#475467);padding:14px 0">Không có ai khớp. Xoá chữ trong ô tìm để xem hết.</div>'
      : '<div style="font-size:14px;color:var(--ui-text-2,#475467);padding:14px 0">Chưa gán quyền cho ai.</div>') + '</div>' +
    '<button type="button" class="btn gh" data-qnsthem="1" style="margin:0 12px 12px;width:calc(100% - 24px);min-height:48px">+ Gán quyền cho một người</button>';
  var k = frame('Quyền nhân sự', html + '<div style="height:20px"></div>');
  k.onclick = qnsBam;
  var o = k.querySelector('[data-qnstim]');
  if (o) { o.oninput = function () { qnsTim = o.value; qnsLoc(k); }; qnsLoc(k); }
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = qnsBam;
}

function scrQuyenNsMot() {
  if (!qnsKq || !qnsS) return scrQuyenNs();
  var s = qnsS, chuc = qnsKq.chuc_ns || [], tenBp = qnsTenBp();
  var mo = {
    duyet: 'Ô Duyệt: duyệt nghỉ, đi muộn, về sớm, đổi ca, bổ sung công, ca phát sinh.',
    xep_lich: 'Ô Xếp lịch: xếp ca theo tuần, nhận ca nhân viên đăng ký, gửi lịch.',
    bang_cong: 'Ô Bảng chấm công: xem công, sửa giờ. Khoá kỳ và xuất vẫn chỉ Kế toán.',
    nhan_vien: 'Ô Nhân viên: xem danh sách nhân viên (không có lương, giấy tờ).'
  };
  var html = cdcThe('<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:12px 0 2px">CÁC NÚT ĐƯỢC DÙNG</div>' +
      chuc.map(function (c) { return ccCongTac('data-qnsb="' + c.k + '"', +s.v[c.k], c.t, mo[c.k] || ''); }).join('')) +
    cdcThe('<div style="font-size:13px;font-weight:700;color:var(--ui-text-2,#667085);margin:12px 0 6px">PHẠM VI</div>' +
      ccHang(ccNutChip('data-qnspv="tat"', 'Toàn tiệm', null, !s.v.bo_phan.length, '#0f2b46') + ccNutChip('data-qnspv="bp"', 'Chọn bộ phận', null, !!s.v.bo_phan.length, '#0f2b46')) +
      (s.v.bo_phan.length ? '<button type="button" class="btn gh" data-qnspv="bp" style="min-height:48px;text-align:left;padding:0 14px;margin-top:8px">' + h(s.v.bo_phan.map(function (b) { return tenBp[b] || b; }).join(', ')) + '</button>' : '') +
      '<div style="font-size:13px;color:var(--ui-text-2,#475467);margin-top:6px">Chọn bộ phận: chỉ thấy và xử lý người của các bộ phận đó.</div>');
  var co = !!((qnsKq.cd || {}).quyen || {})[s.u];
  var k = frame(qnsTen(s.u), html + '<div style="height:20px"></div>', {
    footer: '<div style="display:flex;flex-direction:row;gap:8px">' + (co ? '<button type="button" class="btn gh" data-qnsbo="1" style="flex:1;min-height:48px;color:#b42318">Bỏ hết quyền</button>' : '') +
      '<button type="button" class="btn" data-qnsluu="1" style="flex:2;min-height:48px">Lưu quyền</button></div>'
  });
  k.onclick = qnsBam;
  var vf = k.parentNode && k.parentNode.querySelector('.vf');
  if (vf) vf.onclick = qnsBam;
}

var qnsDang = 0;
async function qnsBam(e) {
  var t, kq = qnsKq || {};
  if ((t = e.target.closest('[data-qnsmo]'))) {
    var u = t.getAttribute('data-qnsmo'), v = ((kq.cd || {}).quyen || {})[u] || {};
    qnsS = { u: u, v: Object.assign({ bo_phan: [] }, JSON.parse(JSON.stringify(v))) };
    go(scrQuyenNsMot); return;
  }
  if (e.target.closest('[data-qnsthem]')) {
    var co = (kq.cd || {}).quyen || {};
    var muc = (qnsNguoi || []).filter(function (n) { return !co[n.ma]; }).map(function (n) { return { value: n.ma, label: n.ten, phu: n.ma }; });
    if (!muc.length) { toast('Không còn tài khoản nào để gán.', 3000); return; }
    sheet('Gán quyền cho', muc, '', function (it) { qnsS = { u: it.value, v: { bo_phan: [] } }; go(scrQuyenNsMot); }, true);
    return;
  }
  if (!qnsS) return;
  var sw = e.target.closest('[data-qnsb]');
  if (sw) { var c = sw.getAttribute('data-qnsb'); qnsS.v[c] = +qnsS.v[c] ? 0 : 1; scrQuyenNsMot(); return; }
  if ((t = e.target.closest('[data-qnspv]'))) {
    if (t.getAttribute('data-qnspv') === 'tat') { qnsS.v.bo_phan = []; scrQuyenNsMot(); return; }
    var chon = await hoiChonNhieu('Phạm vi bộ phận', 'Chọn các bộ phận người này được xử lý.', (kq.ds_bo_phan || []).map(function (b) { return { k: b.ma, nhan: b.ten }; }), qnsS.v.bo_phan, 'Chọn');
    if (chon != null) { qnsS.v.bo_phan = chon; scrQuyenNsMot(); }
    return;
  }
  var bo = e.target.closest('[data-qnsbo]');
  if ((!bo && !e.target.closest('[data-qnsluu]')) || qnsDang) return;
  if (bo && !await hoiCo('Bỏ hết quyền của ' + qnsTen(qnsS.u) + '?', 'Người này không còn các nút nhân sự được gán ở đây. Quyền theo vai trò và theo người phụ trách bộ phận giữ nguyên.', 'Bỏ hết quyền', true)) return;
  var q = JSON.parse(JSON.stringify((kq.cd || {}).quyen || {}));
  if (bo) delete q[qnsS.u]; else q[qnsS.u] = qnsS.v;
  if (!bo && !(kq.chuc_ns || []).some(function (c) { return +qnsS.v[c.k]; })) { toast('Bật ít nhất một nút, hoặc bấm Bỏ hết quyền.', 3500); return; }
  qnsDang = 1;
  try {
    qnsKq = await api('vagabond.cham_cong.cai_dat_luu', { du_lieu: JSON.stringify({ quyen: q }), ban: kq.ban, lay_ip_cho: '' });
    toast(bo ? 'Đã bỏ quyền.' : 'Đã lưu quyền của ' + qnsTen(qnsS.u) + '.', 3000);
    qnsS = null; back();
  } catch (er) { toast(errMsg(er), 6000); }
  finally { qnsDang = 0; }
}
