"""v1334: bật việc Đếm bánh cuối ngày giữ Ra ca (anh Việt 01/01/2027: "phải cho vào việc cứng, nếu mà không làm thì sẽ không
check out được"). Mốc là lúc bản vá chạy nên người đang trong ca lúc lên bản không bị giữ bất ngờ. Chạy lại, hay quản lý đã
chỉnh việc này rồi, thì giữ nguyên."""

import json

import frappe


def execute():
	from vagabond import cham_cong, cong_viec, viec_he_thong as ht

	if not frappe.db.sql("select get_lock('vgb_cai_dat_cong_viec', 10)")[0][0]:
		frappe.throw("Cài đặt công việc đang được lưu, chạy lại bản vá.")
	try:
		khoi = cong_viec._tho()
		cu = khoi.get("he_thong")
		if not isinstance(cu, dict) or "dem_banh" in cu:
			return
		khoi["he_thong"] = dict(cu, dem_banh={"che_do": ht.KHOA, "tu": str(cham_cong._bay_gio())[:19]})
		frappe.db.set_single_value(cham_cong.DT_CD, {"cong_viec": json.dumps(khoi, ensure_ascii=False), "ban_cong_viec": cong_viec._ban() + 1})
	finally:
		frappe.db.sql("select release_lock('vgb_cai_dat_cong_viec')")
