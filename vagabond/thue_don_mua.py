"""#227: giữ lựa chọn thuế đầu phiếu qua sửa giá và save/submit.

Core accounts_controller.set_missing_item_details giữ Link bằng chuỗi
rỗng (chỉ điền nếu None); taxes_and_totals.validate_item_tax_template bỏ
qua template rỗng, update_item_tax_map lấy thuế đầu phiếu. Không sửa số
thuế tay và không thay cấu hình thuế của Item dùng chung với đơn khác.
"""

import frappe
from frappe.utils import cint

TK_THUE_VAO = "1331"
TK_THUE_RA = "33311"


# v1056 (anh Việt 25/12/2026): đơn nào cũng có dòng thuế, không thuế thì chọn KCT.
# Lựa chọn nằm ở ô riêng trên đơn, KHÔNG suy ra từ tiền thuế: 0 đ có thể là KCT, là
# thuế suất 0%, hoặc là chưa ai chọn. Ô có giá trị thì thắng mọi đường ERPNext tự điền.
O_CHON, O_DONG, O_GOM = "vgb_thue_chon", "vgb_thue_dong", "vgb_thue_gom"
CHUA_CHON, KCT, NHIEU = "Chưa chọn", "Không chịu thuế (KCT)", "Mỗi món một mức"
MUC = {"10%": 10.0, "8%": 8.0, "5%": 5.0, "0%": 0.0}
CHON_DON = list(MUC) + [KCT, NHIEU, CHUA_CHON]
CHON_DONG = list(MUC) + [KCT]


def la_dong_thue(r):
	"""THUẦN: dòng này là thuế GTGT (tài khoản 1331, 33311), không phải phí vận chuyển."""
	return str(r.get("account_head") or "").startswith((TK_THUE_VAO, TK_THUE_RA))


def dong_thue_can(chon):
	"""THUẦN: mức của dòng thuế đầu đơn theo lựa chọn; None là đơn không có dòng thuế nào."""
	return MUC[chon] if chon in MUC else (0.0 if chon == NHIEU else None)


def muc_dong(chon, chon_dong):
	"""THUẦN: mức riêng của một món; None là theo dòng thuế đầu đơn."""
	return MUC.get(chon_dong, 0.0) if chon == NHIEU else None


def nhan_muc(chon, da_doi):
	"""THUẦN: chữ in trên dòng thuế, sau khi 8% đã thành 10% theo ngày cần hàng."""
	if chon == KCT:
		return "KCT"
	if chon == CHUA_CHON:
		return chon.lower()
	return "10%" if chon == "8%" and da_doi else chon


def thue_hien(doc):
	"""THUẦN: dòng thuế của một đơn cho mọi nơi hiện (chi tiết, bước kiểm, bản in).

	Trả {chon, nhan, tien, phi, thieu}. Đơn lập trước v1056 không có ô chọn thì đọc từ các
	dòng thuế đang có; không có thuế và cũng không có mẫu nào thì là chưa ai chọn."""
	thue = [t for t in doc.get("taxes") or [] if la_dong_thue(t)]
	dau = lambda t: -1 if t.get("add_deduct_tax") == "Deduct" else 1  # noqa: E731
	tien = sum(dau(t) * float(t.get("tax_amount") or 0) for t in thue)
	phi = sum(dau(t) * float(t.get("tax_amount") or 0) for t in doc.get("taxes") or [] if not la_dong_thue(t))
	chon, da_doi = doc.get(O_CHON) or "", bool(int(doc.get("vgb_thue_10") or 0))
	mon = doc.get("items") or []
	if chon == NHIEU:
		thieu = sum(1 for d in mon if d.get(O_DONG) not in CHON_DONG)
		return {"chon": chon, "nhan": "nhiều mức", "tien": tien, "phi": phi, "thieu": thieu}
	if chon:
		return {"chon": chon, "nhan": nhan_muc(chon, da_doi), "tien": tien, "phi": phi, "thieu": int(chon == CHUA_CHON)}
	muc = set()
	for d in mon:
		bang = _bang(d.get("item_tax_rate"))
		m = [v for k, v in bang.items() if str(k).startswith(TK_THUE_VAO)]
		muc.add(float(m[0]) if m else max([float(t.get("rate") or 0) for t in thue] or [0.0]))
	if tien:
		nhan = "%g%%" % muc.pop() if len(muc) == 1 else "nhiều mức"
		return {"chon": "", "nhan": nhan, "tien": tien, "phi": phi, "thieu": 0}
	if "KHÔNG CHỊU THUẾ" in str(doc.get("taxes_and_charges") or "").upper():
		return {"chon": "", "nhan": "KCT", "tien": 0.0, "phi": phi, "thieu": 0}
	return {"chon": "", "nhan": CHUA_CHON.lower(), "tien": 0.0, "phi": phi, "thieu": 1}


