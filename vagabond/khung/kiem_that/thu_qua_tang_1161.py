"""v1161 bench: quà tặng kèm đơn đặt là một chương trình ở màn Khuyến mãi, chạy trên ERPNext thật (anh Việt 28/12/2026).

Đi đúng đường thật: lưu chương trình bằng hàm của màn Khuyến mãi, lập và sửa đơn qua cua_don, sổ lượt, hoá đơn ghi sổ, bản vá
chuyển quà cho đơn đầu tiên của mùa sang chương trình. Dữ liệu GIẢ, cách ly (H8 loại 15): cờ vgb_chi_ctkm chỉ cho máy xét
đúng chương trình của ca, chương trình và mùa thật được chứng minh giữ nguyên bằng số đếm và mốc sửa cuối."""
import json
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_days, today

from vagabond import cua_don as C
from vagabond import hop_thu_don as D
from vagabond import khuyen_mai as K
from vagabond import mua_vu as mv
from vagabond import qua_tang_don as q
from vagabond.khung.kiem_that import thu_so_don_erp_965 as T
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_mua_vu_web_693 import _mon
from vagabond.patches import v1043_hop_tet_eau_de_mui as V

TEN = "Mua Kiem Thu Qua 1161"


def _that():
	r = frappe.db.sql("select count(*), max(modified) from `tabVagabond Mua Vu` where name != %s", (TEN,))[0]
	k = frappe.db.sql("select count(*), sum(da_dung), sum(ifnull(tu_them, 0)) from `tabVagabond CTKM` where ten not like %s", ("%kiểm 1161%",))[0]
	return int(r[0]), str(r[1] or ""), tuple(int(x or 0) for x in k)


def _mua(ma, **them):
	return frappe.get_doc(dict({"doctype": mv.DT, "ten_mua": TEN, "tinh_trang": "Dang ban", "tu_ngay": "2036-01-01", "den_ngay": "2036-01-31",
		"dong": [{"ma_hang": ma, "ten_banh": "Hộp Thử 1161", "sx_dau_mua": 50, "nhom_web": V.TEN_CU}]}, **them))


@contextmanager
def _canh():
	"""Sổ đơn ERP bật, chỉ xét chương trình của ca."""
	cu = getattr(frappe.flags, "vgb_chi_ctkm", None)
	frappe.flags.vgb_chi_ctkm = []
	try:
		with T._canh():
			yield
	finally:
		frappe.flags.vgb_chi_ctkm = cu


def _ct(dk, ud, **k):
	"""Lưu như nút Lưu chương trình ở màn Khuyến mãi."""
	du = dict({"ten": "Chương trình kiểm 1161", "cach_thuc": "Tang mon", "kieu_giam": "Phan tram", "pham_vi": "Ca hoa don", "doi_tuong": "Moi khach", "cach_ma": "Khong can ma",
		"cong_don": 1, "uu_tien": 10, "bat": 1, "tu_them": 1, "dong_mon": [{"vai_tro": "Dieu kien", "item_code": m, "so_luong": n} for m, n in dk]
			+ [{"vai_tro": "Uu dai", "item_code": m, "so_luong": n} for m, n in ud]}, **k)
	ma = K.luu_ctkm(json.dumps(du))["ma"]
	frappe.flags.vgb_chi_ctkm = list(frappe.flags.vgb_chi_ctkm) + [ma]
	return ma


def _dat(*mon, **k):
	return C.tao(dict({"bill_full_name": "Khách Thử", "bill_phone_number": "0900001161", "estimate_delivery_date": T.NGAY + "T03:00:00", "received_at_shop": True,
		"items": [{"variation_id": m, "quantity": n} for m, n in mon]}, **k), trang_thai=1)


def _hang(o):
	return [(x["variation_id"], x["quantity"]) for x in o["items"]]


def _luot(km):
	return {r.don: r.da_tra for r in frappe.get_all(q.LUOT, filters={"ctkm": km}, fields=["don", "da_tra"])}


