"""v1219 bench: Hộ chiếu bánh (Le Passeport Vagabond, #760 mục 2) chạy trên ERPNext thật.

Đi đúng đường thật: hoá đơn ghi sổ, hoá đơn trả hàng của ERPNext, khách mở trang Thành viên, quà vào Ví, dùng ở đơn kế tiếp.
Dữ liệu GIẢ, cách ly bằng cờ vgb_chi_ctkm; quyền và mã thật chứng minh giữ nguyên."""
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_days, add_to_date, flt, getdate, now_datetime, nowdate

from vagabond import ho_chieu as P
from vagabond import ho_chieu_thuan as H
from vagabond import qua_qr as Q
from vagabond import qua_qr_thuan as T
from vagabond import thanh_vien as tv
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that import thu_hach_toan_kho_542 as HT
from vagabond.khung.kiem_that import thu_qua_qr_1218 as B18
from vagabond.khung.kiem_that import thu_qua_tang_1161 as G
from vagabond.khung.kiem_that import thu_so_don_erp_965 as E
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen

SDT = ("0900012191", "0900012192", "0900012193")


def _nhom(ten):
	g = "KT1219 %s %s" % (ten, frappe.generate_hash(length=6))
	HT._luu(frappe.get_doc({"doctype": "Item Group", "item_group_name": g, "is_group": 0,
		"parent_item_group": frappe.db.get_value("Item Group", {"is_group": 1}, "name")}))
	return g


def _banh(ten, nhom, gia=100000, von=0):
	ma = B18._mon("KT1219-%s" % frappe.generate_hash(length=8), ten, gia)
	frappe.db.set_value("Item", ma, {"item_group": nhom, "last_purchase_rate": von}, update_modified=False)
	return ma


def _khach(sdt):
	ma, ly = tv._khach_hoac_tao(sdt)
	dung("hồ sơ khách thử: %s" % ly, ma)
	return ma


def _hd(khach, *mon, **k):
	"""Hoá đơn đã ghi sổ. mon: (mã, số, đơn giá)."""
	hd = frappe.new_doc("Sales Invoice")
	hd.update(dict(dict(company=_nen()[0], customer=khach, posting_date=nowdate(), due_date=nowdate(), currency="VND", conversion_rate=1, ignore_pricing_rule=1,
		custom_nguon="Tại chỗ", set_posting_time=1), **k))
	for ma, sl, gia in mon:
		hd.append("items", {"item_code": ma, "qty": sl, "rate": gia, "price_list_rate": gia})
	hd.flags.ignore_permissions = True
	HT._luu(hd)
	hd.reload()
	hd.flags.ignore_permissions = True
	hd.submit()
	return hd.name


def _tra(hd, sl=None):
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_sales_return

	r = make_sales_return(hd)
	if sl:
		r.items[0].qty = -sl
	r.flags.ignore_permissions = True
	HT._luu(r)
	r.reload()
	r.flags.ignore_permissions = True
	r.submit()
	# Mốc giây của hoá đơn trả phải sau lần soát trước, như ngoài đời.
	frappe.db.set_value("Sales Invoice", r.name, "modified", add_to_date(now_datetime(), seconds=5), update_modified=False)
	return r


def _ct(qua, nhom, moc=2, **k):
	return G._ct([], [(qua, 1)], **dict({"ten": "Hộ chiếu kiểm 1219", "tu_them": 0, "cach_ma": "Ma dung mot lan", "hc_che_do": "Tu chay", "hc_moc": moc, "hc_nhom": nhom,
		"hc_tu_ngay": add_days(nowdate(), -10), "qr_ngan_sach": 1000000, "qr_doi_chung": 0, "vi_han_ngay": 7}, **k))


@contextmanager
def _canh():
	"""Không cho lưu hoá đơn kéo theo việc nền của khách thật."""
	with B18._canh():
		yield


def _that():
	return [tuple(frappe.db.sql("select count(*), max(modified) from `tab%s` where ctkm not in (select name from `tabVagabond CTKM` where ten like %%s)" % dt, ("%kiểm 1219%",))[0])
		for dt in (Q.DT, Q.VC)]


def _mo_trang(sdt):
	return [m["ma"] for m in B18._goi(tv.cap_vi_tv, sdt)["moi"]]


def _dong(km, kh):
	return frappe.db.get_value(Q.DT, {"don": H.khoa(km, kh)}, ["trang_thai", "voucher", "ngoai_le", "name"], as_dict=True) or frappe._dict()


