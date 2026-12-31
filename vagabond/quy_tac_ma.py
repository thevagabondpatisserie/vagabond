# -*- coding: utf-8 -*-
"""Mỗi loại mã một quy tắc, máy cấp số (anh Việt chốt 23/12/2026, duyệt 24/12/2026, QT-37).

Áp cho hàng mua vào ngoài nguyên liệu: thiết bị, nội thất đặt làm, khuôn khay, dụng cụ, vật
tư tiêu hao, bao bì, văn phòng phẩm. Trước đây tên mã gộp cả hãng, model, cách đóng gói, nên
một món có nhiều mã theo hãng, và lúc mua lại không tìm ra mã cũ.

Tệp này KHÔNG phải cổng chặn riêng: ma_trung.kiem_mon (hook validate của Item) và màn Danh
mục sản phẩm gọi vào đây. Phần đầu là phép THUẦN. Phần cuối là hook before_naming: người tạo
mã trên máy tính hay nhập hàng loạt thì số mã do máy cấp, chữ gõ ở ô Mã hàng không được dùng.

Loại đoán từ nhóm hàng và chữ đầu của tên, không thêm ô cho người chọn: nhóm Công cụ Dụng cụ
đang chứa cả bảy loại, và quyết định 153, 242, tài sản vẫn theo nhóm, do Kế toán giữ.
"""

import re

THIET_BI, NOI_THAT, KHUON, DUNG_CU = "Thiết bị, máy móc", "Nội thất, đồ đặt làm", "Khuôn, khay", "Dụng cụ"
TIEU_HAO, BAO_BI, VAN_PHONG = "Vật tư tiêu hao", "Bao bì", "Văn phòng phẩm"

# Khuôn tên và ví dụ, in ra màn và câu báo.
KHUON_TEN = {
	THIET_BI: ("loại máy + đặc điểm hoặc công suất", "Tủ đông đứng 2 cánh"),
	NOI_THAT: ("loại đồ + chất liệu", "Bàn inox"),
	KHUON: ("khuôn hoặc khay + hình + kích thước", "Khuôn ring 16 x 6 cm"),
	DUNG_CU: ("tên dụng cụ + cỡ, khi cỡ làm khác cách dùng", "Phới lồng 35 cm"),
	TIEU_HAO: ("tên hàng + cỡ dùng", "Túi rác 50 lít"),
	BAO_BI: ("loại bao bì + dùng cho món nào + cỡ", "Hộp bánh kem ribbon lớn"),
	VAN_PHONG: ("tên hàng + cỡ khi cần", "Bút lông dầu xanh"),
}

# Nhóm hàng đã nói rõ loại. Nhóm còn lại (Công cụ Dụng cụ, Tài sản) thì đoán theo chữ đầu.
_LOAI_THEO_NHOM = {"Bao bì": BAO_BI, "Văn phòng phẩm": VAN_PHONG, "Vật tư tiêu hao": TIEU_HAO}
NHOM_AP = tuple(_LOAI_THEO_NHOM) + ("Công cụ Dụng cụ", "Công cụ dụng cụ Sonneto", "Tài sản Cố định")

