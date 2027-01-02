"""v1163: bật tám việc trên hệ thống trong thẻ Việc của ca theo lựa chọn của anh Việt 28/12/2026: khoá 3, nhắc 5.

Mốc tính là lúc bản vá chạy, để không ai phải gánh phiếu tồn từ trước. Chạy lại không đổi gì: đã có khối he_thong
(kể cả khi quản lý vừa tắt hết) thì giữ nguyên."""

import json

import frappe


def execute():
	from vagabond import cham_cong, cong_viec, viec_he_thong

	if not frappe.db.sql("select get_lock('vgb_cai_dat_cong_viec', 10)")[0][0]:
		frappe.throw("Cài đặt công việc đang được lưu, chạy lại bản vá.")
	try:
		khoi = cong_viec._tho()
		if isinstance(khoi.get("he_thong"), dict):
			return
		khoi["he_thong"] = viec_he_thong.mac_dinh(cham_cong._bay_gio())
		frappe.db.set_single_value(cham_cong.DT_CD, {"cong_viec": json.dumps(khoi, ensure_ascii=False), "ban_cong_viec": cong_viec._ban() + 1})
	finally:
		frappe.db.sql("select release_lock('vgb_cai_dat_cong_viec')")