@ca("v1219 bench: dấu đếm từ hoá đơn thật: khác cỡ, mua lặp một dấu; ngoài bộ sưu tập, món 0 đ, bản nháp, trước ngày đếm, kênh sỉ không tính; đủ mốc thì quà tự vào ví một lần và tự vào đơn kế tiếp")
def _():
	that, nhom, khac = _that(), _nhom("Banh"), _nhom("Khac")
	a12, a16, b, c = (_banh(t, nhom) for t in ("Tarte Thử, size 12cm", "Tarte Thử, size 16cm", "Croissant Thử", "Babka Thử"))
	nuoc, khan = _banh("Trà Thử", khac), _banh("Khăn Thử 1219", khac, 60000, 25000)
	kh = _khach(SDT[0])
	with _canh():
		km = _ct(khan, nhom)
		_hd(kh, (a12, 1, 100000), (nuoc, 2, 50000))
		_hd(kh, (a16, 1, 150000), (b, 1, 0))
		_hd(kh, (c, 1, 90000), posting_date=add_days(nowdate(), -11), due_date=nowdate())
		_hd(kh, (c, 1, 90000), custom_nguon="Khách sỉ")
		nhap = frappe.new_doc("Sales Invoice")
		nhap.update(dict(company=_nen()[0], customer=kh, posting_date=nowdate(), due_date=nowdate(), currency="VND", conversion_rate=1))
		nhap.append("items", {"item_code": b, "qty": 1, "rate": 90000})
		nhap.flags.ignore_permissions = True
		HT._luu(nhap)
		t = P.cho_trang(kh)
		la("một dấu, thiếu một", ([d["ten"] for d in t["dau"]], t["moc"], t["cho"]), (["Tarte Thử"], [{"can": 2, "co": 1, "qua": "1 Khăn Thử 1219", "xong": 0}], 0))
		la("chưa đủ thì chưa có quà", (_mo_trang(SDT[0]), dict(_dong(km, kh))), ([], {}))
		_hd(kh, (b, 1, 90000))
		la("đủ dấu, trang biết để xin quà", P.cho_trang(kh)["cho"], 1)
		moi = _mo_trang(SDT[0])
		la("quà vào ví, mở lại trang không có thêm", (len(moi), _mo_trang(SDT[0]), P.xet(kh), frappe.db.count(Q.VC, {"ctkm": km})), (1, [], [], 1))
		la("trang ghi đã nhận", [m["xong"] for m in P.cho_trang(kh)["moc"]], [1])
		_hd(kh, (c, 1, 90000))
		la("thêm loại thứ ba không cấp lại mốc cũ", P.xet(kh), [])
		la("bấm dùng", B18._goi(Q.chon, SDT[0], ma=moi[0])["ok"], 1)
		ten_ve = lambda: [x["hieu"] for x in tv._vi(kh, getdate(nowdate())) if x["ma"] == moi[0]]
		che = frappe.db.get_value(Q.KM, km, "hc_che_do")
		la("vé mang tên hộ chiếu, tắt chương trình thì vé đã phát vẫn giữ tên", (ten_ve(), frappe.db.set_value(Q.KM, km, "hc_che_do", "Tat"), ten_ve(), frappe.db.set_value(Q.KM, km, "hc_che_do", che))[::2], (["passeport"], ["passeport"]))
		o = G._dat((nuoc, 1), bill_phone_number=SDT[0])
		la("món tự vào đơn, không thêm tiền", (G._hang(o), o["total_price_after_sub_discount"]), ([(nuoc, 1), (khan, 1)], 100000))
		la("đối soát", (Q.soat(_dong(km, kh).name), _dong(km, kh).ngoai_le or ""), (T.DA_DUNG, ""))
	la("quyền, mã thật giữ nguyên", _that(), that)


