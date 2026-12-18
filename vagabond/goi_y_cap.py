# -*- coding: utf-8 -*-
"""Máy gợi ý cấp cho thành phần trên phiếu Đề xuất công thức (v898, anh Việt 18/12/2026).

Vì sao có tệp này
-----------------
Bếp ghi sổ theo mẻ (bông lan, mousse, glaze...) và không phân biệt ruột cấp 1, khuôn
cấp 2 hay thành phẩm. Từ v880 Bếp chụp sổ và Gửi mà không chọn cấp; người duyệt phải
bấm chip "Vào đâu" cho TỪNG thành phần. Anh Việt 18/12: máy tự gợi ý.

Cách máy gợi ý, theo thứ tự tin cậy:
1. Mã có sẵn: đếm các công thức ĐANG DÙNG có dòng mã đó, theo chặng của công thức
   (Ruột bánh C1, Bánh khuôn C2, Thành phẩm). Ít nhất 2 công thức và ít nhất 80%
   cùng một chặng thì coi là chắc.
2. Thành phần mới, hoặc mã chưa nằm trong công thức nào: lấy lịch sử của các mã có
   tên gần giống nhất (cùng một nguồn tìm với nút gợi ý mã). Luôn là chưa chắc.
3. Không có lịch sử: đoán theo chữ trong tên (mousse, glaze, confit...). Luôn là
   chưa chắc.

Dòng chưa chắc vẫn được điền sẵn chip máy đoán nhưng mang cờ `xem_cap`: còn cờ thì
không Tạo mã được, người duyệt bấm một chip (kể cả chip đang sáng) là gỡ cờ. Máy
KHÔNG bao giờ ghi đè cấp người đã chọn.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

from vagabond.de_xuat_cong_thuc import CAP1, CAP2, THANH_PHAM, TEN_DICH, chuan_hoa

# ------------------------------------------------------------ phần thuần

# Nhãn chặng trên công thức (ô custom_chang) -> cấp trên phiếu. Chặng "BTP thành
# phần", "Sơ chế" không nói thành phần vào cấp nào của bánh nên không đếm.
DICH_CUA_CHANG = {
	"ruot banh c1": CAP1,
	"banh khuon c2": CAP2,
	"thanh pham": THANH_PHAM,
}

# Ít nhất bấy nhiêu công thức và tỷ lệ cùng chặng thì coi là chắc.
TOI_THIEU_CHAC = 2
TY_LE_CHAC = 0.8

# Chữ trong tên (đã bỏ dấu) gợi ý cấp. Chỉ để đoán khi không có lịch sử, nên luôn
# là chưa chắc. Cụm nhiều chữ đặt trước để "kem trang tri" không rơi vào "kem".
TU_KHOA = (
	(THANH_PHAM, ("trang tri", "decor", "glaze", "glacage", "mirror", "nappage", "phun", "spray",
		"velvet", "nhung", "topping", "chantilly", "la vang", "tuile", "macaron", "hoa")),
	(CAP2, ("mousse", "bavarois", "de banh", "sable", "crumble", "streusel", "feuilletine",
		"croustillant", "crunch", "base")),
	(CAP1, ("confit", "cremeux", "cremeu", "gelee", "thach", "compote", "insert", "ruot",
		"bong lan", "sponge", "genoise", "joconde", "dacquoise", "biscuit", "cot banh", "crepe")),
)


def dich_cua_chang(nhan):
	"""Nhãn chặng của công thức ra cấp trên phiếu, nhãn khác ra chuỗi rỗng. THUẦN."""
	return DICH_CUA_CHANG.get(chuan_hoa(nhan), "")


def dem_lich_su(dong_bom):
	"""Gom các dòng (mã, nhãn chặng, mã thành phẩm của công thức) thành
	{mã: {cấp: số công thức}}. Một thành phẩm có hai dòng cùng mã chỉ đếm một lần.
	THUẦN."""
	gap = set()
	ra = {}
	for ma, chang, cha in dong_bom or ():
		d = dich_cua_chang(chang)
		if not ma or not d or (ma, cha) in gap:
			continue
		gap.add((ma, cha))
		ra.setdefault(ma, {}).setdefault(d, 0)
		ra[ma][d] += 1
	return ra


def doan_theo_ten(ten):
	"""Cấp đoán theo chữ trong tên, không đoán được thì chuỗi rỗng. THUẦN."""
	t = " %s " % chuan_hoa(ten)
	for dich, ds in TU_KHOA:
		for k in ds:
			if " %s " % k in t:
				return dich
	return ""


def _nhieu_nhat(dem):
	"""(cấp nhiều nhất, số của nó, tổng). Hoà thì theo thứ tự cấp 1, cấp 2, thành
	phẩm cho ổn định. THUẦN."""
	tong = sum(dem.values())
	if not tong:
		return "", 0, 0
	tot = max((CAP1, CAP2, THANH_PHAM), key=lambda c: (dem.get(c, 0), -(CAP1, CAP2, THANH_PHAM).index(c)))
	return tot, dem.get(tot, 0), tong


def _ten_cap(dich):
	return TEN_DICH.get(dich, "").split(" (")[0].split(",")[0].lower()


def goi_y_mot(ten, lich_su_ma=None, lich_su_giong=None):
	"""Gợi ý cấp cho MỘT thành phần. THUẦN.

	lich_su_ma: {cấp: n} của chính mã đó (mã có sẵn). lich_su_giong: {cấp: n} cộng
	từ các mã tên gần giống. Trả {"dich", "chac", "ly_do"}; dich rỗng là máy chưa
	đoán được."""
	tot, so, tong = _nhieu_nhat(lich_su_ma or {})
	if tong:
		chac = tong >= TOI_THIEU_CHAC and so >= TY_LE_CHAC * tong
		return {"dich": tot, "chac": chac,
			"ly_do": "Mã này nằm ở %s trong %d/%d công thức đang dùng." % (_ten_cap(tot), so, tong)}
	tot, so, tong = _nhieu_nhat(lich_su_giong or {})
	if tong:
		return {"dich": tot, "chac": False,
			"ly_do": "Mã tên gần giống thường nằm ở %s (%d/%d công thức)." % (_ten_cap(tot), so, tong)}
	d = doan_theo_ten(ten)
	if d:
		return {"dich": d, "chac": False, "ly_do": "Đoán theo tên, chưa có công thức cũ để so."}
	return {"dich": "", "chac": False, "ly_do": "Máy chưa đoán được, chọn tay."}


def cong_lich_su(lich_su, cac_ma):
	"""Cộng lịch sử của nhiều mã (các mã tên gần giống). THUẦN."""
	ra = {}
	for m in cac_ma or ():
		for d, n in (lich_su.get(m) or {}).items():
			ra[d] = ra.get(d, 0) + n
	return ra


def dien_goi_y(d, lich_su, ma_giong=None):
	"""Điền gợi ý cấp vào các dòng CHƯA có cấp của dữ liệu phiếu d. Sửa tại chỗ,
	trả lại d. THUẦN.

	lich_su: {mã: {cấp: n}}. ma_giong: {id dòng: [mã gần giống]} cho dòng chưa có
	lịch sử riêng. Dòng đã có cấp (người chọn, hay máy đã điền lần trước) giữ nguyên.
	Dòng máy điền mang dich_may = {chac, ly_do}; chưa chắc thì thêm xem_cap = 1."""
	ma_giong = ma_giong or {}
	for x in d.get("dong") or ():
		if not isinstance(x, dict) or x.get("dich"):
			continue
		g = goi_y_mot(x.get("ten") or "", lich_su.get(x.get("ma")) if x.get("ma") else None,
			cong_lich_su(lich_su, ma_giong.get(x.get("id"))))
		x["dich_may"] = {"dich": g["dich"], "chac": 1 if g["chac"] else 0, "ly_do": g["ly_do"]}
		if g["dich"]:
			x["dich"] = g["dich"]
		if not g["chac"]:
			x["xem_cap"] = 1
	return d


def can_dien(d):
	"""Phiếu còn dòng chưa có cấp không. THUẦN."""
	return any(isinstance(x, dict) and not x.get("dich") for x in d.get("dong") or ())


# ------------------------------------------------------------ phần chạm hệ

def _lich_su_ma(cac_ma):
	"""{mã: {cấp: n}} từ các công thức đang dùng (đã ghi sổ, còn hoạt động) có dòng
	mã đó. Site chưa có ô chặng thì trả rỗng: máy đoán theo tên."""
	import frappe

	cac_ma = sorted({m for m in cac_ma if m})
	if not cac_ma or not frappe.get_meta("BOM").has_field("custom_chang"):
		return {}
	rows = frappe.db.sql(
		"""select bi.item_code, b.custom_chang, b.item
		from `tabBOM Item` bi join `tabBOM` b on b.name = bi.parent
		where b.docstatus = 1 and b.is_active = 1 and bi.parenttype = 'BOM' and bi.item_code in %(ma)s""",
		{"ma": tuple(cac_ma)})
	return dem_lich_su(rows)


def goi_y_phieu(d):
	"""Điền gợi ý cấp cho phiếu Mới đang chờ người duyệt (chỉ trên dữ liệu trả về
	màn; lưu khi người duyệt bấm Tạo mã hay Lưu). Lỗi đọc lịch sử thì bỏ qua gợi ý,
	không chặn mở phiếu."""
	if not can_dien(d):
		return d
	try:
		from vagabond.de_xuat_cong_thuc import ung_vien_ma

		ma_giong = {}
		for x in d.get("dong") or ():
			if isinstance(x, dict) and not x.get("dich"):
				uv = [u["ma"] for u in ung_vien_ma(x.get("ten") or "")[:5] if u.get("ma") != x.get("ma")]
				if uv:
					ma_giong[x.get("id")] = uv
		ma = [x.get("ma") for x in d.get("dong") or () if isinstance(x, dict) and x.get("ma")]
		for ds in ma_giong.values():
			ma.extend(ds)
		dien_goi_y(d, _lich_su_ma(ma), ma_giong)
	except Exception:
		import frappe

		frappe.log_error(title="Gợi ý cấp phiếu đề xuất công thức")
	return d
