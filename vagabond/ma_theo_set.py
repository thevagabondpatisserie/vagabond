# -*- coding: utf-8 -*-
"""Không mở mã hàng bán theo set; combo đi từ mã một cái (anh Việt chốt 01/01/2027, QT-54).

Trước đây mỗi cách gộp là một mã: "Bánh mì chuột, set 10 cái", "Canelé, hộp 6". Tồn kho và
doanh thu của cùng một cái bánh bị chia ra nhiều mã, và máy không biết set gồm bánh gì. Từ nay
mã chỉ mở cho MỘT cái, bán cả set thì khai ở Khuyến mãi - combo.

Một nguồn cho ba cửa: màn Đề xuất món mới, màn Danh mục sản phẩm, hook validate của Item (máy
tính, nhập hàng loạt). Phần đầu là phép THUẦN.

Không áp: hộp bánh theo mùa (anh chọn 26/12/2026: hộp giữ mã riêng, có định mức bánh con), dịch
vụ, khoá học, hàng mua vào (cách đóng gói do quy_tac_ma và ma_trung lo). "Set trà 2 người" là
phần ăn, không phải nhiều cái gộp lại.
"""

import re
import unicodedata

NHOM_COMBO = "Khuyến mãi dạng Combo"
DAU_COMBO = "KMCB"
NHOM_HOP_MUA = "Hộp bánh theo mùa"
NHOM_KHONG_AP = (NHOM_HOP_MUA, "Dịch vụ", "Dịch vụ Bán hàng", "Khoá học Sonneto")

_DEM = r"(?:cái|chiếc|bánh|viên|miếng|gói|hũ|bịch|pcs|pc)"
_DO = r"(?:mm|cm|dm|m|ml|cl|l|lít|lit|g|gr|gam|gram|kg|inch|oz|người|tầng|lớp|giờ|ngày)"
_GOM = r"(?:set|combo|bộ|hộp|box|pack|túi|khay|lốc|cặp|giỏ|thùng|bịch|gói)"
_CHU_SO = r"(?:đôi|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười)"
# "set 10 cái", "hộp 6", "combo 4 bánh". Số đi với đơn vị đo ("hộp 250 g", "túi 1 kg") là khối lượng, cỡ.
_RE_GOM = re.compile(r"(?<!\w)%s(?:\s+gồm)?\s*(\d{1,3})(?!\d)(?![.,]?\d*\s*(?:%s(?!\w)|[x×]\s*\d))(?:\s*(%s)(?!\w))?" % (_GOM, _DO, _DEM))
_RE_DEM = re.compile(r"(?<![\w.,])(\d{1,3})\s*(%s)(?!\w)" % _DEM)
_RE_NHAN = re.compile(r"(?<![\dm])(?<![\dm] )(?<!\w)[x×]\s?(\d{1,3})\s*\)?$")
_RE_CHU = re.compile(r"(?<!\w)(?:set|combo|bộ|hộp)\s+%s\s+(%s)(?!\w)" % (_CHU_SO, _DEM))
_RE_COMBO = re.compile(r"(?<!\w)combo(?!\w)")


def _gon(s):
	return " ".join(unicodedata.normalize("NFC", str(s or "")).split())


def doc(ten):
	"""THUẦN: {"chu": đoạn nói số cái, "so": số cái hoặc 0 khi không ghi số, "ten_le": tên một
	cái} khi tên là nhiều cái gộp lại; None khi là tên một cái."""
	t = _gon(ten)
	thap = t.lower()
	if len(thap) != len(t):
		return None
	cho = None
	for bieu in (_RE_GOM, _RE_DEM, _RE_NHAN):
		cho = next((m for m in bieu.finditer(thap) if int(m.group(1)) > 1), None)
		if cho:
			break
	so = int(cho.group(1)) if cho else 0
	cho = cho or _RE_CHU.search(thap) or _RE_COMBO.search(thap)
	if not cho:
		return None
	sau = t[cho.end():]
	# "Combo 4 bánh Croissant" là "Bánh Croissant", không phải "Croissant".
	giua = " Bánh" if re.search(r"bánh$", cho.group(0)) and re.match(r"\s*\w", sau) else " "
	le = t[:cho.start()] + giua + sau
	le = re.sub(r"(?i)(?<!\w)(?:set|combo)(?!\w)", " ", le)
	le = re.sub(r"\(\s*\)", " ", le)
	le = ", ".join(x for x in (_gon(d).strip(" -+") for d in le.split(",")) if x)
	return {"chu": t[cho.start():cho.end()].strip(" ()"), "so": so, "ten_le": le}


