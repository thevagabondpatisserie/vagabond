"""v727 ca TÍCH HỢP cho bản vá v727_tin_tai_xe_huy (luật bản vá: có ca gọi thật execute()).

Bản vá tích tin "Tài xế GreenSM huỷ đơn giao của quầy" (bh_weborder_tx_huy) cho nhóm Zalo
đang nhận tin đơn giao mới (bh_weborder_moi), qua kenh_zalo.tich_theo_moc. Ca dựng hai
nhóm GIẢ trong bảng con zalo_nhom của Vagabond Settings, cho bản vá chỉ thấy hai nhóm đó
(không đọc, không sửa nhóm thật, luật #592), gọi thật execute() hai lần, đọc lại cột
tin_nhan từ cơ sở dữ liệu, và chốt nhóm thật giữ nguyên. Mọi thứ lùi về điểm lưu, xem nen.py.
"""

from unittest.mock import patch

import frappe

from vagabond.khung.kiem_that.nen import ca, dung, la


@ca("v727 thật: bản vá execute() tích tin tài xế huỷ cho nhóm đang nhận tin đơn giao mới, nhóm không nhận mốc giữ nguyên, chạy lại không đổi; nhóm thật không bị đụng")
def _ban_va_727():
	from vagabond.patches import v727_tin_tai_xe_huy as vt

	that = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo",
		filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}, fields=["name", "tin_nhan"], limit_page_length=0)}
	ten = []
	for i, tn in enumerate(("bh_goi_mon_tai_ban, bh_weborder_moi", "bh_dat_ban")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=900 + i, ten_nhom="Nhóm kiểm 727 số %d" % i, tin_nhan=tn, bat=0))
		d.name = "KIEM727-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		la("lần đầu đổi một nhóm", vt.execute(), 1)
		la("chạy lại không đổi", vt.execute(), 0)
	doc = {n: frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten}
	la("nhóm nhận mốc được tích thêm", doc[ten[0]], "bh_goi_mon_tai_ban, bh_weborder_moi, bh_weborder_tx_huy")
	la("nhóm không nhận mốc giữ nguyên", doc[ten[1]], "bh_dat_ban")
	sau = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo",
		filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom", "name": ["not in", ten]},
		fields=["name", "tin_nhan"], limit_page_length=0)}
	dung("nhóm thật giữ nguyên", sau == that)
