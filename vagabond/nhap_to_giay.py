"""Đọc lại tờ giấy Hướng dẫn chế biến: kiểm đủ ô rồi đổi thành bản Nháp của app. THUẦN.

Người (hay máy) đọc ảnh điền gói `to` bên dưới, mỗi ô trên tờ một khoá. Ba trạng thái tách bạch,
không bao giờ gộp (Codex #969):
  - khoá vắng hoặc None: bếp chưa ghi hoặc ảnh không đọc được, tờ bị trả lại;
  - 0 ở một chặng, "khong" ở một nhóm, "-" ở một ô của bước: bếp đã xác nhận không áp dụng;
  - giá trị thật.

to = {
  bom, nguoi_ghi, bep_truong,
  me: {lay_ra, bo_di, dung_duoc, ra, ra_chu},          ra: số cái; ra_chu: vd "24 khuôn size 16"
  nguyen_lieu: [{so, can, dvt, ten, ghi_chu, tach_tu}], so: số thứ tự in trên tờ
  moc, bao_quan: mã hoặc "khac"; khac: {moc, bao_quan}
  chang: {mã: {gio, ngay, le} | số giờ | 0 | -1}
  dung, khach, vet, an_kieng: [mã] hoặc "khong"
  ra_dong: "khong" hoặc {o, phut}; cap_dong_lai: true | false
  buoc: [{cho_vao: [số], lam, phut, do, xong}]
  tg: {chuan_bi, lam, nghi}; dung_cu
  do: {mã số đo: [từ, đến]}; nhin: [{xem, dat}]; xu_ly: [chữ]
}
"""
from vagabond import an_toan_mon as at
from vagabond.me_lon import he_so_me, lech_ty_le, quy_doi, so

KHONG = "khong"
GACH = "-"
_NHOM = (("dung", "Cách đựng"), ("khach", "Dặn khách"), ("vet", "Có thể lẫn"), ("an_kieng", "Lưu ý"))
# Tổng các dòng cân và ô Tổng lấy ra được lệch nhau chừng này phần trăm.
SAI_SO_TONG = 2.0
DAI_O = 140


def _trong(v):
	return v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, (list, dict)) and not v)


def _chu(v):
	return str(v).strip() if v is not None else ""


def _cac(v):
	"""Danh sách dòng của gói; dòng sai dạng thành dòng trống để bị trả lại như ô chưa ghi."""
	return [x if isinstance(x, dict) else {} for x in v] if isinstance(v, (list, tuple)) else []


def _dai(nhan, v, thieu):
	"""Ô một dòng trên app chứa được DAI_O ký tự. Dài hơn thì báo, KHÔNG cắt âm thầm (Codex #969)."""
	if len(v) > DAI_O:
		thieu.append("%s dài quá %d ký tự. Viết gọn lại." % (nhan, DAI_O))
	return v


def _me(to, ct, thieu):
	"""Mục 1. Trả (mẻ, đơn vị mẻ) theo đơn vị đầu ra của công thức."""
	me = to.get("me") or {}
	so_me = {}
	for k, ten in (("lay_ra", "Tổng lấy ra"), ("bo_di", "Phần bỏ đi"), ("dung_duoc", "Phần dùng được")):
		so_me[k] = so(me.get(k))
		if so_me[k] is None or so_me[k] < 0 or (k != "bo_di" and so_me[k] == 0):
			thieu.append("Mục 1: ô %s chưa có số gram." % ten)
			so_me[k] = None
	if None not in so_me.values() and so_me["dung_duoc"] + so_me["bo_di"] > so_me["lay_ra"] * (1 + SAI_SO_TONG / 100):
		thieu.append("Mục 1: phần dùng được cộng phần bỏ đi nặng hơn tổng lấy ra. Cân lại.")
	if quy_doi(1, "Gram", ct.get("dvt")) is not None:
		return so_me["dung_duoc"], "Gram", so_me
	ra = so(me.get("ra"))
	if not ra or ra < 0:
		thieu.append("Mục 1: ô Ra bao nhiêu chưa có số %s." % (_chu(ct.get("dvt")).lower() or "cái"))
		ra = None
	return ra, ct.get("dvt"), so_me


