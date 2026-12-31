# -*- coding: utf-8 -*-
"""v1082 (anh Việt 26/12/2026): ô Tên người đặt ở thẻ Tạo đơn tự điền "Anh Nguyễn Văn A", "Chị Trần Thị B".

MỘT nguồn cho cách ghép và cách bỏ chữ Anh, Chị quanh tên. Mọi phép ở đây THUẦN.
Chưa rõ khách là anh hay chị thì chỉ điền tên, thẻ hiện hai nút Anh, Chị để Sales chạm một lần: không đoán bừa,
vì tên này đi ra vận đơn và tin gửi khách.
"""

import re
import unicodedata

GOI = {"anh": "Anh", "chị": "Chị"}
_MR = re.compile(r"^\s*(mr|mrs|ms|miss)(?:\s*\.\s*|\s+)(?=\w)", re.I)
_CONG_TY = re.compile(r"^\s*(công ty|cong ty|cty|ctcp|tnhh|văn phòng|khách sạn|nhà hàng|trường|bệnh viện|ngân hàng)\b", re.I)
_TAM = re.compile(r"^\s*(khách|khach)(\s+(facebook( sonneto)?|instagram( sonneto)?|tiktok|zalo|zalo cá nhân|whatsapp|lẻ|thử|mới|hàng|\d+))?\s*$", re.I)

_NHOM = re.compile(r"vagabond|\bvgb\b", re.I)


def _gon(ten):
	return re.sub(r"\s+", " ", str(ten or "")).strip()


def tach_danh_xung(ten):
	""""Mr.Hải" ra ("anh", "Hải"), "Ms. Quỳnh" ra ("chị", "Quỳnh"); không có thì ("", tên)."""
	ten = _gon(ten)
	m = _MR.match(ten)
	return (("anh" if m.group(1).lower() == "mr" else "chị"), ten[m.end():].strip()) if m else ("", ten)


def la_ten_cong_ty(ten):
	return bool(_CONG_TY.match(_gon(ten)))


def la_ten_tam(ten):
	"""Tên máy đặt tạm ("Khách Facebook", "Khách 1234", "KHÁCH THỬ"), không phải tên người."""
	return bool(_TAM.match(_gon(ten)))


def la_ten_nhom(ten):
	"""Tên nhóm chat hỗ trợ khách ("Chị A Hãng B x Vagabond", "VGB - Công ty C"): có tên của chính The Vagabond, không phải tên người."""
	return bool(_NHOM.search(_gon(ten)))


def sach_ten_kenh(ten):
	"""Tên trên mạng xã hội: bỏ biểu tượng, đổi chữ kiểu về chữ thường gặp. Không còn chữ nào thì ""."""
	s = unicodedata.normalize("NFKC", str(ten or ""))
	s = _gon("".join(c if c.isalnum() or c in " .'-_&" or unicodedata.combining(c) and unicodedata.category(c) == "Mn" and c < "\u0370"
		else " " for c in s)).strip(" .'-_&")
	return s if sum(c.isalpha() for c in s) >= 2 else ""


def ghep(ten, xung):
	"""Thêm Anh, Chị trước tên. Đã có đúng chữ đó thì không lặp; tên công ty, chưa rõ cách gọi thì giữ nguyên."""
	co, ten = tach_danh_xung(ten)
	goi = GOI.get(str(xung or "").strip().lower()) or GOI.get(co)
	if not ten or not goi or _CONG_TY.match(ten) or ten.lower().startswith(goi.lower() + " "):
		return ten
	return goi + " " + ten


def bo(ten, xung):
	"""Bỏ đúng chữ Anh, Chị đang dùng để gọi khách này, để hồ sơ khách và hoá đơn mang tên thật.
	"Chị Anh Thư" ra "Anh Thư"; khách gọi là chị mà tên "Anh Thư" thì giữ nguyên."""
	ten = _gon(ten)
	goi = GOI.get(str(xung or "").strip().lower())
	return ten[len(goi) + 1:].strip() if goi and ten.lower().startswith(goi.lower() + " ") else ten


def tran(ten):
	"""Tên để SO SÁNH hai ô có cùng một người không: bỏ mọi chữ gọi, chữ thường."""
	return re.sub(r"^(anh|chị)\s+(?=\w)", "", tach_danh_xung(ten)[1].lower())


def goi_y(khach, ten_ho_so, ten_kenh, xung):
	"""{ten, tu, xung}: tên gợi ý cho ô Tên người đặt. Có hồ sơ thì tên hồ sơ, chưa có thì tên trên kênh."""
	xung = str(xung or "").strip().lower()
	xung = xung if xung in GOI else ""
	goc, tu = (ten_ho_so, "ho_so") if khach and not la_ten_tam(ten_ho_so) and _gon(ten_ho_so) else (sach_ten_kenh(ten_kenh), "kenh")
	if not _gon(goc) or la_ten_tam(goc):
		return {"ten": "", "tu": "", "xung": GOI.get(xung, "")}
	return {"ten": ghep(goc, xung)[:140], "tu": tu, "xung": GOI.get(xung or tach_danh_xung(goc)[0], "")}


def may_dien(p):
	"""Tên đang có trên nháp là do máy điền (được thay khi có tên tốt hơn), hay do người, trợ lý ghi (giữ nguyên).
	Nháp trước v1082 không ghi nguồn: chưa chọn món, Sales chưa sửa ô tên thì coi như máy điền."""
	p = p or {}
	if "ten" in (p.get("sales_sua") or []):
		return False
	ten = _gon(p.get("ten"))
	if not ten or la_ten_tam(ten):
		return True
	if p.get("ten_may"):
		return ten == _gon(p.get("ten_may"))
	return "ten_may" not in p and not p.get("mon") and "ten" not in (p.get("ai_dien") or [])


def dat(p, g):
	"""Đặt tên gợi ý vào nháp nếu tên đang có là của máy. Trả p."""
	if g.get("ten") and may_dien(p):
		p.update({"ten": g["ten"], "ten_may": g["ten"], "ten_tu": g["tu"]})
	return p
