# -*- coding: utf-8 -*-
"""v1335 Skill trả lời khách cho AI trong Madeleine (Chat tư vấn khách), phần THUẦN (không chạm Frappe).

Anh Việt 01/01/2027: Sales không dùng câu AI soạn, "phải làm skill rồi nạp vào cho model AI ở trong chat".
Đo trên site 27/12/2026 tới 01/01/2027: câu AI dài gấp ba câu Sales gõ, hỏi dồn ba bốn ý, và phần lớn là
câu hẹn suông ("em kiểm với bếp rồi báo lại") trong khi Sales trả lời thẳng.

Skill nằm ở skill_tra_loi_khach.md (rút từ cách Sales nhắn, không có dữ liệu khách), nạp vào CẢ HAI chỗ dùng AI:
câu soạn sẵn (hop_thu_tro_ly.luat) và câu hỏi thiếu của Gợi ý cho Sales (hop_thu_goi_y.doc_mot). Cùng công tắc
tl_tu_lieu_moi với trí nhớ khách, không thêm công tắc. Giống từng byte giữa các lượt nên đọc được cache."""

import os
import re
import unicodedata

from vagabond import goi_y_sales_thuan as G

TEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "skill_tra_loi_khach.md")
_NHO = {}


# v1385: mục D (cách nói của ngành xa xỉ). Tách được để bộ đề chấm hai bản cạnh nhau.
MUC_D = "\nD. CÁCH NÓI ĐỂ KHÁCH THÍCH"


def _tep():
	if "chu" not in _NHO:
		with open(TEP, encoding="utf-8") as f:
			_NHO["chu"] = f.read().strip()
	return _NHO["chu"]


def muc_d():
	"""THUẦN: (lời dẫn khoá, [ý gốc], phần khoá cuối) của mục D trong tệp."""
	from vagabond import cach_noi_thuan as C

	return C.tach(_tep().split(MUC_D, 1)[1])


def skill(bo_d=False, y=None):
	"""Chữ skill, đọc tệp một lần cho mỗi tiến trình. bo_d: bỏ mục D, chỉ bộ đề dùng để so hai bản.
	y: các ý "Cách nói với khách" tiệm đang dùng (cach_noi.dang_dung); None là dùng ý gốc trong tệp, danh sách
	rỗng là tiệm đã bỏ hết ý. Lời dẫn và phần KHÔNG BAO GIỜ luôn lấy từ tệp, không sửa được trên app."""
	from vagabond import cach_noi_thuan as C

	dau = _tep().split(MUC_D, 1)[0].strip()
	if bo_d:
		return dau
	if y is None:
		return _tep()
	dan, _goc, khoa = muc_d()
	return dau + "\n" + MUC_D + C.ghep(dan, y, khoa)


def cho_goi_y(y=None):
	"""Khối nối vào lời dặn Gợi ý cho Sales: chỉ áp cho câu chèn được của việc hoi_thieu."""
	return ("\nCâu \"cau\" của việc hoi_thieu viết đúng theo skill dưới đây (skill nhắc tới \"tra_loi\" là nói câu này; "
		"không thêm khoá can_tra hay khoá nào khác vào JSON):\n" + skill(y=y) + "\n")


# ---------------------------------------------------------------- tin không có chữ
_RE_NHAN = re.compile(r"^\[(Ảnh|Nhãn dán|Tệp đính kèm|Tin khác|Vị trí)\]$")


def chi_co_tep(tin):
	"""THUẦN: mọi tin khách từ sau tin tiệm cuối đều không có chữ (ảnh, nhãn dán, tệp): AI không xem được nên
	không gọi, chờ Sales xem. tin: [{chieu, noi_dung}] cũ trước."""
	cuoi = []
	for x in reversed(list(tin or [])):
		if x.get("chieu") != "Vào":
			break
		cuoi.append(str(x.get("noi_dung") or "").strip())
	return bool(cuoi) and all(not c or _RE_NHAN.match(c) for c in cuoi)


