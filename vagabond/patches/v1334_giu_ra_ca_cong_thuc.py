"""v1354: bật việc Công thức món mới ở chế độ Khoá Ra ca (anh Việt 01/01/2027: "nếu không sẽ không được check out").

Mốc tính là lúc bản vá chạy. Chạy lại không đổi gì: việc này đã có trong cài đặt (kể cả khi quản lý vừa tắt) thì giữ nguyên; việc khác không đụng."""

import json

import frappe

MA = "cong_thuc_moi"


def execute():
	from vagabond import cham_cong, cong_viec, viec_he_thong as ht

	if not frappe.db.sql("select get_lock('vgb_cai_dat_cong_viec', 10)")[0][0]:
		frappe.throw("Cài đặt công việc đang được lưu, chạy lại bản vá.")
	try:
		khoi = cong_viec._tho()
		if not isinstance(khoi.get("he_thong"), dict):
			khoi["he_thong"] = {}
		if isinstance(khoi["he_thong"].get(MA), dict):
			return
		khoi["he_thong"][MA] = {"che_do": ht.KHOA, "tu": str(cham_cong._bay_gio())[:19]}
		frappe.db.set_single_value(cham_cong.DT_CD, {"cong_viec": json.dumps(khoi, ensure_ascii=False), "ban_cong_viec": cong_viec._ban() + 1})
	finally:
		frappe.db.sql("select release_lock('vgb_cai_dat_cong_viec')")
