"""v1146 trên ERPNext thật: bản nhớ cho máy quét Facebook đi qua Redis và Response thật; mã thanh toán đọc theo lô.

Trang, hoá đơn và mã đều mang tên riêng của ca, không đọc bản ghi thật."""
import frappe
from frappe.utils import set_request
from werkzeug.exceptions import HTTPException
from werkzeug.wrappers import Response

from vagabond import doi_soat_vendor as V, may_quet as mq
from vagabond.khung.kiem_that.nen import ca, la


@ca("v1146: Facebook quét lần hai nhận bản đã dựng qua Redis thật, bỏ mã phiên; khách thường không nhận bản nhớ")
def _quet():
	duong = "/mon/ca1146-" + frappe.generate_hash(length=8)
	goc = {k: getattr(frappe.local, k) for k in ("request", "request_ip") if hasattr(frappe.local, k)}
	user, than = frappe.session.user, '<meta name="csrf-token" content="GIA"><title>Bánh thử</title>'

	def mo(ua):
		set_request(method="GET", path=duong, base_url="https://thevagabondpatisserie.com", headers={"User-Agent": ua, "Host": "thevagabondpatisserie.com"})
		frappe.local.request_ip = "192.0.2.1"
		try:
			mq.truoc_request()
		except HTTPException as e:
			tra = e.get_response(frappe.local.request.environ)
			return tra.status_code, tra.mimetype, tra.get_data(as_text=True)
		frappe.call("vagabond.may_quet.sau_request", response=Response(than, content_type="text/html; charset=utf-8"), request=frappe.local.request)
		return None
	try:
		frappe.set_user("Guest")
		la("khách mở trước, không nhớ", [mo("Mozilla/5.0 Safari"), mo("facebookexternalhit/1.1")], [None, None])
		la("lượt quét sau", mo("facebookexternalhit/1.1"), (200, "text/html", than.replace("GIA", "")))
		la("khách thường vẫn dựng mới", mo("Mozilla/5.0 Safari"), None)
		la("hai hàm móc đã đăng ký", ["vagabond.may_quet.truoc_request" in frappe.get_hooks("before_request"),
			"vagabond.may_quet.sau_request" in frappe.get_hooks("after_request")], [True, True])
	finally:
		frappe.set_user(user)
		frappe.cache().delete_value(mq.TIEN_TO + duong)
		for k in ("request", "request_ip"):
			if k in goc:
				setattr(frappe.local, k, goc[k])
			elif hasattr(frappe.local, k):
				delattr(frappe.local, k)


@ca("v1146: mã tham chiếu các dòng thanh toán đọc theo lô đúng hoá đơn, bỏ mã trống và dòng của loại chứng từ khác")
def _ma():
	r = "CA1146-" + frappe.generate_hash(length=8)
	for i, (cha, loai, ma) in enumerate(((r + "A", "Sales Invoice", "GD-A1"), (r + "A", "Sales Invoice", ""), (r + "A", "Sales Invoice", "GD-A2"),
			(r + "B", "Sales Invoice", "GD-B1"), (r + "B", "Sales Order", "GD-KHAC"))):
		frappe.get_doc({"doctype": "Vagabond Dong Thanh Toan", "name": "%s-%d" % (r, i), "parent": cha, "parenttype": loai, "parentfield": "ca1146", "idx": i + 1,
			"pt": "", "so_tien": 1000, "ma_tham_chieu": ma}).db_insert()
	ra = V._ma_dong_tt([r + "A", r + "B", r + "C"])
	la("đúng mã từng bill", {k[-1]: sorted(v) for k, v in ra.items()}, {"A": ["GD-A1", "GD-A2"], "B": ["GD-B1"]})
