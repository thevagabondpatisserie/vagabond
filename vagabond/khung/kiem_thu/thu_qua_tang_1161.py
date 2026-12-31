# -*- coding: utf-8 -*-
"""v1161 (anh Việt 28/12/2026): quà tặng kèm đơn đặt là một chương trình ở màn Khuyến mãi, máy tự thêm, tự đếm.

"chứ thực ra nó chỉ đơn giản là quà tặng... Phải làm những cái gì mang tính phổ quát chứ." Ca chốt phần thuần: điều kiện mua,
số phần được tặng, dòng quà khách không trả tiền, Sales sửa đơn không mất hay nhân đôi quà, câu nhắc quà trên web, và lỗi
phần quà không chặn đơn của khách. Phần chạm hệ thật ở kiem_that/thu_qua_tang_1161.py. Dữ liệu GIẢ."""
import types
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import cua_don as C  # noqa: E402
from vagabond import google_merchant as gm  # noqa: E402
from vagabond import in_san_web as isw  # noqa: E402
from vagabond import khuyen_mai as K  # noqa: E402
from vagabond import mua_vu_web as w  # noqa: E402
from vagabond import qua_tang_don as q  # noqa: E402
from vagabond import so_don_erp_thuan as S  # noqa: E402

SP = {"HOP": {"ten": "Hộp Giả", "gia": 500000}, "KHAN": {"ten": "Khăn Giả", "gia": 60000}, "BANH": {"ten": "Bánh Giả", "gia": 100000}}


def _km(cach="Tang mon", dk=(("HOP", 1),), ud=(("KHAN", 1),), **k):
	return dict({"name": "KM1", "cach_thuc": cach, "dong_mon": [{"vai_tro": "Dieu kien", "item_code": m, "so_luong": n} for m, n in dk]
		+ [{"vai_tro": "Uu dai", "item_code": m, "so_luong": n} for m, n in ud]}, **k)


def _don(*items):
	return S.ap_than({}, {"items": [dict({"variation_id": m, "quantity": n}, **(k[0] if k else {})) for m, n, *k in items]}, SP, {})


@ca("v1161 số phần quà: Tặng món mỗi đơn một phần dù mua mấy hộp; Mua X tặng Y đủ mấy bộ tặng mấy phần; thiếu món, thiếu tiền, thiếu số món thì không")
def _():
	la("tặng món", [q.qua_cua(_km(), {"HOP": n}, 1) for n in (0, 1, 5)], [{}, {"KHAN": 1}, {"KHAN": 1}])
	la("mua 2 tặng 1", [q.qua_cua(_km("Mua X tang Y", (("HOP", 2),)), {"HOP": n}, 1) for n in (1, 2, 5)], [{}, {"KHAN": 1}, {"KHAN": 2}])
	la("phải đủ cả hai món", [q.qua_cua(_km(dk=(("HOP", 1), ("BANH", 2))), m, 1) for m in ({"HOP": 1}, {"HOP": 1, "BANH": 1}, {"HOP": 1, "BANH": 2})], [{}, {}, {"KHAN": 1}])
	la("đơn từ 1 triệu, không cần món nào", [q.qua_cua(_km(dk=(), hd_toi_thieu=1000000), {"BANH": 9}, t) for t in (999999, 1000000)], [{}, {"KHAN": 1}])
	la("từ 3 món", [q.qua_cua(_km(dk=(), sl_toi_thieu=3), {"BANH": n}, 1) for n in (2, 3)], [{}, {"KHAN": 1}])
	la("nhiều món quà", q.qua_cua(_km(ud=(("KHAN", 1), ("BANH", 2))), {"HOP": 1}, 1), {"KHAN": 1, "BANH": 2})
	la("đơn trống", q.qua_cua(_km(dk=(), so_lan_toi_da=5), {}, 0), {})


