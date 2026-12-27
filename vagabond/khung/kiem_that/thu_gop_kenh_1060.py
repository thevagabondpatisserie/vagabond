# -*- coding: utf-8 -*-
"""Bench v1060: khách nhắn nhiều kênh chung một khung chat, chạy THẬT trên MariaDB.

Khách, hội thoại, tin đều giả, số điện thoại ngẫu nhiên riêng của ca. danh_sach lọc theo đúng số của ca nên không trả
hội thoại thật. Không gửi tin ra ngoài.
"""

import random
import time
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import gop_kenh, hop_thu_don, hop_thu_khach as H, khach_cho
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la

_HT = []  # hội thoại do các ca ở tệp này tạo


def _luu(d):
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _so():
	return "0398" + "".join(random.choice("0123456789") for _ in range(6))


def _khach(so):
	k = _luu(frappe.get_doc({"doctype": "Customer", "customer_name": "KT1060 " + frappe.generate_hash(length=8), "customer_type": "Individual",
		"customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})).name
	frappe.db.set_value("Customer", k, "mobile_no", so, update_modified=False)
	return k


def _ht(kenh, so, phut, khach=None, cho=1):
	luc = add_to_date(now_datetime(), minutes=-phut)
	d = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": kenh, "khoa": "kt1060-" + frappe.generate_hash(length=10), "sdt": so, "ten_hien": "Khách Kiểm",
		"giai_doan": "Tư vấn", "khach": khach, "tin_cuoi": "Tin " + kenh, "tin_cuoi_chieu": "Vào", "tin_cuoi_luc": luc, "khach_nhan_cuoi": luc,
		"cho_tra_loi": cho, "so_chua_doc": 1}))
	_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": d.name, "chieu": "Vào", "loai": "Chữ", "noi_dung": "Tin " + kenh, "luc": luc,
		"trang_thai": "Đã nhận", "nguon": "Khách", "ma_tin": "kt1060-" + frappe.generate_hash(length=12)}))
	_HT.append(d.name)
	return d.name


@contextmanager
def _quyen():
	"""Bỏ kiểm vai, và khoanh số khách chờ mà H.mo đếm về đúng hội thoại do ca tạo (Codex #1041): không đọc hội thoại khác."""
	that = khach_cho.dem_khac
	with patch.object(H, "_kiem", lambda *a, **k: None), \
			patch.object(khach_cho, "dem_khac", lambda c, bay_gio, cac_ht, chi=None: that(c, bay_gio, cac_ht, chi or list(_HT))):
		yield


@ca("1060 gộp kênh: trùng số thì gợi ý, bấm Gộp ra một dòng, một khung đủ tin; bỏ nối thì tách; trả lời xong hết nhãn ở kênh kia")
def _():
	so = _so()
	k = _khach(so)
	fb, ig = _ht("facebook", so, 5, khach=k), _ht("instagram", so, 2)
	with _quyen():
		frappe.cache.delete_value("vgb_gop_kenh:" + so)
		m = H.mo(ig)
		la("gợi ý đúng hồ sơ", [x["khach"] for x in m["goi_y_gop"]["ho_so"]], [k])
		la("chưa gộp: hai dòng", len(H.danh_sach(tim=so)["ds"]), 2)
		gop_kenh.gop(ig, k)
		r = H.danh_sach(tim=so)
		la("một dòng, là chat mới nhất", [x["name"] for x in r["ds"]], [ig])
		la("dòng có kênh kia và đủ tin mới", (r["ds"][0]["kenh_khac"], sorted(r["ds"][0]["nhom"]), r["ds"][0]["so_chua_doc"]), (["facebook"], sorted([fb, ig]), 1))
		la("số đếm bằng số dòng", (r["dem_tt"][""], r["dem_kenh"][""], r["dem_kenh"]["facebook"], r["dem_kenh"]["instagram"]), (1, 1, 1, 1))
		la("lọc kênh Facebook vẫn thấy khách", [x["name"] for x in H.danh_sach(tim=so, kenh="facebook")["ds"]], [fb])
		m = H.mo(fb, tu_chon=1)
		la("một khung đủ tin hai kênh, theo giờ", [x["hoi_thoai"] for x in m["tin"]], [fb, ig])
		la("hai kênh để chọn, hết gợi ý", (sorted(x["ht"] for x in m["kenh_ds"]), m["goi_y_gop"]), (sorted([fb, ig]), None))
		la("mở là đã đọc cả hai", [frappe.db.get_value(H.DT_HT, x, "so_chua_doc") for x in (fb, ig)], [0, 0])
		# Khách nhắn lại Facebook sau lúc Sales bấm gửi ở Instagram: nhãn Chưa trả lời của Facebook phải còn.
		luc = add_to_date(now_datetime(), minutes=-10)
		gop_kenh.da_tra_loi(ig, luc)
		la("khách nhắn sau: còn chờ", frappe.db.get_value(H.DT_HT, fb, "cho_tra_loi"), 1)
		gop_kenh.da_tra_loi(ig, now_datetime())
		la("trả lời ở Instagram: Facebook hết chờ", frappe.db.get_value(H.DT_HT, fb, "cho_tra_loi"), 0)
		H.bo_noi_khach(ig)
		la("tách ra: hai dòng", len(H.danh_sach(tim=so)["ds"]), 2)
		m = H.mo(ig)
		la("tách rồi: không trộn, không gợi ý lại", ([x["hoi_thoai"] for x in m["tin"]], m["goi_y_gop"]), ([ig], None))