def _bang(chuoi):
	import json

	try:
		v = json.loads(chuoi) if isinstance(chuoi, str) and chuoi else chuoi
	except ValueError:
		v = None
	return v if isinstance(v, dict) else {}


def he_so_gom(dong_thue, bang_mon):
	"""THUẦN: giá trước thuế của một món nhân với số này ra giá để gõ vào đơn.

	1.0 khi đơn cộng thuế ngoài giá. Đơn có thuế đã gồm trong giá thì 1 + mức thuế của chính món đó, đọc
	từ dòng thuế và bảng mức riêng (item_tax_rate) như lõi tính. None khi thuế gồm trong giá mà tính chồng
	lên dòng trước: không quy đổi chắc được thì nơi gọi không tự điền giá."""
	bang, muc = _bang(bang_mon), 0.0
	for t in dong_thue or []:
		if not cint(t.get("included_in_print_rate")):
			continue
		if t.get("charge_type") != "On Net Total":
			return None
		m = bang.get(t.get("account_head"))
		m = float((t.get("rate") if m is None else m) or 0)
		muc += -m if t.get("add_deduct_tax") == "Deduct" else m
	return 1 + muc / 100


def _nguon_thue(cong_ty):
	"""{mức: tên mẫu}, tài khoản thuế đầu vào của công ty, đọc từ các mẫu thuế mua đang dùng."""
	dong = frappe.db.sql("""select m.name, t.rate, t.account_head from `tabPurchase Taxes and Charges Template` m
		join `tabPurchase Taxes and Charges` t on t.parent = m.name and t.parenttype = 'Purchase Taxes and Charges Template'
		where m.company = %s and ifnull(m.disabled, 0) = 0 and t.account_head like %s
		order by m.is_default desc, m.name""", (cong_ty, TK_THUE_VAO + "%"), as_dict=True)
	tk = dong[0].account_head if dong else frappe.db.get_value("Account",
		{"company": cong_ty, "is_group": 0, "disabled": 0, "name": ["like", TK_THUE_VAO + "%"]}, "name")
	return {float(d.rate): d.name for d in reversed(dong)}, tk


def da_chot(doc):
	"""Chứng từ đã ghi sổ từ trước, không phải đang bấm ghi sổ: không dựng lại dòng thuế."""
	return doc.get("docstatus") == 1 and getattr(doc, "_action", None) != "submit"


def ep_lua_chon(doc):
	"""Dựng dòng thuế và thuế từng món CHỈ từ lựa chọn trên đơn, trước khi tính tiền.

	ERPNext có ba đường tự điền 8% (mẫu mặc định, mẫu của món, soát mẫu theo món): cả ba đã
	chạy xong ở đây nên bị ghi lại. Dòng phí vận chuyển người dùng thêm thì giữ nguyên."""
	chon = doc.get(O_CHON)
	if not chon:
		return
	for d in doc.get("items") or []:
		d.item_tax_template = ""
	if da_chot(doc):
		return
	muc = dong_thue_can(chon)
	cu = [t for t in doc.get("taxes") or [] if la_dong_thue(t)]
	mau, tk = _nguon_thue(doc.get("company"))
	# Mức 0% không gắn mẫu: mẫu có dòng 0 đ duy nhất trên site là mẫu Không chịu thuế, gắn vào
	# thì đơn 0% mang tên KCT, hai thứ khác nhau khi kê khai.
	doc.taxes_and_charges = mau.get(muc) if chon in MUC and muc else None
	if muc is None or not tk:
		if muc is not None:
			frappe.throw("Công ty chưa có tài khoản thuế GTGT đầu vào 1331. Nhờ Kế toán khai rồi lưu lại đơn.")
		giu = [t for t in doc.get("taxes") or [] if not la_dong_thue(t)]
	else:
		dong = cu[0] if cu else doc.append("taxes", {})
		dong.update({"category": "Total", "add_deduct_tax": "Add", "charge_type": "On Net Total", "account_head": tk,
			"rate": muc, "vgb_thue_goc": 0, "included_in_print_rate": cint(doc.get(O_GOM)),
			"description": "Thuế GTGT" if chon == NHIEU else "VAT %g%%" % muc})
		giu = [t for t in doc.get("taxes") or [] if t is dong or not la_dong_thue(t)]
	if len(giu) != len(doc.get("taxes") or []):
		doc.set("taxes", giu)
		for i, t in enumerate(doc.get("taxes") or [], 1):
			t.idx = i


