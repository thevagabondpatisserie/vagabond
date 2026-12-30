"""v1218 bench: Quà trên mã QR (Le Petit Cadeau, #760 mục 1) chạy trên ERPNext thật.

Đi đúng đường thật: đơn trả đủ tiền sinh quyền, khách quét rồi nhận vào Ví, bấm Dùng cho đơn kế tiếp, món tự vào đơn đặt hoặc
hoá đơn quầy, ghi sổ, đối chiếu giá vốn. Dữ liệu GIẢ, cách ly bằng cờ vgb_chi_ctkm; quyền và mã thật chứng minh giữ nguyên."""
import inspect
import json
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_days, add_to_date, flt, getdate, now_datetime, nowdate

from vagabond import ban_hang as B
from vagabond import cua_don as C
from vagabond import diem_ban
from vagabond import don_web
from vagabond import giu_ton_web as g
from vagabond import khuyen_mai as K
from vagabond import lai_khach
from vagabond import qua_qr as Q
from vagabond import qua_qr_thuan as T
from vagabond import thanh_vien as tv
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that import thu_qua_tang_1161 as G
from vagabond.khung.kiem_that import thu_so_don_erp_965 as E
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen
from vagabond.khung.kiem_that.thu_mua_vu_web_693 import _mon

SDT = ("0900012181", "0900012182", "0900012183")


def _that():
	return [tuple(frappe.db.sql("select count(*), max(modified) from `tab%s` where ctkm not in (select name from `tabVagabond CTKM` where ten like %%s)" % dt, ("%kiểm 1218%",))[0])
		for dt in (Q.DT, Q.VC)]


@contextmanager
def _canh():
	with G._canh(), patch.object(tv, "_khong_cache", lambda: None):
		yield


def _ma(x, gia, von=0):
	ma = _mon("KT1218-%s-%s" % (x, frappe.generate_hash(length=6)), "%s Thử 1218" % x, gia)
	frappe.db.set_value("Item", ma, "last_purchase_rate", von, update_modified=False)
	return ma


def _ct(qua, **k):
	return G._ct([], [(qua, 1)], **dict({"ten": "Quà QR kiểm 1218", "tu_them": 0, "cach_ma": "Ma dung mot lan", "qr_che_do": "Tu chay", "qr_don_tu": 200000,
		"qr_ngan_sach": 100000, "qr_quet_ngay": 10, "qr_doi_chung": 0, "vi_han_ngay": 7}, **k))


def _tra_du(o):
	return C.sua(o["id"], {"cash": o["total_price_after_sub_discount"]})


def _don(mon, sl=3, sdt=SDT[0], **k):
	"""Đơn đã trả đủ tiền."""
	return _tra_du(G._dat((mon, sl), bill_phone_number=sdt, **k))["id"]


def _goi(ham, sdt, **k):
	"""Gọi như trang khách: phiên của số đã xác minh."""
	with patch.object(tv, "_so_phien", lambda: sdt and "84" + sdt[-9:]):
		return inspect.unwrap(ham)(**k)


def _nhan(don, sdt=SDT[0]):
	return _goi(Q.nhan, sdt, ma=Q.cap(don).ma)


def _tt(don):
	r = frappe.db.get_value(Q.DT, {"don": don}, ["trang_thai", "ngoai_le"])
	return r[0], r[1] or ""


def _vc(ma):
	return frappe.db.get_value(Q.VC, ma, "trang_thai")


