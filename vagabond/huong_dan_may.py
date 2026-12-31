# -*- coding: utf-8 -*-
"""Hướng dẫn máy có hình, chia bài theo việc (v1319, anh Việt 31/12/2026).

Anh Việt: "Khi mà Kiên nhận trên app thì sẽ đọc hướng dẫn sử dụng, vệ sinh, quy trình máy"; xem bản đầu chỉ có chữ:
"không có tính thiết kế gì cả và cũng không khoa học... vẽ luôn được cả hình ảnh minh họa thì càng tốt. Máy tự vẽ
hoặc là có hình chụp thật". Thiết kế và nguồn đối chiếu: docs/nghiep-vu/huong-dan-may-sop-31-12-2026.md.

Một máy có nhiều BÀI, mỗi bài là một việc: {k, ten, khi, can[], buoc[], dat[], loi[{gap, lam}], nhap}. `nhap` = 1: máy soạn theo máy cùng loại,
chưa ai đối chiếu với máy thật; màn ghi rõ cho người đọc, Kho tích Đã đối chiếu ở màn Sửa hướng dẫn thì hết.
Một bước: {ten, mo_ta, can_than, hinh, anh, anh_ban, dau[{x, y, chu}]}. `hinh` là tên hình nét vẽ sẵn (HDM_HINH trong
45-xuat-kho-them.js), `anh` là ảnh Kho chụp, có ảnh thì ảnh thắng. `anh_ban` là ảnh lúc bẩn để so. `dau` là dấu số trên hình, x y theo phần trăm.

Thứ tự lấy bài: bài Kho đã sửa cho hãng, model và loại đó (mọi máy cùng khoá dùng chung), bài soạn sẵn theo model rồi theo loại
máy (tủ đông, tủ mát; lò nướng, máy trộn, máy cán ở huong_dan_may_bep), cuối cùng là một bài vệ sinh dựng từ các bước theo loại máy (bao_tri.buoc_ve_sinh). Cả tệp THUẦN.
"""

import hashlib
import json

from vagabond.huong_dan_may_bep import BAI_BEP, HINH_BEP, KHAN, KHET, NUOC_AM, PHA, TRUNG_TINH, loai_theo_ten

TOI_DA = {"bai": 12, "buoc": 15, "dau": 4, "can": 10, "dat": 8, "loi": 10}
HINH = ("dat_ban", "bat_can", "tru_bi", "lay_mau", "dem", "doi_mon", "rut_dien", "lau_mat", "lau_phim", "khe", "can_thu", "don_can", "bao_hong",
	"tu_xem", "tu_xep", "tu_dong", "tu_chuyen", "tu_rut", "tu_cam", "luoi_rut", "luoi_rua", "luoi_kho", "luoi_lap", "dan_nong", "gioang", "tu_long",
	"ke_rua", "khay_xa", "tu_ngoai", "da_bam") + HINH_BEP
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
			"loi": [{"gap": "Số nhảy liên tục", "lam": "Tắt quạt gần đó, dời cân ra chỗ không rung."}, {"gap": "Đếm lệch vài món", "lam": "Lấy mẫu lại, lần này dùng nhiều món mẫu hơn, ví dụ 20."}, KHET]},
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

# Tủ đông, tủ mát (anh Việt 31/12/2026: "Soạn hết cho mấy cái tủ đông tủ mát... Phải vệ sinh lưới lọc các thứ, hoshizaki có
# cách vệ sinh"). Theo sách của Hoshizaki, đọc 31/12/2026: bài bảo trì của Hoshizaki Úc và sách RT-186MA-A (lưới lọc kiểm ít
# nhất hai lần một tháng, mã cH, không chạy thiếu lưới, trong ngoài tủ mỗi tuần), sách PRO UPRIGHT HRV, HFV của Hoshizaki
# Đông Nam Á (dàn nóng mỗi tháng, không dùng nước), tờ vệ sinh HR, HF của Hoshizaki Nhật (gioăng, kệ, khay nước xả). Hãng
# khác dùng chung bài, chỗ nào khác thì Kho sửa theo sách kèm máy. Đường dẫn: docs/nghiep-vu/huong-dan-may-sop-31-12-2026.md.
_RUT = {"ten": "Tắt tủ, rút điện", "mo_ta": "Tủ đấu thẳng thì ngắt aptomat.", "hinh": "tu_rut", "can_than": "Luôn ngắt điện trước khi mở khoang máy."}