@ca("1060 chưa có hồ sơ: hai kênh cùng số thì Gộp lập đúng một hồ sơ; Không phải thì thôi gợi ý, không gom chat khác số")
def _():
	so, la_so = _so(), _so()
	a, b, c = _ht("facebook", so, 5), _ht("zalo", so, 3), _ht("instagram", la_so, 1)
	with _quyen():
		frappe.cache.delete_value("vgb_gop_kenh:" + so)
		m = H.mo(a)
		la("gợi ý theo kênh kia", (m["goi_y_gop"]["ho_so"], m["goi_y_gop"]["kenh"]), ([], [H.t.TEN_KENH["zalo"]]))
		kq = gop_kenh.gop(a)
		_DA_TAO.append(("Customer", kq["khach"]))
		la("hai chat một hồ sơ", [frappe.db.get_value(H.DT_HT, x, "khach") for x in (a, b, c)], [kq["khach"], kq["khach"], None])
		gop_kenh.gop(b)
		la("Sales kia bấm Gộp muộn: vẫn một hồ sơ", len(H.khach_trung_sdt(so)), 1)
		d, e = _ht("facebook", la_so, 4), c
		gop_kenh.khong_gop(e)
		la("Không phải: hai bên đều thôi gợi ý", (H.mo(e)["goi_y_gop"], H.mo(d)["goi_y_gop"]), (None, None))


@ca("1060 lên đơn: nháp soạn dở theo kênh đang trả lời, máy mở sẵn vẫn lưu được; đơn đúng số thì tự gộp; Sales đã bỏ nối thì không")
def _():
	so = _so()
	k = _khach(so)
	fb, ig, la_ht = _ht("facebook", so, 5, khach=k), _ht("instagram", so, 2, khach=k), _ht("zalo", _so(), 1)
	with _quyen(), patch.object(hop_thu_don.hop_thu, "_kiem", lambda *a, **x: None):
		n = _luu(frappe.get_doc({"doctype": hop_thu_don.DT, "hoi_thoai": fb, "trang_thai": "Nháp", "du_lieu": "{}"})).name
		hop_thu_don._dem_nhap_sang(ig, [ig, fb])
		la("nháp sang kênh đang trả lời", frappe.db.get_value(hop_thu_don.DT, n, "hoi_thoai"), ig)
		n2 = _luu(frappe.get_doc({"doctype": hop_thu_don.DT, "hoi_thoai": fb, "trang_thai": "Đang gửi", "du_lieu": "{}"})).name
		hop_thu_don._dem_nhap_sang(ig, [ig, fb])
		la("đơn đang gửi đứng yên", frappe.db.get_value(hop_thu_don.DT, n2, "hoi_thoai"), fb)
		dung("đổi kênh lúc đang soạn: lưu được", hop_thu_don.luu_nhap(ht=fb, ma=n, du_lieu='{"ten": "Khách Kiểm"}').get("ma") == n)
		la("nháp theo kênh vừa đổi", frappe.db.get_value(hop_thu_don.DT, n, "hoi_thoai"), fb)
		loi = None
		try:
			hop_thu_don.luu_nhap(ht=la_ht, ma=n, du_lieu="{}")
		except frappe.ValidationError as e:
			loi = str(e)
		dung("khách khác không lưu được vào nháp này", loi and "không thuộc" in loi)
	so2 = _so()
	k2 = _khach(so2)
	x = _ht("facebook", _so(), 1)
	la("số người đặt đúng một hồ sơ: nối", H.tu_noi_theo_sdt(x, so2), k2)
	frappe.db.set_value(H.DT_HT, x, {"khach": None, "khong_tu_noi": 1})
	la("Sales đã bấm Không phải: không nối", H.tu_noi_theo_sdt(x, so2), "")