@ca("v1218 bench: đơn trả đủ tiền có đúng một quyền, khách quét nhận, quét lại ra quà cũ, người khác không lấy được, bấm dùng thì món tự vào đơn kế tiếp, tiền không đổi, chỉ dùng một lần; huỷ đơn thì quà về ví")
def _():
	that = _that()
	banh, khan = _ma("Banh", 100000), _ma("Khan", 60000, 25000)
	with _canh():
		km = _ct(khan)
		it = G._dat((banh, 3), bill_phone_number=SDT[0])
		la("chưa trả tiền thì chưa có", Q.cap(it["id"]), None)
		_tra_du(it)
		a = it["id"]
		x = Q.cap(a)
		la("trả đủ thì có, gọi lại vẫn một", (x.trang_thai, x.cau_qua, flt(x.gia_von_uoc), Q.cap(a).name, frappe.db.count(Q.DT, {"ctkm": km})), (T.CHO_NHAN, "1 Khan Thử 1218", 25000, x.name, 1))
		la("đơn nhỏ không có", Q.cap(_don(banh, 1)), None)
		k = Q.cho_khach(a)
		dung("link không mang mã đơn: %s" % k["link"], a not in k["link"] and x.ma in k["link"] and "/thanh-vien?mo-qua=" in k["link"])
		ra = _goi(Q.xem, "", ma=x.ma)
		la("trang mở quà chỉ có món và hạn", (sorted(ra), ra["qua"]), (["han", "ok", "qua"], "1 Khan Thử 1218"))
		la("mã lạ, mã ngắn, chưa đăng nhập", [_goi(Q.nhan, s, ma=m)["ly_do"] for s, m in ((SDT[0], "x" * 24), (SDT[0], "a"), ("", x.ma))], ["qua_khong_thay", "qua_khong_thay", "chua_dang_nhap"])
		r = _goi(Q.nhan, SDT[0], ma=x.ma)
		la("nhận", (r["ok"], r["cu"], _vc(r["ma"])), (1, 0, "Chua dung"))
		la("quét lại, mất mạng gọi lại: đúng quà cũ", [(y["ok"], y["cu"], y["ma"]) for y in (_goi(Q.nhan, SDT[0], ma=x.ma), _goi(Q.nhan, SDT[0], ma=x.ma))], [(1, 1, r["ma"])] * 2)
		la("người khác quét", _goi(Q.nhan, SDT[1], ma=x.ma)["ly_do"], "qua_nguoi_khac")
		la("một mã trong ví", frappe.db.count(Q.VC, {"ctkm": km}), 1)
		la("hết khối quà trên bill, trang đơn", Q.cho_khach(a), None)
		# Chưa bấm dùng thì đơn mới như thường.
		la("chưa chọn", G._hang(G._dat((banh, 1), bill_phone_number=SDT[0])), [(banh, 1)])
		la("người khác không chọn được", _goi(Q.chon, SDT[1], ma=r["ma"])["ok"], 0)
		la("chọn", _goi(Q.chon, SDT[0], ma=r["ma"])["chon"], 1)
		la("vé trong ví mang tên Le Petit Cadeau", [(x["ma"], x["hieu"], x["chon"]) for x in tv._vi(frappe.db.get_value("Vagabond Voucher", {"ma": r["ma"]}, "danh_cho"), getdate(nowdate())) if x["ma"] == r["ma"]], [(r["ma"], "cadeau", 1)])
		la("đơn của người khác không dính", G._hang(G._dat((banh, 1), bill_phone_number=SDT[1])), [(banh, 1)])
		la("đơn web gõ số người khác, không phải phiên của số đó", G._hang(G._dat((banh, 1), bill_phone_number=SDT[0], tu_web=1)), [(banh, 1)])
		b = G._dat((banh, 1), bill_phone_number=SDT[0])
		la("món tự vào đơn, tiền không đổi", (G._hang(b), b["total_price_after_sub_discount"], _vc(r["ma"])), ([(banh, 1), (khan, 1)], 100000, "Da dung"))
		la("đơn sau không còn", G._hang(G._dat((banh, 1), bill_phone_number=SDT[0])), [(banh, 1)])
		la("sửa đơn vẫn giữ quà", G._hang(C.sua(b["id"], {"items": [{"variation_id": banh, "quantity": 2}]})), [(banh, 2), (khan, 1)])
		la("đối soát", (Q.soat(x.name), Q.soat(x.name), _tt(a)), (T.DA_DUNG, T.DA_DUNG, (T.DA_DUNG, "")))
		C.sua(b["id"], {"status": 6})
		la("đơn dùng quà huỷ: mã về ví, dùng lại được", (_vc(r["ma"]), Q.soat(x.name)), ("Chua dung", T.DA_NHAN))
		la("còn trong 24 giờ thì đơn sau lại có", G._hang(G._dat((banh, 1), bill_phone_number=SDT[0]))[-1], (khan, 1))
	la("quyền, mã thật giữ nguyên", _that(), that)