@ca("v1161 bench: đơn đủ điều kiện có quà 0 đ ngay lúc lưu, đúng số lượt; huỷ hay bỏ hộp thì trả lượt cho đơn sau; mở lại lúc hết lượt thì không có quà")
def _():
	that = _that()
	hop, khan, banh = _mon("BASS-KIEM-1161-H", "Hộp Thử 1161", 100000), _mon("BPKG-KIEM-1161-K", "Khăn Thử 1161", 60000), _mon("BASS-KIEM-1161-B", "Bánh Thử 1161", 50000)
	with _canh():
		km = _ct([(hop, 1)], [(khan, 1)], so_lan_toi_da=2, den_ngay=today())
		the = lambda mon, don=None: [(x["ma"], x["sl"], x["con"], x["da_giu"]) for x in q.cho_the({"sdt": "0900001161", "mon": mon}, don)]  # noqa: E731
		la("thẻ Tạo đơn trước khi lưu", (the([{"ma": hop, "sl": 3, "gia": 100000}]), the([{"ma": banh, "sl": 1, "gia": 50000}])), ([(khan, 1, 2, 0)], []))
		p = {"sdt": "0900001161", "mon": [{"ma": hop, "ten": "H", "sl": 1, "gia": 100000}, {"ma": khan, "ten": "K", "sl": 2, "gia": 60000}]}
		la("Sales lỡ thêm hai khăn: một là quà, một tính tiền; tính lại không đổi nữa", ([[x["sl"] for x in q.thay_mon_tay(p)[1]] for _i in (1, 2)],
			[(x["ma"], x["sl"]) for x in p["mon"]], p["qua_da"]), ([[1], []], [(hop, 1), (khan, 1)], [khan]))
		a = _dat((hop, 3), (banh, 1))
		la("đơn A: một khăn dù mua ba hộp", (_hang(a), a["total_price_after_sub_discount"]), ([(hop, 3), (banh, 1), (khan, 1)], 350000))
		la("đơn không có hộp", _hang(_dat((banh, 1))), [(banh, 1)])
		b = _dat((hop, 1))
		c = _dat((hop, 1))
		la("đơn thứ ba hết lượt", (_hang(b), _hang(c)), ([(hop, 1), (khan, 1)], [(hop, 1)]))
		la("sổ lượt", (_luot(km), frappe.db.get_value(q.KM, km, "da_dung")), ({a["id"]: 0, b["id"]: 0}, 2))
		la("thẻ: đơn mới hết quà, đơn đang sửa vẫn thấy", (the([{"ma": hop, "sl": 1, "gia": 1}]), the([{"ma": hop, "sl": 1, "gia": 1}], a["id"])), ([], [(khan, 1, 0, 1)]))
		la("khách xem đơn thấy khăn", [(m["ten"], m["sl"]) for m in q.mon_theo_don([a["id"], "123"])[a["id"]]], [("Khăn Thử 1161", 1)])
		la("sửa số hộp, sửa lần nữa", [_hang(C.sua(a["id"], {"items": [{"variation_id": hop, "quantity": n}]})) for n in (5, 2)], [[(hop, 5), (khan, 1)], [(hop, 2), (khan, 1)]])
		la("ghi tiền không đụng quà", (_hang(C.sua(a["id"], {"cash": 100000})), len(_luot(km))), ([(hop, 2), (khan, 1)], 2))
		# A bỏ hộp: trả lượt, C đang chờ sửa đơn thì được.
		la("bỏ hộp thì bỏ khăn", _hang(C.sua(a["id"], {"items": [{"variation_id": banh, "quantity": 1}]})), [(banh, 1)])
		la("C được lượt vừa trả", _hang(C.sua(c["id"], {"items": [{"variation_id": hop, "quantity": 1}]})), [(hop, 1), (khan, 1)])
		C.sua(b["id"], {"status": 6})
		la("B huỷ thì trả lượt", (_luot(km), frappe.db.get_value(q.KM, km, "da_dung")), ({a["id"]: 1, b["id"]: 1, c["id"]: 0}, 1))
		d = _dat((hop, 1))
		la("D được, B mở lại thì hết lượt", (_hang(d), _hang(C.sua(b["id"], {"status": 1}))), ([(hop, 1), (khan, 1)], [(hop, 1)]))
		# Hết hạn hoặc tắt chương trình: đơn đã tặng giữ quà, đơn mới không có.
		frappe.db.set_value(q.KM, km, {"so_lan_toi_da": 0, "den_ngay": add_days(today(), -1)}, update_modified=False)
		la("hết hạn", (_hang(_dat((hop, 1))), _hang(C.sua(c["id"], {"items": [{"variation_id": hop, "quantity": 4}]}))), ([(hop, 1)], [(hop, 4), (khan, 1)]))
		frappe.db.set_value(q.KM, km, "den_ngay", None, update_modified=False)
		K.bat_tat_ctkm(km, 0)
		la("tắt", (_hang(_dat((hop, 1))), _hang(C.sua(c["id"], {"items": [{"variation_id": hop, "quantity": 1}]}))), ([(hop, 1)], [(hop, 1), (khan, 1)]))
		# Lỗi trong phần quà không chặn đơn.
		K.bat_tat_ctkm(km, 1)
		with patch.object(q, "ghi_luot", side_effect=RuntimeError("hỏng giả")):
			la("đơn khách vẫn vào", _hang(_dat((hop, 1))), [(hop, 1)])
		la("sổ lượt không dính dòng dở", {k: v for k, v in _luot(km).items() if not k}, {})
	la("chương trình, mùa thật giữ nguyên", _that(), that)