@ca("v1161 món mua: quà và hàng tặng trong đơn không tự làm điều kiện để được tặng tiếp; tiền hàng tính sau giảm từng món")
def _():
	o = _don(("HOP", 2), ("BANH", 1, {"is_bonus_product": True, "discount_each_product": 100, "is_discount_percent": True}), ("HOP", 1, {"discount_each_product": 50000}))
	la("mua", q.mua_cua(o["items"]), ({"HOP": 3}, 1450000))
	la("đơn dạng Pancake", q.mua_cua([{"quantity": 1, "variation_info": {"display_id": "HOP", "retail_price": 5}}, {"quantity": 0, "variation_info": {"display_id": "X"}}]), ({"HOP": 1}, 5))


@ca("v1161 dòng quà: khách không trả thêm đồng nào, chạy lại không thêm, đổi số thì đổi đúng dòng, gỡ thì về như cũ")
def _():
	o = _don(("HOP", 2), ("BANH", 1))
	p = S.dat_qua(o, [("KHAN", 1, "KM1")], SP)
	la("dòng", [(x["id"], x["variation_id"], x["quantity"], x["total_discount"], x["is_bonus_product"], x["qua_cho"]) for x in p["items"][2:]], [(3, "KHAN", 1, 60000, True, "KM1")])
	la("khách phải trả không đổi", (p["total_price_after_sub_discount"], p["con_thu"]), (o["total_price_after_sub_discount"], o["con_thu"]))
	dung("chạy lại trả nguyên đơn", S.dat_qua(p, [("KHAN", 1, "KM1")], SP) is p)
	p2 = S.dat_qua(p, [("KHAN", 3, "KM1")], SP)
	la("đổi số", ([(x["variation_id"], x["quantity"]) for x in p2["items"]], p2["con_thu"]), ([("HOP", 2), ("BANH", 1), ("KHAN", 3)], o["con_thu"]))
	g = S.dat_qua(p, [], SP)
	la("gỡ", (g["items"], g["total_price"]), (o["items"], o["total_price"]))


@ca("v1161 Sales sửa đơn: màn không gửi lại, gửi đổi số hay gửi trùng thì quà vẫn đúng một phần; khăn khách mua thêm vẫn tính tiền; đơn chỉ còn quà thì không nhận")
def _():
	p = S.dat_qua(_don(("HOP", 2)), [("KHAN", 1, "KM1")], SP)
	xem = lambda items: [(x["variation_id"], x["quantity"], x["total_discount"]) for x in S.ap_than(p, {"items": items}, SP, {})["items"]]  # noqa: E731
	hop, qua = {"variation_id": "HOP", "quantity": 3}, {"variation_id": "KHAN", "quantity": 4, "is_bonus_product": True, "discount_each_product": 100, "is_discount_percent": True}
	la("thẻ không biết có quà", xem([hop]), [("HOP", 3, 0), ("KHAN", 1, 60000)])
	la("gửi lại đổi số", xem([hop, qua]), [("HOP", 3, 0), ("KHAN", 1, 60000)])
	la("khách mua thêm", xem([hop, {"variation_id": "KHAN", "quantity": 2}]), [("HOP", 3, 0), ("KHAN", 2, 0), ("KHAN", 1, 60000)])
	nem("bỏ hết món mua", lambda: xem([qua]), S.LoiDon)
	la("đơn không có quà không đổi", S.giu_qua([qua], _don(("HOP", 1))["items"]), ([qua], []))
	# Quán sỉ mua bánh giá sỉ, được tặng đúng bánh đó (dòng quà theo giá niêm yết) và ngược lại: giá hai dòng không lẫn nhau.
	si = dict(SP, HOP=dict(SP["HOP"], gia=80000))
	p = S.dat_qua(S.ap_than({}, {"items": [{"variation_id": "HOP", "quantity": 2}]}, si, {}), [("HOP", 1, "KM1")], SP)
	la("lúc lên", p["total_price_after_sub_discount"], 160000)
	for ten, bang in (("giá sỉ đọc lại", si), ("món ngừng bán", {}), ("giá niêm yết đổi", {"HOP": {"ten": "H", "gia": 990000, "anh": ""}})):
		s = S.ap_than(p, {"items": [{"variation_id": "HOP", "quantity": 2}]}, bang, {})
		la(ten, (s["total_price_after_sub_discount"], [(x["id"], x["variation_info"]["retail_price"]) for x in s["items"]]), (160000, [(1, 80000), (2, SP["HOP"]["gia"])]))
	k = S.dat_qua(_don(("HOP", 1)), [("KHAN", 1, "KM1")], SP)
	s = S.ap_than(k, {"items": [{"variation_id": "HOP", "quantity": 1}, {"variation_id": "KHAN", "quantity": 1}]}, {"KHAN": {"ten": "K", "gia": 45000, "anh": ""}}, {})
	la("mua thêm món đang được tặng: theo giá của khách lúc sửa, không theo giá dòng quà", [x["variation_info"]["retail_price"] for x in s["items"]], [SP["HOP"]["gia"], 45000, SP["KHAN"]["gia"]])


