"""v1377 chạy thật: công nợ phải thu theo công ty khớp chứng từ nguồn.

Ba hoá đơn công nợ ghi sổ thật (hai người đặt cùng một mã số thuế, một tờ khách lẻ), một tờ đã
nằm trong phiếu đề nghị thanh toán. Đối chiếu màn, hai trang Excel, dư nợ hoá đơn và Nợ 131 của
từng khách. Chỉ đọc: gọi xong sổ cái và khách trên hoá đơn không đổi.
"""
import base64
import io
import json

import frappe
from frappe.utils import add_days, flt, today

from vagabond import cong_no as cn
from vagabond.khung import cong_cu_ds
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hach_toan_ban_1266 import _dung, _gl, _hd, _khach, _moc, _ple
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _luu
from vagabond.khung.kiem_that.thu_khop_tay_577 import _goi_bang, _ke_toan
from vagabond.khung.kiem_that.thu_khop_tay_gop_571 import _sales


@ca("v1377 công nợ theo công ty: hai người đặt một mã số thuế ra một dòng, đúng dư nợ và Nợ 131, Excel hai trang mở được")
def _theo_cong_ty():
	ct, _vat, mau, _tk, mon = _dung()
	_moc()
	mst, dau = "99%08d" % (int(frappe.generate_hash(length=8), 36) % 10 ** 8), "Mẫu " + frappe.generate_hash(length=8)
	k1, k2 = _khach(), _khach()
	to = []
	for kh, tien, lui, ma, ten in ((k1, 1000000, 40, mst, "Công ty TNHH " + dau), (k2, 300000, 5, mst, dau), (k1, 70000, 2, "", "Bán cho người tiêu dùng")):
		hd = _hd(ct, mau, "Công nợ", [(mon, tien)], khach=kh, ngay=add_days(today(), -lui))
		frappe.db.set_value("Sales Invoice", hd.name, dict(vgb_xhd_mst=ma, vgb_xhd_ten=ten, custom_hddt_so="KT1377" if kh == k2 else ""), update_modified=False)
		to.append(hd)
	p = _goi_bang(_sales(), lambda: cn.tao_phieu(k2, json.dumps([to[1].name])))
	nen._DA_TAO.append(("Vagabond Cong No", p["name"]))
	so = [_gl("Sales Invoice", h.name) for h in to]
	kt = _ke_toan()

	kq = _goi_bang(kt, lambda: cn.ds_khach_no(tim=mst, xem="cong_ty"))
	c = kq["cong_ty"]
	la("một dòng, tên pháp nhân, đủ hai tờ", [(v["mst"], v["ten"], v["so_hd"], v["tien"], v["tien_gom"]) for v in c["ds"]],
		[(mst, "Công ty TNHH " + dau, 2, 1300000.0, 300000.0)])
	hd = {d["name"]: d for d in c["ds"][0]["hd"]}
	for h, kh, s in zip(to[:2], (k1, k2), so):
		la("số đòi bằng dư nợ hoá đơn và Nợ 131 của đúng khách", (hd[h.name]["tien"], s[(h.debit_to, kh)]), (flt(h.outstanding_amount), flt(h.outstanding_amount)))
	la("tờ đã gom ghi mã phiếu, có số hoá đơn điện tử", (hd[to[1].name]["phieu"], hd[to[1].name]["hddt_so"], hd[to[0].name]["phieu"]), (p["ma_phieu"], "KT1377", ""))
	la("tổng hai cách xem bằng nhau", round(c["tong"], 2), round(kq["tong_ca_phieu"], 2))
	le = _goi_bang(kt, lambda: cn.ds_khach_no(tim=to[2].name, xem="cong_ty"))["cong_ty"]["ds"]
	la("tờ không mã số thuế vào Khách lẻ", [(v["mst"], v["ten"], v["tien"]) for v in le], [("", "Khách lẻ", 70000.0)])
	cu = _goi_bang(kt, lambda: cn.ds_khach_no(tim=mst, xem="cong_ty", ky="tuy_chon", den=add_days(today(), -30)))["cong_ty"]
	la("lọc tới ngày", (cu["so_hd"], cu["tong_loc"]), (1, 1000000.0))

	from openpyxl import load_workbook
	tep = _goi_bang(kt, lambda: cong_cu_ds.xuat_excel("cong_no", json.dumps({"tim": mst, "xem": "cong_ty"})))
	wb = load_workbook(io.BytesIO(base64.b64decode(tep["b64"])))
	la("hai trang", len(wb.worksheets), 2)
	a, b = [[list(r) for r in ws.iter_rows(values_only=True)] for ws in wb.worksheets]
	la("trang một", [(r[0], r[a[0].index("Còn phải đòi (đ)")]) for r in a[1:]], [(mst, 1300000)])
	la("trang hai", sorted((r[b[0].index("Hoá đơn")], r[b[0].index("Còn phải đòi (đ)")]) for r in b[1:]), sorted([(to[0].name, 1000000), (to[1].name, 300000)]))
	dung("bản theo người đặt vẫn xuất được một trang", len(load_workbook(io.BytesIO(base64.b64decode(
		_goi_bang(kt, lambda: cong_cu_ds.xuat_excel("cong_no", json.dumps({"tim": to[0].name})))["b64"]))).worksheets) == 1)

	la("sổ cái không đổi", [_gl("Sales Invoice", h.name) for h in to], so)
	la("khách trên hoá đơn không đổi", [frappe.db.get_value("Sales Invoice", h.name, "customer") for h in to], [k1, k2, k1])


