"""Mẻ lớn của bếp so với công thức kế toán: MỘT nguồn cho hệ số nhân và so tỷ lệ. THUẦN.

Công thức (BOM) tính cho một lượng đầu ra, vd 1 Kg hay 1 Cái. Hướng dẫn chế biến ghi theo mẻ
lớn bếp làm thật. Hai bên khác cỡ nhưng cùng tỷ lệ, nên:
  hệ số = mẻ lớn quy về đơn vị đầu ra của công thức, chia cho lượng đầu ra của công thức.
Khác họ đơn vị (gram với cái) thì KHÔNG đoán, báo người dùng ghi lại đơn vị mẻ (Codex #969).
"""

_KHOI_LUONG = {"gram": 1.0, "g": 1.0, "gam": 1.0, "kg": 1000.0, "kilogram": 1000.0}
LECH_PHAN_TRAM = 5.0
LECH_GRAM = 1.0


def so(x):
	"""Số thực từ ô nhập, nhận dấu phẩy lẻ kiểu Việt. Trống hay chữ thì None; 0 là số thật."""
	if x is None or isinstance(x, bool):
		return None
	try:
		v = float(str(x).strip().replace(",", "."))
	except ValueError:
		return None
	return v if v == v and abs(v) != float("inf") else None


def quy_doi(luong, tu, sang):
	"""Lượng đổi từ đơn vị tu sang đơn vị sang; None khi khác họ đơn vị hoặc thiếu đơn vị."""
	a, b = str(tu or "").strip().lower(), str(sang or "").strip().lower()
	luong = so(luong)
	if luong is None or not a or not b:
		return None
	if a == b:
		return luong
	if a in _KHOI_LUONG and b in _KHOI_LUONG:
		return luong * _KHOI_LUONG[a] / _KHOI_LUONG[b]
	return None


def he_so_me(me, dvt_me, luong_ct, dvt_ct):
	"""Mẻ lớn gấp mấy lần công thức. ValueError kèm việc cần làm khi không tính được."""
	m, ct = so(me), so(luong_ct)
	if not ct or ct <= 0:
		raise ValueError("Công thức chưa có số lượng ra được. Sửa công thức rồi nạp lại.")
	if m is None or m <= 0:
		raise ValueError("Mẻ chuẩn phải là số lớn hơn 0.")
	if not str(dvt_me or "").strip():
		raise ValueError("Ghi Đơn vị mẻ rồi nạp lại. Công thức này tính theo %s." % (dvt_ct or "đơn vị trống"))
	q = quy_doi(m, dvt_me, dvt_ct)
	if q is None:
		raise ValueError("Mẻ chuẩn ghi bằng %s, công thức tính theo %s nên máy không nhân được. Ghi Mẻ chuẩn bằng %s rồi nạp lại." % (
			dvt_me, dvt_ct or "đơn vị trống", dvt_ct or "đơn vị của công thức"))
	return q / ct


def nhan_dong(dong_ct, he_so):
	"""Dòng công thức nhân theo hệ số, giữ đơn vị từng dòng: [{ma_hang, ten, so_luong, dvt, tach_tu, ghi_chu}]."""
	return [{"ma_hang": d.get("ma"), "ten": d.get("ten") or d.get("ma"), "so_luong": round((so(d.get("sl")) or 0) * he_so, 3),
		"dvt": d.get("dvt") or "", "tach_tu": "", "ghi_chu": d.get("note") or ""} for d in dong_ct or []]


def lech_ty_le(dinh_luong, dong_ct, he_so):
	"""Các dòng lệch tỷ lệ công thức quá LECH_PHAN_TRAM: [{ten, co, dung, dvt, phan_tram}].

	Chỉ so dòng tương đương thật: cùng mã, mã đó có một dòng ở mỗi bên, không phải dòng tách
	thành phần (lòng trắng từ quả trứng), cùng họ đơn vị. Lệch trong 1 gram là sai số cân, bỏ qua,
	trừ khi ghi 0: đó là bỏ hẳn nguyên liệu (men, gelatin chỉ vài phần gram vẫn phải hỏi lại)."""
	def theo_ma(ds, khoa):
		ra = {}
		for d in ds or []:
			if d.get(khoa):
				ra.setdefault(d[khoa], []).append(d)
		return ra
	ben_ct, ra = theo_ma(dong_ct, "ma"), []
	for ma, ds in theo_ma(dinh_luong, "ma_hang").items():
		ct = ben_ct.get(ma) or []
		if len(ds) != 1 or len(ct) != 1 or str(ds[0].get("tach_tu") or "").strip():
			continue
		co, dung = so(ds[0].get("so_luong")), quy_doi((so(ct[0].get("sl")) or 0) * he_so, ct[0].get("dvt"), ds[0].get("dvt"))
		if co is None or not dung:
			continue
		lech = co - dung
		gram = quy_doi(abs(lech), ds[0].get("dvt"), "Gram")
		if abs(lech) / dung * 100 <= LECH_PHAN_TRAM or (co and gram is not None and gram <= LECH_GRAM):
			continue
		ra.append({"ten": ds[0].get("ten") or ma, "co": round(co, 3), "dung": round(dung, 3), "dvt": ds[0].get("dvt") or "",
			"phan_tram": round(lech / dung * 100)})
	return ra
