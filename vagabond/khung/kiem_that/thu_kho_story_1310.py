"""v1311 Kho story: ca tích hợp THẬT trên ERPNext.

Tầng khung chốt phép thuần. Tầng này hỏi điều bản giả không trả lời được: Dùng lại có ra
đúng MỘT bản nháp với tệp hình RIÊNG không (bỏ hình ở bản này, bản kia còn hình), món và
hạn dùng ghi được trên bài đã đăng, danh sách Đã đăng đọc đúng bằng SQL thật, và Story đăng
tay không gọi Meta.

Dữ liệu giả của riêng ca; danh sách Đã đăng chỉ đọc mã bài của ca. Không gọi mạng.
"""

import json
import unittest.mock as um

import frappe

from vagabond import bai_dang as B
from vagabond import kho_story as K
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_brief_thiet_ke_949 import _tep, _the_gioi
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem


def _mon(tag, so, ban=1):
	nhom = frappe.get_all("Item Group", filters={"is_group": 0, "name": ["not in", __import__("vagabond.chon_mon", fromlist=["x"]).NHOM_AN]}, pluck="name", limit=1)[0]
	d = frappe.get_doc({"doctype": "Item", "item_code": "KT-STORY-%s-%d" % (tag.upper(), so), "item_name": "Bánh kiểm story %s %d" % (tag, so),
		"item_group": nhom, "stock_uom": "Nos", "is_stock_item": 0, "is_sales_item": ban})
	ai = frappe.session.user
	frappe.set_user("Administrator")
	d.insert(ignore_permissions=True)
	frappe.set_user(ai)
	nen._DA_TAO.append(("Item", d.name))
	return d.name


def _story(tag, so=1, **k):
	"""Một story đã duyệt và đã lên Instagram, dựng qua đúng đường lưu của bài."""
	ma = B.tao(kieu=B.KIEU_STORY)["bai"]["name"]
	nen._DA_TAO.append((B.DT, ma))
	f = frappe.get_doc("File", _tep(tag, so, rieng=0))
	f.db_set({"attached_to_doctype": B.DT, "attached_to_name": ma})
	d = frappe.get_doc(B.DT, ma)
	d.append("anh", {"file_url": f.file_url, "rong": 1080, "cao": 1920, "ma_bam": f.content_hash})
	d.update(dict({"tieu_de": "Story kiểm %s %d" % (tag, so), "tieu_de_tay": 1, "kenh_chon": "ig", "trang_thai": B.TT_XONG}, **k))
	d.append("kenh", {"ma_kenh": "ig", "trang_thai": B.K_XONG, "dang_luc": "2026-11-%02d 09:00:00" % (10 + so)})
	B._luu(d)
	return ma