def doc_nhom(nhom, ten):
	"""THUẦN: như doc, None khi nhóm được phép giữ mã theo hộp."""
	from vagabond.quy_tac_ma import NHOM_AP
	return None if nhom in NHOM_KHONG_AP or nhom in NHOM_AP else doc(ten)


def chon_le(ten_le, ds, toi_da=3):
	"""THUẦN: các mã một cái đang bán ứng với tên set. ds: [{"ma","ten"}]. Trùng đúng tên trước,
	không có thì các mã bắt đầu bằng tên đó (mỗi cỡ một mã)."""
	from vagabond.danh_muc import chuan_ten
	ds = [d for d in ds or () if not str(d["ma"]).startswith(DAU_COMBO) and not doc(d.get("ten"))]
	goc = [x for x in dict.fromkeys(chuan_ten(x) for x in (ten_le, str(ten_le or "").split(",")[0])) if len(x) >= 3]
	for g in goc:
		co = [d for d in ds if chuan_ten(d.get("ten")) == g]
		if co:
			return co[:toi_da]
	for g in goc:
		co = [d for d in ds if len(g.split()) > 1 and chuan_ten(d.get("ten")).startswith(g + " ")]
		if co:
			return co[:toi_da]
	return []


def cau(k, le=()):
	"""THUẦN: một câu chung cho màn và máy tính."""
	dau = 'Tên đang ghi bán theo set ("%s"). Mã hàng chỉ mở cho một cái. ' % k["chu"]
	so = ", số lượng %d" % k["so"] if k["so"] else ""
	if le:
		return dau + "Mã một cái đang có: %s. Muốn bán cả set thì mở Khuyến mãi - combo, chọn mã đó%s." % (
			"; ".join("%s (%s)" % (d["ma"], d["ten"]) for d in le), so)
	return dau + "Tạo mã một cái%s trước, rồi mở Khuyến mãi - combo, chọn mã đó%s." % (
		' "%s"' % k["ten_le"] if k["ten_le"] else "", so)


CAU_COMBO = ("Mã combo không mở trực tiếp. Mở Khuyến mãi - combo, khai từng món của combo, "
	"bấm Mã hàng combo rồi chọn Cấp mã mới khi lưu.")


# -------------------------------------------------------------------- chạm hệ

def _ma_le(ten_le):
	import frappe
	return chon_le(ten_le, frappe.db.sql("""select name as ma, item_name as ten from `tabItem`
		where disabled = 0 and is_sales_item = 1 order by name""", as_dict=True))


def xet(nhom, ten):
	"""{"chu","so","ten_le","le","cau"} khi không được mở mã với tên này, None khi được."""
	if nhom == NHOM_COMBO:
		return {"chu": "", "so": 0, "ten_le": "", "le": [], "cau": CAU_COMBO}
	k = doc_nhom(nhom, ten)
	if not k:
		return None
	from vagabond import ma_trung
	if ma_trung.la_nguyen_lieu(nhom) or _la_btp(nhom):
		return None
	le = [{"ma": d["ma"], "ten": d["ten"]} for d in _ma_le(k["ten_le"])]
	return dict(k, le=le, cau=cau(k, le))


def _la_btp(nhom):
	from vagabond.de_xuat_cong_thuc import NHOM_BTP
	return nhom in NHOM_BTP


def kiem_mon(doc_mon, moi, ten_cu=""):
	"""ma_trung.kiem_mon gọi khi mã mới hoặc vừa đổi tên. Mã combo do khuyen_mai.luu_combo mở
	mang cờ vgb_tu_combo. Mã theo set có từ trước vẫn sửa được tên."""
	import frappe
	if doc_mon.flags.get("vgb_tu_combo"):
		return
	nhom, ten = doc_mon.get("item_group"), doc_mon.get("item_name") or doc_mon.get("item_code")
	if moi and str(doc_mon.get("item_code") or "").upper().startswith(DAU_COMBO):
		frappe.throw(CAU_COMBO, title="Mã combo phải đi từ món")
	if not moi and (nhom == NHOM_COMBO or doc_nhom(nhom, ten_cu)):
		return
	k = xet(nhom, ten)
	if k:
		frappe.throw(k["cau"], title="Mã chỉ mở cho một cái")