def dat_bang_mon(doc):
	"""Mức của từng món khi đơn có nhiều mức. Gọi sau khi lõi nạp bảng mức từ mẫu món."""
	import json

	chon = doc.get(O_CHON)
	if not chon:
		return
	tk = next((t.get("account_head") for t in doc.get("taxes") or [] if la_dong_thue(t)), None)
	for d in doc.get("items") or []:
		m = muc_dong(chon, d.get(O_DONG))
		d.item_tax_rate = json.dumps({tk: m}) if tk and m is not None else "{}"


def theo_mau_dau_phieu(doc, method=None):
	if doc.get(O_CHON):
		doc.vgb_thue_theo_mau = 0
		return
	if not cint(doc.get("vgb_thue_theo_mau")):
		return
	if not doc.get("taxes_and_charges"):
		frappe.throw("Anh chị chọn mẫu thuế đầu phiếu trước khi áp cho mọi món.")
	if doc.get("shipping_rule"):
		frappe.throw("Đơn có quy tắc phí vận chuyển riêng. Anh chị tắt Dùng mẫu thuế đầu phiếu cho mọi món để giữ đủ thuế và phí.")
	from erpnext.controllers.accounts_controller import get_taxes_and_charges
	mau = frappe.get_doc("Purchase Taxes and Charges Template", doc.get("taxes_and_charges"))
	if mau.company != doc.get("company") or mau.get("disabled"):
		frappe.throw("Mẫu thuế không thuộc công ty hoặc đã ngừng dùng. Anh chị chọn lại mẫu.")
	# API có thể chỉ đổi tên mẫu mà gửi kèm bảng thuế cũ. Máy chủ dựng
	# lại từ mẫu đã chọn để 5% trên tên và 8% trong bảng không cùng tồn tại.
	doc.set("taxes", get_taxes_and_charges("Purchase Taxes and Charges Template", mau.name))
	xoa_thue_rieng(doc)


# v650 (Uyên báo 12/11/2026, DMH-2026-00970): mẫu thuế từng món (GTGT 8% - TV)
# khai CẢ tài khoản thuế đầu vào 1331 lẫn đầu ra 33311, mỗi tài khoản 8%. Cài đặt
# kế toán bật "tự thêm thuế từ mẫu thuế của món" nên ERPNext thêm HAI dòng thuế
# vào đơn mua, tiền thuế bị tính hai lần (620.000 đ ra 99.200 đ thay vì 49.600 đ).
# Trên chứng từ MUA, dòng 33311 do máy tự thêm là sai: bỏ đi rồi tính lại tổng.
# Dòng 33311 người dùng tự gõ thuế suất thì giữ nguyên.


def dong_thue_ra_tu_them(taxes):
	"""THUẦN: chỉ số các dòng thuế đầu ra (33311) mà máy tự thêm vào chứng từ mua.

	Máy tự thêm theo mẫu thuế của món thì dòng có loại "On Net Total" và thuế
	suất 0 (thuế suất lấy theo từng món). Chỉ bỏ khi chứng từ đã có dòng thuế
	đầu vào 1331, để không mất thuế của đơn chỉ khai 33311 (không có ca nào hợp lệ
	nhưng không đoán thay người dùng)."""
	def doc(r, k):
		return r.get(k) if hasattr(r, "get") else getattr(r, k, None)

	ds = list(taxes or [])
	co_vao = any(str(doc(r, "account_head") or "").startswith(TK_THUE_VAO + " ") or str(doc(r, "account_head") or "") == TK_THUE_VAO
		for r in ds)
	if not co_vao:
		return []
	return [i for i, r in enumerate(ds)
		if str(doc(r, "account_head") or "").startswith(TK_THUE_RA)
		and (doc(r, "charge_type") or "") == "On Net Total"
		and abs(float(doc(r, "rate") or 0)) < 1e-9]