@ca("v1218 bench: chạm ngân sách, chưa biết giá vốn, mô phỏng, đối chứng, hết lượt mỗi khách, hết hạn đều không phát thêm; đơn gốc huỷ thì thu hồi, quà đã dùng thì ghi ngoại lệ một lần")
def _():
	banh, khan = _ma("Banh", 100000), _ma("Khan", 60000, 40000)
	with _canh():
		km = _ct(khan)
		ds = [_don(banh, sdt=s) for s in SDT]
		la("ngân sách 100.000 chỉ đủ hai phần 40.000", [bool(Q.cap(d)) for d in ds], [True, True, False])
		C.sua(ds[0], {"status": 6})
		la("đơn gốc huỷ: chưa ai nhận thì thu hồi, link hết hiệu lực", (_goi(Q.nhan, SDT[0], ma=Q.cua_don(ds[0]).ma)["ly_do"], Q.soat(Q.cua_don(ds[0]).name), _tt(ds[0])),
			("qua_thu_hoi", T.THU_HOI, (T.THU_HOI, "")))
		dung("trả ngân sách thì đơn đang chờ được bù", Q.cap(ds[2]))
		r = _nhan(ds[1], SDT[1])
		_goi(Q.chon, SDT[1], ma=r["ma"])
		G._dat((banh, 1), bill_phone_number=SDT[1])
		C.sua(ds[1], {"status": 6})
		la("quà đã dùng mà đơn gốc huỷ: ngoại lệ, chạy lại không đổi", (Q.soat(Q.cua_don(ds[1]).name), Q.soat(Q.cua_don(ds[1]).name), bool(_tt(ds[1])[1])), (T.DA_DUNG, T.DA_DUNG, True))
		r = _nhan(ds[2], SDT[2])
		_goi(Q.chon, SDT[2], ma=r["ma"])
		C.sua(ds[2], {"status": 6})
		la("đơn gốc huỷ ngay trước lúc dùng: đơn mới không có quà", G._hang(G._dat((banh, 1), bill_phone_number=SDT[2])), [(banh, 1)])
		la("thu hồi mã trong ví", (Q.soat(Q.cua_don(ds[2]).name), _vc(r["ma"]), _goi(Q.chon, SDT[2], ma=r["ma"])["ok"]), (T.THU_HOI, "Da huy", 0))
		s = Q.so_lieu(km)
		la("số liệu", (s["cap"], s["doi"], s["thu_hoi"], s["ngoai_le"], s["giu_ngan_sach"]), (3, 1, 2, 1, 40000))
		# Khoá từng chương trình còn lại bằng cờ của ca.
		for ten, k, tt in (("mô phỏng", {"qr_che_do": "Mo phong"}, T.MO_PHONG), ("đối chứng", {"qr_doi_chung": 50}, T.DOI_CHUNG)):
			frappe.flags.vgb_chi_ctkm = []
			_ct(khan, **k)
			with patch.object(T, "la_doi_chung", lambda *a: ten == "đối chứng"):
				d = _don(banh)
				la(ten + ": ghi sổ mà khách không thấy", (Q.cap(d).trang_thai, Q.cho_khach(d), _goi(Q.xem, "", ma=Q.cua_don(d).ma)["ok"], _nhan(d)["ok"]), (tt, None, 0, 0))
		frappe.flags.vgb_chi_ctkm = []
		km = _ct(khan, lan_moi_khach=1)
		d1, d2 = _don(banh), _don(banh)
		la("mỗi khách một phần", (_nhan(d1)["ok"], _nhan(d2).get("ly_do")), (1, "qua_het_luot"))
		frappe.db.set_value(Q.DT, {"don": d2}, "han_quet", add_days(nowdate(), -1))
		la("quá hạn quét", (_goi(Q.nhan, SDT[1], ma=Q.cua_don(d2).ma)["ly_do"], Q.soat(Q.cua_don(d2).name)), ("qua_het_han", T.HET_HAN))
		v = Q.cua_don(d1).voucher
		_goi(Q.chon, SDT[0], ma=v)
		frappe.db.set_value(Q.VC, v, "chon_dung", add_to_date(now_datetime(), hours=-25))
		la("chọn quá 24 giờ thì thôi", G._hang(G._dat((banh, 1), bill_phone_number=SDT[0])), [(banh, 1)])
		d3 = _don(banh)
		la("nhận hay chưa nhận đều theo tới khi hết hạn, dù quyền đã quá 60 ngày", bool(Q.cap(d3)), True)
		cu = dict(luc=add_days(now_datetime(), -100), kiem_luc=add_to_date(now_datetime(), seconds=5))
		q1, q3 = Q.cua_don(d1).name, Q.cua_don(d3).name
		for q in (q1, q3):
			frappe.db.set_value(Q.DT, q, cu, update_modified=False)
		la("còn hạn thì không bị chọn", {q1, q3} & set(Q._can_soat()), set())
		frappe.db.set_value(Q.VC, v, "han_dung", add_days(nowdate(), -1))
		frappe.db.set_value(Q.DT, q3, "han_quet", add_days(nowdate(), -1))
		la("hết hạn thì được chọn và trả lại ngân sách", (sorted({q1, q3} & set(Q._can_soat())), Q.soat(q1), Q.soat(q3), T.HET_HAN in T.GIU_TIEN), (sorted((q1, q3)), T.HET_HAN, T.HET_HAN, False))
		frappe.flags.vgb_chi_ctkm = []
		_ct(_ma("La", 60000, 0))
		la("món chưa biết giá vốn", Q.cap(_don(banh)), None)
		frappe.flags.vgb_chi_ctkm = []
		for ten, k in (("không ngân sách", {"qr_ngan_sach": 0}), ("mã cố định", {"cach_ma": "Khong can ma"}), ("OTP", {"can_otp": 1})):
			E.nem("khai sai: " + ten, lambda: _ct(khan, **k))


@ca("v1218 bench: lượt quét bù đơn còn sót, hết hàng thì đơn vẫn đi và quà ở lại ví, lỗi phần quà không chặn đơn")
def _():
	banh, khan = _ma("Banh", 100000), _ma("Khan", 60000, 25000)
	with _canh():
		km = _ct(khan)
		d = _don(banh)
		Q.quet(chi=[d])
		la("bù", _tt(d), (T.CHO_NHAN, ""))
		x = _don(banh, sdt=SDT[2])
		frappe.db.set_value(Q.KM, km, "qr_tu_luc", add_days(now_datetime(), -20), update_modified=False)
		frappe.db.sql("update `tabVagabond So Don` set creation = %s where name = %s", (add_days(now_datetime(), -10), x))
		Q.quet(chi=[x])
		la("đơn đặt trước mười ngày, hôm nay mới trả đủ tiền", _tt(x), (T.CHO_NHAN, ""))
		Q.quet(chi=[d])
		la("chạy lại không thêm", frappe.db.count(Q.DT, {"don": d}), 1)
		r = _nhan(d)
		_goi(Q.chon, SDT[0], ma=r["ma"])
		frappe.db.set_value("Item", khan, "is_stock_item", 1, update_modified=False)  # món mua về, chưa nhập kho cái nào
		frappe.clear_document_cache("Item", khan)
		la("hết hàng theo tồn kho thật", (G._hang(G._dat((banh, 1), bill_phone_number=SDT[0])), _vc(r["ma"])), ([(banh, 1)], "Chua dung"))
		with patch.object(Q, "ma_da_chon", side_effect=RuntimeError("hỏng giả")):
			la("lỗi phần quà", (G._hang(G._dat((banh, 1), bill_phone_number=SDT[0])), _vc(r["ma"])), ([(banh, 1)], "Chua dung"))


