# -*- coding: utf-8 -*-
"""v1384: chocolate, trái cây thật của từng bánh để trợ lý Madeleine nói với khách (anh Việt 02/01/2027:
"có thể tự link với dữ liệu mua hàng").

Nối hai nguồn có sẵn: công thức đang dùng của bánh (đi qua mọi tầng bán thành phẩm) và đơn mua đã xác nhận.
Chỉ nói khi chắc: món chưa có công thức, nguyên liệu không ghi hãng, hay cùng lúc mua nhiều hãng thì để trống.
Nước ở đây là nước của HÃNG, không phải nơi trồng trái cây."""

import re

import frappe
from frappe.utils import add_days, nowdate

from vagabond.dac_diem_hang import HIEU, O, doc

SO_NGAY = 180
TANG = 8
TRAN = 3
# Chữ nhận ra hãng trong tên mua: (tên nói với khách, nước của hãng). None: hãng không đem ra khoe, nhưng
# có mặt thì biết nguyên liệu đó đang mua nhiều hãng.
HANG = (("callebaut", "Callebaut", "Bỉ"), ("valrhona", "Valrhona", "Pháp"), ("cacao barry", "Cacao Barry", "Pháp"),
	("ponthier", "Ponthier", "Pháp"), ("andros", "Andros", "Pháp"), ("boiron", "Boiron", "Pháp"),
	("metro chef", None, None), ("puratos", None, None), ("master martini", None, None), ("crea", None, None),
	("vietblend", None, None), ("larafarm", None, None))
_LOAI = (r"chocolate|sô cô la|sô-cô-la|socola", r"puree|nghiền|xay nhuyễn|cherry|anh đào|phúc bồn tử|mâm xôi|việt quất|dâu tây|xoài|chanh dây|lựu|raspberry|blueberry|blackberry")
_BO = r"compound|rượu|hạt giòn|nước ép|sấy"


def hang_cua(dong):
	"""Hãng của một dòng mua {ten, hang_mua, chu}: ô Nhãn hiệu đã ghi thì theo ô đó, không thì đọc trong tên.
	Trả (khoá, tên nói, nước) hoặc None khi không ghi hãng. THUẦN."""
	o = dict(doc(dong.get("chu")))
	ghi = o.get(HIEU)
	if ghi is not None and not ghi.strip():
		# Thu mua chủ động để trống: không đọc lại hãng từ tên, và nguyên liệu này chưa chắc hãng nào.
		return ("", None, None)
	chu = (ghi or " ".join([dong.get("ten") or "", dong.get("hang_mua") or ""])).lower()
	thay = [h for h in HANG if re.search(r"(?<!\w)" + re.escape(h[0]) + r"(?!\w)", chu)]
	if thay:
		# Tên cũ có khi ghi hai hãng trên một dòng: không chắc là hãng nào.
		return thay[0] if len(thay) == 1 else ("|".join(h[0] for h in thay), None, None)
	return (ghi.strip().lower(), None, None) if ghi else None


def hang_chac(cac_dong):
	"""Hãng chung của mọi dòng mua có ghi hãng; lẫn hai hãng hay hãng không đem ra khoe thì None. THUẦN."""
	ds = {h for h in (hang_cua(d) for d in cac_dong or []) if h}
	return next(iter(ds)) if len(ds) == 1 and next(iter(ds))[1] else None


def ten_noi(ten):
	"""Tên nguyên liệu nói với khách: phần tiếng Việt, bỏ chữ của kho. THUẦN."""
	s = re.split(r",\s+", str(ten or "").strip())[0]
	s = re.sub(r"(?i)\b(puree|nghiền nhuyễn|xay nhuyễn|đông lạnh|nguyên trái|iqf)\b", " ", s)
	s = " ".join(s.split())
	return s[:1].lower() + s[1:]