@ca("v1161 khai chương trình: sai cách thức, đòi mã, đòi OTP, món tặng ngưng dùng hay chưa mở bán, tặng mọi đơn không giới hạn đều báo")
def _():
	mon = {"KHAN": {"disabled": 0, "is_sales_item": 1}}
	la("đúng", [q.loi_khai(_km(**k), mon) for k in ({}, {"cach": "Mua X tang Y"}, {"dk": (), "hd_toi_thieu": 5}, {"dk": (), "so_lan_toi_da": 5})], [""] * 4)
	dung("cách thức", "chỉ dùng cho" in q.loi_khai(_km("Giam gia mon"), mon))
	dung("mã", "Không cần mã" in q.loi_khai(_km(cach_ma="Ma co dinh"), mon) and "OTP" in q.loi_khai(_km(can_otp=1), mon))
	dung("món tặng", all("ngưng dùng" in q.loi_khai(_km(), m) for m in ({}, {"KHAN": {"disabled": 1, "is_sales_item": 1}}, {"KHAN": {"disabled": 0, "is_sales_item": 0}})))
	dung("mọi đơn", "Mọi đơn" in q.loi_khai(_km(dk=()), mon))


@ca("v1161 phần quà hỏng thì đơn của khách vẫn đi nguyên vẹn, có ghi lỗi; riêng kho dữ liệu bỏ cả giao dịch thì báo để bấm lại")
def _():
	ghi, lui = [], []

	class Ket(Exception):
		pass

	def hong(*a):
		raise RuntimeError("hỏng")

	def ket(*a):
		raise Ket()

	co = {}
	gia = types.SimpleNamespace(flags=co, QueryDeadlockError=Ket, get_traceback=lambda: "x", log_error=lambda **k: ghi.append(k["title"]),
		db=types.SimpleNamespace(savepoint=lambda t: None, rollback=lambda save_point=None: lui.append(save_point)))
	o = _don(("HOP", 1))
	with patch.object(C, "frappe", gia):
		with patch.object(q, "ap", hong):
			dung("đơn y nguyên", C._dat_qua(o, None)[0] is o)
			co["vgb_qua_phai_dat"] = True
			nem("bản vá chuyển đơn cũ thì phải biết lỗi", lambda: C._dat_qua(o, None), RuntimeError)
			co.clear()
		la("lùi đúng điểm lưu, có ghi lỗi", (lui, len(ghi)), (["vgb_dat_qua"] * 2, 1))
		with patch.object(q, "ap", ket):
			nem("kẹt khoá", lambda: C._dat_qua(o, None), Ket)
	gia2 = types.SimpleNamespace(log_error=lambda **k: ghi.append(k["title"]), get_traceback=lambda: "x", db=types.SimpleNamespace(get_value=hong))
	with patch.object(q, "frappe", gia2), patch.object(q, "ten_qua_het", hong):
		la("thẻ Tạo đơn chỉ thiếu dòng quà", (q.cho_the({"mon": []}, "VGB2612E0001"), q.khoi_cho_web([{"a": 1}]), len(ghi)), ([], [{"a": 1}], 3))