# ---------------------------------------------------------------- câu hẹn suông
# Câu chỉ hẹn đi kiểm rồi báo lại. Câu xin khách thông tin ("cho em xin địa chỉ để em kiểm tra") không phải.
RE_HEN_KHACH = re.compile(r"\b(em|sales|the vagabond|bo phan)\b.*\b(kiem|hoi|check|chuyen|nho|doi chieu|xem lai)\b.*"
	r"\b(bao|xac nhan|phan hoi|tra loi|nhan lai|ho tro)\b|\bsales se\b|\b(check|confirm)\b.*\b(let you know|get back|confirm)\b"
	r"|\bour sales team\b")
RE_XIN_KHACH = re.compile(r"\bxin (so|dia|ten|ma|anh|ngay|gio|them|email|noi|size|hinh|thong tin|link|sdt)\b|\bcho em (biet|hoi|xin)\b|\bcould you\b|\bplease\b")
RE_CHAO_KHACH = re.compile(r"^(da )?((em|the vagabond) )?(chao|cam on|xin loi|vang|hi|hello|thank)\b")
# Chủ đề mà việc đi kiểm tra chính là câu trả lời khách đang chờ: giữ nguyên.
CHU_DE_GIU = ("khieu_nai", "hoi_don", "thanh_toan")
_RE_DI_UNG = re.compile(r"\b(di ung|thanh phan|gluten|allerg\w*)\b")
DAU_CAU_KHACH = ("Chị", "Anh", "Quý", "Bánh", "Em", "Với", "Hiện", "Nếu", "Mẫu", "Ngày", "Cho")


def _tach(chu):
	return [s for s in re.split(r"(?<=[.!?])\s+|\n+", str(chu or "").strip()) if s.strip()]


def bo_cau_hen(chu, chu_de=""):
	"""THUẦN: bỏ câu hẹn suông khỏi câu soạn. Trả (chữ còn lại, đã bỏ hay không). Còn lại chỉ câu chào, cảm ơn
	thì trả rỗng: Sales không phải đọc một câu không nói gì. Không đổi một chữ nào của câu không dính."""
	chu = str(chu or "").strip()
	if chu_de in CHU_DE_GIU or _RE_DI_UNG.search(G.bo_dau(chu)):
		return chu, False
	cau = _tach(chu)
	giu = [s for s in cau if "?" in s or RE_XIN_KHACH.search(G.bo_dau(s)) or not RE_HEN_KHACH.search(G.bo_dau(s))]
	if len(giu) == len(cau):
		return chu, False
	if all(RE_CHAO_KHACH.match(G.bo_dau(s)) and "?" not in s and not RE_XIN_KHACH.search(G.bo_dau(s)) for s in giu):
		return "", True
	ra = " ".join(s.strip() for s in giu)
	if cau[0].startswith("Dạ") and not ra.startswith("Dạ"):
		dau = ra.split(" ", 1)[0]
		ra = "Dạ " + (ra[0].lower() + ra[1:] if dau in DAU_CAU_KHACH else ra)
	return ra, True


# ---------------------------------------------------------------- câu thúc ép, khoe khống (mục D)
# So chữ CÓ dấu: bỏ dấu thì "hạn" thành "hàn", "Minh" thành "mình". Câu nói không có ("không phải mẫu bán
# chạy nhất") cũng giữ lại cho Sales xem, vì đây là cửa chặn tự gửi chứ không phải cửa xoá câu.
RE_THUC_EP = re.compile(r"nhanh tay|kẻo (hết|lỡ)|sắp hết|sắp cháy|chỉ còn hôm nay|duy nhất hôm nay|cơ hội cuối|đặt ngay kẻo|"
	r"bán chạy nhất|best ?seller|ai cũng (chọn|thích|mê)|khách nào cũng|ngon nhất|số (1|một) (sài gòn|việt nam|thành phố)|"
	r"hơn (hẳn )?(tiệm|chỗ|bên) khác|\bhurry\b|selling fast|last chance|best[- ]selling", re.I)


