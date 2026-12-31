"""v1220 bench: nhắc sinh nhật nhiều mốc và gợi ý bánh (#760 mục 3) trên ERPNext thật.

Zalo luôn bị chặn bằng hàm giả: ca nào cũng đếm số lần gọi gửi. Dữ liệu GIẢ; quét chỉ nhận danh sách khách của ca; cấu hình kịch bản
và sổ tin của khách thật chứng minh giữ nguyên."""
from contextlib import contextmanager
from datetime import datetime, timedelta
from unittest.mock import patch

import frappe
from frappe.utils import add_days, getdate, nowdate

from vagabond import nhac_sinh_nhat as N
from vagabond import nhac_sinh_nhat_thuan as T
from vagabond import thanh_vien as tv
from vagabond import zalo_kich_ban as Z
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that import thu_so_don_erp_965 as E
from vagabond.khung.kiem_that.nen import ca, dung, la

SDT = ("0900012201", "0900012202", "0900012203", "0900012204")
CO = ("bat", "mo_phong", "cac_moc", "so_ngay", "doi_chung", "ma_mau", "mau_trang_thai", "mau_tham_so", "mau_kiem_luc", "gio_tu", "gio_den", "tran_ngay", "quet_ngay", "ket_qua_luot")


def _khach(sdt, con, **hs):
	"""Khách giả có sinh nhật `con` ngày nữa, đã đồng ý nhận tin."""
	ma, ly = tv._khach_hoac_tao(sdt)
	dung("hồ sơ khách thử: %s" % ly, ma)
	d = getdate(add_days(nowdate(), con))
	frappe.db.set_value("Customer", ma, "vgb_sinh_nhat", "%d-%02d-%02d" % (1992, d.month, d.day), update_modified=False)
	from vagabond import crm

	crm._ho_so(ma, tao=True)
	frappe.db.set_value("Vagabond Ho So CRM", ma, dict({"sdt": sdt, "dy_zalo": "Đồng ý", "khong_quang_cao": 0, "kenh_nhac_sn": ""}, **hs), update_modified=False)
	return ma


def _ton(ma="KT1220-16", con=5, ngay=None):
	"""Danh mục giả đúng dạng in_san_web.danh_muc: một bánh, còn `con` chiếc mỗi ngày hôm nay và ba ngày tới, và các ngày xa."""
	dm = {"cakes": [{"k": "Bánh Kiểm 1220", "img": "", "sizes": [{"cm": 16, "p": 880000, "id": ma}]}], "hom_nay": {ma: con}, "truoc": {ma: con}, "rf": {}, "mai": {ma: con}, "xa": {ma: con},
		"dbt": set(), "chi_hien": True, "co_truoc": True, "nhan_xa": {ma: {}} if con else {}, "xa_thang": {ma: None}, "mo_xa": {"den": add_days(nowdate(), 40), "tran": 5}}
	return dm, {"san_pham": {}}


@contextmanager
def _canh(con=5, **c):
	"""Cấu hình riêng của ca, 9 giờ sáng, không gọi mạng. Trả danh sách tin đã 'gửi'."""
	goi = []
	Z._dam_bao()
	cu = frappe.db.get_value(Z.DT_KB, N.MA, list(CO), as_dict=True)
	frappe.db.set_value(Z.DT_KB, N.MA, dict({"bat": 0, "mo_phong": 0, "cac_moc": "14, 7, 3, 0", "doi_chung": 0, "ma_mau": "900001", "mau_trang_thai": "ENABLE", "mau_kiem_luc": nowdate() + " 09:00:00",
		"mau_tham_so": frappe.as_json([{"name": n, "type": "STRING", "maxLength": 60, "require": True} for n in ("ten_khach", "ten_dip", "ngay_sinh_nhat", "so_ngay_con", "goi_y_banh")]),
		"gio_tu": 8, "gio_den": 20, "tran_ngay": 300, "quet_ngay": None}, **c), update_modified=False)

	def gui(cfg, sdt, mau, data, dau):
		goi.append((sdt[-9:], data, dau))
		return {"error": 0, "data": {"msg_id": "KT1220"}}
	bay = datetime.combine(getdate(nowdate()), datetime.min.time()) + timedelta(hours=9)
	kb = tuple(k for k in Z.KICH_BAN if k["ma"] == N.MA)
	with patch.object(Z, "_gui_mau", gui), patch.object(Z, "kiem_mau", lambda ma: Z._cau_hinh(ma)), patch.object(Z, "_bay_gio", lambda: bay), \
			patch.object(Z, "KICH_BAN", kb), patch.object(N, "_ton", lambda: _ton(con=con)), patch.object(Z, "_cfg", lambda: {}):
		try:
			yield goi
		finally:
			frappe.db.set_value(Z.DT_KB, N.MA, dict(cu), update_modified=False)