def _nguyen_lieu(to, ct, lay_ra, thieu):
	"""Mục 2. Trả (dòng định lượng, {số thứ tự: tên} của các dòng có dùng)."""
	theo_so, dong, dung = {}, [], {}
	for x in _cac(to.get("nguyen_lieu")):
		n = so(x.get("so"))
		if n is None or n != int(n) or n < 1 or int(n) in theo_so:
			thieu.append("Mục 2: số thứ tự nguyên liệu \"%s\" sai hoặc trùng." % _chu(x.get("so")))
			continue
		theo_so[int(n)] = x
	cac = ct.get("dong") or []
	for i, d in enumerate(cac, 1):
		theo_so.setdefault(i, {})
	tong, du_gram = 0.0, True
	for i in sorted(theo_so):
		x = theo_so[i]
		d = cac[i - 1] if i <= len(cac) else {}
		ten = _chu(d.get("ten")) or _chu(x.get("ten"))
		if not ten:
			thieu.append("Mục 2: dòng %d chưa có tên nguyên liệu." % i)
			continue
		can = so(x.get("can"))
		if can is None or can < 0:
			thieu.append("Mục 2: dòng %d (%s) chưa có số cân. Không dùng thì ghi 0." % (i, ten))
			continue
		if can == 0:
			# Nguyên liệu của công thức mà bếp không dùng: giữ dòng 0 để so tỷ lệ báo thiếu, cả lúc nhập
			# lẫn khi mở bản Nháp. Không vào `dung` nên không bị đòi có mặt trong bước làm.
			if d.get("ma"):
				dong.append({"ma_hang": d["ma"], "ten": _dai("Mục 2: tên dòng %d" % i, ten, thieu), "so_luong": 0,
					"dvt": _chu(d.get("dvt")) or "Gram", "tach_tu": "",
					"ghi_chu": "Không dùng" + (". " + _chu(x.get("ghi_chu")) if _chu(x.get("ghi_chu")) else "")})
			continue
		dvt = _chu(x.get("dvt")) or _chu(d.get("dvt")) or "Gram"
		g = quy_doi(can, dvt, "Gram")
		du_gram = du_gram and g is not None
		tong += g or 0
		dung[i] = ten
		dong.append({"ma_hang": d.get("ma"), "ten": _dai("Mục 2: tên dòng %d" % i, ten, thieu), "so_luong": can, "dvt": dvt,
			"tach_tu": _dai("Mục 2: tách từ dòng %d" % i, _chu(x.get("tach_tu")), thieu),
			"ghi_chu": _chu(x.get("ghi_chu")) or _chu(d.get("note"))})
	if not dung:
		thieu.append("Mục 2: chưa có nguyên liệu nào có số cân.")
	elif du_gram and lay_ra and abs(tong - lay_ra) > lay_ra * SAI_SO_TONG / 100:
		thieu.append("Mục 2: cộng các dòng được %g gram, ô Tổng lấy ra ghi %g gram. Đọc lại số cân." % (round(tong, 1), lay_ra))
	return dong, dung


def _gio(ten, v, thieu):
	"""Một chặng hạn dùng: số giờ, 0, -1, hoặc {gio, ngay, le} viết hai lần để bắt đọc nhầm."""
	hai = isinstance(v, dict)
	g = so(v.get("gio") if hai else v)
	if g is None or g != int(g):
		thieu.append("Mục 3: %s chưa có số giờ, cũng chưa đánh dấu Không áp dụng." % ten)
		return None
	if hai:
		ngay, le = so(v.get("ngay")), so(v.get("le"))
		if g > 0 and (ngay is None or le is None):
			thieu.append("Mục 3: %s chưa ghi lại bằng ngày và giờ." % ten)
			return None
		if g > 0 and ngay * 24 + le != g:
			thieu.append("Mục 3: %s ghi %d giờ nhưng bên cạnh ghi %g ngày %g giờ. Hỏi lại bếp." % (ten, g, ngay, le))
			return None
	return int(g)