def _bai_tu(dong):
	"""Bốn bài của tủ đông (dong) hoặc tủ mát, chia theo nhịp làm. THUẦN."""
	muc = "-18 độ trở xuống" if dong else "2 tới 4 độ"
	return (
		{"k": "hang_ngay", "ten": "Dùng tủ mỗi ngày", "khi": "Đầu ca và mỗi lần cất hàng", "can": ["nhiệt kế trong tủ nếu có"], "buoc": [
			{"ten": "Đọc nhiệt độ đầu ca", "mo_ta": "Tủ %s cần %s." % ("đông" if dong else "mát", muc), "hinh": "tu_xem"},
			{"ten": "Xếp hàng chừa khe gió", "mo_ta": "Hàng không chạm vách, không che quạt. Hơi lạnh phải đi vòng được.", "hinh": "tu_xep", "can_than": "Hàng còn nóng để nguội rồi mới cất."},
			{"ten": "Đóng cửa kín", "mo_ta": "Lấy đủ hàng một lần rồi đóng ngay. Đẩy tay xem cửa đã hít chặt.", "hinh": "tu_dong"}],
			"dat": ["Màn hình tủ về đúng %s." % muc, "Cửa hít kín, không thấy hơi lạnh thoát ra."],
			"loi": [{"gap": "Tủ ấm hơn mức trên", "lam": "Xem cửa có hở, hàng có che quạt không. Sau 30 phút chưa xuống thì chuyển hàng, bấm Báo hỏng."},
				{"gap": "Màn hình hiện dEF", "lam": "Tủ Hoshizaki đang tự xả đá, không phải lỗi."},
				{"gap": "Màn hình hiện chữ khác, ví dụ E1", "lam": "Chụp màn hình, bấm Báo hỏng."}, KHET]},
		{"k": "moi_tuan", "ten": "Lau gioăng và thân tủ", "khi": "Mỗi tuần một lần", "can": [KHAN, NUOC_AM, TRUNG_TINH], "buoc": [
			{"ten": "Lau gioăng cửa", "mo_ta": "Lau cả vòng gioăng và mặt tủ chỗ gioăng áp vào. Vén nếp gioăng, lau khô bên trong.", "hinh": "gioang", "can_than": "Không kéo mạnh, gioăng dễ rách. Vụn đồ ăn để lại làm gioăng mau lão hoá."},
			{"ten": "Lau thân tủ, tay nắm", "mo_ta": PHA + ". Vắt khăn khô rồi lau, sau đó lau lại bằng khăn nước sạch.", "hinh": "tu_ngoai", "can_than": "Không dùng cồn, chất tẩy mạnh, cọ sắt."}],
			"dat": ["Gioăng sạch, mềm, không rách.", "Kẹp tờ giấy vào cửa rồi kéo, thấy nặng tay là cửa kín."],
			"loi": [{"gap": "Gioăng rách, hở hoặc cứng", "lam": "Chụp hình chỗ rách, bấm Báo hỏng để thay."}]},
		{"k": "luoi_loc", "ten": "Rửa lưới lọc bụi", "khi": "Hai lần một tháng, hoặc khi tủ hiện cH", "can": [NUOC_AM, TRUNG_TINH, KHAN, "tua vít"], "buoc": [
			_RUT,
			{"ten": "Mở mặt trước, rút lưới lọc", "mo_ta": "Lưới nhựa nằm ngay trước dàn nóng. Tủ đứng thường ở phía trên, tủ bàn ở một bên. Có tủ phải tháo một con vít.", "hinh": "luoi_rut"},
			{"ten": "Rửa lưới bằng nước ấm", "mo_ta": PHA + ". Rửa nhẹ tay, rồi xả cho hết bọt.", "hinh": "luoi_rua", "can_than": "Không dùng nước nóng trên 40 độ, máy rửa chén, xà phòng bột hay chất tẩy mạnh: lưới sẽ hỏng."},
			{"ten": "Phơi lưới khô hẳn", "mo_ta": "Vẩy nước, thấm khăn, để ráo.", "hinh": "luoi_kho"},
			{"ten": "Lắp lưới lại đúng chiều", "mo_ta": "Hai tai lưới gài vào khe như cũ, rồi đóng mặt trước.", "hinh": "luoi_lap", "can_than": "Không chạy tủ khi thiếu lưới: bụi vào dàn nóng là hỏng máy."},
			{"ten": "Cắm điện, xem tủ chạy", "mo_ta": "Nghe quạt chạy đều, màn hình hiện nhiệt độ.", "hinh": "tu_cam"}],
			"dat": ["Giơ lưới lên thấy ánh sáng qua đều.", "Màn hình không còn cH."],
			"loi": [{"gap": "Lắp lại vẫn hiện cH", "lam": "Dàn nóng còn bụi. Làm bài Vệ sinh lớn. Vẫn còn thì bấm Báo hỏng."},
				{"gap": "Lưới rách", "lam": "Lắp tạm lưới cũ, bấm Báo hỏng để mua lưới mới."},
				{"gap": "Tủ không có lưới lọc", "lam": "Có dòng tủ không có lưới. Bỏ bài này, hút bụi dàn nóng mỗi tháng."}]},
		{"k": VE_SINH, "ten": "Vệ sinh lớn", "khi": "Mỗi tháng một lần, theo lịch app nhắc", "can": ["tủ khác để gửi hàng", "máy hút bụi hoặc cọ mềm", KHAN, NUOC_AM, TRUNG_TINH], "buoc": [
			{"ten": "Chuyển hàng sang tủ khác", "mo_ta": "Chụp ảnh tủ trước khi làm.", "hinh": "tu_chuyen"},
			_RUT,
			{"ten": "Hút bụi dàn nóng", "mo_ta": "Rút lưới lọc ra trước. Hút hoặc chải nhẹ dọc theo lá nhôm, từ trên xuống.", "hinh": "dan_nong", "can_than": "Không xịt nước vào khoang máy, không chải ngang làm cong lá nhôm."},
			{"ten": "Rửa lưới lọc", "mo_ta": "Nước ấm dưới 40 độ pha nước tẩy rửa trung tính, xả hết bọt, phơi khô hẳn rồi mới lắp lại.", "hinh": "luoi_rua"}] + ([
			{"ten": "Để đá bám tự tan", "mo_ta": "Mở cửa, lót khăn hứng nước.", "hinh": "da_bam", "can_than": "Không cạy đá bằng dao hay vật nhọn: thủng dàn lạnh là xì gas."}] if dong else []) + [
			{"ten": "Tháo kệ, rửa sạch", "mo_ta": "Rửa bằng nước ấm pha nước tẩy rửa trung tính, xả hết bọt, lau khô.", "hinh": "ke_rua"},
			{"ten": "Lau lòng tủ", "mo_ta": "Lau từ trên xuống bằng khăn vắt khô, rồi lau lại bằng khăn nước sạch.", "hinh": "tu_long", "can_than": "Không xịt nước vào quạt trong tủ."},
			{"ten": "Lau khay nước xả", "mo_ta": "Thấm hết nước đọng, lau sạch khay.", "hinh": "khay_xa"},
			{"ten": "Lau gioăng cửa", "mo_ta": "Lau cả vòng gioăng và mặt tủ chỗ gioăng áp vào.", "hinh": "gioang"},
			{"ten": "Lắp lại, cắm điện, chờ đủ lạnh", "mo_ta": "Tủ về %s mới xếp hàng vào. Chụp ảnh sau, bấm Đã vệ sinh." % muc, "hinh": "tu_cam"}],
			"dat": ["Nhìn vào lá nhôm không còn mảng bụi.", "Lòng tủ khô, không còn mùi.", "Tủ về đúng %s." % muc],
			"loi": [{"gap": "Bụi dầu bám cứng trên lá nhôm", "lam": "Đừng cạo. Bấm Báo hỏng để gọi thợ rửa dàn."},
				{"gap": "Quạt không quay hoặc kêu to", "lam": "Rút điện, bấm Báo hỏng."},
				{"gap": "Cắm lại lâu vẫn không lạnh", "lam": "Giữ hàng ở tủ khác, bấm Báo hỏng."}]},
	)


