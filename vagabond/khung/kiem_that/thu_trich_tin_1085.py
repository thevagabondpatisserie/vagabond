# -*- coding: utf-8 -*-
"""Bench v1085: khách bấm Trả lời một tin cũ. Chạy THẬT trên MariaDB từ lượt quét Pancake tới màn hội thoại. Trang, khách, tin
đều giả, mã theo giờ chạy; Cài đặt đọc ghi ở bản riêng. Không gọi ra ngoài, không ghi sổ kế toán."""

import json
import time
from unittest.mock import patch

import frappe

from vagabond import hop_thu_khach as H, pancake_tin as pt
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la


def _giay(g):
	return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(g))


@ca("1085 trích tin: tin mới lưu kèm tin gốc, màn chat đọc ra đúng dòng gốc; tin ghi từ bản trước được bù khi quét lại, không đẻ tin trùng")
def _():
	bay = int(time.time())
	trang, khach = "pzl_7%d" % bay, "pzl_u_6%d" % bay
	ht_pc = {"id": "pzl_u_%s_%s" % (trang[4:], khach[6:]), "type": "INBOX", "updated_at": _giay(bay - 5), "customers": [], "from": {"id": khach, "name": "Khách Giả 1085"}}
	ma = ["q%d-%d" % (bay, i) for i in range(3)]
	goc = {"type": "replied_message", "id": ma[0], "message": "<div>còn bánh dâu không</div>", "from": {"id": khach, "name": "Khách Giả 1085"}, "attachments": []}
	tin = [{"id": ma[0], "type": "INBOX", "original_message": "còn bánh dâu không", "inserted_at": _giay(bay - 40), "from": {"id": khach}},
		{"id": ma[1], "type": "INBOX", "original_message": "lấy cái này", "inserted_at": _giay(bay - 30), "from": {"id": khach}, "attachments": []}]

	def goi(pt_, duong, tok, params=None, than=None, phien="v1"):
		return {"conversations": [ht_pc]} if duong.endswith("/conversations") else {"messages": list(reversed(tin))}

	def quet():
		frappe.db.set_single_value(H.DT_CD, "pc_zcn_moc", 0, update_modified=False)
		return pt._quet_kenh(H.cd(), "zalo_cn", time.monotonic() + 20)
	try:
		with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
				patch.object(frappe, "enqueue", lambda *a, **k: None), patch.object(pt, "_goi", goi), patch.object(pt, "_khai", lambda c, k: (trang, "tok")), \
				patch.object(H, "_kiem", lambda *a, **k: None):
			for o, v in (("bat", 1), ("zcn_nhan", 1), ("pc_zcn_trang", trang), ("pc_zcn_tu", bay - 100), ("pc_zcn_moc", 0)):
				frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
			la("hai tin", khong_nem("quét", quet), 2)
			ht = frappe.db.get_value(H.DT_HT, {"ma_kenh": trang}, "name")
			la("chưa có trích", [x["trich"] for x in H.mo(ht)["tin"]], [None, None])
			# Bản trước bỏ qua tin gốc; quét lại thì Pancake vẫn trả đủ, thêm một tin mới có trích.
			tin[1]["attachments"] = [goc]
			tin.append({"id": ma[2], "type": "INBOX", "original_message": "lấy hai cái", "inserted_at": _giay(bay - 10), "from": {"id": khach}, "attachments": [goc]})
			ht_pc["updated_at"] = _giay(bay - 2)
			la("chỉ một tin mới", khong_nem("quét lại", quet), 1)
			ds = H.mo(ht)["tin"]
			la("ba tin, không trùng", [x["noi_dung"] for x in ds], ["còn bánh dâu không", "lấy cái này", "lấy hai cái"])
			la("trích đúng dòng gốc", [(x["trich"] or {}).get("tin") for x in ds], [None, ds[0]["name"], ds[0]["name"]])
			la("chữ tin gốc", ds[2]["trich"]["chu"], "còn bánh dâu không")
			dung("ô lưu là JSON đọc được", json.loads(frappe.db.get_value(H.DT_TIN, ds[1]["name"], "trich"))["goc"] == "zalo_cn:" + ma[0])
	finally:
		frappe.cache().delete_value("%s%s:%s" % (pt.KHOA_XONG, trang, ht_pc["id"]))
