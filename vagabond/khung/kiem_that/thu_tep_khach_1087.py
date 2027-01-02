# -*- coding: utf-8 -*-
"""Bench v1093: gửi ảnh, tài liệu cho khách rồi app xoá sau 30 ngày. Chạy THẬT trên MariaDB và đĩa; hội thoại, tệp đều giả, kênh
giả nên không tin nào ra ngoài, việc xoá chỉ nhận đúng hội thoại của ca. Không ghi sổ kế toán."""

import io
import os
import time
from unittest.mock import patch

import frappe
from frappe.utils import add_days, now_datetime

from vagabond import hop_thu_khach as H, tep_khach as K
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la


def _anh():
	from PIL import Image

	b = io.BytesIO()
	Image.effect_noise((2400, 1800), 80).convert("RGB").save(b, "JPEG", quality=95)
	return b.getvalue()


def _pdf(chu):
	from pypdf import PdfWriter

	w, b = PdfWriter(), io.BytesIO()
	w.add_blank_page(200, 200)
	w.add_metadata({"/Title": chu})
	w.write(b)
	return b.getvalue()


def _ht(ma):
	return frappe.get_doc({"doctype": H.DT_HT, "kenh": "facebook", "khoa": "kt1087-" + ma, "ma_kenh": "kiem-1087", "ma_khach_kenh": ma, "ten_hien": "Khách Giả 1087",
		"khach_nhan_cuoi": now_datetime()}).insert(ignore_permissions=True).name


def _dem(ht):
	return frappe.db.count("File", {"attached_to_doctype": H.DT_HT, "attached_to_name": ht})


@ca("1087 tệp gửi khách: ảnh nén và đổi tên, bấm lại không gửi hai lần, kênh từ chối thì không để tệp thừa, quá 30 ngày xoá tệp giữ tin")
def _():
	bay = int(time.time())
	that = frappe.db.count("File", {"attached_to_doctype": H.DT_HT, "attached_to_field": K.O_DAU})
	di, duong = [], []

	def kenh(h, chu, msg=None):
		di.append(msg["vgb_tep"])
		if di[-1]["ten"].find("hong") > 0:
			raise H.LoiGui("Kênh giả từ chối")
		return "m1087-%d-%d" % (bay, len(di))

	ht = khac = None
	try:
		with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe, "enqueue", lambda *a, **k: None), \
				patch.object(H, "_gui_kenh", kenh), patch.object(H, "gui_bat", lambda c, k: True):
			ht, khac = _ht("k%da" % bay), _ht("k%db" % bay)
			goc = _anh()
			kq = khong_nem("gửi ảnh", lambda: K.gui_tep(ht, goc, "IMG_0001.JPG", "a%d" % bay, frappe.session.user))
			la("đã gửi", (kq["ok"], len(di), _dem(ht)), (1, 1, 1))
			f = frappe.get_all("File", filters={"attached_to_name": ht}, fields=["name", "file_url", "file_name", "is_private", "attached_to_field"])[0]
			d1 = frappe.get_doc("File", f.name).get_full_path()
			duong.append(d1)
			dung("ảnh nén, tên mới, link công khai có đuôi ngẫu nhiên", len(goc) > K.ANH_TOI_DA >= os.path.getsize(d1) and f.file_url.startswith("/files/the-vagabond_anh_")
				and not f.is_private and f.attached_to_field == K.O_DAU and di[0]["url"].endswith(f.file_url))
			tin = frappe.db.get_value(H.DT_TIN, kq["tin"], ["loai", "tep", "trang_thai", "chieu"], as_dict=True)
			la("dòng tin", (tin.loai, tin.tep, tin.trang_thai, tin.chieu), ("Ảnh", kq["tep"], "Đã gửi", "Ra"))
			lai = K.gui_tep(ht, goc, "IMG_0001.JPG", "a%d" % bay, frappe.session.user)
			la("bấm lại", (lai["ok"], lai["tin"], len(di), _dem(ht)), (1, kq["tin"], 1, 1))
			hong = K.gui_tep(ht, _pdf("hong %d" % bay), "Hong.pdf", "h%d" % bay, frappe.session.user)
			la("từ chối: không tệp thừa, tin Lỗi không link", (hong["ok"], _dem(ht), frappe.db.get_value(H.DT_TIN, hong["tin"], ["trang_thai", "tep"])), (0, 1, ("Lỗi", "")))
			b = _pdf("bao gia %d" % bay)
			moi = khong_nem("gửi tài liệu", lambda: K.gui_tep(ht, b, "Báo giá.pdf", "p%d" % bay, frappe.session.user))
			ngoai = K.gui_tep(khac, _pdf("khach khac %d" % bay), "Báo giá.pdf", "k%d" % bay, frappe.session.user)
			for h in (ht, khac):
				duong += [frappe.get_doc("File", x).get_full_path() for x in frappe.get_all("File", filters={"attached_to_name": h}, pluck="name")]
			# Ảnh gửi từ 31 ngày trước, tài liệu vừa gửi.
			cu = add_days(now_datetime(), -31)
			frappe.db.set_value("File", f.name, "creation", cu, update_modified=False)
			frappe.db.set_value(H.DT_TIN, kq["tin"], "luc", cu, update_modified=False)
			la("đêm nay xoá một", khong_nem("dọn", lambda: K.don_cu(hoi_thoai=[ht])), 1)
			la("tin còn, ghi hết hạn; tệp mới giữ", (frappe.db.get_value(H.DT_TIN, kq["tin"], "tep"), nen.tep_da_xoa(d1, f.name), frappe.db.get_value(H.DT_TIN, moi["tin"], "tep"), _dem(ht)),
				(K.HET_HAN, True, moi["tep"], 1))
			la("chạy lại không còn gì", K.don_cu(hoi_thoai=[ht]), 0)
			la("31 ngày sau, chỉ dọn hội thoại được giao", (K.don_cu(add_days(now_datetime(), 31), [ht]), _dem(ht), _dem(khac), frappe.db.get_value(H.DT_TIN, ngoai["tin"], "tep")), (1, 0, 1, ngoai["tep"]))
			la("danh sách rỗng không dọn gì", K.don_cu(add_days(now_datetime(), 31), []), 0)
			la("tệp thật giữ nguyên", frappe.db.count("File", {"attached_to_doctype": H.DT_HT, "attached_to_field": K.O_DAU}) - 1, that)
	finally:
		for d in duong:
			if os.path.exists(d):
				os.remove(d)
