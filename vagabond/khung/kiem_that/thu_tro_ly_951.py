"""v951 bench: hoi() ghi nhật ký có Loại trả lời, cau_thieu đọc đúng, danh_dau_bo_sung lưu thật, quyền thật.

Tầng khung kiểm phép chọn và chốt câu. Tầng này hỏi điều tầng khung không trả lời được: ô Loại trả lời,
Đã bổ sung có thật trên doctype không, bộ lọc ngày đúng không, quản lý thường có mở được danh sách không.

Mô hình AI giả (thay _chon_bang_ai và _goi_mo_hinh), không gọi mạng, không ghi chi phí. Cài đặt RIÊNG của ca.
Mọi truy vấn nhật ký (danh sách lẫn phép đếm hạn mức) bị khoá ngay ở điều kiện lọc vào các mã do ca tạo,
nên dòng thật không bị đọc, không bị đếm, không bị sửa.
"""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, nowdate

from vagabond import tro_ly, tro_ly_so_tay
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la

S = "Vagabond Settings"
_MA = []


def _cua_rieng(ham):
	"""Thêm điều kiện mã do ca tạo vào chính truy vấn, trước khi đọc."""
	return lambda loc: ham(dict(loc, name=["in", list(_MA) or ["khong-co-951"]]))


def _cach_ly():
	del _MA[:]
	return patch.multiple(tro_ly, _dem=_cua_rieng(tro_ly._dem), _doc_dong=_cua_rieng(tro_ly._doc_dong))


def _hoi(cau, chon, tra=""):
	"""Gọi thật hoi() với kết quả mô hình giả, trả (loại, mã nhật ký)."""
	with patch.object(tro_ly, "_chon_bang_ai", lambda *a: chon), patch.object(tro_ly, "_goi_mo_hinh", lambda *a: (tra, "mo-hinh-gia")):
		r = tro_ly.hoi(cau, "Trang chủ")
	_MA.append(r["nhat_ky"])
	_DA_TAO.append((tro_ly.NHAT_KY, r["nhat_ky"]))
	return r["loai"], r["nhat_ky"]


def _cua_ca(dau, so_ngay=30):
	return [x for x in tro_ly.cau_thieu(so_ngay)["ds"] if x["cau"].startswith(dau)]


@ca("v951 trợ lý thật: câu theo sổ tay, gợi ý, thiếu ghi đúng Loại; danh sách câu thiếu gom, đánh dấu và quay lại khi có người hỏi lại")
def _luong():
	with _cach_ly():
		_chay_luong()


def _chay_luong():
	for o, v in (("tro_ly_bat", 1), ("tro_ly_luot_ngay", 1000), ("tro_ly_luot_thang", 1000000)):
		frappe.db.set_single_value(S, o, v)
	frappe.clear_document_cache(S, S)
	st = tro_ly_so_tay.so_tay()
	muc = [m for m in st if m.get("loai") == "so_tay"][:1]
	man = [m for m in st if m.get("loai") == "man" and m.get("duong")][:1]
	dung("sổ tay thật có mục và màn", muc and man)
	dau = "Kiem 951 " + frappe.generate_hash(length=8)
	thieu = {"muc": [], "man": [], "trong_app": True, "linh_vuc": ""}
	co = _hoi(dau + " a", {"muc": muc, "man": [], "trong_app": True, "linh_vuc": ""}, "NGUON: SO_TAY\nLàm theo mục.")
	gy = _hoi(dau + " b", {"muc": [], "man": man, "trong_app": True, "linh_vuc": ""}, "NGUON: GOI_Y\nMở màn (%s)." % man[0]["duong"])
	t1 = _hoi(dau + " c?", thieu)
	la("phép đếm chỉ thấy dòng của ca", tro_ly._dem({}), 3)
	la("loại trả ra", (co[0], gy[0], t1[0]), ("so_tay", "goi_y", "thieu"))
	la("loại lưu thật", [frappe.db.get_value(tro_ly.NHAT_KY, x[1], "loai_tra_loi") for x in (co, gy, t1)],
		["Theo sổ tay", "AI gợi ý", "Sổ tay thiếu"])
	la("danh sách chỉ có câu gợi ý và câu thiếu", sorted(x["cau"] for x in _cua_ca(dau)), [dau + " b", dau + " c?"])

	la("đánh dấu", tro_ly.danh_dau_bo_sung(frappe.as_json([t1[1]]), 1), {"so": 1})
	la("đã bổ sung", [x["da"] for x in _cua_ca(dau + " c")], [1])
	t2 = _hoi(dau + " C", thieu)
	la("có người hỏi lại thì về cần bổ sung, gộp một thẻ", [(x["da"], x["lan"], sorted(x["ten"])) for x in _cua_ca(dau + " ")
		if x["loai"] == "Sổ tay thiếu"], [(0, 2, sorted([t1[1], t2[1]]))])
	tro_ly.bao_loi(co[1], "")
	la("câu bị báo sai vào danh sách", [x["cau"] for x in _cua_ca(dau) if x["loai"] == "Bị báo sai"], [dau + " a"])
	frappe.db.set_value(tro_ly.NHAT_KY, gy[1], "ngay", add_days(nowdate(), -7))
	dung("câu 7 ngày trước nằm ngoài khoảng 7 ngày", dau + " b" not in [x["cau"] for x in _cua_ca(dau, 7)])
	dung("nằm trong khoảng 30 ngày", dau + " b" in [x["cau"] for x in _cua_ca(dau, 30)])