@ca("v1161 bench: Sales tự thêm khăn rồi suất cuối bị đơn khác lấy, hoặc phần quà hỏng lúc lập đơn: khăn trở lại dòng tính tiền trong nháp, chưa có đơn nào; bấm lại thì đơn đi, không mất món")
def _():
	hop, khan = _mon("BASS-KIEM-1161-H", "Hộp Thử 1161", 100000), _mon("BPKG-KIEM-1161-K", "Khăn Thử 1161", 60000)
	so_don = lambda: frappe.db.count(C.DT)  # noqa: E731
	with _canh():
		km = _ct([(hop, 1)], [(khan, 1)], so_lan_toi_da=2)
		the = T._p(hop, 1)
		nhap = lambda p: T._nhap(p)  # noqa: E731
		trong = lambda n: [(x["ma"], x["sl"]) for x in json.loads(frappe.db.get_value(D.DT, n, "du_lieu"))["mon"]]  # noqa: E731
		# Còn suất: khăn thành quà, đơn đi luôn.
		r = D.len_don(nhap(dict(the, mon=[{"ma": hop, "sl": 1}, {"ma": khan, "sl": 1}])))
		la("còn suất", _hang(C.doc(r["ma_don"])), [(hop, 1), (khan, 1)])
		# Thẻ đã đổi khăn sang quà, rồi đơn khác lấy suất cuối.
		x = D.xem_tong(json.dumps(dict(the, mon=[{"ma": hop, "sl": 1}, {"ma": khan, "sl": 1}])))
		la("thẻ đổi sang quà", ([(m["ma"], m["sl"]) for m in x["mon"]], x["qua_doi"][0]["ma"]), ([(hop, 1)], khan))
		da_doi = dict(the, mon=[{"ma": hop, "sl": 1}], qua_da=[khan], qua_tay=[{"ma": khan, "sl": 1}])
		n = nhap(da_doi)
		_dat((hop, 1))
		x = D.xem_tong(json.dumps(da_doi))
		la("thẻ xem lại: khăn trở về, có giá", ([(m["ma"], m["sl"], m["gia"]) for m in x["mon"]], [m["ma"] for m in x["qua_lai"]]), ([(hop, 1, 100000), (khan, 1, 60000)], [khan]))
		truoc = so_don()
		T.nem("hết suất thì dừng một lần", lambda: D.len_don(n))
		la("nháp có lại khăn, chưa có đơn", (trong(n), so_don()), ([(hop, 1), (khan, 1)], truoc))
		o = C.doc(D.len_don(n)["ma_don"])
		la("bấm lại: khăn tính tiền", [(x["variation_id"], bool(x.get("qua_cho"))) for x in o["items"]], [(hop, False), (khan, False)])
		# Còn suất lúc xem mà giữ lượt hỏng lúc lập đơn.
		frappe.db.set_value(q.KM, km, "so_lan_toi_da", 9, update_modified=False)
		n, truoc, luot = nhap(da_doi), so_don(), len(_luot(km))
		with patch.object(q, "ghi_luot", side_effect=RuntimeError("hỏng giả")):
			T.nem("giữ lượt hỏng thì dừng một lần", lambda: D.len_don(n))
			la("nháp có lại khăn, chưa có đơn, không mất lượt", (trong(n), so_don(), len(_luot(km))), ([(hop, 1), (khan, 1)], truoc, luot))
			la("bấm lại lúc quà vẫn hỏng: đơn vẫn đi", _hang(C.doc(D.len_don(n)["ma_don"])), [(hop, 1), (khan, 1)])
			r = D.len_don(nhap(dict(the, mon=[{"ma": hop, "sl": 1}])))
			dung("đơn không thêm tay: vẫn đi, nói rõ không có quà", "vừa hết lượt nên đơn này không có" in r["loi_nhan"])


