# -*- coding: utf-8 -*-
"""v822 Chi phí AI theo từng việc và trần chi mỗi ngày: phần THUẦN (không chạm Frappe).

Anh Việt 15/12/2026 (màn Hôm nay của giám đốc, phương án B): mỗi lần máy gọi AI phải biết tốn
bao nhiêu, cho việc gì; có trần chi mỗi ngày để không bị hết tiền đột ngột như 14/12 (Gợi ý cho
Sales hỏng vì tài khoản Anthropic hết số dư từ 07/12 mà không ai biết).

Giá lấy theo bảng giá API Anthropic (USD cho một triệu token), đọc 15/12/2026. Mô hình không có
trong bảng thì KHÔNG đoán: tiền để None và màn ghi "chưa có giá".
"""

# Giá đọc 15/12/2026, USD / 1 triệu token: (vào, ra). Đọc cache bằng 0,1 lần giá vào, ghi cache
# 1,25 lần giá vào. Khớp theo tiền tố DÀI NHẤT để "claude-opus-5-5" không ăn giá "claude-opus-5".
GIA = {
	"claude-fable-5-2": (8.0, 40.0),
	"claude-fable-5-1": (10.0, 50.0),
	"claude-fable-5": (10.0, 50.0),
	"claude-opus-5-5": (4.0, 20.0),
	"claude-opus-5": (5.0, 25.0),
	"claude-opus-4-8": (5.0, 25.0),
	"claude-opus-4-7": (5.0, 25.0),
	"claude-opus-4-6": (5.0, 25.0),
	"claude-sonnet-5-5": (2.0, 10.0),
	"claude-sonnet-5": (2.0, 10.0),
	"claude-sonnet-4-6": (3.0, 15.0),
	"claude-haiku-5-5": (0.10, 0.50),
	"claude-haiku-4-5": (1.0, 5.0),
}
HE_SO_DOC_CACHE = 0.1
HE_SO_GHI_CACHE = 1.25
# v874: đọc cache rẻ hơn 0,1 ở đời mới (bảng giá Anthropic đọc 16/12/2026): Sonnet 5.5 và Opus 5.5
# 0,05 lần giá vào; Fable 5.1, 5.2 0,025. Khớp tiền tố dài nhất như GIA.
HE_SO_DOC_CACHE_RIENG = {
	"claude-sonnet-5-5": 0.05,
	"claude-opus-5-5": 0.05,
	"claude-fable-5-2": 0.025,
	"claude-fable-5-1": 0.025,
}
# v874: ghi cache TTL 1 giờ tính gấp đôi giá vào (TTL 5 phút 1,25).
HE_SO_GHI_CACHE_1H = 2.0

# Tên việc hiện trên màn. Mã lưu trong bản ghi, chữ chỉ để hiện.
TEN_VIEC = {
	"tra_loi_khach": "Trợ lý trả lời khách",
	"goi_y_sales": "Gợi ý cho Sales",
	"tra_loi_danh_gia": "Tự soạn trả lời đánh giá Google",
	"soan_danh_gia": "Bấm soạn lại đánh giá Google",
	"tra_loi_binh_luan": "Tự soạn trả lời bình luận mạng xã hội",
	"soan_binh_luan": "Bấm soạn lại bình luận mạng xã hội",
	"dien_don": "Điền đơn từ chat",
	"soan_bai": "AI soạn bài đăng",
	"chu_len_hinh": "AI gợi ý chữ lên hình",
	"kich_ban_video": "AI soạn cảnh quay video",
	"ho_so_ung_vien": "Đọc hồ sơ ứng viên",
	"tro_ly_huong_dan": "Trợ lý hướng dẫn",
	"bo_de": "Bộ đề thử trợ lý",
	"rut_cach_noi": "Rút cách nói với khách từ tài liệu",
	"doc_so_cong_thuc": "Đọc sổ công thức",
	"doc_bao_gia_mua": "Đọc báo giá nhà cung cấp",
	"doc_tem_may": "Đọc tem máy",
	"doc_anh_xe": "Đọc hoá đơn, đồng hồ, giấy tờ xe",
	"doc_phieu_giao": "Đọc phiếu giao hàng",
	"doc_phieu_dem": "Đọc phiếu đếm bánh",
	"doc_anh_quay": "Đọc đơn app, bill thẻ ở quầy",
	"doc_cuoc_xe": "Đọc màn hình cuốc xe",
	"dem_khay_banh": "Đếm bánh từ ảnh khay",
	"doc_giay_bep": "Đọc giấy bếp điền số bánh",
	"doc_giay_thu": "Đọc giấy thử món của R&D",
	"doc_giay_huy": "Đọc giấy báo huỷ của bếp",
	"doc_can_me": "Đọc số cân trên phiếu cân mẻ",
	"doc_bill_ttnb": "Đọc bill thanh toán nội bộ",
	"atelier_tim_web": "Atelier tìm nhà cung cấp trên mạng",
	"atelier_app_ai": "App AI của Vagabond Atelier",
	"zalo_giam_doc": "Đọc và soạn trả lời Zalo của giám đốc",
	"bang_tin_viet_gon": "Rút việc cần làm từ thông báo nội bộ",
	"thu_giam_doc": "Tóm tắt thư của giám đốc",
	"khac": "Việc khác",
}
# v923 (anh Việt 20/12/2026 "đã bao nhiêu lần sửa rồi mà vẫn nuốt hết tiền"): bỏ miễn trần cho
# Trả lời khách. Đo 19-20/12: việc này ăn 85% tiền (16,3/19,3 USD) mà trước đây lại là việc duy nhất
# không bị trần chặn. Trợ lý chỉ soạn nháp, chạm trần thì Sales trả lời tay, khách không bị bỏ.
UU_TIEN = frozenset()
# v923: việc TỰ CHẠY theo tin khách hay hồ sơ mới (không ai bấm). Các việc này dừng ở MUC_TU_DONG
# phần trăm của trần, phần còn lại để dành cho việc người bấm (soạn bài, đọc tem, Điền từ chat...).
TU_DONG = frozenset(["tra_loi_khach", "goi_y_sales", "ho_so_ung_vien", "tra_loi_danh_gia", "tra_loi_binh_luan", "zalo_giam_doc", "thu_giam_doc"])
MUC_TU_DONG = 80
# Báo trước khi tới mức này (phần trăm của trần).
MUC_BAO = 80


