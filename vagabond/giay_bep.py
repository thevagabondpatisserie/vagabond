"""Màn In giấy cho bếp: đọc danh mục bán thành phẩm, công thức đang dùng và
trả HTML mẫu giấy để app mở cửa sổ in. Phép dựng HTML ở giay_bep_thuan.py.

Anh Việt 21/12/2026: bếp ghi giấy, chụp gửi, máy nhập; giấy phải tự in được
từ app, luôn theo dữ liệu mới nhất.
"""
import frappe

from vagabond.dong_bo_ten_bom import ten_cac_dong
from vagabond.giay_bep_thuan import (
	LOAI_MAU, MAU_CAN_ME, MAU_SO_KHO, MAU_SO_LENH, MAU_XUAT_EVENT, TOI_DA_MON, TOI_DA_TO,
	PHAN_YCSX, TOI_DA_CHON, bung_ycsx, chia_ycsx, doc_danh_sach_ma, don_vi_in, gom_ma_chung, html_can_me_chon, html_can_me_in_san, html_can_me_trong, html_danh_muc,
	html_danh_muc_nvl, html_danh_muc_tp, html_tinh, html_so_kho_ycsx, html_so_lenh_ycsx, chia_so_lenh, la_btp_can, la_dem_cai, la_thanh_pham,
	mo_cong_thuc, nhom_cua, sap_ycsx, so_luong_kho, so_to_trong,
	ten_gon,
)
from vagabond.giay_bep_bo import html_bo, soan_bo, tom_tat_bo
from vagabond.ten_btp import la_ma_btp


def _btp_dang_dung(cong_ty=None):
	"""{mã: {ma, ten, bom}} bán thành phẩm có công thức mặc định đang dùng."""
	boms = frappe.get_all("BOM", filters={**({"company": cong_ty} if cong_ty is not None else {}), "is_default": 1, "is_active": 1, "docstatus": 1,
		"item": ["like", "BTP%"]}, fields=["name", "item", "uom"], limit_page_length=0)
	if not boms:
		return {}
	items = {i.name: i for i in frappe.get_all("Item", filters={"name": ["in", [b.item for b in boms]]},
		fields=["name", "item_name", "disabled", "image"], limit_page_length=0)}
	ra = {}
	for b in boms:
		it = items.get(b.item)
		if it and la_btp_can(b.item, it.item_name, b.uom, it.disabled):
			ra[b.item] = {"ma": b.item, "ten": it.item_name, "bom": b.name, "anh": ("" if cong_ty is not None else it.image or "")}
	return ra


def _mon_huong_dan(cong_ty=None):
	"""{mã: {ma, ten, bom, anh}} món cần hướng dẫn: bán thành phẩm cân gram và bánh có công thức
	mặc định đang dùng. Bỏ mã cấp trung gian (BTP, NBTP theo cái) vì bếp không soạn hướng dẫn riêng."""
	ra = dict(_btp_dang_dung(**({"cong_ty": cong_ty} if cong_ty is not None else {})))
	for r in frappe.db.sql("""select b.item as ma, i.item_name as ten, b.name as bom, i.image as anh, i.item_group as nhom
		from `tabBOM` b join `tabItem` i on i.name = b.item
		where b.is_default = 1 and b.is_active = 1 and b.docstatus = 1 and i.disabled = 0
			and b.item not like 'BTP%%' and b.item not like 'NBTP%%'""" + (" and b.company = %s" if cong_ty is not None else ""), *((cong_ty,),) if cong_ty is not None else (), as_dict=True):
		ra[r.ma] = {"ma": r.ma, "ten": r.ten, "bom": r.bom, "anh": ("" if cong_ty is not None else r.anh or ""), "nhom": r.nhom or ""}
	return ra


def _tp_dang_dung(cong_ty=None):
	"""{mã: {ma, ten, bom, anh}} thành phẩm có công thức mặc định đang dùng."""
	return {m: d for m, d in _mon_huong_dan(**({"cong_ty": cong_ty} if cong_ty is not None else {})).items() if la_thanh_pham(m)}


