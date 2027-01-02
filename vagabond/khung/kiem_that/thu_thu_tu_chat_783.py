"""v783: chat khách mới nhắn (trợ lý chưa xếp loại) nằm đầu danh sách Chat tư vấn khách, chạy trên MariaDB thật.

Tầng khung chạy câu ORDER BY trên SQLite. Tầng này hỏi điều SQLite không thay được: MariaDB thật xếp
hội thoại có loai_chat NULL ra sao trong danh_sach.

Dữ liệu giả, riêng của ca: bốn hội thoại do ca tạo, tìm bằng tên riêng của ca. Ca không đọc hay sửa
hội thoại thật nào (danh sách lọc theo tên riêng của ca), không ghi Cài đặt.
"""

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import hop_thu_khach
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la


def _ht(ten, phut, loai, cho):
	d = frappe.get_doc({"doctype": hop_thu_khach.DT_HT, "kenh": "zalo", "khoa": "kiem783-" + frappe.generate_hash(length=10),
		"ten_hien": ten, "giai_doan": "Mới hỏi", "tin_cuoi": "Tin thử của ca", "cho_tra_loi": cho, "so_chua_doc": 1,
		"tin_cuoi_luc": add_to_date(now_datetime(), minutes=phut),
		# Hạn nhắn còn 7 ngày như tin khách thật vừa tới; chip Chưa trả lời lọc han_nhan > bây giờ (Codex #725).
		"han_nhan": add_to_date(now_datetime(), days=7, minutes=phut)})
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	# loai_chat NULL thật như hội thoại trợ lý chưa xếp loại (không phải chuỗi rỗng).
	frappe.db.sql("update `tab%s` set loai_chat = %%s where name = %%s" % hop_thu_khach.DT_HT, (loai, d.name))
	return d.name


@ca("783 Chat tư vấn khách trên MariaDB thật: chat mới nhắn chưa xếp loại nằm đầu, Khiếu nại cũ xếp theo giờ")
def _():
	ten = "KiemBayTamBa" + frappe.generate_hash(length=6)
	moi = _ht(ten, -1, None, 1)
	da_tra = _ht(ten, -5, "Hỏi mua", 0)
	cu = _ht(ten, -60, None, 0)
	kn = _ht(ten, -600, "Khiếu nại", 1)
	la("loai_chat NULL thật", frappe.db.sql("select loai_chat is null from `tab%s` where name = %%s" % hop_thu_khach.DT_HT, moi)[0][0], 1)
	r = hop_thu_khach.danh_sach(so_ngay=0, tim=ten)
	la("thứ tự trên MariaDB", [x["name"] for x in r["ds"]], [moi, da_tra, cu, kn])
	r = hop_thu_khach.danh_sach(so_ngay=0, tim=ten, tt="chua_tra_loi")
	la("chip Chưa trả lời", [x["name"] for x in r["ds"]], [moi, kn])