def kiem_sau_bo(truoc, sau, thue_bo):
	"""THUẦN: chứng từ cũ sau khi bỏ dòng 33311 tự thêm có thay đổi ĐÚNG phần đó không.

	truoc, sau: {net_total, grand_total, thue_giu, advance_paid}; thue_giu là tổng
	thuế các dòng còn giữ. Chỉ được giảm tổng đúng bằng phần thuế bỏ (lệch tối đa
	1 đồng làm tròn); tiền hàng và thuế 1331 giữ nguyên; tiền đã ứng trước không
	được vượt tổng mới. Trả danh sách lý do, rỗng là đạt."""
	def f(d, k):
		return float((d or {}).get(k) or 0)

	loi = []
	if abs(f(truoc, "net_total") - f(sau, "net_total")) > 0.01:
		loi.append("tiền hàng đổi")
	if abs(f(truoc, "thue_giu") - f(sau, "thue_giu")) > 0.01:
		loi.append("thuế đầu vào đổi")
	if abs(f(truoc, "grand_total") - float(thue_bo or 0) - f(sau, "grand_total")) > 1:
		loi.append("tổng không giảm đúng phần thuế bỏ")
	if f(sau, "advance_paid") > f(sau, "grand_total") + 0.01:
		loi.append("đã ứng trước nhiều hơn tổng mới")
	return loi


TRUONG_TIEN = ("grand_total", "total_taxes_and_charges", "taxes_and_charges_added")


def tinh_bo_thue(cha, dong, bo, lam_tron=None):
	"""THUẦN: số mới của chứng từ CŨ khi bỏ các dòng thuế `bo`, chỉ bằng phép trừ.

	Không tính lại theo mẫu thuế hiện tại (mẫu có thể đã đổi từ ngày lập chứng từ,
	tính lại sẽ đổi luôn thuế 1331 đã ghi). cha: các trường tiền của chứng từ (cả
	base_*), rounded_total, disable_rounded_total. dong: các dòng thuế theo thứ tự
	{name, tax_amount, base_tax_amount, total, base_total, add_deduct_tax}.
	Trả (cha_moi, dong_moi) với dong_moi = [{name, idx, total, base_total}] của
	các dòng giữ lại. lam_tron(x) làm tròn tổng theo tiền tệ."""
	lam_tron = lam_tron or (lambda x: round(x))

	def f(d, k):
		return float(d.get(k) or 0)

	def dau(r):
		return -1.0 if (r.get("add_deduct_tax") or "Add") == "Deduct" else 1.0

	def tien(r, base=""):
		# Codex #553: có giảm giá trên tổng thì ERPNext cộng dồn theo số SAU giảm
		# (tax_amount_after_discount_amount), tax_amount vẫn là số trước giảm.
		k = base + "tax_amount_after_discount_amount"
		return f(r, k) if r.get(k) is not None else f(r, base + "tax_amount")

	tru, tru_base, dong_moi = 0.0, 0.0, []
	for i, r in enumerate(dong):
		if i in bo:
			tru += dau(r) * tien(r)
			tru_base += dau(r) * tien(r, "base_")
			continue
		dong_moi.append({"name": r.get("name"), "idx": len(dong_moi) + 1,
			"total": round(f(r, "total") - tru, 6), "base_total": round(f(r, "base_total") - tru_base, 6)})
	them = sum(tien(dong[i]) for i in bo if dau(dong[i]) > 0)
	them_base = sum(tien(dong[i], "base_") for i in bo if dau(dong[i]) > 0)
	moi = {}
	for k, d, db in (("grand_total", tru, tru_base), ("total_taxes_and_charges", tru, tru_base),
			("taxes_and_charges_added", them, them_base)):
		moi[k] = round(f(cha, k) - d, 6)
		moi["base_" + k] = round(f(cha, "base_" + k) - db, 6)
	if not int(cha.get("disable_rounded_total") or 0) and f(cha, "rounded_total"):
		for p in ("", "base_"):
			moi[p + "rounded_total"] = lam_tron(moi[p + "grand_total"])
			moi[p + "rounding_adjustment"] = round(moi[p + "rounded_total"] - moi[p + "grand_total"], 6)
	return moi, dong_moi