@ca("v1224 bench: phiếu đổi món, đổi số lượng trước hay sau khi khách nhận thì quà trên mã QR vẫn đúng các món đã hứa ở ví, đơn đặt, quầy; quyền phát trước bản này đọc theo phiếu")
def _():
	banh, a, b, khac = _ma("Banh", 100000), _ma("QuaA", 60000, 1000), _ma("QuaB", 60000, 1000), _ma("Khac", 60000, 1000)
	with _canh():
		km = _ct(a)

		def doi(*mon):
			doc = frappe.get_doc(Q.KM, km)
			doc.dong_mon = []
			for ma, sl in mon:
				doc.append("dong_mon", {"vai_tro": "Uu dai", "item_code": ma, "so_luong": sl})
			doc.save(ignore_permissions=True)

		doi((a, 1), (b, 2))
		d1, d2, d3 = (_don(banh, sdt=s) for s in SDT)
		for d in (d1, d2, d3):
			Q.cap(d)
		frappe.db.set_value(Q.DT, {"don": d3}, "mon_hua", None)  # quyền phát khi chưa có ô này
		r1 = _nhan(d1)
		doi((a, 5), (khac, 1))
		r2, r3 = _nhan(d2, SDT[1]), _nhan(d3, SDT[2])
		for ten, r, sdt, mong in (("sửa sau khi nhận", r1, SDT[0], [(a, 1), (b, 2)]), ("sửa trước khi nhận", r2, SDT[1], [(a, 1), (b, 2)]), ("quyền cũ", r3, SDT[2], [(a, 5), (khac, 1)])):
			khach = Q._khach_cua_sdt(sdt)
			la(ten + ": ví", [[(m["ma"], m["sl"]) for m in x["mon"]] for x in tv._vi(khach, getdate(nowdate())) if x["ma"] == r["ma"]], [mong])
			_goi(Q.chon, sdt, ma=r["ma"])
			la(ten + ": quầy", [(m["item_code"], m["qty"]) for m in Q.qua_cho_quay(khach=khach)["mon"]], mong)
			la(ten + ": đơn đặt", sorted(G._hang(G._dat((banh, 1), bill_phone_number=sdt))), sorted([(banh, 1)] + mong))


def _quay():
	return next(d for d in diem_ban.ds(chi_bat=True) if d["quay"] and d["ma"] in diem_ban.diem_cua_nguon("Tại chỗ"))["ma"]


@ca("v1218 bench: tại quầy chỉ cần gắn khách, màn tính tiền tự nhận mã và món quà, lưu hoá đơn đúng tiền; mã vừa dùng ở đơn đặt thì quầy bị chặn, không tặng hai lần")
def _():
	banh, khan = _ma("Banh", 100000), _ma("Khan", 60000, 25000)
	quay, cty = _quay(), _nen()[0]
	with _canh(), patch.object(B, "_cong_ty", return_value=cty):
		_ct(khan, qr_ngan_sach=1000000)
		r = _nhan(_don(banh))
		khach = Q._khach_cua_sdt(SDT[0])
		la("chưa chọn thì quầy không áp", Q.qua_cho_quay(khach=khach, quay=quay, nguon="Tại chỗ"), {})
		_goi(Q.chon, SDT[0], ma=r["ma"])
		x = Q.qua_cho_quay(khach=khach, quay=quay, nguon="Tại chỗ")
		la("quầy nhận mã và món", (x["ma"], [(m["item_code"], m["qty"], m["rate"]) for m in x["mon"]]), (r["ma"], [(khan, 1, 60000)]))
		gio = [{"item_code": banh, "qty": 1, "rate": 100000}, {"item_code": khan, "qty": 1, "rate": 60000}]
		xt = K.xem_truoc(items=frappe.as_json(gio), ma=x["ma"], quay=quay, nguon="Tại chỗ", khach=khach)
		la("xem trước trừ đúng món quà", (xt["tong_giam"], [(a["voucher"], a["giam"]) for a in xt["ap"]], xt["them_mon"], xt["can_otp"]), (60000, [(r["ma"], 60000)], [], 0))
		lap = lambda: B.tao_don_tay(nguon="Tại chỗ", quay=quay, items=frappe.as_json(gio), khach_ma=khach, ma_voucher=x["ma"], pt="Tiền mặt", ma_don="KT1218" + frappe.generate_hash(length=6))  # noqa: E731
		hd = lap()
		nen._DA_TAO.append(("Sales Invoice", hd["name"]))
		la("hoá đơn", (flt(hd["grand_total"]), _vc(r["ma"]), frappe.db.get_value("Sales Invoice", hd["name"], "customer")), (100000, "Da dung", khach))
		la("đơn đặt sau không còn quà", G._hang(G._dat((banh, 1), bill_phone_number=SDT[0])), [(banh, 1)])
		E.nem("hoá đơn thứ hai cùng mã bị chặn", lap)
		la("đối soát thấy đúng hoá đơn", (Q.soat(frappe.db.get_value(Q.DT, {"voucher": r["ma"]}, "name")), frappe.db.get_value(Q.DT, {"voucher": r["ma"]}, "hoa_don_doi")), (T.DA_DUNG, hd["name"]))
		B.pos_huy_bill(hd["name"], ly_do="Kiểm") if hasattr(B, "pos_huy_bill") else None



