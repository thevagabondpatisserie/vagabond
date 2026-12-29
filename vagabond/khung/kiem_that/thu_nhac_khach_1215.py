"""v1215: nhắn lại khách hỏi dở, chạy trên ERPNext thật trong điểm lưu.

Tầng khung đã chạy phép chọn tình huống và giờ. Tầng này hỏi điều nó không trả lời được: cột nhac_lai,
cho_nhac có thật; câu SQL của lượt quét, của số 7 ngày; câu soạn nằm Chờ duyệt mà KHÔNG gọi kênh; khách nhắn
thêm thì câu tự bỏ; Sales bấm Gửi lúc khách đã mua thì không gửi.

Dữ liệu giả, riêng của ca. Lượt quét chỉ nhận hội thoại của ca (chi). Cài đặt thay bằng patch, không ghi. Kênh
gửi khách thay bằng hàm giả đếm số lần gọi.
"""

import json
from datetime import timedelta
from unittest.mock import patch

import frappe
from frappe.utils import now_datetime

from vagabond import co_hoi, hop_thu_khach as H, nhac_khach as NK
from vagabond import nhac_khach_thuan as N
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la


def _luu(d):
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _hoi_thoai(gio, khach="Bánh này giá sao ạ", tiem="Dạ bánh 780.000 đ ạ", gy=None):
	"""Khách nhắn 4 giờ trước mốc gio, tiệm trả lời 3 giờ rưỡi trước."""
	vao, ra = gio - timedelta(hours=4), gio - timedelta(hours=3, minutes=30)
	ht = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "facebook", "khoa": "kiem1215-" + frappe.generate_hash(length=10),
		"ten_hien": "Khách Kiểm Nhắn Lại", "giai_doan": "Tư vấn", "loai_chat": "Hỏi mua", "tin_cuoi_luc": ra, "tin_cuoi_chieu": "Ra",
		"tin_cuoi": tiem, "khach_nhan_cuoi": vao, "han_nhan": vao + timedelta(hours=24), "cho_tra_loi": 0}))
	t1 = _luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": ht.name, "chieu": "Vào", "loai": "Chữ", "nguon": "Khách",
		"trang_thai": "Đã nhận", "noi_dung": khach, "luc": vao, "ma_tin": "k1215:" + frappe.generate_hash(length=12)}))
	_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": ht.name, "chieu": "Ra", "loai": "Chữ", "nguon": "Sales",
		"trang_thai": "Đã gửi", "noi_dung": tiem, "luc": ra, "ma_tin": "k1215:" + frappe.generate_hash(length=12)}))
	frappe.db.set_value(H.DT_HT, ht.name, "goi_y", json.dumps({"tin": t1.name, "luc": str(vao), "loai": "Hỏi mua", "tom_tat": "", "viec": [],
		"dien": gy or {}, "goi_y_mon": [], "chua_khop": [], "ten_mon": {}}), update_modified=False)
	return ht.name


def _o(ht):
	return tuple(frappe.db.get_value(H.DT_HT, ht, ["cho_nhac", "co_du_thao", "hua_nhan_lai"]))


def _nhap(ht, tt="Chờ duyệt"):
	return frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ht, "nhac_lai": ["is", "set"], "trang_thai": tt}, fields=["name", "nhac_lai", "noi_dung", "nguoi"])