def chia_lich_tra(lich, tong, tong_base):
	"""THUẦN: lịch thanh toán (Payment Schedule) theo tổng mới của chứng từ cũ.

	Codex #553: đơn mua có lịch trả 100% theo tổng cũ; trừ thuế mà không sửa lịch
	thì lịch vẫn đòi tổng cũ. Chia lại theo tỷ lệ từng kỳ, kỳ cuối nhận phần dư làm
	tròn, giữ phần đã trả. Trả (cập nhật, lỗi): lỗi khi các kỳ không đủ 100% hoặc
	số đã trả của một kỳ vượt số mới."""
	def f(d, k):
		return float(d.get(k) or 0)

	if not lich:
		return [], []
	if abs(sum(f(r, "invoice_portion") for r in lich) - 100) > 0.01:
		return [], ["lịch trả không đủ 100%"]
	ra, da, da_base = [], 0.0, 0.0
	for i, r in enumerate(lich):
		cuoi = i == len(lich) - 1
		tien = round(tong - da, 2) if cuoi else round(tong * f(r, "invoice_portion") / 100, 2)
		tien_base = round(tong_base - da_base, 2) if cuoi else round(tong_base * f(r, "invoice_portion") / 100, 2)
		da, da_base = da + tien, da_base + tien_base
		if f(r, "paid_amount") + f(r, "discounted_amount") > tien + 0.01:
			return [], ["kỳ %s đã trả nhiều hơn số mới" % (i + 1)]
		ra.append({"name": r.get("name"), "payment_amount": tien,
			"outstanding": round(tien - f(r, "paid_amount") - f(r, "discounted_amount"), 2),
			"base_payment_amount": tien_base,
			"base_outstanding": round(tien_base - f(r, "base_paid_amount") - f(r, "discounted_amount"), 2)})
	return ra, []


def bo_thue_ra_chung_tu_mua(doc, method=None):
	"""Hook validate của Đơn mua, Phiếu nhập kho, Hoá đơn mua, Báo giá NCC."""
	if doc.get("docstatus") == 2:
		return
	_bo_dong_thue_ra(doc)
	if doc.get("doctype") == "Purchase Receipt":
		# v1054: phiếu nhập theo ngày nhập. Phải đứng sau bước bỏ dòng thừa, vì bước đó
		# tính lại bằng phép của lõi, tức là về lại 8% trên mẫu món.
		from vagabond.tinh_thue_ban_ra import phieu_nhap_theo_ngay

		phieu_nhap_theo_ngay(doc)


def _bo_dong_thue_ra(doc):
	bo = dong_thue_ra_tu_them(doc.get("taxes"))
	if not bo:
		return
	giu = [r for i, r in enumerate(doc.get("taxes") or []) if i not in bo]
	for i, r in enumerate(giu, 1):
		r.idx = i
	doc.set("taxes", giu)
	doc.calculate_taxes_and_totals()


def xoa_thue_rieng(doc):
	for dong in doc.get("items") or []:
		dong.item_tax_template = ""
		dong.item_tax_rate = "{}"


_CHUNG = [
	{"fieldname": O_CHON, "fieldtype": "Select", "label": "Thuế suất GTGT của đơn", "options": "\n".join([""] + CHON_DON),
		"insert_after": "tax_category", "allow_on_submit": 0,
		"description": "Chọn một mức thì hệ thống tự tính thuế cho cả đơn. Để trống: theo mẫu thuế như trước."},
	{"fieldname": O_GOM, "fieldtype": "Check", "label": "Đơn giá đã gồm thuế GTGT", "default": "0",
		"insert_after": O_CHON, "depends_on": "eval:doc." + O_CHON,
		"description": "Bật khi báo giá ghi giá đã gồm VAT. Tổng đơn giữ đúng giá báo, thuế được tách ra."},
]
_DONG = [{"fieldname": O_DONG, "fieldtype": "Select", "label": "Thuế suất của món", "options": "\n".join([""] + CHON_DONG),
	"insert_after": "item_tax_template", "depends_on": "eval:parent." + O_CHON + "=='" + NHIEU + "'"}]
# Phiếu nhập kho có ô cùng tên để ERPNext chép lựa chọn từ đơn mua sang.
TRUONG_MOI = {"Purchase Order": _CHUNG, "Purchase Order Item": _DONG,
	"Purchase Receipt": [dict(o, read_only=1) for o in _CHUNG], "Purchase Receipt Item": [dict(o, read_only=1) for o in _DONG]}


def dong_bo():
	from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
	create_custom_fields({"Purchase Order": [{
		"fieldname": "vgb_thue_theo_mau", "fieldtype": "Check", "default": "0",
		"label": "Dùng mẫu thuế đầu phiếu cho mọi món",
		"insert_after": "taxes_and_charges",
		"description": "Bật: mọi dòng theo mẫu đầu phiếu, kể cả khi sửa giá hoặc thêm món. Tắt: chọn thuế riêng từng món.",
	}]}, update=True)