@ca("v1161 quầy và đơn đặt cùng luật: chương trình Tặng món có món điều kiện cũng chỉ tặng một phần mỗi hoá đơn, Mua X tặng Y vẫn theo bộ")
def _():
	gio = [{"item_code": "HOP", "qty": 4, "rate": 500000, "tien": 2000000, "nhom": ""}]
	with patch.object(K, "_gia_ban", lambda ma: 60000), patch.object(K, "_ten_mon", lambda ma: ma):
		tang = lambda km: [(m["item_code"], m["qty"]) for m in K._tinh_mot(km, gio, 2000000)["them_mon"]]  # noqa: E731
		la("tặng món", tang(_km()), [("KHAN", 1)])
		la("mua 2 tặng 1", tang(_km("Mua X tang Y", (("HOP", 2),))), [("KHAN", 2)])


@ca("v1161 web: chương trình tặng món bật Máy tự thêm thì dùng được khi đặt web, không bật thì chỉ tại cửa hàng; không lẫn vào phần tính giảm tiền")
def _():
	km = {"name": "KM1", "cach_thuc": "Tang mon", "kenh": "", "doi_tuong": "Moi khach", "cach_ma": "Khong can ma"}
	la("lý do", (bool(K.ly_do_khong_web(km)), K.ly_do_khong_web(dict(km, tu_them=1)), bool(K.ly_do_khong_web(dict(km, tu_them=1, kenh="Pancake")))), (True, "", True))
	la("câu trên thẻ ưu đãi", K.mo_ta_muc_giam(km), "Tặng món kèm đơn")
	with patch.object(K, "_ds_web_tho", lambda *a: [dict(km, tu_them=1), dict(km, name="KM2", cach_thuc="Giam tong hoa don")]):
		la("phần giảm tiền", [x["name"] for x in K._tu_ap_web()], ["KM2"])


@ca("v1161 web hết quà: bỏ đúng câu nhắc quà, khối khác nguyên vẹn; khối chỉ nói về quà thì ẩn; không sửa bản gốc")
def _():
	bn = {"id": "a", "loai": "thong_bao", "nhan": "Tết", "tieu_de": "Hộp Thử", "noi_dung": "Tặng khăn bandana cho 150 đơn đặt hàng đầu tiên trước 30/12/2026", "lien_ket": "#/x"}
	khac = {"id": "b", "tieu_de": "Khối khác", "noi_dung": "Câu một. Câu hai."}
	la("còn quà giữ nguyên", q.bo_qua_het([bn, khac], []), [bn, khac])
	la("chỉ mất câu quà", q.bo_qua_het([bn, khac], ["khăn bandana"]), [dict(bn, noi_dung=""), khac])
	dung("không sửa bản gốc", "bandana" in bn["noi_dung"])
	la("câu khác trong đoạn còn", q.bo_cau("Nhận từ 05/01. Tặng Khăn Bandana hôm nay! Số lượng có hạn.\nDòng hai", "khăn bandana"), "Nhận từ 05/01. Số lượng có hạn.\nDòng hai")
	la("tiêu đề chỉ là quà", q.bo_qua_het([dict(bn, tieu_de="Tặng khăn bandana")], ["khăn bandana"]), [])


@ca("v1161 bản vá: chỉ gỡ đúng dòng Tặng khăn máy đã viết, chữ Sales gõ giữ nguyên")
def _():
	from vagabond.patches import v1161_qua_tang_chung as V

	d = "Tặng khăn bandana"
	la("gỡ", [V._go_dong(x, d) for x in ("Giao cổng sau\n" + d, d, "a\n\nb", None, "Tặng khăn bandana màu xanh")], ["Giao cổng sau", "", "a\n\nb", "", "Tặng khăn bandana màu xanh"])