# Chữ đầu của tên, viết thường. Cụm dài được so trước.
_CHU_DAU = {
	BAO_BI: ("hũ", "nắp hũ", "nắp chặn hũ", "màng seal", "hộp mica", "hộp thiếc", "hộp carton", "thùng carton", "hộp diêm", "chai",
		"ruy băng", "băng keo logo", "khay giấy", "ly giấy", "túi giấy"),
	VAN_PHONG: ("giấy in", "giấy couche", "decal", "keo nến", "bút", "mực bút", "băng keo", "kẹp", "bìa", "kim bấm", "kéo văn phòng"),
	DUNG_CU: ("ống hút thuỷ tinh", "găng tay chịu nhiệt", "túi bắt kem dùng lại", "que máy", "nắp bồn"),
	KHUON: ("khuôn", "khay nướng", "khay silicon", "khay bánh", "ring"),
	NOI_THAT: ("bàn inox", "bàn nâng", "bàn gỗ", "bàn làm việc", "bàn đá", "kệ", "tủ inox", "tủ gỗ", "tủ kệ", "bồn",
		"xe đẩy khay", "xe quầy", "hộp bẫy mỡ", "thùng đá", "tranh", "dù", "ghế", "nệm", "bệ", "khung", "mâm inox", "quầy"),
	THIET_BI: ("máy", "tủ mát", "tủ đông", "tủ lạnh", "tủ ủ", "tủ trưng bày", "lò", "bếp", "quạt", "loa", "amply",
		"cân", "đèn", "micro", "điện thoại", "nồi", "buồng", "bộ phát", "bộ chuyển mạch", "bộ đổi nguồn", "bộ lọc nước",
		"camera", "màn hình", "chuột máy tính", "bộ bàn phím"),
	TIEU_HAO: ("túi", "màng", "ống hút", "giấy", "găng tay", "khăn", "nước", "nến", "nón", "cồn", "gel", "que", "muỗng",
		"nĩa", "dao gỗ", "dĩa", "chén", "xiên", "nắp ly", "thun", "gói", "miếng", "dây đeo", "khẩu trang", "băng cá nhân", "băng vệ sinh", "viên", "tinh dầu", "lon gas"),
}
# Linh kiện chỉ lắp được đúng một máy: phải ghi ký hiệu trong tên (luật chung số 6).
_LINH_KIEN = ("lõi", "gioăng", "ron", "linh kiện", "phụ tùng", "bo mạch", "dây curoa", "mô tơ", "motor", "điều khiển",
	"đầu dò", "đầu phun", "lưỡi", "mực in", "băng mực", "pin", "bóng đèn", "que máy")

_DON_VI = r"(?:mm|cm|dm|m|km|ml|cl|l|lít|lit|kg|g|gr|gram|w|kw|hp|btu|v|a|ah|mah|hz|inch|in|oz|°c|c|độ|size)"
_KIEN = r"(?:túi|bịch|hộp|thùng|gói|lốc|cây|cuộn|can|bao|chai|xấp|ram|vỉ|set|bộ|kiện|carton)"
_DEM = r"(?:cái|chiếc|tờ|cuộn|gói|viên|miếng|cây|cặp|đôi|ram|pcs|pc)"
_RE_DONG_GOI = re.compile(
	r"\b\d+\s*%s\b|\b\d+(?:[.,]\d+)?\s*[^\W\d_]*\s*/\s*%s\b|\S\s+(?:can|chai|bình|gói|bao)\s+\d+(?:[.,]\d+)?\s*%s\b"
	% (_DEM, _KIEN, _DON_VI), re.IGNORECASE)
_RE_SO_MAY = re.compile(r"\bs/n\b|\bseri(?:al)?\b|\bsê-ri\b|\bhợp đồng\b|\bsố hđ\b|\bhđ\s*\d", re.IGNORECASE)
_RE_IN_AN = re.compile(r"\d\s*gsm\b|\bin \d+ màu\b|\bcán (?:mờ|bóng|pe)\b", re.IGNORECASE)
_RE_CO_IN = re.compile(r"\d\s*mm\b", re.IGNORECASE)
_RE_CO_NOI_THAT = re.compile(r"\d\s*(?:mm|cm)\b|\d\s*[x*]\s*\d+(?:[.,]\d+)?\s*[x*]\s*\d", re.IGNORECASE)
_RE_PHAY = re.compile(r",(?!\d)|(?<!\d),")
_RE_CO_LON_NHO = re.compile(r"\d|\b(?:lớn|nhỏ|trung|vừa|đại|mini)\b", re.IGNORECASE)
_RE_MUA = re.compile(r"\b(?:tết|trung thu|noel|giáng sinh|valentine|halloween|bá trạng)\b", re.IGNORECASE)
_RE_NAM = re.compile(r"\b20\d\d\b")


def _dau(ten, cum):
	return any(ten == c or ten.startswith(c + " ") for c in cum)


def loai(nhom, ten):
	"""THUẦN: loại mã của một mặt hàng, "" khi nhóm không thuộc bảy loại này."""
	if nhom not in NHOM_AP:
		return ""
	if nhom in _LOAI_THEO_NHOM:
		return _LOAI_THEO_NHOM[nhom]
	return loai_theo_chu(ten) or DUNG_CU