def _tin(kh):
	return [(r.khoa.replace(kh, "K"), r.trang_thai) for r in frappe.get_all(Z.DT_TIN, filters={"khach": kh, "kich_ban": N.MA}, fields=["khoa", "trang_thai"], order_by="creation, khoa")]


def _loi(kh):
	return frappe.get_all(Z.DT_TIN, filters={"khach": kh, "kich_ban": N.MA}, pluck="loi", order_by="creation desc", limit=1)[0]


def _gui(ds):
	"""Chạy việc gửi thật, chỉ trên dòng của ca. Câu bỏ tin quá hạn của việc gửi chạy trên cả bảng nên đẩy hạn ra rất xa: tin ngoài ca không bị đụng."""
	goc = frappe.db.get_all

	def loc(dt, *a, **k):
		if dt == Z.DT_TIN:
			k["filters"] = dict(k.get("filters") or {}, khach=["in", list(ds)])
		return goc(dt, *a, **k)
	with patch.object(frappe.db, "get_all", loc), patch.object(Z, "CHO_TOI_DA_GIO", 200000):
		return Z.gui_hang_doi()


def _that(ds):
	return frappe.db.sql("select count(*), ifnull(sum(crc32(concat_ws('|', name, trang_thai, ifnull(loi, ''), ifnull(luc_gui, ''), modified))), 0) from `tabVagabond Tin Zalo Khach` where ifnull(khach, '') not in %s", (tuple(ds) or ("",),))[0]


@ca("v1220 bench: mô phỏng ghi sẽ nhắc ai và vì sao không, KHÔNG gửi; bật thật thì gửi một tin mỗi mốc, chạy lại không trùng, đủ tham số mẫu")
def _():
	a, b, c, d = _khach(SDT[0], 14), _khach(SDT[1], 6), _khach(SDT[2], 14, kenh_nhac_sn=T.KENH_TAT), _khach(SDT[3], 10)
	ds, nay = [a, b, c, d], getdate(nowdate())
	ngoai = Z.khoa_tin(N.MA, "NGOAI-CA-1220", moc=2020)  # như một tin thật đang chờ đã quá hạn của khách ngoài ca
	Z._dam_bao()
	Z._ghi_cho(N.MA, ngoai, a)
	frappe.db.sql("update `tabVagabond Tin Zalo Khach` set khach = null, creation = '2020-01-01 08:00:00' where khoa = %s", (ngoai,))
	that, nam = _that(ds), lambda n: getdate(add_days(nowdate(), n)).year
	with _canh(mo_phong=1) as goi:
		la("quét mô phỏng: đúng mốc 14, mốc 7 lỡ một ngày được bù", N.quet(nay, ds), 2)
		la("chạy lại không ghi thêm", N.quet(nay, ds), 0)
		la("sổ", [_tin(k) for k in ds], [[("MP:nhac_sinh_nhat:K:14:%d" % nam(14), "Mô phỏng")], [("MP:nhac_sinh_nhat:K:7:%d" % nam(6), "Mô phỏng")], [], []])
		dung("nói rõ sẽ nhắc và bánh nào: %s" % _loi(a), "Sẽ nhắc qua Zalo, còn 14 ngày" in _loi(a) and "Bánh Kiểm 1220" in _loi(a))
		_gui(ds)
		la("mô phỏng không gọi Zalo", goi, [])
		la("số trên thẻ", {k: v for k, v in N.cho_the(Z._cau_hinh(N.MA)).items() if k in ("nac", "moc")}, {"nac": "mo_phong", "moc": "14, 7, 3, 0"})
	with _canh(bat=1, mo_phong=1) as goi:
		la("lên thật: dòng mô phỏng không chặn", (N.quet(nay, ds), N.quet(nay, ds)), (2, 0))
		_gui(ds)
		_gui(ds)
		la("mỗi khách một tin", sorted(g[0] for g in goi), [SDT[0][1:], SDT[1][1:]])
		x = [g for g in goi if g[0] == SDT[0][1:]][0][1]
		la("tham số", (x["ngay_sinh_nhat"], x["so_ngay_con"], x["goi_y_banh"]), (Z.ngay_vn(add_days(nay, 14)), "14", "Bánh Kiểm 1220"))
		la("tắt thì không quét", (frappe.db.set_value(Z.DT_KB, N.MA, {"bat": 0, "mo_phong": 0}), N.quet(nay, ds))[1], 0)
	la("sổ tin ngoài ca giữ nguyên, kể cả tin đang chờ đã quá hạn", (_that(ds), frappe.db.get_value(Z.DT_TIN, {"khoa": ngoai}, "trang_thai")), (that, Z.TT_CHO))


