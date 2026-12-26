# -*- coding: utf-8 -*-
"""Bench v1064: Zalo cá nhân của tiệm qua Pancake, chạy THẬT trên MariaDB. Khách, trang, tin, nhân viên đều giả, mã theo giờ
chạy; Cài đặt đọc ghi ở bản riêng; chỉ đọc hội thoại của trang giả do ca tạo. Không gọi ra ngoài."""

import random
import time
from unittest.mock import patch

import frappe

from vagabond import hop_thu_khach as H, pancake_tin as pt
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la


def _so():
	return "0398" + "".join(random.choice("0123456789") for _ in range(6))


@ca("1064 Zalo cá nhân: khách thật vào đủ kèm số Zalo; nhóm, nhân viên không vào; Không phải khách thì thôi nhận, bấm nhận lại thì vào tiếp")
def _():
	bay = int(time.time())
	trang = "pzl_7%d" % bay
	giay = lambda g: time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(g))  # noqa: E731
	so_kh, so_nv = _so(), _so()

	def ht(i, so="", nhom=False):
		ma = "%d%d" % (bay, i)
		return {"id": ("pzl_g_%s_%s" if nhom else "pzl_u_%s_%s") % (trang[4:], ma), "type": "INBOX", "updated_at": giay(bay - 5), "customers": [],
			"from": {"id": "pzl_u_" + ma, "name": "Khách Zalo %d" % i, "is_group": nhom, "phone_number": so, "avatar_url": "https://example.com/a.jpg"}}
	kh, nv, nhom = ht(1, "84" + so_kh[1:]), ht(2, so_nv), ht(3, nhom=True)
	hts = [kh, nv, nhom]
	tin = {h["id"]: [{"id": "z%s-1" % h["id"][-12:], "type": "INBOX", "original_message": "còn bánh không", "from": h["from"], "inserted_at": giay(bay - 5)}] for h in hts}

	def goi(pt_, duong, tok, params=None, than=None, phien="v1"):
		if duong.endswith("/conversations"):
			return {"conversations": list(hts)}
		return {"messages": next(tin[h["id"]] for h in hts if "/%s/" % h["id"] in duong)}

	def nhan(chu, i):
		tin[kh["id"]].insert(0, {"id": "z%d-%d" % (bay, i), "type": "INBOX", "original_message": chu, "from": kh["from"], "inserted_at": giay(bay - 5 + i)})
		kh["updated_at"] = giay(bay - 5 + i)
		return khong_nem("quét", lambda: pt._quet_kenh(H.cd(), "zalo_cn", time.monotonic() + 20))
	with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(frappe, "enqueue", lambda *a, **k: None), patch.object(pt, "_goi", goi), patch.object(pt, "_khai", lambda c, k: (trang, "tok")), \
			patch.object(H, "_kiem", lambda *a, **k: None), \
			patch.object(pt.frappe, "get_all", _get_all(so_nv)):
		for o, v in (("bat", 1), ("zcn_nhan", 0), ("pc_zcn_trang", trang), ("pc_zcn_tu", bay - 100), ("pc_zcn_moc", 0)):
			frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
		dung("chưa bật: kênh không nằm trong lượt quét", "zalo_cn" not in pt._kenh_dang_nhan(H.cd()))
		frappe.db.set_single_value(H.DT_CD, "zcn_nhan", 1, update_modified=False)
		la("một tin mới", khong_nem("quét", lambda: pt._quet_kenh(H.cd(), "zalo_cn", time.monotonic() + 20)), 1)
		ds = frappe.get_all(H.DT_HT, filters={"ma_kenh": trang}, fields=["name", "kenh", "ma_khach_kenh", "ten_hien", "sdt", "khach_nhan_cuoi", "han_nhan"])
		la("chỉ khách thật", [(x.kenh, x.ma_khach_kenh, x.ten_hien, x.sdt) for x in ds], [("zalo_cn", kh["from"]["id"], "Khách Zalo 1", so_kh)])
		la("30 ngày", int((ds[0].han_nhan - ds[0].khach_nhan_cuoi).total_seconds()), 30 * 86400)
		ten = ds[0].name
		H.khong_phai_khach(ten)
		la("ẩn, hết chờ trả lời", tuple(frappe.db.get_value(H.DT_HT, ten, ["khong_nhan", "luu_tru", "cho_tra_loi", "so_chua_doc"])), (1, 1, 0, 0))
		dung("có trong danh sách để nhận lại", ten in [x["ht"] for x in H.ds_khong_phai_khach()])
		la("tin sau không vào", (nhan("tin riêng", 1), frappe.db.count(H.DT_TIN, {"hoi_thoai": ten})), (0, 1))
		la("cửa ghi tin cũng chặn (bấm đúng lúc đang quét)", H.ghi_tin(H.t._tin("zalo_cn", trang, kh["from"]["id"], "z%d-9" % bay, "Vào", bay * 1000, "tin riêng", "Chữ", "", ten="Khách Zalo 1"), "Pancake"), "")
		fb = frappe.get_doc({"doctype": H.DT_HT, "kenh": "facebook", "khoa": "kt1064-%d" % bay, "ten_hien": "Khách Kiểm", "giai_doan": "Tư vấn"}).insert(ignore_permissions=True).name
		try:
			H.khong_phai_khach(fb)
			chan = False
		except frappe.ValidationError:
			chan = True
		dung("kênh khác không ẩn hẳn được", chan)
		H.khong_phai_khach(ten, 0)
		la("bấm nhầm rồi nhận lại: tin kế tiếp vào, kéo theo tin đã lỡ", nhan("còn bánh kem không", 2), 2)
		la("hiện lại", tuple(frappe.db.get_value(H.DT_HT, ten, ["khong_nhan", "luu_tru", "cho_tra_loi"])), (0, 0, 1))
	for h in hts:
		frappe.cache().delete_value("%s%s:%s" % (pt.KHOA_XONG, trang, h["id"]))


def _get_all(so_nv):
	"""Danh sách nhân viên của ca chỉ có một số giả, không đọc hồ sơ nhân viên thật."""
	that = frappe.get_all
	return lambda dt, *a, **k: ["+84 " + so_nv[1:]] if dt == "Employee" else that(dt, *a, **k)
