# -*- coding: utf-8 -*-
"""Hướng dẫn máy có hình, chia bài theo việc (v1318, anh Việt 31/12/2026).

Anh Việt: "Khi mà Kiên nhận trên app thì sẽ đọc hướng dẫn sử dụng, vệ sinh, quy trình máy"; xem bản đầu chỉ có chữ:
"không có tính thiết kế gì cả và cũng không khoa học... vẽ luôn được cả hình ảnh minh họa thì càng tốt. Máy tự vẽ
hoặc là có hình chụp thật". Thiết kế và nguồn đối chiếu: docs/nghiep-vu/huong-dan-may-sop-31-12-2026.md.

Một máy có nhiều BÀI, mỗi bài là một việc: {k, ten, khi, can[], buoc[], dat[], loi[{gap, lam}]}.
Một bước: {ten, mo_ta, can_than, hinh, anh, anh_ban, dau[{x, y, chu}]}. `hinh` là tên hình nét vẽ sẵn (HDM_HINH trong
45-xuat-kho-them.js), `anh` là ảnh Kho chụp, có ảnh thì ảnh thắng. `anh_ban` là ảnh lúc bẩn để so. `dau` là dấu số trên hình, x y theo phần trăm.

Thứ tự lấy bài: bài Kho sửa gần nhất cho hãng và model đó (mọi máy cùng model dùng chung), bài soạn sẵn theo model, cuối
cùng là một bài vệ sinh dựng từ các bước theo loại máy (bao_tri.buoc_ve_sinh). Cả tệp THUẦN.
"""

import hashlib
import json

TOI_DA = {"bai": 12, "buoc": 15, "dau": 4, "can": 10, "dat": 8, "loi": 10}
HINH = ("dat_ban", "bat_can", "tru_bi", "lay_mau", "dem", "doi_mon", "rut_dien", "lau_mat", "lau_phim", "khe", "can_thu", "don_can", "bao_hong")
VE_SINH = "ve_sinh"

# Cân đếm ALC: tên phím và cách lấy mẫu theo hướng dẫn của hai nơi bán cân này (canducphat.com, cantudongviet.com, đọc
# 31/12/2026) và tờ Counting Scale Quick Guide của Shinko Denshi (tránh gió, rung; về 0 trước lần đếm sau). Phần vệ sinh,
# kiểm đầu ca tiệm tự soạn, chưa có tờ của hãng cho đúng model: có sách kèm máy thì đối chiếu rồi sửa trên app.
BAI = (
	{"khop": ("vibra", "alc"), "bai": (
		{"k": "dem", "ten": "Đếm hàng", "khi": "Mỗi lần nhận, soạn hàng", "can": ["khay đựng", "10 món cùng loại làm mẫu"], "buoc": [
			{"ten": "Bật cân, chờ số 0", "mo_ta": "Để trống mặt cân.", "hinh": "bat_can", "dau": [
				{"x": 14, "y": 42, "chu": "Màn hình phải hiện 0."}, {"x": 76, "y": 76, "chu": "Chưa về 0 thì bấm ZERO."}]},
			{"ten": "Đặt khay trống, bấm TARE", "mo_ta": "Cân trừ khối lượng khay, màn hình về 0.", "hinh": "tru_bi"},
			{"ten": "Lấy mẫu 10 món", "mo_ta": "Cân cần biết một món nặng bao nhiêu.", "hinh": "lay_mau", "can_than": "10 món mẫu phải cùng loại, cùng cỡ. Mẫu lẫn loại thì đếm sai cả thùng.", "dau": [
				{"x": 50, "y": 8, "chu": "Đếm tay 10 món, bỏ vào khay."}, {"x": 57, "y": 81, "chu": "Gõ 10."}, {"x": 94, "y": 81, "chu": "Bấm SMPL."}]},
			{"ten": "Đổ hết hàng vào khay, đọc số", "mo_ta": "Số trên màn hình là số món. So với phiếu giao rồi nhập vào phiếu nhập trên app.", "hinh": "dem", "can_than": "Không đặt quá sức cân ghi trên tem máy, tính cả khay."},
			{"ten": "Sang món khác thì lấy mẫu lại", "mo_ta": "Tắt cân bật lại cũng phải lấy mẫu lại. Gõ nhầm số thì bấm CE.", "hinh": "doi_mon"}],
			"dat": ["Nhấc hàng và khay ra, đặt lại khay trống thì màn hình về 0.", "Đếm tay thử 10 món, cân cũng ra 10."],
			"loi": [{"gap": "Số nhảy liên tục", "lam": "Tắt quạt gần đó, dời cân ra chỗ không rung."}, {"gap": "Đếm lệch vài món", "lam": "Lấy mẫu lại, lần này dùng nhiều món mẫu hơn, ví dụ 20."}]},
		{"k": "dau_ca", "ten": "Kiểm cân đầu ca", "khi": "Đầu ca, trước món đầu tiên", "can": ["một vật đã biết chắc khối lượng"], "buoc": [
			{"ten": "Xem cân đứng phẳng, chắc", "mo_ta": "Bàn không lung lay, không có quạt thổi thẳng vào.", "hinh": "dat_ban"},
			{"ten": "Bật cân, bấm ZERO", "mo_ta": "Để trống mặt cân.", "hinh": "bat_can"},
			{"ten": "Cân thử vật đã biết khối lượng", "mo_ta": "Ngày nào cũng dùng đúng một vật để dễ so.", "hinh": "can_thu"}],
			"dat": ["Màn hình hiện đúng khối lượng của vật cân thử."],
			"loi": [{"gap": "Cân ra số khác", "lam": "Bấm ZERO rồi cân lại. Vẫn sai thì ngừng dùng cân, bấm Báo hỏng."}]},
		{"k": VE_SINH, "ten": "Lau cân cuối ca", "khi": "Cuối ca, hoặc khi dính bột, đường", "can": ["khăn mềm hơi ẩm", "khăn khô"], "buoc": [
			{"ten": "Dỡ hết hàng, tắt cân, rút điện", "mo_ta": "Không để hàng nằm trên cân qua đêm.", "hinh": "rut_dien"},
			{"ten": "Lau mặt cân", "mo_ta": "Lau bằng khăn hơi ẩm, rồi lau lại bằng khăn khô.", "hinh": "lau_mat", "can_than": "Không xịt nước, không đè tay lên mặt cân."},
			{"ten": "Lau khe quanh mặt cân", "mo_ta": "Bột, đường hay kẹt ở khe này và làm cân sai số. Dùng góc khăn khô kéo ra ngoài, không đẩy vào trong.", "hinh": "khe"},
			{"ten": "Lau màn hình và phím", "mo_ta": "Dùng khăn vắt thật khô.", "hinh": "lau_phim"}],
			"dat": ["Mặt cân khô, khe không còn bột.", "Bật lại, màn hình về 0."],
			"loi": [{"gap": "Nước lọt vào trong cân", "lam": "Không bật cân. Rút điện, bấm Báo hỏng."}]},
	)},
)