def _don(loai, kh, sdt, ngay):
	"""Một đơn của khách trên từng kênh. Trả (doctype, tên, ô trạng thái, giá trị huỷ)."""
	if loai == "so":
		d = frappe.get_doc({"doctype": "Vagabond So Don", "trang_thai": 1, "ten_khach": "Khách Giả", "sdt": sdt, "giao_luc": "%s 10:00:00" % ngay, "du_lieu": "{}"})
		d.name = "KT1220-" + frappe.generate_hash(length=8)
		d.db_insert()
		return d.doctype, d.name, "trang_thai", 6
	if loai == "web":
		d = frappe.get_doc({"doctype": "Vagabond Don Web", "trang_thai": "Da nhan", "ho_ten": "Khách Giả", "dien_thoai": sdt, "ngay_nhan": "%s 09:00:00" % ngay, "snapshot": "{}"})
		d.name = "KT1220-" + frappe.generate_hash(length=8)
		d.db_insert()
		return d.doctype, d.name, "trang_thai", "Da huy"
	if loai == "vd":
		d = frappe.get_doc({"doctype": "Van Don", "trang_thai": "Chờ giao", "khach": "Khách Giả", "sdt": "0900099999", "sdt_dat": sdt, "ngay_giao": ngay})
		d.name = "KT1220-" + frappe.generate_hash(length=8)
		d.db_insert()
		return d.doctype, d.name, "trang_thai", "Huỷ"
	from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen

	d = frappe.get_doc({"doctype": "Sales Order", "customer": kh, "company": _nen()[0], "transaction_date": nowdate(), "delivery_date": ngay, "docstatus": 1, "status": "To Deliver and Bill"})
	d.name = "KT1220-" + frappe.generate_hash(length=8)
	d.db_insert()
	return d.doctype, d.name, "status", "Cancelled"


@ca("v1220 bench: đã đặt qua sổ đơn, web, vận đơn hay đơn đặt trước thì dừng, kể cả đặt SAU lúc xếp hàng; huỷ đơn thì mốc sau nhắc lại; là người NHẬN thì không tính")
def _():
	nay = getdate(nowdate())
	kh = _khach(SDT[0], 7)
	dip = getdate(add_days(nay, 7))
	with _canh(bat=1) as goi:
		for loai in ("so", "web", "vd", "dat"):
			la("%s: đầu chưa có đơn" % loai, N.da_dat(kh, SDT[0], dip), "")
			dt, ten, o, huy = _don(loai, kh, SDT[0], add_days(dip, -1))
			dung("%s: có đơn: %s" % (loai, N.da_dat(kh, "84" + SDT[0][1:], dip)), Z.ngay_vn(add_days(dip, -1)) in N.da_dat(kh, "84" + SDT[0][1:], dip))
			la("%s: đơn không thuộc dịp" % loai, N.da_dat(kh, SDT[0], getdate(add_days(dip, 20))), "")
			frappe.db.set_value(dt, ten, o, huy, update_modified=False)
			la("%s: huỷ thì hết tính" % loai, N.da_dat(kh, SDT[0], dip), "")
		la("xếp hàng khi chưa đặt", (N.quet(nay, [kh]), _tin(kh)[-1][1]), (1, "Chờ gửi"))
		dt, ten, o, huy = _don("web", kh, SDT[0], dip)
		_gui([kh])
		la("đặt sau lúc xếp hàng: không gửi", (goi, _tin(kh)[-1][1]), ([], "Bỏ qua"))
		dung("lý do: %s" % _loi(kh), "đã đặt bánh cho dịp này: đơn web" in _loi(kh))
		la("mốc 3: đã đặt thì ghi bỏ qua ngay lúc quét", (N.quet(getdate(add_days(nay, 4)), [kh]), _tin(kh)[-1][1]), (1, "Bỏ qua"))
		frappe.db.set_value(dt, ten, o, huy, update_modified=False)
		la("huỷ đơn: mốc đúng ngày nhắc lại", (N.quet(dip, [kh]), sorted(_tin(kh))[0][1]), (1, "Chờ gửi"))
	nhan = _khach(SDT[1], 7)
	d = frappe.get_doc({"doctype": "Van Don", "trang_thai": "Chờ giao", "khach": "Khách Giả", "sdt": SDT[1], "sdt_dat": SDT[0], "sdt_nhan": SDT[1], "ngay_giao": dip})
	d.name = "KT1220-" + frappe.generate_hash(length=8)
	d.db_insert()
	la("người khác đặt tặng: không lộ cho người nhận là đã có bánh", N.da_dat(nhan, SDT[1], dip), "")