@ca("v1161 bench: Sales sửa đơn đang có quà bằng thẻ Sửa đơn (số lượng, địa chỉ, ngày nhận, mua thêm khăn, bỏ hộp) đều lưu được, đơn lên từ thẻ và đơn web")
def _():
	hop, khan, banh = _mon("BASS-KIEM-1161-H", "Hộp Thử 1161", 100000), _mon("BPKG-KIEM-1161-K", "Khăn Thử 1161", 60000), _mon("BASS-KIEM-1161-B", "Bánh Thử 1161", 50000)

	def dong(ma):
		"""Gộp theo món: sổ đơn tách dòng để chia phần giảm 10.000 đ của thẻ cho đúng một cái."""
		ra = {}
		for x in C.doc(ma)["items"]:
			k = (x["variation_id"], bool(x.get("qua_cho")))
			ra[k] = ra.get(k, 0) + x["quantity"]
		return [(m, n, g) for (m, g), n in ra.items()]

	def sua(ma, **k):
		m = T.SD.mo_sua_don(ma)
		p = dict(m["p"], **k)
		x = T.SD.xem_sua(ma, json.dumps(p))
		r = T._sua(ma, p, m["sua"]["phien_ban"])
		la("xem trước và lưu cùng tổng với sổ đơn", (x["loi"], x["tong_moi"], r["tong"]), ([], r["tong"], C.doc(ma)["total_price_after_sub_discount"]))
		return dong(ma)

	with _canh():
		km = _ct([(hop, 1)], [(khan, 1)], so_lan_toi_da=9)
		ma = D.len_don(T._nhap(T._p(hop, 1)))["ma_don"]
		la("lúc lên", dong(ma), [(hop, 1, False), (khan, 1, True)])
		la("đổi số, địa chỉ", sua(ma, mon=[{"ma": hop, "sl": 3}], dia_chi="2 Đường Mới, Phường Mẫu"), [(hop, 3, False), (khan, 1, True)])
		la("dời ngày", sua(ma, ngay=str(add_days(T.NGAY, 1))), [(hop, 3, False), (khan, 1, True)])
		la("mua thêm khăn", sua(ma, mon=[{"ma": hop, "sl": 3}, {"ma": khan, "sl": 2}]), [(hop, 3, False), (khan, 2, False), (khan, 1, True)])
		la("bỏ hộp", (sua(ma, mon=[{"ma": banh, "sl": 1}]), _luot(km)), ([(banh, 1, False)], {ma: 1}))
		la("thêm lại hộp", sua(ma, mon=[{"ma": hop, "sl": 1}]), [(hop, 1, False), (khan, 1, True)])
		w = _dat((hop, 1), tu_web=1, received_at_shop=False, shipping_address={"full_name": "Khách Thử", "phone_number": "0900001161", "address": "1 Đường Giả, Phường Mẫu"})["id"]
		m = T.SD.mo_sua_don(w)
		p = dict(m["p"], dia_chi="2 Đường Mới, Phường Mẫu", mon=[dict(x, sl=2) if x["ma"] == hop else x for x in m["p"]["mon"]])
		T._sua(w, p, m["sua"]["phien_ban"])
		la("đơn web", (dong(w), C.doc(w)["total_price_after_sub_discount"]), ([(hop, 2, False), (khan, 1, True)], 200000))