def _gon(s, dai=300):
	return " ".join(str(s or "").split())[:dai]


def _ds(v):
	return v if isinstance(v, (list, tuple)) else []


def _phan_tram(v):
	try:
		return round(min(100.0, max(0.0, float(v))), 1)
	except (TypeError, ValueError):
		return 50.0


def chuan_bai(ds):
	"""Bài màn gửi lên hoặc đọc từ sổ ra đúng khuôn, bỏ dòng trống, có trần. THUẦN."""
	ra, thay = [], set()
	for i, x in enumerate(_ds(ds)):
		if not isinstance(x, dict) or len(ra) >= TOI_DA["bai"]:
			continue
		buoc = []
		for b in _ds(x.get("buoc")):
			if not isinstance(b, dict):
				continue
			c = {"ten": _gon(b.get("ten"), 80), "mo_ta": _gon(b.get("mo_ta")), "can_than": _gon(b.get("can_than"), 200),
				"hinh": b.get("hinh") if b.get("hinh") in HINH else "", "anh": _gon(b.get("anh")), "anh_ban": _gon(b.get("anh_ban")),
				"dau": [{"x": _phan_tram(d.get("x")), "y": _phan_tram(d.get("y")), "chu": _gon(d.get("chu"), 120)}
					for d in _ds(b.get("dau")) if isinstance(d, dict)][:TOI_DA["dau"]]}
			if c["ten"] or c["mo_ta"] or c["anh"]:
				c["ten"] = c["ten"] or "Bước %d" % (len(buoc) + 1)
				buoc.append(c)
		ten = _gon(x.get("ten"), 60)
		if not (ten and buoc):
			continue
		k = _gon(x.get("k"), 40)
		while not k or k in thay:
			k = "bai_%d_%d" % (i + 1, len(thay))
		thay.add(k)
		ra.append({"k": k, "ten": ten, "khi": _gon(x.get("khi"), 80), "can": [c for c in (_gon(c, 60) for c in _ds(x.get("can"))) if c][:TOI_DA["can"]],
			"buoc": buoc[:TOI_DA["buoc"]], "dat": [c for c in (_gon(c, 160) for c in _ds(x.get("dat"))) if c][:TOI_DA["dat"]],
			"loi": [{"gap": _gon(d.get("gap"), 100), "lam": _gon(d.get("lam"), 200)} for d in _ds(x.get("loi"))
				if isinstance(d, dict) and _gon(d.get("gap")) and _gon(d.get("lam"))][:TOI_DA["loi"]]})
	return ra


