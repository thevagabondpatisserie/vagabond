"""Gộp mã bánh sỉ BAWS về mã bánh lẻ (v1083, anh Việt 27/12/2026).

Anh Việt 17/12: bánh sỉ chung công thức với bánh lẻ, chỉ khác giá; giá riêng từng quán
là giá hợp đồng trên CÙNG mã món (ba tầng ở gia_si). 27/12: "Mấy cái mã sỉ gộp luôn...
em cài đặt theo bảng giá sỉ". Trước đó mỗi quán có mã sỉ riêng (BAWS) để Pancake chọn
nhanh đúng giá, nên tồn kho, giá vốn, báo cáo bán bị chia vụn.

Bản vá v1083 làm ba việc, chạy lại không đổi gì thêm:
  1. Bật dòng Anh Xa Ma Si của từng mã trong GOP (đơn Pancake còn về tới 31/12 đổi sang
     mã lẻ, giá giữ theo dòng đơn: ban_hang._dong_hang).
  2. Giá quán trả gần nhất cho mã sỉ (hoá đơn 180 ngày) thành giá hợp đồng ĐÃ DUYỆT của
     quán trên mã lẻ (anh chọn "Giữ nguyên" giá riêng cũ ngày 17/12). Quán đã có giá hợp
     đồng cho món đó thì không đụng.
  3. Tắt mã sỉ không còn đơn mở hay chứng từ nháp (tắt mã đang có đơn mở có thể chặn
     xuất hoá đơn cho đơn đó). Mã còn đơn mở để nguyên, bản vá sau hay quản trị tắt sau.

GIU_RIENG: mã khác quy cách bán (một túi bằng nhiều hũ, set 10 cái, cỡ nhỏ hơn hẳn) nên
không gộp; vẫn bán bằng mã riêng như cũ.
Không sửa hoá đơn, đơn đã lập: chứng từ cũ giữ mã sỉ đã ghi."""

# Mã sỉ -> mã bánh lẻ cùng công thức, cùng cỡ.
GOP = {
	"BAWS00001": "BANU00015", "BAWS00011": "BANU00015", "BAWS00015": "BANU00015",
	"BAWS00019": "BANU00015", "BAWS00021": "BANU00015",
	"BAWS00002": "BANU00008", "BAWS00012": "BANU00008", "BAWS00016": "BANU00008", "BAWS00025": "BANU00008",
	"BAWS00003": "BANU00004", "BAWS00013": "BANU00004", "BAWS00022": "BANU00004",
	"BAWS00004": "BANU00047",
	"BAWS00006": "BAWC00006", "BAWS00010": "BAWC00006", "BAWS00018": "BAWC00006",
	"BAWS00007": "BAEN00051", "BAWS00017": "BAEN00051",
	"BAWS00008": "BAEN00057",
	"BAWS00009": "BAWC00055",
	"BAWS00014": "BANU00009",
	"BAWS00023": "BANU00017",
	"BAWS00024": "BANU00062",
}

GIU_RIENG = {
	"BAWS00005": "Biscotti bán theo túi lớn, công thức bằng năm hũ 200 gr",
	"BAWS00020": "Bánh mì chuột bán theo set 10 cái",
	"BAWS00026": "Micro croissant, bột 12 gr, nhỏ hơn hẳn croissant mini",
}

SO_NGAY = 180
LY_DO = "Giá quán trả cho mã sỉ cũ %s, chuyển sang mã lẻ khi gộp mã (giữ nguyên giá riêng cũ, đã chốt 17/12/2026)."