@ca("v951 trợ lý thật: quản lý thường không mở được danh sách câu thiếu và không đánh dấu được; mã lạ bị chặn")
def _quyen():
	def loi(ham):
		try:
			ham()
			return "ok"
		except frappe.ValidationError as e:
			return str(e)

	dung("mã lạ", "Không thấy câu này" in loi(lambda: tro_ly.danh_dau_bo_sung('["khong-co-951"]', 1)))
	dung("khoảng ngày lạ", "Khoảng ngày" in loi(lambda: tro_ly.cau_thieu(5000)))
	u = frappe.get_doc({"doctype": "User", "email": "kt951-%s@example.test" % frappe.generate_hash(length=8), "first_name": "Kiểm trợ lý 951",
		"enabled": 1, "send_welcome_email": 0, "roles": [{"role": "Sales Manager"}]}).insert(ignore_permissions=True)
	_DA_TAO.append(("User", u.name))
	cu = frappe.session.user
	frappe.set_user(u.name)
	try:
		dung("không đọc được", "Chỉ giám đốc" in loi(lambda: tro_ly.cau_thieu(30)))
		dung("không đánh dấu được", "Chỉ giám đốc" in loi(lambda: tro_ly.danh_dau_bo_sung("[]", 1)))
	finally:
		frappe.set_user(cu)


nen.cai_dat_rieng_cho_tep(__name__, S)


@ca("v1222 trợ lý thật: câu từ Zalo riêng lưu một dòng không nội dung, vẫn tính lượt, không lên danh sách câu thiếu (Codex #1243)")
def _rieng():
	with _cach_ly():
		for o, v in (("tro_ly_bat", 1), ("tro_ly_luot_ngay", 1000), ("tro_ly_luot_thang", 1000000)):
			frappe.db.set_single_value(S, o, v)
		frappe.clear_document_cache(S, S)
		cau = "Kiem 1222 rieng " + frappe.generate_hash(length=8)
		with patch.object(tro_ly, "_chon_bang_ai", lambda *a: {"muc": [], "man": [], "trong_app": True, "linh_vuc": ""}):
			r = tro_ly.tra_cuu(cau, kenh="Zalo", rieng=1)
		_MA.append(r["nhat_ky"])
		_DA_TAO.append((tro_ly.NHAT_KY, r["nhat_ky"]))
		d = frappe.db.get_value(tro_ly.NHAT_KY, r["nhat_ky"], ["cau_hoi", "tra_loi", "man", "nguon", "kenh"], as_dict=True)
		la("không nội dung", [d.cau_hoi or "", d.tra_loi or "", d.man or "", d.nguon or "", d.kenh], ["", "", "", "", "Zalo"])
		la("vẫn tính lượt", tro_ly._dem({}), 1)
		la("không lên danh sách câu thiếu", tro_ly.cau_thieu(30)["ds"], [])
