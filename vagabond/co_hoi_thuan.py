"""v818 #760 phần nền + M01 + M02: cơ hội bán hàng tự tìm từ dữ liệu sẵn có. THUẦN, không chạm Frappe.

Anh Việt chọn 14/12/2026 trên thẻ quyết định: một PR gồm phần nền (chế độ Tắt hay Mô phỏng
cho từng quy tắc, dừng khẩn, nhật ký, trần liên hệ, chống trùng), M01 theo hướng B (chỉ dùng
dữ liệu đã có, không ghi thêm giỏ dở) và màn Hôm nay. Chỉ chạy mô phỏng: máy KHÔNG gửi gì cho
khách. Chế độ "Tự chạy" chưa mở, muốn mở phải có PR riêng và anh duyệt chính sách.

Ba nguồn của M01 (đều là bản ghi đã có trên site):
  - m01_chat: hội thoại đã tới Lên đơn hoặc Thanh toán (hay trợ lý xếp "Chốt đơn"), tiệm nhắn
    sau cùng rồi khách im quá số giờ cài đặt. Khách nhắn sau cùng là lượt Sales trả lời, không
    phải khách bỏ dở, nên không tính (gồm cả khách gửi ảnh chuyển khoản chờ xác minh).
  - m01_form: form đặt bánh khách đã mở mà hết hạn vẫn chưa gửi.
  - m01_web: đơn web bị hệ thống từ chối (Pancake từ chối...).

Lý do chỉ lấy từ tín hiệu ghi rõ (mã lỗi của đơn web). Không có tín hiệu thì "Chưa rõ": không
suy lý do từ im lặng (#760 M01).
"""

import datetime
import json
import re
import unicodedata

QUY_TAC = {
	"m01_chat": {"ten": "Chat khách chưa chốt", "nguon": "Chat",
		"mo_ta": "Chat đã tới Lên đơn hoặc Thanh toán, tiệm nhắn sau cùng, khách im quá số giờ đã cài."},
	"m01_form": {"ten": "Form khách mở rồi bỏ", "nguon": "Form khách",
		"mo_ta": "Khách đã mở form đặt bánh nhưng form hết hạn mà chưa gửi."},
	"m01_web": {"ten": "Đơn web bị từ chối", "nguon": "Đơn web",
		"mo_ta": "Khách đặt trên web nhưng hệ thống bán hàng từ chối đơn, khách chưa có đơn khác."},
}
# Ô Cài đặt (Vagabond Settings) giữ chế độ của từng quy tắc.
O_CHE_DO = {"m01_chat": "co_hoi_chat", "m01_form": "co_hoi_form", "m01_web": "co_hoi_web"}
NGUON = tuple(v["nguon"] for v in QUY_TAC.values())

TAT, MO_PHONG, TU_CHAY = "Tắt", "Mô phỏng", "Tự chạy"
# Tự chạy chưa mở: chế độ hợp lệ chỉ gồm hai giá trị dưới. Ca kiểm chốt điều này.
CHE_DO = (TAT, MO_PHONG)

MO, TU_DONG, DA_XU_LY, BO_QUA = "Mở", "Đã tự đóng", "Đã xử lý", "Bỏ qua"
TRANG_THAI = (MO, TU_DONG, DA_XU_LY, BO_QUA)
# Chữ trên chip và màu (g xanh xong, y vàng chờ, r đỏ cần xử, x xám).
CHU_TT = {MO: ("Cần xử lý", "r"), TU_DONG: ("Tự đóng", "g"), DA_XU_LY: ("Đã xử lý", "g"), BO_QUA: ("Bỏ qua", "x")}

LY_DO = {"het_banh": "Hết bánh", "khong_kip": "Không kịp giờ nhận", "phi": "Phí hoặc vùng giao",
	"loi": "Lỗi hệ thống", "chua_ro": "Chưa rõ"}
