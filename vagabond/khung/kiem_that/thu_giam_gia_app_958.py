"""v958 Giảm giá Food App: ca tích hợp THẬT trên ERPNext, trong điểm lưu.

Hỏi điều bản giả không trả lời được: lãi còn lại tính từ hoá đơn, sổ kho và dòng đối soát thật; số khách
trả với số trên app; báo cáo ShopeeFood chung tách đúng cửa hàng; quyền theo vai thật; một món một đợt;
đợt chưa duyệt không cài được; cả luồng không sinh bút toán, không đổi giá món.

Dữ liệu giả của riêng ca: cửa hàng, kho, món, hoá đơn, nguồn, dòng đối soát. Lượt đọc bị giới hạn vào
nguồn và dòng số ngày của ca (_chi_ca), tin Zalo thay bằng hàm ghi lại.
"""

import json
import unittest.mock as um
from datetime import timedelta

import frappe
from frappe.utils import add_days, getdate, today

from vagabond import brief_thiet_ke as B
from vagabond import giam_gia_app as G
from vagabond import giam_gia_app_thuan as T
from vagabond import grab_lai as GL
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_brief_thiet_ke_949 import _nguoi, _the_gioi
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem
from vagabond.khung.kiem_that.thu_grab_lai_829 import _dong, _giu, _nguon
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _hoa_don, _luu, _nen
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _nhap


def _chi_ca(nguon):
	"""Mọi lượt đọc báo cáo sàn trong ca chỉ thấy nguồn của ca, kể cả đường whitelist không nhận chi."""
	goc = GL._nguon
	return um.patch.object(GL, "_nguon", lambda tu, den, gh, *a, **k: goc(tu, den, {"nguon": nguon}, *a, **k))


def _ngoai(mc):
	return frappe.db.sql("select count(*), coalesce(sum(ban_luu), 0) from `tab%s` where merchant not in %%s" % G.DT, (tuple(mc),))[0]


def _o(mc, item, muc=10, so_ngay=3, tu=None, **x):
	return json.dumps(dict({"merchant": mc, "item": item, "muc": muc, "so_ngay": so_ngay, "tu_ngay": str(tu or today())}, **x))


def _ban_grab(ten):
	"""Một món thật bán 2 phần hôm qua qua GrabFood: khách trả 200.000, quán giảm sẵn 16.000, thực nhận 160.000."""
	ct, kho, *_ = _nen(ten)
	a = _mon_thu(ten + "A-" + frappe.generate_hash(length=8))
	_nhap(ct, kho, a, 30)
	hd = _hoa_don(ct, a, 2)
	hd.submit()
	hd.reload()
	mc, ngay = "5-KIEM958" + frappe.generate_hash(length=8).upper(), add_days(today(), -1)
	n = _nguon(ct, mc, ngay)
	_dong(ct, n, mc, ngay, "ban", hd.name, tien_hang=200000, giam_gia=16000, phi=40000, thuc_nhan=160000)
	GL.quet({"nguon": [n]})
	sle = -sum(x.stock_value_difference for x in frappe.get_all("Stock Ledger Entry", filters={"voucher_type": "Sales Invoice",
		"voucher_no": hd.name, "is_cancelled": 0}, fields=["stock_value_difference"]))
	return {"ct": ct, "kho": kho, "item": a, "hd": hd, "mc": mc, "nguon": n, "von": sle / 2.0, "thue": float(hd.total_taxes_and_charges or 0)}


