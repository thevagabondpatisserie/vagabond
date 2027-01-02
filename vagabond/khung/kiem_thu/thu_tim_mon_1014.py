# -*- coding: utf-8 -*-
"""Ca kiểm v1014: ô chọn mã hàng tìm theo từng chữ và nhận chính tả quen sai.

Kế toán báo 24/12/2026: gõ "pitaschio s" ở bảng nguyên liệu công thức không ra
"Pistachio sponge". Dữ liệu giả cùng dạng (MON0000x), không chép từ site.
"""

import os

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

frappe = gia_lap()

from vagabond import tim_mon as T  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Dòng như hàm item_query công thức trả: mã, tên, nhóm, mô tả.
DANH_MUC = [
	["MON00001", "Pistachio sponge, bông lan hạt dẻ cười", "Bán thành phẩm Bánh", "Pitaschio Biscuit Sponge"],
	["MON00002", "Pistachio chantilly cream, kem hạt dẻ cười", "Bán thành phẩm Bánh", "Pitaschio Paste"],
	["MON00003", "Dark chocolate roll cake, bông lan cuộn", "Bán thành phẩm Bánh", ""],
	["MON00004", "Sponge vani, bông lan vani", "Bán thành phẩm Bánh", ""],
	["MON00005", "Đường cát trắng", "Nguyên vật liệu", "Đường"],
]


def _goi_gia(danh_muc=DANH_MUC, ghi=None):
	"""Hàm tìm giả như ERPNext: so NGUYÊN chuỗi (LIKE %txt%) với từng ô, không phân
	biệt hoa thường và dấu như bảng mã utf8mb4_unicode_ci của site."""
	def goi(txt, start, page_len):
		if ghi is not None:
			ghi.append((txt, start, page_len))
		k = T.gap(txt)
		ra = [h for h in danh_muc if any(k in T.gap(o) for o in h)]
		return ra[start:start + page_len] if page_len else ra[start:]
	return goi


def _ma(ds):
	return [h[0] for h in ds]


@ca("v1014 gõ 'pitaschio s' ra Pistachio sponge (lỗi Kế toán báo 24/12)")
def _loi_bao():
	la("hàm gốc trống", _goi_gia()("pitaschio s", 0, 20), [])
	la("chữ s giữa chữ 'paste' không tính", T.khop_het(["pitaschio", "s"], DANH_MUC[1]), False)
	la("ô chọn mới", _ma(T.gop(_goi_gia(), "pitaschio s", 0, 20)), ["MON00001"])
	la("viết đúng 'pistachio s'", _ma(T.gop(_goi_gia(), "pistachio s", 0, 20)), ["MON00001"])


@ca("v1014 chữ không liền nhau, khác thứ tự, không dấu, viết hoa vẫn khớp")
def _tung_chu():
	la("pista spon", _ma(T.gop(_goi_gia(), "pista spon", 0, 20)), ["MON00001"])
	la("ngược thứ tự", _ma(T.gop(_goi_gia(), "sponge pistachio", 0, 20)), ["MON00001"])
	la("không dấu", _ma(T.gop(_goi_gia(), "bong lan cuon", 0, 20)), ["MON00003"])
	la("có dấu, hoa", _ma(T.gop(_goi_gia(), "BÔNG LAN vani", 0, 20)), ["MON00004"])
	la("chữ đ", _ma(T.gop(_goi_gia(), "duong cat", 0, 20)), ["MON00005"])
	la("thiếu một chữ thì không ra", _ma(T.gop(_goi_gia(), "pistachio vani", 0, 20)), [])


@ca("v1014 gõ một chữ thường: trả NGUYÊN kết quả hàm gốc, không tìm thêm")
def _mot_chu():
	ghi = []
	ra = T.gop(_goi_gia(ghi=ghi), "sponge", 2, 5)
	la("kết quả", ra, _goi_gia()("sponge", 2, 5))
	la("gọi đúng một lần, giữ start và page_len", ghi, [("sponge", 2, 5)])


@ca("v1014 gõ một chữ quen sai: ra cả mã viết đúng lẫn mã còn chữ sai")
def _chu_sai():
	la("pitaschio", _ma(T.gop(_goi_gia(), "pitaschio", 0, 20)), ["MON00001", "MON00002"])
	dm = [["MON00009", "Pistachio paste", "Nguyên vật liệu", ""]]
	la("chỉ còn tên đúng", _ma(T.gop(_goi_gia(dm), "Pitaschio", 0, 20)), ["MON00009"])
	la("bien_the hai chiều", T.bien_the("pistachio"), ["pistachio", "pitaschio"])


@ca("v1014 mã khớp nguyên chuỗi đứng trước, không lặp mã, cắt trang đúng")
def _thu_tu():
	dm = DANH_MUC + [["MON00006", "Hạt dẻ cười rang", "Nguyên vật liệu", "pistachio sponge mix"]]
	ra = _ma(T.gop(_goi_gia(dm), "pistachio sponge", 0, 20))
	la("nguyên chuỗi trước", ra, ["MON00001", "MON00006"])
	ra2 = _ma(T.gop(_goi_gia(dm), "sponge pistachio", 0, 20))
	la("không lặp", sorted(ra2), ["MON00001", "MON00006"])
	la("trang hai", _ma(T.gop(_goi_gia(dm), "sponge pistachio", 1, 1)), [ra2[1]])
	la("page_len 0 lấy hết", len(T.gop(_goi_gia(dm), "sponge pistachio", 0, 0)), 2)


