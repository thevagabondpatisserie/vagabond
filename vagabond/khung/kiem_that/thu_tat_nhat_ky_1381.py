"""v1382 ca TÍCH HỢP: nhóm Zalo thôi nhận nhật ký cuối ngày, tin còn ở chuông (anh Việt 01/01/2027).

Bản giả không trả lời được: bản vá có ghi được lên bảng thật không, và chuông đọc SQL thật có ra tin vừa
chuyển không. Luật #592: nhóm và dòng tin do ca dựng, bản vá chỉ thấy các nhóm đó."""

from unittest.mock import patch

import frappe

from vagabond import chuong, kenh_zalo
from vagabond.khung.kiem_that.nen import ca, la

DT_NHOM, DT_TIN = "Vagabond Kenh Zalo", "Vagabond Tin Kenh"


@ca("v1382 thật: bản vá execute() bỏ nhật ký khỏi nhóm giả, tin đang giữ sang chuông, chạy lại không đổi")
def _ban_va_1381():
	from vagabond.patches import v1381_tat_nhat_ky_nhom as vp

	dau = frappe.generate_hash(length=10)

	def nhom(so, tin_nhan, bat=1):
		d = frappe.get_doc(dict(doctype=DT_NHOM, parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=950 + so, ten_nhom="Nhóm kiểm 1381", tin_nhan=tin_nhan, bat=bat, chat_id="n%s-%s" % (so, dau)))
		d.name = "KIEM1381-" + frappe.generate_hash(length=8)
		d.db_insert()
		return d.name

	ten = [nhom(1, "v12_kho, b2_kho"), nhom(2, "b2_kho"), nhom(3, "")]
	ngoai = nhom(4, "b2_kho, v12_kho")

	def tin(so, ma, chat):
		kenh_zalo._them_dong({"loai": "thong_bao", "chu_de": "kho", "ma_tin": ma}, "Việc kiểm %s %s" % (so, dau),
			{"ten_nhom": "Nhóm kiểm 1381", "chat_id": chat + "-" + dau}, "K1381-%s-%s" % (so, dau), kenh_zalo.HOAN_GOM)

	tin(1, "kho_da_nhap", "n1")
	tin(2, "kho_nhap_cho_kiem", "n1")
	tin(3, "kho_da_nhap", "rieng")
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == DT_NHOM:
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		la("hai nhóm đổi, một tin chuyển", vp.execute(), (2, 1))
		la("chạy lại không đổi", vp.execute(), (0, 0))
	doc = lambda n: tuple(frappe.db.get_value(DT_NHOM, n, ["tin_nhan", "bat"]))  # noqa: E731
	la("nhóm còn tin khác", doc(ten[0]), ("v12_kho", 1))
	la("nhóm chỉ nhận nhật ký thì tắt", doc(ten[1]), ("b2_kho", 0))
	la("nhóm ngoài phạm vi giữ nguyên", doc(ngoai), ("b2_kho, v12_kho", 1))
	tt = lambda so: frappe.db.get_value(DT_TIN, "K1381-%s-%s" % (so, dau), "trang_thai")  # noqa: E731
	la("chỉ nhật ký của nhóm chuyển sang chuông", [tt(1), tt(2), tt(3)], ["Trong app", "Hoãn gom", "Hoãn gom"])
	la("chuông đọc ra đúng một tin", len([d for d in chuong._doc_tin(["kho_da_nhap"]) if dau in d.noi_dung]), 1)