@ca("v958 đề xuất: lãi còn lại từ hoá đơn, thuế, sổ kho thật; gửi, giám đốc duyệt, cài, kết quả; không bút toán, không đổi giá")
@_giu
def _luong():
	x, w, tin = _ban_grab("KT958-"), _the_gioi(), []
	mc, a = x["mc"], x["item"]
	ngoai, gia = _ngoai([mc]), frappe.db.sql("select count(*), max(modified) from `tabItem Price`")[0]
	so_gl = frappe.db.count("GL Entry")
	ghi = lambda *p, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu"), k.get("kiem"), k.get("nguon")))
	with _chi_ca([x["nguon"]]), um.patch("vagabond.kenh_zalo.bao", ghi):
		with _Doi(w["khac"]):
			_nem("người ngoài Marketing không xem được", lambda: G.de_xuat(mc), frappe.PermissionError)
			_nem("không gửi được", lambda: G.gui(_o(mc, a), "khoa-958-0"), frappe.PermissionError)
		with _Doi(w["mkt"]):
			kq = G.de_xuat(mc)
			la("một món, một ngày báo cáo", (kq["merchant"], kq["kenh"], kq["so_ngay"], [m["item"] for m in kq["mon"]]), (mc, "GrabFood", 1, [a]))
			m = kq["mon"][0]
			giu = (160000 - x["thue"]) / 200000.0
			la("giá trên app cộng lại phần quán giảm; giá khách trả", (m["gia"], m["tra"], m["dang_giam"]), (108000, 100000, 7))
			la("lãi mỗi phần bây giờ", m["lai_nay"], round(100000 * giu - x["von"]))
			muoi = [r for r in m["bang"] if r["muc"] == 10][0]
			la("lãi còn khi giảm 10%", muoi["lai"], round(108000 * 0.9 * giu - x["von"]))
			la("tồn ở kho bán", m["ton"], float(frappe.db.get_value("Bin", {"item_code": a, "warehouse": x["kho"]}, "actual_qty")))
			for ten, o in (("mức lạ", _o(mc, a, 12)), ("số ngày lạ", _o(mc, a, 10, 4)), ("ngày đã qua", _o(mc, a, tu=add_days(today(), -1))), ("món không bán", _o(mc, "KHONG-CO"))):
				_nem(ten, lambda o=o: G.gui(o, "khoa-958-sai"), frappe.ValidationError)
			d = G.gui(_o(mc, a, ghi_chu="Ghi chú giả"), "khoa-958-1")
			ma = d["name"]
			nen._DA_TAO.append((G.DT, ma))
			la("đợt chờ duyệt, số lưu là số máy chủ tính", (d["trang_thai"], d["so"]["lai"], d["den_ngay"]), (T.TT_CHO, muoi["lai"], str(add_days(today(), 2))))
			la("bấm hai lần một đợt", G.gui(_o(mc, a), "khoa-958-1")["name"], ma)
			_nem("món đang có đợt thì không lập thêm", lambda: G.gui(_o(mc, a, 5), "khoa-958-2"), frappe.ValidationError)
			la("đề xuất chỉ sang đợt đang có", G.de_xuat(mc)["mon"][0]["dot"], {"ma": ma, "tt": T.TT_CHO, "muc": 10})
			_nem("Marketing không tự duyệt", lambda: G.duyet(ma, d["ban_luu"]), frappe.PermissionError)
			_nem("chưa duyệt chưa bấm Đã cài", lambda: G.da_cai(ma, d["ban_luu"]), frappe.PermissionError)
		_nem("ghi thẳng lên phiếu bị chặn", lambda: frappe.get_doc(G.DT, ma).save(ignore_permissions=True), Exception)
		la("báo giám đốc", (len(tin), tin[0][0], w["gd"] in tin[0][1][0], tin[0][2:]), (1, "bgd_giam_gia_app", True, ("giam_gia_app_con_mo", "%s|%s" % (ma, T.TT_CHO))))
		dung("tin còn đúng lúc đang chờ", G.con_mo(tin[0][3]))
		dung("Việc cần làm của giám đốc", ma in [v["ma"] for v in G.viec(w["gd"], ["Giám đốc"])])
		tin.clear()
		with _Doi(w["gd"]):
			la("duyệt theo bản cũ thì phải xem lại", G.duyet(ma, 0).get("xung_dot"), 1)
			_nem("trả lại phải có lý do", lambda: G.tra_lai(ma, d["ban_luu"], " "), frappe.ValidationError)
			d = G.tra_lai(ma, d["ban_luu"], "Giảm ít hơn")
		la("trả lại báo người lập", (d["trang_thai"], [t[:2] for t in tin]), (T.TT_TRA, [("mkt_giam_gia_app", [[w["mkt"]]])]))
		dung("Việc cần làm của người lập", ma in [v["ma"] for v in G.viec(w["mkt"], ["Marketing"])])
		mkt2 = _nguoi(w["tag"], "marketing-hai", ["Marketing"])
		with _Doi(mkt2):
			_nem("Marketing khác không sửa đợt của người lập", lambda: G.gui(_o(mc, a, 5), None, ma, d["ban_luu"]), frappe.PermissionError)
		with _Doi(w["mkt"]):
			d = G.gui(_o(mc, a, 5, 5), None, ma, d["ban_luu"])
			la("gửi lại", (d["trang_thai"], d["muc"], d["so_ngay"], d["ly_do_tra"]), (T.TT_CHO, 5, 5, ""))
		tin.clear()
		mai = getdate(today()) + timedelta(days=1)
		with _Doi(w["gd"]), um.patch.object(B, "_hom_nay", lambda: mai):
			d = G.duyet(ma, d["ban_luu"])
			la("duyệt trễ một ngày thì dời, giữ 5 ngày", (d["trang_thai"], d["tu_ngay"], d["so_ngay"]), (T.TT_CAI, str(mai), 5))
		la("báo Marketing cài", [t[:2] for t in tin], [("mkt_giam_gia_app", [[w["mkt"]]])])
		with _Doi(w["mkt"]):
			d = G.da_cai(ma, d["ban_luu"])
			la("đã cài, chưa chạy nên chưa có kết quả", (d["trang_thai"], d["ket_qua"]), (T.TT_DA, None))
			ds = G.danh_sach(trang_thai=T.TT_DA, tim=mc[-4:])
			dung("có trong danh sách", ma in [r["name"] for r in ds["ds"]] and ds["dem_tt"][T.TT_DA] >= 1)
		# Kéo đợt về hôm qua để đọc kết quả từ báo cáo của ca.
		qua = add_days(today(), -1)
		frappe.db.set_value(G.DT, ma, {"tu_ngay": qua, "cai_luc": qua + " 08:00:00", "den_ngay": add_days(today(), 1)}, update_modified=False)
		with _Doi(w["mkt"]):
			k = G.chi_tiet(ma)["ket_qua"]
			la("kết quả đọc báo cáo thật của một trong ba ngày", (k["ban"], k["thuong"], k["so_ngay"], k["tong_ngay"]), (2.0, 2.0, 1, 3))
			dung("bán bằng bình thường, cùng giá thì lãi bằng nhau", abs(k["hon"]) <= 2)
			d = G.dung_som(ma, d["ban_luu"], "Hết hàng giả")
			la("dừng sớm: ngày cuối là hôm nay", (d["trang_thai"], d["den_ngay"]), (T.TT_DA, today()))
			with um.patch.object(B, "_hom_nay", lambda: mai):
				la("qua ngày cuối thì Đã kết thúc", G.chi_tiet(ma)["trang_thai"], T.TT_XONG)
				la("lọc Đã kết thúc", [r["name"] for r in G.danh_sach(trang_thai=T.TT_XONG, tim=a)["ds"]], [ma])
				d2 = G.gui(_o(mc, a, 5, 3, mai), "khoa-958-3")
				nen._DA_TAO.append((G.DT, d2["name"]))
				dung("đợt cũ xong thì lập được đợt mới", d2["name"] != ma)
				la("huỷ đợt chưa chạy", G.huy(d2["name"], d2["ban_luu"], "Đổi ý giả")["trang_thai"], T.TT_HUY)
	la("đợt thật ngoài ca giữ nguyên", _ngoai([mc]), ngoai)
	la("không sinh bút toán nào", frappe.db.count("GL Entry"), so_gl)
	la("không đổi giá món", frappe.db.sql("select count(*), max(modified) from `tabItem Price`")[0], gia)


