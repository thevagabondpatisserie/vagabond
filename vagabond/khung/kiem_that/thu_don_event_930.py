"""v930 ca TÍCH HỢP cho đơn event có chi tiết gói (vagabond/don_event.py) và bản vá v930_tin_don_event.

Ca chạy trên ERPNext thật: lên đơn (mã EV, Đang thực hiện, bản 1), lưu bản 2 với lịch sử đổi, màn cũ
lưu đè bị chặn, mã món ngừng bán bị chặn, sửa trong 24 giờ trước giờ giao nằm chờ bếp trưởng rồi bếp
trưởng đồng ý, bếp bấm Đã xem không lùi số, huỷ. Món và khách là dữ liệu GIẢ của ca; tin Zalo chỉ ghi
lại lời gọi. Hợp đồng thật giữ nguyên. Mọi thứ lùi về điểm lưu (nen.py). Không chạm sổ cái, kho, tiền.
"""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, nowdate

from vagabond.khung.kiem_that.nen import ca, cau_loi, dung, la


def _mon(duoi, ban=1):
	ma = "KIEMEV930-%s-%s" % (duoi, frappe.generate_hash(length=5).upper())
	d = frappe.get_doc(dict(doctype="Item", item_code=ma, item_name="Bánh kiểm event %s" % duoi,
		item_group=frappe.db.get_value("Item Group", {"is_group": 0}, "name"),
		stock_uom=frappe.db.get_value("UOM", {}, "name"), is_stock_item=0, is_sales_item=ban))
	d.insert(ignore_permissions=True)
	return ma


KH_CA = {}


def _khach_ca():
	"""Khách giả của ca (đơn event bắt buộc gắn hồ sơ khách từ v930)."""
	# Mỗi ca bench lùi điểm lưu khi xong: khách ca trước tạo đã mất, phải dựng lại.
	if not KH_CA.get("ma") or not frappe.db.exists("Customer", KH_CA["ma"]):
		d = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách giả 930 " + frappe.generate_hash(length=6),
			"customer_type": "Company", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
			"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})
		d.insert(ignore_permissions=True)
		KH_CA["ma"] = d.name
	return KH_CA["ma"]


def _don(ma1, ngay, gio="08:00", sl=60, them=None, khach=True, sdt="", mst="", ten_cty="", gia=0):
	mon = [{"ma": ma1, "sl": sl}, {"ten": "Bánh mặn kiểm làm riêng", "sl": 40, "ghi_chu": "ít cay"}]
	mon += them or []
	return json.dumps({"ten": "Tea break kiểm 930", "loai": "Teabreak", "ngay": ngay, "gio": gio, "dia_diem": "Địa điểm giả",
		"so_khach": 0, "gia_tri": gia, "ten_khach": "Khách giả 930", "khach_hang": _khach_ca() if khach else "",
		"sdt_khach": sdt, "mst": mst, "ten_cty": ten_cty, "mon": mon}, ensure_ascii=False)


def _nem(ham):
	try:
		ham()
	except Exception as e:
		return cau_loi(e)
	return ""


@ca("v930 thật: bản vá execute() tích tin đơn event cho nhóm giả đang nhận tin đơn thiết kế riêng, nhóm không mốc và nhóm mã gom giữ nguyên, chạy lại không đổi; nhóm thật không bị đụng")
def _ban_va_930():
	from vagabond.patches import v930_tin_don_event as vt

	that = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo",
		filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}, fields=["name", "tin_nhan"], limit_page_length=0)}
	ten = []
	for i, tn in enumerate(("bep_tkr_da_coc, bep_ycsx_moi", "kt_kiem_ke_lech", "v4_bep")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=930 + i, ten_nhom="Nhóm kiểm 930 số %d" % i, tin_nhan=tn, bat=0))
		d.name = "KIEM930-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		dung("lần đầu đổi nhóm", (vt.execute() or 0) >= 1)
		la("chạy lại không đổi", vt.execute() or 0, 0)
	doc = {n: frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten}
	la("nhóm bếp nhận thêm tin đơn event", doc[ten[0]], "bep_tkr_da_coc, bep_ycsx_moi, bep_event")
	la("nhóm không mốc giữ nguyên", doc[ten[1]], "kt_kiem_ke_lech")
	la("nhóm mã gom giữ nguyên (v4_bep đã gồm tin mới)", doc[ten[2]], "v4_bep")
	sau = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo",
		filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom", "name": ["not in", ten]},
		fields=["name", "tin_nhan"], limit_page_length=0)}
	dung("nhóm thật giữ nguyên", sau == that)