@ca("v1220 bench: ngay trước khi gửi khách ngừng nhắc, rút đồng ý, hay web vừa hết bánh thì không gửi; đối chứng và tin quà cùng ngày không nhận lời nhắc")
def _():
	nay, ds = getdate(nowdate()), [_khach(s, 3) for s in SDT]
	with _canh(bat=1) as goi:
		la("xếp bốn khách", N.quet(nay, ds), 4)
		frappe.db.set_value("Vagabond Ho So CRM", ds[0], "kenh_nhac_sn", T.KENH_TAT)
		frappe.db.set_value("Vagabond Ho So CRM", ds[1], "dy_zalo", "Từ chối")
		frappe.db.set_value("Customer", ds[2], "vgb_sinh_nhat", None)
		_gui(ds[:3])
		with patch.object(N, "_ton", lambda: _ton(con=0)):
			_gui(ds)
		la("không tin nào ra khỏi máy", (goi, [_tin(k)[0][1] for k in ds]), ([], ["Bỏ qua"] * 4))
		dung("hết bánh: %s" % _loi(ds[3]), "Chưa có bánh" in _loi(ds[3]))
	frappe.db.delete(Z.DT_TIN, {"khach": ["in", ds]})
	for k in ds[:3]:
		frappe.db.set_value("Vagabond Ho So CRM", k, {"kenh_nhac_sn": "", "dy_zalo": "Đồng ý"})
	with _canh(bat=1, doi_chung=50) as goi:
		with patch.object(T, "doi_chung", lambda kh, p: kh == ds[0]):
			Z._ghi_cho("sinh_nhat", Z.khoa_tin("sinh_nhat", ds[1], moc=getdate(add_days(nay, 3)).year), ds[1])
			N.quet(nay, ds)
		_gui(ds)
		la("chỉ khách còn lại nhận", [g[0] for g in goi], [SDT[3][1:]])
		frappe.db.delete(Z.DT_TIN, {"khach": ["in", ds]})
		goi.clear()
		with patch.object(T, "doi_chung", lambda kh, p: False):
			la("xếp hai lời nhắc", N.quet(nay, [ds[0], ds[3]]), 2)
		Z._ghi_cho("sinh_nhat", Z.khoa_tin("sinh_nhat", ds[3], moc=getdate(add_days(nay, 3)).year), ds[3], trang_thai=Z.TT_GUI)
		_gui(ds)
		la("lời nhắc xếp trước, tin quà tới sau: chỉ khách không có tin quà nhận", [g[0] for g in goi], [SDT[0][1:]])
		dung("lý do: %s" % _loi(ds[3]), frappe.db.get_value(Z.DT_TIN, {"khach": ds[3], "kich_ban": N.MA}, "trang_thai") == Z.TT_BO)
		frappe.db.delete(Z.DT_TIN, {"khach": ["in", ds]})
		with patch.object(T, "doi_chung", lambda kh, p: kh == ds[0]):
			N.quet(nay, ds[:1])
		dung("đối chứng ghi đúng chữ báo cáo đếm", _loi(ds[0]).startswith(Z.LY_DO_DOI_CHUNG))