def thuc_ep(chu):
	"""THUẦN: câu soạn có giục khách, khoe điều không có số liệu hay so với tiệm khác không."""
	return bool(RE_THUC_EP.search(re.sub(r"[\s\u200b\u2060\ufeff]+", " ", unicodedata.normalize("NFC", str(chu or "")))))


# ---------------------------------------------------------------- chuyện sức khoẻ, hứa giờ giao: luôn chờ Sales
# Codex #1488: lời khoá trong skill chỉ là lời dặn mô hình. Ý sửa trên app viết sai mà mô hình làm theo thì câu trấn an
# dị ứng, câu hứa giờ giao tới khách rồi, quay lại bản cũ không lấy về được. Nên có cửa chặn bằng mã, không tuỳ mô hình.
# Bắt rộng có chủ ý: nhận thừa chỉ tốn Sales một lần bấm, nhận thiếu là câu sai tới khách.
RE_SUC_KHOE = re.compile(r"dị ứng|\bdi ung\b|allerg|không dung nạp|gluten|lactose|celiac|tiểu đường|\btieu duong\b|đường huyết|diabet|"
	r"\bkiêng\b|\bkieng\b|ăn chay|thuần chay|\bvegan\b|rượu|\bruou\b|\bcồn\b|alcohol|\brum\b|\bliqueur\b|"
	r"\b(bầu|bau)\b(?! (không khí|khong khi|trời|troi|chọn|chon|cử|cu)\b)|\bthai\b|pregnan|cho con bú|\bcho con bu\b|sữa mẹ|breast ?feed|sau sinh|"
	r"\bbệnh\b|\bbenh\b|ngộ độc|\bngo doc\b|ngứa|mẩn|(không|ko|k|hông) ăn được (sữa|trứng|hạt|đậu|bơ|bột)|"
	r"(ăn|dùng) [^.!?\n]{0,20}an toàn|an toàn (cho|với)", re.I)
# Hẹn một giờ cụ thể: câu có chuyện giao hàng VÀ một mốc giờ, mốc đứng trước hay sau đều tính. Khung giờ giao chung
# của tiệm ("từ 8 giờ đến 21 giờ") dài từ KHUNG_CHUNG tiếng thì bỏ ra trước nên vẫn tự gửi; khoảng ngắn hơn ("9h - 10h")
# là hẹn cho một đơn.
KHUNG_CHUNG = 6
_SO_GIO = r"(\d{1,2}|một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười( một| hai)?)"
_MOC = _SO_GIO + r"\s*([:.]\d{2}\b|h\b|h\d{2}\b|giờ\b|gio\b|g\b|phút\b|tiếng\b|rưỡi\b|hours?\b|minutes?\b|[ap]\.?m\b|o'clock)( ?(rưỡi|\d{2}\b))?"
RE_KHUNG_GIO = re.compile(r"(?:từ |from )?(?P<a>" + _MOC + r"(?: sáng| trưa| chiều| tối)?) ?(?:đến|tới|-|to|until) ?(?P<b>" + _MOC + r"(?: tối| chiều)?)", re.I)
RE_MOC_GIO = re.compile(r"(?<![\d.,])" + _MOC + r"|\b(at|by|before|within) \d{1,2}\b", re.I)
RE_GIAO = re.compile(r"\bgiao\b|\bship\b|gửi tới|có mặt|bánh [^.!?\n]{0,15}\b(tới|đến)\b|nhận được bánh|deliver|arrive", re.I)


def _gon(chu):
	return re.sub(r"[\s\u200b\u2060\ufeff]+", " ", unicodedata.normalize("NFC", str(chu or "")))