def bai_san(may, buoc_vs=()):
	"""Bài soạn sẵn theo model; không có thì một bài vệ sinh theo loại máy; không có nữa thì []. THUẦN."""
	chu = _gon(" ".join(str(may.get(k) or "") for k in ("hang", "model", "ten_may"))).lower()
	san = next((b["bai"] for b in BAI if all(k in chu for k in b["khop"])), None)
	if san is None:
		san = [{"k": VE_SINH, "ten": "Vệ sinh máy", "khi": "Theo lịch vệ sinh", "buoc": [{"ten": str(b).rstrip(".")} for b in buoc_vs]}]
	return chuan_bai(san)


def buoc_ve_sinh_cua(ds):
	"""Các bước của bài vệ sinh, cho phiếu Đã vệ sinh. THUẦN."""
	b = next((x for x in ds if x["k"] == VE_SINH), None)
	return [" ".join(c for c in (x["ten"].rstrip(".") + ".", x["mo_ta"]) if c) for x in b["buoc"]] if b else []


def khoa_cua(may):
	"""Khoá dùng chung hướng dẫn: cùng hãng và model là một; thiếu một trong hai thì riêng máy đó. Khoá ghi kèm bài lúc
	lưu, nên đổi model của máy thì bài cũ vẫn thuộc model cũ. THUẦN."""
	h, m = (_gon(may.get(k)).lower() for k in ("hang", "model"))
	return ("%s|%s" % (h, m))[:140] if h and m else "may|%s" % (may.get("name") or "")


def doc_bai(v):
	try:
		return chuan_bai(json.loads(v or "[]"))
	except (TypeError, ValueError):
		return []


def ban_cua(bai):
	"""Dấu của một bản hướng dẫn, để biết có ai sửa chen giữa không. THUẦN."""
	return hashlib.sha256(json.dumps(bai, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def loi_bai(ds):
	"""Câu lỗi khi lưu. Quá dài, quá nhiều hay thiếu tên thì báo đúng chỗ, không tự cắt mất chữ người dùng gõ. THUẦN."""
	if not isinstance(ds, list) or any(not isinstance(x, dict) for x in ds):
		return ["Hướng dẫn gửi lên không đọc được."]
	loi = []
	if len(ds) > TOI_DA["bai"]:
		loi.append("Tối đa %d bài cho một máy." % TOI_DA["bai"])

	def dai(cho, v, tran):
		if len(" ".join(str(v or "").split())) > tran:
			loi.append("%s dài quá %d chữ." % (cho, tran))
	for i, x in enumerate(ds, 1):
		ten = _gon(x.get("ten"), 60) or "Bài %d" % i
		buoc = [b for b in _ds(x.get("buoc")) if isinstance(b, dict) and (_gon(b.get("ten")) or _gon(b.get("mo_ta")) or b.get("anh"))]
		if not _gon(x.get("ten")):
			loi.append("Bài %d chưa có tên." % i)
		if not buoc:
			loi.append("%s chưa có bước nào." % ten)
		dai("Tên bài %d" % i, x.get("ten"), 60)
		dai("%s, ô Khi nào làm" % ten, x.get("khi"), 80)
		for o, nhan, tran in (("can", "Cần có", 60), ("dat", "Đạt khi", 160)):
			ds_o = [v for v in _ds(x.get(o)) if _gon(v)]
			if len(ds_o) > TOI_DA[o]:
				loi.append("%s, ô %s: tối đa %d dòng." % (ten, nhan, TOI_DA[o]))
			for v in ds_o:
				dai("%s, một dòng ở ô %s" % (ten, nhan), v, tran)
		ds_l = [d for d in _ds(x.get("loi")) if isinstance(d, dict) and (_gon(d.get("gap")) or _gon(d.get("lam")))]
		if len(ds_l) > TOI_DA["loi"]:
			loi.append("%s, ô Nếu gặp: tối đa %d dòng." % (ten, TOI_DA["loi"]))
		for d in ds_l:
			if not (_gon(d.get("gap")) and _gon(d.get("lam"))):
				loi.append("%s, ô Nếu gặp: mỗi dòng ghi lỗi, dấu hai chấm, rồi cách làm." % ten)
			dai("%s, ô Nếu gặp" % ten, d.get("gap"), 100)
			dai("%s, ô Nếu gặp" % ten, d.get("lam"), 200)
		if len(buoc) > TOI_DA["buoc"]:
			loi.append("%s: tối đa %d bước, dài hơn thì tách thành hai bài." % (ten, TOI_DA["buoc"]))
		for j, b in enumerate(buoc, 1):
			cho = "%s, bước %d" % (ten, j)
			dai(cho + ", tên bước", b.get("ten"), 80)
			dai(cho + ", cách làm", b.get("mo_ta"), 300)
			dai(cho + ", ô Cẩn thận", b.get("can_than"), 200)
			if len(_ds(b.get("dau"))) > TOI_DA["dau"]:
				loi.append("%s: tối đa %d số trên một hình." % (cho, TOI_DA["dau"]))
			for d in _ds(b.get("dau")):
				dai(cho + ", chữ của số trên hình", d.get("chu") if isinstance(d, dict) else "", 120)
	return list(dict.fromkeys(loi))[:8]