@ca("1060 khách chờ tiếp theo: xếp theo tin đầu tiên chưa được trả lời, bỏ kênh chưa bật gửi và khách hết giờ; khách chờ quá một ngày vẫn trong danh sách Hôm nay")
def _():
	so = _so()
	k = _khach(so)
	lau, moi, xong, het, tat = _ht("zalo", so, 3 * 1440), _ht("instagram", so, 5, khach=k), _ht("zalo", so, 9, cho=0), _ht("zalo", so, 8 * 1440), _ht("tiktok", so, 7)
	cung = _ht("zalo", so, 50, khach=k)
	bay_gio = now_datetime()
	for x, ngay in ((lau, 4), (moi, 1), (xong, 7), (het, -1), (tat, 1), (cung, 7)):
		frappe.db.set_value(H.DT_HT, x, "han_nhan", add_to_date(bay_gio, days=ngay), update_modified=False)
	# Khách nhắn thêm sau tin đầu: giờ chờ vẫn tính từ tin đầu chưa được trả lời, không từ tin mới nhất.
	_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": moi, "chieu": "Vào", "loai": "Chữ", "noi_dung": "Alo", "luc": add_to_date(bay_gio, minutes=-1),
		"trang_thai": "Đã nhận", "nguon": "Khách", "ma_tin": "kt1060-" + frappe.generate_hash(length=12)}))
	chi = [lau, moi, xong, het, tat, cung]
	c = frappe._dict(bat=1, zl_gui=1, ig_gui=1, tt_gui=0)
	ds = khach_cho._ds(c, bay_gio, chi)
	la("ai đang chờ", sorted(x["ht"] for x in ds), sorted([lau, moi, cung]))
	la("giờ chờ từ tin đầu", [str(x["tu"])[:16] for x in ds if x["ht"] == moi], [str(add_to_date(bay_gio, minutes=-5))[:16]])
	la("chờ lâu nhất trước", (khach_cho.chon(ds, [xong]), khach_cho.chon(ds, [lau])), (lau, cung))
	la("số khách khác đang chờ, hai kênh một khách tính một", (khach_cho.dem_khac(c, bay_gio, [xong], chi), khach_cho.dem_khac(c, bay_gio, [lau], chi)), (2, 1))
	la("mọi kênh tắt gửi", (khach_cho.dem_khac(frappe._dict(bat=1), bay_gio, [xong], chi), khach_cho._ds(frappe._dict(bat=1), bay_gio, chi)), (0, []))
	with _quyen():
		r = H.danh_sach(tim=so, so_ngay=1)
		ten = [x["name"] for x in r["ds"]]
		la("Hôm nay: có khách chờ ba ngày, không có khách hết giờ", (lau in ten, het in ten), (True, False))
		la("số đếm bằng số dòng", (r["dem_tt"][""], r["dem_kenh"][""]), (len(ten), len(ten)))
		with patch.object(H, "gui_bat", lambda _c, k: k in ("zalo", "instagram")):
			la("mở chat: số khách chờ chỉ đếm hội thoại của ca", H.mo(xong)["cho_khac"], 2)


