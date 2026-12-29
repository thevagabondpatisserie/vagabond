"""v1196 (anh Việt 29/12/2026: "Routing mấy này xấu thế nhỉ sao lại banh# mà bỏ luôn mấy cái /banh /banh# hết đi").

Link trang đặt bánh kiểu cũ nằm trong chữ người gõ (chân bài, câu mẫu, khối trên web) thành link gọn:
  thevagabondpatisserie.com/banh            -> thevagabondpatisserie.com
  thevagabondpatisserie.com/banh#/in-store  -> thevagabondpatisserie.com/in-store
  order.thevagabondpatisserie.com           -> thevagabondpatisserie.com

Mọi hàm ở đây THUẦN. Phần chuyển hướng khi khách mở link cũ nằm ở ten_mien.chuyen_ten_mien.
"""
import re
from urllib.parse import parse_qs

CHINH = "thevagabondpatisserie.com"

# /banh đứng riêng: không phải /banh/<bánh>, /banh-si, /banh-co-san-hom-nay.
_DUOI = r"/banh/?(?![\w/-])(?P<hoi>\?[^\s#\"'<>]+)?(?:#(?:(?P<man>(?:/[\w%-]+)+)/?|/))?"
_CO_MIEN = re.compile(r"(?<![\w.@-])(?P<dau>https?://)?(?:order\.|www\.)?" + re.escape(CHINH) + _DUOI)
_MIEN_ORDER = re.compile(r"(?<![\w.@-])order\." + re.escape(CHINH) + r"(?![\w-])")
_DUONG = re.compile(r"^" + _DUOI + r"$")


def giu_ban_cu(chuoi_hoi):
	"""?ban=cu (nhân viên so trang cũ) và ?bien_tap=1 (khung xem trước của Marketing) phải ở lại /banh."""
	q = parse_qs(str(chuoi_hoi or "").lstrip("?"), keep_blank_values=True)
	return "bien_tap" in q or any(x.strip().lower() == "cu" for x in q.get("ban") or [])


def _gon(m, dau):
	hoi = m.group("hoi") or ""
	if giu_ban_cu(hoi):
		return m.group(0)
	man = m.group("man") or ""
	return dau + (man or ("/" if hoi else "")) + hoi


def chu_gon(chu):
	"""Đổi mọi link kiểu cũ trong một đoạn chữ; chữ khác giữ nguyên từng ký tự."""
	s = _CO_MIEN.sub(lambda m: _gon(m, (m.group("dau") or "") + CHINH), str(chu or ""))
	return _MIEN_ORDER.sub(CHINH, s)


def duong_gon(duong):
	"""Ô liên kết của khối web: đường trong web (/banh, /banh#/x) hoặc link đầy đủ."""
	d = str(duong or "")
	m = _DUONG.match(d)
	return (_gon(m, "") or "/") if m else chu_gon(d)