def _an_toan(to, thieu):
	"""Mục 3, 4, 5: phần sẽ lên tem khi bếp trưởng xác nhận trên app."""
	ra = {"moc": to.get("moc"), "bao_quan": to.get("bao_quan"), "khac": dict(to.get("khac") or {}), "chang": {}}
	for k, ten in (("moc", "Mục 3: chưa đánh dấu Tính từ lúc"), ("bao_quan", "Mục 4: chưa đánh dấu Để ở")):
		if _trong(ra[k]):
			thieu.append(ten + " (chọn một).")
		elif ra[k] == at.KHAC and not _chu(ra["khac"].get(k)):
			thieu.append(ten + ": chọn Khác mà chưa ghi chữ.")
	vao = to.get("chang") or {}
	from vagabond.giay_huong_dan import CHANG_HAI_LAN
	for ma, ten, _chip, _am in at.CHANG:
		v = vao.get(ma)
		if ma in CHANG_HAI_LAN and not isinstance(v, dict) and so(v) not in (None, 0.0, -1.0):
			v = {"gio": v}
		ra["chang"][ma] = _gio(ten, v, thieu)
	if ra["chang"].get("dong") and not ra["chang"].get("sau_ra_dong"):
		thieu.append("Mục 3: có trữ đông thì phải ghi Sau rã đông dùng trong bao nhiêu giờ.")
	for k, ten in _NHOM:
		v = to.get(k)
		if _trong(v):
			thieu.append("%s: chưa đánh dấu ô nào, cũng chưa đánh dấu Không có." % ten)
		ra[k] = [] if v == KHONG or _trong(v) else v
	rd = to.get("ra_dong")
	if _trong(rd):
		thieu.append("Mục 4: chưa đánh dấu Rã đông.")
	elif rd != KHONG:
		rd = rd if isinstance(rd, dict) else {}
		ra["ra_dong_o"], ra["ra_dong_phut"] = rd.get("o"), rd.get("phut")
		if _trong(rd.get("o")) or not so(rd.get("phut")):
			thieu.append("Mục 4: Rã đông phải có nơi rã đông và số phút.")
	if not isinstance(to.get("cap_dong_lai"), bool):
		thieu.append("Mục 4: chưa đánh dấu Cấp đông lại Được hay Không được.")
	else:
		ra["cap_dong_lai"] = to["cap_dong_lai"]
	try:
		return at.chuan_hoa(ra)
	except ValueError as loi:
		thieu.append("Mục 3 tới 5: %s" % loi)
		return None


def _buoc(to, dung, thieu):
	"""Mục 6: mỗi nguyên liệu có dùng phải nằm trong ít nhất một bước."""
	ra, da_vao = [], set()
	for i, b in enumerate(_cac(to.get("buoc")), 1):
		if not _chu(b.get("lam")):
			thieu.append("Bước %d: chưa ghi Làm gì." % i)
		for k, ten in (("phut", "Phút"), ("do", "Nhiệt độ"), ("xong", "Xong khi")):
			if _trong(b.get(k)):
				thieu.append("Bước %d: ô %s trống. Không có thì gạch \"-\"." % (i, ten))
		phut = None if b.get("phut") == GACH else so(b.get("phut"))
		if phut is None and not _trong(b.get("phut")) and b.get("phut") != GACH:
			thieu.append("Bước %d: ô Phút phải là số." % i)
		vao = b.get("cho_vao")
		if _trong(vao):
			thieu.append("Bước %d: ô Cho vào trống. Không cho gì thì gạch \"-\"." % i)
			vao = []
		vao = [] if vao == GACH else vao
		la = [n for n in vao if n not in dung]
		if la:
			thieu.append("Bước %d: số nguyên liệu %s không có số cân ở mục 2." % (i, ", ".join(str(n) for n in la)))
		da_vao.update(vao)
		nd = _chu(b.get("do"))
		# Nguyên liệu của bước nằm ở ô Cách làm (chữ dài), có số thứ tự: không giới hạn 140 ký tự.
		cho = "Cho vào: %s.\n" % "; ".join("%d. %s" % (n, dung[n]) for n in vao if n in dung) if vao else ""
		ra.append({"cong_doan": "Bước %d" % i, "mo_ta": cho + _chu(b.get("lam")), "thong_so": "",
			"thoi_gian_phut": phut, "nhiet_do": "" if nd in ("", GACH) else _dai("Bước %d: Nhiệt độ" % i, nd + " °C", thieu),
			"ghi_chu": "" if _chu(b.get("xong")) in ("", GACH) else "Xong khi: " + _chu(b.get("xong"))})
	if not ra:
		thieu.append("Mục 6: chưa có bước nào.")
	else:
		for n in sorted(set(dung) - da_vao):
			thieu.append("Mục 6: nguyên liệu số %d (%s) chưa nằm trong bước nào." % (n, dung[n]))
	return ra