@ca("v1219 bench: trả một phần còn dấu, trả hết mất dấu thì thu hồi quà chưa dùng, mua lại đủ thì có lại trên cùng dòng; quà đã dùng mà trả bánh thì ghi ngoại lệ")
def _():
	nhom = _nhom("Banh")
	a, b = _banh("Tarte Thử", nhom), _banh("Croissant Thử", nhom)
	khan = _banh("Khăn Thử 1219", _nhom("Khac"), 60000, 25000)
	kh, kh2 = _khach(SDT[0]), _khach(SDT[1])
	with _canh():
		km = _ct(khan, nhom)
		_hd(kh, (a, 1, 100000))
		hd = _hd(kh, (b, 3, 90000))
		v1 = P.xet(kh)[0]["ma"]
		_tra(hd, 1)
		soat = lambda: Q.quet(chi=[]) and None or (_dong(km, kh).trang_thai, B18._vc(v1))  # noqa: E731
		la("trả một phần: còn dấu, quà còn", soat(), (T.DA_NHAN, "Chua dung"))
		_tra(hd)
		B18._goi(Q.chon, SDT[0], ma=v1)
		la("trả hết, chưa kịp soát: đơn mới không lấy được quà", G._hang(G._dat((a, 1), bill_phone_number=SDT[0])), [(a, 1)])
		la("trả hết: lượt quét tự thu hồi", soat(), (T.THU_HOI, "Da huy"))
		la("trang trở lại thiếu một dấu", [(m["co"], m["xong"]) for m in P.cho_trang(kh)["moc"]], [(1, 0)])
		_hd(kh, (b, 1, 90000))
		v2 = P.xet(kh)
		la("mua lại: một quà mới, cùng một dòng sổ", (len(v2), _dong(km, kh).trang_thai, frappe.db.count(Q.DT, {"ctkm": km}), P.xet(kh)), (1, T.DA_NHAN, 1, []))
		# Khách thứ hai dùng quà xong mới trả bánh.
		_hd(kh2, (a, 1, 100000))
		hd2 = _hd(kh2, (b, 1, 90000))
		v = P.xet(kh2)[0]["ma"]
		B18._goi(Q.chon, SDT[1], ma=v)
		G._dat((a, 1), bill_phone_number=SDT[1])
		Q.quet(chi=[])
		_tra(hd2)
		Q.quet(chi=[])
		d = _dong(km, kh2)
		dung("ngoại lệ: %s" % d.ngoai_le, d.trang_thai == T.DA_DUNG and "không còn đủ dấu" in (d.ngoai_le or ""))
		s = Q.so_lieu(km)
		la("số liệu trên phiếu, ghi tên khách chứ không ghi mã trong máy", (s["doi"], s["ngoai_le"], s["cac_le"][0]["don"]), (1, 1, frappe.db.get_value("Customer", kh2, "customer_name")))


@ca("v1219 bench: mô phỏng không ai thấy rồi lên thật khi Tự chạy; đối chứng, chưa đăng nhập, số ở hai hồ sơ, hết ngân sách, khai sai đều không phát; hai mốc hai quà")
def _():
	nhom = _nhom("Banh")
	a, b = _banh("Tarte Thử", nhom), _banh("Croissant Thử", nhom)
	khac = _nhom("Khac")
	khan, banh_qua = _banh("Khăn Thử 1219", khac, 60000, 40000), _banh("Ly Thử 1219", khac, 60000, 40000)
	ds = [_khach(s) for s in SDT]
	with _canh():
		for k in ds:
			_hd(k, (a, 1, 100000), (b, 1, 90000))
		km = _ct(khan, nhom, hc_che_do="Mo phong", qr_ngan_sach=40000)
		la("mô phỏng", (P.xet(ds[0]), _dong(km, ds[0]).trang_thai, P.cho_trang(ds[0]), frappe.db.count(Q.VC, {"ctkm": km})), ([], T.MO_PHONG, None, 0))
		frappe.db.set_value(Q.KM, km, "hc_che_do", "Tu chay")
		with patch.object(P, "cac_so_da_xac_minh", lambda: {tv.sdt_chuan(SDT[0])}):
			la("chỉ xét số đã xác minh", P.quet(chi=ds), 1)
		la("lượt quét chỉ cấp cho số đã xác minh, dòng mô phỏng lên thật", [_dong(km, k).trang_thai for k in ds], [T.DA_NHAN, None, None])
		la("hết ngân sách: không phát, không hứa trên trang", (P.xet(ds[1]), P.cho_trang(ds[1])), ([], None))
		la("người đã nhận vẫn thấy", P.cho_trang(ds[0])["moc"][0]["xong"], 1)
		frappe.db.set_value(Q.KM, km, "qr_ngan_sach", 1000000)
		with patch.object(P.QT, "la_doi_chung", lambda *x: True):
			la("đối chứng", (P.xet(ds[1]), _dong(km, ds[1]).trang_thai, P.cho_trang(ds[1])), ([], T.DOI_CHUNG, None))
		km2 = _ct(banh_qua, nhom, moc=1)
		la("mốc thấp hơn là chương trình riêng", (len(P.xet(ds[0])), P.xet(ds[0]), _dong(km2, ds[0]).trang_thai, [(m["can"], m["xong"]) for m in P.cho_trang(ds[0])["moc"]]),
			(1, [], T.DA_NHAN, [(1, 1), (2, 1)]))
		with patch.object(tv, "_khach_cua_so", lambda so: (None, "can_doi_chieu")):
			la("số nằm ở hai hồ sơ", P.xet(ds[2]), [])
		for ten, k in (("không mốc", {"hc_moc": 0}), ("không nhóm", {"hc_nhom": ""}), ("nhóm lạ", {"hc_nhom": "Nhóm Không Có"}), ("mở cả hai", {"qr_che_do": "Tu chay", "qr_don_tu": 1})):
			E.nem("khai sai: " + ten, lambda: _ct(khan, nhom, **k))
		la("tắt thì thôi", (frappe.db.set_value(Q.KM, km2, "hc_che_do", "Tat"), frappe.db.set_value(Q.KM, km, "hc_che_do", "Tat"), P.quet(chi=ds), P.cho_trang(ds[0]))[2:], (0, None))