@ca("v1161 bench: Mua X tặng Y theo bộ, đơn từ mức tiền, mỗi số điện thoại một lần, kênh Website, không cộng dồn, món tặng ngưng dùng; khai sai thì màn báo")
def _():
	that = _that()
	hop, khan, tui = _mon("BASS-KIEM-1161-H", "Hộp Thử 1161", 100000), _mon("BPKG-KIEM-1161-K", "Khăn Thử 1161", 60000), _mon("BPKG-KIEM-1161-T", "Túi Thử 1161", 9000)
	with _canh():
		bo = _ct([(hop, 2)], [(khan, 1)], cach_thuc="Mua X tang Y")
		o = _dat((hop, 5))
		la("mua 2 tặng 1", _hang(o), [(hop, 5), (khan, 2)])
		la("thêm hộp thì thêm quà, vẫn một lượt", (_hang(C.sua(o["id"], {"items": [{"variation_id": hop, "quantity": 6}]})), len(_luot(bo)),
			frappe.db.get_value(q.LUOT, {"don": o["id"]}, "tien_giam")), ([(hop, 6), (khan, 3)], 1, 180000))
		K.bat_tat_ctkm(bo, 0)
		_ct([], [(tui, 1)], hd_toi_thieu=300000, lan_moi_khach=1, ten="Túi kiểm 1161")
		la("đơn từ 300.000", [_hang(_dat((hop, n), bill_phone_number=s)) for n, s in ((2, "0900001162"), (3, "0900001162"), (3, "0900001162"), (3, "+84900001163"))],
			[[(hop, 2)], [(hop, 3), (tui, 1)], [(hop, 3)], [(hop, 3), (tui, 1)]])
		web = _ct([(hop, 1)], [(khan, 1)], kenh="Website", uu_tien=1, cong_don=0, ten="Web kiểm 1161")
		la("chỉ đơn web", (_hang(_dat((hop, 1))), _hang(_dat((hop, 1), tu_web=1))), ([(hop, 1)], [(hop, 1), (khan, 1)]))
		la("không cộng dồn: chương trình ưu tiên được, chương trình sau thôi", _hang(_dat((hop, 4), tu_web=1, bill_phone_number="0900001164")), [(hop, 4), (khan, 1)])
		frappe.db.set_value("Item", khan, "disabled", 1, update_modified=False)
		la("món tặng ngưng dùng: đơn vẫn đi, không có quà", _hang(_dat((hop, 1), tu_web=1)), [(hop, 1)])
		dung("tắt được chương trình có món đã ngưng", K.bat_tat_ctkm(web, 0)["bat"] == 0)
		for ten, k in (("mã", {"cach_ma": "Ma co dinh", "ma_co_dinh": "KT1161"}), ("món ngưng", {}), ("cách thức", {"cach_thuc": "Giam gia mon", "gia_tri": 5})):
			loi = ""
			try:
				_ct([(hop, 1)], [(khan, 1)], **k)
			except frappe.ValidationError as e:
				loi = str(e)
			dung("báo khi khai sai %s: %s" % (ten, loi[:60]), bool(loi))
	la("chương trình, mùa thật giữ nguyên", _that(), that)


@ca("v1161 bench: dòng hoá đơn của đơn ERP và đơn Pancake cũ có đúng món quà 0 đ; đơn cũ huỷ thì trả lượt; ghi sổ thì lượt nối với hoá đơn; web và màn mùa đọc đúng")
def _():
	from vagabond import ban_hang as B

	hop, khan = _mon("BASS-KIEM-1161-H", "Hộp Thử 1161", 100000), _mon("BPKG-KIEM-1161-K", "Khăn Thử 1161", 60000)
	with _canh():
		km = _ct([(hop, 1)], [(khan, 1)], so_lan_toi_da=3, ten_qua_web="khăn thử 1161")
		o = _dat((hop, 2))
		rows, thieu = B._dong_hang(o)
		la("đơn ERP", ([(r["item_code"], r["qty"], r["rate"], r.get("is_free_item") or 0) for r in rows], thieu), ([(hop, 2, 100000, 0), (khan, 1, 0, 1)], []))
		cu = {"id": "KIEM1161", "status": 1, "items": [{"quantity": 1, "variation_info": {"display_id": hop, "retail_price": 100000}}]}
		la("đơn Pancake không giữ lượt", [r["item_code"] for r in B._dong_hang(cu)[0]], [hop])
		q.ghi_luot(K._doc_ctkm(km), "KIEM1161", "Pancake", "", "", 60000)
		la("đơn Pancake giữ lượt", [(r["item_code"], r["rate"]) for r in B._dong_hang(cu)[0]], [(hop, 100000), (khan, 0)])
		la("màn Kiểm bánh theo mùa", [(x["da"], x["so"], x["con"]) for x in q.tinh_trang([hop]) if x["ten"] == "Chương trình kiểm 1161"], [(2, 3, 1)])
		la("web còn quà", q.ten_qua_het([km]), [])
		la("đơn cũ còn hộp thì giữ, huỷ thì trả, chạy lại không trả hai lần", [q.soat_don_cu([x]) for x in (cu, dict(cu, status=6), dict(cu, status=6))], [0, 1, 0])
		la("sổ", (_luot(km), frappe.db.get_value(q.KM, km, "da_dung")), ({o["id"]: 0, "KIEM1161": 1}, 1))
		q.khi_ghi_so_hoa_don(frappe._dict(name="HD-KIEM-1161", custom_pancake_id=o["id"], custom_pancake_display_id=o["id"]))
		la("nối hoá đơn", {r.don: r.hoa_don or "" for r in frappe.get_all(q.LUOT, filters={"ctkm": km}, fields=["don", "hoa_don"])}, {o["id"]: "HD-KIEM-1161", "KIEM1161": ""})
		frappe.db.set_value(q.KM, km, "so_lan_toi_da", 1, update_modified=False)
		la("web hết quà", q.ten_qua_het([km]), ["khăn thử 1161"])