@ca("v1014 dòng dạng dict (as_dict) và tuple cũng lọc được")
def _dang_dong():
	dm = [{"name": "MON00001", "item_name": "Pistachio sponge", "description": None},
		{"name": "MON00004", "item_name": "Sponge vani", "description": None}]

	def goi(txt, s, n):
		return [h for h in dm if txt.lower() in str(h["item_name"]).lower()][s:s + n]
	la("dict", [h["name"] for h in T.gop(goi, "vani spon", 0, 20)], ["MON00004"])
	tp = [tuple(h) for h in DANH_MUC]

	def goi2(txt, s, n):
		return [h for h in tp if any(T.gap(txt) in T.gap(o) for o in h)][s:s + n]
	la("tuple", _ma(T.gop(goi2, "cuon roll", 0, 20)), ["MON00003"])


@ca("v1014 hooks ghi đè đúng hai hàm tìm mã hàng của ERPNext và hàm có whitelist")
def _hook():
	from vagabond import hooks
	la("ghi đè", hooks.override_whitelisted_methods, {
		"erpnext.controllers.queries.item_query": "vagabond.tim_mon.tim_mon",
		"erpnext.manufacturing.doctype.bom.bom.item_query": "vagabond.tim_mon.tim_mon_bom",
	})
	la("whitelist", all(hasattr(f, "__vgb_methods__") for f in (T.tim_mon, T.tim_mon_bom)), True)


@ca("v1014 thay hàm ERPNext ở before_request: thay một lần, giữ hàm gốc, gọi không đệ quy; lỗi thì nuốt, không hỏng lượt gọi")
def _thay():
	import sys
	import types

	goc_chung = lambda doctype, txt, sf, s, n, f, as_dict=False: [["MON00001", "Pistachio sponge"]] if "pis" in txt.lower() else []  # noqa: E731
	goc_bom = lambda doctype, txt, sf, s, n, f: [["MON00002", "Pistachio paste"]] if "pis" in txt.lower() else []  # noqa: E731
	q = types.ModuleType("erpnext.controllers.queries")
	q.item_query = goc_chung
	b = types.ModuleType("erpnext.manufacturing.doctype.bom.bom")
	b.item_query = goc_bom
	ten = {"erpnext": types.ModuleType("erpnext"), "erpnext.controllers": types.ModuleType("erpnext.controllers"),
		"erpnext.controllers.queries": q, "erpnext.manufacturing": types.ModuleType("erpnext.manufacturing"),
		"erpnext.manufacturing.doctype": types.ModuleType("erpnext.manufacturing.doctype"),
		"erpnext.manufacturing.doctype.bom": types.ModuleType("erpnext.manufacturing.doctype.bom"),
		"erpnext.manufacturing.doctype.bom.bom": b}
	ten["erpnext.controllers"].queries = q
	ten["erpnext.manufacturing.doctype.bom"].bom = b
	cu = {k: sys.modules.get(k) for k in ten}
	luu = dict(T._GOC)
	from vagabond import tim_kiem
	hang = tim_kiem.hang_cua_mon
	try:
		tim_kiem.hang_cua_mon = lambda: {}
		sys.modules.update(ten)
		T._GOC.clear()
		T.gan_vao_erpnext()
		T.gan_vao_erpnext()
		la("đã thay", (q.item_query is T.tim_mon, b.item_query is T.tim_mon_bom), (True, True))
		la("giữ gốc", (T._goc_chung() is goc_chung, T._goc_bom() is goc_bom), (True, True))
		la("thay lần hai không đổi", T.thay_ham(q, "item_query", T.tim_mon, "chung"), False)
		la("gọi qua tên ERPNext không đệ quy", [r[0] for r in q.item_query("Item", "spo pis", "name", 0, 20, {})], ["MON00001"])
		la("công thức", [r[0] for r in b.item_query("Item", "pis pas", "name", 0, 20, {})], ["MON00002"])
		T._GOC.clear()
		del sys.modules["erpnext.controllers.queries"]
		ten["erpnext.controllers"].queries = None
		T.gan_vao_erpnext()
		la("lỗi import thì nuốt, đánh dấu để không thử mãi", T._GOC.get("_da_gan"), True)
	finally:
		tim_kiem.hang_cua_mon = hang
		for k, v in cu.items():
			if v is None:
				sys.modules.pop(k, None)
			else:
				sys.modules[k] = v
		T._GOC.clear()
		T._GOC.update(luu)
		for f in (T.tim_mon, T.tim_mon_bom):
			if hasattr(f, "_vgb_goc"):
				del f._vgb_goc


@ca("v1014 before_request có hàm thay, đặt SAU hook tên miền")
def _hook_truoc():
	from vagabond import hooks
	la("before_request", [h for h in hooks.before_request if "dinh_tuyen_nhanh" not in h],
		["vagabond.ten_mien.truoc_request", "vagabond.app_ngung.truoc_request", "vagabond.tim_mon.gan_vao_erpnext", "vagabond.may_quet.truoc_request"])
