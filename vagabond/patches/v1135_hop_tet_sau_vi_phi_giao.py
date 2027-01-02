"""v1135 (anh Việt 28/12/2026): sáu thẻ vị có hình và mức miễn phí giao theo số hộp của hộp Tết.

Thẻ vị: chữ lấy theo danh sách Nguyên liệu chính đang có trên trang, hình tách từ catalogue tiệm phát hành.
Phí giao: hộp Tết miễn phí giao nội thành từ 5 hộp. Chỉ điền ô còn trống, ô nào người đã điền thì giữ nguyên.
Không chạm đơn hàng: đơn đã đặt giữ phí đã lưu."""
import json

import frappe

MA = "BASS00069"
PHI = {"mp_ma_hang": MA, "mp_tu_so": 5, "mp_ten": "Hộp Tết Eau de Mùi"}
# \u00a0 là dấu cách dính: "Lê Dương", "Mãng Cầu" không bị cắt đôi khi xuống dòng.
_H = "/assets/vagabond/web_order/vi-hop-tet/%s.webp"
VI = [
	{"ten": "Bánh Dứa Truyền\u00a0Thống", "luong": "2 bánh, 35 g mỗi bánh", "mo_ta": "Vỏ vàng, nhân dứa\u00a0mật Lê\u00a0Dương nấu\u00a0chậm", "anh": _H % "dua"},
	{"ten": "Bánh Xoài Me", "luong": "2 bánh, 35 g mỗi bánh", "mo_ta": "Vỏ xám kiều\u00a0mạch và Earl\u00a0Grey, nhân xoài\u00a0cát và me", "anh": _H % "xoai-me"},
	{"ten": "Bánh Mãng\u00a0Cầu Dâu\u00a0Dẻo", "luong": "2 bánh, 35 g mỗi bánh", "mo_ta": "Vỏ xanh genmaicha và matcha, nhân mãng\u00a0cầu và dâu\u00a0tây sấy\u00a0dẻo", "anh": _H % "mang-cau"},
	{"ten": "Bánh Hoa Cúc Đỏ", "luong": "1 bánh, 40 g", "mo_ta": "Nhân dứa\u00a0mật và trứng\u00a0muối Phụng\u00a0Hoàng", "anh": _H % "cuc-do"},
	{"ten": "Bánh Hoa Sakura\u00a0Hồng", "luong": "1 bánh, 40 g", "mo_ta": "Nhân raspberry và hoa hibiscus", "anh": _H % "sakura"},
	{"ten": "Bánh Hoa Moonflower\u00a0Tím", "luong": "1 bánh, 40 g", "mo_ta": "Nhân dâu\u00a0tằm và mứt vỏ cam nhà\u00a0làm", "anh": _H % "moonflower"},
]


def ap(ma, phi, vi):
	from vagabond.banh_web import tach_dong

	dem = {"vi": 0, "phi": 0}
	for r in frappe.db.sql("""select distinct m.name, m.mp_ma_hang, m.mp_ten, m.mp_tu_so from `tabVagabond Mua Vu` m
		join `tabVagabond Mua Vu Dong` d on d.parent = m.name
		where d.ma_hang = %s and m.tinh_trang = 'Dang ban'""", (ma,), as_dict=True):
		if not (r.mp_ma_hang or r.mp_ten or r.mp_tu_so):
			frappe.db.set_value("Vagabond Mua Vu", r.name, phi, update_modified=False)
			dem["phi"] += 1
	for r in frappe.db.sql("select name, ma_hang, vi_hinh from `tabVagabond Banh Web` where mua_vu = 1 and ma_hang like %s",
		("%" + ma + "%",), as_dict=True):
		if ma in tach_dong(r.ma_hang) and not (r.vi_hinh or "").strip():
			frappe.db.set_value("Vagabond Banh Web", r.name, "vi_hinh", json.dumps(vi, ensure_ascii=False), update_modified=False)
			dem["vi"] += 1
	return dem


def execute():
	print("v1135_hop_tet_sau_vi_phi_giao: %s" % ap(MA, PHI, VI))