# Mã lý do đơn web (don_web, don_hang) sang lý do cơ hội. Mã không có ở đây là Chưa rõ.
LY_DO_WEB = {
	"pancake_tu_choi": "loi", "pancake_loi_may_chu": "loi", "pancake_mat_phan_hoi": "loi",
	"pancake_tra_ve_la": "loi", "khong_ro_ma_don": "loi", "khong_gui_duoc": "loi",
	"het_hang": "het_banh", "het_hang_mua_vu": "het_banh", "ngoai_vung_giao": "phi",
}
MUC = ("Cao", "Vừa", "Thấp")

KET_QUA_XU_LY = ("Đã chốt đơn", "Khách chưa mua", "Không liên hệ được")
LY_DO_BO_QUA = ("Không phải khách mua", "Đã xử lý ở kênh khác", "Khách đang khiếu nại", "Trùng việc khác")

GIAI_DOAN_CHOT = ("Lên đơn", "Thanh toán")
GIO_IM_MAC_DINH = 4
TRAN_MAC_DINH = 2  # lần liên hệ tối đa một khách trong 7 ngày, gộp mọi chiến dịch
CUA_SO_GIO = 72  # chỉ xét sự kiện trong 72 giờ gần nhất: dữ liệu cũ không kích hoạt
# v1214 (anh Việt 29/12/2026 hỏi "khách chưa chốt thì phải xử lý sao"): màn đếm 160 khách mà phần lớn đã trả tiền
# hoặc đã quá giờ kênh cho nhắn. Đọc tin TIỆM gửi trong chừng này giờ trước lúc khách im để biết đã trả tiền chưa.
GIO_DOC_TIN = 72
# Mã đơn web huỷ bên Pancake (doi_chieu_don_web.LY_DO_HUY): Sales hoặc khách huỷ, không phải hệ thống từ chối.
MA_NGUOI_HUY = ("pancake_da_huy",)
GIO_GUI = (8, 21)  # khung giờ được liên hệ, giờ Việt Nam