@ca("v1218 bench: thu ngân gõ thẳng mã quà mà đơn gốc vừa huỷ thì xem trước và lưu hoá đơn đều bị từ chối, không chờ lượt quét; mã thường không đổi")
def _():
	banh, khan = _ma("Banh", 100000), _ma("Khan", 60000, 25000)
	quay, cty = _quay(), _nen()[0]
	with _canh(), patch.object(B, "_cong_ty", return_value=cty):
		_ct(khan, qr_ngan_sach=1000000)
		goc = _don(banh)
		r, khach = _nhan(goc), Q._khach_cua_sdt(SDT[0])
		gio = frappe.as_json([{"item_code": banh, "qty": 1, "rate": 100000}, {"item_code": khan, "qty": 1, "rate": 60000}])
		xem = lambda: K.xem_truoc(items=gio, ma=r["ma"], quay=quay, nguon="Tại chỗ", khach=khach)  # noqa: E731
		la("đơn gốc còn đạt: gõ tay vẫn dùng được", xem()["tong_giam"], 60000)
		C.sua(goc, {"status": 6})
		la("mã trong ví chưa bị quét", _vc(r["ma"]), "Chua dung")
		E.nem("xem trước", xem)
		E.nem("lưu hoá đơn", lambda: B.tao_don_tay(nguon="Tại chỗ", quay=quay, items=gio, khach_ma=khach, ma_voucher=r["ma"], pt="Tiền mặt", ma_don="KT1218" + frappe.generate_hash(length=6)))
		la("mã không sinh từ QR", Q.goc_con_dat("KT1218-MA-THUONG"), True)


@ca("v1218 bench: quà là bánh trong đơn web giữ suất ngay trong chính đơn web, khách sau không lấy được suất đã tặng; đơn khách đặt trên web gửi đúng tên bản ghi sang sổ đơn")
def _():
	from vagabond.khung.kiem_that import thu_don_web_367 as W
	from vagabond.khung.kiem_that.thu_the_banh_tru_giu_719 import _don_web

	banh, qua = _ma("Banh", 100000), _ma("QuaBanh", 60000, 25000)
	nay = getdate(add_days(E.NGAY, -1))
	with _canh(), patch.object(g, "hom_nay", lambda: nay):
		frappe.db.set_single_value(C.CD, "pancake_shop_id", "1218", update_modified=False)
		la("không có đơn thật trong cửa sổ của ca", g.chua_dem(nay), {})
		kb = frappe.get_doc({"doctype": "Kiem Banh Ngay", "ngay": E.NGAY, "dong": [{"ma_hang": m, "ten_banh": "Bánh Thử 1218", "sx": n} for m, n in ((banh, 9), (qua, 1))]}).insert(ignore_permissions=True)
		nen._DA_TAO.append((kb.doctype, kb.name))
		_ct(qua, qr_ngan_sach=1000000)
		vi = [_nhan(_don(banh, sdt=s), s)["ma"] for s in SDT[:2]]
		for s, m in zip(SDT, vi):
			_goi(Q.chon, s, ma=m)
		w = _don_web(E.NGAY, {banh: 1}, "")
		o = G._dat((banh, 1), bill_phone_number=SDT[0], tu_web=1, khach_phien=1, don_web=w)
		la("quà vào đơn, đơn không mang ô nội bộ", (G._hang(o), "don_web" in C.doc(o["id"])), ([(banh, 1), (qua, 1)], False))
		la("đơn web giữ cả món mua và món quà", g.chua_dem(nay), {E.NGAY: {banh: 1, qua: 1}})
		la("khách khác mua đúng chiếc đó thì hết", len(g.kiem_va_giu([{"variation_id": qua, "quantity": 1}], E.NGAY)[0]), 1)
		o = G._dat((banh, 1), bill_phone_number=SDT[1], tu_web=1, khach_phien=1, don_web=_don_web(E.NGAY, {banh: 1}, ""))
		la("quà của khách sau: hết suất thì ở lại ví", (G._hang(o), _vc(vi[1])), ([(banh, 1)], "Chua dung"))
		# Món quà làm theo mẻ: suất ghi ở khối của mẻ.
		me = {"dong": {qua: 1}, "ngay": E.NGAY}
		w2 = _don_web(E.NGAY, {banh: 1}, "")
		Q.giu_cho_qua(w2, {g.O_RF: me})
		Q.giu_cho_qua(w2, {g.O_RF: me})
		la("theo mẻ, cộng dồn", json.loads(frappe.db.get_value(g.DT, w2, "snapshot"))[g.O_RF], {"dong": {qua: 2}, "ngay": E.NGAY})
		khac, o = _ma("QuaKhac", 60000), {"estimate_delivery_date": E.NGAY + "T03:00:00"}
		la("món không có phiếu, không theo mẻ: tặng được, không phải giữ", Q.con_hang(o, {khac: 1}), {})
		with patch.object(g, "kiem_va_giu_refill", lambda *a: (["hết"], None)):
			la("mẻ hết suất thì không tặng", Q.con_hang(o, {khac: 1}), None)
	# Khách đặt trên web: đơn sang sổ ERP phải mang đúng tên bản ghi đang giữ bánh.
	goi, that = [], C.tao

	def thu(than, *a, **k):
		goi.append(than.get("don_web"))
		than["items"][0]["variation_id"] = banh  # bản giả của ca 367 trả mã món kiểu Pancake
		return that(than, *a, **k)

	with _canh(), patch.object(C, "tao", thu):
		r, _v = W._goi(dict(W._don(banh), nonce="KiemThat1218" + "x" * 12), lambda: None)
	nen._DA_TAO.append((don_web.DOCTYPE, r.get("ma_yeu_cau")))
	la("đơn web gửi tên bản ghi", (r.get("ok"), goi), (1, [r.get("ma_yeu_cau")]))