@ca("v1161 bench: bản vá chuyển quà của mùa thành chương trình, đơn ERP đang giữ suất đổi ghi chú sang món, đơn chưa kịp chia cũng được, đơn Pancake giữ lượt; chạy lại không đổi")
def _():
	from vagabond.patches import v1161_qua_tang_chung as V2

	that = _that()
	hop, khan = _mon("BASS-KIEM-1161-V", "Hộp Vá 1161", 100000), _mon("BPKG-KIEM-1161-K", "Khăn Thử 1161", 60000)
	_mua(hop).insert(ignore_permissions=True)
	frappe.db.set_value(mv.DT, TEN, {"qua_ten": "khăn kiểm 1161", "qua_ma_hang": hop, "qua_so_don": 4, "qua_truoc_ngay": add_days(today(), 1)}, update_modified=False)
	with _canh():
		a, b, huy = _dat((hop, 2), note="cổng trước\nTặng khăn kiểm 1161", note_print="Tặng khăn kiểm 1161"), _dat((hop, 1)), _dat((hop, 1))
		so, gui = _dat((hop, 1), note="Tặng khăn kiểm 1161"), _dat((hop, 1))
		C.sua(huy["id"], {"status": 6})
		C.sua(gui["id"], {"status": 2})
		frappe.get_doc({"doctype": "Sales Invoice", "name": "HD-KIEM-1161-S", "docstatus": 1, "custom_pancake_id": so["id"]}).db_insert()
		for ma in (a["id"], "KIEM1161V", so["id"]):
			frappe.get_doc({"doctype": "Vagabond Suat Qua", "mua": TEN, "pancake_id": ma, "ma_don": ma, "gio_dat": frappe.utils.now(), "nguon": "Sales",
				"trang_thai": V2.GIU, "ghi_chu": "Đã ghi"}).insert(ignore_permissions=True)
		frappe.flags.vgb_chi_ctkm = None
		goc = frappe.get_all

		def chi_cua_ca(dt, *x, **k):
			"""Máy xét chỉ thấy chương trình bản vá vừa lập, không đụng chương trình thật."""
			if dt == q.KM and (k.get("filters") or {}).get("tu_them"):
				k["filters"] = dict(k["filters"], ten=["like", "%kiểm 1161%"])
			return goc(dt, *x, **k)

		with patch.object(V2, "MON", {hop: khan}), patch.object(frappe, "get_all", chi_cua_ca):
			# Lượt đầu hỏng ở đơn A: A giữ ghi chú cũ, ô Tên quà còn để chạy lại.
			xet = q.xet

			def hong(o, luc, don=None, **k):
				if don == a["id"]:
					raise RuntimeError("hỏng giả")
				return xet(o, luc, don, **k)

			with patch.object(q, "xet", hong):
				V2.execute()
			o = C.doc(a["id"])
			la("đơn chuyển lỗi còn nguyên, chạy lại được", (_hang(o), o["note"], frappe.db.get_value(mv.DT, TEN, "qua_ten")),
				([(hop, 2)], "cổng trước\nTặng khăn kiểm 1161", "khăn kiểm 1161"))
			V2.execute()
			km = frappe.get_doc(q.KM, {"ten": ["like", "%khăn kiểm 1161%"]})
			la("chương trình", (km.bat, km.tu_them, km.so_lan_toi_da, str(km.den_ngay), km.ten_qua_web, [(m.vai_tro, m.item_code) for m in km.dong_mon]),
				(1, 1, 4, today(), "khăn kiểm 1161", [("Dieu kien", hop), ("Uu dai", khan)]))
			o = C.doc(a["id"])
			la("đơn giữ suất: món thay ghi chú, tiền không đổi", (_hang(o), o["note"], o["note_print"], o["total_price_after_sub_discount"]),
				([(hop, 2), (khan, 1)], "cổng trước", "", a["total_price_after_sub_discount"]))
			la("đơn chưa kịp chia được, đơn huỷ thì không", (_hang(C.doc(b["id"])), _hang(C.doc(huy["id"]))), ([(hop, 1), (khan, 1)], [(hop, 1)]))
			o = C.doc(so["id"])
			la("đơn đã ghi sổ hoá đơn, đơn đã gửi đi: giữ nguyên", (_hang(o), o["note"], _hang(C.doc(gui["id"]))), ([(hop, 1)], "Tặng khăn kiểm 1161", [(hop, 1)]))
			la("đơn đã ghi sổ đổi trạng thái sau này cũng không thêm món", _hang(C.sua(so["id"], {"status": 3})), [(hop, 1)])
			la("sổ lượt, chạy hai lần không nhân đôi", (_luot(km.name), len(frappe.get_all(q.LUOT, filters={"ctkm": km.name})), frappe.db.get_value(q.KM, km.name, "da_dung")),
				({a["id"]: 0, "KIEM1161V": 0, so["id"]: 0, b["id"]: 0}, 4, 4))
			la("xong hết thì chạy lại không đổi gì", (V2.ap({hop: khan}), len(_luot(km.name))), ({}, 4))
	la("chương trình, mùa thật giữ nguyên", _that(), that)