def loai_theo_chu(ten):
	"""THUẦN: loại đọc được từ chữ đầu của tên, "" khi chữ đầu không nói lên loại nào."""
	t = " ".join(str(ten or "").lower().split())
	hop = [(len(c), k) for k, ds in _CHU_DAU.items() for c in ds if _dau(t, (c,))]
	return max(hop)[1] if hop else ""


def _ky_hieu(ten):
	"""THUẦN: chữ trông như model máy (có cả chữ và số, từ 4 ký tự), không phải cỡ đo."""
	for w in re.split(r"[\s,;()]+", _tach_nhan(ten)):
		w = w.strip(".-/")
		if len(w) < 4 or not re.search(r"\d", w) or not re.search(r"[^\W\d_]", w):
			continue
		if re.fullmatch(r"(?:ø|phi|d|r|h|gn)?\d+(?:[.,/]\d+)*%s?(?:[x*]\d+(?:[.,]\d+)?%s?)*" % (_DON_VI, _DON_VI), w, re.IGNORECASE):
			continue
		return w
	return ""


def _hang_trong(ten, ds_hang):
	"""THUẦN: tên hãng có trong tên mã, so nguyên chữ, không phân biệt hoa thường."""
	t = " %s " % " ".join(re.findall(r"\w+", str(ten or "").lower()))
	co = [h for h in ds_hang or () if len(str(h).strip()) >= 2
		and " %s " % " ".join(re.findall(r"\w+", str(h).lower())) in t]
	return max(co, key=len) if co else ""


def tach_hang(chuoi):
	"""THUẦN: ô Thương hiệu ghi nhiều hãng cách nhau bằng dấu chấm phẩy."""
	return [h.strip() for h in str(chuoi or "").split(";") if h.strip()]


def loi_ten(nhom, ten, ds_hang=(), moi=True):
	"""THUẦN: tên sai quy tắc của loại mã thì trả các câu chỉ chỗ ghi cho đúng; rỗng là đạt.
	moi=False (sửa tên mã cũ): không đòi kích thước khuôn, năm của mẫu mùa, vì mã cũ có thể
	không còn chỗ tra."""
	l = loai(nhom, ten)
	t = " ".join(str(ten or "").replace("×", "x").split())
	if not l or not t:
		return []
	loi = []
	hang = _hang_trong(t, ds_hang)
	if hang:
		loi.append("Tên có hãng \"%s\". Bỏ khỏi tên, ghi ở ô Thương hiệu." % hang)
	if _RE_SO_MAY.search(t):
		loi.append("Tên có số seri hoặc số hợp đồng. Số seri ghi ở sổ Thiết bị, số hợp đồng ghi ở đơn mua.")
	elif not _dau(t.lower(), _LINH_KIEN) and _ky_hieu(t):
		loi.append("Tên có ký hiệu, model \"%s\". Bỏ khỏi tên, ghi ở ô Quy cách." % _ky_hieu(t))
	if _RE_DONG_GOI.search(t):
		loi.append("Tên có cách đóng gói (%s). Ghi ở ô Quy cách, quy đổi thùng, hộp khai ở bảng Đơn vị quy đổi." %
			_RE_DONG_GOI.search(t).group(0).strip())
	if _RE_IN_AN.search(t) or (l == BAO_BI and _RE_CO_IN.search(t)):
		loi.append("Tên có thông số in, định lượng giấy hoặc kích thước mm. Ghi ở ô Quy cách để gửi nhà in.")
	if l == NOI_THAT and _RE_CO_NOI_THAT.search(t):
		loi.append("Đồ đặt làm mỗi lần một cỡ: kích thước ghi ở dòng đơn mua, không ghi trong tên.")
	if not loi and _RE_PHAY.search(t):
		loi.append("Tên chỉ ghi tên hàng, không nối thêm phần sau dấu phẩy. Hãng ghi ở ô Thương hiệu, phần còn lại ghi ở ô Quy cách.")
	if moi and l == KHUON and not _RE_CO_LON_NHO.search(t):
		loi.append("Khuôn, khay phải có kích thước trong tên, vì kích thước quyết định cỡ bánh.")
	if moi and l == BAO_BI and _RE_MUA.search(t) and not _RE_NAM.search(t):
		loi.append("Bao bì theo mùa phải có năm ở cuối tên.")
	return loi