@ca("v1218 bench: đo quay lại và lãi 30 ngày trên hoá đơn đã ghi sổ: trả hết hàng hay huỷ thì không tính là quay lại, trả một phần thì trừ đúng phần trả")
def _do_lai_ca():
	nen._boc_rieng(_do_lai, ("Vagabond Settings", "Stock Settings"))()


def _hoan(hd, tien):
	"""Hoàn tiền đúng đường của màn Hoàn tiền: hoá đơn trả giữ nguyên số lượng, chỉ hạ giá khi hoàn một phần."""
	from vagabond import hoan_tien

	si = frappe.get_doc("Sales Invoice", hd)
	tra = hoan_tien._lap_hoa_don_tra(si, si.items[0].warehouse, "Khac", "KT1218", tien)
	hs = frappe.new_doc("Vagabond Hoan Tien")
	hs.update({"name": "KT1218-" + frappe.generate_hash(length=8), "hoa_don": hd, "so_tien": tien, "ly_do": "Khac", "trang_thai": "Hoan thanh", "hoa_don_tra": tra.name})
	hs.db_insert()
	la("hoá đơn trả đúng tiền, số lượng âm đủ", (round(tra.grand_total), sum(d.qty for d in tra.items)), (-tien, -sum(d.qty for d in si.items)))


def _do_lai():
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_sales_return

	from vagabond.khung.kiem_that import thu_hach_toan_kho_542 as H

	ma = _ma("LaiKhach", 108000)
	ct = _nen()[0]
	khach = []
	for i in range(7):
		k = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách Giả 1218 %d" % i, "customer_type": "Individual"}).insert(ignore_permissions=True)
		nen._DA_TAO.append((k.doctype, k.name))
		khach.append(k.name)

	def ban(kh, sl):
		hd = H._hoa_don(ct, ma, sl)
		hd.customer = kh
		hd.save()
		hd.submit()
		return hd.name

	def tra(ten, sl):
		r = make_sales_return(ten)
		r.items[0].qty = -sl
		r.flags.ignore_permissions = True
		H._luu(r)
		r.submit()

	luc = add_to_date(now_datetime(), hours=-3)
	hd = [ban(k, 3) for k in khach[:6]] + [ban(khach[6], 3)]
	tra(hd[1], 1)
	tra(hd[2], 3)
	frappe.db.set_value("Sales Invoice", hd[3], "vgb_huy", 1, update_modified=False)
	frappe.db.set_value("Sales Invoice", hd[6], "vgb_pt_thanh_toan", "Hàng tặng", update_modified=False)
	_hoan(hd[4], 162000)
	_hoan(hd[5], 324000)
	with patch("vagabond.bon_so_lai.gia_von", lambda *a, **k: {ma: 40000}):
		la("còn ba hoá đơn: nguyên, trả một phần hàng, hoàn nửa tiền mà khách giữ bánh; hoàn hết và hàng tặng thì không", sorted((x["khach"], round(x["lai"])) for x in lai_khach.hoa_don(khach, luc)), sorted([(khach[0], 180000), (khach[1], 120000), (khach[4], 30000)]))
		ds = [frappe._dict(khach_goc=k, luc=luc) for k in khach]
		x = Q._nhom_30(ds)
		la("nhóm: 7 khách, 3 quay lại", (x["khach"], x["quay_lai"], round(x["lai"])), (7, 3, 330000))
		for i, gio in ((0, -5), (1, -1)):  # hoá đơn của đơn ERP: đơn lập trước lúc cấp quà (chính đơn gốc) và đơn lập sau
			d = frappe.get_doc({"doctype": Q.S.DT, "trang_thai": 3, "ten_khach": "Khách Giả", "sdt": SDT[0], "du_lieu": "{}"})
			d.name = "KT1218-" + frappe.generate_hash(length=8)
			d.db_insert()
			frappe.db.sql("update `tab%s` set creation = %%s where name = %%s" % Q.S.DT, (add_to_date(now_datetime(), hours=gio), d.name))
			frappe.db.set_value("Sales Invoice", hd[i], "custom_pancake_id", d.name, update_modified=False)
		x = Q._nhom_30(ds)
		la("hoá đơn lập trễ của chính đơn gốc không phải là quay lại", (x["khach"], x["quay_lai"], round(x["lai"])), (7, 2, 150000))