def _dong_cua(b):
	"""Các dòng một BOM cho phiếu in sẵn. Tên lấy từ danh mục vì công thức giữ mãi tên lúc thêm dòng."""
	ten = ten_cac_dong(b.items)
	return [{"ma": i.item_code, "ten": ten[i.item_code], "sl": i.qty, "dvt": i.uom, "note": i.get("custom_note") or "",
		"sl_kho": so_luong_kho(i.stock_qty, i.qty, i.conversion_factor)} for i in b.items]


def _bom_dem_cai(cac_dong, cong_ty=None):
	"""{mã: {me, dong}} công thức mặc định của các bán thành phẩm đếm theo cái (ruột bánh, bánh khuôn) nằm trong cac_dong và trong chính các công thức đó, đi hết các tầng."""
	ra, xet = {}, set()
	can = {d["ma"] for d in cac_dong if la_ma_btp(d["ma"])}
	while can - xet:
		moi = can - xet
		xet |= moi
		can = set()
		dem = [i.name for i in frappe.get_all("Item", filters={"name": ["in", sorted(moi)]},
			fields=["name", "stock_uom"], limit_page_length=0) if la_dem_cai(i.stock_uom)]
		for r in frappe.get_all("BOM", filters={**({"company": cong_ty} if cong_ty is not None else {}), "item": ["in", dem or [""]], "is_default": 1, "is_active": 1, "docstatus": 1},
				fields=["name", "item"], limit_page_length=0):
			b = frappe.get_doc("BOM", r.name)
			ra[r.item] = {"me": b.quantity, "dong": _dong_cua(b)}
			can |= {d["ma"] for d in ra[r.item]["dong"] if la_ma_btp(d["ma"])}
	return ra


def _anh_in(cac_anh):
	"""Hàm đổi ảnh món sang bản nhỏ để in nhanh; chưa có bản nhỏ thì dùng ảnh gốc."""
	from vagabond.anh_nho import nho_cua

	nho = nho_cua({a for a in cac_anh if a})
	return lambda a: nho.get(a, a) or ""


def _phieu_btp(d):
	"""Gói một bán thành phẩm {ma, ten, bom} cho html_can_me_in_san, kèm số một mẻ ra của công thức."""
	b = frappe.get_doc("BOM", d["bom"])
	return {"ma": d["ma"], "ten": d["ten"], "me": b.quantity, "dvt": b.uom, "dong": _dong_cua(b)}


def _phieu_tp(d, cong_ty=None):
	"""Gói một thành phẩm cho html_can_me_in_san, đã mở ruột bánh, bánh khuôn."""
	b = frappe.get_doc("BOM", d["bom"])
	dong = _dong_cua(b)
	return {"ma": d["ma"], "ten": d["ten"], "tp": 1, "anh": d.get("anh"), "bom": b.name, "me": b.quantity, "dvt": b.uom,
		"dong": mo_cong_thuc(dong, _bom_dem_cai(dong, **({"cong_ty": cong_ty} if cong_ty is not None else {})), duong=(d["ma"],))}


def _cac_phieu(cac_ma, cau_chon_lai, cong_ty=None):
	"""Gói từng mã cho phiếu in sẵn, bán thành phẩm và thành phẩm lẫn nhau, giữ thứ tự. Mã không có
	công thức đang dùng thì chặn cả lượt in."""
	co = _btp_dang_dung(**({"cong_ty": cong_ty} if cong_ty is not None else {})) if cac_ma else {}
	tp = _tp_dang_dung(**({"cong_ty": cong_ty} if cong_ty is not None else {})) if any(m not in co for m in cac_ma) else {}
	thieu = [m for m in cac_ma if m not in co and m not in tp]
	if thieu:
		frappe.throw("Không có công thức đang dùng cho: %s. %s" % (", ".join(thieu[:5]), cau_chon_lai))
	anh = _anh_in([tp[m].get("anh") for m in cac_ma if m not in co])
	return [_phieu_btp(co[m]) if m in co else _phieu_tp(dict(tp[m], anh=anh(tp[m].get("anh"))), **({"cong_ty": cong_ty} if cong_ty is not None else {})) for m in cac_ma]