def ma_viec(viec):
	"""THUẦN: mã việc hợp lệ; lạ hay trống thì 'khac' (không để mất một lần gọi nào)."""
	v = str(viec or "").strip()
	return v if v in TEN_VIEC else "khac"


def _khop(bang, mo_hinh):
	"""THUẦN: khoá dài nhất của bảng khớp tên mô hình (đúng tên hoặc tên + "-..."/"@..."), None nếu không."""
	m = str(mo_hinh or "").strip().lower()
	if not m:
		return None
	khop = [k for k in bang if m == k or m.startswith(k + "-") or m.startswith(k + "@")]
	return max(khop, key=len) if khop else None


def gia_cua(mo_hinh):
	"""THUẦN: (giá vào, giá ra) theo tên mô hình, None nếu chưa có trong bảng."""
	k = _khop(GIA, mo_hinh)
	return GIA[k] if k else None


def he_so_doc_cache(mo_hinh):
	"""THUẦN: hệ số giá đọc cache so với giá vào, theo mô hình (v874)."""
	k = _khop(HE_SO_DOC_CACHE_RIENG, mo_hinh)
	return HE_SO_DOC_CACHE_RIENG[k] if k else HE_SO_DOC_CACHE


def _so(v):
	try:
		n = int(v or 0)
	except (TypeError, ValueError):
		return 0
	return n if n > 0 else 0


def doc_usage(usage):
	"""THUẦN: các số token từ khối usage của câu trả lời (thiếu thì 0)."""
	u = usage if isinstance(usage, dict) else {}
	return {
		"vao": _so(u.get("input_tokens")),
		"ra": _so(u.get("output_tokens")),
		"doc_cache": _so(u.get("cache_read_input_tokens")),
		"ghi_cache": _so(u.get("cache_creation_input_tokens")),
		# v874: phần ghi cache TTL 1 giờ (usage.cache_creation.ephemeral_1h_input_tokens), nằm TRONG ghi_cache.
		"ghi_cache_1h": _so((u.get("cache_creation") if isinstance(u.get("cache_creation"), dict) else {})
			.get("ephemeral_1h_input_tokens")),
	}


def tinh_usd(mo_hinh, usage):
	"""THUẦN: số USD của một lần gọi; None nếu mô hình chưa có giá."""
	g = gia_cua(mo_hinh)
	if g is None:
		return None
	t = doc_usage(usage)
	vao, ra = g
	gio = min(t["ghi_cache_1h"], t["ghi_cache"])
	usd = (t["vao"] * vao + t["doc_cache"] * vao * he_so_doc_cache(mo_hinh)
		+ (t["ghi_cache"] - gio) * vao * HE_SO_GHI_CACHE + gio * vao * HE_SO_GHI_CACHE_1H
		+ t["ra"] * ra) / 1000000.0
	return round(usd, 6)


