"""v816 ca TÍCH HỢP cho việc gom 138 loại tin Zalo nội bộ thành 34 loại.

Bản vá v816_gom_tin_zalo đổi ô Tin nhận của nhóm Zalo từ mã tin cũ sang mã gom
(kenh_zalo.doi_sang_tin_gop). Ca dựng ba nhóm GIẢ trong bảng con zalo_nhom của Vagabond
Settings, cho bản vá chỉ thấy các nhóm đó (không đọc, không sửa nhóm thật, luật #592),
gọi thật execute() hai lần, đọc lại cột tin_nhan từ cơ sở dữ liệu, và chốt nhóm thật giữ
nguyên. Mọi thứ lùi về điểm lưu, xem nen.py.
"""

from unittest.mock import patch

import frappe

from vagabond.khung.kiem_that.nen import ca, dung, la


def _nhom_that():
	return {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo",
		filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}, fields=["name", "tin_nhan"], limit_page_length=0)}


def _dung_nhom(cac_tin):
	ten = []
	for i, tn in enumerate(cac_tin):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=900 + i, ten_nhom="Nhóm kiểm 816 số %d" % i, tin_nhan=tn, bat=0))
		d.name = "KIEM816-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	return ten


@ca("v816 thật: bản vá execute() đổi Tin nhận sang loại gom (nhóm kế toán, nhóm kho), nhóm trống giữ nguyên, chạy lại không đổi; nhóm thật không bị đụng")
def _ban_va_816():
	from vagabond.patches import v816_gom_tin_zalo as vp

	that = _nhom_that()
	ten = _dung_nhom(("kt_ds_bill_lech, hd_trung, kt_app_da_duyet", "kho_da_nhap, kho_ton_am, kho_da_huy", ""))
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		la("lần đầu đổi hai nhóm có tích", vp.execute(), 2)
		la("chạy lại không đổi", vp.execute(), 0)
	doc = {n: frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten}
	la("nhóm kế toán: phiếu chi, buổi sáng, cuối ngày", doc[ten[0]], "v1_kt, v15_kt, c1_kt")
	la("nhóm kho: đầu ngày, nhật ký kho", doc[ten[1]], "v11_kho, b2_kho")
	la("nhóm để trống giữ nguyên", doc[ten[2]] or "", "")
	sau = {k: v for k, v in _nhom_that().items() if k not in ten}
	dung("nhóm thật giữ nguyên", sau == that)