def _tieu_chi(to, thieu):
	"""Mục 7, 8: ít nhất một tiêu chí, kèm cách xử lý khi không đạt."""
	xu_ly, ra = to.get("xu_ly") or [], []
	if not xu_ly:
		thieu.append("Mục 8: chưa đánh dấu Không đạt thì làm gì.")
	ten_do = {x[0]: x[1] for x in at.SO_DO}
	for ma, k in (to.get("do") or {}).items():
		tu, den = (list(k or []) + [None, None])[:2]
		ra.append({"tieu_chi": ten_do.get(ma, ma), "loai_do": ma, "do_tu": tu, "do_den": den})
	for x in _cac(to.get("nhin")):
		if not _chu(x.get("xem")) or not _chu(x.get("dat")):
			thieu.append("Mục 8: có dòng thiếu Xem gì hoặc Thế nào là đạt.")
			continue
		ra.append({"tieu_chi": _dai("Mục 8: Xem gì", _chu(x["xem"]), thieu), "dat_khi": _chu(x["dat"])})
	if not ra:
		thieu.append("Mục 7, 8: cần ít nhất một tiêu chí đo hoặc nhìn.")
	xong = []
	for d in ra:
		try:
			d = at.chuan_tieu_chi(dict(d, xu_ly_chon=list(xu_ly)))
		except ValueError as loi:
			thieu.append("Mục 7: %s" % loi)
			continue
		d["dat_khi"] = d.get("dat_khi") or at.khoang_dat(d)
		xong.append(d)
	return xong


def soat_to(to, ct):
	"""Kiểm một tờ với công thức ct {bom, me, dvt, dong: [{ma, ten, sl, dvt, note}]}.

	Trả {thieu: [câu], lech: [dòng lệch tỷ lệ], huong_dan: gói cho bản Nháp}. Còn thieu thì
	không được lưu. lech chỉ để người duyệt hỏi lại, không chặn, không sửa số bên nào."""
	to, ct, thieu = to or {}, ct or {}, []
	if _chu(to.get("bom")) != _chu(ct.get("bom")):
		thieu.append("Tờ in theo công thức %s, công thức đang dùng là %s. In tờ mới rồi ghi lại." % (_chu(to.get("bom")) or "trống", _chu(ct.get("bom"))))
	for k, ten in (("nguoi_ghi", "Người ghi"), ("bep_truong", "Bếp trưởng kiểm")):
		if not _chu(to.get(k)):
			thieu.append("%s chưa ký tên." % ten)
	me, dvt_me, so_me = _me(to, ct, thieu)
	dong, dung = _nguyen_lieu(to, ct, so_me["lay_ra"], thieu)
	an_toan = _an_toan(to, thieu)
	buoc = _buoc(to, dung, thieu)
	tieu_chi = _tieu_chi(to, thieu)
	tg = {}
	for k, ten in (("chuan_bi", "chuẩn bị"), ("lam", "làm"), ("nghi", "nghỉ, ủ, đông")):
		tg[k] = so((to.get("tg") or {}).get(k))
		if tg[k] is None or tg[k] < 0:
			thieu.append("Cả mẻ: chưa có số phút %s. Không có thì ghi 0." % ten)
	if not _chu(to.get("dung_cu")):
		thieu.append("Chưa ghi Dụng cụ.")
	lech = []
	if me:
		try:
			lech = lech_ty_le(dong, ct.get("dong"), he_so_me(me, dvt_me, ct.get("me"), ct.get("dvt")))
		except ValueError as loi:
			thieu.append(str(loi))
	return {"thieu": thieu, "lech": lech, "an_toan": an_toan, "huong_dan": {
		"trang_thai": "Nháp", "bom_soan_theo": ct.get("bom"), "me_chuan": me, "dvt_me": dvt_me,
		"nang_suat": _dai("Mục 1: Ra bao nhiêu", _chu((to.get("me") or {}).get("ra_chu")), thieu), "tg_chuan_bi": tg["chuan_bi"], "tg_lam": tg["lam"], "tg_nghi": tg["nghi"],
		"dung_cu": _chu(to.get("dung_cu")), "dinh_luong": dong, "buoc": buoc, "tieu_chi": tieu_chi,
		"ghi_chu": "Nhập từ tờ giấy. Người ghi: %s. Bếp trưởng kiểm: %s." % (_chu(to.get("nguoi_ghi")), _chu(to.get("bep_truong")))}}