def ngay_gio(v):
	"""datetime từ datetime hay chuỗi 'YYYY-MM-DD HH:MM:SS'; sai dạng thì None."""
	if isinstance(v, datetime.datetime):
		return v
	if isinstance(v, datetime.date):
		return datetime.datetime(v.year, v.month, v.day)
	s = str(v or "").strip().replace("T", " ")
	if not s:
		return None
	for dang in ("%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
		try:
			return datetime.datetime.strptime(s[:26], dang)
		except ValueError:
			continue
	return None


def che_do(v):
	"""Chế độ hợp lệ; giá trị lạ (kể cả "Tự chạy") về Tắt."""
	v = (v or "").strip()
	return v if v in CHE_DO else TAT


def so_nguyen(v, mac_dinh):
	"""Ô số người điền tay: trống là mặc định, 0 là giá trị đã chọn (đọc bằng is None)."""
	if v is None or (isinstance(v, str) and not v.strip()):
		return mac_dinh
	try:
		n = int(v)
	except (TypeError, ValueError):
		return mac_dinh
	return n if n >= 0 else mac_dinh


def doc_json(v, mac_dinh):
	if isinstance(v, (dict, list)):
		return v
	try:
		x = json.loads(v or "")
	except (TypeError, ValueError):
		return mac_dinh
	return x if isinstance(x, type(mac_dinh)) else mac_dinh


def moc_xet(bay_gio, bat_luc):
	"""Sự kiện trước mốc này không tạo cơ hội: trễ hơn giữa lúc bật quy tắc và 72 giờ trước."""
	moc = bay_gio - datetime.timedelta(hours=CUA_SO_GIO)
	b = ngay_gio(bat_luc)
	return max(moc, b) if b else None


def doi_che_do(moc_cu, quy_tac, cu, moi, bay_gio):
	"""Ghi mốc bật khi một quy tắc đi từ Tắt sang chế độ khác. THUẦN, trả dict mốc mới.

	Bật lại sau khi tắt thì mốc dời tới lúc bật lại, để chat im trong lúc tắt không bật lên một loạt."""
	moc = dict(moc_cu or {})
	if che_do(cu) == TAT and che_do(moi) != TAT:
		moc[quy_tac] = bay_gio.strftime("%Y-%m-%d %H:%M:%S")
	return moc


def khoa(quy_tac, nguon, su_kien_luc):
	"""Khoá chống trùng: một quy tắc, một bản ghi nguồn, một sự kiện. Quét lại không đổi khoá."""
	t = ngay_gio(su_kien_luc)
	return "%s:%s:%s" % (quy_tac, nguon, t.strftime("%Y%m%d%H%M%S") if t else "0")


def chuan_sdt(s):
	"""Số điện thoại Việt Nam về dạng 0xxxxxxxxx; không đủ số thì chuỗi rỗng."""
	d = re.sub(r"\D", "", str(s or ""))
	if d.startswith("84") and len(d) >= 11:
		d = "0" + d[2:]
	return d if re.match(r"^0\d{9}$", d) else ""


# ---------------------------------------------------------------- M01: nhận diện


def chat_chua_chot(ht, bay_gio, gio_im, moc):
	"""Hội thoại có là cơ hội chưa chốt không. Trả (đúng, su_kien_luc).

	Sự kiện là lúc tiệm nhắn sau cùng: khách im từ đó."""
	if not moc or int(ht.get("luu_tru") or 0):
		return False, None
	gd, loai = ht.get("giai_doan") or "", ht.get("loai_chat") or ""
	if gd == "Đã nhận" or loai == "Khiếu nại":
		return False, None
	if gd not in GIAI_DOAN_CHOT and loai != "Chốt đơn":
		return False, None
	if (ht.get("tin_cuoi_chieu") or "") != "Ra":
		return False, None
	luc = ngay_gio(ht.get("tin_cuoi_luc"))
	if not luc or luc < moc or luc > bay_gio - datetime.timedelta(hours=gio_im):
		return False, None
	return True, luc


def form_bo_do(f, bay_gio, moc):
	"""Form khách đã mở rồi hết hạn mà chưa gửi. Sự kiện là lúc hết hạn."""
	if not moc or (f.get("trang_thai") or "") != "Chờ khách điền" or not f.get("mo_luc"):
		return False, None
	het = ngay_gio(f.get("het_han"))
	if not het or het > bay_gio or het < moc:
		return False, None
	return True, het


def web_bi_tu_choi(d, moc):
	"""Đơn web Đã huỷ vì một mã lý do đã ghi (không tính đơn Sales tự huỷ tay, ly_do trống)."""
	if not moc or (d.get("trang_thai") or "") != "Da huy":
		return False, None
	ma = (d.get("ly_do") or "").strip()
	if not ma or ma in MA_NGUOI_HUY:
		return False, None
	luc = ngay_gio(d.get("modified")) or ngay_gio(d.get("creation"))
	if not luc or luc < moc:
		return False, None
	return True, luc


def ly_do_web(ma):
	return LY_DO_WEB.get((ma or "").strip(), "chua_ro")


def muc_tin_cay(quy_tac, x):
	"""Mức tin cậy rằng đây là khách thật sự muốn mua mà chưa xong."""
	if quy_tac == "m01_chat":
		return "Cao" if (x.get("giai_doan") or "") == "Thanh toán" else "Vừa"
	if quy_tac == "m01_web":
		return "Cao" if ly_do_web(x.get("ly_do")) != "chua_ro" else "Vừa"
	return "Vừa"


def tao_co_hoi(quy_tac, x, su_kien_luc, bay_gio):
	"""Các ô của một cơ hội mới từ bản ghi nguồn x. Giá trị ước tính chỉ có khi nguồn ghi số tiền
	(đơn web); không có thì để trống, không ghi 0."""
	gia, nguon_gia = None, ""
	if quy_tac == "m01_web" and x.get("tien_banh") not in (None, ""):
		try:
			gia = float(x.get("tien_banh"))
			nguon_gia = "Tiền bánh của đơn web"
		except (TypeError, ValueError):
			gia = None
	ly_do = ly_do_web(x.get("ly_do")) if quy_tac == "m01_web" else "chua_ro"
	return {
		"khoa": khoa(quy_tac, x.get("name"), su_kien_luc),
		"quy_tac": quy_tac,
		"nguon": QUY_TAC[quy_tac]["nguon"],
		"doi_tuong": x.get("name"),
		"khach": x.get("khach") or "",
		"ten_khach": (x.get("ten_hien") or x.get("ho_ten") or x.get("ten_khach") or "")[:140],
		"sdt": chuan_sdt(x.get("sdt") or x.get("dien_thoai")),
		"hoi_thoai": x.get("hoi_thoai") or (x.get("name") if quy_tac == "m01_chat" else "") or "",
		"kenh": x.get("kenh") or "",
		"sales": x.get("sales") or "",
		"ly_do": ly_do,
		"muc_tin_cay": muc_tin_cay(quy_tac, x),
		"gia_tri_uoc_tinh": gia,
		"nguon_gia_tri": nguon_gia,
		"trang_thai": MO,
		"su_kien_luc": ngay_gio(su_kien_luc).strftime("%Y-%m-%d %H:%M:%S"),
		"mo_luc": bay_gio.strftime("%Y-%m-%d %H:%M:%S"),
	}


# ---------------------------------------------------------------- tự đóng


def xet_dong(ch, th):
	"""Cơ hội đang Mở có tự đóng không. th: tín hiệu máy chủ đọc SAU sự kiện của cơ hội:
	  da_mua: khách có hoá đơn hay đơn mới (mọi kênh); cho_tien: đơn đang chờ xác minh tiền;
	  nguon_doi: chữ lý do nguồn không còn đủ điều kiện (đã nhận, lưu trữ, khiếu nại, có tin mới).
	Trả (trạng thái mới, kết quả) hoặc None."""
	if (ch.get("trang_thai") or MO) != MO:
		return None
	if th.get("da_mua"):
		return TU_DONG, "Khách đã mua"
	if th.get("cho_tien"):
		return TU_DONG, "Đơn đang chờ xác minh tiền"
	if th.get("nguon_doi"):
		return TU_DONG, "Hết điều kiện: " + th["nguon_doi"]
	return None


def nguon_chat_doi(ch, ht):
	"""Hội thoại của cơ hội chat còn đủ điều kiện không; trả chữ lý do nếu không."""
	if not ht:
		return "không còn hội thoại"
	if int(ht.get("luu_tru") or 0):
		return "hội thoại đã lưu trữ"
	if (ht.get("giai_doan") or "") == "Đã nhận":
		return "đơn đã nhận"
	if (ht.get("loai_chat") or "") == "Khiếu nại":
		return "khách đang khiếu nại"
	# So tới giây: lúc sự kiện lưu tới giây, còn ô Datetime của Frappe giữ cả phần triệu giây
	# (bench #781 bắt: cùng một tin mà bị coi là "tin mới").
	moi = ngay_gio(ht.get("tin_cuoi_luc"))
	cu = ngay_gio(ch.get("su_kien_luc"))
	if moi and cu and moi.replace(microsecond=0) > cu.replace(microsecond=0):
		return "hội thoại có tin mới"
	return ""


_SO_TIEN = r"\d[\d.,]*\s*(?:đồng|đ|₫|vnđ|vnd|k)\b"
# Tin tự động ghi số tiền chen giữa: "đã nhận 780.000 đ thanh toán cho đơn hàng" (tin_tu_dong_thuan, mẫu nhan_tien).
_DA_NHAN_TIEN = re.compile(r"thanh toán thành công|đã nhận (?:được |đủ )?(?:" + _SO_TIEN + r"|(?:thanh toán|chuyển khoản|tiền)\b)")
_BAO_HUY = re.compile(r"(?:đơn hàng|đơn)\b[^.!?\n]{0,60} đã được h(?:uỷ|ủy)\b")
_BAO_LEN_DON = re.compile(r"xin xác nhận đơn hàng")
_XIN_TIEN = re.compile(r"link (?:để )?thanh toán|thông tin thanh toán|phiếu đặt bánh đã điền|quét mã|mã qr|thanh toán cho đơn hàng|tổng đơn|tổng tiền|số tài khoản")
_CHUA_CHAC = re.compile(r"(?:chưa|khi|nếu|đang chờ)[^.!?,;\n]{0,20}$")


def _bao_da_nhan_tien(chu):
	"""Câu này báo tiền ĐÃ về, không phải "chưa nhận được", "sau khi thanh toán thành công"."""
	return any(not _CHUA_CHAC.search(chu[:m.start()]) for m in _DA_NHAN_TIEN.finditer(chu))


# Khách hỏi mua tiếp sau khi lần trước đã xong: là lần mua mới, đơn cũ và tiền cũ không còn nói gì về nó.
_MUA_TIEP = re.compile(
	r"(?:đặt|mua|lấy|làm) (?:thêm|tiếp|nữa)|thêm (?:\d+|một|hai|cái|bánh|hộp|ổ)\b(?! (?:phút|tiếng|giờ|ngày))"
	r"|muốn (?:đặt|mua)(?! lại (?:giờ|lịch|địa chỉ))|(?:đặt|mua|lấy) lại(?! (?:giờ|lịch|địa chỉ|tiền|hoá đơn|hóa đơn))"
	r"|đặt (?:\d+|một|bánh|hộp|ổ)\b|còn bánh|bao nhiêu(?! (?:phút|tiếng|giờ|ngày|hôm|lâu|km|cây|nữa))|giá sao|xin giá")
# "Hôm qua mình đặt 2 hộp", "đã mua thêm": kể lại lần cũ, không phải lần mới.
_KE_LAI = re.compile(r"(?:^|\W)(?:đã|vừa|mới|hôm qua|hồi nãy|lúc nãy)[^.!?,;\n]{0,12}$")


def _hoi_mua_tiep(chu):
	"""Khách đang hỏi mua lần mới, không phải hỏi giờ giao ("còn bao nhiêu phút nữa") hay kể lại đơn cũ."""
	return any(not (m[0][:3] in ("đặt", "mua", "lấy", "làm") and _KE_LAI.search(chu[:m.start()])) for m in _MUA_TIEP.finditer(chu))


GIO_GUI_LINK = 2  # link thanh toán gửi trong chừng này giờ sau khi lên đơn là link của chính đơn đó


def da_mua_xong(tin, don=()):
	"""Lần mua gần nhất trong đoạn chat đã xong chưa. THUẦN.

	tin: [{chieu, nguon, noi_dung, trang_thai, luc}] theo thời gian, tới lúc khách im; don: lúc lên của các đơn còn hiệu lực.
	Đi theo thời gian, sự kiện SAU thắng (Codex #1232: khách mua lần hai trong cùng hội thoại vẫn là cơ hội mới):
	  - có đơn, hoặc tiệm báo đã nhận tiền: xong;
	  - tiệm xin tiền sau khi đã nhận tiền, hoặc khách hỏi mua tiếp: lại chưa xong. Link gửi ngay sau khi lên đơn là của đơn đó.
	  - tiệm báo huỷ đơn mà không còn đơn nào hiệu lực: chưa xong.
	Bỏ tin trợ lý (không xác nhận được tiền), tin gửi lỗi, và lời khách tự nói đã chuyển: phải có tiệm xác nhận."""
	viec = [(ngay_gio(l), 0, None) for l in don or () if ngay_gio(l)]
	cuoi = datetime.datetime.min
	for t in tin or ():
		cuoi = ngay_gio(t.get("luc")) or cuoi
		viec.append((cuoi, 1, t))
	xong, len_don, co_don = False, None, False
	for luc, _loai, t in sorted(viec, key=lambda v: v[:2]):
		if t is None:
			xong, len_don, co_don = True, luc, True
			continue
		chu = unicodedata.normalize("NFC", str(t.get("noi_dung") or "")).lower()
		if (t.get("chieu") or "") == "Vào":
			if _hoi_mua_tiep(chu):
				xong, len_don = False, None
			continue
		if (t.get("chieu") or "") != "Ra" or (t.get("nguon") or "") == "Trợ lý" or (t.get("trang_thai") or "") in ("Chờ duyệt", "Lỗi", "Đã bỏ"):
			continue
		if _BAO_HUY.search(chu):
			xong = xong and co_don  # tiền đã nhận là của đơn vừa huỷ; còn đơn khác hiệu lực thì vẫn là đã mua
		elif _BAO_LEN_DON.search(chu):
			pass  # tin gửi lại khi sửa đơn: đã có đơn trong `don` nói thay
		elif _bao_da_nhan_tien(chu):
			xong, len_don = True, None
		elif _XIN_TIEN.search(chu) and not (len_don and luc - len_don <= datetime.timedelta(hours=GIO_GUI_LINK)):
			xong = False
	return xong


# ---------------------------------------------------------------- kiểm trước khi liên hệ


def kiem_truoc_gui(ch, ho_so, so_lien_he_7_ngay, tran, co_khieu_nai, co_don_moi, gio, trong_cua_so):
	"""Liên hệ khách lúc này có được không. Chạy ngay trước khi gửi (ở bản này chỉ mô phỏng).

	ho_so: dict Hồ sơ CRM (dy_zalo, dy_goi, khong_quang_cao) hoặc None.
	Trả {"duoc": bool, "ly_do": chữ, "kenh": chữ}. "Chờ tới giờ" không phải bỏ qua."""
	if not (ch.get("khach") or ch.get("sdt")):
		return {"duoc": False, "ly_do": "Chưa biết khách là ai", "kenh": ""}
	if co_don_moi:
		return {"duoc": False, "ly_do": "Khách đã có đơn mới", "kenh": ""}
	if co_khieu_nai:
		return {"duoc": False, "ly_do": "Khách đang khiếu nại", "kenh": ""}
	hs = ho_so or {}
	if int(hs.get("khong_quang_cao") or 0):
		return {"duoc": False, "ly_do": "Khách trong danh sách không nhận tin", "kenh": ""}
	if (hs.get("dy_zalo") or "") == "Từ chối" or (hs.get("dy_goi") or "") == "Từ chối":
		return {"duoc": False, "ly_do": "Khách đã từ chối nhận tin", "kenh": ""}
	if int(so_lien_he_7_ngay or 0) >= int(tran):
		return {"duoc": False, "ly_do": "Đã chạm trần %d lần liên hệ trong 7 ngày" % int(tran), "kenh": ""}
	if ch.get("quy_tac") == "m01_chat":
		if not trong_cua_so:
			return {"duoc": False, "ly_do": "Hết cửa sổ trả lời của kênh chat", "kenh": ""}
		kenh = "Nhắc trong chat"
	elif (hs.get("dy_zalo") or "") == "Đồng ý":
		kenh = "Tin Zalo"
	elif (hs.get("dy_goi") or "") == "Đồng ý":
		kenh = "Sales gọi điện"
	else:
		return {"duoc": False, "ly_do": "Khách chưa đồng ý nhận tin", "kenh": ""}
	if not (GIO_GUI[0] <= int(gio) < GIO_GUI[1]):
		return {"duoc": True, "ly_do": "Chờ tới giờ liên hệ (8:00 tới 21:00)", "kenh": kenh}
	return {"duoc": True, "ly_do": "", "kenh": kenh}


def hanh_dong(kq, che_do_qt):
	"""Chữ hành động hiện trên màn. Mô phỏng thì nói rõ máy KHÔNG gửi."""
	if not kq.get("duoc"):
		return "Bỏ qua: " + kq.get("ly_do", "")
	chu = kq.get("kenh") or "Liên hệ"
	if kq.get("ly_do"):
		chu += " (" + kq["ly_do"] + ")"
	if che_do(che_do_qt) == MO_PHONG:
		return "Mô phỏng, chưa gửi: " + chu
	return chu


# ---------------------------------------------------------------- màn Hôm nay


KHOANG = {"hom_nay": 0, "7_ngay": 6, "30_ngay": 29}


def trong_khoang(mo_luc, khoang, bay_gio):
	t = ngay_gio(mo_luc)
	if not t:
		return False
	lui = KHOANG.get(khoang, 6)
	return t.date() >= (bay_gio.date() - datetime.timedelta(days=lui))


def loc_hom_nay(dong, tt, nguon, khoang, tim, bay_gio):
	"""Lọc và xếp: Cần xử lý trước, trong đó mức Cao trước, giá trị ước tính lớn trước, mới trước."""
	from vagabond.bo_loc_thuan import khop_loc

	tu = re.sub(r"\s+", " ", (tim or "").strip().lower())
	ra = []
	for r in dong or []:
		if not trong_khoang(r.get("mo_luc"), khoang, bay_gio):
			continue
		if not khop_loc(tt, r.get("trang_thai")) or not khop_loc(nguon, r.get("nguon")):
			continue
		c = " ".join(str(r.get(k) or "") for k in ("ten_khach", "sdt", "nguon", "ly_do_chu", "hanh_dong", "ket_qua")).lower()
		if tu and tu not in re.sub(r"\s+", " ", c):
			continue
		ra.append(r)
	muc = {m: i for i, m in enumerate(MUC)}

	def khoa_xep(r):
		mo = r.get("trang_thai") == MO
		t = ngay_gio(r.get("mo_luc")) or datetime.datetime.min
		return (0 if mo else 1, muc.get(r.get("muc_tin_cay"), 9), -(r.get("gia_tri_uoc_tinh") or 0), -t.timestamp() if t != datetime.datetime.min else 0)

	ra.sort(key=khoa_xep)
	return ra


def dem(dong, khoa_cot, thu_tu):
	"""Đếm theo một cột, giữ thứ tự đã định, có cả mục 0 để chip không nhảy chỗ."""
	so = {t: 0 for t in thu_tu}
	for r in dong or []:
		v = r.get(khoa_cot)
		if v in so:
			so[v] += 1
	return [{"t": t, "so": so[t]} for t in thu_tu]


def tong_ket(dong):
	"""Số đo theo #760 nghiệm thu 3: tự xử lý, nhân viên phải chạm trên 100 cơ hội."""
	n = len(dong or [])
	tu = sum(1 for r in dong or [] if r.get("trang_thai") == TU_DONG)
	cham = sum(1 for r in dong or [] if r.get("trang_thai") in (DA_XU_LY, BO_QUA))
	chot = sum(1 for r in dong or [] if r.get("ket_qua") in ("Khách đã mua", "Đã chốt đơn"))
	return {"tong": n, "tu_dong": tu, "nhan_vien": cham, "da_mua": chot,
		"cham_tren_100": round(cham * 100.0 / n, 1) if n else None}


def quet_tre(lan_quet, bay_gio, phut=45):
	"""Lượt quét cuối quá cũ (máy chủ không chạy lịch) thì màn báo. Chưa quét lần nào cũng báo."""
	t = ngay_gio((lan_quet or {}).get("luc"))
	return (not t) or (bay_gio - t) > datetime.timedelta(minutes=phut)


def them_nhat_ky(nk, luc, viec, nguoi=""):
	"""Một dòng nhật ký cơ hội (JSON list), giữ 30 dòng cuối."""
	ds = doc_json(nk, [])
	ds.append({"luc": luc.strftime("%Y-%m-%d %H:%M:%S"), "viec": viec, "nguoi": nguoi or ""})
	return json.dumps(ds[-30:], ensure_ascii=False)