@ca("v1218 bench: hoá đơn quầy đủ tiền có mã QR quà lúc in, in lại vẫn một mã; hoá đơn tạm tính, hàng tặng, bill nhỏ thì không")
def _():
	banh, khan = _ma("Banh", 100000), _ma("Khan", 60000, 25000)
	quay, cty, le = _quay(), _nen()[0], frappe.db.get_value("Customer", {"disabled": 0, "is_internal_customer": 0}, "name")
	with _canh(), patch.object(B, "_cong_ty", return_value=cty), patch.object(B, "KHACH_LE", le), patch.object(B, "_khach_le", return_value=le):
		_ct(khan, qr_ngan_sach=1000000)

		def lap(sl, **k):
			r = B.tao_don_tay(**dict(dict(nguon="Tại chỗ", quay=quay, items=frappe.as_json([{"item_code": banh, "qty": sl, "rate": 100000}]), pt="Tiền mặt", ma_don="KT1218" + frappe.generate_hash(length=6)), **k))
			nen._DA_TAO.append(("Sales Invoice", r["name"]))
			return r["name"]
		a = lap(2)
		x, y = Q.cho_khach(a, cap_moi=True), Q.cho_khach(a, cap_moi=True)
		la("in, in lại", (x["qua"], x["link"] == y["link"], frappe.db.count(Q.DT, {"don": a})), ("1 Khan Thử 1218", True, 1))
		la("bill nhỏ, tạm tính", [Q.cho_khach(d, cap_moi=True) for d in (lap(1), lap(3, tam_tinh=1))], [None, None])
		mon = [{"variation_info": {"display_id": m, "retail_price": g}, "quantity": 1} for m, g in ((banh, 190000), ("DVBH00001", 20000))]
		la("đơn ERP có dòng phí giao lẫn trong món", Q._tien_banh({"items": mon, "total_discount": 5000}), 185000)
		don = _don(banh)
		goc = frappe.parse_json(frappe.db.get_value(Q.S.DT, don, "du_lieu"))

		def diem(tien):
			frappe.db.set_value(Q.S.DT, don, "du_lieu", frappe.as_json(dict(goc, giam_diem=tien, diem_tru=tien)))
		diem(120000)
		la("đơn ERP trả một phần bằng điểm: chỉ tính tiền khách trả, dưới mức thì không có quà", (Q.nguon(don)["tien"], Q.cho_khach(don, cap_moi=True)), (180000, None))
		diem(100000)
		from vagabond import noi_dung_web as ndw

		with patch.object(ndw, "_ban_cong_khai", return_value={"nhan": {"bn1218_nhan": "Mở quà"}}):
			la("vừa đủ mức sau điểm thì có quà; trang đơn mang chữ Marketing đã sửa", (Q.nguon(don)["tien"], bool(Q.cho_khach(don, cap_moi=True)), (Q.cho_trang_don(don) or {}).get("chu")),
				(200000, True, {"qua": "QUÀ CỦA QUÝ KHÁCH", "han": "Nhận quà đến hết ", "nhan": "Mở quà"}))
		diem(120000)
		la("sau đó khách dùng thêm điểm, xuống dưới mức: khối quà ẩn", Q.cho_trang_don(don), None)
		c = lap(2, phi_ship=20000)
		la("phí giao không tính vào mức nhận quà", (round(frappe.db.get_value("Sales Invoice", c, "grand_total")), Q.nguon(c)["tien"]), (220000, 200000))
		with patch.object(Q, "_cac_ct", return_value=[_ct(khan, qr_don_tu=210000, qr_ngan_sach=1000000)]):
			la("đủ mức chỉ nhờ phí giao thì không có quà, đủ bằng tiền bánh thì có", [bool(Q.cho_khach(d, cap_moi=True)) for d in (c, lap(3, phi_ship=20000))], [False, True])
		r = _nhan(a, SDT[1])
		la("khách lẻ quét bill rồi có quà", (r["ok"], frappe.db.get_value(Q.DT, {"don": a}, "khach_goc") or ""), (1, ""))