@ca("v1116 đọc xong là rời Chưa trả lời: máy tự tải lại không tính là đọc, khách nhắn giữa lúc mở thì còn nguyên, Đánh dấu chưa đọc thì trở lại, khách nhắn tiếp thì hiện lại")
def _doc_la_roi():
	so = _so()
	a = _ht("zalo", so, 5)
	frappe.db.set_value(H.DT_HT, a, "han_nhan", add_to_date(now_datetime(), days=3), update_modified=False)
	c = frappe._dict(bat=1, zl_gui=1)

	def o_dau():
		r = H.danh_sach(tim=so, so_ngay=1)
		return r["dem_tt"]["chua_tra_loi"], r["dem_tt"]["da_doc"], r["ds"][0]["tt"], khach_cho.dem_khac(c, now_datetime(), ["-"], [a])
	with _quyen():
		la("khách vừa nhắn", o_dau(), (1, 0, "chua_tra_loi", 1))
		la("máy tự tải lại: vẫn chưa đọc", (H.mo(a, xem=0)["chua_doc"], o_dau()), (1, (1, 0, "chua_tra_loi", 1)))
		# Khách nhắn thêm sau khi màn đã lấy tin, trước khi đánh dấu: tin đó chưa hiện ra nên không được coi là đã đọc.
		that = H._ten_nguoi

		def giua_chung(viec):
			def chen(ds):
				viec()
				return that(ds)
			with patch.object(H, "_ten_nguoi", chen):
				H.mo(a)

		def khach_nhan(so_moi):
			frappe.db.set_value(H.DT_HT, a, "so_chua_doc", so_moi)

		def nguoi_kia_doc_roi(viec):
			# Lượt đọc của người kia (không đổi modified) xong trước, nên số chưa đọc quay về đúng số lượt này đã lấy.
			frappe.db.set_value(H.DT_HT, a, "so_chua_doc", 0, update_modified=False)
			viec()
		giua_chung(lambda: khach_nhan(2))
		la("nhắn giữa lúc mở: còn chưa đọc", o_dau(), (1, 0, "chua_tra_loi", 1))
		khach_nhan(1)
		giua_chung(lambda: nguoi_kia_doc_roi(lambda: khach_nhan(1)))
		la("hai người cùng mở, khách nhắn xen giữa: còn chưa đọc (Codex #1097)", o_dau(), (1, 0, "chua_tra_loi", 1))
		giua_chung(lambda: nguoi_kia_doc_roi(lambda: H.danh_dau_chua_doc(a)))
		la("hai người cùng mở, người kia đánh dấu chưa đọc: còn chưa đọc", o_dau(), (1, 0, "chua_tra_loi", 1))
		la("Sales mở đọc", (H.mo(a)["chua_doc"], o_dau()), (0, (0, 1, "da_doc", 0)))
		la("lọc Đã đọc, chưa trả lời ra đúng khách", [x["name"] for x in H.danh_sach(tim=so, tt="da_doc")["ds"]], [a])
		la("đánh dấu chưa đọc", (H.danh_dau_chua_doc(a), o_dau()), ({"ok": 1, "het_gio": 0}, (1, 0, "chua_tra_loi", 1)))
		H.mo(a)
		tin = H.t._tin("zalo", "OA-GIA", "kt1116", "kt1116-" + frappe.generate_hash(length=12), "Vào", int(time.time() * 1000), "Alo", "Chữ", "")
		with patch.object(H, "_hoi_thoai_cua", lambda _tin: (a, False)), patch.object(H, "cd", lambda: frappe._dict(bat=1)), \
				patch.object(H, "nhan_bat", lambda _c, k: k == "zalo"):
			_DA_TAO.append((H.DT_TIN, H.ghi_tin(tin)))
		la("khách nhắn tiếp: hiện lại", o_dau()[:3], (1, 0, "chua_tra_loi"))
		# Khách đã được trả lời, Sales vẫn muốn quay lại sau; kênh hết giờ nhắn thì nằm ở lọc Hết giờ nhắn.
		frappe.db.set_value(H.DT_HT, a, {"cho_tra_loi": 0, "so_chua_doc": 0, "han_nhan": add_to_date(now_datetime(), days=-1)}, update_modified=False)
		la("hết giờ nhắn", (H.danh_dau_chua_doc(a), o_dau()[2]), ({"ok": 1, "het_gio": 1}, "het_gio"))