def cau_nguyen_lieu(cac_la, mua):
	"""cac_la: [(mã, tên)] nguyên liệu của bánh; mua: {mã: [dòng mua]}. Trả "chocolate đen 70,5% của hãng
	Callebaut, Bỉ; ..." hoặc "". Một chocolate đứng đầu, còn lại là trái cây, tối đa TRAN. THUẦN."""
	ra = []
	for loai, tran in zip(_LOAI, (1, TRAN)):
		for ma, ten in sorted(cac_la, key=lambda x: x[0]):
			if not re.search(loai, str(ten or "").lower()) or re.search(_BO, str(ten or "").lower()):
				continue
			h = hang_chac(mua.get(ma))
			if h:
				cau = "%s của hãng %s, %s" % (ten_noi(ten), h[1], h[2])
				if cau not in ra and len(ra) < tran:
					ra.append(cau)
	return "; ".join(ra)


def di_cay(goc, con):
	"""{món gốc: tập mã lá} theo bảng cha -> [con]; mã có con là bán thành phẩm. Chịu được vòng lặp. THUẦN."""
	ra = {}
	for g in goc:
		da, cho = set(), list(con.get(g) or [])
		while cho:
			m = cho.pop()
			if m in da:
				continue
			da.add(m)
			cho.extend(con.get(m) or [])
		ra[g] = {m for m in da if not con.get(m)}
	return ra


def _con_cong_thuc(cac_ma):
	con, cho = {}, set(cac_ma)
	for _i in range(TANG):
		cho = {m for m in cho if m and m not in con}
		if not cho:
			break
		for m in cho:
			con[m] = []
		moi = set()
		for r in frappe.db.sql("""select b.item as cha, bi.item_code as ma from `tabBOM` b join `tabBOM Item` bi on bi.parent = b.name
				where b.docstatus = 1 and b.is_active = 1 and b.is_default = 1 and b.item in %(ma)s""", {"ma": tuple(cho)}, as_dict=True):
			con[r.cha].append(r.ma)
			moi.add(r.ma)
		cho = moi
	return con


def cho_mon(cac_ma):
	"""{mã món: câu nguyên liệu thật} cho các món đang đưa vào tư liệu. Món không chắc thì không có mặt."""
	cac_ma = sorted({m for m in cac_ma or [] if m})
	if not cac_ma:
		return {}
	la = di_cay(cac_ma, _con_cong_thuc(cac_ma))
	het = sorted(set().union(*la.values()))
	if not het:
		return {}
	ten = {x.name: x.item_name for x in frappe.get_all("Item", filters={"name": ["in", het]}, fields=["name", "item_name"], limit_page_length=0)}
	can = [m for m in het if any(re.search(l, str(ten.get(m) or "").lower()) for l in _LOAI)]
	if not can:
		return {}
	co = lambda o: "poi.`%s`" % o if frappe.db.has_column("Purchase Order Item", o) else "''"  # noqa: E731
	# Mã theo hãng đã gom về mã chung (vgb_ma_chung) là cùng một nguyên liệu: gộp đơn mua của mọi mã trước khi xét hãng.
	from vagabond.hang_duoc_mua import ma_chung_cua, ma_con_cua

	chung = ma_chung_cua(can)
	goc = dict(chung, **ma_con_cua(set(can) | set(chung.values())))
	hoi = tuple(sorted(set(can) | set(goc) | set(goc.values())))
	gom = {}
	for r in frappe.db.sql("""select poi.item_code as ma, poi.item_name as ten, %s as hang_mua, %s as chu
			from `tabPurchase Order Item` poi join `tabPurchase Order` po on po.name = poi.parent
			where po.docstatus = 1 and po.transaction_date >= %%(tu)s and poi.item_code in %%(ma)s""" % (co("vgb_hang_mua"), co(O)),
			{"tu": add_days(nowdate(), -SO_NGAY), "ma": hoi}, as_dict=True):
		gom.setdefault(goc.get(r.ma, r.ma), []).append(r)
	mua = {m: gom.get(goc.get(m, m)) or [] for m in can}
	ra = {m: cau_nguyen_lieu([(x, ten.get(x)) for x in la[m]], mua) for m in cac_ma}
	return {m: c for m, c in ra.items() if c}