@ca("v958 ShopeeFood: báo cáo chung hai cửa hàng, món tính đúng đơn của cửa hàng đang xem; món chưa đủ giá vốn không lập được")
@_giu
def _shopee():
	ct, kho, *_ = _nen("KT958S-")
	a = _mon_thu("KT958S-A-" + frappe.generate_hash(length=8))
	b = _mon_thu("KT958S-B-" + frappe.generate_hash(length=8))
	_nhap(ct, kho, a, 10)
	h1, h2, h3 = _hoa_don(ct, a, 1), _hoa_don(ct, a, 3), _hoa_don(ct, b, 1)
	for h in (h1, h2, h3):
		h.submit()
	m1, m2 = ("9" + frappe.generate_hash(length=7).upper() for _ in range(2))
	ngay = add_days(today(), -1)
	n = _luu(frappe.get_doc(dict(doctype="Vagabond Doi Soat Nguon", company=ct, nhom="Tiền bán", vendor="ShopeeFood", mau="shopeefood", tai_khoan="SHOPEEFOOD",
		tu_ngay=ngay, den_ngay=ngay, trang_thai="Đã nhận", kenh_nhan="Hộp thư đối soát", duong_vao="Từ thư"))).name
	for mc, h, tien in ((m1, h1, 100000), (m2, h2, 300000), (m1, h3, 90000)):
		_dong(ct, n, mc, ngay, "ban", h.name, vendor="ShopeeFood", tai_khoan="SHOPEEFOOD", tien_hang=tien, giam_gia=0, phi=tien * 0.2, thuc_nhan=tien * 0.8)
	GL.quet({"nguon": [n]})
	with _chi_ca([n]):
		k1, k2 = G._tinh(m1), G._tinh(m2)
		la("kênh", (k1["kenh"], k2["kenh"]), ("ShopeeFood", "ShopeeFood"))
		la("mỗi cửa hàng đúng số của mình", ({s["item"]: s["ban"] for s in k1["mon"]}, {s["item"]: s["ban"] for s in k2["mon"]}), ({a: 1.0, b: 1.0}, {a: 3.0}))
		la("món chưa trừ kho là chưa đủ giá vốn", {s["item"]: s["du"] for s in k1["mon"]}, {a: 1, b: 0})
		w = _the_gioi()
		with _Doi(w["mkt"]):
			_nem("chưa đủ giá vốn thì không gửi được", lambda: G.gui(_o(m1, b), "khoa-958-s"), frappe.ValidationError)


@ca("v958 bản vá execute() tích tin giảm giá Food App cho nhóm giả có mốc, chạy lại không đổi, nhóm thật không bị đụng")
def _ban_va():
	from vagabond import kenh_zalo
	from vagabond.patches import v958_tin_giam_gia as v
	loc = {"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}
	that = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=loc, fields=["name", "tin_nhan"], limit_page_length=0)}
	moc, ten = [kenh_zalo.TIN_MOC[m] for m in v.TIN_MOI], []
	for i, tn in enumerate(moc + ["kt_kiem_ke_lech"]):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", idx=930 + i, ten_nhom="Nhóm kiểm 958 số %d" % i, tin_nhan=tn, bat=0, **loc))
		d.name = "KIEM958-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with um.patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		la("hai nhóm có mốc được tích", v.execute(), 2)
		la("chạy lại không đổi", v.execute(), 0)
	la("tích đúng tin", [frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten], ["%s, %s" % x for x in zip(moc, v.TIN_MOI)] + ["kt_kiem_ke_lech"])
	sau = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=dict(loc, name=["not in", ten]), fields=["name", "tin_nhan"], limit_page_length=0)}
	dung("nhóm thật giữ nguyên", sau == that)