@ca("v1395 tiền đã trả chưa trừ: bút toán Có phải thu dưới mã công ty hiện đúng số, trừ vào hoá đơn hay huỷ thì hết, sổ không đổi")
def _chua_tru():
	ct, _vat, mau, tk, mon = _dung()
	_moc()
	mst = "98%08d" % (int(frappe.generate_hash(length=8), 36) % 10 ** 8)
	nguoi, cty = _khach(), _khach()
	frappe.db.set_value("Customer", cty, "tax_id", mst, update_modified=False)
	hd = _hd(ct, mau, "Công nợ", [(mon, 1000000)], khach=nguoi)
	frappe.db.set_value("Sales Invoice", hd.name, dict(vgb_xhd_mst=mst, vgb_xhd_ten="Công ty TNHH Mẫu"), update_modified=False)
	# Một khoản trả chưa trỏ hoá đơn, một khoản trả trỏ thẳng hoá đơn của chính công ty.
	hd2 = _hd(ct, mau, "Công nợ", [(mon, 400000)], khach=cty)
	frappe.db.set_value("Sales Invoice", hd2.name, dict(vgb_xhd_mst=mst, vgb_xhd_ten="Công ty TNHH Mẫu"), update_modified=False)

	def tra(tien, tro=None):
		je = frappe.new_doc("Journal Entry")
		je.update(dict(company=ct, posting_date=today(), voucher_type="Journal Entry"))
		je.append("accounts", dict(account=tk, debit_in_account_currency=tien))
		je.append("accounts", dict(account=hd.debit_to, credit_in_account_currency=tien, party_type="Customer", party=cty,
			**(dict(reference_type="Sales Invoice", reference_name=tro) if tro else {})))
		je.flags.ignore_permissions = True
		_luu(je)
		je.submit()
		return je

	treo = tra(700000)
	tra(100000, hd2.name)
	kt = _ke_toan()
	xem = lambda: _goi_bang(kt, lambda: cn.ds_khach_no(tim=mst, xem="cong_ty"))["cong_ty"]  # noqa: E731
	so = (_gl("Journal Entry", treo.name), _gl("Sales Invoice", hd.name), _ple(hd.name))
	la("Có 131 đúng khách, đúng số", so[0][(hd.debit_to, cty)], -700000.0)
	v = xem()["ds"][0]
	la("chỉ khoản chưa trỏ hoá đơn", (v["chua_tru"], [(k["ma"], k["tien"]) for k in v["khoan_chua_tru"]]), (700000.0, [(treo.name, 700000.0)]))
	la("số nợ không tự bớt", v["tien"], 1000000.0 + 300000.0)
	from openpyxl import load_workbook
	tep = _goi_bang(kt, lambda: cong_cu_ds.xuat_excel("cong_no", json.dumps({"tim": mst, "xem": "cong_ty"})))
	ba = load_workbook(io.BytesIO(base64.b64decode(tep["b64"]))).worksheets
	la("trang ba", [list(r)[-2:] for r in ba[2].iter_rows(values_only=True)][1:], [[treo.name, 700000]])
	la("sổ cái, sổ công nợ không đổi", (_gl("Journal Entry", treo.name), _gl("Sales Invoice", hd.name), _ple(hd.name)), so)
	treo.reload()
	treo.flags.ignore_permissions = True
	treo.cancel()
	la("huỷ bút toán thì hết", xem()["ds"][0]["chua_tru"], 0)