@ca("1215 Nhắn lại khách hỏi dở trên ERPNext thật: soạn Chờ duyệt không gọi kênh, tự bỏ khi khách nhắn thêm, xét lại lúc Sales bấm Gửi, giao Sales khi tiệm nợ trả lời, tắt là bỏ hết")
def _():
	gio = now_datetime().replace(hour=13, minute=0, second=0, microsecond=0)
	k = N.doc_cai("")
	k["bat"], k["tu"] = 1, str(gio - timedelta(days=2))
	for x in k["nhom"].values():
		x["bat"] = 1
	c = frappe.get_doc(H.DT_CD)
	c.bat, c.fb_gui = 1, 1
	goi = []

	def kenh(h, chu, *a):
		goi.append(chu)
		return "kiem-" + frappe.generate_hash(length=10)

	with patch.object(H, "cd", lambda: c), patch.object(H, "_gui_kenh", kenh), patch.object(H, "gui_bat", lambda c, k: 1), \
			patch.object(NK, "now_datetime", lambda: gio), patch.object(H, "now_datetime", lambda: gio):
		a, no = _hoi_thoai(gio), _hoi_thoai(gio, tiem="Dạ chị chờ chút, bếp báo thì nhắn chị ngay ạ")
		kq = NK._quet(k, c, gio, [a, no])
		la("lượt quét", (kq["soan"], kq["sales"], kq["loi"]), (1, 1, 0))
		la("câu soạn chờ Sales", ([x.nhac_lai for x in _nhap(a)], _o(a)), (["hoi_gia:1"], (1, 1, 0)))
		dung("chữ đã điền đủ", "[" not in _nhap(a)[0].noi_dung)
		la("tiệm nợ câu trả lời: không soạn, bật Hứa nhắn lại", (len(_nhap(no)), _o(no)), (0, (0, 0, 1)))
		la("không gọi kênh lần nào", goi, [])
		kq = NK._quet(k, c, gio + timedelta(minutes=10), [a, no])
		la("quét lại không soạn thêm, không nhắc Sales thêm", (kq["soan"], kq["sales"], len(_nhap(a))), (0, 0, 1))
		la("lọc Nên nhắn lại", [r["name"] for r in H.danh_sach(so_ngay=0, tim="Khách Kiểm Nhắn Lại", tt="nen_nhan_lai")["ds"]], [a])

		frappe.db.set_value(H.DT_HT, a, "loai_chat", "Khiếu nại", update_modified=False)
		loi = ""
		try:
			H.gui(ht=a, noi_dung=_nhap(a)[0].noi_dung, khoa_gui="k1215a", du_thao=_nhap(a)[0].name)
		except frappe.ValidationError as e:
			loi = str(e)
		la("khách vừa khiếu nại: bấm Gửi bị giữ, câu bỏ, kênh không gọi", (bool(loi), len(_nhap(a)), goi), (True, 0, []))

		b = _hoi_thoai(gio)
		NK._quet(k, c, gio, [b])
		r = H.gui(ht=b, noi_dung=_nhap(b)[0].noi_dung, khoa_gui="k1215b", du_thao=_nhap(b)[0].name)
		la("Sales bấm Gửi: tới kênh đúng một lần", (r["ok"], len(goi), len(_nhap(b, "Đã gửi")), _o(b)[0]), (1, 1, 1, 0))
		la("số 7 ngày đọc được", NK.so_tuan(gio + timedelta(minutes=1))["hoi_gia"]["gui"] >= 1, True)

		d = _hoi_thoai(gio)
		NK._quet(k, c, gio, [d])
		H.gui(ht=d, noi_dung="Dạ tiệm chào chị ạ", khoa_gui="k1215d")
		la("Sales tự nhắn câu khác: câu soạn bỏ", (len(_nhap(d)), len(_nhap(d, "Đã bỏ")), _o(d)[0]), (0, 1, 0))
		H.gui(ht=no, noi_dung="Dạ bếp báo còn bánh ạ", khoa_gui="k1215n")
		la("Sales đã trả lời: Hứa nhắn lại do hệ thống bật tự tắt", _o(no)[2], 0)

		no2 = _hoi_thoai(gio, tiem="Dạ chị chờ chút, bếp báo thì nhắn chị ngay ạ")
		NK._quet(k, c, gio, [no2])
		la("hệ thống bật Hứa nhắn lại", _o(no2)[2], 1)
		NK.sales_da_nhan(no2, frappe.db.get_value(H.DT_HT, no2, ["hua_nhan_lai", "hen_luc"], as_dict=True))
		la("nhận ra lời hứa của hệ thống bằng cột giờ thật", _o(no2)[2], 0)
		frappe.db.set_value(H.DT_HT, no2, {"hua_nhan_lai": 1, "hen_luc": gio + timedelta(hours=2)}, update_modified=False)
		NK.sales_da_nhan(no2, frappe.db.get_value(H.DT_HT, no2, ["hua_nhan_lai", "hen_luc"], as_dict=True))
		la("lời hứa Sales tự đặt thì giữ", _o(no2)[2], 1)

		e = _hoi_thoai(gio)
		NK._quet(k, c, gio, [e])
		tat = N.doc_cai("")
		with patch.object(NK, "cai", lambda c=None: tat):
			NK.quet([e])
		la("tắt công tắc: câu đang chờ bỏ", (len(_nhap(e)), _o(e)[:2]), (0, (0, 0)))

		f = _hoi_thoai(gio)
		frappe.db.set_value(H.DT_HT, f, "kenh", "zalo_rieng", update_modified=False)
		NK._quet(k, c, gio, [f])
		la("chat Zalo riêng: không soạn", len(_nhap(f)), 0)
		tr = _hoi_thoai(gio, tiem="Dạ tiệm đã nhận thanh toán 780.000 đ ạ")
		NK._quet(k, c, gio, [tr])
		la("tiệm đã báo nhận tiền (đơn ở Pancake): không soạn", len(_nhap(tr)), 0)
		mt = _hoi_thoai(gio, khach="Chị muốn đặt thêm bánh nữa, giá sao ạ")
		for i, (chieu, nguon, chu) in enumerate((("Vào", "Khách", "Bánh này giá sao ạ"), ("Ra", "Sales", "Dạ tiệm đã nhận thanh toán 780.000 đ ạ"))):
			_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": mt, "chieu": chieu, "loai": "Chữ", "nguon": nguon, "trang_thai": "Đã gửi" if i else "Đã nhận",
				"noi_dung": chu, "luc": gio - timedelta(hours=6 - i), "ma_tin": "k1215:" + frappe.generate_hash(length=12)}))
		with patch.object(NK, "_don", lambda cac, bg: {"ten": "", "ma": "K1215", "tien": "da_tra", "ngay": "", "luc": gio - timedelta(hours=5, minutes=30)}):
			NK._quet(k, c, gio, [mt])
		la("mua xong rồi hỏi mua thêm trong cùng lượt: vẫn soạn", [x.nhac_lai for x in _nhap(mt)], ["hoi_gia:1"])
		with patch.object(co_hoi, "_da_mua", lambda ch, sau: True):
			g = _hoi_thoai(gio)
			NK._quet(k, c, gio, [g])
			la("khách đã mua: không soạn", len(_nhap(g)), 0)