@ca("v1219 bench: bánh được tặng ở quầy không đóng thêm dấu")
def _():
	from vagabond import ban_hang as B

	nhom = _nhom("Banh")
	a, b, c, d = (_banh(t, nhom, 100000, 30000) for t in ("Tarte Thử", "Croissant Thử", "Babka Thử", "Entremet Thử"))
	kh, quay = _khach(SDT[0]), B18._quay()
	with _canh(), patch.object(B, "_cong_ty", return_value=_nen()[0]):
		km = _ct(c, nhom)
		_hd(kh, (a, 1, 100000), (b, 1, 100000))
		v = P.xet(kh)[0]["ma"]
		B18._goi(Q.chon, SDT[0], ma=v)
		gio = [{"item_code": d, "qty": 1, "rate": 100000}, {"item_code": c, "qty": 1, "rate": 100000}]
		r = B.tao_don_tay(nguon="Tại chỗ", quay=quay, items=frappe.as_json(gio), khach_ma=kh, ma_voucher=v, pt="Tiền mặt", ma_don="KT1219" + frappe.generate_hash(length=6))
		nen._DA_TAO.append(("Sales Invoice", r["name"]))
		la("khách trả đúng một bánh", flt(r["grand_total"]), 100000)
		frappe.db.set_value("Sales Invoice", r["name"], "docstatus", 1, update_modified=False)  # chỉ xét phép đếm dấu, không ghi sổ
		try:
			dem = lambda: sorted(x["ten"] for x in P.dau(kh, frappe.get_doc(Q.KM, km)))  # noqa: E731
			la("dấu", dem(), ["Croissant Thử", "Entremet Thử", "Tarte Thử"])
			frappe.db.sql("update `tabVagabond CTKM Mon` set item_code = %s where parent = %s and vai_tro != 'Dieu kien'", (d, km))
			la("chương trình đổi món quà: bánh từng được tặng vẫn không có dấu, bánh đã mua không mất dấu", dem(), ["Croissant Thử", "Entremet Thử", "Tarte Thử"])
		finally:
			frappe.db.set_value("Sales Invoice", r["name"], "docstatus", 0, update_modified=False)


@ca("v1219 bench: hoàn một phần tiền thì khách giữ bánh nên còn dấu, hoàn hết thì mất; hoá đơn Hàng tặng không có dấu, kể cả khi có hoá đơn trả của nó")
def _():
	nhom = _nhom("Banh")
	ds = [_banh("%s Thử" % t, nhom) for t in ("Tarte", "Babka", "Croissant", "Entremet")]
	kh = _khach(SDT[0])
	with _canh():
		km = frappe.get_doc(Q.KM, _ct(ds[0], nhom, moc=9))
		hd = [_hd(kh, (m, 2, 100000)) for m in ds]
		dem = lambda: sorted(d["ten"] for d in P.dau(kh, km))  # noqa: E731
		la("bốn hoá đơn mua", len(dem()), 4)
		B18._hoan(hd[1], 100000)
		B18._hoan(hd[2], 200000)
		la("hoàn nửa tiền còn dấu, hoàn hết thì mất", dem(), ["Babka Thử", "Entremet Thử", "Tarte Thử"])
		_tra(hd[3], 1)
		frappe.db.set_value("Sales Invoice", hd[3], "vgb_pt_thanh_toan", "Hàng tặng", update_modified=False)
		la("hàng tặng, trả một phần", dem(), ["Babka Thử", "Tarte Thử"])