def _nvl_dang_dung(cong_ty=None):
	"""[{ma, ten}] nguyên liệu còn dùng (thuộc nhóm nguyên liệu của công thức) đang có trong một
	công thức mặc định, hoặc có hoá đơn, phiếu nhập mua trong NGAY_MUA_GAN ngày (cùng luật gợi ý
	của phiếu Đề xuất công thức). Mã theo hãng đã gom thì chỉ trả mã chung."""
	from frappe.utils import add_days, nowdate

	from vagabond.de_xuat_cong_thuc import NGAY_MUA_GAN, NHOM_NVL
	from vagabond.hang_duoc_mua import ma_chung_cua

	ds = frappe.db.sql("""select i.name as ma, i.item_name as ten from `tabItem` i
		join `tabItem Group` g on g.name = i.item_group
		where i.disabled = 0 and exists (select 1 from `tabItem Group` r
			where r.name in %(goc)s and g.lft >= r.lft and g.rgt <= r.rgt)
		and (exists (select 1 from `tabBOM Item` bi join `tabBOM` b on b.name = bi.parent
				where bi.item_code = i.name and b.is_default = 1 and b.is_active = 1 and b.docstatus = 1""" + (" and b.company = %(cong_ty)s" if cong_ty is not None else "") + """)
			or exists (select 1 from `tabPurchase Invoice Item` c join `tabPurchase Invoice` p on p.name = c.parent
				where c.item_code = i.name and p.docstatus = 1 and p.posting_date >= %(tu)s""" + (" and p.company = %(cong_ty)s" if cong_ty is not None else "") + """)
			or exists (select 1 from `tabPurchase Receipt Item` c join `tabPurchase Receipt` p on p.name = c.parent
				where c.item_code = i.name and p.docstatus = 1 and p.posting_date >= %(tu)s""" + (" and p.company = %(cong_ty)s" if cong_ty is not None else "") + """))""",
		{**({"cong_ty": cong_ty} if cong_ty is not None else {}), "goc": tuple(NHOM_NVL), "tu": add_days(nowdate(), -NGAY_MUA_GAN)}, as_dict=True)
	ve = ma_chung_cua(d["ma"] for d in ds)
	chung = {r.name: r.item_name for r in frappe.get_all("Item", filters={"name": ["in", sorted(set(ve.values()))], "disabled": 0},
		fields=["name", "item_name"], limit_page_length=0)} if ve else {}
	return gom_ma_chung(ds, ve, chung)


def _kiem_quyen():
	from vagabond import cong_thuc

	cong_thuc._kiem_xem()


@frappe.whitelist()
def danh_sach_btp():
	"""Bán thành phẩm cho ô chọn của màn In giấy cho bếp."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("INGIAY", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	ds = sorted(_btp_dang_dung(**({"cong_ty": cong_ty} if cong_ty is not None else {})).values(), key=lambda d: ten_gon(d["ten"]).lower())
	return {"ds": [{"ma": d["ma"], "ten": ten_gon(d["ten"]), "nhom": nhom_cua(d["ma"], d["ten"]), "anh": d.get("anh") or ""}
		for d in ds]}


@frappe.whitelist()
def danh_sach_thanh_pham():
	"""Thành phẩm cho ô chọn của Phiếu cân mẻ in sẵn công thức."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("INGIAY", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	ds = sorted(_tp_dang_dung(**({"cong_ty": cong_ty} if cong_ty is not None else {})).values(), key=lambda d: ten_gon(d["ten"]).lower())
	return {"ds": [{"ma": d["ma"], "ten": ten_gon(d["ten"]), "anh": d["anh"]} for d in ds]}


