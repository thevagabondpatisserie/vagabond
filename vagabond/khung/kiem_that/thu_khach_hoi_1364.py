"""v1367 bench: đếm câu khách hỏi trong chat trên bảng thật, trong điểm lưu.

Hỏi điều tầng khung không trả lời được: các câu đọc Hoi Thoai, Tin Nhan, Don Hop Thu có chạy trên cột thật không,
và chat không được đọc (chat riêng của nhân viên, nhóm, Sonneto, khiếu nại, ngừng nhận) có thật bị lọc ra không.

Hội thoại, tin, đơn, mã hàng đều giả, do ca tạo. Lượt tính chỉ nhận danh sách hội thoại và mã hàng của ca.
"""

from datetime import timedelta
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime, nowdate

from vagabond import de_xuat_tuan as W
from vagabond import khach_hoi as K
from vagabond import tat_ban_web
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la

HT, TIN = "Vagabond Hoi Thoai", "Vagabond Tin Nhan"


def _luu(d):
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _ht(bg, cau, tra="", truoc=1, don=0, **o):
	"""Một hội thoại giả, khách nhắn một câu cách đây `truoc` ngày, tiệm đáp sau đó."""
	ht = _luu(frappe.get_doc({"doctype": HT, "kenh": "zalo", "khoa": "kiem1364-" + frappe.generate_hash(length=12), "ten_hien": "Khách Kiểm"})).name
	for chieu, chu, luc in (("Vào", cau, bg - timedelta(days=truoc)), ("Ra", tra, bg - timedelta(days=truoc, minutes=-5))):
		if chu:
			_luu(frappe.get_doc({"doctype": TIN, "hoi_thoai": ht, "chieu": chieu, "loai": "Chữ", "nguon": "Khách" if chieu == "Vào" else "Trang hoặc Pancake",
				"noi_dung": chu, "luc": luc, "ma_tin": "kiem1364-" + frappe.generate_hash(length=12)}))
	if don:
		_luu(frappe.get_doc({"doctype": "Vagabond Don Hop Thu", "hoi_thoai": ht, "trang_thai": "Đã lên đơn", "gui_luc": bg - timedelta(hours=3)}))
	# Hook của tin có thể tự đặt lại các ô này lúc insert: ghi thẳng đúng mốc của ca.
	frappe.db.set_value(HT, ht, dict({"khach_nhan_cuoi": bg - timedelta(days=truoc), "khong_nhan": 0, "loai_chat": ""}, **o), update_modified=False)
	return ht


@ca("1364 câu khách hỏi: đếm đúng khách, đúng người đã mua; chat riêng, nhóm, Sonneto, khiếu nại, ngừng nhận, tin cũ không được đọc")
def _():
	bg = now_datetime()
	ten = "Zq" + "".join(c for c in frappe.generate_hash(length=12) if c.isalpha()) + "ora"
	hoi = lambda i: "Bánh %s size nào cho %d người?" % (ten, i)
	ds = [_ht(bg, hoi(i)) for i in range(4)]
	ds += [_ht(bg, hoi(4), tra="Tiệm đã nhận được thanh toán, cảm ơn Quý khách"), _ht(bg, hoi(5), don=1)]
	cam = [_ht(bg, hoi(6), kenh="zalo_rieng"), _ht(bg, hoi(7), ma_khach_kenh="pzl_g_kiem"), _ht(bg, hoi(8), kenh="facebook_so"), _ht(bg, hoi(9), loai_chat="Khiếu nại"),
		_ht(bg, hoi(10), khong_nhan=1), _ht(bg, hoi(11), chu_rieng="Administrator"), _ht(bg, hoi(12), truoc=9)]
	la("chỉ sáu hội thoại được đọc", sorted(K._hoi_thoai(bg - timedelta(days=K.NGAY), ds + cam)), sorted(ds))
	la("danh sách rỗng là không đọc ai", K._hoi_thoai(bg - timedelta(days=K.NGAY), []), [])
	tuan = W.thu_hai(bg)
	with patch.object(K, "_mon_ban", lambda: [{"ten": "Bánh %s (16cm)" % ten, "anh": ""}]):
		y = K.tinh(tuan, bg, [], [], {}, [], chi=ds + cam)
		la("hai ý", [(d["loai"], d["mo"]) for d in y], [("mon", "6 khách hỏi, 2 khách đã mua."), ("cau", "6 trong 6 khách nhắn tuần qua hỏi hoặc chọn cỡ bánh.")])
		bai = [{"chu": "Bánh " + ten, "luc": str(bg), "don": 0, "y": W.khoa(tuan, "hoi_co")}]
		la("món vừa có bài, câu đã có bài thì nghỉ", K.tinh(tuan, bg, bai, [], {}, [], chi=ds + cam), [])


@ca("1364 món đang bán: chỉ món thường bật bán, có giá, không tắt trên web; mã sỉ, mã mùa, bao bì không vào; bánh mùa phải còn số")
def _():
	duoi = frappe.generate_hash(length=8).upper()
	ma = {}
	# Chèn bằng mã thường rồi ghi thẳng ô cần thử: ca hỏi câu đọc, không hỏi luật đặt mã của từng nhóm.
	for k, o in (("thuong", {}), ("nghi", {"disabled": 1}), ("khong_ban", {"is_sales_item": 0}), ("khong_gia", {"standard_rate": 0}), ("tat_web", {tat_ban_web.TRUONG: add_to_date(nowdate(), days=1)}),
			("mua", {"dau": "BASS"}), ("si", {"dau": "BAWS"}), ("bao_bi", {"dau": "BAPK"}), ("dich_vu", {"dau": "DV"})):
		d = _luu(frappe.get_doc({"doctype": "Item", "item_code": "BAWC-KIEM1364-%s-%d" % (duoi, len(ma)), "item_name": "Bánh Kiểm %s" % nen.chu_thu(),
			"item_group": nen._mot("Item Group", {"is_group": 0}), "stock_uom": nen._mot("UOM", {}), "is_stock_item": 0, "is_sales_item": 1, "standard_rate": 100000}))
		ma[k] = o.pop("dau", "BAWC") + d.name[4:]
		frappe.db.set_value("Item", d.name, dict({"item_code": ma[k], "item_name": "Bánh Kiểm " + k}, **o), update_modified=False)
	with patch.object(W, "_mon_mua", lambda: ([{"ten": "Bánh Giả Hết", "anh": "", "con": 0}, {"ten": "Bánh Giả Còn", "anh": "", "con": 3}], "")):
		la("món", [m["ten"] for m in K._mon_ban(list(ma.values()))], ["Bánh Giả Còn", "Bánh Kiểm thuong"])
		la("danh sách rỗng là không đọc món nào của danh mục", [m["ten"] for m in K._mon_ban([])], ["Bánh Giả Còn"])