@ca("v1043 đổi tên thẻ: link cũ /in-season/eau-de-mui vẫn mở đúng hộp ở trang in sẵn và trang Google; link mơ hồ thì không đoán")
def _():
	moi = w.duong_dan_nhom('Hộp bánh dứa Tết 2027 "Eau de Mùi"')
	la("khoá mới", moi, "hop-banh-dua-tet-2027-eau-de-mui")
	la("link cũ", w.khoa_con_dung([moi, "banh-khac"], "eau-de-mui"), moi)
	la("đúng khoá", w.khoa_con_dung([moi], moi), moi)
	la("mơ hồ, một chữ, không trọn chữ, rỗng", [w.khoa_con_dung(ds, d) for ds, d in (([moi, "tui-eau-de-mui"], "eau-de-mui"), ([moi], "mui"), ([moi], "au-de-mui"), ([moi], ""))], ["", "", "", ""])
	ds = [{"ma": "H1", "gia": 5, "khoa_nhom": moi, "nguon": gm.NGUON_MUA, "ten": "H", "con": gm.CON}, {"ma": "H2", "gia": 9, "khoa_nhom": "", "nguon": gm.NGUON_MUA, "ten": "K", "con": gm.CON}]
	la("trang Google", ((gm.tim_theo_duong(ds, "eau-de-mui") or {}).get("ma"), gm.tim_theo_duong(ds, "khong-co")), ("H1", None))
	d = {"co": 1, "ten_mua": "Tết", "luat": {}, "mon": [], "nhom": [{"khoa": moi, "ten": "Hộp Thử", "sizes": [{"ma": "H1", "gia": 5, "con": 3, "het": 0}]}]}
	dung("trang in sẵn", "Hộp Thử" in isw.html_mua_chi_tiet(d, {"nhan": {}}, "eau-de-mui"))
	la("trang in sẵn, link lạ", isw.html_mua_chi_tiet(d, {"nhan": {}}, "khong-co"), "")


@ca("v1161 phiếu Khuyến mãi: nút Máy tự thêm chỉ có ở Tặng món, Mua X tặng Y, bật thì có ô chữ trên web (chạy bằng node)")
def _():
	import os
	import subprocess

	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "km_tu_them_1161.js")], capture_output=True, text=True, timeout=60)
	dung(r.stdout + r.stderr, r.returncode == 0)


@ca("v1161 xét đơn: đơn huỷ không có quà, đơn đã giao không thêm quà mới, đơn đang giữ lượt giữ quà dù chương trình hết hạn, hoá đơn trả hàng không nối lượt")
def _():
	giu, sql = {}, []
	db = types.SimpleNamespace(exists=lambda *a: True, get_value=lambda *a, **k: None, sql=lambda *a, **k: sql.append(a) or [])
	gia = types.SimpleNamespace(flags=types.SimpleNamespace(), get_all=lambda *a, **k: ["KM1"], db=db)
	with patch.object(q, "frappe", gia), patch.object(q, "_dang_giu", lambda *a: dict(giu)), patch.object(K, "_doc_ctkm", lambda m: _km()), \
			patch.object(q, "_hop_le", lambda *a: True):
		dem = lambda tt: [x["luot"] for x in q.xet(dict(_don(("HOP", 1)), status=tt), None, "D1")]  # noqa: E731
		la("đơn mới, đã giao, đã huỷ", [dem(1), dem(3), dem(6)], [[""], [], []])
		with patch.object(q, "_hop_le", lambda *a: False):
			la("đơn mới, chương trình hết lượt", dem(1), [])
		giu["KM1"] = "L1"
		with patch.object(q, "_hop_le", lambda *a: False):
			la("đang giữ, chương trình hết hạn", [dem(1), dem(3), dem(6)], [["L1"], ["L1"], []])
		la("đơn ERP đã có dòng quà, không thêm lần hai", q.dong_hoa_don({"id": "VGB2612E0001", "so_don_erp": 1, "items": _don(("HOP", 1))["items"]}), [])
		del sql[:]
		q.khi_ghi_so_hoa_don({"name": "HD1", "is_return": 1, "custom_pancake_id": "D1"})
		la("trả hàng", sql, [])