@ca("v1311 Dùng lại: ra một nháp có tệp hình riêng, bấm hai lần vẫn một nháp; bỏ hình ở nháp thì story cũ còn nguyên hình; danh sách gom một dòng")
def _dung_lai():
	w = _the_gioi()
	with _Doi(w["mkt"]):
		m1 = _mon(w["tag"], 1)
		goc = _story(w["tag"], 1)
		K.ghi(goc, them=json.dumps([m1]), han_kieu=K.HAN_TOI, han_ngay="2026-12-31")
		la("ghi được trên bài đã đăng", ([r.mon for r in frappe.get_doc(B.DT, goc).mon], str(frappe.db.get_value(B.DT, goc, "han_ngay"))), ([m1], "2026-12-31"))
		ra = K.dung_lai(goc)
		ma = ra["bai"]["name"]
		nen._DA_TAO.append((B.DT, ma))
		la("bấm lần hai mở đúng bản nháp đó", (K.dung_lai(goc)["bai"]["name"], K.dung_lai(goc).get("da_co")), (ma, 1))
		d, g = frappe.get_doc(B.DT, ma), frappe.get_doc(B.DT, goc)
		la("nháp mới, chép tên, món, hạn, kênh", (d.trang_thai, d.tieu_de, [r.mon for r in d.mon], str(d.han_ngay), d.kenh_chon, d.nguon_story), (B.TT_NHAP, g.tieu_de, [m1], "2026-12-31", "ig", goc))
		la("không chép giờ, người duyệt, trạng thái kênh", (d.hen_luc, d.nguoi_duyet, [r.trang_thai for r in d.kenh if r.trang_thai]), (None, None, []))
		tep = frappe.get_all("File", filters={"attached_to_doctype": B.DT, "attached_to_name": ma}, pluck="name")
		la("một tệp riêng của nháp", len(tep), 1)
		url = d.anh[0].file_url
		B.xoa_anh(ma, d.ban_luu, d.anh[0].name)
		B.them_anh(ma, d.ban_luu + 1, url)
		la("bỏ hình rồi tải lại đúng hình đó vào nháp được", len(frappe.get_doc(B.DT, ma).anh), 1)
		B.xoa_anh(ma, d.ban_luu + 2, frappe.get_doc(B.DT, ma).anh[0].name)
		frappe.set_user("Administrator")
		frappe.delete_doc("File", tep[0], ignore_permissions=True, force=True)
		frappe.set_user(w["mkt"])
		g.reload()
		tep_goc = frappe.get_doc("File", frappe.db.get_value("File", {"attached_to_doctype": B.DT, "attached_to_name": goc}, "name"))
		dung("story cũ còn hình và tệp đọc được", len(g.anh) == 1 and len(tep_goc.get_content()) > 100)

		d = frappe.get_doc(B.DT, ma)
		d.trang_thai = B.TT_XONG
		d.append("anh", {"file_url": g.anh[0].file_url, "rong": 1080, "cao": 1920})
		d.set("kenh", [])
		d.append("kenh", {"ma_kenh": "ig", "trang_thai": B.K_XONG, "dang_luc": "2026-11-20 09:00:00"})
		B._luu(d)
		khac = _story(w["tag"], 2)
		chua = B.tao(kieu=B.KIEU_STORY)["bai"]["name"]
		nen._DA_TAO.append((B.DT, chua))
		ds = K.ds_da_dang("2027-01-01", [goc, ma, khac, chua])
		la("gom một hình một dòng, chỉ story đã lên kênh, hết hạn", [(x["name"], x["so_lan"], x["han"]["k"], [m["ma"] for m in x["mon"]], x["kenh"]) for x in ds],
			[(ma, 2, "het", [m1], [{"k": "ig"}]), (khac, 1, "chua", [], [{"k": "ig"}])])
		la("dùng lại từ bản sau vẫn cùng một gốc", (lambda r: (nen._DA_TAO.append((B.DT, r["bai"]["name"])), frappe.db.get_value(B.DT, r["bai"]["name"], "nguon_story"), r["bai"]["lan_truoc"]["so"])[1:])(K.dung_lai(ma)), (goc, 2))
		_nem("story chưa lên kênh thì không dùng lại", lambda: K.dung_lai(chua), frappe.ValidationError)
	with _Doi(w["khac"]):
		_nem("không vai Marketing thì không dùng lại", lambda: K.dung_lai(goc), Exception)
		_nem("không vai Marketing thì không ghi món", lambda: K.ghi(goc, khong_mon=1), Exception)


@ca("v1311 Story đăng tay: duyệt xong chờ đăng tay, lượt đăng không gọi Meta; món không bán thì không ghi được")
def _dang_tay():
	w, goi = _the_gioi(), []
	with um.patch("vagabond.mxh.kenh_noi", lambda *a, **k: {"fb", "ig"}), um.patch("vagabond.mxh.dang", lambda *a, **k: goi.append(a) or ("x", "y")), \
			um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: None), um.patch.object(B, "_xep_dang", lambda ma: goi.append(("xep", ma))), \
			um.patch.object(frappe.db, "commit", lambda *a, **k: None), um.patch.object(frappe.db, "rollback", lambda *a, **k: None), _Doi(w["mkt"]):
		ma = _story(w["tag"], 1, trang_thai=B.TT_NHAP)
		d = frappe.get_doc(B.DT, ma)
		d.set("kenh", [])
		B._luu(d)
		ra = B.luu(ma, d.ban_luu, json.dumps({"dang_tay": 1, "link_gan": "https://vi-du.test/banh"}))["bai"]
		la("đã bật", (ra["dang_tay"], ra["link_gan"]), (1, "https://vi-du.test/banh"))
		B.duyet(ma, ra["ban_luu"], da_doc_nhac=1)
		B.dang_bai(ma)
		la("chờ đăng tay, không gọi Meta", (frappe.db.get_value(B.DT, ma, "trang_thai"), goi), (B.TT_TAY, []))
		_nem("món không bán", lambda: K.ghi(ma, them=json.dumps([_mon(w["tag"], 9, ban=0)])), frappe.ValidationError)
