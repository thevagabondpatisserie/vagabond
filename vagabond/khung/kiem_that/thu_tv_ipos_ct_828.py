"""v828 bench: Ghi chính thức hàng loạt người thử việc chuyển từ iPOS, trên ERPNext thật.

Tầng khung đã kiểm phép tính ngày và thứ tự khoá. Tầng này hỏi điều tầng khung không trả lời
được: hồ sơ và Employee thật do đường chuyển iPOS tạo, ô final_confirmation_date thật, dòng việc
nhắc hết sau khi ghi, và vai thật bị chặn.

Dữ liệu giả, riêng của ca: người giả tạo bằng tệp iPOS giả (email example.com); mọi lời gọi đọc
và ghi đều truyền danh sách hồ sơ của ca (chi_hs), không đụng hồ sơ thật của site."""
import datetime
import json
import uuid
from unittest.mock import patch

import frappe

from vagabond import chuyen_ho_so as ch
from vagabond import ho_so_nhan_su as hs_m
from vagabond import thu_viec as tv
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_cong_703 import _dong, _tep
from vagabond.khung.kiem_that.thu_onboard_699 import _bo_phan


def _nguoi(email, vai):
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 828",
			"send_welcome_email": 0, "user_type": "System User", "roles": [{"role": r} for r in vai if frappe.db.exists("Role", r)]})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	return email


@ca("v828 ghi chính thức hàng loạt trên Employee thật: người đủ 60 ngày được ghi, người chưa đủ và người đã có ngày chính thức giữ nguyên, bấm lại không ghi hai lần, dòng việc nhắc chỉ còn người chưa đủ")
def _ghi_hang_loat():
	tag = uuid.uuid4().hex[:6]
	bp = _bo_phan()
	hn = frappe.utils.getdate()
	vao_cu, vao_moi = hn - datetime.timedelta(days=100), hn - datetime.timedelta(days=10)
	a = _dong("CA%s" % tag, "Kiểm Thử Lâu %s" % tag, "ca%s@example.com" % tag)
	b = _dong("CB%s" % tag, "Kiểm Thử Mới %s" % tag, "cb%s@example.com" % tag)
	c = _dong("CC%s" % tag, "Kiểm Thử Chính Thức %s" % tag, "cc%s@example.com" % tag)
	d = _dong("CD%s" % tag, "Kiểm Thử Đã Nhập %s" % tag, "cd%s@example.com" % tag)
	a[8], a[12] = vao_cu.strftime("%d/%m/%Y"), "Đang thử việc"
	d[8], d[12] = vao_cu.strftime("%d/%m/%Y"), "Đang thử việc"
	b[8], b[12] = vao_moi.strftime("%d/%m/%Y"), "Đang thử việc"
	with patch.object(frappe, "sendmail", lambda *x, **k: None):
		kq = ch.lam_chuyen(_tep([a, b, c, d]), json.dumps([a[1], b[1], c[1], d[1]]), json.dumps({"SERVER-KT": bp}), chi_hs=[])
	hs = [t["ho_so"] for t in kq["tao"]]
	nv = [t["nhan_vien"] for t in kq["tao"]]
	for h, e in zip(hs, nv):
		nen._DA_TAO.append((hs_m.DT, h))
		nen._DA_TAO.append(("Employee", e))
	la("bốn người", len(hs), 4)
	ten = {h: frappe.db.get_value(hs_m.DT, h, "ho_ten") for h in hs}
	h_a = [h for h in hs if ten[h].startswith("Kiểm Thử Lâu")][0]
	h_b = [h for h in hs if ten[h].startswith("Kiểm Thử Mới")][0]
	h_d = [h for h in hs if ten[h].startswith("Kiểm Thử Đã Nhập")][0]
	e_a, e_b = frappe.db.get_value(hs_m.DT, h_a, "nhan_vien"), frappe.db.get_value(hs_m.DT, h_b, "nhan_vien")
	# Codex #800: Kế toán đã nhập ngày chính thức thẳng trên Employee, hồ sơ vẫn ghi Đang thử việc.
	e_d, ngay_d = frappe.db.get_value(hs_m.DT, h_d, "nhan_vien"), str(vao_cu + datetime.timedelta(days=45))
	frappe.db.set_value("Employee", e_d, "final_confirmation_date", ngay_d)
	kh = tv.ke_hoach_ct(tv.ds_tv_ipos(chi_hs=hs), hn)
	la("người chính thức không vào danh sách", sorted(d["ho_so"] for d in kh["dong"]), sorted([h_a, h_b]))
	la("xem trước", {d["ho_so"]: d["kq"] for d in kh["dong"]}, {h_a: tv.CT_SE_GHI, h_b: tv.CT_CHUA_TOI})
	r = tv.lam_ghi_ct(chi_hs=hs)
	ngay = str(vao_cu + datetime.timedelta(days=60))
	la("đã ghi một người", r["da_ghi"], 1)
	la("Employee thật có ngày chính thức", str(frappe.db.get_value("Employee", e_a, "final_confirmation_date")), ngay)
	la("hồ sơ Chính thức", (frappe.db.get_value(hs_m.DT, h_a, "tv_ipos"), str(frappe.db.get_value(hs_m.DT, h_a, "tv_ipos_xong"))), ("Chính thức", ngay))
	la("ngày Kế toán đã nhập giữ nguyên", (str(frappe.db.get_value("Employee", e_d, "final_confirmation_date")), frappe.db.get_value(hs_m.DT, h_d, "tv_ipos")),
		(ngay_d, "Đang thử việc"))
	la("người chưa đủ giữ nguyên", (frappe.db.get_value("Employee", e_b, "final_confirmation_date"), frappe.db.get_value(hs_m.DT, h_b, "tv_ipos")),
		(None, "Đang thử việc"))
	dung("nhật ký hồ sơ", "Ghi chính thức hàng loạt" in (frappe.db.get_value(hs_m.DT, h_a, "nhat_ky") or ""))
	la("bấm lại không ghi hai lần", tv.lam_ghi_ct(chi_hs=hs)["da_ghi"], 0)
	# v914 (anh Việt 19/12/2026): người chưa tới ngày chính thức không có dòng việc chờ duyệt.
	la("không còn dòng việc: người còn lại chưa tới hạn", [(x["ma"], x["mo"]) for x in tv.viec_tv_ipos(chi_hs=hs)], [])


@ca("v828 quyền với vai thật: Sales không xem trước, không ghi chính thức hàng loạt")
def _quyen():
	cu = frappe.session.user
	sales = _nguoi("kiem-828-sales@example.invalid", ["Sales User"])
	goi = []
	# Chặn đường đọc và ghi thật: nếu cổng quyền hỏng, ca không đọc hay ghi hồ sơ thật nào của site.
	with patch.object(tv, "ds_tv_ipos", lambda chi_hs=None: goi.append("doc") or []), \
			patch.object(tv, "lam_ghi_ct", lambda chi_hs=None: goi.append("ghi")):
		frappe.set_user(sales)
		try:
			for ten, ham in (("xem trước", tv.chay_thu_ct), ("ghi", tv.ghi_ct)):
				try:
					ham()
					dung("Sales %s phải bị chặn" % ten, False)
				except frappe.PermissionError:
					frappe.clear_messages()
					dung("Sales %s bị chặn" % ten, True)
		finally:
			frappe.set_user(cu)
	la("không chạm dữ liệu", goi, [])