@ca("v1161 bản vá dùng lại chương trình đã khai trên màn Khuyến mãi, không lập chương trình thứ hai")
def _():
	from vagabond.patches import v1161_qua_tang_chung as V

	o = types.SimpleNamespace
	luu = []
	d = o(bat=1, dong_mon=[o(vai_tro="Dieu kien", item_code="HOP"), o(vai_tro="Uu dai", item_code="KHAN")], ten_qua_web="", tu_them=0, so_lan_toi_da=7)
	d.save = lambda **k: luu.append(k) or d
	gia = o(get_all=lambda *a, **k: ["KM1"], get_doc=lambda dt, ma=None: d if ma else nem_loi())

	def nem_loi():
		raise AssertionError("lập chương trình thứ hai")

	with patch.object(V, "frappe", gia):
		r = V._chuong_trinh(o(qua_ma_hang="HOP", qua_ten="khăn bandana"), "KHAN")
	la("dùng lại, giữ số lượt", (r is d, d.tu_them, d.ten_qua_web, d.so_lan_toi_da, len(luu)), (True, 1, "khăn bandana", 7, 1))
	d.bat = 0
	with patch.object(V, "frappe", gia):
		r = V._chuong_trinh(o(qua_ma_hang="HOP", qua_ten="khăn bandana"), "KHAN")
	la("chạy lại sau khi người vận hành đã tắt: vẫn dùng nó, không bật lại", (r is d, d.bat, len(luu)), (True, 0, 1))


@ca("v1161 Sales lỡ thêm tay món đang được tặng: máy đổi sang quà 0 đ một lần, không vừa tính tiền vừa tặng; thêm lần nữa là khách mua; đơn không còn đủ điều kiện thì giữ nguyên")
def _():
	khan = {"ma": "KHAN", "ten": "Khăn", "sl": 1, "da_giu": 0, "mua": 0}
	mon = lambda *a: [{"ma": m, "sl": n, "gia": g, "ten": m} for m, n, g in a]  # noqa: E731
	xem = lambda ds, m, da=(): [(x["ma"], x["sl"]) for x in q.doi_mon_tay({"mon": m}, ds, da)[0]]  # noqa: E731
	hop = ("HOP", 1, 500000)
	la("một khăn", xem([khan], mon(hop, ("KHAN", 1, 60000))), [("HOP", 1)])
	la("ba khăn: tặng một, bán hai", xem([khan], mon(hop, ("KHAN", 3, 60000))), [("HOP", 1), ("KHAN", 2)])
	la("đã đổi rồi, đơn đã giữ lượt, món vừa mua vừa tặng, không được tặng", [xem(d, mon(hop, ("KHAN", 1, 60000)), da) for d, da in
		(([khan], ["KHAN"]), ([dict(khan, da_giu=1)], ()), ([dict(khan, mua=1)], ()), ([], ()))], [[("HOP", 1), ("KHAN", 1)]] * 4)
	# Đơn từ 550.000 mới được tặng: bỏ khăn 60.000 thì hết đủ tiền, giữ khăn tính tiền.
	du = lambda p, don=None: [khan] if sum(x["sl"] * x["gia"] for x in p["mon"]) >= muc else []  # noqa: E731
	ra = []
	for muc in (550000, 500000):
		p = {"mon": mon(hop, ("KHAN", 1, 60000))}
		with patch.object(q, "cho_the", du):
			ds, doi, _l = q.thay_mon_tay(p)
			ds2, doi2, _l = q.thay_mon_tay(p)
		ra.append(([x["ma"] for x in p["mon"]], len(ds), len(doi), len(doi2), p.get("qua_da")))
	la("theo mức tiền", ra, [(["HOP", "KHAN"], 1, 0, 0, None), (["HOP"], 1, 1, 0, ["KHAN"])])


