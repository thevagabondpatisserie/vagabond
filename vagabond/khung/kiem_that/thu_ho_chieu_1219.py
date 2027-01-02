"""v1219 bench: Hộ chiếu bánh (Le Passeport Vagabond, #760 mục 2) chạy trên ERPNext thật.

Đi đúng đường thật: hoá đơn ghi sổ, hoá đơn trả hàng của ERPNext, khách mở trang Thành viên, quà vào Ví, dùng ở đơn kế tiếp.
Dữ liệu GIẢ, cách ly bằng cờ vgb_chi_ctkm; quyền và mã thật chứng minh giữ nguyên."""
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_days, add_to_date, getdate, now_datetime, nowdate

from vagabond import ho_chieu as P
from vagabond import ho_chieu_thuan as H
from vagabond import qua_qr as Q
from vagabond import qua_qr_thuan as T
from vagabond import thanh_vien as tv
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


def _ct(qua, moc=2, **k):
	"""qua: một mã, hoặc danh sách mã để khách tự chọn."""
	return G._ct([], [(q, 1) for q in (qua if isinstance(qua, list) else [qua])], **dict({"ten": "Hộ chiếu kiểm 1219", "tu_them": 0, "cach_ma": "Ma dung mot lan", "hc_che_do": "Tu chay", "hc_moc": moc, "hc_moi_dau": 100000,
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


def _dong(km, kh, vong=1):
	return frappe.db.get_value(Q.DT, {"don": H.khoa(km, kh, vong)}, ["trang_thai", "voucher", "ngoai_le", "name"], as_dict=True) or frappe._dict()


def _co(kh):
	return [(d["co"], d["da_doi"]) for d in (P.cho_trang(kh) or {"duong": []})["duong"]]


@ca("v1219 bench: mỗi 100.000 đ một dấu, cộng dồn qua các hoá đơn thật; món 0 đ, phí giao, bản nháp, trước ngày đếm, kênh sỉ, hàng tặng không tính; đủ dấu thì quà tự vào ví một lần và tự vào đơn kế tiếp")
def _():
	from vagabond import ban_hang

	that, nhom = _that(), _nhom("Banh")
	a, nuoc, khan = _banh("Tarte Thử", nhom), _banh("Trà Thử", nhom), _banh("Khăn Thử 1219", nhom, 60000, 25000)
	kh = _khach(SDT[0])
	with _canh():
		km = _ct(khan)
		_hd(kh, (a, 1, 150000), (khan, 1, 0))
		_hd(kh, (a, 3, 100000), posting_date=add_days(nowdate(), -11), due_date=nowdate())
		_hd(kh, (a, 3, 100000), custom_nguon="Khách sỉ")
		tang = _hd(kh, (a, 3, 100000))
		frappe.db.set_value("Sales Invoice", tang, "vgb_pt_thanh_toan", "Hàng tặng", update_modified=False)
		nhap = frappe.new_doc("Sales Invoice")
		nhap.update(dict(company=_nen()[0], customer=kh, posting_date=nowdate(), due_date=nowdate(), currency="VND", conversion_rate=1))
		nhap.append("items", {"item_code": a, "qty": 1, "rate": 90000})
		nhap.flags.ignore_permissions = True
		HT._luu(nhap)
		_hd(kh, (a, 1, 10000), (ban_hang._item_phi_giao(), 1, 90000))
		t = P.cho_trang(kh)
		d = t["duong"][0]
		la("160.000 đ: một dấu", (d["co"], d["can"], len(d["ngay"]), d["qua"], d["da_doi"], d["moi_dau"], t["cho"]), (1, 2, 1, "1 Khăn Thử 1219", 0, 100000, 0))
		la("chưa đủ thì chưa có quà", (_mo_trang(SDT[0]), dict(_dong(km, kh))), ([], {}))
		_hd(kh, (a, 1, 40000))
		la("cộng dồn đủ 200.000 đ, trang biết để xin quà", P.cho_trang(kh)["cho"], 1)
		moi = _mo_trang(SDT[0])
		la("quà vào ví, mở lại trang không có thêm", (len(moi), _mo_trang(SDT[0]), P.xet(kh), frappe.db.count(Q.VC, {"ctkm": km})), (1, [], [], 1))
		la("trang sang chặng mới", (_co(kh), P.cho_trang(kh)["cho"]), ([(0, 1)], 0))
		la("bấm dùng", B18._goi(Q.chon, SDT[0], ma=moi[0])["ok"], 1)
		ten_ve = lambda: [x["hieu"] for x in tv._vi(kh, getdate(nowdate())) if x["ma"] == moi[0]]  # noqa: E731
		che = frappe.db.get_value(Q.KM, km, "hc_che_do")
		la("vé mang tên hộ chiếu, tắt chương trình thì vé đã phát vẫn giữ tên", (ten_ve(), frappe.db.set_value(Q.KM, km, "hc_che_do", "Tat"), ten_ve(), frappe.db.set_value(Q.KM, km, "hc_che_do", che))[::2], (["passeport"], ["passeport"]))
		o = G._dat((nuoc, 1), bill_phone_number=SDT[0])
		la("món tự vào đơn, không thêm tiền", (G._hang(o), o["total_price_after_sub_discount"]), ([(nuoc, 1), (khan, 1)], 100000))
		la("đối soát", (Q.soat(_dong(km, kh).name), _dong(km, kh).ngoai_le or ""), (T.DA_DUNG, ""))
		la("dùng quà rồi vẫn ở chặng mới, không cấp lại vòng cũ", (_co(kh), P.xet(kh)), ([(0, 1)], []))
	la("quyền, mã thật giữ nguyên", _that(), that)


@ca("v1219 bench: một đơn lớn được nhiều vòng quà, hết ngân sách thì dừng đúng chỗ, thêm ngân sách thì cấp nốt; trả hàng thu hồi vòng cuối trước, vòng đầu còn")
def _():
	nhom = _nhom("Banh")
	a, khan = _banh("Tarte Thử", nhom), _banh("Khăn Thử 1219", nhom, 60000, 40000)
	kh = _khach(SDT[0])
	with _canh():
		km = _ct(khan, qr_ngan_sach=80000)
		hd = _hd(kh, (a, 7, 100000))
		with patch.object(H, "VONG_TOI_DA", 1):
			la("mỗi lượt một vòng thì lượt sau cấp vòng kế tiếp", [len(P.xet(kh)), len(P.xet(kh))], [1, 1])
		la("bảy dấu là ba vòng, ngân sách đủ hai", (len(P.xet(kh)), [_dong(km, kh, v).trang_thai for v in (1, 2, 3)]), (0, [T.DA_NHAN, T.DA_NHAN, None]))
		la("trang không hứa quà đã hết", (_co(kh), P.cho_trang(kh)["cho"], P.cho_trang(kh)["duong"][0]["het"]), ([(2, 2)], 0, 1))
		frappe.db.set_value(Q.KM, km, "qr_ngan_sach", 1000000)
		la("cấp nốt đúng một", (len(P.xet(kh)), P.xet(kh), _dong(km, kh, 3).trang_thai, _co(kh)), (1, [], T.DA_NHAN, [(1, 3)]))
		_tra(hd, 4)
		Q.quet(chi=[])
		la("còn ba dấu: giữ vòng một", [_dong(km, kh, v).trang_thai for v in (1, 2, 3)], [T.DA_NHAN, T.THU_HOI, T.THU_HOI])
		la("trang", _co(kh), [(1, 1)])
		_hd(kh, (a, 1, 100000))
		la("mua thêm đủ vòng hai: một quà, cùng dòng sổ cũ", (len(P.xet(kh)), [_dong(km, kh, v).trang_thai for v in (1, 2, 3)], frappe.db.count(Q.DT, {"ctkm": km})), (1, [T.DA_NHAN, T.DA_NHAN, T.THU_HOI], 3))


@ca("v1219 bench: hoàn tiền làm thiếu dấu thì thu hồi quà chưa dùng, đơn mới không lấy được quà; quà đã dùng mà trả bánh thì ghi ngoại lệ")
def _():
	nhom = _nhom("Banh")
	a, khan = _banh("Tarte Thử", nhom), _banh("Khăn Thử 1219", nhom, 60000, 25000)
	kh, kh2 = _khach(SDT[0]), _khach(SDT[1])
	with _canh():
		km = _ct(khan)
		hd, hd1 = _hd(kh, (a, 2, 100000)), _hd(kh, (a, 1, 100000))
		v1 = P.xet(kh)[0]["ma"]
		B18._hoan(hd, 100000)
		soat = lambda: Q.quet(chi=[]) and None or (_dong(km, kh).trang_thai, B18._vc(v1))  # noqa: E731
		la("hoàn 100.000 đ: còn hai dấu, quà còn", soat(), (T.DA_NHAN, "Chua dung"))
		_tra(hd1)
		B18._goi(Q.chon, SDT[0], ma=v1)
		la("thiếu dấu, chưa kịp soát: đơn mới không lấy được quà", G._hang(G._dat((a, 1), bill_phone_number=SDT[0])), [(a, 1)])
		la("lượt quét tự thu hồi", soat(), (T.THU_HOI, "Da huy"))
		la("trang trở lại một dấu", _co(kh), [(1, 0)])
		# Khách thứ hai dùng quà xong mới trả bánh.
		hd2 = _hd(kh2, (a, 2, 100000))
		v = P.xet(kh2)[0]["ma"]
		B18._goi(Q.chon, SDT[1], ma=v)
		G._dat((a, 1), bill_phone_number=SDT[1])
		Q.quet(chi=[])
		_tra(hd2)
		Q.quet(chi=[])
		d = _dong(km, kh2)
		dung("ngoại lệ: %s" % d.ngoai_le, d.trang_thai == T.DA_DUNG and "không còn đủ hành tinh" in (d.ngoai_le or ""))
		s = Q.so_lieu(km)
		la("số liệu trên phiếu, ghi tên khách chứ không ghi mã trong máy", (s["doi"], s["ngoai_le"], s["cac_le"][0]["don"]), (1, 1, frappe.db.get_value("Customer", kh2, "customer_name")))


@ca("v1219 bench: mô phỏng không ai thấy rồi lên thật khi Tự chạy; đối chứng, chưa đăng nhập, số ở hai hồ sơ, hết ngân sách, khai sai đều không phát")
def _():
	nhom = _nhom("Banh")
	a, khan = _banh("Tarte Thử", nhom), _banh("Khăn Thử 1219", nhom, 60000, 40000)
	ds = [_khach(s) for s in SDT]
	with _canh():
		for k in ds:
			_hd(k, (a, 2, 100000))
		km = _ct(khan, hc_che_do="Mo phong", qr_ngan_sach=40000)
		la("mô phỏng", (P.xet(ds[0]), _dong(km, ds[0]).trang_thai, P.cho_trang(ds[0]), frappe.db.count(Q.VC, {"ctkm": km})), ([], T.MO_PHONG, None, 0))
		frappe.db.set_value(Q.KM, km, "hc_che_do", "Tu chay")
		with patch.object(P, "cac_so_da_xac_minh", lambda: {tv.sdt_chuan(SDT[0])}):
			la("chỉ xét số đã xác minh", P.quet(chi=ds), 1)
		la("lượt quét chỉ cấp cho số đã xác minh, dòng mô phỏng lên thật", [_dong(km, k).trang_thai for k in ds], [T.DA_NHAN, None, None])
		la("hết ngân sách: không phát, không hứa trên trang", (P.xet(ds[1]), P.cho_trang(ds[1])), ([], None))
		la("người đã nhận vẫn thấy", _co(ds[0]), [(0, 1)])
		frappe.db.set_value(Q.KM, km, "qr_ngan_sach", 1000000)
		with patch.object(P.QT, "la_doi_chung", lambda *x: True):
			la("đối chứng", (P.xet(ds[1]), _dong(km, ds[1]).trang_thai, P.cho_trang(ds[1])), ([], T.DOI_CHUNG, None))
		with patch.object(tv, "_khach_cua_so", lambda so: (None, "can_doi_chieu")):
			la("số nằm ở hai hồ sơ", P.xet(ds[2]), [])
		for ten, k in (("không số dấu", {"hc_moc": 0}), ("không số tiền", {"hc_moi_dau": 0}), ("mở cả hai", {"qr_che_do": "Tu chay", "qr_don_tu": 1})):
			E.nem("khai sai: " + ten, lambda: _ct(khan, **k))
		la("tắt thì thôi", (frappe.db.set_value(Q.KM, km, "hc_che_do", "Tat"), P.quet(chi=ds), P.cho_trang(ds[0]))[1:], (0, None))


@ca("v1224 bench: chương trình nhiều món thì không tự phát; khách chọn một món, bấm lại hay đổi món vẫn đúng một quà; ví, đơn đặt, quầy chỉ ra món đã chọn; sửa phiếu sau đó không đổi quà; thu hồi rồi chọn lại được")
def _():
	that, nhom = _that(), _nhom("Banh")
	a, nuoc = _banh("Tarte Thử", nhom), _banh("Trà Thử", nhom)
	q1, q2, q3 = (_banh("Quà Thử %d" % i, nhom, 60000, von) for i, von in ((1, 10000), (2, 25000), (3, 40000)))
	kh, kh2 = _khach(SDT[0]), _khach(SDT[1])
	with _canh():
		km = _ct([q1, q2, q3])
		bam = lambda mon, vong=1, sdt=SDT[0], ct=km: B18._goi(P.chon_qua, sdt, ct=ct, mon=mon, vong=vong)  # noqa: E731
		hd = _hd(kh, (a, 1, 100000))
		d = P.cho_trang(kh)["duong"][0]
		la("trang: ba món, chưa có chuyến để chọn", ([m["ma"] for m in d["mon"]], [m["het"] for m in d["mon"]], d["vong"], d["tu_chon"]), ([q1, q2, q3], [0, 0, 0], 0, 1))
		la("chưa đủ hành tinh thì không nhận được", (bam(q2)["ok"], frappe.db.count(Q.VC, {"ctkm": km})), (0, 0))
		_hd(kh, (a, 2, 100000))
		t = P.cho_trang(kh)
		la("đủ: mở trang và lượt quét đều không tự phát", (t["cho"], t["duong"][0]["vong"], _mo_trang(SDT[0]), P.xet(kh)), (0, 1, [], []))
		la("chưa đăng nhập, sai món, sai chương trình, sai chuyến", [bam(q2, sdt="")["ok"], bam(a)["ly_do"], bam(q2, ct="KHONG CO")["ok"], bam(q2, 2)["ok"], bam(q2, 0)["ok"], bam(q2, sdt=SDT[1])["ok"]], [0, "qua_doi_mon", 0, 0, 0, 0])
		la("không lần nào sinh mã", frappe.db.count(Q.VC, {"ctkm": km}), 0)
		r = bam(q2)
		la("chọn món thứ hai", (r["ok"], r["qua"], frappe.db.get_value(Q.VC, r["ma"], "mon_hua")), (1, "1 Quà Thử 2", '[["%s", 1.0]]' % q2))
		la("bấm lại, đổi món: vẫn quà cũ", [(x["ma"], x["qua"]) for x in (bam(q2), bam(q3))], [(r["ma"], r["qua"])] * 2)
		la("giữ ngân sách theo món đã chọn", (frappe.db.get_value(Q.DT, _dong(km, kh).name, ["gia_von_uoc", "so_mon"]), frappe.db.count(Q.VC, {"ctkm": km}), _co(kh)), ((25000, 1), 1, [(1, 1)]))
		la("vé trong ví", [[m["ten"] for m in x["mon"]] for x in tv._vi(kh, getdate(nowdate())) if x["ma"] == r["ma"]], [["Quà Thử 2"]])
		B18._goi(Q.chon, SDT[0], ma=r["ma"])
		o = G._dat((nuoc, 1), bill_phone_number=SDT[0])
		la("đơn đặt chỉ có món đã chọn", (G._hang(o), o["total_price_after_sub_discount"]), ([(nuoc, 1), (q2, 1)], 100000))
		la("đối soát theo giá vốn món đã chọn", (Q.soat(_dong(km, kh).name), _dong(km, kh).ngoai_le or ""), (T.DA_DUNG, ""))
		# Khách thứ hai: chọn món một, phiếu đổi món sau đó, trả hàng rồi chọn lại món khác.
		hd2 = _hd(kh2, (a, 2, 100000))
		v = bam(q1, sdt=SDT[1])["ma"]
		doc = frappe.get_doc(Q.KM, km)
		doc.dong_mon = [m for m in doc.dong_mon if m.item_code != q1]
		doc.save(ignore_permissions=True)
		from vagabond import khuyen_mai as K

		la("món đã rút khỏi phiếu vẫn là quà của khách", ([(m["item_code"], m["so_luong"]) for m in K.doc_ctkm_cua_ma(km, v)["dong_mon"]], [[m["ten"] for m in x["mon"]] for x in tv._vi(kh2, getdate(nowdate())) if x["ma"] == v]), ([(q1, 1)], [["Quà Thử 1"]]))
		quay = K.tinh([{"item_code": nuoc, "qty": 1, "rate": 100000}], ma=v, khach=kh2)
		la("quầy: mã chỉ tặng món đã chọn", [(x["item_code"], x["qty"]) for x in quay["them_mon"]], [(q1, 1)])
		_tra(hd2)
		Q.quet(chi=[])
		la("trả hàng thì thu hồi", _dong(km, kh2).trang_thai, T.THU_HOI)
		_hd(kh2, (a, 2, 100000))
		la("đủ lại: chờ chọn, cùng dòng sổ", (P.cho_trang(kh2)["duong"][0]["vong"], bam(q3, sdt=SDT[1])["qua"], frappe.db.count(Q.DT, {"ctkm": km})), (1, "1 Quà Thử 3", 2))
		dung("hoá đơn đầu còn nguyên", frappe.db.get_value("Sales Invoice", hd, "docstatus") == 1)
	la("quyền, mã thật giữ nguyên", _that(), that)


@ca("v1224 bench: món vượt ngân sách hiện tạm hết, món rẻ hơn vẫn chọn được; nhiều chuyến chọn từng chuyến; món hết kho bị từ chối; mô phỏng tính theo món đắt nhất; khai trùng món, quá sáu món bị chặn")
def _():
	nhom = _nhom("Banh")
	a = _banh("Tarte Thử", nhom)
	q1, q2, q3 = (_banh("Quà Thử %d" % i, nhom, 60000, von) for i, von in ((1, 10000), (2, 25000), (3, 0)))
	kh, kh2 = _khach(SDT[0]), _khach(SDT[1])
	with _canh():
		km = _ct([q1, q2, q3], qr_ngan_sach=30000)
		bam = lambda mon, vong=1: B18._goi(P.chon_qua, SDT[0], ct=km, mon=mon, vong=vong)  # noqa: E731
		_hd(kh, (a, 6, 100000))
		het = lambda: ([m["het"] for m in P.cho_trang(kh)["duong"][0]["mon"]], P.cho_trang(kh)["duong"][0]["vong"])  # noqa: E731
		la("món chưa biết giá vốn thì tạm hết", (het(), bam(q3)["ly_do"]), (([0, 0, 1], 1), "qua_mon_het"))
		with patch.object(Q, "_du_kho", lambda mon: False):
			la("hết kho", (het()[0], bam(q1)["ly_do"]), ([1, 1, 1], "qua_mon_het"))
		la("chuyến một món 10.000: còn 20.000 thì món 25.000 tạm hết", (bam(q1)["ok"], het(), bam(q2, 2)["ly_do"]), (1, ([0, 1, 1], 2), "qua_mon_het"))
		la("chuyến hai chọn lại món một, chuyến một không sinh thêm", (bam(q1, 2)["ok"], bam(q1, 1)["ma"] == _dong(km, kh, 1).voucher, frappe.db.count(Q.VC, {"ctkm": km})), (1, True, 2))
		la("còn 10.000: chuyến ba, rồi hết hẳn", (bam(q1, 3)["ok"], P.cho_trang(kh)["duong"][0]["het"]), (1, 1))
		_hd(kh2, (a, 2, 100000))
		mp = _ct([q1, q2], hc_che_do="Mo phong")
		P.xet(kh2)
		la("mô phỏng", (frappe.db.get_value(Q.DT, _dong(mp, kh2).name, ["trang_thai", "gia_von_uoc", "cau_qua"]), frappe.db.count(Q.VC, {"ctkm": mp})), ((T.MO_PHONG, 25000, "1 trong 2 món quà"), 0))
		E.nem("khai trùng món", lambda: _ct([q1, q1]))
		E.nem("quá sáu món", lambda: _ct([_banh("Quà Thử", nhom, 60000, 1000) for _i in range(7)]))


@ca("v1224 bench: phiếu sửa số lượng hay rút món sau khi khách nhận thì ví, đơn, quầy vẫn đúng số đã hứa; trần tổng số quà cộng đúng số món từng quyền khi các món khác số lượng")
def _():
	from vagabond import khuyen_mai as K

	nhom = _nhom("Banh")
	a, nuoc, q1, q2 = _banh("Tarte Thử", nhom), _banh("Trà Thử", nhom), _banh("Quà Thử 1", nhom, 60000, 1000), _banh("Quà Thử 2", nhom, 60000, 1000)
	kh = _khach(SDT[0])
	with _canh():
		km = _ct([q1, q2])

		def sl(mon, n):
			doc = frappe.get_doc(Q.KM, km)
			doc.dong_mon = [m for m in doc.dong_mon if m.item_code != mon or n]
			for m in doc.dong_mon:
				if m.item_code == mon:
					m.so_luong = n
			doc.so_qua_toi_da = 4
			doc.save(ignore_permissions=True)

		sl(q1, 3)
		bam = lambda mon, vong: B18._goi(P.chon_qua, SDT[0], ct=km, mon=mon, vong=vong)  # noqa: E731
		_hd(kh, (a, 6, 100000))
		v = bam(q1, 1)["ma"]
		la("ba phần món một rồi một phần món hai là đủ bốn, phần thứ năm không hứa", ([m["het"] for m in P.cho_trang(kh)["duong"][0]["mon"]], bam(q2, 2)["ok"], bam(q2, 3)["ok"], P.cho_trang(kh)["duong"][0]["het"]), ([1, 0], 1, 0, 1))
		doc_vi = lambda: ([[(m["ten"], m["sl"]) for m in x["mon"]] for x in tv._vi(kh, getdate(nowdate())) if x["ma"] == v][0],  # noqa: E731
			[(x["item_code"], x["qty"]) for x in K.tinh([{"item_code": nuoc, "qty": 1, "rate": 100000}], ma=v, khach=kh)["them_mon"]])
		mong = ([("Quà Thử 1", 3)], [(q1, 3)])
		for ten, n in (("giảm còn một", 1), ("tăng lên bốn", 4), ("rút món", 0)):
			sl(q1, n)
			la(ten, doc_vi(), mong)
		B18._goi(Q.chon, SDT[0], ma=v)
		la("đơn đặt vẫn ba phần", G._hang(G._dat((nuoc, 1), bill_phone_number=SDT[0])), [(nuoc, 1), (q1, 3)])


@ca("v1224 bench: chương trình một món cũng giữ đúng món đã hứa khi phiếu đổi quà")
def _():
	nhom = _nhom("Banh")
	a, q1, q2 = _banh("Tarte Thử", nhom), _banh("Quà Thử 1", nhom, 60000, 1000), _banh("Quà Thử 2", nhom, 60000, 1000)
	kh = _khach(SDT[0])
	with _canh():
		km = _ct(q1)
		_hd(kh, (a, 2, 100000))
		v = P.xet(kh)[0]["ma"]
		doc = frappe.get_doc(Q.KM, km)
		doc.dong_mon[0].item_code = q2
		doc.save(ignore_permissions=True)
		B18._goi(Q.chon, SDT[0], ma=v)
		la("đơn có món đã hứa", G._hang(G._dat((a, 1), bill_phone_number=SDT[0])), [(a, 1), (q1, 1)])


@ca("v1224 bench: trần mỗi khách một phần thì đủ hai chuyến cũng chỉ hứa một, cả tự phát, tự chọn lẫn mô phỏng; trang không hứa chuyến mới; phần đầu thu hồi thì được cấp lại")
def _():
	nhom = _nhom("Banh")
	a, q1, q2 = _banh("Tarte Thử", nhom), _banh("Quà Thử 1", nhom, 60000, 1000), _banh("Quà Thử 2", nhom, 60000, 1000)
	kh, kh2 = _khach(SDT[0]), _khach(SDT[1])
	with _canh():
		km = _ct(q1, lan_moi_khach=1)
		hd = _hd(kh, (a, 4, 100000))
		dung("trước khi nhận trang vẫn hiện", P.cho_trang(kh))
		la("tự phát", (len(P.xet(kh)), P.xet(kh), frappe.db.count(Q.VC, {"ctkm": km}), P.cho_trang(kh)), (1, [], 1, None))
		dung("khách khác không bị ảnh hưởng", _hd(kh2, (a, 2, 100000)) and len(P.xet(kh2)) == 1)
		_tra(hd)
		Q.quet(chi=[])
		_hd(kh, (a, 4, 100000))
		la("thu hồi thì cấp lại đúng một phần", (_dong(km, kh).trang_thai, len(P.xet(kh)), P.xet(kh)), (T.THU_HOI, 1, []))
		km = _ct([q1, q2], lan_moi_khach=1)
		bam = lambda vong: B18._goi(P.chon_qua, SDT[0], ct=km, mon=q1, vong=vong)["ok"]  # noqa: E731
		la("tự chọn", (bam(1), bam(2), frappe.db.count(Q.VC, {"ctkm": km})), (1, 0, 1))
		km = _ct(q1, lan_moi_khach=1, hc_che_do="Mo phong")
		P.xet(kh)
		P.xet(kh)
		la("mô phỏng đếm cùng luật", frappe.db.count(Q.DT, {"ctkm": km}), 1)


@ca("v1409 bench: bill quầy vừa thu tiền thì hành tinh chờ hiện ngay mà không sinh quà; tạm tính, chưa chọn cách trả, huỷ, công nợ, đơn không phải quầy, chuyển khoản chưa về tiền thì không; ghi sổ xong thì thành hành tinh thật")
def _():
	from vagabond import ban_hang as B

	that, nhom = _that(), _nhom("Banh")
	a, q1, q2 = _banh("Tarte Thử", nhom), _banh("Quà Thử 1", nhom, 60000, 10000), _banh("Quà Thử 2", nhom, 60000, 10000)
	kh = _khach(SDT[0])
	for pt in ("Tiền mặt", "Chuyển khoản", "Công nợ", "OnePay", "Hàng tặng"):
		if not frappe.db.exists("Mode of Payment", pt):
			frappe.get_doc({"doctype": "Mode of Payment", "mode_of_payment": pt, "type": "General"}).insert(ignore_permissions=True)

	def nhap(tien, **k):
		si = frappe.new_doc("Sales Invoice")
		si.update(dict(dict(company=_nen()[0], customer=kh, posting_date=nowdate(), due_date=nowdate(), currency="VND", conversion_rate=1, ignore_pricing_rule=1,
			custom_nguon="Tại chỗ", vgb_pt_thanh_toan="Tiền mặt"), **k))
		si.append("items", {"item_code": a, "qty": 1, "rate": tien, "price_list_rate": tien})
		si.flags.ignore_permissions = True
		HT._luu(si)
		frappe.db.set_value("Sales Invoice", si.name, dict({"vgb_pt_thanh_toan": "Tiền mặt", "vgb_huy": 0, "vgb_tam_tinh": 0, "custom_nguon": "Tại chỗ"}, **{x: y for x, y in k.items() if x != "vgb_thanh_toan_nhieu"}), update_modified=False)
		return si.name

	with _canh():
		km = _ct([q1, q2], moc=3)
		xem = lambda: (lambda d: (d["co"], d["cho_ghi"], d["vong"]))(P.cho_trang(kh)["duong"][0])  # noqa: E731
		_hd(kh, (a, 1, 150000))
		la("chưa có bill chờ", xem(), (1, 0, 0))
		for k in ({"vgb_tam_tinh": 1}, {"vgb_pt_thanh_toan": ""}, {"vgb_huy": 1}, {"vgb_pt_thanh_toan": "Công nợ"}, {"vgb_pt_thanh_toan": "Hàng tặng"}, {"custom_nguon": "GrabFood"}, {"custom_nguon": "Pancake"}):
			nhap(200000, **k)
			la("không hiện khi %s" % k, xem(), (1, 0, 0))
		ck = nhap(50000, vgb_pt_thanh_toan="Chuyển khoản")
		la("chuyển khoản chưa về tiền", xem(), (1, 0, 0))
		with patch.object(B, "_sepay_cho_bill", lambda si: {"nhan": 50000 if si.name == ck else 0, "gd": []}):
			la("tiền về đủ: cộng cùng phần lẻ thành một", xem(), (1, 1, 0))
			hd = nhap(100000)
			la("đủ ba nhưng hai còn chờ: chưa mở chọn quà", xem(), (1, 2, 0))
			la("bấm thẳng vào máy chủ cũng không ra quà", (B18._goi(P.chon_qua, SDT[0], ct=km, mon=q1, vong=1)["ok"], P.xet(kh), frappe.db.count(Q.VC, {"ctkm": km}), frappe.db.count(Q.DT, {"ctkm": km})), (0, [], 0, 0))
			frappe.db.set_value("Sales Invoice", hd, "vgb_huy", 1, update_modified=False)
			la("huỷ bill thì mất", xem(), (1, 1, 0))
		# Bill chia nhiều cách trả: ô phương thức chỉ mang dòng lớn nhất (Codex #1505).
		chia = lambda *d: nhap(100000, vgb_thanh_toan_nhieu=[{"pt": p, "so_tien": t} for p, t in d])  # noqa: E731
		tien = {}
		with patch.object(B, "_sepay_cho_bill", lambda si: {"nhan": tien.get(si.name, 0), "gd": []}):
			la("trước khi có bill chia", xem(), (1, 0, 0))
			chia(("Tiền mặt", 60000), ("Công nợ", 40000))
			la("còn một phần công nợ", xem(), (1, 0, 0))
			hai = chia(("Tiền mặt", 60000), ("Chuyển khoản", 40000))
			la("phần chuyển khoản chưa về", xem(), (1, 0, 0))
			tien[hai] = 39000
			la("về thiếu", xem(), (1, 0, 0))
			tien[hai] = 40000
			la("về đủ phần chuyển khoản", xem(), (1, 1, 0))
			frappe.db.set_value("Sales Invoice", hai, "vgb_huy", 1, update_modified=False)
			chia(("Tiền mặt", 60000), ("OnePay", 40000))
			la("tiền mặt và OnePay", xem(), (1, 1, 0))
			frappe.db.set_value("Sales Invoice", frappe.get_all("Sales Invoice", filters={"customer": kh, "docstatus": 0}, order_by="creation desc", limit=1, pluck="name")[0], "vgb_huy", 1, update_modified=False)
		with patch.object(P, "_cho_ghi", side_effect=ValueError("giả")):
			la("đọc bill chờ hỏng thì hành tinh thật vẫn hiện", xem(), (1, 0, 0))
		_hd(kh, (a, 1, 150000))
		la("ghi sổ đủ ba thì mới mở chọn quà", xem(), (3, 0, 1))
	la("quyền, mã thật giữ nguyên", _that(), that)