@ca("v1220 bench: trang thành viên: gợi ý theo số người, ngân sách, link đúng cỡ; lùi ngày khi đúng dịp hết bánh; chọn ngừng nhắc thì ẩn; đã đặt thì báo đã nhận đơn")
def _():
	kh = _khach(SDT[0], 3)
	sn = frappe.db.get_value("Customer", kh, "vgb_sinh_nhat")
	dip = getdate(add_days(nowdate(), 3))
	with _canh(), patch.object(tv, "_so_phien", lambda: "84" + SDT[0][1:]):
		x = tv.goi_y_sinh_nhat(nguoi=8, ngan_sach=1000000)["sinh_nhat"]
		la("gợi ý", (x["con"], x["nhan"], [(b["link"], b["nguoi"], b["gia"]) for b in x["banh"]]), (3, Z.ngay_vn(dip), [("/banh/banh-kiem-1220?co=KT1220-16", (6, 8), 880000)]))
		la("12 người, tới 700.000: không có", [tv.goi_y_sinh_nhat(**k)["sinh_nhat"]["banh"] for k in ({"nguoi": 12}, {"ngan_sach": 700000})], [[], []])
		dm, nd = _ton()
		dm["xa"] = {}
		with patch.object(N, "_ton", lambda: (dm, nd)):
			la("đúng dịp và hôm trước hết bánh: nhận sớm hai ngày", tv.goi_y_sinh_nhat()["sinh_nhat"]["nhan"], Z.ngay_vn(add_days(dip, -2)))
		with patch.object(N, "da_dat", side_effect=ValueError("hỏng")):
			la("đọc đơn hỏng: ẩn khối, trang không lỗi", tv.goi_y_sinh_nhat(), {"ok": 1, "sinh_nhat": None})
		la("lưu hồ sơ kèm lựa chọn", tv.luu_ho_so(dat=frappe.as_json({"ten": "Khách Giả", "ngay": sn.day, "thang": sn.month, "dong_y_zalo": 1, "kenh_nhac": T.KENH_TAT}))["ok"], 1)
		la("ngừng nhắc: ẩn khối", tv.goi_y_sinh_nhat()["sinh_nhat"], None)
		tv.luu_ho_so(dat=frappe.as_json({"ten": "Khách Giả", "ngay": sn.day, "thang": sn.month, "dong_y_zalo": 1}))
		la("bước không gửi ô này thì giữ lựa chọn", frappe.db.get_value("Vagabond Ho So CRM", kh, "kenh_nhac_sn"), T.KENH_TAT)
		frappe.db.set_value("Vagabond Ho So CRM", kh, "kenh_nhac_sn", "")
		_don("web", kh, SDT[0], dip)
		x = tv.goi_y_sinh_nhat()["sinh_nhat"]
		dung("đã đặt", x["da_dat"].startswith("đơn web") and x["banh"] == [])
		with patch.object(tv, "_so_phien", lambda: None):
			la("chưa đăng nhập", tv.goi_y_sinh_nhat()["ok"], 0)


def _ngay(kh):
	return [(r.ngay, r.thang, r.ten_dip) for r in frappe.get_all(N.DT_NGAY, filters={"khach": kh}, fields=["ngay", "thang", "ten_dip"], order_by="creation, name")]