@ca("v1161 món Sales chọn đã đổi sang quà mà đơn không còn được tặng: món trở lại phần tính tiền đúng số, không mất, không nhân đôi")
def _():
	khan = {"ma": "KHAN", "ten": "Khăn", "sl": 1, "da_giu": 0, "mua": 0}
	p = {"mon": [{"ma": "HOP", "sl": 1, "gia": 500000}, {"ma": "KHAN", "sl": 3, "gia": 60000}]}
	con = [khan]
	xem = lambda: ([(x["ma"], x["sl"]) for x in p["mon"]], p["qua_da"], p["qua_tay"])  # noqa: E731
	with patch.object(q, "cho_the", lambda p, don=None: list(con)):
		q.thay_mon_tay(p)
		la("đổi một khăn", xem(), ([("HOP", 1), ("KHAN", 2)], ["KHAN"], [{"ma": "KHAN", "sl": 1}]))
		la("còn quà thì không đụng", (q.thay_mon_tay(p)[1:], xem()), (([], []), ([("HOP", 1), ("KHAN", 2)], ["KHAN"], [{"ma": "KHAN", "sl": 1}])))
		con.clear()
		la("hết lượt", (q.thay_mon_tay(p)[2], xem()), ([{"ma": "KHAN", "sl": 1}], ([("HOP", 1), ("KHAN", 3)], [], [])))
		la("tính lại không cộng thêm", (q.thay_mon_tay(p)[2], xem()[0]), ([], [("HOP", 1), ("KHAN", 3)]))
	la("thiếu một phần", q.thieu_qua([{"ma": "KHAN", "sl": 3}, {"ma": "TUI", "sl": 1}], {"KHAN": 2, "TUI": 1}), [{"ma": "KHAN", "sl": 1}])
	la("đếm quà trong đơn, khăn khách mua không tính", q.qua_trong_don(S.dat_qua(_don(("HOP", 1), ("KHAN", 2)), [("KHAN", 1, "KM1")], SP)["items"]), {"KHAN": 1})
	from vagabond import hop_thu_thuan as t

	la("nháp giữ số đã đổi, bỏ rác", t.chuan_nhap({"qua_tay": [{"ma": "KHAN", "sl": "2"}, {"ma": "", "sl": 1}, {"ma": "X", "sl": 0}, "rác"]}, set(), set())[0]["qua_tay"], [{"ma": "KHAN", "sl": 2}])


@ca("v1161 hai chương trình cộng dồn cùng tặng một món: Sales thêm tay hai cái thì cả hai thành quà; hết một chương trình thì đúng một cái trở lại (Codex #1160)")
def _():
	khan = {"ma": "KHAN", "ten": "Khăn", "sl": 1, "da_giu": 0, "mua": 0}
	con, ra = [khan, dict(khan)], []
	with patch.object(q, "cho_the", lambda p, don=None: list(con)):
		for n in (1, 2, 3):
			p = {"mon": [{"ma": "HOP", "sl": 1, "gia": 500000}, {"ma": "KHAN", "sl": n, "gia": 60000}]}
			q.thay_mon_tay(p)
			ra.append(([(x["ma"], x["sl"]) for x in p["mon"]], p["qua_tay"]))
		la("một, hai, ba khăn", ra, [([("HOP", 1)], [{"ma": "KHAN", "sl": 1}]), ([("HOP", 1)], [{"ma": "KHAN", "sl": 2}]),
			([("HOP", 1), ("KHAN", 1)], [{"ma": "KHAN", "sl": 2}])])
		con.pop()
		la("hết một chương trình", (q.thay_mon_tay(p)[2], [(x["ma"], x["sl"]) for x in p["mon"]], p["qua_tay"]),
			([{"ma": "KHAN", "sl": 1}], [("HOP", 1), ("KHAN", 2)], [{"ma": "KHAN", "sl": 1}]))