BAI_LOAI = dict({"Tủ đông": _bai_tu(1), "Tủ mát": _bai_tu(0)}, **BAI_BEP)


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
	co = {_gon(x.get("k"), 40) for x in _ds(ds) if isinstance(x, dict)}
	for x in _ds(ds):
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
		if not k or k in thay:
			k = next(m for m in ("bai_%d" % n for n in range(1, len(co) + len(thay) + 2)) if m not in co and m not in thay)
		thay.add(k)
		ra.append({"k": k, "nhap": 1 if x.get("nhap") else 0, "ten": ten, "khi": _gon(x.get("khi"), 80), "can": [c for c in (_gon(c, 60) for c in _ds(x.get("can"))) if c][:TOI_DA["can"]],
			"buoc": buoc[:TOI_DA["buoc"]], "dat": [c for c in (_gon(c, 160) for c in _ds(x.get("dat"))) if c][:TOI_DA["dat"]],
			"loi": [{"gap": _gon(d.get("gap"), 100), "lam": _gon(d.get("lam"), 200)} for d in _ds(x.get("loi"))
				if isinstance(d, dict) and _gon(d.get("gap")) and _gon(d.get("lam"))][:TOI_DA["loi"]]})
	return ra


def bai_san(may, buoc_vs=(), loai_rieng=()):
	"""Bài soạn sẵn theo model, rồi theo loại máy, rồi theo tên máy (trừ các loại có sẵn trong loai_rieng); không có thì một bài vệ sinh dựng từ các bước; không có nữa thì []. THUẦN."""
	chu = _gon(" ".join(str(may.get(k) or "") for k in ("hang", "model", "ten_may"))).lower()
	san = next((b["bai"] for b in BAI if all(k in chu for k in b["khop"])), None) or BAI_LOAI.get(may.get("loai"))
	if san is None and may.get("loai") not in (loai_rieng or ()):
		san = BAI_LOAI.get(loai_theo_ten("%s %s" % (may.get("loai") or "", may.get("ten_may") or "")))
	if san is None:
		san = [{"k": VE_SINH, "ten": "Vệ sinh máy", "khi": "Theo lịch vệ sinh", "buoc": [{"ten": str(b).rstrip(".")} for b in buoc_vs]}]
	return chuan_bai([dict(x, nhap=1) for x in san])


