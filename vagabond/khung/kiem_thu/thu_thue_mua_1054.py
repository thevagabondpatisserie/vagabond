"""v1054: thuế trên đơn mua, phiếu nhập kho, Gom yêu cầu mua đổi theo ngày, từ 01/01/2027.

Anh Việt 25/12/2026: việc sang 10% hệ thống tự làm, không để nhân viên phải nhớ.
Bench tính tiền thật ở kiem_that/thu_thue_mua_1054.py.
"""
import datetime
from pathlib import Path

from vagabond import gom_mua as gm, thue_ban_ra as tb
from vagabond.khung.kiem_thu.nen import ca, dung, la

HAN = datetime.date(2026, 12, 31)

MAU_CU = (
	'{% set vat_rate = 8 %}{% for row in doc.items %}{% set row_rate = (row.item_tax_template.split("%")[0].split(" ")[-1] | float) '
	'if row.item_tax_template and "%" in row.item_tax_template else vat_rate %}{% set vat = row.amount * row_rate / 100 %}'
	'[{{ "{:g}".format(row_rate) }}%|{{ "{:,.0f}".format(vat) }}|{{ "{:,.0f}".format(row.amount + vat) }}]{% endfor %}')


@ca("v1054 ngày tính thuế: đơn mua theo ngày cần hàng, đầu đơn trống thì ngày sớm nhất trên dòng, phiếu nhập theo ngày nhập")
def _ngay():
	d = lambda *n: [{"schedule_date": x} for x in n]  # noqa: E731
	la("đầu đơn", tb.ngay_tinh_thue({"schedule_date": "2027-01-02", "transaction_date": "2026-12-28", "items": d("2026-12-30")}), "2027-01-02")
	la("đầu đơn trống", tb.ngay_tinh_thue({"transaction_date": "2026-12-28", "items": d("2027-01-05", None, "2027-01-03")}), "2027-01-03")
	la("không ngày cần", tb.ngay_tinh_thue({"transaction_date": "2026-12-28", "items": d(None)}), "2026-12-28")
	la("phiếu nhập", tb.ngay_tinh_thue({"posting_date": "2026-12-31", "items": d("2027-01-03")}), "2026-12-31")
	la("phiếu đặt bán như cũ", tb.ngay_tinh_thue({"delivery_date": "2027-01-02", "transaction_date": "2026-12-20"}), "2027-01-02")


def _nhom(*mon):
	"""mon: (mã, thuế, ngày cần), mỗi món 1 đơn vị giá 100.000."""
	return gm.gom([{"ten": "D" + m, "phieu": "P" + m, "ma": m, "xin": 1, "ngay": n} for m, _t, n in mon],
		{m: "NCC" for m, _t, _n in mon}, gia={m: 100000 for m, _t, _n in mon}, thue={m: t for m, t, _n in mon if t is not None})


@ca("v1054 Gom yêu cầu mua: thuế ước theo đúng ngày cần hàng mà đơn sẽ mang, món khác 8% giữ nguyên")
def _gom():
	def tinh(hom_nay, *mon):
		g = gm.doi_thue_theo_ngay(_nhom(*mon), hom_nay, HAN)[0]
		return [m["thue"] for m in g["mon"]], g["tien_thue"]
	la("cần 31/12", tinh("2026-12-28", ("A", 8, "2026-12-31")), ([8], 8000))
	la("cần 02/01, bấm từ tháng 12", tinh("2026-12-28", ("A", 8, "2027-01-02")), ([10], 10000))
	la("quá hẹn từ tháng 12, bấm trong tháng 1", tinh("2027-01-02", ("A", 8, "2026-12-20")), ([10], 10000))
	la("không ngày cần thì theo hôm nay", (tinh("2026-12-31", ("A", 8, None)), tinh("2027-01-01", ("A", 8, None))), (([8], 8000), ([10], 10000)))
	la("một đơn hai ngày: theo ngày sớm nhất như đơn lập ra", tinh("2026-12-28", ("A", 8, "2026-12-30"), ("B", 8, "2027-01-02")), ([8, 8], 16000))
	la("0, 5, 10 và chưa khai", tinh("2027-01-01", ("A", 0, None), ("B", 5, None), ("C", 10, None), ("D", None, None)), ([0, 5, 10, None], 15000))