def cau_loi(nhom, ten, loi):
	"""THUẦN: một câu báo chung cho màn và máy tính."""
	l = loai(nhom, ten)
	khuon, vd = KHUON_TEN[l]
	return "%s Khuôn tên loại %s: %s, ví dụ \"%s\"." % (" ".join(loi), l, khuon, vd)


# Đơn vị viết không dấu: (đại lượng, nhân ra đơn vị gốc mm, ml, gram, W).
_QUY_VE = {
	"mm": ("dai", 1), "cm": ("dai", 10), "dm": ("dai", 100), "m": ("dai", 1000), "inch": ("dai", 25.4),
	"ml": ("tich", 1), "cl": ("tich", 10), "l": ("tich", 1000), "lit": ("tich", 1000),
	"g": ("nang", 1), "gr": ("nang", 1), "gram": ("nang", 1), "kg": ("nang", 1000),
	"w": ("cong suat", 1), "kw": ("cong suat", 1000),
}
_SO = r"\d+(?:[.,]\d+)?"
_DV_DO = "|".join(sorted(_QUY_VE, key=len, reverse=True))
# Dấu nhân viết liền kiểu nào cũng tách ra trước: "16cmx6cm", "16x6cm", "16 cm*H6 cm".
_RE_NHAN = re.compile(r"(\d)\s*(%s)?\s*[x*]\s*(?:phi|[hdrwl])?\s*(?=\d)" % _DV_DO, re.IGNORECASE)
_RE_DO = re.compile(r"(%s)(?:\s*(?!x\b)([a-z]+))?((?: x %s(?:\s*(?:%s)\b)?)*)" % (_SO, _SO, _DV_DO))


def _tach_nhan(t):
	"""THUẦN: "16cmx6cm" ra "16cm x 6cm"."""
	return _RE_NHAN.sub(lambda m: "%s%s x " % (m.group(1), m.group(2) or ""), t)


def _so(chu):
	"""THUẦN: "26,3" ra 26.3, "1.200" ra 1200 (dấu chấm hàng nghìn)."""
	return float(chu.replace(".", "") if re.fullmatch(r"\d{1,3}\.\d{3}", chu) else chu.replace(",", "."))


def _doc_co(dau):
	"""THUẦN: đọc các số đo trong chữ không dấu, viết thường. Trả (các cỡ, phần chữ còn lại).
	Cỡ là (đại lượng, giá trị đã quy về đơn vị gốc, số đã ghi). "16 x 6 cm" thì đơn vị ở cuối
	áp cho cả hai số. Số không kèm đơn vị thì đại lượng rỗng."""
	co = []

	def thay(m):
		cap = re.findall(r"(%s)\s*([a-z]*)" % _SO, m.group(0).replace(" x ", " "))
		dv = [d if d in _QUY_VE else "" for _s, d in cap]
		chung = next((d for d in reversed(dv) if d), "")
		for (so, _d), d in zip(cap, dv):
			loai_do, nhan = _QUY_VE.get(d or chung, ("", 1))
			co.append((loai_do, round(_so(so) * nhan, 2), _so(so)))
		# Chữ sau số mà không phải đơn vị đo ("4 cánh") thì trả lại cho phần chữ.
		return " " + " ".join(d for _s, d in cap if d and d not in _QUY_VE) + " "
	con = _RE_DO.sub(thay, _tach_nhan(dau))
	return co, con


def _tach_co(ten):
	"""THUẦN: (chữ, cỡ) của đoạn đầu tên. Cỡ gồm số đo, size chữ và lớn, nhỏ."""
	from vagabond.danh_muc import khong_dau
	dau = next((d for d in _RE_PHAY.split(str(ten or "")) if d.strip()), "")
	dau = khong_dau(dau).lower().replace("×", "x")
	co = [("chu", w, w) for w in re.findall(r"\bsize\s+([a-z]+)\b", dau)]
	dau = re.sub(r"\bsize\b(?:\s+[a-z]+\b)?", " ", dau)
	so_do, dau = _doc_co(dau)
	co += so_do
	chu = []
	for w in re.findall(r"[a-z]+", dau):
		if w in ("lon", "nho", "trung", "mini"):
			co.append(("chu", w, w))
		else:
			chu.append(w)
	return chu, co