@ca("v1161 khách sỉ có giá theo bậc: đổi một món sang quà thì phần còn lại tính đúng bậc của số còn lại, lúc xem thẻ và lúc lên đơn cùng một phép (Codex #1160)")
def _():
	import inspect
	from vagabond import hop_thu_don as D

	khan, con = {"ma": "KHAN", "ten": "Khăn", "sl": 1, "da_giu": 0, "mua": 0}, []
	bac = lambda p, k: {x["ma"]: 40000 if x["sl"] >= 3 else 50000 for x in p["mon"] if x["ma"] == "KHAN"} if k == "SI" else {}  # noqa: E731
	gia = lambda ds: {m: {"ten": m, "gia": 60000, "anh": ""} for m in ds}  # noqa: E731
	xem = lambda p: [(x["sl"], x["gia"]) for x in p["mon"] if x["ma"] == "KHAN"]  # noqa: E731
	ra = []
	with patch.object(D, "_gia_si", bac), patch.object(D, "_gia_mon", gia), patch.object(q, "cho_the", lambda p, don=None: list(con)):
		for k in ("SI", None):
			con[:] = [khan]
			p = D._them_gia({"mon": [{"ma": "HOP", "sl": 1}, {"ma": "KHAN", "sl": 3}]}, k)
			truoc = xem(p)
			D._doi_qua(p, k)
			doi = xem(p)
			con.clear()
			D._doi_qua(p, k)
			ra.append((truoc, doi, xem(p)))
	la("bậc giá", ra, [([(3, 40000)], [(2, 50000)], [(3, 40000)]), ([(3, 60000)], [(2, 60000)], [(3, 60000)])])
	# Đơn từ 600.000: hộp 500.000, ba khăn bậc 40.000; bớt một khăn thì hai khăn lên bậc 50.000, vẫn đủ 600.000 nên vẫn đổi.
	# Mức 610.000 thì ba khăn đủ (620.000) mà hai khăn không đủ: giữ nguyên ba khăn tính tiền, giá bậc cũ.
	ra = []
	for muc in (600000, 610000):
		du = lambda p, don=None: [khan] if sum(x["sl"] * x["gia"] for x in p["mon"]) >= muc else []  # noqa: E731
		hop_gia = lambda ds: {m: {"ten": m, "gia": 500000 if m == "HOP" else 60000, "anh": ""} for m in ds}  # noqa: E731
		with patch.object(D, "_gia_si", bac), patch.object(D, "_gia_mon", hop_gia), patch.object(q, "cho_the", du):
			p = D._them_gia({"mon": [{"ma": "HOP", "sl": 1}, {"ma": "KHAN", "sl": 3}]}, "SI")
			ds, doi, _l = D._doi_qua(p, "SI")
			dau = (xem(p), len(ds), len(doi))
			# Bỏ hộp: hết điều kiện, khăn trở lại phần tính tiền và về bậc ba cái.
			p["mon"] = [x for x in p["mon"] if x["ma"] != "HOP"]
			ds, _d, lai = D._doi_qua(p, "SI")
			ra.append((dau, (xem(p), len(ds), len(lai))))
	la("mức tiền xét trên giá mới", ra, [(([(2, 50000)], 1, 1), ([(3, 40000)], 0, 1)), (([(3, 40000)], 1, 0), ([(3, 40000)], 0, 0))])
	la("không chỗ nào đổi mà quên đọc lại giá", [("thay_mon_tay" in inspect.getsource(h), "_doi_qua(" in inspect.getsource(h)) for h in (D.xem_tong, D.len_don)], [(False, True)] * 2)


@ca("v1161 đơn đã ghi sổ hoá đơn: phần quà của đơn không đổi nữa dù đang giữ lượt; đơn huỷ vẫn trả lượt")
def _():
	da_xet = []
	o = _don(("HOP", 1))
	with patch.object(q, "da_ghi_so", lambda don: True), patch.object(q, "xet", lambda *a, **k: da_xet.append(1) or []), patch.object(q, "_dang_giu", lambda *a: {}):
		la("giữ nguyên", (q.ap(dict(o, status=1), None, "D1")[1], len(da_xet)), ([], 0))
		q.ap(dict(o, status=6), None, "D1")
		la("huỷ thì xét", len(da_xet), 1)


@ca("v1161 ghi lượt nhận cả chứng từ chương trình (bản vá) lẫn chương trình đã đọc")
def _():
	class ChungTu:
		"""Như Document của Frappe: có .get, không đọc được bằng ngoặc vuông."""
		def get(self, o):
			return {"name": "KM1", "ten": "Tặng khăn"}[o]

	ghi, sql = [], []
	dong = types.SimpleNamespace(name="L1", insert=lambda **k: dong)
	gia = types.SimpleNamespace(session=types.SimpleNamespace(user="u"), get_doc=lambda d: ghi.append((d["ctkm"], d["ten_ctkm"])) or dong,
		db=types.SimpleNamespace(sql=lambda c, v: sql.append(v)))
	with patch.object(q, "frappe", gia), patch.object(q, "getdate", lambda x: x):
		la("lượt", [q.ghi_luot(k, "D1", "Website", "", "", 1, luc="2026-12-28") for k in (ChungTu(), {"name": "KM1", "ten": "Tặng khăn"})], ["L1", "L1"])
	la("đúng chương trình, đếm đúng chỗ", (ghi, sql), ([("KM1", "Tặng khăn")] * 2, [("KM1",)] * 2))