def gia_hop_dong_tu_lich_su(lich_su, gop, da_co):
	"""{(khách, mã lẻ): {gia, tu_ma, ngay}} từ dòng hoá đơn {khach, item_code, rate, ngay, hoa_don}
	của mã sỉ trong `gop`. Lấy dòng mới nhất (ngày, số hoá đơn) mỗi cặp. Cặp đã có giá hợp
	đồng (`da_co`: tập (khách, mã)) hay giá 0 thì bỏ. THUẦN."""
	ra = {}
	for r in lich_su or []:
		goc = (gop or {}).get(r.get("item_code"))
		kh = r.get("khach")
		try:
			gia = int(round(float(r.get("rate") or 0)))
		except (TypeError, ValueError):
			gia = 0
		if not goc or not kh or gia <= 0 or (kh, goc) in (da_co or ()):
			continue
		khoa = (str(r.get("ngay") or ""), str(r.get("hoa_don") or ""))
		cu = ra.get((kh, goc))
		if not cu or khoa > cu["_khoa"]:
			ra[(kh, goc)] = {"gia": gia, "tu_ma": r.get("item_code"), "ngay": khoa[0], "_khoa": khoa}
	for v in ra.values():
		v.pop("_khoa")
	return ra


def tat_duoc(gop, dang_mo):
	"""Mã sỉ tắt được: có trong gop và không nằm trong `dang_mo` (mã còn đơn mở, chứng từ nháp). THUẦN."""
	return sorted(m for m in (gop or {}) if m not in set(dang_mo or ()))


# ------------------------------------------------------------- chạm hệ

def _lich_su(ma_si, ds_khach=None):
	import frappe
	from frappe.utils import add_days, nowdate

	loc_khach = ""
	ts = [list(ma_si), add_days(nowdate(), -SO_NGAY)]
	if ds_khach is not None:
		loc_khach = " and s.customer in %s"
		ts.append(list(ds_khach) or ["__khong__"])
	return frappe.db.sql(
		"""select s.customer as khach, i.item_code, i.rate, s.posting_date as ngay, s.name as hoa_don
		from `tabSales Invoice Item` i join `tabSales Invoice` s on s.name = i.parent
		where s.docstatus = 1 and s.is_return = 0 and i.item_code in %s and s.posting_date >= %s""" + loc_khach,
		tuple(ts), as_dict=True)


def _dang_mo(ma_si):
	"""Mã sỉ còn trên đơn bán chưa xong hay chứng từ nháp: chưa tắt được."""
	import frappe

	ma = list(ma_si) or ["__khong__"]
	ra = set()
	ra.update(frappe.db.sql_list(
		"""select distinct i.item_code from `tabSales Order Item` i join `tabSales Order` s on s.name = i.parent
		where i.item_code in %s and ((s.docstatus = 1 and s.status not in ('Completed', 'Closed', 'Cancelled')
			and (s.per_billed < 100 or s.per_delivered < 100)) or s.docstatus = 0)""", (ma,)))
	for con, dt in (("Sales Invoice Item", "Sales Invoice"), ("Delivery Note Item", "Delivery Note"),
			("Quotation Item", "Quotation"), ("Stock Entry Detail", "Stock Entry")):
		ra.update(frappe.db.sql_list(
			"select distinct i.item_code from `tab%s` i join `tab%s` s on s.name = i.parent "
			"where i.item_code in %%s and s.docstatus = 0" % (con, dt), (ma,)))
	# v1133: phiếu yêu cầu sản xuất còn phần chưa ra lệnh cũng là chứng từ mở (tắt mã khi còn phiếu này
	# từng làm hỏng kế hoạch sản xuất nửa đêm 28/12/2026). ordered_qty của phiếu sản xuất cộng theo đơn vị
	# kho (Work Order), nên so với stock_qty, không so với qty theo đơn vị của phiếu (Codex PR 1116).
	ra.update(frappe.db.sql_list(
		"""select distinct i.item_code from `tabMaterial Request Item` i join `tabMaterial Request` s on s.name = i.parent
		where i.item_code in %s and s.material_request_type = 'Manufacture' and s.docstatus < 2
			and s.status not in ('Stopped', 'Cancelled')
			and ifnull(i.stock_qty, i.qty) > ifnull(i.ordered_qty, 0)""", (ma,)))
	ra.update(frappe.db.sql_list(
		"select distinct production_item from `tabWork Order` where production_item in %s and docstatus < 2 "
		"and status not in ('Completed', 'Stopped', 'Closed', 'Cancelled')", (ma,)))
	return ra