def _cung_co(a, b):
	"""THUẦN: hai bộ cỡ như nhau, không kể thứ tự. Một bên không ghi đơn vị thì so số đã ghi."""
	con = list(b)
	for x in a:
		hop = next((y for y in con if x[:2] == y[:2]), None) or \
			next((y for y in con if (not x[0] or not y[0]) and x[2] == y[2]), None)
		if not hop:
			return False
		con.remove(hop)
	return not con


def cung_loai(a, b):
	"""THUẦN: hai mã có vẻ cùng công dụng, cùng cỡ. Một bên không ghi cỡ thì vẫn hỏi."""
	ca, sa = _tach_co(a)
	cb, sb = _tach_co(b)
	if not ca or not cb or (sa and sb and not _cung_co(sa, sb)):
		return False
	a, b = set(ca), set(cb)
	# Khác chữ đầu là khác món: "Nắp hũ nhựa" không phải "Hũ nhựa".
	return a == b or (ca[0] == cb[0] and len(a & b) >= 2 and len(a ^ b) <= 1)


# -------------------------------------------------------------------- chạm hệ

def ds_hang(doc=None):
	"""Các hãng đã ghi ở ô Thương hiệu của hàng cùng bảy loại, cộng hãng đang gõ trên mã này.
	Danh sách tự dài ra theo dữ liệu, không khai tay ở đâu."""
	import frappe
	ra = tach_hang(doc.get("custom_thuong_hieu")) if doc else []
	try:
		dong = frappe.db.sql("""select distinct custom_thuong_hieu from `tabItem`
			where item_group in %s and ifnull(custom_thuong_hieu, '') != ''""", (NHOM_AP,))
	except Exception:
		# Site chưa có ô Thương hiệu (cài mới): chỉ mất phần dò hãng, các quy tắc khác vẫn chạy.
		dong = ()
	for d in dong:
		ra += tach_hang(d[0])
	return ra


def kiem_ten(doc, moi):
	"""ma_trung.kiem_mon gọi khi mã mới hoặc vừa đổi tên."""
	import frappe
	nhom, ten = doc.get("item_group"), doc.get("item_name")
	if nhom not in NHOM_AP:
		return
	loi = loi_ten(nhom, ten, ds_hang(doc), moi)
	if loi:
		frappe.throw(cau_loi(nhom, ten, loi), title="Tên chưa đúng quy tắc loại mã")


def _cua_nguoi():
	"""Bản ghi này do người lưu từ máy tính, nhập hàng loạt hay gọi thẳng API, không phải do
	một chức năng của app tự cấp số (danh_muc.mo_ma, phiếu công thức, tài sản, phí giao)."""
	import frappe
	co = frappe.flags
	if any(co.get(k) for k in ("in_migrate", "in_patch", "in_install", "in_setup_wizard")):
		return False
	if co.get("in_import"):
		return True
	yc = getattr(frappe.local, "request", None)
	if not yc:
		return False
	cmd = str((getattr(frappe.local, "form_dict", None) or {}).get("cmd") or "")
	return not (cmd.startswith("vagabond.") or "/method/vagabond." in str(getattr(yc, "path", "") or ""))


def cap_so(doc, method=None):
	"""Hook before_naming của Item: số mã do máy cấp, không lấy chữ gõ ở ô Mã hàng."""
	if doc.get("variant_of") or not doc.get("item_group") or not _cua_nguoi():
		return
	import frappe
	from vagabond import danh_muc
	go = str(doc.get("item_code") or "").strip()
	ten = str(doc.get("item_name") or "").strip()
	if not ten or ten == go:
		frappe.throw("Chưa có tên mặt hàng. Số mã do máy cấp, chỉ cần ghi tên.")
	tt = danh_muc.tien_to_nhom(doc.get("item_group"))
	if not tt:
		frappe.throw("Nhóm \"%s\" chưa khai Mã master nên máy chưa cấp số được. Chọn nhóm khác, hoặc nhờ Kế toán khai "
			"Mã master cho nhóm này." % doc.get("item_group"))
	doc.item_code = danh_muc._ma_moi(tt)