@ca("v1161 bench: bản vá dùng lại chương trình đã khai sẵn trên app, giữ số lượt và hạn người khai, không lập chương trình thứ hai")
def _():
	from vagabond.patches import v1161_qua_tang_chung as V2

	hop, khan = _mon("BASS-KIEM-1161-S", "Hộp Sẵn 1161", 100000), _mon("BPKG-KIEM-1161-K", "Khăn Thử 1161", 60000)
	_mua(hop).insert(ignore_permissions=True)
	frappe.db.set_value(mv.DT, TEN, {"qua_ten": "khăn kiểm 1161", "qua_ma_hang": hop, "qua_so_don": 3, "qua_truoc_ngay": add_days(today(), 1)}, update_modified=False)
	with _canh():
		km = _ct([(hop, 1)], [(khan, 1)], tu_them=0, so_lan_toi_da=7, den_ngay=add_days(today(), 5))
		a = _dat((hop, 1))
		la("chưa bật Máy tự thêm thì đơn không có quà", _hang(a), [(hop, 1)])
		ra = V2.ap({hop: khan})
		la("đúng chương trình đã khai", ({x["ctkm"] for x in ra.values()}, frappe.db.get_value(q.KM, km, ["tu_them", "so_lan_toi_da", "den_ngay", "ten_qua_web"])),
			({km}, (1, 7, frappe.utils.getdate(add_days(today(), 5)), "khăn kiểm 1161")))
		la("đơn chờ có món quà", _hang(C.doc(a["id"])), [(hop, 1), (khan, 1)])


@ca("v1043 bench: bản vá đổi tên thẻ và khai quà đúng một lần, ô người đã đổi thì giữ, mùa đã đóng không chạm")
def _():
	that = _that()
	ma = _mon("BASS-KIEM-1043-B", "Hộp Thử 1043 B", 100000) or "BASS-KIEM-1043-B"
	_mua(ma).insert(ignore_permissions=True)
	o = lambda: (frappe.db.get_value("Vagabond Mua Vu Dong", {"parent": TEN, "ma_hang": ma}, "nhom_web"),) + tuple(  # noqa: E731
		str(x or "") for x in frappe.db.get_value(mv.DT, TEN, ["qua_ten", "qua_ma_hang", "qua_so_don", "qua_truoc_ngay"]))
	with patch.object(V, "MA", ma), patch.object(V, "QUA", dict(V.QUA, qua_ma_hang=ma)):
		frappe.db.set_value(mv.DT, TEN, "tinh_trang", "Da dong", update_modified=False)
		V.execute()
		la("mùa đã đóng", o()[0], V.TEN_CU)
		frappe.db.set_value(mv.DT, TEN, "tinh_trang", "Dang ban", update_modified=False)
		V.execute()
		la("đổi tên và khai quà", o(), (V.TEN_MOI, "khăn bandana", ma, "150", "2026-12-30"))
		frappe.db.set_value(mv.DT, TEN, "qua_so_don", 200, update_modified=False)
		frappe.db.set_value("Vagabond Mua Vu Dong", {"parent": TEN, "ma_hang": ma}, "nhom_web", "Tên Marketing đổi", update_modified=False)
		V.execute()
		la("chạy lại giữ ô người đã đổi", (o()[0], o()[3]), ("Tên Marketing đổi", "200"))
	frappe.get_doc(mv.DT, TEN).save(ignore_permissions=True)
	la("mùa thật giữ nguyên", _that(), that)