@ca("v1225 bench: khách thêm, bỏ ngày của chính mình: bấm hai lần một dòng, ngày không có thật bị từ chối, trần 20 ngày, không đụng được ngày của khách khác")
def _():
	a, b = _khach(SDT[0], 60), _khach(SDT[1], 60)
	d = getdate(add_days(nowdate(), 10))
	la_ai = [SDT[0]]
	with _canh(), patch.object(tv, "_so_phien", lambda: la_ai[0] and "84" + la_ai[0][1:]):
		r = tv.them_ngay_nhac(ngay=d.day, thang=d.month, ten="  Sinh nhật <b>mẹ</b>\n ")["sinh_nhat"]
		la("dịp gần nhất là ngày vừa thêm, có gợi ý bánh", (r["nhac"][0]["ten"], r["con"], r["gan"], len(r["nhac"]), bool(r["banh"])), ("Sinh nhật b mẹ /b", 10, 1, 2, True))
		tv.them_ngay_nhac(ngay=str(d.day), thang=str(d.month), ten="Sinh nhật mẹ")
		la("thêm lại: một dòng, tên mới", _ngay(a), [(d.day, d.month, "Sinh nhật mẹ")])
		la("ngày không có thật", [tv.them_ngay_nhac(ngay=n, thang=t)["ly_do"] for n, t in ((31, 4), (0, 1), ("x", 2), (1, 13), (None, None))], ["ngay_nhac_khong_dung"] * 5)
		ma = frappe.db.get_value(N.DT_NGAY, {"khach": a})
		la_ai[0] = SDT[1]
		la("khách khác bỏ không được", (tv.bo_ngay_nhac(ma=ma)["ok"], _ngay(a)), (1, [(d.day, d.month, "Sinh nhật mẹ")]))
		la_ai[0] = None
		la("chưa đăng nhập", [f["ok"] for f in (tv.them_ngay_nhac(ngay=1, thang=1), tv.bo_ngay_nhac(ma=ma))], [0, 0])
		la_ai[0] = SDT[0]
		la("bỏ", (tv.bo_ngay_nhac(ma=ma)["ok"], _ngay(a), _ngay(b)), (1, [], []))
		for i in range(T.NGAY_TOI_DA):
			N.them_ngay(a, i + 1, 7, "Dịp %d" % i)
		r = tv.goi_y_sinh_nhat()["sinh_nhat"]
		la("đủ 20", (tv.them_ngay_nhac(ngay=25, thang=7)["ly_do"], N.them_ngay(a, 1, 7, "Đổi tên"), len(_ngay(a)), r["them_duoc"]), ("ngay_nhac_du", "", 20, 0))


@ca("v1225 bench: nhắc ngày khách tự thêm qua Zalo: đúng tên dịp, không trùng tin sinh nhật, ngày trùng sinh nhật chỉ nhắc một lần, bỏ ngày trước lúc gửi thì thôi, mẫu chưa có ô tên dịp thì không gửi")
def _():
	nay, d = getdate(nowdate()), getdate(add_days(nowdate(), 7))
	a, b, c = _khach(SDT[0], 7), _khach(SDT[1], 100), _khach(SDT[2], 100)
	N.them_ngay(a, d.day, d.month, "Trùng sinh nhật")
	N.them_ngay(b, d.day, d.month, "Ngày cưới")
	N.them_ngay(c, d.day, d.month, "Kỷ niệm")
	k = "nhac_sinh_nhat:K:%02d%02d-7:%d" % (d.day, d.month, d.year)
	with _canh(bat=1) as goi:
		la("ba khách, mỗi khách một dòng", (N.quet(nay, [a, b, c]), N.quet(nay, [a, b, c]), _tin(a), _tin(b)), (3, 0, [("nhac_sinh_nhat:K:7:%d" % d.year, "Chờ gửi")], [(k, "Chờ gửi")]))
		N.bo_ngay(c, frappe.db.get_value(N.DT_NGAY, {"khach": c}))
		_gui([a, b, c])
		la("đúng tên dịp", sorted((g[0], g[1]["ten_dip"], g[1]["so_ngay_con"]) for g in goi), [(SDT[0][1:], "Sinh nhật", "7"), (SDT[1][1:], "Ngày cưới", "7")])
		la("ngày đã bỏ", _tin(c)[0][1], "Bỏ qua")
	frappe.db.delete(Z.DT_TIN, {"khach": ["in", [a, b, c]]})
	with _canh(bat=1, mau_tham_so=frappe.as_json([{"name": "ten_khach", "type": "STRING", "maxLength": 60, "require": True}])) as goi:
		N.quet(nay, [a, b])
		la("mẫu không có ô tên dịp: chỉ sinh nhật được xếp", (_tin(a)[0][1], _tin(b)[0][1]), ("Chờ gửi", "Bỏ qua"))
		dung("lý do: %s" % _loi(b), "ten_dip" in _loi(b))
		la("trang không hứa Zalo", N.cho_trang(b, None)["kenh"], "trang")
	frappe.db.delete(Z.DT_TIN, {"khach": ["in", [a, b]]})
	with _canh(bat=1) as goi:
		la("mẫu đủ tham số: xếp cả hai", N.quet(nay, [a, b]), 2)
		frappe.db.set_value(Z.DT_KB, N.MA, "mau_tham_so", frappe.as_json([{"name": "ten_khach", "type": "STRING", "maxLength": 60, "require": True}]), update_modified=False)
		_gui([a, b])
		la("đổi mẫu sau lúc xếp hàng: chỉ tin sinh nhật được gửi", ([g[0] for g in goi], _tin(a)[0][1], _tin(b)[0][1]), ([SDT[0][1:]], "Đã gửi", "Bỏ qua"))
		dung("lý do lúc gửi: %s" % _loi(b), "ten_dip" in _loi(b))