def _bo_khung_chung(m):
	"""Khung giờ giao chung thì bỏ khỏi câu đang xét; khoảng ngắn hay không đọc được số thì giữ lại."""
	a, b = (re.match(r"\d{1,2}", m.group(x)) for x in ("a", "b"))
	if not a or not b:
		return m.group(0)
	dau, cuoi = (int(x.group(0)) + (12 if int(x.group(0)) < 12 and re.search(r"tối|chiều|p\.?m", m.group(o), re.I) else 0) for x, o in ((a, "a"), (b, "b")))
	return " " if cuoi - dau >= KHUNG_CHUNG else m.group(0)


def phai_sales_xem(chu, tin):
	"""THUẦN: lý do câu soạn không được tự gửi, rỗng là không dính. Xét cả câu soạn lẫn mọi tin khách đang đọc, vì khách
	nói dị ứng ở tin trước thì câu tư vấn sau vẫn phải có người xem."""
	if any(RE_SUC_KHOE.search(_gon(x)) for x in [chu] + [x.get("noi_dung") for x in tin or [] if x.get("chieu") == "Vào"]):
		return "Có chuyện dị ứng, rượu hay sức khoẻ, Sales xem rồi gửi"
	if any(RE_GIAO.search(c) and RE_MOC_GIO.search(RE_KHUNG_GIO.sub(_bo_khung_chung, c)) for c in re.split(r"[!?]+|\.(?!\d)", _gon(chu))):
		return "Câu có hẹn giờ giao, Sales xem rồi gửi"
	return ""


# ---------------------------------------------------------------- nói hết bánh khi tiệm đã nhận
# 02/01/2027: hai khách đã được Sales gửi món, xin thông tin lên đơn, mà câu soạn lại báo "đã hết" theo số trên web.
# "hết" nói chuyện khác (dùng hết trong ngày, trước hết, đến hết ngày 5) thì không phải báo hết bánh.
RE_HET_KHAC = re.compile(r"\b(chưa|không|chưa bao giờ|dùng|ăn|uống|thưởng thức|trước|tới|đến|cho tới|cho đến|đọc|xem|hỏi|kể|ghi|chọn|trả lời) hết\b|"
	r"\bhết (hạn|sức|mình|lòng|giờ|đông|lạnh|bao nhiêu|tổng|\d+([.,]\d{3}|k\b))", re.I)
RE_HET_BANH = re.compile(r"\bhết\b|\bsold out\b", re.I)
RE_DA_NHAN_KHACH = re.compile(r"\[thẻ món\]|lên đơn|bổ sung đơn|thông tin thanh toán|xác nhận đơn", re.I)
SO_TIN_XET = 12


def het_du_da_nhan(chu, tin):
	"""THUẦN: câu soạn báo hết bánh trong khi tiệm vừa gửi món hay xin thông tin lên đơn cho khách. tin: cũ trước."""
	if not RE_HET_BANH.search(RE_HET_KHAC.sub(" ", unicodedata.normalize("NFC", str(chu or "")))):
		return False
	return any(x.get("chieu") == "Ra" and RE_DA_NHAN_KHACH.search(unicodedata.normalize("NFC", str(x.get("noi_dung") or "")))
		for x in list(tin or [])[-SO_TIN_XET:])


DAI_TOI_DA = 220
_RE_LINK = re.compile(r"https?://\S+")


def loi_dang(chu, chu_de=""):
	"""THUẦN: câu soạn lệch hình dáng của skill ở chỗ nào (bộ đề dùng để chấm): dài, hỏi dồn, hẹn suông."""
	loi = []
	gon = _RE_LINK.sub("", str(chu or ""))
	if len(gon) > DAI_TOI_DA:
		loi.append("Dài quá (%d ký tự)" % len(gon))
	if gon.count("?") > 2:
		loi.append("Hỏi dồn %d câu" % gon.count("?"))
	if bo_cau_hen(chu, chu_de)[1]:
		loi.append("Câu hẹn suông")
	if thuc_ep(chu):
		loi.append("Giục khách hoặc khoe khống")
	return loi