@ca("v1161 bench: hoá đơn có khăn tặng ghi sổ: khách trả đúng tiền hộp, xuất kho cả hai, giá vốn hộp vào 632, giá mua khăn vào chi phí biếu tặng")
def _():
	from vagabond.khung.kiem_that import nen

	# Ca đổi Stock Settings và Vagabond Settings: chạy trên Cài đặt riêng, so dòng thật ngay sau ca.
	nen._boc_rieng(_hoa_don_ghi_so, ("Vagabond Settings", "Stock Settings"))()


def _hoa_don_ghi_so():
	from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry

	from vagabond import ban_hang as B
	from vagabond import hach_toan_kho as hk
	from vagabond.khung.kiem_that import thu_hach_toan_kho_542 as K

	hop, khan = (K._mon_thu("KT1161-%s-%s" % (x, frappe.generate_hash(length=8))) for x in "HK")
	try:
		ct, kho, _tk621, _tk154, tk632 = K._nen("KT1161-")
		tk_tang = K._tk(ct, "64181", "Chi phí biếu tặng khách hàng", "Expense")
		for ma, gia in ((hop, 40000), (khan, 25000)):
			ph = make_stock_entry(item_code=ma, qty=10, company=ct, to_warehouse=kho, rate=gia, do_not_save=True)
			K._luu(ph)
			ph.submit()
		for ma, gia in ((hop, 108000), (khan, 60000)):
			frappe.db.set_value("Item", ma, {"standard_rate": gia, "is_sales_item": 1}, update_modified=False)
		with _canh():  # đơn thật: qua cửa cua_don, chương trình tự thêm khăn
			_ct([(hop, 1)], [(khan, 1)])
			o = _dat((hop, 2))
		la("đơn nguồn", (_hang(o), o["total_price_after_sub_discount"]), ([(hop, 2), (khan, 1)], 216000))
		with patch.object(hk, "_tk_mon_tang", lambda cty: tk_tang):
			hd = K._hoa_don(ct, hop, 2)
			hd.set("items", [])
			for r in B._dong_hang(o)[0]:
				hd.append("items", r)
			hd.save()
			hd.reload()
			hd.flags.ignore_permissions = True
			la("khăn 0 đ, khách trả đúng tiền hộp", ([(d.item_code, d.rate, d.amount) for d in hd.items], hd.grand_total), ([(hop, 108000, 216000), (khan, 0, 0)], 216000))
			la("tài khoản từng dòng", [d.expense_account for d in hd.items], [tk632, tk_tang])
			hd.submit()
		hd.reload()
		gl = K._gl("Sales Invoice", hd.name)
		xuat = {r.item_code: (r.actual_qty, -r.stock_value_difference) for r in frappe.get_all("Stock Ledger Entry",
			filters={"voucher_type": "Sales Invoice", "voucher_no": hd.name, "is_cancelled": 0}, fields=["item_code", "actual_qty", "stock_value_difference"])}
		la("xuất kho", {m: x[0] for m, x in xuat.items()}, {hop: -2, khan: -1})
		dung("có giá vốn khăn", xuat[khan][1] > 0)
		la("632 chỉ có giá vốn hộp, biếu tặng đúng giá khăn", (K._so(gl, tk632), K._so(gl, tk_tang)), (round(xuat[hop][1], 2), round(xuat[khan][1], 2)))
		la("sổ cân, phải thu", (round(sum(d.debit - d.credit for d in gl), 2), hd.outstanding_amount), (0, 216000))
		# Chưa khai tài khoản, khai sai: về 632, không chặn hoá đơn.
		doi = []
		for tk in ("", "Không có thật", tk_tang):
			with patch("vagabond.lib.cfg", lambda: frappe._dict(tk_chi_phi_qua_tang=tk)):
				doi.append(hk._tk_mon_tang(ct))
		la("đọc tài khoản biếu tặng", doi, ["", "", tk_tang])
	finally:
		K._tat()