@ca("v1225 bench: những ngày đã đặt bánh lấy từ hoá đơn thật: gom theo ngày tháng, bỏ hoá đơn trả hết, huỷ, hàng tặng, món không phải bánh nguyên ổ; không lẫn khách khác")
def _ngay_mua_ca():
	nen._boc_rieng(_ngay_mua, ("Vagabond Settings", "Stock Settings"))()


def _ngay_mua():
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_sales_return

	from vagabond.khung.kiem_that import thu_hach_toan_kho_542 as H
	from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen
	from vagabond.khung.kiem_that.thu_mua_vu_web_693 import _mon

	ma, nuoc, ct = _mon("BAW1225" + frappe.generate_hash(length=6), "Bánh Thử 1225", 108000), _mon("KT1225-" + frappe.generate_hash(length=6), "Nước Thử 1225", 108000), _nen()[0]
	ks = [frappe.get_doc({"doctype": "Customer", "customer_name": "Khách Giả 1225 %d" % i, "customer_type": "Individual"}).insert(ignore_permissions=True) for i in range(2)]
	nen._DA_TAO.extend((k.doctype, k.name) for k in ks)
	kh, khac = ks[0].name, ks[1].name

	def hd(k, lui, mon=ma, **o):
		d = H._hoa_don(ct, mon, 1)
		d.customer = k
		d.save()
		d.submit()
		frappe.db.set_value("Sales Invoice", d.name, dict({"posting_date": add_days(nowdate(), -lui)}, **o), update_modified=False)
		return d.name

	hd(kh, 20)
	hd(kh, 20)
	hd(kh, 21, nuoc)
	hd(kh, 22, vgb_huy=1)
	hd(kh, 23, vgb_pt_thanh_toan="Hàng tặng")
	frappe.db.set_value("Sales Invoice Item", {"parent": hd(kh, 25)}, "amount", 0, update_modified=False)  # bánh 0 đ là quà kèm
	hd(khac, 24)
	from vagabond import hoan_tien

	giu = hd(kh, 0)  # chỉ hoàn lại một phần tiền, khách vẫn giữ bánh
	si = frappe.get_doc("Sales Invoice", giu)
	tr = hoan_tien._lap_hoa_don_tra(si, si.items[0].warehouse, "Khac", "KT1225", 20000)
	hs = frappe.new_doc("Vagabond Hoan Tien")
	hs.update({"name": "KT1225-" + frappe.generate_hash(length=8), "hoa_don": giu, "so_tien": 20000, "ly_do": "Khac", "trang_thai": "Hoan thanh", "hoa_don_tra": tr.name})
	hs.db_insert()
	frappe.db.set_value("Sales Invoice", giu, "posting_date", add_days(nowdate(), -26), update_modified=False)
	tra = make_sales_return(hd(kh, 0))
	tra.flags.ignore_permissions = True
	H._luu(tra)
	tra.submit()
	d, e = getdate(add_days(nowdate(), -20)), getdate(add_days(nowdate(), -26))
	with _canh():
		x = N.cho_trang(kh, None)["da_mua"]
		la("hai ngày, có ngày chỉ hoàn một phần tiền", sorted((r["ngay"], r["thang"], r["nam"], r["banh"], r["dang_nhac"]) for r in x), sorted((n.day, n.month, [n.year], "Bánh Thử 1225", 0) for n in (d, e)))
		N.them_ngay(kh, d.day, d.month, "")
		la("bấm Nhắc: ngày đó đang nhắc, tên mặc định", ([r["dang_nhac"] for r in N.cho_trang(kh, None)["da_mua"] if r["ngay"] == d.day and r["thang"] == d.month][0], _ngay(kh)), (1, [(d.day, d.month, "Ngày đáng nhớ")]))