@ca("v1054 đăng ký: đơn mua, phiếu nhập kho cùng tính thuế theo ngày; hoá đơn mua không đi đường này vì theo hoá đơn nhà cung cấp")
def _dang_ky():
	goc = Path(tb.__file__).parent
	hk = (goc / "hooks.py").read_text(encoding="utf-8")
	dung("đơn mua", '"Purchase Order": "vagabond.tinh_thue_ban_ra.DonMua"' in hk)
	import sys
	from types import SimpleNamespace as NS
	from unittest.mock import patch

	from vagabond import thue_don_mua as tm

	thu_tu = []
	with patch.object(tm, "_bo_dong_thue_ra", lambda d: thu_tu.append("bỏ dòng thừa")), \
			patch.dict(sys.modules, {"vagabond.tinh_thue_ban_ra": NS(phieu_nhap_theo_ngay=lambda d: thu_tu.append("theo ngày"))}):
		tm.bo_thue_ra_chung_tu_mua({"doctype": "Purchase Receipt", "docstatus": 0})
		la("phiếu nhập: bỏ dòng thừa trước, đổi theo ngày sau", thu_tu, ["bỏ dòng thừa", "theo ngày"])
		for doc in ({"doctype": "Purchase Invoice", "docstatus": 0}, {"doctype": "Purchase Receipt", "docstatus": 2}):
			thu_tu.clear()
			tm.bo_thue_ra_chung_tu_mua(doc)
			dung("hoá đơn mua, phiếu đã huỷ không đổi theo ngày", "theo ngày" not in thu_tu)
	for dt in ("Purchase Order", "Purchase Receipt"):
		la("ô nhớ của " + dt, [o["fieldname"] for o in tb.TRUONG_MOI[dt]], [tb.TRUONG_CO])
	dung("hoá đơn mua không có ô nhớ", "Purchase Invoice" not in tb.TRUONG_MOI)
	la("dòng thuế mua nhớ mức gốc", tb.TRUONG_MOI["Purchase Taxes and Charges"][0]["fieldname"], tb.TRUONG_GOC)


@ca("v1054 bản in Đơn đặt hàng: thuế từng món theo mức đơn đã tính, không theo tên mẫu 8%; giá đã gồm thuế không cộng thêm; không thuế không ghi 8%")
def _ban_in():
	from vagabond import in_don_mua as im

	tk = "1331 - Thuế - TV"
	mon = {"amount": 100000, "item_tax_template": "GTGT 8% - TV", "item_tax_rate": '{"%s": 10}' % tk}
	doc = lambda **k: dict({"taxes": [{"account_head": tk, "rate": 10}]}, **k)  # noqa: E731
	la("đã đổi 10%", im.vgb_thue_in(doc(), mon), {"nhan": "10%", "vat": 10000.0, "tien": 110000.0})
	la("mức riêng 5%", im.vgb_thue_in(doc(), dict(mon, item_tax_rate='{"%s": 5}' % tk))["nhan"], "5%")
	la("mức riêng 0%", im.vgb_thue_in(doc(), dict(mon, item_tax_rate='{"%s": 0}' % tk)), {"nhan": "0%", "vat": 0.0, "tien": 100000.0})
	la("theo dòng thuế đầu đơn", im.vgb_thue_in(doc(), {"amount": 100000, "item_tax_rate": "{}"})["vat"], 10000.0)
	la("giá đã gồm thuế", im.vgb_thue_in({"taxes": [{"account_head": tk, "rate": 10, "included_in_print_rate": 1}]}, dict(mon, amount=110000)),
		{"nhan": "10%", "vat": 10000.0, "tien": 110000.0})
	la("không có dòng thuế", im.vgb_thue_in({"taxes": []}, mon), {"nhan": "-", "vat": 0.0, "tien": 100000.0})
	la("mẫu không chịu thuế", im.vgb_thue_in({"taxes": [], "taxes_and_charges": "Không chịu thuế - TV"}, mon)["nhan"], "KCT")
	moi = im.sua_mau_in(MAU_CU)
	dung("không còn đọc tên mẫu thuế", moi and "item_tax_template" not in moi and "row_rate" not in moi)
	la("chạy lại không đổi", im.sua_mau_in(moi), moi)
	la("mẫu đã bị sửa khác đi thì không đoán", im.sua_mau_in(MAU_CU.replace("row.amount + vat", "row.amount")), None)
	hk = (Path(tb.__file__).parent / "hooks.py").read_text(encoding="utf-8")
	dung("đăng ký hàm in và bước sửa mẫu", '"vagabond.in_don_mua.vgb_thue_in"' in hk and 'after_migrate.append("vagabond.in_don_mua.sua_mau_in_tren_site")' in hk)