def _bat_anh_xa(gop):
	"""Dòng Anh Xa Ma Si của mỗi mã: đúng mã lẻ và đang áp dụng. Trả số dòng đổi."""
	import frappe

	if not frappe.db.table_exists("Anh Xa Ma Si"):
		return 0
	doi = 0
	for si, goc in gop.items():
		if not (frappe.db.exists("Item", si) and frappe.db.exists("Item", goc)):
			continue
		ten_goc = frappe.db.get_value("Item", goc, "item_name") or goc
		if frappe.db.exists("Anh Xa Ma Si", si):
			d = frappe.get_doc("Anh Xa Ma Si", si)
			if d.ma_goc == goc and d.hoat_dong:
				continue
		else:
			d = frappe.get_doc({"doctype": "Anh Xa Ma Si", "ma_si": si,
				"ten_si": frappe.db.get_value("Item", si, "item_name") or si})
		d.ma_goc, d.ten_goc, d.hoat_dong = goc, ten_goc, 1
		d.flags.ignore_permissions = True
		d.save(ignore_permissions=True)
		doi += 1
	return doi


def _ghi_hop_dong(cap):
	"""Ghi giá hợp đồng đã duyệt cho từng (khách, mã lẻ). Trả số dòng đã ghi."""
	import frappe
	from frappe.utils import now_datetime, nowdate

	from vagabond import gia_si

	n = 0
	for (kh, goc), g in sorted(cap.items()):
		if not (frappe.db.exists("Customer", kh) and frappe.db.exists("Item", {"name": goc, "disabled": 0})):
			continue
		ip = gia_si._ghi_gia_hd(kh, goc, g["gia"], gia_si.ngay(nowdate()), None)
		doc = frappe.get_doc({"doctype": gia_si.DT_HD, "khach": kh, "mon": goc, "gia": g["gia"],
			"gia_san": gia_si.san_cua_mon(goc) or 0, "tu_ngay": nowdate(), "nguoi_gui": "Administrator",
			"luc_gui": now_datetime(), "trang_thai": gia_si.TT_DUYET, "nguoi_duyet": "Administrator",
			"luc_duyet": now_datetime(), "item_price": ip, "ly_do": LY_DO % g["tu_ma"]})
		doc.flags.ignore_permissions = True
		doc.insert(ignore_permissions=True)
		n += 1
	return n


def ap_gop(gop=None, ds_khach=None):
	"""Ba việc của bản vá. `gop`, `ds_khach`: ca bench truyền mã và khách của ca để không
	đọc hay ghi bản ghi thật. Trả {anh_xa, hop_dong, tat, con_mo}."""
	import frappe

	from vagabond import banh_si
	from vagabond.khach_hang import la_khach_gop

	gop = dict(GOP if gop is None else gop)
	gop = {si: goc for si, goc in gop.items() if frappe.db.exists("Item", si)}
	if not gop:
		return {"anh_xa": 0, "hop_dong": 0, "tat": [], "con_mo": []}
	banh_si.dam_bao()
	anh_xa = _bat_anh_xa(gop)
	lich_su = [r for r in _lich_su(gop, ds_khach) if not la_khach_gop(r.khach)]
	# Bảng giá riêng chỉ đọc qua banh_si._dong_gia (ca v630 chốt một nguồn).
	da_co = {(kh, r.item_code) for kh in {r.khach for r in lich_su} for r in banh_si._dong_gia(kh)}
	hop_dong = _ghi_hop_dong(gia_hop_dong_tu_lich_su(lich_su, gop, da_co))
	dang_mo = _dang_mo(gop)
	tat = tat_duoc(gop, dang_mo)
	for ma in tat:
		if not frappe.db.get_value("Item", ma, "disabled"):
			frappe.db.set_value("Item", ma, "disabled", 1)
	return {"anh_xa": anh_xa, "hop_dong": hop_dong, "tat": tat, "con_mo": sorted(dang_mo & set(gop))}