@ca("v930 thật: lên đơn event, lưu bản 2 ghi lịch sử, màn cũ lưu đè bị chặn, mã ngừng bán bị chặn, xin đổi sát giờ chờ bếp trưởng rồi đồng ý, Đã xem không lùi, huỷ; hợp đồng thật giữ nguyên")
def _luong_don():
	from vagabond import don_event as de
	from vagabond import don_event_thuan as t
	from vagabond import tiec

	hd_that = {r.name: (r.modified, r.trang_thai) for r in frappe.get_all("Hop Dong Ban Hang",
		fields=["name", "modified", "trang_thai"], limit_page_length=0)}
	tin = []
	ma1 = _mon("a")
	ma_ngung = _mon("ngung", ban=0)
	xa = add_days(nowdate(), 10)
	with patch.object(de, "_bao_bep", side_effect=lambda doc, kieu, td=None, ma_yc=None: tin.append((doc.name, kieu, list(td or []), t.khoa_tin_bep(doc.name, kieu, doc.ban_so, ma_yc)))):
		# v930 anh Việt 21/12: đơn event phải nối hồ sơ khách. Không hồ sơ, không số: chặn; số sai dạng: chặn;
		# chỉ có số: nối theo số qua nhap_khach.khach_cho_don (giả lập, không tạo khách thật).
		loi = _nem(lambda: de.luu(_don(ma1, xa, khach=False)))
		dung("không hồ sơ khách, không số điện thoại bị chặn: %s" % loi, "số điện thoại" in loi)
		loi = _nem(lambda: de.luu(_don(ma1, xa, khach=False, sdt="12ab")))
		dung("số sai dạng bị chặn: %s" % loi, "chưa đúng dạng" in loi)
		from vagabond import nhap_khach
		goi_noi = []
		with patch.object(nhap_khach, "khach_cho_don", side_effect=lambda s, t="", nguon="": goi_noi.append(s) or _khach_ca()):
			r0 = de.luu(_don(ma1, xa, khach=False, sdt="0909000930"))
		la("chỉ có số: máy nối đúng hồ sơ khách theo số", (goi_noi, frappe.db.get_value("Hop Dong Ban Hang", r0["ten"], "khach_hang")),
			(["0909000930"], _khach_ca()))
		de.huy(r0["ten"], "Đơn thử nối khách")
		# v931 (anh Việt 21/12 trên canvas): khách công ty mới ghi mã số thuế. Mã giả, chỉ trong điểm lưu của ca.
		mst_gia = "0000000931"
		loi = _nem(lambda: de.luu(_don(ma1, xa, khach=False, mst="12345")))
		dung("mã số thuế sai dạng bị chặn: %s" % loi, "10 số" in loi)
		loi = _nem(lambda: de.luu(_don(ma1, xa, khach=False, mst=mst_gia)))
		dung("mã số thuế chưa có hồ sơ, thiếu tên công ty: chặn, bảo ghi tên: %s" % loi, "tên công ty" in loi)
		r1 = de.luu(_don(ma1, xa, khach=False, mst=mst_gia, ten_cty="Công ty giả 931"))
		kh1 = frappe.db.get_value("Hop Dong Ban Hang", r1["ten"], "khach_hang")
		la("tạo hồ sơ công ty mang mã số thuế", frappe.db.get_value("Customer", kh1, ["customer_name", "tax_id", "customer_type"]),
			("Công ty giả 931", mst_gia, "Company"))
		r2 = de.luu(_don(ma1, xa, khach=False, mst=mst_gia + " "))
		la("đơn sau cùng mã số thuế nối đúng hồ sơ cũ, không tạo thêm", (frappe.db.get_value("Hop Dong Ban Hang", r2["ten"], "khach_hang"),
			frappe.db.count("Customer", {"tax_id": mst_gia})), (kh1, 1))
		de.huy(r1["ten"], "Đơn thử mã số thuế")
		de.huy(r2["ten"], "Đơn thử mã số thuế")
		r = de.luu(_don(ma1, xa))
		ten = r["ten"]
		doc = frappe.get_doc("Hop Dong Ban Hang", ten)
		dung("mã đơn dạng EVyymm-NNN", doc.ma_event.startswith("EV") and doc.ma_event[6] == "-" and len(doc.ma_event) == 10)
		la("trạng thái Đang thực hiện ngay", doc.trang_thai, "Đang thực hiện")
		la("bản 1", doc.ban_so, 1)
		la("hai dòng gói, một dòng làm riêng", [(x.item_code or "", int(x.lam_rieng)) for x in doc.mon_event],
			[(ma1, 0), ("", 1)])
		la("tên món lấy từ danh mục", doc.mon_event[0].ten, "Bánh kiểm event a")
		la("tin bếp đơn mới", tin[-1][:2], (ten, "moi"))
		dung("màn Đơn tiệc / B2B thấy đơn", ten in [x["hop_dong"] for x in tiec.don_tiec()["ds"]])
		la("chi tiết tiệc có món", [m["ten"] for m in tiec.chi_tiet_tiec(ten)["mon"]], ["Bánh kiểm event a", "Bánh mặn kiểm làm riêng"])

		r2 = de.luu(_don(ma1, xa, sl=80), ten=ten, ban_so=1)
		la("bản 2", r2["ban_so"], 2)
		dung("lịch sử ghi +20", any("+20" in x for x in r2["thay_doi"]))
		la("tin bếp khách đổi", tin[-1][:2], (ten, "doi"))
		loi = _nem(lambda: de.luu(_don(ma1, xa, sl=90), ten=ten, ban_so=1))
		dung("màn cũ (bản 1) lưu đè bị chặn: %s" % loi, "vừa được lưu bản 2" in loi)
		la("không đổi bản khi bị chặn", frappe.db.get_value("Hop Dong Ban Hang", ten, "ban_so"), 2)
		loi = _nem(lambda: de.luu(_don(ma1, xa, them=[{"ma": ma_ngung, "sl": 1}]), ten=ten, ban_so=2))
		dung("mã không phải món bán bị chặn: %s" % loi, "không phải món bán" in loi)
		loi = _nem(lambda: de.luu(_don(ma1, xa, them=[{"ma": "KHONGCO-930", "sl": 1}]), ten=ten, ban_so=2))
		dung("mã không có bị chặn: %s" % loi, "không có trong danh mục" in loi)

		r3 = de.luu(_don(ma1, xa, sl=80), ten=ten, ban_so=2)
		la("lưu y nguyên không ra bản mới", (r3.get("khong_doi"), r3["ban_so"]), (1, 2))

		de.bep_da_xem(ten, 2)
		de.bep_da_xem(ten, 1)
		la("Đã xem không lùi số", frappe.db.get_value("Hop Dong Ban Hang", ten, "bep_xem_ban"), 2)
		with patch.object(de, "_la_bep", return_value=False):
			loi = _nem(lambda: de.bep_da_xem(ten, 2))
		dung("Sales không bấm thay bếp Đã xem: %s" % loi, "Chỉ người của bếp" in loi)

		# Đổi ngày giao sang hôm nay 23:59: mọi giờ chạy ca đều nằm trong 24 giờ trước giờ giao.
		gan = nowdate()
		r4 = de.luu(_don(ma1, gan, gio="23:59", sl=80), ten=ten, ban_so=2)
		la("đổi ngày khi còn xa: lưu thẳng bản 3", r4["ban_so"], 3)
		with patch.object(de, "_la_bep_truong", return_value=False):
			r5 = de.luu(_don(ma1, gan, gio="23:59", sl=100), ten=ten, ban_so=3)
		la("sát giờ, Sales lưu: nằm chờ bếp trưởng", (r5.get("cho_bep"), r5["ban_so"]), (1, 3))
		doc = frappe.get_doc("Hop Dong Ban Hang", ten)
		la("đơn giữ số cũ khi chờ", doc.mon_event[0].sl, 80.0)
		la("tin bếp xin đổi", tin[-1][:2], (ten, "xin_doi"))
		ct_a = de.chi_tiet(ten)
		# Codex #913: Sales thay bản xin đổi A bằng B trong cùng một phút; bếp trưởng đang mở A.
		with patch.object(de, "_la_bep_truong", return_value=False):
			de.luu(_don(ma1, gan, gio="23:59", sl=100), ten=ten, ban_so=3)
		ct = de.chi_tiet(ten)
		xin = [x for x in tin if x[1] == "xin_doi"]
		dung("hai yêu cầu xin đổi là hai tin bếp riêng (khoá khác nhau)", len(xin) == 2 and xin[0][3] != xin[1][3])
		dung("bản xin đổi thay thế có mã yêu cầu mới", ct_a["cho"]["ma_yc"] and ct_a["cho"]["ma_yc"] != ct["cho"]["ma_yc"])
		loi = _nem(lambda: de.bep_duyet_doi(ten, 1, ct_a["cho"]["ma_yc"]))
		dung("duyệt bằng mã bản A cũ bị chặn: %s" % loi, "bản xin đổi khác" in loi)
		loi = _nem(lambda: de.bep_duyet_doi(ten, 0, None))
		dung("duyệt không kèm mã bị chặn: %s" % loi, "bản xin đổi khác" in loi)
		la("danh sách hiện chip Khách xin đổi", ct["tt"], "xin_doi")
		with patch.object(de, "_la_bep_truong", return_value=False):
			loi = _nem(lambda: de.bep_duyet_doi(ten, 1, ct["cho"]["ma_yc"]))
		dung("Sales không tự đồng ý được: %s" % loi, "bếp trưởng" in loi)
		ct2 = de.bep_duyet_doi(ten, 1, ct["cho"]["ma_yc"])
		la("bếp trưởng đồng ý: bản 4, số mới", (ct2["ban_so"], ct2["mon"][0]["sl"]), (4, 100.0))
		la("bản bếp trưởng đồng ý coi như bếp đã xem", ct2["bep_xem_ban"], 4)
		dung("không còn bản chờ", not ct2["cho"])
		loi = _nem(lambda: de.bep_duyet_doi(ten, 1, ct["cho"]["ma_yc"]))
		dung("bấm đồng ý lần hai bị chặn: %s" % loi, "không còn bản xin đổi" in loi)
		# Codex #913 vòng 5: sát giờ Sales chỉ đổi giá gói: lưu thẳng, không chờ bếp trưởng, không tin Bếp.
		so_tin = len(tin)
		with patch.object(de, "_la_bep_truong", return_value=False):
			r6 = de.luu(_don(ma1, gan, gio="23:59", sl=100, gia=19000000), ten=ten, ban_so=4)
		la("đổi riêng giá sát giờ: lưu thẳng bản 5", (r6.get("cho_bep"), r6["ban_so"]), (None, 5))
		la("đổi riêng giá không gửi tin Bếp", len(tin), so_tin)

		# Codex #913: đơn event không đi đường màn Hợp đồng (đổi trạng thái, điều chỉnh, danh sách, Desk).
		from vagabond import hop_dong as hd, hop_dong_dieu_chinh as hdc
		with patch.object(hd, "_quyen", return_value=None):
			loi = _nem(lambda: hd.doi_trang_thai(ten, "Huỷ"))
			dung("màn Hợp đồng không huỷ được đơn event: %s" % loi, "ô Đơn event" in loi)
			loi = _nem(lambda: hd.sua_nguoi_ky(ten, nguoi_ky_a="Người giả"))
			dung("màn Hợp đồng không sửa người ký đơn event: %s" % loi, "ô Đơn event" in loi)
			loi = _nem(lambda: hdc.mo_thuong_thao(ten, "Khách đổi số lượng bánh"))
			dung("màn Hợp đồng không mở điều chỉnh đơn event: %s" % loi, "ô Đơn event" in loi)
			dung("danh sách Hợp đồng không có đơn event", ten not in [x.get("name") for x in (hd.danh_sach() or {}).get("rows") or []])
		la("trạng thái giữ nguyên", frappe.db.get_value("Hop Dong Ban Hang", ten, "trang_thai"), "Đang thực hiện")
		# Codex #913 vòng 2: Desk sửa món (giữ trạng thái) cũng bị chặn; ô không nghiệp vụ vẫn lưu được.
		d_mon = frappe.get_doc("Hop Dong Ban Hang", ten)
		d_mon.mon_event[0].sl = 999
		loi = _nem(lambda: d_mon.save(ignore_permissions=True))
		dung("Desk sửa số lượng món đơn event bị chặn: %s" % loi, "ô Đơn event" in loi and "mon_event" in loi)
		la("số món giữ nguyên", frappe.get_doc("Hop Dong Ban Hang", ten).mon_event[0].sl, 100.0)
		d_ngay = frappe.get_doc("Hop Dong Ban Hang", ten)
		d_ngay.gio_giao = "05:00"
		loi = _nem(lambda: d_ngay.save(ignore_permissions=True))
		dung("Desk sửa giờ giao bị chặn: %s" % loi, "gio_giao" in loi)
		d_tay = frappe.get_doc("Hop Dong Ban Hang", ten)
		d_tay.trang_thai = "Huỷ"
		loi = _nem(lambda: d_tay.save(ignore_permissions=True))
		dung("Desk đổi trạng thái đơn event bị chặn: %s" % loi, "ô Đơn event" in loi)

		loi = _nem(lambda: de.huy(ten, ""))
		dung("huỷ phải có lý do", "lý do" in loi)
		ct3 = de.huy(ten, "Khách dời sự kiện")
		la("đã huỷ", ct3["trang_thai"], "Huỷ")
		loi = _nem(lambda: de.luu(_don(ma1, xa), ten=ten, ban_so=5))
		dung("đơn huỷ không sửa được: %s" % loi, "đã huỷ" in loi)

	sau = {r.name: (r.modified, r.trang_thai) for r in frappe.get_all("Hop Dong Ban Hang",
		filters={"name": ["in", list(hd_that) or ["-"]]}, fields=["name", "modified", "trang_thai"], limit_page_length=0)}
	dung("hợp đồng thật giữ nguyên", sau == hd_that)