def buoc_ve_sinh_cua(ds):
	"""Các bước của bài vệ sinh, cho phiếu Đã vệ sinh. Giữ cả lời Cẩn thận: người lau có thể chỉ đọc phiếu này. THUẦN."""
	b = next((x for x in ds if x["k"] == VE_SINH), None)
	return [" ".join(c for c in (x["ten"].rstrip(".") + ".", x["mo_ta"], x["can_than"] and "Cẩn thận: " + x["can_than"]) if c) for x in b["buoc"]] if b else []


def khoa_cua(may):
	"""Khoá dùng chung hướng dẫn: cùng hãng, model và loại là một; thiếu hãng hoặc model thì riêng máy đó. Loại nằm trong
	khoá để đổi tủ mát thành tủ đông thì không hiện bài cũ sai nhiệt độ; đổi model thì bản của model cũ vẫn còn. THUẦN."""
	h, m, l = (_gon(may.get(k)).lower() for k in ("hang", "model", "loai"))
	return "|".join((h, m, l) if h and m else ("may", str(may.get("name") or ""), l))


def ma_cua(khoa):
	"""Tên bản ghi của một khoá. THUẦN."""
	return "HD-" + hashlib.sha256(khoa.encode("utf-8")).hexdigest()[:20]


def doc_bai(v):
	try:
		return chuan_bai(json.loads(v or "[]"))
	except (TypeError, ValueError):
		return []


def ban_cua(bai, khoa):
	"""Dấu của một bản hướng dẫn, để biết có ai sửa chen giữa không. Gồm cả khoá: hai model cùng bài soạn sẵn vẫn khác
	dấu, nên đang sửa bài mà máy bị đổi model thì không lưu nhầm sang model mới. THUẦN."""
	return hashlib.sha256(json.dumps([khoa, bai], ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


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