@ca("v1220 bench: đọc đúng danh mục thật của trang đặt bánh; cài đặt: mốc sai bị từ chối, bật gửi thật thì mô phỏng tự tắt, dòng cũ đang bật giữ một mốc cũ")
def _():
	x = N.banh_ngay(getdate(add_days(nowdate(), 2)), datetime.now())
	dung("danh mục thật đọc được, chỉ bánh còn nhận", isinstance(x, list) and all(b["con"] > 0 for b in x))
	with _canh():
		with patch.object(Z, "_quyen", lambda *a, **k: None), patch.object(Z, "_han_muc", lambda: {}):
			E.nem("mốc sai", lambda: Z.luu_kich_ban(N.MA, {"cac_moc": "14, abc"}))
			frappe.db.set_value(Z.DT_KB, N.MA, "quet_ngay", nowdate())
			Z.luu_kich_ban(N.MA, {"mo_phong": 1, "cac_moc": "3,14"})
			la("mô phỏng", frappe.db.get_value(Z.DT_KB, N.MA, ["bat", "mo_phong", "cac_moc", "quet_ngay"]), (0, 1, "14, 3", None))
			Z.luu_kich_ban(N.MA, {"bat": 1})
			la("bật thật", frappe.db.get_value(Z.DT_KB, N.MA, ["bat", "mo_phong"]), (1, 0))
		frappe.db.set_value(Z.DT_KB, N.MA, {"cac_moc": None, "so_ngay": 5, "doi_chung": 0})
		N.dam_bao()
		la("đang bật từ trước: một mốc cũ", N.cac_moc(Z._cau_hinh(N.MA)), [5])
		frappe.db.set_value(Z.DT_KB, N.MA, "bat", 0)
		N.dam_bao()
		c = Z._cau_hinh(N.MA)
		la("đang tắt: bốn mốc, đối chứng 10", (N.cac_moc(c), c["doi_chung"]), ([14, 7, 3, 0], 10))


@ca("v1220 bench: đo hiệu quả nhắc trên hoá đơn đã ghi sổ: trả hết hàng hay huỷ thì không tính là đã mua, trả một phần thì trừ đúng phần trả, hoá đơn ngoài dịp không tính")
def _do_lai_ca():
	nen._boc_rieng(_do_lai, ("Vagabond Settings", "Stock Settings"))()


def _do_lai():
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_sales_return

	from vagabond.khung.kiem_that import thu_hach_toan_kho_542 as H
	from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen
	from vagabond.khung.kiem_that.thu_mua_vu_web_693 import _mon

	ma, nuoc, ct, khach = _mon("BAW1220" + frappe.generate_hash(length=6), "Bánh Thử 1220", 108000), _mon("KT1220-" + frappe.generate_hash(length=6), "Nước Thử 1220", 108000), _nen()[0], []
	for i in range(5):
		k = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách Giả 1220 %d" % i, "customer_type": "Individual"}).insert(ignore_permissions=True)
		nen._DA_TAO.append((k.doctype, k.name))
		khach.append(k.name)
	hd = []
	for k in khach:
		d = H._hoa_don(ct, nuoc if k == khach[4] else ma, 3)
		d.customer = k
		d.save()
		d.submit()
		hd.append(d.name)
	for ten, sl in ((hd[1], 1), (hd[2], 3)):
		r = make_sales_return(ten)
		r.items[0].qty = -sl
		r.flags.ignore_permissions = True
		H._luu(r)
		r.submit()
	frappe.db.set_value("Sales Invoice", hd[3], "vgb_huy", 1, update_modified=False)
	nay = getdate(nowdate())
	with patch("vagabond.bon_so_lai.gia_von", lambda *a, **k: {ma: 40000, nuoc: 40000}):
		x = N._nhom([(k, nay) for k in khach])
		la("5 khách, 2 có mua, lãi đã trừ phần trả, khách chỉ uống nước không tính", (x["khach"], x["dat"], round(x["lai"])), (5, 2, 300000))
		la("dịp khác", N._nhom([(khach[0], add_days(nay, 90))])["dat"], 0)
	la("không có ai", N._nhom([]), {"khach": 0, "dat": 0, "lai": 0.0})