@frappe.whitelist()
def danh_sach_mon_huong_dan():
	"""Món cho ô chọn của tờ Hướng dẫn chế biến, món chưa có hướng dẫn lên đầu."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("INGIAY", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	from vagabond.huong_dan_che_bien import DT

	tt = {r.ma_mon: r.trang_thai or "Nháp" for r in frappe.get_all(DT, fields=["ma_mon", "trang_thai"], limit_page_length=0)}
	ds = [{"ma": d["ma"], "ten": ten_gon(d["ten"]), "anh": d["anh"], "trang_thai": tt.get(d["ma"]) or ""} for d in _mon_huong_dan(**({"cong_ty": cong_ty} if cong_ty is not None else {})).values()]
	ds.sort(key=lambda d: (1 if d["trang_thai"] else 0, d["ten"].lower()))
	return {"ds": ds}


def _to_huong_dan(ma, cong_ty=None):
	from vagabond.giay_huong_dan import cac_mat, html_huong_dan
	from vagabond.huong_dan_che_bien import _cong_thuc_cua

	cac_ma = doc_danh_sach_ma(ma)
	if not cac_ma:
		frappe.throw("Chọn ít nhất một món để in tờ Hướng dẫn chế biến.")
	if len(cac_ma) > TOI_DA_MON:
		frappe.throw("Mỗi lần in tối đa %d món. Bỏ bớt rồi in đợt sau." % TOI_DA_MON)
	co = _mon_huong_dan(**({"cong_ty": cong_ty} if cong_ty is not None else {}))
	thieu = [m for m in cac_ma if m not in co]
	if thieu:
		frappe.throw("Không có công thức đang dùng cho: %s. Chọn lại trong danh sách." % ", ".join(thieu[:5]))
	mon = [dict(_cong_thuc_cua(m, co[m]["bom"]), ma=m, ten=co[m]["ten"]) for m in cac_ma]
	return {"html": html_huong_dan(mon), "so_to": sum(len(cac_mat(m)) // 2 for m in mon)}


@frappe.whitelist()
def tep_in(loai, ma=None, so_to=1):
	"""HTML một mẫu giấy để app mở cửa sổ in."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("INGIAY", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	if loai not in LOAI_MAU:
		frappe.throw("Chưa có mẫu giấy này.")
	if loai == "so_lenh":
		return {"html": html_tinh(MAU_SO_LENH)}
	if loai == "so_kho":
		return {"html": html_tinh(MAU_SO_KHO)}
	if loai == "can_me":
		return {"html": html_tinh(MAU_CAN_ME)}
	if loai == "xuat_event":
		return {"html": html_tinh(MAU_XUAT_EVENT)}
	if loai == "huong_dan":
		return _to_huong_dan(ma, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	if loai == "huong_dan_trong":
		from vagabond.giay_huong_dan import html_huong_dan
		return {"html": html_huong_dan([{}])}
	if loai == "danh_muc_nvl":
		ds = _nvl_dang_dung(**({"cong_ty": cong_ty} if cong_ty is not None else {}))
		return {"html": html_danh_muc_nvl(ds, frappe.utils.formatdate(frappe.utils.nowdate(), "dd/MM/yyyy")),
			"so": len(ds)}
	if loai == "danh_muc":
		co = _btp_dang_dung(**({"cong_ty": cong_ty} if cong_ty is not None else {}))
		return {"html": html_danh_muc(list(co.values()), frappe.utils.formatdate(frappe.utils.nowdate(), "dd/MM/yyyy")),
			"so": len(co)}
	if loai == "danh_muc_tp":
		ds = list(_tp_dang_dung(**({"cong_ty": cong_ty} if cong_ty is not None else {})).values())
		return {"html": html_danh_muc_tp(ds, frappe.utils.formatdate(frappe.utils.nowdate(), "dd/MM/yyyy")), "so": len(ds)}
	cac_ma = doc_danh_sach_ma(ma)
	if not cac_ma:
		frappe.throw("Chọn ít nhất một món để in phiếu cân mẻ.")
	if len(cac_ma) > TOI_DA_MON:
		frappe.throw("Mỗi lần in tối đa %d món. Bỏ bớt rồi in đợt sau." % TOI_DA_MON)
	try:
		so_to = int(so_to)
	except (TypeError, ValueError):
		so_to = 1
	if not 1 <= so_to <= TOI_DA_TO:
		frappe.throw("Số tờ mỗi món từ 1 tới %d." % TOI_DA_TO)
	cac_btp = _cac_phieu(cac_ma, "Chọn lại trong danh sách.", **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	return {"html": html_can_me_in_san(cac_btp, so_to), "so_to": len(cac_btp) * so_to}


def _ngay_ycsx(ngay):
	from frappe.utils import getdate

	try:
		return getdate(ngay)
	except Exception:
		frappe.throw("Chọn ngày nhận của phiếu Yêu cầu sản xuất.")


def _tp_tren_phieu(mon, cong_ty=None):
	"""Thành phẩm trên phiếu Yêu cầu sản xuất in được phiếu cân mẻ: [{ma, ten, can, dvt, anh}]. mon là
	{mã: lượng theo đơn vị kho}. Lấy đúng danh sách mà lúc in kiểm lại, nên món đã hiện là in được."""
	co = {m: d for m, d in _tp_dang_dung(**({"cong_ty": cong_ty} if cong_ty is not None else {})).items() if float(mon.get(m) or 0) > 0}
	dvt = {i.name: i.stock_uom for i in frappe.get_all("Item", filters={"name": ["in", list(co) or [""]]},
		fields=["name", "stock_uom"], limit_page_length=0)}
	return sorted(({"ma": m, "ten": ten_gon(d["ten"]), "can": round(float(mon[m]), 2), "dvt": don_vi_in(dvt.get(m)), "anh": d["anh"]}
		for m, d in co.items()), key=lambda x: (x["ten"].lower(), x["ma"]))


def _mon_so_lenh(mon):
	"""Mọi thành phẩm trên phiếu Yêu cầu sản xuất cho Sổ lệnh sản xuất, kể cả món chưa có công thức:
	[{ma, ten, can, dvt, bep}]. Bếp theo ô Bếp phụ trách trên món, chưa khai thì theo nhóm hàng."""
	from vagabond.kho_san_xuat import _cay_nhom_hang, chu_bep_theo_nhom

	ma = [m for m, sl in mon.items() if la_thanh_pham(m) and float(sl or 0) > 0]
	if not ma:
		return []
	o_bep = ["custom_bep_phu_trach"] if frappe.get_meta("Item").has_field("custom_bep_phu_trach") else []
	bep_cua, cha_cua = _cay_nhom_hang()
	return [{"ma": i.name, "ten": ten_gon(i.item_name), "can": round(float(mon[i.name]), 2), "dvt": don_vi_in(i.stock_uom),
		"bep": (i.get("custom_bep_phu_trach") or "").strip() or chu_bep_theo_nhom(i.item_group, bep_cua, cha_cua)}
		for i in frappe.get_all("Item", filters={"name": ["in", ma]},
			fields=["name", "item_name", "stock_uom", "item_group"] + o_bep, limit_page_length=0)]


def _ycsx(ngay, cong_ty=None):
	"""Cộng món trên các phiếu Yêu cầu sản xuất đã gửi có ngày cần là ngay, bung công thức.

	Trả {so_phieu, so_mon, mon, chac, nho, khong_mon, bom_cua}. Chỉ đọc, không ghi gì."""
	d = _ngay_ycsx(ngay)
	dong = frappe.db.sql("""select mi.item_code, sum(mi.stock_qty) as sl, count(distinct mr.name) as so_phieu
		from `tabMaterial Request Item` mi join `tabMaterial Request` mr on mr.name = mi.parent
		where mr.material_request_type = 'Manufacture' and mr.docstatus = 1 and mr.status != 'Stopped'
			and mi.schedule_date = %s""" + (" and mr.company = %s" if cong_ty is not None else "") + """
		group by mi.item_code""", (d, cong_ty) if cong_ty is not None else (d,), as_dict=True)
	so_phieu = frappe.db.sql("""select count(distinct mr.name) from `tabMaterial Request` mr
		join `tabMaterial Request Item` mi on mi.parent = mr.name
		where mr.material_request_type = 'Manufacture' and mr.docstatus = 1 and mr.status != 'Stopped'
			and mi.schedule_date = %s""" + (" and mr.company = %s" if cong_ty is not None else ""), (d, cong_ty) if cong_ty is not None else (d,))[0][0]
	mon = {r.item_code: r.sl for r in dong}
	boms = frappe.get_all("BOM", filters={**({"company": cong_ty} if cong_ty is not None else {}), "is_default": 1, "is_active": 1, "docstatus": 1},
		fields=["name", "item", "quantity"], limit_page_length=0)
	bom_cua, ten_bom = {}, {}
	for b in boms:
		bom_cua[b.item] = {"me": b.quantity, "dong": [], "bom": b.name}
		ten_bom[b.name] = b.item
	if ten_bom:
		o_note = "custom_note" if frappe.get_meta("BOM Item").has_field("custom_note") else "''"
		for r in frappe.db.sql("""select parent, item_code, qty, uom, stock_qty, conversion_factor, """ + o_note + """ as note from `tabBOM Item`
			where parenttype = 'BOM' and parent in %s order by idx""", (tuple(ten_bom),), as_dict=True):
			# Một mẻ BOM tính theo đơn vị kho, dòng có thể ghi đơn vị khác (Kg, hộp): quy về đơn vị kho.
			bom_cua[ten_bom[r.parent]]["dong"].append({"ma": r.item_code,
				"sl": so_luong_kho(r.stock_qty, r.qty, r.conversion_factor), "sl_ghi": r.qty, "dvt": r.uom, "note": r.note or ""})
	can, khong = bung_ycsx(mon, bom_cua)
	ma_can = list(can)
	items = {i.name: i for i in frappe.get_all("Item", filters={"name": ["in", ma_can + khong or [""]]},
		fields=["name", "item_name", "stock_uom", "disabled", "image"], limit_page_length=0)}
	ds, khong_btp = [], []
	for m in ma_can:
		it = items.get(m)
		if not it or not la_btp_can(m, it.item_name, it.stock_uom, it.disabled):
			continue
		b = bom_cua.get(m)
		if not b:
			khong_btp.append({"ten": "%s (bán thành phẩm, chưa có công thức)" % ten_gon(it.item_name), "anh": ("" if cong_ty is not None else it.image or "")})
			continue
		ds.append({"ma": m, "ten": it.item_name, "me": b["me"], "can": can[m]["can"], "bom": b["bom"], "anh": ("" if cong_ty is not None else it.image or "")})
	# Món chưa có công thức, một nguồn cho cả tên trên màn, trên Sổ kho và số tờ trống gợi ý.
	khong_mon = sorted(({"ten": items[m].item_name if m in items else m, "anh": ("" if cong_ty is not None else (items[m].image if m in items else "") or "")}
		for m in khong), key=lambda x: x["ten"]) + khong_btp
	chac, nho = chia_ycsx(sap_ycsx(ds))
	return {"ngay": d, "so_phieu": so_phieu, "so_mon": len(mon), "mon": mon, "chac": chac, "nho": nho, "khong_mon": khong_mon, "bom_cua": bom_cua}


def _du_lieu_bo(k, cong_ty=None):
	"""(món, btp, bom_cai, bom_cua) cho soan_bo từ kết quả _ycsx: mọi món trên phiếu có công thức đang dùng và mọi thứ
	nằm trong công thức của chúng. Bếp theo ô Bếp phụ trách trên món, chưa khai thì theo nhóm hàng."""
	from vagabond.kho_san_xuat import _cay_nhom_hang, chu_bep_theo_nhom

	mon, bom_cua = {m: float(sl or 0) for m, sl in k["mon"].items() if float(sl or 0) > 0}, k["bom_cua"]
	can, hang = set(mon), list(mon)
	while hang:
		for d in (bom_cua.get(hang.pop()) or {}).get("dong") or []:
			if d["ma"] not in can:
				can.add(d["ma"])
				hang.append(d["ma"])
	if not can:
		return [], {}, {}, bom_cua
	o_bep = ["custom_bep_phu_trach"] if frappe.get_meta("Item").has_field("custom_bep_phu_trach") else []
	items = {i.name: i for i in frappe.get_all("Item", filters={"name": ["in", sorted(can)]},
		fields=["name", "item_name", "stock_uom", "disabled", "image", "item_group"] + o_bep, limit_page_length=0)}
	bep_cua, cha_cua = _cay_nhom_hang()
	ds, btp, bom_cai = [], {}, {}
	for m, i in items.items():
		if m not in bom_cua:
			continue
		x = {"ma": m, "ten": i.item_name, "dvt": i.stock_uom, "anh": ("" if cong_ty is not None else i.image or ""), "me": bom_cua[m]["me"],
			"bep": (i.get("custom_bep_phu_trach") or "").strip() or chu_bep_theo_nhom(i.item_group, bep_cua, cha_cua),
			"dong": [{"ma": d["ma"], "ten": items[d["ma"]].item_name if d["ma"] in items else d["ma"], "sl": d["sl_ghi"], "dvt": d["dvt"],
				"note": d["note"], "sl_kho": d["sl"]} for d in bom_cua[m]["dong"]]}
		if la_btp_can(m, i.item_name, i.stock_uom, i.disabled):
			btp[m] = x
		elif la_ma_btp(m) and la_dem_cai(i.stock_uom):
			bom_cai[m] = x
		if m in mon:
			ds.append(dict(x, can=mon[m]))
	return ds, btp, bom_cai, bom_cua


@frappe.whitelist()
def tep_bo_banh(ngay, ma, bep=""):
	"""Bộ giấy cân theo bánh cho các mã trên phiếu Yêu cầu sản xuất của ngày; bep để trống là mọi bếp."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("INGIAY", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	cac_ma = doc_danh_sach_ma(ma)
	if not cac_ma:
		frappe.throw("Chọn ít nhất một bánh để in.")
	k = _ycsx(ngay, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	mon, *cong_thuc = _du_lieu_bo(k, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	co = {m["ma"] for m in mon}
	if any(m not in co for m in cac_ma):
		frappe.throw("Phiếu Yêu cầu sản xuất hoặc công thức vừa đổi. Bấm Máy soạn phiếu lại rồi chọn bánh.")
	chon = [m for m in mon if m["ma"] in cac_ma]
	anh = _anh_in([m["anh"] for m in chon])
	h, so = html_bo(soan_bo([dict(m, anh=anh(m["anh"])) for m in chon], *cong_thuc), frappe.utils.formatdate(k["ngay"], "dd/MM/yyyy"), (bep or "").strip())
	if not so:
		frappe.throw("Bánh đã chọn không có phần nào ở %s." % bep)
	return {"html": h, "so_to": so}


@frappe.whitelist()
def tom_tat_ycsx(ngay):
	"""Số tờ máy soạn được từ phiếu Yêu cầu sản xuất của ngày, cho màn In giấy cho bếp."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("INGIAY", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	k = _ycsx(ngay, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	ds = [{"ma": b["ma"], "ten": ten_gon(b["ten"]), "can": round(float(b["can"])), "me": float(b["me"] or 0), "anh": b.get("anh") or "",
		"chac": 1 if i < len(k["chac"]) else 0} for i, b in enumerate(k["chac"] + k["nho"])]
	lenh = _mon_so_lenh(k["mon"])
	mon, *cong_thuc = _du_lieu_bo(k, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	return {"so_phieu": k["so_phieu"], "so_mon": k["so_mon"], "chac": len(k["chac"]), "nho": len(k["nho"]),
		"khong": len(k["khong_mon"]), "khong_mon": k["khong_mon"], "trong": so_to_trong(len(k["khong_mon"])), "ds": ds,
		"tp": _tp_tren_phieu(k["mon"], **({"cong_ty": cong_ty} if cong_ty is not None else {})), "lenh": len(lenh), "lenh_to": len(chia_so_lenh(lenh)),
		"bo": tom_tat_bo(mon, soan_bo(mon, *cong_thuc))}


@frappe.whitelist()
def tep_ycsx(ngay, phan):
	"""HTML một tệp máy soạn từ phiếu Yêu cầu sản xuất của ngày."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("INGIAY", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	if phan not in PHAN_YCSX:
		frappe.throw("Chưa có tệp này.")
	k = _ycsx(ngay, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	if phan == "danh_sach":
		return {"html": html_so_kho_ycsx(frappe.utils.formatdate(k["ngay"], "dd/MM/yyyy"), k["so_phieu"],
			k["so_mon"], k["chac"], k["nho"], [x["ten"] for x in k["khong_mon"]])}
	if phan == "so_lenh":
		lenh = _mon_so_lenh(k["mon"])
		if not lenh:
			frappe.throw("Ngày này không có thành phẩm nào trên phiếu Yêu cầu sản xuất.")
		return {"html": html_so_lenh_ycsx(frappe.utils.formatdate(k["ngay"], "dd/MM/yyyy"), k["so_phieu"], lenh),
			"so_to": len(chia_so_lenh(lenh))}
	if phan == "trong":
		so_to = so_to_trong(len(k["khong_mon"]))
		if not so_to:
			frappe.throw("Ngày này mọi món trên phiếu đều có công thức, không cần phiếu trống.")
		return {"html": html_can_me_trong(so_to), "so_to": so_to}
	cac = k["chac"] if phan == "chac" else k["nho"]
	if not cac:
		frappe.throw("Ngày này không có bán thành phẩm nào trong tệp này.")
	cac_btp = [_phieu_btp(b) for b in cac]
	return {"html": html_can_me_in_san(cac_btp, 1), "so_to": len(cac_btp)}


@frappe.whitelist()
def tep_can_me_chon(ma=None, so_trong=0):
	"""Phiếu cân mẻ cho các bán thành phẩm bếp đánh dấu Làm hôm nay, thành phẩm trên phiếu, kèm số tờ trống, một lần in.

	Món nào cũng phải có công thức đang dùng; không bắt món nằm trong danh sách máy soạn
	(bếp có thể làm thêm món ngoài phiếu Yêu cầu sản xuất)."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("INGIAY", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	cac_ma = doc_danh_sach_ma(ma)
	try:
		so_trong = int(so_trong or 0)
	except (TypeError, ValueError):
		so_trong = -1
	if not 0 <= so_trong <= TOI_DA_MON:
		frappe.throw("Số tờ trống từ 0 tới %d." % TOI_DA_MON)
	if not cac_ma and not so_trong:
		frappe.throw("Chọn món bếp làm hôm nay hoặc số tờ trống để in.")
	if len(cac_ma) > TOI_DA_CHON:
		frappe.throw("Mỗi lần in tối đa %d món. Bỏ bớt rồi in đợt sau." % TOI_DA_CHON)
	cac_btp = _cac_phieu(cac_ma, "Soạn lại rồi chọn lại.", **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	return {"html": html_can_me_chon(cac_btp, so_trong), "so_to": len(cac_btp) + so_trong}


def _cong_ty_doc_them():
	from vagabond.cong_thuc import _vai_xem
	if _vai_xem() & set(frappe.get_roles()):
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()