@ca("v1218 bench: ghi sổ đơn đặt có quà ví: xuất kho đủ món, giá vốn món mua và món quà cùng vào 632, sổ cân, đối soát ra đúng giá vốn thật")
def _ghi_so_ca():
	nen._boc_rieng(_ghi_so, ("Vagabond Settings", "Stock Settings"))()


def _ghi_so():
	from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry

	from vagabond.khung.kiem_that import thu_hach_toan_kho_542 as H

	banh, khan = (H._mon_thu("KT1218-%s-%s" % (x, frappe.generate_hash(length=8))) for x in "BK")
	try:
		ct, kho, _a, _b, tk632 = H._nen("KT1218-")
		frappe.db.set_single_value("Vagabond Settings", "pancake_shop_id", "1218")  # dòng khoá giữ bánh, ca chạy trên Cài đặt trống
		tk_tang = H._tk(ct, "64181", "Chi phí biếu tặng khách hàng", "Expense")
		frappe.db.set_single_value("Vagabond Settings", "tk_chi_phi_qua_tang", tk_tang)  # có khai thì quà kèm đơn mua vẫn vào 632
		for ma, von, gia in ((banh, 40000, 108000), (khan, 25000, 60000)):
			ph = make_stock_entry(item_code=ma, qty=10, company=ct, to_warehouse=kho, rate=von, do_not_save=True)
			H._luu(ph)
			ph.submit()
			frappe.db.set_value("Item", ma, {"standard_rate": gia, "is_sales_item": 1}, update_modified=False)
		with _canh():
			_ct(khan)
			goc = _don(banh)
			la("giá vốn ước theo sổ kho", flt(Q.cap(goc).gia_von_uoc), 25000)
			r = _nhan(goc)
			_goi(Q.chon, SDT[0], ma=r["ma"])
			o = G._dat((banh, 1), bill_phone_number=SDT[0])
			hd = H._hoa_don(ct, banh, 1)
			hd.set("items", [])
			for d in B._dong_hang(C.doc(o["id"]))[0]:
				hd.append("items", d)
			hd.custom_nguon, hd.vgb_pt_thanh_toan = "Facebook", "Tiền mặt"
			hd.custom_pancake_id = hd.custom_pancake_display_id = o["id"]
			hd.save()
			hd.reload()
			hd.flags.ignore_permissions = True
			hd.submit()
			hd.reload()
			gl = H._gl("Sales Invoice", hd.name)
			la("khách trả đúng tiền bánh", round(hd.grand_total), 108000)
			la("xuất kho", {d.item_code: d.actual_qty for d in frappe.get_all("Stock Ledger Entry", filters={"voucher_no": hd.name, "is_cancelled": 0}, fields=["item_code", "actual_qty"])}, {banh: -1, khan: -1})
			la("632 gồm bánh và quà, biếu tặng không phát sinh, sổ cân", (H._so(gl, tk632), H._so(gl, tk_tang), round(sum(d.debit - d.credit for d in gl), 2)), (65000, 0, 0))
			q = Q.cua_don(goc)
			la("đối soát", (Q.soat(q.name), frappe.db.get_value(Q.DT, q.name, ["hoa_don_doi", "don_doi", "gia_von_that", "ngoai_le"])), (T.DA_DUNG, (hd.name, o["id"], 25000, "")))
			la("mã nối hoá đơn", frappe.db.get_value(Q.VC, r["ma"], "hoa_don"), hd.name)
			# Đơn ERP đã có hoá đơn, kế toán hoàn tiền trên hoá đơn: đơn này không còn đủ mức tặng quà.
			la("trước khi hoàn", (Q.nguon(o["id"])["tien"], Q._con_dat(o["id"], 100000)), (108000, True))
			k = frappe.get_doc({"doctype": Q.DT, "ctkm": q.ctkm, "don": o["id"], "ma": "KT1218" + frappe.generate_hash(length=12), "trang_thai": T.CHO_NHAN, "luc": now_datetime(),
				"kiem_luc": add_to_date(now_datetime(), seconds=2), "han_quet": add_days(nowdate(), 9), "muc_don": 100000, "gia_von_uoc": 25000}).insert(ignore_permissions=True)
			la("chưa có gì đổi thì lượt quét không đụng", k.name in Q._can_soat(), False)
			frappe.db.set_value(Q.DT, k.name, "kiem_luc", now_datetime(), update_modified=False)
			_hoan(hd.name, 54000)
			la("hoàn tiền trên hoá đơn: lượt quét tự chọn đúng quyền của đơn ERP", k.name in Q._can_soat(), True)
			la("thu hồi, trả lại ngân sách", (Q.soat(k.name), T.THU_HOI in T.GIU_TIEN), (T.THU_HOI, False))
			la("sau khi hoàn nửa tiền", (Q.nguon(o["id"])["tien"], Q._con_dat(o["id"], 100000), Q._con_dat(o["id"], 50000)), (54000, False, True))
	finally:
		H._tat()
