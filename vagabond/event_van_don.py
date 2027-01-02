"""Đơn event, tea break, bánh công ty đi giao: mỗi đơn đúng một vận đơn, phân công ngay ở màn Đơn hàng.

Anh Việt 30/12/2026 17:37: "Còn đơn tiệc, event,... gom luôn được không?". Trước bản này đơn event không có
vận đơn nên không phân công, không theo dõi giao được như đơn lẻ.

Luật:
1. Bấm Phân công (hay việc giao hàng nào khác) ở màn Đơn hàng thì máy lập vận đơn gắn đơn event (ô don_event, duy nhất).
2. Đơn event là nguồn của ngày, giờ, nơi giao, món, người liên hệ: Sales lưu bản mới thì vận đơn đổi theo, đơn huỷ thì
   vận đơn huỷ. Vận đơn đã giao, hay Sales tự huỷ, thì máy không đụng; bấm Phân công mới mở lại.
3. Vận đơn chỉ lo việc giao: không thu hộ, không ghi sổ. Thu tiền, xuất hoá đơn vẫn ở đơn event.
"""

VD = "Van Don"
DT = "Hop Dong Ban Hang"
HUY = "Huỷ"
DON_HUY = "Đơn event đã huỷ"


# ---------------------------------------------------------------- phép thuần

def o_van_don(ev):
	"""Các ô của vận đơn đọc từ đơn event (don_event._tom_tat). Giờ rỗng thì để trống, màn ghi chưa có giờ. THUẦN."""
	return {"ma_don": ev["ma"], "khach": ev.get("ten_khach") or ev.get("ten") or "", "sdt": ev.get("sdt_khach") or "",
		"dia_chi": ev.get("dia_diem") or "", "ngay_giao": ev.get("ngay") or None,
		"gio_giao": "%s %s:00" % (ev["ngay"], ev["gio"]) if ev.get("ngay") and ev.get("gio") else "",
		"ghi_chu": "\n".join(x for x in ("Đơn event %s" % ev["ma"], ev.get("ten")) if x)}


def ten_kem_don_vi(m):
	"""THUẦN: dòng món của vận đơn không có ô đơn vị; món tính khác cái (kg, hộp) thì ghi đơn vị ngay sau tên."""
	ten, dvt = str(m.get("ten") or ""), str(m.get("dvt") or "").strip()
	return "%s (%s)" % (ten, dvt) if dvt and dvt.lower() not in ("cái", "nos") else ten


def o_mon(ev):
	"""Dòng món của vận đơn. THUẦN."""
	return [{"ma_hang": m.get("ma") or "", "ten": ten_kem_don_vi(m), "so_luong": m.get("sl") or 0} for m in ev.get("mon") or []]


def viec_dong_bo(huy, vd, moi):
	"""Máy phải làm gì với vận đơn đang có: "huy", "doi" hoặc rỗng. moi: các ô khác với đơn event. THUẦN."""
	if not vd or vd.get("trang_thai") in ("Đã giao", HUY):
		return ""
	return "huy" if huy else "doi" if moi else ""


def khac(cu, moi):
	"""Các ô phải ghi lại. None và chuỗi rỗng là một; ngày so mười ký tự đầu. THUẦN."""
	def c(k, v):
		v = str(v or "")
		return v[:10] if k == "ngay_giao" else v[:16] if k == "gio_giao" else v
	return {k: v for k, v in moi.items() if c(k, cu.get(k)) != c(k, v)}


def lech(ev, vd, mon):
	"""Vận đơn còn chờ giao mà khác đơn event: lần đồng bộ trước hỏng. mon: [{ma, ten, sl}] của vận đơn. THUẦN."""
	if not vd or vd.get("trang_thai") in ("Đã giao", HUY):
		return 0
	d = [(m["ma_hang"], m["ten"], float(m["so_luong"])) for m in o_mon(ev)]
	return 1 if khac(vd, o_van_don(ev)) or d != [(m.get("ma") or "", m.get("ten") or "", float(m.get("sl") or 0)) for m in mon or []] else 0


# ---------------------------------------------------------------- chạm hệ

import frappe  # noqa: E402
from frappe.utils import flt, nowdate  # noqa: E402

from vagabond.si_van_don import nhac_xe_cu  # noqa: E402


def _van_don(ten, khoa=False):
	return frappe.db.get_value(VD, {"don_event": ten}, ["name", "trang_thai", "booking_id", "kenh", "shipper", "ma_don", "khach",
		"sdt", "dia_chi", "ngay_giao", "gio_giao", "ghi_chu"], as_dict=True, for_update=khoa)


def _mon_khac(vd, mon):
	cu = [(m.ma_hang or "", m.ten or "", flt(m.so_luong)) for m in frappe.get_all("Van Don Mon", filters={"parent": vd},
		fields=["ma_hang", "ten", "so_luong"], order_by="idx asc", limit_page_length=0)]
	return cu != [(m["ma_hang"], m["ten"], flt(m["so_luong"])) for m in mon]


def _ghi(vd, o, mon):
	from vagabond import van_don

	if "ngay_giao" in o:
		# Chuyến và xếp tuyến theo ngày nên phải gỡ; người giao giữ nguyên, màn tự hiện dấu Đổi ngày để Sales báo lại.
		o = dict(o, chuyen="", thu_tu=0)
	if "dia_chi" in o:
		# Toạ độ, phường của chỗ cũ: để lại là chỉ đường, xếp tuyến sai chỗ.
		o = dict(o, lat=0, lng=0, phuong="")
	if o:
		frappe.db.set_value(VD, vd.name, o)
	if _mon_khac(vd.name, mon):
		van_don._ghi_mon(vd.name, mon)


