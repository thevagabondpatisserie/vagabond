"""v1180 ca TÍCH HỢP (Codex #1183): tin chuông riêng của ai chỉ người đó đọc được.

Ghi bằng đường gửi thật (kenh_zalo._ghi_hop_thu), đọc bằng cửa thật (chuong.thong_bao, chuong.dem) dưới từng tài khoản,
qua bộ lọc SQL của Frappe thật. Tài khoản, mạng, dòng tin đều của ca; sổ tin có sẵn trên site không được đọc (#592)."""

from unittest.mock import patch

import frappe

from vagabond import chuong, kenh_zalo
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la

DT_TIN = "Vagabond Tin Kenh"


def _nguoi(ten, vai=()):
	u = frappe.get_doc({"doctype": "User", "email": "%s-%s@example.com" % (ten, frappe.generate_hash(length=8)), "first_name": "Kiểm thử 1180",
		"send_welcome_email": 0, "user_type": "System User", "roles": [{"role": r} for r in vai]})
	u.flags.ignore_permissions = True
	u.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User", u.name))
	return u.name


@ca("v1180 thật: chuông riêng chỉ đúng người thấy, giám đốc và đồng nghiệp không thấy; tin chung của Nhân sự theo đúng quyền; ghi lại không thêm dòng")
def _chuong_rieng():
	dau = frappe.generate_hash(length=10)
	a, b, la_ai, kt, gd = _nguoi("a"), _nguoi("b"), _nguoi("khac"), _nguoi("kt", ["Accounts Manager"]), _nguoi("gd", ["AP Giám đốc"])
	tin = {"loai": "viec", "chu_de": "tuyen_dung", "tieu_de": "Mạng kiểm " + dau, "dong": ["Địa chỉ 203.0.113.9 " + dau],
		"khoa": "kt1180:" + dau, "ma_tin": "ns_diem_lech", "chuong_rieng": lambda: {a: {}, b: {"tieu_de": "Bạn kiểm " + dau, "dong": ["Chỉ b " + dau]}}}
	chung = {"loai": "viec", "chu_de": "tuyen_dung", "tieu_de": "Kỳ công kiểm " + dau, "dong": [], "khoa": "kt1180c:" + dau, "ma_tin": "ns_khoa_ky"}
	with patch.object(kenh_zalo, "_cac_nhom", lambda: []):
		la("không có dòng nào gửi Zalo", kenh_zalo._ghi_hop_thu(dict(tin)), [])
		kenh_zalo._ghi_hop_thu(dict(tin))
		kenh_zalo._ghi_hop_thu(dict(chung))
	ds = frappe.get_all(DT_TIN, filters={"noi_dung": ["like", "%" + dau + "%"]}, fields=["name", "nhom", "nguoi_giu", "trang_thai"], limit_page_length=0)
	la("ba dòng sổ, ghi lại không thêm", sorted((d.nguoi_giu or "", d.trang_thai) for d in ds), sorted([("", "Trong app"), (a, "Trong app"), (b, "Trong app")]))
	ten = [d.name for d in ds]
	goc = frappe.get_all

	def chi_tin_ca(dt, *p, **k):
		if dt == DT_TIN:
			k = dict(k, filters=list(k.get("filters") or []) + [["name", "in", ten]])
		return goc(dt, *p, **k)

	def doc(ai):
		cu = frappe.session.user
		try:
			frappe.set_user(ai)
			with patch.object(frappe, "get_all", chi_tin_ca):
				tb = chuong.thong_bao()["ds"]
				la("số đỏ khớp số tin " + ai.split("-")[0], chuong.dem()["tin"], len(tb))
				return [x["tieu_de"] for x in tb], " ".join(x["than"] for x in tb)
		finally:
			frappe.set_user(cu)

	so, than = doc(a)
	la("a đọc đúng một tin", len(so), 1)
	dung("a đọc đủ nội dung chung", "203.0.113.9" in than and "Chỉ b" not in than)
	so, than = doc(b)
	la("b đọc đúng một tin", len(so), 1)
	dung("b đọc phần của mình", "Chỉ b" in than and "203.0.113.9" not in than)
	la("đồng nghiệp khác không thấy gì", doc(la_ai), ([], ""))
	for ai in (kt, gd):
		so, than = doc(ai)
		la("chỉ thấy tin chung, không thấy bản riêng", (len(so), "Chỉ b" in than, "203.0.113.9" in than), (1, False, False))