def tran_hieu_luc(bat, tran):
	"""THUẦN: trần USD đang áp, hoặc None nếu không áp.

	Công tắc tắt thì không áp, dù ô số có giá trị. Bật mà ô số trống hay âm thì không áp (chưa
	khai đủ). Bật với 0 là giám đốc CHỌN chặn mọi việc không ưu tiên: giữ 0, không thay mặc định."""
	if not bat:
		return None
	if tran is None or tran == "":
		return None
	try:
		t = float(tran)
	except (TypeError, ValueError):
		return None
	return t if t >= 0 else None


# v923: trần mặc định bật một lần trên site chưa từng đặt trần (bản vá v923_bat_tran_ai).
TRAN_MAC_DINH = 5.0


def can_bat_mac_dinh(bat, tran):
	"""THUẦN: bản vá v923 có bật trần mặc định không. Chỉ khi trần đang TẮT và ô số chưa từng điền
	(trống hay 0 của mặc định doctype). Giám đốc đã đặt số rồi tự tắt (ô số > 0) thì giữ nguyên lựa
	chọn đó; trần đang bật thì không đụng."""
	try:
		if int(float(bat or 0)):
			return False
	except (TypeError, ValueError):
		return False
	if tran is None or str(tran).strip() == "":
		return True
	try:
		return float(tran) == 0
	except (TypeError, ValueError):
		return False


def bi_chan(viec, da_chi, tran):
	"""THUẦN: câu báo nếu lần gọi này bị chặn vì trần, chuỗi rỗng nếu được gọi.

	tran là kết quả tran_hieu_luc (None = không áp). v923: việc tự chạy (TU_DONG) dừng ở
	MUC_TU_DONG phần trăm của trần để chừa phần cho việc người bấm; việc khác dừng ở đủ trần."""
	ma = ma_viec(viec)
	if tran is None or ma in UU_TIEN:
		return ""
	tu_dong = ma in TU_DONG
	muc = tran * MUC_TU_DONG / 100.0 if tu_dong else tran
	if float(da_chi or 0) < muc:
		return ""
	if tu_dong:
		return ("Hôm nay máy đã dùng %s USD cho AI, tới %d%% trần %s USD giám đốc đặt. %s tự chạy tạm "
			"dừng tới ngày mai để chừa phần cho việc người bấm; Sales trả lời tay. Giám đốc nâng trần ở màn "
			"Hôm nay của giám đốc, mục Chi phí AI." % (chu_usd(da_chi), MUC_TU_DONG, chu_usd(tran), TEN_VIEC[ma]))
	return ("Hôm nay máy đã dùng %s USD cho AI, chạm trần %s USD giám đốc đặt. %s tạm dừng tới "
		"ngày mai. Giám đốc nâng trần ở màn Hôm nay của giám đốc, mục Chi phí AI."
		% (chu_usd(da_chi), chu_usd(tran), TEN_VIEC[ma]))


def chu_usd(v):
	"""THUẦN: số USD viết kiểu Việt Nam, hai số lẻ (1,84)."""
	try:
		return ("%.2f" % float(v or 0)).replace(".", ",")
	except (TypeError, ValueError):
		return "0,00"


def tom_tat(dong, tran):
	"""THUẦN: gom các lần gọi trong ngày theo việc cho màn.

	dong: [{viec, usd}] (usd None = mô hình chưa có giá). Trả tổng, theo việc (tốn nhất lên đầu),
	phần trăm trần và màu chip."""
	theo = {}
	tong, chua_gia = 0.0, 0
	for r in dong or []:
		v = ma_viec(r.get("viec"))
		x = theo.setdefault(v, {"ma": v, "ten": TEN_VIEC[v], "usd": 0.0, "luot": 0, "chua_gia": 0})
		x["luot"] += 1
		if r.get("usd") is None:
			x["chua_gia"] += 1
			chua_gia += 1
			continue
		x["usd"] = round(x["usd"] + float(r.get("usd") or 0), 6)
		tong += float(r.get("usd") or 0)
	viec = sorted(theo.values(), key=lambda x: (-x["usd"], -x["luot"], x["ten"]))
	phan_tram = None
	if tran is not None:
		phan_tram = 100 if tran <= 0 else int(round(100.0 * tong / tran))
	if phan_tram is None:
		mau, chip = "x", "Chưa đặt trần"
	elif phan_tram >= 100:
		mau, chip = "r", "Chạm trần"
	elif phan_tram >= MUC_BAO:
		mau, chip = "y", "%d%% trần" % phan_tram
	else:
		mau, chip = "g", "%d%% trần" % phan_tram
	return {"tong": round(tong, 6), "luot": sum(x["luot"] for x in viec), "chua_gia": chua_gia,
		"viec": viec, "tran": tran, "phan_tram": phan_tram, "mau": mau, "chip": chip}