def _nhac_xe(vd):
	return "Đã gọi xe %s cho đơn này, đổi hoặc huỷ chuyến trên ứng dụng của hãng." % (vd.kenh or "") if vd and vd.booking_id else ""


def dong_bo(doc, mo_lai=0):
	"""Đưa vận đơn của MỘT đơn event về đúng đơn. Bên gọi đã khoá đơn (don_event._lay_khoa).
	Trả câu nhắc việc người phải làm tay: xe hãng đã gọi thì máy không đổi hộ."""
	from vagabond import don_event

	vd = _van_don(doc.name, khoa=True)
	if not vd:
		return ""
	ev = don_event._tom_tat(doc, nowdate())
	huy, mon = doc.trang_thai == don_event.t.TT_HUY, o_mon(ev)
	moi = khac(vd, o_van_don(ev))
	xe = _nhac_xe(vd)
	if mo_lai and vd.trang_thai == HUY and not huy:
		if vd.booking_id:
			frappe.get_doc(VD, vd.name).add_comment("Comment", "Mở lại vận đơn, gỡ chuyến %s cũ %s." % (vd.kenh or "", vd.booking_id))
		frappe.db.set_value(VD, vd.name, {"trang_thai": "Chờ giao", "shipper": None, "kenh": "Shipper nội bộ", "chuyen": "", "thu_tu": 0,
			"ly_do_loi": "", "ban_chup": "", "booking_id": "", "tracking_url": ""})
		_ghi(vd, moi, mon)
		return nhac_xe_cu(vd.kenh, vd.booking_id)
	viec = viec_dong_bo(huy, vd, moi or _mon_khac(vd.name, mon))
	if viec == "huy":
		frappe.db.set_value(VD, vd.name, {"trang_thai": HUY, "chuyen": "", "thu_tu": 0, "ly_do_loi": DON_HUY})
		if not xe and vd.shipper:
			return "Đơn đã rút khỏi danh sách của %s, báo lại để dừng giao." % (don_event._ten_nguoi(vd.shipper) or "người giao")
		return xe
	if viec == "doi":
		_ghi(vd, moi, mon)
		return xe if set(moi) & {"dia_chi", "ngay_giao", "gio_giao"} else ""
	return ""


def dong_bo_kem(doc):
	"""dong_bo chạy kèm lưu, huỷ đơn event. Hỏng thì lùi riêng phần vận đơn, đơn vẫn lưu xong; nhịp 5 phút (quet) và lần bấm Phân công sau làm lại."""
	moc = "ev_vd_" + frappe.generate_hash(length=8)
	frappe.db.savepoint(moc)
	try:
		return dong_bo(doc)
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point=moc)
		frappe.log_error(title="Đơn event: đồng bộ vận đơn %s" % doc.name, message=frappe.get_traceback())
		# Nhịp nền không nói được với ai, nên nhắc chuyến xe đã gọi ngay lúc này.
		return ("Đơn đã lưu, vận đơn chưa đổi theo. Máy tự làm lại trong 5 phút, hoặc bấm Phân công giao hàng ở màn Đơn hàng Madeleine là làm lại ngay. "
			+ _nhac_xe(_van_don(doc.name))).strip()


def quet(ds=None):
	"""Nhịp 5 phút (hooks): vận đơn event còn mở thì đưa về đúng đơn, để lần đồng bộ hỏng tự lành.
	ds: danh sách đơn event, bỏ trống là mọi vận đơn event chưa giao, chưa huỷ."""
	from vagabond import don_event

	if ds is None:
		ds = frappe.get_all(VD, filters={"don_event": ["is", "set"], "trang_thai": ["not in", ["Đã giao", HUY]]}, pluck="don_event",
			limit_page_length=0)
	for ten in sorted(set(ds)):
		try:
			dong_bo(don_event._lay_khoa(ten))
			frappe.db.commit()
		except Exception as e:
			frappe.db.rollback()
			from vagabond.loi_csdl import chet_giao_dich

			if not chet_giao_dich(e):
				frappe.log_error(title="Đơn event: đồng bộ vận đơn %s" % ten, message=frappe.get_traceback())


@frappe.whitelist(methods=["POST"])
def lap(name):
	"""Màn Đơn hàng bấm Phân công khi đơn event chưa có vận đơn, vận đơn Sales đã huỷ, hoặc vận đơn chưa đổi theo đơn."""
	from vagabond import don_event, van_don

	don_event._kiem_sua()
	doc = don_event._lay_khoa(name)
	if doc.trang_thai == don_event.t.TT_HUY:
		frappe.throw("Đơn %s đã huỷ, không phân công giao." % doc.ma_event)
	nhac, vd = "", _van_don(name, khoa=True)
	if vd:
		nhac = dong_bo(doc, mo_lai=1)
	else:
		ev = don_event._tom_tat(doc, nowdate())
		vd = frappe.get_doc(dict(o_van_don(ev), doctype=VD, don_event=name, kenh="Shipper nội bộ", trang_thai="Chờ giao", tien_thu_ho=0))
		vd.insert(ignore_permissions=True)
		van_don._ghi_mon(vd.name, o_mon(ev))
	frappe.db.commit()
	return {"name": vd.name, "nhac": nhac}
